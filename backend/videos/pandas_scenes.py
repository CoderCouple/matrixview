"""pandas scenes for render.py / reels.py: tables instead of matrices.

A pandas run is the same RunResult as a tensor run, but its tensors are tables (column names,
dtypes, index labels, text/date/missing cells). `TableMob` draws one the way the app's TableView
does, and `PandasScenes` (mixed into render.OpVideo) animates an op by its *family* — what the op
does to rows and cells — reading provenance from `explain.items` (each output cell's refs to the
input cells it came from), so every op in a family plays the same scene with its own data.

Families: group (groupby → buckets → one row each), pivot (cells gather into a key × key grid),
join (keys matched by lines, rows glued), move (cells fly to their new place: melt, stack, ...),
filter (a True/False mask, kept rows close up), rows (rows travel to new positions: sort, head, ...),
cells (cells change in place: fillna, replace, ...), window (a window slides down a column).
Anything else plays `move`, which is right for every op whose cells come from input cells.
"""

from __future__ import annotations

import re
from functools import cache

import numpy as np
from manim import (
    there_and_back,
    BLUE,
    BOLD,
    DOWN,
    GOLD,
    GREEN,
    GREY_A,
    GREY_B,
    GREY_D,
    LEFT,
    ORIGIN,
    RED,
    RIGHT,
    UP,
    WHITE,
    YELLOW,
    AnimationGroup,
    Arrow,
    Group,
    Create,
    FadeIn,
    FadeOut,
    Indicate,
    LaggedStart,
    Line,
    Rectangle,
    ReplacementTransform,
    SurroundingRectangle,
    Text,
    TransformFromCopy,
    VGroup,
)

from flowviz.exprtext import to_text

MONO = "Menlo"
SANS = "Helvetica Neue"
ROWS_COLOR = "#fb923c"  # the app's axis colours: rows (axis 0) rust, columns (axis 1) teal
COLS_COLOR = "#2dd4bf"
TABLE_COLORS = [BLUE, GREEN, "#c084fc"]
OUT_COLOR = YELLOW
GROUP_COLORS = ["#60a5fa", "#34d399", "#f472b6", "#fbbf24", "#a78bfa", "#f87171"]
PASTEL = ["#9db8f5", "#9fd8b4", "#c9b2f5"]  # the shape card's input cells (as the app's ShapeDiagram)
PASTEL_OUT = "#e8bf96"
MISSING_COLOR = "#f87171"
KEEP, DROP = "#4ade80", "#f87171"
CELL_H = 0.46
FONT = 20

# landscape stage: between the rule and the caption
STAGE_W, STAGE_H, STAGE_Y = 13.2, 5.15, -0.4

FAMILY = {
    # rows sort into buckets by key, each bucket collapses into one row
    "groupby_agg": "group", "groupby_size": "group", "value_counts": "group", "resample": "group",
    # values gather into a (row key x column key) grid
    "pivot_table": "pivot", "crosstab": "pivot", "pivot": "pivot",
    # keys matched across two tables, matching rows glued
    "merge": "join", "join": "join", "merge_left_right_on": "join",
    # a True/False mask picks rows
    "filter_rows": "filter", "query": "filter", "isin": "filter",
    # whole rows reordered or picked
    "sort_values": "rows", "sort_index": "rows", "head": "rows", "tail": "rows", "sample": "rows",
    "nlargest": "rows", "nsmallest": "rows", "drop_rows": "rows", "drop_duplicates": "rows", "dropna": "rows",
    # a block of rows x columns picked
    "loc": "select", "iloc": "select", "at": "select", "select_columns": "select", "drop_columns": "select",
    # cells changed in place (same shape)
    "fillna": "cells", "ffill": "cells", "interpolate": "cells", "replace": "cells", "clip": "cells",
    "round": "cells", "where": "cells", "mask": "cells", "str_upper": "cells", "str_contains": "cells",
    "dt_day_name": "cells", "astype": "cells", "isna": "cells", "notna": "cells", "between": "cells",
    "map": "cells", "cut": "cells", "rank": "cells",
    # many cells collapse into one value each
    "sum": "reduce", "mean": "reduce", "median": "reduce", "count": "reduce", "agg": "reduce",
    "describe": "reduce", "nunique": "reduce", "dtypes": "reduce", "corr": "reduce", "apply": "reduce",
    "duplicated": "reduce", "groupby_multi": "reduce", "groupby_transform": "reduce",
    # a window slides down a column
    "rolling_mean": "window", "expanding_sum": "window", "cumsum": "window", "cummax": "window",
    "diff": "window", "shift": "window", "pct_change": "window",
    # no input table: built from Python values
    "from_dict": "create", "Series": "create",
    # everything else: cells fly to their new places (melt, stack, concat, transpose, ...)
}

SHAPE_NOTE = {
    "group": "one row per group",
    "pivot": "row keys × column keys",
    "join": "one row per matching pair",
    "move": "the same cells, a new layout",
    "filter": "fewer rows, same columns",
    "rows": "rows reordered or picked; labels travel with them",
    "select": "only the picked rows and columns",
    "cells": "same shape, cells changed in place",
    "reduce": "many cells collapse into one value each",
    "window": "same shape, one result per row",
    "create": "built from plain Python values",
}


# ---- cell text --------------------------------------------------------------------------------------


def ncols(t: dict) -> int:
    if t["kind"] == "series" or not t.get("columns"):
        return 1
    return len(t["columns"])


def nrows(t: dict) -> int:
    return t["shape"][0] if t["shape"] else 1


def is_missing(t: dict, flat: int) -> bool:
    return str(flat) in t["special"] or t["data"][flat] is None


def short(s: str, n: int = 12) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


def cell_texts(t: dict) -> list[str]:
    """Each cell as pandas prints it: floats with at least one decimal (per column), dates without midnight."""
    nc = ncols(t)
    cols = t.get("columns") or [{"name": None, "dtype": t["dtype"]}]
    decimals = []
    for c in range(nc):
        vals = [t["data"][f] for f in range(c, t["size"], nc)
                if isinstance(t["data"][f], float) and not is_missing(t, f)]
        is_float = str(cols[c % len(cols)]["dtype"]).startswith("float") or any(not float(v).is_integer() for v in vals)
        need = max([len(repr(v).split(".")[1]) if "." in repr(v) and "e" not in repr(v) else 0 for v in vals], default=0)
        decimals.append(max(1, min(2, need)) if is_float else 0)
    out = []
    for f in range(t["size"]):
        v = t["data"][f]
        if is_missing(t, f):
            dt = str(cols[f % nc % len(cols)]["dtype"])
            out.append("NaT" if dt.startswith("datetime") else ("None" if t["special"].get(str(f)) == "none" else "NaN"))
        elif isinstance(v, bool):
            out.append("True" if v else "False")
        elif isinstance(v, float):
            out.append(f"{v:.{decimals[f % nc]}f}")
        elif isinstance(v, int):
            out.append(str(v))
        else:
            out.append(short(str(v).removesuffix(" 00:00:00")))
    return out


def value_text(v) -> str:
    if isinstance(v, bool):
        return "True" if v else "False"
    if isinstance(v, float):
        return f"{v:.2f}".rstrip("0").rstrip(".") if not v.is_integer() else f"{v:.1f}"
    return str(v).removesuffix(" 00:00:00")


@cache
def char_w(font: float) -> float:
    return Text("0" * 20, font=MONO, font_size=font).width / 20


def mono(s: str, font: float = FONT, color=GREY_A, weight=None, slant=None) -> Text:
    kw = {"weight": weight} if weight else {}
    if slant:
        kw["slant"] = slant
    return Text(s if s else " ", font=MONO, font_size=font, color=color, **kw)


# ---- the table --------------------------------------------------------------------------------------


class TableMob(VGroup):
    """One DataFrame / Series: index labels down the left, bold column names on top, a cell grid,
    the table's name above and its shape ("6 rows × 5 cols", in the axis colours) below.

    .cells[flat] = VGroup(rect, text) · .headers[c] · .index_cells[r] · .row(r) · .col(c)
    With placeholder=True the cell texts start invisible (the scene fills them in)."""

    def __init__(self, t: dict, color, *, name: str | None = None, placeholder: bool = False,
                 cell_h: float = CELL_H, font: float = FONT, show_shape: bool = True):
        super().__init__()
        self.t, self.color = t, color
        nc, nr = ncols(t), nrows(t)
        self.nc, self.nr = nc, nr
        texts = cell_texts(t)
        cols = t.get("columns") or [{"name": None}]
        heads = [short(str(c["name"])) if c["name"] is not None else "" for c in cols][:nc]
        heads += [""] * (nc - len(heads))
        idx = t.get("index") or {"labels": list(range(nr)), "name": None}
        labels = [short(str(v).removesuffix(" 00:00:00"), 11) for v in idx["labels"]]
        if t["kind"] == "scalar":  # a plain value has no row label
            labels = [""] * nr
        idx_name = short(str(idx["name"])) if idx.get("name") is not None else ""
        cw = char_w(font)
        pad = 0.32
        widths = []
        for c in range(nc):
            longest = max([len(heads[c])] + [len(texts[r * nc + c]) for r in range(nr)])
            widths.append(max(0.62, longest * cw + pad))
        iw = max(0.5, max([len(s) for s in labels] + [len(idx_name)], default=1) * cw + pad)
        xs = [iw]
        for w in widths[:-1]:
            xs.append(xs[-1] + w)
        self.widths, self.index_w = widths, iw

        def box(w, x, y, fill=None, opacity=0.0):
            r = Rectangle(width=w, height=cell_h).set_stroke(GREY_D, 1.2).move_to([x + w / 2, y, 0])
            return r.set_fill(fill or color, opacity)

        self.index_head = VGroup(box(iw, 0, 0), mono(idx_name, font * 0.9, GREY_B, slant="ITALIC"))
        self.index_head[1].move_to(self.index_head[0])
        self.headers = VGroup()
        for c in range(nc):
            b = box(widths[c], xs[c], 0)
            txt = mono(heads[c], font, color, weight=BOLD)
            self.headers.add(VGroup(b, txt.move_to(b)))
        self.index_cells = VGroup()
        self.cells = VGroup()
        for r in range(nr):
            y = -(r + 1) * cell_h
            b = box(iw, 0, y)
            self.index_cells.add(VGroup(b, mono(labels[r], font * 0.95, GREY_B).move_to(b)))
            for c in range(nc):
                f = r * nc + c
                miss = is_missing(t, f)
                b = box(widths[c], xs[c], y, opacity=0.0 if miss else 0.10)
                txt = mono(texts[f], font, MISSING_COLOR if miss else GREY_A, slant="ITALIC" if miss else None)
                if txt.width > widths[c] - 0.1:
                    txt.scale_to_fit_width(widths[c] - 0.1)
                txt.move_to(b)
                if placeholder:
                    txt.set_opacity(0)
                self.cells.add(VGroup(b, txt))
        rule_y = -cell_h / 2
        total_w = iw + sum(widths)
        self.lines = VGroup(
            Line([0, rule_y, 0], [total_w, rule_y, 0], color=GREY_B, stroke_width=2.5),
            Line([iw, cell_h / 2, 0], [iw, -(nr + 0.5) * cell_h, 0], color=GREY_B, stroke_width=2.5),
        )
        self.grid = VGroup(self.index_head, self.headers, self.index_cells, self.cells, self.lines)
        self.add(self.grid)
        self.title = mono(name if name is not None else ("out" if t["role"] == "output" else t["name"]), font * 1.25,
                          color, weight=BOLD).next_to(self.grid, UP, buff=0.18).align_to(self.grid, LEFT)
        self.add(self.title)
        self.shape_mob = VGroup()
        if show_shape:
            self.shape_mob = shape_words(t, font * 1.05).next_to(self.grid, DOWN, buff=0.18).align_to(self.grid, LEFT)
            self.add(self.shape_mob)
        self.shape_label = self.shape_mob
        self.move_to(ORIGIN)

    def cell(self, r: int, c: int):
        return self.cells[r * self.nc + c]

    def row(self, r: int) -> VGroup:
        return VGroup(self.index_cells[r], *[self.cells[r * self.nc + c] for c in range(self.nc)])

    def col(self, c: int) -> VGroup:
        return VGroup(*[self.cells[r * self.nc + c] for r in range(self.nr)])

    def text(self, flat: int):
        return self.cells[flat][1]

    def column_index(self, name) -> int | None:
        names = [c["name"] for c in (self.t.get("columns") or [])]
        return names.index(name) if name in names else None


def shape_words(t: dict, font: float) -> VGroup:
    """"6 rows × 5 cols" (a Series: "3 rows"; a scalar: "one value"), rows in rust and columns in teal."""
    if t["kind"] == "scalar":
        return VGroup(mono("one value", font, GOLD))
    parts = [mono(f"{nrows(t)} row" + ("s" if nrows(t) != 1 else ""), font, ROWS_COLOR)]
    if t["kind"] != "series":
        parts += [mono("×", font, GREY_B), mono(f"{ncols(t)} col" + ("s" if ncols(t) != 1 else ""), font, COLS_COLOR)]
    return VGroup(*parts).arrange(RIGHT, buff=0.14)


def rects(*groups) -> VGroup:
    """The background rectangles of table cells (tinting a whole cell would tint its text too)."""
    out = VGroup()
    for g in groups:
        for cell in (g if isinstance(g, (list, VGroup)) and len(g) and isinstance(g[0], VGroup) else [g]):
            out.add(cell[0])
    return out


def api_name(op: str) -> str:
    """How the op is written in code: pandas.DataFrame.groupby -> df.groupby, pandas.merge -> pd.merge."""
    from flowviz.backends import get_backends

    if op == "filter_rows":
        return "df[mask]"
    qual = get_backends()["pandas"].api_ref(op)[1]
    for long, short_ in (("pandas.DataFrame.", "df."), ("pandas.Series.", "s."), ("pandas.core.groupby.DataFrameGroupBy.", "df.groupby(...)."), ("pandas.core.groupby.SeriesGroupBy.", "df.groupby(...)[col]."),
                         ("pandas.", "pd.")):
        if qual.startswith(long):
            return short_ + qual[len(long):]
    return qual


# ---- provenance -------------------------------------------------------------------------------------


def refs(node) -> list[dict]:
    """Every `ref` leaf of an explanation tree (in reading order)."""
    if not node:
        return []
    if node.get("op") == "ref":
        return [node]
    return [r for a in node.get("args") or [] for r in refs(a)]


# ---- the scenes ------------------------------------------------------------------------------------


class PandasScenes:
    """Mixed into render.OpVideo. Uses the scene's self.play / self.caption / self.result / self.kw."""

    portrait = False  # reels.ReelVideo sets True: stack tables vertically

    # -- helpers ------------------------------------------------------------------------------------

    @property
    def family(self) -> str:
        return FAMILY.get(self.name, "move")

    def pd_items(self) -> list:
        return (self.result["explain"]["items"] or {}).get("o0") or [None] * self.out["size"]

    def pd_tables(self, placeholder_out: bool = True) -> tuple[list[TableMob], TableMob]:
        ins = [TableMob(t, TABLE_COLORS[i % 3]) for i, t in enumerate(self.inputs)]
        out = TableMob(self.out, OUT_COLOR, placeholder=placeholder_out)
        self.pd = {t["id"]: m for t, m in zip(self.inputs, ins)} | {"o0": out}
        return ins, out

    def pd_band(self) -> tuple[float, float, float]:
        """(width, height, centre y) of the stage."""
        if self.portrait:
            return STAGE_W, 13.0, 0.3
        return STAGE_W, STAGE_H, STAGE_Y

    def pd_fit(self, group, extra_h: float = 0.0, max_scale: float | None = None):
        w, h, y = self.pd_band()
        max_scale = max_scale or (2.6 if self.portrait else 1.25)
        k = min(max_scale, w / group.width, (h - extra_h) / group.height)
        group.scale(k).move_to([0, y + extra_h / 2, 0])
        return k

    def pd_arrange(self, first: list, second: list | None = None, extra_h: float = 0.0):
        """Landscape: everything in one row (or `first` above `second`); portrait: everything stacked."""
        w, h, _ = self.pd_band()
        if self.portrait and second:  # stacked, or `first` side by side above `second`: whichever is bigger
            k = lambda m: min(w / m.width, (h - extra_h) / m.height)  # noqa: E731
            stacked = VGroup(*first, *second).copy().arrange(DOWN, buff=0.7)
            rows = VGroup(VGroup(*first).copy().arrange(RIGHT, buff=0.6, aligned_edge=UP),
                          VGroup(*second).copy().arrange(RIGHT, buff=0.6, aligned_edge=UP)).arrange(DOWN, buff=0.7)
            if k(stacked) >= k(rows):
                g = VGroup(*first, *second).arrange(DOWN, buff=0.7)
            else:
                g = VGroup(VGroup(*first).arrange(RIGHT, buff=0.6, aligned_edge=UP),
                           VGroup(*second).arrange(RIGHT, buff=0.6, aligned_edge=UP)).arrange(DOWN, buff=0.7)
        elif self.portrait:
            g = VGroup(*first).arrange(DOWN, buff=0.7)
        elif len(first) >= 2:  # one row, or the inputs above the last table, whichever is bigger
            k = lambda m: min(w / m.width, (h - extra_h) / m.height)  # noqa: E731
            one = VGroup(*first).copy().arrange(RIGHT, buff=0.9, aligned_edge=UP)
            two = VGroup(VGroup(*first[:-1]).copy().arrange(RIGHT, buff=0.8, aligned_edge=UP), first[-1].copy()).arrange(DOWN, buff=0.55)
            if k(two) > k(one) * 1.15:
                g = VGroup(VGroup(*first[:-1]).arrange(RIGHT, buff=0.8, aligned_edge=UP), first[-1]).arrange(DOWN, buff=0.55)
            else:
                g = VGroup(*first).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        elif second:  # two rows, unless one row leaves the tables bigger
            two = VGroup(VGroup(*first).copy().arrange(RIGHT, buff=0.8, aligned_edge=UP),
                         VGroup(*second).copy().arrange(RIGHT, buff=0.8, aligned_edge=UP)).arrange(DOWN, buff=0.55)
            one = VGroup(*first, *second).copy().arrange(RIGHT, buff=0.8, aligned_edge=UP)
            k = lambda m: min(w / m.width, (h - extra_h) / m.height)  # noqa: E731
            if k(one) >= k(two):
                g = VGroup(*first, *second).arrange(RIGHT, buff=0.8, aligned_edge=UP)
            else:
                g = VGroup(VGroup(*first).arrange(RIGHT, buff=0.8, aligned_edge=UP),
                           VGroup(*second).arrange(RIGHT, buff=0.8, aligned_edge=UP)).arrange(DOWN, buff=0.55)
        else:
            g = VGroup(*first).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        self.pd_fit(g, extra_h)
        return g

    def pd_src(self, ref: dict):
        return self.pd[ref["t"]].cells[ref["flat"]]

    def pd_show(self, *tables, run_time: float = 1.4):
        self.play(LaggedStart(*[FadeIn(t, shift=0.25 * DOWN) for t in tables], lag_ratio=0.3), run_time=run_time)

    def fly(self, src, dst_cell, run_time: float = 1.0, color=None, fill=OUT_COLOR):
        """A copy of a source cell's text flies into an output cell, which lights up."""
        target = dst_cell[1].copy().set_opacity(1)
        if color is not None:
            target.set_color(color)
        return AnimationGroup(TransformFromCopy(src[1] if isinstance(src, VGroup) and len(src) == 2 else src, target, path_arc=-0.35),
                              dst_cell[0].animate.set_fill(fill, 0.16 if fill is OUT_COLOR else 0.3), run_time=run_time), target

    def reveal(self, cell, color=None):
        target = cell[1].copy().set_opacity(1)
        if color is not None:
            target.set_color(color)
        return AnimationGroup(FadeIn(target, scale=1.4), cell[0].animate.set_fill(OUT_COLOR, 0.16)), target

    def pd_sources(self, f: int) -> list[dict]:
        """The input cells output cell f comes from: its explanation's refs, else the traced edges
        (counts and labels such as count(), crosstab or cut have no refs to show)."""
        items = self.pd_items()
        rs = refs(items[f]) if f < len(items) else []
        if rs:
            return rs
        if not hasattr(self, "_pd_edges"):
            self._pd_edges = {}
            for o, of, i, fl in self.result["edges"]:
                if o == "o0" and i in self.pd:
                    self._pd_edges.setdefault(of, []).append({"t": i, "flat": fl})
        return self._pd_edges.get(f, [])

    def pd_kw(self, key: str):
        """A call argument: the op's param, else read back from the code (pivot's index='name')."""
        if self.kw.get(key) is not None:
            return self.kw[key]
        m = re.search(rf"\b{key}=['\"]([^'\"]+)['\"]", self.result["code"])
        return m.group(1) if m else None

    def pd_cell_anim(self, out: "TableMob", f: int, heads: dict | None = None, fill=OUT_COLOR, max_src: int = 8):
        """Output cell f appears: its source cells fly in (several merge into one), or a column name
        flies in (melt's variable column), or it simply appears."""
        srcs = self.pd_sources(f)
        cell = out.cells[f]
        target = cell[1].copy().set_opacity(1)
        bg = cell[0].animate.set_fill(fill, 0.16 if fill is OUT_COLOR else 0.3)
        if srcs:
            moves = [TransformFromCopy(self.pd_src(r)[1], target if i == 0 else target.copy().set_opacity(0), path_arc=-0.3)
                     for i, r in enumerate(srcs[:max_src])]
            return AnimationGroup(*moves, bg)
        text = cell_texts(self.out)[f]
        if heads and text in heads:
            return AnimationGroup(TransformFromCopy(heads[text][1], target.set_color(GOLD), path_arc=-0.3), bg)
        return AnimationGroup(FadeIn(target, scale=1.4), bg)

    def pd_equation(self, f: int, max_len: int = 46) -> str | None:
        """"3 + 2 + 1 = 6" for an output cell computed from several inputs (None when there is nothing to show)."""
        items = self.pd_items()
        item = items[f] if f < len(items) else None
        if not item or item.get("op") in ("ref", "const", "text", None) or is_missing(self.out, f):
            return None
        calc = to_text(item, "num", list(self.tensors.values()))
        v = cell_texts(self.out)[f]
        text = f"{calc} = {v}" if calc != v else None
        return text if text and len(text) <= max_len else None

    # -- dispatch -----------------------------------------------------------------------------------

    def body_pandas(self):
        self.TENSOR = "table"
        getattr(self, f"pd_{self.family}")()
        self.pd_tidy()
        if getattr(self, "phase", None) != "demo":  # reels tell the shapes in their own segment
            self.pd_shape_stage()

    def pd_tidy(self):
        """Replace the containers animations leave on the scene (an AnimationGroup adds a Group spanning
        every table it touched) by the things actually drawn, so the scene holds one object per thing:
        reels' overlap check measures top-level objects."""
        keep = [m for m in self.mobjects if m is self.title or m is self.rule or type(m) not in (Group, VGroup)]
        loose = [m for m in self.mobjects if not any(m is k for k in keep)]
        owned = {id(x) for k in keep for x in k.get_family()}
        adds = []

        def walk(m):
            if type(m) in (Group, VGroup):
                for sm in m.submobjects:
                    walk(sm)
            elif id(m) not in owned:
                owned.update(id(x) for x in m.get_family())
                adds.append(m)
        for m in loose:
            walk(m)
        self.remove(*loose)
        self.add(*adds)

    def pd_clear(self, run_time: float = 0.6):
        stage = [m for m in self.mobjects if m is not self.title and m is not self.rule]
        if stage:
            self.play(*[FadeOut(m) for m in stage], run_time=run_time)

    # -- group: split → apply → combine --------------------------------------------------------------

    def pd_group(self):
        (df,), _ = self.pd_tables()
        items = self.pd_items()
        nc = df.nc
        key_c = df.column_index(self.kw.get("by"))
        val_c = df.column_index(self.kw.get("value"))
        out_labels = [str(v) for v in self.out["index"]["labels"]]
        groups = []  # (label, [input rows], item)
        onc = ncols(self.out)
        for g in range(nrows(self.out)):
            rows = sorted({r["flat"] // nc for f in range(g * onc, (g + 1) * onc) for r in self.pd_sources(f)})
            groups.append((out_labels[g], rows, items[g * onc] if g * onc < len(items) else None))
        cs = sorted({r["flat"] % nc for f in range(self.out["size"]) for r in self.pd_sources(f)})
        by_index = self.name == "resample"  # resample groups by the (date) index, not by a column
        if key_c is None and not by_index:  # groupby_size / value_counts: the column the sources read
            key_c = cs[0] if cs else 0
        if val_c is None:
            val_c = key_c if not by_index else (cs[0] if cs else 0)

        def key(r):
            return df.index_cells[r] if by_index else df.cell(r, key_c)

        def parts(r):
            return [key(r)] + ([df.cell(r, val_c)] if by_index or val_c != key_c else [])
        color_of = {r: GROUP_COLORS[g % len(GROUP_COLORS)] for g, (_, rows, _) in enumerate(groups) for r in rows}

        # buckets: per group, its rows' (key, value) cells, under the group's label
        buckets = VGroup()
        for g, (label, rows, _) in enumerate(groups):
            col = GROUP_COLORS[g % len(GROUP_COLORS)]
            lines = VGroup(*[VGroup(*[p.copy() for p in parts(r)]).arrange(RIGHT, buff=0) for r in rows]).arrange(DOWN, buff=0)
            for ln in lines:
                for cell in ln:
                    cell[0].set_fill(col, 0.28).set_stroke(col, 2)
            buckets.add(lines)
        buckets.arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        agg = self.kw.get("agg") or self.kw.get("how") or ("size" if self.name in ("groupby_size", "value_counts") else "sum")
        results = VGroup()
        tensors = list(self.tensors.values())
        for g, ((label, rows, item), lines) in enumerate(zip(groups, buckets)):
            v = self.out["data"][g * onc]
            calc = (to_text(item, "num", tensors) if item and item.get("op") not in ("ref", "const", None) else None)
            if calc and len(calc) > 30:
                calc = None
            eq_text = (f"{calc} = {value_text(v)}" if calc and calc != value_text(v) else f"→ {value_text(v)}")
            if agg in ("size", "count") or self.name in ("groupby_size", "value_counts"):
                eq_text = f"{len(rows)} row" + ("s" if len(rows) != 1 else "") + f" → {value_text(v)}"
            eq = mono(eq_text, FONT * 1.05, GROUP_COLORS[g % len(GROUP_COLORS)])
            results.add(eq.next_to(lines, RIGHT, buff=0.3))
        right = VGroup(buckets, results)
        self.pd_arrange([df, right])
        self.pd_show(df)
        if by_index:
            self.caption(rf"Split: rows fall into time bins of \texttt{{{self.md(str(self.kw.get('rule')))}}}.", wait=0.2)
            self.play(Indicate(df.index_cells, color=GOLD, scale_factor=1.1), run_time=0.8)
        else:
            by = self.kw.get("by") or (df.t["columns"][key_c]["name"] if df.t.get("columns") else "value")
            self.caption(rf"Split: rows with the same \texttt{{{self.md(str(by))}}} form a group.", wait=0.2)
            self.play(Indicate(df.headers[key_c], color=GOLD, scale_factor=1.25), run_time=0.8)
        self.play(*[rects(df.row(r)[1:]).animate.set_fill(color_of[r], 0.3) for r in color_of], run_time=1.0)
        self.wait(0.4)
        anims = []
        for (label, rows, _), lines in zip(groups, buckets):
            for r, ln in zip(rows, lines):
                anims.append(AnimationGroup(*[TransformFromCopy(src, dst) for src, dst in zip(parts(r), ln)]))
        self.play(LaggedStart(*anims, lag_ratio=0.12), run_time=2.2)
        self.wait(0.5)

        self.caption(rf"Apply: \texttt{{{self.md(str(agg))}}} each group.", wait=0.2)
        for g, eq in enumerate(results):
            self.play(FadeIn(eq, shift=0.2 * RIGHT), run_time=0.7 if g < 2 else 0.45)
        self.wait(0.6)

        self.caption(r"Combine: one row per group, keys sorted.", wait=0.2)
        out = self.pd["o0"]
        out.scale(df.cells[0][0].height / out.cells[0][0].height).move_to(right)
        targets = []
        for g, ((label, rows, _), lines, eq) in enumerate(zip(groups, buckets, results)):
            t = out.text(g * onc).copy().set_opacity(1)
            targets.append(t)
        self.play(
            *[ReplacementTransform(VGroup(*[ln[0] for ln in lines]), out.index_cells[g]) for g, lines in enumerate(buckets)],
            *[ReplacementTransform(VGroup(*[c for ln in lines for c in ln[1:]], eq), VGroup(out.cells[g * onc][0], targets[g]))
              for g, (lines, eq) in enumerate(zip(buckets, results))],
            FadeIn(VGroup(out.title, out.index_head, out.headers, out.lines, out.shape_mob)),
            df.animate.set_opacity(0.3),
            run_time=1.6,
        )
        self.wait(1.0)

    # -- pivot: cells gather into a (row key × column key) grid ---------------------------------------

    def pd_pivot(self):
        ins, out = self.pd_tables()
        df = ins[0]
        self.pd_arrange([df, out])
        self.pd_show(df, out)
        ic, cc, vc = (df.column_index(self.pd_kw(k)) for k in ("index", "columns", "values"))
        marks = []
        if ic is not None:
            marks.append(rects(df.col(ic)).animate.set_fill(ROWS_COLOR, 0.3))
            marks.append(rects(out.index_cells).animate.set_fill(ROWS_COLOR, 0.3))
        if cc is not None:
            marks.append(rects(df.col(cc)).animate.set_fill(COLS_COLOR, 0.3))
            marks.append(rects(out.headers).animate.set_fill(COLS_COLOR, 0.3))
        self.caption(r"Each row key becomes a row, each column key a column.", wait=0.2)
        if marks:
            self.play(*marks, run_time=1.0)
            self.wait(0.6)
        self.caption(r"Every value lands in the cell of its two keys.", wait=0.2)
        self.pd_gather(out)
        missing = [f for f in range(self.out["size"]) if is_missing(self.out, f)]
        if missing:
            self.caption(r"No rows for a pair of keys: that cell is \texttt{NaN}.", wait=0.2)
            anims = []
            for f in missing:
                a, _ = self.reveal(out.cells[f], MISSING_COLOR)
                anims.append(a)
            self.play(LaggedStart(*anims, lag_ratio=0.15), run_time=1.0)
        self.wait(0.8)

    def pd_gather(self, out: TableMob, slow: int = 2, eq_spot=None, skip_missing: bool = True):
        """Each output cell: its source cells light up and fly in (several merge into the aggregate);
        the first `slow` computed cells also show their equation at `eq_spot`."""
        k = 0
        for f in range(self.out["size"]):
            if skip_missing and is_missing(self.out, f) and not self.pd_sources(f):
                continue
            srcs = self.pd_sources(f)
            eq = self.pd_equation(f) if (k < slow and eq_spot is not None) else None
            rt = 1.0 if k < slow else 0.4
            lit = [self.pd_src(r)[0].animate(rate_func=there_and_back).set_stroke(WHITE, 4) for r in srcs[:8]]
            if eq:
                m = mono(eq, FONT, OUT_COLOR).scale(out.cells[0][0].height / CELL_H)
                if m.width > eq_spot.width * 1.4:
                    m.scale_to_fit_width(eq_spot.width * 1.4)
                m.move_to(eq_spot)
                self.play(*lit, FadeIn(m, shift=0.15 * UP), run_time=0.9)
                self.wait(0.5)
                self.play(self.pd_cell_anim(out, f), FadeOut(m), run_time=0.9)
            else:
                self.play(self.pd_cell_anim(out, f), *lit, run_time=rt)
            k += 1

    # -- join: keys matched, rows glued -------------------------------------------------------------

    def pd_join(self):
        ins, out = self.pd_tables()
        left, right = ins[0], ins[1]
        items = self.pd_items()
        nco = out.nc
        on = self.kw.get("on")
        lk = left.column_index(self.kw.get("left_on", on)) if left.column_index(self.kw.get("left_on", on)) is not None else 0
        rk = right.column_index(self.kw.get("right_on", on)) if right.column_index(self.kw.get("right_on", on)) is not None else 0
        pairs = []  # out row -> (left row | None, right row | None)
        for r in range(out.nr):
            lr = rr = None
            for f in range(r * nco, (r + 1) * nco):
                for ref in refs(items[f]):
                    if ref["t"] == left.t["id"]:
                        lr = ref["flat"] // left.nc
                    elif ref["t"] == right.t["id"]:
                        rr = ref["flat"] // right.nc
            pairs.append((lr, rr))
        self.pd_arrange([left, right], [out])
        self.pd_show(left, right)
        self.caption(r"Match rows on the key column.", wait=0.2)
        self.play(rects(left.col(lk)).animate.set_fill(GOLD, 0.35), rects(right.col(rk)).animate.set_fill(GOLD, 0.35),
                  Indicate(left.headers[lk], color=GOLD), Indicate(right.headers[rk], color=GOLD), run_time=1.0)
        keys, row_color = {}, {}
        for n, (lr, rr) in enumerate(pairs):
            if lr is None or rr is None:
                continue
            k = cell_texts(left.t)[lr * left.nc + lk]
            col = keys.setdefault(k, GROUP_COLORS[len(keys) % len(GROUP_COLORS)])
            row_color[n] = col
        self.caption(r"Rows whose keys are equal pair up.", wait=0.2)
        tints = {}
        for n, (lr, rr) in enumerate(pairs):
            if n in row_color:
                tints[("l", lr)] = row_color[n]
                tints[("r", rr)] = row_color[n]
        self.play(LaggedStart(*[rects((left if side == "l" else right).row(r)[1:]).animate.set_fill(col, 0.32)
                                for (side, r), col in tints.items()], lag_ratio=0.2), run_time=1.8)
        self.wait(0.4)
        used_l = {lr for lr, _ in pairs if lr is not None}
        used_r = {rr for _, rr in pairs if rr is not None}
        lone = [left.row(r) for r in range(left.nr) if r not in used_l] + [right.row(r) for r in range(right.nr) if r not in used_r]
        if lone:
            how = self.kw.get("how", "inner")
            self.caption(rf"Rows with no match: dropped by \texttt{{how='{how}'}}." if how == "inner"
                         else rf"Rows with no match get \texttt{{NaN}} on the other side.", wait=0.2)
            if how == "inner":
                self.play(*[r.animate.set_opacity(0.25) for r in lone], run_time=0.8)
            else:
                self.play(*[Indicate(r, color=RED) for r in lone], run_time=0.8)
        self.wait(0.4)
        self.caption(r"Each matching pair becomes one output row.", wait=0.2)
        self.play(FadeIn(VGroup(out.title, out.index_head, out.headers, out.index_cells, out.lines)), run_time=0.6)
        for r in range(out.nr):
            anims = []
            for f in range(r * nco, (r + 1) * nco):
                rs = refs(items[f])
                cell = out.cells[f]
                if rs:
                    a, _ = self.fly(self.pd_src(rs[0]), cell, fill=row_color.get(r, OUT_COLOR))
                else:
                    a, _ = self.reveal(cell, MISSING_COLOR if is_missing(self.out, f) else None)
                anims.append(a)
            self.play(LaggedStart(*anims, lag_ratio=0.06), run_time=1.1 if r < 2 else 0.6)
        self.play(FadeIn(out.shape_mob), run_time=0.5)
        self.wait(0.8)

    # -- move: every cell flies to its new place -----------------------------------------------------

    def pd_move(self):
        ins, out = self.pd_tables()
        self.pd_arrange([*ins, out])
        self.pd_show(*ins, out)
        nco = out.nc
        heads = {}  # header text -> header mobject (melt's variable column reads input column names)
        for t, m in zip(self.inputs, ins):
            for c, col in enumerate(t.get("columns") or []):
                heads.setdefault(str(col["name"]), m.headers[c])
        # batch output rows by the input column their last cell comes from (melt: one batch per column)
        batches, last = [], object()
        for r in range(out.nr):
            rs = [x for f in range(r * nco, (r + 1) * nco) for x in self.pd_sources(f)]
            key = (rs[-1]["t"], rs[-1]["flat"] % self.pd[rs[-1]["t"]].nc) if rs else None
            if key != last or len(batches[-1]) >= 6:
                batches.append([])
                last = key
            batches[-1].append(r)
        if self.note:
            self.caption(self.md(self.note), wait=0.2)
        for b, rows in enumerate(batches[:12]):
            anims = [self.pd_cell_anim(out, f, heads) for r in rows for f in range(r * nco, (r + 1) * nco)]
            self.play(LaggedStart(*anims, lag_ratio=0.04), run_time=1.4 if b < 2 else 0.8)
        rest = [f for rows in batches[12:] for r in rows for f in range(r * nco, (r + 1) * nco)]
        if rest:
            self.play(LaggedStart(*[self.pd_cell_anim(out, f, heads) for f in rest], lag_ratio=0.03), run_time=1.5)
        self.wait(0.8)

    # -- filter: a True/False mask, kept rows close up -----------------------------------------------

    def pd_filter(self):
        ins, _ = self.pd_tables()
        df = ins[0]
        kept = self.pd_kept_rows(df)
        cond = self.pd_condition()
        mask_t = {"kind": "series", "shape": [df.nr], "size": df.nr, "dtype": "bool", "role": "input", "name": "mask",
                  "special": {}, "data": [r in kept for r in range(df.nr)], "columns": [{"name": cond, "dtype": "bool"}],
                  "index": {"labels": [None] * df.nr}}
        mask = VGroup()
        head = VGroup(Rectangle(width=max(1.0, len(cond) * char_w(FONT) + 0.3), height=CELL_H).set_stroke(GREY_D, 1.2),
                      mono(cond, FONT, GOLD, weight=BOLD))
        head[1].move_to(head[0])
        mask.add(head)
        for r in range(df.nr):
            ok = mask_t["data"][r]
            b = Rectangle(width=head[0].width, height=CELL_H).set_stroke(GREY_D, 1.2).set_fill(KEEP if ok else DROP, 0.25)
            mask.add(VGroup(b, mono("True" if ok else "False", FONT, KEEP if ok else DROP).move_to(b)))
        mask.arrange(DOWN, buff=0)
        self.pd_fit(VGroup(df))
        mask.match_height(VGroup(df.headers[0], df.index_cells[-1])).scale(1.0)
        mask.next_to(df.grid, RIGHT, buff=0.25).align_to(df.grid, UP)
        if VGroup(df, mask).width > self.pd_band()[0]:
            VGroup(df, mask).scale_to_fit_width(self.pd_band()[0])
        VGroup(df, mask).move_to([0, self.pd_band()[2], 0])
        self.pd_show(df)
        cc = self.pd_condition_column(df)
        self.caption(r"Test the condition on every row.", wait=0.2)
        if cc is not None:
            self.play(rects(df.col(cc)).animate.set_fill(GOLD, 0.3), Indicate(df.headers[cc], color=GOLD), run_time=0.8)
        self.play(FadeIn(mask[0], shift=0.2 * LEFT), run_time=0.6)
        self.play(LaggedStart(*[TransformFromCopy(df.cell(r, cc)[1], mask[r + 1][1]) if cc is not None else FadeIn(mask[r + 1])
                                for r in range(df.nr)], lag_ratio=0.15),
                  LaggedStart(*[FadeIn(mask[r + 1][0]) for r in range(df.nr)], lag_ratio=0.15), run_time=1.8)
        self.wait(0.4)
        self.caption(r"Keep the \texttt{True} rows. Their index labels stay with them.", wait=0.2)
        self.play(*[df.row(r).animate.set_opacity(0.2) for r in range(df.nr) if r not in kept],
                  *[mask[r + 1].animate.set_opacity(0.2) for r in range(df.nr) if r not in kept],
                  *[Indicate(df.index_cells[r], color=KEEP) for r in kept], run_time=1.0)
        self.wait(0.4)
        self.pd_rows_to_out(df, kept, extra_fade=[mask])

    def pd_condition(self) -> str:
        code = self.result["code"]
        q = re.search(r"query\([\"'](.+)[\"']\)", code)
        if q:
            return short(q.group(1), 24)
        m = re.search(r"^\w+\[(.+)\]$", code)
        cond = m.group(1) if m else code
        cond = re.sub(r"\w+\[['\"]([^'\"]+)['\"]\]", r"\1", cond)
        return short(cond, 22)

    def pd_condition_column(self, df: TableMob) -> int | None:
        for key in ("column", "by", "col", "first"):
            c = df.column_index(self.kw.get(key))
            if c is not None:
                return c
        return None

    def pd_kept_rows(self, df: TableMob) -> list[int]:
        """Input rows the output rows come from, in output order."""
        items, nco = self.pd_items(), ncols(self.out)
        rows = []
        for r in range(nrows(self.out)):
            src = next((ref["flat"] // df.nc for f in range(r * nco, (r + 1) * nco) for ref in refs(items[f])
                        if ref["t"] == df.t["id"]), None)
            rows.append(src)
        return rows

    def pd_rows_to_out(self, df: TableMob, src_rows: list, extra_fade: list | None = None, run_time: float = 1.6):
        """The output table replaces df: each output row is the input row it came from, moved into place."""
        out = TableMob(self.out, OUT_COLOR)
        out.scale(df.cells[0][0].height / out.cells[0][0].height if out.cells else 1)
        out.move_to(df).align_to(df, UP).align_to(df, LEFT)
        used = set(r for r in src_rows if r is not None)
        anims = [ReplacementTransform(df.row(s), out.row(r), path_arc=-0.5 if s != r else 0)
                 for r, s in enumerate(src_rows) if s is not None]
        anims += [FadeOut(df.row(r)) for r in range(df.nr) if r not in used]
        anims += [ReplacementTransform(VGroup(df.title, df.index_head, df.headers, df.lines, df.shape_mob),
                                       VGroup(out.title, out.index_head, out.headers, out.lines, out.shape_mob))]
        anims += [FadeOut(m) for m in extra_fade or []]
        self.play(*anims, run_time=run_time)
        self.pd["o0"] = out
        self.wait(0.8)

    # -- rows: rows travel to their new positions ------------------------------------------------------

    def pd_rows(self):
        ins, _ = self.pd_tables()
        df = ins[0]
        self.pd_fit(df)
        self.pd_show(df)
        c = self.pd_condition_column(df)
        if c is not None:
            self.caption(rf"Look at \texttt{{{self.md(str(df.t['columns'][c]['name']))}}}.", wait=0.2)
            self.play(rects(df.col(c)).animate.set_fill(GOLD, 0.32), Indicate(df.headers[c], color=GOLD), run_time=1.0)
            self.wait(0.4)
        src = self.pd_kept_rows(df)
        gaps = [f for f in range(df.t["size"]) if is_missing(df.t, f)]
        if self.name == "dropna" and gaps:
            self.caption(r"Rows with a missing cell are dropped.", wait=0.2)
            boxes = [SurroundingRectangle(df.cells[f], color=MISSING_COLOR, buff=0.04, stroke_width=4) for f in gaps]
            self.play(*[Create(b) for b in boxes], run_time=0.8)
            self.wait(0.5)
            self.play(*[FadeOut(b) for b in boxes], run_time=0.4)
        self.caption(r"Each row moves as one piece; its index label goes with it.", wait=0.2)
        self.pd_rows_to_out(df, src, run_time=2.2)
        self.play(Indicate(self.pd["o0"].index_cells, color=GOLD, scale_factor=1.1), run_time=1.0)

    # -- cells: changed in place ------------------------------------------------------------------------

    def pd_cells(self):
        ins, _ = self.pd_tables()
        df = ins[0]
        out_texts, in_texts = cell_texts(self.out), cell_texts(df.t)
        items = self.pd_items()
        changed = [f for f in range(min(self.out["size"], df.t["size"])) if out_texts[f] != in_texts[f]]
        cw = char_w(FONT)
        if any(len(out_texts[f]) * cw > df.widths[f % df.nc] - 0.1 for f in changed):
            return self.pd_reduce()  # new values don't fit the old cells (cut's bins): out beside df
        self.pd_fit(df)
        self.pd_show(df)
        missing = [f for f in changed if is_missing(df.t, f)]
        if missing:
            self.caption(r"Find the missing cells.", wait=0.2)
            boxes = [SurroundingRectangle(df.cells[f], color=MISSING_COLOR, buff=0.04, stroke_width=4) for f in missing]
            self.play(*[Create(b) for b in boxes], run_time=0.8)
            self.wait(0.4)
            self.play(*[FadeOut(b) for b in boxes], run_time=0.4)
        if self.note:
            self.caption(self.md(self.note), wait=0.2)
        anims = []
        for f in changed:
            new = mono(out_texts[f], FONT, OUT_COLOR).match_height(df.text(f) if df.text(f).height > 0 else df.cells[f][0])
            new.scale_to_fit_height(df.cells[0][1].height if df.cells[0][1].height > 0 else 0.2).move_to(df.cells[f][0])
            if new.width > df.cells[f][0].width - 0.08:
                new.scale_to_fit_width(df.cells[f][0].width - 0.08)
            rs = [r for r in refs(items[f]) if r["flat"] != f or r["t"] != df.t["id"]]
            if rs:  # filled from another cell (ffill, combine_first)
                anims.append(AnimationGroup(FadeOut(df.text(f)), TransformFromCopy(self.pd_src(rs[0])[1], new, path_arc=-0.4),
                                            df.cells[f][0].animate.set_fill(OUT_COLOR, 0.2)))
            else:
                anims.append(AnimationGroup(ReplacementTransform(df.text(f), new), df.cells[f][0].animate.set_fill(OUT_COLOR, 0.2)))
        if anims:
            self.play(LaggedStart(*anims, lag_ratio=0.25), run_time=min(3.0, 1.0 + 0.4 * len(anims)))
        new_title = mono("out", FONT * 1.25, OUT_COLOR, weight=BOLD).scale(df.title.height / mono("df", FONT * 1.25).height)
        new_title.move_to(df.title, aligned_edge=LEFT)
        self.caption(r"Every other cell is copied unchanged.", wait=0.2)
        self.play(ReplacementTransform(df.title, new_title), run_time=0.8)
        self.wait(0.8)

    # -- window: a window slides down a column --------------------------------------------------------

    def pd_window(self):
        ins, out = self.pd_tables()
        df = ins[0]
        items = self.pd_items()
        tensors = list(self.tensors.values())
        eqs = [f"{to_text(it, 'num', tensors)} = {value_text(self.out['data'][f])}" for f, it in enumerate(items[:4])
               if it and it.get("op") != "ref"]
        spacer = mono(max(eqs, key=len) if eqs else " ", FONT).set_opacity(0)  # room for the equations
        if self.portrait:
            self.pd_arrange([VGroup(df, out).arrange(RIGHT, buff=0.9, aligned_edge=UP)], [spacer])
        else:
            self.pd_arrange([df, out, spacer])
        self.pd_show(df, out)
        w = self.kw.get("window") or self.kw.get("periods") or 1
        nco = out.nc
        self.caption(rf"A window of {w} rows slides down the column." if self.name == "rolling_mean"
                     else r"Each row looks back along the column.", wait=0.2)
        frame = None
        for f in range(self.out["size"]):
            r, c = divmod(f, nco)
            item = items[f]
            rs = self.pd_sources(f)
            rows = sorted({x["flat"] // df.nc for x in rs}) or list(range(max(0, r - int(w) + 1), r + 1))
            span = (VGroup(*[self.pd_src(x) for x in rs]) if rs
                    else VGroup(*[df.cell(x, min(c, df.nc - 1)) for x in rows]))
            box = SurroundingRectangle(span, color=GOLD, buff=0.03, stroke_width=4)
            slow = f < 4
            rt = 0.8 if slow else 0.35
            self.play(ReplacementTransform(frame, box) if frame is not None else Create(box), run_time=rt)
            frame = box
            if is_missing(self.out, f):
                note = mono(f"only {len(rows)} row" + ("s" if len(rows) != 1 else "") + " → NaN", FONT, MISSING_COLOR)
                note.scale(df.cells[0][0].height / CELL_H).next_to(out.cells[f], RIGHT, buff=0.25)
                a, _ = self.reveal(out.cells[f], MISSING_COLOR)
                self.play(FadeIn(note), a, run_time=rt)
                self.play(FadeOut(note), run_time=0.3 if slow else 0.15)
                continue
            calc = to_text(item, "num", tensors) if item and item.get("op") != "ref" else None
            v = value_text(self.out["data"][f])
            if slow and calc:
                eq = mono(f"{calc} = {v}", FONT, OUT_COLOR).scale(df.cells[0][0].height / CELL_H)
                if self.portrait:
                    eq.move_to(spacer)
                else:
                    eq.move_to(spacer, aligned_edge=LEFT).set_y(out.cells[f].get_y())
                self.play(FadeIn(eq, shift=0.15 * RIGHT), run_time=0.7)
                self.wait(0.5)
                self.play(TransformFromCopy(eq, out.text(f).copy().set_opacity(1)), FadeOut(eq),
                          out.cells[f][0].animate.set_fill(OUT_COLOR, 0.16), run_time=0.8)
            else:
                srcs = [self.pd_src(x) for x in rs]
                tgt = out.text(f).copy().set_opacity(1)
                self.play(*[TransformFromCopy(s[1], tgt if i == 0 else tgt.copy().set_opacity(0)) for i, s in enumerate(srcs)],
                          out.cells[f][0].animate.set_fill(OUT_COLOR, 0.16), run_time=rt)
        if frame is not None:
            self.play(FadeOut(frame), run_time=0.4)
        self.wait(0.8)

    # -- reduce: many cells collapse into one value each --------------------------------------------

    def pd_reduce(self):
        ins, out = self.pd_tables()
        eqs = [e for e in (self.pd_equation(f) for f in range(min(self.out["size"], 6))) if e]
        spot = mono(max(eqs, key=len) if eqs else " ", FONT).set_opacity(0)
        self.pd_arrange([*ins, out], [spot])
        self.pd_show(*ins, out)
        self.caption(self.md(self.note) if self.note else self.md(self.result["explain"]["rule"] or ""), wait=0.2)
        self.pd_gather(out, slow=2, eq_spot=spot, skip_missing=False)
        self.wait(0.8)

    # -- select: a block of rows x columns is picked ------------------------------------------------

    def pd_select(self):
        ins, out = self.pd_tables()
        df = ins[0]
        self.pd_arrange([df, out])
        self.pd_show(df, out)
        used = {r["flat"] for f in range(self.out["size"]) for r in self.pd_sources(f) if r["t"] == df.t["id"]}
        rows = sorted({f // df.nc for f in used})
        cols = sorted({f % df.nc for f in used})
        self.caption(r"Pick the rows (by label or position) and the columns.", wait=0.2)
        self.play(*[rects(df.index_cells[r]).animate.set_fill(ROWS_COLOR, 0.4) for r in rows],
                  *[rects(df.headers[c]).animate.set_fill(COLS_COLOR, 0.4) for c in cols], run_time=1.0)
        self.play(*[df.cells[f].animate.set_opacity(0.25) for f in range(df.t["size"]) if f not in used],
                  *[rects(df.cells[f]).animate.set_fill(GOLD, 0.3) for f in used], run_time=1.0)
        self.wait(0.4)
        self.caption(r"Only the cells where they cross are kept.", wait=0.2)
        self.play(LaggedStart(*[self.pd_cell_anim(out, f) for f in range(self.out["size"])], lag_ratio=0.08),
                  run_time=min(3.0, 1.0 + 0.12 * self.out["size"]))
        self.wait(0.8)

    # -- create: built from plain Python values ------------------------------------------------------

    def pd_create(self):
        _, out = self.pd_tables()
        self.pd_fit(out)
        self.play(FadeIn(VGroup(out.title, out.index_head, out.headers, out.index_cells, out.lines)), run_time=1.0)
        self.caption(self.md(self.note) if self.note else r"Each list becomes a column.", wait=0.2)
        for c in range(out.nc):
            anims = [self.reveal(out.cells[r * out.nc + c])[0] for r in range(out.nr)]
            self.play(Indicate(out.headers[c], color=GOLD), LaggedStart(*anims, lag_ratio=0.15), run_time=1.2)
        self.play(FadeIn(out.shape_mob), run_time=0.5)
        self.wait(0.8)

    # -- the shape stage ---------------------------------------------------------------------------------

    def table_diagram(self, t: dict, fill: str, cell: float, font: float, out_fill=None) -> VGroup:
        """A table as the app's shape diagram: pastel cells (no values), column names on top, a rows
        bracket on the left and a columns bracket below, then "6 rows × 5 cols" underneath."""
        nr, nc = nrows(t), ncols(t)
        CW = 2.3  # cell width / height: room for a column name over each column
        cells = VGroup()
        for r in range(nr):
            for c in range(nc):
                f = r * nc + c
                col = out_fill(f) if out_fill else fill
                sq = Rectangle(width=cell * CW, height=cell).set_stroke("#0c0e13", 3)
                sq.set_fill(col or "#3f3f46", 0.92 if col else 0.5).move_to([c * cell * CW, -r * cell, 0])
                cells.add(sq)
        names = VGroup()
        for c, col in enumerate((t.get("columns") or [{"name": ""}])[:nc]):
            n = mono(short(str(col["name"] if col["name"] is not None else ""), 8), font * 0.62, GREY_B)
            if n.width > cell * CW - 0.06:
                n.scale_to_fit_width(cell * CW - 0.06)
            names.add(n.next_to(cells[c], UP, buff=0.1))
        tick = 0.22
        L, Rt, T, B = cells.get_left()[0], cells.get_right()[0], cells.get_top()[1], cells.get_bottom()[1]

        def bracket(p, q, normal, color):
            p, q = np.array(p), np.array(q)
            return VGroup(Line(p, q, stroke_width=4), *[Line(e - 0.1 * normal, e + 0.1 * normal, stroke_width=4) for e in (p, q)]).set_color(color)

        hb = bracket([L, B - tick, 0], [Rt, B - tick, 0], UP, COLS_COLOR)
        vb = bracket([L - tick, T, 0], [L - tick, B, 0], RIGHT, ROWS_COLOR)
        hl = mono(str(nc), font, COLS_COLOR).next_to(hb, DOWN, buff=0.08)
        vl = mono(str(nr), font, ROWS_COLOR).next_to(vb, LEFT, buff=0.1)
        name = mono("out" if t["role"] == "output" else t["name"], font * 0.95, WHITE, weight=BOLD)
        name.next_to(VGroup(names, cells), UP, buff=0.18)
        words = shape_words(t, font * 0.9).next_to(VGroup(cells, hl), DOWN, buff=0.18)
        g = VGroup(name, names, cells, vb, vl, words) if t["kind"] == "series" else VGroup(name, names, cells, hb, vb, hl, vl, words)
        if t["kind"] == "series":
            words.next_to(cells, DOWN, buff=0.18)
        g.cells, g.words, g.name = cells, words, name
        return g

    def pd_out_fill(self):
        """Output cell colour = the pastel of the input it comes from (grey when it has no source)."""
        items = self.pd_items()
        order = {t["id"]: i for i, t in enumerate(self.inputs)}

        def fill(f):
            rs = refs(items[f]) if f < len(items) else []
            if is_missing(self.out, f):
                return None
            if not rs:
                return PASTEL_OUT
            return PASTEL[order.get(rs[0]["t"], 0) % 3]
        return fill

    def pd_shape_card(self, font: float = 26) -> tuple[VGroup, list, VGroup, VGroup]:
        """(card, input diagrams, arrow + verb, output diagram), laid out for the frame."""
        cell = 0.36
        ins = [self.table_diagram(t, PASTEL[i % 3], cell, font) for i, t in enumerate(self.inputs)]
        out = self.table_diagram(self.out, PASTEL_OUT, cell, font, out_fill=self.pd_out_fill())
        verb = mono(self.pd_verb(), font * 0.9, GOLD)
        top = VGroup(*ins).arrange(RIGHT, buff=0.7, aligned_edge=UP)
        if self.portrait:
            arrow = Arrow(UP, DOWN, color=GREY_B, buff=0, stroke_width=5).scale(0.6)
            mid = VGroup(arrow, verb).arrange(RIGHT, buff=0.25)
            card = VGroup(top, mid, out).arrange(DOWN, buff=0.4)
        else:
            arrow = Arrow(LEFT, RIGHT, color=GREY_B, buff=0, stroke_width=5).scale(0.7)
            mid = VGroup(verb, arrow).arrange(DOWN, buff=0.15)
            card = VGroup(top, mid, out).arrange(RIGHT, buff=0.55)
        return card, ins, mid, out

    def pd_verb(self) -> str:
        code = self.result["code"]
        for acc in ("iloc", "loc", "at"):
            if f".{acc}[" in code:
                return f".{acc}[]"
        if re.match(r"^\w+\[\[", code):
            return "[columns]"
        m = re.findall(r"\.(\w+)\(", code)
        if m:
            return "." + "().".join(m[:2]) + "()"
        return "[mask]" if "[" in code else self.name

    def pd_shape_stage(self):
        self.pd_clear()
        card, ins, mid, out = self.pd_shape_card()
        w, h, y = self.pd_band()
        card.scale(min(2.6 if self.portrait else 1.0, w / card.width, (h - 0.2) / card.height)).move_to([0, y, 0])
        def words(t):
            if t["kind"] == "scalar":
                return "one value"
            r, c = nrows(t), ncols(t)
            txt = f"{r} row" + ("s" if r != 1 else "")
            return txt + (rf" $\times$ {c} col" + ("s" if c != 1 else "") if t["kind"] != "series" else "")
        src = f"{words(self.inputs[0])} $\\to$ " if self.inputs else ""
        self.caption(rf"Shapes: {src}{words(self.out)} --- {SHAPE_NOTE[self.family]}.", wait=0.2)
        if ins:
            self.play(LaggedStart(*[FadeIn(d, shift=0.2 * DOWN) for d in ins], lag_ratio=0.3), run_time=1.2)
        self.play(FadeIn(mid), run_time=0.6)
        empty = out.cells.copy().set_fill("#3f3f46", 0.4)
        self.play(FadeIn(VGroup(*[m for m in out if m is not out.cells])), FadeIn(empty), run_time=0.8)
        self.play(ReplacementTransform(empty, out.cells), run_time=1.2)
        self.play(Indicate(out.words, color=GOLD, scale_factor=1.2), run_time=0.9)
        self.pd_tidy()
        self.wait(1.5)
