#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Enduring Ventures · 基业长青
静态站点生成器（零第三方依赖）

用法：
    python scripts/build.py          # 生成全部页面、搜索索引、sitemap
    python scripts/build.py --check  # 生成后检查站内链接与锚点

说明：
    - 内容源文件位于 data/*.json，页面由本脚本生成并提交到仓库。
    - 生成结果为纯静态 HTML，部署时无需 Node / Python 构建。
"""

import json
import re
import html
import sys
from pathlib import Path
from datetime import datetime

# Windows 控制台默认编码可能不是 UTF-8，避免输出中文时崩溃
try:
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetConsoleOutputCP(65001)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SRC = ROOT / "src"

SITE_NAME = "基业长青 · 创业与传承研究院"
SITE_EN = "Enduring Ventures"
SLOGAN = "Build Businesses. Create Legacies."
SITE_BASE = "https://yuxinrun.github.io/enduring-ventures/"
SITE_DESC = "深度研究中国创业机会、企业经营实操与家族企业代际传承，为长期主义者提供可验证、可执行的商业研究。"
UPDATED = "2026-12-09"
UPDATED_LABEL = "2026.12.09"
YEAR = "2026"

KIND_LABEL = {
    "industry": "行业研究",
    "project": "细分项目",
    "guide": "实操指南",
    "model": "商业模式",
    "management": "经营管理",
    "succession": "传承研究",
    "tool": "创业工具",
    "page": "站点页面",
}
KIND_DIR = {
    "industry": "industries",
    "project": "projects",
    "guide": "guides",
    "model": "business-models",
    "management": "management",
    "succession": "succession",
}
KIND_INDEX = {
    "industry": "industries/index.html",
    "project": "projects/index.html",
    "guide": "guides/index.html",
    "model": "business-models/index.html",
    "management": "management/index.html",
    "succession": "succession/index.html",
}

NAV = [
    ("行业研究", "industries/index.html", "industries", True),
    ("项目库", "projects/index.html", "projects", False),
    ("实操指南", "guides/index.html", "guides", False),
    ("商业模式", "business-models/index.html", "models", False),
    ("经营管理", "management/index.html", "management", False),
    ("传承研究", "succession/index.html", "succession", False),
    ("关于", "about.html", "about", False),
]

TOOLS = [
    {
        "slug": "project-score",
        "title": "创业项目综合评分器",
        "short": "从八个维度为创业想法打分，得到结构化评分与短板提示。",
        "tag": "T-01",
        "icon": "compass",
    },
    {
        "slug": "startup-budget",
        "title": "创业启动资金计算器",
        "short": "拆解启动支出与流动资金，估算真实所需的启动资金。",
        "tag": "T-02",
        "icon": "wallet",
    },
    {
        "slug": "break-even",
        "title": "盈亏平衡计算器",
        "short": "根据固定成本、售价与单位变动成本计算保本销量。",
        "tag": "T-03",
        "icon": "scale",
    },
    {
        "slug": "profit-calculator",
        "title": "企业利润测算器",
        "short": "输入月度经营数据，测算毛利、营业利润与利润率。",
        "tag": "T-04",
        "icon": "chart",
    },
    {
        "slug": "feasibility-checklist",
        "title": "创业可行性检查清单",
        "short": "八类共三十项关键验证事项，生成可保存的进度报告。",
        "tag": "T-05",
        "icon": "check",
    },
    {
        "slug": "business-canvas",
        "title": "商业模式画布",
        "short": "九宫格梳理客户、价值、收入与成本，支持本地保存与打印。",
        "tag": "T-06",
        "icon": "grid",
    },
]

POLICIES = [
    ("国家统计局", "统计数据与统计公报发布页", "用于人口、就业、消费、投资等宏观数据", "https://www.stats.gov.cn/sj/", "持续更新"),
    ("国务院", "国务院政策文件库", "用于查询现行有效的国务院及部门政策原文", "https://www.gov.cn/zhengce/zhengcewenjianku/", "持续更新"),
    ("工业和信息化部", "政策文件与政策解读", "制造业、中小企业、数字化与专精特新政策", "https://www.miit.gov.cn/zwgk/zcwj/", "持续更新"),
    ("民政部", "养老服务与老龄工作政策", "养老机构、居家社区养老、适老化改造相关政策", "https://www.mca.gov.cn/", "持续更新"),
    ("人力资源社会保障部", "职业技能培训与就业政策", "职业培训、技能人才评价、就业扶持政策", "https://www.mohrss.gov.cn/", "持续更新"),
    ("国家法律法规数据库", "法律、行政法规、地方性法规原文", "公司法、劳动合同法、民法典等法律文本", "https://flk.npc.gov.cn/", "持续更新"),
    ("国家市场监督管理总局", "经营主体登记与合规监管", "企业登记、年报、食品安全、价格与广告监管", "https://www.samr.gov.cn/", "持续更新"),
    ("国家能源局", "能源政策与规划", "新能源、储能、电力市场相关政策与规划", "https://www.nea.gov.cn/", "持续更新"),
]


# ---------------------------------------------------------------------------
# 基础工具
# ---------------------------------------------------------------------------
def esc(text):
    return html.escape(str(text), quote=True)


def load_data(name):
    path = DATA / name
    if not path.exists():
        alt = DATA / Path(name).stem
        if alt.is_dir():
            path = alt
    if path.is_dir():
        items = []
        for f in sorted(path.glob("*.json")):
            with f.open("r", encoding="utf-8") as fh:
                items.extend(json.load(fh).get("items", []))
        return items
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        payload = json.load(f)
    return payload.get("items", [])


def body_text(section):
    body = section.get("body", "")
    if isinstance(body, list):
        return "\n".join(body)
    return body


def cjk_count(text):
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def plain_text(markdown):
    text = re.sub(r"[#>*`|!\-]", " ", markdown or "")
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def reading_minutes(item):
    raw = " ".join([body_text(s) for s in item.get("sections", [])])
    raw += " ".join(item.get("takeaways", []))
    n = cjk_count(raw)
    return max(4, round(n / 380))


def inline(text):
    text = html.escape(str(text), quote=False)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+|[^)\s]+)\)",
        lambda m: '<a href="%s"%s>%s</a>'
        % (
            m.group(2),
            ' target="_blank" rel="noopener noreferrer"' if m.group(2).startswith("http") else "",
            m.group(1),
        ),
        text,
    )
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    return text


TABLE_SEP = re.compile(r"^\|[\s:|-]+\|$")


def md(src):
    """极简 Markdown 渲染：支持 h3、列表、表格、引用、callout、粗体与链接。"""
    if isinstance(src, list):
        src = "\n".join(src)
    lines = (src or "").strip("\n").split("\n")
    out = []
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.startswith("### "):
            out.append("<h3>%s</h3>" % inline(line[4:]))
            i += 1
        elif line.startswith("!! "):
            body = line[3:]
            label, text = ("说明", body)
            for sep in ("｜", "|"):
                if sep in body:
                    label, text = body.split(sep, 1)
                    break
            label = label.strip()
            tone = ""
            for prefix, cls in (("事实", "callout--fact"), ("预测", "callout--forecast"),
                                ("假设", "callout--assumption"), ("公式", "callout--formula"),
                                ("风险", "callout--risk")):
                if label.startswith(prefix):
                    tone = " " + cls
                    break
            out.append(
                '<div class="callout%s"><span class="callout__label">%s</span><p>%s</p></div>'
                % (tone, esc(label), inline(text.strip()))
            )
            i += 1
        elif line.startswith("> "):
            quote = []
            while i < len(lines) and lines[i].startswith("> "):
                quote.append(inline(lines[i][2:].strip()))
                i += 1
            out.append("<blockquote><p>%s</p></blockquote>" % "<br>".join(quote))
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            table_rows = [r for r in rows if not TABLE_SEP.match(r)]
            if not table_rows:
                continue
            cells = [[c.strip() for c in r.strip("|").split("|")] for r in table_rows]
            head = cells[0]
            body_rows = cells[1:]
            html_table = ['<div class="table-scroll"><table><thead><tr>']
            html_table += ["<th>%s</th>" % inline(c) for c in head]
            html_table.append("</tr></thead><tbody>")
            for row in body_rows:
                html_table.append("<tr>" + "".join("<td>%s</td>" % inline(c) for c in row) + "</tr>")
            html_table.append("</tbody></table></div>")
            out.append("".join(html_table))
        elif re.match(r"^[-*] \[[ xX]\] ", line):
            items = []
            while i < len(lines) and re.match(r"^[-*] \[[ xX]\] ", lines[i]):
                done = lines[i][3].lower() == "x"
                items.append(
                    '<li class="checklist__item%s">%s</li>'
                    % (" is-done" if done else "", inline(lines[i][6:].strip()))
                )
                i += 1
            out.append('<ul class="checklist">' + "".join(items) + "</ul>")
        elif re.match(r"^[-*] ", line):
            items = []
            while i < len(lines) and re.match(r"^[-*] ", lines[i]):
                items.append(inline(lines[i][2:].strip()))
                i += 1
            out.append("<ul>" + "".join("<li>%s</li>" % x for x in items) + "</ul>")
        elif re.match(r"^\d+\. ", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\. ", lines[i]):
                items.append(inline(re.sub(r"^\d+\.\s*", "", lines[i])))
                i += 1
            out.append("<ol>" + "".join("<li>%s</li>" % x for x in items) + "</ol>")
        else:
            para = [line.strip()]
            i += 1
            while i < len(lines) and lines[i].strip() and not re.match(
                r"^(### |!! |> |\||[-*] |\d+\. )", lines[i]
            ):
                para.append(lines[i].strip())
                i += 1
            out.append("<p>%s</p>" % inline("".join(para)))
    return "\n".join(out)


def icon(name, cls=""):
    paths = {
        "search": '<circle cx="11" cy="11" r="7"></circle><path d="m16.5 16.5 4 4"></path>',
        "sun": '<circle cx="12" cy="12" r="4"></circle><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"></path>',
        "moon": '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5Z"></path>',
        "menu": '<path d="M4 7h16M4 12h16M4 17h16"></path>',
        "close": '<path d="M6 6l12 12M18 6 6 18"></path>',
        "clock": '<circle cx="12" cy="12" r="9"></circle><path d="M12 7v5l3 2"></path>',
        "calendar": '<rect x="3" y="5" width="18" height="16" rx="1"></rect><path d="M8 3v4M16 3v4M3 10h18"></path>',
        "shield": '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6l-8-3Z"></path>',
        "copy": '<rect x="9" y="9" width="11" height="11" rx="1"></rect><path d="M5 15V5a1 1 0 0 1 1-1h10"></path>',
        "print": '<path d="M6 9V3h12v6M6 18H4v-7h16v7h-2"></path><rect x="7" y="14" width="10" height="7"></rect>',
        "arrow": '<path d="M5 12h14M13 6l6 6-6 6"></path>',
        "compass": '<circle cx="12" cy="12" r="9"></circle><path d="m15.5 8.5-2 5-5 2 2-5 5-2Z"></path>',
        "wallet": '<rect x="3" y="6" width="18" height="13" rx="1"></rect><path d="M3 10h18M16 14h2"></path>',
        "scale": '<path d="M12 4v16M6 8h12M4 8l-2 6h4L4 8Zm16 0-2 6h4l-2-6ZM8 20h8"></path>',
        "chart": '<path d="M4 20V4M4 20h16M8 16v-5M12 16V8M16 16v-8M20 16V6"></path>',
        "check": '<path d="M4 12l5 5L20 6"></path>',
        "grid": '<rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect>',
    }
    return (
        '<svg class="%s" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>'
        % (cls, paths.get(name, ""))
    )


# ---------------------------------------------------------------------------
# 站点框架
# ---------------------------------------------------------------------------
def header(depth, current):
    d = "../" * depth
    # 两列各四项
    col1 = "".join(
        '<a href="%s%s"><span>%s</span>%s</a>' % (d, "industries/%s.html" % ind["slug"], ind.get("no", ""), esc(ind["title"]))
        for ind in INDUSTRIES[:4]
    )
    col2 = "".join(
        '<a href="%s%s"><span>%s</span>%s</a>' % (d, "industries/%s.html" % ind["slug"], ind.get("no", ""), esc(ind["title"]))
        for ind in INDUSTRIES[4:]
    )

    nav_items = []
    for label, href, key, has_children in NAV:
        is_current = " is-current" if key == current else ""
        if has_children:
            mega = (
                '<div class="mega">'
                '<div class="mega-group"><h3>技术与产业升级</h3>%s</div>'
                '<div class="mega-group"><h3>民生、消费与服务</h3>%s</div>'
                '<div class="mega-aside"><p>八份行业深度报告，覆盖定义、客户、竞争、财务、风险与传承。</p>'
                '<a class="text-link" href="%sindustries/index.html">研究总览</a></div>'
                "</div>" % (col1, col2, d)
            )
            caret = '<svg class="caret" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true"><path d="m3 4.5 3 3 3-3"></path></svg>'
        else:
            mega, caret = "", ""
        nav_items.append(
            '<li class="%s%s"><a href="%s%s">%s%s</a>%s</li>'
            % ("has-menu" if has_children else "", is_current, d, href, esc(label), caret, mega)
        )

    mobile_items = []
    for label, href, key, has_children in NAV:
        if has_children:
            sub = "".join(
                '<li><a href="%sindustries/%s.html"><span>%s</span>%s</a></li>'
                % (d, ind["slug"], ind.get("no", ""), esc(ind["title"]))
                for ind in INDUSTRIES
            )
            mobile_items.append(
                '<li><button class="sub-toggle" type="button" aria-expanded="false" aria-controls="mobileSub">'
                '<span>%s</span><span class="sub-caret" aria-hidden="true">+</span></button>'
                '<ul class="mobile-sub" id="mobileSub"><li><a href="%sindustries/index.html"><span>总览</span>八大行业深度研究</a></li>%s</ul></li>'
                % (esc(label), d, sub)
            )
        else:
            mobile_items.append('<li><a href="%s%s">%s</a></li>' % (d, href, esc(label)))

    return """
<header class="site-header" id="siteHeader">
  <div class="utility-bar">
    <div class="wrap utility-inner">
      <p class="utility-note"><span class="dot"></span>独立商业研究 · 数据核查至 %(updated)s · 内容不构成投资建议</p>
      <p class="utility-links"><a href="%(d)sabout.html#method">研究方法</a><span>/</span><a href="%(d)sabout.html#disclaimer">免责声明</a><span>/</span><a href="%(d)ssitemap.xml">站点地图</a></p>
    </div>
  </div>
  <div class="masthead">
    <div class="wrap masthead-inner">
      <a class="brand" href="%(d)sindex.html" aria-label="%(site)s 首页">
        <span class="brand-mark" aria-hidden="true">EV</span>
        <span class="brand-text"><strong>基业长青</strong><em>Enduring Ventures · 研究院</em></span>
      </a>
      <nav class="primary-nav" aria-label="主导航">
        <ul>%(nav)s</ul>
      </nav>
      <div class="header-actions">
        <button class="icon-btn" type="button" data-open-search aria-label="搜索站内内容" title="搜索（Ctrl / ⌘ + K）">%(search)s</button>
        <button class="icon-btn" type="button" data-theme-toggle aria-label="切换深色模式" title="深色模式">
          %(sun)s%(moon)s
        </button>
        <a class="btn btn--navy btn--sm" href="%(d)stools/index.html">创业工具箱</a>
        <button class="icon-btn menu-btn" type="button" aria-expanded="false" aria-controls="mobileNav" aria-label="打开导航菜单">
          %(menu)s%(close)s
        </button>
      </div>
    </div>
  </div>
  <div class="mobile-nav" id="mobileNav">
    <ul>
      %(mobile)s
      <li class="mobile-cta"><a class="btn btn--navy" href="%(d)stools/index.html">进入创业工具箱</a></li>
      <li class="mobile-meta">数据核查至 %(updated)s · 内容仅供研究参考</li>
    </ul>
  </div>
</header>
""" % {
        "d": d,
        "nav": "".join(nav_items),
        "mobile": "".join(mobile_items),
        "search": icon("search"),
        "sun": icon("sun", "icon-sun"),
        "moon": icon("moon", "icon-moon"),
        "menu": icon("menu", "icon-open"),
        "close": icon("close", "icon-close"),
        "updated": UPDATED_LABEL,
        "site": esc(SITE_NAME),
    }


def footer(depth):
    d = "../" * depth
    return """
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-top">
      <div class="footer-brand">
        <a class="brand" href="%(d)sindex.html">
          <span class="brand-mark" aria-hidden="true">EV</span>
          <span class="brand-text"><strong>基业长青</strong><em>Enduring Ventures</em></span>
        </a>
        <p class="footer-motto">%(slogan)s</p>
        <p class="footer-desc">研究中国创业机会、企业经营与家族传承。我们相信，值得经营三十年的事业，来自对需求的耐心理解与对组织的长期建设。</p>
      </div>
      <div class="footer-col">
        <h3>研究</h3>
        <ul>
          <li><a href="%(d)sindustries/index.html">八大行业研究</a></li>
          <li><a href="%(d)sprojects/index.html">细分项目库</a></li>
          <li><a href="%(d)sbusiness-models/index.html">商业模式与财务</a></li>
          <li><a href="%(d)smanagement/index.html">企业经营管理</a></li>
          <li><a href="%(d)ssuccession/index.html">家族企业传承</a></li>
        </ul>
      </div>
      <div class="footer-col">
        <h3>知识</h3>
        <ul>
          <li><a href="%(d)sguides/index.html">创业实操指南</a></li>
          <li><a href="%(d)stools/index.html">创业工具箱</a></li>
          <li><a href="%(d)sabout.html">关于与研究方法</a></li>
          <li><a href="%(d)sabout.html#sources">政策与资料来源</a></li>
          <li><a href="%(d)ssitemap.xml">站点地图</a></li>
        </ul>
      </div>
      <div class="footer-col">
        <h3>专题</h3>
        <ul>
          <li><a href="%(d)sindustries/manufacturing.html">工业智能化</a></li>
          <li><a href="%(d)sindustries/ai-services.html">AI 与企业服务</a></li>
          <li><a href="%(d)sindustries/elderly-care.html">银发经济</a></li>
          <li><a href="%(d)ssuccession/index.html">代际传承路线图</a></li>
          <li><a href="%(d)sprojects/factory-ai-retrofit.html">工厂 AI 改造</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-note">
      <strong>免责声明：</strong>本站内容为商业研究与教育性信息，不构成投资、法律、税务或会计意见。文中涉及的启动资金、收入、成本与回报区间，除明确标注为官方统计外，均为研究估算或教学示例，不代表任何具体项目的实际结果。政策与法规可能变化，请以主管部门最新公布的正式文件为准；涉及具体交易与合规事项，请咨询持证专业人士。
    </div>
    <div class="footer-bottom">
      <p>© <span data-year>%(year)s</span> %(site)s · 内容更新至 %(updated)s</p>
      <p>%(slogan)s · <a href="%(d)sabout.html#method">研究方法</a> · <a href="https://github.com/yuxinrun/enduring-ventures" target="_blank" rel="noopener">GitHub</a></p>
    </div>
  </div>
</footer>
""" % {
        "d": d,
        "slogan": SLOGAN,
        "site": esc(SITE_NAME),
        "updated": UPDATED,
        "year": YEAR,
    }


def shell(title, description, path, body, depth, current, og_type="website",
          image="assets/images/hero-industry.jpg", extra_head="", extra_scripts="",
          jsonld=None, progress=False):
    d = "../" * depth
    canonical = SITE_BASE + path
    full_title = title if path == "index.html" else "%s · %s" % (title, SITE_NAME)
    og_image = SITE_BASE + image
    ld = ""
    if jsonld:
        ld = '<script type="application/ld+json">%s</script>' % json.dumps(jsonld, ensure_ascii=False)
    progress_html = '<div class="progress-rail" aria-hidden="true"><span></span></div>' if progress else ""
    return """<!DOCTYPE html>
<html lang="zh-CN" data-base="%(d)s" data-page="%(path)s">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(canonical)s">
<meta name="theme-color" content="#0b1d2e">
<meta property="og:type" content="%(ogtype)s">
<meta property="og:site_name" content="%(site)s">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:url" content="%(canonical)s">
<meta property="og:image" content="%(image)s">
<meta property="og:locale" content="zh_CN">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="%(title)s">
<meta name="twitter:description" content="%(desc)s">
<meta name="twitter:image" content="%(image)s">
<link rel="icon" href="%(d)sassets/images/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="%(d)sassets/images/favicon.svg">
<link rel="stylesheet" href="%(d)sassets/css/main.css">
<link rel="stylesheet" href="%(d)sassets/css/pages.css">
<script>(function(){try{var t=localStorage.getItem("ev-theme");if(t==="dark"){document.documentElement.setAttribute("data-theme","dark");}}catch(e){}})();</script>
%(extra)s
%(ld)s
</head>
<body class="%(bodycls)s">
<a class="skip-link" href="#main">跳到主要内容</a>
%(progress)s
%(header)s
<main id="main">
%(body)s
</main>
%(footer)s
<script src="%(d)sassets/js/search-index.js" defer></script>
<script src="%(d)sassets/js/site.js" defer></script>
%(scripts)s
</body>
</html>
""" % {
        "d": d,
        "path": esc(path),
        "title": esc(full_title),
        "desc": esc(description),
        "canonical": esc(canonical),
        "ogtype": og_type,
        "site": esc(SITE_NAME),
        "image": esc(og_image),
        "extra": extra_head,
        "ld": ld,
        "bodycls": "article-page" if progress else "",
        "progress": progress_html,
        "header": header(depth, current),
        "body": body,
        "footer": footer(depth),
        "scripts": extra_scripts,
    }


def breadcrumb(depth, items):
    d = "../" * depth
    parts = ['<a href="%sindex.html">首页</a>' % d]
    for label, href in items:
        parts.append('<span class="sep">/</span>')
        if href:
            parts.append('<a href="%s%s">%s</a>' % (d, href, esc(label)))
        else:
            parts.append('<span aria-current="page">%s</span>' % esc(label))
    return '<nav class="breadcrumb" aria-label="面包屑">%s</nav>' % "".join(parts)


# ---------------------------------------------------------------------------
# 研究报告模板
# ---------------------------------------------------------------------------
def source_type_class(t):
    if t in ("官方统计", "官方资料", "法律原文"):
        return " badge-type--official"
    if t in ("示例假设", "估算模型"):
        return " badge-type--assumption"
    return ""


def fact_rows(item):
    facts = item.get("facts") or []
    return "".join("<li><span class=\"k\">%s</span><span class=\"v\">%s</span></li>" % (esc(f["k"]), esc(f["v"])) for f in facts) or ""


def sections_html(item, start=1):
    out = []
    for i, sec in enumerate(item.get("sections", []), start=start):
        out.append('<h2 id="s%d">%s</h2>' % (i, esc(sec["h"])))
        out.append(md(sec.get("body", "")))
    return "\n".join(out)


def sources_html(item):
    sources = item.get("sources") or []
    if not sources:
        return ""
    rows = []
    for s in sources:
        title = esc(s["title"])
        if s.get("url"):
            title = '<a href="%s" target="_blank" rel="noopener noreferrer">%s</a>' % (esc(s["url"]), title)
        meta_bits = [b for b in [s.get("org", ""), ("数据年份 " + s["year"]) if s.get("year") else "", ("发布 " + s["published"]) if s.get("published") else "", "核查 " + UPDATED] if b]
        rows.append(
            '<li><div class="source-card"><h3>%s</h3><span class="badge-type%s">%s</span>'
            '<span class="src-meta">%s</span></div></li>'
            % (title, source_type_class(s.get("type", "")), esc(s.get("type", "研究资料")), esc(" · ".join(meta_bits)))
        )
    return """
<section class="sources" id="sources">
  <h2>参考资料与数据说明</h2>
  <p>下列资料用于本报告的事实核查与背景研究。除标注为“官方统计”的数据外，文中规模、增速、成本与回报均为研究估算或教学示例，不应视为对具体项目的承诺。最后核查日期：%(updated)s。</p>
  <ol>%(rows)s</ol>
</section>
""" % {"updated": UPDATED, "rows": "".join(rows)}


def related_cards(items, kind_labels=True):
    if not items:
        return ""
    out = []
    for kind, it in items:
        out.append(
            '<a class="related-card" href="%s%s/%s.html"><div class="kicker">%s</div><h3>%s</h3></a>'
            % ("../" * 1, KIND_DIR[kind], it["slug"], KIND_LABEL[kind], esc(it["title"]))
        )
    return '<div class="related-grid">%s</div>' % "".join(out)


def build_article(item, kind):
    d = "../"
    slug = item["slug"]
    path = "%s/%s.html" % (KIND_DIR[kind], slug)
    idx_href = KIND_INDEX[kind]
    tags = item.get("tags", [])
    minutes = item.get("reading") or reading_minutes(item)
    title = item["title"]

    bc = breadcrumb(1, [(KIND_LABEL[kind], idx_href), (title, None)])

    kicker_bits = [KIND_LABEL[kind]]
    if item.get("code"):
        kicker_bits.append(item["code"])
    if item.get("kicker"):
        kicker_bits.append(item["kicker"])
    kicker = '<span class="sep">/</span>'.join(esc(x) for x in kicker_bits)

    meta = """
<div class="article-meta">
  <span>%(clock)s 阅读约 <b>%(minutes)s 分钟</b></span>
  <span>%(cal)s 更新于 <b>%(date)s</b></span>
  <span>%(shield)s 数据核查至 <b>%(updated)s</b></span>
  <span class="spacer"></span>
  <span class="meta-actions">
    <button class="btn btn--ghost btn--sm" type="button" data-copy-link>%(copy)s 复制链接</button>
    <button class="btn btn--ghost btn--sm" type="button" data-print>%(print)s 打印</button>
  </span>
</div>
""" % {
        "clock": icon("clock"), "cal": icon("calendar"), "shield": icon("shield"),
        "copy": icon("copy"), "print": icon("print"),
        "minutes": minutes, "date": item.get("date", UPDATED), "updated": UPDATED,
    }

    image = item.get("image", "assets/images/hero-industry.jpg")
    figure = """
<div class="wrap">
  <figure class="article-figure">
    <img src="%(d)s%(image)s" alt="%(alt)s" width="1200" height="750" loading="eager" decoding="async">
    <figcaption><span>%(caption)s</span><span>%(credit)s</span></figcaption>
  </figure>
</div>
""" % {
        "d": d, "image": image,
        "alt": esc(item.get("image_alt", title)),
        "caption": esc(item.get("image_caption", "研究示意图")),
        "credit": esc(item.get("image_credit", "Enduring Ventures 原创矢量示意图")),
    }

    takeaways = item.get("takeaways") or []
    take_html = ""
    if takeaways:
        take_html = '<div class="takeaways"><h2>核心结论</h2><ul>%s</ul></div>' % "".join(
            "<li>%s</li>" % inline(t) for t in takeaways
        )

    toc = "".join(
        '<li><a href="#s%d">%s</a></li>' % (i, esc(sec["h"]))
        for i, sec in enumerate(item.get("sections", []), start=1)
    )

    facts = item.get("facts") or []
    fact_html = "".join(
        '<li><span class="k">%s</span><span class="v">%s</span></li>' % (esc(f["k"]), esc(f["v"])) for f in facts
    )

    # 关联研究
    related = []
    for sk in item.get("related", []):
        found = ALL.get(sk)
        if found:
            related.append(found)
    if kind == "industry":
        extra_projects = [x for x in PROJECTS if x.get("industry_slug") == slug][:2]
        for p in extra_projects:
            if ("project", p) not in related:
                related.append(("project", p))
    if not related:
        related = related_pool(item, kind, 3)
    rel_html = related_cards(related[:3])

    prev_next = ""
    siblings = ITEMS_BY_KIND.get(kind, [])
    idx = next((i for i, x in enumerate(siblings) if x["slug"] == slug), -1)
    if idx > -1:
        prev_item = siblings[idx - 1] if idx > 0 else None
        next_item = siblings[idx + 1] if idx < len(siblings) - 1 else None
        if prev_item or next_item:
            left = (
                '<a href="%s.html"><span class="label">← 上一篇</span><span class="title">%s</span></a>'
                % (prev_item["slug"], esc(prev_item["title"])) if prev_item else "<a></a>"
            )
            right = (
                '<a href="%s.html"><span class="label">下一篇 →</span><span class="title">%s</span></a>'
                % (next_item["slug"], esc(next_item["title"])) if next_item else "<a></a>"
            )
            prev_next = '<div class="prev-next">%s%s</div>' % (left, right)

    side_extra = ""
    if kind == "industry":
        side_extra = '<div class="side-box"><h2>相关细分项目</h2><ul class="side-links">%s</ul></div>' % (
            "".join(
                '<li><a href="../projects/%s.html"><span class="num">%02d</span>%s</a></li>' % (p["slug"], i + 1, esc(p["title"]))
                for i, p in enumerate([x for x in PROJECTS if x.get("industry_slug") == slug][:4])
            )
            or '<li><a href="../projects/index.html">浏览项目库</a></li>'
        )
    side_related_links = "".join(
        '<li><a href="../%s/%s.html"><span class="num">%s</span>%s</a></li>'
        % (KIND_DIR[k], it["slug"], KIND_LABEL[k][:2], esc(it["title"]))
        for k, it in related[:4]
    ) or '<li><a href="../%s">返回%s</a></li>' % (idx_href, KIND_LABEL[kind])

    body = """
<article>
%(progress_head)s
<header class="article-head">
  <div class="wrap">
    %(bc)s
    <div class="article-kicker">%(kicker)s</div>
    <h1>%(title)s</h1>
    <p class="article-summary">%(summary)s</p>
    %(meta)s
  </div>
</header>
%(figure)s
<div class="wrap">
  <div class="article-layout">
    <div class="article-body">
      %(takeaways)s
      %(sections)s
      %(sources)s
      <div class="article-foot">
        %(prevnext)s
        <section class="sources" style="border-top:0;margin-top:2.4em;">
          <h2>继续研究</h2>
          <p>与本篇主题相关的延伸阅读。</p>
          %(related)s
        </section>
      </div>
    </div>
    <aside class="article-side">
      <div class="side-box side-box--toc">
        <h2>本页目录</h2>
        <ol class="toc">%(toc)s</ol>
        <div class="toc-progress"><span>阅读位置</span><b>01 / %(total)02d</b></div>
      </div>
      <div class="side-box side-box--facts">
        <h2>报告概要</h2>
        <ul class="side-facts">
          <li><span class="k">所属栏目</span><span class="v">%(kindlabel)s</span></li>
          %(facts)s
          <li><span class="k">最后核查</span><span class="v">%(updated)s</span></li>
        </ul>
      </div>
      %(sideextra)s
      <div class="side-box">
        <h2>相关研究</h2>
        <ul class="side-links">%(sidelinks)s</ul>
      </div>
      <div class="side-box side-box--cta">
        <h2>用工具验证你的想法</h2>
        <p style="font-size:12.5px;line-height:1.75;color:var(--muted);margin:0 0 12px;">把研究结论代入计算器，检查资金、盈亏与现金流是否成立。</p>
        <a class="btn btn--navy btn--sm" href="../tools/index.html">打开创业工具箱</a>
      </div>
    </aside>
  </div>
</div>
</article>
""" % {
        "progress_head": "",
        "bc": bc,
        "kicker": kicker,
        "title": esc(title),
        "summary": esc(item.get("summary", "")),
        "meta": meta,
        "figure": figure,
        "takeaways": take_html,
        "sections": sections_html(item),
        "sources": sources_html(item),
        "prevnext": ('<div style="margin:2.2em 0 2em;">%s</div>' % prev_next) if prev_next else "",
        "related": rel_html,
        "toc": toc,
        "total": len(item.get("sections", [])),
        "kindlabel": KIND_LABEL[kind],
        "facts": fact_html,
        "sideextra": side_extra,
        "sidelinks": side_related_links,
        "updated": UPDATED,
    }

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": title,
                "description": item.get("summary", ""),
                "datePublished": item.get("date", UPDATED),
                "dateModified": UPDATED,
                "inLanguage": "zh-CN",
                "author": {"@type": "Organization", "name": SITE_NAME},
                "publisher": {"@type": "Organization", "name": SITE_NAME},
                "image": SITE_BASE + item.get("image", "assets/images/hero-industry.jpg"),
                "mainEntityOfPage": SITE_BASE + path,
                "articleSection": KIND_LABEL[kind],
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "首页", "item": SITE_BASE},
                    {"@type": "ListItem", "position": 2, "name": KIND_LABEL[kind], "item": SITE_BASE + idx_href},
                    {"@type": "ListItem", "position": 3, "name": title},
                ],
            },
        ],
    }

    desc = item.get("summary", "")[:150]
    return shell(title, desc, path, body, 1, kind if kind != "model" else "models",
                 og_type="article", image=item.get("image", "assets/images/hero-industry.jpg"),
                 jsonld=jsonld, progress=True)


def related_pool(item, kind, n=3):
    tags = set(item.get("tags", []))
    scored = []
    for k, items in ITEMS_BY_KIND.items():
        if k == kind:
            continue
        for it in items:
            score = len(tags & set(it.get("tags", [])))
            if score:
                scored.append((score, k, it))
    scored.sort(key=lambda x: -x[0])
    out = []
    for _, k, it in scored:
        out.append((k, it))
        if len(out) >= n:
            break
    if len(out) < n:
        for k in ("guide", "management", "succession"):
            if k == kind:
                continue
            for it in ITEMS_BY_KIND.get(k, [])[:n]:
                if (k, it) not in out:
                    out.append((k, it))
                if len(out) >= n:
                    break
    return out[:n]# ---------------------------------------------------------------------------
# 数据装载
# ---------------------------------------------------------------------------
INDUSTRIES = load_data("industries.json")
PROJECTS = load_data("projects.json")
GUIDES = load_data("guides.json")
MODELS = load_data("models.json")
MANAGEMENT = load_data("management.json")
SUCCESSION = load_data("succession.json")

for p in PROJECTS:
    p["industry_slug"] = p.get("industry_slug", "")

ITEMS_BY_KIND = {
    "industry": INDUSTRIES,
    "project": PROJECTS,
    "guide": GUIDES,
    "model": MODELS,
    "management": MANAGEMENT,
    "succession": SUCCESSION,
}
ALL = {}
for kind, items in ITEMS_BY_KIND.items():
    for it in items:
        ALL[it["slug"]] = (kind, it)

ALL_ARTICLES = [(kind, it) for kind, items in ITEMS_BY_KIND.items() for it in items]
TOTAL_CHARS = sum(cjk_count("".join(body_text(s) for s in it.get("sections", []))) for _, it in ALL_ARTICLES)


# ---------------------------------------------------------------------------
# 索引页组件
# ---------------------------------------------------------------------------
def page_head(title, lede, bc_items, eyebrow="", meta=None, navy=False, image=None):
    meta_html = ""
    if meta:
        meta_html = '<div class="page-head__meta">%s</div>' % "".join(
            "<span>%s</span>" % m for m in meta
        )
    img_html = ""
    if image:
        img_html = '<img src="%s" alt="" width="1200" height="675" loading="lazy">' % image
    return """
<header class="page-head %(navy)s">
  <div class="wrap">
    %(bc)s
    %(eyebrow)s
    <h1>%(title)s</h1>
    <p class="lede">%(lede)s</p>
    %(meta)s
  </div>
</header>
""" % {
        "navy": "page-head--navy" if navy else "",
        "bc": breadcrumb(1, bc_items),
        "eyebrow": '<p class="eyebrow is-light">%s</p>' % esc(eyebrow) if eyebrow else "",
        "title": esc(title),
        "lede": esc(lede),
        "meta": meta_html,
    }


def article_row(kind, item, no, depth=1):
    d = "../" * depth
    tags = " · ".join(item.get("tags", [])[:2])
    return """
<a class="article-catalog__row" href="%(d)s%(dir)s/%(slug)s.html">
  <span class="no">%(no)02d</span>
  <div><h3>%(title)s</h3><p>%(summary)s</p></div>
  <div class="meta"><b>%(cat)s</b><span>阅读约 %(min)s 分钟</span><span>%(tags)s</span></div>
</a>
""" % {
        "d": d, "dir": KIND_DIR[kind], "slug": item["slug"], "no": no,
        "title": esc(item["title"]), "summary": esc(item.get("summary", "")),
        "cat": KIND_LABEL[kind], "min": item.get("reading") or reading_minutes(item),
        "tags": esc(tags),
    }


def filter_bar(target, buttons, label="筛选"):
    btns = "".join(
        '<button class="filter-btn%s" type="button" data-filter="%s">%s</button>'
        % (" is-active" if i == 0 else "", val, esc(txt))
        for i, (val, txt) in enumerate(buttons)
    )
    return """
<div class="filter-bar" data-filter-group="%(target)s">
  <span class="filter-label">%(label)s</span>
  %(btns)s
  <span class="filter-count">显示 %(n)d / %(n)d</span>
</div>
<p class="filter-empty">当前筛选条件下没有内容，请选择其他分类。</p>
""" % {"target": target, "label": label, "btns": btns, "n": 0}


# ---------------------------------------------------------------------------
# 页面生成
# ---------------------------------------------------------------------------
def build_industries_index():
    cards = []
    for ind in INDUSTRIES:
        tags = ",".join(ind.get("themes", []))
        cards.append(
            """
<a class="catalog-card" href="%(slug)s.html" data-tags="%(tags)s">
  <div class="catalog-card__art"><img src="../%(image)s" alt="%(alt)s" loading="lazy" width="640" height="400"></div>
  <div class="catalog-card__body">
    <div class="catalog-card__kicker"><span>报告 %(no)s</span><span>·</span><span>%(reading)s 分钟</span></div>
    <h3>%(title)s</h3>
    <p>%(summary)s</p>
    <div class="catalog-card__foot"><span>%(customer)s</span><span class="arrow">阅读全文 →</span></div>
  </div>
</a>"""
            % {
                "slug": ind["slug"],
                "tags": esc(tags),
                "image": ind.get("image", "assets/images/hero-industry.jpg"),
                "alt": esc(ind.get("image_alt", ind["title"])),
                "no": ind.get("no", ""),
                "reading": ind.get("reading") or reading_minutes(ind),
                "title": esc(ind["title"]),
                "summary": esc(ind.get("summary", "")),
                "customer": esc(ind.get("compare", {}).get("customer", "")),
            }
        )

    compare_rows = "".join(
        "<tr><td><a href='%s.html'>%s</a></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
        % (
            ind["slug"], esc(ind["title"]),
            esc(ind.get("compare", {}).get("customer", "")),
            esc(ind.get("compare", {}).get("capital", "")),
            esc(ind.get("compare", {}).get("cycle", "")),
            esc(ind.get("compare", {}).get("moat", "")),
        )
        for ind in INDUSTRIES
    )

    body = page_head(
        "八大行业深度研究",
        "从需求真实性、客户付费能力、竞争壁垒与传承价值四个维度，系统研究中国市场中值得长期经营的八个行业。每份报告覆盖定义、客户、竞争、财务、风险与代际传承。",
        [("行业研究", None)],
        "Research Programme · 01",
        ["<b>8</b> 份深度报告", "覆盖 16 个细分项目", "数据核查至 <b>%s</b>" % UPDATED],
    ) + """
<section class="section">
  <div class="wrap">
    <div class="mission-grid reveal">
      <div>
        <p class="eyebrow">Selection Criteria</p>
        <h2 style="font-size:clamp(24px,2.6vw,32px);">为什么是这八个行业</h2>
      </div>
      <div class="mission-copy">
        <p>我们不做“风口排行榜”。选择标准是：需求是否长期存在、客户是否有明确预算、创业者能否在 1–3 年内建立可验证的优势、以及这门生意是否值得传给下一代。</p>
        <p>因此，八个行业覆盖了技术升级（智能制造、AI 服务）、人口结构（养老、职业教育）、基础产业（农业、食品、能源）与流通效率（供应链物流）。它们共同构成中国实体经济的骨架，而不是短期概念。</p>
      </div>
    </div>

    <div style="margin-top:40px;">
      <div class="filter-bar" data-filter-group="#industryList">
        <span class="filter-label">按属性筛选</span>
        <button class="filter-btn is-active" type="button" data-filter="all">全部</button>
        <button class="filter-btn" type="button" data-filter="技术驱动">技术驱动</button>
        <button class="filter-btn" type="button" data-filter="产业升级">产业升级</button>
        <button class="filter-btn" type="button" data-filter="民生需求">民生需求</button>
        <button class="filter-btn" type="button" data-filter="消费与品牌">消费与品牌</button>
        <span class="filter-count">显示 8 / 8</span>
      </div>
      <div class="catalog-grid" id="industryList">
        %(cards)s
      </div>
      <p class="filter-empty">当前筛选条件下没有内容，请选择其他分类。</p>
    </div>

    <div class="chart-panel" style="margin-top:56px;">
      <div class="section-head">
        <div><p class="eyebrow">Capital &amp; Payback</p><h2 style="font-size:clamp(22px,2.4vw,28px);">启动资金与回本周期</h2></div>
        <div><p class="lede">八个行业的启动资金量级与现金回收节奏差异很大。先建立量级概念，再决定是否深入某个行业。</p></div>
      </div>
      <figure class="chart-figure">
        <img src="../assets/svg/chart-industry-compare.svg" alt="八行业启动资金与回本周期区间对比图：智能制造、AI 企业服务、银发经济、现代农业、健康食品、新能源节能、供应链物流、职业教育" width="800" height="430" loading="lazy">
        <figcaption><span><b>图 1</b>　八行业启动资金与回本周期（研究估算区间）</span><span>来源：本站行业报告「创业投资门槛」章节，2026</span></figcaption>
      </figure>
    </div>

    <div class="table-panel" style="margin-top:56px;">
      <div class="table-panel__head">
        <h3>八个行业的创业特征对比</h3>
        <span>启动资金与回本周期为研究估算，非官方统计</span>
      </div>
      <div class="table-scroll">
        <table class="data-table">
          <thead><tr><th>行业</th><th>典型客户</th><th>启动资金（估算）</th><th>现金回收特征</th><th>主要壁垒</th></tr></thead>
          <tbody>%(rows)s</tbody>
        </table>
      </div>
    </div>
    <p class="data-note"><span class="badge-type badge-type--assumption">研究估算</span>上表区间基于访谈经验与公开成本结构的教学化整理，用于帮助建立量级概念，不代表任何具体城市、具体项目的真实报价。实际投入受城市、规模、设备选型与账期影响，可能显著高于或低于区间。</p>

    <div class="callout" style="margin-top:48px;">
      <span class="callout__label">如何使用这八份报告</span>
      <p>先读“客户与付费动机”，判断需求是否真实；再读“投资门槛、收入成本与盈利”，判断自己是否做得起；最后读“风险与传承”，判断这门生意是否值得做十年。不要从“趋势”开始，从“谁付钱”开始。</p>
    </div>
  </div>
</section>
""" % {"cards": "".join(cards), "rows": compare_rows}
    return shell("八大行业深度研究", "系统研究中国八个值得长期经营的行业：智能制造、AI 服务、银发经济、现代农业、健康食品、新能源、供应链物流与职业教育。",
                 "industries/index.html", body, 1, "industries")


def build_projects_index():
    cards = []
    for i, p in enumerate(PROJECTS):
        cards.append(
            """
<a class="catalog-card" href="%(slug)s.html" data-tags="%(ind)s">
  <div class="catalog-card__art"><img src="../%(image)s" alt="%(alt)s" loading="lazy" width="640" height="400"></div>
  <div class="catalog-card__body">
    <div class="catalog-card__kicker"><span>项目 %(no)02d</span><span>·</span><span>%(indtitle)s</span></div>
    <h3>%(title)s</h3>
    <p>%(summary)s</p>
    <div class="catalog-card__foot"><span>启动资金 %(capital)s</span><span class="arrow">查看报告 →</span></div>
  </div>
</a>"""
            % {
                "slug": p["slug"], "ind": esc(p.get("industry_slug", "")), "no": i + 1,
                "image": p.get("image") or next((x.get("image") for x in INDUSTRIES if x["slug"] == p.get("industry_slug")), "assets/images/hero-industry.jpg"),
                "alt": esc(p["title"]), "indtitle": esc(p.get("industry_title", "")),
                "title": esc(p["title"]), "summary": esc(p.get("summary", "")),
                "capital": esc(p.get("capital", "见报告")),
            }
        )
    buttons = [("all", "全部行业")] + [(ind["slug"], ind["short"]) for ind in INDUSTRIES]
    filters = filter_bar("#projectList", buttons, "按行业筛选").replace("显示 0 / 0", "显示 16 / 16")

    body = page_head(
        "细分创业项目库",
        "十六个可以从小规模起步、逐步组织化的具体生意。每个项目给出客户、门槛、启动资金、收入结构、失败风险与传承潜力，并附 90 天验证思路。",
        [("项目库", None)],
        "Project Library · 02",
        ["<b>16</b> 个细分项目", "覆盖 8 个行业", "启动资金均为区间估算"],
    ) + """
<section class="section">
  <div class="wrap">
    <div class="callout callout--note" style="margin-top:0;">
      <span class="callout__label">关于项目数据的说明</span>
      <p>项目库中的启动资金、收入与利润均为<strong>区间估算或教学示例</strong>，用于帮助理解商业结构，不是招商承诺，也不是收益预测。任何具体项目都需要结合城市、客户、供应链与个人能力重新测算。我们建议把每一个数字都当作“待验证假设”。</p>
    </div>
    %(filters)s
    <div class="catalog-grid" id="projectList">
      %(cards)s
    </div>

    <div class="chart-panel" style="margin-top:52px;">
      <div class="section-head">
        <div><p class="eyebrow">Lifecycle</p><h2 style="font-size:clamp(22px,2.4vw,28px);">同一个项目，不同阶段的重点不同</h2></div>
        <div><p class="lede">项目库中的数字对应“验证期到生存期”的经营状态；进入增长期后，瓶颈会从获客转向流程与团队。</p></div>
      </div>
      <figure class="chart-figure">
        <img src="../assets/svg/chart-lifecycle.svg" alt="企业生命周期示意图：验证、生存、增长、成熟、传承五个阶段及各自的经营重点" width="800" height="460" loading="lazy">
        <figcaption><span><b>图 1</b>　企业生命周期与经营重点（概念示意）</span><span>说明：曲线为概念示意，不代表任何企业的实际增长路径</span></figcaption>
      </figure>
    </div>

    <div class="table-panel" style="margin-top:52px;">
      <div class="table-panel__head"><h3>项目选择速览</h3><span>按启动资金量级排序</span></div>
      <div class="table-scroll">
        <table class="data-table">
          <thead><tr><th>项目</th><th>所属行业</th><th>启动资金（估算）</th><th>适合阶段</th><th>现金流特征</th></tr></thead>
          <tbody>%(rows)s</tbody>
        </table>
      </div>
    </div>
    <p class="data-note"><span class="badge-type badge-type--assumption">示例假设</span>表中数字为研究估算区间，已按“轻资产启动、逐步追加”的思路设定；设备型项目的实际投入可能因品牌与自动化程度翻倍。</p>
  </div>
</section>
""" % {
        "filters": filters,
        "cards": "".join(cards),
        "rows": "".join(
            "<tr><td><a href='%s.html'>%s</a></td><td>%s</td><td class='num'>%s</td><td>%s</td><td>%s</td></tr>"
            % (p["slug"], esc(p["title"]), esc(p.get("industry_title", "")), esc(p.get("capital", "")),
               esc(p.get("stage", "")), esc(p.get("cashflow", "")))
            for p in PROJECTS
        ),
    }
    return shell("细分创业项目库", "16 个可落地的细分创业项目研究：工厂 AI 改造、工业视觉、居家养老、适老化改造、农产品深加工、工商业节能、工业零部件供应等。",
                 "projects/index.html", body, 1, "projects")


def build_guides_index():
    themes = [
        ("direction", "方向与验证"),
        ("sales", "客户与销售"),
        ("finance", "财务与运营"),
        ("org", "组织与品牌"),
    ]
    theme_map = {k: v for k, v in themes}
    cards = []
    for g in GUIDES:
        cards.append(
            """
<a class="article-catalog__row" href="%(slug)s.html" data-tags="%(theme)s">
  <span class="no">%(no)02d</span>
  <div><h3>%(title)s</h3><p>%(summary)s</p></div>
  <div class="meta"><b>%(theme_label)s</b><span>阅读约 %(min)s 分钟</span><span>含执行清单</span></div>
</a>"""
            % {
                "slug": g["slug"], "no": len(cards) + 1, "title": esc(g["title"]),
                "summary": esc(g.get("summary", "")), "theme": g.get("theme", "direction"),
                "theme_label": theme_map.get(g.get("theme", "direction"), "实操"),
                "min": g.get("reading") or reading_minutes(g),
            }
        )
    filters = filter_bar("#guideList", [("all", "全部")] + themes, "按主题筛选").replace("显示 0 / 0", "显示 %d / %d" % (len(GUIDES), len(GUIDES)))

    body = page_head(
        "创业实操指南",
        "从寻找方向、验证需求，到找到第一个付费客户、定价、管现金流、建团队。每篇指南给出可执行步骤、检查清单与常见错误。",
        [("实操指南", None)],
        "Field Manual · 03",
        ["<b>%d</b> 篇操作指南" % len(GUIDES), "每篇附执行清单", "适合第一次创业者"],
    ) + """
<section class="section">
  <div class="wrap">
    <div class="mission-grid reveal" style="margin-bottom:38px;">
      <div>
        <p class="eyebrow">How To Use</p>
        <h2 style="font-size:clamp(24px,2.6vw,32px);">把“想法”变成可验证的事实</h2>
      </div>
      <div class="mission-copy">
        <p>创业最危险的不是失败，而是用很长时间、很多钱，去验证一个本来可以在一周内被否定的假设。这些指南的共同目标是：让你更快、更便宜地接触真实客户。</p>
        <p>建议顺序：先读《如何寻找创业方向》和《如何验证真实客户需求》，完成 20 次客户访谈；再读《如何寻找第一个付费客户》与《如何确定产品价格》；有收入之后，再处理团队、库存与现金流。</p>
      </div>
    </div>
    <div class="chart-panel">
      <div class="section-head">
        <div><p class="eyebrow">Stages</p><h2 style="font-size:clamp(22px,2.4vw,28px);">你现在处于哪个阶段</h2></div>
        <div><p class="lede">指南按阶段组织：0→1 验证、1→10 生存、10→100 增长、100→ 治理。过早做后期的事，会浪费最宝贵的现金。</p></div>
      </div>
      <figure class="chart-figure">
        <img src="../assets/svg/chart-growth-stages.svg" alt="创业成长阶段示意图：验证、生存、增长、治理四个阶段的核心任务" width="800" height="460" loading="lazy">
        <figcaption><span><b>图 1</b>　创业成长阶段与核心任务（研究框架）</span><span>说明：阶段划分为研究框架，不是固定时间表</span></figcaption>
      </figure>
    </div>
    %(filters)s
    <div class="article-catalog" id="guideList">
      %(cards)s
    </div>
    <div class="callout" style="margin-top:44px;">
      <span class="callout__label">执行原则</span>
      <p>任何一篇指南都不能替代真实交易。把每篇文章末尾的清单打印出来，为每一项设定一个截止日期与一个可验证的证据（访谈记录、报价单、预付款、复购）。没有证据的“进展”，通常只是忙碌。</p>
    </div>
  </div>
</section>
""" % {"filters": filters, "cards": "".join(cards)}
    return shell("创业实操指南", "16 篇创业操作指南：寻找方向、市场调查、验证需求、获取首个付费客户、定价、现金流管理、团队建设与组织化经营。",
                 "guides/index.html", body, 1, "guides")


def build_models_index():
    cards = []
    for i, m in enumerate(MODELS):
        cards.append(
            """
<a class="catalog-card" href="%(slug)s.html">
  <div class="catalog-card__body">
    <div class="catalog-card__kicker"><span>模式 %(no)02d</span><span>·</span><span>%(fit)s</span></div>
    <h3>%(title)s</h3>
    <p>%(summary)s</p>
    <div class="catalog-card__foot"><span>%(cash)s</span><span class="arrow">阅读 →</span></div>
  </div>
</a>"""
            % {
                "slug": m["slug"], "no": i + 1, "title": esc(m["title"]),
                "summary": esc(m.get("summary", "")), "fit": esc(m.get("fit", "")),
                "cash": esc(m.get("cash", "")),
            }
        )
    metrics = [
        ("营业收入", "一定期间内销售商品或服务获得的总收入", "售价 × 销量"),
        ("毛利率", "扣除直接成本后剩余的利润比例", "（收入 − 直接成本）÷ 收入"),
        ("净利润率", "扣除全部费用与税费后的利润比例", "净利润 ÷ 收入"),
        ("固定成本", "不随销量变化的成本", "租金、底薪、软件订阅"),
        ("变动成本", "随销量变化的成本", "原材料、包装、物流、提成"),
        ("CAC", "获取一个付费客户的平均成本", "销售与营销支出 ÷ 新增客户数"),
        ("LTV", "一个客户生命周期内贡献的毛利", "客单价 × 毛利率 × 复购次数"),
        ("盈亏平衡点", "利润为零时的销量或收入", "固定成本 ÷ 单位贡献毛利"),
        ("经营现金流", "经营活动实际流入减流出", "回款 − 付款"),
        ("投资回收期", "收回初始投资所需时间", "初始投资 ÷ 年净现金流"),
    ]
    body = page_head(
        "商业模式与财务分析",
        "十种常见商业模式的经济结构，以及十二个必须算清楚的财务指标。理解钱从哪里来、在哪里漏掉、什么时候回本。",
        [("商业模式", None)],
        "Business Models · 04",
        ["<b>10</b> 种模式", "12 个财务指标", "含公式与教学示例"],
    ) + """
<section class="section">
  <div class="wrap">
    <div class="section-head">
      <div>
        <p class="eyebrow">The Economics</p>
        <h2>先看清结构，再谈增长</h2>
        <p class="lede">同样的收入，不同的商业模式，现金流可以完全不同。先判断你的生意靠什么赚钱：一次性交付、持续订阅、渠道差价，还是客户终身价值。</p>
      </div>
      <div>
        <a class="text-link" href="saaS.html">从订阅模式开始阅读</a>
      </div>
    </div>
    <div class="chart-panel">
      <figure class="chart-figure">
        <img src="../assets/svg/chart-business-model.svg" alt="四种商业模式的累计现金流曲线示意：项目制、订阅制、贸易与会员制" width="800" height="460" loading="lazy">
        <figcaption><span><b>图 1</b>　四种商业模式的现金流形态（概念示意）</span><span>概念示意，不构成财务预测</span></figcaption>
      </figure>
    </div>
    <div class="catalog-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));">
      %(cards)s
    </div>

    <div class="chart-panel" style="margin-top:56px;">
      <div class="section-head">
        <div><p class="eyebrow">Capital Structure</p><h2 style="font-size:clamp(22px,2.4vw,28px);">启动资金花在哪里</h2></div>
        <div><p class="lede">服务型小企业的典型结构：一次性投入之外，必须为“达到盈亏平衡前”预留流动资金与人力储备。</p></div>
      </div>
      <figure class="chart-figure">
        <img src="../assets/svg/chart-investment.svg" alt="启动资金结构教学示意：场地与押金、设备与工具、首批库存、人力储备、营销与证照、流动资金" width="800" height="460" loading="lazy">
        <figcaption><span><b>图 2</b>　启动资金结构（教学示意）</span><span>说明：比例仅为教学示例，不代表任何行业平均水平</span></figcaption>
      </figure>
    </div>

    <div class="table-panel" style="margin-top:56px;">
      <div class="table-panel__head"><h3>十二个核心财务指标</h3><span>公式中的“收入”均指不含税营业收入</span></div>
      <div class="table-scroll">
        <table class="data-table">
          <thead><tr><th>指标</th><th>含义</th><th>计算方式</th></tr></thead>
          <tbody>%(metrics)s</tbody>
        </table>
      </div>
    </div>
    <p class="data-note"><span class="badge-type">方法说明</span>指标定义参考通用管理会计口径；不同行业的成本归类可能存在差异，比较时应保持口径一致。示例数字均为教学假设。</p>

    <div class="callout" style="margin-top:44px;">
      <span class="callout__label">一个常见误区</span>
      <p>“毛利率 50%%”不代表安全。如果获客成本高、账期长、复购低，企业仍可能在增长中耗尽现金。判断生意质量，至少同时看四个数：毛利率、CAC、复购率、回款周期。</p>
    </div>
  </div>
</section>
""" % {"cards": "".join(cards), "metrics": "".join("<tr><td><strong>%s</strong></td><td>%s</td><td class='muted'>%s</td></tr>" % (esc(a), esc(b), esc(c)) for a, b, c in metrics)}
    return shell("商业模式与财务分析", "十种商业模式与十二个核心财务指标：毛利率、净利率、CAC、LTV、盈亏平衡点、现金流与投资回收期，附公式与示例。",
                 "business-models/index.html", body, 1, "models")


def build_management_index():
    body = page_head(
        "企业经营管理",
        "从组织结构、招聘、绩效，到财务、销售、供应链、质量与客户关系。企业从“靠创始人”走向“靠系统”，需要补上的十二块管理基础设施。",
        [("经营管理", None)],
        "Management · 05",
        ["<b>%d</b> 篇管理笔记" % len(MANAGEMENT), "面向 10–300 人企业", "含制度设计要点"],
    ) + """
<section class="section">
  <div class="wrap">
    <div class="mission-grid reveal" style="margin-bottom:40px;">
      <div>
        <p class="eyebrow">From Founder to System</p>
        <h2 style="font-size:clamp(24px,2.6vw,32px);">企业长大的过程，<br>是创始人放手的过程</h2>
      </div>
      <div class="mission-copy">
        <p>十人公司靠默契，五十人公司靠流程，两百人公司靠制度与文化。许多企业不是死于竞争，而是死于组织能力跟不上业务规模：权责不清、数据失真、人才断层、创始人成为最大瓶颈。</p>
        <p>本栏目不提供“管理鸡汤”，只讨论可落地的机制：谁对结果负责、用什么指标衡量、出了问题如何复盘、以及在关键岗位上如何完成从“人治”到“法治”的过渡。</p>
      </div>
    </div>
    <div class="article-catalog">
      %(rows)s
    </div>
    <div class="callout" style="margin-top:44px;">
      <span class="callout__label">制度建设的最小切口</span>
      <p>不要一次性上十套制度。先选一个反复出问题的环节（例如回款、交付或招聘），用一页纸写清“谁负责、何时做、做到什么标准、异常如何升级”，运行一个季度后再迭代。制度的有效性来自执行记录，而不是文件厚度。</p>
    </div>
  </div>
</section>
""" % {"rows": "".join(article_row("management", m, i + 1) for i, m in enumerate(MANAGEMENT))}
    return shell("企业经营管理", "企业经营管理十二讲：组织结构、人才招聘与培养、绩效、财务、销售、供应链、质量、客户关系、知识产权、数字化与职业经理人制度。",
                 "management/index.html", body, 1, "management")


def build_succession_index():
    stages = [
        ("01", "创始人阶段", "提前 5–10 年启动", "梳理股权与资产边界，建立基本制度，观察子女兴趣与能力。", "why-plan-early.html"),
        ("02", "子女参与阶段", "从基层与外部开始", "让下一代在真实岗位获得成绩，而非直接空降管理层。", "next-generation-readiness.html"),
        ("03", "共同经营阶段", "权责与治理并重", "明确决策权限，引入职业经理人，建立家族沟通机制。", "family-governance.html"),
        ("04", "正式交接阶段", "控制权与文化同时交接", "完成股权、董事会、退出安排与创始人角色转换。", "handover-transition.html"),
    ]
    stage_html = "".join(
        """
<a class="succession-stage" href="%(href)s">
  <span class="stage-no">STAGE %(no)s</span>
  <div><h3>%(title)s</h3><p>%(when)s · %(desc)s</p></div>
  <span class="arrow">→</span>
</a>""" % {"href": h, "no": n, "title": t, "when": w, "desc": esc(desc)}
        for n, t, w, desc, h in stages
    )
    faqs = [
        ("子女不愿意接班，企业是否只能卖掉？", "不一定。可以保留所有权、引入职业经理人经营，也可以将企业并入更大的产业集团，或通过管理层收购逐步退出。关键是把“家族控制”“家族经营”“家族收益”三件事分开设计，而不是捆绑成一个只有接班一条路的选项。"),
        ("什么时候开始做传承规划最合适？", "越早越好，通常建议在创始人 55 岁前后、企业仍健康时启动。传承不是一次交接会议，而是 3–8 年的能力培养、制度建设和关系调整过程。危机发生后再规划，选项会显著减少。"),
        ("股权平均分给子女是否公平？", "平均分配在情感上直观，但可能造成决策僵局。更常见的做法是将“控制权”与“收益权”分开：经营权向有能力者集中，收益权通过分红、信托或合伙份额体现公平，并以书面协议明确退出机制。"),
        ("职业经理人能否真正替代子女接班？", "可以承担经营责任，但需要三件事支撑：清晰的授权边界、与长期目标一致的中长期激励、以及家族股东之间的稳定共识。没有治理结构的职业经理人制度，很容易在第一次业绩波动时瓦解。"),
        ("传承规划需要哪些专业人士？", "通常需要律师、税务顾问、会计师与财务顾问协同。涉及股权重构、家族信托与跨境资产时，应选择具备相应执业资质的机构。本站内容不构成法律或税务意见。"),
    ]
    faq_html = "".join(
        "<details class='faq-item'><summary>%s</summary><div class='faq-body'><p>%s</p></div></details>" % (esc(q), esc(a))
        for q, a in faqs
    )
    body = page_head(
        "家族企业与代际传承",
        "传承不是把职位交给孩子，而是把一套能持续创造价值的事业、治理结构与价值观交出去。覆盖创始人、子女参与、共同经营到正式交接的完整路线图。",
        [("传承研究", None)],
        "Succession · 06",
        ["<b>%d</b> 篇专题研究" % len(SUCCESSION), "四阶段路线图", "家族治理与企业治理并重"],
        navy=True,
    ) + """
<section class="section">
  <div class="wrap">
    <div class="mission-grid reveal">
      <div>
        <p class="eyebrow">Why It Matters</p>
        <h2 style="font-size:clamp(24px,2.8vw,34px);">传承失败，往往不是<br>因为孩子不行</h2>
      </div>
      <div class="mission-copy">
        <p>中国大量民营企业创立于 1990 年代与 2000 年代，未来十年将集中进入交接窗口。真正导致传承失败的常见原因，不是“下一代能力不足”，而是交接太晚、权责不清、资产混同、以及创始人始终不肯退出决策中心。</p>
        <p>我们把传承拆成四件事：<strong>事业能否持续</strong>（经营与组织）、<strong>权责如何安排</strong>（股权与治理）、<strong>家庭如何共处</strong>（家族治理）、<strong>创始人如何退出</strong>（角色与制度）。孩子可以成为优秀的经营者，也可以通过董事会与职业经理人制度参与治理——接班不等于必须担任 CEO。</p>
      </div>
    </div>

    <div class="chart-panel">
      <div class="section-head">
        <div><p class="eyebrow">Four Stages</p><h2 style="font-size:clamp(22px,2.4vw,28px);">控制权、经营权与文化分开交接</h2></div>
        <div><p class="lede">传承不是一次会议，而是分阶段推进的过程。多数失败源于交接太晚，而不是下一代能力不足。</p></div>
      </div>
      <figure class="chart-figure">
        <img src="../assets/svg/chart-succession-flow.svg" alt="家族企业传承四阶段流程图：创始人阶段、子女参与、共同经营、正式交接" width="800" height="460" loading="lazy">
        <figcaption><span><b>图 1</b>　家族企业传承四阶段（方法框架）</span><span>说明：阶段划分参考家族企业治理通用实践，节奏因家庭与企业而异</span></figcaption>
      </figure>
    </div>

    <div class="section" style="padding-top:48px;padding-bottom:0;">
      <p class="eyebrow">Roadmap</p>
      <h2 style="margin-bottom:22px;">四阶段传承路线图</h2>
      <div class="succession-stages" style="border-top-color:var(--line-strong);">
        %(stages)s
      </div>
      <p class="data-note"><span class="badge-type">方法说明</span>阶段划分参考家族企业治理的通用实践，不是固定时间表。企业规模、行业与家庭结构不同，节奏会有显著差异。</p>
    </div>

    <div style="margin-top:56px;">
      <div class="section-head">
        <div><p class="eyebrow">Research</p><h2>传承专题研究</h2></div>
        <div><p class="lede">从观念、制度到具体操作，逐篇解决传承中的关键问题。</p></div>
      </div>
      <div class="article-catalog">
        %(rows)s
      </div>
    </div>

    <div class="chart-panel" style="margin-top:56px;">
      <div class="section-head">
        <div><p class="eyebrow">Asset Boundary</p><h2 style="font-size:clamp(22px,2.4vw,28px);">企业资产与家庭资产要分开</h2></div>
        <div><p class="lede">传承规划中常被忽视的问题不是税率，而是资产混同与对外担保。先划清边界，再谈分配。</p></div>
      </div>
      <figure class="chart-figure">
        <img src="../assets/svg/chart-asset-allocation.svg" alt="家族资产结构示意：企业股权、房产、金融资产、保险与信托、现金" width="800" height="460" loading="lazy">
        <figcaption><span><b>图 2</b>　家族资产结构（示意）</span><span>提示：比例仅为示意，不构成资产配置建议</span></figcaption>
      </figure>
    </div>

    <div style="margin-top:56px;">
      <p class="eyebrow">FAQ</p>
      <h2 style="margin-bottom:18px;">常见问题</h2>
      <div class="faq-list">%(faq)s</div>
    </div>

    <div class="tool-disclaimer" style="margin-top:40px;">
      <strong>重要提示：</strong>本站传承栏目为研究性内容，不构成针对任何个人或家庭的法律、税务或投资意见。股权设计、遗嘱、信托与跨境安排涉及重大权益，应聘请具备执业资质的律师、税务师与财务顾问，结合家庭实际情况设计方案。
    </div>
  </div>
</section>
""" % {"stages": stage_html, "rows": "".join(article_row("succession", s, i + 1) for i, s in enumerate(SUCCESSION)), "faq": faq_html}

    extra = """
<style>
.faq-list{border-top:1px solid var(--line-strong);}
.faq-item{border-bottom:1px solid var(--line);background:var(--paper);}
.faq-item summary{cursor:pointer;padding:16px 20px;font-size:14.5px;font-weight:500;list-style:none;display:flex;justify-content:space-between;gap:16px;align-items:center;}
.faq-item summary::-webkit-details-marker{display:none;}
.faq-item summary::after{content:"+";font-family:var(--font-serif);color:var(--gold);font-size:18px;line-height:1;flex:none;}
.faq-item[open] summary::after{content:"−";}
.faq-item[open] summary{color:var(--gold);}
.faq-body{padding:0 20px 18px;max-width:78ch;}
.faq-body p{font-size:13.5px;line-height:1.9;color:var(--muted);margin:0;}
</style>
"""
    return shell("家族企业与代际传承", "家族企业代际传承研究：提前规划、制度化经营、接班人培养、股权与控制权、家族治理、资产边界、文化传承与交接过渡。",
                 "succession/index.html", body, 1, "succession", extra_head=extra)


def build_tools_index():
    cards = "".join(
        """
<a class="tool-card" href="%(slug)s.html">
  <span class="tool-card__tag">%(tag)s</span>
  <span class="tool-card__icon">%(icon)s</span>
  <div><h3>%(title)s</h3><p>%(short)s</p></div>
</a>""" % {"slug": t["slug"], "tag": t["tag"], "icon": icon(t["icon"]), "title": esc(t["title"]), "short": esc(t["short"])}
        for t in TOOLS
    )
    body = page_head(
        "创业工具箱",
        "六个不需要注册、不需要上传数据的原生计算工具。用于把研究结论代入数字，检查资金、盈亏、利润与可行性。所有数据仅保存在你的浏览器。",
        [("创业工具箱", None)],
        "Toolkit · 07",
        ["<b>6</b> 个交互工具", "本地计算 · 不上传数据", "支持保存与打印"],
    ) + """
<section class="section">
  <div class="wrap">
    <div class="tool-grid">%(cards)s</div>

    <div class="mission-grid" style="margin-top:60px;">
      <div>
        <p class="eyebrow">How To Use</p>
        <h2 style="font-size:clamp(24px,2.6vw,32px);">工具不能替你决策，<br>但能暴露假设</h2>
      </div>
      <div class="mission-copy">
        <p>所有输入都是你的假设。工具的价值不在于给出一个精确答案，而在于让你看到：当售价下降 10%%、获客成本上升 30%%、回款延迟两个月时，生意是否还成立。</p>
        <p>建议顺序：先用“项目综合评分器”做初筛，再用“启动资金计算器”看清投入，接着用“盈亏平衡”和“利润测算”验证经济性，最后用“可行性检查清单”逐项落实证据。商业模式画布用于梳理整体逻辑。</p>
      </div>
    </div>

    <div class="principle-grid" style="margin-top:34px;">
      <div class="principle"><span class="no">01</span><h3>数据只留在本地</h3><p>工具使用浏览器 localStorage 保存，不上传任何服务器，也不收集个人信息。</p></div>
      <div class="principle"><span class="no">02</span><h3>结果是区间思维</h3><p>建议用保守、基准、乐观三组假设分别计算，而不是相信单一数字。</p></div>
      <div class="principle"><span class="no">03</span><h3>不构成投资建议</h3><p>评分与测算仅用于个人决策辅助，不预测收益，也不构成投资、法律或税务意见。</p></div>
      <div class="principle"><span class="no">04</span><h3>可以打印与讨论</h3><p>每个工具都支持打印，便于与合伙人、家人或顾问一起讨论假设。</p></div>
    </div>

    <div class="tool-disclaimer" style="margin-top:34px;">
      <strong>计算口径说明：</strong>金额单位均为人民币元，比例为百分比。所有默认值仅为演示，不代表任何行业平均水平。盈亏平衡与利润测算未考虑税费、折旧、利息与一次性投入，实际经营应以完整财务报表为准。
    </div>
  </div>
</section>
""" % {"cards": cards}
    return shell("创业工具箱", "6 个免费创业计算工具：项目综合评分、启动资金、盈亏平衡、利润测算、可行性检查清单与商业模式画布，本地运行、支持保存。",
                 "tools/index.html", body, 1, "tools")


def build_tool_pages():
    metas = {
        "project-score": ("创业项目综合评分器", "从市场需求、启动资金、技术门槛、竞争强度、复购能力、现金流、长期发展与传承价值八个维度评估创业想法，实时生成评分与短板分析。"),
        "startup-budget": ("创业启动资金计算器", "计算场地、设备、人员、原材料、营销、证照与流动资金，估算创业真实启动资金与建议储备金。"),
        "break-even": ("盈亏平衡计算器", "输入固定成本、单位售价与单位变动成本，计算保本销量、保本销售额与单位贡献毛利，并展示公式。"),
        "profit-calculator": ("企业利润测算器", "根据月销售额、产品成本、人员、租金、营销与其他费用，测算毛利、营业利润与利润率。"),
        "feasibility-checklist": ("创业可行性检查清单", "八类三十项创业验证事项，覆盖客户、市场、竞争、产品、供应商、资金、合规与风险，自动保存进度。"),
        "business-canvas": ("商业模式画布", "用九宫格梳理客户细分、价值主张、渠道、客户关系、收入、资源、业务、伙伴与成本，支持本地保存与打印。"),
    }
    for t in TOOLS:
        src = SRC / "tools" / (t["slug"] + ".html")
        if not src.exists():
            continue
        body = src.read_text(encoding="utf-8")
        title, desc = metas[t["slug"]]
        extra_scripts = '<script src="../assets/js/tools.js" defer></script>'
        jsonld = {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": title,
            "description": desc,
            "applicationCategory": "BusinessApplication",
            "operatingSystem": "Any",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CNY"},
            "url": SITE_BASE + "tools/" + t["slug"] + ".html",
        }
        (ROOT / "tools" / (t["slug"] + ".html")).write_text(
            shell(title, desc, "tools/%s.html" % t["slug"], body, 1, "tools",
                  extra_scripts=extra_scripts, jsonld=jsonld),
            encoding="utf-8",
        )


# ---------------------------------------------------------------------------
# 首页
# ---------------------------------------------------------------------------
def home_industry_grid():
    return "".join(
        """
<a class="industry-card reveal" href="industries/%(slug)s.html">
  <div class="industry-card__top"><span class="industry-card__no">%(no)s</span><span class="industry-card__arrow">↗</span></div>
  <div class="industry-card__art"><img src="%(image)s" alt="%(alt)s" loading="lazy" width="640" height="400"></div>
  <h3>%(title)s</h3>
  <p>%(summary)s</p>
  <div class="industry-card__meta"><span>%(tags)s</span><b>%(min)s 分钟</b></div>
</a>"""
        % {
            "slug": ind["slug"], "no": ind.get("no", ""),
            "image": ind.get("image", "assets/images/hero-industry.jpg"),
            "alt": esc(ind.get("image_alt", ind["title"])),
            "title": esc(ind["title"]), "summary": esc(ind.get("short_summary", ind.get("summary", ""))),
            "tags": esc(" · ".join(ind.get("tags", [])[:2])),
            "min": ind.get("reading") or reading_minutes(ind),
        }
        for ind in INDUSTRIES
    )


def home_project_grid(slugs):
    cards = []
    for i, slug in enumerate(slugs):
        p = next((x for x in PROJECTS if x["slug"] == slug), None)
        if not p:
            continue
        cards.append(
            """
<a class="project-card reveal" href="projects/%(slug)s.html">
  <div class="project-card__top"><span class="project-card__no">PROJECT %(no)02d</span><span class="tag tag--gold">%(ind)s</span></div>
  <h3>%(title)s</h3>
  <p>%(summary)s</p>
  <div class="project-card__facts">
    <div><span>启动资金（估算）</span><b>%(capital)s</b></div>
    <div><span>适合阶段</span><b>%(stage)s</b></div>
  </div>
</a>"""
            % {
                "slug": p["slug"], "no": i + 1, "ind": esc(p.get("industry_title", "")),
                "title": esc(p["title"]), "summary": esc(p.get("summary", "")),
                "capital": esc(p.get("capital", "见报告")), "stage": esc(p.get("stage", "")),
            }
        )
    return "".join(cards)


def home_tool_grid():
    return "".join(
        """
<a class="tool-card" href="tools/%(slug)s.html">
  <span class="tool-card__icon">%(icon)s</span>
  <div><h3>%(title)s</h3><p>%(short)s</p></div>
</a>""" % {"slug": t["slug"], "icon": icon(t["icon"]), "title": esc(t["title"]), "short": esc(t["short"])}
        for t in TOOLS
    )


def home_latest(limit=6):
    rows = []
    combined = sorted(ALL_ARTICLES, key=lambda x: x[1].get("date", ""), reverse=True)[:limit]
    for kind, it in combined:
        href = "%s/%s.html" % (KIND_DIR[kind], it["slug"])
        rows.append(
            """
<a class="article-row" href="%(href)s">
  <span class="date">%(date)s</span>
  <div><h3>%(title)s</h3><p>%(summary)s</p></div>
  <span class="cat">%(cat)s<span class="arrow">→</span></span>
</a>""" % {
                "href": href, "date": esc(it.get("date", UPDATED)), "title": esc(it["title"]),
                "summary": esc(it.get("summary", "")), "cat": KIND_LABEL[kind],
            }
        )
    return "".join(rows)


def home_policies(limit=6):
    return "".join(
        """
<a class="policy-item" href="%(url)s" target="_blank" rel="noopener noreferrer">
  <span class="source">%(org)s</span>
  <h3>%(title)s</h3>
  <span class="date">%(date)s · 核查 %(check)s</span>
</a>""" % {"url": url, "org": esc(org), "title": esc(title), "date": esc(date), "check": UPDATED_LABEL}
        for org, title, desc, url, date in POLICIES[:limit]
    )


def home_roadmap():
    steps = [
        ("01", "确定方向", "用需求、能力与资金三重筛选，保留 2–3 个候选方向。", "guides/how-to-find-direction.html"),
        ("02", "验证客户", "完成 20 次深度访谈，拿到真实报价与预付款。", "guides/validate-demand.html"),
        ("03", "跑通首单", "用最小交付验证价格、成本与回款，而不是先做产品。", "guides/first-paying-customer.html"),
        ("04", "稳定现金流", "测算盈亏平衡，控制账期与库存，保留 6 个月现金。", "guides/cashflow-management.html"),
        ("05", "建立系统", "把销售、交付、财务写成流程，培养第一个负责人。", "management/organization-structure.html"),
        ("06", "长期经营", "沉淀品牌、客户与组织资产，启动传承规划。", "succession/why-plan-early.html"),
    ]
    return "".join(
        """
<a class="roadmap-step reveal" href="%(href)s">
  <span class="no">STEP %(no)s</span>
  <h3>%(title)s</h3>
  <p>%(desc)s</p>
</a>""" % {"href": href, "no": no, "title": title, "desc": desc}
        for no, title, desc, href in steps
    )


def home_assets():
    items = [
        ("客户资产", "可重复触达、愿意复购的客户关系与真实口碑。"),
        ("品牌资产", "在细分领域被优先想起的理由，以及长期积累的信任。"),
        ("组织资产", "能独立做决定的负责人、流程与协作习惯。"),
        ("知识资产", "工艺、数据、方法论与失败记录构成的经验库。"),
        ("供应网络", "稳定、可替代、共同成长的供应商与渠道伙伴。"),
        ("资本与信用", "健康的现金流、银行信用与可长期合作的资本。"),
    ]
    return "".join(
        '<div class="asset-item"><h3>%s</h3><p>%s</p></div>' % (esc(a), esc(b)) for a, b in items
    )


def home_succession_stages():
    stages = [
        ("01", "创始人阶段", "提前 5–10 年梳理股权、资产边界与制度。", "succession/why-plan-early.html"),
        ("02", "子女参与", "从基层与外部岗位开始，用成绩建立合法性。", "succession/next-generation-readiness.html"),
        ("03", "共同经营", "明确权责，引入职业经理人与家族治理。", "succession/professional-managers.html"),
        ("04", "正式交接", "控制权、文化与创始人退出同步完成。", "succession/handover-transition.html"),
    ]
    return "".join(
        """
<a class="succession-stage" href="%(href)s">
  <span class="stage-no">0%(n)s</span>
  <div><h3>%(title)s</h3><p>%(desc)s</p></div>
  <span class="arrow">→</span>
</a>""" % {"href": href, "n": n, "title": title, "desc": desc}
        for n, title, desc, href in stages
    )


def build_home():
    src = (SRC / "home.html").read_text(encoding="utf-8")
    featured = next(x for x in INDUSTRIES if x["slug"] == "manufacturing")
    reports = [x for x in INDUSTRIES if x["slug"] in ("ai-services", "elderly-care", "agriculture")]
    report_list = "".join(
        """
<div class="report-item">
  <div class="kicker">%(tag)s</div>
  <h4><a href="industries/%(slug)s.html">%(title)s</a></h4>
  <p>%(short)s</p>
</div>""" % {"tag": esc(r.get("tags", ["研究"])[0]), "slug": r["slug"], "title": esc(r["title"]), "short": esc(r.get("short_summary", ""))}
        for r in reports
    )
    report_html = """
<div class="report-feature reveal">
  <div class="report-feature__body">
    <p class="eyebrow">Featured Report · %(no)s</p>
    <h3><a href="industries/manufacturing.html">%(title)s：<br>从设备升级到组织能力升级</a></h3>
    <p>%(summary)s</p>
    <div class="report-feature__foot">
      <span class="badge-type badge-type--official">深度报告</span>
      <span>阅读约 %(min)s 分钟</span>
      <span>·</span>
      <span>%(tags)s</span>
      <a class="text-link" href="industries/manufacturing.html" style="margin-left:auto;">阅读报告</a>
    </div>
  </div>
  <div class="report-feature__art">
    <span class="report-feature__label">EV-R-01</span>
    <img src="%(image)s" alt="%(alt)s" loading="lazy" width="900" height="700">
  </div>
</div>
<div class="report-list">%(list)s</div>
""" % {
        "no": featured.get("no", "01"), "title": esc(featured["title"]),
        "summary": esc(featured.get("summary", "")), "min": featured.get("reading") or reading_minutes(featured),
        "tags": esc(" · ".join(featured.get("tags", [])[:2])),
        "image": featured.get("image"), "alt": esc(featured.get("image_alt", featured["title"])),
        "list": report_list,
    }

    capital_rows = [
        ("工业智能化与先进制造", "工厂 AI 改造 / 视觉检测", "15–80 万元", "6–18 个月", "项目制回款，账期较长"),
        ("人工智能与企业数字化", "AI 知识库 / 客服自动化", "8–40 万元", "3–10 个月", "订阅+实施，前期现金压力小"),
        ("银发经济与专业养老服务", "居家养老 / 适老化改造", "20–120 万元", "12–30 个月", "预付费+服务费，受资质与人力影响"),
        ("现代农业与食品供应链", "农产品深加工 / 冷链", "30–300 万元", "18–48 个月", "重资产、季节性明显"),
        ("健康食品与专业消费品", "功能食品 / 地方品牌", "20–150 万元", "12–36 个月", "库存与渠道费用占用现金"),
        ("新能源与节能环保", "工商业节能 / 储能运维", "10–100 万元", "12–30 个月", "项目制，回款依赖客户验收"),
        ("专业供应链与现代物流", "工业零部件 / 冷链配送", "20–200 万元", "12–30 个月", "垫资与账期是主要风险"),
        ("职业技能与产业人才服务", "工业技术培训 / 企业内训", "8–60 万元", "3–12 个月", "预收款，现金流相对友好"),
    ]
    capital_html = "".join(
        "<tr><td>%s</td><td>%s</td><td class='num'>%s</td><td class='num'>%s</td><td>%s</td></tr>" % tuple(esc(c) for c in row)
        for row in capital_rows
    )

    model_names = [
        ("B2B 企业服务", "business-models/b2b.html"),
        ("SaaS 订阅", "business-models/saas.html"),
        ("项目交付", "business-models/project-delivery.html"),
        ("加盟模式", "business-models/franchise.html"),
        ("供应链服务", "business-models/supply-chain-service.html"),
        ("品牌经营", "business-models/brand.html"),
        ("会员服务", "business-models/membership.html"),
        ("技术服务", "business-models/tech-service.html"),
        ("产品销售", "business-models/product-sales.html"),
        ("B2C 业务", "business-models/b2c.html"),
    ]
    model_strip = "".join(
        '<a href="%s"><span>MODEL %02d</span>%s</a>' % (href, i + 1, esc(name))
        for i, (name, href) in enumerate(model_names)
    )

    replacements = {
        "{{INDUSTRY_GRID}}": home_industry_grid(),
        "{{FEATURED_REPORT}}": report_html,
        "{{PROJECT_GRID}}": home_project_grid([
            "factory-ai-retrofit", "home-elderly-care", "agri-processing",
            "industrial-energy-saving", "industrial-parts-supply", "ai-knowledge-base",
        ]),
        "{{CAPITAL_TABLE}}": capital_html,
        "{{MODEL_STRIP}}": model_strip,
        "{{ROADMAP}}": home_roadmap(),
        "{{ASSET_LIST}}": home_assets(),
        "{{SUCCESSION_STAGES}}": home_succession_stages(),
        "{{TOOL_GRID}}": home_tool_grid(),
        "{{LATEST_ROWS}}": home_latest(6),
        "{{POLICY_ROWS}}": home_policies(6),
        "{{TOTAL_ARTICLES}}": str(len(ALL_ARTICLES)),
        "{{TOTAL_WORDS}}": "%.1f" % (TOTAL_CHARS / 10000.0),
        "{{UPDATED}}": UPDATED,
        "{{UPDATED_LABEL}}": UPDATED_LABEL,
    }
    for k, v in replacements.items():
        src = src.replace(k, v)
    jsonld = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": SITE_NAME,
        "alternateName": SITE_EN,
        "url": SITE_BASE,
        "description": SITE_DESC,
        "inLanguage": "zh-CN",
        "publisher": {"@type": "Organization", "name": SITE_NAME},
        "potentialAction": {
            "@type": "SearchAction",
            "target": SITE_BASE + "?q={search_term_string}",
            "query-input": "required name=search_term_string",
        },
    }
    home_html = shell(
        "基业长青 · 创业与传承研究院 | Enduring Ventures",
        SITE_DESC, "index.html", src, 0, "home", jsonld=jsonld,
    )
    # 首页 title 使用完整站点名
    home_html = home_html.replace(
        "<title>基业长青 · 创业与传承研究院 | Enduring Ventures · 基业长青 · 创业与传承研究院</title>",
        "<title>基业长青 · 创业与传承研究院 | Enduring Ventures</title>",
    )
    (ROOT / "index.html").write_text(home_html, encoding="utf-8")


def build_static_pages():
    for name, title, desc, current in [
        ("about.html", "关于本站与研究方法", "基业长青·创业与传承研究院的研究方法、内容标准、数据来源与免责声明。", "about"),
        ("404.html", "页面未找到", "你访问的页面不存在，可以返回首页或浏览八大行业研究。", ""),
    ]:
        src = SRC / name.replace(".html", ".html")
        if not src.exists():
            continue
        body = src.read_text(encoding="utf-8")
        body = body.replace("{{UPDATED}}", UPDATED)
        (ROOT / name).write_text(
            shell(title, desc, name, body, 0, current, og_type="website"), encoding="utf-8"
        )


# ---------------------------------------------------------------------------
# 搜索索引 / sitemap / robots
# ---------------------------------------------------------------------------
def build_search_index():
    entries = []
    for kind, items in ITEMS_BY_KIND.items():
        for it in items:
            entries.append({
                "title": it["title"],
                "url": "%s/%s.html" % (KIND_DIR[kind], it["slug"]),
                "cat": KIND_LABEL[kind],
                "desc": it.get("summary", "")[:110],
                "keywords": " ".join(it.get("tags", []) + [it.get("kicker", "")]),
            })
    for t in TOOLS:
        entries.append({
            "title": t["title"],
            "url": "tools/%s.html" % t["slug"],
            "cat": "创业工具",
            "desc": t["short"],
            "keywords": "工具 计算器 创业 " + t["title"],
        })
    for title, url, desc in [
        ("八大行业深度研究", "industries/index.html", "八个值得长期研究的行业总览与对比"),
        ("细分创业项目库", "projects/index.html", "16 个可落地的细分创业项目"),
        ("创业实操指南", "guides/index.html", "从方向验证到组织经营的 16 篇指南"),
        ("商业模式与财务分析", "business-models/index.html", "十种商业模式与十二个财务指标"),
        ("企业经营管理", "management/index.html", "组织结构、人才、绩效、财务与供应链"),
        ("家族企业与代际传承", "succession/index.html", "四阶段传承路线图与十篇专题研究"),
        ("关于本站与研究方法", "about.html", "研究方法、内容标准、数据来源与免责声明"),
    ]:
        entries.append({"title": title, "url": url, "cat": "站点导航", "desc": desc, "keywords": title})
    payload = "window.EV_SEARCH = " + json.dumps(entries, ensure_ascii=False, indent=0) + ";\n"
    (ROOT / "assets" / "js" / "search-index.js").write_text(payload, encoding="utf-8")
    return entries


def build_sitemap(pages):
    urls = []
    for path, priority in pages:
        urls.append(
            "  <url><loc>%s%s</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq>"
            "<priority>%s</priority></url>" % (SITE_BASE, path, UPDATED, priority)
        )
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + "\n".join(urls) + "\n</urlset>\n")
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")


def build_robots():
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n" % SITE_BASE,
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# 生成与检查
# ---------------------------------------------------------------------------
def generate():
    if not INDUSTRIES:
        print("! 未找到行业数据，请先写入 data/industries.json")
        return
    print("· 生成行业报告 %d 篇" % len(INDUSTRIES))
    for ind in INDUSTRIES:
        (ROOT / "industries" / (ind["slug"] + ".html")).write_text(build_article(ind, "industry"), encoding="utf-8")
    (ROOT / "industries" / "index.html").write_text(build_industries_index(), encoding="utf-8")

    print("· 生成细分项目 %d 篇" % len(PROJECTS))
    for p in PROJECTS:
        (ROOT / "projects" / (p["slug"] + ".html")).write_text(build_article(p, "project"), encoding="utf-8")
    (ROOT / "projects" / "index.html").write_text(build_projects_index(), encoding="utf-8")

    print("· 生成实操指南 %d 篇" % len(GUIDES))
    for g in GUIDES:
        (ROOT / "guides" / (g["slug"] + ".html")).write_text(build_article(g, "guide"), encoding="utf-8")
    (ROOT / "guides" / "index.html").write_text(build_guides_index(), encoding="utf-8")

    print("· 生成商业模式 %d 篇" % len(MODELS))
    for m in MODELS:
        (ROOT / "business-models" / (m["slug"] + ".html")).write_text(build_article(m, "model"), encoding="utf-8")
    (ROOT / "business-models" / "index.html").write_text(build_models_index(), encoding="utf-8")

    print("· 生成经营管理 %d 篇" % len(MANAGEMENT))
    for m in MANAGEMENT:
        (ROOT / "management" / (m["slug"] + ".html")).write_text(build_article(m, "management"), encoding="utf-8")
    (ROOT / "management" / "index.html").write_text(build_management_index(), encoding="utf-8")

    print("· 生成传承研究 %d 篇" % len(SUCCESSION))
    for s in SUCCESSION:
        (ROOT / "succession" / (s["slug"] + ".html")).write_text(build_article(s, "succession"), encoding="utf-8")
    (ROOT / "succession" / "index.html").write_text(build_succession_index(), encoding="utf-8")

    print("· 生成工具箱")
    (ROOT / "tools" / "index.html").write_text(build_tools_index(), encoding="utf-8")
    build_tool_pages()

    print("· 生成首页与静态页面")
    build_home()
    build_static_pages()

    entries = build_search_index()
    pages = [("", "1.0"), ("about.html", "0.6")]
    for kind, idx in KIND_INDEX.items():
        pages.append((idx, "0.9" if kind == "industry" else "0.8"))
    for kind, items in ITEMS_BY_KIND.items():
        for it in items:
            pages.append(("%s/%s.html" % (KIND_DIR[kind], it["slug"]), "0.8" if kind == "industry" else "0.6"))
    pages.append(("tools/index.html", "0.8"))
    for t in TOOLS:
        pages.append(("tools/%s.html" % t["slug"], "0.6"))
    build_sitemap(pages)
    build_robots()

    print("· 完成：%d 个页面，%d 条搜索索引，约 %.1f 万字" % (len(pages), len(entries), TOTAL_CHARS / 10000.0))


def check_links():
    errors = []
    html_files = [p for p in ROOT.rglob("*.html") if not {".git", "src", ".cache"} & set(p.relative_to(ROOT).parts)]
    ids_cache = {}
    for f in html_files:
        content = f.read_text(encoding="utf-8")
        ids_cache[f] = set(re.findall(r'\bid="([^"]+)"', content))
    for f in html_files:
        content = f.read_text(encoding="utf-8")
        for m in re.finditer(r'(?:href|src)="([^"]+)"', content):
            link = html.unescape(m.group(1))
            if not link or link.startswith(("http://", "https://", "mailto:", "data:", "javascript:")):
                continue
            if link.startswith("#"):
                if link[1:] and link[1:] not in ids_cache[f]:
                    errors.append("%s → 锚点 %s 不存在" % (f.relative_to(ROOT), link))
                continue
            target, _, frag = link.partition("#")
            path = (f.parent / target).resolve()
            if not path.exists():
                errors.append("%s → 文件不存在 %s" % (f.relative_to(ROOT), link))
            elif frag and path.suffix == ".html" and path in ids_cache and frag not in ids_cache[path]:
                errors.append("%s → 目标锚点缺失 %s" % (f.relative_to(ROOT), link))
    if errors:
        print("\n发现 %d 个链接问题：" % len(errors))
        for e in errors:
            print("  ✗", e)
    else:
        print("✓ 站内链接与锚点检查通过（%d 个 HTML 文件）" % len(html_files))
    return errors


if __name__ == "__main__":
    generate()
    if "--check" in sys.argv:
        check_links()