#!/usr/bin/env python3
"""Zero-dependency regression test suite for World Lucky Charms (v2.5.0).

Run via:
  python -B scripts/test_lucky_ctl.py
"""

from __future__ import annotations

import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

REPO_ROOT = Path(__file__).resolve().parent.parent
CTL_SCRIPT = REPO_ROOT / "scripts" / "lucky_ctl.py"
sys.path.insert(0, str(REPO_ROOT / "scripts"))
import lucky_ctl  # noqa: E402


def run_cli(*args: str, env_overrides: dict[str, str] | None = None, cwd: Path = REPO_ROOT) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if env_overrides:
        env.update(env_overrides)
    return subprocess.run(
        [sys.executable, "-B", str(CTL_SCRIPT), *args],
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


class LuckyCtlRegressionTests(unittest.TestCase):
    def test_01_strip_jsonc_bom_unclosed_comment_and_header_extraction(self) -> None:
        sample = "\ufeff{\n  // Header comment with https://example.com\n  \"url\": \"https://github.com/daqi88158-ctrl/world-lucky-charms\", /* inline block */\n  \"nested\": [\"a//b\", \"c/*d*/e\",],\n}"
        parsed = json.loads(lucky_ctl.strip_jsonc(sample))
        self.assertEqual(parsed["url"], "https://github.com/daqi88158-ctrl/world-lucky-charms")
        self.assertEqual(parsed["nested"], ["a//b", "c/*d*/e"])
        self.assertEqual(lucky_ctl.extract_header_comment(sample), "// Header comment with https://example.com")

        # Mid-file comments must not be hoisted as header comments
        mid_comment = '{\n  "a": 1,\n  // mid-file comment\n  "b": 2\n}'
        self.assertEqual(lucky_ctl.extract_header_comment(mid_comment), "")

        # Unterminated /* block comment must raise ValueError rather than silently truncating
        with self.assertRaises(ValueError):
            lucky_ctl.strip_jsonc('{"a": 1} /* unclosed')

    def test_02_validate_passes_with_zero_errors_and_legacy_aliases_work(self) -> None:
        proc = run_cli("validate")
        self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
        self.assertIn("Themes: 5 | Charms: 28 | Errors: 0 | Warnings: 0", proc.stdout)

        # Legacy theme IDs and removed adaptive IDs resolve cleanly as CLI aliases
        for old_id, expected_new in (
            ("gilded-midnight", "dark-1-gold"),
            ("emerald-clover", "dark-2-green"),
            ("aegean-nazar", "dark-3-blue"),
            ("auspicious-ivory", "light-1-warm"),
            ("nordic-mist", "light-2-cool"),
            ("lucky-auto-dark", "dark-1-gold"),
            ("lucky-auto-light", "light-1-warm"),
        ):
            self.assertEqual(lucky_ctl.resolve_themes(old_id), [expected_new])

    def test_03_all_5_themes_meet_wcag_aaa_body_and_aa_tokens(self) -> None:
        self.assertEqual(
            lucky_ctl.THEME_ORDER,
            ("dark-1-gold", "dark-2-green", "dark-3-blue", "light-1-warm", "light-2-cool"),
        )
        for tid in lucky_ctl.THEME_ORDER:
            audit = lucky_ctl.build_palette_audit(tid)
            self.assertGreaterEqual(audit["summary"]["body_min_aaa"], 11.49, tid)
            self.assertGreaterEqual(audit["summary"]["overall_min_aa"], 4.72, tid)
            self.assertEqual(audit["surfaces"]["background"], audit["surfaces"]["sidebar"], tid)

    def test_04_draw_28_day_full_rotation_and_origin_length_cap(self) -> None:
        seen_ids: set[int] = set()
        start = datetime.date(2026, 1, 1)
        for offset in range(28):
            dt = (start + datetime.timedelta(days=offset)).isoformat()
            proc = run_cli("draw", "--date", dt)
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            item = json.loads(proc.stdout)
            self.assertLessEqual(item["origin_length"], 50)
            self.assertIn(item["theme_id"], lucky_ctl.THEME_ASSET_PREFIX)
            seen_ids.add(item["id"])
        self.assertEqual(len(seen_ids), 28)

    def test_05_draw_gbk_cp1252_and_cjk_column_alignment(self) -> None:
        for enc in ("gbk", "cp1252"):
            proc = run_cli("draw", "--list", "--pretty", env_overrides={"PYTHONIOENCODING": enc})
            self.assertEqual(proc.returncode, 0, msg=f"Failed under {enc}: {proc.stderr}")
            self.assertIn("盘长结", proc.stdout)

        proc_utf8 = run_cli("draw", "--list", "--pretty")
        lines = [ln for ln in proc_utf8.stdout.splitlines() if re.match(r"^\d{2}\s+", ln)]
        self.assertEqual(len(lines), 28)
        # Every row's theme_id column must start at the exact same terminal display column
        theme_col_offsets = set()
        for ln in lines:
            m = re.search(r"(dark-[123]-[a-z]+|light-[12]-[a-z]+)", ln)
            self.assertIsNotNone(m, ln)
            theme_col_offsets.add(lucky_ctl.display_width(ln[: m.start()]))
        self.assertEqual(len(theme_col_offsets), 1, f"Misaligned CJK table columns: {theme_col_offsets}")

    def test_06_draw_country_with_random_aliases_and_error_guards(self) -> None:
        for query in ("北欧", "地中海", "中国结", "凯尔特"):
            proc = run_cli("draw", "--country", query, "--pretty")
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            self.assertIn("今日寰宇好运签", proc.stdout)
            self.assertIn("契合主题", proc.stdout)

        # --country and --random must work together for regional re-draws
        nordic_seen = set()
        for _ in range(15):
            proc_rnd = run_cli("draw", "--country", "北欧", "--random")
            self.assertEqual(proc_rnd.returncode, 0, msg=proc_rnd.stderr)
            item = json.loads(proc_rnd.stdout)
            self.assertIn(item["country"], ("挪威", "瑞典", "芬兰", "冰岛", "丹麦"))
            nordic_seen.add(item["country"])
        self.assertGreater(len(nordic_seen), 1)

        self.assertNotEqual(run_cli("draw", "--date", "2026-99-99").returncode, 0)
        self.assertNotEqual(run_cli("draw", "--country", "   ").returncode, 0)
        self.assertNotEqual(run_cli("draw", "--list", "--random").returncode, 0)

        # --theme filter returns only charms mapped to that theme
        proc_t = run_cli("draw", "--theme", "light-2-cool", "--random")
        self.assertEqual(proc_t.returncode, 0, msg=proc_t.stderr)
        self.assertEqual(json.loads(proc_t.stdout)["theme_id"], "light-2-cool")

    def test_07_export_cli_preserves_jsonc_comments_bom_and_guards_global_settings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            out_dir = tmp_path / "themes"
            out_dir.mkdir(parents=True, exist_ok=True)
            stale_legacy = out_dir / "world-lucky-gilded-midnight.json"
            stale_legacy.write_text("{}", encoding="utf-8")
            settings_file = tmp_path / "settings.json"
            # Write UTF-8 with BOM + top/inline comments + trailing comma
            settings_file.write_text(
                '\ufeff// top user comment\n{\n  "vimMode": true, // keep inline comment\n  "colorScheme": "Default",\n}\n',
                encoding="utf-8",
            )
            proc = run_cli(
                "export-cli",
                "--theme", "dark-2-green",
                "--out-dir", str(out_dir),
                "--apply-adaptive",
                "--dark", "dark-2-green",
                "--light", "light-2-cool",
                "--settings-path", str(settings_file),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
            self.assertTrue((out_dir / "world-lucky-dark-2-green.json").is_file())
            self.assertTrue((out_dir / "world-lucky-light-2-cool.json").is_file())
            self.assertFalse(stale_legacy.exists(), "Legacy v2.3 CLI theme file should be auto-cleaned")

            raw_after = settings_file.read_text(encoding="utf-8")
            self.assertIn("// top user comment", raw_after)
            self.assertIn("// keep inline comment", raw_after)
            merged = json.loads(lucky_ctl.strip_jsonc(raw_after))
            self.assertTrue(merged["vimMode"])
            self.assertEqual(merged["colorScheme"], "adaptive")
            self.assertIn("翡翠墨绿", merged["darkColorScheme"])
            self.assertIn("极光冷白", merged["lightColorScheme"])

            # Guard: custom --out-dir + --apply-adaptive WITHOUT --settings-path must refuse global mutation
            unsafe = run_cli("export-cli", "--out-dir", str(out_dir), "--apply-adaptive")
            self.assertNotEqual(unsafe.returncode, 0)

            # Reject mismatched light/dark mode arguments
            bad_mode = run_cli(
                "export-cli",
                "--out-dir", str(out_dir),
                "--apply-adaptive",
                "--dark", "light-1-warm",
                "--settings-path", str(settings_file),
            )
            self.assertNotEqual(bad_mode.returncode, 0)

    def test_08_opacity_and_motion_state_machine_in_isolated_sandbox(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sandbox = Path(tmp) / "plugin"
            shutil.copytree(
                REPO_ROOT,
                sandbox,
                ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
            )
            sb_ctl = sandbox / "scripts" / "lucky_ctl.py"

            def run_sb(*a: str) -> subprocess.CompletedProcess[str]:
                env = os.environ.copy()
                env["PYTHONDONTWRITEBYTECODE"] = "1"
                return subprocess.run(
                    [sys.executable, "-B", str(sb_ctl), *a],
                    cwd=str(sandbox),
                    env=env,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                )

            self.assertEqual(run_sb("opacity", "all-off", "--theme", "dark-1-gold").returncode, 0)
            self.assertEqual(run_sb("opacity", "chat-off", "--theme", "dark-1-gold").returncode, 0)
            gm = json.loads(lucky_ctl.strip_jsonc((sandbox / "themes" / "dark-1-gold.json").read_text(encoding="utf-8")))
            self.assertIn("home", gm["wallpapers"])
            self.assertNotIn("chat", gm["wallpapers"])

            self.assertEqual(run_sb("motion", "off", "--theme", "dark-1-gold").returncode, 0)
            self.assertEqual(run_sb("motion", "always", "--theme", "dark-1-gold").returncode, 0)
            self.assertIn("LUCKY-PRM-ALWAYS", (sandbox / "assets" / "midnight-chat.svg").read_text(encoding="utf-8"))
            # validate --strict-release must warn when motion=always bypasses OS prefers-reduced-motion
            val_alw = run_sb("validate", "--strict-release")
            self.assertNotEqual(val_alw.returncode, 0)
            self.assertIn("[WARN]", val_alw.stdout)

            # Local validate without --strict-release allows motion=always for Windows reduced-motion users
            val_local = run_sb("validate")
            self.assertEqual(val_local.returncode, 0, msg=val_local.stdout + val_local.stderr)

            self.assertEqual(run_sb("motion", "on", "--theme", "dark-1-gold").returncode, 0)
            self.assertNotIn("LUCKY-PRM-ALWAYS", (sandbox / "assets" / "midnight-chat.svg").read_text(encoding="utf-8"))
            self.assertEqual(run_sb("scene", "focus", "--theme", "dark-1-gold").returncode, 0)
            gm_focus = json.loads(lucky_ctl.strip_jsonc((sandbox / "themes" / "dark-1-gold.json").read_text(encoding="utf-8")))
            self.assertIn("home", gm_focus["wallpapers"])
            self.assertNotIn("chat", gm_focus["wallpapers"])
            self.assertIn("LUCKY-ANIM-HOOK-OFF", (sandbox / "assets" / "midnight-home.svg").read_text(encoding="utf-8"))

            self.assertEqual(run_sb("scene", "cinema", "--respect-os", "--theme", "dark-1-gold").returncode, 0)
            self.assertEqual(run_sb("opacity", "standard", "--theme", "dark-1-gold").returncode, 0)
            val = run_sb("validate")
            self.assertEqual(val.returncode, 0, msg=val.stdout + val.stderr)

    def test_09_internal_links_license_ci_and_version_sync(self) -> None:
        pj = json.loads(lucky_ctl.strip_jsonc((REPO_ROOT / "plugin.json").read_text(encoding="utf-8-sig")))
        ver = pj["version"]
        self.assertTrue((REPO_ROOT / "LICENSE").is_file(), "Missing root LICENSE file")
        self.assertTrue((REPO_ROOT / ".github" / "workflows" / "validate.yml").is_file(), "Missing CI workflow")

        for doc_rel in ("README.md", "docs/README.en.md", "docs/PALETTE_SPEC.md", "CHANGELOG.md"):
            doc_path = REPO_ROOT / doc_rel
            self.assertTrue(doc_path.is_file(), f"Missing {doc_rel}")
            text = doc_path.read_text(encoding="utf-8-sig")
            if doc_rel in ("README.md", "docs/README.en.md"):
                self.assertIn(f"Release-v{ver}-", text, f"{doc_rel} badge version drift")
            if doc_rel == "docs/PALETTE_SPEC.md":
                self.assertIn(f"(v{ver})", text, "PALETTE_SPEC.md version drift")
            if doc_rel == "CHANGELOG.md":
                self.assertIn(f"## [{ver}]", text, "CHANGELOG.md missing current version section")

            targets = re.findall(r'\[[^\]]*\]\(([^)#]+)(?:#[^)]*)?\)', text)
            targets += re.findall(r'<img[^>]+src="([^"]+)"', text)
            targets += re.findall(r'<a[^>]+href="([^"#]+)"', text)
            for tgt in targets:
                tgt = tgt.strip()
                if not tgt or "://" in tgt or tgt.startswith("mailto:"):
                    continue
                resolved = (doc_path.parent / tgt).resolve()
                self.assertTrue(
                    resolved.exists(),
                    f"Broken relative link '{tgt}' in {doc_rel} -> {resolved}",
                )

    def test_10_validator_crash_resilience_and_security_guards(self) -> None:
        # Sibling-prefix path containment must reject ../world-lucky-charms-evil
        root = Path(r"C:\plugins\world-lucky-charms") if os.name == "nt" else Path("/tmp/world-lucky-charms")
        sibling = Path(str(root) + "-evil") / "logo.svg"
        self.assertFalse(lucky_ctl.is_within_root(sibling, root))

        # Millisecond strobing durations & animation-duration must be parsed in seconds
        durs = lucky_ctl.parse_animation_durations_sec(".a { animation: spin 200ms linear -4s infinite; } .b { animation-duration: 16s; }")
        self.assertEqual(durs, [0.2, 16.0])

        with tempfile.TemporaryDirectory() as tmp:
            sandbox = Path(tmp) / "plugin"
            shutil.copytree(REPO_ROOT, sandbox, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
            sb_ctl = sandbox / "scripts" / "lucky_ctl.py"

            # Corrupting JSON or dropping a syntax key must report [ERROR] cleanly with ZERO Python Traceback
            (sandbox / "themes" / "dark-1-gold.json").write_text("{ broken json", encoding="utf-8")
            t2 = (sandbox / "themes" / "light-2-cool.json").read_text(encoding="utf-8").replace('"tag": "#B5352B",\n', "")
            (sandbox / "themes" / "light-2-cool.json").write_text(t2, encoding="utf-8")

            proc = subprocess.run(
                [sys.executable, "-B", str(sb_ctl), "validate"],
                cwd=str(sandbox),
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertNotIn("Traceback", proc.stderr)
            self.assertIn("[ERROR] dark-1-gold.json: JSONC parse error", proc.stdout)
            self.assertIn("[ERROR] light-2-cool: missing syntax keys ['tag']", proc.stdout)

    def test_11_gpu_svg_pipeline_zero_semantic_collisions_and_studio_workbench(self) -> None:
        # Every wallpaper must be 100% GPU-composited (no <mask>, no stroke-dashoffset, no fill-box)
        for sf in sorted((REPO_ROOT / "assets").glob("*-*.svg")):
            raw = sf.read_text(encoding="utf-8-sig")
            self.assertNotIn("<mask", raw.lower(), sf.name)
            self.assertNotIn("stroke-dashoffset", raw.lower(), sf.name)
            self.assertNotIn("fill-box", raw.lower(), sf.name)

        # Studio command must build a valid self-contained HTML workbench
        with tempfile.TemporaryDirectory() as tmp:
            studio_out = Path(tmp) / "studio.html"
            proc = run_cli("studio", "--out", str(studio_out))
            self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
            html = studio_out.read_text(encoding="utf-8")
            self.assertIn("World Lucky Charms v2.5", html)
            self.assertIn("dark-1-gold", html)
            self.assertIn("light-2-cool", html)
            self.assertIn('execCommand("copy")', html)
            self.assertNotIn("</script>", html.split("const DATA = ", 1)[1].split(";\n", 1)[0])

    def test_12_release_hardening_edge_cases(self) -> None:
        # 1. JSONC patcher must handle URL strings on the last property and trailing comments containing '}'
        url_raw = '{\n  "homepage": "https://example.com"\n}\n'
        url_out = lucky_ctl.patch_jsonc_top_level_strings(url_raw, {"colorScheme": "adaptive"})
        url_parsed = json.loads(lucky_ctl.strip_jsonc(url_out))
        self.assertEqual(url_parsed["homepage"], "https://example.com")
        self.assertEqual(url_parsed["colorScheme"], "adaptive")

        brace_raw = '{\n  "vimMode": true\n} // e.g. {"foo": 1}\n'
        brace_out = lucky_ctl.patch_jsonc_top_level_strings(brace_raw, {"colorScheme": "adaptive"})
        brace_parsed = json.loads(lucky_ctl.strip_jsonc(brace_out))
        self.assertTrue(brace_parsed["vimMode"])
        self.assertEqual(brace_parsed["colorScheme"], "adaptive")
        self.assertIn('// e.g. {"foo": 1}', brace_out)

        # 2. Sandbox checks: night -> focus resets home opacity to 1; wallpapers=null does not crash; SVG nesting bug caught
        with tempfile.TemporaryDirectory() as tmp:
            sandbox = Path(tmp) / "plugin"
            shutil.copytree(REPO_ROOT, sandbox, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
            sb_ctl = sandbox / "scripts" / "lucky_ctl.py"

            def run_sb(*a: str) -> subprocess.CompletedProcess[str]:
                env = os.environ.copy()
                env["PYTHONDONTWRITEBYTECODE"] = "1"
                return subprocess.run(
                    [sys.executable, "-B", str(sb_ctl), *a],
                    cwd=str(sandbox),
                    env=env,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                )

            self.assertEqual(run_sb("scene", "night", "--theme", "dark-2-green").returncode, 0)
            self.assertEqual(run_sb("scene", "focus", "--theme", "dark-2-green").returncode, 0)
            em = json.loads(lucky_ctl.strip_jsonc((sandbox / "themes" / "dark-2-green.json").read_text(encoding="utf-8")))
            self.assertEqual(em["wallpapers"]["home"]["opacity"], 1)
            self.assertNotIn("chat", em["wallpapers"])

            # Null wallpapers field must not crash opacity command
            em["wallpapers"] = None
            (sandbox / "themes" / "dark-2-green.json").write_text(json.dumps(em, indent=2), encoding="utf-8")
            self.assertEqual(run_sb("opacity", "standard", "--theme", "dark-2-green").returncode, 0)

            # Misplaced </g> nesting chat-side-crest inside chat-side-orbit must be caught by validate
            mc = sandbox / "assets" / "midnight-chat.svg"
            bad_svg = mc.read_text(encoding="utf-8").replace(
                '</g>\n        <g class="chat-side-crest" opacity="0.58">',
                '<g class="chat-side-crest" opacity="0.58">',
                1,
            )
            bad_svg = bad_svg.replace("</svg>\n\n  <!-- Right Wing", "</g>\n  </svg>\n\n  <!-- Right Wing", 1)
            mc.write_text(bad_svg, encoding="utf-8")
            val_bad = run_sb("validate")
            self.assertNotEqual(val_bad.returncode, 0)
            self.assertIn("chat-side-crest nested inside chat-side-orbit", val_bad.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
