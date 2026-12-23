"""The props of the student's bedroom (the death "Choked on a potato chip": cinema/shots/death_chip.py and its room,
maps/venues/sets/bedroom.py), in the set "Meeting" with the other furniture of rooms nobody walks in.

- CrispBag: a big foil bag of crisps, torn open, crumpled by the hand that has been in it all evening.
- HiddenCam: the little camera somebody hid on the bookshelf, its red light on.
- StudyDesk, StudyLamp, StudyBed, StudyShelf: a student's furniture."""

import math
import random

import bmesh
import bpy

import modelkit as mk
import propkit as pk
from common import srgb
from props import prop

BAG_W, BAG_D, BAG_H = 0.62, 0.3, 1.42  # half the bag's width, half its depth, its height


def _bag_ring(v):
    """Half width and half depth of the bag at a share v of its height: pinched at the foot, full in the middle, slack at the mouth."""
    foot = min(1.0, v / 0.2)
    foot = math.sin(foot * math.pi / 2)
    top = max(0.0, (v - 0.62) / 0.38)
    w = BAG_W * (0.93 + 0.07 * foot - 0.1 * top * top)
    d = BAG_D * (0.52 + 0.48 * foot - 0.12 * top)
    return w, d


def _bag_at(a, v, inset=0.0):
    """A place on the bag's skin: the angle a round it (0 = its right side, -90 = its front), a share v of its height."""
    w, d = _bag_ring(v)
    c, s = math.cos(a), math.sin(a)
    x = (w - inset) * math.copysign(abs(c) ** 0.62, c)
    y = (d - inset) * math.copysign(abs(s) ** 0.72, s)
    # creases: fans of folds running in from the two seams, and long dents down the slack upper half
    ends = max(0.0, 1 - v / 0.3) + max(0.0, (v - 0.6) / 0.4)
    fold = 0.022 * ends * math.sin(11 * a + 3.0 * math.sin(4 * v)) + 0.014 * math.sin(5 * a + 15 * v) * math.sin(7 * v + a)
    fold += 0.012 * math.sin(17 * v + 6 * math.cos(a) + 1.3)
    r = math.hypot(x, y) or 1.0
    x, y = x + fold * x / r, y + fold * y / r * 1.5
    z = BAG_H * v
    if v > 0.8:  # (the torn mouth: a bite out of its front edge)
        z += (v - 0.8) / 0.2 * (0.05 * math.sin(3 * a + 0.6) + 0.035 * math.sin(8 * a) - 0.12 * max(0.0, -s) ** 3)
    return x, y, z


def _on_front(x, z, out=0.01):
    """The bag's front skin at x, z (found by walking the ring): where its print lies."""
    v = max(0.0, min(1.0, z / BAG_H))
    best = min((abs(_bag_at(-math.pi * k / 180, v)[0] - x), k) for k in range(3, 178, 2))
    return (x, _bag_at(-math.pi * best[1] / 180, v)[1] - out, z)


def _printed(obj, out=0.012):
    """Lays a flat print (drawn in x and z) on the bag's front."""
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    turn = obj.matrix_world.copy()
    mats = list(obj.data.materials)
    bpy.data.objects.remove(obj)
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.transform(bm, matrix=turn, verts=bm.verts)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(2):
        long = [e for e in bm.edges if e.calc_length() > 0.09]
        if long:
            bmesh.ops.subdivide_edges(bm, edges=long, cuts=1)
    for v in bm.verts:
        v.co = _on_front(v.co.x, v.co.z, out)
    bm.to_mesh(me)
    bm.free()
    new = bpy.data.objects.new("Print", me)
    bpy.context.scene.collection.objects.link(new)
    return new


def _disc(name, x, z, rx, rz, mat, turn=0.0, bend=0.0, n=30):
    pts = []
    for k in range(n):
        a = math.tau * k / n
        px, pz = rx * math.cos(a), rz * math.sin(a) * (1 + bend * math.cos(2 * a))
        pts.append((x + px * math.cos(turn) - pz * math.sin(turn), z + px * math.sin(turn) + pz * math.cos(turn)))
    bm = bmesh.new()
    mid = bm.verts.new((x, 0, z))
    ring = [bm.verts.new((px, 0, pz)) for px, pz in pts]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        bm.faces.new((mid, a, b))
    return mk._obj_from_bm(name, bm, mat)


def crisp(name, mat, size=0.34, curl=0.5):
    """One crisp, curled like a saddle."""
    grid = []
    for j in range(8):
        row = []
        for i in range(8):
            u, v = i / 7 * 2 - 1, j / 7 * 2 - 1
            x = size * u * math.sqrt(max(0.0, 1 - v * v / 2))
            y = size * 0.84 * v * math.sqrt(max(0.0, 1 - u * u / 2))
            row.append((x, y, curl / size * 0.42 * (x * x - y * y)))
        grid.append(row)
    return mk.sheet(name, grid, mat, apart=0.014)


@prop("CrispBag", pivot="bottom", material="SmoothPlastic", collide=False, texture=1024, set="Meeting", exact=True)
def crisp_bag():
    """A big bag of crisps, torn open: red foil with a cream band and a crisp printed on it, silver inside, crisps at its mouth."""
    foil = mk.noisy("Cb_Foil", srgb(156, 14, 22), srgb(206, 30, 36), scale=5, roughness=0.24)
    silver = mk.noisy("Cb_Silver", srgb(150, 152, 160), srgb(214, 216, 224), scale=9, roughness=0.2)
    cream = pk.plastic("Cb_Cream", (244, 230, 196), 0.4)
    ink = pk.plastic("Cb_Ink", (120, 8, 16), 0.4)
    gold = mk.noisy("Cb_Gold", srgb(222, 164, 62), srgb(248, 208, 112), scale=10, roughness=0.6)
    brown = mk.noisy("Cb_Brown", srgb(186, 122, 40), srgb(214, 154, 62), scale=12, roughness=0.6)
    bm = bmesh.new()
    n, rows = 72, 34
    outer = [[bm.verts.new(_bag_at(math.tau * i / n, j / rows)) for i in range(n)] for j in range(rows + 1)]
    inner = [[bm.verts.new(_bag_at(math.tau * i / n, 1 - 0.36 * j / 8, inset=0.012 + 0.03 * j / 8)) for i in range(n)] for j in range(9)]
    for a, b in zip(outer, outer[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    last = [outer[-1]] + inner
    for a, b in zip(last, last[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])).material_index = 1
    bm.faces.new(outer[0])
    bm.faces.new(inner[-1]).material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    body = mk._obj_from_bm("Bag", bm, foil)
    body.data.materials.append(silver)
    mk.smooth(body)
    parts = [body]
    # its print: a cream band with the name, a big crisp under it
    band = _disc("Band", 0.0, 0.93, 0.5, 0.17, cream, turn=0.1)
    parts.append(_printed(band, 0.022))
    parts.append(_printed(pk.text("Name", "POTATO", 0.235, (0, 0, 0.965), ink, rot=(90, -6, 0)), 0.034))
    parts.append(_printed(pk.text("Name2", "CHIPS", 0.13, (0.03, 0, 0.835), ink, rot=(90, -6, 0)), 0.034))
    parts.append(_printed(_disc("Crisp1", -0.08, 0.46, 0.3, 0.22, brown, turn=0.35, bend=0.1), 0.018))
    parts.append(_printed(_disc("Crisp2", -0.08, 0.47, 0.27, 0.19, gold, turn=0.35, bend=0.1), 0.026))
    parts.append(_printed(_disc("Crisp3", 0.22, 0.34, 0.2, 0.15, brown, turn=-0.5, bend=0.14), 0.034))
    parts.append(_printed(_disc("Crisp4", 0.22, 0.35, 0.18, 0.13, gold, turn=-0.5, bend=0.14), 0.042))
    parts.append(_printed(pk.text("Kana", "コンソメ味", 0.1, (0.0, 0, 0.16), cream, rot=(90, 0, 0)), 0.014))
    rng = random.Random(4)
    for k in range(12):
        c = crisp(f"In{k}", gold if k % 3 else brown, 0.2 + 0.05 * rng.random())
        c.location = (rng.uniform(-0.34, 0.34), rng.uniform(-0.1, 0.1), 1.13 + 0.03 * k)
        c.rotation_euler = [rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9), rng.uniform(0, 6)]
        parts.append(c)
    return parts, []


@prop("HiddenCam", pivot="bottom", material="SmoothPlastic", collide=False, texture=512, set="Meeting", exact=True)
def hidden_cam():
    """A hidden camera: a black body the size of a matchbox on a clip foot, a round lens with its rings and its glass, a stub of
    aerial, a red light."""
    black = pk.plastic("Hc_Black", (28, 28, 32), 0.45)
    edge = pk.plastic("Hc_Edge", (58, 60, 66), 0.4)
    steel = pk.metal("Hc_Steel", (150, 154, 162), (190, 194, 202), rough=0.25, metallic=0.6, scale=6)
    glass = mk.noisy("Hc_Glass", srgb(16, 24, 52), srgb(60, 84, 140), scale=3, roughness=0.05)
    red = pk.plastic("Hc_Red", (255, 40, 40), 0.3)
    white = pk.plastic("Hc_White", (214, 216, 220), 0.5)
    parts = [pk.rounded("Body", (0.62, 0.4, 0.5), (0, 0, 0.42), black, r=0.06),
             pk.rounded("Plate", (0.56, 0.04, 0.44), (0, -0.2, 0.42), edge, r=0.015),
             pk.rounded("Foot", (0.44, 0.4, 0.06), (0, 0, 0.03), black, r=0.02),
             mk.cylinder("Neck", 0.07, 0.14, (0, 0, 0.12), mat=steel, verts=16)]
    for r, y, mat in ((0.185, -0.25, black), (0.16, -0.29, steel), (0.135, -0.3, black)):
        parts.append(mk.cylinder(f"Ring{r}", r, 0.1, (-0.06, y, 0.44), rot=(90, 0, 0), mat=mat, verts=32, bevel=0.012))
    parts.append(mk.sphere("Lens", 0.105, (-0.06, -0.325, 0.44), scale=(1, 0.42, 1), mat=glass, segments=24, rings=14))
    parts.append(mk.sphere("Glint", 0.022, (-0.095, -0.366, 0.485), scale=(1, 0.4, 1), mat=white, segments=10, rings=6))
    parts.append(mk.sphere("Light", 0.036, (0.2, -0.225, 0.56), mat=red, segments=14, rings=8))
    parts.append(pk.text("Tag", "REC", 0.07, (0.2, -0.225, 0.47), white))
    parts.append(mk.tube("Aerial", (0.22, 0.1, 0.66), (0.3, 0.14, 1.12), 0.018, mat=black, verts=8))
    parts.append(mk.sphere("Tip", 0.034, (0.3, 0.14, 1.12), mat=black, segments=10, rings=6))
    for k in range(5):
        parts.append(mk.box(f"Vent{k}", (0.02, 0.24, 0.03), (0.315, 0.0, 0.3 + 0.06 * k), mat=edge))
    return parts, []


@prop("StudyDesk", pivot="bottom", material="WoodPlanks", collide=False, texture=1024, set="Meeting", exact=True)
def study_desk():
    """A student's desk: a pale top with rounded edges on steel legs, a chest of drawers under one end, a rail under the back; the
    knee side is open (-Y is the side they sit on)."""
    top = mk.wood("Sd_Top", srgb(206, 160, 104), srgb(164, 114, 66), scale=3)
    front = mk.wood("Sd_Front", srgb(190, 142, 88), srgb(150, 102, 58), scale=4)
    white = pk.paint("Sd_White", (214, 212, 204), 0.5, wear=8)
    steel = pk.metal("Sd_Steel", (70, 72, 78), (104, 106, 114), rough=0.4, metallic=0.5)
    pull = pk.metal("Sd_Pull", (170, 172, 178), (206, 208, 214), rough=0.25, metallic=0.8)
    parts = [pk.rounded("Top", (6.4, 2.7, 0.18), (0, 0, 2.61), top, r=0.05),
             pk.rounded("Chest", (1.5, 2.3, 2.3), (2.3, 0.05, 1.3), white, r=0.05)]
    for x in (-3.0, 3.0):
        for y in (-1.15, 1.15):
            if x < 0 or y > 5:
                parts.append(mk.cylinder(f"Leg{x}{y}", 0.075, 2.5, (x, y, 1.27), mat=steel, verts=16))
                parts.append(mk.cylinder(f"Foot{x}{y}", 0.11, 0.06, (x, y, 0.03), mat=steel, verts=16))
    parts.append(mk.tube("Bar", (-3.0, -1.15, 0.5), (-3.0, 1.15, 0.5), 0.05, mat=steel, verts=12))
    parts.append(pk.rounded("Rail", (4.5, 0.12, 0.7), (-0.7, 1.12, 2.15), front, r=0.03))
    for k, (z, h) in enumerate(((2.06, 0.6), (1.4, 0.6), (0.62, 0.86))):
        parts.append(pk.rounded(f"Drawer{k}", (1.36, 0.08, h), (2.3, -1.12, z), front, r=0.03))
        parts.append(pk.rounded(f"Pull{k}", (0.5, 0.08, 0.07), (2.3, -1.2, z + h / 2 - 0.16), pull, r=0.025))
    for x in (1.75, 2.85):
        for y in (-0.85, 0.95):
            parts.append(mk.cylinder(f"Glide{x}{y}", 0.1, 0.16, (x, y, 0.08), mat=steel, verts=14))
    return parts, []


@prop("StudyLamp", pivot="bottom", material="SmoothPlastic", collide=False, texture=512, set="Meeting", exact=True)
def study_lamp():
    """A jointed desk lamp: a round foot, two arms with their springs, a bell shade tipped down (it reaches to -Y), a white bulb."""
    red = pk.paint("Sl_Enamel", (170, 26, 32), 0.3, wear=6)
    steel = pk.metal("Sl_Steel", (150, 152, 160), (196, 198, 206), rough=0.28, metallic=0.8)
    dark = pk.plastic("Sl_Dark", (30, 30, 34), 0.5)
    inside = pk.plastic("Sl_Inside", (250, 244, 228), 0.5)
    elbow, wrist = (0, 0.52, 1.35), (0, -0.62, 2.12)
    parts = [mk.lathe("Foot", [(0, 0), (0.48, 0), (0.5, 0.04), (0.46, 0.1), (0.12, 0.14), (0.1, 0.22), (0, 0.22)], mat=red, segments=40)]
    for sx in (-0.07, 0.07):
        parts.append(mk.tube("Lower", (sx, 0, 0.2), (sx, elbow[1], elbow[2]), 0.028, mat=steel, verts=10))
        parts.append(mk.tube("Upper", (sx, elbow[1], elbow[2]), (sx, wrist[1], wrist[2]), 0.028, mat=steel, verts=10))
    for name, at in (("Base", (0, 0, 0.22)), ("Elbow", elbow), ("Wrist", wrist)):
        parts.append(mk.cylinder(name, 0.09, 0.24, at, rot=(0, 90, 0), mat=dark, verts=18, bevel=0.015))
    parts.append(pk.coil("Spring", (0, 0.05, 0.32), (0, 0.34, 0.98), 14, 0.04, 0.01, steel))
    parts.append(pk.coil("Spring2", (0, 0.42, 1.44), (0, -0.12, 1.8), 14, 0.04, 0.01, steel))
    shade = [mk.lathe("Shade", [(0.0, 0.42), (0.12, 0.42), (0.15, 0.34), (0.2, 0.18), (0.4, -0.12), (0.46, -0.28)], mat=red, segments=40, caps=False),
             mk.lathe("Lining", [(0.45, -0.28), (0.385, -0.12), (0.18, 0.16), (0.0, 0.2)], mat=inside, segments=40, caps=False),
             mk.lathe("Lining2", [(0.0, 0.2), (0.18, 0.16), (0.385, -0.12), (0.45, -0.28)], mat=inside, segments=40, caps=False),
             mk.sphere("Bulb", 0.16, (0, 0, -0.04), mat=inside, segments=20, rings=12),
             mk.cylinder("Knob", 0.05, 0.1, (0, 0, 0.46), mat=dark, verts=14)]
    from mathutils import Matrix

    put = Matrix.Translation((0, wrist[1] - 0.2, wrist[2] - 0.06)) @ Matrix.Rotation(math.radians(-22), 4, "X")
    bpy.context.view_layer.update()
    for obj in shade:
        obj.matrix_world = put @ obj.matrix_world
    return parts + shade, []


@prop("StudyBed", pivot="bottom", material="Fabric", collide=False, texture=1024, set="Meeting", exact=True)
def study_bed():
    """A single bed, slept in and not made: a pine frame, a mattress, a duvet thrown back in folds, a dented pillow (its head at -X)."""
    pine = mk.wood("Bd_Pine", srgb(176, 124, 74), srgb(130, 84, 46), scale=3)
    sheet = mk.noisy("Bd_Sheet", srgb(206, 206, 210), srgb(228, 228, 232), scale=30, roughness=0.95)
    duvet = mk.noisy("Bd_Duvet", srgb(38, 58, 98), srgb(54, 78, 124), scale=26, roughness=0.95)
    under = mk.noisy("Bd_Under", srgb(150, 164, 190), srgb(176, 188, 212), scale=26, roughness=0.95)
    long, wide = 7.6, 3.7
    parts = [pk.rounded("Mattress", (long - 0.3, wide - 0.2, 0.75), (0, 0, 1.2), sheet, r=0.16),
             pk.rounded("Head", (0.22, wide + 0.1, 3.0), (-long / 2, 0, 1.6), pine, r=0.06),
             pk.rounded("FootEnd", (0.22, wide + 0.1, 1.7), (long / 2, 0, 1.0), pine, r=0.06)]
    for y in (-1, 1):
        parts.append(pk.rounded(f"Side{y}", (long, 0.16, 0.6), (0, y * (wide / 2 - 0.02), 0.86), pine, r=0.04))
        for x in (-1, 1):
            parts.append(pk.rounded(f"Post{x}{y}", (0.3, 0.3, 0.7), (x * long / 2, y * (wide / 2 - 0.1), 0.35), pine, r=0.05))
    # the pillow: a cushion with a head's dent in it
    bm = bmesh.new()
    n = 22
    for flip in (1, -1):
        rows = []
        for j in range(n + 1):
            row = []
            for i in range(n + 1):
                u, v = i / n * 2 - 1, j / n * 2 - 1
                fat = max(0.0, (1 - abs(u) ** 3.2) * (1 - abs(v) ** 3.2)) ** 0.5
                z = flip * 0.27 * fat
                if flip > 0:
                    z -= 0.17 * math.exp(-((u + 0.1) ** 2 + v ** 2) * 4) - 0.012 * math.sin(9 * u + 5 * v)
                row.append(bm.verts.new((-long / 2 + 1.05 + 0.75 * u * (1 - 0.06 * v * v), 0.1 + 1.25 * v * (1 - 0.05 * u * u), 1.78 + z)))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.004)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    parts.append(mk.smooth(mk._obj_from_bm("Pillow", bm, sheet)))
    # the duvet: over the bed from the middle down, its near corner thrown back, hanging over the side that shows (-Y)
    bm = bmesh.new()
    nx, ny = 46, 40
    grid = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            edge = -1.5 + 0.9 * math.sin(2.4 * v + 0.4) * (1 - v)
            x = edge + (long / 2 - 0.12 - edge) * u
            y = -wide / 2 - 0.34 + (wide + 0.5) * v
            side = max(0.0, 1 - v / 0.13)
            z = 1.86 + 0.1 * math.sin(3.1 * x + 2.2 * y) * math.sin(1.7 * y - x) + 0.07 * math.sin(6.3 * y + 2.5 * x) + 0.04 * math.sin(11 * x - 4 * y)
            z += 0.2 * math.exp(-(u / 0.07) ** 2)  # (the rolled edge)
            z -= 1.0 * side ** 1.3 * (0.8 + 0.2 * math.sin(5 * x))
            y -= 0.07 * side * math.sin(7 * x + 1)
            row.append((x, y, z))
        grid.append(row)
    for flip, drop in ((False, 0.0), (True, 0.1)):
        verts = [[bm.verts.new((x, y, z - drop)) for x, y, z in row] for row in grid]
        for j in range(ny):
            for i in range(nx):
                quad = (verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i])
                f = bm.faces.new(quad[::-1] if flip else quad)
                f.material_index = 1 if flip or i < 4 else 0
        if not flip:
            first = verts
    for j in range(ny):
        bm.faces.new((first[j][0], first[j + 1][0], verts[j + 1][0], verts[j][0])).material_index = 1
    for i in range(nx):
        bm.faces.new((first[0][i], verts[0][i], verts[0][i + 1], first[0][i + 1])).material_index = 1
    obj = mk._obj_from_bm("Duvet", bm, duvet)
    obj.data.materials.append(under)
    parts.append(mk.smooth(obj))
    return parts, []


@prop("StudyShelf", pivot="bottom", material="WoodPlanks", collide=False, texture=1024, set="Meeting", exact=True)
def study_shelf():
    """A low wide bookcase, chest high, a student's: textbooks, rows of comics, box files, a globe-less clutter; its top is clear
    (what stands on it is the room's). Its front is -Y."""
    rng = random.Random(23)
    pine = mk.wood("Ss_Pine", srgb(196, 148, 94), srgb(150, 102, 58), scale=3)
    back = mk.wood("Ss_Back", srgb(120, 80, 46), srgb(90, 58, 32), scale=3)
    page = pk.plastic("Ss_Page", (230, 224, 206), 0.8)
    colours = [(140, 24, 30), (34, 64, 120), (28, 92, 70), (222, 178, 60), (226, 222, 210), (44, 44, 52), (196, 96, 40), (92, 60, 120),
               (60, 130, 160)]
    mats = [mk.noisy(f"Ss_Book{k}", srgb(*c), srgb(*[min(255, int(v * 1.2 + 8)) for v in c]), scale=14, roughness=0.6) for k, c in enumerate(colours)]
    w, d, h = 5.6, 1.3, 4.5
    parts = [pk.rounded("TopB", (w + 0.16, d + 0.1, 0.16), (0, 0, h - 0.08), pine, r=0.04),
             mk.box("BackB", (w, 0.06, h - 0.2), (0, d / 2 - 0.05, h / 2), mat=back)]
    for x in (-w / 2 + 0.07, 0.35, w / 2 - 0.07):
        parts.append(pk.rounded(f"Up{x}", (0.14, d, h - 0.14), (x, 0, h / 2 - 0.06), pine, r=0.025))
    floors = (0.22, 1.62, 3.0)
    for z in floors:
        parts.append(pk.rounded(f"Shelf{z}", (w - 0.1, d - 0.04, 0.12), (0, 0.01, z - 0.06), pine, r=0.02))
    for si, z in enumerate(floors):
        for x0, x1 in ((-w / 2 + 0.16, 0.26), (0.44, w / 2 - 0.16)):
            x = x0
            series = rng.random() < 0.45
            kind = rng.randrange(len(mats))
            while x < x1 - 0.1:
                if series:
                    t, tall, deep, mat = 0.13, 0.84, 0.62, mats[kind]
                else:
                    t, tall, deep, mat = rng.uniform(0.12, 0.3), rng.uniform(0.84, 1.16), rng.uniform(0.66, 0.9), rng.choice(mats)
                if x + t > x1 or rng.random() < 0.012:
                    break
                y = -d / 2 + 0.16 + deep / 2 + rng.uniform(0, 0.05)
                tip = rng.choice((0, 0, 0, 5)) if not series else 0
                parts.append(mk.box("Book", (t - 0.012, deep, tall), (x + t / 2, y, z + tall / 2), rot=(0, tip, 0), mat=mat, bevel=0.012, segments=1))
                parts.append(mk.box("Leaf", (t - 0.05, deep - 0.05, 0.02), (x + t / 2, y + 0.02, z + tall + 0.002), rot=(0, tip, 0), mat=page))
                if rng.random() < 0.7:
                    parts.append(mk.box("Tag", (t * 0.7, 0.012, 0.12), (x + t / 2, y - deep / 2 - 0.004, z + tall * 0.72), mat=page))
                x += t + (0.05 if tip else 0.0)
                if not series and rng.random() < 0.1:
                    series, kind = True, rng.randrange(len(mats))
    return parts, []
