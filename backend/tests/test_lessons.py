"""Lesson content is checked against the real library: examples/presets run,
shape/value quiz answers are right, challenge solutions reach their goal."""

import math

import pytest

from flowviz.backends import get_backends
from flowviz.lessons import load_lessons

BACKEND = "torch"
backend = get_backends()[BACKEND]
lessons = load_lessons(BACKEND)
PILOT = ["matmul", "add", "sum", "reshape", "conv2d"]


def run(op, setup):
    return backend.run(op, setup.inputs, setup.params, 0)


def tensor(result, tid):
    return next(t for t in result["tensors"] if t["id"] == tid)


def value_at(t, coords):
    flat = sum(c * s for c, s in zip(coords, t["strides"]))
    special = t["special"].get(str(flat))
    return float(special) if special else t["data"][flat]


def test_pilot_lessons_exist():
    assert set(PILOT) <= set(lessons), f"missing: {set(PILOT) - set(lessons)}"


@pytest.mark.parametrize("op", sorted(lessons))
def test_lesson_is_consistent(op):
    lesson = lessons[op]
    assert op in backend.ops
    for rel in lesson.related:
        assert rel in backend.ops, f"related op '{rel}' doesn't exist"

    run(op, lesson.example)
    for preset in lesson.presets:
        run(op, preset)

    for ch in lesson.challenges:
        out = tensor(run(op, ch.solution), ch.goal.output)
        if ch.goal.shape is not None:
            assert out["shape"] == ch.goal.shape, ch.prompt
        if ch.goal.values is not None:
            assert out["data"] == pytest.approx(ch.goal.values), ch.prompt

    for q in lesson.quiz:
        if q.type == "shape":
            assert tensor(run(op, q.setup), q.output)["shape"] == q.answer, q.prompt
        elif q.type == "value":
            got = value_at(tensor(run(op, q.setup), q.output), q.index)
            if math.isnan(q.answer):
                assert math.isnan(got)
            else:
                assert got == pytest.approx(q.answer, rel=1e-3, abs=1e-3), q.prompt


def test_public_hides_solutions():
    for lesson in lessons.values():
        assert all("solution" not in c for c in lesson.public()["challenges"])
