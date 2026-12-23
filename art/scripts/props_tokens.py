"""Small things a death scene turns on, held in a hand (set "Meeting", with the other furniture of rooms nobody walks in).

- CarKey: a car's key fob on its ring (the death "Blackwall gateway": cinema/shots/death_gate.py). It stands on its ring's end,
  0.86 up in all, its buttons to the front; the fist goes round the lower half.
- Camcorder: a small black video camera, its side screen open and lit green (the death "Walrider": cinema/shots/death_film.py).
  The lens to the front (-Y), 1.75 long; it sits on the fist."""

import math

import modelkit as mk
import propkit as pk
from common import srgb
from props import prop


@prop("CarKey", pivot="centre", material="SmoothPlastic", collide=False, texture=256, set="Meeting")
def car_key():
    shell = mk.noisy("Ck_Shell", srgb(20, 21, 24), srgb(34, 35, 40), scale=20, roughness=0.42)
    rubber = mk.noisy("Ck_Rubber", srgb(52, 54, 60), srgb(68, 70, 78), scale=26, roughness=0.8)
    white = mk.flat("Ck_Mark", srgb(226, 228, 230), 0.6)
    red = mk.flat("Ck_Red", srgb(196, 30, 34), 0.5)
    chrome = pk.chrome("Ck_Chrome")
    y = -0.085
    parts = [pk.rounded("Shell", (0.36, 0.15, 0.58), (0, 0, 0.52), shell, r=0.07),
             pk.rounded("Band", (0.375, 0.05, 0.595), (0, 0, 0.52), chrome, r=0.024),
             pk.rounded("Lock", (0.24, 0.05, 0.15), (0, y + 0.022, 0.68), rubber, r=0.022),
             pk.rounded("Open", (0.24, 0.05, 0.15), (0, y + 0.022, 0.5), rubber, r=0.022),
             pk.rounded("Alarm", (0.1, 0.05, 0.08), (0, y + 0.022, 0.355), red, r=0.02),
             # a padlock shut and one open, as they print them
             mk.box("P1", (0.07, 0.01, 0.05), (0, y - 0.004, 0.67), mat=white, bevel=0.004),
             mk.torus("P1b", 0.024, 0.007, (0, y - 0.004, 0.7), (90, 0, 0), white, 14, 6),
             mk.box("P2", (0.07, 0.01, 0.05), (0, y - 0.004, 0.49), mat=white, bevel=0.004),
             mk.torus("P2b", 0.024, 0.007, (0.03, y - 0.004, 0.52), (90, 0, 0), white, 14, 6),
             mk.torus("Ring", 0.13, 0.014, (0, 0, 0.13), (90, 0, 20), chrome, 30, 8),
             mk.torus("Lug", 0.04, 0.014, (0, 0, 0.235), (0, 0, 0), chrome, 16, 6)]
    return parts, []


@prop("Camcorder", pivot="centre", material="SmoothPlastic", collide=False, texture=256, set="Meeting")
def camcorder():
    shell = mk.noisy("Cc_Shell", srgb(24, 25, 28), srgb(40, 42, 46), scale=18, roughness=0.5)
    grey = mk.noisy("Cc_Grey", srgb(86, 90, 96), srgb(110, 114, 120), scale=18, roughness=0.45)
    rubber = mk.noisy("Cc_Rubber", srgb(14, 14, 16), srgb(24, 24, 27), scale=30, roughness=0.85)
    strap = mk.noisy("Cc_Strap", srgb(30, 30, 34), srgb(48, 48, 54), scale=40, roughness=0.95)
    white = mk.flat("Cc_Mark", srgb(214, 216, 220), 0.6)
    glass = mk.flat("Cc_Lens", srgb(26, 34, 58), 0.08)
    chrome = pk.chrome("Cc_Chrome")
    ahead = (90, 0, 0)  # (a cylinder lying along the lens' line)
    parts = [pk.rounded("Body", (0.46, 0.98, 0.56), (0, 0.06, 0), shell, r=0.09),
             pk.rounded("Side", (0.05, 0.8, 0.36), (0.225, 0.06, 0), grey, r=0.02),
             pk.rounded("Top", (0.3, 0.7, 0.1), (0, 0.02, 0.29), grey, r=0.04),
             mk.cylinder("Barrel", 0.225, 0.3, (0, -0.55, 0.01), ahead, shell, 28, bevel=0.02),
             mk.cylinder("Focus", 0.24, 0.1, (0, -0.56, 0.01), ahead, rubber, 28, bevel=0.012),
             mk.cylinder("Hood", 0.262, 0.12, (0, -0.74, 0.01), ahead, rubber, 28, bevel=0.015),
             mk.torus("Rim", 0.19, 0.022, (0, -0.79, 0.01), ahead, chrome, 30, 8),
             mk.cylinder("Glass", 0.185, 0.03, (0, -0.795, 0.01), ahead, glass, 28),
             pk.rounded("Mic", (0.16, 0.2, 0.1), (0, -0.42, 0.33), rubber, r=0.035),
             pk.rounded("Battery", (0.32, 0.2, 0.42), (0.02, 0.62, -0.02), rubber, r=0.04),
             pk.rounded("Finder", (0.16, 0.22, 0.14), (-0.1, 0.62, 0.27), rubber, r=0.04),
             pk.rounded("Strap", (0.05, 0.66, 0.2), (0.29, 0.02, -0.03), strap, r=0.02),
             pk.rounded("StrapA", (0.08, 0.06, 0.16), (0.26, -0.33, -0.03), chrome, r=0.015),
             pk.rounded("StrapB", (0.08, 0.06, 0.16), (0.26, 0.37, -0.03), chrome, r=0.015),
             mk.cylinder("Hinge", 0.045, 0.44, (-0.25, -0.12, 0), (0, 0, 0), chrome, 14),
             pk.rounded("ScreenBack", (0.62, 0.05, 0.44), (-0.57, -0.12, 0), shell, r=0.02),
             mk.box("Name", (0.24, 0.006, 0.05), (-0.57, -0.148, 0.02), mat=white, bevel=0.002)]
    glows = [mk.box("Screen", (0.52, 0.01, 0.35), (-0.57, -0.09, 0), mat=pk.glow("Cc_Screen", (96, 214, 128), 1.4)),
             mk.sphere("Tally", 0.026, (0.15, -0.44, 0.215), mat=pk.glow("Cc_Tally", (255, 40, 36), 3), segments=10, rings=6)]
    return parts, glows


# --- The glove with six stones ("and I.. am..": cinema/shots/death_snap.py) ---------------------------------------------
# Round the lower half of an R6 right arm (1 x 1 x 2, its middle at the origin, the hand end down at z -1), with a hand of
# its own past it: the back of the hand to +Y (so it faces the front once the arm is up), the palm to -Y, the thumb on the
# character's right (-X). The five knuckle sockets run along the hand's top edge, the sixth stands on the back of the hand;
# the game sets the stones (death_snap.py STONES, the same places).
HAND_STONES = [(-0.39, 0.46, -1.12), (-0.2, 0.49, -1.16), (0.0, 0.5, -1.17), (0.2, 0.49, -1.16), (0.39, 0.46, -1.12),
               (0.0, 0.6, -0.78)]


def _chain(name, root, bends, lengths, width, mats, spread=0.0):
    """A finger: plates from `root`, each bent `bends` degrees from straight toward the palm, a joint ball between."""
    plate, joint = mats[:2]
    x, y, z = root
    out = []
    for k, (bend, length) in enumerate(zip(bends, lengths)):
        a = math.radians(bend)
        d = (math.sin(math.radians(spread)) * math.cos(a), -math.sin(a), -math.cos(a) * math.cos(math.radians(spread)))
        w = width * (1 - 0.08 * k)
        mid = (x + d[0] * length / 2, y + d[1] * length / 2, z + d[2] * length / 2)
        out.append(mk.sphere(f"{name}J{k}", w * 0.47, (x, y, z), mat=joint, segments=12, rings=8))
        out.append(pk.rounded(f"{name}P{k}", (w, w * 1.02, length * 0.9), mid, plate if k != 1 else mats[2], r=w * 0.2,
                              rot=(-bend, 0, 0)))
        x, y, z = x + d[0] * length, y + d[1] * length, z + d[2] * length
    return out


def _limb(name, points, width, mats):
    """A thumb: plates along given points (it lies across the palm, not in one plane)."""
    from mathutils import Vector
    out = []
    for k, (a, b) in enumerate(zip(points, points[1:])):
        a, b = Vector(a), Vector(b)
        d = b - a
        turn = d.to_track_quat("Z", "Y").to_euler()
        w = width * (1 - 0.07 * k)
        out.append(mk.sphere(f"{name}J{k}", w * 0.48, tuple(a), mat=mats[1], segments=12, rings=8))
        out.append(pk.rounded(f"{name}P{k}", (w, w, d.length * 0.92), tuple((a + b) / 2), mats[2] if k == 0 else mats[0],
                              r=w * 0.2, rot=tuple(math.degrees(v) for v in turn)))
    return out


def _gauntlet(p, fingers, colours):
    main, trim, joint, socket = colours
    mats = (main, joint, trim)
    parts = [pk.rounded("Cuff", (1.2, 1.2, 0.2), (0, 0, 0.02), trim, r=0.07),
             pk.rounded("Sleeve", (1.1, 1.1, 0.62), (0, 0, -0.34), main, r=0.12),
             pk.rounded("Lame1", (1.16, 1.16, 0.1), (0, 0, -0.24), trim, r=0.04),
             pk.rounded("Lame2", (1.14, 1.14, 0.06), (0, 0, -0.44), joint, r=0.025),
             pk.rounded("Wrist", (1.02, 1.0, 0.16), (0, 0, -0.68), joint, r=0.06),
             pk.rounded("Palm", (1.06, 1.06, 0.5), (0, 0.0, -0.9), joint, r=0.1),
             pk.rounded("Back", (1.0, 0.16, 0.46), (0, 0.5, -0.86), main, r=0.06),
             pk.rounded("Ridge", (1.04, 0.26, 0.17), (0, 0.38, -1.12), trim, r=0.07),
             pk.rounded("PadL", (0.42, 0.14, 0.4), (0.24, -0.5, -0.92), main, r=0.06),
             pk.rounded("PadR", (0.36, 0.14, 0.4), (-0.26, -0.5, -0.86), main, r=0.06)]
    for side in (-1, 1):  # (two rails from the cuff down to the hand)
        parts.append(pk.rounded("Rail", (0.12, 0.08, 0.62), (side * 0.36, 0.56, -0.34), trim, r=0.03))
        parts.append(pk.rounded("Fin", (0.07, 0.5, 0.5), (side * 0.57, 0.0, -0.32), trim, r=0.03))
    for k, (x, y, z) in enumerate(HAND_STONES):
        big = k == 5
        parts.append(mk.cylinder(f"Rim{k}", 0.2 if big else 0.105, 0.07, (x, y - 0.01, z), rot=(90, 0, 0), mat=trim,
                                 verts=24 if big else 16, bevel=0.012))
        parts.append(mk.cylinder(f"Well{k}", 0.155 if big else 0.077, 0.076, (x, y - 0.008, z), rot=(90, 0, 0), mat=socket,
                                 verts=24 if big else 16))
    # the four fingers from the thumb's side, then the thumb
    for k, (x, bends, long) in enumerate(((-0.39, fingers[0], 0.95), (-0.13, fingers[1], 1.02), (0.13, fingers[2], 0.97),
                                          (0.38, fingers[3], 0.82))):
        parts += _chain(f"F{k}", (x, 0.12, -1.2), bends, (0.42 * long, 0.32 * long, 0.27 * long), 0.235, mats,
                        spread=(-5, -1, 2, 6)[k])
    parts += _limb("Thumb", fingers[4], 0.25, mats)
    return parts


# (the middle finger's tip on the thumb's; the finger shut in the palm and the thumb past it; a hand with nothing left in it)
READY = ((20, 45, 62), (48, 100, 128), (62, 128, 168), (70, 138, 178), ((-0.56, -0.14, -0.86), (-0.56, -0.54, -1.02), (-0.24, -0.7, -1.2), (-0.12, -0.66, -1.34)))
DONE = ((8, 18, 28), (88, 178, 250), (84, 172, 246), (80, 166, 240), ((-0.56, -0.14, -0.86), (-0.58, -0.46, -1.06), (-0.42, -0.54, -1.34), (-0.3, -0.52, -1.52)))
LIMP = ((26, 52, 74), (34, 66, 92), (38, 74, 102), (42, 80, 108), ((-0.56, -0.14, -0.86), (-0.62, -0.36, -1.04), (-0.56, -0.5, -1.24), (-0.46, -0.58, -1.38)))


def _suit_red():
    return (pk.paint("Gn_Red", (142, 18, 24), rough=0.3, wear=10), pk.metal("Gn_Gold", (176, 126, 46), (232, 190, 98), rough=0.28, metallic=0.9, scale=22),
            pk.metal("Gn_Joint", (34, 32, 36), (74, 72, 78), rough=0.4, metallic=0.8), pk.metal("Gn_Well", (20, 16, 12), (44, 34, 22), rough=0.6, metallic=0.6))


def _war_gold():
    return (pk.metal("Gw_Gold", (150, 104, 36), (214, 164, 74), rough=0.34, metallic=0.9, scale=20), pk.metal("Gw_Pale", (190, 146, 70), (244, 208, 124), rough=0.26, metallic=0.9, scale=24),
            pk.metal("Gw_Joint", (58, 40, 18), (108, 78, 36), rough=0.45, metallic=0.85), pk.metal("Gw_Well", (12, 10, 8), (26, 20, 14), rough=0.8, metallic=0.3))


def _burnt():
    return (mk.noisy("Gb_Char", srgb(20, 17, 16), srgb(58, 34, 28), scale=9, roughness=0.85), mk.noisy("Gb_Trim", srgb(38, 30, 22), srgb(92, 66, 38), scale=9, roughness=0.6, metallic=0.5),
            mk.noisy("Gb_Joint", srgb(12, 11, 11), srgb(28, 25, 24), scale=14, roughness=0.9), mk.noisy("Gb_Well", srgb(8, 8, 8), srgb(20, 18, 18), scale=14, roughness=0.9))


@prop("SnapGlove", pivot="centre", material="SmoothPlastic", collide=False, texture=512, set="Meeting")
def snap_glove():
    return _gauntlet("Sg", READY, _suit_red()), []


@prop("SnapGloveDone", pivot="centre", material="SmoothPlastic", collide=False, texture=512, set="Meeting")
def snap_glove_done():
    return _gauntlet("Sd", DONE, _suit_red()), []


@prop("SnapGloveBurnt", pivot="centre", material="SmoothPlastic", collide=False, texture=512, set="Meeting")
def snap_glove_burnt():
    return _gauntlet("Sb", LIMP, _burnt()), []


@prop("WarGlove", pivot="centre", material="SmoothPlastic", collide=False, texture=512, set="Meeting")
def war_glove():
    return _gauntlet("Wg", READY, _war_gold()), []


@prop("WarGloveDone", pivot="centre", material="SmoothPlastic", collide=False, texture=512, set="Meeting")
def war_glove_done():
    return _gauntlet("Wd", DONE, _war_gold()), []
