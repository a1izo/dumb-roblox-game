"""What stands in the upstairs hall (the death "Taken by the Dark": cinema/shots/death_dark.py, the hall:
maps/venues/sets/hallway.py), in the set "Meeting" with the other props of rooms nobody walks in.

- DarkShape: somebody very tall in a long black coat, seen against a window; DarkShapeBend: the same, bent down over whoever is there.
- DarkHandLay, DarkHandGrip: one long black hand on a ragged sleeve, laid flat, or closed on something. The fingers point to -Y,
  the palm is down (-Z).
- HallCoatStand: a bentwood stand with an overcoat on it, somebody's shoulders in the dark; HallHat: the hat on top.
- HallLever: the lever of the light switch, its pin at the middle, pointing to -Y.
- HallTorch: a chrome torch, its glass at -Y."""

import math
import random

import bmesh

import modelkit as mk
import propkit as pk
from common import srgb
from props import prop
from props_lobby import _blob
from props_mapown import bar, spline, turned

SHAPE_H = 8.7


def _black():
    return mk.noisy("Dk_Cloth", srgb(5, 5, 8), srgb(15, 15, 21), scale=7, roughness=0.92)


def _skin():
    return mk.noisy("Dk_Skin", srgb(8, 8, 12), srgb(26, 26, 34), scale=9, roughness=0.42)


def _coat(name, spine, half, folds, mat, seed=1, open_=0.0, ragged=0.5, n=64):
    """A long coat round a bent line: at each share of the spine half its width and half its depth, folds that fan out toward the
    hem, a ragged edge. spine: points hem to collar; half: [(share, w, d)]; open_: how far its front falls open (radians)."""
    rng = random.Random(seed)
    line = spline(spine, 8)
    rows = len(line)
    ripples = [(rng.uniform(5, 13), rng.uniform(0, 6.28), rng.uniform(0.5, 1.0)) for _ in range(5)]
    teeth = [rng.uniform(0, 1) for _ in range(n)]

    def size(u):
        for (a, wa, da), (b, wb, db) in zip(half, half[1:]):
            if u <= b:
                k = (u - a) / (b - a)
                k = k * k * (3 - 2 * k)
                return wa + (wb - wa) * k, da + (db - da) * k
        return half[-1][1:]

    bm = bmesh.new()
    grid = []
    for j, p in enumerate(line):
        u = j / (rows - 1)
        q0, q1 = line[max(0, j - 1)], line[min(rows - 1, j + 1)]
        ty, tz = q1[1] - q0[1], q1[2] - q0[2]
        m = math.hypot(ty, tz)
        ty, tz = ty / m, tz / m
        w, d = size(u)
        ring = []
        for i in range(n):
            a = math.tau * i / n
            wave = sum(k * math.sin(f * a + ph + 0.8 * u) for f, ph, k in ripples) / 5
            r = 1 + folds * (1 - u) ** 0.8 * wave
            x, y = w * math.sin(a) * r, -d * math.cos(a) * r  # (a = 0: its front, -Y)
            drop = ragged * teeth[i] * (1 - teeth[i - 1] * 0.5) if j == 0 else 0.0
            ring.append(bm.verts.new((p[0] + x, p[1] + y * tz, p[2] - y * ty + drop)))
        grid.append(ring)
    for a, b in zip(grid, grid[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(grid[0])
    bm.faces.new(grid[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = mk._obj_from_bm(name, bm, mat)
    mk.smooth(obj)
    return obj


def _fingers(at, points, curl, spread, long=1.0, size=1.0):
    """The balls of one long hand: at the wrist's middle, the fingers' way -Y, the palm -Z; curl: degrees at each of three joints."""
    ball = []
    ax, ay, az = at

    def put(x, y, z, r):
        ball.append(("ball", (ax + x * size, ay + y * size, az + z * size), r * size))

    for x, y, r in ((-0.2, -0.1, 0.2), (0.2, -0.1, 0.2), (0.0, 0.05, 0.22), (-0.24, -0.45, 0.19), (0.0, -0.48, 0.2), (0.24, -0.45, 0.19),
                    (-0.28, -0.76, 0.155), (-0.09, -0.8, 0.165), (0.1, -0.8, 0.165), (0.28, -0.74, 0.15)):
        put(x, y, 0.0, r)
    for k, (x0, length) in enumerate(((-0.29, 0.86), (-0.1, 1.0), (0.1, 1.0), (0.29, 0.8))):
        way = math.radians(spread * (k - 1.5))
        x, y, z, tip = x0, -0.8, 0.0, 0.0
        for j, share in enumerate((0.5, 0.42, 0.4)):
            tip += math.radians(curl[j] if not points or k != points - 1 else curl[j] * 0.15)
            step = length * long * share
            m = 11
            for i in range(m):
                x += math.sin(way) * math.cos(tip) * step / m
                y -= math.cos(way) * math.cos(tip) * step / m
                z -= math.sin(tip) * step / m
                knob = 0.024 if i == 0 else 0.0
                put(x, y, z, 0.1 - 0.016 * j - 0.0022 * i * (j == 2) + knob)
    x, y, z = 0.34, -0.15, -0.03  # the thumb
    for j, (way, tip, step) in enumerate(((48, 12 + curl[0] * 0.5, 0.42), (26, 22 + curl[1] * 0.8, 0.42), (8, 30 + curl[2] * 0.8, 0.36))):
        for i in range(6):
            w, t = math.radians(way), math.radians(tip)
            x += math.sin(w) * math.cos(t) * step / 6
            y -= math.cos(w) * math.cos(t) * step / 6
            z -= math.sin(t) * step / 6
            put(x, y, z, 0.12 - 0.02 * j + (0.02 if i == 0 else 0))
    return ball


def _sleeve(name, line, r0, r1, mat, seed=3):
    """A torn sleeve from the wrist up the arm, strips hanging off its cuff."""
    rng = random.Random(seed)
    pts = spline(line, 6)
    n = len(pts)
    parts = [bar(name, pts, [r0 + (r1 - r0) * i / (n - 1) + 0.035 * math.sin(i * 1.9) for i in range(n)], mat, sides=18)]
    x, y, z = pts[0]
    for k in range(9):
        a = math.tau * k / 9 + rng.uniform(-0.2, 0.2)
        cx, cz = r0 * math.cos(a), r0 * math.sin(a)
        long = rng.uniform(0.25, 0.7)
        parts.append(bar(f"{name}Rag{k}", spline([(x + cx * 0.8, y + 0.25, z + cz * 0.8), (x + cx * 1.12, y - 0.05, z + cz * 1.12),
                                                  (x + cx * 1.1, y - long * 0.5, z + cz * 0.9 - 0.08), (x + cx, y - long * 0.8, z + cz * 0.7 - 0.22)], 3),
                         [0.075 - 0.005 * i for i in range(10)], mat, sides=6))
    return parts


def _hand(curl, spread, points=0):
    skin, cloth = _skin(), _black()
    parts = [_blob("DkHand", _fingers((0, 0, 0), points, curl, spread, long=1.5), 0.045, 0.3, skin)]
    parts += _sleeve("DkSleeve", [(0, 0.12, 0.0), (0, 1.2, 0.05), (0, 2.6, 0.3), (0, 4.4, 0.75), (0, 6.6, 1.5)], 0.25, 0.42, cloth)
    return parts, []


@prop("DarkHandLay", pivot="centre", material="SmoothPlastic", collide=False, texture=512, set="Meeting", exact=True)
def dark_hand_lay():
    """A long black hand coming down flat on something, palm down."""
    return _hand((9, 16, 20), 9)


@prop("DarkHandGrip", pivot="centre", material="SmoothPlastic", collide=False, texture=512, set="Meeting", exact=True)
def dark_hand_grip():
    """The same hand closed round something under its palm."""
    return _hand((38, 62, 52), 5)


def _shape(bend):
    cloth, skin = _black(), _skin()
    white = mk.flat("Dk_Eye", srgb(226, 230, 236), 0.35)
    if bend:
        spine = [(0, 0.25, 0.0), (0, 0.3, 2.4), (0, 0.25, 4.6), (0, -0.15, 6.2), (0, -1.0, 7.3), (0, -1.75, 7.6)]
        head, look = (0.12, -2.72, 7.12), -52.0
        shoulder = (-1.15, 7.25)
    else:
        spine = [(0, 0.0, 0.0), (0, 0.05, 2.4), (0, 0.1, 4.6), (0, 0.05, 6.0), (0, -0.05, 6.8), (0, -0.1, 7.15)]
        head, look = (0.16, -0.24, 8.0), -6.0
        shoulder = (-0.02, 6.7)
    half = [(0.0, 1.05, 0.8), (0.35, 0.8, 0.62), (0.62, 0.72, 0.5), (0.82, 1.02, 0.5), (0.93, 0.98, 0.42), (1.0, 0.34, 0.28)]
    parts = [_coat("Coat", spine, half, 0.24, cloth, seed=5, ragged=0.7)]
    # the head: long, bald, hung a little to one side on a thin neck
    a = math.radians(look)
    fwd, up = (0, -math.cos(a), math.sin(a)), (0, math.sin(a), math.cos(a))
    at = lambda x, f, u: (head[0] + x, head[1] + fwd[1] * f + up[1] * u, head[2] + fwd[2] * f + up[2] * u)  # noqa: E731
    neck = spline([(spine[-1][0], spine[-1][1], spine[-1][2] - 0.35), (0.04, (spine[-1][1] + head[1]) / 2 + 0.05, (spine[-1][2] + head[2]) / 2 - 0.05), at(0, 0.02, -0.35)], 6)
    balls = [("ball", p, 0.2) for p in neck]
    balls += [("ball", at(0, 0, 0.22), 0.5), ("ball", at(0, -0.04, 0.42), 0.46), ("ball", at(0, 0.06, -0.12), 0.42), ("ball", at(0, 0.14, -0.42), 0.32),
              ("ball", at(0.16, 0.2, -0.05), 0.24), ("ball", at(-0.16, 0.2, -0.05), 0.24)]
    parts.append(_blob("DkHead", balls, 0.075, 0.3, skin))
    for side in (-1, 1):
        parts.append(mk.sphere("Eye", 0.085, at(side * 0.18, 0.47, 0.12), (1, 0.75, 1), mat=white, segments=14, rings=10))
    for side in (-1, 1):
        sy, sz = shoulder
        if bend:  # (the arms hang down either side of whoever stands under it)
            line = [(side * 0.5, sy, sz + 0.12), (side * 0.95, sy - 0.05, sz - 0.12), (side * 1.42, sy - 0.35, sz - 1.4), (side * 1.62, sy - 0.75, sz - 3.0), (side * 1.42, sy - 1.55, sz - 4.3)]
        else:
            line = [(side * 0.45, sy, sz + 0.1), (side * 0.92, sy, sz - 0.18), (side * 1.16, sy + 0.08, sz - 1.5), (side * 1.24, sy + 0.02, sz - 3.1), (side * 1.12, sy - 0.22, sz - 4.5)]
        pts = spline(line, 7)
        n = len(pts)
        parts.append(bar("Sleeve", pts, [(0.37 - 0.16 * i / (n - 1) + 0.012 * math.sin(i * 2.1)) * min(1.0, 0.45 + 0.09 * i) for i in range(n)], cloth, sides=14))
        # the hand: long fingers hanging
        x, y, z = pts[-1]
        balls = []
        for px, py, r in ((-0.14, 0.05, 0.16), (0.12, 0.05, 0.16), (0.0, 0.3, 0.17), (-0.15, 0.45, 0.13), (0.12, 0.45, 0.13)):
            balls.append(("ball", (x + px * 0.5, y + px, z - py), r))
        for k in range(4):
            f0 = -0.2 + 0.13 * k
            for i in range(15):
                u = i / 14
                balls.append(("ball", (x - side * 0.22 * u * u, y + f0 * (1 + 0.5 * u) - 0.06 * u, z - 0.5 - u * (1.05 - 0.09 * abs(k - 1.4))), 0.082 - 0.03 * u))
        for i in range(9):
            u = i / 8
            balls.append(("ball", (x - side * 0.1 * u, y - 0.2 - 0.24 * u, z - 0.12 - 0.6 * u), 0.09 - 0.02 * u))
        parts.append(_blob("DkHang", balls, 0.045, 0.3, skin))
    return parts, []


@prop("DarkShape", pivot="bottom", material="SmoothPlastic", collide=False, texture=1024, set="Meeting", exact=True)
def dark_shape():
    """Somebody far too tall in a long black coat, standing still."""
    return _shape(False)


@prop("DarkShapeBend", pivot="bottom", material="SmoothPlastic", collide=False, texture=1024, set="Meeting", exact=True)
def dark_shape_bend():
    """The same one, bent down from a great height to look at somebody."""
    return _shape(True)


@prop("HallCoatStand", pivot="bottom", material="SmoothPlastic", collide=False, texture=1024, set="Meeting", exact=True)
def hall_coat_stand():
    """A bentwood coat stand with a big overcoat on it: in the dark, somebody's shoulders."""
    wood = mk.wood("Hs_Wood", srgb(82, 52, 32), srgb(56, 35, 21), roughness=0.4)
    cloth = mk.noisy("Hs_Cloth", srgb(58, 60, 66), srgb(84, 86, 94), scale=22, roughness=0.95)
    lining = mk.flat("Hs_Lining", srgb(70, 26, 30), 0.6)
    horn = pk.plastic("Hs_Horn", (30, 24, 20), 0.3)
    parts = [turned("Column", [(0.0, 0.0), (0.14, 0.0), (0.12, 0.03), (0.1, 0.5), (0.13, 0.55), (0.09, 0.6), (0.085, 0.96), (0.13, 0.98), (0.0, 1.0)],
                    (0, 0, 0.4), (0, 0, 7.05), wood, segments=16)]
    for k in range(4):
        a = math.radians(45 + 90 * k)
        c, s = math.cos(a), math.sin(a)
        leg = spline([(0.05 * c, 0.05 * s, 2.0), (0.26 * c, 0.26 * s, 1.5), (0.56 * c, 0.56 * s, 0.8), (0.92 * c, 0.92 * s, 0.2), (1.04 * c, 1.04 * s, 0.05)], 5)
        parts.append(bar("Leg", leg, [0.055 + 0.03 * j / (len(leg) - 1) for j in range(len(leg))], wood, sides=10))
        hook = spline([(0.04 * c, 0.04 * s, 6.7), (0.34 * c, 0.34 * s, 6.55), (0.62 * c, 0.62 * s, 6.4), (0.7 * c, 0.7 * s, 6.6), (0.58 * c, 0.58 * s, 6.76)], 5)
        parts.append(bar("Hook", hook, 0.045, wood, sides=8))
    half = [(0.0, 1.0, 0.62), (0.4, 0.86, 0.52), (0.72, 0.9, 0.46), (0.88, 1.0, 0.42), (0.96, 0.7, 0.36), (1.0, 0.26, 0.24)]
    parts.append(_coat("Overcoat", [(0, 0.05, 1.9), (0, 0.04, 3.2), (0, 0.02, 4.6), (0, 0.0, 5.7), (0, 0.0, 6.25), (0, 0.0, 6.5)], half, 0.16, cloth, seed=11, ragged=0.0))
    for side in (-1, 1):
        line = spline([(side * 0.45, 0.0, 6.12), (side * 0.9, 0.0, 5.86), (side * 1.15, 0.02, 5.0), (side * 1.2, 0.0, 4.0), (side * 1.12, -0.08, 2.95)], 7)
        n = len(line)
        parts.append(bar("CoatSleeve", line, [(0.33 - 0.08 * i / (n - 1) + 0.01 * math.sin(i * 2.3)) * min(1.0, 0.45 + 0.09 * i) for i in range(n)], cloth, sides=16))
        parts.append(mk.cylinder("Cuff", 0.255, 0.4, (side * 1.125, -0.07, 3.1), mat=cloth, verts=20, bevel=0.03))
        parts.append(mk.cylinder("CuffIn", 0.2, 0.02, (side * 1.12, -0.085, 2.935), mat=lining, verts=16))
        # its lapels, laid out on the chest
        lapel = [(side * 0.1, 6.25), (side * 0.5, 6.05), (side * 0.62, 5.6), (side * 0.46, 5.5), (side * 0.05, 4.4)]
        obj = mk.extrude_shape("Lapel", lapel if side > 0 else lapel[::-1], 0.07, loc=(0, -0.5, 0), rot=(90, 0, 0), mat=cloth)
        parts.append(obj)
    for z in (4.15, 3.55, 2.95):
        for x in (-0.2, 0.2):
            parts.append(mk.cylinder("Button", 0.075, 0.05, (x, -0.63, z), rot=(90, 0, 0), mat=horn, verts=16, bevel=0.012))
    return parts, []


@prop("HallHat", pivot="bottom", material="SmoothPlastic", collide=False, texture=512, set="Meeting", exact=True)
def hall_hat():
    """A grey felt hat, its crown pinched, a black band."""
    felt = mk.noisy("Hh_Felt", srgb(52, 54, 60), srgb(74, 76, 84), scale=26, roughness=0.95)
    band = mk.flat("Hh_Band", srgb(16, 16, 20), 0.5)
    n, prof = 48, [(0.0, 0.02), (0.62, 0.0), (0.98, 0.05), (1.06, 0.12), (1.0, 0.13), (0.72, 0.07), (0.6, 0.1), (0.57, 0.3), (0.54, 0.62), (0.47, 0.8), (0.3, 0.86), (0.0, 0.8)]
    bm = bmesh.new()
    rows = []
    for r, z in prof:
        ring = []
        for i in range(n):
            a = math.tau * i / n
            x, y = r * math.sin(a), -r * math.cos(a)
            up = z
            if r > 0.7:  # (the brim: down in front, up at the back)
                up += 0.1 * math.cos(2 * a) * (r - 0.6) - 0.05 * math.cos(a)
            if z > 0.5:  # (the crown: pinched at the front, a dent along it)
                x *= 1 - 0.24 * max(0.0, math.cos(a)) * (z - 0.4)
                up -= 0.16 * math.exp(-(x / 0.13) ** 2) * (1 if r < 0.5 else 0.3)
            ring.append(bm.verts.new((x * 0.93, y * 1.08, up)))
        rows.append(ring)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    crown = mk._obj_from_bm("Felt", bm, felt)
    mk.smooth(crown)
    ribbon = mk.lathe("Band", [(0.6, 0.0), (0.612, 0.02), (0.6, 0.24), (0.585, 0.25), (0.56, 0.02)], (0, 0, 0.1), band, 48, caps=False)
    ribbon.scale = (0.93, 1.08, 1.0)
    bow = mk.box("Bow", (0.05, 0.26, 0.2), (0.57, 0, 0.23), mat=band, bevel=0.02)
    return [crown, ribbon, bow], []


@prop("HallLever", pivot="centre", material="SmoothPlastic", collide=False, texture=128, set="Meeting", exact=True)
def hall_lever():
    """A light switch's lever: a black ball on a brass stalk (its other half, hidden in the wall, keeps the pin at the middle)."""
    brass = pk.metal("Hl_Brass", (134, 98, 42), (214, 176, 98), rough=0.26, metallic=0.95, scale=24)
    ivory = pk.plastic("Hl_Knob", (224, 214, 192), 0.3)
    return [mk.cylinder("Stalk", 0.05, 0.4, (0, -0.2, 0), rot=(90, 0, 0), mat=brass, verts=16),
            mk.sphere("Knob", 0.13, (0, -0.42, 0), mat=ivory, segments=20, rings=14),
            mk.sphere("Back", 0.13, (0, 0.42, 0), mat=brass, segments=10, rings=8)], []


@prop("HallTorch", pivot="centre", material="SmoothPlastic", collide=False, texture=256, set="Meeting", exact=True)
def hall_torch():
    """An old torch in black enamel, ribbed, its head brass, its glass wide."""
    chrome = pk.plastic("Ht_Enamel", (34, 38, 46), 0.35)
    black = pk.metal("Ht_Brass", (96, 74, 34), (150, 118, 58), rough=0.35, metallic=1.0, scale=30)
    glass = mk.flat("Ht_Glass", srgb(96, 98, 98), 0.15)
    red = pk.plastic("Ht_Red", (190, 24, 28), 0.35)
    body = mk.lathe("Body", [(0.0, 0.0), (0.15, 0.0), (0.17, 0.04), (0.17, 0.16), (0.155, 0.18)] + [(0.155 + 0.008 * (k % 2), 0.2 + 0.03 * k) for k in range(26)]
                    + [(0.16, 1.0), (0.2, 1.08), (0.29, 1.26), (0.3, 1.42), (0.27, 1.44), (0.0, 1.4)], (0, 0.72, 0), chrome, 32)
    body.rotation_euler = (math.radians(90), 0, 0)
    lens = mk.cylinder("Lens", 0.262, 0.03, (0, -0.715, 0), rot=(90, 0, 0), mat=glass, verts=32)
    ring = mk.torus("Ring", 0.275, 0.03, (0, -0.71, 0), (90, 0, 0), black, 32, 8)
    return [body, lens, ring, mk.box("Slide", (0.09, 0.24, 0.06), (0, -0.12, 0.175), mat=black, bevel=0.015),
            mk.cylinder("Button", 0.035, 0.05, (0, -0.16, 0.21), mat=red, verts=14)], []
