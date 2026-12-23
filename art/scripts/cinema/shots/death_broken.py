"""A broken heart (a shop death, the style reason_heart: src/client/Presentation/SceneDeaths/Heart.luau): a scene of its own.
Plan 06 (docs/handoff/plans-2026-11-30), the owner's answer of 2026-12-22: "Redo". Reference: art/refs/cinema/DeathBroken.toml.

What it is about: a table for two at closing time. They brought half a china heart. The waiter brings the other half, on a plate.

A 0.0-2.4    Across the table: alone, their half in the hand; the empty chair; the window.
B 2.4-4.0    Over the empty chair: a gloved arm sets a dish down under a silver dome. They sit up, they lay their half down.
C 4.0-5.6    Past their half: the dome lifts. The other half, sent back.
D 5.6-7.2    Close: the face takes it in. Something cracks, and it is not the china.
E 7.2-8.4    From the side: down onto the cloth, one arm pushing their half toward the other. The glass goes, the candle goes.
F 8.4-12.4   From above: the halves a hand apart, the wine finding its way between them. The gloved hand leaves the bill.

The restaurant (maps/venues/sets/bistro.py): its origin is the floor under the middle of the table; they sit south, facing north."""

import math

import numpy as np

import heartshape
import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, body_reach, local_of, soft
from cinema.shot import Shot
from maps.venues.sets.plan import BISTRO
from motion import Motion

LENGTH = 12.4
B, C, D, E, F = 2.4, 4.0, 5.6, 7.2, 8.4
SET, LAID, LIFT = 3.0, 3.42, 4.42
CRACK = 6.3
HEAD, PUSHED, KNOCK, FELL, OUT = 7.58, 7.96, 7.74, 7.98, 8.06
BILL = 9.6
OX, OZ = BISTRO
SEAT, HIP = 3.6, 1.65  # how far from the table's middle they sit, how high the hips are
TOP = 2.25  # the cloth
TABLE = 0.9
HEART = 0.85  # the halves' scale
PLATE, PLATE_K = (-0.28, -0.6), 0.72
GLASS = (-0.95, 0.42)
CANDLE = (0.86, -1.18)
MINE = 0.72  # their half: its middle's x on the cloth
MINE_Z0, MINE_Z1 = 0.62, -0.5  # ... laid down, and pushed
WAITS, LIFTS, PAYS = (-3.05, -2.0), (-2.4, -2.0), (-2.7, -3.75)  # where the waiter stands

# A half lying on its back, its notch to the north, as seen from above: the prop's -x is the right side of the picture.
FLAT = np.array([[-1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, -1.0, 0.0]])


def w(x, y, z):
    return (OX + x, y, OZ + z)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def span(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def between(a, b, u):
    """The turn a share u of the way from a to b, the short way round."""
    d = a.T @ b
    angle = math.acos(max(-1.0, min(1.0, (np.trace(d) - 1) / 2)))
    if angle < 1e-6:
        return a
    axis = np.array([d[2, 1] - d[1, 2], d[0, 2] - d[2, 0], d[1, 0] - d[0, 1]]) / (2 * math.sin(angle))
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return a @ (np.eye(3) + math.sin(angle * u) * k + (1 - math.cos(angle * u)) * (k @ k))


def arm_of(m, t, place, yaw, side="Right Arm"):
    """An arm in the restaurant's frame: its turn, and the end of its fist."""
    pose, off = m.sample(t)
    arm = posekit.fk({j: J(v[:3], v[3:]) for j, v in pose.items()}, off)[side]
    r = posekit.ry(yaw)
    return r @ arm[:3, :3], r @ (arm @ np.array([0.0, -1.0, 0.0, 1.0]))[:3] + np.array([place[0], 0.0, place[1]])


def victim():
    m = Motion("DeathBroken_victim", LENGTH, note="A broken heart: a table for two, one of them came.")
    me = (0.0, SEAT)

    def key(t, how, lean, turn=0.0, roll=0.0, neck=(0, 0, 0), right=None, left=None, legs=62.0, back=0.0, yaw=0.0):
        """Sitting; right / left: (a point of the restaurant the fist's middle is on, the forearm's way) or an arm's value.
        yaw: the whole of them turned on the seat (+ brings the right shoulder forward)."""
        torso = posekit.ry(yaw) @ posekit.rx(lean) @ posekit.ry(turn) @ posekit.rz(roll)
        root = posekit.euler(torso)
        hip = (posekit.fk(dict(root=root))["Torso"] @ np.array([0.0, -1.0, 0.0, 1.0]))[:3]
        rest = (posekit.fk({})["Torso"] @ np.array([0.0, -1.0, 0.0, 1.0]))[:3]
        off = tuple(float(v) for v in rest - hip + np.array([0.0, HIP - 2.0, back]))
        joints = dict(root=root, rHip=J(posekit.euler(torso.T @ posekit.ry(yaw * 0.4) @ posekit.rx(legs) @ posekit.rz(4))),
                      lHip=J(posekit.euler(torso.T @ posekit.ry(yaw * 0.4) @ posekit.rx(legs) @ posekit.rz(-4))))
        arms = []
        for side, goal in ((1, right), (-1, left)):
            if isinstance(goal, tuple):
                goal = body_reach(side, joints, off, local_of(me, 0.0, goal[0]), goal[1])
            arms.append(goal)
        m.key(t, how, offset=off, neck=neck, rShoulder=arms[0], lShoulder=arms[1], **joints)

    up = ((0.72, 3.5, 1.95), (-0.36, 0.3, -0.88))  # their half held up before them, the elbow by the plate's place
    rest_l = ((-0.72, 2.82, 1.8), (0.35, -0.12, -0.93))  # the left forearm along the cloth's edge
    rest_r = ((0.85, 2.82, 1.8), (-0.3, -0.12, -0.95))
    lay = ((0.86, 2.86, 1.36), (-0.3, -0.2, -0.93))
    # A: alone. The half, the chair, the half again; the shoulders go down a little more each time
    key(0.0, "smooth", -15, -3, 0, (-9, -12, -4), up, rest_l)
    key(0.8, "smooth", -16, -3, 0, (-11, -13, -5), ((0.72, 3.46, 1.95), up[1]), rest_l)
    key(1.15, "smooth", -13, 0, 0, (7, 3, 0), ((0.76, 3.4, 1.98), up[1]), rest_l)
    key(1.62, "smooth", -12, 0, 0, (8, 3, 0), ((0.76, 3.36, 1.98), up[1]), rest_l)
    key(2.05, "smooth", -20, -3, 2, (-14, -10, -5), ((0.74, 3.22, 1.9), up[1]), rest_l)
    key(B, "smooth", -20, -3, 2, (-14, -10, -5), ((0.74, 3.22, 1.9), up[1]), rest_l)
    # B: somebody is there. The eyes go up the arm, the back straightens, the half goes down on the cloth
    key(B + 0.2, "out", -9, 4, 0, (9, 27, 3), ((0.76, 3.3, 1.95), up[1]), rest_l)
    key(SET - 0.02, "smooth", -8, 4, 0, (6, 24, 2), ((0.78, 3.28, 1.9), up[1]), rest_l)
    key(LAID, "smooth", -22, 0, 0, (4, 4, 0), lay, rest_l)
    key(LAID + 0.14, "smooth", -21, 0, 0, (6, 4, 0), lay, rest_l)
    key(C - 0.02, "smooth", -13, 0, 0, (4, 5, 2), rest_r, rest_l)
    # C: leaning in to see it
    key(LIFT, "smooth", -15, 0, 0, (2, 4, 2), rest_r, rest_l)
    key(LIFT + 0.5, "smooth", -19, 0, 0, (-4, 5, 2), rest_r, rest_l)
    key(D - 0.02, "smooth", -20, 0, 0, (-6, 5, 2), rest_r, rest_l)
    # D: down at it, up at the chair, down at it
    key(D + 0.12, "smooth", -17, 0, 0, (-7, 5, 1), rest_r, rest_l)
    key(6.0, "smooth", -14, 0, 0, (5, 0, 0), rest_r, rest_l)
    key(CRACK - 0.06, "smooth", -14, 0, 0, (4, 0, 0), rest_r, rest_l)
    # it cracks: a jolt back, and the hand is on it
    chest = lambda lean: J((66 - lean * 0.2, 0, -46), (-0.12, 0.0, -0.18))  # noqa: E731
    key(CRACK + 0.05, "snap", -4, 2, 0, (13, 0, 2), rest_r, rest_l)
    key(CRACK + 0.24, "out", -11, 4, 0, (-8, -2, 3), chest(-11), rest_l)
    key(6.86, "smooth", -20, 5, 2, (-15, -3, 5), chest(-20), rest_l)
    key(E - 0.02, "smooth", -15, 4, 3, (2, -2, 6), chest(-15), rest_l)
    # E: nothing holds them up. The cheek on the cloth, the arm out toward the other half
    key(E + 0.12, "in", -17, 3, 3, (6, -2, 6), chest(-17), rest_l)
    down_l = ((-1.12, 2.8, 1.1), (0.1, 0.02, -0.99))
    out_r = lambda z: ((0.92, 2.8, z), (-0.12, 0.04, -0.99))  # noqa: E731
    key(HEAD, "in", -50, 0, 0, (-14, -34, 0), out_r(1.3), ((-1.2, 3.1, 1.6), down_l[1]), yaw=10)
    key(HEAD + 0.1, "out", -47, 0, 1, (-10, -36, 2), out_r(1.05), down_l, yaw=12)
    key(KNOCK, "in", -50, 0, 0, (-14, -38, 0), out_r(0.85), down_l, yaw=18)
    key(PUSHED, "out", -54, 0, 0, (-14, -38, 0), out_r(-0.1), down_l, yaw=27)
    key(F + 0.3, "smooth", -54, 0, 0, (-14, -39, 0), out_r(-0.1), down_l, yaw=27)
    key(F + 0.7, "smooth", -53, 0, 0, (-14, -40, 0), out_r(0.1), down_l, yaw=25)  # (the hand gives up)
    key(LENGTH, "smooth", -53, 0, 0, (-14, -40, 0), out_r(0.1), down_l, yaw=25)
    alive(m, 0.5, seed=4, t0=0.0, t1=CRACK - 0.2)
    return m


def waiter():
    """The waiter: a sleeve, a glove, a dark front. The face is never in the picture."""
    m = Motion("DeathBroken_waiter", LENGTH, note="The waiter of A broken heart: serves, lifts the dome, leaves the bill.")

    def key(t, how, lean, place, yaw, right=None, left=None, turn=0.0, neck=(0, 0, 0)):
        joints = dict(root=(lean, turn, 0))
        arms = []
        for side, goal in ((1, right), (-1, left)):
            if isinstance(goal, tuple):
                goal = body_reach(side, joints, (0.0, 0.0, 0.0), local_of(place, yaw, goal[0]), goal[1])
            arms.append(goal or J((4, 0, 4 * side)))
        m.key(t, how, neck=neck, rShoulder=arms[0], lShoulder=arms[1], **joints)

    back = J((-14, 0, -12))  # (the other hand behind the back)
    rim = lambda dx, y: ((PLATE[0] - 1.02 + dx, y, PLATE[1]), (0.93, -0.36, 0.05))  # noqa: E731
    key(0.0, "smooth", -4, WAITS, -90, rim(-0.6, 3.5), back)
    key(B, "smooth", -4, WAITS, -90, rim(-0.6, 3.5), back)
    key(SET - 0.12, "smooth", -13, WAITS, -90, rim(0.0, 2.98), back, neck=(-8, 0, 0))
    key(SET, "in", -14, WAITS, -90, rim(0.0, 2.82), back, neck=(-8, 0, 0))
    key(SET + 0.2, "smooth", -14, WAITS, -90, rim(0.0, 2.82), back, neck=(-8, 0, 0))
    key(SET + 0.62, "smooth", -3, WAITS, -90, rim(-0.8, 3.1), back)
    key(C - 0.02, "smooth", 0, WAITS, -90, J((20, 0, 4)), back)
    knob = lambda dx, y, dz=0.0: ((PLATE[0] - 0.42 + dx, y, PLATE[1] + dz), (0.99, -0.06, 0.02))  # noqa: E731
    key(C, "smooth", -9, LIFTS, -90, knob(0, 3.5), back)
    key(LIFT, "smooth", -9, LIFTS, -90, knob(0, 3.5), back)
    key(LIFT + 0.34, "smooth", -6, LIFTS, -90, knob(-0.06, 4.15), back)
    key(LIFT + 0.8, "smooth", 0, LIFTS, -90, knob(-0.55, 5.0, 0.2), back)
    key(D - 0.02, "smooth", 0, LIFTS, -90, knob(-0.7, 5.2, 0.3), back)
    # F: the bill, by their glass
    pay = lambda y, z: ((-1.0, y, z), (0.1, -0.5, 0.86))  # noqa: E731
    key(D, "smooth", 0, PAYS, 180, J((-14, 0, 12)), J((30, 0, -4)))
    key(BILL - 0.55, "smooth", -2, PAYS, 180, J((-14, 0, 12)), pay(3.9, -2.6))
    key(BILL, "smooth", -14, PAYS, 180, J((-14, 0, 12)), pay(2.9, -1.66))
    key(BILL + 0.24, "smooth", -14, PAYS, 180, J((-14, 0, 12)), pay(2.9, -1.66))
    key(BILL + 0.8, "smooth", 0, PAYS, 180, J((-14, 0, 12)), pay(3.9, -3.0))
    key(LENGTH, "smooth", 0, PAYS, 180, J((-14, 0, 12)), J((10, 0, -4)))
    return m


def half_at(side, middle, flat=FLAT):
    """Where a half's own middle is, for the whole heart's middle at `middle`, lying on the cloth."""
    x, y = heartshape.middle(side)
    return np.array([middle[0] + x * HEART, middle[1], middle[2] - y * HEART])


def heart_paths(shot, m, server):
    lying = 0.2 * HEART
    mine = shot.prop("HeartHalfRight", scale=HEART)
    hers = shot.prop("HeartHalfLeft", show=(C, LENGTH), scale=HEART)
    on_plate = np.array([PLATE[0] + 0.02, TOP + 0.05 * PLATE_K + lying, PLATE[1]])
    hers.at(0.0, w(*on_plate), posekit.euler(FLAT), "linear")
    # In the hand: held by its tip, the red side to them. One grip until it is laid down.
    r0, p0 = arm_of(m, 0.0, (0.0, SEAT), 0.0)
    stands = posekit.ry(-128) @ posekit.rz(6)
    grip_turn = r0.T @ stands
    grip = r0.T @ np.array([-0.04, 0.52, -0.1])
    laid = np.array([MINE, TOP + lying, MINE_Z0])
    fist = lambda t: arm_of(m, t, (0.0, SEAT), 0.0)  # noqa: E731
    push = lambda t: fist(t)[1][2]  # noqa: E731
    gap = push(PUSHED) - MINE_Z1
    for i in range(int(LENGTH * 30) + 1):
        t = round(i / 30, 4)
        r, p = fist(t)
        at, turn = p + r @ grip, r @ grip_turn
        u = ease(span(t, SET + 0.02, LAID))
        if u > 0:
            at, turn = at * (1 - u) + laid * u, between(turn, FLAT, u)
        if t >= LAID:
            at, turn = laid.copy(), FLAT
        if t > HEAD:
            best = min(push(HEAD + (min(t, PUSHED) - HEAD) * k / 12) for k in range(13)) - gap
            at[2] = min(MINE_Z0, best)
            turn = posekit.ry(-7 * (MINE_Z0 - at[2])) @ FLAT
        mine.at(t, w(*at), posekit.euler(turn), "linear")


def table_paths(shot, server):
    shot.prop("DinnerTable", scale=TABLE).at(0.0, w(0, 0, 0))
    plate = shot.prop("DinnerPlate", show=(B, LENGTH), scale=PLATE_K)
    dome = shot.prop("SilverDome", show=(B, D), scale=PLATE_K)
    rest = np.array([PLATE[0], TOP, PLATE[1]])
    over = np.array([0.0, 0.05, 0.0])
    grip = rest - arm_of(server, SET, WAITS, -90)[1]
    knob = rest + over - arm_of(server, LIFT, LIFTS, -90)[1]
    for i in range(int(B * 30), int(D * 30) + 1):
        t = round(i / 30, 4)
        at = rest
        if t < SET:
            at = arm_of(server, t, WAITS, -90)[1] + grip
            at[1] = max(TOP, at[1])
        plate.at(t, w(*at), (0, 0, 0), "linear")
        lid, tip = at + over, 0.0
        if t > LIFT:
            lid = arm_of(server, t, LIFTS, -90)[1] + knob
            tip = 16 * ease(span(t, LIFT, LIFT + 0.5))
        dome.at(t, w(*lid), (0, 0, tip), "linear")
    candle = shot.prop("DinnerCandle", scale=TABLE)
    candle.at(0.0, w(CANDLE[0], TOP, CANDLE[1]))
    # The glass: every beat of the heart is a ring in the wine; then the elbow has it over
    glass = shot.prop("WineGlass", scale=TABLE)
    wine = shot.prop("WineFill", show=(0.0, KNOCK + 0.12), scale=TABLE)
    foot = 0.32 * TABLE
    beats = [0.5, 1.5, 2.45, 3.3, 4.1, 4.85, 5.5, 6.0]
    for i in range(int(LENGTH * 30) + 1):
        t = round(i / 30, 4)
        shiver = 0.0
        for b in beats:
            if t >= b:
                shiver += 3.4 * math.exp(-(t - b) * 6) * math.sin((t - b) * 34)
        a = 90 * span(t, KNOCK, FELL) ** 2.2
        if t > FELL:
            s = t - FELL
            a = 90 - 9 * math.exp(-s * 7) * abs(math.sin(s * 17))
        turn = posekit.rz(-a)
        hinge = np.array([GLASS[0] + foot, TOP, GLASS[1]])
        at = hinge + turn @ np.array([-foot, 0.0, 0.0])
        roll = 0.0
        if t > FELL:
            s = t - FELL
            roll = 14 * math.exp(-s * 2.2) * math.sin(s * 6)
            at[2] += roll * 0.005
        glass.at(t, w(*at), posekit.euler(posekit.rx(roll) @ turn), "linear")
        if t <= KNOCK + 0.14:
            wine.at(t, w(*(at + turn @ np.array([0.0, 0.69 * TABLE, 0.0]))), posekit.euler(turn @ posekit.rz(shiver)), "linear")
    # The bill: in the glove, then by the glass's place
    bill = shot.prop("PaperSheet", show=(F, LENGTH), scale=0.54)
    bill.print("TABLE FOR 2\nSERVED: 1", 0.6, 0.4, y=0.06, color=(30, 28, 28), font="SpecialElite")
    down = np.array([-0.93, TOP + 0.07, -1.08])  # (one edge on the plate's rim)
    flat = posekit.ry(9) @ posekit.rz(13)
    r1, p1 = arm_of(server, BILL, PAYS, 180, "Left Arm")
    hold = down - p1
    for i in range(int(F * 30), int(LENGTH * 30) + 1):
        t = round(i / 30, 4)
        at, turn = down, flat
        if t < BILL:
            _, p = arm_of(server, t, PAYS, 180, "Left Arm")
            at = p + hold
            turn = posekit.rx(24 * (1 - ease(span(t, BILL - 0.4, BILL)))) @ flat
        bill.at(t, w(*at), posekit.euler(turn), "linear")


def make():
    shot = Shot("DeathBroken", "Sets", LENGTH, note="A shop death: a broken heart, a table for two at closing time.")
    shot.room = (OX - 8.4, OZ - 6.4, OX + 7.4, OZ + 9.0, 9.8)
    m, server = victim(), waiter()
    m.build()
    server.build()
    shot.actor("victim", m).mark(0.0, w(0, 0, SEAT), 0.0, "linear")
    extra = shot.actor("waiter", server, extra=True, show=(B, LENGTH))
    aside = (-3.0, -40.0)  # (away between the times they are needed)
    for t0, t1, place, yaw in ((0.0, C, WAITS, -90), (C, D, LIFTS, -90), (D, F, aside, 180), (F, LENGTH, PAYS, 180)):
        extra.mark(t0, w(place[0], 0, place[1]), yaw, "linear")
        extra.mark(t1 - 0.002, w(place[0], 0, place[1]), yaw, "linear")
    heart_paths(shot, m, server)
    table_paths(shot, server)

    framing.dolly(shot, 0.0, B, w(6.2, 4.5, -3.3), w(5.4, 4.3, -2.7), w(-0.3, 3.3, 0.7), w(-0.2, 3.35, 1.0), fov0=50, fov1=46, shake=0.4, seed=1,
                  cut=False)
    framing.dolly(shot, B, C, w(0.25, 4.7, -4.5), w(0.1, 4.55, -3.9), w(-0.25, 3.5, 1.6), w(-0.15, 3.45, 1.6), fov0=42, fov1=39, shake=0.4,
                  seed=2)
    framing.dolly(shot, C, D, w(0.05, 4.05, 1.5), w(0.0, 3.8, 1.25), w(0.02, 2.6, -0.62), w(0.05, 2.3, -0.42), fov0=50, fov1=46, shake=0.3,
                  seed=3)
    framing.dolly(shot, D, E, w(1.15, 3.75, -1.1), w(0.85, 3.65, -0.3), w(-0.05, 3.75, 3.1), w(-0.05, 3.6, 2.9), fov0=38, fov1=35, shake=0.4,
                  seed=4)
    framing.dolly(shot, E, F, w(-0.35, 3.45, -2.5), w(-0.3, 3.15, -2.2), w(0.1, 3.1, 1.6), w(0.15, 2.55, 0.6), fov0=52, fov1=50, shake=0.7, seed=5)
    framing.dolly(shot, F, LENGTH, w(0.05, 8.0, 1.3), w(0.05, 8.8, 1.55), w(0.0, 2.3, -0.35), w(0.0, 2.3, -0.15), fov0=36, fov1=36, shake=0.2,
                  seed=6)

    shot.grade = (0.12, -0.02, -0.03, (255, 244, 232))
    # the candle on them until it goes; the window's cold light under it all the time; a warm edge from the bar behind
    shot.light("point", w(0.5, 3.9, -0.7), color=(255, 178, 96), brightness=2.6, range=9, shadows=False, show=(0.0, OUT), flicker=0.25)
    shot.light("spot", w(-7.6, 7.6, 0.6), w(0.0, 2.4, 0.8), color=(150, 184, 255), brightness=2.4, range=20, angle=58)
    shot.light("spot", w(2.6, 8.6, 6.4), w(0.0, 3.4, 2.6), color=(255, 186, 120), brightness=2.0, range=14, angle=50, show=(0.0, F))
    shot.light("spot", w(-3.0, 9.4, -1.2), w(0.0, 2.2, 0.2), color=(170, 196, 255), brightness=2.2, range=14, angle=60, show=(F, LENGTH))

    shot.event(HEAD, "fx", name="shake", strength=0.35, dur=0.25)
    shot.event(BILL + 0.4, "card", key="death", dur=LENGTH - BILL - 0.4)
    return shot


shot = make()
