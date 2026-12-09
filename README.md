# 基业长青 · 创业与传承研究院

**Enduring Ventures** · *Build Businesses. Create Legacies.*

一个面向长期主义者的中文商业研究站点：系统研究中国创业机会、企业经营实操与家族企业代际传承。

- 在线地址：<https://yuxinrun.github.io/enduring-ventures/>
- 技术形态：纯静态多页面站点（原生 HTML5 / CSS3 / JavaScript），无后端、无数据库、无 npm 运行时依赖
- 内容规模：8 个行业深度报告、16 个细分项目、16 篇实操指南、10 篇商业模式、12 篇经营管理、10 篇传承研究（共 72 篇长文，约 7.7 万字），6 个可交互工具
- 数据原则：官方统计标注来源与年份；成本、资金、回报均为**研究估算或教学示例**；不构成投资、法律或税务意见

---

## 一、预览

### 首页（桌面端）

![首页桌面端](docs/screenshots/home-desktop.png)

### 首页（手机端 390px）

<img src="docs/screenshots/home-mobile.png" alt="首页手机端" width="390">

### 行业研究索引

![行业研究索引](docs/screenshots/industries-index.png)

### 行业深度报告

![银发经济行业报告](docs/screenshots/industry-elderly.png)

### 创业工具箱（盈亏平衡计算器）

![盈亏平衡计算器](docs/screenshots/tool-break-even.png)

### 家族传承专题

![家族传承专题](docs/screenshots/succession-index.png)

> 以上截图均由本地运行的真实页面通过 Chrome 无头模式截取，脚本见 `scripts/make_screenshots.py`。

---

## 二、功能与栏目

| 栏目 | 路径 | 内容 |
| --- | --- | --- |
| 首页 | `index.html` | Hero、使命、长期趋势、八大行业、精选报告、细分项目、资金门槛、商业模式、路线图、六大长期资产、传承专题、工具入口、最新文章、政策资料、免责声明 |
| 行业研究 | `industries/` | 8 份深度报告，每篇覆盖 22 个维度：定义、趋势、客户、痛点、竞争、政策、产业链、模式、投资门槛、收入成本、盈利、获客、人才、风险、适配创业者、90 天验证、1–3 年路径、传承价值等 |
| 项目库 | `projects/` | 16 个可小规模起步的细分项目，含客户、门槛、启动资金、收入结构、成本、利润、失败风险、传承潜力与 90 天验证思路 |
| 实操指南 | `guides/` | 16 篇：寻找方向、市场调查、验证需求、MVP、首个付费客户、定价、渠道、留存、启动资金、现金流、单位经济、库存、合伙股权、招聘、SOP、品牌定位 |
| 商业模式 | `business-models/` | 10 种模式的经济结构 + 12 个核心财务指标（毛利率、CAC、LTV、盈亏平衡、回收期等） |
| 经营管理 | `management/` | 12 篇：组织结构、战略执行、招聘、绩效、财务、销售、供应链、质量、客户关系、知识产权、数字化、职业经理人制度 |
| 传承研究 | `succession/` | 10 篇 + 四阶段路线图：提前规划、接班人培养、家族治理、交接过渡、职业经理人、股权控制、家族宪章、资产边界、文化价值、二代创业 |
| 创业工具箱 | `tools/` | 6 个工具：项目综合评分器、启动资金计算器、盈亏平衡计算器、利润测算器、可行性检查清单、商业模式画布 |
| 关于本站 | `about.html` | 研究方法、内容标准、数据标注规则、官方来源入口、更新与勘误、免责声明 |
| 404 | `404.html` | 自定义未找到页面与站内搜索入口 |

### 交互能力

- 全站搜索弹窗（`assets/js/search-index.js`，85 条索引，支持快捷键 `Ctrl/⌘ + K`）
- 顶栏导航、移动端汉堡菜单、面包屑、文章目录、阅读进度、返回顶部
- 夜间模式（跟随本机偏好，可手动切换并记忆）
- 分类筛选（行业属性、项目所属行业、指南主题）
- 6 个工具全部在浏览器本地计算，使用 `localStorage` 保存，不上传任何数据；支持打印、重置，画布支持下载 TXT
- 相关研究、上下篇、复制链接、图片懒加载、`prefers-reduced-motion` 适配

---

## 三、目录结构

```text
enduring-ventures/
├── index.html                  # 首页（由生成器输出）
├── about.html                  # 关于本站
├── 404.html                    # 404 页面
├── sitemap.xml                 # 站点地图（构建时生成）
├── robots.txt                  # robots（构建时生成）
├── .nojekyll                   # GitHub Pages 静态直出
├── assets/
│   ├── css/
│   │   ├── main.css            # 设计令牌、布局、导航、首页、响应式
│   │   └── pages.css           # 内页、文章、工具、图表样式
│   ├── js/
│   │   ├── site.js             # 搜索、主题、导航、筛选、目录、进度
│   │   ├── tools.js            # 6 个工具的交互与本地存储
│   │   └── search-index.js     # 生成的搜索索引
│   ├── svg/                    # 12 张原创 SVG 图表
│   └── images/                 # 9 张原创封面（JPG）+ favicon + SVG 源文件
├── data/                       # 内容源（JSON）
│   ├── industries/             # 8 个行业
│   ├── projects/               # 16 个项目
│   ├── guides/                 # 16 篇指南
│   ├── models/                 # 10 篇商业模式
│   ├── management/             # 12 篇经营管理
│   └── succession/             # 10 篇传承研究
├── industries/                 # 生成的行业页面
├── projects/                   # 生成的项目页面
├── guides/                     # 生成的指南页面
├── business-models/            # 生成的商业模式页面
├── management/                 # 生成的经营管理页面
├── succession/                 # 生成的传承页面
├── tools/                      # 工具箱首页与 6 个工具页面
├── src/                        # 页面模板（首页、关于、404、工具主体）
├── scripts/
│   ├── build.py                # 零依赖生成器（内容 → 静态页面 / 搜索 / sitemap / 链接检查）
│   ├── make_svgs.py            # 生成 12 张原创 SVG 图表与 favicon
│   ├── make_covers.py          # 生成 9 张原创封面（SVG → 本地浏览器渲染 → JPG）
│   └── make_screenshots.py     # 截取真实运行截图到 docs/screenshots
├── docs/screenshots/           # README 截图
└── .github/workflows/deploy.yml# GitHub Pages 自动部署
```

---

## 四、技术栈

- **HTML5**：语义化 `header / nav / main / article / aside / footer`，每页唯一 `H1`，合理 `H2–H3`
- **CSS3**：设计令牌（CSS 变量）、Grid / Flex、`clamp()` 流式排版、暗色模式、打印样式、`prefers-reduced-motion`
- **JavaScript（原生）**：无框架、无构建步骤；搜索、筛选、主题、目录、阅读进度、工具计算
- **生成器**：Python 3.10+ 标准库（`json / pathlib / re / hashlib`），零第三方依赖
- **图片**：程序化生成 SVG → 本地 Chrome/Edge 渲染为 JPG（Pillow 转码），全部为站内原创素材
- **部署**：GitHub Pages + 官方 Actions（`configure-pages` / `upload-pages-artifact` / `deploy-pages`）

### 路径与子目录部署

站点部署在 `https://yuxinrun.github.io/enduring-ventures/` 子路径下。所有页面使用**相对路径**，无需修改根路径；`canonical`、`og:url`、`sitemap.xml`、`robots.txt` 使用配置的站点基址。

---

## 五、本地运行

### 1. 直接预览

```bash
# 在仓库根目录启动任意静态服务器
python -m http.server 8000
```

打开 <http://localhost:8000/>。不要直接双击 HTML 文件（部分浏览器会限制本地资源加载与 localStorage）。

### 2. 修改内容并重新生成

```bash
python scripts/build.py --check
```

- `build.py` 会读取 `data/**/*.json` 与 `src/` 模板，生成全部 HTML、搜索索引、`sitemap.xml`、`robots.txt`
- `--check` 额外检查站内链接与锚点，输出 `✓ 站内链接与锚点检查通过` 即表示无死链
- 构建输出：约 87 个页面、85 条搜索索引、7.7 万字

### 3. 重新生成图片与截图（可选）

```bash
python scripts/make_svgs.py          # 12 张 SVG 图表 + favicon
python scripts/make_covers.py        # 9 张封面 JPG（需要本机 Chrome/Edge）
python -m http.server 8800           # 另开终端
python scripts/make_screenshots.py   # 截图到 docs/screenshots/
```

---

## 六、部署到 GitHub Pages

### 1. 创建仓库并推送

```bash
git init
git add .
git commit -m "feat: initial enduring-ventures site"
git branch -M main
git remote add origin https://github.com/yuxinrun/enduring-ventures.git
git push -u origin main
```

### 2. 开启 Pages

1. 打开仓库 **Settings → Pages**
2. **Build and deployment → Source** 选择 **GitHub Actions**
3. 不需要选择主题，也不需要 Jekyll 构建

### 3. 自动部署

- 推送到 `main` 分支会自动触发 `.github/workflows/deploy.yml`
- 也可在 **Actions → Deploy to GitHub Pages → Run workflow** 手动触发
- 工作流权限：`contents: read`、`pages: write`、`id-token: write`
- 部署完成后访问：**<https://yuxinrun.github.io/enduring-ventures/>**

> 站点为纯静态文件，工作流只做文件校验与 artifact 上传，不执行 Node/Python 构建。生成好的 HTML 已提交在仓库中。

---

## 七、内容更新

### 新增一篇文章

1. 在对应目录新建或编辑 JSON，例如 `data/guides/guides-3.json`：

```json
{
  "items": [
    {
      "slug": "new-guide-slug",
      "title": "文章标题",
      "summary": "列表页摘要（1–2 句）",
      "tags": ["标签一", "标签二"],
      "reading": 12,
      "image": "assets/images/industry-manufacturing.jpg",
      "sections": [
        { "h": "章节标题", "p": ["段落一", "段落二"] }
      ]
    }
  ]
}
```

2. 运行 `python scripts/build.py --check`
3. 在相关文章的 `related` 中补充 slug，重新构建
4. 提交并推送，Actions 自动发布

正文支持少量 Markdown 语法：`###` 小标题、`-` / `1.` 列表、`|` 表格、`>` 引用、`**加粗**`、`[文字](链接)`、`` `代码` ``，以及 `!! 标签｜内容` 提示块。

### 修改导航、首页模块或 SEO

- 导航与页脚：`scripts/build.py` 中的 `NAV` / `footer`
- 首页模块：`src/home.html` + `scripts/build.py` 中的 `build_home()` 与各模块函数
- 标题与描述：文章 JSON 的 `title` / `summary`；站点级在 `build.py` 顶部常量

---

## 八、图片与图表

全部图片均为**站内原创**，不引用远程图片，不存在第三方图库版权问题。

| 类型 | 数量 | 位置 | 生成方式 |
| --- | --- | --- | --- |
| 原创 SVG 图表 | 12 | `assets/svg/` | `scripts/make_svgs.py`（机会地图、行业对比、产业链、生命周期、投资结构、现金流、成长阶段、传承流程、决策流程、资产结构、风险矩阵、长期资产） |
| 原创封面 | 9 | `assets/images/*.jpg` | `scripts/make_covers.py`（Hero + 8 个行业，SVG 源文件在 `assets/images/src/`） |
| 站点图标 | 1 | `assets/images/favicon.svg` | `scripts/make_svgs.py` |

图表中标注「研究判断 / 教学示意 / 不构成投资建议」；封面图注标注「Enduring Ventures 原创矢量示意图」。

---

## 九、数据来源、版权与免责声明

### 数据来源

- 宏观人口与行业数据优先引用**国家统计局、国务院、工信部、民政部、人社部、市场监管总局、国家能源局**等机构公开发布的信息，并在正文标注年份、单位与来源名称
- 政策类内容链接发布机构官网入口，并标注最后核查日期（当前为 2026-12-09）
- 启动资金、收入、成本、毛利、回本周期等，除明确标注为官方统计外，均为**研究估算或教学示例**，不代表任何具体企业或项目的实际结果
- 工具默认值仅用于演示计算逻辑，不构成对任何行业的收益预测

### 内容版权

本站文字、图表、封面与页面设计归项目作者所有。欢迎在注明来源与链接的前提下引用结论；不得将本站内容用于招商加盟、理财推广或虚假宣传。涉及具体商业决策时，请结合自身情况独立判断。

### 免责声明

本站全部内容为商业研究与教育性信息，不构成投资、法律、税务、会计或管理咨询意见，也不构成对任何项目、产品或服务的推荐。创业与投资存在本金损失风险；政策、法规、补贴与行业准入条件可能变化，请以主管部门最新发布的正式文件为准。涉及股权设计、合同、劳动用工、税务、知识产权、数据合规与家族信托等事项，请咨询具备相应执业资质的专业人士。

---

## 十、后续计划

- 增加行业报告的年度数据更新与勘误记录页
- 为项目库补充更多区域的成本样本（保持“估算”标注）
- 增加工具的计算结果导出（PDF / 图片）与多方案对比
- 补充无障碍与键盘操作的持续测试
- 视内容增长情况，引入标签聚合页与更细的站内检索排序

---

## 十一、许可

- 代码（HTML / CSS / JS / Python）：MIT License
- 文字、图表与封面：保留所有权利（转载与合作请通过仓库 Issue 联系）

项目维护：鱼心 · <https://yuxin.run>