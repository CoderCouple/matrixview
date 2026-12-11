"""Reel scripts (videos/reels/scripts/<backend>/<op>.json): structure for every track, and for pandas
the facts too — each script's `verify` snippet runs against real pandas with the op's lesson-example
inputs bound by name (df, left, right, s, ...), `out` (the op's actual result) and `kw` (its arguments).
The snippet asserts the hook quiz's answer and the gotcha's claims, so a script can't say what pandas
doesn't do.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from flowviz.backends import get_backends
from flowviz.lessons import load_lessons

SCRIPTS = Path(__file__).resolve().parents[1] / "videos" / "reels" / "scripts"
ORDER = ["hook", "call", "demo", "shape", "gotcha", "reveal", "outro"]
ALL = sorted(SCRIPTS.glob("*/*.json"))
PANDAS = sorted(SCRIPTS.glob("pandas/*.json"))
MPL = sorted(SCRIPTS.glob("mpl/*.json"))


def _id(p: Path) -> str:
    return f"{p.parent.name}/{p.stem}"


@pytest.mark.parametrize("path", ALL, ids=_id)
def test_structure(path: Path):
    script = json.loads(path.read_text())
    assert script["op"] == path.stem and script["backend"] == path.parent.name
    assert script["op"] in get_backends()[script["backend"]].ops
    segs = {s["id"]: s for s in script["segments"]}
    assert [s["id"] for s in script["segments"]] == ORDER
    for s in script["segments"]:
        assert s["text"].strip() and s["caption"].strip(), s["id"]
    hook = segs["hook"]
    assert hook["question"] and 2 <= len(hook["choices"]) <= 4
    assert 0 <= hook["answer"] < len(hook["choices"])
    assert len(set(hook["choices"])) == len(hook["choices"]), "duplicate choices"
    letter = "ABCD"[hook["answer"]]
    assert segs["reveal"]["caption"] == f"Answer: {letter}"
    assert f"answer is {letter}" in segs["reveal"]["text"]


@pytest.mark.parametrize("path", PANDAS + MPL, ids=_id)
def test_pandas_limits(path: Path):
    """What fits a 60-second phone reel: ~2.6 spoken words/s, gotcha code lines that stay legible."""
    script = json.loads(path.read_text())
    segs = {s["id"]: s for s in script["segments"]}
    words = sum(len(s["text"].split()) for s in script["segments"])
    assert 100 <= words <= 165, f"{words} words"
    for item in segs["gotcha"].get("code", []):
        assert len(item["code"]) <= 34, item["code"]
        assert item.get("ok") in (True, False, None)
    assert len(segs["gotcha"].get("code", [])) <= 2
    for s in script["segments"]:
        assert len(s["caption"]) <= 48 or s["id"] == "call", (s["id"], s["caption"])
    yt = script["youtube"]
    assert yt["titles"] and all(len(t) <= 100 and "#Shorts" in t for t in yt["titles"])
    assert yt["summary"] and len(yt["tags"]) >= 5
    assert "<" not in json.dumps(yt) and ">" not in json.dumps(yt), "YouTube rejects < and >"


@pytest.mark.parametrize("path", PANDAS, ids=_id)
def test_pandas_facts(path: Path):
    script = json.loads(path.read_text())
    assert script.get("verify"), "pandas scripts need a verify snippet"
    op = script["op"]
    backend = get_backends()["pandas"]
    spec = backend.ops[op]
    ex = load_lessons("pandas")[op].example
    frames = [arg.frame(ex.inputs.get(arg.name, {})) for arg in spec.inputs]
    kw = {p.name: p.coerce(ex.params.get(p.name, p.default)) for p in spec.params}
    _, outputs = backend.run_frames(op, frames, kw)
    ns = {"pd": pd, "np": np, "re": re, "kw": kw, "out": outputs[0][1],
          **{arg.name: f.copy() for arg, f in zip(spec.inputs, frames)}}
    exec(compile(script["verify"], f"{op}.verify", "exec"), ns)  # noqa: S102 — our own checked-in scripts


@pytest.mark.parametrize("path", MPL, ids=_id)
def test_mpl_facts(path: Path):
    """matplotlib scripts: `verify` runs with the lesson example's inputs (arrays, or DataFrames for df.plot), its params (kw), the
    drawn figure (fig) and its JSON (fig_json, marks) — the marks are what the Short animates."""
    import matplotlib.pyplot as plt

    script = json.loads(path.read_text())
    assert script.get("verify"), "matplotlib scripts need a verify snippet"
    op = script["op"]
    backend = get_backends()["mpl"]
    ex = load_lessons("mpl")[op].example
    result = backend.run(op, ex.inputs, ex.params)
    fig_json = next(t for t in result["tensors"] if t["role"] == "output")["figure"]
    from flowviz.tables import TableArg

    arrays = {t["name"]: np.array(t["data"]).reshape(t["shape"]) for t in result["tensors"]
              if t["role"] == "input" and t["kind"] not in ("table", "series")}
    arrays.update({arg.name: arg.frame(ex.inputs.get(arg.name, {})) for arg in backend.ops[op].inputs
                   if isinstance(arg, TableArg)})  # df.plot ops: their DataFrame
    fig = backend.build_figure(op, ex.inputs, ex.params)
    ns = {"np": np, "re": re, "plt": plt, "fig": fig, "fig_json": fig_json, "marks": fig_json["marks"],
          "kw": ex.params, **arrays}
    try:
        exec(compile(script["verify"], f"{op}.verify", "exec"), ns)  # noqa: S102 — our own checked-in scripts
    finally:
        plt.close("all")
