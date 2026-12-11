#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
hub.py — 任務租約與檢查點（解決「兩個 AI 撞車」同「做一半死掉」）

子命令：
  claim      --project <slug> --task "<做咩>" --agent <代號> [--minutes 60]
  status     [--project <slug>]
  checkpoint --task-id <id> --agent <代號> --step "<步驟>" [--out <路徑>] [--minutes 60]
  close      --task-id <id> --agent <代號> --result done|partial|blocked [--note "..."]

狀態檔：state/tasks/<task_id>.json（會 commit，跨機共享）
租約：lease_until 過期後，其他 AI 才可以接手（--force 需要人手決定）
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import re
import string
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state" / "tasks"
TZ = dt.timezone(dt.timedelta(hours=8))


def now() -> dt.datetime:
    return dt.datetime.now(TZ)


def iso(t: dt.datetime) -> str:
    return t.isoformat(timespec="seconds")


def load(task_id: str) -> dict:
    p = STATE / f"{task_id}.json"
    if not p.exists():
        raise SystemExit(f"任務 {task_id} 唔存在（state/tasks/）")
    return json.loads(p.read_text(encoding="utf-8"))


def save(t: dict) -> Path:
    STATE.mkdir(parents=True, exist_ok=True)
    p = STATE / f"{t['task_id']}.json"
    p.write_text(json.dumps(t, ensure_ascii=False, indent=2), encoding="utf-8")
    return p


def git(args: list[str]) -> tuple[int, str]:
    r = subprocess.run(["git"] + args, cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def auto_commit(msg: str) -> str:
    git(["add", "-A"])
    code, out = git(["-c", "user.name=ai-collab-bot", "-c", "user.email=bot@local",
                     "commit", "-m", msg])
    if code != 0:
        return "commit: nothing/FAIL " + out.strip()[:120]
    code2, out2 = git(["push"])
    return "pushed" if code2 == 0 else "push FAIL: " + out2.strip()[:120]


def active_for(project: str) -> list[dict]:
    out = []
    if not STATE.exists():
        return out
    for f in STATE.glob("*.json"):
        try:
            t = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        if t.get("state") == "open" and (not project or t.get("project") == project):
            out.append(t)
    return out


def cmd_claim(a) -> int:
    for t in active_for(a.project):
        until = dt.datetime.fromisoformat(t["lease_until"])
        if until > now():
            print(f"❌ 已經有任務進行中：{t['task_id']} by {t['owner']}（租約到 {t['lease_until']}）")
            print(f"   內容：{t['title']}")
            print("   等租約過期，或用不同 project；唔准同時開兩個寫手。")
            return 3
    tid = "T-" + now().strftime("%Y%m%d-%H%M") + "-" + "".join(random.choices(string.ascii_lowercase + string.digits, k=4))
    t = {
        "task_id": tid,
        "project": a.project,
        "title": a.task,
        "owner": a.agent,
        "state": "open",
        "created": iso(now()),
        "lease_until": iso(now() + dt.timedelta(minutes=a.minutes)),
        "steps": [],
        "accept": a.accept or [],
        "result": None,
    }
    p = save(t)
    msg = auto_commit(f"claim {tid} {a.agent}: {a.task[:50]}")
    print(f"✅ claimed {tid}")
    print(f"   lease until {t['lease_until']}（過期後其他人可接手）")
    print(f"   state file: {p.relative_to(ROOT)}  [{msg}]")
    print(f"   下一步：hub.py checkpoint --task-id {tid} --agent {a.agent} --step \"第一步\"")
    return 0


def cmd_checkpoint(a) -> int:
    t = load(a.task_id)
    if t["state"] != "open":
        print(f"任務已關閉（{t['state']}），唔可以再加檢查點。")
        return 3
    if t["owner"] != a.agent and dt.datetime.fromisoformat(t["lease_until"]) > now():
        print(f"❌ 租約仍屬 {t['owner']}，你（{a.agent}）唔可以寫。")
        return 3
    t["owner"] = a.agent
    t["lease_until"] = iso(now() + dt.timedelta(minutes=a.minutes))
    t["steps"].append({"n": len(t["steps"]) + 1, "do": a.step, "out": a.out,
                       "at": iso(now()), "by": a.agent})
    save(t)
    msg = auto_commit(f"checkpoint {a.task_id} step{len(t['steps'])} {a.agent}")
    print(f"✅ step {len(t['steps'])}: {a.step}  (lease → {t['lease_until']}) [{msg}]")
    return 0


def cmd_close(a) -> int:
    t = load(a.task_id)
    if t["owner"] != a.agent and dt.datetime.fromisoformat(t["lease_until"]) > now():
        print(f"❌ 租約屬 {t['owner']}，唔可以由你關閉。")
        return 3
    t["state"] = "closed"
    t["result"] = a.result
    t["closed_at"] = iso(now())
    t["closed_by"] = a.agent
    t["note"] = a.note
    save(t)
    msg = auto_commit(f"close {a.task_id} {a.result} by {a.agent}")
    print(f"✅ closed {a.task_id} → {a.result} [{msg}]")
    print("   記得跑 scripts/finish.py 寫交接條目（呢步唔會自動幫你寫）")
    return 0


def cmd_status(a) -> int:
    rows = []
    if STATE.exists():
        for f in sorted(STATE.glob("*.json")):
            t = json.loads(f.read_text(encoding="utf-8"))
            if a.project and t.get("project") != a.project:
                continue
            rows.append(t)
    if not rows:
        print("（冇任務紀錄）")
        return 0
    print(f"{'task_id':<26}{'project':<18}{'owner':<12}{'state':<8}{'lease_until':<22}title")
    for t in rows[-20:]:
        print(f"{t['task_id']:<26}{t.get('project',''):<18}{t.get('owner',''):<12}"
              f"{t.get('state',''):<8}{t.get('lease_until',''):<22}{t.get('title','')[:40]}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("claim"); c.add_argument("--project", required=True)
    c.add_argument("--task", required=True); c.add_argument("--agent", required=True)
    c.add_argument("--minutes", type=int, default=60); c.add_argument("--accept", action="append")
    c.set_defaults(func=cmd_claim)

    k = sub.add_parser("checkpoint"); k.add_argument("--task-id", required=True)
    k.add_argument("--agent", required=True); k.add_argument("--step", required=True)
    k.add_argument("--out", default=None); k.add_argument("--minutes", type=int, default=60)
    k.set_defaults(func=cmd_checkpoint)

    cl = sub.add_parser("close"); cl.add_argument("--task-id", required=True)
    cl.add_argument("--agent", required=True)
    cl.add_argument("--result", required=True, choices=["done", "partial", "blocked"])
    cl.add_argument("--note", default="")
    cl.set_defaults(func=cmd_close)

    s = sub.add_parser("status"); s.add_argument("--project", default="")
    s.set_defaults(func=cmd_status)

    a = ap.parse_args()
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
