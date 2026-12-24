"""The campus's weakest pieces remade in the owner's quality pass (2026-12-24): the roped pine (its needles were discs), the
bare ginkgo (limbs in facets), the queue's posts and the snow tools. Each keeps its old box and the place of its trunk.

They face -Y and stand on z = 0."""

import math
import random

from mathutils import Vector

import modelkit as mk
import propkit as pk
from buildkit import Build, ink, ring_mesh, steel
from common import srgb
from props import prop
from props_campus import snow


def _bough(b, name, points, radii, mat, sides=7):
    """A limb as one smooth bent skin."""
    b.add(mk.soften(pk.sweep(name, points, radii, mat, sides=sides)))


def _bend(rng, start, end, sag, wander, n=4):
    """Points from start to end, sagging and wandering between."""
    a, z = Vector(start), Vector(end)
    out = []
    for k in range(n + 1):
        t = k / n
        p = a.lerp(z, t)
        w = math.sin(math.pi * t)
        out.append((p.x + rng.uniform(-1, 1) * wander * w, p.y + rng.uniform(-1, 1) * wander * w, p.z - sag * w + rng.uniform(-0.4, 0.4) * wander * w))
    return out


def _tuft(verts, faces, at, r, h, turn, tilt, points=6):
    """A clump of needles: a star of upturned points round its heart, laid into one mesh's lists."""
    base = len(verts)
    x, y, z = at
    tx, ty = tilt
    verts.append((x, y, z))
    for k in range(points * 2):
        a = turn + math.pi * k / points
        rr = r if k % 2 == 0 else r * 0.34
        dx, dy = rr * math.cos(a), rr * math.sin(a)
        verts.append((x + dx, y + dy, z + (h * 0.55 if k % 2 == 0 else -h * 0.1) + dx * tx + dy * ty))
    for k in range(points * 2):
        faces.append((base, base + 1 + k, base + 1 + (k + 1) % (points * 2)))


def _mesh(name, verts, faces, mat):
    import bpy

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    mk._link(obj)
    return obj


def _blanket(name, at, rx, ry, h, mat, rng, seg=12):
    """A pillow of snow: round, a little uneven, its edge turned under."""
    x, y, z = at
    wob = [rng.uniform(0.86, 1.1) for _ in range(seg)]
    rings = []
    for r, dz in ((0.9, -0.12), (1.0, 0.02), (0.93, 0.45), (0.68, 0.82), (0.32, 0.98)):
        rings.append([(x + rx * r * wob[k] * math.cos(math.tau * k / seg), y + ry * r * wob[k] * math.sin(math.tau * k / seg), z + h * dz) for k in range(seg)])
    return mk.soften(ring_mesh(name, rings, mat, close=True))


@prop("PineYukizuri", pivot="bottom", material="SmoothPlastic", collide=False, solids=True, texture=1024, set="Campus", anchor=(0, 0))
def pine_yukizuri():
    """A black pine in its winter yukizuri: a leaning, twisting trunk with roots at its foot, long level boughs that carry
    clouds of needle clumps, snow lying in pillows on each cloud, and over it the straw ropes fanned down from a bamboo mast
    to every bough and to a ring, each tied off."""
    b, rng = Build(), random.Random(41)
    bark = mk.noisy("Pine_Bark", srgb(50, 41, 36), srgb(80, 67, 58), scale=12, roughness=0.9)
    needles = [mk.flat(f"PineNeedle{k}_Leaf", srgb(*c), 0.8) for k, c in enumerate(((24, 46, 32), (34, 60, 40), (46, 74, 48)))]
    sn = snow("Pine")
    bamboo, rope = mk.noisy("Pine_Bamboo", srgb(156, 138, 88), srgb(180, 162, 108), scale=20, roughness=0.6), mk.flat("Pine_Rope", srgb(192, 172, 120), 0.9)
    trunk = [(0, 0, 0.1), (0.1, 0.02, 1.2), (0.55, 0.18, 3.0), (0.84, 0.32, 5.0), (0.62, 0.5, 7.4), (0.2, 0.6, 10.0), (0.3, 0.52, 12.0), (0.5, 0.4, 13.6)]
    _bough(b, "Trunk", trunk, [0.95, 0.72, 0.64, 0.56, 0.47, 0.38, 0.28, 0.16], bark, sides=11)
    for k in range(5):
        a = math.tau * k / 5 + 0.4
        _bough(b, "Root", [(0.25 * math.cos(a), 0.25 * math.sin(a), 0.75), (0.8 * math.cos(a), 0.8 * math.sin(a), 0.34), (1.35 * math.cos(a + 0.2), 1.35 * math.sin(a + 0.2), 0.04)], [0.3, 0.2, 0.06], bark, sides=6)
    pads = []
    for k in range(9):
        t = k / 8
        zz = 3.5 + t * 9.5
        yaw = k * 2.2 + rng.uniform(-0.3, 0.3)
        length = 6.5 - 3.8 * t + rng.uniform(-0.5, 0.5)
        start = (0.8 - 0.6 * t, 0.3 + 0.3 * t, zz)
        end = (start[0] + math.cos(yaw) * length, start[1] + math.sin(yaw) * length, zz + rng.uniform(-0.3, 0.8))
        pts = _bend(rng, start, end, 0.35, 0.4, 4)
        _bough(b, "Bough", pts, [0.3 - 0.13 * t, 0.25 - 0.11 * t, 0.2 - 0.08 * t, 0.14 - 0.05 * t, 0.07], bark, sides=7)
        pads.append((end, 1.95 - 0.95 * t))
        side = yaw + (1.0 if k % 2 else -1.0)
        mid = Vector(pts[2])
        off = Vector((math.cos(side), math.sin(side), 0.12)) * (1.7 - 0.7 * t)
        _bough(b, "Twig", [tuple(mid), tuple(mid + off * 0.5 + Vector((0, 0, 0.1))), tuple(mid + off)], [0.13, 0.1, 0.05], bark, sides=5)
        pads.append((tuple(mid + off), 1.35 - 0.55 * t))
    pads.append(((0.5, 0.4, 13.75), 1.3))
    lists = [([], []) for _ in needles]
    for (cx, cy, cz), r in pads:
        n = max(14, int(40 * (r / 1.9) ** 1.4))
        for k in range(n):  # (a cloud: clumps in a spiral, higher in its middle)
            u = math.sqrt((k + 0.5) / n)
            a = k * 2.4 + rng.uniform(-0.3, 0.3)
            x, y = cx + r * u * math.cos(a), cy + r * u * math.sin(a)
            z = cz + 0.4 * r * (1 - u * u) - 0.02 + rng.uniform(-0.06, 0.06)
            lean = 0.4 * u
            vs, fs = lists[0 if u > 0.8 else rng.randrange(1, 3) if u < 0.6 else rng.randrange(3)]
            _tuft(vs, fs, (x, y, z), 0.36 + 0.07 * r, 0.26, rng.uniform(0, 1), (-lean * math.cos(a), -lean * math.sin(a)))
        b.add(mk.soften(mk.lathe("Heart", [(0.0, -0.16), (r * 0.7, -0.1), (r * 1.0, 0.0), (r * 0.72, 0.2 * r), (0.0, 0.38 * r)], (cx, cy, cz), mat=needles[0], segments=12, caps=False)))
        for _ in range(3):  # (snow in a few soft heaps, the needles between them)
            a, q = rng.uniform(0, math.tau), rng.uniform(0.12, 0.42) * r
            b.add(_blanket("PadSnow", (cx + q * math.cos(a), cy + q * math.sin(a), cz + 0.4 * r * (1 - (q / r) ** 2) + 0.06), r * rng.uniform(0.34, 0.5), r * rng.uniform(0.3, 0.44), 0.16 + 0.07 * r, sn, rng, 9))
    for (vs, fs), mat in zip(lists, needles):
        b.add(_mesh("Needles", vs, fs, mat))
    top = (0.5, 0.4, 19.4)
    b.add(mk.tube("Mast", (0.5, 0.4, 12.6), top, 0.13, 0.09, mat=bamboo, verts=8))
    for z in (14.4, 16.0, 17.6):
        b.add(mk.torus("Node", 0.115, 0.025, (0.5, 0.4, z), mat=bamboo, major_segments=10, minor_segments=4))
    b.add(mk.lathe("Straw", [(0.0, 0.52), (0.07, 0.42), (0.17, 0.2), (0.24, -0.2), (0.34, -0.62)], top, mat=rope, segments=10, caps=False), mk.torus("Tie", 0.2, 0.05, (top[0], top[1], top[2] + 0.06), mat=bamboo, major_segments=10, minor_segments=5))
    for (cx, cy, cz), r in pads:
        b.add(mk.tube("Rope", (top[0], top[1], top[2] - 0.2), (cx, cy, cz + r * 0.2), 0.032, mat=rope, verts=3))
    n = 14
    ring = [(0.5 + math.cos(math.tau * k / n) * 6.4, 0.4 + math.sin(math.tau * k / n) * 6.4, 2.9) for k in range(n)]
    for k, p in enumerate(ring):
        b.add(mk.tube("Rope", (top[0], top[1], top[2] - 0.2), p, 0.032, mat=rope, verts=3), mk.tube("RingRope", p, ring[(k + 1) % n], 0.045, mat=bamboo, verts=4), mk.tube("TieEnd", p, (p[0], p[1], p[2] - 0.45), 0.035, 0.05, mat=rope, verts=4))
    b.add(_blanket("FootSnow", (0.1, 0, 0.05), 1.75, 1.65, 0.34, sn, rng, 16))
    return b.done()


@prop("GinkgoBare", pivot="bottom", material="SmoothPlastic", collide=False, texture=1024, set="Campus", anchor=(0, 0))
def ginkgo_bare():
    """A winter ginkgo of the avenue: a tall straight trunk flaring into its roots, limbs all the way up it that leave it in
    a curve and climb, boughs off those and twigs with the tree's short knuckled spurs, snow lying along whatever is flat
    enough, a pillow of it round the foot and a last few gold leaves."""
    b, rng = Build(), random.Random(29)
    bark = mk.noisy("Gnk_Bark", srgb(56, 50, 46), srgb(88, 80, 73), scale=10, roughness=0.9, stretch=(1, 1, 0.25))
    sn, gold = snow("Gnk"), mk.flat("GnkGold_Leaf", srgb(206, 160, 44), 0.8)
    tall = 24.0

    def mid(z):
        t = z / tall
        return Vector((0.2 * t + 0.12 * math.sin(z * 0.35), -0.1 * t + 0.1 * math.cos(z * 0.3) - 0.1, z))

    _bough(b, "Trunk", [tuple(mid(z)) for z in (0.0, 1.0, 3.0, 6.0, 10.0, 14.0, 18.0, 21.5, 24.0, 26.8)], [1.15, 0.9, 0.79, 0.72, 0.62, 0.5, 0.38, 0.27, 0.17, 0.05], bark, sides=12)
    for k in range(6):
        a = math.tau * k / 6 + 0.3
        _bough(b, "Root", [(0.55 * math.cos(a), 0.55 * math.sin(a), 1.5), (1.1 * math.cos(a), 1.1 * math.sin(a), 0.5), (1.75 * math.cos(a + 0.15), 1.75 * math.sin(a + 0.15), 0.03)], [0.4, 0.26, 0.07], bark, sides=6)

    def settle(points, radii, keep=0.62):
        """Snow along the flat runs of a limb."""
        for (p, q), (r0, r1) in zip(zip(points, points[1:]), zip(radii, radii[1:])):
            run = math.dist(p, q)
            if run > 0.3 and (q[2] - p[2]) / run < keep and r0 > 0.07:
                b.add(mk.soften(mk.tube("Snow", (p[0], p[1], p[2] + r0 * 0.7), (q[0], q[1], q[2] + r1 * 0.7), r0 * 0.66 + 0.02, r1 * 0.6 + 0.015, mat=sn, verts=5)))

    def twig(p, yaw, pitch, length):
        d = Vector((math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch)))
        a = Vector(p)
        m = a + d * length * 0.5 + Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), 0.0))
        e = a + d * length + Vector((0, 0, 0.12 * length))
        _bough(b, "Twig", [tuple(a), tuple(m), tuple(e)], [0.055, 0.04, 0.014], bark, sides=3)
        for t in (0.35, 0.72):  # (its spurs)
            s = a.lerp(e, t)
            b.add(mk.tube("Spur", tuple(s), (s.x + rng.uniform(-0.12, 0.12), s.y + rng.uniform(-0.12, 0.12), s.z + 0.17), 0.04, 0.025, mat=bark, verts=3))

    limbs = 15
    for k in range(limbs):
        t = k / (limbs - 1)
        z = 6.4 + t * (tall - 7.4)
        yaw = k * 2.4 + rng.uniform(-0.25, 0.25)
        length = 8.4 - 5.4 * t
        r = 0.42 - 0.27 * t
        pitch = 0.42 + 0.5 * t
        p, points = mid(z), []
        steps = 5
        for j in range(steps + 1):
            points.append(tuple(p))
            d = Vector((math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch)))
            p = p + d * length / steps
            pitch += 0.09 + rng.uniform(-0.05, 0.08)
            yaw += rng.uniform(-0.16, 0.16)
        radii = [r * (1 - 0.86 * j / steps) for j in range(steps + 1)]
        _bough(b, "Limb", points, radii, bark, sides=7)
        settle(points, radii)
        for j in range(1, steps + 1):
            side = 1 if (j + k) % 2 else -1
            y2, ln = yaw + side * rng.uniform(0.6, 1.0), (length * 0.42) * (1 - 0.12 * j) + 0.3
            up = 0.5 + rng.uniform(-0.12, 0.25)
            if j < steps:
                q = Vector(points[j])
                d = Vector((math.cos(up) * math.cos(y2), math.cos(up) * math.sin(y2), math.sin(up)))
                arm = [tuple(q), tuple(q + d * ln * 0.5 + Vector((0, 0, -0.06))), tuple(q + d * ln + Vector((0, 0, 0.16 * ln)))]
                rr = [radii[j] * 0.62, radii[j] * 0.44, 0.03]
                _bough(b, "Arm", arm, rr, bark, sides=5)
                settle(arm, rr)
                for m, tt in enumerate((0.45, 0.75, 1.0)):
                    at = Vector(arm[0]).lerp(Vector(arm[2]), tt)
                    twig(tuple(at), y2 + (m - 1) * 0.8 + rng.uniform(-0.3, 0.3), up + rng.uniform(0.0, 0.5), rng.uniform(0.8, 1.4) * (1.1 - 0.4 * t))
            else:
                for m in range(3):
                    twig(points[j], yaw + (m - 1) * 0.7, up + 0.3, rng.uniform(0.9, 1.4) * (1.1 - 0.4 * t))
    b.add(_blanket("FootSnow", (0, 0, 0.04), 2.15, 2.05, 0.5, sn, rng, 18))
    for k in range(16):
        a, r = rng.uniform(0, math.tau), rng.uniform(1.0, 2.0)
        x, y = r * math.cos(a), r * math.sin(a)
        b.add(mk.extrude_shape("Leaf", [(0.0, -0.13), (0.1, 0.05), (0.03, 0.09), (0.0, 0.05), (-0.03, 0.09), (-0.1, 0.05)], 0.012, (x, y, 0.55 - 0.23 * r * r / 2.4 + 0.06), rot=(rng.uniform(-15, 15), rng.uniform(-15, 15), rng.uniform(0, 360)), mat=gold))
    return b.done()


@prop("QueuePosts", pivot="bottom", material="Metal", collide=False, texture=512, set="Campus", normal=128)
def queue_posts():
    """Two queue stanchions 6 studs apart: weighted domed feet with a rubber edge, polished posts, cassette heads with their
    four belt clips, the red belt with white edges sagging a little between them, a small LINE sign on one."""
    b = Build()
    post, foot = steel("Queue_Steel", 176, 0.16, 0.9), pk.paint("Queue_Foot_Paint", (34, 34, 38), rough=0.4, wear=8)
    rubber, belt, edge = ink("QueueRubber_Plastic", (14, 14, 16), 0.7), mk.flat("Queue_Belt_Cloth", srgb(168, 28, 36), 0.85), mk.flat("QueueEdge_Cloth", srgb(232, 228, 220), 0.85)
    for s in (-1, 1):
        x = s * 3.0
        b.add(mk.lathe("Foot", [(0.0, 0.03), (0.53, 0.03), (0.54, 0.07), (0.48, 0.12), (0.26, 0.17), (0.12, 0.24)], (x, 0, 0), mat=foot, segments=28, caps=False), mk.torus("Edge", 0.52, 0.03, (x, 0, 0.032), mat=rubber, major_segments=28, minor_segments=5))
        b.add(mk.cylinder("Post", 0.095, 2.7, (x, 0, 1.52), mat=post, verts=18), mk.cylinder("Collar", 0.125, 0.08, (x, 0, 0.27), mat=post, verts=18, bevel=0.015))
        b.add(mk.cylinder("Head", 0.15, 0.38, (x, 0, 3.02), mat=rubber, verts=18, bevel=0.02), mk.lathe("Cap", [(0.15, 3.2), (0.155, 3.24), (0.12, 3.31), (0.05, 3.345), (0.0, 3.35)], (x, 0, 0), mat=post, segments=18, caps=False))
        for k in range(4):
            a = math.pi / 2 * k
            b.add(mk.box("Clip", (0.05, 0.13, 0.28), (x + 0.155 * math.cos(a), 0.155 * math.sin(a), 3.02), rot=(0, 0, 90 * k), mat=post, bevel=0.012))

    def strip(name, z0, z1, mat, off):
        n, grid = 10, []
        for zz in (z0, z1):
            grid.append([(-2.84 + 5.68 * i / n, off, zz - 0.09 * math.sin(math.pi * i / n)) for i in range(n + 1)])
        rings = [[(x, y - off * 0.0 - 0.012, z) for x, y, z in (grid[0][i], grid[1][i])] + [(x, y + 0.012, z) for x, y, z in (grid[1][i], grid[0][i])] for i in range(n + 1)]
        b.add(ring_mesh(name, rings, mat, close=True))

    strip("Belt", 2.92, 3.12, belt, 0.0)
    for z in (2.92, 3.08):
        for off in (-0.014, 0.014):
            strip("BeltEdge", z, z + 0.04, edge, off)
    b.add(mk.box("Sign", (1.3, 0.04, 0.46), (0.0, -0.03, 2.57), mat=rubber, bevel=0.012), pk.text("SignWord", "受付 LINE", 0.3, (0.0, -0.056, 2.57), edge, depth=0.003))
    for x in (-0.3, 0.3):
        b.add(mk.box("SignHook", (0.04, 0.07, 0.3), (x, 0, 2.9), mat=post))
    return b.done()


@prop("SnowTools", pivot="bottom", material="SmoothPlastic", collide=True, texture=512, set="Campus", normal=256)
def snow_tools():
    """Snow clearing kit by a door: slumped sacks of de-icing salt with their print, a red and a blue snow pusher with curved
    ribbed blades, D grips and worn wooden shafts, a steel spade, a bucket of salt with its scoop, snow settled on the sacks."""
    b, rng = Build(), random.Random(6)
    red, blue = pk.plastic("STool_Red_Plastic", (186, 40, 38), rough=0.35), pk.plastic("STool_Blue_Plastic", (40, 86, 168), rough=0.35)
    wood = mk.wood("STool_Wood", srgb(172, 132, 86), srgb(134, 98, 60), scale=5)
    bag, print_ = mk.flat("STool_Bag_Plastic", srgb(218, 220, 216), 0.45), ink("STool_Print", (36, 74, 160), 0.6)
    metal, dark = steel("STool_Steel", 132, 0.35, 0.7), ink("STool_Dark_Plastic", (24, 24, 27), 0.6)
    salt = mk.noisy("STool_Salt_Paper", srgb(220, 224, 228), srgb(244, 246, 248), scale=60, roughness=0.95)
    sn = snow("STool")
    for k in range(3):
        z, turn = 0.02 + k * 0.52, math.radians((k - 1) * 7)
        rings = []
        for t in (0.0, 0.04, 0.16, 0.5, 0.84, 0.96, 1.0):
            x = -1.12 + 2.24 * t
            thick = 0.05 if t in (0.0, 1.0) else 0.1 if t in (0.04, 0.96) else 0.27 + 0.02 * math.sin(k * 3 + t * 9)
            deep = 0.6 if t in (0.0, 0.04, 0.96, 1.0) else 0.66
            ring = []
            for j in range(12):
                a = math.tau * j / 12
                px, py = x, 0.34 + deep * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a))
                pz = z + 0.28 + thick * math.copysign(abs(math.sin(a)) ** 0.7, math.sin(a)) - 0.05 * (abs(t - 0.5) > 0.4)
                dy = py - 0.34
                ring.append((px * math.cos(turn) - dy * math.sin(turn), 0.34 + px * math.sin(turn) + dy * math.cos(turn), pz))
            rings.append(ring)
        b.add(mk.soften(ring_mesh("Sack", rings, bag, close=True)))
        b.add(mk.box("SackBand", (0.9, 0.02, 0.3), (0.3 * math.sin(turn) + 0.3 * k - 0.3, 0.34 - 0.71 * math.cos(turn), z + 0.27), rot=(0, 0, math.degrees(turn)), mat=print_))
        b.add(pk.text("SackWord", "融雪剤", 0.2, (0.3 * math.sin(turn) + 0.3 * k - 0.3, 0.34 - 0.726 * math.cos(turn), z + 0.27), bag, rot=(90, 0, math.degrees(turn)), depth=0.003))
    b.add(_blanket("SackSnow", (0.0, 0.42, 1.58), 0.95, 0.5, 0.2, sn, rng))
    # the pushers: a blade curved like a scoop, ribs behind it, the shaft into its socket, a D grip
    for mat, x, turn, lean in ((red, -0.92, 5, 14), (blue, 0.4, -4, 12)):
        rings = []
        for t in range(8):
            a = math.radians(-20 + 78 * t / 7)
            y, z = -0.5 - 0.62 * math.cos(a) + 0.28, 0.06 + 1.15 * t / 7
            rings.append([(x - 0.62 + 0.02 * t, y, z), (x + 0.62 - 0.02 * t, y, z), (x + 0.62 - 0.02 * t, y + 0.05, z), (x - 0.62 + 0.02 * t, y + 0.05, z)])
        b.add(ring_mesh("Blade", rings, mat, close=True))
        for dx in (-0.4, -0.2, 0.2, 0.4):
            b.add(pk.sweep("Rib", [((r[0][0] + r[1][0]) / 2 + dx, r[0][1] - 0.006, r[0][2]) for r in rings[1:7]], 0.02, mat, sides=4))
        b.box("Wear", (x - 0.61, rings[0][0][1] - 0.012, 0.04), (x + 0.61, rings[0][0][1] + 0.06, 0.12), metal)
        foot = Vector((x, rings[4][0][1] + 0.08, 0.72))
        tip = foot + Vector((math.sin(math.radians(turn)) * 3.2, math.sin(math.radians(lean)) * 3.2, 3.15))
        up = (tip - foot).normalized()
        b.add(mk.tube("Socket", tuple(foot - up * 0.1), tuple(foot + up * 0.5), 0.1, 0.075, mat=mat, verts=12), mk.tube("Shaft", tuple(foot), tuple(tip), 0.052, mat=wood, verts=10))
        gx = Vector((1, 0, 0))
        c = tip + up * 0.02
        b.add(pk.sweep("Grip", [tuple(c), tuple(c + gx * 0.2 + up * 0.13), tuple(c + gx * 0.19 + up * 0.36), tuple(c - gx * 0.19 + up * 0.36), tuple(c - gx * 0.2 + up * 0.13), tuple(c)], 0.045, mat, sides=8))
    # the spade
    b.add(mk.extrude_shape("Spade", [(-0.34, 1.0), (-0.36, 0.3), (-0.2, 0.06), (0.0, 0.0), (0.2, 0.06), (0.36, 0.3), (0.34, 1.0)][::-1], 0.035, (1.38, -0.66, 0.06), rot=(76, 0, -8), mat=metal, bevel=0.01),
          mk.tube("SpadeNeck", (1.38, -0.5, 0.78), (1.4, -0.36, 1.4), 0.085, 0.06, mat=metal, verts=10), mk.tube("SpadeShaft", (1.4, -0.38, 1.3), (1.46, 0.02, 3.3), 0.05, mat=wood, verts=10), mk.tube("SpadeGrip", (1.24, 0.03, 3.34), (1.68, 0.03, 3.34), 0.05, mat=dark, verts=8))
    # the bucket
    b.add(mk.lathe("Bucket", [(0.0, 0.0), (0.27, 0.0), (0.35, 0.62), (0.38, 0.64), (0.38, 0.69), (0.33, 0.69), (0.3, 0.5)], (-1.48, 0.3, 0), mat=blue, segments=20, caps=False), mk.sphere("Salt", 0.3, (-1.48, 0.3, 0.5), scale=(1, 1, 0.5), mat=salt, segments=14, rings=7),
          pk.sweep("BucketBail", [(-1.48 + 0.37 * math.cos(a), 0.3 - 0.12 * math.sin(a), 0.64 - 0.2 * math.sin(a)) for a in (math.pi * k / 8 for k in range(9))], 0.014, metal, sides=5), mk.tube("ScoopHandle", (-1.42, 0.28, 0.62), (-1.6, 0.1, 0.98), 0.035, mat=red, verts=8))
    return b.done()
