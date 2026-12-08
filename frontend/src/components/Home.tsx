import { useMemo } from "react";
import type { OpSpec } from "../api";
import { namespaceOf, navigate, opPath } from "../routes";

const CATEGORY_INFO: Record<string, { blurb: string; icon: string }> = {
  Creation: { blurb: "Build tensors from ranges, identities and triangles.", icon: "✦" },
  Elementwise: { blurb: "Combine values cell by cell — with broadcasting.", icon: "⊕" },
  Activation: { blurb: "The non-linear functions every network is made of.", icon: "∿" },
  Reduction: { blurb: "Collapse a dimension: sums, means, max, running totals.", icon: "Σ" },
  Shape: { blurb: "Same values, new layout: reshape, permute, stack, cat.", icon: "⬚" },
  Indexing: { blurb: "Pick, gather, mask and sort values by position.", icon: "⌖" },
  "Linear algebra": { blurb: "Matrix products and contractions, row by column.", icon: "⊗" },
  "Neural net": { blurb: "Layers in action: linear, convolution, pooling, norms.", icon: "◈" },
};

const ORDER = Object.keys(CATEGORY_INFO);

/** Landing page: hero, the two learning tracks, and every op grouped by category. */
export function Home({
  ops,
  videoOps,
  progress,
}: {
  ops: OpSpec[];
  videoOps: string[] | null;
  progress: Record<string, number>;
}) {
  const groups = useMemo(() => {
    const map = new Map<string, OpSpec[]>();
    for (const op of ops) map.set(op.category, [...(map.get(op.category) ?? []), op]);
    return [...map.entries()].sort((a, b) => ORDER.indexOf(a[0]) - ORDER.indexOf(b[0]));
  }, [ops]);
  const lessons = ops.filter((o) => o.hasLesson).length;
  const videos = videoOps?.length ?? 0;
  const start = ops.find((o) => o.name === "matmul") ?? ops[0];

  return (
    <div className="home">
      <section className="hero">
        <div className="hero-kicker">Visual PyTorch</div>
        <h1 className="hero-title">
          See what every <span>tensor operation</span> actually does.
        </h1>
        <p className="hero-sub">
          Interactive, step-by-step visualizations of PyTorch: shapes and sizes at a glance, values that move and morph,
          3Blue1Brown-style videos, runnable examples and quizzes — all computed by real PyTorch.
        </p>
        <div className="hero-cta">
          {start && (
            <button className="primary hero-btn" onClick={() => navigate(opPath(start, "animate"))}>
              ▶ Start with {start.name}
            </button>
          )}
          <button className="hero-btn ghost" onClick={() => navigate("/pytorch/playground")}>
            ⌨ Open the code playground
          </button>
        </div>
        <div className="hero-stats">
          <span>
            <b>{ops.length}</b> operations
          </span>
          <span>
            <b>{videos}</b> videos
          </span>
          <span>
            <b>{lessons}</b> full lessons
          </span>
        </div>
      </section>

      <section className="tracks">
        <div className="track on">
          <span className="track-icon">🔥</span>
          <div>
            <b>Visual PyTorch</b>
            <span className="muted">{ops.length} operations</span>
          </div>
        </div>
        <div className="track soon">
          <span className="track-icon">▦</span>
          <div>
            <b>Visual NumPy</b>
            <span className="muted">coming soon</span>
          </div>
        </div>
      </section>

      <section className="cat-grid">
        {groups.map(([category, list]) => {
          const info = CATEGORY_INFO[category] ?? { blurb: "", icon: "•" };
          return (
            <article key={category} className="cat-card" style={{ "--cat": `var(--cat-${Math.max(0, ORDER.indexOf(category))})` } as React.CSSProperties}>
              <header>
                <span className="cat-icon">{info.icon}</span>
                <div>
                  <h2>{category}</h2>
                  <span className="muted">
                    {list.length} operation{list.length === 1 ? "" : "s"}
                  </span>
                </div>
              </header>
              <p className="cat-blurb">{info.blurb}</p>
              <div className="cat-ops">
                {list.map((op) => (
                  <a
                    key={op.name}
                    href={opPath(op)}
                    className="op-chip"
                    onClick={(e) => {
                      e.preventDefault();
                      navigate(opPath(op));
                    }}
                  >
                    <span className="op-chip-ns">{namespaceOf(op.code, op.name)}</span>
                    {op.name}()
                    {(op.hasLesson || videoOps?.includes(op.name) || op.name === "matmul") && (
                      <span className="op-chip-badges">
                        {op.hasLesson && <i title="Full lesson">●</i>}
                        {videoOps?.includes(op.name) && <i title="Video">▶</i>}
                        {op.name === "matmul" && <i title="3D view">3D</i>}
                        {progress[op.name] === 5 && <i className="done" title="Quiz: 5/5">✓</i>}
                      </span>
                    )}
                  </a>
                ))}
              </div>
            </article>
          );
        })}
      </section>
    </div>
  );
}
