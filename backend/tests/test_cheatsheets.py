"""Cheat sheets tell the truth: every entry runs against the real library and gets a visual."""

from __future__ import annotations

import pytest

from flowviz.backends import get_backends
from flowviz.cheatsheets import SHEET_DIR, load_sheet, render_entry

BACKENDS = [p.stem for p in sorted(SHEET_DIR.glob("*.yaml"))]
ALL = [(b, i, j) for b in BACKENDS for i, s in enumerate(load_sheet(b).sections) for j in range(len(s.entries))]


def _id(p):
    b, i, j = p
    return f"{b}/{load_sheet(b).sections[i].title}/{j}"


@pytest.mark.parametrize("key", ALL, ids=_id)
def test_entry_runs(key):
    backend, i, j = key
    sheet = load_sheet(backend)
    e = sheet.sections[i].entries[j]
    out = render_entry(e, backend, sheet.setup)
    assert "error" not in out, out.get("error")
    assert out["inputs"] or out["output"] or out["printed"] or e.badge, "an entry draws something"
    if not e.run:
        assert e.badge or e.draw is None, "a stand-in drawing says what it stands for (badge)"


@pytest.mark.parametrize("key", ALL, ids=_id)
def test_entry_fits(key):
    backend, i, j = key
    e = load_sheet(backend).sections[i].entries[j]
    lines = e.code.splitlines()
    assert 1 <= len(lines) <= 4, "one to four lines"
    assert all(len(line) <= 52 for line in lines), "code lines ≤ 52 characters"
    assert len(e.desc) <= 140, "a one-line description"
    if e.op:
        assert e.op in get_backends()[backend].ops, f"no op {e.op!r}"


@pytest.mark.parametrize("backend", BACKENDS)
def test_sheet_is_unique(backend):
    codes = [e.code for s in load_sheet(backend).sections for e in s.entries]
    assert len(codes) == len(set(codes)), "no line twice"
