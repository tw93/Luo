#!/usr/bin/env python3
"""Unit test suite for Luo's web slicing & static subset delivery toolkit.

Verifies:
  1. 100% disjoint and 100% complete codepoint coverage across all
     ``build_web_slices.py`` WOFF2 slices vs ``dist/Luo-Regular.ttf`` (both in
     ``manifest.json``, CSS ``unicode-range`` rules, and actual slice ``cmap``
     tables).
  2. Valid CSS ``@font-face`` / ``unicode-range`` syntax and exact SHA-256
     content hash matching on every generated WOFF2 file.
  3. Zero layout shift: identical ``hmtx`` glyph advances/LSBs, TrueType glyph
     bounding boxes/coordinates, and ``hhea`` / ``OS/2`` vertical metrics
     compared to ``dist/Luo-Regular.ttf``.
  4. GPOS ``kern`` pair preservation on adjacent CJK punctuation pairs
     (``」「``, ``）（``, ``！？``, ``，“``, etc.) in both ``luo-punct`` slice
     and ``pack_subset.py``.
  5. ``pack_subset.py`` corpus scanning across ``index.html`` + ``proof/a4.html``,
     HTML ``<script>`` / ``<style>`` noise stripping, Markdown/Astro/JSON
     inputs, non-BMP (supplementary plane / emoji) codepoints, and empty input
     edge cases.

Dependencies: Python 3.12+ stdlib + ``fontTools[woff]`` + ``brotli``.
"""

from __future__ import annotations

import hashlib
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

from fontTools.ttLib import TTFont

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_web_slices as web_slices  # noqa: E402
import pack_subset as subset_packer  # noqa: E402

MASTER_TTF = ROOT / "dist" / "MoonlightKai-Regular.ttf"
MASTER_WOFF2 = ROOT / "dist" / "MoonlightKai-Regular.woff2"

UNICODE_RANGE_TOKEN_RE = re.compile(
    r"^U\+[0-9A-F]{1,6}(?:-[0-9A-F]{1,6})?$"
)
FONT_FACE_BLOCK_RE = re.compile(
    r"@font-face\s*\{([^}]+)\}", re.MULTILINE
)


def extract_gpos_kern_pairs(tt: TTFont) -> dict[tuple[str, str], tuple[int, int, int, int]]:
    """Extract all non-zero ``(char1, char2) -> (xPl1, xAdv1, xPl2, xAdv2)`` GPOS kern pairs."""
    if "GPOS" not in tt:
        return {}
    cmap = tt.getBestCmap() or {}
    rev_cmap: dict[str, list[int]] = {}
    for cp, gname in cmap.items():
        rev_cmap.setdefault(gname, []).append(cp)

    gpos = tt["GPOS"].table
    kern_lookup_indices: set[int] = set()
    if gpos.FeatureList:
        for frec in gpos.FeatureList.FeatureRecord:
            if frec.FeatureTag == "kern":
                kern_lookup_indices.update(frec.Feature.LookupListIndex)

    pairs: dict[tuple[str, str], tuple[int, int, int, int]] = {}
    for lidx in sorted(kern_lookup_indices):
        lookup = gpos.LookupList.Lookup[lidx]
        for sub in lookup.SubTable:
            # Unwrap ExtensionPos (LookupType 9) if present
            actual = sub.ExtSubTable if lookup.LookupType == 9 else sub
            if actual.Format == 1:
                for g1, pset in zip(actual.Coverage.glyphs, actual.PairSet):
                    if g1 not in rev_cmap:
                        continue
                    for pvr in pset.PairValueRecord:
                        g2 = pvr.SecondGlyph
                        if g2 not in rev_cmap:
                            continue
                        v1 = pvr.Value1
                        v2 = pvr.Value2
                        vec = (
                            getattr(v1, "XPlacement", 0) or 0,
                            getattr(v1, "XAdvance", 0) or 0,
                            getattr(v2, "XPlacement", 0) or 0,
                            getattr(v2, "XAdvance", 0) or 0,
                        )
                        if any(vec):
                            for c1 in rev_cmap[g1]:
                                for c2 in rev_cmap[g2]:
                                    pairs[(chr(c1), chr(c2))] = vec
            elif actual.Format == 2:
                cov = list(actual.Coverage.glyphs)
                c1_defs = dict(actual.ClassDef1.classDefs)
                c2_defs = dict(actual.ClassDef2.classDefs)
                # Class 0 in ClassDef2 represents any covered/mapped glyph not in ClassDef2
                all_mapped_glyphs = list(rev_cmap.keys())
                for g1 in cov:
                    if g1 not in rev_cmap:
                        continue
                    cl1 = c1_defs.get(g1, 0)
                    if cl1 >= len(actual.Class1Record):
                        continue
                    c1_rec = actual.Class1Record[cl1]
                    for g2 in all_mapped_glyphs:
                        cl2 = c2_defs.get(g2, 0)
                        if cl2 >= len(c1_rec.Class2Record):
                            continue
                        rec = c1_rec.Class2Record[cl2]
                        v1 = rec.Value1
                        v2 = rec.Value2
                        vec = (
                            getattr(v1, "XPlacement", 0) or 0,
                            getattr(v1, "XAdvance", 0) or 0,
                            getattr(v2, "XPlacement", 0) or 0,
                            getattr(v2, "XAdvance", 0) or 0,
                        )
                        if any(vec):
                            for c1 in rev_cmap[g1]:
                                for c2 in rev_cmap[g2]:
                                    pairs[(chr(c1), chr(c2))] = vec
    return pairs


class SubsetDeliveryTestCase(unittest.TestCase):
    """End-to-end verification of build_web_slices.py and pack_subset.py."""

    master_tt: TTFont
    master_cmap: dict[int, str]
    master_kern_pairs: dict[tuple[str, str], tuple[int, int, int, int]]
    slices_tmpdir: tempfile.TemporaryDirectory[str]
    slices_dir: Path
    manifest: dict[str, object]

    @classmethod
    def setUpClass(cls) -> None:
        if not MASTER_TTF.exists():
            raise unittest.SkipTest(f"Master font missing: {MASTER_TTF}")
        cls.master_tt = TTFont(MASTER_TTF)
        cls.master_cmap = dict(cls.master_tt.getBestCmap() or {})
        cls.master_kern_pairs = extract_gpos_kern_pairs(cls.master_tt)

        # Build web slices once in an isolated temp dir for fast, thorough inspection.
        cls.slices_tmpdir = tempfile.TemporaryDirectory(prefix="luo-test-slices-")
        cls.slices_dir = Path(cls.slices_tmpdir.name)
        cls.manifest = web_slices.build_web_slices(
            font_path=MASTER_TTF,
            out_dir=cls.slices_dir,
            url_prefix="./",
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.slices_tmpdir.cleanup()
        cls.master_tt.close()

    def _assert_vertical_metrics_match_master(self, sub_tt: TTFont, label: str) -> None:
        self.assertEqual(
            sub_tt["head"].unitsPerEm,
            self.master_tt["head"].unitsPerEm,
            f"{label}: unitsPerEm mismatch",
        )
        for attr in ("ascent", "descent", "lineGap"):
            self.assertEqual(
                getattr(sub_tt["hhea"], attr),
                getattr(self.master_tt["hhea"], attr),
                f"{label}: hhea.{attr} mismatch",
            )
        if "vhea" in self.master_tt:
            self.assertIn("vhea", sub_tt, f"{label}: missing vhea table")
            for attr in ("ascent", "descent", "lineGap"):
                self.assertEqual(
                    getattr(sub_tt["vhea"], attr),
                    getattr(self.master_tt["vhea"], attr),
                    f"{label}: vhea.{attr} mismatch",
                )
        if "gasp" in self.master_tt:
            self.assertIn("gasp", sub_tt, f"{label}: missing gasp table")
            self.assertEqual(
                sub_tt["gasp"].version,
                self.master_tt["gasp"].version,
                f"{label}: gasp.version mismatch",
            )
            self.assertEqual(
                dict(sub_tt["gasp"].gaspRange),
                dict(self.master_tt["gasp"].gaspRange),
                f"{label}: gasp.gaspRange mismatch",
            )
        for attr in (
            "sTypoAscender",
            "sTypoDescender",
            "sTypoLineGap",
            "usWinAscent",
            "usWinDescent",
            "sxHeight",
            "sCapHeight",
            "fsSelection",
            "xAvgCharWidth",
        ):
            self.assertEqual(
                getattr(sub_tt["OS/2"], attr),
                getattr(self.master_tt["OS/2"], attr),
                f"{label}: OS/2.{attr} mismatch",
            )

    def test_web_slices_disjoint_and_complete_partition(self) -> None:
        slices = self.manifest["slices"]
        assert isinstance(slices, list)
        master_cps = set(self.master_cmap.keys())
        if len(master_cps) >= 6500:
            self.assertGreaterEqual(len(slices), 55)
            self.assertLessEqual(len(slices), 68)
        elif len(master_cps) >= 3500:
            self.assertGreaterEqual(len(slices), 45)
            self.assertLessEqual(len(slices), 68)
        else:
            # Smaller diagnostic subsets (e.g. starter in CI) skip 0-char buckets cleanly.
            self.assertGreaterEqual(len(slices), 8)
            self.assertLessEqual(len(slices), 68)
        union_manifest_cps: set[int] = set()
        union_woff2_cps: set[int] = set()

        for item in slices:
            assert isinstance(item, dict)
            slice_id = str(item["id"])
            self.assertGreater(int(item["char_count"]), 0, f"Empty slice {slice_id}")
            woff2_path = self.slices_dir / str(item["filename"])
            self.assertTrue(woff2_path.is_file(), f"Missing slice file {woff2_path}")

            # Verify SHA-256 content hash in filename and manifest
            raw_bytes = woff2_path.read_bytes()
            actual_sha = hashlib.sha256(raw_bytes).hexdigest()
            self.assertEqual(actual_sha, item["sha256"])
            self.assertEqual(actual_sha[:8], item["hash"])
            self.assertIn(f".{actual_sha[:8]}.woff2", woff2_path.name)
            self.assertEqual(len(raw_bytes), item["woff2_bytes"])

            # Verify unicode-range parses cleanly to exact manifest codepoints
            manifest_cps = {int(tok[2:], 16) for tok in item["codepoints"]}
            parsed_urange = web_slices.parse_unicode_range(str(item["unicode_range"]))
            self.assertEqual(
                parsed_urange,
                manifest_cps,
                f"unicode-range mismatch in slice {slice_id}",
            )

            # Check zero overlap with previous slices
            self.assertTrue(
                union_manifest_cps.isdisjoint(manifest_cps),
                f"Overlapping manifest codepoints in slice {slice_id}",
            )
            union_manifest_cps |= manifest_cps

            # Open actual WOFF2 binary and verify cmap + vertical metrics + hmtx
            with TTFont(woff2_path) as sub_tt:
                sub_cmap = dict(sub_tt.getBestCmap() or {})
                sub_cps = set(sub_cmap.keys())
                self.assertEqual(
                    sub_cps,
                    manifest_cps,
                    f"WOFF2 cmap != manifest codepoints in {slice_id}",
                )
                self.assertTrue(
                    union_woff2_cps.isdisjoint(sub_cps),
                    f"Overlapping WOFF2 cmap codepoints in {slice_id}",
                )
                union_woff2_cps |= sub_cps

                self._assert_vertical_metrics_match_master(sub_tt, slice_id)

                # Check every single glyph's hmtx (advanceWidth, lsb) and outline bounds
                sub_hmtx = sub_tt["hmtx"]
                master_hmtx = self.master_tt["hmtx"]
                sub_glyf = sub_tt["glyf"]
                master_glyf = self.master_tt["glyf"]
                for cp, sub_gname in sub_cmap.items():
                    master_gname = self.master_cmap[cp]
                    self.assertEqual(
                        sub_hmtx[sub_gname],
                        master_hmtx[master_gname],
                        f"hmtx mismatch for U+{cp:04X} in {slice_id}",
                    )
                    sg = sub_glyf[sub_gname]
                    mg = master_glyf[master_gname]
                    self.assertEqual(
                        sg.numberOfContours,
                        mg.numberOfContours,
                        f"contour count mismatch for U+{cp:04X} in {slice_id}",
                    )
                    if mg.numberOfContours > 0:
                        for b_attr in ("xMin", "yMin", "xMax", "yMax"):
                            self.assertEqual(
                                getattr(sg, b_attr),
                                getattr(mg, b_attr),
                                f"glyf.{b_attr} mismatch for U+{cp:04X} in {slice_id}",
                            )

        self.assertEqual(union_manifest_cps, master_cps)
        self.assertEqual(union_woff2_cps, master_cps)

    def test_sliced_css_syntax_and_url_resolution(self) -> None:
        css_path = self.slices_dir / "moonlight-kai-sliced.css"
        self.assertTrue(css_path.is_file())
        css_text = css_path.read_text(encoding="utf-8")

        blocks = FONT_FACE_BLOCK_RE.findall(css_text)
        slices = self.manifest["slices"]
        assert isinstance(slices, list)
        self.assertEqual(len(blocks), len(slices))

        all_css_cps: set[int] = set()
        for idx, block in enumerate(blocks):
            self.assertIn('font-family: "Moonlight Kai";', block)
            self.assertIn("font-display: swap;", block)

            url_match = re.search(r'src:\s*url\("([^"]+)"\)\s*format\("woff2"\);', block)
            self.assertIsNotNone(url_match, f"Missing src url in block {idx}")
            assert url_match is not None
            rel_url = url_match.group(1)
            resolved_file = (self.slices_dir / rel_url).resolve()
            self.assertTrue(
                resolved_file.is_file(),
                f"CSS @font-face references non-existent file {rel_url}",
            )

            ur_match = re.search(r"unicode-range:\s*([^;]+);", block)
            self.assertIsNotNone(ur_match, f"Missing unicode-range in block {idx}")
            assert ur_match is not None
            ur_str = ur_match.group(1).strip()
            for tok in ur_str.split(","):
                tok_s = tok.strip()
                self.assertRegex(tok_s, UNICODE_RANGE_TOKEN_RE)
                if "-" in tok_s[2:]:
                    lo_s, hi_s = tok_s[2:].split("-", 1)
                    self.assertLess(int(lo_s, 16), int(hi_s, 16))

            block_cps = web_slices.parse_unicode_range(ur_str)
            self.assertTrue(all_css_cps.isdisjoint(block_cps))
            all_css_cps |= block_cps

        self.assertEqual(all_css_cps, set(self.master_cmap.keys()))

    def test_punct_slice_preserves_all_gpos_kern_pairs(self) -> None:
        slices = self.manifest["slices"]
        assert isinstance(slices, list)
        punct_meta = next(s for s in slices if s["id"] == "punct")
        self.assertTrue(punct_meta["preserve_kern"])
        self.assertLess(int(punct_meta["woff2_bytes"]), 8192)

        punct_woff2 = self.slices_dir / str(punct_meta["filename"])
        with TTFont(punct_woff2) as punct_tt:
            self.assertIn("GPOS", punct_tt)
            slice_pairs = extract_gpos_kern_pairs(punct_tt)

        self.assertGreater(len(self.master_kern_pairs), 100)
        self.assertEqual(slice_pairs, self.master_kern_pairs)
        for critical_pair in [
            ("」", "「"),
            ("）", "（"),
            ("！", "？"),
            ("，", "“"),
        ]:
            self.assertIn(critical_pair, slice_pairs)
            self.assertLess(
                slice_pairs[critical_pair][1],
                0,
                f"Expected negative XAdvance kern for {critical_pair}",
            )

    def test_pack_subset_on_homepage_and_a4_specimen(self) -> None:
        self.assertEqual(subset_packer.parse_args(["--text", "月"]).name_prefix, "MoonlightKai-Subset")
        with tempfile.TemporaryDirectory(prefix="luo-test-pack-") as tmp:
            out_dir = Path(tmp)
            report_file = out_dir / "report.json"
            report = subset_packer.pack_subset(
                font_path=MASTER_TTF,
                out_dir=out_dir,
                scan_targets=[ROOT / "index.html", ROOT / "proof" / "a4.html"],
                include_punct=True,
                emit_ttf=True,
                report_path=report_file,
            )

            self.assertTrue(report_file.is_file())
            self.assertEqual(report["scanned_file_count"], 2)
            self.assertTrue(report["preserve_kern"])
            self.assertGreater(int(report["matched_han_count"]), 750)
            self.assertLess(int(report["matched_han_count"]), 1000)

            woff2_path = out_dir / str(report["woff2_file"])
            ttf_path = out_dir / str(report["ttf_file"])
            css_path = out_dir / str(report["css_file"])
            self.assertTrue(woff2_path.is_file())
            self.assertTrue(ttf_path.is_file())
            self.assertTrue(css_path.is_file())

            # Content hash check
            actual_sha = hashlib.sha256(woff2_path.read_bytes()).hexdigest()
            self.assertEqual(actual_sha, report["woff2_sha256"])
            self.assertIn(actual_sha[:8], woff2_path.name)

            # Savings threshold adapts to master font build mode (full 2.38 MB vs CI starter/level1)
            if len(self.master_cmap) >= 6500:
                self.assertGreater(float(report["saved_vs_full_woff2_pct"]), 85.0)
            elif len(self.master_cmap) >= 3500:
                self.assertGreater(float(report["saved_vs_full_woff2_pct"]), 70.0)
            else:
                self.assertGreater(float(report["saved_vs_full_woff2_pct"]), 20.0)

            with TTFont(woff2_path) as sub_tt:
                self._assert_vertical_metrics_match_master(sub_tt, "pack_subset(home+a4)")
                sub_pairs = extract_gpos_kern_pairs(sub_tt)
                self.assertEqual(sub_pairs, self.master_kern_pairs)

                # Every visible Han character in index.html + proof/a4.html that exists
                # in master_cmap MUST exist in sub_tt!
                sub_cps = set((sub_tt.getBestCmap() or {}).keys())
                for rel in ("index.html", "proof/a4.html"):
                    vis_txt = subset_packer.extract_text_for_path(
                        ROOT / rel,
                        (ROOT / rel).read_text(encoding="utf-8"),
                    )
                    expected_cps = {
                        ord(ch) for ch in vis_txt if ord(ch) in self.master_cmap
                    }
                    self.assertTrue(
                        expected_cps.issubset(sub_cps),
                        f"Missing visible characters from {rel}",
                    )

    def test_pack_subset_edge_cases_noise_astral_and_empty(self) -> None:
        with tempfile.TemporaryDirectory(prefix="luo-test-edge-") as tmp:
            tmp_path = Path(tmp)

            # 1. HTML with <script>/<style>/<template>/comments containing decoy Han chars
            #    (including attributes nested inside <template>) that MUST NOT leak into
            #    the subset, plus astral emoji (🦌 U+1F98C), CJK Extension B (𠀀 U+20000),
            #    visible title/aria-label, and <input type="submit" value="...">!
            noisy_html = tmp_path / "noisy.html"
            noisy_html.write_text(
                """<!doctype html>
<html>
<head>
  <meta name="description" content="落文排版">
  <style>.font-test::before { content: "魑魅魍魉"; font-family: "楷体"; }</style>
  <script>const secretUnused = "饕餮鼗鼙";</script>
</head>
<body>
  <!-- 注释里的龑龒不该打包 -->
  <template><div title="貔貅" aria-label="狻猊">狴犴</div></template>
  <h1 aria-label="骨法">永和九年🦌𠀀</h1>
  <input type="submit" value="提交反馈">
  <input type="hidden" value="睚眦">
</body>
</html>
""",
                encoding="utf-8",
            )

            sub_out = tmp_path / "out-noisy"
            rep = subset_packer.pack_subset(
                font_path=MASTER_TTF,
                out_dir=sub_out,
                scan_targets=[noisy_html],
                include_punct=False,
            )
            with TTFont(sub_out / str(rep["woff2_file"])) as tt:
                packed_chars = {chr(cp) for cp in (tt.getBestCmap() or {})}

            # Visible text ("永和九年") + meta description ("落文排版") + aria-label ("骨法") + submit button ("提交反馈")
            for expected in "永和九年落文排版骨法提交反馈":
                self.assertIn(expected, packed_chars)
            # Decoys inside <style>, <script>, <template> attrs/body, hidden inputs, and comments MUST be excluded!
            for decoy in "魑魅魍魉饕餮楷体貔貅狻猊狴犴睚眦":
                if ord(decoy) in self.master_cmap:
                    self.assertNotIn(
                        decoy,
                        packed_chars,
                        f"Decoy char {decoy!r} leaked from script/style/template/comment!",
                    )
            # Non-BMP U+20000 is reported cleanly in unsupported_han_count without crashing
            self.assertEqual(rep["unsupported_han_count"], 1)

            # 2. Empty text input with --no-include-punct MUST still emit a valid loadable WOFF2
            empty_out = tmp_path / "out-empty"
            empty_rep = subset_packer.pack_subset(
                font_path=MASTER_TTF,
                out_dir=empty_out,
                inline_texts=[""],
                include_punct=False,
            )
            self.assertTrue(empty_rep["empty_input_fallback"])
            empty_woff2 = empty_out / str(empty_rep["woff2_file"])
            self.assertTrue(empty_woff2.is_file())
            with TTFont(empty_woff2) as ett:
                self._assert_vertical_metrics_match_master(ett, "empty_fallback")
                self.assertGreaterEqual(len(ett.getBestCmap() or {}), 1)

            # 3. Markdown/MDX + Astro + JSON + JS unicode escape scanning,
            #    including JSX component props, '>' inside quoted props / arrow functions,
            #    and HTML attributes inside .astro & .mdx!
            astro_file = tmp_path / "Card.astro"
            astro_file.write_text(
                '---\nconst heading = "兰亭集序";\nconst unusedVar = 123;\n---\n'
                "<style>.unused { content: '饕餮'; }</style>\n"
                '<Layout title="麒麟阁" note="甲 > 乙">\n'
                "  <Card onClick={() => console.log(1)} heading={'琉璃瓦'} label={`翡翠\\u73e0`} />\n"
                '  <img alt="琥珀光" />\n'
                "  <section>{heading}<span>清风明月</span></section>\n"
                "</Layout>\n",
                encoding="utf-8",
            )
            mdx_file = tmp_path / "Post.mdx"
            mdx_file.write_text(
                "---\ntitle: 烟雨江南\n---\n"
                '<img alt="玛瑙石" />\n'
                "看过<硅谷>与<HarmonyOS 并不想替代>的讨论\n"
                '<Callout title="醍醐灌顶" onClose={() => null}>春水碧于天</Callout>\n',
                encoding="utf-8",
            )
            js_file = tmp_path / "msg.js"
            js_file.write_text(
                'export const msg = "\\u5f52\\u53bb\\u6765\\u516e";\n',
                encoding="utf-8",
            )
            json_file = tmp_path / "data.json"
            json_file.write_text(
                '{"ignoredKey魑": "山水清音"}',
                encoding="utf-8",
            )

            mix_out = tmp_path / "out-mix"
            mix_rep = subset_packer.pack_subset(
                font_path=MASTER_TTF,
                out_dir=mix_out,
                scan_targets=[astro_file, mdx_file, js_file, json_file],
                include_punct=True,
            )
            with TTFont(mix_out / str(mix_rep["woff2_file"])) as mtt:
                m_chars = {chr(cp) for cp in (mtt.getBestCmap() or {})}
            for ch in (
                "兰亭集序清风明月归去来兮山水音"
                "麒麟阁甲乙琉璃瓦翡翠珠琥珀光"
                "烟雨江南玛瑙石醍醐灌顶春水碧于天"
                "硅谷并不想替代"
            ):
                self.assertIn(ch, m_chars, f"Expected char {ch!r} from JSX/MDX prop/text!")
            self.assertNotIn("魑", m_chars)
            self.assertNotIn("饕", m_chars)

    def test_diagnostic_subset_and_homepage_transfer_budget(self) -> None:
        """Verify 0-char bucket skipping on small subsets & <400 KiB transfer on index.html."""
        # 1. Homepage dynamic slice transfer budget (< 400 KiB)
        home_text = subset_packer.extract_text_for_path(
            ROOT / "index.html",
            (ROOT / "index.html").read_text(encoding="utf-8"),
        )
        home_cps = {ord(ch) for ch in home_text if ord(ch) in self.master_cmap}
        slices = self.manifest["slices"]
        assert isinstance(slices, list)
        touched_bytes = 0
        for item in slices:
            assert isinstance(item, dict)
            slice_cps = {int(tok[2:], 16) for tok in item["codepoints"]}
            if home_cps & slice_cps:
                touched_bytes += int(item["woff2_bytes"])
        self.assertLessEqual(
            touched_bytes / 1024.0,
            400.0,
            f"Homepage dynamic slice transfer exceeded 400 KiB: {touched_bytes / 1024.0:.1f} KiB",
        )

        # 2. Diagnostic subset font (starter/seed simulation): 0-char buckets must be skipped cleanly.
        sample_cps = sorted(list(home_cps)[:160])
        mini_ttf_bytes = web_slices.subset_font_bytes(
            MASTER_TTF.read_bytes(),
            sample_cps,
            preserve_kern=True,
            flavor=None,
        )
        with tempfile.TemporaryDirectory(prefix="luo-test-mini-") as tmp:
            tmp_dir = Path(tmp)
            mini_ttf = tmp_dir / "Luo-Mini.ttf"
            mini_ttf.write_bytes(mini_ttf_bytes)
            mini_out = tmp_dir / "slices"
            mini_manifest = web_slices.build_web_slices(
                font_path=mini_ttf,
                out_dir=mini_out,
            )
            mini_slices = mini_manifest["slices"]
            assert isinstance(mini_slices, list)
            self.assertGreaterEqual(len(mini_slices), 2)
            self.assertLess(len(mini_slices), 20)
            union_cps: set[int] = set()
            for s in mini_slices:
                assert isinstance(s, dict)
                self.assertGreater(int(s["char_count"]), 0)
                s_cps = {int(tok[2:], 16) for tok in s["codepoints"]}
                self.assertTrue(union_cps.isdisjoint(s_cps))
                union_cps |= s_cps
            self.assertEqual(union_cps, set(sample_cps))

    def test_stdlib_and_fonttools_only_imports(self) -> None:
        """Ensure none of the 3 toolkit scripts import third-party packages outside fontTools/brotli."""
        forbidden = ("numpy", "scipy", "shapely", "PIL", "cv2", "weasyprint", "harfbuzz")
        for script_name in (
            "build_web_slices.py",
            "pack_subset.py",
            "test_subset_delivery.py",
        ):
            src = (SCRIPTS_DIR / script_name).read_text(encoding="utf-8")
            for mod in forbidden:
                self.assertNotRegex(
                    src,
                    rf"^\s*(?:import|from)\s+{re.escape(mod)}\b",
                    f"{script_name} must not import {mod}",
                )


if __name__ == "__main__":
    # Ensure deterministic execution regardless of caller CWD
    os.chdir(ROOT)
    unittest.main(verbosity=2)
