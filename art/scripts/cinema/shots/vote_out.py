"""Voted out (everyone, in the war room, where every vote happens: VoteService): the shot VoteOut. Plan 08
(docs/handoff/plans-2026-11-30), the owner's mark of 2026-12-22: Redo. Reference: art/refs/cinema/VoteOut.toml.

What it is about: a lamp finds one person, the whole table points at them, the lamp takes them. The old scene pushed in on a
body that was already dissolving. The one strike is their fists on the table; before it nobody makes a sound, after it the
light goes.

A 0.0-3.5   From the screen, looking back at the table: everybody reads the votes (the presenter counts them in at the side,
            Presenters/Verdict). At CLIMAX the gavel; heads start to turn, one after another.
B 3.5-5.4   What that one sees: the lamp comes on, every face across the table is on us. An arm comes up, straight at the lens,
            and stays. Then another.
C 5.4-6.7   Their face: right, left, back into the chair.
D 6.7-7.8   High over the far side, under the ring of lamps: the whole table, and every arm at it on one chair. The two beside them last.
E 7.8-8.95  Past the neighbour's arm: they stand, both fists on the wood.
F 8.95      From the middle of the table: the head says no. Nobody moves.
  9.75      The lamp goes out. When it comes back the chair is empty and still turning. The arms have not come down.

Who points is not who voted (votes are secret): everyone at the table does, whatever they chose."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import footwork, framing
from cinema.acting import alive, body_reach, local_of, soft
from cinema.shot import Shot
from cinema.shots.arrest import EAST, SIT_R, body, grip, ry, seat
from motion import Motion

CLIMAX = 2.9
LAMP = 3.5
RISE, SLAM = 7.9, 8.42
OFF, ON = 9.75, 10.25
LENGTH = 12.6
STAND = 15.75  # where they stand at the table's edge (13.05)
HEAD_SIT, HEAD_UP = (19.9, 4.6, 0.0), (15.0, 4.7, 0.0)
# the places filled, in this order: across, the two beside them, the ones either side of across, the quarters, the rest (30 degrees round from the south)
PLACES = [9, 4, 2, 10, 8, 6, 0, 5, 1, 7, 11]
# when each arm comes up: across first and alone, then faster and faster, the two beside them last
RAISE = {9: 4.35, 10: 4.85, 8: 5.05, 7: 5.7, 11: 5.8, 6: 6.05, 0: 6.2, 5: 6.65, 1: 6.8, 2: 7.12, 4: 7.36}

LEGS = dict(rHip=J((52, 0, 6)), lHip=J((50, 0, -6)))


def aim(side, joints, off, x, z, yaw, target):
    """A straight arm at a point it cannot reach: the fist as far out toward it as an arm is long."""
    torso = posekit.fk({k: v for k, v in joints.items() if k in ("root",)}, off)["Torso"]
    shoulder = (torso @ np.array([side * 1.5, 1.0, 0.0, 1.0]))[:3]
    t = np.array(local_of((x, z), yaw, target))
    way = (t - shoulder) / np.linalg.norm(t - shoulder)
    return body_reach(side, joints, off, tuple(shoulder + way * 2.0), None, max_slide=0.35)


def witness(i, k):
    """Someone at the table: reads the votes, turns, points, and is a statue from then on."""
    m = Motion(f"VoteOut_seat{i + 1}", LENGTH, note="Voted out: someone at the table.")
    x, z, yaw = seat(k)
    sx, _, sz = local_of((x, z), yaw, HEAD_SIT)
    look = math.degrees(math.atan2(-sx, -sz))  # + left: the way to the one voted out
    nx, _, nz = local_of((x, z), yaw, (0.0, 0.0, -28.0))
    screen = max(-78.0, min(78.0, math.degrees(math.atan2(-nx, -nz))))  # and to the screen on the north wall
    side = 1 if look <= 0 else -1
    turn = max(-34.0, min(34.0, look * 0.45))
    left = max(-80.0, min(80.0, look - turn))
    late = 0.09 * ((i * 5) % 4)
    at = RAISE[k]
    idle = [dict(rShoulder=J((30, 0, -8)), lShoulder=J((31, 0, 8))), dict(rShoulder=J((60, 0, -14)), lShoulder=J((30, 0, 6))),
            dict(rShoulder=J((28, 0, -4)), lShoulder=J((62, 0, 12)))][i % 3]
    other = "lShoulder" if side > 0 else "rShoulder"
    mine = "rShoulder" if side > 0 else "lShoulder"
    st = screen * 0.12
    m.key(0.0, root=(-6, st, 0), neck=(4, screen * 0.8, 0), **LEGS, **idle)
    m.key(CLIMAX - 0.6 + late, "smooth", root=(-7, st, 0), neck=(2, screen * 0.84, 0), **LEGS, **idle)
    # the gavel: the head goes first, nobody hurries
    m.key(CLIMAX + 0.12 + late * 1.6, "smooth", root=(-7, st, 0), neck=(2, screen * 0.84, 0), **LEGS, **idle)
    m.key(CLIMAX + 0.85 + late * 1.6, "smooth", root=(-7, turn * 0.4, 0), neck=(-2, max(-80, min(80, look - turn * 0.4)), 0), **LEGS, **idle)
    m.key(at - 0.16, "smooth", root=(-6, turn * 0.45, 0), neck=(-3, max(-80, min(80, look - turn * 0.45)), 0), **LEGS, **idle)
    # the arm: a small drop first, up past the line, and onto it (0.45 s, like the film's); then nothing moves
    dip = dict(rShoulder=J((16, 0, 4)), lShoulder=J((16, 0, -4)))[mine]
    m.key(at, "smooth", root=(-8, turn * 0.5, 0), **LEGS, **{mine: dip, other: idle[other]})
    lean = -13 if k in (2, 4) else -10
    joints = dict(root=(lean, turn, 0), **LEGS)
    high = (HEAD_SIT[0], HEAD_SIT[1] + 3.0, HEAD_SIT[2])
    m.key(at + 0.3, "out", root=(lean - 1, turn, 0), neck=(9, left, 0), **LEGS, **{mine: aim(side, joints, (0, 0, 0), x, z, yaw, high), other: idle[other]})
    held = {mine: aim(side, joints, (0, 0, 0), x, z, yaw, (HEAD_SIT[0] - 0.8, 4.2, 0.0)), other: idle[other]}
    m.key(at + 0.5, "smooth", root=(lean, turn, 0), neck=(10, left, 0), **LEGS, **held)
    m.key(LENGTH, root=(lean, turn, 0), neck=(10, left, 0), **LEGS, **held)
    soft(m, head=3.0, arms=5.0, head_damp=0.7, arm_damp=0.8)
    alive(m, 0.5, seed=i + 2, t0=0.0, t1=at - 0.1)
    return m


def chosen():
    m = Motion("VoteOut_out", LENGTH, note="Voted out: the one the table points at.")

    def key(t, ease, lean, turn=0.0, roll=0.0, up=0.0, neck=(0, 0, 0), **arms):
        joints, off = body(lean, turn, roll, up)
        m.key(t, ease, offset=off, neck=neck, **joints, **arms)

    lap = dict(rShoulder=J((30, 0, -8), (-0.05, 0, -0.15)), lShoulder=J((31, 0, 8), (0.05, 0, -0.15)))
    rests = dict(rShoulder=J((34, 0, 6)), lShoulder=J((34, 0, -6)))  # on the chair's arms
    zero = (0, 0, 0)
    # the screen is on their right (north): reading it with everyone else, chin up
    m.key(0.0, offset=zero, root=(-6, -8, 0), neck=(4, -58, 0), **LEGS, **lap)
    m.key(LAMP, "smooth", offset=zero, root=(-6, -8, 0), neck=(4, -60, 0), **LEGS, **lap)
    # the light: a stop. Then the head comes round slowly to the table
    m.key(LAMP + 0.14, "out", offset=(0, 0.02, 0.04), root=(-3, -7, 0), neck=(9, -58, 0), **LEGS, **lap)
    m.key(LAMP + 0.55, "smooth", offset=zero, root=(-4, -6, 0), neck=(6, -56, 0), **LEGS, **lap)
    m.key(4.55, "smooth", offset=zero, root=(-5, 0, 0), neck=(0, 2, 0), **LEGS, **lap)
    m.key(5.3, "smooth", offset=zero, root=(-5, 0, 0), neck=(-2, 4, 0), **LEGS, **lap)
    # right, left, each to somebody's arm; every look pushes them further back into the chair
    m.key(5.62, "out", offset=(0, 0.02, 0.06), root=(-1, -5, 0), neck=(2, -44, -3), **LEGS, **rests)
    m.key(5.95, "smooth", offset=(0, 0.02, 0.06), root=(-1, -5, 0), neck=(2, -46, -3), **LEGS, **rests)
    m.key(6.25, "out", offset=(0, 0.03, 0.1), root=(2, 6, 0), neck=(2, 46, 4), **LEGS, **rests)
    m.key(6.55, "smooth", offset=(0, 0.03, 0.1), root=(2, 6, 0), neck=(2, 48, 4), **LEGS, **rests)
    m.key(6.85, "smooth", offset=(0, 0.03, 0.12), root=(3, 0, 0), neck=(4, 4, 0), **LEGS, **rests)
    m.key(RISE - 0.12, "smooth", offset=(0, 0.0, 0.1), root=(-10, 0, 0), neck=(-2, 0, 0), **LEGS, rShoulder=J((14, 0, 6)), lShoulder=J((14, 0, -6)))
    # up, the fists over the shoulders, and down on the wood
    m.key(RISE + 0.22, "out", rHip=J((4, 0, 2)), lHip=J((-8, 0, -2)))
    key(RISE + 0.24, "out", 7, 0, 0, 0.04, neck=(6, 0, 0), rShoulder=J((112, 0, 10)), lShoulder=J((112, 0, -10)))
    key(RISE + 0.36, "smooth", 9, 0, 0, 0.04, neck=(8, 0, 0), rShoulder=J((124, 0, 8)), lShoulder=J((124, 0, -8)))
    key(SLAM, "snap", -30, 0, 0, 0.0, neck=(22, 0, 0))
    key(SLAM + 0.12, "out", -26, 0, 1, 0.0, neck=(12, 0, 0))
    key(SLAM + 0.32, "smooth", -28, 0, 0, 0.0, neck=(20, 0, 0))
    # no. no. (small, the shoulders still)
    key(SLAM + 0.5, "smooth", -28, 0, 0, 0.0, neck=(19, 17, 2))
    key(SLAM + 0.7, "smooth", -28, 0, 0, 0.0, neck=(19, -17, -2))
    key(SLAM + 0.9, "smooth", -28, 0, 0, 0.0, neck=(18, 13, 1))
    key(SLAM + 1.08, "smooth", -28, 0, 0, 0.0, neck=(18, 0, 0))
    # and they know
    key(OFF, "smooth", -31, 0, 0, 0.0, neck=(9, 0, 0))
    key(LENGTH, "smooth", -31, 0, 0, 0.0, neck=(9, 0, 0))
    m.plant(RISE + 0.2, None, stance=0.16)
    return m


def make():
    shot = Shot("VoteOut", "Meeting", LENGTH, note="Voted out: the table points, the lamp goes out, the chair is empty.")
    shot.room = (-29.0, -29.0, 29.0, 29.0, 17.0)

    out = shot.actor("suspect", chosen(), show=(0.0, OFF + 0.2))
    out.mark(0.0, (SIT_R, 0, 0), EAST).mark(RISE, (SIT_R, 0, 0), EAST).mark(RISE + 0.3, (STAND + 0.5, 0, 0), EAST, "out")
    out.mark(SLAM, (STAND, 0, 0), EAST, "in").mark(LENGTH, (STAND, 0, 0), EAST)
    grip(out, 1, SLAM, OFF + 0.2, lambda t: (12.55, 3.8, -1.25), direction=(-0.45, -1.0, 0.0), step=0.25)
    grip(out, -1, SLAM, OFF + 0.2, lambda t: (12.55, 3.8, 1.25), direction=(-0.45, -1.0, 0.0), step=0.25)
    soft(out.motion, head=3.2, arms=5.5, head_damp=0.66, arm_damp=0.8)
    alive(out.motion, 0.6, seed=3, t0=0.0, t1=RISE - 0.3)
    out.motion.build()

    for i, k in enumerate(PLACES):
        x, z, yaw = seat(k)
        m = witness(i, k)
        m.build()
        shot.actor(f"everyone:{i + 1}", m).mark(0.0, (x, 0, z), yaw)
    footwork.apply(shot)

    # their own chair (whatever chair stands at that place in the match): it turns once nobody is in it
    chair = shot.prop("WarChair", scale=1.3, swap=True)
    chair.at(0.0, (19.6, 0, 0), (0, EAST, 0)).at(ON - 0.02, (19.6, 0, 0), (0, EAST, 0), "linear")
    n = 26
    for i in range(n + 1):  # a turn and a bit, dying away; it comes to rest looking off, away from them
        u = i / n
        t = ON + (LENGTH - 0.4 - ON) * u
        chair.at(t, (19.6, 0, 0), (0, EAST + 40 + 285 * (1 - (1 - u) ** 2.6), 0), "linear")

    # ---- the cameras ----
    framing.dolly(shot, 0.0, LAMP, (4.4, 5.4, -14.0), (3.0, 5.2, -11.6), (1.2, 4.5, 8.0), (2.0, 4.5, 8.0), fov0=34, fov1=31, shake=0.5, seed=1, cut=False)
    framing.dolly(shot, LAMP, 5.4, (6.5, 4.9, 0.3), (-0.5, 4.7, 0.2), (-19.9, 4.5, 0.0), (-19.9, 4.5, 0.0), fov0=30, fov1=28, shake=0.5, seed=2)
    framing.dolly(shot, 5.4, 6.7, (11.6, 4.5, 1.5), (12.3, 4.5, 1.2), (19.8, 4.45, 0.0), (19.8, 4.5, 0.0), fov0=30, fov1=27, shake=0.7, seed=3)
    framing.dolly(shot, 6.7, 7.8, (-13.5, 10.4, 0.1), (-10.0, 9.8, 0.1), (9.0, 2.4, 0.0), (10.0, 2.8, 0.0), fov0=62, fov1=57, shake=0.3, seed=4)
    framing.dolly(shot, 7.8, 8.95, (13.4, 5.5, 13.4), (13.0, 5.4, 12.6), (17.4, 4.3, 0.0), (16.6, 4.2, 0.0), fov0=40, fov1=37, shake=1.0, seed=5)
    framing.dolly(shot, 8.95, LENGTH, (3.4, 5.9, 0.6), (4.3, 5.8, 0.4), (17.2, 4.0, 0.0), (17.8, 4.0, 0.0), fov0=42, fov1=39, shake=0.5, seed=6)

    # ---- light: the screen's cold while they read; then one lamp over one chair, and what falls off it on the hands round it
    shot.grade = (0.18, -0.05, 0.0, (238, 240, 252))
    shot.light("spot", (0.0, 10.5, -26.5), (2.0, 3.6, 3.0), color=(176, 204, 255), brightness=3.2, range=56, angle=84, shadows=False, show=(0.0, LAMP))
    for a, b in ((LAMP, OFF), (ON, LENGTH)):
        shot.light("spot", (17.0, 14.0, 0.0), (17.6, 2.0, 0.0), color=(255, 232, 196), brightness=3.2, range=26, angle=66, show=(a, b))
        shot.light("spot", (3.0, 12.0, 0.0), (17.0, 4.0, 0.0), color=(255, 226, 190), brightness=1.5, range=36, angle=110, shadows=False, show=(a, b))
        shot.light("spot", (9.0, 9.0, 11.0), (16.2, 4.0, 0.0), color=(255, 226, 190), brightness=0.7, range=26, angle=50, shadows=False, show=(a, b))
        shot.light("spot", (26.0, 9.0, 0.0), (6.0, 3.6, 0.0), color=(150, 184, 255), brightness=0.7, range=46, angle=110, shadows=False, show=(a, b))

    # the ones across, who raise the first arm at us; and the whole table for the one look down at it
    shot.light("spot", (-7.0, 9.5, 0.0), (-19.6, 3.8, 0.0), color=(255, 226, 190), brightness=1.5, range=24, angle=95, shadows=False, show=(LAMP, 5.4))
    shot.light("spot", (0.0, 16.0, 0.0), (0.5, 0.0, 0.0), color=(255, 226, 190), brightness=1.7, range=34, angle=125, shadows=False, show=(6.7, 7.8))

    # ---- the beats ----
    shot.event(CLIMAX, "sfx", slot="gavel")
    shot.event(LAMP, "sfx", slot="holdTick")
    shot.event(SLAM, "sfx", slot="gameWrong")
    shot.event(SLAM, "fx", name="shake", strength=0.35, dur=0.3)
    shot.event(OFF, "sfx", slot="holdTick")
    shot.event(OFF, "fx", name="black", dur=ON - OFF)
    shot.event(ON, "sfx", slot="holdTick")
    shot.event(ON + 0.75, "card", key="result", dur=1.35)
    shot.event(LENGTH - 0.22, "fx", name="black")
    return shot


vote_out = make()
