"""A small restaurant at closing time (the death "A broken heart": cinema/shots/death_broken.py). The chairs are up on every
table but one. A street window down the west wall with a short curtain on a brass rail, the bar and its bottles along the
south, the kitchen's swing door in the north wall. The table for two in the middle is the shot's own prop, and so is
everything on it; the set's origin (plan.BISTRO) is the floor under its middle. One chair stands north of it, empty; the one who
waits sits south of it, facing north."""

import random

from maps import kit
from maps.venues.sets import plan as P

OX, OZ = P.BISTRO
X0, X1, Z0, Z1, H = -9.0, 8.0, -7.0, 9.6, 10.0  # (the walls' middles: their faces half a stud inside)
WARM = (255, 190, 118)
TRIM = {"base": "BlackTrim", "wainscot": ("WoodPanel", 3.4), "rail": "Wood", "crown": "Wood"}
BOTTLES = ("VinylGreen", "BookGreen", "GlassDark", "LacquerRed", "Leather", "BookGreen", "Brass")
SEAT = 3.7  # how far from the table's middle they sit (and the empty chair stands)
CHAIR = 0.95  # the chair's scale


def bottle(s, mat, x, y, z, h, rng):
    r = 0.13 + 0.03 * rng.random()
    s.lathe(mat, (x, y, z), [(r, 0.0), (r, h * 0.58), (r * 0.85, h * 0.66), (0.05, h * 0.78), (0.05, h * 0.96)], 10)
    s.cylinder(rng.choice(("Brass", "BlackTrim", "RedTrim")), (x, y + h * 0.93, z), 0.058, h * 0.08, 8)
    if rng.random() < 0.7:
        s.cylinder("CreamTrim", (x, y + h * 0.2, z), r + 0.006, h * 0.26, 10, caps=(False, False))


def bar(s):
    """The counter, its brass rail and stools, the bottles on two shelves before a dark mirror, two lamps over it."""
    rng = random.Random(7)
    z = OZ + Z1 - 0.5
    x, w = OX + 0.4, 11.0
    s.box("WoodPanel", (x, 1.75, z - 2.75), (w, 3.5, 1.0))
    s.box("WoodFloorDark", (x, 3.56, z - 2.8), (w + 0.3, 0.14, 1.5))
    s.tube("Brass", (x - w / 2 + 0.2, 0.62, z - 3.55), (x + w / 2 - 0.2, 0.62, z - 3.55), 0.05, 8)
    for k in range(5):
        u = x - w / 2 + 0.3 + k * (w - 0.6) / 4
        s.tube("Brass", (u, 0.62, z - 3.55), (u, 0.62, z - 3.22), 0.035, 6, caps=False)
        s.box("Wood", (u, 1.75, z - 3.27), (0.2, 3.3, 0.06))
    s.box("MirrorGlass", (x, 5.9, z - 0.04), (9.0, 3.6, 0.06))
    for dx in (-4.62, 4.62):
        s.box("Wood", (x + dx, 5.7, z - 0.3), (0.24, 4.6, 0.6))
    s.box("Wood", (x, 8.0, z - 0.32), (9.7, 0.3, 0.7))
    s.box("Wood", (x, 1.7, z - 0.4), (9.5, 3.4, 0.8))
    for y in (4.0, 5.9):
        s.box("Wood", (x, y - 0.06, z - 0.32), (9.1, 0.12, 0.6))
        u = x - 4.2
        while u < x + 4.3:
            if rng.random() > 0.12:
                bottle(s, rng.choice(BOTTLES), u, y, z - 0.32 - 0.08 * rng.random(), 1.25 + 0.3 * rng.random(), rng)
            u += 0.36 + 0.14 * rng.random()
    s.box("CreamTrim", (x - 3.2, 3.64, z - 2.8), (2.4, 0.03, 0.9))
    for k in range(7):  # glasses drying upside down on a cloth
        s.lathe("CurtainGlass", (x - 4.1 + (k % 4) * 0.5, 3.66, z - 3.0 + (k // 4) * 0.42),
                [(0.15, 0.0), (0.19, 0.22), (0.12, 0.42), (0.025, 0.5), (0.025, 0.72), (0.16, 0.76)], 12)
    kit.pendant(s, OX - 2.8, H, z - 2.8, drop=3.4, shade="Brass", color=WARM, range_=13, brightness=0.35, wide=0.7, point=True)
    kit.pendant(s, OX + 3.6, H, z - 2.8, drop=3.4, shade="Brass", color=WARM, range_=13, brightness=0.35, wide=0.7, point=True)


def window(s):
    """The street window: a short curtain on its brass rail, the wet street and a lit front across it."""
    x = OX + X0
    s.box("GlassDark", (x, 5.2, OZ + 0.8), (0.06, 6.4, 12.0))
    for k in range(4):
        s.box("Wood", (x, 5.2, OZ - 5.2 + k * 4.0), (0.34, 6.4, 0.24))
    s.box("Wood", (x, 6.7, OZ + 0.8), (0.28, 0.16, 12.0))
    s.tube("Brass", (x + 0.62, 4.75, OZ - 5.1), (x + 0.62, 4.75, OZ + 6.7), 0.045, 8)
    folds = 46
    for k in range(folds):  # the curtain's folds, gathered along the rail, parted a little at the middle posts
        z = OZ - 5.0 + (k + 0.5) * 11.6 / folds
        s.cylinder("FabricRed", (x + 0.62 + 0.05 * (1 if k % 2 else -1), 2.05, z), 0.17, 2.62, 8, caps=(False, False), radius_top=0.13)
    s.box("Wood", (x + 0.35, 1.95, OZ + 0.8), (1.0, 0.16, 12.4))
    s.box("AsphaltWet", (x - 2.2, 0.0, OZ + 0.8), (3.6, 0.2, 22.0))
    s.box("BrickDark", (x - 4.2, 5.0, OZ + 0.8), (0.4, 12.0, 24.0))
    for k, mat in enumerate(("WindowDark", "WindowDark", "WindowLit", "WindowDark", "WindowCool")):
        s.box(mat, (x - 3.96, 7.0, OZ - 7.6 + k * 4.2), (0.06, 2.4, 1.7))
        s.box("Stone", (x - 3.9, 5.7, OZ - 7.6 + k * 4.2), (0.24, 0.16, 2.1))
    s.tube("BlackMetal", (x - 1.6, 0.0, OZ - 3.4), (x - 1.6, 8.0, OZ - 3.4), 0.09, 8)
    s.box("BlackMetal", (x - 1.6, 8.1, OZ - 3.4), (0.5, 0.2, 0.5))
    s.box("NeonCool", (x - 1.6, 7.85, OZ - 3.4), (0.4, 0.3, 0.4))


def kitchen_door(s):
    """The swing door to the kitchen, a round pane in it, a little light left on behind."""
    x, z = OX + 5.4, OZ + Z0 + 0.5
    s.box("Wood", (x, 3.7, z + 0.06), (3.3, 7.4, 0.12))
    s.box("WoodPanel", (x, 3.62, z + 0.15), (2.9, 7.1, 0.1))
    s.box("Brass", (x, 0.6, z + 0.21), (2.7, 0.9, 0.03))
    s.box("Brass", (x - 1.2, 3.7, z + 0.22), (0.26, 1.0, 0.04))
    s.obox("Brass", (x, 5.4, z + 0.2), (1.16, 1.16, 0.05), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    s.obox("WindowLit", (x, 5.4, z + 0.235), (0.94, 0.94, 0.03), (1, 0, 0), (0, 1, 0), (0, 0, 1))


def build(s):
    x0, z0, x1, z1 = OX + X0, OZ + Z0, OX + X1, OZ + Z1
    kit.floor(s, x0, z0, x1, z1, "Parquet")
    kit.ceiling(s, x0, z0, x1, z1, H, "CeilingPlasterDark")
    street = {"at": Z1 - 0.8, "w": 12.0, "bottom": 2.0, "top": 8.4, "kind": "open", "frame": None}
    runs = [((x0, z0), (x1, z0), []), ((x1, z0), (x1, z1), []), ((x1, z1), (x0, z1), []), ((x0, z1), (x0, z0), [street])]
    for a, b, ops in runs:
        kit.wall(s, a, b, H, core="ConcreteDark", side_s="Damask", openings=ops, trim_s=TRIM)
    window(s)
    bar(s)
    kitchen_door(s)
    # the empty chair at the table, and the one they sit on
    s.prop("Chair", OX, OZ - 3.0, 180, CHAIR)
    s.prop("Chair", OX, OZ + SEAT, 0, CHAIR)
    # everyone else has gone: the chairs are up
    for dx, dz, rot in ((-6.6, -2.9, 8), (-6.0, 3.6, -84), (5.0, -5.0, 96), (4.9, 3.0, -6)):
        s.prop("ClosedTable", OX + dx, OZ + dz, rot, 0.9)
    s.prop("CoatStand", OX - 4.0, OZ + Z0 + 1.75, 30)
    # pictures on the walls, a clock past eleven
    kit.picture(s, OX - 5.8, 6.4, z0 + 0.5, 180, w=2.2, h=2.8, frame="Gold", inner="PhotoPale", border=0.16)
    kit.picture(s, OX + 1.4, 6.6, z0 + 0.5, 180, w=3.2, h=2.2, frame="Gold", inner="PhotoPale", border=0.16)
    kit.picture(s, x1 - 0.5, 6.4, OZ - 1.6, 90, w=2.4, h=3.0, frame="Gold", inner="PhotoPale", border=0.16)
    kit.wall_clock(s, x1 - 0.5, 7.0, OZ + 2.6, 90, 0.7)
    kit.sconce(s, OX - 1.8, 6.6, z0 + 0.5, 180, color=WARM, range_=11, brightness=0.3)
    kit.sconce(s, x1 - 0.5, 6.4, OZ + 5.4, 90, color=WARM, range_=11, brightness=0.25)
