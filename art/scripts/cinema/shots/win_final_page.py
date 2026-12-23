"""The Final Page (the Coven's shop win, WinCuts.finalPage: src/client/Presentation/SceneDeaths/WinFinalPage.luau). Plan 07
(docs/handoff/plans-2026-11-30), the stories: 07-stories-2026-12-23.md. Reference: art/refs/cinema/WinFinalPage.toml.

What it is about: the door is being broken down and there is one line left in the book: they take their time, and write
"everyone at the door".

A 0.0-2.9     Across the desk: somebody writing by candlelight; behind them the door jumps in its frame. They do not look round.
B 2.9-5.0     The page: a full page of names, one line left. The pen begins it. A bang; the pen waits; it goes on.
C 5.0-7.0     The face. A hand goes up to the door behind: one moment.
D 7.0-8.7     Low, from beside the desk: the door comes down flat, and three agents come in over it.
E 8.7-10.0    Across the desk again: still writing; they are running at the chair.
F 10.0-11.3   The page: "Everyone at the door", and the full stop.
G 11.3-13.5   The hand stopped an inch from the shoulder. Nobody moves. Then all three go down. The book is shut.
H 13.5-16.4   The face, one candle. A look over the shoulder at the floor. The candle is blown out.

The study (maps/venues/sets/writer.py): its origin is the floor under them, facing north (-z); the door is 8.2 behind."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, body_reach, kneel, local_of, walking
from cinema.shot import Shot
from maps.venues.sets.plan import WRITER
from motion import Motion

LENGTH = 16.4
B, C, D, E, F, G, H = 2.9, 5.0, 7.0, 8.7, 10.0, 11.3, 13.5
BANGS = (0.95, 2.15, 4.2, 5.55)
KICK, FLAT = 7.2, 7.62
DOT = 10.62
FALLS = (12.02, 12.12, 12.26)
SHUT = 13.05
BLOW = 15.45
OX, OZ = WRITER
TOP, HIP, LEGS = 2.7, 2.15, 52
S = 0.8  # the Manual's scale
BOOK = (0.35, -2.28)
PAGE = (BOOK[0] + 0.015, BOOK[1] - 0.129)  # the middle of its open page (the book lies turned half round)
PAGE_Y = TOP + 0.01 + 0.28
LINE_Z = PAGE[1] - 1.032 + (0.31 + 17 * 0.118) * S  # the last ruled line
TEXT0, TEXT1 = PAGE[0] - 0.758 + 0.36 * S, PAGE[0] - 0.758 + 0.36 * S + 0.86  # where the writing starts, and ends
CANDLES = ((-2.8, -3.35), (2.55, -3.0), (-2.45, -1.95))  # the last one is the one that lives
DOOR_Z = 8.2
QUILL, HOLD_AT, HOLD_ROT = 0.8, np.array([0.02, -1.1, -0.2]), (62.0, 0.0, 8.0)
NIB = -1.26 * QUILL
GRIP_UP = 0.5  # how far above the fist the quill's middle is


def w(x, y, z):
    return (OX + x, y, OZ + z)


def span(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def hold_place():
    r = posekit.rx(HOLD_ROT[0]) @ posekit.ry(HOLD_ROT[1]) @ posekit.rz(HOLD_ROT[2])
    return r, HOLD_AT + r @ np.array([0.0, GRIP_UP, 0.0])


def nib_on(joints, off, goal, d=(-0.3, -0.6, -0.75)):
    """The right arm that puts the quill's nib on `goal` (the forearm's way `d`, or the nearest to it that reaches)."""
    goal = np.array(goal, float)
    r, at = hold_place()
    best = None
    for way in (d, (-0.45, -0.6, -0.65), (-0.2, -0.75, -0.6), (-0.6, -0.55, -0.55), (-0.35, -0.85, -0.4), (-0.1, -0.9, -0.4)):
        fist = goal + np.array([0.2, 0.7, 0.3])
        for _ in range(22):
            arm = body_reach(1, joints, off, tuple(fist), way)
            m = posekit.fk(dict(joints, rShoulder=arm), off)["Right Arm"]
            nib = (m @ np.array([*(at + r @ np.array([0.0, NIB, 0.0])), 1.0]))[:3]
            miss = float(np.linalg.norm(goal - nib))
            if best is None or miss < best[0] - 0.005:
                best = (miss, arm)
            if miss < 0.008:
                break
            fist = fist + (goal - nib) * 0.95
        if best[0] < 0.02:
            break
    if best[0] > 0.03:
        print("[nib] off the page by", round(best[0], 2), "at", [round(float(v), 2) for v in goal])
    return best[1]


def told(t):
    """How much of the last line is written at t."""
    if t < 3.25:
        return 0.0
    if t < BANGS[2]:
        return 0.3 * span(t, 3.25, BANGS[2])
    if t < 4.5:
        return 0.3
    if t < C:
        return 0.3 + 0.12 * span(t, 4.5, C)
    if t < E:
        return 0.42 + 0.23 * span(t, C, E)
    if t < F:
        return 0.65 + 0.13 * span(t, E, F)
    return 0.78 + 0.22 * span(t, F, DOT - 0.16)


def victim():
    m = Motion("WinFinalPage_victim", LENGTH, note="The Final Page: one line left, and the door coming in.")
    rest_l = ((-0.95, TOP + 0.5, -1.5), (0.2, -0.5, -0.85))

    def sit(t, how, lean=-8.0, turn=0.0, roll=0.0, neck=(0, 0, 0), right=None, left=None, nib=None):
        joints = dict(root=(lean, turn, roll), rHip=J((LEGS - lean * 0.5, -turn, 4)), lHip=J((LEGS - lean * 0.5, -turn, -4)))
        off = (0.0, HIP - 2.0, 0.0)
        reach_ = lambda side, g: body_reach(side, joints, off, g[0], g[1]) if isinstance(g, tuple) else g  # noqa: E731
        r = nib_on(joints, off, nib) if nib is not None else reach_(1, right)
        m.key(round(t, 4), how, offset=off, neck=neck, **joints, rShoulder=r, lShoulder=reach_(-1, left or rest_l))

    def nib_at(t, lift=0.0):
        """On the page: the line before the last while A lasts; then the last one, a letter's loop at a time."""
        k = math.sin(t * 19.0)
        if t < B - 0.25:
            u = (t * 0.45) % 1.0
            return (TEXT0 + 0.8 * u, PAGE_Y + 0.02 + lift, LINE_Z - 0.0944 + 0.03 * k)
        return (TEXT0 + (TEXT1 - TEXT0) * told(t), PAGE_Y + 0.02 + lift, LINE_Z - 0.03 + 0.03 * k)

    def write(t0, t1, **kw):
        t = t0
        i = 0
        while t < t1 - 0.02:
            n = kw.get("neck", (-17, 3, 0))
            sit(t, "linear" if i else "smooth", kw.get("lean", -9) - 0.5 * (i % 2), kw.get("turn", -3), kw.get("roll", 0), (n[0] + (i % 2), n[1] + 5 * (told(t) - 0.4), n[2]),
                nib=nib_at(t), left=kw.get("left"))
            t += 0.1
            i += 1

    def still(t0, t1, **kw):
        for t in (t0, t1):
            sit(t, "smooth", kw.get("lean", -9), kw.get("turn", -3), 0, kw.get("neck", (-17, 3, 0)), nib=nib_at(t0, kw.get("lift", 0.0)), left=kw.get("left"))

    # A: the line before; each bang goes through the desk and the pen waits for it to be over
    write(0.0, BANGS[0])
    still(BANGS[0] + 0.05, BANGS[0] + 0.42, lift=0.1)
    write(BANGS[0] + 0.55, BANGS[1])
    still(BANGS[1] + 0.05, BANGS[1] + 0.3, lift=0.12, neck=(-14, 3, 3))
    # the ink; the last line
    ink = (1.45, TOP + 0.62, -2.2)
    sit(2.62, "smooth", -8, -6, 0, (-13, -12, 0), nib=(ink[0], ink[1] + 0.05, ink[2]))
    sit(2.8, "smooth", -8, -6, 0, (-14, -12, 0), nib=(ink[0], ink[1] - 0.12, ink[2]))
    sit(2.95, "smooth", -8, -5, 0, (-14, -9, 0), nib=(ink[0], ink[1] + 0.1, ink[2]))
    sit(3.2, "smooth", -9, -3, 0, (-17, 3, 0), nib=nib_at(3.2, 0.03))
    write(3.27, BANGS[2])
    still(BANGS[2] + 0.04, 4.46, lift=0.05)
    write(4.5, C)
    # C: a bang; the pen is not lifted. The other hand goes up beside the head, its palm to the door
    write(C + 0.02, BANGS[3])
    still(BANGS[3] + 0.05, BANGS[3] + 0.2, lift=0.04)
    up = J((158, 0, -28))
    sit(5.98, "out", -8, -3, 0, (-14, 3, 4), nib=nib_at(5.98), left=up)
    sit(6.12, "smooth", -8, -3, 0, (-14, 3, 4), nib=nib_at(6.12), left=J((150, 0, -24)))
    sit(6.62, "smooth", -8, -3, 0, (-15, 4, 5), nib=nib_at(6.62), left=J((152, 0, -26)))
    write(D - 0.02, 7.5)
    # D: (seen from the side, their back to it) the door comes down: the candles go; they only sit closer
    still(FLAT + 0.02, FLAT + 0.2, lift=0.03, neck=(-18, 3, 0))
    write(FLAT + 0.3, F, neck=(-18, 3, 0), lean=-10)
    # F: the last letters; lifted; the full stop
    write(F, DOT - 0.16, neck=(-20, 0, 0), lean=-9)
    dot = (TEXT1 + 0.05, PAGE_Y + 0.02, LINE_Z)
    sit(DOT - 0.1, "smooth", -9, -3, 0, (-20, 0, 0), nib=(dot[0], dot[1] + 0.16, dot[2]))
    sit(DOT, "in", -9, -3, 0, (-20, 0, 0), nib=dot)
    sit(G, "smooth", -9, -3, 0, (-20, 0, 0), nib=dot)
    # G: the pen up; a breath. Behind them they fall. The quill laid down, the cover over
    sit(11.75, "smooth", -7, -2, 0, (-12, 0, 0), nib=(dot[0] + 0.1, dot[1] + 0.5, dot[2] + 0.05))
    sit(12.0, "smooth", -4, 0, 0, (-3, 0, 0), nib=(dot[0] + 0.15, dot[1] + 0.5, dot[2] + 0.05))
    lay = ((1.62, TOP + 0.55, -1.75), (0.1, -0.5, -0.85))
    sit(12.45, "smooth", -6, -5, 0, (-7, -10, 0), right=lay)
    cover = ((BOOK[0] - 1.5, TOP + 0.6, BOOK[1] + 0.1), (0.0, -0.5, -0.85))
    sit(12.72, "smooth", -7, 2, 0, (-9, 10, 0), right=lay, left=cover)
    sit(12.9, "smooth", -6, 0, 0, (-9, 4, 0), right=lay, left=((BOOK[0] - 0.75, TOP + 1.5, BOOK[1] + 0.2), (0.3, -0.3, -0.9)))
    flat = ((BOOK[0] - 0.2, TOP + 0.86, BOOK[1] + 0.25), (0.35, -0.5, -0.8))
    sit(SHUT, "in", -10, -3, 0, (-12, 0, 0), right=lay, left=flat)
    sit(H, "smooth", -8, -3, 0, (-8, 0, 0), right=lay, left=flat)
    lap_r, lap_l = J((34, 0, -6)), J((36, 0, 8))
    sit(13.75, "smooth", -5, 0, 0, (-5, 2, 0), right=lap_r, left=lap_l)
    # H: the eyes over the shoulder, down at the carpet; back; the candle
    sit(13.95, "smooth", -3, 0, 0, (0, 4, 0), right=lap_r, left=lap_l)
    sit(14.35, "smooth", -1, 18, 0, (-14, 58, 4), right=lap_r, left=lap_l)
    sit(14.72, "smooth", -1, 18, 0, (-16, 60, 4), right=lap_r, left=lap_l)
    sit(15.05, "smooth", -7, 14, 0, (0, 28, 0), right=lap_r, left=lap_l)
    sit(BLOW - 0.1, "smooth", -8, 17, 0, (7, 30, 0), right=lap_r, left=lap_l)
    sit(BLOW, "in", -13, 18, 0, (-5, 30, 0), right=lap_r, left=lap_l)
    sit(15.7, "smooth", -10, 16, 0, (-3, 27, 0), right=lap_r, left=lap_l)
    sit(LENGTH, "smooth", -5, 10, 0, (4, 20, 0), right=lap_r, left=lap_l)
    alive(m, 0.35, seed=7, t0=0.0, t1=LENGTH)
    return m


# the three: where they come from, where they stop, and when
AGENTS = (dict(x0=-0.1, z0=12.0, x=-2.75, z=2.5, go=7.72, stop=9.75), dict(x0=0.1, z0=18.4, x=-0.35, z=7.1, go=7.8, stop=9.95),
          dict(x0=0.0, z0=15.4, x=2.7, z=3.9, go=7.76, stop=9.85))


def agent(k):
    a = AGENTS[k]
    m = Motion(f"WinFinalPage_agent{k + 1}", LENGTH, note="The Final Page: one of the Bureau's agents.")
    torch = J((74, 0, -8)) if k != 1 else J((82, 0, 2))

    def up(t, how, root, neck, right, left, open_=8.0, step=0.0):
        joints = dict(root=root, rHip=J((-root[0] + step, 0, open_), (0, 0, 0)), lHip=J((-root[0] - step, 0, -open_), (0, 0, 0)))
        off = tuple(float(v) for v in posekit.on_floor(joints, (0.0, 0.0, 0.0)))
        m.key(t, how, offset=off, neck=neck, **joints, rShoulder=right, lShoulder=left)

    swing = J((20, 0, -4))
    if k == 0:  # (his torch is in the left)
        torch, swing = J((30, 0, 2)), J((66, 0, 4))
    up(0.0, "smooth", (-4, 0, 0), (0, 0, 0), torch, swing)
    up(a["go"], "smooth", (-14, 0, 0), (10, 0, 0), torch, swing)
    up(a["stop"] - 0.45, "smooth", (-18, 0, 0), (12, 0, 0), torch, swing)
    if k == 0:  # the hand, an inch from the shoulder (the torch in the other)
        base = dict(root=(-19, 8, 0), rHip=J((33, 0, 9), (0, 0, 0)), lHip=J((5, 0, -9), (0, 0, 0)))
        where = local_of((a["x"], a["z"]), -4.0, (-1.3, 4.85, 0.72))
        out = body_reach(1, base, tuple(posekit.on_floor(base, (0.0, 0.0, 0.0))), where, (0.12, -0.12, -0.98))
        up(a["stop"] - 0.2, "smooth", (-16, 0, 0), (10, -14, 0), J((70, 0, 4)), J((60, 0, -8)), 9, 10)
        up(a["stop"] + 0.1, "out", (-15, 6, 0), (8, -20, 0), J((92, 0, 2)), J((58, 0, -10)), 9, 14)
        up(DOT, "smooth", (-19, 8, 0), (12, -22, 0), out, J((58, 0, -10)), 9, 14)
        up(FALLS[0], "linear", (-19, 8, 0), (12, -22, 0), out, J((58, 0, -10)), 9, 14)
    else:
        s = -1 if k == 1 else 1
        up(a["stop"], "out", (-13, 12 * s, 0), (8, 0, 0), J((70, 0, 10)), J((58, 0, -22)), 11, 12 * s)
        up(FALLS[k], "linear", (-13, 12 * s, 0), (8, 0, 0), J((70, 0, 10)), J((58, 0, -22)), 11, 12 * s)
    # everything goes out of them at once: the knees, then over
    t = FALLS[k]
    kneel(m, t + 0.24, "in", -6, -34, rShoulder=J((16, 0, 10)), lShoulder=J((22, 0, -12)))
    side = (1, -1, 1)[k]

    def lie(t, how, lift, roll):
        m.key(t, how, offset=(0.0, 0.5 - 3.0 + lift, -1.2), root=(-88, 0, roll), neck=(20, 52 * side, 0), rHip=J((4, 0, 8), (0, 0, 0)), lHip=J((-3, 0, -10), (0, 0, 0)),
              rShoulder=J((130, 0, 26 if k != 1 else 8)), lShoulder=J((60, 0, -46 if k != 1 else -10)))

    lie(t + 0.58, "in", 0.02, 4 * side)
    lie(t + 0.68, "out", 0.12, 2 * side)
    lie(t + 0.8, "in", 0.0, 0)
    lie(LENGTH, "linear", 0.0, 0)
    walking(m, a["go"], a["stop"] - 0.1, blend=0.2, speed=6.5, arms=0.5)
    return m


def things(shot):
    still = lambda name, x, y, z, yaw, **k: shot.prop(name, **k).at(0.0, w(x, y, z), (0, yaw, 0))  # noqa: E731
    still("WriterDesk", 0, 0, -2.42, 0)
    still("WriterChair", 0, 0, 0.12, 0)
    still("WriterInk", 1.45, TOP + 0.01, -2.2, 160)
    for x, z in CANDLES:
        still("DinnerCandle", x, TOP + 0.01, z, 40 * x)
    book = shot.prop("Grimoire", scale=S, open=[(12.74, 1.0), (SHUT, 0.0)])
    y = TOP + 0.01 + 0.215 * S
    book.at(0.0, w(BOOK[0], y, BOOK[1]), (0, 180, 0), "linear").at(SHUT, w(BOOK[0], y, BOOK[1]), (0, 180, 0), "linear")
    book.at(SHUT + 0.05, w(BOOK[0], y + 0.05, BOOK[1]), (0, 181, 0), "out").at(SHUT + 0.13, w(BOOK[0], y, BOOK[1]), (0, 181, 0), "in")
    r, at = hold_place()
    # the quill where it is laid down
    still("Quill", 2.0, TOP + 0.05, -1.8, 0, show=(12.5, LENGTH), scale=QUILL).at(0.0, w(1.95, TOP + 0.05, -1.75), (-88, 62, 0))
    # the door: it jumps at each blow; the last one takes it off its hinges and it comes down flat into the room
    door = shot.prop("WriterDoor", scale=1.2)
    foot = w(0, 0.03, DOOR_Z + 0.1)
    door.at(0.0, foot, (0, 0, 0), "linear")
    for k, t in enumerate(BANGS):
        g = 1.0 + 0.45 * k
        door.at(t - 0.01, foot, (0, 0, 0), "linear").at(t + 0.035, w(0.0, 0.03, DOOR_Z + 0.1 - 0.05 * g), (-1.5 * g, 1.1 * g, 0), "out")
        door.at(t + 0.11, w(0, 0.03, DOOR_Z + 0.12), (0.5 * g, -0.4 * g, 0), "smooth").at(t + 0.2, foot, (0, 0, 0), "smooth")
    door.at(KICK, foot, (0, 0, 0), "linear")
    for i in range(1, 13):
        u = i / 12
        a = 90.0 * (0.18 * u + 0.82 * u ** 2.4)
        door.at(round(KICK + (FLAT - KICK) * u, 4), w(0.05 * u, 0.03 + 0.14 * u, DOOR_Z + 0.1 - 0.5 * u), (-a, 4 * u, 0), "linear")
    end = w(0.05, 0.17, DOOR_Z - 0.4)
    door.at(FLAT + 0.09, w(0.05, 0.17, DOOR_Z - 0.4), (-87.6, 4.4, 0), "out").at(FLAT + 0.18, end, (-90, 4, 0), "in").at(LENGTH, end, (-90, 4, 0), "linear")
    # their torches, dropped
    for k, (a, dx, dz, yaw) in enumerate(((0, -1.9, 0.9, -128), (1, 1.6, -1.0, 40), (2, 1.6, -0.6, 205))):
        g = AGENTS[k]
        t0 = FALLS[k] + 0.12
        torch = shot.prop("HallTorch", show=(t0, LENGTH))
        x0, z0 = g["x"] + (-1.4 if k == 0 else 1.4), g["z"] - 1.6
        x1, z1 = g["x"] + dx, g["z"] + dz
        torch.at(t0, w(x0, 2.7, z0), (-20, 0, 0), "linear").at(t0 + 0.3, w((x0 + x1) / 2, 0.38, (z0 + z1) / 2), (-60, yaw * 0.5, 40), "in")
        torch.at(t0 + 0.42, w((x0 + x1) / 2 + dx * 0.1, 0.62, (z0 + z1) / 2), (-10, yaw * 0.7, 120), "out").at(t0 + 0.55, w(x1 - dx * 0.2, 0.37, z1), (0, yaw * 0.85, 200), "in")
        torch.at(t0 + 1.3, w(x1, 0.37, z1), (0, yaw, 330), "out").at(LENGTH, w(x1, 0.37, z1), (0, yaw, 330), "linear")


def make():
    shot = Shot("WinFinalPage", "Sets", LENGTH, note="A shop win of the Coven: one line left in the book, and the door coming in.")
    shot.room = (OX - 7.2, OZ - 9.2, OX + 7.2, OZ + 7.9, 11.4)
    m = victim()
    m.build()
    me = shot.actor("victim", m)
    me.mark(0.0, w(0, 0, 0), 0.0, "linear").mark(LENGTH, w(0, 0, 0), 0.0, "linear")
    r, at = hold_place()
    me.hold("Quill", "Right Arm", tuple(float(v) for v in at), HOLD_ROT, t0=0.0, t1=12.5, scale=QUILL)
    for k, a in enumerate(AGENTS):
        g = agent(k)
        g.build()
        who = shot.actor(f"agent:{k + 1}", g, extra=True, show=(KICK - 0.1, LENGTH))
        yaw = [-4.0, 0.0, 14.0][k]
        who.mark(0.0, w(a["x0"], 0, a["z0"]), 0.0, "linear").mark(a["go"] - 0.1, w(a["x0"], 0, a["z0"]), 0.0, "linear")
        gate = 6.9  # (through the doorway first, then apart)
        far = a["z0"] - gate
        t = a["go"] + (a["stop"] - a["go"]) * far / (far + math.hypot(a["x"], gate - a["z"]))
        who.mark(t, w(0.0, 0, gate), 0.0, "linear").mark(a["stop"], w(a["x"], 0, a["z"]), yaw, "out")
        who.mark(LENGTH, w(a["x"], 0, a["z"]), yaw, "linear")
        who.hold("HallTorch", "Left Arm" if k == 0 else "Right Arm", (0.0, -1.3, -0.1), (-90, 0, 0), t0=0.0, t1=FALLS[k] + 0.12)
    things(shot)

    dolly = framing.dolly
    shot.subjects.append((0.0, LENGTH, None, True))
    # A: across the desk, the door behind their head's shoulder
    dolly(shot, 0.0, B, w(4.1, 5.7, -8.2), w(3.7, 5.5, -7.4), w(-0.1, 4.0, 1.4), w(-0.05, 4.05, 1.4), fov0=44, fov1=42, shake=0.3, seed=1)
    # B: the page, over their left shoulder
    dolly(shot, B, C, w(0.42, 5.9, -3.3), w(0.42, 5.5, -2.9), w(0.42, PAGE_Y, -2.25), w(0.42, PAGE_Y, -1.9), fov0=40, fov1=36, roll0=180, roll1=180, shake=0.2, seed=2)
    # C: the face, the door over the shoulder
    dolly(shot, C, D, w(-1.75, 4.1, -5.0), w(-1.55, 4.15, -4.6), w(0.15, 4.35, 0.2), w(0.1, 4.45, 0.2), fov0=42, fov1=41, shake=0.3, seed=3)
    # D: low beside the desk, past the chair, at the door
    dolly(shot, D, E, w(-4.6, 1.7, -1.3), w(-4.5, 1.5, -1.1), w(0.0, 3.9, 8.0), w(-0.1, 3.3, 7.0), fov0=56, fov1=58, shake=0.5, seed=4)
    # E: across the desk: they come
    dolly(shot, E, F, w(-0.9, 5.1, -7.6), w(-0.9, 4.9, -6.8), w(-0.3, 4.2, 1.0), w(-0.45, 4.15, 1.0), fov0=48, fov1=46, shake=0.5, seed=5)
    # F: the page, close
    dolly(shot, F, G, w(0.3, 5.0, -2.8), w(0.42, 4.8, -2.65), w(0.42, PAGE_Y, -1.7), w(0.5, PAGE_Y, -1.62), fov0=36, fov1=30, roll0=180, roll1=180, shake=0.12, seed=6)
    # G: the inch, and the drop
    dolly(shot, G, H, w(0.7, 5.2, -5.9), w(0.75, 5.3, -6.3), w(-0.75, 4.05, 1.0), w(-0.75, 3.75, 1.0), fov0=44, fov1=46, shake=0.12, seed=7)
    # H: the face and one candle
    dolly(shot, H, LENGTH, w(-2.5, 4.35, -5.5), w(-2.15, 4.3, -4.8), w(-1.0, 4.2, 0.0), w(-1.05, 4.2, 0.0), fov0=42, fov1=40, shake=0.15, seed=8)

    shot.grade = (0.0, 0.0, 0.0, (255, 253, 248))
    fire, moon, cold = (255, 212, 166), (150, 174, 232), (196, 214, 255)
    lives = CANDLES[2]
    for k, (x, z) in enumerate(CANDLES):
        until = BLOW if k == 2 else FLAT
        shot.light("point", w(x, TOP + 1.75, z), color=fire, brightness=0.55 if k == 2 else 0.5, range=11, shadows=False, show=(0.0, until), flicker=0.12)
    # what of it falls on them and on the page
    shot.light("spot", w(-2.3, 5.0, -3.6), w(0.1, 3.8, 0.0), color=fire, brightness=0.9, range=12, angle=70, shadows=False, show=(0.0, BLOW), flicker=0.08)
    shot.light("spot", w(-0.6, 5.0, -3.2), w(0.4, 2.9, -1.7), color=(255, 232, 202), brightness=0.8, range=8, angle=80, shadows=False, show=(0.0, BLOW))
    # the books and the door, low, so the room is a room
    for x in (-4.6, 4.6):
        shot.light("point", w(x, 6.2, 4.4), color=(255, 218, 178), brightness=0.7, range=17, shadows=False, show=(0.0, BLOW))
    # the window behind the lens: a cold edge
    shot.light("spot", w(3.6, 8.8, -9.0), w(0.2, 3.4, 1.0), color=moon, brightness=1.2, range=26, angle=70)
    shot.light("spot", w(4.6, 7.4, 3.6), w(0.1, 4.2, 0.0), color=moon, brightness=1.3, range=12, angle=50, shadows=False)
    # behind the door: the light of who is there; under it first, then all of it
    shot.light("spot", w(0.0, 5.6, 18.4), w(0.0, 2.6, 4.0), color=cold, brightness=3.0, range=34, angle=52, show=(KICK, LENGTH))
    shot.light("point", w(0.0, 6.8, 13.0), color=cold, brightness=0.9, range=14, shadows=False, show=(KICK, LENGTH))
    # (the last seconds: only the window)
    shot.light("spot", w(2.4, 6.4, -6.0), w(0.0, 4.2, 0.0), color=moon, brightness=1.0, range=12, angle=50, shadows=False, show=(BLOW, LENGTH))
    for k, t in enumerate(BANGS):
        shot.event(t, "fx", name="shake", strength=0.2 + 0.07 * k, dur=0.22)
    shot.event(FLAT, "fx", name="shake", strength=0.6, dur=0.35)
    return shot


shot = make()
