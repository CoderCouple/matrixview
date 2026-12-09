"""Transform: same-shaped (or one-column) results computed cell by cell or along a column.

New columns, element-wise math, window/cumulative ops, ranking, and the .str / .dt accessors.
"""

from __future__ import annotations

import pandas as pd

from ... import explain as ex
from ...core import OpSpec, Param
from ...tables import DATASETS, Dataset, TableArg, is_missing
from ..pandas_common import TableCtx, choice, source


# ---- a dataset with "long" decimals, for round() ----------------------------------------------


def _readings(n: int) -> pd.DataFrame:
    return pd.DataFrame({
        "sensor": ["A", "B", "C", "D", "E", "F"][:n],
        "value": [3.14159, 2.71828, 1.41421, 12.3456, 0.57721, 9.87654][:n],
        "weight": [0.125, 2.675, 10.05, 1.005, 7.777, 3.3333][:n],
    })


DATASETS.setdefault("sensor_readings", Dataset(_readings, 5, 6, "sensor readings with many decimals"))


# ---- explainer helpers --------------------------------------------------------------------


def _col(c: TableCtx, i: int, name: str) -> int:
    return c.in_cols[i].index(name)


def _num(n: ex.Node) -> bool:
    return not is_missing(n.v)


def _assign(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    r, j = o
    name = c.out_cols[k][j]
    if name in c.in_cols[0]:
        return c.ref(0, (r, _col(c, 0, name)))
    rev = ex.mul([c.ref(0, (r, _col(c, 0, "units"))), c.ref(0, (r, _col(c, 0, "price")))])
    if name == "revenue":
        return rev
    tax = c.kw["tax"]
    return ex.mul([rev, ex.const(1 + tax, text=f"1 + {tax}")])


def _apply_range(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    vals = c.along(0, o, c.kw["axis"])
    return ex.sub(ex.call("max", vals), ex.call("min", vals))


def _map(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    return ex.call("map", [c.ref(0, o)], v=c.out_value(k, o))


def _rank(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    x = c.ins[0]
    v = x[o]
    if is_missing(v):
        return None
    asc = c.kw.get("ascending", True)
    others = [w for w in x if not is_missing(w)]
    before = sum(1 for w in others if (w < v if asc else w > v))
    ties = sum(1 for w in others if w == v)
    word = "smaller" if asc else "larger"
    method = c.kw["method"]
    if method == "dense":
        distinct = len({w for w in others if (w < v if asc else w > v)})
        label = f"{distinct} distinct {word} values + 1"
    else:
        label = f"{before} {word}, {ties} tied → {method}"
    return ex.text(label, c.out_value(k, o))


def _lagged(c: TableCtx, r: int) -> int | None:
    p = c.kw["periods"]
    src = r - p
    return src if 0 <= src < c.ins[0].shape[0] else None


def _diff(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    r, j = o
    s = _lagged(c, r)
    if s is None:
        return None
    a, b = c.ref(0, (r, j)), c.ref(0, (s, j))
    return ex.sub(a, b) if _num(a) and _num(b) else None


def _pct(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    r, j = o
    s = _lagged(c, r)
    if s is None:
        return None
    a, b = c.ref(0, (r, j)), c.ref(0, (s, j))
    return ex.div(ex.sub(a, b), c.ref(0, (s, j))) if _num(a) and _num(b) else None


def _upto(c: TableCtx, o: tuple, column: str | None = None) -> list[ex.Node]:
    """Cells of the same column from the first row up to this row."""
    r = o[0]
    j = _col(c, 0, column) if column else (o[1] if len(o) == 2 else None)
    refs = [c.ref(0, (q, j)) if j is not None else c.ref(0, (q,)) for q in range(r + 1)]
    return [x for x in refs if _num(x)]


def _cumsum(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    refs = _upto(c, o, c.kw["column"])
    return (ex.add(refs) if len(refs) > 1 else refs[0]) if refs else None


def _cummax(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    refs = _upto(c, o)
    return (ex.call("max", refs) if len(refs) > 1 else refs[0]) if refs else None


def _expanding(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    refs = _upto(c, o)
    if len(refs) < c.kw["min_periods"]:
        return None
    return ex.add(refs) if len(refs) > 1 else refs[0]


def _rolling(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    r, j = o
    w = c.kw["window"]
    if r + 1 < w:
        return None
    refs = [c.ref(0, (q, j)) for q in range(r - w + 1, r + 1)]
    if not all(_num(x) for x in refs):
        return None
    return ex.div(ex.add(refs) if len(refs) > 1 else refs[0], ex.const(w))


def _clip(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    x = c.ref(0, o)
    return ex.call("min", [ex.call("max", [x, ex.const(c.kw["lower"])]), ex.const(c.kw["upper"])])


def _round(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    x = c.ref(0, o)
    out = c.out_value(k, o)
    if isinstance(x.v, str):
        return x
    return ex.call("round", [x, ex.const(c.kw["decimals"])], v=out)


def _accessor(fn: str, *params: str) -> ex.Explainer:
    def explain(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
        x = c.ref(0, o)
        if is_missing(x.v):
            return None
        return ex.call(fn, [x] + [ex.const(c.kw[p]) for p in params], v=c.out_value(k, o))

    return explain


# ---- ops ----------------------------------------------------------------------------------

T = "Transform"
CITY_TO_COUNTRY = {"Paris": "France", "Tokyo": "Japan"}

OPS: list[OpSpec] = [
    OpSpec(
        "assign", T,
        lambda df, tax: df.assign(revenue=df["units"] * df["price"], with_tax=lambda d: d["revenue"] * (1 + tax)),
        [TableArg("df", "sales")],
        [choice("tax", 0.1, [0.0, 0.1, 0.2], "tax rate added on top of revenue")],
        "{df}.assign(revenue={df}['units'] * {df}['price'], with_tax=lambda d: d['revenue'] * (1 + {tax}))",
        "Return a copy with new columns computed from existing ones (a later column can use an earlier one).",
        "revenue[r] = units[r] · price[r];  with_tax[r] = revenue[r] · (1 + tax)",
        _assign,
    ),
    OpSpec(
        "apply", T,
        lambda df, axis: df.apply(lambda s: s.max() - s.min(), axis=axis),
        [TableArg("df", "scores", index="name")],
        [choice("axis", 0, [0, 1], "0 = call the function once per column, 1 = once per row")],
        "{df}.apply(lambda s: s.max() - s.min(), axis={axis})",
        "Call a function on each column (axis=0) or each row (axis=1) and collect one result per call.",
        "out[c] = f(df[:, c]) for axis=0;  out[r] = f(df[r, :]) for axis=1 (here f = max − min)",
        _apply_range,
    ),
    OpSpec(
        "map", T,
        lambda s: s.map(CITY_TO_COUNTRY),
        [TableArg("s", "people", column="city")],
        [],
        "{s}.map(dict(Paris='France', Tokyo='Japan'))",
        "Replace each value of a Series by looking it up in a dict; values missing from the dict become NaN.",
        "out[r] = mapping[s[r]]  (NaN if s[r] is not a key)",
        _map,
    ),
    OpSpec(
        "sort_index", T,
        lambda df, axis, ascending: df.sort_index(axis=axis, ascending=ascending, kind="stable"),
        [TableArg("df", "sales", index="product")],
        [choice("axis", 0, [0, 1], "0 = sort rows by index label, 1 = sort columns by name"),
         Param("ascending", "bool", True, help="A → Z")],
        "{df}.sort_index(axis={axis}, ascending={ascending}, kind='stable')",
        "Reorder rows (or columns) by their labels instead of their values.",
        "rows reordered so the index labels are sorted; each row moves whole",
        source,
    ),
    OpSpec(
        "rank", T,
        lambda s, method, ascending: s.rank(method=method, ascending=ascending),
        [TableArg("s", "sales", column="price")],
        [choice("method", "average", ["average", "min", "max", "first", "dense"], "how tied values are ranked"),
         Param("ascending", "bool", True, help="smallest value gets rank 1")],
        "{s}.rank(method={method}, ascending={ascending})",
        "Give each value its position (1 = smallest) in sorted order; method decides what ties get.",
        "out[r] = 1 + number of values ranked before s[r] (ties resolved by method)",
        _rank,
    ),
    OpSpec(
        "shift", T,
        lambda df, periods: df.shift(periods),
        [TableArg("df", "temps")],
        [choice("periods", 1, [1, 2, -1], "rows to move down (negative = up)")],
        "{df}.shift({periods})",
        "Move values down (or up) by n rows, leaving the index where it is; the gap fills with NaN.",
        "out[r] = df[r − periods]  (NaN where that row doesn't exist)",
        source,
    ),
    OpSpec(
        "diff", T,
        lambda df, periods: df.diff(periods),
        [TableArg("df", "temps")],
        [choice("periods", 1, [1, 2, -1], "compare with the row this many rows back")],
        "{df}.diff({periods})",
        "Difference between each value and the value n rows earlier.",
        "out[r] = df[r] − df[r − periods]",
        _diff,
    ),
    OpSpec(
        "pct_change", T,
        lambda df, periods: df.pct_change(periods=periods),
        [TableArg("df", "temps")],
        [choice("periods", 1, [1, 2, -1], "compare with the row this many rows back")],
        "{df}.pct_change(periods={periods})",
        "Relative change from the value n rows earlier (0.1 = up 10%).",
        "out[r] = (df[r] − df[r − periods]) / df[r − periods]",
        _pct,
    ),
    OpSpec(
        "cumsum", T,
        lambda df, column: df[column].cumsum(),
        [TableArg("df", "sales")],
        [choice("column", "units", ["units", "price"], "column to add up")],
        "{df}[{column}].cumsum()",
        "Running total: each value plus every value above it.",
        "out[r] = df[0] + df[1] + … + df[r]",
        _cumsum,
    ),
    OpSpec(
        "cummax", T,
        lambda df: df.cummax(),
        [TableArg("df", "temps")],
        [],
        "{df}.cummax()",
        "Running maximum: the largest value seen so far, row by row.",
        "out[r] = max(df[0], df[1], …, df[r])",
        _cummax,
    ),
    OpSpec(
        "rolling_mean", T,
        lambda df, window: df.rolling(window).mean(),
        [TableArg("df", "temps")],
        [choice("window", 3, [2, 3, 4], "rows in each window")],
        "{df}.rolling({window}).mean()",
        "Moving average: the mean of each row and the window − 1 rows before it.",
        "out[r] = mean(df[r − window + 1 … r])  (NaN until the window is full)",
        _rolling,
    ),
    OpSpec(
        "expanding_sum", T,
        lambda df, min_periods: df.expanding(min_periods=min_periods).sum(),
        [TableArg("df", "temps")],
        [choice("min_periods", 1, [1, 2, 3], "rows needed before a result is given")],
        "{df}.expanding(min_periods={min_periods}).sum()",
        "A window that starts at the first row and grows by one row each step, summed.",
        "out[r] = df[0] + … + df[r]  (NaN while fewer than min_periods rows)",
        _expanding,
    ),
    OpSpec(
        "clip", T,
        lambda df, lower, upper: df.clip(lower=lower, upper=upper),
        [TableArg("df", "scores", index="name")],
        [Param("lower", "int", 70, help="values below become this"),
         Param("upper", "int", 85, help="values above become this")],
        "{df}.clip(lower={lower}, upper={upper})",
        "Limit values to a range: anything below lower becomes lower, above upper becomes upper.",
        "out[r, c] = min(max(df[r, c], lower), upper)",
        _clip,
    ),
    OpSpec(
        "round", T,
        lambda df, decimals: df.round(decimals),
        [TableArg("df", "sensor_readings")],
        [choice("decimals", 2, [0, 1, 2, -1], "digits after the decimal point (negative = tens, hundreds…)")],
        "{df}.round({decimals})",
        "Round every numeric column to a number of decimals (text columns are left as they are).",
        "out[r, c] = round(df[r, c], decimals)",
        _round,
    ),
    OpSpec(
        "str_upper", T,
        lambda s: s.str.upper(),
        [TableArg("s", "people", column="name")],
        [],
        "{s}.str.upper()",
        "Upper-case every string in a Series via the .str accessor.",
        "out[r] = s[r].upper()",
        _accessor("upper"),
    ),
    OpSpec(
        "str_contains", T,
        lambda s, pat: s.str.contains(pat),
        [TableArg("s", "sales", column="product")],
        [choice("pat", "e$", ["e$", "co", "^c", "ea"], "regular expression to look for")],
        "{s}.str.contains({pat})",
        "True where the string matches the pattern (a regular expression) anywhere.",
        "out[r] = pat found in s[r]",
        _accessor("contains", "pat"),
    ),
    OpSpec(
        "dt_day_name", T,
        lambda s: s.dt.day_name(),
        [TableArg("s", "sales", column="date")],
        [],
        "{s}.dt.day_name()",
        "The weekday name of each date, via the .dt accessor.",
        "out[r] = weekday of s[r]",
        _accessor("day_name"),
    ),
]

API_NAMES = {
    "apply": "pandas.DataFrame.apply",
    "map": "pandas.Series.map",
    "rank": "pandas.Series.rank",
    "cumsum": "pandas.Series.cumsum",
    "rolling_mean": "pandas.DataFrame.rolling",
    "expanding_sum": "pandas.DataFrame.expanding",
    "str_upper": "pandas.Series.str.upper",
    "str_contains": "pandas.Series.str.contains",
    "dt_day_name": "pandas.Series.dt.day_name",
}
