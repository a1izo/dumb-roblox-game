"""A student's bedroom at night (the death "Choked on a potato chip": cinema/shots/death_chip.py). They sit at the set's
origin (plan.BEDROOM), facing north, at a desk that stands out from the east wall under the window; the bed behind them along the
south wall; the low bookcase on the west wall, chest high, where somebody has hidden a camera among their things. What moves (the
chair, the camera, the bag, what lies on the desk) is the shot's own."""

import math
import random

from maps import kit
from maps.venues.sets import plan as P

OX, OZ = P.BEDROOM
X0, X1, Z0, Z1, H = -9.5, 4.6, -9.0, 7.6, 9.6  # (the walls' middles: their faces half a stud inside)
DESK = (0.75, -2.35)  # the desk's middle; its top at 2.7
SHELF = (-8.25, -2.2)  # the bookcase's middle; its top at 4.5
TRIM = {"base": "WhiteTrim", "crown": "WhiteTrim"}
WARM = (255, 206, 150)


def window(s):
    """The window over the desk's end, its curtains drawn back, the town's lights a long way down."""
    x = OX + X1
    for z in (-5.0, -2.0, 1.0):
        s.box("WhiteTrim", (x - 0.1, 5.7, OZ + z), (0.3, 5.0, 0.16))
    for y in (3.2, 5.9, 8.2):
        s.box("WhiteTrim", (x - 0.1, y, OZ - 2.0), (0.3, 0.16, 6.0))
    s.box("WhiteTrim", (x - 0.35, 3.08, OZ - 2.0), (0.5, 0.14, 6.4))
    s.tube("BlackMetal", (x - 0.85, 8.75, OZ - 5.9), (x - 0.85, 8.75, OZ + 1.9), 0.05, 8)
    for z0, z1 in ((-5.9, -4.5), (0.5, 1.9)):
        n = 9
        for k in range(n):
            z = OZ + z0 + (k + 0.5) * (z1 - z0) / n
            s.cylinder("FabricRed", (x - 0.85 + 0.06 * (1 if k % 2 else -1), 2.2, z), 0.12, 6.45, 8, caps=(False, False), radius_top=0.09)
    # outside: a dark sky, roofs and blocks far off, a few lit windows
    s.box("GlassDark", (x + 26.0, 4.0, OZ - 2.0), (0.4, 60.0, 80.0))
    rng = random.Random(9)
    z = -30.0
    while z < 26.0:
        w, top = rng.uniform(3.5, 7.0), rng.uniform(1.0, 7.5)
        d = rng.uniform(14.0, 22.0)
        s.box("BrickDark", (x + d, top - 12.0, OZ + z + w / 2), (3.0, 24.0, w))
        for _ in range(rng.randrange(2, 6)):
            s.box(rng.choice(("WindowLit", "WindowLit", "WindowCool", "WindowDark")),
                  (x + d - 1.53, top - rng.uniform(0.8, 6.0), OZ + z + rng.uniform(0.7, w - 0.7)), (0.05, 0.75, 0.6))
        z += w + rng.uniform(-0.6, 2.0)


def on_shelf(s):
    """What stands on the bookcase, a gap left between for the camera nobody was meant to find."""
    x, z, top = OX + SHELF[0], OZ + SHELF[1], 4.5
    for k, (mat, w, d) in enumerate((("BookBlue", 1.0, 0.72), ("BookTan", 0.94, 0.7), ("BookRed", 0.9, 0.62))):
        s.box(mat, (x - 0.05, top + 0.09 + 0.17 * k, z - 0.05), (w, 0.16, d), 7 - 9 * k)
    s.cylinder("Brass", (x - 0.1, top, z + 2.4), 0.22, 0.12, 14)  # a school cup
    s.lathe("Gold", (x - 0.1, top + 0.12, z + 2.4), [(0.06, 0.0), (0.05, 0.25), (0.2, 0.42), (0.25, 0.75), (0.27, 0.9)], 16)
    s.cylinder("BrickRed", (x, top, z + 1.75), 0.26, 0.44, 14, radius_top=0.32)  # a cactus in a pot
    s.cylinder("BookGreen", (x, top + 0.42, z + 1.75), 0.17, 0.75, 12, radius_top=0.13)
    for k in range(4):
        s.box(("BookGreen", "BookRed", "PaintYellow", "BookBlue")[k], (x - 0.1, top + 0.45, z + 0.74 + 0.16 * k), (0.62, 0.9 - 0.05 * (k % 2), 0.13))
    s.box("DarkMetal", (x - 0.1, top + 0.3, z + 1.36), (0.5, 0.6, 0.05))


def posters(s):
    """Over the bed: a film poster, a map, photographs and notes on a cork board."""
    z = OZ + Z1 - 0.5
    kit.picture(s, OX + 1.9, 6.3, z, 0, w=2.3, h=3.2, frame="BlackTrim", inner="LacquerRed", border=0.07)
    for y, word in ((7.15, "DEATH"), (6.35, "MATCH")):
        s.sign((OX + 1.9, y, z - 0.21), 0, 2.0, 0.8, word, "Bangers", (250, 236, 206), None)
    s.sign((OX + 1.9, 5.15, z - 0.21), 0, 1.9, 0.34, "ONE NIGHT ONLY", "GothamBold", (250, 236, 206), None)
    s.box("TimberBoards", (OX - 1.9, 6.4, z - 0.06), (3.6, 2.5, 0.12))
    rng = random.Random(3)
    for k in range(13):
        s.box(rng.choice(("Paper", "PhotoPale", "PaintYellow", "Paper", "Manila")),
              (OX - 3.3 + 0.7 * (k % 5) + rng.uniform(-0.1, 0.1), 5.6 + 0.78 * (k // 5) + rng.uniform(-0.1, 0.1), z - 0.14 - 0.004 * k),
              (rng.uniform(0.42, 0.62), rng.uniform(0.42, 0.66), 0.012))


def build(s):
    x0, z0, x1, z1 = OX + X0, OZ + Z0, OX + X1, OZ + Z1
    kit.floor(s, x0, z0, x1, z1, "Parquet")
    kit.ceiling(s, x0, z0, x1, z1, H, "CeilingPlaster")
    glass = {"at": 7.0, "w": 6.0, "bottom": 3.2, "top": 8.2, "kind": "open", "frame": None}
    runs = [((x0, z0), (x1, z0), []), ((x1, z0), (x1, z1), [glass]), ((x1, z1), (x0, z1), []), ((x0, z1), (x0, z0), [])]
    for a, b, ops in runs:
        kit.wall(s, a, b, H, core="ConcreteDark", side_s="PlasterLight", openings=ops, trim_s=TRIM)
    window(s)
    s.prop("StudyDesk", OX + DESK[0], OZ + DESK[1], 180)
    x, z = OX + 3.0, OZ - 3.0  # on the desk's window end: textbooks, a mug of pens
    for k, (mat, w, d, rot) in enumerate((("BookTan", 1.2, 0.86, 4), ("BookBlue", 1.1, 0.8, -7), ("BookGreen", 1.14, 0.84, 2), ("BookRed", 0.98, 0.7, 12))):
        s.box(mat, (x, 2.79 + 0.17 * k, z + 1.0), (w, 0.16, d), rot)
        s.box("Paper", (x - 0.02, 2.79 + 0.17 * k, z + 1.0), (w - 0.06, 0.11, d + 0.012), rot)
    s.cylinder("WhiteTrim", (x + 0.62, 2.7, z + 0.05), 0.17, 0.4, 16)
    for k, mat in enumerate(("PaintYellow", "BookRed", "BlackTrim", "BookBlue")):
        s.tube(mat, (x + 0.62, 2.8, z + 0.05), (x + 0.62 + 0.17 * math.cos(1.6 * k), 3.55, z + 0.05 + 0.17 * math.sin(1.6 * k)), 0.025, 6)
    s.prop("StudyShelf", OX + SHELF[0], OZ + SHELF[1], -90)
    on_shelf(s)
    s.prop("StudyBed", OX - 0.4, OZ + 5.0, 0)
    posters(s)
    # a rug under the chair, its fringe; the door in the west wall, shut; a wardrobe in the north corner with the uniform on it
    s.box("CarpetNavy", (OX - 0.8, 0.03, OZ + 0.2), (6.4, 0.06, 4.6))
    s.box("CreamTrim", (OX - 0.8, 0.02, OZ + 0.2), (6.8, 0.05, 5.0))
    s.box("WhiteTrim", (x0 + 0.55, 3.75, OZ + 4.4), (0.2, 7.5, 3.6))
    s.box("Wood", (x0 + 0.62, 3.6, OZ + 4.4), (0.16, 7.1, 3.0))
    for y, h in ((5.3, 2.7), (1.9, 2.9)):
        s.box("WoodPanel", (x0 + 0.72, y, OZ + 4.4), (0.05, h, 2.3))
    s.cylinder("Brass", (x0 + 0.95, 3.5, OZ + 3.2), 0.11, 0.16, 12)
    s.box("WhiteTrim", (OX - 6.6, 3.9, z0 + 1.4), (4.0, 7.6, 1.8))
    for side in (-1, 1):
        s.box("Wood", (OX - 6.6 + side * 0.97, 3.95, z0 + 2.33), (1.86, 7.2, 0.08))
        s.box("DarkMetal", (OX - 6.6 + side * 0.16, 3.9, z0 + 2.42), (0.07, 0.9, 0.08))
    s.box("BookBlue", (OX - 7.6, 5.0, z0 + 2.52), (1.3, 2.4, 0.2), 0)
    s.tube("Steel", (OX - 8.2, 6.2, z0 + 2.5), (OX - 7.0, 6.2, z0 + 2.5), 0.03, 6)
    # a school bag slumped by the bed, comics on the floor, the bin and its misses
    s.tube("BookBlue", (OX + 2.2, 0.46, OZ + 2.4), (OX + 3.7, 0.46, OZ + 2.1), 0.46, 18)
    for u in (0.22, 0.78):
        s.tube("CreamTrim", (OX + 2.2 + 1.5 * u - 0.05, 0.46, OZ + 2.4 - 0.3 * u + 0.01), (OX + 2.2 + 1.5 * u + 0.05, 0.46, OZ + 2.4 - 0.3 * u - 0.01), 0.475, 18)
    for k, (dx, dz, rot, mat) in enumerate(((-4.6, 2.2, 22, "BookRed"), (-4.5, 2.1, -14, "PaintYellow"), (-4.55, 2.2, 5, "BookBlue"))):
        s.box(mat, (OX + dx, 0.07 + 0.09 * k, OZ + dz), (0.62, 0.08, 0.86), rot)
    s.cylinder("DarkMetal", (OX - 2.4, 0.0, OZ - 5.6), 0.42, 1.1, 18, radius_top=0.52, caps=(True, False))
    for dx, dz in ((-1.5, -5.0), (-3.0, -4.7), (-1.3, -6.3)):
        s.obox("Paper", (OX + dx, 0.14, OZ + dz), (0.24, 0.22, 0.25), (0.8, 0.6, 0), (-0.6, 0.8, 0), (0, 0, 1))
    # the ceiling lamp, off; a clock past midnight; a string of small warm bulbs over the bed
    s.cylinder("GlassFrosted", (OX - 2.0, H - 0.34, OZ + 0.5), 1.0, 0.3, 24)
    kit.wall_clock(s, x0 + 0.5, 7.6, OZ - 2.0, -90, 0.7)
    last = None
    for k in range(15):
        u = k / 14
        p = (OX - 7.6 + 11.4 * u, 8.75 - 0.42 * abs(math.sin(u * 3 * math.pi)), OZ + Z1 - 0.62)
        if last:
            s.tube("BlackMetal", last, p, 0.012, 5, caps=False)
        s.cylinder("NeonWarm", (p[0], p[1] - 0.14, p[2]), 0.05, 0.12, 8)
        last = p
    s.light("point", (OX - 2.0, 7.6, OZ + 6.2), WARM, 9, 0.35)
