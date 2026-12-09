"""Syntax tab: the real signature/parameters of an op plus runnable examples.

Signatures and parameter docs are parsed from the installed library's own
docstrings (what `help()` shows), so they always match the running version.
Examples are generated as plain Python and paired with the library's actual
printed output; tests exec every example and check the output matches.
"""

from __future__ import annotations

import inspect
import re
from typing import Any

import numpy as np

from .core import Backend, OpError, OpSpec, make_input, render_code

SIG_RE = re.compile(r"^(?:\.\. function:: )?([\w.]+)\((.*)\)\s*(?:->\s*(.+))?$")
SECTION_RE = re.compile(r"^(\s*)(Args|Arguments|Keyword args|Keyword arguments|Parameters):\s*$")
PARAM_RE = re.compile(r"^(\*{0,2}\w+)(?:\s*\(([^)]*)\))?\s*:\s*(.*)$")
MAX_EXAMPLES = 4


def clean_rst(text: str) -> str:
    """reST roles -> markdown/KaTeX the UI renders."""
    text = re.sub(r":math:`([^`]*)`", lambda m: f"${m.group(1)}$", text)
    text = re.sub(r":ref:`([^`<]*?)\s*<[^`]*>`", r"\1", text)
    text = re.sub(r":(?:attr|class|meth|func|mod|ref|doc|data):`~?([^`]*)`", lambda m: f"`{m.group(1).split('.')[-1]}`", text)
    text = re.sub(r"``([^`]*)``", r"`\1`", text)
    return re.sub(r"[ \t]+", " ", text).strip()


def parse_docstring(fn: Any, name: str) -> dict:
    doc = inspect.cleandoc(fn.__doc__ or "")
    lines = doc.splitlines()

    signatures = []
    for line in lines:
        m = SIG_RE.match(line.strip())
        if m and m.group(1).split(".")[-1] == name.split(".")[-1]:
            sig = f"{m.group(1)}({m.group(2)})" + (f" → {m.group(3).strip()}" if m.group(3) else "")
            if sig not in signatures:
                signatures.append(sig)
    if not signatures:
        try:
            signatures.append(f"{name.split('.')[-1]}{inspect.signature(fn)}")
        except (TypeError, ValueError):
            pass

    # Summary: first paragraph that isn't a signature.
    summary, para = "", []
    for line in lines:
        if SIG_RE.match(line.strip()):
            continue
        if line.strip():
            para.append(line.strip())
        elif para:
            break
    summary = clean_rst(" ".join(para))

    params: dict[str, dict] = {}
    i = 0
    while i < len(lines):
        sec = SECTION_RE.match(lines[i])
        if not sec:
            i += 1
            continue
        keyword = sec.group(2).lower().startswith("keyword")
        base = len(sec.group(1))
        i += 1
        current: dict | None = None
        item_indent: int | None = None
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                i += 1
                continue
            indent = len(line) - len(line.lstrip())
            if indent <= base:
                break
            if item_indent is None:
                item_indent = indent
            m = PARAM_RE.match(line.strip()) if indent == item_indent else None
            if m:
                pname = m.group(1)
                current = params.setdefault(
                    pname, {"name": pname, "type": clean_rst(m.group(2) or ""), "desc": "", "keyword": keyword}
                )
                if not current["desc"]:
                    current["desc"] = m.group(3).strip()
                else:
                    current = None  # repeated in an overload: keep the first description
            elif current is not None:
                current["desc"] += " " + line.strip()
            i += 1
    if not params:
        params = parse_numpydoc_params(lines)
    for p in params.values():
        p["desc"] = clean_rst(p["desc"])

    # Undocumented params: fall back to the names in the first signature.
    if not params and signatures:
        arglist = signatures[0].split("(", 1)[1].rsplit(")", 1)[0]
        keyword = False
        for raw in arglist.split(","):
            raw = raw.strip()
            if raw in ("*", "/") or not raw:
                keyword = keyword or raw == "*"
                continue
            pname, _, default = raw.partition("=")
            params[pname] = {"name": pname.strip(), "type": "", "desc": f"default: `{default}`" if default else "", "keyword": keyword}

    return {"signatures": signatures, "summary": summary, "params": list(params.values())}


NUMPYDOC_PARAM_RE = re.compile(r"^(\*{0,2}[\w, ]+?)\s*:\s*(.*)$")


def parse_numpydoc_params(lines: list[str]) -> dict[str, dict]:
    """NumPy-style sections: a 'Parameters' heading underlined with dashes, then
    'name : type' lines with the description indented underneath."""
    params: dict[str, dict] = {}
    i = 0
    while i + 1 < len(lines) and not (lines[i].strip() == "Parameters" and set(lines[i + 1].strip()) == {"-"}):
        i += 1
    i += 2
    group: list[dict] = []  # "x1, x2 : array_like" declares two params sharing one description
    while i < len(lines):
        line = lines[i]
        if line.strip() and i + 1 < len(lines) and set(lines[i + 1].strip() or "x") == {"-"}:
            break  # next section (Returns, See Also, ...)
        if line.strip() and not line.startswith((" ", "\t")):
            m = NUMPYDOC_PARAM_RE.match(line.strip())
            names = [n.strip() for n in (m.group(1) if m else line.strip()).split(",") if n.strip()]
            kind = clean_rst(m.group(2)) if m else ""
            group = [params.setdefault(n, {"name": n, "type": kind, "desc": "", "keyword": False}) for n in names]
        elif line.strip():
            for p in group:
                p["desc"] += " " + line.strip()
        i += 1
    return params


# ---- examples -----------------------------------------------------------------------


def variants(spec: OpSpec) -> list[tuple[str, dict]]:
    """A few automatic param variations: other dims, flipped flags, other choices, +1 ints."""
    out: list[tuple[str, dict]] = []
    for p in spec.params:
        if p.name in ("dim", "axis") and p.default not in (0, None):
            out.append((f"Along {p.name}=0", {p.name: 0}))
        elif p.name in ("dim", "axis") and p.default == 0:
            out.append((f"Along {p.name}=-1", {p.name: -1}))
        elif p.kind == "bool":
            out.append((f"With {p.name}={not p.default}", {p.name: not p.default}))
        elif p.kind == "choice" and p.choices:
            for c in [c for c in p.choices if c != p.default][:2]:
                out.append((f"With {p.name}={c!r}", {p.name: c}))
        elif p.kind == "int" and p.name in ("stride", "padding", "diagonal", "shifts", "k", "chunks", "start_dim", "shift", "n", "repeats", "pad_width"):
            out.append((f"With {p.name}={p.default + 1}", {p.name: p.default + 1}))
    return out


def input_code(backend: Backend, name: str, arr: np.ndarray, init: str, explicit: bool) -> str:
    lib = backend.code_prefix
    dt = str(arr.dtype)
    shape = tuple(arr.shape)
    dims = ", ".join(map(str, shape))
    dflt = backend.default_float
    if dt == "bool":
        explicit = True  # arange can't build bools; spell the values out
    if not explicit and init == "arange" and arr.ndim >= 1:
        n = arr.size
        base = f"{lib}.arange({n}.)" if dt == dflt else f"{lib}.arange({n}, dtype={lib}.{dt})"
        return f"{name} = {base}" + (f".reshape({dims})" if arr.ndim > 1 else "")
    if not explicit and init in ("ones", "zeros") and arr.ndim >= 1:
        extra = "" if dt == dflt else f", dtype={lib}.{dt}"
        sizes = dims if lib == "torch" else f"({dims},)" if arr.ndim == 1 else f"({dims})"
        return f"{name} = {lib}.{init}({sizes}{extra})"
    extra = "" if dt in (dflt, "int64", "bool") else f", dtype={lib}.{dt}"
    return f"{name} = {lib}.{backend.array_ctor}({arr.tolist()!r}{extra})"


def make_example(backend: Backend, spec: OpSpec, title: str, note: str, setup: dict) -> dict | None:
    inputs, params = setup.get("inputs", {}), setup.get("params", {})
    try:
        arrays = [make_input(arg, inputs.get(arg.name, {}), i) for i, arg in enumerate(spec.inputs)]
        kwargs = {p.name: p.coerce(params.get(p.name, p.default)) for p in spec.params}
        outputs = backend._forward(spec, arrays, kwargs, 0)
    except (OpError, TypeError, ValueError):
        return None

    lines = []
    for arg, arr in zip(spec.inputs, arrays):
        req = inputs.get(arg.name, {})
        explicit = req.get("values") is not None or req.get("init", arg.init) not in ("arange", "ones", "zeros")
        lines.append(input_code(backend, arg.name, arr, req.get("init", arg.init), explicit))
    names = [o.name for o in outputs]
    # A one-element tuple (np.nonzero on 1-D) unpacks as "out0, = ...".
    target = "out" if names == ["out"] else ", ".join(names) + ("," if len(names) == 1 else "")
    lines.append(f"{target} = {render_code(spec, kwargs)}")
    printed = []
    for o in outputs:
        lines.append(f"print({o.name})")
        printed.append(backend.format_value(o.arr, o.dtype))
    body = "\n".join(lines)
    header = backend.code_header(spec, body)
    return {
        "title": title,
        "note": note,
        "code": "\n".join(header + [""] + lines) if header else body,
        "output": "\n".join(printed),
        "setup": {"inputs": inputs, "params": params},
        "shapes": {"in": [list(a.shape) for a in arrays], "out": [list(o.arr.shape) for o in outputs]},
    }


def examples(backend: Backend, spec: OpSpec, lesson: Any | None) -> list[dict]:
    candidates: list[tuple[str, str, dict]] = [("Basic usage", "", {})]
    if lesson is not None:
        candidates.append(("Lesson example", lesson.example.note, lesson.example.model_dump(include={"inputs", "params"})))
        candidates += [(p.label, p.note, p.model_dump(include={"inputs", "params"})) for p in lesson.presets]
    candidates += [(title, "", setup) for title, setup in backend.extra_examples(spec.name)]
    candidates += [(title, "", {"params": params}) for title, params in variants(spec)]

    out, seen = [], set()
    for title, note, setup in candidates:
        ex = make_example(backend, spec, title, note, setup)
        if ex and ex["code"] not in seen:
            seen.add(ex["code"])
            out.append(ex)
        if len(out) == MAX_EXAMPLES:
            break
    return out


def syntax(backend: Backend, spec: OpSpec, lesson: Any | None) -> dict:
    fn, qualname = backend.api_ref(spec.name)
    info = parse_docstring(fn, qualname) if fn is not None else {"signatures": [], "summary": "", "params": []}
    return {
        **info,
        "qualname": qualname,
        "docsUrl": backend.docs_url(qualname),
        "examples": examples(backend, spec, lesson),
    }
