# -*- coding: utf-8 -*-
"""审查辅助：统计补丁覆盖与数据现状。"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

s = (ROOT / "scripts" / "_patch_proj1.py").read_text(encoding="utf-8")
print("proj1 patched slugs:", re.findall(r'patch\("([^"]+)"', s))

print()
print("=== sections of one project ===")
it = json.loads((ROOT / "data/projects/projects-1.json").read_text(encoding="utf-8"))["items"][0]
print(it["slug"])
for sec in it["sections"]:
    print(" -", sec["h"], len(sec["body"]))