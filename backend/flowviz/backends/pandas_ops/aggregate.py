"""Aggregate: reductions (sum/mean/count/median/agg), groupby variants, crosstab, cut, resample, corr."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from ... import explain as ex
from ...core import OpSpec, Param
from ...tables import TableArg, is_missing
from ..pandas_common import TableCtx, agg, choice

CAT = "Aggregate"
AXES = ["index", "columns"]

API_NAMES = {
    "agg": "pandas.DataFrame.agg",
    "groupby_multi": "pandas.core.groupby.DataFrameGroupBy.agg",
    "groupby_transform": "pandas.core.groupby.SeriesGroupBy.transform",
    "groupby_size": "pandas.core.groupby.DataFrameGroupBy.size",
    "crosstab": "pandas.crosstab",
    "cut": "pandas.cut",
    "resample": "pandas.DataFrame.resample",
}


# ---- explainers ---------------------------------------------------------------------------


def _num(v: Any) -> bool:
    return isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, (bool, np.bool_))


def _line(c: TableCtx, o: tuple, along_index: bool) -> list[ex.Node]:
    """Input cells reduced into output position o[0]: a whole column (axis='index') or a row."""
    x = c.ins[0]
    j = o[0]
    coords = [(r, j) for r in range(x.shape[0])] if along_index else [(j, cc) for cc in range(x.shape[1])]
    return [c.ref(0, rc) for rc in coords]


def _combine(how: str, refs: list[ex.Node], out: Any) -> ex.Node | None:
    vals = [r for r in refs if _num(r.v) and not is_missing(r.v)]
    if not vals or is_missing(out):
        return None
    total = ex.add(vals) if len(vals) > 1 else vals[0]
    if how == "sum":
        return total
    if how == "mean":
        return ex.div(total, ex.const(len(vals)))
    if how in ("min", "max"):
        return ex.call(how, vals)
    if how == "std" and len(vals) > 1:
        return ex.call("std", vals)
    if how == "median":
        return ex.call("median", vals, v=out)
    if how == "count":
        return ex.const(out, text=f"{len(vals)} of {len(refs)} cells not missing")
    return None


def reduce_axis(how: str):
    """df.sum/mean/median/count(axis=...): the whole column (or row) the output cell reduces."""

    def explain(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
        out = c.out_value(k, o)
        refs = _line(c, o, c.kw.get("axis", "index") == "index")
        if how == "count":
            present = sum(1 for r in refs if not is_missing(r.v))
            return ex.const(out, text=f"{present} of {len(refs)} cells not missing")
        return _combine(how, refs, out)

    return explain


def agg_rows(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    """df.agg([first, second]): row r is function r applied down column j."""
    how = [c.kw["first"], c.kw["second"]][o[0]]
    return _combine(how, _line(c, (o[1],), True), c.out_value(k, o))


def groupby_multi_explain(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    col = c.out_col(k, o)
    how = c.kw.get(f"{col}_agg")
    if how == "count":
        return _row_count(c, k, o)
    return agg(kind=how)(c, k, o) if how else None


def _row_count(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    """size / crosstab count: how many input rows landed in this output cell."""
    out = c.out_value(k, o)
    if not _num(out) or isinstance(out, (float, np.floating)):
        return None
    flat = int(np.ravel_multi_index(o, c.outs[k].shape)) if o else 0
    width = c.ins[0].shape[1]
    rows = sorted({f // width for i, f in c.deps.get((k, flat), [])})
    if out == 0:
        return ex.const(0, text="no rows have this combination")
    if len(rows) == out:
        return ex.const(out, text=f"{out} row{'' if out == 1 else 's'}: " + ", ".join(f"row {r}" for r in rows))
    return ex.const(out, text=f"{out} rows")


def transform_explain(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    if c.kw.get("agg") == "count":
        return _row_count(c, k, o)
    return agg("agg", value_param="value")(c, k, o)


def cut_explain(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    v = c.ins[0][o]
    out = c.outs[k][o]
    if is_missing(out) or not isinstance(out, pd.Interval):
        return ex.text(f"{v} is outside every bin → NaN", "NaN") if is_missing(out) else None
    lo, hi = out.left, out.right
    rule = f"{lo} < {v} ≤ {hi}" if out.closed == "right" else f"{lo} ≤ {v} < {hi}"
    return ex.text(rule + f" → {out}", str(out))


def corr_explain(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    out = c.out_value(k, o)
    a, b = o
    xs = [c.ref(0, (r, a)) for r in range(c.ins[0].shape[0])]
    ys = [c.ref(0, (r, b)) for r in range(c.ins[0].shape[0])]
    if c.kw.get("method", "pearson") != "pearson":
        return ex.call(c.kw["method"], xs + ys, v=out)
    if len(xs) < 2 or is_missing(out):
        return None
    mx = ex.div(ex.add(xs), ex.const(len(xs)))
    my = ex.div(ex.add(ys), ex.const(len(ys)))
    dx = [ex.sub(x, mx) for x in xs]
    dy = [ex.sub(y, my) for y in ys]
    num = ex.add([ex.mul([p, q]) for p, q in zip(dx, dy)])
    sx = ex.add([ex.mul([p, p]) for p in dx])
    sy = ex.add([ex.mul([q, q]) for q in dy])
    return ex.div(num, ex.call("sqrt", [ex.mul([sx, sy])]))


# ---- ops --------------------------------------------------------------------------------------

SCORES = TableArg("df", "scores", index="name")

OPS: list[OpSpec] = [
    OpSpec(
        "sum", CAT,
        lambda df, axis: df.sum(axis=axis),
        [SCORES],
        [choice("axis", "index", AXES, "'index' = add down each column, 'columns' = add across each row")],
        "{df}.sum(axis={axis})",
        "Add up the values of each column (or of each row).",
        "out[col] = sum of df[col] over every row  (axis='columns': out[row] = sum across the row)",
        reduce_axis("sum"),
    ),
    OpSpec(
        "mean", CAT,
        lambda df, axis: df.mean(axis=axis),
        [SCORES],
        [choice("axis", "index", AXES, "'index' = average each column, 'columns' = average each row")],
        "{df}.mean(axis={axis})",
        "Average the values of each column (or of each row).",
        "out[col] = (sum of df[col]) / (number of rows)  (axis='columns': per row)",
        reduce_axis("mean"),
    ),
    OpSpec(
        "count", CAT,
        lambda df, axis: df.count(axis=axis),
        [TableArg("df", "sales_na")],
        [choice("axis", "index", AXES, "'index' = count down each column, 'columns' = across each row")],
        "{df}.count(axis={axis})",
        "Count the non-missing cells in each column (or row).",
        "out[col] = number of cells in df[col] that are not missing",
        reduce_axis("count"),
    ),
    OpSpec(
        "median", CAT,
        lambda df, axis: df.median(axis=axis),
        [SCORES],
        [choice("axis", "index", AXES, "'index' = median of each column, 'columns' = of each row")],
        "{df}.median(axis={axis})",
        "The middle value of each column (or row); with an even count, the mean of the two middle values.",
        "out[col] = middle value of sorted(df[col])",
        reduce_axis("median"),
    ),
    OpSpec(
        "agg", CAT,
        lambda df, first, second: df.agg([first, second]),
        [SCORES],
        [choice("first", "sum", ["sum", "min", "count"], "first function → first output row"),
         choice("second", "mean", ["mean", "max", "std", "median"], "second function → second output row")],
        "{df}.agg([{first}, {second}])",
        "Apply several aggregations at once: one output row per function, one column per input column.",
        "out[f, col] = f(every value of df[col])",
        agg_rows,
    ),
    OpSpec(
        "groupby_multi", CAT,
        lambda df, units_agg, price_agg: df.groupby(["city", "product"]).agg(units=("units", units_agg), price=("price", price_agg)),
        [TableArg("df", "sales", rows=10)],
        [choice("units_agg", "sum", ["sum", "mean", "max", "count"], "how to combine units in each group"),
         choice("price_agg", "mean", ["mean", "min", "max", "sum"], "how to combine price in each group")],
        "{df}.groupby(['city', 'product']).agg(units=('units', {units_agg}), price=('price', {price_agg}))",
        "Group by two key columns and aggregate each value column with its own function (named aggregation).",
        "out[(city, product), col] = agg_col(df[col] of every row with that city and product)",
        groupby_multi_explain,
    ),
    OpSpec(
        "groupby_transform", CAT,
        lambda df, by, value, agg: df.groupby(by)[value].transform(agg),
        [TableArg("df", "sales")],
        [choice("by", "city", ["city", "product"], "column to group rows by"),
         choice("value", "units", ["units", "price"], "column to aggregate"),
         choice("agg", "mean", ["mean", "sum", "max", "count"], "group statistic copied back to every row")],
        "{df}.groupby({by})[{value}].transform({agg})",
        "Compute a group statistic and give it back to every row of the group (same length as df).",
        "out[r] = agg(df[value] of every row in the same group as row r)",
        transform_explain,
    ),
    OpSpec(
        "groupby_size", CAT,
        lambda df, by: df.groupby(by).size(),
        [TableArg("df", "sales", rows=10)],
        [choice("by", "city", ["city", "product"], "column to group rows by")],
        "{df}.groupby({by}).size()",
        "Count how many rows fall in each group.",
        "out[g] = number of rows whose key is g",
        _row_count,
    ),
    OpSpec(
        "crosstab", CAT,
        lambda df, index, columns, margins: pd.crosstab(df[index], df[columns], margins=margins),
        [TableArg("df", "sales", rows=10)],
        [choice("index", "city", ["city", "product"], "column whose values become the rows"),
         choice("columns", "product", ["product", "city"], "column whose values become the columns"),
         Param("margins", "bool", False, help="add an 'All' row and column with totals")],
        "pd.crosstab({df}[{index}], {df}[{columns}], margins={margins})",
        "Count how often each pair of values from two columns occurs together.",
        "out[a, b] = number of rows where df[index] == a and df[columns] == b",
        _row_count,
    ),
    OpSpec(
        "cut", CAT,
        lambda s, bins, right: pd.cut(s, bins=tuple(bins), right=right),
        [TableArg("s", "people", column="age", rows=6)],
        [Param("bins", "int_list", [0, 30, 40, 100], help="bin edges, e.g. 0, 30, 40, 100"),
         Param("right", "bool", True, help="bins include their right edge: (lo, hi]")],
        "pd.cut({s}, bins={bins}, right={right})",
        "Put each number into the range (bin) it falls in; the result is a category per value.",
        "out[r] = the bin (lo, hi] with lo < s[r] ≤ hi",
        cut_explain,
    ),
    OpSpec(
        "resample", CAT,
        lambda df, rule, how: df.resample(rule).agg(how),
        [TableArg("df", "temps", rows=10)],
        [choice("rule", "2D", ["2D", "3D", "W"], "bucket size: 2 days, 3 days, calendar week"),
         choice("how", "mean", ["mean", "sum", "max", "min"], "how to combine the days in a bucket")],
        "{df}.resample({rule}).agg({how})",
        "Group a date-indexed table into time buckets (every 2 days, weekly...) and aggregate each bucket.",
        "out[bucket] = how(temp of every day inside the bucket)",
        agg("how"),
    ),
    OpSpec(
        "corr", CAT,
        lambda df, method: df.corr(method=method),
        [SCORES],
        [choice("method", "pearson", ["pearson", "spearman", "kendall"], "correlation measure")],
        "{df}.corr(method={method})",
        "Correlation between every pair of numeric columns (1 = rise together, -1 = opposite).",
        "out[a, b] = Σ(a−ā)(b−b̄) / √(Σ(a−ā)² · Σ(b−b̄)²)",
        corr_explain,
    ),
]
