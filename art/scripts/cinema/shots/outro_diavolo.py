"""The Coven wins (everyone, at the end of a match, in the war room: Presenters/Outro): the shot OutroDiavolo. Plan 09
(docs/handoff/plans-2026-11-30), the owner's mark of 2026-12-22: Redo. Reference: art/refs/cinema/OutroDiavolo.toml.

What it is about: the harmless one with the bad leg walks out while the detective is still reading the board. Told in the
first frame (both of them are in it); the detective is always one shot behind us. The one strike is the cup on the floor.

A 0.0-3.0    The board, a cup, the detective's back. Far behind them somebody limps for the door.
B 3.0-5.6    The feet: the right one turned in and dragged. It turns out straight. One clean step, heel and toe. Then a stride.
C 5.6-6.6    The detective's face: the eyes have stopped on something.
D 6.6-7.6    The floor: the cup comes down past the lens. Far off, the stride goes by.
E 7.6-9.8    Ahead of them as they come: the back straightens, the hand lets go, the chin comes up. The lamps go out behind.
F 9.8-11.6   Behind the detective: they have turned. Across the room, at the door, someone is looking back.
G 11.6-14.8  At the door, over the shoulder. The name. The last lamp.

Who is the detective: Ace when Ace is at the table, else whoever of the Bureau still stands (RoundService)."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import footwork, framing
from cinema.acting import alive, soft
from cinema.footwork import _leg
from cinema.shot import Shot, euler_rotation
from cinema.shots.arrest import body, seat, world
from motion import Motion

LENGTH = 14.8
FEET, FACE, FLOOR, AHEAD, TURN, NAME = 3.0, 5.6, 6.6, 7.6, 9.8, 11.6
WAY = -25.3  # the line they walk (z), between the chairs and the screen's wall
EASTWARD = -90.0
HEAL = (3.9, 4.75)  # the foot turns out straight
SLIP = 6.42  # the cup leaves the hand
LAND = 7.0
BACK = -6.0  # (the feet are watched from between two chairs)
BOARD = (24.7, 3.2)  # where the detective stands
DOOR = (26.6, -23.4)


def smooth(t, a, b):
    u = np.clip((np.asarray(t, float) - a) / (b - a), 0.0, 1.0)
    return u * u * (3 - 2 * u)


# ---- the one who leaves: their walk is worked out foot by foot ------------------------------------------------------------


def limp_at(t):
    return 1.0 - smooth(t, *HEAL)


def travel():
    """(times, x) of the walk along WAY, 30 a second. After the feet the cuts let it start again where the shot wants it."""
    t = np.arange(0.0, TURN + 1e-6, 1 / 30)
    v = 2.1 + (4.7 - 2.1) * smooth(t, 4.2, 5.1)
    x = -14.0 + np.cumsum(np.concatenate([[0.0], v[:-1]])) / 30
    return t, x


def walk(m):
    """Keys the legs, the hips and the spine 15 times a second from planted feet (a dragged foot slides; a planted one never)."""
    t, x = travel()
    lm = limp_at(t)
    stride = 3.6 - 1.2 * lm  # studs one full cycle (two steps) covers
    dist = np.gradient(x, t)
    phase = np.cumsum(np.concatenate([[0.0], (dist / stride)[:-1]])) / 30 + 0.2

    def when(p):
        return float(np.interp(p, phase, t))

    def mix(a, b, at):
        k = float(np.interp(at, t, lm))
        return a * k + b * (1 - k)

    def foot(side):
        # (lift, land, how far ahead of the body it lands, in cycles; limping | striding)
        limp, clean = ((0.45, 1.0, 0.10), (0.55, 1.05, 0.27)) if side > 0 else ((0.08, 0.42, 0.36), (0.05, 0.55, 0.27))
        plan = []
        for n in range(-1, int(phase[-1]) + 2):
            mid = when(n + 0.5)
            up, down = when(n + mix(limp[0], clean[0], mid)), when(n + mix(limp[1], clean[1], mid))
            if down <= up:
                continue
            reach = mix(limp[2], clean[2], down) * float(np.interp(down, t, stride))
            plan.append((up, down, float(np.interp(down, t, x)) + reach))
        rows = []
        for i, now in enumerate(t):
            done = [p for p in plan if p[1] <= now]
            here = done[-1][2] if done else float(x[i]) - 0.3
            air = next((p for p in plan if p[0] < now < p[1]), None)
            y = 0.0
            swing = 0.0
            if air:
                u = (now - air[0]) / (air[1] - air[0])
                k = lm[i]
                e = u * u * (3 - 2 * u)
                here = here + (air[2] - here) * e
                y = math.sin(math.pi * u) * (0.02 if side > 0 else 0.16) * k + math.sin(math.pi * u) * 0.34 * (1 - k)
                swing = math.sin(math.pi * u) * (1 - k)
            rows.append((here - float(x[i]), y, swing))
        return rows

    feet = {1: foot(1), -1: foot(-1)}
    up_straight = smooth(t, AHEAD + 0.1, AHEAD + 1.5)  # the back comes up out of the stoop, in shot E
    for i in range(0, len(t), 2):
        k = float(lm[i])
        # over the bad leg the body dips and rolls to it
        weight = 0.5 + 0.5 * math.cos(2 * math.pi * (phase[i] - 0.26))
        stoop = 17 * k + 12 * (1 - k) * (1 - up_straight[i])
        lean = -(stoop + 2.0 + 2.5 * (1 - k))
        roll = -6.5 * k * weight + 0.6 * (1 - k) * math.sin(2 * math.pi * phase[i])
        turn = 5.0 * k * weight + 5.0 * (1 - k) * math.sin(2 * math.pi * phase[i])
        bob = -0.1 - 0.16 * k * weight - 0.07 * (1 - k) * math.cos(4 * math.pi * (phase[i] - 0.15))
        joints, off = body(lean, turn, roll, bob)
        keys = {}
        for side, name in ((1, "rHip"), (-1, "lHip")):
            rel, y, swing = feet[side][i]
            yaw = (38.0 if side > 0 else 6.0) * k + (-4.0 * side) * (1 - k)
            pitch = math.degrees(math.atan2(rel, 2.0)) * (0.86 if k < 0.5 else 0.7)
            keys[name] = _leg(side, (side * (0.5 + 0.12 * k), y + 0.42 * abs(math.sin(math.radians(pitch))), -rel), yaw, joints["root"], off, pitch, 0.0)
        m.key(round(float(t[i]), 4), "linear", offset=off, root=joints["root"],
              **{n: J(tuple(v[:3]), tuple(v[3:])) for n, v in keys.items()})
    return t, x


def leaver():
    m = Motion("OutroDiavolo_hand", LENGTH, note="The Coven wins: the one with the bad leg walks out of it.")
    t, x = walk(m)
    # the bad side's hand held curled at the belt; the other hangs. Then it is let go, and both swing
    curled, hang = J((58, 0, -34), (-0.1, 0, -0.15)), J((6, 0, 5))
    m.key(0.0, neck=(-14, 6, -4), rShoulder=curled, lShoulder=hang)
    for i in range(1, 9):
        m.key(i * 0.6, "smooth", neck=(-14 + 2 * (i % 2), 5 - 9 * (i % 3 == 1), -4), rShoulder=J((58 + 3 * (i % 2), 0, -34), (-0.1, 0, -0.15)), lShoulder=J((6 + 7 * (i % 2), 0, 5)))
    m.key(AHEAD + 0.35, "smooth", neck=(-16, 0, -2), rShoulder=curled, lShoulder=J((-12, 0, 5)))
    m.key(AHEAD + 0.75, "smooth", neck=(-10, 0, 0), rShoulder=J((40, 0, 12)), lShoulder=J((14, 0, 6)))  # the hand let go, shaken out
    m.key(AHEAD + 1.2, "smooth", neck=(-2, 14, 12), rShoulder=J((-14, 0, 7)), lShoulder=J((18, 0, 6)))  # the neck rolled loose
    m.key(AHEAD + 1.65, "smooth", neck=(9, -4, 0), rShoulder=J((20, 0, 5)), lShoulder=J((-16, 0, 6)))
    m.key(TURN - 0.02, "smooth", neck=(8, 0, 0), rShoulder=J((-10, 0, 5)), lShoulder=J((14, 0, 6)))
    # at the door: their back to us, then the head comes round over the right shoulder
    m.key(TURN + 0.001, "linear", offset=(0, 0, 0), root=(0, 0, 0), neck=(2, 0, 0), rHip=J((2, 0, 3)), lHip=J((-2, 0, -3)), rShoulder=J((2, 0, 9)), lShoulder=J((2, 0, -9)))
    m.key(TURN + 0.45, "smooth", root=(0, 0, 0), neck=(2, 0, 0))
    m.key(TURN + 1.0, "smooth", root=(0, -12, 0), neck=(-2, -62, 0))
    m.key(NAME + 0.25, "smooth", root=(0, -13, 0), neck=(-3, -66, 0), rShoulder=J((2, 0, 4)), lShoulder=J((2, 0, -4)))
    m.key(NAME + 0.75, "smooth", root=(1, -22, 1), neck=(-9, -76, 5), rShoulder=J((-6, 0, 5)), lShoulder=J((5, 0, -4)))
    m.key(LENGTH, "smooth", root=(1, -24, 1), neck=(-11, -77, 7), rShoulder=J((-6, 0, 5)), lShoulder=J((5, 0, -4)))
    alive(m, 0.5, seed=4, t0=TURN + 0.2, t1=LENGTH)
    return m, t, x


# ---- the detective ----------------------------------------------------------------------------------------------------------


def detective():
    m = Motion("OutroDiavolo_ace", LENGTH, note="The Coven wins: the one still reading the board.")
    cup, pocket = J((66, 0, -16), (-0.05, 0, -0.1)), J((14, 0, 10), (0.1, 0, 0))

    def key(t, ease, lean, turn=0.0, roll=0.0, neck=(0, 0, 0), r=cup, left=pocket, up=0.0):
        joints, off = body(lean, turn, roll, up)
        m.key(t, ease, offset=off, neck=neck, rShoulder=r, lShoulder=left, **joints)

    key(0.0, "smooth", -2, 6, 1, neck=(10, 20, 3))
    key(0.7, "smooth", -2, 6, 1, neck=(12, 22, 3))
    key(1.15, "smooth", -3, 0, 0, neck=(6, -8, 0))
    key(1.9, "smooth", -3, 0, 0, neck=(5, -10, 0), r=J((84, 0, -20), (-0.05, 0.05, -0.1)))  # a sip on the way
    key(2.5, "smooth", -3, -6, -1, neck=(14, -24, -3))
    key(3.2, "smooth", -3, -6, -1, neck=(15, -26, -3))
    # the eyes go back to something and stop
    key(FACE, "smooth", -5, -2, 0, neck=(2, -12, 0))
    key(5.95, "out", -7, 2, 0, neck=(6, 13, 2))
    key(6.2, "smooth", -7, 2, 0, neck=(7, 14, 2))
    key(6.4, "out", -4, 2, 0, neck=(12, 12, 0))
    key(SLIP + 0.1, "smooth", -3, 2, 0, neck=(13, 11, 0), r=J((58, 0, 0)))
    key(LAND + 0.1, "smooth", -2, 1, 0, neck=(14, 8, 0), r=J((40, 0, 3)))
    # the turn: the head, then the shoulders, then two steps of it, and nothing to run at
    key(TURN - 0.2, "smooth", -2, 0, 0, neck=(6, 4, 0), r=J((18, 0, 4)))
    key(TURN + 0.12, "out", -6, 12, 0, neck=(0, 48, 0), r=J((26, 0, 14)), left=J((20, 0, -14)))
    key(TURN + 0.5, "smooth", -14, 6, 0, neck=(6, 14, 0), r=J((-24, 0, 12)), left=J((34, 0, -10)))
    key(TURN + 0.95, "smooth", -12, -4, 0, neck=(6, 4, 0), r=J((30, 0, 10)), left=J((-18, 0, -12)))
    key(TURN + 1.3, "out", 3, 0, 0, neck=(-4, 0, 0), r=J((14, 0, 14)), left=J((10, 0, -14)))
    key(TURN + 1.7, "smooth", -3, 0, 0, neck=(2, 0, 0), r=J((6, 0, 8)), left=J((5, 0, -8)))
    key(LENGTH, "smooth", -3, 0, 0, neck=(2, 0, 0), r=J((6, 0, 8)), left=J((5, 0, -8)))
    m.plant(0.0, None, stance=0.14)
    soft(m, head=3.4, arms=4.0, head_damp=0.68, arm_damp=0.66)
    alive(m, 0.6, seed=9, t0=0.0, t1=SLIP)
    return m


def beaten(i):
    """The rest of the table: it is over, and nobody is looking at anybody."""
    m = Motion(f"OutroDiavolo_seat{i + 1}", LENGTH, note="The Coven wins: someone at the table.")
    legs = dict(rHip=J((52, 0, 6)), lHip=J((50, 0, -6)))
    kinds = [
        (dict(root=(-26, 0, 0), neck=(-26, 0, 0)), dict(rShoulder=J((52, 0, -10)), lShoulder=J((52, 0, 10)))),
        (dict(root=(10, 0, 3), neck=(20, 8, 0)), dict(rShoulder=J((12, 0, 8)), lShoulder=J((12, 0, -8)))),
        (dict(root=(-16, 8, -3), neck=(-20, 18, -6)), dict(rShoulder=J((30, 0, -4)), lShoulder=J((66, 0, 14)))),
    ]
    base, arms = kinds[i % 3]
    m.key(0.0, **base, **legs, **arms)
    m.key(LENGTH, **base, **legs, **arms)
    return alive(m, 0.6, seed=20 + i)


# ---- the scene --------------------------------------------------------------------------------------------------------------


def make():
    shot = Shot("OutroDiavolo", "Meeting", LENGTH, note="The Coven wins: the limp, the cup, the door.")
    shot.room = (-29.0, -29.0, 29.0, 29.0, 17.0)

    m, t, x = leaver()
    hand = shot.actor("hand", m)
    # where the cuts want them: through B as it is walked, past far off in D, coming on in E
    at_x = lambda when: float(np.interp(when, t, x))  # noqa: E731
    parts = [(0.0, FEET, 33.0), (FEET, FACE, BACK), (FACE, AHEAD, 17.0 - at_x(FLOOR)), (AHEAD, TURN, 3.0 - at_x(AHEAD))]
    for t0, t1, dx in parts:
        inside = [float(v) for v in t[::2] if t0 + 0.01 < v < t1 - 0.01]
        for when in [t0, *inside, t1 - 0.001]:
            hand.mark(round(when, 4), (at_x(when) + dx, 0, WAY), EASTWARD, "linear")
    hand.mark(TURN, (DOOR[0], 0, DOOR[1]), EASTWARD, "linear").mark(LENGTH, (DOOR[0], 0, DOOR[1]), EASTWARD)
    m.build()

    ace = shot.actor("witness", detective())
    ace.mark(0.0, (BOARD[0], 0, BOARD[1]), EASTWARD).mark(TURN - 0.05, (BOARD[0], 0, BOARD[1]), EASTWARD)
    ace.mark(TURN + 0.4, (BOARD[0] - 0.2, 0, BOARD[1] - 0.9), -6, "in").mark(TURN + 1.3, (BOARD[0] - 0.2, 0, BOARD[1] - 4.4), 0, "out")
    ace.mark(LENGTH, (BOARD[0] - 0.2, 0, BOARD[1] - 4.4), 0)
    ace.motion.build()

    for i, k in enumerate((9, 8, 10, 0, 11, 1, 7, 2, 6, 4)):
        sx, sz, yaw = seat(k)
        s = beaten(i)
        s.build()
        shot.actor(f"everyone:{i + 1}", s).mark(0.0, (sx, 0, sz), yaw)
    footwork.apply(shot, skip=("hand",))

    # the cup: in the fist, out of it, down past the lens, over on its side and round
    cup = shot.prop("Teacup", show=(0.0, LENGTH), scale=1.15)
    clock = 0.0
    while clock < SLIP:
        cup.at(round(clock, 4), tuple(world(ace, clock, "Right Arm", (0.0, -1.12, -0.35))), (0, 0, 0), "linear")
        clock += 1 / 20
    a = world(ace, SLIP, "Right Arm", (0.0, -1.12, -0.35))
    floor = np.array([23.3, 0.3, 4.1])
    for i in range(0, 11):
        u = i / 10
        p = a * (1 - u) + floor * u
        p[1] = a[1] + (floor[1] - a[1]) * u * u
        cup.at(round(SLIP + (LAND - SLIP) * u, 4), tuple(p), posekit.euler(euler_rotation(12 * u, 0, 100 * u)), "linear")
    for i in range(1, 31):
        dt = 1.5 * i / 30
        hop = abs(0.55 * math.sin(math.pi * dt / 0.26)) if dt < 0.26 else (0.16 * math.sin(math.pi * (dt - 0.26) / 0.16) if dt < 0.42 else 0.0)
        spin = 210 * (1 - math.exp(-2.4 * dt))
        p = floor + np.array([-0.5 * (1 - math.exp(-3 * dt)), hop, 0.35 * (1 - math.exp(-3 * dt))])
        cup.at(round(LAND + dt, 4), tuple(p), posekit.euler(posekit.ry(spin) @ euler_rotation(0, 0, 112)), "linear")

    # ---- the cameras ----
    framing.dolly(shot, 0.0, FEET, (22.2, 6.3, 11.6), (22.4, 6.1, 10.4), (23.4, 4.0, -12.0), (23.7, 4.0, -12.0), fov0=30, fov1=28, shake=0.6, seed=1, cut=False)
    for i in range(0, 14):
        tt = FEET + (FACE - FEET) * i / 13
        hx = BACK + float(np.interp(tt, t, x))
        shot.cam(round(tt, 4), (hx + 1.4 - 0.9 * i / 13, 1.0, WAY + 5.0), (hx + 0.5, 1.25, WAY), 39, ease="linear", cut=i == 0)
    framing.dolly(shot, FACE, FLOOR, (28.6, 4.9, 2.1), (28.2, 4.9, 2.3), (24.7, 4.6, 3.2), (24.7, 4.55, 3.2), fov0=32, fov1=28, shake=0.7, seed=3)
    framing.dolly(shot, FLOOR, AHEAD, (22.2, 0.75, 8.6), (22.1, 0.7, 8.4), (22.8, 1.9, -10.0), (22.7, 1.8, -10.0), fov0=42, fov1=40, shake=0.5, seed=4)
    for i in range(0, 12):
        tt = AHEAD + (TURN - AHEAD) * i / 11
        hx = 3.0 - float(np.interp(AHEAD, t, x)) + float(np.interp(tt, t, x))
        shot.cam(round(tt, 4), (hx + 8.2 - 1.6 * i / 11, 3.0, WAY + 1.5 - 0.6 * i / 11), (hx, 3.9 + 0.35 * i / 11, WAY), 38, ease="linear", cut=i == 0)
    framing.dolly(shot, TURN, NAME, (27.3, 5.4, 9.8), (27.5, 5.3, 6.6), (25.9, 3.9, -12.0), (26.1, 3.9, -14.0), fov0=30, fov1=27, shake=0.8, seed=6)
    framing.dolly(shot, NAME, LENGTH, (22.6, 4.3, -18.4), (23.2, 4.35, -19.0), (26.7, 4.35, -23.4), (26.6, 4.4, -23.3), fov0=36, fov1=32, shake=0.4, seed=7)

    # ---- light: the board's lamp, the screen's cold behind the walk, four lamps that go out one by one, the door's red ----
    shot.grade = (0.2, -0.02, 0.0, (240, 238, 248))
    shot.light("spot", (23.6, 12.5, 6.2), (26.5, 4.4, 2.6), color=(255, 226, 186), brightness=4.5, range=26, angle=66, show=(0.0, TURN))
    shot.light("spot", (28.6, 6.6, 0.6), (24.6, 4.4, 3.2), color=(255, 232, 204), brightness=3.2, range=15, angle=70, shadows=False, show=(FACE, FLOOR))
    shot.light("spot", (0.0, 9.0, -28.8), (0.0, 0.6, -20.0), color=(170, 200, 255), brightness=3.6, range=28, angle=130, shadows=False, show=(0.0, AHEAD))
    shot.light("spot", (6.0, 7.0, -17.0), (3.0, 0.6, WAY), color=(255, 226, 190), brightness=1.2, range=22, angle=95, shadows=False, show=(FEET, FACE))
    shot.light("spot", (-9.0, 5.5, -19.6), (-10.5, 0.6, WAY), color=(255, 232, 206), brightness=1.7, range=18, angle=120, shadows=False, show=(FEET, FACE))
    shot.light("spot", (20.0, 12.5, -21.5), (21.0, 2.0, WAY), color=(214, 222, 255), brightness=3.6, range=26, angle=90, shadows=False, show=(0.0, FEET))
    shot.light("spot", (19.5, 12.5, -22.5), (20.0, 1.0, WAY), color=(255, 214, 170), brightness=3.0, range=22, angle=80, shadows=False, show=(FLOOR, AHEAD))
    shot.light("spot", (21.5, 6.0, 8.6), (23.6, 0.0, 3.4), color=(255, 226, 186), brightness=1.3, range=14, angle=80, shadows=False, show=(FLOOR, AHEAD))
    # (the detective's edges, cold, from the far side: a dark head on a dark room was only a hole in it)
    shot.light("spot", (17.6, 8.2, -3.0), (24.8, 4.4, 3.2), color=(176, 202, 255), brightness=5.0, range=18, angle=46, shadows=False, show=(0.0, FEET))
    shot.light("spot", (20.4, 7.4, 6.4), (24.6, 4.4, 3.2), color=(176, 202, 255), brightness=4.0, range=12, angle=52, shadows=False, show=(FACE, FLOOR))
    shot.light("spot", (17.6, 8.2, -3.0), (24.8, 4.4, 3.2), color=(176, 202, 255), brightness=5.0, range=18, angle=46, shadows=False, show=(TURN, NAME))
    for lx, off in ((-8.0, 8.1), (0.0, 8.6), (7.0, 9.1), (14.5, 9.8)):
        shot.light("spot", (lx, 13.0, WAY + 0.4), (lx, 0.0, WAY), color=(255, 214, 170), brightness=4.6, range=22, angle=60, show=(AHEAD, off))
    shot.light("spot", (22.0, 5.4, -21.0), (12.0, 3.8, WAY), color=(255, 74, 62), brightness=2.0, range=26, angle=60, shadows=False, show=(AHEAD, TURN))
    shot.light("spot", (24.4, 10.6, -21.6), (26.6, 2.4, -23.4), color=(255, 206, 170), brightness=4.2, range=20, angle=66, shadows=False, show=(TURN, LENGTH - 0.75))
    shot.light("spot", (25.6, 5.0, -17.6), (26.6, 4.2, -23.4), color=(255, 60, 54), brightness=5.0, range=17, angle=64, shadows=False, show=(TURN, LENGTH - 0.3))
    shot.light("spot", (22.4, 9.0, 5.0), (24.6, 3.6, 0.0), color=(190, 208, 255), brightness=2.0, range=20, angle=70, shadows=False, show=(TURN, NAME))

    # ---- the beats ----
    shot.event(0.0, "fx", name="screen")  # (the room's big screen is off: nothing left to call)
    shot.event(LAND, "sfx", slot="gameWrong")
    shot.event(LAND, "fx", name="shake", strength=0.18, dur=0.2)
    for off in (8.1, 8.6, 9.1):
        shot.event(off, "sfx", slot="holdTick")
    shot.event(NAME + 0.55, "card", key="name", dur=LENGTH - NAME - 0.95)
    shot.event(LENGTH - 0.75, "sfx", slot="holdTick")
    shot.event(LENGTH - 0.3, "fx", name="black")
    return shot


outro_diavolo = make()
