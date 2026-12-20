---
name: lucky-theme-tuner
description: >-
  快速调优 World Lucky Charms（寰宇纳福）v2.2.0 主题插件：查看 5 套主题体检面板、一句话调壁纸透明度（浓/标准/极淡/Chat纯色免打扰/全部关闭）、单独开关 SVG 动效、输出 WCAG 对比度审计表、按工作场景推荐预设，以及将任意桌面端主题导出到 Antigravity CLI 终端并可选一键启用日夜自适应模式。
---

# Lucky Theme Tuner（寰宇纳福主题调优器）

所有操作均通过插件内置零依赖脚本 `<PLUGIN_ROOT>/scripts/lucky_ctl.py` 原子执行并自动校验。

## 脚本定位（跨平台与任意安装目录通用）

基于本 `SKILL.md` 文件所在目录向上两级定位 `<PLUGIN_ROOT>`（兼容 Marketplace 目录 ID、工作区安装与自定义文件夹名）：
- **Windows PowerShell**：不要把裸 `~` 直接传给 `python`（PowerShell 不会为外部程序展开 `~`），使用完整路径或 `$env:USERPROFILE`；命令前缀 `<PY>` 用 `python`。
- **macOS / Linux**：命令前缀 `<PY>` 优先用 `python3`（若不存在再回退 `python`）。

## 托管的 5 套主题（3 暗 + 2 明全天候矩阵）

| 主题 ID | 中文名称 | 模式 | 专属 Chat 四角文化纹章 | 最佳场景 |
| :--- | :--- | :---: | :--- | :--- |
| `gilded-midnight` | 星夜鎏金 · 寰宇纳福 | `dark` | 盘长结 / 蓝眼 / 四叶草 / 莲花 | 主力全天候暗色 |
| `auspicious-ivory` | 宣纸朱金 · 东方吉运 | `light` | 盘长结 / 莲花 / 达拉 / 马蹄铁 | 日间暖纸长文阅读 |
| `emerald-clover` | 翡翠四叶 · 凯尔特林语 | `dark` | 四叶草 / 汉努之环 / 马蹄铁 / 达拉 | 深夜长编码护眼 |
| `aegean-nazar` | 爱琴蓝眼 · 地中海守护 | `dark` | 蓝眼 / 安卡 / 星盘 / 莲花 | 冷静排错与深度架构 |
| `nordic-mist` | 极光晴雪 · 北欧晨曦 | `light` | 汉努之环 / 星盘 / 达拉 / 四叶草 | 日间清冷高亮极简 |

## 硬性防回归底线

1. 绝不将 `card` / `cardStrong` 改为带透明通道的 8 位 Hex（保持 100% 不透明）。
2. 绝不破坏 `background === sidebar`。
3. 绝不删除 SVG 中的 `@media (prefers-reduced-motion: reduce)`。

---

## 常用确定性命令

- **查看 5 套主题实时状态与对比度体检**：
  ```bash
  <PY> "<PLUGIN_ROOT>/scripts/lucky_ctl.py" status
  ```
- **一键调节壁纸透明度 / 切纯色免打扰**（`preset` 可选 `rich` 浓 / `standard` 标准 / `subtle` 极淡 / `chat-off` 保留 Home 仅关 Chat / `all-off` 全关纯色；`--theme` 可选具体主题 ID 或 `all`）：
  ```bash
  <PY> "<PLUGIN_ROOT>/scripts/lucky_ctl.py" opacity <preset> --theme <id|all>
  ```
- **单独开关 SVG 动效**：
  ```bash
  <PY> "<PLUGIN_ROOT>/scripts/lucky_ctl.py" motion <on|off> --theme <id|all>
  ```
- **一键导出原生配色到 Antigravity CLI 终端**（默认仅按官方 `colors` + `code` Schema 写入 `~/.gemini/antigravity-cli/themes/world-lucky-<id>.json`，不碰 `settings.json`；若用户明确希望开启 CLI 日夜自动切换，可追加 `--apply-adaptive` 无损合并启用）：
  ```bash
  <PY> "<PLUGIN_ROOT>/scripts/lucky_ctl.py" export-cli --theme <id|all>
  <PY> "<PLUGIN_ROOT>/scripts/lucky_ctl.py" export-cli --theme all --apply-adaptive --dark gilded-midnight --light auspicious-ivory
  ```
- **导出完整 UI 与 18 项语法高亮 WCAG 对比度审计矩阵**：
  ```bash
  <PY> "<PLUGIN_ROOT>/scripts/lucky_ctl.py" palette --theme <id|all> --format <table|markdown|json>
  ```
- **完整插件自检（0 Error / 0 Warning 门禁）**：
  ```bash
  <PY> "<PLUGIN_ROOT>/scripts/lucky_ctl.py" validate
  ```

## 场景快捷推荐指南

当用户说“我要写长文档 / 要熬夜改 Bug / 要录屏演示”等场景诉求时：
- **日间写文档 / 暖护眼**：推荐 `auspicious-ivory` + `standard`
- **日间极简 / 演示录屏**：推荐 `nordic-mist` + `chat-off`（或 `subtle`）
- **深夜长续航编码**：推荐 `emerald-clover` + `subtle` + `motion off`（极致安静）
- **深度调试 / 复盘分析**：推荐 `aegean-nazar` + `standard`

## 变更后收尾提示

每次修改主题或壁纸后：
1. 顺手跑一次 `validate` 确认 0 Error / 0 Warning。
2. 提醒用户：如当前已激活该主题，可在 **Settings > Appearance > Preset** 先切一次 `Default` 再切回（或在 `[World Lucky Charms（寰宇纳福）](customization://<dir>)` 重新点 **Apply**，`<dir>` 为实际插件目录名，默认 `world-lucky-charms`）即可立刻刷新桌面端缓存。
3. 若执行了 `export-cli`，告知用户可在终端启动 `agy` 后输入 `/theme` 直接选用新导出的 `World Lucky - ...` 主题。
