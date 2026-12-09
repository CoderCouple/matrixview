"""Select: pick rows, columns or single cells by label, position or condition."""

from __future__ import annotations

import re
from typing import Any

import numpy as np
import pandas as pd

from ... import explain as ex
from ...core import OpError, OpSpec, Param
from ...tables import TableArg, is_missing
from ..pandas_common import TableCtx, choice, source, S

API_NAMES = {
    "loc": "pandas.DataFrame.loc",
    "iloc": "pandas.DataFrame.iloc",
    "select_columns": "pandas.DataFrame.loc",
    "filter_rows": "pandas.DataFrame.loc",
    "isin": "pandas.Series.isin",
    "between": "pandas.Series.between",
    "at": "pandas.DataFrame.at",
    "drop_rows": "pandas.DataFrame.drop",
}


# ---- query: only plain comparisons on columns (no calls, attributes or @variables) ----------

_QUERY_OK = re.compile(r"^[\w\s,<>=!&|'\".+\-*/%()]*$")
_QUERY_BAD = re.compile(r"__|@|`|\b(?!(?:and|or|not|in)\b)[A-Za-z_]\w*\s*[.(]")


def _query(df: pd.DataFrame, expr: str) -> pd.DataFrame:
    # A '.' is only allowed inside a number (2.5): no attribute access of any kind.
    dotted = re.search(r"(?<!\d)\.|\.(?!\d)", re.sub(r"'[^']*'|\"[^\"]*\"", "", expr))
    if not expr.strip() or len(expr) > 200 or not _QUERY_OK.match(expr) or _QUERY_BAD.search(expr) or dotted:
        raise OpError("query: use column names, numbers, 'text', comparisons (> < == !=), and / or / not, ( )")
    return df.query(expr)


# ---- explainers --------------------------------------------------------------------------


def _same_cell_ref(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    """For outputs shaped like input 0 (where / mask / between): the input cell at the same spot."""
    try:
        return c.ref(0, o)
    except Exception:
        return None


def _num(v: Any) -> bool:
    return isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, (bool, np.bool_)) and not is_missing(v)


def _keep_if(keep_when_true: bool):
    def explain(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
        x = _same_cell_ref(c, k, o)
        if x is None or not _num(x.v):
            return None
        cond = ex.gt(x, ex.const(c.kw["threshold"]))
        nan = ex.const(float("nan"), text="NaN")
        return ex.where(cond, x, nan) if keep_when_true else ex.where(cond, nan, x)

    return explain


def _between(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    x = _same_cell_ref(c, k, o)
    if x is None or not _num(x.v):
        return None
    lo, hi = c.kw["left"], c.kw["right"]
    # between(x, left, right) — evaluated by pandas (inclusive= decides the edges).
    return ex.Node("call", bool(c.out_value(k, o)), [x, ex.const(lo), ex.const(hi)], fn="between")


# ---- ops ------------------------------------------------------------------------------------

PEOPLE_BY_NAME = TableArg("df", "people", index="name")
SCORES_BY_NAME = TableArg("df", "scores", index="name")

OPS: list[OpSpec] = [
    OpSpec(
        "loc", "Select",
        lambda df, start, stop, col_a, col_b: df.loc[start:stop, [col_a, col_b]],
        [PEOPLE_BY_NAME],
        [choice("start", "Ben", ["Ana", "Ben", "Chen"], "first row label (included)"),
         choice("stop", "Dev", ["Chen", "Dev"], "last row label (included — label slices include the end)"),
         choice("col_a", "city", ["city", "id"], "first column to keep"),
         choice("col_b", "age", ["age", "id"], "second column to keep")],
        "{df}.loc[{start}:{stop}, [{col_a}, {col_b}]]",
        "Select rows and columns by their labels; a label slice includes both ends.",
        "out[r, c] = df[r, c] for row labels start…stop and the listed columns",
        source,
    ),
    OpSpec(
        "iloc", "Select",
        lambda df, row_start, row_stop, col_start, col_stop: df.iloc[row_start:row_stop, col_start:col_stop],
        [TableArg("df", "sales")],
        [choice("row_start", 1, [0, 1, 2], "first row position (included)"),
         choice("row_stop", 4, [3, 4, 6], "row position to stop before (excluded)"),
         choice("col_start", 1, [0, 1, 3], "first column position (included)"),
         choice("col_stop", 4, [2, 4, 5], "column position to stop before (excluded)")],
        "{df}.iloc[{row_start}:{row_stop}, {col_start}:{col_stop}]",
        "Select rows and columns by integer position, like slicing a list (the end is excluded).",
        "out[i, j] = df[row_start + i, col_start + j]",
        source,
    ),
    OpSpec(
        "select_columns", "Select",
        lambda df, first, second: df[[first, second]],
        [TableArg("df", "sales")],
        [choice("first", "city", ["city", "date", "product"], "first column, in output order"),
         choice("second", "units", ["units", "price", "product"], "second column, in output order")],
        "{df}[[{first}, {second}]]",
        "Keep only the listed columns, in the order listed; every row stays.",
        "out[:, c] = df[:, c] for each listed column c",
        source,
    ),
    OpSpec(
        "filter_rows", "Select",
        lambda df, column, threshold: df[df[column] > threshold],
        [TableArg("df", "sales")],
        [choice("column", "units", ["units", "price"], "column the condition tests"),
         Param("threshold", "float", 3.0, help="keep rows whose value is greater than this")],
        "{df}[{df}[{column}] > {threshold}]",
        "Keep the rows where a condition on one column is true; the rows keep their index labels.",
        "row kept if df[column] > threshold",
        source,
    ),
    OpSpec(
        "query", "Select",
        _query,
        [TableArg("df", "sales")],
        [S("expr", "units >= 3 and city != 'Lima'",
           "condition using column names, e.g. price > 3 or product == 'tea'")],
        "{df}.query({expr})",
        "Keep the rows where a condition written as a string (with column names as variables) is true.",
        "row kept if expr is true for that row's values",
        source,
    ),
    OpSpec(
        "isin", "Select",
        lambda df, first, second: df[df["city"].isin([first, second])],
        [TableArg("df", "sales")],
        [choice("first", "Paris", ["Paris", "Tokyo", "Lima"], "a city to keep"),
         choice("second", "Lima", ["Lima", "Tokyo", "Paris"], "another city to keep")],
        "{df}[{df}['city'].isin([{first}, {second}])]",
        "Keep the rows whose value is one of a list of allowed values.",
        "row kept if df['city'] is in [first, second]",
        source,
    ),
    OpSpec(
        "between", "Select",
        lambda s, left, right, inclusive: s.between(left, right, inclusive=inclusive),
        [TableArg("s", "sales", column="units")],
        [choice("left", 2, [1, 2, 3], "lower bound"),
         choice("right", 5, [4, 5, 6], "upper bound"),
         choice("inclusive", "both", ["both", "neither", "left", "right"], "which bounds count as inside")],
        "{s}.between({left}, {right}, inclusive={inclusive})",
        "True for each value inside a range — a boolean mask you can use to filter rows.",
        "out[i] = left ≤ s[i] ≤ right (strict < at an excluded bound)",
        _between,
    ),
    OpSpec(
        "where", "Select",
        lambda df, threshold: df.where(df > threshold),
        [SCORES_BY_NAME],
        [choice("threshold", 80, [70, 80, 85], "values above this are kept")],
        "{df}.where({df} > {threshold})",
        "Keep each value where the condition is true and put NaN everywhere else; the shape never changes.",
        "out[r, c] = df[r, c] if df[r, c] > threshold else NaN",
        _keep_if(True),
    ),
    OpSpec(
        "mask", "Select",
        lambda df, threshold: df.mask(df > threshold),
        [SCORES_BY_NAME],
        [choice("threshold", 80, [70, 80, 85], "values above this are hidden")],
        "{df}.mask({df} > {threshold})",
        "The opposite of where: hide (set to NaN) each value where the condition is true.",
        "out[r, c] = NaN if df[r, c] > threshold else df[r, c]",
        _keep_if(False),
    ),
    OpSpec(
        "nlargest", "Select",
        lambda df, n, column, keep: df.nlargest(n, column, keep=keep),
        [TableArg("df", "sales")],
        [choice("n", 3, [2, 3, 4], "how many rows"),
         choice("column", "units", ["units", "price"], "column to rank by"),
         choice("keep", "first", ["first", "last", "all"], "which tied rows win (all keeps every tie)")],
        "{df}.nlargest({n}, {column}, keep={keep})",
        "The n rows with the largest values in a column, biggest first.",
        "rows of df with the n largest df[column], in descending order",
        source,
    ),
    OpSpec(
        "nsmallest", "Select",
        lambda df, n, column, keep: df.nsmallest(n, column, keep=keep),
        [TableArg("df", "sales")],
        [choice("n", 3, [2, 3, 4], "how many rows"),
         choice("column", "price", ["units", "price"], "column to rank by"),
         choice("keep", "first", ["first", "last", "all"], "which tied rows win (all keeps every tie)")],
        "{df}.nsmallest({n}, {column}, keep={keep})",
        "The n rows with the smallest values in a column, smallest first.",
        "rows of df with the n smallest df[column], in ascending order",
        source,
    ),
    OpSpec(
        "at", "Select",
        lambda df, row, column: df.at[row, column],
        [PEOPLE_BY_NAME],
        [choice("row", "Chen", ["Ana", "Ben", "Chen", "Dev"], "row label"),
         choice("column", "age", ["id", "city", "age"], "column label")],
        "{df}.at[{row}, {column}]",
        "Read one cell by its row label and column label (a fast scalar lookup).",
        "out = df[row, column]",
        source,
    ),
    OpSpec(
        "drop_rows", "Select",
        lambda df, first, second: df.drop(index=[first, second]),
        [PEOPLE_BY_NAME],
        [choice("first", "Ben", ["Ana", "Ben"], "a row label to drop"),
         choice("second", "Dev", ["Chen", "Dev"], "another row label to drop")],
        "{df}.drop(index=[{first}, {second}])",
        "Remove rows by their index label; the other rows keep their labels.",
        "out = df without the rows labelled first and second",
        source,
    ),
]
