"""Walrider (a shop death, the style reason_walrider: src/client/Presentation/SceneDeaths/Walrider.luau). Plan 05
(docs/handoff/plans-2026-11-30), the owner's answer of 2026-12-22: "Redo". Reference: art/refs/cinema/DeathFilm.toml (the sheet
of 2026-11-08 is art/refs/deaths/walrider.md).

What it is about: a dark lab, a camcorder with night vision, and somebody who is only there on the film.

A 0.0-2.4     They come up the lab with the camera held out, lit by its little screen.
B 2.4-5.0     Through the camera: the wall, the empty doorway, a wheelchair that rolls on its own. Back at the doorway: it stands there.
C 5.0-6.7     Over the camera, with their own eyes: the doorway is empty.
D 6.7-8.1     Through the camera: empty. The chair: empty. Back: it is right in front of the lens.
E 8.1-10.4    With nobody's help they leave the floor. The camera drops and slides away.
F 10.4-15.0   The camera lies on its side and films on: it holds them from behind, puts a hand through them, lets go, sees the
              camera, comes over. The battery is flat.

The set (maps/venues/scenes/walrider.py): the lab runs from z 16 to the steel doorway at z -2, all its lamps out."""

import math

import numpy as np

import posekit
from animlib import J
from cinema import footwork, framing
from cinema.acting import alive, body_reach, facing, local_of, walking
from cinema.shot import Shot
from maps.venues.scenes.plan import WALRIDER
from motion import Motion

LENGTH = 15.0
B, C, D, E, F = 2.4, 5.0, 6.7, 8.1, 10.4
NEAR = 4.62  # (a burst of static, and it is nearer)
GRAB = 8.22
LET = 8.34  # the camera leaves the hand
STAB, FREE = 11.3, 12.0
DOWN = 12.75
SEES = 12.95
FLAT = 14.3  # the battery
OX, OZ = WALRIDER
V = (0.0, 8.3)
REST = (-5.2, 3.9)  # where the camera comes to lie
CHAIR = (-6.4, -0.1)
CAM = dict(offset=(-0.02, -1.0, -0.76), rot=(-90, 0, 0), scale=1.0)


def w(x, y, z):
    return (OX + x, y, OZ + z)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def curve(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0])
            how = b[2] if len(b) > 2 else "smooth"
            u = u ** 2.2 if how == "in" else 1 - (1 - u) ** 2.4 if how == "out" else u if how == "linear" else ease(u)
            return a[1] + (b[1] - a[1]) * u
    return keys[-1][1]


def path(t):
    """(x, z, yaw) of their feet's middle."""
    z = curve([(0.0, 12.4), (2.2, V[1], "linear")], t)
    yaw = curve([(FREE, 0.0), (DOWN, -6.0)], t)
    return V[0], z, yaw


def victim():
    m = Motion("DeathFilm_victim", LENGTH, note="Walrider: whoever holds the camera.")

    def fist(side, joints, shift, goal, way):
        return body_reach(side, joints, shift, goal, way)

    def film(t, how, lean=-6.0, neck=(2, 0, 0), y=4.05, x=0.62, ahead=-1.75, left=None, drop=0.05, turn=0.0, roll=0.0):
        """The camera held out before the face; left: where the free hand feels, in their own frame."""
        joints = dict(root=(lean, turn, roll))
        shift = (0.0, -drop, 0.0)
        right = fist(1, joints, shift, (x, y, ahead), (-0.05, 0.12, -1.0))
        free = J((14, 0, -12)) if left is None else fist(-1, joints, shift, left, (0.1, 0.05, -1.0))
        m.key(t, how, offset=shift, neck=neck, rShoulder=right, lShoulder=free, **joints)

    # A: slow, the free hand out in the dark, a look over the shoulder that finds nothing
    film(0.0, "smooth", -8, (4, 14, 0), left=(-1.3, 2.75, -1.2))
    film(0.6, "smooth", -10, (2, 10, 3), left=(-1.45, 2.9, -1.3))
    film(1.1, "smooth", -7, (0, 34, 0), left=(-1.2, 2.65, -1.25), turn=6)
    film(1.65, "smooth", -8, (2, -16, -3), left=(-1.4, 2.95, -1.3), turn=-3)
    film(2.2, "smooth", -7, (3, 0, 0), left=(-1.25, 2.75, -1.2))
    film(B, "smooth", -6, (3, 0, 0), left=(-1.0, 3.1, -1.4))
    film(C - 0.05, "smooth", -4, (4, 0, 0), left=(-0.95, 2.9, -1.2))
    # C: what was that? The camera goes down, the head comes up over it
    film(C, "smooth", -4, (3, 0, 0), y=3.95, left=(-0.95, 2.9, -1.2))
    film(C + 0.3, "smooth", -3, (6, 0, 0), y=3.75, left=(-0.95, 2.8, -1.1))
    film(C + 0.62, "smooth", -13, (8, 0, 0), y=2.75, x=0.75, ahead=-1.45, drop=0.1)
    film(C + 0.95, "smooth", -16, (10, 16, 5), y=2.7, x=0.75, ahead=-1.45, drop=0.12)
    film(C + 1.25, "smooth", -13, (8, -24, -5), y=2.75, x=0.75, ahead=-1.45, drop=0.1)
    film(D - 0.12, "smooth", -8, (4, 0, 0), y=3.4, ahead=-1.6)
    film(D, "smooth", -6, (3, 0, 0), y=3.95)
    film(E - 0.03, "smooth", -4, (4, 0, 0), y=4.05)

    # E: taken from behind
    def held(t, how, up, lean, neck, r, li, rh, lh, turn=0.0, roll=0.0):
        m.key(t, how, offset=(0.0, up, 0.0), root=(lean, turn, roll), neck=neck, rShoulder=r, lShoulder=li, rHip=J(rh), lHip=J(lh))

    out = J((86, 0, 10))
    held(E, "smooth", 0.0, -6, (3, 0, 0), J((92, 0, 2)), J((30, 0, -14)), (0, 0, 2), (0, 0, -2))
    held(GRAB, "snap", 0.12, 14, (-26, 0, 6), out, J((62, 0, -30)), (22, 0, 4), (12, 0, -6))
    held(GRAB + 0.16, "out", 1.0, 20, (-14, 0, -8), J((120, 0, 22)), J((118, 0, -26)), (46, 0, 8), (20, 0, -10), 8)

    def claw(t, how, up, k, lean=10.0, neck=(16, 0, 0), legs=(20, -24)):
        """One hand at whatever is round the neck, the arm nearer the lens thrown about (so the face stays in the picture)."""
        joints = dict(root=(lean, 5 * k, 3 * k))
        shift = (0.0, up, 0.0)
        y = 3.75 + up
        r = body_reach(1, joints, shift, (0.42, y, -0.72 + 0.05 * k), (-0.55, 0.5, -0.5))
        li = body_reach(-1, joints, shift, (-0.42, y + 0.05, -0.72 - 0.05 * k), (0.55, 0.5, -0.5))
        if t < F:
            r = J((-14 + 34 * k, 0, 58 + 14 * k))
            neck = (neck[0], neck[1] - 24, neck[2])
        else:
            r = J((10 + 22 * k, 0, 40 + 8 * k))  # (the strength going out of them)
            li = J((6 - 22 * k, 0, -44 + 8 * k))
            neck = (neck[0] - 4, neck[1] + 30, neck[2])
        m.key(t, how, offset=shift, neck=neck, rShoulder=r, lShoulder=li, rHip=J((legs[0], 0, 5)), lHip=J((legs[1], 0, -5)), **joints)

    claw(GRAB + 0.45, "smooth", 1.75, 1, 12, (18, 0, 6), (44, -30))
    k = 1
    t = GRAB + 0.68
    while t < STAB - 0.24:
        k = -k
        late = (t - GRAB) / (STAB - GRAB)
        amp = 44 * (1 - 0.6 * late)
        claw(round(t, 3), "smooth", 2.05 + 0.12 * math.sin(3.1 * t), k, 9 + 3 * k, (16 + 3 * k, 8 * k, 7 * k), (8 + amp * k, 8 - amp * k))
        t += 0.23 + 0.1 * late
    claw(STAB - 0.08, "smooth", 2.05, 0, 8, (14, 0, 0), (6, -8))
    # a hand comes out of the chest
    held(STAB + 0.04, "snap", 2.2, 30, (36, 0, 0), J((40, 0, 62)), J((36, 0, -66)), (-26, 0, 8), (-34, 0, -8))
    held(STAB + 0.24, "out", 2.05, 16, (4, 0, -6), J((30, 0, 34)), J((26, 0, -36)), (-6, 0, 5), (-12, 0, -6))
    held(FREE - 0.1, "smooth", 1.95, 6, (-34, 0, 8), J((6, 0, 9)), J((4, 0, -8)), (2, 0, 3), (-6, 0, -4), 0, 2)
    held(FREE, "smooth", 1.95, 4, (-36, 0, 8), J((6, 0, 9)), J((4, 0, -8)), (2, 0, 3), (-6, 0, -4))

    # F: let go. The knees, then the face, toward the lens
    def drop_(t, how, lean, knees, neck, r, li, along, roll=0.0):
        joints = dict(root=(lean, 0, roll), rHip=J((knees, 0, 4), (0, 0.12 * (knees < -30), 0.25 * (knees < -30))),
                      lHip=J((knees - 5 * (knees < -30), 0, -5), (0, 0.12 * (knees < -30), 0.25 * (knees < -30))))
        full = dict(joints, rShoulder=r, lShoulder=li)
        shift = posekit.on_floor(full, (0.0, 0.0, -along))
        m.key(t, how, offset=(0.0, float(shift[1]), -along), neck=neck, rShoulder=r, lShoulder=li, rHip=joints["rHip"], lHip=joints["lHip"],
              root=joints["root"])

    drop_(FREE + 0.26, "in", -4, -74, (-20, 0, 0), J((6, 0, 14)), J((4, 0, -16)), 0.0)
    drop_(FREE + 0.33, "out", -12, -72, (-30, 0, 0), J((12, 0, 12)), J((10, 0, -12)), 0.0)
    drop_(FREE + 0.45, "smooth", -20, -66, (-18, 0, 4), J((8, 0, 12)), J((8, 0, -12)), 0.05)
    drop_(DOWN, "in", -86, -4, (22, 20, 0), J((24, 0, 30)), J((-8, 0, -20)), 0.75)
    drop_(DOWN + 0.08, "out", -83, -6, (20, 30, 0), J((26, 0, 31)), J((-6, 0, -21)), 0.78)
    drop_(DOWN + 0.17, "in", -86, -4, (8, 66, 0), J((24, 0, 32)), J((-8, 0, -22)), 0.8)
    drop_(LENGTH, "smooth", -86, -4, (8, 66, 0), J((24, 0, 32)), J((-8, 0, -22)), 0.8)

    walking(m, -0.4, 2.15, blend=0.25, speed=1.95, arms=0.0)
    m.plant(B - 0.1, GRAB - 0.03)
    alive(m, 0.5, seed=3, t0=0.0, t1=GRAB - 0.1)
    return m


def thing():
    """The Walrider: it hangs in the air rather than stands, its legs trailing; it moves in jerks, then holds dead still."""
    m = Motion("DeathFilm_thing", LENGTH, note="Walrider: it is only there on the film.")

    def key(t, how, up=0.75, lean=-10.0, neck=(4, 0, 0), r=J((10, 0, 12)), li=J((6, 0, -12)), legs=(-14, -30), turn=0.0, roll=0.0, ahead=0.0):
        m.key(t, how, offset=(0.0, up, -ahead), root=(lean, turn, roll), neck=neck, rShoulder=r, lShoulder=li, rHip=J((legs[0], 0, 4)),
              lHip=J((legs[1], 0, -4)))

    # B: in the doorway, the head hanging. It lifts, and tips over to one side
    key(0.0, "smooth", neck=(-34, 0, 8))
    key(4.36, "smooth", neck=(-34, 0, 8))
    key(4.42, "snap", neck=(6, 0, 4), up=0.8)
    key(4.62, "smooth", neck=(6, 0, 4), up=0.82)
    key(4.68, "snap", neck=(4, 0, -26), up=0.82, roll=4)
    key(C, "smooth", neck=(4, 0, -28), up=0.88, roll=4, r=J((20, 0, 14)))
    # D: up against the lens
    key(7.4, "smooth", up=0.1, lean=-6, neck=(-6, 0, 22), r=J((34, 0, 26)), li=J((30, 0, -26)))
    key(7.72, "smooth", up=0.12, lean=-6, neck=(-4, 0, 20), r=J((40, 0, 26)), li=J((36, 0, -26)))
    key(7.78, "snap", up=0.12, lean=-8, neck=(2, 0, -14), r=J((52, 0, 24)), li=J((48, 0, -24)))
    key(7.92, "smooth", up=0.12, lean=-4, neck=(8, 0, -12), r=J((60, 0, 30)), li=J((56, 0, -30)))
    key(E - 0.02, "in", up=0.15, lean=-24, neck=(26, 0, 0), r=J((112, 0, 20)), li=J((112, 0, -20)), ahead=0.7)

    # E, F: behind them, one hand round the neck
    def grip(t, how, up, stab=None, neck=(0, 0, 0), lean=-10.0, roll=0.0, hold=True, legs=(-18, -36)):
        joints = dict(root=(lean, 0, roll))
        shift = (0.0, up, 0.0)
        r = body_reach(1, joints, shift, (0.12, 4.0 + 2.05, -1.62), (-0.1, 0.25, -1.0)) if hold else J((20, 0, 10))
        li = J((-20, 0, -26)) if stab is None else body_reach(-1, joints, shift, (0.05, 3.1 + 2.05, stab), (0.12, 0.02, -1.0))
        m.key(t, how, offset=shift, neck=neck, rShoulder=r, lShoulder=li, rHip=J((legs[0], 0, 4)), lHip=J((legs[1], 0, -4)), **joints)

    grip(E, "smooth", 1.9)
    grip(F, "smooth", 1.9, neck=(4, 0, 16))
    grip(F + 0.28, "smooth", 1.92, neck=(4, 0, 18))
    grip(F + 0.34, "snap", 1.92, neck=(-4, 0, -16))
    grip(STAB - 0.3, "smooth", 1.95, neck=(-4, 0, -18))
    grip(STAB - 0.1, "out", 1.95, stab=0.35, neck=(4, 0, -4), lean=2)
    grip(STAB + 0.03, "snap", 1.95, stab=-2.5, neck=(-10, 0, 0), lean=-20)
    grip(STAB + 0.45, "smooth", 1.98, stab=-2.45, neck=(-12, 0, 6), lean=-18)
    grip(FREE - 0.12, "smooth", 1.98, stab=-1.2, neck=(-14, 0, 6), lean=-12)
    key(FREE + 0.04, "snap", up=1.9, lean=-4, neck=(-20, 0, 0), r=J((44, 0, 24)), li=J((30, 0, -30)))
    key(DOWN + 0.05, "smooth", up=1.6, lean=-10, neck=(-34, 0, 0))
    # ... and it sees who else is watching
    key(SEES, "smooth", up=1.5, lean=-8, neck=(-30, 0, 0))
    key(SEES + 0.06, "snap", up=1.5, lean=-8, neck=(-8, 0, 0))
    key(SEES + 0.4, "smooth", up=1.45, lean=-8, neck=(-8, 0, 20))
    key(13.75, "in", up=0.4, lean=-34, neck=(18, 0, 4), r=J((54, 0, 20)), li=J((50, 0, -20)))
    key(FLAT, "smooth", up=-1.15, lean=-62, neck=(50, 0, -10), r=J((128, 0, 18)), li=J((122, 0, -18)), legs=(-6, -16))
    key(LENGTH, "smooth", up=-1.15, lean=-62, neck=(50, 0, -10), r=J((128, 0, 18)), li=J((122, 0, -18)), legs=(-6, -16))
    return m


def camera_falls(shot):
    """The camcorder from the moment the hand opens: thrown aside, a bounce, a slide, on its side with the lens at them."""
    actor = framing.actor(shot, "victim")
    joints, shift = framing._pose(actor, LET)
    arm = posekit.fk(joints, shift)["Right Arm"]
    x, z, yaw = path(LET)
    p0 = (arm @ np.array([*CAM["offset"], 1.0]))[:3] + np.array([x, 0.0, z])
    r0 = arm[:3, :3] @ posekit.rx(-90)
    rests = np.array(REST)
    lies = posekit.ry(facing(REST, (V[0] + 0.3, V[1] + 0.6))) @ posekit.rx(14) @ posekit.rz(12)
    prop = shot.prop("Camcorder", show=(LET, F), scale=CAM["scale"])
    d = r0.T @ lies
    angle = math.acos(max(-1.0, min(1.0, (np.trace(d) - 1) / 2)))
    axis = np.array([d[2, 1] - d[1, 2], d[0, 2] - d[2, 0], d[1, 0] - d[0, 1]]) / max(1e-6, 2 * math.sin(angle))
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    flat, fall = 0.36, 0.66
    for i in range(int((F - LET) * 30) + 1):
        s = i / 30
        u = min(1.0, s / fall)
        a = (angle - 2 * math.pi) * u  # (the long way round: it tumbles)
        r = r0 @ (np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * (k @ k))
        go = 0.72 * u + 0.28 * (1 - (1 - min(1.0, max(0.0, (s - fall) / 0.6))) ** 2)
        y = p0[1] + 4.6 * u * (1 - u) + (flat - p0[1]) * u * u
        if s > fall:
            h = (s - fall) / 0.24
            y = flat + (0.35 * 4 * h * (1 - h) if h < 1 else 0.0)
            r = posekit.ry(40 * (1 - min(1.0, (s - fall) / 0.6)) ** 2) @ r
        prop.at(round(LET + s, 4), w(p0[0] + (rests[0] - p0[0]) * go, y, p0[2] + (rests[1] - p0[2]) * go), posekit.euler(r), "linear")


def seen(shot, t0, t1, eye, keys, fovs, shake=1.0, seed=0, roll=0.0):
    """Through the camcorder: it stands at `eye` in somebody's hand and turns along keys [(t, (x, y, z)[, ease])]."""
    shot.subjects.append((t0, t1, None, True))
    n = int(round((t1 - t0) * 30))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        look = [curve([(k[0], k[1][a], *k[2:]) for k in keys], t) for a in range(3)]
        s = t * 1.0 + seed
        pos = (eye[0] + 0.05 * shake * math.sin(1.9 * s), eye[1] + 0.05 * shake * math.sin(2.7 * s + 1), eye[2])
        look = (look[0] + 0.1 * shake * math.sin(3.3 * s) + 0.04 * shake * math.sin(9.1 * s), look[1] + 0.09 * shake * math.sin(4.1 * s + 2), look[2])
        shot.cam(t, w(*pos), w(*look), fov=curve(fovs, t), roll=roll + 1.6 * shake * math.sin(1.5 * s), ease="linear", cut=i == 0)


def make():
    shot = Shot("DeathFilm", "Scenes", LENGTH, note="A shop death: Walrider, a camcorder with night vision in a dark lab.")
    shot.room = (OX - 9.9, OZ - 19, OX + 9.9, OZ + 16, 9.5)
    m = victim()
    m.build()
    me = shot.actor("victim", m)
    me.hold("Camcorder", "Right Arm", t1=LET, **CAM)
    last = None
    for i in range(int(LENGTH * 20) + 1):
        t = round(i / 20, 4)
        p = path(t)
        if last is None or p != last or i == int(LENGTH * 20):
            me.mark(t, w(p[0], 0, p[1]), p[2], "linear")
        last = p

    g = thing()
    g.build()
    a = shot.actor("thing", g, extra=True, show=(4.02, FLAT))
    a.mark(0.0, w(0.5, 0, -11.0), 180.0, "linear").mark(NEAR - 0.002, w(0.5, 0, -11.0), 180.0, "linear")
    a.mark(NEAR, w(0.2, 0, -4.4), 180.0, "linear").mark(C - 0.002, w(0.2, 0, -4.4), 180.0, "linear")
    eye = (0.4, 4.6, 4.5)
    a.mark(C, w(40, 0, -14), 180.0, "linear").mark(7.38, w(40, 0, -14), 180.0, "linear")
    a.mark(7.4, w(0.45, 0, 1.5), 180.0, "linear").mark(E - 0.002, w(0.45, 0, 2.0), 180.0, "linear")
    behind = V[1] + 2.0
    a.mark(E, w(0.1, 0, behind), 0.0, "linear").mark(DOWN + 0.1, w(0.1, 0, behind), 0.0, "linear")
    at_lens = facing((0.1, behind), REST)
    a.mark(SEES - 0.02, w(0.1, 0, behind), 0.0, "linear").mark(SEES + 0.08, w(0.1, 0, behind), at_lens, "linear")
    a.mark(SEES + 0.45, w(0.1, 0, behind), at_lens, "linear")
    a.mark(FLAT, w(-3.2, 0, 5.9), facing((-3.2, 5.9), REST), "in")
    footwork.apply(shot, skip=("thing",))
    camera_falls(shot)

    chair = shot.prop("SceneWheelchair")
    for t, x, z, turn in ((0.0, *CHAIR, 200.0), (3.52, *CHAIR, 200.0), (4.2, CHAIR[0] + 0.7, CHAIR[1] + 0.9, 172.0), (LENGTH, CHAIR[0] + 0.7, CHAIR[1] + 0.9, 172.0)):
        chair.at(t, w(x, 0, z), (0, turn, 0), "out" if t == 4.2 else "linear")

    framing.dolly(shot, 0.0, B, w(-1.9, 3.5, 5.0), w(-1.5, 3.9, 3.6), w(0.1, 4.2, 12.2), w(0.05, 4.1, 8.3), fov0=44, fov1=42, shake=0.8, seed=1, cut=False)
    door, wall, seat = (0.1, 3.9, -2.0), (6.4, 3.6, -1.2), (-5.9, 1.7, 0.3)
    seen(shot, B, C, eye, [(2.4, wall), (2.62, wall), (3.4, seat), (3.96, seat), (4.14, door, "out"), (5.0, (0.15, 4.3, -2.0))],
         [(2.4, 58), (3.3, 56), (3.8, 44), (4.14, 40), (4.5, 30), (5.0, 29)], seed=2)
    framing.dolly(shot, C, D, w(4.9, 5.0, 12.9), w(4.5, 4.9, 12.4), w(0.1, 3.9, 3.0), w(0.1, 4.0, 3.0), fov0=48, fov1=44, shake=0.7, seed=3)
    seen(shot, D, E, eye, [(6.7, door), (6.98, door), (7.16, seat, "out"), (7.36, seat), (7.5, (0.45, 4.45, 1.5), "out"), (8.1, (0.45, 4.6, 1.5))],
         [(6.7, 50), (7.4, 50), (8.1, 46)], shake=1.3, seed=5)
    framing.dolly(shot, E, F, w(5.9, 3.0, 0.2), w(5.3, 3.3, 0.3), w(-0.4, 4.2, 8.3), w(-0.4, 5.1, 8.3), fov0=52, fov1=50, shake=1.5, seed=6)
    shot.subjects.append((F, LENGTH, None, True))
    lens = w(REST[0], 0.5, REST[1])
    shot.cam(F, lens, w(0.0, 3.8, 8.6), fov=64, roll=9, cut=True, ease="linear")
    shot.cam(LENGTH, lens, w(0.0, 3.8, 8.6), fov=64, roll=9, ease="linear")

    shot.grade = (0.1, -0.12, -0.02, (226, 236, 246))
    cold, screen = (176, 206, 232), (120, 236, 160)
    shot.light("spot", w(3.8, 8.6, 14.5), w(0, 3.6, 9.0), color=cold, brightness=3.0, range=20, angle=60, show=(0.0, B))
    shot.light("point", w(-0.6, 4.4, 6.9), color=screen, brightness=1.4, range=7, shadows=False, show=(0.9, B))
    # (on the face: a dark one went black against the dark)
    shot.light("spot", w(-2.6, 5.6, 3.2), w(0, 4.4, 9.6), color=(206, 222, 240), brightness=5.0, range=15, angle=44, shadows=False, show=(0.0, B))
    shot.light("spot", w(3.6, 4.2, 3.4), w(0, 6.2, 8.3), color=(206, 222, 240), brightness=5.0, range=12, angle=50, shadows=False, show=(E, F))
    shot.light("spot", w(0, 9.4, -9.0), w(0, 3.0, 2.0), color=cold, brightness=5.0, range=30, angle=70, show=(0.0, B))
    shot.light("spot", w(0, 9.4, -9.0), w(0, 3.0, 2.0), color=cold, brightness=5.0, range=30, angle=70, show=(C, D))
    shot.light("spot", w(-3.6, 7.4, 4.4), w(0, 4.0, 8.4), color=cold, brightness=9.0, range=18, angle=60, show=(C, D))
    shot.light("spot", w(-5.8, 7.6, 4.0), w(0, 4.4, 8.3), color=cold, brightness=5.0, range=20, angle=66, show=(E, F))
    shot.light("spot", w(2.4, 8.4, 14.4), w(0, 4.6, 8.3), color=cold, brightness=5.0, range=20, angle=60, show=(E, F))
    for t0, t1, at in ((B, C, eye), (D, E, eye)):  # (the camera's own lamp, that eyes do not see)
        shot.light("point", w(at[0], at[1] + 0.3, at[2] - 0.2), color=(255, 255, 255), brightness=2.2, range=15, shadows=False, show=(t0, t1))
        # (its reach ends short of the far wall: the room behind falls dark, and whatever stands in it does not)
        shot.light("spot", w(at[0], at[1] + 0.2, at[2]), w(0.2, 3.6, -11.0), color=(255, 255, 255), brightness=5.0, range=21, angle=50, shadows=False, show=(t0, t1))
    shot.light("point", w(REST[0] - 0.6, 3.6, REST[1] - 1.2), color=(255, 255, 255), brightness=1.6, range=20, shadows=False, show=(F, FLAT))

    shot.event(GRAB, "fx", name="shake", strength=0.8, dur=0.4)
    shot.event(DOWN, "card", key="death", dur=2.2)
    return shot


shot = make()
