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


def check_mixed_kerning(face):
    # A single-script shaper must still apply the other script's pairs
    # inside the same run. Separate Latin and Han tests cannot catch this.
    table = face["GPOS"].table
    features = table.FeatureList.FeatureRecord
    lookups = {}
    for record in table.ScriptList.ScriptRecord:
        indices = record.Script.DefaultLangSys.FeatureIndex
        lookups[record.ScriptTag] = [
            lookup
            for i in indices
            if features[i].FeatureTag == "kern"
            for lookup in features[i].Feature.LookupListIndex
        ]
    assert lookups["DFLT"] == lookups["latn"] == lookups["hani"]
    assert len(set(lookups["DFLT"])) >= 2


def check_serif_gaps(face, pairs):
    # Compare the actual facing edges on each shared row. The bounding
    # boxes of f and Q legitimately extend over the neighbouring letter.
    def edges(char):
        mask, (x, y) = face.getmask2(char, mode="L", anchor="ls")
        data, (width, height) = bytes(mask), mask.size
        result = {}
        for i in range(height):
            row = data[i * width : (i + 1) * width]
            if right := len(row.rstrip(b"\0")):
                result[y + i] = x + width - len(row.lstrip(b"\0")), x + right
        return result

    for a, b in pairs:
        left, right = edges(a), edges(b)
        offset = face.getlength(a + b) - face.getlength(b)
        gap = offset + min(right[y][0] - left[y][1] for y in left.keys() & right.keys())
        assert 12 <= gap <= 48, (a + b, gap)


def check_latin_position(face):
    """Keep ascenders inside the Han body and lowercase off the low baseline."""
    cmap = face.getBestCmap()
    cap, x = (face["glyf"][cmap[ord(c)]] for c in "Hx")
    assert x.yMin == cap.yMin
    assert 455 <= x.yMax - x.yMin <= 500 and 710 <= cap.yMax <= 750
    # Average the centres of capitals and lowercase. The Home grid is
    # centred on y=375. Allow the lowercase to pull the pair down by 20.
    mid = (cap.yMax + cap.yMin + x.yMax + x.yMin) / 4
    assert 355 <= mid <= 375, mid


def check_tone_vowels(face):
    # CoreText can select a fallback for a precomposed vowel even when
    # decomposed text looks right. Test the actual Unicode mapping.
    tones = "āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ"
    cmap, glyf = face.getBestCmap(), face["glyf"]
    missing = [c for c in tones + tones.upper() if ord(c) not in cmap]
    assert not missing, missing
    # Only the stem and caron should remain in ǐ.
    _, ends, _ = glyf[cmap[ord("ǐ")]].getCoordinates(glyf)
    assert len(ends) == 2, ends
    for c in "ǖǘǚǜǕǗǙǛ":
        # Neither the dots nor the tone may run into the preceding level.
        glyph = glyf[cmap[ord(c)]]
        body, dots, tone = sorted(
            (glyf[p.glyphName].yMin + p.y, glyf[p.glyphName].yMax + p.y)
            for p in glyph.components
        )
        gaps = dots[0] - body[1], tone[0] - dots[1]
        assert min(gaps) >= 32, (c, gaps)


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
    check_mixed_kerning(font)
    check_latin_position(font)
    check_tone_vowels(font)
    cap, e, acute = (font["glyf"][cmap[ord(c)]] for c in "Heé")
    assert cap.yMin == pair.RISE
    assert e.yMin == acute.yMin and acute.yMax > e.yMax


def check_latin(path):
    check_shaping(path)
    face = ImageFont.truetype(str(path), 1000, layout_engine=ImageFont.Layout.RAQM)
    for s in ("AV", "Mac", "Tw93"):
        assert face.getlength(s) < face.getlength(s, features=["-kern"]), s
    for s in ("自A", "A己", "自，己"):
        assert face.getlength(s) == face.getlength(s, features=["-kern"]), s
    assert face.getlength("fi") < face.getlength("fi", features=["-liga"])
    check_serif_gaps(face, ("Qg", "Qy", "fB", "fU", "fǐ", "fï"))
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
