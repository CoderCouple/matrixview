import { useEffect, useMemo, useRef, useState } from "react";
import { api, type ExecResult, type ExecStep, type ExecVar, type OpSpec } from "../api";
import type { FigureData, RunResult, TensorData } from "../tensor";
import { AnimateView } from "./AnimateView";
import { MemoryMeter, MemoryView } from "./MemoryView";
import { ShapeDiagram } from "./ShapeDiagram";
import { LOAD_CODE_EVENT } from "../routes";
import { TensorView } from "./TensorView";

/**
 * Code playground: write PyTorch, run it, and step through it statement by
 * statement — each step shows every new/changed tensor's shape & size and
 * values, with a plain-English explanation. Execution happens in a sandbox on
 * the backend (/api/execute).
 */

const EXAMPLES: { label: string; code: string }[] = [
  {
    label: "Zeros in 1-D, 2-D, 3-D",
    code: `import torch

# 1D zeros
z1 = torch.zeros(5)

# 2D zeros
z2 = torch.zeros(3, 4)

# 3D zeros
z3 = torch.zeros(2, 3, 4)`,
  },
  {
    label: "A tiny linear layer",
    code: `import torch

x = torch.arange(6.).reshape(2, 3)   # 2 samples, 3 features
w = torch.ones(3, 4)                 # 3 -> 4
b = torch.arange(4.)

h = x @ w            # matrix product
y = h + b            # broadcast the bias over rows
out = torch.relu(y - 6)`,
  },
  {
    label: "Broadcasting",
    code: `import torch

col = torch.arange(3.).reshape(3, 1)
row = torch.arange(4.)
grid = col + row       # (3, 1) + (4,) -> (3, 4)
scaled = grid * 0.5`,
  },
  {
    label: "Reshape, permute, flatten",
    code: `import torch

x = torch.arange(24.).reshape(2, 3, 4)
y = x.permute(2, 0, 1)
z = y.reshape(4, -1)
flat = z.flatten()`,
  },
  {
    label: "Reductions",
    code: `import torch

x = torch.arange(12.).reshape(3, 4)
total = x.sum()
per_row = x.sum(dim=1)
per_col = x.mean(dim=0, keepdim=True)
probs = torch.softmax(x, dim=1)`,
  },
];

const NP_EXAMPLES: { label: string; code: string }[] = [
  {
    label: "Zeros in 1-D, 2-D, 3-D",
    code: `import numpy as np

# the shape is ONE argument: a tuple
z1 = np.zeros(5)
z2 = np.zeros((3, 4))
z3 = np.zeros((2, 3, 4))`,
  },
  {
    label: "Views share memory",
    code: `import numpy as np

a = np.arange(6.).reshape(2, 3)
t = a.T              # a view: same memory, new strides
row = a[0]           # a view too
c = a.copy()         # a real copy: its own block

t[0, 1] = 100.       # writes into a, t and row at once
row *= 2             # in place: a and t change as well`,
  },
  {
    label: "Broadcasting",
    code: `import numpy as np

col = np.arange(3.).reshape(3, 1)
row = np.arange(4.)
grid = col + row       # (3, 1) + (4,) -> (3, 4)
scaled = grid * 0.5`,
  },
  {
    label: "Normalize rows",
    code: `import numpy as np

x = np.arange(12.).reshape(3, 4)
mean = x.mean(axis=1, keepdims=True)   # (3, 1): lines up with x
std = x.std(axis=1, keepdims=True)
z = (x - mean) / std
check = z.sum(axis=1)`,
  },
  {
    label: "Sort with argsort",
    code: `import numpy as np

scores = np.array([[3., 9., 1.], [7., 2., 8.]])
order = np.argsort(scores, axis=1)
ranked = np.take_along_axis(scores, order, axis=1)
best = scores.max(axis=1)`,
  },
  {
    label: "A loop and a function",
    code: `import numpy as np

def unit(v):
    return v / np.linalg.norm(v)

acc = np.zeros(3)
for i in range(3):
    acc = acc + unit(np.arange(3.) + i)`,
  },
];

const PD_EXAMPLES: { label: string; code: string }[] = [
  {
    label: "Build a DataFrame",
    code: `import pandas as pd

# a DataFrame is columns of equal length, plus a row index
sales = pd.DataFrame({
    "city": ["Paris", "Tokyo", "Paris", "Lima", "Tokyo"],
    "product": ["tea", "coffee", "cake", "tea", "tea"],
    "units": [3, 5, 1, 7, 4],
    "price": [2.5, 4.0, 6.0, 2.5, 2.5],
})
units = sales["units"]          # one column: a Series
sales["revenue"] = sales["units"] * sales["price"]   # a new column
total = sales["revenue"].sum()`,
  },
  {
    label: "Filter and sort",
    code: `import pandas as pd

sales = pd.DataFrame({
    "city": ["Paris", "Tokyo", "Paris", "Lima", "Tokyo", "Lima"],
    "units": [3, 5, 1, 7, 4, 2],
    "price": [2.5, 4.0, 6.0, 2.5, 2.5, 4.0],
})
busy = sales[sales["units"] > 2]                 # keep rows where the test is True
ranked = busy.sort_values("units", ascending=False)
top2 = ranked.head(2)
cols = sales[["city", "units"]]                  # pick columns`,
  },
  {
    label: "Groupby sum",
    code: `import pandas as pd

sales = pd.DataFrame({
    "city": ["Paris", "Tokyo", "Paris", "Lima", "Tokyo", "Lima"],
    "product": ["tea", "coffee", "cake", "tea", "tea", "cake"],
    "units": [3, 5, 1, 7, 4, 2],
})
per_city = sales.groupby("city")["units"].sum()        # one row per city
avg = sales.groupby("city")["units"].agg("mean")
rows = sales.groupby("city").size()
share = sales.groupby("city")["units"].transform("sum")   # back on every row`,
  },
  {
    label: "Merge two tables",
    code: `import pandas as pd

people = pd.DataFrame({"id": [1, 2, 3, 4], "name": ["Ana", "Ben", "Chen", "Dev"]})
orders = pd.DataFrame({"id": [1, 2, 2, 5], "amount": [20.0, 35.5, 12.0, 8.5]})

inner = pd.merge(people, orders, on="id", how="inner")   # only ids in both
left = pd.merge(people, orders, on="id", how="left")     # every person; missing amounts
both = pd.concat([people, people], ignore_index=True)    # rows under rows`,
  },
  {
    label: "Pivot table",
    code: `import pandas as pd

sales = pd.DataFrame({
    "city": ["Paris", "Tokyo", "Paris", "Lima", "Tokyo", "Lima"],
    "product": ["tea", "coffee", "cake", "tea", "tea", "cake"],
    "units": [3, 5, 1, 7, 4, 2],
})
# rows = city, columns = product, cells = total units
table = sales.pivot_table(index="city", columns="product", values="units", aggfunc="sum")
filled = table.fillna(0)
long = sales.melt(id_vars="city", value_vars=["units"])`,
  },
  {
    label: "Copy-on-write",
    code: `import pandas as pd

df = pd.DataFrame({"a": [1, 2, 3], "b": [10.0, 20.0, 30.0]})

col = df["a"]                     # shares df's memory (no copy yet)
renamed = df.rename(columns={"b": "B"})   # a lazy copy: shares too
real = df.copy()                  # a real copy: its own memory

col.iloc[0] = 100                 # copy-on-write: col gets its own copy first
renamed.loc[0, "B"] = -1.0        # only renamed changes; df stays the same`,
  },
];

const MPL_EXAMPLES: { label: string; code: string }[] = [
  {
    label: "Bar chart, line by line",
    code: `import matplotlib.pyplot as plt
import numpy as np

days = np.arange(5)
units = np.array([3, 7, 2, 5, 4])

fig, ax = plt.subplots()          # an empty figure with one axes
ax.bar(days, units)               # one bar per value
ax.set_title("Units sold")
ax.set_xlabel("day")
ax.axhline(units.mean(), color="C3", linestyle="--")`,
  },
  {
    label: "Histogram",
    code: `import matplotlib.pyplot as plt
import numpy as np

rng = np.random.default_rng(0)
x = rng.normal(size=40)

fig, ax = plt.subplots()
ax.hist(x, bins=6)                # 6 bars: how many values fall in each bin
ax.set_xlabel("value")
ax.set_ylabel("count")`,
  },
  {
    label: "Subplots grid",
    code: `import matplotlib.pyplot as plt
import numpy as np

Y = np.arange(12).reshape(4, 3) ** 1.5

fig, axes = plt.subplots(2, 2, sharey=True)   # a 2 x 2 grid of axes
for ax, row in zip(axes.flat, Y):
    ax.plot(row, marker="o")
axes[0, 0].set_title("row 0")`,
  },
  {
    label: "Image + colorbar",
    code: `import matplotlib.pyplot as plt
import numpy as np

Z = np.arange(20).reshape(4, 5)

fig, ax = plt.subplots()
im = ax.imshow(Z, cmap="viridis") # one coloured cell per value, row 0 on top
fig.colorbar(im, ax=ax)`,
  },
];

function codeFromUrl(): string | null {
  return new URLSearchParams(location.search).get("code");
}

const STEP_MS = 1800;

type PlaygroundProps = {
  backend: string;
  ops: OpSpec[];
  onOpenOp: (op: string, tab?: "animate") => void;
  docked?: boolean; // split view: beside the docs
};

// The code being edited survives navigation and switching between page and split view.
const draftKey = (backend: string) => `flowviz.pgCode.${backend}`;
function loadDraft(backend: string): string | null {
  try {
    return sessionStorage.getItem(draftKey(backend));
  } catch {
    return null;
  }
}
function saveDraft(backend: string, code: string) {
  try {
    sessionStorage.setItem(draftKey(backend), code);
  } catch {
    /* private mode: the draft just isn't kept */
  }
}

export function PlaygroundView(props: PlaygroundProps) {
  return <Playground key={props.backend} {...props} />; // fresh editor per library
}

function Playground({ backend, ops, onOpenOp, docked = false }: PlaygroundProps) {
  const examples = backend === "numpy" ? NP_EXAMPLES : backend === "pandas" ? PD_EXAMPLES : backend === "mpl" ? MPL_EXAMPLES : EXAMPLES;
  const lib = backend === "numpy" ? "NumPy" : backend === "pandas" ? "pandas" : backend === "mpl" ? "Matplotlib" : "PyTorch";
  const noun = backend === "numpy" ? "array" : backend === "pandas" ? "DataFrame and Series" : backend === "mpl" ? "figure and array" : "tensor";
  const [code, setCode] = useState(() => (docked ? null : codeFromUrl()) ?? loadDraft(backend) ?? examples[0].code);
  useEffect(() => saveDraft(backend, code), [backend, code]);
  const [result, setResult] = useState<ExecResult | null>(null);
  const [error, setError] = useState<string | null>(null); // rejected / network
  const [running, setRunning] = useState(false);
  const [step, setStep] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const textRef = useRef<HTMLTextAreaElement>(null);
  const prevStep = useRef(0);
  const forward = step === prevStep.current + 1;
  useEffect(() => {
    prevStep.current = step;
  }, [step]);
  const gutterRef = useRef<HTMLDivElement>(null);

  const run = async (src: string = code) => {
    setRunning(true);
    setError(null);
    setPlaying(false);
    try {
      const r = await api.execute(backend, src);
      setResult(r);
      setStep(0);
      setPlaying(r.steps.length > 1);
    } catch (e) {
      setResult(null);
      setError((e as Error).message);
    } finally {
      setRunning(false);
    }
  };

  // Run once on open so the page never starts empty.
  useEffect(() => {
    run();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  // "Run step by step" on a Syntax example while docked: load it here and run it.
  useEffect(() => {
    if (!docked) return;
    const on = (e: Event) => {
      const src = (e as CustomEvent<string>).detail;
      setCode(src);
      run(src);
    };
    window.addEventListener(LOAD_CODE_EVENT, on);
    return () => window.removeEventListener(LOAD_CODE_EVENT, on);
  }, [docked]); // eslint-disable-line react-hooks/exhaustive-deps

  const steps = result?.steps ?? [];
  const cur: ExecStep | undefined = steps[Math.min(step, steps.length - 1)];

  useEffect(() => {
    if (!playing) return;
    if (step >= steps.length - 1) {
      setPlaying(false);
      return;
    }
    const t = setTimeout(() => setStep((s) => s + 1), STEP_MS / speed);
    return () => clearTimeout(t);
  }, [playing, step, steps.length, speed]);

  const go = (s: number) => {
    setPlaying(false);
    setStep(Math.max(0, Math.min(steps.length - 1, s)));
  };

  const lines = code.split("\n");
  const errLine = result?.error?.line ?? null;
  const opNames = useMemo(() => new Set(ops.map((o) => o.name)), [ops]);

  return (
    <div className="playground">
      <header className="pg-head">
        <div>
          <div className="crumbs">Visual {lib}</div>
          <h2 className="op-name">Code playground</h2>
          <p className="doc pg-intro">
            Write {lib}, press Run, and watch the shape and values of every {noun} after each line.
          </p>
        </div>
        <select
          className="pg-examples"
          value=""
          onChange={(e) => {
            const ex = examples.find((x) => x.label === e.target.value);
            if (ex) {
              setCode(ex.code);
              setResult(null);
            }
          }}
          aria-label="Load an example"
        >
          <option value="">Load an example…</option>
          {examples.map((ex) => (
            <option key={ex.label}>{ex.label}</option>
          ))}
        </select>
      </header>

      <section className="pg-editor">
        <div className="pg-bar">
          <span className="pg-lang">›_ Python</span>
          <span className="muted pg-hint">Shift+Enter to run</span>
          <button className="primary pg-run" onClick={() => run()} disabled={running}>
            {running ? "Running…" : "▶ Run"}
          </button>
        </div>
        <div className="pg-code">
          <div className="pg-gutter" ref={gutterRef} aria-hidden>
            {lines.map((_, i) => {
              const n = i + 1;
              const active = cur && n >= cur.line && n <= cur.endLine;
              return (
                <div key={n} className={`pg-ln${active ? " active" : ""}${n === errLine ? " err" : ""}`}>
                  {n}
                </div>
              );
            })}
          </div>
          <div className="pg-area">
            <div className="pg-highlights" aria-hidden>
              {lines.map((_, i) => {
                const n = i + 1;
                const active = cur && n >= cur.line && n <= cur.endLine;
                return <div key={n} className={`pg-hl${active ? " active" : ""}${n === errLine ? " err" : ""}`} />;
              })}
            </div>
            <textarea
              ref={textRef}
              className="pg-text"
              value={code}
              spellCheck={false}
              rows={Math.max(8, lines.length)}
              onChange={(e) => setCode(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && e.shiftKey) {
                  e.preventDefault();
                  run();
                } else if (e.key === "Tab") {
                  e.preventDefault();
                  const el = e.currentTarget;
                  const { selectionStart: a, selectionEnd: b } = el;
                  const next = code.slice(0, a) + "    " + code.slice(b);
                  setCode(next);
                  requestAnimationFrame(() => el.setSelectionRange(a + 4, a + 4));
                }
              }}
              aria-label="Python code"
            />
          </div>
        </div>
        {error && <div className="error pg-error">{error}</div>}
        {result?.error && (
          <div className="error pg-error">
            {result.error.line ? `Line ${result.error.line}: ` : ""}
            {result.error.message}
          </div>
        )}
      </section>

      {steps.length > 0 && cur && (
        <>
          <section className="pg-player">
            <div className="ac-buttons">
              <button className="ac-btn" onClick={() => go(step - 1)} disabled={step === 0} aria-label="Previous step">
                ‹
              </button>
              <button
                className="ac-play"
                onClick={() => {
                  if (step >= steps.length - 1) setStep(0);
                  setPlaying((p) => !p);
                }}
                aria-label={playing ? "Pause" : "Play"}
              >
                {playing ? "❚❚" : step >= steps.length - 1 ? "↺" : "▶"}
              </button>
              <button className="ac-btn" onClick={() => go(step + 1)} disabled={step >= steps.length - 1} aria-label="Next step">
                ›
              </button>
            </div>
            {steps.length > 30 ? (
              <div className="pg-scrub">
                <input
                  type="range"
                  className="scrub"
                  min={0}
                  max={steps.length - 1}
                  value={step}
                  onChange={(e) => go(+e.target.value)}
                  aria-label="Step"
                />
                <span className="muted">line {cur.line}</span>
              </div>
            ) : (
            <div className="pg-steps" role="group" aria-label="Steps">
              {steps.map((s, i) => (
                <button key={i} className={`pg-step${i === step ? " on" : ""}${i < step ? " done" : ""}`} onClick={() => go(i)} title={s.source}>
                  <span>L{s.line}</span>
                </button>
              ))}
            </div>
            )}
            <div className="seg" role="group" aria-label="Speed">
              {[0.5, 1, 2].map((v) => (
                <button key={v} className={speed === v ? "on" : ""} onClick={() => setSpeed(v)}>
                  {v}×
                </button>
              ))}
            </div>
          </section>

          <section className="pg-step-card">
            <div className="pg-step-head">
              <span className="pg-step-num">
                Step {step + 1} / {steps.length}
              </span>
              <code className="pg-source">{cur.source}</code>
              {cur.op && opNames.has(cur.op) && (
                <button className="link-btn" onClick={() => onOpenOp(cur.op!, "animate")}>
                  ▶ Animate {cur.op}
                </button>
              )}
            </div>
            <p className="pg-explain">{cur.explanation}</p>
            {cur.output && <pre className="output-block pg-out">{cur.output}</pre>}

            <FiguresAt steps={steps} step={step} />

            <MemoryMeter steps={steps} step={step} />

            <div className="pg-split">
              <div className="pg-col pg-mem-col">
                <div className="pg-col-title">Memory after this line</div>
                {cur.memory ? <MemoryView steps={steps} step={step} forward={forward} meter={false} /> : <div className="muted">No memory data.</div>}
              </div>

              <div className="pg-col pg-detail-col">
                <div className="pg-col-title">
                  This step in detail
                  {cur.opCall && (
                    <code className="pg-opcall">
                      {cur.opCall.op}({Object.entries(cur.opCall.inputs).map(([k, v]) => `${k}=${v}`).join(", ")}
                      {Object.keys(cur.opCall.params).length > 0 &&
                        `, ${Object.entries(cur.opCall.params).map(([k, v]) => `${k}=${JSON.stringify(v)}`).join(", ")}`}
                      )
                    </code>
                  )}
                </div>
                {cur.animation && (
                  <div className="pg-anim">
                    <AnimateView key={step} result={cur.animation} opName={cur.animation.op} />
                  </div>
                )}
                <div className="pg-vars">
                  {cur.vars
                    .filter((v) => v.status !== "same")
                    .map((v) => (
                      <VarCard key={v.name} v={v} />
                    ))}
                  {cur.vars.every((v) => v.status === "same") && !cur.animation && (
                    <p className="muted">Nothing changed on this line.</p>
                  )}
                </div>
                {cur.vars.some((v) => v.status === "same") && (
                  <div className="pg-scope">
                    <span className="muted">Also in scope:</span>
                    {cur.vars
                      .filter((v) => v.status === "same")
                      .map((v) => (
                        <span key={v.name} className="pill">
                          <b>{v.name}</b> {v.shape ? `(${v.shape.join(", ")}${v.shape.length === 1 ? "," : ""})` : v.repr}
                        </span>
                      ))}
                  </div>
                )}
              </div>
            </div>
          </section>
        </>
      )}
    </div>
  );
}

/** One new/changed variable: its shape & size drawing and its values. */
function VarCard({ v }: { v: ExecVar }) {
  const tensor: TensorData | null = v.tensor ? { ...v.tensor, name: v.name === "_" ? "result" : v.name, role: "output" } : null;
  const isTable = v.tensor ? v.tensor.kind === "table" || v.tensor.kind === "series" : v.dtype === "DataFrame";
  const shapeOnly: RunResult | null = tensor
    ? { version: 1, backend: "", op: "", code: "", tensors: [tensor], edges: [], traceNote: null, explain: { rule: "", items: null, note: null } }
    : null;
  return (
    <article className={`var-card ${v.status}`}>
      <header>
        <code className="var-name">{v.name === "_" ? "result" : v.name}</code>
        <span className={`var-status ${v.status}`}>{v.status}</span>
        {v.shape && (
          <span className="muted var-meta">
            {isTable
              ? v.shape.length === 2
                ? `DataFrame · ${v.shape[0]} rows × ${v.shape[1]} columns`
                : `Series · ${v.dtype} · ${v.shape[0]} rows`
              : `${v.dtype} · ${v.shape.reduce((a, b) => a * b, 1)} values`}
          </span>
        )}
      </header>
      {v.kind === "tensor" && tensor && shapeOnly ? (
        <div className="var-body">
          <div className="var-shape">
            <ShapeDiagram result={shapeOnly} opName="" paramText="" compact />
          </div>
          <div className="var-values">
            <TensorView tensor={tensor} highlight={{ active: false, marks: new Map() }} />
          </div>
        </div>
      ) : v.kind === "tensor" ? (
        <div className="var-big muted">
          Shape ({v.shape?.join(", ")}) — too large to show every {isTable ? "cell" : "value"}.
        </div>
      ) : (
        <pre className="var-repr">{v.repr}</pre>
      )}
    </article>
  );
}

/** matplotlib: every open figure as it is after the current step (unchanged ones reuse their last drawing). */
function FiguresAt({ steps, step }: { steps: ExecStep[]; step: number }) {
  const figs = steps[step]?.figures;
  if (!figs || figs.length === 0) return null;
  const drawn = figs.map((f) => {
    if (!f.same && f.figure) return { num: f.num, figure: f.figure, changed: true };
    for (let k = step - 1; k >= 0; k--) {
      const prev = steps[k].figures?.find((p) => p.num === f.num && !p.same && p.figure);
      if (prev?.figure) return { num: f.num, figure: prev.figure, changed: false };
    }
    return null;
  });
  return (
    <div className="pg-figures">
      <div className="pg-col-title">Figure{figs.length > 1 ? "s" : ""} after this line</div>
      <div className="pg-figure-row">
        {drawn.map((d) =>
          d ? (
            <div key={d.num} className={`pg-figure${d.changed ? " changed" : ""}`}>
              <TensorView
                tensor={figureTensor(d.num, d.figure)}
                highlight={{ active: false, marks: new Map() }}
              />
            </div>
          ) : null,
        )}
      </div>
    </div>
  );
}

function figureTensor(num: number, figure: FigureData): TensorData {
  const values = figure.marks.map((m) => m.value);
  return {
    id: `fig${num}`, role: "output", name: `Figure ${num}`, shape: [values.length], rank: 1, kind: "figure",
    dtype: "float64", dtypeKind: "float", size: values.length, strides: [1], data: values, special: {},
    stats: { min: null, max: null, hasNegative: false, nonFinite: 0 }, figure,
  };
}
