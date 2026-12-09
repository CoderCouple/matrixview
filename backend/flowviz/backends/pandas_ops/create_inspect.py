"""Create & inspect: build tables and Series, peek at rows, summarise columns."""

from __future__ import annotations

from typing import Any

import pandas as pd

from ... import explain as ex
from ... import tables
from ...core import OpSpec, Param
from ...tables import TableArg, is_missing
from ..pandas_common import TableCtx, choice, source

CAT = "Create & inspect"


# ---- a dataset with one column of each common dtype (for dtypes) ---------------------------


def _members(n: int) -> pd.DataFrame:
    return pd.DataFrame({
        "name": ["Ana", "Ben", "Chen", "Dev", "Eli"][:n],
        "age": [34, 28, 45, 23, 39][:n],
        "height": [1.62, 1.80, 1.75, 1.68, 1.71][:n],
        "member": [True, False, True, True, False][:n],
        "joined": pd.to_datetime(["2024-03-01", None, "2025-01-15", "2023-11-30", "2024-07-04"][:n]),
    })


tables.DATASETS.setdefault(
    "members", tables.Dataset(_members, 4, 5, "club members: one column of each dtype (text, int, float, bool, date)")
)


# ---- explainers ---------------------------------------------------------------------------


def _column_refs(c: TableCtx, col: int, dropna: bool = True) -> list[ex.Node]:
    x = c.ins[0]
    refs = [c.ref(0, (r, col)) for r in range(x.shape[0])]
    return [r for r in refs if not (dropna and is_missing(r.v))]


DESCRIBE_ROWS = ["count", "mean", "std", "min", "25%", "50%", "75%", "max"]


def _describe(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    stat = DESCRIBE_ROWS[o[0]]
    name = c.out_col(k, o)
    if name not in c.in_cols[0]:
        return None
    refs = _column_refs(c, c.in_cols[0].index(name))
    out = c.out_value(k, o)
    if not refs or is_missing(out):
        return None
    if stat == "count":
        return ex.call("count", refs, v=len(refs))
    if stat == "mean":
        return ex.div(ex.add(refs) if len(refs) > 1 else refs[0], ex.const(len(refs)))
    if stat == "std":
        return ex.call("std", refs) if len(refs) > 1 else None
    if stat in ("min", "max"):
        return ex.call(stat, refs)
    fn = {"25%": "quantile_25%", "50%": "median", "75%": "quantile_75%"}[stat]
    return ex.call(fn, refs, v=out)


def _value_counts(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    flat = o[0]
    deps = c.deps.get((k, flat), [])
    refs = [c.ref_flat(i, f) for i, f in deps]
    if not refs:
        return None
    count = ex.call("count", refs, v=len(refs))
    if c.kw.get("normalize"):
        total = sum(1 for v in c.ins[0].reshape(-1) if not is_missing(v))
        node = ex.div(count, ex.const(total, text=f"{total} rows"))
    else:
        node = count
    out = c.out_value(k, o)
    return node if abs(float(node.v) - float(out)) < 1e-9 else None


def _nunique(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    refs = _column_refs(c, o[0], dropna=bool(c.kw.get("dropna", True)))
    return ex.call("nunique", refs, v=c.out_value(k, o)) if refs else None


def _dtype(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    refs = _column_refs(c, o[0], dropna=False)
    return ex.call("dtype", refs, v=str(c.outs[k][o])) if refs else None


# ---- ops ----------------------------------------------------------------------------------

SMALL = {"city": ["Paris", "Tokyo", "Lima"], "units": [3, 5, 7], "price": [2.5, 4.0, 6.0]}
SERIES_VALUES = [3, 5, 2, 7]
SERIES_INDEX = ["Paris", "Tokyo", "Lima", "Oslo"]

OPS: list[OpSpec] = [
    OpSpec(
        "from_dict", CAT,
        lambda orient: pd.DataFrame.from_dict(SMALL, orient=orient),
        [],
        [choice("orient", "columns", ["columns", "index"], "dict keys become the columns, or the rows")],
        "pd.DataFrame.from_dict(dict(" + ", ".join(f"{k}={v!r}" for k, v in SMALL.items()) + "), orient={orient})",
        "Build a table from a dict of lists: each key names a column (or, with orient='index', a row).",
        "orient='columns': out[r, key] = data[key][r];  orient='index': out[key, c] = data[key][c]",
        None,
    ),
    OpSpec(
        "Series", CAT,
        lambda dtype: pd.Series(SERIES_VALUES, index=SERIES_INDEX, dtype=dtype),
        [],
        [choice("dtype", "int64", ["int64", "float64", "object", "string"], "type every value is stored as")],
        f"pd.Series({SERIES_VALUES!r}, index={SERIES_INDEX!r}, dtype={{dtype}})",
        "Build a one-column Series from a list of values, labelled by an index.",
        "out[index[i]] = values[i], stored as dtype",
        None,
    ),
    OpSpec(
        "tail", CAT, lambda df, n: df.tail(n), [TableArg("df", "sales")],
        [Param("n", "int", 3, help="number of rows from the bottom")],
        "{df}.tail({n})", "The last n rows.", "out = the last n rows of df; labels kept", source,
    ),
    OpSpec(
        "describe", CAT, lambda df: df.describe(), [TableArg("df", "scores")], [],
        "{df}.describe()",
        "Summary statistics (count, mean, std, min, quartiles, max) of every numeric column.",
        "out[stat, col] = stat(every value in df[col])", _describe,
    ),
    OpSpec(
        "value_counts", CAT,
        lambda s, normalize, ascending: s.value_counts(normalize=normalize, ascending=ascending),
        [TableArg("s", "sales", column="city")],
        [Param("normalize", "bool", False, help="fractions instead of counts"),
         Param("ascending", "bool", False, help="rarest value first")],
        "{s}.value_counts(normalize={normalize}, ascending={ascending})",
        "Count how often each distinct value appears in a Series.",
        "out[v] = number of cells equal to v (÷ total if normalize)", _value_counts,
    ),
    OpSpec(
        "nunique", CAT, lambda df, dropna: df.nunique(dropna=dropna), [TableArg("df", "sales_na")],
        [Param("dropna", "bool", True, help="don't count missing as a value")],
        "{df}.nunique(dropna={dropna})",
        "Number of distinct values in each column.",
        "out[col] = number of distinct values in df[col]", _nunique,
    ),
    OpSpec(
        "unique", CAT, lambda df, column: pd.Series(df[column].unique(), name=column), [TableArg("df", "sales")],
        [choice("column", "city", ["city", "product", "units", "price"], "column to list distinct values of")],
        "{df}[{column}].unique()",
        "The distinct values of a column, in order of first appearance.",
        "out = each value of df[column] the first time it appears", source,
    ),
    OpSpec(
        "sample", CAT,
        lambda df, n, random_state, replace: df.sample(n=n, random_state=random_state, replace=replace),
        [TableArg("df", "sales")],
        [Param("n", "int", 3, help="number of rows to draw"),
         Param("random_state", "int", 0, help="seed: same seed, same rows"),
         Param("replace", "bool", False, help="allow the same row twice")],
        "{df}.sample(n={n}, random_state={random_state}, replace={replace})",
        "n randomly chosen rows; a fixed random_state makes the pick repeatable.",
        "out = n rows of df picked at random; labels kept", source,
    ),
    OpSpec(
        "dtypes", CAT, lambda df: df.dtypes, [TableArg("df", "members")], [],
        "{df}.dtypes",
        "The data type of each column (text, integer, float, bool, datetime).",
        "out[col] = the one type that holds every value of df[col]", _dtype,
    ),
]

API_NAMES = {
    "from_dict": "pandas.DataFrame.from_dict",
    "Series": "pandas.Series",
    "value_counts": "pandas.Series.value_counts",
    "unique": "pandas.Series.unique",
}
