"""The roof of an old hotel in the rain at night: Checkmate told for the Coven (cinema/shots/win_checkmate_coven.py; rebuilt
2026-12-24: it was an empty deck and a grey nothing beyond it).

The chess table stands on a terrace of boards at the roof's origin (plan.ROOFRAIN), one player on each side of it (z), so three
things are behind somebody's head: the hotel's red sign on the south parapet, facing the roof (+z); the street and the lit
fronts across it, cyan and pink (-z); and two roofs a little higher, east and west, where the rifles lie (x). Wires of small
warm bulbs hang over the terrace. The street is 64 below."""

import math
import random

from maps import kit
from maps.venues.sets import plan as P

OX, OZ = P.ROOFRAIN
X0, X1, Z0, Z1 = -14.0, 14.0, -10.0, 15.0
STREET = -64.0
PARAPET = 1.3
RED = (255, 52, 66)
SIGN_Z = 14.6
NEST_X, NEST_Y = 34.0, 8.0  # the roofs beside: their edge toward us, how high over the deck


def ring(s, x0, z0, x1, z1, y, h):
    """A brick parapet with stone coping round a roof."""
    edges = [((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))]
    for (ax, az), (bx, bz) in edges:
        mx, mz, lx, lz = (ax + bx) / 2, (az + bz) / 2, abs(bx - ax), abs(bz - az)
        s.box("BrickDark", (mx, y + h / 2, mz), (lx + 0.7, h, 0.7) if lx else (0.7, h, lz + 0.7))
        s.box("Stone", (mx, y + h + 0.1, mz), (lx + 1.0, 0.2, 1.0) if lx else (1.0, 0.2, lz + 1.0))


def front(s, rng, a, b, out, y0, y1, chance, lamps=("WindowLit", "DimWarm", "DimWindow", "WindowCool")):
    """Lit windows on a wall from a to b (x, z), looking `out`."""
    (ax, az), (bx, bz) = a, b
    length = math.hypot(bx - ax, bz - az)
    ux, uz = (bx - ax) / length, (bz - az) / length
    hidden = {(1, 0): "-x", (-1, 0): "+x", (0, 1): "-z", (0, -1): "+z"}[out]
    for j in range(int((y1 - y0) / 4.4)):
        for i in range(int(length / 3.6)):
            if rng.random() > chance:
                continue
            u = (i + 0.5) * length / int(length / 3.6)
            at = (OX + ax + ux * u + out[0] * 0.05, y0 + 4.4 * (j + 0.5), OZ + az + uz * u + out[1] * 0.05)
            s.box(rng.choice(lamps), at, (0.1, 2.3, 1.6) if out[0] else (1.6, 2.3, 0.1), skip=(hidden, "+y", "-y"))


def block(s, rng, x0, z0, x1, z1, top, faces, chance=0.32, mat="CityFacade"):
    s.box(mat, (OX + (x0 + x1) / 2, (top + STREET) / 2, OZ + (z0 + z1) / 2), (x1 - x0, top - STREET, z1 - z0), skip=("-y",))
    s.box("CityRoof", (OX + (x0 + x1) / 2, top + 0.2, OZ + (z0 + z1) / 2), (x1 - x0 + 0.8, 0.6, z1 - z0 + 0.8))
    for f in faces:
        a, b = {(0, 1): ((x0, z1), (x1, z1)), (0, -1): ((x0, z0), (x1, z0)), (1, 0): ((x1, z0), (x1, z1)), (-1, 0): ((x0, z0), (x0, z1))}[f]
        front(s, rng, a, b, f, max(STREET + 6, -34.0), top - 2, chance)


def letters(s):
    """HOTEL, in red tubes on a steel lattice over the south parapet; read from the terrace."""
    tall, y0, z = 4.6, 2.6, OZ + SIGN_Z
    t = 0.36

    # (the reader looks +z: their right is -x)
    def bar(cx, u0, v0, u1, v1):
        x0, x1 = OX - (cx + u0), OX - (cx + u1)
        s.tube("NeonRed", (x0, y0 + v0 * tall, z), (x1, y0 + v1 * tall, z), t / 2, 8)

    def back(cx, u0, v0, u1, v1):
        x0, x1 = OX - (cx + u0), OX - (cx + u1)
        lx, ly = abs(x1 - x0) + 0.75, abs(v1 - v0) * tall + 0.75
        s.box("BlackMetal", ((x0 + x1) / 2, y0 + (v0 + v1) / 2 * tall, z + 0.42), (lx, ly, 0.4))

    w = 1.25
    glyphs = {
        "H": [(-w, 0, -w, 1), (w, 0, w, 1), (-w, 0.52, w, 0.52)],
        "T": [(-w, 1, w, 1), (0, 0, 0, 1)],
        "E": [(-w, 0, -w, 1), (-w, 0, w, 0), (-w, 0.52, w * 0.6, 0.52), (-w, 1, w, 1)],
        "L": [(-w, 0, -w, 1), (-w, 0, w, 0)],
    }
    for k, g in enumerate("HOTEL"):
        cx = (k - 2) * 4.1 - 0.5
        if g == "O":
            pts = [(cx + 1.4 * math.sin(math.tau * i / 20), 0.5 + 0.5 * math.cos(math.tau * i / 20)) for i in range(21)]
            for (a, b), (c, d) in zip(pts, pts[1:]):
                s.tube("NeonRed", (OX - a, y0 + b * tall, z), (OX - c, y0 + d * tall, z), t / 2, 8)
                mx, my = (a + c) / 2, (b + d) / 2
                s.box("BlackMetal", (OX - mx, y0 + my * tall, z + 0.42), (0.75, 0.95, 0.4))
            continue
        for u0, v0, u1, v1 in glyphs[g]:
            bar(cx, u0, v0, u1, v1)
            back(cx, u0, v0, u1, v1)
    # the lattice it stands on
    for x in range(-10, 11, 4):
        s.tube("DarkMetal", (OX + x, 0.0, z + 0.75), (OX + x, y0 + tall + 0.6, z + 0.75), 0.09, 6)
        s.tube("DarkMetal", (OX + x, 0.1, z - 1.6), (OX + x, y0 + 1.4, z + 0.75), 0.06, 5)
    for y in (y0 - 0.5, y0 + tall * 0.5, y0 + tall + 0.5):
        s.tube("DarkMetal", (OX - 10.4, y, z + 0.75), (OX + 10.4, y, z + 0.75), 0.08, 6)
    for k in range(5):
        a, b = -10 + 4 * k, -6 + 4 * k
        s.tube("DarkMetal", (OX + a, y0 - 0.5, z + 0.8), (OX + b, y0 + tall * 0.5, z + 0.8), 0.04, 4)
        s.tube("DarkMetal", (OX + b, y0 + tall * 0.5, z + 0.8), (OX + a, y0 + tall + 0.5, z + 0.8), 0.04, 4)


def terrace(s):
    # boards laid on the deck, a gap between them; a step's edge round it
    n = 15
    for k in range(n):
        z = OZ - 6.0 + 12.0 * (k + 0.5) / n
        s.box("Wood", (OX + (0.06 if k % 2 else -0.05), 0.0, z), (12.4, 0.12, 12.0 / n - 0.07), skip=("-y",))
    for sx in (-1, 1):
        s.box("DarkMetal", (OX + sx * 6.35, 0.02, OZ), (0.1, 0.2, 12.2), skip=("-y",))
    # four posts, wires of small bulbs between them, a loop over each side
    posts = [(-7.2, -6.6), (7.2, -6.6), (7.2, 7.0), (-7.2, 7.0)]
    for x, z in posts:
        s.tube("BlackMetal", (OX + x, 0.0, OZ + z), (OX + x, 9.6, OZ + z), 0.09, 8)
        s.cylinder("Stone", (OX + x, 0.0, OZ + z), 0.62, 0.7, 12)
    for (ax, az), (bx, bz) in zip(posts, posts[1:] + posts[:1]):
        last = None
        for i in range(13):
            u = i / 12
            p = (OX + ax + (bx - ax) * u, 9.5 - 1.5 * 4 * u * (1 - u), OZ + az + (bz - az) * u)
            if last:
                s.tube("BlackMetal", last, p, 0.03, 4)
            last = p
            if 0 < i < 12:
                s.lathe("NeonWarm", (p[0], p[1] - 0.42, p[2]), [(0.0, 0.0), (0.11, 0.06), (0.13, 0.15), (0.08, 0.26), (0.0, 0.28)], 8)
                s.cylinder("BlackMetal", (p[0], p[1] - 0.16, p[2]), 0.06, 0.16, 6)
    # what is put away for the rain: crates under a sheet, two folded parasols against them
    for x, z, w, h in ((-9.8, -2.6, 2.2, 1.5), (-9.6, -0.2, 1.8, 1.1), (9.9, -4.4, 2.0, 1.4)):
        s.box("Wood", (OX + x, h / 2, OZ + z), (w, h, w * 0.9))
        s.box("DarkMetal", (OX + x, h + 0.04, OZ + z), (w + 0.12, 0.08, w * 0.9 + 0.12))


def deck(s):
    x0, z0, x1, z1 = OX + X0, OZ + Z0, OX + X1, OZ + Z1
    kit.floor(s, x0, z0, x1, z1, "AsphaltWet")
    for x, z, rx, rz in ((-3.0, 9.4, 2.4, 1.3), (3.4, 11.4, 1.9, 1.0), (-10.4, 7.4, 1.6, 1.9), (10.6, 1.4, 1.8, 1.3), (-2.0, -8.2, 2.6, 0.9)):
        kit.puddle(s, OX + x, OZ + z, rx, rz)
    ring(s, x0, z0, x1, z1, 0.0, PARAPET)
    # the hotel under it
    s.box("BrickDark", ((x0 + x1) / 2, STREET / 2 - 0.5, (z0 + z1) / 2), (x1 - x0 + 0.8, -STREET - 1.0, z1 - z0 + 0.8), skip=("-y", "+y"))
    rng = random.Random(8)
    front(s, rng, (X0, Z0 - 0.4), (X1, Z0 - 0.4), (0, -1), -40.0, -3.0, 0.3)
    front(s, rng, (X0 - 0.4, Z0), (X0 - 0.4, Z1), (-1, 0), -40.0, -3.0, 0.3)
    front(s, rng, (X1 + 0.4, Z0), (X1 + 0.4, Z1), (1, 0), -40.0, -3.0, 0.3)
    # the stair's hut in the south-west corner, its door and lamp; a chimney, an air unit and its pipe
    hx, hz = OX - 11.9, OZ + 10.6
    s.box("BrickDark", (hx, 3.6, hz), (3.6, 7.2, 4.6))
    s.box("Stone", (hx, 7.35, hz), (4.2, 0.3, 5.2))
    s.box("PaintSteel", (hx + 1.85, 2.75, hz - 0.2), (0.12, 5.5, 2.5))
    s.box("BlackMetal", (hx + 1.93, 2.7, hz - 1.15), (0.1, 0.5, 0.14))
    s.light("point", (hx + 2.5, 6.2, hz - 0.2), (255, 190, 120), 9, 0.5, shadows=False, glow=((0.35, 0.3, 0.5), (255, 214, 160)))
    s.box("BrickDark", (OX + 11.4, 2.6, OZ + 9.0), (1.8, 5.2, 2.6))
    s.box("Stone", (OX + 11.4, 5.3, OZ + 9.0), (2.2, 0.25, 3.0))
    for dz in (-0.7, 0.7):
        s.cylinder("BrickRed", (OX + 11.4, 5.4, OZ + 9.0 + dz), 0.34, 0.9, 12)
    s.box("PaintSteel", (OX - 11.4, 1.3, OZ - 6.6), (2.6, 2.1, 3.2))
    s.box("BlackMetal", (OX - 11.4, 0.15, OZ - 6.6), (2.9, 0.3, 3.5))
    s.cylinder("BlackMetal", (OX - 11.4, 2.35, OZ - 6.6), 0.95, 0.12, 18)
    s.tube("PaintSteel", (OX - 12.9, 0.5, OZ - 5.0), (OX - 12.9, 0.5, OZ + 8.2), 0.2, 8)


def nests(s):
    """The two roofs the rifles lie on, a little over the terrace."""
    rng = random.Random(21)
    for sx in (-1, 1):
        a, b = sorted((sx * NEST_X, sx * (NEST_X + 17.0)))
        block(s, rng, a, -11.0, b, 11.0, NEST_Y - 0.5, ((-sx, 0), (0, 1), (0, -1)), 0.34, "CityFacadeWarm")
        kit.floor(s, OX + a, OZ - 11.0, OX + b, OZ + 11.0, "AsphaltWet", y=NEST_Y)
        ring(s, OX + a, OZ - 11.0, OX + b, OZ + 11.0, NEST_Y, 0.55)
        # a water tank behind them
        tx = OX + sx * (NEST_X + 11.5)
        for dx, dz in ((-1.3, -1.3), (1.3, -1.3), (-1.3, 1.3), (1.3, 1.3)):
            s.tube("BlackMetal", (tx + dx, NEST_Y, OZ + 5.5 + dz), (tx + dx * 0.9, NEST_Y + 2.4, OZ + 5.5 + dz * 0.9), 0.13, 6)
        s.cylinder("Wood", (tx, NEST_Y + 2.4, OZ + 5.5), 1.9, 4.4, 20)
        s.lathe("Slate", (tx, NEST_Y + 6.8, OZ + 5.5), [(2.15, 0.0), (0.12, 1.2)], 20)
        for y in (0.4, 2.0, 3.8):
            s.cylinder("BlackMetal", (tx, NEST_Y + 2.4 + y, OZ + 5.5), 1.95, 0.12, 20)


def city(s):
    rng = random.Random(5)
    # the street in front, wet; what lies between the blocks
    kit.floor(s, OX - 78.0, OZ - 92.0, OX + 78.0, OZ + 60.0, "AsphaltWet", y=STREET)
    # across the street: fronts that stand over the roof's edge, their signs
    block(s, rng, -46.0, -62.0, -19.0, -40.0, 9.0, ((0, 1), (1, 0)), 0.42, "CityFacadeWarm")
    block(s, rng, -18.0, -66.0, 7.0, -42.0, 21.0, ((0, 1),), 0.4)
    block(s, rng, 8.0, -60.0, 30.0, -39.0, 5.0, ((0, 1), (-1, 0)), 0.42, "CityFacadeWarm")
    block(s, rng, 31.0, -70.0, 56.0, -44.0, 27.0, ((0, 1), (-1, 0)), 0.36)
    for x0, x1, z, top in ((-70, -50, -80, 34), (-34, -12, -90, 44), (10, 28, -88, 38), (58, 76, -78, 18)):
        block(s, rng, x0, z - 8, x1, z + 8, top, ((0, 1),), 0.3)
    # south, behind the sign
    for x0, x1, z, top in ((-50, -26, 44, 10), (-22, 2, 50, 22), (6, 28, 46, 14), (32, 56, 52, 26)):
        block(s, rng, x0, z - 9, x1, z + 9, top, ((0, -1),), 0.34)
    # upright signs: a black board, tubes down it
    for x, z, y0, y1, mat in ((-25.0, -39.4, -9.0, 7.6, "NeonCyan"), (13.4, -38.4, -12.0, 3.8, "NeonPink"), (-4.0, -41.4, 4.0, 17.0, "NeonPink"), (36.0, -43.4, 2.0, 18.0, "NeonCyan")):
        w = 2.6
        s.box("BlackMetal", (OX + x, (y0 + y1) / 2, OZ + z), (w + 0.5, y1 - y0 + 0.6, 0.6))
        for dx in (-w / 2, w / 2):
            s.tube(mat, (OX + x + dx, y0, OZ + z + 0.4), (OX + x + dx, y1, OZ + z + 0.4), 0.11, 6)
        n = 5
        for k in range(n):  # (what it says, from here: strokes)
            cy = y0 + (y1 - y0) * (k + 0.5) / n
            h = (y1 - y0) / n * 0.3
            for a, b in rng.sample([((-0.8, 1), (0.8, 1)), ((-0.8, 0), (0.8, 0)), ((-0.8, -1), (0.8, -1)), ((0, 1), (0, -1)), ((-0.8, 1), (-0.8, -1)), ((0.8, 0), (0.8, -1))], 4):
                s.tube(mat, (OX + x + a[0], cy + a[1] * h, OZ + z + 0.4), (OX + x + b[0], cy + b[1] * h, OZ + z + 0.4), 0.12, 6)
    for x, z in ((-20.0, -20.0), (16.0, -27.0), (2.0, -19.0)):
        s.box("CarGrey", (OX + x, STREET + 0.9, OZ + z), (7.4, 1.6, 3.4))
        for dz in (-1.1, 1.1):
            s.box("NeonWarm", (OX + x - 3.75, STREET + 0.9, OZ + z + dz), (0.1, 0.4, 0.6))
            s.box("NeonRed", (OX + x + 3.75, STREET + 0.9, OZ + z + dz), (0.1, 0.4, 0.6))


def build(s):
    deck(s)
    terrace(s)
    letters(s)
    nests(s)
    city(s)
