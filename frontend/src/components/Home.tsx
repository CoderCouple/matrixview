import { useMemo } from "react";
import type { OpSpec } from "../api";
import { TRACKS, TRACK_LABEL, hasPlayground, namespaceOf, navigate, opPath, playgroundPath, type Track } from "../routes";

const CATEGORY_INFO: Record<string, { blurb: string; icon: string }> = {
  Creation: { blurb: "Build tensors from ranges, identities and triangles.", icon: "✦" },
  Elementwise: { blurb: "Combine values cell by cell — with broadcasting.", icon: "⊕" },
  Activation: { blurb: "The non-linear functions every network is made of.", icon: "∿" },
  Reduction: { blurb: "Collapse a dimension: sums, means, max, running totals.", icon: "Σ" },
  Shape: { blurb: "Same values, new layout: reshape, permute, stack, cat.", icon: "⬚" },
  Indexing: { blurb: "Pick, gather, mask and sort values by position.", icon: "⌖" },
  "Linear algebra": { blurb: "Matrix products and contractions, row by column.", icon: "⊗" },
  "Neural net": { blurb: "Layers in action: linear, convolution, pooling, norms.", icon: "◈" },
  // pandas
  "Create & inspect": { blurb: "Build tables and get a first look at what's inside.", icon: "✦" },
  Select: { blurb: "Pick rows and columns by label, position or condition.", icon: "⌖" },
  Clean: { blurb: "Missing values, duplicates, renames and types.", icon: "✧" },
  Transform: { blurb: "New columns, sorting, ranking, running and rolling values.", icon: "⊕" },
  Aggregate: { blurb: "Group rows and summarise them: sums, means, counts, pivots.", icon: "Σ" },
  Combine: { blurb: "Join tables on keys or stack them together.", icon: "⋈" },
  Reshape: { blurb: "Wide ↔ long, pivot and melt, index in and out.", icon: "⬚" },
  // matplotlib
  "Basic plots": { blurb: "Lines, points, bars, pies and areas: one mark per value.", icon: "📈" },
  Distributions: { blurb: "Histograms, boxes, violins and density: many values, one shape.", icon: "▥" },
  "Grids & images": { blurb: "2-D arrays as coloured cells, meshes and contours.", icon: "▦" },
  "Figure & layout": { blurb: "Figures, axes grids, twin axes and sizes in pixels.", icon: "⊞" },
  "Axes setup": { blurb: "Limits, scales, ticks, grids, legends and reference lines.", icon: "⊹" },
  "Text & annotation": { blurb: "Titles, text and arrows that point at the data.", icon: "✎" },
  Colour: { blurb: "Colormaps, norms, colorbars, transparency and styles.", icon: "◐" },
  "pandas plotting": { blurb: "df.plot: pandas drives matplotlib straight from a table.", icon: "⊟" },
};

const ORDER = Object.keys(CATEGORY_INFO);

/** Landing page: hero, the two learning tracks, and every op grouped by category. */
export function Home({
  track,
  ops,
  videoOps,
  progress,
}: {
  track: Track;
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
  const lib = TRACK_LABEL[track];
  const NOUN: Record<Track, string> = { pytorch: "tensor operation", numpy: "array operation", pandas: "table operation", matplotlib: "plotting call" };

  return (
    <div className="home">
      <section className="hero">
        <div className="hero-kicker">Visual {lib}</div>
        <h1 className="hero-title">
          See what every <span>{NOUN[track]}</span> actually does.
        </h1>
        <p className="hero-sub">
          Interactive, step-by-step visualizations of {lib}: shapes and sizes at a glance, values that move and morph,
          3Blue1Brown-style videos, runnable examples and quizzes — all computed by real {lib}.
        </p>
        <div className="hero-cta">
          {start && (
            <button className="primary hero-btn" onClick={() => navigate(opPath(start, "animate"))}>
              ▶ Start with {start.name}
            </button>
          )}
          {hasPlayground(track) && (
            <button className="hero-btn ghost" onClick={() => navigate(playgroundPath(track))}>
              ⌨ Code playground
            </button>
          )}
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
        {TRACKS.map((t) => (
          <a
            key={t}
            href={`/${t}`}
            className={`track${t === track ? " on" : ""}`}
            onClick={(e) => {
              e.preventDefault();
              navigate(`/${t}`);
            }}
          >
            <span className="track-icon">{t === "pytorch" ? "🔥" : t === "numpy" ? "▦" : "🐼"}</span>
            <div>
              <b>Visual {TRACK_LABEL[t]}</b>
              <span className="muted">{t === track ? `${ops.length} operations` : "switch track →"}</span>
            </div>
          </a>
        ))}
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
      <footer className="home-footer muted">
        <a className="yt-link" href="https://www.youtube.com/@contextzeroai" target="_blank" rel="noreferrer">
          <svg viewBox="0 0 28 20" width="22" height="16" aria-hidden="true">
            <rect width="28" height="20" rx="5" fill="#FF0000" />
            <path d="M11 5.5v9l8-4.5z" fill="#fff" />
          </svg>
          Watch the 60-second explainers on YouTube · ContextZeroAI
        </a>
        <span className="sep">·</span>
        <a href="https://github.com/CoderCouple/matrixview" target="_blank" rel="noreferrer">
          Open source on GitHub: star it, fork it, add a gotcha
        </a>
        <span className="sep">·</span>
        {(["privacy", "terms"] as const).map((p, i) => (
          <span key={p}>
            {i > 0 && <span className="sep">·</span>}
            <a
              href={`/${p}`}
              onClick={(e) => {
                e.preventDefault();
                navigate(`/${p}`);
              }}
            >
              {p === "privacy" ? "Privacy policy" : "Terms of service"}
            </a>
          </span>
        ))}
      </footer>
    </div>
  );
}
