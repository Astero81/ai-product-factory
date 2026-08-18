#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, os, shutil, subprocess
from pathlib import Path

PUBLIC_REGISTRY = "https://registry.npmjs.org/"

def run(cmd, cwd, env):
    print("+", " ".join(cmd))
    return subprocess.run(cmd, cwd=str(cwd), env=env)

p = argparse.ArgumentParser()
p.add_argument("--target", required=True)
p.add_argument("--skip", action="store_true")
a = p.parse_args()

target = Path(a.target).resolve()
if a.skip:
    print("Skipping Impeccable install.")
    raise SystemExit(0)

npm = shutil.which("npm")
if not npm:
    raise SystemExit("npm not found. Install Node/npm or use installer -SkipImpeccable.")

env = os.environ.copy()
env["npm_config_registry"] = PUBLIC_REGISTRY

existing = target / ".agents" / "skills" / "impeccable" / "SKILL.md"
action = "update" if existing.exists() else "install"

cmd = [
    npm, "exec", "--yes", "--registry", PUBLIC_REGISTRY,
    "--package=impeccable@latest", "--",
    "impeccable", action, "--providers=codex", "--scope=project"
]
r = run(cmd, target, env)
if r.returncode != 0 and action == "update":
    print("Update failed; trying install.")
    cmd[-3] = "install"
    r = run(cmd, target, env)
if r.returncode != 0:
    raise SystemExit("Impeccable install/update failed.")

skill = target / ".agents" / "skills" / "impeccable" / "SKILL.md"
hooks = target / ".codex" / "hooks.json"
if not skill.exists():
    raise SystemExit("Impeccable command returned success but SKILL.md is missing.")

state = {
    "source": "npm-public-registry",
    "package": "impeccable@latest",
    "provider": "codex",
    "scope": "project",
    "skill_found": str(skill),
    "hook_manifest_found": hooks.exists()
}
state_dir = target / ".product-factory"
state_dir.mkdir(parents=True, exist_ok=True)
(state_dir / "impeccable-install.json").write_text(json.dumps(state, indent=2)+"\n", encoding="utf-8")
print("Impeccable installed/refreshed.")
print("IMPORTANT: open Codex and run /hooks to approve the project Impeccable hook.")
