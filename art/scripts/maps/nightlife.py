"""Tokyo's painted sheets (the 2026-12 overhaul): what a street at night shows instead of flat panes and blank walls.

- WindowRooms.jpg: sixteen little rooms, built and lit here and seen through their windows (4 x 4). The game makes the
  picture give off its own light (SurfaceAppearance.EmissiveMaskContent, set once in Studio after an import), so a lit
  window is a room with a lamp in it, never a white rectangle.
- ShutterArt.jpg and its normal map: nine painted roll shutters (3 x 3), slats and all.
- BlossomCard.png: a spray of cherry blossom cut out on nothing (props_tokyo_trees hangs hundreds of them in a tree; the
  game shows it through a SurfaceAppearance with AlphaMode Transparency, set once in Studio after an import).
- WallArt.jpg: four long street murals (one above another), for the walls under the expressway and the viaduct.

The rules of prints.py hold here too: invented names, the Japanese says what it means, no real brand, nobody's face,
nothing about alcohol, tobacco or gambling, no red.

    blender -b --factory-startup --python art/scripts/maps/nightlife.py [-- rooms shutters walls]
"""

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import common  # noqa: E402
from maps import prints, scanlib  # noqa: E402

SIZE = 1024
SLATS = 26  # slats up one shutter

# Which rooms of the sheet a window may show, by its look (buildings.room_light).
WARM = (0, 1, 2, 3, 4, 12, 15)
COOL = (6, 8, 9, 10, 11, 13)
CURTAIN = (4, 5, 7, 15, 1)


def room_cell(index, w, h):
    """The part of WindowRooms a window w by h studs shows of room `index`: (u0, v0, u1, v1), its proportions kept."""
    col, row = index % 4, 3 - index // 4
    k = 0.485 / max(w, h)
    cu, cv = (col + 0.5) / 4, (row + 0.5) / 4
    return cu - w * k / 4, cv - h * k / 4, cu + w * k / 4, cv + h * k / 4


def shutter_cell(index):
    col, row = index % 3, 2 - index // 3
    return col / 3 + 0.002, row / 3 + 0.002, (col + 1) / 3 - 0.002, (row + 1) / 3 - 0.002


def screen_cell(index):
    col, row = index % 2, 3 - index // 2
    return col / 2 + 0.004, row / 4 + 0.004, (col + 1) / 2 - 0.004, (row + 1) / 4 - 0.004


def board_cell(index):
    """BoardArt's cells lie as ScreenArt's do: two across, four down, each twice as wide as high."""
    return screen_cell(index)


def wall_cell(index):
    row = 3 - index
    return 0.002, row / 4 + 0.002, 0.998, (row + 1) / 4 - 0.002


# The rooms ----------------------------------------------------------------------------------------------

W, H, D = 7.0, 7.0, 7.0  # a room: across, up, deep (its window side open, at y = 0)


class Room:
    def __init__(self, wall, floor=(96, 66, 44), ceiling=(214, 206, 192), side=None):
        self.scene = bpy.data.scenes.new("Room")
        self.mats = {}
        side = side or tuple(int(c * 0.92) for c in wall)
        self.box((0, D + 0.1, H / 2), (W, 0.2, H), wall)
        self.box((-W / 2 - 0.1, D / 2, H / 2), (0.2, D, H), side)
        self.box((W / 2 + 0.1, D / 2, H / 2), (0.2, D, H), side)
        self.box((0, D / 2, -0.1), (W, D, 0.2), floor)
        self.box((0, D / 2, H + 0.1), (W, D, 0.2), ceiling)

    def mat(self, rgb, glow=0.0):
        key = (rgb, glow)
        if key in self.mats:
            return self.mats[key]
        m = bpy.data.materials.new("Room")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*common.srgb(*rgb), 1)
        b.inputs["Roughness"].default_value = 0.65
        if glow:
            b.inputs["Emission Color"].default_value = (*common.srgb(*rgb), 1)
            b.inputs["Emission Strength"].default_value = glow
        self.mats[key] = m
        return m

    def mesh(self, verts, faces, rgb, glow=0.0):
        me = bpy.data.meshes.new("R")
        me.from_pydata(verts, [], faces)
        me.materials.append(self.mat(rgb, glow))
        self.scene.collection.objects.link(bpy.data.objects.new("R", me))

    def box(self, c, s, rgb, glow=0.0, turn=0.0):
        ca, sa = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        v = []
        for dx in (-0.5, 0.5):
            for dy in (-0.5, 0.5):
                for dz in (-0.5, 0.5):
                    x, y = dx * s[0], dy * s[1]
                    v.append((c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, c[2] + dz * s[2]))
        self.mesh(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], rgb, glow)

    def ball(self, c, r, rgb, glow=0.0, squash=1.0):
        v, f = [], []
        n, m = 16, 10
        for i in range(m + 1):
            a = math.pi * i / m
            for k in range(n):
                b = math.tau * k / n
                v.append((c[0] + r * math.sin(a) * math.cos(b), c[1] + r * math.sin(a) * math.sin(b), c[2] + r * squash * math.cos(a)))
        for i in range(m):
            for k in range(n):
                f.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
        self.mesh(v, f, rgb, glow)

    def lamp(self, at, rgb, watts, size=0.5):
        d = bpy.data.lights.new("L", "POINT")
        d.energy, d.color, d.shadow_soft_size = watts, common.srgb(*rgb), size
        o = bpy.data.objects.new("L", d)
        o.location = at
        self.scene.collection.objects.link(o)

    def plant(self, x, y, z, r, rng, rgb=(46, 84, 44)):
        self.box((x, y, z + r * 0.4), (r * 0.8, r * 0.8, r * 0.8), (150, 120, 96))
        for k in range(26):
            a, up, long = rng.uniform(0, math.tau), rng.uniform(0.5, 1.4), r * rng.uniform(1.2, 2.2)
            d = (math.cos(a) * math.cos(up), math.sin(a) * math.cos(up), math.sin(up))
            s = (-math.sin(a) * r * 0.22, math.cos(a) * r * 0.22, 0)
            p = (x, y, z + r * 0.8)
            m = tuple(p[i] + d[i] * long * 0.6 for i in range(3))
            t = tuple(p[i] + d[i] * long - (0.15 * long if i == 2 else 0) for i in range(3))
            self.mesh([p, tuple(m[i] + s[i] for i in range(3)), t, tuple(m[i] - s[i] for i in range(3))], [(0, 1, 2, 3)], rgb)

    def curtain(self, x0, x1, rgb, y=0.35, z0=0.0, z1=H, folds=1.1):
        n = max(8, int((x1 - x0) * 14))
        v = []
        for k in range(n + 1):
            x = x0 + (x1 - x0) * k / n
            yy = y + 0.13 * math.sin(x * folds * math.tau) + 0.05 * math.sin(x * 9.1)
            v += [(x, yy, z0), (x, yy, z1)]
        self.mesh(v, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n)], rgb)

    def books(self, x0, x1, y, z, h, rng, tones):
        x = x0
        while x < x1 - 0.12:
            w = rng.uniform(0.1, 0.24)
            hh = h * rng.uniform(0.7, 0.97)
            if rng.random() < 0.9:
                self.box((x + w / 2, y, z + hh / 2), (w * 0.94, 0.5, hh), rng.choice(tones))
            x += w

    def shelves(self, x0, x1, z0, z1, rows, rng, wood=(92, 60, 38), tones=None, y=D - 0.35):
        tones = tones or [(150, 60, 50), (60, 84, 110), (190, 170, 120), (70, 100, 76), (210, 200, 184), (110, 74, 96)]
        self.box(((x0 + x1) / 2, y + 0.3, (z0 + z1) / 2), (x1 - x0, 0.06, z1 - z0), tuple(int(c * 0.7) for c in wood))
        for x in (x0, x1):
            self.box((x, y, (z0 + z1) / 2), (0.12, 0.7, z1 - z0), wood)
        for k in range(rows + 1):
            z = z0 + (z1 - z0) * k / rows
            self.box(((x0 + x1) / 2, y, z), (x1 - x0, 0.7, 0.1), wood)
            if k < rows:
                self.books(x0 + 0.12, x1 - 0.12, y, z + 0.05, (z1 - z0) / rows - 0.12, rng, tones)

    def render(self, px, path):
        sc = self.scene
        d = bpy.data.cameras.new("C")
        # Straight on, from out over the street a little below the room's middle: the ceiling shows as it does from there.
        dist = 9.5
        d.lens_unit, d.sensor_width = "MILLIMETERS", 36.0
        d.lens = 36.0 * dist / W
        cam = bpy.data.objects.new("C", d)
        cam.location = (0, -dist, H / 2 - 1.8)
        cam.rotation_euler = (math.radians(90), 0, 0)
        d.shift_y = 1.8 / W
        sc.collection.objects.link(cam)
        sc.camera = cam
        sc.render.engine = "CYCLES"
        sc.cycles.samples = 160
        sc.cycles.use_denoising = True
        sc.render.resolution_x = sc.render.resolution_y = px
        sc.view_settings.view_transform = "AgX"
        sc.world = bpy.data.worlds.new("W")
        sc.world.use_nodes = True
        sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.006, 0.014, 1)
        sc.render.filepath = path
        sc.render.image_settings.file_format = "PNG"
        bpy.ops.render.render(write_still=True, scene=sc.name)
        img = bpy.data.images.load(path, check_existing=False)
        buf = np.empty(px * px * 4, dtype=np.float32)
        img.pixels.foreach_get(buf)
        bpy.data.images.remove(img)
        os.remove(path)
        bpy.data.scenes.remove(sc)
        return buf.reshape(px, px, 4)[..., :3]


BULB, TUBE = (255, 190, 120), (214, 232, 255)


def _office(rng, wall=(170, 180, 188), dim=1.0, desks=True):
    r = Room(wall, (82, 88, 96), (196, 202, 208))
    for x in (-1.8, 1.8):
        for y in (1.8, 5.0):
            r.box((x, y, H - 0.03), (1.9, 1.3, 0.05), (226, 238, 255), 5.0 * dim)
    r.lamp((0, 3.0, H - 1.2), TUBE, 260 * dim, 1.2)
    if desks:
        for x in (-2.1, 0.2, 2.4):
            r.box((x, 2.6, 1.2), (1.9, 1.2, 0.1), (190, 184, 172))
            r.box((x, 3.15, 1.6), (2.0, 0.08, 1.4), (120, 130, 142))
            r.box((x, 2.7, 1.85), (0.9, 0.08, 0.6), (22, 24, 30))
            r.box((x + 0.05, 2.0, 1.2), (0.7, 0.2, 1.5), (40, 44, 54))
    return r


def room(index):
    rng = random.Random(100 + index)
    if index == 0:  # a sitting room under a paper pendant, a picture over the sofa
        r = Room((196, 168, 132))
        r.box((0.3, D - 0.9, 0.7), (4.2, 1.4, 1.1), (92, 104, 96))
        r.box((0.3, D - 0.4, 1.5), (4.2, 0.5, 1.3), (82, 94, 88))
        for x in (-1.2, 0.4, 1.6):
            r.box((x, D - 0.85, 1.5), (0.8, 0.3, 0.7), rng.choice([(200, 150, 80), (190, 184, 170)]), turn=8)
        r.box((-0.7, D - 0.05, 4.1), (1.7, 0.1, 1.3), (60, 44, 34))
        r.box((-0.7, D - 0.11, 4.1), (1.5, 0.04, 1.1), (150, 176, 180))
        r.box((1.3, D - 0.05, 4.3), (0.9, 0.1, 1.2), (218, 208, 190))
        r.ball((0.2, 3.2, 5.0), 0.75, (255, 214, 160), 4.0, 0.7)
        r.box((0.2, 3.2, 6.3), (0.04, 0.04, 1.4), (30, 26, 24))
        r.lamp((0.2, 3.2, 4.0), BULB, 210)
        r.plant(-2.6, 4.8, 0, 1.0, rng)
        r.curtain(-3.5, -2.7, (170, 130, 96))
        r.curtain(2.7, 3.5, (170, 130, 96))
    elif index == 1:  # a bedroom, the curtains nearly drawn, one lamp by the bed
        r = Room((150, 138, 150))
        r.box((0.6, D - 1.6, 0.9), (3.6, 3.0, 1.0), (200, 190, 184))
        r.box((0.6, D - 0.2, 1.7), (3.8, 0.2, 2.4), (90, 62, 46))
        r.box((-2.2, D - 0.6, 0.9), (0.9, 0.9, 1.6), (90, 62, 46))
        r.ball((-2.2, D - 0.7, 2.4), 0.5, (255, 196, 130), 5.0, 0.8)
        r.lamp((-2.0, D - 1.6, 2.9), BULB, 120)
        r.curtain(-3.5, -1.2, (108, 90, 120))
        r.curtain(1.5, 3.5, (108, 90, 120))
    elif index == 2:  # a kitchen: cupboards, a hood, tiles, pans on a rail
        r = Room((206, 204, 190), (120, 104, 86))
        r.box((0, D - 0.7, 1.2), (W, 1.3, 2.3), (214, 202, 178))
        r.box((0, D - 0.75, 2.42), (W, 1.45, 0.14), (70, 66, 62))
        for x in (-2.6, -1.3, 2.2):
            r.box((x, D - 0.5, 5.0), (1.2, 0.9, 1.7), (196, 180, 150))
            r.box((x + 0.4, D - 0.97, 4.5), (0.06, 0.05, 0.5), (60, 60, 60))
        r.box((0.5, D - 0.6, 5.2), (1.4, 1.0, 0.9), (120, 124, 130))
        r.box((0.5, D - 0.3, 6.2), (0.7, 0.5, 1.4), (120, 124, 130))
        for k in range(5):
            r.ball((-0.4 + k * 0.45, D - 0.2, 3.7), 0.16, rng.choice([(150, 90, 50), (90, 94, 100)]), 0, 1.2)
        r.box((-2.1, D - 0.9, 2.9), (0.6, 0.5, 0.8), (70, 110, 90))
        r.box((-3.0, D - 0.9, 3.0), (0.4, 0.4, 1.0), (180, 90, 50))
        r.box((0, 2.5, H - 0.05), (2.2, 0.4, 0.08), (255, 232, 200), 7.0)
        r.lamp((0, 2.8, H - 1.0), (255, 222, 180), 230, 0.8)
        r.curtain(-3.5, 3.5, (222, 206, 176), z0=5.9)
    elif index == 3:  # a study walled with books
        r = Room((120, 92, 68))
        r.shelves(-3.3, 1.2, 0.2, 6.6, 6, rng)
        r.shelves(1.4, 3.4, 3.4, 6.6, 3, rng)
        r.box((2.2, D - 1.2, 1.9), (2.4, 1.6, 0.12), (110, 72, 46))
        r.box((2.6, D - 1.2, 2.5), (0.1, 0.1, 1.0), (40, 90, 70))
        r.ball((2.6, D - 1.3, 3.1), 0.36, (150, 220, 170), 4.0, 0.5)
        r.lamp((1.9, D - 2.4, 3.2), BULB, 120)
        r.lamp((-1.5, 2.6, 5.6), BULB, 110)
        r.curtain(2.8, 3.5, (92, 60, 44))
    elif index == 4:  # warm curtains drawn, a lamp behind them, a plant's shadow on the cloth
        r = Room((190, 160, 120))
        r.lamp((0.6, 2.4, 3.4), BULB, 260, 0.3)
        r.curtain(-3.6, 0.05, (214, 160, 98), y=0.5)
        r.curtain(-0.05, 3.6, (214, 160, 98), y=0.6)
        _glow_cloth(r, (214, 160, 98), (255, 168, 92), 0.55)
        r.plant(-1.9, 0.1, 0, 0.9, rng, (40, 40, 30))
    elif index == 5:  # blinds shut, light between the slats
        r = Room((190, 180, 160))
        r.lamp((0, 2.6, 3.6), (255, 220, 170), 330, 0.4)
        z = 0.1
        while z < H:
            r.mesh([(-3.5, 0.3, z), (3.5, 0.3, z), (3.5, 0.52, z + 0.24), (-3.5, 0.52, z + 0.24)], [(0, 1, 2, 3)], (196, 186, 166))
            z += 0.27
        for x in (-2.0, 2.0):
            r.box((x, 0.25, H / 2), (0.05, 0.02, H), (150, 140, 124))
        _glow_cloth(r, (196, 186, 166), (236, 190, 130), 0.16)
    elif index == 6:  # the television's light in a dark room, the back of somebody's head
        r = Room((90, 96, 116), (50, 44, 44), (80, 84, 96))
        r.box((0.4, D - 0.2, 3.0), (3.2, 0.12, 1.9), (90, 150, 220), 5.0)
        r.box((-0.4, D - 0.28, 2.7), (1.0, 0.04, 1.0), (240, 190, 140), 3.0)
        r.box((0.4, D - 0.6, 1.0), (4.2, 0.9, 1.0), (50, 40, 36))
        r.lamp((0.4, D - 1.5, 3.0), (120, 170, 255), 130, 0.9)
        r.box((0.2, 2.4, 0.9), (3.6, 1.2, 1.8), (24, 26, 34))
        r.ball((-0.4, 2.4, 2.4), 0.45, (18, 16, 20))
        r.curtain(-3.5, -2.6, (52, 60, 88))
    elif index == 7:  # washing hung up inside under a bare bulb
        r = Room((176, 168, 150))
        r.lamp((0.2, 3.6, 5.4), (255, 216, 160), 220, 0.2)
        r.ball((0.2, 3.6, 5.9), 0.2, (255, 220, 170), 14.0)
        r.box((0, 1.4, 5.5), (6.6, 0.06, 0.06), (160, 160, 160))
        x = -2.9
        while x < 2.6:
            w, h = rng.uniform(0.8, 1.3), rng.uniform(1.5, 2.9)
            r.box((x + w / 2, 1.4, 5.45 - h / 2), (w * 0.92, 0.06, h), rng.choice([(206, 204, 196), (70, 90, 130), (180, 150, 90), (96, 120, 100), (54, 54, 62)]))
            x += w + 0.12
        r.box((2.2, D - 0.8, 1.3), (1.8, 1.4, 2.6), (208, 208, 204))
    elif index == 8:
        r = _office(rng)
        r.shelves(-3.3, 3.3, 3.4, 5.6, 2, rng, (150, 154, 160), [(90, 110, 140), (200, 200, 196), (60, 70, 84), (180, 160, 110)])
        r.ball((-2.1, 2.0, 2.4), 0.36, (24, 22, 26))
        r.box((-2.1, 2.0, 1.5), (0.95, 0.5, 1.3), (54, 60, 78))
    elif index == 9:  # a meeting room, a whiteboard, someone standing at it
        r = _office(rng, (186, 190, 192), 0.9, False)
        r.box((-0.2, D - 0.05, 3.8), (4.4, 0.1, 2.3), (236, 240, 242))
        for k in range(9):
            r.box((-1.8 + 0.42 * k, D - 0.12, 3.4 + rng.uniform(0, 1.2)), (rng.uniform(0.2, 0.7), 0.02, 0.05), rng.choice([(50, 70, 140), (40, 40, 44), (60, 120, 90)]))
        r.box((0, 3.6, 1.5), (4.4, 1.8, 0.14), (112, 82, 58))
        r.box((2.0, D - 1.1, 1.9), (0.9, 0.5, 3.6), (40, 44, 58))
        r.ball((2.0, D - 1.1, 4.1), 0.4, (30, 24, 22))
        for x in (-1.6, 0.0, 1.6):
            r.box((x, 2.3, 1.6), (0.8, 0.2, 1.9), (52, 58, 66))
    elif index == 10:  # files and boxes to the ceiling
        r = _office(rng, (176, 176, 168), 0.75, False)
        r.shelves(-3.4, -0.2, 0.1, 6.4, 5, rng, (120, 126, 132), [(196, 186, 160), (170, 160, 140), (90, 100, 120)])
        for k in range(12):
            r.box((0.7 + (k % 3) * 1.1, D - 0.8, 0.55 + (k // 3) * 1.1), (1.0, 1.2, 1.0), rng.choice([(176, 138, 92), (160, 124, 82), (188, 152, 106)]))
        r.box((1.4, 1.6, 1.0), (2.6, 1.0, 2.0), (120, 124, 130))
    elif index == 11:  # after hours: one lamp left on at the back
        r = _office(rng, (120, 130, 146), 0.0)
        r.lamp((2.4, D - 1.4, 3.0), (190, 220, 255), 90, 0.2)
        r.box((2.4, D - 0.1, 5.6), (1.2, 0.1, 0.4), (110, 240, 160), 5.0)
        r.box((-2.1, 2.62, 1.85), (0.8, 0.02, 0.5), (110, 160, 240), 5.0)
    elif index == 12:  # an eating house: a counter, lamps in a row, cups on the shelf, two at the bar
        r = Room((140, 84, 50), (70, 46, 34), (92, 60, 42))
        for x in (-2.2, 0.0, 2.2):
            r.ball((x, 4.0, 5.0), 0.42, (255, 190, 110), 6.0, 0.8)
            r.lamp((x, 3.8, 4.2), BULB, 62, 0.2)
        r.box((0, 4.4, 1.4), (6.6, 0.8, 2.6), (104, 62, 38))
        r.box((0, 4.3, 2.75), (6.8, 1.2, 0.12), (150, 100, 62))
        for z in (3.4, 4.5):
            r.box((0, D - 0.4, z), (6.2, 0.6, 0.08), (80, 50, 34))
            for k in range(14):
                r.box((-2.9 + k * 0.44, D - 0.4, z + 0.25), (0.22, 0.22, 0.42), rng.choice([(226, 218, 200), (90, 120, 130), (170, 110, 60), (60, 70, 60)]))
        for x in (-1.5, 0.9):
            r.box((x, 3.2, 2.3), (1.0, 0.6, 1.7), rng.choice([(40, 48, 70), (90, 84, 80)]))
            r.ball((x, 3.2, 3.6), 0.4, (30, 24, 22))
    elif index == 13:  # a classroom: green board, rows of desks
        r = _office(rng, (188, 190, 178), 0.9, False)
        r.box((0, D - 0.06, 3.9), (5.4, 0.1, 2.3), (44, 84, 68))
        for k in range(8):
            r.box((-2.1 + 0.55 * k, D - 0.13, 3.3 + rng.uniform(0, 1.3)), (rng.uniform(0.2, 0.5), 0.02, 0.06), (220, 226, 216))
        for y in (2.0, 3.6):
            for x in (-2.2, 0.0, 2.2):
                r.box((x, y, 1.5), (1.5, 0.8, 0.1), (176, 130, 84))
                r.box((x, y - 0.6, 1.3), (0.8, 0.12, 1.4), (70, 90, 120))
    elif index == 14:  # a singing room: coloured light, a screen
        r = Room((120, 60, 120), (50, 34, 60), (80, 50, 96))
        r.box((0, D - 0.1, 3.8), (3.4, 0.1, 2.0), (90, 210, 240), 4.0)
        r.lamp((-2.4, 3.0, 5.6), (255, 70, 190), 170, 0.3)
        r.lamp((2.4, 3.4, 5.6), (90, 110, 255), 170, 0.3)
        r.ball((0, 3.0, 5.9), 0.5, (220, 220, 240))
        r.box((0, 2.0, 0.9), (5.4, 1.0, 1.4), (150, 40, 90))
        r.box((-1.2, 2.6, 2.2), (0.9, 0.5, 2.0), (30, 26, 44))
        r.ball((-1.2, 2.6, 3.6), 0.4, (24, 20, 28))
    else:  # paper screens, the light and a branch's shadow behind them
        r = Room((180, 150, 110))
        r.lamp((0.8, 2.6, 3.6), BULB, 260, 0.4)
        r.box((0, 0.6, H / 2), (W, 0.03, H), (232, 214, 176))
        _glow_cloth(r, (232, 214, 176), (255, 200, 130), 0.5)
        for x in (-3.4, -2.3, -1.15, 0.0, 1.15, 2.3, 3.4):
            r.box((x, 0.5, H / 2), (0.12 if abs(x) > 0.1 else 0.26, 0.1, H), (66, 44, 30))
        for z in (0.1, 1.5, 2.9, 4.3, 5.7, 6.9):
            r.box((0, 0.5, z), (W, 0.1, 0.1), (66, 44, 30))
    return r


def _glow_cloth(r, base, rgb, strength):
    """Lets a cloth or paper lit from behind glow (cheaper than real translucency, and the same from any engine)."""
    m = r.mats[(base, 0.0)]
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*common.srgb(*rgb), 1)
    b.inputs["Emission Strength"].default_value = strength


def rooms():
    px = SIZE // 4
    sheet = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    for i in range(16):
        r = room(i)
        # (A little of the room's light thrown back at what stands by the glass: curtains and chairs were cut-outs.)
        r.lamp((0.0, -2.2, 4.4), BULB if i in WARM + CURTAIN else TUBE, 34 if i not in (6, 11) else 7, 1.6)
        pic = r.render(px, os.path.join(common.TEXTURES, "room_tmp.png"))
        # (Every room at about the same strength: the glow's own number sets how bright a window is in the game.)
        lum = float(np.percentile(pic @ scanlib.LUMA, 92))
        want = 0.5 if i in (4, 5, 15) else 0.8  # (a cloth lit from behind is all one tone: as bright as a room, it glared)
        pic = np.clip(pic * min(2.2, want / max(lum, 0.05)), 0, 1)
        row, col = 3 - i // 4, i % 4
        sheet[row * px:(row + 1) * px, col * px:(col + 1) * px] = pic
    _write("WindowRooms.jpg", sheet, 93)


# The painted sheets ------------------------------------------------------------------------------------------


class Painter:
    """Flat shapes painted on one cell of a sheet, in its own units (aspect across, 1 up)."""

    def __init__(self, coll, x, y, w, h, aspect):
        self.coll, self.x, self.y, self.w, self.h, self.aspect = coll, x, y, w, h, aspect
        self.z = 0.0

    def _p(self, x, y):
        return self.x + x / self.aspect * self.w, self.y + y * self.h

    def poly(self, points, rgb):
        self.z += 0.0004
        me = bpy.data.meshes.new("Paint")
        pts = [(*self._p(min(max(x, 0), self.aspect), min(max(y, 0), 1)), self.z) for x, y in points]
        me.from_pydata(pts, [], [tuple(range(len(pts)))])
        me.materials.append(prints._flat(tuple(rgb)))
        self.coll.objects.link(bpy.data.objects.new("Paint", me))

    def box(self, x0, y0, x1, y1, rgb):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], rgb)

    def disc(self, x, y, r, rgb, a0=0.0, a1=360.0, ry=None):
        n = 48
        self.poly([(x + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), y + (ry or r) * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
                   for k in range(n if a1 - a0 >= 360 else n + 1)], rgb)

    def stroke(self, points, width, rgb):
        for a, b in zip(points, points[1:]):
            d = math.dist(a, b) or 1
            n = (-(b[1] - a[1]) / d * width / 2, (b[0] - a[0]) / d * width / 2)
            self.poly([(a[0] + n[0], a[1] + n[1]), (b[0] + n[0], b[1] + n[1]), (b[0] - n[0], b[1] - n[1]), (a[0] - n[0], a[1] - n[1])], rgb)
        for p in points[1:-1]:
            self.disc(p[0], p[1], width / 2, rgb)

    def text(self, words, face, size, x, y, rgb, slant=0.0, turn=0.0, fat=0.0):
        self.z += 0.0004
        curve = bpy.data.curves.new("PaintText", "FONT")
        curve.body, curve.font, curve.size = words, prints._font(face), size
        curve.align_x, curve.shear, curve.offset = "CENTER", slant, fat
        curve.materials.append(prints._flat(tuple(rgb)))
        o = bpy.data.objects.new("PaintText", curve)
        px, py = self._p(x, y)
        o.location, o.scale, o.rotation_euler = (px, py, self.z), (self.w / self.aspect, self.h, 1), (0, 0, math.radians(turn))
        self.coll.objects.link(o)

    def bubble(self, words, size, x, y, fill, line, face="loud", turn=0.0):
        """Spray-can letters: a fat dark outline, the fill, a shine."""
        for dx, dy in ((0.02, -0.02), (0.012, -0.012)):
            self.text(words, face, size, x + dx, y + dy, line, 0.12, turn, 0.022)
        self.text(words, face, size, x, y, (240, 238, 226), 0.12, turn, 0.014)
        self.text(words, face, size, x, y, fill, 0.12, turn, 0.004)


def _paint(draw, count, cols, rows, aspect):
    scene = bpy.data.scenes.new("Paint")
    coll = bpy.data.collections.new("Paint")
    scene.collection.children.link(coll)
    for i in range(count):
        p = Painter(coll, (i % cols) / cols, 1 - (i // cols + 1) / rows, 1 / cols, 1 / rows, aspect)
        draw(p, i)
    d = bpy.data.cameras.new("C")
    d.type, d.ortho_scale = "ORTHO", 1.0
    cam = bpy.data.objects.new("C", d)
    cam.location = (0.5, 0.5, 5)
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = scene.render.resolution_y = SIZE
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("W")
    path = os.path.join(common.TEXTURES, "paint_tmp.png")
    scene.render.filepath = path
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True, scene=scene.name)
    img = bpy.data.images.load(path, check_existing=False)
    buf = np.empty(SIZE * SIZE * 4, dtype=np.float32)
    img.pixels.foreach_get(buf)
    bpy.data.images.remove(img)
    os.remove(path)
    bpy.data.scenes.remove(scene)
    return buf.reshape(SIZE, SIZE, 4)[..., :3]


INK = (28, 28, 34)
CREAM = (232, 222, 196)
TEAL, NAVY, MUSTARD, PEACH = (44, 120, 116), (30, 44, 84), (214, 166, 56), (228, 160, 116)
A = 1.2  # a shutter's width over its height


def draw_shutter(p, i):
    if i == 0:  # the florist
        p.box(0, 0, A, 1, (92, 132, 104))
        p.box(0, 0.0, A, 0.09, (66, 100, 80))
        for k, c in enumerate([(236, 200, 90), (240, 180, 190), (236, 228, 210), (190, 160, 210), (240, 180, 190), (236, 200, 90)]):
            x, h = 0.13 + k * 0.19, 0.3 + 0.07 * ((k * 5) % 3)
            p.stroke([(x, 0.05), (x + 0.01, h)], 0.014, (40, 74, 50))
            p.disc(x + 0.045, 0.17, 0.055, (52, 92, 60), ry=0.025)
            for a in range(0, 360, 60):
                p.disc(x + 0.036 * math.cos(math.radians(a)), h + 0.036 * math.sin(math.radians(a)), 0.03, c)
            p.disc(x, h, 0.022, (120, 84, 40))
        p.text("花屋 はな", "round", 0.2, A / 2, 0.68, CREAM)
        p.text("FLOWERS   03-55-0187", "caps", 0.075, A / 2, 0.58, CREAM)
    elif i == 1:  # a moon over the mountains
        p.box(0, 0, A, 1, (32, 44, 86))
        p.box(0, 0.45, A, 0.72, (44, 62, 108))
        p.disc(0.84, 0.72, 0.17, (240, 226, 178))
        for x, y, r in ((0.2, 0.86, 0.008), (0.36, 0.76, 0.006), (0.5, 0.9, 0.009), (0.1, 0.7, 0.006), (1.1, 0.92, 0.008)):
            p.disc(x, y, r, CREAM)
        p.poly([(0, 0.2), (0.34, 0.62), (0.72, 0.2)], (76, 92, 140))
        p.poly([(0.225, 0.48), (0.34, 0.62), (0.45, 0.5), (0.39, 0.47), (0.34, 0.51), (0.29, 0.45)], (226, 226, 224))
        p.poly([(0.5, 0.15), (0.86, 0.5), (1.2, 0.18), (1.2, 0.1)], (56, 72, 118))
        p.poly([(0, 0), (0, 0.26), (0.3, 0.2), (0.7, 0.24), (1.2, 0.17), (1.2, 0)], (24, 60, 62))
        for k in range(9):
            x = 0.06 + k * 0.14
            p.poly([(x - 0.05, 0.08), (x, 0.3 - 0.05 * (k % 3)), (x + 0.05, 0.08)], (16, 42, 46))
    elif i == 2:  # wave scales
        p.box(0, 0, A, 1, NAVY)
        r = 0.12
        for row in range(11, -1, -1):
            for k in range(-1, 7):
                x, y = k * 2 * r + (r if row % 2 else 0), row * r * 0.78 - 0.08
                for q, c in ((1.0, (226, 220, 200)), (0.86, (40, 84, 130)), (0.6, (226, 220, 200)), (0.48, (54, 118, 150)), (0.22, (226, 220, 200))):
                    if y + r * q > 0 and -r < x < A + r:
                        p.disc(x, max(y, 0), r * q, c, 0, 180)
    elif i == 3:  # a cat in the moon window
        p.box(0, 0, A, 1, (226, 190, 110))
        p.disc(0.6, 0.52, 0.4, (244, 232, 200))
        p.disc(0.6, 0.3, 0.23, (30, 28, 34), ry=0.27)
        p.disc(0.6, 0.62, 0.155, (30, 28, 34))
        p.poly([(0.46, 0.66), (0.47, 0.85), (0.58, 0.75)], (30, 28, 34))
        p.poly([(0.74, 0.66), (0.73, 0.85), (0.62, 0.75)], (30, 28, 34))
        for x in (0.54, 0.66):
            p.disc(x, 0.63, 0.032, (236, 190, 70))
            p.disc(x, 0.63, 0.01, (20, 20, 20), ry=0.028)
        p.stroke([(0.8, 0.1), (0.95, 0.14), (1.0, 0.28), (0.95, 0.4)], 0.05, (30, 28, 34))
        p.text("くろねこ", "pop", 0.1, 0.24, 0.07, INK)
    elif i == 4:  # broad stripes, a stationer's
        for k in range(8):
            p.box(k * A / 8, 0, (k + 1) * A / 8, 1, MUSTARD if k % 2 else CREAM)
        p.box(0.12, 0.34, A - 0.12, 0.74, (44, 66, 82))
        p.box(0.135, 0.355, A - 0.135, 0.725, CREAM)
        p.text("文具 ペン", "loud", 0.17, A / 2, 0.5, (44, 66, 82))
        p.text("OPEN 10-19", "caps", 0.08, A / 2, 0.39, (44, 66, 82))
        p.poly([(0.3, 0.1), (0.8, 0.1), (0.86, 0.14), (0.8, 0.18), (0.3, 0.18)], (60, 110, 104))
        p.poly([(0.8, 0.1), (0.9, 0.14), (0.8, 0.18)], (236, 208, 160))
    elif i == 5:  # tags over a grey shutter
        p.box(0, 0, A, 1, (120, 124, 128))
        p.box(0, 0.0, A, 0.34, (104, 108, 114))
        p.disc(0.3, 0.42, 0.24, (70, 90, 150), ry=0.17)
        p.disc(0.85, 0.46, 0.28, (90, 72, 140), ry=0.2)
        p.bubble("KAGE", 0.36, 0.59, 0.33, (70, 200, 190), INK)
        p.stroke([(0.1, 0.8), (0.18, 0.9), (0.24, 0.78), (0.3, 0.9), (0.4, 0.82)], 0.018, (232, 130, 190))
        p.stroke([(0.86, 0.84), (0.96, 0.9), (1.02, 0.8), (1.12, 0.88)], 0.014, INK)
        p.text("よる", "brush", 0.13, 1.0, 0.1, (238, 236, 226), 0, 8)
    elif i == 6:  # closed for good: notices and stickers
        p.box(0, 0, A, 1, (150, 146, 136))
        p.box(0, 0.88, A, 1, (120, 116, 108))
        p.box(0.4, 0.42, 0.8, 0.72, (238, 234, 222))
        p.text("本日定休", "brush", 0.085, 0.6, 0.58, INK)
        p.text("またのご来店を", "round", 0.042, 0.6, 0.51, INK)
        p.text("お待ちしています", "round", 0.042, 0.6, 0.45, INK)
        for x, y, w, h, c in ((0.08, 0.5, 0.17, 0.24, MUSTARD), (0.92, 0.44, 0.2, 0.15, (96, 150, 160)), (0.93, 0.62, 0.13, 0.19, (222, 214, 196)),
                              (0.12, 0.3, 0.1, 0.1, (60, 60, 66)), (0.24, 0.34, 0.08, 0.08, (222, 150, 180))):
            p.box(x, y, x + w, y + h, c)
            p.box(x + w * 0.15, y + h * 0.62, x + w * 0.85, y + h * 0.8, INK)
            p.box(x + w * 0.15, y + h * 0.3, x + w * 0.7, y + h * 0.4, INK)
    elif i == 7:  # the coffee house
        p.box(0, 0, A, 1, TEAL)
        p.disc(0.6, 0.58, 0.27, (232, 222, 196))
        p.disc(0.57, 0.6, 0.15, (92, 58, 40), 180, 360, 0.17)
        p.box(0.42, 0.59, 0.72, 0.62, (92, 58, 40))
        p.disc(0.735, 0.545, 0.052, (92, 58, 40))
        p.disc(0.735, 0.545, 0.028, (232, 222, 196))
        p.box(0.38, 0.4, 0.76, 0.42, (92, 58, 40))
        for x in (0.5, 0.57, 0.64):
            p.stroke([(x, 0.66), (x + 0.018, 0.69), (x - 0.012, 0.73), (x + 0.01, 0.77)], 0.012, (92, 58, 40))
        p.text("喫茶 ミモザ", "pop", 0.15, 0.6, 0.12, CREAM)
        p.text("COFFEE", "caps", 0.08, 1.02, 0.86, MUSTARD)
    else:  # a big sun and paper cranes
        p.box(0, 0, A, 1, (236, 206, 168))
        p.disc(0.38, 0.4, 0.33, (232, 140, 92))
        for k in range(6):
            p.box(0, 0.02 + k * 0.055, A, 0.035 + k * 0.055, (70, 120, 132))
        for x, y, s in ((0.8, 0.7, 0.2), (0.45, 0.82, 0.12), (1.03, 0.5, 0.13)):
            p.poly([(x - s, y + s * 0.5), (x, y), (x - s * 0.1, y - s * 0.12)], (250, 246, 236))
            p.poly([(x + s * 0.8, y + s * 0.65), (x, y), (x + s * 0.18, y - s * 0.1)], (214, 220, 222))
            p.poly([(x - s * 0.1, y - s * 0.12), (x + s * 0.18, y - s * 0.1), (x + s * 0.7, y - s * 0.3)], (250, 246, 236))
    # the bottom rail and the lock every shutter has
    p.box(0, 0, A, 0.022, (60, 62, 66))
    p.box(A / 2 - 0.05, 0.03, A / 2 + 0.05, 0.05, (40, 42, 46))


def _slats(rows, count=SLATS):
    """(shade, slope) up a sheet of shutters: each slat's roll, light on its top and dark in the joint under it."""
    v = (np.arange(SIZE) + 0.5) / SIZE * rows * count % 1.0
    shade = 0.78 + 0.26 * np.sin(np.clip(v, 0, 1) * math.pi) ** 0.6 + 0.05 * (v - 0.5)
    slope = np.cos(np.clip(v, 0, 1) * math.pi)
    return shade[:, None], slope[:, None]


def _worn(pic, seed, dirt=0.5):
    """Paint on a street wall: faded, chipped, streaked by rain, dirty at the foot."""
    r = np.random.default_rng(seed)
    out = scanlib.to_linear(pic)
    grey = (out @ scanlib.LUMA)[..., None]
    out = grey + (out - grey) * 0.86
    cloud = scanlib.drift(r, SIZE, 3, 24)[..., None]
    out = out * (0.8 + 0.3 * cloud)
    streak = np.repeat(scanlib.drift(r, SIZE, 24, 160)[:1], SIZE, axis=0)[..., None]
    out = out * (1 - 0.28 * dirt * np.clip(streak * 2 - 0.9, 0, 1))
    chips = scanlib.drift(r, SIZE, 40, 200)[..., None]
    mask = np.clip((chips - 0.8) * 14, 0, 1)
    return out, mask


def shutters():
    pic = _paint(draw_shutter, 9, 3, 3, A)
    out, chips = _worn(pic, 5)
    out = out * (1 - chips) + np.array([0.13, 0.12, 0.115], dtype=np.float32) * chips
    shade, slope = _slats(3)
    out = out * shade[..., None]
    foot = ((np.arange(SIZE) / SIZE * 3) % 1.0)[:, None, None]
    out = out * (1 - 0.45 * np.clip(1 - foot / 0.16, 0, 1))
    _write("ShutterArt.jpg", scanlib.to_srgb(np.clip(out, 0, 1)), 92)
    n = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    n[..., 1] = -slope * 0.55
    n[..., 2] = 1.0
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    _write("ShutterArt_normal.jpg", n * 0.5 + 0.5, 90)


def draw_wall(p, i):
    a = 4.0
    if i == 0:  # carp in the current
        p.box(0, 0, a, 1, (34, 66, 104))
        for k in range(14):
            y = 0.04 + k * 0.075
            pts = [(x / 20 * a, y + 0.03 * math.sin(x * 0.9 + k * 1.7)) for x in range(21)]
            p.stroke(pts, 0.012, (70, 124, 156) if k % 2 else (52, 96, 134))
        for x, y, s, d, c in ((0.8, 0.55, 0.34, 1, (232, 130, 64)), (2.0, 0.36, 0.4, -1, (238, 232, 216)), (3.2, 0.62, 0.36, 1, (226, 170, 70))):
            body = [(x + d * s * math.cos(t), y + s * 0.36 * math.sin(t) + 0.06 * math.cos(t)) for t in np.linspace(0, math.tau, 40, endpoint=False)]
            p.poly([(x - d * s * 0.8, y), (x - d * s * 1.55, y + s * 0.42), (x - d * s * 1.25, y), (x - d * s * 1.5, y - s * 0.44)], c)
            p.poly(body, c)
            p.disc(x + d * s * 0.2, y + s * 0.08, s * 0.26, (238, 232, 216) if c[2] < 200 else (232, 130, 64), ry=s * 0.17)
            p.disc(x + d * s * 0.72, y + s * 0.12, s * 0.055, INK)
            p.poly([(x, y - s * 0.3), (x - d * s * 0.3, y - s * 0.7), (x + d * s * 0.25, y - s * 0.28)], c)
        for x, y in ((1.45, 0.78), (2.7, 0.18), (3.75, 0.25), (0.2, 0.2)):
            for k in range(5):
                t = math.radians(k * 72)
                p.disc(x + 0.06 * math.cos(t), y + 0.06 * math.sin(t), 0.05, (240, 196, 206))
            p.disc(x, y, 0.03, (232, 190, 90))
    elif i == 1:  # the district at night
        p.box(0, 0, a, 1, (38, 34, 74))
        p.box(0, 0.0, a, 0.5, (70, 50, 104))
        p.disc(2.9, 0.62, 0.3, (244, 214, 150))
        rng = random.Random(4)
        for shade, h0, h1 in (((92, 70, 132), 0.3, 0.72), ((26, 26, 52), 0.14, 0.52)):
            x = 0.0
            while x < a:
                w, h = rng.uniform(0.12, 0.3), rng.uniform(h0, h1)
                p.box(x, 0, x + w - 0.012, h, shade)
                if shade[0] < 50:
                    for wy in range(int(h / 0.08)):
                        for wx in range(int(w / 0.06)):
                            if rng.random() < 0.4:
                                p.box(x + 0.02 + wx * 0.06, 0.03 + wy * 0.08, x + 0.05 + wx * 0.06, 0.07 + wy * 0.08, rng.choice([(244, 200, 110), (120, 210, 220), (240, 160, 190)]))
                x += w
        p.text("影ヶ丘", "loud", 0.42, 1.1, 0.5, (240, 232, 210))
        p.text("KAGEGAOKA", "caps", 0.15, 1.1, 0.38, (120, 210, 220))
    elif i == 2:  # sprayed letters, one over another
        p.box(0, 0, a, 1, (126, 124, 118))
        for x, y, r, c in ((0.6, 0.4, 0.5, (60, 80, 130)), (1.9, 0.5, 0.6, (96, 66, 120)), (3.2, 0.42, 0.6, (44, 104, 110))):
            p.disc(x, y, r, c, ry=0.34)
        p.bubble("NIGHT", 0.5, 0.95, 0.26, (240, 180, 70), INK, turn=3)
        p.bubble("OWL", 0.62, 2.35, 0.24, (240, 130, 180), INK, turn=-3)
        p.bubble("よる", 0.5, 3.4, 0.26, (90, 210, 200), INK)
        for x, y in ((1.5, 0.8), (2.85, 0.84), (0.2, 0.84)):
            p.stroke([(x, y), (x + 0.08, y + 0.09), (x + 0.14, y - 0.03), (x + 0.24, y + 0.07), (x + 0.36, y)], 0.02, (238, 236, 226))
        for x in (0.5, 0.92, 2.1, 2.6, 3.5):  # runs of paint
            p.stroke([(x, 0.26), (x, 0.08)], 0.014, INK)
    else:  # hills in paper shapes
        p.box(0, 0, a, 1, (228, 206, 166))
        p.disc(1.1, 0.64, 0.24, (226, 134, 84))
        for k, (c, base) in enumerate((((150, 176, 170), 0.5), ((92, 140, 142), 0.36), ((52, 100, 108), 0.22), ((30, 62, 74), 0.1))):
            pts = [(0, 0)] + [(x / 24 * a, base + 0.1 * math.sin(x * (0.7 + 0.13 * k) + k * 2.1) + 0.05 * math.sin(x * 1.9 + k)) for x in range(25)] + [(a, 0)]
            for q0, q1 in zip(pts[1:-1], pts[2:-1]):
                p.poly([(q0[0], 0), (q1[0], 0), q1, q0], c)
        for x, y, s in ((2.2, 0.74, 0.22), (2.7, 0.86, 0.14), (3.3, 0.7, 0.18), (0.45, 0.86, 0.12)):
            p.poly([(x - s, y + s * 0.42), (x, y), (x - s * 0.06, y - s * 0.1)], (250, 246, 236))
            p.poly([(x + s, y + s * 0.42), (x, y), (x + s * 0.06, y - s * 0.1)], (238, 232, 220))
        for x in (0.3, 0.62, 3.0, 3.42, 3.7):
            p.box(x - 0.012, 0.05, x + 0.012, 0.3, (24, 36, 40))
            for k in range(3):
                p.poly([(x - 0.11 + k * 0.025, 0.16 + k * 0.09), (x, 0.3 + k * 0.09), (x + 0.11 - k * 0.025, 0.16 + k * 0.09)], (24, 48, 50))


def walls():
    pic = _paint(draw_wall, 4, 1, 4, 4.0)
    out, chips = _worn(pic, 9, 0.9)
    concrete = scanlib.drift(np.random.default_rng(3), SIZE, 6, 60)[..., None]
    bare = np.array([0.16, 0.155, 0.145], dtype=np.float32) * (0.7 + 0.6 * concrete)
    out = out * (1 - chips) + bare * chips
    _write("WallArt.jpg", scanlib.to_srgb(np.clip(out, 0, 1)), 92)


SKY, LIME, AMBER, SLATE, MIST = (88, 176, 226), (112, 204, 140), (232, 184, 92), (22, 30, 42), (204, 214, 222)


def _rows(p, x, y, w, count, step, rng, rgb, h=0.018, least=0.35):
    """Lines of text too small to read."""
    for k in range(count):
        at = x
        end = x + w * rng.uniform(least, 1.0)
        while at < end:
            word = min(rng.uniform(0.03, 0.12), end - at)
            p.box(at, y - k * step, at + word, y - k * step + h, rgb)
            at += word + 0.016


def _window(p, x0, y0, x1, y1, title, bar=(52, 78, 112), body=(30, 40, 54)):
    p.box(x0 - 0.008, y0 - 0.008, x1 + 0.008, y1 + 0.008, (10, 14, 20))
    p.box(x0, y0, x1, y1, body)
    p.box(x0, y1 - 0.075, x1, y1, bar)
    p.text(title, "round", 0.052, (x0 + x1) / 2, y1 - 0.056, MIST)
    for k in range(3):
        p.box(x1 - 0.05 - k * 0.045, y1 - 0.052, x1 - 0.022 - k * 0.045, y1 - 0.024, (120, 142, 166))


def draw_screen(p, i):
    """What the Bureau's desks were left showing. Nobody's face, no name of a player, nothing a case turns on."""
    rng = random.Random(40 + i)
    p.box(0, 0, 2, 1, SLATE)
    if i == 0:  # the case register: a table
        _window(p, 0.04, 0.06, 1.96, 0.96, "CASE REGISTER   事件台帳")
        for k in range(12):
            y = 0.80 - k * 0.058
            p.box(0.06, y - 0.012, 1.94, y + 0.034, (40, 54, 72) if k % 2 else (33, 45, 60))
            p.box(0.09, y, 0.115, y + 0.022, rng.choice((LIME, LIME, AMBER, SKY)))
            for x, w in ((0.17, 0.2), (0.45, 0.5), (1.05, 0.34), (1.5, 0.36)):
                _rows(p, x, y, w, 1, 0.05, rng, (164, 178, 192), 0.02, 0.5)
    elif i == 1:  # the city's map with patrols
        p.box(0, 0, 2, 1, (24, 40, 50))
        for k in range(9):
            a, b = rng.uniform(0, 1), rng.uniform(0, 1)
            p.stroke([(0, a), (2, b)], 0.014, (66, 96, 108))
            p.stroke([(k * 0.25, 0), (k * 0.25 + rng.uniform(-0.3, 0.3), 1)], 0.012, (56, 84, 96))
        p.stroke([(0, 0.24), (0.6, 0.34), (1.1, 0.22), (1.5, 0.36), (2, 0.3)], 0.08, (44, 92, 130))
        for x, y, c in ((0.5, 0.62, AMBER), (0.92, 0.5, SKY), (1.3, 0.74, SKY), (1.42, 0.46, LIME), (0.3, 0.8, LIME)):
            p.disc(x, y, 0.05, tuple(v // 2 for v in c))
            p.disc(x, y, 0.024, c)
        p.box(1.56, 0.06, 1.96, 0.94, (18, 28, 38))
        p.text("巡回  PATROLS", "round", 0.052, 1.76, 0.86, MIST)
        _rows(p, 1.6, 0.77, 0.32, 9, 0.07, rng, (140, 164, 180))
    elif i == 2:  # a report being typed
        p.box(0, 0, 2, 1, (58, 74, 92))
        p.box(0.42, 0, 1.58, 0.9, (226, 228, 224))
        p.box(0, 0.92, 2, 1, (36, 50, 68))
        p.text("INCIDENT REPORT", "caps", 0.08, 1.0, 0.76, INK)
        _rows(p, 0.52, 0.68, 0.94, 11, 0.056, rng, (92, 96, 104), 0.02, 0.6)
        p.box(0.9, 0.06, 0.912, 0.1, INK)
    elif i == 3:  # four cameras, all of empty places
        for k, (x0, y0) in enumerate(((0.02, 0.51), (1.01, 0.51), (0.02, 0.02), (1.01, 0.02))):
            g = (62, 78, 76)
            p.box(x0, y0, x0 + 0.97, y0 + 0.47, (30, 40, 40))
            p.poly([(x0, y0), (x0 + 0.97, y0), (x0 + 0.62, y0 + 0.24), (x0 + 0.35, y0 + 0.24)], g)
            if k % 2:
                for d in (0.1, 0.24, 0.66, 0.8):
                    p.box(x0 + d, y0 + 0.12, x0 + d + 0.08, y0 + 0.36, (84, 104, 98))
            else:
                p.box(x0 + 0.4, y0 + 0.24, x0 + 0.57, y0 + 0.4, (98, 122, 112))
                p.box(x0 + 0.06, y0 + 0.1, x0 + 0.2, y0 + 0.4, (48, 62, 60))
            p.text(f"CAM {k * 3 + 4:02d}", "caps", 0.06, x0 + 0.12, y0 + 0.4, MIST)
            p.disc(x0 + 0.9, y0 + 0.42, 0.014, AMBER)
    elif i == 4:  # letters to read
        p.box(0, 0, 0.36, 1, (28, 40, 58))
        for k in range(7):
            p.box(0.04, 0.86 - k * 0.1, 0.32, 0.92 - k * 0.1, (62, 92, 132) if k == 1 else (38, 52, 72))
        for k in range(8):
            y = 0.86 - k * 0.115
            p.box(0.4, y - 0.03, 0.98, y + 0.07, (48, 66, 88) if k == 2 else (36, 48, 64))
            _rows(p, 0.43, y + 0.035, 0.5, 1, 0.05, rng, (198, 208, 216), 0.02)
            _rows(p, 0.43, y - 0.006, 0.5, 1, 0.05, rng, (112, 128, 144), 0.016)
        p.box(1.02, 0, 2, 1, (218, 222, 222))
        p.box(1.08, 0.82, 1.6, 0.87, (70, 84, 100))
        _rows(p, 1.08, 0.72, 0.82, 10, 0.06, rng, (112, 118, 126), 0.02, 0.5)
    elif i == 5:  # the shift's figures
        _window(p, 0.04, 0.5, 1.2, 0.96, "NIGHT CALLS   夜間通報")
        pts = [(0.1 + k * 0.08, 0.58 + 0.24 * abs(math.sin(k * 0.8)) * rng.uniform(0.4, 1)) for k in range(14)]
        p.stroke(pts, 0.014, SKY)
        _window(p, 0.04, 0.05, 1.2, 0.45, "PRECINCTS")
        for k in range(12):
            p.box(0.1 + k * 0.09, 0.08, 0.16 + k * 0.09, 0.08 + rng.uniform(0.05, 0.26), LIME if k % 3 else AMBER)
        _window(p, 1.26, 0.05, 1.96, 0.96, "ON DUTY   当直")
        _rows(p, 1.31, 0.8, 0.58, 12, 0.06, rng, (150, 168, 184), 0.022)
    elif i == 6:  # a terminal
        p.box(0, 0, 2, 1, (8, 14, 14))
        _rows(p, 0.06, 0.9, 1.5, 15, 0.056, rng, (84, 190, 130), 0.024, 0.15)
        p.box(0.06, 0.05, 0.1, 0.09, (150, 240, 180))
    else:  # locked for the night: the Bureau's crest
        for k in range(10):
            p.box(0, k / 10, 2, (k + 1) / 10, (14 + k * 2, 24 + k * 4, 44 + k * 6))
        p.disc(1.0, 0.6, 0.19, (196, 170, 112))
        p.disc(1.0, 0.6, 0.165, (20, 34, 62))
        for k in range(5):
            t = math.radians(90 + 72 * k)
            u = [math.radians(90 + 72 * k + d) for d in (-36, 36)]
            p.poly([(1 + 0.13 * math.cos(t), 0.6 + 0.13 * math.sin(t)), (1 + 0.055 * math.cos(u[0]), 0.6 + 0.055 * math.sin(u[0])),
                    (1, 0.6), (1 + 0.055 * math.cos(u[1]), 0.6 + 0.055 * math.sin(u[1]))], (196, 170, 112))
        p.text("THE BUREAU", "caps", 0.13, 1.0, 0.24, (222, 208, 172))
        p.text("端末ロック中  LOCKED", "round", 0.05, 1.0, 0.14, (130, 154, 186))


def screens():
    pic = _paint(draw_screen, 8, 2, 4, 2.0)
    # (a faint scan of lines and a glow that falls off to the corners, or it reads as paper)
    line = 1 - 0.07 * (np.arange(SIZE) % 4 < 1)[:, None, None]
    u, v = (np.arange(SIZE) / SIZE * 2 % 1 - 0.5)[None, :, None], (np.arange(SIZE) / SIZE * 4 % 1 - 0.5)[:, None, None]
    _write("ScreenArt.jpg", np.clip(pic * line * (1.04 - 0.7 * (u * u + v * v)), 0, 1), 93)


def _sheet(p, x, y, w, h, rng, rgb=(236, 232, 220), turn=0.0, lines=5):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))

    def at(dx, dy):
        return x + dx * c - dy * s, y + dx * s + dy * c

    def quad(a, b, d, e, col):
        p.poly([at(a, b), at(d, b), at(d, e), at(a, e)], col)

    p.poly([(q[0] + 0.012, q[1] - 0.014) for q in (at(0, 0), at(w, 0), at(w, h), at(0, h))], (96, 72, 50))
    quad(0, 0, w, h, rgb)
    for k in range(lines):
        quad(w * 0.12, h * (0.74 - k * 0.6 / lines), w * rng.uniform(0.5, 0.88), h * (0.74 - k * 0.6 / lines) + 0.012, (110, 112, 118))
    q = at(w / 2, h - 0.02)
    p.disc(q[0], q[1], 0.013, rng.choice(((44, 96, 150), (210, 170, 60), (60, 130, 92))))


def _frame(p, back, edge):
    p.box(0, 0, 2, 1, edge)
    p.box(0.035, 0.035, 1.965, 0.965, back)


def draw_board(p, i):
    rng = random.Random(70 + i)
    cork, wood, alu = (164, 122, 82), (72, 48, 32), (150, 154, 160)
    if i == 0:  # the city, by precinct
        _frame(p, (216, 214, 200), wood)
        for x0, y0, x1, y1, c in ((0.08, 0.52, 0.7, 0.92, (196, 206, 176)), (0.74, 0.52, 1.3, 0.92, (220, 204, 168)), (1.34, 0.52, 1.92, 0.92, (190, 202, 214)),
                                  (0.08, 0.08, 0.56, 0.4, (214, 196, 180)), (0.6, 0.08, 1.2, 0.4, (202, 210, 188)), (1.24, 0.08, 1.92, 0.4, (222, 212, 186))):
            p.box(x0, y0, x1, y1, c)
            for k in range(1, 5):
                p.stroke([(x0 + (x1 - x0) * k / 5, y0), (x0 + (x1 - x0) * k / 5, y1)], 0.008, (240, 238, 228))
            for k in range(1, 4):
                p.stroke([(x0, y0 + (y1 - y0) * k / 4), (x1, y0 + (y1 - y0) * k / 4)], 0.008, (240, 238, 228))
        p.stroke([(0.04, 0.47), (0.6, 0.45), (1.2, 0.47), (1.96, 0.44)], 0.07, (120, 164, 192))
        p.stroke([(0.72, 0.04), (0.72, 0.96)], 0.022, (196, 150, 70))
        p.text("影ヶ丘 管内図", "round", 0.075, 0.5, 0.82, INK)
        p.text("KAGEGAOKA  PRECINCTS", "caps", 0.06, 1.63, 0.84, INK)
        for _ in range(11):
            x, y = rng.uniform(0.15, 1.85), rng.uniform(0.14, 0.76)
            p.disc(x, y, 0.017, rng.choice(((40, 92, 150), (60, 128, 90), (214, 150, 40))))
    elif i == 1:  # the month's shifts, on a white board
        _frame(p, (228, 232, 232), alu)
        p.text("当直表  NIGHT SHIFT", "round", 0.08, 1.0, 0.84, NAVY)
        for r in range(7):
            p.box(0.08, 0.1 + r * 0.1, 1.92, 0.104 + r * 0.1, (120, 130, 140))
        for c in range(9):
            p.box(0.3 + c * 0.2, 0.1, 0.304 + c * 0.2, 0.78, (120, 130, 140))
        for r in range(6):
            _rows(p, 0.1, 0.14 + r * 0.1, 0.17, 1, 0.1, rng, (70, 80, 96), 0.022, 0.7)
            for c in range(8):
                if rng.random() < 0.55:
                    p.box(0.33 + c * 0.2, 0.125 + r * 0.1, 0.47 + c * 0.2, 0.178 + r * 0.1, rng.choice(((108, 160, 204), (130, 186, 140), (232, 190, 96))))
    elif i == 2:  # notices on cork
        _frame(p, cork, wood)
        for k, (x, y, w, h) in enumerate(((0.1, 0.5, 0.3, 0.4), (0.46, 0.56, 0.26, 0.34), (0.8, 0.44, 0.36, 0.46), (1.24, 0.54, 0.28, 0.36), (1.58, 0.46, 0.3, 0.42),
                                          (0.14, 0.1, 0.34, 0.32), (0.56, 0.12, 0.22, 0.3), (0.88, 0.08, 0.3, 0.3), (1.28, 0.1, 0.24, 0.34), (1.6, 0.08, 0.28, 0.3))):
            _sheet(p, x, y, w, h, rng, rng.choice(((236, 232, 220), (236, 232, 220), (240, 224, 160), (198, 218, 226), (206, 226, 200))), rng.uniform(-5, 5), 4 + k % 3)
    elif i == 3:  # who answers to whom
        _frame(p, (232, 228, 214), wood)
        p.text("組織図  THE BUREAU", "round", 0.08, 1.0, 0.85, INK)
        p.box(0.78, 0.66, 1.22, 0.78, NAVY)
        p.stroke([(1.0, 0.66), (1.0, 0.56)], 0.01, INK)
        p.stroke([(0.3, 0.56), (1.7, 0.56)], 0.01, INK)
        for k in range(5):
            x = 0.3 + k * 0.35
            p.stroke([(x, 0.56), (x, 0.49)], 0.01, INK)
            p.box(x - 0.14, 0.38, x + 0.14, 0.49, TEAL if k % 2 else (92, 112, 150))
            for j in range(2):
                p.box(x - 0.12, 0.23 - j * 0.12, x + 0.12, 0.31 - j * 0.12, (206, 200, 182))
                _rows(p, x - 0.1, 0.265 - j * 0.12, 0.18, 1, 0.1, rng, (100, 100, 104), 0.018, 0.6)
    elif i == 4:  # lamps save lives: a poster about the stairs in a power cut
        p.box(0, 0, 2, 1, (24, 60, 84))
        p.poly([(0.16, 0.0), (0.62, 0.0), (1.02, 0.86), (0.98, 0.86)], (236, 206, 120))
        for k in range(6):
            p.box(0.1 + k * 0.16, 0, 0.26 + k * 0.16, 0.1 + k * 0.09, (14, 38, 56))
        p.text("停電のときは", "loud", 0.15, 1.45, 0.66, (244, 238, 220))
        p.text("階段へ", "loud", 0.24, 1.45, 0.4, (236, 206, 120))
        p.text("POWER CUT? TAKE THE STAIRS", "caps", 0.078, 1.45, 0.22, (244, 238, 220))
    elif i == 5:  # look twice: the Bureau's own poster
        p.box(0, 0, 2, 1, (222, 206, 164))
        p.disc(0.55, 0.5, 0.34, (40, 54, 78))
        p.disc(0.55, 0.5, 0.28, (190, 214, 216))
        p.stroke([(0.78, 0.26), (1.0, 0.04)], 0.09, (40, 54, 78))
        for k in range(5):
            p.stroke([(0.37, 0.34 + k * 0.075), (0.73, 0.34 + k * 0.075)], 0.014, (90, 120, 130))
        p.text("二度見よ", "brush", 0.27, 1.45, 0.52, INK)
        p.text("LOOK TWICE", "caps", 0.19, 1.45, 0.26, (40, 92, 120))
    elif i == 6:  # keys, coats, kettle: a rota and lost things on cork
        _frame(p, (112, 128, 122), alu)
        p.text("お知らせ", "round", 0.1, 0.34, 0.8, CREAM)
        for k, (x, y, w, h) in enumerate(((0.1, 0.14, 0.42, 0.56), (0.62, 0.2, 0.5, 0.66), (1.22, 0.5, 0.3, 0.38), (1.58, 0.46, 0.3, 0.42), (1.22, 0.1, 0.62, 0.3))):
            _sheet(p, x, y, w, h, rng, ((238, 230, 206), (232, 234, 232), (242, 222, 150), (204, 222, 230), (236, 232, 220))[k], rng.uniform(-2, 2), 6)
    else:  # a range chart: the city's towers and their heights
        _frame(p, (26, 44, 74), alu)
        x = 0.14
        for k in range(9):
            w, h = rng.uniform(0.1, 0.17), rng.uniform(0.2, 0.68)
            p.box(x, 0.12, x + w, 0.12 + h, (170, 196, 220))
            p.box(x + 0.01, 0.13, x + w - 0.01, 0.11 + h, (26, 44, 74))
            for r in range(int(h / 0.07)):
                p.box(x + 0.02, 0.15 + r * 0.07, x + w - 0.02, 0.156 + r * 0.07, (120, 150, 184))
            x += w + 0.045
        p.stroke([(0.08, 0.12), (1.92, 0.12)], 0.012, (170, 196, 220))
        p.text("TOWER 1 : 2000", "caps", 0.07, 1.68, 0.84, (200, 218, 236))


def boards():
    pic = _paint(draw_board, 8, 2, 4, 2.0)
    out = scanlib.to_linear(pic) * (0.56 + 0.12 * scanlib.drift(np.random.default_rng(12), SIZE, 4, 40)[..., None])
    _write("BoardArt.jpg", scanlib.to_srgb(np.clip(out, 0, 1)), 92)


PAPER = (226, 216, 190)


def _moth(p, x, y, s, wing, spot):
    for side in (-1, 1):
        p.poly([(x, y + s * 0.1), (x + side * s * 0.95, y + s * 0.62), (x + side * s * 1.0, y + s * 0.2), (x + side * s * 0.5, y - s * 0.12), (x, y - s * 0.12)], wing)
        p.poly([(x, y), (x + side * s * 0.62, y - s * 0.08), (x + side * s * 0.52, y - s * 0.58), (x + side * s * 0.12, y - s * 0.42)], tuple(int(c * 0.82) for c in wing))
        p.disc(x + side * s * 0.62, y + s * 0.26, s * 0.13, spot)
        p.disc(x + side * s * 0.62, y + s * 0.26, s * 0.06, INK)
        p.stroke([(x, y + s * 0.3), (x + side * s * 0.22, y + s * 0.62)], s * 0.03, INK)
    p.disc(x, y, s * 0.07, INK, ry=s * 0.36)


def draw_campus(p, i):
    """The university's walls. Cell 6 holds three upright signboards (tatekan_cell)."""
    rng = random.Random(90 + i)
    wood, gold = (70, 46, 30), (156, 122, 62)
    if i == 0:  # the periodic table
        _frame(p, (234, 232, 222), INK)
        p.text("元素周期表", "round", 0.075, 0.72, 0.84, INK)
        p.text("PERIODIC TABLE", "caps", 0.06, 1.2, 0.845, INK)
        tones = ((214, 120, 92), (228, 176, 92), (128, 168, 190), (150, 184, 134), (222, 206, 120), (196, 150, 176), (170, 170, 176))
        for r in range(9):
            for c in range(18):
                if r == 0 and 0 < c < 17 or r in (1, 2) and 1 < c < 12 or r >= 7 and not 2 < c < 17:
                    continue
                x, y = 0.1 + c * 0.1, 0.72 - r * 0.08 - (0.025 if r >= 7 else 0)
                tone = tones[6 if r >= 7 else 0 if c == 0 else 1 if c == 1 else 2 if c < 12 else 3 if c < 15 else 4 if c < 17 else 5]
                p.box(x, y, x + 0.094, y + 0.074, tone)
                p.box(x + 0.02, y + 0.022, x + rng.uniform(0.05, 0.074), y + 0.052, INK)
    elif i == 1:  # the campus from above
        _frame(p, (206, 212, 190), wood)
        for a, b, w in (((0.98, 0.04), (0.98, 0.7), 0.075), ((0.2, 0.62), (1.85, 0.62), 0.06), ((0.2, 0.3), (0.98, 0.34), 0.045), ((0.98, 0.36), (1.82, 0.3), 0.045)):
            p.stroke([a, b], w, (238, 232, 214))
        for x0, y0, x1, y1, c in ((0.72, 0.7, 1.22, 0.92, (170, 92, 74)), (0.12, 0.68, 0.5, 0.9, (150, 84, 70)), (1.36, 0.68, 1.88, 0.92, (170, 92, 74)), (0.12, 0.08, 0.46, 0.26, (140, 144, 150)),
                                  (0.54, 0.08, 0.76, 0.26, (140, 144, 150)), (1.34, 0.08, 1.86, 0.24, (170, 92, 74)), (1.36, 0.38, 1.76, 0.54, (120, 160, 130))):
            p.box(x0 + 0.012, y0 - 0.014, x1 + 0.012, y1 - 0.014, (160, 166, 146))
            p.box(x0, y0, x1, y1, c)
            _rows(p, x0 + 0.04, (y0 + y1) / 2 - 0.01, x1 - x0 - 0.08, 1, 0.1, rng, CREAM, 0.024, 0.7)
        p.disc(0.5, 0.46, 0.2, (130, 170, 190), ry=0.08)
        for k in range(9):
            for x in (0.9, 1.06):
                p.disc(x, 0.1 + k * 0.065, 0.024, (196, 166, 70))
        p.text("影ヶ丘大学 構内図", "round", 0.07, 1.62, 0.575, INK)
        p.disc(0.98, 0.16, 0.03, (40, 92, 150))
    elif i == 2:  # moths, pinned and named
        _frame(p, PAPER, wood)
        for k in range(8):
            x, y = 0.3 + (k % 4) * 0.47, 0.68 if k < 4 else 0.27
            _moth(p, x, y, 0.15 + 0.03 * ((k * 5) % 3), ((150, 116, 74), (96, 110, 92), (178, 150, 104), (110, 92, 112), (84, 102, 122), (168, 122, 80), (124, 128, 96), (146, 132, 116))[k],
                  ((226, 196, 120), (206, 214, 180), (120, 86, 54), (222, 200, 160))[k % 4])
            _rows(p, x - 0.1, y - 0.16, 0.2, 1, 0.1, rng, (96, 84, 66), 0.014, 0.8)
    elif i == 3:  # the ginkgo, a botany plate
        _frame(p, PAPER, wood)
        for x, y, s, c in ((0.5, 0.42, 0.36, (206, 172, 70)), (1.0, 0.5, 0.27, (150, 164, 84)), (1.4, 0.36, 0.22, (190, 178, 84))):
            fan = [(x, y - s * 0.5)] + [(x + s * math.cos(math.radians(a)), y + s * math.sin(math.radians(a)) * 0.95 - (0.13 * s if abs(a - 90) < 6 else 0)) for a in range(20, 161, 7)]
            p.poly(fan, c)
            p.stroke([(x, y - s * 0.5), (x - s * 0.14, y - s * 1.0)], 0.014, (120, 104, 52))
            for a in range(30, 155, 12):
                p.stroke([(x, y - s * 0.45), (x + s * 0.9 * math.cos(math.radians(a)), y + s * 0.84 * math.sin(math.radians(a)))], 0.004, tuple(int(v * 0.82) for v in c))
        for x, y in ((1.7, 0.6), (1.78, 0.5), (1.64, 0.46)):
            p.disc(x, y, 0.055, (212, 160, 92))
            p.disc(x - 0.015, y + 0.02, 0.018, (238, 206, 150))
        p.text("銀杏  GINKGO BILOBA", "round", 0.06, 1.0, 0.86, (84, 70, 48))
        _rows(p, 1.5, 0.2, 0.36, 3, 0.045, rng, (110, 96, 74), 0.013)
    elif i == 4:  # tomorrow's papers
        p.box(0, 0, 2, 1, (232, 230, 222))
        p.box(0, 0.78, 2, 1, NAVY)
        p.text("入学試験 時間割", "loud", 0.12, 0.68, 0.84, CREAM)
        p.text("ENTRANCE EXAM", "caps", 0.08, 1.56, 0.855, (190, 206, 230))
        for k, (when, what) in enumerate((("9:30 - 11:00", "国語  JAPANESE"), ("11:30 - 13:00", "数学  MATHEMATICS"), ("14:00 - 15:20", "英語  ENGLISH"), ("15:50 - 17:10", "理科  SCIENCE"))):
            y = 0.62 - k * 0.17
            p.box(0.08, y - 0.05, 1.92, y + 0.1, (214, 218, 222) if k % 2 else (222, 214, 194))
            p.text(when, "caps", 0.085, 0.45, y, NAVY)
            p.text(what, "round", 0.085, 1.3, y, INK)
    elif i == 5:  # the clubs, on cork
        _frame(p, (164, 122, 82), wood)
        for k, (x, y, w, h, c) in enumerate(((0.09, 0.48, 0.36, 0.44, (232, 190, 96)), (0.52, 0.52, 0.3, 0.4, (128, 172, 186)), (0.88, 0.46, 0.4, 0.46, (236, 232, 220)), (1.35, 0.5, 0.27, 0.4, (196, 206, 160)),
                                             (1.67, 0.46, 0.25, 0.46, (224, 170, 140)), (0.12, 0.07, 0.3, 0.36, (236, 232, 220)), (0.48, 0.08, 0.42, 0.36, (170, 150, 190)), (0.96, 0.06, 0.28, 0.35, (232, 214, 150)),
                                             (1.3, 0.09, 0.34, 0.34, (150, 190, 170)), (1.69, 0.06, 0.24, 0.34, (236, 232, 220)))):
            _sheet(p, x, y, w, h, rng, c, rng.uniform(-4, 4), 4 + k % 3)
            if k % 3 == 0:
                p.disc(x + w / 2, y + h * 0.4, w * 0.24, tuple(int(v * 0.6) for v in c))
    elif i == 6:  # three signboards the clubs paint for the front of their house, each 2/3 wide and 1 high
        for k in range(3):
            x0 = k * 2 / 3
            p.box(x0, 0, x0 + 2 / 3, 1, ((230, 222, 200), (36, 48, 78), (236, 230, 214))[k])
        p.disc(0.3, 0.2, 0.15, (196, 122, 60))
        p.disc(0.3, 0.4, 0.105, (196, 122, 60))
        p.disc(0.3, 0.3, 0.05, INK)
        p.stroke([(0.31, 0.4), (0.43, 0.66)], 0.035, (92, 58, 36))
        p.text("軽音", "brush", 0.3, 0.33, 0.7, INK)
        p.text("部員募集", "loud", 0.12, 0.42, 0.06, (40, 92, 150))
        p.disc(1.0, 0.27, 0.2, (206, 210, 216))
        for a in range(5):
            p.disc(1.0 + 0.11 * math.cos(a * math.tau / 5), 0.27 + 0.11 * math.sin(a * math.tau / 5), 0.045, (36, 48, 78))
        p.text("映画", "brush", 0.3, 1.0, 0.69, (238, 214, 140))
        p.text("冬の上映会", "loud", 0.105, 1.0, 0.53, (230, 230, 226))
        for k in range(6):
            t = math.radians(90 + k * 72)
            if k < 5:
                p.disc(1.66 + 0.1 * math.cos(t), 0.2 + 0.1 * math.sin(t), 0.075, (236, 176, 190))
        p.disc(1.66, 0.2, 0.05, (214, 150, 80))
        p.text("合格", "brush", 0.31, 1.66, 0.68, (36, 76, 130))
        p.text("がんばれ受験生", "loud", 0.082, 1.66, 0.46, INK)
    else:  # the lake and its mountain, in oils
        p.box(0, 0, 2, 1, gold)
        p.box(0.05, 0.05, 1.95, 0.95, (92, 66, 34))
        p.box(0.08, 0.08, 1.92, 0.92, (206, 196, 176))
        for k in range(8):
            p.box(0.08, 0.5 + k * 0.05, 1.92, 0.56 + k * 0.05, (216 - k * 9, 190 - k * 5, 160 + k * 2))
        p.poly([(0.55, 0.46), (0.98, 0.84), (1.06, 0.84), (1.62, 0.46)], (108, 118, 142))
        p.poly([(0.83, 0.71), (0.98, 0.84), (1.06, 0.84), (1.24, 0.72), (1.14, 0.74), (1.06, 0.69), (0.98, 0.75), (0.92, 0.69)], (236, 234, 230))
        p.poly([(0.08, 0.44), (0.08, 0.6), (0.36, 0.56), (0.62, 0.46), (0.62, 0.42)], (64, 84, 78))
        p.poly([(1.92, 0.42), (1.92, 0.62), (1.64, 0.55), (1.34, 0.46), (1.34, 0.42)], (56, 76, 74))
        p.box(0.08, 0.08, 1.92, 0.44, (112, 134, 152))
        for k in range(26):
            y = rng.uniform(0.1, 0.42)
            x = rng.uniform(0.1, 1.5)
            p.box(x, y, x + rng.uniform(0.1, 0.4), y + 0.007, rng.choice(((158, 172, 178), (90, 112, 134), (196, 182, 160))))
        for x, h in ((0.2, 0.62), (0.3, 0.5), (1.78, 0.58)):
            p.box(x - 0.008, 0.08, x + 0.008, 0.08 + h * 0.5, (50, 38, 28))
            for j in range(4):
                p.poly([(x - 0.09 + j * 0.018, 0.14 + j * h * 0.2), (x + 0.09 - j * 0.018, 0.14 + j * h * 0.2), (x, 0.14 + (j + 1.5) * h * 0.2)], (38, 58, 48))


def tatekan_cell(k):
    """Signboard k of cell 6: a third of it, upright."""
    u0, v0, u1, v1 = screen_cell(6)
    return u0 + (u1 - u0) * k / 3 + 0.001, v0, u0 + (u1 - u0) * (k + 1) / 3 - 0.001, v1


def campus():
    pic = _paint(draw_campus, 8, 2, 4, 2.0)
    out = scanlib.to_linear(pic) * (0.62 + 0.12 * scanlib.drift(np.random.default_rng(14), SIZE, 4, 40)[..., None])
    _write("CampusArt.jpg", scanlib.to_srgb(np.clip(out, 0, 1)), 93)


def _write(name, array, quality):
    h, w = array.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False)
    if "normal" in name:
        img.colorspace_settings.name = "Non-Color"
    rgba = np.concatenate([np.clip(array, 0, 1), np.ones((h, w, 1))], axis=-1).astype(np.float32)
    img.pixels.foreach_set(rgba.ravel())
    path = os.path.join(common.TEXTURES, name)
    img.filepath_raw, img.file_format = path, "JPEG"
    img.save(filepath=path, quality=quality)
    bpy.data.images.remove(img)
    print("[nightlife]", name)


def blossoms(size=512, seed=4):
    """A spray of cherry blossom, about 26 flowers and a few buds, on nothing. Pale: each part of the crown tints it."""
    rng = np.random.default_rng(seed)
    v, u = np.mgrid[0:size, 0:size] / size
    rgb = np.ones((size, size, 3), dtype=np.float32) * np.array([0.96, 0.80, 0.86], dtype=np.float32)
    alpha = np.zeros((size, size), dtype=np.float32)
    spots = []
    for _ in range(4000):
        a, d = rng.uniform(0, math.tau), 0.40 * math.sqrt(rng.uniform())
        x, y = 0.5 + d * math.cos(a) * rng.uniform(0.8, 1.08), 0.5 + d * math.sin(a)
        if all(math.hypot(x - p, y - q) > 0.092 for p, q in spots):
            spots.append((x, y))
        if len(spots) >= 34:
            break
    rng.shuffle(spots)
    for x, y in spots:
        r = rng.uniform(0.066, 0.094)
        turn, lean = rng.uniform(0, math.tau), rng.uniform(0.72, 1.0)
        tilt = rng.uniform(0, math.pi)
        du, dv = u - x, v - y
        pu, pv = du * math.cos(tilt) + dv * math.sin(tilt), (-du * math.sin(tilt) + dv * math.cos(tilt)) / lean
        dist, ang = np.hypot(pu, pv) / r, np.arctan2(pv, pu) - turn
        petal = np.mod(ang * 5 / math.tau + 0.5, 1.0) - 0.5  # -0.5 to 0.5 across each petal
        edge = 0.62 + 0.40 * np.cos(math.pi * petal) ** 0.55 - 0.15 * np.exp(-np.square(petal / 0.075))  # (the notch at its tip)
        cover = np.clip((edge - dist) * r * size / 1.3 + 0.5, 0, 1)
        shade = 0.80 + 0.22 * np.clip(dist, 0, 1) - 0.20 * np.exp(-np.square((np.abs(petal) - 0.5) / 0.07)) * np.clip(dist * 1.6, 0, 1)
        shade = shade - 0.035 * np.cos(petal * 40) * np.clip(dist, 0, 1) + rng.uniform(-0.05, 0.05)
        heart = np.exp(-np.square(dist / 0.26))
        base = np.stack([np.ones_like(shade), 0.80 + 0.17 * np.clip(dist, 0, 1), 0.87 + 0.11 * np.clip(dist, 0, 1)], -1)
        flower = base * shade[..., None] * (1 - 0.62 * heart[..., None]) + np.array([0.80, 0.24, 0.42]) * 0.62 * heart[..., None]
        for k in range(9):  # the stamens
            b = turn + math.tau * k / 9 + 0.3
            dot = np.hypot(pu - math.cos(b) * r * 0.40, pv - math.sin(b) * r * 0.40)
            flower = np.where((dot < r * 0.055)[..., None], np.array([0.98, 0.80, 0.42]), flower)
        # (each flower's own soft shadow on the ones under it)
        under = 0.30 * np.exp(-np.square(np.clip(dist - 0.8, 0, None) / 0.35)) * (1 - cover)
        rgb = rgb * (1 - under[..., None])
        rgb = rgb * (1 - cover[..., None]) + flower * cover[..., None]
        alpha = np.maximum(alpha, cover)
    # (past the petals the picture stays pink: a dark one shows as a rim round every flower)
    keep = alpha[..., None]
    rgb = rgb * keep + np.array([0.94, 0.76, 0.83]) * (1 - keep)
    img = bpy.data.images.new("BlossomCard", size, size, alpha=True)
    px = np.dstack([np.clip(rgb, 0, 1), alpha]).astype(np.float32)[::-1]
    img.alpha_mode = "CHANNEL_PACKED"
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = os.path.join(common.TEXTURES, "BlossomCard.png")
    img.file_format = "PNG"
    img.save()


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["rooms", "shutters", "walls"]
    for what in argv:
        globals()[what]()
