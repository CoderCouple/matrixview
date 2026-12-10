"""Lesson content: one YAML file per op, validated against this schema.

content/<backend>/<op>.yaml holds the five lesson pieces for an op:
  1. explanation   summary, intuition, formula, shape_rule, worked, pitfalls, related
  2. animation     `example` — the setup the Animate tab and the video use
  3. video         rendered from `example` by videos/render.py (not stored here)
  4. widget        `presets` to try + self-checking `challenges`
  5. quiz          exactly 5 questions: 2 mcq, 1 shape, 1 value, 1 code

Shape/value answers and challenge solutions are verified against the real
library by tests/test_lessons.py, so content can't drift from the truth.
Markdown fields support `inline code`, **bold** and $math$ (KaTeX).
"""

from __future__ import annotations

from collections import Counter
from functools import cache
from pathlib import Path
from typing import Annotated, Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

CONTENT_DIR = Path(__file__).parent / "content"


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Setup(Strict):
    """Inputs/params in the same form as a /api/run request."""

    inputs: dict[str, dict[str, Any]] = Field(default_factory=dict)
    params: dict[str, Any] = Field(default_factory=dict)


class Example(Setup):
    note: str = ""  # one line shown above the animation / in the video intro


class Preset(Setup):
    label: str
    note: str = ""


class Goal(Strict):
    output: str = "o0"  # which output tensor the goal is about
    shape: list[int] | None = None
    values: list[Any] | None = None  # flat, row-major

    @model_validator(mode="after")
    def _one_goal(self) -> Goal:
        if self.shape is None and self.values is None:
            raise ValueError("goal needs `shape` and/or `values`")
        return self


class Challenge(Strict):
    prompt: str
    hint: str = ""
    goal: Goal
    solution: Setup  # verified by tests; never sent to the UI


class McqQuestion(Strict):
    type: Literal["mcq"]
    prompt: str
    choices: list[str] = Field(min_length=2, max_length=5)
    answer: int
    explain: str

    @model_validator(mode="after")
    def _answer_in_range(self) -> McqQuestion:
        if not 0 <= self.answer < len(self.choices):
            raise ValueError("answer index out of range")
        return self


class CodeQuestion(McqQuestion):
    """Spot the bug / which call produces this output: choices are code."""

    type: Literal["code"]  # type: ignore[assignment]


class ShapeQuestion(Strict):
    type: Literal["shape"]
    prompt: str
    setup: Setup
    output: str = "o0"
    answer: list[int]
    explain: str


class ValueQuestion(Strict):
    type: Literal["value"]
    prompt: str
    setup: Setup
    output: str = "o0"
    index: list[int]  # coordinates of the element asked about
    answer: float | str  # str for text cells (pandas: 'PARIS', 'Saturday')
    explain: str


Question = Annotated[McqQuestion | CodeQuestion | ShapeQuestion | ValueQuestion, Field(discriminator="type")]

QUIZ_MIX = {"mcq": 2, "shape": 1, "value": 1, "code": 1}


class Card(Strict):
    """A handwritten flash card (markdown both sides, optional code)."""

    front: str
    back: str
    frontCode: str | None = None  # noqa: N815 - matches the JSON the UI reads
    backCode: str | None = None  # noqa: N815


class Lesson(Strict):
    op: str
    summary: str  # one sentence
    intuition: str  # markdown
    formula: str  # markdown with $math$
    shape_rule: str  # markdown
    worked: str  # markdown: a worked example with real numbers
    pitfalls: list[str] = Field(min_length=1)
    related: list[str] = Field(default_factory=list)
    example: Example
    presets: list[Preset] = Field(min_length=1)
    challenges: list[Challenge] = Field(min_length=1)
    quiz: list[Question] = Field(min_length=5, max_length=5)
    cards: list[Card] = Field(default_factory=list)

    @model_validator(mode="after")
    def _quiz_mix(self) -> Lesson:
        mix = Counter(q.type for q in self.quiz)
        if dict(mix) != QUIZ_MIX:
            raise ValueError(f"quiz must be {QUIZ_MIX}, got {dict(mix)}")
        return self

    def public(self) -> dict:
        """What the UI gets: everything except challenge solutions."""
        data = self.model_dump()
        for c in data["challenges"]:
            c.pop("solution")
        return data


def load_lessons(backend: str) -> dict[str, Lesson]:
    """Lessons for a backend; re-read whenever a content file changes."""
    files = sorted((CONTENT_DIR / backend).glob("*.yaml"))
    return _load(backend, tuple((p, p.stat().st_mtime_ns) for p in files))


@cache
def _load(backend: str, files: tuple[tuple[Path, int], ...]) -> dict[str, Lesson]:
    lessons: dict[str, Lesson] = {}
    for path, _ in files:
        raw = yaml.safe_load(path.read_text())
        lesson = Lesson.model_validate(raw)
        if lesson.op != path.stem:
            raise ValueError(f"{path.name}: op '{lesson.op}' must match the file name")
        lessons[lesson.op] = lesson
    return lessons
