"""The Oculus deal (only the Muerto who takes it: Presenters/EyesDeal). Plans 08 and 11 (docs/handoff/plans-2026-11-30), the
owner's answer of 2026-12-22: "Redo". Reference: art/refs/cinema/EyesDeal.toml (Chainsaw Man, episode 11: the contract with
the Future Devil).

What it is about: a price nobody flinches at. Something huge waits in a bare stone hall, and the small one walks up and puts
their face in it. The one strike is the eye; before it hardly anything moves, and it never moves fast.

A 0.0-1.7   Dead centre, the doorway behind them: a small figure alone, the head down. It comes up: something is there.
B 1.7-2.9   What they see: black. Two red eyes open in it, high up.
C 2.9-4.8   Side on, the whole height of it: the lamp finds both. It bends its head to look at them. They do not step back.
D 4.8-6.8   Beside them: one step, the hands up on it, and the face goes in. Black.
E 7.0-8.6   The face, close: bowed, then up at the lens, and the right eye burns.
F 8.6-10.4  The first picture again, nobody else in it. One eye is red. What it costs.

The shrine (maps/venues/sets/shrine.py): its origin is the middle of the hall, the altar north (-z), the doorway south (+z).
The Deathsinger is eight stiff pieces (docs/agent-memory/ryuk-is-eight-rigid-parts.md): it only stands, leans and bends its
head, so the acting is all the player's."""

import numpy as np

from animlib import J
from cinema import framing
from cinema.acting import alive, soft
from cinema.shot import Shot, euler_rotation
from emotes.kit import reach
from maps.venues.sets.plan import SHRINE
from motion import Motion

LENGTH = 10.4
SEES, WIDE, NEAR, IN, OUT, FACE, BURN, LAST = 1.7, 2.9, 4.8, 6.35, 6.8, 7.0, 7.7, 8.6
OX, OZ = SHRINE
STAND, TOUCH = 3.4, 0.55  # where they stand, and where they stand with their face in it (z)
SINGER_Z = -2.2
SCALE = 1.1
HIP_L = np.array([0.0, 3.9, 0.12]) * SCALE  # (its hips in its own frame: it leans about them, never about its toes)

HANDS_R = reach(1, (0.75, 1.1, -1.75), direction=(0.05, 0.35, -0.93))  # the palms on its sides
HANDS_L = reach(-1, (-0.75, 0.95, -1.75), direction=(-0.05, 0.3, -0.95))


def w(x, y, z):
    return (OX + x, y, OZ + z)


def muerto():
    m = Motion("EyesDeal_self", LENGTH, note="The Oculus deal: the face goes in, one eye comes back red.")
    down_r, down_l = J((4, 0, 5)), J((3, 0, -5))

    def key(t, ease, lean=0.0, turn=0.0, roll=0.0, neck=(0, 0, 0), r=down_r, le=down_l, legs=(0, 0), drop=0.0):
        m.key(t, ease, offset=(0, -drop, 0), root=(lean, turn, roll), neck=neck, rShoulder=r, lShoulder=le,
              rHip=J((legs[0] - lean, -turn, 2)), lHip=J((legs[1] - lean, -turn, -2)))

    # alone: the head hanging; it comes up slowly, past the lens, to something much taller
    key(0.0, "smooth", -3, neck=(-20, 0, 2))
    key(0.7, "smooth", -3, neck=(-19, 0, 2))
    key(1.4, "sine", 1, neck=(17, 0, 0))
    key(SEES, "smooth", 1, neck=(19, 0, 0))
    # held, looking up at it; one breath
    key(3.9, "smooth", 2, neck=(24, 0, 0))
    key(NEAR, "smooth", 1, neck=(23, 0, 0))
    # one step in, the hands come up and take hold, and the face goes in without a stop
    key(NEAR + 0.35, "sine", -5, 2, 0, neck=(16, 0, 0), legs=(24, -16), drop=0.06)
    key(NEAR + 0.75, "smooth", -6, 0, 0, neck=(8, 0, 0), r=HANDS_R, le=HANDS_L, legs=(4, -4))
    key(NEAR + 1.05, "smooth", -7, 0, 0, neck=(4, 0, 0), r=HANDS_R, le=HANDS_L)
    key(IN, "in", -24, 0, 0, neck=(-16, 0, 0), r=HANDS_R, le=HANDS_L, legs=(2, -6))
    key(OUT, "out", -28, 0, 0, neck=(-22, 0, 0), r=HANDS_R, le=HANDS_L, legs=(2, -6))
    # alone again: bowed; up, and it burns; still
    key(FACE - 0.05, "step", -9, 0, 3, neck=(-30, 0, 5))
    key(FACE + 0.25, "smooth", -9, 0, 3, neck=(-30, 0, 5))
    key(BURN - 0.02, "sine", -3, 0, 1, neck=(0, 0, 3))
    key(BURN + 0.1, "snap", -1, 0, -1, neck=(6, 0, -5))
    key(BURN + 0.5, "smooth", -2, 0, 0, neck=(1, 0, -3))
    key(LENGTH, "sine", -2, 0, 0, neck=(-1, 0, -2))
    soft(m, head=2.6, arms=3.2, head_damp=0.8, arm_damp=0.75)
    alive(m, 0.45, seed=9, t0=0.0, t1=LENGTH)
    return m


def singer(shot):
    s = shot.prop("Specter", scale=SCALE, show=(SEES + 0.25, OUT + 0.1))

    def at(t, lean=0.0, turn=0.0, roll=0.0, z=0.0, rise=0.0, ease="sine"):
        rest, spin = euler_rotation(0, 180, 0), euler_rotation(lean, 180 + turn, roll)
        pos = np.array([0.0, 0.05 + rise, SINGER_Z + z]) + rest @ HIP_L - spin @ HIP_L
        s.at(t, w(*(round(float(v), 3) for v in pos)), (lean, 180 + turn, roll), ease)

    at(0.0)
    at(WIDE)
    at(WIDE + 0.5, 0.0)
    at(WIDE + 1.4, 7.0, 0.0, 0.0, 0.15)
    at(NEAR, 7.5, 0.0, 0.0, 0.15)
    at(IN, 5.0, 0.0, 0.0, 0.1)
    at(OUT + 0.1, 7.0, 0.0, 0.0, 0.1)
    s.look(0.0, -6, 0, 0)
    s.look(WIDE + 0.35, -6, 0, 0)
    s.look(WIDE + 1.2, 14, 0, 5)
    s.look(IN, 15, 0, 7)
    s.look(OUT + 0.1, 15, 0, 9)


def make():
    shot = Shot("EyesDeal", "Sets", LENGTH, note="The Oculus deal: the face goes in, one eye comes back red.")
    shot.room = (OX - 10.4, OZ - 15.4, OX + 10.4, OZ + 13.4, 19.4)
    shot.allow = {"self": ["Specter"]}
    m = muerto()
    m.build()
    me = shot.actor("self", m)
    me.mark(0.0, w(0, 0, STAND), 0.0, "linear").mark(NEAR, w(0, 0, STAND), 0.0, "smooth").mark(NEAR + 0.75, w(0, 0, TOUCH), 0.0, "linear")
    me.mark(FACE - 0.001, w(0, 0, TOUCH), 0.0, "linear").mark(FACE, w(0, 0, STAND), 0.0, "linear").mark(LENGTH, w(0, 0, STAND), 0.0)
    singer(shot)

    framing.dolly(shot, 0.0, SEES, w(0, 3.6, -7.4), w(0, 3.7, -5.4), w(0, 3.5, STAND), w(0, 3.7, STAND), fov0=36, fov1=34, shake=0.2, seed=1,
                  cut=False)
    framing.dolly(shot, SEES, WIDE, w(0, 4.6, STAND - 1.4), w(0, 4.6, STAND - 1.9), w(0, 7.9, SINGER_Z), w(0, 8.0, SINGER_Z), fov0=50, fov1=46,
                  shake=0.3, seed=2)
    framing.dolly(shot, WIDE, NEAR, w(10.0, 3.0, 1.9), w(9.5, 3.1, 1.9), w(0, 4.7, 1.3), w(0, 4.8, 1.2), fov0=58, fov1=56, shake=0.2, seed=3)
    framing.dolly(shot, NEAR, FACE, w(5.4, 4.7, 4.6), w(4.3, 4.6, 3.4), w(0, 5.9, -0.2), w(0, 5.7, -0.9), fov0=50, fov1=50, shake=0.4, seed=4)
    framing.dolly(shot, FACE, LAST, w(0.7, 4.3, STAND - 3.9), w(0.35, 4.4, STAND - 3.2), w(0.05, 4.35, STAND), w(0.05, 4.5, STAND), fov0=34, fov1=30,
                  shake=0.4, seed=5)
    framing.dolly(shot, LAST, LENGTH, w(0, 3.7, -5.4), w(0, 3.7, -6.2), w(0, 3.7, STAND), w(0, 3.6, STAND), fov0=34, fov1=35, shake=0.2, seed=6)

    shot.grade = (0.16, -0.18, 0.0, (232, 238, 250))
    # the way in behind them: a cold shaft through the doorway along the floor, their edge
    shot.light("spot", w(0, 8.6, 13.0), w(0, 1.0, 2.0), color=(180, 206, 255), brightness=5.0, range=22, angle=52, shadows=False, show=(0.0, SEES))
    # (off while its eyes open in the dark; then its face is there)
    shot.light("spot", w(0, 8.6, 13.0), w(0, 1.0, 2.0), color=(180, 206, 255), brightness=5.0, range=22, angle=52, shadows=False, show=(SEES + 0.78, LENGTH))
    # their face, from up in the dark (a little warm: the candles)
    shot.light("spot", w(2.6, 8.4, -3.4), w(0, 4.2, STAND), color=(255, 226, 200), brightness=2.0, range=14, angle=40, shadows=False, show=(0.0, SEES))
    shot.light("spot", w(2.6, 8.4, -3.4), w(0, 4.2, STAND), color=(255, 226, 200), brightness=2.0, range=14, angle=40, shadows=False, show=(LAST, LENGTH))
    # the lamp that finds both of them
    shot.light("spot", w(1.4, 16.0, 1.6), w(0, 3.0, -0.4), color=(226, 234, 255), brightness=6.5, range=26, angle=48, show=(WIDE, OUT))
    shot.light("spot", w(7.0, 9.0, 3.4), w(0, 5.0, -1.6), color=(200, 216, 255), brightness=2.4, range=18, angle=62, shadows=False, show=(WIDE, OUT))
    # the walls behind it, red, so its black shape stands against something: the west one for the wide, the north for the side
    shot.light("spot", w(-3.4, 13.0, -2.6), w(-10.8, 7.0, -2.8), color=(255, 44, 40), brightness=5.5, range=20, angle=84, shadows=False, show=(WIDE, NEAR))
    shot.light("spot", w(-2.6, 11.0, -6.6), w(-3.4, 7.0, -15.4), color=(255, 44, 40), brightness=5.5, range=20, angle=96, shadows=False, show=(NEAR, OUT))
    # the face
    shot.light("spot", w(-3.6, 6.4, STAND - 3.0), w(0, 4.4, STAND), color=(196, 214, 255), brightness=1.3, range=10, angle=46, shadows=False, show=(FACE, LAST))

    shot.event(0.2, "sfx", slot="heartbeat")
    shot.event(1.2, "sfx", slot="heartbeat")
    shot.event(SEES + 0.25, "sfx", slot="hauntWhisper")
    shot.event(WIDE, "sfx", slot="eyesOpen")
    for t in (WIDE + 0.9, NEAR + 0.1, NEAR + 0.9, IN - 0.25):
        shot.event(t, "sfx", slot="heartbeat")
    shot.event(OUT, "fx", name="black", dur=round(FACE - OUT, 3))
    shot.event(BURN, "eye", slot="self", side="right")
    shot.event(BURN, "sfx", slot="eyesOpen")
    shot.event(BURN, "fx", name="pulse", punch=0.07, dur=0.6)
    shot.event(LAST + 0.15, "card", key="deal", dur=round(LENGTH - LAST - 0.15, 3))
    return shot


shot = make()
