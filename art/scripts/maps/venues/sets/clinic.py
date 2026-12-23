"""A clinic's waiting room at night (the death "Disease": cinema/shots/death_disease.py). A long green vinyl bench along the
south wall, its first place in the corner against the west wall; the reception counter at the far end with its shutter down;
over the middle of the room a number board hanging from the ceiling, read from both sides (its numbers are the shot's own:
Shot.label). Tired greenish tubes, one of them dead. The set's origin (plan.CLINIC) is the place in the corner, facing -z."""

import numpy as np

from maps import kit
from maps.mesher import ry
from maps.venues.sets import plan as P

OX, OZ = P.CLINIC
X0, X1, Z0, Z1, H = -2.8, 10.0, -13.0, 1.65, 9.6  # (the walls' middles: their faces half a stud inside)
SEAT, NOSE, BACK = 1.1, -0.15, 0.78  # the bench: the seat's top, its front edge, its back's face
BENCH_X = (-2.2, 5.6)
BOARD = (-0.2, 6.1, -4.8)  # the number board's middle
BOARD_W, BOARD_H, BOARD_D = 3.0, 1.7, 0.34
SICK = (206, 236, 204)
TRIM = {"base": "BlackTrim", "wainscot": ("TileWhite", 3.0), "rail": "WhiteTrim"}


def bench(s, x0, x1):
    """The bench: a steel frame, three-stud cushions with a seam between, a rolled front edge."""
    n = max(1, round((x1 - x0) / 1.95))
    w = (x1 - x0) / n
    for k in range(n):
        x = OX + x0 + w * (k + 0.5)
        depth = BACK - NOSE + 0.25
        s.box("VinylGreen", (x, SEAT - 0.14, OZ + NOSE + 0.14 + depth / 2), (w - 0.05, 0.28, depth))
        s.tube("VinylGreen", (x - w / 2 + 0.025, SEAT - 0.14, OZ + NOSE + 0.14), (x + w / 2 - 0.025, SEAT - 0.14, OZ + NOSE + 0.14), 0.14, 10)
        s.box("VinylGreen", (x, 2.35, OZ + BACK + 0.14), (w - 0.05, 1.5, 0.28))
        s.tube("VinylGreen", (x - w / 2 + 0.025, 3.1, OZ + BACK + 0.14), (x + w / 2 - 0.025, 3.1, OZ + BACK + 0.14), 0.14, 10)
    mid = OX + (x0 + x1) / 2
    s.box("Steel", (mid, SEAT - 0.36, OZ + 0.4), (x1 - x0 - 0.3, 0.14, 0.7))
    for x in (x0 + 0.5, (x0 + x1) / 2, x1 - 0.5):
        s.box("Steel", (OX + x, 0.35, OZ + 0.4), (0.14, 0.7, 0.6))
        s.box("BlackTrim", (OX + x, 0.04, OZ + 0.4), (0.24, 0.08, 0.8))


def number_board(s):
    x, y, z = OX + BOARD[0], BOARD[1], OZ + BOARD[2]
    s.box("BlackTrim", (x, y, z), (BOARD_W, BOARD_H, BOARD_D))
    for side in (-1, 1):
        s.box("Steel", (x, y + side * (BOARD_H / 2 + 0.05), z), (BOARD_W + 0.2, 0.1, BOARD_D + 0.12))
        s.box("Steel", (x + side * (BOARD_W / 2 + 0.05), y, z), (0.1, BOARD_H, BOARD_D + 0.12))
        s.tube("Steel", (x + side * 1.1, y + BOARD_H / 2, z), (x + side * 1.1, H, z), 0.05, 8)
        # (what it is, over the numbers, on each face)
        rot = 180 if side > 0 else 0
        s.sign((x, y + 0.55, z + side * (BOARD_D / 2 + 0.03)), rot, 2.6, 0.36, "受付番号  NOW SERVING", "GothamBold", (190, 196, 190), None)


def reception(s):
    """The counter at the far end, shut: its roller shutter down, a bell and a tray of pens left on it."""
    x, z = OX + 6.2, OZ + Z0 + 0.5
    s.box("WhiteTrim", (x, 1.7, z + 0.8), (6.0, 3.4, 1.5))
    s.box("Wood", (x, 3.48, z + 0.85), (6.3, 0.16, 1.8))
    s.box("BlackTrim", (x, 0.15, z + 1.0), (5.8, 0.3, 1.3))
    s.box("Shutter", (x, 5.5, z + 0.12), (5.9, 3.9, 0.12))
    s.box("DarkMetal", (x, 7.6, z + 0.25), (6.3, 0.5, 0.5))
    for side in (-1, 1):
        s.box("DarkMetal", (x + side * 3.05, 5.5, z + 0.15), (0.2, 4.0, 0.25))
    s.sign((x, 8.35, z + 0.06), 180, 2.6, 0.8, "受付", "GothamBold", (40, 74, 60), (214, 222, 210))
    s.box("Manila", (x - 1.9, 3.6, z + 0.9), (1.0, 0.08, 0.75), 8)
    s.box("Paper", (x - 1.9, 3.66, z + 0.92), (0.8, 0.03, 0.6), 3)
    s.box("BlackTrim", (x + 1.6, 3.6, z + 1.0), (0.5, 0.1, 0.35), -6)


def poster(s, x, y, z, rot, w, h, band, words):
    """A clinic's notice: a white sheet in a thin frame, a coloured band with what it asks, a plain figure under it."""
    kit.picture(s, x, y, z, rot, w=w, h=h, frame="WhiteTrim", inner="Paper", border=0.1)
    face = lambda up, out, along=0.0: tuple(np.array(kit._on_wall(x, y + up, z, rot, out)) + np.array(ry(rot)((along, 0, 0))))  # noqa: E731
    s.box(band, face(h / 2 - 0.42, 0.19), (w - 0.3, 0.56, 0.02), rot)
    s.sign(face(h / 2 - 0.42, 0.215), rot, w - 0.4, 0.4, words, "GothamBold", (238, 240, 234), None)
    for i, long in enumerate((0.72, 0.8, 0.5)):  # its small print: lines, too small to read from a chair
        s.box("DarkMetal", face(-h / 2 + 0.62 - i * 0.14, 0.19, 0.0), ((w - 0.4) * long, 0.045, 0.012), rot)
    if h > 2:
        s.box(band, face(0.0, 0.19), (0.3, 1.0, 0.02), rot)
        s.box(band, face(0.0, 0.195), (1.0, 0.3, 0.02), rot)


def build(s):
    x0, z0, x1, z1 = OX + X0, OZ + Z0, OX + X1, OZ + Z1
    kit.floor(s, x0, z0, x1, z1, "VinylLab")
    kit.ceiling(s, x0, z0, x1, z1, H, "Ceiling")
    door = {"at": 7.0, "w": 4.0, "bottom": 0.0, "top": 7.6, "kind": "door", "frame": "Steel"}
    runs = [((x0, z0), (x1, z0), []), ((x1, z0), (x1, z1), [door]), ((x1, z1), (x0, z1), []), ((x0, z1), (x0, z0), [])]
    for a, b, ops in runs:
        kit.wall(s, a, b, H, core="ConcreteDark", side_s="PlasterGrey", openings=ops, trim_s=TRIM)
    # the way out, in the east wall: a pair of frosted doors, shut
    for side in (-1, 1):
        s.box("Steel", (x1, 3.8, OZ + Z0 + 7.0 + side * 1.0), (0.2, 7.5, 1.94))
        s.box("GlassFrosted", (x1 - 0.12, 4.3, OZ + Z0 + 7.0 + side * 1.0), (0.05, 5.2, 1.5))
        s.box("DarkMetal", (x1 - 0.22, 3.6, OZ + Z0 + 7.0 + side * 0.2), (0.12, 1.4, 0.1))
    kit.exit_sign(s, x1 - 0.5, 8.4, OZ + Z0 + 7.0, 90)
    bench(s, *BENCH_X)
    number_board(s)
    reception(s)
    # the grab rail along the west wall and the south wall past the bench
    s.tube("Wood", (x0 + 0.72, 3.25, OZ - 1.6), (x0 + 0.72, 3.25, OZ + Z0 + 1.6), 0.1, 8)
    for z in (-2.2, -6.5, -10.8):
        s.box("Steel", (x0 + 0.6, 3.25, OZ + z), (0.24, 0.1, 0.1))
    # what a clinic pins up, the clock over the bench's end, the plant, the table with last year's magazines
    poster(s, x0 + 0.5, 6.0, OZ - 4.4, -90, 2.0, 2.8, "BookGreen", "手洗い・うがい")
    poster(s, x0 + 0.5, 6.0, OZ - 7.2, -90, 2.4, 1.7, "BookBlue", "お静かに")
    poster(s, OX + 3.4, 6.2, z1 - 0.5, 0, 2.0, 2.8, "BookRed", "咳エチケット")
    kit.wall_clock(s, OX + 6.8, 7.3, z1 - 0.5, 0, 0.75)
    s.prop("Plant", OX + 8.2, OZ - 0.3, 20, 0.9)
    s.prop("UmbrellaStand", OX + 6.4, OZ + 0.3, 0)
    s.prop("WaterServer", OX - 1.2, OZ + Z0 + 1.4, 180)
    s.box("Wood", (OX + 5.4, 1.2, OZ - 4.2), (2.6, 0.12, 1.5))
    for dx in (-1.1, 1.1):
        for dz in (-0.55, 0.55):
            s.box("Steel", (OX + 5.4 + dx, 0.58, OZ - 4.2 + dz), (0.1, 1.16, 0.1))
    for k, (dx, dz, rot, mat) in enumerate(((-0.6, 0.05, 12, "BookBlue"), (-0.55, 0.0, -9, "BookTan"), (0.5, -0.1, 24, "BookRed"))):
        s.box(mat, (OX + 5.4 + dx, 1.29 + 0.05 * (k % 2), OZ - 4.2 + dz), (0.8, 0.05, 1.05), rot)
    # one tube lit over the bench, one at the far end on its last legs, one dead between
    kit.tube_light(s, OX + 1.4, H, OZ - 1.6, length=5.0, color=SICK, range_=16, brightness=0.3)
    kit.tube_light(s, OX + 5.0, H, OZ - 5.6, length=5.0, color=SICK, on=False)
    kit.tube_light(s, OX + 5.6, H, OZ - 9.6, length=5.0, color=SICK, range_=14, brightness=0.16, flicker=True)
