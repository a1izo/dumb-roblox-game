"""The hands of the clock tower and the victim's watch (the death "Their time ran out": cinema/shots/death_clock.py, the tower:
maps/venues/sets/tower.py), in the set "Meeting" with the other props of rooms nobody walks in.

The hands stand upright, pointing up (+Z), their arbor at the origin, the same front and back; the shot turns them.

- TowerHourHand, TowerMinuteHand: black iron, a leaf and a scroll.
- TowerSecondHand: red lacquer; near its end a ring a person can hang from (RING_AT out from the arbor).
- TowerWatch: built round an R6 left arm (1 x 1 x 2, its middle at the origin), its face on the arm's front.
- TowerWatchNeedle: its red second hand, the arbor at the origin."""

import math

import bmesh

import modelkit as mk
import propkit as pk
from common import srgb
from props import prop

RING_AT, RING_R, RING_TUBE = 11.6, 0.86, 0.17
WATCH_Z = -0.62


def _iron():
    return pk.metal("Ck_Iron", (16, 16, 20), (44, 44, 52), rough=0.4, metallic=0.85, scale=20)


def _brass():
    return pk.metal("Ck_Brass", (134, 98, 42), (214, 176, 98), rough=0.26, metallic=0.95, scale=24)


def _plate(name, points, thick, mat, ridge=0.0):
    """A flat shape standing in x and z, the same front and back; ridge: how far its middle line stands out (a hand's facets)."""
    if not ridge:
        obj = mk.extrude_shape(name, points, thick, rot=(90, 0, 0), mat=mat)
        mk.add_bevel(obj, thick * 0.18, 2)
        return obj
    bm = bmesh.new()  # (points: the right side from bottom to top; mirrored, a ridge up x = 0)
    rows = [[bm.verts.new((sx * x, y, z)) for sx, y in ((1, -thick / 2), (0, -thick / 2 - ridge), (-1, -thick / 2), (-1, thick / 2), (0, thick / 2 + ridge), (1, thick / 2))]
            for x, z in points]
    for a, b in zip(rows, rows[1:]):
        for i in range(6):
            bm.faces.new((a[i], a[(i + 1) % 6], b[(i + 1) % 6], b[i]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mk._obj_from_bm(name, bm, mat)


def _leaf(z0, z1, half0, half, at=0.34, n=18):
    """The right side of a leaf from z0 (half0 wide each side) through its widest (half, a share `at` up) to its point at z1."""
    pts = []
    for k in range(n + 1):
        u = k / n
        w = half0 + (half - half0) * math.sin(math.pi / 2 * u / at) ** 1.5 if u < at else half * (0.5 + 0.5 * math.cos(math.pi * ((u - at) / (1 - at)) ** 0.8))
        pts.append((max(0.02, w), z0 + (z1 - z0) * u))
    return pts


def _boss(r, thick, brass, iron):
    return [mk.cylinder("Boss", r, thick, (0, 0, 0), rot=(90, 0, 0), mat=iron, verts=48, bevel=0.05),
            mk.torus("BossRim", r * 0.82, 0.09, (0, -thick / 2, 0), rot=(90, 0, 0), mat=brass, major_segments=48, minor_segments=8),
            mk.cylinder("Cap", r * 0.45, thick + 0.24, (0, 0, 0), rot=(90, 0, 0), mat=brass, verts=32, bevel=0.06)]


def _scroll(x, z, r, side, mat, thick):
    """A curl of iron beside a hand: one turn and a half, thinning."""
    pts = []
    for k in range(27):
        u = k / 26
        a = math.radians(-90 + 520 * u)
        rr = r * (1 - 0.78 * u)
        pts.append((x + side * (r + math.cos(a) * rr), 0.0, z + math.sin(a) * rr + r))
    return pk.sweep("Scroll", pts, thick, mat, sides=8)


@prop("TowerHourHand", pivot="centre", material="Metal", collide=False, texture=256, set="Meeting", exact=True)
def tower_hour_hand():
    """The hour hand: 8.6 long, a broad pierced leaf between two scrolls."""
    iron, brass = _iron(), _brass()
    parts = _boss(1.25, 0.3, brass, iron)
    parts.append(_plate("Shaft", [(0.42, -2.6), (0.46, 0.0), (0.3, 3.6), (0.3, 5.0)], 0.2, iron, 0.1))
    parts.append(_plate("Leaf", _leaf(4.8, 8.7, 0.28, 1.15), 0.18, iron, 0.12))
    for s in (-1, 1):
        parts.append(_scroll(s * 0.12, 3.3, 0.62, s, iron, 0.1))
    parts.append(mk.cylinder("Weight", 0.72, 0.3, (0, 0, -2.9), rot=(90, 0, 0), mat=iron, verts=32, bevel=0.05))
    return parts, []


@prop("TowerMinuteHand", pivot="centre", material="Metal", collide=False, texture=256, set="Meeting", exact=True)
def tower_minute_hand():
    """The minute hand: 12.2 long, slender, a leaf far out."""
    iron, brass = _iron(), _brass()
    parts = _boss(1.0, 0.3, brass, iron)
    parts.append(_plate("Shaft", [(0.34, -3.4), (0.38, 0.0), (0.2, 7.4), (0.2, 8.6)], 0.2, iron, 0.09))
    parts.append(_plate("Leaf", _leaf(8.3, 12.3, 0.18, 0.72, 0.28), 0.18, iron, 0.1))
    for s in (-1, 1):
        parts.append(_scroll(s * 0.05, 7.2, 0.45, s, iron, 0.08))
    parts.append(mk.cylinder("Weight", 0.6, 0.3, (0, 0, -3.6), rot=(90, 0, 0), mat=iron, verts=32, bevel=0.05))
    return parts, []


@prop("TowerSecondHand", pivot="centre", material="Metal", collide=False, texture=512, set="Meeting", exact=True)
def tower_second_hand():
    """The great red second hand: a tapering beam, the ring near its end, an arrow past it, a crescent for a weight at its tail."""
    red = mk.noisy("Ck_Red", srgb(150, 10, 18), srgb(206, 24, 34), scale=9, roughness=0.3)
    dark = mk.noisy("Ck_RedDark", srgb(84, 6, 12), srgb(120, 12, 20), scale=9, roughness=0.42)
    brass = _brass()
    parts = [mk.cylinder("Boss", 0.95, 0.42, (0, 0, 0), rot=(90, 0, 0), mat=red, verts=48, bevel=0.06),
             mk.torus("BossRim", 0.78, 0.07, (0, -0.21, 0), rot=(90, 0, 0), mat=brass, major_segments=48, minor_segments=8),
             mk.torus("BossRimB", 0.78, 0.07, (0, 0.21, 0), rot=(90, 0, 0), mat=brass, major_segments=48, minor_segments=8),
             mk.cylinder("Cap", 0.42, 0.72, (0, 0, 0), rot=(90, 0, 0), mat=brass, verts=32, bevel=0.06)]
    r0 = RING_AT - RING_R - RING_TUBE + 0.06
    parts.append(_plate("Beam", [(0.2, -5.7), (0.34, 0.0), (0.24, 6.0), (0.17, r0)], 0.24, red, 0.1))
    parts.append(mk.torus("Ring", RING_R, RING_TUBE, (0, 0, RING_AT), rot=(90, 0, 0), mat=red, major_segments=72, minor_segments=16))
    for z in (r0 - 0.05, RING_AT + RING_R + RING_TUBE + 0.02):  # (collars where the ring meets the beam and the arrow)
        parts.append(pk.rounded(f"Collar{z}", (0.52, 0.52, 0.24), (0, 0, z), brass, r=0.07))
    top = RING_AT + RING_R + RING_TUBE
    parts.append(_plate("Arrow", [(0.14, top + 0.05), (0.14, top + 0.24), (0.42, top + 0.2), (0.02, top + 1.15)], 0.16, red, 0.08))
    # the crescent
    pts = [(math.cos(math.radians(a)) * 1.25, -4.9 + math.sin(math.radians(a)) * 1.25) for a in range(-216, 37, 9)]
    pts += [(math.cos(math.radians(a)) * 0.92, -4.62 + math.sin(math.radians(a)) * 0.92) for a in range(30, -211, -10)]
    parts.append(_plate("Moon", pts, 0.34, dark))
    return parts, []


def _on_dial(a, r):
    """A place on the watch's dial. Twelve is on the arm's side (+X), three toward the hand, as a watch is worn."""
    a = math.radians(a + 90)
    return math.sin(a) * r, WATCH_Z + math.cos(a) * r


@prop("TowerWatch", pivot="centre", material="Metal", collide=False, texture=1024, set="Meeting", exact=True)
def tower_watch():
    """The victim's watch, seen very close: a steel case with a turned bezel, a cream dial, the seconds round its edge, the fortieth
    red as the tower's; hour and minute hands near midnight; a stitched strap."""
    steel = pk.metal("Tw_Steel", (124, 128, 134), (206, 210, 216), rough=0.2, metallic=0.95, scale=40)
    leather = mk.noisy("Tw_Strap", srgb(40, 24, 16), srgb(78, 48, 30), scale=50, roughness=0.7, kind="leather")
    thread = pk.plastic("Tw_Thread", (206, 176, 128), 0.8)
    dial = pk.plastic("Tw_Dial", (240, 232, 210), 0.5)
    ink = pk.plastic("Tw_Ink", (22, 22, 26), 0.5)
    red = pk.plastic("Tw_Red", (184, 12, 24), 0.5)
    z = WATCH_Z
    parts = [pk.rounded("StrapF", (1.1, 0.07, 0.34), (0, -0.53, z), leather, r=0.02), pk.rounded("StrapB", (1.1, 0.07, 0.34), (0, 0.53, z), leather, r=0.02),
             pk.rounded("StrapI", (0.07, 1.1, 0.34), (-0.53, 0, z), leather, r=0.02), pk.rounded("StrapO", (0.07, 1.1, 0.34), (0.53, 0, z), leather, r=0.02),
             pk.rounded("Buckle", (0.34, 0.04, 0.44), (0.05, 0.575, z), steel, r=0.015)]
    for dz in (-0.13, 0.13):
        for k in range(10):
            x = -0.52 + k * 0.115
            parts.append(mk.box("Stitch", (0.06, 0.012, 0.014), (x, -0.568, z + dz), mat=thread))
            for side in (-1, 1):
                parts.append(mk.box("Stitch", (0.012, 0.06, 0.014), (side * 0.568, x, z + dz), mat=thread))
    case = mk.lathe("Case", [(0.0, 0.0), (0.4, 0.0), (0.47, 0.03), (0.48, 0.1), (0.45, 0.15), (0.42, 0.185), (0.395, 0.185), (0.385, 0.15), (0.0, 0.15)], mat=steel, segments=72)
    case.rotation_euler = (math.radians(90), 0, 0)
    case.location = (0, -0.55, z)
    parts.append(mk.smooth(case))
    parts.append(mk.cylinder("Dial", 0.386, 0.02, (0, -0.695, z), rot=(90, 0, 0), mat=dial, verts=72))
    y = -0.7075
    for sx in (-1, 1):  # the lugs
        for dz in (-0.17, 0.17):
            parts.append(pk.rounded("Lug", (0.16, 0.1, 0.09), (sx * 0.46, -0.59, z + dz), steel, r=0.02))
    parts.append(mk.cylinder("Crown", 0.055, 0.1, (0, -0.62, z - 0.51), mat=steel, verts=16, bevel=0.01))
    for k in range(60):
        five = k % 5 == 0
        px, pz = _on_dial(6 * k, 0.348 if five else 0.36)
        parts.append(mk.box("Mark", (0.016 if five else 0.006, 0.006, 0.046 if five else 0.022), (px, y, pz), rot=(0, 6 * k + 90, 0), mat=red if k == 40 else ink))
    for k in range(12):
        n = 5 * k or 60
        px, pz = _on_dial(6 * n, 0.27)
        parts.append(pk.text("No", str(n), 0.086 if n == 40 else 0.074, (px, y, pz), red if n == 40 else ink, rot=(90, 90, 0), depth=0.001))
    for length, w, a in ((0.15, 0.03, -2.0), (0.235, 0.02, -19.0)):
        px, pz = _on_dial(a, length / 2 - 0.02)
        parts.append(mk.box("Hand", (w, 0.008, length), (px, y - 0.008, pz), rot=(0, a + 90, 0), mat=ink))
    return parts, []


@prop("TowerWatchNeedle", pivot="centre", material="SmoothPlastic", collide=False, texture=64, set="Meeting", exact=True)
def tower_watch_needle():
    """The watch's second hand, red: up from its arbor, a little tail and a ring like the tower's."""
    red = pk.plastic("Tn_Red", (196, 14, 26), 0.4)
    return [mk.box("Needle", (0.011, 0.007, 0.33), (0, 0, 0.135), mat=red), mk.box("Tail", (0.02, 0.007, 0.08), (0, 0, -0.07), mat=red),
            mk.torus("Ring", 0.026, 0.005, (0, 0, 0.245), rot=(90, 0, 0), mat=red, major_segments=24, minor_segments=6),
            mk.cylinder("Pin", 0.022, 0.014, (0, 0, 0), rot=(90, 0, 0), mat=red, verts=16)], []
