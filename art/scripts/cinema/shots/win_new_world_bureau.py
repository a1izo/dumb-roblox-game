"""God of the New World told for the Bureau (WinCuts.newWorldBureau: src/client/Presentation/SceneDeaths/WinNewWorldBureau.luau).
Plan 07 (docs/handoff/plans-2026-11-30), the stories: 07-stories-2026-12-23.md. Reference: art/refs/cinema/WinNewWorldBureau.toml.

What it is about: the whole city is dark and somebody walks through it as if it were theirs. The breaker is thrown, the light comes
back street by street behind them, and under every lamp stands an agent who had been there all along.

A 0.0-2.8     The courthouse's landing. A black city. The star hangs on the lever of its switch; it gives a hand's breadth, no more.
B 2.8-4.7     Their face over the bar. Again. Stuck. They rub their hands.
C 4.7-6.6     The street, at the ground. The other one strolls up the middle of it, the Manual at their side. In the dark, a shoe.
D 6.6-8.5     A foot against the frame, the whole weight; it creeps, and goes. Sparks.
E 8.5-11.0    Over their head: the tower, the last street, the one before it...
F 11.0-12.9   The one in the road, from the front. The light walks up behind them, thud after thud. They slow down. They stop. Theirs.
G 12.9-14.8   An agent at the left hand. An agent at the right hand. The book goes behind the back.
H 14.8-16.6   Up there the portico lights. An elbow on the lever; a hand held out: come on, give it here.
I 16.6-18.6   All of it, to the horizon, up to their feet.

The windows and the lanterns are Luau (WinNewWorldBureau); when each street comes on: `street(i)` in both.
The set: maps/venues/sets/steps.py. Its origin is the landing's front edge; the avenue runs off to -z, 6 below."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, body_reach, local_of, walking
from cinema.shot import Shot, Track
from cinema.shots.win_checkmate import ease
from maps.venues.sets import steps as S
from maps.venues.sets.plan import STEPS
from motion import Motion

LENGTH = 18.6
B, C, D, E, F, G, H, I = 2.8, 4.7, 6.6, 8.5, 11.0, 12.9, 14.8, 16.6
OX, OZ = STEPS
DOWN = -6.0
PIN_Y, PIN_Z, LONG = 0.55, 0.9, 3.5  # the lever: its pin, and how far over it the bar is
SLAM = 8.26
FOOT = 12.5  # the last two lamps, either side of them
PORTICO = 14.98


def street(i):
    """When a row of the avenue comes on: 7 is the farthest, 0 the nearest; 8 the tower, 9 the blocks behind."""
    return SLAM + 0.34 if i >= 8 else SLAM + 0.72 + 0.4 * (7 - i)


def w(x, y, z):
    return (OX + x, y, OZ + z)


class InSet:
    def __init__(self, track):
        self.track, self.full, self.channel = track, False, track.channel

    def value(self, t):
        v = np.array(self.track.value(t), float)
        v[0] += OX
        v[2] += OZ
        return v

    def rotation(self, t):
        return self.track.rotation(t)


# the lever's angle (0 upright, + toward the star)
LEVER = ((0.0, -6.0), (0.7, -6.0), (1.2, -1.5), (1.65, -1.0), (1.95, -5.0), (3.05, -5.0), (3.45, 0.5), (3.95, 1.5), (4.25, -4.0),
         (7.1, -4.0), (7.5, 2.0), (8.0, 9.0), (SLAM, 47.0), (SLAM + 0.08, 44.0), (SLAM + 0.18, 47.0), (LENGTH, 47.0))


def angle(t):
    for (t0, a0), (t1, a1) in zip(LEVER, LEVER[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0)
            return a0 + (a1 - a0) * (u * u if t1 == SLAM else ease(u))
    return LEVER[-1][1]


def bar(t, side=0):
    a = math.radians(angle(t))
    return (0.5 * side, PIN_Y + LONG * math.cos(a), PIN_Z + LONG * math.sin(a))


def track(*keys):
    p = Track(LENGTH)
    for t, x, y, z, yaw, how in keys:
        p.key(t, (x, y, z), yaw, how)
    return p


STAR = track((0.0, 0, 0, 2.62, 0, "linear"), (7.5, 0, 0, 2.62, 0, "linear"), (8.0, 0, 0, 2.85, 0, "smooth"), (SLAM, 0, 0, 4.0, 0, "in"),
             (SLAM + 0.3, 0, 0, 4.55, 0, "out"), (H - 0.01, 0, 0, 4.55, 0, "linear"), (H, -0.95, 0, 2.7, -8, "linear"), (LENGTH, -0.95, 0, 2.7, -8, "linear"))
ROAD_X, STOP_Z, PACE = 0.55, -14.3, 2.6
STOPS = 12.35
FOE = track((0.0, ROAD_X, DOWN, STOP_Z - PACE * (STOPS - C) + 0.25, 180, "linear"), (C, ROAD_X, DOWN, STOP_Z - PACE * (STOPS - C) + 0.25, 180, "linear"),
            (STOPS - 0.3, ROAD_X, DOWN, STOP_Z - 0.35, 180, "linear"), (STOPS + 0.12, ROAD_X, DOWN, STOP_Z, 180, "out"), (LENGTH, ROAD_X, DOWN, STOP_Z, 180, "linear"))


def poser(m, path):
    """pose(t, ...): on their feet; an arm is a value, ("at", point in the room, the forearm's way in the room) or ("own", ...)."""

    def pose(t, how="smooth", lean=0.0, turn=0.0, roll=0.0, neck=(0, 0, 0), right=None, left=None, open_=7.0, step=0.0, crouch=0.0):
        v = path.value(t)
        place, yaw = (v[0], v[2]), v[3]
        joints = dict(root=(lean, turn, roll), rHip=J((-lean + step + crouch, -turn, open_ - roll)), lHip=J((-lean - step + crouch * 0.3, -turn, -open_ - roll)))
        off = tuple(float(q) for q in posekit.on_floor(joints, (0.0, 0.0, 0.0)))

        def arm(side, g):
            if isinstance(g, tuple) and g[0] == "at":
                return body_reach(side, joints, off, local_of(place, yaw, g[1]), local_of((0, 0), yaw, g[2]))
            if isinstance(g, tuple) and g[0] == "own":
                return body_reach(side, joints, off, g[1], g[2])
            return g

        m.key(round(t, 4), how, offset=off, neck=neck, **joints, rShoulder=arm(1, right) or J((6, 0, 8)), lShoulder=arm(-1, left) or J((6, 0, -8)))

    return pose


def victim():
    m = Motion("WinNewWorldBureau_victim", LENGTH, note="New World, the Bureau: the lever of the whole city.")
    pose = poser(m, STAR)
    grip = lambda t, s: ("at", bar(t, s), (0.05 * -s, -0.15, -0.98))  # noqa: E731

    def haul(t, how, lean, neck, step=10.0, turn=0.0, roll=0.0):
        pose(t, how, lean, turn, roll, neck, right=grip(t, 1), left=grip(t, -1), open_=9, step=step)

    # A: on it already; a heave, as far as it goes; let back
    haul(0.0, "smooth", -14, (6, 0, 0))
    haul(0.7, "smooth", -17, (8, 0, 0))
    haul(1.2, "smooth", -1, (14, 0, 4))
    haul(1.65, "smooth", 2, (18, 0, 6))
    haul(1.95, "smooth", -13, (-8, 0, 0))
    haul(2.5, "smooth", -14, (-12, 0, 0))
    haul(B, "smooth", -14, (-4, 0, 0))
    # B: again, off the feet nearly; it shakes them. Hands off; rubbed; a look down the road
    haul(3.05, "smooth", -16, (-2, 0, 0))
    haul(3.45, "smooth", 3, (14, 0, -5))
    haul(3.6, "smooth", 1, (15, 0, 5), roll=2)
    haul(3.75, "smooth", 4, (15, 0, -5), roll=-2)
    haul(3.95, "smooth", 3, (16, 0, 3))
    haul(4.2, "smooth", -8, (-6, 0, 0))
    rub = lambda d: dict(right=("own", (0.22, 3.55 + d, -1.3), (-0.6, 0.3, -0.7)), left=("own", (-0.22, 3.55 - d, -1.3), (0.6, 0.3, -0.7)))  # noqa: E731
    pose(4.45, "smooth", -4, 0, 0, (-8, 0, 0), **rub(0.12))
    pose(4.62, "smooth", -4, 0, 0, (-4, 0, 0), **rub(-0.12))
    pose(C, "smooth", -4, 0, 0, (0, 0, 0), **rub(0.12))
    pose(5.9, "smooth", -4, 0, 0, (0, 0, 0), **rub(0.0))
    pose(D, "smooth", -5, 0, 0, (-6, 0, 0), **rub(0.1))
    # D: the grip, a foot against the frame, everything
    haul(6.98, "smooth", -15, (-6, 0, 0), step=14)
    haul(7.1, "smooth", -17, (-8, 0, 0), step=18)
    haul(7.5, "smooth", 4, (10, 0, 0), step=26)
    haul(7.75, "smooth", 8, (14, 0, 4), step=28)
    haul(8.0, "smooth", 11, (18, 0, -3), step=30)
    haul(SLAM - 0.08, "linear", 15, (16, 0, 0), step=24)
    haul(SLAM, "linear", 12, (8, 0, 0), step=14)
    haul(SLAM + 0.18, "out", -6, (-10, 0, 0), step=8)
    # E: nothing... and then
    haul(8.7, "smooth", -8, (-4, 0, 0), step=8)
    pose(9.05, "smooth", -3, 0, 0, (6, 0, 0), right=J((22, 0, 12)), left=J((20, 0, -12)), step=6)
    pose(9.8, "smooth", 2, 0, 0, (8, 0, 0), right=J((8, 0, 10)), left=J((8, 0, -10)), step=4)
    pose(F, "smooth", 3, 0, 0, (4, 0, 3), right=J((4, 0, 10)), left=J((4, 0, -10)), step=4)
    pose(H - 0.01, "smooth", 2, 0, 0, (0, 0, 0), right=J((4, 0, 10)), left=J((4, 0, -10)), step=4)
    # H, I: an elbow on the bar, a hand held out, two fingers' worth of patience
    lean_on = ("at", (0.12, 3.25, 2.55), (0.75, -0.2, 0.35))
    ask = J((66, 0, 10))
    pose(H, "smooth", 1, 0, -5, (-16, 4, 4), right=lean_on, left=J((8, 0, -10)), step=5)
    pose(15.25, "smooth", 1, 0, -5, (-18, 6, 5), right=lean_on, left=J((8, 0, -10)), step=5)
    pose(15.6, "out", -3, 4, -5, (-17, 0, 6), right=lean_on, left=ask, step=5)
    for t in (15.92, 16.2):
        pose(t, "smooth", -3, 4, -5, (-15, 0, 6), right=lean_on, left=J((84, 0, 6)), step=5)
        pose(t + 0.14, "smooth", -3, 4, -5, (-17, 0, 6), right=lean_on, left=ask, step=5)
    pose(LENGTH, "smooth", -2, 4, -5, (-13, 0, 4), right=lean_on, left=ask, step=5)
    alive(m, 0.35, seed=3, t0=0.0, t1=LENGTH)
    return m


def foe():
    m = Motion("WinNewWorldBureau_foe", LENGTH, note="New World, the Bureau: the one who thought the dark was theirs.")
    pose = poser(m, FOE)
    book = J((6, 0, -10))
    pose(0.0, "smooth", 2, 0, 0, (4, 0, 0), right=J((4, 0, 8)), left=book)
    pose(C, "smooth", 2, 0, 0, (5, 0, 0), right=J((4, 0, 8)), left=book)
    pose(9.4, "smooth", 2, 0, 0, (5, 0, 0), right=J((4, 0, 8)), left=book)
    pose(F, "smooth", 1, 0, 0, (4, 0, 0), right=J((4, 0, 8)), left=book)
    # F: what is that? An eye to the side; a foot in the air
    pose(11.5, "smooth", 0, 0, 0, (2, 0, 0), right=J((4, 0, 8)), left=book)
    pose(11.72, "smooth", -1, 0, 0, (-2, 34, 0), right=J((8, 0, 10)), left=book)
    pose(12.05, "smooth", -2, 0, 0, (-4, 40, 0), right=J((12, 0, 12)), left=book)
    pose(STOPS, "smooth", -3, 0, 0, (0, 6, 0), right=J((16, 0, 14)), left=book, step=6)
    pose(FOOT, "linear", -3, 0, 0, (0, 0, 0), right=J((16, 0, 14)), left=book, step=6)
    # the light is on them: an arm up against it
    shade = ("own", (0.55, 5.35, -1.15), (-0.7, 0.55, -0.35))
    pose(FOOT + 0.16, "out", -9, -6, 0, (-14, 4, 0), right=shade, left=J((18, 0, -16)), step=6)
    pose(G, "smooth", -7, -4, 0, (-10, 0, 0), right=shade, left=J((12, 0, -14)), step=6)
    # G: down comes the arm. Left; right; the book is not here
    pose(13.25, "smooth", -2, 0, 0, (0, 0, 0), right=J((14, 0, 12)), left=book)
    pose(13.5, "out", -2, 6, 0, (0, 62, 0), right=J((10, 0, 10)), left=book)
    pose(13.85, "smooth", -2, 6, 0, (0, 64, 0), right=J((10, 0, 10)), left=book)
    pose(14.08, "out", -2, -6, 0, (0, -62, 0), right=J((10, 0, 10)), left=J((-12, 0, 4)))
    pose(14.4, "smooth", -2, -6, 0, (0, -64, 0), right=J((-24, 0, -20)), left=J((-26, 0, 20)))
    pose(14.66, "smooth", -1, 0, 0, (6, 0, 3), right=J((-24, 0, -20)), left=J((-26, 0, 20)))
    pose(H, "smooth", -1, 0, 0, (16, 0, 3), right=J((-24, 0, -20)), left=J((-26, 0, 20)))
    # H, I: up at them; and out it comes
    pose(16.45, "smooth", 0, 0, 0, (20, 0, 4), right=J((-24, 0, -20)), left=J((-26, 0, 20)))
    pose(17.1, "smooth", -4, 0, 0, (-8, 0, 0), right=J((10, 0, 10)), left=J((30, 0, -10)))
    pose(17.6, "smooth", -7, 0, 0, (-14, 0, 0), right=J((8, 0, 10)), left=J((74, 0, 4)))
    pose(LENGTH, "smooth", -7, 0, 0, (-16, 0, 0), right=J((8, 0, 10)), left=J((74, 0, 4)))
    walking(m, C, STOPS - 0.05, blend=0.25, speed=PACE, arms=0.45)
    alive(m, 0.35, seed=7, t0=0.0, t1=LENGTH)
    return m


# who was there all along: under a lamp each, looking at the road's middle; the last two at an arm's length
WATCH = [(s * 7.3, S.ROW_Z - S.ROW_STEP * i + 0.4) for i in range(4) for s in (-1, 1)] + [(-3.3, -16.4), (4.9, -16.4)]


def agent(k):
    m = Motion(f"WinNewWorldBureau_agent{k + 1}", LENGTH, note="New World, the Bureau: one who had been there all along.")
    s = -1 if k % 2 == 0 else 1
    path = track((0.0, 0, 0, 0, 0, "linear"), (LENGTH, 0, 0, 0, 0, "linear"))
    pose = poser(m, path)
    back = dict(right=J((-24, 0, -18)), left=J((-24, 0, 18)))
    fold = dict(right=("own", (-0.2, 3.35, -1.0), (-0.88, 0.1, -0.4)), left=("own", (0.25, 3.15, -1.0), (0.88, 0.1, -0.4)))
    rest = fold if k in (2, 5, 8) else back
    if k < 8:
        pose(0.0, "linear", 0, 0, 0, (0, 0, 0), **rest)
        pose(LENGTH, "linear", 0, 0, 0, (0, 0, 0), **rest)
    else:
        pose(0.0, "linear", 0, 0, 0, (0, 0, 0), **rest)
        # (looked at; a small nod; the other one shows them the cuffs)
        t = 13.6 if k == 8 else 14.16
        show_ = dict(right=("own", (0.75, 3.9, -1.35), (0.0, 0.5, -0.85)), left=rest["left"]) if k == 9 else rest
        pose(t - 0.1, "smooth", 0, 0, 0, (0, 0, 0), **rest)
        pose(t + 0.08, "smooth", -3, 0, 0, (-12, 0, 0), **show_)
        pose(t + 0.3, "smooth", 0, 0, 0, (2, 0, 0), **show_)
        pose(LENGTH, "linear", 0, 0, 0, (0, 0, 0), **show_)
    alive(m, 0.3, seed=30 + k + (s > 0), t0=0.0, t1=LENGTH)
    return m


def things(shot):
    shot.prop("CitySwitch").at(0.0, w(1.24, 0, PIN_Z + 0.74), (0, 0, 0))
    arm = shot.prop("CitySwitchArm")
    keys = sorted({t for t, _ in LEVER} | {round(8.0 + 0.052 * k, 3) for k in range(6)} | {round(7.1 + 0.15 * k, 3) for k in range(7)})
    for t in keys:
        a = angle(t)
        r = math.radians(a)
        arm.at(t, w(0, PIN_Y + 1.597 * math.cos(r) - 0.09 * math.sin(r), PIN_Z + 1.597 * math.sin(r) + 0.09 * math.cos(r)), (a, 0, 0), "linear" if 7.1 < t <= SLAM + 0.2 else "smooth")
    shot.prop("HallTorch").at(0.0, w(1.9, 0.31, 3.6), (0, 38, 0))


def make():
    shot = Shot("WinNewWorldBureau", "Sets", LENGTH, note="A shop win for the Bureau: the light comes back, and nobody was alone in the dark.")
    m, f = victim(), foe()
    m.build()
    f.build()
    me = shot.actor("victim", m)
    me.path = InSet(STAR)
    him = shot.actor("agent:1", f, show=(C, LENGTH))
    him.path = InSet(FOE)
    him.hold("Grimoire", "Left Arm", (0.05, -1.45, 0.0), (0, 0, 90), scale=0.55)
    for k, (x, z) in enumerate(WATCH):
        g = agent(k)
        g.build()
        a = shot.actor(f"watch{k}", g, extra=True, show=(street(k // 2) if k < 8 else FOOT, LENGTH))
        yaw = 90 if x > 0 else -90
        yaw = yaw if k < 8 else math.degrees(math.atan2(x - ROAD_X, z - STOP_Z))
        y = DOWN + (0.2 if abs(x) > S.KERB else 0.0)
        a.mark(0.0, w(x, y, z), yaw, "linear").mark(LENGTH, w(x, y, z), yaw, "linear")
        if k == 9:
            a.hold("Handcuffs", "Right Arm", (0.0, -1.35, 0.0), (0, 0, 0))
    things(shot)

    dolly = framing.dolly
    shot.subjects.append((0.0, LENGTH, None, True))
    dolly(shot, 0.0, B, w(-1.0, 7.6, 7.2), w(-0.8, 7.3, 6.5), w(0.1, 2.4, -7), w(0.1, 2.4, -7), fov0=58, fov1=56, shake=0.12, seed=1)
    dolly(shot, B, C, w(-1.9, 5.7, -1.9), w(-1.6, 5.6, -1.5), w(0.05, 4.1, 2.3), w(0.05, 4.2, 2.3), fov0=50, fov1=46, shake=0.15, seed=2)
    dolly(shot, C, D, w(3.0, -5.3, -37.2), w(2.7, -5.2, -34.6), w(0.4, -3.5, -30.5), w(0.2, -2.2, -14), fov0=48, fov1=46, shake=0.12, seed=3)
    dolly(shot, D, E, w(-4.9, 2.7, -2.6), w(-4.5, 2.5, -2.2), w(0, 3.5, 2.2), w(0, 3.2, 3.2), fov0=56, fov1=52, shake=0.18, seed=4)
    dolly(shot, E, F, w(-0.7, 8.8, 0.9), w(-0.2, 7.4, -2.6), w(0, 3.2, -34), w(0, -0.4, -34), fov0=62, fov1=60, shake=0.12, seed=5)
    dolly(shot, F, G, w(-0.5, -1.7, -7.6), w(-0.2, -2.0, -8.4), w(0.45, -1.9, -20), w(0.5, -1.7, -15), fov0=50, fov1=46, shake=0.12, seed=6)
    dolly(shot, G, H, w(0.1, -1.7, -8.6), w(0.2, -1.6, -9.0), w(0.55, -1.75, -14.4), w(0.55, -1.75, -14.4), fov0=54, fov1=50, shake=0.12, seed=7)
    dolly(shot, H, I, w(-1.35, -2.3, -18.0), w(-1.3, -2.2, -17.4), w(-0.55, 2.7, 2.7), w(-0.6, 2.9, 2.7), fov0=38, fov1=35, shake=0.12, seed=8)
    dolly(shot, I, LENGTH, w(0.7, 6.6, 6.0), w(0.9, 7.7, 6.8), w(0.1, 1.0, -14), w(0.2, 0.8, -16), fov0=56, fov1=60, shake=0.1, seed=9)

    shot.grade = (0.0, 0.0, 0.0, (252, 251, 255))
    moon, cold, torch, lamp, gold = (142, 170, 236), (110, 140, 214), (255, 232, 196), (255, 206, 142), (255, 214, 158)
    # the moon: over the landing from the left, along the avenue; what the torch on the stones throws up
    shot.light("spot", w(-16, 17, -10), w(0, 2, 3), color=moon, brightness=1.1, range=40, angle=60, shadows=True)
    shot.light("spot", w(-10, 26, -36), w(1, -6, -22), color=cold, brightness=1.2, range=60, angle=85, shadows=False)
    shot.light("spot", w(1.8, 0.45, 3.4), w(-0.3, 4.2, 2.4), color=torch, brightness=1.1, range=13, angle=62, shadows=False)
    shot.light("point", w(3.2, -4.0, -26), color=cold, brightness=0.7, range=12, shadows=False, show=(C, D))
    # the streets
    for i in range(6):
        for s in (-1, 1):
            shot.light("point", w(s * 9.2, 2.4, S.ROW_Z - S.ROW_STEP * i), color=lamp, brightness=0.8, range=20, shadows=False, show=(street(i), LENGTH))
    for x, z in S.LAMPS[-2:]:
        shot.light("spot", w(x, 2.6, z), w(ROAD_X, -5.0, STOP_Z - 0.3), color=lamp, brightness=0.7, range=18, angle=95, shadows=False, show=(FOOT, LENGTH))
        shot.light("point", w(x, 2.4, z + 0.5), color=lamp, brightness=0.35, range=14, shadows=False, show=(FOOT, LENGTH))
    shot.light("spot", w(-1.6, 1.8, -8.6), w(ROAD_X, -2.6, STOP_Z), color=lamp, brightness=0.6, range=16, angle=60, shadows=False, show=(FOOT, LENGTH))
    # the light on the star's face as the city comes on; the portico
    shot.light("spot", w(0, 5.0, -9.0), w(0, 3.6, 4.0), color=gold, brightness=0.5, range=20, angle=60, shadows=False, show=(street(4), LENGTH))
    for x in (-7.5, 0.0, 7.5):
        shot.light("point", w(x, 10.4, 6.4), color=gold, brightness=0.32, range=16, shadows=False, show=(PORTICO, LENGTH))
    for s in (-1, 1):
        shot.light("point", w(s * 17.4, 5.7, -1.6), color=lamp, brightness=0.9, range=16, shadows=False, show=(PORTICO, LENGTH))
    shot.light("spot", w(-3.2, 7.6, -4.0), w(-0.9, 4.0, 2.7), color=gold, brightness=0.45, range=16, angle=50, shadows=False, show=(PORTICO, LENGTH))
    shot.event(SLAM, "fx", name="shake", strength=0.6, dur=0.4)
    return shot


shot = make()
