# -*- coding: utf-8 -*-
"""导出指南/传承/管理/模式的章节结构。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
lines = []
for d in ["guides", "succession", "management", "models"]:
    lines.append("#" * 30 + " " + d)
    for f in sorted((ROOT / "data" / d).glob("*.json")):
        for it in json.loads(f.read_text(encoding="utf-8"))["items"]:
            lines.append("=" * 60)
            lines.append("%s | %s | %s" % (it["slug"], it["title"], it.get("kicker", "")))
            lines.append("summary: " + it.get("summary", ""))
            for sec in it["sections"]:
                lines.append("  -- " + sec["h"] + " (%d)" % len(sec["body"]))
            lines.append("  sources: " + " | ".join(s["title"] for s in it.get("sources", [])))
(ROOT / "scripts" / "_struct.txt").write_text("\n".join(lines), encoding="utf-8")
print("done")