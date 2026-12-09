# -*- coding: utf-8 -*-
"""导出商业模式页的来源与章节结构。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
out = []
for f in sorted((ROOT / "data" / "models").glob("*.json")):
    for it in json.loads(f.read_text(encoding="utf-8"))["items"]:
        out.append("=" * 60)
        out.append(it["slug"] + " | " + it["title"])
        out.append("sections: " + " / ".join(s["h"] for s in it["sections"]))
        for s in it["sources"]:
            out.append("  - %s | %s | %s | %s" % (s.get("title"), s.get("org"), s.get("published", s.get("year")), s.get("url")))
(ROOT / "scripts" / "_models_src.txt").write_text("\n".join(out), encoding="utf-8")
print("ok")