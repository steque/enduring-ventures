# -*- coding: utf-8 -*-
"""导出两篇指南全文用于质量判断。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
items = json.loads((ROOT / "data/guides/guides-1.json").read_text(encoding="utf-8"))["items"]
lines = []
for it in items[:2]:
    lines.append("=" * 60)
    lines.append(it["slug"] + " | " + it["title"])
    for sec in it["sections"]:
        lines.append("-- " + sec["h"])
        lines.extend("   " + b for b in sec["body"])
    lines.append("sources: " + json.dumps(it.get("sources", []), ensure_ascii=False))
(ROOT / "scripts" / "_guide_sample.txt").write_text("\n".join(lines), encoding="utf-8")
print("ok")