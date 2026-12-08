import { useEffect, useMemo, useState } from "react";
import { api, type InputRequest, type OpSpec, type ParamSpec } from "../api";
import { cellColor, makeFormatter, type RunResult, type TensorData } from "../tensor";
import type { ParamValue } from "./Controls";

/**
 * "What does this parameter do?" — for each key parameter of an op:
 *   - a strip of small results, one per value, captioned in plain English
 *   - cells classed as kept (read from the input) / zeroed or filled (read nothing)
 *     / highlighted (op-specific, e.g. the selected diagonal for tril/triu)
 *   - a slider that re-runs the op live, with a "kept n / total" count
 * Everything comes from real runs; no per-example scripting.
 */

type Num = number;

interface Explorable {
  p: ParamSpec;
  values: Num[]; // slider range (inclusive)
  strip: Num[]; // values shown side by side
}

const DIM_LIKE = new Set(["dim", "dim0", "dim1", "start_dim"]);
const MIN_ONE = new Set(["stride", "k", "kernel_size", "chunks", "steps", "n"]);

function explorables(op: OpSpec, shape: number[]): Explorable[] {
  const rank = shape.length;
  const rows = rank >= 2 ? shape[rank - 2] : 1;
  const cols = rank >= 1 ? shape[rank - 1] : 1;
  const out: Explorable[] = [];
  for (const p of op.params) {
    if (p.kind !== "int" && p.kind !== "float") continue; // bools/choices/lists live in "Compare parameters"
    const d = Number(p.default);
    let lo: number;
    let hi: number;
    if (p.name === "diagonal") [lo, hi] = [-(Math.min(rows, cols) - 1), Math.max(rows, cols) - 1];
    else if (DIM_LIKE.has(p.name)) [lo, hi] = [-rank, rank - 1];
    else if (p.name === "shifts") [lo, hi] = [-cols, cols];
    else if (MIN_ONE.has(p.name)) [lo, hi] = [1, Math.max(d + 3, 4)];
    else if (p.kind === "int") [lo, hi] = [Math.min(0, d - 3), d + 3];
    else [lo, hi] = [d - 2, d + 2];
    const step = p.kind === "float" ? 0.5 : 1;
    const values: number[] = [];
    for (let v = lo; v <= hi + 1e-9; v += step) values.push(Number(v.toFixed(2)));
    if (values.length < 2) continue;
    // Five values spread around the default (always including it).
    const i0 = Math.max(0, values.findIndex((v) => v >= d));
    let strip = values.slice(Math.max(0, i0 - 2), Math.max(0, i0 - 2) + 5);
    if (strip.length < 5) strip = values.slice(-5);
    out.push({ p, values, strip: [...strip].reverse() });
  }
  return out;
}

/** Plain-English caption for one value of a parameter. */
function describe(op: string, name: string, v: number): string {
  if (name === "diagonal") {
    const side = op === "triu" ? "and above" : "and below";
    if (v === 0) return `main diagonal ${side}`;
    return `${Math.abs(v)} ${v > 0 ? "above" : "below"} the main diagonal`;
  }
  if (DIM_LIKE.has(name)) return `along dim ${v}${v < 0 ? " (counted from the end)" : ""}`;
  if (name === "shifts") return v === 0 ? "no shift" : `shift ${Math.abs(v)} ${v > 0 ? "right" : "left"}`;
  if (name === "padding") return v === 0 ? "no padding" : `${v} cell border`;
  if (name === "stride") return v === 1 ? "every position" : `every ${v}${v === 2 ? "nd" : v === 3 ? "rd" : "th"} position`;
  return `${name} = ${v}`;
}

/** Op-specific cell highlight: the line the parameter selects. */
function highlight(op: string, name: string, v: number, i: number, j: number): boolean {
  if ((op === "tril" || op === "triu") && name === "diagonal") return j - i === v;
  return false;
}

/** Ops whose parameter decides WHICH cells survive are clearest on a matrix of ones. */
const EXPLORER_INPUTS: Record<string, Record<string, InputRequest>> = {
  tril: { x: { shape: [5, 5], init: "ones", dtype: "float32", low: 0, high: 10 } },
  triu: { x: { shape: [5, 5], init: "ones", dtype: "float32", low: 0, high: 10 } },
};

const RULES: Record<string, Record<string, string>> = {
  tril: { diagonal: "keep x[i, j] when j − i ≤ diagonal, else 0. Positive: keep more; negative: keep fewer." },
  triu: { diagonal: "keep x[i, j] when j − i ≥ diagonal, else 0. Positive: keep fewer; negative: keep more." },
};

export function ParamExplorer({
  op,
  backend,
  inputs,
  params,
  shape,
  onApply,
}: {
  op: OpSpec;
  backend: string;
  inputs: Record<string, InputRequest> | null;
  params: Record<string, ParamValue>;
  shape: number[]; // first input's shape (or output's for creation ops)
  onApply: (name: string, v: ParamValue) => void;
}) {
  const own = EXPLORER_INPUTS[op.name];
  const usedInputs = own ?? inputs;
  const usedShape = own ? Object.values(own)[0].shape : shape;
  const list = useMemo(() => explorables(op, usedShape), [op, usedShape.join()]); // eslint-disable-line react-hooks/exhaustive-deps
  if (!usedInputs || list.length === 0) return null;
  return (
    <section className="px-panel">
      <h3 className="px-title">Explore the parameters</h3>
      {list.map((e) => (
        <ParamCard key={e.p.name} op={op} backend={backend} inputs={usedInputs} params={params} e={e} onApply={onApply} />
      ))}
    </section>
  );
}

function ParamCard({
  op,
  backend,
  inputs,
  params,
  e,
  onApply,
}: {
  op: OpSpec;
  backend: string;
  inputs: Record<string, InputRequest>;
  params: Record<string, ParamValue>;
  e: Explorable;
  onApply: (name: string, v: ParamValue) => void;
}) {
  const name = e.p.name;
  const [runs, setRuns] = useState<Record<string, RunResult | string>>({});
  const [slider, setSlider] = useState<number>(() => Number(params[name] ?? e.p.default));
  const key = JSON.stringify([op.name, inputs, params]);

  const run = (v: number, signal?: AbortSignal) =>
    api
      .run({ backend, op: op.name, inputs, params: { ...params, [name]: String(v) }, seed: 0 }, signal)
      .then((r) => setRuns((prev) => ({ ...prev, [String(v)]: r })))
      .catch((err) => err.name !== "AbortError" && setRuns((prev) => ({ ...prev, [String(v)]: err.message })));

  // The strip.
  useEffect(() => {
    const ctrl = new AbortController();
    setRuns({});
    for (const v of e.strip) run(v, ctrl.signal);
    return () => ctrl.abort();
  }, [key]); // eslint-disable-line react-hooks/exhaustive-deps

  // The slider (debounced).
  useEffect(() => {
    if (runs[String(slider)] !== undefined) return;
    const ctrl = new AbortController();
    const t = setTimeout(() => run(slider, ctrl.signal), 120);
    return () => {
      clearTimeout(t);
      ctrl.abort();
    };
  }, [slider, key]); // eslint-disable-line react-hooks/exhaustive-deps

  const live = runs[String(slider)];
  const rule = RULES[op.name]?.[name];

  return (
    <div className="px-card">
      <div className="px-head">
        <h4>
          What does <code>{name}</code> do?
        </h4>
        {e.p.help && <span className="muted">{e.p.help}</span>}
      </div>

      <div className="px-strip">
        {e.strip.map((v) => {
          const r = runs[String(v)];
          const current = Number(params[name]) === v;
          return (
            <button key={v} className={`px-item${current ? " current" : ""}${slider === v ? " shown" : ""}`} onClick={() => setSlider(v)} title={`Show ${name}=${v} below`}>
              {typeof r === "object" ? <MiniResult r={r} op={op.name} name={name} v={v} /> : typeof r === "string" ? <div className="px-err">not valid</div> : <div className="px-wait">…</div>}
              <span className="px-item-text">
                <code className="px-val">
                  {name}={v}
                </code>
                <span className="px-cap">{capitalize(describe(op.name, name, v))}.</span>
              </span>
            </button>
          );
        })}
      </div>

      <div className="px-legend">
        {(op.name === "tril" || op.name === "triu") && name === "diagonal" && (
          <span>
            <i className="lg hl" /> selected diagonal
          </span>
        )}
        <span>
          <i className="lg kept" /> kept from the input
        </span>
        <span>
          <i className="lg zero" /> zeroed / filled
        </span>
      </div>

      <div className="px-live">
        <div className="px-slider">
          <label>
            <code>{name}</code>
            <input
              type="range"
              min={e.values[0]}
              max={e.values[e.values.length - 1]}
              step={e.p.kind === "float" ? 0.5 : 1}
              value={slider}
              onChange={(ev) => setSlider(Number(ev.target.value))}
            />
            <b className="px-slider-val">{slider}</b>
          </label>
          <div className="px-ticks">
            <span>{e.values[0]}</span>
            {e.values[0] < 0 && e.values[e.values.length - 1] > 0 && <span>0</span>}
            <span>{e.values[e.values.length - 1] > 0 ? `+${e.values[e.values.length - 1]}` : e.values[e.values.length - 1]}</span>
          </div>
        </div>
        <div className="px-live-body">
          {typeof live === "object" ? (
            <>
              <MiniResult r={live} op={op.name} name={name} v={slider} big />
              <div className="px-stats">
                <code className="px-call">{live.code}</code>
                <Stats r={live} />
                <span className="px-cap">{describe(op.name, name, slider)}</span>
                {rule && (
                  <p className="px-rule">
                    <b>Rule:</b> {rule}
                  </p>
                )}
                {Number(params[name]) !== slider && (
                  <button className="link-btn" onClick={() => onApply(name, String(slider))}>
                    Use {name}={slider} in the animation ↑
                  </button>
                )}
              </div>
            </>
          ) : typeof live === "string" ? (
            <div className="error">{live}</div>
          ) : (
            <div className="px-wait">running…</div>
          )}
        </div>
      </div>
    </div>
  );
}

/** Output cells classed by provenance: kept (reads an input cell) vs zeroed/filled (reads nothing). */
function classify(r: RunResult): { out: TensorData; kept: Set<number> } | null {
  const out = r.tensors.find((t) => t.role === "output");
  if (!out) return null;
  const kept = new Set<number>();
  for (const [oid, of] of r.edges) if (oid === out.id) kept.add(of);
  return { out, kept };
}

function Stats({ r }: { r: RunResult }) {
  const c = classify(r);
  if (!c) return null;
  const hasInputs = r.tensors.some((t) => t.role === "input");
  return (
    <span className="px-count">
      shape ({c.out.shape.join(", ")}){hasInputs && c.kept.size < c.out.size && ` · kept ${c.kept.size} / ${c.out.size}`}
    </span>
  );
}

function MiniResult({ r, op, name, v, big = false }: { r: RunResult; op: string; name: string; v: number; big?: boolean }) {
  const c = classify(r);
  const format = useMemo(() => (c ? makeFormatter(c.out) : () => ""), [c?.out]); // eslint-disable-line react-hooks/exhaustive-deps
  if (!c) return null;
  const { out, kept } = c;
  const hasInputs = r.tensors.some((t) => t.role === "input");
  const cols = out.rank >= 1 ? out.shape[out.rank - 1] : 1;
  const tileRows = out.rank >= 2 ? out.shape[out.rank - 2] : 1;
  const rows = Math.max(1, out.size / Math.max(cols, 1));
  if (out.size > 400) return <div className="px-wait">({out.shape.join(" × ")})</div>;
  // Selection ops are about which cells survive: colour by state. Others keep value colours.
  const stateColours = hasInputs && kept.size < out.size;
  const cells = [];
  if (big) {
    cells.push(<div key="corner" />);
    for (let j = 0; j < cols; j++)
      cells.push(
        <div key={`c${j}`} className="px-hdr">
          {j}
        </div>,
      );
  }
  for (let i = 0; i < rows; i++) {
    if (big)
      cells.push(
        <div key={`r${i}`} className="px-hdr">
          {i}
        </div>,
      );
    for (let j = 0; j < cols; j++) {
      const flat = i * cols + j;
      const isKept = !hasInputs || kept.has(flat);
      const hl = highlight(op, name, v, i % tileRows, j);
      cells.push(
        <div
          key={flat}
          className={`px-cell${isKept ? " kept" : " zero"}${hl ? " hl" : ""}${stateColours ? " state" : ""}`}
          style={isKept && !stateColours && !hl ? { background: cellColor(out, flat) } : undefined}
        >
          {big || out.size <= 36 ? format(flat) : ""}
        </div>,
      );
    }
  }
  return (
    <div className={`px-grid${big ? " big" : ""}`} style={{ gridTemplateColumns: big ? `auto repeat(${cols}, auto)` : `repeat(${cols}, auto)` }}>
      {cells}
    </div>
  );
}

const capitalize = (t: string) => t.charAt(0).toUpperCase() + t.slice(1);
