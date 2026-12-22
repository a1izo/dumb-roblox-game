"""Ace's arrest (everyone, in the war room, where every arrest happens: ArrestService): two shots that share their first six
seconds and end differently, ArrestGuilty and ArrestInnocent. Plan 08 (docs/handoff/plans-2026-11-30), the owner's answer of
2026-12-22: "Yes, rebuild it first". Reference: art/refs/cinema/Arrest.toml.

What it is about: two of Ace's people come up on a suspect in their own chair, throw them over the table in front of
everyone and cuff them. The one strike is the slam; before it is quiet, after it is slow.

A 0.0-2.3   Low over the table on the suspect in their chair. Two shapes come out of the dark behind the chair, one from
            either side. A hand closes on each arm; the suspect's head turns to it.
B 2.3-3.7   Side on along the table's edge: up out of the chair, driven forward, over the table. They land on it at SLAM.
C 3.7-4.85  At the height of the wood: the cheek on it, face to the lens, a hand on the back holding them there.
D 4.85-6.0  From behind and above: one wrist, the other wrist. Click, click.
Guilty E    Hauled up; the head hangs, then comes up slowly on its own and looks across the table at everyone. They take
            them away towards the records door, the head staying behind on the table until the cut.
Innocent E  One of them has a hand at their earpiece and stops. The cuffs come off. They step back. The suspect gets up off
            the table by their own hands and looks at them.
Innocent F  Ace's screen on the north wall; it goes dark.

The war room (maps/venues/meeting/plan.py, its own origin): table top 3.25 high with its edge at 13.05, chairs at 19.6; the
suspect is always at the east place (the case wall behind them), the others in the places round them ("everyone:k", the
nearest first; an empty place is an empty chair)."""

import math
import os

import numpy as np

import posekit
from animlib import J
from cinema import footwork, framing
from cinema.acting import alive, body_reach, local_of, soft, walking
from cinema.shot import Shot
from motion import Motion

SIT_R = 19.92  # where a seated body's root is (Shared/Seating)
OVER_R = 14.55  # the hips' place with the body over the table
GRAB, YANK, SLAM = 1.72, 2.34, 3.02
CLICK1, CLICK2 = 5.02, 5.52
SPLIT = 6.0
EAST = 90.0  # the yaw that faces the table from the east place
CUFF_SCALE = 1.6
LENGTHS = {"Guilty": 9.4, "Innocent": 10.8}

REF_HIP = posekit.fk({})["Torso"] @ np.array([0.0, -1.0, 0.0, 1.0])


def body(lean, turn=0.0, roll=0.0, up=0.0):
    """A standing body leaning about its hips (- forward), the hips over the feet and `up` studs higher."""
    joints = dict(root=(lean, turn, roll))
    hip = posekit.fk(joints)["Torso"] @ np.array([0.0, -1.0, 0.0, 1.0])
    off = (REF_HIP[:3] - hip[:3]) + np.array([0.0, up, 0.0])
    return joints, tuple(round(float(v), 3) for v in off)


def ry(yaw):
    a = math.radians(yaw)
    return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])


def world(actor, t, part, local=(0.0, 0.0, 0.0)):
    """A point of a body part, in the set's space, at time t (the keyed pose, before the springs)."""
    v = actor.path.value(t)
    pose, off = actor.motion.sample(min(t, actor.motion.length))
    joints = {j: J(p[:3], p[3:]) for j, p in pose.items()}
    m = posekit.fk(joints, tuple(off))[part]
    return np.array(v[:3]) + ry(float(v[3])) @ (m @ np.array([*local, 1.0]))[:3]


def grip(actor, side, t0, t1, target, direction=None, step=1 / 12, slide=0.6):
    """This side's fist on a moving target (a function of time, in the set's space) from t0 to t1."""
    name = "rShoulder" if side > 0 else "lShoulder"
    n = max(1, int(round((t1 - t0) / step)))
    m = actor.motion
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        v = actor.path.value(t)
        root = m.channels["root"].value(t)
        off = m.offset.value(t) if m.offset.keys else np.zeros(3)
        joints = dict(root=tuple(root[:3]))
        tgt = local_of((float(v[0]), float(v[2])), float(v[3]), tuple(target(t)))
        d = None if direction is None else tuple(ry(float(v[3])).T @ np.array(direction, float))
        m.key(round(t, 4), "smooth" if i == 0 else "linear", **{name: body_reach(side, joints, tuple(off), tgt, d, max_slide=slide)})


ARMS_REST = dict(rShoulder=J((6, 0, -3)), lShoulder=J((4, 0, 4)))
BACK = dict(rShoulder=J((-26, 0, -13), (-0.24, 0.06, 0.2)), lShoulder=J((-26, 0, 13), (0.24, 0.06, 0.2)))  # cuffed behind


def suspect(kind, length):
    m = Motion(f"Arrest{kind}_suspect", length, note="The arrest: the suspect.")

    def key(t, ease, lean, turn=0.0, roll=0.0, up=0.0, neck=(0, 0, 0), **arms):
        joints, off = body(lean, turn, roll, up)
        m.key(t, ease, offset=off, neck=neck, **joints, **arms)

    legs = dict(rHip=J((52, 0, 6)), lHip=J((50, 0, -6)))
    knees = dict(rShoulder=J((30, 0, -8), (-0.05, 0, -0.15)), lShoulder=J((31, 0, 8), (0.05, 0, -0.15)))
    # seated, listening to the table; the head comes round to the one on their right a moment before the hand lands
    m.key(0.0, offset=(0, 0, 0), root=(-6, 0, 0), neck=(2, 8, 0), **legs, **knees)
    m.key(0.95, "smooth", offset=(0, 0, 0), root=(-6, 0, 0), neck=(1, 10, 0), **legs, **knees)
    m.key(1.45, "smooth", offset=(0, 0, 0), root=(-5, -4, 0), neck=(-2, -26, 0), **legs, **knees)
    # the hands: a jolt down into the chair, the shoulders up
    m.key(GRAB + 0.07, "out", offset=(0, -0.08, 0.05), root=(-1, -7, 3), neck=(8, -40, -4), **legs,
          rShoulder=J((16, 0, 4)), lShoulder=J((22, 0, 2)))
    m.key(2.1, "smooth", offset=(0, 0, 0), root=(-3, -2, 1), neck=(4, -12, 0), **legs,
          rShoulder=J((18, 0, 6)), lShoulder=J((24, 0, 0)))
    # up: the chest pulled first, the head thrown back
    m.key(YANK + 0.02, "in", offset=(0, 0.02, 0.05), root=(4, 0, -2), neck=(-12, 6, 0), **legs,
          rShoulder=J((-10, 0, 22)), lShoulder=J((-8, 0, -20)))
    m.key(YANK + 0.26, "out", rHip=J((8, 0, 2)), lHip=J((-6, 0, -2)))
    key(YANK + 0.24, "out", 9, 4, 5, 0.12, neck=(18, -8, 6), rShoulder=J((-24, 0, 34)), lShoulder=J((-16, 0, -30)))
    key(SLAM - 0.16, "smooth", -14, 2, -2, 0.15, neck=(16, 10, 0), rShoulder=J((-20, 0, 26)), lShoulder=J((-6, 0, -34)))
    # over the table: chest and cheek on the wood, one bounce
    key(SLAM, "snap", -53, 0, 0, 0.34, neck=(-10, 30, 0), rShoulder=J((-34, 0, 16)), lShoulder=J((30, 0, -30)))
    key(SLAM + 0.13, "out", -47, 1, 2, 0.36, neck=(-4, 46, 6), rShoulder=J((-40, 0, 8)), lShoulder=J((20, 0, -26)))
    key(SLAM + 0.34, "smooth", -51, 0, 0, 0.34, neck=(-16, 62, 8), rShoulder=J((-38, 0, 2)), lShoulder=J((-4, 0, -16)))
    # held there: one push up against the hand, and down again (the shoulders, not the head)
    key(3.95, "smooth", -51, 0, 0, 0.34, neck=(-15, 64, 8), rShoulder=BACK["rShoulder"], lShoulder=J((-16, 0, -4)))
    key(4.25, "out", -45, -3, 4, 0.36, neck=(-6, 60, 4), rShoulder=BACK["rShoulder"], lShoulder=J((-24, 0, 6)))
    key(4.5, "out", -51, 0, 0, 0.34, neck=(-15, 64, 8), **BACK)
    key(CLICK1, "smooth", -51, 0, 0, 0.34, neck=(-15, 64, 8), **BACK)
    key(CLICK1 + 0.09, "out", -49.5, -2, 1, 0.34, neck=(-13, 62, 8), **BACK)
    key(CLICK2, "smooth", -51, 0, 0, 0.34, neck=(-15, 64, 8), **BACK)
    key(CLICK2 + 0.09, "out", -49.5, 2, -1, 0.34, neck=(-13, 62, 8), **BACK)
    if kind == "Guilty":
        key(SPLIT + 0.05, "smooth", -51, 0, 0, 0.3, neck=(-15, 60, 8), **BACK)
        # hauled up, the back first and the head last; it hangs
        key(SPLIT + 0.5, "out", 3, -3, 3, 0.05, neck=(-34, 12, 4), **BACK)
        key(SPLIT + 0.85, "smooth", -5, 0, 0, 0.0, neck=(-30, 2, 3), **BACK)
        key(7.1, "smooth", -5, 0, 0, 0.0, neck=(-29, 0, 2), **BACK)
        # nobody touches them: the head comes up by itself, tips, and looks at the whole table
        key(7.95, "sine", 0, 0, 0, 0.0, neck=(7, 0, -9), **BACK)
        key(8.35, "smooth", 0, 0, 0, 0.0, neck=(8, 2, -10), **BACK)
        # led off to the door; the look stays on the table
        key(8.75, "smooth", -4, 0, 0, 0.0, neck=(6, 40, -6), **BACK)
        key(length, "smooth", -4, 0, 0, 0.0, neck=(4, 66, -4), **BACK)
    else:
        key(7.55, "smooth", -51, 0, 0, 0.34, neck=(-15, 64, 8), **BACK)
        # the wrists are free: the arms fall forward, find the wood, and push
        key(8.0, "smooth", -49, 0, 0, 0.3, neck=(-14, 50, 6), rShoulder=J((38, 0, 14)), lShoulder=J((44, 0, -16)))
        key(8.5, "sine", -30, 0, 0, 0.12, neck=(-14, 14, 2), rShoulder=J((62, 0, 4), (0, 0.2, 0)), lShoulder=J((64, 0, -4), (0, 0.2, 0)))
        # up on their own feet, one hand round the other wrist; then the head goes to Ace's screen, and stays there
        key(9.0, "smooth", -7, 0, 0, 0.0, neck=(-10, 0, 0), rShoulder=J((34, 0, -30), (-0.2, 0, -0.2)), lShoulder=J((40, 0, 26), (0.2, 0, -0.2)))
        key(9.2, "smooth", -7, 0, 0, 0.0, neck=(-8, 2, 0), rShoulder=J((34, 0, -30), (-0.2, 0, -0.2)), lShoulder=J((40, 0, 26), (0.2, 0, -0.2)))
        key(9.6, "out", -4, -12, 0, 0.0, neck=(8, -40, 2), rShoulder=J((32, 0, -28), (-0.2, 0, -0.2)), lShoulder=J((37, 0, 24), (0.2, 0, -0.2)))
        key(length, "smooth", -4, -12, 0, 0.0, neck=(8, -42, 2), rShoulder=J((32, 0, -28), (-0.2, 0, -0.2)), lShoulder=J((37, 0, 24), (0.2, 0, -0.2)))
    soft(m, head=3.2, arms=3.4, head_damp=0.62, arm_damp=0.6)
    m.plant(YANK + 0.2, None, stance=0.12)
    if kind == "Guilty":
        walking(m, 8.45, length + 1.0, speed=3.4, arms=False)
    alive(m, 0.5, seed=3, t0=0.0, t1=GRAB - 0.2)
    return m


def agent(kind, who, length):
    m = Motion(f"Arrest{kind}_{who}", length, note="The arrest: one of Ace's people.")

    def key(t, ease, lean, turn=0.0, roll=0.0, neck=(0, 0, 0), **arms):
        joints, off = body(lean, turn, roll)
        m.key(t, ease, offset=off, neck=neck, **joints, **arms)

    key(0.0, "smooth", -4, neck=(2, 0, 0), **ARMS_REST)
    key(GRAB - 0.45, "smooth", -4, neck=(-2, 0, 0), **ARMS_REST)
    key(GRAB, "out", -14, 4 if who == "a" else -4, neck=(-2, 0, 0))
    key(2.15, "smooth", -10, neck=(-4, 0, 0))
    key(YANK + 0.24, "out", 8, 0, -4, neck=(-6, 0, 0))
    key(SLAM - 0.1, "smooth", -10, neck=(-6, 0, 0))
    if who == "a":  # behind: works at the wrists
        key(SLAM + 0.06, "out", -20, neck=(-8, 0, 0))
        key(3.8, "smooth", -15, neck=(-16, 0, 0))
        key(5.9, "smooth", -16, neck=(-18, 0, 0))
    else:  # at the side: the weight on the back
        key(SLAM + 0.06, "out", -26, neck=(-2, 0, 0))
        key(3.8, "smooth", -22, neck=(-6, 0, 0))
        key(4.25, "out", -18, neck=(-6, 0, 0))
        key(4.5, "out", -26, neck=(-4, 0, 0))
        key(5.9, "smooth", -22, neck=(-4, 0, 0))
    if kind == "Guilty":
        key(SPLIT + 0.5, "out", 4, neck=(-2, 0, 0))
        key(SPLIT + 1.0, "smooth", -5, neck=(-2, 0, 0))
        key(8.4, "smooth", -5, neck=(-2, 0, 0))
        key(length, "smooth", -6, neck=(0, 0, 0))
    elif who == "b":  # the voice in the ear: a stop, a straightening, a look across at the other, a shake of the head
        key(6.35, "out", -8, 4, 2, neck=(-4, -14, 10))
        key(6.85, "smooth", -7, 4, 2, neck=(-6, -16, 10))
        key(7.0, "smooth", -6, neck=(-2, 34, 0))
        key(7.15, "smooth", -6, neck=(-2, 22, 0))
        key(7.32, "smooth", -6, neck=(-2, 40, 0))
        key(7.7, "smooth", -4, neck=(-4, 6, 0), **ARMS_REST)
        key(9.3, "smooth", -3, neck=(-6, 0, 0), **ARMS_REST)
        key(9.75, "smooth", -3, neck=(6, -18, 0), **ARMS_REST)
    else:
        key(6.7, "smooth", -14, neck=(-16, 0, 0))
        key(7.0, "out", -8, neck=(2, -34, 0))
        key(7.4, "smooth", -12, neck=(-14, -6, 0))
        key(7.65, "smooth", -14, neck=(-18, 0, 0))
        key(8.2, "smooth", -2, neck=(-8, 0, 0), **ARMS_REST)
        key(9.35, "smooth", -3, neck=(-6, 0, 0), **ARMS_REST)
        key(9.8, "smooth", -3, neck=(6, -44, 0), **ARMS_REST)
    walking(m, 0.0, 1.35, speed=4.6, arms=0.7)
    m.plant(1.3, None, stance=0.14)
    if kind == "Guilty":
        walking(m, 8.45, length + 1.0, speed=3.4, arms=False)
    return m


WITNESS = [4, 2, 5, 1, 6, 0, 7]  # the places filled, the suspect's neighbours first (k: 30 degrees round from the south)


def witness(kind, i, k, length):
    """Someone at the table, sitting: they look, they start at the slam, and they do not get up."""
    m = Motion(f"Arrest{kind}_seat{i + 1}", length, note="The arrest: someone at the table.")
    legs = dict(rHip=J((52, 0, 6)), lHip=J((50, 0, -6)))
    to = -1 if k < 3 else 1  # which way the suspect is from their chair (+ is left; it was the wrong way round until 2026-12-22)
    gap = abs(k - 3)
    look = to * max(20, 78 - 14 * gap)
    late = 0.09 * ((i * 5) % 4)
    arms = [dict(rShoulder=J((30, 0, -8)), lShoulder=J((31, 0, 8))), dict(rShoulder=J((62, 0, -14)), lShoulder=J((30, 0, 6))),
            dict(rShoulder=J((28, 0, -4)), lShoulder=J((66, 0, 12)))][i % 3]
    m.key(0.0, root=(-6, 0, 0), neck=(-2, -4 * to, 0), **legs, **arms)
    m.key(1.2 + late, root=(-6, 0, 0), neck=(-2, -4 * to, 0), **legs, **arms)
    m.key(1.75 + late, "smooth", root=(-6, look * 0.1, 0), neck=(0, look * 0.7, 0), **legs, **arms)
    m.key(SLAM - 0.05 + late * 0.4, "smooth", root=(-6, look * 0.12, 0), neck=(0, look * 0.8, 0), **legs, **arms)
    away = 9 if gap == 1 else 5
    m.key(SLAM + 0.16 + late * 0.6, "out", root=(4 + away * 0.3, look * 0.05, away * to), neck=(6, look * 0.85, 0), **legs,
          rShoulder=J((46, 0, 2)), lShoulder=J((44, 0, -2)))
    m.key(SLAM + 1.0 + late, "smooth", root=(-1, look * 0.1, away * 0.4 * to), neck=(-2, look * 0.85, 0), **legs, **arms)
    m.key(length, root=(-4, look * 0.12, 0), neck=(-4, look * 0.8, 0), **legs, **arms)
    return soft(m)


def seat(k, r=SIT_R):
    a = math.radians(30.0 * k)
    return math.sin(a) * r, math.cos(a) * r, 30.0 * k


def make(kind):
    length = LENGTHS[kind]
    guilty = kind == "Guilty"
    shot = Shot(f"Arrest{kind}", "Meeting", length, note="Ace's arrest, " + kind.lower() + ".")
    shot.room = (-29.0, -29.0, 29.0, 29.0, 17.0)

    him = shot.actor("suspect", suspect(kind, length))
    him.mark(0.0, (SIT_R, 0, 0), EAST).mark(YANK, (SIT_R, 0, 0), EAST).mark(YANK + 0.27, (18.1, 0, 0), EAST, "out")
    him.mark(SLAM, (OVER_R, 0, 0), EAST, "in")
    if guilty:
        him.mark(SPLIT + 0.05, (OVER_R, 0, 0), EAST).mark(SPLIT + 0.55, (15.9, 0, 0), EAST, "out").mark(8.4, (15.9, 0, 0), EAST)
        him.mark(8.75, (15.9, 0, -0.6), 40.0, "smooth").mark(length, (15.3, 0, -3.2), 14.0, "linear")
    else:
        him.mark(8.0, (OVER_R, 0, 0), EAST).mark(9.0, (15.2, 0, 0), EAST).mark(length, (15.2, 0, 0), EAST)

    a = shot.actor("agent:1", agent(kind, "a", length), extra=True)
    b = shot.actor("agent:2", agent(kind, "b", length), extra=True)
    # out of the dark on either side of the chair, into the gaps beside it, turned to the suspect
    a.mark(0.0, (24.6, 0, -8.6), 180.0).mark(0.75, (23.4, 0, -5.6), 160.0, "linear").mark(1.5, (20.3, 0, -4.5), 178.0, "out")
    b.mark(0.0, (24.9, 0, 9.4), 0.0).mark(0.8, (23.5, 0, 6.0), 20.0, "linear").mark(1.6, (20.3, 0, 4.5), 2.0, "out")
    a.mark(YANK, (20.3, 0, -4.5), 178.0).mark(YANK + 0.27, (18.6, 0, -4.1), 172.0, "out")
    b.mark(YANK, (20.3, 0, 4.5), 2.0).mark(YANK + 0.27, (18.6, 0, 4.1), 8.0, "out")
    a.mark(SLAM, (16.4, 0, -3.3), 150.0, "in").mark(3.75, (17.35, 0, -0.55), 98.0)
    b.mark(SLAM, (15.2, 0, 3.5), 14.0, "in").mark(3.75, (15.3, 0, 3.3), 16.0)
    if guilty:
        a.mark(SPLIT, (17.35, 0, -0.55), 98.0).mark(SPLIT + 0.55, (17.1, 0, -3.1), 140.0).mark(8.4, (17.1, 0, -3.1), 140.0)
        a.mark(8.8, (16.8, 0, -3.9), 30.0).mark(length, (15.6, 0, -6.9), 10.0, "linear")
        b.mark(SPLIT, (15.3, 0, 3.3), 16.0).mark(SPLIT + 0.55, (16.6, 0, 3.2), 14.0).mark(8.4, (16.6, 0, 3.2), 14.0)
        b.mark(length, (16.2, 0, 0.6), 8.0, "smooth")
    else:
        a.mark(7.75, (17.35, 0, -0.55), 98.0).mark(8.4, (17.6, 0, -4.0), 118.0).mark(length, (17.6, 0, -4.0), 118.0)
        b.mark(7.4, (15.3, 0, 3.3), 16.0).mark(8.1, (16.6, 0, 5.0), 34.0).mark(length, (16.6, 0, 5.0), 34.0)

    # the hands, on where the suspect really is
    r_arm = lambda t: world(him, t, "Right Arm", (0.35, 0.35, 0.0))  # noqa: E731
    l_arm = lambda t: world(him, t, "Left Arm", (-0.35, 0.35, 0.0))  # noqa: E731
    r_low = lambda t: world(him, t, "Right Arm", (0.4, -0.25, 0.15))  # noqa: E731
    l_low = lambda t: world(him, t, "Left Arm", (-0.4, -0.25, 0.15))  # noqa: E731
    back = lambda t: world(him, t, "Torso", (-0.45, 0.8, 0.62))  # noqa: E731
    r_wrist = lambda t: world(him, t, "Right Arm", (0.0, -0.75, 0.75))  # noqa: E731
    l_wrist = lambda t: world(him, t, "Left Arm", (0.0, -0.75, 0.75))  # noqa: E731
    grip(a, 1, GRAB, SLAM, r_low)
    grip(a, -1, GRAB + 0.06, SLAM, r_arm)
    grip(b, -1, GRAB + 0.1, SLAM, l_low)
    grip(b, 1, GRAB + 0.16, SLAM, l_arm)
    work_end = SPLIT - 0.05 if guilty else 7.6
    grip(a, -1, 3.75, work_end, l_wrist)
    grip(a, 1, 3.75, work_end, r_wrist)
    # (the hand nearer the table holds them down, high on the back; the other hangs clear of the one at the wrists)
    grip(b, -1, SLAM + 0.05, (SPLIT - 0.05 if guilty else 7.35), back)
    b.motion.key(3.5, "smooth", rShoulder=J((16, 0, 10)))
    b.motion.key(SPLIT - 0.05 if guilty else 6.1, "smooth", rShoulder=J((12, 0, 9)))
    if guilty:
        grip(a, 1, SPLIT + 0.45, 8.4, r_low)
        grip(a, -1, SPLIT + 0.45, 8.4, r_arm)
        grip(b, 1, SPLIT + 0.2, length, l_arm)
        grip(b, -1, SPLIT + 0.2, length, l_low)
        a.motion.key(8.8, **ARMS_REST)
        a.motion.key(length, **ARMS_REST)
    else:
        ear = lambda t: world(b, t, "Head", (0.72, -0.1, -0.1))  # noqa: E731
        grip(b, 1, 6.35, 6.85, ear, slide=0.7)
    for m in (him.motion, a.motion, b.motion):
        if m is not him.motion:
            soft(m, head=3.4, arms=6.0, head_damp=0.62, arm_damp=0.85)
        m.build()

    for i, k in enumerate(WITNESS):
        x, z, yaw = seat(k)
        m = witness(kind, i, k, length)
        m.build()
        shot.actor(f"everyone:{i + 1}", m).mark(0.0, (x, 0, z), yaw)
    footwork.apply(shot)

    # the cuffs: in the hand of the one behind, then on (off again for an innocent)
    a.hold("Handcuffs", "Right Arm", (0.0, -1.25, -0.2), (0, 0, 90), t0=3.75, t1=CLICK1, scale=1.0)
    him.hold("Handcuffs", "Torso", (0.0, -1.0, 1.02), (18, 0, 0), t0=CLICK1, t1=length if guilty else 7.55, scale=CUFF_SCALE)
    if not guilty:
        a.hold("Handcuffs", "Right Arm", (0.0, -1.25, -0.2), (0, 0, 90), t0=7.55, scale=1.0)

    # ---- the cameras ----
    # A: low over the table, creeping in on the chair; the dark behind it either side
    framing.dolly(shot, 0.0, 2.3, (7.6, 4.35, 0.9), (9.4, 4.25, 0.5), (19.6, 3.95, 0.0), (19.8, 3.95, 0.0), fov0=40, fov1=36,
                  shake=0.5, seed=1, cut=False)
    # B: from over the table, low, to one side: they come up out of the chair and down on the wood towards the lens
    framing.dolly(shot, 2.3, 3.7, (6.2, 5.0, -4.6), (7.0, 4.6, -4.2), (17.6, 4.0, 0.2), (14.4, 3.5, 0.2), fov0=46, fov1=40,
                  shake=1.4, seed=2)
    # C: on the wood, square to the face
    framing.dolly(shot, 3.7, 4.85, (9.3, 3.95, 6.3), (9.7, 3.9, 5.8), (13.0, 3.8, 0.4), (13.1, 3.75, 0.4), fov0=34, fov1=30,
                  shake=0.5, seed=3)
    # D: from above, over their own back, on the wrists: the hands come to them from beyond
    framing.dolly(shot, 4.85, SPLIT, (10.9, 8.3, 0.9), (11.3, 7.9, 0.5), (15.0, 3.3, 0.0), (15.0, 3.3, 0.0), fov0=34, fov1=29,
                  shake=0.5, seed=4)
    if guilty:
        framing.dolly(shot, SPLIT, length, (6.6, 4.0, 1.4), (8.2, 4.2, 0.9), (15.6, 4.2, 0.0), (15.6, 4.35, -0.5), fov0=36, fov1=31,
                      shake=0.5, seed=5)
        shot.event(length - 0.32, "fx", name="black")
    else:
        framing.dolly(shot, SPLIT, 7.62, (10.9, 6.7, -4.6), (11.2, 6.5, -4.2), (15.4, 4.5, 1.9), (15.4, 4.5, 1.7), fov0=44, fov1=40,
                      shake=0.5, seed=5)
        framing.dolly(shot, 7.62, 9.8, (7.8, 3.95, 3.4), (7.3, 4.15, 0.6), (13.6, 3.8, 0.2), (15.2, 4.3, 0.0), fov0=38, fov1=36,
                      shake=0.5, seed=6)
        framing.dolly(shot, 9.8, length, (0.0, 6.6, -9.0), (0.0, 6.9, -12.0), (0.0, 10.0, -29.0), (0.0, 10.0, -29.0), fov0=44, fov1=42,
                      shake=0.3, seed=7)
        shot.event(10.3, "fx", name="black")
        shot.event(10.3, "sfx", slot="gameWrong")

    # ---- light: one hard white from above the table onto the place, a cold edge from behind, the red of the case wall low
    # (2026-12-22, set by eye in the game: at a third of this the suits were pure black and nobody could see whose arm was whose;
    # the painted suit of the same day is grey, not black, so everything came down again by two thirds)
    shot.grade = (0.15, 0.0, 0.0, (240, 240, 250))
    shot.light("spot", (8.5, 13.5, 1.5), (15.8, 3.4, 0.0), color=(255, 236, 206), brightness=0.85, range=30, angle=66)
    shot.light("spot", (25.0, 11.0, -7.0), (16.5, 4.0, 0.0), color=(150, 190, 255), brightness=1.3, range=28, angle=80, shadows=False)
    shot.light("spot", (25.0, 11.0, 7.0), (16.5, 4.0, 0.0), color=(170, 200, 255), brightness=0.8, range=28, angle=80, shadows=False)
    shot.light("point", (27.0, 5.0, 0.0), color=(255, 64, 48), brightness=0.8, range=16, shadows=False)

    # ---- the beats ----
    shot.event(GRAB, "sfx", slot="gameThrow")
    shot.event(GRAB, "fx", name="pulse", punch=0.02, dur=0.4)
    shot.event(SLAM, "sfx", slot="gameWrong")
    shot.event(SLAM, "fx", name="shake", strength=0.45, dur=0.35)
    shot.event(CLICK1, "sfx", slot="handcuffs")
    shot.event(CLICK2, "sfx", slot="handcuffs")
    shot.event(CLICK1, "fx", name="pulse", punch=0.02, dur=0.3)
    shot.event(CLICK2, "fx", name="pulse", punch=0.03, dur=0.4)
    if not guilty:
        shot.event(6.2, "sfx", slot="gameCheckpoint")
        shot.event(7.55, "sfx", slot="handcuffs")
    shot.event(8.0 if guilty else 7.9, "card", key="result", dur=1.3)
    return shot


guilty_shot = make("Guilty")
innocent_shot = make("Innocent")

if os.environ.get("DG_LAB"):
    him_ = guilty_shot.actors[0]
    for t_ in (3.4, 4.6, 5.0, 7.0, 8.3):
        print("[lab] t=%.1f" % t_, *(f"{n_} {np.round(world(him_, t_, p_, l_), 2)}" for n_, p_, l_ in (
            ("head", "Head", (0, 0, 0)), ("neck", "Torso", (0, 1, 0)), ("chest", "Torso", (0, 1, -0.5)),
            ("rw", "Right Arm", (0, -0.85, 0)), ("lw", "Left Arm", (0, -0.85, 0)), ("tors", "Torso", (0, 0, 0)))))
