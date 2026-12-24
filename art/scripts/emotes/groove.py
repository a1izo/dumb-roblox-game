"""The body under every emote since 2026-12-24 (the owner: "somewhat like in Bite by Night"; docs/agent-memory/
bite-by-night-movement.md): nobody stands to attention. The feet are apart and each stands where it is put, the legs
lean from the hip to the foot (R6 has no knees: a bent leg slides up into the body along its own line), the weight goes
from hip to hip, the shoulders tip the other way and the head follows late.

    m = Motion("shrug", 2.0)
    m.key(...)                         # torso, head and arms, as always
    sway(m, period=1.0)                # the hips, laid over the keys
    feet(m, right=(0.75, 0.1), left=(-0.65, -0.2))   # last: the legs, solved from where the body ended up
    m.build()

Places are studs from the middle of the body, x to its right, z backwards. An angle's sign: root and neck x under 0 bends
forward, y over 0 turns to its left, z over 0 tips to its left."""

import math

import numpy as np

import posekit
from animlib import J
from motion import Channel

SIDES = {"rHip": 1, "lHip": -1}
FLOOR = 0.02


def _leg(side, foot, yaw, root, offset):
    """The hip's (angles, slide) with the middle of the sole on `foot`, the leg on the line from its place under the torso."""
    turn = posekit.R(*root)
    natural = posekit.hip_world(side, root, offset)
    top = natural + turn @ np.array([-side * 0.5, 0.0, 0.0])
    f = np.array(foot, float)
    fwd = posekit.ry(yaw) @ np.array([0.0, 0.0, -1.0])
    for _ in range(3):  # (tilted, a sole stands on an edge: its middle a little up)
        u = f - top
        u = u / np.linalg.norm(u)
        y = -u
        z = -fwd - y * float(-fwd @ y)
        z = z / np.linalg.norm(z)
        world = np.column_stack([np.cross(y, z), y, z])
        low = -0.5 * (abs(world[1][0]) + abs(world[1][2]))
        f = np.array([foot[0], foot[1] + FLOOR - low, foot[2]], float)
    pivot = f - world @ np.array([-side * 0.5, -posekit.LEG_LENGTH, 0.0])
    return posekit.euler(turn.T @ world), turn.T @ (pivot - natural)


def feet(m, right=(0.68, 0.06), left=(-0.68, -0.06), out=(-14.0, 14.0), steps=(), only=(1, -1), t0=None, t1=None):
    """Both soles stay where they are put. right, left: (x, z); out: how far each toe is turned out (degrees).
    steps: (side 1 or -1, t0, t1, (x, z), how high, yaw or None): that foot goes to a new place between t0 and t1
    (a seventh value (x, z): where it is at the top of the step, for a knee thrown up or a kick).
    only: just that leg (the other keeps its keys); t0 to t1: only there (outside it the legs keep their keys)."""
    chans = {}
    for key, side, at, yaw in (("rHip", 1, right, out[0]), ("lHip", -1, left, out[1])):
        ch = Channel(m.length, m.loop)
        x, z, turn = at[0], at[1], yaw
        ch.add(0.0, np.array([x, 0.0, z, turn], float), "smooth")
        for s, up, down, to, high, new, *through in sorted((s for s in steps if s[0] == side), key=lambda s: s[1]):
            if up > 1e-6:
                ch.add(up, np.array([x, 0.0, z, turn], float), "linear")
            nx, nz = to
            nturn = turn if new is None else new
            mx, mz = through[0] if through else ((x + nx) / 2, (z + nz) / 2)
            ch.add((up + down) / 2, np.array([mx, high, mz, (turn + nturn) / 2], float), "out")
            ch.add(down, np.array([nx, 0.0, nz, nturn], float), "in")
            x, z, turn = nx, nz, nturn
        if ch.keys[-1][0] < m.length - 1e-6:
            ch.add(m.length, np.array([x, 0.0, z, turn], float), "linear")
        chans[key] = (side, ch)

    def fn(t, pose, off):
        root = tuple(pose["root"][:3]) if "root" in pose else (0.0, 0.0, 0.0)
        if "root" in pose and np.any(np.abs(pose["root"][3:]) > 1e-6):
            off = off + pose["root"][3:]
        for key, (side, ch) in chans.items():
            if side not in only or (t0 is not None and t < t0) or (t1 is not None and t > t1):
                continue
            x, y, z, yaw = ch.value(t)
            angles, slide = _leg(side, (x, y, z), yaw, root, tuple(off))
            pose[key] = np.array([*angles, *slide], float)

    if not m.offset.keys:
        m.offset.add(0.0, np.zeros(3), "smooth")
    m.extra(fn)
    return m


def fade(t, t0, t1, ease=0.3):
    """0 before t0 and after t1, 1 between."""
    if t0 is None:
        return 1.0
    a = min(1.0, max(0.0, (t - t0) / ease))
    b = min(1.0, max(0.0, (t1 - t) / ease))
    u = min(a, b)
    return u * u * (3 - 2 * u)


def sway(m, period=1.0, x=0.2, roll=6.0, twist=5.0, dip=0.09, head=0.7, late=0.13, arms=5.0, phase=0.0, t0=None, t1=None, sharp=0.5):
    """The weight from hip to hip, one side to the other and back in `period` seconds, over whatever is keyed: the hips go over
    (x), the torso tips back against it (roll), turns a little (twist) and sinks into each side (dip); the head keeps to
    the middle and comes `late` seconds after; the arms swing behind it (`arms`), never both alike. `sharp`: how much it goes
    quickly over and settles (0 is a plain pendulum). t0 to t1: only there."""

    def side(t):
        s = math.sin(2 * math.pi * (t / period + phase))
        return (1 - sharp) * s + sharp * math.tanh(2.2 * s) / math.tanh(2.2)

    def fn(t, pose, off):
        w = fade(t, t0, t1)
        if w <= 0:
            return
        s, l = side(t), side(t - late)
        a = side(t - late * 1.6)
        off[0] += w * x * s
        off[1] -= w * dip * (0.35 + 0.65 * abs(s))
        root = pose.setdefault("root", np.zeros(6))
        root[2] += w * roll * s
        root[1] += w * twist * s
        neck = pose.setdefault("neck", np.zeros(6))
        neck[2] -= w * roll * head * (1.0 * s + 0.6 * (s - l))
        neck[1] -= w * twist * head * l
        neck[0] -= w * 2.5 * (1 - abs(l))
        if arms:
            for joint, k in (("rShoulder", 1.0), ("lShoulder", -0.7)):
                arm = pose.setdefault(joint, np.zeros(6))
                arm[0] += w * arms * k * a
                arm[2] += w * arms * 0.45 * a

    if not m.offset.keys:
        m.offset.add(0.0, np.zeros(3), "smooth")
    m.extra(fn)
    return m


def breathe(m, amount=1.0, period=3.2, t0=None, t1=None):
    """A held pose that still lives: a slow shift of the weight and the head's small glances (for what must stay almost still)."""
    return sway(m, period=period, x=0.06 * amount, roll=2.0 * amount, twist=2.5 * amount, dip=0.05 * amount, late=0.4,
                arms=2.5 * amount, sharp=0.2, t0=t0, t1=t1)


def fidget(m, period=1.4, head=6.0, arm=("lShoulder", 6.0), legs=6.0, late=0.2, t0=None, t1=None, toes=(1, -1)):
    """Somebody sat on the floor or a chair who cannot keep still: the head goes from side to side, the idle arm shifts, the toes
    turn out and in (the legs swing along the floor, by turns). For what must keep its hands exactly where they are."""

    def fn(t, pose, _off):
        w = fade(t, t0, t1)
        s, l = math.sin(2 * math.pi * t / period), math.sin(2 * math.pi * (t - late) / period)
        neck = pose.setdefault("neck", np.zeros(6))
        neck[2] += w * head * l
        neck[1] += w * 0.5 * head * s
        if arm:
            a = pose.setdefault(arm[0], np.zeros(6))
            a[0] += w * arm[1] * s
            a[2] += w * 0.5 * arm[1] * l
        for joint, side in (("rHip", 1), ("lHip", -1)):
            if joint in pose and side in toes:
                pose[joint][2] += w * legs * side * max(0.0, side * s)

    m.extra(fn)
    return m


def punch(m, beat, gain=1.25, arms=1.12, head=1.3, hit=0.5, wide=1.12, yaw=1.0, hop=1.0):
    """A dance copied off film, made to read on a blocky body: everything it does goes `gain` further from its own middle
    pose (the arms `arms`, the head `head`), the feet stand `wide` times as wide and the legs lean to them, and each move
    rushes into its beat and sits there (`hit`, 0 to 0.9: how much of the time between beats is spent on them). Call it after
    the capture and before build(); it replaces the captured legs."""
    if m.unwrap:
        m._unwrap()
        m.unwrap = False
    n = max(8, int(round(m.length * 60)))
    poses, offs, soles, turns = [], [], [], []
    times = [min(m.length * i / n, m.length - 1e-6) if m.loop else m.length * i / n for i in range(n + 1)]
    sprung = m._sprung(times) if m.springs else {}
    m.springs = {}
    for i, t in enumerate(times):
        pose = {j: sprung[j][i] if j in sprung else ch.value(t) for j, ch in m.channels.items()}
        pose.setdefault("root", np.zeros(6))
        off = m.offset.value(t) if m.offset.keys else np.zeros(3)
        world = posekit.fk({j: _joint(v) for j, v in pose.items()}, tuple(off))
        spot = {}
        for key, part in (("rHip", "Right Leg"), ("lHip", "Left Leg")):
            cf = world[part]
            sole = cf[:3, :3] @ np.array([0.0, -1.0, 0.0]) + cf[:3, 3]
            low = min((cf[:3, :3] @ np.array([a, -1.0, b]) + cf[:3, 3])[1] for a in (-0.5, 0.5) for b in (-0.5, 0.5))
            f = -cf[:3, 2]
            spot[key] = np.array([sole[0], max(0.0, low), sole[2], math.degrees(math.atan2(-f[0], -f[2]))])
        body = world["Torso"][:3, :3]  # which way it faces, and how it leans from there (a turn has no middle pose)
        face = math.degrees(math.atan2(body[0][2], body[2][2]))
        turns.append(np.array([face, *_lean(posekit.ry(-face) @ body)]))
        poses.append(pose)
        offs.append(np.array(off, float))
        soles.append(spot)
    for key in ("rHip", "lHip"):  # the yaw runs on (no jump at half a turn)
        for i in range(1, n + 1):
            while soles[i][key][3] - soles[i - 1][key][3] > 180:
                soles[i][key][3] -= 360
            while soles[i][key][3] - soles[i - 1][key][3] < -180:
                soles[i][key][3] += 360
    for i in range(1, n + 1):
        while turns[i][0] - turns[i - 1][0] > 180:
            turns[i][0] -= 360
        while turns[i][0] - turns[i - 1][0] < -180:
            turns[i][0] += 360
    lean0 = np.mean([q[1:] for q in turns], axis=0)
    mid = {j: np.mean([q[j] for q in poses], axis=0) for j in poses[0]}
    omid = np.mean(offs, axis=0)
    grown = {"neck": np.array([head, 1.1, head, 1, 1, 1]),
             "rShoulder": np.array([arms, 1.0, arms, 1, 1, 1]), "lShoulder": np.array([arms, 1.0, arms, 1, 1, 1])}

    def at(series, t):
        x = min(max(t / m.length, 0.0), 1.0) * n
        i = min(int(x), n - 1)
        return series(i) + (series(i + 1) - series(i)) * (x - i)

    def fn(t, pose, off):
        t = t - hit * beat / (2 * math.pi) * math.sin(2 * math.pi * t / beat)
        t = t % m.length if m.loop else min(max(t, 0.0), m.length)
        for j in mid:
            if j in grown:
                pose[j] = mid[j] + (at(lambda i: poses[i][j], t) - mid[j]) * grown[j]
        turn = at(lambda i: turns[i], t)
        body = posekit.ry(turn[0] * yaw) @ _unlean(lean0 + (turn[1:] - lean0) * gain)
        pose["root"] = np.array([*posekit.euler(body), 0.0, 0.0, 0.0], float)
        o = at(lambda i: offs[i], t)
        y = o[1] * hop if o[1] > 0 else o[1] * gain
        off[:] = (omid[0] + (o[0] - omid[0]) * gain, y, omid[2] + (o[2] - omid[2]) * gain)
        for key, side in SIDES.items():
            f = at(lambda i: soles[i][key], t)
            angles, slide = _leg(side, (omid[0] + (f[0] - omid[0]) * wide, f[1] * hop, omid[2] + (f[2] - omid[2]) * wide), f[3],
                                 tuple(pose["root"][:3]), tuple(off))
            pose[key] = np.array([*angles, *slide], float)

    if not m.offset.keys:
        m.offset.add(0.0, np.zeros(3), "smooth")
    m.extra(fn)
    return m


def _lean(r):
    """A small turn as a vector (its axis, as long as its angle in degrees)."""
    a = math.acos(max(-1.0, min(1.0, (np.trace(r) - 1) / 2)))
    if a < 1e-6:
        return np.zeros(3)
    v = np.array([r[2][1] - r[1][2], r[0][2] - r[2][0], r[1][0] - r[0][1]])
    return v / (2 * math.sin(a)) * math.degrees(a)


def _unlean(v):
    a = math.radians(float(np.linalg.norm(v)))
    if a < 1e-9:
        return np.identity(3)
    x, y, z = np.array(v) / np.linalg.norm(v)
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.identity(3) + math.sin(a) * k + (1 - math.cos(a)) * (k @ k)


def _joint(v):
    return J(tuple(v[:3]), tuple(v[3:]))


__all__ = ["feet", "sway", "breathe", "fade", "fidget", "punch"]
