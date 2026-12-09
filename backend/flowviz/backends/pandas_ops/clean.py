"""Clean: find, drop, fill and fix values (missing cells, duplicates, column names, dtypes)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from ... import explain as ex
from ... import tables
from ...core import OpSpec
from ...tables import Dataset, TableArg, is_missing, same_cell
from ..pandas_common import TableCtx, choice, source

# ---- sample data this category needs ----------------------------------------------------


def _sales_gaps(n: int) -> pd.DataFrame:
    df = tables.DATASETS["sales_na"].build(n)
    if n > 5:
        df.loc[5, ["units", "price"]] = np.nan
    if n > 8:
        df.loc[8, "city"] = None
    return df


_DAYS = [1, 2, 3, 5, 6, 8, 9, 10, 12, 13]  # irregular on purpose: method='time' differs from 'linear'


def _readings(n: int) -> pd.DataFrame:
    nan = np.nan
    return pd.DataFrame(
        {"temp": [12.0, nan, nan, 15.0, 16.0, 17.5, nan, 19.0, 21.0, nan][:n],
         "humid": [nan, 68.0, 66.0, nan, 63.0, nan, nan, 60.0, 61.0, 59.0][:n]},
        index=pd.DatetimeIndex([f"2026-04-{d:02d}" for d in _DAYS[:n]], name="day"),
    )


def _signups(n: int) -> pd.DataFrame:
    return pd.DataFrame({
        "name": ["Ana", "Ben", "Ana", "Chen", "Ben", "Ana", "Dev", "Chen"][:n],
        "city": ["Paris", "Tokyo", "Paris", "Paris", "Lima", "Paris", "Lima", "Paris"][:n],
        "plan": ["free", "pro", "free", "free", "pro", "pro", "free", "free"][:n],
    })


tables.DATASETS.setdefault("sales_gaps", Dataset(_sales_gaps, 6, 10, "sales with gaps: a row may miss units, price or both"))
tables.DATASETS.setdefault("readings", Dataset(_readings, 7, 10, "sensor readings with gaps, indexed by (irregular) day"))
tables.DATASETS.setdefault("signups", Dataset(_signups, 6, 8, "sign-ups: name, city, plan; some rows repeat"))


# ---- params whose value is Python source --------------------------------------------------
# The UI sends choices back as strings, so keep=False, subset=None or a list can't be plain
# choice values. Instead such a choice holds the Python text itself ("False", "['name', 'city']"):
# the code template shows it unquoted and the op evaluates the same text.


class Code(str):
    """A code template whose `raw` params are inserted as source, not repr'd."""

    raw: tuple[str, ...] = ()

    def __new__(cls, template: str, *raw: str) -> "Code":
        obj = super().__new__(cls, template)
        obj.raw = raw
        return obj

    def format(self, *args: Any, **kw: Any) -> str:  # type: ignore[override]
        for name in self.raw:
            if name in kw:
                try:
                    v = eval(kw[name], {})  # noqa: S307 — our own repr of a fixed choice
                except Exception:
                    v = None
                if isinstance(v, str):
                    kw[name] = v
        return str.format(self, *args, **kw)


def py(src: str) -> Any:
    """The value of a raw choice (one of our fixed choice strings)."""
    return eval(src, {"np": np, "str": str})  # noqa: S307 — choices are validated against a fixed list


# ---- explainers ------------------------------------------------------------------------------


def _flat(c: TableCtx, k: int, o: tuple) -> int:
    return int(np.ravel_multi_index(o, c.outs[k].shape)) if o else 0


def _same_place(fn: str) -> ex.Explainer:
    """Output has the input's shape; cell → fn(that cell) (isna / notna)."""

    def explain(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
        if c.outs[k].shape != c.ins[0].shape:
            return None
        return ex.call(fn, [c.ref_flat(0, _flat(c, k, o))], v=bool(c.out_value(k, o)))

    return explain


def _changed_cell(label: str) -> ex.Explainer:
    """Unchanged cells are copies; changed ones show `label(input cell)`."""

    def explain(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
        flat = _flat(c, k, o)
        out = c.out_value(k, o)
        deps = c.deps.get((k, flat)) or []
        if not deps:
            if c.outs[k].shape == c.ins[0].shape:  # untraced (e.g. dtype unchanged) — same place
                deps = [(0, flat)]
            else:
                return None
        i, f = deps[0]
        ref = c.ref_flat(i, f)
        if same_cell(ref.v, out) and type(ref.v) is type(out):
            return ref
        name = label.format(**{k_: str(v) for k_, v in c.kw.items()})
        return ex.call(name, [ref], v=out)

    return explain


def _replaced(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    flat = _flat(c, k, o)
    out = c.out_value(k, o)
    deps = c.deps.get((k, flat)) or ([(0, flat)] if c.outs[k].shape == c.ins[0].shape else [])
    if not deps:
        return None
    ref = c.ref_flat(*deps[0])
    if same_cell(ref.v, out):
        return ref
    return ex.where(ex.text(f"{ref.v!r} is in to_replace", True), ex.const(out, text=repr(out) if isinstance(out, str) else None), ref)


def _key_cols(c: TableCtx) -> list[int]:
    cols = c.in_cols[0]
    subset = py(c.kw.get("subset", "None"))
    if subset is None:
        return list(range(len(cols)))
    subset = [subset] if isinstance(subset, str) else list(subset)
    return [cols.index(s) for s in subset]


def _duplicated(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    x = c.ins[0]
    r = o[0]
    cols = _key_cols(c)
    keep = py(c.kw.get("keep", "'first'"))
    key = [x[r, j] for j in cols]
    same = [q for q in range(x.shape[0]) if q != r and all(same_cell(x[q, j], v) for j, v in zip(cols, key))]
    if keep == "first":
        twins = [q for q in same if q < r]
    elif keep == "last":
        twins = [q for q in same if q > r]
    else:
        twins = same
    out = bool(c.out_value(k, o))
    names = ", ".join(c.in_cols[0][j] for j in cols)
    if twins:
        label = f"row {r} has the same {names} as row {twins[0]}"
    elif same:
        label = f"row {r} is the {'first' if keep == 'first' else 'last'} of its repeats (kept)"
    else:
        label = f"no other row has this {names}"
    return ex.text(label, out)


def _interpolated(c: TableCtx, k: int, o: tuple) -> ex.Node | None:
    x = c.ins[0]
    r, j = o
    out = c.out_value(k, o)
    if is_missing(out):
        return None
    if not is_missing(x[r, j]):
        return c.ref(0, (r, j))
    col = x[:, j]
    prev = next((q for q in range(r - 1, -1, -1) if not is_missing(col[q])), None)
    nxt = next((q for q in range(r + 1, len(col)) if not is_missing(col[q])), None)
    if prev is None or nxt is None:  # edge: filled with the nearest known value
        q = prev if nxt is None else nxt
        node = c.ref(0, (q, j)) if q is not None else None
    else:
        if c.kw.get("method") == "time":
            pos = [d - _DAYS[0] for d in _DAYS[: x.shape[0]]]
        else:
            pos = list(range(x.shape[0]))
        a, b = c.ref(0, (prev, j)), c.ref(0, (nxt, j))
        num, den = pos[r] - pos[prev], pos[nxt] - pos[prev]
        frac = ex.const(num / den, text=f"{num}/{den}")
        node = ex.add([a, ex.mul([ex.sub(b, a), frac])])
    if node is None or not same_cell(float(node.v), float(out)):
        return None
    return node


# ---- the ops ------------------------------------------------------------------------------

SUBSET_DUP = ["None", "'name'", "['name', 'city']"]
KEEP = ["'first'", "'last'", "False"]

API_NAMES = {
    "drop_columns": "pandas.DataFrame.drop",
    "rename_columns": "pandas.DataFrame.rename",
}

OPS: list[OpSpec] = [
    OpSpec(
        "isna", "Clean", lambda df: df.isna(), [TableArg("df", "sales_gaps")], [],
        "{df}.isna()",
        "Mark every missing cell (NaN, None, NaT) with True, everything else with False.",
        "out[r, c] = df[r, c] is missing",
        _same_place("isna"),
    ),
    OpSpec(
        "notna", "Clean", lambda df: df.notna(), [TableArg("df", "sales_gaps")], [],
        "{df}.notna()",
        "Mark every present (non-missing) cell with True and missing cells with False.",
        "out[r, c] = df[r, c] is not missing",
        _same_place("notna"),
    ),
    OpSpec(
        "dropna", "Clean",
        lambda df, how, subset: df.dropna(how=how, subset=py(subset)),
        [TableArg("df", "sales_gaps")],
        [choice("how", "any", ["any", "all"], "drop a row if any / all of the checked cells are missing"),
         choice("subset", "None", ["None", "['units']", "['units', 'price']"], "columns to check (None = all)")],
        Code("{df}.dropna(how={how}, subset={subset})", "subset"),
        "Drop rows that have missing values (in any or all of the checked columns).",
        "row kept unless how(df[r, c] is missing for c in subset); kept rows are copied unchanged",
        source,
    ),
    OpSpec(
        "ffill", "Clean",
        lambda df, limit: df.ffill(limit=py(limit)),
        [TableArg("df", "readings")],
        [choice("limit", "None", ["None", "1", "2"], "fill at most this many missing cells in a row")],
        Code("{df}.ffill(limit={limit})", "limit"),
        "Forward-fill: each missing cell takes the last known value above it in its column.",
        "out[r, c] = df[r, c] if present, else the nearest present df[r', c] with r' < r",
        source,
    ),
    OpSpec(
        "interpolate", "Clean",
        lambda df, method, limit_direction: df.interpolate(method=method, limit_direction=limit_direction),
        [TableArg("df", "readings")],
        [choice("method", "linear", ["linear", "time"], "linear: rows equally spaced; time: spaced by the day index"),
         choice("limit_direction", "forward", ["forward", "backward", "both"], "which way gaps at the edges are filled")],
        "{df}.interpolate(method={method}, limit_direction={limit_direction})",
        "Fill missing cells on the straight line between the known values around them.",
        "out[r, c] = a + (b − a) · (r − ra)/(rb − ra), a = df[ra, c] above, b = df[rb, c] below",
        _interpolated,
    ),
    OpSpec(
        "drop_duplicates", "Clean",
        lambda df, subset, keep: df.drop_duplicates(subset=py(subset), keep=py(keep)),
        [TableArg("df", "signups")],
        [choice("subset", "None", SUBSET_DUP, "columns that must match for rows to count as repeats (None = all)"),
         choice("keep", "'first'", KEEP, "which repeat survives; False drops every repeated row")],
        Code("{df}.drop_duplicates(subset={subset}, keep={keep})", "subset", "keep"),
        "Remove repeated rows, keeping the first (or last, or none) of each set of repeats.",
        "row kept unless an earlier (keep='first') row has the same subset values; kept rows copied",
        source,
    ),
    OpSpec(
        "duplicated", "Clean",
        lambda df, subset, keep: df.duplicated(subset=py(subset), keep=py(keep)),
        [TableArg("df", "signups")],
        [choice("subset", "None", SUBSET_DUP, "columns that must match for rows to count as repeats (None = all)"),
         choice("keep", "'first'", KEEP, "which repeat is NOT marked; False marks them all")],
        Code("{df}.duplicated(subset={subset}, keep={keep})", "subset", "keep"),
        "Mark each row True if it repeats another row (the one drop_duplicates would remove).",
        "out[r] = some earlier row (keep='first') has the same values as row r in subset",
        _duplicated,
    ),
    OpSpec(
        "drop_columns", "Clean",
        lambda df, columns: df.drop(columns=py(columns)),
        [TableArg("df", "sales")],
        [choice("columns", "'date'", ["'date'", "['date', 'price']", "['city', 'product']"], "column(s) to remove")],
        Code("{df}.drop(columns={columns})", "columns"),
        "Remove whole columns by name; the other columns are unchanged.",
        "out = df without the named columns",
        source,
    ),
    OpSpec(
        "rename_columns", "Clean",
        lambda df, columns: df.rename(columns=py(columns)),
        [TableArg("df", "sales")],
        [choice("columns", "dict(units='qty')",
                ["dict(units='qty')", "dict(city='town', product='item')", "str.upper", "str.title"],
                "old → new names (a dict), or a function applied to every name")],
        Code("{df}.rename(columns={columns})", "columns"),
        "Give columns new names; the values don't change.",
        "out[r, new(c)] = df[r, c]",
        source,
    ),
    OpSpec(
        "astype", "Clean",
        lambda df, column, dtype: df.astype({column: dtype}),
        [TableArg("df", "sales")],
        [choice("column", "units", ["units", "price"], "column to convert"),
         choice("dtype", "float64", ["float64", "int64", "str", "category"], "type to convert it to")],
        Code("{df}.astype(dict({column}={dtype}))", "column"),
        "Convert one column to another type (int64 truncates decimals; str makes text).",
        "out[r, column] = dtype(df[r, column]); other columns unchanged",
        _changed_cell("{dtype}"),
    ),
    OpSpec(
        "replace", "Clean",
        lambda df, args: df.replace(*py(f"({args},)")),
        [TableArg("df", "sales")],
        [choice("args", "'Paris', 'Rome'",
                ["'Paris', 'Rome'", "['tea', 'coffee'], 'drink'", "[2.5, 6.0], [3.0, 5.5]", "2.5, np.nan"],
                "to_replace, value — what to look for and what to put instead")],
        Code("{df}.replace({args})", "args"),
        "Swap every cell equal to a given value (or one of a list) for a new value.",
        "out[r, c] = value if df[r, c] matches to_replace else df[r, c]",
        _replaced,
    ),
]
