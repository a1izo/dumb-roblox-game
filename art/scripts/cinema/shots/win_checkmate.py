"""Checkmate (WinCuts.checkmate: src/client/Presentation/SceneDeaths/WinCheckmate.luau). Plan 07
(docs/handoff/plans-2026-11-30), the stories: 07-stories-2026-12-23.md. Reference: art/refs/cinema/WinCheckmate.toml.

What it is about: every piece moved on the little board moves a giant one in the dark, and the last touch closes the ring round
the one who sat opposite.

A 0.0-2.7     A lamp in the dark, a chessboard under it, them thinking. A rook, pushed forward with two fingers.
B 2.7-5.4     The other one's back; and behind the star a tower of ivory comes grinding out of the dark, and stops beside them.
C 5.4-7.2     The other one's face, looking up at it. The hand moves again.
D 7.2-9.2     From the floor: the second tower goes by, on the other side.
E 9.2-10.2    The knight, lifted; set down.
F 10.2-11.5   It falls out of the dark. The chair goes over.
G 11.5-13.05  Over the star's shoulder: they run for the one gap left. The queen, between two fingers.
H 13.05-14.4  From outside: running at us; and she slides across and shuts.
I 14.4-16.3   Their face. One finger on the little black king.
J 16.3-18.4   From above: the ring; the one inside it goes down with the king.

The hall (maps/venues/sets/hall.py): a chessboard of 48 studs in the floor, its squares 6, its middle at z -9. The table stands on it.
A place on the great board is the same place on the little one, fifteen times smaller (small())."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, body_reach, facing, local_of, walking
from cinema.shot import Shot, Track
from maps.venues.sets.plan import HALL
from motion import Motion

LENGTH = 18.4
B, C, D, E, F, G, H, I, JJ = 2.7, 5.4, 7.2, 9.2, 10.2, 11.5, 13.05, 14.4, 16.3
OX, OZ = HALL
TOP, HIP, LEGS = 2.71, 2.15, 52
TABLE = -6.0
STAR_Z, FOE_Z = -3.55, -8.6
BIG, SMALL = 5.4, 0.36
TALL = dict(Pawn=1.55, Rook=1.59, Knight=1.8, Bishop=2.08, Queen=2.23, King=2.6)
LAMP_Y, HANG = 8.4, 17.2  # the shade's mouth, and how long it hangs
TIP = 15.75  # the king goes over

# What is moved: kind, from, to (on the great board), the small one's time, the giant's (leaves, lands), how
MOVES = [("RookW", (9, 6), (9, -12), (1.75, 2.4), (2.85, 4.7), "slide"), ("RookW", (-9, 6), (-9, -12), (6.75, 7.2), (7.3, 8.7), "slide"),
         ("KnightW", (15, 6), (9, -6), (9.45, 10.12), (10.3, 10.62), "drop"), ("QueenW", (21, -18), (3, -18), (12.35, 12.95), (13.1, 13.78), "slide")]
STILL = [("KingW", (3, 12)), ("PawnW", (-3, 12)), ("PawnW", (3, 6)), ("PawnW", (-15, 0)), ("PawnW", (15, 0)), ("BishopW", (-9, 12)),
         ("PawnB", (-9, -18)), ("PawnB", (-3, -18)), ("PawnB", (-9, -6)), ("KnightB", (-15, -24)), ("RookB", (15, -30))]
KING = (-3, -12)  # the little black king: the one who sits there is the big one
LANDS = [(m[4][1], a) for m, a in zip(MOVES, (0.7, 0.6, 1.6, 1.0))]


def w(x, y, z):
    return (OX + x, y, OZ + z)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def small(g):
    return np.array([g[0] / 15.0, TOP, TABLE + (g[1] + 9.0) / 15.0])


def tall(kind):
    return TALL[kind[:-1]]


class InSet:
    """A path worked out in the room, as the shot wants it: in the set."""

    def __init__(self, track):
        self.track = track
        self.full = False
        self.channel = track.channel

    def value(self, t):
        v = np.array(self.track.value(t), float)
        v[0] += OX
        v[2] += OZ
        return v

    def rotation(self, t):
        return self.track.rotation(t)


def star_path():
    p = Track(LENGTH)
    p.key(0.0, (0, 0, STAR_Z), 0.0, "linear")
    p.key(LENGTH, (0, 0, STAR_Z), 0.0, "linear")
    return p


UP = 10.72  # the other one is on their feet
RUN = 12.1
STOP = 13.72


def foe_path():
    p = Track(LENGTH)
    k = lambda t, x, z, yaw, how="linear": p.key(t, (x, 0, z), yaw, how)  # noqa: E731
    k(0.0, 0, FOE_Z, 180)
    k(UP - 0.12, 0, FOE_Z, 180)
    k(UP + 0.1, 0.5, FOE_Z - 0.35, 190, "out")
    k(11.5, 1.7, FOE_Z - 1.0, 205, "smooth")
    k(11.95, 1.95, FOE_Z - 1.25, 262, "smooth")
    k(RUN, 2.0, FOE_Z - 1.4, 318, "smooth")
    k(12.3, 2.1, FOE_Z - 1.9, 345, "in")
    k(STOP - 0.14, 2.9, -14.2, 352)
    k(STOP + 0.16, 2.85, -13.75, 354, "out")
    k(LENGTH, 2.85, -13.6, 354)
    return p


STAR, FOE = star_path(), foe_path()


def sitter(m, path):
    """pose(t, ...): on the chair; an arm is a value, or ("at", point in the room, the forearm's way in the room)."""

    def pose(t, how, lean=-8.0, turn=0.0, roll=0.0, neck=(0, 0, 0), right=None, left=None):
        v = path.value(t)
        place, yaw = (v[0], v[2]), v[3]
        joints = dict(root=(lean, turn, roll), rHip=J((LEGS - lean * 0.5, -turn, 4)), lHip=J((LEGS - lean * 0.5, -turn, -4)))
        off = (0.0, HIP - 2.0, 0.0)

        def arm(side, g):
            if isinstance(g, tuple) and g[0] == "at":
                return body_reach(side, joints, off, local_of(place, yaw, g[1]), local_of((0, 0), yaw, g[2]))
            if isinstance(g, tuple) and g[0] == "own":
                return body_reach(side, joints, off, g[1], g[2])
            return g

        m.key(round(t, 4), how, offset=off, neck=neck, **joints, rShoulder=arm(1, right), lShoulder=arm(-1, left))

    return pose


def stander(m, path):
    def pose(t, how, lean=0.0, turn=0.0, roll=0.0, neck=(0, 0, 0), right=None, left=None, open_=7.0, step=0.0):
        joints = dict(root=(lean, turn, roll), rHip=J((-lean + step, -turn, open_ - roll), (0, 0, 0)), lHip=J((-lean - step, -turn, -open_ - roll), (0, 0, 0)))
        off = tuple(float(q) for q in posekit.on_floor(joints, (0.0, 0.0, 0.0)))
        m.key(round(t, 4), how, offset=off, neck=neck, **joints, rShoulder=right or J((6, 0, 8)), lShoulder=left or J((6, 0, -8)))

    return pose


def grip(kind, at, lift=0.0, down=(-0.12, -0.62, -0.78)):
    """The fist that has a small piece by its head."""
    return ("at", (at[0], TOP + tall(kind) * SMALL + 0.1 + lift, at[2] + 0.12), down)


def victim():
    m = Motion("WinCheckmate_victim", LENGTH, note="Checkmate: four moves, and a finger.")
    sit = sitter(m, STAR)
    # the hands wait on the table's edge
    edge_r = ("at", (0.95, TOP + 0.52, -4.85), (-0.25, -0.35, -0.9))
    edge_l = ("at", (-0.95, TOP + 0.52, -4.85), (0.25, -0.35, -0.9))

    def move(i, lean, turn, neck, side=1):
        kind, a, b, (t0, t1), _, how = MOVES[i]
        p, q = small(a), small(b)

        def key(t, ease_, le, tu, ne, hand):
            sit(t, ease_, le, tu, 0, ne, right=hand if side > 0 else edge_r, left=hand if side < 0 else edge_l)

        down = (-0.12 * side, -0.62, -0.78)
        key(t0 - 0.18, "smooth", lean[0], turn[0], neck[0], grip(kind, p, 0.3, down))
        key(t0, "smooth", lean[0], turn[0], neck[0], grip(kind, p, 0.0, down))
        if how == "drop":
            mid = (p + q) / 2
            key(t0 + 0.3, "smooth", (lean[0] + lean[1]) / 2, (turn[0] + turn[1]) / 2, neck[0], grip(kind, mid, 0.55, down))
            key(t1 - 0.12, "smooth", lean[1], turn[1], neck[1], grip(kind, q, 0.4, down))
            key(t1, "in", lean[1], turn[1], neck[1], grip(kind, q, 0.0, down))
        else:
            for u in (0.35, 0.7, 1.0):
                f = ease(u)
                key(t0 + (t1 - t0) * u, "linear", lean[0] + (lean[1] - lean[0]) * f, turn[0] + (turn[1] - turn[0]) * f,
                    tuple(x + (y - x) * f for x, y in zip(*neck)), grip(kind, p + (q - p) * f, 0.0, down))
        key(t1 + 0.12, "smooth", lean[1], turn[1], neck[1], grip(kind, q, 0.0, down))
        key(t1 + 0.3, "smooth", lean[1] + 4, turn[1], neck[1], grip(kind, q + np.array([0.15 * side, 0, 0.45]), 0.3, down))

    def wait(t, neck, lean=-9.0, turn=0.0, how="smooth"):
        sit(t, how, lean, turn, 0, neck, right=edge_r, left=edge_l)

    # A: the eyes go over the board; and up, to the one opposite
    wait(0.0, (-13, -8, 0))
    wait(0.5, (-14, 9, 0))
    wait(1.0, (-9, 6, 2))
    move(0, (-13, -24), (-4, 8), ((-12, -8, 0), (2, -2, 0)))
    # B, C: back; nothing to look at
    wait(3.1, (4, 0, 0))
    wait(5.2, (4, 2, 3))
    wait(6.25, (2, 0, 0))
    move(1, (-13, -24), (4, -8), ((-10, 8, 0), (0, 2, 0)), side=-1)
    wait(8.0, (3, 0, 0))
    wait(8.95, (0, -4, 0))
    # E: the knight
    move(2, (-14, -18), (-8, -2), ((-10, -10, 0), (-10, -6, 0)))
    wait(10.6, (3, -4, 0))
    wait(10.68, (-2, -4, 0), lean=-8, how="out")
    wait(11.0, (4, -4, 2))
    wait(11.9, (2, -8, 0))
    # G: the queen
    move(3, (-19, -25), (-16, 0), ((-2, -8, 0), (2, -4, 0)))
    # I: one finger
    wait(H + 0.55, (2, 0, 0))
    wait(I + 0.3, (3, 0, 0))
    king = small(KING)
    head = lambda dx, dz, up=0.0: ("at", (king[0] + dx, TOP + 0.74 + up, king[2] + dz), (-0.2, -0.3, -0.93))  # noqa: E731
    sit(I + 0.62, "smooth", -10, 2, 0, (-6, 4, 0), right=head(0.95, 0.7, 0.25), left=edge_l)
    sit(TIP - 0.18, "smooth", -14, 8, 0, (-3, -2, 0), right=head(0.82, 0.12), left=edge_l)
    sit(TIP, "smooth", -16, 10, 0, (2, -4, 0), right=head(0.68, 0.0), left=edge_l)
    sit(TIP + 0.2, "smooth", -14, 8, 0, (5, -4, 0), right=head(0.95, 0.15, 0.08), left=edge_l)
    wait(JJ, (6, 0, 4))
    sit(17.0, "smooth", 2, 0, 0, (4, 0, 0), right=J((44, 0, 4)), left=J((44, 0, -4)))
    sit(LENGTH, "smooth", 3, 0, 0, (5, 0, 0), right=J((44, 0, 4)), left=J((44, 0, -4)))
    alive(m, 0.3, seed=5, t0=0.0, t1=LENGTH)
    return m


def foe():
    m = Motion("WinCheckmate_foe", LENGTH, note="Checkmate: the one who sat opposite.")
    sit, up = sitter(m, FOE), stander(m, FOE)
    r = ("own", (0.75, TOP + 0.52, -1.35), (-0.3, -0.35, -0.88))
    le = ("own", (-0.75, TOP + 0.52, -1.35), (0.3, -0.35, -0.88))
    fold = ("own", (-0.2, 3.35, -1.0), (-0.88, 0.1, -0.4))
    fold2 = ("own", (0.25, 3.15, -1.0), (0.88, 0.1, -0.4))
    # A, B: sure of themself, arms folded; the floor starts to shake; the head follows it up
    sit(0.0, "smooth", 2, 0, 0, (0, 0, 4), right=fold, left=fold2)
    sit(2.4, "smooth", 2, 0, 0, (-4, 0, 4), right=fold, left=fold2)
    sit(3.0, "smooth", 1, 0, 0, (2, 0, 0), right=fold, left=fold2)
    # (it comes along +x: their left as they face +z)
    sit(3.35, "out", 0, -6, 0, (10, 28, 0), right=r, left=le)
    sit(4.3, "smooth", 1, 8, 0, (22, 52, 0), right=r, left=le)
    sit(4.72, "in", 2, 14, 0, (26, 62, 0), right=r, left=le)
    sit(5.3, "smooth", 3, 14, 0, (28, 62, 0), right=r, left=le)
    # C: down it, and back to the one opposite
    sit(5.75, "smooth", 3, 10, 0, (24, 34, 0), right=r, left=le)
    sit(6.2, "smooth", 0, 2, 0, (4, 12, 0), right=r, left=le)
    sit(6.55, "smooth", -3, 0, 0, (2, 0, 0), right=r, left=le)
    sit(7.2, "smooth", -4, 0, 0, (-6, 4, 0), right=r, left=le)
    # D: the other side
    sit(7.5, "out", 0, -8, 0, (8, -30, 0), right=r, left=le)
    sit(8.7, "smooth", 3, -14, 0, (24, -64, 0), right=r, left=le)
    sit(9.2, "smooth", 2, -10, 0, (20, -50, 0), right=r, left=le)
    sit(9.8, "smooth", -4, 2, 0, (0, 6, 0), right=r, left=le)
    sit(10.3, "smooth", -4, 2, 0, (6, 10, 0), right=r, left=le)
    sit(10.58, "smooth", -2, 4, 0, (18, 24, 0), right=r, left=le)
    # F: up, and away from it
    guard = ("own", (0.1, 4.6, -1.2), (-0.5, 0.7, -0.5))
    up(UP + 0.08, "out", 16, 14, 0, (8, 26, 0), right=J((96, 0, -8)), left=J((118, 0, 26)), step=14)
    up(11.1, "smooth", 10, 10, 0, (10, 30, 0), right=J((70, 0, 0)), left=J((92, 0, 16)), step=-12)
    up(11.5, "smooth", 4, -6, 0, (4, -20, 0), right=J((40, 0, 14)), left=J((50, 0, -12)), step=10)
    up(11.95, "smooth", 0, 10, 0, (2, 36, 0), right=J((30, 0, 16)), left=J((30, 0, -16)), step=4)
    up(RUN + 0.1, "smooth", -14, 0, 0, (8, 4, 0), right=J((20, 0, 8)), left=J((20, 0, -8)))
    up(STOP - 0.2, "smooth", -18, 0, 0, (14, 0, 0), right=J((20, 0, 8)), left=J((20, 0, -8)))
    # H: into it with both hands
    up(STOP, "out", -2, 0, 0, (10, 0, 0), right=J((104, 0, 10)), left=J((104, 0, -10)), step=16)
    up(STOP + 0.22, "smooth", 10, 0, 0, (16, 0, 0), right=J((112, 0, 14)), left=J((112, 0, -14)), step=-14)
    up(14.6, "smooth", 4, 0, 0, (30, 0, 0), right=J((60, 0, 12)), left=J((60, 0, -12)), step=6)
    up(16.35, "smooth", 2, 0, 0, (32, 0, 0), right=J((12, 0, 12)), left=J((12, 0, -12)))
    # J: down with the king
    knees = lambda t, how, lean, head, arms: m.key(  # noqa: E731
        t, how, floor=True, root=(lean, 0, 0), neck=(head, 0, 0), rHip=J((-84 - (lean + 8), 0, 3), (0, 0.15, 0.3)), lHip=J((-84 - (lean + 8), 0, -3), (0, 0.15, 0.3)),
        rShoulder=J((arms, 0, 6)), lShoulder=J((arms, 0, -6)))
    knees(16.78, "in", -8, 8, 24)
    knees(17.1, "smooth", -18, -30, 20)
    knees(LENGTH, "smooth", -24, -38, 26)
    walking(m, UP + 0.1, 11.45, blend=0.1, speed=3.0, arms=0)
    walking(m, RUN, STOP - 0.1, blend=0.1, speed=9.0, arms=1.0)
    alive(m, 0.45, seed=9, t0=0.0, t1=LENGTH)
    return m


def shiver(t):
    """What the blows and the grinding do to what stands on the table: (up, a lean)."""
    up, lean = 0.0, 0.0
    for t0, a in LANDS:
        d = t - t0
        if 0 <= d < 0.5:
            up += 0.09 * a * math.exp(-7 * d) * abs(math.sin(16 * d))
            lean += 5 * a * math.exp(-7 * d) * math.sin(21 * d)
    return up, lean


def swing(t):
    """The lamp: how far it hangs out of true, in degrees (along x, along z)."""
    x, z = 0.5 * math.sin(1.1 * t), 0.35 * math.sin(0.83 * t + 1)
    for (t0, a), way in zip(LANDS, ((-0.6, 0.7), (0.7, -0.5), (1.0, 0.45), (-0.3, -1.0))):
        d = t - t0
        if d > 0:
            s = 3.4 * a * math.exp(-0.55 * d) * math.sin(2.7 * d)
            x += s * way[0]
            z += s * way[1]
    return x, z


def lamp_at(t):
    """(the lamp's middle, its turn) at t: it hangs from HANG over its mouth."""
    ax, az = swing(t)
    r = posekit.rx(az) @ posekit.rz(ax)
    pin = np.array([0.0, LAMP_Y + HANG, TABLE])
    return pin + r @ np.array([0.0, -HANG / 2, 0.0]), (az, 0.0, ax)


def things(shot):
    shot.prop("DuelTable").at(0.0, w(0, 0, TABLE), (0, 0, 0))
    shot.prop("WriterChair").at(0.0, w(0, 0, STAR_Z + 0.12), (0, 0, 0))
    chair = shot.prop("WriterChair")
    chair.at(0.0, w(0, 0, FOE_Z - 0.12), (0, 180, 0), "linear").at(UP - 0.12, w(0, 0, FOE_Z - 0.12), (0, 180, 0), "linear")
    # (over its back feet: its foot's middle swings about them)
    for k in range(1, 9):
        u = k / 8
        a = 90 * u * u
        pivot = np.array([0.0, 0.0, FOE_Z - 0.12 - 1.06])
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        mid = pivot + np.array([0.0, 1.06 * s_, 1.06 * c]) + np.array([0.0, 0.0, -0.5 * u])
        chair.at(UP - 0.12 + 0.5 * u, w(*mid), (a, 180, 0), "linear")
    chair.at(LENGTH, w(*mid), (90, 180, 0), "linear")
    lamp = shot.prop("DuelLamp")
    for k in range(int(LENGTH / 0.1) + 1):
        at, rot = lamp_at(0.1 * k)
        lamp.at(round(0.1 * k, 3), w(*at), rot, "linear")
    times = sorted({0.0, LENGTH, *(round(t0 + 0.04 * k, 3) for t0, _ in LANDS for k in range(0, 13))})

    def standing(kind, at, moves=None):
        """One on the table: it jumps at every blow; a moved one is where the hand has it."""
        piece = shot.prop("Duel" + kind, scale=SMALL)
        yaw = 180 if kind == "KnightB" else 0
        ts = set(times)
        if moves:
            ts |= {round(moves[1][0] + (moves[1][1] - moves[1][0]) * k / 14, 3) for k in range(15)}
        for t in sorted(ts):
            p, up, lean = np.array(at, float), *shiver(t)
            if moves:
                q, (t0, t1), how = moves
                u = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
                p = p + (q - p) * ease(u)
                up += (0.5 * math.sin(math.pi * u) if how == "drop" else 0.0)
            piece.at(t, w(p[0], p[1] + up, p[2]), (lean * (1 if p[0] > 0 else -1), yaw, lean * 0.6), "linear")

    for kind, at in STILL:
        standing(kind, small(at))
        shot.prop("Duel" + kind, scale=BIG).at(0.0, w(at[0], 0, at[1]), (0, 180 if kind == "KnightB" else 0, 0))
    for kind, a, b, hand, giant, how in MOVES:
        standing(kind, small(a), (small(b), hand, how))
        big = shot.prop("Duel" + kind, scale=BIG)
        yaw = 62 if kind == "KnightW" else 0
        big.at(0.0, w(a[0], 0, a[1]), (0, yaw, 0), "linear")
        t0, t1 = giant
        if how == "drop":
            big.at(t0 - 0.02, w(a[0], 0, a[1]), (0, yaw, 0), "linear").at(t0, w(b[0], 36, b[1]), (0, yaw, 0), "linear")
            big.at(t1, w(b[0], 0, b[1]), (0, yaw, 0), "in")
            big.at(t1 + 0.07, w(b[0], 0.22, b[1]), (1.6, yaw, 0), "out").at(t1 + 0.16, w(b[0], 0, b[1]), (0, yaw, 0), "in")
        else:
            big.at(t0, w(a[0], 0, a[1]), (0, yaw, 0), "linear")
            for k in range(1, 13):
                u = k / 12
                f = u * u * (1.9 - 0.9 * u) if kind != "QueenW" else u ** 1.6
                x, z = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                rock = 0.7 * math.sin(k * 2.3) * (1 - 0.4 * u)
                big.at(t0 + (t1 - t0) * u, w(x, 0, z), (rock, yaw, rock * 0.6), "linear")
            big.at(t1 + 0.09, w(b[0], 0, b[1]), (0, yaw, 0), "out")
        big.at(LENGTH, w(b[0], 0, b[1]), (0, yaw, 0), "linear")
    # the little king: over, towards the star (a bow: the other way stands its own pawn), a roll
    king = shot.prop("DuelKingB", scale=SMALL)
    k0 = small(KING)
    foot = 0.45 * SMALL
    for t in times:
        if t < TIP:
            up, lean = shiver(t)
            king.at(t, w(k0[0], k0[1] + up, k0[2]), (lean, 0, lean), "linear")
    king.at(TIP - 0.01, w(*k0), (0, 0, 0), "linear")
    for k in range(1, 9):
        a = 88 * (k / 8) ** 2
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        king.at(TIP + 0.42 * k / 8, w(k0[0], k0[1] + foot * s_, k0[2] + foot - foot * c), (a, 0, 0), "linear")
    for t, turn in ((TIP + 0.62, 16), (TIP + 0.9, -9), (TIP + 1.15, 4), (LENGTH, 0)):
        king.at(t, w(k0[0], k0[1] + foot, k0[2] + foot), (88, turn, 0), "smooth")


def make():
    shot = Shot("WinCheckmate", "Sets", LENGTH, note="A shop win: every move on the little board moves a giant one in the dark.")
    shot.room = (OX - 39, OZ - 57, OX + 39, OZ + 35, 47)
    m, f = victim(), foe()
    m.build()
    f.build()
    me = shot.actor("victim", m)
    me.path = InSet(STAR)
    him = shot.actor("agent:1", f)
    him.path = InSet(FOE)
    things(shot)
    shot.lamp_at = lamp_at

    dolly = framing.dolly
    shot.subjects.append((0.0, LENGTH, None, True))
    dolly(shot, 0.0, B, w(-1.75, 4.45, -7.35), w(-1.4, 4.3, -7.0), w(0.25, 3.5, -4.3), w(0.2, 3.5, -4.5), fov0=56, fov1=52, shake=0.15, seed=1)
    dolly(shot, B, C, w(-5.8, 4.6, -16.0), w(-5.5, 4.5, -15.2), w(2.4, 5.2, -4.5), w(3.4, 5.6, -5.0), fov0=56, fov1=56, shake=0.3, seed=2)
    dolly(shot, C, D, w(1.0, 4.4, -5.3), w(0.85, 4.35, -5.5), w(0.05, 4.65, -8.7), w(0.05, 4.5, -8.7), fov0=48, fov1=44, shake=0.25, seed=3)
    dolly(shot, D, E, w(5.6, 1.3, -14.4), w(5.3, 1.3, -13.8), w(-2.8, 4.9, -5.6), w(-3.6, 5.0, -7.6), fov0=60, fov1=58, shake=0.4, seed=4)
    dolly(shot, E, F, w(2.9, 4.3, -7.9), w(2.7, 4.2, -7.6), w(0.5, 3.35, -5.2), w(0.4, 3.35, -5.3), fov0=38, fov1=36, shake=0.15, seed=5)
    dolly(shot, F, G, w(-5.7, 3.0, -6.5), w(-5.4, 3.0, -6.8), w(4.0, 5.4, -6.3), w(4.0, 4.6, -7.4), fov0=66, fov1=62, shake=0.5, seed=6)
    dolly(shot, G, H, w(-1.9, 4.4, -4.6), w(-1.6, 4.35, -4.9), w(1.7, 3.6, -9.4), w(1.9, 3.7, -9.6), fov0=56, fov1=50, shake=0.3, seed=7)
    dolly(shot, H, I, w(3.6, 2.6, -27.0), w(3.4, 2.7, -26.0), w(2.8, 4.6, -14.0), w(2.8, 5.0, -16.0), fov0=44, fov1=44, shake=0.4, seed=8)
    dolly(shot, I, JJ, w(-1.6, 4.3, -8.4), w(-1.5, 4.9, -8.9), w(0.0, 3.75, -4.6), w(-0.05, 3.35, -4.9), fov0=46, fov1=48, shake=0.12, seed=9)
    dolly(shot, JJ, LENGTH, w(2.2, 17.0, 4.0), w(3.6, 31.0, 5.0), w(1.4, 0.5, -10.2), w(1.2, 0.0, -11.0), fov0=48, fov1=48, shake=0.2, seed=10)

    shot.grade = (0.0, 0.0, 0.0, (255, 253, 248))
    moon, warm, amber, red = (150, 178, 236), (255, 206, 146), (255, 170, 92), (255, 66, 58)
    # (set in the game, 2026-12-24: a third of what looks right in the stills; ivory burns out first)
    # the giants, out of the dark: the moon on one side of them
    for x, y, z, aim, b in ((-20, 17, 8, (-9, 6, -4), 0.95), (22, 17, 2, (9, 6, -6), 0.85), (6, 20, -40, (1, 4, -15), 0.95), (-4, 18, 22, (0, 6, 6), 0.75)):
        shot.light("spot", w(x, y, z), w(*aim), color=moon, brightness=b, range=46, angle=70, shadows=False)
    # the board throws the lamp back up at the faces; and into the ring
    shot.light("point", w(0, 4.4, TABLE), color=warm, brightness=0.28, range=9, shadows=False)
    shot.light("point", w(1.5, 6.5, -10.5), color=warm, brightness=0.24, range=15, shadows=False)
    # the bowls at the columns' feet; the banners
    for x in (-28.4, 28.4):
        for z in (28, 15, 2, -24):
            shot.light("spot", w(x, 1.3, z), w(x * 1.06, 20, z), color=amber, brightness=2.4, range=34, angle=95, shadows=False)
    for x in (-19, 0, 19):
        shot.light("spot", w(x, 4.0, 27), w(x, 22, 35.4), color=red, brightness=1.5, range=32, angle=80, shadows=False)
    for x in (-16, 16):
        shot.light("spot", w(x, 6.0, -49), w(x, 24, -57.4), color=red, brightness=1.4, range=30, angle=70, shadows=False)
    for t0, a in LANDS:
        shot.event(t0, "fx", name="shake", strength=0.35 * a, dur=0.4)
    shot.event(MOVES[0][4][0], "fx", name="shake", strength=0.1, dur=1.8)
    shot.event(MOVES[1][4][0], "fx", name="shake", strength=0.1, dur=1.4)
    return shot


shot = make()
