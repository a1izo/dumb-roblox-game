"""Checkmate told for the Coven (WinCuts.checkmateCoven: src/client/Presentation/SceneDeaths/WinCheckmateCoven.luau). Plan 07
(docs/handoff/plans-2026-11-30), the stories: 07-stories-2026-12-23.md. Reference: art/refs/cinema/WinCheckmateCoven.toml.

What it is about: a dozen red dots sit on their chest. They move one pawn, and the dots walk over to the other player.

A 0.0-2.6     A chessboard under a red parasol, rain round it. One red dot comes over the board, climbs their tie, stops on the heart.
B 2.6-4.6     Eleven more. They look down at them; brush at them, as at crumbs; look up.
C 4.6-6.6     Over their shoulder: the other one, arms folded, sure of it. Up goes a hand: on my sign.
D 6.6-8.7     The roof beside: two rifles on the parapet, the little red parasol far under them.
E 8.7-10.9    The board. A black pawn, one square.
F 10.9-13.7   The dots come down off the chest, one after another, over the board, up the other one's coat.
G 13.7-15.4   The other one looks down at them. The hand that was up opens; the other joins it.
H 15.4-17.5   They walk away into the rain with the white king, hold it out, let go of it.
I 17.5-18.9   The wet deck: it lands. The roofs on both sides light up.

The dots and their beams are Luau (they lie on the bodies as they are in the game); where they go and when: DOTS there.
The set: maps/venues/sets/roofrain.py. The table is its origin, the star on the south side (+z, the red sign behind them)."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, body_reach, facing, walking
from cinema.shot import Shot, Track
from cinema.shots.arrest import world
from cinema.shots.win_checkmate import ease, sitter, stander
from maps.venues.sets.plan import ROOFRAIN
from motion import Motion

LENGTH = 18.9
B, C, D, E, F, G, H, I = 2.6, 4.6, 6.6, 8.7, 10.9, 13.7, 15.4, 17.5
OX, OZ = ROOFRAIN
TOP, SMALL = 2.71, 0.36
STAR_Z, FOE_Z = 2.45, -2.6
TALL = dict(Pawn=1.55, Rook=1.59, Knight=1.8, Bishop=2.08, Queen=2.23, King=2.6)
NEST_Y = 8.0
TAKE, SET = 9.35, 10.05  # the pawn, off its square and on the next
DROP, HIT = 17.42, 17.78  # the white king leaves the hand; is on the deck
STOP = (2.0, 7.7)  # where they stop
LANDS = (0.7, 9.3)  # where the king does

# what stands on the board (file 0..7 along x, rank 0..7 along z); the middle files are the dots' way
STILL = [("KingW", 6, 0), ("RookW", 5, 0), ("PawnW", 6, 1), ("PawnW", 7, 1), ("QueenW", 7, 2), ("KnightW", 6, 3), ("PawnW", 0, 0),
         ("KingB", 0, 7), ("RookB", 6, 6), ("PawnB", 0, 6), ("PawnB", 1, 6), ("BishopB", 1, 7), ("KnightB", 6, 5)]
PAWN = ((4, 6), (4, 5))


def w(x, y, z):
    return (OX + x, y, OZ + z)


def square(i, j):
    return np.array([(i - 3.5) * 0.4, TOP, (j - 3.5) * 0.4])


class InSet:
    def __init__(self, track):
        self.track, self.full, self.channel = track, False, track.channel

    def value(self, t):
        v = np.array(self.track.value(t), float)
        v[0] += OX
        v[2] += OZ
        return v

    def rotation(self, t):
        return self.track.rotation(t)


def path(*keys):
    p = Track(LENGTH)
    for t, pos, yaw, how in keys:
        p.key(t, pos, yaw, how)
    return p


AWAY = facing((2.2, 4.2), STOP)
STAR = path((0.0, (0, 0, STAR_Z), 0, "linear"), (H - 0.01, (0, 0, STAR_Z), 0, "linear"), (H, (2.2, 0, 4.2), AWAY, "linear"), (16.75, (STOP[0], 0, STOP[1]), AWAY, "linear"),
            (17.05, (STOP[0], 0, STOP[1] + 0.12), 168, "out"), (LENGTH, (STOP[0], 0, STOP[1] + 0.12), 168, "linear"))
FOE = path((0.0, (0, 0, FOE_Z), 180, "linear"), (LENGTH, (0, 0, FOE_Z), 180, "linear"))


def victim():
    m = Motion("WinCheckmateCoven_victim", LENGTH, note="Checkmate, the Coven: a pawn, and a king let go of.")
    sit, up = sitter(m, STAR), stander(m, STAR)
    edge_r = ("at", (0.95, TOP + 0.52, 1.15), (-0.25, -0.35, -0.9))
    edge_l = ("at", (-0.95, TOP + 0.52, 1.15), (0.25, -0.35, -0.9))

    def wait(t, neck, lean=-8.0, turn=0.0, how="smooth", right=edge_r, left=edge_l):
        sit(t, how, lean, turn, 0, neck, right=right, left=left)

    # A: the eyes on the board; on what comes over it
    wait(0.0, (-14, -7, 0))
    wait(0.7, (-15, 6, 0))
    wait(1.25, (-13, 2, 0))
    wait(1.95, (-19, 0, 0))
    wait(B, (-25, 0, 0), -6)
    # B: a dozen of them. Brushed at, like crumbs
    wait(3.0, (-26, 5, 3), -5)
    brush = lambda x, y: ("own", (x, y, -0.86), (-0.86, 0.2, -0.3))  # noqa: E731
    wait(3.2, (-26, 0, 4), -4, right=brush(0.55, 3.75))
    wait(3.36, (-26, -4, 4), -4, how="linear", right=brush(-0.05, 3.5))
    wait(3.52, (-26, 0, 4), -4, right=brush(0.5, 3.85))
    wait(3.68, (-26, -4, 4), -4, how="linear", right=brush(-0.05, 3.55))
    wait(3.95, (-22, 0, 2), -5, right=edge_r)
    wait(4.3, (1, 0, 7), -5)
    wait(C, (2, 0, 8), -5)
    # C, D: no more than that
    wait(5.6, (1, 0, 5), -5)
    wait(8.2, (0, 0, 0), -6)
    # E: the pawn
    kind = TALL["Pawn"] * SMALL
    a, b = square(*PAWN[0]), square(*PAWN[1])
    grip = lambda p, lift: ("at", (p[0], TOP + kind + 0.1 + lift, p[2] + 0.02), (-0.2, -0.72, -0.66))  # noqa: E731
    wait(8.72, (-10, -3, 0), -9)
    wait(9.12, (-6, -4, 0), -15, 6, right=grip(a, 0.32))
    wait(TAKE, (-5, -4, 0), -17, 6, right=grip(a, 0.0))
    for u in (0.25, 0.5, 0.75):
        p = a + (b - a) * ease(u)
        wait(TAKE + (SET - TAKE) * u, (-5, -4, 0), -17 - 9 * u, 6 + 6 * u, how="linear", right=grip(p, 0.26 * math.sin(math.pi * u)))
    wait(SET, (-4, -4, 0), -26, 12, how="in", right=grip(b, 0.0))
    wait(SET + 0.4, (-1, -4, 0), -26, 12, right=grip(b, 0.0))
    wait(SET + 0.62, (0, -2, 0), -18, 5, right=grip(b + np.array([0.2, 0, 0.6]), 0.34))
    # F: they go. Watched off
    wait(11.0, (-20, 0, 0), -2)
    wait(11.7, (-14, 0, 0), 1)
    wait(12.6, (-3, 0, 0), 3)
    wait(H - 0.02, (2, 0, -5), 3)
    # H: up already, walking off; the king in the hand
    out = J((58, 0, 14))
    up(H, "linear", -3, 0, 0, (0, 0, 0), right=J((14, 0, 6)), left=J((8, 0, -6)))
    up(16.7, "smooth", -3, 0, 0, (0, 0, 0), right=J((14, 0, 6)), left=J((8, 0, -6)))
    up(17.02, "smooth", 1, 0, 0, (2, 0, 3), right=out, left=J((6, 0, -8)))
    up(DROP - 0.06, "smooth", 1, 0, 0, (2, 0, 4), right=out, left=J((6, 0, -8)))
    up(DROP + 0.1, "out", 1, 0, 0, (3, 0, 5), right=J((62, 0, 18)), left=J((6, 0, -8)))
    up(LENGTH, "smooth", 2, 0, 0, (5, 0, 7), right=J((56, 0, 18)), left=J((6, 0, -8)))
    walking(m, H, 16.8, blend=0.12, speed=4.2, arms=0.45)
    alive(m, 0.3, seed=5, t0=0.0, t1=LENGTH)
    return m


def foe():
    m = Motion("WinCheckmateCoven_foe", LENGTH, note="Checkmate, the Coven: the one with the rifles.")
    sit = sitter(m, FOE)
    fold = ("own", (-0.2, 3.35, -1.0), (-0.88, 0.1, -0.4))
    fold2 = ("own", (0.25, 3.15, -1.0), (0.88, 0.1, -0.4))
    r = ("own", (0.8, TOP + 0.52, -1.3), (-0.3, -0.35, -0.88))
    le = ("own", (-0.8, TOP + 0.52, -1.3), (0.3, -0.35, -0.88))
    sign = J((158, 0, 10))
    k = lambda t, lean, neck, right, left, how="smooth", turn=0.0: sit(t, how, lean, turn, 0, neck, right=right, left=left)  # noqa: E731
    k(0.0, 5, (0, 0, 5), fold, fold2)
    k(4.5, 5, (2, 0, 6), fold, fold2)
    k(5.0, 7, (5, 0, 8), fold, fold2)
    k(5.35, 5, (2, 0, 4), J((60, 0, -10)), le)
    k(5.75, 4, (3, 0, 2), sign, le, "out", -4)
    k(6.6, 4, (3, 0, 5), sign, le, turn=-4)
    k(10.0, 3, (-6, 0, 0), sign, le, turn=-4)
    # F: something goes by on the board; on the coat
    k(11.4, 1, (-14, 4, 0), sign, le, turn=-4)
    k(12.2, 0, (-20, 0, 0), sign, le, turn=-4)
    k(13.3, 2, (-26, 0, 0), sign, le, turn=-3)
    # G: up at the one opposite; the hand opens; the other
    k(14.05, 3, (-27, 0, 0), sign, le, turn=-3)
    k(14.4, 5, (2, 0, 0), sign, le, "out", -2)
    k(14.62, 7, (4, 0, 0), J((150, 0, 14)), J((70, 0, -8)))
    k(14.95, 8, (3, 0, 0), J((150, 0, 18)), J((152, 0, -18)), "out")
    k(H, 7, (2, 0, 0), J((152, 0, 18)), J((154, 0, -18)))
    k(LENGTH, 7, (0, 0, 0), J((150, 0, 17)), J((152, 0, -17)))
    alive(m, 0.45, seed=9, t0=0.0, t1=LENGTH)
    return m


RIFLES = (-2.4, 2.3)  # where they lie on the west roof's edge (z)
BORE = 9.49


def shooter(n, z):
    """Propped on the elbows behind the parapet, cheek to the stock."""
    m = Motion(f"WinCheckmateCoven_shooter{n}", LENGTH, note="Checkmate, the Coven: a rifle on the next roof.")
    joints = dict(root=(-66, 0, 0), rHip=J((-14, 0, 9)), lHip=J((-18, 0, -13)))
    off = tuple(float(q) for q in posekit.on_floor(joints, (0.0, 0.0, 0.0)))
    # (its own frame: the barrel goes -z; the stock's wrist and the forend)
    hand = body_reach(1, joints, off, (0.34, BORE - NEST_Y - 0.2, -1.75), (-0.2, 0.05, -0.97))
    hold = body_reach(-1, joints, off, (0.0, BORE - NEST_Y - 0.3, -2.75), (0.42, 0.02, -0.9))
    for t, roll in ((0.0, 0.0), (7.2, 0.0), (7.9, 1.5), (LENGTH, 0.0)):
        m.key(t, "smooth", offset=off, neck=(52, 0, -9 + roll), **joints, rShoulder=hand, lShoulder=hold)
    alive(m, 0.2, seed=20 + n, t0=0.0, t1=LENGTH)
    return m


def things(shot):
    shot.prop("RoofParasol").at(0.0, w(1.23, 0.06, 0), (0, 180, 0))
    shot.prop("DuelTable").at(0.0, w(0, 0, 0), (0, 0, 0))
    chair = shot.prop("WriterChair")
    chair.at(0.0, w(0, 0, STAR_Z + 0.12), (0, 0, 0), "linear").at(H - 0.01, w(0, 0, STAR_Z + 0.12), (0, 0, 0), "linear")
    chair.at(H, w(-2.2, 0.06, STAR_Z + 0.9), (0, -36, 0), "linear").at(LENGTH, w(-2.2, 0.06, STAR_Z + 0.9), (0, -36, 0), "linear")
    shot.prop("WriterChair").at(0.0, w(0, 0, FOE_Z - 0.12), (0, 180, 0))
    for kind, i, j in STILL:
        p = square(i, j)
        king = kind == "KingW"
        piece = shot.prop("Duel" + kind, scale=SMALL, show=(0.0, H) if king else (0.0, None))
        piece.at(0.0, w(*p), (0, 0 if kind[-1] == "W" else 180, 0))
    pawn = shot.prop("DuelPawnB", scale=SMALL)
    a, b = square(*PAWN[0]), square(*PAWN[1])
    pawn.at(0.0, w(*a), (0, 0, 0), "linear").at(TAKE, w(*a), (0, 0, 0), "linear")
    for n in range(1, 13):
        u = n / 12
        p = a + (b - a) * ease(u)
        pawn.at(TAKE + (SET - TAKE) * u, w(p[0], p[1] + 0.26 * math.sin(math.pi * u), p[2]), (0, 0, 0), "linear")
    for z in RIFLES:
        shot.prop("RoofRifle", show=(D, E)).at(0.0, w(-35.0, BORE, z), (3.0, -90, 0))


HELD = ((0.0, -1.0 - 0.1, -0.1), (-90, 0, 0))  # the king in the fist: upright when the arm is out


def king_falls(shot, me):
    """Out of the hand, down, and over on the wet deck."""
    long = TALL["King"] * SMALL
    me.hold("DuelKingW", "Right Arm", *HELD, t0=H, t1=DROP, scale=SMALL)
    p = world(me, DROP, "Right Arm", (0.0, -1.2, 0.0)) - np.array([OX, 0, OZ])
    king = shot.prop("DuelKingW", show=(DROP, None), scale=SMALL)
    y0 = p[1] - long / 2
    n = 8
    for k in range(n + 1):
        u = k / n
        king.at(DROP + (HIT - DROP) * u, w(p[0], y0 + (0.03 - y0) * u * u, p[2] + 0.1 * u), (10 * u, 0, 6 * u), "linear")
    foot = 0.45 * SMALL
    king.at(HIT + 0.1, w(p[0] - 0.05, 0.34, p[2] + 0.14), (30, 20, 50), "out")
    king.at(HIT + 0.24, w(p[0] - 0.12, foot, p[2] + 0.2), (90, -62, 0), "in")
    king.at(HIT + 0.55, w(p[0] - 0.02, foot, p[2] + 0.3), (90, -30, 0), "out")


def make():
    shot = Shot("WinCheckmateCoven", "Sets", LENGTH, note="A shop win for the Coven: the dots walk over to the other player.")
    shot.room = (OX - 52, OZ - 11, OX + 52, OZ + 16, 40)
    m, f = victim(), foe()
    m.build()
    f.build()
    me = shot.actor("victim", m)
    me.path = InSet(STAR)
    him = shot.actor("agent:1", f)
    him.path = InSet(FOE)
    for n, z in enumerate(RIFLES):
        g = shooter(n, z)
        g.build()
        a = shot.actor(f"shooter{n}", g, extra=True, show=(D, E))
        a.mark(0.0, w(-38.35, NEST_Y, z - 0.05), -90, "linear").mark(LENGTH, w(-38.35, NEST_Y, z - 0.05), -90, "linear")
    things(shot)
    king_falls(shot, me)

    dolly = framing.dolly
    shot.subjects.append((0.0, LENGTH, None, True))
    dolly(shot, 0.0, B, w(-1.0, 3.75, -0.65), w(-0.6, 4.05, -0.6), w(0.05, 3.0, 0.9), w(0.0, 4.2, 2.0), fov0=54, fov1=50, shake=0.12, seed=1)
    dolly(shot, B, C, w(0.8, 4.25, -0.7), w(0.6, 4.25, -0.5), w(0.0, 4.05, 2.3), w(0.0, 4.2, 2.3), fov0=64, fov1=58, shake=0.12, seed=2)
    dolly(shot, C, D, w(-2.7, 5.05, 3.0), w(-2.5, 4.95, 2.7), w(0.35, 4.3, -2.4), w(0.2, 4.5, -2.4), fov0=52, fov1=47, shake=0.12, seed=3)
    dolly(shot, D, E, w(-36.9, 10.35, -3.7), w(-36.6, 10.3, -3.6), w(0, 6.0, -1.2), w(0, 6.0, -1.0), fov0=46, fov1=40, shake=0.2, seed=4)
    dolly(shot, E, F, w(-1.75, 3.95, -0.45), w(-1.45, 3.75, -0.4), w(0.35, 3.1, 0.95), w(0.25, 3.05, 0.65), fov0=48, fov1=40, shake=0.1, seed=5)
    dolly(shot, F, G, w(-2.4, 5.1, -0.5), w(-2.4, 4.9, 0.9), w(0.1, 3.5, 1.7), w(0.0, 3.8, -2.1), fov0=50, fov1=50, shake=0.15, seed=6)
    dolly(shot, G, H, w(0.4, 4.6, 0.5), w(0.25, 4.6, 0.3), w(0, 4.5, -2.4), w(0, 4.55, -2.4), fov0=62, fov1=60, shake=0.15, seed=7)
    dolly(shot, H, I, w(-1.0, 2.1, 12.9), w(-0.8, 2.2, 12.7), w(0.8, 3.7, 6.0), w(1.0, 3.5, 6.6), fov0=52, fov1=50, shake=0.2, seed=8)
    dolly(shot, I, LENGTH, w(LANDS[0] - 0.75, 0.62, LANDS[1] + 3.1), w(LANDS[0] - 0.65, 0.6, LANDS[1] + 2.85), w(LANDS[0] - 0.1, 0.95, LANDS[1] - 1.0), w(LANDS[0] - 0.1, 0.9, LANDS[1] - 1.0),
          fov0=50, fov1=48, shake=0.15, seed=9)

    shot.grade = (0.0, 0.0, 0.0, (255, 250, 250))
    warm, red, cyan, pink, moon = (255, 204, 142), (255, 62, 66), (92, 214, 255), (255, 108, 206), (150, 176, 236)
    # under the parasol: the bulb, and what the board throws back
    shot.light("point", w(0, 5.95, 0), color=warm, brightness=0.55, range=10, shadows=True)
    shot.light("point", w(0, 3.7, 0), color=warm, brightness=0.16, range=5, shadows=False)
    # the sign behind the star; the street behind the other one
    shot.light("spot", w(0.0, 5.0, 13.2), w(0, 4.0, 1.0), color=red, brightness=1.2, range=24, angle=80, shadows=False)
    shot.light("spot", w(-6.5, 5.5, -9.0), w(0, 4.4, -2.0), color=cyan, brightness=1.4, range=18, angle=60, shadows=False)
    shot.light("spot", w(6.5, 6.0, -9.0), w(0.5, 4.4, -2.0), color=pink, brightness=1.0, range=18, angle=60, shadows=False)
    # the deck, the brick; the roofs beside
    shot.light("spot", w(9, 15, -3), w(-2, 0, 5), color=moon, brightness=0.8, range=34, angle=95, shadows=False)
    shot.light("spot", w(-46, 17, -9), w(-37, 8.5, 0), color=moon, brightness=3.2, range=26, angle=70, shadows=False, show=(D - 0.3, E))
    shot.light("point", w(-34.6, 11.0, -3.6), color=moon, brightness=4.0, range=7, shadows=False, show=(D - 0.3, E))
    # the star out in the rain, their face to the sign
    shot.light("point", w(-1.6, 5.2, 12.4), color=red, brightness=0.3, range=11, shadows=False, show=(H - 0.3, LENGTH))
    shot.light("point", w(4.6, 5.0, 11.0), color=warm, brightness=0.28, range=10, shadows=False, show=(H - 0.3, LENGTH))
    shot.light("point", w(LANDS[0] - 0.5, 1.5, LANDS[1] + 1.3), color=red, brightness=0.6, range=5, shadows=False, show=(I, LENGTH))
    shot.event(HIT + 0.04, "fx", name="shake", strength=0.5, dur=0.5)
    return shot


shot = make()
