---
name: daily-lucky-charm
description: >-
  每日一国好运文化签技能（/daily-lucky-charm）。从 World Lucky Charms 插件内置 28 国真实民俗典故库确定性抽取今日（或指定国家/地区/随机换签）好运象征、50字内硬核民俗考据、克制开工短签及契合主题推荐。不适用：调整主题配色、壁纸透明度或导出 CLI 主题（走 lucky-theme-tuner）。
---

# daily-lucky-charm（每日一国好运文化签技能）

## 1. 核心职责与边界（Scope & Boundaries）

- **单一职责**：调用插件内置零依赖脚本 `<PLUGIN_ROOT>/scripts/lucky_ctl.py draw`，从已考据的 28 国民俗库中输出高信噪比、克制沉稳的「今日寰宇好运签」。
- **互斥边界**：修改 `world-lucky-charms` 壁纸透明度、开关 SVG 动效、审计对比度或导出 CLI 主题走同插件的 `lucky-theme-tuner`；新建其他主题插件走内置 `theme`。

## 2. 触发条件与输入输出（Triggers & I/O Contract）

- **触发条件**：用户调用 `/daily-lucky-charm`，或说“今日好运签”“抽一张开工签”“换一张北欧/希腊好运签”。
- **拒触发条件**：常规代码开发、修改 UI 主题配置参数。
- **输入（Input）**：抽签模式（默认按今日日期确定性抽取 / `--random` 随机换签 / `--country "<关键词>"` 指定国家地区或器物 / `--country "<关键词>" --random` 在指定地区内随机换一张 / `--date "YYYY-MM-DD"` 指定日期）。
- **输出（Output）**：严格套用第 3 节 4 行精简 Markdown 卡片（含 `[World Lucky Charms（寰宇纳福）](customization://<dir>)` 一键跳转链接，`<dir>` 取实际插件目录名，默认 `world-lucky-charms`）。

## 3. 核心工作流（Workflow）

1. **定位并运行确定性抽签脚本**（由本 `SKILL.md` 向上两级定位 `<PLUGIN_ROOT>`；Windows PowerShell 必须传完整路径或 `$env:USERPROFILE`，**严禁向 `python` 传裸 `~`**）：
   ```powershell
   # 默认今日签（返回 UTF-8 JSON，不靠模型心算）
   python "<PLUGIN_ROOT>/scripts/lucky_ctl.py" draw
   # 随机换签 / 按国家或地区筛选 / 在该地区内随机换一张 / 指定日期
   python "<PLUGIN_ROOT>/scripts/lucky_ctl.py" draw --random
   python "<PLUGIN_ROOT>/scripts/lucky_ctl.py" draw --country "<关键词>"
   python "<PLUGIN_ROOT>/scripts/lucky_ctl.py" draw --country "<关键词>" --random
   python "<PLUGIN_ROOT>/scripts/lucky_ctl.py" draw --theme <dark-1-gold|dark-2-green|dark-3-blue|light-1-warm|light-2-cool> --random
   python "<PLUGIN_ROOT>/scripts/lucky_ctl.py" draw --date "YYYY-MM-DD"
   ```
   *（仅在无 Python 运行环境时，回退只读 `<PLUGIN_ROOT>/skills/daily-lucky-charm/references/world-charms.md` 按日期选取。）*
2. **按固定精简模板输出（零寒暄废话）**：
   ```markdown
   ### 今日寰宇好运签 · <国家/地区>「<幸运象征名称>」

   - **文化徽记**：<原文名> · <核心寓意>
   - **民俗由来**：<严格 ≤ 50 字的真实民俗考据，直接取自脚本返回的 origin>
   - **开工短签**：<1 句克制、沉稳、聚焦行动的短语，12–22 字>
   - **今日契合主题**：**<最契合的 1 套插件主题名>**（`<theme-id>`）——<一句话色彩呼应与当前时段护眼建议，可于 [World Lucky Charms（寰宇纳福）](customization://<dir>) 一键切换>
   ```

## 4. 硬红线与护栏（Hard Guardrails）

- **考据守真与字数硬限**：「民俗由来」严格 `<= 50` 字，必须源自 `world-charms.md` / 脚本核验数据，严禁凭空编造伪民俗；
- **克制审美**：「开工短签」严禁出现“加油冲鸭”“好运爆棚”“暴富”等廉价鸡汤口号；推荐主题必须属于插件现役 5 套（`dark-1-gold` 星夜黑金、`dark-2-green` 翡翠墨绿、`dark-3-blue` 深海钴蓝、`light-1-warm` 宣纸暖白、`light-2-cool` 极光冷白）。

## 5. 验收方式（Verification & Acceptance）

- **完成判定**：`lucky_ctl.py draw` 退出码 `= 0`；输出卡片 4 要素齐全、`民俗由来 <= 50 字`、`customization://<dir>` 链接目录名与实际安装目录一致。
