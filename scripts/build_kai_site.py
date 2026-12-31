"""Build local Luo Home Text and Sans studies for titles, prose and code."""

from copy import copy, deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import build_kai_home as home
import build_kai_pair as pair
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import USE_MY_METRICS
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

# STIX at 430. Separate the tips at x-height (very, Spotify, www), then
# the descenders, capitals and accents. Leave the GSUB ligatures intact.
STIX_KERN = (
    ("gr", "vwy", 31),
    ("f", "vwy", 42),
    ("vwy", "vwy", 56),
    ("vwy", "x", 30),
    ("x", "vwxy", 29),
    ("Rx", "AX", 29),
    ("R", "x", 33),
    ("VWY", "VWY", 36),
    ("V", "bþ", 23),
    ("VY", "ǐ", 32),
    ("g", "j", 62),
    ("qQ", "j", 94),
    ("f", "BDEFHIKLMNPRÐÞ", 63),
    ("f", "TUX", 78),
    ("f", "VWY", 104),
    ("f", "Z", 29),
    ("f", "ī", 62),
    ("f", "ǐïþ", 97),
    ("fhlmn", "Æ", 25),
    ("kxAKRX", "Æ", 45),
    ("FJNUX", "ï", 38),
    ("ï", "VWY", 28),
    ("ï", "ï", 46),
    ("Y", "ë", 28),
)

# X positions after fitting the 1000-unit JetBrains design to an 880-unit em.
# Shorten the horizontal terminals without thinning vertical strokes.
TERMINALS = {
    "dotlessi": {75: 191, 92: 191, 488: 381},
    "uni0237": {75: 201, 79: 156},
    "l": {26: 155, 484: 360},
    "t": {41: 87, 458: 401, 453: 396},
    "f": {48: 91, 466: 415},
    "I": {92: 142, 436: 386},
}

# Left and right white space measured from the finished ink bounds.
# fmt: off
BEARINGS = {
    '!': (64, 64), "'": (48, 48), '"': (48, 48), ',': (38, 62), '.': (62, 62), ':': (72, 72),
    ';': (52, 68), '@': (47, 47), 'A': (21, 21), 'B': (71, 54), 'C': (53, 48),
    'D': (66, 50), 'E': (69, 48), 'F': (69, 28), 'G': (56, 56), 'H': (68, 68),
    'I': (60, 60), 'K': (62, 24), 'L': (67, 21), 'M': (58, 57), 'N': (64, 64), 'O': (52, 52),
    'P': (65, 41), 'R': (73, 37), 'S': (48, 48), 'T': (24, 24), 'U': (68, 68),
    'V': (19, 19), 'W': (21, 21), 'X': (22, 22), 'Y': (18, 18), 'Z': (41, 41),
    'a': (46, 56), 'b': (68, 55), 'c': (56, 43), 'd': (55, 68), 'e': (57, 49),
    'f': (30, 14), 'g': (55, 65), 'h': (65, 65), 'i': (60, 60), 'j': (32, 60), 'k': (60, 28),
    'l': (45, 38), 'm': (58, 54), 'n': (64, 62), 'o': (58, 58), 'p': (67, 55),
    'q': (55, 67), 'r': (60, 36), 's': (42, 42), 't': (29, 39), 'u': (60, 60),
    'v': (20, 20), 'w': (24, 24), 'x': (20, 20), 'y': (23, 22), 'z': (36, 36),
}
KERN = {
    'A.': -3, 'AI': -21, 'AT': -45, 'AV': -53, 'AW': -37, 'Ag': -9,
    'Ap': -6, 'Av': -28, 'Ca': -8, 'Fa': -26, 'Fo': -18, 'Ka': -18,
    'Ku': -13, 'LT': -47, 'Ma': -9, 'Mi': -11, 'PA': -36, 'Pa': -30,
    'SV': -18, 'T.': -64, 'Ta': -52, 'Te': -52, 'Th': -6, 'Ti': -19, 'To': -53,
    'Tr': -40, 'Tu': -40, 'Tw': -32, 'Ty': -31, 'V.': -55, 'VG': -21, 'Va': -45,
    'Ve': -39, 'Wa': -34, 'We': -34, 'Wh': -12, 'Wi': -18, 'Wo': -33,
    'Y.': -68, 'Ya': -65, 'Ye': -65, 'Yo': -65, 'Yu': -50, 'oY': -28,
    'ra': -10, 're': -14, 'rk': -8, 'ro': -15,
    'w.': -20, 'y.': -24,
}
# fmt: on


def complete_tone_vowels(font):
    """Compose missing Pinyin vowels from this face's own letters and marks."""
    cmap, glyf = font.getBestCmap(), font["glyf"]
    metrics = font["hmtx"]

    def glyph(c):
        return glyf[cmap[ord(c)]]

    def add(char, base, drawing):
        name = f"uni{ord(char):04X}"
        src = cmap[ord(base)]
        drawing.recalcBounds(glyf)
        glyf[name] = drawing
        metrics[name] = metrics[src][0], drawing.xMin
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[ord(char)] = name
        # In STIX, ǍV and ÁV should use the same class pair.
        for lookup in font["GPOS"].table.LookupList.Lookup:
            if lookup.LookupType != 2:
                continue
            for subtable in lookup.SubTable:
                if subtable.Format != 2:
                    continue
                if src in subtable.Coverage.glyphs:
                    subtable.Coverage.glyphs.append(name)
                for group in (subtable.ClassDef1, subtable.ClassDef2):
                    if src in group.classDefs:
                        group.classDefs[name] = group.classDefs[src]

    # Copy an acute vowel to keep the original anchor and the dotless i.
    # The e pair supplies the offset between acute and caron in each case.
    for vowels, carons, acute_e, caron_e in (
        ("áíóú", "ǎǐǒǔ", "é", "ě"),
        ("ÁÍÓÚ", "ǍǏǑǓ", "É", "Ě"),
    ):
        caron = glyph(caron_e).components[-1]
        dx = caron.x - glyph(acute_e).components[-1].x
        for base, target in zip(vowels, carons):
            if ord(target) not in cmap:
                drawing = deepcopy(glyph(base))
                accent = drawing.components[-1]
                accent.glyphName = caron.glyphName
                accent.x += dx
                add(target, base, drawing)

    # Raise the upper mark by the height of the dieresis, preserving
    # the gap the same mark had above the plain u.
    for base, vowels, tones in (("ü", "ūúǔù", "ǖǘǚǜ"), ("Ü", "ŪÚǓÙ", "ǕǗǙǛ")):
        for source, target in zip(vowels, tones):
            if ord(target) not in cmap:
                drawing = deepcopy(glyph(base))
                mark = copy(glyph(source).components[-1])
                mark.y += drawing.yMax - glyf[drawing.components[0].glyphName].yMax
                drawing.components.append(mark)
                add(target, base, drawing)
    # Subsetting cached the glyph IDs before these vowels existed. Pair
    # coverage has to be sorted by the extended glyph order.
    font.getReverseGlyphMap(rebuild=True)


def reading_r(baseline):
    # An open shoulder with a cut terminal. Keep the upright and the
    # accent centre of the source, but stop short of a second downstroke.
    pen = TTGlyphPen(None)
    pen.moveTo((99, 0))
    pen.lineTo((99, 484))
    pen.lineTo((178, 484))
    pen.lineTo((178, 388))
    pen.qCurveTo((212, 493), (308, 493))
    pen.qCurveTo((366, 493), (403, 459))
    pen.lineTo((366, 395))
    pen.qCurveTo((338, 421), (292, 421))
    pen.qCurveTo((178, 421), (178, 292))
    pen.lineTo((178, 0))
    pen.closePath()
    glyph = pen.glyph()
    glyph.coordinates.translate((0, baseline))
    return glyph


def shape_letters(glyf):
    glyf["r"] = reading_r(glyf["r"].yMin)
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
                # Leave the centre almost fixed. Its 66-unit stem becomes
                # 76 units, close to the two 74-unit uprights.
                spread = min(56, max(0, abs(x - 264) - 23) // 2)
                dx = -spread if x < 264 else spread
            else:
                dx = round((x - 264) * 0.206)
            points[i] = x + dx, y
    # A capital O should have more room than a tabular zero. Move the
    # sides together with their inner contours, tapering at the centre.
    # Ç is a separate drawing. The other accents inherit their base.
    for names, spread in (("OQ", 33), (("C", "Ccedilla", "D", "G", "H", "N", "U"), 24)):
        for name in names:
            points = glyf[name].coordinates
            for i, (x, y) in enumerate(points):
                dx = round(spread * max(-1, min(1, (x - 264) / 100)))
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


def make_face(work, sources, style):
    serif = style == "Text"
    font = TTFont(sources["STIXTwoText.ttf" if serif else "JetBrainsMono-Regular.ttf"])
    ofl = sources["STIX-OFL.txt" if serif else "JetBrainsMono-OFL.txt"].read_text(
        encoding="utf8"
    )
    trademark = font["name"].getDebugName(7)
    pair.subset_latin(font, code_ligatures=serif)
    if serif:
        instantiateVariableFont(font, {"wght": 430}, inplace=True)
        rise = 80
        # Weight 430 gains about 1% in running width across the homepage
        # vocabulary. Fit the whole Latin design including its pair values.
        pair.fit_latin(font, 990, rise)
    else:
        rise = 78
        pair.fit_latin(font, 880, rise)
    complete_tone_vowels(font)
    if serif:
        pair.kern_letters(font, pair.serif_pairs(font, STIX_KERN))
    else:
        shape_letters(font["glyf"])
        space_letters(font)
        pair.kern_letters(font, KERN)
        font["post"].isFixedPitch = 0
        font["OS/2"].panose.bProportion = 3
    # Keep the same pause between Han and Latin in either reading face.
    # The original serif space can push a 15 px line beyond its 348 px card.
    for cp in (32, 160):
        font["hmtx"][font.getBestCmap()[cp]] = 222, 0
    merged = pair.merge_pair(work, font)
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
