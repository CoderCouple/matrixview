"""Post the Shorts to Instagram as Reels, each on the day its YouTube Short goes public.

Instagram's API can't schedule: a Reel is published when it's posted. So this runs daily (launchd, like
youtube_upload.py) and posts every Reel whose YouTube publish time has passed and that isn't on Instagram
yet, oldest first, at most --max per run (Instagram allows 50 API posts per 24 hours).

Instagram fetches each video itself from its public URL on the MatrixView site (frontend/public/reels is
deployed with the site), so nothing is uploaded from this Mac.

Setup (once, by you — it needs your Meta sign-in):
  1. developers.facebook.com → My Apps → Create app → "Other" → "Business".
  2. Add the product "Instagram" → "API setup with Unified login" (newer apps; older ones have
     "API setup with Instagram login") and connect the business portfolio that holds the account.
  3. "Generate access tokens": add the @contextzeroai account, sign in, allow the permissions
     (basic + content publish), copy the token.
Either kind of token works: an Instagram-login token (graph.instagram.com) or a Facebook-login one
(graph.facebook.com, the Instagram account reached through its Page / business portfolio).
  4. Put it in backend/.env as  INSTAGRAM_ACCESS_TOKEN=...  (a long-lived token, valid 60 days).
  5. uv run --group video python videos/instagram_post.py --whoami
This script then keeps the token fresh itself (refreshes it weekly into reels/instagram/token.json,
gitignored), so step 4 is needed only once.

  uv run --group video python videos/instagram_post.py --dry-run          # what would be posted now
  uv run --group video python videos/instagram_post.py --max 40           # post up to 40 due Reels
  uv run --group video python videos/instagram_post.py --only pandas/merge
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

try:  # TLS-inspecting agents (Netskope, ...): trust the macOS keychain, as youtube_upload.py does
    import truststore

    truststore.inject_into_ssl()
except ImportError:
    pass

import requests

HERE = Path(__file__).resolve().parent
YT_LEDGER = HERE / "reels" / "youtube" / "schedule.json"
IG_DIR = HERE / "reels" / "instagram"
LEDGER = IG_DIR / "posted.json"
TOKEN = IG_DIR / "token.json"  # gitignored: the refreshed long-lived token
REELS = HERE.parent.parent / "frontend" / "public" / "reels"
SITE = "https://matrixview-puce.vercel.app"
IG_API = "https://graph.instagram.com/v23.0"
FB_API = "https://graph.facebook.com/v23.0"
API = IG_API  # switched to FB_API by connect() for a Facebook-login token
TZ = ZoneInfo("America/Los_Angeles")
TRACK = {"torch": "pytorch", "numpy": "numpy", "pandas": "pandas", "mpl": "matplotlib"}
HASHTAGS = {
    "torch": ["pytorch", "deeplearning", "machinelearning", "python", "tensors", "ai"],
    "numpy": ["numpy", "python", "datascience", "machinelearning", "coding", "ai"],
    "pandas": ["pandas", "python", "datascience", "dataanalysis", "coding", "dataanalytics"],
    "mpl": ["matplotlib", "python", "datavisualization", "datascience", "coding", "dataviz"],
}
COMMON_TAGS = ["learnpython", "programming", "codinglife", "reels", "matrixview"]


def load_json(path: Path, default):
    return json.loads(path.read_text()) if path.exists() else default


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")


# ---- token -----------------------------------------------------------------------------------

def env_token() -> str | None:
    if os.environ.get("INSTAGRAM_ACCESS_TOKEN"):
        return os.environ["INSTAGRAM_ACCESS_TOKEN"]
    env = HERE.parent / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("INSTAGRAM_ACCESS_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return None


def access_token() -> str:
    """The saved token (refreshed when older than a week), else the one from .env."""
    saved = load_json(TOKEN, {})
    tok = saved.get("access_token") or env_token()
    if not tok:
        sys.exit("No Instagram token: see the setup steps at the top of videos/instagram_post.py.")
    refreshed = datetime.fromisoformat(saved["refreshed_at"]) if saved.get("refreshed_at") else None
    if tok.startswith("EAA"):  # a Facebook-login token: no ig_refresh_token (long-lived Page tokens don't expire)
        return tok
    if refreshed is None or datetime.now(TZ) - refreshed > timedelta(days=7):
        r = requests.get(f"{API.rsplit('/', 1)[0]}/refresh_access_token",
                         params={"grant_type": "ig_refresh_token", "access_token": tok}, timeout=60)
        if r.ok:
            tok = r.json()["access_token"]
            save_json(TOKEN, {"access_token": tok, "refreshed_at": datetime.now(TZ).isoformat()})
        elif refreshed is None:  # a brand-new token can't be refreshed for its first 24 hours: use it as is
            print(f"  (token not refreshed yet: {r.json().get('error', {}).get('message', r.text)[:120]})")
        else:
            sys.exit(f"Instagram token refresh failed: {r.text[:300]} — make a new token (setup steps 3–4).")
    return tok


def api(method: str, path: str, token: str, **params) -> dict:
    r = requests.request(method, f"{params.pop('_host', None) or API}/{path}",
                         params={**params, "access_token": token}, timeout=120)
    data = r.json()
    if not r.ok or "error" in data:
        raise RuntimeError(data.get("error", {}).get("message", r.text)[:300])
    return data


def whoami(token: str) -> dict:
    """{user_id, username, account_type} of the Instagram account this token posts to; picks the API host."""
    global API
    try:
        me = api("GET", "me", token, _host=IG_API, fields="user_id,username,account_type")
        API = IG_API
        return me
    except RuntimeError as ig_error:
        try:  # Facebook-login token: find the Instagram account through the Pages it manages
            accounts = api("GET", "me/accounts", token, _host=FB_API,
                           fields="name,instagram_business_account{id,username}").get("data", [])
        except RuntimeError:
            accounts = []
        try:  # or a Page token: the Page itself
            accounts.append(api("GET", "me", token, _host=FB_API, fields="name,instagram_business_account{id,username}"))
        except RuntimeError:
            pass
        found = [a["instagram_business_account"] for a in accounts if a.get("instagram_business_account")]
        # a system-user token may hold just the Instagram account (no Page): look it up by id —
        # INSTAGRAM_USER_ID, else the asset id Business Suite shows for @contextzeroai
        for cand in filter(None, [os.environ.get("INSTAGRAM_USER_ID"), "1487133767824780"]):
            if found:
                break
            try:
                found.append(api("GET", cand, token, _host=FB_API, fields="id,username"))
            except RuntimeError:
                pass
        if not found:
            raise RuntimeError(f"no Instagram account reachable with this token (Instagram API said: {ig_error})")
        ig = next((a for a in found if a.get("username") == "contextzeroai"), found[0])
        API = FB_API
        return {"user_id": ig["id"], "username": ig.get("username"), "account_type": "BUSINESS (via Facebook login)"}


# ---- what to post ----------------------------------------------------------------------------

def due(now: datetime) -> list[str]:
    """Reels public on YouTube by now and not on Instagram yet, in YouTube publish order."""
    yt = load_json(YT_LEDGER, {})
    posted = load_json(LEDGER, {})
    rows = sorted((datetime.fromisoformat(v["publish_at"]), k) for k, v in yt.items())
    return [k for when, k in rows if when <= now and k not in posted and (REELS / f"{k}.mp4").exists()]


def caption(key: str) -> str:
    backend, op = key.split("/")
    meta = json.loads((REELS / backend / f"{op}.youtube.json").read_text())
    title = meta["titles"][0].replace("#Shorts", "").strip()
    summary = meta["description"].split("\n\n")[0].strip()
    quiz = meta.get("pinned", "").replace("Comment your answer before you watch to the end!",
                                          "Comment your answer, then watch to the end!").strip()
    tags = HASHTAGS[backend] + COMMON_TAGS
    lines = [title, "", summary, "", quiz, "",
             f"Explore it yourself on MatrixView (link in bio): {SITE.split('//')[1]}/{TRACK[backend]}", "",
             " ".join(f"#{t}" for t in tags)]
    return "\n".join(lines)[:2200]


def post(key: str, token: str, ig_user: str) -> dict:
    backend, op = key.split("/")
    url = f"{SITE}/reels/{backend}/{op}.mp4"
    head = requests.head(url, timeout=30, allow_redirects=True)
    if head.status_code != 200:
        raise RuntimeError(f"{url} is not served ({head.status_code}): deploy the site first")
    container = api("POST", f"{ig_user}/media", token, media_type="REELS", video_url=url,
                    caption=caption(key), share_to_feed="true")["id"]
    for _ in range(60):  # Instagram downloads and processes the video: usually under a minute
        status = api("GET", container, token, fields="status_code,status")
        if status["status_code"] == "FINISHED":
            break
        if status["status_code"] in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram couldn't process {url}: {status.get('status')}")
        time.sleep(10)
    else:
        raise RuntimeError("Instagram is still processing after 10 minutes")
    media = api("POST", f"{ig_user}/media_publish", token, creation_id=container)["id"]
    link = api("GET", media, token, fields="permalink").get("permalink", "")
    return {"media_id": media, "permalink": link, "posted_at": datetime.now(TZ).isoformat()}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--max", type=int, default=40, help="post at most this many (Instagram: 50 per 24 h)")
    ap.add_argument("--only", help="post just this reel (backend/op), if it isn't posted yet")
    ap.add_argument("--dry-run", action="store_true", help="list what would be posted, with the first caption")
    ap.add_argument("--whoami", action="store_true", help="check the token and which account it posts to")
    args = ap.parse_args()

    todo = [args.only] if args.only else due(datetime.now(TZ))
    if args.only and args.only in load_json(LEDGER, {}):
        sys.exit(f"{args.only} is already on Instagram: {load_json(LEDGER, {})[args.only]['permalink']}")
    if args.dry_run:
        print(f"{len(todo)} Reels due; this run would post {min(len(todo), args.max)}:")
        for k in todo[: args.max]:
            print("  ", k)
        if todo:
            print("\nCaption of the first:\n" + caption(todo[0]))
        return

    token = access_token()
    me = whoami(token)
    if args.whoami:
        print(f"Posting as @{me.get('username')} ({me.get('account_type')}), user id {me.get('user_id')}")
        return
    ig_user = me["user_id"]
    ledger = load_json(LEDGER, {})
    n = 0
    print(f"{len(todo)} Reels due; posting up to {args.max} as @{me.get('username')}", flush=True)
    for key in todo[: args.max]:
        try:
            ledger[key] = post(key, token, ig_user)
        except Exception as e:  # noqa: BLE001 — usually the 24 h limit: stop, the next run continues
            print(f"Stopped at {key}: {e}", flush=True)
            break
        save_json(LEDGER, ledger)
        n += 1
        print(f"  posted {key} → {ledger[key]['permalink']}", flush=True)
    print(f"Posted {n} Reels.")


if __name__ == "__main__":
    main()
