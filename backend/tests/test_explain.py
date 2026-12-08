"""Every math-card expression must evaluate to exactly what the library produced."""

import math

import pytest

from flowviz.backends import get_backends

torch_backend = get_backends()["torch"]


def as_float(v):
    if isinstance(v, str):  # "nan" / "inf" / "-inf"
        return float(v)
    return float(v)


def output_value(tensor, flat):
    special = tensor["special"].get(str(flat))
    return float(special) if special else float(tensor["data"][flat])


def check(result):
    items = result["explain"]["items"]
    assert items is not None, result["explain"]["note"]
    outs = [t for t in result["tensors"] if t["role"] == "output"]
    covered = 0
    for t in outs:
        for flat, node in enumerate(items[t["id"]]):
            if node is None:
                continue
            covered += 1
            want, got = output_value(t, flat), as_float(node["v"])
            if math.isnan(want):
                assert math.isnan(got), (t["name"], flat)
            else:
                assert got == pytest.approx(want, rel=1e-4, abs=1e-4), (result["op"], t["name"], flat, node)
    return covered, sum(t["size"] for t in outs)


@pytest.mark.parametrize("op", sorted(torch_backend.ops))
@pytest.mark.parametrize("seed", [0, 3])
def test_expression_matches_library(op, seed):
    covered, total = check(torch_backend.run(op, {}, {}, seed))
    assert covered == total, f"{op}: only {covered}/{total} output elements explained"


@pytest.mark.parametrize(
    "op,inputs,params",
    [
        ("sum", {}, {"dim": "None"}),
        ("sum", {}, {"dim": 0, "keepdim": True}),
        ("softmax", {}, {"dim": 0}),
        ("matmul", {"a": {"shape": [4]}, "b": {"shape": [4, 3]}}, {}),
        ("conv2d", {}, {"padding": 1, "stride": 2}),
        ("conv1d", {"x": {"shape": [1, 2, 6]}, "weight": {"shape": [3, 2, 3]}}, {"padding": 1}),
        ("einsum", {"a": {"shape": [2, 3]}, "b": {"shape": [2, 3]}}, {"equation": "ij,ij->i"}),
        ("pad", {}, {"mode": "reflect"}),
        ("sort", {}, {"descending": True}),
        ("tril", {}, {"diagonal": -1}),
        ("layer_norm", {"x": {"shape": [2, 2, 3]}}, {"n": 2}),
        ("cumsum", {}, {"dim": 0}),
        ("gather", {}, {"dim": 0}),
    ],
)
def test_expression_matches_library_variants(op, inputs, params):
    if op == "gather":
        inputs = {"index": {"shape": [2, 4], "init": "randint", "low": 0, "high": 3}}
    covered, total = check(torch_backend.run(op, inputs, params))
    assert covered == total


def test_matmul_expression_shape():
    node = torch_backend.run("matmul", {}, {})["explain"]["items"]["o0"][3]  # out[1, 1]
    assert node["op"] == "sum" and len(node["args"]) == 4
    first = node["args"][0]
    assert first["op"] == "mul"
    assert [(a["t"], a["flat"]) for a in first["args"]] == [("i0", 4), ("i1", 1)]  # a[1,0] · b[0,1]


def test_reshape_is_a_copy():
    node = torch_backend.run("reshape", {}, {})["explain"]["items"]["o0"][7]
    assert node == {"op": "ref", "v": 7.0, "t": "i0", "flat": 7}
