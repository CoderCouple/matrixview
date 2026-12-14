"""Render 60-second vertical "reels" (9:16, 1080x1920, 30 fps) that explain one op, with a voiceover.

    uv run --group video python videos/reels.py --backend torch --ops matmul sum
    uv run --group video python videos/reels.py --all-pilot [--quality low|high] [--silent]

A reel follows its script, backend/videos/reels/scripts/<backend>/<op>.json: six spoken segments
(hook, call, demo, shape, gotcha, outro), each with an on-screen caption. The demo segment plays the
op's scene from render.py (OpVideo.body) and the shape segment plays that scene's shape stage, so the
reel shows exactly what the landscape video shows, re-timed to the narration.

Voice: manim-voiceover's ElevenLabsService speaks each segment (`with self.voiceover(...)`) when
ELEVENLABS_API_KEY is set (env or backend/.env); audio is cached by text in
backend/videos/reels/voice_cache, so re-renders never re-bill unchanged text. Without a key (or with
--silent) the reel is silent and each segment lasts words / 2.6 s.

Timing: every segment is first "measured" (its animations run without rendering), then rendered with
its animation and wait times scaled so it fills the segment's spoken duration exactly.

Output: frontend/public/reels/<backend>/<op>.mp4 (H.264, yuv420p, faststart; a progress bar is drawn
by ffmpeg) + <op>.jpg poster (a demo frame) + frontend/public/reels/index.json.
"""

from __future__ import annotations

import argparse

import numpy as np
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import render as R  # noqa: E402
from manim import (  # noqa: E402
    BLUE,
    DOWN,
    GOLD,
    GREEN,
    GREY_A,
    GREY_B,
    LEFT,
    ORANGE,
    RED,
    RIGHT,
    UP,
    UR,
    WHITE,
    YELLOW,
    config,
    FadeIn,
    FadeOut,
    Indicate,
    LaggedStart,
    MathTex,
    MovingCamera,
    ORIGIN,
    ReplacementTransform,
    RoundedRectangle,
    Scene,
    Square,
    AnimationGroup,
    Arrow,
    Create,
    GrowArrow,
    Line,
    TransformFromCopy,
    Tex,
    VGroup,
    Write,
    tempconfig,
)
from manim.animation.animation import Wait  # noqa: E402
from manim_voiceover import VoiceoverScene  # noqa: E402

from flowviz.backends import get_backends  # noqa: E402
from pandas_scenes import TABLE_COLORS, TableMob  # noqa: E402
from pandas_scenes import api_name as pandas_api_name  # noqa: E402


def mpl_api_name(op: str) -> str:
    """How the call is written: ax.bar, plt.subplots, df.plot (as the flash cards name it)."""
    from flowviz.flashcards import _call

    backend = get_backends()["mpl"]
    return _call(backend, backend.ops[op])

REELS = HERE / "reels"
SCRIPTS = REELS / "scripts"
VOICE_CACHE = REELS / "voice_cache"
OUT_ROOT = R.ROOT / "frontend" / "public" / "reels"
PILOT = {"torch": ["matmul", "sum", "reshape", "add", "transpose", "cat", "argmax", "unsqueeze"],
         "numpy": ["where", "repeat"],
         "pandas": ["groupby_agg", "merge", "pivot_table", "melt", "filter_rows", "sort_values", "fillna", "rolling_mean"],
         "mpl": ["bar", "hist", "imshow"]}
ORDER = ["hook", "call", "demo", "shape", "gotcha", "reveal", "outro"]  # hook = quiz question, reveal = its answer

VOICES = {"torch": "onwK4e9ZLuTAKqWW03F9",  # Daniel: British male
          "numpy": "onwK4e9ZLuTAKqWW03F9",
          "pandas": "onwK4e9ZLuTAKqWW03F9",
          "mpl": "onwK4e9ZLuTAKqWW03F9"}  # Daniel for every reel (male voice only)
VOICE_MODEL = "eleven_multilingual_v2"
WPS, MIN_SEG = 2.6, 2.5  # silent mode: estimated speech rate, shortest segment
GAP = 0.35  # breath after each segment
TAIL = 0.8  # hold the outro card after the last word

# Portrait frame, 9:16, 14 units wide. During the demo and shape segments the camera zooms in on the op's
# stage as far as its measured extent allows (small scenes are shown big); the chrome (brand, call, rule,
# caption) is scaled with the camera so it stays put on screen.
MIN_FRAME_W, MAX_FRAME_W = 6.0, 14.0
STAGE_MARGIN = 0.45
ZOOM_SEGMENTS = ("demo", "shape")


def set_frame(width: float):
    global FRAME_W, FRAME_H, HALF_H, U, TEXT_W, BRAND_Y, CALL_Y, RULE_Y, CAPTION_Y, STAGE_BOTTOM
    FRAME_W = width
    FRAME_H = width * 16 / 9
    HALF_H = FRAME_H / 2
    U = width / 14
    TEXT_W = 12.6 * U  # widest text block
    # vertical layout (y), top to bottom; the op's stage keeps its own coordinates around y = 0
    BRAND_Y = HALF_H - 1.4 * U
    CALL_Y = HALF_H - 3.0 * U
    RULE_Y = HALF_H - 4.9 * U
    CAPTION_Y = -8.0 * U
    STAGE_BOTTOM = -6.7 * U  # the stage (animation) band ends here; it starts under the rule (self.stage_top)


set_frame(MAX_FRAME_W)
BAR_COLOR = "0x58C4DD"  # manim BLUE

REEL_BG = "#000000"
R.BG = REEL_BG  # pure black reels (this process only; the landscape videos keep render.py's navy)

# The landscape scene's middle band, given a little more height (portrait has room to spare).
R.MATS_MAX_H = 4.4
R.MATS_Y = 0.9
R.EQ_Y = -2.6
R.EQ_FONT = 64

# script text may use a few more symbols than the lessons do (this process only)
R.UNICODE_MATH.update({"≈": r"$\approx$", "≠": r"$\ne$", "∈": r"$\in$", "±": r"$\pm$", "⁻": r"$^-$", "¹": r"$^1$"})

ALLOW_OVERLAP = False
STAGES = ("shape_stage", "reduce_shape_stage", "move_shape_stage", "contract_shape_stage", "select_shape_stage",
          "window_shape_stage")


# ---- script & voice ------------------------------------------------------------------------------


def load_script(backend: str, op: str) -> dict:
    path = SCRIPTS / backend / f"{op}.json"
    script = json.loads(path.read_text())
    ids = [s["id"] for s in script["segments"]]
    if ids != ORDER:
        raise SystemExit(f"{path}: segments must be {ORDER}, got {ids}")
    return script


def words(text: str) -> int:
    return len(text.split())


def estimate(text: str) -> float:
    return max(MIN_SEG, words(text) / WPS)


def voice_key() -> bool:
    """Load backend/.env; True when an ElevenLabs key is available (the key itself is never printed)."""
    try:
        from dotenv import load_dotenv

        load_dotenv(R.ROOT / "backend" / ".env")
    except ImportError:
        pass
    key = os.environ.get("ELEVENLABS_API_KEY") or os.environ.get("ELEVEN_API_KEY")
    if key:
        os.environ.setdefault("ELEVEN_API_KEY", key)  # the name the elevenlabs SDK reads
    return bool(key)


def voice_for(script: dict) -> str:
    """The script's own "voice_id", else the backend's default voice."""
    return script.get("voice_id") or VOICES[script["backend"]]


def speech_service(voice_id: str):
    from elevenlabs import Voice
    from manim_voiceover.services.elevenlabs import ElevenLabsService

    class FixedVoiceService(ElevenLabsService):
        """ElevenLabsService with the voice given by id directly (no voices() listing, no silent fallback
        to another voice); voice settings stay the voice's defaults."""

        def _select_voice(self, voice_name, voice_id):
            return Voice(voice_id=voice_id)

    VOICE_CACHE.mkdir(parents=True, exist_ok=True)
    # the cache key is the text plus model and voice (id), so a voice change never reuses another voice's audio
    return FixedVoiceService(voice_id=voice_id, model=VOICE_MODEL, transcription_model=None, cache_dir=str(VOICE_CACHE))


# ---- text helpers ----------------------------------------------------------------------------------


def caption_tex(text: str) -> str:
    """Caption text -> Tex: `code` in typewriter, everything else escaped."""
    return R.md_to_tex(text, angles=True)


def wrapped(text: str, font_size: float, width: float | None = None, color=WHITE, bold: bool = True, max_lines: int = 3):
    """A centred Tex block, broken into balanced lines so it fits `width` (then scaled down if still too wide)."""
    width = width or TEXT_W
    wrap = (lambda s: r"\textbf{" + s + "}") if bold else (lambda s: s)
    toks = re.split(r"(`[^`]+`)", text)
    pieces = []
    for t in toks:
        pieces += [t] if t.startswith("`") else t.split()
    pieces = [p for p in pieces if p]

    def make(lines):
        body = r"\\".join(wrap(caption_tex(" ".join(line))) for line in lines)
        return Tex(r"\begin{tabular}{c}" + body + r"\end{tabular}", font_size=font_size, color=color)

    mob = make([pieces])
    n = 1
    while mob.width > width and n < min(max_lines, len(pieces)):
        n += 1
        total = sum(len(p) for p in pieces) + len(pieces)
        lines, cur, acc = [], [], 0
        for p in pieces:
            if cur and acc + len(p) / 2 > total * (len(lines) + 1) / n:
                lines.append(cur)
                cur = []
            cur.append(p)
            acc += len(p) + 1
        lines.append(cur)
        mob = make(lines)
    if mob.width > width:
        mob.scale_to_fit_width(width)
    return mob


def logo(size: float = 0.34):
    """MatrixView mark: a 3x3 grid in the tensor colours."""
    cols = [BLUE, GREEN, YELLOW]
    g = VGroup()
    for r in range(3):
        for c in range(3):
            sq = Square(side_length=size).set_stroke(cols[(r + c) % 3], 2).set_fill(cols[(r + c) % 3], opacity=0.55 if r == c else 0.2)
            g.add(sq.move_to([c * size * 1.12, -r * size * 1.12, 0]))
    return g


def brand(font_size: float = 44, size: float = 0.22):
    name = Tex(r"\textbf{Matrix}\textbf{View}", font_size=font_size)
    name[0][:6].set_color(WHITE)
    name[0][6:].set_color(BLUE)
    return VGroup(logo(size), name).arrange(RIGHT, buff=0.3)


# ---- shapes, big ------------------------------------------------------------------------------------

ENTRY_SCALE = 1.3  # matrix entries in the demo, relative to render.py
LABEL_FONT = 60  # matrix names and shapes in the demo: ~0.42 units tall, >= 48 px once the camera zooms in
CARD_FONT = 84
SMALL_FONT = 76  # smallest text in a reel: ~0.52 units, >= 40 px at 1080 wide
TEXT_DIM = "#D9D9D9"  # secondary text: 85% white on black
PASTEL = ["#9db8f5", "#9fd8b4", "#c9b2f5"]  # input cells: soft blue, green, purple (as the app, for a dark page)
PASTEL_OUT = "#e8bf96"  # out cells: soft tan  # the shape card is shown unzoomed: ~0.55 units, ~45 px digits / ~60 px with brackets


def axis_color(axis: int) -> str:
    """Per-axis colour, as in render.py's shape blocks (axis 0, 1, 2 ...)."""
    return R.AXIS_COLORS[axis % 3]


def shape_label(shape: list[int], font: float) -> tuple:
    """MathTex "(2, 3)" with each size in its axis colour; returns (mobject, [size mobjects])."""
    parts = ["("]
    for i, v in enumerate(shape):
        parts += ([","] if i else []) + [str(v)]
    parts.append(",)" if len(shape) == 1 else ")")
    m = MathTex(*parts, font_size=font, color=GREY_A)
    sizes = [m[1 + 2 * i] for i in range(len(shape))]
    for i, d in enumerate(sizes):
        d.set_color(axis_color(i))
    return m, sizes


_TensorMatrix = R.TensorMatrix


class ReelTensorMatrix(_TensorMatrix):
    """render.TensorMatrix with a large axis-coloured shape label and size braces (rows on the right,
    columns underneath), so every matrix in a reel shows its shape legibly on a phone."""

    def __init__(self, t: dict, color: str, placeholder: bool = False, bracket_room: float = 0.25):
        super().__init__(t, color, placeholder=placeholder, bracket_room=bracket_room)
        VGroup(self.matrix, self.placeholders).scale(ENTRY_SCALE)  # bigger numbers; labels keep their size
        label = MathTex(R.symbol(t["name"]), color=color, font_size=LABEL_FONT * 1.1)
        dims, _ = shape_label(list(t["shape"]), LABEL_FONT)
        VGroup(label, dims).arrange(RIGHT, buff=0.22).next_to(self.matrix, UP, buff=0.3)
        for old, new in ((self.label, label), (self.shape_label, dims)):
            self.submobjects[self.submobjects.index(old)] = new
        self.label, self.shape_label = label, dims
        self.braces = VGroup()
        shape = list(t["shape"])
        if not self.tiled and shape:
            rows, cols = R.display_shape(t)
            rank = len(shape)
            b = R.Brace(self.matrix, DOWN, buff=0.08, sharpness=1.2)
            self.braces.add(b, MathTex(str(cols), font_size=LABEL_FONT, color=axis_color(rank - 1)).next_to(b, DOWN, buff=0.06))
            if rank >= 2:
                b = R.Brace(self.matrix, RIGHT, buff=0.08, sharpness=1.2)
                self.braces.add(b, MathTex(str(rows), font_size=LABEL_FONT, color=axis_color(rank - 2)).next_to(b, RIGHT, buff=0.08))
        self.add(self.braces)


R.TensorMatrix = ReelTensorMatrix  # the op scenes build their matrices through render's global


# ---- the scene -------------------------------------------------------------------------------------


class ReelVideo(VoiceoverScene, R.OpVideo):
    """OpVideo laid out for a phone, narrated segment by segment.

    pandas reels play the table scenes of pandas_scenes.py stacked vertically (portrait), in the stage band.

    Mobjects that must survive the op scene's "fade out the stage" steps (brand, call, caption) live in
    one group, `self.title`, which those steps already leave alone; `self.rule` sits in the top band."""

    def __init__(self, *args, script: dict, measure: bool = False, natural: dict | None = None,
                 durations: dict | None = None, voice: bool = False, extents: dict | None = None, **kwargs):
        super().__init__(*args, camera_class=MovingCamera, **kwargs)
        self.script = script
        self.seg = {s["id"]: s for s in script["segments"]}
        self.measure = measure
        self.natural = natural if natural is not None else {}  # seg -> [anim seconds, wait seconds]
        self.durations = durations or {}  # seg -> seconds (silent mode)
        self.voice = voice
        self.phase = None
        self.factor = (1.0, 1.0)
        self.pending_stage = None
        self.timeline: dict[str, list[float]] = {}  # seg -> [start, end] seconds in the rendered video
        self.cap = None
        self.extents = extents if extents is not None else {}  # seg -> [|x|, top, -bottom] of the stage
        self.view = (1.0, 0.0, 0.0)
        self.snapshots: dict = {}  # seg -> ([(name, box)] chrome, [(name, box)] stage) at the segment's end
        self.stage_top = RULE_Y - 1.0

    portrait = True  # pandas table scenes stack their tables

    def pd_band(self) -> tuple[float, float, float]:
        """pandas scenes: the stage band between the rule and the caption."""
        top, bottom = self.stage_top - 0.2 * U, STAGE_BOTTOM + 0.2 * U
        return TEXT_W, top - bottom, (top + bottom) / 2

    # ---- timing ----------------------------------------------------------------------------

    def play(self, *args, **kwargs):
        if not self.measure:
            return super().play(*args, **kwargs)
        # measuring: apply the animations instantly and add up how long they would take
        kwargs.pop("subcaption", None)
        anims = Scene.compile_animations(self, *args, **kwargs)
        rt = self.get_run_time(anims)
        slot = self.natural.setdefault(self.phase, [0.0, 0.0])
        slot[1 if all(isinstance(a, Wait) for a in anims) else 0] += rt
        self.add_mobjects_from_animations(anims)
        for a in anims:
            a._setup_scene(self)
            a.begin()
        for a in anims:
            a.finish()
            a.clean_up_from_scene(self)
        if self.phase in ZOOM_SEGMENTS:  # how far does the op's stage reach?
            ext = self.extents.setdefault(self.phase, [9e9, -9e9, 9e9, -9e9])  # x lo, x hi, y lo, y hi
            for m in self.mobjects:
                if m is self.title or m is self.rule or not m.get_family() or (m.get_width() == 0 and m.get_height() == 0):
                    continue
                ext[0] = min(ext[0], m.get_left()[0])
                ext[1] = max(ext[1], m.get_right()[0])
                ext[2] = min(ext[2], m.get_bottom()[1])
                ext[3] = max(ext[3], m.get_top()[1])

    def compile_animations(self, *args, **kwargs):
        anims = super().compile_animations(*args, **kwargs)
        if not self.measure:
            fa, fw = self.factor
            for a in anims:
                a.run_time *= fw if isinstance(a, Wait) else fa
        return anims

    def fit(self, seg: str, target: float) -> tuple[float, float]:
        """(animation factor, wait factor) so the segment's natural timing fills `target` seconds."""
        A, W = self.natural.get(seg, [0.0, 0.0])
        target = max(target - 0.2, 0.5)  # slack for frame rounding
        if A + W <= 0:
            return 1.0, 1.0
        if A + W <= target:  # too short: slow down a little, the rest is a hold at the end
            k = min(1.25, target / (A + W))
            return k, k
        if A + 0.35 * W <= target:  # too long: trim pauses first
            return 1.0, (target - A) / W if W else 1.0
        return max(0.3, (target - 0.35 * W) / A), 0.35

    def view_for(self, seg: str) -> tuple[float, float, float]:
        """(zoom, centre x, centre y) of the camera that fits the segment's whole stage into the band between
        the top band and the caption, as large as possible (zoom = frame width / 14; < 1 is zoomed in)."""
        if seg not in ZOOM_SEGMENTS or seg not in self.extents:
            return 1.0, 0.0, 0.0
        xlo, xhi, ylo, yhi = self.extents[seg]
        top, bottom = self.stage_top, STAGE_BOTTOM
        z = max((xhi - xlo + 2 * STAGE_MARGIN) / FRAME_W, (yhi - ylo + 2 * STAGE_MARGIN) / (top - bottom))
        z = min(1.0, max(MIN_FRAME_W / FRAME_W, z))
        cx = (xlo + xhi) / 2
        cy = (ylo + yhi) / 2 - z * (top + bottom) / 2  # the stage's centre lands on the band's centre
        if z == 1.0:
            cx, cy = 0.0, 0.0
        return z, cx, cy

    def set_view(self, view: tuple[float, float, float]):
        """Point the camera (instantly: called while the stage is empty) and keep the chrome put on screen."""
        if self.measure:  # measuring works in unzoomed coordinates throughout
            return
        z, cx, cy = view
        oz, ox, oy = self.view
        if abs(z - oz) < 1e-6 and abs(cx - ox) < 1e-6 and abs(cy - oy) < 1e-6:
            return
        frame = self.camera.frame
        frame.scale(z / oz)
        frame.move_to([cx, cy, 0])
        for m in (self.title, self.rule):
            m.shift([-ox, -oy, 0]).scale(z / oz, about_point=ORIGIN).shift([cx, cy, 0])
        self.view = (z, cx, cy)

    def chrome(self, mob):
        """A new chrome mobject, laid out for the unzoomed frame, placed for the current view."""
        z, cx, cy = self.view
        return mob.scale(z, about_point=ORIGIN).shift([cx, cy, 0])

    # ---- overlap check -------------------------------------------------------------------------

    @staticmethod
    def visible(m) -> bool:
        return any(sm.get_fill_opacity() > 0.05 or (sm.get_stroke_opacity() > 0.05 and sm.get_stroke_width() > 0)
                   for sm in m.family_members_with_points())

    @staticmethod
    def box(m):
        return (m.get_left()[0], m.get_bottom()[1], m.get_right()[0], m.get_top()[1])

    def boxes(self):
        chrome = [(f"chrome:{type(m).__name__}", self.box(m)) for m in [*self.title.submobjects, self.rule]
                  if m.has_points() or m.submobjects if self.visible(m)]
        def thin(m):
            return all(isinstance(sm, (Line, R.ArrowTip if hasattr(R, "ArrowTip") else Line)) or type(sm).__name__.endswith("Tip")
                       for sm in m.family_members_with_points())
        stage = [(type(m).__name__, self.box(m)) for m in self.mobjects
                 if m is not self.title and m is not self.rule and m.get_family() and self.visible(m) and not thin(m)]
        return chrome, stage

    def overlaps(self, tol: float = 0.06) -> list[str]:
        """Pairwise overlaps between the visible things on screen at the end of each segment (on-screen units,
        frame 14 wide: 0.06 is ~5 px). A box fully inside another (an entry in its matrix) is intended."""
        problems = []
        band = (-FRAME_W / 2, STAGE_BOTTOM - 0.05, FRAME_W / 2, self.stage_top + 0.05)
        for seg, (chrome, stage) in self.snapshots.items():
            z, cx, cy = self.view_for(seg)
            on_screen = [(n, ((b[0] - cx) / z, (b[1] - cy) / z, (b[2] - cx) / z, (b[3] - cy) / z)) for n, b in stage]
            items = chrome + on_screen
            for n, b in on_screen:
                if seg not in ("hook", "outro") and (b[0] < band[0] - tol or b[2] > band[2] + tol or b[1] < band[1] - tol or b[3] > band[3] + tol):
                    problems.append(f"{seg}: {n} leaves the stage band {tuple(round(v, 2) for v in b)}")
            for i in range(len(items)):
                for j in range(i + 1, len(items)):
                    (n1, a), (n2, b) = items[i], items[j]
                    w = min(a[2], b[2]) - max(a[0], b[0])
                    h = min(a[3], b[3]) - max(a[1], b[1])
                    if w <= tol or h <= tol:
                        continue
                    inside = lambda p, q: p[0] >= q[0] - tol and p[1] >= q[1] - tol and p[2] <= q[2] + tol and p[3] <= q[3] + tol  # noqa: E731
                    if inside(a, b) or inside(b, a):
                        continue
                    problems.append(f"{seg}: {n1} overlaps {n2} by {w:.2f} x {h:.2f}"
                                    + (f"  [{tuple(round(v, 2) for v in a)} / {tuple(round(v, 2) for v in b)}]" if os.environ.get("REEL_DEBUG") else ""))
        return problems

    def run_segment(self, seg: str):
        self.phase = seg
        fn = getattr(self, f"seg_{seg}")
        if self.measure:
            fn()
            self.snapshots[seg] = self.boxes()
            return
        start = float(self.renderer.time)
        if self.voice:
            with self.voiceover(text=self.seg[seg]["text"]) as tracker:
                dur = tracker.duration + (TAIL if seg == "outro" else GAP)
                self.factor = fac = self.fit(seg, dur)
                fn()
                self.pad_to(start + dur)
        else:
            dur = self.durations[seg]
            self.factor = fac = self.fit(seg, dur)
            fn()
            self.pad_to(start + dur)
        self.timeline[seg] = [round(start, 3), round(float(self.renderer.time), 3)]
        A, W = self.natural.get(seg, [0, 0])
        print(f"    {seg:6s} {start:6.2f}s +{dur:5.2f}s  natural {A:5.1f}+{W:4.1f}s  x{fac[0]:.2f}/{fac[1]:.2f}",
              flush=True)

    def pad_to(self, t: float):
        self.factor = (1.0, 1.0)
        rest = t - float(self.renderer.time)
        if rest > 1 / config["frame_rate"]:
            self.wait(rest)

    # ---- the op scene, adapted -------------------------------------------------------------

    def caption(self, text: str, wait: float = 0.9):
        """The op scene's own captions are replaced by the reel's big segment captions: keep the beat only."""
        self.wait(0.4 + 0.6 * wait)

    def layout(self, pieces: list, allow_stack: bool = False):
        """Elementwise (broadcast) scenes: inputs on one line, "= out" on the next, so the phone can zoom in."""
        if self.op in R.MOVE_OPS and allow_stack and len(pieces) >= 3 and isinstance(pieces[-2], MathTex):
            row = VGroup(*pieces).copy().arrange(RIGHT, buff=0.55)
            if row.width > 9.0:  # wide: inputs on top, the arrow turned down, the output below
                arrow = pieces[-2].rotate(-R.PI / 2)
                rows = VGroup(VGroup(*pieces[:-2]).arrange(RIGHT, buff=0.55), arrow, pieces[-1]).arrange(DOWN, buff=0.35)
                rows.scale(min(1.0, R.MATS_MAX_W / rows.width, 7.0 / rows.height))
                rows.move_to([0, R.EQ_Y + 0.8 + rows.height / 2, 0])
                return VGroup(*pieces)
        if self.op == "matmul" and len(pieces) == 4:  # a  b  over  = out (the scene then widens the a-b gap)
            a, b, eq, out = pieces
            rows = VGroup(VGroup(a, b).arrange(RIGHT, buff=0.8), VGroup(eq, out).arrange(RIGHT, buff=0.4)).arrange(DOWN, buff=0.4)
            rows.move_to([0, R.EQ_Y + 0.9 + rows.height / 2, 0])
            return VGroup(*pieces)
        if self.op not in R.BROADCAST_OPS or len(pieces) < 5:
            return super().layout(pieces, allow_stack)
        top, bottom = pieces[:3], pieces[3:]
        lead = None
        if isinstance(bottom[0], MathTex) and bottom[0].tex_string == ",":  # where: ", y -> out" drops its comma
            lead = bottom[0].set_opacity(0)
            bottom = bottom[1:]
        rows = VGroup(VGroup(*top).arrange(RIGHT, buff=0.55), VGroup(*bottom).arrange(RIGHT, buff=0.55)).arrange(DOWN, buff=0.7)
        rows.scale(min(1.0, R.MATS_MAX_W / rows.width, 7.0 / rows.height))
        rows.move_to([0, R.EQ_Y + 0.8 + rows.height / 2, 0])
        if lead is not None:
            lead.move_to(bottom[0])
        return VGroup(*pieces)

    def move_in_place_axis(self):
        """unsqueeze / squeeze in a reel: input and output side by side at their real shapes, values travel."""
        x = self.mats[self.inputs[0]["id"]]
        out = self.mats["o0"]
        row = self.layout([x, MathTex(r"\longrightarrow", font_size=48), out])
        self.show_mats(row)
        self.move_examples(self.pick_examples())
        self.fly_rest()
        self.wait(1.0)

    def body_matmul(self):
        a, b, out = self.build_mats()
        eq = MathTex("=", font_size=48)
        row = self.layout([a, b, eq, out])
        self.show_mats(row)
        self.caption("", wait=0.4)
        _, cols_a = R.display_shape(a.t)
        _, cols_b = R.display_shape(b.t)
        for flat in range(min(self.out["size"], 3)):
            i, j = divmod(flat, cols_b)
            row_rect = R.SurroundingRectangle(VGroup(*[a.entry(i * cols_a + k) for k in range(cols_a)]), color=BLUE, buff=0.1)
            col_rect = R.SurroundingRectangle(VGroup(*[b.entry(k * cols_b + j) for k in range(cols_a)]), color=GREEN, buff=0.1)
            self.play(FadeIn(row_rect), FadeIn(col_rect), run_time=0.6)
            self.explain(flat, "full" if flat == 0 else "fast")
            self.play(FadeOut(row_rect), FadeOut(col_rect), run_time=0.4)
        self.quick_fill(list(range(self.out["size"])))

    def body_broadcast(self):
        """render.OpVideo.body_broadcast, with the stretched tensor's head and braces fitted for the reel."""
        self.shape_stage()
        osh = self.out["shape"]
        mats = self.build_mats()
        ins, out = mats[:-1], mats[-1]
        if self.op == "where":  # mask cells take their colour from the tensor they pick
            cond = self.mats[self.inputs[0]["id"]]
            for e, v in zip(cond.entries, self.inputs[0]["data"]):
                e.set_color(R.BLUE if v else R.GREEN)
        if self.op == "masked_fill":
            mask = self.mats[self.inputs[1]["id"]]
            for e, v in zip(mask.entries, self.inputs[1]["data"]):
                e.set_color(R.GOLD if v else R.GREY_B)

        # Lay out with the broadcast tensors at their stretched size, so nothing moves later.
        stretch = {}
        slots = []
        for tm in ins:
            if list(tm.t["shape"]) != list(osh):
                sm, home = self.stretched_matrix(tm, osh)
                stretch[tm.t["id"]] = (sm, home)
                head = VGroup(tm.label.copy(), tm.shape_label.copy()).arrange(RIGHT, buff=0.15)
                slots.append(VGroup(head, sm).arrange(DOWN, buff=0.25))
            else:
                slots.append(tm)
        sym = R.BROADCAST_OPS.get(self.op)
        pieces = []
        for i, slot in enumerate(slots):
            if i:
                pieces.append(MathTex(sym if sym else ",", font_size=48))
            pieces.append(slot)
        pieces += [MathTex(r"=" if sym else r"\rightarrow", font_size=48), out]
        row = self.layout(pieces)
        for tm, slot in zip(ins, slots):
            if tm.t["id"] in stretch:
                sm = stretch[tm.t["id"]][0]
                # same type size as the stretched grid, with the tensor's own values on their home cells
                # reel: the size braces belong to the tensor's own small shape, not to the stretched grid
                if getattr(tm, "braces", None) is not None and tm.braces in tm.submobjects:
                    tm.remove(tm.braces)
                tm.scale(sm.get_entries()[0].height / tm.entries[0].height)
                tm.shift(sm.get_entries()[0].get_center() - tm.entries[0].get_center())
                head = VGroup(tm.label, tm.shape_label)
                head.scale(slot[0].height / head.height)  # exactly the stand-in head's size and place
                head.shift(slot[0].get_center() - head.get_center())
        stand_ins = [sl for sl, tm in zip(slots, ins) if sl is not tm]
        visible = [m for m in pieces if not any(m is sl for sl in stand_ins)] + [tm for tm in ins if tm.t["id"] in stretch]
        self.play(LaggedStart(*[FadeIn(m, shift=0.3 * DOWN) for m in visible], lag_ratio=0.2), run_time=1.6)
        self.caption(self.md(self.note) if self.note else r"Now the values.", wait=0.4)

        # broadcast: the smaller tensor's own entries move home, ghost copies slide out to fill the grid
        tag = VGroup()
        for tm in ins:
            if tm.t["id"] not in stretch:
                continue
            sm, home = stretch[tm.t["id"]]
            ents = list(sm.get_entries())
            own_r, own_c = R.as2d(tm.t["shape"])
            rows, cols = R.as2d(osh)
            homes = [i for i in range(len(ents)) if (i // cols) < own_r and (i % cols) < own_c]
            ghosts = [i for i in range(len(ents)) if i not in homes]
            self.play(ReplacementTransform(tm.matrix.get_brackets(), sm.get_brackets()),
                      *[ReplacementTransform(tm.entries[home[i]], ents[i]) for i in homes], run_time=1.0)
            for i in ghosts:
                ents[i].set_opacity(0.45)
            # copies slide down (rows) or across (columns) from their home entry
            self.play(LaggedStart(*[TransformFromCopy(ents[self.home_index(i, own_r, own_c, cols)], ents[i]) for i in ghosts],
                                  lag_ratio=0.06), run_time=1.8)
            lbl = Tex(r"broadcast", font_size=26, color=R.GREY_B).next_to(sm, DOWN, buff=0.15)
            tag.add(lbl)
            self.play(FadeIn(lbl, shift=0.1 * UP), run_time=0.5)
            stretch[tm.t["id"]] = (sm, home, ents)
        self.wait(0.4)

        # sources: an input's value for out position f is its stretched entry there
        def at(tid, flat, out_flat):
            if tid in stretch:
                return stretch[tid][2][out_flat]
            return None

        self.source_override = at
        pool = []
        for tm in ins:
            pool += stretch[tm.t["id"]][2] if tm.t["id"] in stretch else tm.entries
        self.pool = pool
        self.origin = lambda tid, out_flat: (stretch[tid][2][self.home_index(out_flat, *R.as2d(self.mats[tid].t["shape"]), R.as2d(osh)[1])]
                                             if tid in stretch else None)

        n = self.out["size"]
        if self.op == "where":
            self.caption(r"The mask picks per cell: \textbf{T} takes $x$, \textbf{F} takes $y$.", wait=0.3)
        elif self.op == "masked_fill":
            self.caption(r"Where the mask is \textbf{T}, the value overwrites $x$; elsewhere $x$ is kept.", wait=0.3)
        firsts = self.first_entries(n, osh)
        for step, k in enumerate(firsts):
            self.explain(k, "full" if step == 0 else "fast")
        self.sweep_rows([k for k in range(n) if k not in firsts])
        self.play(FadeOut(tag), run_time=0.4)
        if self.op == "masked_fill":
            self.caption(r"Masked cells now hold the fill value; the rest are unchanged.", wait=1.2)
        elif self.op == "where":
            self.caption(r"Every cell came from exactly one of $x$ or $y$.", wait=1.2)
        elif self.op in ("maximum", "minimum"):
            other = r"\texttt{np.max}" if self.op == "maximum" else r"\texttt{np.min}"
            self.caption(rf"\texttt{{{self.nm(self.op)}}} compares pairs element by element --- unlike {other}, which reduces an axis.",
                         wait=1.2)
        elif self.op == "mod":
            self.caption(r"Each remainder takes the sign of the divisor $y$, like Python's \texttt{\%}.", wait=1.2)
        else:
            self.caption(rf"The smaller {self.TENSOR} was reused --- never actually copied in memory.", wait=1.2)

    def setup_fn(self):
        super().setup_fn()
        if self.fn is not None and not self.np:  # torch lesson values can run off the landscape window too
            self.fn = R.fit_window(self.fn, [float(v) for v in self.inputs[0]["data"]],
                                   [float(v) for v in self.out["data"] if isinstance(v, (int, float)) and not isinstance(v, bool)])

    def body_function(self):
        """Elementwise functions, portrait: x -> out on top, the curve big underneath, the equation below it.
        The landscape scene's steps are kept (render.OpVideo.body_function); only the layout differs."""
        fn = self.fn
        x, out = self.build_mats()
        graph, axes, curve, extras = self.build_graph(fn)
        band_top, band_bottom = self.stage_top - 0.3, STAGE_BOTTOM + 0.2
        eq_room = 1.5  # the equation under the graph
        # x -> out side by side (stacking them leaves the graph too small)
        arrow = VGroup(MathTex(r"\longrightarrow", color=fn.color, font_size=72), MathTex("f", color=fn.color, font_size=48))
        arrow[1].next_to(arrow[0], UP, buff=0.05)
        left = VGroup(x, arrow, out).arrange(RIGHT, buff=0.45)
        left.scale(min(1.6, TEXT_W / left.width, 3.4 / left.height))
        graph.scale(min(TEXT_W * 0.95 / graph.width, (band_top - band_bottom - left.height - 0.7 - eq_room) / graph.height))
        stack = VGroup(left, graph).arrange(DOWN, buff=0.7)
        stack.move_to([0, band_top - stack.height / 2, 0])
        old_eq_y = R.EQ_Y
        R.EQ_Y = graph.get_bottom()[1] - eq_room / 2
        try:
            self._function_steps(fn, x, axes, curve, extras, left, graph)
        finally:
            R.EQ_Y = old_eq_y

    def _function_steps(self, fn, x, axes, curve, extras, left, graph):
        self.play(LaggedStart(FadeIn(left, shift=0.3 * DOWN), Create(axes), FadeIn(graph[1]), lag_ratio=0.3), run_time=1.8)
        self.play(Create(curve), run_time=1.6)
        self.play(FadeIn(extras), run_time=0.6)
        self.caption(fn.caption, wait=1.0)
        if fn.character == "kink":
            flat = Line(axes.c2p(fn.x_range[0], 0), axes.c2p(0, 0), color=YELLOW, stroke_width=8)
            self.play(Create(flat), run_time=0.8)
            self.play(FadeOut(flat), run_time=0.6)
        xt, ot = self.inputs[0], self.out
        xs_txt, os_txt = R.entry_texts(xt), R.entry_texts(ot)

        def yval(k):
            v = ot["data"][k]
            return float(v) if not isinstance(v, bool) else (1.0 if v else 0.0)

        def value_tex(k):
            if ot["dtypeKind"] == "bool":
                return r"\mathrm{True}" if ot["data"][k] else r"\mathrm{False}"
            return os_txt[k]

        self.caption("", wait=0.2)
        dots = VGroup()
        n = ot["size"]
        order = self.function_order(n)
        for step, k in enumerate(order[:3]):
            dots.add(self.through_curve(k, x, axes, fn, xs_txt[k], value_tex(k), float(xt["data"][k]), yval(k),
                                        "full" if step < 2 else "fast"))
        rest = [k for k in range(n) if k not in order[:3]]
        if rest:
            self.caption("", wait=0)
            new = VGroup(*[R.Dot(axes.c2p(float(xt["data"][k]), yval(k)), color=YELLOW, radius=0.06) for k in rest])
            self.play(LaggedStart(*[R.GrowFromCenter(d) for d in new], lag_ratio=0.12), run_time=1.4)
            dots.add(*new)
            self.quick_fill(list(range(n)))
        self.caption("", wait=1.2)
        # the graph and its dots are one picture (dots sit on the curve on purpose): one object for the check
        plot = VGroup(graph, dots)
        self.remove(*plot.get_family())
        self.add(plot)

    def equation(self, flat: int, mode: str):
        mob, toks = super().equation(flat, mode)
        return self.fit_width(mob), toks

    def value_equation(self, flat: int):
        return self.fit_width(super().value_equation(flat))

    @staticmethod
    def fit_width(mob):
        if mob.width > FRAME_W - 1.0:
            mob.scale_to_fit_width(FRAME_W - 1.0).set_x(0)
        return mob

    def _stage(self, name: str, *args):
        if self.phase == "demo":  # shapes are told in their own segment, after the demo
            self.pending_stage = (name, args)
            return None
        return getattr(R.OpVideo, name)(self, *args)

    def shape_stage(self):
        return self._stage("shape_stage")

    def reduce_shape_stage(self, d):
        return self._stage("reduce_shape_stage", d)

    def move_shape_stage(self):
        return self._stage("move_shape_stage")

    def contract_shape_stage(self):
        return self._stage("contract_shape_stage")

    def select_shape_stage(self):
        return self._stage("select_shape_stage")

    def window_shape_stage(self):
        return self._stage("window_shape_stage")

    def clear_stage(self, run_time: float = 0.6):
        stage = [m for m in self.mobjects if m is not self.title and m is not self.rule]
        if stage:
            self.play(*[FadeOut(m) for m in stage], run_time=run_time)

    def set_caption(self, text: str | None):
        """Swap the big lower-third caption (inside self.title, so never through FadeOut/remove)."""
        old = self.cap
        if old is not None:
            self.play(old.animate.set_opacity(0).shift(0.25 * UP), run_time=0.25)
            self.title.remove(old)
            self.cap = None
        if text:
            new = self.chrome(wrapped(text, 84 * U, color=WHITE).move_to([0, CAPTION_Y, 0]))
            target = new.copy().set_color(WHITE).set_opacity(1)
            new.set_opacity(0).shift(0.25 * DOWN)
            self.title.add(new)
            self.cap = new
            self.play(new.animate.become(target), run_time=0.35)

    # ---- segments ----------------------------------------------------------------------------

    def construct(self):
        if self.voice and not self.measure:
            self.set_speech_service(speech_service(voice_for(self.script)), create_subcaption=False)
        self.setup_fn()
        self.title = VGroup()
        self.add(self.title)
        for seg in ORDER:
            self.run_segment(seg)

    def api_name(self) -> str:
        if self.lib == "mpl":
            return mpl_api_name(self.name)
        if self.lib == "pandas":
            return pandas_api_name(self.name)
        if self.np:
            from flowviz.backends.numpy_backend import API_NAMES

            return API_NAMES.get(self.name, f"numpy.{self.name}").replace("numpy.", "np.", 1)
        return f"torch.{self.name}"

    def quiz_card(self, seg: dict):
        """The question and its A/B/C(/D) cards, fitted into the stage band. Returns (card, question, [cards])."""
        q = wrapped(seg["question"], 84 * U, color=WHITE)
        cards = VGroup()
        for i, choice in enumerate(seg["choices"]):
            text = wrapped(choice, 76 * U, color=WHITE, bold=False, max_lines=2)
            badge_txt = Tex(r"\textbf{" + "ABCD"[i] + "}", font_size=70 * U, color=WHITE)
            badge = VGroup(R.Circle(radius=0.42 * U).set_stroke(GREY_B, 3).set_fill(GREY_B, 0.15), badge_txt)
            row = VGroup(badge, text).arrange(RIGHT, buff=0.45 * U)
            box = RoundedRectangle(corner_radius=0.25 * U, width=TEXT_W, height=max(row.height + 0.55 * U, 1.35 * U))
            box.set_stroke(GREY_B, 3).set_fill(WHITE, 0.04)
            row.move_to(box).align_to(box, LEFT).shift(0.35 * U * RIGHT)
            cards.add(VGroup(box, row))
        cards.arrange(DOWN, buff=0.3 * U)
        card = VGroup(q, cards).arrange(DOWN, buff=0.7 * U)
        top, bottom = self.stage_top - 0.2 * U, STAGE_BOTTOM + 0.2 * U
        card.scale(min(1.35, TEXT_W / card.width, (top - bottom) / card.height))
        card.move_to([0, (top + bottom) / 2, 0])
        return card, q, cards

    def seg_hook(self):
        """Open on the quiz: brand and op name in the top band, the question and its choices in the stage."""
        b = brand(56 * U, 0.28 * U).move_to([0, BRAND_Y, 0])
        name = Tex(r"\texttt{" + R.tex_escape(self.api_name()) + "}", font_size=96 * U, color=YELLOW)
        if name.width > TEXT_W:
            name.scale_to_fit_width(TEXT_W)
        name.move_to([0, CALL_Y - 0.3 * U, 0])
        self.stage_top = name.get_bottom()[1] - 0.8 * U
        card, q, cards = self.quiz_card(self.seg["hook"])
        self.play(FadeIn(b, shift=0.2 * DOWN), FadeIn(name, shift=0.2 * DOWN), FadeIn(q, shift=0.2 * UP), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(c, shift=0.3 * RIGHT) for c in cards], lag_ratio=0.2), run_time=0.8)
        self.set_caption(self.seg["hook"]["caption"])
        self.wait(0.6)
        self.hook_card = (b, name, card)

    def seg_call(self):
        b, name, card = self.hook_card
        small = brand(44 * U, 0.22 * U).move_to([0, BRAND_Y, 0])
        code = self.result["code"]
        if self.lib == "mpl":  # matplotlib code is several lines (fig, ax = plt.subplots() first): show the
            # script's call caption, the one drawing call the Short is about
            call_seg = next(x for x in self.script["segments"] if x["id"] == "call")
            code = call_seg["caption"].strip().strip("`") if call_seg["caption"].strip().startswith("`") \
                else code.strip().splitlines()[-1]
        call = Tex(r"\texttt{" + R.tex_escape(code) + "}", font_size=68 * U)
        if call.width > TEXT_W:
            call.scale_to_fit_width(TEXT_W)
        call.move_to([0, CALL_Y, 0])
        self.play(ReplacementTransform(b, small), FadeOut(card, shift=0.3 * DOWN), run_time=0.6)
        self.remove(small)
        self.title.add(small)
        self.play(ReplacementTransform(name, call), run_time=0.8)
        self.remove(call)
        self.title.add(call)
        self.set_caption(self.seg["call"]["caption"])
        # the rule (formula) under the call, as in the landscape intro
        parts = R.rule_parts(self.op, self.result, self.lib, self.kw)
        if self.fn is not None:
            self.rule = MathTex(self.fn.rule, font_size=90 * U, color=self.fn.color)
        elif parts:
            self.rule = MathTex(*[p for p, _ in parts], font_size=90 * U)
            for mob, (_, nm) in zip(self.rule, parts):
                if nm:
                    mob.set_color(R.OUT_COLOR if nm == "out" else R.TENSOR_COLORS.get(nm, R.TEAL))
        else:
            rule = self.result["explain"]["rule"]
            self.rule = Tex(self.md(rule), font_size=64 * U) if rule else VGroup()
        if self.rule.width > TEXT_W:
            self.rule.scale_to_fit_width(TEXT_W)
        self.rule.move_to([0, RULE_Y, 0])
        self.stage_top = (self.rule.get_bottom()[1] if len(self.rule) else CALL_Y - 0.6 * U) - 0.5 * U
        if len(self.rule):
            self.play(Write(self.rule), run_time=1.2)
        # the inputs, with their shapes
        if self.lib in ("pandas", "mpl") and any(t["kind"] in ("table", "series") for t in self.inputs):
            mats = [TableMob(t, TABLE_COLORS[i % 3]) for i, t in enumerate(self.inputs)]
        else:
            mats = [R.TensorMatrix(t, self.colors[t["id"]]) for t in self.inputs]
        if not mats:  # creation ops (zeros, arange, eye, ...) take no input tensor: say so, under the rule
            note = Tex(r"no input tensor --- only arguments", font_size=SMALL_FONT, color=TEXT_DIM)
            if note.width > TEXT_W:
                note.scale_to_fit_width(TEXT_W)
            note.move_to([0, (self.stage_top + STAGE_BOTTOM) / 2, 0])
            self.play(FadeIn(note, shift=0.2 * UP), run_time=0.6)
            self.wait(1.5)
            self.play(FadeOut(note), run_time=0.5)
            return
        row = VGroup(*mats).arrange(RIGHT, buff=0.9)
        if self.lib == "pandas" and len(mats) > 1:  # tables are wide: one under the other
            row = VGroup(*mats).arrange(DOWN, buff=0.7)
        elif len(mats) > 2 and row.width > TEXT_W:  # three inputs: two rows read bigger on a phone
            row = VGroup(*mats).arrange_in_grid(cols=2, buff=(0.9, 0.6))
        row.scale(min(1.8, TEXT_W / row.width, 6.0 / row.height)).move_to([0, (self.stage_top + STAGE_BOTTOM) / 2, 0])
        self.play(LaggedStart(*[FadeIn(m, shift=0.3 * DOWN) for m in mats], lag_ratio=0.3), run_time=1.0)
        self.play(*[Indicate(m.shape_label, color=GOLD, scale_factor=1.5) for m in mats], run_time=0.9)
        self.wait(1.0)
        self.play(FadeOut(row), run_time=0.5)

    def seg_demo(self):
        self.set_caption(self.seg["demo"]["caption"])
        self.set_view(self.view_for("demo"))
        self.body()
        self.wait(0.6)

    # -- shape card: a portrait, full-width shape diagram built for the reel ---------------------------------

    def diagram(self, t: dict, fill, cell: float, numbers: bool):
        """One tensor in the app's ShapeDiagram style: pastel cells with thin dark grid lines, the name above,
        a rows bracket on the left and a columns bracket below (sizes in their axis colours), then a big
        "m x n" and "k values" underneath. 3-D: sheets stacked behind. Returns a VGroup with .cells,
        .size_labels {axis: label}, .brackets {axis: bracket line}, .name, .caption."""
        shape = list(t["shape"])
        rank = len(shape)
        rows, cols = (shape[-2], shape[-1]) if rank >= 2 else (1, shape[0] if rank else 1)
        depth = int(np.prod(shape[:-2])) if rank >= 3 else 1
        texts = R.entry_texts(t) if numbers else None
        rc = rows * cols

        def sheet(s_):  # slice s_ of the leading axes, as one grid of cells
            cs = VGroup()
            for k in range(rc):
                r, c = divmod(k, cols)
                sq = Square(side_length=cell).set_stroke(R.BG, 3).set_fill(fill, opacity=0.92)
                box = VGroup(sq.move_to([c * cell, -r * cell, 0]))
                if texts and s_ * rc + k < len(texts):
                    num = MathTex(texts[s_ * rc + k], color="#1f2937", font_size=min(cell * 0.45 / 0.0069, 64))
                    if num.width > cell * 0.8:
                        num.scale_to_fit_width(cell * 0.8)
                    box.add(num.move_to(sq))
                cs.add(box)
            return cs

        cells = sheet(0)
        sheets = {0: cells}
        g = VGroup()
        for s_ in range(min(depth, 4) - 1, 0, -1):  # sheets behind (3-D), each showing its own slice
            sheets[s_] = sheet(s_).set_opacity(0.45).shift(s_ * cell * 0.22 * (UP + RIGHT))
            g.add(sheets[s_])
        g.add(cells)
        label_font = CARD_FONT * 0.95
        size_labels, brackets = {}, {}

        def bracket(p, q, normal):
            ln = Line(p, q, stroke_width=4)
            ticks = VGroup(*[Line(e - 0.12 * normal, e + 0.12 * normal, stroke_width=4) for e in (p, q)])
            return VGroup(ln, ticks)

        tick = 0.28
        L, Rt, T, B = cells.get_left()[0], cells.get_right()[0], cells.get_top()[1], cells.get_bottom()[1]
        col_axis = rank - 1 if rank else 0
        hb = bracket(np.array([L, B - tick, 0]), np.array([Rt, B - tick, 0]), UP).set_color(axis_color(col_axis))
        hl = MathTex(str(cols), font_size=label_font, color=axis_color(col_axis)).next_to(hb, DOWN, buff=0.1)
        g.add(hb, hl)
        size_labels[col_axis], brackets[col_axis] = hl, hb
        if rank >= 2:
            vb = bracket(np.array([L - tick, T, 0]), np.array([L - tick, B, 0]), RIGHT).set_color(axis_color(rank - 2))
            vl = MathTex(str(rows), font_size=label_font, color=axis_color(rank - 2)).next_to(vb, LEFT, buff=0.12)
            g.add(vb, vl)
            size_labels[rank - 2], brackets[rank - 2] = vl, vb
        if rank >= 3:
            dl = MathTex(rf"\times {depth}", font_size=label_font * 0.8, color=axis_color(rank - 3)).next_to(g, UR, buff=0.05)
            g.add(dl)
            size_labels[rank - 3] = dl
        name = Tex(r"\texttt{" + R.tex_escape("out" if t["id"] == "o0" else t["name"]) + "}", font_size=CARD_FONT, color=WHITE)
        name.next_to(cells, UP, buff=0.22)
        if rank >= 3:
            name.next_to(g, UP, buff=0.22)
        parts = []
        for i, v in enumerate(shape):
            parts += ([r"\times"] if i else []) + [str(v)]
        if rank == 1:  # a lone "n" would just repeat the bracket's label: write the tuple "(n,)"
            dims = MathTex("(", str(shape[0]), ",)", font_size=CARD_FONT * 1.05, color=GREY_B)
            dims[1].set_color(axis_color(0))
        else:
            dims = MathTex(*(parts or [r"()"]), font_size=CARD_FONT * 1.05)
            for i in range(rank):
                dims[2 * i].set_color(axis_color(i))
                if i:
                    dims[2 * i - 1].set_color(GREY_B)
        n = int(np.prod(shape)) if shape else 1
        vals = Tex(f"{n} value" + ("s" if n != 1 else ""), font_size=SMALL_FONT, color=TEXT_DIM)
        caption = VGroup(dims, vals).arrange(DOWN, buff=0.12).next_to(g, DOWN, buff=0.25)
        whole = VGroup(name, g, caption)
        whole.cells, whole.size_labels, whole.brackets, whole.name, whole.caption = cells, size_labels, brackets, name, caption
        whole.grid = g
        whole.cell_at = lambda f: (sheets[f // rc][f % rc] if f // rc in sheets else cells[f % rc]) if rc else None
        return whole

    def card_plan(self):
        """(op label on the arrow, note shown beside it, write values in the cells?)."""
        verb = self.api_name().split(".", 1)[-1]
        if self.op in R.CONTRACT_OPS:
            return verb, None, False
        if self.op in R.REDUCE_OPS:
            d = self.reduce_dim()
            return verb + (f", {self.DIM}={d}" if d is not None else ""), None, False
        if self.op in R.MOVE_OPS:
            return verb, self.move_equation() or None, True
        return verb, None, False

    def summed_axes(self) -> set:
        """Contractions: {(input index, axis)} whose letter is summed away (outer sums nothing)."""
        if self.op not in R.CONTRACT_OPS:
            return set()
        rows, out_letters = self.contract_letters()
        gone = set()
        for n, (t, letters, shown) in enumerate(rows):
            if list(shown) != list(t["shape"]):  # drawn transposed (linear's weight): letters follow the drawing
                letters = letters[::-1]
            gone |= {(n, a) for a, ch in enumerate(letters) if ch not in out_letters}
        return gone

    def dim_sources(self) -> list:
        """For each output axis: (input index, input axis) whose size flies into it, or None (a new size)."""
        osh = list(self.out["shape"])
        R_ = len(osh)
        ins = self.inputs
        if self.op in R.CONTRACT_OPS:
            rows, out_letters = self.contract_letters()
            src = []
            for ch in out_letters:
                src.append(next(((k, letters.index(ch)) for k, (_, letters, _) in enumerate(rows) if ch in letters), None))
            return src
        if self.op in R.REDUCE_OPS:
            d = self.reduce_dim()
            if d is None:
                return []
            kept = [i for i in range(len(ins[0]["shape"])) if i != d]
            if len(kept) == R_:
                return [(0, a) for a in kept]
            return [(0, i) for i in range(R_)]
        if self.op in R.MOVE_OPS:
            src = self.axis_sources(R_, len(ins[0]["shape"]))
            return [((0, a) if a is not None and a < len(ins[0]["shape"]) and ins[0]["shape"][a] == osh[k] else None)
                    for k, a in enumerate(src)]
        out = []  # broadcasting: from the right
        for k in range(R_):
            j = R_ - 1 - k
            hit = None
            for n, t in enumerate(ins):
                sh = t["shape"]
                if j < len(sh) and sh[len(sh) - 1 - j] == osh[k]:
                    hit = (n, len(sh) - 1 - j)
                    break
            out.append(hit)
        return out

    def seg_shape(self):
        """The shape diagram, portrait: inputs on top (side by side, or stacked if that makes cells bigger),
        joined into one arrow labelled with the op, pointing down to out; then a one-line footer."""
        self.clear_stage()
        self.set_caption(self.seg["shape"]["caption"])
        self.set_view((1.0, 0.0, 0.0))
        if self.lib == "pandas":
            self.pd_shape_stage()
            return
        if self.lib == "mpl":
            self.mpl_shape_stage()
            return
        verb, eq_tex, numbers = self.card_plan()
        band_top, band_bottom = self.stage_top - 0.1, STAGE_BOTTOM + 0.1
        fills = [PASTEL[i % len(PASTEL)] for i in range(len(self.inputs))]

        def build(cell, mode):
            ins_d = [self.diagram(t, f, cell, numbers) for t, f in zip(self.inputs, fills)]
            out_d = self.diagram(self.out, PASTEL_OUT, cell, numbers)
            if not ins_d:  # creation ops: the call's arguments stand in for the inputs
                args = self.result["code"].split("(", 1)[-1].rsplit(")", 1)[0].strip()
                if not (args.startswith("(") and args.endswith(")") and args.count("(") == 1):
                    args = f"({args})"
                src_tex = Tex(r"\texttt{" + R.tex_escape(args) + "}", font_size=CARD_FONT * 0.95, color=TEXT_DIM)
                if src_tex.width > TEXT_W * 0.9:
                    src_tex.scale_to_fit_width(TEXT_W * 0.9)
                src_tex.caption = src_tex
                top = VGroup(src_tex)
                self._shape_src = src_tex
            else:
                top = VGroup(*ins_d).arrange(RIGHT if mode == "row" else DOWN, buff=0.9, aligned_edge=UP if mode == "row" else ORIGIN)
            if mode == "row" and ins_d:  # grids line up at the top; their "m x n" captions on one line under the tallest
                low = min(dd.caption.get_top()[1] for dd in ins_d)
                for dd in ins_d:
                    dd.caption.shift((low - dd.caption.get_top()[1]) * UP)
            label = Tex(r"\texttt{" + R.tex_escape(verb) + "}", font_size=CARD_FONT * 0.95, color=WHITE)
            eq = None
            if eq_tex:  # "a, b" lists (pad, repeat, expand) read one per line
                eq = VGroup(*[MathTex(p.strip(), font_size=CARD_FONT * 0.9, color=TEXT_DIM)
                              for p in re.split(r"\s*,\\;\s*", eq_tex) if p.strip()]).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
            away = Tex(r"summed away", font_size=SMALL_FONT, color=R.SHARED_K) if self.summed_axes() else None
            side = VGroup(label, *([eq] if eq is not None else []), *([away] if away is not None else [])).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
            side.away = away
            gap = max(1.2, side.height + 0.2)
            out_d.caption.next_to(out_d.grid, RIGHT, buff=0.5)  # out sits alone on its line: caption beside it
            out_d.next_to(top, DOWN, buff=gap + 0.6)
            footer = VGroup()  # the caption band already reads "a (2, 3) @ b (3, 2) -> (2, 2)"
            whole = VGroup(top, out_d)
            kd_line = None
            if self.op in R.REDUCE_OPS and self.op not in ("cumsum", "cumprod", "diff") and self.reduce_dim() is not None:
                d = self.reduce_dim()  # reductions: keepdim keeps the axis as size 1, under out's "m x n"
                keep = [1 if i == d else v for i, v in enumerate(self.inputs[0]["shape"])]
                kd, kd_sizes = shape_label(keep, CARD_FONT * 0.8)
                kd_sizes[d].set_color(GOLD)
                kd_line = VGroup(Tex(rf"\texttt{{{self.KEEPDIM}=True}} $\to$", font_size=SMALL_FONT, color=TEXT_DIM), kd).arrange(RIGHT, buff=0.3)
                kd_line.next_to(out_d, DOWN, buff=0.3).align_to(out_d.caption, LEFT)  # under out, below its brackets
                if kd_line.get_right()[0] > out_d.get_right()[0] + 1.0:
                    kd_line.align_to(out_d, RIGHT)
                whole.add(kd_line)
            out_d.kd_line = kd_line
            # connectors: each input's bottom -> junction -> arrow down to out
            jy = top.get_bottom()[1] - 0.45
            jx = out_d.grid.get_center()[0]
            junction = np.array([jx, jy, 0])
            lines = VGroup(*[Line(dd.caption.get_bottom() + 0.15 * DOWN, junction, stroke_width=4, color=GREY_B) for dd in ins_d])
            if len(top) == 1:
                lines = VGroup()
                junction = top[0].caption.get_bottom() + 0.15 * DOWN
            arrow = Arrow(junction, out_d.name.get_top() + 0.12 * UP, buff=0, stroke_width=5, color=GREY_B,
                          max_tip_length_to_length_ratio=0.25)
            side.next_to(arrow, RIGHT, buff=0.35)
            whole.add(lines, arrow, side)
            return whole, ins_d, out_d, lines, arrow, side, footer

        best = None
        for mode in ("row", "column") if len(self.inputs) > 1 else ("row",):
            w1, h1 = (lambda m: (m.width, m.height))(build(1.0, mode)[0])
            w2, h2 = (lambda m: (m.width, m.height))(build(2.0, mode)[0])
            if os.environ.get("REEL_DEBUG"):
                print(f"      card {mode}: c=1 {w1:.1f}x{h1:.1f}  c=2 {w2:.1f}x{h2:.1f}  band {band_top - band_bottom:.1f}")
            fits = [(TEXT_W - (w1 - (w2 - w1))) / max(w2 - w1, 1e-6), (band_top - band_bottom - (h1 - (h2 - h1))) / max(h2 - h1, 1e-6)]
            cell = max(0.3, min(1.8, *fits) * 0.98)
            whole = build(cell, mode)[0]
            if whole.width > TEXT_W or whole.height > band_top - band_bottom:
                cell *= min(TEXT_W / whole.width, (band_top - band_bottom) / whole.height) * 0.98
            if os.environ.get("REEL_DEBUG"):
                print(f"      shape card {mode}: cell {cell:.2f} ({whole.width:.1f} x {whole.height:.1f})")
            if best is None or cell > best[0]:
                best = (cell, mode)
        whole, ins_d, out_d, lines, arrow, side, footer = build(*best)
        if whole.width > TEXT_W or whole.height > band_top - band_bottom:
            whole.scale(min(TEXT_W / whole.width, (band_top - band_bottom) / whole.height))
        whole.move_to([0, (band_top + band_bottom) / 2, 0])

        # 1. the inputs (creation ops: the call's arguments)
        heads = ins_d if ins_d else [whole[0]]
        self.play(LaggedStart(*[FadeIn(dd, shift=0.3 * DOWN) for dd in heads], lag_ratio=0.3), run_time=1.3)
        # 2. the sizes that do not survive (summed / reduced away)
        src = self.dim_sources()
        used = {s_ for s_ in src if s_ is not None}
        gone = []
        summed = self.summed_axes()
        if self.op in R.CONTRACT_OPS or self.op in R.REDUCE_OPS:
            for n, dd in enumerate(ins_d):
                for a in range(len(self.inputs[n]["shape"])):
                    lost = (n, a) in summed if self.op in R.CONTRACT_OPS else (n, a) not in used
                    if lost and a in dd.size_labels:
                        gone.append(VGroup(dd.size_labels[a], *([dd.brackets[a]] if a in dd.brackets else [])))
        hue = R.SHARED_K if self.op in R.CONTRACT_OPS else GOLD
        if gone:
            self.play(*[Indicate(m, color=hue, scale_factor=1.4) for m in gone], run_time=1.1)
            anims = [m.animate.set_opacity(0.25) for m in gone]
            self.play(*anims, run_time=0.8)
        # 3. joined into one arrow, labelled with the op
        self.play(*[Create(ln) for ln in lines], GrowArrow(arrow), FadeIn(side, shift=0.2 * RIGHT), run_time=1.0)
        # 4. out: surviving sizes fly down, new ones pop
        empty = out_d.cells.copy()
        for box in empty:
            box[0].set_fill(opacity=0).set_stroke(GREY_B, 2)
            for m in box[1:]:
                m.set_opacity(0)
        rest = [m for m in out_d.grid if m is not out_d.cells and not any(m is l for l in out_d.size_labels.values())]
        self.play(FadeIn(out_d.name), FadeIn(empty), *[FadeIn(m) for m in rest], run_time=0.6)
        anims, new = [], []
        for a, lab in out_d.size_labels.items():
            s_ = src[a] if a < len(src) else None
            if s_ is not None and s_[1] in ins_d[s_[0]].size_labels:
                anims.append(TransformFromCopy(ins_d[s_[0]].size_labels[s_[1]], lab, path_arc=-0.5))
            else:
                anims.append(FadeIn(lab, scale=1.6))
                new.append(lab)
        self.play(*anims, run_time=1.2)
        if new:
            self.play(*[Indicate(m, color=GOLD, scale_factor=1.5) for m in new], run_time=0.7)
        # 5. the cells fill from where they come from (moves keep their source's colour)
        by_out: dict = {}
        for o, of, i, f in self.result["edges"]:
            n = next((k for k, t in enumerate(self.inputs) if t["id"] == i), None)
            if o == "o0" and n is not None and f < int(np.prod(self.inputs[n]["shape"] or [1])) and of < len(out_d.cells):
                by_out.setdefault(of, []).append((n, f))
        flows = []
        for of, srcs in sorted(by_out.items()):
            target = out_d.cells[of]
            if self.op in R.MOVE_OPS:
                target[0].set_fill(fills[srcs[0][0]], opacity=0.92)
            first = ins_d[srcs[0][0]].cell_at(srcs[0][1])
            flows.append(AnimationGroup(TransformFromCopy(first, target),
                                        *[FadeOut(ins_d[n].cell_at(f).copy().set_opacity(0.9), target_position=target) for n, f in srcs[1:6]]))
        if flows:
            self.play(LaggedStart(*flows, lag_ratio=0.1), run_time=2.0)
            self.remove(empty)
        else:
            self.play(ReplacementTransform(empty, out_d.cells), run_time=0.8)
        self.play(FadeIn(out_d.caption, shift=0.2 * UP), run_time=0.7)
        # the card is complete: animating parts of a diagram splits it into loose pieces on the scene (and
        # leaves transform copies behind), so swap them for the finished diagrams, one object each
        self.remove(*[m for m in self.mobjects if m is not self.title and m is not self.rule])
        self.add(*heads, lines, arrow, side, out_d)
        # reductions: keepdim keeps the axis as size 1 (laid out with the card, so it fits the band)
        if out_d.kd_line is not None:
            self.play(FadeIn(out_d.kd_line, shift=0.2 * UP), run_time=0.7)
        self.wait(1.2)

    def footer(self):
        """a (2, 3), b (3, 2) -> out (2, 2), names in their colours."""
        def one(t, color):
            dims, _ = shape_label(list(t["shape"]), SMALL_FONT)
            name = Tex(r"\texttt{" + R.tex_escape("out" if t["id"] == "o0" else t["name"]) + "}", font_size=SMALL_FONT * 1.05, color=color)
            return VGroup(name, dims).arrange(RIGHT, buff=0.15)
        parts = []
        for i, t in enumerate(self.inputs):
            if i:
                parts.append(MathTex(",", font_size=SMALL_FONT, color=TEXT_DIM))
            parts.append(one(t, PASTEL[i % len(PASTEL)]))
        parts += [MathTex(r"\to", font_size=SMALL_FONT, color=TEXT_DIM), one(self.out, PASTEL_OUT)]
        f = VGroup(*parts).arrange(RIGHT, buff=0.2)
        if f.width > TEXT_W:
            f.scale_to_fit_width(TEXT_W)
        return f

    def seg_gotcha(self):
        self.clear_stage()
        self.set_caption(self.seg["gotcha"]["caption"])
        self.set_view((1.0, 0.0, 0.0))
        label = Tex(r"\textbf{GOTCHA}", font_size=80 * U, color=ORANGE)
        box = RoundedRectangle(corner_radius=0.2 * U, width=label.width + 0.9 * U, height=label.height + 0.55 * U).set_stroke(ORANGE, 4)
        head = VGroup(box, label)
        entries = VGroup()
        for item in self.seg["gotcha"].get("code", []):
            code = Tex(r"\texttt{" + R.tex_escape(item["code"]) + "}", font_size=136 * U)
            ok = item.get("ok")
            if ok is None:
                mark = MathTex(r"\bullet", font_size=130 * U, color=GREY_B)
            elif ok:
                mark = MathTex(r"\checkmark", font_size=150 * U, color=GREEN)
            else:
                mark = MathTex(r"\times", font_size=170 * U, color=RED)
            line = VGroup(mark, code).arrange(RIGHT, buff=0.4 * U)
            parts = [line]
            if item.get("note"):
                note = wrapped(item["note"], 80 * U, color=TEXT_DIM, bold=False)
                parts.append(note.next_to(code, DOWN, buff=0.3 * U, aligned_edge=LEFT))
            entries.add(VGroup(*parts))
        entries.arrange(DOWN, buff=0.9 * U, aligned_edge=LEFT)
        card = VGroup(head, entries).arrange(DOWN, buff=1.0 * U)
        band_h = self.stage_top - STAGE_BOTTOM - 0.4 * U
        card.scale(min(1.0, TEXT_W / card.width, band_h / card.height))
        card.move_to([0, (self.stage_top + STAGE_BOTTOM) / 2, 0])
        head.set_x(0)
        self.play(FadeIn(head, scale=1.2), run_time=0.6)
        for e in entries:
            self.play(FadeIn(e[0][0], scale=1.5), Write(e[0][1]), run_time=1.0)
            if len(e) > 1:
                self.play(FadeIn(e[1], shift=0.1 * UP), run_time=0.5)
            self.wait(0.8)
        self.wait(1.0)

    def seg_reveal(self):
        """The opening question again: the right card turns green with a tick, the others dim, one line of why."""
        self.clear_stage()
        self.set_caption(self.seg["reveal"]["caption"])
        self.set_view((1.0, 0.0, 0.0))
        hook = self.seg["hook"]
        why = wrapped(self.seg["reveal"].get("why", ""), 80 * U, color=WHITE) if self.seg["reveal"].get("why") else None
        card, q, cards = self.quiz_card(hook)
        if why is not None:  # make room for the reason under the cards
            top, bottom = self.stage_top - 0.2 * U, STAGE_BOTTOM + 0.2 * U
            full = VGroup(card, why.copy()).arrange(DOWN, buff=0.5 * U)
            k = min(1.0, (top - bottom) / full.height, TEXT_W / full.width)
            card.scale(k)
            why.scale(min(1.0, k * 1.1))
            VGroup(card, why).arrange(DOWN, buff=0.5 * U).move_to([0, (top + bottom) / 2, 0])
        self.play(FadeIn(card), run_time=0.6)
        self.wait(0.3)
        right = cards[hook["answer"]]
        tick = MathTex(r"\checkmark", font_size=110 * U, color=GREEN).move_to(right[0]).align_to(right[0], RIGHT).shift(0.4 * U * LEFT)
        anims = [right[0].animate.set_stroke(GREEN, 6).set_fill(GREEN, 0.22), FadeIn(tick, scale=1.6)]
        anims += [c.animate.set_opacity(0.3) for i, c in enumerate(cards) if i != hook["answer"]]
        self.play(*anims, run_time=0.8)
        if why is not None:
            self.play(FadeIn(why, shift=0.2 * UP), run_time=0.6)
        self.wait(1.2)

    def seg_outro(self):
        self.set_caption(None)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.5)
        self.set_view((1.0, 0.0, 0.0))
        self.title = VGroup()
        self.rule = VGroup()
        b = brand(96 * U, 0.48 * U).move_to([0, 1.8 * U, 0])
        line = wrapped(self.seg["outro"]["caption"], 84 * U, color=WHITE).move_to([0, -1.4 * U, 0])
        name = Tex(r"\texttt{" + R.tex_escape(self.api_name()) + "}", font_size=60 * U, color=YELLOW).next_to(line, DOWN, buff=0.7 * U)
        self.play(FadeIn(b, scale=0.9), run_time=0.7)
        self.play(FadeIn(line, shift=0.2 * UP), FadeIn(name, shift=0.2 * UP), run_time=0.6)
        self.wait(1.2)


# ---- rendering -------------------------------------------------------------------------------------


def probe_duration(path: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                                capture_output=True, text=True, check=True).stdout)


def render_reel(backend: str, op: str, quality: str, silent: bool) -> Path:
    script = load_script(backend, op)
    result, note, summary, kw = R.prepare(op, backend)
    voice = not silent and voice_key()
    print(f"  voice: {'ElevenLabs ' + voice_for(script) + ' (' + VOICE_MODEL + ')' if voice else 'silent, estimated timings'}", flush=True)
    durations = {s["id"]: estimate(s["text"]) + (TAIL if s["id"] == "outro" else GAP) for s in script["segments"]}
    w, h, fps = (1080, 1920, 30) if quality == "high" else (540, 960, 15)
    out_dir = OUT_ROOT / backend
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / f"{op}.mp4"
    with tempfile.TemporaryDirectory(prefix="flowviz-reel-") as media:
        cfg = {"media_dir": media, "pixel_width": w, "pixel_height": h, "frame_rate": fps, "background_color": REEL_BG,
               "disable_caching": True, "verbosity": "WARNING", "progress_bar": "none", "output_file": f"reel_{op}"}
        with tempconfig({**cfg, "frame_width": FRAME_W, "frame_height": FRAME_H}):
            natural: dict = {}
            extents: dict = {}
            probe = ReelVideo(op, result, note, summary, lib=backend, kw=kw, script=script, measure=True, natural=natural,
                              extents=extents)
            probe.construct()
            problems = probe.overlaps()
            if problems:
                print("  OVERLAPS:\n    " + "\n    ".join(problems), flush=True)
                if not ALLOW_OVERLAP:
                    raise SystemExit(f"{backend} {op}: {len(problems)} overlap(s); fix the layout (or pass --allow-overlap)")
            else:
                print("  overlap check: ok", flush=True)
            if os.environ.get("REEL_DEBUG"):
                print("  extents", {k: [round(v, 2) for v in e] for k, e in extents.items()}, "stage_top", round(probe.stage_top, 2))
            print("  zoom: " + ", ".join(f"{s} x{1 / probe.view_for(s)[0]:.2f}" for s in ZOOM_SEGMENTS), flush=True)
            scene = ReelVideo(op, result, note, summary, lib=backend, kw=kw, script=script, natural=natural,
                              durations=durations, voice=voice, extents=extents)
            scene.render()
            raw = Path(scene.renderer.file_writer.movie_file_path)
            encode(raw, dest, fps)
    timeline = scene.timeline
    poster(dest, timeline)
    (out_dir / f"{op}.timeline.json").write_text(json.dumps({"segments": timeline, "voice": voice}, indent=2) + "\n")
    print(f"  {probe_duration(dest):.1f}s, {dest.stat().st_size / 1e6:.2f} MB", flush=True)
    return dest


def encode(raw: Path, dest: Path, fps: int):
    """Final H.264 encode: progress bar along the bottom edge, AAC audio when there is any, faststart."""
    total = probe_duration(raw)
    has_audio = bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                                     "-of", "csv=p=0", str(raw)], capture_output=True, text=True).stdout.strip())
    w = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width", "-of", "csv=p=0",
                            str(raw)], capture_output=True, text=True, check=True).stdout.strip())
    bar_h = max(4, w // 120)
    graph = (f"color=c={BAR_COLOR}:s={w}x{bar_h}:r={fps}[bar];"
             f"[0:v][bar]overlay=x='-w+w*t/{total:.3f}':y=H-h:shortest=1,format=yuv420p[v]")
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-i", str(raw), "-filter_complex", graph, "-map", "[v]",
           "-c:v", "libx264", "-preset", "slow", "-crf", "26", "-tune", "animation", "-r", str(fps)]
    if has_audio:
        cmd += ["-map", "0:a", "-c:a", "aac", "-b:a", "128k"]
    cmd += ["-movflags", "+faststart", str(dest)]
    subprocess.run(cmd, check=True)


def poster(video: Path, timeline: dict) -> Path:
    start, end = timeline.get("demo", [0, probe_duration(video)])
    t = start + 0.7 * (end - start)
    jpg = video.with_suffix(".jpg")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1", "-q:v", "4",
                    str(jpg)], check=True)
    return jpg


YOUTUBE = REELS / "youtube"
SITE = "https://matrixview-puce.vercel.app"
REPO_URL = "https://github.com/CoderCouple/matrixview"
GITHUB_LINE = f"⭐ MatrixView is open source: star or fork it on GitHub → {REPO_URL}"
TRACK = {"torch": "pytorch", "numpy": "numpy", "pandas": "pandas", "mpl": "matplotlib"}
HASHTAGS = {"torch": "#Shorts #PyTorch #MachineLearning #DeepLearning #Python",
            "pandas": "#Shorts #pandas #Python #DataScience #DataAnalysis",
            "mpl": "#Shorts #Matplotlib #Python #DataVisualization #DataScience",
            "numpy": "#Shorts #NumPy #Python #DataScience #MachineLearning"}


def plain(text: str) -> str:
    """Script text (markdown-ish, backticks) -> plain text for YouTube (which rejects '<' and '>')."""
    return yt_safe(text.replace("`", ""))


def yt_safe(text: str) -> str:
    return text.replace("->", "→").replace("<-", "←").replace("<", "‹").replace(">", "›")


def site_slug(s: str) -> str:
    """frontend/src/routes.ts slug(): lowercase, non-alphanumerics -> '-', trimmed."""
    return re.sub(r"(^-|-$)", "", re.sub(r"[^a-z0-9]+", "-", s.lower()))


def youtube_data(backend: str, op: str) -> dict:
    """Upload text for one reel (title options, description, tags, pinned comment, settings), from its script."""
    script = load_script(backend, op)
    seg = {sg["id"]: sg for sg in script["segments"]}
    yt = script.get("youtube", {})
    spec = get_backends()[backend].ops[op]
    result, *_ = R.prepare(op, backend)
    url = f"{SITE}/{TRACK[backend]}/{site_slug(spec.category)}/{op}?tab=animate"
    hook = seg["hook"]
    choices = "  ".join(f"{'ABCD'[i]}) {plain(c)}" for i, c in enumerate(hook.get("choices", [])))
    gotcha = seg["gotcha"]
    gotcha_line = plain(gotcha["caption"]).rstrip(".") + "."
    if gotcha.get("code"):
        gotcha_line += " " + "; ".join(f"{c['code']} -> {plain(c['note'])}" if c.get("note") else c["code"] for c in gotcha["code"]) + "."
    lib = {"torch": "PyTorch", "numpy": "NumPy", "pandas": "pandas", "mpl": "Matplotlib"}[backend]
    titles = yt.get("titles") or [f"{R.tex_escape(op)} in 60 seconds #Shorts"]
    tags, total = [], 0
    for t in yt.get("tags", []) + [lib, {"torch": "tensor shapes", "numpy": "array shapes", "pandas": "DataFrame", "mpl": "data visualization"}[backend], "Python", "machine learning",
                                   "MatrixView", "visualization", f"{lib} tutorial"]:
        if t not in tags and total + len(t) + 2 <= 500:
            tags.append(t)
            total += len(t) + 2
    desc = [plain(yt.get("summary", "")), "",
            f"Quiz: {plain(hook.get('question', ''))}", choices, "(answer in the video)", "",
            f"Gotcha: {gotcha_line}", "",
            f"Try it yourself: {url}", "",
            plain(result["code"]), "",
            GITHUB_LINE, "",
            HASHTAGS[backend]]
    return {
        "lib": lib,
        "titles": [yt_safe(t) for t in titles],
        "description": yt_safe("\n".join(desc)),
        "tags": ", ".join(tags),
        "pinned": yt_safe(f"Quiz time: {plain(hook.get('question', ''))} {choices} Comment your answer before you watch to the end! "
                          f"Open source, star it: {REPO_URL}"),
        "settings": ["Category: Education", "Made for kids: No", "Language: English",
                     "Altered or synthetic content: Yes (AI voiceover, ElevenLabs)"],
    }


def youtube_text(backend: str, op: str) -> str:
    d = youtube_data(backend, op)
    lines = [f"# {d['lib']}: {op}", "", "## Title (pick one; first = recommended)", ""]
    lines += [f"{i + 1}. {t}" + ("  (recommended)" if i == 0 else "") for i, t in enumerate(d["titles"])]
    lines += ["", "## Description", "", "```", d["description"], "```", "",
              "## Tags", "", "```", d["tags"], "```", "",
              "## Pinned comment", "", "```", d["pinned"], "```", "",
              "## Settings", "", *[f"- {x}" for x in d["settings"]],
              f"- Thumbnail: frontend/public/reels/{backend}/{op}.jpg",
              f"- Video: frontend/public/reels/{backend}/{op}.mp4", ""]
    return "\n".join(lines)


def write_youtube(backend: str, op: str) -> Path:
    out = YOUTUBE / backend
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{op}.md"
    path.write_text(youtube_text(backend, op))
    # The Reels page shows this behind a "YouTube text" toggle.
    site = OUT_ROOT / backend
    site.mkdir(parents=True, exist_ok=True)
    (site / f"{op}.youtube.json").write_text(json.dumps(youtube_data(backend, op), indent=2, ensure_ascii=False) + "\n")
    parts = [f.read_text() for f in sorted(out.glob("*.md")) if f.name != "ALL.md"]
    (out / "ALL.md").write_text(("\n\n---\n\n").join(parts))
    return path


def is_voiced(mp4: Path) -> bool:
    """A finished reel: 1080x1920 with an audio track (silent low-res previews are local-only)."""
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,height", "-of", "json", str(mp4)],
                         capture_output=True, text=True, check=False)
    streams = json.loads(out.stdout or "{}").get("streams", [])
    return any(st.get("codec_type") == "audio" for st in streams) and any(st.get("height") == 1920 for st in streams)


def write_index() -> Path:
    """The Reels page's feed: voiced reels only."""
    reels = []
    for mp4 in sorted(OUT_ROOT.glob("*/*.mp4")):
        if not is_voiced(mp4):
            continue
        backend, op = mp4.parent.name, mp4.stem
        try:
            script = load_script(backend, op)
            caption = next(s.get("question", s["caption"]) for s in script["segments"] if s["id"] == "hook")
        except (OSError, SystemExit, StopIteration):
            caption = ""
        title = (f"np.{op}" if backend == "numpy" else f"torch.{op}")
        if backend == "pandas":
            title = pandas_api_name(op)
        elif backend == "mpl":
            title = mpl_api_name(op)
        elif backend == "numpy":
            try:
                from flowviz.backends.numpy_backend import API_NAMES

                title = API_NAMES.get(op, f"numpy.{op}").replace("numpy.", "np.", 1)
            except ImportError:
                pass
        reels.append({"backend": backend, "op": op, "duration": round(probe_duration(mp4), 2), "title": title,
                      "caption": caption.replace("`", "")})
    path = OUT_ROOT / "index.json"
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"reels": reels}, indent=2) + "\n")
    return path


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--backend", choices=["torch", "numpy", "pandas", "mpl"], default="torch")
    ap.add_argument("--ops", nargs="*", default=[])
    ap.add_argument("--all-pilot", action="store_true", help="every pilot reel, both backends")
    ap.add_argument("--quality", choices=["low", "high"], default="high")
    ap.add_argument("--silent", action="store_true", help="no voice even if a key is set (estimated timings)")
    ap.add_argument("--allow-overlap", action="store_true", help="report layout overlaps but render anyway")
    ap.add_argument("--youtube-only", action="store_true", help="just (re)write the YouTube upload text")
    ap.add_argument("--index-only", action="store_true", help="just rescan and rewrite index.json")
    args = ap.parse_args()
    global ALLOW_OVERLAP
    ALLOW_OVERLAP = args.allow_overlap
    if not args.index_only:
        jobs = [(args.backend, op) for op in args.ops]
        if args.all_pilot:
            jobs += [(b, op) for b, ops in PILOT.items() for op in ops]
        jobs = list(dict.fromkeys(jobs))
        if not jobs:
            ap.error("give --ops or --all-pilot")
        for b, op in jobs:
            if op not in get_backends()[b].ops:
                raise SystemExit(f"unknown {b} op '{op}'")
        for b, op in jobs:
            if args.youtube_only:
                print(f"  -> {write_youtube(b, op)}", flush=True)
                continue
            print(f"reel {b} {op} …", flush=True)
            print(f"  -> {render_reel(b, op, args.quality, args.silent)}", flush=True)
            print(f"  -> {write_youtube(b, op)}", flush=True)
    print(f"  -> {write_index()}", flush=True)


if __name__ == "__main__":
    main()
