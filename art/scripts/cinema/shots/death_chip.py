"""Choked on a potato chip (a shop death, the style reason_chip: src/client/Presentation/SceneDeaths/Chip.luau): a scene of its own.
Plan 06 (docs/handoff/plans-2026-11-30), the owner's answer of 2026-12-22: "Fix (keep the idea)". Staging: art/refs/deaths/chip.md.
Reference: art/refs/cinema/DeathChip.toml. The nod: Death Note's "I'll take a potato chip... and EAT IT!", which our RoleDiavolo
plays straight; here it goes down the wrong way.

What it is about: to the hidden camera they are only eating a chip, so they make it the grandest chip ever eaten; now they need that
same camera to notice them.

A 0.0-2.3    The hidden camera's picture: a student at a desk, writing, a hand in the bag.
B 2.3-4.4    Across the desk: the eyes slide to the bookcase, and back. The hand goes into the bag.
C 4.4-6.6    Low: "I'll take a potato chip..." it goes up into the lamplight like a chalice.
D 6.6-7.9    Up out of the chair, the camera round them, the longest way there is from a bag to a mouth.
E 7.9-9.3    "...and EAT IT!"
F 9.3-11.3   The room is a room again. They chew. They stop chewing.
G 11.3-13.4  Over the hidden camera: here they come, waving at it.
H 13.4-14.5  Its picture: a face and a hand, right at the glass. Off the shelf it goes.
I 14.5-18.0  The floor: down they go; and out comes the last piece, and rolls to the lens, and lies down.

The bedroom (maps/venues/sets/bedroom.py): its origin is the floor where they sit, facing north."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, body_reach, kneel, soft, walking
from cinema.shot import Shot
from emotes.kit import reach
from maps.venues.sets.plan import BEDROOM
from motion import Motion

LENGTH = 18.0
B, C, D, E, F, G, H, I = 2.3, 4.4, 6.6, 7.9, 9.3, 11.3, 13.4, 14.5
SAID = 4.7
BITE = 8.45
STOP = 10.15
GO, THERE = 11.55, 13.15  # to the bookcase
SLAP = 14.18
CHIN = 15.2  # the chin on the boards
OUT = 15.3
OX, OZ = BEDROOM
TOP = 2.7
HIP, LEGS = 2.15, 52
CAM = (-7.95, 4.5, -3.65)  # the hidden camera's foot on the bookcase
LENS = (-7.58, 4.96, -3.52)
BAG = (-1.8, -2.2)
AT_CAM = (-5.35, -3.45)
DOWN = (-5.3, -0.7)
BOOK = (0.3, -1.72)
MOUTH_L = reach(-1, (-0.05, 1.0, -0.58), direction=(0.55, 0.55, -0.6))


def w(x, y, z):
    return (OX + x, y, OZ + z)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def span(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def stand(lean, open_=5.0):
    return dict(rHip=J((-lean + 3, 0, open_), (0, 0, 0)), lHip=J((-lean - 4, 0, -open_), (0, 0, 0)))


def victim():
    m = Motion("DeathChip_victim", LENGTH, note="Choked on a potato chip: the grandest one ever eaten.")

    def arms(joints, off, right, left):
        out = []
        for side, goal in ((1, right), (-1, left)):
            if isinstance(goal, tuple):
                goal = body_reach(side, joints, off, goal[0], goal[1])
            out.append(goal)
        return dict(rShoulder=out[0], lShoulder=out[1])

    def sit(t, how, lean=-8.0, turn=0.0, roll=0.0, neck=(0, 0, 0), right=None, left=None):
        joints = dict(root=(lean, turn, roll), rHip=J((LEGS - lean * 0.5, -turn, 4)), lHip=J((LEGS - lean * 0.5, -turn, -4)))
        off = (0.0, HIP - 2.0, 0.0)
        m.key(t, how, offset=off, neck=neck, **joints, **arms(joints, off, right or rest_r, left or rest_l))

    def up(t, how, root=(0, 0, 0), neck=(0, 0, 0), right=None, left=None, open_=6.0, lift=0.0, shift=(0.0, 0.0)):
        joints = dict(root=root, **stand(root[0], open_))
        off = tuple(float(v) for v in posekit.on_floor(joints, (0.0, 0.0, 0.0)))
        off = (off[0] + shift[0], off[1] + lift, off[2] + shift[1])
        m.key(t, how, offset=off, neck=neck, **joints, **arms(joints, off, right or J((5, 0, 9)), left or J((4, 0, -8))))

    pen = lambda x, z, y=0.55: ((BOOK[0] + 0.25 + x, TOP + y, BOOK[1] + 0.35 + z), (-0.3, -0.6, -0.75))  # noqa: E731
    rest_r = ((1.05, TOP + 0.45, -1.35), (-0.15, -0.5, -0.85))
    rest_l = ((-0.75, TOP + 0.45, -1.4), (0.25, -0.5, -0.85))
    bag = lambda up_=0.0: ((BAG[0] + 0.02, TOP + 1.62 + up_, BAG[1] + 0.05), (-0.25, -0.62, -0.74))  # noqa: E731

    # A: the good student. A hand goes to the bag by itself and comes back; the eyes never leave the page
    t, k = 0.0, 0
    strokes = [(-0.28, -0.2), (-0.1, -0.24), (0.08, -0.2), (0.24, -0.23), (-0.26, 0.0), (-0.08, -0.03), (0.1, 0.0), (0.24, -0.02)]
    lap = J((8, 0, -8))
    lefts = [(0.0, lap), (0.45, bag(0.15)), (0.75, bag(-0.12)), (1.0, bag(0.35)), (1.45, MOUTH_L), (1.75, MOUTH_L), (2.1, lap)]

    def left_at(t):
        best = rest_l
        for a, v in lefts:
            if t >= a - 0.02:
                best = v or rest_l
        return best

    for t in sorted({round(0.15 * i, 2) for i in range(16)} | {a for a, _ in lefts}):
        x, z = strokes[k % len(strokes)]
        sit(t, "sine", -8, -2, 0, (-15 + (2.5 if 1.4 < t < 2.2 and k % 2 else 0), -3, 0), pen(x, z), left_at(t))
        k += 1
    # B: writing; the pen stops; the eyes go to the bookcase; back; the corner of the mouth; the hand into the bag
    for i in range(4):
        x, z = strokes[(i * 3) % 8]
        sit(B + 0.01 + 0.17 * i, "sine", -8, -2, 0, (-15, -3, 0), pen(x, z + 0.2))
    sit(3.0, "smooth", -7, 0, 0, (-9, 0, 0), pen(0.2, 0.2, 0.62))
    sit(3.18, "out", -6, 0, 0, (-3, 34, 2), pen(0.2, 0.2, 0.66))
    sit(3.5, "smooth", -6, 0, 0, (-3, 35, 3), pen(0.2, 0.2, 0.66))
    sit(3.68, "out", -5, 0, 0, (-4, -2, -6), pen(0.2, 0.2, 0.7))
    sit(3.95, "smooth", -7, 5, 0, (-5, 6, -5), None, bag(0.35))
    sit(4.2, "smooth", -8, 6, 0, (-7, 12, -4), None, bag(-0.12))
    sit(C - 0.02, "smooth", -8, 6, 0, (-7, 12, -4), None, bag(-0.12))
    # C: out of the bag, and up, and up; the face goes up after it
    sit(C + 0.2, "smooth", -7, 5, 0, (-5, 13, -3), None, bag(0.35))
    sit(5.2, "smooth", -2, 2, 0, (6, 14, -3), None, ((-1.05, 5.0, -1.45), (-0.05, 0.55, -0.83)))
    sit(6.0, "smooth", 3, -2, 0, (20, 15, -4), None, ((-0.95, 5.95, -1.15), (-0.02, 0.86, -0.5)))
    sit(D - 0.05, "smooth", 4, -3, 0, (23, 15, -5), None, ((-0.93, 6.05, -1.1), (-0.02, 0.88, -0.47)))
    # D: up on their feet; the arm goes out, down, back and over the top
    wide = J((84, 0, 78))
    up(D + 0.28, "out", (-6, 12, 0), (10, 10, 0), J((40, 0, 60)), ((-2.35, 5.0, -0.7), (-0.9, 0.05, -0.4)), 9)
    up(D + 0.6, "linear", (4, 26, -3), (8, 0, -4), wide, ((-2.3, 3.3, 0.55), (-0.75, -0.55, 0.36)), 10)
    up(D + 0.9, "linear", (10, 14, -5), (14, -4, 0), wide, ((-2.0, 5.9, 0.7), (-0.55, 0.62, 0.56)), 10)
    up(E, "out", (12, -4, 0), (16, 2, 0), J((70, 0, 84)), ((-0.85, 6.75, 0.15), (0.05, 0.99, 0.1)), 10)
    # E: held there. "...and EAT IT!"
    up(BITE - 0.13, "smooth", (14, -6, 0), (18, 4, 0), J((66, 0, 88)), ((-0.8, 6.8, 0.25), (0.05, 0.98, 0.16)), 10)
    up(BITE, "in", (-9, 6, 0), (20, 6, 0), J((30, 0, 40)), MOUTH_L, 10)
    up(BITE + 0.12, "out", (-11, 7, 0), (15, 6, 0), J((22, 0, 34)), MOUTH_L, 10)
    fist = J((126, 0, -34))
    up(BITE + 0.42, "out", (6, -4, 0), (13, -4, 5), J((14, 0, 26)), fist, 9)
    up(F - 0.02, "smooth", (8, -4, 0), (15, -5, 6), J((12, 0, 24)), J((130, 0, -34)), 9)
    # F: a room again, and somebody stood up in it with a fist in the air, chewing
    chew = [(9.4, 6), (9.55, 1), (9.7, 6), (9.85, 1), (10.0, 5), (STOP, 1)]
    for i, (t, n) in enumerate(chew):
        up(t, "sine", (7 - 0.8 * i, -4 + i * 0.6, 0), (12 - 2 * i - n, -4, 5 - i), J((10 - i, 0, 20 - 2 * i)), J((130 - 5 * i, 0, -34)), 8)
    up(10.42, "smooth", (1, 0, 0), (0, 0, 0), J((5, 0, 9)), J((92, 0, -26)), 7)
    up(10.52, "snap", (-7, 0, 0), (-12, 0, 0), J((14, 0, 10)), J((74, 0, -18)), 7)  # (a small cough)
    up(10.72, "out", (0, 0, 0), (3, 0, 0), J((8, 0, 9)), J((44, 0, -14)), 7)
    throat = J((104, 0, -52), (-0.1, 0.05, -0.22))
    throat_l = J((98, 0, 50), (0.1, 0.05, -0.22))
    up(10.98, "out", (4, 0, 0), (9, 0, 0), throat, J((26, 0, -16)), 7)
    up(11.12, "smooth", (4, 0, 0), (6, 4, 0), throat, throat_l, 7)
    up(G - 0.02, "out", (2, 6, 0), (0, 44, 0), throat, throat_l, 7)
    # G: there is somebody who could help. The bag goes over on the way
    up(G, "smooth", (0, 8, 0), (0, 42, 0), throat, J((40, 0, -30)), 7)
    up(GO, "smooth", (-8, 0, 0), (4, 0, 0), throat, J((70, 0, -40)), 7)
    wave = [(-158, 34), (-150, -8)]
    t, k = GO + 0.28, 0
    while t < THERE:
        up(t, "sine", (-10, 0, 5 if k % 2 else -5), (19, 0, -6 if k % 2 else 6), throat, J((158, 0, -46 if k % 2 else 4)), 6)
        t += 0.24
        k += 1
    up(THERE + 0.02, "out", (-3, 0, 0), (2, 0, 0), throat, J((120, 0, -10)), 7)
    # H: at the glass: a face, a flat hand
    glass = lambda dx, y, z: ((dx, y, z), (0.02, 0.1, -0.99))  # noqa: E731  (their own frame: ahead is -z)
    up(H, "smooth", (-4, 0, 0), (6, 0, -8), throat, glass(-0.72, 4.95, -1.35), 7)
    for i, t in enumerate((13.62, 13.76, 13.9)):
        up(t, "sine", (-5, 0, 2 - 2 * i), (10 if i % 2 else 2, 5 - 4 * i, -9 + 9 * i), throat, glass(-0.72, 4.95, -1.5 if i % 2 == 0 else -1.05), 7)
    up(SLAP - 0.1, "out", (-4, -10, 0), (3, 0, 9), throat, glass(-1.3, 5.2, -0.8), 7)
    up(SLAP, "in", (-12, 10, 0), (0, 0, 10), throat, glass(-0.2, 5.0, -1.45), 7)
    up(I - 0.02, "out", (-12, 18, 0), (-8, 0, 8), throat, glass(0.4, 4.7, -1.4), 7)
    # I: the knees, and over
    kneel(m, I, "smooth", 4, 14, rShoulder=throat, lShoulder=throat_l)
    kneel(m, I + 0.22, "smooth", 8, 20, rShoulder=throat, lShoulder=J((60, 0, -30)))
    kneel(m, I + 0.42, "in", -20, 6, rShoulder=throat, lShoulder=J((110, 0, -20)))

    def flat(t, how, neck, right, left, lift=0.0, lean=-90.0):
        joints = dict(root=(lean, 0, 0), rHip=J((3, 0, 9), (0, 0, 0)), lHip=J((-2, 0, -12), (0, 0, 0)))
        m.key(t, how, offset=(0.0, 0.5 - 3.0 + lift, -1.5), neck=neck, rShoulder=right, lShoulder=left, **joints)

    ahead = J((172, 0, -16))
    flat(CHIN, "in", (74, 0, 0), J((60, 0, 40)), ahead, 0.02)
    flat(CHIN + 0.1, "out", (90, 0, 0), J((40, 0, 50)), ahead, 0.12, -86)
    flat(CHIN + 0.24, "in", (84, 0, 5), J((26, 0, 56)), ahead)
    flat(CHIN + 0.7, "smooth", (84, 0, 7), J((24, 0, 58)), ahead)
    flat(CHIN + 1.05, "in", (80, 0, 30), J((22, 0, 60)), ahead)  # (the head goes over)
    flat(CHIN + 1.15, "out", (81, 0, 27), J((22, 0, 60)), ahead)
    flat(LENGTH, "linear", (81, 0, 27), J((22, 0, 60)), ahead)
    walking(m, GO, THERE, blend=0.25, speed=4.0, arms=False)
    alive(m, 0.5, seed=7, t0=0.0, t1=I)
    return m


def things(shot):
    still = lambda name, x, y, z, yaw, **k: shot.prop(name, **k).at(0.0, w(x, y, z), (0, yaw, 0))  # noqa: E731
    still("StudyLamp", 2.55, TOP, -3.1, 128)
    still("NotebookOpen", BOOK[0], TOP, BOOK[1], 180 + 6, scale=0.9)
    # the camera on the bookcase: not in its own picture
    still("HiddenCam", *CAM, -112, show=(B, H))
    chair = shot.prop("OfficeChair")
    for t, x, z, yaw, how in ((0.0, 0.0, 0.12, 0, "linear"), (D + 0.02, 0.0, 0.12, 0, "linear"), (D + 0.45, 1.3, 1.9, -50, "out"),
                              (E + 0.4, 1.75, 2.0, -86, "out"), (LENGTH, 1.75, 2.0, -86, "linear")):
        chair.at(t, w(x, 0.02, z), (0, yaw, 0), how)
    bag = shot.prop("CrispBag")
    rest = np.array([BAG[0], TOP, BAG[1]])
    lands = np.array([-3.5, 0.3, -2.9])
    t0, t1 = GO + 0.12, GO + 0.62
    bag.at(0.0, w(*rest), (0, -26, 0), "linear")
    for i in range(12):  # (it gives a little when a hand is in it)
        for a, b in ((0.45, 1.0), (3.95, 4.6)):
            t = a + (b - a) * i / 11
            bag.at(round(t, 3), w(*rest), (2.2 * math.sin(i * 1.7) * math.sin(math.pi * i / 11), -26, 2.0 * math.sin(i * 1.1) * math.sin(math.pi * i / 11)), "linear")
    bag.at(t0, w(*rest), (0, -26, 0), "linear")
    for i in range(1, 16):
        u = i / 15
        p = rest + (lands - rest) * u
        p[1] = rest[1] + 0.5 * u + (lands[1] - rest[1] - 0.5) * u * u
        bag.at(round(t0 + (t1 - t0) * u, 3), w(*p), (0 + 88 * u, -26 + 120 * u, 40 * math.sin(math.pi * u)), "linear")
    bag.at(t1 + 0.12, w(lands[0] - 0.2, lands[1] + 0.1, lands[2] - 0.1), (80, 100, 8), "out")
    bag.at(t1 + 0.26, w(lands[0] - 0.34, lands[1], lands[2] - 0.15), (88, 104, 0), "in")
    bag.at(LENGTH, w(lands[0] - 0.34, lands[1], lands[2] - 0.15), (88, 104, 0), "linear")
    # what came off the shelf
    still_cam = shot.prop("HiddenCam", show=(I, LENGTH))
    still_cam.at(0.0, w(-6.0, 0.34, -4.1), (0, -24, 90))
    # the last piece: out of the mouth, onto its edge, round in a curve, a coin's spin, flat
    piece = shot.prop("Chip", show=(OUT, LENGTH), scale=0.62)
    mouth = np.array(framing.part(shot, "victim", OUT, "Head")) - np.array([OX, 0, OZ]) + np.array([0.0, -0.28, -0.62])
    r = 0.2
    ends = np.array([-4.72, 0.0, -4.6])
    ROLL, FLAT_AT = OUT + 0.28, OUT + 1.15
    for i in range(int((LENGTH - OUT) * 30) + 1):
        t = round(OUT + i / 30, 4)
        if t < ROLL:
            u = span(t, OUT, ROLL)
            p = mouth + (np.array([mouth[0] + 0.12, r, -3.75]) - mouth) * u
            p[1] = mouth[1] + (r - mouth[1]) * u + 0.7 * u * (1 - u)
            turn = posekit.rx(-500 * u) @ posekit.rz(90)
        elif t < FLAT_AT:
            u = span(t, ROLL, FLAT_AT)
            v = 1 - (1 - u) ** 1.7
            a = np.array([mouth[0] + 0.12, r, -3.75])
            p = a + (ends - a) * v
            p[0] += 0.42 * math.sin(math.pi * v)
            p[1] = r
            yaw = -30 * math.cos(math.pi * v)
            turn = posekit.ry(yaw) @ posekit.rz(90 - 10 * v) @ posekit.ry(-900 * v)
        else:  # the coin's last spin: lower and faster
            s = t - FLAT_AT
            fall = min(1.0, s / 0.75)
            tilt = 80 * (1 - fall) ** 0.7
            spin = 30 + 420 * s + 620 * s * s if fall < 1 else 30 + 420 * 0.75 + 620 * 0.5625
            p = ends.copy()
            p[1] = 0.05 + r * math.sin(math.radians(tilt))
            turn = posekit.ry(spin) @ posekit.rz(tilt) @ posekit.ry(-spin * 0.8)
        piece.at(t, w(*p), posekit.euler(turn), "linear")
    # crisps on the boards by the bag
    for k, (x, z, yaw, tip) in enumerate(((-4.0, -3.7, 20, 4), (-3.9, -2.45, 100, -5), (-4.3, -2.9, 200, 3), (-3.7, -4.3, 300, -4))):
        shot.prop("Chip", show=(t1 + 0.1 + 0.03 * k, LENGTH), scale=0.6).at(0.0, w(x, 0.07, z), (tip, yaw, 0))


def make():
    shot = Shot("DeathChip", "Sets", LENGTH, note="A shop death: choked on a potato chip, the grandest one ever eaten.")
    shot.room = (OX - 8.9, OZ - 8.4, OX + 4.0, OZ + 7.0, 9.5)
    m = victim()
    m.build()
    me = shot.actor("victim", m)
    me.mark(0.0, w(0, 0, 0), 0.0, "linear").mark(GO - 0.1, w(0, 0, 0), 0.0, "linear")
    me.mark(GO + 0.3, w(-1.0, 0, 0.2), 78.0, "in").mark(GO + 0.85, w(-3.3, 0, -0.5), 62.0, "linear").mark(THERE - 0.2, w(-5.0, 0, -3.1), 62.0, "linear")
    me.mark(THERE + 0.12, w(AT_CAM[0], 0, AT_CAM[1]), 90.0, "out").mark(I - 0.001, w(AT_CAM[0], 0, AT_CAM[1]), 90.0, "linear")
    me.mark(I, w(DOWN[0], 0, DOWN[1]), 0.0, "linear").mark(LENGTH, w(DOWN[0], 0, DOWN[1]), 0.0, "linear")
    me.hold("Pen", "Right Arm", (0.02, -1.12, -0.2), (62, 0, 8), t0=0.0, t1=3.75)
    grip = dict(offset=(0.0, -1.26, 0.0), rot=(90, 0, 0), scale=0.72)
    me.hold("Chip", "Left Arm", t0=0.82, t1=1.62, **grip)
    me.hold("Chip", "Left Arm", t0=4.25, t1=BITE + 0.03, **grip)
    things(shot)

    dolly = framing.dolly
    shot.subjects.append((0.0, B, None, True))
    a = w(LENS[0] - 0.1, LENS[1] + 0.35, LENS[2])
    look = w(-0.2, 3.35, -0.75)
    shot.cam(0.0, a, look, fov=40.0, cut=False)
    shot.cam(B, a, look, fov=40.0, ease="linear")
    # B: across the desk
    dolly(shot, B, C, w(-0.9, 4.3, -5.5), w(-0.55, 4.15, -4.9), w(-0.3, 3.7, 0.0), w(-0.35, 3.7, 0.0), fov0=44, fov1=42, shake=0.4, seed=1)
    # C: under it, looking up
    dolly(shot, C, D, w(0.55, 3.3, -4.5), w(0.35, 3.1, -4.0), w(-0.6, 4.3, -0.6), w(-0.5, 5.15, -0.6), fov0=48, fov1=50, shake=0.4, seed=2)
    # D: round them
    shot.subjects.append((D, E, None, True))
    n = 40
    for i in range(n + 1):
        u = i / n
        a = math.radians(24 - 74 * (0.35 * u + 0.65 * ease(u)))
        r = 4.9
        eye = w(r * math.sin(a), 5.7 - 1.1 * ease(u), -r * math.cos(a))
        shot.cam(D + (E - D) * u, eye, w(-0.5, 4.7 + 0.6 * u, 0.0), fov=60, roll=-9 + 18 * u, ease="linear", cut=i == 0)
    # E: the face
    dolly(shot, E, BITE, w(1.75, 3.85, -2.9), w(1.6, 3.95, -2.7), w(-0.3, 5.35, 0.0), w(-0.25, 5.2, 0.0), fov0=52, fov1=50, roll0=5, roll1=5, shake=0.5, seed=3)
    dolly(shot, BITE, BITE + 0.14, w(1.6, 3.95, -2.7), w(1.05, 4.3, -2.15), w(-0.25, 5.2, 0.0), w(-0.08, 4.4, -0.25), fov0=50, fov1=42, roll0=5, roll1=-4,
          shake=0.2, seed=3, cut=False)
    dolly(shot, BITE + 0.14, F, w(1.05, 4.3, -2.15), w(1.0, 4.3, -2.3), w(-0.08, 4.4, -0.25), w(-0.1, 4.6, 0.0), fov0=42, fov1=44, roll0=-4, roll1=-3, shake=0.4,
          seed=3, cut=False)
    # F: from across the room, level, plain
    dolly(shot, F, G, w(-1.3, 4.6, -7.6), w(-1.2, 4.55, -7.0), w(-0.15, 3.7, 0.0), w(-0.1, 3.75, 0.0), fov0=44, fov1=42, shake=0.15, seed=4)
    # G: over the hidden camera
    dolly(shot, G, H, w(-8.5, 5.75, -4.75), w(-8.5, 5.7, -4.6), w(-2.6, 4.0, -1.2), w(-4.4, 4.3, -2.9), fov0=60, fov1=62, shake=0.5, seed=5)
    # H: its picture; knocked off the shelf
    shot.subjects.append((H, I, None, True))
    eye = np.array(LENS)
    at = np.array([-5.6, 4.72, -3.48])
    shot.cam(H, w(*eye), w(*at), fov=66.0, cut=True)
    for t, dy in ((13.62, 0.1), (13.7, -0.03), (13.9, 0.08), (13.98, 0.0), (SLAP - 0.01, 0.0)):
        shot.cam(t, w(*eye), w(at[0], at[1] + dy, at[2] + dy), fov=66.0, roll=20 * dy, ease="linear")
    shot.cam(SLAP + 0.07, w(eye[0], eye[1] + 0.2, eye[2] - 0.4), w(-6.6, 6.6, -4.8), fov=66.0, roll=60, ease="linear")
    shot.cam(SLAP + 0.17, w(eye[0] + 0.5, eye[1] - 1.6, eye[2] - 1.0), w(-5.0, 7.0, -5.6), fov=66.0, roll=150, ease="linear")
    shot.cam(I, w(eye[0] + 0.8, 0.8, eye[2] - 1.6), w(-5.0, 0.3, -6.6), fov=66.0, roll=250, ease="linear")
    # I: the floor
    dolly(shot, I, LENGTH, w(-4.75, 0.75, -6.45), w(-4.8, 0.62, -6.25), w(-5.25, 1.3, -1.8), w(-5.15, 0.6, -3.0), fov0=58, fov1=52, shake=0.25, seed=6)

    shot.grade = (0.1, 0.0, 0.0, (255, 246, 234))
    warm, cold = (255, 196, 124), (150, 180, 255)
    # the desk lamp: on the page and on them; the window's cold edge from the right
    shot.light("spot", w(1.9, 4.75, -2.5), w(-0.35, 2.9, -0.7), color=warm, brightness=3.4, range=12, angle=80, show=(0.0, D))
    shot.light("point", w(1.7, 4.1, -2.3), color=warm, brightness=1.0, range=9, shadows=False, show=(0.0, D))
    shot.light("spot", w(1.2, 3.1, -2.4), w(-0.8, 5.8, -0.9), color=(255, 214, 140), brightness=3.0, range=8, angle=50, shadows=False, show=(C, D))
    shot.light("spot", w(3.7, 7.4, 0.4), w(-0.6, 3.6, 0.2), color=cold, brightness=2.2, range=14, angle=70, shadows=False, show=(0.0, D))
    shot.light("spot", w(-4.6, 6.4, -6.0), w(-0.8, 3.4, -0.8), color=(214, 206, 220), brightness=1.5, range=12, angle=70, shadows=False, show=(0.0, D))
    shot.light("spot", w(-7.0, 6.4, -2.6), w(-0.4, 3.4, -0.4), color=(226, 224, 230), brightness=2.0, range=14, angle=60, shadows=False, show=(0.0, B))
    shot.light("spot", w(-4.6, 6.4, -6.6), w(-0.8, 3.4, -0.8), color=(214, 206, 220), brightness=1.3, range=13, angle=80, shadows=False, show=(F, G))
    # D, E: the opera: red from both sides and under, white on the chip
    red = (255, 34, 44)
    shot.light("spot", w(3.4, 5.4, 2.6), w(0, 4.4, 0), color=red, brightness=1.8, range=14, angle=70, shadows=False, show=(D, F))
    shot.light("spot", w(-4.2, 4.6, 1.8), w(0, 4.4, 0), color=red, brightness=1.8, range=14, angle=70, shadows=False, show=(D, F))
    shot.light("spot", w(1.6, 2.9, -3.2), w(0, 5.0, 0), color=(255, 226, 190), brightness=5.4, range=11, angle=70, shadows=False, show=(D, F))
    shot.light("spot", w(-4.4, 6.6, -5.6), w(-1.0, 4.4, -0.6), color=(255, 206, 176), brightness=2.6, range=12, angle=70, shadows=False, show=(D, F))
    # F, G: a room at night, its lamp
    shot.light("spot", w(1.9, 4.75, -2.5), w(-0.2, 3.4, -0.2), color=warm, brightness=3.0, range=13, angle=95, show=(F, H))
    shot.light("point", w(1.5, 4.3, -2.6), color=warm, brightness=1.2, range=11, shadows=False, show=(F, I))
    shot.light("spot", w(3.7, 7.4, 0.4), w(-1.6, 3.6, 0.2), color=cold, brightness=2.0, range=16, angle=80, shadows=False, show=(F, I))
    shot.light("spot", w(-7.4, 7.6, -5.6), w(-4.4, 3.9, -1.8), color=(255, 226, 200), brightness=3.6, range=12, angle=90, shadows=False, show=(G, I))
    # H: what a cheap camera's own little lamp shows
    shot.light("spot", w(-7.0, 5.0, -4.6), w(-5.3, 4.5, -3.2), color=(255, 255, 255), brightness=8.0, range=10, angle=110, shadows=False, show=(H, I))
    shot.light("spot", w(-6.6, 5.9, -5.2), w(-5.3, 4.5, -3.3), color=(255, 255, 255), brightness=3.0, range=7, angle=90, shadows=False, show=(H, I))
    # I: along the floor
    shot.light("spot", w(-5.6, 1.5, -6.4), w(-5.3, 0.7, -3.0), color=(255, 236, 214), brightness=4.5, range=8, angle=50, shadows=False, show=(I, LENGTH))
    shot.light("spot", w(-3.4, 3.2, -6.0), w(-5.3, 0.6, -2.6), color=warm, brightness=9.0, range=12, angle=95, show=(I, LENGTH))
    shot.light("spot", w(-7.0, 3.0, -5.8), w(-5.3, 0.7, -2.2), color=cold, brightness=4.5, range=11, angle=80, shadows=False, show=(I, LENGTH))

    times = [0.0, 0.3, 0.62, 0.8, 1.2, 7.95 - SAID, 8.2 - SAID, BITE - SAID]
    shot.line(SAID, "I'll take a potato chip... and EAT IT!", times=times, hold=0.4)
    shot.event(0.0, "fx", name="cctv", dur=B, label="CAM 01")
    shot.event(H, "fx", name="cctv", dur=round(I - H, 3), label="CAM 01")
    shot.event(BITE, "fx", name="shake", strength=0.45, dur=0.25)
    shot.event(16.4, "card", key="death", dur=1.6)
    return shot


shot = make()
