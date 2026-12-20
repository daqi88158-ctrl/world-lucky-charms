# Changelog

All notable changes to **World Lucky Charms（寰宇纳福）** are documented in this file.
This project adheres to [Semantic Versioning](https://semver.org/lang/zh-CN/).

## [2.2.0] - 2026-12-21

### Added
- **Visual Showcase & Hero Assets**: Added `docs/hero-banner.svg` and `docs/themes-showcase.svg` generated directly from live `themes/*.json` seeds, Prism syntax tokens, and WCAG 2.1 contrast ratios (verified across GitHub Light and Dark surfaces via headless browser rendering).
- **Standalone CLI Theme Bundle**: Pre-exported all 5 native Antigravity CLI themes under `docs/cli-themes/world-lucky-*.json` with automated drift checking in `lucky_ctl.py validate`.
- **One-Command CLI Adaptive Mode**: Added `--out-dir` and `--apply-adaptive [--dark ID] [--light ID]` to `lucky_ctl.py export-cli` for non-destructive JSONC-safe merging into `~/.gemini/antigravity-cli/settings.json`.
- **Terminal Cultural Card & 28-Country Table**: Added `draw --pretty` and `draw --list [--pretty]` to `lucky_ctl.py` while keeping default JSON output 100% backward-compatible for agent skills.
- **WCAG 2.1 Palette Audit Engine & Spec**: Added `lucky_ctl.py palette [--format table|markdown|json]` and published `docs/PALETTE_SPEC.md` covering 125 measured token/surface contrast pairs.
- **Bilingual Documentation & Automated CI**: Rebuilt `README.md` with one-line `agy plugin install` instructions, added `docs/README.en.md`, `scripts/test_lucky_ctl.py` (8 regression suites), and `.github/workflows/validate.yml` (Ubuntu + Windows matrix).

## [2.1.0] - 2026-12-20

### Added
- Added 5th light preset **极光晴雪 · 北欧晨曦 (`nordic-mist`)** (`#F2F6FA` / `#FFFFFF`, AAA `13.74:1`) and expanded `world-charms.md` to **28 countries/regions** (28-day deterministic cycle + regional aliases).
- Upgraded `export-cli` to match official Antigravity CLI native `colors` + 13-key `code` schema with alpha-composited subtle borders.
- Added Marketplace publishing metadata (`$schema`, `author`, `homepage`, `repository`, `license`, `keywords`) to `plugin.json`.

### Fixed
- Re-architected all 5 `assets/*-chat.svg` to viewport-less fluid 4-corner `120×120` anchors with `@media (max-width: 1020px)` auto-hide so wide tables and side-panel layouts remain 100% unobstructed.
- Added `configure_utf8_stdio()` for zero crashes on Windows `GBK` / `CP1252` terminals, full string-aware JSONC parsing, and atomic `tempfile` + `os.replace` writes.

## [2.0.0] - 2026-12-20

### Added
- Rebuilt artwork into watchmaking-grade astrolabe & geometric gold-filigree crests across 4 presets (`gilded-midnight`, `auspicious-ivory`, `emerald-clover`, `aegean-nazar`) plus `assets/logo.svg`.
- Introduced `scripts/lucky_ctl.py` and built-in skills `lucky-theme-tuner` and `daily-lucky-charm`.

## [1.0.0] - 2026-12-20

### Added
- Initial release with `Auspicious Ivory` (Light) and `Gilded Midnight` (Dark) themes and animated cultural lucky-charm SVG wallpapers.
