# -*- coding: utf-8 -*-
"""截取文章内指定章节的移动端截图，用于检查表格与公式在窄屏下的显示。

做法：在同源 iframe（390px 宽）中加载页面，脚本滚动到目标锚点后再截图。
运行：python scripts/make_section_shots.py  （脚本自带临时 HTTP 服务，无需另开）
"""
import functools
import http.server
import os
import subprocess
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "screenshots"
CACHE = ROOT / "scripts" / ".cache"
CACHE.mkdir(parents=True, exist_ok=True)
PORT = 8801
BASE = "http://127.0.0.1:%d" % PORT

# (文件名, 路径, 锚点, 宽, 高)
SHOTS = [
    ("industry-elderly-mobile.png", "/industries/elderly-care.html", "s15", 390, 1300),
    ("model-saas-mobile.png", "/business-models/saas.html", "s4", 390, 1300),
    ("project-agri-mobile.png", "/projects/agri-processing.html", "s9", 390, 1300),
    ("management-finance-mobile.png", "/management/finance-control.html", "s4", 390, 1300),
    ("guide-cashflow-mobile.png", "/guides/cashflow-management.html", "s4", 390, 1300),
    ("succession-equity-mobile.png", "/succession/equity-control.html", "s4", 390, 1300),
]

WRAP = """<!doctype html><meta charset="utf-8">
<style>html,body{margin:0;background:#fff}iframe{display:block;border:0;width:390px;height:1300px}</style>
<iframe id="f" src="%s"></iframe>
<script>
function go() {
  var f = document.getElementById("f"), w = f.contentWindow, d = f.contentDocument;
  var el = d.getElementById("%s");
  if (!el) return;
  d.documentElement.style.scrollBehavior = "auto";
  var y = el.getBoundingClientRect().top + (w.scrollY || 0) - 16;
  w.scrollTo({top: y, left: 0, behavior: "instant"});
}
var f = document.getElementById("f");
f.addEventListener("load", go);
setTimeout(go, 600);
setTimeout(go, 1500);
</script>"""


def find_browser():
    for p in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/usr/bin/google-chrome",
    ):
        if Path(p).exists():
            return p
    return None


def main():
    browser = find_browser()
    if not browser:
        sys.exit("未找到 Chrome/Edge。")
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    for name, path, anchor, w, h in SHOTS:
        key = path.strip("/").replace("/", "-").replace(".html", "") + "-" + anchor
        wrap = CACHE / ("wrap-%s.html" % key)
        wrap.write_text(WRAP % (path + "?v=" + anchor, anchor), encoding="utf-8")
        url = BASE + "/scripts/.cache/" + wrap.name
        cmd = [
            browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--force-device-scale-factor=1", "--no-first-run", "--disable-extensions",
            "--incognito", "--user-data-dir=%s" % (CACHE / ("m-%d" % os.getpid())),
            "--virtual-time-budget=6000", "--window-size=%d,%d" % (w + 40, h),
            "--screenshot=%s" % (OUT / name), url,
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
        print("shot:", name)
    httpd.shutdown()
    print("done:", len(SHOTS), "section screenshots ->", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()