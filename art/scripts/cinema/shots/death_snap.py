"""and I.. am.. (a shop death, the style reason_ironman: src/client/Presentation/SceneDeaths/IronMan.luau). Plan 05
(docs/handoff/plans-2026-11-30), the owner's answer of 2026-12-22: "Redo". Reference: art/refs/cinema/DeathSnap.toml (the sheet
of 2026-11-08 is art/refs/deaths/ironman.md: the glove with every stone in it, where he would have snapped his fingers).

What it is about: the warlord snaps his fingers and nothing happens, because the stones are on the other hand.

A 0.0-2.5     Over the beaten one's shoulder, up at him and his army. "I am inevitable."
B 2.5-4.3     His hand and his face. He snaps. Nothing.
C 4.3-5.7     The back of his glove: six empty holes. Coloured light runs over his face; he looks up.
D 5.7-9.3     The other hand. The stones light one after another. "And I... am..."
E 9.3-9.9     The fingers. The snap. White.
F 9.9-13.9    The army goes to ash, the furthest first; he looks for them, goes down on one knee, and goes last.
G 13.9-18.2   Ash coming down like snow. They sit against the broken wall with the burnt hand. "I... am..." The light in
              the chest goes out, and the name finishes the sentence.

The set (maps/venues/scenes/ironman.py): the broken wall behind the origin, the army's flat ground from z -12."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, body_reach
from cinema.shot import Shot
from maps.venues.scenes.plan import IRONMAN
from motion import Motion

LENGTH = 18.2
B, C, D, E, F, G = 2.5, 4.3, 5.7, 9.3, 9.9, 13.9
SNAP1, SNAP2 = 3.12, 9.62
STONES = [6.15 + 0.24 * k for k in range(6)]
KNEE, GONE = 11.95, 13.9  # he is down; the last of him
DARK, NAMED = 15.6, 15.8  # the light in the chest; the name
OX, OZ = IRONMAN
BIG = 1.42  # the warlord against a player
LORD = (0.4, -6.4)
SIT = (0.35, 1.35)
READY = dict(offset=(0.04, -0.9354, -0.0978))
DONE = dict(offset=(0.0541, -1.0118, -0.0273))
LIMP = dict(offset=(0.0779, -0.8938, -0.0401))


def w(x, y, z):
    return (OX + x, y, OZ + z)


def one_knee(pitch):
    return dict(rHip=J((-46.0 - pitch, 0, 5), (0, 0.1, 0.12)), lHip=J((6.0 - pitch, 0, -4), (0, 0.45, -0.9)))


def down(joints, x=0.0, z=0.0):
    return tuple(float(v) for v in posekit.on_floor(joints, (x, 0.0, z)))


def victim():
    m = Motion("DeathSnap_victim", LENGTH, note="and I.. am..: whoever has the stones.")

    def kn(t, how, pitch, neck, r=None, li=J((8, 0, -14)), fist=None, way=(-0.06, 0.92, -0.36), turn=0.0, roll=0.0):
        """On the right knee; `fist` where the glove is, in their own frame."""
        joints = dict(root=(pitch, turn, roll), **one_knee(pitch))
        shift = down(joints)
        if fist is not None:
            r = body_reach(1, joints, shift, fist, way)
        m.key(t, how, offset=shift, neck=neck, rShoulder=r, lShoulder=li, **joints)

    hidden = J((-26, 0, 9))
    kn(0.0, "smooth", -22, (-26, 6, 3), hidden, J((34, 0, 6)))
    kn(1.3, "smooth", -20, (-30, 2, -2), hidden, J((32, 0, 6)))
    kn(2.3, "smooth", -17, (-6, 0, 0), hidden, J((30, 0, 4)))  # ("inevitable": they look up)
    kn(SNAP1 - 0.04, "smooth", -16, (8, 0, 0), hidden, J((28, 0, 4)))
    kn(SNAP1 + 0.1, "snap", -17, (4, 0, 0), hidden, J((28, 0, 2)))
    kn(D - 0.6, "smooth", -12, (14, 0, 4), hidden, J((22, 0, -4)))
    kn(D, "smooth", -8, (10, 4, 5), fist=(1.75, 3.2, -1.2), way=(0.1, 0.5, -0.8), li=J((14, 0, -12)))
    up = (1.55, 5.35, -0.95)
    kn(D + 0.38, "out", -4, (12, 6, 4), fist=up, li=J((10, 0, -16)))
    # every stone is a blow; the body gives a little more each time and comes back up
    for k, t in enumerate(STONES):
        hit = 1 + 0.5 * k
        side = 1 if k % 2 else -1
        kn(round(t - 0.02, 3), "smooth", -4 - 0.8 * k, (12, 6, 4), fist=(up[0], up[1] - 0.02 * k, up[2]), li=J((10 + 4 * k, 0, -16 - 3 * k)))
        kn(round(t + 0.05, 3), "snap", -4 - 2.4 * hit, (4 - 2 * hit, 6 + 3 * side * hit, 4 + 3 * side), fist=(up[0] + 0.05 * hit, up[1] - 0.07 * hit, up[2] - 0.03 * hit),
           li=J((16 + 7 * k, 0, -20 - 4 * k)), roll=1.2 * side * hit)
    kn(7.72, "smooth", -14, (-8, 6, 2), fist=(1.62, 5.0, -1.1), li=J((30, 0, -26)))
    # the line: the chin up on "I", straight at him on "am"
    kn(8.1, "smooth", -8, (6, 6, 3), fist=(1.55, 5.25, -1.0), li=J((24, 0, -22)))
    kn(8.55, "out", -3, (17, 5, 4), fist=(1.5, 5.4, -0.95), li=J((14, 0, -18)))
    kn(9.1, "smooth", -3, (15, 3, 2), fist=(1.5, 5.42, -0.95), li=J((14, 0, -18)))
    kn(SNAP2 - 0.09, "smooth", -3, (15, 3, 2), fist=(1.5, 5.46, -0.92), li=J((14, 0, -18)))
    kn(SNAP2, "snap", -5, (12, 3, 2), fist=(1.52, 5.34, -1.02), li=J((14, 0, -18)))
    kn(F, "out", 4, (-10, 0, -4), fist=(1.75, 5.2, -0.7), li=J((40, 0, -34)))
    # F: nothing left in the arm. It comes down by itself
    kn(F + 0.5, "smooth", 2, (-6, 0, -4), fist=(1.8, 4.7, -1.0), way=(0.08, 0.7, -0.6), li=J((26, 0, -26)))
    kn(11.2, "smooth", -10, (4, -6, -3), J((74, 0, 16)), J((14, 0, -16)))
    kn(12.0, "in", -14, (-8, -4, -4), J((22, 0, 14)), J((10, 0, -14)))
    kn(12.25, "out", -17, (-16, -2, -6), J((6, 0, 16)), J((10, 0, -14)))
    kn(13.2, "smooth", -20, (-24, 4, -8), J((2, 0, 14)), J((12, 0, -12)))
    kn(G - 0.01, "smooth", -21, (-26, 4, -8), J((2, 0, 14)), J((12, 0, -12)))

    # G: against the wall. The breath goes out of them; the head comes up for two words, and stays where it falls
    def sat(t, how, lean, neck, r, li, legs=(80, 87), roll=0.0, turn=0.0):
        joints = dict(root=(lean, turn, roll), rHip=J((legs[0] - lean, 0, 7)), lHip=J((legs[1] - lean, 0, -9)))
        m.key(t, how, offset=down(joints), neck=neck, rShoulder=r, lShoulder=li, **joints)

    burnt = J((12, 0, 24))
    sat(G, "smooth", 20, (-26, 8, 8), burnt, J((26, 0, 4)))
    sat(14.45, "smooth", 23, (-22, 4, 6), burnt, J((24, 0, 2)))
    sat(14.8, "smooth", 21, (-2, 8, 3), burnt, J((25, 0, 3)))
    sat(15.35, "smooth", 22, (0, 10, 2), burnt, J((24, 0, 2)))
    sat(DARK, "in", 24, (-14, 6, 8), burnt, J((18, 0, -8)))
    sat(DARK + 0.35, "in", 25, (-34, 2, 14), burnt, J((4, 0, -20)), roll=2)
    sat(DARK + 0.55, "out", 25, (-31, 2, 13), J((9, 0, 26)), J((6, 0, -21)), roll=2)
    sat(LENGTH, "smooth", 25, (-32, 2, 14), J((9, 0, 26)), J((6, 0, -21)), roll=2)
    alive(m, 0.5, seed=4, t0=0.0, t1=SNAP2 - 0.1)
    return m


def warlord():
    """He has never had to hurry. Until the hand does nothing."""
    m = Motion("DeathSnap_warlord", LENGTH, note="and I.. am..: the one who thought he had them.")
    legs = dict(rHip=J((4, 0, 9)), lHip=J((-6, 0, -9)))

    def key(t, how, lean=0.0, neck=(-14, 0, 0), r=None, li=J((6, 0, -13)), fist=None, way=(-0.12, 0.93, -0.34), turn=0.0, roll=0.0, kneel=False):
        joints = dict(root=(lean, turn, roll), **(one_knee(lean) if kneel else legs))
        shift = down(joints)
        if fist is not None:
            r = body_reach(1, joints, shift, fist, way)
        m.key(t, how, offset=shift, neck=neck, rShoulder=r, lShoulder=li, **joints)

    up = (1.35, 6.45, -0.85)
    key(0.0, "smooth", 3, (-16, 0, 0), J((40, 0, 10)))
    key(0.5, "smooth", 3, (-16, 0, 0), J((58, 0, 8)))
    key(1.5, "out", 5, (-12, 0, 3), fist=up)
    key(SNAP1 - 0.12, "smooth", 5, (-10, 0, 3), fist=(1.35, 6.5, -0.85))
    key(SNAP1, "snap", 3, (-13, 0, 3), fist=(1.32, 6.38, -0.96))
    key(SNAP1 + 0.55, "smooth", 4, (-12, 0, 2), fist=(1.34, 6.42, -0.9))
    # nothing. The eyes go to the hand first, the head after
    key(3.86, "out", 3, (-10, -26, -7), fist=(1.34, 6.42, -0.9))
    key(C, "smooth", 1, (-8, -30, -8), fist=(1.0, 6.2, -1.25), way=(-0.12, 0.86, -0.5))
    key(4.75, "smooth", -1, (-12, -24, -8), fist=(0.8, 6.0, -1.5), way=(-0.12, 0.84, -0.52))
    key(5.16, "smooth", -1, (-12, -24, -8), fist=(0.8, 6.0, -1.5), way=(-0.12, 0.84, -0.52))
    key(5.4, "snap", 2, (-20, 4, 2), fist=(0.95, 5.9, -1.45), way=(-0.12, 0.84, -0.52))  # (what lights his face is behind the hand)
    key(D, "smooth", 2, (-22, 4, 2), fist=(1.05, 5.7, -1.4), way=(-0.12, 0.8, -0.55))
    key(8.9, "smooth", -3, (-22, 0, 0), J((52, 0, 14)), J((14, 0, -16)))
    key(9.35, "smooth", -12, (-16, 0, 0), J((86, 0, 4)), J((64, 0, -8)))  # (a hand out: no)
    key(SNAP2, "smooth", -15, (-12, 0, 0), J((94, 0, 2)), J((74, 0, -6)))
    key(F, "out", 6, (-4, 20, 4), J((52, 0, 34)), J((46, 0, -34)))
    key(10.3, "smooth", 3, (-10, 0, 0), J((22, 0, 16)), J((18, 0, -16)))
    key(10.6, "out", 1, (-8, 50, 0), J((16, 0, 14)), J((20, 0, -18)), turn=14)
    key(10.95, "smooth", 1, (-8, 50, 0), J((16, 0, 14)), J((18, 0, -16)), turn=14)
    key(11.2, "out", 0, (-10, -46, 0), J((20, 0, 16)), J((12, 0, -14)), turn=-12)
    key(11.55, "smooth", -3, (-26, -10, 0), J((40, 0, 4)), J((14, 0, -14)), turn=-4)
    key(KNEE, "in", -8, (-24, 0, 0), J((38, 0, -8)), J((30, 0, 4)), kneel=True)
    key(KNEE + 0.14, "out", -14, (-32, 0, 0), J((36, 0, -10)), J((34, 0, 6)), kneel=True)
    key(KNEE + 0.4, "smooth", -11, (-28, 0, 0), J((37, 0, -9)), J((32, 0, 5)), kneel=True)
    key(LENGTH, "smooth", -14, (-40, 0, 0), J((40, 0, -10)), J((34, 0, 6)), kneel=True)
    alive(m, 0.4, seed=9, t0=0.0, t1=F)
    return m


def make():
    shot = Shot("DeathSnap", "Scenes", LENGTH, note="A shop death: and I.. am.., the snap that did nothing and the one that did.")
    shot.room = (OX - 60, OZ - 60, OX + 60, OZ + 40, 60)
    m = victim()
    m.build()
    me = shot.actor("victim", m)
    me.mark(0.0, w(0, 0, 0), 0.0, "linear").mark(G - 0.0005, w(0, 0, 0), 0.0, "linear")
    me.mark(G, w(SIT[0], 0, SIT[1]), 6.0, "linear").mark(LENGTH, w(SIT[0], 0, SIT[1]), 6.0, "linear")
    # (a new thing in a hand takes the engine a fifth of a second to draw: the old one stays on that long)
    me.hold("SnapGlove", "Right Arm", t1=SNAP2 + 0.2, **READY)
    me.hold("SnapGloveDone", "Right Arm", t0=SNAP2, t1=F + 0.2, **DONE)
    me.hold("SnapGloveBurnt", "Right Arm", t0=F, **LIMP)

    g = warlord()
    g.build()
    a = shot.actor("warlord", g, extra=True, show=(0.0, GONE), scale=BIG)
    a.mark(0.0, w(LORD[0], 0, LORD[1]), 180.0, "linear").mark(LENGTH, w(LORD[0], 0, LORD[1]), 180.0, "linear")
    a.hold("WarGlove", "Right Arm", t1=SNAP1 + 0.2, **READY)
    a.hold("WarGloveDone", "Right Arm", t0=SNAP1, **DONE)

    def local(p):
        return (p[0] - OX, p[1], p[2] - OZ)

    head = local(framing.part(shot, "warlord", 2.9, "Head"))
    hand = local(framing.part(shot, "warlord", 2.9, "hand"))
    hand2 = local(framing.part(shot, "warlord", 5.0, "hand"))
    face = local(framing.part(shot, "victim", 8.6, "Head"))
    glove = local(framing.part(shot, "victim", 8.6, "hand"))
    snap = local(framing.part(shot, "victim", 9.5, "hand"))
    chest = local(framing.part(shot, "victim", 15.0, "Head"))

    def mid(p, q, u=0.5, dy=0.0):
        return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u + dy, p[2] + (q[2] - p[2]) * u)

    def off(p, dx, dy, dz):
        return w(p[0] + dx, p[1] + dy, p[2] + dz)

    framing.dolly(shot, 0.0, B, w(-7.6, 1.9, 0.6), w(-6.6, 1.7, 0.2), w(0.4, 4.1, -4.4), w(0.6, 5.2, -5.2), fov0=60, fov1=60, shake=0.6, seed=1, cut=False)
    m1 = mid(head, hand, 0.45, 0.1)
    framing.dolly(shot, B, C, off(m1, 1.3, -1.6, 7.6), off(m1, 1.0, -1.3, 6.6), off(m1, 0, 0.55, 0), off(m1, 0, 0.6, 0), fov0=42, fov1=40, shake=0.5, seed=2)
    framing.dolly(shot, C, D, off(hand2, -1.9, -0.3, 5.4), off(hand2, -1.5, -0.1, 4.6), off(hand2, 0.55, 0.2, 0), off(hand2, 0.6, 0.25, 0), fov0=42, fov1=40, shake=0.5, seed=3)
    m2 = mid(face, glove, 0.5, 0.0)
    framing.dolly(shot, D, E, off(m2, -1.2, -0.9, -3.9), off(m2, -0.6, -0.5, -3.5), off(m2, 0, -0.05, 0), off(m2, 0, 0.2, 0), fov0=60, fov1=54, shake=0.7, seed=4)
    framing.dolly(shot, E, F, off(snap, 1.55, 0.5, 2.7), off(snap, 1.4, 0.5, 2.4), off(snap, -0.3, 0.62, 0), off(snap, -0.3, 0.64, 0), fov0=42, fov1=40, shake=0.4, seed=5)
    framing.dolly(shot, F, G, w(8.8, 2.7, 1.2), w(8.0, 2.9, 0.9), w(-0.2, 4.2, -6.0), w(-0.1, 3.7, -5.6), fov0=62, fov1=58, shake=0.7, seed=6)
    framing.dolly(shot, G, LENGTH, off(chest, -3.0, 0.3, -6.6), off(chest, -2.0, 0.1, -5.4), off(chest, 0.4, -1.05, 0), off(chest, 0.25, -0.8, 0), fov0=46, fov1=46, shake=0.5, seed=7)
    shot.subjects.append((E, F, None, True))
    shot.subjects.append((C, D, None, True))

    shot.grade = (0.1, 0.02, 0.0, (255, 240, 226))
    sun, sky, ember = (255, 178, 108), (150, 172, 214), (255, 126, 64)
    # A: the low sun behind him, his face still to be read; a cold line down the beaten one's back
    shot.light("spot", w(5.5, 9.5, 1.5), w(0.4, 6.0, -6.4), color=sun, brightness=2.6, range=22, angle=60, show=(0.0, D))
    shot.light("spot", w(-6.0, 7.0, 0.5), w(0.4, 6.5, -6.4), color=sky, brightness=1.6, range=20, angle=60, show=(0.0, D))
    shot.light("spot", w(-4.5, 5.0, 2.0), w(0.0, 2.6, 0.0), color=sky, brightness=3.0, range=12, angle=60, show=(0.0, B))
    # his army: a hot edge from behind, a little cold from the front
    shot.light("spot", w(0.0, 15.0, -36.0), w(0.0, 3.0, -15.0), color=ember, brightness=6.0, range=46, angle=100, shadows=False, show=(0.0, G))
    shot.light("spot", w(0.0, 12.0, -3.0), w(0.0, 2.0, -17.0), color=sky, brightness=2.6, range=34, angle=100, shadows=False, show=(0.0, G))
    # D, E: from his side, the sun over his shoulder; the stones do the rest (IronMan.luau)
    shot.light("spot", w(-3.4, 6.8, -5.8), w(0.9, 4.6, -0.4), color=sun, brightness=2.2, range=18, angle=70, shadows=False, show=(D, F))
    shot.light("spot", w(5.0, 8.0, 0.0), w(0.4, 5.4, -6.4), color=sun, brightness=2.4, range=20, angle=50, show=(E, F))
    shot.light("spot", w(4.0, 5.0, 2.2), w(0.6, 4.2, 0.0), color=ember, brightness=1.8, range=11, angle=70, show=(D, F))
    # F
    shot.light("spot", w(6.5, 10.0, 0.0), w(0.2, 4.0, -6.0), color=sun, brightness=2.6, range=24, angle=70, show=(F, G))
    shot.light("spot", w(5.0, 6.0, 1.6), w(0.0, 2.6, 0.0), color=sky, brightness=3.0, range=14, angle=70, show=(F, G))
    # G: the sun is on them now
    shot.light("spot", w(-3.4, 5.0, -5.6), w(0.3, 1.8, 1.4), color=sun, brightness=12.0, range=18, angle=70, shadows=False, show=(G, LENGTH))
    shot.light("spot", w(-3.0, 2.6, -1.6), w(-1.0, 0.8, 1.0), color=ember, brightness=10.0, range=8, angle=80, shadows=False, show=(G, LENGTH))
    shot.light("spot", w(3.6, 5.4, -1.0), w(0.3, 2.0, 1.4), color=sky, brightness=8.0, range=12, angle=80, shadows=False, show=(G, LENGTH))

    shot.event(0.45, "line", words=[["I am", 0.0], ["inevitable.", 0.75]], dur=2.0)
    shot.event(7.35, "line", words=[["And", 0.0], ["I...", 0.42], ["am...", 1.2]], dur=2.1)
    shot.event(14.72, "line", words=[["I...", 0.0], ["am...", 0.5]], dur=1.0)
    shot.event(SNAP2, "fx", name="shake", strength=1.4, dur=0.7)
    shot.event(NAMED, "card", key="death", dur=2.2)
    return shot


shot = make()
