// Tiny History-API router: shareable URLs + back/forward, no dependency.
//
//   /                                   home
//   /pytorch                            home (PyTorch track)
//   /pytorch/playground                 code runner
//   /pytorch/<category>/<op>[?tab=...]  op page

import { useEffect, useState } from "react";
import type { OpSpec } from "./api";
import type { Tab } from "./components/Lesson";

export type Route = { kind: "home" } | { kind: "playground" } | { kind: "op"; op: string; tab: Tab | null };

const TABS: Tab[] = ["learn", "syntax", "animate", "watch", "play", "quiz"];

export const slug = (s: string) => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "");

export function parseRoute(path = location.pathname, search = location.search): Route {
  const parts = path.split("/").filter(Boolean);
  if (parts[0] === "pytorch" && parts[1] === "playground") return { kind: "playground" };
  if (parts[0] === "pytorch" && parts.length >= 3) {
    const tab = new URLSearchParams(search).get("tab") as Tab | null;
    return { kind: "op", op: parts[2], tab: tab && TABS.includes(tab) ? tab : null };
  }
  return { kind: "home" };
}

export function opPath(op: OpSpec, tab?: Tab | null): string {
  return `/pytorch/${slug(op.category)}/${op.name}${tab ? `?tab=${tab}` : ""}`;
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

/** "torch." / "F." / "tensor." prefix shown before an op name, from its code template. */
export function namespaceOf(code: string, name: string): string {
  const m = code.match(new RegExp(`([\\w.{}]*\\.)${name}\\(`));
  if (!m) return "";
  return m[1].startsWith("{") ? "tensor." : m[1];
}
