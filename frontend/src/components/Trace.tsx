import { useLayoutEffect, useState, type RefObject } from "react";
import { label, makeFormatter, rawValue, type TensorData } from "../tensor";
import { groupByTensor, type Detail, type ElementRef } from "../trace";

const MAX_LINES = 80;

// ---- connector lines ---------------------------------------------------------------

interface Line {
  x1: number;
  y1: number;
  x2: number;
  y2: number;
}

/**
 * SVG overlay drawing a curve from every linked element to the focused one.
 * Positions come from the rendered cells (data-tid/data-flat), so it works for
 * any layout TensorView produces.
 */
export function Connectors({
  stageRef,
  focus,
  linked,
  layoutKey,
}: {
  stageRef: RefObject<HTMLDivElement | null>;
  focus: ElementRef | null;
  linked: ElementRef[];
  layoutKey: unknown; // changes whenever cells may have moved
}) {
  const [lines, setLines] = useState<Line[]>([]);
  const [tick, setTick] = useState(0);

  useLayoutEffect(() => {
    const stage = stageRef.current;
    if (!stage) return;
    const bump = () => setTick((t) => t + 1);
    window.addEventListener("resize", bump);
    stage.addEventListener("scroll", bump, true); // tensor bodies scroll horizontally
    return () => {
      window.removeEventListener("resize", bump);
      stage.removeEventListener("scroll", bump, true);
    };
  }, [stageRef]);

  useLayoutEffect(() => {
    const stage = stageRef.current;
    if (!stage || !focus) {
      setLines([]);
      return;
    }
    const origin = stage.getBoundingClientRect();
    const center = (ref: ElementRef) => {
      const el = stage.querySelector(`.cell[data-tid="${ref.tid}"][data-flat="${ref.flat}"]`);
      if (!el) return null;
      const r = el.getBoundingClientRect();
      return { x: r.left + r.width / 2 - origin.left, y: r.top + r.height / 2 - origin.top };
    };
    const to = center(focus);
    if (!to) {
      setLines([]);
      return;
    }
    const next: Line[] = [];
    for (const ref of linked.slice(0, MAX_LINES)) {
      const from = center(ref);
      if (from) next.push({ x1: from.x, y1: from.y, x2: to.x, y2: to.y });
    }
    setLines(next);
  }, [stageRef, focus, linked, layoutKey, tick]);

  if (lines.length === 0) return null;
  return (
    <svg className="connectors" aria-hidden>
      {lines.map((l, i) => {
        const dy = (l.y2 - l.y1) / 2;
        return (
          <g key={i}>
            <path d={`M${l.x1},${l.y1} C${l.x1},${l.y1 + dy} ${l.x2},${l.y2 - dy} ${l.x2},${l.y2}`} />
            <circle cx={l.x1} cy={l.y1} r={3} />
          </g>
        );
      })}
    </svg>
  );
}

// ---- trace panel -----------------------------------------------------------------------

export function TracePanel({
  tensors,
  focus,
  linked,
  pinned,
  traceNote,
  showLines,
  onShowLines,
}: {
  tensors: TensorData[];
  focus: ElementRef | null;
  linked: ElementRef[];
  pinned: boolean;
  traceNote: string | null;
  showLines: boolean;
  onShowLines: (v: boolean) => void;
}) {
  const focused = focus && tensors.find((t) => t.id === focus.tid);
  const toggle = (
    <label className="lines-toggle" title="Draw lines from each source cell to the focused cell">
      <input type="checkbox" checked={showLines} onChange={(e) => onShowLines(e.target.checked)} />
      Show lines
    </label>
  );
  if (!focus || !focused) {
    return (
      <div className="trace-panel trace-empty">
        <h3>Trace {toggle}</h3>
        <p className="muted">
          Hover any cell to see which elements it reads (outputs) or which outputs read it (inputs). Click to pin.
        </p>
        {traceNote && <p className="muted">{traceNote}</p>}
      </div>
    );
  }

  const isOutput = focused.role === "output";
  const groups = groupByTensor(tensors, linked);
  return (
    <div className="trace-panel">
      <h3>
        Trace {pinned && <span className="pin-badge">pinned · Esc</span>}
        {toggle}
      </h3>
      <div className="trace-focus">
        <code>{label(focused, focus.flat)}</code> = <code>{rawValue(focused, focus.flat)}</code>
      </div>
      <div className="trace-sub">
        {isOutput ? "reads" : "is read by"} {linked.length} element{linked.length === 1 ? "" : "s"}
      </div>
      {groups.map(([t, flats]) => {
        const format = makeFormatter(t);
        return (
          <div key={t.id} className="trace-group">
            <div className="trace-group-name">
              {t.name} <span className="muted">({flats.length})</span>
            </div>
            <div className="chips">
              {flats.slice(0, 48).map((f) => (
                <span key={f} className="chip" title={rawValue(t, f)}>
                  {label(t, f).slice(t.name.length)} <b>{format(f)}</b>
                </span>
              ))}
              {flats.length > 48 && <span className="muted">… {flats.length - 48} more</span>}
            </div>
          </div>
        );
      })}
      {linked.length === 0 && (
        <p className="muted">
          {traceNote ?? (isOutput ? "Doesn't depend on any input element." : "No output reads this element.")}
        </p>
      )}
    </div>
  );
}

// ---- animation player ------------------------------------------------------------------

export const SPEEDS = [0.5, 1, 2, 4, 8];

export function Player({
  total,
  step,
  playing,
  speed,
  onStep,
  onPlay,
  onSpeed,
  current,
  detail,
  onDetail,
}: {
  total: number;
  step: number | null;
  playing: boolean;
  speed: number;
  onStep: (s: number | null) => void;
  onPlay: (p: boolean) => void;
  onSpeed: (s: number) => void;
  current: string | null;
  detail: Detail;
  onDetail: (d: Detail) => void;
}) {
  if (total === 0) return null;
  const at = step ?? -1;
  return (
    <div className="player">
      <h3>
        Build the output
        <span className="seg" role="group" aria-label="Animation detail">
          {(["element", "term"] as const).map((d) => (
            <button key={d} className={detail === d ? "on" : ""} onClick={() => onDetail(d)}>
              {d === "element" ? "per element" : "per term"}
            </button>
          ))}
        </span>
      </h3>
      <div className="player-controls">
        <button onClick={() => onStep(Math.max(0, at - 1))} disabled={at <= 0} title="Previous (←)">
          ⏮
        </button>
        <button
          className="play"
          onClick={() => onPlay(!playing)}
          title={`${playing ? "Pause" : at >= total - 1 ? "Replay" : "Play"} (Space)`}
          aria-label={playing ? "Pause" : at >= total - 1 ? "Replay" : "Play"}
        >
          {playing ? "⏸" : at >= total - 1 ? "↺" : "▶"}
        </button>
        <button onClick={() => onStep(Math.min(total - 1, at + 1))} disabled={at >= total - 1} title="Next (→)">
          ⏭
        </button>
        <select value={speed} onChange={(e) => onSpeed(+e.target.value)} aria-label="Speed">
          {SPEEDS.map((s) => (
            <option key={s} value={s}>
              {s}×
            </option>
          ))}
        </select>
        {step !== null && (
          <button onClick={() => onStep(null)} title="Show full output (Esc)">
            ✕
          </button>
        )}
      </div>
      <input
        type="range"
        className="scrub"
        min={0}
        max={total - 1}
        value={Math.max(at, 0)}
        onChange={(e) => onStep(+e.target.value)}
        aria-label="Step"
      />
      <div className="muted player-status">
        {step === null ? `${total} ${detail === "term" ? "steps" : "output elements"}` : `step ${step + 1} / ${total}${current ? ` · ${current}` : ""}`}
      </div>
    </div>
  );
}
