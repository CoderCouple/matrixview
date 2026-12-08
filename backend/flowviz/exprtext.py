"""Plain-text rendering of per-element calculations (ExprNode JSON dicts).

A port of frontend/src/expr.ts (`fmtNum`, `termsOf`, `toText`) so video
captions read exactly like the UI's math card. Keep the two in sync.
"""

from __future__ import annotations

import math
import re
from typing import Any

MAX_TERMS = 8

PREC = {"where": 0, "gt": 0.5, "sum": 1, "sub": 1, "mul": 2, "div": 2, "neg": 3, "pow": 4}
OPERATOR = {"sum": " + ", "mul": " · ", "sub": " − ", "div": " / "}


def _js_number(v: float) -> str:
    """JavaScript String(Number(x)) for a float."""
    if v == int(v) and abs(v) < 1e21:
        return str(int(v))
    return repr(v)


def fmt_num(v: Any) -> str:
    if isinstance(v, bool):
        return "True" if v else "False"
    if isinstance(v, str):
        return "NaN" if v == "nan" else "∞" if v == "inf" else "−∞"
    if isinstance(v, int) or (isinstance(v, float) and v.is_integer()):
        return str(int(v)).replace("-", "−")
    a = abs(v)
    if a != 0 and (a >= 1e5 or a < 1e-4):
        mant, exp = f"{v:.3e}".split("e")
        s = f"{mant}e{'+' if int(exp) >= 0 else '-'}{abs(int(exp))}"
    else:
        s = _js_number(float(f"{v:.4g}"))
    return s.replace("-", "−", 1)


def _prec(n: dict) -> float:
    return PREC.get(n["op"], 9)


def terms_of(node: dict) -> list[dict]:
    args = node.get("args") or []
    return args if node["op"] in ("sum", "mul") and len(args) > 1 else [node]


def visible_indices(n: int, focus: int | None = None) -> list[int | str]:
    if n <= MAX_TERMS:
        return list(range(n))
    keep = {0, 1, n - 1}
    if focus is None:
        keep |= {2, n - 2}
    else:
        keep |= {i for i in (focus - 1, focus, focus + 1) if 0 <= i < n}
    out: list[int | str] = []
    prev = -1
    for i in sorted(keep):
        if i > prev + 1:
            out.append("gap")
        out.append(i)
        prev = i
    return out


def label(t: dict, flat: int) -> str:
    if t["rank"] == 0:
        return t["name"]
    coords = [(flat // s) % d for s, d in zip(t["strides"], t["shape"])]
    return f"{t['name']}[{', '.join(map(str, coords))}]"


def ref_label(node: dict, tensors: list[dict]) -> str:
    t = next((x for x in tensors if x["id"] == node.get("t")), None)
    return label(t, node["flat"]) if t else "?"


def _wrap_num(v: Any) -> str:
    s = fmt_num(v)
    return f"({s})" if s.startswith("−") else s


def _call_text(fn: str, args: list[str]) -> str:
    if fn == "exp":
        return f"e^{args[0]}" if len(args) == 1 and re.fullmatch(r"[\w.\[\], −]+", args[0]) else f"e^({args[0]})"
    if fn == "sqrt":
        return f"√({', '.join(args)})"
    if fn == "abs":
        return f"|{args[0]}|"
    if fn == "log":
        return f"ln({args[0]})"
    shown = ["…" if i == "gap" else args[i] for i in visible_indices(len(args))]
    return f"{fn}({', '.join(shown)})"


def to_text(node: dict, mode: str, tensors: list[dict], depth: int = 0) -> str:
    """mode: "sym" (names), "num" (values substituted), "partial" (root's children evaluated)."""
    if mode == "partial" and depth == 1:
        return _wrap_num(node["v"])

    def rec(n: dict) -> str:
        return to_text(n, mode, tensors, depth + 1)

    def wrap(child: dict, parent: dict, right: bool = False) -> str:
        text = rec(child)
        if mode == "partial" and depth == 0:
            return text
        needs = _prec(child) < _prec(parent) or (
            right and _prec(child) == _prec(parent) and parent["op"] not in ("sum", "mul")
        )
        return f"({text})" if needs else text

    args = node.get("args") or []
    op = node["op"]
    if op == "ref":
        return ref_label(node, tensors) if mode == "sym" else _wrap_num(node["v"])
    if op == "const":
        return node.get("text") or _wrap_num(node["v"])
    if op == "text":
        return node.get("text") or fmt_num(node["v"])
    if op in ("sum", "mul"):
        parts = [
            f"… ({len(args) - MAX_TERMS + 3} more)" if i == "gap" else wrap(args[i], node)
            for i in visible_indices(len(args))
        ]
        return OPERATOR[op].join(parts)
    if op in ("sub", "div"):
        return f"{wrap(args[0], node)}{OPERATOR[op]}{wrap(args[1], node, True)}"
    if op == "pow":
        return f"{wrap(args[0], node)}^{wrap(args[1], node, True)}"
    if op == "neg":
        return f"−{wrap(args[0], node)}"
    if op == "gt":
        return f"{wrap(args[0], node)} > {wrap(args[1], node)}"
    if op == "where":
        return f"{rec(args[1])} if {rec(args[0])} else {rec(args[2])}"
    if op == "call":
        return _call_text(node["fn"], [rec(a) for a in args])
    if op == "pick":
        index, src = args
        t = next((x for x in tensors if x["id"] == src.get("t")), None)
        if t is None or mode != "sym":
            return _wrap_num(src["v"])
        coords = label(t, src["flat"])[len(t["name"]) + 1 : -1].split(", ")
        coords[node["dim"]] = ref_label(index, tensors)
        return f"{t['name']}[{', '.join(coords)}]"
    raise ValueError(f"unknown op {op}")


def calculation_lines(node: dict, out_label: str, value_text: str, tensors: list[dict]) -> list[str]:
    """The math card's lines: `lhs = sym`, `= num`, `= partial`, `= value` (deduplicated)."""
    lines = [to_text(node, "sym", tensors)]
    for mode in ("num", "partial"):
        text = to_text(node, mode, tensors)
        if text != lines[-1]:
            lines.append(text)
    if lines[-1] not in (value_text, fmt_num(_as_number(value_text))):
        lines.append(value_text)
    elif len(lines) == 1:
        lines.append(value_text)
    return [f"{out_label} = {lines[0]}"] + [f"= {line}" for line in lines[1:]]


def _as_number(text: str) -> Any:
    try:
        return float(text)
    except ValueError:
        return text


def running_value(node: dict, upto: int) -> float | None:
    terms = [t["v"] for t in terms_of(node)[: upto + 1]]
    if any(isinstance(v, str) for v in terms):
        return None
    if node["op"] == "sum":
        return float(sum(terms))
    if node["op"] == "mul":
        return float(math.prod(terms))
    return float(node["v"])
