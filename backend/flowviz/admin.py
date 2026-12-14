"""Local-only admin API: reel status (script, video, voice, YouTube) and a one-reel upload.

Mounted only when FLOWVIZ_ADMIN=1 (never set on the public server), and every request must come
from this machine: uploading needs the YouTube sign-in token, which only exists locally.

    FLOWVIZ_ADMIN=1 uv run flowviz      # then open http://localhost:5173/admin/reels (npm run dev)

GET  /api/admin/reels                       every op of every track with its reel's state
POST /api/admin/reels/{backend}/{op}/upload upload one finished reel into its slot (videos/youtube_upload.py --only)
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request

from .backends import get_backends

BACKEND_DIR = Path(__file__).resolve().parents[1]
VIDEOS = BACKEND_DIR / "videos"
REELS = BACKEND_DIR.parent / "frontend" / "public" / "reels"
SCRIPTS = VIDEOS / "reels" / "scripts"
LEDGER = VIDEOS / "reels" / "youtube" / "schedule.json"
TRACKS = ("torch", "numpy", "pandas", "mpl")

router = APIRouter(prefix="/api/admin")
_probe_cache: dict[tuple[str, float], dict] = {}


def _local_only(request: Request) -> None:
    host = request.client.host if request.client else ""
    if host not in ("127.0.0.1", "::1", "localhost"):
        raise HTTPException(403, "The admin API answers this machine only.")


def _uploader():
    sys.path.insert(0, str(VIDEOS))
    import youtube_upload  # noqa: PLC0415 — the uploader's own slot logic (no Google libraries needed to import)

    return youtube_upload


def probe(mp4: Path) -> dict:
    """{height, audio, seconds, loudness} of a video, cached by modification time.

    `loudness` is the audio's mean volume in dB (ffmpeg volumedetect), so a reel counts as voiced only
    when its audio is actually audible, not merely present."""
    key = (str(mp4), mp4.stat().st_mtime)
    if key not in _probe_cache:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,height:format=duration",
                              "-of", "json", str(mp4)], capture_output=True, text=True, check=False)
        try:
            data = json.loads(out.stdout or "{}")
        except json.JSONDecodeError:
            data = {}
        streams = data.get("streams", [])
        video = [s for s in streams if s.get("codec_type") == "video"]
        audio = any(s.get("codec_type") == "audio" for s in streams)
        loudness = None
        if audio:
            err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4), "-map", "0:a", "-af", "volumedetect",
                                  "-f", "null", "-"], capture_output=True, text=True, check=False).stderr
            m = re.search(r"mean_volume: (-?[\d.]+) dB", err)
            loudness = float(m.group(1)) if m else None
        _probe_cache[key] = {
            "height": video[0].get("height") if video else None,
            "audio": audio,
            "loudness": loudness,
            "seconds": round(float(data.get("format", {}).get("duration") or 0), 1),
        }
    return _probe_cache[key]


def _youtube_meta(path: Path) -> dict:
    """The reel's upload text (titles, description, tags) written by reels.py, or {} if absent/broken."""
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return {}


@router.get("/reels")
def reels(request: Request) -> dict:
    _local_only(request)
    yu = _uploader()
    ledger = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    planned = yu.planned_slots()
    now = datetime.now(yu.local_zone())
    mp4s = [p for p in REELS.glob("*/*.mp4")]
    with ThreadPoolExecutor(8) as pool:  # first load measures every reel's audio; later loads hit the cache
        list(pool.map(probe, mp4s))
    rows = []
    for track in TRACKS:
        backend = get_backends()[track]
        for op, spec in backend.ops.items():
            key = f"{track}/{op}"
            mp4 = REELS / track / f"{op}.mp4"
            info = probe(mp4) if mp4.exists() else None
            audible = bool(info and info["audio"] and info["loudness"] is not None and info["loudness"] > -60)
            voice = "voiced" if audible else ("silent" if info else "none")  # silent: a preview rendered without voice
            meta = _youtube_meta(REELS / track / f"{op}.youtube.json")
            # complete = ready to upload: every piece the upload needs is there
            missing = [name for name, ok in (
                ("script", (SCRIPTS / track / f"{op}.json").exists()),
                ("video", bool(info)),
                ("voice", audible),
                ("1080×1920", bool(info and info["height"] == 1920)),
                ("title", bool(meta.get("titles"))),
                ("description", bool(meta.get("description"))),
                ("tags", bool(meta.get("tags"))),
            ) if not ok]
            up = ledger.get(key)
            slot = planned.get(key)
            rows.append({
                "key": key, "backend": track, "op": op, "category": spec.category,
                "script": (SCRIPTS / track / f"{op}.json").exists(),
                "video": bool(info), "height": info and info["height"], "seconds": info and info["seconds"],
                "voiced": audible,
                "voice": voice,
                "loudness": info and info["loudness"],
                "complete": not missing,
                "missing": missing,
                "title": (meta.get("titles") or [None])[0],
                "description": meta.get("description"),
                "slot": slot.isoformat() if slot else None,
                "slotPassed": bool(slot and slot <= now + timedelta(hours=1)),
                "videoId": up and up["video_id"],
                "publishAt": up and up["publish_at"],
            })
    return {"rows": rows, "now": now.isoformat(), "channel": "ContextZeroAI"}


@router.post("/reels/{backend}/{op}/upload")
def upload(backend: str, op: str, request: Request) -> dict:
    """Upload one finished reel into its planned slot (or the next free one if it has none or it passed)."""
    _local_only(request)
    if backend not in TRACKS or op not in get_backends()[backend].ops:
        raise HTTPException(404, f"Unknown reel {backend}/{op}")
    yu = _uploader()
    key = f"{backend}/{op}"
    slot = yu.planned_slots().get(key)
    cmd = ["uv", "run", "--group", "video", "python", "videos/youtube_upload.py", "--only", key]
    if slot and slot > datetime.now(yu.local_zone()) + timedelta(hours=1):
        cmd += ["--at", slot.isoformat()]
    try:
        out = subprocess.run(cmd, cwd=BACKEND_DIR, capture_output=True, text=True, timeout=900, check=False)
    except subprocess.TimeoutExpired as e:
        raise HTTPException(504, "The upload took longer than 15 minutes; check YouTube Studio before retrying.") from e
    if out.returncode != 0:
        lines = [ln for ln in (out.stderr + out.stdout).strip().splitlines() if ln.strip()]
        raise HTTPException(400, lines[-1] if lines else f"upload failed (exit {out.returncode})")
    return json.loads(out.stdout.strip().splitlines()[-1])


STATS_TOKEN_FILE = Path(__file__).resolve().parent.parent / ".secrets" / "stats_token"  # gitignored
PUBLIC_API = "https://api-production-b3d72868.up.railway.app"


@router.get("/visitors")
def visitors(request: Request, days: int = 30) -> dict:
    """The public site's visitor stats (your own browsers excluded), fetched from the live API with the
    token that only this machine and the server know."""
    _local_only(request)
    import urllib.error
    import urllib.request

    if not STATS_TOKEN_FILE.exists():
        raise HTTPException(500, "No backend/.secrets/stats_token on this machine.")
    req = urllib.request.Request(f"{PUBLIC_API}/api/stats?days={int(days)}",
                                 headers={"X-Stats-Token": STATS_TOKEN_FILE.read_text().strip()})
    try:
        try:
            import truststore  # TLS-inspecting agents (Netskope): trust the macOS keychain

            truststore.inject_into_ssl()
        except ImportError:
            pass
        with urllib.request.urlopen(req, timeout=20) as r:  # noqa: S310 — fixed https URL
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise HTTPException(e.code, f"Live API said: {e.read()[:200].decode(errors='replace')}") from e
    except OSError as e:
        raise HTTPException(502, f"Couldn't reach the live API: {e}") from e
