"""The chess game of the win "Checkmate" (cinema/shots/win_checkmate.py, the room: maps/venues/sets/hall.py), in the prop set
"Scenes" (made 2026-12-23: the set "Meeting" is full at 20 MB).

- DuelPawnW, DuelRookW, DuelKnightW, DuelBishopW, DuelQueenW, DuelKingW and the same with B: chessmen in ivory and in black stone, a
  brass band at the collar, red felt under the foot. One model at two sizes: about 5.4 times for the giants, 0.36 for the ones on
  the table, so they are turned finely. They stand on their foot, the knight looks to -Y.
- DuelTable: a square walnut table on a turned pillar, the board let into its top (8 squares of 0.4, its middle the table's).
- DuelLamp: a green shade on a long cord; its pivot is the middle of the whole, the shade's mouth 8.6 under it.
"""

import math

import bmesh

import modelkit as mk
import propkit as pk
from common import srgb
from props import prop
from props_mapown import turned

SEG = 40
FOOT = [(0.0, 0.0), (0.5, 0.0), (0.52, 0.03), (0.52, 0.1), (0.49, 0.14), (0.45, 0.16), (0.45, 0.2), (0.43, 0.27), (0.36, 0.34), (0.32, 0.37), (0.32, 0.41)]


def _stuff(white):
    if white:
        body = mk.noisy("Du_Ivory", srgb(222, 210, 184), srgb(190, 174, 142), scale=5, detail=10, roughness=0.32, kind="plastic")
    else:
        body = mk.noisy("Du_Stone", srgb(22, 20, 25), srgb(44, 39, 46), scale=5, detail=10, roughness=0.24, kind="plastic")
    return body, pk.metal("Du_Brass", (150, 112, 48), (206, 164, 84), rough=0.3, metallic=0.9), mk.flat("Du_Felt", srgb(120, 18, 26), 0.95)


def _turned(name, upper, body, brass, felt, band):
    """A piece turned on a lathe: the foot they all have, what stands on it, a brass band at (radius, height)."""
    return [mk.lathe(name, FOOT + upper, mat=body, segments=SEG), mk.cylinder("Felt", 0.49, 0.012, (0, 0, 0.004), mat=felt, verts=SEG),
            mk.torus("Band0", 0.452, 0.018, (0, 0, 0.18), mat=brass, major_segments=SEG, minor_segments=8),
            mk.torus("Band1", band[0], 0.02, (0, 0, band[1]), mat=brass, major_segments=SEG, minor_segments=8)]


def _pawn(m):
    return _turned("Pawn", [(0.2, 0.5), (0.155, 0.68), (0.14, 0.86), (0.15, 0.93), (0.27, 0.97), (0.28, 1.0), (0.26, 1.03), (0.14, 1.06), (0.15, 1.08), (0.225, 1.14),
                            (0.262, 1.23), (0.268, 1.3), (0.25, 1.39), (0.19, 1.48), (0.1, 1.535), (0.0, 1.55)], *m, (0.152, 0.915))


def _rook(m):
    parts = _turned("Rook", [(0.28, 0.5), (0.25, 0.7), (0.24, 0.95), (0.255, 1.06), (0.34, 1.12), (0.35, 1.16), (0.33, 1.2), (0.33, 1.42), (0.2, 1.42), (0.2, 1.3), (0.0, 1.3)],
                    *m, (0.256, 1.05))
    for k in range(6):  # (the battlements: blocks of a ring)
        a0, a1 = math.radians(60 * k + 10), math.radians(60 * k + 50)
        pts = [(math.cos(a0 + (a1 - a0) * i / 5) * 0.345, math.sin(a0 + (a1 - a0) * i / 5) * 0.345) for i in range(6)]
        pts += [(math.cos(a1 + (a0 - a1) * i / 5) * 0.215, math.sin(a1 + (a0 - a1) * i / 5) * 0.215) for i in range(6)]
        parts.append(mk.extrude_shape(f"Merlon{k}", pts, 0.2, (0, 0, 1.49), mat=m[0], bevel=0.012))
    return parts


def _bishop(m):
    parts = _turned("Bishop", [(0.2, 0.52), (0.15, 0.8), (0.13, 1.08), (0.145, 1.16), (0.26, 1.2), (0.27, 1.23), (0.25, 1.26), (0.14, 1.3), (0.15, 1.33), (0.22, 1.42),
                               (0.245, 1.53), (0.235, 1.65), (0.18, 1.8), (0.1, 1.92), (0.05, 1.96), (0.0, 1.97)], *m, (0.147, 1.15))
    parts.append(mk.sphere("Tip", 0.065, (0, 0, 2.02), mat=m[1], segments=16, rings=10))
    parts.append(mk.box("Cut", (0.03, 0.34, 0.03), (0.115, 0, 1.78), rot=(0, 52, 0), mat=m[1]))
    return parts


def _queen(m):
    parts = _turned("Queen", [(0.22, 0.54), (0.165, 0.86), (0.14, 1.2), (0.15, 1.32), (0.27, 1.37), (0.285, 1.41), (0.26, 1.45), (0.16, 1.49), (0.17, 1.53), (0.2, 1.68),
                              (0.27, 1.9), (0.32, 1.99), (0.3, 2.0), (0.24, 1.94), (0.0, 1.98)], *m, (0.152, 1.3))
    for k in range(9):
        a = 2 * math.pi * k / 9
        parts.append(mk.sphere(f"Point{k}", 0.055, (0.295 * math.cos(a), 0.295 * math.sin(a), 2.02), mat=m[0], segments=12, rings=8))
    parts.append(mk.lathe("Dome", [(0.0, 0.0), (0.2, 0.0), (0.16, 0.08), (0.06, 0.13), (0.0, 0.14)], (0, 0, 1.96), mat=m[0], segments=24))
    parts.append(mk.sphere("Top", 0.075, (0, 0, 2.15), mat=m[1], segments=16, rings=10))
    return parts


def _king(m):
    parts = _turned("King", [(0.23, 0.56), (0.18, 0.9), (0.155, 1.26), (0.165, 1.4), (0.285, 1.45), (0.3, 1.49), (0.275, 1.53), (0.17, 1.57), (0.18, 1.62), (0.22, 1.82),
                             (0.28, 2.02), (0.29, 2.05), (0.24, 2.1), (0.1, 2.17), (0.0, 2.18)], *m, (0.167, 1.38))
    parts += [mk.sphere("Orb", 0.07, (0, 0, 2.21), mat=m[1], segments=16, rings=10), pk.rounded("CrossV", (0.085, 0.075, 0.36), (0, 0, 2.42), m[1], r=0.015),
              pk.rounded("CrossH", (0.28, 0.06, 0.085), (0, 0, 2.45), m[1], r=0.015)]
    return parts


def _loft(name, rings, mat):
    """A skin over ovals: each (y, z, half length, half width, tilt in degrees about X), closed at both ends."""
    bm = bmesh.new()
    n = 20
    loops = []
    for y, z, long, wide, tilt in rings:
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        loop = []
        for i in range(n):
            a = 2 * math.pi * i / n
            q = math.cos(a) * long
            loop.append(bm.verts.new((math.sin(a) * wide, y + q * c, z + q * s)))
        loops.append(loop)
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = mk._obj_from_bm(name, bm, mat)
    mk.smooth(obj)
    return obj


def _knight(m):
    body, brass, felt = m
    parts = _turned("Knight", [(0.34, 0.44), (0.3, 0.47), (0.0, 0.47)], body, brass, felt, (0.335, 0.4))
    # the neck: up from the foot, leaning back, over to the brow
    parts.append(_loft("Neck", [(0.0, 0.44, 0.33, 0.27, 0), (0.02, 0.56, 0.32, 0.235, 0), (0.06, 0.72, 0.31, 0.2, 4), (0.09, 0.92, 0.305, 0.18, 8), (0.1, 1.1, 0.3, 0.17, 14),
                                (0.07, 1.28, 0.28, 0.165, 28), (0.0, 1.42, 0.24, 0.16, 48), (-0.06, 1.5, 0.17, 0.13, 62)], body))
    # the head: from the poll down to the muzzle
    parts.append(_loft("Head", [(0.07, 1.5, 0.09, 0.09, 140), (0.02, 1.48, 0.16, 0.14, 135), (-0.1, 1.44, 0.2, 0.165, 125), (-0.22, 1.36, 0.19, 0.155, 122), (-0.33, 1.27, 0.155, 0.13, 122),
                                (-0.43, 1.19, 0.13, 0.112, 122), (-0.51, 1.125, 0.13, 0.112, 120), (-0.565, 1.08, 0.115, 0.098, 118), (-0.6, 1.05, 0.075, 0.066, 118), (-0.612, 1.04, 0.03, 0.03, 118)], body))
    for s in (-1, 1):
        parts.append(mk.cylinder(f"Ear{s}", 0.058, 0.26, (0.075 * s, 0.0, 1.69), rot=(-10, 7 * s, 0), mat=body, verts=16, radius2=0.01))
        parts[-1].scale = (0.75, 1.15, 1)
        parts.append(mk.sphere(f"Eye{s}", 0.027, (0.15 * s, -0.2, 1.43), scale=(0.7, 1, 1), mat=brass, segments=14, rings=10))
        parts.append(mk.tube(f"Brow{s}", (0.13 * s, -0.12, 1.5), (0.135 * s, -0.27, 1.45), 0.026, 0.018, mat=body, verts=10))
        parts.append(mk.sphere(f"Cheek{s}", 0.1, (0.085 * s, -0.07, 1.34), scale=(0.7, 1, 1), mat=body, segments=16, rings=12))
        parts.append(pk.sweep(f"Cheekstrap{s}", [(0.174 * s, -0.09, 1.445), (0.163 * s, -0.24, 1.345), (0.127 * s, -0.4, 1.213)], 0.013, brass, sides=8))
    # the bridle: a band round the brow, one round the nose
    for k, (y, z, long, wide, tilt) in enumerate(((-0.09, 1.445, 0.212, 0.172, 125), (-0.4, 1.213, 0.146, 0.124, 122))):
        c, q = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        ring = [(math.sin(2 * math.pi * i / 32) * wide, y + math.cos(2 * math.pi * i / 32) * long * c, z + math.cos(2 * math.pi * i / 32) * long * q) for i in range(33)]
        parts.append(pk.sweep(f"Band{k}n", ring, 0.013, brass, sides=8))
    # the mane: a crest down the back of the neck, cut in locks
    back = [(-0.03, 1.66), (0.1, 1.63), (0.22, 1.53), (0.32, 1.4), (0.385, 1.2), (0.392, 0.98), (0.372, 0.76), (0.34, 0.58)]
    outer, inner = [], []
    for i in range(7 * 8 + 1):
        u = i / 8
        n = min(6, int(u))
        f = u - n
        (y0, z0), (y1, z1) = back[n], back[n + 1]
        y, z = y0 + (y1 - y0) * f, z0 + (z1 - z0) * f
        d = math.hypot(y1 - y0, z1 - z0)
        ny, nz = (z0 - z1) / d, (y1 - y0) / d
        out = (0.055 + 0.075 * math.sin(math.pi * f) ** 0.7) * min(1.0, 0.5 + u, 0.45 + (7 - u) * 0.5)
        outer.append((y + ny * out, z + nz * out))
        inner.append((y - ny * 0.1, z - nz * 0.1))
    parts.append(mk.extrude_shape("Mane", outer + inner[::-8], 0.11, rot=(90, 0, 90), mat=body, bevel=0.022))
    return parts


for _name, _make in (("Pawn", _pawn), ("Rook", _rook), ("Knight", _knight), ("Bishop", _bishop), ("Queen", _queen), ("King", _king)):
    for _white in (True, False):
        prop(f"Duel{_name}{'W' if _white else 'B'}", pivot="bottom", material="SmoothPlastic", collide=False, texture=512, set="Scenes", exact=True)(
            lambda f=_make, w=_white: (f(_stuff(w)), []))


@prop("DuelTable", pivot="bottom", material="WoodPlanks", collide=False, texture=1024, set="Scenes", exact=True)
def duel_table():
    wood = mk.wood("Du_Walnut", srgb(96, 56, 32), srgb(52, 28, 15), scale=3, roughness=0.36)
    brass = pk.metal("Du_Brass", (150, 112, 48), (206, 164, 84), rough=0.3, metallic=0.9)
    light = mk.wood("Du_Maple", srgb(226, 200, 152), srgb(196, 164, 112), scale=4, roughness=0.34)
    dark = mk.wood("Du_Ebony", srgb(62, 38, 26), srgb(32, 19, 13), scale=4, roughness=0.34)
    parts = [pk.rounded("Top", (4.4, 3.8, 0.2), (0, 0, 2.6), wood, r=0.07), pk.rounded("Under", (3.9, 3.3, 0.16), (0, 0, 2.42), wood, r=0.05)]
    for i in range(8):
        for j in range(8):
            parts.append(mk.box(f"Sq{i}{j}", (0.4, 0.4, 0.012), ((i - 3.5) * 0.4, (j - 3.5) * 0.4, 2.701), mat=dark if (i + j) % 2 == 0 else light))
    for s in (-1, 1):
        parts += [mk.box(f"LineX{s}", (3.32, 0.04, 0.016), (0, 1.64 * s, 2.702), mat=brass), mk.box(f"LineY{s}", (0.04, 3.32, 0.016), (1.64 * s, 0, 2.702), mat=brass)]
    pillar = [(0.0, 0.0), (0.42, 0.0), (0.44, 0.08), (0.3, 0.2), (0.22, 0.42), (0.3, 0.74), (0.34, 0.96), (0.24, 1.2), (0.17, 1.4), (0.2, 1.62), (0.36, 1.72), (0.4, 1.8), (0.0, 1.8)]
    pillar = [(r, z / 1.8) for r, z in pillar]
    parts.append(turned("Pillar", pillar, (0, 0, 0.54), (0, 0, 2.36), wood, segments=32))
    parts.append(mk.torus("Ring", 0.3, 0.035, (0, 0, 1.28), mat=brass, major_segments=32, minor_segments=8))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        at = lambda r, z: (math.cos(a) * r, math.sin(a) * r, z)  # noqa: E731,B023
        parts.append(pk.sweep(f"Leg{k}", [at(0.2, 0.86), at(0.6, 0.8), at(1.0, 0.52), at(1.34, 0.22), at(1.62, 0.15)], 0.13, wood, sides=12))
        parts.append(mk.sphere(f"Toe{k}", 0.17, at(1.64, 0.15), mat=brass, segments=18, rings=12))
    return parts, []


@prop("DuelLamp", pivot="centre", material="Metal", collide=False, texture=512, set="Scenes", exact=True)
def duel_lamp():
    green = pk.paint("Du_Green", (22, 84, 56), rough=0.28, wear=4)
    white = mk.flat("Du_Enamel", srgb(240, 232, 208), 0.35)
    brass = pk.metal("Du_Brass", (150, 112, 48), (206, 164, 84), rough=0.3, metallic=0.9)
    cord = mk.flat("Du_Cord", srgb(18, 16, 16), 0.8)
    parts = [mk.lathe("Shade", [(1.15, 0.0), (1.13, 0.06), (0.86, 0.34), (0.48, 0.58), (0.24, 0.68), (0.2, 0.74)], mat=green, segments=48, caps=False),
             mk.lathe("Inner", [(1.13, 0.012), (0.84, 0.31), (0.46, 0.55), (0.0, 0.6)], mat=white, segments=48, caps=False),
             mk.torus("Rim", 1.14, 0.03, (0, 0, 0.01), mat=brass, major_segments=48, minor_segments=8),
             mk.lathe("Cap", [(0.0, 0.0), (0.22, 0.0), (0.22, 0.08), (0.13, 0.16), (0.13, 0.34), (0.06, 0.42), (0.0, 0.42)], (0, 0, 0.72), mat=brass, segments=28),
             mk.sphere("Bulb", 0.17, (0, 0, 0.3), mat=white, segments=20, rings=14),
             mk.tube("Cord", (0, 0, 1.1), (0, 0, 17.2), 0.035, mat=cord, verts=8)]
    # (the shade's inside is drawn from below: its faces turned in)
    bm = bmesh.new()
    bm.from_mesh(parts[1].data)
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(parts[1].data)
    bm.free()
    return parts, []
