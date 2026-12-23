"""Things on top of things in the University's labs and science hall (graphics plan phase 12, step 4, 2026-11-29), and the
wear marks, notices and clock of the cafeteria and the library: wooden specimen crates on shelves and cabinets,
mugs, notebooks and stacks of books on benches and tables, a white lab coat on a hook, a satchel on the floor by a chair.
Map geometry from flat materials and the wood the campus already carries (no megapixels, no props file): a crate is a
body of Wood with two cleats and a rope handle in dark metal; a book stack is flat boxes in cloth colours; a satchel is
leather with a flap and a strap. Nothing collides; nothing stands in a doorway.

The Agency has its own (venues/agency/tidy.py): archive cartons, folders, briefcases, coats of a different cut."""

import math
import random

from maps import kit
from maps.venues.campus import fit

BOOKS = ("BookRed", "BookGreen", "BookBlue", "BookTan")


def _turn(rot, lx, lz):
    a = math.radians(rot)
    return (lx * math.cos(a) + lz * math.sin(a), -lx * math.sin(a) + lz * math.cos(a))


def _at(x, z, rot, lx, lz):
    dx, dz = _turn(rot, lx, lz)
    return x + dx, z + dz


def crate(s, x, y, z, rot, w, h, d, bottom=True):
    """A specimen crate of wood on y: the body, two cleats across its lid and a dark metal handle on the front (-z, the way a prop faces at its rot)."""
    s.box("Wood", (x, y + h / 2, z), (w, h, d), rot, skip=() if bottom else ("-y",))  # (a bottom: seen from below the shelf it stands on)
    for lx in (-w * 0.32, w * 0.32):
        cx, cz = _at(x, z, rot, lx, 0.0)
        s.box("WoodPanel", (cx, y + h + 0.04, cz), (0.22, 0.08, d + 0.05), rot, skip=("-y",))
    fx, fz = _at(x, z, rot, 0.0, -(d / 2 + 0.02))
    s.box("DarkMetal", (fx, y + h * 0.65, fz), (min(0.8, w * 0.4), 0.12, 0.04), rot, skip=("-x", "+x", "+y", "-y", "+z"))


def crates(s, x, y, z, rot, max_w, max_d, seed, count=2):
    """Two crates stacked on a top (y), the upper one smaller and turned a little; sizes and offsets differ with the seed."""
    r = random.Random(seed)
    w = min(r.uniform(1.5, 2.1), max_w - 0.4)
    d = min(r.uniform(1.0, 1.5), max_d - 0.3)
    h = r.uniform(0.9, 1.25)
    px, pz = _at(x, z, rot, r.uniform(-0.12, 0.12) * (max_w - w), 0.0)
    r1 = rot + r.uniform(-8, 8)
    crate(s, px, y, pz, r1, w, h, d)
    if count >= 2:
        crate(s, px, y + h + 0.08, pz, r1 + r.uniform(-16, 16), w * r.uniform(0.6, 0.78), r.uniform(0.7, 0.95),
              d * r.uniform(0.7, 0.9), bottom=False)


def books(s, x, y, z, rot, seed, n=3):
    """A stack of n books in cloth bindings, each turned a little and a different colour from the one under it."""
    r = random.Random(seed)
    last, top = None, y
    for k in range(n):
        mat = r.choice([m for m in BOOKS if m != last])
        last = mat
        h = r.uniform(0.14, 0.24)
        s.box(mat, (x + r.uniform(-0.06, 0.06), top + h / 2, z + r.uniform(-0.06, 0.06)),
              (r.uniform(0.85, 1.05), h, r.uniform(1.15, 1.35)), rot + r.uniform(-14, 14), skip=("-y",))
        top += h
    s.collider((x, (y + top) / 2, z), (1.2, top - y + 0.05, 1.45), rot, True, "BookRed")  # solid, as a body can reach it


def mug(s, x, y, z, rot, mat="CoatWhite"):
    """An enamel mug with its tea, the handle turned to rot's right."""
    s.cylinder(mat, (x, y, z), 0.19, 0.38, 8, caps=(False, True))
    s.cylinder("Coffee", (x, y + 0.384, z), 0.15, 0.01, 8, caps=(False, True))
    hx, hz = _at(x, z, rot, 0.25, 0.0)
    s.box(mat, (hx, y + 0.2, hz), (0.1, 0.24, 0.07), rot)
    s.collider((x, y + 0.2, z), (0.7, 0.4, 0.7), rot, True, mat)


def satchel(s, x, z, rot, y=0.0):
    """A leather satchel on the floor: the body, its flap, a buckle and the strap lying beside it."""
    s.box("BagBrown", (x, y + 0.45, z), (1.5, 0.9, 0.55), rot, skip=("-y",))
    fx, fz = _at(x, z, rot, 0.0, 0.0)
    s.box("BagBrown", (fx, y + 0.93, fz), (1.56, 0.1, 0.62), rot, skip=("-y",))
    bx, bz = _at(x, z, rot, 0.0, -0.3)
    s.box("Brass", (bx, y + 0.78, bz), (0.2, 0.22, 0.04), rot, skip=("-x", "+x", "+y", "-y", "+z"))
    sx, sz = _at(x, z, rot, 1.2, 0.2)
    s.box("BagBrown", (sx, y + 0.03, sz), (0.8, 0.06, 0.12), rot + 35)
    s.collider((x, y + 0.5, z), (1.6, 1.05, 0.7), rot, True, "BagBrown")


def lab_coat(s, x, y, z, out, w=1.3, h=3.0):
    """A white coat hung by its collar from a hook at (x, z) on a wall face, out the unit vector (x, z) away from it: a
    collar and lapels, the body, a pocket and a sleeve at each side."""
    right = (out[1], -out[0])
    rot = math.degrees(math.atan2(-right[1], right[0]))

    def at(u, depth):
        return (x + right[0] * u + out[0] * depth, z + right[1] * u + out[1] * depth)

    hk = at(0, 0.2)
    s.box("BlackMetal", (hk[0], y - 0.1, hk[1]), (0.12, 0.22, 0.3), rot)
    c = at(0, 0.3)
    s.box("CoatWhite", (c[0], y - 0.5, c[1]), (w * 0.95, 0.55, 0.36), rot)
    s.box("CoatWhite", (c[0], y - 0.78 - (h - 0.55) / 2, c[1]), (w * 0.82, h - 0.55, 0.4), rot)
    p = at(-w * 0.25, 0.53)
    s.box("CoatGrey", (p[0], y - 1.9, p[1]), (0.38, 0.34, 0.03), rot)
    for sign in (-1, 1):
        sl = at(sign * (w * 0.5 + 0.1), 0.33)
        s.box("CoatWhite", (sl[0], y - 0.65 - (h - 0.5) / 2, sl[1]), (0.3, h - 0.4, 0.32), rot)
    k = at(0, 0.3)
    s.box("CoatGrey", (k[0], y - 0.15, k[1]), (w * 0.45, 0.2, 0.42), rot)


def hook_rail(s, x, y, z, out, length):
    right = (out[1], -out[0])
    rot = math.degrees(math.atan2(-right[1], right[0]))
    s.box("WoodPanel", (x + out[0] * 0.08, y, z + out[1] * 0.08), (length, 0.35, 0.16), rot)


def mark(s, kind, x, z, out, y0, size=2.0, flip=False):
    """A mark of the grime sheet (kit.wear_quad: no sheet of the campus's own) on an upright face at (x, z), out away from it."""
    right = (out[1], -out[0])
    d = 0.07
    a = (x - right[0] * size / 2 + out[0] * d, z - right[1] * size / 2 + out[1] * d)
    b = (x + right[0] * size / 2 + out[0] * d, z + right[1] * size / 2 + out[1] * d)
    kit.wear_quad(s, kind, a, b, y0, y0 + size, out, flip=flip, sheet="grime")


def switch(s, x, z, out, y=4.2):
    """A light switch's plate and the rub round it on a wall face at (x, z)."""
    right = (out[1], -out[0])
    rot = math.degrees(math.atan2(-right[1], right[0]))
    mark(s, "switch", x, z, out, y - 1.0, 1.4)
    c = (x + out[0] * 0.06, z + out[1] * 0.06)
    s.box("CreamTrim", (c[0], y, c[1]), (kit.PLATE[0], kit.PLATE[1], kit.PLATE[2]), rot)


# The rooms --------------------------------------------------------------------------------------------------------------


def science(s):
    # Forensic lab: crates on the specimen shelf (top 7.5) and the oak cabinet (4.99), tea and notes at the bench, a satchel by
    # its chair, a lab coat on the hall wall's rail by the door.
    crates(s, 76.0, 7.5, 70.8, 0, 4.6, 1.6, 201)
    crates(s, 69.4, 4.99, 40.0, -90, 2.0, 2.2, 202, count=1)
    mug(s, 96.6, 2.85, 64.8, 40)
    books(s, 101.6, 2.85, 63.4, 15, 204, 4)
    satchel(s, 101.6, 60.8, 20)
    # Chemistry: tea and a stack of notebooks on the second bench (3.55), the lab coats on a rail by the south wall's east end
    # (crates on the fume hoods floated: their flues stand up through the top).
    mug(s, 131.4, 3.55, 63.6, 110)
    books(s, 127.6, 3.55, 62.2, -10, 213, 3)
    hook_rail(s, 141.4, 6.9, 71.7, (0.0, -1.0), 4.8)
    lab_coat(s, 140.2, 6.75, 71.7, (0.0, -1.0))
    lab_coat(s, 142.6, 6.75, 71.7, (0.0, -1.0), 1.2, 2.7)
    # Specimen room: crates on two of the shelves, tea and a stack of books at the microscope table.
    for x, seed in ((80.0, 221), (94.0, 222)):
        crates(s, x, 7.5, 107.4, 0, 4.6, 1.6, seed)
    mug(s, 76.7, 2.85, 81.9, 70)
    books(s, 75.2, 2.85, 81.1, 80, 223, 3)
    # The hall: a coat rail on the west wall, a satchel on the floor in front of the bench.
    hook_rail(s, 49.4, 6.9, 50.5, (1.0, 0.0), 4.8)  # (on the pier: at 47.6 it hung over the window)
    lab_coat(s, 49.4, 6.75, 49.3, (1.0, 0.0), 1.3, 2.8)
    lab_coat(s, 49.4, 6.75, 51.7, (1.0, 0.0), 1.2, 2.5)
    satchel(s, 53.6, 60.6, 100)


def cafeteria(s):
    """The cafeteria's wear and its clock and notices (its walls are the masonry shell's, not partitions)."""
    fx0, fx1 = -78.6, -41.4
    # East wall (face west, out (-1, 0)): a notice and a switch by the door (z 67.2..72.8). No scuffs on the cafeteria: its walls wear a wood dado to 3.4 and a scuff under it z-fought with it (check_v2, 2026-11-29).
    switch(s, fx1, 74.6, (-1.0, 0.0))
    fit.notice(s, fx1, 65.4, (-1.0, 0.0), 6.0, 1.0)
    # West wall (face east, out (1, 0)): a notice and a switch by the door.
    switch(s, fx0, 87.8, (1.0, 0.0))
    fit.notice(s, fx0, 89.8, (1.0, 0.0), 6.0, 1.0)
    # A clock over the north door.
    kit.wall_clock(s, -60.0, 9.4, 59.4, 180, 0.9)


def library(s):
    # The circulation room's wall to the microfilm room (z -64, face on the circulation side out (0, 1)): a clock over the
    # door's east side; on the microfilm side (out (0, -1)) a notice by the door. The reading room's west wall (x 72, face east):
    # a notice and a clock either side of the shut door.
    kit.wall_clock(s, 71.0, 9.2, -63.7, 180, 0.9)
    fit.notice(s, 62.2, -64.3, (0.0, -1.0), 6.0, 1.0)
    fit.notice(s, 72.3, -58.8, (1.0, 0.0), 6.0, 1.0)
    kit.wall_clock(s, 72.3, 9.2, -72.0, -90, 0.9)


def build(s):
    science(s)
    cafeteria(s)
    library(s)
