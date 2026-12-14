"""A folder for scheduling the Shorts as Instagram Reels by hand in Meta Business Suite.

For every Short scheduled on YouTube: the video, named "<date> <time> <track> <op>.mp4" so the folder sorts
in posting order, and checklist.html — post time (the YouTube slot), file, caption with a copy button and a
done checkbox (kept in the browser). Captions are the same as videos/instagram_post.py writes.

  uv run --group video python videos/instagram_pack.py                       # → ~/Desktop/MatrixView Instagram Reels
  uv run --group video python videos/instagram_pack.py --out /some/folder
Re-running adds new Shorts (e.g. after more YouTube uploads) and keeps existing files and checkmarks.
"""

from __future__ import annotations

import argparse
import html
import json
import shutil
from datetime import datetime
from pathlib import Path

from instagram_post import REELS, TZ, YT_LEDGER, caption, load_json

NAMES = {"torch": "PyTorch", "numpy": "NumPy", "pandas": "pandas", "mpl": "Matplotlib"}


def schedule() -> dict[str, datetime]:
    """Every reel's YouTube publish time: uploaded ones from the ledger, the rest from the slot the uploader
    plans for them (the same one its next run gives them)."""
    from datetime import date, time

    import youtube_upload as Y

    ledger = Y.load_ledger()
    out = {k: datetime.fromisoformat(v["publish_at"]) for k, v in ledger.items()}
    tz = Y.local_zone()
    times = [time(9), time(18)]
    for key, when in Y.plan(ledger, date(2026, 12, 10), times, tz, datetime.now(tz)):
        out.setdefault(key, when)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(Path.home() / "Desktop" / "MatrixView Instagram Reels"))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    rows = []
    for key, when in sorted(schedule().items(), key=lambda kv: kv[1]):
        backend, op = key.split("/")
        src = REELS / backend / f"{op}.mp4"
        if not src.exists():
            continue
        when = when.astimezone(TZ)
        name = f"{when:%Y-%m-%d %H%M} {backend} {op}.mp4"
        dst = out / name
        if not dst.exists() or dst.stat().st_size != src.stat().st_size:
            shutil.copy2(src, dst)
        rows.append((when, key, name, caption(key)))

    now = datetime.now(TZ)
    trs = []
    for i, (when, key, name, cap) in enumerate(rows):
        backend, op = key.split("/")
        due = "due" if when <= now else ""
        trs.append(f"""<tr class="{due}" data-key="{html.escape(key)}">
  <td class="done"><input type="checkbox" aria-label="posted"></td>
  <td class="when"><b>{when:%a %d %b %Y}</b><br>{when:%H:%M}{' · post now' if due else ''}</td>
  <td class="what"><span class="pill {backend}">{NAMES[backend]}</span> {html.escape(op)}<br><code>{html.escape(name)}</code></td>
  <td class="cap"><pre id="c{i}">{html.escape(cap)}</pre><button data-for="c{i}">Copy caption</button></td>
</tr>""")
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Instagram Reels Checklist</title>
<style>
:root {{ --bg:#f7f7fb; --card:#fff; --ink:#1b1d2a; --dim:#667; --line:#e3e4ee; --accent:#5046e5; --due:#fff6e0; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#0d0f1c; --card:#161a2b; --ink:#e8eaf6; --dim:#9aa3c7; --line:#262b42; --due:#2b2614; }} }}
body {{ margin:0; padding:24px 16px; background:var(--bg); color:var(--ink); font:15px/1.45 -apple-system, "Helvetica Neue", sans-serif; }}
main {{ max-width:1100px; margin:0 auto; }}
h1 {{ margin:0 0 6px; font-size:24px; }}
.sub {{ color:var(--dim); margin:0 0 18px; }}
ol.steps {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:14px 14px 14px 34px; margin:0 0 18px; }}
.bar {{ display:flex; gap:12px; align-items:center; margin:0 0 12px; flex-wrap:wrap; }}
table {{ width:100%; border-collapse:collapse; background:var(--card); border:1px solid var(--line); border-radius:10px; overflow:hidden; }}
td {{ border-top:1px solid var(--line); padding:10px; vertical-align:top; }}
tr.due td {{ background:var(--due); }}
tr.posted {{ opacity:.45; }}
td.done {{ width:28px; }} td.when {{ width:150px; white-space:nowrap; }} td.what {{ width:300px; }}
code {{ font-size:12px; color:var(--dim); word-break:break-all; }}
pre {{ white-space:pre-wrap; margin:0 0 6px; font:13px/1.4 -apple-system, sans-serif; max-height:7.5em; overflow:auto; }}
button {{ border:1px solid var(--accent); color:var(--accent); background:transparent; border-radius:6px; padding:4px 10px; cursor:pointer; }}
button.ok {{ background:var(--accent); color:#fff; }}
.pill {{ display:inline-block; border-radius:99px; padding:1px 8px; font-size:12px; color:#fff; }}
.torch {{ background:#ee4c2c; }} .numpy {{ background:#4d77cf; }} .pandas {{ background:#150458; }} .mpl {{ background:#11557c; }}
label {{ color:var(--dim); }}
@media (max-width:720px) {{ td.when, td.what {{ width:auto; }} tr {{ display:grid; grid-template-columns:28px 1fr; }} td.cap {{ grid-column:1 / -1; }} td.what {{ grid-column:2; }} }}
</style></head><body><main>
<h1>MatrixView → Instagram Reels</h1>
<p class="sub">{len(rows)} Reels for @contextzeroai, each at the time its Short goes public on YouTube (Pacific time). Highlighted rows are already due: post those now.</p>
<ol class="steps">
<li>Open <b>business.facebook.com</b> → <b>Planner</b> (or Create post → <b>Create reel</b>), with Instagram @contextzeroai selected.</li>
<li>Upload the row's video from this folder, click <b>Copy caption</b> here and paste it.</li>
<li><b>Schedule</b> for the row's date and time (or <b>Share now</b> for highlighted rows), then tick the box here.</li>
</ol>
<div class="bar"><label><input type="checkbox" id="hide"> Hide posted</label><span id="count"></span></div>
<table><tbody>
{''.join(trs)}
</tbody></table>
</main>
<script>
const KEY = "mv-ig-posted";
let posted = {{}};
try {{ posted = JSON.parse(localStorage.getItem(KEY) || "{{}}"); }} catch (e) {{}}
const save = () => {{ try {{ localStorage.setItem(KEY, JSON.stringify(posted)); }} catch (e) {{}} }};
const rows = [...document.querySelectorAll("tr[data-key]")];
function refresh() {{
  const hide = document.getElementById("hide").checked;
  let n = 0;
  rows.forEach(r => {{ const p = !!posted[r.dataset.key]; n += p; r.classList.toggle("posted", p); r.style.display = hide && p ? "none" : ""; }});
  document.getElementById("count").textContent = n + " of " + rows.length + " posted";
}}
rows.forEach(r => {{
  const box = r.querySelector("input");
  box.checked = !!posted[r.dataset.key];
  box.addEventListener("change", () => {{ if (box.checked) posted[r.dataset.key] = 1; else delete posted[r.dataset.key]; save(); refresh(); }});
}});
document.getElementById("hide").addEventListener("change", refresh);
document.querySelectorAll("button[data-for]").forEach(b => b.addEventListener("click", async () => {{
  const text = document.getElementById(b.dataset.for).textContent;
  try {{ await navigator.clipboard.writeText(text); }} catch (e) {{
    const t = document.createElement("textarea"); t.value = text; document.body.appendChild(t); t.select(); document.execCommand("copy"); t.remove();
  }}
  b.textContent = "Copied ✓"; b.classList.add("ok"); setTimeout(() => {{ b.textContent = "Copy caption"; b.classList.remove("ok"); }}, 1500);
}}));
refresh();
</script></body></html>"""
    (out / "checklist.html").write_text(page)
    print(f"{len(rows)} Reels in {out} (checklist.html)")


if __name__ == "__main__":
    main()
