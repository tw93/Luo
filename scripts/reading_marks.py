"""Reading punctuation drawn on the 2048-unit grid of the pinned base font."""

from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.misc.transform import Transform


def draw(f, m, c, items):
    n = m.get(ord(c))
    if n is None:
        return
    p = TTGlyphPen(None)
    for path, t in items:
        parse_path(path, TransformPen(Cu2QuPen(p, 1.1), t))
    g = p.glyph()
    g.recalcBounds(f["glyf"])
    f["glyf"][n] = g
    f["hmtx"][n] = (f["hmtx"][n][0], g.xMin)


def dot(x, y, r):
    return (
        "M -100 5 Q -98 75 -24 99 Q 35 106 85 42 Q 125 -16 63 -78 Q 10 -126 -56 -76 Q -98 -40 -100 5 Z",
        Transform(r / 100, 0, 0, r / 100, x, y),
    )


def oval(x, y, r, inner=False):
    p = "M-100 0 C-100 55 -55 100 0 100 C55 100 100 55 100 0 C100 -55 55 -100 0 -100 C-55 -100 -100 -55 -100 0 Z"
    return p, Transform((-1 if inner else 1) * r / 100, 0, 0, r / 100, x, y)


def fit_reading_marks(f):
    """Keep the fitted advances, including on diagnostic subsets."""
    m = f.getBestCmap()
    if f["head"].unitsPerEm != 2048:
        raise ValueError("Reading punctuation requires a 2048-unit drawing grid")

    def fit_box(c, sx, sy, tx, ty):
        if ord(c) not in m:
            return
        n = m[ord(c)]
        g = f["glyf"][n]
        x0 = (g.xMin + g.xMax) / 2
        y0 = (g.yMin + g.yMax) / 2
        for i, (x, y) in enumerate(g.coordinates):
            g.coordinates[i] = round(tx + (x - x0) * sx), round(ty + (y - y0) * sy)
        g.recalcBounds(f["glyf"])
        f["hmtx"][n] = (f["hmtx"][n][0], g.xMin)

    q = "M243 1200 C333 1436 526 1540 721 1540 C964 1540 1114 1402 1114 1193 C1114 1005 1009 924 857 803 C727 702 688 637 676 440 L545 423 C531 685 583 774 743 931 C859 1047 912 1117 912 1230 C912 1352 833 1413 713 1413 C557 1413 474 1318 420 1125 L378 1109 L253 1160 Z"
    draw(f, m, "？", [(q, Transform()), dot(608, 108, 112)])
    draw(
        f,
        m,
        "！",
        [
            (
                "M 354 1511 L 519 1540 Q 559 1536 555 1498 L 516 439 L 391 420 Z",
                Transform(),
            ),
            dot(454, 108, 112),
        ],
    )
    draw(f, m, "。", [oval(469, 125, 220), oval(469, 125, 119, True)])
    draw(f, m, "：", [dot(423, 103, 106), dot(423, 870, 106)])
    comma = "M265 -139 Q406 -20 397 12 Q280 24 278 130 Q278 229 393 232 Q539 226 536 72 Q526 -76 312 -201 Z"
    draw(f, m, "，", [(comma, Transform())])
    draw(f, m, "；", [(comma, Transform(1, 0, 0, 1, 15, 0)), dot(423, 870, 106)])
    draw(
        f,
        m,
        "、",
        [
            (
                "M236 305 L274 338 Q507 259 617 94 Q674 -11 589 -68 Q523 -108 470 -19 Q398 120 236 305 Z",
                Transform(),
            )
        ],
    )
    draw(f, m, "·", [oval(369, 778, 132)])
    draw(f, m, "•", [oval(451, 778, 200)])
    draw(f, m, "…", [oval(x, 778, 103) for x in (341, 1024, 1707)])
    for c in "“”‘’":
        if ord(c) not in m:
            continue
        k = 2 if c in "“”" else 1
        opening = c in "“‘"
        width = f["hmtx"][m[ord(c)]][0]
        draw(
            f,
            m,
            c,
            [
                (
                    comma,
                    Transform(-0.88, 0, 0, -0.88, width + 120 - i * 300, 1502)
                    if opening
                    else Transform(0.88, 0, 0, 0.88, -120 + i * 300, 1493),
                )
                for i in range(k)
            ],
        )
    for c in "（）《》〈〉【】〔〕「」":
        if ord(c) not in m:
            continue
        g = f["glyf"][m[ord(c)]]
        left = c in "（《〈【〔「"
        s = 0.84 if c in "【】" else 0.94
        x = f["hmtx"][m[ord(c)]][0] - 154 if left else 154
        fit_box(
            c,
            s,
            0.958,
            x + (-1 if left else 1) * s * (g.xMax - g.xMin) / 2,
            777 if c not in "「」" else (992 if left else 563),
        )
    draw(f, m, "\u2014", [("M-6 716 L-6 840 L2054 840 L2054 716 Z", Transform())])
    for c in "『』":
        outer = "M 579 325 L 579 1639 L 1157 1639 L 1157 1341 L 881 1341 L 881 325 Z"
        inner = "M 665 412 L 795 412 L 795 1425 L 1072 1425 L 1072 1554 L 665 1554 Z"
        tr = Transform() if c == "『" else Transform(-1, 0, 0, -1, 1311, 1556)
        draw(f, m, c, [(outer, tr), (inner, tr)])
    fit_box("～", 0.96, 0.91, 1024, 778)
