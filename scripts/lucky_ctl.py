#!/usr/bin/env python3
"""World Lucky Charms (v2.3.0) — Deterministic Plugin Control & Validation CLI.

Zero external dependencies (Python 3 stdlib only).
Subcommands:
  status                                  Inspect all 5 themes, opacity, motion, CLI sync & WCAG health
  opacity <preset> [--theme ID]           Presets: rich | standard | subtle | chat-off | all-off
  motion <on|off> [--theme ID]            Toggle SVG animations while keeping prefers-reduced-motion
  export-cli [--theme ID] [--apply-adaptive] Export native JSON themes to Antigravity CLI (& optional adaptive mode)
  draw [--date|--random|--country|--list] [--pretty] Draw or list cultural lucky charms from 28-country database
  palette [--theme ID] [--format FMT]     Audit full UI & 18-token syntax WCAG contrast ratios
  adaptive [--dark ID] [--light ID]       Generate follow-system dark/light pair sharing one preset label
  validate                                Run strict 0-error/0-warning theme, SVG, CLI bundle & manifest audit
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import random
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
THEMES_DIR = PLUGIN_ROOT / "themes"
ASSETS_DIR = PLUGIN_ROOT / "assets"
DOCS_DIR = PLUGIN_ROOT / "docs"
BUNDLED_CLI_DIR = DOCS_DIR / "cli-themes"
CHARMS_MD = PLUGIN_ROOT / "skills" / "daily-lucky-charm" / "references" / "world-charms.md"
CLI_ROOT_DIR = Path.home() / ".gemini" / "antigravity-cli"
CLI_THEMES_DIR = CLI_ROOT_DIR / "themes"
CLI_SETTINGS_PATH = CLI_ROOT_DIR / "settings.json"

THEME_ASSET_PREFIX = {
    "gilded-midnight": "midnight",
    "auspicious-ivory": "ivory",
    "emerald-clover": "emerald",
    "aegean-nazar": "aegean",
    "nordic-mist": "nordic",
}

ADAPTIVE_LABEL = "寰宇纳福 · 日夜自适应"
ADAPTIVE_IDS = {"dark": "lucky-auto-dark", "light": "lucky-auto-light"}
ADAPTIVE_DEFAULT_SOURCES = {"dark": "gilded-midnight", "light": "auspicious-ivory"}
ADAPTIVE_SOURCE_RE = re.compile(r"source=([a-z0-9-]+)")

THEME_ORDER = (
    "gilded-midnight",
    "auspicious-ivory",
    "emerald-clover",
    "aegean-nazar",
    "nordic-mist",
)

OFFICIAL_SYNTAX_KEYS = {
    "comment", "punctuation", "property", "deleted", "inserted", "tag",
    "constant", "number", "string", "attrName", "builtin", "operator",
    "variable", "attrValue", "keyword", "function", "className", "regex",
}

RESERVED_LABELS = {
    "both": {"Default", "Catppuccin", "Everforest", "Gruvbox Material"},
    "light": {"Default Light", "Legacy Light", "One Light", "Solarized Light"},
    "dark": {
        "Default Dark", "Legacy Dark", "Dracula", "Monokai", "Nord",
        "One Dark Pro", "Solarized Dark", "Tokyo Night", "Vesper",
    },
}

CHARM_SEARCH_ALIASES = {
    "中国结": ("盘长结",),
    "北欧": ("挪威", "瑞典", "芬兰", "冰岛", "丹麦"),
    "地中海": ("土耳其", "希腊", "意大利", "摩洛哥"),
    "凯尔特": ("爱尔兰", "苏格兰"),
    "东亚": ("中国", "日本", "韩国"),
    "南美": ("秘鲁", "巴西"),
    "美洲": ("秘鲁", "墨西哥", "巴西"),
    "欧洲": ("爱尔兰", "瑞典", "德国", "挪威", "意大利", "苏格兰", "波兰", "葡萄牙", "法国", "芬兰", "瑞士", "冰岛", "丹麦"),
    "亚洲": ("中国", "日本", "印度", "韩国", "泰国", "不丹"),
    "非洲": ("埃及", "摩洛哥", "埃塞俄比亚"),
    "大洋洲": ("新西兰",),
    "猫": ("招财猫",),
    "瓢虫": ("七星瓢虫",),
    "马蹄": ("马蹄铁",),
    "护身符": ("蓝眼睛", "爱琴蓝眼", "橡果护符", "红珊瑚角", "法蒂玛之手"),
}

ANIM_HOOK_ON = "/* LUCKY-ANIM-HOOK */"
ANIM_HOOK_OFF = "/* LUCKY-ANIM-HOOK-OFF */ *, *::before, *::after { animation: none !important; }"
PRM_BLOCK_STD = (
    "@media (prefers-reduced-motion: reduce) {\n"
    "      *, *::before, *::after { animation: none !important; transition: none !important; }\n"
    "    }"
)
PRM_BLOCK_ALWAYS = (
    "@media (prefers-reduced-motion: reduce) {\n"
    "      /* LUCKY-PRM-ALWAYS */ .dust-a, .dust-b, .dust-c { opacity: 0.45; }\n"
    "    }"
)


def configure_utf8_stdio() -> None:
    """Prevent UnicodeEncodeError on Windows GBK/CP936/CP1252 consoles."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def strip_jsonc(text: str) -> str:
    """Strip // line/inline comments, /* block comments */, and trailing commas while preserving strings."""
    out: list[str] = []
    i = 0
    n = len(text)
    in_str = False
    escape = False
    while i < n:
        ch = text[i]
        if in_str:
            out.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            i += 1
            continue
        if ch == '"':
            in_str = True
            out.append(ch)
            i += 1
        elif ch == "/" and i + 1 < n and text[i + 1] == "/":
            i += 2
            while i < n and text[i] != "\n":
                i += 1
        elif ch == "/" and i + 1 < n and text[i + 1] == "*":
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                i += 1
            i += 2
        else:
            out.append(ch)
            i += 1
    cleaned = "".join(out)
    res: list[str] = []
    i = 0
    n = len(cleaned)
    in_str = False
    escape = False
    while i < n:
        ch = cleaned[i]
        if in_str:
            res.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            i += 1
            continue
        if ch == '"':
            in_str = True
            res.append(ch)
            i += 1
        elif ch == ",":
            j = i + 1
            while j < n and cleaned[j] in " \t\r\n":
                j += 1
            if j < n and cleaned[j] in "}]":
                i += 1
            else:
                res.append(ch)
                i += 1
        else:
            res.append(ch)
            i += 1
    return "".join(res)


def extract_header_comment(text: str) -> str:
    m = re.search(r"(?m)^\s*(//.*)$", text)
    return m.group(1) if m else ""


def atomic_write_text(path: Path, content: str) -> None:
    """Atomically write UTF-8 LF text via temp file + os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        os.replace(tmp_path, path)
    except Exception:
        try:
            tmp_path.unlink(missing_ok=True)
        except Exception:
            pass
        raise


def load_theme(theme_id: str) -> tuple[dict, str]:
    path = THEMES_DIR / f"{theme_id}.json"
    raw = path.read_text(encoding="utf-8")
    return json.loads(strip_jsonc(raw)), extract_header_comment(raw)


def format_theme_json(data: dict, header_comment: str = "") -> str:
    body = json.dumps(data, indent=2, ensure_ascii=False)
    if header_comment:
        body = body.replace("{\n", f"{{\n  {header_comment}\n", 1)
    json.loads(strip_jsonc(body))
    return body + "\n"


def save_theme(theme_id: str, data: dict, header_comment: str = "") -> None:
    path = THEMES_DIR / f"{theme_id}.json"
    payload = format_theme_json(data, header_comment)
    atomic_write_text(path, payload)


def resolve_themes(theme_arg: str) -> list[str]:
    all_ids = sorted(THEME_ASSET_PREFIX.keys())
    if not theme_arg or theme_arg == "all":
        return all_ids
    if theme_arg not in THEME_ASSET_PREFIX:
        raise SystemExit(f"Unknown theme '{theme_arg}'. Available: {', '.join(all_ids)}")
    return [theme_arg]


def blend_rgba_over_rgb(fg_hex: str, bg_hex: str) -> str:
    """Alpha-composite an #rrggbbaa color over an opaque #rrggbb background."""
    fh = fg_hex.lstrip("#")
    bh = bg_hex.lstrip("#")
    if len(fh) == 6:
        return f"#{fh.upper()}"
    if len(fh) != 8 or len(bh) != 6:
        return fg_hex[:7]
    fr, fg, fb, fa = int(fh[0:2], 16), int(fh[2:4], 16), int(fh[4:6], 16), int(fh[6:8], 16) / 255.0
    br, bg, bb = int(bh[0:2], 16), int(bh[2:4], 16), int(bh[4:6], 16)
    r = round(fr * fa + br * (1.0 - fa))
    g = round(fg * fa + bg * (1.0 - fa))
    b = round(fb * fa + bb * (1.0 - fa))
    return f"#{r:02X}{g:02X}{b:02X}"


def lum(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    h = h[:6]
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    lin = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(c1: str, c2: str) -> float:
    l1, l2 = sorted((lum(c1), lum(c2)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def theme_min_cr(data: dict) -> tuple[float, float]:
    s = data["seeds"]
    body_min = min(
        contrast_ratio(s["foreground"], s["background"]),
        contrast_ratio(s["foreground"], s["card"]),
        contrast_ratio(s["foreground"], s["cardStrong"]),
    )
    all_min = contrast_ratio(s["primaryForeground"], s["primary"])
    for k in ("foreground", "codeForeground", "link", "success", "warning", "error"):
        for bg in (s["background"], s["card"], s["cardStrong"]):
            all_min = min(all_min, contrast_ratio(s[k], bg))
    for v in data["syntax"].values():
        for bg in (s["background"], s["card"], s["cardStrong"]):
            all_min = min(all_min, contrast_ratio(v, bg))
    return body_min, all_min


def build_cli_theme_dict(data: dict) -> dict:
    """Build native Antigravity CLI theme object matching https://antigravity.google/docs/themes.md."""
    s = data["seeds"]
    syn = data["syntax"]
    bg = s["background"]
    is_light = data["mode"].lower() == "light"
    border_hex = blend_rgba_over_rgb(s["cardBorder"], bg)
    return {
        "name": f"World Lucky - {data['label']}",
        "base": "light" if is_light else "dark",
        "light": is_light,
        "paintScreen": True,
        "cursor": s["primary"],
        "colors": {
            "bg": bg,
            "fg": s["foreground"],
            "accent": s["primary"],
            "border": border_hex,
            "userFg": s["primary"],
            "agentFg": s["success"],
            "addFg": syn["inserted"],
            "removeFg": syn["deleted"],
            "lineNumFg": syn["comment"],
            "toolFg": s["link"],
            "taskFg": s["warning"],
            "errorFg": s["error"],
            "warningFg": s["warning"],
            "linkFg": s["link"],
            "mutedFg": syn["comment"],
            "dimFg": syn["punctuation"],
        },
        "code": {
            "keyword": syn["keyword"],
            "string": syn["string"],
            "comment": syn["comment"],
            "number": syn["number"],
            "type": syn["className"],
            "func": syn["function"],
            "atom": syn["constant"],
            "variable": syn["variable"],
            "builtin": syn["builtin"],
            "operator": syn["operator"],
            "meta": syn["attrName"],
            "property": syn["property"],
            "tag": syn["tag"],
        },
    }


def build_adaptive_theme(source_id: str, mode: str) -> tuple[dict, str]:
    """Derive a follow-system theme that shares ADAPTIVE_LABEL across dark/light modes."""
    src, _ = load_theme(source_id)
    if src["mode"].lower() != mode:
        raise SystemExit(f"Adaptive {mode} source '{source_id}' must be a {mode} theme (got mode={src['mode']}).")
    data = {
        "id": ADAPTIVE_IDS[mode],
        "label": ADAPTIVE_LABEL,
        "mode": mode,
        "seeds": src["seeds"],
        "syntax": src["syntax"],
        "wallpapers": src.get("wallpapers", {}),
    }
    header = f"// World Lucky Charms — 日夜自适应 ({mode}) · source={source_id} · 由 lucky_ctl.py adaptive 自动生成，请勿手改"
    return data, header


def current_adaptive_sources() -> dict[str, str]:
    sources = dict(ADAPTIVE_DEFAULT_SOURCES)
    for mode, aid in ADAPTIVE_IDS.items():
        path = THEMES_DIR / f"{aid}.json"
        if path.is_file():
            m = ADAPTIVE_SOURCE_RE.search(extract_header_comment(path.read_text(encoding="utf-8")))
            if m and m.group(1) in THEME_ASSET_PREFIX:
                sources[mode] = m.group(1)
    return sources


def sync_adaptive(dark: str | None = None, light: str | None = None) -> dict[str, str]:
    sources = current_adaptive_sources()
    if dark:
        sources["dark"] = dark
    if light:
        sources["light"] = light
    for mode, sid in sources.items():
        if sid not in THEME_ASSET_PREFIX:
            raise SystemExit(f"Unknown adaptive {mode} source '{sid}'.")
    staged = []
    for mode, sid in sources.items():
        data, header = build_adaptive_theme(sid, mode)
        staged.append((THEMES_DIR / f"{ADAPTIVE_IDS[mode]}.json", format_theme_json(data, header)))
    for path, payload in staged:
        atomic_write_text(path, payload)
    return sources


def cmd_adaptive(args: argparse.Namespace) -> int:
    sources = sync_adaptive(args.dark, args.light)
    print(f"[OK] 「{ADAPTIVE_LABEL}」: dark={sources['dark']} | light={sources['light']}")
    print("     在 Settings > Appearance 把外观模式设为跟随系统(System)，Preset 选「" + ADAPTIVE_LABEL + "」即可随系统亮暗自动切换。")
    return 0


def cmd_status(_args: argparse.Namespace) -> int:
    print(f"{'Theme ID':<18} {'Mode':<6} {'Home Op':<8} {'Chat Op':<8} {'Motion':<7} {'CLI':<5} {'Card':<8} {'Body AAA':<9} {'Min AA'}")
    print("-" * 92)
    for tid in sorted(THEME_ASSET_PREFIX.keys()):
        data, _ = load_theme(tid)
        wp = data.get("wallpapers", {})
        h_op = str(wp["home"]["opacity"]) if "home" in wp else "OFF"
        c_op = str(wp["chat"]["opacity"]) if "chat" in wp else "OFF"
        prefix = THEME_ASSET_PREFIX[tid]
        h_raw = (ASSETS_DIR / f"{prefix}-home.svg").read_text(encoding="utf-8")
        c_raw = (ASSETS_DIR / f"{prefix}-chat.svg").read_text(encoding="utf-8")
        h_off = "LUCKY-ANIM-HOOK-OFF" in h_raw
        c_off = "LUCKY-ANIM-HOOK-OFF" in c_raw
        h_alw = "LUCKY-PRM-ALWAYS" in h_raw
        c_alw = "LUCKY-PRM-ALWAYS" in c_raw
        if h_off and c_off:
            motion = "OFF"
        elif not h_off and not c_off and h_alw and c_alw:
            motion = "ALWAYS"
        elif not h_off and not c_off and not h_alw and not c_alw:
            motion = "ON"
        else:
            motion = "MIXED"
        cli_synced = "YES" if (CLI_THEMES_DIR / f"world-lucky-{tid}.json").is_file() else "NO"
        body_cr, min_cr = theme_min_cr(data)
        print(
            f"{tid:<18} {data['mode']:<6} {h_op:<8} {c_op:<8} {motion:<7} {cli_synced:<5} "
            f"{data['seeds']['card']:<8} {body_cr:>5.2f}:1   {min_cr:>4.2f}:1"
        )
    src = current_adaptive_sources()
    print("-" * 92)
    print(f"Adaptive 「{ADAPTIVE_LABEL}」: dark={src['dark']} | light={src['light']}")
    return 0


def cmd_opacity(args: argparse.Namespace) -> int:
    presets = {
        "rich": (1, 1),
        "standard": (1, 0.9),
        "subtle": (0.55, 0.45),
        "chat-off": ("keep_or_default", None),
        "all-off": (None, None),
    }
    h_spec, c_spec = presets[args.preset]
    targets = resolve_themes(args.theme)

    staged: list[tuple[str, str, list[str]]] = []
    for tid in targets:
        data, hdr = load_theme(tid)
        prefix = THEME_ASSET_PREFIX[tid]
        wp = data.setdefault("wallpapers", {})
        if h_spec is None:
            wp.pop("home", None)
        elif h_spec == "keep_or_default":
            if "home" not in wp:
                wp["home"] = {"src": f"assets/{prefix}-home.svg", "rendering": "auto", "opacity": 1}
        else:
            wp["home"] = {"src": f"assets/{prefix}-home.svg", "rendering": "auto", "opacity": h_spec}
        if c_spec is None:
            wp.pop("chat", None)
        else:
            wp["chat"] = {"src": f"assets/{prefix}-chat.svg", "rendering": "auto", "opacity": c_spec}
        staged.append((tid, format_theme_json(data, hdr), list(wp.keys())))

    for tid, payload, wp_keys in staged:
        atomic_write_text(THEMES_DIR / f"{tid}.json", payload)
        print(f"[OK] {tid}: preset={args.preset} -> wallpapers={wp_keys}")
    sync_adaptive()
    return 0


def cmd_motion(args: argparse.Namespace) -> int:
    targets = resolve_themes(args.theme)
    mode = args.state

    staged: list[tuple[Path, str]] = []
    for tid in targets:
        prefix = THEME_ASSET_PREFIX[tid]
        for kind in ("home", "chat"):
            sf = ASSETS_DIR / f"{prefix}-{kind}.svg"
            raw = sf.read_text(encoding="utf-8")
            updated = raw
            if mode == "off":
                updated = updated.replace(PRM_BLOCK_ALWAYS, PRM_BLOCK_STD)
                updated = updated.replace(ANIM_HOOK_ON, ANIM_HOOK_OFF) if ANIM_HOOK_OFF not in updated else updated
            elif mode == "on":
                updated = updated.replace(ANIM_HOOK_OFF, ANIM_HOOK_ON)
                updated = updated.replace(PRM_BLOCK_ALWAYS, PRM_BLOCK_STD)
            else:  # always: run calmly even when OS reduced-motion is enabled
                updated = updated.replace(ANIM_HOOK_OFF, ANIM_HOOK_ON)
                updated = updated.replace(PRM_BLOCK_STD, PRM_BLOCK_ALWAYS)
            ET.fromstring(updated)
            staged.append((sf, updated))

    for sf, updated in staged:
        atomic_write_text(sf, updated)
        print(f"[OK] {sf.name}: motion={mode.upper()}")
    return 0


def cmd_export_cli(args: argparse.Namespace) -> int:
    """Export native Antigravity CLI themes and optionally configure adaptive dark/light settings."""
    out_dir = Path(args.out_dir).expanduser().resolve() if args.out_dir else CLI_THEMES_DIR
    targets = list(resolve_themes(args.theme))

    dark_label = ""
    light_label = ""
    settings_path: Path | None = None
    merged_settings_payload = ""

    if args.apply_adaptive:
        if args.dark not in THEME_ASSET_PREFIX:
            raise SystemExit(f"Unknown --dark theme '{args.dark}'.")
        if args.light not in THEME_ASSET_PREFIX:
            raise SystemExit(f"Unknown --light theme '{args.light}'.")
        dark_data, _ = load_theme(args.dark)
        light_data, _ = load_theme(args.light)
        if dark_data["mode"].lower() != "dark":
            raise SystemExit(f"--dark theme '{args.dark}' must be a dark theme (got mode={dark_data['mode']}).")
        if light_data["mode"].lower() != "light":
            raise SystemExit(f"--light theme '{args.light}' must be a light theme (got mode={light_data['mode']}).")
        dark_label = f"World Lucky - {dark_data['label']}"
        light_label = f"World Lucky - {light_data['label']}"
        for req_id in (args.dark, args.light):
            if req_id not in targets:
                targets.append(req_id)

        settings_path = Path(args.settings_path).expanduser().resolve() if args.settings_path else CLI_SETTINGS_PATH
        existing: dict = {}
        if settings_path.is_file():
            raw_settings = settings_path.read_text(encoding="utf-8").strip()
            if raw_settings:
                try:
                    parsed = json.loads(strip_jsonc(raw_settings))
                except Exception as exc:
                    raise SystemExit(f"Refusing to overwrite malformed CLI settings at {settings_path}: {exc}")
                if not isinstance(parsed, dict):
                    raise SystemExit(f"Refusing to overwrite non-object CLI settings at {settings_path}.")
                existing = parsed
        existing["colorScheme"] = "adaptive"
        existing["darkColorScheme"] = dark_label
        existing["lightColorScheme"] = light_label
        merged_settings_payload = json.dumps(existing, indent=2, ensure_ascii=False) + "\n"
        json.loads(merged_settings_payload)

    staged: list[tuple[Path, str]] = []
    for tid in targets:
        data, _ = load_theme(tid)
        cli_obj = build_cli_theme_dict(data)
        payload = json.dumps(cli_obj, indent=2, ensure_ascii=False) + "\n"
        json.loads(payload)
        staged.append((out_dir / f"world-lucky-{tid}.json", payload))

    out_dir.mkdir(parents=True, exist_ok=True)
    for out_path, payload in staged:
        atomic_write_text(out_path, payload)
        print(f"[OK] Exported -> {out_path}")

    if args.apply_adaptive and settings_path is not None:
        atomic_write_text(settings_path, merged_settings_payload)
        print(f"[OK] Adaptive CLI mode enabled in {settings_path} (dark='{dark_label}', light='{light_label}')")
    return 0


def parse_charms() -> list[dict]:
    entries = []
    for line in CHARMS_MD.read_text(encoding="utf-8").splitlines():
        if not re.match(r"^\|\s*\d+\s*\|", line):
            continue
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cols) >= 8:
            entries.append({
                "id": int(cols[0]),
                "country": cols[1],
                "charm": cols[2],
                "native_name": cols[3],
                "origin": cols[4],
                "meaning": cols[5],
                "colors": cols[6],
                "theme_id": cols[7].strip("`"),
            })
    return entries


def format_pretty_charm(item: dict) -> str:
    theme_data, _ = load_theme(item["theme_id"])
    lines = [
        f"┏━━ 今日寰宇好运签 · #{item['id']:02d} {item['country']}「{item['charm']}」",
        f"┃ 文化徽记 : {item['native_name']} · {item['meaning']}",
        f"┃ 民俗由来 : {item['origin']}（{item['origin_length']} 字）",
        f"┃ 传统吉色 : {item['colors']}",
        f"┃ 契合主题 : {theme_data['label']} ({item['theme_id']}, {theme_data['seeds']['primary']})",
        f"┃ 时段建议 : {item['time_recommendation']}",
        "┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
    ]
    return "\n".join(lines)


def cmd_draw(args: argparse.Namespace) -> int:
    entries = parse_charms()
    if not entries:
        raise SystemExit("No charm entries parsed from world-charms.md")

    if args.list:
        if args.pretty:
            print(f"{'#':<4} {'国家/地区':<10} {'幸运象征':<12} {'推荐主题 ID':<18} {'核心寓意'}")
            print("-" * 78)
            for e in entries:
                print(f"{e['id']:02d}   {e['country']:<10} {e['charm']:<12} {e['theme_id']:<18} {e['meaning']}")
        else:
            print(json.dumps(entries, ensure_ascii=False, indent=2))
        return 0

    chosen = None
    if args.country is not None:
        q = args.country.strip().lower()
        if not q:
            raise SystemExit("Invalid --country value: query cannot be empty.")
        matches = [
            e for e in entries
            if q in e["country"].lower() or q in e["charm"].lower() or q in e["native_name"].lower()
        ]
        if not matches:
            alias_terms = CHARM_SEARCH_ALIASES.get(q, ())
            if alias_terms:
                matches = [
                    e for e in entries
                    if any(t.lower() in e["country"].lower() or t.lower() in e["charm"].lower() for t in alias_terms)
                ]
        if not matches:
            matches = [
                e for e in entries
                if q in e["origin"].lower() or q in e["meaning"].lower()
            ]
        if not matches:
            raise SystemExit(f"No charm matched '{args.country}'.")
        chosen = matches[datetime.date.today().toordinal() % len(matches)]
    elif args.random:
        chosen = random.choice(entries)
    else:
        if args.date is not None:
            try:
                dt = datetime.date.fromisoformat(args.date.strip())
            except ValueError:
                raise SystemExit(f"Invalid --date '{args.date}'. Expected ISO format YYYY-MM-DD.")
        else:
            dt = datetime.date.today()
        chosen = entries[dt.toordinal() % len(entries)]

    hour = datetime.datetime.now().hour
    if 7 <= hour < 18:
        time_tip = "日间自然光时段，适合暖调「宣纸朱金」(auspicious-ivory) 或清冷「极光晴雪」(nordic-mist)"
    elif 18 <= hour < 22:
        time_tip = "傍晚至夜间专注时段，适合主力「星夜鎏金」(gilded-midnight) 或冷静「爱琴蓝眼」(aegean-nazar)"
    else:
        time_tip = "深夜长续航时段，推荐护眼低刺激的「翡翠四叶」(emerald-clover) 或「星夜鎏金」(gilded-midnight)"

    out = dict(chosen)
    out["origin_length"] = len(chosen["origin"])
    out["time_recommendation"] = time_tip
    if args.pretty:
        print(format_pretty_charm(out))
    else:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def build_palette_audit(theme_id: str) -> dict:
    data, _ = load_theme(theme_id)
    s = data["seeds"]
    syn = data["syntax"]
    bgs = (s["background"], s["card"], s["cardStrong"])
    body_cr, min_cr = theme_min_cr(data)

    ui_tokens = {}
    for key in ("foreground", "primary", "codeForeground", "link", "success", "warning", "error"):
        crs = [round(contrast_ratio(s[key], bg), 2) for bg in bgs]
        ui_tokens[key] = {
            "hex": s[key],
            "on_background": crs[0],
            "on_card": crs[1],
            "on_cardStrong": crs[2],
            "min_cr": min(crs),
        }
    btn_cr = round(contrast_ratio(s["primaryForeground"], s["primary"]), 2)

    syntax_tokens = {}
    for key in sorted(syn.keys()):
        crs = [round(contrast_ratio(syn[key], bg), 2) for bg in bgs]
        syntax_tokens[key] = {
            "hex": syn[key],
            "on_background": crs[0],
            "on_card": crs[1],
            "on_cardStrong": crs[2],
            "min_cr": min(crs),
        }

    return {
        "id": theme_id,
        "label": data["label"],
        "mode": data["mode"],
        "surfaces": {
            "background": s["background"],
            "sidebar": s["sidebar"],
            "sidebarStrong": s["sidebarStrong"],
            "card": s["card"],
            "cardStrong": s["cardStrong"],
            "cliBorderBlended": blend_rgba_over_rgb(s["cardBorder"], s["background"]),
        },
        "primaryButton": {
            "fg": s["primaryForeground"],
            "bg": s["primary"],
            "contrast": btn_cr,
        },
        "summary": {
            "body_min_aaa": round(body_cr, 2),
            "overall_min_aa": round(min_cr, 2),
        },
        "ui_tokens": ui_tokens,
        "syntax_tokens": syntax_tokens,
    }


def cmd_palette(args: argparse.Namespace) -> int:
    ordered = [t for t in THEME_ORDER if t in THEME_ASSET_PREFIX]
    targets = ordered if (not args.theme or args.theme == "all") else resolve_themes(args.theme)
    audits = [build_palette_audit(tid) for tid in targets]

    if args.format == "json":
        print(json.dumps(audits, ensure_ascii=False, indent=2))
        return 0

    if args.format == "markdown":
        for a in audits:
            sf = a["surfaces"]
            pb = a["primaryButton"]
            print(f"### {a['label']} (`{a['id']}`, `{a['mode']}`)")
            print()
            print(
                f"- **Surfaces**: `background/sidebar` `{sf['background']}` · `card` `{sf['card']}` · "
                f"`cardStrong` `{sf['cardStrong']}` · `sidebarStrong` `{sf['sidebarStrong']}` · "
                f"CLI `border` `{sf['cliBorderBlended']}`"
            )
            print(
                f"- **Primary CTA**: `{pb['fg']}` on `{pb['bg']}` (**{pb['contrast']:.2f}:1**) · "
                f"**Body AAA Floor**: **{a['summary']['body_min_aaa']:.2f}:1** · "
                f"**Overall AA Floor**: **{a['summary']['overall_min_aa']:.2f}:1**"
            )
            print()
            print("| Category | Token | Hex | vs `background` | vs `card` | vs `cardStrong` | Min CR |")
            print("| :--- | :--- | :---: | :---: | :---: | :---: | :---: |")
            for k, v in a["ui_tokens"].items():
                print(
                    f"| UI Seed | `{k}` | `{v['hex']}` | {v['on_background']:.2f}:1 | "
                    f"{v['on_card']:.2f}:1 | {v['on_cardStrong']:.2f}:1 | **{v['min_cr']:.2f}:1** |"
                )
            for k, v in a["syntax_tokens"].items():
                print(
                    f"| Syntax | `{k}` | `{v['hex']}` | {v['on_background']:.2f}:1 | "
                    f"{v['on_card']:.2f}:1 | {v['on_cardStrong']:.2f}:1 | **{v['min_cr']:.2f}:1** |"
                )
            print()
        return 0

    for a in audits:
        sf = a["surfaces"]
        print(
            f"=== {a['label']} ({a['id']}, {a['mode']}) | bg={sf['background']} card={sf['card']} "
            f"cardStrong={sf['cardStrong']} | Body AAA={a['summary']['body_min_aaa']:.2f}:1 "
            f"Min AA={a['summary']['overall_min_aa']:.2f}:1 ==="
        )
        print(f"  {'Token':<18} {'Hex':<9} {'vs bg':<9} {'vs card':<9} {'vs strong':<10} {'Min CR'}")
        for k, v in a["ui_tokens"].items():
            print(
                f"  ui.{k:<15} {v['hex']:<9} {v['on_background']:>5.2f}:1   "
                f"{v['on_card']:>5.2f}:1   {v['on_cardStrong']:>5.2f}:1    {v['min_cr']:>5.2f}:1"
            )
        for k, v in a["syntax_tokens"].items():
            print(
                f"  syn.{k:<14} {v['hex']:<9} {v['on_background']:>5.2f}:1   "
                f"{v['on_card']:>5.2f}:1   {v['on_cardStrong']:>5.2f}:1    {v['min_cr']:>5.2f}:1"
            )
    return 0


def validate_svg_file(sf: Path, errors: list[str], require_wallpaper_hooks: bool = True) -> None:
    if not sf.is_file():
        errors.append(f"missing {sf.name}")
        return
    raw = sf.read_text(encoding="utf-8")
    if len(raw.encode("utf-8")) > 524288 or "<!DOCTYPE" in raw or "<script" in raw.lower():
        errors.append(f"{sf.name}: size/DTD/script violation")
    try:
        ET.fromstring(raw)
    except ET.ParseError as exc:
        errors.append(f"{sf.name}: invalid XML ({exc})")
        return

    all_ids = re.findall(r'\bid="([^"]+)"', raw)
    dup_ids = sorted(x for x in set(all_ids) if all_ids.count(x) > 1)
    if dup_ids:
        errors.append(f"{sf.name}: duplicate SVG ids {dup_ids}")
    ids = set(all_ids)
    refs = set(re.findall(r"url\(#([^)]+)\)", raw)) | set(re.findall(r'href="#([^"]+)"', raw))
    missing_refs = sorted(refs - ids)
    if missing_refs:
        errors.append(f"{sf.name}: broken SVG refs {missing_refs}")

    if require_wallpaper_hooks:
        for req in ("edgeFeatherH", "edgeFeatherV", "prefers-reduced-motion: reduce", "max-width: 768px", "max-width: 480px", "LUCKY-ANIM-HOOK"):
            if req not in raw:
                errors.append(f"{sf.name}: missing {req}")
        durs = [float(x) for x in re.findall(r"animation:[^;]*?\b(\d+(?:\.\d+)?)s\b", raw)]
        bad = [x for x in durs if x < 12.0 or x > 28.0]
        if bad:
            errors.append(f"{sf.name}: animation duration outside 12-28s: {bad}")


def cmd_validate(_args: argparse.Namespace) -> int:
    errors: list[str] = []
    warnings: list[str] = []

    try:
        pj = json.loads(strip_jsonc((PLUGIN_ROOT / "plugin.json").read_text(encoding="utf-8")))
    except Exception as exc:
        errors.append(f"plugin.json parse error: {exc}")
        pj = {}

    allowed = {
        "$schema", "name", "displayName", "version", "description", "logo",
        "suggestedPrompts", "skills", "author", "homepage", "repository",
        "license", "keywords", "disabled",
    }
    extra_keys = set(pj) - allowed
    if extra_keys:
        errors.append(f"plugin.json unknown keys: {sorted(extra_keys)}")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", pj.get("name", "")):
        errors.append(f"plugin.json name not kebab-case: {pj.get('name')}")
    if not pj.get("displayName"):
        errors.append("plugin.json missing displayName")
    if not pj.get("version"):
        errors.append("plugin.json missing version")
    if not pj.get("author"):
        errors.append("plugin.json missing author (required for Marketplace publishing)")
    logo_rel = pj.get("logo", "")
    logo_path = (PLUGIN_ROOT / logo_rel).resolve() if logo_rel else None
    if not logo_path or not logo_path.is_file() or not str(logo_path).startswith(str(PLUGIN_ROOT.resolve())):
        errors.append("plugin.json logo missing or outside plugin root")
    if len(pj.get("suggestedPrompts", [])) != 3:
        errors.append("suggestedPrompts must have exactly 3 items")
    if not (PLUGIN_ROOT / "README.md").is_file():
        errors.append("README.md missing")

    hex6 = re.compile(r"^#[0-9A-Fa-f]{6}$")
    hex_any = re.compile(r"^#([0-9A-Fa-f]{3}|[0-9A-Fa-f]{6}|[0-9A-Fa-f]{8})$")
    theme_files = sorted(THEMES_DIR.glob("*.json"))
    seen_ids: set[str] = set()
    seen_mode_labels: set[tuple[str, str]] = set()
    parsed_themes: dict[str, dict] = {}

    for tf in theme_files:
        tid = tf.stem
        raw_bytes = tf.read_bytes()
        if len(raw_bytes) > 65536:
            errors.append(f"{tf.name}: exceeds 64 KiB limit ({len(raw_bytes)}B)")
        try:
            data = json.loads(strip_jsonc(raw_bytes.decode("utf-8")))
        except Exception as exc:
            errors.append(f"{tf.name}: JSONC parse error ({exc})")
            continue
        parsed_themes[tid] = data

        declared_id = data.get("id", tid)
        if declared_id in seen_ids:
            errors.append(f"{tf.name}: duplicate theme id '{declared_id}'")
        seen_ids.add(declared_id)

        mode = str(data.get("mode", "")).lower()
        if mode not in {"dark", "light"}:
            errors.append(f"{tf.name}: invalid mode '{data.get('mode')}'")
            continue
        label = str(data.get("label", declared_id))
        if label in RESERVED_LABELS["both"] or label in RESERVED_LABELS[mode]:
            errors.append(f"{tf.name}: reserved built-in label '{label}'")
        if (mode, label) in seen_mode_labels:
            errors.append(f"{tf.name}: duplicate ({mode}, '{label}')")
        seen_mode_labels.add((mode, label))

        s = data.get("seeds", {})
        syn = data.get("syntax", {})
        if not isinstance(s, dict) or not isinstance(syn, dict):
            errors.append(f"{tf.name}: seeds/syntax must be objects")
            continue

        if s.get("background") != s.get("sidebar"):
            errors.append(f"{tid}: background != sidebar")
        for ck in ("card", "cardStrong", "background", "sidebar", "sidebarStrong", "foreground", "primary", "primaryForeground", "codeForeground"):
            if not hex6.match(str(s.get(ck, ""))):
                errors.append(f"{tid}: {ck}={s.get(ck)} is not opaque 6-digit hex")
        for ek in ("homeGlow", "border", "cardBorder", "link", "success", "warning", "error", "borderStrong", "cardBorderStrong"):
            if ek in s and not hex_any.match(str(s[ek])):
                errors.append(f"{tid}: {ek}={s[ek]} is not valid hex")

        missing_syn = sorted(OFFICIAL_SYNTAX_KEYS - set(syn))
        extra_syn = sorted(set(syn) - OFFICIAL_SYNTAX_KEYS)
        if missing_syn:
            errors.append(f"{tid}: missing syntax keys {missing_syn}")
        if extra_syn:
            errors.append(f"{tid}: unknown syntax keys {extra_syn}")
        for sk, sv in syn.items():
            if not hex6.match(str(sv)):
                errors.append(f"{tid}: syntax.{sk}={sv} is not 6-digit hex")

        if not missing_syn and all(hex6.match(str(s.get(k, ""))) for k in ("foreground", "background", "card", "cardStrong", "primary", "primaryForeground", "codeForeground", "link", "success", "warning", "error")):
            body_cr, min_cr = theme_min_cr(data)
            if body_cr < 7.0:
                warnings.append(f"{tid}: body CR {body_cr:.2f} < 7.0 AAA")
            if min_cr < 4.5:
                errors.append(f"{tid}: min AA CR {min_cr:.2f} < 4.5")

        wp = data.get("wallpapers", {})
        if not isinstance(wp, dict):
            errors.append(f"{tid}: wallpapers must be an object")
        else:
            for surface, cfg in wp.items():
                if surface not in {"home", "chat", "chatColumn"}:
                    errors.append(f"{tid}: unknown wallpaper surface '{surface}'")
                    continue
                if not isinstance(cfg, dict):
                    errors.append(f"{tid}: wallpapers.{surface} must be an object")
                    continue
                src = cfg.get("src", "")
                if not isinstance(src, str) or not src or Path(src).is_absolute() or "://" in src:
                    errors.append(f"{tid}: wallpapers.{surface}.src invalid '{src}'")
                else:
                    resolved = (PLUGIN_ROOT / src).resolve()
                    if not str(resolved).startswith(str(PLUGIN_ROOT.resolve())) or not resolved.is_file():
                        errors.append(f"{tid}: wallpapers.{surface}.src missing or escapes root '{src}'")
                rendering = cfg.get("rendering", "auto")
                if rendering not in {"auto", "pixelated"}:
                    errors.append(f"{tid}: wallpapers.{surface}.rendering invalid '{rendering}'")
                opacity = cfg.get("opacity", 1)
                if not isinstance(opacity, (int, float)) or isinstance(opacity, bool) or not (0 < opacity <= 1):
                    errors.append(f"{tid}: wallpapers.{surface}.opacity must be in (0, 1], got {opacity!r}")

    for tid, prefix in sorted(THEME_ASSET_PREFIX.items()):
        if tid not in seen_ids:
            errors.append(f"missing theme file themes/{tid}.json")
        for kind in ("home", "chat"):
            validate_svg_file(ASSETS_DIR / f"{prefix}-{kind}.svg", errors, require_wallpaper_hooks=True)

    validate_svg_file(ASSETS_DIR / "logo.svg", errors, require_wallpaper_hooks=False)

    if DOCS_DIR.is_dir():
        for doc_svg in sorted(DOCS_DIR.glob("*.svg")):
            validate_svg_file(doc_svg, errors, require_wallpaper_hooks=False)

    adaptive_values = set(ADAPTIVE_IDS.values())
    adaptive_sources = current_adaptive_sources()
    for mode, aid in ADAPTIVE_IDS.items():
        if aid not in parsed_themes:
            errors.append(f"missing adaptive theme themes/{aid}.json (run: lucky_ctl.py adaptive)")
            continue
        try:
            expected, _ = build_adaptive_theme(adaptive_sources[mode], mode)
        except SystemExit as exc:
            errors.append(str(exc))
            continue
        if parsed_themes[aid] != expected:
            errors.append(f"themes/{aid}.json out of sync with {adaptive_sources[mode]} (run: lucky_ctl.py adaptive)")

    if BUNDLED_CLI_DIR.is_dir():
        for tid, tdata in sorted(parsed_themes.items()):
            if tid in adaptive_values:
                continue
            bundled_file = BUNDLED_CLI_DIR / f"world-lucky-{tid}.json"
            if not bundled_file.is_file():
                errors.append(f"docs/cli-themes missing world-lucky-{tid}.json")
                continue
            try:
                actual_cli = json.loads(bundled_file.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append(f"{bundled_file.name}: invalid JSON ({exc})")
                continue
            expected_cli = build_cli_theme_dict(tdata)
            if actual_cli != expected_cli:
                errors.append(f"docs/cli-themes/{bundled_file.name} out of sync with themes/{tid}.json")

    skills_dir = PLUGIN_ROOT / "skills"
    if skills_dir.is_dir():
        for sk_dir in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
            sk_md = sk_dir / "SKILL.md"
            if not sk_md.is_file():
                errors.append(f"skills/{sk_dir.name}: missing SKILL.md")
                continue
            m = re.search(r"(?m)^name:\s*(\S+)\s*$", sk_md.read_text(encoding="utf-8"))
            if not m or m.group(1) != sk_dir.name:
                errors.append(f"skills/{sk_dir.name}/SKILL.md: frontmatter name mismatch")

    entries = parse_charms()
    if len(entries) < 24:
        errors.append(f"world-charms.md has only {len(entries)} entries (<24)")
    over = [(e["country"], len(e["origin"])) for e in entries if len(e["origin"]) > 50]
    if over:
        errors.append(f"origins > 50 chars: {over}")
    bad_themes = [(e["country"], e["theme_id"]) for e in entries if e["theme_id"] not in THEME_ASSET_PREFIX]
    if bad_themes:
        errors.append(f"unknown theme_ids in world-charms.md: {bad_themes}")

    print(f"Themes: {len(theme_files)} | Charms: {len(entries)} | Errors: {len(errors)} | Warnings: {len(warnings)}")
    for e in errors:
        print("  [ERROR]", e)
    for w in warnings:
        print("  [WARN] ", w)
    return 1 if errors or warnings else 0


def main() -> int:
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(description="World Lucky Charms Control CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status")

    p_op = sub.add_parser("opacity")
    p_op.add_argument("preset", choices=["rich", "standard", "subtle", "chat-off", "all-off"])
    p_op.add_argument("--theme", default="all")

    p_mo = sub.add_parser("motion")
    p_mo.add_argument("state", choices=["on", "off", "always"])
    p_mo.add_argument("--theme", default="all")

    p_ex = sub.add_parser("export-cli")
    p_ex.add_argument("--theme", default="all")
    p_ex.add_argument("--out-dir", default=None, help="Custom output directory for CLI theme JSON files")
    p_ex.add_argument("--apply-adaptive", action="store_true", help="Non-destructively set adaptive dark/light themes in CLI settings.json")
    p_ex.add_argument("--dark", default="gilded-midnight", help="Dark theme ID for --apply-adaptive")
    p_ex.add_argument("--light", default="auspicious-ivory", help="Light theme ID for --apply-adaptive")
    p_ex.add_argument("--settings-path", default=None, help="Override CLI settings.json path")

    p_dr = sub.add_parser("draw")
    dr_group = p_dr.add_mutually_exclusive_group()
    dr_group.add_argument("--date", default=None)
    dr_group.add_argument("--random", action="store_true")
    dr_group.add_argument("--country", default=None)
    dr_group.add_argument("--list", action="store_true", help="List all 28 cultural lucky charms")
    p_dr.add_argument("--pretty", action="store_true", help="Format output as a terminal card or aligned table")

    p_pal = sub.add_parser("palette")
    p_pal.add_argument("--theme", default="all")
    p_pal.add_argument("--format", choices=["table", "markdown", "json"], default="table")

    p_ad = sub.add_parser("adaptive", help="Generate follow-system dark/light pair sharing one preset label")
    p_ad.add_argument("--dark", default=None, help="Dark source theme ID (default gilded-midnight)")
    p_ad.add_argument("--light", default=None, help="Light source theme ID (default auspicious-ivory)")

    sub.add_parser("validate")

    args = parser.parse_args()
    return {
        "status": cmd_status,
        "opacity": cmd_opacity,
        "motion": cmd_motion,
        "export-cli": cmd_export_cli,
        "draw": cmd_draw,
        "palette": cmd_palette,
        "adaptive": cmd_adaptive,
        "validate": cmd_validate,
    }[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
