"""The premium shop's pictures: what each thing for Robux looks like, on its card (UI/Shop/Premium).

  blender -b --factory-startup --python art/scripts/shop_pictures.py -- [name ...]

Rendered objects on nothing (512 px, transparent), lit like the game: a bone key from the upper left, a red rim from behind.
Into art/export/shop_pictures/<name>.png; uploaded one by one, their ids in Shared/Products (`picture`).
art/scripts/shop_icons.py draws the square icons for Roblox's own store page."""

import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
OUT = os.path.join(ART, "export", "shop_pictures")
MARK = os.path.join(ART, "export", "textures", "RealIcon.png")

BONE = (0.80, 0.74, 0.65)
RED = (0.55, 0.008, 0.012)
BLACK = (0.012, 0.011, 0.012)
GOLD = (0.95, 0.56, 0.13)
STEEL = (0.33, 0.34, 0.37)


def material(name, color, rough=0.4, metal=0.0, glow=0.0, bump=0.0, scale=40.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    b = nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if glow:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = glow
    if bump:
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 6
        coord = nodes.new("ShaderNodeTexCoord")
        links.new(coord.outputs["Object"], noise.inputs["Vector"])
        node = nodes.new("ShaderNodeBump")
        node.inputs["Strength"].default_value = bump
        node.inputs["Distance"].default_value = 0.02
        links.new(noise.outputs["Fac"], node.inputs["Height"])
        links.new(node.outputs["Normal"], b.inputs["Normal"])
    return m


def coin_face():
    """The coin's face: worn gold with the Real's mark cut into it and filled with dark red enamel."""
    if "CoinFace" in bpy.data.materials:
        return bpy.data.materials["CoinFace"]
    m = material("CoinFace", GOLD, 0.28, 1.0)
    nodes, links = m.node_tree.nodes, m.node_tree.links
    b = nodes["Principled BSDF"]
    coord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Location"].default_value = (0.5, 0.5, 0)
    mapping.inputs["Scale"].default_value = (0.72, 0.72, 0.72)
    links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(MARK, check_existing=True)
    tex.extension = "CLIP"
    links.new(mapping.outputs["Vector"], tex.inputs["Vector"])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*GOLD, 1)
    mix.inputs[7].default_value = (0.09, 0.002, 0.003, 1)
    links.new(tex.outputs["Alpha"], mix.inputs[0])
    links.new(mix.outputs[2], b.inputs["Base Color"])
    inverse = nodes.new("ShaderNodeMath")
    inverse.operation = "SUBTRACT"
    inverse.inputs[0].default_value = 1
    links.new(tex.outputs["Alpha"], inverse.inputs[1])
    links.new(inverse.outputs[0], b.inputs["Metallic"])
    node = nodes.new("ShaderNodeBump")
    node.inputs["Strength"].default_value = 0.9
    node.inputs["Distance"].default_value = 0.03
    links.new(inverse.outputs[0], node.inputs["Height"])
    links.new(node.outputs["Normal"], b.inputs["Normal"])
    return m


def place(ob, at=(0, 0, 0), turn=(0, 0, 0), parent=None):
    ob.location = at
    ob.rotation_euler = [math.radians(a) for a in turn]
    if parent:
        ob.parent = parent
    return ob


def soften(ob, width=0.03, segments=3):
    mod = ob.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.modifiers.new("Normals", "WEIGHTED_NORMAL").keep_sharp = True
    return ob


def box(size, at, mat, turn=(0, 0, 0), bevel=0.03, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.object
    ob.scale = size
    bpy.ops.object.transform_apply(scale=True)
    ob.data.materials.append(mat)
    if bevel:
        soften(ob, bevel)
    return place(ob, at, turn, parent)


def tube(radius, height, at, mat, turn=(0, 0, 0), bevel=0.02, sides=64, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=height, vertices=sides)
    ob = bpy.context.object
    ob.data.materials.append(mat)
    if bevel:
        soften(ob, bevel)
    return place(ob, at, turn, parent)


def ball(radius, at, mat, stretch=(1, 1, 1), parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, segments=48, ring_count=24)
    ob = bpy.context.object
    ob.scale = stretch
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.materials.append(mat)
    return place(ob, at, (0, 0, 0), parent)


def ring(major, minor, at, mat, turn=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=96, minor_segments=16)
    ob = bpy.context.object
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.materials.append(mat)
    return place(ob, at, turn, parent)


COIN_MESH = None
THICK = 0.17


def coin(at, turn=(0, 0, 0), size=1.0):
    """One coin: a reeded edge, a raised rim, the mark sunk in both faces."""
    global COIN_MESH
    if COIN_MESH is None:
        gold = material("CoinEdge", GOLD, 0.3, 1.0)
        verts, faces, mats = [], [], []
        n = 144

        def loop(radius, z, reeded=False):
            start = len(verts)
            for i in range(n):
                a = 2 * math.pi * i / n
                r = radius - (0.022 if reeded and i % 3 == 0 else 0)
                verts.append((math.cos(a) * r, math.sin(a) * r, z))
            return start

        half = THICK / 2
        rows = [(0.86, half - 0.035), (0.89, half), (0.97, half), (1.0, half - 0.025), (1.0, -half + 0.025), (0.97, -half), (0.89, -half), (0.86, -half + 0.035)]
        starts = [loop(r, z, k in (3, 4)) for k, (r, z) in enumerate(rows)]
        for a, b in zip(starts, starts[1:]):
            for i in range(n):
                j = (i + 1) % n
                faces.append((a + i, b + i, b + j, a + j))
                mats.append(0)
        faces.append(tuple(starts[0] + i for i in range(n)))
        faces.append(tuple(starts[-1] + i for i in reversed(range(n))))
        mats += [1, 1]
        COIN_MESH = bpy.data.meshes.new("Coin")
        COIN_MESH.from_pydata(verts, [], faces)
        COIN_MESH.materials.append(gold)
        COIN_MESH.materials.append(coin_face())
        COIN_MESH.polygons.foreach_set("material_index", mats)
    ob = bpy.data.objects.new("Coin", COIN_MESH)
    bpy.context.collection.objects.link(ob)
    ob.scale = (size, size, size)
    return place(ob, at, turn)


def pile(x, y, count, rng, z=0.0, size=1.0):
    """A stack of coins, none quite over the last."""
    step = THICK * size
    for i in range(count):
        coin((x + rng.uniform(-0.05, 0.05) * size, y + rng.uniform(-0.05, 0.05) * size, z + step * (i + 0.5)), (0, 0, rng.uniform(-24, 24)), size)
    return z + step * count


# -- the things ----------------------------------------------------------------------------------------------------------


def pack_500():
    rng = random.Random(3)
    pile(0.25, 0.35, 4, rng)
    pile(-1.35, -0.75, 1, rng)
    coin((1.5, -1.0, 0.72), (62, 0, -38))
    return 5.5, 0.6


def pack_1200():
    """A case folder tied with string, its budget on top of it."""
    rng = random.Random(5)
    card = material("Manila", (0.42, 0.27, 0.13), 0.85, bump=0.25, scale=60)
    paper = material("Paper", BONE, 0.9)
    turn = (0, 0, 14)
    box((4.4, 3.1, 0.07), (0, 0, 0.05), card, turn, 0.02)
    for i in range(4):
        box((4.15, 2.9, 0.03), (0.04 * i, -0.03 * i, 0.12 + 0.04 * i), paper, (0, 0, 14 + 1.4 * (i - 1.5)), 0)
    box((4.4, 3.1, 0.07), (0, 0.02, 0.32), card, (0, 0, 14), 0.02)
    red = material("Tape", RED, 0.6)
    box((0.16, 3.14, 0.02), (-1.45, -0.36, 0.37), red, turn, 0)
    pile(-0.35, 0.55, 6, rng, 0.36, 0.78)
    pile(1.2, 0.35, 4, rng, 0.36, 0.78)
    pile(0.45, -0.85, 2, rng, 0.36, 0.78)
    coin((-1.55, -1.15, 0.44), (0, 0, 30), 0.78)
    return 5.2, 0.75


def case(leather, open_by=108):
    """An open briefcase, lined in red; returns the height of its floor."""
    lining = material("Lining", (0.20, 0.004, 0.007), 0.95, bump=0.3, scale=90)
    metal = material("Latch", STEEL, 0.25, 1.0)
    w, d, h = 4.6, 3.0, 0.85
    box((w, d, 0.1), (0, 0, 0.05), leather)
    for x in (-1, 1):
        box((0.12, d, h), (x * (w / 2 - 0.06), 0, h / 2), leather)
    for y in (-1, 1):
        box((w, 0.12, h), (0, y * (d / 2 - 0.06), h / 2), leather)
    box((w - 0.24, d - 0.24, 0.04), (0, 0, 0.13), lining, bevel=0)
    hinge = bpy.data.objects.new("Hinge", None)
    bpy.context.collection.objects.link(hinge)
    hinge.location = (0, d / 2, h)
    hinge.rotation_euler[0] = math.radians(-(open_by - 90) - 0)
    box((w, 0.1, d), (0, 0.42, d / 2), leather, parent=hinge)
    box((w - 0.24, 0.04, d - 0.24), (0, 0.35, d / 2), lining, bevel=0, parent=hinge)
    for x in (-1, 1):
        box((0.12, 0.45, d), (x * (w / 2 - 0.06), 0.2, d / 2), leather, parent=hinge)
        box((0.42, 0.07, 0.3), (x * 1.35, -d / 2 - 0.03, h - 0.18), metal, bevel=0.02)
        for z in (0.0, 0.85):
            ball(0.09, (x * (w / 2 - 0.08), -d / 2 + 0.05, z + 0.04 if z else 0.06), metal)
    box((w, 0.45, 0.12), (0, 0.2, d - 0.06), leather, parent=hinge)
    for x in (-1, 1):
        box((0.12, 0.26, 0.12), (x * 0.55, -d / 2 - 0.11, h - 0.2), metal, bevel=0.03)
    tube(0.1, 1.3, (0, -d / 2 - 0.26, h - 0.2), leather, (0, 90, 0), 0.04)
    return 0.16


def pack_3000():
    rng = random.Random(8)
    floor = case(material("CaseSteel", (0.16, 0.165, 0.18), 0.35, 0.85, bump=0.05, scale=120))
    for ix in range(5):
        for iy in range(3):
            pile(-1.72 + ix * 0.86, -0.88 + iy * 0.88, 4 + (1 if (ix + iy) % 3 == 0 else 0), rng, floor, 0.42)
    return 6.4, 1.5


def pack_8000():
    rng = random.Random(12)
    floor = case(material("CaseLeather", (0.012, 0.010, 0.010), 0.42, bump=0.5, scale=45))
    top = {}
    for i in range(150):
        a, r = rng.uniform(0, 2 * math.pi), math.sqrt(rng.random())
        x, y = math.cos(a) * r * 1.75, math.sin(a) * r * 1.0
        dome = floor + 0.1 + (1 - r * r) * 1.35
        z = floor + 0.2 + (dome - floor) * (i / 150) ** 0.5
        coin((x, y, z), (rng.uniform(-34, 34), rng.uniform(-34, 34), rng.uniform(0, 360)), 0.5)
    for x, y, t in ((-1.9, -2.05, 10), (-0.85, -2.3, 40), (1.3, -2.15, 70), (2.5, -1.95, 15)):
        coin((x, y, 0.06), (0, 0, t), 0.5)
    coin((0.35, -1.78, 0.42), (68, 0, 12), 0.5)
    return 6.4, 1.5


def vip():
    """The crown, on a black cushion."""
    gold = material("CrownGold", GOLD, 0.2, 1.0, bump=0.06, scale=8)
    gem = material("Gem", (0.62, 0.004, 0.012), 0.06, glow=0.25)
    velvet = material("Velvet", (0.02, 0.012, 0.014), 0.95, bump=0.2, scale=120)
    points, n, base = 5, 200, 1.5
    verts, faces = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        u = (i * points / n) % 1.0
        peak = 1 - abs(u - 0.5) * 2
        top = 0.62 + 1.25 * peak**1.35
        for z, r in ((0.0, base), (top, base + 0.30 * top / 1.9)):
            verts.append((math.cos(a - math.pi / 2 - math.pi / points) * r, math.sin(a - math.pi / 2 - math.pi / points) * r, z + 0.9))
    for i in range(n):
        j = (i + 1) % n
        faces.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    mesh = bpy.data.meshes.new("Crown")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(gold)
    ob = bpy.data.objects.new("Crown", mesh)
    bpy.context.collection.objects.link(ob)
    solid = ob.modifiers.new("Solid", "SOLIDIFY")
    solid.thickness = 0.11
    bev = ob.modifiers.new("Bevel", "BEVEL")
    bev.width, bev.segments = 0.03, 3
    for p in mesh.polygons:
        p.use_smooth = True
    for z in (0.93, 1.42):
        ring(base + 0.04 + (0.08 if z > 1 else 0), 0.075, (0, 0, z), gold)
    for i in range(points):
        a = 2 * math.pi * i / points - math.pi / 2
        r = base + 0.32
        ball(0.17, (math.cos(a) * r, math.sin(a) * r, 2.92), gem)
        ring(0.13, 0.04, (math.cos(a) * r, math.sin(a) * r, 2.79), gold)
    for i in range(points * 2):
        a = 2 * math.pi * i / (points * 2) - math.pi / 2
        big = i % 2 == 0
        g = ball(0.19 if big else 0.11, (math.cos(a) * (base + 0.17), math.sin(a) * (base + 0.17), 1.18), gem if big else material("Pearl", BONE, 0.2), (1, 1, 0.8 if big else 1))
        g.scale = (0.55, 1, 0.9)
        g.rotation_euler[2] = a
    cushion = ball(1.0, (0, 0, 0.35), velvet, (2.15, 2.15, 0.62))
    ring(2.0, 0.07, (0, 0, 0.35), gold)
    return 5.1, 1.35


def more_emotes():
    """The emote wheel as a revolver's cylinder: twelve chambers, the eight new ones lit red."""
    steel = material("Gun", (0.10, 0.105, 0.12), 0.26, 1.0, bump=0.05, scale=30)
    dark = material("Bore", (0.004, 0.004, 0.005), 0.6)
    lit = material("RoundRed", (0.9, 0.02, 0.02), 0.3, glow=1.6)
    plain = material("RoundBone", BONE, 0.35)
    brass = material("Brass", (0.75, 0.42, 0.12), 0.28, 1.0)
    root = bpy.data.objects.new("Root", None)
    bpy.context.collection.objects.link(root)
    body = tube(2.0, 1.5, (0, 0, 0), steel, bevel=0.09, sides=128)
    cutter = []
    for k in range(12):
        a = math.radians(k * 30)
        x, y = math.sin(a) * 1.52, math.cos(a) * 1.52
        cutter.append(tube(0.29, 0.8, (x, y, 0.75), dark, bevel=0))
        a2 = math.radians(k * 30 + 15)
        cutter.append(tube(0.16, 3.0, (math.sin(a2) * 2.06, math.cos(a2) * 2.06, -0.35), steel, bevel=0))
    cutter.append(tube(0.62, 0.3, (0, 0, 0.75), steel, bevel=0))
    for c in cutter:
        mod = body.modifiers.new("Cut", "BOOLEAN")
        mod.object = c
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        c.hide_render = True
        c.parent = root
    body.parent = root
    # (the bevel goes after the cuts)
    first = body.modifiers.find("Bevel")
    body.modifiers.move(first, len(body.modifiers) - 1)
    body.modifiers.move(body.modifiers.find("Normals"), len(body.modifiers) - 1)
    body.modifiers["Bevel"].width = 0.035
    for k in range(12):
        a = math.radians(k * 30)
        x, y = math.sin(a) * 1.52, math.cos(a) * 1.52
        tube(0.275, 0.35, (x, y, 0.42), brass, parent=root)
        tube(0.17, 0.08, (x, y, 0.62), plain if k % 3 == 0 else lit, bevel=0.03, parent=root)
    tube(0.34, 0.5, (0, 0, 0.7), steel, bevel=0.06, parent=root)
    ring(0.36, 0.05, (0, 0, 0.9), brass, parent=root)
    root.location = (0, 0, 1.6)
    root.rotation_euler = (math.radians(52), 0, math.radians(18))
    return 4.9, 1.55


def mass_murderer():
    """Death's Manual, standing open a crack, its red eye and eight tally strokes, a pen through the pages."""
    cover = material("Cover", (0.010, 0.009, 0.010), 0.42, bump=0.55, scale=55)
    paper = material("Pages", (0.62, 0.55, 0.44), 0.9, bump=0.4, scale=200)
    red = material("EyeRed", (0.75, 0.008, 0.012), 0.35, glow=0.9)
    bone = material("Bone", BONE, 0.6)
    silver = material("Silver", (0.62, 0.62, 0.65), 0.2, 1.0)
    root = bpy.data.objects.new("Root", None)
    bpy.context.collection.objects.link(root)
    box((2.7, 0.09, 3.7), (0, -0.28, 0), cover, parent=root, bevel=0.03)
    box((2.7, 0.09, 3.7), (0, 0.28, 0), cover, parent=root, bevel=0.03)
    box((0.1, 0.62, 3.7), (-1.33, 0, 0), cover, parent=root, bevel=0.04)
    box((2.52, 0.46, 3.5), (0.02, 0, 0), paper, parent=root, bevel=0.01)
    for z in (-1.0, 0.0, 1.0):
        box((0.14, 0.7, 0.13), (-1.35, 0, z), cover, parent=root, bevel=0.04)
    for x in (-1, 1):
        for z in (-1, 1):
            box((0.42, 0.13, 0.42), (x * 1.16, -0.28, z * 1.66), silver, parent=root, bevel=0.03)
    # the eye
    front = -0.335
    lens = ball(1.0, (0.05, front, 0.45), bone, (0.82, 0.05, 0.42), root)
    ball(1.0, (0.05, front - 0.03, 0.45), red, (0.34, 0.06, 0.34), root)
    ball(1.0, (0.05, front - 0.07, 0.45), material("Pupil", (0.002, 0.002, 0.002), 0.1), (0.13, 0.05, 0.28), root)
    ring(0.93, 0.035, (0.05, front, 0.45), red, (90, 0, 0), root)
    # eight deaths: a bar of five and three more
    for i in range(8):
        if i == 4:
            box((0.85, 0.03, 0.055), (-0.38, front - 0.02, -1.0), bone, (0, 24, 0), 0.01, root)
        else:
            k = i if i < 4 else i - 5
            x = (-0.68 + k * 0.2) if i < 4 else (0.32 + k * 0.2)
            box((0.055, 0.03, 0.62), (x, front - 0.01, -1.0), bone, (0, 4 - i, 0), 0.01, root)
    box((0.2, 0.03, 0.9), (0.7, 0.05, -2.1), material("Ribbon", RED, 0.6), (4, 6, 0), 0.0, root)
    root.location = (0, 0, 2.25)
    root.rotation_euler = (math.radians(-8), math.radians(5), math.radians(24))
    return 5.0, 2.15


def gift():
    board = material("GiftBlack", (0.014, 0.013, 0.014), 0.4, bump=0.15, scale=80)
    silk = material("Silk", (0.60, 0.008, 0.014), 0.32, 0.1, bump=0.08, scale=14)
    box((2.7, 2.7, 1.9), (0, 0, 0.95), board, bevel=0.05)
    box((2.94, 2.94, 0.55), (0, 0, 2.05), board, bevel=0.06)
    for turn in (0, 90):
        box((0.5, 2.76, 1.92), (0, 0, 0.95), silk, (0, 0, turn), 0.02)
        box((0.5, 3.0, 0.57), (0, 0, 2.06), silk, (0, 0, turn), 0.03)
    # the bow: four loops and two tails, each a ribbon bent along a curve
    def ribbon(points, width):
        curve = bpy.data.curves.new("Ribbon", "CURVE")
        curve.dimensions = "3D"
        curve.extrude = width
        curve.bevel_depth = 0.02
        curve.resolution_u = 24
        spline = curve.splines.new("BEZIER")
        spline.bezier_points.add(len(points) - 1)
        for p, at in zip(spline.bezier_points, points):
            p.co = at
            p.handle_left_type = p.handle_right_type = "AUTO"
            p.tilt = 0
        ob = bpy.data.objects.new("Ribbon", curve)
        curve.materials.append(silk)
        bpy.context.collection.objects.link(ob)
        return ob

    for turn, lift in ((20, 0.0), (200, 0.0), (110, 0.1), (290, 0.1)):
        ob = ribbon([(0, 0, 0), (0.75, 0.55, 0), (1.35, 0.42, 0), (1.3, 0.05, 0), (0.7, -0.02, 0), (0, 0, 0)], 0.24)
        ob.location = (0, 0, 2.42 + lift)
        ob.rotation_euler = (math.radians(90), 0, math.radians(turn))
    for turn in (-62, 238):
        ob = ribbon([(0, 0.1, 0), (0.6, 0.3, 0), (1.05, 0.24, 0), (1.4, 0.3, 0)], 0.2)
        ob.location = (0, 0, 2.38)
        ob.rotation_euler = (math.radians(90), 0, math.radians(turn))
    ball(0.27, (0, 0, 2.62), silk, (1, 1, 0.85))
    return 4.9, 1.55


THINGS = {f.__name__: f for f in (pack_500, pack_1200, pack_3000, pack_8000, vip, more_emotes, mass_murderer, gift)}


def light(kind, at, look, color, power, size):
    data = bpy.data.lights.new("L", "AREA")
    data.energy, data.color, data.size = power, color, size
    ob = bpy.data.objects.new("L", data)
    bpy.context.collection.objects.link(ob)
    ob.location = at
    d = [look[i] - at[i] for i in range(3)]
    from mathutils import Vector

    ob.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler()
    return ob


def trim(path):
    """Cuts the picture to the thing itself, square, with a hair of room round it."""
    import numpy as np

    img = bpy.data.images.load(path)
    w, h = img.size
    px = np.array(img.pixels[:], np.float32).reshape(h, w, 4)
    ys, xs = np.where(px[..., 3] > 0.02)
    side = min(w, int(max(np.ptp(xs), np.ptp(ys)) * 1.04) + 2)
    x0 = int(np.clip((xs.min() + xs.max() - side) // 2, 0, w - side))
    y0 = int(np.clip((ys.min() + ys.max() - side) // 2, 0, h - side))
    cut = px[y0 : y0 + side, x0 : x0 + side]
    out = bpy.data.images.new("cut", side, side, alpha=True)
    out.pixels.foreach_set(cut.ravel())
    out.file_format = "PNG"
    out.filepath_raw = path
    out.save()


def render(name):
    global COIN_MESH
    COIN_MESH = None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    span, middle = THINGS[name]()
    look = (0, 0, middle)
    from mathutils import Vector

    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    bpy.context.collection.objects.link(cam)
    cam.data.lens = 85
    away = span * 85 / 36 * 1.06
    direction = Vector((0.16, -1.0, 0.56)).normalized()
    cam.location = Vector(look) + direction * away
    cam.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    light("key", (-5, -6, 8), look, (1.0, 0.94, 0.86), 900, 3.5)
    light("fill", (6, -7, 3), look, (0.72, 0.80, 1.0), 170, 5)
    light("rim", (4.5, 6, 4.5), look, (1.0, 0.07, 0.06), 1500, 2.5)
    light("rim", (-6, 5, 5), look, (0.85, 0.9, 1.0), 520, 2.0)
    world = bpy.data.worlds.new("W")
    scene.world = world
    world.use_nodes = True
    back = world.node_tree.nodes.get("Background") or world.node_tree.nodes.new("ShaderNodeBackground")
    back.inputs[0].default_value = (0.35, 0.36, 0.40, 1)
    back.inputs[1].default_value = 0.35
    scene.render.engine = "CYCLES"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type != "CPU"
        scene.cycles.device = "GPU"
    except Exception as err:
        print("[shop] on the processor:", err)
    scene.cycles.samples = 80
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = 512
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    scene.view_settings.exposure = 0.35
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    trim(scene.render.filepath)
    print("[shop]", name)


os.makedirs(OUT, exist_ok=True)
wanted = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
if wanted == ["trim"]:
    for thing in THINGS:
        trim(os.path.join(OUT, thing + ".png"))
    wanted = None
for thing in THINGS if wanted == [] else wanted or []:
    render(thing)
