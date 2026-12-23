"""The things of the death "Struck by Lightning" (cinema/shots/death_lightning.py; its hill: maps/venues/sets/golf.py), in the
set "Meeting" with the other furniture of rooms nobody walks in: a putter, a ball, the flag in the hole, a bag of clubs."""

import math
import random

import bmesh
import bpy

import modelkit as mk
import propkit as pk
from common import srgb
from mathutils import Vector
from props import prop
from props_realm import surface

SHAFT = 2.75  # from the sole to the grip's end
LIE = 24.0  # degrees the shaft leans from upright while the sole is flat


@prop("GolfPutter", pivot="center", material="Metal", collide=False, texture=512, set="Meeting", anchor=(0, 0), exact=True)
def golf_putter():
    """A blade putter stood on its sole: head along x, its face to -x; the grip black with a white band, the shaft stepped."""
    steel = pk.metal("Pt_Steel", (168, 172, 180), (206, 210, 216), rough=0.3, metallic=0.0, scale=5)
    brass = pk.metal("Pt_Brass", (172, 130, 62), (206, 164, 90), rough=0.35, metallic=0.0, scale=7)
    grip = pk.plastic("Pt_Grip", (24, 24, 28), 0.85)
    band = pk.plastic("Pt_Band", (226, 224, 216), 0.6)
    top = SHAFT
    parts = [mk.tube("Shaft", (0, 0, 0.16), (0, 0, top - 0.7), 0.026, 0.036, steel, 14)]
    for k in range(5):
        z = 0.55 + 0.32 * k
        parts.append(mk.cylinder(f"Step{k}", 0.034 + 0.0012 * k, 0.02, (0, 0, z), mat=steel, verts=14))
    parts.append(mk.lathe("Grip", [(0.0, 0.0), (0.045, 0.0), (0.052, 0.05), (0.066, 0.5), (0.072, 0.78), (0.06, 0.83), (0.0, 0.84)],
                          (0, 0, top - 0.84), grip, 18))
    for k in range(9):
        parts.append(mk.torus(f"Wrap{k}", 0.0555 + 0.0018 * k, 0.006, (0, 0, top - 0.76 + 0.075 * k), mat=grip, major_segments=18, minor_segments=5))
    parts.append(mk.cylinder("Band", 0.052, 0.035, (0, 0, top - 0.845), mat=band, verts=18))
    # the head: a brass blade with a flange behind, the neck bent into its heel
    parts += [pk.rounded("Blade", (0.09, 0.62, 0.2), (-0.03, 0.17, 0.11), brass, r=0.022),
              pk.rounded("Flange", (0.2, 0.58, 0.06), (0.08, 0.17, 0.042), brass, r=0.022),
              mk.cylinder("Hosel", 0.042, 0.14, (0, 0, 0.21), mat=brass, verts=14)]
    parts.append(mk.box("Line", (0.12, 0.018, 0.006), (0.1, 0.17, 0.074), mat=band))
    # its lie: the shaft leans back to the player while the sole lies flat
    bpy.context.view_layer.update()
    c, d = math.cos(math.radians(LIE)), math.sin(math.radians(LIE))
    for obj in parts:
        if obj.name.split(".")[0] in ("Blade", "Flange", "Line"):
            m = obj.matrix_world.copy()
            for v in obj.data.vertices:
                x, y, z = m @ v.co
                v.co = (x, y * c + (z - 0.16) * d, 0.16 - y * d + (z - 0.16) * c)
            obj.matrix_world.identity()
    return parts, []


@prop("GolfBall", pivot="center", material="SmoothPlastic", collide=False, texture=512, set="Meeting", exact=True)
def golf_ball():
    """A golf ball, really dimpled, one red pencil mark on it so it is seen to roll."""
    white = mk.noisy("Gb_White", srgb(232, 232, 226), srgb(248, 248, 244), scale=6, roughness=0.3)
    ink = pk.plastic("Gb_Ink", (176, 24, 30), 0.5)
    r = 0.17
    ball = mk.sphere("Ball", r, mat=white, segments=56, rings=36)
    n, golden = 170, math.pi * (3 - math.sqrt(5))
    dimples = []
    for k in range(n):
        z = 1 - 2 * (k + 0.5) / n
        w = math.sqrt(1 - z * z)
        dimples.append((w * math.cos(golden * k), w * math.sin(golden * k), z))
    bm = bmesh.new()
    bm.from_mesh(ball.data)
    for v in bm.verts:
        d = v.co.normalized()
        near = max(d.x * a + d.y * b + d.z * c for a, b, c in dimples)
        ang = math.acos(min(1.0, near))
        if ang < 0.115:
            v.co = d * (r - 0.0085 * (1 - (ang / 0.115) ** 2))
    bm.to_mesh(ball.data)
    bm.free()
    mark = mk.torus("Mark", r - 0.0005, 0.006, (0, 0, 0), rot=(90, 0, 0), mat=ink, major_segments=48, minor_segments=5)
    return [ball, mark], []


@prop("GolfPin", pivot="bottom", material="SmoothPlastic", collide=False, texture=512, set="Meeting", anchor=(0, 0))
def golf_pin():
    """The flag in the hole: a tall thin pole, white and red bands low on it, a red flag blowing toward +x with 18 on it."""
    pole = pk.paint("Pn_Pole", (236, 234, 224), rough=0.35)
    red = pk.paint("Pn_Red", (190, 26, 30), rough=0.4)
    cloth = mk.noisy("Pn_Cloth", srgb(178, 18, 24), srgb(206, 32, 36), scale=5, roughness=0.8)
    white = pk.paint("Pn_White", (244, 242, 234), rough=0.7)
    h = 9.4
    parts = [mk.tube("Pole", (0, 0, 0), (0, 0, h), 0.052, 0.04, pole, 14), mk.sphere("Knob", 0.075, (0, 0, h + 0.03), mat=red, segments=16, rings=10)]
    for k in range(2):
        parts.append(mk.cylinder(f"Band{k}", 0.0545, 0.55, (0, 0, 1.6 + 1.25 * k), mat=red, verts=14))
    w, tall, nx, nz, t = 2.5, 1.55, 30, 10, 0.02

    def wave(u, side):
        return 0.24 * u ** 0.8 * math.sin(6.4 * u + 0.5) + side * t

    bm = bmesh.new()
    rows = {}
    for side in (-1, 1):
        for i in range(nx + 1):
            for j in range(nz + 1):
                u, v = i / nx, j / nz
                drop = 0.2 * u * u
                rows[side, i, j] = bm.verts.new((0.05 + w * u * (1 - 0.03 * v), wave(u + 0.05 * v, side), h - 0.12 - drop - tall * v * (1 - 0.1 * u)))
    for side in (-1, 1):
        for i in range(nx):
            for j in range(nz):
                q = [rows[side, i, j], rows[side, i + 1, j], rows[side, i + 1, j + 1], rows[side, i, j + 1]]
                bm.faces.new(q if side < 0 else q[::-1])
    rim = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(nz)] + [(i, nz) for i in range(nx, 0, -1)] + [(0, j) for j in range(nz, 0, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        bm.faces.new((rows[-1, a[0], a[1]], rows[1, a[0], a[1]], rows[1, b[0], b[1]], rows[-1, b[0], b[1]]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    flag = mk._obj_from_bm("Flag", bm, cloth)
    for f in flag.data.polygons:
        f.use_smooth = True
    parts.append(flag)
    for side in (-1, 1):
        words = pk.text("Eighteen", "18", 1.35, (0, 0, 0), white, rot=(90, 0, 0) if side < 0 else (90, 0, 180), depth=0.0)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(words.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        turn = words.matrix_world.copy()
        me.materials.clear()
        me.materials.append(white)
        bpy.data.objects.remove(words)
        words = bpy.data.objects.new("Eighteen", me)
        bpy.context.scene.collection.objects.link(words)
        for v in me.vertices:
            p = turn @ v.co
            x, z = p.x + 1.25, p.z + h - 1.12
            u = max(0.0, (x - 0.05) / w)
            vv = max(0.0, min(1.0, (h - 0.12 - 0.2 * u * u - z) / (tall * (1 - 0.1 * u))))
            v.co = (x, wave(u + 0.05 * vv, side) + side * 0.02, z)
        parts.append(words)
    return parts, []


@prop("GolfBag", pivot="bottom", material="SmoothPlastic", collide=False, texture=1024, set="Meeting")
def golf_bag():
    """A stand bag on its two legs, leaning back: dark green canvas, tan leather trim, pockets, a strap, a white towel, six
    clubs in it, one wood under a knitted cover."""
    canvas = mk.noisy("Bg_Canvas", srgb(24, 52, 40), srgb(34, 68, 52), scale=26, roughness=0.9)
    tan = mk.noisy("Bg_Tan", srgb(138, 88, 48), srgb(168, 112, 64), scale=9, roughness=0.6)
    steel = pk.metal("Bg_Steel", (170, 174, 182), (206, 210, 216), rough=0.2, metallic=1.0, scale=5)
    black = pk.plastic("Bg_Black", (26, 26, 30), 0.7)
    towel = mk.noisy("Bg_Towel", srgb(222, 220, 210), srgb(242, 240, 232), scale=30, roughness=0.95)
    knit = mk.noisy("Bg_Knit", srgb(150, 22, 28), srgb(186, 36, 40), scale=40, roughness=0.95)
    tilt = math.radians(17)

    def lean(p):
        x, y, z = p
        return (x, y * math.cos(tilt) + z * math.sin(tilt), z * math.cos(tilt) - y * math.sin(tilt))

    parts = [mk.lathe("Body", [(0.0, 0.0), (0.5, 0.0), (0.54, 0.05), (0.53, 0.4), (0.5, 1.6), (0.53, 2.7), (0.56, 2.95), (0.5, 2.95), (0.47, 2.6), (0.0, 2.6)],
                      mat=canvas, segments=36)]
    for z, r in ((0.12, 0.545), (1.62, 0.512), (2.86, 0.562)):
        parts.append(mk.torus(f"Trim{z}", r, 0.035, (0, 0, z), mat=tan, major_segments=36, minor_segments=8))
    for name, size, at in (("Pocket", (0.72, 0.3, 0.95), (0, -0.5, 0.72)), ("Upper", (0.56, 0.24, 0.55), (0, -0.5, 2.0)),
                           ("Side", (0.26, 0.6, 1.2), (0.5, 0.02, 0.85))):
        parts.append(pk.rounded(name, size, at, canvas, r=0.1))
        parts.append(pk.rounded(name + "Flap", (size[0] * 1.03, size[1] * 1.06, 0.08), (at[0], at[1], at[2] + size[2] * 0.36), tan, r=0.03))
    parts.append(pk.sweep("Strap", [(-0.5, 0.1, 0.5), (-0.78, 0.12, 1.0), (-0.86, 0.1, 1.6), (-0.78, 0.06, 2.2), (-0.54, 0.02, 2.7)], 0.075, tan, 8))
    parts.append(pk.rounded("Towel", (0.09, 0.42, 1.15), (-0.62, -0.28, 2.05), towel, r=0.035))
    for k, (x, y, up, kind) in enumerate(((-0.24, 0.2, 1.35, "iron"), (0.02, 0.28, 1.5, "iron"), (0.27, 0.16, 1.25, "iron"), (-0.26, -0.1, 1.1, "iron"),
                                          (0.24, -0.14, 1.75, "wood"), (0.0, 0.0, 1.95, "cover"))):
        z1 = 2.6 + up
        parts.append(mk.tube(f"Club{k}", (x * 0.8, y * 0.8, 2.5), (x * 1.15, y * 1.15, z1), 0.028, mat=steel, verts=10))
        x, y = x * 1.15, y * 1.15
        if kind == "iron":
            parts.append(pk.rounded(f"Iron{k}", (0.34, 0.07, 0.24), (x + 0.12, y, z1 + 0.04), steel, r=0.03, rot=(0, -24, 25 * k)))
        elif kind == "wood":
            parts.append(mk.sphere(f"Wood{k}", 0.2, (x + 0.1, y, z1 + 0.04), scale=(1.15, 0.9, 0.62), mat=black, segments=20, rings=12))
        else:
            parts.append(mk.sphere(f"Cover{k}", 0.23, (x, y, z1 + 0.05), scale=(1, 0.9, 1.25), mat=knit, segments=20, rings=12))
            parts.append(mk.cylinder(f"Sock{k}", 0.09, 0.45, (x, y, z1 - 0.35), mat=knit, verts=14))
            parts.append(mk.sphere(f"Pom{k}", 0.1, (x, y, z1 + 0.38), mat=towel, segments=14, rings=8))
    bpy.context.view_layer.update()
    for obj in parts:
        m = obj.matrix_world.copy()
        for v in obj.data.vertices:
            v.co = lean(m @ v.co)
        obj.matrix_world.identity()
    top = lean((0, 0.45, 2.55))
    for side in (-1, 1):
        parts.append(mk.tube(f"Leg{side}", (side * 0.3, top[1], top[2]), (side * 0.95, top[1] + 1.15, 0.03), 0.034, mat=steel, verts=10))
        parts.append(mk.sphere(f"Foot{side}", 0.065, (side * 0.95, top[1] + 1.15, 0.05), mat=black, segments=12, rings=8))
    return parts, []


@prop("GolfCup", pivot="bottom", material="SmoothPlastic", collide=False, texture=256, set="Meeting", exact=True)
def golf_cup():
    """The hole's lining: a white cup, a ring of cut earth over it, dark at the bottom."""
    white = pk.plastic("Cp_White", (226, 226, 218), 0.5)
    soil = mk.noisy("Cp_Soil", srgb(52, 38, 26), srgb(84, 62, 42), scale=24, roughness=1.0)
    dark = pk.plastic("Cp_Dark", (30, 28, 26), 0.9)
    r = 0.42
    return [mk.lathe("Earth", [(r + 0.05, -0.1), (r + 0.05, 0.0), (r, 0.0), (r, -0.1)], mat=soil, segments=40, caps=False),
            mk.lathe("Wall", [(r + 0.03, -1.02), (r + 0.03, -0.09), (r - 0.012, -0.09), (r - 0.012, -1.0)], mat=white, segments=40, caps=False),
            mk.cylinder("Floor", r, 0.03, (0, 0, -1.0), mat=dark, verts=32)], []


class _Leaves:
    """Leaf sprays gathered by colour, each one a kite facing out of the crown."""

    def __init__(self):
        self.by = {}

    def kite(self, mat, p, n, along, long, wide, fold=0.0):
        side = along.cross(n).normalized()
        tip, tail = p + along * long * 0.62, p - along * long * 0.38
        a, b = p + side * wide / 2 - n * fold, p - side * wide / 2 - n * fold
        verts, faces = self.by.setdefault(mat, ([], []))
        k = len(verts)
        verts.extend([tail, a, tip, b])
        faces.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])

    def objects(self, prefix):
        out = []
        for mat, (verts, faces) in self.by.items():
            me = bpy.data.meshes.new(prefix + mat)
            me.from_pydata([tuple(v) for v in verts], [], faces)
            me.uv_layers.new(name="UVMap")
            me.materials.append(surface(mat))
            obj = bpy.data.objects.new(prefix + mat, me)
            bpy.context.scene.collection.objects.link(obj)
            out.append(obj)
        return out


@prop("CourseOak", pivot="bottom", material="SmoothPlastic", collide=False, texture=256, set="Meeting", tiled=True, anchor=(0, 0))
def course_oak():
    """A broad old tree in full leaf: a trunk and its limbs, a crown of ten billows, every one covered in sprays of leaves that
    catch the light by themselves; pale on top, deep underneath."""
    rng = random.Random(61)
    bark = surface("Bark")
    parts = [pk.sweep("Trunk", [(0, 0, -0.6), (0.1, 0, 2.4), (-0.15, 0.1, 5.2), (0.1, 0, 8.2), (0, 0, 13.0)], [1.35, 0.92, 0.8, 0.66, 0.3], bark, 10)]
    billows = [((0, 0, 17.6), 5.2), ((5.2, 1.2, 14.4), 4.4), ((-5.0, 1.8, 14.8), 4.5), ((1.2, 5.4, 13.8), 4.3), ((-0.8, -5.5, 14.2), 4.5),
               ((6.6, -3.0, 11.4), 3.2), ((-6.8, -2.4, 11.6), 3.4), ((-3.8, 5.6, 11.2), 3.0), ((4.4, 5.2, 11.0), 2.9), ((2.6, -1.8, 20.6), 3.4)]
    for (x, y, z), r in billows:
        parts.append(pk.sweep("Limb", [(0, 0, 6.4), (x * 0.4, y * 0.4, 6.4 + (z - 6.4) * 0.55), (x * 0.85, y * 0.85, z - 0.4 * r)], [0.42, 0.28, 0.12], bark, 6))
    leaves = _Leaves()
    for (x, y, z), r in billows:
        c = Vector((x, y, z))
        core = mk.sphere("Core", r * 0.74, (x, y, z), scale=(1, 1, 0.84), mat=surface("LeafDeep"), segments=12, rings=8)
        mk.displace_noise(core, strength=r * 0.16, scale=r * 0.6, name="CoreNoise")
        parts.append(core)
        for k in range(int(19 * r * r)):
            d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.15, 1))).normalized()
            lump = 1 + 0.1 * math.sin(5 * d.x + 2 * z) * math.cos(4 * d.y + x) + 0.07 * math.sin(11 * d.z + 9 * d.x)
            p = c + Vector((d.x, d.y, d.z * 0.84)) * r * lump * rng.uniform(0.84, 1.08)
            if any((p - Vector(o)).length < 0.8 * q for o, q in billows if o != (x, y, z)):
                continue
            n = (d + Vector((rng.gauss(0, 0.42), rng.gauss(0, 0.42), rng.gauss(0.1, 0.42)))).normalized()
            along = n.cross(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))).normalized()
            up = 0.62 * d.z + 0.045 * (p.z - 14) + rng.gauss(0, 0.24)
            mat = "LeafSun" if up > 0.5 else "LeafMid" if up > -0.12 else "LeafDeep"
            leaves.kite(mat, p, n, along, rng.uniform(1.2, 2.0), rng.uniform(0.85, 1.35), 0.12)
    return parts + leaves.objects("Spray"), []


@prop("CoursePine", pivot="bottom", material="SmoothPlastic", collide=False, texture=256, set="Meeting", tiled=True, anchor=(0, 0))
def course_pine():
    """A tall spruce: tier under tier of boughs, each a folded blade with shorter ones along it, drooping and lifting at the tip."""
    rng = random.Random(67)
    bark = surface("Bark")
    h = 27.0
    parts = [pk.sweep("Trunk", [(0, 0, -0.6), (0.05, 0, 9), (0, 0.06, 18), (0, 0, h - 0.3)], [0.72, 0.5, 0.3, 0.05], bark, 9)]
    leaves = _Leaves()
    z = 3.2
    tier = 0
    while z < h - 0.4:
        share = (z - 3.2) / (h - 3.2)
        reach = (6.3 * (1 - share) ** 0.85 + 0.35) * rng.uniform(0.84, 1.08)
        count = max(5, int(13 - 6 * share))
        for k in range(count):
            a = math.tau * (k + 0.5 * (tier % 2) + rng.uniform(-0.25, 0.25)) / count
            out = Vector((math.cos(a), math.sin(a), 0))
            r = reach * rng.uniform(0.82, 1.12)
            drop = -0.32 - 0.12 * (1 - share) + rng.gauss(0, 0.06)
            way = (out + Vector((0, 0, drop))).normalized()
            n = way.cross(Vector((0, 0, 1)).cross(way)).normalized()
            n = n if n.z > 0 else -n
            root = Vector((0, 0, z)) + out * 0.1
            lit = share * 0.5 + rng.gauss(0.22, 0.24)
            mat = "PineMid" if lit > 0.36 else "PineDeep"
            leaves.kite(mat, root + way * r * 0.38, n, way, r, 0.34 * r + 0.3, 0.12 * r)
            side = way.cross(n).normalized()
            for u, w in ((0.34, 0.46), (0.56, 0.4), (0.76, 0.28)):
                for s in (-1, 1):
                    b = (way * 0.75 + side * s * 0.72 + Vector((0, 0, -0.1))).normalized()
                    leaves.kite("PineMid" if rng.random() < lit else "PineDeep", root + way * r * u + b * r * w * 0.4, n, b, r * w, r * w * 0.36, 0.05 * r)
        z += 0.62 + 0.72 * (1 - share)
        tier += 1
    for (verts, faces) in leaves.by.values():  # (seen from below too: the lower boughs show their undersides on a hilltop)
        faces.extend([tuple(reversed(f)) for f in list(faces)])
    return parts + leaves.objects("Bough"), []
