"""Tokyo's trees (set "Tokyo"): a Somei-Yoshino cherry in bloom, a zelkova for the plaza, and a
scatter of fallen petals for under the cherries.

A tree is a real branching skeleton: a trunk that splits into a few main limbs, each splitting
again, every limb a tapered tube; at the outer twigs, clumps of blossom or leaves (lumpy, solid,
so nothing is see-through in Roblox). Seeded, so a tree rebuilds the same. They face -Y (a tree
has no front) and stand on z = 0 with their anchor at the trunk's foot."""

import math
import random

from mathutils import Vector

import modelkit as mk
import propkit as pk
from common import srgb
from props import prop


def _grow(parts, tips, rng, start, direction, length, radius, depth, mat, spread, rise, droop):
    """Grows a limb from start along direction (a unit vector), then its children; collects the
    twig tips (point, radius) where foliage goes."""
    dx, dy, dz = direction
    end = (start[0] + dx * length, start[1] + dy * length, start[2] + dz * length)
    # Two segments with a slight bend make a limb less like a pipe.
    mid = (start[0] + dx * length * 0.5 + rng.uniform(-0.3, 0.3) * length * 0.12,
           start[1] + dy * length * 0.5 + rng.uniform(-0.3, 0.3) * length * 0.12,
           start[2] + dz * length * 0.5 + length * 0.05)
    tip_r = radius * 0.62
    for a, b, ra, rb in ((start, mid, radius, (radius + tip_r) / 2), (mid, end, (radius + tip_r) / 2, tip_r)):
        parts.append(mk.soften(mk.tube("Limb", a, b, ra, rb, mat=mat, verts=7 if radius > 0.25 else 5)))
    if depth == 0:
        tips.append((end, length))
        return
    count = 2 if depth > 1 else rng.choice((2, 3))
    base = math.atan2(dy, dx)
    for k in range(count):
        yaw = base + rng.uniform(-spread, spread) + (k - (count - 1) / 2) * spread * 0.8
        horizontal = math.hypot(dx, dy)
        pitch = math.atan2(dz, horizontal) + rng.uniform(-0.25, 0.25) + rise - droop * (3 - depth) * 0.2
        pitch = max(-0.5, min(1.35, pitch))
        nd = (math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch))
        _grow(parts, tips, rng, end, nd, length * rng.uniform(0.62, 0.78), tip_r, depth - 1, mat, spread, rise, droop)


def tree(prefix, seed, trunk_h, trunk_r, limbs, limb_len, depth, spread, rise, droop, bark, foliage, clump_r,
         clumps_per_tip, lift=0.0, clump_seg=(9, 6), flat=(0.62, 0.8), lumpy=0.35):
    rng = random.Random(seed)
    parts = [mk.cylinder(prefix + "Flare", trunk_r * 1.5, 0.6, (0, 0, 0.3), mat=bark, verts=10, radius2=trunk_r)]
    top = (0.0, 0.0, trunk_h)
    parts.append(mk.tube(prefix + "Trunk", (0, 0, 0.5), (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), trunk_h),
                         trunk_r, trunk_r * 0.8, mat=bark, verts=10))
    tips = []
    for k in range(limbs):
        yaw = 2 * math.pi * k / limbs + rng.uniform(-0.3, 0.3)
        pitch = rise + rng.uniform(-0.15, 0.2)
        d = (math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch))
        _grow(parts, tips, rng, top, d, limb_len * rng.uniform(0.85, 1.1), trunk_r * 0.62, depth, bark, spread, rise * 0.6,
              droop)
    for (x, y, z), length in tips:
        for _ in range(clumps_per_tip):
            r = clump_r * rng.uniform(0.7, 1.15)
            c = mk.sphere(prefix + "Clump", r, (x + rng.uniform(-1, 1) * r * 0.8, y + rng.uniform(-1, 1) * r * 0.8,
                                                z + lift + rng.uniform(-0.4, 0.6) * r),
                          scale=(1, 1, rng.uniform(*flat)), mat=rng.choice(foliage), segments=clump_seg[0],
                          rings=clump_seg[1])
            mk.displace_noise(c, strength=r * lumpy, scale=r * 0.55, name=prefix + "ClumpNoise")
            mk.soften(c)  # (shaded soft, not as facets)
            parts.append(c)
    return parts


def _bloom(leaves, rng, tips, radius, sprays, tones, mid):
    """Cards of blossom (nightlife.blossoms, a picture cut out on nothing) in a cloud round every twig: pale where the light
    comes from, deep underneath."""
    for (x, y, z), _ in tips:
        c = Vector((x, y, z + 0.25))
        r = radius * rng.uniform(0.8, 1.2)
        for _ in range(sprays):
            d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.1, 0.8))).normalized()
            p = c + Vector((d.x, d.y, d.z * 0.72)) * r * rng.uniform(0.3, 1.1)
            n = (d + Vector((rng.gauss(0, 0.5), rng.gauss(0, 0.5), rng.gauss(0.15, 0.5)))).normalized()
            along = n.cross(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))).normalized()
            up = 0.55 * d.z + 0.09 * (p.z - mid) + rng.gauss(0, 0.28)
            half, side = rng.uniform(0.62, 0.95), along.cross(n).normalized()
            verts, faces = leaves.by.setdefault(tones[0 if up > 0.32 else 1 if up > -0.25 else 2], ([], []))
            k = len(verts)
            verts.extend([p - side * half - along * half, p + side * half - along * half, p + side * half + along * half, p - side * half + along * half])
            faces.append((k, k + 1, k + 2, k + 3))


@prop("TreeSakura", pivot="bottom", material="SmoothPlastic", collide=False, solids=True, texture=256, set="Tokyo", tiled=True, anchor=(0, 0))
def tree_sakura():
    """A Somei-Yoshino cherry in full bloom: a short dark trunk splitting low into wide, rising limbs, and thousands of
    small flowers over them, on cards (they were smooth pink balls, and read as balloons; then folded kites, and read as torn
    paper, 2026-12-25)."""
    import bpy

    from props_golf import _Leaves, surface

    for tone in ("BloomPale", "BloomMid", "BloomDeep"):  # (made again: Props.blend keeps the last build's)
        old = bpy.data.materials.get("M_" + tone)
        if old:
            bpy.data.materials.remove(old)
    rng = random.Random(11)
    bark = surface("Bark")
    parts, tips = [], []
    parts.append(pk.sweep("Trunk", [(0, 0, -0.3), (0.1, 0.05, 1.2), (-0.1, 0.1, 3.0), (0.05, 0, 4.9)], [0.95, 0.66, 0.56, 0.5], bark, 9))
    for k in range(5):
        yaw = math.tau * k / 5 + rng.uniform(-0.3, 0.3)
        out, up = rng.uniform(3.4, 4.6), rng.uniform(8.4, 10.2)
        a = (math.cos(yaw), math.sin(yaw))
        elbow = (a[0] * out * 0.42, a[1] * out * 0.42, 6.9 + rng.uniform(-0.4, 0.5))
        end = (a[0] * out, a[1] * out, up)
        parts.append(pk.sweep("Limb", [(0, 0, 4.4), elbow, end], [0.42, 0.28, 0.14], bark, 7))
        for q in range(3):
            y2 = yaw + (q - 1) * 0.75 + rng.uniform(-0.2, 0.2)
            t = (end[0] + math.cos(y2) * rng.uniform(1.6, 2.7), end[1] + math.sin(y2) * rng.uniform(1.6, 2.7), up + rng.uniform(-1.0, 1.4))
            parts.append(pk.sweep("Twig", [end, tuple((end[i] + t[i]) / 2 + (0.25 if i == 2 else 0) for i in range(3)), t], [0.14, 0.09, 0.04], bark, 5))
            tips.append((t, 1.0))
        tips.append(((elbow[0] * 1.5, elbow[1] * 1.5, elbow[2] + 2.0), 1.0))
    tips += [((0.4, 0.3, 11.2), 1.0), ((-1.5, 1.2, 10.8), 1.0), ((1.4, -1.3, 10.9), 1.0)]
    leaves = _Leaves()
    _bloom(leaves, rng, tips, 1.8, 66, ("BloomPale", "BloomMid", "BloomDeep"), 9.6)
    cards = leaves.objects("Bloom")
    for obj in cards:  # (each card shows the whole picture; the game shows both its sides, MeshPart.DoubleSided)
        layer = obj.data.uv_layers.active
        for poly in obj.data.polygons:
            for li, uv in zip(poly.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))):
                layer.data[li].uv = uv
    return parts + cards, []


@prop("TreeZelkova", pivot="bottom", material="SmoothPlastic", collide=False, texture=1024, set="Tokyo", anchor=(0, 0))
def tree_zelkova():
    """A zelkova for the plaza: a straight grey trunk dividing into many upswept limbs, a tall
    vase-shaped crown of small leaf clumps."""
    bark = mk.noisy("TZ_Bark", srgb(84, 80, 74), srgb(122, 116, 108), scale=12, roughness=0.85, stretch=(1, 1, 0.3))
    greens = [mk.noisy("TZ_Leaf1", srgb(38, 70, 34), srgb(70, 108, 50), scale=36, roughness=0.8),
              mk.noisy("TZ_Leaf2", srgb(46, 82, 40), srgb(86, 124, 60), scale=36, roughness=0.8),
              mk.noisy("TZ_Leaf3", srgb(30, 58, 30), srgb(58, 92, 44), scale=36, roughness=0.8)]
    return tree("TZ_", 23, trunk_h=6.5, trunk_r=0.7, limbs=6, limb_len=5.6, depth=2, spread=0.35, rise=1.05,
                droop=0.1, bark=bark, foliage=greens, clump_r=1.45, clumps_per_tip=3), []


@prop("PetalScatter", pivot="bottom", material="SmoothPlastic", collide=False, texture=512, set="Tokyo")
def petal_scatter():
    """Fallen cherry petals lying on the ground under a tree, thickest near the middle."""
    rng = random.Random(5)
    pinks = [pk.plastic("PS_Petal1", (244, 196, 212)), pk.plastic("PS_Petal2", (252, 224, 232))]
    parts = []
    for _ in range(160):
        r = 7.0 * math.sqrt(rng.random()) * rng.uniform(0.5, 1.0)
        a = rng.uniform(0, 2 * math.pi)
        parts.append(mk.box("Petal", (0.22, 0.16, 0.02), (math.cos(a) * r, math.sin(a) * r * 0.8, 0.01),
                            rot=(0, 0, rng.uniform(0, 180)), mat=rng.choice(pinks)))
    return parts, []
