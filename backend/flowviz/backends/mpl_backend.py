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


def _hex(rgba) -> str:
    r, g, b = (int(round(255 * float(c))) for c in rgba[:3])
    return f"#{r:02x}{g:02x}{b:02x}"


def _round(*vals) -> tuple:
    return tuple(round(float(v), 9) for v in vals)


def extract_marks(fig) -> list[Mark]:
    """Every data mark of the figure, axes by axes: images, then patches, collections, lines."""
    from matplotlib.collections import PathCollection
    from matplotlib.patches import Rectangle

    marks: list[Mark] = []
    group = 0
    for a, ax in enumerate(fig.axes):
        for im in ax.images:
            arr = np.asarray(im.get_array())
            rows, cols = arr.shape[:2]
            for r in range(rows):
                for c in range(cols):
                    v = float(arr[r, c])
                    marks.append(Mark("cell", a, group, v, _round(v), im, r * cols + c, {"row": r, "col": c}))
            group += 1
        for p in ax.patches:
            if isinstance(p, Rectangle):
                x, y, w, h = p.get_x(), p.get_y(), p.get_width(), p.get_height()
                marks.append(Mark("bar", a, group, float(h), _round(x, y, w, h), p, 0, {"x": x, "y": y, "w": w, "h": h}))
        group += 1
        for col in ax.collections:
            if isinstance(col, PathCollection):
                offs = np.asarray(col.get_offsets())
                sizes = col.get_sizes()
                for k, (x, y) in enumerate(offs):
                    s = sizes[k % len(sizes)] if len(sizes) else 0
                    marks.append(Mark("point", a, group, float(y), _round(x, y, s), col, k, {"x": float(x), "y": float(y)}))
                group += 1
        for ln in ax.lines:
            xy = np.asarray(ln.get_xydata())
            for k, (x, y) in enumerate(xy):
                marks.append(Mark("vertex", a, group, float(y), _round(x, y), ln, k, {"x": float(x), "y": float(y)}))
            group += 1
    return marks


def _box(m: Mark, fig_h: float) -> dict:
    """The mark's place in the SVG (points, y down): a rect {x, y, w, h} or a centre {cx, cy, r}."""
    def pt(xp, yp):
        return xp * PT, (fig_h - yp) * PT

    if m.kind == "bar":
        bb = m.artist.get_window_extent()
        x0, y1 = pt(bb.x0, bb.y0)
        x1, y0 = pt(bb.x1, bb.y1)
        return {"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0}
    if m.kind == "cell":
        im = m.artist
        left, right, bottom, top = im.get_extent()
        rows, cols = np.asarray(im.get_array()).shape[:2]
        r, c = m.data["row"], m.data["col"]
        w, h = (right - left) / cols, (bottom - top) / rows
        corners = im.axes.transData.transform([(left + c * w, top + r * h), (left + (c + 1) * w, top + (r + 1) * h)])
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
    a = m.artist
    try:
        if m.kind == "cell":
            arr = np.asarray(a.get_array())
            return _hex(a.cmap(a.norm(arr[m.data["row"], m.data["col"]])))
        if m.kind == "bar":
            return _hex(a.get_facecolor())
        if m.kind == "point":
            fc = a.get_facecolors()
            return _hex(fc[m.index % len(fc)]) if len(fc) else "#1f77b4"
        return _hex(__import__("matplotlib.colors", fromlist=["to_rgba"]).to_rgba(a.get_color()))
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
        arrays = [make_input(arg, inputs.get(arg.name, {}), seed + i) for i, arg in enumerate(spec.inputs)]
        try:
            kwargs = {p.name: p.coerce(params.get(p.name, p.default)) for p in spec.params}
        except (TypeError, ValueError) as e:
            raise OpError(f"Bad parameter: {e}") from e
        self.seed(seed)
        fig = self._build(spec, arrays, kwargs)
        marks = extract_marks(fig)
        if len(marks) > MAX_ELEMENTS:
            raise OpError(f"The figure has {len(marks)} marks; limit is {MAX_ELEMENTS}")

        with matplotlib.rc_context(RC):
            svg = _svg(fig)  # draws: layout and transforms are final from here on
            fig_h = fig.bbox.height
            mark_json = []
            for n, m in enumerate(marks):
                mark_json.append({"kind": m.kind, "ax": m.ax, "group": m.group, "value": float(m.value),
                                  "box": _num(_box(m, fig_h)), "color": _color(m), **_num(m.data)})
            axes = _axes_info(fig)
            for ax in fig.axes:  # the empty frame (axes, ticks, labels, no data) for the build-up animation
                ax.set_xlim(ax.get_xlim())
                ax.set_ylim(ax.get_ylim())
                for art in [*ax.images, *ax.patches, *ax.collections, *ax.lines]:
                    art.set_visible(False)
            frame = _svg(fig)

        edges, note = [], None
        n_cells = sum(a.size for a in arrays)
        if not arrays:
            note = "Op has no data inputs."
        elif n_cells > MAX_TRACE_CELLS:
            note = f"Tracing skipped (> {MAX_TRACE_CELLS} input cells)."
        elif spec.provenance is not None:
            prov = spec.provenance(marks, arrays, kwargs)
            edges = [["o0", m, f"i{i}", j] for m, srcs in sorted(prov.items()) for i, j in sorted(srcs)]
        else:
            edges = self._trace(spec, arrays, kwargs, seed, marks)

        values = np.array([m.value for m in marks], dtype=np.float64)
        out = TensorData.build("o0", "output", "fig", values, "float64")
        w, h = spec.figsize
        out.update({
            "kind": "figure",
            "figure": {
                "svg": svg, "frame": frame,
                "width": w * 72, "height": h * 72,
                "figsize": [w, h], "dpi": DPI, "pixels": [round(w * DPI), round(h * DPI)],
                "grid": _grid(fig), "axes": axes, "marks": mark_json,
            },
        })
        tensors = [TensorData.build(f"i{k}", "input", arg.name, a, str(a.dtype))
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

    def _trace(self, spec: MplOp, arrays, kwargs, seed, marks: list[Mark]) -> list[list]:
        """Nudge each input cell; a mark depends on it if its data changes (or the marks change count)."""
        base = [m.sig for m in marks]
        found: set[tuple[int, int, int]] = set()
        for i, arr in enumerate(arrays):
            flat = arr.reshape(-1)
            for j in range(flat.size):
                v = flat[j]
                probe = [a.copy() for a in arrays]
                if arr.dtype == np.bool_:
                    probe[i].reshape(-1)[j] = not v
                elif np.issubdtype(arr.dtype, np.integer):
                    probe[i].reshape(-1)[j] = v + max(1, int(abs(v) // 3) + 1)
                else:
                    probe[i].reshape(-1)[j] = v + 0.37 * (abs(v) + 1) + 0.5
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
            refs = [{"op": "ref", "v": float(arrays[i].reshape(-1)[j]), "t": f"i{i}", "flat": j}
                    for i, j in sorted(srcs.get(n, []))]
            if not refs:
                items.append(None)
            elif len(refs) == 1 and spec.mark_fn in ("height", "colour", "value"):
                items.append({**refs[0], "v": m.value})
            else:
                items.append({"op": "call", "fn": spec.mark_fn, "v": m.value, "args": refs})
        return {"rule": spec.rule, "items": {"o0": items}, "note": None}


def _num(d: dict) -> dict:
    """Plain JSON numbers (numpy floats don't serialize), rounded to 0.01 pt."""
    return {k: (round(float(v), 2) if isinstance(v, (float, np.floating)) else int(v) if isinstance(v, np.integer) else v)
            for k, v in d.items()}


def _grid(fig) -> list[int]:
    for ax in fig.axes:
        spec = ax.get_subplotspec()
        if spec is not None:
            gs = spec.get_gridspec()
            return [gs.nrows, gs.ncols]
    return [1, 1]


__all__ = ["MplBackend", "MplOp", "Param", "TensorArg", "extract_marks"]
