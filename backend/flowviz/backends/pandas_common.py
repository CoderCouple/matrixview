"""Helpers shared by the pandas op modules (pandas_ops/*): params, explainers."""

from __future__ import annotations

from typing import Any

import numpy as np

from .. import explain as ex
from ..core import Param
from ..tables import is_missing, same_cell

def choice(name: str, default: Any, choices: list[Any], help: str = "") -> Param:
    return Param(name, "choice", default, choices, help)


def S(name: str, default: str, help: str = "") -> Param:
    return Param(name, "str", default, None, help)


# ---- per-cell explanations ----------------------------------------------------------------


class TableCtx(ex.Ctx):
    """explain.Ctx plus column names, so explainers can tell value cells from key cells."""

    def __init__(self, ins, kw, outs, deps, in_cols, out_cols):
        super().__init__(ins, kw, outs, deps)
        self.in_cols = in_cols  # input i -> column name per column position
        self.out_cols = out_cols

    def col_of(self, i: int, flat: int) -> str:
        arr = self.ins[i]
        c = flat % arr.shape[1] if arr.ndim == 2 else 0
        return self.in_cols[i][c]

    def out_col(self, k: int, o: tuple) -> str:
        return self.out_cols[k][o[1]] if len(o) == 2 else self.out_cols[k][0]

    def out_value(self, k: int, o: tuple) -> Any:
        v = self.outs[k][o] if o else self.outs[k][()]
        return v.item() if hasattr(v, "item") else v


def _numeric(v: Any) -> bool:
    return isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, (bool, np.bool_)) and not is_missing(v)


def _value_refs(c: TableCtx, k: int, o: tuple, column: str | None) -> list[ex.Node]:
    flat = int(np.ravel_multi_index(o, c.outs[k].shape)) if o else 0
    deps = c.deps.get((k, flat), [])
    picked = [(i, f) for i, f in deps if (column is None or c.col_of(i, f) == column)]
    return [c.ref_flat(i, f) for i, f in picked if _numeric(c.ins[i].reshape(-1)[f]) or is_missing(c.ins[i].reshape(-1)[f])]


def agg(kind_param: str | None = None, kind: str | None = None, value_param: str | None = None) -> ex.Explainer:
    """sum / mean / count / min / max of the value cells an output cell was traced to."""

    def explain(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
        how = kind or c.kw.get(kind_param or "", "sum")
        column = c.kw.get(value_param) if value_param else c.out_col(k, o)
        refs = [r for r in _value_refs(c, k, o, column) if not is_missing(r.v)]
        out = c.out_value(k, o)
        if not refs or is_missing(out):
            return None
        if how == "sum":
            return ex.add(refs) if len(refs) > 1 else refs[0]
        if how == "mean":
            total = ex.add(refs) if len(refs) > 1 else refs[0]
            return ex.div(total, ex.const(len(refs)))
        if how in ("min", "max"):
            return ex.call(how, refs)
        if how in ("count", "size"):
            return ex.const(out, text=f"{len(refs)} rows")
        return None

    return explain


def source(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    """A moved/copied cell: the traced input cell holding the same value (same column first)."""
    flat = int(np.ravel_multi_index(o, c.outs[k].shape)) if o else 0
    deps = c.deps.get((k, flat))
    if not deps:
        return None
    out = c.out_value(k, o)
    col = c.out_col(k, o) if c.outs[k].ndim else None
    matches = [(i, f) for i, f in deps if same_cell(c.ins[i].reshape(-1)[f], out)]
    best = [(i, f) for i, f in matches if c.col_of(i, f) == col] or matches
    return c.ref_flat(*best[0]) if best else None


