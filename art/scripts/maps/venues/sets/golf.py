"""A golf green on a hilltop, a storm just gone (the death "Struck by Lightning": cinema/shots/death_lightning.py). The origin
(plan.GOLF) is the hole: a real one (its cup is the prop GolfCup). The green is flat (y 0) for some fourteen studs round it, mown in
stripes, its shoulder rolling down to the rough; the bare oak that was struck before stands beside it, a bunker lies beyond,
trees close the horizon all round. The cup, the flag, the bag, the ball and the club are the shot's own."""

import math
import random

from maps.venues.scenes import models, parts
from maps.venues.sets import plan as P

OX, OZ = P.GOLF
CUP = 0.42  # the hole's radius
MID = (0.6, 4.2)  # the green's middle, from the hole
SEGS = 72


def shape(a, r0, wob, seed):
    """A mown edge: not a circle, not an egg."""
    return r0 * (1 + wob * math.sin(2 * a + seed) + 0.6 * wob * math.sin(3 * a + 1.7 * seed))


def edge(a, grow=0.0):
    """How far from the hole the green ends, along angle a."""
    lo, hi = 1.0, 40.0
    for _ in range(26):
        r = (lo + hi) / 2
        x, z = math.cos(a) * r - MID[0], math.sin(a) * r - MID[1]
        b = math.atan2(z, x)
        if math.hypot(x, z) < shape(b, 14.0, 0.07, 0.8) + grow:
            lo = r
        else:
            hi = r
    return lo


BUNKER = (12.5, -14.0)


def ground(x, z):
    """The hill under everything (from the hole)."""
    gx, gz = x - MID[0], z - MID[1]
    r = math.hypot(gx, gz)
    y = -0.42
    if r > 17:
        d = r - 17
        y -= 0.011 * d * d if d < 26 else 7.4 + 0.3 * (d - 26) if d < 60 else 17.6
    if r > 84:  # wooded hills all round, high enough that nothing past them shows (the venue's other sets stand not far off)
        y += min(42.0, 0.78 * (r - 84) + 5.0 * parts.noise2(x, z, 81, 2, 40) * min(1.0, (r - 84) / 20))
    y += 0.5 * parts.noise2(x, z, 77, 3, 26) * min(1.0, max(0.0, (r - 17) / 12))
    if math.hypot(x, z) < 6:
        y = min(y, -1.8)
    b = math.hypot((x - BUNKER[0]) / 6.0, (z - BUNKER[1]) / 3.8)
    if b < 1.25:
        y -= 0.9 * (1 - min(1.0, b / 1.25) ** 2)
    return y


def disc(s, mat, rings, ys, centre=(0.0, 0.0)):
    """A flat mesh of rings (each a function of the angle giving its radius), at heights ys (a function of x, z)."""
    verts, normals, faces, uvs = [], [], [], []
    for ring, y in zip(rings, ys):
        for k in range(SEGS):
            a = math.tau * k / SEGS
            r = ring(a)
            x, z = centre[0] + math.cos(a) * r, centre[1] + math.sin(a) * r
            verts.append((OX + x, y(x, z) if callable(y) else y, OZ + z))
            normals.append((0.0, 1.0, 0.0))
    for i in range(len(rings) - 1):
        for k in range(SEGS):
            a, b = i * SEGS + k, i * SEGS + (k + 1) % SEGS
            c, d = a + SEGS, b + SEGS
            for f in ((a, b, c), (b, d, c)):
                p, q, r = (verts[v] for v in f)
                up = (q[2] - p[2]) * (r[0] - p[0]) - (q[0] - p[0]) * (r[2] - p[2])
                f = f if up > 0 else (f[0], f[2], f[1])
                faces.append(f)
                uvs.append([(verts[v][0], verts[v][2]) for v in f])
    s.mesh(mat, verts, faces, uvs, normals, ground=True)


def green(s):
    ends = {}

    def at(share):
        def ring(a):
            key = round(a, 5)
            if key not in ends:
                ends[key] = edge(a)
            return CUP + (ends[key] - CUP) * share
        return ring

    shares = [0.0, 0.02, 0.05, 0.1, 0.18, 0.3, 0.45, 0.6, 0.75, 0.88, 0.96, 1.0]
    disc(s, "MownGreen", [at(u) for u in shares], [0.0] * 10 + [-0.05, -0.2])
    out = lambda grow: (lambda a: at(1.0)(a) + grow)  # noqa: E731
    disc(s, "MownFringe", [out(0.0), out(0.5), out(1.6), out(2.6)], [-0.2, -0.28, -0.4, -0.75])


def build(s):
    def step(x, z):
        d = max(abs(x - OX), abs(z - OZ))
        return 2.0 if d < 40 else 5.0

    parts.heightfield(s, "MeadowGrass", OX - 128, OZ - 128, OX + 128, OZ + 128, step, lambda x, z: ground(x - OX, z - OZ), tile=32.0)
    green(s)
    bx, bz = BUNKER
    disc(s, "BunkerSand", [lambda a: 0.01] + [lambda a, k=k: k * shape(a, 4.4, 0.16, 2.1) * (1.25 if abs(math.cos(a)) > 0.7 else 1.0)
                                              for k in (0.4, 0.75, 1.0)],
         [lambda x, z: ground(x, z) + 0.12] * 3 + [lambda x, z: ground(x, z) + 0.03], BUNKER)
    # the oak: struck once already
    parts.bare_tree(s, "Bark", OX - 21.0, OZ + 26.0, ground(-21.0, 26.0) - 0.3, 31.0, seed=1401, levels=5, trunk=1.3, spread=34.0,
                    lean=(0.08, 0.04))
    rng = random.Random(1402)
    for k in range(420):  # the rough, long and wet, never on the mown part
        a = rng.uniform(0, math.tau)
        r = edge(a) + 2.4 + abs(rng.gauss(0, 9))
        x, z = math.cos(a) * r, math.sin(a) * r
        if math.hypot((x - bx) / 7.0, (z - bz) / 4.8) < 1:
            continue
        models.grass_clump(s, OX + x, OZ + z, ground(x, z), seed=1450 + k, blades=7, height=(0.4, 1.15), spread=0.34, dry=0.3)
    for k in range(7):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(24, 40)
        x, z = math.cos(a) * r, math.sin(a) * r
        models.rock(s, "RockGrey", (OX + x, ground(x, z) - 0.2, OZ + z), (rng.uniform(0.8, 1.8), rng.uniform(0.5, 1.1), rng.uniform(0.8, 1.6)),
                    seed=1410 + k)
    # the wood round the course: near trunks full, the ones behind bigger so the edge of the ground is never seen
    for ring, (r0, count, size) in enumerate(((74, 13, 0.85), (90, 19, 1.05), (107, 20, 1.3))):
        for k in range(count):
            a = math.tau * (k + 0.5 * ring + rng.uniform(-0.3, 0.3)) / count
            r = r0 + rng.uniform(-6, 6)
            x, z = math.cos(a) * r, math.sin(a) * r
            s.prop("CoursePine" if rng.random() < 0.42 else "CourseOak", OX + x, OZ + z, rng.uniform(0, 360), size * rng.uniform(0.85, 1.2), ground(x, z) - 0.6)
