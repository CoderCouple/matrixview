"""Per-element math: *what* each output element is computed from, and how.

An explainer turns one output element into a small expression tree over the
real input elements, e.g. matmul's out[1,1] -> a[1,0]·b[0,1] + a[1,1]·b[1,1] + ...
Every node carries its evaluated value, so the UI can show the symbolic form,
the numbers substituted in and the partial results without doing any math.
Values are computed here independently of the library; tests assert the root
value equals what the library actually produced, so explanations can't lie.

Explainers are library-agnostic (they only see numpy arrays and params), so the
NumPy backend reuses them.
"""

from __future__ import annotations

import itertools
import math
from dataclasses import dataclass, field
from typing import Any, Callable

import numpy as np

# Larger explanations are dropped from the response (the UI says so).
MAX_EXPLAIN_NODES = 30_000


@dataclass
class Node:
    op: str  # ref const text sum mul sub div pow neg call where gt pick
    v: Any  # evaluated value (float | int | bool)
    args: list[Node] = field(default_factory=list)
    t: str | None = None  # ref: tensor id
    flat: int | None = None  # ref: flat index
    fn: str | None = None  # call: function name
    text: str | None = None  # const/text: display text
    dim: int | None = None  # pick: which coordinate the index replaces

    def size(self) -> int:
        return 1 + sum(a.size() for a in self.args)

    def to_json(self) -> dict:
        out: dict[str, Any] = {"op": self.op, "v": json_value(self.v)}
        if self.args:
            out["args"] = [a.to_json() for a in self.args]
        for key in ("t", "flat", "fn", "text", "dim"):
            val = getattr(self, key)
            if val is not None:
                out[key] = val
        return out


def json_value(v: Any) -> Any:
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, str):  # table cells (pandas) can be text
        return v
    try:
        v = float(v)
    except (TypeError, ValueError):
        return str(v)
    if math.isnan(v):
        return "nan"
    if math.isinf(v):
        return "inf" if v > 0 else "-inf"
    return v


# ---- node constructors (evaluate as they build) ----------------------------------

FNS: dict[str, Callable[..., Any]] = {
    "exp": np.exp,
    "log": np.log,
    "sqrt": np.sqrt,
    "abs": np.abs,
    "tanh": np.tanh,
    "floor": np.floor,
    "ceil": np.ceil,
    "sign": np.sign,
    "sin": np.sin,
    "cos": np.cos,
    "max": lambda *a: max(a),
    "min": lambda *a: min(a),
    "mean": lambda *a: float(np.mean(a)),
    "var": lambda *a: float(np.var(a)),
    "std": lambda *a: float(np.std(a, ddof=1)),
}

def const(v: Any, text: str | None = None) -> Node:
    return Node("const", v, text=text)


def text(label: str, v: Any) -> Node:
    """A condition or fact shown as text, e.g. '2 ≤ 1 + 0' (v = False)."""
    return Node("text", v, text=label)


def add(args: list[Node]) -> Node:
    return Node("sum", sum(float(a.v) for a in args), args)


def mul(args: list[Node]) -> Node:
    return Node("mul", math.prod(float(a.v) for a in args), args)


def sub(a: Node, b: Node) -> Node:
    return Node("sub", float(a.v) - float(b.v), [a, b])


def div(a: Node, b: Node) -> Node:
    with np.errstate(all="ignore"):
        return Node("div", float(np.float64(a.v) / np.float64(b.v)), [a, b])


def pow_(a: Node, b: Node) -> Node:
    with np.errstate(all="ignore"):
        return Node("pow", float(np.power(np.float64(a.v), np.float64(b.v))), [a, b])


def neg(a: Node) -> Node:
    return Node("neg", -float(a.v), [a])


def call(fn: str, args: list[Node], v: Any = None) -> Node:
    if v is None:
        with np.errstate(all="ignore"):
            v = FNS[fn](*[np.float64(a.v) for a in args])
    return Node("call", v, args, fn=fn)


def where(cond: Node, a: Node, b: Node) -> Node:
    return Node("where", a.v if cond.v else b.v, [cond, a, b])


def gt(a: Node, b: Node) -> Node:
    return Node("gt", bool(float(a.v) > float(b.v)), [a, b])


def pick(dim: int, index: Node, src: Node) -> Node:
    """src's coordinate `dim` comes from `index`: x[i, index[i, j]]."""
    return Node("pick", src.v, [index, src], dim=dim)


# ---- context handed to explainers -------------------------------------------------------


class Ctx:
    def __init__(self, ins: list[np.ndarray], kw: dict, outs: list[np.ndarray], deps: dict[tuple[int, int], list[tuple[int, int]]]):
        self.ins = ins
        self.kw = kw
        self.outs = outs
        self.deps = deps  # (out k, out flat) -> [(input i, input flat)]

    def ref(self, i: int, coords: tuple[int, ...]) -> Node:
        arr = self.ins[i]
        coords = tuple(int(c) for c in coords)
        flat = int(np.ravel_multi_index(coords, arr.shape)) if arr.ndim else 0
        v = arr[coords] if arr.ndim else arr[()]
        return Node("ref", v.item() if hasattr(v, "item") else v, t=f"i{i}", flat=flat)

    def ref_flat(self, i: int, flat: int) -> Node:
        return self.ref(i, np.unravel_index(flat, self.ins[i].shape) if self.ins[i].ndim else ())

    def out(self, k: int, coords: tuple[int, ...]) -> Any:
        return self.outs[k][coords].item()

    def bcast(self, i: int, out_coords: tuple[int, ...]) -> tuple[int, ...]:
        """Input coords feeding out_coords under broadcasting (trailing-aligned, size-1 dims → 0)."""
        shape = self.ins[i].shape
        off = len(out_coords) - len(shape)
        return tuple(0 if shape[d] == 1 else out_coords[off + d] for d in range(len(shape)))

    def along(self, i: int, coords: tuple[int, ...], dim: int | None, keepdim: bool = False) -> list[Node]:
        """Input elements reduced into `coords` along `dim` (None = all)."""
        x = self.ins[i]
        if dim is None:
            return [self.ref_flat(i, f) for f in range(x.size)]
        dim = dim % x.ndim
        base = list(coords)
        if not keepdim:
            base.insert(dim, 0)
        refs = []
        for r in range(x.shape[dim]):
            base[dim] = r
            refs.append(self.ref(i, tuple(base)))
        return refs


Explainer = Callable[[Ctx, int, tuple[int, ...]], Node | None]


def explain_all(explainer: Explainer, ctx: Ctx) -> tuple[dict[str, list] | None, str | None]:
    """Explain every element of every output; None if too big or unsupported."""
    items: dict[str, list] = {}
    budget = MAX_EXPLAIN_NODES
    for k, out in enumerate(ctx.outs):
        nodes = []
        for flat in range(out.size):
            coords = tuple(int(c) for c in np.unravel_index(flat, out.shape)) if out.ndim else ()
            try:
                node = explainer(ctx, k, coords)
            except Exception:  # an explainer bug must never break the run
                node = None
            if node is not None:
                budget -= node.size()
                if budget < 0:
                    return None, "Calculation too large to show; try smaller shapes."
            nodes.append(node.to_json() if node else None)
        items[f"o{k}"] = nodes
    return items, None


# ---- explainer factories --------------------------------------------------------------


def unary(fn: str) -> Explainer:
    return lambda c, k, o: call(fn, [c.ref(0, c.bcast(0, o))])


def binary(kind: str) -> Explainer:
    build = {
        "add": lambda a, b: add([a, b]),
        "sub": sub,
        "mul": lambda a, b: mul([a, b]),
        "div": div,
    }[kind]
    return lambda c, k, o: build(c.ref(0, c.bcast(0, o)), c.ref(1, c.bcast(1, o)))


def relu(c: Ctx, k: int, o: tuple) -> Node:
    return call("max", [const(0), c.ref(0, o)])


def sigmoid(c: Ctx, k: int, o: tuple) -> Node:
    return div(const(1), add([const(1), call("exp", [neg(c.ref(0, o))])]))


def softmax(c: Ctx, k: int, o: tuple) -> Node:
    dim = c.kw["dim"]
    row = c.along(0, o, dim, keepdim=True)
    return div(call("exp", [c.ref(0, o)]), add([call("exp", [r]) for r in row]))


def clamp(c: Ctx, k: int, o: tuple) -> Node:
    return call("min", [call("max", [c.ref(0, o), const(c.kw["min"])]), const(c.kw["max"])])


def power(c: Ctx, k: int, o: tuple) -> Node:
    return pow_(c.ref(0, o), const(c.kw["exponent"]))


def where_op(c: Ctx, k: int, o: tuple) -> Node:
    return where(c.ref(0, c.bcast(0, o)), c.ref(1, c.bcast(1, o)), c.ref(2, c.bcast(2, o)))


def greater(c: Ctx, k: int, o: tuple) -> Node:
    return gt(c.ref(0, o), const(c.kw["other"]))


def dropout(c: Ctx, k: int, o: tuple) -> Node:
    p = c.kw["p"]
    if c.out(k, o) == 0 and c.ref(0, o).v != 0:
        return const(0, text="0 (dropped)")
    return mul([c.ref(0, o), const(1 / (1 - p), text=f"1/(1−{p})")])


def reduce(kind: str) -> Explainer:
    def explain(c: Ctx, k: int, o: tuple) -> Node:
        refs = c.along(0, o, c.kw.get("dim"), c.kw.get("keepdim", False))
        match kind:
            case "sum":
                return add(refs)
            case "mean":
                return div(add(refs), const(len(refs)))
            case "prod":
                return mul(refs)
            case "std":
                return call("std", refs)
            case "norm":
                return call("sqrt", [add([pow_(r, const(2)) for r in refs])])
            case "max":  # torch.max(x, dim) -> (values, indices)
                return call("max", refs) if k == 0 else call("argmax", refs, v=c.out(k, o))
            case "argmax":
                return call("argmax", refs, v=c.out(k, o))
            case "min":
                return call("min", refs)
            case "argmin":
                return call("argmin", refs, v=c.out(k, o))
        raise ValueError(kind)

    return explain


def cumsum(c: Ctx, k: int, o: tuple) -> Node:
    dim = c.kw["dim"] % c.ins[0].ndim
    return add(c.along(0, o, dim, keepdim=True)[: o[dim] + 1])


def cumprod(c: Ctx, k: int, o: tuple) -> Node:
    dim = c.kw["dim"] % c.ins[0].ndim
    return mul(c.along(0, o, dim, keepdim=True)[: o[dim] + 1])


def fill(c: Ctx, k: int, o: tuple) -> Node:
    """zeros / ones / full (and their *_like forms): every element is the same constant."""
    v = c.out(k, o)
    return const(v, text=f"{json_value(v)} (fill)")


def ordinal(n: int) -> str:
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def ranked(largest_param: str | None, default_largest: bool) -> Explainer:
    """topk / sort: values are the n-th largest/smallest of the slice; indices say where it was."""

    def explain(c: Ctx, k: int, o: tuple) -> Node:
        dim = c.kw["dim"] % c.ins[0].ndim
        largest = default_largest if largest_param is None else c.kw[largest_param]
        refs = c.along(0, o, dim, keepdim=True)
        n = ordinal(o[dim] + 1)
        word = "largest" if largest else "smallest"
        if k == 0:
            vals = sorted((float(r.v) for r in refs), reverse=largest)
            return call(f"{n} {word}", refs, v=vals[o[dim]])
        return call(f"position of {n} {word}", refs, v=c.out(k, o))

    return explain


def copy(c: Ctx, k: int, o: tuple) -> Node | None:
    """Movement ops (reshape, permute, cat, pad, ...): no arithmetic, a value is copied.

    Uses the traced dependencies to find the source element; elements with no
    source are fill values (e.g. padding).
    """
    flat = int(np.ravel_multi_index(o, c.outs[k].shape)) if o else 0
    sources = c.deps.get((k, flat))
    if sources is None:
        return None
    data = [(i, f) for i, f in sources if c.ins[i].dtype.kind == "f"] or sources
    if len(data) == 1:
        return c.ref_flat(*data[0])
    if not data:
        return const(c.out(k, o), text=f"{json_value(c.out(k, o))} (fill)")
    return None


def gather(c: Ctx, k: int, o: tuple) -> Node:
    dim = c.kw["dim"] % c.ins[0].ndim
    idx = c.ref(1, o)
    src = list(o)
    src[dim] = int(idx.v)
    return pick(dim, idx, c.ref(0, tuple(src)))


def index_select(c: Ctx, k: int, o: tuple) -> Node:
    dim = c.kw["dim"] % c.ins[0].ndim
    idx = c.ref(1, (o[dim],))
    src = list(o)
    src[dim] = int(idx.v)
    return pick(dim, idx, c.ref(0, tuple(src)))


def masked_fill(c: Ctx, k: int, o: tuple) -> Node:
    return where(c.ref(1, c.bcast(1, o)), const(c.kw["value"]), c.ref(0, o))


def triangle(upper: bool) -> Explainer:
    def explain(c: Ctx, k: int, o: tuple) -> Node:
        i, j = o[-2], o[-1]
        d = c.kw["diagonal"]
        keep = j >= i + d if upper else j <= i + d
        cond = text(f"{j} {'≥' if upper else '≤'} {i} + {d}", keep)
        return where(cond, c.ref(0, o), const(0))

    return explain


def arange(c: Ctx, k: int, o: tuple) -> Node:
    return add([const(c.kw["start"]), mul([const(o[0], text=f"{o[0]}"), const(c.kw["step"])])])


def linspace(c: Ctx, k: int, o: tuple) -> Node:
    s, e, n = c.kw["start"], c.kw["end"], c.kw["steps"]
    if n == 1:
        return const(s)
    return add([const(s), mul([const(o[0]), div(sub(const(e), const(s)), const(n - 1))])])


def eye(c: Ctx, k: int, o: tuple) -> Node:
    i, j = o
    return where(text(f"{i} = {j}", i == j), const(1), const(0))


def einsum_eq(equation: str | Callable[[Ctx], str | None], bias: int | None = None) -> Explainer:
    """Any contraction written as einsum: matmul, bmm, outer, dot, linear, einsum.

    out[out letters] = Σ over summed letters of Π inputs[their letters].
    """

    def explain(c: Ctx, k: int, o: tuple) -> Node | None:
        eq = equation(c) if callable(equation) else equation
        if not eq or "->" not in eq or "." in eq:
            return None
        lhs, out_letters = eq.replace(" ", "").split("->")
        operands = lhs.split(",")
        sizes: dict[str, int] = {}
        for letters, arr in zip(operands, c.ins):
            if len(letters) != arr.ndim:
                return None
            sizes.update(zip(letters, arr.shape))
        fixed = dict(zip(out_letters, o))
        summed = [ch for ch in dict.fromkeys("".join(operands)) if ch not in fixed]
        terms = []
        for combo in itertools.product(*[range(sizes[ch]) for ch in summed]):
            env = {**fixed, **dict(zip(summed, combo))}
            terms.append(mul([c.ref(i, tuple(env[ch] for ch in letters)) for i, letters in enumerate(operands)]))
        if bias is not None:
            terms.append(c.ref(bias, (o[-1],)))
        if len(terms) == 1:
            return terms[0]
        return add(terms)

    return explain


def matmul_equation(c: Ctx) -> str | None:
    return {(2, 2): "ij,jk->ik", (1, 2): "j,jk->k", (2, 1): "ij,j->i", (1, 1): "i,i->", (3, 3): "bij,bjk->bik",
        (3, 2): "bij,jk->bik", (2, 3): "ij,bjk->bik"}.get(
        (c.ins[0].ndim, c.ins[1].ndim)
    )


def conv(c: Ctx, k: int, o: tuple) -> Node:
    """N-d convolution (cross-correlation): window of x times kernel, summed over channels."""
    x, w = c.ins[0], c.ins[1]
    s, p = c.kw["stride"], c.kw["padding"]
    n, oc, *pos = o
    spatial = x.ndim - 2
    terms = []
    for ch in range(x.shape[1]):
        for kpos in itertools.product(*[range(w.shape[2 + d]) for d in range(spatial)]):
            xpos = [pos[d] * s + kpos[d] - p for d in range(spatial)]
            if all(0 <= xpos[d] < x.shape[2 + d] for d in range(spatial)):  # padding contributes 0
                terms.append(mul([c.ref(0, (n, ch, *xpos)), c.ref(1, (oc, ch, *kpos))]))
    return add(terms)


def pool(kind: str) -> Explainer:
    def explain(c: Ctx, k: int, o: tuple) -> Node:
        ks, s = c.kw["kernel_size"], c.kw["stride"]
        *lead, i, j = o
        window = [c.ref(0, (*lead, i * s + di, j * s + dj)) for di in range(ks) for dj in range(ks)]
        return call("max", window) if kind == "max" else div(add(window), const(len(window)))

    return explain


def layer_norm(c: Ctx, k: int, o: tuple) -> Node:
    n = c.kw["n"]
    x = c.ins[0]
    lead = o[: x.ndim - n]
    row = [c.ref(0, (*lead, *rest)) for rest in itertools.product(*[range(s) for s in x.shape[x.ndim - n :]])]
    mean = call("mean", row)
    var = call("var", row)
    return div(sub(c.ref(0, o), mean), call("sqrt", [add([var, const(1e-5, text="ε")])]))
