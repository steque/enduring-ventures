# -*- coding: utf-8 -*-
"""导出单个项目 JSON 以检查正文格式。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
it = json.loads((ROOT / "data/projects/projects-1.json").read_text(encoding="utf-8"))["items"][0]
(ROOT / "scripts" / "_one.json").write_text(
    json.dumps(it, ensure_ascii=False, indent=2), encoding="utf-8")
print("ok")