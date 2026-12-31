"""Build and verify the independent homepage study in isolation from dist/."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import build_kai_home as home
from fontTools.pens.areaPen import AreaPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, features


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
    for ch, strokes in {"新": 13, "覆": 18, "檐": 17}.items():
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
        0: "飞逃挑怅疏例烈列老佬炫玄庭霆笔",
        1: "跳放毫",
        2: "胀显每日檐",
        3: "象像豫品自融",
        4: "用里",
        5: "麟",
        7: "覆",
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
    # The nine homepages, including captions, placeholders and the two readings.
    assert sum("㐀" <= ch <= "鿿" for ch in expected) >= 1635
    assert set("。、《》【】！（）：；？｜～，\u300c\u300d") <= expected
    assert set("笔文水科技字然月做些自己每天都爱用的产品鼹殼書語宿潮紙落文") <= expected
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
