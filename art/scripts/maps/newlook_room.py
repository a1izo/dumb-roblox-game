"""One lit room in the surfaces the game has now ("now") or in newlook.py's ("new"), for the owner's before and after.
    blender -b --factory-startup --python art/scripts/maps/newlook_room.py -- now|new NEWDIR out.png"""

import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
which, new, out = sys.argv[sys.argv.index("--") + 1:][:3]
now = os.path.join(HERE, "art", "export", "textures", "maps")
STUDS = {"CarpetRed": 12, "CarpetTileBlue": 7, "PlasterLight": 10, "PlasterDark": 10, "MarbleBlack": 16, "Fabric": 2, "FabricRed": 2,
         "Leather": 2}
bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")

    def tex(kind):
        for folder, end in (((new, "png"),) if which == "new" else ()) + ((now, "jpg"),):
            path = os.path.join(folder, f"{name}_{kind}.{end}")
            if os.path.exists(path):
                node = nodes.new("ShaderNodeTexImage")
                node.image = bpy.data.images.load(path)
                if kind != "color":
                    node.image.colorspace_settings.name = "Non-Color"
                return node
        return None

    links.new(tex("color").outputs[0], shader.inputs["Base Color"])
    links.new(tex("rough").outputs[0], shader.inputs["Roughness"])
    bump = nodes.new("ShaderNodeNormalMap")
    links.new(tex("normal").outputs[0], bump.inputs["Color"])
    links.new(bump.outputs[0], shader.inputs["Normal"])
    metal = tex("metal")
    if metal:
        links.new(metal.outputs[0], shader.inputs["Metallic"])
    return m


def box(name, at, size, mat, bevel=0.03):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new("b", "BEVEL")
        mod.width, mod.segments = bevel, 3
        bpy.ops.object.modifier_apply(modifier="b")
    wrap(o, mat)


def wrap(o, mat):
    """Box-projected, one repeat per STUDS, the way the map kit lays them."""
    studs = STUDS.get(mat, 4)
    mesh = o.data
    if not mesh.uv_layers:
        mesh.uv_layers.new()
    uv = mesh.uv_layers.active.data
    for poly in mesh.polygons:
        n = [abs(c) for c in poly.normal]
        axis = n.index(max(n))
        for i in poly.loop_indices:
            p = o.matrix_world @ mesh.vertices[mesh.loops[i].vertex_index].co
            uv[i].uv = ((p.y, p.z), (p.x, p.z), (p.x, p.y))[axis][0] / studs, ((p.y, p.z), (p.x, p.z), (p.x, p.y))[axis][1] / studs
        poly.use_smooth = False
    mesh.materials.append(material(mat))


def ball(at, r, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=at)
    o = bpy.context.object
    around = 2 * math.pi * r / STUDS.get(mat, 4)
    for d in o.data.uv_layers.active.data:
        d.uv = (d.uv[0] * around, d.uv[1] * around / 2)
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material(mat))


def pole(at, r, h, mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=h, location=at)
    o = bpy.context.object
    for poly in o.data.polygons:
        for i in poly.loop_indices:
            d = o.data.uv_layers.active.data[i]
            if len(poly.vertices) == 4:
                d.uv = (d.uv[0] * 2 * math.pi * r / 4, d.uv[1] * 2 * h / 4)
    bpy.ops.object.shade_auto_smooth()
    o.data.materials.append(material(mat))


box("floor", (-4.5, 0, -0.1), (11, 18, 0.2), "CarpetRed", 0)
box("tiles", (6.5, 0, -0.1), (11, 18, 0.2), "CarpetTileBlue", 0)
box("wall", (-4.5, 5, 5), (11, 0.2, 10), "PlasterLight", 0)
box("wall2", (6.5, 5, 5), (11, 0.2, 10), "PlasterDark", 0)
box("skirt", (1, 4.8, 0.4), (22, 0.2, 0.8), "BlackTrim")
box("slab", (1, 2.6, 0.9), (13, 2.6, 1.8), "MarbleBlack", 0.05)
for x, name in ((-4, "Gold"), (-1.6, "Brass"), (0.8, "Steel"), (3.2, "DarkMetal"), (5.6, "Leather")):
    ball((x, 2.5, 2.7), 0.9, name)
pole((8.6, 3.6, 5), 0.35, 10, "Brass")
pole((-7.6, 3.6, 5), 0.35, 10, "Steel")
box("seat", (-3.4, -1.2, 0.6), (3.2, 2.2, 1.2), "FabricRed", 0.16)
box("seat2", (1.0, -1.2, 0.6), (3.2, 2.2, 1.2), "Leather", 0.16)
box("seat3", (5.4, -1.2, 0.6), (3.2, 2.2, 1.2), "Fabric", 0.16)

for at, power, size, col in (((-5, -3, 8.5), 520, 1.4, (1, 0.86, 0.68)), ((6, -1, 8.5), 520, 1.4, (1, 0.9, 0.78)),
                             ((1, -9, 6), 220, 5, (0.7, 0.8, 1))):
    light = bpy.data.lights.new("l", "AREA")
    light.energy, light.size, light.color = power, size, col
    o = bpy.data.objects.new("l", light)
    o.location = at
    o.rotation_euler = (math.radians(55) if at[1] == -9 else math.radians(18), 0, 0)
    bpy.context.collection.objects.link(o)
world = bpy.data.worlds.new("w")
bpy.context.scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.06, 0.08, 1)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
cam.location, cam.rotation_euler, cam.data.lens = (0.7, -11.5, 6.2), (math.radians(71), 0, 0), 30
bpy.context.collection.objects.link(cam)
scene = bpy.context.scene
scene.camera = cam
scene.render.engine = "CYCLES"
scene.cycles.samples, scene.cycles.use_denoising = 24, True
scene.render.resolution_x, scene.render.resolution_y = 1500, 860
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
