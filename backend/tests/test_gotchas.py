"""Gotchas tell the truth: every printed output in content/gotchas is what the real library prints."""

from __future__ import annotations

import pytest

from flowviz.backends import get_backends
from flowviz.gotchas import GOTCHA_DIR, load_gotchas, run

ALL = [(b, s) for b in ("torch", "numpy", "pandas", "mpl") for s in load_gotchas(b)]


def _id(p):
    return f"{p[0]}/{p[1]}"


@pytest.mark.parametrize("key", ALL, ids=_id)
def test_outputs_are_real(key):
    backend, slug = key
    g = load_gotchas(backend)[slug]
    got = run(g.trap.code, backend, g.setup)
    if g.trap.raises:
        assert got.startswith(g.trap.get), f"trap raised {got!r}"
        assert ":" in g.trap.get.split("\n")[0], "a raising trap's get is '<Error>: <message>'"
    else:
        assert got == g.trap.get, f"trap prints {got!r}"
    assert g.trap.expect != g.trap.get, "a gotcha's expectation differs from what you get"
    for h in g.trap.highlight:
        assert h in g.trap.get, f"highlight {h!r} not in get"
    for s in g.steps:
        assert run(s.code, backend, g.setup) == s.out, f"step {s.code!r} prints {run(s.code, backend, g.setup)!r}"
    assert run(g.fix.code, backend, g.setup) == g.fix.out, f"fix prints {run(g.fix.code, backend, g.setup)!r}"


@pytest.mark.parametrize("key", ALL, ids=_id)
def test_fits_a_short(key):
    backend, slug = key
    g = load_gotchas(backend)[slug]
    words = sum(len(s.text.split()) for s in g.video.values())
    assert 70 <= words <= 165, f"{words} words"
    assert all(len(s.caption) <= 48 for s in g.video.values())
    letter = "ABCD"[g.quiz.answer]
    assert g.video["reveal"].caption == f"Answer: {letter}"
    assert f"answer is {letter}" in g.video["reveal"].text
    assert all(len(t) <= 100 and "#Shorts" in t for t in g.youtube.titles)
    assert "<" not in str(g.youtube.model_dump()) and ">" not in str(g.youtube.model_dump()), "YouTube rejects < and >"
    for code in (g.trap.code, g.fix.code, *[s.code for s in g.steps]):
        assert all(len(line) <= 40 for line in code.splitlines()), f"code line too wide for a phone: {code!r}"
        assert len(code.splitlines()) <= 5
    known = get_backends()[backend].ops
    assert g.op in known, f"unknown op {g.op}"
    assert slug == g.op or slug.startswith(g.op + "-"), "file is named after its op"
    assert all(op in known for op in g.ops), [op for op in g.ops if op not in known]


def test_folders():
    assert {p.name for p in GOTCHA_DIR.iterdir() if p.is_dir()} <= {"torch", "numpy", "pandas", "mpl"}
