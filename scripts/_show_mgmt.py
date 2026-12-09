# -*- coding: utf-8 -*-
"""导出经营管理与商业模式样本文本。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
lines = []
for slug in ["finance-control", "performance-system"]:
    for f in sorted((ROOT / "data/management").glob("*.json")):
        for it in json.loads(f.read_text(encoding="utf-8"))["items"]:
            if it["slug"] != slug:
                continue
            lines.append("=" * 60)
            lines.append(it["slug"] + " | " + it["title"])
            for sec in it["sections"]:
                lines.append("-- " + sec["h"])
                lines.extend("   " + b for b in sec["body"])
for slug in ["saas", "membership"]:
    for f in sorted((ROOT / "data/models").glob("*.json")):
        for it in json.loads(f.read_text(encoding="utf-8"))["items"]:
            if it["slug"] != slug:
                continue
            lines.append("=" * 60)
            lines.append(it["slug"] + " | " + it["title"])
            for sec in it["sections"]:
                lines.append("-- " + sec["h"])
                lines.extend("   " + b for b in sec["body"])
(ROOT / "scripts" / "_mgmt_sample.txt").write_text("\n".join(lines), encoding="utf-8")
print("ok")