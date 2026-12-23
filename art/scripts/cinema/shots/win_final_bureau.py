"""The Final Page told for the Bureau (WinCuts.finalPageBureau: src/client/Presentation/SceneDeaths/WinFinalBureau.luau). Plan 07
(docs/handoff/plans-2026-11-30), the stories: 07-stories-2026-12-23.md. Reference: art/refs/cinema/WinFinalPageBureau.toml.

What it is about: the book has begun to write their own name by itself: it goes into the furnace one letter short.

A 0.0-2.9     The boiler room. Both hands flat on the shut Manual, their weight on it. It knocks from inside. It throws itself open.
B 2.9-5.1     The page: nobody is holding a pen, and their name is being written.
C 5.1-6.7     The face, reading it. The cover is slapped shut.
D 6.7-9.0     Low, from beside the boiler: they come for the fire with the book, and throw it.
E 9.0-11.0    From inside the fire: it lands and falls open; past the mouth they stop with a hand to the chest.
F 11.0-12.6   The page, burning: the last letter but one, the last but -. The fire gets there first.
G 12.6-14.0   On one knee before the fire. It roars red, and drops. Nothing. They breathe.
H 14.0-15.75  A scrap floats out of the mouth, and is caught between two fingers: their name, one letter short. They show it.
I 15.75-17.9  Walking away from it. A heel, without looking: the boiler's mouth is shut.

The boiler room (maps/venues/sets/boiler.py): its origin is the floor between the table (south) and the boiler (north)."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, body_reach, local_of, walking
from cinema.shot import Shot
from maps.venues.sets.boiler import CY, FRONT, M0, MW, TABLE_Z
from maps.venues.sets.plan import BOILER
from motion import Motion

LENGTH = 17.9
B, C, D, E, F, G, HH, I = 2.9, 5.1, 6.7, 9.0, 11.0, 12.6, 14.0, 15.75
KNOCKS = (0.55, 1.2, 1.75)
BURST = 2.3
SLAP = 6.35
THROW = 8.72
LAND = 9.35
ROAR, HUSH = 12.35, 13.05
CATCH = 14.45
KICK, CLANG = 16.6, 16.87
OX, OZ = BOILER
S = 0.92
TOP = 2.75
BOOK = (0.0, 3.72)
STAND = (0.0, 1.95)  # where they stand at the table, facing south
FIRE = (0.0, -2.75)  # and before the fire, facing north
AWAY = (-1.15, 0.9)
HINGE = (-MW - 0.1, M0 - 0.12, FRONT + 0.34)
OPEN = 112.0


def w(x, y, z):
    return (OX + x, y, OZ + z)


TAKE = ((0.62, 4.75, -1.6), (0.05, 0.35, -0.93))  # the fingers where it comes down
SHOW = ((1.3, 4.72, -1.32), (0.0, 0.62, -0.78))  # the scrap held up beside the face


def show_hold():
    """The scrap in the fingers so that, held up like that, it faces the lens, a little aslant."""
    joints = dict(root=(0, 0, 0), rHip=J((5, 0, 7)), lHip=J((-5, 0, -7)))
    off = tuple(float(v) for v in posekit.on_floor(joints, (0.0, 0.0, 0.0)))
    arm = posekit.fk(dict(joints, rShoulder=body_reach(1, joints, off, *SHOW)), off)["Right Arm"][:3, :3]
    r = arm.T @ posekit.ry(-14) @ posekit.rz(-7)
    place = np.array([0.0, -1.0, 0.0]) + r @ np.array([-0.2, 0.2, -0.12])
    return tuple(float(v) for v in place), tuple(float(v) for v in posekit.euler(r))


def in_hand(root, grip):
    """Where the scrap is in the room when the hand that holds it has `grip`: position, turn."""
    joints = dict(root=root, rHip=J((-root[0] + 5, -root[1], 7)), lHip=J((-root[0] - 5, -root[1], -7)))
    off = tuple(float(v) for v in posekit.on_floor(joints, (0.0, 0.0, 0.0)))
    arm = posekit.fk(dict(joints, rShoulder=body_reach(1, joints, off, *grip)), off)["Right Arm"]
    place, rot = show_hold()
    p = arm @ np.array([*place, 1.0])
    return w(FIRE[0] + p[0], p[1], FIRE[1] + p[2]), arm[:3, :3] @ posekit.R(*rot)


def victim():
    m = Motion("WinFinalBureau_victim", LENGTH, note="The Final Page for the Bureau: a name that writes itself, and a fire.")

    def pose(t, how, lean=0.0, turn=0.0, roll=0.0, neck=(0, 0, 0), right=None, left=None, open_=7.0, step=0.0, down=0.0, hips=None):
        """Standing, both soles on the floor; an arm is a value, or ((x, y, z), way) for the fist in their own frame."""
        joints = dict(root=(lean, turn, roll))
        if hips:
            joints.update(rHip=hips[0], lHip=hips[1])
        else:
            joints.update(rHip=J((-lean + step, -turn, open_ - roll), (0, 0, 0)), lHip=J((-lean - step, -turn, -open_ - roll), (0, 0, 0)))
        off = tuple(float(v) for v in posekit.on_floor(joints, (0.0, 0.0, 0.0)))
        reach_ = lambda side, g: body_reach(side, joints, off, g[0], g[1]) if isinstance(g, tuple) else g  # noqa: E731
        m.key(round(t, 4), how, offset=off, neck=neck, **joints, rShoulder=reach_(1, right), lShoulder=reach_(-1, left))

    def on(x, y, z):
        return local_of(STAND, 180.0, (x, y, z))

    def flat(lift=0.0):  # both hands on the cover, near its far edge
        d = (0.0, -0.62, -0.78)
        return dict(right=(on(-0.55, TOP + 0.82 + lift, BOOK[1] - 0.05), d), left=(on(0.55, TOP + 0.82 + lift, BOOK[1] - 0.05), d))

    # A: leaning on it; each knock comes up through the arms
    pose(0.0, "smooth", -17, 0, 0, (4, 0, 0), step=6, **flat())
    for k, t in enumerate(KNOCKS):
        g = 0.09 + 0.07 * k
        pose(t - 0.03, "smooth", -17, 0, 0, (3, 3 * (-1) ** k, 0), step=6, **flat())
        pose(t + 0.06, "out", -14 + k, 0, 2 * (-1) ** k, (4, 3 * (-1) ** k, 2), step=6, **flat(g))
        pose(t + 0.2, "in", -20 - 2 * k, 0, 0, (6, 0, 0), step=6, **flat(0.0))
    pose(BURST - 0.03, "smooth", -22, 0, 0, (4, 0, 0), step=6, **flat())
    up = dict(right=J((118, 0, 34)), left=J((108, 0, -40)))
    pose(BURST + 0.14, "out", 10, 0, 0, (-14, 0, 0), step=10, **up)
    pose(BURST + 0.42, "smooth", 4, 0, 0, (-20, 0, 0), step=9, right=J((84, 0, 22)), left=J((74, 0, -26)))
    pose(B, "smooth", 0, 0, 0, (-24, 0, 0), step=8, right=J((52, 0, 16)), left=J((44, 0, -18)))
    # B, C: bending over it; reading; the head comes up; what they do about it
    pose(3.6, "smooth", -8, 0, 0, (-28, 0, 0), step=8, right=J((30, 0, 12)), left=J((26, 0, -12)))
    pose(5.35, "smooth", -10, 0, 0, (-24, -4, 4), step=8, right=J((26, 0, 12)), left=J((24, 0, -12)))
    pose(5.75, "smooth", -9, 0, 0, (-25, 5, 4), step=8, right=J((28, 0, 12)), left=J((24, 0, -12)))
    pose(6.02, "out", -4, 0, 0, (2, 0, 0), step=8, right=J((36, 0, 14)), left=J((60, 0, -40)))
    cover = on(1.75, TOP + 1.3, BOOK[1])
    pose(6.18, "smooth", -8, -14, 0, (-6, 8, 0), step=8, right=J((30, 0, 12)), left=(cover, (-0.5, -0.45, -0.75)))
    pose(SLAP, "in", -20, 8, 0, (-10, -4, 0), step=8, right=J((40, 0, 10)), left=(on(0.2, TOP + 0.84, BOOK[1]), (0.35, -0.6, -0.72)))
    pose(6.52, "smooth", -20, 8, 0, (-10, -4, 0), step=8, right=(on(-1.0, TOP + 0.7, BOOK[1] - 0.2), (0.0, -0.6, -0.8)), left=(on(0.2, TOP + 0.84, BOOK[1]), (0.35, -0.6, -0.72)))
    # D: round, and at the fire: the book in the right hand; drawn back over the last step; thrown
    carry = J((22, 0, 8))
    pose(6.86, "smooth", -6, -10, 0, (-4, 24, 0), step=4, right=J((44, 0, 12)), left=J((20, 0, -10)))
    pose(7.2, "smooth", -14, 0, 0, (8, 0, 0), step=0, right=carry, left=J((14, 0, -8)))
    pose(8.1, "smooth", -14, 0, 0, (8, 0, 0), step=0, right=carry, left=J((14, 0, -8)))
    pose(8.5, "smooth", 4, -34, 0, (4, 30, 0), step=-14, open_=9, right=J((-46, 0, 40)), left=J((78, 0, -8)))
    pose(8.58, "smooth", 5, -36, 0, (4, 32, 0), step=-14, open_=9, right=J((-50, 0, 42)), left=J((80, 0, -8)))
    pose(THROW, "in", -17, 24, 0, (8, -20, 0), step=16, open_=9, right=J((84, 0, -10)), left=J((-24, 0, -30)))
    pose(THROW + 0.16, "out", -24, 34, 0, (14, -28, 0), step=18, open_=9, right=J((58, 0, -38)), left=J((-34, 0, -32)))
    pose(9.3, "smooth", -10, 10, 0, (6, -8, 0), step=12, right=J((24, 0, 4)), left=J((6, 0, -12)))
    # E: it is still writing. The chest
    pose(9.75, "smooth", -6, 0, 0, (4, 0, 0), step=9, right=J((12, 0, 8)), left=J((8, 0, -10)))
    grab = ((0.25, 3.35, -0.78), (-0.75, 0.25, -0.6))
    pose(10.02, "out", -20, 6, 0, (-12, 0, 6), step=10, right=grab, left=J((-10, 0, -26)))
    pose(10.4, "smooth", -17, 4, 0, (-6, 0, 4), step=10, right=grab, left=J((6, 0, -24)))
    pose(F, "smooth", -23, 5, 0, (-10, 4, 6), step=10, right=grab, left=J((30, 0, -20)))
    # G: down on one knee, the head up to the fire; it roars over them; and lets go

    def knee(t, how, lean, neck, right, left, turn=0.0):
        joints = dict(root=(lean, turn, 0), rHip=J((-lean + 88, 0, 6), (0, 0.55, -0.3)), lHip=J((-lean - 62, 0, -5), (0, 0.45, 0.35)))
        off = tuple(float(v) for v in posekit.on_floor(joints, (0.0, 0.0, 0.0)))
        reach_ = lambda side, g: body_reach(side, joints, off, g[0], g[1]) if isinstance(g, tuple) else g  # noqa: E731
        m.key(round(t, 4), how, offset=off, neck=neck, **joints, rShoulder=reach_(1, right), lShoulder=reach_(-1, left))

    clutch = J((44, 0, -52), (-0.1, 0.0, -0.25))
    knee(11.5, "in", -20, (6, 0, 6), clutch, J((40, 0, -20)))
    knee(ROAR, "smooth", -24, (14, 0, 4), clutch, J((44, 0, -18)))
    knee(ROAR + 0.18, "out", -4, (10, -14, 0), clutch, J((112, 0, -20)), 6)
    knee(HUSH - 0.08, "smooth", -6, (8, -16, 0), clutch, J((116, 0, -18)), 6)
    knee(HUSH + 0.16, "smooth", -12, (-6, 6, 0), clutch, J((60, 0, -16)))
    knee(13.62, "smooth", -20, (-18, 0, 0), J((40, 0, -20)), J((38, 0, -14)))
    pose(HH, "smooth", -8, 0, 0, (6, 0, 0), step=6, right=J((20, 0, 6)), left=J((12, 0, -8)))
    # H: it comes out on the warm air; two fingers; held up to the light of the fire
    pose(14.2, "smooth", -3, 0, 0, (14, 4, 0), step=5, right=J((30, 0, 8)), left=J((8, 0, -8)))
    pose(CATCH, "in", -6, 6, 0, (10, -6, 0), step=5, right=TAKE, left=J((6, 0, -9)))
    # up beside the face; they look at it; then at whoever is watching
    pose(14.72, "smooth", 0, 0, 0, (2, -26, 0), step=5, right=SHOW, left=J((4, 0, -9)))
    pose(15.15, "smooth", 0, 0, 0, (1, -28, 2), step=5, right=SHOW, left=J((4, 0, -9)))
    pose(15.36, "out", 1, 0, 0, (0, 4, 6), step=5, right=SHOW, left=J((4, 0, -9)))
    pose(I, "smooth", 1, 0, 0, (-1, 4, 7), step=5, right=SHOW, left=J((4, 0, -9)))
    # I: away from it, the scrap into the breast pocket; the heel
    pocket = ((0.12, 3.6, -0.72), (-0.85, 0.1, -0.5))
    pose(16.0, "smooth", -3, 8, 0, (-4, -4, 0), step=0, right=((0.7, 4.0, -1.15), (-0.35, 0.3, -0.88)), left=J((6, 0, -8)))
    pose(16.3, "smooth", -3, 6, 0, (-14, -4, 0), step=0, right=pocket, left=J((4, 0, -10)))
    kick = (J((14, 0, 4), (0, 0, 0)), J((-64, 0, -6), (0, 0.1, 0)))
    pose(KICK - 0.12, "smooth", -8, 0, 0, (0, 0, 0), right=pocket, left=J((16, 0, -18)), hips=(J((8, 0, 4), (0, 0, 0)), J((26, 0, -5), (0, 0.1, 0))))
    pose(KICK, "in", -16, 0, 0, (10, 0, 0), right=pocket, left=J((34, 0, -24)), hips=kick)
    pose(CLANG, "smooth", -8, 0, 0, (6, 0, 0), right=J((26, 0, -10)), left=J((14, 0, -14)), hips=(J((8, 0, 5), (0, 0, 0)), J((-22, 0, -5), (0, 0, 0))))
    pose(17.2, "smooth", 0, 0, 0, (4, 0, 0), step=4, right=J((8, 0, 6)), left=J((6, 0, -8)))
    pose(LENGTH, "smooth", 1, 0, 0, (6, 0, 0), step=4, right=J((6, 0, 7)), left=J((5, 0, -8)))
    alive(m, 0.5, seed=11, t0=0.0, t1=LENGTH)
    walking(m, 7.0, 8.35, blend=0.2, speed=4.4, arms=0.6)
    walking(m, 15.87, 16.35, blend=0.15, speed=4.6, arms=0.4)
    return m


HELD = ((-0.05, -1.95, -0.1), (90, 90, 0))


def things(shot):
    # the Manual on the table: it knocks, it opens, it is slapped shut
    keys = [(0.0, 0.0)]
    for k, t in enumerate(KNOCKS):
        g = 0.035 + 0.03 * k
        keys += [(t - 0.02, 0.0), (t + 0.05, g), (t + 0.19, 0.0)]
    keys += [(BURST - 0.02, 0.0), (BURST + 0.3, 1.0), (SLAP - 0.16, 1.0), (SLAP, 0.0)]
    book = shot.prop("Grimoire", show=(0.0, 6.6), scale=S, open=keys)
    y = TOP + 0.01 + 0.215 * S
    at = w(BOOK[0], y, BOOK[1])
    book.at(0.0, at, (0, 0, 0), "linear")
    for k, t in enumerate(KNOCKS):
        s = (-1) ** k
        book.at(t - 0.02, at, (0, 0, 0), "linear").at(t + 0.05, w(0.03 * s, y + 0.05 + 0.03 * k, BOOK[1]), (2 + k, 1.5 * s, 1.5 * s), "out").at(t + 0.16, at, (0, 0, 0), "in")
    book.at(BURST - 0.02, at, (0, 0, 0), "linear").at(BURST + 0.08, w(0, y + 0.16, BOOK[1]), (0, 0, 0), "out").at(BURST + 0.2, at, (0, 0, 0), "in")
    book.at(LENGTH, at, (0, 0, 0), "linear")
    # in the fire
    fire = shot.prop("Grimoire", show=(THROW, LENGTH), scale=S, open=[(0.0, 0.0), (LAND + 0.05, 0.0), (LAND + 0.4, 1.0)])
    bed = w(-0.25, 2.6, -8.1)
    fire.at(THROW, w(0.45, 4.1, -5.0), (40, 60, 80), "linear").at(THROW + 0.3, w(0.2, 4.4, -5.6), (10, 30, 60), "linear")
    fire.at(LAND, bed, (-6, 8, 0), "in").at(LAND + 0.12, w(-0.25, 2.8, -8.15), (4, 6, 0), "out").at(LAND + 0.24, bed, (0, 5, 0), "in").at(LENGTH, bed, (0, 5, 0), "linear")
    shot.prop("FurnaceCoals", scale=1.0).at(0.0, w(0, 1.76, -8.2), (0, 0, 0))
    shot.prop("CoalHeap", scale=0.95).at(0.0, w(-6.5, 0.0, -4.2), (0, 20, 0))
    shot.prop("BoilerShovel", scale=1.0).at(0.0, w(-5.4, 0.02, -1.0), (-8, 10, 0))
    # the firebox's door: open; the heel
    door = shot.prop("FurnaceDoor")

    def swing(t, yaw, ease):
        """The door's place when it stands `yaw` open about its hinges (its own pivot is under its middle)."""
        a = math.radians(yaw)
        x, z = 1.825, 0.39
        door.at(t, w(HINGE[0] + x * math.cos(a) + z * math.sin(a), HINGE[1], HINGE[2] - x * math.sin(a) + z * math.cos(a)), (0, yaw, 0), ease)

    swing(0.0, -OPEN, "linear")
    swing(KICK, -OPEN, "linear")
    for i in range(1, 9):
        u = i / 8
        swing(round(KICK + (CLANG - KICK) * u, 4), -OPEN * (1 - u ** 1.5), "linear")
    swing(CLANG + 0.07, -2.6, "out")
    swing(CLANG + 0.15, 0, "in")
    swing(LENGTH, 0, "linear")
    # what is left of the page: up out of the mouth on the warm air, and down to the hand
    scrap = shot.prop("BurntScrap", show=(13.75, I), scale=0.8)
    path = ((13.75, 0.2, 3.6, -5.9, 10, 0, 40), (13.98, 0.55, 4.6, -5.1, -20, 120, 10), (14.16, 1.0, 5.3, -4.7, 30, 240, -20), (14.32, 0.85, 5.35, -4.45, 10, 325, 15),
)
    for t, x, yy, z, a, b, c in path:
        scrap.at(t, w(x, yy, z), (a, b, c), "linear" if t < 14 else "smooth")
    # (one scrap the whole way: it goes with the hand from here; the one held takes over at the cut)
    for t, root, grip in ((CATCH, (-6, 6, 0), TAKE), (14.72, (0, 0, 0), SHOW), (I, (1, 0, 0), SHOW)):
        p, r = in_hand(root, grip)
        x, y, z = posekit.euler(r)
        scrap.at(t, p, (x, y + 360, z), "smooth")


def make():
    shot = Shot("WinFinalBureau", "Sets", LENGTH, note="A shop win told for the Bureau: a name that writes itself, one letter short.")
    shot.room = (OX - 8.2, OZ - 11.6, OX + 8.2, OZ + 10.0, 11.0)
    m = victim()
    m.build()
    me = shot.actor("victim", m)
    me.mark(0.0, w(STAND[0], 0, STAND[1]), 180.0, "linear").mark(6.62, w(STAND[0], 0, STAND[1]), 180.0, "smooth")
    me.mark(7.05, w(0.25, 0, 1.7), 30.0, "linear").mark(7.2, w(0.2, 0, 1.2), 6.0, "linear").mark(8.35, w(FIRE[0], 0, FIRE[1]), 0.0, "out")
    me.mark(I - 0.02, w(FIRE[0], 0, FIRE[1]), 0.0, "linear").mark(I, w(FIRE[0], 0, FIRE[1]), 0.0, "smooth")
    me.mark(16.03, w(-0.45, 0, -1.6), -170.0, "linear").mark(16.37, w(AWAY[0], 0, AWAY[1] - 0.4), -178.0, "out").mark(LENGTH, w(AWAY[0], 0, AWAY[1] - 0.4), -178.0, "linear")
    me.hold("Grimoire", "Right Arm", *HELD, t0=6.6, t1=THROW, scale=S, open=[(0.0, 0.0)])
    me.hold("BurntScrap", "Right Arm", *show_hold(), t0=I, t1=16.3, scale=0.8)
    things(shot)

    dolly = framing.dolly
    shot.subjects.append((0.0, LENGTH, None, True))
    # A: over the table at them, the boiler's open mouth over their shoulder
    dolly(shot, 0.0, B, w(2.3, 3.9, 8.9), w(1.9, 3.95, 7.9), w(-0.3, 4.05, 0.0), w(-0.35, 4.15, 0.0), fov0=46, fov1=43, shake=0.35, seed=1)
    # B: the page, over it
    dolly(shot, B, C, w(0.05, 6.3, 5.3), w(-0.02, 5.6, 4.85), w(0.05, TOP + 0.4, 3.7), w(-0.02, TOP + 0.4, 3.78), fov0=42, fov1=36, roll0=180, roll1=180, shake=0.2, seed=2)
    # C: the face
    dolly(shot, C, D, w(-1.7, 3.35, 7.3), w(-1.45, 3.5, 6.9), w(0.1, 4.3, 2.0), w(0.1, 4.45, 2.0), fov0=42, fov1=40, shake=0.25, seed=3)
    # D: low beside the mouth: they come
    dolly(shot, D, E, w(4.3, 1.5, -5.2), w(4.1, 1.45, -4.9), w(0.4, 4.3, 1.2), w(-0.1, 4.0, -2.6), fov0=54, fov1=64, shake=0.5, seed=4)
    # E: from inside the fire
    dolly(shot, E, F, w(1.35, 3.5, -10.6), w(1.1, 3.4, -10.4), w(-0.25, 3.35, -5.0), w(-0.2, 3.4, -5.0), fov0=58, fov1=54, shake=0.3, seed=5)
    # F: the page in the fire
    dolly(shot, F, G, w(-0.2, 5.1, -9.5), w(-0.25, 4.75, -9.15), w(-0.25, 2.8, -7.95), w(-0.25, 2.8, -7.9), fov0=46, fov1=42, shake=0.3, seed=6)
    # G: beside them, the mouth at the edge
    dolly(shot, G, HH, w(2.3, 2.3, -5.3), w(2.1, 2.5, -5.2), w(-0.1, 3.0, -2.7), w(-0.1, 3.7, -2.7), fov0=54, fov1=54, shake=0.4, seed=7)
    # H: from the mouth: the scrap, the face
    dolly(shot, HH, I, w(0.35, 4.45, -7.2), w(0.45, 4.5, -6.8), w(0.6, 4.95, -2.7), w(0.68, 5.0, -2.7), fov0=52, fov1=46, shake=0.2, seed=8)
    # I: they come away from it; behind them it shuts its mouth
    dolly(shot, I, LENGTH, w(4.4, 2.7, 4.4), w(4.8, 2.9, 5.4), w(0.1, 3.9, -2.4), w(0.0, 4.2, -2.6), fov0=50, fov1=48, shake=0.25, seed=9)

    shot.grade = (0.0, 0.0, 0.0, (255, 253, 250))
    fire, red, cool, lamp = (255, 168, 92), (255, 60, 34), (150, 178, 232), (255, 234, 212)
    # the fire: out of the mouth, and in the box itself
    for t0, t1, c, k in ((0.0, E, fire, 1.0), (E, ROAR, fire, 1.8), (ROAR, HUSH, red, 3.4), (HUSH, CLANG, fire, 1.1), (CLANG, LENGTH, fire, 0.16)):
        shot.light("spot", w(0, 3.3, -7.2), w(0, 2.7, 3.0), color=c, brightness=1.5 * k, range=22, angle=88, show=(t0, t1), flicker=0.18)
        shot.light("point", w(0, 3.9, -8.2), color=c, brightness=1.0 * k, range=9, shadows=False, show=(t0, t1), flicker=0.2)
        shot.light("point", w(0, 3.6, -4.6), color=c, brightness=0.3 * k, range=12, shadows=False, show=(t0, t1), flicker=0.18)
    # the lamp over the table, the lamp by the wall, a cool edge from the door
    shot.light("spot", w(-0.6, 8.6, 4.6), w(0.0, 3.2, 2.6), color=lamp, brightness=0.5, range=13, angle=70)
    shot.light("point", w(-4.9, 8.0, 0.4), color=lamp, brightness=0.35, range=16, shadows=False)
    shot.light("point", w(4.9, 8.0, 4.6), color=lamp, brightness=0.3, range=16, shadows=False)
    shot.light("spot", w(-5.0, 6.8, 9.4), w(0.0, 3.4, 0.0), color=cool, brightness=0.8, range=22, angle=60, shadows=False)
    shot.light("spot", w(5.6, 6.4, -4.2), w(0.0, 3.8, 1.0), color=cool, brightness=0.6, range=14, angle=60, shadows=False)
    for k, t in enumerate(KNOCKS):
        shot.event(t, "fx", name="shake", strength=0.18 + 0.08 * k, dur=0.2)
    shot.event(BURST, "fx", name="shake", strength=0.5, dur=0.3)
    shot.event(ROAR, "fx", name="shake", strength=0.6, dur=0.6)
    shot.event(CLANG, "fx", name="shake", strength=0.4, dur=0.25)
    return shot


shot = make()
