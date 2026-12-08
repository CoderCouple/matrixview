import { useEffect, useState, type ReactNode } from "react";
import { api, type InputRequest, type Setup, type SyntaxExample, type SyntaxInfo } from "../api";
import type { RunResult } from "../tensor";
import { Md } from "./Lesson";
import { ShapeDiagram } from "./ShapeDiagram";

/** Signature, parameters and runnable examples with the library's real output. */
export function SyntaxView({ backend, op, onTry }: { backend: string; op: string; onTry: (setup: Setup) => void }) {
  const [info, setInfo] = useState<SyntaxInfo | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let live = true;
    setInfo(null);
    setError(null);
    api
      .syntax(backend, op)
      .then((s) => live && setInfo(s))
      .catch((e) => live && setError(e.message));
    return () => {
      live = false;
    };
  }, [backend, op]);

  if (error) return <div className="error">{error}</div>;
  if (!info) return <div className="muted">Loading syntax…</div>;

  const positional = info.params.filter((p) => !p.keyword);
  const keyword = info.params.filter((p) => p.keyword);

  return (
    <div className="syntax">
      <section className="lesson-sec">
        <h3>
          <span className="sec-icon">ƒ</span> Signature
          {info.docsUrl && (
            <a className="docs-link" href={info.docsUrl} target="_blank" rel="noreferrer">
              Official docs ↗
            </a>
          )}
        </h3>
        <div className="qualname">{info.qualname}</div>
        {info.signatures.map((sig) => (
          <pre key={sig} className="signature">
            {highlightSignature(sig)}
          </pre>
        ))}
        {info.signatures.length > 1 && <p className="muted small">Overloads: the same function accepts each of these forms.</p>}
        {info.summary && <Md>{info.summary}</Md>}
      </section>

      <section className="lesson-sec">
        <h3>
          <span className="sec-icon">⚙</span> Parameters
        </h3>
        <ParamTable params={positional} />
        {keyword.length > 0 && (
          <>
            <div className="param-group">Keyword-only (after *)</div>
            <ParamTable params={keyword} />
          </>
        )}
      </section>

      <section className="lesson-sec">
        <h3>
          <span className="sec-icon">›_</span> Examples
          <span className="muted small">every output below is exactly what PyTorch prints</span>
        </h3>
        <div className="examples">
          {info.examples.map((ex) => (
            <div key={ex.title} className="example">
              <div className="example-head">
                <b>{ex.title}</b>
                {ex.note && <span className="muted">{ex.note}</span>}
                <span className="example-actions">
                  <CopyButton text={ex.code} />
                  <button className="link-btn" onClick={() => onTry(ex.setup)}>
                    ▶ Open in Play
                  </button>
                </span>
              </div>
              <div className="example-body">
                <div className="example-code">
                  <pre className="code-block">{highlightPython(ex.code)}</pre>
                  <div className="output-label">Output</div>
                  <pre className="output-block">{ex.output}</pre>
                </div>
                <ExampleShape backend={backend} op={op} example={ex} />
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

function ParamTable({ params }: { params: SyntaxInfo["params"] }) {
  if (params.length === 0) return <p className="muted small">None.</p>;
  return (
    <div className="param-table">
      {params.map((p) => (
        <div key={p.name} className="param-row">
          <div className="param-name">
            <code>{p.name}</code>
            {p.type && <span className="param-type">{p.type}</span>}
          </div>
          <div className="param-desc">{p.desc ? <Md>{p.desc}</Md> : <span className="muted">—</span>}</div>
        </div>
      ))}
    </div>
  );
}

function CopyButton({ text }: { text: string }) {
  const [copied, setCopied] = useState(false);
  return (
    <button
      className="link-btn"
      onClick={() => {
        navigator.clipboard
          ?.writeText(text)
          .then(() => {
            setCopied(true);
            setTimeout(() => setCopied(false), 1200);
          })
          .catch(() => {});
      }}
    >
      {copied ? "✓ Copied" : "Copy"}
    </button>
  );
}

// ---- tiny highlighters (no dependency; enough for signatures + generated examples) ----

function highlightSignature(sig: string): ReactNode {
  const m = sig.match(/^([\w.]+)\((.*)\)(\s*→\s*(.+))?$/);
  if (!m) return sig;
  const [, name, args, , ret] = m;
  const parts = args.split(/,\s*/).filter(Boolean);
  return (
    <>
      <span className="tk-fn">{name}</span>(
      {parts.map((a, i) => {
        const [pname, def] = a.split("=");
        return (
          <span key={i}>
            {i > 0 && ", "}
            {pname === "*" || pname === "/" ? (
              <span className="tk-op">{pname}</span>
            ) : (
              <span className="tk-param">{pname}</span>
            )}
            {def !== undefined && (
              <>
                =<span className="tk-num">{def}</span>
              </>
            )}
          </span>
        );
      })}
      ){ret && (
        <>
          {" → "}
          <span className="tk-type">{ret}</span>
        </>
      )}
    </>
  );
}

const PY_TOKEN =
  /(#[^\n]*)|('(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")|\b(import|as|from|print|True|False|None)\b|\b(\d+\.?\d*(?:e-?\d+)?)\b|\b([A-Za-z_]\w*)(?=\()/g;

function highlightPython(code: string): ReactNode {
  const out: ReactNode[] = [];
  let last = 0;
  let key = 0;
  for (const m of code.matchAll(PY_TOKEN)) {
    if (m.index! > last) out.push(code.slice(last, m.index));
    const cls = m[1] ? "tk-comment" : m[2] ? "tk-str" : m[3] ? "tk-kw" : m[4] ? "tk-num" : "tk-fn";
    out.push(
      <span key={key++} className={cls}>
        {m[0]}
      </span>,
    );
    last = m.index! + m[0].length;
  }
  out.push(code.slice(last));
  return out;
}

/** The shape & size diagram for one example, from running its exact setup. */
function ExampleShape({ backend, op, example }: { backend: string; op: string; example: SyntaxExample }) {
  const [result, setResult] = useState<RunResult | null>(null);
  const [failed, setFailed] = useState(false);
  const key = JSON.stringify(example.setup);

  useEffect(() => {
    let live = true;
    const ctrl = new AbortController();
    setResult(null);
    setFailed(false);
    api
      .run(
        {
          backend,
          op,
          // Lesson/syntax setups are partial input specs; the backend fills in defaults.
          inputs: example.setup.inputs as Record<string, InputRequest>,
          params: example.setup.params,
          seed: 0,
        },
        ctrl.signal,
      )
      .then((r) => live && setResult(r))
      .catch((e) => live && e.name !== "AbortError" && setFailed(true));
    return () => {
      live = false;
      ctrl.abort();
    };
  }, [backend, op, key]); // eslint-disable-line react-hooks/exhaustive-deps

  if (failed) return null;
  const params = Object.entries(example.setup.params ?? {})
    .map(([k, v]) => `${k}=${v === null ? "None" : Array.isArray(v) ? `(${v.join(", ")})` : String(v)}`)
    .join(", ");
  return (
    <div className="example-shape">
      <div className="output-label example-shape-label">Shape &amp; size</div>
      {result ? <ShapeDiagram result={result} opName={op} paramText={params} compact /> : <div className="compare-loading muted">…</div>}
    </div>
  );
}
