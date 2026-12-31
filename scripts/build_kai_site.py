"""Build local Luo Home Text and Sans studies with refined humanist Latin and code."""

from copy import copy, deepcopy
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import build_kai_home as home
import build_kai_pair as pair
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = home.OUT / "site"
CACHE = home.OUT / "site-sources"
GFONTS = (
    "https://raw.githubusercontent.com/google/fonts/"
    "d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/"
)
JET = "https://raw.githubusercontent.com/JetBrains/JetBrainsMono/v2.304/"
# Pinned SIL OFL 1.1 sources: literary Newsreader serif, warm humanist
# Source Sans 3, and unmodified JetBrains Mono for code.
SOURCES = {
    "Newsreader.ttf": (
        GFONTS + "newsreader/Newsreader%5Bopsz%2Cwght%5D.ttf",
        "8a08d13f8a6c0d51be379a60af84f945f65369a67e509ee3c3bdcc421254d7c1",
    ),
    "Newsreader-OFL.txt": (
        GFONTS + "newsreader/OFL.txt",
        "fdfad38143ec470553cae82a1e45320bdd1b9ec70415d37bd0171051d8a4ded8",
    ),
    "SourceSans3.ttf": (
        GFONTS + "sourcesans3/SourceSans3%5Bwght%5D.ttf",
        "042fe2cc0b933e328410d7acbd0aa6a1873dca5aef81875f4bc214b08825c7b9",
    ),
    "SourceSans3-OFL.txt": (
        GFONTS + "sourcesans3/OFL.txt",
        "09746787287a289323b0ec3cff4d1a4a801331b82b7207c1e186f5d26619a392",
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

# Newsreader at opsz=14, wght=410 already clears almost every pair cleanly;
# give RA and gy a subtle 12-14 unit cushion so serifs never crowd.
NEWSREADER_KERN = (
    ("R", "A", 14),
    ("g", "y", 12),
)

FACE_SPECS = {
    "Text": {
        "ttf": "Newsreader.ttf",
        "ofl": "Newsreader-OFL.txt",
        "axes": {"opsz": 14, "wght": 410},
        "em": 950,
        "rise": 52,
        "latin_name": "Newsreader",
        "kern": NEWSREADER_KERN,
    },
    "Sans": {
        "ttf": "SourceSans3.ttf",
        "ofl": "SourceSans3-OFL.txt",
        "axes": {"wght": 400},
        "em": 963,
        "rise": 54,
        "latin_name": "Source Sans 3",
        "kern": (),
    },
}


def complete_tone_vowels(font):
    """Compose missing Pinyin tone vowels from this face's own letters and marks."""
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
        if "GPOS" not in font:
            return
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

    for base, vowels, tones in (("ü", "ūúǔù", "ǖǘǚǜ"), ("Ü", "ŪÚǓÙ", "ǕǗǙǛ")):
        for source, target in zip(vowels, tones):
            if ord(target) not in cmap:
                drawing = deepcopy(glyph(base))
                mark = copy(glyph(source).components[-1])
                mark.y += (
                    drawing.yMax - glyf[drawing.components[0].glyphName].yMax + 18
                )
                drawing.components.append(mark)
                add(target, base, drawing)
    font.getReverseGlyphMap(rebuild=True)


def make_face(work, sources, style):
    spec = FACE_SPECS[style]
    font = TTFont(sources[spec["ttf"]])
    ofl = sources[spec["ofl"]].read_text(encoding="utf8")
    trademark = font["name"].getDebugName(7)
    pair.subset_latin(font, code_ligatures=True)
    instantiateVariableFont(font, spec["axes"], inplace=True)
    pair.fit_latin(font, spec["em"], spec["rise"])
    complete_tone_vowels(font)
    if spec["kern"]:
        pair.kern_letters(font, pair.serif_pairs(font, spec["kern"]))
    font["post"].isFixedPitch = 0
    font["OS/2"].panose.bProportion = 3
    merged = pair.merge_pair(work, font)
    han_notice = TTFont(work / "home.ttf")["name"].getDebugName(0)
    pair.identify(
        merged,
        han_notice + "\n" + ofl.splitlines()[0],
        han_notice + "\n" + ofl,
        family=f"Luo Home {style}",
        ps_name=f"LuoHome{style}-Regular",
        rise=spec["rise"],
        latin_name=spec["latin_name"],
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
        work = home.Path(tmp)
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
