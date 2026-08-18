#!/usr/bin/env python3
import argparse, json, re
from pathlib import Path
p=argparse.ArgumentParser(); p.add_argument("project",nargs="?",default="."); a=p.parse_args()
root=Path(a.project).resolve()
skill=root/".agents"/"skills"/"impeccable"/"SKILL.md"
hooks=root/".codex"/"hooks.json"
if not skill.exists(): raise SystemExit("MISSING: .agents/skills/impeccable/SKILL.md")
text=skill.read_text(encoding="utf-8",errors="replace")
m=re.search(r"(?m)^version:\s*([^\s]+)",text)
print("FOUND:",skill)
print("SKILL VERSION:",m.group(1) if m else "unknown")
print("HOOK MANIFEST:", "FOUND" if hooks.exists() else "MISSING")
if not hooks.exists():
    print("WARNING: reinstall/update Impeccable with hooks enabled.")
print("IMPORTANT: in Codex run /hooks and approve the Impeccable project hook after install/update.")
print("IMPECCABLE INTEGRATION READY")
