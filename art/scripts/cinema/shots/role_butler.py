"""The Butler's role cutscene (the briefing, seen only by the Butler), rebuilt from nothing on 2026-11-17 (item 4 of
docs/handoff/list-2026-11-16.md, step 1c of the animation plan). The line, kept as it was: "Is something the matter?
Hmm? ... What's wrong?" (voiceButler).

What the scene is about (art/refs/cinema/RoleButler.toml, after Watari in the anime, episode 6): the old servant sets
his tea tray straight with small exact movements in his pantry, carries it level and unhurried through the door into
the dark room of the one he serves, and, seeing the crouched shape among the screens so still and silent, asks
gently, with his hand flat on his chest and his head inclined, what is the matter. Nothing answers. The one big
physical action is the tray: taken up with exact hands, carried level on a still upper body, held through the
question. It is a quiet scene: slow held cameras, the warm pantry against the screens' cold glow, nothing sudden.

A  0.0-3.3   Low from the door's end of the pantry, creeping in: the old man at the counter, bent over the tray, a
             fist touching a cup straight, then upright with his hands joined at his belt, then both fists taking the
             tray's ends and lifting it, level, as he turns to go.
B  3.4-6.4   He comes towards us across the pantry with the tray, the camera drawing back before him to the door.
C  6.4-8.5   From the dark room, past the faceless one in the chair, to the lit door: he comes in with the tray and
             the question begins ("Is something the matter? Hmm? ...").
D  8.5-10.4  From the screens' side, close, a little below: he has stopped; on "What's wrong?" his left hand goes flat
             to his chest and his head inclines.
E  10.4-12.3 Wide from behind him, hardly moving: the faceless one does not answer; he looks to the screens; black.

The pantry (maps/venues/sets/ace.py, Sets scene space, origin x 258): x 251..265, z -6..6, the counter along the north
wall (its front at z -3.4, top 3.5), the trolley at (260, 1.5), the doorway in the west wall (z -2..2) and, 1 stud on,
Ace's door in the east wall of his room (x 228..250, z -9..9) with the armchair at (238, -1.8) facing the screens."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import footwork
from cinema.acting import beat, body_reach, facing, keep_arm, local_of, soft, walking
from cinema.shot import Shot
from emotes.kit import reach
from motion import Motion

NAME = "RoleButler"
PX = 258.0
TOP = 3.5
COUNTER = (PX + 0.5, -2.3)  # where he stands at the counter: his chest 0.6 from its edge, so his arms come down on it from above
TRAY_AT = (PX + 0.5, TOP, -4.1)  # the tray on the counter: its bottom middle
STOP = (246.0, 0.9)  # where he stops in the dark room, a respectful way from the chair
ACE = (238.0, 2.0, -1.6)  # the crouched shape in the chair (the root, on the cushion)
SEAT = 2.0
SPEED = 3.0  # a butler with a tray: slower than the game's walk (4), eased in and out
LEFT_COUNTER = 3.3  # he sets off from the counter

# The way: out along the counter, across the pantry and through the doorway, then a curve to the stop (never a pivot
# on the spot after it): the pantry's gap and Ace's door are 4 wide, he is 2.
IN_WAY = [COUNTER, (PX - 0.5, -1.6), (PX - 2.7, -0.7), (PX - 5.0, 0.0), (PX - 7.4, 0.0), (PX - 9.8, 0.0), STOP]
DOOR_X = PX - 7.0  # the pantry's gap is the line the question starts at


def travel(points, t0, speed, accel=0.6, decel=0.8, yaw_start=None, turn_start=1.0, yaw_end=None, turn_end=1.3):
    """A walk along a polyline: eased up to `speed` over `accel`, eased down over `decel`, the heading the path's own
    (smoothed over a stud either side), blended into `yaw_start` over the first `turn_start` seconds and into `yaw_end`
    over the last `turn_end` (the way role_ace.py walks the Butler, measured in the game 2026-11-15: a constant speed
    that began and stopped dead, and a pivot after it, were what read as off). Returns ([(t, x, z, yaw)] every 0.1 s, the
    time it ends, the distance covered)."""
    pts = [np.array(p, float) for p in points]
    seg = [float(np.linalg.norm(b_ - a_)) for a_, b_ in zip(pts, pts[1:])]
    total = sum(seg)
    d_acc, d_dec = speed * accel / 2, speed * decel / 2
    cruise = max(0.0, total - d_acc - d_dec)
    t_cruise = cruise / speed
    T = accel + t_cruise + decel

    def s_of(t):
        if t <= accel:
            return speed * t * t / (2 * accel)
        if t <= accel + t_cruise:
            return d_acc + speed * (t - accel)
        u = t - accel - t_cruise
        return min(total, d_acc + cruise + speed * u - speed * u * u / (2 * decel))

    def at(sd):
        sd = max(0.0, min(total, sd))
        for k, ln in enumerate(seg):
            if sd <= ln + 1e-9 or k == len(seg) - 1:
                u = sd / max(ln, 1e-9)
                return pts[k] + (pts[k + 1] - pts[k]) * min(1.0, u)
            sd -= ln
        return pts[-1]

    def wrap(a):
        return (a + 180.0) % 360.0 - 180.0

    def blend(a, b_, u):
        u = max(0.0, min(1.0, u))
        u = u * u * (3 - 2 * u)
        return a + wrap(b_ - a) * u

    out = []
    n = int(math.ceil(T / 0.1))
    for i in range(n + 1):
        t = min(i * 0.1, T)
        sd = s_of(t)
        pos = at(sd)
        d = at(sd + 1.0) - at(sd - 1.0)
        yaw = facing((0.0, 0.0), (float(d[0]), float(d[1]))) if np.linalg.norm(d) > 1e-6 else (out[-1][3] if out else 0.0)
        if yaw_start is not None:
            yaw = blend(yaw_start, yaw, t / turn_start)
        if yaw_end is not None:
            yaw = blend(yaw, yaw_end, 1.0 - (T - t) / turn_end)
        out.append((round(t0 + t, 3), float(pos[0]), float(pos[1]), yaw))
    return out, t0 + T, total


def time_at(walk, x):
    """When the walk's x first passes `x` (walking west)."""
    for (t0, x0, *_), (t1, x1, *_) in zip(walk, walk[1:]):
        if x0 >= x >= x1:
            return t0 + (t1 - t0) * (x0 - x) / max(1e-9, x0 - x1)
    return walk[-1][0]


WALK, WALK_END, _ = travel(IN_WAY, LEFT_COUNTER, SPEED, yaw_start=0.0, turn_start=1.5, yaw_end=facing(STOP, ACE[::2]), turn_end=1.8)
T_DOOR = time_at(WALK, DOOR_X)  # in the doorway
SAID = round(T_DOOR - 0.3, 2)  # the line starts as he reaches it
HAND_UP = round(SAID + 2.75, 2)  # "What's wrong?": he bows over the tray, his head to one side
LINE_END = SAID + 3.65
OLD_END = round(LINE_END + 2.4, 1)  # where the scene of 2026-11-17 went to black
# The end (longer: the owner's yes of 2026-12-22; its arms done again the same day): nothing answers, so he crosses to the low
# table, goes down on one knee and holds the tray out over it with both hands, his head bowed, and stays so. Black.
SPOT = (244.7, -2.05)  # where he kneels, at the table's corner
SPOT_YAW = facing((0.0, 0.0), (-0.766, -0.643))
WALK2, WALK2_END, _ = travel([STOP, (245.6, -0.5), SPOT], LINE_END + 1.7, 3.0, accel=0.5, decel=0.6, yaw_start=facing(STOP, ACE[::2]),
                             turn_start=0.8, yaw_end=SPOT_YAW, turn_end=0.8)
KNEEL = round(WALK2_END + 0.6, 2)  # down on one knee
OFFER = round(KNEEL + 0.7, 2)  # the tray held out
LENGTH = round(OFFER + 2.0, 1)

# Acting ---------------------------------------------------------------------------------------------

# (the fists are put on marks, never on guessed angles: body_reach for a mark in the room, reach for one on the body)
CHECKS = []  # (what, side, target, joints, values, offset): the lab's numbers


def put(t, side, joints, off, target, direction=None):
    arm = body_reach(side, joints, off, target, direction=direction)
    CHECKS.append((t, side, target, joints, arm, off))
    return arm


# The tray is held the one way an R6 body holds a tray: both arms straight out in front, a hand at each end of it, the tray
# level between them at the belt. (Done again 2026-12-22, the owner: "fix the butler's arms". The old marks were behind and
# above the tray, so the hands hung over it, went up beside his head as he turned, and the tray rode on one forearm that
# pointed at the ceiling.) The tray is a prop
# of its own that goes where the two hands go, always level (TRAY below), so the arms may lower it from the counter to the belt.
UPRIGHT = dict(root=(-1, 0, 0))
TRAY_LOCAL = (0.0, TOP, TRAY_AT[2] - COUNTER[1])  # the tray's bottom middle at the counter, in his frame (z negative: in front of him)
BENT = dict(root=(-11, 0, 0))  # over the counter
SIDES = (("rShoulder", 1), ("lShoulder", -1))
GRIP_X, GRIP_Y, GRIP_Z = 1.36, 0.54, -0.12  # each fist from the tray's bottom middle: round its end, its underside on the marble


def on_tray(what, body, up=0.0, out=0.0):
    return {key: put(what, side, body, (0, 0, 0), (side * (GRIP_X + out), TOP + GRIP_Y + up, TRAY_LOCAL[2] + GRIP_Z),
                     direction=(0.0, -0.22, -1.0)) for key, side in SIDES}


GRAB = on_tray("grab", BENT)
OVER = on_tray("over", BENT, up=0.3, out=0.2)


def held(what, body, y, z, offset=(0.0, 0.0, 0.0)):
    """Both arms with the tray between them: each fist at its end, `y` over the floor, `z` in front of him."""
    down = 4.5 + offset[1] - y
    return {key: put(what, side, body, offset, (side * GRIP_X, y, z), direction=(0.0, -down, z)) for key, side in SIDES}


LIFTED = held("lifted", dict(root=(-3, 0, 0)), 4.4, -1.4)  # (clear of the marble till he is past it)
CARRY = held("carry", UPRIGHT, 3.62, -1.3)
BREATH = held("breath", dict(root=(2, 0, 0)), 3.7, -1.22)
BOW = held("bow", dict(root=(-11, 0, 0)), 3.5, -1.55)

# At the counter: the left arm hanging straight down by the counter, the right hand on the cup at the tray's end.
REST_L = J((9, 0, 2), (0.0, 0.0, 0.0))
WIDE_L = J((-6, 0, -34), (0.0, 0.0, 0.0))  # (out to the side first, clear of the marble's edge)
ROUND_L = put("round", -1, dict(root=(-4, 0, 0)), (0, 0, 0), (-3.0, 4.35, -0.1), direction=(-0.95, -0.3, -0.05))  # out and up round the marble's edge
HOVER_R = put("hover", 1, BENT, (0, 0, 0), (0.95, TOP + 1.15, TRAY_LOCAL[2] + 0.1), direction=(-0.25, -0.1, -1.0))
TOUCH_R = put("touch", 1, BENT, (0, 0, 0), (0.95, TOP + 0.9, TRAY_LOCAL[2] + 0.1), direction=(-0.25, -0.2, -1.0))
NUDGE_R = put("nudge", 1, BENT, (0, 0, 0), (0.78, TOP + 0.9, TRAY_LOCAL[2] + 0.0), direction=(-0.35, -0.2, -1.0))

# On one knee: the body down by a stud, the right foot flat in front (the leg slid up, the R6 way), the left leg back on its toe.
KN_OFF = (0.0, -1.0, 0.0)
_kr = (-8, 0, 0)
_front, _slide = posekit.planted_slide(1, (0.5, 0.0, -0.5), _kr, KN_OFF)
KN = dict(root=_kr, rHip=J(_front, _slide), lHip=J((-50, 0, 0), (0.0, 0.1, 0.0)))
KN_TRAY = held("knee", KN, 2.65, -1.4, KN_OFF)
KN_OUT = held("offer", KN, 3.0, -1.95, KN_OFF)  # held out to the one in the chair

b = Motion("RoleButler_self", LENGTH, note="The Butler's role cutscene: the tray, the door, the question.")
# at the counter: bent over the tray, one arm at his side, the other setting a cup straight
b.key(0.0, root=(-10, 0, 0), neck=(-18, 4, 0), rShoulder=HOVER_R, lShoulder=REST_L)
b.key(0.7, root=(-11, 0, 0), neck=(-22, 6, 0), rShoulder=HOVER_R, lShoulder=REST_L)
b.key(1.05, root=(-11, 0, 0), neck=(-23, 6, 0), rShoulder=TOUCH_R, lShoulder=REST_L)  # the hand comes down on the cup
b.key(1.35, root=(-11, 0, 0), neck=(-23, 4, 0), rShoulder=NUDGE_R, lShoulder=REST_L)  # ... and turns it a little
b.key(1.45, root=(-10, 0, 0), neck=(-22, 4, 0), rShoulder=NUDGE_R, lShoulder=REST_L)
b.key(1.55, root=(-7, 0, 0), neck=(-20, 3, 0), rShoulder=HOVER_R, lShoulder=WIDE_L)
b.key(1.8, root=(-4, 0, 0), neck=(-18, 2, 0), rShoulder=HOVER_R, lShoulder=ROUND_L)
# a hand to each end of the tray, a look to the door while they lie there, then down to it again
b.key(2.05, root=(-9, 0, 0), neck=(-12, 8, 0), **OVER)
b.key(2.3, root=(-11, 0, 0), neck=(-6, 30, 0), **GRAB)
b.key(2.7, root=(-11, 0, 0), neck=(-6, 32, 0), **GRAB)
b.key(3.05, root=(-11, 0, 0), neck=(-16, 0, 0), **GRAB)
# the tray lifted, level, and carried in both hands
b.key(3.55, root=(-3, 0, 0), neck=(-5, 0, 0), **LIFTED)
b.key(4.8, root=(-2, 0, 0), neck=(-4, 0, 0), **LIFTED)
b.key(5.6, root=(-1, 0, 0), neck=(-4, 0, 0), **CARRY)
b.key(HAND_UP - 0.7, root=(-1, 0, 0), neck=(-3, 0, 0), **CARRY)
b.key(HAND_UP - 0.25, root=(2, 0, 0), neck=(2, 0, 0), **BREATH)  # a breath drawn
b.key(HAND_UP + 0.35, root=(-11, 0, 0), neck=(4, 0, 13), **BOW)  # on "What's wrong?": a bow over the tray, the head to one side
b.key(LINE_END + 0.2, root=(-11, 0, 0), neck=(4, 0, 13), **BOW)
b.key(LINE_END + 0.9, root=(-11, 0, 0), neck=(2, -46, 4), **BOW)  # his eyes go to the screens
b.key(LINE_END + 1.6, root=(-10, 0, 0), neck=(2, -49, 4), **BOW)
# the end: across to the table and down on one knee, the tray held out
b.key(LINE_END + 2.3, root=(-1, 0, 0), neck=(-4, -8, 0), **CARRY)
b.key(WALK2_END, root=(-1, 0, 0), neck=(-8, 6, 0), offset=(0, 0, 0), **CARRY)
b.key(KNEEL, "smooth", neck=(-6, 4, 0), offset=KN_OFF, **KN_TRAY, **KN)
b.key(OFFER, "smooth", neck=(-8, 4, 0), offset=KN_OFF, **KN_OUT, **KN)
b.key(OFFER + 0.6, "smooth", neck=(-30, 3, 0), offset=KN_OFF, **KN_OUT, **KN)  # the head bowed
b.key(LENGTH, "sine", neck=(-31, 2, 0), offset=KN_OFF, **KN_OUT, **KN)
soft(b, arms=2.6).plant(None, LEFT_COUNTER - 0.1, stance=0.04).plant(WALK_END + 0.1, WALK2[0][0] - 0.1, stance=0.04).plant(WALK2_END + 0.1, WALK2_END + 0.15, stance=0.04)
walking(b, LEFT_COUNTER, WALK_END, speed=SPEED, arms=0.0)  # (both hands on the tray: no swing)
walking(b, WALK2[0][0], WALK2_END, speed=2.8, arms=0.0)
b.build()

# The faceless one, crouched in the chair as in Ace's own scene (art/scripts/cinema/shots/role_ace.py): the R6 way, the
# thighs out in front, the torso upright on their back ends; he does not answer, only his head turns a little to the voice.
RIGHT, LEFT = 90.0, 85.0


def body(lean, turn=0.0, roll=0.0):
    joints = dict(root=(lean, turn, roll), rHip=J((RIGHT - lean, -turn, 4), (0, -0.05, 0)),
                  lHip=J((LEFT - lean, -turn, -6), (0, -0.05, 0)))
    return joints, posekit.on_seat(joints, (0.0, 0.0, 0.1), 0.0)


def pt(part, joints, off, local):
    m = posekit.fk(joints, off)[part]
    return tuple(float(v) for v in (m @ np.array([*local, 1.0]))[:3])


def thigh(side, joints, off, along, across=0.0, up=0.0):
    part = "Right Leg" if side > 0 else "Left Leg"
    return pt(part, joints, off, (across, 1.0 - along, -0.5 - up))


shape = Motion("RoleButler_ace", LENGTH, note="The Butler's role cutscene: the faceless one in the chair.")


def ace_key(t, ease, lean, turn=0.0, neck=(0.0, 0.0, 0.0)):
    joints, off = body(lean, turn)
    shape.key(round(t, 3), ease, offset=off, neck=neck,
              rShoulder=body_reach(1, joints, off, thigh(1, joints, off, 1.2, 0.1, 0.72), direction=(0.1, -0.5, -0.85)),
              lShoulder=body_reach(-1, joints, off, thigh(-1, joints, off, 1.85, 0.0, 0.72), direction=(0.05, -0.55, -0.8)),
              **joints)


ace_key(0.0, "smooth", -16, neck=(8, 0, 0))
ace_key(HAND_UP - 0.3, "sine", -16, neck=(8, 2, 3))
ace_key(HAND_UP + 1.1, "sine", -16, turn=-3, neck=(8, -18, 4))  # the head turns a little to the voice, the answer never comes
ace_key(OLD_END, "sine", -16, turn=-3, neck=(8, -18, 4))
ace_key(KNEEL, "sine", -16, turn=-3, neck=(8, -18, 4))
ace_key(OFFER + 0.9, "sine", -16, turn=-5, neck=(0, -44, 2))  # he looks at the tray
ace_key(LENGTH, "sine", -16, turn=-5, neck=(0, -46, 2))
soft(shape, head=4.2, arms=5.0, head_damp=0.55, arm_damp=0.55)
shape.build()

# The shot -------------------------------------------------------------------------------------------------

shot = Shot(NAME, "Sets", LENGTH, note="The Butler's role cutscene: the pantry, the tray, the faceless one.")
shot.allow = {"ace": ["ClubChair"]}  # crouched on its seat

me = shot.actor("self", b)
me.mark(0.0, (COUNTER[0], 0.0, COUNTER[1]), 0.0)
me.mark(LEFT_COUNTER, (COUNTER[0], 0.0, COUNTER[1]), 0.0, "linear")
for t, x, z, yaw in WALK[1:]:
    me.mark(t, (x, 0.0, z), yaw, "linear")
for t, x, z, yaw in WALK2:
    me.mark(t, (x, 0.0, z), yaw, "linear")
me.mark(LENGTH, (SPOT[0], 0.0, SPOT[1]), SPOT_YAW, "linear")
ace = shot.actor("ace", shape, extra=True, silhouette=(0.0, LENGTH))
ace.mark(0.0, ACE, 0.0)


def sampled(m, t0, t1, step=1 / 30):
    """(t, {part: matrix}) every frame as the baked clip plays (the springs run, the feet planned)."""
    n = int(round((t1 - t0) / step))
    times = [t0 + i * step for i in range(n + 1)]
    sprung = m._sprung(times) if m.springs else None
    for i, t in enumerate(times):
        pose, off = m.sample(t, sprung, i)
        joints = {j: J(v[:3], v[3:]) if np.any(np.abs(v[3:]) > 1e-4) else tuple(v[:3]) for j, v in pose.items()}
        yield t, posekit.fk(joints, off)


footwork.apply(shot)  # (the feet planted where they come down, stepping after the body: cinema/footwork.py)

# The tray: on the marble till the hands have it, then between the two hands, level, wherever they take it.
LIFT0 = 3.05
tray = shot.prop("TeaTray", show=(0.0, LENGTH))
tray.at(0.0, TRAY_AT, (0, 0, 0))
tray.at(LIFT0, TRAY_AT, (0, 0, 0))
_first = None
for t, parts in sampled(b, LIFT0, LENGTH, 1 / 20):
    right, left = ((parts[p] @ np.array([0.0, -1.0, 0.0, 1.0]))[:3] for p in ("Right Arm", "Left Arm"))
    mid = (right + left) / 2
    x, _, z, yaw = (float(v) for v in me.path.value(t))
    a = math.radians(yaw)
    at = np.array([x + math.cos(a) * mid[0] + math.sin(a) * mid[2], mid[1], z - math.sin(a) * mid[0] + math.cos(a) * mid[2]])
    if _first is None:
        _first = np.array(TRAY_AT) - at  # how it lies to the hands on the marble
    u = max(0.0, min(1.0, (t - LIFT0) / 0.6))
    u = u * u * (3 - 2 * u)
    at = at + _first * (1 - u) + np.array([0.0, -0.14, 0.0]) * u  # its ends come into the middle of the hands
    tray.at(round(t, 4), tuple(round(float(v), 3) for v in at), (0, yaw, 0), "linear")

# The cameras ------------------------------------------------------------------------------------------------
CUT_A2, CUT_B = 1.7, 3.3  # the hands: an insert on the tray, then the walk
# A: wide from beyond the counter's west end, his left (the hanging, idle) side to us so the working arm is the far one: the old man bent over the
# tray in profile, the marble and the pantry round him, a fist straightening a cup.
shot.pan(0.0, CUT_A2, "self", (PX - 6.2, 4.9, -3.9), aim="Torso", dy=1.1, fov=52, drift=(0.4, 0.0, 0.2), operator=True, seed=1,
         shake=0.5, fov_to=48, ease_move=True)
# A2: from over the counter's west end, high and to the tray's side (the tray and its cups in the frame beside his head, his near arm a small shape): the hands rise, come down on the tray, lift it.
shot.pan(CUT_A2, CUT_B, "self", (PX - 4.0, 6.1, -5.4), aim="Torso", dy=0.8, fov=52, cut=True, drift=(0.4, 0.0, 0.1), operator=True,
         seed=6, shake=0.5, fov_to=48, ease_move=True)
# B: from the pantry's far corner, high behind him as he goes, down its length to the lit door and the dark beyond.
shot.pan(CUT_B, T_DOOR, "self", (PX + 6.4, 5.8, 2.0), aim="Torso", dy=0.3, fov=46, cut=True, back=True, drift=(-1.2, -0.2, -0.4),
         operator=True, seed=2, shake=0.5, ease_move=True)
# C: from the dark room, low, past the faceless one in the chair, back along the line to the lit door.
shot.pan(T_DOOR, HAND_UP - 0.25, "self", (ACE[0] - 3.0, 3.4, ACE[2] + 4.2), aim="Torso", dy=0.6, fov=38, cut=True, drift=(1.4, 0.2, -0.3),
         operator=True, seed=3, shake=0.5, fov_to=32, ease_move=True)
# D: from the front-left, a little above, from far enough that his head is a head: the old man's face as he asks.
shot.pan(HAND_UP - 0.25, LINE_END + 0.55, "self", (STOP[0] - 6.4, 4.5, STOP[1] + 3.6), aim="Torso", dy=0.85, fov=40, cut=True,
         drift=(0.5, 0.1, 0.3), operator=True, seed=4, shake=0.4, fov_to=36, ease_move=True)
# E: from the pantry through its two doorways: him small and still in the dark room, the faceless one beyond; then black.
CUT_F = round(WALK2_END - 0.35, 2)
shot.pan(LINE_END + 0.55, CUT_F, "self", (PX - 0.5, 4.8, 0.6), aim="Torso", dy=0.5, fov=44, cut=True, back=True,
         drift=(-0.4, 0.0, 0.1), operator=True, seed=5, shake=0.35, ease_move=True)
# F: low, from behind the armchair's far side: the faceless one's back at the frame's edge, and across the table he comes down on one
# knee, the cup, the bowed head; he rises and steps back out of the light, and the cup stays.
shot.pan(CUT_F, LENGTH, "self", (ACE[0] - 2.4, 3.5, ACE[2] + 5.2), aim="Torso", dy=0.35, fov=44, cut=True, drift=(0.5, -0.1, -0.2),
         operator=True, seed=7, shake=0.35, fov_to=40, ease_move=True)

# The light: the pantry's own warm pendant for A and B (a key from the counter's side), the screens' cold glow for the
# room, a key on the old man's face from the screens' side and a warm rim from the door behind him.
HEAD = (STOP[0], 4.6, STOP[1])
shot.light("point", (PX - 1.5, 6.3, 0.8), color=(255, 205, 150), brightness=1.5, range=11, shadows=False, show=(0.0, T_DOOR + 0.4))
shot.light("spot", (STOP[0] - 1.0, 8.5, STOP[1] - 5.5), HEAD, color=(150, 200, 255), brightness=2.0, range=14, angle=55,
           show=(T_DOOR - 0.3, LENGTH))
shot.light("point", (PX - 7.5, 5.2, 0.4), color=(255, 196, 130), brightness=1.5, range=9, shadows=False, show=(T_DOOR - 0.5, LENGTH))
shot.light("spot", (ACE[0] + 2.0, 8.2, ACE[2] + 5.4), (ACE[0], 3.6, ACE[2]), color=(140, 180, 255), brightness=2.0, range=14, angle=60,
           show=(T_DOOR - 0.5, LENGTH))

# (the end: his black suit against the dark, drawn by the pantry's warm light from behind and the screens' cold one in front)
AT_TABLE = (SPOT[0], 2.6, SPOT[1])
shot.light("spot", (SPOT[0] + 3.6, 8.2, SPOT[1] + 1.4), (SPOT[0] + 0.9, 0.0, SPOT[1] - 0.9), color=(255, 190, 120), brightness=9.0, range=16,
           angle=85, shadows=False, show=(CUT_F - 0.1, LENGTH))
shot.light("spot", (SPOT[0] - 3.6, 6.4, SPOT[1] + 3.6), AT_TABLE, color=(150, 195, 255), brightness=6.0, range=14, angle=70, shadows=False,
           show=(CUT_F - 0.1, LENGTH))

# Sound and effects on the beats: a soft focus that goes where the eye should (the fist on the cup, the tray, his face, the
# bow), the cup's tick, the room's hum as he comes in, a heartbeat as nothing answers, the colour draining a
# little on the silence, and out to black (the role card comes up on the dark).
shot.event(0.9, "sfx", slot="clockTick")
shot.event(T_DOOR - 0.2, "sfx", slot="mapServerHum")
for t, slot, part, radius, rack in ((0.0, "self", "Torso", 7.0, 0.0), (0.85, "self", "Right Arm", 3.0, 0.5),
                                    (2.6, "self", "Torso", 6.0, 0.0), (T_DOOR, "self", "Torso", 9.0, 0.0),
                                    (HAND_UP - 0.25, "self", "Head", 3.2, 0.0), (HAND_UP + 0.2, "self", "Head", 3.2, 0.5),
                                    (LINE_END + 0.55, "self", "Torso", 8.0, 0.0), (CUT_F, "self", "Torso", 5.0, 0.0),
                                    (OFFER, "self", "Head", 4.0, 0.5)):
    shot.event(t, "fx", name="focus", slot=slot, part=part, radius=radius, far=0.12, near=0.06, rack=rack)
shot.event(LINE_END + 0.2, "sfx", slot="heartbeat")
shot.event(LINE_END + 0.3, "fx", name="drain", strength=0.3, dur=2.0)
shot.event(KNEEL, "sfx", slot="clockTick")
shot.event(LENGTH - 0.35, "fx", name="black")

shot.audio(voice="voiceButler", voice_at=SAID, bed="bedButler")
shot.line(SAID, "Is something the matter? Hmm? ... What's wrong?")
