import { memo, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import type { ExecStep, ExecVar, MemObject, MemPreview } from "../api";
import { axisColor, cellColor, makeFormatter, type TensorData } from "../tensor";
import { TableBody } from "./TableView";

/**
 * The playground as a live view of memory. Everything here is derived from the
 * execution itself — no per-example scripting:
 *
 *   names (left) ──arrow──▶ tensor objects in memory (right), grouped by storage
 *   created   → the block pops in, fed by streams from the objects the statement read
 *   freed     → the block dissolves where it was
 *   mutated   → the block flashes (changed in place)
 *   views     → several objects inside one storage frame ("shares memory"); for pandas,
 *               DataFrames/Series whose column buffers are shared (copy-on-write has
 *               not copied them yet)
 *   RAM meter → total bytes / tensors / storages after the step
 *
 * Blocks that survive a step glide to their new place (FLIP).
 */


const human = (b: number) => (b < 1024 ? `${b} B` : b < 1024 * 1024 ? `${(b / 1024).toFixed(1)} KB` : `${(b / 1048576).toFixed(1)} MB`);

export function MemoryView({
  steps,
  step,
  forward,
  meter = true,
}: {
  steps: ExecStep[];
  step: number;
  forward: boolean;
  meter?: boolean; // false when the page shows <MemoryMeter> elsewhere (e.g. full width)
}) {
  const cur = steps[step];
  const mem = cur?.memory;
  const wrapRef = useRef<HTMLDivElement>(null);
  const overlayRef = useRef<HTMLDivElement>(null);
  const prevRects = useRef<Map<string, DOMRect>>(new Map());
  const prevNodes = useRef<Map<string, HTMLElement>>(new Map());
  const [arrows, setArrows] = useState<{ d: string; key: string; fresh: boolean }[]>([]);


  // Group objects by storage, in first-seen order.
  const storages = useMemo(() => {
    const map = new Map<string, MemObject[]>();
    for (const o of mem?.objects ?? []) map.set(o.storage, [...(map.get(o.storage) ?? []), o]);
    return [...map.entries()];
  }, [mem]);

  const values: ExecVar[] = (cur?.vars ?? []).filter((v) => v.kind === "value" && v.name !== "_");
  const names = useMemo(() => {
    const out: { name: string; oid: string }[] = [];
    for (const o of mem?.objects ?? []) for (const n of o.names) out.push({ name: n, oid: o.oid });
    return out.sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }));
  }, [mem]);

  // ---- motion + arrows, after every render of a new step ---------------------------------
  useLayoutEffect(() => {
    const wrap = wrapRef.current;
    const overlay = overlayRef.current;
    if (!wrap || !overlay || !mem) return;
    const base = wrap.getBoundingClientRect();
    const block = (oid: string) => wrap.querySelector<HTMLElement>(`[data-oid="${oid}"]`);
    const reduce = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
    const animate = forward && !reduce;

    if (animate) {
      // Survivors glide only if they really moved inside the panel.
      for (const o of mem.objects) {
        const el = block(o.oid);
        const was = prevRects.current.get(o.oid);
        if (!el || !was || mem.created.includes(o.oid)) continue;
        const now = layoutPos(el, wrap);
        const dx = was.left - now.left;
        const dy = was.top - now.top;
        if (Math.abs(dx) + Math.abs(dy) > 2)
          el.animate([{ transform: `translate(${dx}px, ${dy}px)` }, { transform: "none" }], { duration: 550, easing: "cubic-bezier(.2,.8,.2,1)" });
      }
      // Freed objects dissolve where they used to be.
      for (const f of mem.freed) {
        const node = prevNodes.current.get(f.oid);
        const was = prevRects.current.get(f.oid);
        if (!node || !was) continue;
        const ghost = node.cloneNode(true) as HTMLElement;
        ghost.classList.add("mem-ghost");
        Object.assign(ghost.style, {
          left: `${was.left}px`,
          top: `${was.top}px`,
          width: `${was.width}px`,
        });
        overlay.appendChild(ghost);
        ghost
          .animate(
            [
              { opacity: 1, transform: "scale(1)", filter: "grayscale(0)" },
              { opacity: 0.85, transform: "scale(0.97)", filter: "grayscale(1)", offset: 0.35 },
              { opacity: 0, transform: "scale(0.82) translateY(10px)", filter: "grayscale(1) blur(2px)" },
            ],
            { duration: 1000, easing: "ease-in", fill: "forwards" },
          )
          .finished.then(() => ghost.remove(), () => ghost.remove());
      }
      // Sources stream into what the statement created or changed.
      let delay = 0;
      for (const [target, srcs] of Object.entries(mem.sources ?? {})) {
        const to = block(target);
        if (!to) continue;
        const toR = to.getBoundingClientRect();
        for (const s of srcs) {
          const live = block(s);
          const fromNode = live ?? prevNodes.current.get(s);
          if (!fromNode || s === target) continue;
          const liveR = live?.getBoundingClientRect();
          const fromR = liveR ? { left: liveR.left - base.left, top: liveR.top - base.top } : prevRects.current.get(s);
          if (!fromR) continue;
          const grid = (fromNode.querySelector(".mem-measured") ?? fromNode) as HTMLElement;
          const clone = grid.cloneNode(true) as HTMLElement;
          clone.classList.add("mem-flyer");
          overlay.appendChild(clone);
          const gr = live ? grid.getBoundingClientRect() : null;
          const sx = gr && gr.width ? gr.left - base.left : fromR.left;
          const sy = gr && gr.height ? gr.top - base.top : fromR.top;
          const tx = toR.left - base.left + toR.width / 2 - (gr?.width || 60) / 2;
          const ty = toR.top - base.top + toR.height / 2 - (gr?.height || 30) / 2;
          clone
            .animate(
              [
                { transform: `translate(${sx}px, ${sy}px) scale(1)`, opacity: 0.95 },
                { transform: `translate(${tx}px, ${ty}px) scale(0.55)`, opacity: 0.7, offset: 0.85 },
                { transform: `translate(${tx}px, ${ty}px) scale(0.3)`, opacity: 0 },
              ],
              { duration: 800, delay, easing: "cubic-bezier(.45,.05,.25,1)", fill: "both" },
            )
            .finished.then(() => clone.remove(), () => clone.remove());
          delay += 120;
        }
      }
      // New objects pop in once their inputs have streamed over.
      for (const oid of mem.created) {
        const el = block(oid);
        el?.animate(
          [
            { transform: "scale(0.6)", opacity: 0 },
            { transform: "scale(0.6)", opacity: 0, offset: Math.min(0.6, (delay + 500) / (delay + 1100)) },
            { transform: "scale(1.06)", opacity: 1, offset: 0.9 },
            { transform: "scale(1)", opacity: 1 },
          ],
          { duration: delay + 1100, easing: "ease-out" },
        );
      }
      for (const oid of mem.mutated) {
        block(oid)?.animate(
          [
            { boxShadow: "0 0 0 0 var(--warn)" },
            { boxShadow: "0 0 0 6px color-mix(in oklab, var(--warn) 45%, transparent)", offset: 0.4 },
            { boxShadow: "0 0 0 0 transparent" },
          ],
          { duration: 1200, delay: delay + 300 },
        );
      }
    }

    // Remember where everything is, relative to the panel (and a snapshot to dissolve later).
    prevRects.current = new Map();
    prevNodes.current = new Map();
    for (const o of mem.objects) {
      const el = block(o.oid);
      if (!el) continue;
      // Layout position (ignores running transforms, so a block caught mid-animation isn't "moved").
      const pos = layoutPos(el, wrap);
      prevRects.current.set(o.oid, new DOMRect(pos.left, pos.top, el.offsetWidth, el.offsetHeight));
      prevNodes.current.set(o.oid, el.cloneNode(true) as HTMLElement);
    }

    // Arrows: name row -> its object (drawn to final positions; new ones animate in).
    const next: { d: string; key: string; fresh: boolean }[] = [];
    for (const { name, oid } of names) {
      const row = wrap.querySelector(`[data-name="${CSS.escape(name)}"]`);
      const to = block(oid);
      if (!row || !to) continue;
      const a = row.getBoundingClientRect();
      const b = to.getBoundingClientRect();
      const x1 = a.right - base.left + 2;
      const y1 = a.top + a.height / 2 - base.top;
      const x2 = b.left - base.left - 4;
      const y2 = b.top + Math.min(26, b.height / 2) - base.top;
      const mx = (x1 + x2) / 2;
      next.push({ key: `${name}->${oid}`, d: `M${x1},${y1} C${mx},${y1} ${mx},${y2} ${x2},${y2}`, fresh: mem.created.includes(oid) });
    }
    setArrows(next);
  }, [step, steps]); // eslint-disable-line react-hooks/exhaustive-deps

  // Redraw arrows after blocks finish moving and on resize.
  const [tick, setTick] = useState(0);
  useEffect(() => {
    const t = setTimeout(() => setTick((x) => x + 1), 620);
    const on = () => setTick((x) => x + 1);
    window.addEventListener("resize", on);
    return () => {
      clearTimeout(t);
      window.removeEventListener("resize", on);
    };
  }, [step]);
  useLayoutEffect(() => {
    if (tick === 0) return;
    const wrap = wrapRef.current;
    if (!wrap || !mem) return;
    const base = wrap.getBoundingClientRect();
    setArrows(
      names
        .map(({ name, oid }) => {
          const row = wrap.querySelector(`[data-name="${CSS.escape(name)}"]`);
          const to = wrap.querySelector(`[data-oid="${oid}"]`);
          if (!row || !to) return null;
          const a = row.getBoundingClientRect();
          const b = to.getBoundingClientRect();
          const x1 = a.right - base.left + 2;
          const y1 = a.top + a.height / 2 - base.top;
          const x2 = b.left - base.left - 4;
          const y2 = b.top + Math.min(26, b.height / 2) - base.top;
          const mx = (x1 + x2) / 2;
          return { key: `${name}->${oid}`, d: `M${x1},${y1} C${mx},${y1} ${mx},${y2} ${x2},${y2}`, fresh: false };
        })
        .filter((x): x is { d: string; key: string; fresh: boolean } => x !== null),
    );
  }, [tick]); // eslint-disable-line react-hooks/exhaustive-deps

  if (!mem) return <div className="muted">Run the code to see memory.</div>;

  return (
    <div className="mem">
      {meter && <MemoryMeter steps={steps} step={step} />}

      <div className="mem-wrap" ref={wrapRef}>
        <div className="mem-names">
          <div className="mem-col-title">Names</div>
          {names.map(({ name, oid }) => (
            <div key={name} className={`mem-name${mem.created.includes(oid) ? " new" : ""}`} data-name={name}>
              <code>{name}</code>
            </div>
          ))}
          {values.map((v) => (
            <div key={v.name} className="mem-name value">
              <code>{v.name}</code>
              <span className="mem-val">{v.repr}</span>
            </div>
          ))}
          {names.length === 0 && values.length === 0 && <div className="muted mem-empty">no variables yet</div>}
        </div>

        <div className="mem-heap">
          <div className="mem-col-title">Memory</div>
          <div className="mem-storages">
            {storages.map(([sid, objs]) => (
              <section key={sid} className={`mem-storage${objs.length > 1 ? " shared" : ""}`}>
                <div className="mem-storage-label">
                  {isTableObj(objs[0]) ? "data" : "storage"} {sid} · {human(objs[0].storageBytes)}
                  {objs.length > 1 &&
                    (isTableObj(objs[0]) ? (
                      <b> · {objs.length} objects share these columns (copy-on-write: a write copies first)</b>
                    ) : (
                      <b> · {objs.length} views share this memory</b>
                    ))}
                </div>
                <div className="mem-objs">
                  {objs.map((o) => (
                    <MemBlock
                      key={o.oid}
                      o={o}
                      isNew={mem.created.includes(o.oid)}
                      mutated={mem.mutated.includes(o.oid)}
                    />
                  ))}
                </div>
              </section>
            ))}
            {storages.length === 0 && <div className="muted mem-empty">memory is empty</div>}
          </div>
        </div>

        <svg className="mem-arrows" aria-hidden>
          <defs>
            <marker id="mem-head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
              <path d="M0,0 L10,5 L0,10 z" fill="var(--accent)" />
            </marker>
          </defs>
          {arrows.map((a) => (
            <path key={a.key} d={a.d} className={a.fresh ? "fresh" : ""} markerEnd="url(#mem-head)" pathLength={1} />
          ))}
        </svg>
        <div className="mem-overlay" ref={overlayRef} aria-hidden />
      </div>
    </div>
  );
}

const MemBlock = memo(MemBlockImpl, (a, b) =>
  a.isNew === b.isNew &&
  a.mutated === b.mutated &&
  a.o.oid === b.o.oid &&
  a.o.isView === b.o.isView &&
  a.o.names.join() === b.o.names.join() &&
  a.o.shape.join() === b.o.shape.join() &&
  JSON.stringify(a.o.tensor?.data) === JSON.stringify(b.o.tensor?.data) &&
  a.o.preview?.data === b.o.preview?.data,
);

function MemBlockImpl({ o, isNew, mutated }: { o: MemObject; isNew: boolean; mutated: boolean }) {
  return (
    <article className={`mem-block${isNew ? " new" : ""}${mutated ? " mutated" : ""}${o.isView ? " view" : ""}`} data-oid={o.oid}>
      <header>
        <span className="mem-oid">{o.oid}</span>
        {o.names.map((n) => (
          <code key={n} className="mem-chip">
            {n}
          </code>
        ))}
        {isNew && <span className="mem-tag new">new</span>}
        {mutated && <span className="mem-tag mut">changed in place</span>}
        {o.isView && <span className="mem-tag view">{isTableObj(o) ? "shares data" : "view"}</span>}
      </header>
      <div className="mem-shape">
        {o.shape.length === 0 ? (
          "scalar"
        ) : (
          o.shape.map((v, i) => (
            <span key={i}>
              {i > 0 && <span className="muted"> × </span>}
              <b style={{ color: axisColor(i) }}>{v}</b>
            </span>
          ))
        )}
        <span className="muted mem-bytes">
          {o.kind === "table" ? "DataFrame" : o.kind === "series" ? `Series · ${o.dtype}` : o.kind === "index" ? `Index · ${o.dtype}` : o.dtype} ·{" "}
          {human(o.bytes)}
        </span>
      </div>
      <Measured shape={o.shape}>
        {o.tensor && (o.tensor.kind === "table" || o.tensor.kind === "series") && o.tensor.size <= TABLE_CELLS_UP_TO ? (
          <div className="mem-table">
            <TableBody t={o.tensor} highlight={NO_HIGHLIGHT} />
          </div>
        ) : o.tensor ? (
          o.tensor.size <= NUMBERS_UP_TO ? (
            <MiniGrid t={o.tensor} />
          ) : (
            <HeatGrid t={o.tensor} />
          )
        ) : o.preview ? (
          <HeatImage p={o.preview} />
        ) : (
          <div className="mem-large muted">no preview</div>
        )}
      </Measured>
    </article>
  );
}

/** Position of `el` inside `root` from layout offsets — unaffected by CSS/Web-Animation transforms. */
function layoutPos(el: HTMLElement, root: HTMLElement): { left: number; top: number } {
  let left = 0;
  let top = 0;
  let n: HTMLElement | null = el;
  while (n && n !== root) {
    left += n.offsetLeft;
    top += n.offsetTop;
    n = n.offsetParent as HTMLElement | null;
  }
  return { left, top };
}

const NUMBERS_UP_TO = 64; // above this, cells are coloured but unlabeled (hover for the value)
const TABLE_CELLS_UP_TO = 120; // pandas: small tables are drawn as tables (names, index, text cells)
const NO_HIGHLIGHT = { active: false, marks: new Map() };

/** pandas DataFrame / Series / Index (the runner sends kind; older results don't have it). */
const isTableObj = (o: MemObject) => o.kind === "table" || o.kind === "series" || o.kind === "index";

/** The rows/cols of the matrix as dimension brackets, like the shape diagrams. */
function Measured({ shape, children }: { shape: number[]; children: React.ReactNode }) {
  const rank = shape.length;
  const rows = rank >= 2 ? shape[rank - 2] : 1;
  const cols = rank >= 1 ? shape[rank - 1] : 1;
  const tiles = rank >= 3 ? shape.slice(0, -2).reduce((a, b) => a * b, 1) : 1;
  return (
    <div className="mem-measured">
      {rank >= 2 && (
        <div className="dim dim-v mem-dim-v" style={{ color: axisColor(rank - 2) }}>
          <span>{tiles > 1 ? `${tiles}×${rows}` : rows}</span>
        </div>
      )}
      <div className="mem-measured-body">
        {children}
        {rank >= 1 && (
          <div className="dim dim-h" style={{ color: axisColor(rank - 1) }}>
            <span>{cols}</span>
          </div>
        )}
      </div>
    </div>
  );
}

/** Every value, with numbers (small tensors). 3-D+ tensors stack their tiles. */
function MiniGrid({ t }: { t: TensorData }) {
  const format = useMemo(() => makeFormatter(t), [t]);
  const cols = t.rank >= 1 ? t.shape[t.rank - 1] : 1;
  const rows = Math.max(1, t.size / cols);
  const tileRows = t.rank >= 3 ? t.shape[t.rank - 2] : 0;
  const cells = [];
  for (let i = 0; i < rows; i++)
    for (let j = 0; j < cols; j++) {
      const flat = i * cols + j;
      cells.push(
        <div
          key={flat}
          className={`mem-cell${tileRows && i % tileRows === 0 && i > 0 ? " seam" : ""}`}
          style={{ background: cellColor(t, flat) }}
        >
          {format(flat)}
        </div>,
      );
    }
  return (
    <div className="mem-grid" style={{ gridTemplateColumns: `repeat(${cols}, auto)` }}>
      {cells}
    </div>
  );
}

/** Every value as a coloured cell (medium tensors); hover shows the number. */
function HeatGrid({ t }: { t: TensorData }) {
  const format = useMemo(() => makeFormatter(t), [t]);
  const cols = t.rank >= 1 ? t.shape[t.rank - 1] : 1;
  const rows = Math.max(1, t.size / cols);
  const cell = Math.max(4, Math.min(14, Math.floor(260 / Math.max(cols, rows))));
  const tileRows = t.rank >= 3 ? t.shape[t.rank - 2] : 0;
  const cells = [];
  for (let i = 0; i < rows; i++)
    for (let j = 0; j < cols; j++) {
      const flat = i * cols + j;
      cells.push(
        <div
          key={flat}
          className={`mem-hcell${tileRows && i % tileRows === 0 && i > 0 ? " seam" : ""}`}
          style={{ background: cellColor(t, flat) ?? "var(--cell-bg)", width: cell, height: cell }}
          title={format(flat)}
        />,
      );
    }
  return (
    <div className="mem-hgrid" style={{ gridTemplateColumns: `repeat(${cols}, ${cell}px)` }}>
      {cells}
    </div>
  );
}

/** A big tensor drawn as an image: one pixel-block per (sampled) value. */
function HeatImage({ p }: { p: MemPreview }) {
  const ref = useRef<HTMLCanvasElement>(null);
  // Fit the image, but never let an extreme aspect (32×784) shrink to a sliver:
  // stretch the short side to a readable minimum. The brackets show the true sizes.
  const maxW = 320;
  const maxH = 220;
  const scale = Math.min(12, maxW / p.cols, maxH / p.rows);
  const w = Math.round(Math.min(maxW, Math.max(56, p.cols * scale)));
  const h = Math.round(Math.min(maxH, Math.max(56, p.rows * scale)));
  useEffect(() => {
    const canvas = ref.current;
    if (!canvas) return;
    const bytes = Uint8Array.from(atob(p.data), (c) => c.charCodeAt(0));
    canvas.width = p.cols;
    canvas.height = p.rows;
    const ctx = canvas.getContext("2d")!;
    const img = ctx.createImageData(p.cols, p.rows);
    const pos = rgb("--heat-pos");
    const neg = rgb("--heat-neg");
    const base = rgb("--cell-bg");
    const diverging = p.min < 0 && p.max > 0;
    const zero = diverging ? (-p.min / (p.max - p.min)) * 255 : 0;
    for (let i = 0; i < bytes.length; i++) {
      const v = bytes[i];
      let c: number[];
      let k: number;
      if (diverging) {
        const above = v >= zero;
        k = above ? (v - zero) / (255 - zero || 1) : (zero - v) / (zero || 1);
        c = above ? pos : neg;
        k *= 0.85;
      } else {
        k = 0.08 + (v / 255) * 0.8;
        c = pos;
      }
      img.data[i * 4] = base[0] + (c[0] - base[0]) * k;
      img.data[i * 4 + 1] = base[1] + (c[1] - base[1]) * k;
      img.data[i * 4 + 2] = base[2] + (c[2] - base[2]) * k;
      img.data[i * 4 + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
  }, [p]);
  const seams = p.tileRows ? Math.floor(p.rows / Math.max(1, p.tileRows / p.rowStep)) : 0;
  return (
    <div className="mem-image-wrap">
      <div className="mem-image" style={{ width: w, height: h }}>
        <canvas ref={ref} className="mem-canvas" style={{ width: w, height: h }} />
        {Array.from({ length: Math.max(0, seams - 1) }, (_, i) => (
          <div key={i} className="mem-seam" style={{ top: ((i + 1) * h) / seams }} />
        ))}
      </div>
      <div className="muted mem-more">
        {fmtRange(p.min)} … {fmtRange(p.max)}
        {(p.rowStep > 1 || p.colStep > 1) && ` · every ${p.rowStep > 1 ? `${p.rowStep}th row` : ""}${p.rowStep > 1 && p.colStep > 1 ? ", " : ""}${p.colStep > 1 ? `${p.colStep}th column` : ""} shown`}
      </div>
    </div>
  );
}

const fmtRange = (v: number) => (Number.isInteger(v) ? String(v) : v.toPrecision(3));

/** A CSS colour token as [r, g, b] (resolves var() through the browser). */
function rgb(token: string): number[] {
  const probe = document.createElement("span");
  probe.style.color = `var(${token})`;
  document.body.appendChild(probe);
  const m = getComputedStyle(probe).color.match(/[\d.]+/g) ?? ["0", "0", "0"];
  probe.remove();
  return m.slice(0, 3).map(Number);
}

/** "Memory in use" bar: total bytes after this step, scaled to the run's peak. */
export function MemoryMeter({ steps, step }: { steps: ExecStep[]; step: number }) {
  const maxBytes = useMemo(() => Math.max(1, ...steps.map((s) => s.memory?.totalBytes ?? 0)), [steps]);
  const mem = steps[step]?.memory;
  if (!mem) return null;
  return (
    <div className="mem-meter">
      <span className="mem-meter-label">Memory in use</span>
      <div className="mem-bar">
        <div className="mem-bar-fill" style={{ width: `${(mem.totalBytes / maxBytes) * 100}%` }} />
      </div>
      <span className="mem-meter-num">{human(mem.totalBytes)}</span>
      <span className="muted mem-meter-sub">
        {mem.objects.length} {mem.objects.some(isTableObj) ? "object" : "tensor"}
        {mem.objects.length === 1 ? "" : "s"} · {mem.storages} {mem.objects.some(isTableObj) ? "data block" : "storage"}
        {mem.storages === 1 ? "" : "s"}
        {mem.freed.length > 0 && <span className="mem-freed-note"> · freed {mem.freed.map((f) => f.names.join("/") || f.oid).join(", ")}</span>}
        <span className="mem-peak"> · peak {human(maxBytes)}</span>
      </span>
    </div>
  );
}
