"""A quick look at props before they are baked: builds the named ones in an empty scene, in a row, front and back, and renders
them with their unbaked materials (about 10 s; the bake alone takes minutes for a dozen).

    blender -b --factory-startup --python art/scripts/look_props.py -- out.png Whiteboard PinBoard [--back] [--turn 25] [--one]
"""

import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import modelkit as mk  # noqa: E402
import props  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
turn = float(args[args.index("--turn") + 1]) if "--turn" in args else 22.0
keys = [a for i, a in enumerate(args[1:], 1) if not a.startswith("--") and args[i - 1] != "--turn"]
common.clear_scene()
x = 0.0
tall = 0.0
for key in keys:
    mk.new_build()
    built = props.BUILDERS[key]["build"]()
    objs = list(built[0]) + list(built[1])
    bpy.context.view_layer.update()
    corners = [o.matrix_world @ v for o in objs for v in (__import__("mathutils").Vector(c) for c in o.bound_box)]
    lo = [min(c[i] for c in corners) for i in range(3)]
    hi = [max(c[i] for c in corners) for i in range(3)]
    print(f"[look] {key}: size {hi[0]-lo[0]:.3f} x {hi[1]-lo[1]:.3f} x {hi[2]-lo[2]:.3f}  parts {len(objs)}")
    for o in objs:  # (shaded as the bake will: hard corners stay hard)
        if o.type == "MESH" and o.data.users == 1:
            mk.auto_smooth(o)
    root = bpy.data.objects.new("Root" + key, None)
    bpy.context.scene.collection.objects.link(root)
    for o in objs:
        o.parent = root
    root.rotation_euler.z = math.pi if "--back" in args else 0.0
    w = hi[0] - lo[0]
    mid = (lo[0] + hi[0]) / 2
    root.location = (x + w / 2 - (mid if "--back" not in args else -mid), 0, -lo[2])
    x += w + 1.0
    tall = max(tall, hi[2] - lo[2])
wide = x - 1.0
floor = mk.box("Floor", (wide * 6 + 60, wide * 6 + 60, 0.1), (wide / 2, 0, -0.05), mat=mk.flat("Floor_Matte", (0.16, 0.16, 0.17), 0.9))
scene = bpy.context.scene
cam_data = bpy.data.cameras.new("Look")
cam_data.lens = 50
cam = bpy.data.objects.new("Look", cam_data)
scene.collection.objects.link(cam)
aspect = 1.9
need = max(wide * 1.12, tall * aspect * 1.12)
dist = need / 2 / math.tan(cam_data.angle / 2) + 1.5
a = math.radians(turn)
from mathutils import Vector  # noqa: E402

target = Vector((wide / 2, 0, tall * 0.48))
cam.location = target + Vector((math.sin(a) * dist, -math.cos(a) * dist, tall * 0.25))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
for at, power, size in (((-0.6, -1.0, 1.4), 900, 6), ((0.9, -0.8, 0.8), 350, 8), ((0.2, 1.0, 1.2), 500, 6)):
    lamp = bpy.data.lights.new("L", "AREA")
    lamp.energy = power * (dist / 12) ** 2
    lamp.size = size
    o = bpy.data.objects.new("L", lamp)
    scene.collection.objects.link(o)
    o.location = target + Vector(at) * dist * 0.8
    o.rotation_euler = (target - o.location).to_track_quat("-Z", "Y").to_euler()
world = bpy.data.worlds.new("W")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.3, 0.32, 0.36, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
scene.world = world
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 1500, int(1500 / aspect)
scene.eevee.taa_render_samples = 24
scene.view_settings.view_transform = "Standard"
scene.render.filepath = os.path.abspath(args[0])
bpy.ops.render.render(write_still=True)
