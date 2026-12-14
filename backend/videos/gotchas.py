"""Render a gotcha Short (9:16, 1080x1920, 30 fps, voiced) from flowviz/content/gotchas/<backend>/<slug>.yaml.

    uv run --group video python videos/gotchas.py --backend torch --slugs arange
    uv run --group video python videos/gotchas.py --backend torch            # every gotcha without a voiced Short
    uv run --group video python videos/gotchas.py --backend torch --quality low --silent   # quick preview

Six segments, each narrated (the gotcha's `video` block) with a big caption:
  hook    the quiz question and its choices
  trap    the code, "You expect" and "You get" (the surprising part marked red)
  why     the formula (if any), then the small snippets with their real outputs, one by one
  fix     the code to write instead, with its output
  reveal  the right answer turns green; the rule of thumb under it
  outro   brand, "More gotchas on MatrixView" and the page's address

Voice, timing (measure, then stretch each segment to its narration) and the final encode are reels.py's.
Output: frontend/public/gotchas/<backend>/<slug>.mp4 + .jpg + .timeline.json + .youtube.json, and
frontend/public/gotchas/index.json (the site's list of gotchas with a voiced Short).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import reels as RL  # noqa: E402  (sets up the portrait frame, black background, voice)
import render as R  # noqa: E402
from manim import (  # noqa: E402
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    RED,
    RIGHT,
    UP,
    WHITE,
    YELLOW,
    Circle,
    FadeIn,
    FadeOut,
    Indicate,
    LaggedStart,
    MathTex,
    RoundedRectangle,
    Scene,
    SurroundingRectangle,
    Tex,
    VGroup,
    Write,
    config,
    tempconfig,
)
from manim.animation.animation import Wait  # noqa: E402
from manim_voiceover import VoiceoverScene  # noqa: E402

from flowviz.gotchas import SEGMENTS, Gotcha, load_gotchas  # noqa: E402

OUT_ROOT = R.ROOT / "frontend" / "public" / "gotchas"
LIB = {"torch": "PyTorch", "numpy": "NumPy", "pandas": "pandas", "mpl": "Matplotlib"}
CODE_BG = "#1A1D2B"
OUT_BG = "#11131C"
EXPECT_COLOR = "#B8BCC8"

U = RL.U
TEXT_W = RL.TEXT_W


def tt(text: str) -> str:
    """Plain text -> typewriter TeX that keeps every space (output columns stay aligned)."""
    text = text.translate(R.CODE_ASCII)
    return "".join("~" if ch == " " else R.tex_escape(ch) for ch in text)


def glue(text: str) -> str:
    """Keep punctuation with the `code` before it (wrapped() breaks lines between tokens)."""
    return re.sub(r"`([^`]+)`([.,;:!?)])", r"`\1\2`", text)


WRAP = 42  # output lines longer than this (error messages) wrap, so the panel keeps a readable size


def soft_wrap(text: str, width: int = WRAP) -> list[str]:
    import textwrap

    out = []
    for line in text.rstrip("\n").split("\n"):
        out += textwrap.wrap(line, width, break_on_hyphens=False, drop_whitespace=True, subsequent_indent="  ") \
            if len(line) > width else [line]
    return out


def code_lines(text: str, font: float, color=WHITE, marks: list[str] | None = None, mark_color=RED, wrap: bool = False) -> VGroup:
    """One Tex per line, left-aligned; pieces in `marks` coloured (each its own submobject: line.marked)."""
    rows = VGroup()
    marked = []
    for line in soft_wrap(text) if wrap else text.rstrip("\n").split("\n"):
        parts = re.split("(" + "|".join(map(re.escape, marks)) + ")", line) if marks else [line]
        parts = [p for p in parts if p] or [" "]
        mob = Tex(*[r"\texttt{" + tt(p) + "}" for p in parts], arg_separator="", font_size=font, color=color)
        for k, p in enumerate(parts):
            if marks and p in marks:
                mob[k].set_color(mark_color)
                marked.append(mob[k])
        rows.add(mob)
    rows.arrange(DOWN, aligned_edge=LEFT, buff=0.22 * U)
    rows.marked = marked
    return rows


def panel(content, bg: str, stroke=None, pad: float = 0.35) -> VGroup:
    box = RoundedRectangle(corner_radius=0.18 * U, width=content.width + 2 * pad * U, height=content.height + 2 * pad * U)
    box.set_fill(bg, 1).set_stroke(stroke or bg, 3 if stroke else 0)
    box.move_to(content)
    return VGroup(box, content)


def label(text: str, color=GREY_B) -> Tex:
    return Tex(r"\textbf{" + text + "}", font_size=RL.SMALL_FONT * U, color=color)


class GotchaVideo(VoiceoverScene):
    def __init__(self, *args, g: Gotcha, measure: bool = False, natural: dict | None = None,
                 durations: dict | None = None, voice: bool = False, **kwargs):
        super().__init__(*args, **kwargs)
        self.g = g
        self.measure = measure
        self.natural = natural if natural is not None else {}
        self.durations = durations or {}
        self.voice = voice
        self.phase = None
        self.factor = (1.0, 1.0)
        self.timeline: dict[str, list[float]] = {}
        self.cap = None
        self.title = VGroup()

    # ---- timing: as ReelVideo (measure every segment, then fit it to its narration) ------------------------

    def play(self, *args, **kwargs):
        if not self.measure:
            return super().play(*args, **kwargs)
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

    def compile_animations(self, *args, **kwargs):
        anims = super().compile_animations(*args, **kwargs)
        if not self.measure:
            fa, fw = self.factor
            for a in anims:
                a.run_time *= fw if isinstance(a, Wait) else fa
        return anims

    fit = RL.ReelVideo.fit

    def run_segment(self, seg: str):
        self.phase = seg
        fn = getattr(self, f"seg_{seg}")
        if self.measure:
            fn()
            return
        start = float(self.renderer.time)
        if self.voice:
            with self.voiceover(text=self.g.video[seg].text) as tracker:
                dur = tracker.duration + (RL.TAIL if seg == "outro" else RL.GAP)
                self.factor = self.fit(seg, dur)
                fn()
                self.pad_to(start + dur)
        else:
            dur = self.durations[seg]
            self.factor = self.fit(seg, dur)
            fn()
            self.pad_to(start + dur)
        self.timeline[seg] = [round(start, 3), round(float(self.renderer.time), 3)]
        print(f"    {seg:6s} {start:6.2f}s +{dur:5.2f}s", flush=True)

    def pad_to(self, t: float):
        self.factor = (1.0, 1.0)
        rest = t - float(self.renderer.time)
        if rest > 1 / config["frame_rate"]:
            self.wait(rest)

    # ---- chrome ---------------------------------------------------------------------------------------------

    def set_caption(self, text: str | None):
        old = self.cap
        if old is not None:
            self.play(old.animate.set_opacity(0).shift(0.25 * UP), run_time=0.25)
            self.title.remove(old)
            self.cap = None
        if text:
            new = RL.wrapped(text, 84 * U, color=WHITE).move_to([0, RL.CAPTION_Y, 0])
            target = new.copy().set_opacity(1)
            new.set_opacity(0).shift(0.25 * DOWN)
            self.title.add(new)
            self.cap = new
            self.play(new.animate.become(target), run_time=0.35)

    def clear_stage(self, run_time: float = 0.5):
        stage = [m for m in self.mobjects if m is not self.title]
        if stage:
            self.play(*[FadeOut(m) for m in stage], run_time=run_time)

    def band(self) -> tuple[float, float]:
        return self.stage_top - 0.2 * U, RL.STAGE_BOTTOM + 0.2 * U

    def fit_band(self, mob, max_scale: float = 1.0, up: float = 0.0):
        top, bottom = self.band()
        mob.scale(min(max_scale, TEXT_W / mob.width, (top - bottom) / mob.height))
        mob.move_to([0, (top + bottom) / 2 + up, 0])
        return mob

    def badge(self) -> VGroup:
        text = Tex(r"\textbf{" + LIB[self.g.backend].upper() + r" GOTCHA}", font_size=64 * U, color=ORANGE)
        box = RoundedRectangle(corner_radius=0.2 * U, width=text.width + 0.9 * U, height=text.height + 0.5 * U).set_stroke(ORANGE, 4)
        return VGroup(box, text)

    def quiz_card(self):
        q = self.g.quiz
        question = RL.wrapped(glue(q.question), 84 * U, color=WHITE)
        cards = VGroup()
        for i, choice in enumerate(q.choices):
            text = RL.wrapped(glue(choice), 76 * U, color=WHITE, bold=False, max_lines=2)
            badge = VGroup(Circle(radius=0.42 * U).set_stroke(GREY_B, 3).set_fill(GREY_B, 0.15),
                           Tex(r"\textbf{" + "ABCD"[i] + "}", font_size=70 * U, color=WHITE))
            row = VGroup(badge, text).arrange(RIGHT, buff=0.45 * U)
            box = RoundedRectangle(corner_radius=0.25 * U, width=TEXT_W, height=max(row.height + 0.55 * U, 1.35 * U))
            box.set_stroke(GREY_B, 3).set_fill(WHITE, 0.04)
            row.move_to(box).align_to(box, LEFT).shift(0.35 * U * RIGHT)
            cards.add(VGroup(box, row))
        cards.arrange(DOWN, buff=0.3 * U)
        card = VGroup(question, cards).arrange(DOWN, buff=0.7 * U)
        return card, question, cards

    # ---- segments -------------------------------------------------------------------------------------------

    def construct(self):
        if self.voice and not self.measure:
            self.set_speech_service(RL.speech_service(RL.VOICES[self.g.backend]), create_subcaption=False)
        self.add(self.title)
        for seg in SEGMENTS:
            self.run_segment(seg)

    def seg_hook(self):
        b = RL.brand(44 * U, 0.22 * U).move_to([0, RL.BRAND_Y, 0])
        badge = self.badge().move_to([0, RL.CALL_Y, 0])
        self.stage_top = badge.get_bottom()[1] - 0.6 * U
        card, q, cards = self.quiz_card()
        self.fit_band(card, max_scale=1.3)
        self.play(FadeIn(b, shift=0.2 * DOWN), FadeIn(badge, scale=1.2), run_time=0.6)
        self.title.add(b, badge)
        self.play(FadeIn(q, shift=0.2 * UP), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(c, shift=0.3 * RIGHT) for c in cards], lag_ratio=0.2), run_time=0.8)
        self.set_caption(self.g.video["hook"].caption)
        self.wait(0.8)

    def seg_trap(self):
        self.clear_stage()
        self.set_caption(self.g.video["trap"].caption)
        t = self.g.trap
        code = panel(code_lines(t.code, 60 * U), CODE_BG)
        exp_lbl = label("You expect")
        exp = panel(code_lines(t.expect, 52 * U, color=EXPECT_COLOR, wrap=True), OUT_BG)
        get_lbl = label("You get", RED)
        get_lines = code_lines(t.get, 52 * U, color=WHITE, marks=t.highlight, wrap=True)
        get = panel(get_lines, OUT_BG, stroke=RED)
        cross = MathTex(r"\times", font_size=150 * U, color=RED)
        expect_block = VGroup(exp_lbl, exp).arrange(DOWN, aligned_edge=LEFT, buff=0.25 * U)
        get_block = VGroup(get_lbl, get).arrange(DOWN, aligned_edge=LEFT, buff=0.25 * U)
        stack = VGroup(code, expect_block, get_block).arrange(DOWN, aligned_edge=LEFT, buff=0.75 * U)
        self.fit_band(stack, max_scale=2.2)
        cross.next_to(get_lbl, RIGHT, buff=0.3 * U)
        self.play(FadeIn(code[0]), Write(code[1]), run_time=1.0)
        self.wait(0.4)
        self.play(FadeIn(expect_block, shift=0.2 * UP), run_time=0.7)
        self.wait(0.8)
        self.play(FadeIn(get_block, shift=0.2 * UP), FadeIn(cross, scale=1.5), run_time=0.8)
        if get_lines.marked:
            boxes = [SurroundingRectangle(m, color=RED, buff=0.06 * U, stroke_width=4) for m in get_lines.marked]
            self.play(*[Indicate(m, color=RED, scale_factor=1.3) for m in get_lines.marked], *[FadeIn(b) for b in boxes],
                      run_time=0.9)
        self.wait(1.0)

    def seg_why(self):
        self.clear_stage()
        self.set_caption(self.g.video["why"].caption)
        rows = VGroup()
        if self.g.formula:
            rows.add(MathTex(self.g.formula, font_size=88 * U, color=YELLOW))
        for s in self.g.steps:
            code = code_lines(s.code, 54 * U)
            out = code_lines(s.out, 54 * U, color=YELLOW, wrap=True)
            parts = [panel(VGroup(code, out).arrange(DOWN, aligned_edge=LEFT, buff=0.22 * U), CODE_BG)]
            if s.note:
                parts.append(Tex(R.md_to_tex(s.note, angles=True), font_size=RL.SMALL_FONT * U, color=RL.TEXT_DIM))
            row = VGroup(*parts).arrange(DOWN, aligned_edge=LEFT, buff=0.18 * U)
            row.out = out
            rows.add(row)
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.55 * U)
        if self.g.formula:
            rows[0].set_x(0)
        self.fit_band(rows, max_scale=2.2)
        if self.g.formula:
            self.play(Write(rows[0]), run_time=1.0)
            self.wait(0.6)
        for row in rows[1:] if self.g.formula else rows:
            box, inner = row[0]
            code, out = inner
            self.play(FadeIn(box), Write(code), run_time=0.7)
            self.play(FadeIn(out, shift=0.15 * DOWN), *([FadeIn(row[1])] if len(row) > 1 else []), run_time=0.6)
            self.wait(0.7)
        self.wait(0.6)

    def seg_fix(self):
        self.clear_stage()
        self.set_caption(self.g.video["fix"].caption)
        f = self.g.fix
        tick = MathTex(r"\checkmark", font_size=150 * U, color=GREEN)
        head = VGroup(tick, label("The fix", GREEN)).arrange(RIGHT, buff=0.3 * U)
        code = code_lines(f.code, 60 * U)
        out = code_lines(f.out, 54 * U, color=GREEN, wrap=True)
        body = panel(VGroup(code, out).arrange(DOWN, aligned_edge=LEFT, buff=0.3 * U), CODE_BG, stroke=GREEN)
        parts = [head, body]
        if f.note:
            parts.append(Tex(R.md_to_tex(f.note, angles=True), font_size=RL.SMALL_FONT * U, color=RL.TEXT_DIM))
        stack = VGroup(*parts).arrange(DOWN, aligned_edge=LEFT, buff=0.4 * U)
        self.fit_band(stack, max_scale=2.2)
        self.play(FadeIn(head, scale=1.2), run_time=0.5)
        self.play(FadeIn(body[0]), Write(code), run_time=1.0)
        self.play(FadeIn(out, shift=0.15 * DOWN), *([FadeIn(parts[2])] if len(parts) > 2 else []), run_time=0.7)
        self.wait(1.2)

    def seg_reveal(self):
        self.clear_stage()
        self.set_caption(self.g.video["reveal"].caption)
        card, q, cards = self.quiz_card()
        rule = VGroup(label("Rule of thumb", YELLOW), RL.wrapped(glue(self.g.rule), 72 * U, color=WHITE, bold=False, max_lines=3))
        rule.arrange(DOWN, buff=0.25 * U)
        rule_box = panel(rule, CODE_BG, stroke=YELLOW, pad=0.4)
        full = VGroup(card, rule_box).arrange(DOWN, buff=0.7 * U)
        self.fit_band(full, max_scale=1.2)
        self.play(FadeIn(card), run_time=0.6)
        right = cards[self.g.quiz.answer]
        tick = MathTex(r"\checkmark", font_size=110 * U, color=GREEN)
        tick.scale_to_fit_height(right[0].height * 0.55).move_to(right[0]).align_to(right[0], RIGHT).shift(0.4 * U * LEFT)
        anims = [right[0].animate.set_stroke(GREEN, 6).set_fill(GREEN, 0.22), FadeIn(tick, scale=1.6)]
        anims += [c.animate.set_opacity(0.3) for i, c in enumerate(cards) if i != self.g.quiz.answer]
        self.play(*anims, run_time=0.8)
        self.play(FadeIn(rule_box, shift=0.2 * UP), run_time=0.6)
        self.wait(1.4)

    def seg_outro(self):
        self.set_caption(None)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.5)
        self.title = VGroup()
        b = RL.brand(96 * U, 0.48 * U).move_to([0, 2.2 * U, 0])
        line = RL.wrapped(self.g.video["outro"].caption, 84 * U, color=WHITE).move_to([0, -1.0 * U, 0])
        url = Tex(r"\texttt{" + tt(f"{RL.SITE.split('//')[1]}/{RL.TRACK[self.g.backend]}/gotchas") + "}",
                  font_size=48 * U, color=YELLOW)
        if url.width > TEXT_W:
            url.scale_to_fit_width(TEXT_W)
        url.next_to(line, DOWN, buff=0.7 * U)
        self.play(FadeIn(b, scale=0.9), run_time=0.7)
        self.play(FadeIn(line, shift=0.2 * UP), FadeIn(url, shift=0.2 * UP), run_time=0.6)
        self.wait(1.2)


# ---- rendering ----------------------------------------------------------------------------------------------


def render_gotcha(g: Gotcha, quality: str, silent: bool) -> Path:
    voice = not silent and RL.voice_key()
    print(f"  {g.backend}/{g.slug}  voice: {'ElevenLabs' if voice else 'silent'}", flush=True)
    durations = {s: RL.estimate(g.video[s].text) + (RL.TAIL if s == "outro" else RL.GAP) for s in SEGMENTS}
    w, h, fps = (1080, 1920, 30) if quality == "high" else (540, 960, 15)
    out_dir = OUT_ROOT / g.backend
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / f"{g.slug}.mp4"
    with tempfile.TemporaryDirectory(prefix="flowviz-gotcha-") as media:
        cfg = {"media_dir": media, "pixel_width": w, "pixel_height": h, "frame_rate": fps, "background_color": RL.REEL_BG,
               "disable_caching": True, "verbosity": "WARNING", "progress_bar": "none", "output_file": f"gotcha_{g.slug}",
               "frame_width": RL.FRAME_W, "frame_height": RL.FRAME_H}
        with tempconfig(cfg):
            natural: dict = {}
            GotchaVideo(g=g, measure=True, natural=natural).construct()
            scene = GotchaVideo(g=g, natural=natural, durations=durations, voice=voice)
            scene.render()
            raw = Path(scene.renderer.file_writer.movie_file_path)
            RL.encode(raw, dest, fps)
    tl = scene.timeline
    start, end = tl["trap"]
    jpg = dest.with_suffix(".jpg")
    import subprocess

    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{start + 0.85 * (end - start):.2f}", "-i", str(dest),
                    "-frames:v", "1", "-q:v", "4", str(jpg)], check=True)
    (out_dir / f"{g.slug}.timeline.json").write_text(json.dumps({"segments": tl, "voice": voice}, indent=2) + "\n")
    write_youtube(g)
    print(f"  {RL.probe_duration(dest):.1f}s, {dest.stat().st_size / 1e6:.2f} MB -> {dest}", flush=True)
    return dest


def youtube_data(g: Gotcha) -> dict:
    lib = LIB[g.backend]
    plain = RL.plain
    choices = "  ".join(f"{'ABCD'[i]}) {plain(c)}" for i, c in enumerate(g.quiz.choices))
    url = f"{RL.SITE}/{RL.TRACK[g.backend]}/gotchas/{g.slug}"
    desc = [plain(g.summary), "",
            f"Quiz: {plain(g.quiz.question)}", choices, "(answer in the video)", "",
            f"The trap: {g.trap.code}", f"You expect: {g.trap.expect}", f"You get: {g.trap.get}", "",
            f"The fix: {g.fix.code}  →  {g.fix.out}", "",
            f"Rule of thumb: {plain(g.rule)}", "",
            f"Every {lib} gotcha, op by op: {url}", "",
            RL.GITHUB_LINE, "",
            RL.HASHTAGS[g.backend] + " #Gotcha"]
    tags, total = [], 0
    for t in [*g.youtube.tags, f"{lib} gotcha", f"{lib} tips", lib, "Python", "MatrixView", f"{lib} tutorial", "coding tips"]:
        if t not in tags and total + len(t) + 2 <= 500:
            tags.append(t)
            total += len(t) + 2
    return {
        "lib": lib,
        "titles": [RL.yt_safe(t) for t in g.youtube.titles],
        "description": RL.yt_safe("\n".join(desc)),
        "tags": ", ".join(tags),
        "pinned": RL.yt_safe(f"Quiz time: {plain(g.quiz.question)} {choices} Comment your answer before you watch to the end! "
                             f"Know another {lib} gotcha? Add it: {RL.REPO_URL}"),
        "settings": ["Category: Education", "Made for kids: No", "Language: English",
                     "Altered or synthetic content: Yes (AI voiceover, ElevenLabs)"],
    }


def write_youtube(g: Gotcha) -> None:
    (OUT_ROOT / g.backend / f"{g.slug}.youtube.json").write_text(json.dumps(youtube_data(g), indent=2, ensure_ascii=False) + "\n")


def write_index() -> Path:
    items = []
    for mp4 in sorted(OUT_ROOT.glob("*/*.mp4")):
        if RL.is_voiced(mp4):
            backend, slug = mp4.parent.name, mp4.stem
            g = load_gotchas(backend).get(slug)
            items.append({"backend": backend, "slug": slug, "duration": round(RL.probe_duration(mp4), 2),
                          "op": g.op if g else slug, "title": g.title.replace("`", "") if g else slug,
                          "caption": g.quiz.question.replace("`", "") if g else ""})
    path = OUT_ROOT / "index.json"
    path.write_text(json.dumps({"gotchas": items}, indent=2) + "\n")
    return path


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--backend", choices=list(LIB), default="torch")
    ap.add_argument("--slugs", nargs="*", default=[])
    ap.add_argument("--quality", choices=["low", "high"], default="high")
    ap.add_argument("--silent", action="store_true")
    ap.add_argument("--redo", action="store_true", help="re-render gotchas that already have a voiced Short")
    args = ap.parse_args()
    gotchas = load_gotchas(args.backend)
    slugs = args.slugs or [s for s in gotchas if args.redo or not (
        (OUT_ROOT / args.backend / f"{s}.mp4").exists() and RL.is_voiced(OUT_ROOT / args.backend / f"{s}.mp4"))]
    for s in slugs:
        render_gotcha(gotchas[s], args.quality, args.silent)
    print(f"-> {write_index()}")


if __name__ == "__main__":
    main()
