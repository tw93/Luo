"""Draw three original 24-character studies in local/, independent of the release font."""

from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path

CHARS = "一二三十人大山水日月风心清明自然文字落笔纸面科技"
OUT = Path(__file__).resolve().parents[1] / "local" / "kai-studies"


class Brush:
    """Design grid in tenths of a percent of the em, positive y down."""

    def __init__(self, style):
        self.s = style
        self.pen = TTGlyphPen(None)

    def ink(self, path):
        contour = RecordingPen()
        parse_path("M" + path + " Z", contour)
        area = AreaPen()
        contour.replay(area)
        # Wind every solid stroke clockwise in font space, including overlaps.
        width = [1.015, 0.985, 0.947][self.s]
        pen = Cu2QuPen(self.pen, 0.7)
        pen = TransformPen(pen, (width, 0, 0, -1, 500 * (1 - width), 875))
        contour.replay(pen if area.value > 0 else ReverseContourPen(pen))

    def h(self, x, y, r, w=61, rise=None, join=False):
        s = self.s
        w *= [1.04, 0.95, 0.85][s]
        d = r - x
        t = y - (rise if rise is not None else d * [0.012, 0.032, 0.058][s])
        a = w / 2
        p = x + d * 0.38
        q = t + (y - t) * 0.62
        b = 2 + 5 * s
        end = (
            f"L{r} {t - a} L{r} {t + a}"
            if join
            else f"Q{r - 17} {t - a - b - 5 - 4 * s} {r - 4} {t - a + 8} Q{r + 30} {t + a + 5} {r - 5} {t + a + 2}"
        )
        self.ink(
            f"{x - 4} {y - a + 3} Q{x} {y - a - 3} {x + 17} {y - a + 1} "
            f"Q{p} {q - a + b} {r - 34} {t - a - b} {end} "
            f"Q{p} {q + a - 2} {x + 25} {y + a + 3} Q{x - 3} {y + a + 6} {x - 4} {y - a + 3}"
        )

    def v(self, x, y, b, w=74, dx=0, hook=0, flat=False):
        s = self.s
        a = w / 2
        r = x + dx
        m = (y + b) / 2
        z = 2 + s * 4
        if hook:
            tail = (
                f"L{r + a} {b - 60} Q{r + a} {b - 12} {r + 3} {b + 6} "
                f"Q{r - 9} {b + 12} {r - 21} {b - 3} L{r - hook} {b - 64 - 7 * s} "
                f"Q{r - hook - 8} {b - 82} {r - hook + 5} {b - 74 - 7 * s} "
                f"L{r - a - 12} {b - 75} Q{r - a} {b - 75} {r - a} {b - 88}"
            )
        elif flat:
            tail = f"L{r + a} {b - 7} Q{r + a} {b + 7} {r - a} {b} L{r - a} {b - 18}"
        else:
            tail = (
                f"L{r + a} {b - 52} Q{r + a} {b - 5} {r - 4} {b + 6} "
                f"Q{r - a + 4} {b + 6} {r - a} {b - 52}"
            )
        self.ink(
            f"{x - a} {y + 1} Q{x - a - 3} {y - 12} {x - a + 9} {y - 10 - s * 5} "
            f"Q{x + a + 6 + s * 7} {y - 6 + s * 4} {x + a} {y + 17} Q{(x + r) / 2 + a - z} {m} {r + a} {b - 96} "
            f"{tail} Q{(x + r) / 2 - a + z / 2} {m} {x - a} {y + 1}"
        )

    def pie(self, x, y, r, b, bend=0.29, w=82):
        # Left fall, quadratic spine with a gradually released tip.
        s = self.s
        dx, dy = x - r, b - y
        length = (dx * dx + dy * dy) ** 0.5
        u, v = dy / length * w / 2, dx / length * w / 2
        k = bend * (0.79 + s * 0.21)
        p, q = (x + r) / 2 + dy * k, (y + b) / 2 + dx * k
        self.ink(
            f"{x - u} {y - v} Q{x - u + 2} {y - v - 13} {x + u * (0.72 - 0.16 * s)} {y - v + 6} "
            f"Q{x + u + 8} {y + v - 6} {x + u} {y + v + 6} "
            f"Q{p + u * 1.45} {q + v * 1.45} {r + 11} {b + 5} Q{r - 10} {b + 11} {r} {b - 7} "
            f"Q{p - u * 0.86} {q - v * 0.86} {x - u} {y - v}"
        )

    def na(self, x, y, r, b, w=88):
        s = self.s
        dx, dy = r - x, b - y
        a = w * (0.57 + 0.23 * s)
        self.ink(
            f"{x - 19} {y + 7} Q{x - 19} {y - 14} {x + 18} {y - 13} "
            f"Q{x + dx * 0.48} {y + dy * (0.61 + 0.072 * s)} {r - 6} {b - a * 0.47} "
            f"Q{r + 18} {b - a * 0.26} {r + 3} {b - a * 0.22} L{r - a} {b + 3} "
            f"Q{r - a - 19} {b + 9} {r - a - 23} {b - 9} "
            f"Q{x + dx * (0.36 - 0.04 * s)} {y + dy * (0.61 + 0.057 * s)} {x - 19} {y + 7}"
        )

    def dot(self, x, y, r, b, w=74):
        # Local tangent and normal give a flat entry and asymmetric belly.
        dx, dy = r - x, b - y
        length = (dx * dx + dy * dy) ** 0.5

        def pt(t, n):
            return f"{x + dx * t - dy * n * w / length} {y + dy * t + dx * n * w / length}"

        a = 0.265 - self.s * 0.097
        self.ink(
            f"{pt(0, a)} Q{pt(-0.13, -a)} {pt(0.08, -a)} "
            f"C{pt(0.62, -0.68)} {pt(0.95, -0.59)} {pt(1, -0.12)} "
            f"Q{pt(1.05, 0.42)} {pt(0.81, 0.48)} Q{pt(0.57, 0.44)} {pt(0, a)}"
        )

    def box(self, l, y, r, b, lines=(), foot=22):
        s = self.s
        d = 4 + 5 * s
        self.v(l, y - 24, b + foot, 71, d)
        self.h(l, y, r, 59, 3 + 7 * s, True)
        self.v(r, y - 28 - 7 * s, b + foot, 76, -d)
        for m in lines:
            self.h(l + 6, m, r - 19, 53, 2 + 5 * s, True)
        self.h(l + d, b, r - d, 60, 2 + 3 * s, True)

    def moon(self, l, y, r, b):
        s = self.s
        self.ink(
            f"{l - 37} {y - 30} Q{l + 35} {y - 29} {l + 35} {y} "
            f"C{l + 25} 552 {l + 78} 737 {l - 154 - 22 * s} {b - 6} "
            f"Q{l - 182 - 22 * s} {b + 7} {l - 166 - 22 * s} {b - 17} "
            f"C{l - 15} 722 {l - 37} 540 {l - 37} {y - 30}"
        )
        self.h(l, y, r, 62, 6 + 8 * s, True)
        self.v(r, y - 34 - 8 * s, b, 78, -4 * s, 142 + 11 * s)
        for t in (0.3, 0.59):
            self.h(l - 9, y + (b - y) * t, r - 12, 56, 5 + 6 * s, True)

    def water(self, x=0, y=0, scale=1):
        def p(a, b):
            return x + a * scale, y + b * scale

        self.dot(*p(153, 115), *p(301, 238), 83 * scale)
        self.dot(*p(75, 378), *p(235, 477), 80 * scale)
        self.ink(
            f"{x + 111 * scale} {y + 836 * scale} l{180 * scale} {-294 * scale} "
            f"q{26 * scale} {-24 * scale} {21 * scale} {1 * scale} l{-109 * scale} {348 * scale} "
            f"q{-14 * scale} {38 * scale} {-92 * scale} {-55 * scale}"
        )

    def character(self, c):
        h, v, p, n, d, ink = self.h, self.v, self.pie, self.na, self.dot, self.ink
        s = self.s
        if c == "一":
            h(85, 502 + 10 * s, 907, 79)
        elif c == "二":
            h(205 + 18 * s, 266, 786 - 12 * s, 72)
            h(78, 760, 911, 77)
        elif c == "三":
            h(154 + 10 * s, 173, 835 - 12 * s, 68)
            h(234 + 14 * s, 492, 762 - 8 * s, 63)
            h(78, 834, 910, 72)
        elif c == "十":
            h(77, 449 - 21 * s, 913, 71)
            v(501, 77, 931, 82, -4 * s)
        elif c in "人大":
            if c == "大":
                h(99 - 12 * s, 381 - 12 * s, 891 + 11 * s, 68)
            ink(
                f"{459 + 14 * s} 87 Q{457 + 14 * s} 62 {508 + 14 * s} 78 Q{548 + 14 * s} 84 {544 + 14 * s} 110 "
                f"C{526 + 14 * s} 451 {509 + 18 * s} 760 99 921 Q65 933 83 904 "
                f"C{407 + 24 * s} 713 {459 + 14 * s} 461 {459 + 14 * s} 87"
            )
            n(499 + 11 * s, 371 if c == "大" else 267 + 24 * s, 931 + 9 * s, 918 - 18 * s, 118)
        elif c == "山":
            v(496, 86, 804, 82, -2 * s)
            v(153, 303, 869, 75, 4 * s, flat=True)
            h(154, 809, 841, 70, 6 + 8 * s, True)
            v(844, 282, 890, 79, -5 * s)
        elif c == "水":
            v(500, 78, 933, 78, -3 * s, 155)
            h(84, 380, 345, 62, 12 + 7 * s, True)
            ink("319 343 Q402 335 385 390 Q298 689 74 827 Q51 839 63 812 Q246 630 319 343")
            p(844, 209, 615, 460, 0.12)
            n(519, 302, 953, 829, 111)
        elif c == "日":
            self.box(230 + 14 * s, 149, 766 - 12 * s, 844, [488], 50)
        elif c == "月":
            self.moon(296 + 7 * s, 133, 782 - 5 * s, 929)
        elif c == "风":
            ink(
                "201 107 Q274 107 274 135 C260 533 304 740 64 926 Q42 936 54 910 C219 696 201 501 201 107"
            )
            h(230, 136, 761, 61, 5 + 9 * s, True)
            ink(
                f"726 {100 - 9 * s} Q808 {90 - 9 * s} 802 132 C783 463 774 718 882 811 "
                "L930 657 Q945 631 948 669 L943 871 Q942 951 867 908 C692 796 712 508 726 100"
            )
            p(608, 289, 278, 790, 0.18, 74)
            d(336, 342, 658, 744, 78)
        elif c == "心":
            d(225, 402, 104 - 10 * s, 715 + 15 * s, 94)
            d(410, 112, 596 + 12 * s, 337 - 17 * s, 97)
            d(741, 357, 921, 627, 89)
            ink(
                f"315 368 Q320 340 386 377 C{394 + 19 * s} 696 489 {793 - 20 * s} {685 + 14 * s} 786 "
                f"L{665 + 16 * s} {631 - 17 * s} Q{680 + 16 * s} {612 - 17 * s} {698 + 16 * s} {639 - 17 * s} L{772 + 16 * s} 819 Q{782 + 16 * s} 875 701 870 "
                "C408 849 344 726 315 368"
            )
        elif c == "清":
            self.water()
            v(628, 58, 397, 69)
            for l, y, r in [(362, 156, 882), (407, 280, 844), (311, 412, 943)]:
                h(l, y, r, 48)
            v(417, 501, 931, 65)
            h(417, 523, 839, 51, 4 + 6 * s, True)
            v(839, 497 - 6 * s, 937, 69, -3 * s, 110)
            for y in [644, 757]:
                h(427, y, 826, 45, 4 + 4 * s, True)
        elif c == "明":
            self.box(113, 185, 389, 697, [438], 43)
            self.moon(556 + 6 * s, 125, 873, 929)
        elif c == "自":
            p(490, 71, 376, 221, 0.16, 91)
            self.box(209 + 12 * s, 222, 792 - 10 * s, 865, [437, 649], 49)
        elif c == "然":
            p(284, 75, 72, 343, 0.22, 68)
            h(239, 179, 458, 53, 11, True)
            ink("423 148 Q503 130 496 171 Q385 560 76 672 Q51 675 69 654 Q332 497 423 148")
            d(230, 283, 343, 359, 59)
            d(146, 397, 252, 477, 57)
            h(481, 302, 905, 56)
            p(653, 72, 401, 667, 0.32, 76)
            n(669, 303, 947, 640, 88)
            d(763, 98, 866, 204, 67)
            for i, x in enumerate([219, 381, 586, 770]):
                d(x, 734 - 6 * i, x + [-116, 39, 83, 139][i], [907, 901, 895, 900][i], 82)
        elif c == "文":
            d(430, 69, 542, 223, 88)
            h(83, 312 - 8 * s, 910, 67)
            p(692 + 12 * s, 324 - 14 * s, 72, 931, 0.31, 83)
            n(279, 333 - 9 * s, 942, 917 - 9 * s, 126)
        elif c == "字":
            d(427, 60, 544, 188, 80)
            d(178, 205, 104, 392, 76)
            h(170, 235, 871, 57, 6 + 5 * s, True)
            p(871, 224 - 5 * s, 779, 388, 0.06, 84)
            h(283, 419, 683, 54, 10 + 6 * s, True)
            p(680, 398 - 5 * s, 492, 550, 0.04, 68)
            v(512, 547, 934, 76, 0, 157)
            h(72, 660, 921, 63)
        elif c == "落":
            h(87, 169, 911, 56)
            v(347, 55, 270, 70, 12 + s * 4)
            v(657, 54, 264, 71, -13 - 5 * s)
            self.water(24, 232, 0.75)
            p(506, 295, 325, 496, 0.17, 63)
            h(472, 364, 790, 48, 4 + 4 * s, True)
            p(790, 352, 287, 652, 0.16, 65)
            n(451, 390, 952, 620, 86)
            self.box(428, 697, 801, 896, [], 32)
        elif c == "笔":
            for x, y in [(211, 73), (611, 69)]:
                p(x, y, x - 146, y + 238, 0.17, 72)
                h(x - 47, y + 95, x + 188 if x == 211 else 908, 53)
                d(x + 24, y + 117, x + 90, y + 222, 65)
            p(754, 331, 179, 441, 0.095, 62)
            h(185, 559, 813, 54, 38 + 11 * s)
            h(88, 716, 901, 60, 58 + 13 * s)
            ink(
                f"409 422 L483 402 L480 790 Q479 {850 - 6 * s} 550 851 "
                "Q762 857 800 832 Q824 811 852 717 Q865 700 868 732 L886 837 "
                "Q898 919 657 917 Q404 928 407 820"
            )
        elif c == "纸":
            p(289, 89, 103, 411, 0.12, 80)
            h(78, 406, 276, 58, 27, True)
            p(380, 277, 125, 658, 0.09, 72)
            h(93, 655, 365, 57, 68)
            ink("64 824 Q228 786 377 713 Q394 707 384 733 Q289 809 111 895 Q84 897 64 824")
            p(842, 96, 446, 213, 0.07, 82)
            v(457, 188, 876, 72, -5 * s, flat=True)
            ink("418 841 L601 735 Q625 727 608 749 L464 902 Q440 918 418 841")
            h(455, 473, 901, 62, 29 + 9 * s)
            ink(
                "611 173 L686 151 Q691 666 879 813 L921 671 Q936 642 940 677 L940 871 "
                "Q940 952 871 905 Q619 738 611 173"
            )
            d(615, 804, 723, 925, 73)
        elif c == "面":
            h(85, 141, 906, 63)
            p(487, 150, 369, 319, 0.12, 79)
            self.box(158, 324, 842, 862, [], 52)
            v(370, 335, 855, 63, flat=True)
            v(628, 329, 850, 63, flat=True)
            for y in [503, 682]:
                h(372, y, 617, 51, 4 + 3 * s, True)
        elif c == "科":
            p(419, 112, 82, 224, 0.06, 72)
            h(65, 391, 443, 58)
            v(278, 181, 930, 70, -4 * s)
            p(259, 399, 47, 763, 0.12, 60)
            d(303, 462, 454, 620, 64)
            d(544, 169, 681, 302, 73)
            d(491, 392, 641, 521, 72)
            h(411, 714, 937, 62, 97 + 13 * s)
            v(780, 71, 931, 77)
        elif c == "技":
            h(67, 312, 391, 59)
            v(239, 69, 934, 73, -3 * s, 126)
            ink("49 623 Q213 568 402 466 Q420 462 401 490 Q279 599 95 696 Q65 688 49 623")
            v(653, 65, 447, 73)
            h(415, 255, 912, 60)
            h(438, 461, 824, 59, 8 + 7 * s, True)
            p(824, 444, 332, 931, 0.26, 82)
            n(492, 515, 950, 901, 108)
        else:
            raise ValueError(c)
        glyph = self.pen.glyph()
        glyph.flags[0] |= 0x40  # OVERLAP_SIMPLE
        return glyph


def build(style):
    write_study(
        f"Luo Study {style + 1}",
        OUT / f"study-{style + 1}.ttf",
        {c: Brush(style).character(c) for c in CHARS},
    )


def write_study(name, path, drawings):
    fb = FontBuilder(1000, isTTF=True)
    cmap = {ord(c): f"uni{ord(c):04X}" for c in drawings}
    glyphs = {".notdef": TTGlyphPen(None).glyph()}
    for c, glyph in drawings.items():
        glyphs[cmap[ord(c)]] = glyph
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    metrics = {".notdef": (1000, 0)}
    punct_layout = {
        "、": (750, 120),
        "，": (750, 120),
        "。": (750, 120),
        "；": (750, 155),
        "：": (750, 155),
        "！": (750, 190),
        "？": (820, 115),
    }
    for codepoint, glyph_name in cmap.items():
        glyph = glyphs[glyph_name]
        ch = chr(codepoint)
        advance = 1000
        if ch in punct_layout and glyph.numberOfContours:
            advance, target_lsb = punct_layout[ch]
            glyph.recalcBounds(fb.font["glyf"])
            glyph.coordinates.translate((target_lsb - glyph.xMin, 0))
            glyph.recalcBounds(fb.font["glyf"])
        lsb = glyph.xMin if glyph.numberOfContours else 0
        metrics[glyph_name] = (advance, lsb)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=900, descent=-100)
    fb.setupNameTable(
        {
            "familyName": name,
            "styleName": "Regular",
            "fullName": name,
            "psName": name.replace(" ", "") + "-Regular",
        }
    )
    fb.setupOS2(sTypoAscender=900, sTypoDescender=-100, usWinAscent=900, usWinDescent=100)
    fb.setupPost()
    fb.save(path)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for index in range(3):
        build(index)
