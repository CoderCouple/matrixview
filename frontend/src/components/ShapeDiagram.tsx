import { useEffect, useState } from "react";
import { api, type InputRequest, type OpSpec, type Setup } from "../api";
import type { RunResult, TensorData } from "../tensor";
import { isBroadcastOp, BroadcastPanel, broadcastPlan, paramGroups, paramLabel } from "./AnimateView";
import { usePersistentState } from "./Chrome";
import type { ParamValue } from "./Controls";

/**
 * "At a glance" shape diagram: inputs drawn as grids (3-D+ tensors as a stack
 * of sheets), joined by arrows into the op and on to the output, each labelled
 * with its shape. Output cells are coloured by which input they came from, so
 * cat / stack / repeat / split show where every part ends up.
 */

const COLORS = ["var(--t0)", "var(--t1)", "var(--t2)", "var(--t3)"];
const OUT = "var(--tout)";
const MAX_SHEETS = 6; // draw at most this many layers of a 3-D+ tensor
const GAP = 34; // vertical gap between stacked inputs
const LABEL_H = 40; // shape line + size line
const NAME_H = 18;

interface Layout {
  t: TensorData;
  rank: number;
  sheets: number; // product of leading dims (rank >= 3), else 1
  depth: number; // sheets drawn as cube depth (0 for rank < 3)
  rows: number;
  cols: number;
  cs: number; // cell size
  d: number; // depth unit (oblique offset per sheet)
  w: number;
  h: number; // drawing height without name/labels
}

const DIM_L = 22; // room on the left for the rows dimension line
const DIM_B = 20; // room below for the cols dimension line

const FIG_W = 180; // a matplotlib figure is drawn as a to-scale sketch this wide
const FIG_L = 62; // room on its left for the "420 px" height label

function layoutOf(t: TensorData, budget: number): Layout {
  if (t.figure) {  // a figure: a box at the figure's aspect ratio (FigureGlyph draws it)
    const h = Math.round((FIG_W * t.figure.height) / t.figure.width);
    return { t, rank: 2, sheets: 1, depth: 0, rows: 1, cols: 1, cs: h, d: 0, w: FIG_L + FIG_W, h: h + DIM_B };
  }
  const shape = t.shape;
  const rank = shape.length;
  const cols = rank >= 1 ? shape[rank - 1] : 1;
  const rows = rank >= 2 ? shape[rank - 2] : 1;
  const sheets = shape.slice(0, -2).reduce((a, b) => a * b, 1);
  const depth = rank >= 3 ? Math.max(1, Math.min(sheets, MAX_SHEETS)) : 0;
  const cs = Math.max(6, Math.min(26, Math.floor(budget / Math.max(rows, cols, 1))));
  const d = Math.max(6, Math.round(cs * 0.5));
  return {
    t,
    rank,
    sheets,
    depth,
    rows,
    cols,
    cs,
    d,
    w: DIM_L + cols * cs + depth * d + (rank >= 3 ? 26 : 0),
    h: depth * d + rows * cs + (rank >= 1 ? DIM_B : 0),
  };
}

/** Which input each output element reads from (only when it's exactly one input). */
function sourceOf(result: RunResult): Map<string, string | null> {
  const seen = new Map<string, Set<string>>();
  for (const [oid, of, iid] of result.edges) {
    const k = `${oid}:${of}`;
    if (!seen.has(k)) seen.set(k, new Set());
    seen.get(k)!.add(iid);
  }
  const out = new Map<string, string | null>();
  for (const [k, ids] of seen) out.set(k, ids.size === 1 ? [...ids][0] : null);
  return out;
}

export function ShapeDiagram({
  result,
  opName,
  paramText,
  compact = false,
  mystery = false,
}: {
  result: RunResult;
  opName: string;
  paramText: string;
  compact?: boolean; // small card in the comparison grid: no caption
  mystery?: boolean; // hide the output's shape (quiz: "predict the shape")
}) {
  const inputs = result.tensors.filter((t) => t.role === "input");
  const outputs = result.tensors.filter((t) => t.role === "output");
  const src = sourceOf(result);
  const colorOfId = (id: string) => (id.startsWith("o") ? OUT : COLORS[Number(id.slice(1)) % COLORS.length]);

  // Broadcasting: an input can be redrawn IN PLACE at the output's size (toggled by its + ).
  const [bopen, setBopen] = useState<string | null>(null);
  const out0 = outputs.length === 1 ? outputs[0] : null;
  const plans = Object.fromEntries(
    inputs.map((t) => [t.id, out0 && !mystery && isBroadcastOp(opName) ? broadcastPlan(t.shape, out0.shape) : null]),
  );
  const stretchedOf = (t: TensorData): TensorData =>
    out0 ? { ...t, shape: out0.shape, rank: out0.rank, size: out0.size, strides: out0.strides } : t;
  const ins = inputs.map((t) => layoutOf(bopen === t.id && plans[t.id] ? stretchedOf(t) : t, inputs.length > 2 ? 90 : 120));
  const outs = outputs.map((t) => layoutOf(t, 150));

  // Column geometry.
  const blockH = (l: Layout) => NAME_H + l.h + LABEL_H;
  const colH = (ls: Layout[]) => ls.reduce((s, l) => s + blockH(l), 0) + Math.max(0, ls.length - 1) * GAP;
  // Creation ops (no tensor inputs): their arguments are the "input", drawn as a box.
  const argsMode = ins.length === 0 && opName !== "";
  const argLines = argsMode ? (paramText ? paramText.split(/, (?![^()]*\))/) : ["no arguments"]) : [];
  const boxW = argsMode ? Math.max(96, ...argLines.map((t) => t.length * 8.4 + 30)) : 0;
  const boxH = argsMode ? 34 + argLines.length * 20 : 0;
  const inW = argsMode ? boxW : Math.max(60, ...ins.map((l) => l.w));
  const outW = Math.max(60, ...outs.map((l) => l.w));
  // Single tensors in a column are centred on the arrow by their front face, so the
  // canvas must fit what sits above and below that line.
  const singles = [...(ins.length === 1 ? ins : []), ...(outs.length === 1 ? outs : [])];
  const above = Math.max(0, ...singles.map((l) => NAME_H + frontMid(l)));
  const below = Math.max(0, ...singles.map((l) => l.h - frontMid(l) + LABEL_H));
  const H = Math.max(colH(ins), colH(outs), 90, above + below, boxH + 30) + 16;
  const pad = 14;
  const fanX = pad + inW + (ins.length > 1 ? 60 : 8);
  const arrowLen = argsMode ? Math.max(120, opName.length * 10 + 50) : Math.max(150, opName.length * 9 + paramText.length * 7 + 40);
  const outX = ins.length || argsMode ? fanX + arrowLen : pad; // no inputs and no op: just draw the tensor
  const W = outX + outW + pad;
  const midY = Math.max(H / 2 - (below - above) / 2, above + 8);

  const place = (ls: Layout[], x0: number, colWidth: number, align: "left" | "right") => {
    let y = (H - colH(ls)) / 2;
    return ls.map((l) => {
      const x = align === "right" ? x0 + colWidth - l.w : x0;
      const pos = { l, x, y: y + NAME_H };
      y += blockH(l) + GAP;
      return pos;
    });
  };
  const inPos = place(ins, pad, inW, "right");
  if (inPos.length === 1) inPos[0].y = midY - frontMid(inPos[0].l);
  const outPos = place(outs, outX, outW, "left");
  if (outPos.length === 1) outPos[0].y = midY - frontMid(outPos[0].l);

  return (
    <figure className={`shape-diagram${compact ? " compact" : ""}`}>
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`${opName}: ${shapesSentence(inputs, outputs)}`}>
        <defs>
          <marker id="sd-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M0,0 L10,5 L0,10 z" fill="var(--text-2)" />
          </marker>
        </defs>

        {/* fan-in lines from each input to the junction, then one arrow to the output */}
        {inPos.length > 1 && inPos.map(({ l, x, y }) => (
          <line
            key={l.t.id}
            x1={x + l.w + 6}
            y1={y + frontMid(l)}
            x2={fanX}
            y2={midY}
            stroke="var(--text-2)"
            strokeWidth={1.4}
          />
        ))}
        {argsMode && (
          <g>
            <rect x={pad} y={midY - boxH / 2} width={boxW} height={boxH} rx={10} className="sd-args" />
            <text x={pad + 14} y={midY - boxH / 2 + 18} className="sd-args-title">
              arguments
            </text>
            {argLines.map((t, i) => (
              <text key={i} x={pad + 14} y={midY - boxH / 2 + 40 + i * 20} className="sd-args-line">
                {t}
              </text>
            ))}
          </g>
        )}
        {(inPos.length > 0 || argsMode) && <line
          x1={argsMode ? pad + boxW + 8 : inPos.length > 1 ? fanX : inPos[0].x + inPos[0].l.w + 8}
          y1={midY}
          x2={outX - 10}
          y2={midY}
          stroke="var(--text-2)"
          strokeWidth={1.4}
          markerEnd="url(#sd-arrow)"
        />}
        {(inPos.length > 0 || argsMode) && <text x={(fanX + outX) / 2} y={midY - 10} textAnchor="middle" className="sd-op">
          {opName}
        </text>}
        {paramText && ins.length > 0 && (
          <text x={(fanX + outX) / 2} y={midY + 20} textAnchor="middle" className="sd-param">
            {paramText}
          </text>
        )}

        {inPos.map(({ l, x, y }) => {
          const plan = plans[l.t.id];
          const orig = inputs.find((t) => t.id === l.t.id)!;
          const open = bopen === l.t.id && !!plan;
          const n = out0?.rank ?? 0;
          const off = n - orig.rank;
          return (
            <g key={l.t.id}>
              <Tensor
                l={l}
                x={x}
                y={y}
                fill={() => colorOfId(l.t.id)}
                faint={
                  open && out0
                    ? (flat) => !out0.shape.every((dim, d) => !plan!.stretched[d] || Math.floor(flat / out0.strides[d]) % dim === 0)
                    : undefined
                }
                dimLabel={
                  open && out0
                    ? (axis, size) => (plan!.stretched[axis] ? `${axis < off ? "·" : orig.shape[axis - off]}→${size}` : String(size))
                    : undefined
                }
              />
              {plan && (
                <g
                  className={`sd-bc${open ? " open" : ""}`}
                  transform={`translate(${x + DIM_L + l.w + 4}, ${y - 4})`}
                  onClick={() => setBopen((o) => (o === l.t.id ? null : l.t.id))}
                  role="button"
                  aria-label={open ? `Collapse ${orig.name}` : `Show ${orig.name} broadcast to the output shape`}
                >
                  <title>{open ? "Collapse" : `Broadcast ${orig.name} (${orig.shape.join(", ")}) → (${out0!.shape.join(", ")})`}</title>
                  <circle r={10} />
                  <text textAnchor="middle" dy="4.5">
                    {open ? "−" : "+"}
                  </text>
                </g>
              )}
            </g>
          );
        })}
        {mystery &&
          outPos.map(({ l, x, y }) => (
            <g key={l.t.id}>
              <rect
                x={x + DIM_L}
                y={y + frontMid(l) - 34}
                width={68}
                height={68}
                rx={8}
                className="sd-mystery"
              />
              <text x={x + DIM_L + 34} y={y + frontMid(l) + 12} textAnchor="middle" className="sd-mystery-q">
                ?
              </text>
              <text x={x + DIM_L + 34} y={y + frontMid(l) + 58} textAnchor="middle" className="sd-shape">
                {l.t.figure ? "marks = ?" : "shape = ?"}
              </text>
            </g>
          ))}
        {!mystery && outPos.map(({ l, x, y }) => l.t.figure ? (
          <FigureGlyph
            key={l.t.id}
            l={l}
            x={x}
            y={y}
            fill={(flat) => {
              const s = src.get(`${l.t.id}:${flat}`);
              return s ? colorOfId(s) : OUT;
            }}
          />
        ) : (
          <Tensor
            key={l.t.id}
            l={l}
            x={x}
            y={y}
            fill={(flat) => {
              const s = src.get(`${l.t.id}:${flat}`);
              return s ? colorOfId(s) : OUT;
            }}
          />
        ))}
      </svg>
      {bopen && out0 && plans[bopen] && (
        <BroadcastPanel
          input={inputs.find((t) => t.id === bopen)!}
          inputs={inputs}
          out={out0}
          color={colorOfId(bopen)}
          colorOf={colorOfId}
          onClose={() => setBopen(null)}
        />
      )}
      {!compact && <figcaption>
        {inputs.length > 0 && (
          <>
            {inputs.map((t, i) => (
              <span key={t.id}>
                {i > 0 && <span className="muted"> , </span>}
                <b style={{ color: colorOfId(t.id) }}>{t.name}</b> {dims(t.shape)}
              </span>
            ))}
            <span className="muted"> → </span>
          </>
        )}
        {outputs.map((t, i) => (
          <span key={t.id}>
            {i > 0 && <span className="muted"> , </span>}
            <b style={{ color: OUT }}>{t.name}</b> {mystery ? <span className="sd-dims">(?)</span> : t.figure ? <span className="sd-dims">{markSummary(t)}</span> : dims(t.shape)}
          </span>
        ))}
        {inputs.length > 1 && <span className="muted sd-legend"> · output cells are coloured by the input they come from</span>}
      </figcaption>}
    </figure>
  );
}

/** y of the middle of the front face, relative to the tensor's top. */
function frontMid(l: Layout) {
  return l.depth * l.d + (l.rows * l.cs) / 2;
}

const axisColor = (axis: number) => `var(--axis-${axis % 6})`;

function Tensor({
  l,
  x,
  y,
  fill,
  faint,
  dimLabel,
}: {
  l: Layout;
  x: number;
  y: number;
  fill: (flat: number) => string;
  faint?: (flat: number) => boolean; // broadcast copies: drawn faint + dashed
  dimLabel?: (axis: number, size: number) => string; // e.g. "·→3" for a stretched axis
}) {
  const { t, rank, rows, cols, cs, d, depth, sheets } = l;
  const per = rows * cols;
  const fx = x + DIM_L; // front face origin
  const fy = y + depth * d;
  const W = cols * cs;
  const H = rows * cs;
  const sheetOf = (s: number) => (s === depth - 1 && sheets > depth ? sheets - 1 : s); // last drawn layer stands for the rest
  const cellFill = (flat: number, pct: number) =>
    ({ fill: `color-mix(in oklab, ${fill(flat)} ${pct}%, var(--surface))`, stroke: "var(--text)" }) as const;
  const sw = cs > 10 ? 1.1 : 0.7;
  const parts = [];

  // Cube faces (rank >= 3): top face shows each layer's first row, right face each layer's last column.
  for (let s = depth - 1; s >= 0; s--) {
    const sheet = sheetOf(s);
    for (let c = 0; c < cols; c++) {
      const x0 = fx + c * cs + s * d;
      const y0 = fy - s * d;
      parts.push(
        <polygon
          key={`t${s}-${c}`}
          points={`${x0},${y0} ${x0 + cs},${y0} ${x0 + cs + d},${y0 - d} ${x0 + d},${y0 - d}`}
          style={cellFill(sheet * per + c, 18)}
          strokeWidth={sw}
          strokeOpacity={0.6}
        />,
      );
    }
    for (let r = 0; r < rows; r++) {
      const x0 = fx + W + s * d;
      const y0 = fy + r * cs - s * d;
      parts.push(
        <polygon
          key={`r${s}-${r}`}
          points={`${x0},${y0} ${x0 + d},${y0 - d} ${x0 + d},${y0 + cs - d} ${x0},${y0 + cs}`}
          style={cellFill(sheet * per + r * cols + cols - 1, 12)}
          strokeWidth={sw}
          strokeOpacity={0.6}
        />,
      );
    }
  }
  // Front face: the first layer (or the whole tensor for rank <= 2).
  for (let r = 0; r < rows; r++)
    for (let c = 0; c < cols; c++)
      parts.push(
        <rect
          key={`f${r}-${c}`}
          x={fx + c * cs}
          y={fy + r * cs}
          width={cs}
          height={cs}
          style={cellFill(r * cols + c, faint?.(r * cols + c) ? 8 : 28)}
          strokeWidth={sw}
          strokeOpacity={faint?.(r * cols + c) ? 0.45 : 0.8}
          strokeDasharray={faint?.(r * cols + c) ? "3 2" : undefined}
        />,
      );

  // Dimension lines: one per axis, sized and coloured like the shape.
  const dimsLines = [];
  if (rank >= 1) {
    const yb = fy + H + 10;
    dimsLines.push(
      <DimLine key="cols" x1={fx} y1={yb} x2={fx + W} y2={yb} label={dimLabel ? dimLabel(rank - 1, cols) : String(cols)} color={axisColor(rank - 1)} side="below" />,
    );
  }
  if (rank >= 2) {
    const xl = fx - 10;
    dimsLines.push(
      <DimLine key="rows" x1={xl} y1={fy} x2={xl} y2={fy + H} label={dimLabel ? dimLabel(rank - 2, rows) : String(rows)} color={axisColor(rank - 2)} side="left" />,
    );
  }
  if (rank >= 3) {
    const lead = t.shape.slice(0, -2);
    const x0 = fx + W + 6;
    const y0 = fy + H + 4;
    dimsLines.push(
      <DimLine
        key="depth"
        x1={x0}
        y1={y0}
        x2={x0 + depth * d}
        y2={y0 - depth * d}
        label={lead.join("×")}
        color={axisColor(rank - 3)}
        side="right"
      />,
    );
  }

  const n = t.size;
  return (
    <g>
      <text x={fx + (W + depth * d) / 2} y={y - 6} textAnchor="middle" className="sd-name">
        {t.name}
      </text>
      {parts}
      {dimsLines}
      <text x={fx + W / 2} y={fy + H + DIM_B + 20} textAnchor="middle" className="sd-shape">
        {rank === 0
          ? "scalar"
          : t.shape.map((v, i) => (
              <tspan key={i}>
                {i > 0 && <tspan className="sd-x"> × </tspan>}
                <tspan style={{ fill: axisColor(i) }}>{v}</tspan>
              </tspan>
            ))}
      </text>
      <text x={fx + W / 2} y={fy + H + DIM_B + 36} textAnchor="middle" className="sd-size">
        {t.columns ? <title>{t.columns.map((c) => `${c.name} (${c.dtype})`).join("\n")}</title> : null}
        {t.columns ? columnList(t) : `${n} value${n === 1 ? "" : "s"}`}
      </text>
    </g>
  );
}

/** "5 bars", "24 vertices": what a figure drew, by kind. */
function markSummary(t: TensorData): string {
  const counts = new Map<string, number>();
  t.figure!.marks.forEach((m) => counts.set(m.name ?? m.kind, (counts.get(m.name ?? m.kind) ?? 0) + 1));
  const word: Record<string, [string, string]> = {
    bar: ["bar", "bars"], point: ["point", "points"], vertex: ["vertex", "vertices"], cell: ["cell", "cells"],
    shape: ["shape", "shapes"], area: ["area", "areas"], text: ["label", "labels"], wedge: ["wedge", "wedges"],
    span: ["span", "spans"], polygon: ["polygon", "polygons"], level: ["level", "levels"], hexagon: ["hexagon", "hexagons"],
    segment: ["segment", "segments"],
  };
  return [...counts].map(([k, n]) => `${n} ${(word[k] ?? [k, `${k}s`])[n === 1 ? 0 : 1]}`).join(", ");
}

/**
 * A matplotlib figure in the shape diagram: a to-scale sketch of the figure with its axes boxes and
 * every mark, each coloured by the input it comes from; the size in pixels on its edges (width below,
 * height on the left), then what was drawn and how: "5 bars" · "1 × 1 axes · 5 × 3.4 in at 100 dpi".
 */
function FigureGlyph({ l, x, y, fill }: { l: Layout; x: number; y: number; fill: (flat: number) => string }) {
  const fig = l.t.figure!;
  const fx = x + FIG_L;
  const W = FIG_W;
  const H = l.cs;
  const k = W / fig.width; // figure points -> diagram units
  const [rows, cols] = fig.grid;
  return (
    <g>
      <text x={fx + W / 2} y={y - 6} textAnchor="middle" className="sd-name">
        {l.t.name}
      </text>
      <rect x={fx} y={y} width={W} height={H} rx={3} fill="var(--surface)" stroke="var(--text)" strokeWidth={1.2} />
      {fig.axes.map((a, i) => (
        <rect key={i} x={fx + a.box.x * k} y={y + a.box.y * k} width={a.box.w * k} height={a.box.h * k}
              fill="none" stroke="var(--text-2)" strokeWidth={0.8} />
      ))}
      {fig.marks.map((m, f) => {
        const b = m.box;
        const c = `color-mix(in oklab, ${fill(f)} 70%, var(--surface))`;
        if (m.clipped || m.kind === "text") return null;
        if ("d" in b)
          return (
            <path key={f} d={b.d} transform={`translate(${fx} ${y}) scale(${k})`} fill={m.kind === "area" || m.kind === "shape" ? c : "none"}
                  stroke={m.kind === "area" || m.kind === "shape" ? "var(--text)" : c} strokeWidth={0.6 / k} />
          );
        return "w" in b ? (
          <rect key={f} x={fx + b.x * k} y={y + b.y * k} width={Math.max(b.w * k, 1)} height={Math.max(b.h * k, 1)}
                fill={c} stroke="var(--text)" strokeWidth={0.4} />
        ) : (
          <circle key={f} cx={fx + b.cx * k} cy={y + b.cy * k} r={Math.max(1.6, Math.min(3.5, b.r * k))} fill={c} stroke="var(--text)" strokeWidth={0.4} />
        );
      })}
      <DimLine x1={fx} y1={y + H + 10} x2={fx + W} y2={y + H + 10} label={`${fig.pixels[0]} px`} color={axisColor(1)} side="below" />
      <DimLine x1={fx - 10} y1={y} x2={fx - 10} y2={y + H} label={`${fig.pixels[1]} px`} color={axisColor(0)} side="left" />
      <text x={fx + W / 2} y={y + H + DIM_B + 20} textAnchor="middle" className="sd-shape">
        {markSummary(l.t)}
      </text>
      <text x={fx + W / 2} y={y + H + DIM_B + 36} textAnchor="middle" className="sd-size">
        <title>figsize × dpi = pixels</title>
        {rows} × {cols} axes · {fig.figsize[0]} × {fig.figsize[1]} in at {fig.dpi} dpi
      </text>
    </g>
  );
}

/** pandas: the column names under a table's grid (shortened to fit), instead of "N values". */
function columnList(t: TensorData): string {
  const names = (t.columns ?? []).map((c) => c.name || t.name);
  let text = names.join(", ");
  if (text.length > 26) {
    const kept: string[] = [];
    for (const n of names) {
      if ([...kept, n].join(", ").length > 22) break;
      kept.push(n);
    }
    text = `${kept.join(", ")}, +${names.length - kept.length}`;
  }
  return text;
}

/** A measured edge: a line with end ticks and the size written beside it. */
function DimLine({
  x1,
  y1,
  x2,
  y2,
  label,
  color,
  side,
}: {
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  label: string;
  color: string;
  side: "below" | "left" | "right";
}) {
  const len = Math.hypot(x2 - x1, y2 - y1) || 1;
  const nx = -(y2 - y1) / len; // unit normal for the end ticks
  const ny = (x2 - x1) / len;
  const t = 3.5;
  const mx = (x1 + x2) / 2;
  const my = (y1 + y2) / 2;
  const lx = side === "left" ? mx - 6 : side === "right" ? mx + 7 : mx;
  const ly = side === "below" ? my + 13 : side === "right" ? my + 4 : my + 4;
  return (
    <g style={{ stroke: color, fill: color }}>
      <line x1={x1} y1={y1} x2={x2} y2={y2} strokeWidth={1.2} />
      <line x1={x1 - nx * t} y1={y1 - ny * t} x2={x1 + nx * t} y2={y1 + ny * t} strokeWidth={1.2} />
      <line x1={x2 - nx * t} y1={y2 - ny * t} x2={x2 + nx * t} y2={y2 + ny * t} strokeWidth={1.2} />
      <text
        x={lx}
        y={ly}
        textAnchor={side === "left" ? "end" : side === "right" ? "start" : "middle"}
        className="sd-dim"
        style={{ stroke: "none" }}
      >
        {label}
      </text>
    </g>
  );
}

function dims(shape: number[]) {
  return <span className="sd-dims">({shape.join(", ")}{shape.length === 1 ? "," : ""})</span>;
}

function shapesSentence(inputs: TensorData[], outputs: TensorData[]) {
  const f = (t: TensorData) => `${t.name} ${t.shape.join("x") || "scalar"}`;
  return `${inputs.map(f).join(", ")} to ${outputs.map(f).join(", ")}`;
}

// ---- this setup vs. compare parameters ---------------------------------------------------

const paramsText = (op: OpSpec, params: Record<string, ParamValue>) =>
  op.params.map((p) => paramLabel(p.name, params[p.name])).join(", ");

/**
 * The shape diagram with a "Compare parameters" mode: one small diagram per
 * value of each key parameter (others held at their current values), so e.g.
 * cat dim=0 and dim=1, or sum keepdim=False/True, sit side by side.
 */
export function ShapePanel({
  result,
  op,
  backend,
  inputs,
  params,
  seed,
  onApply,
}: {
  result: RunResult;
  op: OpSpec;
  backend: string;
  inputs: Record<string, InputRequest> | null;
  params: Record<string, ParamValue>;
  seed: number;
  onApply: (name: string, v: ParamValue) => void;
}) {
  const [mode, setMode] = usePersistentState<"single" | "compare">("flowviz.shapeMode", "single");
  const rank = result.tensors.find((t) => t.role === "input")?.rank ?? 1;
  const groups = paramGroups(op, rank);

  return (
    <section className="shape-panel">
      <div className="shape-head">
        <h3>Shape &amp; size</h3>
        {groups.length > 0 && (
          <div className="seg" role="group" aria-label="Diagram mode">
            <button className={mode === "single" ? "on" : ""} onClick={() => setMode("single")}>
              This setup
            </button>
            <button className={mode === "compare" ? "on" : ""} onClick={() => setMode("compare")}>
              Compare parameters
            </button>
          </div>
        )}
      </div>
      {mode === "compare" && groups.length > 0 && inputs ? (
        <ParamCompare op={op} backend={backend} inputs={inputs} params={params} seed={seed} rank={rank} onApply={onApply} />
      ) : (
        <ShapeDiagram result={result} opName={op.name} paramText={paramsText(op, params)} />
      )}
    </section>
  );
}

type Variant = { result: RunResult } | { error: string } | null;

function ParamCompare({
  op,
  backend,
  inputs,
  params,
  seed,
  rank,
  onApply,
}: {
  op: OpSpec;
  backend: string;
  inputs: Record<string, InputRequest>;
  params: Record<string, ParamValue>;
  seed: number;
  rank: number;
  onApply: (name: string, v: ParamValue) => void;
}) {
  const groups = paramGroups(op, rank);
  const [variants, setVariants] = useState<Record<string, Variant>>({});
  const key = JSON.stringify([op.name, inputs, params, seed]);

  useEffect(() => {
    let live = true;
    const ctrl = new AbortController();
    setVariants({});
    for (const g of groups)
      for (const v of g.options) {
        const id = paramLabel(g.name, v);
        api
          .run({ backend, op: op.name, inputs, params: { ...params, [g.name]: v }, seed }, ctrl.signal)
          .then((result) => live && setVariants((prev) => ({ ...prev, [id]: { result } })))
          .catch((e) => live && e.name !== "AbortError" && setVariants((prev) => ({ ...prev, [id]: { error: e.message } })));
      }
    return () => {
      live = false;
      ctrl.abort();
    };
  }, [key]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div className="compare">
      {groups.map((g) => (
        <div key={g.name} className="compare-group">
          <div className="compare-title">
            <code>{g.name}</code>
            <span className="muted"> — other parameters as they are now</span>
          </div>
          <div className="compare-grid">
            {g.options.map((v) => {
              const id = paramLabel(g.name, v);
              const variant = variants[id];
              const current = String(params[g.name]) === String(v);
              const out = variant && "result" in variant ? variant.result.tensors.filter((t) => t.role === "output") : [];
              return (
                <button
                  key={id}
                  className={`compare-card${current ? " current" : ""}${variant && "error" in variant ? " invalid" : ""}`}
                  onClick={() => onApply(g.name, v)}
                  title={current ? "Current setting" : `Use ${id}`}
                >
                  <div className="compare-label">
                    <code>{id}</code>
                    {current && <span className="compare-now">current</span>}
                    {out.length > 0 && (
                      <span className="compare-shape">
                        → {out.map((t) => `(${t.shape.join(", ")}${t.shape.length === 1 ? "," : ""})`).join(" ")}
                      </span>
                    )}
                  </div>
                  {!variant ? (
                    <div className="compare-loading muted">running…</div>
                  ) : "error" in variant ? (
                    <div className="compare-error">
                      <b>Not valid here</b>
                      <span>{variant.error}</span>
                    </div>
                  ) : (
                    <ShapeDiagram result={variant.result} opName={op.name} paramText={id} compact />
                  )}
                </button>
              );
            })}
          </div>
        </div>
      ))}
    </div>
  );
}

// ---- diagrams for lesson / syntax setups -------------------------------------------------

/** Run a (partial) lesson/syntax setup and return its result, or "error". */
export function useSetupResult(backend: string, op: string, setup: Setup): RunResult | "error" | null {
  const [result, setResult] = useState<RunResult | "error" | null>(null);
  const key = JSON.stringify(setup);
  useEffect(() => {
    let live = true;
    const ctrl = new AbortController();
    setResult(null);
    api
      .run(
        // Setups are partial input specs; the backend fills in defaults.
        { backend, op, inputs: setup.inputs as Record<string, InputRequest>, params: setup.params ?? {}, seed: 0 },
        ctrl.signal,
      )
      .then((r) => live && setResult(r))
      .catch((e) => live && e.name !== "AbortError" && setResult("error"));
    return () => {
      live = false;
      ctrl.abort();
    };
  }, [backend, op, key]); // eslint-disable-line react-hooks/exhaustive-deps
  return result;
}

export function setupParamText(setup: Setup): string {
  return Object.entries(setup.params ?? {})
    .map(([k, v]) => `${k}=${v === null ? "None" : Array.isArray(v) ? `(${v.join(", ")})` : String(v)}`)
    .join(", ");
}

/** Shape diagram for a lesson/syntax setup (fetches its run). */
export function SetupShape({
  backend,
  op,
  setup,
  mystery = false,
}: {
  backend: string;
  op: string;
  setup: Setup;
  mystery?: boolean;
}) {
  const result = useSetupResult(backend, op, setup);
  if (result === "error") return null;
  if (!result) return <div className="compare-loading muted">…</div>;
  return <ShapeDiagram result={result} opName={op} paramText={setupParamText(setup)} compact mystery={mystery} />;
}
