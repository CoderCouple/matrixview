"""The matplotlib catalog: each op draws on a fresh Figure, fn(fig, *arrays, **params)."""

from __future__ import annotations

import numpy as np

from ..core import OpError, Param, TensorArg
from .mpl_backend import MplOp


def _hist_provenance(marks, arrays, kwargs):
    """hist bar k counts the cells in bin k: edges[k] ≤ x < edges[k + 1] (the last bin includes its right edge).
    Bins come from NumPy's own edges, as matplotlib's do; comparing against the drawn rectangles would let
    float rounding push min(x) out of the first bin."""
    x = arrays[0].reshape(-1).astype(float)
    edges = np.histogram_bin_edges(x, bins=kwargs.get("bins", 10))
    which = np.clip(np.searchsorted(edges, x, side="right") - 1, 0, len(edges) - 2)
    bars = [n for n, m in enumerate(marks) if m.kind == "bar"]
    return {n: [(0, j) for j in np.flatnonzero(which == k).tolist()] for k, n in enumerate(bars)}


def plot(fig, x, y, marker="o", linestyle="-"):
    if x.shape != y.shape:
        raise OpError(f"x and y must have the same shape, got {x.shape} and {y.shape}")
    ax = fig.subplots()
    ax.plot(x, y, marker=marker, linestyle=linestyle)


def scatter(fig, x, y, s=40.0):
    if x.shape != y.shape:
        raise OpError(f"x and y must have the same shape, got {x.shape} and {y.shape}")
    ax = fig.subplots()
    ax.scatter(x, y, s=s)


def bar(fig, height, width=0.8):
    ax = fig.subplots()
    ax.bar(np.arange(len(height)), height, width=width)


def hist(fig, x, bins=6):
    ax = fig.subplots()
    ax.hist(x, bins=bins, edgecolor="white")


def subplots(fig, Y, nrows=2, ncols=2):
    if Y.ndim != 2 or Y.shape[0] != nrows * ncols:
        raise OpError(f"Y needs nrows × ncols = {nrows * ncols} rows (one per subplot), got shape {Y.shape}")
    axes = fig.subplots(nrows, ncols, squeeze=False, sharey=True)
    for k, (ax, row) in enumerate(zip(axes.flat, Y)):
        ax.plot(row, marker="o")
        ax.set_title(f"Y[{k}]", fontsize=9)


def imshow(fig, Z, cmap="viridis"):
    if Z.ndim != 2:
        raise OpError(f"imshow draws a 2-D array, got shape {Z.shape}")
    ax = fig.subplots()
    ax.imshow(Z, cmap=cmap)


OPS = [
    MplOp(
        name="plot", category="Basic plots", fn=plot,
        inputs=[TensorArg("x", (8,), "arange", "float64"), TensorArg("y", (8,), "randn", "float64")],
        params=[Param("marker", "choice", "o", ["o", "s", "^", "none"], "Marker drawn at each point ('none' for a bare line)"),
                Param("linestyle", "choice", "-", ["-", "--", ":", "none"], "How consecutive points are joined")],
        code="fig, ax = plt.subplots()\nax.plot(x, y, marker={marker}, linestyle={linestyle})",
        doc="Draw y against x as points joined by lines: one vertex per (x[i], y[i]) pair.",
        rule="vertex i = (x[i], y[i]); the line joins vertex i to vertex i + 1",
        mark_fn="point", api="matplotlib.axes.Axes.plot",
    ),
    MplOp(
        name="scatter", category="Basic plots", fn=scatter,
        inputs=[TensorArg("x", (12,), "randn", "float64"), TensorArg("y", (12,), "randn", "float64")],
        params=[Param("s", "float", 40.0, None, "Marker area in points² (so the radius grows with √s)")],
        code="fig, ax = plt.subplots()\nax.scatter(x, y, s={s})",
        doc="One marker per (x[i], y[i]) pair, with no lines between them.",
        rule="point i = (x[i], y[i]), area s",
        mark_fn="point", api="matplotlib.axes.Axes.scatter",
    ),
    MplOp(
        name="bar", category="Basic plots", fn=bar,
        inputs=[TensorArg("height", (5,), "randint", "int64", 1, 10)],
        params=[Param("width", "float", 0.8, None, "Bar width in data units (1 = bars touch)")],
        code="fig, ax = plt.subplots()\nax.bar(range(len(height)), height, width={width})",
        doc="One rectangle per value: bar i stands at x = i and is height[i] tall.",
        rule="bar i: x = i, height = height[i]",
        mark_fn="height", api="matplotlib.axes.Axes.bar",
    ),
    MplOp(
        name="hist", category="Distributions", fn=hist,
        inputs=[TensorArg("x", (30,), "randn", "float64")],
        params=[Param("bins", "int", 6, None, "Number of equal-width bins between min(x) and max(x)")],
        code="fig, ax = plt.subplots()\nax.hist(x, bins={bins})",
        doc="Split the range of x into equal bins and draw one bar per bin, as tall as the number of values in it.",
        rule="bar k height = count of x[i] with edges[k] ≤ x[i] < edges[k + 1]",
        mark_fn="count", provenance=_hist_provenance, api="matplotlib.axes.Axes.hist",
    ),
    MplOp(
        name="subplots", category="Figure & layout", fn=subplots, figsize=(6.0, 4.2),
        inputs=[TensorArg("Y", (4, 6), "randn", "float64")],
        params=[Param("nrows", "int", 2, None, "Rows of the axes grid"),
                Param("ncols", "int", 2, None, "Columns of the axes grid")],
        code="fig, axes = plt.subplots({nrows}, {ncols}, sharey=True)\nfor ax, row in zip(axes.flat, Y):\n    ax.plot(row, marker='o')",
        doc="A grid of axes in one figure: axes[r, c] is the subplot in row r, column c; here row k of Y goes to the k-th subplot.",
        rule="subplot k (row-major) plots Y[k]: vertex i = (i, Y[k, i])",
        mark_fn="point", api="matplotlib.pyplot.subplots",
    ),
    MplOp(
        name="imshow", category="Grids & images", fn=imshow,
        inputs=[TensorArg("Z", (4, 5), "arange", "float64")],
        params=[Param("cmap", "choice", "viridis", ["viridis", "gray", "magma", "coolwarm"], "Colormap: value → colour")],
        code="fig, ax = plt.subplots()\nax.imshow(Z, cmap={cmap})",
        doc="Draw a 2-D array as a grid of coloured cells: cell (r, c) gets the colormap colour of Z[r, c]; row 0 is at the top.",
        rule="cell (r, c) colour = cmap(norm(Z[r, c])), norm maps min(Z)…max(Z) to 0…1",
        mark_fn="colour", api="matplotlib.axes.Axes.imshow",
    ),
]
