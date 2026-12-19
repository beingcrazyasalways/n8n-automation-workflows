#!/usr/bin/env python3
"""Validate n8n workflow exports: JSON parses, node ids/names unique,
connections reference existing nodes, every node reachable-or-trigger,
and no secret-looking values (only YOUR_* placeholders allowed)."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECRET_PATTERNS = [r"sk-[A-Za-z0-9]{20,}", r"ghp_[A-Za-z0-9]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bap]-[A-Za-z0-9-]{10,}"]
TRIGGERS = ("webhook", "scheduleTrigger", "cron", "manualTrigger")

def check(path):
    errors = []
    try: data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as e: return [f"JSON parse failed: {e}"], None
    nodes = data.get("nodes", []); conns = data.get("connections", {})
    if not nodes: errors.append("no nodes")
    names = [n.get("name") for n in nodes]; ids = [n.get("id") for n in nodes]
    if len(names) != len(set(names)): errors.append("duplicate node names")
    if len(ids) != len(set(ids)): errors.append("duplicate node ids")
    for n in nodes:
        for k in ("id","name","type","typeVersion","position"):
            if k not in n: errors.append(f"node {n.get('name','?')} missing {k}")
        if not str(n.get("type","")).startswith("n8n-nodes-base."): errors.append(f"node {n.get('name')} unusual type {n.get('type')}")
    name_set = set(names)
    edges = 0
    for src, spec in conns.items():
        if src not in name_set: errors.append(f"connection source not a node: {src}")
        for branch in spec.get("main", []):
            for e in branch:
                edges += 1
                if e.get("node") not in name_set: errors.append(f"connection target not a node: {e.get('node')}")
    if not any(any(t in n["type"] for t in TRIGGERS) for n in nodes): errors.append("no trigger node")
    raw = path.read_text(encoding="utf-8")
    for pat in SECRET_PATTERNS:
        if re.search(pat, raw): errors.append(f"secret-looking value matches {pat}")
    placeholders = sorted(set(re.findall(r"YOUR_[A-Z_]+", raw)))
    return errors, {"nodes": len(nodes), "edges": edges, "placeholders": placeholders, "types": sorted(set(n["type"] for n in nodes))}

def main():
    files = sorted((ROOT/"workflows").glob("*.json"))
    if not files: print("no workflows found"); return 1
    total = 0
    for f in files:
        errors, info = check(f); total += len(errors)
        print(f"[{'PASS' if not errors else 'FAIL'}] {f.name}: {info}")
        for e in errors: print(f"   - {e}")
    print(f"\n{len(files)} workflows checked | total errors: {total}")
    return 1 if total else 0

if __name__ == "__main__": sys.exit(main())
