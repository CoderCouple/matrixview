"""Anonymous visit counting for the public site, and the numbers behind the admin Visitors tab.

POST /api/hit     one page view or event: {p: path, r: referring site, v: random visitor id, e: event}
                  no cookies, no IP address, nothing personal; the site doesn't send hits from the owner's
                  browsers (?me=1) or from localhost.
GET  /api/stats   aggregates for the last `days` days; needs the X-Stats-Token header (STATS_TOKEN on the server).

Hits go to SQLite on the Railway volume (/data/stats.db, or $STATS_DB). Without a volume (local dev) hits are
accepted and dropped.
"""

from __future__ import annotations

import hmac
import os
import re
import sqlite3
import threading
from datetime import UTC, datetime, timedelta
from pathlib import Path

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api")
_lock = threading.Lock()
EVENTS = {"view", "short", "run", "gotcha"}
TRACKS = {"pytorch", "numpy", "pandas", "matplotlib"}


def db_path() -> Path | None:
    if os.environ.get("STATS_DB"):
        return Path(os.environ["STATS_DB"])
    return Path("/data/stats.db") if Path("/data").is_dir() else None


def connect() -> sqlite3.Connection | None:
    path = db_path()
    if path is None:
        return None
    con = sqlite3.connect(path, timeout=5)
    con.execute("""CREATE TABLE IF NOT EXISTS hits (
        ts TEXT NOT NULL, day TEXT NOT NULL, vid TEXT NOT NULL, event TEXT NOT NULL,
        path TEXT NOT NULL, track TEXT NOT NULL, ref TEXT NOT NULL)""")
    con.execute("CREATE INDEX IF NOT EXISTS hits_day ON hits (day)")
    return con


class Hit(BaseModel):
    p: str = Field(max_length=200)
    v: str = Field(min_length=8, max_length=40)
    r: str = Field(default="", max_length=100)
    e: str = "view"


def clean_ref(ref: str) -> str:
    """Just the referring site, without www. (and nothing for our own pages)."""
    host = re.sub(r"^www\.", "", ref.strip().lower())
    host = re.sub(r"[^a-z0-9.\-]", "", host)[:80]
    return "" if not host or "matrixview" in host or host in ("localhost", "127.0.0.1") else host


@router.post("/hit", status_code=204)
def hit(h: Hit) -> None:
    if h.e not in EVENTS or not re.fullmatch(r"[A-Za-z0-9_-]+", h.v):
        return
    path = h.p.split("?")[0][:200] or "/"
    seg = path.strip("/").split("/")[0]
    track = seg if seg in TRACKS else ""
    now = datetime.now(UTC)
    with _lock:
        con = connect()
        if con is None:
            return
        with con:
            # a runaway client can't flood the table: at most 500 rows per visitor per day
            if con.execute("SELECT COUNT(*) FROM hits WHERE day = ? AND vid = ?", (now.date().isoformat(), h.v)).fetchone()[0] >= 500:
                return
            con.execute("INSERT INTO hits VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (now.isoformat(timespec="seconds"), now.date().isoformat(), h.v, h.e, path, track, clean_ref(h.r)))
        con.close()


def _authorized(token: str | None) -> None:
    want = os.environ.get("STATS_TOKEN", "")
    if not want or not token or not hmac.compare_digest(want, token):
        raise HTTPException(403, "Stats need the right X-Stats-Token.")


@router.get("/stats")
def stats(days: int = 30, x_stats_token: str | None = Header(default=None)) -> dict:
    _authorized(x_stats_token)
    days = max(1, min(days, 365))
    con = connect()
    if con is None:
        return {"enabled": False}
    since = (datetime.now(UTC).date() - timedelta(days=days - 1)).isoformat()
    q = lambda sql, *a: con.execute(sql, (since, *a)).fetchall()  # noqa: E731
    daily = q("""SELECT day, COUNT(DISTINCT vid), SUM(event = 'view') FROM hits WHERE day >= ? GROUP BY day ORDER BY day""")
    total = q("SELECT COUNT(DISTINCT vid), SUM(event = 'view') FROM hits WHERE day >= ?")[0]
    returning = q("""SELECT COUNT(*) FROM (SELECT vid FROM hits WHERE day >= ? GROUP BY vid HAVING COUNT(DISTINCT day) > 1)""")[0][0]
    out = {
        "enabled": True,
        "days": days,
        "visitors": total[0] or 0,
        "views": total[1] or 0,
        "returning": returning,
        "daily": [{"day": d, "visitors": v, "views": n or 0} for d, v, n in daily],
        "pages": [{"path": p, "views": n, "visitors": v} for p, n, v in q(
            """SELECT path, COUNT(*), COUNT(DISTINCT vid) FROM hits WHERE day >= ? AND event = 'view'
               GROUP BY path ORDER BY COUNT(DISTINCT vid) DESC, COUNT(*) DESC LIMIT 25""")],
        "tracks": [{"track": t, "visitors": v} for t, v in q(
            """SELECT track, COUNT(DISTINCT vid) FROM hits WHERE day >= ? AND track != '' GROUP BY track ORDER BY 2 DESC""")],
        "referrers": [{"site": r, "visitors": v} for r, v in q(
            """SELECT ref, COUNT(DISTINCT vid) FROM hits WHERE day >= ? AND ref != '' GROUP BY ref ORDER BY 2 DESC LIMIT 15""")],
        "events": {e: v for e, v in q(
            """SELECT event, COUNT(DISTINCT vid) FROM hits WHERE day >= ? AND event != 'view' GROUP BY event""")},
    }
    con.close()
    return out
