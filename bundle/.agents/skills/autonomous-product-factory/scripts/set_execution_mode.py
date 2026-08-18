#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path

MODES = {"AUTONOMOUS", "GUIDED_FULL_INTERVIEW"}

p = argparse.ArgumentParser()
p.add_argument("initiative_json")
p.add_argument("--mode", required=True, choices=sorted(MODES))
p.add_argument("--owner", default="USER")
a = p.parse_args()

path = Path(a.initiative_json)
data = json.loads(path.read_text(encoding="utf-8"))
history = data.setdefault("execution_mode_history", [])
previous = data.get("execution_mode")
history.append({"from": previous, "to": a.mode, "owner": a.owner})
data["execution_mode"] = a.mode
path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"MODE SET: {a.mode}")
