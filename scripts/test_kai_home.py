"""Build and verify the independent homepage study in isolation from dist/."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import build_kai_home as home
from fontTools.pens.areaPen import AreaPen
from fontTools.ttLib import TTFont
from PIL import ImageFont


def outline(font, ch):
    glyph = font.getBestCmap()[ord(ch)]
    return font["glyf"][glyph].compile(font["glyf"]), font["hmtx"][glyph]


def check(directory):
    path = directory / "home.ttf"
    font = TTFont(path, checkChecksums=2)
    web = TTFont(path.with_suffix(".woff2"), checkChecksums=2)
    expected = home.ALL.keys() | home.EXTRA.keys() | {"。"}
    assert set("笔文水科技字然月做些自己每天都爱用的产品鼹殼書語宿潮紙落文") <= expected
    assert (
        set(map(chr, font.getBestCmap()))
        == set(map(chr, web.getBestCmap()))
        == expected
    )
    assert font["head"].unitsPerEm == 1000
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
