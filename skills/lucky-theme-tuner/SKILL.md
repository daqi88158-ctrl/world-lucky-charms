---
name: lucky-theme-tuner
description: >-
  专属调优已安装的 World Lucky Charms（寰宇纳福）5 套主题插件：通过 lucky_ctl.py 查看主题体检、切换壁纸透明度预设（浓/标准/极淡/Chat纯色/全关）、开关 SVG 动效、导出 WCAG 对比度审计矩阵及同步配色到 Antigravity CLI 终端。不适用：从零新建或开发其他第三方 UI 主题插件（走内置 theme 技能）或抽取每日文化签（走 daily-lucky-charm）。
---

# lucky-theme-tuner（寰宇纳福主题专项调优技能）

## 1. 核心职责与边界（Scope & Boundaries）

- **单一职责**：通过 `<PLUGIN_ROOT>/scripts/lucky_ctl.py` 原子化管理与校验 **World Lucky Charms（寰宇纳福）** 托管的 5 套有序主题（3 深：`dark-1-gold` 星夜黑金 / `dark-2-green` 翡翠墨绿 / `dark-3-blue` 深海钴蓝；2 浅：`light-1-warm` 宣纸暖白 / `light-2-cool` 极光冷白）。
- **与内置 `theme` 技能的清晰边界**：
  - 凡针对「寰宇纳福 / World Lucky Charms」现役 5 套主题的透明度、动效、对比度体检与 `agy` CLI 终端主题同步 → **唯一走本技能**；
  - 从零创建新主题插件、定制非寰宇纳福配色或查阅通用 Theme Schema → **走内置 `theme` 技能**。

## 2. 触发条件与输入输出（Triggers & I/O Contract）

- **触发条件**：用户调用 `/lucky-theme-tuner`，或要求调节寰宇纳福主题壁纸浓淡/纯色免打扰、开关壁纸 SVG 动效、检查 5 套主题 WCAG 对比度、按工作场景推荐寰宇纳福预设、或把寰宇纳福主题导出到 `agy` CLI。
- **拒触发条件**：开发全新独立主题插件；修改业务网页前端 CSS。
- **输入（Input）**：目标子命令（`status` / `scene` / `opacity` / `motion` / `export-cli` / `palette` / `validate`）、目标主题 ID（或 `all`）及预设参数。
- **输出（Output）**：`lucky_ctl.py` 执行结果 + `validate`（0 Error / 0 Warning）自检回执 + 桌面端/CLI 刷新生效指引。

## 3. 核心工作流（Workflow）

1. **脚本路径解析**：由本 `SKILL.md` 向上两级定位 `<PLUGIN_ROOT>`（Windows PowerShell 传完整绝对路径或 `$env:USERPROFILE`，**严禁向 `python` 传裸 `~`**）。
2. **按诉求执行原子命令**（场景速配：主力全天候暗色→`dark-1-gold`；深夜长编码→`dark-2-green`+`subtle`+`motion off`；冷静排错→`dark-3-blue`+`standard`；日间长文→`light-1-warm`+`standard`；录屏极简→`light-2-cool`+`chat-off`）：
   ```powershell
   # 1. 实时状态、系统动效状态与对比度体检
   python "<PLUGIN_ROOT>/scripts/lucky_ctl.py" status

   # 2. 生成并打开离线 60fps 交互式 Theme Studio 预览工作台
   python "<PLUGIN_ROOT>/scripts/lucky_ctl.py" studio --open

   # 3. 一键工作场景模式（focus=编码免打扰 | cinema=星盘完整动效 | night=深夜低刺激 | zen=纯色录屏演示）
   python "<PLUGIN_ROOT>/scripts/lucky_ctl.py" scene <focus|cinema|night|zen> --theme <id|all>

   # 3. 精细调节壁纸透明度（preset: rich | standard | subtle | chat-off | all-off）
   python "<PLUGIN_ROOT>/scripts/lucky_ctl.py" opacity <preset> --theme <id|all>

   # 3. 开关壁纸 SVG 动效（on=跟随系统无障碍 | always=系统关动画时也保持壁纸运转 | off=彻底静默）
   python "<PLUGIN_ROOT>/scripts/lucky_ctl.py" motion <on|always|off> --theme <id|all>

   # 4. 导出配色到 Antigravity CLI（追加 --apply-adaptive 可无损开启终端日夜自动切换）
   python "<PLUGIN_ROOT>/scripts/lucky_ctl.py" export-cli --theme <id|all>
   python "<PLUGIN_ROOT>/scripts/lucky_ctl.py" export-cli --theme all --apply-adaptive --dark dark-1-gold --light light-1-warm

   # 5. 输出完整 UI + 18 项语法高亮 WCAG 对比度审计表
   python "<PLUGIN_ROOT>/scripts/lucky_ctl.py" palette --theme <id|all> --format markdown
   ```
3. **变更后必跑自检与刷新提示**：
   - 凡执行过修改类子命令（`opacity` / `motion` / `export-cli`），必须紧接着跑：`python "<PLUGIN_ROOT>/scripts/lucky_ctl.py" validate`；
   - 提示用户在 `[World Lucky Charms（寰宇纳福）](customization://<dir>)`（`<dir>` 取实际安装目录名，默认 `world-lucky-charms`）点 **Apply**（或在 **Settings > Appearance > Preset** 切一次 `Default` 再切回）刷新桌面缓存；若导出了 CLI，提示在终端 `agy` 内输入 `/theme` 选用 `World Lucky - ...`。

## 4. 硬红线与护栏（Hard Guardrails）

- 严禁绕过 `lucky_ctl.py` 手改主题 JSON 将 `card` / `cardStrong` 改成带透明通道的 8 位 Hex（必须 100% 不透明）；
- 严禁破坏 `background === sidebar` 一致性或删掉 SVG 壁纸中的 `@media (prefers-reduced-motion: reduce)`；
- 若插件位于只读受管安装目录导致写盘被系统拒绝，提示用户在可写克隆副本中调整后重装或通过 CLI 导出使用。

## 5. 验收方式（Verification & Acceptance）

- **门禁判定**：`python "<PLUGIN_ROOT>/scripts/lucky_ctl.py" validate` 输出 `Errors: 0`（注意：若用户主动切了 `motion always` 会有一条预期内无障碍提醒 Warning，正常 `on`/`off` 模式下为 `0 errors, 0 warnings` 且退出码 `= 0`）。
- **交付汇报**：简报当前生效参数、`validate` 实跑输出与一键刷新入口链接。
