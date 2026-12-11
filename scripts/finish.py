#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
finish.py — 收工儀式自動化（PRINCIPLES.md 第 4 節）

做齊：算 hash → 上傳 Drive（可選）→ 頂部插入交接條目 → 更新 STATUS frontmatter
→ 更新 deliverables/INDEX.md → 重建儀表板 → git commit（可選 push）

用法：
  python scripts/finish.py --agent claude --project opinion-monitor --status done \
    --did "寫完第一期收集器" --artifact dist/collector.py \
    --evidence "python -m py_compile collector.py OK" --next "接 Telegram 告警"

  # 唔想上傳／唔想 push：
  python scripts/finish.py ... --no-drive --no-push
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HANDOFF = ROOT / "HANDOFF.md"
DELIV_INDEX = ROOT / "deliverables" / "INDEX.md"
PENDING = ROOT / "deliverables" / "_pending_upload"
CONFIG = ROOT / "scripts" / "config.json"

DEFAULT_CONFIG = {
    "gapi": "D:/.hermes/hermes-agent/skills/productivity/google-workspace/scripts/google_api.py",
    "python": "D:/.hermes/venv/Scripts/python.exe",
    "drive_root": "AI-COLLAB",
    "drive_root_id": "",
    "drive_project_ids": {},
}


def cfg() -> dict:
    c = dict(DEFAULT_CONFIG)
    if CONFIG.exists():
        try:
            c.update(json.loads(CONFIG.read_text(encoding="utf-8")))
        except Exception:
            pass
    return c


def save_cfg(c: dict) -> None:
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding="utf-8")


def sha256_16(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def run(cmd: list[str], timeout: int = 180) -> tuple[int, str]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except Exception as e:  # noqa: BLE001
        return 1, f"{type(e).__name__}: {e}"


def drive_folder(c: dict, project: str) -> str | None:
    """回傳 /AI-COLLAB/<project> 的 folder id；建立失敗回 None。"""
    ids = c.setdefault("drive_project_ids", {})
    if ids.get(project):
        return ids[project]
    if not c.get("drive_root_id"):
        code, out = run([c["python"], c["gapi"], "drive", "create-folder", c["drive_root"]])
        m = re.search(r'"id"\s*:\s*"([A-Za-z0-9_\-]+)"', out)
        if code != 0 or not m:
            return None
        c["drive_root_id"] = m.group(1)
        save_cfg(c)
    code, out = run([c["python"], c["gapi"], "drive", "create-folder", project,
                     "--parent", c["drive_root_id"]])
    m = re.search(r'"id"\s*:\s*"([A-Za-z0-9_\-]+)"', out)
    if code != 0 or not m:
        return None
    ids[project] = m.group(1)
    save_cfg(c)
    return ids[project]


def drive_upload(c: dict, path: Path, project: str) -> tuple[str, str]:
    """回傳 (狀態, drive_id 或 原因)。"""
    folder = drive_folder(c, project)
    if not folder:
        return "PENDING", "no_folder（Drive 授權或資料夾建立失敗）"
    code, out = run([c["python"], c["gapi"], "drive", "upload", str(path),
                     "--name", path.name, "--parent", folder], timeout=900)
    m = re.search(r'"id"\s*:\s*"([A-Za-z0-9_\-]+)"', out)
    if code == 0 and m:
        return "OK", m.group(1)
    reason = "insufficient_scope" if "insufficient" in out.lower() or "403" in out else out.strip().splitlines()[-1][:120]
    return "PENDING", reason


def insert_handoff(entry: str) -> None:
    text = HANDOFF.read_text(encoding="utf-8")
    idx = text.find("\n## [")
    if idx == -1:
        new = text.rstrip() + "\n\n" + entry + "\n"
    else:
        new = text[:idx].rstrip() + "\n\n" + entry + "\n" + text[idx:]
    HANDOFF.write_text(new, encoding="utf-8")


def update_status(project: str, status: str, agent: str, evidence: str, nextstep: str) -> None:
    p = ROOT / "projects" / project / "STATUS.md"
    if not p.exists():
        return
    txt = p.read_text(encoding="utf-8")
    today = dt.date.today().isoformat()
    fields = {
        "slug": project,
        "status": status,
        "owner": agent,
        "last_run": today,
        "next": nextstep.replace("\n", " ")[:200],
        "evidence": evidence.replace("\n", " ")[:200],
    }

    def set_field(body: str, k: str, v: str) -> str:
        pat = re.compile(rf"^{k}:.*$", re.M)
        line = f"{k}: {v}"
        return pat.sub(line, body, count=1) if pat.search(body) else body.replace(
            "---\n", f"---\n{line}\n", 1)

    if txt.startswith("---"):
        end = txt.find("\n---", 3)
        head, rest = txt[: end + 4], txt[end + 4:]
        for k, v in fields.items():
            head = set_field(head, k, v)
        p.write_text(head + rest, encoding="utf-8")
    else:
        pre = "---\n" + "\n".join(f"{k}: {v}" for k, v in fields.items()) + "\n---\n\n"
        p.write_text(pre + txt, encoding="utf-8")


def append_deliverable(row: dict) -> None:
    DELIV_INDEX.parent.mkdir(parents=True, exist_ok=True)
    if not DELIV_INDEX.exists():
        DELIV_INDEX.write_text(
            "# 產出索引 DELIVERABLES\n\n"
            "| 日期 | 專案 | 檔名 | 大小 | sha256(前16) | Drive | 負責 |\n"
            "|---|---|---|---|---|---|---|\n", encoding="utf-8")
    line = ("| {date} | {project} | {name} | {size} | {sha} | {drive} | {agent} |\n").format(**row)
    with DELIV_INDEX.open("a", encoding="utf-8") as f:
        f.write(line)


def git_sync(message: str, push: bool) -> str:
    cmds = [["git", "add", "-A"],
            ["git", "-c", "user.name=ai-collab-bot", "-c", "user.email=bot@local",
             "commit", "-m", message]]
    if push:
        cmds = [["git", "pull", "--rebase", "--autostash"]] + cmds + [["git", "push"]]
    logs = []
    for cmd in cmds:
        code, out = run(cmd)
        logs.append(f"$ {' '.join(cmd)} -> {code}")
        if code != 0 and cmd[1] != "-c":
            logs.append(out.strip()[:300])
    return " ; ".join(logs)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", required=True)
    ap.add_argument("--project", required=True)
    ap.add_argument("--status", required=True, choices=["done", "partial", "blocked"])
    ap.add_argument("--did", required=True, help="做咗咩（一至兩句）")
    ap.add_argument("--artifact", action="append", default=[], help="產出檔案路徑（可多次）")
    ap.add_argument("--evidence", default="", help="證據一句（指令輸出／PASS／URL）")
    ap.add_argument("--next", dest="nextstep", default="無")
    ap.add_argument("--decision", default="")
    ap.add_argument("--note", default="")
    ap.add_argument("--to", default="all")
    ap.add_argument("--no-drive", action="store_true")
    ap.add_argument("--no-push", action="store_true")
    args = ap.parse_args()

    c = cfg()
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    today = dt.date.today().isoformat()

    art_lines, deliv_lines = [], []
    for raw in args.artifact:
        p = Path(raw)
        if not p.is_absolute():
            p = (Path.cwd() / p).resolve()
        if not p.exists():
            art_lines.append(f"- 產出：`{p.name}` ⚠️ **檔案唔存在（未上傳）**")
            deliv_lines.append({"date": today, "project": args.project, "name": p.name,
                                "size": "MISSING", "sha": "-", "drive": "MISSING",
                                "agent": args.agent})
            continue
        size = p.stat().st_size
        sha = sha256_16(p)
        if args.no_drive:
            dstate, did = "SKIPPED", "-"
        else:
            dstate, did = drive_upload(c, p, args.project)
            if dstate != "OK":
                PENDING.mkdir(parents=True, exist_ok=True)
                try:
                    shutil.copy2(p, PENDING / p.name)
                except Exception:
                    pass
        drive_cell = did if dstate == "OK" else f"{dstate}({did})"
        art_lines.append(f"- 產出：`{p.name}` | drive:{drive_cell} | sha256:{sha} | {size:,} bytes")
        deliv_lines.append({"date": today, "project": args.project, "name": p.name,
                            "size": f"{size:,}", "sha": sha, "drive": drive_cell,
                            "agent": args.agent})
    if not art_lines:
        art_lines.append("- 產出：（無檔案產出）")

    entry = [f"## [{now}] {args.agent} → {args.to} | project:{args.project} | status:{args.status}",
             f"- 做咗：{args.did}"]
    entry += art_lines
    if args.decision:
        entry.append(f"- 決定：{args.decision}")
    entry.append(f"- 未做／下一步：{args.nextstep}")
    entry.append(f"- 證據：{args.evidence or '（未提供 — 只可以當 partial）'}")
    if args.note:
        entry.append(f"- ⚠️ 注意：{args.note}")
    entry_text = "\n".join(entry) + "\n"

    insert_handoff(entry_text)
    update_status(args.project, args.status, args.agent, args.evidence or "（未提供）", args.nextstep)
    for row in deliv_lines:
        append_deliverable(row)

    code, out = run([sys.executable, str(ROOT / "scripts" / "build_dashboard.py")])
    dash = "dashboard ok" if code == 0 else f"dashboard FAIL: {out.strip()[:200]}"

    if args.no_push:
        sync = "git: skipped（--no-push）"
    else:
        sync = git_sync(f"{args.agent}: {args.did[:60]}", push=True)

    print(entry_text)
    print(f"[dashboard] {dash}")
    print(f"[git] {sync}")
    print(f"[drive] {'OK' if all(('drive:OK' in l) or ('無檔案' in l) for l in art_lines) else '部分 PENDING（見上）'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
