import { useEffect, useRef, useState } from "react";
import { track } from "../analytics";

/**
 * Reels: a vertical, swipeable feed of the 60-second op explainers rendered by
 * backend/videos/reels.py. One reel fills the viewport; the one in view plays,
 * the rest pause. Starts muted (browsers block autoplay with sound) — one tap
 * turns sound on for the whole feed.
 */

export interface ReelInfo {
  backend: string;
  op: string;
  duration: number;
  title: string;
  caption: string;
  /** gotcha Shorts (videos/gotchas.py) live under /gotchas/<backend>/<slug> */
  gotcha?: string;
}

export const fetchReels = (): Promise<ReelInfo[]> =>
  fetch("/reels/index.json")
    .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`${r.status}`))))
    .then((m: { reels: ReelInfo[] }) => m.reels);

/** Gotcha Shorts, in the same shape as the op reels (an empty list when there are none yet). */
export const fetchGotchaReels = (): Promise<ReelInfo[]> =>
  fetch("/gotchas/index.json")
    .then((r) => (r.ok ? r.json() : { gotchas: [] }))
    .then((m: { gotchas: { backend: string; slug: string; op?: string; duration: number; title?: string; caption?: string }[] }) =>
      m.gotchas.map((g) => ({
        backend: g.backend,
        op: g.op ?? g.slug,
        duration: g.duration,
        title: g.title ?? g.slug,
        caption: g.caption ?? "",
        gotcha: g.slug,
      })),
    )
    .catch(() => []);

const reelSrc = (r: ReelInfo) => (r.gotcha ? `/gotchas/${r.backend}/${r.gotcha}` : `/reels/${r.backend}/${r.op}`);

export function useReels(): ReelInfo[] | null {
  const [reels, setReels] = useState<ReelInfo[] | null>(null);
  useEffect(() => {
    let live = true;
    fetchReels()
      .then((r) => live && setReels(r))
      .catch(() => live && setReels([]));
    return () => {
      live = false;
    };
  }, []);
  return reels;
}

interface YouTubeText {
  titles: string[];
  description: string;
  tags: string;
  pinned: string;
  settings: string[];
}

function CopyField({ label, text, multiline = false }: { label: string; text: string; multiline?: boolean }) {
  const [copied, setCopied] = useState(false);
  const copy = () => {
    navigator.clipboard
      .writeText(text)
      .then(() => {
        setCopied(true);
        setTimeout(() => setCopied(false), 1500);
      })
      .catch(() => setCopied(false));
  };
  return (
    <div className="yt-field">
      <div className="yt-label">
        <span>{label}</span>
        <button onClick={copy}>{copied ? "✓ Copied" : "Copy"}</button>
      </div>
      {multiline ? <pre>{text}</pre> : <div className="yt-line">{text}</div>}
    </div>
  );
}

/** The YouTube upload text for a reel (written by reels.py), collapsed until asked for. */
function YouTubePanel({ reel, onClose }: { reel: ReelInfo; onClose: () => void }) {
  const [data, setData] = useState<YouTubeText | null | "missing">(null);
  useEffect(() => {
    let live = true;
    fetch(`${reelSrc(reel)}.youtube.json`)
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`${r.status}`))))
      .then((d: YouTubeText) => live && setData(d))
      .catch(() => live && setData("missing"));
    return () => {
      live = false;
    };
  }, [reel.backend, reel.op, reel.gotcha]);

  return (
    <div className="yt-panel" onClick={(e) => e.stopPropagation()}>
      <div className="yt-head">
        <b>YouTube upload text</b>
        <button onClick={onClose} aria-label="Close YouTube text">
          ✕
        </button>
      </div>
      {data === null && <div className="muted">Loading…</div>}
      {data === "missing" && <div className="muted">No upload text for this reel yet.</div>}
      {data && data !== "missing" && (
        <>
          {data.titles.map((t, i) => (
            <CopyField key={t} label={i === 0 ? "Title (recommended)" : `Title option ${i + 1}`} text={t} />
          ))}
          <CopyField label="Description" text={data.description} multiline />
          <CopyField label="Tags" text={data.tags} multiline />
          <CopyField label="Pinned comment" text={data.pinned} multiline />
          <div className="yt-field">
            <div className="yt-label">
              <span>Settings</span>
            </div>
            <ul>
              {data.settings.map((x) => (
                <li key={x}>{x}</li>
              ))}
            </ul>
          </div>
        </>
      )}
    </div>
  );
}

function Reel({
  reel,
  muted,
  onUnmute,
  onOpenOp,
  onOpenGotcha,
}: {
  reel: ReelInfo;
  muted: boolean;
  onUnmute: () => void;
  onOpenOp: (op: string) => void;
  onOpenGotcha: (slug: string) => void;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const video = useRef<HTMLVideoElement>(null);
  const [progress, setProgress] = useState(0);
  const [paused, setPaused] = useState(false);
  const [yt, setYt] = useState(false);
  const src = reelSrc(reel);

  useEffect(() => {
    const el = ref.current;
    const v = video.current;
    if (!el || !v) return;
    // Start from the top only when a reel *becomes* the one in view; the observer also
    // fires on the way from 60% to 100% visible, which used to restart it mid-sentence.
    let active = false;
    const io = new IntersectionObserver(
      ([e]) => {
        const inView = e.isIntersecting && e.intersectionRatio > 0.6;
        if (inView && !active) {
          active = true;
          track("short", `${reelSrc(reel)}`);
          v.currentTime = 0;
          v.play().catch(() => setPaused(true));
          setPaused(false);
        } else if (!inView && active) {
          active = false;
          v.pause();
        }
      },
      { threshold: [0, 0.6, 1] },
    );
    io.observe(el);
    return () => io.disconnect();
  }, []);

  const toggle = () => {
    const v = video.current;
    if (!v) return;
    if (muted) return onUnmute();
    if (v.paused) {
      v.play();
      setPaused(false);
    } else {
      v.pause();
      setPaused(true);
    }
  };

  return (
    <div className="reel" ref={ref}>
      <video
        ref={video}
        src={`${src}.mp4`}
        poster={`${src}.jpg`}
        muted={muted}
        playsInline
        loop
        preload="metadata"
        onClick={toggle}
        onTimeUpdate={(e) => setProgress(e.currentTarget.currentTime / (e.currentTarget.duration || reel.duration || 60))}
      />
      <div className="reel-bar">
        <i style={{ width: `${progress * 100}%` }} />
      </div>
      {muted && (
        <button className="reel-sound" onClick={onUnmute}>
          🔇 Tap for sound
        </button>
      )}
      {paused && !muted && <div className="reel-paused">▶</div>}
      <div className="reel-meta">
        <div className="reel-title">
          {reel.gotcha && <span className="reel-gotcha">⚠ Gotcha</span>}
          {reel.title}
        </div>
        {reel.caption && <div className="reel-caption">{reel.caption}</div>}
        <div className="reel-actions">
          {reel.gotcha ? (
            <button className="reel-open" onClick={() => onOpenGotcha(reel.gotcha!)}>
              See the gotcha →
            </button>
          ) : (
            <button className="reel-open" onClick={() => onOpenOp(reel.op)}>
              Explore {reel.op} →
            </button>
          )}
          <button className="reel-open" onClick={() => setYt((v) => !v)} aria-expanded={yt}>
            ▸ YouTube text
          </button>
        </div>
      </div>
      {yt && <YouTubePanel reel={reel} onClose={() => setYt(false)} />}
    </div>
  );
}

export function ReelsView({
  backend,
  label,
  start,
  onOpenOp,
  onOpenGotcha,
}: {
  backend: string;
  label: string;
  start?: string | null;
  onOpenOp: (op: string) => void;
  onOpenGotcha: (slug: string) => void;
}) {
  const all = useReels();
  const [gotchas, setGotchas] = useState<ReelInfo[]>([]);
  const [kind, setKind] = useState<"all" | "ops" | "gotchas">(() => {
    try {
      return (localStorage.getItem("mv.reels.kind") as "all" | "ops" | "gotchas") || "all";
    } catch {
      return "all";
    }
  });
  useEffect(() => {
    fetchGotchaReels().then(setGotchas);
  }, []);
  const pick = (k: "all" | "ops" | "gotchas") => {
    setKind(k);
    try {
      localStorage.setItem("mv.reels.kind", k);
    } catch {
      /* private mode */
    }
  };
  const [muted, setMuted] = useState(true);
  const feed = useRef<HTMLDivElement>(null);
  const opReels = (all ?? []).filter((r) => r.backend === backend);
  const gotchaReels = gotchas.filter((r) => r.backend === backend);
  // "all": each op's explainer followed by its gotcha, in op order; gotchas without an explainer at the end
  const mixed = [
    ...opReels.flatMap((r) => [r, ...gotchaReels.filter((g) => g.op === r.op)]),
    ...gotchaReels.filter((g) => !opReels.some((r) => r.op === g.op)),
  ];
  const reels = kind === "ops" ? opReels : kind === "gotchas" ? gotchaReels : mixed;

  // Deep link (?op=sum): jump to that reel once the feed is laid out.
  useEffect(() => {
    if (!start || !feed.current) return;
    const i = reels.findIndex((r) => r.op === start);
    if (i > 0) feed.current.children[i]?.scrollIntoView({ block: "start" });
  }, [start, reels.length]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const f = feed.current;
      if (!f || !["ArrowDown", "ArrowUp", "j", "k"].includes(e.key)) return;
      e.preventDefault();
      const dir = e.key === "ArrowDown" || e.key === "j" ? 1 : -1;
      f.scrollBy({ top: dir * f.clientHeight, behavior: "smooth" });
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  if (all === null) return <div className="muted">Loading reels…</div>;
  if (!reels.length)
    return (
      <div className="reels-empty muted">
        No {label} reels yet — they're on the way. Meanwhile every op has a full video in its 🎬 Watch tab.
      </div>
    );

  return (
    <div className="reels">
      <div className="reels-side">
        <h1 className="op-name">▶ Reels</h1>
        <p className="muted">
          60-second {label} explainers. Scroll or use ↑ ↓ to move between them; tap a video to pause.
        </p>
        {gotchaReels.length > 0 && (
          <div className="reels-kind" role="tablist">
            {(["all", "ops", "gotchas"] as const).map((k) => (
              <button key={k} role="tab" aria-selected={kind === k} className={kind === k ? "on" : ""} onClick={() => pick(k)}>
                {k === "all" ? "All" : k === "ops" ? "Explainers" : "⚠ Gotchas"}
              </button>
            ))}
          </div>
        )}
        <p className="muted">{reels.length} reels</p>
      </div>
      <div className="reels-feed" ref={feed}>
        {reels.map((r) => (
          <Reel key={reelSrc(r)} reel={r} muted={muted} onUnmute={() => setMuted(false)} onOpenOp={onOpenOp} onOpenGotcha={onOpenGotcha} />
        ))}
      </div>
    </div>
  );
}
