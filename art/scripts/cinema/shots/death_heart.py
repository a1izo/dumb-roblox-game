"""The heart attack (everyone, right after the book: Presenters/Death): one short scene of its own instead of the same red
cuts all three plain deaths shared. Plan 04 (docs/handoff/plans-2026-11-30), the owner's answer of 2026-12-22: "Redo".
Reference: art/refs/cinema/DeathHeart.toml.

What it is about: nobody comes for them. Someone alone at a desk at night, a cup halfway to the mouth, and the heart stops.
The one strike is the seizure; before it is a room at night, after it nothing moves but a pen.

A 0.0-1.5   Across the desk, close: the cup comes up, and stops short of the lips. They look at nothing.
B 1.5-2.75  Side on: the seizure. The cup drops, the hand claws the chest, they are thrown back in the chair and fold.
C 2.75-3.95 At the height of the wood: the head comes down on it, face to the lens. A pen rolls past.
D 3.95-5.6  High and wide: a small lit desk in a dark room. The pen lands. Name and cause.

The office (maps/venues/sets/office.py): its origin is the chair, facing the board (-z); the window with the blinds is on
the west wall, on their left."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, soft
from cinema.shot import Shot, euler_rotation
from emotes.kit import CHEST, reach
from maps.venues.sets.plan import OFFICE
from motion import Motion

LENGTH = 5.6
STOP, HIT, FOLD, DOWN = 1.0, 1.56, 2.35, 2.98
HIP = 2.0  # how high the hips sit
TOP = 2.75  # the desk's top
DESK_Z = -3.0
PEN_R = 0.06
OX, OZ = OFFICE

CLUTCH = reach(1, CHEST, direction=(-0.55, 0.15, -0.8))  # the right hand clawed into the chest
OVER = reach(-1, (0.1, 0.25, -0.85), direction=(0.6, 0.2, -0.75))  # the left over it
SIP = reach(1, (0.22, 0.98, -1.12), direction=(-0.35, 0.42, -0.84))  # the fist under the cup, a hand short of the mouth
HELD = J((46, 0, -10), (-0.08, 0.05, -0.15))  # the cup over the desk
REST_L = J((58, 0, 12), (0.1, 0.05, -0.2))  # the left forearm along the desk's edge


def w(x, y, z):
    return (OX + x, y, OZ + z)


def victim():
    m = Motion("DeathHeart_victim", LENGTH, note="The heart attack: alone at the desk.")

    def key(t, ease, lean, turn=0.0, roll=0.0, neck=(0, 0, 0), back=0.0, legs=50.0, **arms):
        # (the hips stay on the chair whatever the back does, the thighs slope down under the desk)
        root = (lean, turn, roll)
        hip = (posekit.fk(dict(root=root))["Torso"] @ np.array([0.0, -1.0, 0.0, 1.0]))[:3]
        rest = (posekit.fk({})["Torso"] @ np.array([0.0, -1.0, 0.0, 1.0]))[:3]
        off = rest - hip + np.array([0.0, HIP - 2.0, back])
        m.key(t, ease, offset=tuple(float(v) for v in off), root=root, neck=neck, rHip=J((legs - lean, -turn, 5)),
              lHip=J((legs - lean, -turn, -5)), **arms)

    # reading, the cup coming up without a look; it stops
    key(0.0, "smooth", -13, neck=(-20, 6, 0), rShoulder=HELD, lShoulder=REST_L)
    key(0.25, "smooth", -12, neck=(-19, 6, 0), rShoulder=HELD, lShoulder=REST_L)
    key(STOP - 0.12, "sine", -5, neck=(-2, 2, 0), rShoulder=SIP, lShoulder=REST_L)
    key(STOP, "out", -4, neck=(1, 0, 0), rShoulder=SIP, lShoulder=REST_L)
    key(HIT - 0.08, "smooth", -4, neck=(3, 0, 0), rShoulder=SIP, lShoulder=REST_L)
    # the seizure: the chest caves for two frames, then the whole back goes into the chair
    key(HIT + 0.05, "snap", -20, 4, 4, neck=(-14, 0, 4), rShoulder=J((70, 0, 26), (0, 0.1, -0.1)), lShoulder=J((66, 0, -8)))
    key(HIT + 0.21, "out", 10, -6, -7, neck=(24, -10, -8), back=0.1, rShoulder=CLUTCH, lShoulder=J((40, 0, -46)))
    key(HIT + 0.42, "smooth", 7, -4, -5, neck=(20, -14, -6), back=0.1, rShoulder=CLUTCH, lShoulder=J((62, 0, -20)))
    # the second one: both hands, the shoulders round it
    key(FOLD - 0.2, "smooth", 4, -2, -3, neck=(14, -8, -4), back=0.06, rShoulder=CLUTCH, lShoulder=OVER)
    key(FOLD, "out", -24, 5, 5, neck=(-18, 4, 8), rShoulder=CLUTCH, lShoulder=OVER)
    key(FOLD + 0.2, "smooth", -20, 3, 4, neck=(-6, 6, 6), rShoulder=CLUTCH, lShoulder=OVER)
    # and it lets go of them: over, faster and faster, onto the wood; one bounce
    key(DOWN, "in", -56, 0, 0, neck=(-4, 40, 0), rShoulder=J((130, 0, 12)), lShoulder=J((52, 0, -16)))
    key(DOWN + 0.12, "out", -52, 1, 2, neck=(-2, 56, 4), rShoulder=J((146, 0, 10)), lShoulder=J((26, 0, -10)))
    key(DOWN + 0.3, "in", -56, 0, 0, neck=(-6, 66, 6), rShoulder=J((146, 0, 10)), lShoulder=J((46, 0, -5)))
    key(DOWN + 0.7, "sine", -56, 0, 0, neck=(-7, 68, 6), rShoulder=J((146, 0, 10)), lShoulder=J((36, 0, -5)))
    key(LENGTH, "sine", -56, 0, 0, neck=(-7, 68, 6), rShoulder=J((146, 0, 10)), lShoulder=J((40, 0, -5)))
    soft(m, head=3.6, arms=4.2, head_damp=0.62, arm_damp=0.6)
    alive(m, 0.5, seed=5, t0=0.0, t1=HIT - 0.3)
    return m


def cup_paths(shot, me, m):
    """The cup: in the fist until the seizure, then dropped, over on its side, and along the desk to the left edge."""
    cup = shot.prop("Teacup", show=(0.0, LENGTH))

    def in_hand(t):
        pose, off = m.sample(t)
        joints = {j: J(v[:3], v[3:]) for j, v in pose.items()}
        fist = (posekit.fk(joints, off)["Right Arm"] @ np.array([0.0, -1.0, -0.42, 1.0]))[:3]
        return fist + np.array([0.0, -0.05, 0.0])

    t = 0.0
    while t < HIT:
        cup.at(round(t, 4), w(*in_hand(t)), (0, 0, 0), "linear")
        t += 1 / 30
    x, y, z = in_hand(HIT)
    # it lands on its side and stays there, on the saucer's rim and its own, rocking less and less
    land_t, land = HIT + 0.24, np.array([0.6, TOP + 0.332, -2.75])

    def lying(tilt, heading, rock):
        return posekit.euler(posekit.ry(heading) @ euler_rotation(0, 0, tilt) @ posekit.ry(rock))

    for i in range(1, 7):
        u = i / 6
        at = np.array([x, y, z]) * (1 - u) + land * u
        at[1] = y + (land[1] - y) * u * u
        cup.at(HIT + 0.24 * u, w(*at), lying(119 * u, 20 * u, 0), "linear")
    n = 24
    for i in range(1, n + 1):
        dt = 1.2 * i / n
        hop = max(0.0, 0.16 * math.sin(math.pi * dt / 0.16)) if dt < 0.16 else 0.0
        swing = 70 * math.exp(-3.4 * dt) * math.sin(9.0 * dt)
        cup.at(round(land_t + dt, 4), w(land[0], land[1] + hop, land[2] - min(0.25, dt)), lying(119, 20 + 0.4 * swing, swing), "linear")


def pen_path(shot):
    """The pen by the papers: the blow of the head sets it rolling, past the lens and over the left edge."""
    pen = shot.prop("Pen", show=(0.0, LENGTH))
    r = PEN_R
    x0, z0 = -0.95, -2.5

    def rot(spin, dip=0.0):
        return posekit.euler(euler_rotation(0, 0, spin) @ euler_rotation(90 + dip, 0, 0))

    pen.at(0.0, w(x0, TOP + r, z0), rot(0)).at(DOWN, w(x0, TOP + r, z0), rot(0))
    for i in range(1, 28):
        dt = 0.9 * i / 27
        px = x0 - 1.57 * (1 - (1 - dt / 0.9) ** 1.6)
        hop = 0.1 * math.sin(math.pi * dt / 0.14) if dt < 0.14 else 0.0
        pen.at(round(DOWN + dt, 4), w(px, TOP + r + hop, z0 + 0.1 * dt), rot(math.degrees((x0 - px) / r)), "linear")
    for i in range(1, 7):
        dt = 0.39 * i / 6
        pen.at(round(DOWN + 0.9 + dt, 4), w(-2.52 - 0.5 * dt, max(r, TOP + r - 17.5 * dt * dt), z0 + 0.09), rot(1500 - 20 * i, 10 * i), "linear")
    return DOWN + 0.9 + 0.39


def make():
    shot = Shot("DeathHeart", "Sets", LENGTH, note="A death by the Manual: the heart attack, alone at a desk.")
    shot.room = (OX - 8.5, OZ - 8.4, OX + 8.5, OZ + 8.0, 12.0)
    shot.allow = {"victim": ["Chair", "Table"]}
    m = victim()
    m.build()
    me = shot.actor("victim", m)
    me.mark(0.0, w(0, 0, 0), 0.0)
    shot.prop("Chair").at(0.0, w(0, 0, 0.2), (0, 0, 0))
    shot.prop("Table").at(0.0, w(0, 0, DESK_Z), (0, 0, 0))
    shot.prop("BankerLamp").at(0.0, w(-1.75, TOP, -3.75), (0, 160, 0))
    shot.prop("CaseFolder").at(0.0, w(0.35, TOP, -2.2), (0, 8, 0))
    shot.prop("DeskPhone").at(0.0, w(1.75, TOP, -3.7), (0, -20, 0))
    cup_paths(shot, me, m)
    dropped = pen_path(shot)

    framing.dolly(shot, 0.0, 1.5, w(3.4, 4.5, -6.9), w(2.7, 4.5, -5.9), w(0.0, 4.25, -0.6), w(0.0, 4.45, -0.4), fov0=33, fov1=30,
                  shake=0.4, seed=1, cut=False)
    framing.dolly(shot, 1.5, 2.75, w(-4.9, 3.9, -4.9), w(-4.6, 3.7, -4.8), w(0.0, 4.0, -0.5), w(0.0, 3.7, -0.9), fov0=40, fov1=37,
                  shake=1.6, seed=2)
    framing.dolly(shot, 2.75, 3.95, w(-4.6, 3.35, -3.1), w(-4.3, 3.3, -2.9), w(-0.1, 3.4, -1.9), w(-0.1, 3.3, -1.9), fov0=36, fov1=32,
                  shake=0.4, seed=3)
    framing.dolly(shot, 3.95, LENGTH, w(-7.1, 8.0, -3.6), w(-7.4, 8.8, -3.9), w(0.3, 2.5, -1.7), w(0.7, 2.6, -1.4), fov0=44, fov1=47,
                  shake=0.3, seed=4)

    shot.grade = (0.12, -0.15, -0.03, (232, 236, 250))  # (by eye in the game, 2026-12-22: the walls were as bright as the face)
    # the lamp on the desk (warm), the street through the blinds (cold, the face's key), a rim off the back wall
    shot.light("point", w(-1.2, 4.3, -3.2), color=(255, 205, 140), brightness=2.6, range=12)
    shot.light("spot", w(-7.4, 7.6, -4.2), w(0, 3.6, -1.0), color=(176, 200, 255), brightness=3.2, range=13, angle=40)
    shot.light("spot", w(4.2, 8.0, 3.6), w(0, 4.2, 0), color=(150, 185, 255), brightness=6.0, range=14, angle=60, shadows=False)

    for t in (0.1, 1.1):
        shot.event(t, "sfx", slot="clockTick")
    for t in (0.6, STOP, 1.32, HIT, 1.82, FOLD - 0.1):
        shot.event(t, "sfx", slot="heartbeat")
    shot.event(HIT, "fx", name="pulse", punch=0.05, dur=0.5)
    shot.event(FOLD, "fx", name="pulse", punch=0.04, dur=0.5)
    shot.event(HIT + 0.24, "sfx", slot="gameWrong")
    shot.event(DOWN, "sfx", slot="gameThrow")
    shot.event(DOWN, "fx", name="shake", strength=0.25, dur=0.25)
    shot.event(DOWN + 0.05, "fx", name="drain", strength=0.7, dur=3.0)
    shot.event(4.25, "card", key="death", dur=LENGTH - 4.25)
    shot.event(dropped, "sfx", slot="clockTick")
    return shot


shot = make()
