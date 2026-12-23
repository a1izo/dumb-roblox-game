"""The boiler room under the Bureau (the win "The Final Page" told for the Bureau: cinema/shots/win_final_bureau.py): a low
brick cellar with one very big, very old boiler in its north end. Its firebox is open to the room, a real one: brick inside,
deep enough for a camera to lie in it and look out. A steel table south of the middle of the room (plan.BOILER), pipes with
red valves down both walls, coal in its bin. The firebox's door, the coals in it, the shovel and the book are the shot's own."""

import math

from maps import kit
from maps.venues.sets import plan as P

OX, OZ = P.BOILER
X0, X1, Z0, Z1, H = -8.6, 8.6, -12.6, 10.4, 11.4
FRONT, BACK, R, CY = -5.6, -11.4, 3.9, 4.45  # the boiler: its front plate, its back, its radius, its middle's height
MW, M0, M1 = 1.6, 2.3, 5.0  # the firebox's mouth: half as wide as this, from here to here
TABLE_Z = 4.1  # the steel table's middle, its top at 2.75


def disc(s, mat, z, r, hole=None, n=40):
    """The boiler's end, facing south, with the mouth cut in it."""
    ring = [2 * math.pi * k / n for k in range(n + 1)]
    out = [(OX + r * math.cos(a), CY + r * math.sin(a), z) for a in ring]
    if hole is None:
        s.polygon(mat, out[:-1])
        return
    hw, y0, y1 = hole
    cy, hh = (y0 + y1) / 2, (y1 - y0) / 2
    inner = []
    for a in ring:
        c, q = math.cos(a), math.sin(a)
        k = min(hw / abs(c) if abs(c) > 1e-6 else 1e9, hh / abs(q) if abs(q) > 1e-6 else 1e9)
        inner.append((OX + k * c, cy + k * q, z))
    corners = [(OX + sx * hw, cy + sy * hh, z) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    for k in range(n):
        s.polygon(mat, [out[k], out[k + 1], inner[k + 1], inner[k]])
        for c in corners:  # (the corner between two spokes)
            p, q = inner[k], inner[k + 1]
            if abs(p[0] - q[0]) > 1e-6 and abs(p[1] - q[1]) > 1e-6 and min(p[0], q[0]) - 1e-6 <= c[0] <= max(p[0], q[0]) + 1e-6 and min(p[1], q[1]) - 1e-6 <= c[1] <= max(p[1], q[1]) + 1e-6:
                s.polygon(mat, [p, q, c])


def shell(s, mat, r, z0, z1, n=40):
    """A band of the drum, from z0 (north) to z1 (south)."""
    circ = 2 * math.pi * r
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p = lambda t, z: (OX + r * math.cos(t), CY + r * math.sin(t), OZ + z)  # noqa: E731
        s.polygon(mat, [p(a, z1), p(a, z0), p(b, z0), p(b, z1)],
                  [(circ * k / n, 0), (circ * k / n, z1 - z0), (circ * (k + 1) / n, z1 - z0), (circ * (k + 1) / n, 0)])


def valve(s, x, y, z, out, r=0.62):
    """A red wheel on its spindle, standing out from a pipe along x."""
    x1 = x + out * 0.75
    s.tube("Brass", (x, y, z), (x1, y, z), 0.09, 10)
    pts = [(x1, y + r * math.cos(2 * math.pi * k / 16), z + r * math.sin(2 * math.pi * k / 16)) for k in range(17)]
    for a, b in zip(pts, pts[1:]):
        s.tube("Vermilion", a, b, 0.075, 6)
    for k in range(4):
        a = math.pi * k / 4
        s.tube("Vermilion", (x1, y + r * math.cos(a), z + r * math.sin(a)), (x1, y - r * math.cos(a), z - r * math.sin(a)), 0.05, 6)
    s.tube("Brass", (x1 - out * 0.1, y, z), (x1 + out * 0.12, y, z), 0.15, 12)


def gauge(s, x, y, z, r, turn):
    """A pressure gauge facing south: brass, a white dial with its red part, a needle."""
    s.tube("Brass", (x, y, z), (x, y, z + 0.3), r, 24)
    s.tube("Paper", (x, y, z + 0.3), (x, y, z + 0.315), r * 0.84, 24)
    for k in range(9):
        a = math.radians(225 - 270 * k / 8)
        rot = math.degrees(a) - 90
        s.obox("Vermilion" if k >= 6 else "BlackTrim", (x + 0.68 * r * math.cos(a), y + 0.68 * r * math.sin(a), z + 0.32), (0.035, 0.17 * r, 0.02),
               (math.cos(math.radians(rot)), math.sin(math.radians(rot)), 0), (-math.sin(math.radians(rot)), math.cos(math.radians(rot)), 0), (0, 0, 1))
    a = math.radians(turn)
    s.obox("BlackTrim", (x + 0.25 * r * math.cos(a), y + 0.25 * r * math.sin(a), z + 0.335), (0.66 * r, 0.045, 0.02),
           (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1))
    s.tube("Brass", (x, y, z + 0.32), (x, y, z + 0.37), 0.08 * r + 0.03, 12)


def boiler(s):
    zf, zb = OZ + FRONT, OZ + BACK
    s.box("Concrete", (OX, 0.4, (zf + zb) / 2 + 0.1), (6.6, 0.8, 7.0))
    for z in (FRONT - 1.0, BACK + 1.0):
        s.box("BrickDark", (OX, 0.95, OZ + z), (5.6, 1.1, 1.0))
    shell(s, "DarkMetal", R, BACK, FRONT)
    for z in (FRONT - 0.36, -8.4, BACK + 0.4):  # (its riveted seams)
        shell(s, "BlackMetal", R + 0.09, z - 0.3, z + 0.3)
        for face, zz in ((1, z + 0.3), (-1, z - 0.3)):
            n = 40
            for k in range(n):
                a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
                q = [(OX + r * math.cos(t), CY + r * math.sin(t), OZ + zz) for t, r in ((a, R - 0.05), (a, R + 0.09), (b, R + 0.09), (b, R - 0.05))]
                s.polygon("BlackMetal", q if face > 0 else q[::-1])
        for k in range(30):
            a = 2 * math.pi * k / 30
            c, q = math.cos(a), math.sin(a)
            s.tube("BlackMetal", (OX + (R + 0.07) * c, CY + (R + 0.07) * q, OZ + z), (OX + (R + 0.17) * c, CY + (R + 0.17) * q, OZ + z), 0.09, 6)
    # the front: a plate, a rim of rivets, the mouth in a heavy frame
    disc(s, "BlackMetal", zf, R, (MW + 0.1, M0 - 0.1, M1 + 0.1))
    for k in range(32):
        a = 2 * math.pi * k / 32
        s.tube("DarkMetal", (OX + 3.62 * math.cos(a), CY + 3.62 * math.sin(a), zf), (OX + 3.62 * math.cos(a), CY + 3.62 * math.sin(a), zf + 0.09), 0.095, 8)
    for side in (-1, 1):
        s.box("DarkMetal", (OX + side * (MW + 0.17), (M0 + M1) / 2, zf + 0.02), (0.34, M1 - M0 + 0.68, 0.5))
    for y in (M0 - 0.17, M1 + 0.17):
        s.box("DarkMetal", (OX, y, zf + 0.02), (MW * 2, 0.34, 0.5))
    s.box("DarkMetal", (OX, M0 - 0.4, zf + 0.42), (4.2, 0.14, 1.1))  # (the lip in front of it)
    for y in (M0 + 0.4, M1 - 0.4):  # (the hinges' knuckles)
        s.tube("DarkMetal", (OX - MW - 0.3, y - 0.22, zf + 0.36), (OX - MW - 0.3, y + 0.22, zf + 0.36), 0.14, 10)
    # the ash door under it, two dampers, the gauges, the maker's plate
    s.box("DarkMetal", (OX, 1.12, zf + 0.06), (2.3, 0.7, 0.22))
    for k in range(5):
        s.box("BlackMetal", (OX - 0.8 + 0.4 * k, 1.12, zf + 0.18), (0.16, 0.46, 0.05))
    gauge(s, OX - 1.05, 6.75, zf, 0.74, 24)
    gauge(s, OX + 1.05, 6.75, zf, 0.74, 70)
    s.box("Brass", (OX, 7.75, zf + 0.04), (1.6, 0.42, 0.08))
    s.box("DarkMetal", (OX, 7.75, zf + 0.09), (1.36, 0.06, 0.03))
    # the firebox behind the mouth: old brick, a grate
    y0, y1, w, z1, z0 = 1.75, 5.5, 2.05, FRONT - 0.02, -10.9
    mid, deep = OZ + (z0 + z1) / 2, z1 - z0
    s.box("BrickDark", (OX, y0 - 0.15, mid), (w * 2 + 0.5, 0.3, deep))
    s.box("BrickDark", (OX, y1 + 0.15, mid), (w * 2 + 0.5, 0.3, deep))
    for side in (-1, 1):
        s.box("BrickDark", (OX + side * (w + 0.15), (y0 + y1) / 2, mid), (0.3, y1 - y0, deep))
    s.box("BrickDark", (OX, (y0 + y1) / 2, OZ + z0 - 0.15), (w * 2 + 0.5, y1 - y0 + 0.5, 0.3))
    # the stack and the steam pipes out of the top
    s.tube("DarkMetal", (OX, 7.9, OZ - 9.6), (OX, H + 0.1, OZ - 9.6), 1.15, 24)
    s.tube("BlackMetal", (OX, 8.7, OZ - 9.6), (OX, 9.0, OZ - 9.6), 1.27, 24)
    for x, m in ((-1.5, "RedTrim"), (1.5, "Brass")):
        s.tube(m, (OX + x, 7.9, OZ - 6.9), (OX + x, 9.7, OZ - 6.9), 0.26, 14)
        side = -1 if x < 0 else 1
        s.tube(m, (OX + x, 9.7, OZ - 6.9), (OX + side * 8.0, 9.7, OZ - 6.9), 0.26, 14)
        s.tube("DarkMetal", (OX + x, 9.35, OZ - 6.9), (OX + x, 9.95, OZ - 6.9), 0.36, 14)
        s.tube("DarkMetal", (OX + side * 4.6, 9.7, OZ - 6.9), (OX + side * 5.0, 9.7, OZ - 6.9), 0.36, 14)


def build(s):
    x0, z0, x1, z1 = OX + X0, OZ + Z0, OX + X1, OZ + Z1
    kit.floor(s, x0, z0, x1, z1, "Concrete")
    kit.ceiling(s, x0, z0, x1, z1, H, "ConcreteDark", beams=5.75, beam_mat="DarkMetal")
    door = {"at": 12.6, "w": 3.8, "bottom": 0.0, "top": 7.6, "kind": "door", "frame": "DarkMetal"}
    for a, b, ops in (((x0, z0), (x1, z0), []), ((x1, z0), (x1, z1), []), ((x1, z1), (x0, z1), [door]), ((x0, z1), (x0, z0), [])):
        kit.wall(s, a, b, H, core="ConcreteDark", side_s="BrickRed", openings=ops)
    s.box("DarkMetal", (OX - 4.0, 3.8, z1 + 0.5), (3.8, 7.6, 0.14))
    boiler(s)
    # a yellow line on the floor: no further than this
    for a, b in (((-4.5, -2.6), (4.5, -2.6)),):
        s.box("PaintYellow", (OX, 0.012, OZ + a[1]), (b[0] - a[0], 0.024, 0.26))
    for side in (-1, 1):
        s.box("PaintYellow", (OX + side * 4.37, 0.012, OZ - 5.6), (0.26, 0.024, 5.9))
    # pipes down both walls, their valves
    for side in (-1, 1):
        x = OX + side * 8.6
        kit.pipe_run(s, (x, OZ - 12.0), (x, OZ + 10.0), 8.6, (-side, 0), 0.34, 0.6, seed=3 + side)
        kit.pipe_run(s, (x, OZ - 12.0), (x, OZ + 10.0), 7.5, (-side, 0), 0.2, 0.42, mat="Brass" if side > 0 else "RedTrim", seed=5 + side)
        kit.pipe_run(s, (x, OZ - 12.0), (x, OZ + 10.0), 1.2, (-side, 0), 0.24, 0.46, seed=7 + side)
        for z in (-1.6, 5.2):
            zz = OZ + z + side * 0.8
            s.tube("PipeSteel", (x - side * 0.46, 1.2, zz), (x - side * 0.46, 8.6, zz), 0.2, 10)
            s.tube("DarkMetal", (x - side * 0.46, 4.1, zz), (x - side * 0.46, 4.9, zz), 0.32, 12)
            valve(s, x - side * 0.7, 4.5, zz, -side)
    # the table; the coal's bin; the crates by the south wall
    s.box("Steel", (OX, 2.66, OZ + TABLE_Z), (5.0, 0.18, 2.4))
    s.box("Steel", (OX, 0.8, OZ + TABLE_Z), (4.6, 0.1, 2.0))
    for dx in (-2.35, 2.35):
        for dz in (-1.05, 1.05):
            s.box("DarkMetal", (OX + dx, 1.3, OZ + TABLE_Z + dz), (0.2, 2.6, 0.2))
    for k in range(3):
        s.box("Wood", (OX - 6.5, 0.32 + 0.62 * k, OZ - 1.55), (3.8, 0.56, 0.16))
    s.box("Wood", (OX - 4.55, 0.94, OZ - 4.2), (0.16, 1.84, 5.4))
    for x, z, r in ((6.6, 8.6, 8), (6.9, 8.4, -6)):
        if r > 0:
            s.prop("EvidenceCrate", OX + x, OZ + z, r)
    # lamps in cages
    for x, z in ((-4.9, 0.4), (4.9, 4.6)):
        kit.pendant(s, OX + x, H, OZ + z, drop=2.9, shade="RedTrim", color=(255, 214, 168), range_=20, brightness=1.0, point=True)
