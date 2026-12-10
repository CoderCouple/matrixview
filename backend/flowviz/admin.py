"""Local-only admin API: reel status (script, video, voice, YouTube) and a one-reel upload.

Mounted only when FLOWVIZ_ADMIN=1 (never set on the public server), and every request must come
from this machine: uploading needs the YouTube sign-in token, which only exists locally.

    FLOWVIZ_ADMIN=1 uv run flowviz      # then open http://localhost:5173/admin/reels (npm run dev)

GET  /api/admin/reels                       every op of every track with its reel's state
POST /api/admin/reels/{backend}/{op}/upload upload one finished reel into its slot (videos/youtube_upload.py --only)
"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request

from .backends import get_backends

BACKEND_DIR = Path(__file__).resolve().parents[1]
VIDEOS = BACKEND_DIR / "videos"
REELS = BACKEND_DIR.parent / "frontend" / "public" / "reels"
SCRIPTS = VIDEOS / "reels" / "scripts"
LEDGER = VIDEOS / "reels" / "youtube" / "schedule.json"
TRACKS = ("torch", "numpy", "pandas")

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
    """{height, audio, seconds} of a video, cached by modification time."""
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
        _probe_cache[key] = {
            "height": video[0].get("height") if video else None,
            "audio": any(s.get("codec_type") == "audio" for s in streams),
            "seconds": round(float(data.get("format", {}).get("duration") or 0), 1),
        }
    return _probe_cache[key]


@router.get("/reels")
def reels(request: Request) -> dict:
    _local_only(request)
    yu = _uploader()
    ledger = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    planned = yu.planned_slots()
    now = datetime.now(yu.local_zone())
    rows = []
    for track in TRACKS:
        backend = get_backends()[track]
        for op, spec in backend.ops.items():
            key = f"{track}/{op}"
            mp4 = REELS / track / f"{op}.mp4"
            info = probe(mp4) if mp4.exists() else None
            final = bool(info and info["audio"] and info["height"] == 1920)
            up = ledger.get(key)
            slot = planned.get(key)
            rows.append({
                "key": key, "backend": track, "op": op, "category": spec.category,
                "script": (SCRIPTS / track / f"{op}.json").exists(),
                "video": bool(info), "height": info and info["height"], "seconds": info and info["seconds"],
                "voiced": bool(info and info["audio"]),
                "complete": final and (REELS / track / f"{op}.youtube.json").exists(),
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
