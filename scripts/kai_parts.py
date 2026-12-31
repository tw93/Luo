"""Reusable components, with optical sizes chosen by the enclosing character."""

from kai_strokes import (
    dot,
    frame,
    gate,
    h,
    hook,
    ink,
    level,
    lift,
    n,
    p,
    path,
    rail,
    rise,
    stem,
    sweep,
    turn,
    v,
)


def hand(x=4, r=36, y=6, b=95, w=7.4):
    c = (x + r) * 0.5 + 1
    return ink(
        h(x, y + 20, r, 6.3),
        hook(c, y, b, w, 14),
        rise(x - 1, y + 59, r + 1, y + 37, 8),
    )


def person(x=4, r=33):
    return ink(p(r - 4, 7, x, 53, 8, 0.08), v((x + r) * 0.5 + 2, 32, 95, 7.8, 0.4))


def earth(x=4, r=35):
    c = (x + r) * 0.5
    return ink(
        v(c, 9, 70, 7.6, 0.3, "flat"),
        h(x, 32, r, 6.15),
        rise(x - 0.7, 80, r + 1, 60, 8),
    )


def jade(x=4, r=37):
    c = (x + r) / 2 + 0.9
    return ink(
        h(x, 15, r),
        stem(c, 19, 72, 7.25),
        h(x + 2, 40, r - 1, 5.75),
        rise(x - 0.7, 82, r + 1, 62, 8),
    )


def house_lid(shift=0):
    """Full-width 宀 above the open lower halves of 家, 安 and 室."""
    return ink(
        dot(42.3 + shift, 3.8, 51.4 + shift, 13.6, 7.9),
        path(
            "12.8 14.5 L14.9 15 Q17.2 25 12.1 30.1 L9.9 30.9 L6.3 28.1 L6.1 25.4 Q10.8 21 12.8 14.5"
        ),
        path(
            "13.3 17.4 L81.2 17.4 L86.1 15.5 L87.7 16.2 L94.4 21.7 L93.6 23.5 L80.6 30 L79.7 29.4 L83.3 23 L13.5 23"
        ),
    )


def lid(x=6, y=4, r=93, b=31, t=6):
    m = (x + r) / 2
    return ink(
        dot(m - 7, y, m + 2, y + 10, 8.2),
        path(
            f"{x + 6.6} {y + 10.8} Q{x + 7.2} {y + 8.6} {x + 8.9} {y + 11.3} Q{x + 12} {b - 5} {x + 6.6} {b - 0.1} Q{x + 4.7} {b + 1.55} {x + 1.2} {b - 0.9} Q{x - 1.4} {b - 3.1} {x + 1.05} {b - 5.9} Q{x + 5.3} {y + 17} {x + 6.6} {y + 11}"
        ),
        path(
            f"{x + 7.4} {y + 13.43} L{r - 9.5} {y + 13.43} L{r - 7} {y + 12} Q{r - 5.8} {y + 11.5} {r - 4.5} {y + 12.6} L{r + 0.7} {y + 17.4} Q{r + 2.4} {y + 18.9} {r + 0.5} {y + 20.3} L{r - 11.7} {b - 0.6} Q{r - 14} {b + 0.9} {r - 13} {b - 1.7} L{r - 9.8} {y + 13.43 + t} L{x + 7.6} {y + 13.43 + t}"
        ),
    )


def tree(x=4, r=38):
    c = (x + r) / 2 + 0.5
    return ink(
        h(x, 28, r),
        v(c, 5, 95, 7.5, 0.15),
        p(c - 1, 33, x - 1, 72, 7, 0.08),
        dot(c + 1, 41, r - 1, 56, 7.35),
    )


def grain(x=3, r=39):
    c = (x + r) / 2 + 0.5
    return ink(
        flat_fall(r - 5, 9, x + 2, 20, 7),
        v(c, 14, 94, 7.55, 0.15),
        h(x, 33, r, 6),
        p(c - 1, 38, x, 75, 7, 0.1),
        dot(c + 2.2, 44.4, r - 1.2, 58.4, 7.7),
    )


def silk(x=4, r=36):
    return ink(
        path(
            f"{r - 14} 5 Q{r - 13} 3 {r - 10} 4.5 Q{r - 4} 7.4 {r - 6} 10 L{x + 8} 36 L{r - 9} 35 L{r - 12} 40 L{x + 5} 44 Q{x + 2} 45 {x} 37 Q{x + 8} 27 {r - 14} 5"
        ),
        path(
            f"{r - 8} 26 Q{r - 7} 24 {r - 4.5} 25.2 Q{r + 1.9} 28.6 {r} 31 Q{r - 9} 45 {x + 10} 59 L{r - 1} 55 Q{r + 1.4} 55 {r - 0.3} 57.4 L{x + 6} 68 Q{x + 3} 69 {x + 0.5} 61 Q{x + 10} 51 {r - 8} 26"
        ),
        rise(x - 0.5, 91, r + 1, 71, 8.1),
    )


def page(x=37, y=11, r=95, b=95):
    z = (x + r) / 2
    return ink(
        h(x, y, r),
        p(z, y + 4, z - 7, y + 21, 8, 0.02),
        v(x + 12, y + 18, b - 27, 7.65, 0.5, "cut"),
        turn(x + 12, y + 19, r - 12, b - 28, 7.75, 6, 0, True),
        sweep(z, y + 30, x, b - 0.25, 8.1),
        dot(z + 4, b - 23, r - 1, b - 3, 8.3),
    )


def ax(x=41, r=96):
    """斤."""
    return ink(
        flat_fall(r - 11, 10, x + 10, 23, 8.3),
        sweep(x + 13, 20, x - 5, 91, 7.75),
        h(x + 11, 39, r, 6.5),
        v(r - 17, 41, 95, 7.9, 0.15),
    )


def stick(x, y, r, b, w=7.5, t=6):
    """立."""
    c = (x + r) / 2
    return ink(
        dot(c - 7, y, c + 2, y + 12, 7.9),
        h(x + 3, y + 17, r - 4, t),
        dot(x + 10, y + 28, c - 7, b - 10, 7.8),
        p(r - 12, y + 29, c + 5, b - 10, w, 0.084),
        h(x, b - t, r, t + 0.4),
    )


def meet(x=40, y=10, r=94, b=95):
    c = (x + r) / 2
    return ink(
        v(x + 8, y, b - 30, 7.5, 0.25, "cut"),
        turn(x + 8, y + 1, r - 9, b - 31, 7.8, 6.3, 0, True),
        sweep(c, y + 13, x - 3, b, 7.8),
        lift(c + 4, b - 45, r, b - 3, 7.3, 15),
    )


def attack(x=44, y=5, r=96, b=95):
    return ink(
        p(x + 16, y + 2, x - 3, 46, 7.85, 0.08),
        h(x + 10, y + 19, r, 6.4),
        p(r - 12, y + 24, x - 9, b, 8.3, 0.23),
        n(x + 6, y + 31, r, b - 2, 8.65, 0.15),
    )


def knife(x=71, r=94):
    return ink(v(x, 16, 70, 7.3, 0.2, "cut"), hook(r - 4, 5, 95, 7.9, 16))


def inches(x=39, r=96):
    return ink(
        h(x, 29, r, 6.35), hook(r - 18, 6, 95, 8, 17), dot(x + 7, 43, x + 21, 65, 8)
    )


def walk(x=5, r=95):
    """辶."""
    return ink(
        dot(x + 7, 8, x + 22, 23, 8.7),
        path(
            f"{x} 35.75 L{x + 17} 35.75 L{x + 20} 34.5 Q{x + 21} 34 {x + 22} 35 L{x + 26} 39 L{x + 14} 55 Q{x + 33} 64 {x + 23} 76 L{x + 16} 75 Q{x + 23} 66 {x + 9} 59 L{x + 8} 55.2 L{x + 16} 42.25 L{x + 3.5} 42.25 Q{x + 1} 42.5 {x} 36"
        ),
        path(
            f"{x - 1} 84 Q{x + 11} 74 {x + 20} 71 Q{x + 25} 70 {x + 36} 76 C{x + 46} 81.6 {r - 21} 83.1 {r - 0.5} 82 Q{r + 2.3} 82 {r + 0.3} 84 L{r - 6} 91.4 Q{r - 8} 93.2 {r - 12} 93 C{x + 43} 91.5 {x + 30} 76.3 {x + 21} 77.1 Q{x + 16} 77.5 {x + 7} 92 Q{x + 5.5} 93 {x - 1} 84"
        ),
    )


def stone(x=3, r=39):
    return ink(
        h(x, 14, r, 6.3),
        p(x + 17, 19, x, 64, 7.7, 0.11),
        frame(x + 7, 43, r - 3, 81, w=6.5, t=5.9, inset=0.75),
    )


def girl(x=4, y=6, r=44, b=94):
    return ink(
        path(
            f"{x + 21} {y + 1} Q{x + 22} {y - 1} {x + 25} {y} Q{x + 31} {y + 2} {x + 29} {y + 6} L{x + 11} {b - 31} L{x + 4} {b - 33} Q{x + 16} {y + 22} {x + 21} {y + 1}"
        ),
        path(
            f"{x} {y + 25.75} L{r - 9} {y + 25.75} Q{r - 5} {y + 25} {r} {y + 29} Q{r - 7} {b - 13} {x + 2} {b + 0.4} Q{x - 1} {b + 1.3} {x + 0.6} {b - 0.8} Q{r - 14} {b - 22} {r - 9} {y + 32.4} L{x + 4} {y + 32.4} Q{x + 1} {y + 33} {x} {y + 26}"
        ),
        dot(x + 5, b - 36, r - 2, b - 10, 7.65),
    )


def heart(x=10, y=68, r=93, b=94, *, first=None):
    c = (x + r) / 2
    return ink(
        first or dot(x + 9, y + 5, x, b - 4, 7.3),
        dot(c - 9, y, c + 4, y + 10, 7.3),
        path(
            f"{x + 19} {y + 4} Q{x + 18} {y + 2} {x + 22} {y + 3} L{x + 27} {y + 5} Q{x + 29} {b - 6} {r - 26} {b - 7.8} Q{r - 23} {b - 8} {r - 23} {b - 10} L{r - 23.3} {b - 15} Q{r - 22.8} {b - 17} {r - 21.5} {b - 15} L{r - 15} {b - 6} Q{r - 12} {b - 0.5} {r - 22} {b - 0.3} Q{x + 21} {b + 1} {x + 19} {y + 4}"
        ),
        dot(r - 15, y + 3, r, b - 6, 7.7),
    )


def water(x=4, r=29):
    return ink(
        dot(x + 7, 8, r - 1, 21, 8),
        dot(x, 34, r - 7, 46, 7.8),
        path(
            f"{x + 1} 84 Q{x + 10} 73 {r - 2} 55 Q{r} 53 {r + 0.3} 56 L{x + 11} 91 Q{x + 9} 97 {x + 1} 84"
        ),
    )


def grass(x=6, y=5, r=94, b=26):
    return ink(
        h(x, y + 7.5, r, 6.15),
        v(x + (r - x) * 0.29, y, b, 7.7, 0.6, "cut"),
        v(x + (r - x) * 0.705, y - 0.5, b - 0.4, 7.7, -0.8, "cut"),
    )


def bamboo(x=4, y=5, r=95, b=29):
    m = (x + r) / 2
    return ink(
        p(x + 18, y + 1, x, b, 8, 0.075),
        h(x + 15, y + 7, m - 3, 5.7),
        dot(x + 22, y + 11, x + 31, b - 2, 6.9),
        p(m + 11, y + 0.5, m - 5, b - 2, 7.9, 0.09),
        h(m + 8, y + 7, r, 5.7),
        dot(m + 18, y + 11, m + 28, b - 2, 7),
    )


def standing(x=36, y=5, r=96, b=95):
    """The right half of 维. Slope the upper left and open the bottom bar."""
    c = (x + r) / 2 + 2.8
    return ink(
        p(x + 16, y + 2, x - 4, y + 40, 7.7, 0.09),
        v(x + 9, y + 21, b, 7.15, 0.1, "cut"),
        dot(c - 5, y - 0.2, c + 6.6, y + 13.3, 7.4),
        stem(c, y + 21, b - 8, 6.95),
        *(
            h(x + 8, z, r - e, w)
            for z, e, w in [
                (y + 17, 1.5, 6.05),
                (y + 37, 5.3, 5.7),
                (y + 57, 5, 5.7),
                (b - 10, 0, 6.2),
            ]
        ),
    )


def plate(x=5, y=65, r=95, b=92):
    u = x + 11
    z = r - 11
    return ink(
        v(u, y, b - 3, 7.1, 0.5, "flat"),
        turn(u, y + 1, z, b - 3, 7.3, 5.65, -0.75, True),
        stem(u + (z - u) * 0.334, y + 4, b - 3, 6.55),
        stem(u + (z - u) * 0.666, y + 3, b - 3, 6.55),
        h(x, b - 6, r, 6.3),
    )


def little(x=6, y=5, r=94, b=95):
    c = (x + r) / 2 + 1
    return ink(
        hook(c, y, b, 8.5, 19),
        p(x + 20, y + 31, x + 1, b - 20, 9.15, 0.084),
        dot(r - 24, y + 27, r - 2, b - 25, 9.55),
    )


def grain_box(x, y, r, b, w=7, t=5.8, side=9):
    """Shared lower element of 里, 量, 重."""
    c = (x + r) / 2
    a = y + (b - y) * 0.58
    return ink(
        frame(x + side, y, r - side, a, (y + (a - y - t) / 2,), w, t, 1.15, 2.15),
        stem(c, y + 2, b - 2, w),
        h(x + side - 1, a + (b - a) * 0.43 - t * 0.5, r - side + 1, t - 0.2),
        h(x, b - t, r, t + 0.5),
    )


def well(x=5, y=7, r=95, b=94):
    return ink(
        h(x + 7, y + 4, r - 7, 6.7),
        h(x, y + 37, r, 6.95),
        sweep(x + 27, y + 6, x + 2, b, 8.1),
        v(r - 27.2, y + 7.3, b + 0.8, 8, join=True),
    )


def speech(x=4, r=34, *, first=None):
    return ink(
        first or dot(x + 7, 7, r - 4, 21, 8.1),
        path(
            f"{x} 34.75 L{r - 10} 34.75 L{r - 7} 33 L{r - 0.7} 37 L{r - 2} 40 L{r - 2} 72 L{r + 6} 64 Q{r + 8} 63 {r + 7} 66 L{r - 5} 86 Q{r - 7} 88 {r - 12} 81 L{r - 10} 77 L{r - 10} 41.35 L{x + 4} 41.35 Q{x + 1} 41.7 {x} 35"
        ),
    )


def si(x=37, y=7, r=94, b=93, *, platform=False):
    """Flat-turning '厶' with an open middle."""
    if platform:
        # The upper part of 台 has a cut shoulder and a broad turn above 口.
        d = r - x
        return ink(
            path(
                f"{x + d * 0.39} {y + 0.7} L{x + d * 0.42} {y - 0.4} L{x + d * 0.52 + 1.2} {y + 2.6} L{x + d * 0.52 + 1.3} {y + 4.1} "
                f"Q{x + d * 0.38} {b - 23} {x + 11} {b - 10.5} L{r - 9} {b - 14} L{r - 6} {b - 9.3} "
                f"L{x + 7} {b - 2.7} L{x + 3} {b - 1.55} L{x + 1.85} {b - 2.8} L{x} {b - 9.7} "
                f"Q{x + d * 0.255} {b - 21} {x + d * 0.39} {y + 0.7}"
            ),
            path(
                f"{r - d * 0.36} {y + 14.2} L{r - d * 0.36 + 1.75} {y + 13.6} "
                f"Q{r - 3.6} {y + 22.5} {r - 0.85} {b - 10} L{r - 0.56} {b - 5.1} L{r - 2.1} {b - 3.35} L{r - 5.1} {b - 2.25} "
                f"L{r - 7.4} {b - 3.6} Q{r - 10.4} {b - 17} {r - d * 0.36} {y + 14.2}"
            ),
        )
    w = r - x
    return ink(
        path(
            f"{x + w * 0.42} {y} L{x + w * 0.59} {y + 1} Q{x + w * 0.47} {b - 20} {x + 10} {b - 10} L{r - 8} {b - 14} L{r - 6} {b - 9} L{x + 4} {b - 2} Q{x + 2} {b - 1} {x} {b - 10} Q{x + w * 0.23} {b - 20} {x + w * 0.42} {y}"
        ),
        dot(r - w * 0.34, y + (b - y) * 0.33, r - 1, b - 6, 8),
    )


def flat_fall(x, y, l, b, w=7.4):
    """A flatter entry for the first stroke of 斤, 禾 or 系."""
    m = (x + l) / 2
    z = (y + b) / 2
    return path(
        f"{x - 3.4} {y - w * 0.46} Q{x - 2.2} {y - w * 0.68} {x - 1} {y - w * 0.5} L{x + 2.65} {y + w * 0.1} Q{x + 3.8} {y + w * 0.36} {x + 1.65} {y + w * 0.44} Q{m} {z + w * 0.54} {l + 1} {b + 0.57} Q{l - 2} {b + 0.7} {l - 0.8} {b - 1.2} Q{m} {z - 0.85} {x - 3.4} {y - w * 0.46}"
    )


def thread(x, y, b, *, span=8):
    """幺."""
    return ink(
        path(
            f"{x + 11} {y} L{x + 18} {y + 3} L{x + 7} {y + 23} L{x + 15} {y + 29} L{x + 12} {y + 33} L{x - 1} {y + 26} Q{x - 3} {y + 24} {x - 1} {y + 21} Q{x + 6} {y + 12} {x + 11} {y}"
        ),
        path(
            f"{x + 19} {y + 14} L{x + 26} {y + 17} Q{x + 19} {b - 24} {x + 7} {b - 11} L{x + 22} {b - 14} L{x + 22} {b - 9} L{x + 2} {b - 3} Q{x} {b - 2} {x - 1.5} {b - 10} Q{x + 10} {b - 24} {x + 19} {y + 14}"
        ),
        dot(x + 25 - span, b - 25, x + 25, b - 4, 6.65),
    )


def sword(x, y, r, b, w=7.6):
    """Long slant hook in 成, 我, 式."""
    a = w / 2
    d = b - y
    m = (x + r) / 2
    return path(
        f"{x - a} {y + 1} Q{x - a - 0.15} {y - 1.15} {x - a + 2.25} {y - 0.4} Q{x + a + 0.15} {y + 0.5} {x + a} {y + 2.4} C{x + a + 1} {y + d * 0.5} {m - 1} {b - 24} {r - 9} {b - 12} Q{r - 7.4} {b - 10.7} {r - 7} {b - 13} L{r - 4} {b - 27} Q{r - 3} {b - 29.5} {r - 2.25} {b - 26.8} L{r - 0.3} {b - 10.5} Q{r + 1.65} {b - 3.3} {r + 0.35} {b - 0.8} Q{r - 0.95} {b + 1.7} {r - 5.5} {b - 0.5} C{x - 0.5} {b - 14.7} {x - 2.4} {y + d * 0.42} {x - a} {y + 1}"
    )


def bent(x, y, r, b, w=7.35, t=6.15, tail=15, dx=-4, join=False):
    """A hooked folding stroke, longer than a vertical hook at the heel."""
    a = w / 2
    y = level(y, r - x)
    end = r + dx
    left = f"L{x} {y + t}" if join else f"L{x + 3.5} {y + t} Q{x + 1} {y + t} {x} {y}"
    return path(
        f"{x} {y} L{r - a - 2} {y} L{r - a + 0.5} {y - 1.1} Q{r - a + 1.6} {y - 1.75} {r - a + 2.75} {y - 0.7} L{r + a + 0.5} {y + 3.2} L{r + a} {y + 5.2} Q{r + a - 1} {b - 5.5} {end - 2.5} {b - 0.8} Q{end - 5} {b + 0.8} {end - 6.4} {b - 1} L{end - tail} {b - 8.2} Q{end - tail - 2} {b - 10.1} {end - tail + 1.3} {b - 9.4} L{end - 8.2} {b - 8.7} Q{r - a - 1.4} {b - 6.5} {r - a} {y + t} {left}"
    )


def foot(x=4, r=38):
    c = (x + r) / 2 + 2.2
    return ink(
        frame(x + 3, 12, r - 2, 40, w=6.75, t=5.85, inset=0.55, foot=2),
        stem(c, 38, 77, 7),
        v(x + 6, 50, 82, 6.9, 0, "flat"),
        h(c, 54, r, 5.9),
        rise(x - 1, 90, r + 3, 70, 7.8),
    )


def head(x, y, r, b, w=8.3):
    """人字头. Keep a short shoulder above the join when there is room."""
    c = (x + r) / 2
    if b - y < 31:
        return ink(p(c + 1, y + 2, x, b, w, 0.15), n(c, y + 6, r, b - 2, w + 0.7, 0.11))
    q = (x + c) / 2 + (b - y) * 0.15
    s = (b + y) / 2 + (c - x) * 0.14
    return ink(
        path(
            f"{c - 0.29 * w} {y + 0.3} Q{c - 0.24 * w} {y - 2.1} {c + 0.025 * w} {y - 1.55} "
            f"Q{c + 0.60 * w} {y + 0.15} {c + 0.49 * w} {y + 3.3} "
            f"Q{q + 0.52 * w} {s + 0.53 * w} {x + 1.1} {b + 0.5} Q{x - 1.75} {b + 1.4} {x} {b - 0.9} "
            f"Q{q - 0.33 * w} {s - 0.25 * w} {c - 0.29 * w} {y + 0.3}"
        ),
        n(c, y + 6, r, b - 2, w + 0.7, 0.11),
    )


def sound(x=9, y=5, r=91, b=66):
    """音."""
    m = (x + r) / 2
    return ink(
        dot(m - 7.3, y - 0.2, m + 0.4, y + 7.2, 6.7),
        h(x + 7, y + 11, r - 8, 5.8),
        dot(x + 19, y + 14.5, m - 10, y + 29, 6.95),
        p(r - 19, y + 16, m + 9, y + 30, 7, 0.04),
        h(x, y + 28, r, 6.05),
        frame(
            x + 14,
            y + 39,
            r - 14,
            b,
            (y + 39 + (b - y - 44.8) / 2,),
            7.3,
            5.35,
            0.75,
            2.2,
        ),
    )


def field(x, y, r, b, w=7.25, t=5.75):
    return ink(
        frame(x, y, r, b, ((y + b - t) / 2,), w, t, 0.85, 2.2),
        stem((x + r) / 2, y + 2, b - 2, w - 0.45),
    )


def base_tree(x=5, y=56, r=95, b=95):
    m = (x + r) / 2
    return ink(
        h(x, y + 6, r, 6.15),
        v(m, y, b, 7.6),
        p(m - 5, y + 11, x, b - 2, 7.95, 0.14),
        n(m + 5, y + 11, r, b - 3, 8.55, 0.106),
    )


def hesitant(x=4, r=31):
    """Left heart radical 忄."""
    return ink(
        dot(x + 6, 31, x, 51, 6.65),
        v(x + 15, 5, 95, 7.7, 0.25),
        dot(x + 16, 24, r, 37, 6.1),
    )


def life(x=32, y=6, r=96, b=91):
    c = x + (r - x) * 0.56
    return ink(
        p(x + 17, y + 11, x, y + 44, 7.7, 0.07),
        h(x + 12, y + 21, r - 4, 6.35),
        v(c, y, b - 3, 7.85, 0, "flat"),
        h(x + 6, y + 48, r - 6, 6.25),
        h(x, b - 6.5, r, 6.7),
    )


def fork(x, y, r, b, w=7.5, *, join=False):
    """又. Keep the gap below the bar or join the diagonal deliberately."""
    start, drop, bend = (8, 5, 0.085) if join else (9, 11.35, 0.055)
    a = w / 2
    return ink(
        path(
            f"{x + 2} {y - 0.25} L{r - 8.5} {y - 0.25} L{r - 6} {y - 1.6} Q{r - 5} {y - 2.1} {r - 3.6} {y - 1} L{r + 1} {y + 3.4} Q{r - 12} {b - 11} {x + 1} {b + 0.4} Q{x - 2} {b + 1} {x - 0.15} {b - 1.4} Q{r - 19} {b - 19} {r - 2 * a - 1} {y + 6.1} L{x + 5} {y + 6.1} Q{x + 3} {y + 6.3} {x + 2} {y}"
        ),
        n(x + start, y + drop, r + 4, b - 2, w + 0.8, bend),
    )


def evening(x, y, r, b, w=7.55):
    """夂."""
    return ink(
        p(x + 18, y + 2, x - 2, y + 26, w, 0.09),
        path(
            f"{x + 13} {y + 8.75} L{r - 11} {y + 8.75} L{r - 8} {y + 7} Q{r - 7} {y + 6.6} {r - 5} {y + 8} L{r - 1} {y + 11.5} Q{r - 15} {b - 10} {x + 1} {b + 0.35} Q{x - 2} {b + 0.75} {x - 0.1} {b - 1.65} Q{r - 21} {b - 17} {r - 12} {y + 14.62} L{x + 11} {y + 14.62}"
        ),
        n(x + 12, y + 15.2, r + 3, b - 2, w + 0.75, 0.124),
    )


def top_evening(b, w):
    """Centre the crossing above the full-width bases in 备, 条 and 务."""
    return ink(
        p(35.2, 6.7, 8.3, 34.6, w, 0.095),
        path(
            f"29 14.2 L67.8 14.2 L72 12.3 L73.2 12.7 L79.7 17.3 "
            f"Q62 {b - 8.6} 6.6 {b + 0.3} Q4.1 {b + 0.8} 5.3 {b - 1.35} "
            f"Q50 {b - 13.2} 66.7 20.25 L26.3 20.25"
        ),
        path(
            f"26.3 21.1 L28.7 18.8 Q50 {b - 16.2} 93.9 {b - 8.2} "
            f"Q96 {b - 7.5} 94.1 {b - 6.1} L86.7 {b - 0.7} L84.5 {b - 0.7} "
            f"Q48 {b - 10.7} 26.3 21.1"
        ),
    )


def side_evening(x, r, b, entry, *, lift_left=1.5):
    """Narrow 夂. Lift the left tip above 口, but not above the dots in 终."""
    u = (x + r) / 2 - 7.3
    tip = b - lift_left
    return ink(
        entry,
        path(
            f"{u - 4.6} 14.9 L{r - 13.3} 14.9 L{r - 9.9} 13.4 "
            f"L{r - 8.5} 13.8 L{r - 3.3} 17.8 Q{r - 17.8} {tip - 10.4} {x + 0.5} {tip + 0.3} "
            f"Q{x - 1.7} {tip + 1} {x - 0.5} {tip - 1.4} "
            f"Q{r - 23.4} {tip - 16.9} {r - 14.1} 20.7 L{u - 7.3} 20.7"
        ),
        path(
            f"{u - 8.1} 22.2 L{u - 5.1} 19.9 Q{u + 6.5} {b - 17.9} {r + 3.2} {b - 7.9} "
            f"Q{r + 4.6} {b - 7.2} {r + 3.3} {b - 6} L{r - 3.1} {b - 0.6} "
            f"L{r - 5} {b - 0.8} Q{u + 5.3} {b - 11.4} {u - 8.1} 22.2"
        ),
    )


def flip(x, y, r, b, w=7.6):
    """彐."""
    return ink(
        turn(x, y, r, b, w, 6.25, -0.6),
        rail(x + 1, (y + b) / 2 - 2.55, r - 1, 5.95),
        rail(x, b - 6, r, 6.15),
    )


def cover(x=6, y=5, r=94, b=32):
    """冖."""
    return ink(
        path(
            f"{x + 6} {y} Q{x + 8} {y - 2} {x + 9} {y + 0.5} Q{x + 11} {b - 7} {x + 6} {b - 0.8} Q{x + 4} {b + 1} {x + 0.6} {b - 1.7} Q{x - 1.5} {b - 4} {x + 0.8} {b - 6.5} Q{x + 4} {b - 10} {x + 6} {y}"
        ),
        path(
            f"{x + 7} {y + 2.5} L{r - 10} {y + 2.5} L{r - 7} {y + 1} L{r + 1} {y + 7} L{r - 11} {b - 0.2} Q{r - 13} {b + 1.1} {r - 12.4} {b - 1.5} L{r - 9} {y + 8.82} L{x + 7} {y + 8.82}"
        ),
    )


def shell(x=9, y=6, r=91, b=94):
    """贝."""
    c = (x + r) / 2
    return ink(
        v(x + 10, y, b - 30, 7.7, 0.2, "cut"),
        turn(x + 10, y + 1, r - 10, b - 31, 7.85, 6.4, 0, True),
        sweep(c, y + 13, x - 3, b, 7.8),
        dot(c + 4, b - 26, r, b - 3, 8.3),
    )


def cliff(x=6, y=10, r=94, b=93):
    return ink(sweep(x + 13, y, x, b, 7.9), h(x + 13, y, r, 6.55))


def umbrella(x=9, y=10, r=91, b=34):
    c = (x + r) / 2
    return ink(dot(c - 7, y, c + 4, y + 10, 8.2), h(x, y + 14, r, 6.25))


def moonlight(x, y, r, b, *, tuck=False):
    """夕."""
    return ink(
        p(x + (r - x) * 0.36, y + 1, x + 1, y + (b - y) * 0.58, 7.55, 0.11),
        path(
            f"{x + (r - x) * 0.27} {y + 8.5} L{r - 10} {y + 8.5} L{r - 7} {y + 6.7} L{r - 0.6} {y + 11.1} Q{r - 20} {b - 3} {x + 0.6} {b + 0.77} Q{x - 2} {b + 1} {x - 0.15} {b - 1.43} Q{r - 26} {b - 11} {r - 12} {y + 14.65} L{x + (r - x) * 0.25} {y + 14.65}"
        ),
        dot(
            x + (r - x) * 0.27,
            y + (b - y) * 0.49,
            x + (r - x) * (0.44 if tuck else 0.47),
            y + (b - y) * (0.615 if tuck else 0.71),
            7.25,
        ),
    )


def door(x=13, y=6, r=87, b=95):
    return ink(
        dot(x + 1, y, x + 16, y + 13, 8),
        v(x, y + 18, b, 7.85, 0.55, "cut"),
        gate(x + 24, y + 5, r, b, 8.05, 6.55, 17, 0, False),
    )


def fire_dots(x=7.1, y=74, r=95, b=94, *, rise=0):
    """灬. Release the first stroke to the left. Lift the row beside a hook."""
    width, height = r - x, b - y
    scale = min(1, 0.25 + width / 94)

    def left(u, v):
        return f"{x + u * scale} {y + v * height}"

    def fall(start, span, top, foot, shoulder, heel):
        def pt(u, v):
            return f"{start + u * span * scale} {top + v * (foot - top)}"

        return path(
            f"{pt(0, 0.075)} Q{pt(-0.04, -0.045)} {pt(0.17, 0.02)} "
            f"C{pt(shoulder, 0.21)} {pt(1, 0.53)} {pt(1, 0.748)} "
            f"Q{pt(1, 0.93)} {pt(0.83, 0.969)} L{pt(heel + 0.1, 1)} "
            f"Q{pt(heel, 0.995)} {pt(heel - 0.04, 0.87)} "
            f"Q{pt(heel - 0.18, 0.46)} {pt(0, 0.075)}"
        )

    return ink(
        path(
            f"{left(7.7, 0.05)} Q{left(8.1, -0.02)} {left(9.8, 0)} L{left(13.7, 0.15)} "
            f"Q{left(14.5, 0.21)} {left(12.9, 0.405)} Q{left(9.6, 0.785)} {left(0.95, 1)} "
            f"L{left(0, 0.923)} Q{left(6.07, 0.54)} {left(7.7, 0.05)}"
        ),
        fall(
            x + width * 0.32,
            7.85,
            y + height * 0.14,
            b - height * 0.055 - rise * 0.25,
            0.82,
            0.23,
        ),
        fall(
            x + width * 0.546,
            12,
            y + height * 0.09,
            b - height * 0.025 - rise * 0.55,
            0.67,
            0.48,
        ),
        fall(r - 17.7 * scale, 17.7, y + height * 0.02, b - rise, 0.60, 0.615),
    )


def altar(x=4, r=41, cloth=False):
    c = (x + r) / 2 + 0.5
    return ink(
        dot(x + 10, 7, c + 5, 19, 7.8),
        path(
            f"{x} 28.5 L{r - 10} 28.5 L{r - 7} 26.6 L{r} 31 Q{c + 12} 49 {x} 68 Q{x - 2.45} 68.9 {x - 0.8} 66 Q{c + 1} 45 {r - 11} 34.65 L{x + 4} 34.65 Q{x + 1} 35 {x} 29"
        ),
        v(c, 46, 95, 7.5, 0.1),
        dot(c + 1, 50, r - 1, 65, 7),
        # A narrow 衤 needs the short stroke to clear the folded shoulder.
        p(r, 46 if r - x <= 30 else 44, c + 7, 55, 6.4, 0.04) if cloth else "",
    )


def white(x, y, r, b, w=7.4, t=6):
    return ink(
        p((x + r) / 2 - 3, y + 2, (x + r) / 2 - 12, y + 17, 7.7, 0.035),
        frame(x, y + 15, r, b, ((y + 15 + b - t) / 2,), w, t, 0.95),
    )


def power(x, y, r, b, w=7.9):
    c = x + (r - x) * 0.4
    return ink(
        bent(x, y + (b - y) * 0.27, r - 4, b, w, 6.35, 16, -3),
        sweep(c, y, x - 2, b - 0.65, w + 0.25),
    )


def missing(x=40, y=5, r=95, b=95):
    """欠."""
    c = (x + r) / 2
    return ink(
        p(x + 18, y + 1, x - 1, y + 40, 8, 0.11),
        path(
            f"{x + 13} {y + 17.75} L{r - 10} {y + 17.75} L{r - 7} {y + 16} L{r} {y + 21} L{r - 13} {y + 40} Q{r - 16} {y + 41} {r - 15} {y + 38} L{r - 11} {y + 24.25} L{x + 11} {y + 24.25}"
        ),
        p(c, y + 30, x - 6, b, 8.35, 0.201),
        n(c - 1, y + 42, r + 1, b - 2, 8.3, 0.18),
    )


def piece(x=4, r=41):
    return ink(
        sweep(x + 10, 10, x - 1, 94, 7.5),
        v(r - 8, 6, 33, 7.45, 0, "flat"),
        h(x + 9, 30, r + 3, 6),
        turn(x + 10, 51, r - 9, 61, 7.4, 6, 0, True),
        v(r - 9, 56, 95, 7.55),
    )


def blue(x=5, y=5, r=44, b=95):
    c = (x + r) / 2
    return ink(
        h(x + 2, y + 8, r - 1, 5.6),
        v(c, y, b - 57, 7, 0, "flat"),
        h(x + 4, y + 20, r - 3, 5.4),
        h(x, y + 32, r + 1, 5.9),
        sweep(x + 9, b - 45, x + 2, b, 6.9),
        gate(x + 9, b - 44, r - 6, b, 6.8, 5.25, 12),
        rail(x + 8, b - 31, r - 6, 5.2),
        rail(x + 8, b - 18, r - 6, 5.3),
    )


def fei(x=35, y=6, r=96, b=95):
    """非."""
    m = (x + r) / 2
    return ink(
        v(m - 8, y, b, 7.25),
        v(m + 8, y, b, 7.25),
        *(h(x, z, m - 5, 6) for z in (y + 15, y + 36, y + 57)),
        *(h(m + 7, z, r, 6) for z in (y + 14, y + 35, y + 56)),
    )


def straight(x=31, y=5, r=95, b=91):
    m = (x + r) / 2
    return ink(
        h(x + 3, y + 11, r - 4, 6),
        v(m, y, y + 29, 7.65, 0, "flat"),
        v(x + 13, y + 27, b - 2, 7.05, 0.25, "flat"),
        turn(x + 13, y + 28, r - 13, b - 2, 7.3, 5.45, -0.25, True),
        *(
            rail(x + 13, y + 28 + (b - y - 34.5) * i / 4, r - 13, 5.2)
            for i in (1, 2, 3)
        ),
        h(x, b - 6, r, 6.35),
    )


def double_step():
    return ink(
        p(30, 7, 5, 33, 7.9, 0.095), p(31, 31, 3, 65, 7.8, 0.08), v(19, 49, 95, 7.65, 0)
    )


def arch(x, y, r, b):
    """内."""
    m = (x + r) / 2
    return ink(
        v(x, y, b, 7.65, 0.35, "cut"),
        gate(x, y + 1, r, b, 7.75, 6.1, 15),
        v(m, y - 16, y + 4, 7.9, 0, "flat"),
        p(m, y + 4, x + 8, b - 16, 8, 0.155),
        dot(m - 3, y + 17, r - 11, b - 19, 8),
    )


def combined(x=35, y=6, r=95, b=92):
    c = (x + r) / 2
    return ink(
        head(x, y, r, b - 49, 8),
        h(c - 17, b - 51, c + 17, 5.95),
        frame(x + 9, b - 36, r - 9, b, w=7.3, t=6.15, inset=0.8),
    )


def rebel(x=37, r=95):
    """反."""
    return ink(
        flat_fall(r - 10, 11, x + 10, 22, 7.8),
        sweep(x + 12, 20, x - 5, 94, 7.95),
        fork(x + 12.7, 37, r - 7, 95, 8.45),
    )


def mo(x=36, y=6, r=95, b=94):
    """莫."""
    c = (x + r) / 2
    return ink(
        grass(x, y, r, y + 20),
        frame(x + 8, y + 24, r - 8, y + 51, (y + 34.7,), 6.95, 5.45, 0.65, 2),
        h(x - 2, b - 29, r, 6.05),
        p(c, b - 38, x - 5, b, 7.85, 0.199),
        n(c + 1, b - 24, r + 1, b - 2, 7.95, 0.08),
    )


def ear(x=5, y=12, r=48, b=95):
    return ink(
        h(x, y, r + 2, 6),
        stem(x + 10, y + 4, b - 20, 6.9),
        v(r - 7, y + 3, b, 7.25),
        rail(x + 10, y + 18, r - 7, 5.65),
        rail(x + 10, y + 35, r - 7, 5.65),
        rise(x - 1, b - 15, r + 1, b - 28, 7.15),
    )


def sell(x=38, y=5, r=94, b=94):
    """卖."""
    m = (x + r) / 2
    return ink(
        v(m, y, y + 26, 7.45, 0, "flat"),
        h(x + 7, y + 9, r - 7, 5.85),
        path(
            f"{x + 1} {y + 23.5} L{r - 8} {y + 23.5} L{r - 5} {y + 22} L{r + 1} {y + 27} L{r - 11} {y + 40} Q{r - 14} {y + 41.5} {r - 13} {y + 39} L{r - 9} {y + 29.5} L{x + 5} {y + 29.5} Q{x + 2} {y + 30} {x + 1} {y + 24}"
        ),
        dot(x + 12, y + 33, x + 24, y + 41, 6.55),
        dot(x + 4, y + 44, x + 18, y + 52, 6.55),
        h(x, b - 31, r, 6),
        sweep(m + 6, y + 34, x - 7, b, 7.45),
        dot(m + 4.6, b - 21, r - 3, b - 3, 7.85),
    )


def upturn(x, y, r, b, w=7.45):
    """竖提."""
    a = w / 2
    return path(
        f"{x - a} {y + 1} Q{x - a - 0.2} {y - 0.7} {x - a + 1.8} {y - 0.2} L{x + a} {y + 1.6} L{x + a} {b - 12} L{r - 1} {b - 21} Q{r + 1.9} {b - 22} {r + 0.2} {b - 19.45} L{x + 1} {b - 0.6} Q{x - 0.6} {b + 1} {x - 7.6} {b - 6} L{x - a} {b - 9}"
    )


def compare(x=37, y=5, r=94, b=44):
    m = (x + r) / 2
    return ink(
        v(x + 6, y, b - 5, 7, 0, "flat"),
        h(x + 6, y + 12, m - 4, 5.7),
        rise(x + 1, b, m - 2, b - 12, 7.35),
        flat_fall(r - 4, y + 12, m + 4, b - 17, 7.25),
        lift(m + 4, y, r, b - 2, 7.15, 9.1),
    )


def month(x, y, r, b, w=7.5, t=5.85):
    return ink(
        sweep(x + 9, y, x - 1, b, w),
        gate(x + 9, y + 1, r - 5, b, w, t, 15),
        *(rail(x + 9, y + 1 + (b - y - 4) * q, r - 5, t - 0.2) for q in (0.305, 0.6)),
    )


def yellow(x=36, y=5, r=96, b=94):
    c = (x + r) / 2
    return ink(
        h(x + 4, y + 9, r - 4, 5.75),
        v(c - 11, y, y + 29, 7.1, 0.1, "flat"),
        v(c + 11, y, y + 28, 7.1, -0.4, "flat"),
        h(x, y + 25, r, 6),
        frame(x + 9, y + 39, r - 9, b - 22, (y + 50,), 6.85, 5.35, 0.55, 1.9),
        stem(c, y + 28, b - 24, 6.65),
        p(c - 8, b - 15, x, b, 7.6, 0.065),
        dot(c + 5, b - 16, r - 4, b - 2, 7.45),
    )


def long(x=7, y=6, r=94, b=94):
    c = x + (r - x) * 0.305
    return ink(
        upturn(c, y, c + min(24, (r - x) * 0.29), b, 8.1),
        p(r - 15, y + 7, c + 10, y + 32, 8.55, 0.09),
        h(x, y + 39, r - 1, 6.85),
        n(c + 14, y + 44, r, b - 2, 8.8, 0.118),
    )


def open_bottom(x, y, r, b, w=7.45, t=6.05, tail=15):
    """Bottom of 而."""
    c = (x + r) / 2
    return ink(
        v(x, y, b, w, 0.25, "cut"),
        gate(x, y + 1, r, b, w, t, tail),
        v(x + (c - x) * 0.67, y + 4, b - 5, w - 0.45, 0.2, "cut"),
        v(c + (r - c) * 0.31, y + 4, b - 6, w - 0.4, 0.2, "cut"),
    )


def mound(x=5, r=39):
    """阝. Fit the fold and return between the vertical and the adjacent part."""
    d = r - x - 33
    crease = x + 15.8 + d * 0.12
    tip = x + 20.5 + d * 0.53
    return ink(
        v(x + 8, 11, 95, 7.25, 0.3),
        path(
            f"{x + 7.8} 11.4 L{r - 9.4} 11.4 L{r - 6.7} 10 Q{r - 5.5} 9.5 {r - 4.1} 10.6 "
            f"L{r - 0.3} 14.3 Q{r + 0.7} 15.4 {r - 0.7} 17.2 L{crease + 6.9 + d * 0.17} 38.3 "
            f"Q{r} 48 {r - 2.7} 60.9 Q{r - 4.2} 69 {tip + 2.9} 71.6 "
            f"Q{tip + 1.5} 72.6 {tip + 0.1} 70.5 L{crease + 0.5} 65 "
            f"Q{crease - 1.7} 61.6 {crease + 1} 62.3 L{tip} 63.5 "
            f"Q{r - 9.5 - d * 0.17} 63.1 {r - 9.8 - d * 0.17} 55.6 "
            f"Q{r - 10.5} 48.4 {crease + 0.1} 40.3 "
            f"L{crease} 38.6 L{r - 9.3 - d * 0.13} 17.5 L{x + 7.8} 17.5"
        ),
    )


def exchange(x=37, y=6, r=94, b=94):
    c = (x + r) / 2
    return ink(
        dot(x + 10, y + 2, c - 6, y + 15, 7.45),
        p(r - 9, y + 3, c + 5, y + 23, 7.85, 0.065),
        frame(x + 7, y + 22, r - 7, b - 38, w=7.15, t=5.85, inset=0.7, foot=2),
        p(c - 7, b - 40, x - 7, b, 7.65, 0.189),
        lift(c + 5, b - 40, r, b - 2, 7.25, 12, True),
    )


def its(x, y, r, b, foot):
    """Narrow 其 in 期 and 斯. Leave room for the neighbouring 月 or 斤."""
    left, right = x + 11.4, r - 11.5
    return ink(
        h(x + 1.75, y + 12, r - 1.25, 5.8),
        v(left, y, b - 25.7, 7, 0, "flat"),
        v(right, y, b - 25.9, 7.05, 0, "flat"),
        rail(left, y + 27.7, right, 5.35),
        rail(left, y + 43.55, right, 5.4),
        h(x - 1.1, b - 28.6, r, 6.2),
        p(x + 14.8, b - 14.4, x - 1.2, b - 0.2, 7.45, 0.07),
        foot,
    )


def horse(x=4, r=41):
    # Leave room for the rising stroke inside the narrow 马 of 骤.
    trim = min(0.55, max(0, (32 - (r - x)) * 0.14))
    return ink(
        turn(x + 2, 13, r - 8, 46, 6.95 - trim, 5.95 - trim, -1.2),
        path(f"{x + 7} 24 L{x + 14 - trim} 26 L{x + 10} 48 L{x + 5} 51 L{x + 3} 47"),
        bent(x + 5, 44, r - 2, 93, 6.85 - trim, 6 - trim, 14, -2, True),
        rise(x - 1, 76, r - 10, 60, 7.05 - trim),
    )


def clothes(x=5, y=43, r=95, b=95):
    return ink(
        dot(43, y, 54, y + 7, 7.15),
        h(x, y + 11, r, 6.05),
        p(43, y + 16, x, b - 14, 7.8, 0.091),
        upturn(32, y + 27, 54, b, 7.25),
        n(49, y + 16, r + 1, b - 3, 8.35, 0.085),
        p(81, y + 23, 64, b - 18, 7.55, 0.065),
    )


def temple(x=34, y=6, r=96, b=95):
    c = (x + r) / 2
    return ink(
        h(x + 6, y + 12, r - 7, 6),
        v(c, y, y + 33, 7.55, 0, "flat"),
        h(x, y + 30, r, 6.35),
        h(x + 2, y + 49, r, 6.15),
        hook(r - 18, y + 33, b, 7.7, 15, 0, True),
        dot(x + 10, y + 60, x + 23, b - 12, 7.45),
    )


def car(x=4, r=37):
    # Clear the diagonal at the head of the vertical in the narrow 车 of 输.
    narrow = r - x < 31
    c = x + 21.1 if narrow else (x + r) / 2 + 3
    return ink(
        h(x, 22, r, 6),
        path(
            f"{x + 15} 5 Q{x + 16} 3 {x + 18} 4 L{x + 23} 7 L{x + 10} 46.5 L{r - 1} 46.5 L{r - 1} 53 L{x + 5} 53 L{x + 1} 49"
        ),
        v(c, 36 if narrow else 34, 95, 7.15, 0.1),
        rise(x - 1, 78, r + 2, 61, 7.65),
    )


def weapon(x=40, y=10, r=94, b=95):
    return ink(
        sweep(x + 11, y, x - 2, y + 30, 7.15),
        turn(x + 11, y + 1, r - 18, y + 12, 7.05, 6, 0, True),
        lift(r - 18, y + 10, r, y + 29, 7, 7, True),
        fork(x - 2, y + 37, r - 4, b, 7.55),
    )


def pig(x=35, y=41, r=95, b=95):
    return ink(
        p(x + 23, y + 2, x - 1, y + 20, 6.95, 0.09),
        path(
            f"{x + 18} {y + 10} L{x + 23} {y + 7} Q{x + 42} {b - 16} {x + 30} {b - 2} Q{x + 28} {b + 1} {x + 26} {b - 1} L{x + 17} {b - 7} Q{x + 15} {b - 9} {x + 18} {b - 8} Q{x + 29} {b - 6} {x + 28} {b - 15} Q{x + 28} {b - 31} {x + 18} {y + 10}"
        ),
        p(x + 24, y + 17, x, y + 34, 6.25, 0.042),
        p(x + 28, y + 28, x - 5, b - 4, 6.95, 0.068),
        p(r - 8, y + 11, x + 30, y + 24, 7.15, 0.045),
        n(x + 30, y + 18, r + 1, b - 5, 7.85, 0.082),
    )


def and_also(x=6, y=12, r=94, b=91):
    return ink(
        v(x + 13, y, b - 2, 7.5, 0.25, "flat"),
        turn(x + 13, y + 1, r - 13, b - 2, 7.8, 6.3, -0.3, True),
        rail(x + 13, y + (b - y) * 0.31, r - 13, 5.95),
        rail(x + 13, y + (b - y) * 0.6, r - 13, 5.95),
        h(x, b - 6.4, r, 6.65),
    )


def direction(x=33, y=6, r=95, b=95):
    # Keep the tail clear of the descending left stroke in the narrower 放.
    inset, tail = (12, 13) if r - x < 50 else (15, 17)
    return ink(
        umbrella(x, y, r),
        sweep(x + (r - x) * 0.39, y + 17, x - 1, b, 7.95),
        bent(x + (r - x) * 0.36, y + 39, r - inset, b, 8.1, 6.35, tail, -4, True),
    )


def intervene(x=33, y=6, r=96, b=95):
    return ink(
        head(x, y, r, y + 40, 8.35),
        sweep(x + 20, y + 37, x + 1, b, 7.6),
        v(r - 19, y + 36, b, 7.55, 0.1),
    )


def form(x=36, y=6, r=94, b=95):
    z = x + (r - x) * 0.61
    return ink(
        h(x, 26, r + 1, 6.45),
        sword(z, y, r, b, 7.8),
        dot(z + 10, y + 2, r - 6, y + 13, 7.1),
        h(x + 4, 46, z - 4, 6.15),
        stem(x + (r - x) * 0.31, 49, 80, 7.4),
        rise(x, 89, z, 70, 7.7),
    )


def master(x=36, y=5, r=95, b=91):
    m = (x + r) / 2
    return ink(
        umbrella(x + 7, y + 3, r - 6),
        stem(m, y + 21, b - 3, 7.95),
        h(x + 10, (y + b) / 2 + 1, r - 10, 6.35),
        h(x, b - 6.5, r, 6.85),
    )


def omen(x=36, y=6, r=95, b=95):
    m = (x + r) / 2
    return ink(
        dot(x + 3, y + 13, m - 17, y + 31, 7),
        rise(x + 2, b - 22, m - 9, b - 42, 7.8),
        sweep(m - 9, y, x - 8, b, 7.35),
        lift(m + 8, y, r, b - 2, 7.25, 13),
        p(r - 3, y + 16, m + 9, y + 34, 7.6, 0.05),
        dot(m + 9, min(y + 39, b - 34), r - 1, min(y + 57, b - 25), 7.35),
    )


def through(x=42, y=10, r=88, b=95):
    m = (x + r) / 2
    t = y + 21
    return ink(
        path(
            f"{x} {y - 0.5} L{r - 6} {y - 0.5} L{r - 4} {y - 2} L{r + 2} {y + 3} L{m + 2} {t - 1} L{m - 3} {t - 6} L{r - 11} {y + 5.5} L{x + 4} {y + 5.5}"
        ),
        dot(x + 10, y + 9, m + 3, t + 2, 6.4),
        v(x, t, b - 5, 7, 0.1, "cut"),
        gate(x, t + 1, r, b, 7.15, 5.5, 12),
        stem(m, t + 3, b - 3, 6.95),
        rail(x, t + (b - t) * 0.342, r, 5.3),
        rail(x, t + (b - t) * 0.646, r, 5.45),
    )


def rice(x=4, r=39):
    m = (x + r) / 2
    return ink(
        dot(x + 1, 16, m - 7.6, 33, 6.75),
        p(r - 2, 16, m + 6, 34, 7.1, 0.04),
        h(x - 1, 40, r + 1, 6.05),
        v(m, 5, 95, 7.25),
        p(m - 2, 44, x - 1, 84, 7.05, 0.038),
        dot(m + 1, 52, r + 1, 69, 6.8),
    )


def author(x=5, y=5, r=95, b=95):
    return ink(
        h(x + 10, y + 12, r - 21, 6.15),
        v(x + 36, y, y + 34, 7.55, 0, "flat"),
        h(x, y + 31, r, 6.35),
        p(r - 13, y + 6, x - 1, b - 13, 8.4, 0.088),
        frame(x + 29, y + 49, r - 15, b - 3, (y + 65,), 7.6, 5.85, 0.75, 3),
    )


def occupy(x=40, y=5, r=95, b=94):
    return ink(
        v(x + 20, y, y + 45, 7.9, 0, "flat"),
        h(x + 19, y + 20, r, 6.6),
        frame(x + 2, y + 43, r - 5, b - 3, w=7.6, t=6.3, inset=1.05, foot=3.4),
    )


def stop(x=6, y=6, r=94, b=91):
    m = x + (r - x) * 0.58
    return ink(
        v(m, y, b - 2, 8.15, 0, "flat"),
        h(m - 1, y + 29, r - 3, 6.45),
        v(x + (r - x) * 0.239, y + 24, b - 3, 7.85, 0, "flat"),
        h(x, b - 6.55, r, 6.85),
    )


def flat(x=34, y=5, r=95, b=95):
    m = (x + r) / 2
    i = x + 17.5
    return ink(
        dot(m - 6, y, m + 5, y + 8, 6.85),
        sweep(x + 9, y + 12, x - 5, b - 3, 7.15),
        turn(x + 9, y + 13, r - 6, y + 33, 6.95, 5.6, -0.15, True),
        rail(x + 9, y + 26, r - 6, 5.5),
        v(i, y + 40, b, 6.35, 0.05, "cut"),
        gate(i, y + 41, r - 3, b, 6.5, 5.5, 9.5),
        stem(i + (r - 3 - i) / 3, y + 44, b - 5, 5.75),
        stem(i + 2 * (r - 3 - i) / 3, y + 44, b - 13, 5.75),
        rail(i, y + 60, r - 3, 5.4),
    )


def tongue(x=39, y=10, r=95, b=95):
    m = (x + r) / 2
    return ink(
        flat_fall(r - 8, y, x + 5, y + 11, 7.55),
        stem(m, y + 6, y + 47, 7.45),
        h(x, y + 24, r, 6.3),
        frame(x + 9, y + 42, r - 8, b - 3, w=7.45, t=6.25, inset=0.85, foot=3.25),
    )


def metal(x=4, r=37):
    return ink(
        p(x + 16, 7, x - 1, 38.5, 7.35, 0.07),
        h(x + 11, 19, r, 5.85),
        h(x + 4, 38, r - 2, 5.95),
        h(x - 1, 55, r + 1, 6.05),
        upturn(x + 15, 42, r, 95, 7.15),
    )


def before(x=5, r=45):
    c = (x + r) / 2
    return ink(
        path(
            f"{x + 1} 11.5 L{r - 10} 11.5 L{r - 7} 10 L{r} 15 L{c + 1} 37 L{c - 3} 34 L{r - 12} 17.5 L{x + 5} 17.5"
        ),
        dot(x + 9, 26, c + 5, 44.25, 7.15),
        path(
            f"{x - 1} 43.5 L{r - 7} 43.5 L{r - 4} 42 L{r + 1} 46 L{r - 9} 62 Q{r - 11} 63 {r - 11} 61 L{r - 8} 49.5 L{x + 2} 49.5"
        ),
        hook(c, 47, 95, 7.2, 14, 0, True),
    )


def public(x=34, y=8, r=95, b=94):
    m = (x + r) / 2
    return ink(
        p(m - 9, y + 3, x - 4, y + 46, 8, 0.08),
        n(m + 7, y + 1, r + 1, y + 45, 8.6, 0.111),
        path(
            f"{m - 3} {y + 31} L{m + 5} {y + 35} L{x + 15} {b - 15} L{r - 11} {b - 18} L{r - 9} {b - 13} L{x + 12} {b - 6} L{x + 8} {b - 5} L{x + 3} {b - 13} Q{x + 11} {b - 16} {m - 3} {y + 31}"
        ),
        dot(r - 23, b - 33, r - 3, b - 3, 8.1),
    )


def left_shell():
    return ink(
        v(11, 11, 67, 7.1, 0.35, "cut"),
        turn(11, 12, 37, 66, 7.25, 6.15, -0.25, True),
        sweep(24, 24, 4, 95, 7.1),
        dot(28, 71, 44, 89, 7.25),
    )


def spare(x=5, y=5, r=94, b=95):
    m = (x + r) / 2
    return ink(
        p(x + 32, y + 2, x, y + 37, 8.45, 0.091),
        path(
            f"{x + 26} {y + 8.5} L{r - 32} {y + 8.5} L{r - 29} {y + 7} L{r - 23} {y + 12} L{m + 2} {y + 30} L{m - 4} {y + 28} L{r - 35} {y + 14.5} L{x + 23} {y + 14.5}"
        ),
        frame(x + 15, y + 27, r - 13, b - 36, w=7.4, t=5.95, inset=0.9, foot=2.65),
        sweep(m, y + 29, x, b, 7.8),
        lift(m + 8, b - 39, r, b - 2, 7.6, 13, True),
    )


def wide(x=6, y=5, r=95, b=95):
    return ink(
        dot(x + (r - x) * 0.48, y, x + (r - x) * 0.6, y + 8.5, 7.65),
        sweep(x + 13, y + 13, x, b, 7.6),
        h(x + 13, y + 13, r, 6.15),
    )


def great(x=35, y=6, r=94, b=94):
    m = (x + r) / 2
    return ink(
        h(x, y + 24, r, 6.5),
        sweep(m - 4, y, x - 6, b, 7.85),
        lift(m + 5, y + 35, r, b - 2, 7.7, 15),
        dot(r - 19, y + 3, r - 7, y + 16, 7.2),
    )


def cross(x=35, y=5, r=94, b=95):
    m = (x + r) / 2
    return ink(
        umbrella(x, y, r),
        p(m - 9, y + 29, x, y + 49, 7.8, 0.063),
        dot(m + 6, y + 27, r - 2, y + 46, 7.65),
        p(r - 16, y + 44, x - 6, b, 7.95, 0.124),
        n(x + 17, y + 44, r + 2, b - 2, 8, 0.13),
    )


def spread(x=37, y=10, r=94, b=95):
    return ink(
        path(
            f"{x + 1} {y - 0.5} L{r - 16} {y - 0.5} L{r - 13} {y - 2} L{r - 6} {y + 3} L{x + 19} {y + 29} L{x + 6} {y + 31} L{x + 3} {y + 27} L{r - 23} {y + 5.5} L{x + 5} {y + 5.5}"
        ),
        bent(x + 6, y + 26, r - 4, b, 7.65, 6.1, 15, -1.65, True),
        p(x + 21, y + 30, x - 4, b - 20, 7.4, 0.122),
        p(r - 18, y + 30, x - 6, b, 7.55, 0.12),
    )


def receive(x=35, y=8, r=95, b=95):
    m = (x + r) / 2
    return ink(
        flat_fall(r - 11, y, x + 5, y + 10, 7.05),
        dot(x + 8, y + 15, x + 15, y + 25, 6.6),
        dot(m - 4, y + 12, m + 2, y + 24, 6.75),
        p(r - 10, y + 13, r - 19, y + 27, 7.25, 0.057),
        cover(x, y + 28, r, y + 45),
        fork(x + 8, y + 47, r - 11, b, 7.3),
    )


def split(x=35, y=6, r=95, b=95):
    c = (x + r) / 2
    return ink(
        p(c - 10, y + 3, x - 5, y + 43, 7.95, 0.091),
        n(c + 7, y + 1, r + 1, y + 42, 8.5, 0.081),
        bent(x + 7, y + 41, r - 14, b, 7.7, 6.05, 16, -1.5),
        p(c - 7, y + 44, x - 3, b, 7.8, 0.21),
    )


def woods(x=24, y=23, r=95, b=55):
    c = (x + r) / 2
    return ink(
        h(x + 2, y + 7, c - 3, 5.55),
        v(x + 17, y - 1, b, 6.5, 0.05, "cut"),
        p(x + 14, y + 11, x - 3, b, 6.15, 0.05),
        dot(x + 18, y + 13, c - 5, b - 7, 6.05),
        h(c + 2, y + 7, r, 5.55),
        v(c + 17, y - 1, b, 6.65, 0.1, "cut"),
        p(c + 13, y + 11, c - 5, b, 6.25, 0.062),
        n(c + 19, y + 11, r + 1, b - 2, 6.8, 0.071),
    )


def joy():
    return ink(
        h(10, 10, 90, 5.65),
        v(50, 4, 26, 7.55, 0, "flat"),
        h(19, 21, 81, 5.5),
        frame(24, 32, 76, 49, w=7.1, t=5.15, inset=0.6, foot=1.4),
        dot(30, 53, 39, 62, 6.3),
        p(70, 55, 61, 63, 6.9, 0.036),
        h(5, 62, 95, 5.65),
        frame(22, 74, 78, 92, w=7.5, t=5.6, inset=0.7),
    )


def child(x=6, y=43, r=94, b=95):
    m = (x + r) / 2
    return ink(
        path(
            f"{x + 16} {y - 0.5} L{r - 23} {y - 0.5} L{r - 20} {y - 2} L{r - 14} {y + 3} L{m + 4} {y + 21} L{m - 2} {y + 17} L{r - 28} {y + 5.5} L{x + 19} {y + 5.5}"
        ),
        hook(m + 1, y + 16, b, 7.6, 16),
        h(x, b - 28, r, 6.4),
    )


def west(x=5, y=14, r=95, b=94):
    c = (x + r) / 2
    return ink(
        h(x, y, r, 6.6),
        frame(x + 7, y + 22, r - 7, b - 3, w=7.5, t=6.15, inset=0.85, foot=3.45),
        p(c - 10, y + 4, x + 18, b - 17, 7.55, 0.22),
        path(
            f"{c + 7} {y + 3} L{c + 14} {y + 3} L{c + 14} {b - 31} Q{c + 14} {b - 27} {c + 18} {b - 27.5} L{r - 12} {b - 27.5} L{r - 12} {b - 21} L{c + 17} {b - 21} Q{c + 7} {b - 21} {c + 7} {b - 31}"
        ),
    )


def root(x=43, y=11, r=94, b=95):
    z = r - 12
    return ink(
        upturn(x, y, r - 30, b, 7.45),
        turn(x, y + 1, z, y + 44, 7.45, 6, -0.5, True),
        rail(x, y + 19, z, 5.75),
        rail(x, y + 36, z, 5.95),
        p(r - 6, y + 49, r - 24, b - 21, 7.6, 0.084),
        n(x + 13, y + 41, r + 1, b - 3, 8.35, 0.124),
    )


def twice_earth(x=32, y=5, r=96, b=92):
    c = (x + r) / 2
    return ink(
        v(c, y, y + 37, 7.55, 0, "flat"),
        h(x + 6, y + 14, r - 6, 6.05),
        h(x, y + 33, r, 6.25),
        v(c, y + 44, b - 4, 7.75, 0, "flat"),
        h(x + 7, y + 56, r - 6, 6.05),
        h(x - 2, b - 6.55, r, 6.7),
    )


def cut(x=36, y=6, r=95, b=95):
    return ink(
        path(f"{x} 30 L{r - 9} 23 L{r - 4} 29 L{x + 5} 37"),
        path(f"{x - 2} 50 L{r - 5} 43 L{r} 49 L{x + 2} 57"),
        sword(x + 18, y, r, b, 7.55),
        p(r - 9, y + 52, x - 6, b, 7.5, 0.108),
        dot(r - 23, y + 1, r - 11, y + 11, 7.1),
    )


def become(x=28, y=6, r=94, b=95):
    c = x + (r - x) * 0.54
    return ink(
        sweep(x + 13, y + 18, x - 5, b, 7.35),
        h(x + 13, y + 18, r, 6.05),
        bent(x + 13, y + 40, c - 6.5, b - 17, 6.95, 5.65, 11, -1.5, True),
        sword(c, y, r, b, 7.4),
        p(r - 9, y + 34, x + 13, b, 7.55, 0.137),
        dot(r - 22, y + 2, r - 10, y + 12, 6.85),
    )


def cloth(x=17, y=38, r=83, b=95):
    return ink(
        v(x, y, b - 14, 7.4, 0.25, "cut"),
        gate(x, y + 1, r, b - 12, 7.65, 6.1, 16),
        v((x + r) / 2, y - 11, b, 7.65, 0.05),
    )


def low_shell(x=7, y=54, r=93, b=95):
    c = (x + r) / 2
    # The short 贝 inside 质 needs room for the dot below its right foot.
    foot = b - (17.75 if r - x < 80 else 16.5)
    return ink(
        v(x + 16, y, b - 14, 7.15, 0.25, "cut"),
        turn(x + 16, y + 1, r - 16, foot, 7.45, 5.9, -0.25, True),
        sweep(c, y + 11, x - 1, b, 7.75),
        dot(c + 5, b - 16, r - 1, b - 3, 7.9),
    )


def arrow(x=4, y=6, r=52, b=95):
    m = (x + r) / 2
    return ink(
        p(x + 20, y + 2, x, y + 38, 7.6, 0.069),
        h(x + 13, y + 16, r - 4, 6.2),
        sweep(m, y + 19, x, b, 7.65),
        h(x - 1, y + 42, r, 6.25),
        dot(m - 2, y + 54, r - 5, b - 13, 7.55),
    )


def past(x=37, y=5, r=95, b=95):
    m = (x + r) / 2
    return ink(
        h(x + 4, y + 12, r - 4, 6.15),
        v(m - 12, y, y + 35, 7.2, 0, "flat"),
        v(m + 12, y, y + 35, 7.25, -0.15, "flat"),
        h(x, y + 32, r, 6.35),
        frame(x + 11, y + 46, r - 10, b - 3, (y + 63,), 7.4, 6, 0.75, 3.2),
    )


def say(x=31, y=5, r=96, b=95):
    return ink(
        umbrella(x, y, r),
        h(x + 9, y + 29, r - 9, 5.95),
        h(x + 9, y + 43, r - 9, 5.95),
        frame(x + 10, y + 58, r - 10, b - 3, w=7.2, t=5.95, inset=0.75, foot=3),
    )


def also(x=6, y=5, r=94, b=47):
    c = (x + r) / 2
    return ink(
        dot(c - 8, y, c + 3, y + 9, 7.55),
        h(x, y + 13, r, 6.2),
        stem(c - 9, y + 17, b, 7.15),
        stem(c + 9, y + 17, b, 7.15),
        p(x + 19, y + 26, x, b - 1, 7.65, 0.12),
        dot(r - 21, y + 25, r - 1, b - 3, 7.4),
    )


def clan(x=44, y=12, r=94, b=94):
    return ink(
        flat_fall(r - 9, y, x - 2, y + 11, 7.65),
        upturn(x, y + 8, x + 22, b, 7.6),
        h(x, y + (b - y) * 0.4, r - 3, 6.25),
        sword(x + 23, y + 7, r, b - 2, 7.35),
    )


def angle(x=37, y=5, r=95, b=94):
    c = (x + r) / 2
    return ink(
        p(x + 20, y + 1, x - 3, y + 36, 7.65, 0.086),
        path(
            f"{x + 15} {y + 7.5} L{r - 17} {y + 7.5} L{r - 14} {y + 6} L{r - 8} {y + 11} L{c + 1} {y + 31} L{c - 4} {y + 29} L{r - 20} {y + 13.5} L{x + 13} {y + 13.5}"
        ),
        sweep(x + 11, y + 27, x - 4, b, 7.15),
        gate(x + 11, y + 28, r - 5, b, 7.35, 5.75, 14),
        rail(x + 11, y + 44, r - 5, 5.5),
        rail(x + 10, y + 60, r - 5, 5.65),
        v(c + 3, y + 31, b - 5, 6.35, 0.1, "cut"),
    )


def feel(x=6, y=5, r=94, b=65):
    return ink(
        sweep(x + 12, y + 11, x, b, 7.35),
        h(x + 12, y + 11, r, 5.95),
        h(x + 19, y + 23, r - 42, 5.35),
        frame(x + 20, y + 34, r - 42, b - 8, w=6.55, t=5.35, inset=0.55, foot=1.7),
        sword(r - 36, y, r, b, 6.95),
        p(r - 12, y + 26, r - 43, b, 7.1, 0.107),
        dot(r - 24, y + 0.5, r - 14, y + 6.5, 6.5),
    )


def replace(x=34, y=5, r=95, b=95):
    c = (x + r) / 2
    return ink(
        p(x + 21, y + 1, x - 3, y + 36, 7.65, 0.086),
        path(
            f"{x + 15} {y + 7.5} L{r - 21} {y + 7.5} L{r - 17} {y + 6} L{r - 11} {y + 11} L{c} {y + 32} L{c - 5} {y + 29} L{r - 23} {y + 13.5} L{x + 13} {y + 13.5}"
        ),
        v(x + 10, y + 27, b - 33, 6.95, 0, "flat"),
        turn(x + 10, y + 30, r - 11, b - 33, 7.1, 5.9, -0.35, True),
        h(x - 1, b - 36, r, 6.15),
        sweep(c, y + 34, x - 5, b, 7.6),
        n(c + 2, b - 32, r + 1, b - 2, 8.15, 0.094),
    )


def dog(x=4, r=37):
    return ink(
        p(r - 3, 8, x - 1, 42, 7.65, 0.065),
        path(
            f"{x + 4} 8 Q{x + 2} 5 {x + 6} 6 C{r + 2} 20 {r + 4} 86 {r - 12} 95 Q{r - 14} 96 {r - 16} 94 L{x + 5} 85 Q{x + 3} 83 {x + 7} 84 L{r - 17} 85 C{r - 6} 83 {r - 7} 28 {x + 4} 8"
        ),
        p(r - 9, 42, x - 2, 76, 7.2, 0.077),
    )


def bug(x=39, y=6, r=96, b=95):
    c = (x + r) / 2
    return ink(
        frame(x + 4, y + 18, r - 7, b - 34, w=7, t=6.05, inset=0.9),
        v(c, y, b - 11, 7.7, 0, "flat"),
        rise(x - 2, b - 1, r - 7, b - 21, 8.05),
        dot(r - 18, b - 30, r - 2, b - 3, 7.6),
    )


def amend(x=35, y=10, r=95, b=95):
    c = (x + r) / 2
    return ink(
        h(x, y, r - 1, 6.35),
        frame(x + 6, y + 16, r - 7, b - 34, (y + 31,), 7.05, 5.75, 0.75, 2.2),
        sweep(c, y + 3, x - 8, b, 7.55),
        n(x + 11, b - 28, r + 1, b - 2, 8.25, 0.093),
    )


def rain():
    return ink(
        h(17, 6, 83, 5.65),
        cover(7, 16, 93, 39),
        stem(50, 9, 46, 7.2),
        rail(24, 30, 41, 4.65),
        rail(23, 41, 41, 4.8),
        rail(59, 30, 76, 4.65),
        rail(59, 41, 77, 4.8),
    )


def bow(x=4, r=37):
    return ink(
        turn(x + 1, 12, r - 5, 40, 7.25, 6.1, -0.65),
        rail(x + 8, 31, r - 5, 6.05),
        path(f"{x + 5} 30 L{x + 12} 32 L{x + 10} 57 L{x + 2} 58"),
        bent(x + 4, 53, r - 3, 95, 7.5, 6.1, 17, -2.4, True),
    )


def again(x=6, y=5, r=94, b=95):
    """复. Keep the two counters open when used as a narrow right component."""
    inset = (r - x) / 88
    return ink(
        p(x + 23 * inset, y + 1, x, y + 31, 7.95, 0.078),
        h(x + 20 * inset, y + 8, r - 7 * inset, 5.95),
        frame(
            x + 5 + 14.5 * inset,
            y + 20,
            r - 17 * inset,
            y + 48,
            (y + 31,),
            7.1,
            5.55,
            0.65,
            2,
        ),
        evening(x + 5, y + 46, r - 7, b, 7.35),
    )


def also_is(x=35, y=5, r=94, b=95):
    c = (x + r) / 2 + 1
    return ink(
        lift(x + 11, y + 17, r, b - 2, 7.5, 14),
        v(c, y, b - 21, 7.35, 0.1, "cut"),
        path(
            f"{x - 3} 44 L{r - 13} 24 L{r - 10} 22 L{r - 4} 26 Q{r - 6} 72 {r - 16} 68 L{r - 23} 60 Q{r - 24} 58 {r - 21} 59 L{r - 17} 60 Q{r - 14} 59 {r - 12} 31 L{x + 1} 51"
        ),
    )


def correct(x=34, y=9, r=95, b=95):
    c = (x + r) / 2
    return ink(
        frame(x + 9, y, r - 9, y + 34, (y + 14,), 7.2, 5.75, 0.65, 2.25),
        h(x, y + 43, r, 6.15),
        stem(c, y + 46, b - 11, 7.45),
        h(c, y + 58, r - 6, 5.75),
        p(x + 16, b - 32, x - 5, b, 7.45, 0.084),
        path(
            f"{x + 9} {b - 23} L{x + 13} {b - 26} Q{c} {b - 8} {r - 1} {b - 11} L{r + 1} {b - 10} L{r - 6} {b - 2} Q{c} {b - 2} {x + 9} {b - 23}"
        ),
    )


def old(x=6, y=5, r=94, b=94):
    m = x + (r - x) * 0.409
    # The diagonal passes the short top rail before crossing the long one.
    shoulder = r - min(15, (r - x) * 0.16)
    return ink(
        h(x + 9, y + 13, r - max(26, (r - x) * 0.34), 6.05),
        v(m, y, y + 36, 7.55, 0, "flat"),
        h(x, y + 32, r - 1, 6.45),
        p(shoulder, y + 6, x - 1, b - 15, 8.35, 0.102),
        lift(m - 4, y + 51, r - 3, b - 1, 7.55, 13),
        flat_fall(r - 15, b - 39, m - 4, b - 20, 7.45),
    )


def lucky(x=37, y=5, r=96, b=95):
    return ink(
        v((x + r) / 2, y, y + 38, 7.7, 0, "flat"),
        h(x, y + 14, r, 6.45),
        h(x + 6, y + 34, r - 5, 6.25),
        frame(x + 10, y + 51, r - 10, b - 3, w=7.6, t=6.2, inset=0.85, foot=3.4),
    )


def depart(x=4, y=5, r=95, b=48):
    m = (x + r) / 2
    return ink(
        path(
            f"{x + 9} {y + 3.5} L{m - 12} {y + 3.5} L{m - 9} {y + 2} L{m - 3} {y + 6} Q{m - 15} {b - 7} {x + 1} {b} Q{x - 2} {b + 1} {x} {b - 2} Q{m - 19} {b - 16} {m - 13} {y + 9.5} L{x + 13} {y + 9.5}"
        ),
        dot(x + 7, y + 15, m - 24, y + 28, 6.55),
        n(m, y + 2, r, b, 8.25, 0.12),
        p(r - 21, y + 3, m + 10, y + 18, 7.45, 0.036),
        p(r - 9, y + 16, m + 24, y + 29, 7.2, 0.048),
    )


def inspect(x=40, y=6, r=95, b=92):
    c = (x + r) / 2
    return ink(
        head(x, y, r, y + 34, 8.15),
        h(c - 15, y + 33, c + 15, 6),
        dot(x + 3, y + 46, c - 14, b - 17, 7.3),
        dot(c - 8, y + 42, c + 1, b - 21, 7.2),
        p(r - 7, y + 45, c + 7, b - 4, 7.95, 0.035),
        h(x, b - 7, r, 6.55),
    )


def skin(x=38, y=5, r=95, b=95):
    c = (x + r) / 2 + 3
    return ink(
        sweep(x + 11, y + 15, x - 5, b, 7.35),
        path(
            f"{x + 10} {y + 15.5} L{r - 11} {y + 15.5} L{r - 7} {y + 14} L{r} {y + 19} L{r - 12} {y + 34} Q{r - 15} {y + 36} {r - 14} {y + 32} L{r - 10} {y + 21.5} L{x + 10} {y + 21.5}"
        ),
        v(c, y, y + 44, 7.55, 0, "flat"),
        fork(x + 9.5, y + 42, r - 5, b, 7.5),
    )


def food(x=4, r=37):
    m = (x + r) / 2
    return ink(
        p(m + 2, 6, x, 46, 7.65, 0.065),
        path(
            f"{m - 2} 19.5 L{r - 6} 19.5 L{r - 4} 18 L{r + 1} 22 L{r - 7} 40 Q{r - 9} 42 {r - 9.4} 40 L{r - 7} 25.5 L{m - 4} 25.5"
        ),
        upturn(m - 2, 39, r, 93, 7.4),
    )


def valuable(x=34, y=5, r=96, b=95):
    m = (x + r) / 2
    return ink(
        frame(x + 10, y + 9, r - 10, y + 28, w=6.85, t=5.45, inset=0.5, foot=1.85),
        v(m, y, y + 38, 7.1, 0, "flat"),
        h(x, y + 35, r, 5.95),
        v(x + 10, y + 47, b - 17, 7.1, 0.25, "cut"),
        turn(x + 10, y + 48, r - 10, b - 18, 7.15, 5.8, -0.25, True),
        sweep(m, y + 58, x - 2, b, 7.3),
        dot(m + 5, b - 18, r - 1, b - 3, 7.55),
    )


def wine(x=4, r=45):
    """酉. In the narrow radical keep two channels beside the inner stems."""
    c = (x + r) / 2
    if r - x <= 45:
        edge, width, inset = 2.5, 6.05, 0.2
        left = sweep(c - 4.6, 15, x + 6, 61, 5.65)
        start, end = c + 1.6, c + 7
    else:
        edge, width, inset = 4, 6.45, 0.4
        left = sweep(c - 4, 15, x + 8, 61, 5.8)
        start, end = c + 2, c + 8
    return ink(
        h(x, 11, r, 5.95),
        frame(x + edge, 31, r - 3, 87, w=width, t=5.65, inset=inset, foot=3.4),
        left,
        path(
            f"{start} 15 L{end} 15 L{end} 53 L{r - 3} 53 L{r - 3} 58 "
            f"L{start + 3} 58 Q{start} 58 {start} 54"
        ),
        rail(x + 5, 67, r - 3, 5.25),
    )


def boar(x=35, y=5, r=95, b=95):
    c = (x + r) / 2
    return ink(
        umbrella(x, y, r),
        path(
            f"{c - 6} {y + 18} L{c + 2} {y + 20} L{x + 18} {y + 38} L{r - 22} {y + 36} L{r - 28} {y + 42} L{x + 14} {y + 45} L{x + 9} {y + 39}"
        ),
        p(r - 15, y + 26, x, b - 19, 7.6, 0.089),
        p(r - 7, y + 44, x - 2, b, 8.15, 0.131),
        dot(c + 4, b - 26, r, b - 3, 8.25),
    )


def rich(x=47, y=5, r=96, b=92):
    c = (x + r) / 2
    return ink(
        frame(x + 4, y + 9, r - 4, y + 37, (y + 20,), 6.25, 5.05, 0.45, 1.5),
        v(c - 6, y, y + 35, 5.85, 0, "flat"),
        v(c + 6, y, y + 35, 5.85, 0, "flat"),
        h(x, y + 42, r, 5.35),
        frame(x + 7, y + 53, r - 7, b - 16, w=6.25, t=5.15, inset=0.5, foot=1.45),
        dot(x + 13.8, b - 12.6, x + 18.2, b - 3, 6.05),
        p(r - 12, b - 15, r - 19, b - 4, 6.4, 0.026),
        h(x - 2, b - 5, r, 5.9),
    )


def together(x=6, y=6, r=94, b=95):
    l = x + (r - x) * 0.297
    z = r - (r - x) * 0.297
    return ink(
        h(x + 4, y + 20, r - 4, 6.4),
        v(l, y, y + 52, 7.7, 0.15, "flat"),
        v(z, y, y + 52, 7.7, -0.25, "flat"),
        h(x, y + 48, r, 6.65),
        p(l + 1, b - 25, x - 2, b, 8.2, 0.09),
        dot(z - 4, b - 27, r - 2, b - 3, 8.15),
    )


def declare(x=32, y=5, r=96, b=91):
    return ink(
        lid(x, y, r, y + 24),
        h(x + 10, y + 28, r - 10, 5.65),
        frame(x + 11, y + 41, r - 11, b - 13, (y + 55,), 7, 5.5, 0.6, 2.15),
        h(x - 1, b - 6, r, 6.5),
    )


def thread_base(x=7, y=42, r=93, b=95):
    m = (x + r) / 2
    fold = (y + b - 29) / 2
    return ink(
        path(
            f"{m - 12} {y - 2} L{m - 4} {y} L{m - 20} {fold} L{m + 9} {fold - 1.75} L{m - 3} {fold + 4} L{x + 17} {fold + 6} L{x + 12} {fold + 1}"
        ),
        path(
            f"{m + 12} {y + 2} L{m + 19} {y + 6} Q{m + 4} {b - 33} {m - 11} {b - 26} L{r - 15} {b - 29} L{r - 13} {b - 23.5} L{x + 14} {b - 19} L{x + 9} {b - 25} Q{m - 6} {b - 33} {m + 12} {y + 2}"
        ),
        dot(r - 23, b - 38, r - 8, b - 22, 6.7),
        hook(m + 1, b - 25, b, 7.1, 13, 0, True),
        p(m - 17, b - 13, x + 1, b - 1, 7.45, 0.079),
        dot(m + 16, b - 16, r - 5, b - 4, 7.45),
    )


def bundle(x=4, y=5, r=45, b=95):
    m = (x + r) / 2
    return ink(
        h(x, y + 13, r, 6),
        frame(x + 4, y + 27, r - 4, y + 50, w=6.5, t=5.65, inset=0.5, foot=2),
        v(m, y, b, 7.05),
        p(m - 3, y + 48, x - 2, b - 6, 7.05, 0.065),
        dot(m + 1, y + 54, r, b - 18, 6.7),
    )


def sheep(x=34, y=6, r=95, b=95):
    c = (x + r) / 2
    return ink(
        dot(x + 10, y, c - 6, y + 14, 7.4),
        p(r - 9, y + 1, c + 6, y + 19, 8, 0.064),
        h(x + 5, y + 18, r - 4, 6.2),
        h(x + 8, y + 37, r - 8, 6.05),
        h(x, y + 57, r, 6.45),
        v(c, y + 21, b, 7.75),
    )


def walk_earth():
    return ink(
        h(9, 18, 43, 6.15),
        v(27, 5, 39, 7.3, 0, "flat"),
        h(5, 36, 48, 6.15),
        stem(28, 39, 77, 7.15),
        h(28, 55, 44, 5.75),
        p(15, 50, 4, 95, 7.15, 0.132),
        path(
            "11 67 L15 63 C32 87 65 83 95 82 Q98 82 96 84 L89 92 Q87 93 83 93 Q31 94 11 67"
        ),
    )


def hair(x=41, y=9, r=95, b=93):
    m = (x + r) / 2 - 5
    return ink(
        flat_fall(r - 9, y, x + 1, y + 13, 7.55),
        path(f"{x} {y + 25.5} L{r - 6} {y + 25.5} L{r - 4} {y + 32} L{x + 4} {y + 32}"),
        path(f"{x - 2} {y + 46} L{r - 3} {y + 46} L{r} {y + 52.5} L{x + 1} {y + 52.5}"),
        lift(m, y + 9, r, b, 7.7, 16, True),
    )


def wings(x=34, y=12, r=90, b=95):
    m = (x + r) / 2
    return ink(
        *(
            ink(
                gate(a, y, z, b, 6.8, 6.05, 12, 0, False),
                dot(a + 1, y + 17, z - 7.5, y + 34, 6.35),
                rise(a - 2, b - 19, z - 7, b - 42, 6.95),
            )
            for a, z in ((x, m - 5), (m + 3, r))
        )
    )


def once(x=35, y=5, r=95, b=95):
    m = (x + r) / 2
    return ink(
        dot(x + 9, y, m - 6, y + 13, 7.25),
        p(r - 9, y + 1, m + 5, y + 17, 7.6, 0.055),
        frame(x + 1, y + 16, r - 1, y + 44, w=6.9, t=5.5, inset=0.6, foot=1.75),
        stem(m, y + 19, y + 41, 6.45),
        dot(x + 12, y + 25, m - 8, y + 34.5, 5.95),
        p(r - 14, y + 26, m + 9.5, y + 35, 6.25, 0.025),
        frame(x + 7, y + 52, r - 7, b - 3, (y + 66,), 7.05, 5.65, 0.6, 2.8),
    )


def build_mark(x=30, y=5, r=96, b=95):
    m = x + (r - x) * 0.645
    return ink(
        path(
            f"{x} {y + 10} L{x + 12} {y + 9} L{x + 15} {y + 8} L{x + 20} {y + 12} L{x + 9} {y + 36} L{x + 16} {y + 35} L{x + 18} {y + 34} L{x + 23} {y + 38} Q{x + 17} {b - 13} {x - 4} {b} Q{x - 6} {b + 1} {x - 5} {b - 2} Q{x + 11} {b - 21} {x + 15} {y + 41} L{x + 6} {y + 43} L{x + 1} {y + 39} L{x + 11} {y + 15} L{x + 3} {y + 16}"
        ),
        path(
            f"{x + 1} {y + 49} L{x + 6} {y + 47} Q{x + 18} {b - 7} {r} {b - 12} L{r + 1} {b - 10} L{r - 6} {b - 2} Q{x + 19} {b - 1} {x + 1} {y + 49}"
        ),
        turn(x + 27, y + 10, r - 10, y + 41, 6.65, 5.35, -0.35),
        h(x + 20, y + 22, r, 5.55),
        rail(x + 26, y + 35, r - 10, 5.3),
        h(x + 25, y + 47, r - 6, 5.45),
        h(x + 20, y + 60, r - 2, 5.6),
        v(m, y, b - 15, 6.95, 0.1, "cut"),
    )


def ox(x=4, r=37):
    c = x + (r - x) * 0.62
    return ink(
        p(x + 9, 17, x - 1, 49, 7.15, 0.049),
        h(x + 6, 31, r, 6.2),
        v(c, 5, 95, 7.5, 0.1),
        rise(x - 1, 80, r + 1, 52, 7.8),
    )


def slants(x=59, y=6, r=95, b=95):
    return ink(
        p(r - 6, y + 1, x, y + 31, 8.1, 0.108),
        p(r - 4, y + 27, x - 2, y + 60, 8.2, 0.11),
        p(r - 2, y + 54, x - 5, b, 8.3, 0.103),
    )


def extend_step(x, r):
    return ink(
        path(
            f"{x} 14 L{x + 12} 13 L{x + 15} 12 L{x + 20} 16 L{x + 8} 41 L{x + 15} 40 L{x + 17} 39 L{x + 22} 43 Q{x + 17} 80 {x - 6} 95 L{x - 7} 93 Q{x + 9} 76 {x + 14} 46 L{x + 5} 48 L{x} 44 L{x + 11} 19 L{x + 3} 20"
        ),
        path(
            f"{x} 54 L{x + 5} 52 Q{x + 19} 88 {r} 82 L{r + 1} 84 L{r - 6} 93 Q{x + 15} 94 {x} 54"
        ),
    )


def follow(x=36, y=12, r=95, b=95):
    return ink(
        path(
            f"{x} {y - 0.5} L{r - 22} {y - 0.5} L{r - 18} {y - 2} L{r - 12} {y + 3} L{r - 22} {y + 27.5} L{r - 12} {y + 27.5} L{r - 9} {y + 26} L{r - 3} {y + 30} Q{r - 14} {b - 11} {x + 7} {b} L{x + 6} {b - 2} Q{r - 23} {b - 21} {r - 13} {y + 33.5} L{r - 27} {y + 33.5} L{r - 31} {y + 30} L{r - 22} {y + 5.5} L{x + 4} {y + 5.5}"
        ),
        sweep(x + 16, y + 3, x - 10, b, 7.35),
        n(x + 17, y + 24, r + 1, b - 3, 8.05, 0.112),
    )


def mouth(x=7, y=19, r=34, b=74, w=6.95):
    return frame(x, y, r, b, w=w, t=5.95, inset=0.65, foot=3)


def warehouse(x=5, y=6, r=59, b=93):
    return ink(
        head(x - 1, y, r + 1, y + 37, 8.05),
        gate(x + 14, y + 37, r - 11, b - 23, 7.15, 5.95, 12, -0.6, False),
        lift(x + 14, y + 36, r, b, 7.25, 14),
    )


def weak_side(x, r):
    return ink(
        turn(x, 11, r - 3, 35, 7.05, 5.9, -0.45),
        rail(x + 7, 28, r - 3, 5.8),
        path(f"{x + 5} 28 L{x + 12} 30 L{x + 9} 49 L{x + 2} 51"),
        bent(x + 5, 46, r, 95, 7.25, 5.8, 14, -1.5, True),
        dot(x + 3, 58, x + 16, 67, 6.85),
        rise(x - 2, 88, r - 12, 68, 7.25),
    )


def yang(x, y, r, b):
    return ink(
        path(
            f"{x + 2} {y - 0.5} L{r - 10} {y - 0.5} L{r - 6} {y - 2} L{r} {y + 3} L{x + 12} {y + 29} L{x + 2} {y + 31} L{x} {y + 27} L{r - 15} {y + 5.5} L{x + 5} {y + 5.5}"
        ),
        bent(x + 3, y + 26, r, b, 7.25, 6, 14, -3, True),
        p(x + 17, y + 30, x - 0.7, b - 22, 7.05, 0.117),
        p(r - 12, y + 31, x - 5, b - 1, 7.55, 0.119),
    )


def order(x=34, y=6, r=96, b=95):
    c = (x + r) / 2
    return ink(
        head(x, y, r, y + 40, 8.15),
        dot(c - 5, y + 26, c + 5, y + 38, 7.15),
        path(
            f"{x + 6} {y + 45.5} L{r - 14} {y + 45.5} L{r - 10} {y + 44} L{r - 4} {y + 50} L{c + 5} {b - 8} L{c} {b - 13} L{r - 17} {y + 51.5} L{x + 9} {y + 51.5}"
        ),
        dot(c - 16, b - 24, c + 12, b - 2, 8.15),
    )


def flame(x, y, r, b):
    c = (x + r) / 2
    return ink(
        dot(x + 6, y + 5, x + 15, y + 20, 7.25),
        p(r - 5, y + 5, r - 18, y + 18, 7.6, 0.055),
        sweep(c, y, x, b, 7.7),
        n(c + 1, y + 14, r, b - 2, 8.65, 0.085),
    )


def back_meat(x=21, y=47, r=79, b=95):
    return ink(
        v(x, y - 1, b, 7.2, 0.05, "cut"),
        gate(x, y, r, b, 7.45, 5.85, 14),
        rail(x, y + 12, r, 5.4),
        rail(x, y + 24, r, 5.55),
    )


def traditional_silk(x=4, r=34):
    return ink(
        path(
            f"{x + 14} 5 L{x + 21} 9 L{x + 7} 31 L{x + 20} 40 L{x + 17} 45 L{x} 34 L{x - 1} 30"
        ),
        path(
            f"{r - 6} 20 L{r + 1} 23 L{x + 10} 59 L{r - 5} 56 L{r - 3} 61 L{x + 4} 67 L{x - 1} 60 Q{x + 13} 46 {r - 6} 20"
        ),
        dot(r - 9, 46, r - 1, 66, 6.35),
        v(x + 15, 61, 95, 6.75),
        p(x + 5, 72, x - 1, 92, 6.05, 0.042),
        dot(r - 7, 70, r, 87, 6.4),
    )


def bi(x=5, y=5, r=95, b=95):
    m = x + (r - x) * 0.45
    return ink(
        sweep(x + 6, y + 5, x - 2, b - 9, 6.65),
        turn(x + 6, y + 6, m - 4, y + 30, 6.65, 5.65, -0.25, True),
        rail(x + 6, y + 23, m - 4, 5.55),
        frame(x + 5, y + 38, m - 0.9, b - 6, w=6.3, t=5.65, inset=0.45, foot=2.15),
        dot(m + 11, y, m + 18, y + 10, 6.85),
        h(m + 1, y + 14, r, 5.75),
        dot(m + 5, y + 23, m + 11, y + 33, 6.35),
        p(r - 7, y + 24, r - 13, y + 34, 6.85, 0.043),
        h(m + 1, y + 37, r, 5.85),
        h(m + 2, y + 52, r, 5.9),
        v((m + r) / 2, y + 39, b, 7.1, 0.1),
    )


def close_fork(x, y, r, b):
    return ink(
        path(
            f"{x} {y - 0.25} L{r - 7} {y - 0.25} L{r - 4} {y - 1.5} L{r + 1} {y + 2.1} Q{r - 6} {b - 7} {x} {b} Q{x - 2} {b + 0.3} {x - 1} {b - 2} Q{r - 14} {b - 15} {r - 7.7} {y + 5.75} L{x + 2} {y + 5.75}"
        ),
        dot(x + 1, y + 11, r + 2, b - 3, 7.1),
    )


def short_fork(x, y, r, b):
    return ink(
        path(
            f"{x + 1} {y - 0.3} L{r - 8} {y - 0.3} L{r - 5} {y - 1.5} L{r} {y + 2.6} Q{r - 12} {b - 3} {x} {b} Q{x - 2} {b - 0.1} {x} {b - 1.7} Q{r - 19} {b - 7} {r - 11} {y + 5.3} L{x + 4} {y + 5.3}"
        ),
        dot(x + 6, y + 7.8, r + 1, b - 1, 5.55),
    )


def truck(x, y, r, b):
    m = (x + r) / 2 + 2
    return ink(
        h(x + 4, y + 9, r - 4, 6.05),
        path(
            f"{m - 14} {y} L{m - 6} {y + 2} L{x + 18} {y + 32.5} L{r - 10} {y + 32.5} L{r - 8} {y + 38.5} L{x + 12} {y + 38.5} L{x + 7} {y + 34}"
        ),
        v(m, y + 21, b, 7.45, 0.05),
        h(x, b - 22, r, 6.45),
    )


def full_side(x=40, y=10, r=96, b=93):
    return ink(
        h(x, y, r, 6.15),
        frame(x + 8, y + 13, r - 8, y + 34, w=7.05, t=5.85, inset=0.65, foot=2.25),
        field(x + 2, y + 42, r - 2, b, 6.85, 5.75),
    )


def tiger(x=29, y=5, r=95, b=95):
    m = (x + r) / 2
    return ink(
        v(m, y, y + 25, 7.3, 0.1, "flat"),
        h(m, y + 7, r - 5, 5.9),
        sweep(x + 9, y + 21, x - 4, b, 7.4),
        path(
            f"{x + 9} {y + 21.5} L{r - 10} {y + 21.5} L{r - 7} {y + 20} L{r + 1} {y + 25} L{r - 10} {y + 37} Q{r - 12} {y + 38} {r - 12} {y + 35} L{r - 10} {y + 27.5} L{x + 9} {y + 27.5}"
        ),
        path(
            f"{x + 15} {y + 40} L{r - 20} {y + 35} L{r - 16} {y + 40} L{x + 17} {y + 46}"
        ),
        lift(m - 4, y + 30, r - 5, y + 56, 6.95, 8.5),
    )


def bitter(x=43, y=5, r=96, b=95):
    m = (x + r) / 2
    return ink(
        dot(m - 6, y, m + 4, y + 11, 7.8),
        h(x + 2, y + 16, r - 2, 6.05),
        dot(x + 8, y + 25, m - 6, y + 37, 7.05),
        p(r - 10, y + 26, m + 5, y + 43, 7.55, 0.049),
        h(x, y + 40, r, 6.15),
        h(x + 3, y + 59, r - 3, 6.1),
        v(m, y + 44, b, 7.55, 0.1),
    )


def sick(x=5, y=5, r=96, b=95):
    return ink(
        dot(47, y, 60, y + 10, 7.9),
        h(x + 17, y + 15, r, 6.25),
        sweep(x + 17, y + 14, x - 1, b, 7.55),
        dot(x, y + 19, x + 9, y + 37, 7.1),
        rise(x - 2, y + 65, x + 17, y + 40, 7.65),
    )


def hard_shell(x, y, r, b, end, w=7, t=5.5):
    return ink(
        frame(
            x, y, r, b, tuple(y + (b - y - t) * i / 3 for i in (1, 2)), w, t, 0.45, 1.5
        ),
        p(x + max(10, (r - x) * 0.25), b + 5.9, x - 8, end, 7.35, 0.062),
        dot(x + (r - x) * 0.61, b + 3, r + 7, end - 2, 7.4),
    )


def cave(x=6, y=4, r=94, b=46):
    return ink(
        lid(x, y, r, y + 27),
        p(x + 29, y + 26, x + 2, b, 7.75, 0.084),
        dot(r - 35, y + 24, r - 4, b - 2, 7.65),
    )


def brown(x=36, y=9, r=93, b=95):
    return ink(
        frame(x + 8, y, r - 6, y + 30, (y + 12,), 6.95, 5.65, 0.6, 1.75),
        p(x + 17, y + 28, x - 4, y + 55, 7.25, 0.094),
        bent(x + 10, y + 39, r, b, 7.3, 5.95, 13, -2.8, True),
        head(x + 16, y + 48, r - 11, b - 21, 6.95),
        path(
            f"{x + 6} {y + 51} L{x + 13} {y + 53} L{x + 13} {b - 17.5} L{r - 16} {b - 17.5} L{r - 14} {b - 11} L{x + 10} {b - 11} L{x + 6} {b - 13}"
        ),
    )


def dare(x=32, y=5, r=96, b=95):
    return ink(
        turn(x + 3, y + 6, x + 23, y + 25, 6.6, 5.7, -0.4),
        h(x - 1, y + 22, x + 32, 5.8),
        stem(x + 7, y + 25, b - 18, 6.35),
        v(x + 24, y + 25, b, 6.75),
        rail(x + 7, y + 37, x + 24, 5.4),
        rail(x + 7, y + 52, x + 24, 5.4),
        rise(x - 1, b - 13, x + 31, b - 26, 7.05),
        p(r - 18, y + 2, x + 30.5, y + 44, 7.25, 0.052),
        h(r - 23, y + 19, r, 5.85),
        p(r - 8, y + 23, x + 29, b, 7.45, 0.147),
        n(x + 34, y + 33, r, b - 1, 7.75, 0.076),
    )


def seek(x, y, r, b):
    c = (x + r) / 2 - 0.5
    return ink(
        h(x, y + 19, r, 6.3),
        hook(c, y, b, 7.55, 14),
        dot(c + 7, y + 2, r - 6, y + 13, 7.1),
        dot(x + 2, y + 34, c - 7, y + 49, 7.15),
        rise(x, b - 11, c - 6.5, y + 54, 7.7),
        p(r - 4, y + 33, c + 6, y + 53, 7.4, 0.063),
        n(c + 1, y + 35, r, b - 8, 8.2, 0.117),
    )


def small_moon(x=36, y=5, r=95, b=95):
    """肖."""
    c = (x + r) / 2
    return ink(
        v(c, y, y + 33, 7.65, 0.1, "flat"),
        dot(x + 4, y + 6, c - 9, y + 22, 7.7),
        p(r - 4, y + 6, c + 9, y + 24, 7.75, 0.043),
        v(x + 6, y + 29, b, 7.3, 0.25),
        gate(x + 6, y + 30, r - 6, b, 7.5, 6.05, 15),
        rail(x + 6, y + 47, r - 6, 5.7),
        rail(x + 6, y + 64, r - 6, 5.75),
    )


def hope(x=5, y=5, r=95, b=95):
    m = x + 0.41 * (r - x)
    return ink(
        p(r - 11, y + 2, x + 6, y + 23, 7.55, 0.053),
        dot(x + 10, y + 2, r - 6, y + 26, 7.4),
        h(x, y + 33, r, 6.15),
        p(m, y + 24.5, x - 3, b - 18, 7.55, 0.084),
        v(x + 15, y + 51, b - 13, 7.1, 0.1, "cut"),
        gate(x + 15, y + 52, r - 8, b - 12, 7.3, 6.05, 12),
        v((x + r) / 2 + 3, y + 42, b, 7.5, 0.05),
    )


def ticket(x=6, y=5, r=94, b=95):
    c = (x + r) / 2
    return ink(
        h(x, y + 4, r, 5.95),
        frame(x + 6, y + 18, r - 6, y + 39, w=6.75, t=5.45, inset=0.5, foot=1.95),
        stem(c - 8, y + 8, y + 36, 6.45),
        stem(c + 8, y + 8, y + 36, 6.45),
        h(x + 8, y + 46, r - 8, 5.75),
        h(x, y + 60, r, 6.05),
        hook(c, y + 64, b, 7.35, 14, 0, True),
        p(c - 15, y + 71.5, x - 2, b - 3, 7.15, 0.062),
        dot(c + 11, y + 68, r - 2, b - 4, 7.45),
    )


def capital(x=5, y=5, r=95, b=95):
    c = (x + r) / 2
    return ink(
        dot(c - 6, y, c + 5, y + 12, 7.7),
        h(x, y + 17, r, 6.3),
        frame(x + 10, y + 32, r - 10, y + 56, w=7.3, t=5.9, inset=0.7, foot=2.4),
        hook(c, y + 53, b, 7.65, 15, 0, True),
        p(c - 15, y + 65, x - 3, b - 5, 7.85, 0.069),
        dot(c + 12, y + 62, r, b - 7, 7.8),
    )


def hall_cover(y=22):
    return ink(
        dot(20, 8, 32, y - 2, 7.65),
        v(50, 5, y + 4, 7.7, 0.1, "flat"),
        p(79, 9, 66, y - 1, 7.6, 0.062),
        cover(6, y, 94, y + 16),
    )


def hall_top():
    return ink(
        hall_cover(20), frame(24, 34, 76, 50, w=7.1, t=5.4, inset=0.55, foot=1.75)
    )


def pig_year(x=5, r=62):
    """亥."""
    c = (x + r) / 2
    return ink(
        dot(c - 7, 5, c + 5, 17, 7.6),
        h(x, 21, r, 6.1),
        path(
            f"{c - 6} 25 L{c + 2} 28 L{x + 15} 47 L{r - 17} 44 L{r - 21} 50 L{x + 11} 54 L{x + 5} 48"
        ),
        p(r - 11, 34, x - 1, 76, 7.65, 0.1),
        p(r - 4, 51, x - 2, 95, 8.05, 0.139),
        dot(c + 2, 72, r, 91, 7.65),
    )


def qing(x=6, y=5, r=94, b=95):
    c = (x + r) / 2
    return ink(
        h(x + 5, y + 8, r - 4, 5.9),
        v(c, y, y + 37, 7.3, 0.05, "flat"),
        h(x + 9, y + 20, r - 9, 5.35),
        h(x, y + 32, r, 5.9),
        v(x + 11, y + 45, b, 7.1, 0.2, "cut"),
        gate(x + 11, y + 46, r - 11, b, 7.2, 5.55, 13),
        rail(x + 11, y + 59, r - 11, 5.15),
        rail(x + 11, y + 72, r - 11, 5.25),
    )


def trad_gate(x=13, y=9, r=87, b=95):
    """門."""
    return ink(
        v(x, y, b, 7.45, 0.15, "cut"),
        turn(x, y + 1, x + 29, y + 33, 6.9, 5.65, -0.3, True),
        rail(x, y + 13, x + 29, 5.35),
        rail(x, y + 25, x + 29, 5.6),
        v(r - 29, y, y + 33, 6.9, 0.05, "cut"),
        gate(r - 29, y + 1, r, b, 7.45, 5.65, 13),
        rail(r - 29, y + 13, r, 5.35),
        rail(r - 29, y + 25, r, 5.6),
    )


def roll(x, y, r, b, w):
    c = (x + r) / 2
    t = b - y
    a = y + t * 0.23
    d = y + t * 0.405
    s = y + t * 0.585
    l = c - (r - x) * 0.20
    z = c + (r - x) * 0.205
    return ink(
        dot(x + 9, y + 2, c - 13.75, a - 3.5, w),
        p(r - 9, y + 3, c + 11, a - 3.7, w + 0.1, 0.041),
        h(x + 6, a, r - 6, w * 0.8),
        h(x, d, r, w * 0.84),
        p(c, y, x, s + 0.11 * t, w + 0.3, 0.142),
        n(c + 8, a + 3, r, s + 0.08 * t, w + 0.8, 0.095),
        turn(l, s, z, b - t * 0.28, w, w * 0.78),
        path(
            f"{z - w / 2} {b - 0.32 * t} L{z + w / 2} {b - 0.32 * t} Q{z + w / 2} {b - 0.19 * t} {z - 2} {b - 0.18 * t} L{z - 12} {b - 0.285 * t} L{z - 5} {b - 0.27 * t}"
        ),
        lift(l, s + 0.12 * t, r - 9, b, w, 10),
    )


def flame_side(x=4, r=36):
    c = (x + r) / 2 + 0.5
    return ink(
        dot(x + 2, 28, x + 4, 51, 7.3),
        p(r - 1, 22, c + 1.5, 41, 7.15, 0.056),
        sweep(c, 5, x - 2, 95, 7.5),
        dot(c - 1, 56, r, 78, 7.35),
    )


def dark_thread(x=5, y=5, r=95, b=95):
    c = (x + r) / 2
    return ink(
        umbrella(x, y, r),
        path(
            f"{c - 4} {y + 22} L{c + 4} {y + 25} L{x + 15} {y + 48} L{r - 15} {y + 44} L{r - 24} {y + 51} L{x + 11} {y + 55} L{x + 5} {y + 48}"
        ),
        path(
            f"{r - 15} {y + 33} L{r - 7} {y + 37} Q{c + 7} {b - 23} {x + 14} {b - 12} L{r - 9} {b - 17} L{r - 6} {b - 11} L{x + 7} {b - 4} L{x + 1} {b - 12} Q{c} {b - 31} {r - 15} {y + 33}"
        ),
        dot(r - min(22, (r - x) * 0.295), b - 31, r - 1, b - 2, 8.1),
    )


def nine(x=5, y=5, r=95, b=95):
    m = x + (r - x) * 0.36
    return ink(
        sweep(m, y, x - 4, b, 7.8),
        path(
            f"{x} {y + 22.5} L{r - 23} {y + 22.5} L{r - 20} {y + 20} L{r - 13} {y + 24} L{r - 17} {b - 15} Q{r - 17} {b - 10} {r - 12} {b - 10} L{r - 8} {b - 10} L{r - 4} {b - 28} Q{r - 3} {b - 30} {r - 2} {b - 27} L{r} {b - 8} Q{r + 1} {b} {r - 12} {b - 1} Q{r - 26} {b - 1} {r - 25} {b - 15} L{r - 21} {y + 28.5} L{x + 4} {y + 28.5}"
        ),
    )


def ascent(x=5, y=6, r=95, b=95):
    c = (x + r) / 2
    return ink(
        path(
            f"{x + 3} {y + 4.5} L{c - 11} {y + 4.5} L{c - 8} {y + 3} L{c - 2} {y + 7} Q{c - 10} {y + 28} {x - 4} {y + 39} L{x - 5} {y + 37} Q{x + 13} {y + 21} {c - 12} {y + 10.5} L{x + 6} {y + 10.5}"
        ),
        dot(x, y + 16, x + 11, y + 27, 6.75),
        p(r - 14, y + 1, c + 6, y + 15, 6.95, 0.041),
        p(r - 3, y + 11, c + 15, y + 25, 6.95, 0.044),
        n(c + 1, y + 1, r + 1, y + 38, 7.65, 0.101),
        h(c - 15, y + 29, c + 14, 5.45),
        frame(x + 9, y + 42, r - 9, y + 63, w=6.7, t=5.35, inset=0.5, foot=1.55),
        dot(x + 13, y + 67.5, c - 5, b - 8, 6.7),
        p(r - 14, y + 70.5, c + 5, b - 6, 7.15, 0.039),
        h(x - 2, b - 9, r, 6.2),
    )


def see(x=46, y=9, r=86, base=61, b=95):
    """見."""
    return ink(
        frame(
            x,
            y,
            r,
            base,
            ((base - y - 5.5) / 3 + y, (base - y - 5.5) * 2 / 3 + y),
            6.95,
            5.55,
            0.5,
            foot=2.15,
        ),
        p(x + 10, base - 3, x - 12, b, 7.1, 0.201),
        lift(r - 10, base - 3, r + 8, b - 1, 7, 12, True),
    )


def words(x=4, y=5, r=38, b=95):
    """言 as a left radical."""
    c = (x + r) / 2
    return ink(
        dot(c - 7, y, c + 6, y + 13, 7.45),
        h(x, y + 19, r, 6.05),
        h(x + 4, y + 33, r - 2, 5.8),
        h(x + 4, y + 47, r - 2, 5.75),
        frame(x + 5, y + 61, r - 3, b - 3, w=6.55, t=5.9, inset=0.55, foot=2.9),
    )


def wilderness(x=6, y=5, r=94, b=95):
    c = (x + r) / 2
    return ink(
        grass(x, y, r, y + 18),
        dot(c - 7, y + 18, c + 4, y + 27, 6.85),
        h(x, y + 31, r, 5.9),
        path(
            f"{x + 11.5} {y + 35} L{x + 19} {y + 35} L{x + 19} {y + 46.5} L{r - 9} {y + 46.5} L{r - 5} {y + 52.5} L{x + 15} {y + 52.5} L{x + 11.5} {y + 50}"
        ),
        sweep(x + 16, y + 58, x - 4, b, 7.05),
        v(c, y + 58, b - 5, 7.1, 0.1, "cut"),
        lift(r - 16, y + 57, r, b - 2, 6.85, 8),
    )


def compact_heart(x, y, r, b):
    c = (x + r) / 2
    return ink(
        dot(x + 7, y + 2, x, b - 4, 6.95),
        lift(x + 17, y + 2, r - 14, b, 6.9, 8),
        dot(c - 3, y, c + 8, y + 11, 6.55),
        dot(r - 12, y + 1, r, b - 7, 7.1),
    )


def autumn_side(inset=0):
    """秋 after 扌 or 目. Give the closed eye more clearance."""
    return ink(
        flat_fall(55, 10, 28 + inset, 20, 6.95),
        h(29, 33, 58, 5.8),
        v(44, 15, 95, 7.15, 0.1),
        p(42, 36, 26 + inset * 2, 76, 6.85, 0.072),
        dot(46, 47, 58, 63, 6.45),
        dot(61, 26, 65, 48, 6.6),
        p(92, 24, 82, 48, 7.2, 0.068),
        sweep(75, 5, 53, 95, 7.4),
        n(76, 42, 96, 92, 7.95, 0.134),
    )


def ready_side(x=5, r=39):
    return ink(
        upturn(x + 7, 11, r - 4, 85, 7.05),
        turn(x + 7, 12, r - 1, 50, 6.85, 5.9, -0.35, True),
        rail(x + 7, 28, r - 1, 5.65),
        rail(x + 7, 43, r - 1, 5.75),
        dot(x + 19, 56, r + 1, 77, 7.05),
    )


def after_already(x=43):
    return ink(
        h(x + 1, 13, 92, 6.1),
        path(
            f"{x + 7} 25 L{x + 14} 27 L{x + 9} 41.5 L91 41.5 L95 47.5 L{x + 5} 47.5 L{x} 44"
        ),
        p(74, 17, x - 10, 95, 7.6, 0.204),
        lift(72, 44, 96, 93, 7.25, 13, True),
    )


def military(x=6):
    c = x + (95 - x) * 0.6
    return ink(
        h(x + 6, 12, c - 7, 5.85),
        h(x + 3, 31, 94, 6.15),
        sword(c, 5, 96, 94, 7.5),
        dot(c + 6, 9, 92, 23, 6.85),
        v(x + 9.25, 55, 83, 6.95, 0.05, "flat"),
        v(x + 20, 34, 80, 6.95, 0.05, "flat"),
        h(x + 20, 52, c - 3, 5.85),
        rise(x + 2, 92, c + 1, 69, 7.55),
    )


def together_cap(x=4, r=54):
    c = (x + r) / 2
    return ink(
        head(x, 6, r, 42, 7.65),
        h(x + 10, 40.5, r - 12, 5.75),
        dot(x + 4, 52, c - 9, 74, 6.85),
        dot(c - 3, 48, c + 3, 70, 6.75),
        p(r - 4, 51, c + 7, 84, 7.25, 0.035),
        rise(x - 1, 91, r, 76, 7.35),
    )


def odd(x=33):
    c = (x + 95) / 2
    return ink(
        h(x + 4, 17, 91, 5.95),
        p(c, 5, x + 1, 46, 7.5, 0.163),
        dot(c, 27, 89, 43, 7.05),
        h(x, 49, 96, 6.05),
        hook(84, 52, 95, 7.35, 13, 0, True),
        frame(x + 7, 63, 66, 86, w=6.65, t=5.6, inset=0.45, foot=2.5),
    )


def question_side(x=27):
    """疑 right of the ice radical."""
    return ink(
        lift(x + 5, 6, x + 31, 37, 6.6, 8),
        flat_fall(x + 27, 12, x + 5, 22, 6.85),
        p(x + 13, 41, x - 1, 60.25, 6.6, 0.062),
        h(x + 9, 47, x + 31, 5.45),
        h(x, 64, x + 29, 5.65),
        p(x + 19, 50, x - 3, 95, 7, 0.178),
        dot(x + 15, 72, x + 30, 86, 6.75),
        path(
            f"{x + 35} 10.5 L84 10.5 L87 9 L93 13 L78 30 L73 27 L82 16.5 L{x + 38} 16.5"
        ),
        dot(x + 36, 22, 82, 34.5, 6.35),
        path(
            f"{x + 33} 37.5 L86 37.5 L89 36 L96 40 L88 53 L86 52 L87 43.5 L{x + 35} 43.5"
        ),
        stem(76, 41, 84, 6.4),
        h(76, 59, 92, 5.5),
        p(x + 37, 55, x + 22, 95, 6.75, 0.094),
        n(x + 34, 67, 96, 94, 7.1, 0.057),
    )


def rice_middle(x, y, r, b):
    c = (x + r) / 2
    return ink(
        v(c, y, b, 6.85, 0.05),
        dot(x + 2, y + 7, c - 8, y + 24, 6.45),
        p(r - 2, y + 7, c + 7, y + 25, 6.6, 0.052),
        h(x, y + 31, r, 5.9),
        p(c - 3, y + 35, x - 2, b - 5, 6.75, 0.085),
        dot(c + 1, y + 40, r, b - 12, 6.6),
    )


def exchange_mouth(x=38, y=5, r=96, b=95):
    c = (x + r) / 2
    return ink(
        dot(x + 7, y, c - 6, y + 15, 7.25),
        p(r - 8, y + 1, c + 6, y + 17, 7.55, 0.047),
        frame(x + 5, y + 21, r - 8, y + 50, w=6.95, t=5.85, inset=0.55, foot=2.35),
        p(c - 8, y + 47, x - 4, b, 7.45, 0.192),
        lift(c + 6, y + 47, r, b - 2, 7.2, 12, True),
    )


def single_side(x=35, y=5, r=96, b=95):
    c = (x + r) / 2
    return ink(
        dot(x + 10, y + 1, c - 7, y + 15, 7.45),
        p(r - 11, y + 2, c + 8, y + 16, 7.55, 0.064),
        frame(x + 6, y + 21, r - 6, y + 56, (y + 36,), 6.85, 5.55, 0.5, foot=1.95),
        v(c, y + 24, b, 7.2, 0.05),
        h(x, y + 68, r, 6.3),
    )


def coupling():
    """耒."""
    return ink(
        h(7, 19, 41, 5.9),
        h(10, 34, 39, 5.65),
        h(4, 49, 42, 5.95),
        v(24, 5, 95, 7.05, 0.1),
        p(20, 52, 4, 85, 7.05, 0.079),
        dot(26, 57, 40, 77, 6.95),
    )


def boat_side():
    return ink(
        p(26, 6, 18, 19, 7.25, 0.037),
        sweep(14, 17, 3, 95, 6.75),
        gate(14, 18, 39, 95, 6.95, 5.85, 12),
        dot(20, 28, 31, 42, 6.45),
        h(4, 48, 45, 6),
        dot(19, 60, 31, 76, 6.45),
    )


def rice_top(x, y, r, b):
    c = (x + r) / 2
    a = y + round(0.41 * (b - y))
    return ink(
        v(c, y, b, 7.05, 0.05, "cut"),
        dot(x + 7, y + 3, c - 9, a - 4, 6.85),
        p(r - 7, y + 2.5, c + 9, a - 3.75, 7, 0.064),
        h(x, a, r, 5.9),
        p(c - 3.5, a + 3, x - 1, b, 7, 0.078),
        n(c + 5, a + 3, r + 1, b - 2, 7.55, 0.101),
    )


def square_side():
    """方."""
    return ink(
        dot(15, 6, 27, 18, 7.2),
        h(4, 25, 42, 5.95),
        sweep(19, 29, 3, 95, 7.1),
        bent(19, 45, 39, 94, 6.85, 5.75, 12, -2.15, True),
    )


def insect(x, r):
    c = (x + r) / 2 - 0.3
    edge, width, inset = (1.3, 5.8, 0.35) if r - x < 32 else (2.5, 6.15, 0.4)
    return ink(
        frame(x + edge, 24, r - edge, 57, w=width, t=5.7, inset=inset, foot=2.3),
        v(c, 5, 81, 6.6, end="flat"),
        rise(x, 90, r - 1, 72, 7.15),
        dot(r - 9, 64, r + 2, 82, 6.55),
    )


def deer(x, y, r, b):
    """鹿, leaving space below the shorter form for 米."""
    m = (x + r) / 2
    compact = b - y < 70
    a = y + (19.5 if compact else 27)
    stop = a + (14 if compact else 23)
    return ink(
        dot(m - 7, y - 0.8, m + 4, y + 6, 6.95),
        h(x, y + 10.4, r, 5.7),
        sweep(x, y + 9, 5, b if not compact else b + 11, 7.25),
        turn(x, a, r - 9, stop + 1.75, 6.75, 5.35, -0.5, True),
        rail(x, stop - 5.35, r - 9, 5.35),
        stem(m - 13, y + 14, stop, 6.65),
        stem(m + 7, y + 14, stop, 6.65),
        compare(x + 4, stop + 3.5, r, b)
        if not compact
        else ink(
            v(x + 10, stop + 2.8, b - 3.2, 6.6, 0.05, "flat"),
            h(x + 10, stop + 6, m - 6, 5.2),
            rise(x + 4, b + 1, m - 2, b - 7, 6.55),
            flat_fall(r - 7, stop + 3, m + 4, stop + 10, 6.45),
            lift(m + 4, stop + 2.9, r, b - 1, 6.9, 8.1),
        ),
    )


def woman_base():
    return ink(
        h(6, 58, 94, 6.15),
        path("43 48 L51 50 L39 71 Q83 81 88 91 Q87 96 82 94 Q58 81 31 76 L29 72"),
        p(67, 61, 11, 95, 7.75, 0.176),
    )


def mountain_end():
    return ink(
        v(45, 14, 34, 7, 0.25, "cut"),
        v(66, 5, 30, 7.35, 0, "flat"),
        v(88, 13, 34, 7, -0.2, "cut"),
        rail(45, 27, 88, 6),
        h(38, 41, 96, 6.2),
        p(64, 46, 57, 60, 7.5, 0.005),
        v(44, 57, 94, 6.75, 0.3, "cut"),
        gate(44, 58, 90, 95, 6.85, 5.6, 9),
        stem(59, 61, 89, 6.55),
        stem(74, 61, 88, 6.45),
    )


def mound_right():
    """Right 阝 in 郁 and 郎."""
    return ink(
        v(65, 11, 95, 7.15, 0.1),
        path(
            "65 11.5 L84 11.5 L87 10.5 L94 15.5 L81 43 Q98 58 94 72 Q92 79 84 80 L72 70 Q70 68 73 69 Q92 75 86 59 L74 43 L85 17.5 L65 17.5"
        ),
    )


def author_right():
    """Narrow 者 in 诸 and 渚."""
    return ink(
        h(38, 20, 80, 5.95),
        v(56, 5, 41, 7.15, 0.05, "flat"),
        h(32, 38, 96, 6.3),
        p(84, 10, 28, 79, 7.75, 0.08),
        frame(50, 56, 88, 92, (71,), 7.05, 5.75, 0.6, foot=2.65),
    )


def horn_side():
    """Left 角 without the central stem."""
    return ink(
        p(22, 7, 4, 38, 7.15, 0.058),
        path("17 13.5 L34 13.5 L37 12.5 L43 16.5 L29 36.3 L23 35.2 L32 19.5 L14 19.5"),
        sweep(12, 31, 3, 95, 6.35),
        gate(13, 34, 44, 95, 6.75, 5.5, 10),
        rail(13, 50, 44, 5.2),
        rail(12, 66, 44, 5.25),
    )
