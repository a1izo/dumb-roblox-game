"""The nine free emotes (everyone has them: Shared/QuickChat). Made again 2026-12-24 on emotes/groove.py, after the owner's word:
the way Bite by Night's emotes move. Before that they were Roblox's own classic /e clips and four short captures, all of them
standing to attention from the waist down.

Their lengths are frozen (cutscenes, the tableaux and the note hand-off reuse them), and so are the beats Controllers/EmoteFx/
Everyone hangs its accents on: the wave's shakes (0.63, 0.93, 1.2), the point's arm (0.55, out from 0.4 s and held), the top of
the cheer's jump (0.73), the salute at the brow (0.77), the bottom of the bow (1.33), the shrug's top (1.0), the palm (0.73)."""

from animlib import J
from emotes.groove import feet
from emotes.kit import akimbo, reach
from motion import Motion

ARMS = ("rShoulder", "lShoulder")
# How anybody stands who is not standing to attention: the weight on the right leg, the right hip out, the shoulders back over it.
LOOSE = dict(offset=(0.16, -0.06, 0), root=(1, -5, 5), neck=(-1, 6, -4), rShoulder=J((-4, 0, 9)), lShoulder=J((9, 0, -7)))
WIDE = dict(right=(0.62, 0.12), left=(-0.72, -0.2))


# Wave: up on it, not just an arm: the hand on the hip, the whole side stretches after the hand, three shakes, no two alike.
wave = Motion("wave", 2.4, note="A big wave: a hand on the hip, the body going with every shake.")
wave.key(0.0, **LOOSE)
wave.key(0.16, "out", offset=(0.22, -0.16, 0.03), root=(-5, -8, 9), neck=(-6, 6, -6), rShoulder=J((24, 0, 16)), lShoulder=akimbo(-1))
wave.key(0.42, "out", offset=(-0.12, 0.02, 0), root=(4, 6, -8), neck=(8, 2, 3), rShoulder=J((172, 0, 20), (0, 0.2, 0)), lShoulder=akimbo(-1))
for t, z, r, n in ((0.63, 44, -13, 12), (0.8, 2, -3, -2), (0.95, 40, -12, 13), (1.1, 0, -2, -3), (1.27, 38, -10, 9), (1.46, 8, -4, 0), (1.66, 28, -7, 6)):
    wave.key(t, "smooth", offset=(-0.12 + r * 0.012, 0.0 if r < -6 else -0.05, 0), root=(3, 5, r), neck=(8, 2, n), rShoulder=J((170, 0, z), (0, 0.2, 0)), lShoulder=akimbo(-1))
wave.key(2.02, "smooth", offset=(0.12, -0.08, 0), root=(0, -2, 5), neck=(2, 5, -6), rShoulder=J((40, 0, 24)), lShoulder=J((14, 0, -14)))
wave.key(2.4, "smooth", **LOOSE)
wave.follow("neck", 3.0, 0.65).follow(ARMS, 4.6, 0.62)
feet(wave, **WIDE)
wave.build()


# Point: "you." A wind-up, then the left arm goes out like a door slamming, the weight thrown in behind it; two jabs so nobody
# can think it was meant for somebody else. (Out from 0.4 s and held: the note hand-off, a lobby tableau.)
JAB = J((84, 0, -78), (-0.12, 0.05, -0.1))
OUT = J((82, 0, -72), (0.05, 0.02, 0.0))
point = Motion("point", 1.6, note="You: a lunge to the left behind a levelled arm, two jabs.")
point.key(0.0, **LOOSE)
point.key(0.16, "out", offset=(0.3, -0.18, 0.04), root=(-3, -24, 7), neck=(-2, 34, -4), rShoulder=J((-16, 0, 14)), lShoulder=J((60, 0, 34), (0.2, 0.08, -0.12)))
point.key(0.32, "snap", offset=(-0.36, -0.26, -0.02), root=(-4, 14, 13), neck=(0, 36, -9), rShoulder=akimbo(1), lShoulder=JAB)
point.key(0.62, "smooth", offset=(-0.3, -0.2, 0), root=(-2, 11, 10), neck=(3, 38, -7), rShoulder=akimbo(1), lShoulder=OUT)
point.key(0.76, "smooth", offset=(-0.26, -0.18, 0), root=(-1, 8, 9), neck=(3, 38, -5), rShoulder=akimbo(1), lShoulder=J((88, 0, -60), (0.14, 0.02, 0)))
point.key(0.86, "snap", offset=(-0.36, -0.24, 0), root=(-3, 13, 12), neck=(-3, 40, -8), rShoulder=akimbo(1), lShoulder=JAB)
point.key(1.3, "smooth", offset=(-0.28, -0.18, 0), root=(-1, 9, 9), neck=(4, 34, -8), rShoulder=akimbo(1), lShoulder=OUT)
point.key(1.6, "smooth", offset=(-0.05, -0.08, 0), root=(0, 0, 5), neck=(0, 14, -4), rShoulder=J((4, 0, 12)), lShoulder=J((30, 0, -26)))
point.follow("neck", 3.4, 0.7).follow(ARMS, 6.5, 0.7)
feet(point, right=(0.72, 0.18), left=(-0.62, -0.05), steps=((-1, 0.14, 0.32, (-1.12, -0.12), 0.22, 42.0),))
point.build()


# Cheer: a fist thrown up with a jump, the landing sunk into; the other fist on the way to the second one; done with a shake of both.
cheer = Motion("cheer", 2.2, note="A jump behind one fist, a deep landing, then a jump behind the other.")
cheer.key(0.0, **LOOSE)
cheer.key(0.3, "out", offset=(0.06, -0.5, 0.05), root=(-22, -14, 3), neck=(12, 10, 0), rShoulder=J((-30, 0, 14)), lShoulder=J((22, 0, -20)))
cheer.key(0.5, "in", offset=(0, 0.06, -0.02), root=(2, 4, -4), neck=(10, 0, 4), rShoulder=J((120, 0, 16), (0, 0.1, 0)), lShoulder=J((-20, 0, -26)))
cheer.key(0.72, "out", offset=(-0.05, 1.02, -0.02), root=(9, 18, -9), neck=(22, -4, 8), rShoulder=J((176, 0, 8), (0, 0.34, 0)), lShoulder=reach(-1, (-0.75, 0.25, -0.85), direction=(0.3, 0.8, -0.5)))
cheer.key(0.96, "in", offset=(0, 0.02, 0), root=(-4, 6, 2), neck=(6, 0, 0), rShoulder=J((128, 0, 34)), lShoulder=J((40, 0, -40)))
cheer.key(1.1, "out", offset=(-0.12, -0.52, 0.03), root=(-20, 12, -5), neck=(14, -8, 4), rShoulder=J((26, 0, 26)), lShoulder=J((-28, 0, -16)))
cheer.key(1.28, "in", offset=(0, 0.06, -0.02), root=(2, -4, 4), neck=(10, 0, -4), rShoulder=J((-16, 0, 26)), lShoulder=J((120, 0, -16), (0, 0.1, 0)))
cheer.key(1.5, "out", offset=(0.05, 0.86, -0.02), root=(8, -18, 9), neck=(22, 6, -8), rShoulder=reach(1, (0.75, 0.25, -0.85), direction=(-0.3, 0.8, -0.5)), lShoulder=J((176, 0, -8), (0, 0.34, 0)))
cheer.key(1.72, "in", offset=(0, 0.02, 0), root=(-4, -4, 0), neck=(6, 0, 0), rShoulder=J((60, 0, 40)), lShoulder=J((130, 0, -34)))
cheer.key(1.86, "out", offset=(0.1, -0.36, 0), root=(-14, -6, 5), neck=(12, 6, -4), rShoulder=J((30, 0, 24)), lShoulder=J((46, 0, -30)))
cheer.key(2.2, "smooth", **LOOSE)
cheer.follow("neck", 3.4, 0.65).follow(ARMS, 6.0, 0.7)
feet(cheer, right=(0.62, 0.12), left=(-0.7, -0.15),
     steps=((1, 0.48, 0.97, (0.78, 0.0), 0.94, None), (-1, 0.5, 1.0, (-0.8, 0.05), 1.12, None),
            (1, 1.27, 1.74, (0.66, 0.1), 0.98, None), (-1, 1.25, 1.7, (-0.7, -0.15), 0.8, None)))
cheer.build()


# Laugh: thrown back with the hips forward and a hand clapped over the face, the other arm flung wide; each "ha" doubles them
# up a little and the third is the big one. Loops (Diavolo laughs over the ending), in three breaths of 0.4 s.
laugh = Motion("laugh", 1.2, loop=True, note="Thrown back, a hand over the face, the other flung out; every third ha is the big one.")
for k, (big, turn) in enumerate(((0.7, -4), (0.8, 3), (1.25, -1))):
    t = 0.4 * k
    laugh.key(round(t, 3), "smooth", offset=(0.08, -0.08, -0.22), root=(17 + 3 * big, turn, -4), neck=(14 + 5 * big, turn, 6),
              rShoulder=reach(1, (0.2, 1.5, -0.98), direction=(-0.5, 0.8, -0.35)), lShoulder=J((-8 - 14 * big, 0, -38 - 14 * big)))
    laugh.key(round(t + 0.17, 3), "out", offset=(0.02, -0.2 - 0.12 * big, -0.1), root=(12 - 10 * big, turn + 3, -1), neck=(8 - 6 * big, turn, 2),
              rShoulder=reach(1, (0.18, 1.38, -1.02), direction=(-0.5, 0.75, -0.45)), lShoulder=J((8 + 6 * big, 0, -30)))
laugh.follow("neck", 4.0, 0.65).follow("lShoulder", 3.4, 0.55)
feet(laugh, right=(0.8, -0.2), left=(-0.75, 0.1))
laugh.build()


# Dance: the one everybody has: hips over on every beat, one hand rolling at the chest while the other hangs off the wrist, then
# the hands change places. Four beats of 0.4 s.
dance = Motion("dance", 1.6, loop=True, note="Hips on every beat, one hand up and one low, changing over.")
for k in range(4):
    t, s = 0.4 * k, (1 if k % 2 == 0 else -1)
    first = k < 2
    up, low = (142 if k % 2 == 0 else 118), (-12 if k % 2 == 0 else 14)
    r = J((up, 0, 22), (0, 0.16, -0.05)) if first else J((low, 0, 24))
    l = J((low, 0, -24)) if first else J((up, 0, -22), (0, 0.16, -0.05))
    dance.key(round(t + 0.02, 3), "smooth", offset=(0.3 * s, -0.24, 0), root=(-5, 13 * s, 10 * s), neck=(-2, -9 * s, -9 * s), rShoulder=r, lShoulder=l)
    dance.key(round(t + 0.2, 3), "smooth", offset=(0.02 * s, -0.04, 0), root=(1, 2 * s, 1 * s), neck=(6, 0, 2 * s),
              rShoulder=J((92 if first else 34, 0, 30), (0, 0.06, 0)), lShoulder=J((34 if first else 92, 0, -30), (0, 0.06, 0)))
dance.follow("neck", 3.6, 0.6).follow(ARMS, 4.4, 0.6)
feet(dance, right=(0.8, 0.05), left=(-0.8, 0.05),
     steps=((-1, 0.2, 0.4, (-0.62, -0.25), 0.22, 4.0), (-1, 0.62, 0.8, (-0.8, 0.05), 0.2, 14.0),
            (1, 1.0, 1.2, (0.62, -0.25), 0.22, -4.0), (1, 1.42, 1.6, (0.8, 0.05), 0.2, -14.0)))
dance.build()


# Salute: out of a slouch into it: the foot stamps in, the chest comes up, the hand cracks to the brow and quivers there; cut
# away, and the slouch is back.
BROW = reach(1, (0.62, 1.72, -0.62), direction=(-0.55, 0.62, -0.5))
salute = Motion("salute", 2.0, note="Out of a slouch: a stamp, the hand cracked to the brow, held, cut away.")
salute.key(0.0, **LOOSE)
salute.key(0.3, "out", offset=(0.2, -0.24, 0.04), root=(-9, -10, 8), neck=(-10, 8, -4), rShoulder=J((-14, 0, 18)), lShoulder=J((16, 0, -12)))
salute.key(0.54, "snap", offset=(0, 0.02, -0.05), root=(7, 0, 0), neck=(7, -2, 0), rShoulder=J((74, 0, 62), (0, 0.06, 0)), lShoulder=J((-9, 0, -5)))
salute.key(0.74, "snap", offset=(0, -0.02, -0.05), root=(6, -4, -1), neck=(4, 2, 2), rShoulder=BROW, lShoulder=J((-11, 0, -4)))
salute.key(1.1, "smooth", offset=(0, 0.0, -0.06), root=(7, -5, -1), neck=(6, 3, 2), rShoulder=BROW, lShoulder=J((-10, 0, -4)))
salute.key(1.38, "smooth", offset=(0, -0.01, -0.05), root=(8, -4, -1), neck=(7, 2, 2), rShoulder=BROW, lShoulder=J((-10, 0, -4)))
salute.key(1.56, "snap", offset=(0.02, -0.05, 0), root=(-3, 9, 1), neck=(0, -4, 0), rShoulder=J((58, 0, 40), (0, 0, -0.1)), lShoulder=J((-4, 0, -8)))
salute.key(2.0, "smooth", **LOOSE)
salute.follow("neck", 3.6, 0.62).follow(ARMS, 7.0, 0.72)
feet(salute, **WIDE, steps=((-1, 0.3, 0.52, (-0.5, 0.06), 0.42, 8.0), (-1, 1.6, 1.85, (-0.72, -0.2), 0.12, 14.0)))
salute.build()


# Bow: an actor's, for the last row: the arm sweeps up and round and folds across the belly, a leg slides back, down it goes,
# the head last; held; the eyes come up before the body does.
bow = Motion("bow", 2.6, note="A stage bow: the arm sweeps round to the belly, a leg slides back, the head last.")
bow.key(0.0, **LOOSE)
bow.key(0.42, "out", offset=(-0.05, 0.02, 0.02), root=(6, -12, -5), neck=(8, 8, 6), rShoulder=J((104, 0, 66), (0, 0.12, 0)), lShoulder=J((-6, 0, -26)))
bow.key(0.8, "smooth", offset=(0.05, -0.18, 0.06), root=(-16, 4, 2), neck=(4, -2, 0), rShoulder=J((74, 0, -8), (-0.1, 0.05, -0.12)), lShoulder=J((-26, 0, -52)))
bow.key(1.3, "out", offset=(0.06, -0.4, 0.34), root=(-52, 11, 5), neck=(-26, 5, 0), rShoulder=reach(1, (-0.15, -0.35, -0.82), direction=(-0.8, -0.35, -0.4)), lShoulder=J((-44, 0, -74)))
bow.key(1.62, "smooth", offset=(0.05, -0.43, 0.35), root=(-55, 9, 4), neck=(-22, 4, 0), rShoulder=reach(1, (-0.15, -0.38, -0.82), direction=(-0.8, -0.35, -0.4)), lShoulder=J((-48, 0, -78)))
bow.key(1.84, "smooth", offset=(0.05, -0.39, 0.31), root=(-48, 6, 3), neck=(22, 0, 0), rShoulder=reach(1, (-0.15, -0.35, -0.82), direction=(-0.8, -0.35, -0.4)), lShoulder=J((-40, 0, -68)))
bow.key(2.24, "smooth", offset=(0.1, -0.12, 0.05), root=(-8, -2, 4), neck=(6, 4, -3), rShoulder=J((26, 0, 6)), lShoulder=J((-8, 0, -24)))
bow.key(2.6, "smooth", **LOOSE)
bow.follow("neck", 2.4, 0.7).follow(ARMS, 3.6, 0.66)
feet(bow, **WIDE, steps=((1, 0.5, 1.05, (0.66, 0.95), 0.1, -26.0), (1, 1.95, 2.3, (0.62, 0.12), 0.12, -14.0)))
bow.build()


# Shrug: the whole body does not know: a hip goes out, the shoulders come up round the ears, the palms turn out, one higher than
# the other; and once more, smaller, the other way: not my problem.
shrug = Motion("shrug", 2.0, note="Shoulders to the ears, palms out, a hip gone; and a smaller one the other way.")
shrug.key(0.0, **LOOSE)
shrug.key(0.22, "out", offset=(0.1, -0.2, 0), root=(-6, 0, 2), neck=(-9, 4, 0), rShoulder=J((26, 0, 6), (0, -0.06, 0)), lShoulder=J((24, 0, -6), (0, -0.06, 0)))
shrug.key(0.46, "snap", offset=(-0.3, 0.0, 0), root=(4, 6, -10), neck=(5, -8, 21), rShoulder=J((46, 0, 62), (0, 0.32, 0)), lShoulder=J((36, 0, -46), (0, 0.24, 0)))
shrug.key(0.98, "smooth", offset=(-0.32, -0.03, 0), root=(5, 4, -11), neck=(7, 6, 23), rShoulder=J((50, 0, 66), (0, 0.33, 0)), lShoulder=J((40, 0, -50), (0, 0.27, 0)))
shrug.key(1.2, "smooth", offset=(-0.02, -0.16, 0), root=(-2, 0, 0), neck=(-3, 0, 4), rShoulder=J((26, 0, 26)), lShoulder=J((22, 0, -26)))
shrug.key(1.4, "snap", offset=(0.24, -0.05, 0), root=(2, -6, 8), neck=(2, -14, -13), rShoulder=J((28, 0, 34), (0, 0.18, 0)), lShoulder=J((38, 0, -44), (0, 0.24, 0)))
shrug.key(1.64, "smooth", offset=(0.24, -0.06, 0), root=(2, -6, 8), neck=(3, -16, -12), rShoulder=J((26, 0, 32), (0, 0.17, 0)), lShoulder=J((36, 0, -42), (0, 0.22, 0)))
shrug.key(2.0, "smooth", **LOOSE)
shrug.follow("neck", 2.8, 0.6).follow(ARMS, 5.5, 0.62)
feet(shrug, right=(0.66, 0.1), left=(-0.7, -0.15))
shrug.build()


# Facepalm: it takes the whole body down: the hand comes up like a slap, the knees give, the head is dragged slowly from side to
# side inside the hand, the other fist on the hip; then the arm falls off it.
def palm(x=-0.1, y=1.5):
    return reach(-1, (x, y, -1.02), direction=(0.6, 0.75, -0.2))


facepalm = Motion("facepalm", 2.4, note="The hand slaps up, the knees give, the head drags from side to side in it.")
facepalm.key(0.0, **LOOSE)
facepalm.key(0.3, "smooth", offset=(0.1, -0.02, 0), root=(8, -6, 4), neck=(14, 4, -4), rShoulder=J((4, 0, 12)), lShoulder=J((52, 0, -46)))
facepalm.key(0.54, "in", offset=(0.12, -0.05, 0), root=(4, -6, 4), neck=(8, 4, -4), rShoulder=J((8, 0, 18)), lShoulder=reach(-1, (-0.55, 1.35, -1.3), direction=(0.5, 0.75, -0.4)))
facepalm.key(0.72, "snap", offset=(0.2, -0.3, 0.05), root=(-15, 6, 8), neck=(-20, 6, -6), rShoulder=akimbo(1), lShoulder=palm())
facepalm.key(1.1, "smooth", offset=(0.24, -0.36, 0.08), root=(-21, 8, 9), neck=(-24, -14, -4), rShoulder=akimbo(1), lShoulder=palm(0.02, 1.42))
facepalm.key(1.46, "smooth", offset=(0.22, -0.35, 0.08), root=(-21, 4, 8), neck=(-26, 15, -9), rShoulder=akimbo(1), lShoulder=palm(-0.2, 1.42))
facepalm.key(1.78, "smooth", offset=(0.22, -0.36, 0.08), root=(-22, 6, 8), neck=(-28, -6, -5), rShoulder=akimbo(1), lShoulder=palm(-0.06, 1.4))
facepalm.key(2.0, "smooth", offset=(0.18, -0.2, 0.04), root=(-12, 2, 7), neck=(-18, 4, -5), rShoulder=J((12, 0, 18)), lShoulder=J((54, 0, -12)))
facepalm.key(2.4, "smooth", **LOOSE)
facepalm.follow("neck", 3.0, 0.7).follow("rShoulder", 3.2, 0.7)
feet(facepalm, right=(0.7, 0.05), left=(-0.72, -0.2))
facepalm.build()
