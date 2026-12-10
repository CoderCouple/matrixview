import { useId, type ReactNode } from "react";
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
const isPath = (b: FigureMark["box"]): b is { d: string } => "d" in b;

const KIND_WORD: Record<string, [string, string]> = {
  bar: ["bar", "bars"],
  point: ["point", "points"],
  vertex: ["vertex", "vertices"],
  cell: ["cell", "cells"],
  shape: ["shape", "shapes"],
  area: ["area", "areas"],
  text: ["label", "labels"],
  wedge: ["wedge", "wedges"],
  span: ["span", "spans"],
  polygon: ["polygon", "polygons"],
  level: ["level", "levels"],
  hexagon: ["hexagon", "hexagons"],
  segment: ["segment", "segments"],
};

export function markWord(kind: string, n: number) {
  return `${n} ${(KIND_WORD[kind] ?? [kind, `${kind}s`])[n === 1 ? 0 : 1]}`;
}

export function FigureBody({ t, highlight }: { t: TensorData; highlight: Highlight }) {
  const fig = t.figure!;
  const clipId = `clip-${t.id}-${useId().replace(/:/g, "")}`;
  // not built yet: "pending" in the Play tab's player, "masked" in the Animate tab
  const hidden = (f: number) => highlight.marks.get(keyOf(t.id, f)) === "pending" || !!highlight.masked?.has(keyOf(t.id, f));
  const building = fig.marks.some((_, f) => hidden(f));
  const shown = (f: number) => !hidden(f);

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
      if (m.clipped || m.kind === "text") return;
      drawn.push(
        isPath(b) ? (
          <path key={f} d={b.d} fill={m.kind === "area" || m.kind === "shape" ? m.color : "none"} stroke={m.color} fillOpacity={0.85} className="fig-fade" />
        ) : isRect(b) ? (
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
        <defs>
          {/* hit shapes are clipped to their axes, as matplotlib clips what it draws */}
          {fig.axes.map((a, i) => (
            <clipPath key={i} id={`${clipId}-${i}`}>
              <rect x={a.box.x} y={a.box.y} width={a.box.w} height={a.box.h} />
            </clipPath>
          ))}
        </defs>
        {drawn}
        {fig.marks.map((m, f) => {
          const mark = highlight.marks.get(keyOf(t.id, f));
          if (hidden(f) || m.clipped) return null;
          const cls = ["cell", "fig-mark", mark && `mark-${mark}`].filter(Boolean).join(" ");
          const b = m.box;
          const title = `${label(t, f)} = ${Number.isInteger(m.value) ? m.value : m.value.toFixed(2)}  ·  mark ${f}`;
          const clip = m.kind === "text" ? undefined : `url(#${clipId}-${m.ax})`;
          if (isPath(b))
            return (
              <path key={f} className={`${cls} fig-path`} data-tid={t.id} data-flat={f} d={b.d} clipPath={clip}>
                <title>{title}</title>
              </path>
            );
          return isRect(b) ? (
            <rect key={f} className={cls} data-tid={t.id} data-flat={f} x={b.x} y={b.y} width={Math.max(b.w, 2)} height={Math.max(b.h, 2)} clipPath={clip}>
              <title>{title}</title>
            </rect>
          ) : (
            <circle key={f} className={cls} data-tid={t.id} data-flat={f} cx={b.cx} cy={b.cy} r={Math.max(b.r + 2, 5)} clipPath={clip}>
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
  const counts = new Map<string, number>();
  fig.marks.forEach((m) => counts.set(m.name ?? m.kind, (counts.get(m.name ?? m.kind) ?? 0) + 1));
  const [rows, cols] = fig.grid;
  const clipped = fig.marks.filter((m) => m.clipped).length;
  return (
    <span className="figure-shape">
      {[...counts].map(([k, n]) => markWord(k, n)).join(", ")}
      {clipped > 0 && <span className="muted"> ({clipped} outside the axes, clipped)</span>}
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
