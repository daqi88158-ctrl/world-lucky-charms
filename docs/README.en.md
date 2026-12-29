<div align="center">

<img src="./hero-editorial.png" alt="World Lucky Charms v2.5.0" width="100%" />

<br />

[![Release](https://img.shields.io/badge/Release-v2.5.0-E5B94C?style=flat-square&labelColor=121723)](https://github.com/daqi88158-ctrl/world-lucky-charms/releases)
[![CI](https://github.com/daqi88158-ctrl/world-lucky-charms/actions/workflows/validate.yml/badge.svg)](https://github.com/daqi88158-ctrl/world-lucky-charms/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-3FC18A?style=flat-square&labelColor=121723)](../LICENSE)

[简体中文](../README.md) · **English** · [WCAG Palette Spec](./PALETTE_SPEC.md) · [Standalone CLI Themes](./cli-themes/) · [Changelog](../CHANGELOG.md)

<p>
  An astrolabe-and-gold-filigree UI &amp; CLI theme collection for <strong>Google Antigravity</strong>.<br />
  5 cleanly ordered presets (3 Dark + 2 Light) · Edge-anchored dual-wing kinetic SVG wallpapers · 28-country cultural charm skill
</p>

</div>

---

## One-Line Install

```bash
agy plugin install https://github.com/daqi88158-ctrl/world-lucky-charms
```

Open **Antigravity App → Plugins → World Lucky Charms** (or **Settings → Appearance → Preset**) and click **Apply** on any of the 5 ordered presets (`3 Dark` followed by `2 Light`).

---

## Horological Kinetic Motion

Every crest features a **24-tick counter-rotating astrolabe bezel**, **braided flowing gold orbital threads**, gentle breathing float, and rising stardust. In Chat view, dual-wing nested `<svg>` viewports pin cleanly to the outer left and right edges without `object-cover` clipping across split-pane layouts while leaving the central reading column 100% unobstructed and honoring OS `prefers-reduced-motion` out of the box.

<img src="./preview-kinetic.gif" alt="Gilded Midnight live rotating astrolabe bezel and flowing orbital threads" width="100%" />

---

## 5 Ordered All-Day Presets (3 Dark + 2 Light)

<img src="./shot-midnight.png" alt="星夜黑金 · dark-1-gold" width="100%" />

<table>
  <tr>
    <td width="50%"><img src="./shot-emerald.png" alt="翡翠墨绿 · dark-2-green" width="100%" /></td>
    <td width="50%"><img src="./shot-aegean.png" alt="深海钴蓝 · dark-3-blue" width="100%" /></td>
  </tr>
  <tr>
    <td width="50%"><img src="./shot-ivory.png" alt="宣纸暖白 · light-1-warm" width="100%" /></td>
    <td width="50%"><img src="./shot-nordic.png" alt="极光冷白 · light-2-cool" width="100%" /></td>
  </tr>
</table>

---

## Desktop & CLI Together

- **Native Antigravity CLI Sync**: Export all 5 themes to `~/.gemini/antigravity-cli/themes/` and enable `adaptive` terminal mode while preserving existing `settings.json` JSONC comments (standalone JSONs are also bundled in [`docs/cli-themes/`](./cli-themes/)):
  ```bash
  # macOS / Linux
  python3 ~/.gemini/config/plugins/world-lucky-charms/scripts/lucky_ctl.py export-cli --theme all --apply-adaptive
  ```
  ```powershell
  # Windows PowerShell
  python "$env:USERPROFILE\.gemini\config\plugins\world-lucky-charms\scripts\lucky_ctl.py" export-cli --theme all --apply-adaptive
  ```
- **Two Built-in Skills**: Invoke `/daily-lucky-charm` to draw from the curated 28-country folklore library (including randomized regional draws), or `/lucky-theme-tuner` to adjust wallpaper opacity, distraction-free solid modes, and animation settings in natural language.

---

<details>
<summary><strong>Expand: Palette Contrast Matrix, Manual Install & Control CLI Reference</strong></summary>

<br />

### 5 Presets & Measured WCAG 2.1 Contrast

| Preset (`id`) | Mode | Unified Bg / Opaque Card | Primary & Accent | Body AAA / Min AA | Best For |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **星夜黑金** (`dark-1-gold`) | Dark | `#121723` / `#1A2233` | `#E5B94C` / `#EB6E5C` | `11.49:1` / `4.72:1` | Flagship all-day dark |
| **翡翠墨绿** (`dark-2-green`) | Dark | `#0F1A17` / `#162621` | `#3FC18A` / `#D9B86C` | `11.89:1` / `4.78:1` | Late-night low-strain coding |
| **深海钴蓝** (`dark-3-blue`) | Dark | `#0E1726` / `#162238` | `#4BA3E3` / `#E3B341` | `12.10:1` / `4.92:1` | Calm deep debugging |
| **宣纸暖白** (`light-1-warm`) | Light | `#F6F1E7` / `#FBF8F1` | `#B83227` / `#C59B27` | `13.42:1` / `4.76:1` | Warm Xuan-paper reading |
| **极光冷白** (`light-2-cool`) | Light | `#F2F6FA` / `#FFFFFF` | `#1D5B8C` / `#1C6B54` | `13.74:1` / `4.98:1` | Crisp minimal daylight |

> Full 125-pair contrast audit across `background`, `card`, and `cardStrong` is published in [`docs/PALETTE_SPEC.md`](./PALETTE_SPEC.md). Every `card` and `cardStrong` is strictly 100% opaque 6-digit hex—zero ghosted modal bleed-through.

### Manual Git Clone

```bash
git clone https://github.com/daqi88158-ctrl/world-lucky-charms.git ~/.gemini/config/plugins/world-lucky-charms
```

### Zero-Dependency Control Engine (`scripts/lucky_ctl.py`)

```bash
python scripts/lucky_ctl.py status
python scripts/lucky_ctl.py studio --open
python scripts/lucky_ctl.py scene <focus|cinema|night|zen> --theme all
python scripts/lucky_ctl.py opacity <rich|standard|subtle|chat-off|all-off> --theme all
python scripts/lucky_ctl.py motion <on|always|off> --theme all
python scripts/lucky_ctl.py draw --pretty
python scripts/lucky_ctl.py draw --country 北欧 --random --pretty
python scripts/lucky_ctl.py palette --theme dark-1-gold --format table
python -B scripts/lucky_ctl.py validate && python -B scripts/test_lucky_ctl.py && agy plugin validate --strict .
```

</details>

---

<div align="center">
  <sub>MIT License · <a href="../LICENSE">LICENSE</a></sub>
</div>
