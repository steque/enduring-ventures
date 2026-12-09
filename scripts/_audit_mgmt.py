# -*- coding: utf-8 -*-
"""审计经营管理页面补写结果。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
out = []
for f in sorted((ROOT / "data" / "management").glob("*.json")):
    for it in json.loads(f.read_text(encoding="utf-8"))["items"]:
        hs = [s["h"] for s in it["sections"]]
        has = "关键指标与测算示例" in hs
        pub = [s.get("published", "") for s in it["sources"]]
        out.append("%-32s secs=%2d key=%s srcs=%d pub=%s" % (
            it["slug"], len(hs), "Y" if has else "N", len(it["sources"]), ",".join(pub)))
(ROOT / "scripts" / "_audit_mgmt.txt").write_text("\n".join(out), encoding="utf-8")
print("ok")