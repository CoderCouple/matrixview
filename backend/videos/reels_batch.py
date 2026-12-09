"""Voice + render reels in upload-schedule order, one at a time.

Stops at the first failure (e.g. ElevenLabs credits or the key's usage cap) so
nothing retries into a loop. Reels that are already voiced at 1080p and newer
than their script are skipped, and unchanged narration always comes from the
voice cache, so re-running only pays for what is new.

  uv run --group video python videos/reels_batch.py --first 60
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCHEDULE = HERE / "reels" / "youtube" / "SCHEDULE.md"
SCRIPTS = HERE / "reels" / "scripts"
OUT = HERE.parent.parent / "frontend" / "public" / "reels"


def scheduled(n: int) -> list[tuple[str, str]]:
    ops = re.findall(r"`(torch|np)\.([a-z_0-9]+)`", SCHEDULE.read_text())
    return [("torch" if lib == "torch" else "numpy", op) for lib, op in ops][:n]


def voiced_and_current(backend: str, op: str) -> bool:
    mp4, script = OUT / backend / f"{op}.mp4", SCRIPTS / backend / f"{op}.json"
    if not mp4.exists() or mp4.stat().st_mtime < script.stat().st_mtime:
        return False
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,height", "-of", "json", str(mp4)],
                           capture_output=True, text=True, check=False)
    streams = json.loads(probe.stdout or "{}").get("streams", [])
    return any(s.get("codec_type") == "audio" for s in streams) and any(s.get("height") == 1920 for s in streams)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--first", type=int, default=60)
    ap.add_argument("--force", nargs="*", default=[], help="backend/op to re-render even if current")
    args = ap.parse_args()

    todo = scheduled(args.first)
    cache = HERE / "reels" / "voice_cache"
    before = len(list(cache.glob("*.mp3")))
    for i, (backend, op) in enumerate(todo, 1):
        key = f"{backend}/{op}"
        if key not in args.force and voiced_and_current(backend, op):
            print(f"[{i}/{len(todo)}] {key}: already voiced, skip", flush=True)
            continue
        t0 = time.time()
        print(f"[{i}/{len(todo)}] {key}: rendering with voice…", flush=True)
        r = subprocess.run([sys.executable, str(HERE / "reels.py"), "--backend", backend, "--ops", op],
                           cwd=HERE.parent, capture_output=True, text=True, check=False)
        if r.returncode != 0:
            print(f"STOPPED at {key} (exit {r.returncode}). Last output:\n" + "\n".join((r.stdout + r.stderr).splitlines()[-15:]))
            break
        print(f"    done in {time.time() - t0:.0f}s", flush=True)
    print(f"New voice clips generated this run: {len(list(cache.glob('*.mp3'))) - before}")


if __name__ == "__main__":
    main()
