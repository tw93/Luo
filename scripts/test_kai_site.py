"""Verify local website trials, mixed-run spacing, and unmodified code fonts."""

import re
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import build_kai_home as home
import build_kai_site as site
from fontTools.ttLib import TTFont
from PIL import ImageFont, features
from test_kai_home import check_revision, check_shaping, outline, proof_mask
from test_kai_pair import (
    check_latin_position,
    check_mixed_kerning,
    check_serif_gaps,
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
    # At 320 px Faberon's stats must move together before 万 wraps by itself.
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


def check_reading_spacing(face):
    cmap = face.getBestCmap()

    def width(char):
        return face["hmtx"][cmap[ord(char)]][0]

    # Curly apostrophes in contractions should fit within one pixel of
    # the straight apostrophe at 16 px. Double quotes stay wider.
    assert width("‘") == width("’") == width("‚")
    assert abs(width("’") - width("'")) <= 62
    assert width("’") < width("“") == width("”") < width("0")
    assert width("ì") == width("í") == width("i")
    for a, b in ("ÇC", "çc", "şs", "ŞS", "¡!", "¿?"):
        assert width(a) == width(b), a
    assert width("\u2001") == 1000 and width("\u200b") == 0
    # The raised marks touch in Ĵĥ and ĵl if given the base advances.
    for cp, name in cmap.items():
        char = chr(cp)
        if cp < 0x3000 and char.isalpha():
            glyph = face["glyf"][name]
            assert 0 <= glyph.xMin < glyph.xMax <= width(char), char


def check_sans_letters(path, face):
    def ink_width(c):
        g = face["glyf"][face.getBestCmap()[ord(c)]]
        return g.xMax - g.xMin

    # O needs its own silhouette even when the dot in 0 is hard to see.
    assert ink_width("O") >= ink_width("0") + 40
    assert ink_width("i") < ink_width("l") < ink_width("I")
    # Sample the three stems below the arches. Scaling the entire centre
    # of m to open its counters also thickens its middle stem.
    mask = proof_mask(ImageFont.truetype(str(path), 1000), "m")
    row = mask.crop((0, 610, 1000, 611)).tobytes()
    stems = [len(run) for run in re.findall(b"\xff+", row)]
    assert len(stems) == 3 and max(stems) - min(stems) <= 5, stems


def check_face(folder, style, han):
    path = folder / f"LuoHome{style}-Regular.ttf"
    face, web = TTFont(path), TTFont(path.with_suffix(".woff2"))
    source = "STIX" if style == "Text" else "JetBrainsMono"
    license_text = (folder / f"OFL-{style}.txt").read_text(encoding="utf8")
    assert (site.CACHE / f"{source}-OFL.txt").read_text(encoding="utf8") in license_text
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
    check_tone_vowels(face)
    # Keep both kinds of word space consistent across the two site faces.
    assert {face["hmtx"][cmap[cp]][0] for cp in (32, 160)} == {222}
    if style == "Sans":
        check_sans_letters(path, face)
        check_reading_spacing(face)
    if features.check("raqm"):
        check_shaping(path)
        f = ImageFont.truetype(str(path), 1000, layout_engine=ImageFont.Layout.RAQM)
        for text in ("AV", "Tw93", "MiaoYan"):
            assert f.getlength(text) < f.getlength(text, features=["-kern"]), text
        assert f.getlength("ǍV") == f.getlength("ÁV")
        assert f.getlength("i") < f.getlength("n") < f.getlength("M")
        assert f.getlength("ué") == f.getlength("üe")
        assert len({f.getlength(c) for c in "0123456789"}) == 1
        assert f.getlength("自A己") == f.getlength("自A己", features=["-kern"])
        if style == "Sans":
            # The 320 px homepage has a 280 px line at the normal 16 px.
            assert f.getlength("星体各循其轨，Mole 安静照看 Mac 的日常") * 0.016 <= 280
            # Keep 照看 together on the second line of the 26 px heading.
            assert f.getlength("Yado iPhone 端，反过来照") * 0.026 > 280
        else:
            # very, Spotify, Technology and Playwright all occur on the sites.
            check_serif_gaps(f, ("ry", "fy", "gy", "yw", "ww", "RA", "RÁ", "Vb", "fǐ"))
            # The slightly heavier serif still has to fit the original cards.
            assert f.getlength("基于 Rust 开发，轻量高效，性能优于") * 0.015 <= 234
        card = "Mac、iPhone 和 iPad 上的原生 Markdown 笔记本，"
        assert f.getlength(card) * 0.015 <= 335
        assert f.getlength("Markdown 转 Word") * 0.015 <= 134


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        home.build(out=work)
        site.build(out=work)
        check_bundle(work)
        for style in STYLES:
            check_face(work, style, TTFont(work / "home.ttf"))
    print("Verified both website proof faces and the JetBrains Mono originals.")
