import { useEffect, useMemo, useState } from "react";
import { api, type InputRequest, type OpSpec, type ParamSpec } from "../api";
import { cellColor, makeFormatter, type RunResult, type TensorData } from "../tensor";
import type { ParamValue } from "./Controls";
import { canonParam, dimWord, visualOp } from "../archetype";

/**
 * "What does this parameter do?" — for each key parameter of an op:
 *   - a strip of small results, one per value, captioned in plain English
 *   - cells classed as kept (read from the input) / zeroed or filled (read nothing)
 *     / highlighted (op-specific, e.g. the selected diagonal for tril/triu)
 *   - a slider that re-runs the op live, with a "kept n / total" count
 * Everything comes from real runs; no per-example scripting.
 */

/** One value a parameter can take: how to show it and what to send to /api/run. */
interface Opt {
  key: string;
  label: string;
  send: unknown;
  num?: number; // numeric value (for highlights / captions)
}

interface Explorable {
  p: ParamSpec;
  options: Opt[];
  strip: Opt[]; // shown side by side
}

const DIM_LIKE = new Set(["dim", "dim0", "dim1", "start_dim"]);
const MIN_ONE = new Set(["stride", "k", "kernel_size", "chunks", "steps", "n"]);

const numOpt = (v: number): Opt => ({ key: String(v), label: String(v), send: String(v), num: v });
const listOpt = (v: number[]): Opt => ({ key: v.join(","), label: `(${v.join(", ")}${v.length === 1 ? "," : ""})`, send: v.join(", ") });

function permutations(n: number): number[][] {
  if (n <= 1) return [[0].slice(0, n)];
  const out: number[][] = [];
  const rec = (pre: number[], rest: number[]) => {
    if (!rest.length) out.push(pre);
    rest.forEach((x, i) => rec([...pre, x], rest.filter((_, k) => k !== i)));
  };
  rec([], [...Array(n).keys()]);
  return out;
}

function factorings(n: number): number[][] {
  const out: number[][] = [[n]];
  for (let d = 2; d < n; d++) if (n % d === 0) out.push([d, n / d]);
  for (let d = 2; d < n; d++)
    if (n % d === 0)
      for (let e = 2; e < n / d; e++) if ((n / d) % e === 0) out.push([d, e, n / d / e]);
  return out;
}

function listOptions(name: string, op: string, shape: number[], dflt: unknown): number[][] {
  const rank = shape.length;
  const n = shape.reduce((a, b) => a * b, 1);
  if (name === "shape" && op === "reshape") return [...factorings(n).slice(0, 5), [-1]];
  if ((name === "shape" || name === "size") && ["zeros", "ones", "full"].includes(op))
    return [[4], [2, 3], [3, 4], [1, 4], [4, 1], [2, 2, 3]];
  if (name === "shape" && op === "expand") name = "size"; // np.broadcast_to(x, shape)
  if (name === "dims" && op === "permute") return permutations(rank);
  if (name === "dims") return [...[...Array(rank).keys()].map((d) => [d]), [...Array(rank).keys()]];
  if (name === "repeats") return rank === 1 ? [[1], [2], [3]] : [[1, 1], [2, 1], [1, 2], [2, 2], [1, 3]];
  if (name === "size") {
    const ones = shape.map((s, i) => (s === 1 ? i : -1)).filter((i) => i >= 0);
    const opts = [shape];
    for (const k of [2, 3, 4]) opts.push(shape.map((s, i) => (ones.includes(i) ? k : s)));
    opts.push([2, ...shape]);
    return opts;
  }
  if (name === "pad") return [[0, 0, 0, 0], [1, 1, 0, 0], [0, 0, 1, 1], [1, 1, 1, 1], [2, 0, 0, 2]];
  return Array.isArray(dflt) ? [dflt as number[]] : [];
}

function explorables(op: OpSpec, shape: number[]): Explorable[] {
  const rank = shape.length;
  const rows = rank >= 2 ? shape[rank - 2] : 1;
  const cols = rank >= 1 ? shape[rank - 1] : 1;
  const out: Explorable[] = [];
  for (const p of op.params) {
    const cn = canonParam(p.name);
    let options: Opt[] = [];
    if (p.kind === "int" || p.kind === "float") {
      const d = Number(p.default);
      let lo: number;
      let hi: number;
      if (cn === "diagonal") [lo, hi] = [-(Math.min(rows, cols) - 1), Math.max(rows, cols) - 1];
      else if (DIM_LIKE.has(cn)) [lo, hi] = [-rank, rank - 1];
      else if (cn === "shifts") [lo, hi] = [-cols, cols];
      else if (MIN_ONE.has(cn)) [lo, hi] = [1, Math.max(d + 3, 4)];
      else if (p.kind === "int") [lo, hi] = [Math.min(0, d - 3), d + 3];
      else [lo, hi] = [d - 2, d + 2];
      const step = p.kind === "float" ? 0.5 : 1;
      for (let v = lo; v <= hi + 1e-9; v += step) options.push(numOpt(Number(v.toFixed(2))));
    } else if (p.kind === "optional_int") {
      for (let d = 0; d < Math.max(rank, 1); d++) options.push(numOpt(d));
      options.push({ key: "None", label: "None", send: "None" });
    } else if (p.kind === "bool") {
      options = [false, true].map((b) => ({ key: String(b), label: b ? "True" : "False", send: b }));
    } else if (p.kind === "choice" && p.choices) {
      // Choices may be numbers or booleans (pandas: tax=0.1, ascending=True), not only text.
      options = p.choices.map((c) => ({ key: String(c), label: typeof c === "string" ? `'${c}'` : String(c), send: String(c) }));
    } else if (p.kind === "int_list") {
      options = listOptions(cn, visualOp(op.name), shape, p.default).map(listOpt);
    } else if (p.kind === "str" && cn === "equation") {
      options = ["ij,jk->ik", "ij,jk->ki", "ij,jk->i", "ij,jk->k", "ij,jk->", "ij,jk->ijk"].map((e) => ({ key: e, label: `'${e}'`, send: e }));
    }
    // de-duplicate, need at least two values to compare
    const seen = new Set<string>();
    options = options.filter((o) => !seen.has(o.key) && seen.add(o.key));
    if (options.length < 2) continue;
    const dkey = p.default === null ? "None" : Array.isArray(p.default) ? (p.default as number[]).join(",") : String(p.default);
    let strip = options;
    if (options.length > 6) {
      const i0 = Math.max(0, options.findIndex((o) => o.key === dkey || (o.num !== undefined && o.num >= Number(p.default))));
      const start = Math.max(0, Math.min(i0 - 2, options.length - 5));
      strip = options.slice(start, start + 5);
      if (options[0].num !== undefined) strip = [...strip].reverse();
    }
    out.push({ p, options, strip });
  }
  return out;
}

const PHRASES: Record<string, Record<string, string>> = {
  keepdim: { true: "keeps the reduced dim as size 1", false: "drops the reduced dim" },
  descending: { true: "largest first", false: "smallest first" },
  mode: {
    constant: "fills the border with a constant (0)",
    reflect: "mirrors the values next to the edge",
    replicate: "repeats the edge value",
    circular: "wraps around from the other side",
  },
};

/** Plain-English caption for one value of a parameter (falls back to the resulting shape). */
function describe(op: string, name: string, o: Opt, r?: RunResult | string): string {
  op = visualOp(op);
  name = canonParam(name);
  const v = o.num;
  const phrase = PHRASES[name]?.[o.key];
  if (phrase) return phrase;
  if (o.key === "None" && DIM_LIKE.has(name)) return "reduce over every element (scalar)";
  if (v !== undefined) {
    if (name === "diagonal") {
      const side = op === "triu" ? "and above" : "and below";
      if (v === 0) return `main diagonal ${side}`;
      return `${Math.abs(v)} ${v > 0 ? "above" : "below"} the main diagonal`;
    }
    if (DIM_LIKE.has(name)) return `along ${dimWord()} ${v}${v < 0 ? " (counted from the end)" : ""}`;
    if (name === "shifts") return v === 0 ? "no shift" : `shift ${Math.abs(v)} ${v > 0 ? "right" : "left"}`;
    if (name === "padding") return v === 0 ? "no padding" : `${v} cell border`;
    if (name === "stride") return v === 1 ? "every position" : `every ${v}${v === 2 ? "nd" : v === 3 ? "rd" : "th"} position`;
  }
  if (r && typeof r === "object") {
    const t = r.tensors.find((x) => x.role === "output");
    if (t) return `gives shape (${t.shape.join(", ")}${t.shape.length === 1 ? "," : ""})`;
  }
  if (typeof r === "string") return "not valid here";
  return `${name} = ${o.label}`;
}

/** Op-specific cell highlight: the line the parameter selects. */
function highlight(op: string, name: string, v: number | undefined, i: number, j: number): boolean {
  op = visualOp(op);
  name = canonParam(name);
  if ((op === "tril" || op === "triu") && name === "diagonal" && v !== undefined) return j - i === v;
  return false;
}

/** The parameters people actually reach for, per op (the rest sit behind "Show all"). */
const COMMON: Record<string, string[]> = {
  sum: ["dim", "keepdim"],
  mean: ["dim", "keepdim"],
  max: ["dim"],
  argmax: ["dim"],
  prod: ["dim"],
  cumsum: ["dim"],
  std: ["dim"],
  norm: ["dim"],
  softmax: ["dim"],
  tril: ["diagonal"],
  triu: ["diagonal"],
  reshape: ["shape"],
  permute: ["dims"],
  transpose: ["dim0", "dim1"],
  flatten: ["start_dim"],
  unsqueeze: ["dim"],
  squeeze: ["dim"],
  expand: ["size"],
  repeat: ["repeats"],
  flip: ["dims"],
  roll: ["shifts"],
  cat: ["dim"],
  stack: ["dim"],
  chunk: ["chunks", "dim"],
  narrow: ["start", "length"],
  gather: ["dim"],
  index_select: ["dim"],
  topk: ["k", "dim"],
  sort: ["descending"],
  einsum: ["equation"],
  conv1d: ["stride", "padding"],
  conv2d: ["stride", "padding"],
  max_pool2d: ["kernel_size", "stride"],
  avg_pool2d: ["kernel_size", "stride"],
  pad: ["pad", "mode"],
  clamp: ["min", "max"],
  pow: ["exponent"],
  dropout: ["p"],
  gt: ["other"],
  arange: ["end", "step"],
  linspace: ["steps"],
  eye: ["n"],
  zeros: ["size", "shape"],
  ones: ["size", "shape"],
  full: ["size", "shape", "fill_value"],
  full_like: ["fill_value"],
  round: ["decimals"],
  min: ["dim", "keepdim"],
  argmin: ["dim"],
  var: ["dim", "ddof"],
  median: ["dim"],
  cumprod: ["dim"],
  any: ["dim"],
  all: ["dim"],
  np_repeat: ["repeats", "dim"],
  diff: ["n", "dim"],
  diag: ["diagonal"],
  meshgrid: ["indexing"],
  take_along_axis: ["dim"],
  argsort: ["dim"],
  tensordot: ["axes"],
};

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
  // Same explorer input, in the library's own float dtype.
  const own = useMemo(() => {
    const base = EXPLORER_INPUTS[visualOp(op.name)];
    if (!base) return undefined;
    return Object.fromEntries(Object.entries(base).map(([k, req]) => [k, { ...req, dtype: op.inputs.find((a) => a.name === k)?.dtype ?? req.dtype }]));
  }, [op]);
  const usedInputs = own ?? inputs;
  const usedShape = own ? Object.values(own)[0].shape : shape;
  const all = useMemo(() => explorables(op, usedShape), [op, usedShape.join()]); // eslint-disable-line react-hooks/exhaustive-deps
  const [showAll, setShowAll] = useState(false);
  const common = COMMON[visualOp(op.name)];
  const commonList = common ? all.filter((e) => common.includes(canonParam(e.p.name))) : all.slice(0, 2);
  const list = showAll || commonList.length === 0 ? all : commonList;
  const hidden = all.length - commonList.length;
  if (!usedInputs || all.length === 0) return null;
  return (
    <section className="px-panel">
      {hidden > 0 && (
        <label className="px-showall">
          <input type="checkbox" checked={showAll} onChange={(e) => setShowAll(e.target.checked)} />
          Show all parameters <span className="muted">({hidden} less common)</span>
        </label>
      )}
      <LiveWidget
        key={`lw-${list.map((e) => e.p.name).join()}`} op={op} backend={backend} inputs={usedInputs} params={params} list={list} onApply={onApply} />
      {list.length >= 2 && <ComboGrid key={`cg-${list.map((e) => e.p.name).join()}`} op={op} backend={backend} inputs={usedInputs} params={params} list={list} onApply={onApply} />}
      <h3 className="px-title">Explore one parameter at a time</h3>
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
  const currentKey = (() => {
    const v = params[name];
    if (typeof v === "boolean") return String(v);
    return String(v ?? "").replace(/[()[\]\s]/g, "").replace(/'/g, "");
  })();
  const [runs, setRuns] = useState<Record<string, RunResult | string>>({});
  const [idx, setIdx] = useState<number>(() => Math.max(0, e.options.findIndex((o) => o.key.replace(/\s/g, "") === currentKey)));
  const key = JSON.stringify([op.name, inputs, params]);
  const opt = e.options[Math.min(idx, e.options.length - 1)];

  const run = (o: Opt, signal?: AbortSignal) =>
    api
      .run({ backend, op: op.name, inputs, params: { ...params, [name]: o.send }, seed: 0 }, signal)
      .then((r) => setRuns((prev) => ({ ...prev, [o.key]: r })))
      .catch((err) => err.name !== "AbortError" && setRuns((prev) => ({ ...prev, [o.key]: err.message })));

  useEffect(() => {
    const ctrl = new AbortController();
    setRuns({});
    for (const o of e.strip) run(o, ctrl.signal);
    return () => ctrl.abort();
  }, [key]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (!opt || runs[opt.key] !== undefined) return;
    const ctrl = new AbortController();
    const t = setTimeout(() => run(opt, ctrl.signal), 120);
    return () => {
      clearTimeout(t);
      ctrl.abort();
    };
  }, [opt?.key, key]); // eslint-disable-line react-hooks/exhaustive-deps

  const live = opt ? runs[opt.key] : undefined;
  const rule = RULES[visualOp(op.name)]?.[canonParam(name)]?.replaceAll("diagonal", name);
  const isCurrent = (o: Opt) => o.key.replace(/\s/g, "") === currentKey;

  return (
    <div className="px-card">
      <div className="px-head">
        <h4>
          What does <code>{name}</code> do?
        </h4>
        {e.p.help && <span className="muted">{e.p.help}</span>}
      </div>

      <div className="px-strip">
        {e.strip.map((o) => {
          const r = runs[o.key];
          return (
            <button
              key={o.key}
              className={`px-item${isCurrent(o) ? " current" : ""}${opt?.key === o.key ? " shown" : ""}`}
              onClick={() => setIdx(e.options.findIndex((x) => x.key === o.key))}
              title={`Show ${name}=${o.label} below`}
            >
              {typeof r === "object" ? (
                <MiniResult r={r} op={op.name} name={name} v={o.num} />
              ) : typeof r === "string" ? (
                <div className="px-err">not valid</div>
              ) : (
                <div className="px-wait">…</div>
              )}
              <span className="px-item-text">
                <code className="px-val">
                  {name}={o.label}
                </code>
                <span className="px-cap">{capitalize(describe(op.name, name, o, r))}.</span>
              </span>
            </button>
          );
        })}
      </div>

      <div className="px-legend">
        {["tril", "triu"].includes(visualOp(op.name)) && canonParam(name) === "diagonal" && (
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
              min={0}
              max={e.options.length - 1}
              step={1}
              value={idx}
              onChange={(ev) => setIdx(Number(ev.target.value))}
              aria-valuetext={opt?.label}
            />
            <b className="px-slider-val">{opt?.label}</b>
          </label>
          <div className="px-ticks">
            <span>{e.options[0].label}</span>
            <span>{e.options[e.options.length - 1].label}</span>
          </div>
        </div>
        <div className="px-live-body">
          {typeof live === "object" && opt ? (
            <>
              <MiniResult r={live} op={op.name} name={name} v={opt.num} big />
              <div className="px-stats">
                <code className="px-call">{live.code}</code>
                <Stats r={live} />
                <span className="px-cap">{capitalize(describe(op.name, name, opt, live))}.</span>
                {rule && (
                  <p className="px-rule">
                    <b>Rule:</b> {rule}
                  </p>
                )}
                {!isCurrent(opt) && (
                  <button className="link-btn" onClick={() => onApply(name, typeof opt.send === "boolean" ? opt.send : String(opt.send))}>
                    Use {name}={opt.label} in the animation ↑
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

function MiniResult({ r, op, name, v, big = false }: { r: RunResult; op: string; name: string; v?: number; big?: boolean }) {
  const c = classify(r);
  const format = useMemo(() => (c ? makeFormatter(c.out) : () => ""), [c?.out]); // eslint-disable-line react-hooks/exhaustive-deps
  if (!c) return null;
  const { out, kept } = c;
  const hasInputs = r.tensors.some((t) => t.role === "input");
  const cols = out.rank >= 1 ? out.shape[out.rank - 1] : 1;
  const tileRows = out.rank >= 2 ? out.shape[out.rank - 2] : 1;
  const rows = Math.max(1, out.size / Math.max(cols, 1));
  if (out.size > 400) return <div className="px-wait">({out.shape.join(" × ")})</div>;
  if (out.size === 0) return <div className="px-wait">empty ({out.shape.join(" × ")})</div>;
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

// ---- live widget: every parameter at once ---------------------------------------------------

const keyOfParam = (v: ParamValue | undefined) =>
  typeof v === "boolean" ? String(v) : String(v ?? "").replace(/[()[\]\s']/g, "");

/** All of an op's parameters as live controls; the result redraws as any of them changes. */
function LiveWidget({
  op,
  backend,
  inputs,
  params,
  list,
  onApply,
}: {
  op: OpSpec;
  backend: string;
  inputs: Record<string, InputRequest>;
  params: Record<string, ParamValue>;
  list: Explorable[];
  onApply: (name: string, v: ParamValue) => void;
}) {
  const [sel, setSel] = useState<Record<string, number>>(() =>
    Object.fromEntries(
      list.map((e) => [e.p.name, Math.max(0, e.options.findIndex((o) => o.key.replace(/\s/g, "") === keyOfParam(params[e.p.name])))]),
    ),
  );
  const [result, setResult] = useState<RunResult | string | null>(null);
  const [busy, setBusy] = useState(false);
  const chosen = Object.fromEntries(list.map((e) => [e.p.name, e.options[sel[e.p.name] ?? 0]]));
  const sendParams = { ...params, ...Object.fromEntries(Object.entries(chosen).map(([k, o]) => [k, o.send])) };
  const reqKey = JSON.stringify([op.name, inputs, sendParams]);

  useEffect(() => {
    const ctrl = new AbortController();
    setBusy(true);
    const t = setTimeout(() => {
      api
        .run({ backend, op: op.name, inputs, params: sendParams, seed: 0 }, ctrl.signal)
        .then((r) => setResult(r))
        .catch((err) => err.name !== "AbortError" && setResult(err.message))
        .finally(() => setBusy(false));
    }, 90);
    return () => {
      clearTimeout(t);
      ctrl.abort();
    };
  }, [reqKey]); // eslint-disable-line react-hooks/exhaustive-deps

  const diag = list.find((e) => canonParam(e.p.name) === "diagonal");
  return (
    <div className="px-card lw">
      <div className="px-head">
        <h4>
          Live widget <span className={`lw-dot${busy ? " busy" : ""}`} />
        </h4>
        <span className="muted">change any parameter — the result updates instantly</span>
      </div>
      <div className="lw-body">
        <div className="lw-controls">
          {list.map((e) => {
            const i = sel[e.p.name] ?? 0;
            const o = e.options[i];
            const set = (k: number) => setSel((prev) => ({ ...prev, [e.p.name]: k }));
            return (
              <div key={e.p.name} className="lw-control">
                <div className="lw-label">
                  <code>{e.p.name}</code>
                  <b>{o.label}</b>
                </div>
                {e.options.length <= 6 ? (
                  <div className="seg lw-seg" role="group" aria-label={e.p.name}>
                    {e.options.map((x, k) => (
                      <button key={x.key} className={k === i ? "on" : ""} onClick={() => set(k)}>
                        {x.label}
                      </button>
                    ))}
                  </div>
                ) : (
                  <input
                    type="range"
                    min={0}
                    max={e.options.length - 1}
                    value={i}
                    onChange={(ev) => set(Number(ev.target.value))}
                    aria-label={e.p.name}
                    aria-valuetext={o.label}
                  />
                )}
                <span className="lw-cap">{capitalize(describe(op.name, e.p.name, o, typeof result === "object" && result ? result : undefined))}</span>
              </div>
            );
          })}
          {typeof result === "object" && result && (
            <button
              className="link-btn"
              onClick={() => Object.entries(chosen).forEach(([k, x]) => onApply(k, typeof x.send === "boolean" ? x.send : String(x.send)))}
            >
              Use these in the animation ↑
            </button>
          )}
        </div>
        <div className="lw-result">
          {result === null ? (
            <div className="px-wait">running…</div>
          ) : typeof result === "string" ? (
            <div className="error">{result}</div>
          ) : (
            <>
              <code className="px-call">{result.code}</code>
              <MiniResult r={result} op={op.name} name={diag ? "diagonal" : ""} v={diag ? chosen[diag.p.name]?.num : undefined} big />
              <Stats r={result} />
            </>
          )}
        </div>
      </div>
    </div>
  );
}

// ---- combination grid: two parameters against each other ------------------------------------

/** Rows = values of one parameter, columns = values of another; every cell is a real run. */
function ComboGrid({
  op,
  backend,
  inputs,
  params,
  list,
  onApply,
}: {
  op: OpSpec;
  backend: string;
  inputs: Record<string, InputRequest>;
  params: Record<string, ParamValue>;
  list: Explorable[];
  onApply: (name: string, v: ParamValue) => void;
}) {
  const [aName, setA] = useState(list[0].p.name);
  const [bName, setB] = useState(list[1].p.name);
  const A = list.find((e) => e.p.name === aName) ?? list[0];
  const B = list.find((e) => e.p.name === bName && e.p.name !== A.p.name) ?? list.find((e) => e.p.name !== A.p.name)!;
  const rowsOpts = A.strip.slice(0, 5);
  const colsOpts = B.strip.slice(0, 5);
  const [cells, setCells] = useState<Record<string, RunResult | string>>({});
  const reqKey = JSON.stringify([op.name, inputs, params, A.p.name, B.p.name]);

  useEffect(() => {
    const ctrl = new AbortController();
    setCells({});
    for (const ra of rowsOpts)
      for (const cb of colsOpts) {
        const id = `${ra.key}|${cb.key}`;
        api
          .run({ backend, op: op.name, inputs, params: { ...params, [A.p.name]: ra.send, [B.p.name]: cb.send }, seed: 0 }, ctrl.signal)
          .then((r) => setCells((prev) => ({ ...prev, [id]: r })))
          .catch((err) => err.name !== "AbortError" && setCells((prev) => ({ ...prev, [id]: err.message })));
      }
    return () => ctrl.abort();
  }, [reqKey]); // eslint-disable-line react-hooks/exhaustive-deps

  const pick = (label: string, value: string, set: (v: string) => void, exclude: string) => (
    <label className="cg-pick">
      {label}
      <select value={value} onChange={(e) => set(e.target.value)}>
        {list
          .filter((e) => e.p.name !== exclude)
          .map((e) => (
            <option key={e.p.name}>{e.p.name}</option>
          ))}
      </select>
    </label>
  );

  return (
    <div className="px-card cg">
      <div className="px-head">
        <h4>Combine two parameters</h4>
        <span className="muted">every cell is a real result — see how they interact</span>
      </div>
      <div className="cg-picks">
        {pick("rows", A.p.name, setA, B.p.name)}
        <span className="muted">×</span>
        {pick("columns", B.p.name, setB, A.p.name)}
      </div>
      <div className="cg-scroll">
        <table className="cg-table">
          <thead>
            <tr>
              <th className="cg-corner">
                <code>{A.p.name}</code> ↓ / <code>{B.p.name}</code> →
              </th>
              {colsOpts.map((c) => (
                <th key={c.key}>
                  <code>
                    {B.p.name}={c.label}
                  </code>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rowsOpts.map((ra) => (
              <tr key={ra.key}>
                <th>
                  <code>
                    {A.p.name}={ra.label}
                  </code>
                </th>
                {colsOpts.map((cb) => {
                  const r = cells[`${ra.key}|${cb.key}`];
                  const out = typeof r === "object" ? r.tensors.find((t) => t.role === "output") : undefined;
                  return (
                    <td key={cb.key}>
                      <button
                        className="cg-cell"
                        title={`Use ${A.p.name}=${ra.label}, ${B.p.name}=${cb.label} in the animation`}
                        onClick={() => {
                          onApply(A.p.name, typeof ra.send === "boolean" ? ra.send : String(ra.send));
                          onApply(B.p.name, typeof cb.send === "boolean" ? cb.send : String(cb.send));
                        }}
                      >
                        {typeof r === "object" ? (
                          <>
                            <MiniResult r={r} op={op.name} name={canonParam(A.p.name) === "diagonal" ? "diagonal" : B.p.name} v={canonParam(A.p.name) === "diagonal" ? ra.num : cb.num} />
                            <span className="cg-shape">({out?.shape.join(", ")}{out?.shape.length === 1 ? "," : ""})</span>
                          </>
                        ) : typeof r === "string" ? (
                          <span className="px-err" title={r}>
                            not valid
                          </span>
                        ) : (
                          <span className="px-wait">…</span>
                        )}
                      </button>
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
