#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_dashboard.py — 由 HANDOFF / STATUS / deliverables 生成對外儀表板（單檔 HTML + data.json）"""
from __future__ import annotations

import datetime as dt
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "dashboard"
HANDOFF = ROOT / "HANDOFF.md"
PROJ = ROOT / "projects"
DELIV = ROOT / "deliverables" / "INDEX.md"

ENTRY_RE = re.compile(r"^## \[(?P<ts>[^\]]+)\]\s*(?P<rest>.+)$")


def parse_handoff(limit: int = 40) -> list[dict]:
    out, cur = [], None
    for line in HANDOFF.read_text(encoding="utf-8").splitlines():
        m = ENTRY_RE.match(line.strip())
        if m:
            if cur:
                out.append(cur)
            head = m.group("rest")
            proj = re.search(r"project:([\w\-]+)", head)
            st = re.search(r"status:(\w+)", head)
            who = head.split("|")[0]
            cur = {"ts": m.group("ts").strip(), "who": who.strip(),
                   "project": proj.group(1) if proj else "",
                   "status": st.group(1) if st else "", "items": []}
        elif cur is not None and line.strip().startswith("- "):
            cur["items"].append(line.strip()[2:])
    if cur:
        out.append(cur)
    return out[:limit]


def parse_status() -> list[dict]:
    rows = []
    for d in sorted(p for p in PROJ.iterdir() if p.is_dir() and not p.name.startswith("_")):
        f = d / "STATUS.md"
        meta = {"slug": d.name, "status": "?", "owner": "?", "last_run": "?", "next": "", "evidence": ""}
        if f.exists():
            txt = f.read_text(encoding="utf-8")
            for k in ("status", "owner", "last_run", "next", "evidence"):
                m = re.search(rf"^{k}:\s*(.+)$", txt, re.M)
                if m:
                    meta[k] = m.group(1).strip()
        rows.append(meta)
    return rows


def parse_deliv() -> list[list[str]]:
    if not DELIV.exists():
        return []
    rows = []
    for line in DELIV.read_text(encoding="utf-8").splitlines():
        if line.startswith("| ") and "---" not in line and "檔名" not in line:
            rows.append([c.strip() for c in line.strip("|").split("|")])
    return rows[-25:][::-1]


def badge(status: str) -> str:
    cls = {"done": "ok", "partial": "warn", "blocked": "bad"}.get(status, "muted")
    label = {"done": "完成", "partial": "進行中", "blocked": "阻塞"}.get(status, status or "—")
    return f'<span class="badge {cls}">{html.escape(label)}</span>'


def main() -> int:
    entries = parse_handoff()
    projects = parse_status()
    deliv = parse_deliv()
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")

    timeline = []
    for e in entries:
        items = "".join(f"<li>{html.escape(i)}</li>" for i in e["items"])
        timeline.append(f"""
        <article class="card entry">
          <header><span class="ts">{html.escape(e['ts'])}</span> {badge(e['status'])}
            <span class="pill">{html.escape(e['project'] or '—')}</span></header>
          <div class="who">{html.escape(e['who'])}</div>
          <ul>{items}</ul>
        </article>""")

    pcards = []
    for p in projects:
        pcards.append(f"""
        <div class="card proj">
          <div class="prow"><strong>{html.escape(p['slug'])}</strong> {badge(p['status'])}</div>
          <div class="meta">owner: {html.escape(p['owner'])} · last: {html.escape(p['last_run'])}</div>
          <div class="next">下一步：{html.escape(p['next'] or '—')}</div>
        </div>""")

    drows = "".join(
        "<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>" for r in deliv
    ) or '<tr><td colspan="7" class="muted">暫無產出</td></tr>'

    page = f"""<!doctype html>
<html lang="zh-Hant"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI 共作儀表板</title>
<style>
:root{{--bg:#0b1220;--card:#141d2e;--line:#233049;--ink:#e8eef8;--dim:#8ea0bd;--ok:#3ddc97;--warn:#f2c94c;--bad:#ff6b6b;--acc:#5b9ee0}}
*{{box-sizing:border-box}}
body{{margin:0;background:linear-gradient(180deg,#0b1220,#0e1728 60%,#0b1220);color:var(--ink);
font-family:-apple-system,"Segoe UI","Noto Sans TC",system-ui,sans-serif;line-height:1.6}}
header.top{{padding:34px 20px 18px;max-width:1080px;margin:0 auto}}
h1{{margin:0;font-size:26px;letter-spacing:.5px}}
.sub{{color:var(--dim);font-size:13px;margin-top:6px}}
.wrap{{max-width:1080px;margin:0 auto;padding:0 20px 60px}}
h2{{font-size:15px;color:var(--acc);text-transform:uppercase;letter-spacing:1.4px;margin:34px 0 12px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px}}
.entry header{{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:12px;color:var(--dim)}}
.ts{{font-variant-numeric:tabular-nums}}
.who{{margin:6px 0 8px;font-size:13px;color:var(--acc)}}
.entry ul{{margin:0;padding-left:18px;font-size:13.5px;color:#cfdcf0}}
.entry li{{margin:3px 0}}
.badge{{font-size:11px;padding:2px 8px;border-radius:999px;border:1px solid var(--line)}}
.badge.ok{{color:var(--ok);border-color:#1f6b4a;background:#0f2a20}}
.badge.warn{{color:var(--warn);border-color:#6b5a1f;background:#2a2410}}
.badge.bad{{color:var(--bad);border-color:#6b2727;background:#2a1010}}
.badge.muted{{color:var(--dim)}}
.pill{{font-size:11px;padding:2px 8px;border-radius:6px;background:#1b2740;color:#a9bcd8}}
.proj .prow{{display:flex;justify-content:space-between;align-items:center;gap:8px}}
.proj .meta{{font-size:12px;color:var(--dim);margin-top:4px}}
.proj .next{{font-size:12.5px;margin-top:6px;color:#cfdcf0}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;background:var(--card);
border:1px solid var(--line);border-radius:12px;overflow:hidden}}
th,td{{padding:8px 10px;text-align:left;border-bottom:1px solid var(--line)}}
th{{color:var(--dim);font-weight:600;font-size:11.5px;text-transform:uppercase;letter-spacing:.6px}}
tr:last-child td{{border-bottom:none}}
.muted{{color:var(--dim)}}
footer{{max-width:1080px;margin:0 auto;padding:24px 20px 50px;color:var(--dim);font-size:12px}}
a{{color:var(--acc)}}
</style></head>
<body>
<header class="top">
  <h1>多機多 AI 共作儀表板</h1>
  <div class="sub">GitHub 記憶 · Google Drive 產出 · Cloudflare 門面 ｜ 更新 {now}</div>
</header>
<div class="wrap">
  <h2>專案狀態</h2>
  <div class="grid">{''.join(pcards) or '<div class="card muted">未登記專案</div>'}</div>

  <h2>交接動態（最新 {len(entries)} 條）</h2>
  <div class="grid" style="grid-template-columns:1fr">{''.join(timeline) or '<div class="card muted">暫無交接紀錄</div>'}</div>

  <h2>最近產出</h2>
  <table><thead><tr><th>日期</th><th>專案</th><th>檔名</th><th>大小</th><th>sha256</th><th>Drive</th><th>負責</th></tr></thead>
  <tbody>{drows}</tbody></table>
</div>
<footer>
  由 <code>scripts/build_dashboard.py</code> 自動生成 — 最後更新 {now} ·
  <a href="data.json">data.json</a>
</footer>
</body></html>"""

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "index.html").write_text(page, encoding="utf-8")
    (OUT_DIR / "data.json").write_text(json.dumps(
        {"generated": now, "projects": projects, "handoff": entries,
         "deliverables": deliv}, ensure_ascii=False, indent=2), encoding="utf-8")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"dashboard written: {OUT_DIR/'index.html'} ({len(page):,} chars), entries={len(entries)}, projects={len(projects)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
