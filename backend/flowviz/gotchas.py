"""Gotchas, op by op: content/gotchas/<backend>/<op>.yaml (a second one for the same op: <op>-2.yaml),
validated against this schema. The list follows the backend's op order, so it reads like the sidebar.

A gotcha is a snippet that does something other than what most people expect:
  trap      the code, what you'd expect it to print and what it really prints (`get`)
  steps     the "why", as small snippets with their real output (and an optional formula)
  fix       the code to write instead, with its output
  rule      the rule of thumb to remember
  quiz      the question the Short opens on
  video     the Short's narration and captions, one per segment (hook, trap, why, fix, reveal, outro)
  youtube   titles and tags for the upload

Every printed output (trap.get, steps[].out, fix.out) is what the code really prints: tests/test_gotchas.py
runs each snippet against the real library, so content can't drift from the truth. A snippet's last line is
the expression whose value is shown; the lines before it run first. `raises: true` means the code raises:
`get` is then "<ExceptionType>: <start of the message>".
"""

from __future__ import annotations

import math
from functools import cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

GOTCHA_DIR = Path(__file__).parent / "content" / "gotchas"
SEGMENTS = ("hook", "trap", "why", "fix", "reveal", "outro")


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Trap(Strict):
    code: str
    expect: str  # what most people expect to see
    get: str  # what it really prints
    highlight: list[str] = Field(default_factory=list)  # pieces of `get` to mark in red
    raises: bool = False


class Step(Strict):
    code: str
    out: str
    note: str = ""


class Fix(Strict):
    code: str
    out: str
    note: str = ""


class Quiz(Strict):
    question: str
    choices: list[str] = Field(min_length=2, max_length=4)
    answer: int

    @model_validator(mode="after")
    def _answer(self):
        if not 0 <= self.answer < len(self.choices):
            raise ValueError("answer out of range")
        return self


class Segment(Strict):
    text: str  # narration
    caption: str  # big lower-third caption


class YouTube(Strict):
    titles: list[str] = Field(min_length=1)
    tags: list[str] = Field(default_factory=list)


class Gotcha(Strict):
    slug: str = ""  # from the file name
    backend: str = ""
    title: str
    summary: str  # one or two sentences, markdown
    op: str  # the operator this gotcha belongs to
    ops: list[str] = Field(default_factory=list)  # other related op pages
    tags: list[str] = Field(default_factory=list)
    setup: str = ""  # extra imports / lines run before every snippet
    trap: Trap
    why: str  # markdown explanation
    formula: str = ""  # optional LaTeX shown in the why
    steps: list[Step] = Field(min_length=1, max_length=4)
    fix: Fix
    rule: str
    quiz: Quiz
    video: dict[str, Segment]
    youtube: YouTube

    @model_validator(mode="after")
    def _video(self):
        if tuple(self.video) != SEGMENTS:
            raise ValueError(f"video segments must be {SEGMENTS}, got {tuple(self.video)}")
        return self

    def public(self) -> dict[str, Any]:
        return self.model_dump(exclude={"video", "youtube"})


@cache
def load_gotchas(backend: str) -> dict[str, Gotcha]:
    out = {}
    folder = GOTCHA_DIR / backend
    for path in sorted(folder.glob("*.yaml")) if folder.exists() else []:
        data = yaml.safe_load(path.read_text())
        g = Gotcha(**data, slug=path.stem, backend=backend)
        out[g.slug] = g
    from .backends import get_backends

    order = {name: i for i, name in enumerate(get_backends()[backend].ops)} if backend in get_backends() else {}
    return dict(sorted(out.items(), key=lambda kv: (order.get(kv[1].op, 10**6), kv[0])))


# ---- running snippets (tests, and the authoring helper) ------------------------------------------


def namespace(backend: str, setup: str = "") -> dict:
    ns: dict[str, Any] = {"math": math}
    exec("import numpy as np", ns)  # noqa: S102
    if backend == "torch":
        exec("import torch\nimport torch.nn as nn\nimport torch.nn.functional as F", ns)  # noqa: S102
    if backend == "pandas":
        exec("import pandas as pd", ns)  # noqa: S102
    if backend == "mpl":
        exec("import matplotlib\nmatplotlib.use('Agg')\nimport matplotlib.pyplot as plt", ns)  # noqa: S102
    if setup:
        exec(setup, ns)  # noqa: S102
    return ns


def run(code: str, backend: str, setup: str = "") -> str:
    """What the snippet prints: the value of its last line (repr), or "<Error>: <message>" if it raises."""
    ns = namespace(backend, setup)
    lines = code.rstrip().splitlines()
    try:
        exec("\n".join(lines[:-1]), ns)  # noqa: S102
        value = eval(lines[-1], ns)  # noqa: S307
    except Exception as e:  # noqa: BLE001
        return f"{type(e).__name__}: {e}"
    finally:
        if backend == "mpl":
            ns["plt"].close("all")
    return repr(value)
