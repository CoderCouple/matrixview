import { useEffect, useRef, useState } from "react";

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
}

export const fetchReels = (): Promise<ReelInfo[]> =>
  fetch("/reels/index.json")
    .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`${r.status}`))))
    .then((m: { reels: ReelInfo[] }) => m.reels);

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

function Reel({
  reel,
  muted,
  onUnmute,
  onOpenOp,
}: {
  reel: ReelInfo;
  muted: boolean;
  onUnmute: () => void;
  onOpenOp: (op: string) => void;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const video = useRef<HTMLVideoElement>(null);
  const [progress, setProgress] = useState(0);
  const [paused, setPaused] = useState(false);
  const src = `/reels/${reel.backend}/${reel.op}`;

  useEffect(() => {
    const el = ref.current;
    const v = video.current;
    if (!el || !v) return;
    const io = new IntersectionObserver(
      ([e]) => {
        if (e.isIntersecting && e.intersectionRatio > 0.6) {
          v.currentTime = 0;
          v.play().catch(() => setPaused(true));
          setPaused(false);
        } else v.pause();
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
        <div className="reel-title">{reel.title}</div>
        {reel.caption && <div className="reel-caption">{reel.caption}</div>}
        <button className="reel-open" onClick={() => onOpenOp(reel.op)}>
          Explore {reel.op} →
        </button>
      </div>
    </div>
  );
}

export function ReelsView({
  backend,
  label,
  start,
  onOpenOp,
}: {
  backend: string;
  label: string;
  start?: string | null;
  onOpenOp: (op: string) => void;
}) {
  const all = useReels();
  const [muted, setMuted] = useState(true);
  const feed = useRef<HTMLDivElement>(null);
  const reels = (all ?? []).filter((r) => r.backend === backend);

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
        <p className="muted">{reels.length} reels</p>
      </div>
      <div className="reels-feed" ref={feed}>
        {reels.map((r) => (
          <Reel key={`${r.backend}/${r.op}`} reel={r} muted={muted} onUnmute={() => setMuted(false)} onOpenOp={onOpenOp} />
        ))}
      </div>
    </div>
  );
}
