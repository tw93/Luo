"""Pen forms for the independent homepage study. No source font is involved.

Draw in a 100 x 100 square, y down. Horizontal bounds refer to the top edge,
uprights run along their centre, and a framed counter includes the lower rail.
Keep the full-size bar and bowl for the earlier lettering in the 1000 grid.
"""

import re
from math import hypot


def bar(x, y, right, thickness=60):
    """Level body, cut entry and a short shoulder. Keep the far end substantial."""
    end = y - round((right - x) * 0.014)
    t = thickness
    return (
        f"M{x} {y + 2} L{right - 70} {end + 2} L{right - 47} {end - 4} "
        f"Q{right - 38} {end - 7} {right - 29} {end + 2} L{right - 3} {end + t - 20} "
        f"Q{right + 6} {end + t - 3} {right - 13} {end + t} L{x + 33} {y + t} "
        f"Q{x + 20} {y + t} {x + 15} {y + t - 12} Z"
    )


def bowl(x, y, r, b, w=72, *, inset=15, foot=28, rail=56):
    """Frame measured to the bottom rail. Feet end on separate oblique cuts."""
    left = x + inset
    right = r - inset
    wall = w - 5
    return (
        f"M{x} {y - 14} Q{x - 1} {y - 24} {x + 12} {y - 20} L{x + w} {y + 2} "
        f"L{left + wall} {b + 4} Q{left + wall} {b + 17} {left + wall - 10} {b + 20} "
        f"L{left + 11} {b + foot} L{left} {b - 1} Z\n"
        f"M{x + 39} {y + 2} L{r - 84} {y - 5} L{r - 58} {y - 16} Q{r - 49} {y - 20} {r - 38} {y - 13} "
        f"L{r + 2} {y + 21} L{r - 5} {y + 47} L{right} {b + 12} L{right - wall + 12} {b + foot - 8} "
        f"L{right - wall} {b + 1} L{r - w - 4} {y + rail - 6} L{x + 43} {y + rail} Z\n"
        f"M{x + 47} {b - rail} L{r - 55} {b - rail - 6} L{r - 49} {b - 6} L{x + 48} {b} Z"
    )


def ink(*paths):
    return "\n".join(filter(None, paths))


def path(data):
    """One closed contour, resolved once to the study's 1000 units."""
    return (
        "M"
        + re.sub(r"-?\d+(?:\.\d+)?", lambda m: str(round(float(m[0]) * 10)), data)
        + " Z"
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
    t = y - ((r - x) * 0.014 if rise is None else rise)
    return path(f"{x} {y} L{r} {t} L{r} {t + w} L{x} {y + w}")


def v(x, y, b, w=7.7, dx=0, end="tip"):
    """Vertical with an independent entry and descending foot."""
    a = w / 2
    r = x + dx
    top = f"{x - a} {y + 1} Q{x - a - 0.2} {y - 0.8} {x - a + 1.9} {y - 0.25} Q{x + a + 0.25} {y + 1.1} {x + a} {y + 2.8} "
    if end == "tip":
        tail = f"L{r + a - 0.22} {b - 7.7} Q{r + a - 0.3} {b - 4} {r + 0.15} {b - 0.05} Q{r - 0.8} {b + 1.1} {r - 1.5} {b - 0.55} L{r - a + 0.35} {b - 5.45}"
    elif end == "cut":
        tail = f"L{r + a - 0.18} {b - 3.5} Q{r + a - 0.2} {b - 1.6} {r + a - 1.7} {b - 1.2} L{r - a + 1.3} {b} L{r - a + 0.22} {b - 3.2}"
    elif end == "flat":
        tail = f"L{r + a} {b} L{r - a} {b}"
    else:
        raise ValueError(f"Unexpected terminal {end}")
    return path(top + tail)


def stem(x, y, b, w=7.5, dx=0):
    a = w / 2
    return path(f"{x - a} {y} L{x + a} {y} L{x + dx + a} {b} L{x + dx - a} {b}")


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
    """Asymmetric cut on the diagonal. The input points are on the spine."""
    dx, dy = r - x, b - y
    z = w / hypot(dx, dy)

    def pt(t, a):
        return f"{x + dx * t - dy * z * a:.4f} {y + dy * t + dx * z * a:.4f}"

    return path(
        f"{pt(0.06, 0.15)} Q{pt(-0.12, -0.09)} {pt(0.11, -0.22)} C{pt(0.54, -0.64)} {pt(0.9, -0.64)} {pt(1, -0.28)} Q{pt(1.045, 0.19)} {pt(0.9, 0.39)} Q{pt(0.8, 0.52)} {pt(0.69, 0.41)} L{pt(0.06, 0.15)}"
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
