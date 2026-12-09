# -*- coding: utf-8 -*-
"""用本地 Chrome 无头模式截取站点真实运行截图，输出到 docs/screenshots/。

前置：先在仓库根目录启动 `python -m http.server 8800`。
运行：python scripts/make_screenshots.py

说明：Chrome 无头窗口最小宽度为 500px，手机视图通过 iframe（390px 宽）模拟，
截图后按 iframe 区域裁剪，确保媒体查询按真实移动宽度计算。
"""
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
CACHE = ROOT / "scripts" / ".cache"
CACHE.mkdir(parents=True, exist_ok=True)
BASE = "http://localhost:8800"

# (文件名, 路径, 宽, 高, 是否手机 iframe)
SHOTS = [
    ("home-desktop.png", "/index.html", 1440, 2200, False),
    ("home-mobile.png", "/index.html", 390, 1500, True),
    ("industries-index.png", "/industries/index.html", 1440, 2000, False),
    ("industry-elderly.png", "/industries/elderly-care.html", 1440, 1800, False),
    ("projects-index.png", "/projects/index.html", 1440, 1900, False),
    ("guides-index.png", "/guides/index.html", 1440, 1700, False),
    ("tool-break-even.png", "/tools/break-even.html", 1440, 1200, False),
    ("succession-index.png", "/succession/index.html", 1440, 1900, False),
]


def find_browser():
    for p in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
    ):
        if Path(p).exists():
            return p
    return None


def render(browser, url, w, h, out):
    cmd = [
        browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--force-device-scale-factor=1", "--no-first-run", "--disable-extensions",
        "--incognito",
        "--user-data-dir=%s" % (CACHE / ("shots-%d" % os.getpid())),
        "--virtual-time-budget=5000",
        "--window-size=%d,%d" % (w, h),
        "--screenshot=%s" % out,
        url,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)


def main():
    browser = find_browser()
    if not browser:
        sys.exit("未找到 Chrome/Edge。")
    for name, path, w, h, mobile in SHOTS:
        out = OUT / name
        if mobile:
            outer_w = w + 320
            frame = CACHE / ("frame-%d-%d.html" % (os.getpid(), w))
            frame.write_text(
                '<!doctype html><meta charset="utf-8">'
                '<style>html,body{margin:0;padding:0;background:#fff}'
                'iframe{display:block;border:0;width:%dpx;height:%dpx}</style>'
                '<iframe src="%s%s" scrolling="no"></iframe>' % (w, h, BASE, path),
                encoding="utf-8",
            )
            raw = CACHE / (name + ".raw.png")
            render(browser, frame.resolve().as_uri(), outer_w, h, raw)
            im = Image.open(raw).convert("RGB").crop((0, 0, w, h))
            im.save(out, "PNG", optimize=True)
        else:
            render(browser, BASE + path, w, h, out)
        print("shot:", name)
    print("done:", len(SHOTS), "screenshots ->", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()