// Turns RunResult.edges into lookups and the highlight states of
// docs/TENSOR_MODEL.md §4: focus (current element), source (elements it reads /
// is read by), pending (output not yet built during animation), and everything
// else dimmed while something is focused.

import { termsOf } from "./expr";
import type { Edge, RunResult, TensorData } from "./tensor";

export interface ElementRef {
  tid: string;
  flat: number;
}

export type Mark = "focus" | "source" | "term" | "pending";

export const keyOf = (tid: string, flat: number) => `${tid}:${flat}`;

export interface TraceIndex {
  reads: Map<string, ElementRef[]>; // output element -> inputs it reads
  readBy: Map<string, ElementRef[]>; // input element -> outputs that read it
}

export function buildIndex(edges: Edge[]): TraceIndex {
  const reads = new Map<string, ElementRef[]>();
  const readBy = new Map<string, ElementRef[]>();
  for (const [oid, of, iid, inf] of edges) {
    push(reads, keyOf(oid, of), { tid: iid, flat: inf });
    push(readBy, keyOf(iid, inf), { tid: oid, flat: of });
  }
  return { reads, readBy };
}

function push<K, V>(map: Map<K, V[]>, key: K, value: V) {
  const list = map.get(key);
  if (list) list.push(value);
  else map.set(key, [value]);
}

/** Elements linked to `focus`: what it reads (output) or what reads it (input). */
export function linkedTo(index: TraceIndex, focus: ElementRef): ElementRef[] {
  const map = focus.tid.startsWith("o") ? index.reads : index.readBy;
  return map.get(keyOf(focus.tid, focus.flat)) ?? [];
}

export interface Step extends ElementRef {
  term: number | null; // term-by-term mode: which term of the calculation
}

export type Detail = "element" | "term";

/**
 * Animation order: every output element, output by output, row-major. In
 * "term" detail each element is expanded into the top-level terms of its
 * calculation (a sum's addends, a product's factors).
 */
export function animationSteps(result: RunResult, detail: Detail): Step[] {
  const steps: Step[] = [];
  for (const t of result.tensors) {
    if (t.role !== "output") continue;
    for (let flat = 0; flat < t.size; flat++) {
      const node = result.explain.items?.[t.id]?.[flat];
      const n = detail === "term" && node ? termsOf(node).length : 1;
      for (let term = 0; term < n; term++) steps.push({ tid: t.id, flat, term: n > 1 ? term : null });
    }
  }
  return steps;
}

export interface Highlight {
  active: boolean; // something is focused -> dim unmarked cells
  marks: Map<string, Mark>;
  masked?: Set<string>; // cells shown as "?" (not computed yet in the Animate tab)
}

/**
 * Describe a set of elements of one tensor compactly: a[0, :] for a full row,
 * b[:, 1] for a column, x[0:2, 1:3] for a window; null if it isn't a grid.
 */
export function compactRefs(t: TensorData, flats: number[]): string | null {
  if (flats.length === 0) return null;
  if (t.rank === 0) return t.name;
  const coords = flats.map((f) => t.shape.map((dim, d) => Math.floor(f / t.strides[d]) % dim));
  const parts: string[] = [];
  let product = 1;
  for (let d = 0; d < t.rank; d++) {
    const vals = [...new Set(coords.map((c) => c[d]))].sort((a, b) => a - b);
    product *= vals.length;
    const contiguous = vals[vals.length - 1] - vals[0] === vals.length - 1;
    if (vals.length === 1) parts.push(String(vals[0]));
    else if (vals.length === t.shape[d]) parts.push(":");
    else if (contiguous) parts.push(`${vals[0]}:${vals[vals.length - 1] + 1}`);
    else return null;
  }
  return product === new Set(flats).size ? `${t.name}[${parts.join(", ")}]` : null;
}

export function computeHighlight(
  focus: ElementRef | null,
  sources: ElementRef[],
  termRefs: ElementRef[],
  steps: Step[],
  step: number | null,
): Highlight {
  const marks = new Map<string, Mark>();
  if (step !== null) {
    const cur = steps[step];
    for (let k = step + 1; k < steps.length; k++) {
      const s = steps[k];
      if (s.tid !== cur?.tid || s.flat !== cur?.flat) marks.set(keyOf(s.tid, s.flat), "pending");
    }
  }
  if (!focus) return { active: false, marks };
  for (const s of sources) marks.set(keyOf(s.tid, s.flat), "source");
  for (const s of termRefs) marks.set(keyOf(s.tid, s.flat), "term");
  marks.set(keyOf(focus.tid, focus.flat), "focus");
  return { active: true, marks };
}

/** Group linked elements by tensor, keeping tensor order, for the trace panel. */
export function groupByTensor(tensors: TensorData[], refs: ElementRef[]): [TensorData, number[]][] {
  return tensors
    .map((t) => [t, refs.filter((r) => r.tid === t.id).map((r) => r.flat)] as [TensorData, number[]])
    .filter(([, flats]) => flats.length > 0);
}
