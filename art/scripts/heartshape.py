"""The heart of "A broken heart": its outline and the line it is broken along, for the two props (props_dinner.py) and for
the cutscene that fits them together (cinema/shots/death_broken.py). Studs; x to the right, y up, the notch on top."""

import math

WIDE = 1.5
# The break, from the notch down to the tip: (x, how far down it is, 0..1). Uneven, as a break is.
BREAK = [(0.0, 0.0), (-0.05, 0.1), (0.13, 0.24), (-0.12, 0.4), (0.1, 0.53), (-0.09, 0.69), (0.06, 0.84), (0.0, 1.0)]
K = WIDE / 32.0


def point(t):
    x = 16 * math.sin(t) ** 3
    y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
    return x * K, (y + 2.6) * K


NOTCH, TIP = point(0.0)[1], point(math.pi)[1]


def broken():
    return [(x, NOTCH + (TIP - NOTCH) * d) for x, d in BREAK]


def half(side, n=30):
    """(outer curve, the break): both from the notch to the tip. side 1: the right half (+x), -1: the left one."""
    return [(side * point(math.pi * k / n)[0], point(math.pi * k / n)[1]) for k in range(n + 1)], broken()


def middle(side):
    """The middle of a half's box: where its prop's pivot is, from the whole heart's. (The right half stops a little above the
    tip, where the break has crossed over: the props' own sizes, art/blend/Props.blend.)"""
    curve, _ = half(side)
    wide, tall = (0.87, 1.274) if side > 0 else (0.88, 1.355)
    top = max(p[1] for p in curve)
    return side * (WIDE / 2 - wide / 2), top - tall / 2
