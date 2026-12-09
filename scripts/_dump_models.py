# -*- coding: utf-8 -*-
"""导出商业模式页的公式与示例段落。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
lines = []
for f in sorted((ROOT / "data/models").glob("*.json")):
    for it in json.loads(f.read_text(encoding="utf-8"))["items"]:
        lines.append("=" * 60)
        lines.append(it["slug"] + " | " + it["title"])
        for sec in it["sections"]:
            if sec["h"] in ("收入公式与成本结构", "教学示例测算", "关键指标"):
                lines.append("-- " + sec["h"])
                lines.extend("   " + b for b in sec["body"])
(ROOT / "scripts" / "_models_dump.txt").write_text("\n".join(lines), encoding="utf-8")
print("ok")