"""The paid win cutscenes' star (shop overhaul, 2026-10-21; the owner's Q35): what the winner's copy acts on each
set, 8 s each. The sets, the camera and the effects are src/shared/Cinema/WinCuts.luau (played by
Presentation/WinCinema); the numbers here are that file's, in the star's floor frame (x right, y up, z back; the star
starts on its mark at the origin facing -z).

    winFinalPage   the Coven's Sealed one: at a table by a rain-streaked window, the last name written, the Manual
                   snapped shut, leaning back as the candles go out (the Potato Chip scene's table and chair: the
                   Table's middle 2.05 ahead, its top 2.75 high; the Chair 1.4 behind, its seat 1.75 high)
    winNewWorld    the Coven's Godhood one: walking to a roof's edge with the Manual, opening it as its pages tear
                   loose, then the arms spread over the city as its lights die (the parapet 6.7 ahead)
    winCaseClosed  the Bureau's Sealed one: crouched on a chair before a desk (the owner's R6 crouch), watching the
                   evidence board's strings snap, then the stamp slammed on the case file and a sugar cube at the lip
                   (the Chair 0.15 behind, its seat 1.745 high; the Table's middle 3.3 ahead, top 2.75)
    winCheckmate   the Bureau's Godhood one: on a vast chessboard, walking up to a giant black king and tipping it
                   over with one finger (the king's front 5.9 ahead)

and each told for the other side (the user, 2026-10-27: every shop win cutscene for both Ace and the Coven):

    winFinalPageBureau   Ace at the archive's table at dawn: the Manual's last page torn out and burned on a match,
                         the book shut and sealed in an evidence bag (the table's near edge 0.8 ahead, its top 2.75)
    winNewWorldBureau    Ace down to the courthouse's top step with the Manual, raising it high over the press as
                         the screens across the square show the news
    winCaseClosedCoven   Diavolo in the detective's armchair before the fire, the case file read and thrown on it,
                         laughing as the string wall burns (the ClubChair's cushion 2.0 high, its back behind)
    winPin               the winner of either side, cornered in a garden: the ring at the throat pulled, the blast,
                         out of the fire with the pin (14 s; the agents with torches: winHunter, winHunterB)
    winCheckmateCoven    Diavolo at a crate on a roof's edge in the rain, the white king flicked off the board and
                         over the parapet, watching it fall (the board 2.4 high, 2.4 ahead)
"""

import posekit
from animlib import J
from deathkit import kneel_key
from emotes.kit import reach
from emotes.props import BOOK_HAND, THUMB_LIP, OVER_KNEES, _low
from motion import Motion

REST = dict(root=(0, 0, 0), neck=(0, 0, 0), rShoulder=J((0, 0, 3)), lShoulder=J((0, 0, -3)))
STAND = dict(rHip=J((0, 0, 1)), lHip=J((0, 0, -1)))
LENGTH = 8.0


def walk(m, t0, t1, z0, z1, steps, upper, rise=0.0):
    """Steps from z0 to z1 (floor frame) between t0 and t1: the legs swinging in turn, the body bobbing up (so a swung
    sole never dips into the floor), the root
    swaying; `upper(t, k)` gives the key's other joints at step k."""
    span = (t1 - t0) / steps
    for k in range(steps + 1):
        t = t0 + k * span
        z = z0 + (z1 - z0) * k / steps
        lead = 1 if k % 2 == 0 else -1  # which leg is ahead at this contact
        last = k == steps
        legs = (dict(rHip=J((0, 0, 1)), lHip=J((0, 0, -1))) if k == 0 or last
                else dict(rHip=J((22 * lead, 0, 1)), lHip=J((-18 * lead, 0, -1))))
        m.key(round(t, 4), "smooth", offset=(0, 0.02 if 0 < k < steps else 0.0 + rise, z), **legs, **upper(t, k))
        if not last:  # passing: the legs together, the body up
            mid = t + span / 2
            zm = z + (z1 - z0) / steps / 2
            m.key(round(mid, 4), "smooth", offset=(0, 0.06 + rise, zm), rHip=J((4 * lead, 0, 1)),
                  lHip=J((-4 * lead, 0, -1)), **upper(mid, k))


# The Final Page (winFinalPage) -------------------------------------------------------------------------------
# Redone 2026-11-24 (art/refs/cinema/WinFinalPage.toml: the writing scene, episode 1): the body writes, not only the
# hand: each stroke drives the shoulder and a small roll of the torso, the head follows the nib. The last stroke is a
# hard slash, the pen is thrown clear, the eyes come up to the finished page (a held beat), the cover is snapped shut
# (a flinch back first), the right fist lets go and drops to the thigh as he leans back (the left hand never lies
# still: it steadies the page, then slides off the book and hangs over the chair's arm). The chin goes up and the
# head turns to the window: the profile against the lightning.
# Seated like the Potato Chip scene: the torso's middle 2.75 up and 0.75 back, so the table top is the torso frame's
# y = 0. The open Manual lies on the table, its page's middle at torso (0.0, 0.1, -2.05).
SEAT = (0, -0.25, 0.75)
SIT = dict(rHip=J((84, 0, 3), (0, 0.05, 0)), lHip=J((84, 0, -3), (0, 0.05, 0)))
FLAT_L = reach(-1, (-1.05, 0.45, -1.6), direction=(0.1, -0.25, -1.0))  # the left hand flat by the book
HOLD_L = reach(-1, (-0.85, 0.45, -1.75), direction=(0.2, -0.25, -1.0))  # ... drawn in to hold the page down
SLID_L = reach(-1, (-0.55, 0.45, -1.95), direction=(0.3, -0.25, -0.9))  # ... pushing the page up for the next line
LAP_R = reach(1, (0.7, -0.38, -1.15), direction=(-0.1, -0.9, -0.45))  # the right fist on the thigh
HANG_ARM_L = J((6, 0, -16))  # the left arm hanging off the chair's side


def write_at(x, y, lift=0.0):
    """The right fist with the pen's tip on the page at (x across, y down it)."""
    return reach(1, (0.1 + x, 0.95 + lift, -1.95 - y), direction=(-0.3, -0.6, -0.75))


page = Motion("winFinalPage", LENGTH, note="The Final Page: the last name written, the Manual snapped shut, leaning "
              "back as the candles die; a silhouette in the lightning.", unwrap=True)
page.key(0.0, "smooth", offset=SEAT, root=(-8, 0, 0), neck=(-18, 0, 0), rShoulder=write_at(-0.3, 0.0),
         lShoulder=FLAT_L, **SIT)
for i in range(12):  # the last name, in hard quick strokes; the torso rolls with them, the head follows the nib
    t = 0.2 + 0.17 * i
    x = -0.3 + 0.06 * i + (0.05 if i % 2 else -0.04)
    y = (0.06 if i % 3 == 0 else -0.04)
    left = HOLD_L if 3 <= i <= 6 else (SLID_L if i == 7 else FLAT_L)  # the page held, then pushed up a line
    page.key(round(t, 4), "linear" if 0 < i < 11 else "smooth", offset=SEAT,
             root=(-8 - (1.5 if i % 2 else 0.0), 2 - 0.5 * i, 1.2 * (1 if i % 2 else -1) * 0.5),
             neck=(-18 + (2 if i % 3 == 0 else 0), 4 - 1.1 * i, 0), rShoulder=write_at(x, y, 0.04 if i % 2 else 0.0),
             lShoulder=left, **SIT)
page.key(2.18, "in", offset=SEAT, root=(-10, -4, 0), neck=(-22, -6, 0), rShoulder=write_at(0.52, 0.2, 0.05),
         lShoulder=FLAT_L, **SIT)  # the last name's tail drawn out, long and hard
page.key(2.3, "snap", offset=SEAT, root=(-6, -3, 0), neck=(-14, -4, 0), rShoulder=write_at(0.62, 0.32, 0.55),
         lShoulder=FLAT_L, **SIT)  # the pen thrown clear: a slash off the page's edge
page.key(2.5, "out", offset=SEAT, root=(-3, 0, 0), neck=(-8, 0, 0),
         rShoulder=reach(1, (1.1, 1.25, -1.9), direction=(-0.3, -0.3, -0.85)), lShoulder=FLAT_L,
         **SIT)  # the head up: the eyes on the finished page (the held beat)
page.key(2.72, "sine", offset=SEAT, root=(-2, 1, 0), neck=(-6, 2, 0),
         rShoulder=reach(1, (1.0, 1.15, -1.95), direction=(-0.3, -0.3, -0.85)), lShoulder=FLAT_L, **SIT)
page.key(2.88, "in", offset=SEAT, root=(-3, 3, 0), neck=(-10, 4, 0),
         rShoulder=reach(1, (0.45, 1.5, -2.0), direction=(-0.55, -0.2, -0.8)), lShoulder=FLAT_L,
         **SIT)  # the cover lifted, high
page.key(3.0, "snap", offset=SEAT, root=(-13, -2, 0), neck=(-22, 0, 0),
         rShoulder=reach(1, (-0.15, 0.55, -2.0), direction=(-0.3, -0.7, -0.65)), lShoulder=FLAT_L,
         **SIT)  # SHUT
page.key(3.12, "out", offset=(SEAT[0], SEAT[1], SEAT[2] + 0.08), root=(-4, -1, 0), neck=(-12, 2, 0),
         rShoulder=reach(1, (0.1, 0.95, -1.85), direction=(-0.3, -0.5, -0.8)), lShoulder=FLAT_L,
         **SIT)  # the slam's rebound: the whole body, the hand bounced off the cover
COVER_R = reach(1, (0.35, 0.5, -1.88), direction=(-0.2, -0.6, -0.8))  # the right hand flat on the shut cover
page.key(3.4, "smooth", offset=SEAT, root=(-9, 0, 0), neck=(-14, 0, 0), rShoulder=COVER_R, lShoulder=FLAT_L, **SIT)
for t, neck, left in ((4.2, (-4, 6, 0), FLAT_L), (5.0, (2, 14, 0), SLID_L)):
    # the head up and round: the candles going, one by one (they bend towards him first)
    page.key(t, "sine", offset=SEAT, root=(-4 + t, 3 if t < 4.5 else 6, 0), neck=neck, rShoulder=COVER_R,
             lShoulder=left, **SIT)
page.key(5.55, "in", offset=SEAT, root=(-3, 0, 0), neck=(-2, 6, 0), rShoulder=COVER_R, lShoulder=SLID_L,
         **SIT)  # a breath in, forward, before leaning back
page.key(5.85, "out", offset=(SEAT[0], SEAT[1], SEAT[2] + 0.1), root=(5, -6, 0), neck=(6, -10, 0), rShoulder=LAP_R,
         lShoulder=HANG_ARM_L, **SIT)  # the fist lets go of the book; the left arm slides off, to hang
page.key(6.3, "sine", offset=(SEAT[0], SEAT[1] + 0.01, SEAT[2] + 0.16), root=(8, -10, 0), neck=(10, -22, 0),
         rShoulder=LAP_R, lShoulder=J((8, 0, -18)), **SIT)  # leaning back, the chin up, turned to the window
page.key(7.1, "sine", offset=(SEAT[0], SEAT[1] + 0.02, SEAT[2] + 0.18), root=(9, -9, 1), neck=(11, -24, 2),
         rShoulder=LAP_R, lShoulder=J((6, 0, -17)),
         **SIT)  # a breath in the stillness (the body never freezes)
page.key(8.0, "smooth", offset=(SEAT[0], SEAT[1], SEAT[2] + 0.17), root=(8, -10, 0), neck=(12, -23, 3),
         rShoulder=LAP_R, lShoulder=J((7, 0, -18)), **SIT)
page.follow("neck", 3.0, 0.75).follow(("lShoulder",), 2.5, 0.8)
page.build()


# God of the New World (winNewWorld) ---------------------------------------------------------------------------
# Rebuilt 2026-12-22 (the owner: the win most in need; the moment they love is Gojo hanging in the air, "the honored
# one"; art/refs/cinema/WinNewWorld.toml): the winner walks to the roof's edge between their kneeling followers, opens
# the Manual (its pages tear loose), goes quite still, and leaves the ground: out over the city, turning in the air to
# face the ones who kneel, the sun behind their head; one arm bent over the head, the other palm low, and held.
BOOK_DOWN = J((6, 0, -6), (0.0, 0.05, 0.0))  # the book hanging in the left hand
BOOK_UP = BOOK_HAND  # held open before the chest (Furious Scribbling's pose: its grip on the Manual fits it)
OPEN_R = reach(1, (0.45, 0.45, -1.4), direction=(-0.45, -0.2, -0.85))  # the right hand turning it open
GOD_LENGTH = 11.5
EDGE = -4.5
AIR = (0.0, 8.5, -16.0)  # where they hang: over the city, past the edge
OVER_R = reach(1, (0.45, 3.0, 0.55), direction=(-0.45, 0.85, 0.25))  # the right arm up behind the head, bent over it
PALM_L = J((34, 0, -30), (0.0, 0.05, 0.0))  # the left hand low before them, its palm out


def roof_upper(t, k):
    swing = 10 * (1 if k % 2 else -1)
    return dict(root=(-2, 2 * (1 if k % 2 else -1), 0), neck=(-3, 0, 0), rShoulder=J((swing, 0, 4)),
                lShoulder=BOOK_DOWN)


god = Motion("winNewWorld", GOD_LENGTH, note="God of the New World: to the roof's edge between the kneeling, the "
             "Manual opened as its pages tear loose, then up off the ground, over the city, turned to face them.",
             unwrap=True, floor=False)
god.key(0.0, "smooth", offset=(0, 0, 2.0), root=(0, 0, 0), neck=(-2, 0, 0), rShoulder=J((0, 0, 3)),
        lShoulder=BOOK_DOWN, **STAND)
walk(god, 0.1, 2.4, 2.0, EDGE, 5, roof_upper)
god.key(2.8, "out", offset=(0, 0, EDGE), root=(-4, 0, 0), neck=(-14, 0, 0), rShoulder=OPEN_R, lShoulder=BOOK_UP,
        **STAND)
god.key(3.1, "snap", offset=(0, 0.02, EDGE), root=(3, 0, 0), neck=(-2, 0, 0),
        rShoulder=J((34, 0, 46)), lShoulder=BOOK_UP, **STAND)  # the pages tear loose: a flinch back
god.key(3.6, "sine", offset=(0, 0, EDGE), root=(-1, 0, 0), neck=(4, 0, 0), rShoulder=J((8, 0, 14)),
        lShoulder=BOOK_UP, **STAND)  # the eyes go up after them
god.key(4.15, "sine", offset=(0, 0, EDGE), root=(-3, 0, 0), neck=(-16, 0, 0), rShoulder=J((2, 0, 8)),
        lShoulder=J((8, 0, -12)), **STAND)  # quite still, the head bowed, the hands empty (the book hangs by itself)
god.key(4.5, "in", offset=(0, 0, EDGE), root=(-4, 0, 0), neck=(-18, 0, 0), rShoulder=J((3, 0, 9)),
        lShoulder=J((6, 0, -11)), **STAND)
# Off the ground: slowly first (the soles leave the wet deck), the feet trailing, the head coming up last.
god.key(5.3, "smooth", offset=(0, 1.5, -5.6), root=(2, 0, 0), neck=(-10, 0, 0), rShoulder=J((-6, 0, 16)),
        lShoulder=J((-6, 0, -18)), rHip=J((-9, 0, 2)), lHip=J((3, 0, -2)))
god.key(6.2, "smooth", offset=(0.3, 5.2, -11.0), root=(5, 40, 0), neck=(2, 8, 0), rShoulder=J((-10, 0, 30)),
        lShoulder=J((-8, 0, -32)), rHip=J((-14, 0, 2)), lHip=J((2, 0, -2)))
god.key(7.0, "smooth", offset=(0.1, 7.9, -15.2), root=(6, 140, 0), neck=(4, 14, 0), rShoulder=J((4, 0, 70)),
        lShoulder=J((6, 0, -34)), rHip=J((-12, 0, 2)), lHip=J((5, 0, -2)))  # turning, the right arm on its way up
god.key(7.6, "smooth", offset=AIR, root=(7, 180, 0), neck=(8, 0, 0), rShoulder=J((10, 0, 150)), lShoulder=PALM_L,
        rHip=J((-11, 0, 2)), lHip=J((7, 0, -2)))
god.key(8.3, "sine", offset=(0, 8.6, -16.0), root=(8, 180, 0), neck=(14, -4, 0), rShoulder=OVER_R, lShoulder=PALM_L,
        rHip=J((-12, 0, 2)), lHip=J((8, 0, -2)))  # there: one arm over the head, one palm low, the chin up
for t, y, neck in ((9.4, 8.72, (15, -5, 1)), (10.5, 8.6, (14, -4, 2)), (GOD_LENGTH, 8.68, (15, -5, 2))):
    # held: nothing moves but the slow rise and fall
    god.key(t, "sine", offset=(0, y, -16.0), root=(8, 180, 0), neck=neck, rShoulder=OVER_R, lShoulder=PALM_L,
            rHip=J((-12, 0, 2)), lHip=J((8, 0, -2)))
god.follow("neck", 2.2, 0.8).follow(("rShoulder", "lShoulder"), 2.2, 0.8).follow(("rHip", "lHip"), 1.8, 0.7)
god.build()

# The ones who kneel (winFollowers, winFollowersB): on one roof with them, faces in the shadow, the heads bowed until
# the winner leaves the ground; then they look up, one after another (the second clip later and lower).
for name, late, low in (("winFollowers", 0.0, 0.0), ("winFollowersB", 0.45, -5.0)):
    f = Motion(name, GOD_LENGTH, note="A follower kneeling on the roof (God of the New World): the head bowed, then up "
               "to the one in the air.", unwrap=True, floor=False)
    BOWED = dict(rShoulder=J((22, 0, 7)), lShoulder=J((26, 0, -7)))
    kneel_key(f, 0.0, "smooth", lean=-14.0 + low, head=-24.0, **BOWED)
    kneel_key(f, 2.6, "sine", lean=-16.0 + low, head=-26.0, **BOWED)
    kneel_key(f, 4.9 + late, "sine", lean=-15.0 + low, head=-25.0, **BOWED)
    kneel_key(f, 5.7 + late, "out", lean=-4.0 + low, head=14.0, rShoulder=J((8, 0, 9)), lShoulder=J((10, 0, -9)))
    kneel_key(f, 7.4 + late, "sine", lean=2.0 + low, head=24.0, rShoulder=J((-4, 0, 12)), lShoulder=J((-2, 0, -12)))
    kneel_key(f, 9.5, "sine", lean=1.0 + low, head=23.0, rShoulder=J((-3, 0, 11)), lShoulder=J((-1, 0, -11)))
    kneel_key(f, GOD_LENGTH, "smooth", lean=2.0 + low, head=24.0, rShoulder=J((-4, 0, 12)), lShoulder=J((-2, 0, -12)))
    f.build()


# Case Closed (winCaseClosed) ----------------------------------------------------------------------------------
# Redone 2026-11-24 (art/refs/cinema/WinCaseClosed.toml: L crouched in his chair): crouched on the chair (Chair Perch's
# way), the thumb at the lip, watching the board's strings snap (2.4-4.2); the head follows each snap and the left
# hand flinches on its knee with them (it was frozen over the knees for the whole clip); then the left hand pins the
# file's corner while the right brings the stamp up high and slams it (4.8), the body dropping on it; the stamp
# lifted off, a sugar cube from the bowl to the lip, the left hand back on its knee, the other way.
SEAT_TOP = 1.745
STAMP_AT = (0.8, -0.65, -2.25)  # the stamp on the desk, torso frame (crouched)
FILE_AT = (0.0, -0.4, -2.3)  # the case file's middle, under the stamp's blow
BOWL_AT = (1.5, -0.6, -2.2)  # (on the right, past the stamp: the right hand never crosses the left arm)
KNEE_L2 = reach(-1, (-0.2, -0.5, -1.5), direction=(0.35, -0.35, -0.9))  # the left hand drawn in on the knee
KNEE_L3 = reach(-1, (-0.5, -0.6, -1.45), direction=(0.25, -0.4, -0.9))  # ... slid out along it
PIN_L = reach(-1, (-0.85, -0.3, -2.15), direction=(0.2, -0.8, -0.6))  # the left hand holding the file's corner


def perch(m, t, ease, root, **joints):
    _low(m, t, ease, root, z=0.12, seat=SEAT_TOP, **joints)


case = Motion("winCaseClosed", LENGTH, note="Case Closed: crouched on the chair, watching the strings snap; the stamp "
              "slammed down, a sugar cube to the lip.", unwrap=True)
for t, neck, left in ((0.0, (8, 0, -2), OVER_KNEES), (0.9, (9, -3, -3), OVER_KNEES), (1.6, (9, -6, -4), KNEE_L3),
                      (2.4, (10, 4, -2), KNEE_L3), (2.62, (8, 10, -1), KNEE_L2), (3.1, (8, -10, -6), KNEE_L2),
                      (3.33, (9, -4, -4), OVER_KNEES), (3.7, (10, 8, 0), OVER_KNEES), (4.15, (6, 0, 0), KNEE_L3)):
    # (the head turned to each string as it goes: 2.5, 3.05, 3.55; the left hand tightens on the knee and eases)
    perch(case, t, "sine" if t not in (2.62, 3.1) else "out", (-12, 0, 0), neck=neck, rShoulder=THUMB_LIP,
          lShoulder=left)
perch(case, 4.4, "smooth", (-22, -6, 0), neck=(-14, 6, 0),
      rShoulder=reach(1, (STAMP_AT[0], STAMP_AT[1] + 0.55, STAMP_AT[2]), direction=(-0.2, -0.75, -0.6)),
      lShoulder=PIN_L)  # a hand to the stamp, the other to the file's corner
perch(case, 4.68, "in", (-12, -2, 0), neck=(-8, 4, 0),
      rShoulder=reach(1, (0.25, 0.55, -2.0), direction=(-0.2, -0.3, -0.9)), lShoulder=PIN_L)  # lifted high, the head up
perch(case, 4.8, "snap", (-27, 0, 0), neck=(-24, 0, 0),
      rShoulder=reach(1, (FILE_AT[0], FILE_AT[1] + 0.55, FILE_AT[2]), direction=(-0.1, -0.85, -0.5)),
      lShoulder=PIN_L)  # CLOSED
perch(case, 5.05, "out", (-22, 0, 0), neck=(-18, 0, 0),
      rShoulder=reach(1, (FILE_AT[0] + 0.08, FILE_AT[1] + 0.58, FILE_AT[2]), direction=(-0.1, -0.8, -0.55)),
      lShoulder=PIN_L)  # (held down a beat: the stamp stays on it)
perch(case, 5.4, "smooth", (-17, -4, 0), neck=(-14, -6, 0),
      rShoulder=reach(1, (BOWL_AT[0] - 0.25, BOWL_AT[1] + 0.9, BOWL_AT[2] + 0.3), direction=(0.1, -0.6, -0.7)),
      lShoulder=KNEE_L2)  # up off it
perch(case, 5.8, "smooth", (-16, -8, 0), neck=(-14, -12, 0),
      rShoulder=reach(1, (BOWL_AT[0], BOWL_AT[1] + 0.5, BOWL_AT[2]), direction=(0.2, -0.75, -0.6)),
      lShoulder=KNEE_L2)  # into the bowl
perch(case, 6.5, "sine", (-12, 2, 0), neck=(0, 6, 0), rShoulder=THUMB_LIP, lShoulder=KNEE_L3)  # to the lip
perch(case, 7.2, "sine", (-11, 3, 0), neck=(1, 7, 1), rShoulder=THUMB_LIP, lShoulder=KNEE_L3)
perch(case, 8.0, "smooth", (-11, 2, 0), neck=(2, 8, 2), rShoulder=THUMB_LIP, lShoulder=OVER_KNEES)
case.follow("neck", 2.2, 0.75).follow(("rShoulder", "lShoulder"), 3.0, 0.7)
case.build()


# Checkmate (winCheckmate) -------------------------------------------------------------------------------------
# The left hand behind the back, the right loose at the side; a tug at the tie's knot (0.4-1.3); three steps up to the
# king (2.0-3.4, to z -3.6); one finger to its side, drawn back a hair and a push (3.5-4.2); back a step, watching it
# fall and shatter; the chin up, held to the end (2026-11-15: both hands were behind the back the whole clip, mirror
# images, and the end still moved).
BEHIND_L = J((-22, 0, -14), (0.0, 0.0, 0.18))
HANG_R = J((4, 0, 7))  # the right arm loose at the side
EASY_R = J((-5, 0, 9))  # ... the hand a little behind the hip: at ease
TIE_R = reach(1, (0.15, 0.82, -0.8), direction=(-0.5, 0.6, -0.6))  # the right hand at the tie's knot
UP_TO = -3.6
TOUCH = reach(1, (0.25, 1.15, -2.2), direction=(-0.1, 0.05, -1.0))  # one finger on the king's side
DRAWN = reach(1, (0.27, 1.13, -2.05), direction=(-0.1, 0.05, -1.0))  # ... a hair back
PUSH = reach(1, (0.2, 1.15, -2.45), direction=(-0.1, 0.05, -1.0))


def board_upper(t, k):
    swing = 12 * (1 if k % 2 else -1)
    return dict(root=(-1, 1.5 * (1 if k % 2 else -1), 0), neck=(-2, 0, 0), rShoulder=J((swing, 0, 7)),
                lShoulder=J((-22 + (5 if k % 2 else -3), 0, -14 - (2 if k % 2 else 0)), (0.0, 0.0, 0.18)))  # (the hand behind the back shifts with the steps)


mate = Motion("winCheckmate", LENGTH, note="Checkmate: up to the giant black king, one finger, a push; it falls and "
              "shatters while the white pieces light up.", unwrap=True, floor=True)
mate.key(0.0, "smooth", offset=(0, 0, 0), root=(0, 0, 0), neck=(-6, 0, 0), rShoulder=HANG_R, lShoulder=BEHIND_L,
         **STAND)
mate.key(0.4, "in", offset=(0, 0, 0), root=(0, -2, 0), neck=(-8, 0, 0), rShoulder=J((-8, 0, 8)), lShoulder=BEHIND_L,
         **STAND)  # (the arm back a little first)
mate.key(0.75, "out", offset=(0, 0, 0), root=(-2, -3, 0), neck=(-10, -2, 0), rShoulder=TIE_R, lShoulder=BEHIND_L,
         **STAND)  # the knot of the tie
mate.key(0.95, "sine", offset=(0, 0, 0), root=(-1, -3, 0), neck=(-4, 0, 3), rShoulder=reach(1, (0.15, 0.7, -0.8),
         direction=(-0.5, 0.6, -0.6)), lShoulder=BEHIND_L, **STAND)  # tugged straight
mate.key(1.3, "sine", offset=(0, 0, 0), root=(0, 0, 0), neck=(-2, 0, 0), rShoulder=HANG_R, lShoulder=BEHIND_L,
         **STAND)
mate.key(1.7, "sine", offset=(0, 0, 0), root=(1, 0, 0), neck=(4, 0, 0), rShoulder=HANG_R,
         lShoulder=J((-20, 0, -13), (0.0, 0.0, 0.18)), **STAND)  # the eyes up to the king
walk(mate, 2.0, 3.4, 0.0, UP_TO, 3, board_upper)
mate.key(3.5, "in", offset=(0, 0, UP_TO), root=(0, 0, 0), neck=(4, 0, 0), rShoulder=J((-6, 0, 8)),
         lShoulder=BEHIND_L, **STAND)  # (the arm back a little first)
mate.key(3.75, "out", offset=(0, 0, UP_TO), root=(-2, 0, 0), neck=(4, 0, 0), rShoulder=TOUCH, lShoulder=BEHIND_L,
         **STAND)
mate.key(3.95, "sine", offset=(0, 0, UP_TO), root=(-2, 0, 0), neck=(4, 0, 0), rShoulder=TOUCH, lShoulder=BEHIND_L,
         **STAND)
mate.key(4.06, "in", offset=(0, 0, UP_TO + 0.03), root=(-1, 0, 0), neck=(4, 0, 0), rShoulder=DRAWN,
         lShoulder=BEHIND_L, **STAND)
mate.key(4.15, "out", offset=(0, 0, UP_TO - 0.05), root=(-5, 0, 0), neck=(2, 0, 0), rShoulder=PUSH,
         lShoulder=J((-15, 0, -10), (0.0, 0.0, 0.16)), **STAND)  # the push (the other hand braced behind)
mate.key(4.6, "smooth", offset=(0, 0, UP_TO), root=(0, 0, 0), neck=(6, 0, 0), rShoulder=HANG_R,
         lShoulder=BEHIND_L, **STAND)
walk(mate, 4.9, 5.4, UP_TO, UP_TO + 1.0, 1, board_upper)  # a step back
mate.key(5.75, "sine", offset=(0, 0, UP_TO + 1.0), root=(2, 0, 0), neck=(10, -3, 0), rShoulder=HANG_R,
         lShoulder=BEHIND_L, **STAND)  # watching it fall
for t, neck, shift in ((6.2, (11, -12, 2), 0.0), (7.1, (10, -10, 1), 0.04), (8.0, (12, -13, 2), -0.02)):
    # then towards us, held; the weight easing from foot to foot (a held body never freezes)
    mate.key(t, "sine", offset=(shift, 0, UP_TO + 1.0), root=(2, 0, -30 * shift), neck=neck, rShoulder=EASY_R,
             lShoulder=BEHIND_L, **STAND)
mate.follow("neck", 2.0, 0.8).follow(("rShoulder", "lShoulder"), 3.0, 0.75)
mate.build()



# The Final Page, for the Bureau (winFinalPageBureau) ---------------------------------------------------------
# Standing at the archive's table (its near edge 0.8 ahead, the top 2.75 high: torso frame y -0.25), the open Manual
# before it (its middle 1.75 ahead). Reading (0-1.6); the last page torn out (2.3-2.45); a match from the box, struck
# (2.6-3.05) and put to the page's corner (3.45); the page held up burning, watched (3.6-5.0); the book shut (5.55)
# and pressed into the evidence bag, sealed (6.0-6.5); straightening into the light.
LEAN = dict(rHip=J((14, 0, 1)), lHip=J((14, 0, -1)))  # (the hips back a little: leaning over the table)
PALM_L = reach(-1, (-1.15, -0.05, -1.55), direction=(0.15, -0.6, -0.8))  # the left hand flat on the table
PAGE_R = reach(1, (0.75, 0.1, -2.05), direction=(-0.2, -0.55, -0.8))  # the right hand on the last page's corner
TORN = reach(1, (0.75, 0.75, -1.15), direction=(-0.25, 0.35, -0.9))  # the page up off the book
SHOWN = reach(1, (0.95, 0.95, -1.2), direction=(-0.15, 0.6, -0.8))  # held up beside the face (2026-11-24: it covered the face), burning
BOX_L = reach(-1, (-1.25, -0.05, -1.25), direction=(0.2, -0.55, -0.8))  # the matchbox on the table
STRIKE_L = reach(-1, (-0.75, 0.35, -1.2), direction=(0.35, 0.05, -0.9))
TO_PAGE = reach(-1, (0.05, 0.6, -1.2), direction=(0.55, 0.25, -0.75))  # the match to the page's lower corner
BOOK_R = reach(1, (0.55, 0.1, -1.75), direction=(-0.25, -0.55, -0.8))
SHUT_R = reach(1, (-0.15, 0.15, -1.75), direction=(-0.45, -0.55, -0.7))
PRESS_R = reach(1, (0.25, 0.05, -1.75), direction=(-0.2, -0.65, -0.75))
SIDE_R, SIDE_L = J((4, 0, 5)), J((4, 0, -5))

final = Motion("winFinalPageBureau", LENGTH, note="The Final Page, for the Bureau: at the archive's table at dawn, "
               "the Manual's last page torn out and burned, the book sealed in an evidence bag.", unwrap=True,
               floor=True)
for t, neck, root in ((0.0, (-34, 0, 0), (-12, 0, 0)), (0.9, (-36, -4, 0), (-12, -2, 0)),
                      (1.6, (-33, 4, 0), (-13, 1, 0))):  # reading the last page
    final.key(t, "sine", offset=(0, 0, 0), root=root, neck=neck, rShoulder=SIDE_R, lShoulder=PALM_L, **LEAN)
final.key(1.78, "in", offset=(0, 0, 0), root=(-13, 1, 0), neck=(-33, 4, 0), rShoulder=J((-8, 0, 5)), lShoulder=PALM_L,
          **LEAN)  # (the arm back a little before reaching for the page)
final.key(2.1, "smooth", offset=(0, 0, 0), root=(-16, 4, 0), neck=(-30, 6, 0), rShoulder=PAGE_R, lShoulder=PALM_L,
          **LEAN)
final.key(2.3, "in", offset=(0, 0, 0), root=(-15, 4, 0), neck=(-28, 6, 0), rShoulder=PAGE_R, lShoulder=PALM_L,
          **LEAN)  # a grip on it
final.key(2.38, "in", offset=(0, -0.01, 0), root=(-16, 4, 0), neck=(-29, 6, 0),
          rShoulder=reach(1, (0.75, -0.14, -1.95), direction=(-0.2, -0.65, -0.75)), lShoulder=PALM_L,
          **LEAN)  # (pressed down first)
final.key(2.45, "snap", offset=(0, 0.02, 0.05), root=(-6, -2, 0), neck=(-14, 2, 0), rShoulder=TORN,
          lShoulder=PALM_L, **LEAN)  # torn out
final.key(2.58, "in", offset=(0, 0, 0), root=(-7, -4, 0), neck=(-16, -6, 0), rShoulder=TORN,
          lShoulder=reach(-1, (-1.35, -0.16, -1.45), direction=(0.1, -0.6, -0.8)), **LEAN)  # (pushed off the table)
final.key(2.7, "out", offset=(0, 0, 0), root=(-8, -6, 0), neck=(-18, -10, 0), rShoulder=TORN, lShoulder=BOX_L, **LEAN)
final.key(2.93, "in", offset=(0, 0, 0), root=(-7, -4, 0), neck=(-11, -5, 0), rShoulder=TORN,
          lShoulder=reach(-1, (-0.95, 0.3, -1.2), direction=(0.35, 0.05, -0.9)), **LEAN)  # (drawn back to strike)
final.key(3.05, "snap", offset=(0, 0, 0), root=(-6, -3, 0), neck=(-10, -2, 0), rShoulder=TORN,
          lShoulder=reach(-1, (-0.45, 0.55, -1.3), direction=(0.5, 0.2, -0.8)), **LEAN)  # struck
final.key(3.45, "smooth", offset=(0, 0, 0), root=(-4, 0, 0), neck=(-4, 2, 0), rShoulder=SHOWN, lShoulder=TO_PAGE,
          **LEAN)  # it catches
final.key(3.57, "in", offset=(0, 0, 0), root=(-4, 0, 0), neck=(-3, 2, 0), rShoulder=SHOWN,
          lShoulder=reach(-1, (-0.05, 0.85, -1.1), direction=(0.5, 0.35, -0.75)), **LEAN)  # (the match up, away)
final.key(3.75, "out", offset=(0, 0, 0), root=(-3, 0, 0), neck=(-2, 2, 0), rShoulder=SHOWN,
          lShoulder=reach(-1, (-0.9, -0.2, -0.9), direction=(0.2, -0.8, -0.5)), **LEAN)  # the match shaken out
for t, neck in ((4.15, (2, 4, 0)), (4.65, (0, -2, 0))):  # watching it burn down to the fingers
    final.key(t, "sine", offset=(0, 0, 0), root=(-2, 0, 0), neck=neck, rShoulder=SHOWN, lShoulder=SIDE_L, **LEAN)
final.key(4.73, "in", offset=(0, 0.01, 0), root=(-1, 0, 0), neck=(2, 0, 0),
          rShoulder=reach(1, (0.3, 1.25, -1.15), direction=(-0.3, 0.6, -0.7)), lShoulder=SIDE_L,
          **LEAN)  # (a flinch up as it reaches the fingers)
final.key(4.85, "out", offset=(0, 0, 0), root=(-8, 0, 0), neck=(-16, 0, 0),
          rShoulder=reach(1, (0.7, 0.4, -1.2), direction=(-0.2, -0.3, -0.9)), lShoulder=SIDE_L, **LEAN)  # let go
final.key(5.03, "smooth", offset=(0, 0, 0), root=(-14, 0, 0), neck=(-28, 0, 0), rShoulder=BOOK_R,
          lShoulder=J((-9, 0, -6)), **LEAN)  # (the left arm back first)
final.key(5.12, "in", offset=(0, 0, 0), root=(-13, 1, 0), neck=(-27, 1, 0),
          rShoulder=reach(1, (0.72, 0.3, -1.75), direction=(-0.25, -0.5, -0.8)), lShoulder=PALM_L,
          **LEAN)  # (the cover lifted the other way first)
final.key(5.2, "snap", offset=(0, 0, 0), root=(-15, -2, 0), neck=(-30, -2, 0), rShoulder=SHUT_R, lShoulder=PALM_L,
          **LEAN)  # shut
final.key(5.5, "smooth", offset=(0, 0, 0), root=(-16, 0, 0), neck=(-30, 0, 0), rShoulder=PRESS_R,
          lShoulder=reach(-1, (-0.5, 0.05, -1.5), direction=(0.25, -0.65, -0.7)), **LEAN)  # into the bag
final.key(5.85, "in", offset=(0, -0.02, 0), root=(-17, 0, 0), neck=(-32, 0, 0),
          rShoulder=reach(1, (0.3, -0.02, -1.75), direction=(-0.2, -0.7, -0.7)),
          lShoulder=reach(-1, (-0.52, -0.16, -1.44), direction=(0.25, -0.75, -0.6)), **LEAN)  # sealed, pressed
final.key(6.05, "in", offset=(0, -0.03, 0), root=(-19, 0, 0), neck=(-34, 0, 0),
          rShoulder=reach(1, (0.3, -0.04, -1.72), direction=(-0.2, -0.7, -0.7)), lShoulder=SIDE_L,
          **LEAN)  # (a last weight onto it before rising)
# straightening, the face up into the light, the right hand left on the sealed bag (2026-11-15: both hands hung at
# the sides, mirror images, and it was still rising at the end; now it stands by 6.4 and holds)
BAG_R = reach(1, (0.32, -0.08, -1.42), direction=(-0.15, -0.75, -0.65))
final.key(6.4, "out", offset=(0, 0, 0.1), root=(0, 0, 0), neck=(5, 0, 0), rShoulder=BAG_R, lShoulder=J((2, 0, -7)),
          **STAND)
final.key(7.2, "sine", offset=(0, 0, 0.11), root=(1, 2, 0), neck=(7, 3, 0), rShoulder=BAG_R, lShoulder=J((3, 0, -8)),
          **STAND)
final.key(8.0, "smooth", offset=(0, 0, 0.12), root=(1, 1, 0), neck=(8, 4, 0), rShoulder=BAG_R, lShoulder=J((2, 0, -7)),
          **STAND)
final.follow("neck", 2.4, 0.75).follow(("rShoulder", "lShoulder"), 2.8, 0.72)
final.build()


# God of the New World, for the Bureau (winNewWorldBureau) -----------------------------------------------------
# From the portico two steps down to the top step's edge (0.3-1.4) with the Manual shut at the left side; the book
# taken into the right hand before the chest (2.0-2.5); raised high over the head (2.8-3.55) as the screens across the
# square show the news and the press's cameras go off; turned to one side and the other with it up (3.6-6.0); brought
# down to the chest, held there, the chin up (6.3-8.0).
STEPS_FROM, STEPS_TO = 1.6, 0.25
HIGH = J((172, 0, 8), (0.0, 0.05, 0.0))  # the right arm straight up
CHEST_R = J((128, 0, 14), (0.0, 0.05, 0.0))  # the right arm half raised, the Manual upright beside the head, its cover out
CHEST_L = reach(-1, (-0.2, 0.0, -1.1), direction=(0.6, -0.2, -0.75))


def steps_upper(t, k):
    swing = 9 * (1 if k % 2 else -1)
    return dict(root=(-1, 2 * (1 if k % 2 else -1), 0), neck=(-8, 0, 0), rShoulder=J((swing, 0, 4)),
                lShoulder=BOOK_DOWN)


court = Motion("winNewWorldBureau", LENGTH, note="God of the New World, for the Bureau: down to the courthouse's top "
               "step with the Manual, raised high over the press as the news breaks.", unwrap=True, floor=True)
court.key(0.0, "smooth", offset=(0, 0, STEPS_FROM), root=(0, 0, 0), neck=(-6, 0, 0), rShoulder=J((0, 0, 3)),
          lShoulder=BOOK_DOWN, **STAND)
walk(court, 0.3, 1.4, STEPS_FROM, STEPS_TO, 2, steps_upper)
court.key(1.9, "sine", offset=(0, 0, STEPS_TO), root=(-2, 0, 0), neck=(-14, -4, 0), rShoulder=J((0, 0, 3)),
          lShoulder=BOOK_DOWN, **STAND)  # looking down on them
court.key(2.25, "smooth", offset=(0, 0, STEPS_TO), root=(0, 0, 0), neck=(-6, 0, 0), rShoulder=CHEST_R,
          lShoulder=CHEST_L, **STAND)  # the book to the right hand
court.key(2.55, "in", offset=(0, -0.03, STEPS_TO), root=(-4, 0, 0), neck=(-4, 0, 0),
          rShoulder=reach(1, (0.7, 0.5, -0.9), direction=(-0.2, 0.4, -0.9)), lShoulder=J((4, 0, -6)), **STAND)
court.key(3.3, "out", offset=(0, 0.06, STEPS_TO), root=(6, 0, 0), neck=(14, 0, 0), rShoulder=HIGH,
          lShoulder=J((20, 0, -26)), **STAND)  # raised
court.key(3.55, "sine", offset=(0, 0.07, STEPS_TO), root=(7, 0, 0), neck=(16, 0, 0),
          rShoulder=J((176, 0, 6), (0.0, 0.06, 0.0)), lShoulder=J((22, 0, -30)), **STAND)
for t, yaw, left in ((4.3, 12, J((18, 0, -26))), (5.0, -10, J((26, 0, -34))), (5.5, 2, J((14, 0, -22)))):
    # turned to one side of the press and the other (the free arm opens to each side: it was dead before)
    court.key(t, "sine", offset=(0, 0.06, STEPS_TO), root=(6, yaw, 0), neck=(12, yaw * 0.6, 0), rShoulder=HIGH,
              lShoulder=left, **STAND)
court.key(5.6, "in", offset=(0, 0.07, STEPS_TO), root=(7, 2, 0), neck=(14, 1, 0),
          rShoulder=J((178, 0, 4), (0.0, 0.06, 0.0)), lShoulder=J((20, 0, -28)), **STAND)  # (up a last inch first)
court.key(5.85, "out", offset=(0, 0.02, STEPS_TO), root=(2, 0, 0), neck=(8, 0, 0), rShoulder=CHEST_R,
          lShoulder=J((4, 0, -6)), **STAND)  # down to the chest (2026-11-24: by 5.85 now, held 2.1 s to the end)
court.key(6.2, "sine", offset=(0, 0.02, STEPS_TO), root=(3, 1, 0), neck=(11, 1, 0), rShoulder=CHEST_R,
          lShoulder=J((4, 0, -6)), **STAND)
court.key(7.2, "sine", offset=(0, 0.02, STEPS_TO), root=(3, 2, 0), neck=(10, 2, 0), rShoulder=CHEST_R,
          lShoulder=J((5, 0, -7)), **STAND)
court.key(8.0, "smooth", offset=(0, 0.03, STEPS_TO), root=(3, 0, 0), neck=(12, 0, 0), rShoulder=CHEST_R,
          lShoulder=J((4, 0, -6)), **STAND)
court.follow("neck", 2.4, 0.75).follow(("rShoulder", "lShoulder"), 2.6, 0.72)
court.build()


# Case Closed, for the Coven (winCaseClosedCoven) --------------------------------------------------------------
# Sat back in the detective's armchair (its cushion 2.0 high) before the fire, the case file held up in the right
# hand and read (0-2.0); shut, a look at the fire (2.0-2.6); thrown on it (3.2); laughing as the flames reach the
# string wall (3.8-5.8); the chin on the fist, watching it burn (6.3-8.0).
CHAIR_SIT = dict(rHip=J((80, 0, 4), (0, 0.05, 0)), lHip=J((80, 0, -4), (0, 0.05, 0)))
FILE_UP = reach(1, (0.35, 0.45, -1.2), direction=(-0.35, 0.4, -0.85))  # the file held up to read
TURN_L = reach(-1, (-0.15, 0.4, -1.25), direction=(0.55, 0.3, -0.8))  # the left hand turning its pages
REST_R = reach(1, (1.35, -0.75, -0.6), direction=(0.05, -0.9, -0.45))  # the hands on the armrests
REST_L = reach(-1, (-1.35, -0.75, -0.6), direction=(-0.05, -0.9, -0.45))
# (2026-11-15: the laugh with both hands on the armrests and the steepled fingers were mirror images. Now the left
# palm goes over the face as the laugh takes him, and it ends with the chin on the right fist, the left hand on its
# armrest, watching the wall burn.)
FACE_L = reach(-1, (-0.12, 1.42, -0.85), direction=(0.45, 0.55, -0.7))  # the left palm over the face, laughing
CHIN_R = reach(1, (0.08, 0.98, -0.72), direction=(-0.3, 0.9, -0.3))  # the right fist under the chin


def chair(m, t, ease, root, back=0.0, **joints):
    pose = dict(root=J(root), **CHAIR_SIT)
    ox, oy, oz = posekit.on_seat(pose, (0.0, 0.0, 0.7 + back), seat=2.0)
    m.key(round(t, 4), ease, offset=(ox, oy, oz), root=root, **CHAIR_SIT, **joints)


den = Motion("winCaseClosedCoven", LENGTH, note="Case Closed, for the Coven: in the detective's armchair, the case "
             "file read and thrown on the fire, laughing as the string wall burns.", unwrap=True)
for t, neck in ((0.0, (-10, 0, 0)), (0.8, (-12, -4, 0)), (1.5, (-9, 3, 0))):  # reading it, unhurried
    chair(den, t, "sine", (8, 0, 0), neck=neck, rShoulder=FILE_UP, lShoulder=TURN_L)
chair(den, 1.72, "in", (8, 0, 0), neck=(-7, 2, 0), rShoulder=FILE_UP,
      lShoulder=reach(-1, (0.0, 0.62, -1.3), direction=(0.6, 0.35, -0.7)))  # (the cover pushed shut first)
chair(den, 2.0, "smooth", (8, 0, 0), neck=(-4, 0, 0), rShoulder=FILE_UP, lShoulder=REST_L)  # shut
chair(den, 2.55, "sine", (6, -6, 0), neck=(-2, -8, 0), rShoulder=FILE_UP, lShoulder=REST_L)  # a look at the fire
chair(den, 2.95, "in", (12, 8, 0), neck=(0, -2, 0),
      rShoulder=reach(1, (1.3, 0.9, -0.2), direction=(0.3, 0.5, -0.8)), lShoulder=REST_L)  # drawn back
chair(den, 3.2, "snap", (-4, -6, 0), neck=(-6, -4, 0),
      rShoulder=reach(1, (0.5, 0.35, -1.9), direction=(-0.15, 0.1, -1.0)), lShoulder=REST_L)  # thrown
chair(den, 3.55, "out", (0, -2, 0), neck=(-4, 0, 0), rShoulder=reach(1, (0.8, 0.1, -1.6), direction=(0, -0.4, -0.9)),
      lShoulder=REST_L)
chair(den, 3.72, "in", (2, -2, 0), neck=(-6, 0, 0), rShoulder=REST_R,
      lShoulder=reach(-1, (-1.65, -1.05, -0.3), direction=(-0.1, -0.9, -0.35)))  # (the hand down first)
for t, root, neck, left in ((4.0, (14, 0, 0), (18, 0, 0), FACE_L), (4.35, (10, 0, 0), (10, 0, 0), FACE_L),
                            (4.7, (16, 0, 0), (22, 0, 0), FACE_L), (5.05, (11, 0, 0), (12, 0, 0), FACE_L),
                            (5.4, (17, 0, 0), (24, 2, 0), FACE_L), (5.8, (10, 0, 0), (6, 0, 0), REST_L)):
    # the laugh: thrown back, shaking, the palm over the face; then the hand down again as it dies
    chair(den, t, "sine", root, back=0.05, neck=neck, rShoulder=REST_R, lShoulder=left)
    if t == 5.4:  # (the palm pressed up over the brow at the laugh's top, before it comes down)
        chair(den, 5.55, "in", (16, 0, 0), back=0.05, neck=(23, 2, 0), rShoulder=REST_R,
              lShoulder=reach(-1, (-0.02, 1.72, -0.7), direction=(0.45, 0.65, -0.6)))
chair(den, 6.0, "in", (8, 0, 0), neck=(0, 0, 0), rShoulder=reach(1, (1.62, -1.05, -0.3), direction=(0.1, -0.9, -0.35)),
      lShoulder=REST_L)  # (the right hand down off the armrest first)
chair(den, 6.3, "out", (4, 0, 0), neck=(-6, 0, 0), rShoulder=CHIN_R, lShoulder=REST_L)  # the chin on the fist
chair(den, 7.2, "sine", (3, 1, 0), neck=(-8, 2, 0), rShoulder=CHIN_R, lShoulder=REST_L)
chair(den, 8.0, "smooth", (3, 0, 0), neck=(-7, 0, 0), rShoulder=CHIN_R, lShoulder=REST_L)
den.follow("neck", 2.6, 0.72).follow(("rShoulder", "lShoulder"), 2.8, 0.72)
den.build()


# Checkmate, for the Coven (winCheckmateCoven) -----------------------------------------------------------------
# At the crate by the roof's edge in the rain, a hand behind the back, looking down at the board (0-1.6); leaning
# in, one finger to the white king (2.1-2.5) and a flick (2.7) that sends it over the parapet; watching it fall
# (2.8-5.0); the head thrown back in the lightning (5.4), turned from the edge, facing us to the end (6.3-8.0).
KING_AT = (0.3, -0.3, -2.0)  # the white king's middle on the board, torso frame
ON_KING = reach(1, (KING_AT[0] + 0.05, KING_AT[1] + 0.1, KING_AT[2] + 0.35), direction=(-0.1, -0.2, -1.0))
DRAWN_K = reach(1, (KING_AT[0] + 0.08, KING_AT[1] + 0.13, KING_AT[2] + 0.55), direction=(-0.1, -0.2, -1.0))
FLICK = reach(1, (KING_AT[0] - 0.05, KING_AT[1] + 0.15, KING_AT[2] - 0.15), direction=(-0.1, -0.1, -1.0))

# (2026-11-15, the motion report: both hands behind the back were mirror images and no big move was drawn back
# first; it walked off at the end, so no ending pose held. Now the left hand stays behind the back and the right
# works; every big move winds up first; after the laugh he turns his back on the drop in one pivot and stands facing
# us, the lightning behind him, held to the end.)
roof = Motion("winCheckmateCoven", LENGTH, note="Checkmate, for the Coven: at a crate on a roof's edge in the rain, "
              "the white king flicked over the parapet, watched all the way down.", unwrap=True, floor=True)
roof.key(0.0, "smooth", offset=(0, 0, 0), root=(-4, 0, 0), neck=(-30, 0, 0), rShoulder=HANG_R, lShoulder=BEHIND_L,
         **STAND)
roof.key(1.5, "sine", offset=(0, 0, 0), root=(-5, 2, 0), neck=(-32, 4, 0), rShoulder=J((2, 0, 8)), lShoulder=BEHIND_L,
         **STAND)
roof.key(1.85, "in", offset=(0, 0, 0.02), root=(-2, 1, 0), neck=(-30, 2, 0), rShoulder=J((-10, 0, 8)),
         lShoulder=BEHIND_L, **STAND)  # (a breath in, the arm back, before leaning in)
roof.key(2.15, "out", offset=(0, 0, -0.1), root=(-16, 0, 0), neck=(-24, 0, 0),
         rShoulder=reach(1, (0.8, 0.2, -1.6), direction=(-0.1, -0.3, -0.95)), lShoulder=BEHIND_L, **LEAN)
roof.key(2.5, "sine", offset=(0, 0, -0.1), root=(-18, 0, 0), neck=(-26, 2, 0), rShoulder=ON_KING,
         lShoulder=BEHIND_L, **LEAN)  # one finger to it
roof.key(2.62, "in", offset=(0, 0, -0.08), root=(-17, 0, 0), neck=(-26, 2, 0), rShoulder=DRAWN_K,
         lShoulder=BEHIND_L, **LEAN)  # (drawn back)
roof.key(2.7, "snap", offset=(0, 0, -0.12), root=(-19, 0, 0), neck=(-26, 0, 0), rShoulder=FLICK, lShoulder=BEHIND_L,
         **LEAN)  # the flick
roof.key(3.1, "out", offset=(0, 0, -0.1), root=(-14, 0, 0), neck=(-36, 0, 0), rShoulder=J((6, 0, 10)),
         lShoulder=J((-30, 0, -12), (0.0, 0.0, 0.14)), **LEAN)  # (the hand behind the back flung out a little by the flick)
for t, neck, left in ((3.9, (-44, 2, 0), J((-26, 0, -14), (0.0, 0.0, 0.16))),
                       (4.7, (-48, -2, 0), BEHIND_L)):  # down after it, all the way
    roof.key(t, "sine", offset=(0, 0, -0.1), root=(-12, 0, 0), neck=neck, rShoulder=J((4, 0, 9)),
             lShoulder=left, **LEAN)
roof.key(5.12, "in", offset=(0, -0.03, -0.1), root=(-17, 0, 0), neck=(-50, 0, 0), rShoulder=J((2, 0, 8)),
         lShoulder=BEHIND_L, **LEAN)  # (down, gathered, before the head goes back)
roof.key(5.4, "out", offset=(0, 0.04, 0), root=(10, 0, 0), neck=(26, 0, 0), rShoulder=J((-8, 0, 30)),
         lShoulder=J((-26, 0, -10), (0.0, 0.0, 0.12)), **STAND)  # the head thrown back in the lightning
roof.key(5.72, "sine", offset=(0, 0, 0), root=(6, 0, 0), neck=(12, 0, 0), rShoulder=J((0, 0, 14)),
         lShoulder=BEHIND_L, **STAND)
roof.key(5.86, "in", offset=(0, 0, 0), root=(4, -12, 0), neck=(6, -8, 0), rShoulder=J((2, 0, 12)),
         lShoulder=BEHIND_L, **STAND)  # (a counter-turn before the pivot)
roof.key(6.08, "smooth", offset=(0, 0.04, 0.08), root=(2, 95, 0), neck=(0, 20, 0), rShoulder=J((10, 0, 14)),
         lShoulder=BEHIND_L, rHip=J((24, 0, 1)), lHip=J((-6, 0, -1)))  # pivoting, the right foot off the roof
roof.key(6.32, "out", offset=(0, 0, 0.22), root=(0, 182, 0), neck=(-3, -4, 0), rShoulder=HANG_R,
         lShoulder=BEHIND_L, **STAND)  # turned from the edge, facing us
roof.key(6.55, "sine", offset=(0, 0, 0.22), root=(1, 180, 0), neck=(-2, -6, 0), rShoulder=J((3, 0, 8)),
         lShoulder=BEHIND_L, **STAND)
roof.key(7.3, "sine", offset=(0.02, 0, 0.22), root=(2, 180, -1), neck=(-1, -5, 1), rShoulder=J((4, 0, 8)),
         lShoulder=J((-23, 0, -13), (0.0, 0.0, 0.17)), **STAND)
roof.key(8.0, "smooth", offset=(0, 0, 0.22), root=(1, 180, 0), neck=(-2, -6, 0), rShoulder=J((3, 0, 8)),
         lShoulder=BEHIND_L, **STAND)
roof.follow("neck", 2.2, 0.75).follow(("rShoulder", "lShoulder"), 2.8, 0.72)
roof.build()

# The Pin (winPin) ---------------------------------------------------------------------------------------------
# 2026-12-22, the owner: "Build the pin win" (Reze pulls the pin, Chainsaw Man; art/refs/cinema/WinPin.toml): cornered
# in a garden at night, the winner stands with their back to us; a fist comes up to the collar at the throat, hooks the
# ring on it, tears it out wide and holds it there; the light goes; one spark at the throat; the blast (7.8). Then they
# walk out of the fire and hold the pin up beside the face. The agents who had them cornered: winHunter, winHunterB.
PIN_LENGTH = 14.0
BLAST = 7.8
LOOSE_R, LOOSE_L = J((3, 0, 5)), J((2, 0, -6))
RISE_R = reach(1, (1.25, 0.35, -1.25), direction=(-0.45, 0.35, -0.8))  # on its way up, the elbow going out
AT_PIN = reach(1, (0.82, 0.86, -0.98), direction=(-0.86, 0.06, -0.42))  # the fist at the ring, the arm level across
HOOKED = reach(1, (0.7, 0.84, -0.86), direction=(-0.88, 0.04, -0.38))  # in under it
GATHER = reach(1, (0.62, 0.92, -0.84), direction=(-0.88, 0.06, -0.36))  # pushed in a hair before the pull
OUT_FAR = J((28, 0, 112), (0.12, 0.06, 0.0))  # torn out wide, past where it rests
OUT_R = J((24, 0, 98), (0.05, 0.03, 0.0))  # ... and held out there, the ring hanging off the fist
PIN_UP = reach(1, (1.2, 1.75, -1.0), direction=(-0.12, 0.88, -0.45))  # the pin held up beside the face
PIN_UP_IN = reach(1, (1.3, 1.45, -1.05), direction=(-0.1, 0.8, -0.55))


def out_of_fire(t, k):
    sway = 1 if k % 2 else -1
    return dict(root=(-3, 3 * sway, 1.0 * sway), neck=(-9 + k, -2 * sway, 0), rShoulder=J((-14 * sway, 0, 8)),
                lShoulder=J((16 * sway, 0, -8)))


pin = Motion("winPin", PIN_LENGTH, note="The Pin: cornered in the garden, the ring at the throat hooked and torn out, "
             "a spark, the blast; then out of the fire with the pin held up.", unwrap=True, floor=False)
pin.key(0.0, "sine", root=(-1, 0, 0), neck=(-4, 0, 0), rShoulder=LOOSE_R, lShoulder=LOOSE_L, **STAND)
pin.key(0.9, "sine", root=(0, 1, 0), neck=(-3, 12, 0), rShoulder=J((4, 0, 6)), lShoulder=LOOSE_L, **STAND)
pin.key(1.7, "sine", root=(0, -1, 0), neck=(-2, -13, 1), rShoulder=J((-2, 0, 6)), lShoulder=J((3, 0, -6)), **STAND)
pin.key(2.05, "in", root=(-1, -2, 0), neck=(-5, -4, 0), rShoulder=J((-7, 0, 9)), lShoulder=J((3, 0, -6)), **STAND)
pin.key(2.55, "smooth", root=(1, 3, 0), neck=(2, -4, -2), rShoulder=RISE_R, lShoulder=J((-1, 0, -7)), **STAND)
pin.key(3.0, "out", root=(2, 4, 0), neck=(7, -10, -5), rShoulder=AT_PIN, lShoulder=J((-3, 0, -8)), **STAND)
pin.key(3.25, "snap", root=(2, 4, 0), neck=(9, -12, -6), rShoulder=HOOKED, lShoulder=J((-3, 0, -8)), **STAND)
pin.key(4.05, "sine", root=(3, 3, 0), neck=(12, -14, -7), rShoulder=HOOKED, lShoulder=J((-4, 0, -9)), **STAND)
pin.key(4.3, "in", root=(1, 8, 0), neck=(7, -14, -6), rShoulder=GATHER, lShoulder=J((2, 0, -5)), **STAND)
pin.key(4.5, "snap", root=(-2, -13, -2), neck=(-3, 7, 2), rShoulder=OUT_FAR, lShoulder=J((-10, 0, -15)), **STAND)
pin.key(4.85, "sine", root=(-1, -9, -1), neck=(-6, 8, 2), rShoulder=OUT_R, lShoulder=J((-6, 0, -12)), **STAND)
pin.key(5.6, "sine", root=(-2, -8, -1), neck=(-10, 8, 5), rShoulder=J((26, 0, 97), (0.05, 0.03, 0.0)),
        lShoulder=J((-5, 0, -11)), **STAND)  # the head goes down and to one side
pin.key(6.7, "sine", root=(-1, -7, 0), neck=(-4, 6, 4), rShoulder=J((25, 0, 98), (0.05, 0.03, 0.0)),
        lShoulder=J((-7, 0, -13)), **STAND)
pin.key(7.5, "in", root=(4, -4, 0), neck=(14, 2, 0), rShoulder=J((16, 0, 88)), lShoulder=J((-10, 0, -22)), **STAND)
pin.key(BLAST, "snap", root=(9, 0, 0), neck=(22, 0, 0), rShoulder=J((-12, 0, 84)), lShoulder=J((-12, 0, -80)), **STAND)
pin.key(8.6, "sine", root=(6, 0, 0), neck=(12, 0, 0), rShoulder=J((-8, 0, 50)), lShoulder=J((-8, 0, -48)), **STAND)
pin.key(9.4, "smooth", offset=(0, 0, 2.6), root=(-3, 0, 0), neck=(-10, 0, 0), rShoulder=LOOSE_R, lShoulder=LOOSE_L,
        **STAND)  # (unseen in the fire: back to where the walk starts)
walk(pin, 9.6, 11.3, 2.6, -2.6, 5, out_of_fire)
REST_OUT = dict(offset=(0, 0, -2.6), lShoulder=J((-3, 0, -9)), **STAND)
pin.key(11.55, "in", root=(-2, -2, 0), neck=(-7, 2, 0), rShoulder=J((-9, 0, 9)), **REST_OUT)
pin.key(11.95, "out", root=(2, 7, 0), neck=(3, -7, 2), rShoulder=PIN_UP, **REST_OUT)  # up beside the face
pin.key(12.2, "sine", root=(1, 6, 0), neck=(5, -6, 4), rShoulder=PIN_UP_IN, **REST_OUT)
for t, d in ((12.8, 1.0), (13.4, 0.0), (PIN_LENGTH, 0.8)):  # held, only breathing
    pin.key(t, "sine", root=(1 + 0.6 * d, 6, 0), neck=(6 + d, -6, 4), rShoulder=PIN_UP_IN, **REST_OUT)
pin.follow("neck", 2.4, 0.8).follow(("rShoulder", "lShoulder"), 3.0, 0.8)
pin.build()

# The agents who had them cornered: in out of the trees with a torch in the right hand, held on them; then they see
# what has been pulled. A stands his ground too long; B has already turned to run. The blast takes both off their feet.
LIGHT_R = reach(1, (0.8, 0.95, -2.0), direction=(-0.2, 0.05, -1.0))
LIGHT_R_LOW = reach(1, (0.95, 0.55, -1.95), direction=(-0.15, -0.2, -1.0))
GUARD_L = reach(-1, (-0.2, 1.45, -1.15), direction=(0.75, 0.45, -0.5))
for name, late, runs in (("winHunter", 0.0, False), ("winHunterB", 0.22, True)):
    h = Motion(name, PIN_LENGTH, note="An agent with a torch closing in, then caught in the blast (The Pin).",
               unwrap=True, floor=False)

    def stalk(t, k, side=1 if runs else -1):
        return dict(root=(-7, 5 * side, 0), neck=(-2, -5 * side, 0), rShoulder=LIGHT_R,
                    lShoulder=J((12 * (1 if k % 2 else -1), 0, -10)))

    h.key(0.0, "smooth", offset=(0, 0, 4.4), rHip=J((0, 0, 1)), lHip=J((0, 0, -1)), **stalk(0, 0))
    walk(h, 0.05 + late, 2.1 + late, 4.4, 0.0, 4, stalk)
    h.key(3.6, "sine", root=(-6, 4, 0), neck=(-1, -4, 0), rShoulder=LIGHT_R, lShoulder=J((8, 0, -12)), **STAND)
    h.key(4.55 + late, "in", root=(-8, 4, 0), neck=(-5, -4, 0), rShoulder=LIGHT_R, lShoulder=J((10, 0, -10)), **STAND)
    h.key(4.8 + late, "snap", root=(4, -3, 0), neck=(4, 3, 0), rShoulder=LIGHT_R_LOW, lShoulder=J((26, 0, -28)),
          **STAND)  # the ring is out
    h.key(6.0 + late, "sine", offset=(0, 0, 0.5), root=(5, -4, 0), neck=(-3, 4, 0), rShoulder=LIGHT_R_LOW,
          lShoulder=J((34, 0, -24)), rHip=J((-14, 0, 2)), lHip=J((10, 0, -2)))  # a foot back
    if runs:
        h.key(6.7, "smooth", offset=(0.4, 0.05, 1.0), root=(-4, -70, 0), neck=(0, 42, 0), rShoulder=J((-24, 0, 14)),
              lShoulder=J((40, 0, -12)), rHip=J((26, 0, 1)), lHip=J((-20, 0, -1)))
        h.key(BLAST - 0.05, "smooth", offset=(0.6, 0.05, 3.4), root=(-12, -165, 0), neck=(4, 24, 0),
              rShoulder=J((44, 0, 8)), lShoulder=J((-34, 0, -8)), rHip=J((-28, 0, 1)), lHip=J((32, 0, -1)))
        air = dict(root=(-46, -170, 14), neck=(24, 0, 0))
        down = dict(root=(-84, -172, 4), neck=(8, 0, 10))
        far, yaw_legs = 10.5, 1
    else:
        h.key(7.2, "sine", offset=(0, 0, 0.7), root=(3, -5, 0), neck=(-2, 6, 0), rShoulder=LIGHT_R_LOW,
              lShoulder=J((60, 0, -10)), rHip=J((-15, 0, 2)), lHip=J((10, 0, -2)))
        h.key(BLAST - 0.05, "snap", offset=(0, 0, 0.9), root=(-6, 10, 0), neck=(-14, -6, 0), rShoulder=LIGHT_R_LOW,
              lShoulder=GUARD_L, rHip=J((-14, 0, 2)), lHip=J((14, 0, -2)))  # an arm over the face
        air = dict(root=(48, 6, -10), neck=(-24, 0, 0))
        down = dict(root=(86, 8, -4), neck=(-8, 0, -10))
        far, yaw_legs = 9.0, -1
    spread = dict(rShoulder=J((70, 0, 62)), lShoulder=J((64, 0, -70)))
    h.key(BLAST + 0.3, "out", offset=(0.2, 2.5, 0.45 * far), rHip=J((30, 0, 12)), lHip=J((14, 0, -14)), **spread, **air)
    h.key(BLAST + 0.95, "in", offset=(0.3, -2.35, far), rHip=J((6, 0, 9)), lHip=J((2, 0, -11)),
          rShoulder=J((96, 0, 58)), lShoulder=J((90, 0, -64)), **down)
    h.key(BLAST + 1.15, "out", offset=(0.3, -2.4, far + 0.9), rHip=J((3, 0, 8)), lHip=J((1, 0, -9)),
          rShoulder=J((88, 0, 66)), lShoulder=J((84, 0, -70)), **down)
    h.key(PIN_LENGTH, "sine", offset=(0.3, -2.4, far + 0.9), rHip=J((3, 0, 8)), lHip=J((1, 0, -9)),
          rShoulder=J((88, 0, 66)), lShoulder=J((84, 0, -70)), **down)
    h.build()

WINS = ("winFinalPage", "winNewWorld", "winCaseClosed", "winCheckmate", "winFinalPageBureau", "winNewWorldBureau",
        "winCaseClosedCoven", "winCheckmateCoven", "winFollowers", "winFollowersB", "winPin", "winHunter", "winHunterB")
