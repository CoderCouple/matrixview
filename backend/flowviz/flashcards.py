"""Flash cards: a short deck per op, generated from data the app already has.

Every card is derived from something that is itself tested — the lesson, the
Syntax tab's executed examples, the library's own docstrings, or (for twin
cards) both libraries actually run on the same inputs — so the answers can't
drift from what the code really does.

Kinds:
  concept  what does the op do?                  (lesson summary / docstring)
  shape    code -> output shape                  (back shows a shape diagram)
  output   code -> exactly what it prints
  rule     the shape rule                        (lesson)
  param    what does this argument do, default?  (docstring + signature)
  twin     the same call in the other library    (verified by running both)
  gotchas  the traps to remember                 (lesson pitfalls)
  insight  handwritten cards from the lesson YAML
"""

from __future__ import annotations

import inspect
import re
from functools import lru_cache
from typing import Any

import numpy as np

from .core import Backend, OpError, OpSpec, make_input, render_code
from .lessons import load_lessons
from .syntax import examples, parse_docstring

MAX_OUTPUT_CHARS = 90  # printed outputs longer than this make poor cards
SKIP_PARAMS = {"dtype", "out", "where", "initial", "like", "order", "casting", "subok", "signature", "extobj"}

# NumPy keyword -> PyTorch keyword (and input names) for twin cards.
NP_TO_TORCH = {
    "axis": "dim", "keepdims": "keepdim", "axis1": "dim0", "axis2": "dim1", "k": "diagonal", "shift": "shifts",
    "a_min": "min", "a_max": "max", "p": "exponent", "num": "steps", "stop": "end", "N": "n", "shape": "size",
    "reps": "repeats", "sections": "chunks", "subscripts": "equation", "axes": "dims", "pad_width": "pad",
    "indices": "index",
}


def _strip(code: str) -> list[str]:
    """Example code without imports, blank lines and prints."""
    return [ln for ln in code.splitlines() if ln.strip() and not ln.startswith(("import ", "from ", "print("))]


def _shape(sh: list[int]) -> str:
    return "(" + ", ".join(map(str, sh)) + ("," if len(sh) == 1 else "") + ")"


def _first_sentences(text: str, n: int = 2) -> str:
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z`])", text.strip())
    return " ".join(parts[:n])


def _call(backend: Backend, spec: OpSpec) -> str:
    if backend.name == "mpl":  # how the call is written in code: ax.bar, plt.subplots, df.plot, fig.colorbar
        qual = backend.api_ref(spec.name)[1]
        for long, short in (("matplotlib.axes.Axes.", "ax."), ("matplotlib.pyplot.", "plt."), ("matplotlib.figure.Figure.", "fig."),
                            ("pandas.DataFrame.", "df."), ("pandas.Series.", "s."), ("matplotlib.", "")):
            if qual.startswith(long):
                return short + qual[len(long):]
        return qual
    return f"{backend.code_prefix}.{spec.name}" if backend.name == "numpy" else backend.api_ref(spec.name)[1].replace("torch.nn.functional", "F")


def _twin_card(backend: Backend, other: Backend, spec: OpSpec, ex: dict) -> dict | None:
    """The example's call rewritten for the twin library — only if both give the same numbers."""
    twin = other.ops.get(spec.twin or "")
    if twin is None:
        return None
    rename = NP_TO_TORCH if backend.name == "numpy" else {v: k for k, v in NP_TO_TORCH.items()}
    setup = ex["setup"]
    try:
        arrays = [make_input(a, setup["inputs"].get(a.name, {}), i) for i, a in enumerate(spec.inputs)]
        kwargs = {p.name: p.coerce(setup["params"].get(p.name, p.default)) for p in spec.params}
        mine = backend._forward(spec, arrays, kwargs, 0)

        names = {p.name for p in twin.params}
        tkw = {(k if k in names else rename.get(k, k)): v for k, v in kwargs.items()}
        if set(tkw) - names:  # an argument with no counterpart: not a clean translation
            return None
        tkw = {p.name: p.coerce(tkw.get(p.name, p.default)) for p in twin.params}
        tarrays = [a.astype(np.dtype(other.default_float)) if a.dtype.kind == "f" else a for a in arrays]
        theirs = other._forward(twin, tarrays, tkw, 0)
    except (OpError, TypeError, ValueError, KeyError):
        return None
    if len(mine) != len(theirs) or not all(
        m.arr.shape == t.arr.shape and np.allclose(m.arr.astype(float), t.arr.astype(float), rtol=1e-4, atol=1e-5)
        for m, t in zip(mine, theirs)
    ):
        return None
    target = "out" if len(mine) == 1 else ", ".join(o.name for o in mine)
    here, there = f"{target} = {render_code(spec, kwargs)}", f"{target} = {render_code(twin, tkw)}"
    if here.replace("np.", "").replace("torch.", "") == there.replace("np.", "").replace("torch.", ""):
        diff = "Same name, same arguments — only the module changes."
    else:
        diff = "Same result — check the function and argument names that changed."
    lib = "PyTorch" if other.name == "torch" else "NumPy"
    return {
        "kind": "twin",
        "front": f"Write this in **{lib}**:",
        "frontCode": here,
        "back": diff,
        "backCode": there,
    }


def _param_default(fn: Any, name: str) -> str | None:
    try:
        d = inspect.signature(fn).parameters[name].default
    except (TypeError, ValueError, KeyError):
        return None
    if d is inspect.Parameter.empty:
        return "required"
    if repr(d) == "<no value>":
        return None
    return f"`{d!r}`"


def generate(backend: Backend, other: Backend | None, spec: OpSpec, lesson: Any | None) -> list[dict]:
    call = _call(backend, spec)
    fn, qualname = backend.api_ref(spec.name)
    doc = parse_docstring(fn, qualname) if fn is not None else {"summary": "", "params": []}
    exs = examples(backend, spec, lesson)
    cards: list[dict] = []

    summary = lesson.summary if lesson else doc["summary"]
    if summary:
        cards.append({"kind": "concept", "front": f"What does `{call}` do?", "back": summary})

    # Shape cards: examples with distinct output shapes.
    seen_shapes: set[str] = set()
    for ex in exs:
        outs = ex["shapes"]["out"]
        key = repr(ex["shapes"])
        if key in seen_shapes or len(seen_shapes) == 2:
            continue
        seen_shapes.add(key)
        lines = _strip(ex["code"])
        names = [ln.split(" = ")[0] for ln in lines[:-1]]
        given = ", ".join(f"`{n}`: {_shape(s)}" for n, s in zip(names, ex["shapes"]["in"]))
        answer = " and ".join(f"`{_shape(s)}`" for s in outs)
        if backend.name == "mpl":  # a figure: what gets drawn (marks, axes, pixels), not an array shape
            cards.append({
                "kind": "shape",
                "front": "What does this **draw**?",
                "frontCode": "\n".join(lines),
                "back": ex["output"] + (f" — {ex['note']}" if ex["note"] else ""),
                "setup": ex["setup"],
            })
            continue
        cards.append({
            "kind": "shape",
            "front": "What is the **shape** of the result?",
            "frontCode": "\n".join(lines),
            "back": (f"{given} → {answer}" if given else answer) + (f" — {ex['note']}" if ex["note"] else ""),
            "setup": ex["setup"],
        })

    # Output card: the shortest printed result.
    printable = [ex for ex in exs if len(ex["output"]) <= MAX_OUTPUT_CHARS and backend.name != "mpl"]  # figures don't print
    if printable:
        ex = min(printable, key=lambda e: len(e["output"]))
        cards.append({
            "kind": "output",
            "front": "What does this **print**?",
            "frontCode": "\n".join(_strip(ex["code"]) + [f"print({o})" for o in _print_targets(ex["code"])]),
            "back": ex["note"] or "",
            "backCode": ex["output"],
        })

    if lesson and lesson.shape_rule:
        cards.append({"kind": "rule", "front": f"What is the **shape rule** of `{call}`?", "back": lesson.shape_rule})

    # Param cards: the op's own arguments, explained by the library docstring.
    docs = {p["name"]: p for p in doc["params"]}
    n_param = 0
    for p in spec.params:
        d = docs.get(p.name)
        if d is None or p.name in SKIP_PARAMS or not d["desc"] or n_param == 2:
            continue
        default = _param_default(fn, p.name) if fn is not None else None
        cards.append({
            "kind": "param",
            "front": f"In `{call}`, what does **`{p.name}`** do?" + (" What's its default?" if default else ""),
            "back": _first_sentences(d["desc"]) + (f"\n\n**Default:** {default}" if default else ""),
        })
        n_param += 1

    if other is not None and spec.twin and exs:
        for ex in exs:
            card = _twin_card(backend, other, spec, ex)
            if card:
                cards.append(card)
                break

    if lesson and lesson.pitfalls:
        cards.append({
            "kind": "gotchas",
            "front": f"Name the **gotchas** of `{call}` ({min(len(lesson.pitfalls), 4)}).",
            "back": "\n".join(f"- {p}" for p in lesson.pitfalls[:4]),
        })

    for c in getattr(lesson, "cards", None) or []:
        cards.append({"kind": "insight", **c.model_dump(exclude_none=True)})

    for i, c in enumerate(cards):
        c["id"] = f"{c['kind']}-{i}"
    return cards


def _print_targets(code: str) -> list[str]:
    return re.findall(r"^print\((\w+)\)$", code, flags=re.M)


@lru_cache(maxsize=512)
def _cached(backend_name: str, op: str, lesson_key: int) -> tuple[dict, ...]:
    from .backends import get_backends

    backends = get_backends()
    backend = backends[backend_name]
    other = next((b for n, b in backends.items() if n != backend_name and n in ("torch", "numpy")), None)
    lesson = load_lessons(backend_name).get(op)
    return tuple(generate(backend, other, backend.ops[op], lesson))


def flashcards(backend: Backend, op: str) -> list[dict]:
    lesson = load_lessons(backend.name).get(op)
    return [dict(c) for c in _cached(backend.name, op, id(lesson))]
