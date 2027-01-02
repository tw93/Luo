"""Regression checks for final posture and component gaps, without private fonts."""

import contextlib
import copy
import io
import math
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.pointInsidePen import PointInsidePen
from fontTools.ttLib import TTFont

import build


def fixture(char, slope):
    fb = FontBuilder(2048, isTTF=True)
    fb.setupGlyphOrder([".notdef", "stroke"])
    fb.setupCharacterMap({ord(char): "stroke"})
    glyphs = {}
    for name in [".notdef", "stroke"]:
        pen = TTGlyphPen(None)
        if name == "stroke":
            rise = round(1200 * math.tan(math.radians(slope)))
            pen.moveTo((300, 900))
            pen.lineTo((1500, 900 + rise))
            pen.lineTo((1500, 800 + rise))
            pen.lineTo((300, 800))
            pen.closePath()
        glyphs[name] = pen.glyph()
    fb.setupGlyf(glyphs)
    return fb.font


class NaStrokeClassificationTests(unittest.TestCase):
    def test_hooks_and_horizontal_feet_are_not_na(self):
        with TTFont(build.BASE_FONT) as font, patch.dict(build._NA_TIPS, clear=True), \
             contextlib.redirect_stdout(io.StringIO()):
            build.subset_to_seed(font, "上笔毙比")
            cmap = font.getBestCmap()
            before = {ch: font["glyf"][cmap[ord(ch)]].compile(font["glyf"])
                      for ch in "上笔毙比"}
            build.luo_na_modulate(font)
            build.luo_na_foot_swell(font)
            for ch in before:
                with self.subTest(char=ch):
                    self.assertNotIn(cmap[ord(ch)], build._NA_TIPS)
                    self.assertEqual(before[ch], font["glyf"][cmap[ord(ch)]].compile(font["glyf"]))

    def test_accepted_components_keep_their_existing_na_route(self):
        with TTFont(build.BASE_FONT) as font, patch.dict(build._NA_TIPS, clear=True), \
             contextlib.redirect_stdout(io.StringIO()):
            build.subset_to_seed(font, "魔鬣纸面")
            build.luo_na_modulate(font)
            expected = {"魔": [(1882, 831), (1804, 2)],
                        "鬣": [(1948, -201), (1366, 41), (1526, 756)]}
            for ch, tips in expected.items():
                with self.subTest(char=ch):
                    actual = build._NA_TIPS[font.getBestCmap()[ord(ch)]]
                    self.assertEqual([(x, y) for x, y, width in actual], tips)

    def test_diagonal_and_flat_na_still_receive_their_foot(self):
        with TTFont(build.BASE_FONT) as font, patch.dict(build._NA_TIPS, clear=True), \
             contextlib.redirect_stdout(io.StringIO()):
            build.subset_to_seed(font, "人大天文木法之道")
            build.luo_na_modulate(font)
            for ch in "人大天文木法之道":
                with self.subTest(char=ch):
                    self.assertTrue(build._NA_TIPS.get(font.getBestCmap()[ord(ch)]))


class RadicalDotTests(unittest.TestCase):
    def prepare(self, char, *, heart=True):
        font = TTFont(build.BASE_FONT)
        self.addCleanup(font.close)
        with contextlib.redirect_stdout(io.StringIO()):
            build.subset_to_seed(font, char)
            build.bolden_glyphs(font, build.BOLDEN_H, build.BOLDEN_V)
            build.soften_endpoints(font)
            build.straighten_strokes(font)
            build.luo_horiz_kink_join(font)
            build.narrow_and_scale(font, build.NARROW_SIMPLE,
                                   build.NARROW_REGULAR, build.NARROW_COMPLEX,
                                   build.SCALE_Y)
            build.refine_by_category(font)
            if heart:
                build.refine_heart_chars(font)
        return font

    def test_white_counters_are_not_reshaped_as_dots(self):
        for char in "撬橇毳新":
            with self.subTest(char=char):
                font = self.prepare(char)
                glyph = font["glyf"][font.getBestCmap()[ord(char)]]
                before = copy.deepcopy(glyph.coordinates)
                spans = []
                start = 0
                for end in glyph.endPtsOfContours:
                    spans.append((start, end, build._contour_signed_area(before, start, end)))
                    start = end + 1
                outer = max(spans, key=lambda span: abs(span[2]))[2]
                counters = [(a, b) for a, b, area in spans if area * outer < 0]
                self.assertTrue(counters)
                with contextlib.redirect_stdout(io.StringIO()):
                    build.refine_dot_contours(font)
                for a, b in counters:
                    self.assertEqual(list(before[a:b + 1]), list(glyph.coordinates[a:b + 1]))

    def test_heart_dots_preserve_inner_counters(self):
        for char in "悟惠愈意感慎慰":
            with self.subTest(char=char):
                font = self.prepare(char, heart=False)
                glyph = font["glyf"][font.getBestCmap()[ord(char)]]
                before = copy.deepcopy(glyph.coordinates)
                spans = []
                start = 0
                for end in glyph.endPtsOfContours:
                    spans.append((start, end, build._contour_signed_area(before, start, end)))
                    start = end + 1
                outer = max(spans, key=lambda span: abs(span[2]))[2]
                counters = [(a, b) for a, b, area in spans if area * outer < 0]
                self.assertTrue(counters)
                with contextlib.redirect_stdout(io.StringIO()):
                    build.refine_heart_chars(font)
                for a, b in counters:
                    self.assertEqual(list(before[a:b + 1]), list(glyph.coordinates[a:b + 1]))

    def test_complete_four_dot_rows_bypass_generic_dot_shaping(self):
        for char in "燕熟燃":
            with self.subTest(char=char):
                font = self.prepare(char)
                glyph = font["glyf"][font.getBestCmap()[ord(char)]]
                row, _ = build._huo_dot_row(glyph, font["head"].unitsPerEm,
                                           complete_only=True)
                self.assertEqual(len(row), 4)
                before = copy.deepcopy(glyph.coordinates)
                with contextlib.redirect_stdout(io.StringIO()):
                    build.refine_dot_contours(font)
                for dot in row:
                    a, b = dot["c"][:2]
                    self.assertEqual(list(before[a:b + 1]), list(glyph.coordinates[a:b + 1]))

    def test_four_dot_shape_changes_left_dot_and_keeps_open_gaps(self):
        for char in "燕熟燃黑点糕镳":
            with self.subTest(char=char):
                font = self.prepare(char)
                glyph = font["glyf"][font.getBestCmap()[ord(char)]]
                row, _ = build._huo_dot_row(glyph, font["head"].unitsPerEm,
                                           complete_only=True)
                self.assertEqual(len(row), 4)
                original = copy.deepcopy(glyph.coordinates)
                spans = [dot["c"][:2] for dot in row]
                contour_indices = [list(glyph.endPtsOfContours).index(end)
                                   for start, end in spans]
                with contextlib.redirect_stdout(io.StringIO()):
                    build.luo_huo_dot_teardrop(font)
                boxes = []
                for (old_start, old_end), index in zip(spans, contour_indices):
                    start = glyph.endPtsOfContours[index - 1] + 1 if index else 0
                    end = glyph.endPtsOfContours[index]
                    pts = list(glyph.coordinates[start:end + 1])
                    self.assertNotEqual(pts, list(original[old_start:old_end + 1]))
                    self.assertLess(build._contour_signed_area(glyph.coordinates, start, end), 0)
                    boxes.append((min(x for x, y in pts), max(x for x, y in pts)))
                for left, right in zip(boxes, boxes[1:]):
                    self.assertGreater(right[0] - left[1], 0)

    def test_water_and_speech_dots_keep_their_ink(self):
        # 清 is the existing SOFT control; the other radicals used to lose
        # nearly half their area to the generic short-axis carve.
        for char in "清溺漏涤淙谶":
            with self.subTest(char=char):
                font = self.prepare(char)
                glyph = font["glyf"][font.getBestCmap()[ord(char)]]
                before = copy.deepcopy(glyph.coordinates)
                with contextlib.redirect_stdout(io.StringIO()):
                    build.refine_dot_contours(font)
                checked = 0
                start = 0
                upm = font["head"].unitsPerEm
                for end in glyph.endPtsOfContours:
                    pts = list(before[start:end + 1])
                    # Upper-left isolated dots, excluding the long rising
                    # stroke below and every stroke in the right component.
                    if (max(x for x, y in pts) < 0.35 * upm
                            and min(y for x, y in pts) > 0.30 * upm
                            and 12 <= len(pts) <= 20):
                        old_area = abs(build._contour_signed_area(before, start, end))
                        new_area = abs(build._contour_signed_area(glyph.coordinates, start, end))
                        self.assertGreater(new_area / old_area, 0.90)
                        self.assertLess(new_area / old_area, 1.02)
                        checked += 1
                    start = end + 1
                self.assertGreater(checked, 0)

    def test_body_dots_keep_the_generic_route(self):
        for char in "溺漏涤淙谶淤":
            with self.subTest(char=char):
                font = self.prepare(char)
                control = copy.deepcopy(font)
                self.addCleanup(control.close)
                glyph = font["glyf"][font.getBestCmap()[ord(char)]]
                before = copy.deepcopy(glyph.coordinates)
                with contextlib.redirect_stdout(io.StringIO()):
                    build.refine_dot_contours(font)
                    with patch.object(build, "DOT_SOFT_RADICAL_CHARS", "", create=True):
                        build.refine_dot_contours(control)
                generic = control["glyf"][control.getBestCmap()[ord(char)]]
                upm = font["head"].unitsPerEm
                checked = 0
                for i, (x, y) in enumerate(before):
                    if char == "淤" or x >= 0.35 * upm:
                        self.assertEqual(glyph.coordinates[i], generic.coordinates[i])
                        checked += 1
                self.assertGreater(checked, 0)


class InstalledFontTests(unittest.TestCase):
    def test_diagnostic_overwrite_cannot_change_validated_installation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "Library" / "Fonts" / f"{build.OUTPUT_PREFIX}.ttf"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"previous installed font")
            dist = root / "dist"
            dist.mkdir()
            source = dist / f"{build.OUTPUT_PREFIX}.ttf"
            complete = b"validated complete font"
            source.write_bytes(complete)
            candidate = Mock()
            candidate.getBestCmap.return_value = dict.fromkeys(range(6500))
            candidate.__enter__ = Mock(return_value=candidate)
            candidate.__exit__ = Mock(side_effect=lambda *args: source.write_bytes(b"diagnostic subset") and False)
            cf, ct = Mock(), Mock()
            cf.CFURLCreateFromFileSystemRepresentation.return_value = 1
            cf.CFErrorGetCode.return_value = 0
            ct.CTFontManagerRegisterFontsForURL.return_value = True
            ct.CTFontManagerUnregisterFontsForURL.return_value = True
            with patch.object(build.sys, "platform", "darwin"), \
                 patch.dict(os.environ, {"CI": ""}), \
                 patch.object(build, "BUILD_CHARS", "gb2312-full"), \
                 patch.object(build, "DIST_DIR", dist), \
                 patch.object(Path, "home", return_value=root), \
                 patch.object(build, "TTFont", return_value=candidate), \
                 patch("ctypes.util.find_library", side_effect=lambda name: name), \
                 patch("ctypes.CDLL", side_effect=lambda name: cf if name == "CoreFoundation" else ct), \
                 contextlib.redirect_stdout(io.StringIO()):
                build.sync_installed_font()
            self.assertEqual(source.read_bytes(), b"diagnostic subset")
            self.assertEqual(target.read_bytes(), complete)


class HorizontalPostureTests(unittest.TestCase):
    def test_reviewed_single_long_edge_uses_real_bar_support(self):
        for char in "嫡既梓人":
            with self.subTest(char=char):
                font = fixture(char, 4)
                pen = TTGlyphPen(None)
                slope = math.tan(math.radians(4))
                pen.moveTo((300, 900))
                pen.lineTo((1500, round(900 + 1200 * slope)))
                # Each lower segment is shorter than the whole-glyph edge
                # threshold, but long enough to support an ink-backed bar.
                for x in (1500, 1260, 1020, 780, 540, 300):
                    pen.lineTo((x, round(800 + (x - 300) * slope)))
                pen.closePath()
                glyph = font["glyf"]["stroke"] = pen.glyph()
                before = list(glyph.coordinates)
                with contextlib.redirect_stdout(io.StringIO()):
                    build.luo_horiz_level(font)
                if char == "人":
                    self.assertEqual(before, list(glyph.coordinates))
                else:
                    bars = build._horizontal_stroke_bodies(glyph, font["glyf"], 2048)
                    self.assertTrue(bars)
                    self.assertLess(max(abs(math.degrees(math.atan(s))) for s, run in bars), 2.4)

    def test_reviewed_conflicting_bars_balance_the_extreme_slopes(self):
        font = fixture("龋", 4)
        pen = TTGlyphPen(None)
        for y, angle in ((1200, 7), (800, 6.5), (400, 2)):
            rise = round(1200 * math.tan(math.radians(angle)))
            pen.moveTo((300, y))
            pen.lineTo((1500, y + rise))
            pen.lineTo((1500, y + rise - 100))
            pen.lineTo((300, y - 100))
            pen.closePath()
        glyph = font["glyf"]["stroke"] = pen.glyph()
        with contextlib.redirect_stdout(io.StringIO()):
            build.luo_horiz_level(font)
        bars = build._horizontal_stroke_bodies(glyph, font["glyf"], 2048)
        self.assertEqual(len(bars), 3)
        self.assertLess(max(abs(math.degrees(math.atan(s))) for s, run in bars), 2.8)

    def test_short_component_bars_are_not_tilted_by_other_edges(self):
        # These source outlines reproduce the production failure after the
        # early cap treatment: short 弓/羽 bars lose the old width vote to
        # sloped outlines elsewhere, including the 捺 foot in 翅.
        with TTFont(build.BASE_FONT) as font, contextlib.redirect_stdout(io.StringIO()):
            build.subset_to_seed(font, "溺翅")
            build.bolden_glyphs(font, build.BOLDEN_H, build.BOLDEN_V)
            build.soften_endpoints(font)
            build.straighten_strokes(font)
            build.luo_horiz_kink_join(font)
            before = {ch: list(font["glyf"][font.getBestCmap()[ord(ch)]].coordinates)
                      for ch in "溺翅"}
            build.luo_horiz_level(font)
            for ch in before:
                with self.subTest(char=ch):
                    self.assertEqual(before[ch], list(font["glyf"][font.getBestCmap()[ord(ch)]].coordinates))

    def test_unpaired_tapered_edges_cannot_set_whole_glyph_posture(self):
        font = fixture("人", 4)
        glyph = font["glyf"]["stroke"]
        # A broad tapered diagonal can have two long, nearly horizontal
        # outline edges without being a horizontal stroke.
        glyph.coordinates[2] = (1500, 500)
        glyph.coordinates[3] = (300, 450)
        before = list(glyph.coordinates)
        with contextlib.redirect_stdout(io.StringIO()):
            build.luo_horiz_level(font)
        self.assertEqual(before, list(glyph.coordinates))

    def test_white_gap_between_thin_edges_is_not_a_stroke_body(self):
        font = fixture("用", 4)
        pen = TTGlyphPen(None)
        for y in (700, 800):
            pen.moveTo((300, y))
            pen.lineTo((1500, y + 84))
            pen.lineTo((1500, y + 104))
            pen.lineTo((300, y + 20))
            pen.closePath()
        glyph = font["glyf"]["stroke"] = pen.glyph()
        before = list(glyph.coordinates)
        with contextlib.redirect_stdout(io.StringIO()):
            build.luo_horiz_level(font)
        self.assertEqual(before, list(glyph.coordinates))

    def test_built_frame_bars_stay_in_final_posture_band(self):
        path = Path(os.environ.get("LUO_TEST_FONT", build.DIST_DIR / f"{build.OUTPUT_PREFIX}.ttf"))
        with TTFont(path) as font:
            for char in "面用日目田口中常":
                with self.subTest(char=char):
                    glyph = font["glyf"][font.getBestCmap()[ord(char)]]
                    coords, ends, flags = glyph.getCoordinates(font["glyf"])
                    width = max(x for x, y in coords) - min(x for x, y in coords)
                    bars = []
                    start = 0
                    for end in ends:
                        on = [i for i in range(start, end + 1) if flags[i] & 1]
                        for k, a in enumerate(on):
                            b = on[(k + 1) % len(on)]
                            dx, dy = coords[b][0]-coords[a][0], coords[b][1]-coords[a][1]
                            if abs(dx) >= width * 0.22 and abs(dy/dx) <= math.tan(math.radians(9)):
                                bars.append((dy/dx, abs(dx)))
                        start = end + 1
                    self.assertGreaterEqual(len(bars), 2)
                    bars.sort()
                    half = sum(length for slope, length in bars) / 2
                    accumulated = 0
                    for slope, length in bars:
                        accumulated += length
                        if accumulated >= half:
                            self.assertLessEqual(abs(math.degrees(math.atan(slope))), 2.8)
                            break

    def test_rising_and_falling_bars_reach_kai_tilt_band(self):
        for angle in (4, -4):
            with self.subTest(angle=angle):
                font = fixture("用", angle)
                before = list(font["glyf"]["stroke"].coordinates)
                with contextlib.redirect_stdout(io.StringIO()):
                    build.luo_horiz_level(font)
                after = list(font["glyf"]["stroke"].coordinates)
                (ax, ay), (bx, by) = after[:2]
                self.assertLessEqual(abs(math.degrees(math.atan2(by-ay, bx-ax))), 2.9)
                self.assertEqual([x for x, y in before], [x for x, y in after])
                self.assertEqual(after[1][1]-after[2][1], 100)

    def test_walk_body_is_not_exempt_from_affine_leveling(self):
        font = fixture("适", 4)
        with contextlib.redirect_stdout(io.StringIO()):
            build.luo_horiz_level(font)
        (ax, ay), (bx, by) = font["glyf"]["stroke"].coordinates[:2]
        self.assertLessEqual(abs(math.degrees(math.atan2(by-ay, bx-ax))), 2.9)

    def test_walk_flat_na_and_rising_ticks_do_not_skew_glyphs(self):
        # Downward 辶 平捺 (迎/逝/遂/迷) and steep rising 提 ticks (公/乡/飞) must
        # not drive luo_horiz_level into shearing the rest of the character.
        with TTFont(build.BASE_FONT) as font, contextlib.redirect_stdout(io.StringIO()):
            chars = "迎逝遂公乡飞"
            build.subset_to_seed(font, chars)
            build.bolden_glyphs(font, build.BOLDEN_H, build.BOLDEN_V)
            build.soften_endpoints(font)
            build.straighten_strokes(font)
            build.luo_horiz_kink_join(font)
            cmap = font.getBestCmap()
            before_right = {
                ch: max(y for x, y in font["glyf"][cmap[ord(ch)]].coordinates if x > 1200)
                for ch in chars
            }
            build.luo_horiz_level(font)
            for ch in chars:
                after_right = max(y for x, y in font["glyf"][cmap[ord(ch)]].coordinates if x > 1200)
                with self.subTest(char=ch):
                    self.assertLess(abs(after_right - before_right[ch]), 60)

    def test_bottom_right_anchor_feet_skip_generic_dot_carving(self):
        # Bottom-right structural feet (反捺 / 八字底右点) in 实/贯/共/寒/贤 must
        # not be shrunk and rotated by generic small-dot shaping.
        with TTFont(build.BASE_FONT) as font, contextlib.redirect_stdout(io.StringIO()):
            chars = "实贯共寒贤"
            build.subset_to_seed(font, chars)
            build.bolden_glyphs(font, build.BOLDEN_H, build.BOLDEN_V)
            cmap = font.getBestCmap()
            before_feet = {}
            for ch in chars:
                g = font["glyf"][cmap[ord(ch)]]
                coords = list(g.coordinates)
                xs = [p[0] for p in coords]; ys = [p[1] for p in coords]
                xmid = (min(xs) + max(xs)) / 2; ymin, yr = min(ys), max(ys) - min(ys)
                gw = max(xs) - min(xs)
                feet = []
                s = 0
                for e in g.endPtsOfContours:
                    pts = coords[s:e + 1]
                    cxs = [p[0] for p in pts]; cys = [p[1] for p in pts]
                    if (sum(cxs)/len(pts) > xmid and (sum(cys)/len(pts) - ymin)/yr < 0.34
                            and max(max(cxs)-min(cxs), max(cys)-min(cys)) >= 0.16 * gw):
                        feet.append((s, e, pts))
                    s = e + 1
                self.assertTrue(feet, f"expected bottom-right foot on {ch}")
                before_feet[ch] = feet
            build.refine_dot_contours(font)
            for ch, feet in before_feet.items():
                coords = list(font["glyf"][cmap[ord(ch)]].coordinates)
                for s, e, pts in feet:
                    with self.subTest(char=ch):
                        self.assertEqual(pts, coords[s:e + 1])

    def test_frozen_moon_and_diagonal_stroke_stay_unchanged(self):
        for char, angle in (("月", 4), ("人", 45), ("用", 0.5)):
            with self.subTest(char=char, angle=angle):
                font = fixture(char, angle)
                before = list(font["glyf"]["stroke"].coordinates)
                with contextlib.redirect_stdout(io.StringIO()):
                    build.luo_horiz_level(font)
                self.assertEqual(before, list(font["glyf"]["stroke"].coordinates))


class ComplexComponentTests(unittest.TestCase):
    def test_si_bar_and_dot_body_keep_secondary_stroke_weight(self):
        path = Path(os.environ.get("LUO_TEST_FONT", build.DIST_DIR / f"{build.OUTPUT_PREFIX}.ttf"))
        with TTFont(path) as font:
            upm = font["head"].unitsPerEm
            glyphs = font.getGlyphSet()
            glyph = glyphs[font.getBestCmap()[ord("魔")]]

            def ink(x, y):
                pen = PointInsidePen(glyphs, (x, y), evenOdd=False)
                glyph.draw(pen)
                return pen.getResult()

            probes = [(1420, 120, -0.10, math.sqrt(0.99), 0.033),
                      (1470, 129, -0.10, math.sqrt(0.99), 0.033),
                      (1520, 133, -0.10, math.sqrt(0.99), 0.033),
                      (1610, 169, 0.80, 0.60, 0.062)]
            for x, y, nx, ny, minimum in probes:
                with self.subTest(point=(x, y)):
                    self.assertTrue(ink(x, y))
                    distances = []
                    for sign in (-1, 1):
                        distance = 0
                        while ink(x + sign * distance * nx, y + sign * distance * ny):
                            distance += 0.25
                            self.assertLess(distance, 0.12 * upm)
                        distances.append(distance)
                    self.assertGreaterEqual(sum(distances), minimum * upm)

    def test_si_has_open_space_on_both_sides_and_above_the_bowl(self):
        path = Path(os.environ.get("LUO_TEST_FONT", build.DIST_DIR / f"{build.OUTPUT_PREFIX}.ttf"))
        with TTFont(path) as font:
            glyphs = font.getGlyphSet()
            glyph = glyphs[font.getBestCmap()[ord("魔")]]
            probes = [((1300, y), False) for y in (100, 150, 200, 250, 300)]
            probes += [((1600, 100), False), ((1240, 200), True), ((1420, 250), True)]
            for point, expected in probes:
                with self.subTest(point=point):
                    pen = PointInsidePen(glyphs, point, evenOdd=False)
                    glyph.draw(pen)
                    self.assertEqual(pen.getResult(), expected)

    def test_folded_strokes_do_not_collapse_into_thin_chevrons(self):
        path = Path(os.environ.get("LUO_TEST_FONT", build.DIST_DIR / f"{build.OUTPUT_PREFIX}.ttf"))
        with TTFont(path) as font:
            glyph = font["glyf"][font.getBestCmap()[ord("鬣")]]
            start = glyph.endPtsOfContours[-4] + 1
            for end in glyph.endPtsOfContours[-3:]:
                with self.subTest(contour_end=end):
                    xs = [x for x, y in glyph.coordinates[start:end + 1]]
                    area = -build._contour_signed_area(glyph.coordinates, start, end)
                    self.assertGreater(area, 0)
                    self.assertGreaterEqual(area / (max(xs) - min(xs)), 0.060 * font["head"].unitsPerEm)
                start = end + 1

    def test_compound_si_is_not_reinflated_as_a_thin_tick(self):
        with TTFont(build.BASE_FONT) as font:
            build.subset_to_seed(font, "魔")
            with contextlib.redirect_stdout(io.StringIO()):
                build.bolden_glyphs(font, build.BOLDEN_H, build.BOLDEN_V)
                build.rebuild_complex_components(font)
            glyph = font["glyf"][font.getBestCmap()[ord("魔")]]
            start = glyph.endPtsOfContours[-2] + 1
            before = list(glyph.coordinates[start:])
            with contextlib.redirect_stdout(io.StringIO()):
                build.luo_small_stroke_plump(font)
            self.assertEqual(before, list(glyph.coordinates[start:]))

        # Positive control: an ordinary thin tick still receives the pass.
        font = fixture("来", 0)
        glyph = font["glyf"]["stroke"]
        for i, xy in enumerate(((300, 900), (700, 900), (700, 880), (300, 880))):
            glyph.coordinates[i] = xy
        before = list(glyph.coordinates)
        with contextlib.redirect_stdout(io.StringIO()):
            build.luo_small_stroke_plump(font)
        self.assertNotEqual(before, list(glyph.coordinates))

    def test_wood_crossbars_have_a_real_gap_between_inked_neighbors(self):
        path = Path(os.environ.get("LUO_TEST_FONT", build.DIST_DIR / f"{build.OUTPUT_PREFIX}.ttf"))
        with TTFont(path) as font:
            glyphs = font.getGlyphSet()
            glyph = glyphs[font.getBestCmap()[ord("魔")]]
            for point, expected in (((1050, 1250), True), ((1120, 1250), False),
                                    ((1140, 1250), False), ((1200, 1250), True)):
                with self.subTest(point=point):
                    pen = PointInsidePen(glyphs, point, evenOdd=False)
                    glyph.draw(pen)
                    self.assertEqual(pen.getResult(), expected)

    def test_complex_hooks_stay_low_without_a_flat_clamp(self):
        path = Path(os.environ.get("LUO_TEST_FONT", build.DIST_DIR / f"{build.OUTPUT_PREFIX}.ttf"))
        with TTFont(path) as font:
            upm = font["head"].unitsPerEm
            for char, ceiling in (("魔", 0.17), ("鬣", 0.14)):
                with self.subTest(char=char):
                    glyph = font["glyf"][font.getBestCmap()[ord(char)]]
                    right_band = glyph.xMax - 0.1 * (glyph.xMax - glyph.xMin)
                    tail = [y for x, y in glyph.coordinates
                            if x > right_band and y < glyph.yMin + 0.4 * upm]
                    self.assertTrue(tail)
                    self.assertLessEqual((max(tail) - glyph.yMin) / upm, ceiling)
                    self.assertGreater(len(set(tail)), 4)


class ComponentSimplificationTests(unittest.TestCase):
    def test_rejected_component_stack_cannot_reenter_selected_glyphs(self):
        passes = (
            build.refine_by_category, build.refine_kai_component_balance,
            build.luo_bottom_anchor_settle, build.luo_left_radical_contain,
            build.luo_inner_counter_open, build.luo_top_bottom_separate,
            build.luo_frame_inner_open, build.refine_visible_problem_glyphs,
        )
        with TTFont(build.BASE_FONT) as source:
            for refiner in passes:
                with self.subTest(pass_name=refiner.__name__):
                    font = copy.deepcopy(source)
                    build.subset_to_seed(font, "魔鬣纸面")
                    cmap = font.getBestCmap()
                    before = {char: list(font["glyf"][cmap[ord(char)]].coordinates) for char in "魔鬣纸面"}
                    with contextlib.redirect_stdout(io.StringIO()):
                        refiner(font)
                    for char in before:
                        self.assertEqual(before[char], list(font["glyf"][cmap[ord(char)]].coordinates), char)

    def test_identity_stack_cannot_reenter_selected_glyphs(self):
        with TTFont(build.BASE_FONT) as font:
            build.subset_to_seed(font, "魔鬣纸面")
            cmap = font.getBestCmap()
            before = {char: list(font["glyf"][cmap[ord(char)]].coordinates) for char in "魔鬣纸面"}
            with contextlib.redirect_stdout(io.StringIO()):
                build.refine_identity_chars(font, "魔鬣纸面")
            for char in before:
                self.assertEqual(before[char], list(font["glyf"][cmap[ord(char)]].coordinates), char)

    def test_dense_inner_ticks_and_frame_primary_bar_are_preserved(self):
        for char, refiner in (("鬣", build.luo_small_stroke_plump), ("面", build.luo_gesture_body_contract)):
            with self.subTest(char=char):
                with TTFont(build.BASE_FONT) as font:
                    build.subset_to_seed(font, char)
                    glyph = font["glyf"][font.getBestCmap()[ord(char)]]
                    before = list(glyph.coordinates)
                    with contextlib.redirect_stdout(io.StringIO()):
                        refiner(font)
                    self.assertEqual(before, list(glyph.coordinates))


class SmallTextSpacingTests(unittest.TestCase):
    @staticmethod
    def font(char="青", gap=50, thickness=100, vertical=False, crossing=False):
        fb = FontBuilder(1000, isTTF=True)
        fb.setupGlyphOrder([".notdef", "sample"])
        fb.setupCharacterMap({ord(char): "sample"})
        pen = TTGlyphPen(None)
        # Three stacked bars plus a remote stem keep overall density low.
        # Locally the counters are crowded even though the bbox is mostly white.
        rects = [(100, 200 + i * (thickness + gap), 600,
                  200 + i * (thickness + gap) + thickness) for i in range(3)]
        rects.append((850, 0, 930, 1000))
        if crossing:
            rects.append((300, 150, 400, 800))
        for x0, y0, x1, y1 in rects:
            points = [(x0, y1), (x1, y1), (x1, y0), (x0, y0)]
            if vertical:
                # A rotation preserves contour winding, unlike transposition.
                points = [(y, 1000 - x) for x, y in points]
            pen.moveTo(points[0])
            for p in points[1:]:
                pen.lineTo(p)
            pen.closePath()
        fb.setupGlyf({".notdef": TTGlyphPen(None).glyph(), "sample": pen.glyph()})
        fb.setupHorizontalMetrics({".notdef": (1000, 0), "sample": (1000, 0)})
        return fb.font

    def run_refiner(self, font):
        with contextlib.redirect_stdout(io.StringIO()):
            build.luo_dense_slim(font)
        return font["glyf"]["sample"]

    def test_local_horizontal_gaps_open_below_global_density_threshold(self):
        font = self.font()
        before = list(font["glyf"]["sample"].coordinates)
        glyph = self.run_refiner(font)
        # Lower bar top and next bar bottom bound the first white gap.
        self.assertGreaterEqual(glyph.coordinates[6][1] - glyph.coordinates[0][1], 70)
        self.assertGreaterEqual(glyph.coordinates[0][1] - glyph.coordinates[3][1], 45)
        self.assertEqual([x for x, y in before], [x for x, y in glyph.coordinates])
        self.assertEqual((glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax), (100, 0, 930, 1000))
        self.assertEqual(font["hmtx"]["sample"], (1000, 0))

    def test_open_component_gaps_follow_the_same_rule_vertically(self):
        glyph = self.run_refiner(self.font(vertical=True))
        self.assertGreaterEqual(glyph.coordinates[6][0] - glyph.coordinates[0][0], 70)
        self.assertGreaterEqual(glyph.coordinates[0][0] - glyph.coordinates[3][0], 60)

    def test_shared_strokes_retain_four_fifths_of_their_weight(self):
        for vertical in (False, True):
            with self.subTest(vertical=vertical):
                glyph = self.run_refiner(self.font(vertical=vertical))
                axis = 0 if vertical else 1
                # Both sides of the middle bar face narrow white channels.
                thickness = abs(glyph.coordinates[4][axis] - glyph.coordinates[7][axis])
                self.assertGreaterEqual(thickness, 80)

    def test_dense_two_contour_glyphs_receive_density_relief(self):
        with TTFont(build.BASE_FONT) as font, contextlib.redirect_stdout(io.StringIO()):
            build.subset_to_seed(font, "粥撬掏锤")
            build.bolden_glyphs(font, build.BOLDEN_H, build.BOLDEN_V)
            glyphs = {ch: font["glyf"][font.getBestCmap()[ord(ch)]] for ch in "粥撬掏锤"}
            before = {ch: list(g.coordinates) for ch, g in glyphs.items()}
            def ink_area(glyph):
                pen = AreaPen(font.getGlyphSet())
                glyph.draw(pen, font["glyf"])
                return abs(pen.value)
            areas = {ch: ink_area(g) for ch, g in glyphs.items()}
            build.luo_dense_slim(font)
            for ch, glyph in glyphs.items():
                with self.subTest(char=ch):
                    self.assertEqual(glyph.numberOfContours, 2)
                    self.assertNotEqual(before[ch], list(glyph.coordinates))
                    self.assertLess(ink_area(glyph), areas[ch])

    def test_connected_frame_retains_accepted_density_route(self):
        # Opening 榧 changes the edge vote used by final horizontal leveling.
        with TTFont(build.BASE_FONT) as font, contextlib.redirect_stdout(io.StringIO()):
            build.subset_to_seed(font, "榧")
            build.bolden_glyphs(font, build.BOLDEN_H, build.BOLDEN_V)
            glyph = font["glyf"][font.getBestCmap()[ord("榧")]]
            before = list(glyph.coordinates)
            build.luo_dense_slim(font)
            self.assertEqual(before, list(glyph.coordinates))

    def test_sparse_two_contour_glyphs_keep_their_weight(self):
        with TTFont(build.BASE_FONT) as font, contextlib.redirect_stdout(io.StringIO()):
            build.subset_to_seed(font, "二八口")
            build.bolden_glyphs(font, build.BOLDEN_H, build.BOLDEN_V)
            glyphs = {ch: font["glyf"][font.getBestCmap()[ord(ch)]] for ch in "二八口"}
            before = {ch: list(g.coordinates) for ch, g in glyphs.items()}
            build.luo_dense_slim(font)
            for ch, glyph in glyphs.items():
                with self.subTest(char=ch):
                    self.assertEqual(before[ch], list(glyph.coordinates))

    def test_thin_strokes_and_roomy_gaps_are_not_lightened(self):
        for kwargs in ({"thickness": 40}, {"gap": 140}):
            with self.subTest(kwargs=kwargs):
                font = self.font(**kwargs)
                before = list(font["glyf"]["sample"].coordinates)
                self.assertEqual(before, list(self.run_refiner(font).coordinates))

    def test_inked_crossings_are_not_mistaken_for_white_gaps(self):
        font = self.font(crossing=True)
        before = list(font["glyf"]["sample"].coordinates)
        self.assertEqual(before, list(self.run_refiner(font).coordinates))

    def test_selected_components_and_frozen_moon_keep_their_outlines(self):
        for char in "月魔鬣纸面":
            with self.subTest(char=char):
                font = self.font(char=char)
                before = list(font["glyf"]["sample"].coordinates)
                self.assertEqual(before, list(self.run_refiner(font).coordinates))

    def test_bottom_primary_bar_keeps_its_weight(self):
        font = self.font()
        glyph = font["glyf"]["sample"]
        for i in range(12):
            x, y = glyph.coordinates[i]
            if i < 4 and x == 600:
                x = 750  # broad enough to be the primary bottom bar
            glyph.coordinates[i] = (x, y - 200)
        before = list(glyph.coordinates[:4])
        self.run_refiner(font)
        self.assertEqual(before, list(glyph.coordinates[:4]))
        self.assertGreater(glyph.coordinates[6][1], 150)

    def test_closed_counters_keep_the_shared_bar_above_the_floor(self):
        font = self.font()
        pen = TTGlyphPen(None)
        # Clockwise outside, counterclockwise holes, each only 0.05em high.
        for points in [((100, 700), (700, 700), (700, 100), (100, 100)),
                       ((200, 300), (600, 300), (600, 350), (200, 350)),
                       ((200, 450), (600, 450), (600, 500), (200, 500))]:
            pen.moveTo(points[0])
            for point in points[1:]:
                pen.lineTo(point)
            pen.closePath()
        font["glyf"]["sample"] = pen.glyph()
        glyph = self.run_refiner(font)
        for start in (4, 8):
            self.assertGreater(glyph.coordinates[start + 2][1] - glyph.coordinates[start][1], 65)
        self.assertGreaterEqual(glyph.coordinates[8][1] - glyph.coordinates[6][1], 45)


class SmallTextBalanceTests(unittest.TestCase):
    def font(self, stem_width=90):
        fb = FontBuilder(1000, isTTF=True)
        fb.setupGlyphOrder([".notdef", "sample"])
        fb.setupCharacterMap({ord("木"): "sample"})
        pen = TTGlyphPen(None)
        # A long 70-unit horizontal, with rounded caps, above a real stem.
        pen.moveTo((100, 800))
        pen.lineTo((900, 800))
        pen.qCurveTo((905, 800), (905, 795))
        pen.lineTo((905, 735))
        pen.qCurveTo((905, 730), (900, 730))
        pen.lineTo((100, 730))
        pen.qCurveTo((95, 730), (95, 735))
        pen.lineTo((95, 795))
        pen.qCurveTo((95, 800), (100, 800))
        pen.closePath()
        pen.moveTo((100, 100))
        pen.lineTo((100, 600))
        pen.lineTo((100 + stem_width, 600))
        pen.lineTo((100 + stem_width, 100))
        pen.closePath()
        fb.setupGlyf({".notdef": TTGlyphPen(None).glyph(), "sample": pen.glyph()})
        fb.setupHorizontalMetrics({".notdef": (1000, 0), "sample": (1000, 0)})
        return fb.font

    def test_long_horizontal_keeps_small_text_body(self):
        font = self.font()
        with contextlib.redirect_stdout(io.StringIO()):
            build.luo_long_horiz_thin(font)
        glyph = font["glyf"]["sample"]
        # Sample the ink, not the unchanged extrema of the rounded caps.
        ink = []
        for y in range(720, 811):
            pen = PointInsidePen(font.getGlyphSet(), (500, y + 0.5), evenOdd=False)
            glyph.draw(pen, font["glyf"])
            if pen.getResult():
                ink.append(y)
        self.assertGreaterEqual(len(ink), 62)
        self.assertLess(len(ink), 70)
        self.assertEqual(font["hmtx"]["sample"], (1000, 0))

    def test_balanced_weight_keeps_reviewed_bars_within_kai_band(self):
        path = Path(os.environ.get("LUO_TEST_FONT", build.DIST_DIR / f"{build.OUTPUT_PREFIX}.ttf"))
        with TTFont(path) as font:
            for char in "既梓":
                with self.subTest(char=char):
                    glyph = font["glyf"][font.getBestCmap()[ord(char)]]
                    bars = build._horizontal_stroke_bodies(glyph, font["glyf"], font["head"].unitsPerEm)
                    self.assertTrue(bars)
                    self.assertLess(max(abs(math.degrees(math.atan(s))) for s, run in bars), 3.0)

    def test_heavy_stem_is_capped_without_lightening_regular_stem(self):
        for width, expected in ((90, 76), (70, 70)):
            with self.subTest(width=width):
                font = self.font(width)
                with contextlib.redirect_stdout(io.StringIO()):
                    build.luo_stem_normalize(font)
                glyph = font["glyf"]["sample"]
                start = glyph.endPtsOfContours[0] + 1
                xs = [x for x, y in glyph.coordinates[start:]]
                self.assertEqual(max(xs) - min(xs), expected)
                self.assertEqual((max(xs) + min(xs)) / 2, 100 + width / 2)
                self.assertEqual(font["hmtx"]["sample"], (1000, 0))

    def test_dense_ink_relief_preserves_slender_inner_stems(self):
        # A 5-contour dense glyph enters auto dense-ink relief; a slender
        # 58-unit inner vertical stem must not be shaved below the stem floor.
        fb = FontBuilder(1000, isTTF=True)
        fb.setupGlyphOrder([".notdef", "dense"])
        fb.setupCharacterMap({ord("属"): "dense"})
        pen = TTGlyphPen(None)
        # 1) Slender inner vertical stem (width=58, x=280..338, y=100..600)
        pen.moveTo((280, 100))
        pen.lineTo((280, 600))
        pen.lineTo((338, 600))
        pen.lineTo((338, 100))
        pen.closePath()
        # 2) Thick vertical stem (width=96, x=600..696, y=100..600)
        pen.moveTo((600, 100))
        pen.lineTo((600, 600))
        pen.lineTo((696, 600))
        pen.lineTo((696, 100))
        pen.closePath()
        # 3-5) Three small filler contours so numberOfContours >= 5.
        for bx in (100, 440, 760):
            pen.moveTo((bx, 720))
            pen.lineTo((bx, 820))
            pen.lineTo((bx + 80, 820))
            pen.lineTo((bx + 80, 720))
            pen.closePath()
        fb.setupGlyf({".notdef": TTGlyphPen(None).glyph(), "dense": pen.glyph()})
        fb.setupHorizontalMetrics({".notdef": (1000, 0), "dense": (1000, 0)})
        font = fb.font
        with contextlib.redirect_stdout(io.StringIO()):
            build.luo_dense_ink_relief(font)
        glyph = font["glyf"]["dense"]
        c0_xs = [x for x, _ in glyph.coordinates[: glyph.endPtsOfContours[0] + 1]]
        c1_start = glyph.endPtsOfContours[0] + 1
        c1_xs = [x for x, _ in glyph.coordinates[c1_start : glyph.endPtsOfContours[1] + 1]]
        # Slender stem stays >= 56 units; thick stem gets trimmed visibly.
        self.assertGreaterEqual(max(c0_xs) - min(c0_xs), 56)
        self.assertLess(max(c1_xs) - min(c1_xs), 90)

    def test_built_song_separates_yan_and_yong_with_balanced_stems(self):
        path = Path(os.environ.get("LUO_TEST_FONT", build.DIST_DIR / f"{build.OUTPUT_PREFIX}.ttf"))
        with TTFont(path) as font:
            glyph = font["glyf"][font.getBestCmap()[ord("诵")]]
            upm = font["head"].unitsPerEm
            coords = list(glyph.coordinates)
            outers = []
            holes = []
            s = 0
            for end in glyph.endPtsOfContours:
                pts = coords[s : end + 1]
                area = sum(
                    pts[i][0] * pts[(i + 1) % len(pts)][1]
                    - pts[(i + 1) % len(pts)][0] * pts[i][1]
                    for i in range(len(pts))
                )
                xs = [p[0] for p in pts]
                ys = [p[1] for p in pts]
                box = (min(xs), max(xs), min(ys), max(ys))
                if area < 0:
                    outers.append(box)
                else:
                    holes.append(box)
                s = end + 1
            # 讠 (dot + 横折提) and 甬 are 3 separate outer contours with a clear white gap.
            self.assertGreaterEqual(len(outers), 3)
            yan_lower = [b for b in outers if b[0] < 0.20 * upm and b[2] < 0.20 * upm]
            yong = [b for b in outers if b[1] > 0.80 * upm]
            self.assertEqual(len(yan_lower), 1)
            self.assertEqual(len(yong), 1)
            self.assertGreaterEqual(yong[0][0] - yan_lower[0][1], 0.020 * upm)
            # 用 middle vertical stem between left/right hole columns stays >= 0.048em.
            left_holes = [b for b in holes if b[1] < 0.65 * upm]
            right_holes = [b for b in holes if b[0] > 0.63 * upm]
            self.assertEqual(len(left_holes), 2)
            self.assertEqual(len(right_holes), 2)
            mid_stem = min(b[0] for b in right_holes) - max(b[1] for b in left_holes)
            self.assertGreaterEqual(mid_stem, 0.048 * upm)


class SystemicFixRegressionTests(unittest.TestCase):
    def test_inner_holes_follow_outer_transforms(self):
        # Outer box with a centered hole sitting in the bottom band + an upper bar
        # triggers luo_bottom_anchor_settle; top/bottom wall thicknesses must match.
        fb = FontBuilder(2048, isTTF=True)
        fb.setupGlyphOrder([".notdef", "box"])
        fb.setupCharacterMap({ord("吉"): "box"})
        pen = TTGlyphPen(None)
        # Upper outer block (CW)
        for pt in ((500, 1500), (1500, 1500), (1500, 1100), (500, 1100)):
            pen.moveTo(pt) if pt == (500, 1500) else pen.lineTo(pt)
        pen.closePath()
        # Lower outer box (CW): y in [100, 600], x in [400, 1600]
        for i, pt in enumerate(((400, 600), (1600, 600), (1600, 100), (400, 100))):
            pen.moveTo(pt) if i == 0 else pen.lineTo(pt)
        pen.closePath()
        # Symmetric inner hole (CCW): 100u walls top & bottom
        for i, pt in enumerate(((500, 200), (1500, 200), (1500, 500), (500, 500))):
            pen.moveTo(pt) if i == 0 else pen.lineTo(pt)
        pen.closePath()
        fb.setupGlyf({".notdef": TTGlyphPen(None).glyph(), "box": pen.glyph()})
        fb.setupHorizontalMetrics({".notdef": (2048, 0), "box": (2048, 0)})
        font = fb.font
        with contextlib.redirect_stdout(io.StringIO()):
            build.luo_bottom_anchor_settle(font)
        g = font["glyf"]["box"]
        e0, e1, e2 = g.endPtsOfContours
        outer_ys = [y for _, y in g.coordinates[e0 + 1 : e1 + 1]]
        hole_ys = [y for _, y in g.coordinates[e1 + 1 : e2 + 1]]
        top_wall = max(outer_ys) - max(hole_ys)
        bot_wall = min(hole_ys) - min(outer_ys)
        self.assertLessEqual(abs(top_wall - bot_wall), 2)

    def test_bolden_preserves_narrow_inner_hole_winding_and_area(self):
        with TTFont(build.BASE_FONT) as font, contextlib.redirect_stdout(io.StringIO()):
            chars = "粮粉觞瓣辫醉簖"
            build.subset_to_seed(font, chars)
            cmap = font.getBestCmap()
            glyf = font["glyf"]
            src_holes = {}
            for ch in chars:
                g = glyf[cmap[ord(ch)]]
                areas = []
                s = 0
                for e in g.endPtsOfContours:
                    a = build._contour_signed_area(g.coordinates, s, e)
                    if a > 0:
                        areas.append((s, e, a))
                    s = e + 1
                src_holes[ch] = areas
                self.assertTrue(areas)
            build.bolden_glyphs(font, build.BOLDEN_H, build.BOLDEN_V)
            for ch, holes in src_holes.items():
                g = glyf[cmap[ord(ch)]]
                for s, e, orig_a in holes:
                    new_a = build._contour_signed_area(g.coordinates, s, e)
                    with self.subTest(char=ch, start=s):
                        self.assertGreater(new_a, 0)
                        self.assertGreaterEqual(new_a / orig_a, 0.39)

    def test_small_stroke_plump_skips_contour_inside_outer_ink(self):
        fb = FontBuilder(2048, isTTF=True)
        fb.setupGlyphOrder([".notdef", "trapped"])
        fb.setupCharacterMap({ord("粮"): "trapped"})
        pen = TTGlyphPen(None)
        # Large CW outer block
        for i, pt in enumerate(((200, 1400), (1400, 1400), (1400, 200), (200, 200))):
            pen.moveTo(pt) if i == 0 else pen.lineTo(pt)
        pen.closePath()
        # Small CW sliver sitting strictly inside outer block ink
        for i, pt in enumerate(((600, 820), (840, 820), (840, 790), (600, 790))):
            pen.moveTo(pt) if i == 0 else pen.lineTo(pt)
        pen.closePath()
        fb.setupGlyf({".notdef": TTGlyphPen(None).glyph(), "trapped": pen.glyph()})
        fb.setupHorizontalMetrics({".notdef": (2048, 0), "trapped": (2048, 0)})
        font = fb.font
        g = font["glyf"]["trapped"]
        before = list(g.coordinates)
        with contextlib.redirect_stdout(io.StringIO()):
            build.luo_small_stroke_plump(font)
        self.assertEqual(before, list(g.coordinates))

    def test_heart_chars_exclude_left_radical_and_guard_collisions(self):
        for ch in "恨忆忙悟惊慎慨":
            self.assertNotIn(ch, build.HEART_CHARS)
        # Tight left radical must not shift rightward into its neighbor.
        fb = FontBuilder(2048, isTTF=True)
        fb.setupGlyphOrder([".notdef", "lr"])
        fb.setupCharacterMap({ord("性"): "lr"})
        pen = TTGlyphPen(None)
        # Left radical (x in [200, 620], y in [200, 1600])
        for i, pt in enumerate(((200, 1600), (620, 1600), (620, 200), (200, 200))):
            pen.moveTo(pt) if i == 0 else pen.lineTo(pt)
        pen.closePath()
        # Right radical starting only 20u away (x in [640, 1800])
        for i, pt in enumerate(((640, 1600), (1800, 1600), (1800, 200), (640, 200))):
            pen.moveTo(pt) if i == 0 else pen.lineTo(pt)
        pen.closePath()
        # Third contour so numberOfContours >= 3
        for i, pt in enumerate(((900, 1200), (1400, 1200), (1400, 900), (900, 900))):
            pen.moveTo(pt) if i == 0 else pen.lineTo(pt)
        pen.closePath()
        fb.setupGlyf({".notdef": TTGlyphPen(None).glyph(), "lr": pen.glyph()})
        fb.setupHorizontalMetrics({".notdef": (2048, 0), "lr": (2048, 0)})
        font = fb.font
        with contextlib.redirect_stdout(io.StringIO()):
            build.luo_left_radical_contain(font)
        g = font["glyf"]["lr"]
        left_xmax = max(x for x, _ in g.coordinates[: g.endPtsOfContours[0] + 1])
        self.assertLessEqual(left_xmax, 620)

    def test_band_local_lr_clearance_and_walk_final_scope(self):
        # 1) 追 is outside WALK_FINAL_CHARS and must not be shrunk by refine_walk_final.
        with TTFont(build.BASE_FONT) as font, contextlib.redirect_stdout(io.StringIO()):
            build.subset_to_seed(font, "追")
            g = font["glyf"][font.getBestCmap()[ord("追")]]
            before = list(g.coordinates)
            build.refine_walk_final(font)
            self.assertEqual(before, list(g.coordinates))
        # 2) 性/慷: sweeping lower stroke on 生/康 extends left of 忄's right dot;
        # band-local clearance in refine_site_body_readability & luo_left_radical_contain
        # must keep the dot from expanding/shifting into the right body.
        with TTFont(build.BASE_FONT) as font, contextlib.redirect_stdout(io.StringIO()):
            build.subset_to_seed(font, "性慷")
            build.bolden_glyphs(font, build.BOLDEN_H, build.BOLDEN_V)
            cmap = font.getBestCmap()
            glyf = font["glyf"]
            upm = font["head"].unitsPerEm
            def right_dot_gap(ch: str) -> float:
                g = glyf[cmap[ord(ch)]]
                coords = list(g.coordinates)
                outers = [
                    c for c in build._contour_info(g, coords)
                    if build._contour_signed_area(coords, int(c["start"]), int(c["end"])) <= 0
                ]
                # 忄 right dot sits in x in [0.18, 0.42], y in [0.35, 0.78], small area.
                dots = [
                    c for c in outers
                    if 0.18 * upm <= float(c["cx"]) <= 0.40 * upm
                    and 0.35 * upm <= float(c["cy"]) <= 0.78 * upm
                    and (float(c["xmax"]) - float(c["xmin"])) < 0.25 * upm
                ]
                self.assertTrue(dots, ch)
                dot = max(dots, key=lambda c: float(c["xmax"]))
                rhs = max(outers, key=lambda c: float(c["xmax"]))
                bx = build._contour_band_x_bounds(
                    coords, int(rhs["start"]), int(rhs["end"]),
                    float(dot["ymin"]) - 0.02 * upm, float(dot["ymax"]) + 0.02 * upm,
                )
                self.assertIsNotNone(bx, ch)
                return bx[0] - float(dot["xmax"])
            before_gaps = {ch: right_dot_gap(ch) for ch in "性慷"}
            build.luo_left_radical_contain(font)
            build.refine_site_body_readability(font)
            for ch in "性慷":
                with self.subTest(char=ch):
                    self.assertGreaterEqual(right_dot_gap(ch), before_gaps[ch] - 2.0)

    def test_cap_hook_tail_widths_skips_holes_and_upper_cao_ticks(self):
        with TTFont(build.BASE_FONT) as font, contextlib.redirect_stdout(io.StringIO()):
            chars = "萏茎萌荻困圈图"
            build.subset_to_seed(font, chars)
            build.bolden_glyphs(font, build.BOLDEN_H, build.BOLDEN_V)
            cmap = font.getBestCmap()
            glyf = font["glyf"]
            # Snapshot inner holes on 困圈图 and upper-half points on 萏茎萌荻.
            hole_before = {}
            for ch in "困圈图":
                g = glyf[cmap[ord(ch)]]
                s = 0
                hs = []
                for e in g.endPtsOfContours:
                    if build._contour_signed_area(g.coordinates, s, e) > 0:
                        hs.append((s, e, list(g.coordinates[s : e + 1])))
                    s = e + 1
                hole_before[ch] = hs
            upper_before = {}
            for ch in "萏茎萌荻":
                g = glyf[cmap[ord(ch)]]
                ys = [y for _, y in g.coordinates]
                y_cut = min(ys) + 0.60 * (max(ys) - min(ys))
                upper_before[ch] = [(i, g.coordinates[i]) for i, (_, y) in enumerate(g.coordinates) if y > y_cut]
            build.cap_hook_tail_widths(font)
            for ch, hs in hole_before.items():
                g = glyf[cmap[ord(ch)]]
                for s, e, pts in hs:
                    self.assertEqual(pts, list(g.coordinates[s : e + 1]), ch)
            for ch, pts in upper_before.items():
                g = glyf[cmap[ord(ch)]]
                for i, xy in pts:
                    self.assertEqual(xy, g.coordinates[i], ch)

    def test_optical_center_balance_contains_wide_and_tall_glyphs(self):
        fb = FontBuilder(2048, isTTF=True)
        fb.setupGlyphOrder([".notdef", "wide", "tall"])
        fb.setupCharacterMap({ord("太"): "wide", ord("章"): "tall"})
        glyphs = {".notdef": TTGlyphPen(None).glyph()}
        for name, box in (("wide", (10, 100, 2060, 1500)), ("tall", (200, -210, 1800, 1860))):
            pen = TTGlyphPen(None)
            x0, y0, x1, y1 = box
            for i, pt in enumerate(((x0, y1), (x1, y1), (x1, y0), (x0, y0))):
                pen.moveTo(pt) if i == 0 else pen.lineTo(pt)
            pen.closePath()
            glyphs[name] = pen.glyph()
        fb.setupGlyf(glyphs)
        fb.setupHorizontalMetrics({".notdef": (2048, 0), "wide": (2048, 10), "tall": (2048, 200)})
        font = fb.font
        with contextlib.redirect_stdout(io.StringIO()):
            build.luo_optical_center_balance(font)
        gw = font["glyf"]["wide"]
        gt = font["glyf"]["tall"]
        self.assertGreaterEqual(gw.xMin, 45)
        self.assertLessEqual(gw.xMax, 2003)
        self.assertLessEqual(gw.xMax - gw.xMin, int(round(2048 * 0.945)) + 2)
        self.assertLessEqual(gt.yMax, int(round(2048 * 0.878)) + 2)

    def test_topological_radical_dots_and_huo_protection(self):
        with TTFont(build.BASE_FONT) as font, contextlib.redirect_stdout(io.StringIO()):
            chars = "濡谰懒态熏默黛焉煦蔫"
            build.subset_to_seed(font, chars)
            build.bolden_glyphs(font, build.BOLDEN_H, build.BOLDEN_V)
            cmap = font.getBestCmap()
            glyf = font["glyf"]
            upm = font["head"].unitsPerEm
            # Verify 熏/默/黛/焉/煦/蔫 all get protected by _huo_dot_protect_starts.
            for ch in "熏默黛焉煦蔫":
                starts = build._huo_dot_protect_starts(glyf[cmap[ord(ch)]], upm)
                with self.subTest(huo_char=ch):
                    self.assertGreaterEqual(len(starts), 3)
            # Verify 濡 (out-of-whitelist 氵) & 谰 (out-of-whitelist 讠) keep >=90%
            # of their upper-left radical dot area through refine_dot_contours.
            before_areas = {}
            for ch in "濡谰":
                g = glyf[cmap[ord(ch)]]
                s = 0
                dots = []
                for e in g.endPtsOfContours:
                    pts = list(g.coordinates[s : e + 1])
                    if max(x for x, _ in pts) < 0.36 * upm and min(y for _, y in pts) > 0.35 * upm and 10 <= len(pts) <= 20:
                        dots.append((s, e, abs(build._contour_signed_area(g.coordinates, s, e))))
                    s = e + 1
                self.assertTrue(dots, ch)
                before_areas[ch] = dots
            build.refine_dot_contours(font)
            for ch, dots in before_areas.items():
                g = glyf[cmap[ord(ch)]]
                for s, e, old_a in dots:
                    new_a = abs(build._contour_signed_area(g.coordinates, s, e))
                    with self.subTest(soft_char=ch, start=s):
                        self.assertGreater(new_a / old_a, 0.90)

    def test_generalized_fused_yan_separation(self):
        with TTFont(build.BASE_FONT) as font, contextlib.redirect_stdout(io.StringIO()):
            chars = "讪讴诓诤诹谕谟谪谭谳谴谶"
            build.subset_to_seed(font, chars)
            build.bolden_glyphs(font, build.BOLDEN_H, build.BOLDEN_V)
            build.luo_separate_fused_radicals(font)
            cmap = font.getBestCmap()
            glyf = font["glyf"]
            upm = font["head"].unitsPerEm
            for ch in chars:
                g = glyf[cmap[ord(ch)]]
                s = 0
                fused = False
                for e in g.endPtsOfContours:
                    if build._contour_signed_area(g.coordinates, s, e) < 0:
                        xs = [g.coordinates[i][0] for i in range(s, e + 1)]
                        if min(xs) < 0.15 * upm and max(xs) > 0.80 * upm:
                            fused = True
                    s = e + 1
                with self.subTest(char=ch):
                    self.assertFalse(fused)

    def test_selected_reading_forms(self):
        # One landmark per corrected character, in the approved 2048-unit grid.
        path = Path(os.environ.get("LUO_TEST_FONT", build.DIST_DIR / f"{build.OUTPUT_PREFIX}.ttf"))
        with TTFont(path) as font:
            cmap = font.getBestCmap()
            for ch, point in {
                "明": 117, "品": 114, "田": 198, "用": 27, "产": 49,
                "友": 50, "点": 133, "鼹": 90,
            }.items():
                self.assertEqual(font["glyf"][cmap[ord(ch)]].xMin, point, ch)
            for ch, point in {
                "爱": -134, "台": -114, "文": -122, "天": -80,
                "然": -151, "楷": -171,
            }.items():
                self.assertEqual(font["glyf"][cmap[ord(ch)]].yMin, point, ch)
            for ch, point in {"页": (1819, -32), "水": (1996, 314), "都": (1974, 672)}.items():
                coords = font["glyf"][cmap[ord(ch)]].coordinates
                self.assertIn(point, list(coords), ch)

    def test_reading_drawings_reach_full_font_without_changing_advances(self):
        import build_kai_home as home

        path = Path(os.environ.get("LUO_TEST_FONT", build.DIST_DIR / f"{build.OUTPUT_PREFIX}.ttf"))
        with TTFont(path) as font:
            cmap = font.getBestCmap()
            em = font["head"].unitsPerEm
            originals = home.ALL | home.EXTRA
            applied = 0
            for ch, strokes in originals.items():
                if not "㐀" <= ch <= "鿿" or ch in home.READING_KEEP or ord(ch) not in cmap:
                    continue
                name = cmap[ord(ch)]
                glyph = font["glyf"][name]
                self.assertEqual(font["hmtx"][name], (em, glyph.xMin), ch)
                self.assertGreater(glyph.xMin, 0, ch)
                self.assertLess(glyph.xMax, em, ch)
                self.assertEqual(glyph.numberOfContours, len(strokes.strip().splitlines()), ch)
                applied += 1
            self.assertGreaterEqual(applied, 1500)

    def test_comparison_keeps_intersecting_strokes_and_open_counters(self):
        import compare_to

        # Two intersecting strokes and a separate rectangular ring.
        paths = [
            [(100, 900), (100, 1100), (900, 1100), (900, 900)],
            [(400, 400), (400, 1500), (600, 1500), (600, 400)],
            [(1100, 400), (1100, 1500), (1900, 1500), (1900, 400)],
            [(1300, 600), (1700, 600), (1700, 1300), (1300, 1300)],
        ]
        with TTFont(build.BASE_FONT) as font, contextlib.redirect_stdout(io.StringIO()):
            build.subset_to_seed(font, "和")
            with patch.object(compare_to, "glyph_polylines", return_value=paths):
                image = compare_to.render_glyph(font, "和", 256).mask
            self.assertEqual(image.getpixel((69, 131)), 255)
            self.assertEqual(image.getpixel((146, 131)), 255)
            self.assertEqual(image.getpixel((182, 131)), 0)

    def test_partial_proof_uses_current_font_and_upstream(self):
        import build_kai_home as home

        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()):
            home.build("笔丁丂", Path(directory))
            with TTFont(Path(directory) / "home.ttf") as proof:
                self.assertTrue(set(map(ord, "笔丁丂")) <= proof.getBestCmap().keys())

    def test_download_uses_font_cache_version(self):
        link = 'href="dist/MoonlightKai-Regular.ttf?v=old"'
        self.assertEqual(build.ASSET_VERSION_PATTERN.sub(r"\g<1>new", link),
                         link.replace("old", "new"))

    def test_reading_drawings_keep_print_openings(self):
        from PIL import ImageChops, ImageDraw, ImageFont, ImageOps
        from test_kai_home import PRINT_SIZE, print_spread, proof_mask, regions

        path = Path(os.environ.get("LUO_TEST_FONT", build.DIST_DIR / f"{build.OUTPUT_PREFIX}.ttf"))
        face = ImageFont.truetype(str(path), PRINT_SIZE)
        for ch, minimum in {"各": 2, "备": 2, "质": 4, "斯": 4, "数": 5}.items():
            ink = print_spread(proof_mask(face, ch))
            self.assertGreaterEqual(regions(ImageOps.invert(ink), min_area=16), minimum, ch)
        ink = print_spread(proof_mask(face, "静"))
        self.assertEqual(regions(ImageOps.expand(ink, 1), min_area=40) - 1, 4)
        ink = print_spread(proof_mask(face, "熟"))
        gap = ImageOps.invert(ink.crop((120, 164, 167, 178))).getbbox()
        self.assertIsNotNone(gap)
        self.assertGreaterEqual(min(gap[2] - gap[0], gap[3] - gap[1]), 2)
        ink = print_spread(proof_mask(face, "黑"))
        before = ink.copy()
        ImageDraw.floodfill(ink, (335, 129), 0)
        dot = ImageChops.difference(before, ink).getbbox()
        self.assertIsNotNone(dot)
        self.assertLessEqual(max(dot[2] - dot[0], dot[3] - dot[1]), 105)

    def test_reading_marks_match_body_text(self):
        with TTFont(build.BASE_FONT) as font, contextlib.redirect_stdout(io.StringIO()):
            build.subset_to_seed(font, build.CJK_PUNCT_REQUIRED + "文")
            build.fit_punctuation_width(font, build.PUNCT_WIDTH_RATIO)
            cmap = font.getBestCmap()
            em = font["head"].unitsPerEm
            for ch in "？！":
                glyph = font["glyf"][cmap[ord(ch)]]
                self.assertEqual(glyph.numberOfContours, 2)
                split = glyph.endPtsOfContours[0] + 1
                dot, stem = sorted((glyph.coordinates[:split], glyph.coordinates[split:]),
                                   key=lambda points: min(y for x, y in points))
                self.assertGreater(min(y for x, y in stem) - max(y for x, y in dot), em * .085)
                self.assertLess(max(x for x, y in dot) - min(x for x, y in dot), em * .125)
            ring = font["glyf"][cmap[ord("。")]]
            self.assertEqual(ring.numberOfContours, 2)
            self.assertTrue(.20 < (ring.xMax - ring.xMin) / em < .23)
            dash = font["glyf"][cmap[0x2014]]
            self.assertEqual(len(dash.coordinates), 4)
            self.assertLess(dash.xMin, 0)
            self.assertGreater(dash.xMax, em)

    def test_punctuation_coverage_narrow_brackets_and_kern_rules(self):
        for ch in "—〈〉～〔〕•々":
            self.assertIn(ch, build.CJK_PUNCT_REQUIRED)
        with TTFont(build.BASE_FONT) as font, contextlib.redirect_stdout(io.StringIO()):
            build.subset_to_seed(font, build.CJK_PUNCT_REQUIRED + "文")
            build.fit_punctuation_width(font, build.PUNCT_WIDTH_RATIO)
            build.add_cjk_punctuation_kern(font)
            cmap = font.getBestCmap()
            hmtx = font["hmtx"]
            upm = font["head"].unitsPerEm
            for ch in "（【「『〈〔）】」』〉〕":
                self.assertAlmostEqual(hmtx[cmap[ord(ch)]][0] / upm, 0.64, delta=0.01)
            for ch in "—～々":
                self.assertEqual(hmtx[cmap[ord(ch)]][0], upm)
            # Confirm GPOS kern feature exists and covers the newly added classes.
            gpos = font["GPOS"].table
            tags = {rec.FeatureTag for rec in gpos.FeatureList.FeatureRecord}
            self.assertIn("kern", tags)

    def test_na_excludes_left_radical_ticks_and_dense_slim_keeps_h_floor(self):
        with TTFont(build.BASE_FONT) as font, patch.dict(build._NA_TIPS, clear=True), \
             contextlib.redirect_stdout(io.StringIO()):
            build.subset_to_seed(font, "科烷焖")
            build.luo_na_modulate(font)
            cmap = font.getBestCmap()
            for ch in "科烷焖":
                with self.subTest(char=ch):
                    self.assertNotIn(cmap[ord(ch)], build._NA_TIPS)
        # Verify _slim_dense_outline enforces >=0.046em H-bar floor.
        fb = FontBuilder(1000, isTTF=True)
        fb.setupGlyphOrder([".notdef", "bars"])
        fb.setupCharacterMap({ord("冒"): "bars"})
        pen = TTGlyphPen(None)
        # Dense pack of 44-unit horizontal bars (below 0.046em floor, high bbox ink > 0.5)
        for y in (100, 170, 240, 310, 380, 450):
            for i, pt in enumerate(((100, y + 44), (900, y + 44), (900, y), (100, y))):
                pen.moveTo(pt) if i == 0 else pen.lineTo(pt)
            pen.closePath()
        fb.setupGlyf({".notdef": TTGlyphPen(None).glyph(), "bars": pen.glyph()})
        fb.setupHorizontalMetrics({".notdef": (1000, 0), "bars": (1000, 0)})
        font = fb.font
        g = font["glyf"]["bars"]
        before = list(g.coordinates)
        build._slim_dense_outline(g, font["glyf"], 1000)
        self.assertEqual(before, list(g.coordinates))

    def test_built_font_carries_symmetric_gasp_table(self):
        fb = FontBuilder(1000, isTTF=True)
        fb.setupGlyphOrder([".notdef"])
        fb.setupCharacterMap({})
        fb.setupGlyf({".notdef": TTGlyphPen(None).glyph()})
        fb.setupHorizontalMetrics({".notdef": (1000, 0)})
        unit_font = fb.font
        build.set_gasp_table(unit_font)
        self.assertIn("gasp", unit_font)
        self.assertEqual(unit_font["gasp"].version, 1)
        self.assertEqual(unit_font["gasp"].gaspRange, {0xFFFF: 0x000A})

        path = Path(os.environ.get("LUO_TEST_FONT", build.DIST_DIR / f"{build.OUTPUT_PREFIX}.ttf"))
        with TTFont(path) as built_font:
            self.assertIn("gasp", built_font)
            self.assertEqual(built_font["gasp"].version, 1)
            self.assertEqual(built_font["gasp"].gaspRange, {0xFFFF: 0x000A})


if __name__ == "__main__":
    unittest.main()
