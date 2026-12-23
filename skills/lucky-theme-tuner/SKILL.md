---
name: lucky-theme-tuner
description: >-
  专属调优已安装的 World Lucky Charms（寰宇纳福）5 套主题插件：通过 lucky_ctl.py 查看主题体检、设置跟随系统日夜自动切换的动态主题、切换壁纸透明度预设（浓/标准/极淡/Chat纯色/全关）、开关 SVG 动效、导出 WCAG 对比度审计矩阵及同步配色到 Antigravity CLI 终端。不适用：从零新建或开发其他第三方 UI 主题插件（走内置 theme 技能）或抽取每日文化签（走 daily-lucky-charm）。
---

# lucky-theme-tuner（寰宇纳福主题专项调优技能）

## 1. 核心职责与边界（Scope & Boundaries）

- **单一职责**：通过 `<PLUGIN_ROOT>/scripts/lucky_ctl.py` 原子化管理与校验 **World Lucky Charms（寰宇纳福）** 托管的 5 套主题（3 暗 `gilded-midnight`/`emerald-clover`/`aegean-nazar` + 2 明 `auspicious-ivory`/`nordic-mist`）。
- **与内置 `theme` 技能的清晰边界**：
  - 凡针对「寰宇纳福 / World Lucky Charms」现役 5 套主题的透明度、动效、对比度体检与 `agy` CLI 终端主题同步 → **唯一走本技能**；
  - 从零创建新主题插件、定制非寰宇纳福配色或查阅通用 Theme Schema → **走内置 `theme` 技能**。

## 2. 触发条件与输入输出（Triggers & I/O Contract）

- **触发条件**：用户调用 `/lucky-theme-tuner`，或要求调节寰宇纳福主题壁纸浓淡/纯色免打扰、开关壁纸 SVG 动效、检查 5 套主题 WCAG 对比度、按工作场景推荐寰宇纳福预设、或把寰宇纳福主题导出到 `agy` CLI。
- **拒触发条件**：开发全新独立主题插件；修改业务网页前端 CSS。
- **输入（Input）**：目标子命令（`status` / `opacity` / `motion` / `export-cli` / `palette` / `adaptive` / `validate`）、目标主题 ID（或 `all`）及预设参数。
- **输出（Output）**：`lucky_ctl.py` 执行结果 + `validate`（0 Error / 0 Warning）自检回执 + 桌面端/CLI 刷新生效指引。

## 3. 核心工作流（Workflow）

1. **脚本路径解析**：由本 `SKILL.md` 向上两级定位 `<PLUGIN_ROOT>`（Windows PowerShell 传完整绝对路径，**严禁向 `python` 传裸 `~`**）。
2. **按诉求执行原子命令**（场景速配：日间长文→`auspicious-ivory`+`standard`；录屏极简→`nordic-mist`+`chat-off`；深夜长编码→`emerald-clover`+`subtle`+`motion off`；冷静排错→`aegean-nazar`+`standard`；主力全天候暗色→`gilded-midnight`）：
   ```powershell
   # 1. 实时状态与对比度体检
   python "<PLUGIN_ROOT>\scripts\lucky_ctl.py" status

   # 2. 调节壁纸透明度（preset: rich | standard | subtle | chat-off | all-off）
   python "<PLUGIN_ROOT>\scripts\lucky_ctl.py" opacity <preset> --theme <id|all>

   # 3. 开关壁纸 SVG 动效（on=跟随系统 | always=系统关动画时也仅让壁纸动 | off=彻底静默）
   python "<PLUGIN_ROOT>\scripts\lucky_ctl.py" motion <on|always|off> --theme <id|all>

   # 4. 导出配色到 Antigravity CLI（追加 --apply-adaptive 可选开启日夜自动切换）
   python "<PLUGIN_ROOT>\scripts\lucky_ctl.py" export-cli --theme <id|all>
   python "<PLUGIN_ROOT>\scripts\lucky_ctl.py" export-cli --theme all --apply-adaptive --dark gilded-midnight --light auspicious-ivory

   # 5. 输出完整 UI + 18 项语法高亮 WCAG 对比度审计表
   python "<PLUGIN_ROOT>\scripts\lucky_ctl.py" palette --theme <id|all> --format markdown

   # 6. 动态主题：生成同名「寰宇纳福 · 日夜自适应」暗/亮主题对（随后引导用户 Settings > Appearance 选跟随系统 + 该 Preset）
   python "<PLUGIN_ROOT>\scripts\lucky_ctl.py" adaptive --dark <dark-id> --light <light-id>
   ```
3. **变更后必跑自检与刷新提示**：
   - 凡执行过修改类子命令（`opacity` / `motion` / `export-cli`），必须紧接着跑：`python "<PLUGIN_ROOT>\scripts\lucky_ctl.py" validate`；
   - 提示用户在 `[World Lucky Charms（寰宇纳福）](customization://<dir>)`（默认 `world-lucky-charms`）点 **Apply**（或在 **Settings > Appearance > Preset** 切一次 `Default` 再切回）刷新桌面缓存；若导出了 CLI，提示在终端 `agy` 内输入 `/theme` 选用 `World Lucky - ...`。

## 4. 硬红线与护栏（Hard Guardrails）

- 严禁绕过 `lucky_ctl.py` 手改主题 JSON 将 `card` / `cardStrong` 改成带透明通道的 8 位 Hex（必须 100% 不透明）；
- 严禁破坏 `background === sidebar` 一致性或删掉 SVG 壁纸中的 `@media (prefers-reduced-motion: reduce)`；
- 若在全局插件目录做了持久化代码/主题调整，须保持与源码真源仓 `D:\Work\30_开发与工具\本地脚本\world-lucky-charms` 一致。

## 5. 验收方式（Verification & Acceptance）

- **门禁判定**：`python "<PLUGIN_ROOT>\scripts\lucky_ctl.py" validate` 输出 `0 errors, 0 warnings` 且退出码 `= 0`。
- **交付汇报**：简报当前生效参数、`validate` 实跑输出与一键刷新入口链接。
