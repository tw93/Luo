"""Verify local website trials with native humanist Latin and unmodified code font."""

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import build_kai_home as home
import build_kai_site as site
from fontTools.ttLib import TTFont
from PIL import ImageFont, features
from test_kai_home import check_revision, check_shaping, outline
from test_kai_pair import (
    check_latin_position,
    check_mixed_kerning,
    check_serif_gaps,
    check_shared_marks,
    check_tone_vowels,
)

STYLES = ("Text", "Sans")


def check_bundle(folder):
    members = {"site.css", "JetBrainsMono-OFL.txt"}
    for name in ["JetBrainsMono"] + [f"LuoHome{s}" for s in STYLES]:
        members.update(f"{name}-Regular.{ext}" for ext in ("ttf", "woff2"))
    members.update(f"OFL-{style}.txt" for style in STYLES)
    css = (folder / "site.css").read_text(encoding="utf8")
    assert ".luo-text" in css and ".luo-sans" in css and ".luo-code" in css
    assert (
        ".maker-profile-heading:has(.maker-stats strong:is(.luo-text, .luo-sans)) "
        "{ flex-wrap: wrap; }" in " ".join(css.split())
    )
    with ZipFile(folder / "Luo-Home-Site.zip") as bundle:
        assert sorted(bundle.namelist()) == sorted(members)
        for name in members:
            data = bundle.read(name)
            assert data == (folder / name).read_bytes()
            if name.startswith("JetBrainsMono-"):
                assert data == (site.CACHE / name).read_bytes()
            if name.endswith(".woff2"):
                assert f'url("./{name}")' in css
                family = TTFont(folder / name)["name"].getDebugName(1)
                assert f'font-family: "{family}"' in css
    raw = TTFont(folder / "JetBrainsMono-Regular.ttf")
    assert {raw["hmtx"][raw.getBestCmap()[cp]][0] for cp in range(32, 127)} == {600}


def check_zero_and_distinction(face):
    cmap, glyf = face.getBestCmap(), face["glyf"]

    def ink_width(c):
        g = glyf[cmap[ord(c)]]
        g.recalcBounds(glyf)
        return g.xMax - g.xMin

    # O stays wider than 0, and 0 is a clean open prose zero (2 contours, no dot/slash).
    assert ink_width("O") >= ink_width("0") + 80
    assert glyf[cmap[ord("0")]].numberOfContours == 2
    assert ink_width("i") < ink_width("n") < ink_width("M")


def check_face(folder, style, han):
    path = folder / f"LuoHome{style}-Regular.ttf"
    face, web = TTFont(path), TTFont(path.with_suffix(".woff2"))
    spec = site.FACE_SPECS[style]
    license_text = (folder / f"OFL-{style}.txt").read_text(encoding="utf8")
    assert (site.CACHE / spec["ofl"]).read_text(encoding="utf8") in license_text
    assert han["name"].getDebugName(0) in license_text
    for font in (face, web):
        check_revision(font)
        assert font["name"].getDebugName(1) == f"Luo Home {style}"
        assert font["name"].getDebugName(6) == path.stem
        assert font["name"].getDebugName(13) == license_text
        assert not font["post"].isFixedPitch
        assert font["OS/2"].usWinAscent >= font["head"].yMax
        assert font["OS/2"].usWinDescent >= -font["head"].yMin
    cmap = face.getBestCmap()
    assert cmap == web.getBestCmap()
    assert set(range(32, 127)) | set(map(ord, "éñüā£¥€")) <= cmap.keys()
    assert {cp for cp in cmap if cp >= 0x3000} == han.getBestCmap().keys()
    for cp in cmap:
        char = chr(cp)
        assert outline(face, char) == outline(web, char), char
        if cp in han.getBestCmap():
            assert outline(face, char) == outline(han, char), char
    for tag in ("hmtx", "vmtx", "GDEF", "GPOS", "GSUB"):
        assert face.getTableData(tag) == web.getTableData(tag), tag
    for name in face.getGlyphOrder():
        glyph = face["glyf"][name]
        if glyph.numberOfContours:
            assert face["hmtx"][name][1] == glyph.xMin, name
            assert face["vmtx"][name] == (1000, (1000 - glyph.yMax + glyph.yMin) // 2)
    check_mixed_kerning(face)
    check_latin_position(face)
    check_tone_vowels(face, path)
    check_shared_marks(face)
    check_zero_and_distinction(face)
    if features.check("raqm"):
        check_shaping(path)
        f = ImageFont.truetype(str(path), 1000, layout_engine=ImageFont.Layout.RAQM)
        for text in ("AV", "To", "Wa", "MiaoYan"):
            assert f.getlength(text) < f.getlength(text, features=["-kern"]), text
        assert f.getlength("i") < f.getlength("n") < f.getlength("M")
        assert len({f.getlength(c) for c in "0123456789"}) == 1
        assert f.getlength("自A己") == f.getlength("自A己", features=["-kern"])
        for seq in ("：“", "。”", "？”"):
            assert f.getlength(seq) < f.getlength(seq, features=["-kern"]), seq
        # Verify clean inter-letter separation on historically fragile pairs.
        check_serif_gaps(
            f, ("ry", "fy", "yw", "ww", "RA", "Vb", "fB", "fU"), maximum=120
        )


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        home.build(out=work)
        site.build(out=work)
        check_bundle(work)
        for style in STYLES:
            check_face(work, style, TTFont(work / "home.ttf"))
    print(
        "Verified Newsreader Text, Source Sans 3, JetBrains Mono code, and 1em Han."
    )
