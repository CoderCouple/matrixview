"""The matplotlib catalog: each op draws on a fresh Figure, fn(fig, *arrays, **params)."""

from __future__ import annotations

import numpy as np

from ..core import OpError, Param, TensorArg
from ..tables import TableArg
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




def _same(*arrs):
    shapes = {a.shape for a in arrs}
    if len(shapes) > 1:
        raise OpError(f"inputs must have the same shape, got {' and '.join(str(a.shape) for a in arrs)}")


def _hist2d_provenance(marks, arrays, kwargs):
    """hist2d cell (r, c) counts the points whose x falls in x-bin c and y in y-bin r."""
    x, y = (a.reshape(-1).astype(float) for a in arrays[:2])
    bins = kwargs.get("bins", 4)
    xe, ye = np.histogram_bin_edges(x, bins), np.histogram_bin_edges(y, bins)
    bx = np.clip(np.searchsorted(xe, x, side="right") - 1, 0, len(xe) - 2)
    by = np.clip(np.searchsorted(ye, y, side="right") - 1, 0, len(ye) - 2)
    cells = [n for n, m in enumerate(marks) if m.kind == "cell" and m.ax == 0]
    out: dict[int, list[tuple[int, int]]] = {n: [] for n in cells}
    ncols = len(xe) - 1
    for j in range(len(x)):
        n = cells[by[j] * ncols + bx[j]]
        out[n] += [(0, j), (1, j)]
    return out


# ---- basic plots --------------------------------------------------------------------------------------

def barh(fig, width, height=0.8):
    fig.subplots().barh(np.arange(len(width)), width, height=height)


LETTERS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")


def pie(fig, x, autopct=True):
    if len(x) > len(LETTERS):
        raise OpError(f"pie labels its wedges A–Z, so at most {len(LETTERS)} values")
    if (x < 0).any():
        raise OpError("pie needs non-negative values: each wedge is x[i] / sum(x) of the circle")
    fig.subplots().pie(x, labels=LETTERS[: len(x)], autopct="%1.0f%%" if autopct else None)


def step(fig, x, y, where="pre"):
    _same(x, y)
    fig.subplots().step(x, y, where=where, marker="o")


def stem(fig, y):
    fig.subplots().stem(y)


def fill_between(fig, x, y, alpha=0.4):
    _same(x, y)
    ax = fig.subplots()
    ax.fill_between(x, y, alpha=alpha)
    ax.plot(x, y, marker="o")


def stackplot(fig, Y):
    if Y.ndim != 2:
        raise OpError(f"stackplot stacks the rows of a 2-D array, got shape {Y.shape}")
    fig.subplots().stackplot(np.arange(Y.shape[1]), Y, labels=[f"Y[{k}]" for k in range(Y.shape[0])])


def errorbar(fig, y, yerr, capsize=4.0):
    _same(y, yerr)
    fig.subplots().errorbar(np.arange(len(y)), y, yerr=yerr, fmt="o", capsize=capsize)


# ---- distributions ------------------------------------------------------------------------------------

def boxplot(fig, X):
    if X.ndim != 2:
        raise OpError(f"boxplot draws one box per column of a 2-D array, got shape {X.shape}")
    fig.subplots().boxplot(X)


def violinplot(fig, X, showmedians=True):
    if X.ndim != 2:
        raise OpError(f"violinplot draws one violin per column of a 2-D array, got shape {X.shape}")
    fig.subplots().violinplot(X, showmedians=showmedians)


def hist2d(fig, x, y, bins=4):
    _same(x, y)
    fig.subplots().hist2d(x, y, bins=bins)


def hexbin(fig, x, y, gridsize=4):
    _same(x, y)
    fig.subplots().hexbin(x, y, gridsize=gridsize)


def ecdf(fig, x):
    fig.subplots().ecdf(x)


# ---- grids & images -----------------------------------------------------------------------------------

def _two_d(Z, name):
    if Z.ndim != 2:
        raise OpError(f"{name} draws a 2-D array, got shape {Z.shape}")


def pcolormesh(fig, Z, cmap="viridis"):
    _two_d(Z, "pcolormesh")
    fig.subplots().pcolormesh(Z, cmap=cmap)


def contour(fig, Z, levels=5):
    _two_d(Z, "contour")
    fig.subplots().contour(Z, levels=levels)


def contourf(fig, Z, levels=5):
    _two_d(Z, "contourf")
    fig.subplots().contourf(Z, levels=levels)


def matshow(fig, Z):
    _two_d(Z, "matshow")
    fig.subplots().matshow(Z)


# ---- figure & layout ----------------------------------------------------------------------------------

def subplot_mosaic(fig, Y):
    if Y.ndim != 2 or Y.shape[0] != 3:
        raise OpError(f"Y needs 3 rows, one per panel A, B, C; got shape {Y.shape}")
    axd = fig.subplot_mosaic("AB;AC")
    for name, row in zip("ABC", Y):
        axd[name].plot(row, marker="o")
        axd[name].set_title(name, fontsize=9)


def twinx(fig, units, temp):
    _same(units, temp)
    ax = fig.subplots()
    ax.bar(np.arange(len(units)), units, color="C0")
    ax.set_ylabel("units", color="C0")
    ax2 = ax.twinx()
    ax2.plot(np.arange(len(temp)), temp, color="C1", marker="o")
    ax2.set_ylabel("temp", color="C1")


def sharex(fig, y1, y2, share=True):
    _same(y1, y2)
    ax1, ax2 = fig.subplots(2, 1, sharex=share)
    ax1.plot(y1, marker="o")
    ax2.plot(np.arange(len(y2)) * 2, y2, marker="o", color="C1")


def figsize(fig, y, width=5.0, height=3.0, dpi=100):
    if not (1 <= width <= 12 and 1 <= height <= 9 and 50 <= dpi <= 200):
        raise OpError("keep width 1–12 in, height 1–9 in and dpi 50–200")
    fig.set_size_inches(width, height)
    fig.set_dpi(dpi)
    fig.subplots().plot(y, marker="o")


# ---- axes setup ---------------------------------------------------------------------------------------

def set_xlim(fig, x, y, xmin=2.0, xmax=7.0):
    _same(x, y)
    ax = fig.subplots()
    ax.plot(x, y, marker="o")
    ax.set_xlim(xmin, xmax)


def set_ylim(fig, y, ymin=-1.0, ymax=1.0):
    ax = fig.subplots()
    ax.plot(y, marker="o")
    ax.set_ylim(ymin, ymax)


def set_yscale(fig, y, scale="log"):
    if scale == "log" and (y <= 0).any():
        raise OpError("a log scale needs positive values")
    ax = fig.subplots()
    ax.plot(y, marker="o")
    ax.set_yscale(scale)


DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def set_xticks(fig, y, rotation=0):
    ax = fig.subplots()
    ax.bar(np.arange(len(y)), y)
    ax.set_xticks(np.arange(len(y)), labels=(DAYS * 3)[: len(y)], rotation=rotation)


def grid(fig, y, axis="both"):
    ax = fig.subplots()
    ax.plot(y, marker="o")
    ax.grid(True, axis=axis)


def legend(fig, Y, loc="best"):
    if Y.ndim != 2:
        raise OpError(f"legend plots one line per row of a 2-D array, got shape {Y.shape}")
    ax = fig.subplots()
    for k, row in enumerate(Y):
        ax.plot(row, marker="o", label=f"series {k}")
    ax.legend(loc=loc)


def set_labels(fig, y, title="Temperature", xlabel="day", ylabel="°C"):
    ax = fig.subplots()
    ax.plot(y, marker="o")
    ax.set(title=title, xlabel=xlabel, ylabel=ylabel)


def axhline(fig, y, level=0.0):
    ax = fig.subplots()
    ax.plot(y, marker="o")
    ax.axhline(level, color="C3", linestyle="--")


def axvline(fig, y, at=3.0):
    ax = fig.subplots()
    ax.plot(y, marker="o")
    ax.axvline(at, color="C3", linestyle="--")


def axvspan(fig, y, xmin=2.0, xmax=4.0):
    ax = fig.subplots()
    ax.plot(y, marker="o")
    ax.axvspan(xmin, xmax, color="C2", alpha=0.2)


def invert_yaxis(fig, width):
    ax = fig.subplots()
    ax.barh(np.arange(len(width)), width)
    ax.invert_yaxis()


def set_aspect(fig, x, y, aspect="equal"):
    _same(x, y)
    ax = fig.subplots()
    ax.scatter(x, y)
    ax.set_aspect(aspect)


# ---- text & annotation --------------------------------------------------------------------------------

def text(fig, y, label="peak"):
    ax = fig.subplots()
    ax.plot(y, marker="o")
    k = int(np.argmax(y))
    ax.text(k, y[k], label, ha="center", va="bottom")


def annotate(fig, y, label="max"):
    ax = fig.subplots()
    ax.plot(y, marker="o")
    k = int(np.argmax(y))
    span = float(y.max() - y.min()) or 1.0
    ax.annotate(label, xy=(k, y[k]), xytext=(k, y[k] - 0.5 * span), ha="center", arrowprops={"arrowstyle": "->"})


def bar_label(fig, height, fmt="%d"):
    ax = fig.subplots()
    bars = ax.bar(np.arange(len(height)), height)
    ax.bar_label(bars, fmt=fmt)


# ---- colour -------------------------------------------------------------------------------------------

def scatter_c(fig, x, y, c, cmap="viridis"):
    _same(x, y, c)
    ax = fig.subplots()
    sc = ax.scatter(x, y, c=c, cmap=cmap)
    fig.colorbar(sc, ax=ax)


def colorbar(fig, Z, cmap="viridis"):
    _two_d(Z, "imshow")
    ax = fig.subplots()
    im = ax.imshow(Z, cmap=cmap)
    fig.colorbar(im, ax=ax)


def lognorm(fig, Z, norm="log"):
    from matplotlib.colors import LogNorm

    _two_d(Z, "imshow")
    if norm == "log" and (Z <= 0).any():
        raise OpError("LogNorm needs positive values")
    ax = fig.subplots()
    im = ax.imshow(Z, norm=LogNorm() if norm == "log" else None)
    fig.colorbar(im, ax=ax)


def alpha(fig, x, y, alpha=0.3):
    _same(x, y)
    if not 0 <= alpha <= 1:
        raise OpError("alpha is an opacity between 0 (invisible) and 1 (solid)")
    fig.subplots().scatter(x, y, s=300, alpha=alpha)


def style(fig, y, style="ggplot"):
    import matplotlib
    import matplotlib.style  # not loaded by `import matplotlib` alone (pyplot loads it)

    with matplotlib.style.context(style):
        fig.set_facecolor(matplotlib.rcParams["figure.facecolor"])
        ax = fig.subplots()
        ax.plot(y, marker="o")
        ax.plot(y[::-1], marker="s")


# ---- pandas plotting ----------------------------------------------------------------------------------

def df_plot(fig, df):
    df.plot(ax=fig.subplots(), marker="o")


def df_plot_bar(fig, df):
    df.plot.bar(x="product", y="units", ax=fig.subplots(), rot=0)


def df_plot_hist(fig, df, bins=4):
    df["units"].plot.hist(bins=bins, ax=fig.subplots(), edgecolor="white")


def df_plot_scatter(fig, df):
    df.plot.scatter(x="units", y="price", ax=fig.subplots())


def df_plot_box(fig, df):
    df.plot.box(ax=fig.subplots())


def series_plot(fig, s, kind="line"):
    s.plot(kind=kind, ax=fig.subplots())


def _series_hist_provenance(marks, arrays, kwargs):
    """df['units'].plot.hist: bar k counts the units values in bin k (cells of the units column)."""
    df = arrays[0]
    col = list(df.columns).index("units")
    x = df["units"].to_numpy(dtype=float)
    edges = np.histogram_bin_edges(x, bins=kwargs.get("bins", 10))
    which = np.clip(np.searchsorted(edges, x, side="right") - 1, 0, len(edges) - 2)
    bars = [n for n, m in enumerate(marks) if m.kind == "bar"]
    return {n: [(0, int(r) * df.shape[1] + col) for r in np.flatnonzero(which == k)] for k, n in enumerate(bars)}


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
    MplOp(
        name='barh', category='Basic plots', fn=barh,
        inputs=[TensorArg('width', (5,), 'randint', 'int64', 1, 10)],
        params=[Param('height', 'float', 0.8, None, 'Bar thickness in data units')],
        code='fig, ax = plt.subplots()\nax.barh(range(len(width)), width, height={height})',
        doc='Horizontal bars: bar i sits at y = i and reaches width[i] along x.',
        rule='bar i: y = i, length = width[i]',
        mark_fn='value', api='matplotlib.axes.Axes.barh',
    ),
    MplOp(
        name='pie', category='Basic plots', fn=pie,
        inputs=[TensorArg('x', (4,), 'randint', 'int64', 1, 9)],
        params=[Param('autopct', 'bool', True, None, "Write each wedge's percentage on it")],
        code="fig, ax = plt.subplots()\nlabels = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')[:len(x)]\nax.pie(x, labels=labels, autopct='%1.0f%%' if {autopct} else None)",
        doc='One wedge per value; wedge i takes x[i] / sum(x) of the circle, so every wedge depends on every value.',
        rule='wedge i angle = 360° · x[i] / Σx',
        mark_fn='share', api='matplotlib.axes.Axes.pie',
    ),
    MplOp(
        name='step', category='Basic plots', fn=step,
        inputs=[TensorArg('x', (8,), 'arange', 'float64'), TensorArg('y', (8,), 'randn', 'float64')],
        params=[Param('where', 'choice', 'pre', ['pre', 'post', 'mid'], 'Where each step jumps: before, after or halfway to the next x')],
        code='fig, ax = plt.subplots()\nax.step(x, y, where={where})',
        doc='Like plot, but joins points with horizontal-then-vertical steps instead of slopes.',
        rule='vertex i = (x[i], y[i]); the line is held flat between them',
        mark_fn='point', api='matplotlib.axes.Axes.step',
    ),
    MplOp(
        name='stem', category='Basic plots', fn=stem,
        inputs=[TensorArg('y', (8,), 'randn', 'float64')],
        params=[],
        code='fig, ax = plt.subplots()\nax.stem(y)',
        doc='A vertical stem from the baseline up (or down) to each value, with a marker on top.',
        rule='stem i: from (i, 0) to (i, y[i])',
        mark_fn='point', api='matplotlib.axes.Axes.stem',
    ),
    MplOp(
        name='fill_between', category='Basic plots', fn=fill_between,
        inputs=[TensorArg('x', (8,), 'arange', 'float64'), TensorArg('y', (8,), 'rand', 'float64')],
        params=[Param('alpha', 'float', 0.4, None, 'Opacity of the filled area')],
        code="fig, ax = plt.subplots()\nax.fill_between(x, y, alpha={alpha})\nax.plot(x, y, marker='o')",
        doc='Shade the area between the curve y and 0: one polygon that every (x[i], y[i]) helps shape.',
        rule='area = polygon through (x[i], y[i]) and back along y = 0',
        mark_fn='area', api='matplotlib.axes.Axes.fill_between',
    ),
    MplOp(
        name='stackplot', category='Basic plots', fn=stackplot,
        inputs=[TensorArg('Y', (3, 6), 'randint', 'int64', 1, 6)],
        params=[],
        code='fig, ax = plt.subplots()\nax.stackplot(range(Y.shape[1]), Y)',
        doc='Stack the rows of Y as bands: band k sits on top of bands 0…k−1, so its top edge is Y[0] + … + Y[k].',
        rule='band k top = Σ_{j≤k} Y[j, i]',
        mark_fn='area', api='matplotlib.axes.Axes.stackplot',
    ),
    MplOp(
        name='errorbar', category='Basic plots', fn=errorbar,
        inputs=[TensorArg('y', (6,), 'randn', 'float64'), TensorArg('yerr', (6,), 'rand', 'float64')],
        params=[Param('capsize', 'float', 4.0, None, 'Width of the end caps in points')],
        code="fig, ax = plt.subplots()\nax.errorbar(range(len(y)), y, yerr=yerr, fmt='o', capsize={capsize})",
        doc='A marker at each value with a vertical bar from y − yerr to y + yerr.',
        rule='bar i: from y[i] − yerr[i] to y[i] + yerr[i]',
        mark_fn='point', api='matplotlib.axes.Axes.errorbar',
    ),
    MplOp(
        name='boxplot', category='Distributions', fn=boxplot,
        inputs=[TensorArg('X', (20, 3), 'randn', 'float64')],
        params=[],
        code='fig, ax = plt.subplots()\nax.boxplot(X)',
        doc='One box per column: the box spans the quartiles (Q1–Q3), the line is the median, whiskers reach the furthest points within 1.5·IQR, and points beyond are drawn as outliers.',
        rule='box j: Q1, median, Q3 of X[:, j]; whiskers to 1.5·IQR',
        mark_fn='point', api='matplotlib.axes.Axes.boxplot',
    ),
    MplOp(
        name='violinplot', category='Distributions', fn=violinplot,
        inputs=[TensorArg('X', (20, 3), 'randn', 'float64')],
        params=[Param('showmedians', 'bool', True, None, 'Draw a line at each median')],
        code='fig, ax = plt.subplots()\nax.violinplot(X, showmedians={showmedians})',
        doc="One violin per column: a mirrored smoothed density (KDE) of that column's values.",
        rule='violin j width at y = KDE of X[:, j] at y',
        mark_fn='area', api='matplotlib.axes.Axes.violinplot',
    ),
    MplOp(
        name='hist2d', category='Distributions', fn=hist2d,
        inputs=[TensorArg('x', (40,), 'randn', 'float64'), TensorArg('y', (40,), 'randn', 'float64')],
        params=[Param('bins', 'int', 4, None, 'Bins along each axis')],
        code='fig, ax = plt.subplots()\nax.hist2d(x, y, bins={bins})',
        doc='A 2-D histogram: the plane is cut into bins × bins cells and each cell is coloured by how many (x, y) points fall in it.',
        rule='cell (r, c) = count of points with x in bin c and y in bin r',
        mark_fn='count', api='matplotlib.axes.Axes.hist2d', provenance=_hist2d_provenance,
    ),
    MplOp(
        name='hexbin', category='Distributions', fn=hexbin,
        inputs=[TensorArg('x', (40,), 'randn', 'float64'), TensorArg('y', (40,), 'randn', 'float64')],
        params=[Param('gridsize', 'int', 4, None, 'Hexagons across the x range')],
        code='fig, ax = plt.subplots()\nax.hexbin(x, y, gridsize={gridsize})',
        doc='Like hist2d with hexagons: each hexagon is coloured by the number of points inside it.',
        rule='hexagon k = count of points nearest its centre',
        mark_fn='count', api='matplotlib.axes.Axes.hexbin',
    ),
    MplOp(
        name='ecdf', category='Distributions', fn=ecdf,
        inputs=[TensorArg('x', (12,), 'randn', 'float64')],
        params=[],
        code='fig, ax = plt.subplots()\nax.ecdf(x)',
        doc='The empirical CDF: a staircase that climbs 1/n at each sorted value, so at x it shows the fraction of values ≤ x.',
        rule='F(t) = (number of x[i] ≤ t) / n',
        mark_fn='point', api='matplotlib.axes.Axes.ecdf',
    ),
    MplOp(
        name='pcolormesh', category='Grids & images', fn=pcolormesh,
        inputs=[TensorArg('Z', (4, 5), 'arange', 'float64')],
        params=[Param('cmap', 'choice', 'viridis', ['viridis', 'magma', 'coolwarm'], 'Colormap: value → colour')],
        code='fig, ax = plt.subplots()\nax.pcolormesh(Z, cmap={cmap})',
        doc='Like imshow but drawn on a mesh: cell (r, c) spans x = c…c+1, y = r…r+1, so row 0 is at the bottom.',
        rule='cell (r, c) colour = cmap(norm(Z[r, c]))',
        mark_fn='colour', api='matplotlib.axes.Axes.pcolormesh',
    ),
    MplOp(
        name='contour', category='Grids & images', fn=contour,
        inputs=[TensorArg('Z', (6, 6), 'randn', 'float64')],
        params=[Param('levels', 'int', 5, None, 'How many height levels to draw lines for')],
        code='fig, ax = plt.subplots()\nax.contour(Z, levels={levels})',
        doc='Lines of equal height through the grid Z, like the contour lines of a map; each level is one mark.',
        rule='level k line: points where interpolated Z = level k',
        mark_fn='level', api='matplotlib.axes.Axes.contour',
    ),
    MplOp(
        name='contourf', category='Grids & images', fn=contourf,
        inputs=[TensorArg('Z', (6, 6), 'randn', 'float64')],
        params=[Param('levels', 'int', 5, None, 'How many height bands')],
        code='fig, ax = plt.subplots()\nax.contourf(Z, levels={levels})',
        doc='Filled contours: the area between two consecutive levels is filled with one colour.',
        rule='band k: region where level k ≤ Z < level k+1',
        mark_fn='level', api='matplotlib.axes.Axes.contourf',
    ),
    MplOp(
        name='matshow', category='Grids & images', fn=matshow,
        inputs=[TensorArg('Z', (4, 4), 'randint', 'int64', 0, 10)],
        params=[],
        code='fig, ax = plt.subplots()\nax.matshow(Z)',
        doc='imshow for matrices: row 0 on top, the column index along the top edge, one cell per entry.',
        rule='cell (r, c) colour = cmap(norm(Z[r, c]))',
        mark_fn='colour', api='matplotlib.axes.Axes.matshow',
    ),
    MplOp(
        name='subplot_mosaic', category='Figure & layout', fn=subplot_mosaic,
        inputs=[TensorArg('Y', (3, 6), 'randn', 'float64')],
        params=[],
        code="fig, axd = plt.subplot_mosaic('AB;AC')\nfor name, row in zip('ABC', Y):\n    axd[name].plot(row, marker='o')",
        doc="Lay out axes from a picture: 'AB;AC' is two rows where A spans both rows on the left, B and C stack on the right.",
        rule='panel A, B, C plot Y[0], Y[1], Y[2]',
        mark_fn='point', api='matplotlib.figure.Figure.subplot_mosaic', figsize=(6.0, 4.0),
    ),
    MplOp(
        name='twinx', category='Figure & layout', fn=twinx,
        inputs=[TensorArg('units', (6,), 'randint', 'int64', 1, 10), TensorArg('temp', (6,), 'randn', 'float64')],
        params=[],
        code="fig, ax = plt.subplots()\nax.bar(range(len(units)), units)\nax2 = ax.twinx()\nax2.plot(range(len(temp)), temp, marker='o')",
        doc='A second y-axis on the right sharing the same x: two quantities with different units on one chart.',
        rule='bars on the left axis, the line on the right axis',
        mark_fn='point', api='matplotlib.axes.Axes.twinx',
    ),
    MplOp(
        name='sharex', category='Figure & layout', fn=sharex,
        inputs=[TensorArg('y1', (6,), 'randn', 'float64'), TensorArg('y2', (6,), 'randn', 'float64')],
        params=[Param('share', 'bool', True, None, 'Share one x-axis range between the two rows')],
        code="fig, (ax1, ax2) = plt.subplots(2, 1, sharex={share})\nax1.plot(y1, marker='o')\nax2.plot(range(0, 2 * len(y2), 2), y2, marker='o')",
        doc='Two stacked axes; with sharex=True they use one x range, so the top plot stretches to match the bottom one.',
        rule='both axes use one x range when shared',
        mark_fn='point', api='matplotlib.pyplot.subplots', figsize=(5.0, 4.0),
    ),
    MplOp(
        name='figsize', category='Figure & layout', fn=figsize,
        inputs=[TensorArg('y', (8,), 'randn', 'float64')],
        params=[Param('width', 'float', 5.0, None, 'Figure width in inches'), Param('height', 'float', 3.0, None, 'Figure height in inches'), Param('dpi', 'int', 100, None, 'Dots (pixels) per inch')],
        code="fig, ax = plt.subplots(figsize=({width}, {height}), dpi={dpi})\nax.plot(y, marker='o')",
        doc="A figure's size is in inches; pixels = inches × dpi. Text and markers are sized in points (1/72 inch), so a bigger figure gives them more room.",
        rule='pixels = figsize × dpi',
        mark_fn='point', api='matplotlib.pyplot.subplots',
    ),
    MplOp(
        name='set_xlim', category='Axes setup', fn=set_xlim,
        inputs=[TensorArg('x', (10,), 'arange', 'float64'), TensorArg('y', (10,), 'randn', 'float64')],
        params=[Param('xmin', 'float', 2.0, None, 'Left edge of the x range'), Param('xmax', 'float', 7.0, None, 'Right edge of the x range')],
        code="fig, ax = plt.subplots()\nax.plot(x, y, marker='o')\nax.set_xlim({xmin}, {xmax})",
        doc='Fix the x range: points outside it are still in the data but fall outside the axes and are clipped.',
        rule='visible x range = [xmin, xmax]',
        mark_fn='point', api='matplotlib.axes.Axes.set_xlim',
    ),
    MplOp(
        name='set_ylim', category='Axes setup', fn=set_ylim,
        inputs=[TensorArg('y', (8,), 'randn', 'float64')],
        params=[Param('ymin', 'float', -1.0, None, 'Bottom of the y range'), Param('ymax', 'float', 1.0, None, 'Top of the y range')],
        code="fig, ax = plt.subplots()\nax.plot(y, marker='o')\nax.set_ylim({ymin}, {ymax})",
        doc='Fix the y range instead of letting matplotlib fit it to the data.',
        rule='visible y range = [ymin, ymax]',
        mark_fn='point', api='matplotlib.axes.Axes.set_ylim',
    ),
    MplOp(
        name='set_yscale', category='Axes setup', fn=set_yscale,
        inputs=[TensorArg('y', (8,), 'randint', 'int64', 1, 1000)],
        params=[Param('scale', 'choice', 'log', ['log', 'linear', 'symlog'], 'How y values map to height')],
        code="fig, ax = plt.subplots()\nax.plot(y, marker='o')\nax.set_yscale({scale})",
        doc='On a log scale equal ratios get equal heights: 1→10 is as tall as 10→100.',
        rule='height ∝ log10(y) on a log scale',
        mark_fn='point', api='matplotlib.axes.Axes.set_yscale',
    ),
    MplOp(
        name='set_xticks', category='Axes setup', fn=set_xticks,
        inputs=[TensorArg('y', (5,), 'randint', 'int64', 1, 10)],
        params=[Param('rotation', 'int', 0, None, 'Tick label angle in degrees')],
        code="fig, ax = plt.subplots()\ndays = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'] * 3\nax.bar(range(len(y)), y)\nax.set_xticks(range(len(y)), labels=days[:len(y)], rotation={rotation})",
        doc='Choose where ticks go and what they say: positions and labels are separate lists.',
        rule='tick i at x = i labelled labels[i]',
        mark_fn='value', api='matplotlib.axes.Axes.set_xticks',
    ),
    MplOp(
        name='grid', category='Axes setup', fn=grid,
        inputs=[TensorArg('y', (8,), 'randn', 'float64')],
        params=[Param('axis', 'choice', 'both', ['both', 'x', 'y'], 'Which gridlines to draw')],
        code="fig, ax = plt.subplots()\nax.plot(y, marker='o')\nax.grid(True, axis={axis})",
        doc='Gridlines across the axes at every major tick, to read values off the plot.',
        rule='a line at each major tick of the chosen axis',
        mark_fn='point', api='matplotlib.axes.Axes.grid',
    ),
    MplOp(
        name='legend', category='Axes setup', fn=legend,
        inputs=[TensorArg('Y', (3, 8), 'randn', 'float64')],
        params=[Param('loc', 'choice', 'best', ['best', 'upper right', 'lower left', 'center'], 'Where the legend box goes')],
        code="fig, ax = plt.subplots()\nfor k, row in enumerate(Y):\n    ax.plot(row, marker='o', label=f'series {{k}}')\nax.legend(loc={loc})",
        doc='A key that names each labelled artist; it only lists artists given a label=.',
        rule='one legend entry per labelled line',
        mark_fn='point', api='matplotlib.axes.Axes.legend',
    ),
    MplOp(
        name='set_labels', category='Axes setup', fn=set_labels,
        inputs=[TensorArg('y', (7,), 'randn', 'float64')],
        params=[Param('title', 'str', 'Temperature', None, 'Axes title'), Param('xlabel', 'str', 'day', None, 'x-axis label'), Param('ylabel', 'str', '°C', None, 'y-axis label')],
        code="fig, ax = plt.subplots()\nax.plot(y, marker='o')\nax.set(title={title}, xlabel={xlabel}, ylabel={ylabel})",
        doc='Name the axes and the plot. ax.set(...) sets several properties at once; each has its own setter too.',
        rule='title above the axes, labels beside them',
        mark_fn='point', api='matplotlib.axes.Axes.set',
    ),
    MplOp(
        name='axhline', category='Axes setup', fn=axhline,
        inputs=[TensorArg('y', (8,), 'randn', 'float64')],
        params=[Param('level', 'float', 0.0, None, 'Height of the line')],
        code="fig, ax = plt.subplots()\nax.plot(y, marker='o')\nax.axhline({level}, color='C3', linestyle='--')",
        doc='A horizontal line across the whole axes at one y value, whatever the x range.',
        rule='line y = level, from the left edge to the right edge',
        mark_fn='point', api='matplotlib.axes.Axes.axhline',
    ),
    MplOp(
        name='axvline', category='Axes setup', fn=axvline,
        inputs=[TensorArg('y', (8,), 'randn', 'float64')],
        params=[Param('at', 'float', 3.0, None, 'x position of the line')],
        code="fig, ax = plt.subplots()\nax.plot(y, marker='o')\nax.axvline({at}, color='C3', linestyle='--')",
        doc='A vertical line across the whole axes at one x value.',
        rule='line x = at, from bottom to top',
        mark_fn='point', api='matplotlib.axes.Axes.axvline',
    ),
    MplOp(
        name='axvspan', category='Axes setup', fn=axvspan,
        inputs=[TensorArg('y', (8,), 'randn', 'float64')],
        params=[Param('xmin', 'float', 2.0, None, 'Left edge'), Param('xmax', 'float', 4.0, None, 'Right edge')],
        code="fig, ax = plt.subplots()\nax.plot(y, marker='o')\nax.axvspan({xmin}, {xmax}, color='C2', alpha=0.2)",
        doc='Shade a vertical band from xmin to xmax across the full height.',
        rule='band xmin ≤ x ≤ xmax, full height',
        mark_fn='point', api='matplotlib.axes.Axes.axvspan',
    ),
    MplOp(
        name='invert_yaxis', category='Axes setup', fn=invert_yaxis,
        inputs=[TensorArg('width', (5,), 'randint', 'int64', 1, 10)],
        params=[],
        code='fig, ax = plt.subplots()\nax.barh(range(len(width)), width)\nax.invert_yaxis()',
        doc="Flip the y-axis so it grows downward: barh's first bar moves to the top, like a ranked list.",
        rule='y = 0 at the top',
        mark_fn='value', api='matplotlib.axes.Axes.invert_yaxis',
    ),
    MplOp(
        name='set_aspect', category='Axes setup', fn=set_aspect,
        inputs=[TensorArg('x', (12,), 'randn', 'float64'), TensorArg('y', (12,), 'randn', 'float64')],
        params=[Param('aspect', 'choice', 'equal', ['equal', 'auto'], 'equal: one unit is as long on x as on y')],
        code='fig, ax = plt.subplots()\nax.scatter(x, y)\nax.set_aspect({aspect})',
        doc="With aspect='equal' one unit on x is as long as one on y, so circles look round; 'auto' stretches to fill the axes.",
        rule='x unit length = y unit length when equal',
        mark_fn='point', api='matplotlib.axes.Axes.set_aspect',
    ),
    MplOp(
        name='text', category='Text & annotation', fn=text,
        inputs=[TensorArg('y', (6,), 'randn', 'float64')],
        params=[Param('label', 'str', 'peak', None, 'The text to write')],
        code="fig, ax = plt.subplots()\nax.plot(y, marker='o')\nk = y.argmax()\nax.text(k, y[k], {label}, ha='center', va='bottom')",
        doc='Write text at a data position; ha and va choose which point of the text sits there.',
        rule='text anchored at (k, y[k])',
        mark_fn='point', api='matplotlib.axes.Axes.text',
    ),
    MplOp(
        name='annotate', category='Text & annotation', fn=annotate,
        inputs=[TensorArg('y', (6,), 'randn', 'float64')],
        params=[Param('label', 'str', 'max', None, 'The annotation text')],
        code="fig, ax = plt.subplots()\nax.plot(y, marker='o')\nk = y.argmax()\nax.annotate({label}, xy=(k, y[k]), xytext=(k, y[k] - (y.max() - y.min()) / 2), ha='center', arrowprops=dict(arrowstyle='->'))",
        doc='Text with an arrow: xy is the point being labelled, xytext is where the text sits.',
        rule='arrow from xytext to xy',
        mark_fn='point', api='matplotlib.axes.Axes.annotate',
    ),
    MplOp(
        name='bar_label', category='Text & annotation', fn=bar_label,
        inputs=[TensorArg('height', (5,), 'randint', 'int64', 1, 10)],
        params=[Param('fmt', 'str', '%d', None, 'Format for each label')],
        code='fig, ax = plt.subplots()\nbars = ax.bar(range(len(height)), height)\nax.bar_label(bars, fmt={fmt})',
        doc="Write each bar's value on (or above) it, taken from the bars themselves.",
        rule='label i = fmt % height[i] at the top of bar i',
        mark_fn='value', api='matplotlib.axes.Axes.bar_label',
    ),
    MplOp(
        name='scatter_c', category='Colour', fn=scatter_c,
        inputs=[TensorArg('x', (15,), 'randn', 'float64'), TensorArg('y', (15,), 'randn', 'float64'), TensorArg('c', (15,), 'randn', 'float64')],
        params=[Param('cmap', 'choice', 'viridis', ['viridis', 'plasma', 'coolwarm'], 'Colormap for c')],
        code='fig, ax = plt.subplots()\nsc = ax.scatter(x, y, c=c, cmap={cmap})\nfig.colorbar(sc, ax=ax)',
        doc='Colour each point by a third value: c[i] goes through the colormap; the colorbar shows the scale.',
        rule='point i colour = cmap(norm(c[i]))',
        mark_fn='point', api='matplotlib.axes.Axes.scatter',
    ),
    MplOp(
        name='colorbar', category='Colour', fn=colorbar,
        inputs=[TensorArg('Z', (4, 5), 'randn', 'float64')],
        params=[Param('cmap', 'choice', 'viridis', ['viridis', 'magma', 'coolwarm'], 'Colormap')],
        code='fig, ax = plt.subplots()\nim = ax.imshow(Z, cmap={cmap})\nfig.colorbar(im, ax=ax)',
        doc='A colorbar is a small extra axes that shows which colour means which value; it takes space from the parent axes.',
        rule='colorbar spans min(Z)…max(Z)',
        mark_fn='colour', api='matplotlib.figure.Figure.colorbar',
    ),
    MplOp(
        name='lognorm', category='Colour', fn=lognorm,
        inputs=[TensorArg('Z', (4, 5), 'randint', 'int64', 1, 1000)],
        params=[Param('norm', 'choice', 'log', ['log', 'linear'], 'How values map to colours')],
        code='from matplotlib.colors import LogNorm\nfig, ax = plt.subplots()\nnorm = LogNorm() if {norm} == "log" else None\nim = ax.imshow(Z, norm=norm)\nfig.colorbar(im, ax=ax)',
        doc='LogNorm maps values to colours on a log scale, so 1, 10, 100 and 1000 get evenly spaced colours.',
        rule='colour = cmap((log Z − log min) / (log max − log min))',
        mark_fn='colour', api='matplotlib.colors.LogNorm',
    ),
    MplOp(
        name='alpha', category='Colour', fn=alpha,
        inputs=[TensorArg('x', (30,), 'randn', 'float64'), TensorArg('y', (30,), 'randn', 'float64')],
        params=[Param('alpha', 'float', 0.3, None, 'Opacity from 0 (invisible) to 1 (solid)')],
        code='fig, ax = plt.subplots()\nax.scatter(x, y, s=300, alpha={alpha})',
        doc='Transparency: where translucent markers overlap they look darker, showing density.',
        rule='drawn colour = alpha · colour + (1 − alpha) · background',
        mark_fn='point', api='matplotlib.axes.Axes.scatter',
    ),
    MplOp(
        name='style', category='Colour', fn=style,
        inputs=[TensorArg('y', (8,), 'randn', 'float64')],
        params=[Param('style', 'choice', 'ggplot', ['ggplot', 'default', 'seaborn-v0_8-whitegrid', 'bmh'], 'A named set of rcParams')],
        code="with plt.style.context({style}):\n    fig, ax = plt.subplots()\n    ax.plot(y, marker='o')\n    ax.plot(y[::-1], marker='s')",
        doc='A style sheet changes the defaults (colours, background, grid, fonts) for everything drawn inside it.',
        rule='same data, different rcParams',
        mark_fn='point', api='matplotlib.style.context',
    ),
    MplOp(
        name='df_plot', category='pandas plotting', fn=df_plot,
        inputs=[TableArg('df', 'temps')],
        params=[],
        code="ax = df.plot(marker='o')",
        doc='DataFrame.plot draws each numeric column as a line against the index, and labels the x-axis with the index name.',
        rule='line per column: vertex r = (index[r], df[col][r])',
        mark_fn='point', api='pandas.DataFrame.plot',
    ),
    MplOp(
        name='df_plot_bar', category='pandas plotting', fn=df_plot_bar,
        inputs=[TableArg('df', 'sales')],
        params=[],
        code="ax = df.plot.bar(x='product', y='units', rot=0)",
        doc='One bar per row: x labels come from one column, heights from another.',
        rule="bar r: label df['product'][r], height df['units'][r]",
        mark_fn='value', api='pandas.DataFrame.plot.bar',
    ),
    MplOp(
        name='df_plot_hist', category='pandas plotting', fn=df_plot_hist,
        inputs=[TableArg('df', 'sales', rows=10)],
        params=[Param('bins', 'int', 4, None, 'Number of bins')],
        code="ax = df['units'].plot.hist(bins={bins})",
        doc="A histogram of one column: pandas calls matplotlib's hist on the column's values.",
        rule='bar k height = count of units in bin k',
        mark_fn='count', api='pandas.Series.plot.hist', provenance=_series_hist_provenance,
    ),
    MplOp(
        name='df_plot_scatter', category='pandas plotting', fn=df_plot_scatter,
        inputs=[TableArg('df', 'sales', rows=10)],
        params=[],
        code="ax = df.plot.scatter(x='units', y='price')",
        doc='One point per row at (df[x][r], df[y][r]); the axes are labelled with the column names.',
        rule='point r = (units[r], price[r])',
        mark_fn='point', api='pandas.DataFrame.plot.scatter',
    ),
    MplOp(
        name='df_plot_box', category='pandas plotting', fn=df_plot_box,
        inputs=[TableArg('df', 'scores', rows=5)],
        params=[],
        code='ax = df.plot.box()',
        doc='One box per numeric column; text columns like name are skipped.',
        rule='box per column: quartiles, median, whiskers',
        mark_fn='point', api='pandas.DataFrame.plot.box',
    ),
    MplOp(
        name='series_plot', category='pandas plotting', fn=series_plot,
        inputs=[TableArg('s', 'temps', column='temp')],
        params=[Param('kind', 'choice', 'line', ['line', 'bar', 'area'], 'Which kind of plot')],
        code='ax = s.plot(kind={kind})',
        doc='Series.plot draws the values against the index; kind picks line, bar, area and more.',
        rule='vertex/bar r = (index[r], s[r])',
        mark_fn='point', api='pandas.Series.plot',
    ),
]
