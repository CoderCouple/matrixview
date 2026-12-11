"""matplotlib scenes for render.py / reels.py: data cells become marks.

A matplotlib run's output is a figure (flowviz/backends/mpl_backend.py): matplotlib's drawing plus a mark
list with each mark's box in the figure's SVG (points, y down). The Short plays it as:

  1. the inputs (arrays as matrices, tables as tables) and matplotlib's own empty axes (the "frame");
  2. each mark built from the input cells it reads: copies of those cells fly into the mark's place and
     become it (a bar, a point, a cell, an outline) — slowly for the first few, then the rest together;
  3. matplotlib's real rendering fades in over the drawn marks, so the final picture is exactly matplotlib's.

matplotlib's drawing is shown as its own PNG (Manim's SVG loader drops embedded bitmaps, which is how
imshow's image comes out of matplotlib's SVG), at a resolution that stays sharp on a 1080 px wide Short.

The shape stage shows the data's shape → what gets drawn: marks, axes grid, figsize × dpi = pixels.
"""

from __future__ import annotations

import os
import re
import tempfile

import numpy as np
from manim import (
    DOWN,
    GOLD,
    GREY_B,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Arrow,
    Circle,
    FadeIn,
    FadeOut,
    GrowFromEdge,
    Group,
    ImageMobject,
    Indicate,
    LaggedStart,
    Rectangle,
    ReplacementTransform,
    Text,
    VGroup,
    VMobject,
)

from pandas_scenes import TABLE_COLORS, TableMob

FIG_BG = "#ffffff"
MONO = "Menlo"
WORDS = {"bar": ("bar", "bars"), "point": ("point", "points"), "vertex": ("vertex", "vertices"), "cell": ("cell", "cells"),
         "shape": ("shape", "shapes"), "area": ("area", "areas"), "text": ("label", "labels"), "wedge": ("wedge", "wedges"),
         "span": ("span", "spans"), "level": ("level", "levels"), "hexagon": ("hexagon", "hexagons"),
         "segment": ("segment", "segments"), "polygon": ("polygon", "polygons")}


def mark_summary(marks: list[dict]) -> str:
    counts: dict[str, int] = {}
    for m in marks:
        k = m.get("name") or m["kind"]
        counts[k] = counts.get(k, 0) + 1
    return ", ".join(f"{n} {WORDS.get(k, (k, k + 's'))[n != 1]}" for k, n in counts.items())


def _png_file(fig, hide_data: bool, dpi: int = 300) -> str:
    """matplotlib's own rendering of `fig` (axes only when hide_data), as a PNG in a temp file."""
    if hide_data:
        for ax in fig.axes:
            ax.set_xlim(ax.get_xlim())
            ax.set_ylim(ax.get_ylim())
            for art in [*ax.images, *ax.patches, *ax.collections, *ax.lines, *ax.texts]:
                art.set_visible(False)
            if ax.get_legend() is not None:  # a legend describes the lines: it arrives with them
                ax.get_legend().set_visible(False)
    fd, path = tempfile.mkstemp(suffix=".png", prefix="mv-fig-")
    os.close(fd)
    fig.savefig(path, format="png", dpi=dpi, facecolor=FIG_BG)  # no bbox_inches: pixels map 1:1 onto the marks' boxes
    return path


def _polys(d: str) -> list[np.ndarray]:
    """Path data 'M x y L x y ... Z M ...' → polygons (points, y down)."""
    out = []
    for part in re.split(r"(?=M )", d.strip()):
        nums = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", part)]
        if len(nums) >= 4:
            out.append(np.array(nums).reshape(-1, 2))
    return out


def _clip(poly: np.ndarray, x0: float, y0: float, x1: float, y1: float) -> np.ndarray:
    """Sutherland–Hodgman: the part of polygon `poly` inside the box [x0, x1] × [y0, y1] (matplotlib clips
    every mark to its axes; the Short's drawn copies must match)."""
    def side(pts, inside, cut):
        out = []
        for i in range(len(pts)):
            a, b = pts[i - 1], pts[i]
            if inside(b):
                if not inside(a):
                    out.append(cut(a, b))
                out.append(b)
            elif inside(a):
                out.append(cut(a, b))
        return out

    def at_x(x):
        return lambda a, b: np.array([x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])])

    def at_y(y):
        return lambda a, b: np.array([a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y])

    pts = list(poly)
    for inside, cut in ((lambda p: p[0] >= x0, at_x(x0)), (lambda p: p[0] <= x1, at_x(x1)),
                        (lambda p: p[1] >= y0, at_y(y0)), (lambda p: p[1] <= y1, at_y(y1))):
        pts = side(pts, inside, cut) if pts else pts
    return np.array(pts)


class FigureMob(Group):
    """matplotlib's drawing as a Manim mobject, with a mapping from SVG points to scene coordinates."""

    def __init__(self, fig_json: dict, png_path: str, width: float):
        super().__init__()
        self.json = fig_json
        bg = Rectangle(width=width, height=width * fig_json["height"] / fig_json["width"]).set_fill(FIG_BG, 1).set_stroke(GREY_B, 1)
        self.img = ImageMobject(png_path)
        self.img.scale_to_fit_width(width).move_to(bg)
        self.bg = bg
        self.add(bg, self.img)
        self.k = width / fig_json["width"]

    def at(self, x: float, y: float) -> np.ndarray:
        """Scene point for SVG point (x, y)."""
        return np.array([self.bg.get_left()[0] + x * self.k, self.bg.get_top()[1] - y * self.k, 0.0])

    def mark_mob(self, m: dict):
        """A Manim shape for one mark, in its colour, where matplotlib drew it (None for labels)."""
        b, color = m["box"], m["color"]
        if m["kind"] == "text" or m.get("clipped"):
            return None
        axes = self.json["axes"]
        ab = axes[m["ax"]]["box"] if isinstance(m.get("ax"), int) and m["ax"] < len(axes) else None
        lim = (ab["x"], ab["y"], ab["x"] + ab["w"], ab["y"] + ab["h"]) if ab else None
        if "w" in b:
            x0, y0, x1, y1 = b["x"], b["y"], b["x"] + b["w"], b["y"] + b["h"]
            if lim:
                x0, y0, x1, y1 = max(x0, lim[0]), max(y0, lim[1]), min(x1, lim[2]), min(y1, lim[3])
                if x1 <= x0 or y1 <= y0:
                    return None
            r = Rectangle(width=max((x1 - x0) * self.k, 0.02), height=max((y1 - y0) * self.k, 0.02))
            r.set_fill(color, 1).set_stroke(width=0)
            return r.move_to(self.at((x0 + x1) / 2, (y0 + y1) / 2))
        if "cx" in b:
            c = Circle(radius=max(b["r"] * self.k, 0.035)).set_fill(color, 1).set_stroke(width=0)
            return c.move_to(self.at(b["cx"], b["cy"]))
        polys = _polys(b["d"])
        if not polys:
            return None
        fill = m["kind"] in ("area", "shape") and (m.get("name") != "segment")
        if fill and lim:
            polys = [c for c in (_clip(p, *lim) for p in polys) if len(c) >= 3]
            if not polys:
                return None
        group = VGroup()
        for poly in polys:
            v = VMobject().set_points_as_corners([self.at(x, y) for x, y in poly] + ([self.at(*poly[0])] if fill else []))
            if fill:
                v.set_fill(color, 0.85).set_stroke(color, 1.5)
            else:
                v.set_stroke(color, 3)
            group.add(v)
        return group


class MplScenes:
    """Mixed into render.OpVideo (and so reels.ReelVideo)."""

    def mpl_setup(self):
        from flowviz.backends import get_backends
        from render import load_setup

        backend = get_backends()["mpl"]
        inputs, params, _, _ = load_setup(self.name, "mpl")
        self.mpl_fig_json = self.out["figure"]
        self.mpl_frame_png = _png_file(backend.build_figure(self.name, inputs, params), hide_data=True)
        self.mpl_full_png = _png_file(backend.build_figure(self.name, inputs, params), hide_data=False)

    def mpl_inputs(self) -> list:
        mobs = []
        for i, t in enumerate(self.inputs):
            if t["kind"] in ("table", "series"):
                m = TableMob(t, TABLE_COLORS[i % 3])
            else:
                import render as R

                m = R.TensorMatrix(t, self.colors[t["id"]])
            self.mats[t["id"]] = m
            mobs.append(m)
        return mobs

    def mpl_source(self, tid: str, flat: int):
        m = self.mats[tid]
        if isinstance(m, TableMob):
            return m.cells[flat][1]
        return m.entry(flat)

    def mpl_band(self) -> tuple[float, float, float]:
        if hasattr(self, "pd_band"):
            return self.pd_band()
        return 13.2, 5.2, -0.4

    def body_mpl(self):
        self.mpl_setup()
        fig = self.mpl_fig_json
        marks = fig["marks"]
        w, h, cy = self.mpl_band()
        ins = self.mpl_inputs()
        frame = FigureMob(fig, self.mpl_frame_png, width=min(w, 9.0))
        row = VGroup(*ins).arrange(RIGHT, buff=0.7) if ins else VGroup()
        if ins and row.width > w:  # several inputs: shrink their row, not the figure
            row.scale_to_fit_width(w)
        if ins and row.height > 0.42 * h:  # tall tables / matrices: keep most of the band for the figure
            row.scale_to_fit_height(0.42 * h)
        stack = Group(*([row] if ins else []), frame).arrange(DOWN, buff=0.7)
        stack.scale(min(1.6, w / stack.width, h / stack.height)).move_to([0, cy, 0])
        # re-anchor the frame's point mapping after scaling
        frame.k = frame.bg.width / fig["width"]
        self.play(LaggedStart(*[FadeIn(m, shift=0.2 * DOWN) for m in [*ins, frame]], lag_ratio=0.3), run_time=1.4)
        self.caption(r"Each value becomes a mark.", wait=0.2)

        sources: dict[int, list[tuple[str, int]]] = {}
        for _, mk, i, j in self.result["edges"]:
            sources.setdefault(mk, []).append((i, j))
        drawn = VGroup()
        order = [n for n, m in enumerate(marks) if frame.mark_mob(m) is not None]
        slow = order[:3]
        for n in slow:
            target = frame.mark_mob(marks[n])
            srcs = [self.mpl_source(i, j) for i, j in sources.get(n, [])[:6]]
            if srcs:
                self.play(*[Indicate(s, color=GOLD, scale_factor=1.3) for s in srcs], run_time=0.6)
                self.play(ReplacementTransform(VGroup(*[s.copy() for s in srcs]), target), run_time=1.0)
            else:
                self.play(FadeIn(target, scale=1.2), run_time=0.7)
            drawn.add(target)
            self.wait(0.3)
        rest = [frame.mark_mob(marks[n]) for n in order[3:]]
        if rest:
            grow = [GrowFromEdge(m, DOWN) if marks[n]["kind"] == "bar" else FadeIn(m, scale=1.4) for m, n in zip(rest, order[3:])]
            self.play(LaggedStart(*grow, lag_ratio=min(0.15, 3.0 / max(len(rest), 1))), run_time=min(3.0, 0.8 + 0.1 * len(rest)))
            drawn.add(*rest)
        self.wait(0.4)
        # matplotlib's own picture takes over (ticks, labels, legends and all)
        full = FigureMob(fig, self.mpl_full_png, width=frame.bg.width).move_to(frame)
        self.caption(r"And this is exactly what matplotlib draws.", wait=0.2)
        self.play(FadeIn(full), FadeOut(drawn), FadeOut(frame), run_time=1.0)
        self.wait(1.0)

    def mpl_shape_stage(self):
        """Data shape → what gets drawn: the inputs' shapes, an arrow with the call, the figure sketch with
        its mark count, axes grid and pixel size."""
        fig = self.mpl_fig_json if hasattr(self, "mpl_fig_json") else self.out["figure"]
        if not hasattr(self, "mpl_frame_png"):
            self.mpl_setup()
        w, h, cy = self.mpl_band()
        shapes = VGroup()
        for t in self.inputs:
            dims = "(" + ", ".join(str(d) for d in t["shape"]) + ("," if len(t["shape"]) == 1 else "") + ")"
            label = VGroup(Text(t["name"], font=MONO, font_size=40, color=WHITE),
                           Text(dims, font=MONO, font_size=40, color=GOLD)).arrange(RIGHT, buff=0.25)
            shapes.add(label)
        shapes.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        arrow = Arrow(UP, DOWN, color=GREY_B, buff=0, stroke_width=6).scale(0.7)
        figmob = FigureMob(fig, self.mpl_full_png, width=6.0)
        rows, cols = fig["grid"]
        facts = VGroup(
            Text(mark_summary(fig["marks"]), font=MONO, font_size=40, color=GOLD),
            Text(f"{rows} × {cols} axes · {fig['pixels'][0]} × {fig['pixels'][1]} px", font=MONO, font_size=32, color=GREY_B),
            Text(f"figsize {fig['figsize'][0]} × {fig['figsize'][1]} in × {fig['dpi']} dpi", font=MONO, font_size=28, color=GREY_B),
        ).arrange(DOWN, buff=0.18)
        card = Group(*([shapes, arrow] if len(shapes) else []), figmob, facts).arrange(DOWN, buff=0.4)
        card.scale(min(1.6, w / card.width, h / card.height)).move_to([0, cy, 0])
        if len(shapes):
            self.play(FadeIn(shapes, shift=0.2 * DOWN), run_time=0.7)
            self.play(FadeIn(arrow), run_time=0.4)
        self.play(FadeIn(figmob), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(f, shift=0.2 * UP) for f in facts], lag_ratio=0.3), run_time=1.0)
        self.play(Indicate(facts[0], color=GOLD, scale_factor=1.15), run_time=0.8)
        self.wait(1.0)
