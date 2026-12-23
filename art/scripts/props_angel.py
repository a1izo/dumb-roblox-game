"""The grave of "Dead by selection" (cinema/shots/death_selection.py; set "Meeting", with the other things of scenes nobody
walks in): a stone angel in two poses, her wings, and the monument with a place for two.

- AngelWeep: she stands with her face in her hands.
- AngelTake: her hands on the shoulders of whoever stands 1.5 in front of her (an R6 body, its shoulders 4 up), her face
  past the left of their head.
- AngelWings: both poses wear them. (A prop stands by the middle of its foot: OFFSETS says where that is from under her.)
- AngelGrave: two steps, a pedestal 5.0 deep whose front half is empty, a blank plate on its front, wax and candles.

She is sculpted as a solid (a distance field on a grid, meshed by OpenVDB), so cloth, hair and hands grow out of one stone,
then reduced to a game mesh. Blender axes: z up, she faces -Y, her right hand at -X."""

import math

import bpy
import numpy as np
from mathutils import Vector

import modelkit as mk
import propkit as pk
from common import srgb
from props import prop

K = 1.25  # her size: 7.5 to the top of the hair


# --- distance fields -----------------------------------------------------------------------------------------------------
def _smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def _smax(a, b, k):
    return -_smin(-a, -b, k)


def _ell(p, c, r):
    q = [(p[i] - c[i]) / r[i] for i in range(3)]
    k0 = np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2) + 1e-6
    k1 = np.sqrt((q[0] / r[0]) ** 2 + (q[1] / r[1]) ** 2 + (q[2] / r[2]) ** 2) + 1e-6
    return k0 * (k0 - 1) / k1


def _cap(p, a, b, ra, rb=None):
    rb = ra if rb is None else rb
    d = [b[i] - a[i] for i in range(3)]
    n = sum(v * v for v in d) + 1e-9
    t = np.clip(sum((p[i] - a[i]) * d[i] for i in range(3)) / n, 0, 1)
    return np.sqrt(sum((p[i] - a[i] - d[i] * t) ** 2 for i in range(3))) - (ra + (rb - ra) * t)


def _frame(p, origin, right, ahead, up):
    q = [p[i] - origin[i] for i in range(3)]
    return [sum(q[i] * axis[i] for i in range(3)) for axis in (right, ahead, up)]


def _turned(yaw, pitch, roll):
    """Her head's own axes: yaw + to her left, pitch + down, roll + to her left shoulder."""
    from mathutils import Matrix
    m = Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(pitch), 3, "X") @ Matrix.Rotation(math.radians(roll), 3, "Y")
    return tuple(m @ Vector((-1, 0, 0))), tuple(m @ Vector((0, -1, 0))), tuple(m @ Vector((0, 0, 1)))


def _robe(p):
    x, y, z = p
    zz = [0.0, 0.25, 0.8, 1.7, 2.7, 3.35, 3.6, 3.9]
    rr = [1.24, 1.16, 1.0, 0.83, 0.68, 0.56, 0.5, 0.53]
    r = np.interp(z, [v * K for v in zz], [v * K for v in rr])
    th = np.arctan2(y, x)
    low = np.clip(1 - z / (3.6 * K), 0, 1)
    # the cloth falls in folds of its own: wide ones, a few that split halfway down, and it leans to one side
    ph = th + 0.16 * np.sin(z * 0.9) * low
    folds = np.sin(ph * 9 + 0.9 * np.sin(ph * 2 + 1.0)) + 0.55 * np.sin(ph * 17 + 1.7 + z * 0.35) * np.clip(low * 1.6, 0, 1)
    sharp = np.sign(folds) * np.abs(folds) ** 0.8
    r = r + (0.105 * low ** 0.7 + 0.012) * sharp
    rho = np.sqrt(x * x + (y / 0.84) ** 2)
    d = (rho - r) * 0.72
    return _smax(_smax(d, -z, 0.05), z - 3.9 * K, 0.1)


def _head(p, at, turn):
    q = _frame(p, at, *turn)
    q = [v / K for v in q]
    s = [np.abs(q[0]), q[1], q[2]]  # (both sides at once)
    d = _ell(q, (0, -0.05, 0.1), (0.35, 0.42, 0.42))
    d = _smin(d, _ell(q, (0, 0.1, -0.14), (0.265, 0.3, 0.36)), 0.1)
    d = _smin(d, _ell(q, (0, 0.29, -0.42), (0.1, 0.09, 0.075)), 0.09)
    d = _smin(d, _ell(s, (0.17, 0.26, -0.1), (0.1, 0.1, 0.1)), 0.08)
    d = _smin(d, _ell(s, (0.12, 0.345, 0.125), (0.13, 0.055, 0.035)), 0.05)
    d = _smax(d, -_ell(s, (0.135, 0.42, 0.045), (0.088, 0.085, 0.05)), 0.045)
    d = _smin(d, _ell(s, (0.135, 0.295, 0.04), (0.078, 0.07, 0.056)), 0.012)  # (the ball of the eye: no pupil in stone)
    d = _smin(d, _cap(s, (0.075, 0.372, 0.075), (0.2, 0.32, 0.07), 0.016), 0.014)
    d = _smin(d, _cap(q, (0, 0.375, 0.1), (0, 0.47, -0.1), 0.03, 0.046), 0.045)
    d = _smin(d, _ell(s, (0.036, 0.42, -0.115), (0.034, 0.04, 0.028)), 0.025)
    d = _smin(d, _ell(q, (0, 0.375, -0.235), (0.1, 0.045, 0.026)), 0.02)
    d = _smin(d, _ell(q, (0, 0.37, -0.288), (0.082, 0.045, 0.03)), 0.02)
    d = _smax(d, -_cap(s, (0.0, 0.425, -0.262), (0.09, 0.375, -0.258), 0.0085), 0.012)
    # hair: parted in the middle, drawn back in waves to a knot
    hair = _ell(q, (0, -0.06, 0.13), (0.41, 0.47, 0.46))
    run = np.arctan2(q[2] - 0.1, np.sqrt(q[0] ** 2 + 1e-4))
    comb = np.sin(run * 19 + 5.0 * q[1] + 2.2 * np.sin(q[1] * 6)) + 0.4 * np.sin(run * 37 + 9 * q[1])
    hair = hair + 0.0135 * comb
    hair = hair + 0.03 * np.exp(-(q[0] / 0.022) ** 2) * (q[1] > -0.35)
    hair = _smax(hair, -_ell(q, (0, 0.5, -0.1), (0.285, 0.42, 0.44)), 0.03)
    hair = _smax(hair, -(q[2] + 0.34), 0.08)
    knot = _ell(q, (0, -0.52, 0.06), (0.2, 0.17, 0.19)) + 0.016 * np.sin(np.arctan2(q[2] - 0.06, q[0]) * 5 + 22 * np.sqrt(q[0] ** 2 + (q[2] - 0.06) ** 2))
    hair = _smin(hair, knot, 0.05)
    band = np.sqrt((np.sqrt((q[0] / 0.415) ** 2 + ((q[1] + 0.06) / 0.475) ** 2) - 0.965) ** 2 * 0.19 + (q[2] - 0.27 + 0.18 * q[1]) ** 2) - 0.028
    hair = _smin(hair, band, 0.012)
    return _smin(d, hair, 0.015) * K


def _hand(p, wrist, along, out, side, curl, spread=1.0):
    """A hand from the wrist along `along`, its back to `out`; `side` + the thumb to along x out, -1 the other way; curl
    (degrees a joint) toward the palm."""
    a, o = Vector(along).normalized(), Vector(out).normalized()
    o = (o - a * o.dot(a)).normalized()
    s = a.cross(o) * side
    w = Vector(wrist)

    def at(l, x, h):
        return tuple(w + a * (l * K) + s * (x * K) + o * (h * K))

    d = _smin(_ell(_frame(p, at(0.15, 0.0, 0.0), tuple(s), tuple(o), tuple(a)), (0, 0, 0), (0.135 * K, 0.062 * K, 0.19 * K)),
              _cap(p, at(-0.05, 0, 0), at(0.08, 0, 0), 0.085 * K, 0.08 * K), 0.05)
    for k in range(4):
        x = 0.1 - 0.067 * k
        long = (0.115, 0.13, 0.122, 0.095)[k]
        l, h, bend = 0.27 - 0.012 * abs(k - 1), 0.0, 0.0
        here = at(l, x, h)
        for j in range(3):
            bend += curl[j]
            r = math.radians(bend)
            step = long * (1.15, 0.9, 0.75)[j]
            l, h, x = l + math.cos(r) * step, h - math.sin(r) * step, x + 0.012 * spread * (1.2 - k)
            there = at(l, x, h)
            d = _smin(d, _cap(p, here, there, (0.038 - 0.004 * j) * K, (0.035 - 0.004 * j) * K), 0.014)
            here = there
    d = _smin(d, _cap(p, at(0.05, 0.1, -0.01), at(0.19, 0.19, -0.05), 0.046 * K, 0.04 * K), 0.03)
    return _smin(d, _cap(p, at(0.19, 0.19, -0.05), at(0.31, 0.2, -0.1), 0.038 * K, 0.032 * K), 0.012)


def _arm(p, shoulder, elbow, wrist, seed):
    """The arm in its sleeve: gathered on the upper arm, hanging open under the forearm."""
    up = _cap(p, shoulder, elbow, 0.235 * K, 0.25 * K)
    # (folds running down the sleeve, not round it: round it they read as muscle)
    turn = np.arctan2(p[1] - shoulder[1], p[0] - shoulder[0])
    up = up + 0.022 * np.sin(turn * 5 + p[2] * 2.2 + seed) + 0.01 * np.sin(turn * 11 + seed)
    mid = tuple(elbow[i] + (wrist[i] - elbow[i]) * 0.72 for i in range(3))
    fore = _cap(p, elbow, mid, 0.25 * K, 0.2 * K)
    fore = fore + 0.016 * np.sin(8 * p[0] + 7 * p[2] + seed)
    fore = _smax(fore, -_cap(p, mid, wrist, 0.13 * K, 0.17 * K), 0.03)  # (the sleeve's open end)
    d = _smin(_smin(up, fore, 0.08), _cap(p, elbow, wrist, 0.1 * K, 0.08 * K), 0.02)
    # the cloth under it: a sheet from the elbow to the middle of the forearm, falling straight down
    drop = 0.95 * K
    t = np.clip(((p[0] - elbow[0]) * (mid[0] - elbow[0]) + (p[1] - elbow[1]) * (mid[1] - elbow[1])) / ((mid[0] - elbow[0]) ** 2 + (mid[1] - elbow[1]) ** 2 + 1e-6), 0, 1)
    top = elbow[2] + (mid[2] - elbow[2]) * t
    cx, cy = elbow[0] + (mid[0] - elbow[0]) * t, elbow[1] + (mid[1] - elbow[1]) * t
    down = np.clip((top - p[2]) / drop, 0, 1)
    wide = (0.2 - 0.05 * down) * K + 0.03 * np.sin(t * 9 + down * 2 + seed)
    sheet = np.sqrt((p[0] - cx) ** 2 + (p[1] - cy) ** 2) - wide
    sheet = _smax(_smax(sheet, p[2] - top, 0.06), top - drop * (0.62 + 0.38 * (1 - t)) - p[2], 0.05) * 0.8
    return _smin(d, sheet, 0.06)


def _figure(p, pose):
    x, y, z = p
    s = [np.abs(x), y, z]
    d = _robe(p)
    chest = _ell(p, (0, 0.0, 4.12 * K), (0.6 * K, 0.42 * K, 0.76 * K))
    chest = _smin(chest, _ell(p, (0, -0.16 * K, 4.12 * K), (0.42 * K, 0.27 * K, 0.36 * K)), 0.2)
    # the gown: deep folds from both shoulders to the middle of the sash, and a heavy rolled neckline
    vee = s[0] * 1.15 + (4.75 * K - z) * 0.62
    chest = chest + 0.03 * np.sin(vee * 17 + 0.8 * np.sin(x * 5)) * np.clip((4.8 * K - z) / 0.3, 0, 1) * (y < 0.12)
    d = _smin(d, chest, 0.12)
    ring = (np.sqrt(x * x + (y / 0.8) ** 2) - 0.545 * K)
    sash = np.sqrt((ring / 0.075) ** 2 + ((z - 3.52 * K + 0.06 * np.sin(np.arctan2(y, x) * 2)) / 0.13) ** 2) - 1 + 0.12 * np.sin(z * 60)
    d = _smin(d, sash * 0.07, 0.03)
    neck = np.sqrt(x * x + ((y + 0.03) / 0.85) ** 2) - 0.33 * K
    rim = z - (4.62 + 0.3 * y) * K
    d = _smin(d, np.sqrt(neck ** 2 + rim ** 2) - 0.062 * K - 0.01 * np.sin(np.arctan2(y, x) * 14), 0.05)
    tails = _cap(p, (0.3, -0.5 * K, 3.4 * K), (0.42, -0.72 * K, 2.2 * K), 0.07, 0.11)
    d = _smin(d, tails + 0.015 * np.sin(x * 40), 0.03)
    d = _smin(d, _cap(s, (0.0, 0.02, 4.72 * K), (0.52 * K, 0.02, 4.62 * K), 0.19 * K, 0.2 * K), 0.12)
    head, turn = pose["head"], _turned(*pose["turn"])
    chin = tuple(head[i] - turn[2][i] * 0.2 * K - turn[1][i] * 0.08 * K for i in range(3))
    d = _smin(d, _cap(p, (0, 0.04, 4.75 * K), chin, 0.17 * K, 0.155 * K), 0.09)
    for k, side in enumerate((-1, 1)):
        a = pose["arms"][k]
        sh = (side * 0.6 * K, 0.02, 4.55 * K)
        d = _smin(d, _arm(p, sh, a["elbow"], a["wrist"], 1.7 * k), 0.09)
        d = _smin(d, _hand(p, a["wrist"], a["along"], a["out"], a["thumb"], a["curl"]), 0.03)
    return np.minimum(d, _head(p, head, turn))


WEEP = dict(head=(0.0, -0.24 * K, 5.42 * K), turn=(3, 30, -3), arms=[
    dict(elbow=(-0.66 * K, -0.62 * K, 4.2 * K), wrist=(-0.27 * K, -0.86 * K, 4.92 * K), along=(0.24, 0.02, 1.0), out=(-0.35, -1.0, 0.05), thumb=1, curl=(6, 14, 12)),
    dict(elbow=(0.68 * K, -0.6 * K, 4.16 * K), wrist=(0.27 * K, -0.88 * K, 4.88 * K), along=(-0.22, 0.03, 1.0), out=(0.35, -1.0, 0.05), thumb=-1, curl=(8, 16, 12))])
# (the shoulders of an R6 body 1.5 ahead of her: x 1 to 2 either side, y -1 to -2, its top at 4.0)
TAKE = dict(head=(0.36, -0.46 * K, 5.42 * K), turn=(15, 23, 11), arms=[
    dict(elbow=(-1.12 * K, -0.2 * K, 4.0 * K), wrist=(-1.3, -1.12, 4.2), along=(-0.02, -1.0, -0.12), out=(0.05, -0.1, 1.0), thumb=-1, curl=(10, 44, 34)),
    dict(elbow=(1.14 * K, -0.18 * K, 4.02 * K), wrist=(1.3, -1.12, 4.2), along=(0.02, -1.0, -0.12), out=(-0.05, -0.1, 1.0), thumb=1, curl=(8, 46, 36))])


def _sculpt(name, pose, mat, tris, step=0.034):
    import openvdb
    lo, hi = (-2.1, -2.4, -0.06), (2.1, 1.6, 7.9)
    axes = [np.arange(lo[i], hi[i], step, dtype=np.float32) for i in range(3)]
    field = np.empty([len(a) for a in axes], np.float32)
    for k in range(0, len(axes[0]), 16):  # (in slices, for the memory)
        field[k:k + 16] = _figure(np.meshgrid(axes[0][k:k + 16], axes[1], axes[2], indexing="ij"), pose)
    grid = openvdb.FloatGrid(1.0)
    grid.copyFromArray(field)
    pts, _, quads = grid.convertToPolygons(0.0, 0.0)
    pts = pts * step + np.array(lo)
    me = bpy.data.meshes.new(name)
    me.from_pydata(pts.tolist(), [], quads[:, ::-1].tolist())
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    # (loose crumbs go, the largest body stays)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    seen, islands = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        stack, isle = [v], []
        seen.add(v)
        while stack:
            u = stack.pop()
            isle.append(u)
            for e in u.link_edges:
                o = e.other_vert(u)
                if o not in seen:
                    seen.add(o)
                    stack.append(o)
        islands.append(isle)
    islands.sort(key=len)
    for isle in islands[:-1]:
        bmesh.ops.delete(bm, geom=isle, context="VERTS")
    if sum(f.normal.dot(f.calc_center_median() - Vector((0, 0, f.calc_center_median().z))) for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    dec = obj.modifiers.new("Dec", "DECIMATE")
    dec.ratio = tris / (2 * len(me.polygons))
    low = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    obj.modifiers.clear()
    obj.data = low
    bpy.data.meshes.remove(me)
    low.materials.clear()
    low.materials.append(mat)
    low.polygons.foreach_set("use_smooth", [True] * len(low.polygons))
    return obj


# --- the wings ---------------------------------------------------------------------------------------------------------
def _blade(verts, faces, root, along, across, length, width, curl, thick):
    normal = along.cross(across).normalized()
    rows, start = 7, len(verts)
    for i in range(rows):
        t = i / (rows - 1)
        half = width * 0.5 * ((0.35 + 0.65 * min(1, t / 0.35)) if t < 0.55 else math.sqrt(max(0.02, 1 - ((t - 0.55) / 0.45) ** 2 * 0.97)))
        c = root + along * (length * t) + normal * (curl * t * t)
        for sv, lift in ((-1, 0.0), (0, 0.055 * width + thick), (1, 0.0), (0, -thick)):
            verts.append(tuple(c + across * (half * sv) + normal * lift))
    for i in range(rows - 1):
        for j in range(4):
            a, b = start + 4 * i + j, start + 4 * i + (j + 1) % 4
            faces.append((a, b, b + 4, a + 4))
    faces.append(tuple(start + j for j in (3, 2, 1, 0)))
    faces.append(tuple(start + 4 * (rows - 1) + j for j in range(4)))


def _spline(points, t):
    f = t * (len(points) - 1)
    i = min(int(f), len(points) - 2)
    u = f - i
    p = [Vector(points[max(0, min(len(points) - 1, i + k))]) for k in (-1, 0, 1, 2)]
    return K / 1.16 * 0.5 * (2 * p[1] + (p[2] - p[0]) * u + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * u * u + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * u ** 3)


def _wing(side, verts, faces):
    """Raised and half open: up from the shoulder blade to the wrist over her head, then out and down; the long feathers
    hang from the hand, the shorter from the arm, three rows of coverts over their roots."""
    line = [(0.18, 0.36, 4.75), (0.75, 0.78, 6.0), (1.45, 1.02, 7.3), (2.15, 1.1, 7.55), (2.75, 1.05, 6.95)]
    line = [(side * x, y, z) for x, y, z in line]
    rows = ((22, (2.0, 2.9, 4.4), 0.5, 0.0), (22, (1.25, 1.75, 2.5), 0.44, -0.07), (24, (0.72, 0.95, 1.25), 0.38, -0.13), (26, (0.4, 0.5, 0.6), 0.3, -0.18))
    for layer, (count, longs, width, off) in enumerate(rows):
        for k in range(count):
            u = 0.02 + 0.98 * k / (count - 1)
            root = _spline(line, u) + Vector((0, off, -0.03 * layer))
            ang = math.radians(-97 + 48 * u ** 1.8)
            along = Vector((side * math.cos(ang), 0.1 - 0.04 * layer, math.sin(ang))).normalized()
            across = along.cross(Vector((0, -1, 0))).normalized()
            long = longs[0] + (longs[1] - longs[0]) * min(1, u * 2) + (longs[2] - longs[1]) * max(0, u * 2 - 1)
            long *= K / 1.16 - 0.28 * max(0, (u - 0.8) / 0.2)
            wob = math.sin(k * 7.3 + layer * 2.1)
            _blade(verts, faces, root + Vector((0, -0.012 * (k % 2), 0)), along, across, long * (1 + 0.04 * wob), width * (1 + 0.06 * wob), 0.16 + 0.05 * wob, 0.018)
    # the arm of the wing, under the smallest row
    ring = 10
    for i in range(17):
        c = _spline(line, i / 16) + Vector((0, -0.08, 0.02))
        t = (_spline(line, min(1, i / 16 + 0.02)) - _spline(line, max(0, i / 16 - 0.02))).normalized()
        n = t.cross(Vector((0, 1, 0))).normalized()
        b = t.cross(n)
        r = 0.2 * (1 - 0.55 * i / 16)
        for k in range(ring):
            a = math.tau * k / ring
            verts.append(tuple(c + n * (math.cos(a) * r) + b * (math.sin(a) * r * 0.8)))
        if i:
            s = len(verts) - 2 * ring
            for k in range(ring):
                faces.append((s + k, s + (k + 1) % ring, s + ring + (k + 1) % ring, s + ring + k))


def _stone(name="Ag_Stone"):
    return mk.noisy(name, srgb(158, 159, 158), srgb(204, 202, 195), scale=5, roughness=0.88, kind="stone")


@prop("AngelWeep", pivot="bottom", material="SmoothPlastic", collide=False, texture=1024, exact=True, set="Meeting")
def angel_weep():
    return [_sculpt("Weep", WEEP, _stone(), 17500)], []


@prop("AngelTake", pivot="bottom", material="SmoothPlastic", collide=False, texture=1024, exact=True, set="Meeting")
def angel_take():
    return [_sculpt("Take", TAKE, _stone(), 17500)], []


@prop("AngelWings", pivot="bottom", material="SmoothPlastic", collide=False, texture=1024, set="Meeting")
def angel_wings():
    verts, faces = [], []
    for side in (-1, 1):
        _wing(side, verts, faces)
    me = bpy.data.meshes.new("Wings")
    me.from_pydata(verts, [], faces)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    me.materials.append(_stone())
    obj = bpy.data.objects.new("Wings", me)
    bpy.context.scene.collection.objects.link(obj)
    return [obj], []


# --- the monument --------------------------------------------------------------------------------------------------------
TOP = 3.1  # the pedestal's top; she stands 1.05 behind its middle, the place in front of her is 0.45 ahead of it
CANDLES = [(-2.75, -1.9, 0.62, 0.95), (-2.35, -2.35, 0.5, 0.6), (-3.1, -2.45, 0.3, 0.42), (2.7, -2.1, 0.55, 0.75),
           (3.05, -1.6, 0.6, 1.15), (2.35, -2.5, 0.28, 0.5), (1.7, -2.62, 0.9, 0.42), (-1.75, -2.6, 0.92, 0.55)]


@prop("AngelGrave", pivot="bottom", material="SmoothPlastic", collide=False, texture=1024, set="Meeting")
def angel_grave():
    dark = mk.noisy("Gv_Stone", srgb(74, 74, 76), srgb(142, 140, 134), scale=5, roughness=0.9, kind="stone")
    pale = _stone("Gv_Pale_Stone")
    wax = mk.noisy("Gv_Wax", srgb(214, 206, 188), srgb(240, 234, 220), scale=9, roughness=0.5, kind="matte")
    wick = mk.flat("Gv_Wick", srgb(24, 20, 18), 0.9, kind="matte")

    def slab(name, w, dd, z0, z1, mat, r=0.05, y=0.0):
        return pk.rounded(name, (w, dd, z1 - z0), (0, y, (z0 + z1) / 2), mat, r=r)

    parts = [slab("Bed", 8.2, 8.4, -0.9, 0.22, dark, 0.07), slab("Step", 6.7, 6.9, 0.2, 0.6, dark, 0.06),
             slab("Plinth", 5.0, 5.7, 0.58, 0.98, pale, 0.09), slab("Die", 4.3, 5.0, 0.95, 2.62, dark, 0.04),
             slab("Lip", 4.6, 5.3, 2.56, 2.74, pale, 0.08), slab("Cap", 4.95, 5.65, 2.72, TOP, pale, 0.1)]
    # the plate on its front, sunk in a frame: nothing on it yet
    front = -2.5
    parts.append(pk.rounded("Plate", (2.9, 0.1, 0.92), (0, front - 0.02, 1.78), pale, r=0.03))
    for x, z, w, h in ((0, 2.29, 3.2, 0.1), (0, 1.27, 3.2, 0.1), (-1.55, 1.78, 0.1, 1.1), (1.55, 1.78, 0.1, 1.1)):
        parts.append(pk.rounded("Frame", (w, 0.18, h), (x, front - 0.05, z), dark, r=0.035))
    for side in (-1, 1):
        parts.append(pk.rounded("Post", (0.42, 0.42, 1.62), (side * 2.02, front + 0.03, 1.78), pale, r=0.05))
        # (two worn places in the stone, where somebody's feet would go)
        parts.append(pk.rounded("Foot", (0.86, 1.02, 0.05), (side * 0.5, -0.45, TOP + 0.005), dark, r=0.02))
    flames = []
    for k, (x, y, base, h) in enumerate(CANDLES):
        foot = 0.6 if abs(x) < 3.35 and abs(y) < 3.45 else 0.22
        lump = 0.34 + 0.07 * (k % 3)
        parts.append(mk.lathe(f"Heap{k}", [(0.0, 0.0), (lump, 0.0), (lump * 0.86, 0.09), (lump * 0.55, 0.17), (0.17, 0.24), (0.0, 0.25)],
                              (x, y, foot - 0.02), wax, 18))
        parts.append(mk.lathe(f"Candle{k}", [(0.0, 0.0), (0.14, 0.0), (0.125, h * 0.5), (0.13, h * 0.92), (0.115, h), (0.07, h - 0.05), (0.0, h - 0.06)],
                              (x, y, foot + 0.16), wax, 14))
        parts.append(mk.cylinder(f"Wick{k}", 0.013, 0.09, (x, y, foot + 0.16 + h), mat=wick, verts=5))
        for j in range(3):
            a = 2.1 * j + k
            parts.append(mk.cylinder(f"Run{k}{j}", 0.026, h * (0.35 + 0.2 * j), (x + 0.125 * math.cos(a), y + 0.125 * math.sin(a), foot + 0.16 + h * (0.8 - 0.1 * j)),
                                     mat=wax, verts=6))
        flames.append((x, y, foot + 0.16 + h + 0.04, 0.3))
    return parts, [], {"flames": flames}
