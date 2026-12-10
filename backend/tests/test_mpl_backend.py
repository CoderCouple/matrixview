"""matplotlib backend: marks, their boxes in the SVG, and which input cells became which mark."""

from __future__ import annotations

import json
import re

import numpy as np
import pytest

from flowviz.backends import get_backends
from flowviz.core import OpError

MPL = get_backends()["mpl"]


def run(op, inputs=None, params=None):
    r = MPL.run(op, inputs or {}, params or {}, 0)
    json.dumps(r)  # the wire format must serialize
    return r, r["tensors"][-1]["figure"]


def sources(r):
    out: dict[int, set] = {}
    for _, m, i, j in r["edges"]:
        out.setdefault(m, set()).add((i, j))
    return out


@pytest.mark.parametrize("op", list(MPL.ops))
def test_every_mark_sits_inside_the_figure(op):
    r, fig = run(op)
    assert fig["marks"] and r["tensors"][-1]["kind"] == "figure"
    assert fig["svg"].startswith("<svg") and fig["frame"].startswith("<svg")
    W, H = fig["width"], fig["height"]
    for m in fig["marks"]:
        if m.get("clipped"):  # outside its axes on purpose (set_xlim / set_ylim)
            continue
        b = m["box"]
        if "d" in b:
            nums = [float(v) for v in re.findall(r"-?[\d.]+", b["d"])]
            pts = list(zip(nums[0::2], nums[1::2]))
        else:
            pts = [(b["x"], b["y"])] if "x" in b else [(b["cx"], b["cy"])]
        if "d" in b:  # an outline may poke out where the axes clip it (edge hexagons): its centre must be inside
            pts = [(sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))]
        for x, y in pts:
            assert -1 <= x <= W + 1 and -1 <= y <= H + 1, (op, m["kind"], x, y)
    assert len(r["tensors"][-1]["data"]) == len(fig["marks"])


def test_bar_reads_its_own_height():
    r, fig = run("bar", {"height": {"values": [3, 7, 1, 5], "shape": [4]}})
    assert [m["value"] for m in fig["marks"]] == [3, 7, 1, 5]
    assert sources(r) == {k: {("i0", k)} for k in range(4)}
    tall = max(fig["marks"], key=lambda m: m["box"]["h"])
    assert tall["value"] == 7  # the tallest box is the largest value


def test_scatter_and_plot_marks_read_x_and_y():
    for op in ("scatter", "plot"):
        r, fig = run(op)
        n = len(fig["marks"])
        assert sources(r) == {k: {("i0", k), ("i1", k)} for k in range(n)}


def test_hist_bars_count_the_cells_in_their_bin():
    x = [0.1, 0.2, 0.25, 1.4, 2.9, 3.0]
    r, fig = run("hist", {"x": {"values": x, "shape": [6]}}, {"bins": 3})
    counts, _ = np.histogram(x, bins=3)
    assert [m["value"] for m in fig["marks"]] == list(counts)
    src = sources(r)
    assert [len(src.get(k, ())) for k in range(3)] == list(counts)
    assert ("i0", 5) in src[2]  # max(x) belongs to the last bin (its right edge is included)


def test_imshow_cells_row_major_row_zero_on_top():
    r, fig = run("imshow", {"Z": {"shape": [2, 3]}})
    cells = fig["marks"]
    assert [m["value"] for m in cells] == [0, 1, 2, 3, 4, 5]
    assert cells[0]["box"]["y"] < cells[3]["box"]["y"]  # row 0 above row 1
    assert cells[0]["color"] != cells[5]["color"]


def test_subplots_grid_and_bad_grid():
    r, fig = run("subplots", params={"nrows": 2, "ncols": 2})
    assert fig["grid"] == [2, 2] and len(fig["axes"]) == 4 and len(fig["marks"]) == 24
    assert sorted(a["grid"] for a in fig["axes"]) == [[0, 0], [0, 1], [1, 0], [1, 1]]
    with pytest.raises(OpError, match="nrows × ncols"):
        MPL.run("subplots", {}, {"nrows": 3}, 0)


def test_figsize_times_dpi_is_pixels():
    _, fig = run("bar")
    assert fig["pixels"] == [round(fig["figsize"][0] * fig["dpi"]), round(fig["figsize"][1] * fig["dpi"])]


def test_marks_cut_off_by_set_xlim_are_flagged_clipped():
    _, fig = run("set_xlim")
    clipped = [m for m in fig["marks"] if m.get("clipped")]
    assert clipped and all(not (2 <= m["x"] <= 7) for m in clipped)


def test_colorbar_axes_add_no_marks():
    _, fig = run("colorbar")
    assert len(fig["marks"]) == 20 and len(fig["axes"]) == 2  # 4 × 5 image cells; the colorbar is not data


def test_pandas_plot_traces_table_cells():
    r, fig = run("df_plot_scatter")
    n = len(fig["marks"])
    df = r["tensors"][0]
    ncols = len(df["columns"])
    units, price = [c["name"] for c in df["columns"]].index("units"), [c["name"] for c in df["columns"]].index("price")
    assert sources(r) == {k: {("i0", k * ncols + units), ("i0", k * ncols + price)} for k in range(n)}
