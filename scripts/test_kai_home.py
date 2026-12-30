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


def check_strokes(font):
    """These drawings use one contour per stroke, including covered joins."""
    cmap = font.getBestCmap()
    # The second bar under 立, top bar of 覀 and middle dot of 詹 are easy to miss.
    for ch, strokes in {"新": 13, "覆": 18, "檐": 17}.items():
        drawn = font["glyf"][cmap[ord(ch)]].numberOfContours
        assert drawn >= strokes, (ch, drawn, strokes)


def check_counters(path):
    """Catch joins that enclose unintended white space and lost openings in boxes."""
    face = ImageFont.truetype(path, 128)
    for count, chars in {
        0: "飞逃挑怅疏例烈列老佬炫玄庭霆",
        1: "跳放",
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
            remaining = 0
            while (pixel := image.tobytes().find(b"\x00")) >= 0:
                ImageDraw.floodfill(
                    image, (pixel % image.width, pixel // image.width), 255
                )
                remaining += 1
            assert remaining == count, (ch, remaining, count)


def check_shaping(path):
    """Exercise the shaper as well as the GPOS records when HarfBuzz is available."""
    face = ImageFont.truetype(path, 1000, layout_engine=ImageFont.Layout.RAQM)
    title = "做些自己每天都爱用的产品"
    grid = face.getlength(title, features=["-kern"])
    assert grid == 1000 * len(title)
    assert 0.95 * grid < face.getlength(title) < 0.98 * grid
    assert face.getlength(title, direction="ttb") == grid
    assert face.getlength("自，己") == 2750
    assert (
        face.getlength("自己") < face.getlength("每天") < face.getlength("天都") == 2000
    )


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
    # Check the closest possible ink for every class pair, even in unseen copy.
    right, left = {}, {}
    for name in pairs.Coverage.glyphs:
        i = pairs.ClassDef1.classDefs.get(name, 0)
        bearing = font["hmtx"][name][0] - font["glyf"][name].xMax
        right[i] = min(right.get(i, bearing), bearing)
    for name, j in pairs.ClassDef2.classDefs.items():
        bearing = font["glyf"][name].xMin
        left[j] = min(left.get(j, bearing), bearing)
    for i, r in right.items():
        for j, l in left.items():
            delta = shift(i, j)
            assert -75 <= delta <= 0 and (delta == 0 or l + r + delta >= 50)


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
        assert face["OS/2"].fsType == 0
        assert face["name"].getDebugName(6) == "LuoHomeB-Regular"
        assert face["name"].getDebugName(3).endswith("LuoHomeB-Regular")
        assert face["name"].getDebugName(5).startswith("Version ")
    check_strokes(font)
    check_counters(path)
    check_spacing(font, web)
    if features.check("raqm"):
        check_shaping(path)
    faces = [ImageFont.truetype(path, size) for size in (12, 14, 16, 24, 48, 96)]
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
