#!/usr/bin/env python3
"""World Lucky Charms (v2.1.0) — Deterministic Plugin Control & Validation CLI.

Zero external dependencies (Python 3 stdlib only).
Subcommands:
  status                         Inspect all 5 themes, opacity, motion, CLI sync & WCAG health
  opacity <preset> [--theme ID]  Presets: rich | standard | subtle | chat-off | all-off
  motion <on|off> [--theme ID]   Toggle SVG animations while keeping prefers-reduced-motion
  export-cli [--theme ID]        Export native JSON themes to ~/.gemini/antigravity-cli/themes/
  draw [--date|--random|--country] Draw a daily cultural lucky charm from 28-country database
  validate                       Run strict 0-error/0-warning theme, SVG & manifest audit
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
CHARMS_MD = PLUGIN_ROOT / "skills" / "daily-lucky-charm" / "references" / "world-charms.md"
CLI_THEMES_DIR = Path.home() / ".gemini" / "antigravity-cli" / "themes"

THEME_ASSET_PREFIX = {
    "gilded-midnight": "midnight",
    "auspicious-ivory": "ivory",
    "emerald-clover": "emerald",
    "aegean-nazar": "aegean",
    "nordic-mist": "nordic",
}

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
    # Remove trailing commas before closing } or ] outside strings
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
                i += 1  # skip trailing comma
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
    # Verify round-trip parse before writing to disk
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


def cmd_status(_args: argparse.Namespace) -> int:
    print(f"{'Theme ID':<18} {'Mode':<6} {'Home Op':<8} {'Chat Op':<8} {'Motion':<7} {'CLI':<5} {'Card':<8} {'Body AAA':<9} {'Min AA'}")
    print("-" * 92)
    for tid in sorted(THEME_ASSET_PREFIX.keys()):
        data, _ = load_theme(tid)
        wp = data.get("wallpapers", {})
        h_op = str(wp["home"]["opacity"]) if "home" in wp else "OFF"
        c_op = str(wp["chat"]["opacity"]) if "chat" in wp else "OFF"
        prefix = THEME_ASSET_PREFIX[tid]
        h_off = "LUCKY-ANIM-HOOK-OFF" in (ASSETS_DIR / f"{prefix}-home.svg").read_text(encoding="utf-8")
        c_off = "LUCKY-ANIM-HOOK-OFF" in (ASSETS_DIR / f"{prefix}-chat.svg").read_text(encoding="utf-8")
        if h_off and c_off:
            motion = "OFF"
        elif not h_off and not c_off:
            motion = "ON"
        else:
            motion = "MIXED"
        cli_synced = "YES" if (CLI_THEMES_DIR / f"world-lucky-{tid}.json").is_file() else "NO"
        body_cr, min_cr = theme_min_cr(data)
        print(
            f"{tid:<18} {data['mode']:<6} {h_op:<8} {c_op:<8} {motion:<7} {cli_synced:<5} "
            f"{data['seeds']['card']:<8} {body_cr:>5.2f}:1   {min_cr:>4.2f}:1"
        )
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

    # Prepare and validate all edits in memory before writing any file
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
    return 0


def cmd_motion(args: argparse.Namespace) -> int:
    targets = resolve_themes(args.theme)
    turn_on = args.state == "on"

    # Prepare and XML-validate all SVGs in memory before touching disk
    staged: list[tuple[Path, str]] = []
    for tid in targets:
        prefix = THEME_ASSET_PREFIX[tid]
        for kind in ("home", "chat"):
            sf = ASSETS_DIR / f"{prefix}-{kind}.svg"
            raw = sf.read_text(encoding="utf-8")
            if turn_on:
                updated = raw.replace(ANIM_HOOK_OFF, ANIM_HOOK_ON)
            else:
                updated = raw.replace(ANIM_HOOK_ON, ANIM_HOOK_OFF) if ANIM_HOOK_OFF not in raw else raw
            ET.fromstring(updated)
            staged.append((sf, updated))

    for sf, updated in staged:
        atomic_write_text(sf, updated)
        print(f"[OK] {sf.name}: motion={args.state.upper()}")
    return 0


def cmd_export_cli(args: argparse.Namespace) -> int:
    """Export native Antigravity CLI themes matching https://antigravity.google/docs/themes.md."""
    targets = resolve_themes(args.theme)
    staged: list[tuple[Path, str]] = []
    for tid in targets:
        data, _ = load_theme(tid)
        s = data["seeds"]
        syn = data["syntax"]
        bg = s["background"]
        is_light = data["mode"].lower() == "light"
        border_hex = blend_rgba_over_rgb(s["cardBorder"], bg)
        cli_obj = {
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
        payload = json.dumps(cli_obj, indent=2, ensure_ascii=False) + "\n"
        json.loads(payload)
        staged.append((CLI_THEMES_DIR / f"world-lucky-{tid}.json", payload))

    CLI_THEMES_DIR.mkdir(parents=True, exist_ok=True)
    for out_path, payload in staged:
        atomic_write_text(out_path, payload)
        print(f"[OK] Exported -> {out_path}")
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


def cmd_draw(args: argparse.Namespace) -> int:
    entries = parse_charms()
    if not entries:
        raise SystemExit("No charm entries parsed from world-charms.md")

    chosen = None
    if args.country is not None:
        q = args.country.strip().lower()
        if not q:
            raise SystemExit("Invalid --country value: query cannot be empty.")
        # Direct match across country, charm, native_name first
        matches = [
            e for e in entries
            if q in e["country"].lower() or q in e["charm"].lower() or q in e["native_name"].lower()
        ]
        # Alias & region expansion (e.g., 北欧, 地中海, 凯尔特, 中国结)
        if not matches:
            alias_terms = CHARM_SEARCH_ALIASES.get(q, ())
            if alias_terms:
                matches = [
                    e for e in entries
                    if any(t.lower() in e["country"].lower() or t.lower() in e["charm"].lower() for t in alias_terms)
                ]
        # Broader semantic match across origin & meaning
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
    print(json.dumps(out, ensure_ascii=False, indent=2))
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

    # Skill folder/frontmatter parity check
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
    p_mo.add_argument("state", choices=["on", "off"])
    p_mo.add_argument("--theme", default="all")

    p_ex = sub.add_parser("export-cli")
    p_ex.add_argument("--theme", default="all")

    p_dr = sub.add_parser("draw")
    dr_group = p_dr.add_mutually_exclusive_group()
    dr_group.add_argument("--date", default=None)
    dr_group.add_argument("--random", action="store_true")
    dr_group.add_argument("--country", default=None)

    sub.add_parser("validate")

    args = parser.parse_args()
    return {
        "status": cmd_status,
        "opacity": cmd_opacity,
        "motion": cmd_motion,
        "export-cli": cmd_export_cli,
        "draw": cmd_draw,
        "validate": cmd_validate,
    }[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
