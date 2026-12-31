"""Exercise the optional bilingual package without modifying installed fonts."""

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import build_kai_home as home
import build_kai_pair as pair
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, ImageOps, features
from test_kai_home import check_revision, check_shaping, outline, regions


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


def check_serif_gaps(face, pairs, *, maximum=48):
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
        assert 12 <= gap <= maximum, (a + b, gap)


def check_latin_position(face):
    """Keep capitals centred on the Han midline (376) without floating high."""
    cmap = face.getBestCmap()
    cap, x = (face["glyf"][cmap[ord(c)]] for c in "Hx")
    assert x.yMin == cap.yMin
    assert 420 <= x.yMax - x.yMin <= 490 and 675 <= cap.yMax <= 715
    cap_mid = (cap.yMax + cap.yMin) / 2
    assert 362 <= cap_mid <= 386, cap_mid
    mid = (cap.yMax + cap.yMin + x.yMax + x.yMin) / 4
    assert 318 <= mid <= 355, mid


def check_tone_vowels(face, path=None):
    # CoreText can select a fallback for a precomposed vowel even when
    # decomposed text looks right. Test the actual Unicode mapping.
    tones = "āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ"
    cmap, glyf = face.getBestCmap(), face["glyf"]
    missing = [c for c in tones + tones.upper() if ord(c) not in cmap]
    assert not missing, missing
    # Ensure ǐ uses a dotless stem plus the caron (no stray dot between them).
    caron_i = glyf[cmap[ord("ǐ")]]
    dotless_i = glyf[cmap[ord("ı")]]
    _, ends_i, _ = caron_i.getCoordinates(glyf)
    _, ends_dotless, _ = dotless_i.getCoordinates(glyf)
    assert len(ends_i) == len(ends_dotless) + 1, (ends_i, ends_dotless)
    pil = ImageFont.truetype(str(path), 500) if path else None
    for c in "ǖǘǚǜǕǗǙǛ":
        glyph = glyf[cmap[ord(c)]]
        coords, ends, _ = glyph.getCoordinates(glyf)
        base = glyf[cmap[ord("u" if c.islower() else "U")]]
        _, base_ends, _ = base.getCoordinates(glyf)
        assert len(ends) >= len(base_ends) + 3, (c, len(ends), len(base_ends))
        boxes = []
        start = 0
        for end in ends:
            ys = [coords[i][1] for i in range(start, end + 1)]
            boxes.append((min(ys), max(ys)))
            start = end + 1
        mark_boxes = sorted(b for b in boxes if b[0] > base.yMax - 10)
        assert len(mark_boxes) >= 3, (c, mark_boxes)
        assert min(b[0] for b in mark_boxes[:2]) - base.yMax >= 25, (c, mark_boxes)
        if pil:
            # Verify all four visual parts (base, two dots, tone) remain cleanly disjoint
            # on a tall canvas that fits stacked uppercase accents above y=875.
            canvas = Image.new("L", (pil.size, int(pil.size * 1.4)), 0)
            ImageDraw.Draw(canvas).text(
                (40, int(pil.size * 1.18)), c, font=pil, fill=255, anchor="ls"
            )
            mask = canvas.point(lambda v: 255 if v >= 128 else 0)
            assert regions(ImageOps.invert(mask), min_area=12) == 4, c


def check_shared_marks(face):
    cmap, glyf = face.getBestCmap(), face["glyf"]
    dot = glyf[cmap[0x00B7]]
    dot.recalcBounds(glyf)
    cy = (dot.yMin + dot.yMax) / 2.0
    assert face["hmtx"][cmap[0x00B7]][0] == 360
    assert 372 <= cy <= 380, cy
    assert {face["hmtx"][cmap[cp]][0] for cp in (32, 160)} == {pair.SPACE_ADVANCE}


def check_drawings(font, han, path=None):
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
    check_tone_vowels(font, path)
    check_shared_marks(font)
    cap, e, acute = (font["glyf"][cmap[ord(c)]] for c in "Heé")
    assert cap.yMin == pair.RISE
    assert e.yMin == acute.yMin and acute.yMax > e.yMax


def check_latin(path):
    check_shaping(path)
    face = ImageFont.truetype(str(path), 1000, layout_engine=ImageFont.Layout.RAQM)
    for s in ("AV", "To", "Wa", "MiaoYan"):
        assert face.getlength(s) < face.getlength(s, features=["-kern"]), s
    for s in ("自A", "A己", "自，己"):
        assert face.getlength(s) == face.getlength(s, features=["-kern"]), s
    for s in ("：“", "。”", "？”"):
        assert face.getlength(s) < face.getlength(s, features=["-kern"]), s
    assert face.getlength("fi") < face.getlength("fi", features=["-liga"])
    check_serif_gaps(face, ("Qg", "Qy", "fB", "fU", "fǐ", "fï"))
    assert face.getlength("1") < face.getlength("0")
    assert len({face.getlength(c, features=["tnum"]) for c in "0123456789"}) == 1


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        home.build(out=work)
        pair.build(out=work)
        font = check_archive(work)
        check_drawings(font, TTFont(work / "home.ttf"), work / f"{pair.PS_NAME}.ttf")
        if features.check("raqm"):
            check_latin(work / f"{pair.PS_NAME}.ttf")
        print(
            f"Verified {len(font.getBestCmap())} bilingual code points and OFL package."
        )
