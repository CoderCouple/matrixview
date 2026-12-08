import math

import pytest

from flowviz.backends import get_backends
from flowviz.core import OpError

torch_backend = get_backends()["torch"]


def run(op, inputs=None, params=None, seed=0):
    return torch_backend.run(op, inputs or {}, params or {}, seed)


def tensor(result, id):
    return next(t for t in result["tensors"] if t["id"] == id)


def reads(result, out_id="o0"):
    """{out_flat: {(in_id, in_flat), ...}}"""
    deps = {}
    for o, of, i, f in result["edges"]:
        if o == out_id:
            deps.setdefault(of, set()).add((i, f))
    return deps


# --- wire format ---------------------------------------------------------------


@pytest.mark.parametrize(
    "op,params,shape,kind",
    [
        ("dot", {}, [], "scalar"),
        ("sum", {"dim": 1}, [3], "vector"),
        ("matmul", {}, [3, 2], "matrix"),
        ("permute", {}, [4, 2, 3], "tensor"),
    ],
)
def test_kind_follows_rank(op, params, shape, kind):
    out = tensor(run(op, params=params), "o0")
    assert out["shape"] == shape
    assert out["rank"] == len(shape)
    assert out["kind"] == kind
    assert out["size"] == math.prod(shape)
    assert len(out["data"]) == out["size"]


def test_flat_row_major_and_strides():
    x = tensor(run("permute", {"x": {"shape": [2, 3, 4]}}), "i0")
    assert x["strides"] == [12, 4, 1]
    assert x["data"] == list(range(24))  # arange, row-major


def test_float32_values_are_clean():
    t = tensor(run("linspace", params={"start": 0, "end": 1, "steps": 11}), "o0")
    assert t["data"][1] == 0.1  # not 0.10000000149011612


def test_nonfinite_go_to_special():
    t = tensor(run("log", {"x": {"values": [[0.0, 1.0], [-1.0, 2.0]], "shape": [2, 2]}}), "o0")
    assert t["data"][0] is None and t["special"]["0"] == "-inf"
    assert t["data"][2] is None and t["special"]["2"] == "nan"
    assert t["stats"]["nonFinite"] == 2
    assert t["stats"]["min"] == 0.0


def test_stats_and_dtype_kind():
    t = tensor(run("gt"), "o0")
    assert t["dtypeKind"] == "bool" and t["stats"]["min"] is None
    t = tensor(run("argmax"), "o0")
    assert t["dtypeKind"] == "int" and t["dtype"] == "int64"
    t = tensor(run("abs", {"x": {"values": [-2.0, 3.0], "shape": [2]}}), "i0")
    assert t["stats"] == {"min": -2.0, "max": 3.0, "hasNegative": True, "nonFinite": 0}


def test_multi_output_names_and_ids():
    r = run("max")
    outs = [t for t in r["tensors"] if t["role"] == "output"]
    assert [(t["id"], t["name"]) for t in outs] == [("o0", "values"), ("o1", "indices")]


def test_inputs_before_outputs():
    r = run("matmul")
    assert [t["id"] for t in r["tensors"]] == ["i0", "i1", "o0"]
    assert r["version"] == 1 and r["code"] == "torch.matmul(a, b)"


# --- dependency tracing --------------------------------------------------------


def test_matmul_reads_row_and_column():
    r = run("matmul")  # a (3,4) @ b (4,2), arange has a zero -> exercises the generic pass
    deps = reads(r)
    for i in range(3):
        for j in range(2):
            row = {("i0", i * 4 + k) for k in range(4)}
            col = {("i1", k * 2 + j) for k in range(4)}
            assert deps[i * 2 + j] == row | col


def test_broadcast_add_reuses_vector():
    deps = reads(run("add"))  # x (3,4) + y (4,)
    for i in range(3):
        for j in range(4):
            assert deps[i * 4 + j] == {("i0", i * 4 + j), ("i1", j)}


def test_reshape_is_one_to_one():
    deps = reads(run("reshape"))
    assert all(deps[k] == {("i0", k)} for k in range(12))


def test_transpose_maps_coordinates():
    deps = reads(run("transpose"))  # (3,4) -> (4,3)
    for i in range(4):
        for j in range(3):
            assert deps[i * 3 + j] == {("i0", j * 4 + i)}


def test_conv2d_receptive_field():
    deps = reads(run("conv2d"))  # x (1,1,5,5) * w (1,1,3,3) -> (1,1,3,3)
    window = {("i0", (1 + di) * 5 + (2 + dj)) for di in range(3) for dj in range(3)}
    kernel = {("i1", k) for k in range(9)}
    assert deps[1 * 3 + 2] == window | kernel


def test_gather_reads_indexed_element_and_index():
    r = run("gather", {"index": {"values": [[3, 0], [1, 1], [0, 2]], "shape": [3, 2]}})
    deps = reads(r)
    assert deps[0] == {("i0", 3), ("i1", 0)}
    assert deps[3] == {("i0", 5), ("i1", 3)}


def test_sum_reads_its_row():
    deps = reads(run("sum", params={"dim": 1}))
    assert deps[1] == {("i0", k) for k in range(4, 8)}


def test_max_reads_whole_row_not_just_winner():
    deps = reads(run("max"), "o0")
    assert len(deps[0]) == 4


def test_masked_fill_skips_overwritten_reads():
    mask = [[True, False], [False, True]]
    deps = reads(run("masked_fill", {"x": {"shape": [2, 2]}, "mask": {"values": mask, "shape": [2, 2]}}))
    assert deps[0] == {("i1", 0)}  # filled: only the mask matters
    assert deps[1] == {("i0", 1), ("i1", 1)}


def test_no_inputs_no_edges():
    r = run("arange")
    assert r["edges"] == [] and r["traceNote"]


# --- inputs, params, errors ----------------------------------------------------


def test_seed_is_reproducible():
    a = tensor(run("exp", seed=7), "i0")["data"]
    b = tensor(run("exp", seed=7), "i0")["data"]
    c = tensor(run("exp", seed=8), "i0")["data"]
    assert a == b != c


def test_param_coercion_from_strings():
    r = run("reshape", params={"shape": "(4, -1)"})
    assert tensor(r, "o0")["shape"] == [4, 3]
    r = run("sum", params={"dim": "None"})
    assert tensor(r, "o0")["shape"] == []


def test_library_error_is_surfaced():
    with pytest.raises(OpError, match="RuntimeError"):
        run("matmul", {"a": {"shape": [3, 5]}})


def test_size_limit():
    with pytest.raises(OpError, match="limit"):
        run("exp", {"x": {"shape": [100, 100]}})


def test_bfloat16_keeps_label():
    import torch

    from flowviz.core import TensorData

    t = torch.tensor([1.5, 2.0], dtype=torch.bfloat16)
    arr = torch_backend.to_numpy(t)
    data = TensorData.build("o0", "output", "out", arr, torch_backend.dtype_name(t, arr))
    assert data["dtype"] == "bfloat16" and data["data"] == [1.5, 2.0]


def test_every_op_runs_with_defaults():
    for name in torch_backend.ops:
        run(name)
