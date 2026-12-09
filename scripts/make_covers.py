# -*- coding: utf-8 -*-
"""生成站内原创编辑式封面图（hero + 8 行业）。

流程：程序化绘制 SVG → 本地 Chrome/Edge 无头渲染 PNG → Pillow 转 JPG。
零外部版权素材。运行：python scripts/make_covers.py
"""
import shutil
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "images"
SRC = IMG / "src"
TMP = ROOT / "scripts" / ".cache" / "covers"
for d in (IMG, SRC, TMP):
    d.mkdir(parents=True, exist_ok=True)

NAVY = "#0b1d2e"
NAVY2 = "#16324a"
GOLD = "#a97f3c"
GOLD2 = "#c3a064"
CREAM = "#fbf8f2"
SAND = "#ece3d3"
LINE = "#d9d0c0"
MUTED = "#6b7a86"
GREEN = "#3d6b55"

SERIF = "Georgia, 'Songti SC', 'SimSun', 'Noto Serif SC', serif"
SANS = "'PingFang SC', 'Microsoft YaHei', 'Segoe UI', sans-serif"
CN = "'Songti SC', 'SimSun', 'Noto Serif SC', serif"


def svg(w, h, body, title):
    safe = escape(title)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
        'viewBox="0 0 %d %d" role="img" aria-label="%s">\n<title>%s</title>\n%s\n</svg>\n'
        % (w, h, w, h, safe, safe, body)
    )


def txt(x, y, s, size, fill, font=SANS, spacing=0, anchor="start", opacity=1, weight="400"):
    s = escape(str(s))
    sp = ' letter-spacing="%s"' % spacing if spacing else ""
    op = ' opacity="%s"' % opacity if opacity != 1 else ""
    return (
        '<text x="%s" y="%s" font-family="%s" font-size="%s" fill="%s" font-weight="%s" '
        'text-anchor="%s"%s%s>%s</text>' % (x, y, font, size, fill, weight, anchor, sp, op, s)
    )


def plate_frame(w, h):
    """奶油底 + 细网格 + 外框。"""
    parts = ['<rect width="%d" height="%d" fill="%s"/>' % (w, h, CREAM)]
    step = 48
    x = step
    while x < w:
        parts.append('<line x1="%d" y1="0" x2="%d" y2="%d" stroke="%s" stroke-width="1" opacity="0.35"/>' % (x, x, h, SAND))
        x += step
    y = step
    while y < h:
        parts.append('<line x1="0" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1" opacity="0.35"/>' % (y, w, y, SAND))
        y += step
    parts.append('<rect x="14" y="14" width="%d" height="%d" fill="none" stroke="%s" stroke-width="1"/>' % (w - 28, h - 28, LINE))
    return "".join(parts)


def navy_panel(w, h, width):
    parts = ['<rect x="0" y="0" width="%d" height="%d" fill="%s"/>' % (width, h, NAVY)]
    y = 48
    while y < h:
        parts.append('<line x1="0" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1" opacity="0.28"/>' % (y, width, y, NAVY2))
        y += 48
    parts.append('<line x1="%d" y1="0" x2="%d" y2="%d" stroke="%s" stroke-width="1.4"/>' % (width, width, h, GOLD))
    parts.append('<line x1="0" y1="14" x2="%d" y2="14" stroke="%s" stroke-width="1" opacity="0.5"/>' % (width, GOLD))
    return "".join(parts)


def plate(num, cn, en, keywords, motif):
    w, h = 1200, 750
    panel_w = 660
    b = [plate_frame(w, h), navy_panel(w, h, panel_w)]
    b.append(motif)
    # 左侧页脚
    b.append(txt(48, 690, "ENDURING VENTURES", 12, GOLD2, SANS, 3.2, opacity=0.85))
    b.append(txt(48, 712, "基业长青 · 产业研究", 11, "#8fa1ad", CN, 1.2))
    # 右侧编号与标题
    b.append(txt(708, 96, "INDUSTRY PLATE / 2026", 11.5, MUTED, SANS, 3.4))
    b.append('<line x1="708" y1="118" x2="1152" y2="118" stroke="%s" stroke-width="1"/>' % LINE)
    b.append(txt(700, 342, num, 230, SAND, SERIF, 0))
    b.append('<line x1="708" y1="386" x2="820" y2="386" stroke="%s" stroke-width="2"/>' % GOLD)
    b.append(txt(708, 448, cn, 46, NAVY, CN, 4))
    b.append(txt(710, 488, en, 13, MUTED, SANS, 4.2))
    # 关键词
    y = 556
    for k in keywords:
        b.append('<circle cx="714" cy="%d" r="3" fill="%s"/>' % (y - 4, GOLD))
        b.append(txt(732, y, k, 15, NAVY2, CN, 1))
        y += 34
    # 右下角说明
    b.append('<line x1="708" y1="668" x2="1152" y2="668" stroke="%s" stroke-width="1"/>' % LINE)
    b.append(txt(708, 700, "研究框架 · 非投资建议", 11, MUTED, CN, 1.4))
    b.append(txt(1152, 700, "EV", 11, GOLD, SERIF, 2, anchor="end"))
    return svg(w, h, "".join(b), "%s · %s" % (cn, en.title()))


# --------------------------------------------------------------------------
# 行业母题（左侧深蓝面板上的金色线稿）
# --------------------------------------------------------------------------
def motif_manufacturing():
    p = ['<g fill="none" stroke="%s" stroke-width="1.5" opacity="0.92">' % GOLD]
    p.append('<circle cx="320" cy="330" r="132" opacity="0.45"/>')
    p.append('<circle cx="320" cy="330" r="98"/>')
    p.append('<circle cx="320" cy="330" r="42"/>')
    import math
    for i in range(8):
        a = math.radians(i * 45)
        x1, y1 = 320 + 100 * math.cos(a), 330 + 100 * math.sin(a)
        x2, y2 = 320 + 118 * math.cos(a), 330 + 118 * math.sin(a)
        p.append('<line x1="%.0f" y1="%.0f" x2="%.0f" y2="%.0f"/>' % (x1, y1, x2, y2))
    p.append('<path d="M128 560 H236 L318 400 H440 V270"/>')
    p.append('<circle cx="318" cy="400" r="7" fill="%s" stroke="none"/>' % GOLD2)
    p.append('<circle cx="440" cy="270" r="7" fill="%s" stroke="none"/>' % GOLD2)
    p.append('</g>')
    p.append(txt(120, 152, "AUTOMATION / 01", 11, "#7e93a1", SANS, 3))
    return "".join(p)


def motif_ai():
    nodes = [(200, 300), (306, 234), (420, 292), (452, 420), (330, 470), (216, 424), (330, 352), (500, 220)]
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (6, 0), (6, 1), (6, 2), (6, 3), (6, 4), (6, 5), (2, 7), (7, 3)]
    p = ['<g stroke="%s" stroke-width="1.2" fill="none" opacity="0.75">' % GOLD]
    for a, b in edges:
        p.append('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (nodes[a][0], nodes[a][1], nodes[b][0], nodes[b][1]))
    p.append('</g>')
    p.append('<circle cx="330" cy="352" r="58" stroke="%s" stroke-width="1" fill="none" opacity="0.6"/>' % GOLD)
    p.append('<circle cx="330" cy="352" r="86" stroke="%s" stroke-width="1" fill="none" opacity="0.28"/>' % GOLD)
    for i, (x, y) in enumerate(nodes):
        r = 7 if i == 6 else 4.5
        p.append('<circle cx="%d" cy="%d" r="%s" fill="%s"/>' % (x, y, r, GOLD2 if i == 6 else CREAM))
    p.append(txt(120, 152, "INTELLIGENCE / 02", 11, "#7e93a1", SANS, 3))
    return "".join(p)


def motif_elderly():
    p = ['<g fill="none" stroke="%s" stroke-width="1.5" opacity="0.9">' % GOLD]
    for i, r in enumerate((150, 118, 86)):
        p.append('<path d="M%d 520 A%d %d 0 0 1 %d 520" opacity="%s"/>' % (320 - r, r, r, 320 + r, 0.9 - i * 0.18))
    p.append('<circle cx="320" cy="330" r="30"/>')
    p.append('<path d="M320 360 V470"/>')
    p.append('<path d="M260 430 H380"/>')
    p.append('</g>')
    p.append('<circle cx="320" cy="330" r="9" fill="%s"/>' % GOLD2)
    p.append(txt(120, 152, "CARE / 03", 11, "#7e93a1", SANS, 3))
    return "".join(p)


def motif_agriculture():
    p = ['<g fill="none" stroke="%s" stroke-width="1.4" opacity="0.9">' % GOLD]
    p.append('<circle cx="430" cy="252" r="46" opacity="0.85"/>')
    p.append('<path d="M120 490 H540"/>')
    for i in range(5):
        y = 512 + i * 26
        p.append('<path d="M%d %d C %d %d, %d %d, %d %d" opacity="%s"/>' % (150 - i * 10, y, 260, y - 40, 400, y - 40, 540 + i * 8, y, 0.65 - i * 0.09))
    for x in (190, 290, 390):
        p.append('<path d="M%d 486 V376"/>' % x)
        p.append('<path d="M%d 420 C %d 404, %d 404, %d 392" />' % (x, x - 16, x - 26, x - 30))
        p.append('<path d="M%d 440 C %d 424, %d 424, %d 412" />' % (x, x + 16, x + 26, x + 30))
    p.append('</g>')
    p.append(txt(120, 152, "AGRICULTURE / 04", 11, "#7e93a1", SANS, 3))
    return "".join(p)


def motif_food():
    p = ['<g fill="none" stroke="%s" stroke-width="1.4" opacity="0.9">' % GOLD]
    p.append('<rect x="168" y="250" width="210" height="130" rx="8" transform="rotate(-6 273 315)"/>')
    p.append('<rect x="204" y="318" width="210" height="130" rx="8"/>')
    p.append('<rect x="252" y="392" width="210" height="130" rx="8" transform="rotate(4 357 457)"/>')
    for i in range(3):
        p.append('<line x1="232" y1="%d" x2="366" y2="%d" opacity="0.55"/>' % (350 + i * 22, 350 + i * 22))
    p.append('<circle cx="452" cy="300" r="52"/>')
    p.append('<circle cx="452" cy="300" r="36" opacity="0.6"/>')
    p.append('<path d="M452 274 L452 326 M426 300 L478 300" opacity="0.8"/>')
    p.append('</g>')
    p.append(txt(120, 152, "FOOD / 05", 11, "#7e93a1", SANS, 3))
    return "".join(p)


def motif_energy():
    p = ['<g fill="none" stroke="%s" stroke-width="1.4" opacity="0.9">' % GOLD]
    p.append('<circle cx="250" cy="250" r="42"/>')
    import math
    for i in range(8):
        a = math.radians(i * 45)
        p.append('<line x1="%.0f" y1="%.0f" x2="%.0f" y2="%.0f" opacity="0.7"/>' % (
            250 + 54 * math.cos(a), 250 + 54 * math.sin(a), 250 + 70 * math.cos(a), 250 + 70 * math.sin(a)))
    for i in range(3):
        x = 210 + i * 96
        p.append('<path d="M%d 420 L%d 356 L%d 400 L%d 464 Z" opacity="%s"/>' % (x, x + 34, x + 130, x + 96, 0.9 - i * 0.12))
        p.append('<line x1="%d" y1="392" x2="%d" y2="432" opacity="0.5"/>' % (x + 22, x + 118))
    p.append('<path d="M420 470 L470 470 L446 508 L478 508 L414 566 L430 518 L400 518 Z" stroke-width="1.2"/>')
    p.append('</g>')
    p.append(txt(120, 152, "ENERGY / 06", 11, "#7e93a1", SANS, 3))
    return "".join(p)


def motif_supply():
    p = ['<g fill="none" stroke="%s" stroke-width="1.4" opacity="0.9">' % GOLD]

    def cube(x, y, s):
        return ('<path d="M%d %d L%d %d L%d %d L%d %d Z"/>' % (x, y, x + s, y - s * 0.5, x + s * 2, y, x + s, y + s * 0.5)
                + '<path d="M%d %d V%d L%d %d V%d Z"/>' % (x, y, y + s * 0.9, x + s, y + s * 0.5, y + s * 0.4)
                + '<path d="M%d %d V%d L%d %d V%d Z"/>' % (x + s * 2, y, y + s * 0.9, x + s, y + s * 0.5, y + s * 0.4))

    p.append(cube(150, 400, 78))
    p.append(cube(300, 330, 78))
    p.append(cube(450, 400, 78))
    p.append('<path d="M120 560 C 240 590, 360 540, 520 556" stroke-dasharray="5 6" opacity="0.7"/>')
    p.append('<circle cx="300" cy="542" r="6"/>')
    p.append('<circle cx="520" cy="556" r="6"/>')
    p.append('</g>')
    p.append(txt(120, 152, "LOGISTICS / 07", 11, "#7e93a1", SANS, 3))
    return "".join(p)


def motif_education():
    p = ['<g fill="none" stroke="%s" stroke-width="1.4" opacity="0.9">' % GOLD]
    heights = (46, 84, 122, 160)
    x = 170
    for h in heights:
        p.append('<rect x="%d" y="%d" width="76" height="%d"/>' % (x, 520 - h, h))
        x += 88
    p.append('<path d="M330 236 C 380 208, 430 208, 480 236"/>')
    p.append('<path d="M330 236 C 280 208, 230 208, 180 236"/>')
    p.append('<path d="M330 236 V300" opacity="0.7"/>')
    p.append('<path d="M180 236 C 220 268, 290 268, 330 250 C 370 268, 440 268, 480 236" opacity="0.6"/>')
    p.append('<circle cx="330" cy="180" r="26" opacity="0.8"/>')
    p.append('</g>')
    p.append(txt(120, 152, "EDUCATION / 08", 11, "#7e93a1", SANS, 3))
    return "".join(p)


def cover_hero():
    w, h = 1024, 1280
    b = ['<rect width="%d" height="%d" fill="%s"/>' % (w, h, NAVY)]
    x = 64
    while x < w:
        b.append('<line x1="%d" y1="0" x2="%d" y2="%d" stroke="%s" stroke-width="1" opacity="0.22"/>' % (x, x, h, NAVY2))
        x += 64
    y = 64
    while y < h:
        b.append('<line x1="0" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1" opacity="0.16"/>' % (y, w, y, NAVY2))
        y += 96
    # 30 年轮廓数字
    b.append('<text x="980" y="470" font-family="%s" font-size="400" fill="none" stroke="%s" '
             'stroke-width="1.4" text-anchor="end" opacity="0.28">30</text>' % (SERIF, CREAM))
    # 上升弧线（时间 / 复利）
    b.append('<path d="M-40 1130 C 260 980, 520 900, 1064 760" fill="none" stroke="%s" stroke-width="1.6" opacity="0.9"/>' % GOLD)
    b.append('<path d="M-40 1180 C 300 1050, 640 980, 1064 880" fill="none" stroke="%s" stroke-width="1" opacity="0.4"/>' % GOLD)
    b.append('<circle cx="836" cy="856" r="5" fill="%s"/>' % GOLD2)
    b.append('<circle cx="520" cy="982" r="4" fill="%s" opacity="0.8"/>' % GOLD2)
    # 地平线
    b.append('<line x1="0" y1="1120" x2="%d" y2="1120" stroke="%s" stroke-width="1" opacity="0.7"/>' % (w, GOLD))
    # 顶部标识
    b.append('<path d="M72 96 L92 60 L112 96" fill="none" stroke="%s" stroke-width="2"/>' % GOLD)
    b.append('<line x1="82" y1="88" x2="102" y2="88" stroke="%s" stroke-width="1.4"/>' % GOLD)
    b.append(txt(132, 78, "ENDURING VENTURES", 14, CREAM, SANS, 4.6))
    b.append(txt(132, 100, "基业长青 · 创业与传承研究院", 12, "#9fb0bd", CN, 2))
    b.append('<line x1="72" y1="132" x2="420" y2="132" stroke="%s" stroke-width="1" opacity="0.4"/>' % GOLD)
    # 竖排主题词
    b.append('<g transform="translate(944 210) rotate(90)">')
    b.append(txt(0, 0, "寻找值得经营三十年的事业", 16, "#b9c4cc", CN, 6, opacity=0.9))
    b.append('</g>')
    # 底部细线（为页脚说明留白）
    b.append('<line x1="72" y1="1176" x2="952" y2="1176" stroke="%s" stroke-width="1" opacity="0.35"/>' % GOLD)
    return svg(w, h, "".join(b), "产业现场 · 长期主义")


COVERS = {
    "hero-industry": (cover_hero, 1024, 1280),
    "industry-manufacturing": (lambda: plate("01", "智能制造", "INTELLIGENT MANUFACTURING",
                                             ["设备升级与产线自动化", "客户预算来自效率与良率", "壁垒在工艺知识与交付记录"],
                                             motif_manufacturing()), 1200, 750),
    "industry-ai": (lambda: plate("02", "AI 与企业服务", "AI & ENTERPRISE SERVICES",
                                  ["从工具采购到流程重构", "按效果付费正在成为主流", "数据与场景决定竞争位置"],
                                  motif_ai()), 1200, 750),
    "industry-elderly": (lambda: plate("03", "银发经济", "AGEING & CARE",
                                       ["需求确定但支付结构复杂", "服务半径决定经营半径", "口碑与人员稳定是核心资产"],
                                       motif_elderly()), 1200, 750),
    "industry-agriculture": (lambda: plate("04", "现代农业", "MODERN AGRICULTURE",
                                           ["从种养到加工与品牌", "周期长、现金流前置", "技术与订单同样重要"],
                                           motif_agriculture()), 1200, 750),
    "industry-food": (lambda: plate("05", "健康食品", "HEALTH FOOD",
                                    ["复购来自稳定品质", "渠道费用与账期是隐形门槛", "配方与供应链构成壁垒"],
                                    motif_food()), 1200, 750),
    "industry-energy": (lambda: plate("06", "新能源与节能", "ENERGY & EFFICIENCY",
                                      ["政策与电价共同决定回报", "项目制现金流依赖并网", "运维能力带来长期收入"],
                                      motif_energy()), 1200, 750),
    "industry-supply-chain": (lambda: plate("07", "供应链与物流", "SUPPLY CHAIN & LOGISTICS",
                                            ["效率来自网络密度", "账期管理决定生死", "数字化是基础而非卖点"],
                                            motif_supply()), 1200, 750),
    "industry-education": (lambda: plate("08", "职业教育", "VOCATIONAL EDUCATION",
                                         ["就业结果决定招生", "师资与课程需要持续迭代", "合规与资质是前提"],
                                         motif_education()), 1200, 750),
}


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
    exe = shutil.which("chrome") or shutil.which("msedge") or shutil.which("chromium")
    if exe:
        return exe
    return None


def render(browser, svg_path, png_path, w, h):
    profile = TMP / "profile"
    cmd = [
        browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--force-device-scale-factor=1", "--no-first-run", "--disable-extensions",
        "--user-data-dir=%s" % profile,
        "--window-size=%d,%d" % (w, h),
        "--screenshot=%s" % png_path,
        svg_path.resolve().as_uri(),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)


def main():
    browser = find_browser()
    if not browser:
        sys.exit("未找到 Chrome/Edge，无法渲染封面。请安装浏览器后重试。")
    for name, (fn, w, h) in COVERS.items():
        content = fn()
        svg_path = SRC / (name + ".svg")
        svg_path.write_text(content, encoding="utf-8")
        png_path = TMP / (name + ".png")
        render(browser, svg_path, png_path, w, h)
        im = Image.open(png_path).convert("RGB")
        if im.size != (w, h):
            im = im.resize((w, h), Image.LANCZOS)
        im.save(IMG / (name + ".jpg"), "JPEG", quality=88, optimize=True, progressive=True)
        print("cover:", name, im.size)
    print("done:", len(COVERS), "covers")


if __name__ == "__main__":
    main()