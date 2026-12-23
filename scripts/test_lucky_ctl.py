#!/usr/bin/env python3
"""Zero-dependency regression test suite for World Lucky Charms (v2.2.0).

Run via:
  python -B scripts/test_lucky_ctl.py
"""

from __future__ import annotations

import datetime
import json
import os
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
    def test_01_strip_jsonc_preserves_urls_and_strips_comments_and_trailing_commas(self) -> None:
        sample = """{
          // Header comment with https://example.com
          "url": "https://github.com/daqi88158-ctrl/world-lucky-charms", /* inline block */
          "nested": ["a//b", "c/*d*/e",],
        }"""
        parsed = json.loads(lucky_ctl.strip_jsonc(sample))
        self.assertEqual(parsed["url"], "https://github.com/daqi88158-ctrl/world-lucky-charms")
        self.assertEqual(parsed["nested"], ["a//b", "c/*d*/e"])

    def test_02_validate_passes_with_zero_errors_and_warnings(self) -> None:
        proc = run_cli("validate")
        self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
        self.assertIn("Themes: 7 | Charms: 28 | Errors: 0 | Warnings: 0", proc.stdout)

    def test_03_all_5_themes_meet_wcag_aaa_body_and_aa_tokens(self) -> None:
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
            seen_ids.add(item["id"])
        self.assertEqual(len(seen_ids), 28)

    def test_05_draw_gbk_and_cp1252_narrow_console_safety(self) -> None:
        for enc in ("gbk", "cp1252"):
            proc = run_cli("draw", "--list", "--pretty", env_overrides={"PYTHONIOENCODING": enc})
            self.assertEqual(proc.returncode, 0, msg=f"Failed under {enc}: {proc.stderr}")
            self.assertIn("盘长结", proc.stdout)

    def test_06_draw_aliases_pretty_card_and_error_guards(self) -> None:
        for query in ("北欧", "地中海", "中国结", "凯尔特"):
            proc = run_cli("draw", "--country", query, "--pretty")
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            self.assertIn("今日寰宇好运签", proc.stdout)
            self.assertIn("契合主题", proc.stdout)

        bad_date = run_cli("draw", "--date", "2026-99-99")
        self.assertNotEqual(bad_date.returncode, 0)
        empty_q = run_cli("draw", "--country", "   ")
        self.assertNotEqual(empty_q.returncode, 0)

    def test_07_export_cli_and_adaptive_settings_non_destructive_merge(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            out_dir = tmp_path / "themes"
            settings_file = tmp_path / "settings.json"
            settings_file.write_text(
                '// user comment\n{\n  "vimMode": true,\n  "colorScheme": "Default",\n}\n',
                encoding="utf-8",
            )
            proc = run_cli(
                "export-cli",
                "--theme", "emerald-clover",
                "--out-dir", str(out_dir),
                "--apply-adaptive",
                "--dark", "emerald-clover",
                "--light", "nordic-mist",
                "--settings-path", str(settings_file),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
            self.assertTrue((out_dir / "world-lucky-emerald-clover.json").is_file())
            self.assertTrue((out_dir / "world-lucky-nordic-mist.json").is_file())

            merged = json.loads(settings_file.read_text(encoding="utf-8"))
            self.assertTrue(merged["vimMode"])
            self.assertEqual(merged["colorScheme"], "adaptive")
            self.assertIn("翡翠四叶", merged["darkColorScheme"])
            self.assertIn("极光晴雪", merged["lightColorScheme"])

            # Reject mismatched light/dark mode arguments
            bad_mode = run_cli(
                "export-cli",
                "--out-dir", str(out_dir),
                "--apply-adaptive",
                "--dark", "auspicious-ivory",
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

            self.assertEqual(run_sb("opacity", "all-off", "--theme", "gilded-midnight").returncode, 0)
            # Transitioning from all-off -> chat-off must restore home wallpaper cleanly
            self.assertEqual(run_sb("opacity", "chat-off", "--theme", "gilded-midnight").returncode, 0)
            gm = json.loads(lucky_ctl.strip_jsonc((sandbox / "themes" / "gilded-midnight.json").read_text(encoding="utf-8")))
            self.assertIn("home", gm["wallpapers"])
            self.assertNotIn("chat", gm["wallpapers"])

            self.assertEqual(run_sb("motion", "off", "--theme", "gilded-midnight").returncode, 0)
            self.assertEqual(run_sb("motion", "always", "--theme", "gilded-midnight").returncode, 0)
            self.assertIn("LUCKY-PRM-ALWAYS", (sandbox / "assets" / "midnight-chat.svg").read_text(encoding="utf-8"))
            self.assertEqual(run_sb("motion", "on", "--theme", "gilded-midnight").returncode, 0)
            self.assertNotIn("LUCKY-PRM-ALWAYS", (sandbox / "assets" / "midnight-chat.svg").read_text(encoding="utf-8"))
            self.assertEqual(run_sb("opacity", "standard", "--theme", "gilded-midnight").returncode, 0)
            val = run_sb("validate")
            self.assertEqual(val.returncode, 0, msg=val.stdout + val.stderr)

    def test_10_adaptive_pair_shares_label_and_tracks_source(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sandbox = Path(tmp) / "plugin"
            shutil.copytree(REPO_ROOT, sandbox, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
            sb_ctl = sandbox / "scripts" / "lucky_ctl.py"
            env = os.environ.copy()
            env["PYTHONDONTWRITEBYTECODE"] = "1"

            def run_sb(*a: str) -> subprocess.CompletedProcess[str]:
                return subprocess.run([sys.executable, "-B", str(sb_ctl), *a], cwd=str(sandbox), env=env,
                                      capture_output=True, text=True, encoding="utf-8")

            self.assertEqual(run_sb("adaptive", "--dark", "emerald-clover", "--light", "nordic-mist").returncode, 0)
            dark = json.loads(lucky_ctl.strip_jsonc((sandbox / "themes" / "lucky-auto-dark.json").read_text(encoding="utf-8")))
            light = json.loads(lucky_ctl.strip_jsonc((sandbox / "themes" / "lucky-auto-light.json").read_text(encoding="utf-8")))
            self.assertEqual(dark["label"], light["label"])
            self.assertEqual((dark["mode"], light["mode"]), ("dark", "light"))
            self.assertEqual(dark["seeds"]["background"], "#0F1A17")
            # Opacity change must keep the adaptive pair in sync with its remembered sources
            self.assertEqual(run_sb("opacity", "subtle", "--theme", "emerald-clover").returncode, 0)
            dark2 = json.loads(lucky_ctl.strip_jsonc((sandbox / "themes" / "lucky-auto-dark.json").read_text(encoding="utf-8")))
            self.assertEqual(dark2["wallpapers"]["chat"]["opacity"], 0.45)
            self.assertNotEqual(run_sb("adaptive", "--dark", "nordic-mist").returncode, 0)
            val = run_sb("validate")
            self.assertEqual(val.returncode, 0, msg=val.stdout + val.stderr)

    def test_09_internal_markdown_links_and_version_sync(self) -> None:
        import re

        pj = json.loads(lucky_ctl.strip_jsonc((REPO_ROOT / "plugin.json").read_text(encoding="utf-8")))
        ver = pj["version"]
        for doc_rel in ("README.md", "docs/README.en.md", "docs/PALETTE_SPEC.md", "CHANGELOG.md"):
            doc_path = REPO_ROOT / doc_rel
            if not doc_path.is_file():
                continue
            text = doc_path.read_text(encoding="utf-8")
            if doc_rel in ("README.md", "docs/README.en.md"):
                self.assertIn(f"Release-v{ver}-", text, f"{doc_rel} badge version drift")
            if doc_rel == "CHANGELOG.md":
                self.assertIn(f"## [{ver}]", text, "CHANGELOG.md missing current version section")

            # Verify all local relative markdown links and HTML img src targets exist
            targets = re.findall(r'\[[^\]]*\]\(([^)#]+)(?:#[^)]*)?\)', text)
            targets += re.findall(r'<img[^>]+src="([^"]+)"', text)
            for tgt in targets:
                tgt = tgt.strip()
                if not tgt or "://" in tgt or tgt.startswith("mailto:"):
                    continue
                resolved = (doc_path.parent / tgt).resolve()
                # Skip LICENSE check when running inside installed plugin dir without LICENSE
                if resolved.name == "LICENSE" and not (REPO_ROOT / "LICENSE").exists():
                    continue
                self.assertTrue(
                    resolved.exists(),
                    f"Broken relative link '{tgt}' in {doc_rel} -> {resolved}",
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
