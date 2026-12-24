"""Strolls, each copied from its reference (art/refs/emotes/<clip>.toml). A stroll is two clips: `<name>`, played
standing still (a loop), and `<name>Walk`, a walk cycle the game plays instead of its own walk and run while the
stroll lasts (LocomotionController), the body walking by itself at the stroll's pace (Controllers/StrollWalker).
The cycles are the game's own (locomotion.Cycle): soles that hold where they land."""

import math

import locomotion
from animlib import J
from emotes.groove import feet, sway
from motion import Motion


# Griddy (clip griddy + griddyWalk, item emote_griddy): rebuilt 2026-11-16 in emotes/griddy.py (importing it builds
# both clips); the first, motion-captured build is kept in emotes/griddy_mocap.py.
from emotes import griddy  # noqa: E402,F401


# The four other walks (2026-10-21: they walk by themselves now, Controllers/StrollWalker, and the old gait.py
# cycles slid their soles a stud and more each step): the game's own cycles, each at its stroll's pace (Cosmetics
# `pace`; the game moves a cycle on by the ground covered, so the pace sets only how quick the steps come). The
# standing clips are here too since 2026-12-24.
def _period(stance, pace):
    """Seconds a cycle takes at this pace, to the nearest whole frame (60 a second), so the loop closes on a frame."""
    return round(locomotion.TRAVEL / stance / pace * 60) / 60


def _cycle(name, pace, stance, lift, upper, note, kind=locomotion.Cycle):
    kind(name, _period(stance, pace), stance, lift, upper=upper, note=note).build()


# The Long Climb (theLongClimbWalk; Subaru's stair climb, the owner's Q24/Q38): an endless stair that is not
# there, at 5 studs a second; the knees brought up high as onto a step, the body leaning into the climb and
# pushing up off each foot, both arms pumping hard against the legs, the head down. Its green steps under each
# footfall and the giant grin behind are its effect (Controllers/EmoteFx).
def climb_upper(phase):
    bob = locomotion.twice(phase, 0.3)  # +1 pushed up over the planted foot, -1 as the next lands
    yaw = -6.0 * locomotion.cyc(phase, 0.03)
    body = dict(
        root=(-14.0 - 3.0 * bob, 1.5 * yaw, 4.0 * locomotion.cyc(phase, 0.12)),
        neck_world=(-10.0, 0.3 * yaw, 0.0),
        offset=(0.08 * locomotion.cyc(phase, 0.1), -0.06 + 0.07 * bob, 0.0),
    )
    body.update(locomotion.arms(phase, swing=38, base=16, out=5, arc=5, lift=0.12, forward=0.18, lag=0.04, across=6))
    return body


class _Climb(locomotion.Cycle):
    """The swinging foot goes up early and high, out in front (the knee brought up onto the next step), then
    comes straight down onto it; the leg may fold as deep as the checks allow."""

    max_sink = 0.58

    def lift_at(self, u):
        # (soft at both ends, so the foot neither snaps off the floor nor slaps down: the old sin(pi u^1.25) came
        # down at full speed and the loop hitched at its seam, 2026-10-24)
        return self.lift * math.sin(math.pi * u**0.85) ** 1.3


_cycle("theLongClimbWalk", 5.0, 0.52, 1.15, climb_upper,
       "Climbing an endless stair: high knees, leaning in, pushing up off each foot, the arms pumping.", kind=_Climb)


# Mushroom Stroll (mushroomStrollWalk): an easy, unbothered walk at 4.5 studs a second, the stick over the right
# shoulder (a mushroom tied to it: the arm of the standing clip), the other arm swinging a little, the head
# bobbing along.
STICK_ARM = J((72, 0, -14), (-0.15, 0.1, -0.1))


def mushroom_upper(phase):
    bob = locomotion.twice(phase, 0.3)
    yaw = 3.0 * locomotion.cyc(phase, 0.05)
    body = dict(
        root=(3.0 + 1.6 * bob, 2.2 * yaw, 5.0 * locomotion.cyc(phase, 0.1)),
        neck_world=(1.0 - 4.0 * bob, -0.4 * yaw, -4.0 * locomotion.cyc(phase, 0.22)),
        offset=(0.13 * locomotion.cyc(phase, 0.12), -0.06 + 0.05 * bob, 0.0),
        rShoulder=STICK_ARM,
    )
    body["lShoulder"] = locomotion.arms(phase, swing=30, base=2, out=4, arc=2, lift=0.02, forward=0.04, lag=0.08)["lShoulder"]
    return body


_cycle("mushroomStrollWalk", 4.5, 0.6, 0.3, mushroom_upper,
       "An easy, unbothered walk with a stick over the shoulder, the other arm swinging a little.")


# Walk It Off (walkItOff + walkItOffWalk, item emote_walk_it_off; the owner, 2026-12-22: "a new emote where you walk
# menacingly while you get hit constantly with dismantles from jjk, you cant see them but you see your blood coming out";
# refs: walkItOff.toml). A slow, heavy walk straight ahead that nothing stops: the head low and held on whoever is in
# front while the body under it is cut from every side. The cuts are never seen, only what they do: each knocks the
# torso the way it went and throws the near arm, in two frames, and the body has pulled itself straight again before
# the next. HITS is (when in the cycle, pitch, yaw, roll, right arm, left arm): the effect sprays its blood at the same
# moments and the same ways (Controllers/EmoteFx/WalkItOff HITS: keep the two together).
HITS = (
    (0.07, 5.0, 20.0, -7.0, -26.0, 4.0),  # across the chest from the right: the right shoulder thrown back
    (0.29, -13.0, -6.0, 3.0, 12.0, 14.0),  # in the back, low: folded forward a moment
    (0.46, 3.0, -22.0, 9.0, 5.0, -30.0),  # the left shoulder
    (0.68, 12.0, 6.0, -5.0, -14.0, -10.0),  # up the front: the chest knocked up
    (0.86, -5.0, 14.0, 11.0, 18.0, -6.0),  # the right side, under the arm
)


def _knock(since, rise, fall):
    """0 .. 1 .. 0: how much of a cut's knock is left `since` seconds after it (a snap out, a pull back past
    straight, still)."""
    if since < 0:
        return 0.0
    if since < rise:
        return locomotion.smoothstep(since / rise)
    s = (since - rise) / fall
    return math.exp(-3.2 * s) * math.cos(2.4 * s)


def _knocked(at, period, hits):
    """The sum of every cut's knock at `at` seconds into a loop `period` long: pitch, yaw, roll, right arm, left arm,
    and how hard the body is shaken in all."""
    total = [0.0] * 5
    shaken = 0.0
    for hit in hits:
        for turn in (0, 1):  # (the last cut's end runs on into the next turn of the loop)
            k = _knock(at - hit[0] * period + turn * period, 0.045, 0.2)
            shaken += abs(k)
            for i in range(5):
                total[i] += k * hit[i + 1]
    return (*total, shaken)


WALK_PERIOD = _period(0.62, 3.6)


def walk_it_off_upper(phase):
    pitch, yaw, roll, right, left, shaken = _knocked(phase * WALK_PERIOD, WALK_PERIOD, HITS)
    bob = locomotion.twice(phase, 0.3)
    sway = -5.0 * locomotion.cyc(phase, 0.04)
    body = dict(
        root=(-9.0 - 1.0 * bob + pitch, sway + yaw, 2.5 * locomotion.cyc(phase, 0.12) + roll),
        # (the head hardly moves: low, the eyes up from under the brow, on whoever is in front)
        neck_world=(-17.0 + 0.3 * pitch, 0.22 * yaw, 0.35 * roll + 1.5 * locomotion.cyc(phase, 0.16)),
        offset=(0.07 * locomotion.cyc(phase, 0.12), -0.1 + 0.05 * bob - 0.02 * min(shaken, 2.0), 0.0),
    )
    body.update(locomotion.arms(phase, swing=13, base=5, out=9, arc=3, lift=0.02, forward=0.04, lag=0.09, across=5))
    for key, knock, side in (("rShoulder", right, 1), ("lShoulder", left, -1)):
        angles, slide = body[key]["r"], body[key]["p"]
        body[key] = J((angles[0] + knock, angles[1], angles[2] + side * 0.45 * abs(knock)), tuple(slide))
    return body


_cycle("walkItOffWalk", 3.6, 0.62, 0.26, walk_it_off_upper,
       "A slow, heavy walk, the head low, the body knocked about by cuts nobody sees and never slowed.")

# Standing (met by a wall): the same stare, the feet still, the cuts still landing.
STAND = 3.0
STAND_HITS = tuple((at * 0.98, *rest) for at, *rest in HITS)
_stand = Motion("walkItOff", STAND, loop=True, note="Standing square, the head low, knocked about by cuts nobody sees.")
for _i in range(91):
    _t = _i * STAND / 90
    if _i == 90:
        break
    _p, _y, _r, _ra, _la, _ = _knocked(_t, STAND, STAND_HITS)
    _b = math.sin(2 * math.pi * _t / STAND)
    _stand.key(
        _t, "linear", offset=(0.0, -0.03 + 0.01 * _b, 0.0), root=(-7 + 0.8 * _b + _p * 0.8, _y * 0.8, _r * 0.8),
        neck=(-6 - 0.5 * _p, -0.6 * _y, -0.5 * _r),
        rShoulder=J((5 + _ra, -5, 9 + 0.45 * abs(_ra))), lShoulder=J((5 + _la, 5, -9 - 0.45 * abs(_la))),
    )
feet(_stand, right=(0.78, 0.1), left=(-0.78, -0.2), out=(-20, 20))
_stand.build()


# The Long Climb, standing (met by a wall): the same stair on the spot. Each step is a push: the knee thrown up to the chest,
# the body hauled over the foot that is down, the opposite arm driven up, a sag at the bottom before the next.
_climb = Motion("theLongClimb", 1.84, loop=True, note="Climbing a stair on the spot: high knees, hauled up over each step, the "
                "arms driving, a blank stare.")
for _i in range(4):
    _t, _s = _i * 0.46, (1 if _i % 2 == 0 else -1)  # the right knee is up on the even ones
    _climb.key(round(_t + 0.24, 3), "out", offset=(-0.24 * _s, 0.02, -0.1), root=(-8, 13 * _s, 9 * _s), neck=(4, -10 * _s, -6 * _s),
               rShoulder=J((-34 if _s > 0 else 78, 0, 10)), lShoulder=J((78 if _s > 0 else -34, 0, -10)))
    _climb.key(round((_t + 0.46) % 1.84, 3), "in", offset=(0.02 * _s, -0.34, 0.02), root=(-24, 3 * _s, 2 * _s), neck=(-2, -2 * _s, 0),
               rShoulder=J((6, 0, 9)), lShoulder=J((6, 0, -9)))
_climb.follow("neck", 3.0, 0.65).follow(("rShoulder", "lShoulder"), 5.0, 0.7)
feet(_climb, right=(0.6, 0.0), left=(-0.6, 0.0), out=(-6, 6),
     steps=[(1 if _i % 2 == 0 else -1, _i * 0.46 + 0.02, _i * 0.46 + 0.44, (0.6 if _i % 2 == 0 else -0.6, 0.0), 0.95, None, (0.6 if _i % 2 == 0 else -0.6, -1.45)) for _i in range(4)])
_climb.build()

# Mushroom Stroll, standing: the stick over the shoulder, a hip out, the free hand on it, rocking from foot to foot as if to a
# tune, looking about (never far to the stick's side: the head would go into it).
_mush = Motion("mushroomStroll", 3.2, loop=True, note="A stick over the shoulder, a hand on the hip, rocking from hip to hip, looking about.")
for _t, _look, _nod in ((0.0, 0, 2), (0.8, 18, -4), (1.6, 22, 5), (2.4, -4, -3)):
    _mush.key(_t, "smooth", root=(3, 0, 0), neck=(_nod, _look, 0), rShoulder=STICK_ARM, lShoulder=J((10, 0, -14)))
sway(_mush, period=1.6, x=0.24, roll=8, twist=6, dip=0.1, head=0.6, arms=0, late=0.16)
feet(_mush, right=(0.74, -0.15), left=(-0.72, 0.15), out=(-22, 18))
_mush.build()
