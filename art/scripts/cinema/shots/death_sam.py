"""Let's dance! (a custom death: everyone, after the book; Presentation/SceneDeaths/Sam plays it over its set).
Plan 05 (docs/handoff/plans-2026-11-30), the owner's mark of 2026-12-22: "Redo". Reference: art/refs/cinema/DeathSam.toml
(the sheet of 2026-11-08 is art/refs/deaths/sam.md).

What it is about: one held breath in the middle of a fight that was already lost. The victim plays the swordsman, the killer is
the cyborg with the white hair.

A 0.0-1.9    Side on, close: the two blades locked, both faces over them, the push going one way and then the other.
B 1.9-3.15   Over the killer's right shoulder: thrown open, and two cuts land.
C 3.15-4.4   Low behind the killer, on the left half of the picture (the brush character takes the right): the blade goes up, slowly.
D 4.4-5.35   Over that shoulder, closer: the lock on his chest.
E 5.35-6.1   Side on, wide: the cut.
F 6.1-7.3    Low, the swordsman alone against the sky: back three steps, and he looks up.
G 7.3-8.1    Low, the killer coming.
H 8.1-9.4    Past the swordsman's shoulder, the killer's face: "Play time's over." Then the thrust.
I 9.4-11.3   Low past the killer: the blade through him. He looks at it, his hand opens, he looks up.
J 11.3-13.9  Side on, wide and low, two black shapes: the blade out, the killer's flick, and he goes down on one knee.
K 13.9-16.4  Far and lower still: the two of them small under the whole sky. Name and cause.

The set (maps/venues/scenes/sam.py): the low sun is off to +X and +Z, so the side-on cameras stand on the -X side."""

import math

from cinema import framing
from cinema.duel import Fighter
from cinema.shot import Shot
from maps.venues.scenes.plan import SAM

LENGTH = 16.4
OX, OZ = SAM
OPEN, SLOW, LOCK, CUT, ALONE, COME, NEAR, THRUST, IN, OUT, FAR = 1.9, 3.15, 4.4, 5.35, 6.1, 7.3, 8.1, 9.3, 9.4, 11.3, 13.9
DROP = 10.35  # his hand opens
PULL = 11.7
SWORD = (0, -1.048, -1.729)  # the killer's blade in the fist (SceneDeaths/Costumes murasama)
RED = (0, -1.048, -1.43)  # the victim's


def w(x, y, z):
    return (OX + x, y, OZ + z)


def toward(a, b):
    return tuple(q - p for p, q in zip(a, b))


def victim():
    f = Fighter("DeathSam_victim", LENGTH, yaw=0.0, home=(0.0, 2.5), note="Let's dance!: the swordsman, his last fight.")
    f.step("r", 0.0, 0.6, 1.2, 0).step("l", 0.0, -0.6, 3.1, 20)
    f.step("l", 2.02, -0.65, 4.3, 24, dur=0.18).step("r", 2.14, 0.75, 2.7, -8, dur=0.2)
    f.step("l", 5.62, -0.7, 5.0, 24, dur=0.2).step("r", 5.85, 0.7, 3.6, -6, dur=0.22)
    f.step("l", 6.35, -0.75, 6.0, 26, dur=0.26, lift=0.2).step("r", 6.72, 0.7, 4.7, -10, dur=0.3, lift=0.2)
    f.step("l", 7.1, -0.7, 5.9, 10, dur=0.2, lift=0.1)
    f.step("l", 11.98, -0.6, 6.5, 14, dur=0.24, lift=0.15).step("r", 12.35, 0.65, 5.5, -6, dur=0.26, lift=0.15)

    hand = (0.55, 3.45, 0.95)

    def bind(t, ease, push, stoop, head, rise=0.0):
        meet = (0.0, 4.55 + rise, push)
        h = (hand[0], hand[1] + rise, hand[2] + push)
        f.key(t, ease, at=(0.0, 2.15 + 0.7 * push), drop=0.34, stoop=stoop, turn=-6, roll=0, hand=h, blade=toward(h, meet), left="grip",
              head=head)

    bind(0.0, "smooth", 0.05, 14, (-4, 6, 0))
    bind(0.45, "smooth", 0.3, 9, (0, 7, 3))
    bind(0.95, "smooth", -0.22, 18, (-3, 5, -3), 0.06)
    bind(1.45, "smooth", 0.12, 13, (0, 6, 2))
    bind(1.8, "sine", 0.34, 8, (2, 7, 4), -0.05)
    # thrown open
    f.key(2.0, "snap", at=(0.05, 3.25), drop=0.3, stoop=-13, turn=-20, roll=-5, hand=(1.75, 4.9, 2.7), blade=(0.55, 0.65, 0.5),
          left=(-1.5, 3.3, 2.5), head=(8, 14, 0))
    f.key(2.2, "smooth", hand=(1.8, 4.75, 2.9), blade=(0.6, 0.5, 0.6))
    # the first cut: turned by it
    f.key(2.32, "snap", at=(-0.12, 3.4), stoop=9, turn=22, roll=7, hand=(1.6, 4.0, 2.4), left=(-1.2, 3.0, 2.3), head=(-14, 20, 10))
    f.key(2.62, "smooth", at=(-0.05, 3.35), stoop=5, turn=10, roll=3, hand=(1.5, 3.6, 2.4), blade=(0.6, 0.35, -0.4), head=(-5, 4, 4))
    # the second: lifted by it
    f.key(2.8, "snap", at=(0.0, 3.55), drop=0.12, stoop=-17, turn=-6, roll=-3, hand=(1.8, 4.1, 3.1), blade=(0.7, 0.5, 0.3), left=(-1.6, 3.7, 3.0),
          head=(20, -4, -4))
    # slow: he sees it coming and the sword will not come up in time
    f.key(SLOW, "smooth", drop=0.22, stoop=-9, head=(8, 0, 0))
    f.key(CUT - 0.05, "smooth", at=(0.0, 3.5), drop=0.32, stoop=2, turn=-4, roll=0, hand=(1.0, 3.35, 2.45), blade=(0.05, 0.8, -0.35), left=(-1.2, 3.2, 2.5),
          head=(9, 0, 0))
    # the cut
    f.key(CUT + 0.14, "snap", at=(0.0, 4.0), drop=0.42, stoop=-22, turn=8, roll=4, hand=(2.0, 3.3, 3.9), blade=(0.85, 0.2, 0.45), left=(-1.8, 3.6, 3.6),
          head=(24, 8, 4))
    f.key(ALONE, "smooth", at=(0.0, 4.55), drop=0.4, stoop=8, turn=4, roll=0, hand=(1.7, 2.6, 4.4), blade=(0.75, -0.35, -0.4), left=(-0.15, 3.35, 3.75),
          head=(-14, 0, 0))
    # back, bowed over it, and up again
    f.key(6.6, "smooth", at=(-0.05, 5.1), drop=0.5, stoop=27, turn=-6, roll=5, hand=(1.6, 2.2, 4.7), blade=(0.45, -0.5, -0.7), left=(0.05, 3.1, 4.25),
          head=(-22, -4, -6))
    f.key(6.95, "smooth", at=(0.02, 5.25), drop=0.44, stoop=20, roll=-2, head=(-18, 0, 0))
    f.key(7.3, "smooth", at=(0.0, 5.2), drop=0.32, stoop=9, turn=-4, roll=0, hand=(1.55, 2.25, 4.75), blade=(0.35, -0.5, -0.8), left=(0.0, 3.2, 4.4),
          head=(4, 0, 0))
    f.key(8.0, "smooth", stoop=7, head=(6, 0, 0))
    # he hears it out
    f.key(8.35, "out", at=(0.02, 5.12), stoop=10, turn=-9, head=(8, 4, 0))
    f.key(THRUST - 0.06, "smooth", at=(0.0, 5.05), stoop=8, turn=-8, head=(8, 4, 0))
    # run through
    f.key(THRUST + 0.05, "snap", at=(0.0, 5.4), drop=0.26, stoop=24, turn=-4, roll=0, hand=(1.75, 2.6, 4.6), blade=(0.5, -0.3, -0.8), left=(-0.7, 3.4, 4.1),
          head=(14, 0, 0))
    f.key(9.75, "smooth", at=(0.0, 5.28), stoop=15, left=(-0.3, 3.25, 4.35), head=(-24, 0, 0))
    f.key(10.2, "smooth", stoop=13, hand=(1.7, 2.4, 4.85), blade=(0.35, -0.55, -0.75), head=(-27, 2, 0))
    f.key(DROP + 0.25, "smooth", hand=(1.65, 2.05, 5.2), blade=(0.2, -0.7, -0.65))
    f.key(10.9, "smooth", at=(0.0, 5.3), drop=0.3, stoop=7, head=(7, 0, 0))
    f.key(PULL - 0.06, "smooth", stoop=11, head=(2, 0, 4))
    # the blade out
    f.key(PULL + 0.08, "snap", at=(0.0, 5.0), drop=0.34, stoop=29, turn=4, left=(-0.1, 3.15, 4.2), hand=(1.6, 2.4, 4.4), head=(-10, 0, 0))
    f.key(12.15, "smooth", at=(0.0, 5.75), drop=0.34, stoop=2, turn=-10, roll=-4, left=(-0.1, 3.25, 5.0), hand=(1.7, 2.1, 5.6), head=(8, -4, 0))
    f.key(12.6, "smooth", at=(0.02, 5.85), drop=0.34, stoop=10, turn=-4, roll=2, head=(-8, 0, 0))
    f.key(12.75, "smooth", kneel=0.0)
    f.key(13.15, "in", at=(0.0, 5.9), drop=0.62, stoop=16, turn=0, roll=0, kneel=1.0, left=(-0.2, 2.7, 5.0), hand=(1.6, 1.7, 5.6), head=(-18, 0, 0))
    f.key(13.3, "out", drop=0.68, stoop=22)
    f.key(14.2, "smooth", stoop=26, left=(-0.5, 2.3, 4.9), hand=(1.6, 1.5, 5.5), head=(-32, 0, 5))
    f.key(LENGTH, "smooth", stoop=28, head=(-36, 0, 6))
    return f.motion()


def killer():
    f = Fighter("DeathSam_killer", LENGTH, yaw=180.0, home=(0.0, -1.5), note="Let's dance!: the cyborg.")
    f.step("r", 0.0, -0.6, -1.2, 0).step("l", 0.0, 0.6, -3.1, 20)
    f.step("r", 2.0, -0.55, 0.1, 0, dur=0.2).step("l", 2.36, 0.7, -1.7, 22, dur=0.24)
    f.step("r", CUT + 0.04, -0.5, 1.3, 0, dur=0.2).step("l", CUT + 0.4, 0.65, -0.7, 22, dur=0.26)
    f.step("l", 6.9, 0.6, 0.8, 8, dur=0.3).step("r", 7.35, -0.55, 1.2, -4, dur=0.34).step("l", 7.75, 0.55, 1.7, 6, dur=0.34)
    f.step("r", 8.12, -0.6, 1.9, -4, dur=0.3).step("l", 8.42, 0.7, 0.3, 24, dur=0.24)
    f.step("r", THRUST, -0.6, 3.1, 0, dur=0.16)
    f.step("r", PULL + 0.1, -0.8, 2.2, -14, dur=0.22).step("l", PULL + 0.36, 0.6, 1.0, 16, dur=0.24)
    f.step("r", 12.9, -0.62, 1.35, -10, dur=0.3)

    hand = (-0.55, 3.45, -0.95)

    def bind(t, ease, push, stoop, head, rise=0.0):
        meet = (0.0, 4.55 + rise, push)
        h = (hand[0], hand[1] + rise, hand[2] + push)
        f.key(t, ease, at=(0.0, -2.15 + 0.7 * push), drop=0.34, stoop=stoop, turn=-6, roll=0, hand=h, blade=toward(h, meet), left="grip", head=head)

    bind(0.0, "smooth", 0.05, 15, (-2, 6, 0))
    bind(0.45, "smooth", 0.3, 20, (-3, 5, -3))
    bind(0.95, "smooth", -0.22, 11, (0, 7, 2), 0.06)
    bind(1.45, "smooth", 0.12, 16, (-2, 6, 0))
    bind(1.8, "sine", 0.34, 21, (-4, 5, -4), -0.05)
    # throws him off
    f.key(1.98, "snap", at=(0.0, -1.0), drop=0.4, stoop=14, turn=8, hand=(-0.2, 4.4, 0.35), blade=(0.25, 0.8, 0.55), head=(-2, 0, 0))
    # one: down across him from the right
    f.key(2.16, "out", at=(0.0, -0.9), stoop=2, turn=-30, roll=-4, hand=(-1.55, 4.75, -0.9), blade=(-0.6, 0.65, -0.45), head=(0, 26, 0))
    f.key(2.27, "in", at=(0.0, -0.6), drop=0.46, stoop=18, turn=12, roll=3, hand=(0.15, 3.5, 0.55), blade=(0.05, 0.0, 1.0), head=(0, -10, 0))
    f.key(2.36, "out", turn=34, hand=(1.25, 2.75, -0.1), blade=(0.95, -0.3, 0.1), head=(0, -30, 0))
    f.key(2.56, "smooth", at=(0.0, -0.7), drop=0.52, stoop=20, turn=30, hand=(0.95, 2.2, -0.75), blade=(0.35, -0.75, 0.3), head=(4, -26, 0))
    # two: up through him
    f.key(2.72, "in", at=(0.0, -0.4), drop=0.36, stoop=8, turn=4, roll=0, hand=(0.1, 3.3, 0.55), blade=(-0.02, 0.1, 1.0), head=(2, -4, 0))
    f.key(2.82, "out", drop=0.2, stoop=-6, turn=-8, hand=(-0.3, 5.0, 0.0), blade=(-0.08, 0.95, 0.2), head=(6, 6, 0))
    # slow: over his head and back
    f.key(SLOW, "smooth", hand=(-0.32, 5.25, -0.3), blade=(-0.08, 0.98, -0.1))
    f.key(CUT - 0.12, "smooth", at=(0.0, -0.75), drop=0.24, stoop=-13, turn=-10, hand=(-0.35, 5.65, -1.35), blade=(-0.1, 0.25, -0.95), head=(12, 8, 0))
    # and down
    f.key(CUT + 0.02, "in", at=(0.0, 0.25), drop=0.44, stoop=14, turn=0, hand=(-0.02, 3.9, 1.35), blade=(0.0, 0.05, 1.0), head=(2, 0, 0))
    f.key(CUT + 0.1, "out", drop=0.62, stoop=30, hand=(0.1, 2.3, 1.1), blade=(0.1, -0.65, 0.75), head=(16, 0, 0))
    f.key(ALONE, "smooth", drop=0.6, stoop=27, head=(16, 0, 0))
    # after him: up out of it, the blade carried wide
    f.key(6.8, "smooth", at=(0.0, 0.5), drop=0.24, stoop=4, turn=-8, hand=(-1.45, 2.4, -0.3), blade=(-0.3, -0.5, -0.7), left=(1.5, 2.3, 0.7), head=(-4, 4, 0))
    f.key(7.3, "smooth", at=(0.0, 1.1), drop=0.24, stoop=8, turn=-10, hand=(-1.7, 2.5, 0.4), blade=(-0.35, -0.4, -0.75), left=(1.5, 2.4, 1.5), head=(-6, 8, 0))
    f.key(7.75, "smooth", at=(0.0, 1.45), stoop=9, turn=-20, hand=(-1.7, 3.6, 0.8), blade=(-0.35, 0.35, -0.8), left=(1.2, 3.2, 2.7), head=(-6, 16, 0))
    # stops an arm's length off, the blade drawn back
    f.key(8.3, "out", at=(0.0, 1.35), drop=0.34, stoop=9, turn=-24, hand=(-1.45, 3.05, 0.7), blade=(0.28, 0.02, 0.96), left="grip", head=(2, 22, 0))
    f.key(THRUST - 0.16, "smooth", at=(0.0, 1.2), stoop=11, turn=-29, hand=(-1.5, 3.0, 0.4), blade=(0.3, 0.02, 0.95), head=(2, 27, 0))
    f.key(THRUST + 0.03, "in", at=(0.0, 1.95), drop=0.8, stoop=32, turn=10, hand=(-0.12, 3.2, 3.05), blade=(0.03, 0.02, 1.0), left="grip", head=(2, -8, 0))
    f.key(9.8, "smooth", at=(0.0, 1.9), stoop=33, turn=8, hand=(-0.12, 3.2, 2.95), head=(18, -8, 0))
    f.key(11.0, "smooth", stoop=30, head=(24, -6, 0))
    f.key(PULL - 0.1, "smooth", at=(0.0, 1.98), stoop=32, hand=(-0.12, 3.2, 3.05))
    # out
    f.key(PULL + 0.08, "in", at=(0.0, 1.3), drop=0.44, stoop=8, turn=-30, hand=(-1.4, 3.3, 0.0), blade=(0.2, 0.02, 1.0), left=(1.3, 3.2, 2.0), head=(0, 28, 0))
    f.key(12.15, "smooth", at=(0.0, 1.2), drop=0.26, stoop=2, turn=-16, hand=(-1.0, 4.4, 1.5), blade=(0.5, 0.75, 0.35), left=(1.5, 2.5, 1.5), head=(-2, 14, 0))
    # the blood flicked off it
    f.key(12.36, "in", stoop=6, turn=-34, hand=(-1.9, 2.5, 1.2), blade=(-0.6, -0.45, 0.35), head=(-4, 26, 0))
    f.key(12.5, "out", hand=(-1.95, 2.35, 0.9), blade=(-0.62, -0.62, -0.05))
    f.key(13.2, "smooth", at=(-0.02, 1.2), drop=0.12, stoop=0, turn=-8, roll=0, hand=(-1.75, 2.15, 1.15), blade=(-0.3, -0.62, 0.55), left=(1.45, 2.1, 1.2), head=(-10, 8, 0))
    f.key(LENGTH, "smooth", stoop=1, head=(-13, 8, 0))
    return f.motion()


def make():
    shot = Shot("DeathSam", "Scenes", LENGTH, note="A custom death: Let's dance!, the duel at dusk.")
    shot.room = (OX - 74, OZ - 74, OX + 74, OZ + 74, 60.0)
    mv, mk = victim(), killer()
    mv.build()
    mk.build()
    him = shot.actor("victim", mv)
    him.mark(0.0, w(0, 0, 2.5), 0.0).mark(LENGTH, w(0, 0, 2.5), 0.0)
    him.hold("SceneRedBlade", "Right Arm", RED, t1=DROP)
    foe = shot.actor("killer", mk, extra=True)
    foe.mark(0.0, w(0, 0, -1.5), 180.0).mark(LENGTH, w(0, 0, -1.5), 180.0)
    foe.hold("SceneMurasama", "Right Arm", SWORD)
    drop_blade(shot)

    # A: across the two of them, drawing in and round to the one who loses
    for i in range(20):
        u = i / 19
        a = math.radians(4 - 16 * u * u * (3 - 2 * u))
        d = 7.6 - 1.5 * u
        shot.cam(OPEN * u, w(-d * math.cos(a), 4.9 + 0.2 * u, d * math.sin(a)), w(0.0, 4.4, 0.05 + 0.1 * u), fov=33, ease="linear", cut=i == 0)
    # B: past the killer's sword arm
    framing.dolly(shot, OPEN, SLOW, w(-4.9, 3.6, -4.6), w(-5.1, 3.3, -4.0), w(-0.5, 3.9, 1.4), w(-0.5, 4.0, 2.2), fov0=44, fov1=42, shake=1.2, seed=2)
    # C: low, the two of them left of the brush character
    framing.dolly(shot, SLOW, LOCK, w(-6.2, 1.7, -6.2), w(-6.2, 1.9, -5.5), w(-3.0, 4.2, 0.4), w(-3.0, 4.3, 0.6), fov0=48, fov1=46, shake=0.4, seed=3)
    # D: over the raised arm
    framing.dolly(shot, LOCK, CUT, w(-3.9, 4.6, -3.4), w(-3.5, 4.4, -2.3), w(-0.5, 3.9, 3.0), w(-0.3, 3.8, 3.4), fov0=40, fov1=35, shake=0.4, seed=4)
    # E: the cut, from the side
    framing.dolly(shot, CUT, ALONE, w(-9.0, 2.6, 1.0), w(-8.4, 2.4, 1.6), w(0, 3.5, 1.9), w(0, 3.3, 2.5), fov0=40, fov1=38, shake=1.4, seed=5)
    # F: him, alone, from low
    framing.dolly(shot, ALONE, COME, w(-3.7, 1.5, 0.6), w(-3.3, 1.7, 1.3), w(0.1, 3.8, 4.8), w(0.05, 4.1, 5.2), fov0=44, fov1=42, shake=0.9, seed=6)
    # G: the killer, from lower
    framing.dolly(shot, COME, NEAR, w(-4.2, 1.1, 4.4), w(-4.6, 1.2, 4.5), w(-0.5, 3.6, 1.0), w(-0.5, 3.8, 2.3), fov0=42, fov1=40, shake=0.7, seed=7)
    # H: his face over the other's shoulder
    framing.dolly(shot, NEAR, IN, w(1.0, 3.5, 4.35), w(0.9, 3.55, 4.2), w(-0.2, 4.4, 1.7), w(-0.2, 4.45, 1.7), fov0=50, fov1=44, shake=0.5, seed=8)
    # I: past the killer's back, at him
    framing.dolly(shot, IN, OUT, w(-6.2, 2.7, 2.7), w(-5.5, 2.7, 3.1), w(-0.1, 3.8, 4.2), w(-0.05, 3.95, 4.5), fov0=40, fov1=34, shake=0.6, seed=9)
    # J: the two of them against the sky
    framing.dolly(shot, OUT, FAR, w(-9.0, 0.7, 1.0), w(-8.6, 0.6, 1.4), w(0, 3.9, 3.5), w(0, 3.7, 3.7), fov0=44, fov1=44, shake=0.5, seed=10)
    # K: small
    framing.dolly(shot, FAR, LENGTH, w(-17, 0.6, -6.0), w(-18.5, 0.7, -6.6), w(0, 5.6, -3.1), w(0, 6.2, -3.2), fov0=36, fov1=36, shake=0.2, seed=11, ease_move=False)

    shot.event(0.0, "sfx", slot="mapWindWaste")
    shot.line(0.75, "Just getting started.", hold=0.4)
    shot.line(8.2, "Play time's over.", hold=0.5)
    shot.grade = (0.0, -0.06, 0.02, (255, 250, 242))
    warm, rim = (255, 232, 204), (255, 214, 164)
    # a key from the low sun's side of the lens for each picture that is about a face; the side-on ones are left to the sky
    shot.light("spot", w(-6.5, 5.6, -4.5), w(0, 4.0, 0.8), color=warm, brightness=1.6, range=22, angle=60, shadows=False, show=(0.0, 1.85))
    shot.light("spot", w(-5.5, 5.5, -2.0), w(0, 3.6, 3.4), color=warm, brightness=1.8, range=22, angle=60, shadows=False, show=(1.82, 5.3))
    shot.light("spot", w(-5.5, 4.0, 0.5), w(0, 3.6, 5.2), color=warm, brightness=1.8, range=20, angle=60, shadows=False, show=(6.02, 7.25))
    shot.light("spot", w(-5.0, 4.6, 6.0), w(0, 3.8, 2.0), color=warm, brightness=1.6, range=20, angle=60, shadows=False, show=(7.22, 9.35))
    shot.light("spot", w(-5.5, 4.4, 1.6), w(0, 3.8, 5.2), color=warm, brightness=1.8, range=20, angle=60, shadows=False, show=(9.32, 11.25))
    shot.light("spot", w(9.0, 7.5, 11.0), w(0, 3.6, 3.0), color=rim, brightness=3.0, range=34, angle=60, shadows=False)
    return shot


def drop_blade(shot):
    """His sword from the moment the hand opens: point first, over, and flat on the ground."""
    import numpy as np
    import posekit

    actor = framing.actor(shot, "victim")
    joints, off = framing._pose(actor, DROP)
    held = posekit.fk(joints, off)["Right Arm"] @ np.array([[1, 0, 0, RED[0]], [0, 1, 0, RED[1]], [0, 0, 1, RED[2]], [0, 0, 0, 1.0]])
    turn = posekit.euler(held[:3, :3])  # (his mark faces -Z, as the set does: the character's frame is the world's, moved)
    at = held[:3, 3] + np.array(w(0, 0, 2.5))
    ground = 0.1
    p = shot.prop("SceneRedBlade", show=(DROP, None))
    yaw = math.degrees(math.atan2(held[0, 2], held[2, 2]))
    flat = (0.0, yaw + 24.0, 90.0)
    p.at(DROP, tuple(at), turn, "linear")
    p.at(DROP + 0.3, (at[0] + 0.1, 1.3, at[2] - 0.2), (turn[0] - 18, turn[1], turn[2]), "in")
    p.at(DROP + 0.5, (at[0] + 0.25, 0.45, at[2] - 0.5), (-12.0, yaw + 12.0, 60.0), "linear")
    p.at(DROP + 0.62, (at[0] + 0.3, ground + 0.14, at[2] - 0.6), flat, "out")
    p.at(DROP + 0.74, (at[0] + 0.3, ground, at[2] - 0.6), flat, "in")
    p.at(LENGTH, (at[0] + 0.3, ground, at[2] - 0.6), flat, "linear")


shot = make()
