"""The props of the table for two (the death "A broken heart": cinema/shots/death_broken.py and its room,
maps/venues/sets/bistro.py), in the set "Meeting" with the other furniture of rooms nobody walks in.

- The two halves of a china heart, broken along one line (heartshape.py): they fit.
- What a waiter brings: a silver dome, a plate.
- The table: its cloth, a wine glass and the wine in it (two props, so the wine can run out), a candle in a brass stick.
- Another table, closed for the night: two chairs upside down on it.

The glass bakes solid: the scene that uses it makes it glass (SceneDeaths/Heart.luau)."""

import math

import bmesh
import bpy

import heartshape
import modelkit as mk
import propkit as pk
from common import srgb
from mathutils import Matrix
from props import prop


def _half(prefix, side):
    glaze = mk.noisy(prefix + "_Glaze", srgb(150, 10, 24), srgb(196, 24, 40), scale=5, roughness=0.16)
    raw = mk.noisy(prefix + "_Raw", srgb(226, 206, 190), srgb(246, 232, 218), scale=14, roughness=0.85)
    # The whole heart, a pillow (the outline smaller and higher toward the middle, front and back), then cut along the break.
    right, line = heartshape.half(1)
    ring = right + [(-x, y) for x, y in right[-2:0:-1]]
    layers = [(0.22, 0.2), (0.5, 0.185), (0.75, 0.155), (0.9, 0.11), (0.975, 0.055), (1.0, 0.0)]
    levels = layers + [(s, -z) for s, z in reversed(layers[:-1])]
    bm = bmesh.new()
    cy = 0.05
    loops = [[bm.verts.new((x * s, -z, cy + (y - cy) * s)) for x, y in ring] for s, z in levels]
    n = len(ring)
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(loops[0])
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = mk._obj_from_bm("Half", bm, glaze)
    obj.data.materials.append(raw)
    far = side * 2.0
    edge = [(line[0][0], 2.0)] + line + [(line[-1][0], -2.0), (far, -2.0), (far, 2.0)]
    cutter = mk.extrude_shape("Cut", edge, 1.0, rot=(90, 0, 0), mat=glaze)
    cutter.data.materials.append(raw)
    for face in cutter.data.polygons:
        face.material_index = 1
    cut = obj.modifiers.new("Break", "BOOLEAN")
    cut.operation, cut.solver, cut.object = "INTERSECT", "EXACT", cutter
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    obj.modifiers.clear()
    obj.data = mesh
    bpy.data.objects.remove(cutter)
    for face in mesh.polygons:
        face.use_smooth = face.material_index == 0
    return [obj], []


@prop("HeartHalfRight", pivot="centre", material="SmoothPlastic", collide=False, texture=256, exact=True, set="Meeting")
def heart_half_right():
    """The right half of a red china heart, its glaze gone along the break."""
    return _half("HrtR", 1)


@prop("HeartHalfLeft", pivot="centre", material="SmoothPlastic", collide=False, texture=256, exact=True, set="Meeting")
def heart_half_left():
    """The left half of the same heart."""
    return _half("HrtL", -1)


@prop("SilverDome", pivot="bottom", material="Metal", collide=False, texture=256, set="Meeting")
def silver_dome():
    """A waiter's dome: polished, a rolled rim, a beaded band, the knob on its little neck."""
    silver = pk.metal("Dome_Silver", (200, 202, 206), (212, 214, 218), rough=0.12, metallic=1.0, scale=3)
    dark = pk.metal("Dome_Shade", (108, 110, 116), (120, 122, 128), rough=0.3, metallic=1.0, scale=3)
    r, h = 1.02, 0.92
    outside = [(r + 0.05, 0.0), (r + 0.06, 0.035), (r + 0.01, 0.06)]
    outside += [(r * math.cos(a) ** 0.85, 0.06 + h * math.sin(a)) for a in [math.radians(d) for d in range(4, 88, 7)]]
    inside = [(p[0] * 0.965 if k > 2 else r - 0.02, max(0.0, p[1] - 0.02)) for k, p in enumerate(outside)]
    parts = [mk.lathe("Dome", outside + [(0.0, 0.06 + h)], mat=silver, segments=48, caps=False),
             mk.lathe("Inside", list(reversed(inside + [(0.0, 0.04 + h)])), mat=dark, segments=32, caps=False),
             mk.torus("Band", r * 0.985, 0.018, (0, 0, 0.17), mat=silver, major_segments=48, minor_segments=6),
             mk.lathe("Knob", [(0.13, 0.0), (0.06, 0.035), (0.045, 0.09), (0.1, 0.13), (0.125, 0.19), (0.09, 0.25), (0.0, 0.27)],
                      (0, 0, 0.05 + h), mat=silver, segments=20)]
    # (the inside faces in)
    bm = bmesh.new()
    bm.from_mesh(parts[1].data)
    bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.dot(f.calc_center_median()) > 0])
    bm.to_mesh(parts[1].data)
    bm.free()
    return parts, []


@prop("DinnerPlate", pivot="bottom", material="SmoothPlastic", collide=False, texture=256, set="Meeting")
def dinner_plate():
    """A white plate with a thin gold line round its rim."""
    china = mk.noisy("Plt_China", srgb(228, 226, 220), srgb(244, 243, 238), scale=6, roughness=0.18)
    gold = mk.flat("Plt_Gold", srgb(178, 134, 62), 0.3, metallic=1.0)
    return [mk.lathe("Plate", [(0.55, 0.0), (0.58, 0.03), (0.92, 0.1), (0.98, 0.125), (0.96, 0.14), (0.66, 0.075), (0.6, 0.05), (0.0, 0.05)],
                     mat=china, segments=48),
            mk.torus("Line", 0.9, 0.008, (0, 0, 0.128), mat=gold, major_segments=48, minor_segments=4)], []


BOWL = [(0.05, 0.62), (0.2, 0.68), (0.31, 0.82), (0.35, 1.0), (0.335, 1.2), (0.285, 1.42)]


@prop("WineGlass", pivot="bottom", material="Glass", collide=False, texture=256, set="Meeting")
def wine_glass():
    """A wine glass: its foot, the stem, the bowl."""
    glass = mk.flat("Wgl_Glass", srgb(206, 216, 222), 0.05)
    outside = [(0.32, 0.0), (0.32, 0.02), (0.1, 0.06), (0.035, 0.14), (0.028, 0.5)] + BOWL
    inside = [(r - 0.02, z) for r, z in reversed(BOWL[1:])] + [(0.0, 0.68)]
    return [mk.lathe("Glass", outside + inside, mat=glass, segments=28, caps=True)], []


@prop("WineFill", pivot="bottom", material="SmoothPlastic", collide=False, texture=256, set="Meeting")
def wine_fill():
    """The wine in it. (It stands on its own foot, 0.69 up in the glass.)"""
    wine = mk.noisy("Wfl_Wine", srgb(66, 4, 14), srgb(98, 8, 22), scale=3, roughness=0.08)
    k = [(r - 0.026, z - 0.69) for r, z in BOWL[1:4]]
    return [mk.lathe("Wine", [(0.0, 0.0), (0.12, 0.005)] + k + [(k[-1][0] - 0.004, k[-1][1] + 0.012), (0.0, k[-1][1] + 0.012)], mat=wine,
                     segments=28, caps=False)], []


@prop("DinnerCandle", pivot="bottom", material="Metal", collide=False, texture=256, set="Meeting")
def dinner_candle():
    """A dinner candle burnt down by half in a brass stick, wax run down one side. Its wick's top is 1.42 up."""
    metal = pk.metal("Dcl_Brass", (134, 102, 50), (196, 158, 88), rough=0.28, metallic=1.0, scale=20)
    wax = mk.noisy("Dcl_Wax", srgb(222, 212, 188), srgb(242, 234, 214), scale=8, roughness=0.5)
    wick = mk.flat("Dcl_Wick", srgb(26, 22, 20), 0.9)
    parts = [mk.lathe("Stick", [(0.0, 0.0), (0.34, 0.0), (0.35, 0.03), (0.3, 0.07), (0.12, 0.1), (0.06, 0.18), (0.09, 0.27), (0.055, 0.35),
                                (0.055, 0.5), (0.13, 0.55), (0.15, 0.6), (0.12, 0.62), (0.1, 0.62), (0.0, 0.62)], mat=metal, segments=24),
             mk.lathe("Wax", [(0.0, 0.6), (0.085, 0.6), (0.084, 1.28), (0.074, 1.33), (0.05, 1.31), (0.0, 1.3)], mat=wax, segments=18),
             mk.tube("Wick", (0, 0, 1.3), (0.006, 0.004, 1.42), 0.012, 0.009, mat=wick, verts=5)]
    for a, top, low in ((20, 1.33, 0.95), (48, 1.31, 1.1), (200, 1.32, 1.04)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        parts.append(pk.sweep("Drip", [(c * 0.07, s * 0.07, top), (c * 0.086, s * 0.086, (top + low) / 2), (c * 0.088, s * 0.088, low)],
                              [0.016, 0.02, 0.028], wax, sides=6))
    return parts, []


def _cloth(prefix, w, d, top, drop, folds, seed=0.0):
    """A cloth over a table w by d with its top at `top`: flat, over the edge, then hanging in folds, longer at the corners."""
    cloth = mk.noisy(prefix + "_Cloth", srgb(226, 222, 212), srgb(236, 232, 222), scale=6, roughness=0.92)
    n = 112
    rings = [(0.0, 0.0), (0.45, 0.0), (0.8, 0.0), (0.96, 0.0), (1.0, -0.02)] + [(1.0, -0.02 - k / 7) for k in range(1, 8)]
    grid = []
    for scale, down in rings:
        row = []
        for i in range(n + 1):
            a = 2 * math.pi * (i % n) / n
            c, s = math.cos(a), math.sin(a)
            k = (abs(c) ** 9 + abs(s) ** 9) ** (-1 / 9)  # (a square with its corners rounded)
            corner = max(0.0, min(1.0, (k - 1.08) / 0.24)) ** 2
            fall = max(0.0, -down - 0.02)
            wave = math.sin(folds * a + seed) + 0.4 * math.sin((folds * 2 - 1) * a + 1.7 + seed)
            out = 0.02 + fall * (0.05 + 0.05 * wave + 0.1 * corner)
            x = c * k * w / 2 * scale + (c * out if fall else 0)
            y = s * k * d / 2 * scale + (s * out if fall else 0)
            z = top + (min(0.0, down) if not fall else -0.02 - fall * drop * (1 + 0.45 * corner + 0.04 * wave))
            row.append((x, y, z))
        grid.append(row)
    # (two faces: the cloth, and its inside a little way in from it everywhere, so neither shades the other)
    bm = bmesh.new()
    for inside in (False, True):
        rows = []
        for row in grid:
            line = []
            for x, y, z in row[:-1]:
                r = math.hypot(x, y)
                k = max(0.0, r - 0.035) / r if inside and r > 0.05 else 1.0
                line.append(bm.verts.new((x * k, y * k, z - (0.035 if inside else 0.0))))
            rows.append(line)
        for j in range(1, len(rows) - 1):
            for i in range(n):
                quad = (rows[j][i], rows[j][(i + 1) % n], rows[j + 1][(i + 1) % n], rows[j + 1][i])
                bm.faces.new(quad if inside else quad[::-1])
        bm.faces.new(rows[1][::-1] if inside else rows[1])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    sheet = mk._obj_from_bm("Cloth", bm, cloth)
    mk.smooth(sheet)
    return sheet


@prop("DinnerTable", pivot="bottom", material="Fabric", collide=False, texture=1024, set="Meeting")
def dinner_table():
    """A small table for two under a white cloth, on one turned iron foot. Its top is 2.5 up."""
    iron = pk.metal("Dtb_Iron", (22, 22, 24), (42, 42, 46), rough=0.5, metallic=0.6)
    parts = [_cloth("Dtb", 2.8, 3.4, 2.5, 0.62, 9),
             mk.cylinder("Board", 1.2, 0.08, (0, 0, 2.4), mat=iron, verts=24),
             mk.lathe("Foot", [(0.0, 0.0), (0.95, 0.0), (0.97, 0.05), (0.8, 0.1), (0.25, 0.18), (0.12, 0.35), (0.1, 1.2), (0.16, 1.3), (0.1, 1.4),
                               (0.1, 2.2), (0.3, 2.36), (0.0, 2.36)], mat=iron, segments=24)]
    return parts, []


@prop("ClosedTable", pivot="bottom", material="Wood", collide=False, texture=1024, set="Meeting")
def closed_table():
    """A bare table at closing time: its cloth is off, two chairs stand upside down on it."""
    from props_core import chair

    wood = mk.wood("Ctb_Walnut", srgb(96, 62, 40), srgb(44, 26, 16), scale=3.5)
    iron = pk.metal("Ctb_Iron", (22, 22, 24), (42, 42, 46), rough=0.5, metallic=0.6)
    parts = [pk.rounded("Top", (2.8, 3.4, 0.14), (0, 0, 2.43), wood, r=0.05),
             mk.lathe("Foot", [(0.0, 0.0), (0.95, 0.0), (0.97, 0.05), (0.8, 0.1), (0.25, 0.18), (0.12, 0.35), (0.1, 1.2), (0.16, 1.3), (0.1, 1.4),
                               (0.1, 2.2), (0.3, 2.36), (0.0, 2.36)], mat=iron, segments=20)]
    for y, turn, slip in ((-1.24, 184, 0.1), (1.24, -5, -0.12)):
        # (upside down, the seat resting on the table and the back hanging past its edge)
        where = Matrix.Translation((slip, y, 2.5 + 1.76 * 0.8)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.pi, 4, "Y")
        for piece in chair()[0]:
            piece.matrix_world = where @ Matrix.Scale(0.8, 4) @ piece.matrix_basis
            parts.append(piece)
    return parts, []
