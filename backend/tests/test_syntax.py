"""Syntax tab: every op has a signature, params and runnable examples whose
printed output is exactly what PyTorch prints when the code is executed."""

import contextlib
import io

import pytest

from flowviz.backends import get_backends
from flowviz.lessons import load_lessons
from flowviz.syntax import clean_rst, parse_docstring, syntax

backend = get_backends()["torch"]
lessons = load_lessons("torch")


@pytest.mark.parametrize("op", sorted(backend.ops))
def test_syntax_and_examples_execute(op):
    info = syntax(backend, backend.ops[op], lessons.get(op))
    assert info["signatures"], "no signature"
    assert info["params"], "no params"
    assert info["docsUrl"].startswith("https://pytorch.org/docs/")
    assert len(info["examples"]) >= 2
    for ex in info["examples"]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            exec(compile(ex["code"], f"<{op}: {ex['title']}>", "exec"), {})
        assert out.getvalue().strip() == ex["output"].strip(), ex["code"]


def test_parse_matmul_docstring():
    import torch

    info = parse_docstring(torch.matmul, "torch.matmul")
    assert info["signatures"] == ["matmul(input, other, *, out=None) → Tensor"]
    names = [p["name"] for p in info["params"]]
    assert names == ["input", "other", "out"]
    assert info["params"][2]["keyword"] is True


def test_clean_rst():
    assert clean_rst(":attr:`input` and :math:`x^2` see :class:`~torch.nn.Conv2d`") == "`input` and $x^2$ see `Conv2d`"


np_backend = get_backends()["numpy"]


@pytest.mark.parametrize("op", sorted(np_backend.ops))
def test_numpy_syntax_and_examples_execute(op):
    info = syntax(np_backend, np_backend.ops[op], load_lessons("numpy").get(op))
    assert info["signatures"], "no signature"
    assert info["params"], "no params"
    assert info["docsUrl"].startswith("https://numpy.org/doc/")
    assert len(info["examples"]) >= 2
    for ex in info["examples"]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            exec(compile(ex["code"], f"<{op}: {ex['title']}>", "exec"), {})
        assert out.getvalue().strip() == ex["output"].strip(), ex["code"]


def test_parse_numpydoc_params():
    import numpy as np

    info = parse_docstring(np.add, "numpy.add")
    names = [p["name"] for p in info["params"]]
    assert names[:2] == ["x1", "x2"]
    assert info["params"][0]["desc"] == info["params"][1]["desc"] != ""
