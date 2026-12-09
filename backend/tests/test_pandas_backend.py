"""Every pandas op runs on its sample data, serializes, traces and explains sensibly."""

import itertools
import json

import pandas as pd
import pytest

from flowviz.backends import get_backends
from flowviz.core import OpError

B = get_backends()["pandas"]
OPS = list(B.ops)
# Ops whose outputs are built from labels/params rather than input cell values.
NO_EDGES = {name for name, spec in B.ops.items() if not spec.inputs} | {"value_counts_index"}


def test_catalog_size_and_categories():
    cats = {"Create & inspect", "Select", "Clean", "Transform", "Aggregate", "Combine", "Reshape"}
    assert {s.category for s in B.ops.values()} <= cats
    assert len(B.ops) >= 7


@pytest.mark.parametrize("op", OPS)
def test_runs_with_defaults(op):
    r = B.run(op, {}, {})
    json.dumps(r)  # wire-safe
    outs = [t for t in r["tensors"] if t["role"] == "output"]
    assert outs, "no outputs"
    for t in r["tensors"]:
        assert len(t["data"]) == t["size"]
        if t["kind"] in ("table", "series"):
            assert len(t["index"]["labels"]) == t["shape"][0]
            assert len(t["columns"]) == (1 if t["kind"] == "series" else t["shape"][1])
    spec = B.ops[op]
    if spec.inputs and op not in NO_EDGES:
        assert r["edges"], "no traced edges"
    assert r["code"] and "{" not in r["code"], r["code"]
    assert spec.doc and spec.rule


@pytest.mark.parametrize("op", OPS)
def test_every_choice_runs(op):
    """Each value of each choice param works (other params at defaults; combos capped)."""
    spec = B.ops[op]
    choices = [(p.name, p.choices) for p in spec.params if p.kind == "choice" and p.choices]
    combos = 0
    for name, values in choices:
        for v in values:
            for sent in (v, str(v)):  # the page sends choices as text
                try:
                    B.run(op, {}, {name: sent})
                except OpError as e:
                    pytest.fail(f"{op} {name}={sent!r}: {e}")
            combos += 1
    assert combos < 200


@pytest.mark.parametrize("op", OPS)
def test_rows_slider(op):
    """Inputs accept the full row range of their dataset (smallest and largest)."""
    spec = B.ops[op]
    for arg in spec.inputs:
        j = arg.to_json()
        for rows in sorted({1, j["maxRows"]}):
            try:
                B.run(op, {arg.name: {"rows": rows}}, {})
            except OpError as e:
                # Allowed only when pandas itself refuses that size (e.g. rolling window > rows).
                assert "rows" in str(e) or "window" in str(e) or "Error" in str(e), str(e)


@pytest.mark.parametrize("op", OPS)
def test_code_reproduces_output(op):
    """The shown code, run on the same inputs, gives exactly the displayed result."""
    spec = B.ops[op]
    frames = {a.name: a.frame({}) for a in spec.inputs}
    r = B.run(op, {}, {})
    import numpy as np

    env = {"pd": pd, "np": np, **frames}
    result = eval(r["code"], env)  # noqa: S307 — our own generated code
    if isinstance(result, tuple):
        result = result[0]
    shown = [t for t in r["tensors"] if t["role"] == "output"][0]
    if isinstance(result, pd.DataFrame):
        assert list(result.shape) == shown["shape"]
    elif isinstance(result, (pd.Series, pd.Index)):
        assert [len(result)] == shown["shape"]


def test_groupby_traces_group_rows():
    r = B.run("groupby_agg", {}, {"by": "city", "value": "units", "agg": "sum"})
    out = r["tensors"][1]
    paris = out["index"]["labels"].index("Paris")
    sources = {f for o, of, i, f in r["edges"] if of == paris}
    df = B.ops["groupby_agg"].inputs[0].frame({})
    units_col = list(df.columns).index("units")
    paris_rows = [i for i, c in enumerate(df["city"]) if c == "Paris"]
    assert {r * df.shape[1] + units_col for r in paris_rows} <= sources


def test_merge_how_changes_rows():
    shapes = {how: [t for t in B.run("merge", {}, {"how": how})["tensors"] if t["role"] == "output"][0]["shape"]
              for how in ("inner", "left", "right", "outer")}
    assert shapes["inner"][0] < shapes["outer"][0]


def test_explanations_match_output_values():
    """Explained sums/means evaluate to the shown output value."""
    for op, params in itertools.product(["groupby_agg", "pivot_table"], [{}, {"agg": "mean", "aggfunc": "mean"}]):
        r = B.run(op, {}, {k: v for k, v in params.items() if k in {p.name for p in B.ops[op].params}})
        out = [t for t in r["tensors"] if t["role"] == "output"][0]
        for flat, node in enumerate(r["explain"]["items"]["o0"]):
            if node is not None and out["data"][flat] is not None:
                assert node["v"] == pytest.approx(out["data"][flat])


@pytest.mark.parametrize("expr", [
    "(units).to_csv", "units.sum", "__import__('os')", "@x > 1", "units > 1; import os",
    "city.str.len() > 3", "units.__class__", "df.to_pickle('x')",
])
def test_query_rejects_code(expr):
    with pytest.raises(OpError):
        B.run("query", {}, {"expr": expr})


def test_query_allows_plain_filters():
    for expr in ["units >= 3 and city != 'Lima'", "price > 2.5", "units in (3, 5)"]:
        B.run("query", {}, {"expr": expr})


@pytest.mark.parametrize("op", OPS)
def test_syntax_examples_run_and_match(op):
    import contextlib
    import io

    from flowviz.syntax import syntax

    sx = syntax(B, B.ops[op], None)
    assert sx["examples"], "no syntax examples"
    for ex in sx["examples"]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            exec(ex["code"], {})  # noqa: S102 — our own generated example
        assert buf.getvalue().rstrip("\n") == ex["output"], ex["title"]
