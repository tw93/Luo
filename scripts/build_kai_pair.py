"""Build Luo Home, the optional bilingual proof. Never read or replace dist/."""

import hashlib
import urllib.request
from pathlib import Path
from tempfile import TemporaryDirectory
from unicodedata import normalize
from zipfile import ZIP_DEFLATED, ZipFile

import build_kai_home as home
from fontTools.fontBuilder import FontBuilder
from fontTools.merge import Merger
from fontTools.otlLib.builder import buildLookup, buildPairPosGlyphs, buildValue
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables import otTables
from fontTools.ttLib.tables._g_l_y_f import SCALED_COMPONENT_OFFSET
from fontTools.varLib.featureVars import sortFeatureList
from fontTools.varLib.instancer import instantiateVariableFont

# Literata 3.103, upright, SIL OFL 1.1. Pin both the source and the outlines
# whose component transforms and metrics the baseline adjustment assumes.
SOURCE = (
    "https://raw.githubusercontent.com/google/fonts/"
    "d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/literata/"
    "Literata%5Bopsz%2Cwght%5D.ttf"
)
SHA256 = "b41138c9373112f32abb589cc22e8674b06ed4048b0c513be922bdd26f274440"
AXES = {"opsz": 16, "wght": 390}
LATIN_EM = 910
RISE = 54
SPACE_ADVANCE = 245
FAMILY = "Luo Home"
PS_NAME = "LuoHome-Regular"
OUT = home.OUT / "bilingual"

# Compress redundant trailing space when fullwidth Chinese punctuation meets
# curly quotes in mixed reading text (e.g. 歌曰：“桂棹……”客有).
QUOTE_PUNCT_KERN = {
    "：“": -240,
    "；“": -220,
    "，“": -200,
    "。“": -220,
    "、“": -180,
    "！”": -220,
    "？”": -180,
    "。”": -240,
    "，”": -220,
    "“《": -160,
    "“「": -160,
    "“（": -160,
    "》”": -160,
    "」”": -160,
    "）”": -160,
}

# Extra clearance in the fitted em, on top of the source kerning. The
# overhang of f meets high marks and capitals, Q's tail meets descenders.
LITERATA_KERN = (
    ("f", "BDEFHIKLNPRÐÞ", 28),
    ("f", "U17", 50),
    ("f", "VWXYþ", 66),
    ("f", "īï", 99),
    ("f", "ǐìî", 63),
    ("Q", "gy", 98),
    ("Q", "pþ", 22),
    ("ï", "VY", 38),
    ("x", "ø", 20),
)

CSS = f'''@font-face {{
  font-family: "{FAMILY}";
  src: url("./{PS_NAME}.woff2") format("woff2");
  font-style: normal;
  font-weight: 400;
  font-display: swap;
}}

/* Apply to individual text blocks. Keep the original stack for missing Han. */
.luo-home {{
  font-family: "{FAMILY}", var(--luo-fallback, Charter, Georgia, "Songti SC", serif) !important;
  font-synthesis: none;
  font-kerning: normal !important;
  letter-spacing: normal !important;
  text-wrap-style: pretty !important;
}}

/* Optional for a short mixed-language introduction. */
.luo-home.luo-lead {{
  word-break: keep-all !important;
  overflow-wrap: break-word !important;
  text-wrap-style: balance !important;
}}
'''


def pinned_file(cache, url, digest):
    if not cache.exists():
        with urllib.request.urlopen(url, timeout=45) as response:
            data = response.read()
    else:
        data = cache.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected contents for pinned font source {cache.name}")
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(data)
    return cache


def source(directory=home.OUT):
    return pinned_file(directory / "Literata-3.103.ttf", SOURCE, SHA256)


def subset_latin(font, *, code_ligatures=True):
    opts = Options()
    opts.hinting = False
    opts.notdef_outline = True
    opts.drop_tables += ["vhea", "vmtx", "STAT", "DSIG"]
    opts.layout_scripts = ["DFLT", "latn"]
    opts.layout_features += ["lnum", "onum", "pnum", "tnum", "zero"]
    if not code_ligatures:
        opts.layout_features = [tag for tag in opts.layout_features if tag != "calt"]
    subset = Subsetter(options=opts)
    # Include Latin accents, combining marks, common punctuation, numbers,
    # currencies and math signs. Chinese punctuation belongs to the Kai study.
    subset.populate(
        unicodes=[
            cp
            for cp in font.getBestCmap()
            if 0x20 <= cp <= 0x7E
            or 0xA0 <= cp <= 0x24F
            or 0x300 <= cp <= 0x36F
            or 0x1E00 <= cp <= 0x1EFF
            or 0x2000 <= cp <= 0x21FF
            or cp in (0x2212, 0x2248, 0x2260, 0x2264, 0x2265)
        ]
    )
    subset.subset(font)


def fit_latin(font, em, rise):
    # Scale the outlines, advances and GPOS together, then return to the Han em.
    scale_upem(font, em)
    font["head"].unitsPerEm = 1000
    # Shift each leaf once. The four scaled dots in STIX Two Text need the
    # remaining fraction of the shift in their component offsets.
    for name in font.getGlyphOrder():
        glyph = font["glyf"][name]
        if glyph.isComposite():
            for component in glyph.components:
                if hasattr(component, "transform"):
                    if (
                        component.transform[1][0]
                        or component.flags & SCALED_COMPONENT_OFFSET
                    ):
                        raise ValueError(f"Unsupported Latin component in {name}")
                    component.y += round((1 - component.transform[1][1]) * rise)
        elif glyph.numberOfContours:
            glyph.coordinates.translate((0, rise))
    # Instancing and scaling round outlines and bearings separately. Derive
    # each bearing from the finished drawing, including composite accents.
    for name in font.getGlyphOrder():
        glyph = font["glyf"][name]
        if glyph.numberOfContours:
            glyph.recalcBounds(font["glyf"])
            font["hmtx"][name] = (font["hmtx"][name][0], glyph.xMin)
    align_shared_marks(font)
    for cp in (32, 160):
        if cp in font.getBestCmap():
            font["hmtx"][font.getBestCmap()[cp]] = (SPACE_ADVANCE, 0)
    return font


def align_shared_marks(font):
    """Centre the middle dot on the Han visual midline (y=376) with clean rhythm."""
    cmap, glyf = font.getBestCmap(), font["glyf"]
    if 0x00B7 not in cmap:
        return
    name = cmap[0x00B7]
    glyph = glyf[name]
    if not glyph.numberOfContours:
        return
    glyph.recalcBounds(glyf)
    advance = 360
    dx = round(advance / 2.0 - (glyph.xMin + glyph.xMax) / 2.0)
    dy = round(376.0 - (glyph.yMin + glyph.yMax) / 2.0)
    if glyph.isComposite():
        for component in glyph.components:
            component.x += dx
            component.y += dy
    else:
        glyph.coordinates.translate((dx, dy))
    glyph.recalcBounds(glyf)
    font["hmtx"][name] = (advance, glyph.xMin)


def serif_pairs(font, groups):
    # Keep the same spacing on accented bases (RA, RÁ, RǍ). A rule
    # specific to a particular mark, such as fǐ, applies only to that form.
    forms = {}
    for cp in font.getBestCmap():
        char = chr(cp)
        base = normalize("NFD", char)[0]
        forms.setdefault(base, []).append(char)

    def expand(bases):
        return [c for base in bases for c in forms.get(base, base)]

    return {
        a + b: gap
        for left, right, gap in groups
        for a in expand(left)
        for b in expand(right)
    }


def kern_letters(font, adjustments):
    gpos = font["GPOS"].table
    cmap = font.getBestCmap()
    pairs = {
        (cmap[ord(a)], cmap[ord(b)]): (buildValue({"XAdvance": v}), None)
        for (a, b), v in adjustments.items()
    }
    lookup = buildLookup(buildPairPosGlyphs(pairs, font.getReverseGlyphMap()))
    index = len(gpos.LookupList.Lookup)
    gpos.LookupList.Lookup.append(lookup)
    features = gpos.FeatureList.FeatureRecord
    existing = [r.Feature for r in features if r.FeatureTag == "kern"]
    if existing:
        for feature in existing:
            feature.LookupListIndex.append(index)
        return
    # The proportional JetBrains study needs a new kern feature alongside
    # the existing mark and mkmk lookups.
    record = otTables.FeatureRecord()
    record.FeatureTag = "kern"
    record.Feature = otTables.Feature()
    record.Feature.FeatureParams = None
    record.Feature.LookupListIndex = [index]
    features.append(record)
    for script in gpos.ScriptList.ScriptRecord:
        script.Script.DefaultLangSys.FeatureIndex.append(len(features) - 1)
    sortFeatureList(gpos)


def latin_proof(path):
    font = TTFont(path)
    subset_latin(font)
    instantiateVariableFont(font, AXES, inplace=True)
    fit_latin(font, LATIN_EM, RISE)
    kern_letters(font, serif_pairs(font, LITERATA_KERN))
    return font


def identify(
    font,
    copyright,
    license_text,
    *,
    family=FAMILY,
    ps_name=PS_NAME,
    rise=RISE,
    latin_name="Literata 3.103",
):
    name = font["name"]
    name.names.clear()
    for key, value in {
        0: copyright,
        1: family,
        2: "Regular",
        3: f"{home.REVISION:.3f};LUO;{ps_name}",
        4: family,
        5: f"Version {home.REVISION:.3f}",
        6: ps_name,
        10: f"Original Luo Home Kai drawings with adapted Latin from {latin_name}.",
        13: license_text,
        14: "https://openfontlicense.org/",
    }.items():
        name.setName(value, key, 3, 1, 1033)
    font["head"].fontRevision = home.REVISION
    os2 = font["OS/2"]
    os2.achVendID = "LUO "
    os2.fsType = 0
    os2.usWeightClass = 400
    os2.fsSelection = 0xC0  # REGULAR | USE_TYPO_METRICS
    # Centre a natural line on the study's 375-unit visual centre. Reserve
    # additional Win bounds for stacked accents without changing line spacing.
    hhea = font["hhea"]
    hhea.ascent = os2.sTypoAscender = 1000
    hhea.descent = os2.sTypoDescender = -250
    hhea.lineGap = os2.sTypoLineGap = 0
    glyphs = font["glyf"]
    cmap = font.getBestCmap()
    os2.sCapHeight = glyphs[cmap[ord("H")]].yMax
    os2.sxHeight = glyphs[cmap[ord("x")]].yMax
    os2.yStrikeoutPosition += rise
    font["post"].underlinePosition += rise
    # Without explicit vertical metrics HarfBuzz uses the taller mixed line
    # for vertical advance too. Preserve the one-em, ink-centred Home grid.
    vertical = {}
    em = font["head"].unitsPerEm
    os2.usWinAscent, os2.usWinDescent = hhea.ascent, -hhea.descent
    for name in font.getGlyphOrder():
        glyph = glyphs[name]
        top, bottom = getattr(glyph, "yMax", 0), getattr(glyph, "yMin", 0)
        os2.usWinAscent = max(os2.usWinAscent, top)
        os2.usWinDescent = max(os2.usWinDescent, -bottom)
        vertical[name] = (em, (em - (top - bottom)) // 2)
    builder = FontBuilder(font=font)
    builder.setupVerticalMetrics(vertical)
    builder.setupVerticalHeader(ascent=em // 2, descent=-em // 2, caretSlopeRun=1)
    os2.recalcUnicodeRanges(font)
    os2.recalcCodePageRanges(font)


def share_kerning(font):
    # CoreText may shape a Latin-led mixed run with the Latin script alone.
    # The default feature contains disjoint Latin and Han pair lookups. Use
    # both within either script, without adding any cross-script pairs.
    gpos = font["GPOS"].table
    features = gpos.FeatureList.FeatureRecord
    scripts = {r.ScriptTag: r.Script for r in gpos.ScriptList.ScriptRecord}
    default = scripts["DFLT"].DefaultLangSys
    both = next(i for i in default.FeatureIndex if features[i].FeatureTag == "kern")
    for script in scripts.values():
        for language in [script.DefaultLangSys] + [
            r.LangSys for r in script.LangSysRecord
        ]:
            if language:
                language.FeatureIndex = [
                    both if features[i].FeatureTag == "kern" else i
                    for i in language.FeatureIndex
                ]


def merge_pair(work, latin):
    han = TTFont(work / "home.ttf")
    if han.getBestCmap().keys() & latin.getBestCmap().keys():
        raise ValueError("Conflicting homepage and Latin coverage")
    latin.save(work / "latin.ttf")
    font = Merger().merge([str(work / f"{part}.ttf") for part in ("latin", "home")])
    cmap = font.getBestCmap()
    cross = {
        k: v
        for k, v in QUOTE_PUNCT_KERN.items()
        if ord(k[0]) in cmap and ord(k[1]) in cmap
    }
    if cross:
        kern_letters(font, cross)
    # The merger appends the shared default features after mark. Reorder the
    # records by tag while remapping each language's feature indices.
    sortFeatureList(font["GPOS"].table)
    share_kerning(font)
    return font


def build(out=OUT, cache=home.OUT):
    latin = latin_proof(source(cache))
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        # Build from drawings every time. An earlier home.ttf may be a page
        # extract with missing characters or borrowed outlines.
        home.build(out=work)
        han = TTFont(work / "home.ttf")
        copyright = "\n".join(f["name"].getDebugName(0) for f in (han, latin))
        ofl = (home.ROOT / "OFL.txt").read_text(encoding="utf-8")
        license_text = copyright + "\n\n" + ofl[ofl.index("This Font Software") :]
        font = merge_pair(work, latin)
    identify(font, copyright, license_text)
    out.mkdir(parents=True, exist_ok=True)
    ttf = out / f"{PS_NAME}.ttf"
    web = ttf.with_suffix(".woff2")
    font.save(ttf)
    font.flavor = "woff2"
    font.save(web)
    (out / "OFL.txt").write_text(license_text, encoding="utf-8")
    (out / "home.css").write_text(CSS, encoding="utf-8")
    with ZipFile(out / "Luo-Home.zip", "w", compression=ZIP_DEFLATED) as bundle:
        for entry in (ttf, web, out / "OFL.txt", out / "home.css"):
            bundle.write(entry, entry.name)
    print(f"{FAMILY}: {len(font.getBestCmap())} code points, {out / 'Luo-Home.zip'}")


if __name__ == "__main__":
    build()
