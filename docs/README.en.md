<div align="center">

<img src="./hero-editorial.png" alt="World Lucky Charms v2.3.0" width="100%" />

<br />

[![Release](https://img.shields.io/badge/Release-v2.3.0-E5B94C?style=flat-square&labelColor=121723)](https://github.com/daqi88158-ctrl/world-lucky-charms/releases)
[![CI](https://github.com/daqi88158-ctrl/world-lucky-charms/actions/workflows/validate.yml/badge.svg)](https://github.com/daqi88158-ctrl/world-lucky-charms/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-3FC18A?style=flat-square&labelColor=121723)](../LICENSE)

[简体中文](../README.md) · **English** · [WCAG Palette Spec](./PALETTE_SPEC.md) · [Standalone CLI Themes](./cli-themes/) · [Changelog](../CHANGELOG.md)

<p>
  An astrolabe-and-gold-filigree UI &amp; CLI theme collection for <strong>Google Antigravity</strong>.<br />
  5 all-day presets (3 Dark + 2 Light) · Follow-system dynamic switching · 10-civilization kinetic SVG wallpapers · 28-country cultural charm skill
</p>

</div>

---

## One-Line Install

```bash
agy plugin install https://github.com/daqi88158-ctrl/world-lucky-charms
```

Open **Antigravity App → Settings → Appearance**, set Appearance to **System**, and select **`寰宇纳福 · 日夜自适应`** (or any individual preset).

---

## Horological Kinetic Motion

Every crest features a **24-tick counter-rotating astrolabe bezel**, **braided flowing gold orbital threads**, gentle breathing float, and rising stardust. In Chat view, the dual-wing celestial ribbons frame the outer margins while leaving the central reading column, wide tables, and code blocks 100% unobstructed.

<img src="./preview-kinetic.gif" alt="Gilded Midnight live rotating astrolabe bezel and flowing orbital threads" width="100%" />

---

## 5 All-Day Cultural Presets

<img src="./shot-midnight.png" alt="Gilded Midnight" width="100%" />

<table>
  <tr>
    <td width="50%"><img src="./shot-ivory.png" alt="Auspicious Ivory" width="100%" /></td>
    <td width="50%"><img src="./shot-emerald.png" alt="Emerald Clover" width="100%" /></td>
  </tr>
  <tr>
    <td width="50%"><img src="./shot-aegean.png" alt="Aegean Nazar" width="100%" /></td>
    <td width="50%"><img src="./shot-nordic.png" alt="Nordic Mist" width="100%" /></td>
  </tr>
</table>

---

## Desktop & CLI Together

- **Follow-System Dynamic Pair**: Ships **`寰宇纳福 · 日夜自适应`** (default dark `gilded-midnight` + light `auspicious-ivory`). Customize any dark/light pair with one command:
  ```bash
  python scripts/lucky_ctl.py adaptive --dark emerald-clover --light nordic-mist
  ```
- **Native Antigravity CLI Sync**: Export all 5 themes to `~/.gemini/antigravity-cli/themes/` and non-destructively enable `adaptive` mode (standalone JSONs are also bundled in [`docs/cli-themes/`](./cli-themes/)):
  ```bash
  # macOS / Linux
  python3 ~/.gemini/config/plugins/world-lucky-charms/scripts/lucky_ctl.py export-cli --theme all --apply-adaptive
  ```
  ```powershell
  # Windows PowerShell
  python "$env:USERPROFILE\.gemini\config\plugins\world-lucky-charms\scripts\lucky_ctl.py" export-cli --theme all --apply-adaptive
  ```
- **Two Built-in Skills**: Invoke `/daily-lucky-charm` to draw from the curated 28-country folklore library, or `/lucky-theme-tuner` to adjust wallpaper opacity, distraction-free solid modes, and animation settings in natural language.

---

<details>
<summary><strong>Expand: Palette Contrast Matrix, Manual Install & Control CLI Reference</strong></summary>

<br />

### 5 Presets & Measured WCAG 2.1 Contrast

| Preset (`id`) | Mode | Unified Bg / Opaque Card | Primary & Accent | Body AAA / Min AA | Best For |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Gilded Midnight** (`gilded-midnight`) | Dark | `#121723` / `#1A2233` | `#E5B94C` / `#EB6E5C` | `11.49:1` / `4.72:1` | Flagship all-day dark |
| **Auspicious Ivory** (`auspicious-ivory`) | Light | `#F6F1E7` / `#FBF8F1` | `#B83227` / `#C59B27` | `13.42:1` / `4.76:1` | Warm Xuan-paper reading |
| **Emerald Clover** (`emerald-clover`) | Dark | `#0F1A17` / `#162621` | `#3FC18A` / `#D9B86C` | `11.89:1` / `4.78:1` | Late-night low-strain coding |
| **Aegean Nazar** (`aegean-nazar`) | Dark | `#0E1726` / `#162238` | `#4BA3E3` / `#E3B341` | `12.10:1` / `4.92:1` | Calm deep debugging |
| **Nordic Mist** (`nordic-mist`) | Light | `#F2F6FA` / `#FFFFFF` | `#1D5B8C` / `#1C6B54` | `13.74:1` / `4.98:1` | Crisp minimal daylight |

> Full 125-pair contrast audit across `background`, `card`, and `cardStrong` is published in [`docs/PALETTE_SPEC.md`](./PALETTE_SPEC.md). Every `card` and `cardStrong` is strictly 100% opaque 6-digit hex—zero ghosted modal bleed-through.

### Manual Git Clone

```bash
git clone https://github.com/daqi88158-ctrl/world-lucky-charms.git ~/.gemini/config/plugins/world-lucky-charms
```

### Zero-Dependency Control Engine (`scripts/lucky_ctl.py`)

```bash
python scripts/lucky_ctl.py status
python scripts/lucky_ctl.py opacity <rich|standard|subtle|chat-off|all-off> --theme all
python scripts/lucky_ctl.py motion <on|always|off> --theme all
python scripts/lucky_ctl.py adaptive --dark emerald-clover --light nordic-mist
python scripts/lucky_ctl.py draw --pretty
python scripts/lucky_ctl.py palette --theme gilded-midnight --format table
python -B scripts/lucky_ctl.py validate && python -B scripts/test_lucky_ctl.py && agy plugin validate --strict .
```

</details>

---

<div align="center">
  <sub>MIT License · <a href="../LICENSE">LICENSE</a></sub>
</div>
