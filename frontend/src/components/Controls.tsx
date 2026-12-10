import { useEffect, useMemo, useRef, useState } from "react";
import type { InitKind, OpSpec, ParamSpec, Setup, TensorArgSpec } from "../api";
import { hasPlayground, navigate, playgroundPath } from "../routes";

// ---- op sidebar ----------------------------------------------------------------

export function OpSidebar({
  ops,
  selected,
  open,
  onSelect,
  progress,
}: {
  ops: OpSpec[];
  selected: string | null;
  open: boolean;
  onSelect: (name: string) => void;
  progress: Record<string, number>; // op -> best quiz score (of 5)
}) {
  const [query, setQuery] = useState("");
  const [closed, setClosed] = useState<Set<string>>(new Set());
  const toggle = (c: string) =>
    setClosed((prev) => {
      const next = new Set(prev);
      if (next.has(c)) next.delete(c);
      else next.add(c);
      return next;
    });
  const searchRef = useRef<HTMLInputElement>(null);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "/" && !(e.target as HTMLElement).closest("input, select, textarea")) {
        e.preventDefault();
        searchRef.current?.focus();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);
  const groups = useMemo(() => {
    const q = query.trim().toLowerCase();
    const map = new Map<string, OpSpec[]>();
    for (const op of ops) {
      if (q && !op.name.includes(q) && !op.category.toLowerCase().includes(q)) continue;
      map.set(op.category, [...(map.get(op.category) ?? []), op]);
    }
    return [...map.entries()];
  }, [ops, query]);

  return (
    <nav className={`sidebar${open ? " open" : ""}`}>
      {hasPlayground() && (
      <a
        href={playgroundPath()}
        className="side-link"
        onClick={(e) => {
          e.preventDefault();
          navigate(playgroundPath());
        }}
      >
        <span>⌨</span> Code playground
      </a>
      )}
      <div className="search-wrap">
        <span className="search-icon" aria-hidden>
          ⌕
        </span>
        <input
          ref={searchRef}
          className="search"
          type="search"
          placeholder="Search ops"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <kbd>/</kbd>
      </div>
      {groups.map(([category, list]) => (
        <section key={category} style={{ "--cat": categoryColor(category) } as React.CSSProperties}>
          <h3>
            <button className="cat-head" onClick={() => toggle(category)} aria-expanded={!closed.has(category) || !!query}>
              <span className="chev">{closed.has(category) && !query ? "▸" : "▾"}</span>
              <i className="cat-dot" />
              {category}
              <span className="count">{list.length}</span>
            </button>
          </h3>
          {(!closed.has(category) || query) && list.map((op) => (
            <button
              key={op.name}
              className={`op-btn${op.name === selected ? " active" : ""}`}
              onClick={() => onSelect(op.name)}
            >
              {op.name}
              {op.hasLesson && (
                <span
                  className={`op-badge${progress[op.name] === 5 ? " done" : ""}`}
                  title={progress[op.name] !== undefined ? `Quiz best: ${progress[op.name]}/5` : "Has a lesson"}
                >
                  {progress[op.name] === 5 ? "✓" : progress[op.name] !== undefined ? `${progress[op.name]}/5` : "●"}
                </span>
              )}
            </button>
          ))}
        </section>
      ))}
      {groups.length === 0 && <p className="muted">No ops match “{query}”.</p>}
    </nav>
  );
}

const CATEGORIES = ["Creation", "Elementwise", "Activation", "Reduction", "Shape", "Indexing", "Linear algebra", "Neural net"];
// pandas categories reuse the same palette, in their own order.
const PANDAS_CATEGORIES = ["Create & inspect", "Select", "Clean", "Transform", "Aggregate", "Combine", "Reshape"];

function categoryColor(category: string): string {
  const i = CATEGORIES.indexOf(category) >= 0 ? CATEGORIES.indexOf(category) : PANDAS_CATEGORIES.indexOf(category);
  return `var(--cat-${i < 0 ? 0 : i})`;
}

// ---- tensor input editor ---------------------------------------------------------

export interface InputState {
  shape: string; // as typed, e.g. "3, 4"
  init: InitKind;
  dtype: string;
  low: number;
  high: number;
  values?: unknown; // explicit values from a lesson setup; cleared on any edit
}

export function initialInput(arg: TensorArgSpec): InputState {
  return { shape: arg.shape.join(", "), init: arg.init, dtype: arg.dtype, low: arg.low, high: arg.high };
}

/** Inputs/params for `op` with a lesson setup (example, preset, quiz) applied over the defaults. */
export function applySetup(op: OpSpec, setup: Setup): { inputs: Record<string, InputState>; params: Record<string, ParamValue> } {
  const inputs = Object.fromEntries(
    op.inputs.map((a) => {
      const base = initialInput(a);
      const o = setup.inputs[a.name];
      if (!o) return [a.name, base];
      return [
        a.name,
        {
          ...base,
          ...(o.shape
            ? { shape: o.shape.join(", ") }
            : o.rows !== undefined // pandas: a sample table with this many rows
              ? { shape: [o.rows, ...a.shape.slice(1)].join(", ") }
              : o.values !== undefined
                ? { shape: nestedShape(o.values).join(", ") }
                : {}),
          ...(o.init ? { init: o.init } : {}),
          ...(o.dtype ? { dtype: o.dtype } : {}),
          ...(o.low !== undefined ? { low: o.low } : {}),
          ...(o.high !== undefined ? { high: o.high } : {}),
          ...(o.values !== undefined ? { values: o.values } : {}),
        },
      ];
    }),
  );
  const params = Object.fromEntries(
    op.params.map((p) => {
      const v = setup.params[p.name];
      return [p.name, v === undefined ? initialParam(p) : initialParam({ ...p, default: v })];
    }),
  );
  return { inputs, params };
}

/** Shape of a nested list, e.g. [[1, 2, 3], [4, 5, 6]] -> [2, 3]. */
function nestedShape(v: unknown): number[] {
  const shape: number[] = [];
  for (let cur = v; Array.isArray(cur); cur = cur[0]) shape.push(cur.length);
  return shape;
}

/** "3, 4" -> [3, 4]; "" -> [] (scalar); null if invalid. */
export function parseShape(text: string): number[] | null {
  const parts = text.replace(/[()[\]]/g, "").split(",").map((p) => p.trim()).filter(Boolean);
  const dims = parts.map(Number);
  return dims.every((d) => Number.isInteger(d) && d >= 0) ? dims : null;
}

const INITS: InitKind[] = ["arange", "randn", "rand", "randint", "ones", "zeros", "bool"];
const DTYPES = ["float32", "float64", "int64", "int32", "bool"];

export function InputEditor({
  name,
  value,
  onChange,
  spec,
}: {
  name: string;
  value: InputState;
  onChange: (v: InputState) => void;
  spec?: TensorArgSpec;
}) {
  const valid = parseShape(value.shape) !== null;
  const set = (patch: Partial<InputState>) => onChange({ ...value, ...patch, values: undefined });
  if (spec?.kind) {
    // A pandas sample table: pick how many rows; the columns are fixed by the dataset.
    const dims = parseShape(value.shape) ?? spec.shape;
    const rows = dims[0] ?? spec.rows ?? 1;
    return (
      <div className="input-editor">
        <span className="arg-name">{name}</span>
        <span className="dataset-chip" title={spec.about}>
          {spec.column ? `${spec.dataset}['${spec.column}']` : spec.dataset}
        </span>
        <label>
          rows
          <input
            type="range"
            min={1}
            max={spec.maxRows ?? rows}
            value={rows}
            onChange={(e) => set({ shape: [Number(e.target.value), ...dims.slice(1)].join(", ") })}
          />
          <b className="num-out">{rows}</b>
        </label>
        <span className="muted dataset-about">{spec.about}</span>
      </div>
    );
  }
  return (
    <div className="input-editor">
      <span className="arg-name">{name}</span>
      <label>
        shape
        <input
          className={`shape-input${valid ? "" : " invalid"}`}
          value={value.shape}
          onChange={(e) => set({ shape: e.target.value })}
          placeholder="scalar"
          spellCheck={false}
        />
      </label>
      <label>
        init
        <select
          value={value.values !== undefined ? "custom" : value.init}
          onChange={(e) => set({ init: e.target.value as InitKind })}
        >
          {value.values !== undefined && <option value="custom">custom values</option>}
          {INITS.map((i) => (
            <option key={i}>{i}</option>
          ))}
        </select>
      </label>
      <label>
        dtype
        <select value={value.dtype} onChange={(e) => set({ dtype: e.target.value })}>
          {[...new Set([value.dtype, ...DTYPES])].map((d) => (
            <option key={d}>{d}</option>
          ))}
        </select>
      </label>
      {value.init === "randint" && (
        <>
          <label>
            low
            <input type="number" className="num" value={value.low} onChange={(e) => set({ low: +e.target.value })} />
          </label>
          <label>
            high
            <input type="number" className="num" value={value.high} onChange={(e) => set({ high: +e.target.value })} />
          </label>
        </>
      )}
    </div>
  );
}

// ---- param form ---------------------------------------------------------------------

export type ParamValue = string | boolean;

export function initialParam(p: ParamSpec): ParamValue {
  if (p.kind === "bool") return Boolean(p.default);
  if (p.default === null) return "None";
  if (Array.isArray(p.default)) return p.default.join(", ");
  return String(p.default);
}

export function ParamForm({
  params,
  values,
  onChange,
}: {
  params: ParamSpec[];
  values: Record<string, ParamValue>;
  onChange: (name: string, v: ParamValue) => void;
}) {
  if (params.length === 0) return null;
  return (
    <div className="param-form">
      {params.map((p) => {
        const v = values[p.name];
        return (
          <label key={p.name} title={p.help || p.kind}>
            {p.name}
            {p.kind === "bool" ? (
              <input type="checkbox" checked={Boolean(v)} onChange={(e) => onChange(p.name, e.target.checked)} />
            ) : p.kind === "choice" ? (
              <select value={String(v)} onChange={(e) => onChange(p.name, e.target.value)}>
                {p.choices?.map((c) => (
                  <option key={c}>{c}</option>
                ))}
              </select>
            ) : (
              <input
                className={p.kind === "str" || p.kind === "int_list" ? "text" : "num"}
                value={String(v)}
                onChange={(e) => onChange(p.name, e.target.value)}
                spellCheck={false}
              />
            )}
          </label>
        );
      })}
    </div>
  );
}
