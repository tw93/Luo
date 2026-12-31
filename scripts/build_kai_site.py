"""Build local Luo Home Text and Sans studies for titles, prose and code."""

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import build_kai_home as home
import build_kai_pair as pair
from fontTools.otlLib.builder import buildLookup, buildPairPosGlyphs, buildValue
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables
from fontTools.ttLib.tables._g_l_y_f import USE_MY_METRICS
from fontTools.varLib.featureVars import sortFeatureList
from fontTools.varLib.instancer import instantiateVariableFont

OUT = home.OUT / "site"
CACHE = home.OUT / "site-sources"
STIX = (
    "https://raw.githubusercontent.com/google/fonts/"
    "d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/stixtwotext/"
)
JET = "https://raw.githubusercontent.com/JetBrains/JetBrainsMono/v2.304/"
# The side bearings and the edits below are for these exact drawings.
SOURCES = {
    "STIXTwoText.ttf": (
        STIX + "STIXTwoText%5Bwght%5D.ttf",
        "7962b8b7811e6a896c9a91a0bccbb5241047770eb24d4997c5cb5fe21d5c0df2",
    ),
    "STIX-OFL.txt": (
        STIX + "OFL.txt",
        "62c0967a997b9691326d35b1f90baf085a557327b711618bc4161325ce1bb1b2",
    ),
    "JetBrainsMono-Regular.ttf": (
        JET + "fonts/ttf/JetBrainsMono-Regular.ttf",
        "a0bf60ef0f83c5ed4d7a75d45838548b1f6873372dfac88f71804491898d138f",
    ),
    "JetBrainsMono-Regular.woff2": (
        JET + "fonts/webfonts/JetBrainsMono-Regular.woff2",
        "a9cb1cd82332b23a47e3a1239d25d13c86d16c4220695e34b243effa999f45f2",
    ),
    "JetBrainsMono-OFL.txt": (
        JET + "OFL.txt",
        "30f0c136e3c88e422d0791acd97238870f9054a9729bc34cf2ff0d4ed8cac4ad",
    ),
}

# X positions after fitting the 1000-unit JetBrains design to an 880-unit em.
# Shorten the horizontal terminals without thinning vertical strokes.
TERMINALS = {
    "dotlessi": {75: 151, 92: 172, 488: 419},
    "uni0237": {75: 165, 79: 145},
    "l": {26: 124, 484: 391},
    "t": {41: 87, 458: 401, 453: 396},
    "f": {48: 91, 466: 415},
    "I": {92: 130, 436: 398},
}

# Left and right white space measured from the finished ink bounds.
# fmt: off
BEARINGS = {
    '!': (64, 64), "'": (48, 48), '"': (48, 48), ',': (38, 62), '.': (62, 62), ':': (72, 72),
    ';': (52, 68), '@': (47, 47), 'A': (21, 21), 'B': (71, 54), 'D': (71, 58),
    'E': (69, 48), 'F': (69, 28), 'G': (56, 56), 'H': (76, 76), 'I': (48, 48),
    'K': (62, 24), 'L': (67, 21), 'M': (61, 61), 'N': (70, 70), 'O': (65, 65),
    'P': (65, 41), 'R': (73, 37), 'S': (48, 48), 'T': (24, 24), 'U': (68, 68),
    'V': (19, 19), 'W': (21, 21), 'X': (22, 22), 'Y': (18, 18), 'Z': (41, 41),
    'a': (46, 56), 'b': (68, 55), 'c': (56, 43), 'd': (55, 68), 'e': (57, 49),
    'f': (30, 14), 'h': (65, 65), 'i': (36, 36), 'j': (26, 67), 'k': (60, 28),
    'l': (38, 41), 'm': (58, 54), 'n': (64, 62), 'o': (58, 58), 'p': (67, 55),
    'q': (55, 67), 'r': (58, 26), 's': (42, 42), 't': (29, 39), 'u': (60, 60),
    'v': (20, 20), 'w': (24, 24), 'x': (20, 20), 'y': (23, 22), 'z': (36, 36),
}
KERN = {
    'A.': -3, 'AI': -21, 'AT': -45, 'AV': -53, 'AW': -37, 'Ag': -9,
    'Ap': -6, 'Av': -28, 'Ca': -8, 'Fa': -26, 'Fo': -18, 'Ka': -18,
    'Ku': -13, 'LT': -47, 'Ma': -9, 'Mi': -11, 'PA': -36, 'Pa': -30,
    'T.': -64, 'Ta': -52, 'Te': -52, 'Th': -6, 'Ti': -19, 'To': -53,
    'Tr': -40, 'Tu': -40, 'Tw': -32, 'Ty': -31, 'V.': -55, 'Va': -45,
    'Ve': -39, 'Wa': -34, 'We': -34, 'Wh': -12, 'Wi': -18, 'Wo': -33,
    'Y.': -68, 'Ya': -65, 'Ye': -65, 'Yo': -65, 'Yu': -50, 'oY': -28,
    'ra': -10, 're': -14, 'rk': -8, 'ro': -15, 'rt': -14, 'ry': -24,
    'w.': -20, 'y.': -24,
}
# fmt: on


def shape_letters(glyf):
    for name, ends in TERMINALS.items():
        points = glyf[name].coordinates
        for i, (x, y) in enumerate(points):
            points[i] = ends.get(x, x), y
    # Open the counters of M and m by moving the outer stems as units.
    # Give W and w wider diagonals around the original 528-unit cell centre.
    for name in "MmWw":
        points = glyf[name].coordinates
        for i, (x, y) in enumerate(points):
            if name == "M":
                dx = -66 if x <= 180 else 66 if x >= 348 else 0
            elif name == "m":
                dx = -56 if x <= 146 else 56 if x >= 396 else round((x - 264) * 0.45)
            else:
                dx = round((x - 264) * 0.206)
            points[i] = x + dx, y


def space_letters(font):
    glyf, metrics, cmap = font["glyf"], font["hmtx"], font.getBestCmap()
    letters = {cmap[cp]: chr(cp) for cp in range(33, 127) if not chr(cp).isdigit()}
    letters.update(dotlessi="i", uni0237="j")
    # The closing apostrophe inherits the low quote's metrics in this font.
    for marks, base in (
        ("‘’‚‛", "'"),
        ("“”„‟", '"'),
        ("¡", "!"),
        ("¿", "?"),
        ("Ç", "C"),
        ("ç", "c"),
        ("Ş", "S"),
        ("ş", "s"),
    ):
        letters.update({cmap[ord(c)]: base for c in marks})
    alphabet = {name for cp, name in cmap.items() if chr(cp).isalpha()}
    shifts = {}

    def place(name):
        if name in shifts:
            return shifts[name]
        glyph = glyf[name]
        advance = metrics[name][0]
        dx = 0
        base = None
        if glyph.isComposite():
            # Undo each component's shift before measuring the whole drawing.
            for part in glyph.components:
                part.x -= place(part.glyphName)
                if part.flags & USE_MY_METRICS:
                    base = part
                    dx = shifts[part.glyphName]
                    advance = metrics[part.glyphName][0]
        if glyph.numberOfContours:
            glyph.recalcBounds(glyf)
            if base is None and name in letters:
                left, right = BEARINGS.get(letters[name], (56, 56))
                dx = left - glyph.xMin
                advance = glyph.xMax + dx + right
            # Keep a base's advance unless an accent would run into its
            # neighbour. A wider composite must own its TrueType metrics.
            if name in alphabet:
                left = max(0, 14 - glyph.xMin - dx)
                right = max(0, glyph.xMax + dx + 14 - advance)
                if left or right:
                    dx += left
                    advance += left + right
                    if base:
                        base.flags &= ~USE_MY_METRICS
            if glyph.isComposite():
                for part in glyph.components:
                    part.x += dx
            else:
                glyph.coordinates.translate((dx, 0))
            glyph.recalcBounds(glyf)
            metrics[name] = advance, glyph.xMin
        shifts[name] = dx
        return dx

    for name in font.getGlyphOrder():
        place(name)
    for cp in (32, 160):
        metrics[cmap[cp]] = 222, 0
    metrics[cmap[0x2001]] = 1000, 0
    metrics[cmap[0x200B]] = 0, 0
    # Decomposed accents use GPOS anchors in the base glyph's coordinate system.
    for lookup in font["GPOS"].table.LookupList.Lookup:
        if lookup.LookupType == 4:
            for table in lookup.SubTable:
                for name, record in zip(
                    table.BaseCoverage.glyphs, table.BaseArray.BaseRecord
                ):
                    for anchor in record.BaseAnchor:
                        if anchor:
                            anchor.XCoordinate += shifts[name]


def kern_letters(font):
    # Retain the mark and mkmk lookups from the source.
    gpos = font["GPOS"].table
    cmap = font.getBestCmap()
    pairs = {
        (cmap[ord(a)], cmap[ord(b)]): (buildValue({"XAdvance": v}), None)
        for (a, b), v in KERN.items()
    }
    lookup = buildLookup(buildPairPosGlyphs(pairs, font.getReverseGlyphMap()))
    gpos.LookupList.Lookup.append(lookup)
    record = otTables.FeatureRecord()
    record.FeatureTag = "kern"
    record.Feature = otTables.Feature()
    record.Feature.FeatureParams = None
    record.Feature.LookupListIndex = [len(gpos.LookupList.Lookup) - 1]
    gpos.FeatureList.FeatureRecord.append(record)
    for script in gpos.ScriptList.ScriptRecord:
        script.Script.DefaultLangSys.FeatureIndex.append(
            len(gpos.FeatureList.FeatureRecord) - 1
        )
    sortFeatureList(gpos)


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


def make_face(work, sources, style):
    serif = style == "Text"
    font = TTFont(sources["STIXTwoText.ttf" if serif else "JetBrainsMono-Regular.ttf"])
    ofl = sources["STIX-OFL.txt" if serif else "JetBrainsMono-OFL.txt"].read_text(
        encoding="utf8"
    )
    trademark = font["name"].getDebugName(7)
    pair.subset_latin(font, code_ligatures=serif)
    if serif:
        instantiateVariableFont(font, {"wght": 400}, inplace=True)
        rise = 60
        pair.fit_latin(font, 1000, rise)
    else:
        rise = 66
        pair.fit_latin(font, 880, rise)
        shape_letters(font["glyf"])
        space_letters(font)
        kern_letters(font)
        font["post"].isFixedPitch = 0
        font["OS/2"].panose.bProportion = 3
    merged = pair.merge_pair(work, font)
    share_kerning(merged)
    han_notice = TTFont(work / "home.ttf")["name"].getDebugName(0)
    pair.identify(
        merged,
        han_notice + "\n" + ofl.splitlines()[0],
        han_notice + "\n" + ofl,
        family=f"Luo Home {style}",
        ps_name=f"LuoHome{style}-Regular",
        rise=rise,
        latin_name="STIX Two Text 2.13" if serif else "JetBrains Mono 2.304",
    )
    if trademark:
        merged["name"].setName(trademark, 7, 3, 1, 1033)
    merged["OS/2"].recalcAvgCharWidth(merged)
    return merged


def stylesheet():
    families = (
        ("Luo Home Text", "LuoHomeText-Regular"),
        ("Luo Home Sans", "LuoHomeSans-Regular"),
        ("JetBrains Mono", "JetBrainsMono-Regular"),
    )
    faces = [
        f'''@font-face {{
  font-family: "{family}";
  src: url("./{name}.woff2") format("woff2");
  font-style: normal;
  font-weight: 400;
  font-display: swap;
}}'''
        for family, name in families
    ]
    return (
        "\n\n".join(faces)
        + """

/* Keep the site's Latin wordmark. Use these classes on its Han span,
   individual text blocks or their short introductions. */
.luo-text, .luo-sans {
  font-family: "Luo Home Text", var(--luo-fallback, Charter, Georgia, "Songti SC", serif) !important;
  font-kerning: normal !important;
  font-synthesis: none;
  letter-spacing: normal !important;
  text-wrap-style: pretty !important;
}
.luo-sans {
  font-family: "Luo Home Sans", var(--luo-fallback, system-ui, sans-serif) !important;
}
:is(.luo-text, .luo-sans).luo-lead {
  word-break: keep-all !important;
  overflow-wrap: break-word !important;
  text-wrap-style: balance !important;
}
/* Let the stats move below the name before a unit wraps on its own. */
.maker-profile-heading:has(.maker-stats strong:is(.luo-text, .luo-sans)) {
  flex-wrap: wrap;
}
.luo-code, :is(.luo-text, .luo-sans) :is(pre, code, kbd, samp) {
  font-family: "JetBrains Mono", Menlo, Consolas, monospace !important;
  letter-spacing: normal !important;
  font-variant-ligatures: none;
  font-synthesis: none;
}
"""
    )


def build(out=OUT, cache=CACHE):
    sources = {
        name: pair.pinned_file(cache / name, *src) for name, src in SOURCES.items()
    }
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        home.build(out=work)
        # The two reading faces share the exact same independently drawn Han.
        files = {}
        for style in ("Text", "Sans"):
            font = make_face(work, sources, style)
            name = font["name"].getDebugName(6)
            for fmt in ("ttf", "woff2"):
                target = work / f"{name}.{fmt}"
                font.flavor = None if fmt == "ttf" else fmt
                font.save(target)
                files[target.name] = target.read_bytes()
            files[f"OFL-{style}.txt"] = font["name"].getDebugName(13).encode("utf8")
        # Use the original, unmodified JetBrains font for code.
        for name, path in sources.items():
            if name.startswith("JetBrainsMono-"):
                files[name] = path.read_bytes()
        files["site.css"] = stylesheet().encode("utf8")
        out.mkdir(parents=True, exist_ok=True)
        archive = out / "Luo-Home-Site.zip"
        with ZipFile(archive, "w", compression=ZIP_DEFLATED) as bundle:
            for name, data in files.items():
                (out / name).write_bytes(data)
                bundle.writestr(name, data)
        print(f"Luo Home Text, Sans and JetBrains Mono: {archive}")


if __name__ == "__main__":
    build()
