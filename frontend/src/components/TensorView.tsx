import { useMemo, type ReactNode } from "react";
import {
  axisColor,
  cellColor,
  flatOf,
  label,
  makeFormatter,
  rawValue,
  shapeText,
  type TensorData,
} from "../tensor";
import { keyOf, type Highlight } from "../trace";
import { FigureBody, FigureShape } from "./FigureView";
import { TableBody, TableShape } from "./TableView";

/**
 * Renders any tensor with the layout rules of docs/TENSOR_MODEL.md §3:
 * scalar = cell, vector = row, matrix = grid, rank >= 3 = nested matrix tiles
 * (axis -3 horizontal, -4 vertical, alternating outward).
 */
export function TensorView({
  tensor: t,
  highlight,
  color,
  badge,
}: {
  tensor: TensorData;
  highlight: Highlight;
  color?: string; // per-tensor accent (Animate tab), used for its name and highlighted cells
  badge?: string | null; // e.g. "a[0, :]": the part of this tensor in use right now
}) {
  const format = useMemo(() => makeFormatter(t), [t]);

  const cell = (flat: number, edge = "") => {
    const special = t.special[String(flat)];
    const mark = highlight.marks.get(keyOf(t.id, flat));
    const masked = highlight.masked?.has(keyOf(t.id, flat));
    const cls = ["cell", edge, special && "cell-special", mark && `mark-${mark}`, masked && "cell-masked"]
      .filter(Boolean)
      .join(" ");
    return (
      <div
        key={flat}
        className={cls}
        data-tid={t.id}
        data-flat={flat}
        style={{ background: mark === "pending" || masked ? undefined : cellColor(t, flat) }}
        title={`${label(t, flat)} = ${rawValue(t, flat)}  ·  flat ${flat}`}
      >
        {masked ? "?" : mark === "pending" ? "" : format(flat)}
      </div>
    );
  };

  // A matrix tile over the last two axes, drawn like the shape diagrams: joined
  // cells with a solid outline, index headers, and a dimension line per axis.
  // Vectors are a 1-row tile with only the column dimension.
  const tile = (prefix: number[]) => {
    const isVector = t.rank === 1;
    const rows = isVector ? 1 : t.shape[t.rank - 2];
    const cols = t.shape[t.rank - 1];
    const rowAxis = t.rank - 2;
    const colAxis = t.rank - 1;
    const items: ReactNode[] = [
      <div key="dc" className="hdr corner" />,
      <div key="hc" className="hdr corner" />,
    ];
    for (let c = 0; c < cols; c++)
      items.push(
        <div key={`c${c}`} className="hdr col-hdr" style={{ color: axisColor(colAxis) }}>
          {c}
        </div>,
      );
    if (!isVector)
      items.push(
        <DimLine key="dv" vertical size={rows} color={axisColor(rowAxis)} style={{ gridColumn: 1, gridRow: `2 / span ${rows}` }} />,
      );
    for (let r = 0; r < rows; r++) {
      if (isVector) items.push(<div key={`d${r}`} />);
      items.push(
        <div key={`r${r}`} className="hdr row-hdr" style={{ color: isVector ? undefined : axisColor(rowAxis) }}>
          {isVector ? "" : r}
        </div>,
      );
      for (let c = 0; c < cols; c++) {
        const edge = [r === 0 && "r0", r === rows - 1 && "rl", c === 0 && "c0", c === cols - 1 && "cl"].filter(Boolean).join(" ");
        items.push(cell(flatOf(t, isVector ? [c] : [...prefix, r, c]), edge));
      }
    }
    items.push(
      <DimLine key="dh" size={cols} color={axisColor(colAxis)} style={{ gridColumn: `3 / span ${cols}`, gridRow: rows + 2 }} />,
    );
    return (
      <div className="tile mtile" style={{ gridTemplateColumns: `auto auto repeat(${cols}, minmax(var(--cell-w), auto))` }}>
        {items}
      </div>
    );
  };

  // Recursively lay out leading axes around matrix tiles; each block of tiles gets
  // its own dimension line (below a horizontal block, left of a vertical one).
  const block = (prefix: number[]): ReactNode => {
    const axis = prefix.length;
    if (t.rank - axis <= 2) return tile(prefix);
    const horizontal = (t.rank - 3 - axis) % 2 === 0;
    const items = (
      <div className={`block ${horizontal ? "block-h" : "block-v"}`}>
        {Array.from({ length: t.shape[axis] }, (_, i) => {
          const idx = [...prefix, i];
          return (
            <div key={i} className="block-item">
              {t.rank - idx.length === 2 && <TileLabel shape={t.shape} prefix={idx} />}
              {block(idx)}
            </div>
          );
        })}
      </div>
    );
    const dim = <DimLine vertical={!horizontal} size={t.shape[axis]} color={axisColor(axis)} />;
    return horizontal ? (
      <div className="block-wrap block-wrap-h">
        {items}
        {dim}
      </div>
    ) : (
      <div className="block-wrap block-wrap-v">
        {dim}
        {items}
      </div>
    );
  };

  const isTable = t.kind === "table" || t.kind === "series";
  const isFigure = t.kind === "figure" && !!t.figure;
  let body: ReactNode;
  if (isFigure) body = <FigureBody t={t} highlight={highlight} />;
  else if (isTable) body = <TableBody t={t} highlight={highlight} />;
  else if (t.size === 0) body = <div className="empty">empty</div>;
  else if (t.rank === 0) body = <div className="scalar">{cell(0, "r0 rl c0 cl")}</div>;
  else body = block([]);

  return (
    <figure
      className={`tensor tensor-${t.role}${isFigure ? " tensor-figure" : ""}${highlight.active ? " tracing" : ""}`}
      style={color ? ({ "--tcolor": color } as React.CSSProperties) : undefined}
    >
      <figcaption>
        <span className="tensor-name">{t.name}</span>
        <span className="tensor-meta">
          {isFigure ? "Figure" : t.kind === "table" ? "DataFrame" : t.kind === "series" ? `Series · ${t.dtype}` : `${t.kind} · ${t.dtype}`}
        </span>
        {badge && (
          <span className="tensor-badge" key={badge}>
            {badge}
          </span>
        )}
      </figcaption>
      <div className="tensor-body">{body}</div>
      <div className="tensor-foot">
        <span className="foot-shape" title={t.shape.map((v, i) => `dim ${i}: ${v}`).join("\n")}>
          {isFigure ? (
            <FigureShape t={t} />
          ) : isTable ? (
            <TableShape t={t} />
          ) : t.rank === 0
            ? "scalar"
            : t.shape.map((v, i) => (
                <span key={i}>
                  {i > 0 && <span className="foot-x"> × </span>}
                  <span style={{ color: axisColor(i) }}>{v}</span>
                </span>
              ))
          }
        </span>
        {!isFigure && (
          <span className="foot-size">
            {t.size} {isTable ? "cell" : "value"}{t.size === 1 ? "" : "s"}
          </span>
        )}
      </div>
    </figure>
  );
}

export function ShapeBadge({ shape }: { shape: number[] }) {
  if (shape.length === 0) return <span className="shape">()</span>;
  return (
    <span className="shape" title={shape.map((s, i) => `dim ${i}: ${s}`).join("\n")}>
      (
      {shape.map((s, i) => (
        <span key={i}>
          <span style={{ color: axisColor(i) }}>{s}</span>
          {i < shape.length - 1 ? ", " : shape.length === 1 ? "," : ""}
        </span>
      ))}
      )
    </span>
  );
}

function TileLabel({ shape, prefix }: { shape: number[]; prefix: number[] }) {
  return (
    <div className="tile-label" aria-label={shapeText(prefix)}>
      [
      {prefix.map((p, i) => (
        <span key={i} style={{ color: axisColor(i) }}>
          {p}
          {", "}
        </span>
      ))}
      {shape.slice(prefix.length).map(() => ":").join(", ")}]
    </div>
  );
}

/** A measured edge, as in the shape diagrams: a bracket with the axis size. */
function DimLine({
  size,
  color,
  vertical = false,
  style,
}: {
  size: number;
  color: string;
  vertical?: boolean;
  style?: React.CSSProperties;
}) {
  return (
    <div className={`dim ${vertical ? "dim-v" : "dim-h"}`} style={{ ...style, color }} aria-hidden>
      <span>{size}</span>
    </div>
  );
}
