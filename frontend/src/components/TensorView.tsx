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

  const cell = (flat: number) => {
    const special = t.special[String(flat)];
    const mark = highlight.marks.get(keyOf(t.id, flat));
    const masked = highlight.masked?.has(keyOf(t.id, flat));
    const cls = ["cell", special && "cell-special", mark && `mark-${mark}`, masked && "cell-masked"].filter(Boolean).join(" ");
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

  // A matrix tile over the last two axes; `prefix` fixes all leading axes.
  // Vectors are a 1-row tile with no row header.
  const tile = (prefix: number[]) => {
    const isVector = t.rank === 1;
    const rows = isVector ? 1 : t.shape[t.rank - 2];
    const cols = t.shape[t.rank - 1];
    const rowAxis = t.rank - 2;
    const colAxis = t.rank - 1;
    const items: ReactNode[] = [<div key="corner" className="hdr corner" />];
    for (let c = 0; c < cols; c++) {
      items.push(
        <div key={`c${c}`} className="hdr col-hdr" style={{ color: axisColor(colAxis) }}>
          {c}
        </div>,
      );
    }
    for (let r = 0; r < rows; r++) {
      items.push(
        <div key={`r${r}`} className="hdr row-hdr" style={{ color: isVector ? undefined : axisColor(rowAxis) }}>
          {isVector ? "" : r}
        </div>,
      );
      for (let c = 0; c < cols; c++) {
        items.push(cell(flatOf(t, isVector ? [c] : [...prefix, r, c])));
      }
    }
    return (
      <div className="tile" style={{ gridTemplateColumns: `auto repeat(${cols}, minmax(var(--cell-w), auto))` }}>
        {items}
      </div>
    );
  };

  // Recursively lay out leading axes around matrix tiles.
  const block = (prefix: number[]): ReactNode => {
    const axis = prefix.length;
    if (t.rank - axis <= 2) return tile(prefix);
    const horizontal = (t.rank - 3 - axis) % 2 === 0;
    return (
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
  };

  let body: ReactNode;
  if (t.size === 0) body = <div className="empty">empty</div>;
  else if (t.rank === 0) body = <div className="scalar">{cell(0)}</div>;
  else body = block([]);

  return (
    <figure
      className={`tensor tensor-${t.role}${highlight.active ? " tracing" : ""}`}
      style={color ? ({ "--tcolor": color } as React.CSSProperties) : undefined}
    >
      <figcaption>
        <span className="tensor-name">{t.name}</span>
        <ShapeBadge shape={t.shape} />
        <span className="tensor-meta">
          {t.kind} · {t.dtype}
        </span>
        {badge && (
          <span className="tensor-badge" key={badge}>
            {badge}
          </span>
        )}
      </figcaption>
      <div className="tensor-body">{body}</div>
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
