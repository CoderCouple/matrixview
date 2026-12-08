"""LaTeX rendering of per-element calculations (explain.py trees) for the videos.

The same JSON ExprNode trees the UI's math card uses, rendered as a list of
LaTeX *tokens* instead of one string. Each token is one MathTex submobject, so
the video can morph token-by-token between the stages of a calculation:

    sym      a_{10} \\cdot b_{01} + a_{11} \\cdot b_{11} + ...
    num      4 \\cdot 1 + 5 \\cdot 3 + ...        (same tokens, refs -> numbers)
    partial  4 + 15 + ...                       (each root term -> its value)
    value    98

`term` on a token says which top-level term of the root it belongs to, so a
whole term can morph into its partial value. `ref` points back to the input
element (tensor id, flat index), so numbers can fly out of matrix entries.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .exprtext import fmt_num

MAX_TERMS = 6  # longer sums show the first 3 terms, \cdots, the last term

# Tensor names -> TeX symbols (short names stay as-is).
SYMBOLS = {"weight": "w", "bias": r"\beta", "out": r"\mathrm{out}", "values": r"\mathrm{val}", "indices": r"\mathrm{idx}",
           "index": r"\mathrm{idx}", "mask": "m", "cond": "c"}


@dataclass
class Tok:
    tex: str
    term: int | None = None  # which top-level term of the root (None: root-level operator)
    tid: str | None = None  # tensor id this token refers to / is coloured by
    flat: int | None = None  # ref: flat index in that tensor


def symbol(name: str) -> str:
    return SYMBOLS.get(name, name if len(name) == 1 else rf"\mathrm{{{name}}}")


def display_coords(t: dict, flat: int) -> list[int]:
    """Coordinates with leading size-1 dims dropped (matches the squeezed matrices on screen)."""
    shape, strides = list(t["shape"]), list(t["strides"])
    while len(shape) > 2 and shape[0] == 1:
        shape.pop(0)
        strides.pop(0)
    return [(flat // s) % d for s, d in zip(strides, shape)]


def element_tex(t: dict, flat: int) -> str:
    coords = display_coords(t, flat)
    sub = "".join(map(str, coords)) if all(c < 10 for c in coords) else ",".join(map(str, coords))
    return f"{symbol(t['name'])}_{{{sub}}}" if coords else symbol(t["name"])


def num_tex(v: Any) -> str:
    s = fmt_num(v).replace("−", "-").replace("∞", r"\infty")
    if s in ("True", "False", "NaN"):
        return rf"\mathrm{{{s}}}"
    return s


def _wrapped_num(v: Any) -> str:
    s = num_tex(v)
    return f"({s})" if s.startswith("-") else s


PREC = {"where": 0, "gt": 0.5, "sum": 1, "sub": 1, "mul": 2, "div": 2, "neg": 3, "pow": 4}
OPS = {"sum": "+", "mul": r"\cdot", "sub": "-", "div": "/"}
FUNCS = {"exp": r"\exp", "log": r"\ln", "tanh": r"\tanh", "max": r"\max", "min": r"\min", "sqrt": r"\sqrt"}


def tokens(node: dict, mode: str, tensors: list[dict]) -> list[Tok]:
    """Right-hand side of `out = ...` as tokens. mode: sym | num | partial."""
    by_id = {t["id"]: t for t in tensors}
    root_terms = node.get("args", []) if node["op"] in ("sum", "mul") and len(node.get("args", [])) > 1 else None

    def rec(n: dict, term: int | None, depth: int, parent_prec: float = 0) -> list[Tok]:
        if mode == "partial" and depth == 1:
            return [Tok(_wrapped_num(n["v"]), term)]
        op = n["op"]
        args = n.get("args", [])
        child_term = (lambda i: i) if depth == 0 else (lambda i: term)
        if op == "ref":
            t = by_id[n["t"]]
            tex = element_tex(t, n["flat"]) if mode == "sym" else _wrapped_num(n["v"])
            return [Tok(tex, term, n["t"], n["flat"])]
        if op == "const":
            return [Tok(_wrapped_num(n["v"]), term)]
        if op == "text":
            return [Tok(rf"\text{{{n.get('text', '')}}}", term)]
        if op in ("sum", "mul"):
            idx = list(range(len(args)))
            if len(args) > MAX_TERMS:
                idx = [0, 1, 2, "gap", len(args) - 1]
            out: list[Tok] = []
            for pos, i in enumerate(idx):
                if pos:
                    out.append(Tok(OPS[op], term))
                if i == "gap":
                    out.append(Tok(r"\cdots", term))
                else:
                    out += rec(args[i], child_term(i), depth + 1, PREC[op])
            return paren(out, PREC[op] < parent_prec, term)
        if op in ("sub", "div"):
            body = rec(args[0], child_term(0), depth + 1, PREC[op]) + [Tok(OPS[op], term)] + rec(args[1], child_term(1), depth + 1, PREC[op] + 0.1)
            return paren(body, PREC[op] < parent_prec, term)
        if op == "pow":  # atomic: MathTex parts must be balanced on their own
            return [atom(rec(args[0], term, depth + 1, 9), "{}^{%s}" % joined(rec(args[1], term, depth + 1)), term)]
        if op == "neg":
            return [Tok("-", term)] + rec(args[0], child_term(0), depth + 1, 9)
        if op == "call":
            fn = n.get("fn", "")
            name = FUNCS.get(fn, rf"\operatorname{{{fn}}}")
            if fn == "sqrt":
                return [Tok(r"\sqrt{%s}" % joined(rec(args[0], term, depth + 1)), term)]
            if fn == "exp" and len(args) == 1:
                return [Tok("e^{%s}" % joined(rec(args[0], term, depth + 1)), term)]
            out = [Tok(name, term), Tok("(", term)]
            for i, a in enumerate(args[:MAX_TERMS]):
                if i:
                    out.append(Tok(",", term))
                out += rec(a, child_term(i), depth + 1)
            if len(args) > MAX_TERMS:
                out += [Tok(",", term), Tok(r"\dots", term)]
            return out + [Tok(")", term)]
        if op == "where":
            return rec(args[1], child_term(1), depth + 1) + [Tok(r"\text{ if }", term)] + rec(args[0], child_term(0), depth + 1) + [Tok(r"\text{ else }", term)] + rec(args[2], child_term(2), depth + 1)
        if op == "gt":
            return rec(args[0], child_term(0), depth + 1) + [Tok(">", term)] + rec(args[1], child_term(1), depth + 1)
        if op == "pick":
            return rec(args[1], child_term(1), depth + 1)
        return [Tok(_wrapped_num(n["v"]), term)]

    if root_terms is None and mode == "partial":
        mode_ = "num"
        return tokens(node, mode_, tensors)
    return rec(node, None, 0)


def joined(toks: list[Tok]) -> str:
    return " ".join(t.tex for t in toks)


def atom(base: list[Tok], suffix: str, term: int | None) -> Tok:
    return Tok("{%s}%s" % (joined(base), suffix), term)


def paren(toks: list[Tok], needed: bool, term: int | None) -> list[Tok]:
    return [Tok("(", term), *toks, Tok(")", term)] if needed else toks


def tex(node: dict, mode: str, tensors: list[dict]) -> str:
    """Whole right-hand side as one LaTeX string (tests / debugging)."""
    return " ".join(t.tex for t in tokens(node, mode, tensors))
