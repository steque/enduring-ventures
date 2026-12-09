# -*- coding: utf-8 -*-
"""为本轮新增的段落型章节插入空行分隔，避免多段合并成一大段。"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGETS = {
    "industries": lambda h: h.startswith("数据性质") or h.startswith("财务测算") or h.startswith("敏感性分析"),
    "projects": lambda h: h in ("收费方式与定价", "盈利模型：公式、计算与敏感性", "90 天验证计划"),
    "guides": lambda h: h == "关键公式与测算示例",
    "succession": lambda h: h == "制度设计与关键条款",
    "management": lambda h: h == "关键指标与测算示例",
    "models": lambda h: h == "盈亏平衡与敏感性",
}
BLOCK = re.compile(r"^(### |!! |> |\||[-*] |\d+\. )")


def is_para(line):
    return bool(line.strip()) and not BLOCK.match(line.strip())


changed = 0
for d, match in TARGETS.items():
    for f in sorted((ROOT / "data" / d).glob("*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        touched = False
        for it in data["items"]:
            for sec in it["sections"]:
                if not match(sec["h"]):
                    continue
                body = sec["body"]
                new = []
                for b in body:
                    if is_para(b) and new and is_para(new[-1]):
                        new.append("")
                        changed += 1
                    new.append(b)
                sec["body"] = new
                touched = True
        if touched:
            f.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("inserted blanks:", changed)