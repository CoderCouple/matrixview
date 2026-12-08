import type { ReactNode } from "react";
import { MAX_TERMS, fmtNum, refsIn, runningValue, termsOf, toText, visibleIndices } from "../expr";
import { label, rawValue, type Explain, type ExprNode, type TensorData } from "../tensor";
import type { ElementRef } from "../trace";

/**
 * The math between inputs and outputs: the op's rule, and for the focused
 * output element its calculation — symbolic, numbers substituted, partial
 * results, value. Hovering a term highlights its input cells.
 */
export function MathCard({
  code,
  params,
  explain,
  tensors,
  focus,
  linkedCount,
  term,
  onTermHover,
}: {
  code: string;
  params: ReactNode;
  explain: Explain | null;
  tensors: TensorData[];
  focus: ElementRef | null;
  linkedCount: number;
  term: number | null; // term-by-term animation: index of the current term
  onTermHover: (refs: ElementRef[]) => void;
}) {
  const focused = focus && tensors.find((t) => t.id === focus.tid);
  const node = focus && focused?.role === "output" ? (explain?.items?.[focus.tid]?.[focus.flat] ?? null) : null;

  return (
    <section className="op-card math-card">
      <div className="math-head">
        <span className="step-num">2</span>
        <code className="code">{code}</code>
      </div>
      {params}
      {explain?.rule && (
        <div className="rule">
          <span className="rule-tag">rule</span>
          <span>{explain.rule}</span>
        </div>
      )}
      <div className="calc" aria-live="polite">
        {node && focused ? (
          <Calculation node={node} out={focused} flat={focus!.flat} tensors={tensors} term={term} onTermHover={onTermHover} />
        ) : focused && focus ? (
          <p className="muted calc-hint">
            <code>{label(focused, focus.flat)}</code> = {rawValue(focused, focus.flat)} is read by {linkedCount} output
            element{linkedCount === 1 ? "" : "s"}. Hover an output cell to see its calculation.
          </p>
        ) : (
          <p className="muted calc-hint">
            {explain?.note ?? "Hover (or tap) an output cell, or press ▶ play, to see exactly how it is calculated."}
          </p>
        )}
      </div>
    </section>
  );
}

function Calculation({
  node,
  out,
  flat,
  tensors,
  term,
  onTermHover,
}: {
  node: ExprNode;
  out: TensorData;
  flat: number;
  tensors: TensorData[];
  term: number | null;
  onTermHover: (refs: ElementRef[]) => void;
}) {
  const lhs = label(out, flat);
  const terms = termsOf(node);
  const isCopy = node.op === "ref" || node.op === "pick";

  // Remaining lines as plain text; drop ones identical to the previous line.
  const lines: string[] = [];
  for (const mode of ["num", "partial"] as const) {
    const text = toText(node, mode, tensors);
    if (text !== lines[lines.length - 1]) lines.push(text);
  }
  const value = rawValue(out, flat);
  if (lines[lines.length - 1] === fmtNum(Number(value)) || lines[lines.length - 1] === value) lines.pop();

  const running = term !== null && terms.length > 1 ? runningValue(node, term) : null;

  return (
    <div className="calc-lines">
      <div className="calc-line">
        <span className="lhs">{lhs}</span>
        <span className="eq">=</span>
        <SymbolicTerms node={node} tensors={tensors} term={term} onTermHover={onTermHover} />
      </div>
      {lines.map((l, i) => (
        <div key={i} className="calc-line">
          <span className="lhs" />
          <span className="eq">=</span>
          <span className="num">{l}</span>
        </div>
      ))}
      <div className="calc-line result">
        <span className="lhs" />
        <span className="eq">=</span>
        <span>
          <b>{value}</b>
          {isCopy && <span className="muted"> · value copied, no arithmetic</span>}
        </span>
      </div>
      {running !== null && term !== null && (
        <div className="running">
          after term {term + 1} of {terms.length}: running {node.op === "sum" ? "total" : "product"} ={" "}
          <b>{fmtNum(running)}</b>
        </div>
      )}
    </div>
  );
}

/** The symbolic line, split into hoverable top-level terms. */
function SymbolicTerms({
  node,
  tensors,
  term,
  onTermHover,
}: {
  node: ExprNode;
  tensors: TensorData[];
  term: number | null;
  onTermHover: (refs: ElementRef[]) => void;
}) {
  const terms = termsOf(node);
  if (terms.length === 1) {
    return (
      <span className="term" onMouseEnter={() => onTermHover(refsIn(node))} onMouseLeave={() => onTermHover([])}>
        {toText(node, "sym", tensors)}
      </span>
    );
  }
  const joiner = node.op === "sum" ? " + " : " · ";
  const parts: ReactNode[] = [];
  visibleIndices(terms.length, term).forEach((i, n) => {
    if (n > 0) parts.push(<span key={`j${n}`}>{joiner}</span>);
    if (i === "gap") {
      parts.push(
        <span key={`g${n}`} className="muted">
          …
        </span>,
      );
      return;
    }
    const t = terms[i];
    const text = toText(t, "sym", tensors);
    const needsParens = node.op === "mul" && (t.op === "sum" || t.op === "sub");
    parts.push(
      <span
        key={i}
        className={`term${term === i ? " term-current" : ""}${term !== null && i > term ? " term-later" : ""}`}
        onMouseEnter={() => onTermHover(refsIn(t))}
        onMouseLeave={() => onTermHover([])}
        title={`${toText(t, "num", tensors)} = ${fmtNum(t.v)}`}
      >
        {needsParens ? `(${text})` : text}
      </span>,
    );
  });
  return (
    <span>
      {parts}
      {terms.length > MAX_TERMS && <span className="muted"> ({terms.length} terms)</span>}
    </span>
  );
}
