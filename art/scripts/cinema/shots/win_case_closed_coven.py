"""Case Closed for the Coven (WinCuts.caseClosedCoven: src/client/Presentation/SceneDeaths/WinCaseClosedCoven.luau). Plan 07
(docs/handoff/plans-2026-11-30), the stories: 07-stories-2026-12-23.md. Reference: art/refs/cinema/WinCaseClosedCoven.toml.

What it is about: every string on the board leads to one photo, and it is theirs. They swap it, and politely hold the door
while the whole office runs out to arrest the wrong person.

A 0.0-2.9     Night. A photo in the middle of the board, and beside it the same face. Steps outside; a look over the shoulder.
B 2.9-5.3     Theirs comes down, another goes up.
C 5.3-6.9     The new face, with every string still on it. A thumb sets it straight.
D 6.9-9.0     The light is on. From the board: the whole office staring up at us; at the back, them, staring too.
E 9.0-10.4    A finger at the door. It is already being opened for them.
F 10.4-13.2   From the corridor: out they pour, past somebody bowing beside an open door.
G 13.2-15.2   The last one turns back to shake their hand.
H 15.2-18.4   The door shut, alone: their own photo beside their own face. The switch.

The office (maps/venues/sets/office.py): the board on its north wall, the double door in the south one, the corridor beyond."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import framing
from cinema.acting import alive, facing, walking
from cinema.shot import Shot, Track
from cinema.shots.win_case_closed import STAR_IN_SET, ease, poser, w, world
from maps.venues.sets.plan import OFFICE
from motion import Motion

LENGTH = 18.4
B, C, D, E, F, G, H = 2.9, 5.3, 6.9, 9.0, 10.4, 13.2, 15.2
OFF, UP, SET = 3.62, 4.95, 6.3  # the old photo leaves the board, the new one is on it, and straight
OPEN = 9.12
SHAKE = 13.95
CLICK = 17.7
OX, OZ = OFFICE
BOARD = (0.0, 5.75, -7.75)
SPOT = np.array([0.35, 5.57, -7.53])  # (its card flat on the cork, its pin on the knot of the strings)
FACE = BOARD[2] + 0.42
HINGE = ((2.62, 8.0), (7.98, 8.0))
HOLD = (3.05, 6.3)  # beside the open leaf
BACK = (3.95, 6.85)  # against the shut one
SWITCH = (1.9, 4.42, 7.6)
AGENTS = ((0.35, -3.9), (-2.95, -3.3), (3.85, -3.7), (-1.75, -0.9), (2.25, -0.6))
LANE = 6.25
SPEED = 11.5
AT_DOOR = (11.32, 12.2, 10.88, 11.76, 10.44)  # when each of them is in the doorway
AT = sorted(AT_DOOR)
GO = tuple(t - (math.hypot(LANE - 1.45 - x, 3.2 - z) + math.hypot(1.45, 2.8)) / SPEED for t, (x, z) in zip(AT_DOOR, AGENTS))


def star_path():
    p = Track(LENGTH)
    k = lambda t, x, z, yaw, how="linear": p.key(t, (x, 0, z), yaw, how)  # noqa: E731
    k(0.0, -1.1, -5.95, -12)
    k(C - 0.01, -1.1, -5.95, -10)
    k(C, -2.0, -5.75, -20)
    k(D - 0.01, -2.0, -5.75, -20)
    k(D, 4.75, 1.5, 30)
    k(E - 0.01, 4.75, 1.5, 30)
    k(E, 3.9, 5.2, -168)
    k(OPEN + 0.08, 3.9, 5.2, -168)
    k(OPEN + 0.6, *HOLD, -122, "smooth")
    k(G - 0.01, *HOLD, -122)
    k(G, *HOLD, -112)
    k(H - 0.01, *HOLD, -112)
    k(H, *BACK, 6)
    k(LENGTH, *BACK, 6)
    return p


STAR = star_path()


def agent_path(i):
    """Looking at the board; then out of the door, along the corridor; the last one comes back to it."""
    p = Track(LENGTH)
    x, z = AGENTS[i]
    p.key(0.0, (x, 0, z), 0.0, "linear")
    t = GO[i]
    p.key(t - 0.3, (x, 0, z), 0.0, "linear")
    points = [(x, z), (LANE - 1.45, 3.2), (LANE, 6.0), (LANE, 9.7), (LANE + 1.9, 11.2), (16.4, 11.2)]
    first = facing(points[0], points[1])
    first = first if first <= 0 else first - 360
    p.key(t, (x, 0, z), first * 0.8, "smooth")
    for a, b, c in zip(points, points[1:], [*points[2:], None]):
        t += math.hypot(b[0] - a[0], b[1] - a[1]) / SPEED
        yaw = facing(a, b)
        if c:
            yaw = (yaw + facing(b, c)) / 2 if abs(yaw - facing(b, c)) < 180 else yaw
        yaw = yaw if yaw <= 0 else yaw - 360
        p.key(t, (b[0], 0, b[1]), yaw, "linear")
    if i == LAST:
        # (back in the doorway, a hand out)
        p.key(G - 0.01, (16.4, 0, 11.2), -90, "linear")
        p.key(G, (6.6, 0, 7.5), 60, "linear")
        p.key(G + 0.4, (5.95, 0, 6.35), 72, "out")
        p.key(H - 0.62, (5.95, 0, 6.35), 72, "linear")
        p.key(H - 0.3, (6.0, 0, 6.6), 168, "smooth")
        p.key(H, (6.3, 0, 8.8), 182, "linear")
    p.key(LENGTH, p.value(H)[:3], p.value(H)[3], "linear")
    return p


LAST = 1
PATHS = [agent_path(i) for i in range(len(AGENTS))]


def hand(m, path, t, part="Right Arm", along=0.9):
    pose, off = m.sample(min(max(t, 0.0), LENGTH))
    v = path.value(t)
    return world((part, along), {j: J(q[:3], q[3:]) for j, q in pose.items()}, tuple(off), (v[0], v[2]), v[3])


def victim():
    m = Motion("WinCaseClosedCoven_victim", LENGTH, note="Case Closed for the Coven: a photo swapped, a door held.")
    pose = poser(m, STAR)
    low = J((14, 0, -9))
    # A: hands behind their back, at an exhibition of themself. Steps: a look over the shoulder. Back to it
    back = (J((-24, 0, -20)), J((-24, 0, 20)))
    pose(0.0, "smooth", -4, 0, 0, (10, -38, 0), step=4, right=back[0], left=back[1])
    pose(0.7, "smooth", -5, 0, 0, (11, -38, 7), step=4, right=back[0], left=back[1])
    pose(1.12, "smooth", -5, 0, 0, (11, -36, 8), step=4, right=back[0], left=back[1])
    pose(1.32, "out", -3, -22, 0, (3, -66, 0), step=4, right=J((-10, 0, -4)), left=back[1])
    pose(2.1, "smooth", -3, -24, 0, (2, -68, 0), step=4, right=J((-8, 0, -4)), left=back[1])
    pose(2.45, "smooth", -5, -4, 0, (9, -40, 4), step=4, right=J((40, 0, 10)), left=low)
    pose(B - 0.01, "smooth", -6, -2, 0, (10, -38, 4), step=4, right=J((92, 0, 10)), left=low)
    # B: off with the one, up with the other
    edge = SPOT + np.array([0.2, -0.98, 0.26])
    take = lambda dx, dy, dz: ("at", tuple(edge + (dx, dy, dz)), (0.12, 0.3, -0.94))  # noqa: E731
    pose(B, "smooth", -7, 4, 0, (8, -38, 0), step=5, right=J((96, 0, 10)), left=low)
    pose(3.25, "smooth", -9, 6, 0, (7, -38, 0), step=5, right=take(0, 0, 0.03), left=low)
    pose(OFF - 0.04, "smooth", -9, 6, 0, (6, -38, -3), step=5, right=take(0, 0, 0.0), left=J((22, 0, -12)))
    pose(OFF + 0.14, "out", -5, -4, 0, (2, -40, -3), step=5, right=take(0.3, -0.25, 0.62), left=J((30, 0, -14)))
    pose(4.15, "smooth", -5, -10, 0, (-12, 2, 0), step=5, right=J((34, 0, 22)), left=("at", (-1.9, 3.5, -7.0), (-0.1, -0.2, -0.97)))
    put = SPOT + np.array([-0.62, -0.42, 0.32])
    lay = lambda dx, dy, dz: ("at", tuple(put + (dx, dy, dz)), (0.35, 0.3, -0.88))  # noqa: E731
    pose(4.62, "smooth", -7, -12, 0, (4, -36, 0), step=5, right=J((18, 0, 16)), left=lay(-0.25, -0.3, 0.5))
    pose(UP, "in", -10, -14, 0, (8, -38, 0), step=5, right=J((12, 0, 12)), left=lay(0, 0, 0))
    pose(UP + 0.1, "out", -9, -13, 0, (7, -38, 0), step=5, right=J((12, 0, 12)), left=lay(0, 0, 0.02))
    pose(C - 0.01, "smooth", -8, -11, 0, (8, -38, 6), step=5, right=J((10, 0, 12)), left=lay(-0.1, -0.05, 0.12))
    # C: only the hand is in it
    pose(C, "smooth", -7, -14, 0, (6, -30, 0), step=5, right=low, left=lay(-0.3, -0.35, 0.55))
    pose(5.75, "smooth", -8, -16, 0, (6, -30, 0), step=5, right=low, left=lay(-0.02, -0.18, 0.04))
    pose(5.95, "smooth", -8, -16, 0, (6, -30, 0), step=5, right=low, left=lay(-0.02, -0.18, 0.0))
    pose(SET, "smooth", -8, -16, 0, (6, -30, 0), step=5, right=low, left=lay(0.02, 0.02, 0.0))
    pose(6.45, "smooth", -8, -16, 0, (6, -30, 0), step=5, right=low, left=lay(0.0, 0.0, 0.08))
    pose(D - 0.01, "smooth", -6, -12, 0, (6, -30, 0), step=5, right=low, left=lay(-0.6, -0.9, 0.9))
    # D: as shocked as anybody
    chin = ("own", (0.2, 4.05, -0.98), (-0.7, 0.62, -0.35))
    fold = ("own", (0.3, 3.3, -0.95), (0.9, 0.1, -0.4))
    pose(D, "smooth", -2, 0, 0, (6, 0, 0), right=chin, left=fold)
    pose(7.75, "smooth", -2, 0, 0, (6, 0, 0), right=chin, left=fold)
    pose(7.98, "smooth", -9, 0, 0, (10, 0, 6), right=chin, left=fold)
    pose(8.5, "smooth", -9, 0, 0, (10, 0, 7), right=chin, left=fold)
    pose(8.72, "out", -2, -8, 0, (2, -40, 0), right=J((20, 0, 10)), left=fold)
    pose(E - 0.01, "smooth", -2, -10, 0, (2, -44, 0), right=J((14, 0, 10)), left=J((20, 0, -10)))
    # E: the door, please
    pull = ("at", (5.0, 3.7, 7.35), (0.35, -0.1, 0.93))
    pose(E, "smooth", -8, 0, 0, (0, 0, 0), step=5, right=J((14, 0, 8)), left=pull)
    pose(OPEN, "smooth", -9, 4, 0, (0, 0, 0), step=5, right=J((14, 0, 8)), left=pull)
    leaf = ("at", (2.86, 4.1, 7.15), (-0.55, 0.05, 0.83))
    waist = ("own", (0.35, 2.75, -0.98), (0.9, -0.12, -0.25))
    pose(OPEN + 0.3, "smooth", -2, 6, 0, (0, 30, 0), right=J((24, 0, 16)), left=J((60, 0, -24)))
    pose(OPEN + 0.62, "out", -4, 0, 0, (4, 0, 0), right=leaf, left=J((30, 0, -20)))
    bow = lambda t, how, lean, neck, turn=0: pose(t, how, lean, 0, 0, (neck, turn, 0), right=leaf, left=waist)  # noqa: E731
    bow(9.95, "smooth", -8, 0)
    bow(F - 0.01, "smooth", -14, 4)
    # F: a small bow, and a nod for each of them, the eyes after them
    bow(F, "smooth", -14, 6, 10)
    for k, t in enumerate(AT):
        bow(t - 0.12, "smooth", -7, 5, 22)
        bow(t + 0.1, "smooth", -17, -2, 6)
        bow(t + 0.3, "smooth", -8, 8, -24)
    pose(12.85, "smooth", -3, 0, 0, (4, -30, 0), right=leaf, left=J((8, 0, -12)))
    pose(G - 0.01, "smooth", -3, 0, 0, (4, -34, 0), right=J((16, 0, 14)), left=J((4, 0, -12)))
    # G: oh. Of course
    pose(G, "smooth", 1, 0, 0, (2, 0, 0), right=J((16, 0, 14)), left=J((4, 0, -12)))
    pose(13.5, "smooth", 3, 0, 0, (4, 0, 0), right=J((22, 0, 12)), left=J((4, 0, -12)))
    mid = np.array([4.62, 3.7, 6.5])
    for t, dy in ((13.78, 0.0), (SHAKE, 0.16), (14.1, -0.12), (14.25, 0.14), (14.4, -0.08), (14.52, 0.0)):
        pose(t, "smooth", -8, 0, 0, (4, 0, 5), right=("at", tuple(mid + (0, dy, 0)), (0.95, 0.05, 0.05)), left=J((6, 0, -12)))
    pose(14.78, "smooth", -4, 0, 0, (2, -10, 0), right=J((30, 0, 10)), left=J((4, 0, -10)))
    pose(H - 0.01, "smooth", -3, 0, 0, (2, -40, 0), right=J((118, 0, 34)), left=J((4, 0, -10)))
    # H: the leaves shut behind them; the photo up beside the face; the same tilt; the switch
    press = J((-14, 0, -14))
    up = ("own", (1.42, 4.2, -1.12), (0.18, 0.72, -0.6))
    side = ("own", (1.3, 4.3, -0.98), (0.1, 0.85, -0.45))
    pose(H, "smooth", 7, 0, 0, (4, 0, 0), step=-6, right=J((-14, 0, 14)), left=press)
    pose(15.55, "smooth", 4, 0, 0, (-4, 0, 0), step=-6, right=J((-14, 0, 14)), left=press)
    pose(15.95, "smooth", 2, 0, 0, (-6, -10, 0), step=-5, right=J((40, 0, 20)), left=press)
    pose(16.3, "smooth", 1, 0, 0, (0, -30, 0), step=-5, right=up, left=press)
    pose(16.75, "smooth", 1, 0, 0, (0, -32, 0), step=-5, right=up, left=press)
    pose(17.05, "smooth", 2, 0, 0, (3, 0, 10), step=-5, right=side, left=J((10, 0, -30)))
    touch = ("at", (SWITCH[0] + 0.05, SWITCH[1], SWITCH[2] - 0.1), (-0.75, 0.1, 0.65))
    pose(17.45, "smooth", 2, 4, 0, (4, 0, 12), step=-5, right=side, left=touch)
    pose(CLICK, "in", 2, 4, 0, (4, 0, 12), step=-5, right=side, left=("at", (SWITCH[0] + 0.05, SWITCH[1] - 0.06, SWITCH[2]), (-0.75, 0.1, 0.65)))
    pose(LENGTH, "smooth", 2, 3, 0, (4, 0, 12), step=-5, right=side, left=touch)
    alive(m, 0.4, seed=11, t0=0.0, t1=LENGTH)
    walking(m, OPEN + 0.12, OPEN + 0.55, blend=0.1, speed=3.4, arms=0)
    return m


def agent(i):
    m = Motion(f"WinCaseClosedCoven_agent{i + 1}", LENGTH, note="Case Closed for the Coven: one of the office.")
    pose = poser(m, PATHS[i])
    rng = np.random.default_rng(40 + i)
    j = lambda a: float(rng.uniform(-a, a))  # noqa: E731
    rest = [
        (("own", (0.2, 4.05, -0.98), (-0.7, 0.62, -0.35)), ("own", (0.3, 3.3, -0.95), (0.9, 0.1, -0.4))),
        (("own", (-0.35, 3.45, -0.98), (-0.9, 0.1, -0.35)), ("own", (0.35, 3.3, -0.92), (0.9, 0.1, -0.35))),
        (J((8, 0, 10)), J((8, 0, -10))),
        (J((-20, 0, -16)), J((-20, 0, 16))),
        (("own", (1.02, 2.7, -0.3), (-0.8, -0.3, 0.1)), J((8, 0, -10))),
    ][i]
    to = AGENTS[i]
    aim = math.degrees(math.atan2(-(SPOT[0] - to[0]), -(SPOT[2] - to[1])))
    pose(0.0, "linear", -2, 0, 0, (10, aim, 0), right=rest[0], left=rest[1])
    pose(7.35 + 0.05 * i, "smooth", -2, 0, 0, (10, aim, j(3)), right=rest[0], left=rest[1])
    # all of them a little closer to it at once
    pose(7.62 + 0.04 * i, "smooth", -9, 0, 0, (14, aim, j(5)), right=rest[0], left=rest[1])
    pose(8.15, "smooth", -9, 0, 0, (14, aim, j(5)), right=rest[0], left=rest[1])
    # each other; the one in front throws an arm at the door
    look = (150, -60, 70, -50, 55)[i]
    if i == 0:
        pose(8.42, "smooth", -3, -10, 0, (6, aim - 30, 0), right=J((60, 0, 20)), left=rest[1])
        for t in (8.62, 9.3):
            pose(t, "out" if t < 9 else "smooth", 0, -42, 0, (6, -60, 0), right=("at", (3.3, 5.0, -1.5), (0.55, 0.15, 0.8)), left=J((14, 0, -16)))
    else:
        pose(8.45 + 0.05 * i, "out", -2, look * 0.1, 0, (4, look, 0), right=rest[0], left=rest[1])
        pose(8.85 + 0.03 * i, "smooth", -2, 0, 0, (6, (-50, -40, 40, -40, 30)[i], 0), right=J((20, 0, 10)), left=J((20, 0, -10)))
    t = GO[i]
    pose(t - 0.2, "smooth", -4, -8, 0, (4, -20, 0), step=8, right=J((30, 0, 10)), left=J((24, 0, -10)))
    pose(t + 0.2, "smooth", -16, 0, 0, (10, 0, 0), right=J((24, 0, 8)), left=J((24, 0, -8)))
    end = t + 2.6
    pose(end, "smooth", -15, 0, 0, (10, 0, 0), right=J((24, 0, 8)), left=J((24, 0, -8)))
    walking(m, t + 0.05, end, blend=0.15, speed=SPEED, arms=1.0)
    if i == LAST:
        pose(G - 0.02, "linear", -15, 0, 0, (10, 0, 0), right=J((24, 0, 8)), left=J((24, 0, -8)))
        pose(G, "smooth", -8, 0, 0, (4, 6, 0), right=J((50, 0, 8)), left=J((14, 0, -12)))
        mid = np.array([4.62, 3.7, 6.62])
        for q, dy in ((13.72, 0.0), (SHAKE, 0.16), (14.1, -0.12), (14.25, 0.14), (14.4, -0.08), (14.52, 0.0)):
            pose(q, "smooth", -11, 0, 0, (-4 + 40 * dy, 0, 0), right=("at", tuple(mid + (0, dy, 0)), (-0.95, 0.05, -0.05)), left=J((14, 0, -16)))
        pose(14.68, "smooth", -4, -10, 0, (2, -20, 0), right=J((30, 0, 10)), left=J((10, 0, -10)))
        pose(H, "smooth", -14, 0, 0, (8, 0, 0), right=J((24, 0, 8)), left=J((24, 0, -8)))
        walking(m, G + 0.02, G + 0.36, blend=0.05, speed=4.0, arms=0.3)
        walking(m, H - 0.35, H, blend=0.1, speed=7.0, arms=0.8)
    pose(LENGTH, "linear", -4, 0, 0, (4, 0, 0))
    alive(m, 0.35, seed=20 + i, t0=0.0, t1=LENGTH)
    return m


def swung(which, a):
    """A leaf turned `a` degrees into the room: its middle and its yaw."""
    r = math.radians(a)
    s = 1 if which == 0 else -1
    x, z = HINGE[which]
    return (x + s * math.cos(r) * 1.33, 0.0, z - math.sin(r) * 1.33), (180 + a if which == 0 else -a)


def things(shot, m):
    shot.prop("CaseBoard").at(0.0, w(*BOARD), (0, 180, 0))
    shot.prop("StudyDesk").at(0.0, w(-5.3, 0, 2.4), (0, 0, 0))
    shot.prop("CaseFiles", scale=0.62).at(0.0, w(-6.4, 2.7, 2.3), (0, 10, 0))
    shot.prop("CaseFolder").at(0.0, w(-4.8, 2.7, 2.2), (0, -14, 0))
    shot.prop("BankerLamp").at(0.0, w(-3.6, 2.7, 2.8), (0, -20, 0))
    shot.prop("DeskPhone").at(0.0, w(-3.9, 2.7, 1.6), (0, 10, 0))
    # the doors
    turns = ([(0.0, 0), (OPEN, 0), (OPEN + 0.5, 92, "smooth"), (H - 0.01, 90), (H, 26), (H + 0.32, 0, "in")],
             [(0.0, 0), (OPEN + 0.08, 0), (OPEN + 0.62, 97, "smooth"), (H - 0.01, 97), (H, 22), (H + 0.3, 0, "in")])
    for k, keys in enumerate(turns):
        leaf = shot.prop("OfficeDoor")
        for a, b in zip(keys, [*keys[1:], None]):
            at, yaw = swung(k, a[1])
            leaf.at(a[0], w(*at), (0, yaw, 0), a[2] if len(a) > 2 else "linear")
            if b and abs(b[1] - a[1]) > 5 and b[0] - a[0] > 0.1:  # (round its hinge, not straight across)
                for u in (0.2, 0.4, 0.6, 0.8):
                    f = ease(u) if b[2] == "smooth" else u * u
                    at, yaw = swung(k, a[1] + (b[1] - a[1]) * f)
                    leaf.at(a[0] + (b[0] - a[0]) * u, w(*at), (0, yaw, 0), "linear")
        leaf.at(LENGTH, w(*swung(k, keys[-1][1])[0]), (0, swung(k, keys[-1][1])[1], 0), "linear")
    # their own photo (the first of the three): off the board, in the hand, down out of sight
    old = shot.prop("CasePhoto", show=(0.0, C))
    old.at(0.0, w(*SPOT), (0, 180, 2), "linear").at(OFF, w(*SPOT), (0, 180, 2), "linear")
    from0 = hand(m, STAR, OFF)
    for k in range(1, 21):
        t = round(OFF + 0.07 * k, 3)
        d = hand(m, STAR, t) - from0
        u = ease((t - OFF) / 0.7)
        p = SPOT + d + np.array([-0.1 * u, -0.45 * u, 0.12 * u])
        old.at(t, w(*p), (-24 * u, 180 - 34 * u, 2 + 8 * u), "linear")
    # the other one (the second): up from below, on, and straight
    new = shot.prop("CasePhoto", show=(4.05, LENGTH))
    on = hand(m, STAR, UP)
    for k in range(0, 14):
        t = round(4.05 + (UP - 4.05) * k / 13, 3)
        u = 1 - ease((t - 4.05) / (UP - 4.05))
        p = SPOT + (hand(m, STAR, t) - on) + np.array([0.1 * u, 0.1 * u, 0.0])
        p[2] = max(p[2], SPOT[2])
        new.at(t, w(*p), (-20 * u, 180 + 26 * u, 9 + 6 * u), "linear")
    for t, roll in ((UP + 0.01, 9), (5.98, 9), (SET, 0), (LENGTH, 0)):
        new.at(t, w(*SPOT), (0, 180, roll), "smooth")
    # and their own again (the third), beside their own face
    mine = shot.prop("CasePhoto", show=(15.75, LENGTH), scale=0.62)
    for k in range(int((LENGTH - 15.75) / 0.06) + 1):
        t = round(15.75 + 0.06 * k, 3)
        p = hand(m, STAR, t, along=1.0) + np.array([0.0, 0.5, -0.12])
        u = ease((t - 16.85) / 0.25)
        q = 1 - ease((t - 15.75) / 0.5)
        # (first turned to them, then to us)
        mine.at(t, w(*p), (10 - 30 * q, 6 + 34 * (1 - u), -4 + 10 * (1 - u)), "linear")


def make():
    shot = Shot("WinCaseClosedCoven", "Sets", LENGTH, note="A shop win: one photo swapped, and a door politely held.")
    shot.room = (OX - 8.0, OZ - 7.9, OX + 16.5, OZ + 13.6, 11.6)
    m = victim()
    m.build()
    me = shot.actor("victim", m)
    me.path = STAR_IN_SET(STAR)
    for i in range(len(AGENTS)):
        a = agent(i)
        a.build()
        end = AT_DOOR[i] + 0.95 if i != LAST else H
        who = shot.actor(f"agent:{i + 1}", a, extra=True, show=(D - 0.05, end))
        who.path = STAR_IN_SET(PATHS[i])
    things(shot, m)

    dolly = framing.dolly
    shot.subjects.append((0.0, LENGTH, None, True))
    # A: past the photo's side: it, and them
    dolly(shot, 0.0, B, w(2.75, 5.35, -3.9), w(2.35, 5.3, -4.15), w(-0.35, 5.05, -7.0), w(-0.35, 5.0, -7.0), fov0=43, fov1=40, shake=0.2, seed=1)
    # B: along the board
    dolly(shot, B, C, w(3.2, 5.9, -5.75), w(3.0, 5.85, -5.65), w(-0.4, 5.0, -6.6), w(-0.4, 5.05, -6.7), fov0=44, fov1=42, shake=0.25, seed=2)
    # C: the new face
    dolly(shot, C, D, w(0.75, 5.75, -4.55), w(0.6, 5.65, -5.0), w(0.3, 5.45, -7.7), w(0.33, 5.5, -7.7), fov0=40, fov1=38, shake=0.15, seed=3)
    # D: what the board sees
    dolly(shot, D, E, w(0.2, 6.6, -7.2), w(0.35, 6.5, -7.0), w(1.2, 3.9, -0.5), w(1.2, 4.0, -0.5), fov0=60, fov1=57, shake=0.15, seed=4)
    # E: across the room to the door
    dolly(shot, E, F, w(-5.4, 5.7, 5.0), w(-4.7, 5.5, 5.4), w(2.2, 3.7, 1.2), w(3.0, 3.7, 3.0), fov0=56, fov1=54, shake=0.35, seed=5)
    # F: from the corridor
    dolly(shot, F, G, w(4.9, 4.7, 13.2), w(4.5, 4.7, 12.6), w(4.75, 3.9, 6.0), w(4.2, 4.0, 6.0), fov0=54, fov1=48, shake=0.4, seed=6)
    # G: the two of them
    dolly(shot, G, H, w(5.0, 4.6, 12.7), w(4.95, 4.55, 12.2), w(4.6, 4.2, 6.4), w(4.6, 4.25, 6.4), fov0=40, fov1=38, shake=0.2, seed=7)
    # H: them, and them
    dolly(shot, H, LENGTH, w(4.7, 4.75, -0.6), w(4.55, 4.7, 0.9), w(3.9, 4.35, 6.8), w(4.1, 4.4, 6.8), fov0=36, fov1=33, shake=0.12, seed=8)

    shot.grade = (0.0, 0.0, 0.0, (255, 253, 248))
    warm, moon, bulb = (255, 236, 206), (160, 184, 236), (255, 214, 160)
    # night: the moon, the lamp left on, a breath from the board
    shot.light("spot", w(-7.6, 8.4, -1.0), w(0.4, 3.2, -6.2), color=moon, brightness=1.3, range=22, angle=64)
    shot.light("point", w(2.6, 6.4, -5.2), color=bulb, brightness=0.4, range=9, shadows=False, show=(0.0, D))
    shot.light("point", w(-3.6, 4.4, 2.6), color=bulb, brightness=0.25, range=9, shadows=False)
    # the light on: two pendants
    for x, z in ((0.0, -3.4), (2.6, 3.6)):
        shot.light("point", w(x, 9.8, z), color=warm, brightness=0.42, range=19, shadows=x == 0.0, show=(D, CLICK))
    # the corridor
    shot.light("point", w(6.0, 8.0, 10.9), color=warm, brightness=0.42, range=16, shadows=False, show=(OPEN, H + 0.3))
    # them, at the door
    shot.light("point", w(1.6, 6.2, 3.6), color=warm, brightness=0.24, range=8, shadows=False, show=(E, F))
    shot.light("point", w(5.0, 6.0, 9.6), color=warm, brightness=0.24, range=8, shadows=False, show=(F, H))
    # the face, to the end
    shot.light("point", w(4.4, 5.2, 3.4), color=warm, brightness=0.2, range=7, shadows=False, show=(H, CLICK))
    shot.light("spot", w(-2.4, 7.2, 1.0), w(4.0, 4.3, 6.8), color=moon, brightness=1.5, range=16, angle=40, shadows=False, show=(CLICK, LENGTH))
    shot.event(OPEN + 0.5, "fx", name="shake", strength=0.12, dur=0.25)
    return shot


shot = make()
