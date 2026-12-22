"""Two bodies fighting with swords, posed in the world and not in joints.

A fighter is keyed by where things ARE (studs in the set, y up): the hips, the two feet, the sword hand, the way the blade
points, the other hand, the head. Every frame is solved from those, so feet stay where they were put, two blades can meet in
one point, and a swing is an arc of the blade and never a blend of joint angles.

    f = Fighter("DeathSam_victim", LENGTH, yaw=0, home=(0, 2.5))
    f.step("r", 0.0, 0.6, 1.6)                 # the right foot stands here from the start
    f.step("r", 2.1, 0.8, 2.6, dur=0.22)       # and lands here at 2.1
    f.key(0.0, at=(0, 2.0), stoop=14, hand=(0.4, 3.6, 0.9), blade=(-0.4, 1, -0.8), left="grip", head=(-6, 0, 0))
    f.key(0.4, "out", hand=...)                # what is left out keeps its last value
    m = f.motion()

The blade lies along the fist's own forward (-z), square to the arm: hold the sword with an offset only."""

import math

import numpy as np

import posekit
from animlib import J
from cinema.footwork import _leg
from motion import Motion, _ease

RATE = 30
SLIDE = 0.8  # how far the sword arm may come off its shoulder to hold the blade where it was asked
GRIP = 0.62  # the other hand's place on the hilt, behind the sword hand


def unit(v):
    v = np.asarray(v, float)
    return v / max(1e-9, np.linalg.norm(v))


def arm(side, torso, hand, world, most):
    """The arm value that puts this side's fist on `hand`, turned `world` (None: straight from the shoulder, no twist), sliding
    at most `most` studs off its shoulder."""
    turn = torso[:3, :3]
    shoulder = (torso @ np.array([side * 1.5, 1.0, 0.0, 1.0]))[:3]
    if world is None:
        d = unit(turn.T @ (np.asarray(hand, float) - shoulder))
        rest = np.array([0.0, -1.0, 0.0])
        axis, dot = np.cross(rest, d), float(rest @ d)
        k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
        local = np.eye(3) + k + k @ k / max(0.02, 1 + dot)
    else:
        local = turn.T @ world
    angles = tuple(posekit.euler(local))
    joint, part = ("rShoulder", "Right Arm") if side > 0 else ("lShoulder", "Left Arm")
    local_arm = posekit.fk({joint: J(angles)})
    fist = (local_arm[part] @ np.array([0.0, -1.0, 0.0, 1.0]))[:3] - local_arm["Torso"][:3, 3]
    slide = turn.T @ (np.asarray(hand, float) - torso[:3, 3]) - fist
    far = float(np.linalg.norm(slide))
    if far > most:
        slide = slide * (most / far)
    return J(angles, tuple(float(x) for x in slide))


class Fighter:
    def __init__(self, name, length, yaw=0.0, home=(0.0, 0.0), note=""):
        self.name, self.length, self.yaw, self.home, self.note = name, length, float(yaw), np.array(home, float), note
        self.keys = []
        self.feet = {"r": [], "l": []}

    def key(self, t, ease="smooth", **values):
        self.keys.append((float(t), ease, values))
        return self

    def step(self, foot, t, x, z, yaw=None, dur=0.26, lift=0.34):
        """The foot lands at (x, z) at t, having left the ground `dur` before (the first one just stands there)."""
        self.feet[foot].append((float(t), np.array([x, z], float), yaw, dur, lift))
        return self

    # --- the values at a moment ------------------------------------------------------------------------------------

    def _track(self, name, default):
        rows = [(t, e, v[name]) for t, e, v in self.keys if name in v]
        rows.sort(key=lambda r: r[0])
        return rows or [(0.0, "smooth", default)]

    def _value(self, rows, t, direction=False):
        if t <= rows[0][0]:
            return rows[0][2]
        for (t0, _, a), (t1, ease, b) in zip(rows, rows[1:]):
            if t <= t1:
                if isinstance(a, str) or isinstance(b, str):
                    return a if t < t1 else b
                u = (t - t0) / max(1e-6, t1 - t0)
                u = u * u * (3 - 2 * u) if ease == "smooth" else _ease(ease, u)
                a, b = np.asarray(a, float), np.asarray(b, float)
                if direction:  # (along the arc between the two, at an even pace)
                    a, b = unit(a), unit(b)
                    dot = float(np.clip(a @ b, -1, 1))
                    angle = math.acos(dot)
                    if angle < 1e-3:
                        return b
                    return (math.sin((1 - u) * angle) * a + math.sin(u * angle) * b) / math.sin(angle)
                return a + (b - a) * u
        return rows[-1][2]

    def _foot(self, side, t):
        rows = sorted(self.feet[side], key=lambda r: r[0])
        place, yaw, lift = rows[0][1], rows[0][2], 0.0
        for t1, at, turn, dur, high in rows[1:]:
            if t >= t1:
                place, yaw = at, turn if turn is not None else yaw
            elif t > t1 - dur:
                u = (t - t1 + dur) / dur
                e = u * u * (3 - 2 * u)
                lift = high * math.sin(math.pi * u)
                if turn is not None:
                    yaw = (yaw if yaw is not None else turn) * (1 - e) + turn * e
                place = place + (at - place) * e
                break
            else:
                break
        return place, yaw, lift

    # --- the solve ---------------------------------------------------------------------------------------------------

    def motion(self):
        m = Motion(self.name, self.length, note=self.note)
        c, s = math.cos(math.radians(self.yaw)), math.sin(math.radians(self.yaw))
        turn_in = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])  # the world's way to the body's own
        home = np.array([self.home[0], 0.0, self.home[1]])

        def point(p):
            return turn_in @ (np.asarray(p, float) - home)

        rows = {
            "at": self._track("at", (self.home[0], self.home[1])),
            "drop": self._track("drop", 0.2),
            "stoop": self._track("stoop", 0.0),
            "turn": self._track("turn", 0.0),
            "roll": self._track("roll", 0.0),
            "hand": self._track("hand", (0.6, 2.2, 0.0)),
            "blade": self._track("blade", (0, 0, -1)),
            "left": self._track("left", "grip"),
            "head": self._track("head", (0, 0, 0)),
            "kneel": self._track("kneel", 0.0),
        }
        count = int(round(self.length * RATE))
        for i in range(count + 1):
            t = i / RATE
            v = {k: self._value(r, t, k == "blade") for k, r in rows.items()}
            stoop, turn, roll = float(v["stoop"]), float(v["turn"]), float(v["roll"])
            root = (-stoop, turn, roll)
            at = point((v["at"][0], 0.0, v["at"][1]))
            hip = (posekit.fk(dict(root=root))["Torso"] @ np.array([0.0, -1.0, 0.0, 1.0]))[:3]
            rest = (posekit.fk({})["Torso"] @ np.array([0.0, -1.0, 0.0, 1.0]))[:3]
            off = np.array([at[0], -float(v["drop"]), at[2]]) + rest - hip
            joints = dict(root=root)
            kneel = float(v["kneel"])
            for side, foot, joint in ((1, "r", "rHip"), (-1, "l", "lHip")):
                place, yaw, lift = self._foot(foot, t)
                rel = point((place[0], 0.0, place[1]))
                socket = posekit.hip_world(side, root, off)
                down = max(0.5, float(socket[1]))
                pitch = math.degrees(math.atan2(-(rel[2] - socket[2]), down))
                spread = math.degrees(math.atan2(rel[0] - socket[0], down)) * 0.8
                heading = turn if yaw is None else yaw
                if kneel > 0:
                    # one knee, the way it reads on this body (docs/agent-memory/r6-one-knee.md): the front leg is its
                    # shin, near upright ahead of the hip; the other goes down and back to its knee
                    goal = -46.0 if side < 0 else 6.0
                    ahead = down * math.tan(math.radians(46.0)) if side < 0 else -0.95
                    rel = rel * (1 - kneel) + np.array([socket[0], 0.0, socket[2] + ahead]) * kneel
                    pitch, spread = pitch * (1 - kneel) + goal * kneel, spread * (1 - kneel)
                pitch = max(-52.0, min(52.0, pitch))
                up = lift + 0.42 * abs(math.sin(math.radians(pitch)))
                leg = _leg(side, (rel[0], up, rel[2]), heading, root, off, pitch, spread)
                joints[joint] = J(tuple(leg[:3]), tuple(leg[3:]))
            hand = point(v["hand"])
            blade = unit(turn_in @ np.asarray(v["blade"], float))
            legs = {k: joints[k] for k in ("root",)}
            torso = posekit.fk(legs, off)["Torso"]
            shoulder = (torso @ np.array([1.5, 1.0, 0.0, 1.0]))[:3]
            way = hand - shoulder
            way = way - blade * float(way @ blade)
            way = unit(way) if np.linalg.norm(way) > 0.05 else unit(-torso[:3, 1] - blade * float(-torso[:3, 1] @ blade))

            # the arm's whole turn is known (down the arm: `way`; out of the fist: the blade): no search
            joints["rShoulder"] = arm(1, torso, hand, np.column_stack([np.cross(way, blade), -way, -blade]), SLIDE)
            left = v["left"]
            if isinstance(left, str):
                spot = hand - blade * GRIP
            else:
                spot = point(left)
            joints["lShoulder"] = arm(-1, torso, spot, None, 0.6)
            head = v["head"]
            m.key(round(t, 4), "linear", offset=tuple(float(x) for x in off), neck=tuple(float(x) for x in head), **joints)
        return m
