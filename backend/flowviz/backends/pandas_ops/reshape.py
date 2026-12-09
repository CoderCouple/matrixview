"""Reshape: move cells between rows, columns and the index (pivot, stack, explode, one-hot …)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from ... import explain as ex
from ...core import OpSpec, Param
from ...tables import TableArg, is_missing
from ..pandas_common import TableCtx, choice, source

CAT = "Reshape"

API_NAMES = {
    "transpose": "pandas.DataFrame.T",
    "get_dummies": "pandas.get_dummies",
    "unstack": "pandas.Series.unstack",
    "swaplevel": "pandas.Series.swaplevel",
}


# ---- explainers ---------------------------------------------------------------------------


def _from_index(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    """reset_index: cells copied from an input cell, or from the old index labels."""
    node = source(c, k, o)
    if node is not None:
        return node
    out = c.out_value(k, o)
    col = c.out_col(k, o)
    if col in c.in_cols[0] or is_missing(out):
        return None
    return ex.text(f"index label ({col})", out)


def _explode(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    """Output row r belongs to the input row whose list it came from (lists expand in order)."""
    if len(o) != 2:
        return None
    cols = c.in_cols[0]
    col = c.kw.get("column", "tags")
    if col not in cols:
        return None
    x = c.ins[0]
    lc = cols.index(col)
    r = 0
    for row in range(x.shape[0]):
        v = x[row, lc]
        n = max(1, len(v)) if isinstance(v, (list, tuple, np.ndarray)) else 1
        if r + n > o[0]:
            pos = o[0] - r
            out = c.out_value(k, o)
            out_col = c.out_col(k, o)
            if out_col != col:  # other columns are repeated for every item
                return c.ref(0, (row, cols.index(out_col))) if out_col in cols else None
            ref = c.ref(0, (row, lc))
            if is_missing(out):
                return None
            return ex.call("item", [ref, ex.const(pos)], v=out)
        r += n
    return None


def _dummy(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    """get_dummies: out[r, 'col_cat'] = (df[r, col] == cat)."""
    if len(o) != 2:
        return None
    out_col = c.out_col(k, o)
    cols = c.in_cols[0]
    if out_col in cols:
        return source(c, k, o)
    col = c.kw.get("column")
    prefix = f"{col}_"
    if not col or col not in cols or not out_col.startswith(prefix):
        return None
    cat = out_col[len(prefix):]
    ref = c.ref(0, (o[0], cols.index(col)))
    hit = str(ref.v) == cat
    cond = ex.Node("call", hit, [ref, ex.const(cat, text=repr(cat))], fn="eq")
    out = c.out_value(k, o)
    if isinstance(out, (bool, np.bool_)):
        return cond
    return ex.where(cond, ex.const(1), ex.const(0))


# ---- ops ----------------------------------------------------------------------------------


def _get_dummies(df: pd.DataFrame, column: str, dtype: str, drop_first: bool) -> pd.DataFrame:
    return pd.get_dummies(df, columns=[column], dtype=dtype, drop_first=drop_first)


OPS: list[OpSpec] = [
    OpSpec(
        "pivot", CAT,
        lambda df: df.pivot(index="name", columns="subject", values="score"),
        [TableArg("df", "scores_long")],
        [],
        "{df}.pivot(index='name', columns='subject', values='score')",
        "Long → wide without aggregating: one row per name, one column per subject, each cell one score.",
        "out[name, subject] = the score of the one row with that name and subject",
        source,
    ),
    OpSpec(
        "set_index", CAT,
        lambda df, keys, drop: df.set_index(keys, drop=drop),
        [TableArg("df", "people")],
        [choice("keys", "name", ["name", "id", "city"], "column whose values become the row labels"),
         Param("drop", "bool", True, help="remove the column once it is the index")],
        "{df}.set_index({keys}, drop={drop})",
        "Turn a column into the row labels (the index); the other cells stay where they were.",
        "row label of row r = df[r, keys]; every other cell is copied unchanged",
        source,
    ),
    OpSpec(
        "reset_index", CAT,
        lambda df, level, drop: df.reset_index(level=level, drop=drop),
        [TableArg("df", "people", index=["city", "name"])],
        [choice("level", "name", ["name", "city"], "which index level to move back into a column"),
         Param("drop", "bool", False, help="throw the level away instead of making it a column")],
        "{df}.reset_index(level={level}, drop={drop})",
        "Move an index level back into an ordinary column (with no level given, all levels move and rows are numbered 0, 1, 2 …).",
        "new column = old index labels; every other cell is copied unchanged",
        _from_index,
    ),
    OpSpec(
        "stack", CAT,
        lambda df: df.stack(),
        [TableArg("df", "scores", index="name")],
        [],
        "{df}.stack()",
        "Wide → long: column labels move into a new inner index level, giving one row per (row, column) cell.",
        "out[(r, c)] = df[r, c]",
        source,
    ),
    OpSpec(
        "unstack", CAT,
        lambda s, level: s.unstack(level=level),
        [TableArg("s", "scores_long", column="score", index=["name", "subject"])],
        [choice("level", "subject", ["subject", "name"], "index level that becomes the columns")],
        "{s}.unstack(level={level})",
        "Long → wide: one level of a two-level index becomes the column labels.",
        "out[r, c] = s[(r, c)] — the level named by `level` picks the column",
        source,
    ),
    OpSpec(
        "transpose", CAT,
        lambda df: df.T,
        [TableArg("df", "scores", index="name")],
        [],
        "{df}.T",
        "Swap rows and columns: row labels become column labels and vice versa.",
        "out[c, r] = df[r, c]",
        source,
    ),
    OpSpec(
        "explode", CAT,
        lambda df, column, ignore_index: df.explode(column, ignore_index=ignore_index),
        [TableArg("df", "tags")],
        [choice("column", "tags", ["tags"], "list column to spread over rows"),
         Param("ignore_index", "bool", False, help="renumber rows 0, 1, 2 … instead of repeating labels")],
        "{df}.explode({column}, ignore_index={ignore_index})",
        "One row per list item: each list cell is spread over several rows, other columns repeated.",
        "out rows for df row r = one per item of df[r, column] (an empty list gives one missing row)",
        _explode,
    ),
    OpSpec(
        "get_dummies", CAT,
        _get_dummies,
        [TableArg("df", "sales")],
        [choice("column", "city", ["city", "product"], "category column to one-hot encode"),
         choice("dtype", "int", ["int", "bool"], "type of the indicator columns"),
         Param("drop_first", "bool", False, help="leave out the first category (it is implied by all zeros)")],
        "pd.get_dummies({df}, columns=[{column}], dtype={dtype}, drop_first={drop_first})",
        "One-hot encode a category column: one 0/1 column per distinct value.",
        "out[r, column_v] = 1 if df[r, column] == v else 0",
        _dummy,
    ),
    OpSpec(
        "swaplevel", CAT,
        lambda s, level: s.swaplevel().sort_index(level=level),
        [TableArg("s", "scores_long", column="score", index=["name", "subject"])],
        [choice("level", "subject", ["subject", "name"], "index level to sort by after swapping")],
        "{s}.swaplevel().sort_index(level={level})",
        "Swap the two levels of a MultiIndex (name, subject) → (subject, name), then sort by one level.",
        "out[(subject, name)] = s[(name, subject)]; rows reordered by the chosen level",
        source,
    ),
]
