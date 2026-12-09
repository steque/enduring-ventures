# -*- coding: utf-8 -*-
"""列出各类内容的章节标题。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
out = []
for d in ("industries", "projects", "guides", "succession", "management", "models"):
    out.append("== " + d)
    seen = {}
    for f in sorted((ROOT / "data" / d).glob("*.json")):
        for it in json.loads(f.read_text(encoding="utf-8"))["items"]:
            for s in it["sections"]:
                seen[s["h"]] = seen.get(s["h"], 0) + 1
    for h, c in seen.items():
        out.append("  %2d  %s" % (c, h))
(ROOT / "scripts" / "_heads.txt").write_text("\n".join(out), encoding="utf-8")
print("ok")