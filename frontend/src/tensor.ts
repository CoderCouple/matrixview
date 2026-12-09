// Frontend half of docs/TENSOR_MODEL.md. Every tensor on screen goes through
// these types and helpers, so scalars, vectors, matrices and N-d tensors are
// addressed, formatted and coloured the same way.

export type DtypeKind = "float" | "int" | "uint" | "bool" | "mixed";
export type TensorKind = "scalar" | "vector" | "matrix" | "tensor" | "table" | "series";
export type Special = "nan" | "inf" | "-inf" | "missing";

export interface TensorData {
  id: string; // i<k> inputs, o<k> outputs
  role: "input" | "output";
  name: string;
  shape: number[];
  rank: number;
  kind: TensorKind;
  dtype: string;
  dtypeKind: DtypeKind;
  size: number;
  strides: number[];
  data: (number | boolean | string | null)[]; // flat, row-major (strings: pandas text/date cells)
  special: Record<string, Special>;
  stats: { min: number | null; max: number | null; hasNegative: boolean; nonFinite: number };
  // pandas tables / series only:
  columns?: { name: string; dtype: string }[];
  index?: { name: string | null; labels: (string | number | boolean)[]; default: boolean };
}

/** [outId, outFlat, inId, inFlat]: output element reads input element. */
export type Edge = [string, number, string, number];

/** One node of a per-element calculation (backend explain.py). `v` is its value. */
export interface ExprNode {
  op: "ref" | "const" | "text" | "sum" | "mul" | "sub" | "div" | "pow" | "neg" | "call" | "where" | "gt" | "pick";
  v: number | boolean | string; // string only for "nan" / "inf" / "-inf"
  args?: ExprNode[];
  t?: string;
  flat?: number;
  fn?: string;
  text?: string;
  dim?: number;
}

export interface Explain {
  rule: string;
  items: Record<string, (ExprNode | null)[]> | null; // output id -> per-element expression
  note: string | null;
}

export interface RunResult {
  version: 1;
  backend: string;
  op: string;
  code: string;
  tensors: TensorData[];
  edges: Edge[];
  traceNote: string | null;
  explain: Explain;
}

// ---- addressing (§1) ---------------------------------------------------------

export function coordsOf(t: TensorData, flat: number): number[] {
  return t.shape.map((dim, d) => Math.floor(flat / t.strides[d]) % dim);
}

export function flatOf(t: TensorData, coords: number[]): number {
  return coords.reduce((acc, c, d) => acc + c * t.strides[d], 0);
}

export function label(t: TensorData, flat: number): string {
  if (t.index && t.columns) {
    const ncol = t.kind === "series" ? 1 : t.columns.length;
    const row = t.index.labels[Math.floor(flat / ncol)];
    const r = typeof row === "string" ? `'${row}'` : String(row);
    return t.kind === "series" ? `${t.name}[${r}]` : `${t.name}.loc[${r}, '${t.columns[flat % ncol].name}']`;
  }
  return t.rank === 0 ? t.name : `${t.name}[${coordsOf(t, flat).join(", ")}]`;
}

// ---- formatting (§4) ---------------------------------------------------------

const SPECIAL_TEXT: Record<Special, string> = { nan: "NaN", inf: "∞", "-inf": "−∞", missing: "None" };

/** One formatter per tensor so every cell of a tensor uses the same format. */
export function makeFormatter(t: TensorData): (flat: number) => string {
  const special = (flat: number) => t.special[String(flat)];
  if (t.dtypeKind === "bool") return (f) => (t.data[f] ? "T" : "F");
  if (t.dtypeKind !== "float") return (f) => String(t.data[f]);

  const finite = t.data.filter((v): v is number => typeof v === "number");
  const maxAbs = Math.max(0, ...finite.map(Math.abs));
  const minNonZero = Math.min(Infinity, ...finite.filter((v) => v !== 0).map(Math.abs));

  let fmt: (v: number) => string;
  if (finite.every(Number.isInteger) && maxAbs < 1e6) {
    fmt = (v) => v.toFixed(0);
  } else if (maxAbs >= 1e4 || minNonZero < 1e-3) {
    fmt = (v) => (v === 0 ? "0" : v.toExponential(2));
  } else {
    const decimals = maxAbs >= 100 ? 2 : maxAbs >= 1 ? 3 : 4;
    fmt = (v) => v.toFixed(decimals);
  }
  return (f) => {
    const s = special(f);
    return s ? SPECIAL_TEXT[s] : fmt(t.data[f] as number).replace("-", "−");
  };
}

/** Full-precision text for tooltips and the trace panel. */
export function rawValue(t: TensorData, flat: number): string {
  const s = t.special[String(flat)];
  if (s) return SPECIAL_TEXT[s];
  const v = t.data[flat];
  return typeof v === "boolean" ? (v ? "True" : "False") : String(v);
}

// ---- colour (§4) -------------------------------------------------------------

/**
 * Background for a cell as a CSS colour. Mixes the heat tokens into the cell
 * background so it works in light and dark themes.
 */
export function cellColor(t: TensorData, flat: number): string | undefined {
  if (t.special[String(flat)]) return undefined; // hatched via CSS class
  const v = t.data[flat];
  if (t.dtypeKind === "bool") return v ? mix("--heat-pos", 55) : undefined;

  const { min, max, hasNegative } = t.stats;
  if (min === null || max === null || typeof v !== "number") return undefined;

  if (hasNegative) {
    const bound = Math.max(Math.abs(min), Math.abs(max)) || 1;
    const amount = (Math.abs(v) / bound) * 70;
    return mix(v < 0 ? "--heat-neg" : "--heat-pos", amount);
  }
  if (max === min) return mix("--heat-pos", 18);
  return mix("--heat-pos", 6 + ((v - min) / (max - min)) * 64);
}

function mix(token: string, pct: number): string {
  return `color-mix(in oklab, var(${token}) ${pct.toFixed(1)}%, var(--cell-bg))`;
}

// ---- axes (§3) ---------------------------------------------------------------

/** Consistent colour per axis index, used on shape badges, headers and tile labels. */
export function axisColor(axis: number): string {
  return `var(--axis-${axis % 6})`;
}

export function shapeText(shape: number[]): string {
  return `(${shape.join(", ")}${shape.length === 1 ? "," : ""})`;
}
