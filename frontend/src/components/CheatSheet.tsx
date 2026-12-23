// The cheat sheet of a track: sections of one-line idioms, each with its syntax, a one-line description and a
// visual of what it really gives back (inputs → output), computed by the backend from the real library.

import { useEffect, useMemo, useState } from "react";
import { api, type CheatEntry, type CheatSheet, type CheatVisual, type OpSpec } from "../api";
import type { RunResult, TensorData } from "../tensor";
import { TRACK_LABEL, openInPlayground, type Track } from "../routes";
import { REPO_URL } from "./GitHubStar";
import { highlightPython } from "./highlight";
import { Md } from "./Lesson";
import { ShapeDiagram } from "./ShapeDiagram";
import { TensorView } from "./TensorView";

const NO_HIGHLIGHT = { active: false, marks: new Map() };
const ARRAY_KINDS = new Set(["scalar", "vector", "matrix", "tensor"]);

const isTensor = (v: CheatVisual): v is TensorData => "rank" in v;

function Visual({ v }: { v: CheatVisual }) {
  if (isTensor(v)) return <TensorView tensor={v} highlight={NO_HIGHLIGHT} />;
  if (v.kind === "shape")
    return (
      <div className="cs-chip">
        <span className="cs-chip-name">{v.name}</span> shape <code>({v.shape.join(", ")})</code>
        <span className="muted"> · {v.type}</span>
      </div>
    );
  if (v.kind === "module")
    return (
      <div className="cs-module">
        <div className="cs-module-head">
          <code>{v.type}</code>
        </div>
        {v.params.length > 0 ? (
          <ul>
            {v.params.map((p) => (
              <li key={p.name}>
                <code>{p.name}</code> <span className="cs-shape">({p.shape.join(", ")})</span>
              </li>
            ))}
          </ul>
        ) : (
          <div className="muted cs-module-none">no parameters</div>
        )}
      </div>
    );
  if (v.kind === "list")
    return (
      <div className="cs-list">
        {v.items.map((item, i) => (
          <Visual key={i} v={item} />
        ))}
        {v.more > 0 && <span className="muted">+{v.more} more</span>}
      </div>
    );
  return (
    <div className="cs-chip">
      <code className="cs-repr">{v.repr}</code>
      <span className="muted"> · {v.type}</span>
    </div>
  );
}

/** Inputs → output shapes, like the op pages draw them (arrays only). */
function Shapes({ e }: { e: CheatEntry }) {
  const tensors = [...e.inputs, ...(e.output ? [e.output] : [])].filter(isTensor).filter((t) => ARRAY_KINDS.has(t.kind) && t.rank >= 1);
  if (!e.output || !isTensor(e.output) || !ARRAY_KINDS.has(e.output.kind) || e.output.rank < 1) return null;
  // only when the line turns inputs into a new shape; a grid already shows its own size
  if (tensors.length < 2) return null;
  const result: RunResult = {
    version: 1, backend: "", op: "", code: "", tensors, edges: [], traceNote: null, explain: { rule: "", items: null, note: null },
  };
  return (
    <div className="cs-shapes">
      <ShapeDiagram result={result} opName="" paramText="" compact />
    </div>
  );
}

function Entry({ e, ops, onOpenOp }: { e: CheatEntry; ops: OpSpec[]; onOpenOp: (op: string) => void }) {
  const [copied, setCopied] = useState(false);
  const op = e.op ? ops.find((o) => o.name === e.op) : undefined;
  const copy = () => {
    navigator.clipboard?.writeText(e.code).then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 1200);
    });
  };
  const hasVisual = e.inputs.length > 0 || e.output || e.printed;
  return (
    <article className="cs-entry">
      <div className="cs-code-row">
        <pre className="cs-code">
          <code>{highlightPython(e.code)}</code>
        </pre>
        <div className="cs-actions">
          <button className="cs-btn" onClick={copy} title="Copy the code">
            {copied ? "✓" : "⧉"}
          </button>
          {e.try && (
            <button className="cs-btn" onClick={() => openInPlayground(e.try!)} title="Run it in the playground">
              ▶
            </button>
          )}
        </div>
      </div>
      <div className="cs-desc">
        <Md>{e.desc}</Md>
        {op && (
          <a
            className="cs-op"
            href="#"
            onClick={(ev) => {
              ev.preventDefault();
              onOpenOp(op.name);
            }}
          >
            {op.name} →
          </a>
        )}
      </div>
      {hasVisual && (
        <div className="cs-visual">
          <div className="cs-flow">
            <Shapes e={e} />
            {e.inputs.map((v, i) => (
              <Visual key={i} v={v} />
            ))}
            {e.inputs.length > 0 && e.output && <span className="cs-arrow">→</span>}
            {e.output && (
              <div className="cs-out">
                {e.badge && <span className="cs-badge">{e.badge}</span>}
                <Visual v={e.output} />
              </div>
            )}
          </div>
          {e.printed && <pre className="cs-printed">{e.printed}</pre>}
        </div>
      )}
      {!hasVisual && e.badge && <span className="cs-badge solo">{e.badge}</span>}
    </article>
  );
}

const cache: Record<string, Promise<CheatSheet | null>> = {};

export function CheatSheetView({ backend, track, ops, onOpenOp }: { backend: string; track: Track; ops: OpSpec[]; onOpenOp: (op: string) => void }) {
  const [sheet, setSheet] = useState<CheatSheet | null | "missing">(null);
  const [query, setQuery] = useState("");
  useEffect(() => {
    let live = true;
    setSheet(null);
    cache[backend] ??= api.cheatsheet(backend).catch(() => null);
    cache[backend].then((s) => live && setSheet(s ?? "missing"));
    return () => {
      live = false;
    };
  }, [backend]);

  // a link to a section (/pytorch/cheatsheet#cs-gpu-device) scrolls there once the sheet is in
  useEffect(() => {
    if (sheet && sheet !== "missing" && location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView();
  }, [sheet]);

  const sections = useMemo(() => {
    if (!sheet || sheet === "missing") return [];
    const q = query.trim().toLowerCase();
    if (!q) return sheet.sections;
    return sheet.sections
      .map((s) => ({ ...s, entries: s.entries.filter((e) => (e.code + " " + e.desc + " " + s.title).toLowerCase().includes(q)) }))
      .filter((s) => s.entries.length > 0);
  }, [sheet, query]);

  if (sheet === null) return <div className="cs-page muted">Loading the cheat sheet…</div>;
  if (sheet === "missing") return <div className="cs-page muted">The {TRACK_LABEL[track]} cheat sheet is on its way.</div>;
  const count = sheet.sections.reduce((n, s) => n + s.entries.length, 0);
  const anchor = (t: string) => "cs-" + t.toLowerCase().replace(/[^a-z0-9]+/g, "-");

  return (
    <div className="cs-page">
      <header className="cs-head">
        <h2>{sheet.title}</h2>
        <p className="cs-intro">
          {sheet.intro} <span className="muted">{count} lines · every output computed by running {TRACK_LABEL[track]}.</span>
        </p>
        <div className="cs-tools">
          <input
            className="cs-search"
            type="search"
            placeholder="Filter: reshape, dtype, groupby…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <button className="cs-print" onClick={() => window.print()} title="Print or save as PDF">
            ⎙ Print / PDF
          </button>
        </div>
        {!query && (
          <nav className="cs-toc">
            {sheet.sections.map((s) => (
              <a key={s.title} href={`#${anchor(s.title)}`}>
                {s.title}
              </a>
            ))}
          </nav>
        )}
      </header>
      {sections.length === 0 && <p className="muted">Nothing matches “{query}”.</p>}
      {sections.map((s) => (
        <section key={s.title} id={anchor(s.title)} className="cs-section">
          <h3>{s.title}</h3>
          {s.blurb && <p className="cs-blurb">{s.blurb}</p>}
          <div className="cs-grid">
            {s.entries.map((e) => (
              <Entry key={e.code} e={e} ops={ops} onOpenOp={onOpenOp} />
            ))}
          </div>
        </section>
      ))}
      <p className="cs-foot muted">
        Missing an idiom?{" "}
        <a href={`${REPO_URL}/blob/main/backend/flowviz/content/cheatsheets/${backend}.yaml`} target="_blank" rel="noreferrer">
          Add it on GitHub
        </a>{" "}
        — one YAML entry, checked against the real library.
      </p>
    </div>
  );
}
