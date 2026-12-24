"""The hotel roof's things (cinema/shots/win_checkmate_coven.py; the room: maps/venues/sets/roofrain.py), in the prop set "Scenes".

- RoofParasol: a red canvas parasol of eight panels hung from an arm on a post at its side (+X), so nothing stands between two
  people under it. The canopy's middle is 0.95 toward -X of the pivot (the middle of the whole); its rim 6.6 up, a caged bulb
  under it at 6.2.
- RoofRifle: a long bolt-action rifle in dark wood and steel on its two legs, a fat scope with red-coated glass. Along Y, muzzle to -Y;
  its pivot is the middle of the whole."""

import math

import bmesh

import modelkit as mk
import propkit as pk
from common import srgb
from props import prop


def _canvas(name, rows, mat, sides=8, sub=6, sag=0.12, down=False):
    """A canopy of `sides` panels: rows of (radius at a rib, height); between two ribs the cloth hangs in a little."""
    bm = bmesh.new()
    loops = []
    for r, z in rows:
        loop = []
        for k in range(sides):
            for i in range(sub):
                u = i / sub
                a0, a1 = 2 * math.pi * k / sides, 2 * math.pi * (k + 1) / sides
                x = r * (math.cos(a0) * (1 - u) + math.cos(a1) * u)
                y = r * (math.sin(a0) * (1 - u) + math.sin(a1) * u)
                dip = 4 * u * (1 - u) * sag * r / rows[-1][0]
                loop.append(bm.verts.new((x, y, z - dip)))
        loops.append(loop)
    n = sides * sub
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            j = (i + 1) % n
            f = (a[i], b[i], b[j], a[j])
            bm.faces.new(tuple(reversed(f)) if down else f)
    obj = mk._obj_from_bm(name, bm, mat)
    mk.smooth(obj)
    return obj


@prop("RoofParasol", pivot="bottom", material="Fabric", collide=False, texture=1024, set="Scenes", exact=True)
def roof_parasol():
    red = mk.noisy("RP_Canvas", srgb(150, 20, 28), srgb(112, 12, 20), scale=8, detail=12, roughness=0.8, kind="cloth")
    inner = mk.noisy("RP_Inner", srgb(176, 40, 40), srgb(140, 24, 28), scale=8, detail=12, roughness=0.85, kind="cloth")
    cream = mk.noisy("RP_Cream", srgb(226, 212, 184), srgb(196, 178, 146), scale=8, detail=12, roughness=0.85, kind="cloth")
    wood = mk.wood("RP_Wood", srgb(120, 78, 46), srgb(74, 44, 24), scale=3, roughness=0.5)
    iron = pk.metal("RP_Iron", (22, 22, 25), (48, 48, 52), rough=0.45, metallic=0.8)
    brass = pk.metal("RP_Brass", (150, 112, 48), (206, 164, 84), rough=0.3, metallic=0.9)
    stone = mk.noisy("RP_Stone", srgb(96, 94, 92), srgb(66, 64, 64), scale=9, roughness=0.9, kind="plastic")
    glow = mk.emissive("RP_Bulb", srgb(255, 222, 168), 3.0)
    rows = [(0.16, 8.36), (0.9, 8.2), (1.9, 7.86), (2.9, 7.42), (3.8, 6.96), (4.4, 6.62)]
    parts = [_canvas("Top", rows, red), _canvas("Under", [(r, z - 0.03) for r, z in rows], inner, down=True)]
    # the valance: a cream strip round the rim, cut in tongues
    for k in range(8):
        a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
        p0, p1 = (4.4 * math.cos(a0), 4.4 * math.sin(a0)), (4.4 * math.cos(a1), 4.4 * math.sin(a1))
        long = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        tongues = 5
        pts = [(-long / 2, 0.0), (long / 2, 0.0)]
        for t in range(tongues):
            c = long / 2 - long * (t + 0.5) / tongues
            for i in range(7):
                b = math.pi * i / 6
                pts.append((c + math.cos(b) * long / tongues / 2, -0.24 - 0.2 * math.sin(b)))
        mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        yaw = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        parts.append(mk.extrude_shape(f"Valance{k}", pts, 0.03, (mid[0], mid[1], 6.56), rot=(90, 0, yaw), mat=cream if k % 2 else red))
        # a rib under the cloth, a stay to it
        at = lambda r, z, a=a0: (r * math.cos(a), r * math.sin(a), z)  # noqa: E731
        parts.append(pk.sweep(f"Rib{k}", [at(r, z - 0.08) for r, z in rows], 0.032, wood, sides=8))
        parts.append(mk.tube(f"Stay{k}", at(0.12, 6.9), at(2.3, 7.58), 0.022, mat=iron, verts=8))
    parts += [mk.cylinder("Hub", 0.13, 2.1, (0, 0, 7.8), mat=wood, verts=20), mk.cylinder("Runner", 0.2, 0.2, (0, 0, 6.9), mat=brass, verts=20),
              mk.sphere("Finial", 0.15, (0, 0, 8.86), mat=brass, segments=18, rings=12), mk.cylinder("Collar", 0.22, 0.14, (0, 0, 8.42), mat=brass, verts=20)]
    # the post at its side, the arm over it, the crank
    parts += [mk.tube("Post", (5.35, 0, 0.3), (5.35, 0, 8.2), 0.15, mat=wood, verts=20), mk.cylinder("Foot", 0.26, 0.5, (5.35, 0, 0.5), mat=iron, verts=20)]
    parts.append(pk.sweep("Arm", [(5.35, 0, 7.6), (5.3, 0, 8.6), (4.7, 0, 9.35), (3.6, 0, 9.72), (2.2, 0, 9.68), (0.9, 0, 9.3), (0.0, 0, 8.8)], 0.1, wood, sides=14))
    parts.append(mk.tube("Strut", (5.35, 0, 6.2), (3.7, 0, 9.62), 0.05, mat=iron, verts=10))
    parts += [mk.cylinder("CrankBox", 0.2, 0.3, (5.35, -0.16, 4.0), rot=(90, 0, 0), mat=iron, verts=20), mk.tube("Crank", (5.35, -0.36, 4.0), (5.62, -0.36, 3.7), 0.035, mat=iron, verts=8),
              mk.cylinder("Knob", 0.06, 0.24, (5.62, -0.5, 3.7), rot=(90, 0, 0), mat=wood, verts=12)]
    for k in range(4):
        a = math.radians(90 * k)
        c, s = math.cos(a), math.sin(a)
        parts.append(mk.box(f"Cross{k}", (1.5 if c else 0.24, 0.24 if c else 1.5, 0.12), (5.35 + 0.75 * c, 0.75 * s, 0.1), mat=iron, bevel=0.02))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(pk.rounded(f"Slab{sx}{sy}", (0.95, 0.95, 0.24), (5.35 + 0.66 * sx, 0.66 * sy, 0.2), stone, r=0.05))
    # the bulb in its cage
    parts += [mk.tube("Flex", (0, 0, 6.8), (0, 0, 6.42), 0.025, mat=iron, verts=8), mk.cylinder("Socket", 0.09, 0.16, (0, 0, 6.4), mat=iron, verts=14),
              mk.sphere("Bulb", 0.13, (0, 0, 6.22), scale=(1, 1, 1.2), mat=glow, segments=18, rings=12)]
    for k in range(6):
        a = math.pi * k / 3
        parts.append(pk.sweep(f"Cage{k}", [(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((0.08, 6.4), (0.2, 6.28), (0.2, 6.12), (0.06, 6.0))], 0.012, iron, sides=6))
    return parts, []


@prop("RoofRifle", pivot="centre", material="Metal", collide=False, texture=512, set="Scenes", exact=True)
def roof_rifle():
    black = pk.metal("RR_Black", (16, 17, 19), (42, 44, 48), rough=0.45, metallic=0.7, scale=30)
    steel = pk.metal("RR_Steel", (60, 62, 68), (110, 114, 120), rough=0.28, metallic=0.9)
    wood = mk.wood("RR_Walnut", srgb(92, 54, 32), srgb(48, 27, 16), scale=5, roughness=0.42)
    glass = pk.dark_glass("RR_Lens", tint=(90, 14, 20))
    rubber = pk.rubber("RR_Rubber")
    parts = [mk.cylinder("Barrel", 0.055, 2.5, (0, -1.75, 0.08), rot=(90, 0, 0), mat=black, verts=20, radius2=0.042),
             mk.cylinder("Brake", 0.075, 0.3, (0, -3.1, 0.08), rot=(90, 0, 0), mat=steel, verts=18, bevel=0.015),
             pk.rounded("Receiver", (0.17, 0.95, 0.2), (0, 0.0, 0.08), black, r=0.05),
             pk.rounded("Forend", (0.2, 1.5, 0.18), (0, -0.95, -0.04), wood, r=0.07), pk.rounded("Middle", (0.19, 0.9, 0.2), (0, 0.05, -0.06), wood, r=0.06),
             mk.box("Magazine", (0.12, 0.34, 0.26), (0, -0.16, -0.22), mat=black, bevel=0.02)]
    # the stock: the wrist, the comb, the butt
    parts.append(mk.extrude_shape("Stock", [(0.4, 0.03), (0.62, -0.02), (0.86, 0.02), (1.72, 0.06), (1.74, -0.46), (1.3, -0.34), (0.9, -0.26), (0.72, -0.36), (0.56, -0.34), (0.52, -0.16), (0.36, -0.16)],
                                  0.16, rot=(90, 0, 90), mat=wood, bevel=0.035))
    parts.append(pk.rounded("Butt", (0.17, 0.07, 0.54), (0, 1.77, -0.2), rubber, r=0.02))
    parts.append(mk.torus("Guard", 0.1, 0.016, (0, 0.34, -0.2), rot=(0, 90, 0), mat=black, major_segments=18, minor_segments=6))
    # the bolt
    parts += [mk.tube("Bolt", (0.08, 0.36, 0.1), (0.27, 0.42, 0.0), 0.026, mat=steel, verts=10), mk.sphere("BoltKnob", 0.05, (0.29, 0.43, -0.01), mat=steel, segments=14, rings=10)]
    # the scope on its rings
    parts += [mk.cylinder("Scope", 0.075, 1.0, (0, -0.02, 0.36), rot=(90, 0, 0), mat=black, verts=22), mk.cylinder("Bell", 0.125, 0.36, (0, -0.66, 0.36), rot=(90, 0, 0), mat=black, verts=24, radius2=0.09),
              mk.cylinder("Ocular", 0.1, 0.26, (0, 0.58, 0.36), rot=(90, 0, 0), mat=black, verts=22), mk.cylinder("Lens", 0.105, 0.012, (0, -0.845, 0.36), rot=(90, 0, 0), mat=glass, verts=22),
              mk.cylinder("LensB", 0.085, 0.012, (0, 0.712, 0.36), rot=(90, 0, 0), mat=glass, verts=22), mk.cylinder("Turret", 0.055, 0.14, (0, 0.0, 0.46), mat=steel, verts=16),
              mk.cylinder("TurretS", 0.05, 0.12, (0.1, 0.0, 0.36), rot=(0, 90, 0), mat=steel, verts=16)]
    for y in (-0.32, 0.28):
        parts.append(mk.box(f"Mount{y}", (0.1, 0.1, 0.2), (0, y, 0.24), mat=black, bevel=0.012))
    # the red light it aims by, under the barrel
    parts += [pk.rounded("Laser", (0.12, 0.34, 0.12), (0.0, -1.95, -0.06), black, r=0.02), mk.cylinder("LaserEye", 0.035, 0.012, (0, -2.125, -0.06), rot=(90, 0, 0), mat=glass, verts=14)]
    # two legs, spread
    for s in (-1, 1):
        parts += [mk.tube(f"Leg{s}", (0.05 * s, -1.6, -0.1), (0.36 * s, -1.72, -0.86), 0.028, mat=steel, verts=10), mk.sphere(f"Toe{s}", 0.045, (0.365 * s, -1.72, -0.88), mat=rubber, segments=12, rings=8)]
    parts.append(mk.box("Yoke", (0.16, 0.12, 0.08), (0, -1.6, -0.12), mat=black, bevel=0.015))
    return parts, []
