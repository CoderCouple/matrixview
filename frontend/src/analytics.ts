// Anonymous visit counting (backend/flowviz/stats.py): one small request per page view or event.
// No cookies, no IP, nothing personal: a random id kept in this browser, the page, and the referring site.
// Not sent from localhost, from automated browsers, or from the owner's browsers: open any page once with
// ?me=1 to mark this browser as yours (?me=0 undoes it).

import { API_BASE } from "./api";

type Event = "view" | "short" | "run" | "gotcha";

function store(): Storage | null {
  try {
    return localStorage;
  } catch {
    return null;
  }
}

function claimFromUrl(): void {
  const params = new URLSearchParams(location.search);
  const me = params.get("me");
  if (me === null) return;
  const s = store();
  if (me === "1") s?.setItem("mv.me", "1");
  else s?.removeItem("mv.me");
  params.delete("me");
  const q = params.toString();
  history.replaceState(history.state, "", location.pathname + (q ? `?${q}` : "") + location.hash);
}
claimFromUrl();

const off = () =>
  ["localhost", "127.0.0.1", "[::1]"].includes(location.hostname) || navigator.webdriver || store()?.getItem("mv.me") === "1";

function visitor(): string {
  const s = store();
  let id = s?.getItem("mv.vid") ?? "";
  if (!/^[A-Za-z0-9_-]{8,40}$/.test(id)) {
    id = (crypto.randomUUID?.() ?? `${Date.now()}${Math.random()}`).replace(/[^A-Za-z0-9]/g, "").slice(0, 24);
    s?.setItem("mv.vid", id);
  }
  return id;
}

let referrerSent = false;
let lastView = "";

export function track(e: Event = "view", path = location.pathname): void {
  if (off()) return;
  if (e === "view") {
    if (path === lastView) return;
    lastView = path;
  }
  let r = "";
  if (!referrerSent && document.referrer) {
    try {
      r = new URL(document.referrer).hostname;
    } catch {
      /* no referrer */
    }
  }
  referrerSent = true;
  fetch(`${API_BASE}/api/hit`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ p: path, v: visitor(), r, e }),
    keepalive: true,
  }).catch(() => {});
}

/** For the admin page: is this browser excluded? */
export const isMe = () => store()?.getItem("mv.me") === "1";
