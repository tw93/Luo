"""Exercise the optional bilingual package without modifying installed fonts."""

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import build_kai_home as home
import build_kai_pair as pair
from fontTools.ttLib import TTFont
from PIL import ImageFont, features
from test_kai_home import check_revision, check_shaping, outline


def check_archive(directory):
    path = directory / f"{pair.PS_NAME}.ttf"
    web = path.with_suffix(".woff2")
    with ZipFile(directory / "Luo-Home.zip") as archive:
        assert set(archive.namelist()) == {path.name, web.name, "OFL.txt", "home.css"}
        for entry in archive.namelist():
            assert archive.read(entry) == (directory / entry).read_bytes()
    css = (directory / "home.css").read_text(encoding="utf-8")
    assert f'url("./{web.name}")' in css and "unicode-range" not in css
    assert f'font-family: "{pair.FAMILY}"' in css
    license_text = (directory / "OFL.txt").read_text(encoding="utf-8")
    assert "SIL OPEN FONT LICENSE Version 1.1" in license_text
    assert (
        "Luo project authors" in license_text
        and "Literata Project Authors" in license_text
    )
    font = TTFont(path, checkChecksums=2)
    browser = TTFont(web, checkChecksums=2)
    for face in (font, browser):
        check_revision(face)
        name = face["name"]
        assert (
            name.getDebugName(1) == pair.FAMILY and name.getDebugName(6) == pair.PS_NAME
        )
        assert name.getDebugName(13) == license_text
        assert license_text.startswith(name.getDebugName(0))
        assert face["OS/2"].fsType == 0 and "fvar" not in face
        assert face["OS/2"].usWinAscent >= face["head"].yMax
        assert face["OS/2"].usWinDescent >= -face["head"].yMin
        for table in ("GPOS", "GSUB"):
            records = face[table].table.FeatureList.FeatureRecord
            tags = [record.FeatureTag for record in records]
            assert tags == sorted(tags), (table, tags)
    for table in ("GDEF", "GSUB", "GPOS", "vmtx", "hmtx"):
        assert font.getTableData(table) == browser.getTableData(table), table
    assert font.getBestCmap() == browser.getBestCmap()
    for cp in font.getBestCmap():
        assert outline(font, chr(cp)) == outline(browser, chr(cp)), cp
    return font


def check_drawings(font, han):
    cmap = font.getBestCmap()
    assert set(range(32, 127)) <= cmap.keys()
    assert set(map(ord, "éàüǐĀáñ€™©±×÷")) <= cmap.keys()
    assert {cp for cp in cmap if cp >= 0x3000} == han.getBestCmap().keys()
    for cp in han.getBestCmap():
        assert outline(font, chr(cp)) == outline(han, chr(cp)), chr(cp)
    for glyph in font.getGlyphOrder():
        g = font["glyf"][glyph]
        if g.numberOfContours:
            assert font["hmtx"][glyph][1] == g.xMin, glyph
            assert font["vmtx"][glyph] == (1000, (1000 - g.yMax + g.yMin) // 2)
    # The lowercase must sit above the Roman baseline while the ascenders
    # stay inside the Han body. Check the accent against its plain base.
    cap, x, e, acute = (font["glyf"][cmap[ord(c)]] for c in "Hxeé")
    assert x.yMin == cap.yMin == pair.RISE
    assert 455 <= x.yMax - x.yMin <= 500 and 710 <= cap.yMax <= 750
    assert e.yMin == acute.yMin and acute.yMax > e.yMax


def check_latin(path):
    check_shaping(path)
    face = ImageFont.truetype(str(path), 1000, layout_engine=ImageFont.Layout.RAQM)
    for s in ("AV", "Mac", "Tw93"):
        assert face.getlength(s) < face.getlength(s, features=["-kern"]), s
    for s in ("自A", "A己", "自，己"):
        assert face.getlength(s) == face.getlength(s, features=["-kern"]), s
    assert face.getlength("fi") < face.getlength("fi", features=["-liga"])
    assert face.getlength("1") < face.getlength("0")
    assert len({face.getlength(c, features=["tnum"]) for c in "0123456789"}) == 1
    # Real card and narrow footer slots at 15 CSS pixels with normal tracking.
    assert (
        face.getlength("Mac、iPhone 和 iPad 上的原生 Markdown 笔记本，") * 0.015 <= 335
    )
    assert face.getlength("Markdown 转 Word") * 0.015 <= 134


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        home.build(out=work)
        pair.build(out=work)
        font = check_archive(work)
        check_drawings(font, TTFont(work / "home.ttf"))
        if features.check("raqm"):
            check_latin(work / f"{pair.PS_NAME}.ttf")
        print(
            f"Verified {len(font.getBestCmap())} bilingual code points and OFL package."
        )
