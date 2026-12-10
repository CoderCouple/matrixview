"""pandas backend: DataFrame/Series ops on small sample datasets.

Differs from the array backends in three ways (everything else — the RunResult
format, edges, explanations — is shared):
  * inputs are sample tables (tables.DATASETS), not generated arrays;
  * cells can be text, dates, lists or missing, so tables carry column names,
    dtypes and index labels (tables.table_data);
  * tracing lines output cells up by (row label, column label), so ops that
    move, group or join rows (groupby, merge, pivot) still get correct
    "this output cell came from these input cells" edges.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from .. import explain as ex
from ..core import SCHEMA_VERSION, Backend, OpError, OpSpec, Param, render_code
from ..tables import TableArg, cells, keyed, nudges, same_cell, table_data, with_cell
from .pandas_common import S, TableCtx, agg, choice, source  # noqa: F401 (re-exported for op modules)

MAX_TRACE_CELLS = 240


# ---- the backend ----------------------------------------------------------------------------


class PandasBackend(Backend):
    name = "pandas"
    label = "pandas"
    code_prefix = "pd"
    array_ctor = "DataFrame"
    default_float = "float64"

    @property
    def version(self) -> str:
        return pd.__version__

    def from_numpy(self, arr: np.ndarray) -> Any:  # tables are built from datasets, not arrays
        return pd.DataFrame(arr)

    def to_numpy(self, value: Any) -> np.ndarray:
        return cells(value)

    def seed(self, seed: int) -> None:
        np.random.seed(seed)

    def api_ref(self, op_name: str) -> tuple[Any, str]:
        qual = API_NAMES.get(op_name, f"pandas.DataFrame.{op_name}")
        obj: Any = pd
        for part in qual.split(".")[1:]:
            obj = getattr(obj, part, None)
            if obj is None:
                break
        return obj, qual

    def docs_url(self, qualname: str) -> str | None:
        return f"https://pandas.pydata.org/docs/reference/api/{qualname}.html"

    def format_value(self, arr: np.ndarray, dtype: str) -> str:
        return repr(arr)

    # --- running ----------------------------------------------------------------------

    def _call(self, spec: OpSpec, frames: list, kwargs: dict) -> list[tuple[str, Any]]:
        try:
            result = spec.fn(*frames, **kwargs)
        except Exception as e:  # pandas' own message is the useful part
            raise OpError(f"{type(e).__name__}: {e}") from e
        if isinstance(result, tuple) and not isinstance(result, pd.Index):
            return [(f"out{i}", r) for i, r in enumerate(result)]
        if isinstance(result, np.ndarray):
            result = pd.Series(result)
        return [("out", result)]

    def run(self, op_name: str, inputs: dict[str, dict], params: dict[str, Any], seed: int = 0) -> dict:
        spec = self.ops.get(op_name)
        if spec is None:
            raise OpError(f"Unknown op '{op_name}' for backend '{self.name}'")
        frames = [arg.frame(inputs.get(arg.name, {})) for arg in spec.inputs]
        try:
            kwargs = {p.name: p.coerce(params.get(p.name, p.default)) for p in spec.params}
        except (TypeError, ValueError) as e:
            raise OpError(f"Bad parameter: {e}") from e
        return self.run_frames(op_name, frames, kwargs, seed)[0]

    def run_frames(self, op_name: str, frames: list, kwargs: dict, seed: int = 0) -> tuple[dict, list[tuple[str, Any]]]:
        """Run an op on given tables (the code playground's own DataFrames, not sample
        datasets): (the RunResult, the raw outputs)."""
        spec = self.ops[op_name]
        self.seed(seed)
        outputs = self._call(spec, frames, kwargs)

        tensors = [table_data(f"i{k}", "input", a.name, f) for k, (a, f) in enumerate(zip(spec.inputs, frames))]
        tensors += [table_data(f"o{k}", "output", n, o) for k, (n, o) in enumerate(outputs)]

        n_cells = sum(t["size"] for t in tensors if t["role"] == "input")
        edges, note = [], None
        if not frames:
            note = "Op has no table inputs."
        elif n_cells > MAX_TRACE_CELLS:
            note = f"Cell tracing skipped (> {MAX_TRACE_CELLS} input cells)."
        else:
            edges = self._trace(spec, frames, kwargs, seed, outputs)

        return ({
            "version": SCHEMA_VERSION,
            "backend": self.name,
            "op": spec.name,
            "code": render_code(spec, kwargs),
            "tensors": tensors,
            "edges": edges,
            "traceNote": note,
            "explain": self._explain_tables(spec, frames, kwargs, outputs, edges),
        }, outputs)

    def _trace(self, spec: OpSpec, frames: list, kwargs: dict, seed: int, outputs: list) -> list[list]:
        """Nudge one input cell at a time; an output cell depends on it if, at the same
        (row label, column label), its value changes or it disappears."""
        base = [keyed(o) for _, o in outputs]
        order = [{key: n for n, key in enumerate(b)} for b in base]
        found: set[tuple[int, int, int, int]] = set()
        for i, frame in enumerate(frames):
            flat_vals = cells(frame).reshape(-1)
            for j, v in enumerate(flat_vals):
                for nudge in nudges(v):
                    probe = list(frames)
                    try:
                        probe[i] = with_cell(frame, j, nudge)
                        self.seed(seed)
                        new = [keyed(o) for _, o in self._call(spec, probe, kwargs)]
                    except (OpError, TypeError, ValueError):
                        continue
                    for k, (b, n) in enumerate(zip(base, new)):
                        for key, val in b.items():
                            if key not in n or not same_cell(val, n[key]):
                                found.add((k, order[k][key], i, j))
                    break
        return [[f"o{k}", e, f"i{i}", j] for k, e, i, j in sorted(found)]

    def _explain_tables(self, spec, frames, kwargs, outputs, edges) -> dict:
        result: dict[str, Any] = {"rule": spec.rule, "items": None, "note": None}
        if spec.explain is None:
            result["note"] = "No cell-by-cell calculation for this op yet."
            return result
        deps: dict[tuple[int, int], list[tuple[int, int]]] = {}
        for oid, of, iid, inf in edges:
            deps.setdefault((int(oid[1:]), of), []).append((int(iid[1:]), inf))
        def cols(obj):
            if isinstance(obj, pd.DataFrame):
                return [str(c) for c in obj.columns]
            return [str(getattr(obj, "name", "") or "")]
        ctx = TableCtx([cells(f) for f in frames], kwargs, [cells(o) for _, o in outputs], deps,
                       [cols(f) for f in frames], [cols(o) for _, o in outputs])
        result["items"], result["note"] = ex.explain_all(spec.explain, ctx)
        return result

    # --- catalog ------------------------------------------------------------------------

    def build_ops(self) -> list[OpSpec]:
        from .pandas_ops import MODULES

        ops = list(OPS)
        for mod in MODULES:
            ops += mod.OPS
            API_NAMES.update(getattr(mod, "API_NAMES", {}))
        names = [o.name for o in ops]
        dupes = {n for n in names if names.count(n) > 1}
        if dupes:
            raise RuntimeError(f"duplicate pandas op names: {sorted(dupes)}")
        return ops


# Ops whose docs live somewhere other than pandas.DataFrame.<name>.
API_NAMES = {
    "merge": "pandas.merge",
    "groupby_agg": "pandas.DataFrame.groupby",
}

SALES_COLS = ["city", "product"]
AGGS = ["sum", "mean", "count", "min", "max"]

OPS: list[OpSpec] = [
    # --- the three "rows move" ops, built first ------------------------------------------------
    OpSpec(
        "groupby_agg", "Aggregate",
        lambda df, by, value, agg: df.groupby(by)[value].agg(agg),
        [TableArg("df", "sales")],
        [choice("by", "city", SALES_COLS, "column to group rows by"),
         choice("value", "units", ["units", "price"], "column to aggregate"),
         choice("agg", "sum", AGGS, "how to combine each group's values")],
        "{df}.groupby({by})[{value}].agg({agg})",
        "Split rows into groups by a key column, then combine each group's values into one.",
        "out[g] = agg(value of every row whose key is g)",
        agg("agg", value_param="value"),
    ),
    OpSpec(
        "merge", "Combine",
        lambda left, right, on, how: pd.merge(left, right, on=on, how=how),
        [TableArg("left", "people"), TableArg("right", "orders")],
        [choice("on", "id", ["id"], "key column both tables share"),
         choice("how", "inner", ["inner", "left", "right", "outer"], "which keys to keep")],
        "pd.merge({left}, {right}, on={on}, how={how})",
        "Join two tables: each output row pairs a left row with a right row that has the same key.",
        "row = left row + right row where left[on] == right[on]",
        source,
    ),
    OpSpec(
        "pivot_table", "Reshape",
        lambda df, index, columns, values, aggfunc: df.pivot_table(index=index, columns=columns, values=values, aggfunc=aggfunc),
        [TableArg("df", "sales")],
        [choice("index", "city", ["city", "date"], "column whose values become the rows"),
         choice("columns", "product", ["product", "date"], "column whose values become the columns"),
         choice("values", "units", ["units", "price"], "column to aggregate in each cell"),
         choice("aggfunc", "sum", AGGS, "how to combine values that land in the same cell")],
        "{df}.pivot_table(index={index}, columns={columns}, values={values}, aggfunc={aggfunc})",
        "Spread one column across new columns: rows by one key, columns by another, cells aggregated.",
        "out[r, c] = aggfunc(values where index == r and columns == c)",
        agg("aggfunc", value_param="values"),
    ),
    # --- a few simple ones to exercise the table view ---------------------------------------------
    OpSpec(
        "head", "Create & inspect", lambda df, n: df.head(n), [TableArg("df", "sales")],
        [Param("n", "int", 3, help="number of rows from the top")],
        "{df}.head({n})", "The first n rows.", "out = the first n rows of df", source,
    ),
    OpSpec(
        "sort_values", "Transform",
        lambda df, by, ascending: df.sort_values(by, ascending=ascending, kind="stable"),
        [TableArg("df", "sales")],
        [choice("by", "units", ["units", "price", "city", "date"], "column to sort by"),
         Param("ascending", "bool", True, help="smallest first")],
        "{df}.sort_values({by}, ascending={ascending})",
        "Reorder rows by a column; each row keeps its index label.",
        "rows reordered by df[by]; labels move with their rows", source,
    ),
    OpSpec(
        "fillna", "Clean", lambda df, value: df.fillna(value), [TableArg("df", "sales_na")],
        [Param("value", "float", 0.0, help="what to put in missing cells")],
        "{df}.fillna({value})", "Replace missing values.", "out = df, with every missing cell set to value",
        source,
    ),
    OpSpec(
        "melt", "Reshape",
        lambda df, id_vars: df.melt(id_vars=id_vars, var_name="subject", value_name="score"),
        [TableArg("df", "scores")],
        [choice("id_vars", "name", ["name"], "column(s) to keep as identifiers")],
        "{df}.melt(id_vars={id_vars}, var_name='subject', value_name='score')",
        "Wide → long: one row per (identifier, column) pair.",
        "each cell df[r, c] becomes a row (id, c, value)", source,
    ),
]
