// The gotchas series: snippets that don't do what you'd expect. A list of cards; each opens to the trap
// (expected vs what you get), why it happens, the fix, the rule of thumb, its Short and a Playground link.

import { useEffect, useMemo, useState } from "react";
import { api, type Gotcha, type OpSpec } from "../api";
import { TRACK_LABEL, navigate, playgroundPath, type Track } from "../routes";
import { REPO_URL } from "./GitHubStar";
import { Md } from "./Lesson";

type Video = { backend: string; slug: string; duration: number };

/** Gotchas of a backend (cached for the session), for the page and the op pages' links. */
const cache: Record<string, Promise<Gotcha[]>> = {};
export function useGotchas(backend: string | undefined): Gotcha[] | null {
  const [list, setList] = useState<Gotcha[] | null>(null);
  useEffect(() => {
    if (!backend) return;
    let live = true;
    cache[backend] ??= api.gotchas(backend).catch(() => []);
    cache[backend].then((g) => live && setList(g));
    return () => {
      live = false;
    };
  }, [backend]);
  return list;
}

/** `get` with the highlighted pieces marked. */
function Marked({ text, marks }: { text: string; marks: string[] }) {
  if (!marks.length) return <>{text}</>;
  const re = new RegExp(`(${marks.map((m) => m.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})`, "g");
  return (
    <>
      {text.split(re).map((part, i) => (marks.includes(part) ? <mark key={i}>{part}</mark> : <span key={i}>{part}</span>))}
    </>
  );
}

function Snippet({ code, out, kind, note, marks = [] }: { code: string; out: string; kind?: "bad" | "ok"; note?: string; marks?: string[] }) {
  return (
    <div className={`g-snippet${kind ? ` ${kind}` : ""}`}>
      <pre className="g-code">{code}</pre>
      <pre className="g-out">
        <Marked text={out} marks={marks} />
      </pre>
      {note && <p className="g-note">{note}</p>}
    </div>
  );
}

function GotchaDetail({ g, track, video, onOpenOp, embedded = false }: { g: Gotcha; track: Track; video?: Video; onOpenOp: (op: string) => void; embedded?: boolean }) {
  const code = (g.setup ? g.setup + "\n" : "") + g.trap.code + "\n";
  return (
    <article className={`g-detail${embedded ? " embedded" : ""}`}>
      <a
        className="g-back"
        href={`/${track}/gotchas`}
        onClick={(e) => {
          e.preventDefault();
          navigate(`/${track}/gotchas`);
        }}
      >
        {embedded ? `All ${TRACK_LABEL[track]} gotchas →` : "← All gotchas"}
      </a>
      <h2>
        <Md>{g.title}</Md>
      </h2>
      <div className="g-summary">
        <Md>{g.summary}</Md>
      </div>
      <div className="g-layout">
        <div className="g-main">
          <section>
            <h3>The trap</h3>
            <pre className="g-code">{g.trap.code}</pre>
            <div className="g-compare">
              <div className="g-expect">
                <span className="g-label">You expect</span>
                <pre>{g.trap.expect}</pre>
              </div>
              <div className="g-get">
                <span className="g-label">You get</span>
                <pre>
                  <Marked text={g.trap.get} marks={g.trap.highlight} />
                </pre>
              </div>
            </div>
          </section>
          <section>
            <h3>Why</h3>
            <Md>{g.why + (g.formula ? `\n\n$$${g.formula}$$` : "")}</Md>
            <div className="g-steps">
              {g.steps.map((s, i) => (
                <Snippet key={i} code={s.code} out={s.out} note={s.note} />
              ))}
            </div>
          </section>
          <section>
            <h3>The fix</h3>
            <Snippet code={g.fix.code} out={g.fix.out} note={g.fix.note} kind="ok" />
          </section>
          <div className="g-rule">
            <span>Rule of thumb</span>
            <Md>{g.rule}</Md>
          </div>
          <div className="g-actions">
            <a
              className="g-btn"
              href={playgroundPath(track, code)}
              onClick={(e) => {
                e.preventDefault();
                navigate(playgroundPath(track, code));
              }}
            >
              ⌨ Run it in the Playground
            </a>
            <a
              className="g-edit"
              href={`${REPO_URL}/blob/main/backend/flowviz/content/gotchas/${g.backend}/${g.slug}.yaml`}
              target="_blank"
              rel="noreferrer"
            >
              ✎ Improve this gotcha on GitHub
            </a>
            {[g.op, ...g.ops].map((op) => (
              <button key={op} className="g-chip" onClick={() => onOpenOp(op)}>
                {op}
              </button>
            ))}
          </div>
        </div>
        {video && (
          <div className="g-video">
            <video src={`/gotchas/${g.backend}/${g.slug}.mp4`} poster={`/gotchas/${g.backend}/${g.slug}.jpg`} controls playsInline preload="none" />
          </div>
        )}
      </div>
    </article>
  );
}

export function GotchasView({
  backend,
  track,
  label,
  slug,
  ops,
  onOpenOp,
}: {
  backend: string;
  track: Track;
  label: string;
  slug: string | null;
  ops: OpSpec[];
  onOpenOp: (op: string) => void;
}) {
  const list = useGotchas(backend);
  const [videos, setVideos] = useState<Video[]>([]);
  const [tag, setTag] = useState<string | null>(null);
  useEffect(() => {
    api.gotchaVideos().then(setVideos);
  }, []);
  const videoOf = (g: Gotcha) => videos.find((v) => v.backend === g.backend && v.slug === g.slug);
  // filter chips: themes shared by a few gotchas (dtype, broadcasting, ...), not every one-off tag
  const tags = useMemo(() => {
    const n: Record<string, number> = {};
    for (const g of list ?? []) for (const t of g.tags) n[t] = (n[t] ?? 0) + 1;
    return Object.keys(n).filter((t) => n[t] >= 3).sort();
  }, [list]);

  if (list === null) return <p className="muted review-empty">Loading gotchas…</p>;
  const open = slug ? list.find((g) => g.slug === slug) : undefined;
  if (open) return <GotchaDetail g={open} track={track} video={videoOf(open)} onOpenOp={onOpenOp} />;
  if (!list.length) return <p className="muted review-empty">{label} gotchas are coming soon.</p>;
  const shown = tag ? list.filter((g) => g.tags.includes(tag)) : list;
  const category = (op: string) => ops.find((o) => o.name === op)?.category ?? "More";
  const groups: [string, Gotcha[]][] = [];
  for (const g of shown) {
    const cat = category(g.op);
    const last = groups[groups.length - 1];
    if (last && last[0] === cat) last[1].push(g);
    else groups.push([cat, [g]]);
  }

  return (
    <section className="gotchas">
      <header className="g-head">
        <h2>{label} gotchas</h2>
        <p className="muted">
          Code that doesn't do what you'd expect, operator by operator: the trap, why it happens, and the fix. {list.length} so far.
        </p>
        {videos.some((v) => v.backend === backend) && (
          <a
            className="g-btn"
            href={`/${track}/reels`}
            onClick={(e) => {
              e.preventDefault();
              try {
                localStorage.setItem("mv.reels.kind", "gotchas");
              } catch {
                /* private mode */
              }
              navigate(`/${track}/reels`);
            }}
          >
            ▶ Watch as Shorts ({videos.filter((v) => v.backend === backend).length})
          </a>
        )}
        <a className="g-edit" href={`${REPO_URL}/blob/main/CONTRIBUTING.md#add-a-gotcha`} target="_blank" rel="noreferrer">
          ＋ Know a gotcha? Add it on GitHub
        </a>
        {tags.length > 1 && (
          <div className="g-tags">
            <button className={`g-chip${tag === null ? " on" : ""}`} onClick={() => setTag(null)}>
              All
            </button>
            {tags.map((t) => (
              <button key={t} className={`g-chip${tag === t ? " on" : ""}`} onClick={() => setTag(tag === t ? null : t)}>
                {t}
              </button>
            ))}
          </div>
        )}
      </header>
      {groups.map(([cat, items]) => (
        <div key={cat} className="g-group">
          <h3>{cat}</h3>
          <div className="g-grid">
            {items.map((g) => (
              <a
                key={g.slug}
                className="g-card"
                href={`/${track}/gotchas/${g.slug}`}
                onClick={(e) => {
                  e.preventDefault();
                  navigate(`/${track}/gotchas/${g.slug}`);
                }}
              >
                <span className="g-num">{g.op}</span>
                {videoOf(g) && <span className="g-has-video">▶ Short</span>}
                <div className="g-card-title">
                  <Md>{g.title}</Md>
                </div>
                <pre className="g-code">{g.trap.code}</pre>
                <div className="g-mini">
                  <span className="g-label">You get</span>
                  <pre>
                    <Marked text={g.trap.get} marks={g.trap.highlight} />
                  </pre>
                </div>
              </a>
            ))}
          </div>
        </div>
      ))}
    </section>
  );
}

/** An op page's Gotchas tab: every gotcha of this op, in full. */
export function OpGotchas({ backend, track, op, onOpenOp }: { backend: string; track: Track; op: string; onOpenOp: (op: string) => void }) {
  const list = useGotchas(backend);
  const [videos, setVideos] = useState<Video[]>([]);
  useEffect(() => {
    api.gotchaVideos().then(setVideos);
  }, []);
  if (list === null) return <p className="muted review-empty">Loading gotchas…</p>;
  const mine = list.filter((g) => g.op === op);
  const related = list.filter((g) => g.op !== op && g.ops.includes(op));
  if (!mine.length && !related.length) return <p className="muted review-empty">No gotchas for {op} yet.</p>;
  return (
    <div className="g-tab">
      {mine.map((g) => (
        <GotchaDetail key={g.slug} g={g} track={track} video={videos.find((v) => v.backend === g.backend && v.slug === g.slug)} onOpenOp={onOpenOp} embedded />
      ))}
      {related.length > 0 && (
        <section className="g-oplinks">
          <h3>Related gotchas</h3>
          {related.map((g) => (
            <a
              key={g.slug}
              href={`/${track}/gotchas/${g.slug}`}
              onClick={(e) => {
                e.preventDefault();
                navigate(`/${track}/gotchas/${g.slug}`);
              }}
            >
              {g.op}: {g.title.replace(/`/g, "")} →
            </a>
          ))}
        </section>
      )}
    </div>
  );
}
