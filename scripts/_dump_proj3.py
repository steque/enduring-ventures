# -*- coding: utf-8 -*-
"""导出剩余项目正文，供撰写补丁参考。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUGS = ["agri-processing", "local-food-brand", "cold-chain", "industrial-energy-saving",
         "storage-om", "industrial-parts-supply", "vocational-training", "enterprise-digital-training"]
lines = []
for f in sorted((ROOT / "data" / "projects").glob("*.json")):
    for it in json.loads(f.read_text(encoding="utf-8"))["items"]:
        if it["slug"] not in SLUGS:
            continue
        lines.append("=" * 70)
        lines.append("%s | %s | capital=%s | stage=%s | cashflow=%s" % (
            it["slug"], it["title"], it["capital"], it["stage"], it["cashflow"]))
        lines.append("summary: " + it["summary"])
        for fa in it.get("facts", []):
            lines.append("fact: %s = %s" % (fa["k"], fa["v"]))
        for sec in it["sections"]:
            lines.append("-- " + sec["h"])
            lines.extend("   " + b for b in sec["body"])
        lines.append("sources: " + "; ".join(s["title"] for s in it.get("sources", [])))
(ROOT / "scripts" / "_proj2_dump.txt").write_text("\n".join(lines), encoding="utf-8")
print("done", len(lines))