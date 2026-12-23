"""The writer's study (the Coven's win "The Final Page": cinema/shots/win_final_page.py): a study in an old house on a wet
night. They sit at the set's origin (plan.WRITER) facing north, to a desk and the tall window beyond it; behind them, in the
middle of the south wall, the only door, books from floor to ceiling on either side of it, and a passage beyond it with nothing
in it but whoever is coming. The desk, the chair, the candles, the book and the door's leaf are the shot's own."""

from maps import kit
from maps.venues.sets import plan as P

OX, OZ = P.WRITER
X0, X1, Z0, Z1, H = -8.5, 8.5, -9.8, 8.2, 12.0
DOOR_W, DOOR_H = 4.6, 9.05
END = 19.0  # the far end of the passage


def window(s):
    z = OZ + Z0
    s.box("WindowMoon", (OX, 5.9, z - 0.34), (4.4, 7.0, 0.06))
    for x, w in ((-2.3, 0.3), (0.0, 0.16), (2.3, 0.3)):
        s.box("Wood", (OX + x, 5.9, z - 0.1), (w, 7.0, 0.34))
    for y, h in ((2.3, 0.26), (4.6, 0.1), (7.0, 0.1), (9.45, 0.3)):
        s.box("Wood", (OX, y, z - 0.1), (4.9, h, 0.34))
    s.box("Wood", (OX, 2.16, z + 0.2), (5.4, 0.16, 0.8))
    s.tube("Brass", (OX - 3.5, 9.8, z + 0.5), (OX + 3.5, 9.8, z + 0.5), 0.07, 10)
    for side in (-1, 1):
        for k in range(6):
            x = OX + side * (2.25 + 0.24 * k)
            s.tube("FabricRed", (x, 0.1, z + 0.5 + 0.08 * (k % 2)), (x, 9.75, z + 0.5 + 0.08 * (k % 2)), 0.15, 8)


def build(s):
    x0, z0, x1, z1 = OX + X0, OZ + Z0, OX + X1, OZ + Z1
    kit.floor(s, x0, z0, x1, z1, "WoodFloorDark", border=("Parquet", 1.2))
    kit.ceiling(s, x0, z0, x1, z1, H, "WoodPanel", beams=4.25, beam_mat="Wood")
    trim = {"base": "BlackTrim", "wainscot": ("WoodPanel", 3.4), "rail": "Wood", "crown": "Wood"}
    hole = {"at": -X0, "w": 4.4, "bottom": 2.4, "top": 9.4, "kind": "gap"}
    gap = {"at": X1, "w": DOOR_W, "bottom": 0.0, "top": DOOR_H, "kind": "gap"}
    for a, b, ops in (((x0, z0), (x1, z0), [hole]), ((x1, z0), (x1, z1), []), ((x1, z1), (x0, z1), [gap]), ((x0, z1), (x0, z0), [])):
        kit.wall(s, a, b, H, core="ConcreteDark", side_s="WallHall", openings=ops, trim_s=trim)
    window(s)
    # the door's frame, deep and dark, and the passage beyond it
    for side in (-1, 1):
        s.box("Wood", (OX + side * (DOOR_W / 2 + 0.26), DOOR_H / 2, z1 - 0.1), (0.52, DOOR_H, 0.36))
        s.box("WallHall", (OX + side * 3.9, H / 2, OZ + (Z1 + END) / 2 + 0.4), (1.0, H, END - Z1))
        s.box("WoodPanel", (OX + side * 3.36, 1.7, OZ + (Z1 + END) / 2 + 0.4), (0.08, 3.4, END - Z1))
    s.box("Wood", (OX, DOOR_H + 0.3, z1 - 0.12), (DOOR_W + 1.4, 0.6, 0.42))
    s.box("Wood", (OX, DOOR_H + 0.68, z1 - 0.18), (DOOR_W + 1.8, 0.16, 0.56))
    s.box("WoodFloorDark", (OX, -0.25, OZ + (Z1 + END) / 2 + 0.4), (7.0, 0.5, END - Z1))
    s.box("CeilingPlasterDark", (OX, 10.6, OZ + (Z1 + END) / 2 + 0.4), (7.0, 0.4, END - Z1))
    s.box("WallHall", (OX, H / 2, OZ + END + 0.5), (8.4, H, 0.6))
    s.box("Wood", (OX, -0.02, z1 + 0.5), (DOOR_W, 0.06, 1.2))  # (the sill)
    # books on both sides of the door and down both walls
    for x in (-5.5, 5.5):
        s.prop("BookcaseTall", OX + x, OZ + Z1 - 1.0, 0)
    for x, rot in ((X0 + 1.1, -90), (X1 - 1.1, 90)):
        for z in (-6.0, -1.2, 3.6):
            s.prop("BookcaseTall", OX + x, OZ + z, rot)
    # a carpet under the desk, its border
    s.box("CarpetRed", (OX, 0.03, OZ - 0.6), (9.4, 0.06, 9.0))
    for side in (-1, 1):
        s.box("Gold", (OX + side * 4.3, 0.045, OZ - 0.6), (0.12, 0.07, 8.4))
        s.box("Gold", (OX, 0.045, OZ - 0.6 + side * 4.14), (8.7, 0.07, 0.12))
    s.prop("FloorGlobe", OX + 4.6, OZ - 6.6, 20)
