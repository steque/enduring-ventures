# -*- coding: utf-8 -*-
"""检查项目补丁落地情况。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
out = []
for f in sorted((ROOT / "data" / "projects").glob("*.json")):
    for it in json.loads(f.read_text(encoding="utf-8"))["items"]:
        hs = [s["h"] for s in it["sections"]]
        out.append("%-28s secs=%d pricing=%s d90=%s sens=%s src=%d" % (
            it["slug"], len(hs),
            any("收费方式" in h for h in hs),
            any("90 天验证" in h for h in hs),
            any("敏感性" in h for h in hs),
            len(it.get("sources", []))))
(ROOT / "scripts" / "_audit_out.txt").write_text("\n".join(out), encoding="utf-8")
print("\n".join(out))