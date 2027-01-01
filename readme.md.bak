# KirinBonus.com — 香港与海外银行/券商开户福利指南

官网：[https://kirinbonus.com/](https://kirinbonus.com/)

本项目是 **KirinBonus.com** 的纯静态站点源码，汇总热门香港银行、澳门数字银行、海外券商的开户攻略与专属邀请码返现福利，并提供香港电话卡（**hahaSIM**、**CSL 储值卡**）的激活、实名与保号教程。

---

## 📊 当前收录平台与邀请码速查

| 平台名称 | 类型 | 专属邀请码 | 核心福利概览 |
| :--- | :--- | :--- | :--- |
| **众安银行 (ZA Bank)** | 香港数字银行 | `LN7258` | 持有达标返现 + 邀请码额外奖励（详情见站内卡片） |
| **澳门蚂蚁银行 (Macau)** | 澳门数字银行 | `LPBHNX8S` | 首次入金 ≥ 3,000 HKD 返 400 HKD + 阿里/小米股票奖励 |
| **平安数字银行 (PAOB)** | 香港数字银行 | `M4HIX6` | 0 门槛注册返 250 HKD + 入金额外返现与定存券 |
| **盈立证券香港** | 港美股券商 | `vf5xv` | 首次入金 ≥ 10,000 HKD 返 300 HKD + 平台额外奖励 |
| **盈立证券新加坡** | 海外综合券商 | `960j` | 首次入金 ≥ 16,000 HKD 返 300 RMB + 特斯拉碎股与券包 |
| **腾达证券 (GigaMoney)** | 港美股券商（内地 IP 可开） | `XD7NRTBL` | 入金留存达标返 400 RMB / 1 股 ANT.US |
| **复星证券（星财富）** | 港美股券商 | `UBETQ9` | 入金 ≥ 10,000 HKD 留存 30 天返 400 HKD + 一世免佣 |
| **熊猫速汇 (PandaRemit)** | 跨境汇款 | 见专属链接 | 首汇 0 手续费 + 累计汇款达标返 30 RMB |
| **汇丰银行 (HSBC 香港)** | 香港实体银行 | `VEXWQN` | 3 万 HKD 维持 6 个月返 200 HKD |
| **恒生银行 (香港)** | 香港实体银行 | `FTTJVK` | 1 万 HKD 维持 4 个月返 100 HKD |
| **FSM 丰盈全球 (香港)** | 香港券商 | `BOBPNQ` | 港股 0 平台费/0 手续费 + 基金/美股/国债优惠 |

> 具体返现金额与达标条件以站内 `site-content.js` 最新配置及各平台官方活动页为准。

---

## 📁 目录结构

```text
bankguide/
├── index.html                    # 首页（含 SEO Meta、JSON-LD、预渲染静态内容、弹窗自动水印）
├── index.css                     # 首页样式表（自 index.html 提取，便于维护与缓存）
├── hahasim.html                  # 香港电话卡 hahaSIM 激活与保号教程
├── cslsim.html                   # 香港电话卡 CSL 储值卡激活与保号教程
├── site-content.js               # 首页内容配置中心（平台卡片、邀请码、联系方式、悬浮入口）
├── activity-data.js              # 由 Excel 自动生成的实时返利表格数据
├── common.css                    # 教程页公共样式
├── version.json                  # 站点版本号清单（触发本地缓存自动强刷）
├── edgeone.json                  # EdgeOne Pages 缓存头配置
├── robots.txt                    # 搜索引擎爬虫规则与 sitemap 地址
├── sitemap.xml                   # 站点地图
├── 麒麟仔活动汇总_返现明细.xlsx   # 每月返利活动数据源表格
├── assets/                       # 图片与图标资源（含自动生成的 最新返利活动.png 等）
├── scripts/
│   ├── sync_excel.py             # 读取 Excel 自动生成 activity-data.js 与 最新返利活动.png
│   ├── sync_seo_html.mjs         # 将 site-content.js 预渲染为静态 HTML 写入 index.html
│   └── add_watermark.py          # 可选：离线/构建阶段给图片批量叠加水印的 Python 脚本
└── readme.md                     # 本说明文档
```

---

## 🔍 本次 SEO 重构内容

为了使 **KirinBonus.com** 更容易被 Google、Bing、百度等搜索引擎收录与检索，已完成以下重构：

1. **修复 `robots.txt` 与 `sitemap.xml`**：
   - 将 `robots.txt` 中指向旧域名的 `Sitemap` 修正为 `https://kirinbonus.com/sitemap.xml`，并添加 `Disallow: /scripts/` 避免收录脚本目录。
   - 统一 `sitemap.xml`、`canonical`、`og:url` 及 JSON-LD 中的域名为 `https://kirinbonus.com/`，更新 `<lastmod>`。
2. **统一品牌词为 `KirinBonus.com`**：
   - 将 `index.html`、`hahasim.html`、`cslsim.html` 及 `site-content.js` 中遗留的旧品牌词统一替换为 `KirinBonus.com`。
   - 覆盖 `<title>`、`author`、`og:site_name`、`og:title`、`twitter:title`、`WebSite.alternateName`、`Organization.name` 与图片 `alt`/`title`。
3. **首页静态预渲染（解决纯 JS 渲染难收录问题）**：
   - 原先 `index.html` 的页头、11 张平台卡片与联系方式完全依赖 `site-content.js` 在浏览器端动态生成，不执行 JS 的爬虫只能看到空容器。
   - 新增 [`scripts/sync_seo_html.mjs`](scripts/sync_seo_html.mjs)，直接将 `site-content.js` 的内容预渲染进 `index.html`，让搜索引擎和社交分享卡片无需运行 JS 即可抓取完整内容。
4. **完善结构化数据（JSON-LD）与内链**：
   - `index.html`：`WebSite`、`FAQPage`（并在页面内增加对应的可见 FAQ 区块）、覆盖全部 11 个平台与两篇电话卡教程的 `ItemList`，以及可见的香港电话卡快捷入口。
   - `hahasim.html`、`cslsim.html`：补充 `BreadcrumbList` 面包屑结构化数据、`twitter:image` 与规范化的 `Article.publisher`；修正 favicon 的 `type="image/jpeg"`。
5. **修复细节问题**：
   - 修正 `site-content.js` 中「无 CSR 要求」笔误为「无 CRS 要求」。
   - 为外链补充 `rel="noopener noreferrer"`，提升安全性与规范性。

---

## 🛠️ 日常维护与使用说明

### 1. 每月更新返利表格与一览图（推荐一键同步）
修改 [`麒麟仔活动汇总_返现明细.xlsx`](麒麟仔活动汇总_返现明细.xlsx) 后执行：

```bash
python scripts/sync_excel.py --sync-site
```

该命令会自动完成：
1. 生成 `activity-data.js`（供首页弹窗「实时表格」直接渲染，支持一键复制邀请码与平铺水印）；
2. 生成高清 `assets/最新返利活动.png`（供弹窗「一览图 / 下载」展示并由前端自动叠加水印）；
3. 自动调用 `node scripts/sync_seo_html.mjs --bump-version --update-sitemap` 同步预渲染 HTML、递增版本号与更新 `sitemap.xml`。

### 2. 修改首页活动卡片 / 邀请码 / 样式
只需编辑 [`site-content.js`](site-content.js)（或 `index.css` / `assets/最新返利活动.png`），然后执行以下命令同步预渲染 SEO 静态 HTML、自动递增版本号（触发访客浏览器强制拉取最新页面）并更新 `sitemap.xml` 日期：

```bash
node scripts/sync_seo_html.mjs --bump-version --update-sitemap
```

> 每次上线新内容建议都带上 `--bump-version`：它会同步更新 `version.json`、`SITE_VERSION` 及各静态资源的 `?v=` 参数。老访客即使本地缓存了旧版 HTML/CSS/JS，打开页面时也会自动检测 `version.json` 并执行一次强制刷新（页面底部也提供「强制刷新缓存」按钮）。

### 2. 图片水印说明（两种模式任选）

#### 方式 A：前端自动水印（当前默认，无需提前跑脚本）
- 首页「本月活动一图流」弹窗打开时，自动通过 `<canvas>` 为 `./assets/最新返利活动.png` 叠加斜向平铺的 `KirinBonus.com` 水印。
- 点击「⬇ 下载图片」下载的也是带水印的 PNG。
- 以后每月更新表格图，**只需直接覆盖 `assets/最新返利活动.png` 并部署**即可，无需手动处理图片。
- 如需调整文字、透明度或角度，修改 `index.html` 中的 `WATERMARK_CONFIG`。

#### 方式 B：构建阶段/本地脚本水印（如需保护图片直链）
如果你希望直接访问 `/assets/最新返利活动.png` 原始 URL 也带水印，可使用 [`scripts/add_watermark.py`](scripts/add_watermark.py)（需要 Python + Pillow）：

```bash
# 直接覆盖原图
python3 scripts/add_watermark.py assets/最新返利活动.png --in-place

# 输出为新文件并自定义参数
python3 scripts/add_watermark.py assets/其他图片.png -o assets/输出.png -t "KirinBonus.com" --opacity 0.12 --angle 22 --color "#334155"

# 改为右下角水印
python3 scripts/add_watermark.py assets/其他图片.png --mode corner --opacity 0.35
```

> 若在 EdgeOne 构建命令中启用了脚本直接改写原图，请移除 `index.html` 中的 `applyWatermarkToPreview()`，避免双层水印。

---

## 🚀 EdgeOne Pages 部署与搜索引擎提交

### 1. EdgeOne Pages 配置
- **框架预设**：无框架 / 纯静态站点
- **构建命令**：
  - 仅同步 SEO 静态 HTML：`node scripts/sync_seo_html.mjs`
  - 若需同时给原图加水印：`node scripts/sync_seo_html.mjs && python3 scripts/add_watermark.py assets/最新返利活动.png --in-place`
  - 如在本地执行过同步且使用前端自动水印，构建命令也可留空。
- **输出目录**：`.`（根目录）

### 2. 部署后必做的搜索引擎收录动作
1. **Google Search Console**：添加资源 `https://kirinbonus.com/`（推荐 DNS TXT 验证），提交 `https://kirinbonus.com/sitemap.xml`，并对首页、`hahasim.html`、`cslsim.html` 请求编入索引。
2. **Bing Webmaster Tools**：可直接从 Google Search Console 一键导入，并确认 `sitemap.xml` 状态正常。
3. **百度搜索资源平台**：验证 `kirinbonus.com` 所有权，提交 `https://kirinbonus.com/sitemap.xml`，开启普通收录。
4. **外链与品牌词建设**：在 Telegram 频道、知乎/公众号/X/GitHub 等个人主页统一使用 `KirinBonus.com` 作为锚文本链接到首页，可显著加速品牌词排名。

---

## 📞 联系方式

- **Telegram**：[@KirinChew](https://t.me/KirinChew)
- **微信**：`KirinChew`

---

> **⚠️ 友情提示与免责声明**：
> 1. 注册及首次入金前请务必确认已正确填入对应平台的专属邀请码，以确保奖励正常发放。
> 2. 各银行、券商开户政策及返现活动会不定期调整，请以官方最新规则为准。
> 3. 本站仅作开户信息整理与经验分享，不构成任何投资建议。
