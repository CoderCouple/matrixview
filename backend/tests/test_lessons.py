"""Lesson content is checked against the real library: examples/presets run,
shape/value quiz answers are right, challenge solutions reach their goal."""

import math

import pytest

from flowviz.backends import get_backends
from flowviz.lessons import load_lessons

BACKENDS = ["torch", "numpy", "pandas", "mpl"]
backend = get_backends()["torch"]
lessons = load_lessons("torch")
PILOT = ["matmul", "add", "sum", "reshape", "conv2d"]
CASES = [(b, op) for b in BACKENDS for op in sorted(load_lessons(b))]


def run(op, setup, b="torch"):
    return get_backends()[b].run(op, setup.inputs, setup.params, 0)


def tensor(result, tid):
    return next(t for t in result["tensors"] if t["id"] == tid)


def value_at(t, coords):
    flat = sum(c * s for c, s in zip(coords, t["strides"]))
    special = t["special"].get(str(flat))
    return float(special) if special else t["data"][flat]


def test_pilot_lessons_exist():
    assert set(PILOT) <= set(lessons), f"missing: {set(PILOT) - set(lessons)}"


@pytest.mark.parametrize("b,op", CASES)
def test_lesson_is_consistent(b, op):
    lesson = load_lessons(b)[op]
    ops = get_backends()[b].ops
    assert lesson.op == op and op in ops
    for rel in lesson.related:
        assert rel in ops, f"related op '{rel}' doesn't exist"

    run(op, lesson.example, b)
    for preset in lesson.presets:
        run(op, preset, b)

    for ch in lesson.challenges:
        out = tensor(run(op, ch.solution, b), ch.goal.output)
        if ch.goal.shape is not None:
            assert out["shape"] == ch.goal.shape, ch.prompt
        if ch.goal.values is not None:
            assert out["data"] == pytest.approx(ch.goal.values), ch.prompt

    for q in lesson.quiz:
        if q.type == "shape":
            assert tensor(run(op, q.setup, b), q.output)["shape"] == q.answer, q.prompt
        elif q.type == "value":
            got = value_at(tensor(run(op, q.setup, b), q.output), q.index)
            if isinstance(q.answer, str):  # text cell (pandas)
                assert got == q.answer, q.prompt
            elif math.isnan(q.answer):
                assert math.isnan(got)
            else:
                assert got == pytest.approx(q.answer, rel=1e-3, abs=1e-3), q.prompt


def test_public_hides_solutions():
    for lesson in lessons.values():
        assert all("solution" not in c for c in lesson.public()["challenges"])
