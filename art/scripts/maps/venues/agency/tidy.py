"""Things on top of things in Bureau HQ's service rooms (graphics plan phase 12, step 4, 2026-11-29): archive cartons on
cabinets and lockers, mugs and folders on tables and counters, a coat on a hook, a briefcase by a desk. All of it is map
geometry from flat materials (no megapixels, no props file): a carton is a body, a lid and a strip of tape; a mug is a
round body with its coffee; a coat is a hook, a yoke, a body and two sleeves hung from it. Nothing here collides (it is all
above the walk or on the floor against a wall) and nothing stands in a doorway or in front of a station.

Every group is drawn from a seeded random, a different one for each place, and a group never gets the same shape as the
one beside it.

The Campus has its own (venues/campus/tidy.py): crates of wood, books, flasks and a satchel."""

import math
import random

from maps.venues.agency import fit
from maps.venues.agency import plan as P

Y = P.L1


def _at(x, z, rot, lx, lz):
    dx, dz = fit.turn(rot, lx, lz)
    return x + dx, z + dz


def carton(s, x, y, z, rot, w, h, d, tape=True, bottom=True):
    """An archive carton standing on y: body, lid, a strip of tape over the lid and a hand hole in the front (-z, the way a prop faces at its rot)."""
    s.box("Cardboard", (x, y + h / 2, z), (w, h, d), rot, skip=() if bottom else ("-y",))  # (a bottom: seen from below the shelf it stands on)
    if y < 4.8:  # within a body's reach: solid (maps/find_ghosts: nothing a body can walk into is left without a collider)
        s.collider((x, y + h / 2 + 0.05, z), (w + 0.1, h + 0.1, d + 0.1), rot, True, "Cardboard")
    s.box("CardboardDark", (x, y + h + 0.05, z), (w + 0.08, 0.1, d + 0.08), rot, skip=("-y",))
    if tape:
        s.box("Manila", (x, y + h + 0.12, z), (0.28, 0.04, d + 0.1), rot, skip=("-y",))
    fx, fz = _at(x, z, rot, 0.0, -(d / 2 + 0.011))
    s.box("BlackTrim", (fx, y + h * 0.62, fz), (min(0.7, w * 0.45), 0.18, 0.02), rot,
          skip=("-x", "+x", "+y", "-y", "+z"))


def cartons(s, x, y, z, rot, max_w, max_d, seed, count=None):
    """Two or three cartons stacked on a top (y) no more than max_w x max_d: a big one, a smaller one on it, sometimes a
    third beside. Sizes, turns and offsets differ with the seed."""
    r = random.Random(seed)
    w = min(r.uniform(1.15, 1.7), max_w - 0.3)
    d = min(r.uniform(0.85, 1.3), max_d - 0.3)
    h = r.uniform(0.85, 1.2)
    jx = r.uniform(-0.15, 0.15) * (max_w - w)
    px, pz = _at(x, z, rot, jx, 0.0)
    r1 = rot + r.uniform(-10, 10)
    carton(s, px, y, pz, r1, w, h, d)
    n = count or r.choice((2, 2, 3))
    if n >= 2:
        w2, d2, h2 = w * r.uniform(0.62, 0.8), d * r.uniform(0.7, 0.9), r.uniform(0.7, 0.95)
        qx, qz = _at(px, pz, r1, r.uniform(-0.1, 0.1) * w, 0.0)
        carton(s, qx, y + h + 0.1, qz, r1 + r.uniform(-14, 14), w2, h2, d2, bottom=False)
    if n >= 3 and max_w - w > 1.1:
        side = 1 if jx <= 0 else -1  # on whichever side is the freer
        wx, wz = _at(x, z, rot, side * (w / 2 + 0.55) + jx, r.uniform(-0.08, 0.08))
        carton(s, wx, y, wz, rot + r.uniform(-8, 8), 0.7, r.uniform(0.6, 0.85), 0.8, tape=False)


def mug(s, x, y, z, rot, mat="MugWhite"):
    """A mug with its coffee, the handle turned to rot's right."""
    s.cylinder(mat, (x, y, z), 0.19, 0.38, 8, caps=(False, True))
    s.cylinder("Coffee", (x, y + 0.384, z), 0.15, 0.01, 8, caps=(False, True))
    hx, hz = _at(x, z, rot, 0.25, 0.0)
    s.box(mat, (hx, y + 0.2, hz), (0.1, 0.24, 0.07), rot)
    s.collider((x, y + 0.2, z), (0.7, 0.4, 0.7), rot, True, mat)


def papers(s, x, y, z, rot, seed, folder=True):
    """A folder with two sheets on it, each turned a little."""
    r = random.Random(seed)
    top = y
    if folder:
        s.box("Manila", (x, top + 0.025, z), (1.0, 0.05, 1.3), rot + r.uniform(-8, 8), skip=("-y",))
        top += 0.05
    for k in range(2):
        s.box("Paper", (x + r.uniform(-0.05, 0.05), top + 0.02 + k * 0.04, z + r.uniform(-0.05, 0.05)), (0.88, 0.04, 1.2),
              rot + r.uniform(-12, 12), skip=("-y",))


def _wall_frame(x, z, out):
    right = (out[1], -out[0])
    return right, math.degrees(math.atan2(-right[1], right[0]))


def coat(s, x, y, z, out, mat="CoatTan", collar="BlackTrim", w=1.3, h=2.6):
    """A coat hung by its collar from a hook on a wall face at (x, z), out the unit vector (x, z) away from the wall, y the
    hook's height. A yoke, the body below it and a sleeve at each side, hanging a little off the wall."""
    right, rot = _wall_frame(x, z, out)

    def at(u, depth):
        return (x + right[0] * u + out[0] * depth, z + right[1] * u + out[1] * depth)

    hk = at(0, 0.2)
    s.box("BlackMetal", (hk[0], y - 0.1, hk[1]), (0.12, 0.22, 0.3), rot)  # the hook
    c = at(0, 0.3)
    s.box(mat, (c[0], y - 0.55, c[1]), (w * 0.95, 0.6, 0.38), rot)  # the yoke
    s.box(mat, (c[0], y - 0.85 - (h - 0.6) / 2, c[1]), (w * 0.8, h - 0.6, 0.42), rot)  # the body
    for sign in (-1, 1):
        sl = at(sign * (w * 0.5 + 0.1), 0.33)
        s.box(mat, (sl[0], y - 0.7 - (h - 0.5) / 2, sl[1]), (0.3, h - 0.5, 0.34), rot)  # a sleeve
    k = at(0, 0.3)
    s.box(collar, (k[0], y - 0.2, k[1]), (w * 0.5, 0.22, 0.46), rot)  # the collar


def hook_rail(s, x, y, z, out, length):
    """A wooden rail on a wall face at (x, z), out away from it, y its middle."""
    _, rot = _wall_frame(x, z, out)
    s.box("Wood", (x + out[0] * 0.08, y, z + out[1] * 0.08), (length, 0.35, 0.16), rot)


def briefcase(s, x, z, rot, mat="Leather", y=0.0):
    """A hard case standing on its end: body, handle, two brass latches."""
    s.box(mat, (x, y + 0.55, z), (1.5, 1.1, 0.4), rot, skip=("-y",))
    s.box("BlackTrim", (x, y + 1.2, z), (0.6, 0.1, 0.1), rot)
    for lx in (-0.45, 0.45):
        px, pz = _at(x, z, rot, lx, -0.21)
        s.box("Brass", (px, y + 0.9, pz), (0.16, 0.14, 0.03), rot, skip=("-x", "+x", "+y", "-y", "+z"))
    s.collider((x, y + 0.65, z), (1.6, 1.3, 0.6), rot, True, mat)


# The rooms --------------------------------------------------------------------------------------------------------------


def security(s):
    # Cartons waiting to be logged on two of the filing cabinets along the west glass (tops at 5.0), not side by side.
    for z, seed in ((-72.0, 101), (-67.0, 102)):
        cartons(s, -98.0, Y + 5.0, z, -90, 2.2, 2.4, seed)
    # The night shift at the CCTV counter (top 3.45): two mugs and a folder, the room's briefcase by the duty desk.
    mug(s, -61.4, Y + 3.45, -64.6, 20)
    papers(s, -61.1, Y + 3.45, -66.6, 90, 103)
    mug(s, -61.3, Y + 3.45, -69.4, -140, "MugBlue")
    briefcase(s, -87.3, -54.6, 25, y=Y)


def interviews(s):
    # Evidence cartons in the corner of the first room; a coat on the second room's west wall (the wall solid there).
    cartons(s, -42.6, Y, -73.2, 12, 4.0, 3.0, 111, count=2)
    hook_rail(s, -25.7, Y + 7.2, -71.0, (1.0, 0.0), 4.6)
    coat(s, -25.7, Y + 7.0, -72.1, (1.0, 0.0), "CoatNavy")
    coat(s, -25.7, Y + 7.0, -69.9, (1.0, 0.0), "CoatGrey", "BlackTrim", 1.2, 2.3)


def copy_room(s):
    # Cartons on the first and third filing cabinets of the north row (tops at 5.0), a carton on the fax counter's end, post
    # being sorted on the table.
    cartons(s, -4.5, Y + 5.0, -49.4, 0, 2.2, 2.0, 121)
    cartons(s, 0.3, Y + 5.0, -49.4, 0, 2.2, 2.0, 122, count=2)
    papers(s, 6.4, Y + 2.8, -59.4, 10, 123)
    mug(s, 9.8, Y + 2.8, -60.8, 150)
    carton(s, 19.7, Y + 3.6, -72.4, -6, 1.1, 0.8, 0.9)


def lockers(s):
    # Cartons on top of the staff lockers (6.8): the east bank's first and last, the west bank's second. A rail of coats
    # on the east wall between the lockers and the door, a bag under it.
    for x, z, rot, seed in ((48.3, -70.8, 90, 131), (48.3, -58.4, 90, 132), (25.7, -64.6, -90, 133)):
        cartons(s, x, Y + 6.8, z, rot, 2.2, 5.2, seed)
    hook_rail(s, 49.7, Y + 6.9, -52.0, (-1.0, 0.0), 4.8)
    coat(s, 49.7, Y + 6.7, -53.1, (-1.0, 0.0), "CoatGrey")
    coat(s, 49.7, Y + 6.7, -50.9, (-1.0, 0.0), "CoatTan", "BlackTrim", 1.4, 2.8)
    briefcase(s, 48.5, -49.8, 80, "Leather", Y)


def break_room(s):
    # Mugs and folders on two of the tables, a mug on the kitchenette counter (top 3.55), a carton at its end, a coat on
    # the west wall by the vending machines.
    papers(s, 66.6, Y + 2.8, -65.4, -20, 141)
    mug(s, 64.8, Y + 2.8, -66.6, 70, "MugBlue")
    mug(s, 67.2, Y + 2.8, -52.6, -30)
    papers(s, 65.2, Y + 2.8, -53.3, 100, 142, folder=False)
    mug(s, 81.3, Y + 2.8, -57.2, 200)
    mug(s, 97.3, Y + 3.55, -63.6, 0)
    carton(s, 97.3, Y + 3.55, -70.8, 90, 1.2, 0.9, 1.0)
    hook_rail(s, 50.3, Y + 7.2, -56.4, (1.0, 0.0), 4.6)
    coat(s, 50.3, Y + 7.0, -57.5, (1.0, 0.0), "CoatTan")
    coat(s, 50.3, Y + 7.0, -55.3, (1.0, 0.0), "CoatNavy", "BlackTrim", 1.2, 2.4)


def build(s):
    security(s)
    interviews(s)
    copy_room(s)
    lockers(s)
    break_room(s)
