"""The disease (everyone, right after the book: Presenters/Death): a scene of its own. Plan 04
(docs/handoff/plans-2026-11-30), the owner's answer of 2026-12-22: "Redo". Reference: art/refs/cinema/DeathDisease.toml.

What it is about: they are next. A clinic at night, a ticket in the hand with 42 on it (four, two: "shi ni", to death; real
clinics leave the number out), 41 on the board. The cough takes them one number too early, and they only look asleep.

A 0.0-2.6   From the front, coming closer: folded over themselves on the bench, shivering. The board dings. They look up.
B 2.6-4.1   Over their shoulder: the ticket comes up beside the board. 42, 41.
C 4.1-6.85  Close, from the far side: the cough, worse each time, then nothing left; the head goes to the wall.
D 6.85-7.8  The floor: the ticket comes down by their shoe, a hand hangs over it.
E 7.8-9.9   From under the board: it dings. 42. Nobody gets up. Name and cause.

The clinic (maps/venues/sets/clinic.py): its origin is the corner of the bench, facing -z; the wall is on their left."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, soft
from cinema.shot import Shot, euler_rotation
from emotes.kit import BELLY, MOUTH, reach
from maps.venues.sets.clinic import BOARD, BOARD_D
from maps.venues.sets.plan import CLINIC
from motion import Motion

LENGTH = 9.9
DING, LOOK = 1.45, 1.75
B, C, D, E = 2.6, 4.1, 6.85, 7.8
COUGHS = (4.32, 4.72, 5.0)
LETGO, WALL = 5.98, 6.4  # it lets go of them; the head is against the wall
CALLED = 8.35  # their number
HIP = 1.65  # how high the hips sit
OX, OZ = CLINIC
TICKET = 0.75  # the paper's scale: 0.83 by 1.13 studs

HUG = reach(-1, (0.35, -0.2, -0.95), direction=(0.75, -0.25, -0.6))  # the left arm round the belly
LAP = reach(1, (1.0, -0.75, -1.25), direction=(-0.1, -0.75, -0.65))  # the right hand on the knee, the ticket in it
UP = reach(1, (1.05, 0.9, -1.8), direction=(-0.2, 0.0, -1.0))  # the ticket held up to read
FIST = reach(-1, (-0.1, 1.05, -1.05), direction=(0.7, 0.35, -0.6))  # the left fist at the mouth
LIMP_R = reach(1, (0.95, -0.85, -0.95), direction=(-0.15, -0.8, -0.55))  # open on the thigh
LIMP_L = reach(-1, (0.0, -0.75, -0.95), direction=(0.6, -0.6, -0.5))  # fallen in the lap


def w(x, y, z):
    return (OX + x, y, OZ + z)


def victim():
    m = Motion("DeathDisease_victim", LENGTH, note="The disease: next in line at the clinic.")

    def key(t, ease, lean, turn=0.0, roll=0.0, neck=(0, 0, 0), side=0.0, back=0.0, legs=57.0, spread=5.0, **arms):
        # (the hips stay on the bench whatever the back does; side: they slide along it)
        root = (lean, turn, roll)
        hip = (posekit.fk(dict(root=root))["Torso"] @ np.array([0.0, -1.0, 0.0, 1.0]))[:3]
        rest = (posekit.fk({})["Torso"] @ np.array([0.0, -1.0, 0.0, 1.0]))[:3]
        off = rest - hip + np.array([side, HIP - 2.0, back])
        m.key(t, ease, offset=tuple(float(v) for v in off), root=root, neck=neck, rHip=J((legs - lean, -turn, spread - roll)),
              lHip=J((legs - lean, -turn, -spread - roll)), **arms)

    # folded over the belly, eyes on the floor; two shivers run through them
    key(0.0, "smooth", -17, 4, -2, neck=(-6, -4, 3), rShoulder=LAP, lShoulder=HUG)
    for t0, size in ((0.35, 1.0), (1.05, 0.7)):
        for i in range(4):
            s = size * (1 if i % 2 else -1) * (1 - i * 0.2)
            key(t0 + 0.07 * i, "sine", -17 - 1.2 * size, 4 + 1.5 * s, -2 + 2.0 * s, neck=(-5, -4 - 3 * s, 3 + 2 * s), rShoulder=LAP,
                lShoulder=HUG)
        key(t0 + 0.42, "smooth", -16, 4, -2, neck=(-6, -4, 3), rShoulder=LAP, lShoulder=HUG)
    # the board: the eyes first, the back after them
    key(DING + 0.08, "smooth", -17, 4, -2, neck=(-9, -3, 3), rShoulder=LAP, lShoulder=HUG)
    key(LOOK, "out", -11, 2, -1, neck=(19, 4, 4), rShoulder=LAP, lShoulder=HUG)
    key(B, "smooth", -9, 1, 0, neck=(17, 3, 3), rShoulder=LAP, lShoulder=HUG)
    # the ticket comes up beside it, and is read
    key(B + 0.14, "smooth", -10, 0, 0, neck=(16, 2, 3), rShoulder=J((40, 0, 8)), lShoulder=HUG)
    key(B + 0.52, "out", -6, 0, 1, neck=(8, 0, 2), rShoulder=UP, lShoulder=HUG)
    key(B + 0.85, "smooth", -6, -2, 1, neck=(-2, -8, 2), rShoulder=UP, lShoulder=HUG)
    key(B + 1.2, "smooth", -7, 0, 1, neck=(12, 0, 2), rShoulder=UP, lShoulder=HUG)
    key(C - 0.02, "smooth", -8, 0, 1, neck=(9, 0, 2), rShoulder=UP, lShoulder=HUG)
    # the cough: a breath in, then down; each one deeper than the last
    c1, c2, c3 = COUGHS
    key(c1 - 0.08, "smooth", -3, 0, 0, neck=(8, 0, 0), rShoulder=LAP, lShoulder=FIST)
    key(c1, "out", -16, 2, 2, neck=(-8, 0, 3), rShoulder=LAP, lShoulder=FIST)
    key(c2 - 0.12, "smooth", -6, 0, 0, neck=(6, 0, 0), rShoulder=LAP, lShoulder=FIST)
    key(c2, "snap", -25, 4, 3, neck=(-10, 2, 4), rShoulder=LAP, lShoulder=FIST)
    key(c3 - 0.09, "smooth", -17, 2, 2, neck=(2, 0, 2), rShoulder=LAP, lShoulder=FIST)
    key(c3, "snap", -36, 6, 5, neck=(-8, 4, 6), rShoulder=J((62, 0, 4)), lShoulder=FIST)
    key(c3 + 0.22, "smooth", -33, 5, 4, neck=(-4, 4, 5), rShoulder=J((60, 0, 4)), lShoulder=FIST)
    # up again for air: the back finds the bench, the head goes up, and that is all there was
    key(5.62, "out", 4, -2, -1, neck=(17, -4, -2), rShoulder=LAP, lShoulder=J((46, 0, 22), (0.05, 0.0, -0.1)))
    key(LETGO, "sine", 3.5, -1, 0, neck=(13, -2, 0), rShoulder=LAP, lShoulder=LIMP_L)
    # it lets go of them: over to the wall, slow, then all at once
    key(WALL, "in", 4, -3, 19, neck=(-9, 6, 24), side=0.42, rShoulder=LIMP_R, lShoulder=LIMP_L)
    key(WALL + 0.1, "out", 4, -3, 17.5, neck=(-6, 4, 19), side=0.42, rShoulder=LIMP_R, lShoulder=LIMP_L)
    key(WALL + 0.32, "in", 4, -3, 19, neck=(-13, 7, 24), side=0.44, rShoulder=LIMP_R, lShoulder=LIMP_L)
    key(WALL + 0.62, "sine", 3, -3, 19.5, neck=(-15, 8, 25), side=0.46, rShoulder=LIMP_R, lShoulder=LIMP_L)
    key(WALL + 0.95, "sine", 3, -3, 19.5, neck=(-15, 8, 25), side=0.46, rShoulder=LIMP_R, lShoulder=LIMP_L)
    key(LENGTH, "sine", 3, -3, 19.5, neck=(-15, 8, 25), side=0.46, rShoulder=LIMP_R, lShoulder=LIMP_L)
    soft(m, head=3.6, arms=4.0, head_damp=0.62, arm_damp=0.6)
    alive(m, 0.6, seed=3, t0=0.0, t1=c1 - 0.3)
    return m


def ticket_path(shot, m):
    """The ticket: in the fist until the hand opens, then down to the floor in three swings, and it lies there."""
    ticket = shot.prop("PaperSheet", show=(0.0, LENGTH), scale=TICKET)
    ticket.print("No.\n42", 0.5, 0.74, y=0.1)

    def fist(t):
        pose, off = m.sample(t)
        joints = {j: J(v[:3], v[3:]) for j, v in pose.items()}
        return (posekit.fk(joints, off)["Right Arm"] @ np.array([0.0, -0.95, 0.0, 1.0]))[:3]

    drop = D - 0.12
    span = lambda t, a, b: min(1.0, max(0.0, (t - a) / (b - a)))  # noqa: E731
    ease = lambda u: u * u * (3 - 2 * u)  # noqa: E731

    def held(t):
        # (flat on the knee, its number up; stood up to be read, turned to the lens behind their shoulder)
        up = ease(span(t, B + 0.1, B + 0.5)) * (1 - ease(span(t, C - 0.02, C + 0.2)))
        at = fist(t) + np.array([-0.05, 0.1, -0.52]) * (1 - up) + np.array([0.0, 1.08, -0.1]) * up
        rot = posekit.ry(26 * up) @ euler_rotation(28 + 60 * up, 0, 0)
        return at, rot

    t = 0.0
    while t < drop:
        at, rot = held(t)
        ticket.at(round(t, 4), w(*at), posekit.euler(rot), "linear")
        t += 1 / 30
    a, _ = held(drop)
    land_t, land = 7.42, np.array([1.55, 0.03, -2.55])
    n = 22
    for i in range(1, n + 1):
        u = i / n
        swing = math.sin(u * math.pi * 2.5) * (1 - u)
        at = a * (1 - u) + land * u + np.array([0.38 * swing, 0.0, 0.0])
        at[1] = a[1] + (land[1] - a[1]) * u ** 1.25
        rot = posekit.ry(172 * ease(u)) @ euler_rotation(28 * (1 - u) + 16 * swing, 0, 30 * swing)
        ticket.at(round(drop + (land_t - drop) * u, 4), w(*at), posekit.euler(rot), "linear")
    ticket.at(LENGTH, w(*land), posekit.euler(posekit.ry(172)), "linear")
    return land_t


def make():
    shot = Shot("DeathDisease", "Sets", LENGTH, note="A death by the Manual: the disease, next in line at the clinic.")
    shot.room = (OX - 2.3, OZ - 12.5, OX + 9.5, OZ + 1.1, 9.6)
    m = victim()
    m.build()
    me = shot.actor("victim", m)
    me.mark(0.0, w(0, 0, 0), 0.0)
    landed = ticket_path(shot, m)
    bx, by, bz = BOARD
    for side, yaw in ((1, 180), (-1, 0)):
        shot.label(w(bx, by - 0.22, bz + side * (BOARD_D / 2 + 0.03)), yaw, 2.2, 1.1,
                   [(0.0, "40"), (DING, "41"), (CALLED, "42")])

    framing.dolly(shot, 0.0, B, w(2.6, 3.6, -10.6), w(1.9, 3.5, -8.6), w(0.9, 3.4, 0.0), w(0.5, 3.6, 0.0), fov0=38, fov1=35,
                  shake=0.4, seed=1, cut=False)
    framing.dolly(shot, B, C, w(2.5, 4.55, 0.8), w(2.35, 4.6, 0.65), w(0.6, 4.75, -4.6), w(0.55, 4.8, -4.6), fov0=50, fov1=48,
                  shake=0.5, seed=2)
    framing.dolly(shot, C, D, w(2.7, 2.7, -7.0), w(2.2, 2.7, -6.3), w(0.2, 3.35, -0.4), w(-0.2, 3.4, 0.0), fov0=39, fov1=37,
                  shake=0.9, seed=3)
    framing.dolly(shot, D, E, w(1.9, 4.6, -6.3), w(1.8, 4.2, -5.9), w(1.2, 0.9, -1.9), w(1.45, 0.15, -2.4), fov0=30, fov1=28,
                  shake=0.3, seed=4)
    framing.dolly(shot, E, LENGTH, w(1.7, 3.3, -10.9), w(1.9, 3.3, -11.7), w(2.6, 4.2, 0.0), w(2.5, 4.25, 0.0), fov0=56, fov1=55,
                  shake=0.3, seed=5)

    shot.grade = (0.08, -0.2, -0.02, (226, 240, 214))
    # the tube over them (sick green, from above and in front), a colder edge from the shut doors, a little lift for the face
    shot.light("spot", w(1.6, 9.0, -4.6), w(0.1, 3.2, 0), color=(214, 240, 200), brightness=6.0, range=17, angle=62)
    shot.light("point", w(1.7, 3.6, -3.6), color=(224, 232, 214), brightness=1.5, range=9, shadows=False)
    shot.light("point", w(bx, by - 0.4, bz - 1.4), color=(255, 120, 60), brightness=0.35, range=6, shadows=False)
    shot.light("point", w(bx, by - 0.4, bz + 1.4), color=(255, 120, 60), brightness=0.35, range=6, shadows=False)

    shot.event(DING, "sfx", slot="ticketDing")
    for i, t in enumerate(COUGHS):
        shot.event(t - 0.02, "sfx", slot="cough" if i < 2 else "coughHard")
    shot.event(COUGHS[2], "fx", name="pulse", punch=0.05, dur=0.5)
    shot.event(WALL - 0.02, "sfx", slot="gameThrow")
    shot.event(landed, "sfx", slot="uiHover")
    shot.event(CALLED, "sfx", slot="ticketDing")
    shot.event(CALLED + 0.1, "card", key="death", dur=LENGTH - CALLED - 0.1)
    return shot


shot = make()
