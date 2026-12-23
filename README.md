<div align="center">

<img src="docs/hero-banner.svg" alt="World Lucky Charms（寰宇纳福）v2.3.0" width="100%" />

<br />

[![Release](https://img.shields.io/badge/Release-v2.3.0-E5B94C?style=flat-square&labelColor=121723)](https://github.com/daqi88158-ctrl/world-lucky-charms/releases)
[![CI](https://github.com/daqi88158-ctrl/world-lucky-charms/actions/workflows/validate.yml/badge.svg)](https://github.com/daqi88158-ctrl/world-lucky-charms/actions/workflows/validate.yml)
[![Antigravity](https://img.shields.io/badge/Antigravity-Strict_Validated-3FC18A?style=flat-square&labelColor=121723)](https://antigravity.google/docs/plugins)
[![WCAG](https://img.shields.io/badge/WCAG_2.1-AAA_≥11.49:1_%7C_AA_≥4.72:1-4BA3E3?style=flat-square&labelColor=121723)](docs/PALETTE_SPEC.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-EB6E5C?style=flat-square&labelColor=121723)](LICENSE)

**简体中文** · [English](docs/README.en.md) · [WCAG 色板工程手册](docs/PALETTE_SPEC.md) · [独立 CLI 主题包](docs/cli-themes/) · [更新日志](CHANGELOG.md)

</div>

---

**World Lucky Charms（寰宇纳福）** 是一套融合世界各国经典好运文化象征与「天文星图 × 极简几何烫金纹章」美学的 **Antigravity 桌面端 & CLI 全栈主题与效率插件**。提供 **5 套无界同底全天候国家主题（3 暗 + 2 明）**、**10 张分层自适应动态 SVG 壁纸**、**零外部依赖控制与校验引擎**，以及 **主题调优器 + 28 国每日好运文化签** 2 项实用内置技能。

## ✨ 5 套全天候国家主题实景展板

<img src="docs/themes-showcase.svg" alt="5 套全天候国家主题实测展板" width="100%" />

| 主题预设 | 模式 | 统一底色 / 不透明卡片 | 主强调与辅色 | Chat 四角文化纹章 | 正文 AAA / 全局最低 AA | 最佳场景 |
| :--- | :---: | :---: | :---: | :--- | :---: | :--- |
| **星夜鎏金 · 寰宇纳福** (`gilded-midnight`) | Dark | `#121723` / `#1A2233` | 暖鎏金 `#E5B94C` / 朱红 `#EB6E5C` | 盘长结 · 蓝眼 · 四叶草 · 莲花 | `11.49:1` / `4.72:1` | 主力全天候暗色 |
| **宣纸朱金 · 东方吉运** (`auspicious-ivory`) | Light | `#F6F1E7` / `#FBF8F1` | 朱砂红 `#B83227` / 鎏金 `#C59B27` | 盘长结 · 莲花 · 达拉 · 马蹄铁 | `13.42:1` / `4.76:1` | 日间暖宣长文阅读 |
| **翡翠四叶 · 凯尔特林语** (`emerald-clover`) | Dark | `#0F1A17` / `#162621` | 祖母绿 `#3FC18A` / 香槟金 `#D9B86C` | 四叶草 · 汉努之环 · 马蹄铁 · 达拉 | `11.89:1` / `4.78:1` | 深夜长续航护眼编码 |
| **爱琴蓝眼 · 地中海守护** (`aegean-nazar`) | Dark | `#0E1726` / `#162238` | 爱琴蓝 `#4BA3E3` / 琥珀金 `#E3B341` | 蓝眼 · 安卡 · 星盘 · 莲花 | `12.10:1` / `4.92:1` | 冷静深度思考与排错 |
| **极光晴雪 · 北欧晨曦** (`nordic-mist`) | Light | `#F2F6FA` / `#FFFFFF` | 峡湾蓝 `#1D5B8C` / 松石绿 `#1C6B54` | 汉努之环 · 星盘 · 达拉 · 四叶草 | `13.74:1` / `4.98:1` | 日间清冷极简与录屏演示 |

> 完整 20 项 UI 种子色与 18 项 Prism 代码高亮色在三层底色（`background` / `card` / `cardStrong`）上的对比度数据见 **[《WCAG 2.1 无障碍色板工程手册》](docs/PALETTE_SPEC.md)**。

---

## 🚀 30 秒极速安装

### 方式一：通过官方 Antigravity CLI 一行直装（推荐）

```bash
agy plugin install https://github.com/daqi88158-ctrl/world-lucky-charms
```

安装完成后：
1. 在 **Antigravity App** 打开 **Plugins > Installed > World Lucky Charms（寰宇纳福）**，点击任意主题卡片的 **Apply** 即可切换界面配色与动态壁纸。
2. 在对话框中直接点击插件详情页的 **3 个快捷入口胶囊**，或输入 `/daily-lucky-charm`、`/lucky-theme-tuner` 触发内置技能。

### 方式二：桌面端跟随系统日夜自动切换（动态主题）

插件内置一组同名主题 **「寰宇纳福 · 日夜自适应」**（暗色 = 星夜鎏金，亮色 = 宣纸朱金）。在 **Settings > Appearance** 把外观模式设为跟随系统，再在 Preset 中选它，系统亮暗切换时界面与壁纸自动跟着换。想换搭配：

```bash
python scripts/lucky_ctl.py adaptive --dark emerald-clover --light nordic-mist
```

### 方式三：一键打通 Antigravity CLI 终端日夜自适应配色

无需手动改配置，运行内置脚本即可把 5 套原生 CLI 主题导出至 `~/.gemini/antigravity-cli/themes/`，并无损合并开启 CLI 的 `adaptive` 日夜自动切换（默认夜间「星夜鎏金」、日间「宣纸朱金」）：

```bash
# macOS / Linux
python3 ~/.gemini/config/plugins/world-lucky-charms/scripts/lucky_ctl.py export-cli --theme all --apply-adaptive
```

```powershell
# Windows PowerShell
python "$env:USERPROFILE\.gemini\config\plugins\world-lucky-charms\scripts\lucky_ctl.py" export-cli --theme all --apply-adaptive
```

> **仅使用终端、不装完整插件？** 仓库已在 [`docs/cli-themes/`](docs/cli-themes/) 内预置了 5 套开箱即用的原生 Antigravity CLI 主题 JSON 文件，直接拷入 `~/.gemini/antigravity-cli/themes/` 后在 `agy` 内输入 `/theme` 即可选用。

### 方式四：手动 Git 克隆安装（全局或单项目工作区）

```bash
# macOS / Linux 全局安装
git clone https://github.com/daqi88158-ctrl/world-lucky-charms.git ~/.gemini/config/plugins/world-lucky-charms
```

```powershell
# Windows PowerShell 全局安装（单项目安装可克隆至项目根目录 .agents\plugins\world-lucky-charms）
git clone https://github.com/daqi88158-ctrl/world-lucky-charms.git "$env:USERPROFILE\.gemini\config\plugins\world-lucky-charms"
```

---

## 🛡️ 四大工程与视觉护栏

- **零弹窗透字重影**：所有主题的 `card` 与 `cardStrong` 严格采用 100% 不透明 6 位 Hex，彻底消灭模态框、命令面板与悬浮菜单透出底层文字的问题。
- **全局无界一体感**：严格锁定 `background === sidebar`，顶栏、侧栏与主阅读画布浑然一体，告别“深色外壳套白框”的割裂感。
- **Home / Chat 双层流体零挡字架构**：
  - **Home 欢迎页**：8 大几何烫金纹章沿椭圆星轨环绕，12 点钟天顶北极星刻度冠预留 `+28px` 安全边距，四边双轴遮罩（`edgeFeatherH` / `edgeFeatherV`）100% 羽化融入底色。
  - **Chat 对话页**：采用无根 `viewBox` 的流体视口架构 + 4 枚 `120×120` 等比角落锚点，在 `1080p` / `1440p` / 超宽屏下不裁切、不形变，**中央长正文与宽表格 100% 净空零压字**；当聊天区宽度 `≤ 1020px`（如展开右侧构件面板或手机竖屏）时自动隐去边角纹章。
- **克制动效与无障碍**：动效周期严格控制在 `14s–28s` 缓慢呼吸微光，原生支持 `@media (prefers-reduced-motion: reduce)` 与一键物理静默开关。

---

## 🧰 零依赖控制引擎 `lucky_ctl.py` 与双内置技能

插件内置纯 Python 标准库编写的 `scripts/lucky_ctl.py`（兼容 Windows GBK/CP1252 控制台 UTF-8 安全输出与临时文件原子落盘），既可在聊天框用自然语言交给 `/lucky-theme-tuner` 与 `/daily-lucky-charm` 自动执行，也可直接在终端运行：

| 功能场景 | 终端命令示例（在插件根目录下执行） |
| :--- | :--- |
| **查看 5 套主题实时体检面板** | `python scripts/lucky_ctl.py status` |
| **五档透明度与免打扰切换** | `python scripts/lucky_ctl.py opacity chat-off --theme all`（可选 `rich` / `standard` / `subtle` / `chat-off` / `all-off`） |
| **单独开关 SVG 呼吸动效** | `python scripts/lucky_ctl.py motion off --theme emerald-clover`（可选 `on` / `off`） |
| **导出 CLI 主题并自定义日夜组合** | `python scripts/lucky_ctl.py export-cli --apply-adaptive --dark emerald-clover --light nordic-mist` |
| **终端抽取今日 28 国文化好运签** | `python scripts/lucky_ctl.py draw --pretty`（支持 `--random`、`--date 2026-12-21`、`--country 北欧`、`--list --pretty`） |
| **输出三底色 WCAG 对比度矩阵** | `python scripts/lucky_ctl.py palette --theme gilded-midnight --format table` |
| **运行 0 Error / 0 Warning 严格自检** | `python scripts/lucky_ctl.py validate` |

**终端直抽「今日寰宇好运签」输出示例（`draw --pretty`）：**

```text
┏━━ 今日寰宇好运签 · #16 摩洛哥「法蒂玛之手」
┃ 文化徽记 : Hamsa（خمسة） · 平衡安定、抵御干扰
┃ 民俗由来 : 盛行于北非与地中海的五指对称掌纹，常镶蓝眼或银丝，悬于门扉以平衡气场、护佑旅人与居所。（43 字）
┃ 传统吉色 : 深海蓝 `#0E1726` / 爱琴蓝 `#4BA3E3`
┃ 契合主题 : 爱琴蓝眼 · 地中海守护 (aegean-nazar, #4BA3E3)
┃ 时段建议 : 日间自然光时段，适合暖调「宣纸朱金」(auspicious-ivory) 或清冷「极光晴雪」(nordic-mist)
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 📂 仓库架构与质量门禁

```text
world-lucky-charms/
├── plugin.json                        # Antigravity 插件清单（含 Marketplace 规范元数据与 3 条快捷入口）
├── themes/                            # 5 套无界全天候 UI 主题定义（JSONC，3 暗 + 2 明）
├── assets/                            # 1:1 制表级徽标 logo.svg + 10 张分层自适应动态 SVG 壁纸
├── skills/
│   ├── lucky-theme-tuner/SKILL.md     # 主题体检、五档壁纸、动效开关与 CLI 同步技能
│   └── daily-lucky-charm/             # 每日一国好运文化签技能 + 28 国真实民俗考据库（≤50 字/条）
├── scripts/
│   ├── lucky_ctl.py                   # 零外部依赖确定性控制、CLI 转换、抽签与 WCAG 校验引擎
│   └── test_lucky_ctl.py              # 自动化回归测试套件（编码防崩、28 天轮转、原子状态机与无损配置合并）
├── docs/
│   ├── hero-banner.svg                # 仓库矢量题头海报
│   ├── themes-showcase.svg            # 基于真实 Token 渲染的 5 套主题实景与对比度展板
│   ├── PALETTE_SPEC.md                # 125 项实测数据的 WCAG 2.1 色板工程手册
│   ├── README.en.md                   # English Documentation
│   └── cli-themes/                    # 5 套预导出的独立 Antigravity CLI 原生主题 JSON
└── .github/workflows/validate.yml     # Ubuntu + Windows 双平台自动化质检流水线
```

提交修改前可在本地运行以下 3 条命令完成全套校验：

```bash
python -B scripts/lucky_ctl.py validate
python -B scripts/test_lucky_ctl.py
agy plugin validate --strict .
```

## 📄 开源许可

本项目基于 [MIT License](LICENSE) 开源。
