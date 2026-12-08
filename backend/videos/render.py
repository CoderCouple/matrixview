"""Render a 3Blue1Brown-style explainer video for an op with Manim.

    uv run --group video python videos/render.py matmul
    uv run --group video python videos/render.py --all-pilot [--quality low|high]

Everything is typeset in LaTeX (MathTex/Tex). The video is built from the same
RunResult the UI uses: tensors become bracketed matrices, and each explained
output element is a chain of equations — symbolic → numbers → partial results →
value — that morph into one another (flowviz/exprtex.py tokens), with numbers
flying out of the source matrix entries and the result flying into the output.
Each tensor keeps one colour in matrices and equations alike.

Output: frontend/public/videos/torch/<op>.mp4 (+ .jpg poster), 720p30 for --quality high.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))
os.environ["PATH"] = "/Library/TeX/texbin:" + os.environ.get("PATH", "")  # LaTeX for MathTex

from manim import (  # noqa: E402
    BLUE,
    DOWN,
    GOLD,
    GREEN,
    GREY_A,
    GREY_B,
    GREY_D,
    LEFT,
    MAROON,
    PI,
    PURPLE,
    RIGHT,
    TEAL,
    UP,
    WHITE,
    YELLOW,
    AnimationGroup,
    FadeIn,
    FadeOut,
    Indicate,
    LaggedStart,
    MathTex,
    Matrix,
    Rectangle,
    ReplacementTransform,
    Scene,
    SurroundingRectangle,
    Tex,
    Transform,
    TransformFromCopy,
    VGroup,
    Write,
    smooth,
    tempconfig,
    there_and_back,
)

from flowviz.backends import get_backends  # noqa: E402
from flowviz.exprtex import element_tex, num_tex, symbol, tokens  # noqa: E402

PILOT = ["matmul", "add", "sum", "reshape", "conv2d"]
OUT_DIR = ROOT / "frontend" / "public" / "videos" / "torch"

BG = "#0c0e13"
TENSOR_COLORS = {"a": BLUE, "x": BLUE, "b": GREEN, "y": GREEN, "weight": MAROON, "bias": PURPLE, "index": GOLD, "mask": GOLD, "cond": GOLD}
OUT_COLOR = YELLOW
FALLBACK_COLORS = [TEAL, PURPLE, GOLD]

TITLE_Y, RULE_Y, MATS_Y, EQ_Y, CAPTION_Y = 3.35, 2.65, 0.55, -2.2, -3.4


def LATE(t: float) -> float:
    """Start only in the last sixth of an animation (incoming glyphs wait for the others to land)."""
    return max(0.0, 6.0 * t - 5.0)


def QUICK(t: float) -> float:
    """Finish in the first sixth of an animation (outgoing glyphs clear the way early)."""
    return min(1.0, 6.0 * t)
EQ_FONT = 40
MATS_MAX_W, MATS_MAX_H = 12.8, 3.6


# ---- data ----------------------------------------------------------------------------


def load_setup(op: str) -> tuple[dict, dict, str, str]:
    """(inputs, params, note, summary) from the op's lesson example, else defaults."""
    try:
        from flowviz.lessons import load_lessons

        lesson = load_lessons("torch").get(op)
    except Exception as e:  # lessons are optional; a broken file shouldn't block videos
        print(f"  (lessons unavailable: {e})")
        lesson = None
    if lesson is None:
        return {}, {}, "", ""
    ex = lesson.example
    return ex.inputs, ex.params, ex.note, lesson.summary


def display_shape(t: dict) -> tuple[int, int]:
    """(rows, cols) after squeezing leading size-1 dims; rank > 2 folds leading dims into rows."""
    shape = list(t["shape"])
    while len(shape) > 2 and shape[0] == 1:
        shape.pop(0)
    if len(shape) == 0:
        return 1, 1
    if len(shape) == 1:
        return 1, shape[0]
    return int(np.prod(shape[:-1])), shape[-1]


def entry_texts(t: dict) -> list[str]:
    """Per-tensor formatting (as frontend makeFormatter), as LaTeX."""
    data = t["data"]
    if t["dtypeKind"] == "bool":
        return [r"\mathrm{T}" if v else r"\mathrm{F}" for v in data]
    special = {"nan": r"\mathrm{NaN}", "inf": r"\infty", "-inf": r"-\infty"}
    finite = [v for v in data if isinstance(v, (int, float))]
    if t["dtypeKind"] != "float" or all(float(v).is_integer() for v in finite):
        fmt = lambda v: f"{v:.0f}"  # noqa: E731
    else:
        m = max([abs(v) for v in finite], default=0)
        fmt = lambda v: f"{v:.{1 if m >= 100 else 2}f}"  # noqa: E731
    return [special[t["special"][str(i)]] if str(i) in t["special"] else fmt(v) for i, v in enumerate(data)]


def color_of(t: dict, index: int = 0) -> str:
    if t["role"] == "output":
        return OUT_COLOR
    return TENSOR_COLORS.get(t["name"], FALLBACK_COLORS[index % len(FALLBACK_COLORS)])


def tex_escape(text: str) -> str:
    table = {"\\": r"\textbackslash{}", "_": r"\_", "{": r"\{", "}": r"\}", "%": r"\%", "#": r"\#",
             "&": r"\&", "$": r"\$", "^": r"\^{}", "~": r"\~{}"}
    return "".join(table.get(ch, ch) for ch in text)


UNICODE_MATH = {"Σ": r"$\Sigma$", "Π": r"$\Pi$", "·": r"$\cdot$", "≤": r"$\le$", "≥": r"$\ge$", "√": r"$\surd$",
                "ε": r"$\varepsilon$", "×": r"$\times$", "−": "-", "…": r"\dots{}", "→": r"$\to$", "²": r"$^2$",
                "—": "---", "–": "--", "ₖ": r"$_k$", "ⱼ": r"$_j$", "ᵢ": r"$_i$", "ₙ": r"$_n$", "ₒ": r"$_o$"}


def md_to_tex(text: str) -> str:
    """Lesson markdown/plain text -> safe Tex: `code` -> \\texttt, **bold** dropped, $math$ kept."""
    out = []
    for part in re.split(r"(\$[^$]+\$|`[^`]+`)", text):
        if len(part) > 1 and part[0] == part[-1] == "$":
            out.append(part)
        elif len(part) > 1 and part[0] == part[-1] == "`":
            out.append(r"\texttt{" + tex_escape(part[1:-1]) + "}")
        else:
            out.append("".join(UNICODE_MATH.get(c, c) for c in tex_escape(part.replace("**", ""))))
    return "".join(out)


def rule_parts(op: str, result: dict) -> list[tuple[str, str | None]]:
    """The op's rule as colourable MathTex parts: (tex, tensor name or None)."""
    ins = {t["name"]: t for t in result["tensors"] if t["role"] == "input"}
    out = r"\mathrm{out}"
    match op:
        case "matmul":
            return [(out + "_{ij}", "out"), ("=", None), (r"\sum_k", None), ("a_{ik}", "a"), (r"\,", None), ("b_{kj}", "b")]
        case "add":
            yi = "y_{j}" if len(ins["y"]["shape"]) == 1 else "y_{ij}"
            return [(out + "_{ij}", "out"), ("=", None), ("x_{ij}", "x"), ("+", None), (yi, "y")]
        case "sum":
            m = re.search(r"dim=([^,)]+)", result["code"])
            dim = m.group(1) if m else "None"
            if len(ins["x"]["shape"]) == 2 and dim in ("None", "0", "-2"):
                if dim == "None":
                    return [(out, "out"), ("=", None), (r"\sum_{i,j}", None), ("x_{ij}", "x")]
                return [(out + "_{j}", "out"), ("=", None), (r"\sum_i", None), ("x_{ij}", "x")]
            return [(out + "_{i}", "out"), ("=", None), (r"\sum_j", None), ("x_{ij}", "x")]
        case "reshape":
            ci = display_shape(ins["x"])[1]
            co = display_shape(next(t for t in result["tensors"] if t["role"] == "output"))[1]
            return [(out + r"_{\lfloor p/%d \rfloor,\; p \bmod %d}" % (co, co), "out"), ("=", None),
                    (r"x_{\lfloor p/%d \rfloor,\; p \bmod %d}" % (ci, ci), "x")]
        case "conv2d":
            return [(out + "_{ij}", "out"), ("=", None), (r"\sum_{p,q}", None), (r"x_{i+p,\,j+q}", "x"), (r"\,", None), ("w_{pq}", "weight")]
    return []


# ---- mobjects --------------------------------------------------------------------------


def squeezed_shape(shape: list[int]) -> list[int]:
    """Shape with leading size-1 dims dropped (flat indices are unchanged by this)."""
    s = list(shape)
    while len(s) > 2 and s[0] == 1:
        s.pop(0)
    return s


class TensorMatrix(VGroup):
    """A tensor as bracketed matrices, following docs/TENSOR_MODEL.md §3.

    Leading size-1 dims are squeezed. Rank ≤ 2 is one matrix; rank ≥ 3 is a nest of
    matrix tiles over the last two axes — axis −3 laid out horizontally, −4 vertically,
    alternating outward — each tile labelled with its leading index, e.g. [1,:,:].
    `entries[flat]` addresses any element regardless of layout.
    """

    def __init__(self, t: dict, color: str, placeholder: bool = False, bracket_room: float = 0.25):
        super().__init__()
        self.t = t
        self.color = color
        self.bracket_room = bracket_room  # space between the outer columns and the brackets
        self.texts = entry_texts(t)
        self.entries: list = [None] * max(t["size"], 1)
        shape = squeezed_shape(t["shape"])
        self.tiled = len(shape) >= 3
        if self.tiled:
            strides = [int(np.prod(shape[i + 1:])) for i in range(len(shape))]
            self.matrix = self._nest(shape, strides, [])
        else:
            rows, cols = display_shape(t)
            self.matrix = self._tile(rows, cols, 0)
        for e in self.entries:
            e.set_color(color)
        self.label = MathTex(symbol(t["name"]), color=color).next_to(self.matrix, UP, buff=0.25)
        dims = ",".join(map(str, t["shape"])) + ("," if len(t["shape"]) == 1 else "")
        self.shape_label = MathTex(r"(" + dims + ")", color=GREY_B).scale(0.6).next_to(self.label, RIGHT, buff=0.15)
        self.add(self.matrix, self.label, self.shape_label)
        self.placeholders = VGroup()
        if placeholder:
            for e in self.entries:
                e.set_opacity(0)
                self.placeholders.add(MathTex("?", color=GREY_D).move_to(e))
            self.add(self.placeholders)

    def _tile(self, rows: int, cols: int, base: int):
        grid = [[self.texts[base + r * cols + c] for c in range(cols)] for r in range(rows)]
        m = Matrix(grid, element_to_mobject=MathTex, h_buff=1.15 if cols > 1 else 1.0, v_buff=0.8,
                   bracket_h_buff=self.bracket_room)
        m.get_brackets().set_color(self.color)
        for k, e in enumerate(m.get_entries()):
            self.entries[base + k] = e
        return m

    def _nest(self, shape: list[int], strides: list[int], prefix: list[int]):
        rank, axis = len(shape), len(prefix)
        if rank - axis == 2:
            base = sum(i * s for i, s in zip(prefix, strides))
            tile = self._tile(shape[-2], shape[-1], base)
            idx = ",".join([str(i) for i in prefix] + [":", ":"])
            label = MathTex("[" + idx + "]", color=GREY_B).scale(0.7).next_to(tile, UP, buff=0.12)
            return VGroup(label, tile)
        children = VGroup(*[self._nest(shape, strides, prefix + [i]) for i in range(shape[axis])])
        horizontal = (rank - 3 - axis) % 2 == 0
        return children.arrange(RIGHT if horizontal else DOWN, buff=0.55 if horizontal else 0.45,
                                aligned_edge=UP if horizontal else LEFT)

    def entry(self, flat: int):
        return self.entries[flat]


# ---- the scene ---------------------------------------------------------------------------


class OpVideo(Scene):
    def __init__(self, op: str, result: dict, note: str, summary: str, **kwargs):
        super().__init__(**kwargs)
        self.op = op
        self.result = result
        self.note = note
        self.summary = summary
        self.tensors = {t["id"]: t for t in result["tensors"]}
        self.inputs = [t for t in result["tensors"] if t["role"] == "input"]
        self.out = next(t for t in result["tensors"] if t["id"] == "o0")
        self.colors = {t["id"]: color_of(t, i) for i, t in enumerate(result["tensors"])}
        self.items = (result["explain"]["items"] or {}).get("o0", [])
        self.caption_mob = None
        self.title = None
        self.rule = VGroup()
        self.mats: dict[str, TensorMatrix] = {}
        self.filled: dict[int, object] = {}
        self.source_override = None  # (tid, flat, out_flat) -> mobject, for op-specific layouts
        self.pool = None  # entries that may be dimmed, when an op rebuilds a matrix

    # ---- shared pieces -------------------------------------------------------------

    def caption(self, text: str, wait: float = 0.9):
        new = Tex(text, font_size=32, color=GREY_A)
        if new.width > 13:
            new.scale_to_fit_width(13)
        new.move_to([0, CAPTION_Y, 0])
        anims = [FadeIn(new, shift=0.25 * UP)]
        if self.caption_mob is not None:
            anims.append(FadeOut(self.caption_mob, shift=0.25 * UP))
        self.play(*anims, run_time=0.8)
        self.caption_mob = new
        if wait:
            self.wait(wait)

    def intro(self):
        self.title = Tex(r"\texttt{" + tex_escape(self.result["code"]) + "}", font_size=40)
        if self.title.width > 12.5:
            self.title.scale_to_fit_width(12.5)
        self.title.move_to([0, TITLE_Y, 0])
        self.play(Write(self.title), run_time=1.2)
        parts = rule_parts(self.op, self.result)
        if parts:
            self.rule = MathTex(*[p for p, _ in parts], font_size=40)
            for mob, (_, name) in zip(self.rule, parts):
                if name:
                    mob.set_color(OUT_COLOR if name == "out" else TENSOR_COLORS.get(name, TEAL))
        else:
            rule = self.result["explain"]["rule"]
            self.rule = Tex(md_to_tex(rule), font_size=30) if rule else VGroup()
        if self.rule.width > 12.5:
            self.rule.scale_to_fit_width(12.5)
        self.rule.move_to([0, RULE_Y, 0])
        if len(self.rule):
            self.play(Write(self.rule), run_time=1.4)

    def layout(self, pieces: list, allow_stack: bool = False):
        """Arrange matrices/operators in a row in the middle band, scaled to fit.

        With allow_stack, big tiled tensors may instead go inputs-over-output, whichever
        leaves them larger."""
        def fit(group, max_h=MATS_MAX_H):
            k = min(1.0, MATS_MAX_W / group.width, max_h / group.height)
            return k

        row = VGroup(*pieces).arrange(RIGHT, buff=0.55)
        k_row = fit(row)
        if allow_stack and len(pieces) >= 2 and k_row < 0.65:
            top = VGroup(*pieces[:-1]).copy().arrange(RIGHT, buff=0.8)
            stacked = VGroup(top, pieces[-1].copy()).arrange(DOWN, buff=0.45)
            k_stack = fit(stacked, MATS_MAX_H + 0.15)
            if k_stack > k_row * 1.15:
                top = VGroup(*pieces[:-1]).arrange(RIGHT, buff=0.8)
                group = VGroup(top, pieces[-1]).arrange(DOWN, buff=0.45)
                group.scale(k_stack).move_to([0, MATS_Y - 0.1, 0])
                return VGroup(*pieces)
        row.scale(k_row).move_to([0, MATS_Y, 0])
        return row

    def build_mats(self) -> list:
        for t in self.inputs:
            self.mats[t["id"]] = TensorMatrix(t, self.colors[t["id"]])
        self.mats["o0"] = TensorMatrix(self.out, OUT_COLOR, placeholder=True)
        return [self.mats[t["id"]] for t in self.inputs] + [self.mats["o0"]]

    def show_mats(self, row):
        self.play(LaggedStart(*[FadeIn(m, shift=0.3 * DOWN) for m in row], lag_ratio=0.25), run_time=1.6)

    def source(self, tid: str, flat: int, out_flat: int):
        if self.source_override:
            mob = self.source_override(tid, flat, out_flat)
            if mob is not None:
                return mob
        return self.mats[tid].entry(flat)

    def equation(self, flat: int, mode: str):
        toks = tokens(self.items[flat], mode, list(self.tensors.values()))
        mob = MathTex(element_tex(self.out, flat), "=", *[t.tex for t in toks], font_size=EQ_FONT)
        mob[0].set_color(OUT_COLOR)
        for m, t in zip(mob[2:], toks):
            if t.tid:
                m.set_color(self.colors[t.tid])
        if mob.width > 13:
            mob.scale_to_fit_width(13)
        mob.move_to([0, EQ_Y, 0])
        return mob, toks

    def value_equation(self, flat: int):
        mob = MathTex(element_tex(self.out, flat), "=", num_tex(self.items[flat]["v"]), font_size=EQ_FONT)
        mob[0].set_color(OUT_COLOR)
        mob[2].set_color(OUT_COLOR)
        mob.move_to([0, EQ_Y, 0])
        return mob

    def fill(self, flat: int, src, run_time: float = 1.0):
        """Fly a copy of `src` into the output entry and reveal it."""
        out = self.mats["o0"]
        target = out.entry(flat).copy().set_opacity(1).set_color(OUT_COLOR)
        self.filled[flat] = target
        # the departing number leaves its source behind invisibly, so it never reads as doubled
        return AnimationGroup(
            ReplacementTransform(src.copy(), target, path_arc=-0.4),
            src.animate(rate_func=QUICK).set_opacity(0),
            FadeOut(out.placeholders[flat]),
            run_time=run_time,
        )

    def quick_fill(self, flats: list[int], caption: str | None = None):
        rest = [f for f in flats if f not in self.filled]
        if not rest:
            return
        if caption:
            self.caption(caption, wait=0)
        anims = []
        for f in rest:
            target = self.mats["o0"].entry(f).copy().set_opacity(1).set_color(OUT_COLOR)
            self.filled[f] = target
            anims.append(AnimationGroup(FadeOut(self.mats["o0"].placeholders[f]), FadeIn(target, scale=1.6)))
        self.play(LaggedStart(*anims, lag_ratio=0.15), run_time=min(3.0, 0.8 + 0.2 * len(anims)))
        self.wait(0.8)

    def lift(self, sources) -> list:
        """While copies fly out of `sources`, dim the originals and bring them back, so a
        departing number never reads as a doubled glyph sitting on its source."""
        seen, anims = set(), []
        for m in sources:
            if id(m) in seen or m not in self.mobjects and not any(m in top.get_family() for top in self.mobjects):
                continue
            seen.add(id(m))
            anims.append(m.animate(rate_func=there_and_back).set_opacity(0.12))
        return anims

    def sources_of(self, flat: int) -> list[tuple[str, int]]:
        return [(i, f) for o, of, i, f in self.result["edges"] if o == "o0" and of == flat]

    def dim_pool(self) -> list:
        """Input entries that can be dimmed (on screen); ops that rebuild a matrix override this."""
        if self.pool is not None:
            return self.pool
        return [e for t in self.inputs for e in self.mats[t["id"]].entries]

    def highlight(self, flat: int):
        """Dim every input entry this output element doesn't read; frame the output entry.

        Returns (animations in, a function building the animations out). The "out" animations
        are built lazily: Manim's .animate keeps one target per mobject, so building both now
        would overwrite the dimming target."""
        keep = []
        for tid, f in self.sources_of(flat):
            keep += [self.source(tid, f, flat), self.mats[tid].entry(f)]
        dim = [m for m in self.dim_pool() if not any(m is k for k in keep)]
        focus = SurroundingRectangle(self.mats["o0"].entry(flat), color=OUT_COLOR, buff=0.1, stroke_width=4)
        lit = [m for m in keep if any(m is p for p in self.dim_pool())]
        on = [m.animate.set_opacity(0.25) for m in dim] + [FadeIn(focus)] + [Indicate(m, scale_factor=1.15, color=m.get_color()) for m in lit[:12]]
        return on, lambda: [m.animate.set_opacity(1) for m in dim] + [FadeOut(focus)]

    def explain(self, flat: int, speed: str = "full", sources=None):
        """The morph chain for one output element: sym → num → partial → value → into the matrix."""
        if not self.items or self.items[flat] is None:
            return
        rt = 1.0 if speed == "full" else 0.6
        on, off = self.highlight(flat)
        self.play(*on, run_time=0.9 * rt)

        num, num_toks = self.equation(flat, "num")
        src_of = sources or (lambda tok: self.source(tok.tid, tok.flat, flat))
        if speed == "full":
            sym, _ = self.equation(flat, "sym")
            self.play(Write(sym), run_time=1.6)
            self.wait(1.1)
            anims = [ReplacementTransform(sym[0], num[0]), ReplacementTransform(sym[1], num[1])]
            flown = []
            for s, n, tok in zip(sym[2:], num[2:], num_toks):
                if tok.flat is not None:
                    # the symbol is gone before its number arrives in the same slot
                    anims += [FadeOut(s, shift=0.2 * UP, rate_func=QUICK), TransformFromCopy(src_of(tok), n, rate_func=smooth)]
                    flown.append(src_of(tok))
                else:  # operators step aside while numbers fly, and return once they've landed
                    anims += [FadeOut(s, rate_func=QUICK), FadeIn(n, rate_func=LATE)]
            self.play(*anims, *self.lift(flown), run_time=1.9)
        else:
            anims = [FadeIn(num[0]), FadeIn(num[1])]
            flown = [src_of(tok) for tok in num_toks if tok.flat is not None]
            for n, tok in zip(num[2:], num_toks):
                anims.append(TransformFromCopy(src_of(tok), n) if tok.flat is not None else FadeIn(n, rate_func=LATE))
            self.play(*anims, *self.lift(flown), run_time=1.0)
        self.wait(0.9 * rt)
        current, cur_toks = num, num_toks

        part, part_toks = self.equation(flat, "partial")
        if [t.tex for t in part_toks] != [t.tex for t in cur_toks]:
            anims = [ReplacementTransform(current[0], part[0]), ReplacementTransform(current[1], part[1])]
            by_term: dict[int, list] = {}
            for m, tok in zip(current[2:], cur_toks):
                if tok.term is not None:
                    by_term.setdefault(tok.term, []).append(m)
            loose_cur = [m for m, tok in zip(current[2:], cur_toks) if tok.term is None]
            loose_part = [m for m, tok in zip(part[2:], part_toks) if tok.term is None]
            for m, tok in zip(part[2:], part_toks):
                if tok.term is not None and tok.term in by_term:
                    anims.append(ReplacementTransform(VGroup(*by_term.pop(tok.term)), m))
                elif tok.term is not None:
                    anims.append(FadeIn(m))
            for a, b in zip(loose_cur, loose_part):
                anims.append(ReplacementTransform(a, b))
            leftovers = [m for ms in by_term.values() for m in ms] + loose_cur[len(loose_part):]
            anims += [FadeOut(m) for m in leftovers] + [FadeIn(m) for m in loose_part[len(loose_cur):]]
            self.play(*anims, run_time=1.5 * rt, rate_func=smooth)
            self.wait(0.9 * rt)
            current = part

        value = self.value_equation(flat)
        if len(current) > 3 or current[2].tex_string != value[2].tex_string:
            self.play(
                ReplacementTransform(current[0], value[0]),
                ReplacementTransform(current[1], value[1]),
                ReplacementTransform(VGroup(*current[2:]), value[2]),
                run_time=1.1 * rt,
            )
        else:  # nothing left to collapse (e.g. a copied value): swap in the value equation
            self.remove(current, *current)
            self.add(value)
        self.wait(0.3 * rt)
        self.play(self.fill(flat, value[2], run_time=1.0 * rt))
        self.wait(0.3 * rt)
        self.play(FadeOut(value), *off(), run_time=0.5 * rt)

    def outro(self):
        self.play(*[FadeOut(m) for m in self.mobjects if m is not self.title and m is not self.rule], run_time=0.9)
        if self.rule not in self.mobjects:
            self.add(self.rule)
        self.play(self.rule.animate.scale(1.25).move_to([0, 0.9, 0]), run_time=1.0)
        if self.summary:
            summary = Tex(r"\parbox{11.5cm}{\centering " + md_to_tex(self.summary) + "}", font_size=34, color=GREY_A)
            summary.next_to(self.rule, DOWN, buff=0.7)
            self.play(FadeIn(summary, shift=0.3 * UP), run_time=1.2)
        self.wait(3.5)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1.0)

    # ---- op bodies ----------------------------------------------------------------------

    def construct(self):
        self.intro()
        getattr(self, f"body_{self.op}", self.body_generic)()
        self.outro()

    def body_generic(self):
        row = self.layout(self.build_mats(), allow_stack=True)
        self.show_mats(row)
        if self.note:
            self.caption(md_to_tex(self.note))
        else:
            self.caption(r"Each output entry is computed only from the inputs that stay lit.")
        n = self.out["size"]
        for k in range(min(n, 3)):
            self.explain(k, "full" if k < 2 else "fast")
        self.quick_fill(list(range(n)), "Every other entry follows the same rule.")

    def body_matmul(self):
        a, b, out = self.build_mats()
        eq = MathTex("=", font_size=48)
        row = self.layout([a, b, eq, out])
        # widen the a–b gap so a tipped-over row fits beside b's first column
        VGroup(b, eq, out).shift(0.8 * RIGHT)
        self.show_mats(row)
        self.caption(r"Each entry of the output is a row of $a$ times a column of $b$.")

        _, cols_a = display_shape(a.t)
        _, cols_b = display_shape(b.t)

        # Element 0 in full: the classic move — tip row 0 of a on its side next to column 0 of b.
        row_entries = VGroup(*[a.entry(k) for k in range(cols_a)])
        col_entries = VGroup(*[b.entry(k * cols_b) for k in range(cols_a)])
        row_rect = SurroundingRectangle(row_entries, color=BLUE, buff=0.12)
        col_rect = SurroundingRectangle(col_entries, color=GREEN, buff=0.12)
        self.play(FadeIn(row_rect), FadeIn(col_rect), Indicate(out.placeholders[0], color=YELLOW), run_time=1.0)
        tipped = row_entries.copy()
        self.play(*[m.animate(path_arc=-PI / 2).move_to(col_entries[k].get_center() + 1.2 * LEFT) for k, m in enumerate(tipped)],
                  run_time=1.8)
        dots = VGroup(*[MathTex(r"\times", font_size=36).move_to(col_entries[k].get_center() + 0.75 * LEFT) for k in range(cols_a)])
        self.play(FadeIn(dots, lag_ratio=0.2), run_time=0.6)
        self.caption(r"Multiply the pairs, then add them up.", wait=0.3)

        tipped_by_flat = {k: tipped[k] for k in range(cols_a)}

        def pair_source(tok):
            if tok.tid == a.t["id"] and tok.flat in tipped_by_flat:
                return tipped_by_flat[tok.flat]
            return self.source(tok.tid, tok.flat, 0)

        self.explain(0, "full", sources=pair_source)
        self.play(FadeOut(tipped), FadeOut(dots), FadeOut(row_rect), FadeOut(col_rect), run_time=0.6)

        self.caption(r"Next entry: same row of $a$, next column of $b$.", wait=0.2)
        for flat in range(1, min(self.out["size"], 3)):
            self.explain(flat, "fast")
        self.quick_fill(list(range(self.out["size"])), r"Row $i$ of $a$ meets column $j$ of $b$ for every entry.")

    def body_add(self):
        x, y, out = self.build_mats()
        plus, eq = MathTex("+", font_size=48), MathTex("=", font_size=48)
        rows, cols = display_shape(x.t)
        y_is_row = display_shape(y.t)[0] == 1
        row = self.layout([x, plus, y, eq, out])
        self.show_mats(row)
        self.caption(md_to_tex(self.note) if self.note else r"Add the two tensors entry by entry.")

        if y_is_row and rows > 1:
            self.caption(r"$y$ has only one row, so it is \emph{broadcast}: reused for every row of $x$.", wait=0.3)
            texts = entry_texts(y.t)
            yb = Matrix([[texts[c % len(texts)] for c in range(cols)] for _ in range(rows)],
                        element_to_mobject=MathTex, h_buff=1.15, v_buff=0.8)
            yb.get_brackets().set_color(GREEN)
            yb.get_entries().set_color(GREEN)
            yb.match_height(x.matrix).move_to(y.matrix.get_center())
            yb_rows = yb.get_rows()
            label = VGroup(y.label, y.shape_label)
            self.play(ReplacementTransform(y.matrix.get_brackets(), yb.get_brackets()),
                      ReplacementTransform(y.matrix.get_entries(), yb_rows[0]),
                      label.animate.next_to(yb, UP, buff=0.25), run_time=1.2)
            for r in range(1, rows):
                self.play(TransformFromCopy(yb_rows[r - 1], yb_rows[r]), run_time=0.7)
            self.caption(r"Now the shapes match, so each output is $x_{ij} + y_j$.", wait=0.3)
            entries = list(yb.get_entries())
            self.source_override = lambda tid, flat, out_flat: entries[out_flat] if tid == y.t["id"] else None
            self.pool = list(x.entries) + entries
        n = self.out["size"]
        for flat in dict.fromkeys([0, min(cols + 2, n - 1)]):
            self.explain(flat, "full")
        self.quick_fill(list(range(n)), r"The same addition happens at every position.")

    def body_sum(self):
        x, out = self.build_mats()
        m = re.search(r"dim=([^,)]+)", self.result["code"])
        dim = m.group(1) if m else "None"
        arrow = MathTex(r"\xrightarrow{\ \texttt{dim=" + tex_escape(dim) + r"}\ }", font_size=44)
        row = self.layout([x, arrow, out])
        self.show_mats(row)
        what = {"None": "all entries", "0": "each column", "-2": "each column"}.get(dim, "each row")
        self.caption(md_to_tex(self.note) if self.note else rf"Add up {what} into a single number.")
        n = self.out["size"]
        for k in range(min(n, 3)):
            if k == 1:
                self.caption(r"The next one collapses the same way.", wait=0.2)
            self.merge(k, "full" if k < 2 else "fast")
        self.quick_fill(list(range(n)), r"Every slice has become a single number.")
        in_shape = ", ".join(map(str, self.inputs[0]["shape"]))
        out_shape = ", ".join(map(str, self.out["shape"])) + ("," if len(self.out["shape"]) == 1 else "")
        self.caption(rf"Summing over \texttt{{dim={tex_escape(dim)}}} removes that dimension: $({in_shape}) \to ({out_shape})$.", wait=1.2)

    def merge(self, flat: int, speed: str = "full"):
        """Reduction as motion: the slice's entries slide down into a row, + signs pop in
        between them as they converge, the row squeezes together and merges into one number,
        and that number drops into the output."""
        rt = 1.0 if speed == "full" else 0.6
        on, off = self.highlight(flat)
        self.play(*on, run_time=0.8 * rt)
        num, toks = self.equation(flat, "num")
        lhs = VGroup(num[0], num[1])
        shown = {tok.flat for tok in toks if tok.flat is not None}
        hidden = [f for tid, f in self.sources_of(flat) if f not in shown]
        x = self.mats[self.inputs[0]["id"]]

        # 1. copies of the entries slide down to their places in the equation
        moves, plus = [], []
        for m_, tok in zip(num[2:], toks):
            if tok.flat is not None:
                moves.append(ReplacementTransform(x.entry(tok.flat).copy(), m_, path_arc=-0.3))
            else:
                plus.append(m_)
        gap = next((m_ for m_, tok in zip(num[2:], toks) if tok.tex == r"\cdots"), None)
        extra = [x.entry(f).copy() for f in hidden]
        self.play(FadeIn(lhs), LaggedStart(*moves, lag_ratio=0.12),
                  *self.lift([x.entry(tok.flat) for tok in toks if tok.flat is not None]), run_time=1.6 * rt)
        # 2. the + signs appear between them as they converge
        self.play(LaggedStart(*[FadeIn(p_, scale=0.3) for p_ in plus], lag_ratio=0.15),
                  *[e.animate.move_to(gap).set_opacity(0) for e in extra] if gap is not None else [],
                  run_time=0.9 * rt)
        self.remove(*extra)
        self.wait(0.6 * rt)
        # 3. squeeze together, then merge into the single sum
        rhs = VGroup(*num[2:])
        self.play(rhs.animate.arrange(RIGHT, buff=0.04).scale(0.85).next_to(num[1], RIGHT, buff=0.2), run_time=0.8 * rt)
        value = self.value_equation(flat)
        self.play(ReplacementTransform(lhs[0], value[0]), ReplacementTransform(lhs[1], value[1]),
                  ReplacementTransform(rhs, value[2]), run_time=1.0 * rt)
        self.wait(0.4 * rt)
        # 4. the result lands in out
        self.play(self.fill(flat, value[2], run_time=0.9 * rt))
        self.play(FadeOut(value), *off(), run_time=0.5 * rt)

    def body_reshape(self):
        x, out = self.build_mats()
        arrow = MathTex(r"\longrightarrow", font_size=48)
        row = self.layout([x, arrow, out])
        self.show_mats(row)
        self.caption(r"\texttt{reshape} does no arithmetic --- it re-reads the same numbers in a new shape.", wait=0.8)

        idx = VGroup(*[MathTex(f"p={p}", font_size=20, color=GREY_B).next_to(e, DOWN, buff=0.06) for p, e in enumerate(x.entries)])
        self.play(FadeIn(idx, lag_ratio=0.08), run_time=1.0)
        self.caption(r"Read $x$ row by row, in order of position $p$\dots", wait=0.2)

        n = self.out["size"]
        strip = Matrix([entry_texts(x.t)], element_to_mobject=MathTex, h_buff=0.95)
        strip.get_brackets().set_color(GREY_B)
        strip.get_entries().set_color(BLUE)
        if strip.width > 12:
            strip.scale_to_fit_width(12)
        strip.move_to([0, EQ_Y, 0])
        strip_entries = list(strip.get_entries())
        self.play(FadeIn(strip.get_brackets()),
                  LaggedStart(*[AnimationGroup(TransformFromCopy(x.entries[p], strip_entries[p], path_arc=0.5),
                                               x.entries[p].animate(rate_func=there_and_back).set_opacity(0.12))
                                for p in range(n)], lag_ratio=0.18),
                  run_time=2.4)
        self.wait(0.5)
        self.caption(r"\dots then write them row by row into the new shape.", wait=0.2)
        moves = []
        for p in range(n):
            t = out.entry(p).copy().set_opacity(1).set_color(OUT_COLOR)
            self.filled[p] = t
            moves.append(AnimationGroup(ReplacementTransform(strip_entries[p], t, path_arc=-0.5), FadeOut(out.placeholders[p])))
        self.play(LaggedStart(*moves, lag_ratio=0.18), FadeOut(strip.get_brackets()), run_time=2.6)
        self.wait(0.6)
        self.caption(r"So every output entry is simply a copy of one input entry.", wait=0.2)
        for flat in dict.fromkeys([min(3, n - 1), min(4, n - 1)]):
            self.explain_copy(flat)
        self.play(FadeOut(idx), run_time=0.5)
        self.caption(r"Same numbers, same order --- only the shape changed.", wait=1.2)

    def explain_copy(self, flat: int):
        sym, toks = self.equation(flat, "sym")
        on, off = self.highlight(flat)
        self.play(*on, Write(sym), run_time=1.2)
        self.wait(0.5)
        num, _ = self.equation(flat, "num")
        self.play(ReplacementTransform(sym[0], num[0]), ReplacementTransform(sym[1], num[1]),
                  FadeOut(sym[2], shift=0.2 * UP, rate_func=QUICK), TransformFromCopy(self.mats[toks[0].tid].entry(toks[0].flat), num[2]),
                  *self.lift([self.mats[toks[0].tid].entry(toks[0].flat)]), run_time=1.3)
        self.wait(1.2)
        self.play(FadeOut(num), *off(), run_time=0.6)

    def body_conv2d(self):
        x, w, out = self.build_mats()
        # room inside x's brackets for the kernel weights that sit in each cell's top-right corner
        x = self.mats[x.t["id"]] = TensorMatrix(x.t, self.colors[x.t["id"]], bracket_room=0.6)
        if x.tiled or w.tiled:  # several channels: no single 2-D window to slide
            return self.body_generic_with(x, w, out)
        star, eq = MathTex(r"\star", font_size=48), MathTex("=", font_size=48)
        row = self.layout([x, star, w, eq, out])
        self.show_mats(row)
        self.caption(r"The kernel $w$ slides over $x$; each stop produces one output number.")

        xr, xc = display_shape(x.t)
        kr, kc = display_shape(w.t)
        orows, ocols = display_shape(out.t)
        code = self.result["code"]
        stride = int(re.search(r"stride=(\d+)", code).group(1)) if "stride=" in code else 1
        pad = int(re.search(r"padding=(\d+)", code).group(1)) if "padding=" in code else 0

        # Grid geometry of x, so positions outside it (padding) can be placed too.
        origin = x.entry(0).get_center()
        dx = (x.entry(1).get_center() - origin) if xc > 1 else RIGHT * 0.8
        dy = (x.entry(xc).get_center() - origin) if xr > 1 else DOWN * 0.8

        def cell(r: int, c: int):
            return origin + c * dx + r * dy

        def overlay(i: int, j: int):
            """The kernel laid on the window: a translucent maroon tile, each weight a small
            superscript in its cell's top-right corner, clear of the x digit below it."""
            r0, c0 = i * stride - pad, j * stride - pad
            ux, uy = np.linalg.norm(dx), np.linalg.norm(dy)
            ents = VGroup()
            for p in range(kr):
                for q in range(kc):
                    e = w.entry(p * kc + q).copy().scale(0.42)
                    ents.add(e.move_to(cell(r0 + p, c0 + q) + 0.24 * ux * RIGHT + 0.37 * uy * UP))
            top, bottom = cell(r0, c0), cell(r0 + kr - 1, c0 + kc - 1)
            tile = Rectangle(width=abs(bottom[0] - top[0]) + 0.92 * ux, height=abs(top[1] - bottom[1]) + 0.92 * uy)
            tile.move_to((top + bottom) / 2 + 0.06 * ux * RIGHT)
            tile.set_stroke(MAROON, 3, opacity=0.9).set_fill(MAROON, opacity=0.16)
            return VGroup(tile, ents)

        kern = overlay(0, 0)
        self.play(FadeIn(kern[0]), TransformFromCopy(VGroup(*[w.entry(k) for k in range(kr * kc)]), kern[1], path_arc=0.4),
                  run_time=1.8)
        self.caption(r"Lay the kernel on the window: each $x$ entry meets the small weight in its corner.", wait=0.4)

        weights = {k: kern[1][k] for k in range(kr * kc)}
        self.source_override = lambda tid, flat, out_flat: weights.get(flat) if tid == w.t["id"] and out_flat == 0 else None
        self.caption(r"Multiply each pair, then add everything up.", wait=0.2)
        self.explain(0, "full")
        self.source_override = None

        self.caption(r"Slide the kernel %s and repeat." % ("one step" if stride == 1 else f"{stride} steps"), wait=0)
        for k in range(1, orows * ocols):
            i, j = divmod(k, ocols)
            self.play(Transform(kern, overlay(i, j)), run_time=1.0, rate_func=smooth)
            val = self.value_equation(k)
            self.play(FadeIn(val, shift=0.2 * UP), run_time=0.5)
            self.play(self.fill(k, val[2], run_time=0.8))
            self.play(FadeOut(val), run_time=0.3)
        self.play(FadeOut(kern), run_time=0.5)
        self.caption(r"Every output pixel is one window of $x$ weighted by $w$.", wait=1.2)

    def body_generic_with(self, *mats):
        row = self.layout(list(mats), allow_stack=True)
        self.show_mats(row)
        n = self.out["size"]
        for k in range(min(n, 3)):
            self.explain(k, "full" if k < 2 else "fast")
        self.quick_fill(list(range(n)), "Every other entry follows the same rule.")


# ---- rendering ---------------------------------------------------------------------------------


def render(op: str, quality: str) -> Path:
    backend = get_backends()["torch"]
    if op not in backend.ops:
        raise SystemExit(f"unknown op '{op}'")
    inputs, params, note, summary = load_setup(op)
    result = backend.run(op, inputs, params, 0)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    dest = OUT_DIR / f"{op}.mp4"
    w, h, fps = (1280, 720, 30) if quality == "high" else (854, 480, 15)
    with tempfile.TemporaryDirectory(prefix="flowviz-manim-") as media:
        with tempconfig(
            {
                "media_dir": media,
                "pixel_width": w,
                "pixel_height": h,
                "frame_rate": fps,
                "background_color": BG,
                "disable_caching": True,
                "verbosity": "WARNING",
                "progress_bar": "none",
                "output_file": op,
            }
        ):
            scene = OpVideo(op, result, note, summary)
            scene.render()
            shutil.copyfile(scene.renderer.file_writer.movie_file_path, dest)
    write_poster(dest)
    return dest


def write_manifest(directory: Path | None = None) -> Path:
    """index.json listing every op that has a video, so the UI knows what exists."""
    import json

    directory = directory or OUT_DIR
    path = directory / "index.json"
    path.write_text(json.dumps({"videos": sorted(p.stem for p in directory.glob("*.mp4"))}, indent=2) + "\n")
    return path


def write_poster(video: Path) -> Path:
    """Still frame shown before playback (the video itself fades in from black)."""
    poster = video.with_suffix(".jpg")
    duration = float(
        subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
            capture_output=True, text=True, check=True,
        ).stdout
    )
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{duration * 0.4:.2f}", "-i", str(video),
         "-frames:v", "1", "-q:v", "4", str(poster)],
        check=True,
    )
    return poster


def main() -> None:
    global OUT_DIR
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ops", nargs="*")
    ap.add_argument("--all-pilot", action="store_true", help=f"render {', '.join(PILOT)}")
    ap.add_argument("--quality", choices=["low", "high"], default="high")
    ap.add_argument("--out-dir", type=Path, help="write here instead of the frontend (previews)")
    ap.add_argument("--manifest-only", action="store_true", help="just rescan and rewrite index.json")
    args = ap.parse_args()
    if args.out_dir:
        OUT_DIR = args.out_dir
    if args.manifest_only:
        print(f"  -> {write_manifest()}")
        return
    ops = list(dict.fromkeys(args.ops + (PILOT if args.all_pilot else [])))
    if not ops:
        ap.error("give op names or --all-pilot")
    for op in ops:
        print(f"rendering {op} …", flush=True)
        print(f"  -> {render(op, args.quality)}", flush=True)
    print(f"  -> {write_manifest()}", flush=True)


if __name__ == "__main__":
    main()
