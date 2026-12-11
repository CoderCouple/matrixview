"""Render a 3Blue1Brown-style explainer video for an op with Manim.

MatrixView publishes Shorts only (vertical voiced reels, videos/reels.py): the scenes here are what the
reels play, but the landscape videos this file can write are not used anywhere; don't render them for
the site.

    uv run --group video python videos/render.py matmul
    uv run --group video python videos/render.py --all-pilot [--quality low|high]
    uv run --group video python videos/render.py --backend numpy sum multiply swapaxes

Everything is typeset in LaTeX (MathTex/Tex). The video is built from the same
RunResult the UI uses: tensors become bracketed matrices, and each explained
output element is a chain of equations — symbolic → numbers → partial results →
value — that morph into one another (flowviz/exprtex.py tokens), with numbers
flying out of the source matrix entries and the result flying into the output.
Each tensor keeps one colour in matrices and equations alike.

pandas ops play table scenes (videos/pandas_scenes.py), one per family of what the op does to rows and cells.

Output: frontend/public/videos/<backend>/<op>.mp4 (+ .jpg poster), 720p30 for --quality high.

NumPy ops reuse the scene of their PyTorch twin (NUMPY_ARCHETYPE: `multiply` plays mul's
broadcast scene, `swapaxes` plays transpose's, ...). The scene reads NumPy's own call
arguments (OpVideo.kw), and every caption uses NumPy's words: array, axis, keepdims, np.<name>.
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
    ORANGE,
    PI,
    PINK,
    PURPLE,
    RED,
    RIGHT,
    TEAL,
    UL,
    UP,
    UR,
    WHITE,
    YELLOW,
    AnimationGroup,
    Arrow,
    Axes,
    Brace,
    Create,
    DashedLine,
    Dot,
    GrowArrow,
    NumberLine,
    Circle,
    GrowFromCenter,
    GrowFromEdge,
    Line,
    FadeIn,
    FadeOut,
    Indicate,
    Cross,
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mpl_scenes import MplScenes  # noqa: E402
from pandas_scenes import PandasScenes  # noqa: E402

PILOT = ["matmul", "add", "sum", "reshape", "conv2d"]
VIDEO_ROOT = ROOT / "frontend" / "public" / "videos"
OUT_DIR = VIDEO_ROOT / "torch"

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


def load_setup(op: str, lib: str = "torch") -> tuple[dict, dict, str, str]:
    """(inputs, params, note, summary) from the op's lesson example, else defaults."""
    try:
        from flowviz.lessons import load_lessons

        lesson = load_lessons(lib).get(op)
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
        d = 1 if m >= 100 or all(abs(v * 10 - round(v * 10)) < 1e-6 for v in finite) else 2
        fmt = lambda v: f"{v:.{d}f}"  # noqa: E731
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
                "—": "---", "–": "--", "ₖ": r"$_k$", "ⱼ": r"$_j$", "ᵢ": r"$_i$", "ₙ": r"$_n$", "ₒ": r"$_o$",
                "σ": r"$\sigma$", "↔": r"$\leftrightarrow$", "⌊": r"$\lfloor$", "⌋": r"$\rfloor$", "∞": r"$\infty$", "ᵀ": r"$^{\mathsf T}$",
                "∝": r"$\propto$", "°": r"$^\circ$", "±": r"$\pm$"}


CODE_ASCII = str.maketrans({"−": "-", "…": "...", "×": "x", "→": "->", "—": "--", "–": "-", "’": "'"})  # `code` is typewriter, not math


def md_to_tex(text: str, angles: bool = False) -> str:
    """Lesson markdown/plain text -> safe Tex: `code` -> \\texttt, **bold** dropped, $math$ kept.

    angles=True also typesets < and > as math (text-mode < and > print as ¡ and ¿); NumPy videos use it."""
    table = {**UNICODE_MATH, "<": "$<$", ">": "$>$"} if angles else UNICODE_MATH
    # x̄ (a letter + combining macron, or precomposed ā) -> $\bar{x}$, kept as math by the split below
    text = re.sub(r"(\w)\u0304", lambda m: "$\\bar{" + m.group(1) + "}$", text.replace("ā", "a\u0304"))
    out = []
    for part in re.split(r"(\$[^$]+\$|`[^`]+`)", text):
        if len(part) > 1 and part[0] == part[-1] == "$":
            out.append(part)
        elif len(part) > 1 and part[0] == part[-1] == "`":
            code = part[1:-1].translate(CODE_ASCII)
            out.append(r"\texttt{" + tex_escape(code) + "}")
        else:
            out.append("".join(table.get(c, c) for c in tex_escape(part.replace("**", ""))))
    return "".join(out)


def rule_parts(op: str, result: dict, lib: str = "torch", kw: dict | None = None) -> list[tuple[str, str | None]]:
    """The op's rule as colourable MathTex parts: (tex, tensor name or None).

    `op` is the scene archetype; for NumPy, `kw` holds the call's own arguments (axis, ddof, ...)."""
    if lib in ("pandas", "mpl"):  # tables / figures: the explanation's plain-text rule (op names like sum would match torch's rules)
        return []
    ins = {t["name"]: t for t in result["tensors"] if t["role"] == "input"}
    out = r"\mathrm{out}"
    kw = kw or {}
    if lib == "numpy":
        parts = numpy_rule_parts(op, result, ins, kw)
        if parts is not None:
            return parts
    match op:
        case "matmul":
            return [(out + "_{ij}", "out"), ("=", None), (r"\sum_k", None), ("a_{ik}", "a"), (r"\,", None), ("b_{kj}", "b")]
        case "add":
            yi = "y_{j}" if len(ins["y"]["shape"]) == 1 else "y_{ij}"
            return [(out + "_{ij}", "out"), ("=", None), ("x_{ij}", "x"), ("+", None), (yi, "y")]
        case "mean" | "prod" | "std" | "norm" | "max" | "argmax" | "cumsum":
            m = re.search(r"dim=(-?\d+)", result["code"])
            red = "i" if m and int(m.group(1)) % 2 == 0 and len(ins["x"]["shape"]) == 2 else "j"  # the summed-over index
            kept = "j" if red == "i" else "i"
            xs = r"x_{ij}"
            body = {
                "mean": [(r"\frac{1}{n}\sum_" + red, None), (xs, "x")],
                "prod": [(r"\prod_" + red, None), (xs, "x")],
                "std": [(r"\sqrt{\tfrac{1}{n-1}\textstyle\sum_" + red + r"(x_{ij} - \bar{x}_" + kept + r")^2}", "x")],
                "norm": [(r"\sqrt{\textstyle\sum_" + red + r" x_{ij}^2}", "x")],
                "argmax": [(r"\operatorname*{argmax}_" + red, None), (xs, "x")],
                "max": [(r"\max_" + red, None), (xs, "x")],
            }
            if op == "cumsum":
                return [(out + "_{ij}", "out"), ("=", None), (r"\sum_{k \le " + red + "}", None),
                        ((r"x_{kj}" if red == "i" else r"x_{ik}"), "x")]
            lhs = (r"\mathrm{val}_" + kept) if op == "max" else (out + "_" + kept)
            return [(lhs, "out"), ("=", None), *body[op]]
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
        case "add" | "sub" | "mul" | "div" if len(ins) == 2:
            osh = next(t for t in result["tensors"] if t["role"] == "output")["shape"]
            xs, ys = ins["x"]["shape"], ins["y"]["shape"]
            sym = {"add": "+", "sub": "-", "mul": r"\cdot", "div": "/"}[op]
            return [(out + "_{" + "ij"[2 - len(osh):] + "}", "out"), ("=", None), (f"x_{{{bsub(xs, osh)}}}", "x"), (sym, None),
                    (f"y_{{{bsub(ys, osh)}}}", "y")]
        case "where":
            osh = next(t for t in result["tensors"] if t["role"] == "output")["shape"]
            return [(out + "_{ij}", "out"), ("=", None), (f"x_{{{bsub(ins['x']['shape'], osh)}}}", "x"), (r"\text{ if }", None),
                    (f"c_{{{bsub(ins['cond']['shape'], osh)}}}", "cond"), (r"\text{ else }", None), (f"y_{{{bsub(ins['y']['shape'], osh)}}}", "y")]
        case "masked_fill":
            osh = ins["x"]["shape"]
            v = re.search(r"masked_fill\(mask, ([-\d.]+)\)", result["code"])
            return [(out + "_{ij}", "out"), ("=", None), ((v.group(1) if v else "v"), None), (r"\text{ if }", None),
                    (f"m_{{{bsub(ins['mask']['shape'], osh)}}}", "mask"), (r"\text{ else }", None), ("x_{ij}", "x")]
        case "conv2d":
            return [(out + "_{ij}", "out"), ("=", None), (r"\sum_{p,q}", None), (r"x_{i+p,\,j+q}", "x"), (r"\,", None), ("w_{pq}", "weight")]
    return []


def numpy_rule_parts(op: str, result: dict, ins: dict, kw: dict) -> list[tuple[str, str | None]] | None:
    """Rules that depend on NumPy's arguments (axis, ddof, n) or exist only in NumPy; None = same as torch."""
    out = r"\mathrm{out}"
    osh = next(t for t in result["tensors"] if t["role"] == "output")["shape"]
    reductions = {"sum", "mean", "prod", "std", "var", "norm", "max", "min", "argmax", "argmin", "cumsum", "cumprod",
                  "median", "any", "all"}
    if op in reductions and "x" in ins:
        axis = kw.get("axis")
        two_d = len(ins["x"]["shape"]) == 2
        if axis is None and op not in ("cumsum", "cumprod"):
            body = {"sum": r"\sum_{i,j}", "prod": r"\prod_{i,j}", "max": r"\max_{i,j}", "min": r"\min_{i,j}",
                    "mean": r"\frac{1}{n}\sum_{i,j}", "any": r"\bigvee_{i,j}", "all": r"\bigwedge_{i,j}"}.get(op)
            return [(out, "out"), ("=", None), (body, None), ("x_{ij}", "x")] if body else None
        red = "i" if two_d and axis is not None and axis % 2 == 0 else "j"  # the reduced index
        kept = "j" if red == "i" else "i"
        xs = "x_{ij}"
        n = r"n" if kw.get("ddof", 0) == 0 else rf"n - {kw['ddof']}"
        dev = r"\textstyle\sum_" + red + r"(x_{ij} - \bar{x}_" + kept + r")^2"
        body = {
            "sum": [(r"\sum_" + red, None), (xs, "x")],
            "mean": [(r"\frac{1}{n}\sum_" + red, None), (xs, "x")],
            "prod": [(r"\prod_" + red, None), (xs, "x")],
            "std": [(r"\sqrt{\tfrac{1}{" + n + "}" + dev + "}", "x")],
            "var": [(r"\tfrac{1}{" + n + "}" + dev, "x")],
            "norm": [(r"\sqrt{\textstyle\sum_" + red + r" x_{ij}^2}", "x")],
            "max": [(r"\max_" + red, None), (xs, "x")],
            "min": [(r"\min_" + red, None), (xs, "x")],
            "argmax": [(r"\operatorname*{argmax}_" + red, None), (xs, "x")],
            "argmin": [(r"\operatorname*{argmin}_" + red, None), (xs, "x")],
            "median": [(r"\operatorname*{median}_" + red, None), (xs, "x")],
            "any": [(r"\bigvee_" + red, None), (xs, "x")],
            "all": [(r"\bigwedge_" + red, None), (xs, "x")],
        }
        if op in ("cumsum", "cumprod"):
            big = r"\sum" if op == "cumsum" else r"\prod"
            return [(out + "_{ij}", "out"), ("=", None), (big + r"_{k \le " + red + "}", None),
                    ((r"x_{kj}" if red == "i" else r"x_{ik}"), "x")]
        return [(out + "_" + kept, "out"), ("=", None), *body[op]]
    if op == "diff" and kw.get("n") == 1 and len(ins["x"]["shape"]) == 2:
        rows = kw.get("axis", -1) % 2 == 0
        nxt = r"x_{i+1,\,j}" if rows else r"x_{i,\,j+1}"
        return [(out + "_{ij}", "out"), ("=", None), (nxt, "x"), ("-", None), ("x_{ij}", "x")]
    if op == "repeat_each" and kw.get("axis") is not None and len(ins["x"]["shape"]) == 2:
        r = kw["repeats"]
        src = rf"x_{{\lfloor i/{r} \rfloor,\, j}}" if kw["axis"] % 2 == 0 else rf"x_{{i,\, \lfloor j/{r} \rfloor}}"
        return [(out + "_{ij}", "out"), ("=", None), (src, "x")]
    if op in ("permute", "transpose") and "x" in ins:  # np.transpose(x, axes) / np.swapaxes(x, a, b)
        R = len(ins["x"]["shape"])
        if op == "permute":
            axes = list(kw["axes"]) if kw.get("axes") is not None else list(reversed(range(R)))
        else:
            axes = list(range(R))
            a1, a2 = int(kw["axis1"]) % R, int(kw["axis2"]) % R
            axes[a1], axes[a2] = axes[a2], axes[a1]
        letters = "ijkl"[:R]
        src = "".join(letters[axes.index(a)] for a in range(R))  # x's axis a is read by output axis axes.index(a)
        return [(out + "_{" + letters + "}", "out"), ("=", None), ("x_{" + src + "}", "x")]
    if op == "diag" and len(ins["x"]["shape"]) == 1:
        k = int(kw.get("k", 0))
        cell = "i,i" if k == 0 else (rf"i,\,i+{k}" if k > 0 else rf"i+{-k},\,i")
        return [(out + "_{" + cell + "}", "out"), ("=", None), ("x_i", "x"), (r"\quad(\text{every other cell } 0)", None)]
    if op == "trace":
        return [(out, "out"), ("=", None), (r"\sum_i", None), ("x_{ii}", "x")]
    if op == "whole" and result["op"] == "inv":
        return [("x", "x"), (r"\;@\;", None), (out, "out"), ("=", None), ("I", None),
                (r"\quad(\text{every entry of out depends on all of } x)", None)]
    if op == "nonzero":
        return [(r"(\mathrm{out0}_k,\, \mathrm{out1}_k)", "out"), ("=", None), (r"\text{coordinates of the } k\text{-th non-zero } x", "x")]
    if op == "argwhere":
        return [(out + "_{k,:}", "out"), ("=", None), (r"\text{coordinates of the } k\text{-th non-zero } x", "x")]
    if op == "unique":
        return [(out, "out"), ("=", None), (r"\text{the distinct values of } x\text{, sorted}", "x")]
    if op == "extract":
        return [(out, "out"), ("=", None), (r"x_{ij}", "x"), (r"\text{ for every } (i, j) \text{ where }", None), (r"c_{ij}", "cond"),
                (r"\text{, in row-major order}", None)]
    if op == "searchsorted":
        return [(out + "_n", "out"), ("=", None), (r"\#\{\, i : ", None), ("a_i", "a"), ("<", None), ("v_n", "v"), (r"\,\}", None)]
    if op == "meshgrid":
        ij = kw.get("indexing") == "ij"
        return [(out + "0_{ij}", "out"), ("=", None), ("x_i" if ij else "x_j", "x"), (r",\qquad", None),
                (out + "1_{ij}", "out"), ("=", None), ("y_j" if ij else "y_i", "y")]
    if op in ("maximum", "minimum", "mod") and len(ins) == 2:
        xs, ys = ins["x"]["shape"], ins["y"]["shape"]
        lhs = out + "_{" + "ij"[2 - len(osh):] + "}"
        xi, yi = f"x_{{{bsub(xs, osh)}}}", f"y_{{{bsub(ys, osh)}}}"
        if op == "mod":
            return [(lhs, "out"), ("=", None), (xi, "x"), (r"\bmod", None), (yi, "y")]
        return [(lhs, "out"), ("=", None), ({"maximum": r"\max(", "minimum": r"\min("}[op], None), (xi, "x"), (",", None),
                (yi, "y"), (")", None)]
    return None


# ---- archetype: elementwise functions ----------------------------------------------------
#
# One value in, one value out, through a curve. Each op names its formula, the curve to plot
# (numpy), the view window, how an argument is written inside the formula, and what makes its
# shape distinctive. FunctionScene (OpVideo.body_function) does the rest, so a new unary op
# only needs an entry here.

# Default inputs for these ops are poor for a graph (positive aranges, random noise), so each
# gets a hand-picked spread of ≤ 12 values covering the interesting part of its curve.
SPREAD = [[-2.0, -1.0, -0.5, 0.0], [0.5, 1.0, 1.5, 2.0]]
FAMILY_SETUPS: dict[str, dict] = {
    "exp": {"inputs": {"x": {"values": SPREAD, "shape": [2, 4]}}},
    "log": {"inputs": {"x": {"values": [[0.25, 0.5, 1.0, 1.5], [2.0, 3.0, 4.0, 5.0]], "shape": [2, 4]}}},  # x > 0 only
    "sqrt": {"inputs": {"x": {"values": [[0.0, 0.25, 0.5, 1.0], [2.0, 4.0, 6.25, 9.0]], "shape": [2, 4]}}},  # x ≥ 0 only
    "abs": {"inputs": {"x": {"values": SPREAD, "shape": [2, 4]}}},
    "relu": {"inputs": {"x": {"values": SPREAD, "shape": [2, 4]}}},
    "sigmoid": {"inputs": {"x": {"values": [[-4.0, -2.0, -1.0, 0.0], [0.5, 1.0, 2.0, 4.0]], "shape": [2, 4]}}},
    "tanh": {"inputs": {"x": {"values": [[-3.0, -1.5, -0.5, 0.0], [0.5, 1.0, 1.5, 3.0]], "shape": [2, 4]}}},
    "pow": {"inputs": {"x": {"values": SPREAD, "shape": [2, 4]}}, "params": {"exponent": 2.0}},
    "clamp": {"inputs": {"x": {"values": [[-2.0, -1.5, -1.0, -0.5], [0.0, 0.5, 1.5, 2.0]], "shape": [2, 4]}},
              "params": {"min": -1.0, "max": 1.0}},  # values on both sides of both bounds
    "gt": {"inputs": {"x": {"values": SPREAD, "shape": [2, 4]}}, "params": {"other": 0.0}},
    "dropout": {"inputs": {"x": {"values": [[1.0, 2.0, 3.0, 4.0], [5.0, 6.0, 7.0, 8.0]], "shape": [2, 4]}}, "params": {"p": 0.5}},
}


# ---- archetype: elementwise binary + broadcasting ------------------------------------------
#
# Setups that actually broadcast (several defaults are same-shape), with small readable values.
FAMILY_SETUPS.update({
    "add": {"inputs": {"x": {"values": [[0.0, 1.0, 2.0, 3.0], [4.0, 5.0, 6.0, 7.0], [8.0, 9.0, 10.0, 11.0]], "shape": [3, 4]},
                       "y": {"values": [10.0, 20.0, 30.0, 40.0], "shape": [4]}}},            # (3,4) + (4,)
    "sub": {"inputs": {"x": {"values": [[10.0, 11.0, 12.0, 13.0], [20.0, 21.0, 22.0, 23.0], [30.0, 31.0, 32.0, 33.0]], "shape": [3, 4]},
                       "y": {"values": [1.0, 2.0, 3.0, 4.0], "shape": [4]}}},                # (3,4) − (4,)
    "mul": {"inputs": {"x": {"values": [[1.0], [2.0], [3.0]], "shape": [3, 1]},
                       "y": {"values": [[1.0, 2.0, 3.0, 4.0]], "shape": [1, 4]}}},           # (3,1) × (1,4): a times table
    "div": {"inputs": {"x": {"values": [[2.0, 6.0, 12.0], [4.0, 9.0, 8.0]], "shape": [2, 3]},
                       "y": {"values": [2.0, 3.0, 4.0], "shape": [3]}}},                     # (2,3) ÷ (3,): whole-number results
    "where": {"inputs": {"cond": {"values": [[True, False, True, False], [False, True, True, False]], "shape": [2, 4], "dtype": "bool"},
                         "x": {"values": [[1.0, 2.0, 3.0, 4.0], [5.0, 6.0, 7.0, 8.0]], "shape": [2, 4]},
                         "y": {"values": [-1.0, -2.0, -3.0, -4.0], "shape": [4]}}},          # y (4,) broadcasts over rows
    "masked_fill": {"inputs": {"x": {"values": [[1.0, 2.0, 3.0, 4.0], [5.0, 6.0, 7.0, 8.0]], "shape": [2, 4]},
                               "mask": {"values": [True, False, False, True], "shape": [4], "dtype": "bool"}},
                    "params": {"value": -1.0}},                                              # mask (4,) picks whole columns
})
# ---- archetype: reductions -------------------------------------------------------------------
# Small 2-row inputs chosen for whole-number results (sum keeps its lesson example):
#   mean [[1,2,6],[3,5,7]] → 3, 5          prod [[1,2,3],[2,2,5]] → 6, 20
#   std  [[2,4,6],[1,4,7]] → 2, 3 (unbiased) norm [[3,4,0],[1,2,2]] → 5, 3
#   max / argmax [[3,7,2,5],[6,1,8,4]] → 7 @1, 8 @2 (clear winners, no ties)
#   cumsum [[1,2,3,4],[2,0,1,5]] → running totals
REDUCE_OPS = {"sum", "mean", "prod", "std", "norm", "max", "argmax", "cumsum"}
_R = lambda v: {"inputs": {"x": {"values": v, "shape": [len(v), len(v[0])]}}, "params": {"dim": 1}}  # noqa: E731
FAMILY_SETUPS.update({
    "sum": _R([[0.0, 1.0, 2.0], [3.0, 4.0, 5.0]]),
    "mean": _R([[1.0, 2.0, 6.0], [3.0, 5.0, 7.0]]),
    "prod": _R([[1.0, 2.0, 3.0], [2.0, 2.0, 5.0]]),
    "std": _R([[2.0, 4.0, 6.0], [1.0, 4.0, 7.0]]),
    "norm": _R([[3.0, 4.0, 0.0], [1.0, 2.0, 2.0]]),
    "max": _R([[3.0, 7.0, 2.0, 5.0], [6.0, 1.0, 8.0, 4.0]]),
    "argmax": _R([[3.0, 7.0, 2.0, 5.0], [6.0, 1.0, 8.0, 4.0]]),
    "cumsum": _R([[1.0, 2.0, 3.0, 4.0], [2.0, 0.0, 1.0, 5.0]]),
})

# ---- archetype: movement (values move, no arithmetic) ----------------------------------------
MOVE_OPS = {"reshape", "flatten", "permute", "transpose", "flip", "roll", "unsqueeze", "squeeze", "expand", "repeat",
            "cat", "stack", "chunk", "narrow", "pad"}
# Defaults are already small and clear; only transpose (smaller, non-square) and cat/stack
# (distinct b values) need setups. reshape keeps its lesson example.
FAMILY_SETUPS.update({
    "transpose": {"inputs": {"x": {"shape": [2, 3]}}},
    "cat": {"inputs": {"b": {"values": [[6.0, 7.0, 8.0], [9.0, 10.0, 11.0]], "shape": [2, 3]}}},
    "stack": {"inputs": {"b": {"values": [[6.0, 7.0, 8.0], [9.0, 10.0, 11.0]], "shape": [2, 3]}}},
})
# What PyTorch hands back: a view sharing x's memory, or a fresh copy.
MEMORY = {
    "reshape": "a view when the layout allows it (otherwise a copy)", "flatten": "a view when possible",
    "permute": "a view --- shares memory with $x$", "transpose": "a view --- shares memory with $x$",
    "flip": "a copy", "roll": "a copy", "unsqueeze": "a view", "squeeze": "a view",
    "expand": "a view --- no new memory", "repeat": "a copy --- new memory", "cat": "a copy", "stack": "a copy",
    "chunk": "views into $x$", "narrow": "a view", "pad": "a copy",
}

# Ops whose lesson example is poor for its video; FAMILY_SETUPS wins for these (see reasons inline).
FAMILY_FORCE: dict[str, str] = {}

# ---- archetype: indexing / selection ----------------------------------------------------------
SELECT_OPS = {"gather", "index_select", "topk", "sort", "tril", "triu"}

# ---- archetypes: contractions, sliding windows, normalization, creation -----------------------
CONTRACT_OPS = {"matmul", "bmm", "dot", "outer", "einsum", "linear"}
WINDOW_OPS = {"conv1d", "conv2d", "max_pool2d", "avg_pool2d"}
NORM_OPS = {"softmax", "layer_norm"}
CREATE_OPS = {"arange", "linspace", "eye"}
SHARED_K = PINK  # colour of a contracted (summed-away) index

BROADCAST_OPS = {"add": "+", "sub": "-", "mul": r"\times", "div": r"\div", "where": None, "masked_fill": None}
# Per-axis colours from the UI (frontend/src/styles.css --axis-0..2). The dark-theme values of the
# same hues are used: the light-theme ones (#c2410c, #0f766e, #7c3aed) are too dark on the video's
# near-black background.
AXIS_COLORS = ["#fb923c", "#2dd4bf", "#a78bfa"]

# ---- NumPy ---------------------------------------------------------------------------------------
#
# A NumPy op plays the scene of its PyTorch twin (its "archetype"); ops without a twin get the
# nearest archetype or a small scene of their own (named here so they can't collide with a torch op).
# Anything not listed is its own archetype (sum → sum, flip → flip, ...).
NUMPY_ARCHETYPE = {
    # elementwise
    "multiply": "mul", "subtract": "sub", "divide": "div", "power": "pow", "clip": "clamp", "greater": "gt",
    # movement
    "transpose": "permute", "swapaxes": "transpose", "ravel": "flatten", "expand_dims": "unsqueeze",
    "broadcast_to": "expand", "tile": "repeat", "concatenate": "cat", "vstack": "cat", "hstack": "cat", "split": "chunk",
    "repeat": "repeat_each",  # np.repeat repeats each element in place; torch's x.repeat is np.tile
    # creation from a shape (or another array's shape)
    "zeros": "fill", "ones": "fill", "full": "fill", "zeros_like": "fill", "ones_like": "fill", "full_like": "fill",
    # selection
    "take": "index_select", "take_along_axis": "gather",
    # whole-matrix results: no per-element formula
    "inv": "whole", "det": "whole",
}
BROADCAST_OPS.update({"maximum": None, "minimum": None, "mod": r"\bmod"})
REDUCE_OPS |= {"min", "argmin", "var", "median", "cumprod", "any", "all", "diff"}
MOVE_OPS |= {"repeat_each", "diag", "meshgrid"}
SELECT_OPS |= {"extract", "nonzero", "argwhere", "unique", "argsort", "searchsorted"}
CONTRACT_OPS |= {"inner", "tensordot", "trace"}

# What NumPy hands back (checked with np.shares_memory on NumPy 2.x).
NUMPY_MEMORY = {
    "reshape": "a view when the layout allows it (otherwise a copy)", "ravel": "a view when possible (otherwise a copy)",
    "transpose": "a view --- shares memory with $x$", "swapaxes": "a view --- shares memory with $x$",
    "flip": "a view --- shares memory with $x$, read backwards", "roll": "a copy",
    "expand_dims": "a view", "squeeze": "a view", "broadcast_to": "a read-only view --- no new memory",
    "tile": "a copy --- new memory", "repeat": "a copy --- new memory", "concatenate": "a copy", "stack": "a copy",
    "vstack": "a copy", "hstack": "a copy", "split": "views into $x$", "pad": "a copy",
    "diag": "a new array", "meshgrid": "two new arrays (copies)",
}

# Ops whose NumPy lesson example is poor for its video (see reasons inline); these setups win.
NUMPY_FORCE: dict[str, dict] = {
    # the lesson's log(0) = -inf and log(100) don't fit on one graph; keep x > 0 and small
    "log": {"inputs": {"x": {"values": [[0.25, 0.5, 1.0, 1.5], [2.0, 3.0, 4.0, 5.0]], "shape": [2, 4]}}},
}


def archetype(op: str, lib: str) -> str:
    """The scene an op plays: itself for torch, its twin's (or its own small) scene for NumPy."""
    return NUMPY_ARCHETYPE.get(op, op) if lib == "numpy" else op


def as2d(shape: list[int]) -> tuple[int, int]:
    """Shape as (rows, cols) for display; 1-D is one row."""
    if len(shape) == 0:
        return 1, 1
    if len(shape) == 1:
        return 1, shape[0]
    return int(np.prod(shape[:-1])), shape[-1]


def bsub(shape: list[int], out_shape: list[int], letters: str = "ij") -> str:
    """Subscript an input uses under broadcasting: its own dims, right-aligned; size-1 dims → 0."""
    off = len(out_shape) - len(shape)
    return "".join("0" if (d == 1 and out_shape[off + k] != 1) else letters[off + k] for k, d in enumerate(shape))


class Fn:
    def __init__(self, rule, apply, f, x_range, y_range, color, caption, character=None, y_label="y", step=False, jumps=None):
        self.rule = rule  # MathTex for the formula, e.g. \sigma(x)=\frac{1}{1+e^{-x}}
        self.apply = apply  # arg tex -> (MathTex parts, index of the part holding the arg)
        self.f = f  # numpy curve
        self.x_range, self.y_range = x_range, y_range  # (min, max, tick step)
        self.color = color
        self.caption = caption  # what makes this function's shape distinctive
        self.character = character  # optional extras on the graph: asymptotes, bands, the kink
        self.y_label = y_label
        self.step = step  # draw as a step function (gt)
        self.jumps = jumps  # x positions where the curve jumps (round, floor, sign): drawn with gaps there


def _call(name: str):
    return lambda a: ([name + "(", a, ")"], 1)


def _paren_if_negative(a: str) -> str:
    return f"({a})" if a.startswith("-") else a


def function_spec(op: str, params: dict, lib: str = "torch") -> Fn | None:
    p = {**{k: v for k, v in (FAMILY_SETUPS.get(op, {}).get("params", {})).items()}, **params}
    match op:
        case "exp":
            return Fn(r"\exp(x) = e^{x}", lambda a: ([r"e^{%s}" % a], 0), np.exp, (-2.5, 2.5, 1), (-0.5, 8, 2), RED,
                      r"$e^{x}$ is always positive and grows faster and faster.", "asymptote_y0")
        case "log":
            return Fn(r"\ln(x)", _call(r"\ln"), np.log, (0, 5.5, 1), (-1.6, 1.8, 1), GREEN,
                      r"$\ln$ is only defined for $x > 0$; it crosses zero at $x = 1$ and grows ever slower.", "asymptote_x0")
        case "sqrt":
            return Fn(r"\sqrt{x}", lambda a: ([r"\sqrt{%s}" % a], 0), np.sqrt, (0, 9.5, 1), (0, 3.3, 1), GOLD,
                      r"$\sqrt{x}$ needs $x \ge 0$ and flattens out as $x$ grows.")
        case "abs":
            return Fn(r"|x|", lambda a: (["|", a, "|"], 1), np.abs, (-2.5, 2.5, 1), (-0.5, 2.5, 1), PINK,
                      r"$|x|$ flips negatives up: a V with its point at $0$.")
        case "relu":
            return Fn(r"\mathrm{relu}(x) = \max(0,\, x)", lambda a: ([r"\max(0,\,", a, ")"], 1), lambda x: np.maximum(0, x),
                      (-2.5, 2.5, 1), (-0.5, 2.5, 1), ORANGE, r"Negatives are flattened to $0$; positives pass straight through.", "kink")
        case "sigmoid":
            return Fn(r"\sigma(x) = \frac{1}{1 + e^{-x}}", _call(r"\sigma"), lambda x: 1 / (1 + np.exp(-x)), (-5, 5, 1), (-0.2, 1.2, 1),
                      PURPLE, r"Every input is squashed into $(0, 1)$.", "asymptotes_01")
        case "tanh":
            return Fn(r"\tanh(x) = \frac{e^{x} - e^{-x}}{e^{x} + e^{-x}}", _call(r"\tanh"), np.tanh, (-3.5, 3.5, 1), (-1.3, 1.3, 1),
                      TEAL, r"Every input is squashed into $(-1, 1)$, centred on $0$.", "asymptotes_pm1")
        case "pow":
            e = p.get("exponent", 2.0)
            et = f"{e:g}"
            return Fn(r"x^{%s}" % et, lambda a: ([r"{%s}^{%s}" % (_paren_if_negative(a), et)], 0), lambda x: np.power(x, e),
                      (-2.5, 2.5, 1), (-0.5, 4.5, 1), MAROON,
                      rf"Exponent $p = {et}$: negatives come out positive, and big values grow fast.")
        case "clamp":
            lo, hi = p.get("min", -1.0), p.get("max", 1.0)
            name = r"\mathrm{clip}" if lib == "numpy" else r"\mathrm{clamp}"
            return Fn(name + r"(x) = \min(\max(x,\, %g),\, %g)" % (lo, hi), _call(name),
                      lambda x: np.clip(x, lo, hi), (-2.5, 2.5, 1), (lo - 0.8, hi + 0.8, 1), ORANGE,
                      rf"Values below ${lo:g}$ or above ${hi:g}$ are flattened onto the band edges.", ("band", lo, hi))
        case "gt":
            o = p.get("other", 0.0)
            return Fn(r"x > %g" % o, lambda a: ([a, r"> %g" % o], 0), lambda x: (x > o).astype(float), (-2.5, 2.5, 1),
                      (-0.3, 1.4, 1), TEAL, rf"A step: \texttt{{False}} up to ${o:g}$, \texttt{{True}} after it.", ("step", o),
                      step=True)
        # NumPy-only elementwise functions
        case "square":
            return Fn(r"x^{2}", lambda a: ([r"{%s}^{2}" % _paren_if_negative(a)], 0), np.square, (-3.5, 3.5, 1), (-1, 10, 2), MAROON,
                      r"$x^2$ is never negative: $-3$ and $3$ both land on $9$.")
        case "round":
            dec = int(p.get("decimals", 0))
            rule = r"\mathrm{round}(x)" if dec == 0 else r"\mathrm{round}(x,\, %d)" % dec
            unit = 10.0 ** -dec
            return Fn(rule, _call(r"\mathrm{round}"), lambda x: np.round(x, dec), (-2.5, 2.5, 1), (-2.5, 2.5, 1), GOLD,
                      r"Nearest whole number; exact halves go to the \emph{even} one: $0.5 \to 0$, $1.5 \to 2$, $2.5 \to 2$.", jumps=[(k + 0.5) * unit for k in range(-40, 40)])
        case "floor":
            return Fn(r"\lfloor x \rfloor", lambda a: ([r"\lfloor", a, r"\rfloor"], 1), np.floor, (-3.5, 3.5, 1), (-3.5, 3.5, 1), GOLD,
                      r"A staircase that always steps \emph{down}: $-1.5 \to -2$ (towards $-\infty$, not towards $0$).",
                      jumps=list(range(-40, 41)))
        case "sign":
            return Fn(r"\mathrm{sign}(x)", _call(r"\mathrm{sign}"), np.sign, (-3.5, 3.5, 1), (-1.6, 1.6, 1), TEAL,
                      r"$-1$ for every negative, $+1$ for every positive --- and exactly $0$ at $0$.", "sign_dot", jumps=[0.0])
        case "sin":
            return Fn(r"\sin(x)", _call(r"\sin"), np.sin, (-2, 6.6, 1), (-1.4, 1.4, 1), BLUE,
                      r"$x$ is in \emph{radians}: $\sin$ swings between $-1$ and $1$ and repeats every $2\pi \approx 6.28$.",
                      "asymptotes_pm1")
        case "cos":
            return Fn(r"\cos(x)", _call(r"\cos"), np.cos, (-2, 6.6, 1), (-1.4, 1.4, 1), GREEN,
                      r"$\cos$ is $\sin$ shifted left by $\pi/2$: it starts at $1$ when $x = 0$ and repeats every $2\pi$.",
                      "asymptotes_pm1")
    return None


def nice_step(span: float) -> float:
    """A 1/2/5 × 10^k tick step giving about 6 ticks over `span`."""
    raw = max(span / 6, 1e-9)
    mag = 10 ** np.floor(np.log10(raw))
    step = float(next(m * mag for m in (1, 2, 5, 10) if m * mag >= raw))
    return int(step) if step.is_integer() else step  # an int step gives whole-number tick labels


def fit_window(fn: Fn, xs: list[float], ys: list[float]) -> Fn:
    """Widen the graph window (NumPy lesson examples) so every input and output point is on screen."""
    x0, x1, xstep = fn.x_range
    y0, y1, ystep = fn.y_range
    if xs and (min(xs) < x0 or max(xs) > x1):
        lo, hi = min(x0, min(xs) - 0.1 * (max(xs) - min(xs)) - 0.3), max(x1, max(xs) + 0.1 * (max(xs) - min(xs)) + 0.3)
        fn.x_range = (lo, hi, nice_step(hi - lo))
    if ys and (min(ys) < y0 or max(ys) > y1):
        lo, hi = min(y0, min(ys) - 0.08 * (max(ys) - min(ys)) - 0.3), max(y1, max(ys) + 0.08 * (max(ys) - min(ys)) + 0.3)
        fn.y_range = (lo, hi, nice_step(hi - lo))
    # both axes must cross at 0 inside the window (dots start on the x-axis, y = 0)
    for attr in ("x_range", "y_range"):
        lo, hi, st = getattr(fn, attr)
        if lo > 0 or hi < 0:
            pad = 0.08 * (hi - lo)
            lo, hi = min(lo, -pad), max(hi, pad)
            setattr(fn, attr, (lo, hi, nice_step(hi - lo)))
    return fn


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
        # column spacing grows with the widest entry, so "-2.0 -1.0" never touch
        widest = max((len(re.sub(r"\\mathrm\{(.*?)\}|\\", r"\1", t)) for t in self.texts), default=1)
        h_buff = max(1.15, 0.36 * widest + 0.3) if cols > 1 else 1.0
        m = Matrix(grid, element_to_mobject=MathTex, h_buff=h_buff, v_buff=0.8,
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


class OpVideo(MplScenes, PandasScenes, Scene):
    def __init__(self, op: str, result: dict, note: str, summary: str, lib: str = "torch", kw: dict | None = None, **kwargs):
        super().__init__(**kwargs)
        self.lib = lib
        self.np = lib == "numpy"
        self.name = op  # the real op (np.swapaxes → "swapaxes")
        self.op = archetype(op, lib)  # the scene it plays (swapaxes → "transpose")
        self.kw = kw or {}  # the call's resolved arguments (NumPy scenes read params from here)
        # vocabulary
        self.TENSOR = "array" if self.np else "tensor"
        self.DIM = "axis" if self.np else "dim"
        self.KEEPDIM = "keepdims" if self.np else "keepdim"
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

    def md(self, text: str) -> str:
        return md_to_tex(text, angles=self.lib != "torch")

    def nm(self, torch_tex: str) -> str:
        """An op's name for captions (TeX): as written for torch, or NumPy's real call name (np.expand_dims)."""
        if not self.np:
            return torch_tex
        from flowviz.backends.numpy_backend import API_NAMES

        return tex_escape(API_NAMES.get(self.name, f"numpy.{self.name}").replace("numpy.", "np.", 1))

    def axis_kw(self) -> int | None:
        """NumPy's `axis` argument, normalised to 0..ndim-1 (None stays None)."""
        a = self.kw.get("axis")
        return None if a is None else int(a) % max(len(self.inputs[0]["shape"]), 1)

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
        parts = rule_parts(self.op, self.result, self.lib, self.kw)
        fn = getattr(self, "fn", None)
        if fn is not None:
            self.rule = MathTex(fn.rule, font_size=40, color=fn.color)
        elif parts:
            self.rule = MathTex(*[p for p, _ in parts], font_size=40)
            for mob, (_, name) in zip(self.rule, parts):
                if name:
                    mob.set_color(OUT_COLOR if name == "out" else TENSOR_COLORS.get(name, TEAL))
        else:
            rule = self.result["explain"]["rule"]
            self.rule = Tex(self.md(rule), font_size=30) if rule else VGroup()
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

    def fill(self, flat: int, src, run_time: float = 1.0, tid: str = "o0"):
        """Fly a copy of `src` into the output entry and reveal it."""
        out = self.mats[tid]
        target = out.entry(flat).copy().set_opacity(1).set_color(out.color)
        if tid == "o0":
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
        if self.op in ("any", "all"):
            return [(self.inputs[0]["id"], f) for f in self.slice_flats(flat)]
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
        keep, origins = [], []
        for tid, f in self.sources_of(flat):
            keep += [self.source(tid, f, flat), self.mats[tid].entry(f)]
            o = self.origin(tid, flat) if getattr(self, "origin", None) else None
            if o is not None and o is not self.source(tid, f, flat):
                keep.append(o)
                origins.append(o)
        dim = [m for m in self.dim_pool() if not any(m is k for k in keep)]
        focus = SurroundingRectangle(self.mats["o0"].entry(flat), color=OUT_COLOR, buff=0.1, stroke_width=4)
        lit = [m for m in keep if any(m is p for p in self.dim_pool())]
        lit = [m for m in lit if not any(m is o for o in origins)]
        on = [m.animate.set_opacity(0.25) for m in dim] + [FadeIn(focus)] + [Indicate(m, scale_factor=1.15, color=m.get_color()) for m in lit[:12]]
        # a broadcast copy points back at the original entry it came from
        on += [Indicate(o, scale_factor=1.35, color=WHITE) for o in origins]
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
            summary = Tex(r"\parbox{11.5cm}{\centering " + self.md(self.summary) + "}", font_size=34, color=GREY_A)
            summary.next_to(self.rule, DOWN, buff=0.7)
            self.play(FadeIn(summary, shift=0.3 * UP), run_time=1.2)
        self.wait(3.5)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1.0)

    # ---- op bodies ----------------------------------------------------------------------

    def setup_fn(self):
        """The op's function graph spec (elementwise functions), or None."""
        if self.lib in ("pandas", "mpl"):
            self.fn = None
            return
        self.fn = function_spec(self.op, self.params(), self.lib)
        if self.fn is not None and self.np:
            self.fn = fit_window(self.fn, [float(v) for v in self.inputs[0]["data"]],
                                 [float(v) for v in self.out["data"] if isinstance(v, (int, float)) and not isinstance(v, bool)])

    def construct(self):
        self.setup_fn()
        self.intro()
        self.body()
        self.outro()

    def body(self):
        """The op's animation (everything between intro and outro)."""
        if self.lib == "mpl":
            self.body_mpl()
        elif self.lib == "pandas":
            self.body_pandas()
        elif self.fn is not None:
            self.body_function()
        elif self.op in BROADCAST_OPS:
            self.body_broadcast()
        elif self.op in REDUCE_OPS:
            self.body_reduce()
        elif self.op in MOVE_OPS:
            self.body_move()
        elif self.op in SELECT_OPS:
            self.body_select()
        elif self.op in CONTRACT_OPS:
            self.body_contract()
        elif self.op in WINDOW_OPS:
            self.body_window()
        elif self.op in NORM_OPS:
            self.body_norm()
        elif self.op in CREATE_OPS:
            self.body_create()
        elif self.op == "fill":
            self.body_fill()
        elif self.op == "whole":
            self.body_whole()
        else:
            getattr(self, f"body_{self.op}", self.body_generic)()

    def params(self) -> dict:
        """Op params parsed back from the code string (`name=value`); NumPy's come from its call arguments."""
        if self.np:
            k = self.kw
            names = {"power": {"exponent": "p"}, "clip": {"min": "a_min", "max": "a_max"}, "greater": {"other": "other"},
                     "round": {"decimals": "decimals"}}.get(self.name, {})
            return {new: float(k[old]) for new, old in names.items() if k.get(old) is not None}
        out = {}
        for k, v in re.findall(r"(\w+)=([-\d.]+)", self.result["code"]):
            out[k] = float(v)
        m = re.search(r"\.pow\(x, ([-\d.]+)\)|torch\.pow\(x, ([-\d.]+)\)", self.result["code"])
        if m:
            out["exponent"] = float(m.group(1) or m.group(2))
        m = re.search(r"torch\.gt\(x, ([-\d.]+)\)", self.result["code"])
        if m:
            out["other"] = float(m.group(1))
        return out

    def body_generic(self):
        row = self.layout(self.build_mats(), allow_stack=True)
        self.show_mats(row)
        if self.note:
            self.caption(self.md(self.note))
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
        self.caption(self.md(self.note) if self.note else rf"Add the two {self.TENSOR}s entry by entry.")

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
        self.caption(self.md(self.note) if self.note else rf"Add up {what} into a single number.")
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

    # ---- archetype: elementwise function (FunctionScene) ----------------------------------

    def build_graph(self, fn: Fn):
        x0, x1, xs = fn.x_range
        y0, y1, ys = fn.y_range
        xticks = [v for v in np.arange(np.ceil(x0 / xs) * xs, x1 + 1e-9, xs) if abs(v) > 1e-9]
        yticks = [v for v in np.arange(np.ceil(y0 / ys) * ys, y1 + 1e-9, ys) if abs(v) > 1e-9]
        if fn.step:
            yticks = []
        axes = Axes(x_range=[x0, x1, xs], y_range=[y0, y1, ys], x_length=6.2, y_length=3.7, tips=False,
                    axis_config={"color": GREY_B, "stroke_width": 2, "font_size": 30},
                    x_axis_config={"numbers_to_include": xticks},
                    y_axis_config={"numbers_to_include": yticks})
        labels = axes.get_axis_labels(MathTex("x", color=BLUE), MathTex(fn.y_label, color=OUT_COLOR))
        extras = VGroup()
        if fn.step:
            o = fn.character[1]
            curve = VGroup(Line(axes.c2p(x0, 0), axes.c2p(o, 0), color=fn.color, stroke_width=5),
                           Line(axes.c2p(o, 1), axes.c2p(x1, 1), color=fn.color, stroke_width=5))
            extras.add(Dot(axes.c2p(o, 0), color=fn.color, radius=0.07),
                       Dot(axes.c2p(o, 1), color=BG, radius=0.07).set_stroke(fn.color, 3))
            for y, t in ((0, r"\mathrm{False}"), (1, r"\mathrm{True}")):
                extras.add(MathTex(t, color=GREY_B).scale(0.55).next_to(axes.c2p(x0, y), LEFT, buff=0.15))
        else:
            lo = max(x0, 1e-3) if self.op in ("log", "sqrt") else x0
            # step-like curves (round, floor, sign) are drawn in pieces, with a gap at each jump
            gaps = {"discontinuities": [j for j in fn.jumps if lo < j < x1], "dt": 0.004, "use_smoothing": False} if fn.jumps else {}
            curve = axes.plot(lambda v: float(np.clip(fn.f(np.array(v)), y0 - 5, y1 + 5)), x_range=[lo, x1, 0.01],
                              color=fn.color, stroke_width=5, **gaps)
            y_lo, y_hi = axes.c2p(0, y0)[1], axes.c2p(0, y1)[1]
            curve = curve.copy()
            # keep the curve inside the window
            pts = curve.points
            keep = (pts[:, 1] >= y_lo - 1e-3) & (pts[:, 1] <= y_hi + 1e-3)
            if not keep.all():
                curve = axes.plot(lambda v: float(fn.f(np.array(v))), x_range=self.visible_x(fn, lo), color=fn.color, stroke_width=5,
                                  **gaps)
        kind = fn.character[0] if isinstance(fn.character, tuple) else fn.character
        dashed = dict(color=GREY_B, dash_length=0.08, stroke_width=2)

        def hline(y, **style):
            """Horizontal dashed guide at height y, with a gap around its tick label so the
            dashes never strike through the number."""
            label = next((m for m in axes.y_axis.numbers if abs(m.number - y) < 1e-9), None)
            left, right = axes.c2p(x0, y), axes.c2p(x1, y)
            if label is None:
                return DashedLine(left, right, **style)
            gap_l, gap_r = label.get_left()[0] - 0.08, axes.c2p(0, y)[0] + 0.12
            parts = VGroup()
            if gap_l > left[0] + 0.1:
                parts.add(DashedLine(left, [gap_l, left[1], 0], **style))
            parts.add(DashedLine([gap_r, left[1], 0], right, **style))
            return parts
        if kind == "asymptote_y0":
            extras.add(hline(0, **dashed))
        elif kind == "asymptote_x0":
            extras.add(DashedLine(axes.c2p(0.02, y0), axes.c2p(0.02, y1), **dashed))
        elif kind == "asymptotes_01":
            extras.add(*[hline(y, **dashed) for y in (0, 1)])
        elif kind == "asymptotes_pm1":
            extras.add(*[hline(y, **dashed) for y in (-1, 1)])
        elif kind == "band":
            _, lo_, hi_ = fn.character
            extras.add(*[hline(y, color=fn.color, dash_length=0.1, stroke_width=2, stroke_opacity=0.7) for y in (lo_, hi_)])
        elif kind == "kink":
            extras.add(Dot(axes.c2p(0, 0), color=fn.color, radius=0.08))
        elif kind == "sign_dot":  # sign(0) = 0: a filled dot on the axis, open ends on the two branches
            extras.add(Dot(axes.c2p(0, 0), color=fn.color, radius=0.08),
                       *[Dot(axes.c2p(0, y), color=BG, radius=0.07).set_stroke(fn.color, 3) for y in (-1, 1)])
        return VGroup(axes, labels, curve, extras), axes, curve, extras

    @staticmethod
    def visible_x(fn: Fn, lo: float) -> list:
        """x-interval where the curve stays inside the y window (for steep curves like exp, x^p)."""
        xs = np.linspace(lo, fn.x_range[1], 2001)
        ys = fn.f(xs)
        ok = (ys >= fn.y_range[0]) & (ys <= fn.y_range[1])
        return [float(xs[ok].min()), float(xs[ok].max()), 0.01]

    def body_function(self):
        fn = self.fn
        x, out = self.build_mats()
        arrow = MathTex(r"\Big\downarrow", color=fn.color)
        f_lbl = MathTex(r"f", color=fn.color).scale(0.8).next_to(arrow, RIGHT, buff=0.1)
        left = VGroup(x, VGroup(arrow, f_lbl), out).arrange(DOWN, buff=0.3)
        graph, axes, curve, extras = self.build_graph(fn)
        # fit each side to the band height on its own, so the graph isn't shrunk by the matrices
        band_h = 3.75
        left.scale(min(1.0, band_h / left.height, 5.2 / left.width))
        graph.scale(min(1.0, band_h / graph.height))
        row = VGroup(left, graph).arrange(RIGHT, buff=0.8)
        row.scale(min(1.0, 12.8 / row.width)).move_to([0, 0.28, 0])
        self.play(LaggedStart(FadeIn(left, shift=0.3 * DOWN), Create(axes), FadeIn(graph[1]), lag_ratio=0.3), run_time=1.8)
        self.play(Create(curve), run_time=1.6)
        self.play(FadeIn(extras), run_time=0.6)
        self.caption(fn.caption, wait=1.0)
        if fn.character == "kink":
            flat = Line(axes.c2p(fn.x_range[0], 0), axes.c2p(0, 0), color=YELLOW, stroke_width=8)
            self.play(Create(flat), run_time=0.8)
            self.play(FadeOut(flat), run_time=0.6)

        xt, ot = self.inputs[0], self.out
        xs_txt, os_txt = entry_texts(xt), entry_texts(ot)

        def yval(k):
            v = ot["data"][k]
            return float(v) if not isinstance(v, bool) else (1.0 if v else 0.0)

        def value_tex(k):
            if ot["dtypeKind"] == "bool":
                return r"\mathrm{True}" if ot["data"][k] else r"\mathrm{False}"
            return os_txt[k]

        self.caption(r"Follow one value through the curve.", wait=0.2)
        dots = VGroup()
        n = ot["size"]
        order = self.function_order(n)
        for step, k in enumerate(order[:3]):
            dots.add(self.through_curve(k, x, axes, fn, xs_txt[k], value_tex(k), float(xt["data"][k]), yval(k),
                                        "full" if step < 2 else "fast"))
        rest = [k for k in range(n) if k not in order[:3]]
        if rest:
            self.caption(r"Every other value takes the same path.", wait=0)
            new = VGroup(*[Dot(axes.c2p(float(xt["data"][k]), yval(k)), color=YELLOW, radius=0.06) for k in rest])
            self.play(LaggedStart(*[GrowFromCenter(d) for d in new], lag_ratio=0.12), run_time=1.4)
            dots.add(*new)
            self.quick_fill(list(range(n)))
        self.caption(r"Same $f$, applied to every entry independently --- the shape is unchanged.", wait=1.2)

    @staticmethod
    def function_order(n: int) -> list[int]:
        """Walk-through order: a negative-side value, the middle, a positive-side value first."""
        picks = [1, n // 2 - 1 if n > 2 else 0, n - 2 if n > 2 else n - 1]
        seen = list(dict.fromkeys(p for p in picks if 0 <= p < n))
        return seen + [k for k in range(n) if k not in seen]

    def through_curve(self, k, x, axes, fn, arg_txt, val_txt, xv, yv, speed):
        rt = 1.0 if speed == "full" else 0.6
        on, off = self.highlight(k)
        self.play(*on, run_time=0.7 * rt)
        lhs = element_tex(self.out, k)
        parts_sym, slot = fn.apply(element_tex(self.inputs[0], k))
        parts_num, _ = fn.apply(arg_txt)

        def eq(parts, tail=None):
            m = MathTex(lhs, "=", *parts, *(["=", tail] if tail else []), font_size=EQ_FONT)
            m[0].set_color(OUT_COLOR)
            m[2 + slot].set_color(BLUE)
            for i, part in enumerate(m[2:2 + len(parts)]):
                if i != slot:
                    part.set_color(fn.color)
            if tail:
                m[-1].set_color(OUT_COLOR)
            return m.move_to([0, EQ_Y, 0])

        src = x.entry(k)
        x_pt, y_pt = axes.c2p(xv, 0), axes.c2p(xv, yv)
        dot = Dot(x_pt, color=YELLOW, radius=0.09)
        sym, num = eq(parts_sym), eq(parts_num)
        if speed == "full":
            self.play(Write(sym), run_time=1.2)
            self.wait(0.6)
            anims = []
            for i, (a, b) in enumerate(zip(sym, num)):
                if i == 2 + slot:
                    anims += [FadeOut(a, rate_func=QUICK), TransformFromCopy(src, b, rate_func=smooth)]
                else:
                    anims.append(ReplacementTransform(a, b))
            self.play(*anims, ReplacementTransform(src.copy(), dot, path_arc=-0.6), *self.lift([src]), run_time=1.8)
        else:
            self.play(FadeIn(VGroup(*[m for i, m in enumerate(num) if i != 2 + slot])), TransformFromCopy(src, num[2 + slot]),
                      ReplacementTransform(src.copy(), dot, path_arc=-0.6), *self.lift([src]), run_time=1.0)
        vline = DashedLine(x_pt, y_pt, color=YELLOW, dash_length=0.08, stroke_width=2)
        self.play(Create(vline), dot.animate.move_to(y_pt), run_time=1.1 * rt)
        hline = DashedLine(y_pt, axes.y_axis.n2p(yv) if fn.x_range[0] <= 0 <= fn.x_range[1] else axes.c2p(fn.x_range[0], yv),
                           color=YELLOW, dash_length=0.08, stroke_width=2)
        readout = MathTex(val_txt, color=OUT_COLOR).scale(0.6)
        readout.next_to(dot, UR if xv <= 0 else UL, buff=0.08)
        self.play(Create(hline), FadeIn(readout, scale=0.6), run_time=0.9 * rt)
        self.wait(0.4 * rt)
        full = eq(parts_num, val_txt)
        self.play(*[ReplacementTransform(a, b) for a, b in zip(num, full)], FadeIn(full[-2]),
                  ReplacementTransform(readout, full[-1]), run_time=1.2 * rt)
        self.wait(0.4 * rt)
        self.play(self.fill(k, full[-1], run_time=0.9 * rt))
        self.play(FadeOut(VGroup(*full[:-1])), FadeOut(vline), FadeOut(hline), dot.animate.scale(0.65), *off(), run_time=0.6 * rt)
        return dot

    # ---- dropout: a random mask, not a function ---------------------------------------------

    def body_dropout(self):
        x, out = self.build_mats()
        p = self.params().get("p", 0.5)
        n = self.out["size"]
        keep = [not (self.out["data"][k] == 0 and self.inputs[0]["data"][k] != 0) for k in range(n)]
        rows, cols = display_shape(self.out)
        mask = Matrix([[("1" if keep[r * cols + c] else "0") for c in range(cols)] for r in range(rows)],
                      element_to_mobject=MathTex, h_buff=1.15, v_buff=0.8)
        mask.get_brackets().set_color(GREY_B)
        for e, kept in zip(mask.get_entries(), keep):
            e.set_color(GREEN if kept else RED)
        mask_lbl = MathTex(r"\text{mask}", color=GREY_B).scale(0.8).next_to(mask, UP, buff=0.25)
        times, eq = MathTex(r"\odot", font_size=48), MathTex(r"\cdot\,\tfrac{1}{1-p} =", font_size=44)
        mask_group = VGroup(mask, mask_lbl)
        row = self.layout([x, times, mask_group, eq, out])
        self.show_mats(VGroup(x, times, eq, out))
        self.caption(rf"Each entry flips a coin: it survives with probability $1 - p = {1 - p:g}$.", wait=0.4)
        self.play(FadeIn(mask.get_brackets()), FadeIn(mask_lbl), run_time=0.6)
        # one coin flip per cell: each mask entry pops in as 1 (keep, green) or 0 (drop, red)
        self.play(LaggedStart(*[FadeIn(e, scale=1.8) for e in mask.get_entries()], lag_ratio=0.2), run_time=2.6)
        self.caption(r"Dropped entries become $0$ \dots", wait=0.3)
        crosses = VGroup(*[Cross(x.entry(k), stroke_color=RED, stroke_width=4).scale(0.6) for k in range(n) if not keep[k]])
        self.play(LaggedStart(*[Create(c) for c in crosses], lag_ratio=0.15), run_time=1.2)
        dropped = [k for k in range(n) if not keep[k]]
        anims = []
        for k in dropped:
            zero = MathTex("0", color=RED).move_to(mask.get_entries()[k])
            anims.append(self.fill(k, zero, run_time=1.0))
        if anims:
            self.play(LaggedStart(*anims, lag_ratio=0.15), run_time=1.6)
        self.caption(rf"\dots and survivors are scaled up by $\tfrac{{1}}{{1-p}} = {1 / (1 - p):g}$ to keep the average the same.",
                     wait=0.4)
        survivors = [k for k in range(n) if keep[k]]
        for step, k in enumerate(survivors[:2]):
            self.explain(k, "full" if step == 0 else "fast")
        self.quick_fill(survivors)
        self.play(FadeOut(crosses), run_time=0.5)
        self.caption(r"Random every call (only in training); here the seed is fixed so you can follow along.", wait=1.2)

    # ---- archetype: elementwise binary + broadcasting (BroadcastScene) -------------------------

    def shape_block(self, shape: list[int], out_shape: list[int] | None, color: str, cell: float = 0.3, out_rank: int | None = None):
        """Block schematic of a shape (as in the UI's shape diagram): a grid of cells with a size
        brace under it (last axis) and beside it (first axis), sizes in axis colours. With out_shape,
        the block is drawn stretched to it: the tensor's own cells solid, broadcast copies faint."""
        rank_out = out_rank or len(out_shape or shape)  # axis colours index the output's axes
        rows, cols = as2d(out_shape or shape)
        own_r, own_c = as2d(shape)
        grid = VGroup()
        for r in range(rows):
            for c in range(cols):
                own = (r < own_r or own_r == rows) and (c < own_c or own_c == cols) and (r < own_r) and (c < own_c)
                sq = Rectangle(width=cell, height=cell).set_stroke(color, 1.5, opacity=0.9 if own else 0.45)
                sq.set_fill(color, opacity=0.45 if own else 0.1)
                grid.add(sq.move_to([c * cell, -r * cell, 0]))
        group = VGroup(grid)
        b = Brace(grid, DOWN, buff=0.06, sharpness=1.2)
        b_lbl = MathTex(str(cols), color=AXIS_COLORS[max(rank_out - 1, 0) % 3]).scale(0.55).next_to(b, DOWN, buff=0.06)
        group.add(b, b_lbl)
        if len(out_shape or shape) >= 2:
            lb = Brace(grid, LEFT, buff=0.06, sharpness=1.2)
            l_lbl = MathTex(str(rows), color=AXIS_COLORS[max(rank_out - 2, 0) % 3]).scale(0.55).next_to(lb, LEFT, buff=0.06)
            group.add(lb, l_lbl)
        return group

    def shape_stage(self):
        """Broadcasting, shapes first: right-align the shapes, give missing dims a ghost 1, stretch
        every size-1 dim to the output's size, then the output shape — text and block schematics."""
        osh = self.out["shape"]
        R = len(osh)
        col_x = [-3.6 + 1.15 * c - 1.15 * (R - 1) for c in range(R)]
        row_y = [1.55 - 0.72 * k for k in range(len(self.inputs))]
        table, cells, ones = VGroup(), [], []
        for k, t in enumerate(self.inputs):
            name = MathTex(symbol(t["name"]) + ":", color=self.colors[t["id"]]).move_to([col_x[0] - 1.25, row_y[k], 0])
            row_cells = {}
            off = R - len(t["shape"])
            for d, size in enumerate(t["shape"]):
                c = off + d
                m = MathTex(str(size), color=AXIS_COLORS[c % 3]).move_to([col_x[c], row_y[k], 0])
                row_cells[c] = m
                if size == 1 and osh[c] != 1:
                    ones.append((k, c, m))
            seps = VGroup(*[MathTex(r"\times", color=GREY_B).scale(0.8).move_to([(col_x[c] + col_x[c + 1]) / 2, row_y[k], 0])
                            for c in range(off, R - 1)])
            table.add(name, *row_cells.values(), seps)
            cells.append((off, row_cells, seps))
        line_y = row_y[-1] - 0.5
        rule = Line([col_x[0] - 1.9, line_y, 0], [col_x[-1] + 0.5, line_y, 0], color=GREY_B, stroke_width=2)
        out_y = line_y - 0.55
        out_name = MathTex(r"\mathrm{out}:", color=OUT_COLOR).move_to([col_x[0] - 1.25, out_y, 0])
        out_cells = VGroup(*[MathTex(str(sz), color=AXIS_COLORS[c % 3]).move_to([col_x[c], out_y, 0]) for c, sz in enumerate(osh)])
        out_seps = VGroup(*[MathTex(r"\times", color=GREY_B).scale(0.8).move_to([(col_x[c] + col_x[c + 1]) / 2, out_y, 0])
                            for c in range(R - 1)])

        # block schematics on the right: inputs in a row, the output below
        blocks = [self.shape_block(t["shape"], None, self.colors[t["id"]], out_rank=R) for t in self.inputs]
        op_sym = BROADCAST_OPS.get(self.op)
        top = VGroup()
        for i, blk in enumerate(blocks):
            if i:
                top.add(MathTex(op_sym or ",", color=GREY_B).scale(0.8))
            top.add(blk)
        top.arrange(RIGHT, buff=0.35, aligned_edge=UP).move_to([3.4, 1.0, 0])
        out_block = self.shape_block(osh, None, OUT_COLOR).move_to([3.4, -1.0, 0])
        arrow = MathTex(r"\Downarrow", color=GREY_B).move_to([3.4, (top.get_bottom()[1] + out_block.get_top()[1]) / 2, 0])

        self.caption(r"First, the shapes. Dimensions are matched from the right.", wait=0.2)
        self.play(LaggedStart(*[FadeIn(m, shift=0.2 * RIGHT) for m in table], lag_ratio=0.08),
                  LaggedStart(*[FadeIn(b) for b in top], lag_ratio=0.2), run_time=2.2)
        self.wait(0.6)

        # missing leading dims get a ghost 1 first
        ghosts = []
        for k, (off, row_cells, seps) in enumerate(cells):
            for c in range(off):
                g = MathTex("1", color=GREY_B).set_opacity(0.6).move_to([col_x[c], row_y[k], 0])
                sep = MathTex(r"\times", color=GREY_B).scale(0.8).move_to([(col_x[c] + col_x[c + 1]) / 2, row_y[k], 0]).set_opacity(0.6)
                ghosts.append((k, c, g, sep))
        if ghosts:
            self.caption(r"A missing dimension counts as size $1$.", wait=0.2)
            self.play(*[FadeIn(VGroup(g, sep), shift=0.2 * RIGHT) for _, _, g, sep in ghosts], run_time=1.0)
            self.wait(0.6)
            ones += [(k, c, g) for k, c, g, _ in ghosts if osh[c] != 1]
        if ones:
            self.caption(rf"Every size-$1$ dimension stretches to match the other {self.TENSOR}.", wait=0.2)
            stretched = []
            for k, c, m in ones:
                new = MathTex(str(osh[c]), color=AXIS_COLORS[c % 3]).move_to(m)
                stretched.append(ReplacementTransform(m, new))
            new_top = VGroup()
            for i, t in enumerate(self.inputs):
                if i:
                    new_top.add(top[2 * i - 1].copy())
                new_top.add(self.shape_block(t["shape"], osh, self.colors[t["id"]]))
            new_top.arrange(RIGHT, buff=0.35, aligned_edge=UP).move_to(top)
            if new_top.width > 6.2:
                new_top.scale_to_fit_width(6.2)
            self.play(*stretched, Transform(top, new_top), run_time=1.8)
            self.wait(0.6)
        self.caption(r"Dimensions are matched from the right; size $1$ stretches.", wait=0.2)
        self.play(Create(rule), FadeIn(out_name), LaggedStart(*[FadeIn(m, shift=0.2 * DOWN) for m in [*out_cells, *out_seps]], lag_ratio=0.1),
                  FadeIn(arrow), FadeIn(out_block, shift=0.2 * DOWN), run_time=1.6)
        dims = r" \times ".join(str(v) for v in osh)
        self.caption(rf"So the result has shape ${dims}$.", wait=1.4)
        stage = [m for m in self.mobjects if m not in (self.title, self.rule, self.caption_mob)]
        self.play(*[FadeOut(m) for m in stage], run_time=0.8)

    def stretched_matrix(self, tm: TensorMatrix, out_shape: list[int]):
        """The tensor written out at the output's shape: its own values at home, broadcast copies around."""
        rows, cols = as2d(out_shape)
        own_r, own_c = as2d(tm.t["shape"])
        texts = tm.texts
        grid, home = [], []
        for r in range(rows):
            row = []
            for c in range(cols):
                rr, cc = (0 if own_r == 1 else r), (0 if own_c == 1 else c)
                row.append(texts[rr * own_c + cc])
                home.append(rr * own_c + cc)
            grid.append(row)
        widest = max((len(re.sub(r"\\mathrm\{(.*?)\}|\\", r"\1", t)) for t in texts), default=1)
        m = Matrix(grid, element_to_mobject=MathTex, h_buff=max(1.15, 0.36 * widest + 0.3), v_buff=0.8)
        m.get_brackets().set_color(tm.color)
        for e, h in zip(m.get_entries(), home):
            e.set_color(tm.entries[h].get_color())
        return m, home

    def body_broadcast(self):
        self.shape_stage()
        osh = self.out["shape"]
        mats = self.build_mats()
        ins, out = mats[:-1], mats[-1]
        if self.op == "where":  # mask cells take their colour from the tensor they pick
            cond = self.mats[self.inputs[0]["id"]]
            for e, v in zip(cond.entries, self.inputs[0]["data"]):
                e.set_color(BLUE if v else GREEN)
        if self.op == "masked_fill":
            mask = self.mats[self.inputs[1]["id"]]
            for e, v in zip(mask.entries, self.inputs[1]["data"]):
                e.set_color(GOLD if v else GREY_B)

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
        sym = BROADCAST_OPS.get(self.op)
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
                tm.scale(sm.get_entries()[0].height / tm.entries[0].height)
                tm.shift(sm.get_entries()[0].get_center() - tm.entries[0].get_center())
                head = VGroup(tm.label, tm.shape_label)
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
            own_r, own_c = as2d(tm.t["shape"])
            rows, cols = as2d(osh)
            homes = [i for i in range(len(ents)) if (i // cols) < own_r and (i % cols) < own_c]
            ghosts = [i for i in range(len(ents)) if i not in homes]
            self.play(ReplacementTransform(tm.matrix.get_brackets(), sm.get_brackets()),
                      *[ReplacementTransform(tm.entries[home[i]], ents[i]) for i in homes], run_time=1.0)
            for i in ghosts:
                ents[i].set_opacity(0.45)
            # copies slide down (rows) or across (columns) from their home entry
            self.play(LaggedStart(*[TransformFromCopy(ents[self.home_index(i, own_r, own_c, cols)], ents[i]) for i in ghosts],
                                  lag_ratio=0.06), run_time=1.8)
            lbl = Tex(r"broadcast", font_size=26, color=GREY_B).next_to(sm, DOWN, buff=0.15)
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
        self.origin = lambda tid, out_flat: (stretch[tid][2][self.home_index(out_flat, *as2d(self.mats[tid].t["shape"]), as2d(osh)[1])]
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

    @staticmethod
    def src_flat(k: int, shape: list[int], out_shape: list[int]) -> int:
        """Flat index, in a broadcast input, of the element feeding output element k."""
        cols = as2d(out_shape)[1]
        own_r, own_c = as2d(shape)
        r, c = divmod(k, cols)
        return (0 if own_r == 1 else r) * own_c + (0 if own_c == 1 else c)

    @staticmethod
    def home_index(i: int, own_r: int, own_c: int, cols: int) -> int:
        """Position (in the stretched grid) of the original entry that cell i is a copy of."""
        r, c = divmod(i, cols)
        return (0 if own_r == 1 else r) * cols + (0 if own_c == 1 else c)

    def first_entries(self, n: int, osh: list[int]) -> list[int]:
        """Two worked entries: the first one, and one in a later row (so a broadcast copy is used)."""
        rows, cols = as2d(osh)
        second = min(n - 1, cols + 2) if rows > 1 else min(n - 1, 2)
        if self.op in ("where", "masked_fill"):  # one of each outcome
            m = self.inputs[0] if self.op == "where" else self.inputs[1]
            takes = [bool(m["data"][self.src_flat(k, m["shape"], osh)]) for k in range(n)]
            a = next((k for k in range(n) if takes[k]), 0)
            b = next((k for k in range(n) if not takes[k]), min(1, n - 1))
            return list(dict.fromkeys([a, b]))
        return list(dict.fromkeys([0, second]))

    def sweep_rows(self, rest: list[int]):
        """Fill the remaining outputs row by row; masked_fill strikes through overwritten values."""
        if not rest:
            return
        self.caption(r"The rest fill in row by row.", wait=0)
        cols = as2d(self.out["shape"])[1]
        rows = {}
        for k in rest:
            rows.setdefault(k // cols, []).append(k)
        groups = []
        for r, ks in sorted(rows.items()):
            anims = []
            for k in ks:
                target = self.mats["o0"].entry(k).copy().set_opacity(1).set_color(OUT_COLOR)
                self.filled[k] = target
                anims.append(AnimationGroup(FadeOut(self.mats["o0"].placeholders[k]), FadeIn(target, scale=1.5)))
            groups.append(AnimationGroup(*anims))
        if self.op == "masked_fill":
            self.overwrite_masked(rest, groups)
            return
        self.play(LaggedStart(*groups, lag_ratio=0.45), run_time=min(3.2, 1.0 + 0.6 * len(groups)))
        self.wait(0.8)

    def overwrite_masked(self, rest: list[int], groups):
        """masked_fill: every cell first shows x's value; masked cells get struck through and the
        fill value drops in on top, then the struck value leaves."""
        osh = self.out["shape"]
        mask_t, x_t = self.inputs[1], self.inputs[0]
        masked = [k for k in rest if mask_t["data"][self.src_flat(k, mask_t["shape"], osh)]]
        kept = [k for k in rest if k not in masked]
        x_txt = entry_texts(x_t)
        olds, strikes, news = [], [], []
        out = self.mats["o0"]
        for k in masked:
            old = MathTex(x_txt[k], color=BLUE).match_height(out.entry(k)).move_to(out.entry(k))
            olds.append(old)
            strikes.append(Line(old.get_left() + 0.08 * LEFT, old.get_right() + 0.08 * RIGHT, color=RED, stroke_width=4))
            new = out.entry(k).copy().set_opacity(1).set_color(OUT_COLOR)
            self.filled[k] = new
            news.append(new)
        keep_anims = []
        for k in kept:
            t = out.entry(k).copy().set_opacity(1).set_color(OUT_COLOR)
            self.filled[k] = t
            keep_anims.append(AnimationGroup(FadeOut(out.placeholders[k]), TransformFromCopy(self.mats[x_t["id"]].entry(k), t)))
        self.play(*[FadeOut(out.placeholders[k]) for k in masked], *[FadeIn(o) for o in olds],
                  LaggedStart(*keep_anims, lag_ratio=0.15), run_time=1.6)
        self.caption(r"Masked cells: the old value is struck out \dots", wait=0)
        self.play(*[Create(st) for st in strikes], run_time=0.8)
        self.caption(r"\dots and the fill value drops in.", wait=0)
        self.play(*[FadeOut(VGroup(o, st), shift=0.3 * DOWN) for o, st in zip(olds, strikes)],
                  *[FadeIn(n_, shift=0.5 * DOWN) for n_ in news], run_time=1.2)
        self.wait(0.8)

    # ---- archetype: reductions (ReduceScene) ----------------------------------------------------

    def reduce_dim(self) -> int | None:
        if self.np:
            return self.axis_kw()
        m = re.search(r"dim=([-\d]+)", self.result["code"])
        return int(m.group(1)) % len(self.inputs[0]["shape"]) if m else None

    def shape_text(self, shape: list[int], axes: list[int] | None = None):
        """(2 × 3) as MathTex parts: "(", d0, "×", d1, ")" — digits in their axis colours."""
        axes = axes if axes is not None else list(range(len(shape)))
        parts = ["("]
        for i, v in enumerate(shape):
            parts += [str(v)] + ([r"\times"] if i < len(shape) - 1 else [])
        parts += [",)" if len(shape) == 1 else ")"]
        m = MathTex(*parts)
        for i, a in enumerate(axes):
            m[1 + 2 * i].set_color(AXIS_COLORS[a % 3])
        return m

    def reduce_shape_stage(self, d: int | None):
        """Shapes first: the reduced axis pulses, its brace shrinks away and the dimension leaves the
        shape text; then the keepdim=True variant (size 1 instead of gone). cumsum keeps the shape."""
        sh = list(self.inputs[0]["shape"])
        R = len(sh)
        name = MathTex(r"x:", color=BLUE)
        txt = self.shape_text(sh)
        head = VGroup(name, txt).arrange(RIGHT, buff=0.25).move_to([-3.4, 1.1, 0])
        block = self.shape_block(sh, None, BLUE, cell=0.45, out_rank=R).move_to([2.6, 1.0, 0])
        self.play(FadeIn(head, shift=0.2 * RIGHT), FadeIn(block, shift=0.2 * DOWN), run_time=1.2)
        dims = r" \times ".join(map(str, sh))
        self.caption(rf"$x$ has shape ${dims}$.", wait=0.6)
        if d is None:
            self.caption(rf"\texttt{{{self.DIM}=None}}: every axis is reduced.", wait=0.4)
            out_txt = MathTex("()", color=OUT_COLOR).move_to(txt)
            self.play(ReplacementTransform(txt, out_txt), block.animate.scale(0.15).set_opacity(0.3), run_time=1.4)
            self.caption(r"Everything collapses to a single number: shape $()$.", wait=1.0)
            self.play(FadeOut(VGroup(name, out_txt, block)), run_time=0.6)
            return
        digit = txt[1 + 2 * d]
        brace = VGroup(block[1], block[2]) if d == R - 1 else VGroup(block[3], block[4])
        verb = self.nm({"sum": "sum", "mean": "mean", "prod": "product", "std": "std", "norm": "norm",
                        "max": "max", "argmax": "argmax", "cumsum": "cumsum"}.get(self.op, self.op))
        self.caption(rf"\texttt{{{verb}}} over \texttt{{{self.DIM}={d}}}: the axis of size ${sh[d]}$.", wait=0.2)
        self.play(Indicate(digit, scale_factor=1.6, color=AXIS_COLORS[d % 3]), Indicate(brace, scale_factor=1.2, color=AXIS_COLORS[d % 3]),
                  run_time=1.4)
        if self.op == "diff":
            return self.diff_shape_stage(head, name, txt, block, sh, d)
        if self.op in ("cumsum", "cumprod"):
            arrow = Arrow(block[0].get_left() + 0.1 * LEFT, block[0].get_right() + 0.1 * RIGHT, buff=0, color=AXIS_COLORS[d % 3],
                          stroke_width=4).next_to(block, UP, buff=0.2)
            self.play(Create(arrow), run_time=0.8)
            what = "total" if self.op == "cumsum" else "product"
            self.caption(rf"\texttt{{{self.nm('cumsum')}}} keeps a running {what} at every position: same shape $({', '.join(map(str, sh))})$.",
                         wait=1.6)
            self.play(FadeOut(VGroup(head, block, arrow)), run_time=0.6)
            return
        # the axis collapses: brace and size go, cells merge into one
        keep_sh = [1 if i == d else v for i, v in enumerate(sh)]
        out_sh = [v for i, v in enumerate(sh) if i != d]
        squashed = self.shape_block(keep_sh, None, OUT_COLOR, cell=0.45, out_rank=R)
        squashed = VGroup(squashed[0], *([squashed[3], squashed[4]] if d == R - 1 and len(squashed) > 3 else
                                         [squashed[1], squashed[2]] if d != R - 1 else []))
        squashed.move_to(block[0])
        out_axes = [i for i in range(R) if i != d]
        new_txt = self.shape_text(out_sh, out_axes).move_to(txt, aligned_edge=LEFT)
        out_name = MathTex(r"\mathrm{out}:", color=OUT_COLOR).move_to(name, aligned_edge=RIGHT)
        anims = [ReplacementTransform(txt[0], new_txt[0]), ReplacementTransform(txt[-1], new_txt[-1]),
                 ReplacementTransform(name, out_name)]
        kept = [i for i in range(R) if i != d]
        for j, i in enumerate(kept):
            anims.append(ReplacementTransform(txt[1 + 2 * i], new_txt[1 + 2 * j]))
        sep = txt[2 * d] if d == R - 1 else txt[2 + 2 * d]
        anims += [FadeOut(digit, scale=0.2), FadeOut(sep, scale=0.2)]
        anims += [ReplacementTransform(t, n) for t, n in zip([txt[2 + 2 * i] for i in range(R - 1) if txt[2 + 2 * i] is not sep],
                                                               [new_txt[2 + 2 * j] for j in range(len(out_sh) - 1)])]
        self.play(Transform(block, squashed), *anims, run_time=1.8)
        what = "row" if d == R - 1 else "column"
        self.caption(rf"Each {what} collapses to one number; \texttt{{{self.DIM}={d}}} disappears.", wait=0.4)
        out_block = self.shape_block(out_sh, None, OUT_COLOR, cell=0.45, out_rank=len(out_sh)).move_to(block)
        for lbl in [m for m in out_block if isinstance(m, MathTex)]:
            lbl.set_color(AXIS_COLORS[out_axes[-1] % 3])
        self.play(Transform(block, out_block), run_time=1.2)
        self.caption(rf"Result shape: $({', '.join(map(str, out_sh))}{',' if len(out_sh) == 1 else ''})$.", wait=0.8)
        # keepdim=True: the axis stays, with size 1
        kd_txt = self.shape_text(keep_sh)
        kd_txt[1 + 2 * d].set_color(AXIS_COLORS[d % 3])
        kd_name = Tex(rf"\texttt{{{self.KEEPDIM}=True}}:", font_size=34, color=GREY_A)
        kd_head = VGroup(kd_name, kd_txt).arrange(RIGHT, buff=0.25).move_to([-3.0, -0.9, 0])
        kd_block = self.shape_block(keep_sh, None, OUT_COLOR, cell=0.45, out_rank=R).move_to([2.6, -1.1, 0])
        self.play(FadeIn(kd_head, shift=0.2 * UP), FadeIn(kd_block, shift=0.2 * UP), run_time=1.0)
        self.caption(rf"With \texttt{{{self.KEEPDIM}=True}} the axis stays as size $1$, so the result still lines up with $x$ for broadcasting.",
                     wait=1.6)
        stage = [m for m in self.mobjects if m not in (self.title, self.rule, self.caption_mob)]
        self.play(*[FadeOut(m) for m in stage], run_time=0.7)

    def body_reduce(self):
        d = self.reduce_dim()
        self.reduce_shape_stage(d)
        x = TensorMatrix(self.inputs[0], BLUE)
        self.mats[self.inputs[0]["id"]] = x
        outs = [t for t in self.result["tensors"] if t["role"] == "output"]
        for t in outs:
            self.mats[t["id"]] = TensorMatrix(t, OUT_COLOR if t["id"] == "o0" else GOLD, placeholder=True)
        arrow = MathTex(r"\xrightarrow{\ \texttt{%s=%s}\ }" % (self.DIM, d if d is not None else "None"), font_size=44)
        pieces = [x, arrow, *[self.mats[t["id"]] for t in outs]]
        row = self.layout(pieces)
        self.show_mats(row)
        n_out = self.out["size"]
        getattr(self, f"reduce_{self.op}")(n_out, d)

    # -- value stages ---------------------------------------------------------------------------

    def slice_flats(self, k: int) -> list[int]:
        """Input entries reduced into output k, from the geometry (axis reduction)."""
        sh = list(self.inputs[0]["shape"])
        d = self.reduce_dim()
        if d is None:
            return list(range(int(np.prod(sh))))
        coords = list(np.unravel_index(k, [v for i, v in enumerate(sh) if i != d]))
        return [int(np.ravel_multi_index(coords[:d] + [j] + coords[d:], sh)) for j in range(sh[d])]

    def row_sources(self, k: int, tid: str = "o0") -> list[int]:
        if self.op in ("any", "all"):  # their edges hold only the deciding entries; the slice is all of them
            return self.slice_flats(k)
        return sorted(f for o, of, i, f in self.result["edges"] if o == tid and of == k and i == self.inputs[0]["id"])

    def merge_row(self, k: int, joiner: str, total, speed: str = "full", lhs: str | None = None, total_tex: str | None = None):
        """Entries of the reduced slice slide down into a row, joiners pop in between, the row
        squeezes and merges into one number. Returns the equation [lhs, =, value]."""
        rt = 1.0 if speed == "full" else 0.6
        x = self.mats[self.inputs[0]["id"]]
        srcs = self.row_sources(k)
        toks = []
        for i, f in enumerate(srcs):
            if i:
                toks.append(joiner)
            toks.append(x.texts[f])
        eq = MathTex(lhs or element_tex(self.out, k), "=", *toks, font_size=EQ_FONT).move_to([0, EQ_Y, 0])
        eq[0].set_color(OUT_COLOR)
        for i in range(len(srcs)):
            eq[2 + 2 * i].set_color(BLUE)
        self.play(FadeIn(VGroup(eq[0], eq[1])),
                  LaggedStart(*[TransformFromCopy(x.entry(f), eq[2 + 2 * i], path_arc=-0.3) for i, f in enumerate(srcs)], lag_ratio=0.12),
                  *self.lift([x.entry(f) for f in srcs]), run_time=1.5 * rt)
        self.play(LaggedStart(*[FadeIn(eq[3 + 2 * i], scale=0.3) for i in range(len(srcs) - 1)], lag_ratio=0.15), run_time=0.8 * rt)
        self.wait(0.4 * rt)
        rhs = VGroup(*eq[2:])
        self.play(rhs.animate.arrange(RIGHT, buff=0.04).scale(0.85).next_to(eq[1], RIGHT, buff=0.2), run_time=0.7 * rt)
        val = MathTex(total_tex or num_tex(total), color=OUT_COLOR, font_size=EQ_FONT).next_to(eq[1], RIGHT, buff=0.2)
        self.play(ReplacementTransform(rhs, val), run_time=0.9 * rt)
        return VGroup(eq[0], eq[1], val)

    def land(self, k: int, eq, speed="full", tid="o0"):
        rt = 1.0 if speed == "full" else 0.6
        self.wait(0.3 * rt)
        self.play(self.fill(k, eq[-1], run_time=0.9 * rt, tid=tid))
        self.play(FadeOut(VGroup(*eq[:-1])), run_time=0.4 * rt)

    def per_row(self, n: int, fn):
        for k in range(n):
            if k == 1:
                self.caption(r"The next one goes the same way.", wait=0)
            speed = "full" if k == 0 else "fast"
            on, off = self.highlight(k)
            self.play(*on, run_time=0.6)
            fn(k, speed)
            self.play(*off(), run_time=0.4)

    def reduce_sum(self, n, d):
        self.caption(r"Slide the entries together and add them up.", wait=0.2)
        self.per_row(n, lambda k, sp: self.land(k, self.merge_row(k, "+", self.out["data"][k], sp), sp))
        if d is not None:
            total = sum(self.inputs[0]["data"])
            self.caption(rf"With \texttt{{{self.DIM}=None}} every entry merges into one scalar: ${num_tex(total)}$, shape $()$.", wait=1.4)

    def reduce_prod(self, n, d):
        self.caption(r"Slide the entries together and multiply them.", wait=0.2)
        self.per_row(n, lambda k, sp: self.land(k, self.merge_row(k, r"\cdot", self.out["data"][k], sp), sp))

    def reduce_mean(self, n, d):
        x = self.mats[self.inputs[0]["id"]]
        size = self.inputs[0]["shape"][d]
        digit = x.shape_label[0][1 + 2 * d] if len(x.shape_label[0]) > 1 + 2 * d else x.shape_label
        self.caption(rf"Add the entries up, then divide by $n = {size}$ --- the size of \texttt{{{self.DIM}={d}}}.", wait=0.2)

        def one(k, sp):
            rt = 1.0 if sp == "full" else 0.6
            srcs = self.row_sources(k)
            total = sum(self.inputs[0]["data"][f] for f in srcs)
            eq = self.merge_row(k, "+", total, sp)
            div = MathTex(eq[0].tex_string, "=", num_tex(total), r"\div", str(size), font_size=EQ_FONT).move_to([0, EQ_Y, 0])
            div[0].set_color(OUT_COLOR)
            div[4].set_color(AXIS_COLORS[d % 3])
            self.play(ReplacementTransform(eq[0], div[0]), ReplacementTransform(eq[1], div[1]), ReplacementTransform(eq[2], div[2]),
                      FadeIn(div[3]), TransformFromCopy(digit, div[4]), Indicate(digit, color=AXIS_COLORS[d % 3]), run_time=1.2 * rt)
            self.wait(0.5 * rt)
            val = MathTex(div[0].tex_string, "=", entry_texts(self.out)[k], font_size=EQ_FONT).move_to([0, EQ_Y, 0])
            val[0].set_color(OUT_COLOR)
            val[2].set_color(OUT_COLOR)
            self.play(ReplacementTransform(div[0], val[0]), ReplacementTransform(div[1], val[1]),
                      ReplacementTransform(VGroup(*div[2:]), val[2]), run_time=0.9 * rt)
            self.land(k, val, sp)

        self.per_row(n, one)

    def chain(self, stages: list[list[str]], colors: list[dict] | None = None, flies: dict | None = None, rt: float = 1.0):
        """Morph through a list of equations (each a list of MathTex parts). Matching part counts morph
        pair by pair; otherwise the right-hand side morphs as a whole. flies[stage][part] = mobject a
        number flies in from."""
        mobs = []
        for i, parts in enumerate(stages):
            m = MathTex(*parts, font_size=EQ_FONT)
            if m.width > 12.5:
                m.scale_to_fit_width(12.5)
            m.move_to([0, EQ_Y, 0])
            for j, c in (colors[i] if colors and i < len(colors) else {}).items():
                if j < len(m):
                    m[j].set_color(c)
            mobs.append(m)
        cur = mobs[0]
        fl = (flies or {}).get(0, {})
        self.play(*[TransformFromCopy(fl[j], cur[j]) if j in fl else FadeIn(cur[j]) for j in range(len(cur))],
                  *self.lift(list(fl.values())), run_time=1.2 * rt)
        for i, nxt in enumerate(mobs[1:], start=1):
            self.wait(0.5 * rt)
            fl = (flies or {}).get(i, {})
            if len(nxt) == len(cur):
                anims = [TransformFromCopy(fl[j], nxt[j]) if j in fl else ReplacementTransform(a, nxt[j])
                         for j, a in enumerate(cur)]
                anims += [FadeOut(cur[j], rate_func=QUICK) for j in fl]
            else:
                anims = [ReplacementTransform(cur[0], nxt[0]), ReplacementTransform(cur[1], nxt[1]),
                         ReplacementTransform(VGroup(*cur[2:]), VGroup(*nxt[2:]))]
            self.play(*anims, run_time=1.1 * rt)
            cur = nxt
        return cur

    def fast_value(self, k: int, tid: str = "o0", text: str | None = None):
        val = MathTex(element_tex(self.tensors[tid], k), "=", text or entry_texts(self.tensors[tid])[k], font_size=EQ_FONT)
        val.move_to([0, EQ_Y, 0])
        val[0].set_color(OUT_COLOR)
        val[2].set_color(self.mats[tid].color)
        self.play(FadeIn(val, shift=0.2 * UP), run_time=0.6)
        self.land(k, val, "fast", tid)

    def reduce_std(self, n, d, root: bool = True):
        """std (root=True) or var: mean, deviations, squares, divide by n - ddof (torch.std: ddof = 1), square root."""
        x = self.mats[self.inputs[0]["id"]]
        k = 0
        srcs = self.row_sources(k)
        vals = [self.inputs[0]["data"][f] for f in srcs]
        m = len(vals)
        ddof = int(self.kw.get("ddof", 0)) if self.np else 1
        mean = sum(vals) / m
        dev = [v - mean for v in vals]
        sq = [v * v for v in dev]
        var = sum(sq) / (m - ddof)
        T = lambda v: num_tex(v)  # noqa: E731
        bar = r"\bar{x}"
        on, off = self.highlight(k)
        self.play(*on, run_time=0.6)
        self.caption(r"Step 1: the mean of the row.", wait=0.2)
        e = self.merge_row(k, "+", sum(vals), "full", lhs=bar)
        stage = MathTex(bar, "=", T(sum(vals)), r"\div", str(m), "=", T(mean), font_size=EQ_FONT).move_to([0, EQ_Y, 0])
        self.play(ReplacementTransform(e[0], stage[0]), ReplacementTransform(e[1], stage[1]), ReplacementTransform(e[2], stage[2]),
                  FadeIn(VGroup(*stage[3:])), run_time=1.1)
        self.wait(0.8)
        self.play(FadeOut(stage), run_time=0.4)
        self.caption(r"Step 2: how far each entry is from the mean.", wait=0.2)
        parts = [r"x - \bar{x}", ":"]
        for i, v in enumerate(vals):
            parts += ([","] if i else []) + [f"{T(v)} - {T(mean)}"]
        devs = [r"x - \bar{x}", ":"]
        for i, v in enumerate(dev):
            devs += ([","] if i else []) + [T(v)]
        flies = {0: {2 + 2 * i: x.entry(f) for i, f in enumerate(srcs)}}
        cur = self.chain([parts, devs], flies=flies)
        self.caption(r"Step 3: square them, add them up \dots", wait=0.2)
        sqp = [r"(x - \bar{x})^2", ":"]
        for i, v in enumerate(dev):
            sqp += ([","] if i else []) + [f"({T(v)})^2"]
        sqv = [r"(x - \bar{x})^2", ":"]
        for i, v in enumerate(sq):
            sqv += ([","] if i else []) + [T(v)]
        summ = [r"\sum (x - \bar{x})^2", "=", T(sum(sq))]
        self.play(FadeOut(cur), run_time=0.3)
        cur = self.chain([sqp, sqv, summ])
        if not self.np:
            self.caption(rf"\dots divide by $n - 1 = {m - 1}$ (\texttt{{torch.std}} is unbiased by default) \dots", wait=0.2)
        elif ddof == 0:
            self.caption(rf"\dots divide by $n = {m}$ (NumPy's default \texttt{{ddof=0}}; torch uses $n - 1$) \dots", wait=0.2)
        else:
            self.caption(rf"\dots divide by $n - \texttt{{ddof}} = {m} - {ddof} = {m - ddof}$ \dots", wait=0.2)
        self.play(FadeOut(cur), run_time=0.3)
        lhs = element_tex(self.out, k)
        if not root:  # var stops here: the variance is the output
            cur = self.chain([[lhs, "=", T(sum(sq)), r"\div", str(m - ddof)], [lhs, "=", entry_texts(self.out)[k]]],
                             colors=[{0: OUT_COLOR}, {0: OUT_COLOR, 2: OUT_COLOR}])
            self.land(k, cur)
            self.play(*off(), run_time=0.4)
            self.caption(r"The other row: same steps." if n == 2 else r"The other rows: same steps.", wait=0)
            for k in range(1, n):
                on, off = self.highlight(k)
                self.play(*on, run_time=0.5)
                self.fast_value(k)
                self.play(*off(), run_time=0.3)
            self.caption(r"\texttt{np.var} is the square of \texttt{np.std} --- same \texttt{ddof}, no square root.", wait=1.4)
            return
        cur = self.chain([[r"\mathrm{var}", "=", T(sum(sq)), r"\div", str(m - ddof)], [r"\mathrm{var}", "=", T(var)]])
        self.caption(r"\dots and take the square root.", wait=0.2)
        self.play(FadeOut(cur), run_time=0.3)
        cur = self.chain([[lhs, "=", rf"\sqrt{{{T(var)}}}"], [lhs, "=", entry_texts(self.out)[k]]],
                         colors=[{0: OUT_COLOR}, {0: OUT_COLOR, 2: OUT_COLOR}])
        self.land(k, cur)
        self.play(*off(), run_time=0.4)
        self.caption(r"The other row: same steps.", wait=0)
        for k in range(1, n):
            on, off = self.highlight(k)
            self.play(*on, run_time=0.5)
            self.fast_value(k)
            self.play(*off(), run_time=0.3)

    def reduce_norm(self, n, d):
        x = self.mats[self.inputs[0]["id"]]
        self.caption(r"$L_2$ norm: square each entry, add them up, take the square root.", wait=0.2)
        for k in range(n):
            if k:
                self.caption(r"The next one goes the same way.", wait=0)
            rt = 1.0 if k == 0 else 0.6
            on, off = self.highlight(k)
            self.play(*on, run_time=0.5)
            srcs = self.row_sources(k)
            vals = [self.inputs[0]["data"][f] for f in srcs]
            lhs = element_tex(self.out, k)
            a = [lhs, "="] + sum(([("+" if i else None), f"{num_tex(v)}^2"] for i, v in enumerate(vals)), [])
            a = [p for p in a if p is not None]
            b = [lhs, "="] + [p for p in sum(([("+" if i else None), num_tex(v * v)] for i, v in enumerate(vals)), []) if p is not None]
            c = [lhs, "=", rf"\sqrt{{{num_tex(sum(v * v for v in vals))}}}"]
            e_ = [lhs, "=", entry_texts(self.out)[k]]
            flies = {0: {2 + 2 * i: x.entry(f) for i, f in enumerate(srcs)}}
            cols = [{0: OUT_COLOR}] * 3 + [{0: OUT_COLOR, 2: OUT_COLOR}]
            cur = self.chain([a, b, c, e_], colors=cols, flies=flies, rt=rt)
            self.land(k, cur, "full" if k == 0 else "fast")
            self.play(*off(), run_time=0.3)

    def tournament(self, k: int, show_index: bool, speed: str = "full", lo: bool = False):
        """max/argmax as a knock-out: pairs compare, the larger advances with a "max" badge, losers dim.
        Returns (champion mobject, champion's column index)."""
        rt = 1.0 if speed == "full" else 0.55
        x = self.mats[self.inputs[0]["id"]]
        srcs = self.row_sources(k)
        vals = [self.inputs[0]["data"][f] for f in srcs]
        cols = as2d(self.inputs[0]["shape"])[1]
        level_y = [EQ_Y - 0.5, EQ_Y + 0.1, EQ_Y + 0.7]  # bracket rises from just above the caption
        span = 7.0
        xs = [-span / 2 + span * (i + 0.5) / len(vals) for i in range(len(vals))]
        players = []
        for i, f in enumerate(srcs):
            tex = x.texts[f] + (rf"_{{\,{f % cols}}}" if show_index else "")
            m = MathTex(tex, color=BLUE, font_size=EQ_FONT).move_to([xs[i], level_y[0], 0])
            players.append((m, vals[i], f % cols))
        self.play(*[TransformFromCopy(x.entry(f), m) for f, (m, _, _) in zip(srcs, players)], *self.lift([x.entry(f) for f in srcs]),
                  run_time=1.2 * rt)
        level = 0
        lines = VGroup()
        while len(players) > 1:
            nxt, anims, losers = [], [], []
            for i in range(0, len(players), 2):
                if i + 1 == len(players):
                    nxt.append(players[i])
                    continue
                a, b = players[i], players[i + 1]
                win, lose = (a, b) if (a[1] <= b[1] if lo else a[1] >= b[1]) else (b, a)  # ties: the first one wins
                pos = [(a[0].get_x() + b[0].get_x()) / 2, level_y[min(level + 1, 2)], 0]
                w = win[0].copy()
                lines.add(Line(a[0].get_top() + 0.05 * UP, pos + 0.25 * DOWN, color=GREY_B, stroke_width=2),
                          Line(b[0].get_top() + 0.05 * UP, pos + 0.25 * DOWN, color=GREY_B, stroke_width=2))
                anims.append(w.animate.move_to(pos))
                losers.append(lose[0])
                nxt.append((w, win[1], win[2]))
            self.play(*[Create(l_) for l_ in lines[-2 * len(losers):]], *anims, *[m.animate.set_opacity(0.3) for m in losers],
                      run_time=1.0 * rt)
            players = nxt
            level += 1
        champ = players[0]
        badge = Tex(r"min" if lo else r"max", font_size=22, color=YELLOW).next_to(champ[0], RIGHT, buff=0.12)
        self.play(FadeIn(badge, scale=0.5), Indicate(champ[0], color=YELLOW), run_time=0.8 * rt)
        bracket = VGroup(*[m for m in self.mobjects if isinstance(m, MathTex) and m.get_y() < EQ_Y + 1.0 and m is not champ[0]
                           and m is not self.caption_mob and m not in (self.title, self.rule)])
        return champ, badge, lines

    def reduce_max(self, n, d, argmax: bool = False, lo: bool = False):
        x = self.mats[self.inputs[0]["id"]]
        cols = as2d(self.inputs[0]["shape"])[1]
        idx = VGroup(*[MathTex(str(c), font_size=22, color=GREY_B).next_to(x.entry(c), UP, buff=0.12) for c in range(cols)])
        self.play(FadeIn(idx, lag_ratio=0.1), run_time=0.6)
        self.caption((r"A knock-out: compare in pairs, the smaller one goes through." if lo else
                      r"A knock-out: compare in pairs, the larger one goes through.") if not argmax else
                     r"A knock-out again --- but what we keep is the winner's \emph{position}.", wait=0.2)
        has_idx = "o1" in self.mats
        for k in range(n):
            if k:
                self.caption(r"Next row, same knock-out.", wait=0)
            sp = "full" if k == 0 else "fast"
            on, off = self.highlight(k)
            self.play(*on, run_time=0.5)
            champ, badge, lines = self.tournament(k, show_index=argmax or has_idx, speed=sp, lo=lo)
            m_, v, c = champ
            if argmax:
                i_tex = MathTex(str(c), color=OUT_COLOR, font_size=EQ_FONT).move_to(m_)
                self.play(Indicate(idx[c], color=YELLOW, scale_factor=1.6), ReplacementTransform(m_, i_tex), run_time=0.8)
                self.play(self.fill(k, i_tex, run_time=0.9))
            else:
                self.play(self.fill(k, m_, run_time=0.9))
                if has_idx:
                    i_tex = MathTex(str(c), color=GOLD, font_size=EQ_FONT).move_to(m_)
                    self.play(Indicate(idx[c], color=GOLD, scale_factor=1.6), FadeIn(i_tex), run_time=0.6)
                    self.play(self.fill(k, i_tex, run_time=0.8, tid="o1"))
            leftovers = [m for m in self.mobjects if isinstance(m, (MathTex, Tex)) and EQ_Y - 1.2 < m.get_y() < EQ_Y + 1.1
                         and m is not self.caption_mob and m.get_x() < 6]
            self.play(FadeOut(VGroup(*leftovers, lines, badge)), *off(), run_time=0.5)
        self.play(FadeOut(idx), run_time=0.4)
        if has_idx:
            self.caption(r"\texttt{torch.max(x, dim)} returns both: the \texttt{values} and their \texttt{indices}.", wait=1.4)
        elif self.np:
            word = "min" if lo else "max"
            self.caption(rf"\texttt{{np.arg{word}}} returns only the positions --- \texttt{{np.{word}}} gives the values." if argmax else
                         rf"\texttt{{np.{word}}} returns only the values --- \texttt{{np.arg{word}}} gives their positions.", wait=1.4)

    def reduce_argmax(self, n, d):
        self.reduce_max(n, d, argmax=True)

    def reduce_min(self, n, d):
        self.reduce_max(n, d, lo=True)

    def reduce_argmin(self, n, d):
        self.reduce_max(n, d, argmax=True, lo=True)

    def reduce_var(self, n, d):
        self.reduce_std(n, d, root=False)

    def reduce_cumprod(self, n, d):
        self.reduce_cumsum(n, d, prod=True)

    def reduce_any(self, n, d, every: bool = False):
        joiner = r"\land" if every else r"\lor"
        self.caption(r"AND the slice together: a single \textbf{F} makes it \textbf{F}." if every else
                     r"OR the slice together: a single \textbf{T} is enough.", wait=0.2)
        texts = entry_texts(self.out)
        self.per_row(n, lambda k, sp: self.land(k, self.merge_row(k, joiner, None, sp, total_tex=texts[k]), sp))
        self.caption(rf"\texttt{{{self.nm('any')}}} is \textbf{{T}} where {'every' if every else 'at least one'} entry of the slice is "
                     r"\textbf{T} (non-zero).", wait=1.4)

    def reduce_all(self, n, d):
        self.reduce_any(n, d, every=True)

    def reduce_median(self, n, d):
        """Values slide into median(...), sort in place, the middle one (or the mean of two) is the answer."""
        x = self.mats[self.inputs[0]["id"]]
        self.caption(r"Sort the slice, then take the value in the middle.", wait=0.2)
        for k in range(n):
            if k:
                self.caption(r"The next one goes the same way.", wait=0)
            rt = 1.0 if k == 0 else 0.6
            on, off = self.highlight(k)
            self.play(*on, run_time=0.5 * rt)
            srcs = self.slice_flats(k)
            vals = [self.inputs[0]["data"][f] for f in srcs]
            texts = [x.texts[f] for f in srcs]
            L = len(vals)
            order = sorted(range(L), key=lambda i: vals[i])
            lhs = element_tex(self.out, k)

            def eq(seq):
                parts = [lhs, "=", r"\operatorname{median}("]
                for i, t in enumerate(seq):
                    parts += ([","] if i else []) + [t]
                m = MathTex(*parts, ")", font_size=EQ_FONT).move_to([0, EQ_Y, 0])
                m[0].set_color(OUT_COLOR)
                for i in range(len(seq)):
                    m[3 + 2 * i].set_color(BLUE)
                return m

            a, b = eq(texts), eq([texts[i] for i in order])
            frame = [0, 1, 2] + [4 + 2 * i for i in range(L - 1)] + [2 * L + 2]
            self.play(*[FadeIn(a[j]) for j in frame],
                      LaggedStart(*[TransformFromCopy(x.entry(f), a[3 + 2 * i], path_arc=-0.3) for i, f in enumerate(srcs)], lag_ratio=0.1),
                      *self.lift([x.entry(f) for f in srcs]), run_time=1.4 * rt)
            if k == 0:
                self.caption(r"Sort them \dots", wait=0)
            self.play(*[ReplacementTransform(a[3 + 2 * i], b[3 + 2 * pos], path_arc=-0.8) for pos, i in enumerate(order)],
                      *[ReplacementTransform(a[j], b[j]) for j in frame], run_time=1.4 * rt)
            picks = [L // 2] if L % 2 else [L // 2 - 1, L // 2]
            boxes = VGroup(*[SurroundingRectangle(b[3 + 2 * p], color=YELLOW, buff=0.08) for p in picks])
            if k == 0:
                self.caption(r"\dots the middle one is the median." if L % 2 else
                             r"\dots an even count has two middles: the median is their mean.", wait=0)
            self.play(Create(boxes), run_time=0.7 * rt)
            self.wait(0.4 * rt)
            val = MathTex(lhs, "=", entry_texts(self.out)[k], font_size=EQ_FONT).move_to([0, EQ_Y, 0])
            val[0].set_color(OUT_COLOR)
            val[2].set_color(OUT_COLOR)
            rest = [b[j] for j in range(2, 2 * L + 3) if j not in [3 + 2 * p for p in picks]]
            self.play(ReplacementTransform(b[0], val[0]), ReplacementTransform(b[1], val[1]),
                      ReplacementTransform(VGroup(*[b[3 + 2 * p] for p in picks]), val[2]), FadeOut(VGroup(*rest)), FadeOut(boxes),
                      run_time=1.0 * rt)
            self.land(k, val, "full" if k == 0 else "fast")
            self.play(*off(), run_time=0.3)
        self.caption(r"Half below, half above: unlike the mean, one outlier can't drag the median.", wait=1.4)

    def diff_shape_stage(self, head, name, txt, block, sh: list[int], d: int):
        """np.diff: the axis shrinks by n (5 values have 4 neighbour gaps)."""
        n = int(self.kw.get("n", 1))
        out_sh = list(self.out["shape"])
        R = len(sh)
        new_txt = self.shape_text(out_sh).move_to(txt, aligned_edge=LEFT)
        out_name = MathTex(r"\mathrm{out}:", color=OUT_COLOR).move_to(name, aligned_edge=RIGHT)
        out_block = self.shape_block(out_sh, None, OUT_COLOR, cell=0.45, out_rank=R).move_to(block)
        self.play(ReplacementTransform(name, out_name), ReplacementTransform(txt, new_txt), Transform(block, out_block), run_time=1.6)
        gaps = rf"{sh[d]} values have {sh[d] - 1} neighbour gaps" if n == 1 else rf"each of the $n = {n}$ passes loses one entry"
        self.caption(rf"{gaps}: \texttt{{axis={d}}} shrinks by $n$, ${sh[d]} \to {out_sh[d]}$.", wait=1.6)
        self.play(FadeOut(VGroup(head, block, out_name, new_txt)), run_time=0.6)

    def reduce_diff(self, n, d):
        cols = as2d(self.out["shape"])[1]
        self.caption(r"Each output is the next entry minus the current one.", wait=0.2)
        firsts = list(dict.fromkeys(k for k in (0, 1, cols) if k < n))
        for step, k in enumerate(firsts):
            if step == 2:
                self.caption(r"Next row: the same neighbour steps.", wait=0)
            self.explain(k, "full" if step == 0 else "fast")
        self.quick_fill(list(range(n)), r"The rest the same way.")
        self.caption(r"\texttt{np.diff} turns values into steps --- the reverse of \texttt{np.cumsum}.", wait=1.4)

    def reduce_cumsum(self, n, d, prod: bool = False):
        x = self.mats[self.inputs[0]["id"]]
        out = self.mats["o0"]
        rows, cols = as2d(self.inputs[0]["shape"])
        self.caption(r"A cursor walks along each row, carrying a running product." if prod else
                     r"A cursor walks along each row, carrying a running total.", wait=0.2)
        for r in range(rows):
            if r:
                self.caption(r"Next row: a fresh running product." if prod else r"Next row: the total starts again from $0$.", wait=0)
            full = r == 0
            cursor = SurroundingRectangle(x.entry(r * cols), color=YELLOW, buff=0.1)
            self.play(Create(cursor), run_time=0.4)
            for c in range(cols):
                k = r * cols + c
                if c:
                    self.play(cursor.animate.move_to(x.entry(k)), run_time=0.35 if not full else 0.5)
                lhs = element_tex(self.out, k)
                val_txt = entry_texts(self.out)[k]
                if full:
                    if c == 0:
                        parts, fl = [lhs, "=", x.texts[k]], {0: {2: x.entry(k)}}
                    else:
                        parts = [lhs, "=", entry_texts(self.out)[k - 1], r"\cdot" if prod else "+", x.texts[k]]
                        fl = {0: {2: self.filled[k - 1], 4: x.entry(k)}}
                    cur = self.chain([parts, [lhs, "=", val_txt]] if c else [parts],
                                     colors=[{0: OUT_COLOR, 2: OUT_COLOR if c else BLUE, 4: BLUE}, {0: OUT_COLOR, 2: OUT_COLOR}][: 2 if c else 1],
                                     flies=fl, rt=0.7)
                    self.play(self.fill(k, cur[-1], run_time=0.6))
                    self.play(FadeOut(VGroup(*cur[:-1])), run_time=0.3)
                else:
                    t = out.entry(k).copy().set_opacity(1).set_color(OUT_COLOR)
                    self.filled[k] = t
                    self.play(FadeOut(out.placeholders[k]), TransformFromCopy(x.entry(k), t), run_time=0.45)
            self.play(FadeOut(cursor), run_time=0.3)
        self.caption(rf"Each output position holds the {'product' if prod else 'total'} of everything up to it --- same shape as $x$.",
                     wait=1.4)

    # ---- archetype: movement (MoveScene) ---------------------------------------------------------

    def mp(self) -> dict:
        """Movement params parsed back from the code string; NumPy's come from its call arguments."""
        if self.np:
            return self.np_mp()
        c = self.result["code"]
        out: dict = {}
        if m := re.search(r"permute\(x, \(([\d, ]+)\)\)", c):
            out["dims"] = [int(v) for v in m.group(1).split(",") if v.strip()]
        if m := re.search(r"transpose\(x, (-?\d+), (-?\d+)\)", c):
            out["pair"] = (int(m.group(1)), int(m.group(2)))
        if m := re.search(r"squeeze\(x, (-?\d+)\)", c):
            out["dim"] = int(m.group(1))
        if m := re.search(r"dim=(-?\d+)", c):
            out["dim"] = int(m.group(1))
        if m := re.search(r"narrow\(x, (\d+), (\d+), (\d+)\)", c):
            out["dim"], out["start"], out["length"] = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if m := re.search(r"roll\(x, (-?\d+), (-?\d+)\)", c):
            out["shift"], out["dim"] = int(m.group(1)), int(m.group(2))
        if m := re.search(r"flip\(x, \(([\d, ]+)\)\)", c):
            out["dims"] = [int(v) for v in m.group(1).split(",") if v.strip()]
        if m := re.search(r"pad\(x, \(([\d, ]+)\)", c):
            out["pad"] = [int(v) for v in m.group(1).split(",") if v.strip()]
        if m := re.search(r"repeat\(\*\(([\d, ]+)\)\)", c):
            out["reps"] = [int(v) for v in m.group(1).split(",") if v.strip()]
        return out

    def np_mp(self) -> dict:
        """NumPy's movement arguments, in the vocabulary the movement scenes read (dims, pair, dim, shift, pad, reps)."""
        k, name = self.kw, self.name
        R = len(self.inputs[0]["shape"]) if self.inputs else 0
        out: dict = {}
        if name == "transpose":
            out["dims"] = list(k["axes"]) if k.get("axes") is not None else list(reversed(range(R)))
        elif name == "swapaxes":
            out["pair"] = (int(k["axis1"]), int(k["axis2"]))
        elif name == "flip":
            out["dims"] = [int(k["axis"])] if k.get("axis") is not None else list(range(R))
        elif name == "roll":
            out["shift"], out["dim"] = int(k["shift"]), (int(k["axis"]) if k.get("axis") is not None else 0)
        elif name == "pad":
            out["pad"] = [int(k["pad_width"])] * (2 * R)
            out["mode"] = k.get("mode", "constant")
        elif name == "tile":
            reps = [int(v) for v in k["reps"]]
            out["reps"] = [1] * (R - len(reps)) + reps  # np.tile pads short reps with leading 1s
        elif name == "repeat":
            out["repeats"], out["dim"] = int(k["repeats"]), k.get("axis")
        elif name == "vstack":
            out["dim"] = 0
        elif name == "hstack":
            out["dim"] = 1 if R >= 2 else 0
        elif k.get("axis") is not None:  # expand_dims, squeeze, concatenate, stack, split
            out["dim"] = int(k["axis"])
        return out

    def axis_sources(self, out_rank: int, in_rank: int) -> list:
        """For each output axis, the input axis it came from (None = new / re-measured)."""
        P = self.mp()
        op = self.op
        if op == "permute":
            return P["dims"]
        if op == "transpose":
            a, b = (v % in_rank for v in P["pair"])
            src = list(range(out_rank))
            src[a], src[b] = b, a
            return src
        if op in ("unsqueeze", "stack"):
            d = P.get("dim", 0) % out_rank
            return [k if k < d else (None if k == d else k - 1) for k in range(out_rank)]
        if op == "squeeze":
            d = P.get("dim", 0) % in_rank
            return [k if k < d else k + 1 for k in range(out_rank)]
        if op in ("reshape", "flatten", "meshgrid") or (op == "diag" and out_rank != in_rank):
            return [None] * out_rank
        return list(range(out_rank))

    def shape_cube(self, shape: list[int], color: str, cell: float = 0.26):
        """Rank-3 block: the depth axis as stacked layers behind the front grid, with braces for all three."""
        a = int(np.prod(shape[:-2]))
        b, c = shape[-2], shape[-1]
        R = len(shape)
        dx, dy = 0.2, 0.16
        layers = VGroup()
        for l in reversed(range(min(a, 6))):
            grid = VGroup()
            for r in range(b):
                for cc in range(c):
                    sq = Rectangle(width=cell, height=cell).set_stroke(color, 1.2, opacity=0.9 if l == 0 else 0.45)
                    sq.set_fill(color if l == 0 else BG, opacity=0.45 if l == 0 else 0.9)
                    grid.add(sq.move_to([cc * cell + l * dx, -r * cell + l * dy, 0]))
            layers.add(grid)
        front = layers[-1]
        group = VGroup(layers)
        bb = Brace(front, DOWN, buff=0.06, sharpness=1.2)
        group.add(bb, MathTex(str(c), color=AXIS_COLORS[(R - 1) % 3]).scale(0.55).next_to(bb, DOWN, buff=0.06))
        lb = Brace(front, LEFT, buff=0.06, sharpness=1.2)
        group.add(lb, MathTex(str(b), color=AXIS_COLORS[(R - 2) % 3]).scale(0.55).next_to(lb, LEFT, buff=0.06))
        corner = front.get_corner(UR)
        depth = Line(corner + 0.05 * RIGHT, corner + (min(a, 6) - 1) * np.array([dx, dy, 0]) + 0.05 * RIGHT + 0.12 * np.array([dx, dy, 0]),
                     color=AXIS_COLORS[(R - 3) % 3], stroke_width=3)
        group.add(depth, MathTex(str(a), color=AXIS_COLORS[(R - 3) % 3]).scale(0.55).next_to(depth, RIGHT, buff=0.08))
        return group

    def any_block(self, shape: list[int], color: str):
        return self.shape_cube(shape, color) if len(shape) >= 3 else self.shape_block(shape, None, color, cell=0.32, out_rank=len(shape))

    def move_equation(self) -> str:
        ins = [t["shape"] for t in self.inputs]
        outs = [t["shape"] for t in self.result["tensors"] if t["role"] == "output"]
        P = self.mp()
        prod = lambda sh: r" \cdot ".join(map(str, sh))  # noqa: E731
        n_in = int(np.prod(ins[0])) if ins[0] else 1
        match self.op:
            case "reshape":
                return rf"{prod(ins[0])} = {n_in} = {prod(outs[0])}"
            case "flatten":
                return rf"{prod(ins[0])} = {n_in}"
            case "permute":
                return r"\texttt{%s} = (" % ("axes" if self.np else "dims") + ", ".join(map(str, P["dims"])) + ")"
            case "transpose":
                return rf"\text{{swap {'axes' if self.np else 'dims'} }} {P['pair'][0]} \leftrightarrow {P['pair'][1]}"
            case "flip" | "roll":
                return r"\text{same shape}"
            case "unsqueeze":
                return rf"\text{{insert a }} 1 \text{{ at {self.DIM} }} {P.get('dim', 0)}"
            case "squeeze":
                return rf"\text{{drop the }} 1 \text{{ at {self.DIM} }} {P.get('dim', 0)}"
            case "expand":
                return " ,\; ".join(f"{a} \\to {b}" for a, b in zip(ins[0], outs[0]) if a != b)
            case "repeat":
                return r",\; ".join(f"{a} \\cdot {r} = {a * r}" for a, r in zip(ins[0], P["reps"]))
            case "cat":
                d = P.get("dim", 0)
                return " + ".join(str(s[d]) for s in ins) + f" = {outs[0][d]}"
            case "stack":
                return rf"\text{{new {self.DIM} {P.get('dim', 0)} of size }} {len(ins)}"
            case "repeat_each":
                d = P.get("dim")
                if d is None:
                    return rf"{n_in} \cdot {P['repeats']} = {n_in * P['repeats']}\ \text{{(flattened)}}"
                return rf"{ins[0][d]} \cdot {P['repeats']} = {outs[0][d]}"
            case "diag":
                return (rf"({ins[0][0]},) \to {outs[0][0]} \times {outs[0][1]}" if len(ins[0]) == 1 else
                        rf"{ins[0][0]} \times {ins[0][1]} \to ({outs[0][0]},)")
            case "meshgrid":
                return rf"({ins[0][0]},),\ ({ins[1][0]},) \to {outs[0][0]} \times {outs[0][1]}"
            case "chunk":
                d = P.get("dim", 0)
                return f"{ins[0][d]} = " + " + ".join(str(o[d]) for o in outs)
            case "narrow":
                return rf"{ins[0][P['dim']]} \to {P['length']}\ \ (\text{{start }} {P['start']})"
            case "pad":
                pads = P["pad"]
                parts = []
                for k in range(len(pads) // 2):
                    ax = len(ins[0]) - 1 - k
                    parts.append(f"{pads[2 * k]} + {ins[0][ax]} + {pads[2 * k + 1]} = {outs[0][ax]}")
                return r",\; ".join(reversed(parts))
        return ""

    def move_shape_stage(self):
        ins = self.inputs
        outs = [t for t in self.result["tensors"] if t["role"] == "output"]
        src_axes = self.axis_sources(len(outs[0]["shape"]), len(ins[0]["shape"]))
        heads_in, heads_out = VGroup(), VGroup()
        for t in ins:
            heads_in.add(VGroup(MathTex(symbol(t["name"]) + ":", color=self.colors[t["id"]]), self.shape_text(t["shape"])).arrange(RIGHT, buff=0.2))
        for t in outs:
            txt = self.shape_text(t["shape"], [a if a is not None else k for k, a in enumerate(src_axes)])
            for k, a in enumerate(src_axes):
                if a is None and self.op in ("unsqueeze", "stack"):
                    txt[1 + 2 * k].set_color(GOLD)
            heads_out.add(VGroup(MathTex(symbol(t["name"]) + ":", color=OUT_COLOR), txt).arrange(RIGHT, buff=0.2))
        heads_in.arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([-4.2, 1.55, 0])
        heads_out.arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([4.2, 1.55, 0])
        blocks_in = VGroup(*[self.any_block(t["shape"], self.colors[t["id"]]) for t in ins]).arrange(RIGHT, buff=0.4)
        blocks_out = VGroup(*[self.any_block(t["shape"], OUT_COLOR) for t in outs]).arrange(RIGHT, buff=0.4)
        for grp, x0 in ((blocks_in, -4.2), (blocks_out, 4.2)):
            grp.scale(min(1.0, 4.4 / grp.width, 2.3 / grp.height)).move_to([x0, -0.75, 0])
        arrow = MathTex(r"\longrightarrow", font_size=56).move_to([0, 1.55, 0])
        eq = MathTex(self.move_equation(), font_size=34, color=GREY_A)
        if eq.width > 4.0:
            eq.scale_to_fit_width(4.0)
        eq.next_to(arrow, DOWN, buff=0.3)
        self.play(FadeIn(heads_in, shift=0.2 * RIGHT), FadeIn(blocks_in, shift=0.2 * UP), run_time=1.2)
        dims = lambda sh: r" \times ".join(map(str, sh)) or "()"  # noqa: E731
        if len(ins) > 1 and any(list(t["shape"]) != list(ins[0]["shape"]) for t in ins):
            tup = lambda sh: "(" + ", ".join(map(str, sh)) + ("," if len(sh) == 1 else "") + ")"  # noqa: E731
            self.caption("Inputs: " + " and ".join(rf"${symbol(t['name'])}$ of shape ${tup(t['shape'])}$" for t in ins) + ".", wait=0.5)
        else:
            first = f"({ins[0]['shape'][0]},)" if self.np and len(ins[0]["shape"]) == 1 else dims(ins[0]["shape"])
            self.caption(rf"Start with $x$ of shape ${first}$." if len(ins) == 1 else
                         rf"Two {self.TENSOR}s of shape ${dims(ins[0]['shape'])}$.", wait=0.5)
        # digits fly from their input axis to the output axis they become (colours travel with them)
        src_txt = heads_in[0][1]
        anims = [FadeIn(arrow)]
        for h in heads_out:
            txt = h[1]
            anims.append(FadeIn(h[0]))
            for k in range(len(src_axes)):
                a = src_axes[k] if len(txt) > 1 + 2 * k else None
                part = txt[1 + 2 * k]
                if a is not None and a < len(ins[0]["shape"]) and self.op not in ("reshape", "flatten"):
                    anims.append(TransformFromCopy(src_txt[1 + 2 * a], part, path_arc=-0.5))
                else:
                    anims.append(FadeIn(part, scale=1.6))
            anims += [FadeIn(m) for i, m in enumerate(txt) if i % 2 == 0 or i == len(txt) - 1]
        self.play(*anims, run_time=1.8)
        self.play(Write(eq), FadeIn(blocks_out, shift=0.2 * UP), run_time=1.4)
        if self.op in ("unsqueeze", "stack", "squeeze", "expand"):
            focus = [h[1][1 + 2 * k] for h in (heads_out if self.op != "squeeze" else heads_in)
                     for k in range(len(h[1]) // 2) if (h[1][1 + 2 * k].tex_string == "1") or self.op == "stack" and k == self.mp().get("dim", 0)]
            if focus:
                self.play(*[Indicate(m, scale_factor=1.7, color=GOLD) for m in focus], run_time=1.0)
        memory = NUMPY_MEMORY[self.name] if self.np else MEMORY[self.op]
        if self.name == "diag" and self.np and len(ins[0]["shape"]) == 2:
            memory = "a read-only view of the diagonal"
        if self.np:
            self.caption(rf"Values only move, no arithmetic. The result is {memory}.", wait=1.6)
        else:
            self.caption(rf"No arithmetic --- values only move. The result is {memory}.", wait=1.6)
        stage = [m for m in self.mobjects if m not in (self.title, self.rule, self.caption_mob)]
        self.play(*[FadeOut(m) for m in stage], run_time=0.7)

    def coord_tex(self, t: dict, flat: int, axis_cols: list | None = None):
        """name[i, j] as MathTex parts, each coordinate digit in its axis colour."""
        coords = []
        for s_, st in zip(t["shape"], t["strides"]):
            coords.append((flat // st) % s_)
        parts = [symbol(t["name"]) + "["]
        for k, c in enumerate(coords):
            parts += ([","] if k else []) + [str(c)]
        parts.append("]")
        m = MathTex(*parts, font_size=EQ_FONT)
        m[0].set_color(OUT_COLOR if t["role"] == "output" else self.colors[t["id"]])
        for k in range(len(coords)):
            a = axis_cols[k] if axis_cols is not None else k
            m[1 + 2 * k].set_color(AXIS_COLORS[(a if a is not None else k) % 3] if a is not None else GOLD)
        return m

    def body_move(self):
        self.move_shape_stage()
        ins = self.inputs
        outs = [t for t in self.result["tensors"] if t["role"] == "output"]
        for t in ins:
            self.mats[t["id"]] = TensorMatrix(t, self.colors[t["id"]])
        for t in outs:
            self.mats[t["id"]] = TensorMatrix(t, OUT_COLOR, placeholder=True)
        self.dest = {}
        for o, of, i, f in self.result["edges"]:
            self.dest[(o, of)] = (i, f)
        self.placed = {}
        if self.op in ("unsqueeze", "squeeze"):
            return self.move_in_place_axis()
        pieces = []
        for i, t in enumerate(ins):
            if i:
                pieces.append(MathTex(",", font_size=48))
            pieces.append(self.mats[t["id"]])
        pieces.append(MathTex(r"\longrightarrow", font_size=48))
        for i, t in enumerate(outs):
            if i:
                pieces.append(MathTex(",", font_size=48))
            pieces.append(self.mats[t["id"]])
        row = self.layout(pieces, allow_stack=True)
        self.show_mats(row)
        getattr(self, f"move_{self.op}", self.move_generic)()

    def land_target(self, oid: str, k: int, src_tid: str | None, ghost: bool = False, fill_color=None):
        out = self.mats[oid]
        t = out.entry(k).copy().set_opacity(0.45 if ghost else 1)
        t.set_color(fill_color or (self.colors[src_tid] if src_tid else GREY_B))
        self.placed[(oid, k)] = t
        return t

    def flight(self, oid: str, k: int, arc: float = -0.5, ghost: bool = False):
        src_tid, f = self.dest[(oid, k)]
        t = self.land_target(oid, k, src_tid, ghost)
        return AnimationGroup(TransformFromCopy(self.mats[src_tid].entry(f), t, path_arc=arc),
                              FadeOut(self.mats[oid].placeholders[k]))

    def move_examples(self, keys: list, arc: float = -0.5):
        """2–3 values in full: name their source → destination coordinates, then fly."""
        src_axes = self.axis_sources(len(self.out["shape"]), len(self.inputs[0]["shape"]))
        for n, (oid, k) in enumerate(keys):
            src_tid, f = self.dest[(oid, k)]
            lhs = self.coord_tex(self.tensors[oid], k, src_axes)
            rhs = self.coord_tex(self.tensors[src_tid], f)
            arrow = MathTex(r"\longleftarrow", font_size=EQ_FONT)
            eq = VGroup(lhs, arrow, rhs).arrange(RIGHT, buff=0.3).move_to([0, EQ_Y, 0])
            src = self.mats[src_tid].entry(f)
            focus = SurroundingRectangle(self.mats[oid].entry(k), color=OUT_COLOR, buff=0.08)
            self.play(FadeIn(eq, shift=0.2 * UP), Indicate(src, scale_factor=1.4, color=self.colors[src_tid]), Create(focus),
                      run_time=0.9 if n == 0 else 0.6)
            self.play(self.flight(oid, k, arc), *self.lift([src]), run_time=1.1 if n == 0 else 0.8)
            self.play(FadeOut(eq), FadeOut(focus), run_time=0.4)

    def remaining(self) -> list:
        return [(o, of) for (o, of) in sorted(self.dest) if (o, of) not in self.placed]

    def fly_rest(self, keys=None, arc=-0.5, lag=0.06, run_time=2.2, caption=r"The rest move together."):
        keys = keys if keys is not None else self.remaining()
        if not keys:
            return
        if caption:
            self.caption(caption, wait=0)
        srcs = [self.mats[self.dest[k][0]].entry(self.dest[k][1]) for k in keys]
        self.play(LaggedStart(*[self.flight(o, k, arc) for o, k in keys], lag_ratio=lag), *self.lift(srcs), run_time=run_time)
        self.wait(0.6)

    def pick_examples(self, n: int = 3) -> list:
        keys = sorted(self.dest)
        if len(keys) <= n:
            return keys
        step = max(1, len(keys) // n)
        return [keys[i] for i in (1, step + 2, 2 * step + 1) if i < len(keys)][:n]

    def move_generic(self):
        self.caption(r"Each value travels from its source cell to its new cell.", wait=0.2)
        self.move_examples(self.pick_examples())
        self.fly_rest()
        self.caption(r"Same values, rearranged --- nothing was computed.", wait=1.4)

    def move_permute(self):
        dims = self.mp()["dims"]
        if self.np:
            self.caption(rf"Axis $d$ of the result is axis \texttt{{axes[d]}} of $x$, with \texttt{{axes}} $= {tuple(dims)}$.", wait=0.2)
        else:
            self.caption(rf"\texttt{{out[i, j, k] = x[...]}}: axis $d$ of the result is axis \texttt{{dims[d]}} $= {tuple(dims)}$ of $x$.", wait=0.2)
        self.move_examples(self.pick_examples(), arc=-0.6)
        self.fly_rest(arc=-0.6, lag=0.04)
        self.caption(r"Coordinates are reordered; the values themselves never change.", wait=1.4)

    def move_transpose(self):
        a, b = self.mp()["pair"]
        self.caption(rf"\texttt{{out[i, j] = x[j, i]}}: the two coordinates swap.", wait=0.2)
        self.move_examples(self.pick_examples(), arc=-0.7)
        self.fly_rest(arc=-0.7)
        self.caption(r"Rows became columns --- a mirror across the diagonal.", wait=1.4)

    def move_through_strip(self):
        """reshape / flatten: read x in row-major order into a numbered strip, then write it out."""
        x = self.mats[self.inputs[0]["id"]]
        n = self.out["size"]
        idx = VGroup(*[MathTex(f"{p}", font_size=20, color=GREY_B).next_to(e, DOWN, buff=0.05) for p, e in enumerate(x.entries)])
        self.play(FadeIn(idx, lag_ratio=0.05), run_time=0.8)
        self.caption(r"Read $x$ in row-major order --- positions $p = 0, 1, 2, \dots$", wait=0.2)
        strip = Matrix([x.texts], element_to_mobject=MathTex, h_buff=0.95)
        strip.get_brackets().set_color(GREY_B)
        strip.get_entries().set_color(BLUE)
        if strip.width > 12.5:
            strip.scale_to_fit_width(12.5)
        strip.move_to([0, EQ_Y, 0])
        ents = list(strip.get_entries())
        plabels = VGroup(*[MathTex(str(p), font_size=18, color=GREY_B).next_to(e, UP, buff=0.12) for p, e in enumerate(ents)])
        self.play(FadeIn(strip.get_brackets()), FadeIn(plabels),
                  LaggedStart(*[TransformFromCopy(x.entries[p], ents[p], path_arc=0.4) for p in range(n)], lag_ratio=0.12),
                  *self.lift(x.entries), run_time=2.6)
        self.wait(0.6)
        self.caption(r"\dots then write them into the new shape in the same order.", wait=0.2)
        moves = []
        for p in range(n):
            t = self.land_target("o0", p, self.inputs[0]["id"])
            moves.append(AnimationGroup(ReplacementTransform(ents[p], t, path_arc=-0.4), FadeOut(self.mats["o0"].placeholders[p])))
        self.play(LaggedStart(*moves, lag_ratio=0.12), FadeOut(strip.get_brackets()), FadeOut(plabels), run_time=2.6)
        self.wait(0.6)
        self.play(FadeOut(idx), run_time=0.4)

    def move_reshape(self):
        self.move_through_strip()
        n_in = "\\cdot".join(map(str, self.inputs[0]["shape"]))
        n_out = "\\cdot".join(map(str, self.out["shape"]))
        self.caption(rf"Same values, new shape: ${n_in} = {n_out} = {self.out['size']}$.", wait=1.4)

    def move_flatten(self):
        self.move_through_strip()
        self.caption(rf"All axes merged into one of size {self.out['size']}; the order is row-major.", wait=1.4)

    def copy_in_place(self):
        """flip / roll: first lay the values into out unchanged (same coordinates)."""
        x = self.mats[self.inputs[0]["id"]]
        tmp = []
        for k in range(self.out["size"]):
            t = self.mats["o0"].entry(k).copy().set_opacity(1).set_color(BLUE)
            t.become(MathTex(x.texts[k], color=BLUE).match_height(x.entry(k)).move_to(self.mats["o0"].entry(k)))
            tmp.append(t)
        self.play(*[FadeOut(p_) for p_ in self.mats["o0"].placeholders],
                  LaggedStart(*[TransformFromCopy(x.entry(k), tmp[k]) for k in range(len(tmp))], lag_ratio=0.04), run_time=1.6)
        return tmp

    def move_flip(self):
        dims = self.mp()["dims"]
        rows, cols = as2d(self.out["shape"])
        self.caption(rf"Lay the values out as they are \dots", wait=0)
        tmp = self.copy_in_place()
        self.caption(rf"\dots then mirror them across \texttt{{{self.DIM}={dims[0]}}}.", wait=0.2)
        axis = Line(self.mats["o0"].matrix.get_top() + 0.1 * UP, self.mats["o0"].matrix.get_bottom() + 0.1 * DOWN, color=GOLD,
                    stroke_width=3).move_to(self.mats["o0"].matrix)
        if dims[0] % len(self.out["shape"]) == 0 and len(self.out["shape"]) == 2:
            axis.rotate(PI / 2)
        self.play(Create(axis), run_time=0.6)
        anims = []
        for k in range(self.out["size"]):
            src_tid, f = self.dest[("o0", k)]
            t = self.land_target("o0", k, src_tid)
            anims.append(ReplacementTransform(tmp[f], t, path_arc=PI * 0.7))
        self.play(*anims, run_time=2.0)
        self.play(FadeOut(axis), run_time=0.4)
        self.caption(r"\texttt{np.flip} returns a view: the same memory, read backwards --- nothing is copied." if self.np else
                     r"\texttt{flip} returns a reversed copy --- each value moved to its mirror position.", wait=1.4)

    def move_roll(self):
        P = self.mp()
        sh, d = P["shift"], P["dim"] % len(self.out["shape"])
        rows, cols = as2d(self.out["shape"])
        out = self.mats["o0"]
        self.caption(rf"Lay the values out as they are \dots", wait=0)
        tmp = self.copy_in_place()
        self.caption(rf"\dots then shift everything {sh} step{'s' if abs(sh) != 1 else ''} along \texttt{{{self.DIM}={d}}}; what falls off the end wraps around.",
                     wait=0.2)
        step = out.entry(1).get_center() - out.entry(0).get_center() if d == len(self.out["shape"]) - 1 else \
            out.entry(cols).get_center() - out.entry(0).get_center()
        exit_edge = out.matrix.get_right()[0] + 0.3 if d == len(self.out["shape"]) - 1 else out.matrix.get_bottom()[1] - 0.3
        straight, wraps = [], []
        for k in range(self.out["size"]):
            src_tid, f = self.dest[("o0", k)]
            t = self.land_target("o0", k, src_tid)
            c_src, c_dst = (f % cols, k % cols) if d == len(self.out["shape"]) - 1 else (f // cols, k // cols)
            if (c_dst - c_src) * np.sign(sh) >= 0:
                straight.append(ReplacementTransform(tmp[f], t))
            else:
                wraps.append((tmp[f], t))
        # wrapping values leave over the top of the matrix and drop back in at the far side, so they never
        # pass through a bracket
        lift = (out.matrix.get_top()[1] + 0.45) - out.entry(0).get_y()
        lift_v = lift * UP if d == len(self.out["shape"]) - 1 else (out.matrix.get_right()[0] + 0.45 - out.entry(0).get_x()) * RIGHT
        self.play(*straight, *[m.animate.shift(lift_v + 0.4 * step).set_opacity(0) for m, _ in wraps], run_time=1.4)
        for m, t in wraps:
            self.remove(m)
        starts = []
        for m, t in wraps:
            st = t.copy().shift(lift_v - 0.4 * step).set_opacity(0)
            starts.append((st, t))
            self.add(st)
        self.play(*[Transform(st, t, path_arc=0.6) for st, t in starts], run_time=1.2)
        for st, t in starts:
            self.remove(st)
            self.add(t)
        self.caption(r"Values that fell off the right end re-entered on the left --- a circular shift.", wait=1.4)

    def move_in_place_axis(self):
        """unsqueeze / squeeze: values stay put; only the brackets (the size-1 axis) change around them."""
        x = self.mats[self.inputs[0]["id"]]
        out = self.mats["o0"]
        row = self.layout([x])
        out.move_to(x, aligned_edge=LEFT)
        out.matrix.move_to(x.matrix)
        VGroup(out.label, out.shape_label).next_to(out.matrix, UP, buff=0.25)
        self.show_mats(VGroup(x))
        outer = VGroup(MathTex(r"\big[", color=GOLD).stretch_to_fit_height(x.matrix.height + 0.45).next_to(x.matrix, LEFT, buff=0.08),
                       MathTex(r"\big]", color=GOLD).stretch_to_fit_height(x.matrix.height + 0.45).next_to(x.matrix, RIGHT, buff=0.08))
        one = MathTex(r"\text{size-}1\text{ axis}", font_size=26, color=GOLD).next_to(outer, DOWN, buff=0.15)
        if self.op == "unsqueeze":
            self.caption(rf"\texttt{{{self.nm('unsqueeze')}}}: the values stay where they are; a new size-$1$ axis wraps around them.", wait=0.3)
            self.play(GrowFromCenter(outer), FadeIn(one, shift=0.1 * UP), run_time=1.2)
            self.play(ReplacementTransform(VGroup(x.label, x.shape_label), VGroup(out.label, out.shape_label)), run_time=1.0)
        else:
            self.add(outer)
            self.caption(rf"\texttt{{{self.nm('squeeze')}}}: the size-$1$ axis around the values is removed; the values stay put.", wait=0.3)
            self.play(Indicate(outer, color=GOLD), FadeIn(one), run_time=1.0)
            self.play(FadeOut(outer, scale=1.3), FadeOut(one), ReplacementTransform(VGroup(x.label, x.shape_label),
                                                                                    VGroup(out.label, out.shape_label)), run_time=1.2)
        self.wait(0.6)
        fmt = lambda sh: "(" + ", ".join(map(str, sh)) + ("," if len(sh) == 1 else "") + ")"  # noqa: E731
        n = self.out["size"]  # from the actual shapes
        cap = (rf"Shape ${fmt(self.inputs[0]['shape'])} \to {fmt(self.out['shape'])}$: same {n} values, "
               + ("one more axis." if self.op == "unsqueeze" else "one axis fewer."))
        self.caption(cap, wait=1.6)

    def move_expand(self):
        x = self.mats[self.inputs[0]["id"]]
        self.caption(r"The size-$1$ axis stretches: every cell in a row points at the same value.", wait=0.2)
        homes = [k for k in range(self.out["size"]) if self.dest[("o0", k)][1] == k // as2d(self.out["shape"])[1] and
                 k % as2d(self.out["shape"])[1] == 0]
        self.move_examples([("o0", k) for k in homes[:2]], arc=-0.4)
        rest = [k for k in self.remaining()]
        self.caption(r"The other cells are faint \emph{ghosts}: a read-only view, no new memory." if self.np else
                     r"The other cells are faint \emph{ghosts}: a view, no new memory.", wait=0)
        srcs = [self.mats[self.dest[k][0]].entry(self.dest[k][1]) for k in rest]
        self.play(LaggedStart(*[self.flight(o, k, -0.3, ghost=self.dest[(o, k)][1] != k // as2d(self.out["shape"])[1] or k % as2d(self.out["shape"])[1] != 0)
                                for o, k in rest], lag_ratio=0.08), *self.lift(srcs), run_time=2.2)
        self.caption(r"\texttt{np.broadcast\_to} never copies --- compare \texttt{np.tile}, which does." if self.np else
                     r"\texttt{expand} never copies --- compare \texttt{repeat}, which does.", wait=1.4)

    def move_repeat(self):
        rows_in, cols_in = as2d(self.inputs[0]["shape"])
        cols_out = as2d(self.out["shape"])[1]
        self.caption(rf"\texttt{{{self.nm('repeat')}}} tiles solid copies of $x$ --- new memory.", wait=0.2)
        tiles = {}
        for (o, k) in sorted(self.dest):
            r, c = divmod(k, cols_out)
            tiles.setdefault((r // rows_in, c // cols_in), []).append((o, k))
        first = tiles.pop(min(tiles))
        self.play(LaggedStart(*[self.flight(o, k, -0.4) for o, k in first], lag_ratio=0.1), run_time=1.4)
        self.caption(r"The same block, again and again.", wait=0)
        self.play(LaggedStart(*[AnimationGroup(*[self.flight(o, k, -0.4) for o, k in tile]) for _, tile in sorted(tiles.items())],
                              lag_ratio=0.35), run_time=3.0)
        reps = self.mp().get("reps", [])
        self.caption(rf"Tiled ${' \\times '.join(map(str, reps))}$ times: every value really is stored again.", wait=1.4)

    def move_cat(self):
        d = self.mp().get("dim", 0)
        self.caption(rf"$a$ and $b$ slide together along \texttt{{{self.DIM}={d}}}.", wait=0.2)
        for t in self.inputs:
            keys = [k for k in sorted(self.dest) if self.dest[k][0] == t["id"]]
            self.play(LaggedStart(*[self.flight(o, k, -0.2) for o, k in keys], lag_ratio=0.05), run_time=1.5)
        if not self.np:
            self.caption(rf"$a$'s rows, then $b$'s rows: sizes add along \texttt{{dim={d}}}.", wait=1.4)
            return
        what = "rows" if d == 0 and len(self.out["shape"]) == 2 else "columns" if len(self.out["shape"]) == 2 else "entries"
        name = {"vstack": r"\texttt{np.vstack} is \texttt{np.concatenate} with \texttt{axis=0}",
                "hstack": r"\texttt{np.hstack} is \texttt{np.concatenate} with \texttt{axis=1}"}.get(self.name, "sizes add up")
        self.caption(rf"$a$'s {what}, then $b$'s {what}: {name}.", wait=1.4)

    def move_stack(self):
        self.caption(r"$a$ becomes layer $0$ of a new axis \dots", wait=0.2)
        for i, t in enumerate(self.inputs):
            if i:
                self.caption(r"\dots and $b$ slides in as layer $1$.", wait=0.1)
            keys = [k for k in sorted(self.dest) if self.dest[k][0] == t["id"]]
            self.play(LaggedStart(*[self.flight(o, k, -0.2) for o, k in keys], lag_ratio=0.05), run_time=1.5)
        self.caption(r"\texttt{np.stack} adds a new axis; \texttt{np.concatenate} grows an existing one." if self.np else
                     r"\texttt{stack} adds a new axis; \texttt{cat} grows an existing one.", wait=1.4)

    def move_chunk(self):
        d = self.mp().get("dim", 0)
        self.caption(rf"$x$ splits along \texttt{{{self.DIM}={d}}} into equal pieces.", wait=0.2)
        outs = [t["id"] for t in self.result["tensors"] if t["role"] == "output"]
        for i, oid in enumerate(outs):
            keys = [k for k in sorted(self.dest) if k[0] == oid]
            self.play(LaggedStart(*[self.flight(o, k, -0.2) for o, k in keys], lag_ratio=0.06), run_time=1.5)
        self.caption(r"Each piece is a view of its slice of $x$.", wait=1.4)

    def move_narrow(self):
        P = self.mp()
        x = self.mats[self.inputs[0]["id"]]
        used = {f for (_, f) in self.dest.values()}
        others = [e for f, e in enumerate(x.entries) if f not in used]
        self.caption(rf"Keep {P['length']} entries of \texttt{{dim={P['dim']}}} starting at {P['start']}; the rest is left behind.", wait=0.2)
        self.play(*[e.animate.set_opacity(0.25) for e in others], run_time=0.8)
        self.move_examples(self.pick_examples(2), arc=-0.3)
        self.fly_rest(arc=-0.3)
        self.play(*[e.animate.set_opacity(1) for e in others], run_time=0.5)
        self.caption(r"\texttt{narrow} is a view: the slice still lives inside $x$.", wait=1.4)

    def move_pad(self):
        mode = re.search(r"mode='(\w+)'", self.result["code"]) if not self.np else re.match(r"(\w+)", self.mp()["mode"])
        self.caption(r"The values keep their places, now framed by a border.", wait=0.2)
        self.fly_rest(arc=-0.3, caption=None)
        border = [k for k in range(self.out["size"]) if ("o0", k) not in self.dest]
        fill = entry_texts(self.out)
        self.caption(rf"\texttt{{mode='{mode.group(1) if mode else 'constant'}'}}: the border is filled with ${fill[border[0]] if border else 0}$.", wait=0)
        center = self.mats["o0"].matrix.get_center()
        anims = []
        for k in border:
            t = self.land_target("o0", k, None, fill_color=GREY_A)
            start = t.copy().move_to(center).set_opacity(0)
            anims.append(AnimationGroup(FadeOut(self.mats["o0"].placeholders[k]), Transform(start, t)))
            self.placed[("o0", k)] = start
        self.play(LaggedStart(*anims, lag_ratio=0.04), run_time=1.8)
        self.caption(r"Each side grew by its pad amount; nothing inside changed.", wait=1.4)

    def move_repeat_each(self):
        """np.repeat: every element is copied `repeats` times in place, next to itself (not np.tile's whole blocks)."""
        P = self.mp()
        r, d = P["repeats"], P.get("dim")
        where = rf"along \texttt{{axis={d}}}" if d is not None else r"(the array is flattened first, \texttt{axis=None})"
        self.caption(rf"Each element is copied ${r}$ times in place, right next to itself, {where}.", wait=0.2)
        by_src: dict = {}
        for key in sorted(self.dest):
            by_src.setdefault(self.dest[key][1], []).append(key)
        groups = [keys for _, keys in sorted(by_src.items())]
        for g in groups[:2]:  # two elements slowly: both copies leave at once
            src = self.mats[self.dest[g[0]][0]].entry(self.dest[g[0]][1])
            self.play(Indicate(src, color=BLUE, scale_factor=1.3), run_time=0.5)
            self.play(*[self.flight(o, k, -0.4) for o, k in g], *self.lift([src]), run_time=1.1)
        self.fly_rest(arc=-0.4, lag=0.05, caption=r"The rest, element by element.")
        self.caption(r"\texttt{np.repeat}: $[a, b] \to [a, a, b, b]$. \texttt{np.tile} would give $[a, b, a, b]$.", wait=1.6)

    def move_diag(self):
        """np.diag: a 1-D input is laid down a diagonal of a zero matrix (2-D input: the diagonal is read out)."""
        k = int(self.kw.get("k", 0))
        builds = len(self.inputs[0]["shape"]) == 1
        where = "the main diagonal" if k == 0 else rf"diagonal $k = {k}$ ({'above' if k > 0 else 'below'} the main one)"
        if not builds:
            self.caption(rf"Read the values on {where} into a 1-D array.", wait=0.2)
            self.move_examples(self.pick_examples(2), arc=-0.4)
            self.fly_rest(arc=-0.4)
            self.caption(r"A 2-D input gives back its diagonal --- a read-only view.", wait=1.4)
            return
        cell = "i, i" if k == 0 else (rf"i, i + {k}" if k > 0 else rf"i + {-k}, i")  # where np.diag puts x[i]
        self.caption(rf"Each $x_i$ goes to $\mathrm{{out}}[{cell}]$, on {where}.", wait=0.2)
        self.move_examples(sorted(self.dest)[:2], arc=-0.4)
        self.fly_rest(arc=-0.4, caption=None)
        off = [i for i in range(self.out["size"]) if ("o0", i) not in self.dest]
        self.caption(r"Every other cell is $0$.", wait=0)
        anims = []
        for i in off:
            t = self.land_target("o0", i, None, fill_color=GREY_B)
            anims.append(AnimationGroup(FadeOut(self.mats["o0"].placeholders[i]), FadeIn(t, scale=0.6)))
        self.play(LaggedStart(*anims, lag_ratio=0.05), run_time=1.4)
        self.caption(r"1-D in: \texttt{np.diag} builds a matrix. 2-D in: it reads the diagonal out.", wait=1.4)

    def move_meshgrid(self):
        """np.meshgrid: X repeats x across every row, Y repeats y down every column."""
        ij = self.kw.get("indexing") == "ij"
        x_t, y_t = self.inputs
        outs = [t["id"] for t in self.result["tensors"] if t["role"] == "output"]
        names = [symbol(self.tensors[o]["name"]) for o in outs]
        for n_, (t, oid) in enumerate(zip((x_t, y_t), outs)):
            along = ("down every column" if n_ == 0 else "across every row") if ij else ("across every row" if n_ == 0 else "down every column")
            self.caption(rf"${names[n_]}$ repeats ${symbol(t['name'])}$ {along}.", wait=0.2)
            keys = sorted(k for k in self.dest if k[0] == oid)
            self.play(LaggedStart(*[self.flight(o, k, -0.3) for o, k in keys], lag_ratio=0.06),
                      *self.lift([self.mats[t["id"]].entry(f) for f in range(t["size"])]), run_time=2.0)
            self.wait(0.4)
        mode = r"\texttt{indexing='ij'}: $x$ down, $y$ across" if ij else r"\texttt{indexing='xy'}: $x$ across, $y$ down"
        self.caption(rf"{mode} --- each cell holds one $(x, y)$ grid point.", wait=1.6)

    # ---- archetype: indexing / selection (SelectScene) -------------------------------------------

    def select_shape_stage(self):
        ins, outs = self.inputs, [t for t in self.result["tensors"] if t["role"] == "output"]
        c = self.result["code"]
        heads_in = VGroup(*[VGroup(MathTex(symbol(t["name"]) + ":", color=self.colors[t["id"]]), self.shape_text(t["shape"]))
                            .arrange(RIGHT, buff=0.2) for t in ins]).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([-4.2, 1.55, 0])
        heads_out = VGroup(*[VGroup(MathTex(symbol(t["name"]) + ":", color=OUT_COLOR if t["id"] == "o0" else GOLD), self.shape_text(t["shape"]))
                             .arrange(RIGHT, buff=0.2) for t in outs]).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([4.2, 1.55, 0])
        blocks_in = VGroup(*[self.any_block(t["shape"], self.colors[t["id"]]) for t in ins]).arrange(RIGHT, buff=0.5)
        blocks_out = VGroup(*[self.any_block(t["shape"], OUT_COLOR if t["id"] == "o0" else GOLD) for t in outs]).arrange(RIGHT, buff=0.5)
        for grp, x0 in ((blocks_in, -4.2), (blocks_out, 4.2)):
            grp.scale(min(1.0, 4.4 / grp.width, 2.2 / grp.height)).move_to([x0, -0.8, 0])
        arrow = MathTex(r"\longrightarrow", font_size=56).move_to([0, 1.55, 0])
        sh = lambda t: "(" + ", ".join(map(str, t["shape"])) + ("," if len(t["shape"]) == 1 else "") + ")"  # noqa: E731
        x = ins[0]
        dim = int(m.group(1)) if (m := re.search(r"dim=(-?\d+)", c)) else None
        if self.np:
            return self.np_select_shape_stage(heads_in, heads_out, blocks_in, blocks_out, arrow, sh)
        cap = {
            "gather": lambda: rf"\texttt{{gather}}: the output takes the \emph{{index}}'s shape ${sh(ins[1])}$.",
            "index_select": lambda: rf"\texttt{{index\_select}} on \texttt{{dim=0}}: that axis becomes \texttt{{len(index)}} $= {ins[1]['shape'][0]}$.",
            "topk": lambda: rf"\texttt{{topk}}: \texttt{{dim={dim}}} shrinks to $k = {outs[0]['shape'][-1]}$; two outputs of the same shape: values and indices.",
            "sort": lambda: rf"\texttt{{sort}}: same shape ${sh(x)}$, two outputs: the sorted values and where each came from.",
            "tril": lambda: rf"\texttt{{tril}}: same shape ${sh(x)}$ --- only a triangle is kept, the rest becomes $0$.",
            "triu": lambda: rf"\texttt{{triu}}: same shape ${sh(x)}$ --- only a triangle is kept, the rest becomes $0$.",
        }[self.op]()
        self.play(FadeIn(heads_in, shift=0.2 * RIGHT), FadeIn(blocks_in, shift=0.2 * UP), run_time=1.2)
        self.caption(r"First, the shapes.", wait=0.3)
        src = heads_in[1][1] if self.op == "gather" else heads_in[0][1]
        anims = [FadeIn(arrow)]
        for h in heads_out:
            anims += [FadeIn(h[0]), TransformFromCopy(src, h[1])]
        self.play(*anims, FadeIn(blocks_out, shift=0.2 * UP), run_time=1.6)
        if self.op == "gather":
            self.play(Indicate(heads_in[1][1], color=GOLD), Indicate(blocks_in[1], color=GOLD, scale_factor=1.1), run_time=1.0)
        self.caption(cap, wait=1.6)
        stage = [m for m in self.mobjects if m not in (self.title, self.rule, self.caption_mob)]
        self.play(*[FadeOut(m) for m in stage], run_time=0.7)

    def np_select_shape_stage(self, heads_in, heads_out, blocks_in, blocks_out, arrow, sh):
        ins, outs, x = self.inputs, [t for t in self.result["tensors"] if t["role"] == "output"], self.inputs[0]
        ax = self.kw.get("axis")
        n_out = outs[0]["shape"][0] if outs[0]["shape"] else 1
        cap = {
            "gather": lambda: rf"\texttt{{np.take\_along\_axis}}: the output takes the shape of \texttt{{indices}}, ${sh(ins[1])}$.",
            "index_select": lambda: rf"\texttt{{np.take}} on \texttt{{axis={ax}}}: that axis becomes \texttt{{len(indices)}} $= {ins[1]['shape'][0]}$.",
            "sort": lambda: rf"\texttt{{np.sort}}: same shape ${sh(x)}$; each slice along \texttt{{axis={ax}}} is sorted on its own.",
            "argsort": lambda: rf"\texttt{{np.argsort}}: same shape ${sh(x)}$, but it holds positions (integers), not values.",
            "tril": lambda: rf"\texttt{{np.tril}}: same shape ${sh(x)}$ --- only a triangle is kept, the rest becomes $0$.",
            "triu": lambda: rf"\texttt{{np.triu}}: same shape ${sh(x)}$ --- only a triangle is kept, the rest becomes $0$.",
            "extract": lambda: rf"\texttt{{np.extract}}: one entry per \textbf{{T}} in \texttt{{cond}} --- 1-D, length ${n_out}$.",
            "nonzero": lambda: rf"\texttt{{np.nonzero}}: one index array per axis of $x$, one entry per non-zero (${n_out}$).",
            "argwhere": lambda: rf"\texttt{{np.argwhere}}: one row per non-zero entry, one column per axis: ${sh(outs[0])}$.",
            "unique": lambda: rf"\texttt{{np.unique}}: 1-D, one entry per distinct value: ${sh(outs[0])}$.",
            "searchsorted": lambda: rf"\texttt{{np.searchsorted}}: one slot number per value of $v$: shape ${sh(ins[1])}$.",
        }[self.op]()
        self.play(FadeIn(heads_in, shift=0.2 * RIGHT), FadeIn(blocks_in, shift=0.2 * UP), run_time=1.2)
        self.caption(r"First, the shapes.", wait=0.3)
        src = heads_in[1][1] if self.op in ("gather", "searchsorted") else heads_in[0][1]
        anims = [FadeIn(arrow)]
        for h in heads_out:
            anims += [FadeIn(h[0]), TransformFromCopy(src, h[1])]
        self.play(*anims, FadeIn(blocks_out, shift=0.2 * UP), run_time=1.6)
        if self.op in ("gather", "searchsorted"):
            self.play(Indicate(heads_in[1][1], color=GOLD), Indicate(blocks_in[1], color=GOLD, scale_factor=1.1), run_time=1.0)
        self.caption(cap, wait=1.6)
        stage = [m for m in self.mobjects if m not in (self.title, self.rule, self.caption_mob)]
        self.play(*[FadeOut(m) for m in stage], run_time=0.7)

    def body_select(self):
        self.select_shape_stage()
        ins, outs = self.inputs, [t for t in self.result["tensors"] if t["role"] == "output"]
        for t in ins:
            self.mats[t["id"]] = TensorMatrix(t, self.colors[t["id"]])
        for t in outs:
            self.mats[t["id"]] = TensorMatrix(t, OUT_COLOR if t["id"] == "o0" else GOLD, placeholder=True)
        pieces = []
        for i, t in enumerate(ins):
            pieces += ([MathTex(",", font_size=48)] if i else []) + [self.mats[t["id"]]]
        pieces.append(MathTex(r"\longrightarrow", font_size=48))
        for i, t in enumerate(outs):
            pieces += ([MathTex(",", font_size=48)] if i else []) + [self.mats[t["id"]]]
        row = self.layout(pieces)
        if self.op in ("sort", "topk", "argsort"):  # leave the lower band free for the bars
            row.scale(min(1.0, 2.5 / row.height)).move_to([0, 1.0, 0])
        self.show_mats(row)
        getattr(self, f"select_{self.op}")()

    def drop(self, oid: str, k: int, src, color=None, run_time=0.9):
        out = self.mats[oid]
        t = out.entry(k).copy().set_opacity(1).set_color(color or out.color)
        if oid == "o0":
            self.filled[k] = t
        return AnimationGroup(ReplacementTransform(src, t, path_arc=-0.4), FadeOut(out.placeholders[k]), run_time=run_time)

    def select_gather(self):
        x, idx, out = (self.mats[t["id"]] for t in (self.inputs[0], self.inputs[1], self.out))
        cols_i = as2d(self.inputs[1]["shape"])[1]
        rows_x, cols_x = as2d(self.inputs[0]["shape"])
        heads = VGroup(*[MathTex(str(c), font_size=24, color=GOLD).next_to(x.entry(c), UP, buff=0.14) for c in range(cols_x)])
        self.play(FadeIn(heads, lag_ratio=0.1), run_time=0.6)
        self.caption(r"The \emph{row} comes from the output position; the \emph{index} value chooses the column.", wait=0.4)
        n = self.out["size"]
        for k in range(n):
            i, j = divmod(k, cols_i)
            v = int(self.inputs[1]["data"][k])
            f = i * cols_x + v
            row = SurroundingRectangle(VGroup(*[x.entry(i * cols_x + c) for c in range(cols_x)]), color=BLUE, buff=0.08, stroke_width=2)
            col = SurroundingRectangle(VGroup(*[x.entry(r * cols_x + v) for r in range(rows_x)]), color=GOLD, buff=0.08, stroke_width=2)
            if k < 3:
                full = k == 0
                iname = r"\mathrm{indices}" if self.np else r"\mathrm{index}"
                eq1 = MathTex(rf"\mathrm{{out}}[{i},{j}]", "=", rf"x[{i},\ ", rf"{iname}[{i},{j}]", "]", font_size=EQ_FONT)
                eq2 = MathTex(rf"\mathrm{{out}}[{i},{j}]", "=", rf"x[{i},\ ", str(v), "]", font_size=EQ_FONT)
                eq3 = MathTex(rf"\mathrm{{out}}[{i},{j}]", "=", entry_texts(self.out)[k], font_size=EQ_FONT)
                for e in (eq1, eq2, eq3):
                    e.move_to([0, EQ_Y, 0])
                    e[0].set_color(OUT_COLOR)
                for e in (eq1, eq2):
                    e[2].set_color(BLUE)
                    e[4].set_color(BLUE)
                    e[3].set_color(GOLD)
                eq3[2].set_color(OUT_COLOR)
                foc = SurroundingRectangle(out.entry(k), color=OUT_COLOR, buff=0.08)
                self.play(Create(foc), FadeIn(eq1), run_time=0.8 if full else 0.5)
                self.play(Create(row), run_time=0.6 if full else 0.4)
                if full:
                    self.caption(rf"Output row ${i}$ $\Rightarrow$ row ${i}$ of $x$.", wait=0.3)
                ghost = idx.entry(k).copy()
                self.play(Indicate(idx.entry(k), color=GOLD, scale_factor=1.4), ReplacementTransform(eq1, eq2),
                          TransformFromCopy(idx.entry(k), eq2[3]), run_time=1.0 if full else 0.6)
                self.play(ghost.animate.move_to(heads[v]).set_opacity(0), Indicate(heads[v], color=GOLD, scale_factor=1.6), Create(col),
                          run_time=1.0 if full else 0.6)
                self.remove(ghost)
                if full:
                    self.caption(rf"\texttt{{{'indices' if self.np else 'index'}[{i},{j}]}} $= {v}$ $\Rightarrow$ column ${v}$: they cross at \texttt{{x[{i},{v}]}}.",
                                 wait=0.4)
                self.play(Indicate(x.entry(f), color=YELLOW, scale_factor=1.5), run_time=0.6)
                self.play(ReplacementTransform(eq2, eq3), TransformFromCopy(x.entry(f), eq3[2]), run_time=0.8)
                self.play(self.drop("o0", k, eq3[2]), FadeOut(VGroup(*eq3[:2])), run_time=0.9)
                self.play(FadeOut(VGroup(row, col, foc)), run_time=0.4)
                if k == 2:
                    self.caption(r"The rest the same way.", wait=0)
            else:
                t = out.entry(k).copy().set_opacity(1).set_color(OUT_COLOR)
                self.filled[k] = t
                self.play(Create(row), Create(col), Indicate(idx.entry(k), color=GOLD), run_time=0.5)
                self.play(TransformFromCopy(x.entry(f), t, path_arc=-0.4), FadeOut(out.placeholders[k]), FadeOut(VGroup(row, col)),
                          run_time=0.7)
        self.play(FadeOut(heads), run_time=0.4)
        self.caption(rf"Same shape as \texttt{{{'indices' if self.np else 'index'}}}; each value picked from its own row of $x$.", wait=1.4)

    def select_index_select(self):
        x, idx, out = (self.mats[t["id"]] for t in (self.inputs[0], self.inputs[1], self.out))
        rows_x, cols = as2d(self.inputs[0]["shape"])
        self.caption(r"Each index entry picks a whole \emph{row} of $x$ and copies it.", wait=0.3)
        seen = set()
        for k, v in enumerate(int(a) for a in self.inputs[1]["data"]):
            v = int(v)
            row = VGroup(*[x.entry(v * cols + c) for c in range(cols)])
            rect = SurroundingRectangle(row, color=GOLD, buff=0.08)
            # from just under the index entry to just outside x's right bracket, level with the row
            start = [idx.entry(k).get_x(), idx.matrix.get_bottom()[1] - 0.12, 0]
            end = [x.matrix.get_right()[0] + 0.12, rect.get_y(), 0]
            ptr = Arrow(start, end, buff=0, color=GOLD, stroke_width=4, max_tip_length_to_length_ratio=0.12)
            lbl = MathTex(rf"\mathrm{{out}}[{k}, :] = x[{v}, :]", font_size=EQ_FONT).move_to([0, EQ_Y, 0])
            lbl[0][:3].set_color(OUT_COLOR)
            self.play(Indicate(idx.entry(k), color=GOLD, scale_factor=1.4), GrowArrow(ptr), Create(rect), FadeIn(lbl), run_time=0.9)
            if v in seen:
                self.caption(rf"Index ${v}$ again --- the same row is copied a second time.", wait=0.2)
            seen.add(v)
            moves = []
            for c in range(cols):
                t = out.entry(k * cols + c).copy().set_opacity(1).set_color(OUT_COLOR)
                self.filled[k * cols + c] = t
                moves.append(AnimationGroup(TransformFromCopy(x.entry(v * cols + c), t, path_arc=-0.3), FadeOut(out.placeholders[k * cols + c])))
            self.play(LaggedStart(*moves, lag_ratio=0.1), run_time=1.1)
            self.play(FadeOut(VGroup(ptr, rect, lbl)), run_time=0.4)
        self.caption(rf"Output rows: ${', '.join(str(int(v)) for v in self.inputs[1]['data'])}$ of $x$, in that order.", wait=1.4)

    def bars(self, vals: list[float], width: float = 8.0):
        """Bars (height ∝ value) along the lower band, each with its value on top and column index below."""
        n = len(vals)
        top = max(vals) or 1
        base_y = EQ_Y - 0.5
        xs = [-width / 2 + width * (i + 0.5) / n for i in range(n)]
        group = []
        for i, v in enumerate(vals):
            h = 1.3 * v / top
            bar = Rectangle(width=0.55, height=max(h, 0.04)).set_fill(BLUE, 0.7).set_stroke(BLUE, 2)
            bar.move_to([xs[i], base_y + h / 2, 0])
            val = MathTex(num_tex(v), color=WHITE).scale(0.6).next_to(bar, UP, buff=0.06)
            ix = MathTex(str(i), color=GREY_B).scale(0.55).next_to(bar, DOWN, buff=0.08)
            group.append(VGroup(bar, val, ix))
        return group, xs, base_y

    def sort_like(self, k_keep: int | None):
        x = self.mats[self.inputs[0]["id"]]
        # which outputs get what: torch sort/topk return (values, indices); np.sort values only, np.argsort indices only
        kinds = {"argsort": [("o0", "idx")]}.get(self.op, [("o0", "val")]) if self.np else [("o0", "val"), ("o1", "idx")]
        rows, cols = as2d(self.inputs[0]["shape"])
        desc = False if self.np else ("descending=True" in self.result["code"] or self.op == "topk")
        kc = as2d(self.out["shape"])[1]
        for r in range(rows):
            row_vals = self.inputs[0]["data"][r * cols:(r + 1) * cols]
            if r == 0:
                self.caption(r"Draw the row as bars; the grey number under each bar is its column." , wait=0.2)
                bars, xs, base = self.bars(row_vals)
                self.play(LaggedStart(*[TransformFromCopy(x.entry(r * cols + i), b_[1]) for i, b_ in enumerate(bars)], lag_ratio=0.1),
                          LaggedStart(*[GrowFromEdge(b_[0], DOWN) for b_ in bars], lag_ratio=0.1),
                          FadeIn(VGroup(*[b_[2] for b_ in bars])), run_time=1.6)
                order = sorted(range(cols), key=lambda i: row_vals[i], reverse=desc)
                if k_keep is None:
                    self.caption(r"The bars glide into %s order --- each keeps its column label." % ("descending" if desc else "ascending"), wait=0.2)
                    self.play(*[bars[i].animate.move_to([xs[pos], bars[i].get_y(), 0]) for pos, i in enumerate(order)], run_time=1.8)
                    keep = order
                else:
                    keep = order[:k_keep]
                    self.caption(rf"The ${k_keep}$ tallest bars lift out, in order; the rest drop away.", wait=0.2)
                    rest = [i for i in range(cols) if i not in keep]
                    self.play(*[bars[i].animate.set_opacity(0.2) for i in rest],
                              *[bars[i].animate.move_to([xs[pos], bars[i].get_y() + 0.25, 0]) for pos, i in enumerate(keep)], run_time=1.6)
                self.wait(0.4)
                self.caption({"argsort": r"Only the grey column labels travel to the output: the order that sorts the row.",
                              "sort": r"The sorted values drop into the output."}.get(self.op, "") if self.np else
                             r"Values go to \texttt{values}; the column labels travel to \texttt{indices}.", wait=0.2)
                anims = []
                for pos, i in enumerate(keep):
                    k = r * kc + pos
                    for oid, kind in kinds:
                        anims.append(self.drop(oid, k, bars[i][1 if kind == "val" else 2].copy(), run_time=1.0))
                self.play(LaggedStart(*anims, lag_ratio=0.1), run_time=2.2)
                self.play(FadeOut(VGroup(*bars)), run_time=0.5)
                if rows > 1:
                    self.caption(r"Next row, same steps.", wait=0)
            else:
                order = sorted(range(cols), key=lambda i: row_vals[i], reverse=desc)[: (k_keep or cols)]
                anims = []
                for pos, i in enumerate(order):
                    k = r * kc + pos
                    for oid, kind in kinds:
                        t = self.mats[oid].entry(k).copy().set_opacity(1).set_color(self.mats[oid].color)
                        src = x.entry(r * cols + i) if kind == "val" else MathTex(str(i), color=GREY_B).scale(0.55).next_to(x.entry(r * cols + i), DOWN, buff=0.05)
                        anims.append(AnimationGroup(TransformFromCopy(src, t, path_arc=-0.4) if kind == "val" else ReplacementTransform(src, t, path_arc=-0.4),
                                                    FadeOut(self.mats[oid].placeholders[k])))
                self.play(LaggedStart(*anims, lag_ratio=0.08), run_time=2.0)
        fin = (r"\texttt{indices} tell you where each sorted value used to be." if k_keep is None
               else rf"\texttt{{topk}} = the first $k$ of a descending sort: values and their original columns.")
        if self.np:
            fin = (r"\texttt{np.argsort} gives the order; \texttt{np.take\_along\_axis} applies it." if self.op == "argsort"
                   else r"\texttt{np.sort} returns a sorted copy --- ascending; there is no \texttt{descending=} flag.")
        self.caption(fin, wait=1.4)

    def select_sort(self):
        self.sort_like(None)

    def select_argsort(self):
        self.sort_like(None)

    def select_topk(self):
        self.sort_like(as2d(self.out["shape"])[1])

    def select_extract(self):
        """np.extract(cond, x) = x[cond]: the True cells of the mask pick entries of x, read in row-major order."""
        cond, x = self.mats[self.inputs[0]["id"]], self.mats[self.inputs[1]["id"]]
        picks = [f for f, v in enumerate(self.inputs[0]["data"]) if v]
        others = [x.entry(f) for f in range(self.inputs[1]["size"]) if f not in picks]
        self.caption(r"Where \texttt{cond} is \textbf{T}, the matching entry of $x$ is kept.", wait=0.2)
        boxes = VGroup(*[SurroundingRectangle(cond.entry(f), color=GOLD, buff=0.08) for f in picks])
        xboxes = VGroup(*[SurroundingRectangle(x.entry(f), color=GOLD, buff=0.08) for f in picks])
        self.play(LaggedStart(*[Create(b_) for b_ in boxes], lag_ratio=0.2), run_time=1.0)
        self.play(TransformFromCopy(boxes, xboxes), *[e.animate.set_opacity(0.3) for e in others], run_time=1.1)
        self.caption(r"They are read in row-major order into a 1-D array.", wait=0)
        for k, f in enumerate(picks):
            self.play(self.drop("o0", k, x.entry(f).copy(), run_time=0.8 if k < 2 else 0.5))
        self.play(FadeOut(boxes), FadeOut(xboxes), *[e.animate.set_opacity(1) for e in others], run_time=0.6)
        self.caption(r"\texttt{np.extract(cond, x)} is \texttt{x[cond]}: always 1-D, always a copy.", wait=1.4)

    def coordinates_out(self, argwhere: bool):
        """np.nonzero / np.argwhere: walk x in row-major order; every non-zero entry writes down its coordinates."""
        x_t = self.inputs[0]
        x = self.mats[x_t["id"]]
        sh = list(x_t["shape"])
        R = len(sh)
        flats = [f for f, v in enumerate(x_t["data"]) if v]
        coords = [list(np.unravel_index(f, sh)) for f in flats]
        # axis labels: row numbers left of x, column numbers above it (in their axis colours)
        rows, cols = as2d(sh)
        labels = VGroup()
        col_lbl = [MathTex(str(c), font_size=24, color=AXIS_COLORS[(R - 1) % 3]).next_to(x.entry(c), UP, buff=0.16) for c in range(cols)]
        labels.add(*col_lbl)
        row_lbl = []
        if R == 2:
            row_lbl = [MathTex(str(r), font_size=24, color=AXIS_COLORS[0]).next_to(x.matrix, LEFT, buff=0.15).set_y(x.entry(r * cols).get_y())
                       for r in range(rows)]
            labels.add(*row_lbl)
        self.play(FadeIn(labels, lag_ratio=0.1), run_time=0.7)
        zeros = [x.entry(f) for f in range(x_t["size"]) if f not in flats]
        self.caption(r"Walk $x$ in row-major order; every non-zero entry writes down its coordinates.", wait=0.2)
        self.play(*[e.animate.set_opacity(0.3) for e in zeros], run_time=0.6)
        for k, (f, c) in enumerate(zip(flats, coords)):
            rt = 1.0 if k < 2 else 0.6
            box = SurroundingRectangle(x.entry(f), color=YELLOW, buff=0.08)
            eq = MathTex(r"x[" + ", ".join(map(str, c)) + "]", "=", x.texts[f], r"\ne 0", font_size=EQ_FONT).move_to([0, EQ_Y, 0])
            eq[0].set_color(BLUE)
            self.play(Create(box), FadeIn(eq, shift=0.2 * UP), run_time=0.6 * rt)
            srcs = ([row_lbl[c[0]], col_lbl[c[1]]] if R == 2 else [col_lbl[c[0]]])
            anims = []
            for a, src in enumerate(srcs):
                oid, slot = ("o0", k * R + a) if argwhere else (f"o{a}", k)
                anims.append(self.drop(oid, slot, src.copy(), run_time=0.9 * rt))
            self.play(*anims, *[Indicate(m_, color=YELLOW) for m_ in srcs], run_time=0.9 * rt)
            self.play(FadeOut(box), FadeOut(eq), run_time=0.3 * rt)
        self.play(FadeOut(labels), *[e.animate.set_opacity(1) for e in zeros], run_time=0.5)

    def select_nonzero(self):
        self.coordinates_out(argwhere=False)
        self.caption(r"Rows in \texttt{out0}, columns in \texttt{out1}: \texttt{x[np.nonzero(x)]} gives the values back.", wait=1.6)

    def select_argwhere(self):
        self.coordinates_out(argwhere=True)
        self.caption(r"One row per hit: \texttt{np.argwhere(x)} is \texttt{np.transpose(np.nonzero(x))}.", wait=1.6)

    def select_unique(self):
        """np.unique: equal values merge into one entry; the distinct values come out sorted."""
        x_t = self.inputs[0]
        x = self.mats[x_t["id"]]
        self.caption(r"Equal values merge into one entry; the distinct values come out sorted.", wait=0.2)
        for k, v in enumerate(self.out["data"]):
            same = [f for f, u in enumerate(x_t["data"]) if u == v]
            rt = 1.0 if k < 2 else 0.6
            boxes = VGroup(*[SurroundingRectangle(x.entry(f), color=YELLOW, buff=0.08) for f in same])
            self.play(Create(boxes), run_time=0.5 * rt)
            target = self.mats["o0"].entry(k)
            extra = [x.entry(f).copy() for f in same[1:]]
            self.play(self.drop("o0", k, x.entry(same[0]).copy(), run_time=1.0 * rt),
                      *[m_.animate(path_arc=-0.4).move_to(target).set_opacity(0) for m_ in extra], run_time=1.0 * rt)
            self.remove(*extra)
            if k == 0 and len(same) > 1:
                self.caption(rf"{len(same)} copies of ${entry_texts(self.out)[k]}$ became one.", wait=0.3)
            self.play(FadeOut(boxes), run_time=0.3 * rt)
        self.caption(r"\texttt{np.unique} always sorts; \texttt{return\_counts=True} would also say how many of each.", wait=1.4)

    def select_searchsorted(self):
        """np.searchsorted(a, v): the slot in sorted a where each v would be inserted (side='left')."""
        a_t, v_t = self.inputs
        a, v = self.mats[a_t["id"]], self.mats[v_t["id"]]
        n = a_t["size"]
        xs = [a.entry(i).get_x() for i in range(n)]
        step = (xs[1] - xs[0]) if n > 1 else 0.8
        slot_x = [xs[0] - step / 2] + [(xs[i - 1] + xs[i]) / 2 for i in range(1, n)] + [xs[-1] + step / 2]
        y = a.matrix.get_bottom()[1] - 0.25
        slots = VGroup(*[MathTex(str(i), font_size=32, color=GOLD).move_to([sx, y - 0.05, 0]) for i, sx in enumerate(slot_x)])
        ticks = VGroup(*[Line([sx, a.matrix.get_top()[1] - 0.05, 0], [sx, a.matrix.get_bottom()[1] + 0.05, 0], color=GOLD,
                              stroke_width=2, stroke_opacity=0.6) for sx in slot_x[1:-1]])
        self.play(FadeIn(slots, lag_ratio=0.1), Create(ticks), run_time=1.0)
        self.caption(r"Gold numbers are the gaps of $a$: slot $i$ sits just before $a[i]$.", wait=0.4)
        at = entry_texts(a_t)
        vt = entry_texts(v_t)
        for k in range(v_t["size"]):
            rt = 1.0 if k < 2 else 0.6
            i = int(self.out["data"][k])
            fly = v.entry(k).copy()
            above = [slot_x[i], a.matrix.get_top()[1] + 0.35, 0]
            self.play(fly.animate(path_arc=-0.5).move_to(above), Indicate(slots[i], color=YELLOW, scale_factor=1.5), run_time=0.9 * rt)
            if i == 0:
                why = rf"{vt[k]} \le {at[0]}"
            elif i == n:
                why = rf"{at[-1]} < {vt[k]}"
            else:
                why = rf"{at[i - 1]} < {vt[k]} \le {at[i]}"
            eq = MathTex(why, r"\ \Rightarrow\ \text{slot } " + str(i), font_size=EQ_FONT).move_to([0, EQ_Y, 0])
            eq[1].set_color(GOLD)
            self.play(FadeIn(eq, shift=0.2 * UP), run_time=0.5 * rt)
            if k == 0:
                self.wait(0.6)
            self.play(self.drop("o0", k, slots[i].copy(), run_time=0.9 * rt), FadeOut(fly), FadeOut(eq), run_time=0.9 * rt)
        self.play(FadeOut(slots), FadeOut(ticks), run_time=0.4)
        self.caption(r"\texttt{side='left'} (the default): a value equal to $a[i]$ goes \emph{before} it.", wait=1.4)

    def tri_overlay(self, mat, d: int, rows: int, cols: int, upper: bool, color=GOLD):
        """Outline the cells on the diagonal j − i = d (a line would strike through the digits)."""
        return VGroup(*[SurroundingRectangle(mat.entry(i * cols + i + d), color=color, buff=0.1, stroke_width=3)
                        for i in range(rows) if 0 <= i + d < cols])

    def select_tril(self, upper: bool = False):
        x = self.mats[self.inputs[0]["id"]]
        out = self.mats["o0"]
        rows, cols = as2d(self.inputs[0]["shape"])
        if self.np:
            d = int(self.kw.get("k", 0))
        else:
            d = int(m.group(1)) if (m := re.search(r"diagonal=(-?\d+)", self.result["code"])) else 0
        rel = r"\ge" if upper else r"\le"
        line = self.tri_overlay(x, d, rows, cols, upper)
        self.caption(rf"Gold cells are the diagonal $j - i = {d}$; keep cells with $j - i {rel} {d}$, zero the rest.", wait=0.2)
        self.play(Create(line), run_time=1.0)
        keep = [(i * cols + j) for i in range(rows) for j in range(cols) if ((j - i >= d) if upper else (j - i <= d))]
        drop = [k for k in range(rows * cols) if k not in keep]
        # two worked cells: one kept, one zeroed
        for k in (keep[len(keep) // 2], drop[len(drop) // 2]):
            i, j = divmod(k, cols)
            ok = k in keep
            eq = MathTex(rf"[{i},{j}]:\ j - i = {j} - {i} = {j - i}", rf"{rel if ok else (r'>' if not upper else '<')} {d}",
                         r"\ \Rightarrow\ " + (r"\text{keep}" if ok else r"0"), font_size=EQ_FONT).move_to([0, EQ_Y, 0])
            eq[1].set_color(GREEN if ok else RED)
            foc = SurroundingRectangle(x.entry(k), color=GREEN if ok else RED, buff=0.08)
            self.play(Create(foc), FadeIn(eq, shift=0.2 * UP), run_time=0.9)
            self.wait(0.8)
            self.play(FadeOut(foc), FadeOut(eq), run_time=0.4)
        self.caption(r"Kept cells copy over; the others become $0$.", wait=0)
        moves = []
        for k in keep:
            t = out.entry(k).copy().set_opacity(1).set_color(OUT_COLOR)
            self.filled[k] = t
            moves.append(AnimationGroup(TransformFromCopy(x.entry(k), t, path_arc=-0.3), FadeOut(out.placeholders[k])))
        zeros = []
        for k in drop:
            t = out.entry(k).copy().set_opacity(0.45).set_color(GREY_B)
            self.filled[k] = t
            zeros.append(AnimationGroup(FadeOut(out.placeholders[k]), FadeIn(t, scale=0.6)))
        self.play(*[x.entry(k).animate.set_opacity(0.3) for k in drop], run_time=0.6)
        self.play(LaggedStart(*moves, lag_ratio=0.06), run_time=1.8)
        self.play(LaggedStart(*zeros, lag_ratio=0.05), run_time=1.2)
        self.wait(0.6)
        self.diagonal_strip(upper)

    def select_triu(self):
        self.select_tril(upper=True)

    def diagonal_strip(self, upper: bool):
        """diagonal = 2, 1, 0, −1, −2 on a 5×5 of ones: what `diagonal` selects."""
        self.play(*[FadeOut(m) for m in self.mobjects if m not in (self.title, self.rule, self.caption_mob)], run_time=0.7)
        rel = r"\ge" if upper else r"\le"
        v = "k" if self.np else "d"  # the offset's name: np.tril(x, k) / torch.tril(x, diagonal)
        self.caption(rf"What \texttt{{{'k' if self.np else 'diagonal'}}} means (rule: $j - i {rel} {v}$):", wait=0.2)
        labels = {2: r"2 above the main diagonal", 1: r"1 above", 0: r"main", -1: r"1 below", -2: r"2 below"}
        panels = VGroup()
        cell = 0.34
        for d in (2, 1, 0, -1, -2):
            grid = VGroup()
            for i in range(5):
                for j in range(5):
                    kept = (j - i >= d) if upper else (j - i <= d)
                    on_diag = j - i == d
                    sq = Rectangle(width=cell, height=cell).move_to([j * cell, -i * cell, 0])
                    sq.set_stroke(GOLD if on_diag else GREY_B, 3 if on_diag else 1, opacity=1 if on_diag else 0.5)
                    sq.set_fill(OUT_COLOR if kept else GREY_D, opacity=0.6 if kept else 0.12)
                    grid.add(sq)
            ttl = MathTex(rf"{v} = {d}", color=GOLD).scale(0.6).next_to(grid, UP, buff=0.15)
            sub = Tex(labels[d], font_size=22, color=GREY_A).next_to(grid, DOWN, buff=0.15)
            panels.add(VGroup(ttl, grid, sub))
        panels.arrange(RIGHT, buff=0.45).move_to([0, 0.2, 0])
        if panels.width > 13:
            panels.scale_to_fit_width(13)
        self.play(LaggedStart(*[FadeIn(p_, shift=0.2 * UP) for p_ in panels], lag_ratio=0.25), run_time=2.4)
        self.caption(rf"Gold cells are the diagonal $j - i = {v}$; filled cells are kept by \texttt{{{self.nm('triu' if upper else 'tril')}}}.",
                     wait=2.0)
        self.caption(rf"Positive ${v}$ moves the line up and right; negative ${v}$ moves it down and left.", wait=2.0)

    # ---- archetype: contractions (ContractScene) -----------------------------------------------

    def contract_letters(self):
        """[(tensor, letters, shown shape)] for the inputs, plus the output's letters."""
        ins = self.inputs
        c = self.result["code"]
        if self.op == "einsum":
            eq = (self.kw["subscripts"] if self.np else re.search(r"einsum\('([^']+)'", c).group(1)).replace(" ", "")
            lhs, out = eq.split("->")
            return [(t, l, t["shape"]) for t, l in zip(ins, lhs.split(","))], out
        if self.op == "linear":
            x, w, b = ins
            return [(x, "nk", x["shape"]), (w, "ko", w["shape"][::-1]), (b, "o", b["shape"])], "no"
        if self.op == "bmm":
            return [(ins[0], "bik", ins[0]["shape"]), (ins[1], "bkj", ins[1]["shape"])], "bij"
        if self.op == "dot" and len(ins[0]["shape"]) == len(ins[1]["shape"]) == 1:
            return [(ins[0], "k", ins[0]["shape"]), (ins[1], "k", ins[1]["shape"])], ""
        if self.op == "trace":  # both axes walk together along the diagonal, and are summed
            return [(ins[0], "ii", ins[0]["shape"])], ""
        if self.op in ("inner", "tensordot"):
            ra, rb = len(ins[0]["shape"]), len(ins[1]["shape"])
            if self.op == "inner":  # the last axes meet
                la, lb = "il"[:ra - 1] + "k", "jm"[:rb - 1] + "k"
            else:  # the last `axes` axes of a meet the first `axes` axes of b
                n = int(self.kw.get("axes", 1))
                la = "ijlm"[:ra - n] + "kqr"[:n]
                lb = "kqr"[:n] + "nps"[:rb - n]
            return [(ins[0], la, ins[0]["shape"]), (ins[1], lb, ins[1]["shape"])], "".join(ch for ch in la + lb if (la + lb).count(ch) == 1)
        if self.op == "outer":
            return [(ins[0], "i", ins[0]["shape"]), (ins[1], "j", ins[1]["shape"])], "ij"
        ra, rb = len(ins[0]["shape"]), len(ins[1]["shape"])
        la = {1: "k", 2: "ik"}[ra]
        lb = {1: "k", 2: "kj"}[rb]
        lo = "".join(ch for ch in la + lb if ch != "k")
        return [(ins[0], la, ins[0]["shape"]), (ins[1], lb, ins[1]["shape"])], lo

    def contract_shape_stage(self):
        rows, out_letters = self.contract_letters()
        summed = {ch for _, l, _ in rows for ch in l if ch not in out_letters}
        colour = lambda ch: SHARED_K if ch in summed else AXIS_COLORS[out_letters.index(ch) % 3]  # noqa: E731
        lines = VGroup()
        size_of: dict[str, list] = {}
        for k, (t, letters, shape) in enumerate(rows):
            name = symbol(t["name"]) + (r"^{\mathsf T}" if self.op == "linear" and t["name"] == "weight" else "")
            parts = [name + ":", "("]
            for i, v in enumerate(shape):
                parts += ([r"\times"] if i else []) + [str(v)]
            parts += [",)" if len(shape) == 1 else ")"]
            m = MathTex(*parts)
            m[0].set_color(self.colors[t["id"]])
            for i, ch in enumerate(letters):
                d = m[2 + 2 * i]
                d.set_color(colour(ch))
                lab = MathTex(ch, color=colour(ch)).scale(0.5).next_to(d, DOWN, buff=0.08)
                m.add(lab)
                size_of.setdefault(ch, []).append(VGroup(d, lab))
            lines.add(m)
        lines.arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to([-3.2, 1.1, 0])
        if lines.height > 3.2:
            lines.scale_to_fit_height(3.2)
        blocks = VGroup(*[self.any_block(sh, self.colors[t["id"]]) for t, _, sh in rows]).arrange(RIGHT, buff=0.45)
        blocks.scale(min(1.0, 5.2 / blocks.width, 1.6 / blocks.height)).move_to([3.4, 1.4, 0])
        self.play(LaggedStart(*[FadeIn(m, shift=0.2 * RIGHT) for m in lines], lag_ratio=0.2), FadeIn(blocks), run_time=1.6)
        self.caption({
            "matmul": r"Matrix product: the \emph{inner} sizes must match.",
            "bmm": r"Batched matmul: the batch axis $b$ passes straight through.",
            "dot": r"Dot product: both vectors share their only axis.",
            "outer": r"Outer product: nothing is shared --- the sizes multiply out.",
            "einsum": rf"\texttt{{{self.nm('einsum')}}}: every axis gets a letter.",
            "inner": r"\texttt{np.inner}: the \emph{last} axes of $a$ and $b$ meet --- their sizes must match.",
            "tensordot": rf"\texttt{{np.tensordot}}, \texttt{{axes={self.kw.get('axes', 1)}}}: the last axes of $a$ meet the first axes of $b$.",
            "trace": r"\texttt{np.trace}: both axes of $x$ walk together, down the diagonal.",
            "linear": r"\texttt{linear} is $x \, w^{\mathsf T} + \beta$: $w$ is stored as (out $\times$ in), so it is transposed.",
        }[self.op], wait=0.6)
        links = VGroup()
        for ch in summed:
            g = size_of.get(ch, [])
            for a_, b_ in zip(g, g[1:]):
                links.add(DashedLine(a_[0].get_right() + 0.1 * RIGHT, b_[0].get_right() + 0.1 * RIGHT, color=SHARED_K, stroke_width=3))
        if self.op == "trace":  # one tensor, two axes: the shared letter means "the same index", not "equal sizes"
            self.play(*[Indicate(m[0], color=SHARED_K, scale_factor=1.4) for m in size_of["i"]], run_time=1.0)
            self.caption(r"Both indices are $i$: only the diagonal cells $x[i, i]$ take part.", wait=0.6)
            self.play(*[m.animate.set_opacity(0.2) for m in size_of["i"]], run_time=0.8)
        elif len(links):
            note = Tex(r"must be equal", font_size=26, color=SHARED_K).next_to(links, RIGHT, buff=0.15)
            self.play(Create(links), FadeIn(note), *[Indicate(m[0], color=SHARED_K, scale_factor=1.4) for ch in summed for m in size_of[ch]],
                      run_time=1.4)
            self.caption(r"The shared size (pink) is summed over, so it disappears from the result.", wait=0.4)
            self.play(*[m.animate.set_opacity(0.2) for ch in summed for m in size_of[ch]], FadeOut(links), FadeOut(note), run_time=1.0)
        # the result: surviving letters, in the output's order
        first_of = {}
        for _, letters, shape in rows:
            for ch, v in zip(letters, shape):
                first_of.setdefault(ch, v)
        parts = [r"\mathrm{out}:", "("]
        for i, ch in enumerate(out_letters):
            parts += ([r"\times"] if i else []) + [str(first_of[ch])]
        parts += [(",)" if len(out_letters) == 1 else ")") if out_letters else ")"]
        om = MathTex(*parts).next_to(lines, DOWN, buff=0.6, aligned_edge=LEFT)
        om[0].set_color(OUT_COLOR)
        anims = [FadeIn(om[0]), FadeIn(om[1]), FadeIn(om[-1])]
        for i, ch in enumerate(out_letters):
            d = om[2 + 2 * i]
            d.set_color(colour(ch))
            anims.append(TransformFromCopy(size_of[ch][0][0], d, path_arc=-0.4))
            if i:
                anims.append(FadeIn(om[1 + 2 * i]))
        oblock = self.any_block([first_of[ch] for ch in out_letters] or [1], OUT_COLOR)
        oblock.scale(min(1.0, 1.4 / oblock.height)).move_to([3.4, -1.0, 0])
        self.play(*anims, FadeIn(oblock, shift=0.2 * DOWN), run_time=1.4)
        dims = r" \times ".join(str(first_of[ch]) for ch in out_letters) or "()"
        self.caption({
            "dot": r"$(n,) \cdot (n,) \to ()$: a single number.",
            "trace": r"$(n \times n) \to ()$: a single number.",
            "outer": rf"$(n,) \otimes (m,) \to ({dims})$: one cell for every pair, no sum.",
            "einsum": rf"Letters right of \texttt{{->}} survive; letters only on the left are summed: $({dims})$.",
            "bmm": rf"$(b \times n \times k) @ (b \times k \times m) \to ({dims})$.",
        }.get(self.op, rf"The outer sizes survive: the result is $({dims})$."), wait=1.4)
        stage = [m for m in self.mobjects if m not in (self.title, self.rule, self.caption_mob)]
        self.play(*[FadeOut(m) for m in stage], run_time=0.7)

    def body_contract(self):
        self.contract_shape_stage()
        if self.op == "matmul":
            return self.body_matmul()
        row = self.layout(self.build_mats(), allow_stack=True)
        self.show_mats(row)
        n = self.out["size"]
        if self.op == "bmm":
            self.caption(r"Inside batch $0$ it is an ordinary matmul: row times column.", wait=0.3)
            self.explain(0, "full")
            self.explain(1, "fast")
            per = n // self.out["shape"][0]
            self.quick_fill(list(range(per)), r"Batch $0$ done.")
            self.caption(r"Batch $1$ runs the same way, completely independently.", wait=0)
            self.quick_fill(list(range(n)))
        elif self.op == "outer":
            self.caption(r"Every pair $(a_i, b_j)$ multiplies into its own cell.", wait=0.3)
            cols = as2d(self.out["shape"])[1]
            for k in (cols + 1, 2 * cols - 1)[: n]:
                self.explain(min(k, n - 1), "full" if k == cols + 1 else "fast")
            self.quick_fill(list(range(n)), r"A multiplication table --- nothing is summed.")
        elif self.op == "dot":
            self.caption(r"Line the vectors up, multiply pairwise, add.", wait=0.3)
            self.explain(0, "full")
        elif self.op == "einsum":
            j = next(ch for ch in "".join(l for _, l, _ in self.contract_letters()[0]) if ch not in self.contract_letters()[1])
            self.caption(rf"Same as matmul, spelled with letters: for each output cell, ${j}$ runs over every value and the products add.", wait=0.3)
            self.explain(0, "full")
            self.explain(min(n - 1, 3), "fast")
            self.quick_fill(list(range(n)))
        elif self.op in ("inner", "tensordot"):
            k = next(ch for ch in "".join(l for _, l, _ in self.contract_letters()[0]) if ch not in self.contract_letters()[1])
            self.caption(r"Row $i$ of $a$ dotted with row $j$ of $b$: the shared $k$ runs, the products add." if self.op == "inner" else
                         rf"For each output cell, ${k}$ runs over the shared axis and the products add --- here exactly matmul.", wait=0.3)
            self.explain(0, "full")
            self.explain(min(n - 1, 3), "fast")
            self.quick_fill(list(range(n)))
        elif self.op == "trace":
            self.caption(r"Walk down the diagonal and add.", wait=0.3)
            self.explain(0, "full")
        elif self.op == "linear":
            self.caption(r"Row of $x$ times row of $w$ (= column of $w^{\mathsf T}$), then $+\,\beta_o$.", wait=0.3)
            self.explain(0, "full")
            self.explain(min(n - 1, 3), "fast")
            self.quick_fill(list(range(n)), r"The bias $\beta$ is added to every row: broadcast down the rows.")
        if self.op == "trace":
            self.caption(r"The diagonal was summed away: a single number, the sum of the eigenvalues.", wait=1.0)
        else:
            self.caption(r"Shared index summed away; the outer indices survive.", wait=1.0)

    # ---- archetype: sliding windows (WindowScene) -------------------------------------------------

    def window_geometry(self):
        c = self.result["code"]
        x = self.inputs[0]
        spatial = x["shape"][2:]
        if self.op.startswith("conv"):
            ks = self.inputs[1]["shape"][2:]
            stride = int(m.group(1)) if (m := re.search(r"stride=(\d+)", c)) else 1
            pad = int(m.group(1)) if (m := re.search(r"padding=(\d+)", c)) else 0
        else:
            m = re.search(r"pool2d\(x, (\d+), (\d+)\)", c)
            k, stride = int(m.group(1)), int(m.group(2))
            ks, pad = [k] * len(spatial), 0
        outs = [(n + 2 * pad - k) // stride + 1 for n, k in zip(spatial, ks)]
        return spatial, ks, stride, pad, outs

    def window_shape_stage(self):
        spatial, ks, stride, pad, outs = self.window_geometry()
        R = len(spatial)
        names = ["H", "W"] if R == 2 else ["L"]
        eqs = VGroup()
        for a, (n, k, o) in enumerate(zip(spatial, ks, outs)):
            col = AXIS_COLORS[(a + 1) % 3]
            m = MathTex(rf"{names[a]}':\ \Big\lfloor \frac{{{n} + 2\cdot{pad} - {k}}}{{{stride}}} \Big\rfloor + 1 = {o}", color=col)
            eqs.add(m)
        eqs.arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to([-3.6, 1.2, 0])
        # input grid (one row of it for 1-D) with padding border, window at the first position
        H, W = (spatial[0], spatial[1]) if R == 2 else (1, spatial[0])
        kh, kw = (ks[0], ks[1]) if R == 2 else (1, ks[0])
        ph = pad if R == 2 else 0
        cell = min(0.42, 4.6 / (W + 2 * pad), 2.6 / (H + 2 * ph))
        grid = VGroup()
        for r in range(-ph, H + ph):
            for cc in range(-pad, W + pad):
                inside = 0 <= r < H and 0 <= cc < W
                sq = Rectangle(width=cell, height=cell).move_to([cc * cell, -r * cell, 0])
                sq.set_stroke(BLUE if inside else GREY_D, 1.4).set_fill(BLUE if inside else GREY_D, 0.35 if inside else 0.08)
                grid.add(sq)
        grid.move_to([3.2, 0.9, 0])
        origin = grid[0].get_center()

        def win(r0, c0):
            tl = origin + np.array([c0 * cell, -r0 * cell, 0])
            rect = Rectangle(width=kw * cell, height=kh * cell, color=MAROON, stroke_width=4).set_fill(MAROON, 0.2)
            return rect.move_to(tl + np.array([(kw - 1) * cell / 2, -(kh - 1) * cell / 2, 0]))

        self.play(FadeIn(grid), LaggedStart(*[Write(m) for m in eqs], lag_ratio=0.3), run_time=1.8)
        if pad:
            self.caption(rf"Padding adds a border of {pad} (faint cells) on every side.", wait=0.4)
        w0 = win(0, 0)
        self.play(FadeIn(w0), run_time=0.6)
        ticks = VGroup()
        for c0 in range(outs[-1]):
            pos = origin + np.array([(c0 * stride + (kw - 1) / 2) * cell, cell * 0.75, 0])
            ticks.add(Line(pos, pos + 0.18 * UP, color=GOLD, stroke_width=3))
        for i, t_ in enumerate(ticks):
            self.play(w0.animate.become(win(0, i * stride)), FadeIn(t_), run_time=0.45)
        cnt = MathTex(rf"{outs[-1]}\ \text{{positions}}", color=GOLD).scale(0.6).next_to(ticks, UP, buff=0.12)
        self.play(FadeIn(cnt), run_time=0.5)
        n, k, o = spatial[-1], ks[-1], outs[-1]
        expr = rf"{n} + 2\cdot{pad} - {k}" if pad else rf"{n} - {k}"
        expr = rf"({expr})/{stride}" if stride != 1 else expr
        per = "per row" if R == 2 else "along the signal"
        oshape = r" \times ".join(map(str, outs))
        self.caption(rf"${expr} + 1 = {o}$ positions {per} $\to$ out is ${oshape}$.", wait=1.4)
        if self.op.startswith("conv"):
            self.caption(r"$(N, C_{in}, \dots) \star (C_{out}, C_{in}, k, \dots) \to (N, C_{out}, \dots)$: each output channel sums over \emph{all} input channels.",
                         wait=1.6)
        else:
            self.caption(rf"No weights --- just the {'max' if self.op.startswith('max') else 'average'} of each window.", wait=1.2)
        stage = [m for m in self.mobjects if m not in (self.title, self.rule, self.caption_mob)]
        self.play(*[FadeOut(m) for m in stage], run_time=0.7)

    def body_window(self):
        self.window_shape_stage()
        if self.op == "conv2d":
            return self.body_conv2d()
        row = self.layout(self.build_mats())
        self.show_mats(row)
        x = self.mats[self.inputs[0]["id"]]
        n = self.out["size"]

        def window(k):
            cells = [x.entry(f) for o, of, i, f in self.result["edges"] if o == "o0" and of == k and i == self.inputs[0]["id"]]
            return SurroundingRectangle(VGroup(*cells), color=MAROON, buff=0.06, stroke_width=4).set_fill(MAROON, 0.15)

        win = window(0)
        self.play(FadeIn(win), run_time=0.6)
        self.caption({"conv1d": r"Multiply the window by the kernel and add up.",
                      "max_pool2d": r"Keep the largest value in the window.",
                      "avg_pool2d": r"Average the window: add up, divide by $k^2$."}[self.op], wait=0.2)
        if self.op == "max_pool2d":
            srcs = [f for o, of, i, f in self.result["edges"] if o == "o0" and of == 0]
            best = max(srcs, key=lambda f: self.inputs[0]["data"][f])
            self.play(Indicate(x.entry(best), color=YELLOW, scale_factor=1.6), run_time=0.8)
        self.explain(0, "full")
        self.caption(r"Slide the window and repeat.", wait=0)
        for k in range(1, n):
            self.play(win.animate.become(window(k)), run_time=0.8)
            if self.op == "max_pool2d":
                srcs = [f for o, of, i, f in self.result["edges"] if o == "o0" and of == k]
                best = max(srcs, key=lambda f: self.inputs[0]["data"][f])
                self.play(Indicate(x.entry(best), color=YELLOW, scale_factor=1.5), run_time=0.5)
                lift = x.entry(best).copy().set_color(OUT_COLOR)
                self.play(self.fill(k, lift, run_time=0.8))
            else:
                val = self.value_equation(k)
                self.play(FadeIn(val, shift=0.2 * UP), run_time=0.5)
                self.play(self.fill(k, val[2], run_time=0.8))
                self.play(FadeOut(val), run_time=0.3)
        self.play(FadeOut(win), run_time=0.4)
        self.caption(r"One output value per window position.", wait=1.2)

    # ---- archetype: normalization (NormScene) -----------------------------------------------------

    def signed_bars(self, vals, scale, base_y, width=7.0, color=BLUE, fmt=lambda v: f"{v:.2f}"):
        n = len(vals)
        xs = [-width / 2 + width * (i + 0.5) / n for i in range(n)]
        group = VGroup()
        for i, v in enumerate(vals):
            h = max(abs(v) * scale, 0.03)
            bar = Rectangle(width=0.6, height=h).set_fill(color, 0.7).set_stroke(color, 2)
            bar.move_to([xs[i], base_y + (h / 2 if v >= 0 else -h / 2), 0])
            lbl = MathTex(fmt(v).replace("-", "-"), color=WHITE).scale(0.55)
            lbl.next_to(bar, UP if v >= 0 else DOWN, buff=0.06)
            group.add(VGroup(bar, lbl))
        return group

    def body_norm(self):
        x_t = self.inputs[0]
        rows, cols = as2d(x_t["shape"])
        # shape stage: same shape, one bracket per normalized row
        txt = VGroup(MathTex("x:", color=BLUE), self.shape_text(x_t["shape"]), MathTex(r"\longrightarrow"), MathTex(r"\mathrm{out}:", color=OUT_COLOR),
                     self.shape_text(self.out["shape"])).arrange(RIGHT, buff=0.25).move_to([0, 1.6, 0])
        blk = self.shape_block(x_t["shape"], None, BLUE, cell=0.45, out_rank=len(x_t["shape"])).move_to([0, -0.3, 0])
        self.play(FadeIn(txt), FadeIn(blk), run_time=1.2)
        self.caption(rf"Same shape in, same shape out: $({', '.join(map(str, x_t['shape']))})$.", wait=0.6)
        grid = blk[0]
        brs = VGroup(*[SurroundingRectangle(VGroup(*grid[r * cols:(r + 1) * cols]), color=GOLD, buff=0.06, stroke_width=3) for r in range(rows)])
        self.play(LaggedStart(*[Create(b_) for b_ in brs], lag_ratio=0.3), run_time=1.0)
        self.caption(r"Each row is handled on its own --- afterwards every row sums to $1$." if self.op == "softmax"
                     else r"Each row is normalized on its own --- afterwards every row has mean $0$, std $1$.", wait=1.4)
        stage = [m for m in self.mobjects if m not in (self.title, self.rule, self.caption_mob)]
        self.play(*[FadeOut(m) for m in stage], run_time=0.6)

        x, out = self.build_mats()
        arrow = MathTex(r"\longrightarrow", font_size=48)
        row = self.layout([x, arrow, out])
        row.scale(min(1.0, 2.3 / row.height)).move_to([0, 1.25, 0])
        self.show_mats(row)
        vals = x_t["data"][:cols]
        base = EQ_Y - 0.4 if self.op == "softmax" else EQ_Y + 0.4  # layer_norm has negative bars below its baseline
        on, off = self.highlight(0)
        self.play(*on, run_time=0.5)
        if self.op == "softmax":
            self.norm_softmax(x, vals, base)
        else:
            self.norm_layer(x, vals, base)
        self.play(*off(), run_time=0.4)
        if rows > 1:
            self.caption(r"The other rows: same steps.", wait=0)
            for k in range(cols, self.out["size"]):
                t = self.mats["o0"].entry(k).copy().set_opacity(1).set_color(OUT_COLOR)
                self.filled[k] = t
            self.play(LaggedStart(*[AnimationGroup(FadeOut(self.mats["o0"].placeholders[k]), FadeIn(self.filled[k], scale=1.4))
                                    for k in range(cols, self.out["size"])], lag_ratio=0.12), run_time=1.8)
        self.caption(r"Each row of the output sums to $1$." if self.op == "softmax" else
                     r"Each row now has mean $0$ and std $1$ (no learned scale/shift here).", wait=1.4)

    def norm_softmax(self, x, vals, base):
        import math as _m
        ex = [_m.exp(v) for v in vals]
        tot = sum(ex)
        p = [e / tot for e in ex]
        sc = 1.2 / max(max(abs(v) for v in vals), 1)
        bars = self.signed_bars(vals, sc, base)
        self.caption(r"Row $0$ as bars.", wait=0)
        self.play(LaggedStart(*[TransformFromCopy(x.entry(i), b_[1]) for i, b_ in enumerate(bars)], lag_ratio=0.1),
                  LaggedStart(*[GrowFromEdge(b_[0], DOWN) for b_ in bars], lag_ratio=0.1), run_time=1.4)
        self.caption(r"Step 1: exponentiate --- every bar becomes $e^{x}$ (always positive).", wait=0.2)
        e_bars = self.signed_bars(ex, 1.3 / max(ex), base)
        self.play(*[Transform(a, b_) for a, b_ in zip(bars, e_bars)], run_time=1.6)
        self.wait(0.5)
        self.caption(r"Step 2: add them up.", wait=0.2)
        sig = MathTex(r"\Sigma = " + f"{tot:.2f}", color=GOLD).scale(0.8).move_to([5.0, base + 0.8, 0])
        flying = [b_[1].copy() for b_ in bars]
        self.play(*[m.animate.move_to(sig).set_opacity(0) for m in flying], FadeIn(sig, rate_func=LATE), run_time=1.2)
        self.remove(*flying)
        self.caption(r"Step 3: divide each by $\Sigma$ --- the bars now share out exactly $1$.", wait=0.2)
        p_bars = self.signed_bars(p, 1.3 / max(p), base)
        self.play(*[Transform(a, b_) for a, b_ in zip(bars, p_bars)], Indicate(sig, color=GOLD), run_time=1.6)
        # stack them into one unit column
        col_h = 2.0
        stack, y = VGroup(), base
        palette = [BLUE, TEAL, PURPLE, ORANGE, GREEN, RED]
        for i, v in enumerate(p):
            r_ = Rectangle(width=0.45, height=v * col_h).set_fill(palette[i % len(palette)], 0.75).set_stroke(WHITE, 1)
            r_.move_to([5.0, y + v * col_h / 2, 0])
            y += v * col_h
            stack.add(r_)
        check = MathTex(r"\textstyle\sum = 1.00", color=GOLD).scale(0.6).next_to(stack, LEFT, buff=0.15)
        self.play(FadeOut(sig), *[TransformFromCopy(b_[0], s_) for b_, s_ in zip(bars, stack)], run_time=1.4)
        self.play(FadeIn(check), run_time=0.5)
        self.wait(0.6)
        self.play(*[self.fill(i, b_[1], run_time=1.0) for i, b_ in enumerate(bars)], run_time=1.2)
        self.play(FadeOut(VGroup(bars, stack, check)), run_time=0.5)

    def norm_layer(self, x, vals, base):
        n = len(vals)
        mu = sum(vals) / n
        dev = [v - mu for v in vals]
        var = sum(d * d for d in dev) / n
        sd = (var + 1e-5) ** 0.5
        z = [d / sd for d in dev]
        sc = 1.1 / max(max(abs(v) for v in vals), 1)
        bars = self.signed_bars(vals, sc, base, fmt=lambda v: num_tex(v))
        self.caption(r"Row $0$ as bars.", wait=0)
        self.play(LaggedStart(*[TransformFromCopy(x.entry(i), b_[1]) for i, b_ in enumerate(bars)], lag_ratio=0.1),
                  LaggedStart(*[GrowFromEdge(b_[0], DOWN) for b_ in bars], lag_ratio=0.1), run_time=1.4)
        self.caption(rf"Step 1: the mean $\mu = {num_tex(sum(vals))} / {n} = {num_tex(mu)}$.", wait=0.2)
        mline = DashedLine([-4, base + mu * sc, 0], [4, base + mu * sc, 0], color=GOLD, stroke_width=3)
        mlab = MathTex(r"\mu", color=GOLD).scale(0.7).next_to(mline, RIGHT, buff=0.1)
        self.play(Create(mline), FadeIn(mlab), run_time=1.0)
        self.caption(r"Step 2: subtract it --- the bars re-centre around $0$.", wait=0.2)
        d_bars = self.signed_bars(dev, sc, base, fmt=lambda v: num_tex(v))
        self.play(*[Transform(a, b_) for a, b_ in zip(bars, d_bars)], mline.animate.move_to([0, base, 0]), mlab.animate.shift(-mu * sc * UP),
                  run_time=1.6)
        self.caption(rf"Step 3: the spread $\sigma = \sqrt{{\mathrm{{var}} + \varepsilon}} = \sqrt{{{var:.2f}}} \approx {sd:.2f}$ "
                     r"(population variance: divide by $n$).", wait=0.6)
        self.caption(r"Step 4: divide by $\sigma$ --- unit spread.", wait=0.2)
        zsc = 0.75
        z_bars = self.signed_bars(z, zsc, base)
        guides = VGroup(*[DashedLine([-4, base + s_ * zsc, 0], [4, base + s_ * zsc, 0], color=GREY_B, stroke_width=2) for s_ in (1, -1)])
        glab = VGroup(*[MathTex(t_, color=GREY_B).scale(0.5).next_to(g, RIGHT, buff=0.1) for t_, g in zip(("+1", "-1"), guides)])
        self.play(*[Transform(a, b_) for a, b_ in zip(bars, z_bars)], FadeIn(guides), FadeIn(glab), run_time=1.6)
        self.wait(0.6)
        self.play(*[self.fill(i, b_[1], run_time=1.0) for i, b_ in enumerate(bars)], run_time=1.2)
        self.play(FadeOut(VGroup(bars, guides, glab, mline, mlab)), run_time=0.5)

    # ---- archetype: creation (CreateScene) --------------------------------------------------------

    def body_create(self):
        c = self.result["code"]
        args = re.search(r"\((.*)\)", c).group(1)
        out_t = self.out
        names = {"arange": ["start", "end", "step"], "linspace": ["start", "end", "steps"], "eye": ["n"]}[self.op]
        vals = [v.strip() for v in args.split(",")]
        if self.np:  # NumPy's own argument names and values
            names = {"arange": ["start", "stop", "step"], "linspace": ["start", "stop", "num"], "eye": ["N"]}[self.op]
            vals = [str(self.kw[nm_]) for nm_ in names]
        box_txt = MathTex(r",\ ".join(rf"\mathrm{{{nm}}}={v}" for nm, v in zip(names, vals)), font_size=34)
        box = VGroup(SurroundingRectangle(box_txt, color=GREY_B, buff=0.2), box_txt).move_to([-4.0, 1.4, 0])
        arr = VGroup(Arrow(LEFT, RIGHT, color=GREY_B), Tex(r"\texttt{" + self.nm(self.op) + "}", font_size=28)).arrange(DOWN, buff=0.1)
        arr.next_to(box, RIGHT, buff=0.4)
        oshape = VGroup(MathTex(r"\mathrm{out}:", color=OUT_COLOR), self.shape_text(out_t["shape"])).arrange(RIGHT, buff=0.2)
        oshape.next_to(arr, RIGHT, buff=0.4).align_to(box, DOWN).shift(0.05 * UP)
        oblock = self.any_block(out_t["shape"], OUT_COLOR)
        oblock.scale(min(1.0, 4.5 / oblock.width, 1.8 / oblock.height)).next_to(oshape, DOWN, buff=0.6)
        self.play(FadeIn(box), run_time=0.8)
        self.caption(rf"No input {self.TENSOR} --- only arguments.", wait=0.4)
        self.play(GrowArrow(arr[0]), FadeIn(arr[1]), FadeIn(oshape), FadeIn(oblock), run_time=1.4)
        f = [float(v) for v in vals]
        if self.op == "arange":
            n = out_t["size"]
            self.caption(rf"$\lceil ({vals[1]} - {vals[0]}) / {vals[2]} \rceil = {n}$ values --- \texttt{{{names[1]}}} is \emph{{excluded}}.", wait=1.6)
        elif self.op == "linspace":
            self.caption(rf"Exactly \texttt{{{names[2]}}} $= {vals[2]}$ values, both ends included.", wait=1.6)
        else:
            self.caption(rf"An ${vals[0]} \times {vals[0]}$ matrix.", wait=1.2)
        stage = [m for m in self.mobjects if m not in (self.title, self.rule, self.caption_mob)]
        self.play(*[FadeOut(m) for m in stage], run_time=0.6)

        out = TensorMatrix(out_t, OUT_COLOR, placeholder=True)
        self.mats["o0"] = out
        if self.op == "eye":
            out.scale(min(1.0, 3.2 / out.height)).move_to([0, 0.4, 0])
            self.play(FadeIn(out), run_time=0.8)
            nn = int(f[0])
            self.caption(r"Start from zeros everywhere \dots", wait=0)
            zeros = []
            for k in range(out_t["size"]):
                z = MathTex("0", color=GREY_B).match_height(out.entry(k)).move_to(out.entry(k))
                zeros.append(z)
            self.play(*[FadeOut(p_) for p_ in out.placeholders], LaggedStart(*[FadeIn(z) for z in zeros], lag_ratio=0.03), run_time=1.2)
            self.caption(r"\dots then $\mathrm{out}[i, j] = 1$ where $i = j$: the diagonal lights up.", wait=0)
            for i in range(nn):
                k = i * nn + i
                one = out.entry(k).copy().set_opacity(1).set_color(OUT_COLOR)
                self.play(ReplacementTransform(zeros[k], one), Indicate(one, color=YELLOW, scale_factor=1.4), run_time=0.6)
            self.caption(rf"\texttt{{{self.nm('eye')}}} is the identity: $A \, I = A$ for any matrix $A$.", wait=1.6)
            return
        out.scale(min(1.0, 12.0 / out.width)).move_to([0, -1.6, 0])
        lo, hi = f[0], f[1]
        step = f[2] if self.op == "arange" else (hi - lo) / (f[2] - 1)
        nl = NumberLine(x_range=[lo, hi, step], length=10, include_numbers=True, font_size=28, color=GREY_B).move_to([0, 0.9, 0])
        self.play(Create(nl), FadeIn(out), run_time=1.4)
        if self.op == "arange":
            end = Circle(radius=0.1, color=RED, stroke_width=3).move_to(nl.n2p(hi))
            self.play(Create(end), run_time=0.4)
            self.caption(rf"Hop from \texttt{{start}} by \texttt{{step}}; the open circle at \texttt{{{names[1]}}} is never reached.", wait=0.2)
        else:
            gap = Brace(Line(nl.n2p(lo), nl.n2p(lo + step)), UP, buff=0.35)
            gl = MathTex(rf"\tfrac{{{num_tex(hi)} - {num_tex(lo)}}}{{{int(f[2])} - 1}} = {num_tex(step)}", color=GOLD).scale(0.6).next_to(gap, UP, buff=0.08)
            self.play(FadeIn(gap), FadeIn(gl), run_time=0.8)
            self.caption(rf"Evenly spaced points; the first and last land exactly on \texttt{{start}} and \texttt{{{names[1]}}}.", wait=0.2)
        dot = Dot(nl.n2p(lo), color=YELLOW, radius=0.1)
        self.play(FadeIn(dot, scale=0.5), run_time=0.4)
        txts = entry_texts(out_t)
        for k, v in enumerate(out_t["data"]):
            if k:
                self.play(dot.animate(path_arc=-PI / 2).move_to(nl.n2p(float(v))), run_time=0.45)
            mark = Dot(nl.n2p(float(v)), color=OUT_COLOR, radius=0.06)
            lab = MathTex(txts[k], color=OUT_COLOR).scale(0.7).next_to(dot, UP, buff=0.15)
            self.add(mark)
            self.play(FadeIn(lab, shift=0.1 * UP), run_time=0.25)
            self.play(self.fill(k, lab, run_time=0.6))
        self.caption(rf"{out_t['size']} values, written into \texttt{{out}} in order.", wait=1.4)

    # ---- NumPy: arrays filled from a shape (zeros, ones, full and their *_like forms) -----------------

    def body_fill(self):
        out_t = self.out
        like = self.name.endswith("_like")
        kind = self.name.removesuffix("_like")
        value = entry_texts(out_t)[0] if out_t["size"] else "0"
        shape = "(" + ", ".join(map(str, out_t["shape"])) + ("," if len(out_t["shape"]) == 1 else "") + ")"
        out = TensorMatrix(out_t, OUT_COLOR, placeholder=True)
        self.mats["o0"] = out
        if like:
            x = TensorMatrix(self.inputs[0], self.colors[self.inputs[0]["id"]])
            self.mats[self.inputs[0]["id"]] = x
            row = self.layout([x, MathTex(r"\longrightarrow", font_size=48), out])
            self.show_mats(row)
            self.caption(r"Only $x$'s \emph{shape} (and dtype) is read \dots", wait=0.2)
            self.play(Indicate(x.shape_label, color=GOLD, scale_factor=1.6), TransformFromCopy(x.shape_label, out.shape_label), run_time=1.2)
            self.caption(r"\dots its values are ignored.", wait=0.2)
            self.play(*[e.animate.set_opacity(0.25) for e in x.entries], run_time=0.8)
        else:
            args = rf"\mathrm{{shape}}={shape}" + (rf",\ \mathrm{{fill\_value}}={num_tex(self.kw['fill_value'])}" if kind == "full" else "")
            box_txt = MathTex(args, font_size=34)
            box = VGroup(SurroundingRectangle(box_txt, color=GREY_B, buff=0.2), box_txt)
            row = self.layout([box, MathTex(r"\longrightarrow", font_size=48), out])
            self.play(FadeIn(box), run_time=0.8)
            self.caption(r"No input array --- just a shape" + (" and a value." if kind == "full" else "."), wait=0.4)
            self.play(FadeIn(row[1]), FadeIn(out), run_time=1.0)
        self.caption(rf"Every cell gets the same value: ${value}$.", wait=0)
        anims = []
        for k in range(out_t["size"]):
            t = out.entry(k).copy().set_opacity(1).set_color(OUT_COLOR)
            self.filled[k] = t
            anims.append(AnimationGroup(FadeOut(out.placeholders[k]), FadeIn(t, scale=1.6)))
        self.play(LaggedStart(*anims, lag_ratio=0.08), run_time=min(2.4, 0.8 + 0.15 * len(anims)))
        self.wait(0.6)
        if like:
            v = ", v" if kind == "full" else ""
            self.caption(rf"\texttt{{np.{tex_escape(self.name)}(x{v})}} is \texttt{{np.{kind}(x.shape{v}, dtype=x.dtype)}}.", wait=1.6)
        elif kind == "full":
            self.caption(r"The dtype follows \texttt{fill\_value}: \texttt{7.0} gives float64, \texttt{7} would give int64.", wait=1.6)
        else:
            self.caption(rf"\texttt{{np.{kind}}} gives float64 by default; pass \texttt{{dtype=}} for anything else.", wait=1.6)

    # ---- NumPy: whole-matrix results (inv, det) --------------------------------------------------------

    def body_whole(self):
        """No per-element formula: every output entry depends on all of x. Show input, output, and a check."""
        x_t = self.inputs[0]
        x, out = self.build_mats()
        arrow = MathTex(r"\longrightarrow", font_size=48)
        row = self.layout([x, arrow, out])
        row.scale(min(1.0, 2.6 / row.height)).move_to([0, 0.9, 0])
        self.show_mats(row)
        if self.note:
            self.caption(self.md(self.note), wait=1.2)
        self.caption(r"There is no per-entry formula: every output entry depends on \emph{all} of $x$.", wait=0.4)
        n = int(x_t["shape"][0])
        t = entry_texts(x_t)
        if self.name == "det" and n == 2:
            lhs = r"\det x"
            stages = [[lhs, "=", t[0], r"\cdot", t[3], "-", t[1], r"\cdot", t[2]],
                      [lhs, "=", num_tex(float(x_t["data"][0]) * float(x_t["data"][3])), "-", num_tex(float(x_t["data"][1]) * float(x_t["data"][2]))],
                      [lhs, "=", entry_texts(self.out)[0]]]
            flies = {0: {2: x.entry(0), 4: x.entry(3), 6: x.entry(1), 8: x.entry(2)}}
            colors = [{2: BLUE, 4: BLUE, 6: BLUE, 8: BLUE}, {}, {2: OUT_COLOR}]
            self.caption(r"For a $2 \times 2$ matrix: $\det = ad - bc$.", wait=0.2)
            cur = self.chain(stages, colors=colors, flies=flies)
            self.land(0, cur)
            self.caption(r"$\det \ne 0$, so $x$ is invertible; the unit square's area is scaled by $\det x$.", wait=1.4)
            return
        self.quick_fill(list(range(self.out["size"])), r"NumPy solves for the whole result at once (LAPACK).")
        if self.name == "inv":
            prod = np.array(x_t["data"], dtype=float).reshape(n, n) @ np.array(self.out["data"], dtype=float).reshape(n, n)
            ident = r"\begin{bmatrix}" + r"\\".join("&".join(num_tex(round(float(v), 6) + 0.0) for v in r_) for r_ in prod) + r"\end{bmatrix}"
            check = MathTex(r"x \;@\; \mathrm{out}", "=", ident, font_size=EQ_FONT).move_to([0, EQ_Y, 0])
            check[0].set_color(BLUE)
            check[2].set_color(OUT_COLOR)
            self.caption(r"Check: multiplying back gives the identity.", wait=0)
            self.play(Write(check), run_time=1.4)
            self.wait(1.0)
            self.play(FadeOut(check), run_time=0.5)
            self.caption(r"If $\det x = 0$ there is no inverse: NumPy raises \texttt{LinAlgError}.", wait=1.4)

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


def snap_tiny(result: dict) -> dict:
    """Float noise such as sin(pi) = 1.2e-16 prints as 0 (exact -0.0, e.g. np.round(-0.5), is kept)."""
    for t in result["tensors"]:
        if t["dtypeKind"] == "float":
            t["data"] = [0.0 if isinstance(v, float) and 0 < abs(v) < 1e-12 else v for v in t["data"]]
    return result


def prepare(op: str, lib: str = "torch") -> tuple[dict, str, str, dict]:
    """(result, note, summary, kw): the run a video is built from, set up exactly as the videos do."""
    backend = get_backends()[lib]
    if op not in backend.ops:
        raise SystemExit(f"unknown {lib} op '{op}'")
    inputs, params, note, summary = load_setup(op, lib)
    source = "lesson" if (inputs or params) else "default"
    if lib == "torch":
        # A lesson's example wins (the video then matches the Learn tab) unless the op is listed in
        # FAMILY_FORCE because its lesson example is poor for the visual.
        if op in FAMILY_SETUPS and (source == "default" or op in FAMILY_FORCE):
            inputs, params = FAMILY_SETUPS[op].get("inputs", {}), FAMILY_SETUPS[op].get("params", {})
            source = "family" + (" (forced over lesson)" if op in FAMILY_FORCE and source == "lesson" else "")
    elif op in NUMPY_FORCE:
        inputs, params = NUMPY_FORCE[op].get("inputs", {}), NUMPY_FORCE[op].get("params", {})
        source = "numpy family (forced over lesson)"
    print(f"  setup: {source}" + (f", scene: {archetype(op, lib)}" if lib != "torch" else ""), flush=True)
    result = backend.run(op, inputs, params, 0)
    spec = backend.ops[op]
    kw = {p.name: p.coerce(params.get(p.name, p.default)) for p in spec.params}  # exactly what the call received
    if lib == "numpy":
        result = snap_tiny(result)
    return result, note, summary, kw


def render(op: str, quality: str, lib: str = "torch") -> Path:
    result, note, summary, kw = prepare(op, lib)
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
            scene = OpVideo(op, result, note, summary, lib=lib, kw=kw)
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
    ap.add_argument("--backend", choices=["torch", "numpy", "pandas"], default="torch", help="which library's ops to render")
    ap.add_argument("--all-pilot", action="store_true", help=f"render {', '.join(PILOT)} (torch)")
    ap.add_argument("--all", action="store_true", help="render every op of the backend")
    ap.add_argument("--quality", choices=["low", "high"], default="high")
    ap.add_argument("--out-dir", type=Path, help="write here instead of the frontend (previews)")
    ap.add_argument("--manifest-only", action="store_true", help="just rescan and rewrite index.json")
    args = ap.parse_args()
    OUT_DIR = args.out_dir or VIDEO_ROOT / args.backend
    if args.manifest_only:
        print(f"  -> {write_manifest()}")
        return
    every = list(get_backends()[args.backend].ops) if args.all else []
    ops = list(dict.fromkeys(args.ops + (PILOT if args.all_pilot else []) + every))
    if not ops:
        ap.error("give op names, --all or --all-pilot")
    for op in ops:
        print(f"rendering {args.backend} {op} …", flush=True)
        print(f"  -> {render(op, args.quality, args.backend)}", flush=True)
    print(f"  -> {write_manifest()}", flush=True)


if __name__ == "__main__":
    main()
