"""The boiler room under the Bureau (the win "The Final Page" told for the Bureau: cinema/shots/win_final_bureau.py, the room:
maps/venues/sets/boiler.py), in the set "Meeting" with the other props of rooms nobody walks in.

- FurnaceDoor: the firebox's cast iron door: ribs, a barred window, a coiled handle. Its outer face to +Y, its hinges on
  its +X side (in the game, at yaw 0, it shuts a mouth that faces +z, hinged on the -x side; the shot swings it about them).
- FurnaceCoals: the bed of coals, a slab of lumps with gaps for the glow under it. Its pivot is under its middle.
- CoalHeap: a heap of coal for the bin.
- BoilerShovel: a stoker's shovel; it stands on its blade.
- BurntScrap: what is left of a page: a strip of paper with charred, eaten edges. Its face to -Y, its pivot in its middle."""

import math
import random

import modelkit as mk
import propkit as pk
from common import srgb
from props import prop


def lump(name, r, at, mat, rng):
    obj = mk.sphere(name, r, at, scale=(rng.uniform(0.75, 1.25), rng.uniform(0.75, 1.25), rng.uniform(0.6, 0.95)), mat=mat, segments=7, rings=5)
    for v in obj.data.vertices:
        v.co *= rng.uniform(0.8, 1.16)
    obj.rotation_euler = tuple(rng.uniform(0, 6.28) for _ in range(3))
    return obj


@prop("FurnaceDoor", pivot="bottom", material="Metal", collide=False, texture=1024, set="Meeting", exact=True)
def furnace_door():
    iron = pk.metal("Fd_Iron", (30, 30, 34), (62, 60, 62), rough=0.55, metallic=0.75)
    worn = pk.metal("Fd_Worn", (92, 84, 78), (138, 126, 114), rough=0.4, metallic=0.9)
    soot = mk.flat("Fd_Soot", srgb(12, 11, 11), 0.95)
    w, h = 3.5, 3.0
    x = -w / 2 - 0.1
    parts = []
    # (the leaf round its barred window)
    for cx, cz, sx, sz in ((x, 0.72, w, 1.44), (x, 2.76, w, 0.48), (x - 1.25, 1.98, 1.0, 1.08), (x + 1.25, 1.98, 1.0, 1.08)):
        parts.append(mk.box(f"Leaf{cx}{cz}", (sx, 0.26, sz), (cx, 0, cz), mat=iron, bevel=0.02))
    for cx, cz, sx, sz in ((x, 0.12, w, 0.24), (x, h - 0.12, w, 0.24), (x - w / 2 + 0.12, h / 2, 0.24, h), (x + w / 2 - 0.12, h / 2, 0.24, h)):
        parts.append(pk.rounded(f"Edge{cx}{cz}", (sx, 0.16, sz), (cx, 0.18, cz), iron, r=0.05))
    for k in range(5):
        parts.append(mk.tube(f"Bar{k}", (x - 0.6 + 0.3 * k, 0.02, 1.42), (x - 0.6 + 0.3 * k, 0.02, 2.54), 0.065, mat=worn, verts=12))
    for cz in (1.4, 2.56):
        parts.append(pk.rounded(f"Sill{cz}", (1.84, 0.22, 0.16), (x, 0.14, cz), iron, r=0.04))
    for a in (-1, 1):  # (its two ribs, crossed under the window)
        rib = pk.rounded(f"Rib{a}", (2.7, 0.12, 0.16), (x, 0.17, 0.82), iron, r=0.04)
        rib.rotation_euler = (0, math.radians(20 * a), 0)
        parts.append(rib)
    for cz in (0.4, 2.6):  # the hinges
        parts.append(pk.rounded(f"Strap{cz}", (1.7, 0.1, 0.3), (-0.75, 0.2, cz), worn, r=0.04))
        parts.append(mk.cylinder(f"Knuckle{cz}", 0.15, 0.5, (0, 0.06, cz), mat=worn, verts=18, bevel=0.015))
        for dx in (0.4, 0.85, 1.3):
            parts.append(mk.sphere(f"Rivet{cz}{dx}", 0.075, (-dx, 0.25, cz), mat=iron, segments=12, rings=8))
    for k in range(9):
        for cz in (0.12, h - 0.12):
            parts.append(mk.sphere(f"Stud{k}{cz}", 0.06, (x - 1.44 + 0.36 * k, 0.26, cz), mat=worn, segments=10, rings=6))
    # the latch: a bar with a coiled grip that stays cool
    lx = x - w / 2 + 0.42
    parts.append(pk.rounded("Latch", (1.0, 0.12, 0.2), (lx - 0.12, 0.3, 1.98), worn, r=0.04))
    parts.append(mk.cylinder("Boss", 0.17, 0.3, (lx + 0.2, 0.3, 1.98), rot=(90, 0, 0), mat=iron, verts=20, bevel=0.02))
    parts.append(mk.tube("Stem", (lx + 0.2, 0.42, 1.98), (lx + 0.2, 0.86, 1.98), 0.07, mat=worn, verts=12))
    parts.append(mk.tube("Grip", (lx + 0.2, 0.82, 1.5), (lx + 0.2, 0.82, 2.46), 0.06, mat=iron, verts=12))
    parts.append(pk.coil("Coil", (lx + 0.2, 0.82, 1.56), (lx + 0.2, 0.82, 2.4), 9, 0.12, 0.032, worn))
    parts.append(mk.box("Back", (w - 0.5, 0.06, 1.0), (x, -0.15, 0.75), mat=soot, bevel=0.01))
    return parts, []


@prop("FurnaceCoals", pivot="bottom", material="Slate", collide=False, texture=1024, set="Meeting", exact=True)
def furnace_coals():
    rng = random.Random(9)
    coal = mk.noisy("Fc_Coal", srgb(16, 14, 14), srgb(46, 40, 38), scale=9, roughness=0.8)
    hot = mk.noisy("Fc_Hot", srgb(120, 22, 6), srgb(255, 132, 30), scale=7, roughness=0.7)
    ash = mk.noisy("Fc_Ash", srgb(120, 112, 106), srgb(70, 62, 58), scale=8, roughness=0.95)
    parts = []
    k = 0
    for gx in range(9):
        for gy in range(11):
            x = -1.8 + gx * 0.45 + rng.uniform(-0.12, 0.12)
            y = -2.3 + gy * 0.46 + rng.uniform(-0.12, 0.12)
            swell = 0.34 * math.exp(-((x / 1.5) ** 2 + ((y - 0.3) / 1.9) ** 2))
            parts.append(lump(f"Coal{k}", rng.uniform(0.2, 0.31), (x, y, 0.16 + swell + rng.uniform(-0.04, 0.08)), rng.choices((coal, hot, ash), (5, 3, 1))[0], rng))
            k += 1
    return parts, []


@prop("CoalHeap", pivot="bottom", material="Slate", collide=False, texture=512, set="Meeting", exact=True)
def coal_heap():
    rng = random.Random(4)
    coal = mk.noisy("Ch_Coal", srgb(14, 14, 17), srgb(44, 44, 52), scale=8, roughness=0.42)
    parts = [mk.lathe("Core", [(0.0, 0.0), (1.9, 0.0), (1.5, 0.55), (0.8, 1.2), (0.0, 1.5)], mat=coal, segments=14)]
    for k in range(150):
        u = rng.random() ** 0.6
        a = rng.uniform(0, 6.283)
        r = 1.95 * u
        parts.append(lump(f"Lump{k}", rng.uniform(0.16, 0.34), (r * math.cos(a), 1.15 * r * math.sin(a), 1.62 * (1 - u) ** 0.8 + 0.08), coal, rng))
    return parts, []


@prop("BoilerShovel", pivot="bottom", material="Metal", collide=False, texture=512, set="Meeting", exact=True)
def boiler_shovel():
    steel = pk.metal("Bs_Steel", (70, 70, 76), (128, 126, 126), rough=0.45, metallic=0.85)
    ash = mk.wood("Bs_Ash", srgb(168, 124, 78), srgb(112, 74, 42), scale=5, roughness=0.6)
    grid = []
    for j in range(7):
        v = j / 6
        row = []
        for i in range(7):
            u = i / 3 - 1
            row.append((0.56 * u * (0.9 + 0.1 * v), 0.12 * abs(u) ** 2.2 + 0.1 * v ** 3, 0.02 + 1.3 * v))
        grid.append(row)
    parts = [mk.sheet("Blade", grid, steel, apart=0.03)]
    parts[0].modifiers.new("Solid", "SOLIDIFY").thickness = 0.03
    parts += [mk.tube("Socket", (0, 0.1, 1.25), (0, 0.02, 2.0), 0.1, 0.085, mat=steel, verts=14),
              mk.tube("Shaft", (0, 0.03, 1.8), (0, 0.0, 4.5), 0.075, mat=ash, verts=14),
              mk.tube("ForkL", (0, 0, 4.45), (-0.24, 0, 4.86), 0.05, mat=steel, verts=10),
              mk.tube("ForkR", (0, 0, 4.45), (0.24, 0, 4.86), 0.05, mat=steel, verts=10),
              mk.tube("Grip", (-0.3, 0, 4.88), (0.3, 0, 4.88), 0.07, mat=ash, verts=14)]
    return parts, []


@prop("BurntScrap", pivot="centre", material="SmoothPlastic", collide=False, texture=512, set="Meeting", exact=True)
def burnt_scrap():
    rng = random.Random(21)
    paper = mk.noisy("Sc_Paper", srgb(226, 206, 164), srgb(206, 178, 128), scale=5, roughness=0.95)
    brown = mk.noisy("Sc_Brown", srgb(122, 74, 34), srgb(84, 46, 20), scale=9, roughness=0.95)
    char = mk.flat("Sc_Char", srgb(16, 13, 12), 0.98)
    edge = []
    n = 44
    for k in range(n):
        a = 2 * math.pi * k / n
        c, q = math.cos(a), math.sin(a)
        e = 0.42
        x, y = math.copysign(abs(c) ** e, c) * 0.78, math.copysign(abs(q) ** e, q) * 0.3
        j = rng.uniform(-0.035, 0.03) - (0.05 if k % 7 == 3 else 0.0)
        edge.append((x + c * j, y + q * j))
    parts = []
    for name, grow, y, mat, d in (("Char", 1.0, 0.0, char, 0.014), ("Brown", 0.94, -0.003, brown, 0.016), ("Paper", 0.88, -0.006, paper, 0.018)):
        parts.append(mk.extrude_shape(name, [(px * grow, pz * grow) for px, pz in edge], d, (0, y, 0), (90, 0, 0), mat=mat))
    return parts, []
