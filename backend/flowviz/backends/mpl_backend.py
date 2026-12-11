"""matplotlib backend: data → marks.

PyTorch, NumPy and pandas map data to data; matplotlib maps data to *marks* — bars, points, line
vertices, image cells. So the output here is a figure: matplotlib's own SVG (exactly what it draws)
plus a mark list, one entry per drawn piece, with its data coordinates and its box in the SVG. The
marks are the output's elements, so the usual `edges` ([out, markIndex, in, cell]) say which input
cell became which mark, and hover, pinning and explanations work unchanged.

Ops draw on a fresh object-oriented Figure (no pyplot state, safe on a server). Tracing nudges one
input cell at a time and compares the marks' data (bar x/height, point offsets, vertex xy, cell
value) without drawing; ops whose marks aggregate many cells (hist) give their provenance directly.
"""

from __future__ import annotations

import io
import re
from dataclasses import dataclass, field
from typing import Any, Callable

import numpy as np

from ..core import (
    MAX_ELEMENTS,
    SCHEMA_VERSION,
    Backend,
    OpError,
    OpSpec,
    Param,
    TensorArg,
    TensorData,
    make_input,
    render_code,
)

DPI = 100
PT = 72 / DPI  # matplotlib's SVG is in points; display coordinates are pixels at the figure's dpi
FIGSIZE = (5.0, 3.4)
MAX_TRACE_CELLS = 150
RC = {"svg.fonttype": "none", "svg.hashsalt": "matrixview", "font.size": 10, "figure.facecolor": "white"}


@dataclass
class MplOp(OpSpec):
    """An OpSpec whose fn draws: fn(fig, *arrays, **params)."""

    figsize: tuple[float, float] = FIGSIZE
    mark_fn: str = "value"  # how a mark reads its cells, for the explanation: height / point / count / colour
    # Optional explicit provenance (marks, arrays, kwargs) -> {mark index: [(input index, flat)]}
    provenance: Callable[..., dict[int, list[tuple[int, int]]]] | None = None
    api: str = ""  # qualified name, e.g. matplotlib.axes.Axes.bar
    extra: dict = field(default_factory=dict)


@dataclass
class Mark:
    kind: str  # bar | point | vertex | cell
    ax: int
    group: int  # the artist this mark belongs to (one line, one bar container, ...)
    value: float  # the mark's main number: bar height, point/vertex y, cell value, hist count
    sig: tuple  # the mark's data, compared when tracing
    artist: Any = None
    index: int = 0  # position inside its artist (point k of a scatter, vertex k of a line)
    data: dict = field(default_factory=dict)


def _sig6(v: float) -> float:
    """6 significant digits: 1/3 shows as 0.333333, not 0.3333333333333333."""
    return float(f"{float(v):.6g}")


def _hex(rgba) -> str:
    r, g, b = (int(round(255 * float(c))) for c in rgba[:3])
    return f"#{r:02x}{g:02x}{b:02x}"


def _round(*vals) -> tuple:
    return tuple(round(float(v), 9) for v in vals)


def _bar_orientation(ax) -> dict[int, str]:
    """id(rectangle) -> 'vertical' | 'horizontal' for bars made by bar/barh/hist (their BarContainers)."""
    out = {}
    for cont in ax.containers:
        orient = getattr(cont, "orientation", None)
        for p in getattr(cont, "patches", []) or []:
            out[id(p)] = orient or "vertical"
    return out


def _paths_of(col) -> list[tuple[Any, Any, np.ndarray]]:
    """A collection's pieces as matplotlib draws them: (path, transform, display offset) per piece."""
    transform, offset_trf, offsets, paths = col._prepare_points()
    offsets = np.asarray(offsets)
    n = max(len(paths), len(offsets)) if len(paths) else 0
    out = []
    for k in range(n):
        path = paths[k % len(paths)]
        off = offset_trf.transform(offsets[k % len(offsets)]) if len(offsets) else np.zeros(2)
        out.append((path, transform, off))
    return out


def extract_marks(fig) -> list[Mark]:
    """Every data mark of the figure, axes by axes: images, patches, collections, lines, texts.

    kinds: bar (axis-aligned rectangle) · shape (any other patch: wedge, span, polygon) · point (scatter
    marker) · cell (image or mesh cell) · area (one piece of a collection: filled band, hexagon, contour
    level, error/stem segment) · vertex (a line's data point) · text (a label in the axes)."""
    from matplotlib.collections import PathCollection, QuadMesh
    from matplotlib.patches import Rectangle

    marks: list[Mark] = []
    group = 0
    for a, ax in enumerate(fig.axes):
        if getattr(ax, "_colorbar", None) is not None:  # a colorbar is a legend for colours, not data
            continue
        for im in ax.images:
            arr = np.asarray(im.get_array())
            rows, cols = arr.shape[:2]
            for r in range(rows):
                for c in range(cols):
                    v = float(arr[r, c])
                    marks.append(Mark("cell", a, group, v, _round(v), im, r * cols + c, {"row": r, "col": c}))
            group += 1
        orient = _bar_orientation(ax)
        for p in ax.patches:
            if not p.get_visible():
                continue
            if isinstance(p, Rectangle):
                x, y, w, h = p.get_x(), p.get_y(), p.get_width(), p.get_height()
                value = w if orient.get(id(p)) == "horizontal" else h
                marks.append(Mark("bar", a, group, float(value), _round(x, y, w, h), p, 0, {"x": x, "y": y, "w": w, "h": h}))
            else:  # wedges (pie), polygons, spans: their share of a turn if they have angles, else 0
                t1, t2 = getattr(p, "theta1", None), getattr(p, "theta2", None)
                value = (t2 - t1) / 360 if t1 is not None else 0.0
                verts = p.get_path().vertices
                name = {"Wedge": "wedge", "Rectangle": "span", "Polygon": "polygon"}.get(type(p).__name__, "shape")
                marks.append(Mark("shape", a, group, float(value), _round(value, *np.round(verts.ravel()[:40], 6)), p, 0, {"name": name}))
        group += 1
        for col in ax.collections:
            if not col.get_visible():
                continue
            if isinstance(col, PathCollection):
                offs = np.asarray(col.get_offsets())
                sizes = col.get_sizes()
                arr = col.get_array()
                for k, (x, y) in enumerate(offs):
                    s = sizes[k % len(sizes)] if len(sizes) else 0
                    c = float(arr[k]) if arr is not None and len(arr) > k else None
                    sig = _round(x, y, s, c if c is not None else 0)
                    marks.append(Mark("point", a, group, float(y), sig, col, k, {"x": float(x), "y": float(y)}))
            elif isinstance(col, QuadMesh):  # pcolormesh / hist2d: one cell per quad
                coords = np.asarray(col.get_coordinates())
                arr = np.asarray(col.get_array()).reshape(coords.shape[0] - 1, coords.shape[1] - 1)
                rows, cols = arr.shape
                for r in range(rows):
                    for c in range(cols):
                        v = float(arr[r, c])
                        marks.append(Mark("cell", a, group, v, _round(v, *coords[r, c], *coords[r + 1, c + 1]), col,
                                          r * cols + c, {"row": r, "col": c, "mesh": True}))
            else:  # filled bands, hexagons, contour levels, error/stem segments: one mark per piece
                arr = col.get_array()
                paths = col.get_paths()
                offs = np.asarray(col.get_offsets())
                n = max(len(paths), len(offs) if len(paths) == 1 else 0)
                cls = type(col).__name__
                name = ("level" if "Contour" in cls else "segment" if cls == "LineCollection"
                        else "hexagon" if len(paths) == 1 and len(offs) > 1 else "area")
                for k in range(n):
                    path = paths[k % len(paths)]
                    if len(path.vertices) == 0:
                        continue
                    v = arr[k] if arr is not None and len(arr) > k else None
                    if v is None:  # a segment's value: half its vertical extent (an error bar's ±)
                        ys = path.vertices[:, 1]
                        v = (ys.max() - ys.min()) / 2
                    off = tuple(offs[k % len(offs)]) if len(offs) and len(paths) == 1 else ()
                    sig = _round(float(v), *off, *np.round(path.vertices.ravel()[:60], 6))
                    marks.append(Mark("area", a, group, float(v), sig, col, k, {"name": name}))
            group += 1
        for ln in ax.lines:
            if not ln.get_visible():
                continue
            xy = np.asarray(ln.get_xydata())
            for k, (x, y) in enumerate(xy):
                marks.append(Mark("vertex", a, group, float(y), _round(x, y), ln, k, {"x": float(x), "y": float(y)}))
            group += 1
        for t in ax.texts:
            if not t.get_visible() or not t.get_text():
                continue
            try:
                value = float(t.get_text().replace("%", "").replace("−", "-"))
            except ValueError:
                value = 0.0
            x, y = t.get_position()
            marks.append(Mark("text", a, group, value, (t.get_text(), *_round(x, y)), t, 0, {"text": t.get_text()}))
            group += 1
    return marks


def _polys_d(polys, fig_h: float, k: float, max_pts: int = 80) -> str:
    """SVG path data (points, y down) for display-space polygons, each thinned to ≤ max_pts vertices."""
    parts = []
    for poly in polys:
        poly = np.asarray(poly)
        if len(poly) == 0:
            continue
        if len(poly) > max_pts:
            poly = poly[np.linspace(0, len(poly) - 1, max_pts).astype(int)]
        pts = [f"{x * k:.2f} {(fig_h - y) * k:.2f}" for x, y in poly]
        parts.append("M " + " L ".join(pts) + " Z")
    return " ".join(parts)


def _box(m: Mark, fig_h: float, k: float) -> dict:
    """The mark's place in the SVG (points, y down): a rect {x, y, w, h}, a centre {cx, cy, r}, or a path {d}.
    `k` converts display pixels to SVG points (72 / dpi)."""
    def pt(xp, yp):
        return xp * k, (fig_h - yp) * k

    def rect(bb):
        x0, y1 = pt(bb.x0, bb.y0)
        x1, y0 = pt(bb.x1, bb.y1)
        return {"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0}

    if m.kind in ("bar", "text"):
        return rect(m.artist.get_window_extent())
    if m.kind == "shape":
        p = m.artist
        return {"d": _polys_d(p.get_path().to_polygons(p.get_transform(), closed_only=False), fig_h, k)}
    if m.kind == "area":
        path, transform, off = _paths_of(m.artist)[m.index]
        polys = [np.asarray(poly) + off for poly in path.to_polygons(transform, closed_only=False)]
        return {"d": _polys_d(polys, fig_h, k)}
    if m.kind == "cell":
        art = m.artist
        r, c = m.data["row"], m.data["col"]
        if m.data.get("mesh"):
            coords = np.asarray(art.get_coordinates())
            corners = art.axes.transData.transform([coords[r, c], coords[r + 1, c + 1]])
        else:
            left, right, bottom, top = art.get_extent()
            rows, cols = np.asarray(art.get_array()).shape[:2]
            w, h = (right - left) / cols, (bottom - top) / rows
            corners = art.axes.transData.transform([(left + c * w, top + r * h), (left + (c + 1) * w, top + (r + 1) * h)])
        (xa, ya), (xb, yb) = (pt(*corners[0]), pt(*corners[1]))
        return {"x": min(xa, xb), "y": min(ya, yb), "w": abs(xb - xa), "h": abs(yb - ya)}
    if m.kind == "point":
        col = m.artist
        xp, yp = col.get_offset_transform().transform(np.asarray(col.get_offsets())[m.index])
        sizes = col.get_sizes()
        s = float(sizes[m.index % len(sizes)]) if len(sizes) else 36.0
        cx, cy = pt(xp, yp)
        return {"cx": cx, "cy": cy, "r": max(2.5, np.sqrt(s) / 2)}  # scatter sizes are points², so radius = √s / 2 pt
    ln = m.artist
    xp, yp = ln.get_transform().transform(np.asarray(ln.get_xydata())[m.index])
    cx, cy = pt(xp, yp)
    return {"cx": cx, "cy": cy, "r": max(2.5, ln.get_markersize() / 2)}


def _color(m: Mark) -> str:
    from matplotlib.colors import to_rgba

    a = m.artist
    try:
        if m.kind == "cell":
            arr = np.asarray(a.get_array())
            if m.data.get("mesh"):
                return _hex(a.get_facecolors()[m.index]) if len(a.get_facecolors()) > m.index else _hex(a.cmap(a.norm(arr.reshape(-1)[m.index])))
            return _hex(a.cmap(a.norm(arr[m.data["row"], m.data["col"]])))
        if m.kind in ("bar", "shape"):
            return _hex(a.get_facecolor())
        if m.kind in ("point", "area"):
            fc = a.get_facecolors()
            if not len(fc) or (m.kind == "area" and fc[m.index % len(fc)][3] == 0):
                fc = a.get_edgecolors()
            return _hex(fc[m.index % len(fc)]) if len(fc) else "#1f77b4"
        if m.kind == "text":
            return _hex(to_rgba(a.get_color()))
        return _hex(to_rgba(a.get_color()))
    except Exception:  # noqa: BLE001 — a colour is cosmetic
        return "#1f77b4"


def _svg(fig) -> str:
    buf = io.StringIO()
    fig.savefig(buf, format="svg", metadata={"Date": None, "Creator": None})
    svg = buf.getvalue()
    svg = svg[svg.index("<svg"):]  # drop the XML prolog and doctype
    return re.sub(r"<metadata>.*?</metadata>", "", svg, flags=re.S)


def _axes_info(fig) -> list[dict]:
    h = fig.bbox.height
    PT = 72 / fig.dpi
    out = []
    for ax in fig.axes:
        bb = ax.get_window_extent()
        spec = ax.get_subplotspec()
        grid = [spec.rowspan.start, spec.colspan.start] if spec else [0, 0]
        out.append({
            "grid": grid,
            "box": _num({"x": bb.x0 * PT, "y": (h - bb.y1) * PT, "w": bb.width * PT, "h": bb.height * PT}),
            "xlim": [float(v) for v in ax.get_xlim()], "ylim": [float(v) for v in ax.get_ylim()],
            "xscale": ax.get_xscale(), "yscale": ax.get_yscale(),
            "title": ax.get_title(), "xlabel": ax.get_xlabel(), "ylabel": ax.get_ylabel(),
        })
    return out


# ---- inputs: NumPy arrays or pandas tables ---------------------------------------------------------


def _is_table(obj) -> bool:
    import pandas as pd

    return isinstance(obj, (pd.DataFrame, pd.Series))


def _cell_values(obj) -> list:
    """Every cell, flat and row-major (a DataFrame's flat index is row * ncols + col, as in tables.table_data)."""
    if _is_table(obj):
        return list(obj.to_numpy().reshape(-1))
    return list(np.asarray(obj).reshape(-1))


def _nudged(obj, j: int):
    """A copy with cell j moved enough to show which marks read it (text and dates are left alone)."""
    vals = _cell_values(obj)
    v = vals[j]
    if isinstance(v, (bool, np.bool_)):
        new = not v
    elif isinstance(v, (int, np.integer)):
        new = v + max(1, int(abs(v) // 3) + 1)
    elif isinstance(v, (float, np.floating)) and np.isfinite(v):
        new = v + 0.37 * (abs(v) + 1) + 0.5
    else:
        return None
    if _is_table(obj):
        out = obj.copy()
        if out.ndim == 1:
            out.iat[j] = new
        else:
            r, c = divmod(j, out.shape[1])
            col = out.columns[c]
            if isinstance(new, float) and out[col].dtype.kind in "iu":
                out[col] = out[col].astype(float)
            out.iat[r, c] = new
        return out
    out = np.array(obj, copy=True)
    out.reshape(-1)[j] = new
    return out


def _cell_float(obj, j: int) -> float:
    v = _cell_values(obj)[j]
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


# ---- the backend --------------------------------------------------------------------------------


class MplBackend(Backend):
    name = "mpl"
    label = "Matplotlib"
    code_prefix = "plt"
    array_ctor = "array"
    default_float = "float64"

    @property
    def version(self) -> str:
        import matplotlib

        return matplotlib.__version__

    def build_ops(self) -> list[OpSpec]:
        from .mpl_ops import OPS

        return list(OPS)

    def from_numpy(self, arr: np.ndarray) -> Any:
        return arr

    def to_numpy(self, value: Any) -> np.ndarray:
        return np.asarray(value)

    def seed(self, seed: int) -> None:
        np.random.seed(seed)

    def api_ref(self, op_name: str) -> tuple[Any, str]:
        spec = self.ops[op_name]
        qual = getattr(spec, "api", "") or f"matplotlib.axes.Axes.{op_name}"
        import importlib

        parts = qual.split(".")
        for cut in range(len(parts), 0, -1):  # longest importable module prefix, then attributes
            try:
                obj: Any = importlib.import_module(".".join(parts[:cut]))
            except ImportError:
                continue
            for attr in parts[cut:]:
                obj = getattr(obj, attr, None)
            return obj, qual
        return None, qual

    def docs_url(self, qualname: str) -> str | None:
        return f"https://matplotlib.org/stable/api/_as_gen/{qualname}.html"

    def code_header(self, spec: OpSpec, code: str) -> list[str]:
        return ["import matplotlib.pyplot as plt", "import numpy as np"]

    # --- running ----------------------------------------------------------------------------------

    def _build(self, spec: MplOp, arrays: list[np.ndarray], kwargs: dict):
        import matplotlib
        from matplotlib.figure import Figure

        with matplotlib.rc_context(RC):
            fig = Figure(figsize=spec.figsize, dpi=DPI, layout="constrained")
            try:
                spec.fn(fig, *arrays, **kwargs)
            except OpError:
                raise
            except Exception as e:  # matplotlib's own message is the useful part
                raise OpError(f"{type(e).__name__}: {e}") from e
        return fig

    def run(self, op_name: str, inputs: dict[str, dict], params: dict[str, Any], seed: int = 0) -> dict:
        import matplotlib

        spec = self.ops.get(op_name)
        if spec is None:
            raise OpError(f"Unknown op '{op_name}' for backend '{self.name}'")
        from ..tables import TableArg, table_data

        try:
            arrays = [arg.frame(inputs.get(arg.name, {})) if isinstance(arg, TableArg) else make_input(arg, inputs.get(arg.name, {}), seed + i)
                      for i, arg in enumerate(spec.inputs)]
        except OpError:
            raise
        try:
            kwargs = {p.name: p.coerce(params.get(p.name, p.default)) for p in spec.params}
        except (TypeError, ValueError) as e:
            raise OpError(f"Bad parameter: {e}") from e
        self.seed(seed)
        fig = self._build(spec, arrays, kwargs)
        marks = extract_marks(fig)
        if len(marks) > MAX_ELEMENTS:
            raise OpError(f"The figure has {len(marks)} marks; limit is {MAX_ELEMENTS}")

        figure = render_figure(fig, marks)

        edges, note = [], None
        n_cells = sum(len(_cell_values(a)) for a in arrays)
        if not arrays:
            note = "Op has no data inputs."
        elif n_cells > MAX_TRACE_CELLS:
            note = f"Tracing skipped (> {MAX_TRACE_CELLS} input cells)."
        elif spec.provenance is not None:
            prov = spec.provenance(marks, arrays, kwargs)
            edges = [["o0", m, f"i{i}", j] for m, srcs in sorted(prov.items()) for i, j in sorted(srcs)]
        else:
            edges = self._trace(spec, arrays, kwargs, seed, marks)

        values = np.array([_sig6(m.value) for m in marks], dtype=np.float64)
        out = TensorData.build("o0", "output", "fig", values, "float64")
        out.update({"kind": "figure", "figure": figure})
        tensors = [table_data(f"i{k}", "input", arg.name, a) if _is_table(a) else TensorData.build(f"i{k}", "input", arg.name, a, str(a.dtype))
                   for k, (arg, a) in enumerate(zip(spec.inputs, arrays))] + [out]
        return {
            "version": SCHEMA_VERSION,
            "backend": self.name,
            "op": spec.name,
            "code": render_code(spec, kwargs),
            "tensors": tensors,
            "edges": edges,
            "traceNote": note,
            "explain": self._explain_marks(spec, arrays, marks, edges),
        }

    def build_figure(self, op_name: str, inputs: dict, params: dict, seed: int = 0):
        """The op's figure, drawn exactly as run() draws it but not rendered (the Shorts re-render it)."""
        from ..tables import TableArg

        spec = self.ops[op_name]
        arrays = [arg.frame(inputs.get(arg.name, {})) if isinstance(arg, TableArg) else make_input(arg, inputs.get(arg.name, {}), seed + i)
                  for i, arg in enumerate(spec.inputs)]
        kwargs = {p.name: p.coerce(params.get(p.name, p.default)) for p in spec.params}
        self.seed(seed)
        return self._build(spec, arrays, kwargs)

    def _trace(self, spec: MplOp, arrays, kwargs, seed, marks: list[Mark]) -> list[list]:
        """Nudge each input cell; a mark depends on it if its data changes (or the marks change count)."""
        base = [m.sig for m in marks]
        found: set[tuple[int, int, int]] = set()
        for i, arr in enumerate(arrays):
            for j in range(len(_cell_values(arr))):
                moved = _nudged(arr, j)
                if moved is None:
                    continue
                probe = list(arrays)
                probe[i] = moved
                self.seed(seed)
                try:
                    new = [m.sig for m in extract_marks(self._build(spec, probe, kwargs))]
                except OpError:
                    continue
                if len(new) != len(base):
                    found |= {(m, i, j) for m in range(len(base))}
                    continue
                found |= {(m, i, j) for m, (b, n) in enumerate(zip(base, new)) if b != n}
        return [["o0", m, f"i{i}", j] for m, i, j in sorted(found)]

    def _explain_marks(self, spec: MplOp, arrays, marks: list[Mark], edges: list[list]) -> dict:
        srcs: dict[int, list[tuple[int, int]]] = {}
        for _, m, i, j in edges:
            srcs.setdefault(m, []).append((int(i[1:]), j))
        items = []
        for n, m in enumerate(marks):
            refs = [{"op": "ref", "v": _cell_float(arrays[i], j), "t": f"i{i}", "flat": j}
                    for i, j in sorted(srcs.get(n, []))]
            if not refs:
                items.append(None)
            elif len(refs) == 1 and spec.mark_fn in ("height", "colour", "value"):
                items.append({**refs[0], "v": _sig6(m.value)})
            else:
                items.append({"op": "call", "fn": spec.mark_fn, "v": _sig6(m.value), "args": refs})
        return {"rule": spec.rule, "items": {"o0": items}, "note": None}


def _num(d: dict) -> dict:
    """Plain JSON numbers (numpy floats don't serialize), rounded to 0.01 pt."""
    return {k: (round(float(v), 2) if isinstance(v, (float, np.floating)) else int(v) if isinstance(v, np.integer) else v)
            for k, v in d.items()}


def render_figure(fig, marks: list[Mark] | None = None, frame: bool = True) -> dict:
    """A figure as the wire format's `figure`: matplotlib's SVG, its marks with their boxes, the axes,
    the size (figsize × dpi = pixels) and, with frame=True, the axes-only SVG for the build-up animation
    (which hides the figure's artists: only for figures nobody draws on afterwards)."""
    import matplotlib

    marks = extract_marks(fig) if marks is None else marks
    with matplotlib.rc_context(RC):
        svg = _svg(fig)  # draws: layout and transforms are final from here on
        fig_h = fig.bbox.height
        k = 72 / fig.dpi
        mark_json = []
        for m in marks:
            mark_json.append({"kind": m.kind, "ax": m.ax, "group": m.group, "value": _sig6(m.value),
                              "box": _num(_box(m, fig_h, k)), "color": _color(m), **_num(m.data)})
        axes = _axes_info(fig)
        for mj in mark_json:  # outside its axes (set_xlim cut it off): matplotlib clips it, so it isn't drawn
            b, ab = mj["box"], axes[mj["ax"]]["box"] if mj["ax"] < len(axes) else None
            if ab and "cx" in b and not (ab["x"] - 1 <= b["cx"] <= ab["x"] + ab["w"] + 1 and ab["y"] - 1 <= b["cy"] <= ab["y"] + ab["h"] + 1):
                mj["clipped"] = True
        frame_svg = None
        if frame:
            for ax in fig.axes:  # the empty frame (axes, ticks, labels, no data)
                ax.set_xlim(ax.get_xlim())
                ax.set_ylim(ax.get_ylim())
                for art in [*ax.images, *ax.patches, *ax.collections, *ax.lines, *ax.texts]:
                    art.set_visible(False)
            frame_svg = _svg(fig)
    w, h = (round(float(v), 2) for v in fig.get_size_inches())
    dpi = float(fig.dpi)
    return {
        "svg": svg, "frame": frame_svg or svg,
        "width": w * 72, "height": h * 72,
        "figsize": [w, h], "dpi": round(dpi), "pixels": [round(w * dpi), round(h * dpi)],
        "grid": _grid(fig), "axes": axes, "marks": mark_json,
    }


def _grid(fig) -> list[int]:
    for ax in fig.axes:
        spec = ax.get_subplotspec()
        if spec is not None:
            gs = spec.get_gridspec()
            return [gs.nrows, gs.ncols]
    return [1, 1]


__all__ = ["MplBackend", "MplOp", "Param", "TensorArg", "extract_marks"]
