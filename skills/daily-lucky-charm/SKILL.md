---
name: daily-lucky-charm
description: >-
  每日一国好运文化签技能（/daily-lucky-charm）。从内置 28 国真实民俗典故库抽取今日好运象征，输出精炼克制的「今日寰宇好运签」（国家与象征、50字内硬核民俗由来、克制开工短语、契合主题及当前时段护眼建议）。当用户调用 /daily-lucky-charm 或说“抽取今日一国好运象征与开工短签”、“今日好运签”时触发。
---

# Daily Lucky Charm（每日一国好运文化签）

## 脚本定位（跨平台与任意安装目录通用）

优先以本 `SKILL.md` 文件所在目录向上两级定位 `<PLUGIN_ROOT>/scripts/lucky_ctl.py`（兼容 Marketplace 目录 ID、工作区安装与自定义文件夹名）。
- **Windows PowerShell**：不要把裸 `~` 直接传给 `python`（PowerShell 不会为外部命令展开 `~`），请使用完整路径或 `$env:USERPROFILE`，例如：
  `python "<PLUGIN_ROOT>\scripts\lucky_ctl.py" draw`
- **macOS / Linux**：优先用 `python3`（若不可用再回退 `python`）：
  `python3 "<PLUGIN_ROOT>/scripts/lucky_ctl.py" draw`

## 执行流程

1. **优先调用内置脚本精准抽签**（零误差、不靠心算，支持全平台 UTF-8 输出）：
   - 默认每日主签：
     `<PY> "<PLUGIN_ROOT>/scripts/lucky_ctl.py" draw`
   - 用户说“换一张 / 随机再抽”：
     `<PY> "<PLUGIN_ROOT>/scripts/lucky_ctl.py" draw --random`
   - 用户指定国家/地区/符号/区域别名（如“北欧”“地中海”“中国结”“冰岛”“希腊”“四叶草”）：
     `<PY> "<PLUGIN_ROOT>/scripts/lucky_ctl.py" draw --country "<关键词>"`
   - 指定日期（ISO 格式 `YYYY-MM-DD`）：
     `<PY> "<PLUGIN_ROOT>/scripts/lucky_ctl.py" draw --date "YYYY-MM-DD"`
   - 终端人类直读卡片或 28 国全表速查（供用户在终端直接体验，Agent 调用默认不加 `--pretty` 以读取结构化 JSON）：
     `<PY> "<PLUGIN_ROOT>/scripts/lucky_ctl.py" draw --pretty` / `<PY> "<PLUGIN_ROOT>/scripts/lucky_ctl.py" draw --list --pretty`
   *(若当前环境无法运行 Python，可直接读取同目录 `references/world-charms.md` 按当天日期选取。)*
2. **严格按下方精简模板输出**（零废话、零说教、不堆鸡汤；链接中的 `<dir>` 取实际插件安装目录名，默认 `world-lucky-charms`）：

```markdown
### 今日寰宇好运签 · <国家/地区>「<幸运象征名称>」

- **文化徽记**：<原文名> · <核心寓意>
- **民俗由来**：<严格 ≤ 50 字的真实硬核民俗考据，直接取自脚本返回的 origin>
- **开工短签**：<1 句克制、沉稳、聚焦行动的短语，约 12–22 字>
- **今日契合主题**：**<最契合的 1 套插件主题名>**（`<theme-id>`）——<一句话点出色彩呼应，附当前时段建议，可于 [World Lucky Charms（寰宇纳福）](customization://<dir>) 一键切换>
```

## 质量红线

- **民俗由来字数硬卡 ≤ 50 字**（直接沿用 `references/world-charms.md` 已核验条目，绝不编造）。
- **开工短签保持克制高级感**：不写“加油冲鸭”“好运爆棚”等廉价鸡汤；强调秩序、专注、澄明与稳步推进。
- **从 5 套插件主题中精准推荐 1 套**：`gilded-midnight`（星夜鎏金）、`auspicious-ivory`（宣纸朱金）、`emerald-clover`（翡翠四叶）、`aegean-nazar`（爱琴蓝眼）、`nordic-mist`（极光晴雪）。
