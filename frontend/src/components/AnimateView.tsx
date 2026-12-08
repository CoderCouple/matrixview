import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { fmtNum, prec, refsIn, termsOf, toText, visibleIndices } from "../expr";
import { label, makeFormatter, rawValue, type ExprNode, type RunResult, type TensorData } from "../tensor";
import { buildIndex, compactRefs, keyOf, linkedTo, type ElementRef, type Highlight } from "../trace";
import type { OpSpec } from "../api";
import type { ParamValue } from "./Controls";
import { highlightPython } from "./highlight";
import { canonParam, visualOp } from "../archetype";
import { TensorView } from "./TensorView";

/**
 * The Animate tab: builds each output element on screen, 3Blue1Brown style.
 *
 *   focus    the output cell and the input cells it reads light up
 *   gather   those values float out of their cells into the calculation
 *   morph    the calculation collapses step by step (pairs → products → sum)
 *   deliver  the result floats into its output cell
 *
 * All motion is real: clones fly between measured DOM positions (FLIP).
 */

type Phase = "focus" | "gather" | "morph" | "deliver" | "rest";

interface GroupBox {
  x: number;
  y: number;
  w: number;
  h: number;
  color: string;
  label: string;
}

interface AStep {
  elem: number; // index into elements
  phase: Phase;
  line: number; // morph: which calculation line appears
}

type LineKind = "sym" | "num" | "partial" | "value";

/** Movement ops (transpose, flip, stack, ...): the element is a copied input value. */
const isCopy = (n: ExprNode | null) => !!n && (n.op === "ref" || n.op === "pick");
const copySource = (n: ExprNode): ExprNode => (n.op === "pick" ? n.args![1] : n);
const DETAILED_COPIES = 3; // movement ops: walk through this many, then move the rest at once

const COLORS = ["var(--t0)", "var(--t1)", "var(--t2)", "var(--t3)"];
const OUT_COLOR = "var(--tout)";
const BASE_MS: Record<Phase, number> = { focus: 1300, gather: 1700, morph: 1400, deliver: 1300, rest: 2600 };
const GLYPH: Record<string, string> = {
  matmul: "@",
  bmm: "@",
  einsum: ",",
  add: "+",
  sub: "−",
  mul: "×",
  div: "÷",
  pow: "^",
  outer: "⊗",
  dot: "·",
  conv1d: "⋆",
  conv2d: "⋆",
  linear: ",",
};

const reducedMotion = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ?? false;

export function AnimateView({ result, opName }: { result: RunResult; opName: string }) {
  const tensors = result.tensors;
  const inputs = tensors.filter((t) => t.role === "input");
  const outputs = tensors.filter((t) => t.role === "output");
  const index = useMemo(() => buildIndex(result.edges), [result]);

  const colorOf = useCallback(
    (tid: string) => (tid.startsWith("o") ? OUT_COLOR : COLORS[Number(tid.slice(1)) % COLORS.length]),
    [],
  );

  // Every output element, and the steps that build each one.
  const elements = useMemo(
    () => outputs.flatMap((t) => Array.from({ length: t.size }, (_, flat) => ({ tid: t.id, flat }))),
    [outputs],
  );
  const nodeOf = useCallback((e: ElementRef) => result.explain.items?.[e.tid]?.[e.flat] ?? null, [result]);
  const allCopies = useMemo(
    () => elements.length > 0 && elements.every((e) => isCopy(nodeOf(e)) || nodeOf(e)?.op === "const"),
    [elements, nodeOf],
  );
  const steps = useMemo<AStep[]>(() => {
    const out: AStep[] = [];
    const detailed = allCopies ? Math.min(DETAILED_COPIES, elements.length) : elements.length;
    elements.slice(0, detailed).forEach((e, elem) => {
      const lines = linesFor(nodeOf(e));
      out.push({ elem, phase: "focus", line: -1 });
      if (lines.length) out.push({ elem, phase: "gather", line: 0 });
      for (let l = 1; l < lines.length; l++) out.push({ elem, phase: "morph", line: l });
      out.push({ elem, phase: "deliver", line: lines.length - 1 });
    });
    if (detailed < elements.length) out.push({ elem: detailed, phase: "rest", line: -1 });
    return out;
  }, [elements, nodeOf, allCopies]);

  const [step, setStep] = useState(0);
  const [playing, setPlaying] = useState(true); // starts playing when the tab opens
  const [speed, setSpeed] = useState(1);
  const [landed, setLanded] = useState(false); // deliver: has the value reached its cell?
  const stageRef = useRef<HTMLDivElement>(null);
  const layerRef = useRef<HTMLDivElement>(null);
  const eqRef = useRef<HTMLDivElement>(null);
  const prevStep = useRef(-1);
  const [boxes, setBoxes] = useState<GroupBox[]>([]);
  const [openBcast, setOpenBcast] = useState<string | null>(null); // input id whose broadcasting panel is expanded
  const [resizeTick, setResizeTick] = useState(0);
  useEffect(() => {
    const bump = () => setResizeTick((t) => t + 1);
    window.addEventListener("resize", bump);
    return () => window.removeEventListener("resize", bump);
  }, []);

  useEffect(() => {
    setStep(0);
    setLanded(false);
  }, [result]);

  const cur = steps[Math.min(step, steps.length - 1)];
  const elem = cur ? elements[cur.elem] : null;
  const node = elem ? nodeOf(elem) : null;
  const outT = elem ? tensors.find((t) => t.id === elem.tid)! : null;
  const lines = linesFor(node);
  const sources = useMemo(() => (elem ? (node ? refsIn(node) : linkedTo(index, elem)) : []), [elem, node, index]);

  // ---- playback ----------------------------------------------------------------
  useEffect(() => {
    if (!playing || !cur) return;
    if (step >= steps.length - 1) {
      setPlaying(false);
      return;
    }
    const t = setTimeout(() => setStep((s) => s + 1), stepMs(cur, node, lines) / speed);
    return () => clearTimeout(t);
  }, [playing, step, speed, cur, steps.length]);

  const go = (s: number) => {
    setPlaying(false);
    setStep(Math.max(0, Math.min(steps.length - 1, s)));
  };

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.target as HTMLElement).closest("input, select, textarea")) return;
      if (e.key === "ArrowRight") go(step + 1);
      else if (e.key === "ArrowLeft") go(step - 1);
      else if (e.key === " ") {
        e.preventDefault();
        if (step >= steps.length - 1) setStep(0);
        setPlaying((p) => !p);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  // ---- motion (runs after each step renders) -------------------------------------
  useLayoutEffect(() => {
    const forward = step === prevStep.current + 1;
    prevStep.current = step;
    setLanded(false);
    if (!cur || !elem) return;
    const stage = stageRef.current;
    const layer = layerRef.current;
    const eq = eqRef.current;
    if (!stage || !layer || !eq) return;
    const animate = forward && !reducedMotion();
    const ms = (n: number) => n / speed;
    const cell = (tid: string, flat: number) =>
      stage.querySelector<HTMLElement>(`.cell[data-tid="${tid}"][data-flat="${flat}"]`);

    if (cur.phase === "gather") {
      const line = eq.querySelector<HTMLElement>(`[data-line="0"]`);
      if (!line || !animate) return;
      // Values float out of their cells into their slots; the rest of the line fades in after.
      const tokens = [...line.querySelectorAll<HTMLElement>("[data-ref]")];
      const total = 900 + tokens.length * GATHER_STAGGER;
      line.animate([{ opacity: 0 }, { opacity: 0, offset: 0.8 }, { opacity: 1 }], { duration: ms(total), fill: "backwards" });
      tokens.forEach((tok, i) => {
        const [tid, flat] = tok.dataset.ref!.split(":");
        const from = cell(tid, Number(flat));
        if (!from) return;
        pulse(from, colorOf(tid), ms(i * GATHER_STAGGER), ms(500));
        fly(layer, from, tok, tok.textContent ?? "", colorOf(tid), ms(850), ms(i * GATHER_STAGGER));
      });
    } else if (cur.phase === "morph") {
      const line = eq.querySelector<HTMLElement>(`[data-line="${cur.line}"]`);
      const prev = eq.querySelector<HTMLElement>(`[data-line="${cur.line - 1}"]`);
      if (!line || !prev || !animate) return;
      // Each term of the previous line morphs (moves + squashes) into its value below —
      // one pair at a time when evaluating terms, so you can follow which cells are involved.
      const oneByOne = lines[cur.line] === "partial";
      const terms = node ? termsOf(node) : [];
      [...line.querySelectorAll<HTMLElement>("[data-term]")].forEach((g, k) => {
        const src = prev.querySelector<HTMLElement>(`[data-term="${g.dataset.term}"]`) ?? prev;
        const delay = oneByOne ? ms(k * PAIR_STAGGER) : 0;
        morphFrom(g, src, ms(oneByOne ? 650 : 900), delay);
        src.animate([{ color: "var(--term)", transform: "scale(1.08)" }, { color: "", transform: "none" }], {
          duration: ms(oneByOne ? 650 : 900),
          delay,
        });
        const term = terms[Number(g.dataset.term)];
        if (oneByOne && term)
          for (const r of refsIn(term)) {
            const c = cell(r.tid, r.flat);
            if (c) pulse(c, colorOf(r.tid), delay, ms(650));
          }
      });
      for (const op of line.querySelectorAll<HTMLElement>(".eq-op"))
        op.animate([{ opacity: 0 }, { opacity: 0, offset: 0.6 }, { opacity: 1 }], { duration: ms(900), fill: "backwards" });
    } else if (cur.phase === "rest") {
      if (!animate) {
        setLanded(true);
        return;
      }
      // Every remaining value moves to its new position at once.
      const flights = elements.slice(cur.elem).map((e, i) => {
        const n = nodeOf(e);
        const to = cell(e.tid, e.flat);
        if (!n || !isCopy(n) || !to) return Promise.resolve();
        const src = copySource(n);
        const from = cell(src.t!, src.flat!);
        return from ? fly(layer, from, to, from.textContent ?? "", colorOf(src.t!), ms(1300), ms(Math.min(i * 45, 900))) : Promise.resolve();
      });
      Promise.all(flights).then(() => setLanded(true));
    } else if (cur.phase === "deliver" && isCopy(node)) {
      // A copy: the value travels straight from its old cell to its new one.
      const src = copySource(node!);
      const from = cell(src.t!, src.flat!);
      const target = cell(elem.tid, elem.flat);
      if (!from || !target || !animate) {
        setLanded(true);
        return;
      }
      fly(layer, from, target, from.textContent ?? "", colorOf(src.t!), ms(1000), 0, 1.3).then(() => setLanded(true));
    } else if (cur.phase === "deliver") {
      const value = eq.querySelector<HTMLElement>(`[data-line="${cur.line}"]`);
      const target = cell(elem.tid, elem.flat);
      if (!value || !target || !animate) {
        setLanded(true);
        return;
      }
      fly(layer, value, target, value.textContent ?? "", OUT_COLOR, ms(800), 0, 1.4).then(() => setLanded(true));
    }
  }, [step]); // eslint-disable-line react-hooks/exhaustive-deps

  // Outline each input's group of source cells (a row, a column, a window) with its label.
  useLayoutEffect(() => {
    const stage = stageRef.current;
    if (!stage || !cur || cur.phase === "rest" || !elem) {
      setBoxes([]);
      return;
    }
    const base = stage.getBoundingClientRect();
    const next: GroupBox[] = [];
    for (const t of inputs) {
      const flats = sources.filter((s) => s.tid === t.id).map((s) => s.flat);
      const name = compactRefs(t, flats);
      if (!flats.length || !name || flats.length < 2) continue; // single cells already have a ring
      let l = Infinity, tp = Infinity, r = -Infinity, b = -Infinity;
      for (const f of flats) {
        const c = stage.querySelector(`.cell[data-tid="${t.id}"][data-flat="${f}"]`);
        if (!c) continue;
        const rc = c.getBoundingClientRect();
        l = Math.min(l, rc.left); tp = Math.min(tp, rc.top); r = Math.max(r, rc.right); b = Math.max(b, rc.bottom);
      }
      if (l === Infinity) continue;
      next.push({ x: l - base.left - 5, y: tp - base.top - 5, w: r - l + 10, h: b - tp + 10, color: colorOf(t.id), label: name });
    }
    setBoxes(next);
  }, [step, result, resizeTick]); // eslint-disable-line react-hooks/exhaustive-deps

  if (!cur || !elem || !outT) return <div className="muted">Nothing to animate.</div>;

  // ---- what the grids show -------------------------------------------------------
  const rest = cur.phase === "rest";
  const highlight: Highlight = { active: !rest, marks: new Map(), masked: new Set() };
  elements.forEach((e, i) => {
    const done = i < cur.elem || (i >= cur.elem && rest && landed) || (i === cur.elem && cur.phase === "deliver" && landed);
    if (!done) highlight.masked!.add(keyOf(e.tid, e.flat));
  });
  if (!rest) {
    for (const s of sources) highlight.marks.set(keyOf(s.tid, s.flat), "source");
    highlight.marks.set(keyOf(elem.tid, elem.flat), "focus");
  }

  const shown = cur.phase === "focus" ? -1 : cur.line;
  const badgeFor = (t: TensorData) => {
    const flats = sources.filter((s) => s.tid === t.id).map((s) => s.flat);
    return flats.length ? (compactRefs(t, flats) ?? `${flats.length} values`) : null;
  };
  const caption = rest
    ? `The remaining ${elements.length - cur.elem} values move the same way — all at once.`
    : captionFor(cur.phase, cur.line, lines, node, outT, elem.flat, sources, tensors);
  const vop = visualOp(opName);
  const glyph = GLYPH[vop] ?? ",";
  const eqSign = GLYPH[vop] || ["sum", "mean", "prod", "softmax"].includes(vop) ? "=" : "→";

  return (
    <div className="anim">
      <div className="anim-stage" ref={stageRef}>
        <div className="anim-code" title="The exact call being animated">
          <code>{highlightPython(result.code)}</code>
        </div>
        <div className="anim-row">
          {inputs.map((t, i) => {
            const bc = isBroadcastOp(opName) && outputs[0] && broadcastPlan(t.shape, outputs[0].shape);
            return (
              <div key={t.id} className="anim-item">
                {i > 0 && <span className="anim-glyph">{glyph}</span>}
                <div className="anim-tensor-wrap">
                  {bc && (
                    <button
                      className={`bc-toggle${openBcast === t.id ? " open" : ""}`}
                      onClick={() => setOpenBcast((o) => (o === t.id ? null : t.id))}
                      title={openBcast === t.id ? "Hide broadcasting" : `Show how ${t.name} is broadcast to (${outputs[0].shape.join(", ")})`}
                      aria-expanded={openBcast === t.id}
                      aria-label={`Broadcasting of ${t.name}`}
                    >
                      {openBcast === t.id ? "−" : "+"}
                    </button>
                  )}
                  {bc && openBcast === t.id ? (
                    <StretchedView t={t} out={outputs[0]} highlight={highlight} color={colorOf(t.id)} />
                  ) : (
                    <TensorView tensor={t} highlight={highlight} color={colorOf(t.id)} badge={rest ? null : badgeFor(t)} />
                  )}
                </div>
              </div>
            );
          })}
          <span className="anim-glyph eq">{inputs.length ? eqSign : ""}</span>
          {outputs.map((t) => (
            <TensorView key={t.id} tensor={t} highlight={highlight} color={OUT_COLOR} />
          ))}
        </div>

        {openBcast &&
          (() => {
            const t = inputs.find((x) => x.id === openBcast);
            return t && outputs[0] ? (
              <BroadcastPanel input={t} inputs={inputs} out={outputs[0]} color={colorOf(t.id)} colorOf={colorOf} onClose={() => setOpenBcast(null)} />
            ) : null;
          })()}

        <div className="anim-caption" key={step}>
          {caption}
        </div>

        <div className="anim-eq" ref={eqRef}>
          <div className="eq-line">
            <span className="eq-lhs" style={{ color: OUT_COLOR }}>
              {rest ? `${outT.name}[…]` : label(outT, elem.flat)}
            </span>
            <span className="eq-eq">{rest ? "←" : "="}</span>
            {rest ? (
              <span className="eq-op">values from their new positions</span>
            ) : shown < 0 ? (
              <span className="eq-q">?</span>
            ) : (
              <Line kind={lines[0]} node={node} colorOf={colorOf} tensors={tensors} n={0} />
            )}
          </div>
          {!rest && lines.slice(1, shown + 1).map((kind, i) => (
            <div key={i} className="eq-line">
              <span className="eq-lhs" />
              <span className="eq-eq">=</span>
              <Line kind={kind} node={node} colorOf={colorOf} tensors={tensors} n={i + 1} />
            </div>
          ))}
        </div>

        <div className="group-layer" aria-hidden>
          {boxes.map((bx) => (
            <div
              key={`${bx.label}`}
              className="group-box"
              style={{ left: bx.x, top: bx.y, width: bx.w, height: bx.h, borderColor: bx.color, color: bx.color }}
            >
            </div>
          ))}
        </div>
        <div className="fly-layer" ref={layerRef} aria-hidden />
      </div>

      <div className="anim-controls">
        <div className="ac-row">
          <div className="ac-buttons">
            <button className="ac-btn" onClick={() => go(0)} disabled={step === 0} aria-label="Restart" title="Restart">
              <Icon name="restart" />
            </button>
            <button className="ac-btn" onClick={() => go(step - 1)} disabled={step === 0} aria-label="Previous step" title="Previous step (←)">
              <Icon name="prev" />
            </button>
            <button
              className="ac-play"
              onClick={() => {
                if (step >= steps.length - 1) setStep(0);
                setPlaying((p) => !p);
              }}
              aria-label={playing ? "Pause" : "Play"}
              title="Play / pause (Space)"
            >
              <Icon name={playing ? "pause" : step >= steps.length - 1 ? "restart" : "play"} />
            </button>
            <button
              className="ac-btn"
              onClick={() => go(step + 1)}
              disabled={step >= steps.length - 1}
              aria-label="Next step"
              title="Next step (→)"
            >
              <Icon name="next" />
            </button>
          </div>

          <div className="ac-now">
            <span className={`ac-phase ph-${cur.phase}`}>{phaseName(cur, lines, node)}</span>
            <span className="ac-where">{rest ? "all remaining values" : label(outT, elem.flat)}</span>
          </div>

          <div className="seg ac-speed" role="group" aria-label="Speed">
            {[0.5, 1, 2, 4].map((v) => (
              <button key={v} className={speed === v ? "on" : ""} onClick={() => setSpeed(v)}>
                {v}×
              </button>
            ))}
          </div>
        </div>

        <Timeline steps={steps} step={step} elements={elements} tensors={tensors} onJump={go} />
      </div>
    </div>
  );
}

const GATHER_STAGGER = 160; // ms between values leaving their cells
const PAIR_STAGGER = 380; // ms between pairs being multiplied

/** How long a step stays on screen at 1×: longer when more values / pairs are shown one by one. */
function stepMs(step: AStep, node: ExprNode | null, lines: LineKind[]): number {
  if (step.phase === "gather" && node) return 1100 + Math.min(refsIn(node).length, 14) * GATHER_STAGGER;
  if (step.phase === "morph" && node && lines[step.line] === "partial")
    return 800 + Math.min(termsOf(node).length, 8) * PAIR_STAGGER;
  return BASE_MS[step.phase];
}

// ---- icons --------------------------------------------------------------------------------

function Icon({ name }: { name: "play" | "pause" | "prev" | "next" | "restart" }) {
  const paths = {
    play: <path d="M8 5.5v13l11-6.5z" fill="currentColor" />,
    pause: (
      <>
        <rect x="6.5" y="5.5" width="4" height="13" rx="1.2" fill="currentColor" />
        <rect x="13.5" y="5.5" width="4" height="13" rx="1.2" fill="currentColor" />
      </>
    ),
    prev: <path d="M15 6l-6 6 6 6" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" />,
    next: <path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" />,
    restart: (
      <path
        d="M5 12a7 7 0 1 0 2.05-4.95M5 4.5v3.5h3.5"
        fill="none"
        stroke="currentColor"
        strokeWidth="2.2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    ),
  };
  return (
    <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden>
      {paths[name]}
    </svg>
  );
}

// ---- timeline ---------------------------------------------------------------------------

interface Segment {
  key: string;
  start: number;
  end: number;
  title: string;
}

/** One segment per output element (plus "rest" for movement ops); click to jump. */
function Timeline({
  steps,
  step,
  elements,
  tensors,
  onJump,
}: {
  steps: AStep[];
  step: number;
  elements: ElementRef[];
  tensors: TensorData[];
  onJump: (s: number) => void;
}) {
  const segs: Segment[] = [];
  steps.forEach((st, i) => {
    const key = st.phase === "rest" ? "rest" : String(st.elem);
    const last = segs[segs.length - 1];
    if (last && last.key === key) {
      last.end = i;
      return;
    }
    const e = elements[st.elem];
    const t = e && tensors.find((x) => x.id === e.tid);
    segs.push({ key, start: i, end: i, title: st.phase === "rest" ? "rest" : t ? label(t, e.flat) : "" });
  });
  const showLabels = segs.length <= 12;
  return (
    <div className="timeline" role="group" aria-label="Timeline">
      {segs.map((sg) => {
        const fill = step > sg.end ? 1 : step < sg.start ? 0 : (step - sg.start + 1) / (sg.end - sg.start + 1);
        const current = step >= sg.start && step <= sg.end;
        return (
          <button
            key={sg.key}
            className={`tl-seg${current ? " current" : ""}`}
            onClick={() => onJump(sg.start)}
            title={sg.title}
            aria-label={`Jump to ${sg.title}`}
          >
            <span className="tl-bar">
              <span className="tl-fill" style={{ width: `${fill * 100}%` }} />
            </span>
            {showLabels && <span className="tl-label">{sg.title}</span>}
          </button>
        );
      })}
    </div>
  );
}

function phaseName(step: AStep, lines: LineKind[], node: ExprNode | null): string {
  switch (step.phase) {
    case "focus":
      return "Select";
    case "gather":
      return isCopy(node) ? "Find" : "Gather";
    case "morph":
      if (isCopy(node)) return "Value";
      if (lines[step.line] === "partial") return node?.op === "sum" ? "Multiply" : "Evaluate";
      return node?.op === "sum" ? "Add" : node?.op === "mul" ? "Multiply" : "Compute";
    case "deliver":
      return isCopy(node) ? "Move" : "Place";
    case "rest":
      return "Move all";
  }
}

// ---- calculation lines ----------------------------------------------------------------

/** num: values substituted · partial: each term evaluated · value: the result. */
function linesFor(node: ExprNode | null): LineKind[] {
  if (!node) return [];
  if (isCopy(node)) return ["sym", "value"];
  if (node.op === "const" || node.op === "text") return ["num"];
  const args = node.args ?? [];
  const compound = args.some((a) => !["ref", "const", "text"].includes(a.op));
  return compound ? ["num", "partial", "value"] : ["num", "value"];
}

function Line({
  kind,
  node,
  colorOf,
  tensors,
  n,
}: {
  kind: LineKind;
  node: ExprNode | null;
  colorOf: (tid: string) => string;
  tensors: TensorData[];
  n: number;
}) {
  if (!node) return null;
  if (kind === "sym") {
    const src = copySource(node);
    return (
      <span className="eq-body" data-line={n}>
        <span data-term="0">
          <span className="tok" data-ref={`${src.t}:${src.flat}`} style={{ color: colorOf(src.t!) }}>
            {toText(node, "sym", tensors)}
          </span>
        </span>
      </span>
    );
  }
  if (kind === "value") {
    return (
      <span className="eq-value" data-line={n} data-term="all">
        {fmtNum(node.v)}
      </span>
    );
  }
  const terms = termsOf(node);
  const joiner = node.op === "sum" ? "+" : "·";
  if (terms.length === 1) {
    return (
      <span className="eq-body" data-line={n}>
        <span data-term="0">{kind === "num" ? num(node, colorOf) : toText(node, "partial", tensors)}</span>
      </span>
    );
  }
  const parts: ReactNode[] = [];
  visibleIndices(terms.length).forEach((i, k) => {
    if (k > 0) parts.push(<span key={`o${k}`} className="eq-op">{` ${joiner} `}</span>);
    if (i === "gap") parts.push(<span key={`g${k}`} className="eq-op">⋯</span>);
    else
      parts.push(
        <span key={i} data-term={i} className="eq-term">
          {kind === "num" ? num(terms[i], colorOf) : wrapNeg(fmtNum(terms[i].v))}
        </span>,
      );
  });
  return (
    <span className="eq-body" data-line={n}>
      {parts}
    </span>
  );
}

function wrapNeg(s: string) {
  return s.startsWith("−") ? `(${s})` : s;
}

/** Numeric form with each input value as its own token (so it can fly in from its cell). */
function num(node: ExprNode, colorOf: (tid: string) => string): ReactNode {
  const rec = (n: ExprNode, parent?: ExprNode, right = false): ReactNode => {
    const inner = render(n);
    const needs = parent && (prec(n) < prec(parent) || (right && prec(n) === prec(parent) && parent.op !== "sum" && parent.op !== "mul"));
    return needs ? <>({inner})</> : inner;
  };
  const render = (n: ExprNode): ReactNode => {
    const a = n.args ?? [];
    switch (n.op) {
      case "ref":
        return (
          <span className="tok" data-ref={`${n.t}:${n.flat}`} style={{ color: colorOf(n.t!) }}>
            {wrapNeg(fmtNum(n.v))}
          </span>
        );
      case "pick":
        return render(a[1]);
      case "const":
        return <span className="tok-c">{n.text ?? wrapNeg(fmtNum(n.v))}</span>;
      case "text":
        return <span className="tok-c">{n.text}</span>;
      case "sum":
      case "mul":
        return visibleIndices(a.length).map((i, k) => (
          <span key={k}>
            {k > 0 && (n.op === "sum" ? " + " : " · ")}
            {i === "gap" ? "⋯" : rec(a[i], n)}
          </span>
        ));
      case "sub":
        return (
          <>
            {rec(a[0], n)} − {rec(a[1], n, true)}
          </>
        );
      case "div":
        return (
          <>
            {rec(a[0], n)} / {rec(a[1], n, true)}
          </>
        );
      case "pow":
        return (
          <>
            {rec(a[0], n)}
            <sup>{rec(a[1], n, true)}</sup>
          </>
        );
      case "neg":
        return <>−{rec(a[0], n)}</>;
      case "gt":
        return (
          <>
            {rec(a[0], n)} &gt; {rec(a[1], n)}
          </>
        );
      case "where":
        return (
          <>
            {rec(a[1])} if {rec(a[0])} else {rec(a[2])}
          </>
        );
      case "call": {
        const fn = n.fn!;
        if (fn === "exp")
          return (
            <>
              e<sup>{rec(a[0])}</sup>
            </>
          );
        if (fn === "sqrt") return <>√({rec(a[0])})</>;
        if (fn === "abs") return <>|{rec(a[0])}|</>;
        if (fn === "log") return <>ln({rec(a[0])})</>;
        return (
          <>
            {fn}(
            {visibleIndices(a.length).map((i, k) => (
              <span key={k}>
                {k > 0 && ", "}
                {i === "gap" ? "⋯" : rec(a[i])}
              </span>
            ))}
            )
          </>
        );
      }
    }
  };
  return render(node);
}

// ---- captions -------------------------------------------------------------------------

function captionFor(
  phase: Phase,
  line: number,
  lines: LineKind[],
  node: ExprNode | null,
  out: TensorData,
  flat: number,
  sources: ElementRef[],
  tensors: TensorData[],
): string {
  const lhs = label(out, flat);
  const copy = node && (node.op === "ref" || node.op === "pick");
  switch (phase) {
    case "focus": {
      if (copy) {
        const src = tensors.find((t) => t.id === copySource(node!).t);
        return `${lhs} comes from ${src ? label(src, copySource(node!).flat!) : "an input"} — watch it move.`;
      }
      if (node?.op === "const" && node.text?.includes("(fill)")) return `${lhs} reads nothing — every element is the fill value.`;
      if (sources.length === 0) return `${lhs} doesn't read any input — it's computed from the parameters.`;
      const parts = tensors
        .filter((t) => t.role === "input")
        .map((t) => {
          const flats = sources.filter((s) => s.tid === t.id).map((s) => s.flat);
          if (!flats.length) return null;
          return compactRefs(t, flats) ?? `${flats.length} values of ${t.name}`;
        })
        .filter(Boolean);
      return `${lhs} is built from ${parts.join(" and ")}.`;
    }
    case "gather":
      if (node?.op === "const") return "It's a constant: no calculation, just the value written in.";
      return copy ? "No arithmetic — this op only moves values around." : "Those values float into the calculation.";
    case "morph": {
      if (copy) return "Its value, unchanged.";
      if (lines[line] === "partial") {
        const terms = node ? termsOf(node) : [];
        if (node?.op === "sum" && terms.every((t) => t.op === "mul")) return "Multiply each pair.";
        return "Work out each part.";
      }
      switch (node?.op) {
        case "sum":
          return "Add them all up.";
        case "mul":
          return "Multiply them together.";
        case "div":
          return "Divide.";
        case "sub":
          return "Subtract.";
        case "call":
          return node.fn === "max" ? "Take the largest." : node.fn === "min" ? "Take the smallest." : `Apply ${node.fn}.`;
        case "where":
          return "Pick the branch the condition chooses.";
        case "gt":
          return "Compare.";
        default:
          return "Simplify.";
      }
    }
    case "deliver":
      return copy
        ? `It moves straight to ${lhs}.`
        : `${lhs} = ${rawValue(out, flat)} — it lands in ${out.name}.`;
    case "rest":
      return "";
  }
}

// ---- motion helpers -------------------------------------------------------------------

/** A clone of `text` flies from `from`'s box to `to`'s box inside `layer`. */
function fly(
  layer: HTMLElement,
  from: HTMLElement,
  to: HTMLElement,
  text: string,
  color: string,
  duration: number,
  delay: number,
  scale = 1,
): Promise<void> {
  const base = layer.getBoundingClientRect();
  const a = from.getBoundingClientRect();
  const b = to.getBoundingClientRect();
  const el = document.createElement("div");
  el.className = "flyer";
  el.textContent = text;
  el.style.color = color;
  layer.appendChild(el);
  const w = el.offsetWidth;
  const h = el.offsetHeight;
  const at = (r: DOMRect) => `translate(${r.left - base.left + r.width / 2 - w / 2}px, ${r.top - base.top + r.height / 2 - h / 2}px)`;
  const anim = el.animate(
    [
      { transform: `${at(a)} scale(1)`, opacity: 0 },
      { opacity: 1, offset: 0.1 },
      { transform: `${at(b)} scale(${scale})`, opacity: 1, offset: 0.92 },
      { transform: `${at(b)} scale(1)`, opacity: 0 },
    ],
    { duration, delay, easing: "cubic-bezier(.45,.05,.25,1)", fill: "both" },
  );
  return anim.finished.then(
    () => el.remove(),
    () => el.remove(),
  );
}

/** FLIP: `el` starts where `src` is (moved + squashed to its size) and settles into place. */
function morphFrom(el: HTMLElement, src: HTMLElement, duration: number, delay = 0) {
  const a = src.getBoundingClientRect();
  const b = el.getBoundingClientRect();
  if (!b.width || !b.height) return;
  const dx = a.left + a.width / 2 - (b.left + b.width / 2);
  const dy = a.top + a.height / 2 - (b.top + b.height / 2);
  const sx = Math.max(0.3, Math.min(4, a.width / b.width));
  el.animate(
    [
      { transform: `translate(${dx}px, ${dy}px) scaleX(${sx})`, opacity: 0.25 },
      { transform: "none", opacity: 1 },
    ],
    { duration, delay, easing: "cubic-bezier(.45,.05,.25,1)", fill: "backwards" },
  );
}

/** The cell an operation is using right now: grows and glows briefly. */
function pulse(el: HTMLElement, color: string, delay: number, duration: number) {
  el.animate(
    [
      { transform: "scale(1)", boxShadow: `0 0 0 2px ${color}` },
      { transform: "scale(1.22)", boxShadow: `0 0 0 4px ${color}, 0 8px 22px -6px ${color}`, offset: 0.4 },
      { transform: "scale(1)", boxShadow: `0 0 0 2px ${color}` },
    ],
    { duration, delay, easing: "ease-out" },
  );
}

// ---- parameter variants ---------------------------------------------------------------

const DIM_PARAMS = new Set(["dim", "dim0", "dim1", "start_dim"]);
const STEP_PARAMS = new Set(["stride", "padding", "k", "diagonal", "shifts", "kernel_size", "chunks"]);
const MIN_ONE = new Set(["stride", "k", "kernel_size", "chunks"]);

export interface ParamGroup {
  name: string;
  options: ParamValue[];
}

/** The key parameters worth exploring for an op, and the values to try for each. */
export function paramGroups(op: OpSpec, rank: number): ParamGroup[] {
  const groups: ParamGroup[] = [];
  for (const p of op.params) {
    const cn = canonParam(p.name);
    if (DIM_PARAMS.has(cn) && (p.kind === "int" || p.kind === "optional_int")) {
      const opts: ParamValue[] = Array.from({ length: Math.max(rank, 1) }, (_, d) => String(d));
      if (p.kind === "optional_int") opts.push("None");
      groups.push({ name: p.name, options: opts });
    } else if (p.kind === "bool") {
      groups.push({ name: p.name, options: [false, true] });
    } else if (p.kind === "choice" && p.choices) {
      groups.push({ name: p.name, options: p.choices });
    } else if (p.kind === "int" && STEP_PARAMS.has(cn) && typeof p.default === "number") {
      const d = p.default;
      const min = MIN_ONE.has(cn) ? 1 : 0; // stride 0 / kernel 0 / 0 chunks are invalid
      groups.push({ name: p.name, options: [...new Set([Math.max(min, d - 1), d, d + 1])].map(String) });
    }
  }
  return groups;
}

export const paramLabel = (name: string, v: ParamValue) =>
  `${name}=${typeof v === "boolean" ? (v ? "True" : "False") : typeof v === "string" && /^[\s\d,-]+$/.test(v) && v.includes(",") ? `(${v})` : v}`; // int lists read as tuples

/**
 * Chips for an op's key parameters (dim, keepdim, stride, ...). Clicking one
 * re-runs the op with that value so the animation shows its effect.
 */
export function ParamVariants({
  op,
  params,
  rank,
  onSet,
}: {
  op: OpSpec;
  params: Record<string, ParamValue>;
  rank: number; // rank of the first input, for the range of `dim`
  onSet: (name: string, v: ParamValue) => void;
}) {
  const groups = paramGroups(op, rank);
  if (groups.length === 0) return null;
  return (
    <div className="variants">
      <span className="presets-label">See the effect of</span>
      {groups.map((g) => (
        <span key={g.name} className="variant-group">
          {g.options.map((v) => {
            const on = String(params[g.name]) === String(v);
            return (
              <button
                key={String(v)}
                className={`pill pill-btn${on ? " on" : ""}`}
                onClick={() => onSet(g.name, v)}
                aria-pressed={on}
              >
                {g.name}={typeof v === "boolean" ? (v ? "True" : "False") : v}
              </button>
            );
          })}
        </span>
      ))}
    </div>
  );
}

// ---- broadcasting panel (opened from the ⊕ next to a broadcast input) -------------------------

/** Ops whose inputs are combined under broadcasting rules (stack/unsqueeze only LOOK similar). */
export const BROADCAST_OPS = new Set(["add", "sub", "mul", "div", "pow", "where", "gt", "masked_fill", "clamp", "linear", "expand", "maximum", "minimum", "mod"]);
export const isBroadcastOp = (name: string) => BROADCAST_OPS.has(visualOp(name));

/**
 * How `shape` lines up with `out` under broadcasting (dimensions matched from the
 * right; a missing or size-1 dim stretches). null if nothing is broadcast.
 */
export function broadcastPlan(shape: number[], out: number[]): { aligned: (number | null)[]; stretched: boolean[] } | null {
  if (shape.length > out.length) return null;
  const off = out.length - shape.length;
  const aligned = out.map((_, d) => (d < off ? null : shape[d - off]));
  // A dim only "stretches" if the output is bigger than 1 there.
  const stretched = out.map((o, d) => o > 1 && (aligned[d] === null || aligned[d] === 1));
  for (let d = 0; d < out.length; d++) if (aligned[d] !== null && aligned[d] !== 1 && aligned[d] !== out[d]) return null;
  return stretched.some(Boolean) ? { aligned, stretched } : null;
}

export function BroadcastPanel({
  input,
  inputs,
  out,
  color,
  colorOf,
  onClose,
}: {
  input: TensorData;
  inputs: TensorData[];
  out: TensorData;
  color: string;
  colorOf: (tid: string) => string;
  onClose: () => void;
}) {
  const plan = broadcastPlan(input.shape, out.shape)!;
  const n = out.rank;
  const fmt = useMemo(() => {
    const f = makeFormatter(input);
    return (flat: number) => f(flat);
  }, [input]);

  // Rows of the alignment table: every input, then out.
  const rowFor = (t: TensorData) => {
    const off = n - t.rank;
    return out.shape.map((_, d) => (d < off ? null : t.shape[d - off]));
  };

  // The stretched view of `input` at out's size (rank <= 2 drawn as a grid).
  const cols = n >= 1 ? out.shape[n - 1] : 1;
  const rows = n >= 2 ? out.size / cols : 1;
  const srcFlat = (oflat: number) => {
    const coords = out.shape.map((dim, d) => Math.floor(oflat / out.strides[d]) % dim);
    const off = n - input.rank;
    let f = 0;
    for (let d = 0; d < input.rank; d++) {
      const c = input.shape[d] === 1 ? 0 : coords[d + off];
      f += c * input.strides[d];
    }
    return { f, original: coords.every((c, d) => !plan.stretched[d] || c === 0) };
  };
  const cells = [];
  if (out.size <= 120)
    for (let i = 0; i < rows; i++)
      for (let j = 0; j < cols; j++) {
        const { f, original } = srcFlat(i * cols + j);
        cells.push(
          <div key={`${i}-${j}`} className={`bc-cell${original ? " orig" : " copy"}`} style={{ "--tcolor": color } as React.CSSProperties}>
            {fmt(f)}
          </div>,
        );
      }

  const stretchedAxes = plan.stretched.map((s, d) => (s ? d : -1)).filter((d) => d >= 0);
  return (
    <section className="bc-panel">
      <header className="bc-head">
        <h4>
          Broadcasting <code style={{ color }}>{input.name}</code> ({input.shape.join(", ")}
          {input.shape.length === 1 ? "," : ""}) → ({out.shape.join(", ")})
        </h4>
        <button className="bc-toggle open" onClick={onClose} aria-label="Hide broadcasting">
          −
        </button>
      </header>
      <div className="bc-body">
        <div className="bc-align">
          <div className="bc-step">1 · Line the shapes up from the right</div>
          <table>
            <tbody>
              {[...inputs, out].map((t) => (
                <tr key={t.id} className={t.id === input.id ? "focus" : ""}>
                  <th style={{ color: t.role === "output" ? "var(--tout)" : colorOf(t.id) }}>{t.name}</th>
                  {rowFor(t).map((v, d) => (
                    <td key={d} style={{ color: `var(--axis-${d % 6})` }}>
                      {v === null ? <span className="bc-missing">·</span> : v}
                      {t.id === input.id && plan.stretched[d] && (
                        <span className="bc-chip">
                          {v === null ? "missing → 1" : "1"} → {out.shape[d]}
                        </span>
                      )}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
          <p className="bc-rule">
            Dimensions are matched from the <b>right</b>. A dimension that is <b>missing</b> or of <b>size 1</b> is stretched
            to match; any other mismatch is an error.
          </p>
        </div>
        <div className="bc-view">
          <div className="bc-step">
            2 · {input.name} is reused along dim{stretchedAxes.length > 1 ? "s" : ""} {stretchedAxes.join(", ")}
          </div>
          {cells.length > 0 ? (
            <div className="bc-grid" style={{ gridTemplateColumns: `repeat(${cols}, auto)` }}>
              {cells}
            </div>
          ) : (
            <div className="muted">({out.shape.join(" × ")}) — too large to draw every cell</div>
          )}
          <p className="bc-note">
            <span className="bc-key orig" /> original values <span className="bc-key copy" /> reused (no memory is copied — broadcasting is a
            view)
          </p>
        </div>
      </div>
    </section>
  );
}

const COLORS_BC = ["var(--t0)", "var(--t1)", "var(--t2)", "var(--t3)"];
const colorOfBc = (tid: string) => (tid.startsWith("o") ? "var(--tout)" : COLORS_BC[Number(tid.slice(1)) % COLORS_BC.length]);

/**
 * Small circled + per broadcast input (for diagrams / examples); clicking one
 * expands the broadcasting panel underneath. Renders nothing if no input is broadcast.
 */
export function BroadcastToggles({ result, opName }: { result: RunResult; opName: string }) {
  const [open, setOpen] = useState<string | null>(null);
  const out = result.tensors.find((t) => t.role === "output");
  const inputs = result.tensors.filter((t) => t.role === "input");
  if (!out || !isBroadcastOp(opName)) return null;
  const bcast = inputs.filter((t) => broadcastPlan(t.shape, out.shape));
  if (bcast.length === 0) return null;
  const t = bcast.find((x) => x.id === open);
  return (
    <div className="bc-inline">
      <div className="bc-inline-row">
        {bcast.map((x) => (
          <button
            key={x.id}
            className={`bc-pill${open === x.id ? " open" : ""}`}
            onClick={() => setOpen((o) => (o === x.id ? null : x.id))}
            aria-expanded={open === x.id}
          >
            <span className="bc-pill-icon">{open === x.id ? "−" : "+"}</span>
            <code style={{ color: colorOfBc(x.id) }}>{x.name}</code> is broadcast ({x.shape.join(", ")}
            {x.shape.length === 1 ? "," : ""}) → ({out.shape.join(", ")})
          </button>
        ))}
      </div>
      {t && <BroadcastPanel input={t} inputs={inputs} out={out} color={colorOfBc(t.id)} colorOf={colorOfBc} onClose={() => setOpen(null)} />}
    </div>
  );
}

/**
 * A broadcast input drawn IN PLACE at the output's size: every cell is a real
 * element of the input (data-tid/data-flat point at it), so highlights light up
 * every reuse of a value. Original cells solid, reused copies faint.
 */
export function StretchedView({ t, out, highlight, color }: { t: TensorData; out: TensorData; highlight: Highlight; color: string }) {
  const format = useMemo(() => makeFormatter(t), [t]);
  const plan = broadcastPlan(t.shape, out.shape);
  if (!plan) return null;
  const n = out.rank;
  const cols = n >= 1 ? out.shape[n - 1] : 1;
  const rows = n >= 2 ? out.size / cols : 1;
  const off = n - t.rank;
  const cells = [];
  for (let i = 0; i < rows; i++)
    for (let j = 0; j < cols; j++) {
      const oflat = i * cols + j;
      const coords = out.shape.map((dim, d) => Math.floor(oflat / out.strides[d]) % dim);
      let f = 0;
      for (let d = 0; d < t.rank; d++) f += (t.shape[d] === 1 ? 0 : coords[d + off]) * t.strides[d];
      const original = coords.every((c, d) => !plan.stretched[d] || c === 0);
      const mark = highlight.marks.get(keyOf(t.id, f));
      const edge = [i === 0 && "r0", i === rows - 1 && "rl", j === 0 && "c0", j === cols - 1 && "cl"].filter(Boolean).join(" ");
      cells.push(
        <div
          key={oflat}
          className={`cell ${edge}${mark ? ` mark-${mark}` : ""}${original ? "" : " bc-reuse"}`}
          data-tid={original ? t.id : undefined}
          data-flat={original ? f : undefined}
          data-copy-of={original ? undefined : `${t.id}:${f}`}
          title={original ? `${t.name}[${f}]` : `copy of ${t.name}[${f}] (broadcast — no memory copied)`}
        >
          {format(f)}
        </div>,
      );
    }
  return (
    <figure className={`tensor tensor-input bc-stretched${highlight.active ? " tracing" : ""}`} style={{ "--tcolor": color } as React.CSSProperties}>
      <figcaption>
        <span className="tensor-name">{t.name}</span>
        <span className="tensor-meta">
          ({t.shape.join(", ")}
          {t.shape.length === 1 ? "," : ""}) broadcast → ({out.shape.join(", ")})
        </span>
      </figcaption>
      <div className="tile mtile" style={{ gridTemplateColumns: `repeat(${cols}, minmax(var(--cell-w), auto))` }}>
        {cells}
      </div>
    </figure>
  );
}
