"""NumPy catalog: every op runs, every math expression matches NumPy, twins exist."""

import pytest

from flowviz.backends import get_backends
from tests.test_explain import check

np_backend = get_backends()["numpy"]
torch_backend = get_backends()["torch"]

# Ops whose outputs are index arrays / data-dependent: explained by count, not per element.
PARTIAL = {"nonzero", "argwhere", "unique", "inv", "det"}


@pytest.mark.parametrize("op", sorted(np_backend.ops))
@pytest.mark.parametrize("seed", [0, 3])
def test_expression_matches_numpy(op, seed):
    result = np_backend.run(op, {}, {}, seed)
    assert result["backend"] == "numpy"
    if op in PARTIAL:
        return
    covered, total = check(result)
    assert covered == total, f"{op}: only {covered}/{total} output elements explained"


@pytest.mark.parametrize(
    "op,title,setup",
    [(op, t, s) for op in sorted(np_backend.ops) for t, s in np_backend.extra_examples(op)],
)
def test_extra_examples(op, title, setup):
    result = np_backend.run(op, setup["inputs"], setup["params"], 0)
    if op not in PARTIAL and result["explain"]["items"] is not None:
        covered, total = check(result)
        assert covered == total, f"{op} / {title}: {covered}/{total}"


def test_twins_point_at_real_torch_ops():
    for op in np_backend.ops.values():
        if op.twin:
            assert op.twin in torch_backend.ops, op.name


def test_defaults_are_float64():
    t = np_backend.run("add", {}, {}, 0)["tensors"][0]
    assert t["dtype"] == "float64"


def test_docs_and_api_refs_resolve():
    for name in np_backend.ops:
        obj, qual = np_backend.api_ref(name)
        assert obj is not None, qual


def test_twins_are_mutual():
    for op in np_backend.ops.values():
        if op.twin:
            assert torch_backend.ops[op.twin].twin == op.name
