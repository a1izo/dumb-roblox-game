"""Their time ran out (a shop death, the style reason_clock: src/client/Presentation/SceneDeaths/Clock.luau): a scene of its own.
Plan 06 (docs/handoff/plans-2026-11-30), the owner's answer of 2026-12-22: "Fix (keep the idea)". Staging: art/refs/deaths/clock.md.
Reference: art/refs/cinema/DeathClock.toml. The nod: Harold Lloyd on the clock in "Safety Last!"; the forty is the Manual's.

What it is about: they hang on the hand of the tower clock and hold it one second short of forty, and forget the watch on their own
wrist.

A 0.0-2.3    Night, the great lit dial. Its red hand ticks, 34, 35. Somebody very small runs along the ledge under it.
B 2.3-3.15   On the ledge: they come at us, looking up at it.
C 3.15-4.4   From under: the leap out over the street, both hands on the ring: 37 takes them with it.
D 4.4-5.6    Between them and the dial, looking down: the face, the street a long way under the shoes. 38.
E 5.6-7.8    What the 40 sees: 39. The hand goes for the last one; they drag it back with everything they have. It stops.
F 7.8-10.6   Out over the street. Nothing ticks. One look. One hand off. They swing round to the town: a fist in the air.
G 10.6-12.4  They wipe their brow. Tick. A small one. The wrist comes down in front of the face.
H 12.4-13.6  The watch: 39. 40.
I 13.6-17.2  They look up from it. They run out, from the shoes up, the hand on the ring last. Let go, the great hand goes to 40.

The tower (maps/venues/sets/tower.py): its origin is the ledge under the dial, the dial faces +z."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, body_reach, soft, walking
from cinema.shot import Shot
from emotes.kit import reach
from maps.venues.sets.plan import TOWER
from maps.venues.sets.tower import HUB
from motion import Motion
from props_clock import RING_AT, RING_R

LENGTH = 17.2
B, C, D, E, F, G, H, I = 2.3, 3.15, 4.4, 5.6, 7.8, 10.6, 12.4, 13.6
OX, OZ = TOWER
FIRST = 33.4  # the second n lands at n - FIRST
LEAP, GRAB = 3.22, 3.62
DUE, DEAD = 6.6, 7.5  # when the forty should have come; when the hand gives up
FREE, FORTY = 15.75, 16.0  # the fist gone from the ring; the great hand gets there
WATCH40 = 13.15
SMALL_TICK = 11.35
ZS = 3.1  # how far the red hand stands off the dial
GY = 5.6  # the ring over the body's own floor while they hang


def w(x, y, z):
    return (OX + x, y, OZ + z)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def angle(t):
    """The great second hand, degrees clockwise from twelve."""
    def step(t0, frm, to):
        s = t - t0
        if s <= 0:
            return frm
        return frm + (to - frm) * ease(s / 0.09) + (0.8 * math.exp(-9 * s) * math.sin(46 * s) if s > 0.05 else 0.0)

    a = 6.0 * 33
    for n in range(34, 40):
        if t >= n - FIRST:
            a = step(n - FIRST, 6.0 * (n - 1), 6.0 * n)
    if DUE <= t < DEAD:  # it goes for the forty; they pull it back; it comes again, weaker
        s = t - DUE
        a = 234 + 3.4 * ease(s / 0.08) - 3.9 * ease((s - 0.22) / 0.2) + 2.6 * ease((s - 0.48) / 0.07) - 2.9 * ease((s - 0.62) / 0.16)
        a += 0.22 * math.sin(61 * s) * (1 - s / (DEAD - DUE))
    elif DEAD <= t < FREE:
        s = t - DEAD
        a = 233.2 - 0.5 * math.exp(-6 * s) * math.cos(20 * s) + 0.0
    elif t >= FREE:
        a = step(FORTY, 233.2, 240.0)
    return a


def ring(t):
    """The lowest place of the ring's bar, where they hold it."""
    a = math.radians(angle(t))
    return np.array([math.sin(a) * RING_AT, HUB + math.cos(a) * RING_AT - RING_R, ZS])


class Keys:
    """Values keyed over time, each eased in from the one before it."""

    EASE = {"smooth": ease, "linear": lambda u: u, "out": lambda u: 1 - (1 - u) ** 3, "in": lambda u: u * u,
            "back": lambda u: 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2}

    def __init__(self):
        self.rows = []

    def at(self, t, *v, how="smooth"):
        self.rows.append((t, np.array(v, float), how))
        return self

    def __call__(self, t):
        rows = self.rows
        if t <= rows[0][0]:
            return rows[0][1]
        for (t0, a, _), (t1, b, how) in zip(rows, rows[1:]):
            if t <= t1:
                return a + (b - a) * self.EASE[how]((t - t0) / (t1 - t0))
        return rows[-1][1]


def hanging():
    """Everything of the body while it hangs, as keys."""
    k = {n: Keys() for n in ("yaw", "tilt", "long", "one", "legs", "neck", "left", "way", "twist", "grip")}
    # which way they face (0: the dial; -150: the town, over the street)
    k["yaw"].at(GRAB, 18).at(D, 4).at(5.56, 0).at(E, 52).at(6.0, 60).at(8.3, 56).at(8.7, 34).at(9.2, 10, how="in").at(9.75, -170, how="out").at(10.1, -146).at(LENGTH, -146)
    # (pitch, roll) of the whole body about the ring: + pitch leans the back away from what they face (the shoes go forward)
    k["tilt"].at(GRAB, 0, 0).at(3.86, 26, 9, how="out").at(4.12, -15, -5).at(D, 8, 3).at(4.6, 4, 0).at(4.76, 9, -13, how="out").at(5.05, -7, 8).at(5.35, 4, -4)
    k["tilt"].at(E, 2, 0).at(5.76, 7, -12, how="out").at(6.05, -5, 6).at(DUE, 0, 0).at(6.7, 3, -9, how="out").at(6.92, 22, 0).at(7.06, 14, -5, how="out")
    k["tilt"].at(7.3, 20, 0).at(DEAD, 12, 0).at(7.9, 0, 0).at(8.9, 0, 0).at(9.25, 5, 4).at(9.75, -6, 9, how="out").at(10.15, 5, 3).at(G, -2, 5).at(11.3, 1, 4)
    k["tilt"].at(12.2, 0, 4).at(I, 0, 4).at(LENGTH, 0, 4)
    # how far the shoulders hang under the ring; how much it is the right hand alone
    k["long"].at(GRAB, 1.2).at(3.8, 1.72, how="out").at(D, 1.62).at(4.76, 1.72, how="out").at(E, 1.6).at(5.76, 1.72, how="out").at(6.2, 1.62).at(DUE, 1.55)
    k["long"].at(6.7, 1.72, how="out").at(6.92, 1.05).at(7.06, 1.4, how="out").at(7.3, 1.0).at(DEAD, 1.08).at(8.0, 1.62).at(LENGTH, 1.66)
    k["one"].at(GRAB, 0).at(8.95, 0).at(9.5, 1).at(LENGTH, 1)
    # the legs: (right, left) forward, spread
    k["legs"].at(GRAB, 10, -24, 6).at(3.86, 48, 22, 10, how="out").at(4.12, -34, -8, 8).at(D, 26, -20, 7).at(4.76, -26, 34, 12, how="out").at(5.0, 40, -22, 9).at(5.25, -20, 32, 8)
    k["legs"].at(E, 18, -14, 6).at(5.76, -28, 26, 14, how="out").at(6.05, 26, -16, 9).at(6.35, -10, 14, 6).at(DUE, 2, 4, 5).at(6.7, -22, 12, 12, how="out")
    k["legs"].at(6.92, 78, 66, 9, how="out").at(7.06, 40, 58, 12).at(7.3, 82, 74, 8).at(DEAD, 74, 66, 8).at(8.05, 4, -4, 5).at(8.8, 2, -2, 5).at(9.25, -14, 12, 8)
    k["legs"].at(9.6, 30, -22, 14, how="out").at(9.82, -20, 34, 12).at(10.04, 36, -18, 12).at(10.26, -16, 30, 10).at(10.46, 24, -10, 8).at(10.75, 2, 6, 6).at(11.2, 6, -4, 5)
    k["legs"].at(12.0, 1, 1, 4).at(LENGTH, 1, 1, 4)
    # the head: up +, left +, tip
    k["neck"].at(GRAB, 34, 0, 0).at(3.86, 18, 0, 0, how="out").at(4.12, 30, 6, 0).at(4.55, -22, -14, 0).at(4.76, 4, 0, 6, how="out").at(5.05, 28, 26, 0).at(E, 16, 10, 0)
    k["neck"].at(5.76, 2, 4, 9, how="out").at(6.0, 14, 8, 0).at(6.4, 15, 10, -3).at(DUE, 13, 8, 0).at(6.7, 4, 2, 12, how="out").at(6.92, -20, 0, -8).at(7.06, -6, 4, 8, how="out").at(7.3, -24, 0, -6)
    k["neck"].at(DEAD, -28, 2, 0).at(8.15, -30, 2, 0).at(8.32, 6, 26, 4, how="out").at(8.75, 26, 40, 6).at(8.95, 24, 38, -8).at(9.25, 20, 0, 0).at(9.7, 12, -4, 0)
    k["neck"].at(9.95, 24, 26, 8).at(10.3, 26, 30, -4).at(G, 4, 6, 6).at(10.9, -4, -8, 6).at(SMALL_TICK, -2, 12, 6).at(SMALL_TICK + 0.1, 6, 0, 0, how="out").at(11.85, 6, 0, 0)
    k["neck"].at(12.2, -24, 10, -3).at(I, -24, 10, -3).at(13.95, 6, -6, 0).at(LENGTH, 8, -6, 0)
    # the left hand: on the ring (1) or its own way, a place and a direction in the body's frame
    k["grip"].at(GRAB, 1).at(8.98, 1).at(9.2, 0, how="out").at(LENGTH, 0)
    down, pump0, pump1 = (-1.75, -0.95, 0.0), (-1.75, 2.0, -0.7), (-1.55, 2.95, -0.35)
    k["left"].at(9.0, -1.3, 1.4, -1.0).at(9.4, *down, how="out").at(9.62, -2.4, 1.3, -0.2)
    for i, t in enumerate((9.78, 9.94, 10.1, 10.26, 10.42)):
        k["left"].at(t, *(pump1 if i % 2 == 0 else pump0))
    k["left"].at(10.62, -1.6, 0.6, -0.9).at(10.85, 0.55, 1.75, -1.0).at(11.25, -0.75, 1.95, -0.85).at(11.8, -0.72, 1.95, -0.88)
    k["left"].at(12.2, 0.5, 0.62, -1.95).at(I, 0.5, 0.62, -1.95).at(13.95, 0.3, 0.5, -1.85).at(LENGTH, 0.2, 0.3, -1.8)
    k["way"].at(9.0, 0.2, 0.5, -0.8).at(9.4, 0, -1, 0).at(9.62, -0.7, 0.5, 0).at(9.78, 0, 1, -0.1).at(10.42, 0, 1, -0.1).at(10.62, 0.2, -0.3, -0.9).at(10.85, 0.8, 0.5, -0.3)
    k["way"].at(11.8, 0.4, 0.8, -0.3).at(12.2, 0.95, 0.12, -0.3).at(LENGTH, 0.95, 0.12, -0.3)
    return k


def faces_them(joint, joints, off):
    """How squarely the watch on this left arm looks at their eyes (1: straight at them)."""
    parts = posekit.fk({**joints, "lShoulder": joint}, off)
    arm, head = parts["Left Arm"], parts["Head"]
    p = arm[:3, 3] + arm[:3, :3] @ np.array([0.0, -0.62, -0.7])
    to = head[:3, 3] - p
    return float((arm[:3, :3] @ np.array([0.0, 0.0, -1.0])) @ to / np.linalg.norm(to))


def victim():
    m = Motion("DeathClock_victim", LENGTH, note="Their time ran out: hanging on the hand of the tower clock.")

    def up(t, how, root=(0, 0, 0), neck=(0, 0, 0), right=None, left=None, open_=5.0, bend=(0, 0)):
        joints = dict(root=root, rHip=J((-root[0] + 3 + bend[0], 0, open_)), lHip=J((-root[0] - 4 + bend[1], 0, -open_)))
        off = tuple(float(v) for v in posekit.on_floor(joints, (0.0, 0.0, 0.0)))
        m.key(t, how, offset=off, neck=neck, rShoulder=right or J((5, 0, 9)), lShoulder=left or J((4, 0, -8)), **joints)

    # the run along the ledge, the head up at the hand
    up(0.0, "linear", (-13, 0, 0), (26, -20, 0), J((10, 0, 12)), J((10, 0, -12)))
    up(1.5, "sine", (-14, 0, 0), (30, -24, 0), J((10, 0, 12)), J((10, 0, -12)))
    up(2.6, "sine", (-14, 0, 0), (30, -16, 0), J((10, 0, 12)), J((10, 0, -12)))
    up(3.0, "smooth", (-12, 0, 0), (32, -12, 0), J((-20, 0, 14)), J((-24, 0, -14)))
    joints = dict(root=(-26, 0, 0), rHip=J((58, 0, 5), (0, 0.25, -0.2)), lHip=J((20, 0, -5)))
    m.key(LEAP - 0.05, "smooth", offset=tuple(float(v) for v in posekit.on_floor(joints, (0, 0, 0))), neck=(38, -6, 0), rShoulder=J((-44, 0, 16)), lShoulder=J((-48, 0, -16)), **joints)
    # off it, both arms up
    joints = dict(root=(-8, 0, 0), rHip=J((-34, 0, 6)), lHip=J((38, 0, -6)))
    m.key(LEAP + 0.12, "out", offset=(0, 0.05, 0), neck=(38, 0, 0), rShoulder=J((150, 0, -10)), lShoulder=J((146, 0, 10)), **joints)
    walking(m, 0.05, 3.0, blend=0.2, speed=5.6)

    k = hanging()
    twist = Keys()
    n0, n1 = int(round(GRAB * 20)), int(round(LENGTH * 20))
    best = 0.0
    for i in range(n0, n1 + 1):
        t = i / 20
        pitch, roll = k["tilt"](t)
        r, l, s = k["legs"](t)  # noqa: E741
        joints = dict(root=(float(pitch), 0, float(roll)), rHip=J((float(r), 0, float(s))), lHip=J((float(l), 0, -float(s))))
        torso = posekit.fk(joints, (0, 0, 0))["Torso"]
        one = float(k["one"](t)[0])
        goal = np.array([0.0, GY, 0.0]) - torso[:3, 1] * float(k["long"](t)[0]) - torso[:3, 0] * 1.0 * one
        off = tuple(float(v) for v in goal - (torso @ np.array([0, 1.0, 0, 1.0]))[:3])
        inv = np.linalg.inv(posekit.fk(joints, off)["Torso"])
        # (side by side as they face: with the ring's bar edge on, one fist would hide the eyes)
        side = 0.4 * (1 - one)
        hand_r = (inv @ np.array([side, GY, 0.0, 1.0]))[:3]
        hand_l = (inv @ np.array([-side, GY, 0.0, 1.0]))[:3]
        right = reach(1, tuple(hand_r))
        g = float(k["grip"](t)[0])
        if g > 0.999:
            left = reach(-1, tuple(hand_l))
        else:
            target = hand_l * g + k["left"](t) * (1 - g)
            way = k["way"](t)
            if t >= 11.0:  # (the wrist turned so that the watch looks at them)
                if t >= 11.8 and not twist.rows:
                    end = 12.3
                    tgt, w_ = k["left"](end), k["way"](end)
                    neck = {"neck": tuple(float(v) for v in k["neck"](end))}
                    best = max(range(-180, 180, 6), key=lambda a: faces_them(reach(-1, tuple(tgt), tuple(w_), a, 0.7), {**joints, **neck}, off))
                    twist.at(11.8, 0).at(12.2, best)
                left = reach(-1, tuple(target), tuple(way), float(twist(t)[0]) if twist.rows else 0.0, 0.7)
            else:
                left = reach(-1, tuple(target), tuple(way))
        m.key(t, "linear", offset=off, neck=tuple(float(v) for v in k["neck"](t)), rShoulder=right, lShoulder=left, **joints)
    print(f"[clock] the wrist turns {best}")  # (degrees)
    alive(m, 0.4, seed=5, t0=0.0, t1=GRAB - 0.3)
    return m, k


def things(shot):
    def hand(name, a, middle, z):
        a = math.radians(a)
        return w(math.sin(a) * middle, HUB + math.cos(a) * middle, z)

    # (a prop turns about its own middle: how far that is out along each hand)
    shot.prop("TowerHourHand").at(0.0, hand("h", 358.5, 2.54, 1.0), (0, 0, -358.5))
    shot.prop("TowerMinuteHand").at(0.0, hand("m", 342, 4.05, 1.75), (0, 0, -342))
    second = shot.prop("TowerSecondHand")
    last = None
    for i in range(int(LENGTH * 40) + 1):
        t = i / 40
        a = angle(t)
        if last is not None and abs(a - last[1]) < 1e-4:
            held = (t, a)
            last = (t, a, True)
            continue
        if last is not None and last[2]:
            second.at(last[0], hand("s", last[1], 3.815, ZS), (0, 0, -last[1]), "linear")
        second.at(t, hand("s", a, 3.815, ZS), (0, 0, -a), "linear")
        last = (t, a, False)
    second.at(LENGTH, hand("s", angle(LENGTH), 3.815, ZS), (0, 0, -angle(LENGTH)), "linear")


def watch_frame(shot, t):
    """The watch on the wrist at t, in the set: its middle, the way it looks, the way its twelve points."""
    a = framing.actor(shot, "victim")
    v = a.path.value(t)
    joints, off = framing._pose(a, t)
    arm = posekit.fk(joints, off)["Left Arm"]
    y = math.radians(float(v[3]))
    turn = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    r = turn @ arm[:3, :3]
    p = np.array(v[:3]) + turn @ arm[:3, 3] + r @ np.array([0.0, -0.62, -0.72])
    return p, -r[:, 2], -r[:, 0]


def make():
    shot = Shot("DeathClock", "Sets", LENGTH, note="A shop death: their time ran out, hanging on the hand of the tower clock.")
    m, k = victim()
    m.build()
    me = shot.actor("victim", m)
    # along the ledge toward -x (yaw 90)
    me.mark(0.0, w(11.4, 0, 1.25), 90.0, "linear").mark(3.0, w(-5.4, 0, 1.25), 90.0, "linear").mark(LEAP, w(-6.0, 0, 1.45), 76.0, "out")
    g0 = ring(GRAB)
    for u in (0.25, 0.5, 0.75):
        a = np.array([-6.0, 0.0, 1.45])
        b = g0 - np.array([0, GY, 0])
        p = a + (b - a) * u
        p[1] += 1.3 * u * (1 - u)
        me.mark(LEAP + (GRAB - LEAP) * u, w(*p), 76 + (18 - 76) * u, "linear")
    n0, n1 = int(round(GRAB * 40)), int(round(LENGTH * 40))
    for i in range(n0, n1 + 1):
        t = i / 40
        g = ring(min(t, FREE - 0.01))
        me.mark(t, w(g[0], g[1] - GY, g[2]), float(k["yaw"](t)[0]), "linear")
    me.hold("TowerWatch", "Left Arm", (0.0, -0.66, -0.07), (0, 0, 0))
    for n, t0, t1 in ((38, 11.2, 12.62), (39, 12.62, WATCH40), (40, WATCH40, LENGTH)):
        a = math.radians(6 * n + 90)
        me.hold("TowerWatchNeedle", "Left Arm", (-math.sin(a) * 0.095, -0.62 + math.cos(a) * 0.095, -0.725), (0, 0, 6 * n + 90), t0=t0, t1=t1)
    things(shot)

    dolly = framing.dolly
    # A: the whole face of it
    dolly(shot, 0.0, B, w(9.0, 5.0, 45.0), w(6.5, 5.5, 38.0), w(0.5, 13.5, 0.0), w(-0.5, 12.2, 0.0), fov0=50, fov1=48, shake=0.5, seed=1)
    # B: ahead of them on the ledge, low
    dolly(shot, B, C, w(-13.4, 1.4, 5.4), w(-13.0, 1.5, 5.6), w(-1.0, 3.4, 0.9), w(-5.0, 4.0, 1.2), fov0=48, fov1=50, shake=0.8, seed=2)
    # C: from under and outside, the lit dial behind them
    dolly(shot, C, D, w(-2.4, 0.2, 11.4), w(-3.0, 0.6, 11.0), w(-6.4, 5.0, 2.2), w(-7.7, 5.9, 2.6), fov0=56, fov1=54, shake=0.7, seed=3)
    # D: between them and the dial, looking down past the shoes
    dolly(shot, D, E, w(-7.6, 7.3, 0.75), w(-8.4, 8.2, 0.75), w(-7.9, 4.9, 3.5), w(-8.9, 5.9, 3.5), fov0=78, fov1=74, shake=0.7, seed=4)
    # E: what the 40 sees
    shot.subjects.append((E, F, None, True))
    n = 60
    sm = None
    for i in range(n + 1):
        t = E + (F - E) * i / n
        head = np.array(framing.part(shot, "victim", t, "Head"))
        sm = head if sm is None else sm + (head - sm) * 0.16
        u = i / n
        shot.cam(t, w(-12.75 + 0.5 * u, 6.9 + 0.5 * u, 1.1 + 0.2 * u), tuple(sm + np.array([0, 0.15, 0])), fov=56 - 6 * ease(u), roll=3 * math.sin(2.2 * t), ease="linear", cut=i == 0)
    # F: out over the street
    dolly(shot, F, G, w(-1.5, 6.2, 17.5), w(-3.6, 6.8, 13.2), w(-8.4, 7.0, 2.6), w(-8.9, 6.9, 2.8), fov0=46, fov1=42, shake=0.3, seed=6)
    # G: closer, still
    dolly(shot, G, H, w(-5.4, 7.0, 9.4), w(-6.0, 7.1, 8.4), w(-9.1, 6.75, 3.1), w(-9.1, 6.85, 3.1), fov0=42, fov1=38, shake=0.2, seed=7)
    # H: the watch
    p, out, twelve = watch_frame(shot, 12.8)
    print(f"[clock] watch at {np.round(p - np.array([OX, 0, OZ]), 2)} looks {np.round(out, 2)} twelve {np.round(twelve, 2)}")
    eye = p + out * 0.98 + twelve * 0.05
    fwd = (p - eye) / np.linalg.norm(p - eye)
    right = np.cross(fwd, np.array([0.0, 1.0, 0.0]))
    right /= np.linalg.norm(right)
    upv = np.cross(right, fwd)
    roll = math.degrees(math.atan2(float(twelve @ right), float(twelve @ upv)))
    print(f"[clock] insert roll {roll:.1f}")
    dolly(shot, H, I, tuple(eye), tuple(p + out * 0.88 + twelve * 0.04), tuple(p), None, fov0=62, fov1=62, roll0=-roll, shake=0.12, seed=8)
    # I: they look up from it; then away, and away
    look = np.array(framing.part(shot, "victim", 13.9, "Head"))
    dolly(shot, I, 14.35, w(-6.4, 7.0, 7.4), w(-6.5, 7.0, 7.2), tuple(look), tuple(look - np.array([0, 0.2, 0])), fov0=38, fov1=38, shake=0.2, seed=9)
    dolly(shot, 14.35, LENGTH, w(-5.2, 6.2, 12.5), w(0.5, 10.5, 33.0), w(-8.9, 6.6, 2.6), w(-3.0, 13.2, 0.0), fov0=48, fov1=52, shake=0.3, seed=10)

    shot.grade = (0.06, 0.0, 0.0, (255, 248, 236))
    warm, cold = (255, 214, 150), (150, 178, 255)
    # the dial lights whatever stands before it; the moon from over the town
    shot.light("point", w(0.0, 12.0, 6.5), color=warm, brightness=1.4, range=34, shadows=False)
    shot.light("spot", w(26.0, 40.0, 46.0), w(-2.0, 8.0, 0.0), color=cold, brightness=1.6, range=90, angle=50)
    shot.light("spot", w(0.0, 6.5, 5.5), w(-1.0, 2.5, 1.2), color=warm, brightness=2.2, range=20, angle=120, shadows=False, show=(0.0, C))
    shot.light("spot", w(-12.0, 4.4, 4.4), w(-3.0, 3.6, 1.2), color=warm, brightness=3.0, range=16, angle=70, shadows=False, show=(B, C))
    shot.light("spot", w(-1.6, 1.0, 9.4), w(-7.6, 4.2, 3.1), color=cold, brightness=2.6, range=16, angle=70, shadows=False, show=(C, D))
    shot.light("spot", w(-9.0, 9.2, 0.8), w(-8.4, 5.6, 3.1), color=warm, brightness=3.6, range=11, angle=95, shadows=False, show=(D, E))
    shot.light("spot", w(-13.6, 8.4, 2.6), w(-9.4, 7.0, 3.2), color=(255, 170, 130), brightness=3.6, range=11, angle=80, shadows=False, show=(E, F))
    shot.light("spot", w(-5.0, 5.4, 6.4), w(-9.3, 6.4, 3.2), color=cold, brightness=2.6, range=12, angle=80, shadows=False, show=(E, F))
    shot.light("spot", w(-3.4, 9.4, 11.0), w(-9.2, 6.4, 3.1), color=(255, 232, 204), brightness=3.6, range=18, angle=60, show=(F, H))
    shot.light("point", tuple(eye + twelve * 0.8), color=(255, 240, 214), brightness=1.6, range=6, shadows=False, show=(H, I))
    shot.light("spot", w(-3.4, 9.4, 11.0), w(-9.2, 6.4, 3.1), color=(236, 236, 240), brightness=3.4, range=18, angle=60, shadows=False, show=(I, LENGTH))
    shot.event(GRAB, "fx", name="shake", strength=0.4, dur=0.25)
    shot.event(DUE, "fx", name="shake", strength=0.6, dur=0.3)
    shot.event(DEAD, "fx", name="shake", strength=0.4, dur=0.3)
    shot.event(FORTY, "fx", name="shake", strength=0.5, dur=0.35)
    shot.event(LENGTH - 1.6, "card", key="death", dur=1.6)
    return shot


shot = make()
