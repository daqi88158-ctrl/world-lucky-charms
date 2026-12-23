<div align="center">

<img src="./hero-banner.svg" alt="World Lucky Charms v2.2.0" width="100%" />

<br />

[![Release](https://img.shields.io/badge/Release-v2.3.0-E5B94C?style=flat-square&labelColor=121723)](https://github.com/daqi88158-ctrl/world-lucky-charms/releases)
[![CI](https://github.com/daqi88158-ctrl/world-lucky-charms/actions/workflows/validate.yml/badge.svg)](https://github.com/daqi88158-ctrl/world-lucky-charms/actions/workflows/validate.yml)
[![Antigravity](https://img.shields.io/badge/Antigravity-Strict_Validated-3FC18A?style=flat-square&labelColor=121723)](https://antigravity.google/docs/plugins)
[![WCAG](https://img.shields.io/badge/WCAG_2.1-AAA_≥11.49:1_%7C_AA_≥4.72:1-4BA3E3?style=flat-square&labelColor=121723)](./PALETTE_SPEC.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-EB6E5C?style=flat-square&labelColor=121723)](../LICENSE)

[简体中文](../README.md) · **English** · [WCAG Palette Spec](./PALETTE_SPEC.md) · [Standalone CLI Themes](./cli-themes/) · [Changelog](../CHANGELOG.md)

</div>

---

**World Lucky Charms（寰宇纳福）** is an astrolabe-and-gold-filigree UI & CLI theme suite and cultural productivity plugin for **Google Antigravity**. It ships **5 seamless all-day themes (3 Dark + 2 Light)**, **10 dual-layer fluid SVG wallpapers**, a **zero-dependency Python control & validation engine**, and **2 built-in skills** (`/lucky-theme-tuner` and `/daily-lucky-charm` backed by a curated 28-country folklore database).

## ✨ 5 All-Day Cultural Theme Presets

<img src="./themes-showcase.svg" alt="World Lucky Charms 5-Theme Live Showcase" width="100%" />

| Preset (`id`) | Mode | Unified Bg / Opaque Card | Primary & Secondary | 4-Corner Chat Crests | Body AAA / Min AA | Best For |
| :--- | :---: | :---: | :---: | :--- | :---: | :--- |
| **Gilded Midnight** (`gilded-midnight`) | Dark | `#121723` / `#1A2233` | `#E5B94C` / `#EB6E5C` | Panchang Knot · Nazar · Clover · Lotus | `11.49:1` / `4.72:1` | Flagship all-day dark driver |
| **Auspicious Ivory** (`auspicious-ivory`) | Light | `#F6F1E7` / `#FBF8F1` | `#B83227` / `#C59B27` | Panchang Knot · Lotus · Dala · Horseshoe | `13.42:1` / `4.76:1` | Warm Xuan-paper daylight reading |
| **Emerald Clover** (`emerald-clover`) | Dark | `#0F1A17` / `#162621` | `#3FC18A` / `#D9B86C` | Clover · Hannu's Loop · Horseshoe · Dala | `11.89:1` / `4.78:1` | Late-night low-strain coding |
| **Aegean Nazar** (`aegean-nazar`) | Dark | `#0E1726` / `#162238` | `#4BA3E3` / `#E3B341` | Nazar · Ankh · Astrolabe · Lotus | `12.10:1` / `4.92:1` | Calm architecture & deep debugging |
| **Nordic Mist** (`nordic-mist`) | Light | `#F2F6FA` / `#FFFFFF` | `#1D5B8C` / `#1C6B54` | Hannu's Loop · Astrolabe · Dala · Clover | `13.74:1` / `4.98:1` | Crisp minimal daylight & demos |

> Inspect all 20 UI seed tokens and 18 Prism syntax tokens measured across `background`, `card`, and `cardStrong` in **[`docs/PALETTE_SPEC.md`](./PALETTE_SPEC.md)**.

---

## 🚀 Quick Install (30 Seconds)

### Option 1: One-Line Install via Official Antigravity CLI (Recommended)

```bash
agy plugin install https://github.com/daqi88158-ctrl/world-lucky-charms
```

Then open **Antigravity App > Plugins > Installed > World Lucky Charms（寰宇纳福）** and click **Apply** on any theme card, or invoke `/daily-lucky-charm` and `/lucky-theme-tuner` in chat.

### Option 2: Follow-System Dynamic Theme (Desktop)

The plugin ships a paired preset **「寰宇纳福 · 日夜自适应」** (dark = Gilded Midnight, light = Auspicious Ivory). Set **Settings > Appearance** to follow the system and pick this preset; it switches automatically with your OS. Re-pair with `python scripts/lucky_ctl.py adaptive --dark emerald-clover --light nordic-mist`.

### Option 3: Sync Native Adaptive Themes to Antigravity CLI (`agy`)

Export all 5 themes to `~/.gemini/antigravity-cli/themes/` and non-destructively enable `adaptive` dark/light switching in `~/.gemini/antigravity-cli/settings.json`:

```bash
# macOS / Linux
python3 ~/.gemini/config/plugins/world-lucky-charms/scripts/lucky_ctl.py export-cli --theme all --apply-adaptive
```

```powershell
# Windows PowerShell
python "$env:USERPROFILE\.gemini\config\plugins\world-lucky-charms\scripts\lucky_ctl.py" export-cli --theme all --apply-adaptive
```

> **Terminal-only user?** Pre-built standalone CLI theme files are also bundled directly under [`docs/cli-themes/`](./cli-themes/). Drop them into `~/.gemini/antigravity-cli/themes/` and run `/theme` inside `agy`.

### Option 4: Manual Git Clone

```bash
# macOS / Linux
git clone https://github.com/daqi88158-ctrl/world-lucky-charms.git ~/.gemini/config/plugins/world-lucky-charms
```

```powershell
# Windows PowerShell
git clone https://github.com/daqi88158-ctrl/world-lucky-charms.git "$env:USERPROFILE\.gemini\config\plugins\world-lucky-charms"
```

---

## 🛡️ Four Engineering Guarantees

1. **100% Opaque Modals & Cards**: `card` and `cardStrong` are strictly 6-digit opaque `#RRGGBB` values—eliminating ghosted text bleed-through behind dialogs and popovers.
2. **Seamless Unified Chrome**: `background === sidebar` across every preset with whisper-soft gold/slate hairlines.
3. **Zero-Obstruction Dual-Layer SVG Wallpapers**:
   - **Home**: 8 geometric foil crests orbiting the welcome card + a 12-o'clock Polaris Zenith Crown (`+28px` 1080p safe margin) + dual-axis edge feathering.
   - **Chat**: Viewport-less fluid SVG architecture with 4 nested `120×120` 1:1 corner anchors—zero stretching on ultrawide monitors, **100% clear central reading & wide-table column**, and automatic `@media (max-width: 1020px)` hiding when side panels open or on mobile widths.
4. **Verified WCAG 2.1 AAA/AA & Calm Motion**: Every body text pair achieves `≥ 11.49:1` (AAA) and all 18 syntax tokens achieve `≥ 4.72:1` (AA) across all three surface elevations. Animations breathe gently at `14s–28s` and honor `prefers-reduced-motion: reduce`.

---

## 🧰 Deterministic Control CLI (`scripts/lucky_ctl.py`)

Zero external dependencies (Python 3 stdlib only, atomic file writes, Windows GBK/CP1252 UTF-8 console safe):

```bash
# Health dashboard across all 5 themes
python scripts/lucky_ctl.py status

# 5 wallpaper presets: rich | standard | subtle | chat-off | all-off
python scripts/lucky_ctl.py opacity chat-off --theme all

# Toggle SVG breathing animations independently
python scripts/lucky_ctl.py motion off --theme emerald-clover

# Export CLI themes and pick custom dark/light adaptive pair
python scripts/lucky_ctl.py export-cli --apply-adaptive --dark emerald-clover --light nordic-mist

# Draw today's cultural lucky charm card in terminal (or list all 28 countries)
python scripts/lucky_ctl.py draw --pretty
python scripts/lucky_ctl.py draw --list --pretty

# Audit full WCAG contrast table (table | markdown | json)
python scripts/lucky_ctl.py palette --theme gilded-midnight --format table

# Run strict 0-error / 0-warning audit + regression test suite
python -B scripts/lucky_ctl.py validate
python -B scripts/test_lucky_ctl.py
agy plugin validate --strict .
```

## 📄 License

Released under the [MIT License](../LICENSE).
