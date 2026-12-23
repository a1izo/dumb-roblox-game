"""Blackwall gateway (a shop death, the style reason_blackwall: src/client/Presentation/SceneDeaths/Blackwall.luau). Plan 05
(docs/handoff/plans-2026-11-30), the owner's answer of 2026-12-22: "Redo". Reference: art/refs/cinema/DeathGate.toml (the sheet
of 2026-11-08 is art/refs/deaths/blackwall.md).

What it is about: somebody looks for their car in an underground car park, and presses the key. Something else answers.

A 0.0-2.3     Low: they walk up the aisle, the key swinging. Far behind, somebody steps out from a pillar.
B 2.3-3.9     Over the shoulder: click, and the car's lamps blink. Then they blink by themselves, red, and stay red.
C 3.9-5.6     Through the hacker's eye: the hand comes up; the upload runs over their head. They knock the key on their palm.
D 5.6-7.1     The face. Behind it the tubes go out, one row after another. They turn round. Somebody red stands there.
E 7.1-8.7     From the side: one runs into them and does not come out. Another, from behind.
F 8.7-9.9     Nose to nose with the last one: it holds its head the way they do. It steps in.
G 9.9-11.2    From the floor: the light goes up through them.
H 11.2-14.6   The key lies on the floor, and they lie behind it. The car says hello. Name and cause.

The set (maps/venues/scenes/blackwall.py): their car is the blue one in the bay at (18, 34), its tail to the aisle at x 13."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import footwork, framing
from cinema.acting import alive, body_reach, local_of, walking
from cinema.shot import Shot
from maps.venues.scenes.plan import BLACKWALL
from motion import Motion

LENGTH = 14.6
B, C, D, E, F, G, H = 2.3, 3.9, 5.6, 7.1, 8.7, 9.9, 11.2
PRESS, RED = 2.95, 3.5
OUT = (5.98, 6.24, 6.5)  # the rows of tubes, the farthest first
TURN = 6.55
IN = (7.66, 8.26, 9.72)  # when each of the three is inside them
DROP = 9.98  # the hand opens
LAND = 11.5
HELLO = 12.05
OX, OZ = BLACKWALL
V = (3.4, 27.4)  # where they stand
TO = (0.83, 0.557)  # the way to the car
YAW = -123.9  # facing the car
KEY = dict(offset=(0.0, -1.02, -0.6), rot=(0, 0, 180), scale=1.15)


def w(x, y, z):
    return (OX + x, y, OZ + z)


def off(along, side=0.0, at=V):
    """A point `along` studs from where they stand toward the car, `side` studs to the right of that line."""
    return at[0] + TO[0] * along - TO[1] * side, at[1] + TO[1] * along + TO[0] * side


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def curve(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0])
            how = b[2] if len(b) > 2 else "smooth"
            u = u ** 2.2 if how == "in" else 1 - (1 - u) ** 2.4 if how == "out" else u if how == "linear" else ease(u)
            return a[1] + (b[1] - a[1]) * u
    return keys[-1][1]


def path(t):
    """(x, z, yaw) of their feet's middle."""
    if t < B:
        return 2.2, 13.4 + 4.6 * t, 180.0
    yaw = curve([(TURN, YAW), (TURN + 0.5, YAW + 180.0)], t)
    # every one of them that goes in moves them: toward the car, away from it, a step back from the last one
    along = curve([(IN[0], 0.0), (IN[0] + 0.16, 0.75, "out"), (IN[1], 0.75), (IN[1] + 0.16, 0.15, "out"), (F + 0.1, 0.15), (F + 0.5, 0.5),
                   (IN[2], 0.5), (IN[2] + 0.1, 0.6, "out")], t)
    if t >= G:  # they hang in the light, and it turns them round
        yaw = curve([(G, YAW + 180.0), (H, YAW + 222.0)], t)
        along = 0.3
    if t >= H:
        yaw, along = YAW + 334.0, -1.7
    x, z = off(along)
    return x, z, yaw


def victim():
    m = Motion("DeathGate_victim", LENGTH, note="Blackwall gateway: they only wanted their car.")

    def stand(t, how, lean=-5.0, turn=0.0, roll=0.0, neck=(0, 0, 0), drop=0.0, right=None, left=None, r=J((8, 0, 4)), li=J((8, 0, -4))):
        """Standing; right / left: (along, side, height) from where they stand toward the car, with the forearm's way there."""
        joints = dict(root=(lean, turn, roll))
        shift = (0.0, -drop, 0.0)
        x, z, yaw = path(t)
        arms = []
        for side, goal, free in ((1, right, r), (-1, left, li)):
            if goal is None:
                arms.append(free)
                continue
            (a, s, y), (da, ds, dy) = goal
            px, pz = off(a, s)
            arms.append(body_reach(side, joints, shift, local_of((x, z), yaw, (px, y, pz)), (TO[0] * da - TO[1] * ds, dy, TO[1] * da + TO[0] * ds)))
        m.key(t, how, offset=shift, neck=neck, rShoulder=arms[0], lShoulder=arms[1], **joints)

    # A: home time. The key goes round on a finger, the head goes along with some tune
    for t, a, nod, tilt in ((0.0, 30, 2, -7), (0.55, 52, -5, 5), (1.1, 34, 3, -7), (1.65, 56, -5, 6), (B - 0.02, 40, 2, -4)):
        stand(t, "smooth", -5, 0, 0, (nod, 0, tilt), r=J((a, 0, 8)), li=J((6, 0, -5)))
    # B: the arm goes up at the car
    aim = ((2.35, 0.75, 4.05), (0.97, 0.02, 0.18))
    low = ((1.85, 0.75, 3.15), (0.9, -0.1, 0.1))
    stand(B, "smooth", -3, 4, 0, (3, 0, 0), right=low, li=J((6, 0, -5)))
    stand(PRESS - 0.2, "out", -5, 8, 0, (4, -6, 3), right=((2.2, 0.75, 4.2), aim[1]), li=J((4, 0, -6)))
    stand(PRESS, "snap", -8, 10, 0, (1, -8, 3), 0.03, right=((2.5, 0.75, 3.98), aim[1]), li=J((4, 0, -6)))
    stand(PRESS + 0.2, "smooth", -5, 8, 0, (3, -6, 3), right=aim, li=J((4, 0, -6)))
    stand(RED, "smooth", -4, 4, 0, (4, -3, 0), right=((2.0, 0.75, 3.5), aim[1]), li=J((6, 0, -5)))
    # ... it answers by itself
    stand(RED + 0.14, "out", 2, 2, 0, (9, 0, 0), right=((1.9, 0.75, 3.7), aim[1]), li=J((12, 0, -9)))
    stand(C - 0.02, "smooth", -2, 2, 0, (6, 0, -9), right=((1.95, 0.75, 3.7), aim[1]), li=J((10, 0, -8)))
    # C: click, click, click; then the key gets knocked on a palm
    stand(C, "smooth", -7, 6, 0, (0, 0, -5), right=aim, li=J((8, 0, -6)))
    for t in (4.12, 4.36, 4.6):
        stand(t - 0.08, "smooth", -6, 6, 0, (2, 0, -5), right=((2.25, 0.75, 4.2), aim[1]), li=J((8, 0, -6)))
        stand(t, "snap", -10, 9, 0, (-3, 0, -5), 0.03, right=((2.5, 0.75, 3.95), aim[1]), li=J((8, 0, -6)))
    palm = ((1.45, -0.5, 3.05), (0.72, 0.62, -0.1))
    up = ((1.35, 0.35, 3.75), (0.8, -0.35, -0.3))
    knock = ((1.45, 0.05, 3.3), (0.8, -0.4, -0.4))
    stand(4.86, "smooth", -7, 0, 0, (-13, 0, 0), right=up, left=palm)
    for t in (5.0, 5.24, 5.48):
        stand(t, "snap", -10, 0, 0, (-17, 0, 0), 0.03, right=knock, left=palm)
        stand(t + 0.12, "smooth", -8, 0, 0, (-15, 0, 0), right=up, left=palm)
    # D: looks at it close, and the light goes
    look = ((1.4, 0.4, 3.75), (0.75, -0.2, 0.62))
    stand(D + 0.06, "smooth", -8, 0, 0, (-14, 6, 4), right=look, li=J((14, 0, -6)))
    stand(OUT[0], "smooth", -8, 0, 0, (-13, 6, 5), right=look, li=J((14, 0, -6)))
    stand(OUT[0] + 0.12, "out", -3, 0, 0, (4, 0, 0), right=((1.4, 0.45, 3.5), look[1]), li=J((14, 0, -8)))
    stand(OUT[1] + 0.12, "out", -1, 6, 0, (6, 28, 0), right=((1.35, 0.5, 3.3), look[1]), li=J((14, 0, -10)))
    stand(TURN, "smooth", -1, 10, 0, (3, 38, 0), r=J((38, 0, 8)), li=J((16, 0, -12)))
    stand(TURN + 0.42, "smooth", 0, 0, 0, (5, 0, 0), 0.06, r=J((30, 0, 14)), li=J((16, 0, -14)))
    stand(E - 0.02, "smooth", 3, 0, 0, (4, 0, 0), 0.1, r=J((44, 0, 16)), li=J((18, 0, -16)))
    # E: the first goes in like a shoulder in the chest; the second lifts them from behind
    stand(E, "smooth", 2, 0, 0, (4, 0, 0), 0.08, r=J((40, 0, 14)), li=J((18, 0, -16)))
    stand(IN[0] - 0.05, "smooth", 7, 4, 0, (4, 6, 0), 0.18, r=J((92, 0, 14)), li=J((36, 0, -26)))
    stand(IN[0] + 0.07, "snap", 20, -14, 6, (-22, 10, 0), 0.24, r=J((66, 0, 40)), li=J((30, 0, -46)))
    stand(IN[0] + 0.2, "out", -14, 10, -4, (12, -26, 12), 0.2, r=J((20, 0, 24)), li=J((22, 0, -20)))
    stand(IN[0] + 0.3, "snap", -6, -12, 4, (-10, 22, -10), 0.14, r=J((40, 0, 30)), li=J((10, 0, -34)))
    stand(IN[1] - 0.05, "smooth", -10, 6, 0, (-4, -34, 4), 0.14, r=J((20, 0, 16)), li=J((24, 0, -18)))
    stand(IN[1] + 0.07, "snap", -34, 8, -4, (30, 0, 0), 0.16, r=J((-34, 0, 44)), li=J((-28, 0, -48)))
    stand(IN[1] + 0.2, "out", 6, -8, 6, (-16, 24, -14), 0.1, r=J((30, 0, 30)), li=J((20, 0, -20)))
    stand(IN[1] + 0.3, "snap", -9, 9, -3, (4, -20, 12), 0.12, r=J((12, 0, 14)), li=J((16, 0, -30)))
    stand(F - 0.02, "smooth", -8, 0, 0, (-8, 0, 4), 0.1, r=J((18, 0, 10)), li=J((18, 0, -12)))
    # F: it has their face. They tip their head: so does it
    stand(F, "smooth", -7, 0, 0, (-14, 0, 0), 0.06, r=J((14, 0, 8)), li=J((14, 0, -8)))
    stand(F + 0.22, "smooth", 1, 0, 0, (4, 0, 0), 0.02, r=J((20, 0, 10)), li=J((24, 0, -10)))
    stand(F + 0.44, "smooth", 2, 0, 0, (4, 0, 17), 0.02, r=J((22, 0, 10)), li=J((26, 0, -10)))
    stand(F + 0.72, "smooth", 2, 0, 0, (4, 0, -13), 0.02, r=J((22, 0, 10)), li=J((26, 0, -10)))
    stand(IN[2] - 0.05, "smooth", 8, 0, 0, (8, 0, -4), 0.04, r=J((34, 0, 14)), li=J((44, 0, -16)))
    stand(IN[2] + 0.07, "snap", 14, 0, 0, (20, 0, 0), 0.0, r=J((24, 0, 34)), li=J((24, 0, -36)))
    stand(G - 0.02, "smooth", 10, 0, 0, (24, 0, 0), 0.0, r=J((20, 0, 40)), li=J((20, 0, -42)))

    # G: off the floor, the arms open, the head back
    def hang(t, how, up_, lean, neck, spread, legs, twist=0.0):
        m.key(t, how, offset=(0.0, up_, 0.0), root=(lean, twist, 0), neck=neck, rShoulder=J((-10, 0, spread)), lShoulder=J((-14, 0, -spread - 6)),
              rHip=J((legs, 0, 5)), lHip=J((legs * 0.4 - 6, 0, -7)))

    hang(G, "smooth", 0.0, 12, (24, 0, 0), 46, 4)
    hang(G + 0.14, "snap", 0.55, 20, (32, 0, 0), 92, -10)
    hang(G + 0.5, "smooth", 1.0, 17, (30, 6, 4), 104, -14, 4)
    hang(G + 0.85, "smooth", 1.15, 20, (34, -4, -4), 98, -9, -4)
    hang(H - 0.02, "smooth", 0.95, 14, (22, 0, 0), 92, -8)

    # H: let go. Knees, then the face, and nothing puts a hand out
    def drop_(t, how, lean, knees, neck, r, li, along, high=0.0, roll=0.0):
        joints = dict(root=(lean, 0, roll), rHip=J((knees, 0, 4), (0, 0.12 * (knees < -30), 0.25 * (knees < -30))),
                      lHip=J((knees - 5 * (knees < -30), 0, -5), (0, 0.12 * (knees < -30), 0.25 * (knees < -30))))
        full = dict(joints, rShoulder=r, lShoulder=li)
        shift = posekit.on_floor(full, (0.0, 0.0, -along))
        m.key(t, how, offset=(0.0, float(shift[1]) + high, -along), neck=neck, rShoulder=r, lShoulder=li, rHip=joints["rHip"], lHip=joints["lHip"],
              root=joints["root"])

    hang(H, "smooth", 0.8, 6, (0, 0, 0), 60, -8)
    drop_(H + 0.2, "in", -6, -74, (-22, 0, 0), J((6, 0, 16)), J((4, 0, -18)), 0.0)
    drop_(H + 0.27, "out", -14, -72, (-28, 0, 0), J((12, 0, 12)), J((10, 0, -12)), 0.0)
    drop_(H + 0.4, "smooth", -20, -66, (-16, 0, 4), J((8, 0, 12)), J((8, 0, -12)), 0.1)
    drop_(LAND + 0.2, "in", -86, -4, (22, 22, 0), J((20, 0, 28)), J((-8, 0, -20)), 1.7)
    drop_(LAND + 0.28, "out", -83, -6, (24, 24, 0), J((22, 0, 29)), J((-6, 0, -21)), 1.74, 0.05)
    drop_(LAND + 0.36, "in", -86, -4, (12, 52, 0), J((20, 0, 30)), J((-8, 0, -22)), 1.76)
    drop_(LENGTH, "smooth", -86, -4, (12, 52, 0), J((20, 0, 30)), J((-8, 0, -22)), 1.76)

    walking(m, -0.4, B - 0.05, blend=0.2, speed=4.6, arms=0.8)
    m.plant(B, TURN - 0.02)
    m.plant(TURN + 0.02, G - 0.02)
    alive(m, 0.5, seed=7, t0=B, t1=D)
    return m


def hacker():
    """Somebody in a dark coat, far off; then the eye the third picture is seen through."""
    m = Motion("DeathGate_hacker", LENGTH, note="Blackwall gateway: whoever sent it.")

    def key(t, how, lean, neck, r, li, turn=0.0):
        m.key(t, how, root=(lean, turn, 0), neck=neck, rShoulder=r, lShoulder=li)

    rest = J((4, 0, 4))
    lrest = J((4, 0, -4))
    key(0.0, "smooth", -3, (-6, 0, 0), rest, lrest)
    def hand(x, y, z):
        return body_reach(1, dict(root=(-3, 0, 0)), (0, 0, 0), (x, y, z), (-0.35, 0.3, -0.9))

    key(C, "smooth", -3, (-2, 0, 0), hand(1.0, 3.4, -1.9), lrest)
    key(C + 0.4, "out", -3, (0, 0, 0), hand(0.62, 4.35, -2.3), lrest)
    for t in (4.5, 4.8, 5.1):  # (it is typed on the air)
        key(t, "snap", -3, (0, 0, 0), hand(0.58, 4.2, -2.4), lrest)
        key(t + 0.14, "smooth", -3, (0, 0, 0), hand(0.62, 4.37, -2.3), lrest)
    key(D, "smooth", -3, (0, 0, 0), hand(0.62, 4.4, -2.3), lrest)
    key(H, "smooth", -3, (0, 0, 0), J((30, 0, 6)), lrest)
    key(H + 0.6, "smooth", -4, (-6, 0, 0), rest, lrest)
    key(LENGTH, "smooth", -4, (-6, 0, 0), rest, lrest)
    walking(m, 0.7, 1.9, blend=0.2, speed=2.6, arms=0.6)
    walking(m, H + 0.9, LENGTH, blend=0.3, speed=3.4, arms=0.8)
    return m


def ghost(n):
    """One of the three: a runner, a runner from behind, and the one that stands and looks."""
    m = Motion(f"DeathGate_ghost{n}", LENGTH, note="Blackwall gateway: something wearing their shape.")
    if n < 3:
        t0, t1 = IN[n - 1] - 0.62, IN[n - 1]
        m.key(0.0, "smooth", root=(-2, 0, 0), neck=(-10, 0, 0), rShoulder=J((4, 0, 6)), lShoulder=J((4, 0, -6)))
        m.key(t0 - 0.02, "smooth", root=(-2, 0, 0), neck=(-10, 0, 0), rShoulder=J((4, 0, 6)), lShoulder=J((4, 0, -6)))
        step = 0.13
        k = 0
        t = t0 + 0.08
        while t < t1 + 0.1:
            s = 1 if k % 2 else -1
            m.key(round(t, 3), "smooth", root=(-26, 8 * s, 0), neck=(18, -8 * s, 0), rShoulder=J((-52 * s + 14, 0, 10)), lShoulder=J((52 * s + 14, 0, -10)),
                  rHip=J((50 * s + 24, 0, 0)), lHip=J((-50 * s + 24, 0, 0)))
            t += step
            k += 1
        return m
    late = 0.1  # (it does what they do, a moment later, the other way round, as a mirror does)
    m.key(0.0, "smooth", root=(-4, 0, 0), neck=(-14, 0, 0), rShoulder=J((8, 0, 6)), lShoulder=J((8, 0, -6)))
    m.key(F, "smooth", root=(-4, 0, 0), neck=(-14, 0, 0), rShoulder=J((8, 0, 6)), lShoulder=J((8, 0, -6)))
    m.key(F + 0.22 + late, "smooth", root=(-3, 0, 0), neck=(3, 0, 0), rShoulder=J((8, 0, 6)), lShoulder=J((8, 0, -6)))
    m.key(F + 0.44 + late, "smooth", root=(-3, 0, 0), neck=(3, 0, -17), rShoulder=J((8, 0, 6)), lShoulder=J((8, 0, -6)))
    m.key(F + 0.72 + late, "smooth", root=(-3, 0, 0), neck=(3, 0, 13), rShoulder=J((8, 0, 6)), lShoulder=J((8, 0, -6)))
    m.key(IN[2] - 0.14, "smooth", root=(-6, 0, 0), neck=(4, 0, 0), rShoulder=J((60, 0, 10)), lShoulder=J((60, 0, -10)))
    m.key(IN[2], "in", root=(-14, 0, 0), neck=(8, 0, 0), rShoulder=J((86, 0, 4)), lShoulder=J((86, 0, -4)), rHip=J((26, 0, 0)), lHip=J((-22, 0, 0)))
    return m


def key_falls(shot):
    """The key from the moment the hand opens: up a little with the jolt, down, a hop, a slide toward the lens."""
    actor = framing.actor(shot, "victim")
    joints, shift = framing._pose(actor, DROP)
    arm = posekit.fk(joints, shift)["Right Arm"]
    x, z, yaw = path(DROP)
    turn = posekit.ry(yaw)
    p0 = turn @ (arm @ np.array([*KEY["offset"], 1.0]))[:3] + np.array([x, 0.0, z])
    r0 = turn @ arm[:3, :3] @ posekit.rz(180)
    rests = np.array([*off(4.7, 0.25)])
    lies = posekit.ry(-52) @ posekit.rx(90)  # (on its back, the buttons up)
    prop = shot.prop("CarKey", show=(DROP, LENGTH), scale=KEY["scale"])
    d = r0.T @ lies
    angle = math.acos(max(-1.0, min(1.0, (np.trace(d) - 1) / 2)))
    axis = np.array([d[2, 1] - d[1, 2], d[0, 2] - d[2, 0], d[1, 0] - d[0, 1]]) / max(1e-6, 2 * math.sin(angle))
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    flat = 0.1
    fall = 0.62
    for i in range(int((LENGTH - DROP) * 30) + 1):
        s = i / 30
        t = min(LENGTH, DROP + s)
        u = min(1.0, s / fall)
        a = angle * min(1.0, u * 1.02)
        r = r0 @ (np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * (k @ k))
        go = 0.8 * u + 0.2 * (1 - (1 - min(1.0, max(0.0, (s - fall) / 0.45))) ** 2)
        y = p0[1] + 4.0 * u * (1 - u) * 0.5 + (flat - p0[1]) * u * u
        if s > fall:
            h = (s - fall) / 0.2
            y = flat + (0.22 * 4 * h * (1 - h) if h < 1 else 0.0)
            r = posekit.ry(26 * (1 - (1 - min(1.0, (s - fall) / 0.45)) ** 2)) @ r
        prop.at(round(t, 4), w(p0[0] + (rests[0] - p0[0]) * go, y, p0[2] + (rests[1] - p0[2]) * go), posekit.euler(r), "linear")
    return rests


def make():
    shot = Shot("DeathGate", "Scenes", LENGTH, note="A shop death: Blackwall gateway, a car key in an underground car park.")
    shot.room = (OX - 33, OZ - 29, OX + 33, OZ + 63, 11.8)
    m = victim()
    m.build()
    me = shot.actor("victim", m)
    me.hold("CarKey", "Right Arm", t1=DROP, **KEY)
    last = None
    for i in range(int(LENGTH * 20) + 1):
        t = round(i / 20, 4)
        p = path(t)
        if last is None or p != last or any(abs(t - c) < 0.06 for c in (B, G, H)):
            me.mark(t, w(p[0], 0, p[1]), p[2], "linear")
        last = p
    for cut in (B, G, H):
        for t in (cut - 0.002, cut):
            p = path(t)
            me.mark(t, w(p[0], 0, p[1]), p[2], "linear")

    h = hacker()
    h.build()
    who = shot.actor("hacker", h, extra=True)
    who.mark(0.0, w(-7.9, 0, 8.9), 180.0, "linear").mark(0.7, w(-7.9, 0, 8.9), 262.0, "smooth")
    who.mark(1.9, w(-5.0, 0, 9.3), 262.0, "linear").mark(B - 0.002, w(-5.0, 0, 9.3), 210.0)
    eye = (-4.4, 15.0)
    at_them = math.degrees(math.atan2(-(V[0] - eye[0]), -(V[1] - eye[1])))
    who.mark(B, w(eye[0], 0, eye[1]), at_them, "linear").mark(D - 0.002, w(eye[0], 0, eye[1]), at_them, "linear")
    who.mark(D, w(-28, 0, -24), at_them, "linear").mark(H - 0.002, w(-28, 0, -24), at_them, "linear")  # (out of every picture)
    who.mark(H, w(eye[0], 0, eye[1]), at_them, "linear").mark(H + 0.3, w(eye[0], 0, eye[1]), at_them, "linear")
    who.mark(H + 0.9, w(eye[0], 0, eye[1]), at_them + 165)
    who.mark(LENGTH, w(eye[0] - 0.6, 0, eye[1] - 3.4 * (LENGTH - H - 0.9)), at_them + 165, "linear")
    for n in (1, 2, 3):
        g = ghost(n)
        g.build()
        away = {1: -9.6, 2: 9.0, 3: -2.35}[n]
        show = {1: (OUT[2] + 0.06, IN[0]), 2: (IN[1] - 0.62, IN[1]), 3: (F, IN[2])}[n]
        a = shot.actor(f"ghost{n}", g, extra=True, show=show)
        aside = -3.4 if n == 1 else 0.0  # (the first one is seen past their shoulder)
        yaw = (YAW if away < 0 else YAW + 180) + (-math.degrees(math.atan2(-aside, -away)) if aside else 0.0)
        start = off(away, aside)
        a.mark(0.0, w(start[0], 0, start[1]), yaw, "linear")
        go = IN[n - 1] - (0.6 if n < 3 else 0.14)
        a.mark(go, w(start[0], 0, start[1]), yaw, "linear")
        px, pz, _ = path(IN[n - 1])
        a.mark(IN[n - 1], w(px, 0, pz), yaw, "in" if n < 3 else "smooth")
    footwork.apply(shot, skip=("ghost1", "ghost2", "ghost3"))
    rests = key_falls(shot)

    def p(along, side, y):
        x, z = off(along, side)
        return w(x, y, z)

    framing.dolly(shot, 0.0, B, w(4.9, 1.7, 31.4), w(4.6, 2.1, 30.4), w(1.6, 3.7, 14), w(2.0, 3.9, 22), fov0=40, fov1=42, shake=0.5, seed=1, cut=False)
    framing.dolly(shot, B, C, p(-4.3, 3.2, 5.3), p(-3.8, 3.0, 5.2), p(5.0, 0.9, 3.2), p(8.0, 0.8, 2.7), fov0=44, fov1=39, shake=0.5, seed=2)
    framing.dolly(shot, C, D, w(eye[0] + 0.36, 4.75, eye[1] + 0.48), w(eye[0] + 0.4, 4.72, eye[1] + 0.54), w(V[0] - 1.3, 5.2, V[1] + 0.8), w(V[0] - 1.0, 5.3, V[1] + 0.6), fov0=44,
                  fov1=38, shake=0.8, seed=3)
    framing.dolly(shot, D, E, p(5.4, -0.9, 4.3), p(4.7, -0.95, 4.25), p(0.3, 0.25, 4.0), p(-0.4, 0.1, 4.0), fov0=40, fov1=42, shake=0.5, seed=4)
    framing.dolly(shot, E, F, p(-3.4, 8.7, 3.0), p(-2.4, 7.7, 3.1), p(-0.8, 0, 3.4), p(0.2, 0, 3.5), fov0=46, fov1=42, shake=1.2, seed=5)
    framing.dolly(shot, F, G, p(-3.0, 4.6, 4.7), p(-2.7, 3.9, 4.6), p(-0.6, 0, 4.35), p(-0.45, 0, 4.4), fov0=34, fov1=32, shake=0.3, seed=6)
    framing.dolly(shot, G, H, p(-7.4, -2.2, 0.8), p(-8.0, -2.4, 0.7), p(0, 0, 4.3), p(0, 0, 4.9), fov0=52, fov1=56, shake=1.4, seed=7)
    k = (rests[0], rests[1])
    lens = lambda a, s, y: w(k[0] + TO[0] * a - TO[1] * s, y, k[1] + TO[1] * a + TO[0] * s)  # noqa: E731
    framing.dolly(shot, H, LENGTH, lens(3.4, 0.45, 1.5), lens(3.0, 0.4, 1.4), lens(-1.0, -1.2, 0.3), lens(-1.0, -1.15, 0.3), fov0=48, fov1=44,
                  shake=0.3, seed=8)

    shot.grade = (0.12, -0.04, -0.02, (238, 244, 248))
    cold, red = (214, 232, 240), (255, 44, 40)
    # the tubes on them (the set's own lamps are the room); after the rows go out only the red of their own car is left
    shot.light("spot", w(1.0, 10.6, 24.0), w(2.2, 3.0, 20.0), color=cold, brightness=2.4, range=20, angle=70, show=(0.0, B))
    shot.light("spot", p(1.4, -2.4, 10.4), p(0.2, 0, 3.4), color=cold, brightness=2.0, range=16, angle=66, show=(B, OUT[2]))
    shot.light("point", p(3.4, -1.6, 4.6), color=cold, brightness=0.35, range=8, shadows=False, show=(D, OUT[2]))
    shot.light("point", w(eye[0] + 1.0, 5.6, eye[1] + 1.2), color=(110, 230, 215), brightness=1.6, range=5, shadows=False, show=(C, D))  # (the scan, on the hand)
    for side in (-1.55, 1.55):  # the car's tail lamps
        lamp = (13.6 - 0.9, 34.0 + side)
        for t0, t1 in ((PRESS + 0.08, PRESS + 0.22), (PRESS + 0.34, PRESS + 0.5), (HELLO, HELLO + 0.16), (HELLO + 0.3, HELLO + 0.5)):
            shot.light("point", w(lamp[0], 2.0, lamp[1]), color=(255, 150, 40), brightness=3.2, range=15, shadows=False, show=(t0, t1))
        shot.light("point", w(lamp[0], 2.0, lamp[1]), color=red, brightness=3.0, range=14, shadows=False, show=(RED, D))
        shot.light("point", w(lamp[0], 2.0, lamp[1]), color=red, brightness=1.6, range=12, shadows=False, show=(D, OUT[2]))
        shot.light("point", w(lamp[0], 2.0, lamp[1]), color=red, brightness=1.3, range=13, shadows=False, show=(OUT[2], H))
    shot.light("point", p(3.0, -0.6, 3.6), color=red, brightness=0.4, range=9, shadows=False, show=(RED, F))
    # (what light is left of the street comes down the ramp: cold, on the faces, so the red ones stay red and they do not)
    street = (176, 212, 236)
    shot.light("spot", p(-5.5, 6.5, 8.6), p(0, 0, 3.6), color=street, brightness=5.5, range=26, angle=58, shadows=False, show=(OUT[2], G))
    shot.light("point", p(-1.3, 2.2, 4.9), color=street, brightness=4.0, range=8, shadows=False, show=(F, G))
    shot.light("spot", p(-9.0, 4.0, 7.0), p(0, 0, 4.0), color=street, brightness=7.0, range=26, angle=50, shadows=False, show=(G, H))
    shot.light("point", p(1.8, 0.4, 0.8), color=red, brightness=2.4, range=16, shadows=False, show=(G, H))
    shot.light("spot", p(3.6, 3.6, 8.5), p(1.6, 0, 0.4), color=street, brightness=5.0, range=24, angle=64, show=(H, LENGTH))
    shot.light("point", lens(0.8, -1.4, 2.2), color=street, brightness=1.0, range=6, shadows=False, show=(H, LENGTH))

    shot.event(G + 0.05, "fx", name="shake", strength=1.0, dur=0.8)
    shot.event(LENGTH - 2.4, "card", key="death", dur=2.4)
    return shot


shot = make()
