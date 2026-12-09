# -*- coding: utf-8 -*-
"""生成站内原创 SVG 图表与 favicon。零依赖，运行：python scripts/make_svgs.py"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "assets" / "svg"
IMG = ROOT / "assets" / "images"
SVG.mkdir(parents=True, exist_ok=True)
IMG.mkdir(parents=True, exist_ok=True)

NAVY = "#0b1d2e"
NAVY2 = "#16324a"
GOLD = "#a97f3c"
GOLD2 = "#c3a064"
CREAM = "#fbf8f2"
LINE = "#d9d0c0"
MUTED = "#6b7a86"
GREEN = "#3d6b55"
FONT = "Georgia, 'Songti SC', 'Noto Serif SC', serif"
SANS = "'PingFang SC', 'Microsoft YaHei', sans-serif"


def wrap(body, w=800, h=460, title=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}">
<title>{title}</title>
<rect width="{w}" height="{h}" fill="{CREAM}"/>
{body}
</svg>
'''


def head(title, sub=""):
    s = f'<text x="40" y="46" font-family="{FONT}" font-size="20" fill="{NAVY}">{title}</text>'
    if sub:
        s += f'<text x="40" y="68" font-family="{SANS}" font-size="10.5" fill="{MUTED}">{sub}</text>'
    return s


def note(text, y=440, x=40):
    return f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="9.5" fill="{MUTED}">{text}</text>'


def chart_opportunity_map():
    b = [head("八行业机会地图", "横轴：需求确定性　纵轴：能力与资金门槛　气泡：研究关注度（示意）")]
    b.append(f'<line x1="80" y1="370" x2="740" y2="370" stroke="{LINE}" stroke-width="1"/>')
    b.append(f'<line x1="80" y1="100" x2="80" y2="370" stroke="{LINE}" stroke-width="1"/>')
    b.append(f'<text x="720" y="392" font-family="{SANS}" font-size="9.5" fill="{MUTED}">需求确定性 →</text>')
    b.append(f'<text x="62" y="112" font-family="{SANS}" font-size="9.5" fill="{MUTED}" transform="rotate(-90 62 112)">门槛 →</text>')
    for x, label in [(200, "低"), (400, "中"), (600, "高")]:
        b.append(f'<line x1="{x}" y1="366" x2="{x}" y2="374" stroke="{LINE}"/>')
        b.append(f'<text x="{x}" y="388" text-anchor="middle" font-family="{SANS}" font-size="9" fill="{MUTED}">{label}</text>')
    for y, label in [(150, "高"), (250, "中"), (340, "低")]:
        b.append(f'<line x1="76" y1="{y}" x2="84" y2="{y}" stroke="{LINE}"/>')
        b.append(f'<text x="70" y="{y+3}" text-anchor="end" font-family="{SANS}" font-size="9" fill="{MUTED}">{label}</text>')
    pts = [
        (190, 300, 16, "养老照护", "elderly"), (250, 330, 14, "健康食品", "food"),
        (300, 280, 15, "农业加工", "agri"), (340, 240, 16, "供应链物流", "supply"),
        (420, 210, 17, "职业技能", "edu"), (500, 250, 15, "工业节能", "energy"),
        (560, 180, 18, "AI 企业服务", "ai"), (610, 150, 17, "智能制造", "mfg"),
    ]
    for x, y, r, label, _ in pts:
        b.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{GOLD}" fill-opacity="0.18" stroke="{GOLD}" stroke-width="1.2"/>')
        b.append(f'<circle cx="{x}" cy="{y}" r="3" fill="{NAVY}"/>')
        b.append(f'<text x="{x}" y="{y-r-8}" text-anchor="middle" font-family="{SANS}" font-size="10" fill="{NAVY2}">{label}</text>')
    b.append(f'<rect x="560" y="86" width="180" height="46" fill="none" stroke="{LINE}"/>')
    b.append(f'<text x="572" y="104" font-family="{SANS}" font-size="9" fill="{MUTED}">位置为研究判断，不是市场数据。</text>')
    b.append(f'<text x="572" y="120" font-family="{SANS}" font-size="9" fill="{MUTED}">气泡大小为关注度示意。</text>')
    b.append(note("来源：本站八行业研究框架（2026）。坐标为主观判断，仅用于比较，不构成投资建议。"))
    return wrap("".join(b), title="八行业机会地图")


def chart_longterm_assets():
    b = [head("六大长期资产", "可以持续积累、并随时间增值的经营资产（研究框架）")]
    items = [
        ("客户信任", 0.92, "复购与转介绍"),
        ("组织能力", 0.84, "流程与人才梯队"),
        ("数据与知识", 0.78, "工艺、案例、配方"),
        ("品牌资产", 0.70, "认知与溢价"),
        ("供应网络", 0.64, "渠道与替代能力"),
        ("现金与信用", 0.58, "抗风险与融资"),
    ]
    y = 110
    for name, v, desc in items:
        b.append(f'<text x="40" y="{y+14}" font-family="{SANS}" font-size="12" fill="{NAVY2}">{name}</text>')
        b.append(f'<rect x="140" y="{y}" width="470" height="18" fill="#f0e9dc"/>')
        b.append(f'<rect x="140" y="{y}" width="{470*v:.0f}" height="18" fill="{GOLD}" fill-opacity="{0.35+0.45*v:.2f}"/>')
        b.append(f'<text x="626" y="{y+13}" font-family="{SANS}" font-size="10" fill="{MUTED}">{desc}</text>')
        y += 48
    b.append(note("说明：条形长度表示“可积累程度”的研究判断，不是财务估值。"))
    return wrap("".join(b), title="六大长期资产")


def chart_industry_compare():
    b = [head("八行业启动资金与回本周期", "区间为研究估算，仅用于量级比较；实际取决于城市、规模与模式")]
    rows = [
        ("智能制造", 20, 50, "6–15 个月"),
        ("AI 企业服务", 8, 25, "6–14 个月"),
        ("银发经济", 15, 100, "12–36 个月"),
        ("现代农业", 30, 120, "18–36 个月"),
        ("健康食品", 20, 80, "18–36 个月"),
        ("新能源节能", 20, 100, "10–30 个月"),
        ("供应链物流", 30, 300, "12–48 个月"),
        ("职业教育", 8, 60, "3–18 个月"),
    ]
    maxv = 300
    y = 100
    for name, lo, hi, cycle in rows:
        b.append(f'<text x="40" y="{y+12}" font-family="{SANS}" font-size="11" fill="{NAVY2}">{name}</text>')
        x0 = 150 + lo / maxv * 440
        w = max(6, (hi - lo) / maxv * 440)
        b.append(f'<line x1="150" y1="{y+9}" x2="590" y2="{y+9}" stroke="#eee7da"/>')
        b.append(f'<rect x="{x0:.0f}" y="{y}" width="{w:.0f}" height="18" fill="{GOLD}" fill-opacity="0.55"/>')
        b.append(f'<text x="600" y="{y+13}" font-family="{SANS}" font-size="9.5" fill="{MUTED}">{lo}–{hi} 万 · {cycle}</text>')
        y += 38
    b.append(note("来源：本站各行业报告“创业投资门槛”章节的研究估算区间（2026），非官方统计。"))
    return wrap("".join(b), w=800, h=430, title="八行业启动资金与回本周期")


def chart_value_chain():
    b = [head("产业链结构：以制造与服务为例", "上游资源 → 中游交付 → 下游客户；旁侧为支撑服务")]
    boxes = [
        (40, 130, "上游", "原料 · 设备\n技术 · 资质", NAVY2, "#ffffff"),
        (300, 130, "中游", "加工 · 集成\n服务 · 运营", GOLD, "#ffffff"),
        (560, 130, "下游", "企业 · 渠道\n家庭 · 政府", NAVY2, "#ffffff"),
    ]
    for x, y, title, body, color, txt in boxes:
        b.append(f'<rect x="{x}" y="{y}" width="200" height="110" fill="{color}"/>')
        b.append(f'<text x="{x+20}" y="{y+32}" font-family="{FONT}" font-size="15" fill="{txt}">{title}</text>')
        for i, line in enumerate(body.split("\n")):
            b.append(f'<text x="{x+20}" y="{y+60+i*18}" font-family="{SANS}" font-size="11" fill="{txt}" opacity="0.92">{line}</text>')
    for x in (240, 500):
        b.append(f'<path d="M{x+6} 185 L{x+50} 185" stroke="{MUTED}" stroke-width="1.2"/>')
        b.append(f'<path d="M{x+44} 180 L{x+52} 185 L{x+44} 190" fill="none" stroke="{MUTED}" stroke-width="1.2"/>')
    supports = ["物流仓储", "检测认证", "金融保险", "信息服务"]
    x = 40
    for s in supports:
        b.append(f'<rect x="{x}" y="290" width="160" height="42" fill="none" stroke="{LINE}"/>')
        b.append(f'<text x="{x+80}" y="316" text-anchor="middle" font-family="{SANS}" font-size="10.5" fill="{MUTED}">{s}</text>')
        x += 180
    b.append(f'<text x="40" y="360" font-family="{SANS}" font-size="9.5" fill="{MUTED}">中游利润来自“差价 + 服务费 + 资金效率”；只做信息撮合容易被平台替代。</text>')
    b.append(note("来源：本站行业研究框架。结构为通用示意，不同行业环节名称与数量不同。"))
    return wrap("".join(b), title="产业链结构示意图")


def chart_lifecycle():
    b = [head("企业生命周期与经营重点", "不同阶段的瓶颈不同，用同一套方法管理所有阶段通常无效")]
    b.append(f'<path d="M60 330 C160 320 180 250 260 240 C360 228 360 160 470 150 C580 140 620 120 720 110" fill="none" stroke="{NAVY}" stroke-width="2"/>')
    stages = [(110, "验证", "找到付费客户"), (250, "生存", "现金流为正"), (400, "增长", "流程与团队"), (560, "成熟", "效率与治理"), (690, "传承", "权责交接")]
    for x, name, desc in stages:
        b.append(f'<line x1="{x}" y1="100" x2="{x}" y2="370" stroke="{LINE}" stroke-dasharray="3 4"/>')
        b.append(f'<circle cx="{x}" cy="{330 if x<200 else 250 if x<330 else 180 if x<500 else 135 if x<640 else 118}" r="4" fill="{GOLD}"/>')
        b.append(f'<text x="{x}" y="92" text-anchor="middle" font-family="{FONT}" font-size="13" fill="{NAVY}">{name}</text>')
        b.append(f'<text x="{x}" y="392" text-anchor="middle" font-family="{SANS}" font-size="9.5" fill="{MUTED}">{desc}</text>')
    b.append(note("说明：曲线为概念示意，不代表任何企业的实际增长路径。"))
    return wrap("".join(b), title="企业生命周期")


def chart_investment():
    b = [head("启动资金结构（教学示意）", "以服务型小企业为例：一次性投入与流动资金各占一部分")]
    segs = [
        ("场地与押金", 22, GOLD),
        ("设备与工具", 20, NAVY2),
        ("首批库存", 16, GREEN),
        ("人力储备", 18, "#8a6a3f"),
        ("营销与证照", 8, "#b9a98f"),
        ("流动资金", 16, "#5b7285"),
    ]
    x = 60
    total_w = 620
    for name, pctv, color in segs:
        w = total_w * pctv / 100
        b.append(f'<rect x="{x:.0f}" y="130" width="{w:.0f}" height="46" fill="{color}"/>')
        b.append(f'<text x="{x+w/2:.0f}" y="158" text-anchor="middle" font-family="{SANS}" font-size="10.5" fill="#fff">{pctv}%</text>')
        x += w
    y = 220
    for i, (name, pctv, color) in enumerate(segs):
        col = i % 3
        row = i // 3
        lx = 60 + col * 220
        ly = 230 + row * 34
        b.append(f'<rect x="{lx}" y="{ly}" width="10" height="10" fill="{color}"/>')
        b.append(f'<text x="{lx+18}" y="{ly+10}" font-family="{SANS}" font-size="10.5" fill="{NAVY2}">{name}　{pctv}%</text>')
    b.append(f'<text x="60" y="330" font-family="{SANS}" font-size="9.5" fill="{MUTED}">比例仅为教学示例，不代表任何行业平均水平。实际结构随模式差异很大。</text>')
    b.append(note("建议：先确定“达到盈亏平衡前需要垫多少现金”，再决定设备与场地投入。"))
    return wrap("".join(b), title="启动资金结构示意")


def chart_business_model():
    b = [head("四种商业模式的现金流形态", "同一收入规模，现金流曲线可能完全不同（概念示意）")]
    b.append(f'<line x1="70" y1="350" x2="740" y2="350" stroke="{LINE}"/>')
    b.append(f'<line x1="70" y1="100" x2="70" y2="350" stroke="{LINE}"/>')
    b.append(f'<text x="700" y="372" font-family="{SANS}" font-size="9.5" fill="{MUTED}">时间 →</text>')
    b.append(f'<text x="54" y="110" font-family="{SANS}" font-size="9.5" fill="{MUTED}" transform="rotate(-90 54 110)">累计现金 →</text>')
    curves = [
        ("项目制", "M70 300 C180 260 220 190 300 170 C380 150 420 120 520 130 C620 140 680 120 740 110", GOLD),
        ("订阅制", "M70 330 C180 320 260 290 340 240 C430 185 520 150 620 130 C680 120 710 112 740 108", GREEN),
        ("贸易", "M70 320 C150 330 220 280 300 260 C400 235 480 230 560 200 C640 175 700 165 740 160", NAVY2),
        ("会员制", "M70 340 C150 300 200 220 280 200 C360 180 420 210 500 190 C580 170 660 150 740 140", "#8a6a3f"),
    ]
    for i, (name, d, color) in enumerate(curves):
        b.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2"/>')
        b.append(f'<text x="{560+i*0}" y="{92+i*0}" font-family="none"></text>')
    lx = 90
    for name, _, color in curves:
        b.append(f'<rect x="{lx}" y="86" width="10" height="10" fill="{color}"/>')
        b.append(f'<text x="{lx+16}" y="96" font-family="{SANS}" font-size="10" fill="{NAVY2}">{name}</text>')
        lx += 130
    b.append(f'<text x="70" y="400" font-family="{SANS}" font-size="9.5" fill="{MUTED}">项目制前期回款快但波动大；订阅制前期投入大、后期稳定；贸易与会员依赖周转与预收。</text>')
    b.append(note("概念示意，不构成财务预测。判断模式应结合毛利、获客成本、复购与账期。"))
    return wrap("".join(b), title="商业模式现金流形态")


def chart_growth_stages():
    b = [head("创业成长阶段与核心任务", "每个阶段的“关键动作”不同，过早做后期的事会浪费现金")]
    steps = [
        ("0 → 1", "验证", "20 次访谈\n付费试点", 60),
        ("1 → 10", "生存", "现金流为正\n复购出现", 230),
        ("10 → 100", "增长", "流程与团队\n渠道复制", 400),
        ("100 →", "治理", "职业经理人\n制度与传承", 570),
    ]
    for i, (num, name, desc, x) in enumerate(steps):
        h = 60 + i * 34
        y = 330 - h
        b.append(f'<rect x="{x}" y="{y}" width="150" height="{h}" fill="{GOLD}" fill-opacity="{0.22+i*0.12:.2f}" stroke="{GOLD}" stroke-opacity="0.5"/>')
        b.append(f'<text x="{x+16}" y="{y+26}" font-family="{FONT}" font-size="14" fill="{NAVY}">{name}</text>')
        b.append(f'<text x="{x+16}" y="{y+46}" font-family="{SANS}" font-size="9.5" fill="{MUTED}">{num}</text>')
        for j, line in enumerate(desc.split("\n")):
            b.append(f'<text x="{x+16}" y="{y+68+j*15}" font-family="{SANS}" font-size="9.5" fill="{NAVY2}">{line}</text>')
    b.append(note("说明：阶段划分为研究框架，不是固定时间表。多数项目在 0→1 阶段停留最久。"))
    return wrap("".join(b), title="创业成长阶段")


def chart_succession_flow():
    b = [head("家族企业传承四阶段", "控制权、经营权与文化不是同时交接，而是分阶段推进")]
    stages = [
        ("01", "创始人阶段", "提前 5–10 年\n梳理股权与制度"),
        ("02", "子女参与", "基层或外部历练\n用结果证明能力"),
        ("03", "共同经营", "授权与监督并重\n引入职业经理人"),
        ("04", "正式交接", "股权、治理、文化\n创始人退出日常"),
    ]
    x = 40
    for i, (no, name, desc) in enumerate(stages):
        b.append(f'<rect x="{x}" y="120" width="165" height="150" fill="{NAVY if i%2==0 else NAVY2}"/>')
        b.append(f'<text x="{x+18}" y="150" font-family="{FONT}" font-size="11" fill="{GOLD2}">STAGE {no}</text>')
        b.append(f'<text x="{x+18}" y="180" font-family="{FONT}" font-size="15" fill="#fff">{name}</text>')
        for j, line in enumerate(desc.split("\n")):
            b.append(f'<text x="{x+18}" y="{208+j*17}" font-family="{SANS}" font-size="9.5" fill="#c9d3da">{line}</text>')
        if i < 3:
            b.append(f'<path d="M{x+172} 195 L{x+196} 195" stroke="{GOLD}" stroke-width="1.4"/>')
            b.append(f'<path d="M{x+190} 190 L{x+198} 195 L{x+190} 200" fill="none" stroke="{GOLD}" stroke-width="1.4"/>')
        x += 190
    b.append(f'<text x="40" y="312" font-family="{SANS}" font-size="10" fill="{NAVY2}">关键判断：接班不等于必须担任 CEO。所有权、经营权与收益权可以分开安排。</text>')
    b.append(note("方法说明：阶段划分参考家族企业治理通用实践，具体节奏因家庭与企业而异。"))
    return wrap("".join(b), title="家族企业传承四阶段")


def chart_decision_flow():
    b = [head("创业决策流程", "把“要不要做”拆成可验证的门槛，而不是一次性押注")]
    nodes = [
        ("发现机会", "真实痛点 + 可接触客户"),
        ("需求验证", "访谈 / 行为 / 付费证据"),
        ("小规模试点", "最小方案 + 止损线"),
        ("经济性测算", "毛利 / CAC / 现金流"),
        ("投入或放弃", "证据支持才扩大"),
        ("定期复盘", "季度更新假设"),
    ]
    positions = [(60, 120), (300, 120), (540, 120), (540, 270), (300, 270), (60, 270)]
    for (x, y), (name, desc) in zip(positions, nodes):
        b.append(f'<rect x="{x}" y="{y}" width="180" height="76" fill="#fff" stroke="{LINE}"/>')
        b.append(f'<text x="{x+16}" y="{y+28}" font-family="{FONT}" font-size="13" fill="{NAVY}">{name}</text>')
        b.append(f'<text x="{x+16}" y="{y+50}" font-family="{SANS}" font-size="9.5" fill="{MUTED}">{desc}</text>')
    arrows = ["M240 158 L292 158", "M480 158 L532 158", "M630 196 L630 262", "M532 308 L480 308", "M300 308 L248 308"]
    for d in arrows:
        b.append(f'<path d="{d}" stroke="{GOLD}" stroke-width="1.4"/>')
        b.append(f'<path d="{d[-16:]}" fill="none"></path>')
    b.append(f'<path d="M150 270 C120 220 120 200 150 196" fill="none" stroke="{MUTED}" stroke-width="1" stroke-dasharray="4 4"/>')
    b.append(f'<text x="40" y="400" font-family="{SANS}" font-size="9.5" fill="{MUTED}">任一环节没有证据，就回到上一环；不要用“再投一点钱”替代验证。</text>')
    b.append(note("来源：本站创业方法论与实操指南（2026）。流程为通用框架，不构成投资建议。"))
    return wrap("".join(b), title="创业决策流程")


def chart_asset_allocation():
    b = [head("家族资产结构示意", "企业股权、房产、金融资产、保险与信托、现金各自承担不同功能")]
    cx, cy, r = 250, 235, 110
    segs = [("企业股权", 45, NAVY), ("房产", 22, GOLD), ("金融资产", 15, GREEN), ("保险与信托", 10, "#8a6a3f"), ("现金", 8, "#b9a98f")]
    import math
    start = -90
    for name, pctv, color in segs:
        end = start + pctv * 3.6
        a1, a2 = math.radians(start), math.radians(end)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
        large = 1 if pctv > 50 else 0
        b.append(f'<path d="M{cx} {cy} L{x1:.1f} {y1:.1f} A{r} {r} 0 {large} 1 {x2:.1f} {y2:.1f} Z" fill="{color}" fill-opacity="0.82"/>')
        start = end
    b.append(f'<circle cx="{cx}" cy="{cy}" r="48" fill="{CREAM}"/>')
    b.append(f'<text x="{cx}" y="{cy-2}" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{MUTED}">资产</text>')
    b.append(f'<text x="{cx}" y="{cy+15}" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{MUTED}">结构</text>')
    y = 150
    for name, pctv, color in segs:
        b.append(f'<rect x="470" y="{y}" width="10" height="10" fill="{color}"/>')
        b.append(f'<text x="490" y="{y+10}" font-family="{SANS}" font-size="11" fill="{NAVY2}">{name}　{pctv}%</text>')
        y += 30
    b.append(f'<text x="470" y="330" font-family="{SANS}" font-size="9.5" fill="{MUTED}">比例仅为示意，不构成资产配置建议。</text>')
    b.append(note("提示：企业资产与家庭资产应分开管理；对外担保是常被忽视的风险。"))
    return wrap("".join(b), title="家族资产结构示意")


def chart_risk_matrix():
    b = [head("创业风险矩阵", "横轴：发生概率　纵轴：影响程度；优先处理右上角风险")]
    b.append(f'<rect x="80" y="100" width="620" height="290" fill="#fff" stroke="{LINE}"/>')
    b.append(f'<line x1="390" y1="100" x2="390" y2="390" stroke="{LINE}" stroke-dasharray="4 4"/>')
    b.append(f'<line x1="80" y1="245" x2="700" y2="245" stroke="{LINE}" stroke-dasharray="4 4"/>')
    quads = [
        (120, 130, "重点预防", "高影响 · 低概率", GOLD, 0.18),
        (430, 130, "立即处理", "高影响 · 高概率", "#a4442f", 0.16),
        (120, 280, "常规监控", "低影响 · 低概率", GREEN, 0.12),
        (430, 280, "建立预案", "低影响 · 高概率", NAVY2, 0.10),
    ]
    for x, y, title, sub, color, op in quads:
        b.append(f'<rect x="{x}" y="{y}" width="250" height="95" fill="{color}" fill-opacity="{op}"/>')
        b.append(f'<text x="{x+16}" y="{y+30}" font-family="{FONT}" font-size="14" fill="{color}">{title}</text>')
        b.append(f'<text x="{x+16}" y="{y+50}" font-family="{SANS}" font-size="9.5" fill="{MUTED}">{sub}</text>')
    risks = [("现金流断裂", 610, 140), ("核心客户流失", 560, 170), ("安全/质量事故", 470, 210), ("关键人离职", 520, 290), ("价格战", 320, 300)]
    for name, x, y in risks:
        b.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{NAVY}"/>')
        b.append(f'<text x="{x+10}" y="{y+4}" font-family="{SANS}" font-size="9.5" fill="{NAVY2}">{name}</text>')
    b.append(f'<text x="380" y="410" font-family="{SANS}" font-size="9.5" fill="{MUTED}" text-anchor="middle">发生概率 →</text>')
    b.append(note("说明：风险位置为研究判断，需结合自身业务重新评估。", 436))
    return wrap("".join(b), w=800, h=450, title="创业风险矩阵")


def favicon():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
<rect width="64" height="64" fill="{NAVY}"/>
<path d="M14 46 L32 14 L50 46" fill="none" stroke="{GOLD}" stroke-width="3"/>
<path d="M21 38 H43" stroke="{GOLD}" stroke-width="2"/>
<circle cx="32" cy="14" r="2.4" fill="{GOLD2}"/>
</svg>
'''


def main():
    files = {
        "chart-opportunity-map.svg": chart_opportunity_map(),
        "chart-longterm-assets.svg": chart_longterm_assets(),
        "chart-industry-compare.svg": chart_industry_compare(),
        "chart-value-chain.svg": chart_value_chain(),
        "chart-lifecycle.svg": chart_lifecycle(),
        "chart-investment.svg": chart_investment(),
        "chart-business-model.svg": chart_business_model(),
        "chart-growth-stages.svg": chart_growth_stages(),
        "chart-succession-flow.svg": chart_succession_flow(),
        "chart-decision-flow.svg": chart_decision_flow(),
        "chart-asset-allocation.svg": chart_asset_allocation(),
        "chart-risk-matrix.svg": chart_risk_matrix(),
    }
    for name, content in files.items():
        (SVG / name).write_text(content, encoding="utf-8")
    (IMG / "favicon.svg").write_text(favicon(), encoding="utf-8")
    print("generated", len(files), "svgs + favicon")


if __name__ == "__main__":
    main()