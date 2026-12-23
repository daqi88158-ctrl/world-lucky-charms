<div align="center">

<img src="docs/hero-editorial.png" alt="World Lucky Charms（寰宇纳福）v2.3.0" width="100%" />

<br />

[![Release](https://img.shields.io/badge/Release-v2.3.0-E5B94C?style=flat-square&labelColor=121723)](https://github.com/daqi88158-ctrl/world-lucky-charms/releases)
[![CI](https://github.com/daqi88158-ctrl/world-lucky-charms/actions/workflows/validate.yml/badge.svg)](https://github.com/daqi88158-ctrl/world-lucky-charms/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-3FC18A?style=flat-square&labelColor=121723)](LICENSE)

**简体中文** · [English](docs/README.en.md) · [WCAG 色板手册](docs/PALETTE_SPEC.md) · [独立 CLI 主题包](docs/cli-themes/) · [更新日志](CHANGELOG.md)

<p>
  融合 <strong>10 国文明几何烫金纹章</strong> 与 <strong>制表级天球仪动态壁纸</strong> 的 Antigravity 桌面端 &amp; CLI 主题套组。<br />
  3 暗 + 2 明全天候配色 · 跟随系统日夜自适应 · 28 国每日好运文化签
</p>

</div>

---

## 一行安装

```bash
agy plugin install https://github.com/daqi88158-ctrl/world-lucky-charms
```

安装后打开 **Antigravity App → Settings → Appearance**，将外观设为**跟随系统**，在 **Preset** 中选择 **「寰宇纳福 · 日夜自适应」**（或任意单套主题）即可生效。

---

## 星盘流金 · 实机动态效果

每枚文明纹章均配备 **24 刻度正反向缓转星盘外环**、**双股流动鎏金星轨**、**轻盈悬浮呼吸** 与 **升腾星尘**；对话页纹章严格落在左右双翼留白区，中央长文、宽表格与代码块保持 100% 净空。

<img src="docs/preview-kinetic.gif" alt="星夜鎏金 24 刻度星盘旋转与双股流金星轨实机动图" width="100%" />

---

## 5 套全天候国家主题实景

<img src="docs/shot-midnight.png" alt="星夜鎏金 · Gilded Midnight" width="100%" />

<table>
  <tr>
    <td width="50%"><img src="docs/shot-ivory.png" alt="宣纸朱金 · Auspicious Ivory" width="100%" /></td>
    <td width="50%"><img src="docs/shot-emerald.png" alt="翡翠四叶 · Emerald Clover" width="100%" /></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/shot-aegean.png" alt="爱琴蓝眼 · Aegean Nazar" width="100%" /></td>
    <td width="50%"><img src="docs/shot-nordic.png" alt="极光晴雪 · Nordic Mist" width="100%" /></td>
  </tr>
</table>

---

## 桌面端与 CLI 一体化体验

- **跟随系统日夜自动切换**：内置同名主题对 **「寰宇纳福 · 日夜自适应」**（默认暗色「星夜鎏金」+ 亮色「宣纸朱金」），随系统深浅模式自动切换壁纸与配色；也可一行自定义搭配：
  ```bash
  python scripts/lucky_ctl.py adaptive --dark emerald-clover --light nordic-mist
  ```
- **终端 CLI 日夜自适应同步**：一键导出全部 5 套原生 Antigravity CLI 主题并无损开启终端自适应配色（仅用终端亦可直接下载 [`docs/cli-themes/`](docs/cli-themes/)）：
  ```bash
  # macOS / Linux
  python3 ~/.gemini/config/plugins/world-lucky-charms/scripts/lucky_ctl.py export-cli --theme all --apply-adaptive
  ```
  ```powershell
  # Windows PowerShell
  python "$env:USERPROFILE\.gemini\config\plugins\world-lucky-charms\scripts\lucky_ctl.py" export-cli --theme all --apply-adaptive
  ```
- **两项内置技能**：在对话中直接输入 `/daily-lucky-charm` 抽取内置 **28 国真实民俗考据** 的今日好运签，或输入 `/lucky-theme-tuner` 一句话调节壁纸浓淡、免打扰纯色模式与动效开关。

---

<details>
<summary><strong>展开查看：配色规格表、手动安装方式与控制引擎命令速查</strong></summary>

<br />

### 5 套预设参数与 WCAG 2.1 对比度实测

| 主题预设 | 模式 | 统一底色 / 不透明卡片 | 主强调与辅色 | 正文 AAA / 全局最低 AA | 适用场景 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **星夜鎏金 · 寰宇纳福** (`gilded-midnight`) | Dark | `#121723` / `#1A2233` | `#E5B94C` / `#EB6E5C` | `11.49:1` / `4.72:1` | 主力全天候暗色 |
| **宣纸朱金 · 东方吉运** (`auspicious-ivory`) | Light | `#F6F1E7` / `#FBF8F1` | `#B83227` / `#C59B27` | `13.42:1` / `4.76:1` | 日间暖宣长文阅读 |
| **翡翠四叶 · 凯尔特林语** (`emerald-clover`) | Dark | `#0F1A17` / `#162621` | `#3FC18A` / `#D9B86C` | `11.89:1` / `4.78:1` | 深夜长续航护眼编码 |
| **爱琴蓝眼 · 地中海守护** (`aegean-nazar`) | Dark | `#0E1726` / `#162238` | `#4BA3E3` / `#E3B341` | `12.10:1` / `4.92:1` | 冷静深度思考与排错 |
| **极光晴雪 · 北欧晨曦** (`nordic-mist`) | Light | `#F2F6FA` / `#FFFFFF` | `#1D5B8C` / `#1C6B54` | `13.74:1` / `4.98:1` | 日间清冷极简与演示 |

> 完整 20 项 UI 种子色与 18 项 Prism 语法色在三层底色（`background` / `card` / `cardStrong`）上的 125 组实测对比度见 [《WCAG 2.1 色板工程手册》](docs/PALETTE_SPEC.md)。所有 `card` / `cardStrong` 均为 100% 不透明 6 位 Hex，彻底杜绝弹窗透字重影。

### 手动 Git 克隆安装

```bash
# macOS / Linux
git clone https://github.com/daqi88158-ctrl/world-lucky-charms.git ~/.gemini/config/plugins/world-lucky-charms
```

```powershell
# Windows PowerShell（单项目工作区安装可克隆至 .agents\plugins\world-lucky-charms）
git clone https://github.com/daqi88158-ctrl/world-lucky-charms.git "$env:USERPROFILE\.gemini\config\plugins\world-lucky-charms"
```

### 零依赖控制引擎 `scripts/lucky_ctl.py` 常用命令

| 场景 | 命令（在插件根目录执行） |
| :--- | :--- |
| 5 套主题体检面板 | `python scripts/lucky_ctl.py status` |
| 调节壁纸透明度 / 免打扰 | `python scripts/lucky_ctl.py opacity <rich\|standard\|subtle\|chat-off\|all-off> --theme all` |
| 开关壁纸动效 | `python scripts/lucky_ctl.py motion <on\|always\|off> --theme all`（`always` 可在系统关闭窗口动画时仅让壁纸保持运转） |
| 自定义日夜自适应组合 | `python scripts/lucky_ctl.py adaptive --dark emerald-clover --light nordic-mist` |
| 终端抽取 28 国文化吉签 | `python scripts/lucky_ctl.py draw --pretty` / `draw --list --pretty` |
| 导出对比度审计表 | `python scripts/lucky_ctl.py palette --theme gilded-midnight --format table` |
| 本地完整质检 | `python -B scripts/lucky_ctl.py validate && python -B scripts/test_lucky_ctl.py && agy plugin validate --strict .` |

</details>

---

<div align="center">
  <sub>MIT License · <a href="LICENSE">LICENSE</a></sub>
</div>
