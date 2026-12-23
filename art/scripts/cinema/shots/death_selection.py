"""Dead by selection (a shop death, the style reason_selection: src/client/Presentation/SceneDeaths/Selection.luau). Plan 05
(docs/handoff/plans-2026-11-30), the owner's answer of 2026-12-22: "Redo". Reference: art/refs/cinema/DeathSelection.toml (the
owner's own notes are in art/refs/deaths/selection.md: the chart on the phone, then up at the stars in contempt, the angel in the
foggy cemetery with candles at her feet).

What it is about: every line passes them by until somebody picks them, and it is the angel on the grave.

A 0.0-2.9     The cemetery. The stone angel weeps into her hands over a grave with room for two; somebody stands there, on
              their phone.
B 2.9-5.1     The chart. Every arrow goes to the ones on top; the last dot, ringed, is theirs. Nothing comes to it.
C 5.1-7.4     The face. The phone goes down, the chin comes up: the sky, then, is not good enough either.
D 7.4-11.3    From behind them, and up: stars fall, every one past them. The phone lights up. Down again: the grave is empty.
E 11.3-13.0   The phone: a match. The two faces side by side.
F 13.0-15.0   They look up. The phone's light trips, and when it is back she is behind them, her hands on their shoulders,
              and the stone goes out from under them.
G 15.25-19.0  The name is on the plate. Up: two on the grave now; the phone in the stone hand is still lit, and goes out.

The set (maps/venues/scenes/selection.py) stays as it was: this is its clear corner, behind where the old scene looked."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, body_reach
from cinema.shot import Shot
from maps.venues.scenes.plan import SELECTION
from motion import Motion

LENGTH = 19.0
B, C, D, E, F, DARK, G = 2.9, 5.1, 7.4, 11.3, 13.0, 15.0, 15.25
PING, GONE = 9.75, 9.2  # the match; the pedestal is empty (the camera is up in the stars from 8.5 to 10)
TRIP, THERE = 13.72, 13.86  # the phone's light goes; she is there
STONE = 14.25
RISE = 15.9
NAMED, OUT = 16.9, 17.9
OX, OZ = SELECTION
V = (-2.5, 3.6)  # where they stand, facing +z
M = (-2.5, 11.8)  # the middle of the grave
TOP = 3.1  # (props_angel.py: the pedestal's top; she stands 1.05 behind its middle, they stand 1.5 before her)
PHONE = 1.25
# (props_angel.py: from under her to the middle of each prop's foot, in the game's axes)
OFFSETS = {"AngelWeep": (-0.018, 0.0, -0.010), "AngelTake": (-0.022, 0.0, -0.188), "AngelWings": (0.0, 3.024, 0.987)}
ANGEL_AWAY = M[1] + 1.05
SELF = (M[0], ANGEL_AWAY - 1.5)


def w(x, y, z):
    return (OX + x, y, OZ + z)


def mine(x, y, z):
    """A point in their own frame (right, up, back) while they stand at V, to the world."""
    return w(V[0] - x, y, V[1] - z)


def legs(lean=0.0, hip=0.0, open_=5.0):
    return dict(rHip=J((-lean + 3, 0, open_), (0, 0, 0)), lHip=J((-lean - 4, 0, -open_), (0, 0, 0)))


READ = dict(root=(-5, 0, 1.5), fist=(1.05, 3.2, -1.78), way=(-0.2, 0.06, -0.97))


def victim():
    m = Motion("DeathSelection_victim", LENGTH, note="Dead by selection: the one nobody picks.")

    def key(t, how, root, neck, r=None, li=J((4, 0, -7)), fist=None, way=READ["way"], open_=5.0, lift=0.0):
        joints = dict(root=root, **legs(root[0], open_=open_))
        shift = tuple(float(v) for v in posekit.on_floor(joints, (0.0, 0.0, 0.0)))
        if fist is not None:
            r = body_reach(1, joints, shift, fist, way)
        m.key(t, how, offset=(shift[0], shift[1] + lift, shift[2]), neck=neck, rShoulder=r, lShoulder=li, **joints)

    fist = READ["fist"]
    down = J((6, 0, 9))
    key(0.0, "smooth", (-5, 0, 1.5), (-24, -7, 2), fist=fist)
    key(1.5, "smooth", (-6, 2, 0.5), (-26, -5, 3), fist=(1.05, 3.17, -1.76), li=J((6, 0, -8)))
    key(2.8, "smooth", (-4, 0, 1.5), (-23, -8, 1), fist=fist)
    key(4.4, "smooth", (-6, 0, 1.0), (-27, -6, 2), fist=(1.05, 3.23, -1.8))
    key(C, "smooth", (-6, 0, 1.0), (-26, -6, 2), fist=fist)
    # it lands: the breath goes out, the phone goes down, and then the chin comes up, further than it has to
    key(5.45, "smooth", (-6, 0, 1.0), (-25, -6, 2), fist=fist)
    key(5.75, "out", (-9, 0, 0), (-29, -4, 4), fist=(1.06, 3.1, -1.72), li=J((9, 0, -5)))
    key(6.25, "smooth", (-5, 0, -1), (-14, 4, -3), J((38, 0, 6)), J((5, 0, -8)))
    key(6.75, "out", (5, 0, -2), (22, 9, -6), J((9, 0, 10)), J((-4, 0, -12)))
    key(7.05, "smooth", (6, 0, -2), (25, 11, -7), down, J((-5, 0, -13)))
    key(D, "smooth", (6, 0, -2), (26, 10, -7), down, J((-5, 0, -13)))
    # the stars go by. No, then: a slow shake of the head, the free hand thrown out at all of it
    key(8.2, "smooth", (7, 0, -1), (28, -14, -2), down, J((-6, 0, -13)))
    key(8.75, "smooth", (7, 0, -1), (27, 16, -3), down, J((-4, 0, -14)))
    key(9.25, "out", (6, 3, 0), (22, -10, 2), down, J((42, 0, -46)))
    key(9.6, "smooth", (5, 2, 0), (18, 0, 0), down, J((36, 0, -40)))
    key(PING + 0.05, "smooth", (4, 0, 0), (12, 0, 0), J((8, 0, 9)), J((18, 0, -22)))
    key(10.1, "snap", (-3, -4, 0), (-20, -24, 4), J((20, 0, 10)), J((6, 0, -10)))
    key(10.75, "smooth", (-5, 0, 1), (-26, -8, 3), fist=(1.05, 3.0, -1.7))
    key(E, "smooth", (-6, 0, 1.0), (-26, -6, 2), fist=fist)
    key(12.4, "smooth", (-6, 0, 1.0), (-28, -6, 2), fist=(1.05, 3.23, -1.8))
    key(F, "smooth", (-6, 0, 1.0), (-26, -6, 2), fist=fist)
    # up at the grave. Nobody. And then a weight on both shoulders
    key(13.45, "out", (-1, 0, 0), (7, 16, 0), fist=(1.05, 3.12, -1.75))
    key(TRIP, "smooth", (0, 0, 0), (6, 18, 1), fist=(1.05, 3.12, -1.75))
    key(THERE + 0.03, "snap", (1, 0, 0), (2, 18, 0), fist=(1.05, 3.1, -1.74), li=J((10, 0, -5)), lift=0.0)
    key(14.05, "smooth", (1, 0, 0), (1, 18, 0), fist=(1.05, 3.1, -1.74), li=J((12, 0, -5)))
    key(STONE + 0.2, "in", (1, 0, 0), (5, 33, -3), fist=(1.05, 3.1, -1.74), li=J((14, 0, -5)))
    key(STONE + 0.26, "linear", (1, 0, 0), (5, 35, -3), fist=(1.05, 3.1, -1.74), li=J((14, 0, -5)))  # (and no further)
    key(G - 0.05, "linear", (1, 0, 0), (5, 35, -3), fist=(1.05, 3.1, -1.74), li=J((14, 0, -5)))
    # G: stone
    key(G, "linear", (0, 0, 0), (-14, -6, 2), fist=fist, li=J((3, 0, -5)))
    key(LENGTH, "linear", (0, 0, 0), (-14, -6, 2), fist=fist, li=J((3, 0, -5)))
    alive(m, 0.8, seed=2, t0=0.0, t1=STONE)
    return m


def grip(shot):
    """The phone in the hand, solved on the reading pose: standing out of the top of the fist, its glass turned halfway
    between their eyes and the lens over their shoulder."""
    joints = dict(root=READ["root"], **legs(READ["root"][0]))
    shift = tuple(float(v) for v in posekit.on_floor(joints, (0.0, 0.0, 0.0)))
    joints["rShoulder"] = body_reach(1, joints, shift, READ["fist"], READ["way"])
    joints["neck"] = (-26, -6, 2)
    parts = posekit.fk(joints, shift)
    arm, head = parts["Right Arm"], parts["Head"]
    root = np.array(READ["fist"]) + np.array([0.02, 0.86, -0.12])
    eyes = head[:3, 3] + head[:3, :3] @ np.array([0.0, 0.1, -0.6])
    n = (eyes - root) / np.linalg.norm(eyes - root) + np.array(LENS) / np.linalg.norm(LENS)
    n /= np.linalg.norm(n)
    up = np.array([0.0, 1.0, 0.0])
    up = up - n * float(up @ n)
    up /= np.linalg.norm(up)
    turn = np.column_stack([np.cross(n, up), n, up])  # (the model's +y is its glass, +z its top)
    r = arm[:3, :3].T @ turn
    # CFrame.Angles(x, y, z)
    y = math.asin(max(-1.0, min(1.0, r[0, 2])))
    x, z = math.atan2(-r[1, 2], r[2, 2]), math.atan2(-r[0, 1], r[0, 0])
    offset = arm[:3, :3].T @ (root - arm[:3, 3])
    return dict(offset=tuple(round(float(v), 4) for v in offset), rot=tuple(round(math.degrees(v), 3) for v in (x, y, z))), root, n


LENS = (1.0, 0.62, 1.0)  # (from the phone to the camera over the shoulder)


def make():
    shot = Shot("DeathSelection", "Scenes", LENGTH, note="A shop death: Dead by selection, picked at last.")
    shot.room = (OX - 60, OZ - 60, OX + 60, OZ + 60, 60)
    m = victim()
    m.build()
    me = shot.actor("victim", m)
    me.mark(0.0, w(V[0], 0, V[1]), 180.0, "linear").mark(G - 0.0005, w(V[0], 0, V[1]), 180.0, "linear")
    me.mark(G, w(SELF[0], TOP, SELF[1]), 0.0, "linear").mark(LENGTH, w(SELF[0], TOP, SELF[1]), 0.0, "linear")
    how, phone, glass = grip(shot)
    me.hold("Smartphone", "Right Arm", scale=PHONE, **how)

    grave = shot.prop("AngelGrave")
    grave.at(0.0, w(M[0], -0.9, M[1]))

    def angel(pose, where, y, yaw, show):
        s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
        for name in (pose, "AngelWings"):
            ox, oy, oz = OFFSETS[name]
            shot.prop(name, show=show).at(0.0, w(where[0] + ox * c + oz * s, y + oy, where[1] - ox * s + oz * c), (0, yaw, 0))

    angel("AngelWeep", (M[0], ANGEL_AWAY), TOP, 0.0, (0.0, GONE))
    angel("AngelTake", (V[0], V[1] - 1.5), 0.0, 180.0, (THERE, DARK + 0.1))
    angel("AngelTake", (M[0], ANGEL_AWAY), TOP, 0.0, (G - 0.1, LENGTH))

    dolly = framing.dolly
    # A: from the side and low, the one on the grave far bigger than the one before it
    dolly(shot, 0.0, B, w(7.6, 2.7, -1.8), w(6.7, 2.8, -0.9), w(-2.5, 5.2, 8.0), w(-2.5, 5.2, 7.8), fov0=60, fov1=57, shake=0.4, seed=1, cut=False)
    # B: over the shoulder, the glass filling the frame
    lens = np.array(LENS) / np.linalg.norm(LENS)
    p0, p1 = phone + lens * 2.1, phone + lens * 1.45
    low = phone + np.array([0.0, -0.14, 0.0])
    dolly(shot, B, C, mine(*p0), mine(*p1), mine(*phone), mine(*low), fov0=44, fov1=40, shake=0.35, seed=2)
    # C: up at the face, stars behind it
    dolly(shot, C, D, mine(-3.5, 3.6, -3.5), mine(-3.1, 3.3, -3.0), mine(0.1, 4.45, 0), mine(0, 4.85, 0), fov0=42, fov1=40, shake=0.5, seed=3)
    # D: behind them, the angel over their shoulder; up; and back down
    eye, eye2, eye3 = mine(3.0, 3.0, 5.8), mine(2.8, 2.6, 5.4), mine(4.3, 4.7, 3.9)
    dolly(shot, D, 8.45, eye, eye2, w(-2.7, 5.4, 11.0), w(-17.0, 52.0, 4.0), fov0=58, fov1=62, shake=0.5, seed=4)
    dolly(shot, 8.45, 9.95, eye2, eye2, w(-17.0, 52.0, 4.0), w(-16.0, 53.0, 4.0), fov0=62, fov1=62, shake=0.5, seed=4, cut=False)
    dolly(shot, 9.95, 10.65, eye2, eye3, w(-16.0, 53.0, 4.0), w(-2.9, 4.4, 10.6), fov0=62, fov1=54, shake=0.5, seed=4, cut=False)
    dolly(shot, 10.65, E, eye3, mine(4.1, 4.8, 3.4), w(-2.9, 4.4, 10.6), w(-2.9, 4.4, 10.6), fov0=54, fov1=52, shake=0.5, seed=4, cut=False)
    # E
    p0, p1 = phone + lens * 1.85, phone + lens * 1.65
    dolly(shot, E, F, mine(*p0), mine(*p1), mine(*phone), mine(*phone), fov0=42, fov1=40, shake=0.35, seed=5)
    # F: the face, and room behind it
    dolly(shot, F, G - 0.0, mine(-5.6, 4.6, -3.4), mine(-5.0, 4.7, -3.0), mine(0.5, 5.2, 0.3), mine(0.9, 5.75, 0.6), fov0=52, fov1=54, shake=0.4, seed=6)
    # G
    # (the name first; then who it is for)
    plate, both = w(M[0], 1.78, M[1] - 2.5), w(M[0], 6.1, M[1] - 0.4)
    near, far = w(M[0] - 2.6, 1.9, M[1] - 7.2), w(M[0] - 6.4, 4.0, M[1] - 9.4)
    dolly(shot, G, RISE, near, near, plate, plate, fov0=40, fov1=39, shake=0.3, seed=7)
    dolly(shot, RISE, RISE + 1.0, near, far, plate, both, fov0=39, fov1=54, shake=0.3, seed=7, cut=False)
    dolly(shot, RISE + 1.0, LENGTH, far, w(M[0] - 5.8, 4.2, M[1] - 8.6), both, both, fov0=54, fov1=52, shake=0.3, seed=7, cut=False)
    shot.subjects.append((E, F, None, True))

    shot.grade = (0.08, 0.0, 0.0, (232, 238, 255))
    moon, sky, warm = (176, 196, 236), (120, 140, 190), (255, 150, 74)
    head = framing.part(shot, "victim", 7.2, "Head")
    head = (head[0] - OX, head[1], head[2] - OZ)
    # the moon stands behind the grave, to the left: an edge on her wings and on their shoulders
    shot.light("spot", w(-13.0, 17.0, 20.0), w(-2.5, 6.0, 12.0), color=moon, brightness=4.0, range=36, angle=60, show=(0.0, LENGTH))
    shot.light("spot", w(8.0, 9.0, 3.0), w(-2.5, 6.0, 12.4), color=sky, brightness=1.3, range=24, angle=60, shadows=False, show=(0.0, E))
    shot.light("spot", w(-9.0, 10.0, 8.0), w(-2.5, 3.6, 3.6), color=moon, brightness=2.6, range=20, angle=45, show=(0.0, DARK))
    shot.light("spot", w(4.6, 6.0, 0.4), w(-2.5, 3.6, 3.6), color=sky, brightness=1.6, range=14, angle=60, shadows=False, show=(0.0, DARK))
    # the candles' light on the front of the grave
    shot.light("point", w(M[0] - 2.4, 2.4, M[1] - 3.4), color=warm, brightness=3.2, range=9, shadows=False, show=(0.0, 11.0), flicker=0.25)
    shot.light("point", w(M[0] + 2.6, 2.4, M[1] - 3.2), color=warm, brightness=3.2, range=9, shadows=False, show=(0.0, 10.9), flicker=0.25)
    # C, F: a face to read
    shot.light("spot", mine(-3.4, 6.2, -3.8), w(*head), color=moon, brightness=1.1, range=11, angle=60, shadows=False, show=(C, D))
    shot.light("spot", mine(-4.4, 7.0, -3.6), mine(0, 5.8, 1.0), color=moon, brightness=1.4, range=14, angle=80, shadows=False, show=(THERE, DARK))
    # G: the moon full on the two of them
    shot.light("spot", w(M[0] + 7.0, 12.0, M[1] - 9.0), w(M[0], 6.0, M[1]), color=moon, brightness=3.2, range=28, angle=50, show=(G, LENGTH))
    shot.light("spot", w(M[0] - 7.0, 5.0, M[1] - 7.0), w(M[0], 4.6, M[1]), color=sky, brightness=1.0, range=20, angle=60, shadows=False, show=(G, LENGTH))

    shot.event(DARK, "fx", name="black", dur=G - DARK)
    shot.event(NAMED, "card", key="death", dur=2.1)
    return shot


shot = make()
