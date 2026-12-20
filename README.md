# World Lucky Charms（寰宇纳福） v2.1.0

融合世界各国经典好运象征与「天文星图 × 极简几何烫金纹章」美学的 Antigravity 主题与效率插件。提供 **5 套无界同底全天候主题（3 暗 + 2 明）**、**10 张分层动态 SVG 壁纸**、**零依赖控制引擎**以及 **2 项实用内置技能**。

## 包含的 5 套全天候国家主题预设

| 主题预设 | 模式 | 统一底色 / 不透明卡片 | 主强调与辅色 | Chat 专属四角文化纹章 | 适用场景 |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **星夜鎏金 · 寰宇纳福** (`gilded-midnight`) | Dark | `#121723` / `#1A2233` | 暖鎏金 `#E5B94C` / 朱红 `#EB6E5C` | 盘长结 · 蓝眼 · 四叶草 · 莲花 | 主力全天候暗色 |
| **宣纸朱金 · 东方吉运** (`auspicious-ivory`) | Light | `#F6F1E7` / `#FBF8F1` | 朱砂红 `#B83227` / 鎏金 `#C59B27` | 盘长结 · 莲花 · 达拉 · 马蹄铁 | 日间暖宣长文阅读 |
| **翡翠四叶 · 凯尔特林语** (`emerald-clover`) | Dark | `#0F1A17` / `#162621` | 祖母绿 `#3FC18A` / 香槟金 `#D9B86C` | 四叶草 · 汉努之环 · 马蹄铁 · 达拉 | 深夜长续航护眼编码 |
| **爱琴蓝眼 · 地中海守护** (`aegean-nazar`) | Dark | `#0E1726` / `#162238` | 爱琴蓝 `#4BA3E3` / 琥珀金 `#E3B341` | 蓝眼 · 安卡 · 星盘 · 莲花 | 冷静深度思考与排错 |
| **极光晴雪 · 北欧晨曦** (`nordic-mist`) | Light | `#F2F6FA` / `#FFFFFF` | 峡湾蓝 `#1D5B8C` / 松石绿 `#1C6B54` | 汉努之环 · 星盘 · 达拉 · 四叶草 | 日间清冷极简与演示 |

## 核心设计保障

- **零弹窗透字**：所有主题 `card` / `cardStrong` 均为 100% 不透明 6 位 Hex 色值。
- **全局无界融合**：`background === sidebar` 零色差，外框 `border` 近透明淡化。
- **Home / Chat 自适应分层**：Home 呈现 8 大对称几何烫金纹章与 12 点钟天顶北极星刻度冠（1920×1080 与窄屏均无裁切）；Chat 采用流体视口四角锚定架构，在 1440p / 1080p / 超宽屏 / 开启侧边面板下四角纹章不裁切、不拉伸且 100% 不挡字，手机窄屏自动隐去回归纯净底色。
- **WCAG AAA 正文 + AA 全项**：正文在 `background`、`card`、`cardStrong` 上对比度全部 ≥ 11.49:1（远超 WCAG AAA 7:1 标准），全部状态色与 18 项 Prism 代码高亮 ≥ 4.72:1（AA）；动效严格保持 14s–28s 柔和呼吸并遵循 `prefers-reduced-motion`。

## 内置工具与技能

- **零依赖控制脚本**：`scripts/lucky_ctl.py`（全平台 UTF-8 输出、原子落盘，支持 `status` 体检、`opacity` 五档透明度与免打扰切换、`motion` 动效开关、`export-cli` 导出原生 Antigravity CLI `colors`/`code` 主题、`draw` 精准抽签、`validate` 严格自检）。
- **`lucky-theme-tuner`**：一句话完成调优、场景推荐与 Antigravity CLI 终端配色导出。
- **`daily-lucky-charm`**：基于内置 **28 国/地区**真实民俗典故库抽取「今日寰宇好运签」，支持按日期、随机、国家/符号/区域别名检索，附 50 字内硬核由来、克制开工短语与当前时段护眼主题建议。

## 安装方式

### 方式一：本地克隆到 Antigravity 全局插件目录
```bash
git clone https://github.com/daqi88158-ctrl/world-lucky-charms.git ~/.gemini/config/plugins/world-lucky-charms
```
Windows PowerShell：
```powershell
git clone https://github.com/daqi88158-ctrl/world-lucky-charms.git "$env:USERPROFILE\.gemini\config\plugins\world-lucky-charms"
```
克隆后在 Antigravity App 打开 **Plugins > Installed > World Lucky Charms（寰宇纳福）**，点击任意主题卡片的 **Apply** 即可启用。

### 方式二：同步配色到 Antigravity CLI（可选）
```powershell
python "$env:USERPROFILE\.gemini\config\plugins\world-lucky-charms\scripts\lucky_ctl.py" export-cli --theme all
```
随后在 `agy` 终端内运行 `/theme` 选用 `World Lucky - ...` 主题。
