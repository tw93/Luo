"""Build compact, self-hosted SIL OFL 1.1 Latin companion web fonts for the Luo specimen site.

Keeps dist/Luo-Regular.{ttf,woff2} strictly CJK-only while giving index.html and proof/a4.html
crisp, cross-platform Newsreader (editorial serif), Source Sans 3 (humanist UI sans) and
JetBrains Mono (code) with calibrated optical scale.
"""

from pathlib import Path

import build_kai_pair as pair
import build_kai_site as site
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "fonts"
CACHE = site.CACHE

# Basic Latin + Latin-1 + Pinyin tone vowels + common typography symbols.
LATIN_UNICODES = (
    list(range(0x0020, 0x007F))
    + [0x00A0, 0x00A9, 0x00B7, 0x00D7, 0x00F7]
    + [ord(c) for c in "āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜĀÁǍÀĒÉĚÈĪÍǏÌŌÓǑÒŪÚǓÙǕǗǙǛüÜéèêëàâäñç"]
    + [0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0x2192]
)


def align_vertical_metrics(font: TTFont, rise_em: float):
    """Shift outlines gently in Y and match Luo's 0.928 / -0.244 vertical box."""
    upm = font["head"].unitsPerEm
    dy = round(upm * rise_em)
    if dy:
        glyf = font["glyf"]
        glyph_set = font.getGlyphSet()
        for name in font.getGlyphOrder():
            g = glyf[name]
            if g.numberOfContours == 0:
                continue
            if g.isComposite():
                for comp in g.components:
                    comp.y = getattr(comp, "y", 0) + dy
                g.recalcBounds(glyf)
            else:
                pen = TTGlyphPen(glyph_set)
                tpen = TransformPen(pen, (1, 0, 0, 1, 0, dy))
                glyph_set[name].draw(tpen)
                glyf[name] = pen.glyph()
                glyf[name].recalcBounds(glyf)
    asc = round(upm * 0.928)
    desc = -round(upm * 0.244)
    font["hhea"].ascent = asc
    font["hhea"].descent = desc
    font["hhea"].lineGap = 0
    os2 = font["OS/2"]
    os2.sTypoAscender = asc
    os2.sTypoDescender = desc
    os2.sTypoLineGap = 0
    os2.usWinAscent = asc
    os2.usWinDescent = abs(desc)
    os2.fsSelection |= 1 << 7  # USE_TYPO_METRICS


def subset_web(
    src: Path,
    axes: dict | None,
    out_woff2: Path,
    *,
    is_mono: bool = False,
    rise_em: float = 0.0,
):
    font = TTFont(src)
    if axes:
        instantiateVariableFont(font, axes, inplace=True)
    opts = Options()
    opts.flavor = "woff2"
    opts.hinting = False
    opts.drop_tables += ["vhea", "vmtx", "STAT", "DSIG"]
    opts.layout_features = ["kern", "liga", "tnum", "lnum"]
    if is_mono:
        opts.layout_features = ["tnum", "zero"]
    sub = Subsetter(options=opts)
    sub.populate(unicodes=LATIN_UNICODES)
    sub.subset(font)
    if not is_mono:
        align_vertical_metrics(font, rise_em)
    out_woff2.parent.mkdir(parents=True, exist_ok=True)
    font.save(out_woff2)
    print(f"[latin-web] {out_woff2.relative_to(ROOT)} ({out_woff2.stat().st_size:,} B)")


def main():
    sources = {
        name: pair.pinned_file(CACHE / name, *spec)
        for name, spec in site.SOURCES.items()
    }
    subset_web(
        sources["Newsreader.ttf"],
        {"opsz": 14, "wght": 410},
        OUT / "Newsreader-Luo.woff2",
        rise_em=0.032,
    )
    subset_web(
        sources["SourceSans3.ttf"],
        {"wght": 400},
        OUT / "SourceSans3-Luo.woff2",
        rise_em=0.034,
    )
    subset_web(
        sources["SourceSans3.ttf"],
        {"wght": 500},
        OUT / "SourceSans3-Medium-Luo.woff2",
        rise_em=0.034,
    )
    subset_web(
        sources["JetBrainsMono-Regular.ttf"],
        None,
        OUT / "JetBrainsMono-Luo.woff2",
        is_mono=True,
    )
    ofl_parts = [
        sources["Newsreader-OFL.txt"].read_text(encoding="utf-8"),
        sources["SourceSans3-OFL.txt"].read_text(encoding="utf-8"),
        sources["JetBrainsMono-OFL.txt"].read_text(encoding="utf-8"),
    ]
    (OUT / "OFL-Latin.txt").write_text("\n\n---\n\n".join(ofl_parts), encoding="utf-8")
    print(f"[latin-web] wrote {(OUT / 'OFL-Latin.txt').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
