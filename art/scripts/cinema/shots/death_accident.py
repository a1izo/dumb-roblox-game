"""The accident (everyone, right after the book: Presenters/Death): a scene of its own. Plan 04
(docs/handoff/plans-2026-11-30), the owner's answer of 2026-12-22: "Redo". Reference: art/refs/cinema/DeathAccident.toml.

What it is about: "died in a stupid accident". A coin laundry at night, a chocolate bar stuck in the snack machine. They shake
it, they give up, and it drops behind them. They run back for it. The machine they shook has not finished leaning.

A 0.0-1.3    Close: the button pressed, the face lit by the machine, waiting.
B 1.3-2.4    Past their cheek: the bar creeps out of its spiral, tips, and stays there.
C 2.4-4.2    From the side: both hands, the whole machine rocking; then the forehead against it.
D 4.2-6.0    They walk off, towards us. Behind them it drops. They stop.
E 6.0-7.2    Down at the flap: got it. The machine's foot goes.
F 7.2-7.85   From the top of the machine: the face looks up.
G 7.85-10.3  From the floor by the window: it comes down. One arm stands up out of it with the bar, and goes down too. A washer is done.

The laundry (maps/venues/sets/laundry.py): its origin is the floor under the middle of the machine's front, which faces +z.
The machine is the shot's own prop; everything on it is worked out in its frame (`Machine`)."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import footwork, framing
from cinema.acting import alive, body_reach, local_of, soft, walking
from cinema.shot import Shot
from maps.venues.sets.plan import LAUNDRY
from motion import Motion

LENGTH = 10.3
B, C, D, E, F, G = 1.3, 2.4, 4.2, 6.0, 7.2, 7.85
PRESS, STUCK = 0.42, 1.98
CLUNK, HEARD = 5.12, 5.3
GRAB, FOOT, HIT = 6.42, 6.78, 8.2
ARM_UP, ARM_DOWN, DONE = 8.62, 9.32, 9.5
OX, OZ = LAUNDRY
LOOK, STAND = 2.35, 1.8  # how far from the machine they stand looking into it, and shaking it
KNEEL = 2.3  # ... and kneel
FEET = 3.3  # where the feet are when it comes down
DEPTH, TALL = 3.0, 7.1  # the machine
UNDER = 1.03  # how high its face lies on them
BAR = (-0.5, 4.36, -0.17)  # where the bar stands on its shelf, in the machine's frame


def w(x, y, z):
    return (OX + x, y, OZ + z)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def curve(keys, t):
    """Smooth between (time, value) keys; a key's third entry is the way into it: "in" gathers speed, "out" loses it."""
    if t <= keys[0][0]:
        return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0])
            how = b[2] if len(b) > 2 else "smooth"
            u = u ** 2.2 if how == "in" else 1 - (1 - u) ** 2 if how == "out" else ease(u)
            return a[1] + (b[1] - a[1]) * u
    return keys[-1][1]


class Machine:
    """Where the snack machine is: how far it leans (degrees, + towards them), over its front foot or its back one."""

    SHAKES = [(2.62, 0.0), (2.8, -4.5, "out"), (3.0, 2.5), (3.2, -6.0, "out"), (3.42, 3.5), (3.62, -4.0, "out"), (3.82, 2.2), (3.95, 1.2)]
    FALL = [(CLUNK, 1.2), (CLUNK + 0.12, 1.9, "out"), (GRAB, 1.9), (FOOT, 3.0), (FOOT + 0.16, 5.4, "out"), (F, 6.4), (G, 19.0, "in"),
            (HIT, 90.0, "in"), (HIT + 0.09, 87.6, "out"), (HIT + 0.2, 90.0, "in")]

    @classmethod
    def lean(cls, t):
        return curve(cls.SHAKES + cls.FALL, t)

    @classmethod
    def frame(cls, t):
        """(turn, place): a point p of the machine's frame (its front's foot at 0, front facing +z) is turn @ p + place."""
        a = cls.lean(t)
        turn = posekit.rx(a)
        place = np.zeros(3)
        if a < 0:  # (rocked back, it stands on its back foot)
            back = np.array([0.0, 0.0, -DEPTH])
            place = back - turn @ back
        if a > 55:  # (it lands on somebody: its foot comes off the floor)
            place = np.array([0.0, UNDER, -0.05]) * ease((a - 55) / 35)
        return turn, place

    @classmethod
    def at(cls, t, p):
        turn, place = cls.frame(t)
        return turn @ np.array(p, float) + place


def laid(t):
    """How far back the machine has pushed them by then (degrees): the least that keeps the body off its face."""
    a = math.radians(min(89.9, Machine.lean(t))) if t < HIT else math.radians(89.9)
    lift = Machine.frame(min(t, HIT))[1][1]
    for deg in np.arange(6.0, 90.01, 0.5):
        p = math.radians(deg)
        ok = True
        for s, half in ((2.0, 0.5), (4.0, 0.5), (5.2, 0.62)):
            z, y = FEET + s * math.sin(p), s * math.cos(p) + 0.5 * math.sin(p) - lift
            if z * math.cos(a) - y * math.sin(a) < half:
                ok = False
        if ok:
            return float(deg)
    return 90.0


def path(t):
    """(x, z, yaw) of their feet's middle in the laundry."""
    x = curve([(D + 0.1, 0.0), (5.25, -1.9)], t)
    z = curve([(3.95, STAND), (D + 0.1, STAND + 0.1), (5.3, 4.7)], t)
    yaw = curve([(D - 0.12, 0.0), (D + 0.5, -168.0), (HEARD + 0.12, -168.0), (HEARD + 0.52, -22.0)], t)
    if t < C:
        z = LOOK
    if t >= E:
        x, z, yaw = 0.0, KNEEL, 0.0
    if t >= G:
        z = FEET
    return x, z, yaw


def victim():
    m = Motion("DeathAccident_victim", LENGTH, note="The accident: a stuck chocolate bar.")

    def stand(t, how, lean=-6.0, turn=0.0, roll=0.0, neck=(0, 0, 0), drop=0.0, right=None, left=None, r=J((8, 0, 4)), li=J((8, 0, -4))):
        """A standing key; right / left: a point of the laundry a fist is on (with the forearm's way), else r / li."""
        joints = dict(root=(lean, turn, roll))
        off = (0.0, -drop, 0.0)
        x, z, yaw = path(t)
        arms = []
        for side, goal, free in ((1, right, r), (-1, left, li)):
            if goal is None:
                arms.append(free)
                continue
            point, way = goal
            arms.append(body_reach(side, joints, off, local_of((x, z), yaw, tuple(point)), way))
        m.key(t, how, offset=off, neck=neck, rShoulder=arms[0], lShoulder=arms[1], **joints)

    on = lambda t, x, y: Machine.at(t, (x, y, 0.52))  # noqa: E731  (a fist resting on the machine's front)
    key_at = (1.42, 4.75)
    ahead = (0.0, 0.1, -1.0)
    # A: one more press, nose to the window
    stand(0.0, "smooth", -7, 0, 0, (2, -10, 0), 0.04, r=J((62, 0, 6), (0, 0, -0.1)), li=J((14, 0, -7)))
    stand(PRESS - 0.12, "smooth", -6, 1, 0, (0, -16, 0), 0.04, r=J((74, 0, 2), (0, 0, 0.1)), li=J((14, 0, -7)))
    stand(PRESS, "snap", -9, 3, 0, (-2, -18, 0), 0.05, right=(on(0, *key_at), ahead), li=J((14, 0, -7)))
    stand(PRESS + 0.2, "smooth", -7, 1, 0, (0, -14, 0), 0.04, right=(on(0, key_at[0], key_at[1]) + np.array([0, 0, 0.25]), ahead),
          li=J((14, 0, -7)))
    # the eyes go to the shelf; the face follows the bar out
    stand(0.95, "smooth", -11, -2, 1, (4, 8, 3), 0.08, right=(on(0, 1.3, 3.9), ahead), li=J((14, 0, -7)))
    stand(B + 0.1, "smooth", -12, -2, 1, (5, 8, 3), 0.1, right=(on(0, 1.3, 3.9), ahead), li=J((14, 0, -7)))
    stand(STUCK, "smooth", -14, -2, 1, (7, 9, 3), 0.12, right=(on(0, 1.3, 3.9), ahead), li=J((14, 0, -7)))
    stand(STUCK + 0.14, "out", -9, 0, -2, (2, 6, -5), 0.05, right=(on(0, 1.3, 3.9), ahead), li=J((14, 0, -7)))
    stand(C, "smooth", -8, 0, -2, (3, 4, -4), 0.05, right=(on(0, 1.3, 3.9), ahead), li=J((14, 0, -7)))
    # C: both hands on it and the whole weight behind them
    hold = lambda t: dict(right=(Machine.at(t, (1.5, 3.7, 0.5)), ahead), left=(Machine.at(t, (-1.5, 3.7, 0.5)), ahead))  # noqa: E731
    stand(2.62, "out", -2, 0, 0, (4, 0, 0), 0.22, **hold(2.62))
    for t0, lean, turn, nod, down in ((2.8, -21, 6, 12, 0.16), (3.0, -3, -4, -8, 0.3), (3.2, -24, -7, 14, 0.18), (3.42, 0, 5, -10, 0.34),
                                      (3.62, -21, 4, 12, 0.18), (3.82, -9, 0, -4, 0.12)):
        stand(t0, "smooth", lean, turn, 0, (nod, -turn, 0), down, **hold(t0))
    # nothing. The forehead goes against the window
    stand(3.98, "in", -17, 0, 0, (-16, 0, 0), 0.1, right=(on(3.98, 1.45, 3.2), ahead), left=(on(3.98, -1.45, 3.2), ahead))
    stand(D - 0.02, "smooth", -16, 0, 0, (-17, 0, 0), 0.12, r=J((30, 0, 5)), li=J((30, 0, -5)))
    # D: off they go, sulking
    stand(D + 0.34, "smooth", -8, 8, 0, (-7, 6, 0), 0.04, r=J((4, 0, 5)), li=J((4, 0, -5)))
    stand(4.95, "smooth", -9, 0, 0, (-3, 0, 0), 0.04)
    stand(HEARD - 0.04, "smooth", -8, 0, 0, (-2, 0, 0), 0.04)
    # ...it drops. A stop, the head first, then all of them
    stand(HEARD + 0.12, "out", 2, 0, 0, (10, 0, 0), 0.0, r=J((14, 0, 14)), li=J((14, 0, -14)))
    stand(HEARD + 0.3, "out", -2, 12, 0, (4, 42, 0), 0.0, r=J((20, 0, 16)), li=J((10, 0, -16)))
    stand(E - 0.12, "smooth", -13, 6, 0, (4, 10, 0), 0.2, r=J((42, 0, 10)), li=J((-12, 0, -4)))
    stand(E - 0.02, "smooth", -17, 4, 0, (6, 6, 0), 0.24, r=J((56, 0, 8)), li=J((-18, 0, -4)))

    # E: on their knees at the flap
    def kneel(t, how, lean, turn=0.0, neck=(0, 0, 0), right=None, left=None, r=J((20, 0, 6)), li=J((20, 0, -6)), way=ahead):
        fold = -84.0 - (lean + 8.0)
        joints = dict(root=(lean, turn, 0), rHip=J((fold, 0, 2), (0, 0.15, 0.3)), lHip=J((fold, 0, -2), (0, 0.15, 0.3)))
        off = tuple(posekit.on_floor(joints))
        x, z, yaw = path(t)
        arms = [free if goal is None else body_reach(side, joints, off, local_of((x, z), yaw, tuple(goal)), way)
                for side, goal, free in ((1, right, r), (-1, left, li))]
        m.key(t, how, offset=off, neck=neck, rShoulder=arms[0], lShoulder=arms[1], **joints)

    flap = Machine.at(GRAB, (-0.35, 1.35, 0.62))
    kneel(E, "smooth", -17, 14, (-2, 0, 0), right=flap + np.array([0.5, 0.3, 0.9]), li=J((-28, 0, -10)))
    kneel(GRAB - 0.06, "out", -29, 24, (4, -14, 0), right=flap, li=J((-28, 0, -10)))
    kneel(GRAB + 0.08, "smooth", -30, 24, (2, -14, 0), right=flap, li=J((-28, 0, -10)))
    kneel(FOOT, "snap", -8, 10, (4, 14, 4), right=(-0.15, 2.75, 0.95), li=J((-28, 0, -10)), way=(-0.2, 0.75, -0.65))  # ...out it comes
    kneel(FOOT + 0.16, "smooth", -4, 10, (0, 14, 5), right=(-0.1, 2.95, 0.9), li=J((-28, 0, -10)), way=(-0.2, 0.8, -0.6))
    kneel(F - 0.05, "smooth", -3, 6, (8, 8, 2), right=(-0.05, 2.9, 0.95), li=J((-28, 0, -10)), way=(-0.2, 0.8, -0.6))
    # F: something is over them
    kneel(F + 0.1, "smooth", 2, 0, (22, 0, 0), right=(0.65, 3.0, 1.45), li=J((10, 0, -22)), way=(-0.2, 0.8, -0.6))
    kneel(F + 0.34, "out", 8, 0, (31, 0, -3), right=(0.95, 3.1, 1.4), li=J((70, 0, -30)), way=(0.0, 0.8, -0.6))
    kneel(G - 0.02, "in", 14, 0, (33, 0, -3), r=J((128, 0, 14)), li=J((132, 0, -18)))

    # G: up and back, too late: the machine lays them down
    def lying(t, how, deg, neck, right, left):
        root = (deg, 0.0, 0.0)
        sole = posekit.rx(deg) @ np.array([0.0, -3.0, 0.0]) + np.array([0.0, 3.0, 0.0])
        up = 0.5 * math.sin(math.radians(deg))  # (they turn over their heels)
        m.key(t, how, offset=(0.0, float(up - sole[1]), float(-sole[2])), root=root, neck=neck, rHip=J((0, 0, 3)), lHip=J((0, 0, -4)),
              rShoulder=right, lShoulder=left)

    t = G
    while t < HIT - 1e-6:
        u = (t - G) / (HIT - G)
        lying(round(t, 4), "linear", laid(t), (24 - 40 * u, 0, 0), J((140 + 25 * u, 0, 10 + 4 * u)), J((140 + 10 * u, 0, -14 - 45 * u)))
        t += 1 / 30
    flung = J((178, 0, -62))  # (out to the side along the floor)
    lying(HIT, "linear", 90, (-16, 0, 0), J((165, 0, 14)), flung)
    lying(HIT + 0.1, "out", 90, (-2, 0, 4), J((172, 0, 16)), flung)
    lying(ARM_UP - 0.2, "smooth", 90, (0, 0, 6), J((172, 0, 16)), flung)
    # one arm stands up out of it, with the bar; then nobody is holding it up
    lying(ARM_UP, "out", 90, (0, 0, 6), J((84, 0, 2)), flung)
    lying(ARM_UP + 0.14, "smooth", 90, (0, 0, 6), J((92, 0, -4)), flung)
    lying(ARM_UP + 0.34, "smooth", 90, (0, 0, 6), J((89, 0, 5)), flung)
    lying(ARM_DOWN - 0.26, "smooth", 90, (0, 0, 7), J((93, 0, 2)), flung)
    lying(ARM_DOWN, "in", 90, (0, 0, 10), J((176, 0, 26)), flung)
    lying(ARM_DOWN + 0.1, "out", 90, (0, 0, 13), J((170, 0, 27)), flung)
    lying(ARM_DOWN + 0.2, "in", 90, (0, 0, 14), J((177, 0, 28)), flung)
    lying(LENGTH, "smooth", 90, (0, 0, 14), J((177, 0, 28)), flung)

    m.plant(0.0, E - 0.02)
    walking(m, D + 0.35, HEARD, blend=0.2, speed=3.6, arms=0.7)
    alive(m, 0.5, seed=5, t0=0.0, t1=C)
    return m


def machine_path(shot):
    vendor = shot.prop("SnackVendor")
    middle = np.array([0.0, 0.0, -DEPTH / 2])
    for i in range(int(LENGTH * 30) + 1):
        t = round(i / 30, 4)
        turn, place = Machine.frame(t)
        vendor.at(t, w(*(turn @ middle + place)), posekit.euler(turn @ posekit.ry(180)), "linear")


def bar_path(shot, m):
    """The bar: out of its spiral and stuck, shaken, dropped, held, let go."""
    shelf = shot.prop("ChocolateBar", show=(0.0, E), scale=0.78)
    held = shot.prop("ChocolateBar", show=(E, LENGTH), scale=1.15)
    lip = np.array([-0.35, 1.3, 0.12])  # in the flap, half out
    lip_turn = posekit.rx(62) @ posekit.rz(18)

    def on_shelf(t):
        out = curve([(1.45, 0.0), (1.72, 0.06), (1.82, 0.06), (STUCK, 0.13)], t)
        tip = curve([(1.72, 0.0), (STUCK, 17.0, "in"), (STUCK + 0.1, 12.0), (STUCK + 0.2, 15.0)], t)
        jig = 5.0 * math.sin(t * 41) * ease((t - 2.62) / 0.1) * (1 - ease((t - 3.8) / 0.3))
        p = np.array(BAR) + np.array([0.0, 0.0, out])
        if t > CLUNK - 0.3:  # it lets go of the shelf by itself
            u = min(1.0, max(0.0, (t - (CLUNK - 0.3)) / 0.3))
            p = p * (1 - u) + lip * u
            p[1] = BAR[1] + (lip[1] - BAR[1]) * u * u
            p[2] += 0.18 * math.sin(math.pi * min(1.0, u * 1.2))
            turn = posekit.rx(15 + 47 * u + 320 * u * (1 - u)) @ posekit.rz(18 * u)
        else:
            turn = posekit.rx(tip) @ posekit.rz(jig)
        return p, turn

    def fist(t):
        """The right arm in the laundry's frame, as a turn and a place."""
        pose, off = m.sample(t)
        arm = posekit.fk({j: J(v[:3], v[3:]) for j, v in pose.items()}, off)["Right Arm"]
        x, z, yaw = path(t)
        r = posekit.ry(yaw)
        return r @ arm[:3, :3], r @ arm[:3, 3] + np.array([x, 0.0, z])

    # (out of the fist's end, slanting: under the arm, turned round the wrist to be over it once they lie on their backs)
    grip, grip_turn = np.array([0.0, -1.2, -0.6]), posekit.rx(-130)
    wrist = [(G, 0.0), (HIT - 0.06, 180.0), (ARM_UP - 0.2, 180.0), (ARM_UP, 270.0), (ARM_DOWN - 0.26, 270.0), (ARM_DOWN - 0.05, 180.0)]
    n = int(LENGTH * 30)
    gone = None
    for i in range(n + 1):
        t = round(i / 30, 4)
        if t <= E + 0.01:
            p, turn = on_shelf(t)
            frame, place = Machine.frame(t)
            shelf.at(t, w(*(frame @ p + place)), posekit.euler(frame @ turn), "linear")
        if t < E - 0.01:
            continue
        frame, place = Machine.frame(t)
        if t < GRAB:
            p, turn = frame @ lip + place, frame @ lip_turn
        else:
            r, at = fist(t)
            r = r @ posekit.ry(curve(wrist, t))
            p, turn = r @ grip + at, r @ grip_turn
            u = ease((t - GRAB) / 0.12)
            if u < 1:
                p = (frame @ lip + place) * (1 - u) + p * u
                turn = turn if u > 0.5 else frame @ lip_turn
        if t >= ARM_DOWN:  # the hand opens: it slides a little way over the tiles
            if gone is None:
                gone = p.copy()
            u = 1 - (1 - min(1.0, (t - ARM_DOWN) / 0.5)) ** 2
            p = np.array([gone[0] - 0.15 * u, 0.09, gone[2] + 0.7 * u])
            turn = posekit.ry(30 + 70 * u) @ posekit.rx(90)
        held.at(t, w(*p), posekit.euler(turn), "linear")


def make():
    shot = Shot("DeathAccident", "Sets", LENGTH, note="A death by the Manual: the accident, a stuck chocolate bar in a coin laundry.")
    shot.room = (OX - 8.0, OZ - 3.8, OX + 10.4, OZ + 13.0, 10.4)
    m = victim()
    m.build()
    me = shot.actor("victim", m)
    last = None
    for i in range(int(LENGTH * 15) + 1):
        t = round(i / 15, 4)
        v = path(t)
        if last is None or v != last or any(abs(t - k) < 0.08 for k in (C, E, G)):
            me.mark(t, w(v[0], 0, v[1]), v[2], "linear")
        last = v
    for cut in (C, E, G):  # (they are somewhere else after the cut)
        a, b = path(cut - 0.002), path(cut)
        me.mark(cut - 0.002, w(a[0], 0, a[1]), a[2], "linear")
        me.mark(cut, w(b[0], 0, b[1]), b[2], "linear")
    footwork.apply(shot)
    machine_path(shot)
    bar_path(shot, m)

    framing.dolly(shot, 0.0, B, w(-1.75, 4.05, 0.12), w(-1.6, 4.15, 0.16), w(0.3, 4.35, 1.9), w(0.2, 4.4, 1.8), fov0=60, fov1=56, shake=0.5,
                  seed=1, cut=False)
    framing.dolly(shot, B, C, w(-2.3, 4.75, 1.45), w(-1.9, 4.65, 1.2), w(-0.45, 4.35, -0.1), w(-0.5, 4.32, -0.1), fov0=42, fov1=38, shake=0.4, seed=2)
    framing.dolly(shot, C, D, w(4.7, 4.3, 12.0), w(4.5, 4.2, 11.0), w(0.1, 3.4, 0.0), w(0.0, 3.4, 0.3), fov0=46, fov1=42, shake=1.4, seed=3)
    framing.dolly(shot, D, E, w(1.7, 4.1, 10.6), w(1.3, 4.1, 10.0), w(-0.3, 3.7, 2.0), w(-0.5, 3.6, 2.0), fov0=42, fov1=39, shake=0.5, seed=4)
    framing.dolly(shot, E, F, w(-3.0, 1.5, 0.75), w(-2.9, 1.8, 0.6), w(0.1, 1.95, 1.35), w(0.2, 2.5, 1.4), fov0=60, fov1=62, shake=0.6, seed=5)
    n = 10
    shot.subjects.append((F, G, None, True))
    for i in range(n + 1):  # riding the top of the machine down
        t = F + (G - F) * i / n
        eye = Machine.at(t, (0.35, 6.7, 0.3))
        shot.cam(t, w(*eye), w(0.0, 3.5 - 0.3 * i / n, KNEEL + 0.15), fov=52 + 8 * ease(i / n), roll=-5 + 9 * i / n, ease="linear", cut=i == 0)
    framing.dolly(shot, G, LENGTH, w(3.7, 1.25, 12.4), w(4.3, 4.3, 11.9), w(0.9, 2.3, 5.5), w(2.9, 0.1, 7.9), fov0=50, fov1=46, shake=0.5, seed=6)

    shot.grade = (0.14, 0.0, -0.05, (226, 226, 255))
    # the machine's own light on the face (cold, from its window), the pink of the sign from the street behind, a lift for the room
    # (tuned in the game on Bot5: the lamp stands well in front of the face, on the camera's side, or it only grazes it)
    shot.light("point", w(-1.0, 4.7, 0.45), color=(226, 238, 255), brightness=5.5, range=8, shadows=False, show=(0.0, C))
    shot.light("point", w(-0.4, 5.6, 0.9), color=(226, 238, 255), brightness=1.3, range=8, shadows=False, show=(C, D + 0.3))
    shot.light("point", w(-1.3, 2.1, 0.8), color=(226, 238, 255), brightness=3.4, range=8, shadows=False, show=(E, G))
    shot.light("spot", w(-2.5, 8.8, 11.6), w(-0.5, 2.5, 3.5), color=(255, 120, 186), brightness=4.5, range=18, angle=60)
    shot.light("spot", w(3.4, 9.6, 7.6), w(0.0, 2.2, 3.4), color=(220, 232, 255), brightness=2.6, range=18, angle=64)
    shot.light("point", w(2.2, 3.6, 9.8), color=(236, 226, 244), brightness=1.3, range=9, shadows=False, show=(D, LENGTH))

    shot.event(PRESS - 0.02, "sfx", slot="machineButton")
    shot.event(1.42, "sfx", slot="machineTurn")
    shot.event(2.72, "sfx", slot="machineShake")
    shot.event(3.24, "sfx", slot="machineShake")
    shot.event(3.97, "sfx", slot="gameThrow")
    shot.event(CLUNK - 0.02, "sfx", slot="machineDrop")
    shot.event(FOOT - 0.05, "sfx", slot="machineCreak")
    shot.event(HIT - 0.03, "sfx", slot="machineCrash")
    shot.event(HIT - 0.01, "sfx", slot="bodyFall")
    shot.event(HIT, "fx", name="shake", strength=0.9, dur=0.5)
    for x in (-2.0, 2.0):
        shot.event(HIT, "fx", name="burst", pos=list(w(x, 0.4, 6.6)), r=150, g=146, b=150, amount=14)
    shot.event(ARM_DOWN - 0.01, "sfx", slot="uiHover")
    shot.event(DONE, "sfx", slot="laundryDone")
    shot.event(ARM_UP + 0.35, "card", key="death", dur=LENGTH - ARM_UP - 0.35)
    return shot


shot = make()
