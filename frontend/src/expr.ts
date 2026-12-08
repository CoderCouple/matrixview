// Pure helpers for per-element calculations (ExprNode trees from the backend).
// The math card renders the same tree three ways: symbolic (a[1,0]·b[0,1] + …),
// substituted (4·1 + …) and partial (4 + 15 + …), then the value.

import { label, type ExprNode, type TensorData } from "./tensor";
import type { ElementRef } from "./trace";

export const MAX_TERMS = 8;

/** Compact, readable number: integers as-is, else 4 significant digits. */
export function fmtNum(v: ExprNode["v"]): string {
  if (typeof v === "boolean") return v ? "True" : "False";
  if (typeof v === "string") return v === "nan" ? "NaN" : v === "inf" ? "∞" : "−∞";
  if (Number.isInteger(v)) return String(v).replace("-", "−");
  const abs = Math.abs(v);
  const s = abs !== 0 && (abs >= 1e5 || abs < 1e-4) ? v.toExponential(3) : String(Number(v.toPrecision(4)));
  return s.replace("-", "−");
}

const PREC: Partial<Record<ExprNode["op"], number>> = { where: 0, gt: 0.5, sum: 1, sub: 1, mul: 2, div: 2, neg: 3, pow: 4 };
export const prec = (n: ExprNode) => PREC[n.op] ?? 9;

/** Steps of an expression for term-by-term animation: top-level terms of a sum/product. */
export function termsOf(node: ExprNode): ExprNode[] {
  return (node.op === "sum" || node.op === "mul") && node.args && node.args.length > 1 ? node.args : [node];
}

export function refsIn(node: ExprNode, out: ElementRef[] = []): ElementRef[] {
  if (node.op === "ref") out.push({ tid: node.t!, flat: node.flat! });
  node.args?.forEach((a) => refsIn(a, out));
  return out;
}

/** Which of n items to show (with "…" gaps); keeps `focus` visible. */
export function visibleIndices(n: number, focus: number | null = null): (number | "gap")[] {
  if (n <= MAX_TERMS) return Array.from({ length: n }, (_, i) => i);
  const keep = new Set([0, 1, n - 1]);
  if (focus === null) keep.add(2).add(n - 2);
  else for (const i of [focus - 1, focus, focus + 1]) if (i >= 0 && i < n) keep.add(i);
  const out: (number | "gap")[] = [];
  let prev = -1;
  for (const i of [...keep].sort((a, b) => a - b)) {
    if (i > prev + 1) out.push("gap");
    out.push(i);
    prev = i;
  }
  return out;
}

const OPERATOR: Partial<Record<ExprNode["op"], string>> = { sum: " + ", mul: " · ", sub: " − ", div: " / " };

/**
 * Plain-text rendering.
 *  - "sym": inputs by name (a[1, 0])
 *  - "num": inputs replaced by their values
 *  - "partial": the root's children replaced by their values (one level evaluated)
 */
export function toText(node: ExprNode, mode: "sym" | "num" | "partial", tensors: TensorData[], depth = 0): string {
  if (mode === "partial" && depth === 1) return wrapNum(node.v);
  const rec = (n: ExprNode) => toText(n, mode, tensors, depth + 1);
  const wrap = (child: ExprNode, parent: ExprNode, right = false) => {
    const text = rec(child);
    const evaluated = mode === "partial" && depth === 0;
    if (evaluated) return text;
    const needs = prec(child) < prec(parent) || (right && prec(child) === prec(parent) && parent.op !== "sum" && parent.op !== "mul");
    return needs ? `(${text})` : text;
  };
  const args = node.args ?? [];

  switch (node.op) {
    case "ref":
      return mode === "sym" ? refLabel(node, tensors) : wrapNum(node.v);
    case "const":
      return node.text ?? wrapNum(node.v);
    case "text":
      return node.text ?? fmtNum(node.v);
    case "sum":
    case "mul":
      return visibleIndices(args.length)
        .map((i) => (i === "gap" ? `… (${args.length - MAX_TERMS + 3} more)` : wrap(args[i], node)))
        .join(OPERATOR[node.op]);
    case "sub":
    case "div":
      return `${wrap(args[0], node)}${OPERATOR[node.op]}${wrap(args[1], node, true)}`;
    case "pow":
      return `${wrap(args[0], node)}^${wrap(args[1], node, true)}`;
    case "neg":
      return `−${wrap(args[0], node)}`;
    case "gt":
      return `${wrap(args[0], node)} > ${wrap(args[1], node)}`;
    case "where":
      return `${rec(args[1])} if ${rec(args[0])} else ${rec(args[2])}`;
    case "call":
      return callText(node.fn!, args.map(rec), args.length);
    case "pick": {
      // x[1, index[1, 0]]  ->  x[1, 3]
      const [index, src] = args;
      const t = tensors.find((x) => x.id === src.t);
      if (!t || mode !== "sym") return wrapNum(src.v);
      const coords = label(t, src.flat!).slice(t.name.length + 1, -1).split(", ");
      coords[node.dim!] = refLabel(index, tensors);
      return `${t.name}[${coords.join(", ")}]`;
    }
  }
}

function callText(fn: string, args: string[], n: number): string {
  if (fn === "exp") return `e^${n === 1 && /^[\w.\[\], −]+$/.test(args[0]) ? args[0] : `(${args[0]})`}`;
  if (fn === "sqrt") return `√(${args.join(", ")})`;
  if (fn === "abs") return `|${args[0]}|`;
  if (fn === "log") return `ln(${args[0]})`;
  const shown = visibleIndices(args.length).map((i) => (i === "gap" ? "…" : args[i]));
  return `${fn}(${shown.join(", ")})`;
}

function wrapNum(v: ExprNode["v"]): string {
  const s = fmtNum(v);
  return s.startsWith("−") ? `(${s})` : s;
}

export function refLabel(node: ExprNode, tensors: TensorData[]): string {
  const t = tensors.find((x) => x.id === node.t);
  return t ? label(t, node.flat!) : "?";
}

/** Running result after the first `upto + 1` terms of a sum/product. */
export function runningValue(node: ExprNode, upto: number): number | null {
  const terms = termsOf(node).slice(0, upto + 1).map((t) => Number(t.v));
  if (terms.some(Number.isNaN)) return null;
  if (node.op === "sum") return terms.reduce((a, b) => a + b, 0);
  if (node.op === "mul") return terms.reduce((a, b) => a * b, 1);
  return Number(node.v);
}
