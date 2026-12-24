"""Tokyo's vehicles remade in the owner's quality pass (2026-12-23): the taxi, the patrol car, the kei truck and the city
bus. They were extruded side views with black discs for wheels. Now a body is a skin drawn through its cross sections
(rounded in plan and over its shoulders), its wheel arches are cut out of it, its windows are panes in rubber between
pillars that follow the cabin's own curve, and its wheels have a tread, a rim, spokes and nuts.

Each keeps its old box (lanes, colliders and the campus's snowed in copies are measured on it). Front at -Y, on z = 0."""

import math

import bmesh
import bpy

import modelkit as mk
import propkit as pk
from buildkit import Build, ink, ring_mesh, round_rect, steel
from common import srgb
from props import prop


def _mix(a, b, t):
    return a + (b - a) * t


class Shell:
    """A car's lower body: keys [(y, half width, sill, widest height, shoulder height, deck height)] from nose to tail."""

    def __init__(self, keys):
        self.keys = keys

    def at(self, y):
        keys = self.keys
        if y <= keys[0][0]:
            return keys[0][1:]
        for a, b in zip(keys, keys[1:]):
            if y <= b[0]:
                t = (y - a[0]) / (b[0] - a[0])
                return tuple(_mix(p, q, t) for p, q in zip(a[1:], b[1:]))
        return keys[-1][1:]

    def section(self, y):
        """The right half, from the middle of the floor over the side to the middle of the deck."""
        w, low, wide, shoulder, deck = self.at(y)
        return [(0.0, low), (w * 0.8, low), (w * 0.95, low + 0.08), (w * 0.985, low + 0.3), (w, wide), (w * 0.992, _mix(wide, shoulder, 0.6)),
                (w * 0.975, shoulder - 0.12), (w * 0.93, shoulder), (w * 0.8, _mix(shoulder, deck, 0.55)), (w * 0.45, deck - 0.02), (0.0, deck)]

    def side(self, y, z):
        """How far out the body's side stands at (y, z)."""
        pts = self.section(y)[2:8]
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            if z <= z1:
                return _mix(x0, x1, max(0.0, (z - z0) / max(1e-6, z1 - z0)))
        return pts[-1][0]

    def mesh(self, name, mat, step=0.45):
        y0, y1 = self.keys[0][0], self.keys[-1][0]
        ys = sorted({round(k[0], 3) for k in self.keys} | {round(y0 + (y1 - y0) * i / int((y1 - y0) / step), 3) for i in range(int((y1 - y0) / step) + 1)})
        rings = []
        for y in ys:
            half = self.section(y)
            rings.append([(x, y, z) for x, z in half] + [(-x, y, z) for x, z in half[-2:0:-1]])
        return ring_mesh(name, rings, mat, close=True)


class Cabin:
    """The glass house: a plan at the belt line and one at the roof, (front, back, half width) each, the front bowed."""

    def __init__(self, z0, low, z1, high, bow=0.35):
        self.z0, self.low, self.z1, self.high, self.bow = z0, low, z1, high, bow

    def plan(self, t):
        f, b, w = (_mix(p, q, t) for p, q in zip(self.low, self.high))
        return f, b, w + 0.05 * math.sin(math.pi * t)

    def point(self, face, a, t):
        """A point of the surface: face "R"/"L" (a from front to back), "F"/"B" (a from -1 to 1 across)."""
        f, b, w = self.plan(t)
        z = _mix(self.z0, self.z1, t)
        if face in "RL":
            return (w if face == "R" else -w), _mix(f + self.bow, b - self.bow * 0.5, a), z
        if face == "F":
            return a * w, f + self.bow * a * a, z
        return a * w, b - self.bow * 0.5 * a * a, z

    def out(self, face):
        return {"R": (1, 0), "L": (-1, 0), "F": (0, -1), "B": (0, 1)}[face]

    def patch(self, name, face, a0, a1, t0, t1, mat, off=0.02, slant0=0.0, slant1=0.0, n=6, m=4):
        """A pane laid `off` over the surface; slant leans its front and back edges with height."""
        ox, oy = self.out(face)
        bm = bmesh.new()
        grid = []
        for j in range(m + 1):
            t = _mix(t0, t1, j / m)
            lo, hi = a0 + slant0 * j / m, a1 + slant1 * j / m
            row = []
            for i in range(n + 1):
                x, y, z = self.point(face, _mix(lo, hi, i / n), t)
                row.append(bm.verts.new((x + ox * off, y + oy * off, z)))
            grid.append(row)
        for j in range(m):
            for i in range(n):
                f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
                f.normal_update()
                if f.normal.x * ox + f.normal.y * oy < 0:
                    f.normal_flip()
        return mk.smooth(mk._obj_from_bm(name, bm, mat))

    def loop(self, t, grow=0.0, lift=0.0, n=8):
        """The plan's outline at height t, pushed out by `grow`."""
        pts = []
        for face, seq in (("F", [(-1 + 2 * i / n) for i in range(n)]), ("R", [i / n for i in range(n)]), ("B", [(1 - 2 * i / n) for i in range(n)]), ("L", [1 - i / n for i in range(n)])):
            for a in seq:
                x, y, z = self.point(face, a, t)
                f, b, w = self.plan(t)
                cy = (f + b) / 2
                pts.append((x * (1 + grow / w), cy + (y - cy) * (1 + grow / ((b - f) / 2)), z + lift))
        return pts

    def core(self, name, mat):
        return ring_mesh(name, [self.loop(t) for t in (-0.06, 0.0, 0.25, 0.5, 0.75, 1.0)], mat, close=True)

    def roof(self, name, mat, crown=0.24):
        rings = [self.loop(1.0, 0.03, -0.03), self.loop(1.0, 0.05, 0.05), self.loop(1.0, -0.06, crown * 0.5), self.loop(1.0, -0.4, crown * 0.8), self.loop(1.0, -1.1, crown)]
        return ring_mesh(name, rings, mat, close=True)

    def corner(self, name, face, a, mat, r, t0=-0.04, t1=0.985):
        """A pillar up the line where a face starts or ends."""
        pts = [self.point(face, a, _mix(t0, t1, i / 6)) for i in range(7)]
        return pk.sweep(name, pts, r, mat, sides=8)


def cut_arches(body, arches, dark):
    """Cuts a round hole for each wheel [(x sign, y, z, radius, depth, outside x)] out of the body, dark inside."""
    cutters = []
    for s, y, z, r, depth, x in arches:
        cutters.append(mk.cylinder("Cutter", r, depth + 1.0, (s * (x - depth / 2 + 0.5), y, z), rot=(0, 90, 0), mat=dark, verts=36))
    bpy.context.view_layer.update()
    for c in cutters:
        mod = body.modifiers.new("Arch", "BOOLEAN")
        mod.operation, mod.object, mod.solver = "DIFFERENCE", c, "EXACT"
        mod.material_mode = "TRANSFER"
    depsgraph = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(body.evaluated_get(depsgraph), preserve_all_data_layers=True, depsgraph=depsgraph)
    body.modifiers.clear()
    body.data = mesh
    for c in cutters:
        bpy.data.objects.remove(c, do_unlink=True)
    return body


def wheel(b, x, y, r, width, tyre, rim, dark, nut, spokes=5, style="alloy", dual=False):
    """A road wheel: a round shouldered tyre with grooves, a dished rim, its spokes or steel disc, hub and nuts."""
    s = 1 if x > 0 else -1

    def spin(name, prof, mat, segments=20):
        obj = mk.lathe(name, prof, (x, y, r), mat=mat, segments=segments, caps=False)
        obj.rotation_euler = (0, math.radians(90 * s), 0)
        b.add(obj)
        return obj

    h = width / 2
    # (its one groove round the middle: a car has four of these, a street a dozen cars)
    spin("Tyre", [(r * 0.66, -h), (r * 0.9, -h * 1.03), (r * 0.975, -h * 0.85), (r, -h * 0.5), (r, -h * 0.2), (r * 0.955, -h * 0.1),
                  (r * 0.955, h * 0.1), (r, h * 0.2), (r, h * 0.5), (r * 0.975, h * 0.85), (r * 0.9, h * 1.03), (r * 0.66, h)], tyre)
    dish = h * (0.35 if style == "alloy" else -0.1 if dual else 0.2)
    spin("Rim", [(r * 0.67, h * 1.02), (r * 0.63, h * 1.03), (r * 0.59, h * 0.8), (r * 0.57, dish - 0.12)], rim)
    spin("Well", [(r * 0.58, dish - 0.12), (0.0, dish - 0.14)], dark)
    if style == "alloy":
        for k in range(spokes):
            a = math.tau * k / spokes
            for da in (-0.17, 0.17):
                p0 = (x + s * (dish + 0.1), y + math.cos(a + da * 1.9) * r * 0.13, r + math.sin(a + da * 1.9) * r * 0.13)
                p1 = (x + s * (h * 0.78), y + math.cos(a + da) * r * 0.6, r + math.sin(a + da) * r * 0.6)
                b.add(mk.tube("Spoke", p0, p1, r * 0.055, mat=rim, verts=5))
    else:
        spin("Disc", [(r * 0.58, dish - 0.02), (r * 0.42, dish + 0.12), (r * 0.26, dish + 0.12), (r * 0.22, dish + 0.02), (0.0, dish + 0.02)], rim)
        for k in range(8):
            a = math.tau * (k + 0.5) / 8
            b.add(mk.cylinder("Hole", r * 0.055, 0.02, (x + s * (dish + 0.07), y + math.cos(a) * r * 0.47, r + math.sin(a) * r * 0.47), rot=(0, 90, 0), mat=dark, verts=6))
    hub = dish + (0.12 if style == "alloy" else 0.1)
    b.add(mk.cylinder("Hub", r * 0.17, 0.12, (x + s * hub, y, r), rot=(0, 90, 0), mat=rim, verts=14), mk.cylinder("HubCap", r * 0.1, 0.05, (x + s * (hub + 0.07), y, r), rot=(0, 90, 0), mat=nut, verts=12))
    for k in range(5):
        a = math.tau * (k + 0.5) / 5
        ro = r * (0.13 if style == "alloy" else 0.34)
        b.add(mk.cylinder("Nut", r * 0.028, 0.05, (x + s * (hub + 0.065 if style == "alloy" else dish + 0.13), y + math.cos(a) * ro, r + math.sin(a) * ro), rot=(0, 90, 0), mat=nut, verts=5))


def lamp(b, x, y, z, w, h, turn, bowl, lens, bulb, depth=0.2, amber=None):
    """A headlamp let into the nose: a dark frame, a chrome bowl, two round reflectors behind the lens and the turn light."""
    s = 1 if x > 0 else -1
    a = math.radians(turn * s)

    def put(dx, dy):
        return x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a)

    def plate(name, ww, hh, thick, dx, dy, dz, mat, r=0.08):
        px, py = put(dx, dy)
        obj = mk.extrude_shape(name, round_rect(ww, hh, r, 2), thick, (px, py, z + dz), rot=(90, 0, turn * s), mat=mat, bevel=0.012)
        b.add(obj)

    plate("LampFrame", w + 0.12, h + 0.12, depth, 0, 0.0, 0, bulb, 0.1)
    plate("LampBowl", w, h, 0.05, 0, -depth / 2, 0, bowl)
    inner = w * 0.36
    for k in (-1, 1):
        px, py = put(k * w * 0.2 - s * w * 0.12, -depth / 2 - 0.035)
        b.add(mk.cylinder("Reflector", min(h * 0.42, inner / 2), 0.03, (px, py, z), rot=(90, 0, turn * s), mat=lens, verts=14), mk.torus("ReflectorRim", min(h * 0.43, inner / 2 + 0.01), 0.018, (px, py - 0.012, z), rot=(90, 0, turn * s), mat=bulb, major_segments=14, minor_segments=3))
    if amber is not None:
        plate("Turn", w * 0.17, h * 0.8, 0.04, s * w * 0.39, -depth / 2 - 0.03, 0, amber, 0.04)


def _paint(name, rgb):
    return pk.paint(name, rgb, rough=0.18, wear=5)


def _seam(b, shell, points, mat, r=0.022):
    """A shut line down the body's right and left sides through [(y, z)]."""
    pts = []
    for (y0, z0), (y1, z1) in zip(points, points[1:]):
        n = max(1, int(math.hypot(y1 - y0, z1 - z0) / 0.4))
        pts += [(_mix(y0, y1, i / n), _mix(z0, z1, i / n)) for i in range(n)]
    pts.append(points[-1])
    for s in (-1, 1):
        b.add(pk.sweep("Seam", [(s * (shell.side(y, z) + 0.004), y, z) for y, z in pts], r, mat, sides=4))


def _handle(b, shell, y, z, mat, well):
    for s in (-1, 1):
        x = shell.side(y, z)
        b.add(mk.box("HandleWell", (0.03, 0.62, 0.2), (s * (x + 0.002), y, z), mat=well), mk.box("Handle", (0.06, 0.66, 0.08), (s * (x + 0.055), y, z + 0.02), mat=mat, bevel=0.025, segments=2))


def _arch_lip(b, shell, y, r, z, mat, low):
    for s in (-1, 1):
        pts = []
        for k in range(13):
            a = math.pi * (-0.12 + 1.24 * k / 12)
            py, pz = y + math.cos(a) * r, z + math.sin(a) * r
            if pz > low:
                pts.append((s * (shell.side(py, pz) + 0.0), py, pz))
        b.add(pk.sweep("ArchLip", pts, 0.045, mat, sides=5))


def _mirror(b, x, y, z, reach, paint, dark, glass):
    for s in (-1, 1):
        b.add(pk.sweep("MirrorArm", [(s * x, y, z - 0.12), (s * (x + reach * 0.5), y - 0.02, z - 0.05), (s * (x + reach * 0.75), y, z)], 0.055, dark, sides=6),
              pk.rounded("Mirror", (0.52, 0.32, 0.44), (s * (x + reach - 0.26), y, z + 0.08), paint, r=0.1), mk.box("MirrorGlass", (0.42, 0.02, 0.33), (s * (x + reach - 0.26), y + 0.165, z + 0.08), mat=glass))


def _plate(b, y, z, text, ground, inkm, dark, face=-1, w=1.32, h=0.66):
    b.add(mk.box("PlateFrame", (w + 0.1, 0.05, h + 0.1), (0, y, z), mat=dark, bevel=0.015), mk.box("Plate", (w, 0.02, h), (0, y + face * 0.032, z), mat=ground))
    turn = (90, 0, 0) if face < 0 else (90, 0, 180)
    top, bottom = text
    b.words("PlateTop", top, 0.17, (0, y + face * 0.044, z + h * 0.27), inkm, rot=turn)
    b.words("PlateNumber", bottom, 0.32, (0, y + face * 0.044, z - h * 0.13), inkm, rot=turn)


class Mats:
    """What every car here is made of besides its paint."""

    def __init__(self, p):
        self.glass = pk.dark_glass(p + "Glass_Plastic", (16, 22, 32))
        self.rubber = pk.plastic(p + "Rubber_Plastic", (16, 16, 18), rough=0.6)
        self.dark = ink(p + "Dark_Plastic", (9, 9, 11), 0.8)
        self.trim = pk.plastic(p + "Trim_Plastic", (30, 31, 34), rough=0.5)
        self.chrome = steel(p + "Bright_Chrome", 184, 0.14, 0.9)
        self.tyre = pk.rubber(p + "Tyre")
        self.rim = steel(p + "Rim_Steel", 160, 0.24, 0.85)
        self.lens = ink(p + "Lens_Plastic", (232, 236, 238), 0.08)
        self.bowl = ink(p + "Bowl_Chrome", (150, 156, 162), 0.12)
        self.amber = pk.plastic(p + "Amber_Plastic", (226, 128, 30), rough=0.15)
        self.red = pk.plastic(p + "Tail_Plastic", (168, 18, 22), rough=0.12)
        self.white = ink(p + "White_Paint", (234, 234, 228), 0.5)
        self.ink = ink(p + "Print_Paint", (30, 78, 52), 0.6)
        self.sheen = ink(p + "Sheen_Plastic", (54, 68, 86), 0.08)


def _wiper(b, x0, y0, z0, x1, y1, z1, m):
    b.add(pk.sweep("Wiper", [(x0, y0, z0), (x1, y1, z1)], 0.03, m.dark, sides=5), mk.cylinder("WiperPivot", 0.07, 0.1, (x0, y0, z0), mat=m.dark, verts=8))


@prop("Taxi", pivot="bottom", material="SmoothPlastic", collide=True, texture=1024, set="Cars")
def taxi():
    """A tall Tokyo taxi in deep indigo, round nosed: its roof lamp and the flag in the windscreen lit, orange bands, a sliding
    rear door on its rail, the fare sticker, chrome grille, alloy wheels in cut arches."""
    b, m = Build(letters=0.0), Mats("TX_")
    paint, band = _paint("TX_Paint", (26, 33, 66)), pk.plastic("TX_Band_Plastic", (236, 146, 36))
    shell = Shell([(-7.62, 2.1, 1.0, 1.55, 2.1, 2.2), (-7.5, 2.42, 0.9, 1.6, 2.32, 2.46), (-7.1, 2.72, 0.8, 1.7, 2.58, 2.78), (-6.2, 2.88, 0.72, 1.75, 2.82, 3.02), (-4.8, 2.95, 0.68, 1.8, 3.0, 3.22),
                   (-2.0, 2.95, 0.66, 1.8, 3.06, 3.12), (5.0, 2.95, 0.68, 1.8, 3.14, 3.18), (6.9, 2.9, 0.78, 1.8, 3.14, 3.16), (7.5, 2.74, 0.88, 1.8, 3.0, 3.02), (7.64, 2.5, 1.0, 1.8, 2.8, 2.84)])
    body = shell.mesh("Body", paint)
    fy, ry, r = -4.95, 5.1, 1.12
    cut_arches(body, [(s, y, r, r + 0.17, 1.1, 2.95) for s in (-1, 1) for y in (fy, ry)], m.dark)
    b.add(body)
    cab = Cabin(3.06, (-4.72, 7.0, 2.8), 5.78, (-3.02, 6.42, 2.44))
    b.add(cab.core("Glass", m.glass), cab.roof("Roof", paint, crown=0.26))
    # the cabin's metal: a sill along the belt, a rail over the windows, pillars; panes in rubber between them
    for f in "RL":
        b.add(cab.patch("Belt", f, 0.0, 1.0, -0.05, 0.05, m.chrome, 0.035, n=10, m=1), cab.patch("Rail", f, -0.02, 1.0, 0.9, 1.0, paint, 0.03, n=10, m=1))
        for a, w, dark in ((0.115, 0.03, True), (0.43, 0.055, True), (0.735, 0.05, True), (0.93, 0.15, False)):
            b.add(cab.patch("Pillar", f, a - w / 2, a + w / 2, 0.0, 0.95, m.rubber if dark else paint, 0.028, n=2, m=5))
        for a0, a1 in ((0.15, 0.39), (0.47, 0.7)):
            b.add(cab.patch("Sheen", f, a0 + 0.05, a0 + 0.1, 0.12, 0.84, m.sheen, 0.012, slant0=0.05, slant1=0.05, n=1), cab.patch("Rubber", f, a0 - 0.012, a1 + 0.012, 0.05, 0.085, m.rubber, 0.026, m=1), cab.patch("Rubber", f, a0 - 0.012, a1 + 0.012, 0.87, 0.9, m.rubber, 0.026, m=1))
        b.add(cab.corner("APillar", f, 0.0, paint, 0.12), cab.corner("DPillar", f, 1.0, paint, 0.16))
    for f, t1 in (("F", 0.94), ("B", 0.94)):
        b.add(cab.patch("Header", f, -1, 1, t1, 1.0, paint, 0.03, n=8, m=1), cab.patch("Cowl", f, -0.96, 0.96, -0.02, 0.06, m.rubber, 0.03, n=8, m=1))
        b.add(cab.patch("Sheen", f, -0.7, -0.55, 0.1, 0.9, m.sheen, 0.012, slant0=0.3, slant1=0.3, n=1))
    _wiper(b, 0.3, -4.86, 3.2, -1.7, -4.3, 3.42, m)
    _wiper(b, 2.0, -4.62, 3.18, 0.35, -4.62, 3.36, m)
    # the nose: chrome grille, lamps, bumper with its mouth and fog lamps
    b.add(mk.extrude_shape("GrilleFrame", round_rect(2.7, 0.62, 0.12), 0.18, (0, -7.6, 1.98), rot=(90, 0, 0), mat=m.chrome, bevel=0.02), mk.extrude_shape("Grille", round_rect(2.5, 0.46, 0.08), 0.06, (0, -7.69, 1.98), rot=(90, 0, 0), mat=m.dark))
    for k in range(4):
        b.box("GrilleBar", (-1.2, -7.75, 1.81 + k * 0.1), (1.2, -7.71, 1.85 + k * 0.1), m.chrome)
    b.add(mk.cylinder("Badge", 0.15, 0.05, (0, -7.76, 1.98), rot=(90, 0, 0), mat=m.chrome, verts=16))
    for s in (-1, 1):
        lamp(b, s * 1.92, -7.6, 2.08, 1.05, 0.52, 16, m.bowl, m.lens, m.dark, amber=m.amber)
    bumper = [[(x, y, z) for x, y in ((-2.88, -6.35), (-2.84, -7.1), (-2.5, -7.55), (-1.5, -7.74), (0, -7.78), (1.5, -7.74), (2.5, -7.55), (2.84, -7.1), (2.88, -6.35), (2.6, -6.3), (0, -7.2), (-2.6, -6.3))] for z in (0.62, 0.74, 1.4, 1.5)]
    b.add(ring_mesh("BumperF", bumper, paint, close=True), mk.extrude_shape("Mouth", round_rect(2.4, 0.34, 0.1), 0.05, (0, -7.785, 0.95), rot=(90, 0, 0), mat=m.dark))
    for s in (-1, 1):
        b.add(mk.cylinder("Fog", 0.17, 0.06, (s * 1.95, -7.7, 0.98), rot=(90, 0, 12 * s), mat=m.lens, verts=16), mk.torus("FogRim", 0.18, 0.025, (s * 1.95, -7.73, 0.98), rot=(90, 0, 12 * s), mat=m.dark, major_segments=16, minor_segments=4))
    _plate(b, -7.86, 1.38, ("品川 500", "あ 12-34"), m.white, m.ink, m.dark)
    # the tail: hatch, tall lamps, plate, badge
    rear = [[(x, y, z) for x, y in ((-2.88, 6.5), (-2.8, 7.2), (-2.4, 7.6), (0, 7.78), (2.4, 7.6), (2.8, 7.2), (2.88, 6.5), (2.6, 6.4), (0, 7.2), (-2.6, 6.4))] for z in (0.66, 0.78, 1.45, 1.56)]
    b.add(ring_mesh("BumperR", rear, paint, close=True), mk.box("BumperStrip", (4.2, 0.05, 0.2), (0, 7.76, 1.0), mat=m.trim, bevel=0.02))
    for s in (-1, 1):
        b.add(mk.extrude_shape("TailFrame", round_rect(0.62, 1.1, 0.1, 2), 0.2, (s * 2.22, 7.56, 2.32), rot=(90, 0, -12 * s), mat=m.dark, bevel=0.012), mk.extrude_shape("Tail", round_rect(0.54, 0.62, 0.08, 2), 0.06, (s * 2.24, 7.67, 2.52), rot=(90, 0, -12 * s), mat=m.red, bevel=0.012),
              mk.extrude_shape("TailTurn", round_rect(0.54, 0.18, 0.05), 0.06, (s * 2.24, 7.67, 2.08), rot=(90, 0, -12 * s), mat=m.amber), mk.extrude_shape("Reverse", round_rect(0.54, 0.16, 0.05), 0.06, (s * 2.24, 7.67, 1.88), rot=(90, 0, -12 * s), mat=m.lens))
    b.add(mk.box("HatchGrip", (1.9, 0.08, 0.14), (0, 7.66, 2.56), mat=m.chrome, bevel=0.03))
    _plate(b, 7.72, 2.12, ("品川 500", "あ 12-34"), m.white, m.ink, m.dark, face=1)
    # sides: shut lines, the sliding door's rail, handles, bands, sill
    front_door = [(-3.3, 0.95), (-3.62, 1.9), (-3.5, 3.04)]
    _seam(b, shell, front_door, m.dark)
    _seam(b, shell, [(0.4, 3.08), (0.4, 0.92), (-3.3, 0.92)], m.dark)
    _seam(b, shell, [(0.46, 0.92), (3.55, 0.92), (3.75, 2.2), (4.3, 3.1)], m.dark)
    _seam(b, shell, [(4.3, 2.72), (6.7, 2.72)], m.chrome, 0.035)
    _seam(b, shell, [(-6.4, 0.72 + 0.1), (-6.3, 0.85)], m.dark)
    _handle(b, shell, -0.25, 2.62, m.chrome, m.dark)
    _handle(b, shell, 1.1, 2.62, m.chrome, m.dark)
    for y in (fy, ry):
        _arch_lip(b, shell, y, r + 0.19, r, paint, 0.75)
    for s in (-1, 1):
        for z0, z1 in ((2.1, 2.26), (2.32, 2.37)):
            pts = [(s * (shell.side(y, (z0 + z1) / 2) + 0.006), y, (z0 + z1) / 2) for y in (-3.4, 0.0, 3.5)]
            b.add(mk.box("Band", (0.02, 6.9, z1 - z0), (pts[1][0], 0.05, pts[1][2]), mat=band))
        b.box("Sill", (s * 2.7, -3.55, 0.5), (s * 2.9, 3.6, 0.72), m.trim, bevel=0.03)
        b.add(pk.text("Company", "KAGE TAXI", 0.4, (s * 2.962, -1.6, 1.58), m.white, rot=(90, 0, 90 * s)))
        b.add(mk.box("Fare", (0.012, 0.62, 0.4), (s * 2.955, 1.9, 1.5), mat=band), mk.box("FarePrint", (0.014, 0.46, 0.06), (s * 2.957, 1.9, 1.56), mat=m.dark), mk.box("FarePrint", (0.014, 0.34, 0.05), (s * 2.957, 1.9, 1.44), mat=m.dark))
        for y in (fy, ry):
            wheel(b, s * 2.42, y, r, 0.82, m.tyre, m.rim, m.dark, m.chrome)
    _mirror(b, 2.75, -4.1, 3.3, 0.9, paint, m.dark, m.sheen)
    b.box("Under", (-2.3, -6.9, 0.45), (2.3, 6.9, 0.8), m.dark)
    # the roof: lamp on its foot, aerial
    b.add(pk.rounded("LampBase", (1.7, 0.62, 0.22), (0, -0.8, 6.12), m.dark, r=0.05), pk.sweep("Aerial", [(0.9, 5.4, 6.0), (0.9, 6.1, 6.5)], 0.02, m.dark, sides=4))
    b.lit(pk.rounded("Lamp", (1.46, 0.46, 0.7), (0, -0.8, 6.53), pk.glow("TX_Lamp", (255, 220, 120), 4), r=0.18))
    b.words("LampText", "TAXI", 0.42, (0, -1.045, 6.54), m.dark)
    b.words("LampText", "TAXI", 0.42, (0, -0.555, 6.54), m.dark, rot=(90, 0, 180))
    fx, fy_, fz = cab.point("F", 0.5, 0.22)
    b.lit(mk.box("Flag", (0.95, 0.04, 0.4), (fx, fy_ - 0.05, fz), rot=(-32, 0, 0), mat=pk.glow("TX_Flag", (255, 60, 60), 4)))
    return b.done()


def saloon(b, m, lower, roof):
    """A long saloon's body in two colours: the skin with its arches cut, the glass house, wipers, shut lines, handles,
    mirrors and wheels. Returns its shell."""
    shell = Shell([(-8.1, 2.3, 1.0, 1.5, 2.0, 2.08), (-7.95, 2.6, 0.9, 1.55, 2.2, 2.34), (-7.5, 2.86, 0.8, 1.65, 2.42, 2.6), (-6.4, 3.02, 0.72, 1.7, 2.62, 2.86), (-4.9, 3.1, 0.66, 1.75, 2.82, 3.06),
                   (-2.0, 3.1, 0.64, 1.75, 2.92, 2.98), (4.0, 3.1, 0.66, 1.75, 2.98, 3.02), (5.6, 3.08, 0.7, 1.75, 2.98, 3.1), (7.2, 2.98, 0.8, 1.75, 2.94, 3.08), (7.95, 2.78, 0.9, 1.75, 2.8, 2.9), (8.12, 2.5, 1.02, 1.75, 2.6, 2.66)])
    body = shell.mesh("Body", lower)
    fy, ry, r = -5.2, 5.3, 1.14
    cut_arches(body, [(s, y, r, r + 0.17, 1.1, 3.1) for s in (-1, 1) for y in (fy, ry)], m.dark)
    b.add(body)
    cab = Cabin(2.9, (-4.95, 5.75, 2.86), 5.14, (-2.35, 3.3, 2.28), bow=0.4)
    b.add(cab.core("Glass", m.glass), cab.roof("Roof", roof, crown=0.24))
    for f in "RL":
        b.add(cab.patch("Belt", f, 0.0, 1.0, -0.06, 0.05, m.chrome, 0.035, n=10, m=1), cab.patch("Rail", f, -0.02, 1.02, 0.9, 1.0, roof, 0.03, n=10, m=1))
        b.add(cab.patch("BPillar", f, 0.475, 0.545, 0.0, 0.95, m.rubber, 0.028, n=2, m=5), cab.patch("CPillar", f, 0.82, 1.0, 0.0, 0.95, roof, 0.028, slant0=0.02, n=3, m=5), cab.patch("Quarter", f, 0.13, 0.15, 0.0, 0.92, m.rubber, 0.028, slant0=0.0, n=1, m=5))
        for a0, a1 in ((0.17, 0.46), (0.56, 0.8)):
            b.add(cab.patch("Sheen", f, a0 + 0.05, a0 + 0.09, 0.12, 0.84, m.sheen, 0.012, slant0=0.05, slant1=0.05, n=1), cab.patch("Rubber", f, a0 - 0.02, a1 + 0.02, 0.05, 0.09, m.rubber, 0.026, m=1), cab.patch("Rubber", f, a0 - 0.02, a1 + 0.02, 0.86, 0.9, m.rubber, 0.026, m=1))
        b.add(cab.corner("APillar", f, 0.0, roof, 0.11), cab.corner("CPillarEdge", f, 1.0, roof, 0.13))
    for f in "FB":
        b.add(cab.patch("Header", f, -1, 1, 0.94, 1.0, roof, 0.03, n=8, m=1), cab.patch("Cowl", f, -0.96, 0.96, -0.03, 0.05, m.rubber, 0.03, n=8, m=1), cab.patch("Sheen", f, -0.7, -0.55, 0.1, 0.9, m.sheen, 0.012, slant0=0.3, slant1=0.3, n=1))
    _wiper(b, 0.3, -5.05, 3.12, -1.7, -4.3, 3.36, m)
    _wiper(b, 2.0, -4.85, 3.1, 0.4, -4.5, 3.32, m)
    # shut lines
    _seam(b, shell, [(-3.35, 0.9), (-3.75, 1.9), (-3.6, 2.9)], m.dark)
    _seam(b, shell, [(0.55, 2.94), (0.55, 0.9), (-3.35, 0.9)], m.dark)
    _seam(b, shell, [(0.6, 0.9), (3.35, 0.9), (3.85, 1.9), (4.3, 2.96)], m.dark)
    for name, y0, y1 in (("BonnetLine", -7.6, -4.9), ("BootLine", 5.9, 7.8)):  # (along the deck's own edge)
        for sx in (-1, 1):
            pts = []
            for k in range(9):
                y = _mix(y0, y1, k / 8)
                w, _, _, shoulder, deck = shell.at(y)
                pts.append((sx * w * 0.8, y, _mix(shoulder, deck, 0.55) + 0.008))
            b.add(pk.sweep(name, pts, 0.02, m.dark, sides=4))
    _handle(b, shell, -0.05, 2.55, m.chrome, m.dark)
    _handle(b, shell, 2.95, 2.55, m.chrome, m.dark)
    for y in (fy, ry):
        _arch_lip(b, shell, y, r + 0.19, r, lower, 0.75)
    for s in (-1, 1):
        b.box("Sill", (s * 2.85, -3.7, 0.48), (s * 3.05, 3.7, 0.7), m.trim, bevel=0.03)
        for y in (fy, ry):
            wheel(b, s * 2.55, y, r, 0.84, m.tyre, m.rim, m.dark, m.chrome, style="steel")
    _mirror(b, 2.9, -4.0, 3.12, 0.9, roof, m.dark, m.sheen)
    b.box("Under", (-2.4, -7.3, 0.45), (2.4, 7.3, 0.8), m.dark)
    return shell


def bumpers(b, m, paint):
    """The saloon's bumpers, its mouth, tail lamps and pipes."""
    bumper = [[(x, y, z) for x, y in ((-3.02, -6.7), (-2.98, -7.5), (-2.6, -8.0), (-1.5, -8.2), (0, -8.24), (1.5, -8.2), (2.6, -8.0), (2.98, -7.5), (3.02, -6.7), (2.7, -6.6), (0, -7.6), (-2.7, -6.6))] for z in (0.6, 0.72, 1.3, 1.4)]
    b.add(ring_mesh("BumperF", bumper, paint, close=True), mk.extrude_shape("Mouth", round_rect(3.0, 0.3, 0.1), 0.05, (0, -8.245, 0.86), rot=(90, 0, 0), mat=m.dark))
    rear = [[(x, y, z) for x, y in ((-3.02, 6.9), (-2.96, 7.6), (-2.6, 8.05), (0, 8.26), (2.6, 8.05), (2.96, 7.6), (3.02, 6.9), (2.7, 6.8), (0, 7.6), (-2.7, 6.8))] for z in (0.66, 0.78, 1.4, 1.52)]
    b.add(ring_mesh("BumperR", rear, paint, close=True), mk.box("BumperStrip", (4.4, 0.05, 0.18), (0, 8.24, 0.96), mat=m.trim, bevel=0.02))
    for s in (-1, 1):
        b.add(mk.extrude_shape("TailFrame", round_rect(1.35, 0.62, 0.1, 2), 0.2, (s * 1.98, 8.08, 2.18), rot=(90, 0, -3 * s), mat=m.dark, bevel=0.012), mk.extrude_shape("Tail", round_rect(0.8, 0.52, 0.08, 2), 0.06, (s * 2.2, 8.2, 2.18), rot=(90, 0, -3 * s), mat=m.red, bevel=0.012),
              mk.extrude_shape("TailTurn", round_rect(0.4, 0.24, 0.05), 0.06, (s * 1.58, 8.2, 2.32), rot=(90, 0, -3 * s), mat=m.amber), mk.extrude_shape("Reverse", round_rect(0.4, 0.22, 0.05), 0.06, (s * 1.58, 8.2, 2.05), rot=(90, 0, -3 * s), mat=m.lens))
        b.add(mk.cylinder("Pipe", 0.12, 0.4, (s * 1.7, 8.1, 0.62), rot=(90, 0, 0), mat=m.chrome, verts=12))


@prop("Car", pivot="bottom", material="SmoothPlastic", collide=True, texture=1024, set="Cars")
def car():
    """A black saloon parked at the campus, its lamps lit: the patrol car's body in black, chrome round its windows, down its
    flanks and in its grille, fitted into the box the parking was laid out round (build_props.FIT_TO_KEPT)."""
    b, m = Build(letters=0.0), Mats("CR_")
    black = _paint("CRBlack_Paint", (17, 17, 21))
    shell = saloon(b, m, black, black)
    bumpers(b, m, black)
    b.add(mk.extrude_shape("GrilleFrame", round_rect(2.5, 0.56, 0.1), 0.16, (0, -8.08, 1.9), rot=(90, 0, 0), mat=m.chrome, bevel=0.02), mk.extrude_shape("Grille", round_rect(2.3, 0.42, 0.07), 0.05, (0, -8.17, 1.9), rot=(90, 0, 0), mat=m.dark))
    for k in range(3):
        b.box("GrilleBar", (-1.1, -8.22, 1.76 + k * 0.12), (1.1, -8.18, 1.8 + k * 0.12), m.chrome)
    for s in (-1, 1):
        lamp(b, s * 2.08, -8.04, 1.94, 1.1, 0.46, 16, m.bowl, m.lens, m.dark, amber=m.amber)
        b.lit(mk.cylinder("HeadLit", 0.17, 0.03, (s * 1.76, -8.24, 1.94), rot=(90, 0, 16 * s), mat=pk.glow("Car_Head", (255, 236, 200), 5), verts=18),
              mk.extrude_shape("TailLit", round_rect(0.66, 0.2, 0.05), 0.04, (s * 2.2, 8.24, 2.06), rot=(90, 0, -3 * s), mat=pk.glow("Car_Tail", (220, 30, 36), 4)))
    _plate(b, -8.3, 1.3, ("品川 300", "さ 20-45"), m.white, m.ink, m.dark)
    _plate(b, 8.2, 2.14, ("品川 300", "さ 20-45"), m.white, m.ink, m.dark, face=1)
    _seam(b, shell, [(-3.7, 1.72), (3.9, 1.72)], m.chrome, 0.045)
    return b.done()


@prop("PoliceCar", pivot="bottom", material="SmoothPlastic", collide=True, texture=1024, set="Cars",
      lights=[dict(at=(0, 0, 6.2), kind="point", color=(255, 40, 40), range=14, brightness=1.2)])
def police_car():
    """A patrol car: a long black and white saloon with a round bonnet, the light bar with its clear middle and speakers, the
    force's name and POLICE on its doors, chrome grille with red lamps in it, aerials, push bar and steel wheels."""
    b, m = Build(letters=0.0), Mats("PC_")
    white, black = _paint("PCWhite_Paint", (232, 233, 230)), _paint("PCBlack_Paint", (18, 18, 22))
    saloon(b, m, white, black)
    # nose
    b.add(mk.extrude_shape("GrilleFrame", [(-1.5, 0.3), (1.5, 0.3), (1.3, -0.3), (-1.3, -0.3)][::-1], 0.2, (0, -8.05, 1.86), rot=(90, 0, 0), mat=m.chrome, bevel=0.03), mk.extrude_shape("Grille", [(-1.38, 0.22), (1.38, 0.22), (1.2, -0.22), (-1.2, -0.22)][::-1], 0.05, (0, -8.16, 1.86), rot=(90, 0, 0), mat=m.dark))
    for k in range(9):
        b.box("GrilleBar", (-1.15 + k * 0.28, -8.21, 1.66), (-1.11 + k * 0.28, -8.18, 2.06), m.chrome)
    for s in (-1, 1):
        lamp(b, s * 2.08, -8.04, 1.94, 1.1, 0.46, 16, m.bowl, m.lens, m.dark, amber=m.amber)
        b.lit(mk.cylinder("GrilleRed", 0.13, 0.05, (s * 0.75, -8.21, 1.86), rot=(90, 0, 0), mat=pk.glow("PC_Red", (255, 30, 30), 5), verts=14))
    bumpers(b, m, white)
    _plate(b, -8.3, 1.3, ("品川 800", "は 1-10"), m.white, m.ink, m.dark)
    # the shield over the grille, gold
    b.add(mk.cylinder("Star", 0.16, 0.05, (0, -8.2, 1.98), rot=(90, 0, 0), mat=pk.metal("PC_Brass", (196, 156, 70), (216, 178, 92), rough=0.25, metallic=0.9), verts=5))
    _plate(b, 8.2, 2.14, ("品川 800", "は 1-10"), m.white, m.ink, m.dark, face=1)
    for s in (-1, 1):
        b.add(mk.box("Rub", (0.05, 6.6, 0.16), (s * 3.11, 0.1, 1.72), mat=black, bevel=0.02))
        b.add(pk.text("Force", "警視庁", 0.52, (s * 3.095, -1.4, 2.2), black, rot=(90, 0, 90 * s)), pk.text("Police", "POLICE", 0.42, (s * 3.1, 1.95, 2.2), black, rot=(90, 0, 90 * s)))
    # the light bar: two red domes, the clear middle with its speakers, on feet over the roof
    clear = ink("PCBar_Plastic", (184, 190, 196), 0.15)
    b.add(pk.rounded("BarBase", (4.4, 1.1, 0.14), (0, -0.4, 5.6), m.dark, r=0.04), pk.rounded("BarMiddle", (1.0, 0.95, 0.46), (0, -0.4, 5.88), clear, r=0.12))
    for k in range(4):
        b.box("Speaker", (-0.36, -0.885, 5.76 + k * 0.08), (0.36, -0.87, 5.8 + k * 0.08), m.dark)
    for s in (-1, 1):
        b.lit(pk.rounded("BarRed", (1.55, 1.0, 0.52), (s * 1.36, -0.4, 5.93), pk.glow("PC_Red", (255, 30, 30), 5), r=0.2))
        b.box("BarFoot", (s * 1.7, -0.7, 5.3), (s * 1.95, -0.1, 5.56), m.dark, bevel=0.02)
        b.add(pk.sweep("Aerial", [(s * 0.9, 6.3, 3.06), (s * 0.95, 6.6, 4.9)], 0.02, m.dark, sides=4))
    return b.done()


def _crate(b, x, y, z, w, d, h, mat, load, fill):
    """A plastic crate: ribbed walls, a rolled rim, grips, something in it."""
    b.box("CrateFloor", (x - w / 2 + 0.05, y - d / 2 + 0.05, z), (x + w / 2 - 0.05, y + d / 2 - 0.05, z + 0.08), mat)
    for s in (-1, 1):
        b.box("CrateWall", (x + s * w / 2, y - d / 2, z), (x + s * (w / 2 - 0.07), y + d / 2, z + h), mat)
        b.box("CrateWall", (x - w / 2, y + s * d / 2, z), (x + w / 2, y + s * (d / 2 - 0.07), z + h), mat)
        b.box("CrateRim", (x + s * (w / 2 + 0.03), y - d / 2 - 0.03, z + h - 0.1), (x + s * (w / 2 - 0.1), y + d / 2 + 0.03, z + h), mat)
        b.box("CrateRim", (x - w / 2 - 0.03, y + s * (d / 2 + 0.03), z + h - 0.1), (x + w / 2 + 0.03, y + s * (d / 2 - 0.1), z + h), mat)
        for k in range(5):
            t = -0.4 + 0.2 * k
            b.box("CrateRib", (x + s * (w / 2 + 0.03), y + t * d - 0.03, z + 0.02), (x + s * w / 2, y + t * d + 0.03, z + h - 0.08), mat)
            b.box("CrateRib", (x + t * w - 0.03, y + s * (d / 2 + 0.03), z + 0.02), (x + t * w + 0.03, y + s * d / 2, z + h - 0.08), mat)
        b.box("CrateGrip", (x - 0.28, y + s * (d / 2 + 0.012), z + h - 0.36), (x + 0.28, y + s * (d / 2 - 0.02), z + h - 0.2), fill)
    if load == "greens":
        green = pk.paint("KTCabbage_Leaf", (118, 156, 74), rough=0.7, wear=24)
        for i in range(3):
            for j in range(3):
                b.add(mk.sphere("Cabbage", 0.34, (x + (i - 1) * w * 0.29, y + (j - 1) * d * 0.29, z + h - 0.16 + 0.05 * ((i + j) % 2)), scale=(1, 1, 0.8), mat=green, segments=8, rings=5))
    else:
        b.box("CrateDark", (x - w / 2 + 0.07, y - d / 2 + 0.07, z + h * 0.45), (x + w / 2 - 0.07, y + d / 2 - 0.07, z + h * 0.5), fill)
        glass = pk.plastic("KTBottle_Plastic", (66, 40, 22), rough=0.12)
        cap = ink("KTCap_Chrome", (196, 170, 96), 0.3)
        for i in range(5):
            for j in range(4):
                p = (x + (i - 2) * w * 0.18, y + (j - 1.5) * d * 0.22, z + h * 0.45)
                b.add(mk.lathe("Bottle", [(0.13, 0.0), (0.13, 0.24), (0.05, 0.44), (0.05, 0.56)], p, mat=glass, segments=6, caps=False), mk.cylinder("Cap", 0.06, 0.05, (p[0], p[1], p[2] + 0.57), mat=cap, verts=5))


@prop("KeiTruck", pivot="bottom", material="SmoothPlastic", collide=True, texture=1024, set="Cars")
def kei_truck():
    """A white kei truck: its upright cab with round corners and big lamps, door shut lines, a pressed bed with hooks and
    hinged gates, a ladder guard behind the cab, crates of cabbages and bottles roped down, steel wheels."""
    b, m = Build(letters=0.0), Mats("KT_")
    white, bed = _paint("KTWhite_Paint", (226, 227, 222)), pk.paint("KTBed_Paint", (196, 199, 200), rough=0.4, wear=16)
    crate, crate2, rope = pk.plastic("KTCrate_Plastic", (36, 104, 62)), pk.plastic("KTCrateB_Plastic", (196, 150, 36)), pk.plastic("KTRope_Rope", (214, 190, 92))
    shell = Shell([(-5.52, 2.1, 1.0, 1.9, 3.5, 3.6), (-5.46, 2.34, 0.92, 1.9, 3.66, 3.76), (-5.2, 2.5, 0.84, 1.9, 3.78, 3.88), (-4.6, 2.55, 0.8, 1.9, 3.82, 3.92), (-2.35, 2.55, 0.8, 1.9, 3.84, 3.94), (-2.2, 2.46, 0.9, 1.9, 3.8, 3.9)])
    body = shell.mesh("Cab", white, step=0.3)
    r = 1.0
    cut_arches(body, [(s, -3.85, r, r + 0.15, 1.0, 2.55) for s in (-1, 1)], m.dark)
    b.add(body)
    cab = Cabin(3.76, (-5.4, -2.24, 2.42), 5.9, (-4.62, -2.36, 2.16), bow=0.22)
    b.add(cab.core("Glass", m.glass), cab.roof("Roof", white, crown=0.24))
    for f in "RL":
        b.add(cab.patch("Rail", f, -0.02, 1.0, 0.9, 1.0, white, 0.03, n=6, m=1), cab.patch("BPillar", f, 0.8, 1.0, 0.0, 0.95, white, 0.028, n=2, m=5), cab.patch("Belt", f, 0.0, 1.0, -0.05, 0.04, m.rubber, 0.03, n=6, m=1),
              cab.patch("Vent", f, 0.2, 0.225, 0.02, 0.92, m.rubber, 0.03, n=1), cab.patch("Rubber", f, 0.77, 0.8, 0.02, 0.92, m.rubber, 0.032, n=1), cab.patch("Sheen", f, 0.34, 0.42, 0.12, 0.84, m.sheen, 0.012, slant0=0.12, slant1=0.12, n=1))
        b.add(cab.corner("APillar", f, 0.0, white, 0.13), cab.corner("BackCorner", f, 1.0, white, 0.12))
    b.add(cab.patch("Header", "F", -1, 1, 0.94, 1.0, white, 0.03, n=8, m=1), cab.patch("Cowl", "F", -0.96, 0.96, -0.03, 0.06, m.rubber, 0.03, n=8, m=1), cab.patch("Sheen", "F", -0.7, -0.52, 0.1, 0.9, m.sheen, 0.012, slant0=0.25, slant1=0.25, n=1))
    b.add(cab.patch("Back", "B", -1, 1, 0.0, 0.98, white, 0.02, n=6), cab.patch("BackWindow", "B", -0.7, 0.7, 0.2, 0.85, m.glass, 0.035, n=4), cab.patch("BackBar", "B", -0.02, 0.02, 0.2, 0.85, m.rubber, 0.045, n=1))
    _wiper(b, 0.2, -5.5, 3.9, -1.5, -5.24, 4.2, m)
    _wiper(b, 1.75, -5.42, 3.9, 0.3, -5.3, 4.2, m)
    # the face
    for s in (-1, 1):
        lamp(b, s * 1.68, -5.54, 2.5, 0.98, 0.7, 10, m.bowl, m.lens, m.dark, depth=0.16, amber=m.amber)
    b.add(mk.extrude_shape("GrilleFrame", round_rect(2.2, 0.42, 0.08), 0.08, (0, -5.52, 2.5), rot=(90, 0, 0), mat=m.trim, bevel=0.012), mk.cylinder("Badge", 0.13, 0.05, (0, -5.58, 2.5), rot=(90, 0, 0), mat=m.chrome, verts=14))
    for k in range(3):
        b.box("GrilleBar", (-1.0, -5.575, 2.36 + k * 0.12), (1.0, -5.555, 2.4 + k * 0.12), m.dark)
    bumper = [[(x, y, z) for x, y in ((-2.6, -4.95), (-2.55, -5.4), (-2.2, -5.64), (0, -5.7), (2.2, -5.64), (2.55, -5.4), (2.6, -4.95), (2.3, -4.9), (0, -5.3), (-2.3, -4.9))] for z in (0.78, 0.86, 1.4, 1.48)]
    b.add(ring_mesh("BumperF", bumper, m.trim, close=True))
    _plate(b, -5.76, 1.16, ("品川 480", "あ 55-02"), ink("KTPlate_Paint", (236, 206, 50), 0.5), m.dark, m.dark, w=1.2, h=0.58)
    _seam(b, shell, [(-5.05, 3.8), (-5.05, 2.3), (-4.75, 2.05)], m.dark)
    _seam(b, shell, [(-2.62, 3.82), (-2.62, 1.1)], m.dark)
    _handle(b, shell, -3.05, 3.3, m.dark, m.dark)
    _arch_lip(b, shell, -3.85, r + 0.16, r, white, 0.9)
    for s in (-1, 1):
        b.add(pk.sweep("MirrorArm", [(s * 2.44, -5.05, 4.3), (s * 2.76, -5.2, 4.5), (s * 2.8, -5.2, 5.1)], 0.035, m.dark, sides=6), pk.rounded("Mirror", (0.34, 0.16, 0.72), (s * 2.86, -5.2, 4.78), m.dark, r=0.05), mk.box("MirrorGlass", (0.27, 0.02, 0.6), (s * 2.86, -5.11, 4.78), mat=m.sheen))
        b.add(pk.text("Shop", "UOKIN", 0.36, (s * 2.55, -3.75, 2.75), m.ink, rot=(90, 0, 90 * s)))
        for y in (-3.85, 3.6):
            wheel(b, s * 2.06, y, r, 0.72, m.tyre, m.rim, m.dark, m.chrome, style="steel")
    # chassis, bed, gates
    b.box("Frame", (-1.5, -2.2, 0.8), (1.5, 5.2, 1.5), m.dark)
    b.box("Tank", (1.5, -1.6, 0.72), (2.3, 0.9, 1.45), m.trim, bevel=0.08, segments=2)
    b.box("ToolBox", (-2.3, -1.4, 0.76), (-1.5, 0.4, 1.4), bed, bevel=0.03)
    b.box("BedFloor", (-2.5, -2.0, 1.78), (2.5, 5.36, 1.96), bed, bevel=0.02)
    for k in range(9):
        b.box("FloorRib", (-2.36 + k * 0.56, -1.9, 1.96), (-2.12 + k * 0.56, 5.24, 1.99), m.rim)
    for k in range(6):
        b.box("CrossMember", (-2.4, -1.4 + k * 1.2, 1.6), (2.4, -1.2 + k * 1.2, 1.78), m.trim)
    for s in (-1, 1):
        b.box("SideGate", (s * 2.44, -1.94, 1.98), (s * 2.55, 5.3, 3.22), white, bevel=0.02)
        b.box("GateLip", (s * 2.4, -1.94, 3.16), (s * 2.58, 5.3, 3.26), bed, bevel=0.015)
        for k in range(7):
            y0 = -1.7 + k * 0.99
            b.box("GatePress", (s * 2.55, y0, 2.2), (s * 2.575, y0 + 0.74, 3.02), white)
        for k in range(4):
            y = -1.2 + k * 1.9
            b.add(mk.cylinder("Hinge", 0.06, 0.34, (s * 2.57, y, 2.02), rot=(90, 0, 0), mat=m.trim, verts=8), pk.sweep("Hook", [(s * 2.5, y + 0.4, 1.86), (s * 2.64, y + 0.4, 1.76), (s * 2.64, y + 0.4, 1.62), (s * 2.54, y + 0.4, 1.62)], 0.03, m.trim, sides=5))
        b.box("MudFlap", (s * 1.72, 4.75, 0.35), (s * 2.42, 4.8, 1.5), m.dark)
        b.add(mk.extrude_shape("Tail", round_rect(0.7, 0.3, 0.05), 0.08, (s * 1.85, 5.4, 1.5), rot=(90, 0, 0), mat=m.red), mk.extrude_shape("TailTurn", round_rect(0.24, 0.3, 0.05), 0.09, (s * 1.36, 5.4, 1.5), rot=(90, 0, 0), mat=m.amber))
        b.box("Latch", (s * 2.3, 5.36, 2.8), (s * 2.52, 5.46, 3.0), m.chrome, bevel=0.012)
    b.box("TailGate", (-2.44, 5.26, 1.98), (2.44, 5.37, 3.22), white, bevel=0.02)
    b.box("GateLip", (-2.44, 5.24, 3.16), (2.44, 5.4, 3.26), bed, bevel=0.015)
    b.words("Kei", "4WD", 0.42, (1.5, 5.375, 2.6), m.ink, rot=(90, 0, 180))
    # the guard behind the cab
    for x in (-2.35, -0.8, 0.8, 2.35):
        b.box("GuardPost", (x - 0.05, -2.02, 1.96), (x + 0.05, -1.92, 5.3), bed)
    for z in (3.26, 4.3, 5.24):
        b.box("GuardRail", (-2.4, -2.03, z), (2.4, -1.91, z + 0.1), bed)
    # the load
    _crate(b, -1.18, -0.6, 1.99, 2.1, 1.9, 1.05, crate, "greens", m.dark)
    _crate(b, 1.18, -0.6, 1.99, 2.1, 1.9, 1.05, crate2, "bottles", m.dark)
    _crate(b, -1.18, 1.6, 1.99, 2.1, 1.9, 1.05, crate2, "bottles", m.dark)
    _crate(b, 1.18, 1.6, 1.99, 2.1, 1.9, 1.05, crate, "greens", m.dark)
    card = mk.noisy("KTBox_Cardboard", srgb(160, 122, 80), srgb(180, 142, 98), roughness=0.9)
    b.add(mk.box("Carton", (1.7, 1.4, 1.1), (-0.9, 3.8, 2.54), rot=(0, 0, 6), mat=card, bevel=0.02), mk.box("CartonTape", (0.2, 1.41, 1.11), (-0.9, 3.8, 2.543), rot=(0, 0, 6), mat=m.white), mk.box("Carton", (1.3, 1.3, 0.8), (1.05, 3.7, 2.39), rot=(0, 0, -9), mat=card, bevel=0.02))
    for y in (0.35, 2.7):
        b.add(pk.sweep("Rope", [(-2.62, y, 1.7), (-2.58, y, 3.24), (-2.2, y, 3.34), (0, y - 0.15, 3.3), (2.2, y, 3.34), (2.58, y, 3.24), (2.62, y, 1.7)], 0.035, rope, sides=5))
    return b.done()


@prop("Bus", pivot="bottom", material="SmoothPlastic", collide=True, texture=1024, set="Cars",
      lights=[dict(at=(0, 0, 9.4), kind="point", color=(236, 244, 255), range=18, brightness=0.9)])
def bus():
    """A city bus in white and green: a round cornered body with cut arches and panel lines, a bowed windscreen with its wipers
    and lit destination, framed windows with seats against the light inside, two folding doors at the kerb (+X), an advert
    along the far side, mirrors on arms, the roof's cooler and hatches."""
    b, m = Build(letters=0.0), Mats("BU_")
    white, green, deep = _paint("BUWhite_Paint", (228, 230, 224)), _paint("BUGreen_Paint", (26, 128, 84)), _paint("BUDeep_Paint", (16, 78, 56))
    seat = ink("BU_Seat", (30, 52, 92), 0.9)
    L, W, H = 36.4, 8.8, 10.4
    f, x = -L / 2, W / 2
    body = pk.rounded("Body", (W, L, H - 1.0), (0, 0, (H - 1.0) / 2 + 1.0), white, r=0.62)
    fy, ry, r = -10.4, 10.0, 1.6
    mk.smooth(body)
    cut_arches(body, [(s, y, r + 0.05, r + 0.26, 1.5, x) for s in (-1, 1) for y in (fy, ry)], m.dark)
    b.add(body)
    b.box("Under", (-x + 0.5, f + 0.8, 0.55), (x - 0.5, -f - 0.8, 1.1), m.dark)
    y_doors = ((f + 1.0, f + 4.2), (-1.2, 2.2))

    def runs(y0, y1, kerb):
        """The stretches of a band from y0 to y1 left over by the arches and, on the kerb side, the doors."""
        holes = [(fy - r - 0.3, fy + r + 0.3), (ry - r - 0.3, ry + r + 0.3)] + (list(y_doors) if kerb else [])
        out, at = [], y0
        for a, c in sorted(holes):
            if a > at:
                out.append((at, min(a, y1)))
            at = max(at, c)
        if at < y1:
            out.append((at, y1))
        return out

    for s in (-1, 1):
        kerb = s > 0
        for a, c in runs(f + 0.55, -f - 0.55, kerb):  # (below: the skirt's hatches, the wide band and the thin one)
            b.box("Band", (s * x, a, 2.0), (s * (x + 0.02), c, 2.72), green)
            b.box("BandThin", (s * x, a, 2.84), (s * (x + 0.02), c, 2.96), deep)
            b.box("Skirt", (s * (x - 0.05), a, 0.9), (s * (x + 0.015), c, 1.12), m.trim)
            n = max(1, round((c - a) / 3.2))
            for k in range(n + 1):
                yy = a + (c - a) * k / n
                b.box("PanelLine", (s * x, yy - 0.02, 1.15), (s * (x + 0.024), yy + 0.02, 1.98), m.dark)
        b.box("BandTop", (s * x, f + 0.55, 8.62), (s * (x + 0.02), -f - 0.55, 8.94), green)
        b.box("Gutter", (s * (x - 0.02), f + 0.5, 9.42), (s * (x + 0.05), -f - 0.5, 9.5), m.trim, bevel=0.015)
        # the windows
        if kerb:
            wins = [(-13.6, -9.7), (-9.35, -5.45), (-5.1, -1.5), (2.5, 6.2), (6.55, 10.3), (10.65, 14.5)]
        else:
            wins = [(-16.4, -13.4)] + [(-13.05 + k * 4.65, -13.05 + k * 4.65 + 4.3) for k in range(6)]
        for a, c in wins:
            mid, wide = (a + c) / 2, c - a
            outline = round_rect(wide, 3.7, 0.3)
            b.add(mk.extrude_shape("WindowFrame", outline, 0.05, (s * (x + 0.015), mid, 6.35), rot=(90, 0, 90), mat=m.rubber))
            b.lit(mk.extrude_shape("CabinLit", round_rect(wide - 0.22, 3.48, 0.22, 2), 0.02, (s * (x + 0.04), mid, 6.35), rot=(90, 0, 90), mat=pk.glow("BU_Cabin", (190, 200, 210), 1.2)))
            b.box("Slider", (s * (x + 0.045), a + 0.1, 7.02), (s * (x + 0.075), c - 0.1, 7.12), m.rubber)
            b.box("SliderPost", (s * (x + 0.045), mid - 0.05, 7.1), (s * (x + 0.075), mid + 0.05, 8.05), m.rubber)
            for t in (0.28, 0.76):  # seats and grab rail against the light
                yy = a + wide * t
                b.add(mk.extrude_shape("SeatBack", round_rect(0.8, 1.15, 0.2, 1), 0.02, (s * (x + 0.055), yy, 5.2), rot=(90, 0, 90), mat=seat))
            b.box("GrabRail", (s * (x + 0.045), a + 0.14, 7.62), (s * (x + 0.062), c - 0.14, 7.68), m.trim)
            b.box("Glare", (s * (x + 0.045), mid - 0.05, 4.62), (s * (x + 0.058), mid + 0.05, 7.0), m.trim)
        for y in (fy, ry):
            pts = []
            for k in range(17):
                a = math.pi * (-0.1 + 1.2 * k / 16)
                if r + math.sin(a) * (r + 0.28) > 0.95:
                    pts.append((s * (x + 0.02), y + math.cos(a) * (r + 0.28), r + 0.05 + math.sin(a) * (r + 0.28)))
            b.add(pk.sweep("ArchLip", pts, 0.07, m.trim, sides=6))
            wheel(b, s * (x - 0.62), y, r, 1.05, m.tyre, m.rim, m.dark, m.chrome, style="steel", dual=y > 0)
        for y in (-16.9, -6.5, 5.6, 17.2):
            if not (kerb and y < -15):
                b.box("SideMarker", (s * x, y - 0.2, 3.12), (s * (x + 0.05), y + 0.2, 3.3), m.amber, bevel=0.012)
    # doors: two leaves each, glass in black frames, a rubber edge between
    for y0, y1 in y_doors:
        mid = (y0 + y1) / 2
        b.box("DoorWell", (x - 0.02, y0, 1.05), (x + 0.02, y1, 8.45), m.dark)
        for a, c in ((y0 + 0.08, mid - 0.04), (mid + 0.04, y1 - 0.08)):
            b.box("DoorLeaf", (x, a, 1.12), (x + 0.07, c, 8.36), m.trim, bevel=0.02)
            b.add(mk.extrude_shape("DoorGlass", round_rect(c - a - 0.34, 6.5, 0.18), 0.03, (x + 0.075, (a + c) / 2, 4.85), rot=(90, 0, 90), mat=m.glass))
            b.box("DoorSheen", (x + 0.085, a + 0.3, 2.0), (x + 0.095, a + 0.5, 7.6), m.sheen)
        for d in (-0.28, 0.28):
            b.add(pk.sweep("DoorGrab", [(x + 0.08, mid + d, 3.0), (x + 0.15, mid + d, 3.1), (x + 0.15, mid + d, 5.0), (x + 0.08, mid + d, 5.1)], 0.045, ink("BUGrab_Plastic", (232, 170, 40), 0.4), sides=6))
        b.box("DoorHead", (x, y0 + 0.1, 8.44), (x + 0.05, y1 - 0.1, 8.6), m.trim)
    b.add(pk.text("Way", "IN", 0.5, (x + 0.03, y_doors[1][1] + 0.6, 3.6), green, rot=(90, 0, 90)))
    b.lit(mk.box("SideDest", (0.03, 2.4, 0.5), (x + 0.05, -7.4, 8.32), mat=pk.glow("BU_Dest", (255, 150, 40), 4)))
    # the far side's advert, the fleet's name
    b.box("AdFrame", (-x - 0.03, -6.6, 2.98), (-x, 7.0, 4.36), m.chrome)
    b.box("Ad", (-x - 0.04, -6.5, 3.05), (-x - 0.028, 6.9, 4.29), ink("BU_Ad_Paper", (196, 36, 44), 0.5))
    b.add(pk.text("AdWords", "KAGE COLA  COLD ALL NIGHT", 0.86, (-x - 0.045, 0.2, 3.67), m.white, rot=(90, 0, -90)), pk.text("Fleet", "TOEI LINE 88", 0.6, (-x - 0.025, 13.6, 3.72), deep, rot=(90, 0, -90)),
          pk.text("Fleet", "TOEI LINE 88", 0.6, (x + 0.025, 12.6, 3.72), deep, rot=(90, 0, 90)))
    # the face: a black mask bowed forward, glass split by a post, the destination over it
    def bowed(name, half, z0, z1, off, mat, n=10, bow=0.24, x0=None):
        a0 = -half if x0 is None else x0
        bm = bmesh.new()
        rows = []
        for z in (z0, z1):
            rows.append([bm.verts.new((_mix(a0, half, i / n), f - off + bow * (_mix(a0, half, i / n) / (x - 0.35)) ** 2, z)) for i in range(n + 1)])
        for i in range(n):
            bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
        return mk.smooth(mk._obj_from_bm(name, bm, mat))

    base = [[(px, py, z) for px, py in ((-x + 0.35, f + 0.3), (-x + 0.4, f + 0.02), (-2.2, f - 0.2), (0, f - 0.26), (2.2, f - 0.2), (x - 0.4, f + 0.02), (x - 0.35, f + 0.3))] for z in (3.35, 3.45, 9.55, 9.65)]
    b.add(ring_mesh("Mask", base, m.rubber, close=True))
    b.add(bowed("Windscreen", 3.75, 3.62, 8.1, 0.275, m.glass), bowed("Sheen", -1.5, 3.8, 7.9, 0.285, m.sheen, x0=-2.0), bowed("Sheen", -0.9, 3.8, 7.9, 0.285, m.sheen, x0=-1.1))
    b.box("Post", (-0.05, f - 0.3, 3.55), (0.05, f - 0.24, 8.15), m.rubber)
    b.lit(bowed("Dest", 3.2, 8.42, 9.36, 0.28, pk.glow("BU_Dest", (255, 150, 40), 4)))
    b.words("DestWords", "88 SHIBUYA", 0.74, (0, f - 0.285, 8.88), m.dark)
    for s in (-1, 1):
        b.add(pk.sweep("Wiper", [(s * 0.5, f - 0.3, 3.5), (s * 1.4, f - 0.33, 4.4), (s * 2.9, f - 0.24, 4.9)], 0.045, m.dark, sides=5), pk.sweep("Blade", [(s * 1.5, f - 0.31, 3.9), (s * 3.2, f - 0.21, 5.6)], 0.035, m.dark, sides=4))
        for k, (dx, mat) in enumerate(((0.0, m.lens), (0.86, m.lens))):
            px = s * (x - 1.05 - dx)
            b.add(mk.cylinder("HeadBowl", 0.4, 0.12, (px, f - 0.02, 2.35), rot=(90, 0, 0), mat=m.bowl, verts=22), mk.cylinder("HeadLens", 0.33, 0.04, (px, f - 0.09, 2.35), rot=(90, 0, 0), mat=mat, verts=20), mk.torus("HeadRim", 0.38, 0.04, (px, f - 0.08, 2.35), rot=(90, 0, 0), mat=m.chrome, major_segments=14, minor_segments=5))
        b.add(mk.extrude_shape("Turn", round_rect(0.34, 0.62, 0.08), 0.1, (s * (x - 0.42), f + 0.03, 2.35), rot=(90, 0, 12 * s), mat=m.amber, bevel=0.012))
        b.add(mk.cylinder("Fog", 0.22, 0.06, (s * 2.7, f - 0.42, 1.2), rot=(90, 0, 0), mat=m.lens, verts=16))
        # mirrors on arms
        b.add(pk.sweep("MirrorArm", [(s * (x - 0.4), f + 0.1, 9.3), (s * (x + 0.3), f - 0.7, 9.3), (s * (x + 0.72), f - 1.15, 9.0), (s * (x + 0.78), f - 1.2, 8.3)], 0.07, m.dark, sides=8),
              pk.rounded("Mirror", (0.62, 0.3, 1.3), (s * (x + 0.79), f - 1.3, 7.7), m.dark, r=0.09), mk.box("MirrorGlass", (0.5, 0.02, 1.12), (s * (x + 0.79), f - 1.142, 7.7), mat=m.sheen))
    bumper = [[(px, py, z) for px, py in ((-x, f + 1.1), (-x + 0.05, f + 0.4), (-x + 0.7, f - 0.2), (0, f - 0.4), (x - 0.7, f - 0.2), (x - 0.05, f + 0.4), (x, f + 1.1), (x - 0.4, f + 1.2), (-x + 0.4, f + 1.2))] for z in (0.72, 0.84, 1.55, 1.68)]
    b.add(ring_mesh("BumperF", bumper, m.trim, close=True), mk.box("Emblem", (1.5, 0.05, 0.28), (0, f - 0.03, 2.6), mat=m.chrome, bevel=0.02))
    _plate(b, f - 0.44, 1.25, ("品川 200", "か 88-01"), m.white, m.ink, m.dark, w=1.5, h=0.76)
    # the tail: window, engine grille, lamps in stacks, plate
    t = -f
    b.add(mk.extrude_shape("RearFrame", round_rect(7.0, 2.7, 0.35), 0.08, (0, t + 0.02, 7.0), rot=(90, 0, 0), mat=m.rubber, bevel=0.012), mk.extrude_shape("RearGlass", round_rect(6.7, 2.4, 0.28), 0.03, (0, t + 0.065, 7.0), rot=(90, 0, 0), mat=m.glass))
    b.lit(mk.box("RearDest", (3.0, 0.04, 0.6), (0, t + 0.04, 8.9), mat=pk.glow("BU_Dest", (255, 150, 40), 4)))
    b.words("RearDestWords", "88", 0.5, (0, t + 0.066, 8.9), m.dark, rot=(90, 0, 180))
    b.box("BandRear", (-x + 0.6, t, 2.0), (x - 0.6, t + 0.02, 2.72), green)
    b.box("Engine", (-2.6, t, 2.9), (2.6, t + 0.04, 5.0), white, bevel=0.012)
    for k in range(9):
        b.add(mk.box("EngineLouvre", (4.6, 0.09, 0.05), (0, t + 0.05, 3.15 + k * 0.2), rot=(-35, 0, 0), mat=m.trim))
    for s in (-1, 1):
        b.box("LampStack", (s * (x - 1.25), t, 2.5), (s * (x - 0.5), t + 0.06, 5.0), m.dark, bevel=0.03)
        for k, mat in enumerate((m.lens, m.amber, m.red, m.red)):
            b.add(mk.cylinder("RearLamp", 0.27, 0.07, (s * (x - 0.875), t + 0.08, 2.82 + k * 0.6), rot=(90, 0, 0), mat=mat, verts=12), mk.torus("RearRim", 0.28, 0.03, (s * (x - 0.875), t + 0.1, 2.82 + k * 0.6), rot=(90, 0, 0), mat=m.chrome, major_segments=12, minor_segments=3))
    rear = [[(px, py, z) for px, py in ((-x, t - 1.1), (-x + 0.05, t - 0.4), (-x + 0.7, t + 0.24), (0, t + 0.38), (x - 0.7, t + 0.24), (x - 0.05, t - 0.4), (x, t - 1.1), (x - 0.4, t - 1.2), (-x + 0.4, t - 1.2))] for z in (0.72, 0.84, 1.5, 1.62)]
    b.add(ring_mesh("BumperR", rear, m.trim, close=True), mk.cylinder("Exhaust", 0.17, 0.5, (-x + 1.5, t + 0.1, 0.72), rot=(90, 0, 0), mat=m.chrome, verts=12))
    _plate(b, t + 0.05, 1.95, ("品川 200", "か 88-01"), m.white, m.ink, m.dark, face=1, w=1.5, h=0.76)
    # the roof
    b.add(pk.rounded("Cooler", (W - 1.8, 8.4, 0.78), (0, 3.0, H + 0.3), white, r=0.24))
    for s in (-1, 1):
        for k in range(9):
            b.box("CoolerVent", (s * (x - 0.905), -0.6 + k * 0.8, H + 0.12), (s * (x - 0.885), -0.1 + k * 0.8, H + 0.44), m.dark)
        b.add(mk.cylinder("Fan", 0.85, 0.06, (s * 1.7, 3.0, H + 0.7), mat=m.dark, verts=24), mk.torus("FanRim", 0.86, 0.05, (s * 1.7, 3.0, H + 0.72), mat=m.trim, major_segments=24, minor_segments=5))
        for k in range(4):
            b.add(mk.box("FanGuard", (1.66, 0.05, 0.04), (s * 1.7, 3.0, H + 0.74), rot=(0, 0, 45 * k), mat=m.trim))
    for y in (-10.5, 12.5):
        b.add(pk.rounded("Hatch", (2.4, 2.4, 0.22), (0, y, H + 0.04), m.trim, r=0.06))
    b.box("CoolerTop", (-0.4, -0.9, H + 0.66), (0.4, 6.9, H + 1.0), white, bevel=0.06, segments=2)
    return b.done()
