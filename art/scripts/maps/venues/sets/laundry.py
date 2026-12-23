"""A coin laundry at night (the death "Accident": cinema/shots/death_accident.py). A narrow shop on a wet street: washers down
the west wall, stacked dryers along the north one with a snack machine standing at the end of their row (the machine is the
shot's own prop: it falls), a folding table, a plastic bench under the shop window, the pink sign over it. The
set's origin (plan.LAUNDRY) is the floor under the middle of the snack machine's front; it faces +z, the shop window."""

from maps import kit
from maps.venues.sets import plan as P

OX, OZ = P.LAUNDRY
X0, X1, Z0, Z1, H = -8.6, 11.0, -4.4, 13.6, 10.4  # (the walls' middles: their faces half a stud inside)
COLD = (214, 230, 255)
PINK = (255, 96, 168)
TRIM = {"base": "BlackTrim", "wainscot": ("TileWhite", 5.2), "rail": "PaintTeal"}


def washers(s):
    """Four in a row on a low plinth, a shelf over them with soap boxes, their number plates."""
    x = OX + X0 + 0.55 + 1.75
    s.box("ConcreteDark", (x, 0.12, OZ + 2.95), (3.6, 0.24, 13.6))
    for k in range(4):
        s.prop("Washer", x, OZ - 2.0 + k * 3.3, -90, 1.0, y=0.24)
    s.box("WhiteTrim", (OX + X0 + 1.1, 5.7, OZ + 4.8), (1.2, 0.14, 16.0))
    for k, (dz, mat, h) in enumerate(((-5.6, "BookBlue", 0.9), (-4.9, "PaintYellow", 0.7), (-0.8, "BookGreen", 0.95), (0.1, "FrostPink", 0.75),
                                      (4.6, "BookBlue", 0.9), (6.2, "PaintYellow", 0.7))):
        s.box(mat, (OX + X0 + 1.1, 5.77 + h / 2, OZ + 4.8 + dz), (0.4, h, 0.62), 5 - 4 * (k % 3))


def dryers(s):
    for k in range(2):
        s.prop("DryerStack", OX + 4.2 + k * 3.3, OZ - 2.2, 180)
    s.box("WhiteTrim", (OX + 9.7, 4.0, OZ - 2.4), (1.4, 8.0, 3.0))
    s.box("TileWhite", (OX - 5.2, 2.2, OZ - 3.2), (4.2, 4.4, 1.4))  # the sink's block at the west end
    s.box("Steel", (OX - 5.2, 4.46, OZ - 3.1), (4.3, 0.12, 1.7))


def table(s):
    """The folding table: a pile of folded towels left on it, a basket."""
    x, z = OX + 7.2, OZ + 7.4
    s.box("WhiteTrim", (x, 3.0, z), (3.2, 0.16, 5.4))
    for dx in (-1.35, 1.35):
        for dz in (-2.4, 2.4):
            s.box("Steel", (x + dx, 1.48, z + dz), (0.12, 2.94, 0.12))
    for k, mat in enumerate(("FrostPink", "WhiteTrim", "PaintTeal", "WhiteTrim")):
        s.box(mat, (x + 0.2, 3.18 + k * 0.19, z - 1.3), (1.5 - 0.05 * k, 0.17, 1.1), 3 - 5 * (k % 2))
    s.box("BookBlue", (x - 0.1, 3.5, z + 1.1), (1.5, 0.85, 2.0), 6, skip=("+y",))
    s.box("WhiteTrim", (x - 0.1, 3.72, z + 1.1), (1.36, 0.3, 1.84), 6)


def window(s):
    """The shop window and its door to the south, the wet street and a lit sign across it, their own sign seen from behind."""
    z = OZ + Z1
    for k in range(5):
        s.box("Steel", (OX + X0 + 1.4 + k * 4.0, 5.0, z), (0.22, 8.0, 0.3))
    s.box("GlassDark", (OX + (X0 + X1) / 2, 5.0, z), (X1 - X0 - 1.0, 7.8, 0.06))
    s.box("Steel", (OX + (X0 + X1) / 2, 1.0, z), (X1 - X0 - 1.0, 0.22, 0.4))
    s.sign((OX - 1.6, 7.4, z - 0.2), 0, 7.4, 1.3, "コインランドリー", "GothamBold", PINK, None, glow=PINK)
    s.sign((OX + 5.6, 7.4, z - 0.2), 0, 3.0, 1.3, "24H", "GothamBold", (90, 240, 255), None, glow=(90, 240, 255))
    # across the street: a dark front, a few lit windows, somebody else's sign, the wet road between
    s.box("AsphaltWet", (OX + 1.2, 0.0, z + 1.9), (24.0, 0.2, 3.0))
    s.box("BrickDark", (OX + 1.2, 5.0, z + 3.6), (24.0, 10.0, 0.4))
    for k, mat in enumerate(("WindowDark", "WindowLit", "WindowDark", "WindowDark", "WindowCool")):
        s.box(mat, (OX - 7.6 + k * 4.4, 6.4, z + 3.36), (1.9, 2.2, 0.06))
    s.box("NeonCyan", (OX + 3.4, 3.4, z + 3.3), (3.4, 0.1, 0.06))
    s.box("NeonOrange", (OX - 5.0, 3.6, z + 3.3), (0.7, 2.2, 0.06))
    for y in (6.55, 8.25):
        s.box("NeonPink", (OX - 1.6, y, z - 0.24), (7.8, 0.07, 0.07))


def build(s):
    x0, z0, x1, z1 = OX + X0, OZ + Z0, OX + X1, OZ + Z1
    kit.floor(s, x0, z0, x1, z1, "TileChecker")
    kit.ceiling(s, x0, z0, x1, z1, H, "Ceiling")
    street = {"at": (X1 - X0) / 2, "w": X1 - X0 - 1.2, "bottom": 1.0, "top": 9.0, "kind": "open", "frame": None}
    runs = [((x0, z0), (x1, z0), []), ((x1, z0), (x1, z1), []), ((x1, z1), (x0, z1), [street]), ((x0, z1), (x0, z0), [])]
    for a, b, ops in runs:
        kit.wall(s, a, b, H, core="ConcreteDark", side_s="PlasterCream", openings=ops, trim_s=TRIM)
    washers(s)
    dryers(s)
    table(s)
    window(s)
    # a bench in the window, a bin by the machine, the rules on the wall, a clock
    s.prop("StreetBench", OX - 4.6, OZ + 12.0, 0)
    s.prop("TrashCan", OX + 9.2, OZ + 3.0, 15)
    s.prop("ChipBag", OX + 8.9, OZ + 1.7, 40)
    kit.picture(s, x1 - 0.5, 6.6, OZ + 2.2, 90, w=2.2, h=3.0, frame="WhiteTrim", inner="Paper", border=0.1)
    kit.picture(s, x1 - 0.5, 6.6, OZ + 5.4, 90, w=2.6, h=1.8, frame="WhiteTrim", inner="Paper", border=0.1)
    kit.wall_clock(s, OX - 5.2, 8.0, z0 + 0.5, 180, 0.8)
    s.sign((OX + 5.8, 9.45, z0 + 0.56), 180, 5.4, 0.8, "乾燥機 DRYERS", "GothamBold", (238, 240, 234), (40, 110, 112))
    kit.tube_light(s, OX - 1.6, H, OZ + 6.4, length=6.0, color=COLD, range_=16, brightness=0.14)
    kit.tube_light(s, OX + 6.0, H, OZ + 6.4, length=6.0, color=COLD, on=False)
    kit.tube_light(s, OX + 6.0, H, OZ - 0.2, length=5.0, color=COLD, range_=14, brightness=0.1, flicker=True)
