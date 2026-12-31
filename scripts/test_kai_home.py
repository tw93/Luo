"""Build and verify the independent homepage study in isolation from dist/."""

import re
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import build_kai_home as home
from fontTools.pens.areaPen import AreaPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps, features


def outline(font, ch):
    glyph = font.getBestCmap()[ord(ch)]
    return font["glyf"][glyph].compile(font["glyf"]), font["hmtx"][glyph]


def check_revision(font):
    version = f"{home.REVISION:.3f}"
    assert f"{font['head'].fontRevision:.3f}" == version
    assert font["name"].getDebugName(3).split(";")[0] == version
    assert font["name"].getDebugName(5).split(";")[0] == f"Version {version}"


def check_strokes(font):
    """These drawings use one contour per stroke, including covered joins."""
    cmap = font.getBestCmap()
    # The second bar under 立, top bar of 覀 and middle dot of 詹 are easy to miss.
    for ch, strokes in {"新": 13, "覆": 18, "檐": 17, "殼": 12}.items():
        drawn = font["glyf"][cmap[ord(ch)]].numberOfContours
        assert drawn >= strokes, (ch, drawn, strokes)

    # A cut ends on the outline. A rounded return puts the extreme at a
    # control point instead. Check the right tips and both shoulders of each 口.
    for ch, strokes in {"一": 1, "十": 1, "口": 3, "品": 9}.items():
        glyph = font["glyf"][cmap[ord(ch)]]
        axis = 0 if strokes == 1 else 1
        start = 0
        assert len(glyph.endPtsOfContours) >= strokes, ch
        for j, end in enumerate(glyph.endPtsOfContours[:strokes]):
            if j % 3 != 2:  # skip the bottom rail
                tip = max(
                    range(start, end + 1), key=lambda i: glyph.coordinates[i][axis]
                )
                assert glyph.flags[tip] & 1, (ch, j)
            start = end + 1


def check_upright(font):
    """Count straight sides in the finished outlines, including closing edges."""
    cmap = font.getBestCmap()
    straight_sides = {
        "十": (2, 2),
        "口": (4, 4),
        "品": (12, 12),
        "自": (8, 4),
        "用": (6, 4),
        "落": (8, 8),
        "正": (6, 4),
        "水": (2, 2),
        "文": (2, 0),
    }
    # One dot (秋) and two returning hooks (紙, 记) have intentionally
    # tapered edges. Other long, almost level lines need a second look.
    tapers = {("秋", 5), ("紙", 9), ("记", 4)}
    for cp, name in cmap.items():
        if not 0x3400 <= cp <= 0x9FFF:
            continue
        ch = chr(cp)
        glyph = font["glyf"][name]
        lines = [0, 0]
        start = 0
        for stroke, end in enumerate(glyph.endPtsOfContours):
            for i in range(start, end + 1):
                j = start if i == end else i + 1
                if not (glyph.flags[i] & glyph.flags[j] & 1):
                    continue
                x, y = glyph.coordinates[i]
                a, b = glyph.coordinates[j]
                dx, dy = abs(x - a), abs(y - b)
                length, drift = max(dx, dy), min(dx, dy)
                if length < 150:
                    continue
                if 0 < drift < 0.03 * length:
                    assert (ch, stroke) in tapers, (ch, stroke, dx, dy)
                lines[0] += dy == 0
                lines[1] += dx == 0
            start = end + 1
        h, v = straight_sides.get(ch, (0, 0))
        assert lines[0] >= h and lines[1] >= v, (ch, lines)
    # Keep the narrower face inside the square, including the earlier lettering.
    for ch, low, high in (("月", 660, 680), ("自", 655, 675), ("正", 860, 880)):
        glyph = font["glyf"][cmap[ord(ch)]]
        assert low <= glyph.xMax - glyph.xMin <= high, ch


def regions(image, min_area=1):
    """Count and fill disjoint black regions in a binary proof."""
    remaining = 0
    area = image.histogram()[0]
    while area:
        pixel = image.tobytes().index(b"\x00")
        ImageDraw.floodfill(image, (pixel % image.width, pixel // image.width), 255)
        after = image.histogram()[0]
        remaining += area - after >= min_area
        area = after
    return remaining


def check_counters(path):
    """Catch joins that enclose unintended white space and lost openings in boxes."""
    face = ImageFont.truetype(str(path), 128)
    for count, chars in {
        0: "飞逃挑怅疏例烈列老佬炫玄庭霆笔裤襟",
        1: "跳放毫",
        2: "胀显每日檐输熹",
        3: "象像豫品自融",
        4: "用里",
        5: "麟",
        7: "覆",
        11: "體",
    }.items():
        for ch in chars:
            mask = face.getmask(ch, mode="L")
            image = Image.frombytes("L", mask.size, bytes(mask))
            image = ImageOps.expand(image.point(lambda v: 255 if v >= 128 else 0), 1)
            # Fill the outside first, then ignore isolated raster specks.
            ImageDraw.floodfill(image, (0, 0), 255)
            image = image.filter(ImageFilter.MaxFilter(3))
            remaining = regions(image)
            assert remaining == count, (ch, remaining, count)


def check_joins(path):
    """Inspect the narrow joins that close up at the normal 128 px proof size."""
    face = ImageFont.truetype(str(path), 384)
    for ch, components in {
        "剑": 7,
        "智": 3,
        "疑": 3,
        "幽": 3,
        "竖": 6,
        "翳": 9,
        "琴": 5,
        "岁": 3,
        "移": 3,
        # The sweeping stroke of a shallow 贝 must clear its left wall.
        "费": 4,
        "资": 7,
        "贡": 4,
        "贯": 4,
        "贵": 4,
        "质": 4,
        "赞": 5,
        "货": 5,
        "贺": 5,
        "贫": 6,
    }.items():
        mask = face.getmask(ch, mode="L")
        image = Image.frombytes("L", mask.size, bytes(mask))
        paper = ImageOps.expand(image.point(lambda v: 255 if v >= 128 else 0), 1)
        ink = ImageOps.invert(paper)
        if ch == "幽":
            ImageDraw.floodfill(paper, (0, 0), 255)
            # Eroding the two triangles may leave one-pixel tips at the corners.
            assert regions(paper.filter(ImageFilter.MaxFilter(3)), min_area=16) == 2, ch
        assert regions(ink) == components, ch


def proof_mask(face, ch):
    """Render an em square with the Home baseline, preserving the bearings."""
    image = Image.new("L", (face.size, face.size))
    ImageDraw.Draw(image).text(
        (0, face.size * 7 // 8), ch, font=face, fill=255, anchor="ls"
    )
    return image.point(lambda v: 255 if v >= 128 else 0)


# At 500 px/em, six pixels represent 12 font units on each edge.
# This is half a printer pixel at 10 pt and 300 dpi.
PRINT_SIZE = 500
INK_RADIUS = 6


def print_spread(mask):
    return mask.filter(ImageFilter.MaxFilter(2 * INK_RADIUS + 1))


def check_fire_dots(path, font):
    """A full head on the left, three weighted finishes and four separate dots."""

    def section(mask, bounds, fraction):
        x, y, r, b = bounds
        row = round(y + (b - y) * fraction)
        # The sloping dots may share part of a bounding box, as in 默.
        runs = re.finditer(b"\xff+", mask.crop((x, row, r, row + 1)).tobytes())
        line = max((m.span() for m in runs), key=lambda s: s[1] - s[0], default=None)
        assert line, (bounds, row)
        return x + (line[0] + line[1]) // 2, row, line[1] - line[0]

    face = ImageFont.truetype(str(path), PRINT_SIZE)
    for ch in "点然照热烈熟焦黑杰熬熹嘿樵焉鳥墨默":
        glyph = font["glyf"][font.getBestCmap()[ord(ch)]]
        # 土 follows the dots of 墨, 犬 follows those in 默.
        first = glyph.numberOfContours - 4 - {"墨": 3, "默": 4}.get(ch, 0)
        mask = proof_mask(face, ch)
        spread = print_spread(mask)
        tolerance = INK_RADIUS + 1
        drifts = []
        areas = []
        for i in range(first, first + 4):
            start = glyph.endPtsOfContours[i - 1] + 1
            xs, ys = zip(*glyph.coordinates[start : glyph.endPtsOfContours[i] + 1])
            bounds = tuple(
                round(v * face.size / 1000)
                for v in (min(xs), 875 - max(ys), max(xs), 875 - min(ys))
            )
            head, _, top = section(mask, bounds, 0.27)
            foot, row, bottom = section(mask, bounds, 0.73)
            assert top > bottom if i == first else top < bottom, (ch, i)
            drifts.append(foot - head)
            # Flooding one dot after ink spread must not reach
            # a neighbour, the body above it or an enclosing hook.
            before = spread.copy()
            ImageDraw.floodfill(spread, (foot, row), 0)
            dot = ImageChops.difference(before, spread)
            box = dot.getbbox()
            areas.append(dot.histogram()[255])
            x, y, r, b = bounds
            assert box and box[0] >= x - tolerance and box[1] >= y - tolerance, (
                ch,
                i,
                box,
            )
            assert box[2] <= r + tolerance and box[3] <= b + tolerance, (ch, i, box)
        assert drifts[0] < 0 < drifts[1] < drifts[2] < drifts[3], (ch, drifts)
        # 樵 already had a leftward taper, but its first stroke outweighed
        # the finish. Only the three rows tucked beside a hook or 犬 lift it.
        if ch not in "焉鳥默":
            assert areas[-1] > areas[0], (ch, areas)


def check_home_openings(path):
    """Sample the crossing, sweep, bowl and clearances in the home lettering."""
    face = ImageFont.truetype(str(path), 500)

    def spans(ch, y):
        mask = proof_mask(face, ch)
        row = mask.crop((0, y // 2, face.size, y // 2 + 1)).tobytes()
        return [(2 * m.start(), 2 * m.end()) for m in re.finditer(b"\xff+", row)]

    for ch, y, gap in (("友", 790, 65), ("台", 424, 85), ("爱", 692, 100)):
        strokes = spans(ch, y)
        assert (
            len(strokes) >= (3 if ch == "友" else 2)
            and strokes[-1][0] - strokes[-2][1] >= gap
        ), (ch, strokes)
    left, right = spans("页", 730)[0]
    assert 65 <= right - left <= 110, ("页", left, right)
    upper, lower = (spans("产", y)[0] for y in (246, 546))
    assert upper[1] - upper[0] + 24 < lower[1] - lower[0], ("产", upper, lower)

    # Sample the two white wedges around the crossing. Straight horizontal
    # strokes alone cannot catch a 女 or 夂 leaning away from its box.
    def wedge(ch, y):
        (_, right), (left, _) = spans(ch, y)[-2:]
        return (right + left) / 2

    for ch, axis, above, below in (
        ("鼹", sum(spans("鼹", 190)[-1]) / 2, 774, 890),
        ("各", wedge("各", 666), 288, 480),
    ):
        centre = (wedge(ch, above) + wedge(ch, below)) / 2
        assert abs(centre - axis) <= 18, (ch, centre, axis)

    # The short bar below 冖 must be visible, not just present.
    left, right = spans("殼", 502)[0]
    assert 120 <= left < right <= 380 and right - left >= 170, ("殼", left, right)
    upper, lower = spans("其", 186)[0], spans("其", 664)[0]
    assert upper[0] - lower[0] >= 50 and lower[1] - upper[1] >= 50, ("其", upper, lower)
    feet = spans("其", 864)
    assert len(feet) == 2 and min(r - l for l, r in feet) >= 90, ("其", feet)
    # In 务, 夂 and 力 must be separate at normal weight. The diagonal
    # gap can close under the square spread filter used for heavy ink.
    assert regions(ImageOps.invert(proof_mask(face, "务")), min_area=16) == 2, "务"
    for group, right_side in (
        ("阳阶障阵隐随附陆除限阴隔防陈际降隆阿险队陶陵", False),
        ("那邮部哪", True),
    ):
        for ch in group:
            for y in (406, 644):
                row = spans(ch, y)
                side, fold = row[-2:] if right_side else row[:2]
                assert fold[0] - side[1] >= 28, (ch, y, side, fold)


def check_print_openings(path):
    """Keep a white channel in each narrow counter after simulated ink spread."""
    face = ImageFont.truetype(str(path), PRINT_SIZE)
    for ch, openings in {
        "熟": ((240, 328, 334, 356),),
        "醒": ((138, 370, 170, 450), (312, 370, 340, 510)),
        "酷": ((138, 370, 170, 450), (312, 370, 340, 510)),
        "境": ((580, 484, 700, 516), (580, 568, 700, 608)),
        "實": (
            (350, 328, 450, 354),
            (560, 328, 650, 354),
            (350, 406, 450, 432),
            (560, 406, 650, 432),
        ),
        "蝣": ((116, 314, 148, 490), (218, 314, 250, 490)),
    }.items():
        mask = print_spread(proof_mask(face, ch))
        for x, y, r, b in openings:
            paper = mask.crop((x // 2, y // 2, r // 2, b // 2))
            # One surviving hairline across a wide box is still too fragile.
            white = ImageOps.invert(paper).getbbox()
            assert white and min(white[2] - white[0], white[3] - white[1]) >= 2, (
                ch,
                x,
                y,
                white,
            )

    # A closing gap can also link two strokes without trapping any white.
    # Guard the minimum, since subpixel rounding can separate a close pair.
    for minimum, chars in {
        2: "各备",
        3: "做静条路格络略",
        4: "质费断潮斯",
        5: "数终",
        6: "殼",
        7: "照鼹",
        8: "嘿",
    }.items():
        for ch in chars:
            ink = print_spread(proof_mask(face, ch))
            groups = regions(ImageOps.invert(ink), min_area=16)
            assert groups >= minimum, (ch, groups, minimum)

    # Ink can also close an open passage, for example under 竹 in 篓
    # or between the strokes of 攵 in 做. Count enclosed spaces after
    # excluding the connected exterior and tiny raster specks.
    for count, chars in {
        0: "殼饭板版端湍卸报断软载烈",
        1: "做紙篓齡",
        2: "退输熹",
        3: "鼹据",
        4: "書潮静",
        11: "體",
    }.items():
        for ch in chars:
            ink = print_spread(proof_mask(face, ch))
            enclosed = regions(ImageOps.expand(ink, 1), min_area=40) - 1
            assert enclosed == count, (ch, enclosed, count)

    # Check isolated dots inside dense components as well as the four below.
    # A join to a neighbouring stroke would extend beyond the dot's box.
    for ch, x, y in (
        ("随", 400, 185),
        ("窕", 245, 515),
        ("岁", 395, 665),
        ("移", 590, 715),
        ("琴", 524, 632),
        ("熟", 278, 80),
        ("黑", 670, 258),
        ("默", 365, 275),
        ("樵", 683, 110),
        ("然", 270, 308),
        ("墨", 645, 197),
    ):
        ink = print_spread(proof_mask(face, ch))
        before = ink.copy()
        ImageDraw.floodfill(ink, (x // 2, y // 2), 0)
        dot = ImageChops.difference(before, ink).getbbox()
        assert dot and max(dot[2] - dot[0], dot[3] - dot[1]) <= 105, (ch, dot)


def check_shaping(path):
    """Exercise the shaper as well as the GPOS records when HarfBuzz is available."""
    face = ImageFont.truetype(str(path), 1000, layout_engine=ImageFont.Layout.RAQM)
    title = "做些自己每天都爱用的产品"
    grid = face.getlength(title, features=["-kern"])
    assert grid == 1000 * len(title)
    # Narrowing the new brush tips must not tighten the approved line again.
    assert 0.963 * grid < face.getlength(title) < 0.967 * grid
    assert face.getlength(title, direction="ttb") == grid
    assert face.getlength("自，己") == 2750
    # Pake's 320px layout leaves 276px at 16px with normal tracking.
    lead = "把任意网页打包成轻量的跨平台桌面应用"
    assert face.getlength(lead) * 0.016 <= 276
    # Give two facing stems more room than one with similar bearings.
    assert face.getlength("中文") < face.getlength("删除") == 2000
    assert face.getlength("自己") < 1900
    assert (
        face.getlength("自己") < face.getlength("每天") < face.getlength("天都") == 2000
    )
    # The preceding advances put the two origins on opposite sides of a
    # half pixel. Check their snapped separation in the shaped line.
    for text, size, minimum in (
        ("可印刷区", 12, 12),
        ("喜鹊的", 12, 12),
        ("我叫刘宁", 13, 13),
        ("是四川区", 13, 12),
        ("新荆闪", 14, 14),
    ):
        small = ImageFont.truetype(str(path), size, layout_engine=ImageFont.Layout.RAQM)
        first = int(small.getlength(text[:-1]) - size + 0.5)
        second = int(small.getlength(text) - size + 0.5)
        assert second - first >= minimum, text


def check_spacing(font, web):
    assert "GPOS" in font and font.getTableData("GPOS") == web.getTableData("GPOS")
    gpos = font["GPOS"].table
    (feature,) = gpos.FeatureList.FeatureRecord
    assert feature.FeatureTag == "kern"
    (index,) = feature.Feature.LookupListIndex
    lookup = gpos.LookupList.Lookup[index]
    (pairs,) = lookup.SubTable
    assert lookup.LookupType == 2 and pairs.Format == 2
    cmap = font.getBestCmap()
    han = {name for cp, name in cmap.items() if 0x3400 <= cp <= 0x9FFF}
    assert set(pairs.Coverage.glyphs) <= han
    assert set(pairs.ClassDef2.classDefs) <= han

    def shift(first, second):
        cell = pairs.Class1Record[first].Class2Record[second].Value1
        return cell.XAdvance if cell else 0

    def adjustment(a, b):
        return shift(
            pairs.ClassDef1.classDefs.get(cmap[ord(a)], 0),
            pairs.ClassDef2.classDefs.get(cmap[ord(b)], 0),
        )

    # Class zero on the right also matches punctuation and missing glyphs.
    assert all(shift(i, 0) == 0 for i in range(pairs.Class1Count))
    assert adjustment("自", "己") < adjustment("每", "天") < adjustment("天", "都") == 0
    assert adjustment("自", "己") < -100
    # Any nonzero adjustment can cost one whole pixel in running text.
    # Check the worst case, even on systems without Raqm.
    for pair in ("刷区", "陶吧", "荆政", "荆闪", "删除", "鹊的", "刘宁"):
        assert adjustment(*pair) == 0, pair
    assert adjustment("中", "文") < adjustment("删", "除")
    for pair, size in (("川区", 13), ("曷闪", 14), ("吊区", 12), ("留明", 16)):
        assert -adjustment(*pair) * size <= 1000, pair
    # Check the closest possible ink for every class pair, even in unseen copy.
    right, left = {}, {}
    for name in pairs.Coverage.glyphs:
        glyph = font["glyf"][name]
        key = pairs.ClassDef1.classDefs.get(name, 0), home.facing_stems(glyph)[1]
        bearing = font["hmtx"][name][0] - glyph.xMax
        right[key] = min(right.get(key, bearing), bearing)
    for name, j in pairs.ClassDef2.classDefs.items():
        glyph = font["glyf"][name]
        key = j, home.facing_stems(glyph)[0]
        left[key] = min(left.get(key, glyph.xMin), glyph.xMin)
    for (i, r_stem), r in right.items():
        for (j, l_stem), l in left.items():
            delta = shift(i, j)
            if not delta:
                continue
            gap = l + r + delta
            assert -125 <= delta < 0 and gap >= 70
            if (r_stem and r < 70) or (l_stem and l < 70):
                assert gap >= 100
                assert max(l, r) >= 70
            if r_stem and l_stem:
                assert gap >= 180 or (min(r, l) >= 70 and delta >= -70 and gap >= 140)


def check(directory):
    path = directory / "home.ttf"
    font = TTFont(path, checkChecksums=2)
    web = TTFont(path.with_suffix(".woff2"), checkChecksums=2)
    expected = home.ALL.keys() | home.EXTRA.keys() | {"。"}
    # The nine homepages, including image descriptions, labels and both readings.
    assert sum("㐀" <= ch <= "鿿" for ch in expected) >= 1643
    assert set("。、《》【】！（）：；？｜～，\u300c\u300d") <= expected
    assert set("笔文水科技字然月做些自己每天都爱用的产品鼹殼書語宿潮紙落文") <= expected
    assert set("负载尺寸诊断文稿播放导航线材减少") <= expected
    assert set("归去来兮辞赤壁赋答沙湮迹傍拂汉华昼夜檐悬瞥爪称映簿楚剩") <= expected
    assert (
        set(map(chr, font.getBestCmap()))
        == set(map(chr, web.getBestCmap()))
        == expected
    )
    assert font["head"].unitsPerEm == 1000
    for face in font, web:
        check_revision(face)
        assert face["OS/2"].fsType == 0
        assert face["name"].getDebugName(6) == "LuoHomeB-Regular"
        assert face["name"].getDebugName(3).endswith("LuoHomeB-Regular")
    check_strokes(font)
    check_upright(font)
    check_counters(path)
    check_joins(path)
    check_fire_dots(path, font)
    check_home_openings(path)
    check_print_openings(path)
    check_spacing(font, web)
    if features.check("raqm"):
        check_shaping(path)
    faces = [ImageFont.truetype(str(path), size) for size in (12, 14, 16, 24, 48, 96)]
    glyphs = font.getGlyphSet()
    for cp, name in font.getBestCmap().items():
        ch = chr(cp)
        glyph = font["glyf"][name]
        assert outline(font, ch) == outline(web, ch), ch
        width, left = font["hmtx"][name]
        assert width == (750 if ch in "、，。" else 1000), ch
        assert left == glyph.xMin and 0 <= left < glyph.xMax <= width, ch
        assert -100 <= glyph.yMin < glyph.yMax <= 900, ch
        pen = AreaPen()
        glyphs[name].draw(pen)
        assert pen.value < 0, ch
        assert all(face.getmask(ch).getbbox() for face in faces), ch
    print(
        f"Verified {len(expected)} independent glyphs, web outlines, metrics and six sizes."
    )


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        directory = Path(tmp)
        # Any attempt to borrow even one missing drawing must fail.
        with patch.object(home, "ROOT", directory):
            home.build(out=directory)
        check(directory)
