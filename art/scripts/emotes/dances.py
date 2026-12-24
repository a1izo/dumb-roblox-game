"""Looping dances, each copied from its reference (art/refs/emotes/<clip>.toml): the source, the segment
copied, its tempo and the beats the keys below land on.

Dances keep time with one another in the game (a loop starts on the server's beat), and each loop is a whole
number of beats of its own song's tempo, so the owner can put the right music under it.
"""

import math

import posekit
from animlib import J
from emotes import mocap
from emotes.groove import feet, punch, sway
from emotes.kit import Clock, beats, reach
from motion import Motion


def _close_turn(m):
    """A loop whose angles end on another spelling of the start (a turn on the spot carries the X-Y-Z angles over
    to their other branch, x+180, 180-y, z+180, or whole turns on): the loop would spin back to the first key's
    spelling at the seam. A key at the very end, the first pose spelt the way the last key is, carries it on round
    instead (the same rotation, so nothing jumps when the loop starts again). The angles are unwrapped first (as
    build does), so the last key is where the loop really ends up."""
    if m.unwrap:
        m._unwrap()
    for channel in m.channels.values():
        first, last = channel.keys[0][1], channel.keys[-1][1]
        x, y, z = first[:3]
        best = None
        for spelt in ((x, y, z), (x + 180.0, 180.0 - y, z + 180.0)):
            near = [spelt[a] + 360.0 * round((last[a] - spelt[a]) / 360.0) for a in range(3)]
            gap = sum((near[a] - last[a]) ** 2 for a in range(3))
            if best is None or gap < best[0]:
                best = (gap, near)
        near = best[1]
        if any(abs(near[a] - first[a]) > 1e-6 for a in range(3)):
            end = first.copy()
            end[:3] = near
            channel.add(m.length, end, "smooth")


# Bye Bye Bye (clip puppetPop, item emote_puppet_pop) ------------------------------------------------------
# The chorus routine of the 2000 music video (choreography by Darrin Henson), as the 2024 trend dances it:
# "hey" arm flicks, the arms crossed at the face and flung open, the head tilt, the hands pulled to the chest
# and pushed out palms first (bye, bye, bye) and spread wide, then hands on the hips with knee pops and a
# look over the shoulder, the wide-stance bounce, and the swing up to the raised fist with stomping knees.
# Motion-captured (2026-10-17, owner's note: real weight, fluid legs, arms not pulled in) from the mirrored
# front-facing breakdown (refs: puppetPop.toml, mocap/puppetPop.json), 4.00-10.94 s at 15 frames a second,
# 173 bpm: 20 beats of the routine, then two beats easing home into the first pose.
B = beats(173)
clock = Clock(4.0, 173)
at = clock.at
bye = Motion("puppetPop", 22 * B, loop=True, note="Bye Bye Bye: the chorus routine (arm flicks, palms out, hips, the fist).", unwrap=True)
mocap.capture(bye, "puppetPop", clock.start, 0.0, at(4.0 + 20 * B))
punch(bye, beats(173), gain=1.3, hit=0.6)
bye.build()

# The Classic (clip theClassic, item emote_the_classic) ---------------------------------------------------------
# Fortnite's Default Dance, the game's own animation filmed on green screen (refs: theClassic.toml,
# mocap/theClassic.json, 10 frames a second over 0-7.2 s): the arms pumping across the body by turns as the feet
# step, the elbows rolling, the hands thrown up by the head, the arms swinging down and back, the hand on the hip
# with the thumb out, a point. The whole routine (0.3-5.6 s, up to the point; after it the arms fold back across
# the chest, the game's outro) at 100 bpm, then 0.7 s easing home into its first pose.
clock = Clock(0.3, 100)
at = clock.at
classic = Motion("theClassic", 10 * beats(100), loop=True, note="Fortnite's Default Dance: the pumping arms, the "
                 "rolls, the hands up, the swing, the thumb.", unwrap=True, floor=True)
mocap.capture(classic, "theClassic", clock.start, 0.0, at(5.6))
punch(classic, beats(100) / 2, gain=1.35, hit=0.6)
classic.build()

# Take the L (clip takeTheL, item emote_take_the_l) ---------------------------------------------------------
# Fortnite's Take the L, the game's own animation filmed on green screen (refs: takeTheL.toml, mocap/takeTheL.json,
# 10 frames a second over 0-2.4 s): the right hand up at the forehead in an L the whole time, hopping from foot
# to foot, the free leg kicked out to the side on every other hop. Its cycle is 0.8 s (a kick each way), and it
# loops as the game's does: two cycles, 4 beats at 150 bpm, the last frame flowing back into the first.
take_l = Motion("takeTheL", 4 * beats(150), loop=True, note="Fortnite's Take the L: the L at the forehead, hopping "
                "foot to foot, kicking out.", unwrap=True, floor=True)
mocap.capture(take_l, "takeTheL", 0.0, 0.0, 1.5)
punch(take_l, beats(150), gain=1.35, hit=0.45, arms=1.0)
take_l.build()

# Bounce Pump (clip bouncePump, item emote_bounce_pump) -----------------------------------------------------
# Fortnite's Orange Justice, the game's own animation filmed on green screen (refs: bouncePump.toml,
# mocap/bouncePump.json, 10 frames a second over 2.0-9.1 s): the arms swung low and across the body as a leg
# swings out, side to side and bouncing, the hands thrown up and shaken, the arms crossed and pumped at the
# waist, the wide low step. The routine repeats every 6.5 s (source 2.3 s matches 8.8 s): 16 beats at 148 bpm.
clock = Clock(2.3, 148)
at = clock.at
pump = Motion("bouncePump", 16 * beats(148), loop=True, note="Fortnite's Orange Justice: low swings across the body, "
              "the leg out, hands up, the crossed pump.", unwrap=True, floor=True)
mocap.capture(pump, "bouncePump", clock.start, 0.0, at(8.7))
punch(pump, beats(148), gain=1.25, hit=0.5)
pump.build()

# Bunny Ears (clip bunnyEars, item emote_bunny_ears) --------------------------------------------------------
# Caramelldansen (the 2008 anime meme dance; refs: bunnyEars.toml, a real dancer from the front): both hands up on the
# head, flapping like ears on every beat, the hips thrown from side to side. Keyed on the reference's beats since 2026-12-24:
# the capture had the hips barely moving, and the hips are the dance. 4 beats at the song's 165 bpm.
B = beats(165)
bunny = Motion("bunnyEars", 4 * B, loop=True, note="Caramelldansen: hands on the head flapping like ears, the hips thrown "
               "from side to side.")
EAR_R, EAR_L = reach(1, (1.12, 2.2, -0.2), direction=(-0.15, 1.0, -0.1)), reach(-1, (-1.12, 2.2, -0.2), direction=(0.15, 1.0, -0.1))
FLAP_R, FLAP_L = reach(1, (1.75, 1.85, -0.5), direction=(0.45, 0.8, -0.5)), reach(-1, (-1.75, 1.85, -0.5), direction=(-0.45, 0.8, -0.5))
for i in range(4):
    s = 1 if i % 2 == 0 else -1
    bunny.key(round(i * B, 4), "out", offset=(0, -0.2, 0), root=(-5, 0, 0), neck=(4, 0, 0),
              rShoulder=EAR_R if s > 0 else FLAP_R, lShoulder=FLAP_L if s > 0 else EAR_L)
    bunny.key(round((i + 0.5) * B, 4), "smooth", offset=(0, -0.04, 0), root=(0, 0, 0), neck=(-2, 0, 0), rShoulder=FLAP_R, lShoulder=FLAP_L)
sway(bunny, period=2 * B, x=0.42, roll=13, twist=9, dip=0.05, head=0.45, late=0.05, arms=0, phase=0.25, sharp=0.6)
feet(bunny, right=(0.62, 0), left=(-0.62, 0), out=(-10, 10))
bunny.build()

# Jackpot Shuffle (clip jackpotShuffle, item emote_jackpot_shuffle) -----------------------------------------
# Hakari's dance (Jujutsu Kaisen, to "Tuca Donka"; refs: jackpotShuffle.toml, a real dancer from the front): feet planted
# wide, both fists up beside the head, the hips swung hard to a side with a double bounce, then to the other, the fists pumping
# against them. Keyed on the reference's beats since 2026-12-24 (the capture's hips barely moved). 8 beats at 150 bpm.
B = beats(150)
jackpot = Motion("jackpotShuffle", 8 * B, loop=True, note="Hakari's dance: fists up by the head, the hips swung hard side to "
                 "side with a double bounce.")
for i in range(8):
    s = 1 if (i // 2) % 2 == 0 else -1  # two bounces to a side
    first = i % 2 == 0
    fist = 0.0 if first else 0.16
    jackpot.key(round(i * B, 4), "out" if first else "smooth", offset=(0.5 * s if first else 0.4 * s, -0.34 if first else -0.26, 0),
                root=(-6, 16 * s, 15 * s if first else 11 * s), neck=(5, -14 * s, -5 * s),
                rShoulder=reach(1, (1.35 - 0.12 * s, 2.1 + 0.2 * s - fist, -0.45), direction=(-0.15, 1.0, -0.25)),
                lShoulder=reach(-1, (-1.35 - 0.12 * s, 2.1 - 0.2 * s - fist, -0.45), direction=(0.15, 1.0, -0.25)))
    jackpot.key(round((i + 0.5) * B, 4), "smooth", offset=(0.36 * s if first else 0.05 * s, -0.08, 0), root=(1, 8 * s, 8 * s if first else 0),
                neck=(-1, -8 * s, -3 * s if first else 0),
                rShoulder=reach(1, (1.35, 2.25, -0.4), direction=(-0.1, 1.0, -0.2)), lShoulder=reach(-1, (-1.35, 2.25, -0.4), direction=(0.1, 1.0, -0.2)))
jackpot.follow("neck", 4.0, 0.6).follow(("rShoulder", "lShoulder"), 6.0, 0.6)
feet(jackpot, right=(1.0, 0.02), left=(-1.0, 0.02), out=(-18, 18))
jackpot.build()

# Rat Dance (clip ratDance, item emote_rat_dance) -----------------------------------------------------------
# The Rat Dance trend (to Joyful's "Chess Type Beat"), danced at speed by a real dancer from the front (refs:
# ratDance.toml, mocap/ratDance.json, 15 frames a second over 11.2-14.4 s, the tutorial's "now speed it up"): the
# hands pulled up to the chest like a rat's paws and flicked, the cross-step, the wide bouncing step. It repeats
# every 1.13 s, two beats at 106 bpm; the cleanest repeat (from 13.2 s) loops.
clock = Clock(13.2, 106)
at = clock.at
rat = Motion("ratDance", 2 * beats(106), loop=True, note="The Rat Dance: paws at the chest, the cross-step, the wide "
             "bounce.", unwrap=True, floor=True)
mocap.capture(rat, "ratDance", clock.start, 0.0, at(13.2 + 2 * beats(106) - 1 / 15))
punch(rat, beats(106) / 2, gain=1.35, hit=0.55)
rat.build()

# Goal Celebration (clip goalCelebration, item emote_goal_celebration) --------------------------------------
# Cristiano Ronaldo's "SIUUU" (refs: goalCelebration.toml): the poses from a close shot of it at Real Madrid
# (about 4x slow motion), the timing at real speed. Three quick steps turning away, the take-off, a half turn in the
# air with the arms swung up, and the landing facing front again, the feet planted wide, the knees bent, the arms
# thrust down and back, the chest out and the head up for the shout, held. Keyed: a body in the air turning has no
# floor for the motion capture to stand it on.
goal = Motion("goalCelebration", 3.0, note="Ronaldo's SIUUU: steps turning away, a half turn in the air, the wide "
              "landing, arms thrust down and back, the shout.")
REST_R, REST_L = J((4, 0, 4)), J((4, 0, -4))
STAND_R, STAND_L = J((0, 0, 2)), J((0, 0, -2))
WIDE_R, WIDE_L = J((-4, 0, 24), (0, 0.28, 0)), J((-4, 0, -24), (0, 0.28, 0))  # knees bent: the legs slide up
DEEP_R, DEEP_L = J((-4, 0, 26), (0, 0.36, 0)), J((-4, 0, -26), (0, 0.36, 0))
THRUST_R, THRUST_L = J((-34, 0, 26), (0, 0.06, 0)), J((-34, 0, -26), (0, 0.06, 0))  # down, back and out
goal.key(0.0, "smooth", floor=True, root=(0, 0, 0), neck=(0, 0, 0), rShoulder=REST_R, lShoulder=REST_L,
         rHip=STAND_R, lHip=STAND_L)
# the steps, turning away from the front
for t, yaw, lead in ((0.2, 55, 1), (0.4, 115, -1), (0.58, 172, 1)):
    up = J((38, 0, 2 * lead), (0, 0.22, -0.05))
    goal.key(t, "smooth", floor=True, root=(-6, yaw, 0), neck=(-4, 0, 0),
             rShoulder=J((-24 * lead, 0, 8)), lShoulder=J((24 * lead, 0, -8)),
             rHip=up if lead > 0 else STAND_R, lHip=up if lead < 0 else STAND_L)
# the take-off: low on both feet, the arms swung back
goal.key(0.74, "in", floor=True, root=(-14, 180, 0), neck=(-6, 0, 0), rShoulder=J((-48, 0, 14)),
         lShoulder=J((-48, 0, -14)), rHip=J((-6, 0, 6), (0, 0.32, 0)), lHip=J((-6, 0, -6), (0, 0.32, 0)))
# in the air: up with the arms swung over the head, the half turn, coming down with them opening out
goal.key(0.96, "out", offset=(0, 2.1, 0), root=(4, 268, 0), neck=(10, 0, 0), rShoulder=J((150, 0, 36), (0, 0.12, 0)),
         lShoulder=J((150, 0, -36), (0, 0.12, 0)), rHip=J((34, 0, 8), (0, 0.18, 0)), lHip=J((12, 0, -6)))
goal.key(1.14, "in", offset=(0, 0.95, 0), root=(2, 340, 0), neck=(8, 0, 0), rShoulder=J((70, 0, 70)),
         lShoulder=J((70, 0, -70)), rHip=J((6, 0, 18)), lHip=J((6, 0, -18)))
# the landing, wide, and the shout
goal.key(1.26, "snap", floor=True, root=(-4, 360, 0), neck=(4, 0, 0), rShoulder=THRUST_R, lShoulder=THRUST_L,
         rHip=WIDE_R, lHip=WIDE_L)
goal.key(1.42, "smooth", floor=True, root=(7, 360, 0), neck=(18, 0, 0), rShoulder=THRUST_R, lShoulder=THRUST_L,
         rHip=DEEP_R, lHip=DEEP_L)
goal.key(2.3, "smooth", floor=True, root=(8, 360, 0), neck=(20, 0, 0), rShoulder=J((-36, 0, 27), (0, 0.06, 0)),
         lShoulder=J((-36, 0, -27), (0, 0.06, 0)), rHip=DEEP_R, lHip=DEEP_L)
# straightening up
goal.key(2.65, "smooth", floor=True, root=(0, 360, 0), neck=(4, 0, 0), rShoulder=J((-6, 0, 10)),
         lShoulder=J((-6, 0, -10)), rHip=J((0, 0, 8), (0, 0.06, 0)), lHip=J((0, 0, -8), (0, 0.06, 0)))
goal.key(3.0, "smooth", floor=True, root=(0, 360, 0), neck=(0, 0, 0), rShoulder=REST_R, lShoulder=REST_L,
         rHip=STAND_R, lHip=STAND_L)
goal.follow(("rShoulder", "lShoulder"), 3.2, 0.62)
goal.follow("neck", 2.6, 0.7)
punch(goal, 1.0, gain=1.25, arms=1.0, head=1.2, hit=0, wide=1.3)
goal.build()

# Boat Aura (clip boatAura, item emote_boat_aura) -----------------------------------------------------------
# The first version, back (the user's call of 2026-10-27, over the tutorial-keyed one of 2026-10-20; as made in
# be1ee4b, art/scripts/anims_emotes.py): aura farming, the feet set wide as if on a racing boat's bow, rocking with
# it, the face deadpan; a hand held out with the other sweeping under it, both fists rolling like a wheel, one arm
# forward and one back, a kiss blown each way, a point at the sky. 16 beats of 0.4 s (150 bpm).
boat = Motion("boatAura", 6.4, loop=True, note="Calm and deadpan on a boat's bow: the sweep, the rolling fists, the "
              "kisses, the point to the sky.")


def _rock(t):
    """The bow under him: a slow roll side to side, once every 8 beats."""
    return 3.0 * math.sin(2 * math.pi * t / 3.2)


_BOAT_LOW = (0, -0.06, 0)
_FORWARD = J((80, 0, -6), (-0.08, 0.06, -0.12))
for t, under in ((0.0, 0), (0.4, 1), (0.8, 0), (1.2, 1)):  # the sweep under the held hand
    boat.key(t, offset=_BOAT_LOW, root=(0, 0, _rock(t)), neck=(-2, 0, 0), rShoulder=_FORWARD,
             lShoulder=J((46 + 18 * under, 0, -24 + 54 * under), (0.12 * under, 0.04, -0.14)))
for i in range(4):  # the fists rolling over each other, carried left to right and back
    t = 1.6 + 0.4 * i
    side = (-1, 1, 1, -1)[i]
    roll = 1 if i % 2 == 0 else -1
    boat.key(t, offset=_BOAT_LOW, root=(0, 6 * side, _rock(t)), neck=(-2, 4 * side, 0),
             rShoulder=J((74 + 10 * roll, 0, -16 + 22 * side), (-0.12, 0.05, -0.16)),
             lShoulder=J((74 - 10 * roll, 0, 16 + 22 * side), (0.12, 0.05, -0.16)))
# one arm forward and one back
boat.key(3.2, "out", offset=_BOAT_LOW, root=(0, -8, _rock(3.2)), neck=(0, -6, 0),
         rShoulder=J((92, 0, 2), (0, 0.06, -0.1)), lShoulder=J((-34, 0, -12)))
boat.key(3.8, offset=_BOAT_LOW, root=(0, -8, _rock(3.8)), neck=(0, -6, 0),
         rShoulder=J((92, 0, 2), (0, 0.06, -0.1)), lShoulder=J((-34, 0, -12)))
# a kiss blown each way: the fingers to the lips, then thrown out
boat.key(4.1, offset=_BOAT_LOW, root=(0, 0, _rock(4.1)), neck=(2, 0, 0),
         rShoulder=J((118, 0, -30), (-0.28, 0.18, -0.22)), lShoulder=J((10, 0, -8)))
boat.key(4.35, "out", offset=_BOAT_LOW, root=(0, -10, _rock(4.35)), neck=(0, -14, 0),
         rShoulder=J((96, 0, 52), (0, 0.08, -0.06)), lShoulder=J((10, 0, -8)))
boat.key(4.6, offset=_BOAT_LOW, root=(0, 0, _rock(4.6)), neck=(2, 0, 0),
         rShoulder=J((20, 0, 8)), lShoulder=J((118, 0, 30), (0.28, 0.18, -0.22)))
boat.key(4.85, "out", offset=_BOAT_LOW, root=(0, 10, _rock(4.85)), neck=(0, 14, 0),
         rShoulder=J((20, 0, 8)), lShoulder=J((96, 0, -52), (0, 0.08, -0.06)))
# the point at the sky, the eyes up with it
boat.key(5.3, "out", offset=(0, -0.04, 0), root=(3, 0, _rock(5.3)), neck=(14, 0, 0),
         rShoulder=J((166, 0, 8), (0, 0.24, 0)), lShoulder=J((12, 0, -8)))
boat.key(5.9, offset=(0, -0.04, 0), root=(3, 0, _rock(5.9)), neck=(14, 0, 0),
         rShoulder=J((165, 0, 8), (0, 0.23, 0)), lShoulder=J((12, 0, -8)))
# (the head and the arms trail the body a little, as every emote of then did)
boat.follow("neck", 2.0, 0.72)
boat.follow(("rShoulder", "lShoulder"), 2.6, 0.62)
sway(boat, period=1.6, x=0.2, roll=6, twist=6, dip=0.12, arms=4)
feet(boat, right=(0.95, 0.1), left=(-0.95, -0.15))
boat.build()

# Office Party (clip officeParty, item emote_office_party) --------------------------------------------------
# The "I Want You Back" workplace trend: offices dancing *NSYNC's "I Want You Back" to Brotherhood's choreography
# (refs: officeParty.toml, mocap/officeParty.json), copied from a mirrored tutorial at half speed (video 1.0-17.2 s,
# a frame every 0.2 s, so 0.1 s of the real routine; flipped back to the real sides): the arms swung open, the
# shoulder rolls, the turn on the spot with the back to the room, the arm pumped up, the wide stance with the arms
# out. The routine comes back to its own pose after 6.4 s (real 1.5 s matches 7.9 s), which loops.
clock = Clock(1.5)
at = clock.at
party = Motion("officeParty", 6.4, loop=True, note="The I Want You Back office trend: swings, shoulder rolls, the "
               "turn, the pump, arms out.", unwrap=True, floor=True)
mocap.capture(party, "officeParty", clock.start, 0.0, at(7.8))
_close_turn(party)
punch(party, 0.2, gain=1.25, hit=0.3)
party.build()

# Animatronic Welcome (clip animatronicWelcome, item emote_sus_lean) ----------------------------------------
# "Join Us For a Bite" / "Can't wait to meet you": the FNAF animatronic dance as the viral Burger King worker does it
# (refs: animatronicWelcome.toml; the gestures and their timing from his clip, source 1.5-12.75 s): the arm out to
# one side beckoning, swung across to the other, a point, a spread hand waved by the face, both hands by the face,
# a point at you, the hand to the chest, both hands nibbling at the mouth, a heart at the chest. Keyed as a stage
# robot does it: each pose snapped into and held dead still, the head jerking a beat after the arms, the knees
# dipping stiffly on every beat. 16 beats at 100 bpm.
B = beats(100)
bot = Motion("animatronicWelcome", 16 * B, loop=True, note="A stage robot's welcome: beckon, point, jazz hands, the "
             "bite, the heart, each pose snapped and held.")
REST_BOT_L = J((4, 0, -6))
BOT_POSES = [  # (beat, root, neck, right arm, left arm)
    (0, (0, -30, 0), (0, -12, 6), reach(1, (2.5, 0.95, -0.7), direction=(0.6, 0.6, -0.5)), REST_BOT_L),  # beckon right
    (1, (0, -30, 0), (0, -12, -4), reach(1, (2.4, 1.25, -0.6), direction=(0.4, 0.8, -0.4)), REST_BOT_L),  # the flick
    (2, (0, -6, 0), (0, 10, 8), reach(1, (-1.0, 0.85, -1.4), direction=(-0.8, 0.2, -0.6)), REST_BOT_L),  # across
    (3, (0, 26, 0), (2, 16, 0), reach(1, (-1.3, 1.15, -1.2), direction=(-0.9, 0.2, -0.4)), REST_BOT_L),  # the point
    (4, (0, 26, 0), (2, 20, -6), reach(1, (-1.4, 1.1, -1.25), direction=(-0.9, 0.15, -0.4)), REST_BOT_L),
    (5, (0, 0, 0), (0, -8, 10), reach(1, (1.5, 1.55, -0.6), direction=(0.1, 0.9, -0.4)), REST_BOT_L),  # jazz hand
    (6, (0, 0, 0), (0, 8, -10), reach(1, (1.6, 1.6, -0.55), direction=(0.25, 0.9, -0.35)), REST_BOT_L),
    (7, (0, 0, 0), (2, 0, 8), reach(1, (1.5, 1.55, -0.6), direction=(0.1, 0.9, -0.4)),
     reach(-1, (-1.5, 1.55, -0.6), direction=(-0.1, 0.9, -0.4))),  # both hands by the face
    (8, (0, 0, 0), (2, 0, -8), reach(1, (1.6, 1.6, -0.55), direction=(0.25, 0.9, -0.35)),
     reach(-1, (-1.6, 1.6, -0.55), direction=(-0.25, 0.9, -0.35))),
    (9, (-2, 0, 0), (-2, 0, 0), reach(1, (0.6, 0.85, -1.9), direction=(-0.1, 0.1, -1.0)), REST_BOT_L),  # at you
    (10, (0, 0, 0), (0, 0, 6), reach(1, (0.15, 0.3, -0.75), direction=(-0.7, 0.3, -0.6)), REST_BOT_L),  # the chest
    (11, (2, 0, 0), (-6, 0, 10), reach(1, (0.45, 0.7, -1.05), direction=(-0.45, 0.6, -0.65)),
     reach(-1, (-0.45, 0.7, -1.05), direction=(0.45, 0.6, -0.65))),  # nibbling at the mouth
    (12, (2, 0, 0), (-6, 0, -10), reach(1, (0.42, 0.75, -1.02), direction=(-0.45, 0.6, -0.65)),
     reach(-1, (-0.42, 0.75, -1.02), direction=(0.45, 0.6, -0.65))),
    (13, (0, 0, 0), (0, 0, 10), reach(1, (0.18, 0.5, -1.05), direction=(-0.6, 0.4, -0.7)),
     reach(-1, (-0.18, 0.5, -1.05), direction=(0.6, 0.4, -0.7))),  # the heart
    (14, (0, 0, 0), (0, 0, -10), reach(1, (0.18, 0.5, -1.05), direction=(-0.6, 0.4, -0.7)),
     reach(-1, (-0.18, 0.5, -1.05), direction=(0.6, 0.4, -0.7))),
    (15, (0, -16, 0), (0, -6, 0), reach(1, (1.6, 0.4, -1.0), direction=(0.5, 0.3, -0.8)), REST_BOT_L),  # back round
]
for beat, root, neck, right, left in BOT_POSES:
    t = beat * B
    # snapped in over a quarter of a beat, the head a little after the arms, then held still to the next beat
    bot.key(round(t + B / 4, 4), "out", root=root, rShoulder=right, lShoulder=left, offset=(0, -0.05, 0))
    bot.key(round(t + B * 0.4, 4), "snap", neck=neck)
    bot.key(round(t + B * 0.95, 4), "hold", root=root, rShoulder=right, lShoulder=left, neck=neck, offset=(0, 0, 0))
_close_turn(bot)
sway(bot, period=2 * B, x=0.16, roll=6, twist=0, dip=0.12, head=0.5, late=0.06, arms=0, phase=0.2, sharp=1.0)
feet(bot, right=(0.72, 0.05), left=(-0.72, 0.05))
bot.build()

# Excuse Me, Sir (clip excuseMeSir, item emote_jumpstyle; LOOK UP plays excuseMeSirUp) -----------------------
# Billy Butcher's "excuse me, sir" (The Boys; the comic panel of him looking up with that grin, edited to Charlie's
# Inferno's "That Handsome Devil"; refs: excuseMeSir.toml). The loop is the edits' swagger: the weight bouncing
# on every beat, the shoulders rolling, the hands loose, the head turning slowly from side to side, looking for
# someone ("bro's looking for Homelander"). LOOK UP (any time) plays the panel: the face tipped back to the sky,
# the grin, and the whole body wobbling like the jelly edit, then level again.
B = beats(150)
sir = Motion("excuseMeSir", 4 * B, loop=True, note="Butcher's swagger: bouncing on the beat, shoulders rolling, "
             "looking round for someone.")
for i in range(8):  # every half beat
    t = i * B / 2
    down = i % 2 == 0
    side = 1 if (i // 2) % 2 == 0 else -1
    look = (-24, -10, 10, 24, 24, 10, -10, -24)[i]
    sir.key(round(t, 4), "sine", offset=(0.03 * side, -0.09 if down else -0.02, 0), root=(-2, 6 * side, 3 * side),
            neck=(-3 if down else 0, look, -3 * side),
            rShoulder=J((-10 + (6 if side > 0 else -4), 0, 7)), lShoulder=J((-10 + (6 if side < 0 else -4), 0, -7)))
sir.follow(("rShoulder", "lShoulder"), 2.4, 0.6)
sir.follow("neck", 1.8, 0.75)
sway(sir, period=2 * B, x=0.24, roll=8, twist=9, dip=0.1, head=0.8, arms=16)
feet(sir, right=(0.7, 0.1), left=(-0.72, -0.18))
sir.build()

up = Motion("excuseMeSirUp", 2.8, note="Excuse me, sir: the face tipped back to the sky with the grin, the body "
            "wobbling like jelly.")
up.key(0.0, "smooth", offset=(0, -0.05, 0), root=(-2, 0, 0), neck=(-2, 0, 0), rShoulder=J((-6, 0, 7)),
       lShoulder=J((-6, 0, -7)))
up.key(0.7, "out", offset=(0, -0.02, 0), root=(11, 0, 0), neck=(52, 0, 0), rShoulder=J((-14, 0, 10)),
       lShoulder=J((-14, 0, -10)))  # the slow look up
# the jelly wobble: side to side, quick and damped, the knees giving with it
for k in range(10):
    t = 0.8 + k * 0.13
    amp = 1.0 - 0.07 * k
    side = 1 if k % 2 == 0 else -1
    up.key(round(t, 4), "sine", offset=(0.04 * side * amp, -0.06 * amp, 0), root=(11, 3 * side * amp, 5 * side * amp),
           neck=(52, -2 * side * amp, -7 * side * amp), rShoulder=J((-14, 0, 10 + 6 * side * amp)),
           lShoulder=J((-14, 0, -10 + 6 * side * amp)))
up.key(2.2, "smooth", offset=(0, -0.02, 0), root=(10, 0, 0), neck=(50, 0, 0), rShoulder=J((-12, 0, 9)),
       lShoulder=J((-12, 0, -9)))
up.key(2.8, "smooth", offset=(0, 0, 0), root=(0, 0, 0), neck=(0, 0, 0), rShoulder=J((0, 0, 4)), lShoulder=J((0, 0, -4)))
up.follow(("rShoulder", "lShoulder"), 3.0, 0.5)
sway(up, period=0.8, x=0.12, roll=3, arms=6, t0=0.1, t1=2.6)
feet(up, right=(0.7, 0.1), left=(-0.72, -0.18))
up.build()


def _stand(m, t, ease, hop=0.0, x=0.0, **joints):
    """A key with the body resting on the floor for its legs (the lower sole down), lifted by `hop` (in the air)."""
    pose = {k: (v if isinstance(v, dict) else J(v)) for k, v in joints.items() if k in ("root", "rHip", "lHip")}
    ox, oy, oz = posekit.on_floor(pose, (x, 0.0, 0.0), floor=0.0)
    m.key(round(t, 4), ease, offset=(ox, oy + hop, oz), **joints)


# Two-Legged Bop (clip twoLeggedBop, item emote_two_legged_bop) ---------------------------------------------
# The dancing dogs (refs: twoLeggedBop.toml): a dog up on its hind legs, front paws tucked up high in front and
# pumping by turns, tottering from foot to foot on short quick steps, the hips swaying, the head bobbing and
# tilting with that proud look. 8 beats at 200 bpm.
B = beats(200)
dog = Motion("twoLeggedBop", 8 * B, loop=True, note="A dog on its hind legs: paws up pumping, tottering foot to "
             "foot, hips swaying, the head bobbing.")
PAW_R = reach(1, (0.85, 0.05, -1.2), direction=(-0.1, -0.5, -0.85))  # the paw hanging from a raised wrist
PAW_L = reach(-1, (-0.85, 0.05, -1.2), direction=(0.1, -0.5, -0.85))
PAW_R_UP = reach(1, (0.85, 0.35, -1.3), direction=(-0.1, -0.25, -0.95))
PAW_L_UP = reach(-1, (-0.85, 0.35, -1.3), direction=(0.1, -0.25, -0.95))
for i in range(8):
    side = 1 if i % 2 == 0 else -1  # the right foot steps on even beats
    t = i * B
    # the step: one foot up, the body tipped over the other, the paw on that side pumped up; then down on it, the knees giving
    dog.key(round(t + B * 0.3, 4), "out", offset=(-0.26 * side, -0.02, 0), root=(3, 7 * side, 11 * side), neck=(-4, -8 * side, -17 * side),
            rShoulder=PAW_R_UP if side > 0 else PAW_R, lShoulder=PAW_L_UP if side < 0 else PAW_L)
    dog.key(round((t + B) % (8 * B), 4), "in", offset=(0.02 * side, -0.2, 0), root=(-4, 2 * side, 2 * side), neck=(6, -2 * side, -6 * side),
            rShoulder=PAW_R, lShoulder=PAW_L)
dog.follow(("rShoulder", "lShoulder"), 4.0, 0.55)
dog.follow("neck", 3.0, 0.6)
feet(dog, right=(0.6, 0.05), left=(-0.6, 0.05), steps=[(1 if i % 2 == 0 else -1, i * B + 0.01, (i + 1) * B - 0.02,
     ((0.6 if i % 2 == 0 else -0.6), (-0.15, -0.15, 0.05, 0.05)[(i // 2) % 4]), 0.5, None) for i in range(8)])
dog.build()

# Glitch Step (clip glitchStep, item emote_glitch_step) -----------------------------------------------------
# A robot's dance on a damaged tape (refs: glitchStep.toml): hard poses with the legs in them (a step out, a
# kick, a knee drop, a lean), cut not eased, and the tape skipping: a pose shown, the one before shown again, a
# jump ahead, a stutter of three quick frames. 12 frames of 0.2 s.
glitch = Motion("glitchStep", 2.4, loop=True, note="Robot poses that skip and stutter like a damaged tape, the legs "
                "stepping and kicking with them.")
G = [  # root, neck, right arm, left arm, right leg, left leg
    ((0, 0, 0), (0, 0, 0), J((90, 0, 0)), J((0, 0, -6)), J((0, 0, 4)), J((0, 0, -4))),
    ((0, -20, 0), (0, 20, 0), J((150, 0, 30), (0, 0.1, 0)), J((-20, 0, -10)), J((0, 0, 22)), J((0, 0, -4))),
    ((-6, 0, 0), (-10, 0, 0), J((90, 0, 80)), J((90, 0, -80)), J((-6, 0, 6), (0, 0.3, 0)), J((-6, 0, -6), (0, 0.3, 0))),
    ((0, 25, 4), (0, -15, 0), J((0, 0, 4)), J((150, 0, -30), (0, 0.1, 0)), J((0, 0, 4)), J((50, 0, -6), (0, 0.2, -0.05))),
    ((0, 0, -6), (0, 0, 12), J((90, 0, 90)), J((90, 0, -90)), J((0, 0, 14)), J((0, 0, -14))),
    ((8, -15, 0), (6, 10, 0), reach(1, (0.2, 0.4, -1.2), direction=(-0.5, 0.2, -0.8)),
     reach(-1, (-0.2, 0.6, -1.2), direction=(0.5, 0.2, -0.8)), J((40, 0, 4), (0, 0.15, -0.04)), J((0, 0, -4))),
]
ORDER = [0, 1, 2, 1, 3, 4, 4, 5, 2, 3, 5, 0]  # the tape: back a frame, a held frame, a jump
for k, n in enumerate(ORDER):
    root, neck, ra, la, rl, ll = G[n]
    t = k * 0.2
    _stand(glitch, t, "hold", root=root, neck=neck, rShoulder=ra, lShoulder=la, rHip=rl, lHip=ll)
    if k in (3, 8):  # the stutter: three quick frames of shaking in place
        for j, jit in enumerate((3, -3, 2)):
            _stand(glitch, t + 0.05 * (j + 1), "hold", root=(root[0], root[1] + jit, root[2]),
                   neck=(neck[0], neck[1] - jit, neck[2] + jit), rShoulder=ra, lShoulder=la, rHip=rl, lHip=ll)
punch(glitch, 0.2, gain=1.7, arms=1.0, head=1.4, hit=0, wide=1.35)
glitch.build()

# Two Weeks' Notice (clip twoWeeksNotice, item emote_two_weeks_notice) --------------------------------------
# Corporate escape (refs: twoWeeksNotice.toml): the arms flung up in despair with a stomp, a fit of flailing with
# the head shaking and the feet stamping, an imaginary resignation letter crumpled and thrown back over the
# shoulder with a step back into it, then the knees buckle into a slump, done. One shot.
quit_ = Motion("twoWeeksNotice", 3.2, note="Arms flung up with a stomp, flailing and stamping, the letter thrown over "
               "the shoulder, a slump.")
STAND_R, STAND_L = J((0, 0, 3)), J((0, 0, -3))
_stand(quit_, 0.0, "smooth", root=(0, 0, 0), neck=(0, 0, 0), rShoulder=J((4, 0, 4)), lShoulder=J((4, 0, -4)),
       rHip=STAND_R, lHip=STAND_L)
_stand(quit_, 0.18, "in", root=(-4, 0, 0), neck=(-8, 0, 0), rShoulder=J((-20, 0, 12)), lShoulder=J((-20, 0, -12)),
       rHip=J((30, 0, 4), (0, 0.18, -0.05)), lHip=STAND_L)  # the wind-up, a foot raised
_stand(quit_, 0.36, "snap", root=(8, 0, 0), neck=(22, 0, 0), rShoulder=J((160, 0, 30), (0, 0.15, 0)),
       lShoulder=J((160, 0, -30), (0, 0.15, 0)), rHip=J((0, 0, 8), (0, 0.12, 0)), lHip=J((0, 0, -8), (0, 0.12, 0)))  # STOMP
# the flailing: arms windmilling out of step, head shaking, feet stamping by turns
for k in range(6):
    t = 0.6 + k * 0.17
    side = 1 if k % 2 == 0 else -1
    _stand(quit_, t, "sine", root=(2, 8 * side, 4 * side), neck=(6, -22 * side, 6 * side),
           rShoulder=J((150 if side > 0 else 60, 0, 40 if side > 0 else 70), (0, 0.1, 0)),
           lShoulder=J((60 if side > 0 else 150, 0, -70 if side > 0 else -40), (0, 0.1, 0)),
           rHip=J((22, 0, 5), (0, 0.14, -0.04)) if side > 0 else STAND_R,
           lHip=J((22, 0, -5), (0, 0.14, -0.04)) if side < 0 else STAND_L)
# the letter: crumpled at the chest, wound back, thrown over the right shoulder with a step back
_stand(quit_, 1.8, "smooth", root=(0, -10, 0), neck=(-6, -8, 0),
       rShoulder=reach(1, (0.2, 0.5, -0.9), direction=(-0.5, 0.3, -0.8)),
       lShoulder=reach(-1, (-0.2, 0.5, -0.9), direction=(0.5, 0.3, -0.8)), rHip=STAND_R, lHip=STAND_L)
_stand(quit_, 2.05, "in", root=(-4, 25, 0), neck=(0, 20, 0), rShoulder=J((60, 0, 30)), lShoulder=J((10, 0, -10)),
       rHip=J((-16, 0, 4)), lHip=J((6, 0, -4)))
_stand(quit_, 2.2, "snap", root=(-8, -20, 0), neck=(4, -30, 0), rShoulder=J((150, 0, -40), (0, 0.12, 0)),
       lShoulder=J((20, 0, -14)), rHip=J((-24, 0, 6)), lHip=J((10, 0, -4)))  # the throw, the right foot back
# the slump: knees buckling, the head dropping, the arms hanging
_stand(quit_, 2.65, "out", root=(-14, 0, 0), neck=(-28, 0, 0), rShoulder=J((-6, 0, 6)), lShoulder=J((-6, 0, -6)),
       rHip=J((4, 0, 8), (0, 0.35, 0)), lHip=J((4, 0, -8), (0, 0.35, 0)))
_stand(quit_, 3.2, "smooth", root=(-10, 0, 0), neck=(-22, 0, 0), rShoulder=J((-4, 0, 5)), lShoulder=J((-4, 0, -5)),
       rHip=J((2, 0, 6), (0, 0.28, 0)), lHip=J((2, 0, -6), (0, 0.28, 0)))
quit_.follow(("rShoulder", "lShoulder"), 3.0, 0.6)
quit_.follow("neck", 2.6, 0.6)
punch(quit_, 0.17, gain=1.4, arms=1.05, head=1.15, hit=0, wide=1.35)
quit_.build()

# The Smiling Lord (clip smilingLord, item emote_floss; refs: smilingLord.toml, the Lord Verity dance): a showman with a cane
# (in the left hand). Rebuilt 2026-12-24 on the same eight beats of 0.6 s: the brim touched with a hip cocked, the hip popped the
# other way, a lean on the cane with both hands and four pops of the hips, the cane flicked out with a kick behind, a turn on
# the spot with an arm out, the arms flung wide leaning back.
lord = Motion("smilingLord", 4.8, loop=True, note="A showman with a cane: hat tip, hip pops, a lean on the cane, a kick, a turn, arms wide.")
HAT = J((150, 0, -30), (-0.2, 0.24, -0.1))
CANE_DOWN = J((14, 0, -14))
lord.key(0.0, "smooth", offset=(0.3, -0.16, 0), root=(-2, 8, 12), neck=(-4, 4, -12), rShoulder=HAT, lShoulder=CANE_DOWN)
lord.key(0.3, "smooth", offset=(0.32, -0.12, 0), root=(1, 10, 13), neck=(5, 2, -15), rShoulder=HAT, lShoulder=J((18, 0, -24)))
lord.key(0.6, "snap", offset=(-0.32, -0.16, 0), root=(-2, -8, -12), neck=(-4, -6, 12), rShoulder=HAT, lShoulder=J((10, 0, -26)))
lord.key(0.95, "smooth", offset=(-0.3, -0.1, 0), root=(2, -10, -13), neck=(6, -4, 15), rShoulder=J((120, 0, 24), (0, 0.16, 0)), lShoulder=J((16, 0, -20)))
for i, s_ in enumerate((1, -1, 1, -1)):
    lord.key(round(1.2 + 0.3 * i, 3), "out", offset=(0.34 * s_, -0.3, -0.05), root=(-15, 12 * s_, 11 * s_), neck=(8, -10 * s_, -13 * s_),
             rShoulder=J((52, 0, -28), (-0.22, 0.04, -0.2)), lShoulder=J((49, 0, 12), (0.16, 0.02, -0.2)))
lord.key(2.4, "snap", offset=(-0.2, -0.02, -0.1), root=(-14, -20, -8), neck=(14, 26, 8), rShoulder=J((70, 0, 40)), lShoulder=J((44, 0, -70)))
lord.key(2.95, "smooth", offset=(0, -0.18, 0), root=(-4, -14, 4), neck=(0, 10, 0), rShoulder=J((90, 0, 40)), lShoulder=J((10, 0, -16)))
for i in range(1, 5):  # the turn, all the way round on both toes, the head coming round late
    lord.key(round(2.95 + 0.15 * i, 3), "linear", offset=(0, 0.02, 0), root=(3, 90 * i, 0), neck=(0, -26 if i < 4 else 4, 0),
             rShoulder=J((90, 0, 62)), lShoulder=J((10, 0, -34)))
lord.key(3.95, "out", offset=(0, -0.34, -0.16), root=(22, 366, 0), neck=(20, 0, 0), rShoulder=J((112, 0, 88)), lShoulder=J((104, 0, -84)))
lord.key(4.35, "smooth", offset=(0, -0.28, -0.14), root=(18, 360, 4), neck=(16, -4, -6), rShoulder=J((104, 0, 84)), lShoulder=J((112, 0, -88)))
lord.key(4.8, "smooth", offset=(0.3, -0.16, 0), root=(-2, 368, 12), neck=(-4, 4, -12), rShoulder=HAT, lShoulder=CANE_DOWN)
lord.follow("neck", 4.0, 0.65).follow(("rShoulder", "lShoulder"), 4.5, 0.62)


def _cos(d):
    return 0.6 * math.cos(math.radians(d)), -0.6 * math.sin(math.radians(d))


_W = (0.78, 0.05)
feet(lord, right=_W, left=(-0.78, -0.05), out=(-20, 20),
     steps=((-1, 2.2, 2.6, (-0.6, 0.35), 0.75, 10.0, (-0.75, 1.35)), (1, 2.75, 2.95, (0.6, 0.0), 0.12, -20.0),
            *[(1, 2.95 + 0.15 * i, 3.1 + 0.15 * i, _cos(90 * (i + 1)), 0.05, -20.0 + 90 * (i + 1)) for i in range(4)],
            *[(-1, 2.95 + 0.15 * i, 3.1 + 0.15 * i, tuple(-v for v in _cos(90 * (i + 1))), 0.05, 10.0 + 90 * (i + 1)) for i in range(4)],
            (1, 3.62, 3.92, (1.0, -0.2), 0.2, 336.0), (-1, 3.62, 3.92, (-1.0, 0.1), 0.2, 384.0),
            (1, 4.4, 4.75, _W, 0.15, 340.0), (-1, 4.4, 4.75, (-0.78, -0.05), 0.15, 380.0)))
lord.build()
