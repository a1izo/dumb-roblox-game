"""Struck by Lightning (a shop death, the style reason_lightning: src/client/Presentation/SceneDeaths/Lightning.luau). Plan 06
(docs/handoff/plans-2026-11-30), the owner's answer of 2026-12-22: "Fix, keep the idea". Reference:
art/refs/cinema/DeathLightning.toml; the staging: art/refs/deaths/lightning.md. The nod is the bishop's round in Caddyshack.

What it is about: the putt of their life stops on the lip, they shake the club at a clear sky, and it answers.

A 0.0-2.4     The last green. The storm has just gone by; somebody bent over the ball, the flag between us.
B 2.4-4.5     The face; then the club and the ball, and the putt.
C 4.5-7.1     Along the grass behind it; from the hole: it curls in, creeps, and stops on the lip.
D 7.1-8.9     They come up behind it and look at it. A hand to the head. Then up.
E 8.9-10.25   The club shaken at the sky: nothing up there but blue.
F 10.25-10.95 From far off: the whole sky, one figure with a club up, and the bolt.
G 10.95-14.2  Down on the grass, in one take: they stand there black and smoking, club still up; over backward like a board;
              the green jumps, and the ball drops.
H 14.2-16.4   From above, and the name.

The hill (maps/venues/sets/golf.py): the hole is the origin; the sun is low in the north (-z), the storm leaves to the south."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, body_reach, walking
from cinema.shot import Shot
from maps.venues.sets.plan import GOLF
from motion import Motion

LENGTH = 16.4
B, INSERT, C, LIP, D, E, F, G, H = 2.4, 3.5, 4.5, 6.0, 7.1, 8.9, 10.25, 10.95, 14.2
TAP, STOPPED = 4.15, 6.7
JUMP = 5.2  # (nobody sees them: the lens runs with the ball)
STRUCK = 10.4
COUGH = 11.45
TIP, DOWN = 12.2, 12.9  # the board starts to go; it lands
DROP = 13.2
NAMED = 14.3
OX, OZ = GOLF
R = 0.17  # the ball
START = (0.0, 9.0)
REST = (0.02, 0.485)  # on the lip
REACH = 2.35  # the ball from their feet
V = (START[0] - REACH, START[1])  # they face +x, the hole on their left
W0, S = (-1.5, 9.4), (-0.55, 4.5)  # where they come after it from; where they stop, facing the hole
# the putter (props_golf.py, in the game's axes, from under its shaft): its middle, the foot of its blade, its length
MIDDLE, HEAD, SHAFT = np.array([-0.052, 1.292, 0.135]), np.array([0.0, -0.046, 0.094]), 2.75


def w(x, y, z):
    return (OX + x, y, OZ + z)


def unit(v):
    v = np.array(v, float)
    return v / np.linalg.norm(v)


def about_b(deg):
    a = math.radians(deg)
    return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])


# the club, in their own frame (right, up, back)


def club_at(q):
    """The club with its head q studs back from the ball: (the point under its shaft, its turn)."""
    tilt = about_b(9.0 * q)
    up = tilt @ unit((0.0, math.cos(math.radians(24)), math.sin(math.radians(24))))
    face = tilt @ np.array([-1.0, 0.0, 0.0])
    turn = np.column_stack([face, up, np.cross(face, up)])
    foot = np.array([R + 0.085 + q, 0.03 + 0.05 * q * q, -REACH])
    return foot - turn @ HEAD, turn


LEAN = -27.0


def stance(lean=LEAN, twist=0.0, open_=9.0):
    return dict(root=(lean, twist, 0), rHip=J((-lean + 2, 0, open_), (0, 0, 0)), lHip=J((-lean - 2, 0, -open_), (0, 0, 0)))


ADDRESS = (-26, 10, 0)


def swing(q, twist=0.0):
    joints = stance(twist=twist)
    shift = tuple(float(v) for v in posekit.on_floor(joints, (0.0, 0.0, 0.0)))
    foot, turn = club_at(q)
    up = turn[:, 1]
    r = body_reach(1, joints, shift, foot + up * 1.95, about_b(9.0 * q) @ unit((-0.5, -0.8, -0.42)))
    li = body_reach(-1, joints, shift, foot + up * 2.42 + np.array([-0.12, 0, 0]), about_b(9.0 * q) @ unit((0.5, -0.8, -0.42)))
    return joints, shift, r, li


def grip():
    """The club in the right fist, solved on the address: (offset, rot) for hold(), and the shaft's way in the arm's frame."""
    joints, shift, r, li = swing(0.0)
    arm = posekit.fk(dict(joints, rShoulder=r, lShoulder=li), shift)["Right Arm"]
    foot, turn = club_at(0.0)
    middle = foot + turn @ MIDDLE
    offset = arm[:3, :3].T @ (middle - arm[:3, 3])
    local = arm[:3, :3].T @ turn
    return tuple(round(float(v), 4) for v in offset), tuple(round(v, 3) for v in posekit.euler(local)), local


OFFSET, ROT, LOCAL = grip()


def club_up(joints, shift, fist, way):
    """The right arm with its fist at `fist` and the club standing out of it along `way`."""
    way = unit(way)
    ask = way.copy()
    out = None
    for _ in range(14):
        out = body_reach(1, joints, shift, fist, ask, max_slide=0.4)
        arm = posekit.fk(dict(joints, rShoulder=out), shift)["Right Arm"]
        got = arm[:3, :3] @ (-LOCAL[:, 1])
        ask = unit(ask + 0.7 * (way - got))
    return out


def board(angle):
    """Where the body goes when it tips over its heels, stiff: the root's shift for a lean of `angle`."""
    heel = np.array([0.0, -1.0, 0.5, 1.0])
    rest = (posekit.fk({})["Right Leg"] @ heel)[:3]
    now = (posekit.fk(dict(root=(angle, 0, 0)))["Right Leg"] @ heel)[:3]
    d = rest - now
    return (0.0, float(d[1]) + 0.02, float(d[2]))


def victim():
    m = Motion("DeathLightning_victim", LENGTH, note="Struck by Lightning: the putt of their life.")

    # the putt
    def putt(t, how, q, neck=ADDRESS, twist=0.0):
        joints, shift, r, li = swing(q, twist)
        m.key(t, how, offset=shift, neck=neck, rShoulder=r, lShoulder=li, **joints)

    putt(0.0, "smooth", 0.05)
    putt(0.7, "smooth", 0.05, (-10, 74, 6))  # the hole
    putt(1.35, "smooth", 0.08, (-9, 76, 6))
    putt(1.9, "smooth", 0.04, (-27, 12, 0))
    putt(B, "smooth", 0.04, (-28, 10, 0))
    putt(2.75, "out", 0.06, (-8, 72, 7))  # once more; and a breath out
    putt(3.1, "smooth", 0.06, (-8, 74, 7))
    putt(3.45, "smooth", 0.04, (-28, 10, 0))
    putt(3.62, "smooth", 0.04, (-28, 10, 0))
    putt(3.95, "sine", 0.62, (-28, 10, 0), -4)
    putt(TAP, "in", 0.0, (-28, 10, 0), 0)
    putt(4.36, "out", -0.55, (-24, 22, 2), 5)
    putt(JUMP - 0.02, "smooth", -0.5, (-10, 70, 4), 5)

    def up(t, how, root, neck, club, li, hip=4.0, lift=0.0, knee=0.0):
        joints = dict(root=root, rHip=J((-root[0] + knee, 0, hip), (0, 0, 0)), lHip=J((-root[0] - knee, 0, -hip), (0, 0, 0)))
        shift = tuple(float(v) for v in posekit.on_floor(joints, (0.0, 0.0, 0.0)))
        m.key(t, how, offset=(shift[0], shift[1] + lift, shift[2]), neck=neck, rShoulder=club_up(joints, shift, *club), lShoulder=li, **joints)

    low = ((1.45, 2.35, -1.1), (0.05, -0.35, -0.94))  # carried before them, its head off the grass
    cane = ((1.5, 2.25, -0.75), (0.02, -0.92, -0.4))
    high = ((1.35, 5.95, -0.35), (-0.05, 1.0, -0.08))
    # after it, bent low, the free hand calling it on
    up(JUMP, "smooth", (-15, 0, 0), (-8, 0, 0), low, J((38, 0, -14)))
    up(6.3, "smooth", (-19, 0, 0), (-8, 0, 0), low, J((62, 0, -10)))
    up(6.65, "smooth", (-20, 0, 0), (-10, 0, 0), low, J((40, 0, -14)))
    up(D, "smooth", (-20, 0, 0), (-12, 0, 0), low, J((58, 0, -12)))
    # it has stopped. So have they
    up(7.4, "smooth", (-15, 0, 0), (-20, 0, 0), cane, J((44, 0, -14)))
    up(7.75, "smooth", (-12, 0, 0), (-28, 4, 3), cane, J((14, 0, -10)))
    up(8.05, "smooth", (-10, 0, 0), (-28, -5, -3), cane, J((8, 0, -10)))
    up(8.35, "out", (-3, 0, 0), (-22, 0, 0), cane, J((4, 0, -16)))
    up(8.6, "smooth", (-2, 0, 0), (-18, 0, 0), cane, J((4, 0, -16)))
    up(E - 0.02, "smooth", (4, 0, 0), (24, 0, 0), ((1.6, 2.5, -1.0), (0.05, -0.6, -0.8)), J((2, 0, -18)))
    # and it is somebody's fault
    fist = J((22, 0, -24))
    t = E + 0.16
    up(t, "out", (7, -6, 0), (28, 4, 0), high, fist, hip=8)
    for k, dt in enumerate((0.27, 0.27, 0.29)):
        up(t + 0.1, "in", (-3, 6, 0), (30, -4, 0), ((1.0, 5.2, -1.45), (-0.1, 0.72, -0.69)), J((36, 0, -18)), hip=8, lift=0.0)
        t += dt
        up(t, "out", (7, -5, 0), (30, 3, 0), high, fist, hip=8, lift=0.0)
    up(10.12, "smooth", (5, -2, 0), (30, 0, 0), high, fist, hip=8)
    up(STRUCK - 0.02, "smooth", (5, -2, 0), (30, 0, 0), high, fist, hip=8)

    # struck: every joint out straight, and so it stays
    def stiff(t, how, angle, neck=(4, 0, 0), roll=0.0):
        joints = dict(root=(angle, 0, 0), rHip=J((0, 0, 5), (0, 0, 0)), lHip=J((0, 0, -5), (0, 0, 0)))
        m.key(t, how, offset=board(angle), neck=neck, rShoulder=STIFF, lShoulder=J((8, 0, -34)), **joints)

    flat = dict(root=(0, 0, 0))
    STIFF = club_up(flat, (0.0, 0.0, 0.0), (1.45, 5.95, -0.15), (-0.03, 1.0, -0.03))
    stiff(STRUCK + 0.03, "snap", 0)
    stiff(G, "linear", 0)
    stiff(COUGH - 0.12, "smooth", 0, (8, 0, 0))
    stiff(COUGH + 0.06, "snap", 0, (-13, 0, 0))
    stiff(TIP - 0.45, "smooth", 0)
    stiff(TIP - 0.2, "smooth", -3.5)
    n = 14
    for i in range(n + 1):
        u = i / n
        stiff(TIP + (DOWN - TIP) * u, "smooth" if i == 0 else "linear", -1.5 + 91.5 * u ** 2.3)
    stiff(DOWN + 0.09, "out", 85.5, (12, 0, 0))
    stiff(DOWN + 0.19, "in", 90, (2, 0, 0))
    stiff(DOWN + 0.25, "out", 88.8, (4, 0, 0))
    stiff(DOWN + 0.32, "in", 90, (2, 8, 0))
    stiff(LENGTH, "linear", 90, (2, 8, 0))

    def shaken(t, pose, off):
        """The current in them, for half a second."""
        if not STRUCK < t < G + 0.25:
            return
        k = 1.0 - max(0.0, (t - G) / 0.25)
        off[0] += 0.05 * k * math.sin(71 * t)
        off[1] += 0.1 * k * abs(math.sin(39 * t))
        for key, a in (("neck", 5.0), ("lShoulder", 7.0), ("rShoulder", 2.0)):
            pose[key][2] += a * k * math.sin(83 * t + len(key))

    walking(m, 5.75, 7.15, blend=0.3, speed=3.3, arms=False)
    m.extra(shaken)
    alive(m, 0.6, seed=4, t0=0.0, t1=3.4)
    alive(m, 0.6, seed=4, t0=D + 0.2, t1=E)
    return m


def ball_at(t):
    """(x, y, z, how far it has rolled)"""
    u = min(1.0, max(0.0, (t - TAP) / (STOPPED - TAP)))
    p = 1 - (1 - u) ** 2.1
    z = START[1] + (REST[1] - START[1]) * p
    x = START[0] + (REST[0] - START[0]) * p + 1.05 * math.sin(math.pi * p) ** 1.2 * (0.55 + 0.45 * p)
    s = (START[1] - z) * 1.03
    y = R
    if DOWN <= t < DROP:  # the green jumps under it
        v = (t - DOWN) / (DROP - DOWN)
        y += 0.075 * abs(math.sin(math.pi * v * 2)) * (1 - v)
        z += 0.018 * math.sin(math.pi * v * 3)
    if t >= DROP:
        v = min(1.0, (t - DROP) / 0.16)  # over the edge
        fall = min(1.0, max(0.0, (t - DROP - 0.1) / 0.24))
        z -= 0.235 * v * v * (3 - 2 * v)
        s += 0.25 * v
        y -= 0.05 * v * v + 0.765 * fall * fall
        after = t - DROP - 0.34
        if after > 0:
            y += 0.12 * abs(math.sin(math.pi * after / 0.16)) * max(0.0, 1 - after / 0.4)
    return x, y, z, s


def make():
    shot = Shot("DeathLightning", "Sets", LENGTH, note="A shop death: Struck by Lightning, the putt of their life.")
    shot.room = (OX - 60, OZ - 60, OX + 60, OZ + 60, 60)
    m = victim()
    m.build()
    me = shot.actor("victim", m)
    me.mark(0.0, w(V[0], 0, V[1]), -90.0, "linear").mark(JUMP - 0.0005, w(V[0], 0, V[1]), -90.0, "linear")
    me.mark(JUMP, w(W0[0], 0, W0[1]), -11.0, "linear").mark(5.75, w(W0[0], 0, W0[1]), -11.0, "linear")
    me.mark(7.15, w(S[0], 0, S[1]), -7.0, "sine").mark(LENGTH, w(S[0], 0, S[1]), -7.0, "linear")
    me.hold("GolfPutter", "Right Arm", offset=OFFSET, rot=ROT)

    shot.prop("GolfCup").at(0.0, w(0, -1.03, 0))
    pin = shot.prop("GolfPin")
    t = 0.0
    while t <= LENGTH + 0.01:  # the last of the storm's wind in it
        yaw = 78 + 9 * math.sin(1.9 * t) + 5 * math.sin(4.3 * t + 1)
        a = math.radians(yaw)  # (it turns about its pole, not its middle)
        pin.at(min(t, LENGTH), w(-1.2375 * math.cos(a), -1.0, 1.2375 * math.sin(a)), (0, yaw, 0), "sine")
        t += 0.2
    shot.prop("GolfBag").at(0.0, w(-5.6, 0, 12.2), (0, 40, 0))
    ball = shot.prop("GolfBall")

    def roll(t, how="linear"):
        x, y, z, s = ball_at(t)
        ball.at(round(t, 4), w(x, y, z), (-math.degrees(s / R), 0, 0), how)

    roll(0.0)
    t = TAP
    while t < STOPPED:
        roll(t)
        t += 1 / 50
    roll(STOPPED)
    roll(DOWN)
    t = DOWN + 1 / 50
    while t < DROP + 0.8:
        roll(t)
        t += 1 / 50
    roll(LENGTH)

    dolly = framing.dolly
    # A: from the grass beyond the hole, past the flag; the storm goes off behind them
    dolly(shot, 0.0, B, w(2.9, 0.9, -5.4), w(2.3, 0.9, -4.2), w(-1.1, 3.0, 9.0), w(-1.2, 2.9, 9.0), fov0=44, fov1=41, shake=0.4, seed=1, cut=False)
    # B: the face; the club
    dolly(shot, B, INSERT, w(1.5, 3.75, 5.3), w(1.2, 3.85, 5.6), w(-1.0, 4.15, 8.9), w(-1.0, 4.15, 8.9), fov0=42, fov1=40, shake=0.5, seed=2)
    dolly(shot, INSERT, C, w(1.5, 0.62, 7.0), w(1.35, 0.55, 7.2), w(-0.25, 0.5, 9.25), w(-0.25, 0.42, 9.1), fov0=42, fov1=40, shake=0.35, seed=3)
    # C: with the ball
    shot.subjects.append((C, LIP, None, True))
    n = 30
    for i in range(n + 1):
        t = C + (LIP - C) * i / n
        x, _, z, _ = ball_at(t)
        back = 1.7 + 0.5 * i / n
        shot.cam(t, w(0.55 * x + 0.35, 0.62, z + back), w(0.75 * x, 0.12, z - 1.6), fov=50, ease="linear", cut=i == 0)
    # from the hole: it comes, and comes less, and does not come
    dolly(shot, LIP, D, w(-1.05, 0.5, -1.9), w(-0.85, 0.42, -1.45), w(0.12, 0.62, 1.5), w(0.1, 0.42, 0.9), fov0=46, fov1=42, shake=0.35, seed=4)
    # D: over the ball at them
    dolly(shot, D, E, w(1.75, 1.25, -3.3), w(1.65, 1.15, -2.9), w(-0.2, 1.8, 3.4), w(-0.25, 2.1, 3.4), fov0=52, fov1=52, shake=0.45, seed=5)
    # E: under them, and the sky
    dolly(shot, E, F, w(-1.9, 1.2, 0.5), w(-1.8, 1.0, 0.7), w(0.0, 5.7, 4.6), w(0.1, 6.0, 4.6), fov0=62, fov1=60, shake=0.7, seed=6)
    # F: far, for all of it
    dolly(shot, F, G, w(-9.0, 1.5, -11.0), w(-9.0, 1.5, -11.0), w(-3.4, 8.8, 4.0), w(-3.4, 8.8, 4.0), fov0=60, fov1=60, shake=0.3, seed=7)
    # G: at the lip
    eye, look = w(2.7, 0.95, -2.7), w(-0.35, 2.9, 3.9)
    dolly(shot, G, TIP + 0.1, eye, eye, look, look, fov0=67, fov1=67, shake=0.3, seed=8)
    dolly(shot, TIP + 0.1, DOWN + 0.15, eye, w(2.2, 0.95, -1.6), look, w(-0.2, 0.75, 3.6), fov0=67, fov1=52, shake=0.3, seed=8, cut=False)
    dolly(shot, DOWN + 0.15, H, w(2.2, 0.95, -1.6), w(1.5, 1.15, -0.9), w(-0.2, 0.75, 3.6), w(-0.1, 0.15, 1.3), fov0=52, fov1=49, shake=0.3, seed=8, cut=False)
    # H: from above
    dolly(shot, H, LENGTH, w(3.6, 13.6, 0.0), w(3.9, 15.6, -0.6), w(-0.4, 0, 5.6), w(-0.4, 0, 5.4), fov0=50, fov1=50, shake=0.3, seed=9)

    shot.grade = (0.06, 0.0, 0.0, (255, 251, 242))
    # the sun does it all but for the faces: the sky's own light back up from the grass
    shot.light("spot", w(3.4, 1.0, 7.4), w(-1.5, 4.2, 9.0), color=(255, 236, 200), brightness=1.1, range=12, angle=60, shadows=False, show=(0.0, C))
    shot.light("spot", w(1.6, 1.0, 0.4), w(-0.5, 4.0, 4.5), color=(255, 236, 200), brightness=1.0, range=12, angle=70, shadows=False, show=(D, LENGTH))

    shot.event(NAMED, "card", key="death", dur=LENGTH - NAMED)
    return shot


shot = make()
