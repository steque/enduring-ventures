# -*- coding: utf-8 -*-
"""统计各数据文件中空行分隔符的使用情况。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
out = []
for d in ("industries", "projects", "guides", "succession", "management", "models"):
    for f in sorted((ROOT / "data" / d).glob("*.json")):
        n_items = 0
        n_blank = 0
        for it in json.loads(f.read_text(encoding="utf-8"))["items"]:
            n_items += 1
            for s in it["sections"]:
                n_blank += sum(1 for b in s["body"] if not str(b).strip())
        out.append("%-12s %-22s items=%d blank=%d" % (d, f.name, n_items, n_blank))
(ROOT / "scripts" / "_blank_audit.txt").write_text("\n".join(out), encoding="utf-8")
print("ok")