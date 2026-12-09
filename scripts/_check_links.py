# -*- coding: utf-8 -*-
"""检查全站内部链接与锚点。"""
import re
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
pages = [p for p in ROOT.rglob("*.html")
         if not ({"node_modules", "scripts", "src", "docs"} & set(p.parts))]
ids = {}
for p in pages:
    txt = p.read_text(encoding="utf-8", errors="ignore")
    ids[p.resolve()] = set(re.findall(r'\bid="([^"]+)"', txt))

bad = []
total = 0
for p in pages:
    txt = p.read_text(encoding="utf-8", errors="ignore")
    for m in re.finditer(r'href="([^"]+)"', txt):
        href = m.group(1).strip()
        if href.startswith(("http://", "https://", "mailto:", "tel:", "javascript:", "#!", "data:")):
            continue
        if href.startswith("#"):
            total += 1
            frag = unquote(href[1:])
            if frag and frag not in ids[p.resolve()]:
                bad.append("%s -> %s" % (p.relative_to(ROOT), href))
            continue
        total += 1
        path_part, _, frag = href.partition("#")
        path_part = unquote(path_part.split("?")[0])
        if not path_part:
            continue
        if path_part.startswith("/"):
            target = (ROOT / path_part.lstrip("/")).resolve()
        else:
            target = (p.parent / path_part).resolve()
        if target.is_dir():
            target = target / "index.html"
        if not target.exists():
            bad.append("%s -> %s (missing file)" % (p.relative_to(ROOT), href))
            continue
        if frag and target.suffix == ".html":
            tset = ids.get(target)
            if tset is None:
                tset = set(re.findall(r'\bid="([^"]+)"', target.read_text(encoding="utf-8", errors="ignore")))
                ids[target] = tset
            frag = unquote(frag)
            if frag not in tset:
                bad.append("%s -> %s (missing anchor)" % (p.relative_to(ROOT), href))

out = ["pages=%d links=%d broken=%d" % (len(pages), total, len(bad))]
out.extend(bad[:80])
(ROOT / "scripts" / "_links.txt").write_text("\n".join(out), encoding="utf-8")
print("done", len(bad))