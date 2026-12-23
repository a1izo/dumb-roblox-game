"""The upstairs hall of an old house at night (the death "Taken by the Dark": cinema/shots/death_dark.py). It runs north from
where they stand (the set's origin, plan.HALLWAY) to a tall window with the moon in it; doors down both sides, a red runner,
three lamps on cords that one switch turns on, on the east wall at the right hand. South of them it goes on a little, into the dark.
What moves or is taken (the switch's lever, the coat stand, the hat, the torch on the little table) is the shot's own."""

import math

from maps import kit
from maps.venues.sets import plan as P

OX, OZ = P.HALLWAY
HX, Z0, Z1, H = 4.0, -33.0, 11.0, 10.0  # the faces of its walls
LAMPS = (-3.4, -14.0, -24.6)
SWITCH = (HX, 4.35, -0.75)
TABLE = (3.2, -5.0)  # its top at 2.7
DOORS = ((-1, -9.5), (-1, -20.0), (1, -14.5), (1, -25.5), (-1, 5.5), (1, 7.5))
PICTURES = ((-1, -3.6, "BookBlue"), (-1, -14.8, "BookGreen"), (1, -9.6, "BookBlue"), (1, -20.0, "BookRed"), (-1, -26.0, "BookGreen"))


def door(s, side, z):
    x = OX + side * HX
    for dz in (-1.95, 1.95):
        s.box("Wood", (x - side * 0.12, 3.75, OZ + z + dz), (0.24, 7.5, 0.42))
    s.box("Wood", (x - side * 0.14, 7.6, OZ + z), (0.28, 0.5, 4.5))
    s.box("Wood", (x - side * 0.2, 7.92, OZ + z), (0.4, 0.14, 4.8))
    s.box("WoodFloorDark", (x - side * 0.05, 3.7, OZ + z), (0.1, 7.4, 3.5))
    for y, h in ((5.6, 2.5), (2.2, 3.0)):
        for dz in (-0.8, 0.8):
            s.box("Wood", (x - side * 0.12, y, OZ + z + dz), (0.05, h, 1.2))
            s.box("WoodFloorDark", (x - side * 0.15, y, OZ + z + dz), (0.03, h - 0.36, 0.84))
    s.box("Brass", (x - side * 0.13, 3.5, OZ + z + 1.45), (0.05, 0.66, 0.26))
    s.cylinder("Brass", (x - side * 0.26, 3.5, OZ + z + 1.45), 0.13, 0.16, 14)


def window(s):
    """The tall window at the north end: moonlight through old glass, its curtains tied back."""
    z = OZ + Z0
    s.box("WindowMoon", (OX, 5.7, z - 0.34), (4.6, 7.4, 0.06))
    for x, w in ((-2.36, 0.3), (0.0, 0.16), (2.36, 0.3)):
        s.box("Wood", (OX + x, 5.7, z - 0.1), (w, 7.4, 0.34))
    for y, h in ((2.0, 0.24), (4.45, 0.1), (6.9, 0.1), (9.35, 0.3)):
        s.box("Wood", (OX, y, z - 0.1), (4.9, h, 0.34))
    s.box("Wood", (OX, 1.86, z + 0.2), (5.4, 0.16, 0.8))
    s.tube("Brass", (OX - 3.5, 9.62, z + 0.5), (OX + 3.5, 9.62, z + 0.5), 0.07, 10)
    for side in (-1, 1):
        s.lathe("Brass", (OX + side * 3.55, 9.52, z + 0.5), [(0.0, 0.0), (0.14, 0.05), (0.16, 0.12), (0.0, 0.24)], 12)
        for k in range(7):  # (each fold: full at the rod, gathered at the tie, loose below it)
            x0 = OX + side * (1.9 + 0.24 * k)
            x1 = OX + side * (2.72 + 0.11 * k)
            x2 = OX + side * (2.45 + 0.17 * k)
            dz = 0.5 + 0.09 * (1 if k % 2 else -1)
            s.tube("FabricRed", (x1, 3.9, z + 0.5), (x0, 9.55, z + dz), 0.15, 8)
            s.tube("FabricRed", (x2, 0.1, z + dz), (x1, 3.9, z + 0.5), 0.14, 8)
        s.tube("Gold", (OX + side * 2.6, 3.92, z + 0.62), (OX + side * 3.5, 3.92, z + 0.62), 0.09, 8)


def table(s):
    """The half-moon table under the picture: a vase of dry flowers, two books; the torch on it is the shot's."""
    x, z = OX + TABLE[0], OZ + TABLE[1]
    s.box("Wood", (x + 0.1, 2.6, z), (1.4, 0.18, 3.6))
    s.box("WoodPanel", (x + 0.16, 2.3, z), (1.2, 0.44, 3.3))
    s.cylinder("Brass", (x - 0.5, 2.3, z), 0.07, 0.1, 10)
    for dz in (-1.45, 1.45):
        for dx in (-0.36, 0.6):
            s.lathe("Wood", (x + dx, 0.0, z + dz), [(0.07, 0.0), (0.11, 0.1), (0.07, 0.3), (0.13, 1.2), (0.09, 1.35), (0.15, 1.5), (0.15, 2.1)], 12)
    s.lathe("BookBlue", (x + 0.2, 2.69, z - 1.15), [(0.16, 0.0), (0.3, 0.3), (0.32, 0.6), (0.14, 1.0), (0.12, 1.15), (0.2, 1.26)], 20)
    for k, (mat, w, d) in enumerate((("BookRed", 0.8, 1.1), ("BookTan", 0.74, 1.0))):
        s.box(mat, (x + 0.15, 2.78 + 0.17 * k, z + 1.05), (w, 0.16, d), 6 - 15 * k)
    for k in range(7):
        a = 0.9 * k
        r = 0.3 + 0.1 * (k % 3)
        top = (x + 0.2 + r * math.cos(a) * 0.8, 4.75 + 0.2 * (k % 4), z - 1.15 + r * math.sin(a))
        s.tube("WoodFloorDark", (x + 0.2, 3.8, z - 1.15), top, 0.022, 5)
        s.lathe("Manila" if k % 2 else "BookTan", top, [(0.0, -0.1), (0.13, 0.0), (0.15, 0.12), (0.0, 0.2)], 9)


def silhouette(s, side, z):
    """What the frames hold: the family as cut paper, a black head and shoulders on a cream round."""
    x = OX + side * (HX - 0.02)
    at = lambda d, y, dz=0.0: (x - side * d, 5.9 + y, z + dz)  # noqa: E731
    s.tube("BookTan", at(0.1, 0.06), at(0.185, 0.06), 0.66, 28)
    look = 1 if (int(abs(z)) % 2) else -1
    s.tube("BlackMetal", at(0.1, 0.2, 0.02 * look), at(0.2, 0.2, 0.02 * look), 0.22, 20)
    s.box("BlackMetal", at(0.16, 0.13, 0.21 * look), (0.08, 0.09, 0.12))  # (a nose)
    s.box("BlackMetal", at(0.16, -0.06), (0.08, 0.24, 0.18))
    s.tube("BlackMetal", at(0.1, -0.26, -0.18), at(0.2, -0.26, -0.18), 0.14, 14)
    s.tube("BlackMetal", at(0.1, -0.26, 0.18), at(0.2, -0.26, 0.18), 0.14, 14)
    s.box("BlackMetal", at(0.16, -0.26), (0.08, 0.27, 0.38))
    s.box("BlackMetal", at(0.16, -0.36), (0.08, 0.14, 0.62))


def build(s):
    x0, x1, z0, z1 = OX - HX, OX + HX, OZ + Z0, OZ + Z1
    kit.floor(s, x0 - 0.5, z0 - 0.5, x1 + 0.5, z1 + 0.5, "WoodFloorDark")
    kit.ceiling(s, x0 - 0.5, z0 - 0.5, x1 + 0.5, z1 + 0.5, H, "CeilingPlasterDark", beams=None)
    length = z1 - z0
    for side in (-1, 1):
        x = OX + side * HX
        mid = (z0 + z1) / 2
        s.box("WallHall", (x + side * 0.5, H / 2, mid), (1.0, H, length + 1.0))
        k = 0
        while z0 + 0.5 + 1.1 * k < z1:  # (its stripes)
            s.box("WallHallStripe", (x - side * 0.004, 6.4, z0 + 0.5 + 1.1 * k), (0.012, 6.2, 0.5))
            k += 1
        spans = []  # (the wainscot, broken at the doors)
        at = z0
        for z in sorted(OZ + dz for dside, dz in DOORS if dside == side):
            spans.append((at, z - 2.16))
            at = z + 2.16
        spans.append((at, z1))
        for a, b in spans:
            m, w = (a + b) / 2, b - a
            s.box("WoodPanel", (x - side * 0.04, 1.6, m), (0.08, 3.2, w))
            s.box("Wood", (x - side * 0.1, 3.24, m), (0.2, 0.16, w))
            s.box("Wood", (x - side * 0.09, 0.28, m), (0.18, 0.56, w))
            n = max(1, round(w / 2.4))
            for k in range(n):
                s.box("Wood", (x - side * 0.09, 1.86, a + (k + 0.5) * w / n), (0.05, 2.0, w / n - 0.7))
                s.box("WoodPanel", (x - side * 0.12, 1.86, a + (k + 0.5) * w / n), (0.03, 1.72, w / n - 0.98))
        s.box("Wood", (x - side * 0.12, 9.75, mid), (0.24, 0.5, length))
        s.box("Wood", (x - side * 0.05, 8.75, mid), (0.1, 0.12, length))
    for k in range(-3, 4):  # (the end wall's)
        s.box("WallHallStripe", (OX + 1.1 * k, 6.4, z1 - 0.004), (0.5, 6.2, 0.012))
    for side, z in DOORS:
        door(s, side, z)
    for side, z, inner in PICTURES:
        kit.picture(s, OX + side * (HX - 0.02), 5.9, OZ + z, 90 * side, w=1.7, h=2.2, frame="Gold", inner=inner, border=0.14)
        silhouette(s, side, OZ + z)
    # the ends: round the window; the dark behind them, a door in it
    for a, b in ((-HX - 0.5, -2.4), (2.4, HX + 0.5)):
        s.box("WallHall", (OX + (a + b) / 2, H / 2, z0 - 0.25), (b - a, H, 0.5))
    s.box("WallHall", (OX, 0.95, z0 - 0.25), (4.8, 1.9, 0.5))
    s.box("WallHall", (OX, 9.75, z0 - 0.25), (4.8, 0.5, 0.5))
    window(s)
    s.box("WallHall", (OX, H / 2, z1 + 0.5), (2 * HX + 1, H, 1.0))
    s.box("WoodFloorDark", (OX, 3.7, z1 - 0.06), (3.6, 7.4, 0.12))
    s.box("Wood", (OX, 7.6, z1 - 0.1), (4.4, 0.4, 0.2))
    # the runner, its border and brass rods at the far end
    s.box("CarpetRed", (OX - 0.35, 0.03, OZ - 11.4), (4.2, 0.06, 41.0))
    for side in (-1, 1):
        s.box("Gold", (OX - 0.35 + side * 1.86, 0.035, OZ - 11.4), (0.1, 0.06, 41.0))
    # the lamps: a cord, an enamel shade (their bulbs are the scene's own: SceneDeaths/Dark.luau)
    for z in LAMPS:
        s.cylinder("Brass", (OX, H - 0.16, OZ + z), 0.34, 0.16, 18)
        s.tube("BlackMetal", (OX, H - 0.1, OZ + z), (OX, 8.35, OZ + z), 0.03, 6, caps=False)
        s.lathe("BookGreen", (OX, 7.62, OZ + z), [(1.05, 0.0), (0.98, 0.16), (0.6, 0.42), (0.24, 0.6), (0.16, 0.86), (0.0, 0.9)], 28, caps=(False, False))
        s.lathe("WhiteTrim", (OX, 7.6, OZ + z), [(0.0, 0.84), (0.14, 0.8), (0.22, 0.56), (0.58, 0.38), (0.96, 0.13), (1.04, 0.0)], 28, caps=(False, False))
    # the switch's brass plate
    s.box("Brass", (OX + SWITCH[0] - 0.04, SWITCH[1], OZ + SWITCH[2]), (0.08, 1.05, 0.7))
    s.box("BlackMetal", (OX + SWITCH[0] - 0.085, SWITCH[1], OZ + SWITCH[2]), (0.02, 0.5, 0.2))
    table(s)
