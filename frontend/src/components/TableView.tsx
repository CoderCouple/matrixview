import { useMemo } from "react";
import { axisColor, label, rawValue, type TensorData } from "../tensor";
import { keyOf, type Highlight } from "../trace";

/**
 * A pandas DataFrame / Series: row index labels down the side, column names (with
 * their dtype) on top, and cells that may be numbers, text, dates or missing.
 * Cells carry the same data-tid / data-flat / mark classes as TensorView cells,
 * so tracing, hover and animation work unchanged.
 */

const DTYPE_SHORT: Record<string, string> = {
  int64: "int", float64: "float", bool: "bool", object: "object", str: "str", string: "str", category: "cat",
};
const shortDtype = (d: string) => (d.startsWith("datetime64") ? "datetime" : DTYPE_SHORT[d] ?? d);

function mix(token: string, pct: number) {
  return `color-mix(in srgb, var(${token}) ${pct.toFixed(0)}%, var(--cell-bg))`;
}

/** Per-column number formatting and heat, so `units` and `price` don't share one scale. */
function useColumns(t: TensorData) {
  return useMemo(() => {
    const ncol = t.kind === "series" ? 1 : t.columns?.length ?? 1;
    const cols = Array.from({ length: ncol }, (_, c) => {
      const vals: number[] = [];
      for (let r = 0; r * ncol + c < t.size; r++) {
        const v = t.data[r * ncol + c];
        if (typeof v === "number") vals.push(v);
      }
      const ints = vals.every(Number.isInteger);
      const decimals = ints ? 0 : Math.min(3, Math.max(1, ...vals.map((v) => (String(v).split(".")[1] ?? "").length)));
      return { min: Math.min(...vals), max: Math.max(...vals), decimals, numeric: vals.length > 0 };
    });
    return { ncol, cols };
  }, [t]);
}

export function TableBody({ t, highlight }: { t: TensorData; highlight: Highlight }) {
  const { ncol, cols } = useColumns(t);
  const nrow = t.shape[0] ?? 1;
  const columns = t.columns ?? [];
  const index = t.index;

  const text = (flat: number) => {
    if (t.special[String(flat)]) return t.special[String(flat)] === "nan" ? "NaN" : "None";
    const v = t.data[flat];
    if (typeof v === "number") return v.toFixed(cols[flat % ncol].decimals);
    if (typeof v === "boolean") return v ? "True" : "False";
    return String(v);
  };
  const color = (flat: number) => {
    const v = t.data[flat];
    const col = cols[flat % ncol];
    if (typeof v === "boolean") return v ? mix("--heat-pos", 45) : undefined;
    if (typeof v !== "number" || t.special[String(flat)]) return undefined;
    if (col.max === col.min) return mix("--heat-pos", 14);
    return mix("--heat-pos", 6 + ((v - col.min) / (col.max - col.min)) * 50);
  };

  const cell = (flat: number, edge: string) => {
    const mark = highlight.marks.get(keyOf(t.id, flat));
    const masked = highlight.masked?.has(keyOf(t.id, flat));
    const isText = typeof t.data[flat] === "string";
    const cls = ["cell", "tcell", edge, t.special[String(flat)] && "cell-special", isText && "tcell-text", mark && `mark-${mark}`, masked && "cell-masked"]
      .filter(Boolean)
      .join(" ");
    return (
      <div
        key={flat}
        className={cls}
        data-tid={t.id}
        data-flat={flat}
        style={{ background: mark === "pending" || masked ? undefined : color(flat) }}
        title={`${label(t, flat)} = ${rawValue(t, flat)}`}
      >
        {masked ? "?" : mark === "pending" ? "" : text(flat)}
      </div>
    );
  };

  const items = [
    <div key="dim-corner" className="hdr corner" />,
    <div key="corner" className="hdr corner idx-name">
      {index?.name ?? ""}
    </div>,
  ];
  for (let c = 0; c < ncol; c++) {
    const col = columns[c];
    items.push(
      <div key={`c${c}`} className="hdr col-hdr tcol" style={{ color: axisColor(1) }}>
        <span className="tcol-name">{t.kind === "series" ? col?.name || t.name : col?.name}</span>
        <span className="tcol-dtype">{shortDtype(col?.dtype ?? "")}</span>
      </div>,
    );
  }
  items.push(
    <div key="dv" className="dim dim-v" style={{ color: axisColor(0), gridColumn: 1, gridRow: `2 / span ${nrow}` }} aria-hidden>
      <span>{nrow}</span>
    </div>,
  );
  for (let r = 0; r < nrow; r++) {
    const lab = index?.labels[r] ?? r;
    items.push(
      <div key={`r${r}`} className={`hdr row-hdr trow${index?.default ? " trow-default" : ""}`} style={{ color: axisColor(0) }}>
        {String(lab)}
      </div>,
    );
    for (let c = 0; c < ncol; c++) {
      const edge = [r === 0 && "r0", r === nrow - 1 && "rl", c === 0 && "c0", c === ncol - 1 && "cl"].filter(Boolean).join(" ");
      items.push(cell(r * ncol + c, edge));
    }
  }
  if (t.kind !== "series")
    items.push(
      <div key="dh" className="dim dim-h" style={{ color: axisColor(1), gridColumn: `3 / span ${ncol}`, gridRow: nrow + 2 }} aria-hidden>
        <span>{ncol}</span>
      </div>,
    );

  if (t.size === 0) return <div className="empty">empty ({nrow} rows)</div>;
  return (
    <div className="tile mtile ttable" style={{ gridTemplateColumns: `auto auto repeat(${ncol}, minmax(var(--cell-w), auto))` }}>
      {items}
    </div>
  );
}

/** "6 rows × 5 columns" in the axis colours. */
export function TableShape({ t }: { t: TensorData }) {
  const rows = t.shape[0] ?? 0;
  if (t.kind === "series")
    return (
      <span>
        <span style={{ color: axisColor(0) }}>{rows}</span> row{rows === 1 ? "" : "s"}
      </span>
    );
  const cols = t.shape[1] ?? 0;
  return (
    <span>
      <span style={{ color: axisColor(0) }}>{rows}</span> rows <span className="foot-x">×</span>{" "}
      <span style={{ color: axisColor(1) }}>{cols}</span> columns
    </span>
  );
}
