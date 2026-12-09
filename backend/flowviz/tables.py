"""Tables (pandas DataFrames/Series) in the one wire format of docs/TENSOR_MODEL.md.

A table travels like a matrix — `shape` [rows, cols], `data` flat row-major —
plus what a matrix doesn't have: column names and dtypes, row index labels, and
cells that may be text, dates, lists or missing. Every cell still has one
address (its flat index), so edges, highlighting and explanations work as for
tensors.

Inputs are small, realistic sample datasets rather than random numbers, so a
groupby reads "units per city" instead of "column 3 by column 1".
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from .core import MAX_ELEMENTS, OpError, row_major_strides

MISSING = "missing"  # special marker for NaN / None / NaT cells


# ---- sample datasets ----------------------------------------------------------------------


def _sales(n: int) -> pd.DataFrame:
    cities = ["Paris", "Tokyo", "Paris", "Lima", "Tokyo", "Paris", "Lima", "Tokyo", "Paris", "Lima"]
    products = ["tea", "coffee", "coffee", "tea", "tea", "cake", "coffee", "cake", "tea", "cake"]
    units = [3, 5, 2, 7, 4, 1, 6, 2, 5, 3]
    price = [2.5, 4.0, 4.0, 2.5, 2.5, 6.0, 4.0, 6.0, 2.5, 6.0]
    return pd.DataFrame({
        "date": pd.date_range("2026-01-05", periods=n, freq="D"),
        "city": cities[:n], "product": products[:n], "units": units[:n], "price": price[:n],
    })


def _sales_na(n: int) -> pd.DataFrame:
    df = _sales(n)
    df["units"] = df["units"].astype("float64")
    if n > 2:
        df.loc[2, "units"] = np.nan
    if n > 4:
        df.loc[4, "price"] = np.nan
    return df


def _people(n: int) -> pd.DataFrame:
    return pd.DataFrame({
        "id": [1, 2, 3, 4, 5, 6][:n],
        "name": ["Ana", "Ben", "Chen", "Dev", "Eli", "Fay"][:n],
        "city": ["Paris", "Tokyo", "Paris", "Lima", "Tokyo", "Lima"][:n],
        "age": [34, 28, 45, 23, 39, 31][:n],
    })


def _orders(n: int) -> pd.DataFrame:
    return pd.DataFrame({
        "order": [101, 102, 103, 104, 105, 106][:n],
        "id": [1, 2, 2, 4, 7, 1][:n],
        "amount": [20.0, 35.5, 12.0, 50.0, 8.5, 15.0][:n],
    })


def _scores(n: int) -> pd.DataFrame:
    return pd.DataFrame({
        "name": ["Ana", "Ben", "Chen", "Dev", "Eli"][:n],
        "math": [90, 72, 85, 64, 78][:n],
        "physics": [82, 68, 91, 70, 74][:n],
        "chem": [75, 80, 88, 59, 83][:n],
    })


def _scores_long(n: int) -> pd.DataFrame:
    wide = _scores(max(1, math.ceil(n / 3)))
    long = wide.melt(id_vars="name", var_name="subject", value_name="score")
    return long.sort_values(["name", "subject"], kind="stable").head(n).reset_index(drop=True)


def _temps(n: int) -> pd.DataFrame:
    return pd.DataFrame(
        {"temp": [12.0, 14.5, 13.0, 17.5, 16.0, 19.0, 18.5, 21.0, 20.0, 22.5][:n]},
        index=pd.date_range("2026-03-01", periods=n, freq="D", name="day"),
    )


def _tags(n: int) -> pd.DataFrame:
    return pd.DataFrame({
        "post": ["intro", "pandas", "numpy", "plots"][:n],
        "tags": [["python"], ["python", "data"], ["arrays", "python", "math"], []][:n],
    })


@dataclass
class Dataset:
    build: Any
    rows: int  # default number of rows
    max_rows: int
    about: str


DATASETS: dict[str, Dataset] = {
    "sales": Dataset(_sales, 6, 10, "daily sales: date, city, product, units, price"),
    "sales_na": Dataset(_sales_na, 6, 10, "sales with some missing values"),
    "people": Dataset(_people, 4, 6, "people: id, name, city, age"),
    "orders": Dataset(_orders, 5, 6, "orders: order number, person id, amount"),
    "scores": Dataset(_scores, 4, 5, "test scores, wide: one column per subject"),
    "scores_long": Dataset(_scores_long, 6, 15, "test scores, long: one row per (name, subject)"),
    "temps": Dataset(_temps, 7, 10, "daily temperatures, indexed by day"),
    "tags": Dataset(_tags, 4, 4, "blog posts with a list of tags each"),
}


@dataclass
class TableArg:
    """A DataFrame (or one column as a Series) input built from a sample dataset."""

    name: str
    dataset: str
    column: str | None = None  # set → the input is this column as a Series
    rows: int | None = None
    index: str | None = None  # set_index(...) after building

    def to_json(self) -> dict:
        ds = DATASETS[self.dataset]
        df = self.frame({})
        return {
            "name": self.name,
            "kind": "series" if self.column else "table",
            "dataset": self.dataset,
            "about": ds.about,
            "column": self.column,
            "rows": len(df),
            "maxRows": ds.max_rows,
            "columns": [] if self.column else [str(c) for c in df.columns],
            # Tensor-style fields so generic UI code (shape badges, diagrams) keeps working.
            "shape": [len(df)] if self.column else [len(df), df.shape[1]],
            "init": "arange",
            "dtype": "object",
            "low": 0,
            "high": 0,
        }

    def frame(self, req: dict) -> pd.DataFrame | pd.Series:
        ds = DATASETS[req.get("dataset", self.dataset)]
        shape = req.get("shape") or []
        rows = int(req.get("rows") or (shape[0] if shape else 0) or self.rows or ds.rows)
        if not 1 <= rows <= ds.max_rows:
            raise OpError(f"Input '{self.name}': rows must be between 1 and {ds.max_rows}")
        df = ds.build(rows)
        if self.index:
            df = df.set_index(self.index)
        if self.column:
            return df[self.column].copy()
        return df


# ---- wire format --------------------------------------------------------------------------


def _label(v: Any) -> Any:
    if isinstance(v, tuple):
        return " / ".join(str(_label(x)) for x in v)
    if isinstance(v, pd.Timestamp):
        return v.strftime("%Y-%m-%d") if v == v.normalize() else str(v)
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating, float)):
        return float(v) if np.isfinite(v) else str(v)
    if isinstance(v, (np.bool_, bool)):
        return bool(v)
    return v if isinstance(v, (int, str)) else str(v)


def is_missing(v: Any) -> bool:
    if v is None or v is pd.NaT or v is pd.NA:
        return True
    try:
        return bool(isinstance(v, (float, np.floating)) and math.isnan(v))
    except TypeError:
        return False


def cell_json(v: Any) -> Any:
    """A cell as JSON: number | bool | str | None (None = missing, see `special`)."""
    if is_missing(v):
        return None
    if isinstance(v, (np.bool_, bool)):
        return bool(v)
    if isinstance(v, (np.integer, int)):
        return int(v)
    if isinstance(v, (np.floating, float)):
        return float(str(v)) if np.isfinite(v) else None
    if isinstance(v, pd.Timestamp):
        return _label(v)
    if isinstance(v, pd.Timedelta):
        return str(v)
    if isinstance(v, (list, tuple, np.ndarray)):
        return "[" + ", ".join(repr(x) if isinstance(x, str) else str(x) for x in v) + "]"
    return v if isinstance(v, str) else str(v)


def as_frame(obj: Any) -> pd.DataFrame:
    if isinstance(obj, pd.DataFrame):
        return obj
    if isinstance(obj, pd.Series):
        return obj.to_frame(name=obj.name if obj.name is not None else 0)
    raise TypeError(type(obj))


def cells(obj: Any) -> np.ndarray:
    """Cell values as a 2-D (frame) / 1-D (series) / 0-d object array, row-major."""
    if isinstance(obj, pd.DataFrame):
        return np.array([[obj.iat[r, c] for c in range(obj.shape[1])] for r in range(obj.shape[0])], dtype=object).reshape(obj.shape)
    if isinstance(obj, pd.Series):
        return np.array(list(obj.array), dtype=object).reshape(len(obj))
    return np.array(obj, dtype=object).reshape(())


def _dtype_kind(dtypes: list[str]) -> str:
    kinds = set()
    for d in dtypes:
        kinds.add("float" if d.startswith("float") else "int" if d.startswith(("int", "Int")) else "uint"
                  if d.startswith("uint") else "bool" if d == "bool" else "mixed")
    return kinds.pop() if len(kinds) == 1 else "mixed"


def table_data(id: str, role: str, name: str, obj: Any) -> dict:
    """TensorData for a DataFrame / Series / scalar."""
    if isinstance(obj, pd.Index):
        obj = obj.to_series(index=range(len(obj)), name=obj.name)
    if not isinstance(obj, (pd.DataFrame, pd.Series)):
        return _scalar_data(id, role, name, obj)

    series = isinstance(obj, pd.Series)
    vals = cells(obj)
    flat = vals.reshape(-1)
    if flat.size > MAX_ELEMENTS:
        raise OpError(f"'{name}' has {flat.size} cells; limit is {MAX_ELEMENTS}")
    data, special = [], {}
    for i, v in enumerate(flat):
        j = cell_json(v)
        data.append(j)
        if j is None:
            special[str(i)] = MISSING if not isinstance(v, (float, np.floating)) else "nan"
    nums = [v for v in data if isinstance(v, (int, float)) and not isinstance(v, bool)]
    columns = (
        [{"name": str(_label(obj.name)) if obj.name is not None else "", "dtype": str(obj.dtype)}]
        if series else [{"name": str(_label(c)), "dtype": str(obj[c].dtype) if obj.columns.is_unique else str(obj.dtypes.iloc[i])}
                        for i, c in enumerate(obj.columns)]
    )
    dtypes = [c["dtype"] for c in columns]
    shape = list(vals.shape)
    return {
        "id": id,
        "role": role,
        "name": name,
        "shape": shape,
        "rank": len(shape),
        "kind": "series" if series else "table",
        "dtype": dtypes[0] if series else "DataFrame",
        "dtypeKind": _dtype_kind(dtypes),
        "size": int(flat.size),
        "strides": row_major_strides(tuple(shape)),
        "data": data,
        "special": special,
        "stats": {
            "min": min(nums) if nums else None,
            "max": max(nums) if nums else None,
            "hasNegative": any(v < 0 for v in nums),
            "nonFinite": len(special),
        },
        "columns": columns,
        "index": {
            "name": "/".join(str(n) for n in obj.index.names if n is not None) or None,
            "labels": [_label(v) for v in obj.index],
            "default": isinstance(obj.index, pd.RangeIndex) and obj.index.start == 0 and obj.index.step == 1,
        },
    }


def _scalar_data(id: str, role: str, name: str, value: Any) -> dict:
    j = cell_json(value)
    kind = ("bool" if isinstance(j, bool) else "int" if isinstance(j, int) else "float"
            if isinstance(j, float) else "mixed")
    dtype = str(getattr(value, "dtype", type(value).__name__))
    return {
        "id": id, "role": role, "name": name, "shape": [], "rank": 0, "kind": "scalar",
        "dtype": dtype, "dtypeKind": kind, "size": 1, "strides": [], "data": [j],
        "special": {"0": MISSING} if j is None else {},
        "stats": {"min": j if kind in ("int", "float") else None, "max": j if kind in ("int", "float") else None,
                  "hasNegative": kind in ("int", "float") and j < 0, "nonFinite": int(j is None)},
    }


# ---- tracing helpers --------------------------------------------------------------------


def keyed(obj: Any) -> dict[Any, Any]:
    """Output cells keyed by (row label, column label) — or by position when labels repeat."""
    if isinstance(obj, pd.Index):
        obj = obj.to_series(index=range(len(obj)))
    if isinstance(obj, pd.DataFrame):
        rows = list(obj.index) if obj.index.is_unique else list(range(len(obj)))
        cols = list(obj.columns) if obj.columns.is_unique else list(range(obj.shape[1]))
        return {(r, c): obj.iat[i, j] for i, r in enumerate(rows) for j, c in enumerate(cols)}
    if isinstance(obj, pd.Series):
        rows = list(obj.index) if obj.index.is_unique else list(range(len(obj)))
        return {(r,): v for r, v in zip(rows, obj.array)}
    return {(): obj}


def same_cell(a: Any, b: Any) -> bool:
    if is_missing(a) or is_missing(b):
        return is_missing(a) and is_missing(b)
    if isinstance(a, (list, np.ndarray)) or isinstance(b, (list, np.ndarray)):
        return list(a) == list(b) if isinstance(a, (list, np.ndarray)) and isinstance(b, (list, np.ndarray)) else False
    try:
        if isinstance(a, (int, float, np.number)) and isinstance(b, (int, float, np.number)) and not isinstance(a, bool):
            return bool(np.isclose(float(a), float(b), rtol=1e-9, atol=1e-12))
        return bool(a == b)
    except (TypeError, ValueError):
        return False


def nudges(v: Any) -> list[Any]:
    """Replacement values for one input cell, strongest first."""
    if is_missing(v):
        return [999.0, "⁂"]
    if isinstance(v, (bool, np.bool_)):
        return [not v]
    if isinstance(v, (int, np.integer)):
        return [int(v) + 1000, int(v) - 1000]
    if isinstance(v, (float, np.floating)):
        return [float(v) + 1000.0, float(v) - 1000.0]
    if isinstance(v, pd.Timestamp):
        return [v + pd.Timedelta(days=1000)]
    if isinstance(v, (list, tuple, np.ndarray)):
        return [list(v) + ["⁂"]]
    return [f"{v}⁂"]


def with_cell(obj: pd.DataFrame | pd.Series, flat: int, value: Any) -> pd.DataFrame | pd.Series:
    out = obj.copy()
    if isinstance(out, pd.Series):
        if isinstance(value, list):
            out = out.astype(object)
        out.iloc[flat] = value
        return out
    r, c = divmod(flat, out.shape[1])
    col = out.columns[c]
    if isinstance(value, list) or (isinstance(value, str) and out[col].dtype.kind in "biufM"):
        out[col] = out[col].astype(object)
    elif isinstance(value, float) and out[col].dtype.kind in "biu":
        out[col] = out[col].astype("float64")
    out.iat[r, c] = value
    return out
