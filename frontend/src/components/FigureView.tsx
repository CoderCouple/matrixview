import type { ReactNode } from "react";
import { label, type FigureMark, type TensorData } from "../tensor";
import { keyOf, type Highlight } from "../trace";

/**
 * A matplotlib figure: matplotlib's own SVG, with one invisible hit shape per mark on top. Each hit
 * shape carries the same data-tid / data-flat / mark classes as a tensor cell, so hovering a bar lights
 * up the cell it came from (and back), and pinning, the trace panel and animation work unchanged.
 *
 * While an animation is running (some marks "pending"), the figure is drawn as its empty frame (axes,
 * ticks, labels) and only the marks revealed so far are drawn on top, so the plot builds up mark by mark.
 */

const isRect = (b: FigureMark["box"]): b is { x: number; y: number; w: number; h: number } => "w" in b;

const KIND_WORD: Record<FigureMark["kind"], [string, string]> = {
  bar: ["bar", "bars"],
  point: ["point", "points"],
  vertex: ["vertex", "vertices"],
  cell: ["cell", "cells"],
};

export function markWord(kind: FigureMark["kind"], n: number) {
  return `${n} ${KIND_WORD[kind][n === 1 ? 0 : 1]}`;
}

export function FigureBody({ t, highlight }: { t: TensorData; highlight: Highlight }) {
  const fig = t.figure!;
  const building = fig.marks.some((_, f) => highlight.marks.get(keyOf(t.id, f)) === "pending");
  const shown = (f: number) => highlight.marks.get(keyOf(t.id, f)) !== "pending";

  // marks drawn by us while building: bars and cells as rects, points as dots, lines as segments
  const drawn: ReactNode[] = [];
  if (building) {
    const byGroup = new Map<number, number[]>();
    fig.marks.forEach((m, f) => {
      if (m.kind === "vertex" && shown(f)) byGroup.set(m.group, [...(byGroup.get(m.group) ?? []), f]);
    });
    for (const [g, flats] of byGroup) {
      const pts = flats.map((f) => fig.marks[f].box as { cx: number; cy: number });
      drawn.push(
        <polyline key={`l${g}`} points={pts.map((p) => `${p.cx},${p.cy}`).join(" ")} fill="none" stroke={fig.marks[flats[0]].color} strokeWidth={1.5} />,
      );
    }
    fig.marks.forEach((m, f) => {
      if (!shown(f)) return;
      const b = m.box;
      drawn.push(
        isRect(b) ? (
          <rect key={f} x={b.x} y={b.y} width={b.w} height={b.h} fill={m.color} className="fig-grow" />
        ) : (
          <circle key={f} cx={b.cx} cy={b.cy} r={b.r} fill={m.color} className="fig-grow" />
        ),
      );
    });
  }

  return (
    <div className="figure-wrap" style={{ aspectRatio: `${fig.width} / ${fig.height}` }}>
      {/* the SVG comes from our own backend (matplotlib's savefig), not from user input */}
      <div className="figure-svg" dangerouslySetInnerHTML={{ __html: building ? fig.frame : fig.svg }} />
      <svg className="figure-marks" viewBox={`0 0 ${fig.width} ${fig.height}`} preserveAspectRatio="xMidYMid meet">
        {drawn}
        {fig.marks.map((m, f) => {
          const mark = highlight.marks.get(keyOf(t.id, f));
          if (mark === "pending") return null;
          const cls = ["cell", "fig-mark", mark && `mark-${mark}`].filter(Boolean).join(" ");
          const b = m.box;
          const title = `${label(t, f)} = ${Number.isInteger(m.value) ? m.value : m.value.toFixed(2)}  ·  mark ${f}`;
          return isRect(b) ? (
            <rect key={f} className={cls} data-tid={t.id} data-flat={f} x={b.x} y={b.y} width={Math.max(b.w, 2)} height={Math.max(b.h, 2)}>
              <title>{title}</title>
            </rect>
          ) : (
            <circle key={f} className={cls} data-tid={t.id} data-flat={f} cx={b.cx} cy={b.cy} r={Math.max(b.r + 2, 5)}>
              <title>{title}</title>
            </circle>
          );
        })}
      </svg>
    </div>
  );
}

/** "8 vertices on 2 × 2 axes · 600 × 420 px": what was drawn, the axes grid and the figure's size. */
export function FigureShape({ t }: { t: TensorData }) {
  const fig = t.figure!;
  const counts = new Map<FigureMark["kind"], number>();
  fig.marks.forEach((m) => counts.set(m.kind, (counts.get(m.kind) ?? 0) + 1));
  const [rows, cols] = fig.grid;
  return (
    <span className="figure-shape">
      {[...counts].map(([k, n]) => markWord(k, n)).join(", ")}
      <span className="foot-x"> · </span>
      <span title="axes grid (rows × columns)">
        {rows === 1 && cols === 1 ? "1 axes" : `${rows} × ${cols} axes`}
      </span>
      <span className="foot-x"> · </span>
      <span title={`figsize ${fig.figsize[0]} × ${fig.figsize[1]} in at ${fig.dpi} dpi`}>
        {fig.pixels[0]} × {fig.pixels[1]} px
      </span>
    </span>
  );
}
