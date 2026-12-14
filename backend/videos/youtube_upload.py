"""Upload the voiced reels to YouTube, scheduled two a day.

Each reel is uploaded as *private* with a `publishAt` time, so YouTube itself
publishes it at the slot — nothing needs to keep running. Slots are 09:00 and
18:00 local time by default, popular ops first, alternating PyTorch / NumPy.

A ledger (videos/reels/youtube/schedule.json) remembers every reel's slot and
video id, so re-running never uploads twice and slots never shift. YouTube's
default API quota allows about 6 uploads a day (1,600 units each of 10,000), so
run this every few days: each run uploads the next `--max` reels ahead of time.

One-time setup (you, in a browser):
  1. console.cloud.google.com → new project → enable "YouTube Data API v3".
  2. OAuth consent screen: External, add yourself as a test user.
  3. Credentials → OAuth client ID → Desktop app → download JSON to
     backend/videos/reels/youtube/client_secret.json (gitignored).
  4. First run opens a browser to sign in to the YouTube channel; the token is
     kept in backend/videos/reels/youtube/youtube_token.json (gitignored).

Usage (from backend/):
  uv run --group video python videos/youtube_upload.py --dry-run     # show the plan, no sign-in
  uv run --group video python videos/youtube_upload.py --max 6       # upload the next 6
  uv run --group video python videos/youtube_upload.py --only numpy/matmul [--at 2026-12-15T18:00:00-08:00]
      # one reel, into the given slot (default: the next free one); what the admin page's Upload button runs
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

# launchd starts the daily job with a bare PATH (/usr/bin:/bin:...): add Homebrew's, where ffprobe lives
for _bin in ("/opt/homebrew/bin", "/usr/local/bin"):
    if _bin not in os.environ.get("PATH", "").split(os.pathsep):
        os.environ["PATH"] = os.environ.get("PATH", "") + os.pathsep + _bin

# Trust the OS certificate store too: behind a TLS-inspecting agent (Netskope, Zscaler, ...) the agent's root
# certificate lives in the macOS keychain, and launchd jobs don't get the shell's SSL_CERT_FILE pointing at it
try:
    import truststore

    truststore.inject_into_ssl()
except ImportError:
    pass

HERE = Path(__file__).resolve().parent
YT_DIR = HERE / "reels" / "youtube"
LEDGER = YT_DIR / "schedule.json"
CLIENT_SECRET = YT_DIR / "client_secret.json"
TOKEN = YT_DIR / "youtube_token.json"
REELS = HERE.parent.parent / "frontend" / "public" / "reels"
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",  # to confirm which channel we signed in to
]
# Managing playlists needs the broad youtube scope; uploads keep working with the narrow ones above.
PLAYLIST_SCOPES = SCOPES + ["https://www.googleapis.com/auth/youtube"]
PLAYLISTS = {  # one public playlist per track ("… in 60 sec", like the channel's others); videos join in publish order
    "torch": ("PyTorch In 60 Sec", "Every PyTorch op, visualized in 60 seconds: shapes, values and the gotchas. From MatrixView — https://matrixview-puce.vercel.app/pytorch"),
    "numpy": ("Numpy in 60 sec", "Every NumPy op, visualized in 60 seconds: shapes, axes and the gotchas. From MatrixView — https://matrixview-puce.vercel.app/numpy"),
    "pandas": ("Pandas In 60 Sec", "pandas operations, visualized in 60 seconds: groupby, merge, pivot and more. From MatrixView — https://matrixview-puce.vercel.app/pandas"),
    "mpl": ("Matplotlib In 60 Sec", "Matplotlib calls, visualized in 60 seconds: which data becomes which mark. From MatrixView — https://matrixview-puce.vercel.app/matplotlib"),
}
PLAYLIST_IDS = YT_DIR / "playlists.json"
EDUCATION = "27"  # YouTube category id

# Most-searched ops go out first; after these, the rest alternate PyTorch / NumPy in catalog order.
PRIORITY = [
    "torch/matmul", "numpy/where", "torch/reshape", "numpy/sum", "torch/softmax", "numpy/reshape",
    "torch/sum", "numpy/matmul", "torch/transpose", "numpy/arange", "torch/cat", "numpy/concatenate",
    "torch/argmax", "numpy/argmax", "torch/unsqueeze", "numpy/mean", "torch/add", "numpy/repeat",
    "numpy/transpose", "torch/permute", "numpy/stack", "torch/stack", "numpy/linspace",
    "torch/einsum", "numpy/einsum", "torch/gather", "numpy/unique", "torch/relu", "numpy/clip",
    "torch/mean", "numpy/dot", "torch/squeeze", "numpy/squeeze", "torch/max", "numpy/sort",
]
# pandas reels come after every PyTorch / NumPy one (their slots start once those run out), most-used first.
PANDAS_FIRST = [
    "groupby_agg", "merge", "pivot_table", "loc", "iloc", "filter_rows", "sort_values", "fillna", "dropna",
    "value_counts", "apply", "concat_rows", "melt", "rolling_mean", "drop_duplicates", "isna", "query", "describe",
    "astype", "map", "join", "set_index", "reset_index", "agg", "cumsum", "shift", "get_dummies", "crosstab",
]
MPL_FIRST = [  # Matplotlib follows pandas: the everyday plots first, then layout, axes setup, text and colour
    "bar", "plot", "scatter", "hist", "subplots", "imshow", "barh", "pie", "boxplot", "fill_between",
    "legend", "set_labels", "twinx", "df_plot", "df_plot_bar", "colorbar", "errorbar", "set_xlim",
]


def local_zone() -> ZoneInfo:
    real = os.path.realpath("/etc/localtime")
    if "zoneinfo/" in real:
        try:
            return ZoneInfo(real.split("zoneinfo/", 1)[1])
        except Exception:  # noqa: BLE001
            pass
    return ZoneInfo("America/Los_Angeles")


def is_final(mp4: Path) -> bool:
    """Only voiced, full-resolution reels go to YouTube (not the silent previews)."""
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height", "-of", "json", str(mp4)],
        capture_output=True, text=True, check=False,
    )
    try:
        streams = json.loads(out.stdout)["streams"]
    except (json.JSONDecodeError, KeyError):
        return False
    video = [s for s in streams if s.get("codec_type") == "video"]
    return any(s.get("codec_type") == "audio" for s in streams) and bool(video) and video[0].get("height") == 1920


def all_ops() -> set[str]:
    sys.path.insert(0, str(HERE.parent))
    from flowviz.backends import get_backends

    b = get_backends()
    return {f"{n}/{o}" for n in ("torch", "numpy", "pandas", "mpl") for o in b[n].ops}


def ready_reels(everything: bool = False) -> list[str]:
    found = all_ops() if everything else {
        f"{p.parent.name}/{p.stem}" for p in REELS.glob("*/*.mp4")
        if (p.with_suffix("").with_name(p.stem + ".youtube.json")).exists() and is_final(p)}
    ordered = [k for k in PRIORITY if k in found]
    rest = sorted(found - set(ordered))
    torch_rest = [k for k in rest if k.startswith("torch/")]
    numpy_rest = [k for k in rest if k.startswith("numpy/")]
    while torch_rest or numpy_rest:  # alternate tracks
        for pool in (torch_rest, numpy_rest):
            if pool:
                ordered.append(pool.pop(0))
    pandas = sorted(k for k in rest if k.startswith("pandas/"))
    ordered += [f"pandas/{op}" for op in PANDAS_FIRST if f"pandas/{op}" in pandas]
    ordered += [k for k in pandas if k.split("/")[1] not in PANDAS_FIRST]
    mpl = sorted(k for k in rest if k.startswith("mpl/"))
    ordered += [f"mpl/{op}" for op in MPL_FIRST if f"mpl/{op}" in mpl]
    ordered += [k for k in mpl if k.split("/")[1] not in MPL_FIRST]
    return ordered


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    """n-th (1-based; -1 = last) given weekday of a month."""
    if n > 0:
        d = date(year, month, 1)
        d += timedelta(days=(weekday - d.weekday()) % 7 + 7 * (n - 1))
        return d
    d = date(year + month // 12, month % 12 + 1, 1) - timedelta(days=1)
    return d - timedelta(days=(d.weekday() - weekday) % 7)


def us_holidays(year: int) -> set[date]:
    """US federal holidays plus Christmas Eve and New Year's Eve (no publishing on these)."""
    return {
        date(year, 1, 1), _nth_weekday(year, 1, 0, 3), _nth_weekday(year, 2, 0, 3), _nth_weekday(year, 5, 0, -1),
        date(year, 6, 19), date(year, 7, 4), _nth_weekday(year, 9, 0, 1), _nth_weekday(year, 10, 0, 2),
        date(year, 11, 11), _nth_weekday(year, 11, 3, 4), date(year, 12, 24), date(year, 12, 25), date(year, 12, 31),
    }


def is_holiday(d: date) -> bool:
    return d in us_holidays(d.year)


def slots(start: date, times: list[time], tz: ZoneInfo, weekends: bool = False):
    d = start
    while True:
        if (weekends or d.weekday() < 5) and not is_holiday(d):  # Mon-Fri, no holidays
            for t in times:
                yield datetime.combine(d, t, tz)
        d += timedelta(days=1)


def load_ledger() -> dict:
    return json.loads(LEDGER.read_text()) if LEDGER.exists() else {}


def save_ledger(ledger: dict) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps(ledger, indent=2) + "\n")


def plan(ledger: dict, start: date, times: list[time], tz: ZoneInfo, now: datetime,
         weekends: bool = False, everything: bool = False) -> list[tuple[str, datetime]]:
    """Give every ready reel without an upload its slot: the one SCHEDULE.md promised (if still ahead),
    else the next free future slot. Promised and used slots never move or get reused."""
    promised = planned_slots()
    taken = {datetime.fromisoformat(v["publish_at"]) for v in ledger.values()} | set(promised.values())
    gen = slots(start, times, tz, weekends)
    out = []
    for key in ready_reels(everything):
        if key in ledger:
            continue
        slot = promised.get(key)
        if slot is None or slot <= now + timedelta(hours=1):
            slot = next(gen)
            while slot in taken or slot <= now + timedelta(hours=1):
                slot = next(gen)
            taken.add(slot)
        out.append((key, slot))
    return sorted(out, key=lambda kv: kv[1])


def granted_scopes() -> set[str]:
    """Scopes the saved sign-in actually holds (from the token file, not what we ask for)."""
    try:
        return set(json.loads(TOKEN.read_text()).get("scopes") or [])
    except (OSError, json.JSONDecodeError):
        return set()


def youtube_client(interactive: bool = True, scopes: list[str] = SCOPES):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    have = granted_scopes()
    creds = Credentials.from_authorized_user_file(str(TOKEN), sorted(have)) if TOKEN.exists() and set(scopes) <= have else None
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except Exception as e:  # noqa: BLE001 — refresh token expired or revoked: sign in again
            print(f"  token refresh failed: {str(e)[:200]}", flush=True)  # a network/TLS error isn't an expired sign-in
            creds = None
    if not creds or not creds.valid:
        if not interactive:
            flag = "--playlists" if scopes is PLAYLIST_SCOPES else "--whoami"
            sys.exit(f"Sign-in expired, missing or without the needed permission — run `uv run --group video python "
                     f"videos/youtube_upload.py {flag}` once to sign in (unattended runs never open a browser).")
        if not CLIENT_SECRET.exists():
            sys.exit(f"Missing {CLIENT_SECRET} — see the setup steps at the top of this file.")
        wanted = sorted(set(scopes) | granted_scopes())  # never drop a permission an earlier sign-in gave
        creds = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET), wanted).run_local_server(port=0)
        TOKEN.write_text(creds.to_json())
    return build("youtube", "v3", credentials=creds)


def channel_title(yt) -> str:
    items = yt.channels().list(part="snippet", mine=True).execute().get("items", [])
    return items[0]["snippet"]["title"] if items else ""


def yt_safe(text: str) -> str:
    """YouTube rejects '<' and '>' in titles and descriptions."""
    return text.replace("->", "→").replace("<-", "←").replace("<", "‹").replace(">", "›")


def upload(yt, key: str, publish_at: datetime) -> str:
    from googleapiclient.http import MediaFileUpload

    backend, op = key.split("/")
    meta = json.loads((REELS / backend / f"{op}.youtube.json").read_text())
    tags, total = [], 0
    for t in [yt_safe(t.strip()) for t in meta["tags"].split(",") if t.strip()]:
        if total + len(t) + 2 > 480:
            break
        tags.append(t)
        total += len(t) + 2
    body = {
        "snippet": {
            "title": yt_safe(meta["titles"][0])[:100],
            "description": yt_safe(meta["description"])[:4900],
            "tags": tags,
            "categoryId": EDUCATION,
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": {
            "privacyStatus": "private",  # YouTube flips it to public at publishAt
            "publishAt": publish_at.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": True,  # AI voiceover (ElevenLabs)
        },
    }
    media = MediaFileUpload(str(REELS / backend / f"{op}.mp4"), mimetype="video/mp4", chunksize=-1, resumable=True)
    request = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        _, response = request.next_chunk()
    return response["id"]


def refresh_descriptions(yt, ledger: dict, limit: int) -> int:
    """Push each uploaded Short's current description (its .youtube.json) to YouTube, for videos whose description
    on YouTube differs. videos.update replaces the whole snippet, so the live title, tags and category are kept.
    Costs ~51 quota units per changed video; stops at the first quota error (rerun to continue)."""
    n = 0
    for key, row in ledger.items():
        if n >= limit:
            break
        backend, op = key.split("/")
        meta_file = REELS / backend / f"{op}.youtube.json"
        if not meta_file.exists():
            continue
        want = yt_safe(json.loads(meta_file.read_text())["description"])[:4900]
        items = yt.videos().list(part="snippet", id=row["video_id"]).execute().get("items", [])
        if not items:
            print(f"  {key}: video {row['video_id']} not found")
            continue
        snippet = items[0]["snippet"]
        if snippet.get("description", "") == want:
            continue
        body = {"id": row["video_id"], "snippet": {k: snippet[k] for k in ("title", "categoryId", "tags", "defaultLanguage",
                                                                           "defaultAudioLanguage") if k in snippet}}
        body["snippet"]["description"] = want
        try:
            yt.videos().update(part="snippet", body=body).execute()
        except Exception as e:  # noqa: BLE001 — quota: stop, the next run continues
            print(f"  stopped at {key}: {str(e)[:200]}")
            break
        n += 1
        print(f"  updated {key}", flush=True)
    return n


SCHEDULE_MD = YT_DIR / "SCHEDULE.md"


def planned_slots() -> dict[str, datetime]:
    """Slots promised in SCHEDULE.md (reels not yet uploaded keep them): key -> publish time."""
    out: dict[str, datetime] = {}
    if not SCHEDULE_MD.exists():
        return out
    tz = local_zone()
    week = None
    for line in SCHEDULE_MD.read_text().splitlines():
        m = re.match(r"\| \| \*\*Week of (\d\d \w{3} \d{4})\*\*", line)
        if m:
            week = datetime.strptime(m.group(1), "%d %b %Y").date()
            continue
        m = re.match(r"\| \d+ \| \w{3} (\d\d \w{3}), (\d\d:\d\d) \| [^|]*`(torch\.|np\.|)([\w.]+)`", line)
        if not m or week is None:
            continue
        day = next(week + timedelta(days=k) for k in range(7) if f"{week + timedelta(days=k):%d %b}" == m.group(1))
        track = {"torch.": "torch", "np.": "numpy", "": "pandas"}[m.group(3)]
        key = f"{track}/{m.group(4).split('.')[-1]}"
        out[key] = datetime.combine(day, time.fromisoformat(m.group(2)), tz)
    return out


def next_free_slot(ledger: dict, now: datetime, times: list[time] | None = None) -> datetime:
    """The first future weekday slot not taken by an upload or promised in SCHEDULE.md."""
    tz = local_zone()
    taken = {datetime.fromisoformat(v["publish_at"]) for v in ledger.values()} | set(planned_slots().values())
    for slot in slots(now.date() + timedelta(days=1), times or [time(9), time(18)], tz):
        if slot not in taken and slot > now + timedelta(hours=1):
            return slot
    raise RuntimeError("no free slot")


def mark_uploaded_in_schedule(key: str, video_id: str) -> None:
    """Fill the YouTube column of the reel's SCHEDULE.md row (the row stays where it was planned)."""
    if not SCHEDULE_MD.exists():
        return
    backend, op = key.split("/")
    call = {"torch": f"`torch.{op}`", "numpy": f"`np.{op}`", "pandas": f"pandas · `{op}`", "mpl": f"matplotlib · `{op}`"}[backend]
    lines = SCHEDULE_MD.read_text().splitlines()
    for i, line in enumerate(lines):
        if call in line and line.rstrip().endswith("| — |"):
            lines[i] = line.rstrip()[: -len("| — |")] + f"| [uploaded](https://youtu.be/{video_id}) |"
            break
    SCHEDULE_MD.write_text("\n".join(lines) + "\n")


def upload_one(key: str, at: datetime | None, channel: str) -> None:
    """--only: upload one finished reel into `at` (or the next free slot), never opening a browser."""
    tz = local_zone()
    now = datetime.now(tz)
    ledger = load_ledger()
    if key in ledger:
        sys.exit(f"{key} is already uploaded: https://youtu.be/{ledger[key]['video_id']}")
    backend, op = key.split("/")
    mp4 = REELS / backend / f"{op}.mp4"
    if not mp4.exists() or not is_final(mp4) or not (REELS / backend / f"{op}.youtube.json").exists():
        sys.exit(f"{key} is not a finished reel (voiced, 1080x1920, with its YouTube text).")
    slot = at or next_free_slot(ledger, now)
    if slot <= now + timedelta(hours=1):
        sys.exit(f"Slot {slot:%a %d %b %H:%M} has passed (or is within the hour); leave --at out for the next free slot.")
    taken = {k for k, v in ledger.items() if datetime.fromisoformat(v["publish_at"]) == slot}
    if taken:
        sys.exit(f"Slot {slot:%a %d %b %H:%M} is already used by {taken.pop()}.")
    yt = youtube_client(interactive=False)
    signed_in = channel_title(yt)
    if signed_in != channel:
        sys.exit(f"Signed in to channel {signed_in!r}, not {channel!r}. Delete {TOKEN.name} and sign in again.")
    vid = upload(yt, key, slot)
    ledger[key] = {"video_id": vid, "publish_at": slot.isoformat(), "uploaded_at": datetime.now(tz).isoformat()}
    save_ledger(ledger)
    mark_uploaded_in_schedule(key, vid)
    if set(PLAYLIST_SCOPES) <= granted_scopes():
        pl = youtube_client(interactive=False, scopes=PLAYLIST_SCOPES)
        add_to_playlists(pl, ledger)
        sort_playlists(pl)
    print(json.dumps({"key": key, "video_id": vid, "publish_at": slot.isoformat()}))


def append_track(backend: str) -> None:
    """Add a track's reels to SCHEDULE.md after every slot already promised (rows already there never move)."""
    tz = local_zone()
    now = datetime.now(tz)
    ledger = load_ledger()
    rows = {k: datetime.fromisoformat(v["publish_at"]).astimezone(tz) for k, v in ledger.items()}
    rows.update({k: v for k, v in planned_slots().items() if k not in rows})
    new = [k for k in ready_reels(everything=True) if k.startswith(f"{backend}/") and k not in rows]
    last = max(rows.values())
    gen = slots(last.date(), [time(9), time(18)], tz)
    for key in new:
        slot = next(gen)
        while slot <= last or slot in rows.values() or slot <= now + timedelta(hours=1):
            slot = next(gen)
        rows[key] = slot
    write_plan_md(SCHEDULE_MD, sorted(rows.items(), key=lambda kv: kv[1]), tz, ledger)
    print(f"Appended {len(new)} {backend} reels; last slot {max(rows.values()):%a %d %b %Y %H:%M}.")


def playlist_id(yt, backend: str) -> str:
    """The track's playlist: from playlists.json, else found on the channel by title, else created (public)."""
    ids = json.loads(PLAYLIST_IDS.read_text()) if PLAYLIST_IDS.exists() else {}
    if backend in ids:
        return ids[backend]
    title, description = PLAYLISTS[backend]
    page = None
    while True:
        res = yt.playlists().list(part="snippet", mine=True, maxResults=50, pageToken=page).execute()
        found = next((p["id"] for p in res.get("items", []) if p["snippet"]["title"] == title), None)
        if found or not res.get("nextPageToken"):
            break
        page = res["nextPageToken"]
    if not found:
        found = yt.playlists().insert(part="snippet,status", body={
            "snippet": {"title": title, "description": description, "defaultLanguage": "en"},
            "status": {"privacyStatus": "public"},
        }).execute()["id"]
        print(f"  created playlist {title!r} → https://www.youtube.com/playlist?list={found}")
    ids[backend] = found
    PLAYLIST_IDS.write_text(json.dumps(ids, indent=2) + "\n")
    return found


def add_to_playlists(yt, ledger: dict, limit: int | None = None) -> int:
    """Put every uploaded Short that isn't in its track's playlist yet into it, in publish order.
    Stops at the first error (quota) and keeps what worked in the ledger."""
    todo = sorted(((v["publish_at"], k) for k, v in ledger.items() if not v.get("playlist")))
    added = 0
    present: dict[str, set[str]] = {}  # playlist id → videos already in it (added by hand, say)
    for _, key in todo[:limit]:
        backend = key.split("/")[0]
        pid = playlist_id(yt, backend)
        if pid not in present:
            present[pid], page = set(), None
            while True:
                res = yt.playlistItems().list(part="contentDetails", playlistId=pid, maxResults=50, pageToken=page).execute()
                present[pid] |= {i["contentDetails"]["videoId"] for i in res.get("items", [])}
                if not (page := res.get("nextPageToken")):
                    break
        if ledger[key]["video_id"] in present[pid]:
            ledger[key]["playlist"] = pid
            save_ledger(ledger)
            continue
        try:
            yt.playlistItems().insert(part="snippet", body={
                "snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": ledger[key]["video_id"]}},
            }).execute()
        except Exception as e:  # noqa: BLE001 — usually the daily quota
            print(f"  stopped adding to playlists at {key}: {str(e)[:160]}")
            break
        ledger[key]["playlist"] = pid
        save_ledger(ledger)
        added += 1
    return added


def sort_playlists(yt) -> int:
    """Put each track's playlist in publish order (oldest first), moving only items that are out of place."""
    ids = json.loads(PLAYLIST_IDS.read_text()) if PLAYLIST_IDS.exists() else {}
    scheduled = {v["video_id"]: v["publish_at"] for v in load_ledger().values()}  # scheduled Shorts have no publish date yet
    moved = 0
    for pid in ids.values():
        items, page = [], None
        while True:
            res = yt.playlistItems().list(part="snippet,contentDetails", playlistId=pid, maxResults=50, pageToken=page).execute()
            items += res.get("items", [])
            if not (page := res.get("nextPageToken")):
                break
        when = lambda it: datetime.fromisoformat((scheduled.get(it["contentDetails"]["videoId"]) or it["contentDetails"].get("videoPublishedAt")
                                                  or "9999-12-31T00:00:00+00:00").replace("Z", "+00:00"))
        current = sorted(items, key=lambda it: it["snippet"]["position"])
        for pos, it in enumerate(sorted(items, key=when)):
            if current[pos]["id"] == it["id"]:
                continue
            try:
                yt.playlistItems().update(part="snippet", body={"id": it["id"], "snippet": {
                    "playlistId": pid, "resourceId": it["snippet"]["resourceId"], "position": pos}}).execute()
            except Exception as e:  # noqa: BLE001 — a playlist sorted by YouTube (not "Manual") orders itself
                if "manualSortRequired" not in str(e):
                    raise
                print(f"  playlist {pid} orders itself (its video ordering isn't Manual) — left as YouTube sorts it")
                break
            current.remove(it)
            current.insert(pos, it)
            moved += 1
    return moved


def write_plan_md(path: Path, todo: list[tuple[str, datetime]], tz: ZoneInfo, ledger: dict | None = None) -> None:
    ledger = ledger or {}
    rows, week = [], None
    for i, (key, slot) in enumerate(todo, 1):
        backend, op = key.split("/")
        meta = REELS / backend / f"{op}.youtube.json"
        title = json.loads(meta.read_text())["titles"][0] if meta.exists() else "(title written when the reel is generated)"
        wk = slot.isocalendar()[1]
        if wk != week:
            rows.append(f"| | **Week of {slot - timedelta(days=slot.weekday()):%d %b %Y}** | | | |")
            week = wk
        lib = {"torch": "PyTorch", "numpy": "NumPy", "pandas": "pandas", "mpl": "Matplotlib"}[backend]
        call = {"torch": f"torch.{op}", "numpy": f"np.{op}", "pandas": op, "mpl": op}[backend]
        vid = ledger.get(key, {}).get("video_id")
        status = f"[uploaded](https://youtu.be/{vid})" if vid else "—"
        rows.append(f"| {i} | {slot:%a %d %b, %H:%M} | {lib} · `{call}` | {title} | {status} |")
    last = todo[-1][1] if todo else None
    head = [f"# Reel upload schedule ({tz.key})", "",
            f"{len(todo)} reels · 2 per weekday (Mon–Fri) · weekends and US holidays skipped"
            + (f" · last one {last:%a %d %b %Y}" if last else ""), "",
            "Channel: **ContextZeroAI** · started " + (f"{todo[0][1]:%a %d %b %Y}" if todo else "—")
            + ". Reels not yet uploaded keep their planned slot.", "",
            "| # | Publishes | Reel | Title | YouTube |", "|---|---|---|---|---|"]
    path.write_text("\n".join(head + rows) + "\n")
    print(f"Plan written to {path}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--max", type=int, default=6, help="uploads this run (default quota allows ~6/day)")
    ap.add_argument("--times", default="09:00,18:00", help="daily publish times, local, comma-separated")
    ap.add_argument("--start", help="first publish date YYYY-MM-DD (default: tomorrow)")
    ap.add_argument("--dry-run", action="store_true", help="print the plan; no sign-in, no uploads")
    ap.add_argument("--unattended", action="store_true", help="never open a browser (for the daily background job)")
    ap.add_argument("--whoami", action="store_true", help="sign in and print the channel name; upload nothing")
    ap.add_argument("--weekends", action="store_true", help="also publish on Saturday/Sunday (default: weekdays only)")
    ap.add_argument("--all-ops", action="store_true", help="with --dry-run: plan every op, voiced or not")
    ap.add_argument("--plan-md", help="with --dry-run: also write the plan as a markdown table to this path")
    ap.add_argument("--min-ready", type=int, default=30,
                    help="don't start the schedule until this many voiced reels exist (first run only)")
    ap.add_argument("--only", help="upload just this reel (backend/op), e.g. numpy/matmul")
    ap.add_argument("--playlists", action="store_true", help="put every uploaded Short into its track's playlist "
                    "(creates the playlists; the first run asks you to sign in to grant playlist access)")
    ap.add_argument("--refresh-descriptions", type=int, metavar="N", help="update the description of up to N uploaded "
                    "Shorts whose text changed (e.g. a new link); ~51 quota units each")
    ap.add_argument("--append-track", help="add this track's reels (e.g. pandas) to SCHEDULE.md after the last slot")
    ap.add_argument("--at", help="with --only: publish time, ISO 8601 with offset (default: next free slot)")
    ap.add_argument("--channel", default="ContextZeroAI",
                    help="exact channel name to upload to; refuse if the signed-in channel differs (default: ContextZeroAI)")
    args = ap.parse_args()

    if args.whoami:
        print(f"Signed in to channel: {channel_title(youtube_client())!r}")
        return
    if args.playlists:
        yt = youtube_client(interactive=not args.unattended, scopes=PLAYLIST_SCOPES)
        signed_in = channel_title(yt)
        if signed_in != args.channel:
            sys.exit(f"Signed in to channel {signed_in!r}, not {args.channel!r}.")
        n = add_to_playlists(yt, load_ledger())
        print(f"Added {n} Shorts to their playlists; moved {sort_playlists(yt)} into publish order.")
        return
    if args.refresh_descriptions:
        yt = youtube_client(interactive=not args.unattended, scopes=PLAYLIST_SCOPES)  # editing videos needs `youtube`
        signed_in = channel_title(yt)
        if signed_in != args.channel:
            sys.exit(f"Signed in to channel {signed_in!r}, not {args.channel!r}.")
        print(f"Updated {refresh_descriptions(yt, load_ledger(), args.refresh_descriptions)} descriptions.")
        return
    if args.append_track:
        append_track(args.append_track)
        return
    if args.only:
        upload_one(args.only, datetime.fromisoformat(args.at) if args.at else None, args.channel)
        return

    tz = local_zone()
    now = datetime.now(tz)
    start = date.fromisoformat(args.start) if args.start else now.date() + timedelta(days=1)
    times = [time.fromisoformat(t.strip()) for t in args.times.split(",")]
    ledger = load_ledger()

    todo = plan(ledger, start, times, tz, now, args.weekends, args.all_ops and args.dry_run)
    print(f"Time zone {tz.key}; {len(ledger)} already scheduled; {len(todo)} ready reels without a slot.")
    for key, slot in todo[: args.max] if not args.dry_run else todo:
        print(f"  {slot:%a %d %b %H:%M}  {key}")
    if args.dry_run and args.plan_md:
        done = [(k, datetime.fromisoformat(v["publish_at"]).astimezone(tz)) for k, v in ledger.items()]
        write_plan_md(Path(args.plan_md), sorted(done + todo, key=lambda kv: kv[1]), tz, ledger)
    if args.dry_run or not todo:
        return
    if not ledger and len(todo) < args.min_ready:
        sys.exit(f"Only {len(todo)} voiced reels are ready; the schedule starts once {args.min_ready} are (--min-ready).")
    if not args.channel:
        sys.exit("Pass --channel \"<your channel name>\" so uploads can't go to the wrong account.")

    yt = youtube_client(interactive=not args.unattended)
    signed_in = channel_title(yt)
    if signed_in != args.channel:
        sys.exit(f"Signed in to channel {signed_in!r}, not {args.channel!r}. Delete {TOKEN.name} and sign in again.")
    print(f"Uploading to channel {signed_in!r}.")
    for key, slot in todo[: args.max]:
        try:
            vid = upload(yt, key, slot)
        except Exception as e:  # noqa: BLE001 — stop on the first failure (often quota); the ledger keeps what worked
            if "RefreshError" in type(e).__name__:
                sys.exit(f"Sign-in expired: {e}")
            print(f"Stopped at {key}: {e}")
            break
        ledger[key] = {"video_id": vid, "publish_at": slot.isoformat(), "uploaded_at": datetime.now(tz).isoformat()}
        save_ledger(ledger)
        mark_uploaded_in_schedule(key, vid)
        print(f"  uploaded {key} → https://youtu.be/{vid}  (publishes {slot:%a %d %b %H:%M})")
    if set(PLAYLIST_SCOPES) <= granted_scopes():
        pl = youtube_client(interactive=False, scopes=PLAYLIST_SCOPES)
        add_to_playlists(pl, ledger)
        sort_playlists(pl)
    left = len(todo) - min(len(todo), args.max)
    if left:
        print(f"{left} more ready — run again tomorrow (API quota) to schedule them.")


if __name__ == "__main__":
    main()
