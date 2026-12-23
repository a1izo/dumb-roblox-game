"""The clock tower at night (the death "Their time ran out": cinema/shots/death_clock.py). The set's origin (plan.TOWER) is the ledge
under the dial, its middle, its top; the dial's face looks +z, out over a street a long way down. The dial is milk glass lit from
behind, sixty minutes of iron round it and the numbers of the seconds outside them, one of them red: 40. The three hands are the
shot's own (props_clock.py): they turn in planes in front of the glass."""

import math
import random

import bpy

from maps.venues.scenes import parts
from maps.venues.sets import plan as P

OX, OZ = P.TOWER
HUB = 16.5  # the dial's middle over the ledge
R = 16.0  # the glass
STREET = -80.0
LEDGE = 2.2  # how far the ledge stands out


def annulus(s, mat, r0, r1, z0, z1, seg=96, back=False, y=HUB, x=0.0):
    """A ring standing upright round the dial's middle: its face at z1, its outer and inner edges back to z0."""
    for k in range(seg):
        a, b = math.tau * k / seg, math.tau * (k + 1) / seg
        ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        at = lambda c, n, r, z: (OX + x + c * r, y + n * r, OZ + z)  # noqa: E731
        mid = (math.cos((a + b) / 2), math.sin((a + b) / 2), 0)
        if r0 > 0:
            parts.poly(s, mat, [at(ca, sa, r0, z1), at(ca, sa, r1, z1), at(cb, sb, r1, z1), at(cb, sb, r0, z1)], (0, 0, 1))
            parts.poly(s, mat, [at(ca, sa, r0, z0), at(ca, sa, r0, z1), at(cb, sb, r0, z1), at(cb, sb, r0, z0)], (-mid[0], -mid[1], 0))
        else:
            parts.poly(s, mat, [at(0, 0, 0, z1), at(ca, sa, r1, z1), at(cb, sb, r1, z1)], (0, 0, 1))
        parts.poly(s, mat, [at(ca, sa, r1, z0), at(ca, sa, r1, z1), at(cb, sb, r1, z1), at(cb, sb, r1, z0)], mid)


def spoke(s, mat, a, r0, r1, w, z0, z1):
    """A bar lying on the dial, from r0 to r1, at a (degrees clockwise from twelve)."""
    a = math.radians(a)
    d, t = (math.sin(a), math.cos(a), 0.0), (math.cos(a), -math.sin(a), 0.0)
    m = (r0 + r1) / 2
    s.obox(mat, (OX + d[0] * m, HUB + d[1] * m, OZ + (z0 + z1) / 2), (w, r1 - r0, z1 - z0), t, d, (0, 0, 1))


def figure(s, mat, text, x, y, height, z):
    """A number cut out of plate, standing on the dial: its middle at x, y, `height` tall (a sign's letters wear the game's own
    handwriting: seen 2026-12-23)."""
    curve = bpy.data.curves.new("Figure", "FONT")
    curve.body = text
    curve.font = bpy.data.fonts.get("InscriptionSerif") or bpy.data.fonts.load(r"C:\Windows\Fonts\georgiab.ttf", check_existing=True)
    curve.resolution_u = 4
    obj = bpy.data.objects.new("Figure", curve)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    pts = [(v.co.x, v.co.y) for v in me.vertices]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    k = height / (y1 - y0)
    for face in me.polygons:
        at = [(OX + x + (pts[i][0] - (x0 + x1) / 2) * k, HUB + y + (pts[i][1] - (y0 + y1) / 2) * k, OZ + z) for i in face.vertices]
        parts.poly(s, mat, at, (0, 0, 1))
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(me)


def dial(s):
    annulus(s, "DialGlow", 0.0, R, 0.0, 0.15)
    # the iron that holds the glass: a rose in the middle, twelve ribs, two rings, the minutes
    annulus(s, "BlackMetal", 0.0, 1.9, 0.0, 0.42, 48)
    annulus(s, "Brass", 0.0, 0.34, 0.3, 3.2, 24)  # the arbor the three hands turn on
    annulus(s, "BlackMetal", 3.1, 3.3, 0.1, 0.3, 64)
    annulus(s, "BlackMetal", 7.0, 7.16, 0.1, 0.26, 96)
    for k in range(12):
        spoke(s, "BlackMetal", 30 * k + 15, 1.6, 7.1, 0.11, 0.1, 0.27)
        # a leaf of iron at the end of each rib
        a = math.radians(30 * k + 15)
        cx, cy = math.sin(a) * 5.2, math.cos(a) * 5.2
        d, t = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
        pts = [(cx + d[0] * u + t[0] * v, cy + d[1] * u + t[1] * v) for u, v in ((1.5, 0), (0.2, 0.42), (-1.1, 0), (0.2, -0.42))]
        parts.poly(s, "BlackMetal", [(OX + px, HUB + py, OZ + 0.29) for px, py in pts], (0, 0, 1))
    annulus(s, "BlackMetal", 11.3, 11.42, 0.1, 0.26, 120)
    annulus(s, "BlackMetal", 12.5, 12.62, 0.1, 0.26, 120)
    for k in range(60):
        five = k % 5 == 0
        spoke(s, "LacquerRed" if k == 40 else "BlackMetal", 6 * k, 11.1 if five else 11.42, 12.5, 0.42 if five else 0.13, 0.1, 0.3)
    for k in range(12):
        n = 5 * k or 60
        a = math.radians(6 * n)
        red = n == 40
        figure(s, "LacquerRed" if red else "BlackMetal", str(n), math.sin(a) * 14.2, math.cos(a) * 14.2, 1.9 if red else 1.5, 0.24)
    # its surround: a gilt bead, a moulded stone ring with blocks round it
    annulus(s, "Brass", R - 0.1, R + 0.55, 0.0, 0.62, 120)
    annulus(s, "Stone", R + 0.5, R + 2.0, 0.0, 1.0, 96)
    annulus(s, "Stone", R + 1.9, R + 2.7, 0.0, 0.6, 96)
    for k in range(24):
        spoke(s, "Stone", 15 * k + 7.5, R + 0.75, R + 1.75, 0.9, 0.9, 1.22)


def tower(s):
    """The tower round it: a square of dressed stone, a buttress up each corner, the ledge on its brackets, an open belfry and spire."""
    w = 22.0
    top = 38.0
    depth = 44.0
    s.box("BrickDark", (OX, (top + STREET) / 2, OZ - depth / 2 - 0.0), (2 * w, top - STREET, depth), skip=("-y",))
    for side in (-1, 1):
        x = OX + side * (w - 1.4)
        s.box("Stone", (x, (top + STREET) / 2, OZ + 0.7), (3.4, top - STREET, 1.5), skip=("-y", "-z"))
        for k in range(18):  # (long and short work up its edge)
            y = STREET + 6 + k * 6.6
            s.box("Stone", (x, y, OZ + 0.78), (3.8 if k % 2 else 3.6, 2.6, 1.7), skip=("-z",))
        s.box("Stone", (OX + side * (w + 0.35), (top + STREET) / 2, OZ - 2.0), (0.7, top - STREET, 4.4), skip=("-y",))
    # corners of the dial's square: a boss in each
    for sx in (-1, 1):
        for y in (HUB - 15.0, HUB + 15.0):
            annulus(s, "Stone", 0.9, 1.7, 0.0, 0.5, 32, y=y, x=sx * 15.6)
            annulus(s, "Brass", 0.0, 0.6, 0.0, 0.4, 24, y=y, x=sx * 15.6)
    # the ledge they run along: a slab, a moulding, brackets under it
    s.box("Stone", (OX, -0.3, OZ + LEDGE / 2), (2 * w - 7.2, 0.6, LEDGE), skip=("-z",))
    s.box("Stone", (OX, -0.85, OZ + 0.85), (2 * w - 7.2, 0.5, 1.7), skip=("-z",))
    for k in range(13):
        x = OX + (k - 6) * 2.9
        s.box("Stone", (x, -1.75, OZ + 0.65), (0.8, 1.3, 1.3), skip=("-z",))
        s.box("Stone", (x, -2.6, OZ + 0.4), (0.8, 0.5, 0.8), skip=("-z",))
    # below: bands of stone and tall dark windows, one or two lit
    for y in (-22.0, -44.0, -66.0):
        s.box("Stone", (OX, y, OZ + 0.35), (2 * w - 6.4, 1.0, 0.9), skip=("-z",))
        for k in range(-2, 3):
            lit = (int(-y) // 22 + k) % 5 == 0
            x = OX + k * 6.4
            s.box("Stone", (x, y + 10.6, OZ + 0.14), (3.6, 13.0, 0.4), skip=("-z",))
            s.box("WindowLit" if lit else "WindowDark", (x, y + 10.4, OZ + 0.3), (2.5, 11.4, 0.2), skip=("-z",))
            for dy in (-2.8, 0.0, 2.8):
                s.box("BlackMetal", (x, y + 10.4 + dy, OZ + 0.44), (2.5, 0.12, 0.08), skip=("-z",))
            s.box("BlackMetal", (x, y + 10.4, OZ + 0.44), (0.12, 11.4, 0.08), skip=("-z",))
    # the cornice over the dial, the belfry's arches and its dark, the spire
    s.box("Stone", (OX, top + 0.4, OZ - depth / 2 + 0.9), (2 * w + 3.4, 0.9, depth + 3.8))
    s.box("Stone", (OX, top - 0.5, OZ - depth / 2 + 0.6), (2 * w + 2.2, 1.0, depth + 2.8))
    b0, b1 = top + 0.8, top + 16.0
    s.box("Abyss", (OX, (b0 + b1) / 2, OZ - depth / 2), (34.0, b1 - b0, 34.0))
    for k in range(5):
        for z in (OZ - depth / 2 + 18.0, OZ - depth / 2 - 18.0):
            s.box("Stone", (OX + (k - 2) * 8.7, (b0 + b1) / 2, z), (2.2, b1 - b0, 2.2))
        for x in (-18.0, 18.0):
            s.box("Stone", (OX + x, (b0 + b1) / 2, OZ - depth / 2 + (k - 2) * 8.7), (2.2, b1 - b0, 2.2))
    s.box("Stone", (OX, b1 + 0.8, OZ - depth / 2), (40.0, 1.6, 40.0))
    apex, hw, y0 = (OX, b1 + 24.0, OZ - depth / 2), 19.0, b1 + 1.6
    base = [(OX - hw, y0, OZ - depth / 2 - hw), (OX + hw, y0, OZ - depth / 2 - hw), (OX + hw, y0, OZ - depth / 2 + hw), (OX - hw, y0, OZ - depth / 2 + hw)]
    for i in range(4):
        a, b = base[i], base[(i + 1) % 4]
        out = ((a[0] + b[0]) / 2 - apex[0], 6.0, (a[2] + b[2]) / 2 - apex[2])
        parts.poly(s, "Slate", [a, b, apex], out)


def building(s, rng, x, z, w, d, top, face):
    """A block of the town, its lit windows on the side `face` (a z or x direction) and on the one toward the street."""
    mat = rng.choice(("CityFacade", "CityFacadeWarm", "CityFacade"))
    y0 = STREET
    s.box(mat, (OX + x, (top + y0) / 2, OZ + z), (w, top - y0, d), skip=("-y", "+y"))
    s.box("CityRoof", (OX + x, top - 0.1, OZ + z), (w + 0.8, 0.6, d + 0.8))
    if rng.random() < 0.6:  # a tank or a stair hut on the roof
        s.box("CityFacadeWarm", (OX + x + rng.uniform(-0.25, 0.25) * w, top + 1.4, OZ + z + rng.uniform(-0.25, 0.25) * d), (w * 0.28, 2.6, d * 0.24), skip=("-y",))
    lamps = ("WindowLit", "WindowLit", "DimWarm", "WindowCool", "DimWindow")
    for nx, nz in face:
        across = d if nx else w
        cols, rows = int(across / 3.4), int((top - y0 - 5) / 4.6)
        for j in range(rows):
            for i in range(cols):
                if rng.random() > 0.3:
                    continue
                u = (i + 0.5) / cols * across - across / 2
                y = y0 + 5 + 4.6 * (j + 0.5)
                at = (OX + x + (nx * (w / 2 + 0.04) if nx else u), y, OZ + z + (nz * (d / 2 + 0.04) if nz else u))
                size = (0.08, 2.0, 1.5) if nx else (1.5, 2.0, 0.08)
                hidden = {(1, 0): "-x", (-1, 0): "+x", (0, 1): "-z", (0, -1): "+z"}[(nx, nz)]
                s.box(rng.choice(lamps), at, size, skip=(hidden, "+y", "-y"))


def town(s):
    """What is under them and round them: the street running away from the tower's foot, its lamps and cars, blocks either side."""
    rng = random.Random(40)
    s.box("CityGround", (OX, STREET - 0.5, OZ + 70.0), (320.0, 1.0, 330.0), skip=("-y",))
    s.box("CityRoad", (OX, STREET + 0.06, OZ + 85.0), (17.0, 0.12, 170.0), skip=("-y",))
    s.box("CityRoad", (OX, STREET + 0.05, OZ + 14.0), (220.0, 0.12, 15.0), skip=("-y",))
    for k in range(20):
        s.box("DimLamp", (OX, STREET + 0.14, OZ + 25 + k * 7.2), (0.3, 0.05, 3.0), skip=("-y",))
    for k in range(13):
        for side in (-1, 1):
            z = 10.0 + k * 12.5
            s.box("CityLamp", (OX + side * 9.6, STREET + 6.0, OZ + z), (0.9, 0.5, 0.9))
            s.lathe("CitySodium", (OX + side * 9.2, STREET + 0.1, OZ + z), [(1.9, 0.0), (1.9, 0.06)], 18, caps=(False, True))
    for k in range(10):
        side = 1 if k % 2 else -1
        z = 20.0 + 14.0 * k + rng.uniform(-3, 3)
        s.box("CarGrey" if k % 3 else "CarRed", (OX + side * 4.0, STREET + 0.95, OZ + z), (3.2, 1.5, 7.0))
        s.box("BlackTrim", (OX + side * 4.0, STREET + 1.95, OZ + z), (2.8, 0.7, 3.6))
        for dx in (-1.1, 1.1):
            s.box("NeonWarm" if side > 0 else "NeonRed", (OX + side * 4.0 + dx, STREET + 1.0, OZ + z - 3.55), (0.7, 0.45, 0.12))
            s.box("NeonRed" if side > 0 else "NeonWarm", (OX + side * 4.0 + dx, STREET + 1.0, OZ + z + 3.55), (0.7, 0.45, 0.12))
    # beside the street, going away
    for side in (-1, 1):
        z = 24.0
        while z < 160.0:
            d = rng.uniform(15.0, 26.0)
            w = rng.uniform(18.0, 30.0)
            building(s, rng, side * (13.0 + w / 2), z + d / 2, w, d - 0.8, rng.uniform(-52.0, -20.0), ((-side, 0), (0, -1)))
            building(s, rng, side * (13.0 + w + 20.0), z + d / 2, 34.0, d - 0.8, rng.uniform(-44.0, -14.0), ((0, -1),))
            z += d
    building(s, rng, 0.0, 178.0, 46.0, 20.0, -26.0, ((0, -1),))
    # behind the tower and beside it, seen from the street's side
    for x, z, w, d, top in ((-48, -24, 34, 30, -14), (-84, -34, 30, 30, 2), (-122, -20, 36, 30, -10), (50, -26, 36, 30, -20), (88, -38, 34, 30, -4),
                            (126, -24, 36, 30, -16), (-66, -74, 40, 26, 10), (72, -78, 44, 26, 6)):
        building(s, rng, x, z, w, d, top, ((0, 1), (1 if x < 0 else -1, 0)))


def build(s):
    dial(s)
    tower(s)
    town(s)
