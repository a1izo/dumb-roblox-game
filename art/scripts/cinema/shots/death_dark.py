"""Taken by the Dark (a shop death, the style reason_dark: src/client/Presentation/SceneDeaths/Dark.luau): a scene of its own.
Plan 06 (docs/handoff/plans-2026-11-30), the owner's answer of 2026-12-22: "Fix (keep the idea)". Staging: art/refs/deaths/dark.md.
Reference: art/refs/cinema/DeathDark.toml. The nod: Lights Out (David F. Sandberg, 2013).

What it is about: it is only there when the light is off, so they hold the light on with both hands, and a long black hand
politely turns it off for them.

A 0.0-2.5    An old hall at night, from behind them. Light off, to bed. Somebody stands at the window.
B 2.5-3.7    The face in the moonlight. Light on.
C 3.7-7.7    A coat stand. Off: two of them. On: one. Off: one, and one halfway here. On: one.
D 7.7-10.0   The face; the hall behind it. Off: nobody down there. It is bent over them from behind. On: gone.
E 10.0-12.3  Both hands on the switch. Another hand lies down on them, and presses.
F 12.3-15.4  Off their feet, down the hall; the torch off the table shows what has their ankles; the torch flies.
G 15.4-17.9  It spins on the boards: nobody, nobody, nobody. A hand picks it up and turns it off.
H 17.9-19.6  The window: the coat stand; and the other one, in the hat.

The hall (maps/venues/sets/hallway.py): its origin is the floor where they stand, facing north (-z) to the window; the switch
is on the east wall by their right hand."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, body_reach
from cinema.shot import Shot
from maps.venues.sets import hallway as hall
from maps.venues.sets.plan import HALLWAY
from motion import Motion

LENGTH = 19.6
B, C, D, E, F, G, H = 2.5, 3.7, 7.7, 10.0, 12.3, 15.4, 17.95
# when the lamps are lit: between these (as Dark.luau's LIT)
LIT = ((0.0, 1.3), (3.05, 5.0), (6.05, 6.75), (7.3, 8.3), (9.3, 12.1))
OFFS = [b for _, b in LIT]
ONS = [a for a, _ in LIT[1:]]
CLAP = 10.32
LAID = 11.5
YANK, THUD, GRAB, BEAM, LETGO = 12.55, 12.95, 13.15, 13.55, 14.55
STILL = 16.55  # the torch has stopped turning
TAKEN, CLICK = 17.15, 17.85
OX, OZ = HALLWAY
AT = (1.75, 0.15)
SW = np.array(hall.SWITCH)  # its plate on the wall
PIN = SW + np.array([-0.07, 0.0, 0.0])
STAND = (-1.2, -31.2)
BESIDE = (1.2, -31.3)
HALFWAY = (0.75, -17.2)


def w(x, y, z):
    return (OX + x, y, OZ + z)


def span(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def lever(t):
    """The lever's tilt at t: up is on."""
    up = 34.0
    for a, b in LIT:
        if a <= t < b:
            return up
    return -up


def knob(t):
    a = math.radians(lever(t))
    return PIN + np.array([-0.42 * math.cos(a), 0.42 * math.sin(a), 0.0])


# the body's heading and place
def heading(t):
    if t < E:
        return 0.0
    if t < F:
        return -66.0 * ease(span(t, E, E + 0.3))
    return 0.0


def pulled(t):
    """How far down the hall they have been dragged, their hips from where they fell: two jerks, then away."""
    if t < YANK:
        return 0.0
    if t < THUD:
        return 1.5 * span(t, YANK, THUD)
    if t < BEAM:
        return 1.5 + 2.4 * span(t, THUD, BEAM) ** 0.8
    if t < 14.15:
        return 3.9 + 2.6 * (t - BEAM) / 0.6
    return 6.5 + 4.4 * (t - 14.15) + 15.0 * (t - 14.15) ** 2


def victim():
    m = Motion("DeathDark_victim", LENGTH, note="Taken by the dark: it is only there when the light is off.")

    def arm(side, joints, off, goal):
        return body_reach(side, joints, off, goal[0], goal[1]) if isinstance(goal, tuple) else goal

    def up(t, how, root=(0, 0, 0), neck=(0, 0, 0), right=None, left=None, open_=5.0, step=0.0):
        joints = dict(root=root, rHip=J((-root[0] + 2 + step, 0, open_), (0, 0, 0)), lHip=J((-root[0] - 2 - step, 0, -open_), (0, 0, 0)))
        off = tuple(float(v) for v in posekit.on_floor(joints, (0.0, 0.0, 0.0)))
        m.key(t, how, offset=off, neck=neck, **joints, rShoulder=arm(1, joints, off, right or J((4, 0, 7))), lShoulder=arm(-1, joints, off, left or J((3, 0, -6))))

    def local(p, yaw=0.0):
        a = math.radians(yaw)
        dx, dz = p[0] - AT[0], p[2] - AT[1]
        return (math.cos(a) * dx - math.sin(a) * dz, p[1], math.sin(a) * dx + math.cos(a) * dz)

    def on_switch(t, back=0.0, yaw=0.0, side=0.0):
        k = knob(t)
        p = local((k[0] - 0.14 - back, k[1] + side, k[2]), yaw)
        d = (0.86, 0.12, -0.5) if yaw == 0 else (0.0, 0.05, -1.0)
        return (p, d)

    # A: a yawn, a stretch, the light off
    yawn = ((-0.34, 4.35, -0.82), (0.5, 0.55, -0.65))
    up(0.0, "smooth", (3, 4, 0), (12, 6, 0), on_switch(0, 0.9), yawn)
    up(0.55, "smooth", (7, 6, 0), (20, 8, 3), on_switch(0, 0.7), yawn)
    up(0.95, "smooth", (2, 0, 0), (2, -14, 0), on_switch(0, 0.12), J((26, 0, -10)))
    up(1.24, "in", (0, 0, 0), (-3, -16, 0), on_switch(0.5), J((8, 0, -7)))
    up(1.34, "out", (-1, 0, 0), (-4, -12, 0), on_switch(1.4), J((6, 0, -7)))
    up(1.7, "smooth", (0, 0, 0), (0, 4, 0), on_switch(1.5, 0.25), J((5, 0, -7)))
    up(1.95, "out", (3, 0, 0), (2, 0, 0), on_switch(1.6, 0.3), J((10, 0, -12)))  # (they have seen it)
    up(B, "smooth", (3, 0, 0), (2, 0, 0), on_switch(1.6, 0.3), J((10, 0, -12)))
    # B: closer, to see; the hand finds the switch by itself
    up(2.85, "smooth", (-7, 0, 0), (-3, 0, 4), on_switch(2.6, 0.12), J((12, 0, -12)))
    up(ONS[0] - 0.05, "in", (-8, 0, 0), (-3, 0, 5), on_switch(2.6), J((12, 0, -12)))
    up(ONS[0] + 0.06, "out", (-6, 0, 0), (0, 0, 3), on_switch(3.1), J((12, 0, -12)))
    up(3.45, "smooth", (-7, 0, 0), (-4, 0, 7), on_switch(3.1, 0.1), J((9, 0, -9)))
    # C: a coat stand. Of course. The shoulders come down
    up(C + 0.2, "smooth", (-7, 0, 0), (-3, 0, 6), on_switch(3.1, 0.1), J((9, 0, -9)))
    up(4.25, "smooth", (5, 0, 0), (12, 0, 0), on_switch(3.1, 0.2), J((-4, 0, -6)))
    up(4.6, "smooth", (0, 0, 0), (-9, 3, -4), on_switch(3.1, 0.12), J((5, 0, -7)))
    up(OFFS[1] - 0.05, "in", (0, 0, 0), (-6, -8, 0), on_switch(3.1), J((5, 0, -7)))
    up(OFFS[1] + 0.06, "out", (0, 0, 0), (-5, -6, 0), on_switch(5.1), J((5, 0, -7)))
    up(5.4, "out", (4, 0, 0), (2, 0, 0), on_switch(5.1, 0.05), J((16, 0, -18)))
    up(ONS[1] - 0.05, "in", (-2, 0, 0), (-2, 0, 0), on_switch(5.1), J((18, 0, -20)))
    up(ONS[1] + 0.06, "out", (-5, 0, 0), (-1, 0, 0), on_switch(6.1), J((18, 0, -20)))
    up(OFFS[2] - 0.05, "smooth", (-8, 0, 0), (-3, 0, 3), on_switch(6.1), J((14, 0, -16)))
    up(OFFS[2] + 0.06, "out", (-6, 0, 0), (-1, 0, 2), on_switch(6.9), J((14, 0, -16)))
    up(OFFS[2] + 0.2, "out", (10, 0, 0), (6, 0, 0), on_switch(6.9), J((58, 0, -34)))  # (halfway here)
    up(ONS[2] - 0.05, "smooth", (11, 0, 0), (4, 0, 0), on_switch(6.9), J((66, 0, -34)))
    up(ONS[2] + 0.06, "out", (9, 0, 0), (3, 0, 0), on_switch(7.4), J((64, 0, -34)))
    # D: breathing; again
    up(D, "smooth", (6, 0, 0), (0, 0, 0), on_switch(7.4), J((40, 0, -26)))
    up(8.05, "smooth", (2, 0, 0), (-3, 0, 0), on_switch(7.4), J((26, 0, -18)))
    up(OFFS[3] - 0.04, "in", (4, 0, 0), (0, 0, 0), on_switch(7.4), J((30, 0, -20)))
    up(OFFS[3] + 0.07, "out", (5, 0, 0), (2, 0, 0), on_switch(8.4), J((40, 0, -28)))
    up(8.62, "smooth", (-6, 0, 0), (-3, 9, 3), on_switch(8.4), J((22, 0, -16)))  # (nobody. A look to one side, to the other)
    up(8.86, "smooth", (-6, 0, 0), (-3, -9, -2), on_switch(8.4), J((16, 0, -12)))
    up(9.08, "smooth", (2, 0, 0), (9, 0, 0), on_switch(8.4), J((3, 0, -7)))  # (a breath let go)
    up(ONS[3] - 0.04, "in", (0, 0, 0), (3, -2, 0), on_switch(8.4), J((2, 0, -6)))
    up(ONS[3] + 0.07, "out", (-1, 0, 0), (-2, 0, 0), on_switch(9.4), J((2, 0, -6)))
    up(9.7, "smooth", (0, 0, 0), (-4, 4, -5), on_switch(9.4), J((3, 0, -6)))
    up(E - 0.02, "smooth", (0, 0, 0), (-2, 20, -3), on_switch(9.4), J((6, 0, -8)))
    # E: this light stays on. One hand, the other over it; the forehead nearly on the wall
    yaw = -66.0
    both = lambda back=0.0, dy=0.0: (on_switch(10.5, back + 0.02, yaw, 0.0 + dy), on_switch(10.5, back + 0.05, yaw, -0.62 + dy))  # noqa: E731
    r, left = both(0.35)
    up(E + 0.18, "out", (4, 0, 0), (0, 0, 0), r, J((70, 0, -30)), 7)
    r, left = both()
    up(CLAP, "in", (-7, 0, 0), (-4, 0, 0), r, left, 9)
    up(CLAP + 0.14, "out", (-9, 0, 0), (-8, 0, 0), r, left, 9)
    for i, t in enumerate((10.7, 10.95, 11.2)):
        up(t, "sine", (-8 + (i % 2) * 2, 0, 0), (-5 + 5 * (i % 2), 30 + 5 * (i % 2), 3), r, left, 9)
    up(LAID, "smooth", (-7, 0, 0), (-3, 33, 0), r, left, 9)
    up(LAID + 0.12, "out", (-5, 0, 0), (2, 20, 0), r, left, 9)  # (that is not theirs)
    up(11.85, "smooth", (-5, 0, 0), (5, 44, 0), r, left, 9)
    up(LIT[4][1] - 0.03, "smooth", (-4, 0, 0), (6, 46, 0), r, left, 9)
    low = (on_switch(12.2, 0.02, yaw, 0.2), on_switch(12.2, 0.05, yaw, -0.2))
    up(LIT[4][1] + 0.06, "out", (-4, 0, 0), (6, 46, 0), *low, 9)
    up(F - 0.01, "smooth", (-3, 0, 0), (8, 40, 0), *low, 9)

    # F: on their feet still, the switch let go; then no feet at all
    def lie(t, how, root, height, neck, right, left, rleg=(4, 0, 5), lleg=(2, 0, -5)):
        m.key(t, how, offset=(0.0, height - 3.0, 0.0), neck=neck, root=root, rHip=J(rleg, (0, 0, 0)), lHip=J(lleg, (0, 0, 0)), rShoulder=right, lShoulder=left)

    up(F, "smooth", (2, 0, 0), (0, -40, 0), J((52, 0, 20)), J((30, 0, -30)), 7)
    up(YANK - 0.04, "smooth", (3, 0, 0), (-24, 0, 0), J((40, 0, 34)), J((34, 0, -34)), 5)
    lie(YANK + 0.16, "out", (36, 0, 0), 2.2, (-30, 0, 0), J((120, 0, 40)), J((130, 0, -46)), (20, 0, 4), (16, 0, -4))
    lie(THUD, "in", (88, 0, 0), 0.52, (-8, 0, 0), J((150, 0, 30)), J((160, 0, -36)), (10, 0, 4), (8, 0, -4))
    lie(THUD + 0.1, "out", (84, 0, 0), 0.62, (-22, 0, 0), J((140, 0, 46)), J((150, 0, -46)), (8, 0, 4), (12, 0, -5))
    lie(GRAB, "smooth", (82, 0, 0), 0.62, (-24, -30, 0), J((112, 0, 62)), J((140, 0, -50)), (6, 0, 5), (10, 0, -5))  # (the table goes by)
    lie(GRAB + 0.18, "smooth", (82, 0, 0), 0.62, (-28, -14, 0), J((96, 0, 24)), J((130, 0, -56)), (6, 0, 5), (10, 0, -5))
    point = J((56, 0, -16))  # the torch, at their own feet
    lie(BEAM, "out", (80, 0, 0), 0.66, (-44, 0, 0), point, J((120, 0, -64)), (6, 0, 3), (4, 0, -3))
    kick = 0
    t = BEAM + 0.14
    while t < 14.2:
        s = 1 if kick % 2 else -1
        lie(t, "sine", (80, 0, 3 * s), 0.66, (-44, 5 * s, 0), J((56 + 3 * s, 0, -16)), J((120 + 14 * s, 0, -64)), (6 + 7 * s, 0, 3), (6 - 7 * s, 0, -3))
        t += 0.13
        kick += 1
    lie(14.2, "smooth", (84, 0, 0), 0.6, (-30, 0, 0), J((70, 0, 4)), J((150, 0, -40)), (6, 0, 3), (4, 0, -3))
    lie(LETGO, "out", (88, 0, 0), 0.54, (-6, 0, 0), J((168, 0, 14)), J((170, 0, -16)), (4, 0, 3), (4, 0, -3))
    lie(G, "linear", (88, 0, 0), 0.54, (4, 0, 0), J((172, 0, 10)), J((174, 0, -12)), (3, 0, 3), (3, 0, -3))
    lie(LENGTH, "linear", (88, 0, 0), 0.54, (4, 0, 0), J((172, 0, 10)), J((174, 0, -12)), (3, 0, 3), (3, 0, -3))
    alive(m, 0.4, seed=5, t0=0.0, t1=F)
    return m


def place(t):
    """Where the body's root is on the floor at t."""
    if t < F:
        return (AT[0], AT[1])
    k = ease(span(t, F, THUD + 0.4))
    return (AT[0] - 1.55 * k, AT[1] - pulled(t))


# the hands: the props' own middles, from their fingers' root (props_dark._hand: their sizes in the build's log)
HAND = 0.8


def hand_at(point, yaw, pitch, middle, roll=0.0):
    """(place, angles) of a hand whose palm is on `point`, its fingers the way `yaw` faces, tipped down by -pitch."""
    m = posekit.ry(yaw) @ posekit.rx(pitch) @ posekit.rz(roll)
    return w(*(np.array(point) + HAND * (m @ np.array(middle)))), posekit.euler(m)


LAY_MID = (0.0, 0.53, 2.45)  # from the palm (0, 0, -0.5 in the build) to the box's middle, in the game's axes
GRIP_MID = (0.0, 0.25, 3.0)


def things(shot):
    lev = shot.prop("HallLever")
    for t in sorted({0.0, LENGTH} | {x for a in OFFS + ONS for x in (a - 0.03, a + 0.02)}):
        lev.at(t, w(*PIN), posekit.euler(posekit.rz(-lever(t)) @ posekit.ry(90)), "linear")
    shot.prop("HallCoatStand").at(0.0, w(STAND[0], 0, STAND[1]), (0, 168, 0))
    hat = shot.prop("HallHat", show=(0.0, H))
    hat.at(0.0, w(STAND[0], 6.62, STAND[1]), (4, 160, -5))
    seen = lambda name, a, b, x, z, yaw: shot.prop(name, show=(a, b), scale=1.0 if name.endswith("Bend") else 0.9).at(0.0, w(x, 0, z), (0, yaw, 0))  # noqa: E731
    seen("DarkShape", OFFS[1], ONS[1], *BESIDE, 184)
    seen("DarkShape", OFFS[2], ONS[2], *HALFWAY, 182)
    seen("DarkShapeBend", OFFS[3], ONS[3], AT[0] - 0.75, AT[1] + 3.2, -6)
    seen("DarkShape", H, LENGTH, *BESIDE, 180)
    shot.prop("HallHat", show=(H, LENGTH)).at(0.0, w(BESIDE[0] - 0.14, 7.3, BESIDE[1] + 0.22), (3, 184, 4))
    # E: the third hand. Down over the top of the picture, slowly, onto theirs
    top = lambda t: knob(t) + np.array([-0.35, 0.62, 0.05])  # noqa: E731
    lay = shot.prop("DarkHandLay", show=(10.75, F), scale=HAND)
    for t, up_, how in ((10.75, 1.0, "linear"), (LAID - 0.15, 0.16, "smooth"), (LAID, 0.0, "smooth"), (LIT[4][1] - 0.05, 0.0, "linear")):
        pos, rot = hand_at(top(11.0) + np.array([0.0, 1.5 * up_, 3.4 * up_]), 0.0, -30.0 - 10 * up_, LAY_MID)
        lay.at(t, pos, rot, how)
    for t in (LIT[4][1] + 0.06, F):
        lay.at(t, *hand_at(top(12.2), 0.0, -34.0, LAY_MID), "out")
    # F: on their ankles
    for side in (-1, 1):
        g = shot.prop("DarkHandGrip", show=(YANK + 0.05, G), scale=HAND)
        n = int((G - YANK) * 30)
        for i in range(n + 1):
            t = YANK + (G - YANK) * i / n
            leg = "Right Leg" if side > 0 else "Left Leg"
            foot = np.array(framing.part(shot, "victim", t, leg)) + np.array([0.0, -0.1, -0.85 * span(t, YANK, YANK + 0.25)])
            low = span(t, YANK, THUD)
            pos, turn = hand_at(foot - np.array([OX, 0, OZ]) + np.array([0.0, 0.66, 0.0]), 180.0 + 7 * side, -8.0 - 12 * low, GRIP_MID)
            g.at(round(t, 4), pos, turn, "linear")
    # the torch: on the table; in the hand (Actor.hold); off the boards towards the lens, spinning; still; taken
    x, z = hall.TABLE[0] - 0.3, hall.TABLE[1] + 0.15
    shot.prop("HallTorch", show=(0.0, GRAB)).at(0.0, w(x, 2.96, z), (0, 62, 0))
    torch = shot.prop("HallTorch", show=(LETGO, LENGTH))
    p0 = np.array(framing.part(shot, "victim", LETGO, "Right Arm")) - np.array([OX, 0, OZ]) + np.array([0.0, 0.3, 1.1])
    rest = np.array([-0.35, 0.3, -2.3])
    land = LETGO + 0.42
    hit = np.array([p0[0] * 0.5 - 0.2, 0.3, -5.6])
    final = 360 * 4 + 14.0  # (its glass down the hall)
    for i in range(int((TAKEN - LETGO) * 40) + 1):
        t = LETGO + i / 40
        if t < land:
            u = span(t, LETGO, land)
            p = p0 + (hit - p0) * u
            p[1] = p0[1] * (1 - u) + 0.3 * u + 3.0 * u * (1 - u)
            yaw, pitch = 200 * u, -300 * u
            pitch = -360 * u
        else:
            u = span(t, land, STILL)
            v = 1 - (1 - u) ** 2.2
            p = hit + (rest - hit) * (1 - (1 - u) ** 3)
            yaw, pitch = 200 + (final - 200) * v, 0.0
        torch.at(round(t, 4), w(*p), posekit.euler(posekit.ry(yaw) @ posekit.rx(pitch)), "linear")
    held = rest + np.array([0.1, 1.75, 0.25])
    torch.at(TAKEN + 0.12, w(*rest), (0, 14, 0), "linear")
    torch.at(TAKEN + 0.52, w(*held), (4, 40, 8), "smooth")
    torch.at(CLICK, w(*held), (-2, 96, 4), "smooth")
    torch.at(LENGTH, w(*held), (-2, 96, 4), "linear")
    grip = shot.prop("DarkHandGrip", show=(TAKEN - 0.55, H), scale=0.72)
    for t, p, how in ((TAKEN - 0.55, rest + np.array([0.5, 4.4, -1.2]), "linear"), (TAKEN, rest + np.array([0.0, 0.42, 0.1]), "smooth"),
                      (TAKEN + 0.12, rest + np.array([0.0, 0.4, 0.1]), "linear"), (TAKEN + 0.52, held + np.array([0.0, 0.4, 0.1]), "smooth"),
                      (H, held + np.array([0.0, 0.4, 0.1]), "linear")):
        grip.at(t, *hand_at(p, 160.0, -58.0, GRIP_MID), how)


def make():
    shot = Shot("DeathDark", "Sets", LENGTH, note="A shop death: taken by the dark, the hand on the light switch.")
    shot.room = (OX - 3.8, OZ - 32.6, OX + 3.8, OZ + 10.6, 9.8)
    m = victim()
    m.build()
    me = shot.actor("victim", m, show=(0.0, G))
    me.mark(0.0, w(AT[0], 0, AT[1]), 0.0, "linear").mark(E, w(AT[0], 0, AT[1]), 0.0, "linear")
    me.mark(E + 0.3, w(AT[0], 0, AT[1]), -66.0, "smooth").mark(F - 0.001, w(AT[0], 0, AT[1]), -66.0, "linear")
    for i in range(int((G - F) * 20) + 1):
        t = F + i / 20
        x, z = place(t)
        me.mark(round(t, 3), w(x, 0, z), 0.0, "linear")
    me.hold("HallTorch", "Right Arm", (0.0, -1.35, -0.1), (-90, 0, 0), t0=GRAB, t1=LETGO)
    things(shot)

    dolly = framing.dolly
    ahead = lambda z=-28.0, y=5.0: w(-0.1, y, z)  # noqa: E731
    # A: behind them, the whole hall
    shot.subjects.append((0.0, B, None, True))
    dolly(shot, 0.0, B, w(-2.3, 5.4, 9.4), w(-2.1, 5.35, 8.4), w(0.35, 4.1, -14.0), w(0.3, 4.1, -14.0), fov0=46, fov1=44, shake=0.25, seed=1)
    # B: the face
    dolly(shot, B, C, w(0.6, 4.7, -4.9), w(0.75, 4.7, -4.4), w(1.75, 4.4, 0.0), w(1.75, 4.4, 0.0), fov0=42, fov1=40, shake=0.25, seed=2)
    # C: over the shoulder; every look a little nearer the far end
    shot.subjects.append((C, D, None, True))
    dolly(shot, C, D, w(-1.0, 5.2, 4.8), w(-1.05, 5.1, 3.7), w(0.45, 4.5, -30.0), w(0.4, 4.4, -30.0), fov0=33, fov1=29, shake=0.25, seed=3)
    # D: the face again, wider: the hall behind it
    dolly(shot, D, E, w(1.0, 4.2, -5.0), w(1.05, 4.1, -4.7), w(1.45, 5.7, 0.6), w(1.4, 5.8, 0.6), fov0=58, fov1=58, shake=0.25, seed=4)
    # E: the switch
    dolly(shot, E, LAID + 0.1, w(2.0, 5.3, -5.4), w(2.2, 5.2, -5.0), w(2.75, 4.55, 0.0), w(2.85, 4.6, 0.0), fov0=48, fov1=46, shake=0.3, seed=5)
    dolly(shot, LAID + 0.1, F, w(2.2, 5.2, -5.0), w(2.35, 5.15, -4.7), w(2.85, 4.6, 0.0), w(2.95, 4.65, 0.0), fov0=46, fov1=42, shake=0.3, seed=5, cut=False)
    # F1: low down the hall, looking back at them: the legs come at the lens
    dolly(shot, F, BEAM - 0.12, w(-2.4, 1.5, -6.6), w(-2.3, 1.4, -6.6), w(1.4, 3.0, 0.0), w(0.5, 0.9, -3.4), fov0=58, fov1=60, shake=0.7, seed=6)
    # F2: over their head, along their own body, the torch on it
    n = 24
    for i in range(n + 1):
        t = BEAM - 0.12 + (14.3 - BEAM + 0.12) * i / n
        x, z = place(t)
        jolt = 0.05 * math.sin(i * 2.7)
        shot.cam(t, w(x - 0.9 + jolt, 4.7 + jolt, z + 3.9), w(x + 0.05, 0.6 - jolt, z - 1.9), fov=62, roll=3 * math.sin(i * 1.3), ease="linear", cut=i == 0)
    # F3 and G: on the floor: away they go, the torch comes
    shot.subjects.append((14.3, LENGTH, None, True))
    eye = w(-0.2, 0.85, 1.6)
    shot.cam(14.3, eye, w(-0.1, 1.2, -8.0), fov=54, cut=True)
    shot.cam(G, eye, w(-0.2, 1.15, -8.0), fov=54, ease="smooth")
    shot.cam(TAKEN, w(-0.2, 0.9, 1.2), w(-0.2, 1.3, -8.0), fov=52, ease="smooth")
    shot.cam(TAKEN + 0.6, w(-0.2, 1.0, 1.2), w(-0.2, 2.6, -6.0), fov=54, ease="smooth")
    shot.cam(H - 0.01, w(-0.2, 1.0, 1.2), w(-0.2, 2.7, -6.0), fov=54, ease="linear")
    # H: the window
    dolly(shot, H, LENGTH, w(0.1, 5.0, -14.8), w(0.08, 5.0, -16.0), w(0.05, 5.3, -30.0), w(0.05, 5.35, -30.0), fov0=44, fov1=43, shake=0.12, seed=8)

    shot.grade = (0.08, 0.0, 0.0, (255, 248, 238))
    warm, moon = (255, 204, 140), (132, 162, 235)
    # the lamps, lit when the lever is up
    for a, b in LIT:
        for k, z in enumerate(hall.LAMPS):
            shot.light("point", w(0, 7.2, z), color=warm, brightness=0.8 if k == 0 else 1.0, range=17, shadows=False, show=(a, b))
        shot.light("spot", w(0.0, 7.5, -3.4), w(1.7, 3.6, 0.2), color=warm, brightness=0.8, range=13, angle=100, show=(a, b))
    # the moon down the hall, from the window
    shot.light("spot", w(0.0, 8.4, -32.2), w(0.0, 0.0, -14.0), color=moon, brightness=5.0, range=46, angle=70)
    shot.light("point", w(0.0, 6.0, -31.2), color=moon, brightness=1.4, range=12, shadows=False)
    # what of it reaches them
    dark = [(1.3, 3.05), (5.0, 6.05), (6.75, 7.3), (8.3, 9.3), (12.1, F)]
    for a, b in dark:
        shot.light("spot", w(-0.9, 6.4, -6.4), w(1.7, 4.2, 0.4), color=moon, brightness=2.5, range=14, angle=55, shadows=False, show=(a, b))
    # (the wall behind it, so that it stands out black)
    shot.light("spot", w(-0.4, 5.6, 5.6), w(-0.3, 5.8, 11.0), color=moon, brightness=3.2, range=12, angle=120, shadows=False, show=(OFFS[3], ONS[3]))
    shot.light("spot", w(-2.6, 7.6, 5.0), w(1.6, 6.0, 2.4), color=moon, brightness=3.0, range=12, angle=60, shadows=False, show=(OFFS[3], ONS[3]))
    shot.light("spot", w(-0.5, 6.8, -4.0), w(3.6, 4.4, -0.7), color=(255, 220, 176), brightness=0.4, range=11, angle=50, shadows=False, show=(E, LIT[4][1]))
    shot.light("spot", w(-2.0, 6.0, -7.0), w(0.6, 1.0, -2.0), color=moon, brightness=2.6, range=16, angle=80, shadows=False, show=(F, BEAM))
    shot.event(THUD, "fx", name="shake", strength=0.6, dur=0.3)
    shot.event(YANK, "fx", name="shake", strength=0.5, dur=0.25)
    shot.event(LENGTH - 1.6, "card", key="death", dur=1.6)
    return shot


shot = make()
