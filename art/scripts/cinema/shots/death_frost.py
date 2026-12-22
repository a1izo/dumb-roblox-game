"""Frozen where they stood (a custom death: everyone, after the book; Presentation/SceneDeaths/Frost plays it over its set).
Plan 06 (docs/handoff/plans-2026-11-30), the owner's mark of 2026-12-22: "Redo". Reference: art/refs/cinema/DeathFrost.toml.

What it is about: they follow somebody's footprints out of the snow, and the footprints are their own. The death itself is a
cut: a breath at night, and the same face in the morning.

A 0.0-2.6    Low, down the lens: small and black against one cold light in the blowing snow, a fist held to the chest.
B 2.6-4.2    Beside them, close: hugging themselves, slower. They see something on the ground, and stop.
C 4.2-5.3    Behind the boots, at the snow: footprints, leading on ahead into the dark.
D 5.3-6.9    In front: somebody was here. Faster, a hand out ahead of them.
E 6.9-8.2    Straight down: the boot comes down in the next print. It fits.
F 8.2-9.4    The face: down at it, slowly up. One last breath.
G 9.4-10.3   A hard cut, the same picture, morning: frozen.
H 10.3-14.4  High above: the prints go round and round in one ring, and they stand in it. Name and cause (from 11.6).

The lake (maps/venues/scenes/remade.py frost): its cell's middle is where they end. The ring's prints lie every STEP studs of
the way, right and left in turn; every step taken here lands in one."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, body_reach, soft
from cinema.footwork import _leg
from cinema.shot import Shot
from maps.venues.scenes.plan import FROST
from motion import Motion

LENGTH = 14.4
SEE, STOP, GO, FITS, LAST, DAWN, HIGH = 3.3, 3.9, 5.2, 7.75, 9.05, 9.4, 10.3
RING = 13.0  # the ring's radius; its middle is RING studs to their left where they end
STEP = 1.2  # between a right print and the next left one, along the way
REST = 0.5  # how far the body stands behind the front foot when they stop
SIDE = 0.42
OX, OZ = FROST
SLOW, FAST = 2.0, 3.45


def w(x, y, z):
    return (OX + x, y, OZ + z)


def way(s):
    """The place s studs before the last print (0, 0), and the heading there (degrees)."""
    a = s / RING
    return np.array([-RING + RING * math.cos(a), RING * math.sin(a)]), -math.degrees(a)


def left_at(t):
    """How far they still have to go."""
    first = REST + 6 * STEP
    if t <= STOP:
        slow = STOP - 1.0
        return first + (SLOW * (slow - t) + SLOW * 0.5 if t < slow else SLOW * 0.5 * (STOP - t) ** 2)
    if t <= GO:
        return first
    up, down, whole = 0.5, 0.7, FITS + 0.15 - GO
    v = 6 * STEP / (whole - (up + down) / 2)
    dt = min(t - GO, whole)
    if dt < up:
        gone = v * dt * dt / (2 * up)
    elif dt < whole - down:
        gone = v * (up / 2 + dt - up)
    else:
        rest = whole - dt
        gone = 6 * STEP - v * rest * rest / (2 * down)
    return first - gone


TIMES = np.arange(0.0, LENGTH + 1e-6, 1 / 30)
S = np.array([left_at(t) for t in TIMES])


def when(s):
    """The first moment the body is s studs from the end."""
    k = int(np.argmax(S <= s + 1e-6)) if (S <= s + 1e-6).any() else len(S) - 1
    return float(TIMES[k])


def feet():
    """For both feet at every moment: how far along the way it is, and how high. A foot comes down 0.7 ahead of the body."""
    out = {}
    for side in (1, -1):
        prints = [STEP * (2 * n + (0 if side > 0 else 1)) for n in range(12, -1, -1)]
        rows = []
        for i, t in enumerate(TIMES):
            s = S[i]
            here = [p for p in prints if s <= p + 0.71]
            now = here[-1] if here else prints[0]
            nxt = now - 2 * STEP
            place, lift = now, 0.0
            if nxt >= -1e-6 and s < now - 0.74 + 0.02:
                u = np.clip((now - 0.74 - s) / (now - 0.74 - (nxt + 0.7)), 0, 1)
                e = u * u * (3 - 2 * u)
                place, lift = now + (nxt - now) * e, 0.42 * math.sin(math.pi * u) ** 1.2
            rows.append((place, lift))
        out[side] = rows
    return out


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


CLUTCH = (0.18, 3.42, -0.78)
HUG = (0.5, 3.0, -0.8)


def victim():
    m = Motion("DeathFrost_victim", LENGTH, note="Frozen where they stood: walking in the snow, and stopping.")
    plan = feet()
    for i in range(0, len(TIMES), 2):
        t = float(TIMES[i])
        s = S[i]
        pos, yaw = way(s)
        speed = abs(float(np.gradient(S, TIMES)[i]))
        go = min(1.0, speed / 1.5)
        pace = 2 * math.pi * s / (2 * STEP)
        # bowed into the wind; up a little when they see the prints; straighter as they stop for good
        stoop = 22 - 9 * ease(t, SEE, STOP + 0.5) + 7 * ease(t, GO, GO + 0.5) - 14 * ease(t, FITS, LAST - 0.1)
        roll = 4.0 * go * math.cos(pace) - 2.0 * ease(t, FITS, LAST)
        turn = 5.0 * go * math.sin(pace)
        bob = -0.14 - 0.08 * go * math.cos(2 * pace)
        off = np.array([0.0, bob, 0.0])
        root = (-stoop, turn, roll)
        # the hips stay over the feet however far the back bows
        hip = (posekit.fk(dict(root=root))["Torso"] @ np.array([0.0, -1.0, 0.0, 1.0]))[:3]
        rest = (posekit.fk({})["Torso"] @ np.array([0.0, -1.0, 0.0, 1.0]))[:3]
        off = off + np.array([rest[0] - hip[0], 0.6 * (rest[1] - hip[1]), rest[2] - hip[2]])
        joints = dict(root=root)
        inv = np.array([[math.cos(math.radians(yaw)), -math.sin(math.radians(yaw))], [math.sin(math.radians(yaw)), math.cos(math.radians(yaw))]])
        keys = {}
        for side, name in ((1, "rHip"), (-1, "lHip")):
            place, lift = plan[side][i]
            at, heading = way(place)
            c, sn = math.cos(math.radians(heading)), math.sin(math.radians(heading))
            spot = at + side * SIDE * np.array([c, -sn])
            rel = inv @ (spot - pos)
            pitch = math.degrees(math.atan2(-rel[1], 2.0)) * 0.9
            keys[name] = _leg(side, (rel[0], lift + 0.42 * abs(math.sin(math.radians(pitch))), rel[1]), heading - yaw, root, off, pitch, 0.0)
        m.key(round(t, 4), "linear", offset=tuple(off), **joints, **{n: J(tuple(v[:3]), tuple(v[3:])) for n, v in keys.items()})

    def bent(stoop):
        root = (-stoop, 0, 0)
        hip = (posekit.fk(dict(root=root))["Torso"] @ np.array([0.0, -1.0, 0.0, 1.0]))[:3]
        rest = (posekit.fk({})["Torso"] @ np.array([0.0, -1.0, 0.0, 1.0]))[:3]
        return dict(root=root), np.array([0.0, -0.14, 0.0]) + rest - hip

    def arms(t, kind, stoop, right, left):
        j, off = bent(stoop)
        m.key(t, kind, rShoulder=body_reach(1, j, off, *right), lShoulder=body_reach(-1, j, off, *left))

    fist = (CLUTCH, (-0.62, 0.12, -0.7))
    wrap = (HUG, (0.86, -0.05, -0.5))
    low = ((-1.25, 2.6, -1.0), (0.05, -0.8, -0.5))
    out = ((-1.0, 3.7, -2.1), (0.12, 0.05, -1.0))
    # hugging themselves, the shoulders working at it
    for k in range(9):
        t = 0.4 * k
        d = 0.07 * (-1) ** k
        arms(t, "sine", 22, ((CLUTCH[0], CLUTCH[1] + d, CLUTCH[2]), fist[1]), ((HUG[0], HUG[1] - d, HUG[2]), wrap[1]))
    arms(SEE + 0.2, "smooth", 20, fist, wrap)
    # the arm lets go of the body, and goes out ahead of them
    arms(STOP + 0.35, "smooth", 13, fist, low)
    arms(GO - 0.1, "smooth", 13, fist, low)
    arms(GO + 0.55, "out", 20, fist, out)
    arms(GO + 1.0, "sine", 20, fist, ((-0.9, 3.85, -2.1), (0.12, 0.1, -1.0)))
    arms(FITS - 0.35, "smooth", 20, fist, out)
    # it sinks, when there is nothing left to reach for
    end = ((-1.2, 2.35, -1.05), (0.06, -0.8, -0.55))
    arms(FITS + 0.75, "smooth", 8, fist, end)
    arms(LAST, "sine", 6, fist, end)

    # the head: down into the collar, onto the prints, along them; then down at the boot, and up
    for k in range(8):
        m.key(0.42 * k, "sine", neck=(-9 - 3 * (-1) ** k, 5 * (-1) ** k, 2))
    m.key(SEE, "smooth", neck=(-8, 0, 0))
    m.key(SEE + 0.22, "out", neck=(-27, -9, 0))
    m.key(STOP + 0.5, "smooth", neck=(-24, -6, 0))
    m.key(STOP + 1.0, "smooth", neck=(4, 3, 0))
    m.key(GO + 0.4, "smooth", neck=(10, 0, 0))
    m.key(FITS - 0.7, "smooth", neck=(8, 5, 0))
    m.key(FITS - 0.2, "out", neck=(-30, -8, 0))
    m.key(FITS + 0.55, "smooth", neck=(-31, -8, 0))
    m.key(LAST - 0.12, "smooth", neck=(3, 0, -4))
    m.key(LAST, "sine", neck=(4, 0, -5))
    m.key(LENGTH, "linear", neck=(4, 0, -5))
    soft(m, head=4.0, arms=4.4, head_damp=0.7, arm_damp=0.7)
    alive(m, 0.6, seed=8, t0=0.0, t1=LAST - 0.4)
    return m


def make():
    shot = Shot("DeathFrost", "Scenes", LENGTH, note="A custom death: frozen where they stood, on their own footprints.")
    shot.room = (OX - 74, OZ - 74, OX + 74, OZ + 74, 60.0)
    m = victim()
    m.build()
    me = shot.actor("victim", m)
    for i in range(0, len(TIMES), 3):
        t = float(TIMES[i])
        if t > FITS + 0.3:
            break
        pos, yaw = way(S[i])
        me.mark(t, w(pos[0], 0, pos[1]), yaw, "linear")
    pos, yaw = way(REST)
    me.mark(LENGTH, w(pos[0], 0, pos[1]), yaw, "linear")

    def by(s, ahead, right, y):
        """A point seen from the body s studs before the end: `ahead` of it, `right` of it, y up."""
        p, h = way(s)
        a = math.radians(h)
        fwd, side = np.array([-math.sin(a), -math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
        q = p + ahead * fwd + right * side
        return w(q[0], y, q[1])

    s0, s1, s2 = left_at(0.0), left_at(STOP), left_at(LENGTH)
    # A: they come at the lens and never get near it
    for i in range(40):
        t = 2.6 * i / 39
        s = left_at(t)
        shot.cam(t, by(s1, 11.0 - 0.3 * t, 3.4, 1.2), by(s, 0, 0.9, 3.5), fov=32, ease="linear")
    shot.subjects.append((0.0, 2.6, "victim", True))
    # B: beside them, a step ahead, as slow as they are
    for i in range(25):
        t = 2.6 + 1.6 * i / 24
        s = left_at(t)
        drop = ease(t, SEE + 0.15, STOP + 0.1)
        shot.cam(t, by(s, 5.4, -4.6, 3.3), by(s, 0.4 + 0.5 * drop, 0.0, 3.7 - 0.35 * drop), fov=36, ease="linear", cut=i == 0)
    shot.subjects.append((2.6, 4.2, "victim", True))
    # C: at the boots, looking where the prints go
    framing.dolly(shot, 4.2, 5.3, by(s1, -2.6, 3.0, 2.5), by(s1, -2.1, 2.9, 2.3), by(s1, 4.0, -0.4, 0.0), by(s1, 5.0, -0.8, 0.0), fov0=46, fov1=44,
                  shake=0.6, seed=3)
    # D: in front of the hand
    for i in range(25):
        t = 5.3 + 1.6 * i / 24
        s = left_at(t)
        shot.cam(t, by(s, 7.8 + 0.6 * (t - 5.3), 2.6, 2.3), by(s, 0.6, -0.15, 3.6), fov=36, ease="linear", cut=i == 0)
    shot.subjects.append((5.3, 6.9, "victim", True))
    # E: at the last print, as the boot comes down in it
    framing.dolly(shot, 6.9, 8.2, by(0, 3.6, 3.2, 3.0), by(0, 3.1, 2.8, 2.7), by(0, 0.0, 0.35, 0.3), by(0, 0.0, 0.4, 0.3), fov0=36, fov1=34,
                  shake=0.4, seed=5)
    # F and G: the face; one picture, two mornings apart
    eye0, eye1 = by(s2, 6.2, 0.9, 2.9), by(s2, 5.6, 0.75, 3.1)
    look0, look1 = by(s2, 0.3, -0.05, 3.85), by(s2, 0.3, -0.05, 4.05)
    framing.dolly(shot, 8.2, DAWN, eye0, eye1, look0, look1, fov0=30, fov1=29, shake=0.4, seed=6)
    shot.cam(DAWN, eye1, look1, fov=29, cut=True)
    shot.cam(HIGH, eye1, look1, fov=29, ease="linear")
    # H: the ring
    mid = (-RING, 0.0)
    framing.dolly(shot, HIGH, LENGTH, w(mid[0] + 9, 37.0, 17.0), w(mid[0] + 7.0, 64.0, 25.0), w(mid[0] + 2.6, 0, 1.5), w(mid[0] + 1.0, 0, 7.5), fov0=44, fov1=44,
                  shake=0.2, seed=7, ease_move=False)

    shot.grade = (0.0, -0.3, 0.0, (244, 247, 255))
    # (a lamp behind a body lights its front too in the game: this one is weak, and the glow in the fog, Frost.luau, makes
    # the black shape. Each comes on a moment before its cut: a lamp takes a few frames to be there)
    # one cold light low behind them, and only enough in front to find a face; all of it goes with the night
    night = (0.0, DAWN)
    cold = (150, 190, 255)
    shot.light("spot", by(s1, -34.0, -5.0, 8.0), by(s1, 0, 0, 2.5), color=cold, brightness=2.2, range=60, angle=60, show=(0.0, 4.2))
    shot.light("spot", by(s1, 6.5, -5.5, 6.5), by(s1, 0, 0, 3.8), color=cold, brightness=0.8, range=20, angle=50, shadows=False, show=(2.55, 4.2))
    shot.light("spot", by(s1, -10.0, 4.0, 8.0), by(s1, 5.0, 0, 0), color=cold, brightness=1.6, range=34, angle=70, show=(4.12, 5.3))
    shot.light("spot", w(4.4, 8.0, 18.0), by(s2, 0, 0, 3.0), color=cold, brightness=2.4, range=44, angle=70, show=(5.22, DAWN))
    shot.light("spot", by(s2, 9.0, 6.0, 7.0), by(s2 + 2, 0, 0, 3.6), color=cold, brightness=1.5, range=26, angle=60, shadows=False, show=(5.22, 6.9))
    shot.light("spot", by(0, 3.0, -5.5, 5.5), by(0, 0, 0.3, 0.0), color=cold, brightness=0.9, range=16, angle=60, show=(6.82, 8.2))
    shot.light("spot", by(s2, 5.5, 4.6, 6.2), by(s2, 0, 0, 4.2), color=cold, brightness=2.0, range=14, angle=46, shadows=False, show=(8.12, night[1]))

    shot.event(0.0, "sfx", slot="gameDiveWind")
    for t in (0.5, 1.35, 2.2, 2.95, 3.6, 4.5, 5.5, 6.05, 6.6, 8.35):
        shot.event(t, "breath", slot="victim")
    shot.event(LAST - 0.1, "breath", slot="victim", last=True)
    shot.event(FITS, "sfx", slot="stoneCrack")
    for t in (8.3, 8.8):
        shot.event(t, "sfx", slot="heartbeat")
    shot.event(DAWN, "frozen", slot="victim")
    return shot


shot = make()
