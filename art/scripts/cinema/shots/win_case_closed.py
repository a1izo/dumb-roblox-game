"""Case Closed (WinCuts.caseClosed: src/client/Presentation/SceneDeaths/WinCaseClosed.luau). Plan 07
(docs/handoff/plans-2026-11-30), the stories: 07-stories-2026-12-23.md. Reference: art/refs/cinema/WinCaseClosed.toml.

What it is about: one red string leaves the board. It goes all the way round the office, and ends at the wrist of whoever has
been holding the lamp for them.

A 0.0-3.0     At the board: their face in the lamp's light, the hand on the last string but one. Behind them the lamp, held up.
B 3.0-5.0     Along the string to the last pin. It does not end there. A pull: it hums, and the lamp's light jumps.
C 5.0-7.1     Down the string, toward us, the lamp turning to light their way.
D 7.1-8.7     A photo on the string: a room at night. At its edge, a lamp, and the hand that holds it.
E 8.7-11.0    The light leaves them for a figure by the wall with the string round its neck. An empty coat.
F 11.0-12.7   From above: the string round the room; they follow the last of it, and the one with the lamp turns with them.
G 12.7-14.3   The hand along the string, up into the light. A wrist, and a neat bow.
H 14.3-15.6   They look up.
I 15.6-17.65  They take the lamp, politely, and turn it round. And the cuff.
L 17.65-18.9  Over a cuffed wrist: them, with the lamp. Case closed.

The office (maps/venues/sets/office.py): its origin is the middle of the floor, the board on its north wall."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, body_reach, facing, local_of, walking
from cinema.shot import Shot, Track
from maps.venues.sets.plan import OFFICE
from motion import Motion

LENGTH = 18.9
B, C, D, E, F, G, HH, I, L = 3.0, 5.0, 7.1, 8.7, 11.0, 12.7, 14.3, 15.6, 17.65
PLUCK = 4.34
SWEEP, GRAB = 9.0, 10.3
FOUND = 13.75
TAKE, TURNED = 16.0, 16.62
CLICK = 17.35
OX, OZ = OFFICE
BOARD = (0.0, 5.75, -7.75)
S0 = np.array([4.0, 4.75, -7.5])  # the last pin
S1 = np.array([5.6, 4.5, 4.3])  # round the lamp's pole
S2 = np.array([-4.6, 4.72, 4.9])  # round the coat's neck
COAT = (-4.6, 4.9)
HELP = (-2.9, -4.3)  # whoever holds the lamp
FIRST = (-2.0, -2.5)  # and where they stood while the board was read
PHOTOS = ((0.42, 0), (0.86, 1), (1.5, 2))  # where on the string (0..1 the first stretch, 1..2 the second), which
NECK = 0.62


def w(x, y, z):
    return (OX + x, y, OZ + z)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def on1(z):
    """The first stretch of the string at z."""
    return S0 + (S1 - S0) * (z - S0[2]) / (S1[2] - S0[2])


def on2(x):
    return S1 + (S2 - S1) * (x - S1[0]) / (S2[0] - S1[0])


WRIST = np.array([HELP[0] - 0.72, 4.3, HELP[1] + 1.35])  # the bound wrist, held out to the south


def on3(z):
    return S2 + (WRIST - S2) * (z - S2[2]) / (WRIST[2] - S2[2])


def star_path():
    """Where they stand, and which way they face."""
    p = Track(LENGTH)
    k = lambda t, x, z, yaw, how="linear": p.key(t, (x, 0, z), yaw, how)  # noqa: E731
    k(0.0, 0.35, -6.0, 4)
    k(2.2, 0.42, -6.0, 0, "smooth")
    k(B - 0.01, 0.5, -6.0, -6)
    k(B, 1.75, -6.0, -8)
    k(3.3, 1.8, -6.0, -8, "smooth")
    k(3.75, 2.55, -6.0, -14, "smooth")
    k(C - 0.02, 2.6, -5.95, -18)
    k(C, on1(-4.6)[0] - 1.3, -5.2, 180)
    k(D - 0.02, on1(3.0)[0] - 1.3, 2.7, 180)
    k(D, 3.95, 4.5, -25)
    k(E - 0.02, 3.95, 4.5, -25)
    k(E, 3.9, 3.35, -40)
    k(SWEEP + 0.08, 3.9, 3.35, -30, "smooth")
    k(SWEEP + 0.35, 3.6, 3.4, 60)
    k(10.12, -2.75, 3.75, 100, "out")
    k(F - 0.02, -2.75, 3.8, 104)
    k(F, -3.0, 3.6, 20)
    k(F + 0.2, -3.0, 3.4, 6)
    k(G - 0.02, -2.75, 0.4, 0)
    k(G, -2.72, 0.15, 0)
    k(FOUND, -2.45, -0.95, 0, "out")
    k(I, -2.45, -0.95, 0)
    k(TAKE - 0.1, -2.45, -0.95, 0)
    k(TAKE + 0.2, -2.5, -1.2, 0, "smooth")
    k(LENGTH, -2.5, -1.2, 0)
    return p


STAR = star_path()


def world(part, joints, off, place, yaw):
    """A part's far end in the room: the fist (0.9 down the arm) or, for `along`, that far down it."""
    m = posekit.fk(joints, off)[part[0]]
    p = (m @ np.array([0.0, -part[1], 0.0, 1.0]))[:3]
    a = math.radians(yaw)
    return np.array([place[0] + math.cos(a) * p[0] + math.sin(a) * p[2], p[1], place[1] - math.sin(a) * p[0] + math.cos(a) * p[2]])


def poser(m, path):
    """pose(t, ...): standing, both soles down; an arm is a value, or ("at", point in the room, way in the room)."""

    def pose(t, how, lean=0.0, turn=0.0, roll=0.0, neck=(0, 0, 0), right=None, left=None, open_=7.0, step=0.0):
        v = path.value(t)
        place, yaw = (v[0], v[2]), v[3]
        joints = dict(root=(lean, turn, roll), rHip=J((-lean + step, -turn, open_ - roll), (0, 0, 0)), lHip=J((-lean - step, -turn, -open_ - roll), (0, 0, 0)))
        off = tuple(float(q) for q in posekit.on_floor(joints, (0.0, 0.0, 0.0)))

        def arm(side, g):
            if g is None:
                return J((5, 0, 7 * side))
            if isinstance(g, tuple) and g[0] == "at":
                p = local_of(place, yaw, g[1])
                d = local_of((0, 0), yaw, g[2]) if len(g) > 2 and g[2] else None
                return body_reach(side, joints, off, p, d)
            if isinstance(g, tuple) and g[0] == "own":
                return body_reach(side, joints, off, g[1], g[2])
            return g

        m.key(round(t, 4), how, offset=off, neck=neck, **joints, rShoulder=arm(1, right), lShoulder=arm(-1, left))

    return pose


def victim():
    m = Motion("WinCaseClosed_victim", LENGTH, note="Case Closed: down one red string, round the room.")
    pose = poser(m, STAR)
    face = BOARD[2] + 0.42
    palm = ("at", (-0.75, 5.1, face), (-0.35, 0.5, -0.8))
    # A: a palm on the board, a hand at the chin; the eyes go down the string, and the hand after them
    chin = ((0.2, 4.02, -0.98), (-0.7, 0.62, -0.35))
    think = lambda dy=0.0: ("own", (chin[0][0], chin[0][1] + dy, chin[0][2]), chin[1])  # noqa: E731
    pose(0.0, "smooth", -8, 6, 0, (6, 2, 0), step=5, right=think(), left=palm)
    pose(0.7, "smooth", -8, 6, 0, (8, -2, 4), step=5, right=think(0.03), left=palm)
    pose(1.05, "smooth", -8, 4, 0, (8, -12, 2), step=5, right=think(0.03), left=palm)
    pose(1.6, "smooth", -8, 2, 0, (6, -24, 0), step=5, right=think(), left=palm)
    pose(2.0, "smooth", -7, -4, 0, (3, -34, -3), step=5, right=think(0.02), left=palm)
    pose(2.4, "smooth", -7, -6, 0, (0, -46, -5), step=5, right=J((60, 0, 6)), left=J((40, 0, -10)))
    pose(B - 0.01, "smooth", -7, -8, 0, (0, -50, -5), step=5, right=J((74, 0, 14)), left=J((20, 0, -10)))
    # B: the finger along it, to the pin; past the pin; hooked; pulled; let go
    low = J((22, 0, -10))
    pose(B, "smooth", -10, -4, 0, (4, -8, 0), step=4, right=("at", (2.55, 5.35, face), (0.1, 0.5, -0.85)), left=low)
    pose(3.3, "smooth", -10, -4, 0, (3, -10, 0), step=4, right=("at", (2.8, 5.25, face), (0.1, 0.5, -0.85)), left=low)
    pose(3.75, "smooth", -10, -2, 0, (0, -12, 0), step=6, right=("at", (3.95, 4.82, face + 0.03), (0.2, 0.42, -0.88)), left=low)
    pose(3.95, "smooth", -8, -4, 0, (0, -14, 5), step=6, right=("at", (3.98, 4.78, face + 0.05), (0.2, 0.42, -0.88)), left=low)
    hook = on1(-6.55)
    pose(4.12, "smooth", -7, -10, 0, (0, -20, 3), step=6, right=("at", tuple(hook + (0, 0.02, 0)), (0.5, 0.2, -0.84)), left=low)
    pose(PLUCK - 0.02, "smooth", -3, -4, 0, (-2, -18, 0), step=6, right=("at", tuple(hook + (-0.62, 0.12, 0.25)), (0.5, 0.15, -0.85)), left=low)
    pose(PLUCK + 0.12, "out", -1, 0, 0, (-1, -30, 0), step=6, right=("at", tuple(hook + (-0.95, 0.35, 0.5)), (0.4, 0.3, -0.85)), left=J((14, 0, -12)))
    pose(4.75, "smooth", -1, -10, 0, (0, -48, 0), step=6, right=J((40, 0, -4)), left=J((10, 0, -10)))
    pose(C - 0.01, "smooth", -1, -14, 0, (0, -56, 0), step=6, right=J((24, 0, 0)), left=J((8, 0, -10)))
    # C: the hand along it

    def slide(t0, t1, on, lean, neck, ahead, right=None):
        n = max(2, int(math.ceil((t1 - t0) / 0.14)))
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            v = STAR.value(t)
            a = math.radians(v[3])
            fwd = np.array([-math.sin(a), 0, -math.cos(a)])
            p = on(np.array([v[0], 0, v[2]]) + fwd * ahead)
            pose(t, "smooth", lean, 0, 0, neck, right=right or J((16, 0, 8)), left=("at", tuple(p), tuple(fwd * 0.85 + np.array([0, 0.18, 0]))))

    slide(C, D - 0.02, lambda q: on1(q[2]), -8, (5, 14, 0), 1.0)
    # D: the photo, by its lower corner, tipped to the light
    ph = on1(S0[2] + (S1[2] - S0[2]) * PHOTOS[1][0])
    corner = lambda dy, dx: ("at", (ph[0] - 0.05 + dx, ph[1] - 1.55 + dy, ph[2] + 0.72), (0.15, -0.2, -0.95))  # noqa: E731
    pose(D, "smooth", -8, 8, 0, (-8, -8, 0), right=J((46, 0, 4)), left=J((14, 0, -8)))
    pose(7.4, "smooth", -10, 10, 0, (-10, -8, 3), right=corner(0, 0), left=J((14, 0, -8)))
    pose(7.75, "smooth", -12, 10, 0, (-10, -8, 5), right=corner(0.08, -0.16), left=J((14, 0, -8)))
    pose(E - 0.01, "smooth", -13, 10, 0, (-10, -8, 6), right=corner(0.08, -0.18), left=J((14, 0, -8)))
    # E: the light goes; the head after it; a figure. Straight to it; a hand on its shoulder; nobody
    pose(E, "smooth", -8, 8, 0, (-6, 10, 4), right=J((40, 0, 8)), left=J((14, 0, -12)))
    pose(SWEEP + 0.02, "smooth", -8, 8, 0, (-6, 10, 4), right=J((38, 0, 8)), left=J((14, 0, -12)))
    pose(SWEEP + 0.2, "out", -2, 0, 0, (2, 40, 0), right=J((16, 0, 14)), left=J((26, 0, -18)))
    slide(9.42, 9.94, lambda q: on2(q[0]), -11, (8, 0, 0), 0.95, J((20, 0, 8)))
    shoulder = ("at", (COAT[0] + 0.75, 5.05, COAT[1] - 0.72), (-0.75, 0.15, 0.6))
    pose(GRAB, "in", -14, 14, 0, (6, -8, 0), step=10, right=shoulder, left=("at", tuple(on2(-3.2)), (-0.85, 0.2, 0.3)))
    pose(GRAB + 0.2, "out", -6, -8, 0, (4, 6, 0), step=10, right=("at", (COAT[0] + 1.15, 5.0, COAT[1] - 1.0), (-0.75, 0.15, 0.5)), left=J((44, 0, -10)))
    pose(10.72, "smooth", -4, -6, 0, (-8, 6, 5), step=8, right=J((50, 0, 6)), left=J((30, 0, -10)))
    pose(F - 0.01, "smooth", -3, -4, 0, (-10, 8, 7), step=8, right=J((30, 0, 6)), left=J((20, 0, -10)))
    # F, G: the last stretch
    slide(F, G - 0.02, lambda q: on3(q[2]), -9, (4, 6, 0), 1.0)
    slide(G, FOUND, lambda q: np.array([*on3(max(q[2], WRIST[2] + 0.98))]), -10, (-4, 8, 0), 1.15)
    held = ("at", tuple(on3(WRIST[2] + 0.98)), (-0.1, 0.18, -0.9))
    pose(HH, "smooth", -10, 0, 0, (-16, 12, 0), right=J((14, 0, 7)), left=held)
    # H: up from the wrist, to the face behind the lamp
    pose(14.55, "smooth", -10, 0, 0, (-16, 12, 0), right=J((14, 0, 7)), left=held)
    pose(14.95, "smooth", -6, 0, 0, (4, 4, 0), right=J((12, 0, 7)), left=held)
    pose(15.3, "smooth", -5, 0, 0, (5, 2, 7), right=J((12, 0, 7)), left=held)
    pose(I, "smooth", -5, 0, 0, (5, 2, 8), right=J((12, 0, 7)), left=held)
    # I: the lamp, please; round; the bound wrist drawn in; the cuff
    pose(TAKE - 0.1, "smooth", -6, 0, 0, (4, 2, 6), right=J((12, 0, 7)), left=held)
    pose(TAKE + 0.12, "smooth", -14, -10, 0, (6, 8, 0), step=6, right=J((16, 0, 8)), left=("at", tuple(lamp_hand(TAKE)), (-0.2, 0.2, -0.95)))
    up = ("at", (-3.75, 3.75, -2.35), (-0.35, -0.2, -0.92))
    pose(TURNED, "smooth", -4, 6, 0, (3, -4, 4), step=6, right=J((40, 0, 8)), left=up)
    wrist = tuple(drawn_wrist() + np.array([0.3, 0.12, 0.5]))
    pose(CLICK - 0.3, "smooth", -5, 14, 0, (2, -12, 2), step=6, right=J((72, 0, 12)), left=up)
    pose(CLICK, "in", -13, 24, 0, (4, -22, 0), step=6, right=("at", wrist, (-0.75, 0.1, -0.65)), left=up)
    pose(CLICK + 0.16, "smooth", -11, 22, 0, (4, -20, 3), step=6, right=("at", wrist, (-0.75, 0.1, -0.65)), left=up)
    pose(L - 0.01, "smooth", -10, 20, 0, (4, -18, 5), step=6, right=("at", wrist, (-0.75, 0.1, -0.65)), left=up)
    # L: the wrist held down between them, the lamp up beside the face; a tilt of the head
    low = ("at", tuple(drawn_wrist(L + 0.3) + np.array([0.3, 0.15, 0.5])), (-0.55, -0.45, -0.7))
    high = ("at", (-3.95, 4.7, -2.1), (-0.45, 0.25, -0.85))
    pose(L, "smooth", -4, 8, 0, (2, -12, 2), step=5, right=low, left=high)
    pose(18.1, "smooth", -3, 6, 0, (3, -14, 9), step=5, right=low, left=high)
    pose(LENGTH, "smooth", -3, 6, 0, (3, -14, 10), step=5, right=low, left=high)
    alive(m, 0.45, seed=7, t0=0.0, t1=LENGTH)
    walking(m, 3.38, 3.72, blend=0.12, speed=2.4, arms=0)
    walking(m, C, D, blend=0.05, speed=3.9, arms=0.3)
    walking(m, SWEEP + 0.32, 10.02, blend=0.15, speed=5.4, arms=0.3)
    walking(m, F, G, blend=0.1, speed=2.2, arms=0.2)
    walking(m, G, FOUND - 0.15, blend=0.1, speed=1.6, arms=0.1)
    return m


# Whoever holds the lamp -------------------------------------------------------------------------------------------------


def lit(t):
    """What the lamp is pointed at."""
    v = STAR.value(t)
    chest = np.array([v[0], 4.2, v[2]])
    if t < B:
        return np.array([1.5, 5.1, -7.4])
    if t < C:
        jump = 0.0
        if t > PLUCK:
            d = t - PLUCK
            jump = 1.5 * math.exp(-4.5 * d) * math.sin(26 * d)
        return np.array([3.0 + jump, 4.9 + 0.5 * jump, -7.0])
    if D <= t < E:
        return np.array([5.2, 3.7, 2.6])
    if E <= t < F:
        u = ease((t - SWEEP + 0.2) / 0.3)
        return chest * (1 - u) + np.array([COAT[0], 4.9, COAT[1]]) * u
    return chest


def helper_path():
    p = Track(LENGTH)
    t = 0.0
    cuts = (B, C, D, E, F, G, HH, I, L)
    times = sorted({round(k * 0.2, 3) for k in range(int(LENGTH / 0.2) + 1)} | {c for c in cuts} | {round(c - 0.02, 3) for c in cuts})
    for t in times:
        q = lit(max(0.0, t - 0.12) if t not in cuts else t)
        here = FIRST if t < C else HELP
        yaw = facing(here, (q[0], q[2]))
        if t >= I:
            yaw = facing(HELP, (-2.45, -1.2))
        # (the lamp is at the end of the right arm: a little to the side of where they face)
        p.key(t, (here[0], 0, here[1]), yaw + (14 if t < HH else 0), "linear")
    return p


HELPER = helper_path()
ARM_OUT = ((0.72, 4.3, -1.5), (-0.05, 0.16, -0.98))


def helper():
    m = Motion("WinCaseClosed_helper", LENGTH, note="Case Closed: the lamp held up for somebody, all the way round.")

    def pose(t, how, lean=0.0, turn=0.0, roll=0.0, neck=(0, 0, 0), right=ARM_OUT, left=None, step=0.0, open_=7.0):
        joints = dict(root=(lean, turn, roll), rHip=J((-lean + step, -turn, open_ - roll), (0, 0, 0)), lHip=J((-lean - step, -turn, -open_ - roll), (0, 0, 0)))
        off = tuple(float(q) for q in posekit.on_floor(joints, (0.0, 0.0, 0.0)))
        arm = lambda side, g: body_reach(side, joints, off, g[0], g[1]) if isinstance(g, tuple) else g  # noqa: E731
        m.key(round(t, 4), how, offset=off, neck=neck, **joints, rShoulder=arm(1, right), lShoulder=arm(-1, left if left is not None else J((4, 0, -8))))

    back = J((-22, 0, 16))  # (the other hand politely behind them)
    pose(0.0, "smooth", -3, 0, 0, (2, 0, 0), left=back)
    pose(1.6, "smooth", -6, 0, 0, (4, 6, 4), left=back)
    pose(B, "smooth", -4, 0, 0, (2, 0, 0), left=back)
    pose(PLUCK, "linear", -4, 0, 0, (2, 0, 0), left=back)
    pose(PLUCK + 0.07, "out", -7, -8, 0, (4, 6, 0), right=((0.55, 4.1, -1.72), (-0.1, 0.0, -0.98)), left=J((20, 0, -26)))
    pose(PLUCK + 0.3, "smooth", -1, 3, 0, (-4, -4, 0), right=((0.75, 4.35, -1.4), (0, 0.2, -0.98)), left=J((58, 0, 26)))
    pose(C - 0.02, "smooth", -3, 0, 0, (0, 0, 0), left=J((40, 0, 18)))
    pose(C, "smooth", -4, 0, 0, (2, 0, 0), left=back)
    pose(E, "smooth", -4, 0, 0, (2, 0, 0), left=back)
    pose(SWEEP + 0.1, "smooth", -7, 0, 0, (4, 0, 0), right=((0.7, 4.6, -1.5), (-0.05, 0.3, -0.95)), left=back)
    pose(F - 0.02, "smooth", -6, 0, 0, (4, 0, 0), left=back)
    pose(F, "smooth", -4, 0, 0, (2, 0, 0), left=back)
    pose(FOUND - 0.1, "smooth", -4, 0, 0, (0, 0, 0), left=back)
    # found: very still; then only as much as an arm that is being held can do
    pose(FOUND + 0.05, "out", 0, 0, 0, (-3, 0, 0), left=J((6, 0, -10)))
    pose(I, "smooth", 0, 0, 0, (-4, 0, 0), left=J((6, 0, -10)))
    pose(TAKE - 0.05, "smooth", 0, 0, 0, (-4, 0, 0), left=J((6, 0, -10)))
    pose(TAKE + 0.2, "smooth", 1, 0, 0, (0, -8, 0), left=J((8, 0, -14)))
    # the light on their own face: back from it, the free hand up; and nowhere to go
    pose(TURNED - 0.12, "smooth", 2, 2, 0, (2, -10, 0), left=J((20, 0, -22)))
    pose(TURNED + 0.1, "out", 9, 8, 0, (10, -8, -6), left=((-0.62, 4.75, -1.15), (0.25, 0.75, -0.6)), step=-8)
    pose(CLICK - 0.3, "smooth", 6, 4, 0, (4, -6, 0), left=((-0.75, 4.35, -1.2), (0.2, 0.65, -0.7)), step=-8)
    pose(CLICK - 0.05, "smooth", 2, -4, 0, (-4, -8, 0), right=DRAWN, left=((-0.95, 3.7, -1.1), (0.0, 0.3, -0.9)), step=-6)
    pose(CLICK + 0.06, "out", -2, -6, 0, (-12, -8, 0), right=DRAWN, left=J((30, 0, -16)), step=-6)
    pose(L - 0.01, "smooth", 0, -4, 0, (-18, -4, 0), right=DRAWN, left=J((16, 0, -12)), step=-6)
    pose(L, "smooth", 1, -4, 0, (-14, -4, 0), right=DOWN, left=J((6, 0, -8)), step=-6)
    pose(LENGTH, "smooth", 0, -4, 0, (-26, -4, 0), right=DOWN, left=J((5, 0, -8)), step=-6)
    alive(m, 0.35, seed=3, t0=0.0, t1=LENGTH)
    return m


DRAWN = ((0.2, 4.15, -1.62), (-0.4, 0.05, -0.9))


DOWN = ((0.3, 3.05, -1.45), (-0.3, -0.45, -0.85))


def drawn_wrist(t=CLICK):
    """The bound wrist in the room once it is drawn in between them."""
    joints = dict(root=(1, -4, 0), rHip=J((0, 0, 0)), lHip=J((0, 0, 0)))
    off = (0.0, 0.0, 0.0)
    arm = body_reach(1, joints, off, *(DRAWN if t < L else DOWN))
    return world(("Right Arm", 0.55), dict(joints, rShoulder=arm), off, HELP, HELPER.value(t)[3])


_HELP_MOTION = []


def helper_motion():
    if not _HELP_MOTION:
        _HELP_MOTION.append(helper())
        _HELP_MOTION[0].build()
    return _HELP_MOTION[0]


def lamp_hand(t, along=0.9):
    """The helper's right hand in the room."""
    m = helper_motion()
    pose, off = m.sample(min(max(t, 0.0), LENGTH))
    v = HELPER.value(t)
    return world(("Right Arm", along), {j: J(q[:3], q[3:]) for j, q in pose.items()}, tuple(off), (v[0], v[2]), v[3])


def star_hand(m, t, part="Left Arm", along=0.9):
    pose, off = m.sample(min(max(t, 0.0), LENGTH))
    v = STAR.value(t)
    return world((part, along), {j: J(q[:3], q[3:]) for j, q in pose.items()}, tuple(off), (v[0], v[2]), v[3])


GRIP = 1.12  # the fist's middle over the lantern's


def lantern(m, t):
    """Where the lantern hangs, and which way it looks: from the hand that has it, at what it is pointed at."""
    mine, theirs = lamp_hand(t), star_hand(m, t)
    u = ease((t - TAKE - 0.1) / (TURNED - 0.12 - TAKE))
    hand = mine * (1 - u) + theirs * u if t > TAKE else mine
    if t > TURNED:
        hand = theirs
    at = hand + np.array([0.0, -GRIP, 0.0])
    q = lit(t)
    yaw = facing((at[0], at[2]), (q[0], q[2])) if t < I else facing((at[0], at[2]), (STAR.value(t)[0], STAR.value(t)[2]))
    flat = math.hypot(q[0] - at[0], q[2] - at[2])
    pitch = math.degrees(math.atan2(q[1] - at[1], flat))
    if t > TAKE:
        to = facing((at[0], at[2]), HELP)
        up = math.degrees(math.atan2(4.55 - at[1], math.hypot(at[0] - HELP[0], at[2] - HELP[1]) - 0.9))
        pitch = 8.0 + (up - 8.0) * u
        # (round by the side the lens faces us)
        yaw = 180.0 * (1 - u) + (to % 360.0 if to % 360.0 < 180.0 else to % 360.0 - 360.0) * u
    swing = 0.0
    for t0, k in ((PLUCK, 9.0), (TURNED - 0.1, 5.0)):
        if t > t0:
            swing += k * math.exp(-3.0 * (t - t0)) * math.sin(11 * (t - t0))
    return at, (max(-12.0, min(50.0, pitch)), yaw, swing)


def strings(helper_t, m, t):
    """The string at time t, as lists of points in the room (the game draws its own: WinCaseClosed.luau; this is for stills)."""
    end = lamp_hand(t, 0.55)
    hook = {1: None, 2: None, 3: None}
    if 4.05 <= t < PLUCK:
        hook[1] = star_hand(m, t, "Right Arm")
    if C <= t < D:
        hook[1] = star_hand(m, t)
    if 9.4 <= t < GRAB:
        hook[2] = star_hand(m, t)
    if F <= t < TAKE:
        hook[3] = star_hand(m, t)
    ring = [S2 + np.array([NECK * math.cos(a), 0, NECK * math.sin(a)]) for a in (2 * math.pi * k / 10 for k in range(11))]
    out = []
    for a, b, h in ((S0, S1, hook[1]), (S1, S2, hook[2]), (S2, end, hook[3])):
        out.append([a, h, b] if h is not None else [a, b])
    return [*out, ring]


def things(shot, m):
    shot.prop("CaseBoard").at(0.0, w(*BOARD), (0, 180, 0))
    shot.prop("CasePhoto").at(0.0, w(0.35, 5.57, -7.53), (0, 180, 2))
    shot.prop("BureauFloorLamp").at(0.0, w(S1[0], 0, S1[2]), (0, 200, 0))
    # the coat with the string round its neck: turned by the shoulder
    for name, y, lift in (("HallCoatStand", 0.0, 0.0), ("HallHat", 6.62, 0.0)):
        coat = shot.prop(name)
        base = 190 if name == "HallCoatStand" else 186
        coat.at(0.0, w(COAT[0], y, COAT[1]), (0, base, 0), "linear").at(GRAB, w(COAT[0], y, COAT[1]), (0, base, 0), "linear")
        coat.at(GRAB + 0.28, w(COAT[0], y, COAT[1]), (0, base + 74, 0), "out").at(GRAB + 0.6, w(COAT[0], y, COAT[1]), (0, base + 62, 0), "smooth")
        coat.at(LENGTH, w(COAT[0], y, COAT[1]), (0, base + 62, 0), "linear")
    # the desk in the middle of it all
    shot.prop("StudyDesk").at(0.0, w(0.6, 0, -0.5), (0, 90, 0))
    shot.prop("CaseFiles", scale=0.62).at(0.0, w(0.75, 2.7, 0.5), (0, 100, 0))
    shot.prop("CaseFolder").at(0.0, w(0.55, 2.7, -1.7), (0, 74, 0))
    shot.prop("BankerLamp").at(0.0, w(0.7, 2.7, 1.95), (0, 60, 0))
    shot.prop("DeskPhone").at(0.0, w(0.4, 2.7, -2.9), (0, 80, 0))
    # the photos on the string: they swing a little; the middle one is taken by its corner
    for at, which in PHOTOS:
        p = S0 + (S1 - S0) * at if at <= 1 else S1 + (S2 - S1) * (at - 1)
        yaw = math.degrees(math.atan2(-(S1 - S0)[0], (S1 - S0)[2])) + 90 if at <= 1 else 0
        yaw = 90 - 7.7 if at <= 1 else 3.4
        photo = shot.prop(f"StringPhoto{which + 1}")
        lean = [(0.0, 0.0)]
        if which == 1:
            lean = [(0.0, 0.0), (7.4, 0.0), (7.75, 9.0), (E - 0.01, 10.0), (E, 0.0)]
        for t, a in lean:
            r = math.radians(yaw)
            out = 0.69 * math.sin(math.radians(a))
            photo.at(t, w(p[0] - out * math.sin(r), p[1] - 0.69 * math.cos(math.radians(a)), p[2] - out * math.cos(r)), (a, yaw, 0), "smooth")
        photo.at(LENGTH, w(p[0], p[1] - 0.69, p[2]), (0, yaw, 0), "smooth")
    # the lantern: in one hand, then in the other
    lamp = shot.prop("CaseLantern")
    cuts = (B, C, D, E, F, G, HH, I, L)
    n = int(LENGTH / 0.08)
    for t in sorted({round(k * 0.08, 3) for k in range(n + 1)} | set(cuts) | {round(c - 0.01, 3) for c in cuts} | {LENGTH}):
        at, rot = lantern(m, t)
        lamp.at(t, w(*at), rot, "linear")
    # the cuff: open in their hand; on the wrist
    cuff = shot.prop("Cuff", show=(16.7, LENGTH), scale=0.98)

    def ring(mot, path, part, along, t):
        pose, off = mot.sample(t)
        joints = {j: J(q[:3], q[3:]) for j, q in pose.items()}
        a = math.radians(path.value(t)[3])
        turn = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
        v = path.value(t)
        return world((part, along), joints, tuple(off), (v[0], v[2]), v[3]), turn @ posekit.fk(joints, tuple(off))[part][:3, :3]

    for k in range(int((LENGTH - 16.7) / 0.05) + 1):
        t = round(16.7 + 0.05 * k, 3)
        if t < CLICK:
            p, r = ring(m, STAR, "Right Arm", 1.45, t)
            r = r @ posekit.rx(90)
        else:
            p, r = ring(helper_motion(), HELPER, "Right Arm", 0.62, t)
        cuff.at(t, w(*p), posekit.euler(r), "linear")


def make():
    shot = Shot("WinCaseClosed", "Sets", LENGTH, note="A shop win: one red string, round the room, to the hand that holds the lamp.")
    shot.room = (OX - 8.0, OZ - 7.9, OX + 8.0, OZ + 7.6, 11.6)
    m = victim()
    m.build()
    me = shot.actor("victim", m)
    me.path = STAR_IN_SET(STAR)
    him = shot.actor("agent:1", helper_motion(), extra=True)
    him.path = STAR_IN_SET(HELPER)
    things(shot, m)
    shot.lamp_at = lambda t: (w(*lantern(m, t)[0]), lantern(m, t)[1])
    shot.string_at = lambda t: [[w(*p) for p in line] for line in strings(None, m, t)]

    dolly = framing.dolly
    shot.subjects.append((0.0, LENGTH, None, True))
    # A: from beside the board: the face, the lamp behind them
    dolly(shot, 0.0, B, w(3.8, 4.55, -6.95), w(3.35, 4.5, -6.9), w(-0.3, 4.4, -5.0), w(-0.3, 4.45, -5.0), fov0=43, fov1=41, shake=0.2, seed=1)
    # B: from over the cabinet: the finger along the string to the pin, and off the board
    dolly(shot, B, C, w(6.1, 6.3, -4.7), w(6.2, 6.1, -4.3), w(2.8, 4.75, -6.9), w(3.3, 4.55, -6.6), fov0=44, fov1=46, shake=0.25, seed=2)
    # C: down the string, they come
    dolly(shot, C, D, w(4.75, 3.7, 6.6), w(4.55, 3.8, 7.2), w(4.3, 4.2, -4.0), w(4.4, 4.2, 0.0), fov0=42, fov1=46, shake=0.4, seed=3)
    # D: the photo
    dolly(shot, D, E, w(3.0, 4.15, 1.1), w(3.3, 4.05, 1.35), w(5.4, 3.75, 2.75), w(5.4, 3.72, 2.75), fov0=42, fov1=34, shake=0.15, seed=4)
    # E: the figure on one side, them coming to it from the other
    dolly(shot, E, F, w(-7.2, 5.9, -0.6), w(-7.0, 5.9, -0.1), w(-0.6, 4.0, 4.6), w(-2.0, 4.1, 4.7), fov0=48, fov1=45, shake=0.35, seed=5)
    # F: the whole of it, from above
    dolly(shot, F, G, w(6.9, 10.2, -5.2), w(6.5, 9.9, -5.4), w(-0.9, 2.6, 0.7), w(-1.2, 2.6, 0.0), fov0=58, fov1=56, shake=0.1, seed=6)
    # G: with the hand, from the window's side
    dolly(shot, G, HH, w(-7.0, 5.0, -0.9), w(-6.7, 4.85, -2.1), w(-3.7, 4.3, -1.1), w(-3.6, 4.2, -2.55), fov0=48, fov1=42, shake=0.2, seed=7)
    # H: the face, past the lamp
    dolly(shot, HH, I, w(-0.5, 4.05, -4.3), w(-0.7, 4.1, -4.0), w(-2.6, 4.4, -0.95), w(-2.5, 4.5, -0.95), fov0=40, fov1=36, shake=0.15, seed=8)
    # I: past their shoulder, at the one with the lamp
    dolly(shot, I, L, w(1.7, 5.0, -1.4), w(1.3, 4.9, -1.6), w(-2.6, 4.15, -3.0), w(-2.7, 4.2, -3.2), fov0=46, fov1=43, shake=0.2, seed=9)
    # L: across the wrist, at them
    dolly(shot, L, LENGTH, w(-0.2, 5.0, -5.4), w(-0.45, 5.0, -5.1), w(-2.75, 3.95, -1.6), w(-2.75, 4.05, -1.5), fov0=44, fov1=41, shake=0.15, seed=10)

    shot.grade = (0.0, 0.0, 0.0, (255, 253, 248))
    warm, moon, bulb = (255, 226, 186), (160, 184, 236), (255, 214, 160)
    # the room: the desk's lamp, the standing lamp, the moon through the blinds, a lamp's worth of nothing so no wall is black
    shot.light("point", w(0.7, 4.3, 1.7), color=bulb, brightness=0.35, range=8, shadows=False)
    shot.light("point", w(S1[0], 5.6, S1[2] + 0.2), color=bulb, brightness=0.45, range=9, shadows=False)
    shot.light("spot", w(-7.6, 8.4, -1.0), w(1.0, 1.0, -1.0), color=moon, brightness=1.0, range=22, angle=60)
    shot.light("point", w(1.5, 9.4, -4.6), color=warm, brightness=0.1, range=18, shadows=False)
    shot.light("point", w(-1.5, 9.4, 3.6), color=moon, brightness=0.12, range=18, shadows=False)
    # them, coming down the string; the two of them at the end of it
    shot.light("point", w(4.2, 5.4, 6.2), color=bulb, brightness=0.45, range=12, shadows=False, show=(C, D))
    shot.light("spot", w(-7.4, 7.4, 1.0), w(-2.6, 3.8, -2.4), color=moon, brightness=0.8, range=14, angle=60, shadows=False, show=(G, LENGTH))
    shot.light("point", w(-1.4, 4.7, -2.9), color=warm, brightness=0.35, range=8, shadows=False, show=(HH, LENGTH))
    # what the board throws back at a face
    shot.light("point", w(1.9, 5.2, -7.1), color=warm, brightness=0.45, range=7, shadows=False, show=(0.0, C))
    shot.event(PLUCK, "fx", name="shake", strength=0.12, dur=0.25)
    shot.event(CLICK, "fx", name="shake", strength=0.22, dur=0.2)
    return shot


class STAR_IN_SET:
    """A path worked out in the room, as the shot wants it: in the set."""

    def __init__(self, track):
        self.track = track
        self.full = False
        self.channel = track.channel

    def value(self, t):
        v = np.array(self.track.value(t), float)
        v[0] += OX
        v[2] += OZ
        return v

    def rotation(self, t):
        return self.track.rotation(t)


shot = make()
