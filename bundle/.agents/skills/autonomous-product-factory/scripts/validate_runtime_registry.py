#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path

VALID_STATES = {
    "DECLARED","STARTING","READY","IN_USE","STOPPING","STOPPED",
    "FAILED_START","CRASHED","UNHEALTHY","ORPHANED"
}

def die(s): raise SystemExit("INVALID: " + s)

p = argparse.ArgumentParser()
p.add_argument("path")
a = p.parse_args()
d = json.loads(Path(a.path).read_text(encoding="utf-8-sig"))
services = d.get("services")
if not isinstance(services, list):
    die("services must be list")

ids=set()
active_ports={}
for s in services:
    for f in ["id","status","pid","cleanup_required","shareable","consumers"]:
        if f not in s: die(f"service missing {f}")
    if s["id"] in ids: die("duplicate id "+s["id"])
    ids.add(s["id"])
    if s["status"] not in VALID_STATES: die(f"{s['id']}: invalid state {s['status']}")
    if not isinstance(s["consumers"], list): die(f"{s['id']}: consumers must be list")
    port=s.get("port")
    if port is not None and s["status"] in {"STARTING","READY","IN_USE","UNHEALTHY"}:
        if port in active_ports:
            die(f"active port {port} claimed by both {active_ports[port]} and {s['id']}")
        active_ports[port]=s["id"]

print(f"VALID: {len(services)} services; active ports unique")
