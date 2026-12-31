"""Pen forms for the independent homepage study. No source font is involved.

Draw in a 100 x 100 square, y down. Horizontal bounds refer to the top edge,
uprights run along their centre, and a framed counter includes the lower rail.
Keep the full-size bar and bowl for the earlier lettering in the 1000 grid.
"""

import re
from math import hypot


def _contour(data, scale=1):
    points = re.sub(r"-?\d+(?:\.\d+)?", lambda m: str(round(float(m[0]) * scale)), data)
    return f"M{points} Z"


def path(data):
    """One closed contour from the component grid, resolved once to 1000 units."""
    return _contour(data, 10)


def ink(*paths):
    return "\n".join(filter(None, paths))


def bar(x, y, right, thickness=62):
    """Cut entry, nearly level body and an angled shoulder with a short return."""
    length = right - x
    w = thickness
    if length < 140:
        return _rail(x, y, right, w)
    z = y - 0.014 * length
    a = min(w, 0.23 * length)
    start = x + 0.54 * a
    mid, avg = x + 0.45 * length, (y + z) / 2
    end = right - 0.69 * a
    return _contour(
        f"{x} {y - 5} Q{x + a * 0.24} {y + 2} {start + 7} {y + 2} "
        f"Q{mid} {avg - 1} {end - a * 0.72} {z - 2} L{end - 3} {z - 14} "
        f"Q{end + 7} {z - 17} {end + 17} {z - 7} L{right - 4} {z + w - 22} "
        f"L{right - 1} {z + w - 5} L{right - 14} {z + w + 2} "
        f"Q{mid} {avg + w - 1} {start + 8} {y + w + 5} L{start - 7} {y + w + 3} "
        f"Q{x + 8} {y + w - 1} {x} {y - 5}"
    )


def _rail(x, y, r, w, rise=None):
    z = y - ((r - x) * 0.014 if rise is None else rise)
    mid, avg = (x + r) / 2, (y + z) / 2
    if w >= 50:
        return _contour(
            f"{x} {y - 1} Q{mid} {avg} {r} {z - 2} L{r} {z + w + 1} "
            f"Q{mid} {avg + w + 1} {x} {y + w + 1}"
        )
    # Dense boxes have less room for the internal rails to swell at the join.
    relief = w * 0.0575
    return _contour(
        f"{x} {y} Q{mid} {avg + relief * 0.68} {r} {z - 1} L{r} {z + w + 0.5} "
        f"Q{mid} {avg + w - 1.4 * relief} {x} {y + w + 1.5}"
    )


def bowl(x, y, r, b, w=72, *, inset=15, foot=28, rail=56, inside=()):
    """Three strokes with an open inner shoulder and two distinct cut feet."""
    left, right = x + inset, r - inset
    wall = w - 3
    m = (y + b) / 2
    z = y - (r - x) * 0.014
    cap = r - w * 0.74 - 4.5
    return ink(
        _contour(
            f"{x} {y - 17} L{x + 12} {y - 19.5} L{x + w + 2} {y + 5.5} "
            f"Q{x + w + inset * 0.42 - w * 0.022} {m} {left + wall} {b + 3} "
            f"L{left + wall - 9} {b + foot - 8} L{left + 11} {b + foot} L{left} {b - 6} "
            f"Q{x + inset * 0.6 + w * 0.07} {m} {x} {y - 17}"
        ),
        _contour(
            f"{x + 40} {y + 1} Q{(x + r) / 2} {(y + z) / 2} {cap - 28} {z - 1} "
            f"L{cap} {z - 15} L{cap + 14} {z - 13} L{r + 1} {z + 27} L{r - 9} {z + 55} "
            f"Q{r - inset * 0.64 - w * 0.08} {m} {right} {b + 7} L{right - 21} {b + foot - 8} "
            f"L{right - wall + 19} {b + foot} L{right - wall} {b - 9} "
            f"Q{r - w - inset * 0.5 + 3} {m} {r - w - 6} {z + rail + 1} "
            f"Q{(x + r) / 2} {(y + z) / 2 + rail} {x + 41} {y + rail + 1}"
        ),
        _rail(x + 45, b - rail, r - 44, rail),
        *(_rail(x + w * 0.64, pos, r - w * 0.66, rail - 4) for pos in inside),
    )


def h(x, y, r, w=6.2):
    """Free horizontal. Keep the entry shorter in narrow components."""
    if r - x >= 15:
        return bar(round(x * 10), round(y * 10), round(r * 10), round(w * 10))
    return path(
        f"{x} {y} L{r - 3} {y - 0.3} Q{r + 1} {y + w * 0.7} {r - 0.5} {y + w - 0.3} L{x + 2} {y + w}"
    )


def rail(x, y, r, w=5.8, rise=None):
    """Joined horizontal, also used for the slanted rail inside a turn."""
    return _rail(x * 10, y * 10, r * 10, w * 10, None if rise is None else rise * 10)


def v(x, y, b, w=7.7, dx=0, end="tip", *, join=False):
    """Keep the stem straight between its sloped entry and its foot."""
    x, y, b, w, dx = (n * 10 for n in (x, y, b, w, dx))
    left, right = x - w / 2, x + w / 2
    lo, hi = x + dx - w / 2, x + dx + w / 2
    mid = (y + b) / 2
    taper = w * 0.052
    if join:
        start = f"{left} {y}"
        top = f"{start} L{right} {y}"
    else:
        start = f"{left - 1} {y - 2}"
        top = f"{start} L{left + 18} {y - 4.5} L{right - 6} {y + 17} L{right} {y + 25}"
    if end == "tip":
        depth = min(110, (b - y) * 0.23)
        tail = (
            f"{hi - 3} {b - depth} Q{hi - 5} {b - 33} {lo + 0.46 * w} {b} "
            f"L{lo + 0.28 * w} {b - 7} L{lo + 3} {b - 40}"
        )
    elif end == "cut":
        tail = f"{hi} {b - 29.5} L{hi - 13} {b - 11} L{lo + 9} {b + 1} L{lo} {b - 28}"
    elif end == "flat":
        tail = f"{hi} {b} L{lo} {b}"
    else:
        raise ValueError(f"Unexpected terminal {end}")
    return _contour(
        f"{top} Q{right + dx / 2 - taper} {mid} {tail} Q{left + dx / 2 + taper} {mid + 3} {start}"
    )


def stem(x, y, b, w=7.5, dx=0):
    return v(x, y, b, w, dx, "flat", join=True)


def hook(x, y, b, w=7.8, tail=15, dx=0, join=False):
    """A short upturned finish for 丁 or the right side of 月."""
    a = w / 2
    r = x + dx
    top = (
        f"{x - a} {y} L{x + a} {y} "
        if join
        else f"{x - a} {y + 1} Q{x - a - 0.25} {y - 0.7} {x - a + 1.8} {y - 0.25} Q{x + a + 0.18} {y + 0.9} {x + a} {y + 2.7} "
    )
    return path(
        top
        + f"L{r + a} {b - 12} Q{r + a + 0.2} {b - 4.2} {r - 1.9} {b - 0.3} Q{r - 3.3} {b + 0.9} {r - 4.7} {b - 1.1} L{r - tail} {b - 8.9} Q{r - tail - 1.6} {b - 10.5} {r - tail + 1.1} {b - 10} L{r - a - 2.6} {b - 9.35} Q{r - a} {b - 9.1} {r - a} {b - 12.2}"
    )


def frame(x, y, r, b, lines=(), w=7.3, t=5.9, inset=1.25, foot=2.7):
    """The two feet are not mirror images. Internal rails hold their own weight."""
    outside = bowl(
        *[round(i * 10) for i in (x, y, r, b, w)],
        inset=round(inset * 10),
        foot=round(foot * 10),
        rail=round(t * 10),
    )
    return ink(outside, *(rail(x + w * 0.6, z, r - w * 0.6, t - 0.3) for z in lines))


def turn(x, y, r, b, w=7.3, t=6, dx=-0.6, join=False):
    """Horizontal turning down. Lighter inside corner, raised shoulder."""
    a = w / 2
    z = y - (r - x) * 0.014
    left = (
        f"L{x} {y + t}"
        if join
        else f"L{x + 3.1} {y + t} Q{x + 1} {y + t} {x} {y + 0.2}"
    )
    return path(
        f"{x} {y + 0.2} L{r - a - 3} {z} L{r - a} {z - 1.25} Q{r - a + 1.1} {z - 1.7} {r - a + 2.2} {z - 0.9} L{r + a + 0.5} {z + 2.2} L{r + a} {z + 4.6} L{r + dx + a} {b} L{r + dx - a} {b + 0.3} L{r - a} {z + t} {left}"
    )


def gate(x, y, r, b, w=7.6, t=6.1, tail=15, dx=0, join=True):
    z = y - (r - x) * 0.014
    return ink(
        turn(x, y, r, z + t + 0.8, w, t, 0, join),
        hook(r, z + t * 0.65, b, w, tail, dx, True),
    )


def p(x, y, l, b, w=8.1, bend=0.18):
    """Left falling stroke. Place the shoulder by its centre and let the tip release."""
    dx, dy = x - l, b - y
    length = hypot(dx, dy)
    u, v = w * dy / length / 2, w * dx / length / 2
    q, s = (x + l) / 2 + dy * bend, (y + b) / 2 + dx * bend
    return path(
        f"{x - u} {y - v + 0.55} Q{x - u + 0.45} {y - v - 1.35} {x - u + 2.2} {y - v - 0.9} "
        f"Q{x + u + 1.25} {y + v - 1.5} {x + u} {y + v + 1.1} "
        f"Q{q + u * 1.23} {s + v * 1.23} {l + 1.1} {b + 0.5} Q{l - 1.75} {b + 1.4} {l} {b - 0.9} "
        f"Q{q - u * 0.91} {s - v * 0.91} {x - u} {y - v + 0.55}"
    )


def sweep(x, y, l, b, w=7.7):
    """Extended upright releasing into a left sweep for 广 or 厂."""
    a = w / 2
    d = b - y
    return path(
        f"{x - a} {y + 0.4} Q{x - a - 0.35} {y - 1.5} {x - a + 2} {y - 0.75} L{x + a} {y + 1.35} C{x + a} {b - 0.53 * d} {x + a + 1} {b - (x - l) * 0.51} {l + 1} {b + 0.3} Q{l - 1.75} {b + 1.35} {l - 0.2} {b - 0.95} C{x - a - 0.1} {b - (x - l) * 0.96} {x - a + 1} {b - 0.55 * d} {x - a} {y + 0.4}"
    )


def n(x, y, r, b, w=9, bend=0.16):
    """Right fall, broad at the heel with a short lifted terminal."""
    dx, dy = r - x, b - y
    q, s = (x + r) / 2 - dy * bend, (y + b) / 2 + dx * bend
    return path(
        f"{x - 1.9} {y + 0.5} Q{x - 1.35} {y - 1.55} {x + 1.95} {y - 1.2} Q{q + 2.2} {s - 4} {r - 0.95} {b - w * 0.69} Q{r + 1.85} {b - w * 0.55} {r - 0.35} {b - w * 0.42} L{r - w * 0.83} {b - 0.55} Q{r - w - 1.2} {b + 0.65} {r - w - 3} {b - 1.35} Q{q - 3.85} {s + 1.65} {x - 1.9} {y + 0.5}"
    )


def dot(x, y, r, b, w=7.4):
    """Use two planes for a rightward dot, a fuller belly for a leftward one."""
    x, y, r, b, w = (n * 10 for n in (x, y, r, b, w))
    dx, dy = r - x, b - y
    length = hypot(dx, dy)

    def pt(t, a):
        return f"{x + dx * t - a * dy * w / length} {y + dy * t + a * dx * w / length}"

    if dx > 0:
        return _contour(
            f"{pt(0.02, 0.09)} L{pt(0.025, -0.10)} Q{pt(0.63, -0.61)} {pt(0.93, -0.33)} "
            f"L{pt(1, -0.02)} L{pt(0.946, 0.32)} Q{pt(0.867, 0.58)} {pt(0.714, 0.425)}"
        )
    return _contour(
        f"{pt(0, 0.08)} L{pt(0.06, -0.16)} Q{pt(0.52, -0.5)} {pt(0.81, -0.46)} "
        f"L{pt(0.985, -0.28)} Q{pt(1.043, 0.01)} {pt(0.917, 0.42)} "
        f"L{pt(0.797, 0.4525)} Q{pt(0.54, 0.3625)} {pt(0, 0.08)}"
    )


def rise(x, y, r, t, w=7.4):
    """Rising stroke, loaded at the foot and thinning towards the top."""
    return path(
        f"{x} {y - w} Q{(x + r) / 2} {(y - w + t) / 2 + 1.15} {r - 1.5} {t - 0.8} Q{r + 1.65} {t - 1.25} {r - 0.15} {t + 1.3} Q{(x + r) / 2 + 3} {(y + t) / 2 + 2.75} {x + 4.25} {y + 0.4} Q{x + 2.2} {y + 1.4} {x} {y - w}"
    )


def lift(x, y, r, b, w=7.6, height=15, join=False):
    """Vertical, turn at the foot, then lift up a short right hook."""
    a = w / 2
    top = (
        f"{x - a} {y} L{x + a} {y}"
        if join
        else f"{x - a} {y + 1} Q{x - a - 0.25} {y - 0.8} {x - a + 2} {y - 0.2} L{x + a} {y + 1.7}"
    )
    corner = min(10, (r - x) * 0.32)
    return path(
        top
        + f" L{x + a} {b - 11.5} Q{x + a} {b - 7.25} {x + corner} {b - 7.2} Q{(x + r) / 2 + 3} {b - 6.95} {r - 8.6} {b - 7.8} Q{r - 6.2} {b - 8} {r - 5.7} {b - 10.3} L{r - 3.3} {b - 5 - height} Q{r - 2.2} {b - 7 - height} {r - 1.65} {b - 4.9 - height} L{r - 0.4} {b - 10.5} L{r + 1.5} {b - 6.4} Q{r + 2.6} {b - 2.25} {r - 5} {b - 1.3} Q{(x + r) / 2} {b + 0.55} {x + corner - 4} {b - 0.5} Q{x - a} {b - 1} {x - a} {b - 10.5}"
    )
