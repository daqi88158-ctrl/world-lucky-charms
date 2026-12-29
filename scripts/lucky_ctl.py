#!/usr/bin/env python3
"""World Lucky Charms (v2.5.0) — Deterministic Plugin Control, GPU Audit & Studio CLI.

Zero external dependencies (Python 3 stdlib only).
Subcommands:
  status                                  Inspect 5 themes, OS reduced-motion state, GPU motion, CLI sync & WCAG health
  scene <focus|cinema|zen|night> [--theme ID] One-command work-mode preset (OS-aware opacity + motion)
  studio [--out PATH] [--open]            Build self-contained 60fps Interactive Theme Studio HTML workbench
  opacity <preset> [--theme ID]           Presets: rich | standard | subtle | chat-off | all-off
  motion <on|always|off> [--theme ID]     Toggle SVG animations while keeping prefers-reduced-motion
  export-cli [--theme ID] [--apply-adaptive] Export native JSON themes to Antigravity CLI (& optional adaptive mode)
  draw [--date|--random] [--country|--theme] [--list] [--pretty] Draw or list cultural lucky charms from 28-country database
  palette [--theme ID] [--format FMT]     Audit full UI & 18-token syntax WCAG contrast ratios
  validate [--strict-release]             Run strict 0-error/0-warning theme, GPU-SVG, CLI bundle & manifest audit
"""

from __future__ import annotations

import argparse
import base64
import datetime
import json
import os
import random
import re
import sys
import tempfile
import unicodedata
import webbrowser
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

THEME_ORDER = (
    "dark-1-gold",
    "dark-2-green",
    "dark-3-blue",
    "light-1-warm",
    "light-2-cool",
)

THEME_ASSET_PREFIX = {
    "dark-1-gold": "midnight",
    "dark-2-green": "emerald",
    "dark-3-blue": "aegean",
    "light-1-warm": "ivory",
    "light-2-cool": "nordic",
}

LEGACY_THEME_ALIASES = {
    "gilded-midnight": "dark-1-gold",
    "emerald-clover": "dark-2-green",
    "aegean-nazar": "dark-3-blue",
    "auspicious-ivory": "light-1-warm",
    "nordic-mist": "light-2-cool",
    "lucky-auto-dark": "dark-1-gold",
    "lucky-auto-light": "light-1-warm",
}

OFFICIAL_SYNTAX_KEYS = {
    "comment", "punctuation", "property", "deleted", "inserted", "tag",
    "constant", "number", "string", "attrName", "builtin", "operator",
    "variable", "attrValue", "keyword", "function", "className", "regex",
}

REQUIRED_OPAQUE_SEEDS = (
    "background", "sidebar", "sidebarStrong", "card", "cardStrong",
    "foreground", "primary", "primaryForeground", "codeForeground",
    "link", "success", "warning", "error",
)

REQUIRED_ALPHA_OR_HEX_SEEDS = (
    "cardBorder",
)

OPTIONAL_HEX_SEEDS = (
    "homeGlow", "border", "borderStrong", "cardBorderStrong",
)

RESERVED_LABELS = {
    "both": {"default", "catppuccin", "everforest", "gruvbox material"},
    "light": {"default light", "legacy light", "one light", "solarized light"},
    "dark": {
        "default dark", "legacy dark", "dracula", "monokai", "nord",
        "one dark pro", "solarized dark", "tokyo night", "vesper",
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
PRM_STD_INNER = "*, *::before, *::after { animation: none !important; transition: none !important; }"
PRM_ALWAYS_INNER = "/* LUCKY-PRM-ALWAYS */ .dust-a, .dust-b, .dust-c { opacity: 0.45; }"
PRM_REGEX = re.compile(r"@media\s*\(\s*prefers-reduced-motion:\s*reduce\s*\)\s*\{(?:[^{}]|\{[^{}]*\})*\}")


def detect_os_reduced_motion() -> bool | None:
    """Detect whether the host OS currently broadcasts prefers-reduced-motion: reduce (<0.5ms on Windows)."""
    if sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop\WindowMetrics") as k:
                min_anim, _ = winreg.QueryValueEx(k, "MinAnimate")
                if str(min_anim).strip() == "0":
                    return True
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop") as k:
                mask, _ = winreg.QueryValueEx(k, "UserPreferencesMask")
                if isinstance(mask, (bytes, bytearray)) and len(mask) >= 1 and not (mask[0] & 0x02):
                    return True
            return False
        except OSError:
            return None
    return None


def configure_utf8_stdio() -> None:
    """Prevent UnicodeEncodeError on Windows GBK/CP936/CP1252 consoles."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def is_within_root(target: Path, root: Path) -> bool:
    """True iff target resolves inside root (immune to sibling-prefix traversal)."""
    try:
        target.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def display_width(text: str) -> int:
    """Compute East Asian terminal column display width."""
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in text)


def pad_display(text: str, width: int) -> str:
    """Right-pad string with ASCII spaces to exact terminal column width."""
    pad = max(0, width - display_width(text))
    return text + (" " * pad)


def read_utf8_text(path: Path) -> str:
    """Read UTF-8 text while transparently stripping any Windows UTF-8 BOM."""
    try:
        return path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        raise SystemExit(f"[ERROR] Cannot read '{path}': {exc}") from exc


def strip_jsonc(text: str) -> str:
    """Strip UTF-8 BOM, // comments, /* block comments */, and trailing commas while preserving strings."""
    if text.startswith("\ufeff"):
        text = text[1:]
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
            closed = False
            while i + 1 < n:
                if text[i] == "*" and text[i + 1] == "/":
                    i += 2
                    closed = True
                    break
                i += 1
            if not closed:
                raise ValueError("Unterminated /* block comment in JSONC")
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
    """Extract only a genuine top-of-file // header comment (before the first JSON property)."""
    if text.startswith("\ufeff"):
        text = text[1:]
    m = re.match(r"^\s*(?:\{\s*)?(//[^\r\n]*)", text)
    return m.group(1).strip() if m else ""


def patch_jsonc_top_level_strings(raw_text: str, updates: dict[str, str]) -> str:
    """Update or insert top-level string keys in a JSONC object without destroying user comments."""
    if raw_text.startswith("\ufeff"):
        raw_text = raw_text[1:]
    if not raw_text.strip():
        return json.dumps(updates, indent=2, ensure_ascii=False) + "\n"

    # Validate existing JSONC first
    parsed = json.loads(strip_jsonc(raw_text))
    if not isinstance(parsed, dict):
        raise ValueError("Root JSONC value is not an object")

    text = raw_text
    remaining = dict(updates)

    # Scan top-level keys outside comments/strings to replace existing string/primitive values in place
    i = 0
    depth = 0
    in_str = False
    escape = False
    replacements: list[tuple[int, int, str]] = []
    n = len(text)
    while i < n:
        ch = text[i]
        if in_str:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            i += 2
            while i < n and text[i] != "\n":
                i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            end_c = text.find("*/", i + 2)
            i = (end_c + 2) if end_c != -1 else n
            continue
        if ch in "{[":
            depth += 1
            i += 1
            continue
        if ch in "}]":
            depth -= 1
            i += 1
            continue
        if ch == '"' and depth == 1:
            # Parse JSON string literal (potential key)
            j = i + 1
            esc = False
            while j < n:
                if esc:
                    esc = False
                elif text[j] == "\\":
                    esc = True
                elif text[j] == '"':
                    break
                j += 1
            key_literal = text[i : j + 1]
            try:
                key_name = json.loads(key_literal)
            except Exception:
                key_name = None
            k = j + 1
            while k < n and text[k] in " \t\r\n":
                k += 1
            if k < n and text[k] == ":" and key_name in remaining:
                v_start = k + 1
                while v_start < n and text[v_start] in " \t\r\n":
                    v_start += 1
                # Determine end of value at depth 1
                v_end = v_start
                v_depth = 0
                v_str = False
                v_esc = False
                while v_end < n:
                    vc = text[v_end]
                    if v_str:
                        if v_esc:
                            v_esc = False
                        elif vc == "\\":
                            v_esc = True
                        elif vc == '"':
                            v_str = False
                        v_end += 1
                        continue
                    if vc == '"':
                        v_str = True
                        v_end += 1
                        continue
                    if vc in "{[":
                        v_depth += 1
                    elif vc in "}]":
                        if v_depth == 0:
                            break
                        v_depth -= 1
                    elif vc == "," and v_depth == 0:
                        break
                    elif vc == "/" and v_end + 1 < n and text[v_end + 1] in "/*" and v_depth == 0:
                        break
                    elif vc in "\r\n" and v_depth == 0:
                        break
                    v_end += 1
                while v_end > v_start and text[v_end - 1] in " \t":
                    v_end -= 1
                new_val = json.dumps(remaining.pop(key_name), ensure_ascii=False)
                replacements.append((v_start, v_end, new_val))
                i = v_end
                continue
            i = j + 1
            continue
        i += 1

    for start_idx, end_idx, new_val in reversed(replacements):
        text = text[:start_idx] + new_val + text[end_idx:]

    if remaining:
        # Lexically locate the root closing '}' and the last real JSON token before it
        close_brace = -1
        last_tok_end = -1
        last_tok_ch = ""
        li = 0
        ldepth = 0
        lin_str = False
        lesc = False
        ln = len(text)
        while li < ln:
            lc = text[li]
            if lin_str:
                if lesc:
                    lesc = False
                elif lc == "\\":
                    lesc = True
                elif lc == '"':
                    lin_str = False
                    last_tok_end = li + 1
                    last_tok_ch = '"'
                li += 1
                continue
            if lc == "/" and li + 1 < ln and text[li + 1] == "/":
                li += 2
                while li < ln and text[li] != "\n":
                    li += 1
                continue
            if lc == "/" and li + 1 < ln and text[li + 1] == "*":
                end_c = text.find("*/", li + 2)
                li = (end_c + 2) if end_c != -1 else ln
                continue
            if lc == '"':
                lin_str = True
                li += 1
                continue
            if lc in "{[":
                ldepth += 1
                last_tok_end = li + 1
                last_tok_ch = lc
                li += 1
                continue
            if lc in "}]":
                if lc == "}" and ldepth == 1:
                    close_brace = li
                    break
                ldepth -= 1
                last_tok_end = li + 1
                last_tok_ch = lc
                li += 1
                continue
            if lc not in " \t\r\n":
                last_tok_end = li + 1
                last_tok_ch = lc
            li += 1

        if close_brace == -1:
            raise ValueError("Missing closing '}' in root JSONC object")

        prefix = text[:close_brace]
        suffix = text[close_brace:]
        if last_tok_end > 0 and last_tok_ch not in ("{", ","):
            prefix = prefix[:last_tok_end] + "," + prefix[last_tok_end:]
        before = prefix.rstrip()
        added_lines = [
            f'  {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}'
            for k, v in remaining.items()
        ]
        sep = "\n" if not before.endswith("\n") else ""
        text = before + sep + ",\n".join(added_lines) + "\n" + suffix

    if not text.endswith("\n"):
        text += "\n"
    verified = json.loads(strip_jsonc(text))
    for k, v in updates.items():
        if verified.get(k) != v:
            raise ValueError(f"Post-merge verification failed for key '{k}'")
    return text


def atomic_write_text(path: Path, content: str) -> None:
    """Atomically write UTF-8 LF text via temp file + os.replace with clean permission handling."""
    tmp_path: Path | None = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
        tmp_path = Path(tmp_name)
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        os.replace(tmp_path, path)
    except OSError as exc:
        if tmp_path is not None:
            try:
                tmp_path.unlink(missing_ok=True)
            except OSError:
                pass
        raise SystemExit(
            f"[ERROR] Cannot write to '{path}': {exc}. "
            "If this plugin is installed in a read-only directory, run from a writable clone."
        ) from exc


def normalize_theme_id(theme_id: str) -> str:
    tid = theme_id.strip()
    return LEGACY_THEME_ALIASES.get(tid, tid)


def load_theme(theme_id: str) -> tuple[dict, str]:
    tid = normalize_theme_id(theme_id)
    path = THEMES_DIR / f"{tid}.json"
    raw = read_utf8_text(path)
    try:
        return json.loads(strip_jsonc(raw)), extract_header_comment(raw)
    except (ValueError, json.JSONDecodeError) as exc:
        raise SystemExit(f"[ERROR] Invalid JSONC in '{path}': {exc}") from exc


def format_theme_json(data: dict, header_comment: str = "") -> str:
    body = json.dumps(data, indent=2, ensure_ascii=False)
    if header_comment:
        body = body.replace("{\n", f"{{\n  {header_comment}\n", 1)
    json.loads(strip_jsonc(body))
    return body + "\n"


def save_theme(theme_id: str, data: dict, header_comment: str = "") -> None:
    tid = normalize_theme_id(theme_id)
    path = THEMES_DIR / f"{tid}.json"
    payload = format_theme_json(data, header_comment)
    atomic_write_text(path, payload)


def resolve_themes(theme_arg: str) -> list[str]:
    all_ids = list(THEME_ORDER)
    if not theme_arg or theme_arg == "all":
        return all_ids
    tid = normalize_theme_id(theme_arg)
    if tid not in THEME_ASSET_PREFIX:
        raise SystemExit(f"Unknown theme '{theme_arg}'. Available: {', '.join(all_ids)}")
    return [tid]


def expand_hex(hex_color: str) -> str:
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:
        return "#" + "".join(c * 2 for c in h).upper()
    if len(h) == 4:
        return "#" + "".join(c * 2 for c in h).upper()
    return "#" + h.upper()


def blend_rgba_over_rgb(fg_hex: str, bg_hex: str) -> str:
    """Alpha-composite an #rgb/#rgba/#rrggbb/#rrggbbaa color over an opaque background."""
    fh = expand_hex(fg_hex).lstrip("#")
    bh = expand_hex(bg_hex).lstrip("#")[:6]
    if len(fh) == 6:
        return f"#{fh}"
    if len(fh) != 8 or len(bh) != 6:
        return f"#{fh[:6]}"
    fr, fg, fb, fa = int(fh[0:2], 16), int(fh[2:4], 16), int(fh[4:6], 16), int(fh[6:8], 16) / 255.0
    br, bg, bb = int(bh[0:2], 16), int(bh[2:4], 16), int(bh[4:6], 16)
    r = round(fr * fa + br * (1.0 - fa))
    g = round(fg * fa + bg * (1.0 - fa))
    b = round(fb * fa + bb * (1.0 - fa))
    return f"#{r:02X}{g:02X}{b:02X}"


def lum(hex_color: str) -> float:
    h = expand_hex(hex_color).lstrip("#")[:6]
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
    is_light = str(data.get("mode", "dark")).lower() == "light"
    label = str(data.get("label", data.get("id", "Custom")))
    border_hex = blend_rgba_over_rgb(s["cardBorder"], bg)
    return {
        "name": f"World Lucky - {label}",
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


def detect_svg_motion_state(raw: str) -> str:
    off = "LUCKY-ANIM-HOOK-OFF" in raw
    alw = "LUCKY-PRM-ALWAYS" in raw
    if off and not alw:
        return "OFF"
    if not off and alw:
        return "ALWAYS"
    if not off and not alw and "LUCKY-ANIM-HOOK" in raw:
        return "ON"
    return "MIXED"


def cmd_status(_args: argparse.Namespace) -> int:
    print(
        f"{'Theme ID':<15} {'Label':<10} {'Mode':<6} {'Home Op':<8} {'Chat Op':<8} "
        f"{'Motion':<7} {'CLI':<5} {'Card':<8} {'Body AAA':<9} {'Min AA'}"
    )
    print("-" * 98)
    motions_seen: set[str] = set()
    for tid in THEME_ORDER:
        data, _ = load_theme(tid)
        wp = data.get("wallpapers", {})
        h_op = str(wp["home"].get("opacity", 1)) if isinstance(wp.get("home"), dict) else "OFF"
        c_op = str(wp["chat"].get("opacity", 1)) if isinstance(wp.get("chat"), dict) else "OFF"
        prefix = THEME_ASSET_PREFIX[tid]
        h_state = detect_svg_motion_state(read_utf8_text(ASSETS_DIR / f"{prefix}-home.svg"))
        c_state = detect_svg_motion_state(read_utf8_text(ASSETS_DIR / f"{prefix}-chat.svg"))
        motion = h_state if h_state == c_state else "MIXED"
        motions_seen.add(motion)
        cli_synced = "YES" if (CLI_THEMES_DIR / f"world-lucky-{tid}.json").is_file() else "NO"
        body_cr, min_cr = theme_min_cr(data)
        label_col = pad_display(str(data.get("label", tid)), 10)
        print(
            f"{tid:<15} {label_col} {str(data.get('mode', 'dark')):<6} {h_op:<8} {c_op:<8} "
            f"{motion:<7} {cli_synced:<5} {data['seeds']['card']:<8} {body_cr:>5.2f}:1   {min_cr:>4.2f}:1"
        )
    os_rm = detect_os_reduced_motion()
    if os_rm is True:
        print("-" * 98)
        if "ON" in motions_seen:
            print(
                "[!] OS Reduced-Motion is ACTIVE (Windows system animations off): "
                "themes with Motion=ON will pause animations. Run 'motion always' or 'scene cinema' to keep wallpapers animating."
            )
        elif "ALWAYS" in motions_seen:
            print("[i] OS Reduced-Motion is ACTIVE (Windows system animations off) -> Motion=ALWAYS keeps wallpaper animations active.")
    return 0


def cmd_opacity(args: argparse.Namespace) -> int:
    presets = {
        "rich": (1, 1),
        "standard": (1, 0.9),
        "subtle": (0.55, 0.45),
        "chat-off": (1, None),
        "all-off": (None, None),
    }
    h_spec, c_spec = presets[args.preset]
    targets = resolve_themes(args.theme)

    staged: list[tuple[str, str, list[str]]] = []
    for tid in targets:
        data, hdr = load_theme(tid)
        prefix = THEME_ASSET_PREFIX[tid]
        wp = data.get("wallpapers")
        if not isinstance(wp, dict):
            wp = {}
            data["wallpapers"] = wp
        if h_spec is None:
            wp.pop("home", None)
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


def apply_motion_to_svg(raw: str, mode: str, filename: str) -> str:
    prm_std_block = f"@media (prefers-reduced-motion: reduce) {{\n      {PRM_STD_INNER}\n    }}"
    prm_always_block = f"@media (prefers-reduced-motion: reduce) {{\n      {PRM_ALWAYS_INNER}\n    }}"

    if not PRM_REGEX.search(raw):
        raise SystemExit(f"[ERROR] {filename}: missing @media (prefers-reduced-motion: reduce) block.")
    if ANIM_HOOK_ON not in raw and ANIM_HOOK_OFF not in raw:
        raise SystemExit(f"[ERROR] {filename}: missing LUCKY-ANIM-HOOK marker.")

    updated = raw
    if mode == "off":
        updated = PRM_REGEX.sub(prm_std_block, updated, count=1)
        if ANIM_HOOK_OFF not in updated:
            updated = updated.replace(ANIM_HOOK_ON, ANIM_HOOK_OFF, 1)
    elif mode == "on":
        updated = updated.replace(ANIM_HOOK_OFF, ANIM_HOOK_ON, 1)
        updated = PRM_REGEX.sub(prm_std_block, updated, count=1)
    else:  # always
        updated = updated.replace(ANIM_HOOK_OFF, ANIM_HOOK_ON, 1)
        updated = PRM_REGEX.sub(prm_always_block, updated, count=1)

    expected = mode.upper()
    actual = detect_svg_motion_state(updated)
    if actual != expected:
        raise SystemExit(f"[ERROR] {filename}: failed to transition motion state to {expected} (got {actual}).")
    ET.fromstring(updated)
    return updated


def cmd_motion(args: argparse.Namespace) -> int:
    targets = resolve_themes(args.theme)
    mode = args.state

    staged: list[tuple[Path, str]] = []
    for tid in targets:
        prefix = THEME_ASSET_PREFIX[tid]
        for kind in ("home", "chat"):
            sf = ASSETS_DIR / f"{prefix}-{kind}.svg"
            raw = read_utf8_text(sf)
            updated = apply_motion_to_svg(raw, mode, sf.name)
            staged.append((sf, updated))

    for sf, updated in staged:
        atomic_write_text(sf, updated)
        print(f"[OK] {sf.name}: motion={mode.upper()}")
    return 0


SCENE_PRESETS = {
    "cinema": ("standard", "on", "星盘动效完整呈现（首页 100% + 对话双翼 90% + 跟随系统动效）"),
    "focus": ("chat-off", "off", "深度编码免打扰（对话区 100% 纯净无壁纸 + 静默无动画）"),
    "night": ("subtle", "off", "深夜低刺激护眼（极淡静谧暗纹 + 静默无动画）"),
    "zen": ("all-off", "off", "极简录屏/演示模式（全界面纯色零壁纸 + 静默无动画）"),
}

LEGACY_CLI_FILENAMES = (
    "world-lucky-gilded-midnight.json",
    "world-lucky-emerald-clover.json",
    "world-lucky-aegean-nazar.json",
    "world-lucky-auspicious-ivory.json",
    "world-lucky-nordic-mist.json",
)


def cmd_scene(args: argparse.Namespace) -> int:
    op_preset, mo_state, desc = SCENE_PRESETS[args.preset]
    if args.preset == "cinema" and not getattr(args, "respect_os", False) and detect_os_reduced_motion() is True:
        mo_state = "always"
        desc = "星盘动效完整呈现（已智能绕过当前系统关闭动画限制，保持壁纸流畅运转）"
    cmd_opacity(argparse.Namespace(preset=op_preset, theme=args.theme))
    cmd_motion(argparse.Namespace(state=mo_state, theme=args.theme))
    print(f"[OK] Scene '{args.preset}' applied -> {desc}")
    return 0


def build_studio_html() -> str:
    """Build a zero-dependency, single-file 60fps Interactive Theme Studio HTML workbench."""
    bundle_themes = []
    for tid in THEME_ORDER:
        data, _ = load_theme(tid)
        audit = build_palette_audit(tid)
        prefix = THEME_ASSET_PREFIX[tid]
        h_b64 = base64.b64encode((ASSETS_DIR / f"{prefix}-home.svg").read_bytes()).decode("ascii")
        c_b64 = base64.b64encode((ASSETS_DIR / f"{prefix}-chat.svg").read_bytes()).decode("ascii")
        bundle_themes.append({
            "id": tid,
            "label": data["label"],
            "mode": data["mode"],
            "seeds": data["seeds"],
            "syntax": data["syntax"],
            "audit": audit,
            "homeUri": f"data:image/svg+xml;base64,{h_b64}",
            "chatUri": f"data:image/svg+xml;base64,{c_b64}",
        })
    charms = parse_charms()
    payload_json = json.dumps({"themes": bundle_themes, "charms": charms}, ensure_ascii=False).replace("<", "\\u003c")
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>World Lucky Charms v2.5 — Interactive Theme Studio</title>
<style>
  :root {{ --ui-bg:#0d111a; --ui-panel:#151c2a; --ui-border:#ffffff1a; --ui-fg:#eae6dc; --ui-accent:#e5b94c; }}
  * {{ box-sizing:border-box; }}
  html,body {{ margin:0; height:100%; background:var(--ui-bg); color:var(--ui-fg); font:14px/1.55 "Segoe UI","PingFang SC","Microsoft YaHei",system-ui,sans-serif; overflow:hidden; }}
  .app {{ display:grid; grid-template-rows:auto 1fr auto; height:100vh; }}
  .top {{ display:flex; flex-wrap:wrap; align-items:center; gap:10px 16px; padding:10px 18px; background:var(--ui-panel); border-bottom:1px solid var(--ui-border); z-index:10; }}
  .brand {{ font-weight:700; font-size:14px; letter-spacing:.03em; color:var(--ui-accent); margin-right:4px; }}
  .grp {{ display:flex; align-items:center; gap:5px; background:#00000030; padding:3px; border-radius:10px; border:1px solid var(--ui-border); }}
  .btn {{ border:0; background:transparent; color:#c8ceda; padding:5px 11px; border-radius:7px; font:600 12.5px/1.2 inherit; cursor:pointer; display:inline-flex; align-items:center; gap:6px; transition:background .15s,color .15s; }}
  .btn:hover {{ color:#fff; background:#ffffff10; }}
  .btn.on {{ background:var(--ui-accent); color:#121723; }}
  .dot {{ width:10px; height:10px; border-radius:50%; border:1px solid #ffffff40; flex:none; }}
  .workspace {{ display:flex; align-items:center; justify-content:center; padding:16px; overflow:auto; background:radial-gradient(circle at 50% 0%,#1d263b 0%,#0b0e16 70%); }}
  .frame {{ position:relative; border-radius:14px; overflow:hidden; box-shadow:0 24px 70px #00000088,0 0 0 1px #ffffff1f; transition:width .24s cubic-bezier(.2,.9,.2,1),height .24s cubic-bezier(.2,.9,.2,1); display:flex; }}
  .side {{ width:220px; padding:18px 12px; display:flex; flex-direction:column; gap:4px; flex:none; }}
  .side.hide {{ display:none; }}
  .s-title {{ font-size:11px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; padding:0 10px 10px; opacity:.9; }}
  .s-it {{ padding:6px 10px; border-radius:8px; font-size:12.5px; opacity:.7; }}
  .s-it.on {{ opacity:1; font-weight:600; }}
  .s-card {{ margin-top:auto; padding:10px 11px; border-radius:10px; font-size:11.5px; line-height:1.55; }}
  .stage {{ position:relative; flex:1; min-width:0; overflow:hidden; }}
  .wp {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; pointer-events:none; transition:opacity .2s; }}
  .wp.home-mask {{ -webkit-mask-image:linear-gradient(to bottom,#000 0%,#000 12%,rgba(0,0,0,.6) 35%,rgba(0,0,0,.25) 55%,rgba(0,0,0,.07) 72%,transparent 85%,transparent 100%); }}
  .hwrap {{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; padding:40px 18px 0; gap:18px; }}
  .pill {{ padding:8px 22px; border-radius:999px; backdrop-filter:blur(10px); font-size:26px; font-weight:600; }}
  .comp {{ width:min(680px,100%); border-radius:16px; padding:14px 16px; min-height:90px; font-size:13.5px; box-shadow:0 10px 28px #00000024; }}
  .chat-col {{ position:absolute; inset:0; overflow:auto; padding:28px 16px 120px; }}
  .chat-in {{ max-width:680px; margin:0 auto; }}
  .u-bub {{ margin-left:auto; max-width:78%; border-radius:15px; padding:9px 14px; margin-bottom:18px; font-size:13.5px; }}
  pre {{ border-radius:11px; padding:12px 14px; font:12.5px/1.6 Consolas,monospace; overflow-x:auto; margin:10px 0; }}
  .pal-grid {{ position:absolute; inset:0; overflow:auto; padding:22px 26px; display:grid; grid-template-columns:repeat(auto-fill,minmax(185px,1fr)); gap:10px; align-content:start; }}
  .sw {{ border-radius:10px; padding:10px 12px; font-size:12px; display:flex; align-items:center; justify-content:space-between; gap:8px; }}
  .sw-chip {{ width:22px; height:22px; border-radius:6px; border:1px solid #00000028; flex:none; }}
  .bar {{ display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px; padding:9px 18px; background:var(--ui-panel); border-top:1px solid var(--ui-border); font-size:12.5px; }}
  .cmd {{ font-family:Consolas,monospace; background:#00000045; padding:5px 10px; border-radius:7px; border:1px solid var(--ui-border); color:#f2ca6b; cursor:pointer; }}
</style>
</head>
<body>
<div class="app">
  <div class="top">
    <span class="brand">寰宇纳福 Studio v2.5</span>
    <div class="grp" id="themeBtns"></div>
    <div class="grp" id="viewBtns"></div>
    <div class="grp" id="vpBtns"></div>
    <div class="grp" id="sceneBtns"></div>
  </div>
  <div class="workspace"><div class="frame" id="frame"></div></div>
  <div class="bar">
    <div id="charmBar"></div>
    <div>点击复制场景命令：<code class="cmd" id="cmdBox" title="点击复制命令"></code></div>
  </div>
</div>
<script>
const DATA = {payload_json};
const VPS = {{ desk:[1240,740,"桌面 1440"], laptop:[1060,680,"笔记本 1280"], split:[880,660,"分屏 1024"], mobile:[390,720,"手机 390"] }};
const SCENES = {{ cinema:[1,0.9,"Cinema 星盘"], focus:[1,0,"Focus 专注"], night:[0.55,0.45,"Night 微光"], zen:[0,0,"Zen 纯色"] }};
let st = {{ tid:DATA.themes[0].id, view:"home", vp:"desk", scene:"cinema" }};

function renderControls() {{
  const tb = document.getElementById("themeBtns");
  tb.innerHTML = DATA.themes.map(t => `<button class="btn ${{st.tid===t.id?'on':''}}" onclick="st.tid='${{t.id}}';update()"><span class="dot" style="background:${{t.seeds.primary}}"></span>${{t.label}}</button>`).join("");
  document.getElementById("viewBtns").innerHTML = [["home","首页 Home"],["chat","对话 Chat"],["palette","色板 WCAG"]].map(([k,l]) => `<button class="btn ${{st.view===k?'on':''}}" onclick="st.view='${{k}}';update()">${{l}}</button>`).join("");
  document.getElementById("vpBtns").innerHTML = Object.entries(VPS).map(([k,v]) => `<button class="btn ${{st.vp===k?'on':''}}" onclick="st.vp='${{k}}';update()">${{v[2]}}</button>`).join("");
  document.getElementById("sceneBtns").innerHTML = Object.entries(SCENES).map(([k,v]) => `<button class="btn ${{st.scene===k?'on':''}}" onclick="st.scene='${{k}}';update()">${{v[2]}}</button>`).join("");
}}

function update() {{
  renderControls();
  const t = DATA.themes.find(x => x.id === st.tid);
  const s = t.seeds, syn = t.syntax, [w, h] = VPS[st.vp], [hOp, cOp] = SCENES[st.scene];
  const mobile = w < 560;
  const f = document.getElementById("frame");
  f.style.width = w + "px"; f.style.height = h + "px";
  f.style.background = s.background; f.style.color = s.foreground;

  const side = `<div class="side ${{mobile?'hide':''}}" style="background:${{s.sidebar}};border-right:1px solid ${{s.border}}">
    <div class="s-title" style="color:${{s.primary}}">World Lucky v2.5</div>
    <div class="s-it on" style="background:${{s.card}};border:1px solid ${{s.cardBorder}}">${{t.label}} (${{t.id}})</div>
    <div class="s-it">100% GPU 合成零重绘</div><div class="s-it">10 文明几何烫金纹章</div>
    <div class="s-card" style="background:${{s.card}};border:1px solid ${{s.cardBorder}};color:${{syn.comment}}">
      <b style="color:${{s.foreground}}">${{t.label}}</b><br>正文 AAA: ${{t.audit.summary.body_min_aaa}}:1<br>最低 AA: ${{t.audit.summary.overall_min_aa}}:1
    </div></div>`;

  let main = "";
  if (st.view === "home") {{
    main = `<div class="stage">${{hOp>0?`<img class="wp home-mask" src="${{t.homeUri}}" style="opacity:${{hOp}}">`:""}}
      <div class="hwrap">
        <div class="pill" style="background:${{s.background}}99">${{t.label}}</div>
        <div class="comp" style="background:${{s.card}};border:1px solid ${{s.cardBorder}};color:${{syn.comment}}">
          100% GPU 合成星盘壁纸 · 零离屏蒙版 · 零主线程重绘
          <div style="margin-top:26px;text-align:right;color:${{s.primary}};font-weight:700">↑</div>
        </div>
      </div></div>`;
  }} else if (st.view === "chat") {{
    main = `<div class="stage">${{cOp>0?`<img class="wp" src="${{t.chatUri}}" style="opacity:${{cOp}}">`:""}}
      <div class="chat-col"><div class="chat-in">
        <div class="u-bub" style="background:${{s.card}};border:1px solid ${{s.cardBorder}}">预览 ${{t.label}} 在 ${{VPS[st.vp][2]}} 与 ${{SCENES[st.scene][2]}} 模式下的真实排版</div>
        <h3 style="margin:6px 0">语义色阶分离 · 零干扰阅读列</h3>
        <p style="margin:6px 0 10px">行内代码 <code style="color:${{s.codeForeground}};font-family:Consolas,monospace">codeForeground=${{s.codeForeground}}</code>、主强调 <span style="color:${{s.primary}};font-weight:600">primary=${{s.primary}}</span>、状态色 <span style="color:${{s.success}}">success</span> / <span style="color:${{s.warning}}">warning</span> / <span style="color:${{s.error}}">error</span> 各自独立且全部 ≥ WCAG AA，链接 <a style="color:${{s.link}}">PALETTE_SPEC.md</a>。</p>
        <pre style="background:${{s.foreground}}0b;border:1px solid ${{s.border}}"><span style="color:${{syn.comment}}"># 纯 GPU 合成动画核验 (Layout=0, Paint=0)</span>
<span style="color:${{syn.keyword}}">def</span> <span style="color:${{syn.function}}">gpu_ready</span>(theme: <span style="color:${{syn.className}}">str</span>) -> <span style="color:${{syn.className}}">bool</span>:
    <span style="color:${{syn.keyword}}">return</span> contrast >= <span style="color:${{syn.number}}">${{t.audit.summary.overall_min_aa}}</span> <span style="color:${{syn.keyword}}">and</span> <span style="color:${{syn.string}}">"${{t.label}}"</span> != <span style="color:${{syn.constant}}">None</span></pre>
      </div></div></div>`;
  }} else {{
    const items = Object.entries(t.audit.ui_tokens).map(([k,v]) => [`ui.${{k}}`, v.hex, v.min_cr]).concat(Object.entries(t.audit.syntax_tokens).map(([k,v]) => [`syn.${{k}}`, v.hex, v.min_cr]));
    main = `<div class="stage"><div class="pal-grid">` + items.map(([name,hex,cr]) =>
      `<div class="sw" style="background:${{s.card}};border:1px solid ${{s.cardBorder}}"><div><div style="font-weight:600;color:${{hex}}">${{name}}</div><div style="opacity:.7;font-family:Consolas,monospace">${{hex}} · ${{cr}}:1</div></div><span class="sw-chip" style="background:${{hex}}"></span></div>`
    ).join("") + `</div></div>`;
  }}
  f.innerHTML = side + main;

  const matched = DATA.charms.filter(c => c.theme_id === st.tid);
  const c = matched[0] || DATA.charms[0];
  document.getElementById("charmBar").innerHTML = `契合文化吉签：<b>${{c.country}}「${{c.charm}}」</b> — ${{c.meaning}}（共 ${{matched.length}} 国契合本主题）`;
  const cmd = `python scripts/lucky_ctl.py scene ${{st.scene}} --theme ${{st.tid}}`;
  const cb = document.getElementById("cmdBox");
  cb.textContent = cmd;
  cb.onclick = () => {{
    const done = (ok) => {{ cb.textContent = (ok ? "已复制: " : "请手动复制: ") + cmd; setTimeout(() => cb.textContent = cmd, 1600); }};
    const fallback = () => {{
      try {{
        const ta = document.createElement("textarea");
        ta.value = cmd; ta.style.position = "fixed"; ta.style.opacity = "0";
        document.body.appendChild(ta); ta.select();
        const ok = document.execCommand("copy");
        document.body.removeChild(ta);
        done(ok);
      }} catch (_) {{ done(false); }}
    }};
    if (navigator.clipboard && navigator.clipboard.writeText) {{
      navigator.clipboard.writeText(cmd).then(() => done(true)).catch(fallback);
    }} else {{ fallback(); }}
  }};
}}
update();
</script>
</body>
</html>
"""


def cmd_studio(args: argparse.Namespace) -> int:
    out_path = Path(args.out).expanduser().resolve() if args.out else (DOCS_DIR / "studio.html").resolve()
    html = build_studio_html()
    atomic_write_text(out_path, html)
    print(f"[OK] Interactive Studio Workbench -> {out_path} ({len(html.encode('utf-8')):,} B)")
    if args.open:
        webbrowser.open(out_path.as_uri())
    return 0


def cmd_export_cli(args: argparse.Namespace) -> int:
    """Export native Antigravity CLI themes and optionally configure adaptive dark/light settings."""
    out_dir = Path(args.out_dir).expanduser().resolve() if args.out_dir else CLI_THEMES_DIR.resolve()
    targets = list(resolve_themes(args.theme))

    dark_label = ""
    light_label = ""
    settings_path: Path | None = None
    merged_settings_payload = ""

    if args.apply_adaptive:
        if args.out_dir and out_dir != CLI_THEMES_DIR.resolve() and not args.settings_path:
            raise SystemExit(
                "[ERROR] Refusing to mutate global CLI settings.json when exporting to a custom --out-dir "
                "without an explicit --settings-path."
            )
        dark_id = normalize_theme_id(args.dark) if args.dark else "dark-1-gold"
        light_id = normalize_theme_id(args.light) if args.light else "light-1-warm"
        if dark_id not in THEME_ASSET_PREFIX:
            raise SystemExit(f"Unknown --dark theme '{args.dark}'.")
        if light_id not in THEME_ASSET_PREFIX:
            raise SystemExit(f"Unknown --light theme '{args.light}'.")
        dark_data, _ = load_theme(dark_id)
        light_data, _ = load_theme(light_id)
        if str(dark_data.get("mode", "")).lower() != "dark":
            raise SystemExit(f"--dark theme '{dark_id}' must be a dark theme (got mode={dark_data.get('mode')}).")
        if str(light_data.get("mode", "")).lower() != "light":
            raise SystemExit(f"--light theme '{light_id}' must be a light theme (got mode={light_data.get('mode')}).")
        dark_label = f"World Lucky - {dark_data['label']}"
        light_label = f"World Lucky - {light_data['label']}"
        for req_id in (dark_id, light_id):
            if req_id not in targets:
                targets.append(req_id)

        settings_path = Path(args.settings_path).expanduser().resolve() if args.settings_path else CLI_SETTINGS_PATH
        raw_settings = ""
        if settings_path.is_file():
            raw_settings = read_utf8_text(settings_path)
        try:
            merged_settings_payload = patch_jsonc_top_level_strings(
                raw_settings,
                {
                    "colorScheme": "adaptive",
                    "darkColorScheme": dark_label,
                    "lightColorScheme": light_label,
                },
            )
        except Exception as exc:
            raise SystemExit(f"Refusing to overwrite malformed CLI settings at {settings_path}: {exc}") from exc

    staged: list[tuple[Path, str]] = []
    for tid in targets:
        data, _ = load_theme(tid)
        cli_obj = build_cli_theme_dict(data)
        payload = json.dumps(cli_obj, indent=2, ensure_ascii=False) + "\n"
        json.loads(payload)
        staged.append((out_dir / f"world-lucky-{tid}.json", payload))

    for out_path, payload in staged:
        atomic_write_text(out_path, payload)
        print(f"[OK] Exported -> {out_path}")

    # Clean up stale v2.3 legacy CLI theme files so `/theme` picker never shows duplicates
    for stale_name in LEGACY_CLI_FILENAMES:
        stale_path = out_dir / stale_name
        if stale_path.is_file():
            try:
                stale_path.unlink()
                print(f"[OK] Removed legacy CLI theme -> {stale_path.name}")
            except OSError:
                pass

    if args.apply_adaptive and settings_path is not None:
        atomic_write_text(settings_path, merged_settings_payload)
        print(f"[OK] Adaptive CLI mode enabled in {settings_path} (dark='{dark_label}', light='{light_label}')")
    return 0


def parse_charms() -> list[dict]:
    if not CHARMS_MD.is_file():
        raise SystemExit(f"[ERROR] Missing charms database: {CHARMS_MD}")
    entries = []
    for line in read_utf8_text(CHARMS_MD).splitlines():
        if not re.match(r"^\|\s*\d+\s*\|", line):
            continue
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cols) >= 8:
            raw_tid = cols[7].strip("`")
            entries.append({
                "id": int(cols[0]),
                "country": cols[1],
                "charm": cols[2],
                "native_name": cols[3],
                "origin": cols[4],
                "meaning": cols[5],
                "colors": cols[6],
                "theme_id": normalize_theme_id(raw_tid),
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


def build_dynamic_time_tip(hour: int) -> str:
    labels = {tid: load_theme(tid)[0]["label"] for tid in THEME_ORDER}
    if 7 <= hour < 18:
        return (
            f"日间自然光时段，适合暖调「{labels['light-1-warm']}」(light-1-warm) "
            f"或清冷「{labels['light-2-cool']}」(light-2-cool)"
        )
    if 18 <= hour < 22:
        return (
            f"傍晚至夜间专注时段，适合主力「{labels['dark-1-gold']}」(dark-1-gold) "
            f"或冷静「{labels['dark-3-blue']}」(dark-3-blue)"
        )
    return (
        f"深夜长续航时段，推荐护眼低刺激的「{labels['dark-2-green']}」(dark-2-green) "
        f"或「{labels['dark-1-gold']}」(dark-1-gold)"
    )


def cmd_draw(args: argparse.Namespace) -> int:
    entries = parse_charms()
    if not entries:
        raise SystemExit("No charm entries parsed from world-charms.md")

    if args.list:
        if args.country is not None or args.theme is not None or args.date is not None or args.random:
            raise SystemExit("--list cannot be combined with --country, --theme, --date, or --random.")
        if args.pretty:
            hdr = (
                f"{pad_display('#', 4)} {pad_display('国家/地区', 12)} "
                f"{pad_display('幸运象征', 18)} {pad_display('推荐主题 ID', 15)} 核心寓意"
            )
            print(hdr)
            print("-" * 78)
            for e in entries:
                print(
                    f"{e['id']:02d}   {pad_display(e['country'], 12)} "
                    f"{pad_display(e['charm'], 18)} {pad_display(e['theme_id'], 15)} {e['meaning']}"
                )
        else:
            print(json.dumps(entries, ensure_ascii=False, indent=2))
        return 0

    pool = entries
    if args.theme is not None:
        norm_tid = normalize_theme_id(args.theme)
        if norm_tid not in THEME_ASSET_PREFIX:
            raise SystemExit(f"Unknown --theme '{args.theme}'. Available: {', '.join(THEME_ORDER)}")
        pool = [e for e in pool if e["theme_id"] == norm_tid]
        if not pool:
            raise SystemExit(f"No charm matched theme '{norm_tid}'.")
    if args.country is not None:
        q = args.country.strip().lower()
        if not q:
            raise SystemExit("Invalid --country value: query cannot be empty.")
        matches = [
            e for e in pool
            if q in e["country"].lower() or q in e["charm"].lower() or q in e["native_name"].lower()
        ]
        if not matches:
            alias_terms = CHARM_SEARCH_ALIASES.get(q, ())
            if alias_terms:
                matches = [
                    e for e in pool
                    if any(t.lower() in e["country"].lower() or t.lower() in e["charm"].lower() for t in alias_terms)
                ]
        if not matches:
            matches = [
                e for e in pool
                if q in e["origin"].lower() or q in e["meaning"].lower()
            ]
        if not matches:
            raise SystemExit(f"No charm matched '{args.country}'.")
        pool = matches

    if args.random:
        chosen = random.choice(pool)
    else:
        if args.date is not None:
            raw_dt = args.date.strip()
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw_dt):
                raise SystemExit(f"Invalid --date '{args.date}'. Expected ISO format YYYY-MM-DD.")
            try:
                dt = datetime.date.fromisoformat(raw_dt)
            except ValueError as exc:
                raise SystemExit(f"Invalid --date '{args.date}'. Expected ISO format YYYY-MM-DD.") from exc
        else:
            dt = datetime.date.today()
        chosen = pool[dt.toordinal() % len(pool)]

    out = dict(chosen)
    out["origin_length"] = len(chosen["origin"])
    out["time_recommendation"] = build_dynamic_time_tip(datetime.datetime.now().hour)
    if args.pretty:
        print(format_pretty_charm(out))
    else:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def build_palette_audit(theme_id: str) -> dict:
    tid = normalize_theme_id(theme_id)
    data, _ = load_theme(tid)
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
        "id": tid,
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
    targets = list(THEME_ORDER) if (not args.theme or args.theme == "all") else resolve_themes(args.theme)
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


def parse_animation_durations_sec(raw: str) -> list[float]:
    """Extract first duration token (in seconds) from CSS animation / animation-duration properties."""
    durations: list[float] = []
    for prop, val in re.findall(r"\b(animation(?:-duration)?)\s*:\s*([^;\}]+)", raw, flags=re.IGNORECASE):
        if "none" in val.lower():
            continue
        # First non-negative time value in an animation shorthand or animation-duration is the duration
        m = re.search(r"(?<![-\w])(\d+(?:\.\d+)?)(ms|s)\b", val, flags=re.IGNORECASE)
        if m:
            num = float(m.group(1))
            unit = m.group(2).lower()
            durations.append(num / 1000.0 if unit == "ms" else num)
    return durations


def validate_svg_file(
    sf: Path,
    errors: list[str],
    warnings: list[str],
    wallpaper_kind: str | None = None,
    strict_release: bool = False,
) -> None:
    if not sf.is_file():
        errors.append(f"missing {sf.name}")
        return
    raw_bytes = sf.read_bytes()
    if len(raw_bytes) > 524288:
        errors.append(f"{sf.name}: exceeds 512 KiB limit ({len(raw_bytes)}B)")
    try:
        raw = raw_bytes.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        errors.append(f"{sf.name}: invalid UTF-8 ({exc})")
        return

    low = raw.lower()
    if "<!doctype" in low or "<!entity" in low or "<script" in low or "javascript:" in low:
        errors.append(f"{sf.name}: DTD/entity/script violation")
    if "@import" in low or "http://" in low or "https://" in low:
        stripped_ns = low.replace("http://www.w3.org/2000/svg", "").replace("http://www.w3.org/1999/xlink", "")
        if "@import" in stripped_ns or "http://" in stripped_ns or "https://" in stripped_ns:
            errors.append(f"{sf.name}: external URL or @import subresource forbidden in secure SVG mode")

    try:
        root_el = ET.fromstring(raw)
    except ET.ParseError as exc:
        errors.append(f"{sf.name}: invalid XML ({exc})")
        return

    if root_el.tag != "{http://www.w3.org/2000/svg}svg":
        errors.append(f"{sf.name}: root element must be <svg xmlns='http://www.w3.org/2000/svg'> (got {root_el.tag})")

    all_ids = re.findall(r'\bid="([^"]+)"', raw)
    dup_ids = sorted(x for x in set(all_ids) if all_ids.count(x) > 1)
    if dup_ids:
        errors.append(f"{sf.name}: duplicate SVG ids {dup_ids}")
    ids = set(all_ids)
    refs = set(re.findall(r"url\(#([^)]+)\)", raw)) | set(re.findall(r'href="#([^"]+)"', raw))
    missing_refs = sorted(refs - ids)
    if missing_refs:
        errors.append(f"{sf.name}: broken SVG refs {missing_refs}")

    if wallpaper_kind is not None:
        base_reqs = ["prefers-reduced-motion: reduce", "LUCKY-ANIM-HOOK"]
        if wallpaper_kind == "home":
            base_reqs += ["max-width: 1080px", "max-width: 768px", "max-width: 520px"]
        elif wallpaper_kind == "chat":
            base_reqs += ["max-width: 1080px", "max-width: 900px"]
        for req in base_reqs:
            if req not in raw:
                errors.append(f"{sf.name}: missing {req}")
        # Enforce 100% GPU-composited zero-repaint SVG pipeline
        if "<mask" in low or 'mask="url(' in low:
            errors.append(f"{sf.name}: <mask> offscreen luminance buffer forbidden (use gradient alpha stops)")
        if "stroke-dashoffset" in low:
            errors.append(f"{sf.name}: non-GPU stroke-dashoffset animation forbidden (use transform/opacity only)")
        if "fill-box" in low:
            errors.append(f"{sf.name}: transform-box: fill-box forbidden (use exact numeric transform-origin)")
        defined_crests = {i for i in ids if i.startswith("crest-")}
        used_crests = {r for r in refs if r.startswith("crest-")}
        unused_crests = sorted(defined_crests - used_crests)
        if unused_crests:
            errors.append(f"{sf.name}: unused crest defs {unused_crests}")
        # Verify crest groups are not accidentally nested inside low-opacity orbit/arch groups
        def _audit_svg_tree(el: ET.Element, anc_op: float, in_orbit: bool) -> None:
            tag = el.tag.rsplit("}", 1)[-1]
            if tag == "defs":
                return
            cls_tokens = set(el.attrib.get("class", "").split())
            if in_orbit and "chat-side-crest" in cls_tokens:
                errors.append(f"{sf.name}: chat-side-crest nested inside chat-side-orbit (misplaced </g>)")
            cur_op = anc_op
            if "opacity" in el.attrib:
                try:
                    cur_op *= float(el.attrib["opacity"])
                except ValueError:
                    pass
            if tag == "use":
                href = el.attrib.get("href") or el.attrib.get("{http://www.w3.org/1999/xlink}href") or ""
                if href.startswith("#crest-") and cur_op < 0.35:
                    errors.append(
                        f"{sf.name}: {href} effective ancestor opacity {cur_op:.2f} < 0.35 (misplaced </g> nesting)"
                    )
            next_orbit = in_orbit or ("chat-side-orbit" in cls_tokens)
            for child in el:
                _audit_svg_tree(child, cur_op, next_orbit)

        _audit_svg_tree(root_el, 1.0, False)

        # Verify balanced CSS braces inside <style>
        style_m = re.search(r"<style>([\s\S]*?)</style>", raw)
        if style_m and style_m.group(1).count("{") != style_m.group(1).count("}"):
            errors.append(f"{sf.name}: unbalanced CSS braces in <style>")
        if strict_release and "LUCKY-PRM-ALWAYS" in raw:
            warnings.append(f"{sf.name}: motion is set to ALWAYS (run 'motion on' before tagging a public release)")
        durs = parse_animation_durations_sec(raw)
        bad = [round(x, 4) for x in durs if x < 12.0 or x > 28.0]
        if bad:
            errors.append(f"{sf.name}: animation duration outside 12-28s: {bad}")


def cmd_validate(args: argparse.Namespace) -> int:
    strict_release = bool(getattr(args, "strict_release", False))
    errors: list[str] = []
    warnings: list[str] = []

    pj_path = PLUGIN_ROOT / "plugin.json"
    if not pj_path.is_file():
        errors.append("plugin.json missing")
        pj = {}
    else:
        try:
            pj = json.loads(strip_jsonc(pj_path.read_bytes().decode("utf-8-sig")))
        except Exception as exc:
            errors.append(f"plugin.json parse error: {exc}")
            pj = {}

    if not isinstance(pj, dict):
        errors.append("plugin.json root must be a JSON object")
        pj = {}

    allowed = {
        "$schema", "name", "displayName", "version", "description", "logo",
        "suggestedPrompts", "skills", "author", "homepage", "repository",
        "license", "keywords", "disabled", "extensions",
    }
    extra_keys = set(pj) - allowed
    if extra_keys:
        errors.append(f"plugin.json unknown keys: {sorted(extra_keys)}")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", str(pj.get("name", ""))):
        errors.append(f"plugin.json name not kebab-case: {pj.get('name')}")
    if not pj.get("displayName"):
        errors.append("plugin.json missing displayName")
    if not pj.get("version"):
        errors.append("plugin.json missing version")
    if not pj.get("author"):
        errors.append("plugin.json missing author (required for Marketplace publishing)")
    logo_rel = pj.get("logo", "")
    if not isinstance(logo_rel, str) or not logo_rel or Path(logo_rel).is_absolute() or "://" in logo_rel:
        errors.append("plugin.json logo missing or not a relative local path")
    else:
        logo_path = (PLUGIN_ROOT / logo_rel).resolve()
        if not is_within_root(logo_path, PLUGIN_ROOT) or not logo_path.is_file():
            errors.append("plugin.json logo missing or escapes plugin root")
    prompts = pj.get("suggestedPrompts", [])
    if not isinstance(prompts, list) or not (1 <= len(prompts) <= 3) or any(not str(x).strip() for x in prompts):
        errors.append("suggestedPrompts must be a list of 1..3 non-empty strings")
    if not (PLUGIN_ROOT / "README.md").is_file():
        errors.append("README.md missing")
    if pj.get("license") and not (PLUGIN_ROOT / "LICENSE").is_file():
        errors.append("LICENSE file missing while plugin.json declares license")

    hex6 = re.compile(r"^#[0-9A-Fa-f]{6}$")
    hex_any = re.compile(r"^#([0-9A-Fa-f]{3}|[0-9A-Fa-f]{4}|[0-9A-Fa-f]{6}|[0-9A-Fa-f]{8})$")
    theme_files = sorted(THEMES_DIR.glob("*.json")) if THEMES_DIR.is_dir() else []
    seen_ids: set[str] = set()
    seen_mode_labels: set[tuple[str, str]] = set()
    valid_cli_themes: dict[str, dict] = {}

    for tf in theme_files:
        tid = tf.stem
        raw_bytes = tf.read_bytes()
        if len(raw_bytes) > 65536:
            errors.append(f"{tf.name}: exceeds 64 KiB limit ({len(raw_bytes)}B)")
        try:
            data = json.loads(strip_jsonc(raw_bytes.decode("utf-8-sig")))
        except Exception as exc:
            errors.append(f"{tf.name}: JSONC parse error ({exc})")
            continue
        if not isinstance(data, dict):
            errors.append(f"{tf.name}: root must be an object")
            continue

        declared_id = str(data.get("id", tid))
        if declared_id != tid:
            errors.append(f"{tf.name}: declared id '{declared_id}' does not match filename stem '{tid}'")
        if declared_id in seen_ids:
            errors.append(f"{tf.name}: duplicate theme id '{declared_id}'")
        seen_ids.add(declared_id)

        mode = str(data.get("mode", "")).lower()
        if mode not in {"dark", "light"}:
            errors.append(f"{tf.name}: invalid mode '{data.get('mode')}'")
            continue
        label = str(data.get("label", declared_id)).strip()
        if not label:
            errors.append(f"{tf.name}: empty label")
        low_label = label.lower()
        if low_label in RESERVED_LABELS["both"] or low_label in RESERVED_LABELS[mode]:
            errors.append(f"{tf.name}: reserved built-in label '{label}'")
        if (mode, low_label) in seen_mode_labels:
            errors.append(f"{tf.name}: duplicate ({mode}, '{label}')")
        seen_mode_labels.add((mode, low_label))

        s = data.get("seeds")
        syn = data.get("syntax")
        if not isinstance(s, dict) or not isinstance(syn, dict):
            errors.append(f"{tf.name}: seeds/syntax must be objects")
            continue

        theme_ok = True
        if s.get("background") != s.get("sidebar"):
            errors.append(f"{tid}: background != sidebar")
            theme_ok = False
        for ck in REQUIRED_OPAQUE_SEEDS:
            if not hex6.match(str(s.get(ck, ""))):
                errors.append(f"{tid}: seeds.{ck}={s.get(ck)!r} is missing or not opaque 6-digit hex")
                theme_ok = False
        for rk in REQUIRED_ALPHA_OR_HEX_SEEDS:
            if not hex_any.match(str(s.get(rk, ""))):
                errors.append(f"{tid}: seeds.{rk}={s.get(rk)!r} is missing or not valid hex")
                theme_ok = False
        for ek in OPTIONAL_HEX_SEEDS:
            if ek in s and not hex_any.match(str(s[ek])):
                errors.append(f"{tid}: seeds.{ek}={s[ek]!r} is not valid hex")
                theme_ok = False

        missing_syn = sorted(OFFICIAL_SYNTAX_KEYS - set(syn))
        extra_syn = sorted(set(syn) - OFFICIAL_SYNTAX_KEYS)
        if missing_syn:
            errors.append(f"{tid}: missing syntax keys {missing_syn}")
            theme_ok = False
        if extra_syn:
            errors.append(f"{tid}: unknown syntax keys {extra_syn}")
            theme_ok = False
        for sk, sv in syn.items():
            if not hex6.match(str(sv)):
                errors.append(f"{tid}: syntax.{sk}={sv!r} is not 6-digit hex")
                theme_ok = False

        if theme_ok:
            for k1, k2 in (("primary", "warning"), ("primary", "error"), ("primary", "codeForeground"), ("primary", "success")):
                if str(s[k1]).upper() == str(s[k2]).upper():
                    errors.append(f"{tid}: semantic token collision seeds.{k1} == seeds.{k2} ({s[k1]})")
            valid_cli_themes[tid] = data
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
                    if not is_within_root(resolved, PLUGIN_ROOT) or not resolved.is_file():
                        errors.append(f"{tid}: wallpapers.{surface}.src missing or escapes root '{src}'")
                rendering = cfg.get("rendering", "auto")
                if rendering not in {"auto", "pixelated"}:
                    errors.append(f"{tid}: wallpapers.{surface}.rendering invalid '{rendering}'")
                opacity = cfg.get("opacity", 1)
                if not isinstance(opacity, (int, float)) or isinstance(opacity, bool) or not (0 < opacity <= 1):
                    errors.append(f"{tid}: wallpapers.{surface}.opacity must be in (0, 1], got {opacity!r}")

    for tid, prefix in THEME_ASSET_PREFIX.items():
        if tid not in seen_ids:
            errors.append(f"missing theme file themes/{tid}.json")
        validate_svg_file(ASSETS_DIR / f"{prefix}-home.svg", errors, warnings, wallpaper_kind="home", strict_release=strict_release)
        validate_svg_file(ASSETS_DIR / f"{prefix}-chat.svg", errors, warnings, wallpaper_kind="chat", strict_release=strict_release)

    unexpected_themes = sorted(seen_ids - set(THEME_ASSET_PREFIX))
    if unexpected_themes:
        errors.append(f"unexpected extra theme files in themes/: {unexpected_themes}")

    validate_svg_file(ASSETS_DIR / "logo.svg", errors, warnings, wallpaper_kind=None)

    if DOCS_DIR.is_dir():
        for doc_svg in sorted(DOCS_DIR.glob("*.svg")):
            validate_svg_file(doc_svg, errors, warnings, wallpaper_kind=None)

    if BUNDLED_CLI_DIR.is_dir():
        expected_cli_files = {f"world-lucky-{tid}.json" for tid in THEME_ORDER}
        actual_cli_files = {p.name for p in BUNDLED_CLI_DIR.glob("*.json")}
        stale_cli_files = sorted(actual_cli_files - expected_cli_files)
        if stale_cli_files:
            errors.append(f"docs/cli-themes contains stale files: {stale_cli_files}")
        for tid, tdata in sorted(valid_cli_themes.items()):
            bundled_file = BUNDLED_CLI_DIR / f"world-lucky-{tid}.json"
            if not bundled_file.is_file():
                errors.append(f"docs/cli-themes missing world-lucky-{tid}.json")
                continue
            try:
                actual_cli = json.loads(bundled_file.read_bytes().decode("utf-8-sig"))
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
            sk_text = read_utf8_text(sk_md)
            m = re.search(r"(?m)^name:\s*(\S+)\s*$", sk_text)
            if not m or m.group(1) != sk_dir.name:
                errors.append(f"skills/{sk_dir.name}/SKILL.md: frontmatter name mismatch")
            if re.search(r"[A-Za-z]:\\Users\\", sk_text) or "/Users/" in sk_text:
                errors.append(f"skills/{sk_dir.name}/SKILL.md: contains hardcoded user home path")

    if CHARMS_MD.is_file():
        entries = parse_charms()
        if len(entries) < 24:
            errors.append(f"world-charms.md has only {len(entries)} entries (<24)")
        over = [(e["country"], len(e["origin"])) for e in entries if len(e["origin"]) > 50]
        if over:
            errors.append(f"origins > 50 chars: {over}")
        raw_tids = [
            [c.strip() for c in ln.strip().strip("|").split("|")][7].strip("`")
            for ln in read_utf8_text(CHARMS_MD).splitlines()
            if re.match(r"^\|\s*\d+\s*\|", ln) and len(ln.strip().strip("|").split("|")) >= 8
        ]
        unmigrated = [rt for rt in raw_tids if rt not in THEME_ASSET_PREFIX]
        if unmigrated:
            errors.append(f"unknown or unmigrated theme_ids in world-charms.md: {sorted(set(unmigrated))}")
    else:
        entries = []
        errors.append("missing world-charms.md")

    if strict_release and not errors:
        studio_file = DOCS_DIR / "studio.html"
        if not studio_file.is_file():
            errors.append("docs/studio.html missing (run 'python scripts/lucky_ctl.py studio')")
        else:
            if read_utf8_text(studio_file) != build_studio_html():
                errors.append("docs/studio.html out of sync with current themes/SVGs (run 'python scripts/lucky_ctl.py studio')")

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

    p_sc = sub.add_parser("scene", help="One-command work-mode preset combining opacity + motion")
    p_sc.add_argument("preset", choices=list(SCENE_PRESETS.keys()))
    p_sc.add_argument("--theme", default="all")
    p_sc.add_argument("--respect-os", action="store_true", help="Keep motion=on even if OS reduced-motion is active")

    p_st = sub.add_parser("studio", help="Build self-contained 60fps Interactive Theme Studio HTML workbench")
    p_st.add_argument("--out", default=None, help="Output HTML path (default docs/studio.html)")
    p_st.add_argument("--open", action="store_true", help="Open generated Studio HTML in default browser")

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
    p_ex.add_argument("--dark", default=None, help="Dark theme ID for --apply-adaptive (default dark-1-gold)")
    p_ex.add_argument("--light", default=None, help="Light theme ID for --apply-adaptive (default light-1-warm)")
    p_ex.add_argument("--settings-path", default=None, help="Override CLI settings.json path")

    p_dr = sub.add_parser("draw")
    p_dr.add_argument("--country", default=None, help="Filter by country, region alias, or lucky charm name")
    p_dr.add_argument("--theme", default=None, help="Filter charms matching a specific theme ID")
    p_dr.add_argument("--list", action="store_true", help="List all 28 cultural lucky charms")
    dr_mode = p_dr.add_mutually_exclusive_group()
    dr_mode.add_argument("--date", default=None, help="Deterministic ISO date YYYY-MM-DD")
    dr_mode.add_argument("--random", action="store_true", help="Pick randomly (works globally or within --country)")
    p_dr.add_argument("--pretty", action="store_true", help="Format output as a terminal card or aligned table")

    p_pal = sub.add_parser("palette")
    p_pal.add_argument("--theme", default="all")
    p_pal.add_argument("--format", choices=["table", "markdown", "json"], default="table")

    p_val = sub.add_parser("validate")
    p_val.add_argument("--strict-release", action="store_true", help="Also warn if motion=always is active before public tagging")

    args = parser.parse_args()
    return {
        "status": cmd_status,
        "scene": cmd_scene,
        "studio": cmd_studio,
        "opacity": cmd_opacity,
        "motion": cmd_motion,
        "export-cli": cmd_export_cli,
        "draw": cmd_draw,
        "palette": cmd_palette,
        "validate": cmd_validate,
    }[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
