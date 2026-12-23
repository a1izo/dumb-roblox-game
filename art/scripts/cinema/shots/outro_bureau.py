"""The Bureau wins (everyone, at the end of a match, in the evidence archive at dawn: Presenters/Outro): the shot OutroBureau.
Plan 09 (docs/handoff/plans-2026-11-30), the owner's mark of 2026-12-22: Redo. Reference: art/refs/cinema/OutroBureau.toml.

What it is about: the case is put on its shelf, and the ones it was for come to see it closed. Told in the first frame (their
eyes over the Manual, from inside the shelf). The one strike is the Manual pushed home; everything after it is slow.

A 0.0-3.4    From behind the rack, through the gap over two evidence boxes: Ace comes up to it, and Death's Manual slides in
             under their eyes.
B 3.4-5.8    Beside them: the palm stays on the cover, the head goes down. Who Diavolo was.
C 5.8-8.0    From high by the windows: one small figure walks round the rack to the door.
D 8.0-9.9    At the door, their face. Behind them, out of the light, there are people. The head stops, and comes round.
E 9.9-12.2   Everyone who died in this match, stood in the first light round the table, looking at them.
F 12.2-13.6  Ace, turned back: two fingers from the brow, and a nod.
G 13.6-15.2  The first shot again, and nobody in it. The Manual on its shelf. The door.

Who is who: "witness" is Ace when Ace still stands, else whoever of the Bureau does; "everyone:k" are the dead (never the
Coven), an Ace who fell first of them; with nobody dead, the rest of the Bureau (RoundService). An empty place stays empty."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import footwork, framing
from cinema.acting import alive, body_reach, local_of, soft, walking
from cinema.shot import Shot, euler_rotation
from cinema.shots.arrest import body
from motion import Motion

LENGTH = 15.2
PALM, WIDE, DOOR, THEM, SALUTE, SHELF = 3.4, 5.8, 8.0, 9.9, 12.2, 13.6
OX, OZ = 240.0, 70.0  # maps/venues/sets/plan.ARCHIVE: x -11..11, z -9..9, 12 high; windows north, the caged door south
HOME = 2.72  # the Manual is home

RACK = (3.1, 3.6)  # its middle; its front to the north
SLOT_X = 4.31  # over the two boxes: rack x -2.21..-0.21, their lids at 4.66, the next shelf at 5.42
BOOK = 0.56  # 1.69 long, 1.15 deep, 0.24 thick
LID = 4.66 + 0.43 * BOOK / 2 + 0.01
AT_RACK = (SLOT_X, 1.35)
AT_DOOR = (0.0, 5.85)
SOUTH = 180.0


def w(x, y, z):
    return (OX + x, y, OZ + z)


def smooth(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


# ---- Death's Manual: carried flat against the chest, lifted, pushed in -----------------------------------------------------


def ace_z(t):
    return -0.25 + (AT_RACK[1] + 0.25) * smooth(t, -0.5, 1.15)


def book_at(t):
    """(x, y, z, pitch) of the Manual's middle."""
    carried = np.array([SLOT_X, 3.15, ace_z(t) + 1.25, -14.0])
    lifted = np.array([SLOT_X + 0.03, LID + 0.16, 1.35 + 1.4, -3.0])
    resting = np.array([SLOT_X + 0.02, LID + 0.02, 3.22, 0.0])
    home = np.array([SLOT_X, LID, 3.92, 0.0])
    p = carried + (lifted - carried) * smooth(t, 0.95, 1.6)
    p = p + (resting - lifted) * smooth(t, 1.62, 2.05)
    # (a breath with it half in; then one push)
    u = min(1.0, max(0.0, (t - 2.42) / (HOME - 2.42)))
    return p + (home - resting) * (u * u)


def ace():
    m = Motion("OutroBureau_ace", LENGTH, note="The Bureau wins: the one who puts the case away.")
    down = dict(rShoulder=J((4, 0, 5)), lShoulder=J((4, 0, -5)))

    def key(t, ease, lean, turn=0.0, roll=0.0, neck=(0, 0, 0), up=0.0, **arms):
        joints, off = body(lean, turn, roll, up)
        m.key(t, ease, offset=off, neck=neck, **joints, **arms)
        return joints, off

    # up to the shelf, the book in both hands; it is lifted, set on the edge, held there for a breath, and pushed
    leans = [(0.0, -4, 0.0, (-8, 0, 0)), (1.0, -4, 0.0, (-6, 0, 0)), (1.6, 1, 0.0, (2, 0, 0)), (2.05, 1, 0.1, (0, 0, 0)), (2.4, 2, 0.06, (0, 5, 3)),
             (HOME, -5, 0.24, (3, 0, 0)), (3.0, -4, 0.28, (1, 0, 0)), (PALM, -3, 0.27, (0, 0, 0))]
    for t, lean, up, neck in leans:  # (on their toes for the push: the eyes stay over the book)
        key(t, "out" if t == HOME else "smooth", lean, neck=neck, up=up)
    for i in range(0, 40):
        t = i / 12
        if t > 3.3:
            break
        bx, by, bz, pitch = book_at(t)
        root = m.channels["root"].value(t)
        off = m.offset.value(t)
        joints = dict(root=tuple(root[:3]))
        for side, name in ((1, "rShoulder"), (-1, "lShoulder")):
            # facing south their right hand is at -x. The fists carry it under its near edge, then push the edge
            under = 0.2 * (1 - smooth(t, 1.2, 1.7))
            # (pushed home, they let go and fall away: only the eyes are left over it)
            fall = smooth(t, 2.84, 3.2)
            tip = (bx - side * (0.52 + 0.5 * fall), by - under - 1.9 * fall, bz - 0.8 + 0.3 * (1 - smooth(t, 1.2, 1.7)) - 0.75 * fall)
            tgt = local_of((SLOT_X, ace_z(t)), SOUTH, tip)
            m.key(round(t, 4), "smooth" if i == 0 else "linear", **{name: body_reach(side, joints, tuple(off), tgt, None, max_slide=0.4)})

    # the palm stays on the cover; the breath goes out of them and the head goes down with it
    def palm(t, lean, neck, x, y, z, turn=0.0, roll=0.0, right=None, ease="smooth"):
        joints, off = body(lean, turn, roll)
        tgt = local_of(AT_RACK, SOUTH, (x, y, z))
        m.key(t, ease, offset=off, neck=neck, **joints, lShoulder=body_reach(-1, joints, off, tgt, None, max_slide=0.4),
              rShoulder=right or down["rShoulder"])

    palm(PALM + 0.001, -6, (3, 0, 0), SLOT_X + 0.36, LID + 0.2, 3.3, ease="linear", right=J((40, 0, 4)))
    palm(3.9, -7, (1, 4, 0), SLOT_X + 0.36, LID + 0.17, 3.3, right=J((14, 0, 5)))
    palm(4.75, -9, (-15, 5, 3), SLOT_X + 0.36, LID + 0.17, 3.28, right=J((3, 0, 4)))
    palm(5.2, -9, (-16, 5, 3), SLOT_X + 0.36, LID + 0.17, 3.25, right=J((3, 0, 4)))
    palm(5.6, -4, (-4, 2, 0), SLOT_X + 0.6, LID + 0.2, 2.75, right=J((3, 0, 5)))
    # round the rack to the door
    key(WIDE, "linear", -5, neck=(-9, 0, 0), **down)
    key(7.4, "smooth", -5, neck=(-9, 2, 0), **down)
    key(DOOR - 0.001, "smooth", -3, neck=(-4, 0, 0), **down)
    # at the door: a hand comes up for it, and does not get there
    key(DOOR + 0.001, "linear", -3, neck=(-6, 0, 0), rShoulder=J((10, 0, 4)), lShoulder=J((4, 0, -5)))
    key(8.45, "smooth", -4, neck=(-7, -3, 0), rShoulder=J((38, 0, -2)), lShoulder=J((5, 0, -5)))
    key(8.72, "out", -2, neck=(1, 0, 0), rShoulder=J((31, 0, 0)), lShoulder=J((4, 0, -5)))
    key(9.02, "smooth", -2, neck=(2, 3, 0), rShoulder=J((28, 0, 1)), lShoulder=J((4, 0, -5)))
    key(9.45, "smooth", -1, 9, 1, neck=(0, 46, 3), rShoulder=J((16, 0, 4)), lShoulder=J((-4, 0, -7)))
    key(THEM - 0.05, "smooth", 0, 20, 1, neck=(1, 66, 4), rShoulder=J((10, 0, 5)), lShoulder=J((-6, 0, -8)))
    # turned back to them
    key(SALUTE, "linear", -1, 0, 0, neck=(2, 4, 0), **down)
    key(12.42, "smooth", -1, 0, 0, neck=(3, 2, 0), **down)
    brow = body_reach(1, *body(1, 0, 0), (0.62, 4.98, -0.62), (-0.35, 0.75, -0.55), max_slide=0.5)
    away = body_reach(1, *body(-2, 0, 0), (1.15, 5.05, -1.15), (0.1, 0.7, -0.7), max_slide=0.5)
    key(12.72, "out", 1, -4, 0, neck=(-3, 0, -4), rShoulder=brow, lShoulder=down["lShoulder"])
    key(12.86, "smooth", 1, -4, 0, neck=(-4, 0, -4), rShoulder=brow, lShoulder=down["lShoulder"])
    key(12.99, "out", -2, 2, 0, neck=(3, 0, 0), rShoulder=away, lShoulder=down["lShoulder"])
    key(13.35, "smooth", -3, 0, 0, neck=(-13, 0, 0), **down)
    key(LENGTH, "smooth", -3, 0, 0, neck=(-10, 0, 0), **down)

    walking(m, -0.4, 1.05, speed=1.7, arms=False)
    m.plant(1.15, 5.5, stance=0.14)
    walking(m, WIDE - 0.2, 7.75, speed=2.9, arms=0.8)
    m.plant(DOOR + 0.02, None, stance=0.12)
    soft(m, head=3.6, arms=4.4, head_damp=0.7, arm_damp=0.68)
    return alive(m, 0.5, seed=3, t0=3.6, t1=LENGTH)


# ---- the ones it was for ----------------------------------------------------------------------------------------------------

# (x, z) round the long table, the nearest first, each between the two before it (a body is four studs wide with its arms)
PLACES = [(-3.7, 0.95), (0.45, 0.75), (0.1, -5.3), (-4.2, -5.3), (4.2, -5.2), (-2.0, -7.3), (2.2, -7.2)]


def dead(i):
    m = Motion(f"OutroBureau_dead{i + 1}", LENGTH, note="The Bureau wins: one of those it was for.")
    x, z = PLACES[i]
    base = [
        dict(rShoulder=J((4, 0, 5)), lShoulder=J((4, 0, -5))),
        dict(rShoulder=J((20, 0, -4), (-0.05, 0, -0.1)), lShoulder=J((22, 0, 4), (0.05, 0, -0.1))),  # hands joined before them
        dict(rShoulder=J((-14, 0, -6), (-0.1, 0, 0.1)), lShoulder=J((-14, 0, 6), (0.1, 0, 0.1))),  # behind the back
        dict(rShoulder=J((8, 0, 8)), lShoulder=J((-2, 0, -4))),
    ][i % 4]
    lean, roll = (0, 1.5) if i % 2 else (-1, -1.5)
    late = 0.12 * ((i * 5) % 7)
    joints, off = body(lean, 0, roll)

    def key(t, ease, neck, **arms):
        m.key(t, ease, offset=off, neck=neck, **joints, **{**base, **arms})

    away = (30 if x > 0 else -30) * (0.4 + 0.12 * (i % 4))
    key(0.0, "smooth", (-16, away, 0))
    key(THEM - 0.35 + late, "smooth", (-15, away, 0))  # they were looking at the book; one after another they look up
    key(THEM + 0.1 + late, "out", (3, 0, 0))
    if i == 0:  # the nearest one says it for all of them
        key(11.0, "smooth", (3, 0, 0))
        key(11.35, "smooth", (-13, 0, 2), rShoulder=body_reach(1, joints, off, (0.12, 3.35, -0.62), None, max_slide=0.5))
        key(11.85, "smooth", (4, 0, 3), rShoulder=body_reach(1, joints, off, (0.12, 3.35, -0.62), None, max_slide=0.5))
    elif i in (1, 4):
        key(11.3 + late, "smooth", (3, 0, 0))
        key(11.6 + late, "smooth", (-9, 0, 0))
        key(12.0 + late, "smooth", (3, 0, 0))
    key(LENGTH, "smooth", (3, 0, 0))
    m.plant(0.0, None, stance=0.13)
    return alive(m, 0.8, seed=30 + i)


# ---- the scene --------------------------------------------------------------------------------------------------------------


def make():
    shot = Shot("OutroBureau", "Sets", LENGTH, note="The Bureau wins: the shelf, the door, the ones it was for.")
    shot.room = (OX - 11, OZ - 9, OX + 11, OZ + 9, 12.0)
    shot.prop("EvidenceRack").at(0.0, w(RACK[0], 0, RACK[1]), (0, 180, 0))

    m = ace()
    lead = shot.actor("witness", m)
    for i in range(0, 13):
        t = 1.2 * i / 12
        lead.mark(t, w(AT_RACK[0], 0, ace_z(t)), SOUTH, "linear")
    lead.mark(WIDE - 0.001, w(AT_RACK[0], 0, AT_RACK[1]), SOUTH, "linear")
    # round the rack's west end (its corner is at 0.55, 2.75)
    lead.mark(WIDE, w(1.5, 0, 1.35), 98, "linear").mark(6.4, w(0.0, 0, 1.9), 124, "linear").mark(6.85, w(-0.7, 0, 3.05), 166, "linear")
    lead.mark(7.75, w(-0.1, 0, 5.3), 184, "out").mark(DOOR - 0.001, w(-0.1, 0, 5.45), SOUTH, "linear")
    lead.mark(DOOR, w(AT_DOOR[0], 0, AT_DOOR[1]), SOUTH, "linear").mark(9.2, w(AT_DOOR[0], 0, AT_DOOR[1]), SOUTH, "smooth")
    lead.mark(THEM - 0.001, w(AT_DOOR[0], 0, AT_DOOR[1]), 214, "smooth")
    lead.mark(THEM, w(AT_DOOR[0], 0, 7.7), 360, "linear").mark(SALUTE - 0.001, w(AT_DOOR[0], 0, 7.7), 360, "linear")  # (behind the lens)
    lead.mark(SALUTE, w(AT_DOOR[0], 0, AT_DOOR[1] - 0.3), 364, "linear").mark(LENGTH, w(AT_DOOR[0], 0, AT_DOOR[1] - 0.3), 364, "linear")
    m.build()

    for i, (x, z) in enumerate(PLACES):
        d = dead(i)
        d.build()
        yaw = math.degrees(math.atan2(x - AT_DOOR[0], z - AT_DOOR[1]))  # to the one at the door
        shot.actor(f"everyone:{i + 1}", d, show=(DOOR, SALUTE)).mark(0.0, w(x, 0, z), yaw)
    footwork.apply(shot)

    book = shot.prop("Grimoire", scale=BOOK, open=0.0)
    for i in range(0, int(HOME * 20) + 2):
        t = min(HOME, i / 20)
        x, y, z, pitch = book_at(t)
        book.at(round(t, 4), w(x, y, z), posekit.euler(euler_rotation(pitch, 0, 0) @ posekit.ry(180)), "linear")

    # ---- the cameras ----
    framing.dolly(shot, 0.0, PALM, w(4.15, 5.62, 6.2), w(4.28, 5.56, 5.85), w(4.32, 4.5, 1.0), w(4.32, 4.56, 1.0), fov0=34, fov1=31, shake=0.45, seed=1, cut=False)
    framing.dolly(shot, PALM, WIDE, w(0.1, 4.7, 2.25), w(0.5, 4.5, 2.35), w(4.3, 4.55, 2.0), w(4.3, 4.4, 2.0), fov0=33, fov1=30, shake=0.6, seed=2)
    framing.dolly(shot, WIDE, DOOR, w(-6.0, 7.2, -7.6), w(-5.7, 6.7, -7.0), w(1.0, 2.6, 2.6), w(0.4, 2.6, 4.4), fov0=44, fov1=41, shake=0.4, seed=3)
    framing.dolly(shot, DOOR, THEM, w(1.75, 4.6, 8.45), w(1.6, 4.62, 8.3), w(-0.45, 4.3, 5.5), w(-0.3, 4.4, 5.5), fov0=39, fov1=36, shake=0.6, seed=4)
    framing.dolly(shot, THEM, SALUTE, w(-0.5, 6.0, 6.2), w(-0.6, 5.75, 5.75), w(-0.7, 3.8, -3.0), w(-0.7, 3.9, -3.0), fov0=48, fov1=45, shake=0.5, seed=5)
    framing.dolly(shot, SALUTE, SHELF, w(-1.3, 4.5, 0.9), w(-1.15, 4.5, 1.3), w(0.05, 4.4, 5.6), w(0.05, 4.4, 5.6), fov0=33, fov1=31, shake=0.6, seed=6)
    framing.dolly(shot, SHELF, LENGTH, w(4.28, 5.56, 5.85), w(4.2, 5.62, 6.25), w(4.32, 4.56, 1.0), w(4.32, 4.5, 1.0), fov0=31, fov1=33, shake=0.35, seed=7)

    # ---- light: the first sun low through the north windows; the cold corridor behind the cage ----
    dawn, pale, cold = (255, 196, 138), (255, 226, 190), (168, 194, 238)
    # (the game's own grade adds contrast 0.2 on top of this one: with 0.14 here a dark face was crushed to pure black)
    shot.grade = (-0.06, -0.06, 0.02, (255, 244, 230))
    shot.light("spot", w(4.6, 9.8, -7.6), w(4.3, 4.2, 1.4), color=dawn, brightness=5.0, range=24, angle=52, shadows=False, show=(0.0, WIDE))
    shot.light("spot", w(4.4, 6.9, 5.4), w(4.3, 4.5, 1.4), color=pale, brightness=1.7, range=12, angle=48, shadows=False, show=(0.0, PALM))
    shot.light("spot", w(0.8, 7.2, -0.6), w(4.5, 4.5, 2.0), color=pale, brightness=2.2, range=14, angle=50, shadows=False, show=(PALM, WIDE))
    shot.light("spot", w(1.6, 5.8, 2.5), w(4.3, 4.5, 1.6), color=pale, brightness=2.4, range=12, angle=56, shadows=False, show=(PALM - 0.06, WIDE))
    shot.light("spot", w(5.5, 10.6, -8.0), w(-0.6, 0.5, 3.6), color=dawn, brightness=8.0, range=34, angle=64, show=(WIDE, SALUTE))
    shot.light("spot", w(1.6, 6.4, 8.6), w(0.0, 4.4, 6.2), color=cold, brightness=2.0, range=12, angle=60, shadows=False, show=(WIDE, THEM))
    shot.light("spot", w(-3.6, 8.6, -2.0), w(0.0, 4.4, 6.4), color=dawn, brightness=4.0, range=20, angle=46, shadows=False, show=(8.6, SHELF))
    # (the dead: the sun behind them, and enough from the room to see who they are)
    shot.light("spot", w(-2.0, 10.4, -8.4), w(-1.8, 2.8, 0.6), color=dawn, brightness=2.6, range=26, angle=84, shadows=False, show=(DOOR, SALUTE))
    shot.light("spot", w(-0.4, 8.6, 6.6), w(-1.6, 3.4, -1.6), color=pale, brightness=0.8, range=26, angle=80, shadows=False, show=(THEM, SALUTE))
    # (the salute: close to the face, or a dark one is only a hole)
    shot.light("spot", w(-1.7, 5.9, 2.7), w(0.0, 4.5, 5.6), color=pale, brightness=8.0, range=14, angle=60, shadows=False, show=(SALUTE - 0.06, SHELF))
    shot.light("spot", w(1.6, 5.2, 2.9), w(0.0, 4.4, 5.6), color=dawn, brightness=4.5, range=12, angle=60, shadows=False, show=(SALUTE - 0.06, SHELF))
    shot.light("spot", w(1.8, 9.8, -7.8), w(4.3, 4.8, 3.2), color=dawn, brightness=7.0, range=24, angle=50, shadows=False, show=(SHELF, LENGTH))
    shot.light("spot", w(3.4, 6.9, 6.4), w(4.3, 4.8, 3.6), color=cold, brightness=2.4, range=9, angle=60, shadows=False, show=(SHELF, 14.35))

    # ---- the beats ----
    shot.event(HOME, "sfx", slot="bookImpact")
    shot.event(HOME, "fx", name="shake", strength=0.1, dur=0.16)
    shot.event(PALM + 0.45, "card", key="name", dur=3.6)
    shot.event(12.4, "sfx", slot="holdTick")
    shot.event(14.35, "sfx", slot="bookShut")
    shot.event(LENGTH - 0.3, "fx", name="black")
    return shot


outro_bureau = make()
