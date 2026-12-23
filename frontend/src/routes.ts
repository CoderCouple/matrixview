// Tiny History-API router: shareable URLs + back/forward, no dependency.
//
//   /                                   home
//   /pytorch                            home (PyTorch track)
//   /pytorch/playground                 code runner
//   /pytorch/review                     flash-card review across ops
//   /pytorch/reels[?op=sum]             vertical 60-second explainer feed
//   /pytorch/gotchas[/<slug>]           the gotchas series: traps, why, fix, Short
//   /pytorch/cheatsheet                 the cheat sheet: one line per idiom, each with its real output
//   /pytorch/<category>/<op>[?tab=...]  op page
//   /numpy/...                          same pages for the NumPy track
//   /admin/reels                        reel status + YouTube upload (dev server only)

import { useEffect, useState } from "react";
import type { OpSpec } from "./api";
import type { Tab } from "./components/Lesson";

export type Track = "pytorch" | "numpy" | "pandas" | "matplotlib";
export const TRACKS: Track[] = ["pytorch", "numpy", "pandas", "matplotlib"];
/** URL track -> backend name the API uses. */
export const TRACK_BACKEND: Record<Track, string> = { pytorch: "torch", numpy: "numpy", pandas: "pandas", matplotlib: "mpl" };
export const TRACK_LABEL: Record<Track, string> = { pytorch: "PyTorch", numpy: "NumPy", pandas: "pandas", matplotlib: "Matplotlib" };

export type Route = { track: Track } & (
  | { kind: "home" }
  | { kind: "privacy" }
  | { kind: "terms" }
  | { kind: "admin" }
  | { kind: "playground" }
  | { kind: "review" }
  | { kind: "reels"; op: string | null }
  | { kind: "gotchas"; slug: string | null }
  | { kind: "cheatsheet" }
  | { kind: "op"; op: string; tab: Tab | null }
);

const TABS: Tab[] = ["learn", "syntax", "animate", "watch", "play", "quiz", "cards", "gotchas"];

export const slug = (s: string) => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "");

export function parseRoute(path = location.pathname, search = location.search): Route {
  const parts = path.split("/").filter(Boolean);
  const track: Track = parts[0] === "numpy" || parts[0] === "pandas" || parts[0] === "matplotlib" ? parts[0] : "pytorch";
  if (parts[0] === "privacy") return { track, kind: "privacy" };
  if (parts[0] === "terms") return { track, kind: "terms" };
  // the admin page exists only in `npm run dev` (uploads need this machine's YouTube sign-in)
  if (parts[0] === "admin" && import.meta.env.DEV) return { track, kind: "admin" };
  if (!TRACKS.includes(parts[0] as Track)) return { track, kind: "home" };
  if (parts[1] === "playground") return { track, kind: "playground" };
  if (parts[1] === "review") return { track, kind: "review" };
  if (parts[1] === "cheatsheet") return { track, kind: "cheatsheet" };
  if (parts[1] === "gotchas") return { track, kind: "gotchas", slug: parts[2] ?? null };
  if (parts[1] === "reels") return { track, kind: "reels", op: new URLSearchParams(search).get("op") };
  if (parts.length >= 3) {
    const tab = new URLSearchParams(search).get("tab") as Tab | null;
    return { track, kind: "op", op: parts[2], tab: tab && TABS.includes(tab) ? tab : null };
  }
  return { track, kind: "home" };
}

/** Tracks whose code runs in the playground (all four since matplotlib wave 3). */
export const hasPlayground = (track: Track = currentTrack()) => TRACKS.includes(track);

/** The track of the page being shown (for links built outside the router). */
export const currentTrack = (): Track => parseRoute().track;

export function opPath(op: OpSpec, tab?: Tab | null, track: Track = currentTrack()): string {
  return `/${track}/${slug(op.category)}/${op.name}${tab ? `?tab=${tab}` : ""}`;
}

export const playgroundPath = (track: Track = currentTrack(), code?: string) =>
  `/${track}/playground${code ? `?code=${encodeURIComponent(code)}` : ""}`;

/** Event the docked playground listens for: load this code and run it. */
export const LOAD_CODE_EVENT = "mv:load-code";

/** Open code in the playground: the docked one if split view is open, else the playground page. */
export function openInPlayground(code: string) {
  if (document.querySelector(".dock .playground")) {
    window.dispatchEvent(new CustomEvent(LOAD_CODE_EVENT, { detail: code }));
    return;
  }
  navigate(playgroundPath(undefined, code));
}

export function navigate(path: string, replace = false) {
  if (path === location.pathname + location.search) return;
  if (replace) history.replaceState(null, "", path);
  else history.pushState(null, "", path);
  window.dispatchEvent(new PopStateEvent("popstate"));
  if (!replace) window.scrollTo(0, 0);
}

export function useRoute(): Route {
  const [route, setRoute] = useState<Route>(() => parseRoute());
  useEffect(() => {
    const on = () => setRoute(parseRoute());
    window.addEventListener("popstate", on);
    return () => window.removeEventListener("popstate", on);
  }, []);
  return route;
}

/** "torch." / "np." / "F." / "tensor." prefix shown before an op name, from its code template. */
export function namespaceOf(code: string, name: string): string {
  const m = code.match(new RegExp(`([\\w.{}]*\\.)${name}\\(`));
  if (!m) return "";
  if (!m[1].startsWith("{")) return m[1];
  // A method on an input: "{x}.view(" reads as tensor.view; pandas reads as df.assign / s.str.upper.
  return currentTrack() === "pandas" ? m[1].replace(/[{}]/g, "") : "tensor.";
}
