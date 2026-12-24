"""Tokyo's machines remade in the owner's quality pass (2026-12-24): the laundromat's washer and dryers, the ramen bar's
meal ticket machine, the crane game, the candy cabinet, the karaoke console and its speaker, the ATM and the water server.
They were one box each with discs stuck on. Each keeps its old box and the colours its lights go by (Life/Glows).

They face -Y and stand on z = 0."""

import math
import random

import modelkit as mk
import propkit as pk
from buildkit import Build, ink, ring_mesh, round_rect, steel
from common import srgb
from props import BUILDERS, prop


def _spin(b, name, prof, at, mat, segments=28):
    """A lathe lying down, its axis to the front: (radius, distance out)."""
    b.add(mk.lathe(name, prof, at, mat=mat, segments=segments, caps=False))
    b.parts[-1].rotation_euler = (math.radians(90), 0, 0)


def _screw(b, x, y, z, mat, r=0.035):
    b.add(mk.cylinder("Screw", r, 0.02, (x, y, z), rot=(90, 0, 0), mat=mat, verts=8))


def _porthole(b, z, y, out, chrome, dark, drum, rubber, seed, clothes):
    """A front loader's door at height z: chrome ring, rubber, the drum with its holes and a load of clothes in it, hinge
    on the left, latch on the right."""
    rng = random.Random(seed)
    _spin(b, "DoorRing", [(1.16, 0.0), (1.17, out * 0.45), (1.12, out * 0.8), (1.02, out), (0.92, out * 0.98), (0.85, out * 0.8)], (0, y, z), chrome, 36)
    _spin(b, "DoorRubber", [(0.86, out * 0.82), (0.82, out * 0.86), (0.77, out * 0.62)], (0, y, z), rubber, 30)
    _spin(b, "Drum", [(0.78, out * 0.62), (0.74, out * 0.2), (0.0, out * 0.12)], (0, y, z), drum, 30)
    for ring, n in ((0.24, 6), (0.44, 11), (0.62, 15)):
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            if math.sin(a) * ring > -0.2:
                b.add(mk.cylinder("DrumHole", 0.028, 0.012, (math.cos(a) * ring, y - out * 0.22, z + math.sin(a) * ring), rot=(90, 0, 0), mat=dark, verts=6))
    for k in range(8):
        a = math.radians(200 + k * 20)
        r = 0.5 if k % 2 else 0.36
        b.add(mk.soften(mk.sphere("Load", rng.uniform(0.17, 0.24), (math.cos(a) * r, y - out * 0.42, z + math.sin(a) * r), scale=(1.3, 0.55, 0.8), mat=clothes[k % len(clothes)], segments=9, rings=6)))
    for a0 in (118, 140):  # (light on the glass)
        pts = [(math.cos(math.radians(a0 + k * 4)) * 0.66, y - out * 0.72, z + math.sin(math.radians(a0 + k * 4)) * 0.66) for k in range(5)]
        b.add(pk.sweep("Shine", pts, 0.02, chrome, sides=4))
    b.box("Hinge", (-1.34, y - out * 0.5, z - 0.3), (-1.1, y, z + 0.3), chrome, bevel=0.03)
    b.add(mk.cylinder("HingePin", 0.05, 0.7, (-1.24, y - out * 0.52, z), mat=chrome, verts=10))
    b.add(pk.rounded("Latch", (0.24, out * 0.9, 0.62), (1.2, y - out * 0.5, z), chrome, r=0.06), mk.box("LatchGrip", (0.1, 0.03, 0.4), (1.2, y - out * 0.96, z), mat=rubber, bevel=0.012))


def _laundry_mats(p):
    return dict(body=pk.paint(p + "_Body_Paint", (226, 228, 230), rough=0.3, wear=6), side=pk.paint(p + "_Side_Paint", (150, 156, 164), rough=0.4, wear=8), chrome=steel(p + "_Chrome", 176, 0.18, 0.9),
                dark=ink(p + "Dark_Plastic", (12, 12, 15), 0.6), panel=pk.plastic(p + "Panel_Plastic", (34, 38, 46), rough=0.35), drum=steel(p + "_Drum", 104, 0.3), rubber=pk.plastic(p + "Rubber_Plastic", (30, 30, 33), rough=0.7),
                white=ink(p + "White_Paint", (238, 238, 232), 0.5), blue=ink(p + "Blue_Paint", (36, 106, 190), 0.4), red=ink(p + "Red_Paint", (200, 40, 44), 0.4),
                clothes=[mk.flat(f"{p}Load{k}_Cloth", srgb(*c), 0.95) for k, c in enumerate(((206, 208, 214), (62, 84, 128), (180, 66, 62), (222, 196, 120)))])


def _coin_unit(b, x, y, z, m):
    """The steel coin box: slot, reject button, return cup, keyhole."""
    b.add(pk.rounded("CoinBox", (0.86, 0.1, 0.66), (x, y - 0.04, z), m["chrome"], r=0.03))
    f = y - 0.095
    b.box("CoinSlot", (x - 0.26, f - 0.006, z + 0.02), (x - 0.21, f, z + 0.24), m["dark"])
    b.add(mk.cylinder("Reject", 0.05, 0.03, (x + 0.02, f - 0.01, z + 0.14), rot=(90, 0, 0), mat=m["red"], verts=10), mk.cylinder("Lock", 0.055, 0.03, (x + 0.27, f - 0.01, z + 0.14), rot=(90, 0, 0), mat=m["panel"], verts=10))
    b.box("ReturnCup", (x - 0.28, f - 0.008, z - 0.25), (x - 0.02, f, z - 0.08), m["dark"])
    for sx in (-1, 1):
        for sz in (-1, 1):
            _screw(b, x + sx * 0.38, f, z + sz * 0.28, m["dark"], 0.022)


@prop("Washer", pivot="bottom", material="Metal", collide=True, texture=1024, set="Shops")
def washer():
    """A coin laundry's front loader: an enamel cabinet on a plinth, the round chrome door with a load in its drum, the
    fascia with its programme buttons, dial, lit time and coin box, a soap drawer, the service flap below."""
    b, m = Build(), _laundry_mats("WA")
    f = -1.5
    b.box("Plinth", (-1.52, f + 0.12, 0.0), (1.52, 1.5, 0.2), m["panel"])
    b.add(pk.rounded("Cabinet", (3.2, 3.05, 4.06), (0, 0.025, 2.2), m["body"], r=0.09))
    b.add(pk.rounded("Lid", (3.2, 3.1, 0.14), (0, 0.0, 4.28), m["side"], r=0.04))
    _porthole(b, 1.98, f, 0.33, m["chrome"], m["dark"], m["drum"], m["rubber"], 3, m["clothes"])
    b.add(mk.torus("DoorPress", 1.26, 0.03, (0, f - 0.005, 1.98), rot=(90, 0, 0), mat=m["body"], major_segments=36, minor_segments=5))
    # the fascia
    b.add(pk.rounded("Fascia", (3.04, 0.1, 0.86), (0, f - 0.02, 3.7), m["panel"], r=0.04))
    y = f - 0.075
    b.box("FasciaLine", (-1.44, y - 0.004, 3.32), (1.44, y, 3.35), m["blue"])
    _coin_unit(b, 1.0, f - 0.05, 3.72, m)
    b.box("Drawer", (-1.46, y - 0.03, 3.5), (-0.84, y, 4.02), m["body"], bevel=0.02)
    b.box("DrawerGrip", (-1.34, y - 0.036, 3.56), (-0.96, y - 0.03, 3.64), m["dark"])
    for k in range(3):
        b.box("DrawerMark", (-1.32 + k * 0.14, y - 0.034, 3.84), (-1.24 + k * 0.14, y - 0.03, 3.92), m["blue"])
    b.add(mk.cylinder("DialPlate", 0.24, 0.02, (-0.52, y - 0.005, 3.76), rot=(90, 0, 0), mat=m["dark"], verts=22), mk.cylinder("Dial", 0.17, 0.1, (-0.52, y - 0.05, 3.76), rot=(90, 0, 0), mat=m["chrome"], verts=20, bevel=0.02), mk.box("DialMark", (0.03, 0.012, 0.12), (-0.52, y - 0.105, 3.83), mat=m["red"]))
    for k in range(9):
        a = math.radians(-120 + k * 30)
        b.add(mk.box("Tick", (0.016, 0.008, 0.05), (-0.52 + 0.28 * math.sin(a), y - 0.004, 3.76 + 0.28 * math.cos(a)), rot=(0, math.degrees(a), 0), mat=m["white"]))
    b.box("TimeFrame", (-0.16, y - 0.012, 3.78), (0.42, y, 4.04), m["dark"])
    for k in range(3):
        b.add(mk.box("Button", (0.15, 0.04, 0.12), (-0.07 + k * 0.2, y - 0.02, 3.56), mat=(m["white"], m["blue"], m["red"])[k], bevel=0.015))
    b.lit(*[mk.box("Led", (w, 0.02, h), (x, y - 0.018, z), mat=pk.glow("WA_Led", (255, 90, 70), 3)) for x, z, w, h in
            ((0.0, 3.96, 0.09, 0.02), (0.0, 3.91, 0.09, 0.02), (0.0, 3.86, 0.09, 0.02), (0.05, 3.935, 0.02, 0.05), (-0.05, 3.885, 0.02, 0.05), (0.18, 3.96, 0.09, 0.02), (0.18, 3.86, 0.09, 0.02), (0.13, 3.91, 0.02, 0.1), (0.23, 3.91, 0.02, 0.1), (0.33, 3.86, 0.02, 0.02))])
    b.words("Price", "400円", 0.2, (1.22, f - 0.006, 3.12), m["blue"])
    b.box("Rules", (-1.44, f - 0.006, 2.92), (-1.14, f, 3.2), m["white"])
    for k in range(3):
        b.box("RulesLine", (-1.4, f - 0.01, 2.98 + k * 0.07), (-1.18, f - 0.006, 3.0 + k * 0.07), m["dark"])
    # the service flap
    b.box("Flap", (-1.36, f - 0.02, 0.3), (1.36, f, 0.68), m["body"], bevel=0.012)
    for k in range(9):
        b.box("FlapSlot", (-1.2 + k * 0.16, f - 0.026, 0.38), (-1.13 + k * 0.16, f - 0.02, 0.6), m["dark"])
    b.add(mk.cylinder("FlapLock", 0.06, 0.03, (1.12, f - 0.03, 0.49), rot=(90, 0, 0), mat=m["chrome"], verts=10))
    for s in (-1, 1):
        b.box("SidePress", (s * 1.6, -1.1, 0.5), (s * 1.606, 1.2, 3.9), m["side"])
        b.add(mk.cylinder("Foot", 0.12, 0.1, (s * 1.3, -1.2, 0.05), mat=m["dark"], verts=10))
    return b.done()


@prop("DryerStack", pivot="bottom", material="Metal", collide=True, texture=1024, set="Shops")
def dryer_stack():
    """Two coin dryers stacked: each with its big round door and tumbling load, a fascia with heat buttons, lit lamp and coin
    box, a lint drawer under it, the maker's plate and the numbers of the machines."""
    b, m = Build(), _laundry_mats("DR")
    f = -1.5
    b.box("Plinth", (-1.52, f + 0.12, 0.0), (1.52, 1.5, 0.2), m["panel"])
    b.add(pk.rounded("Cabinet", (3.2, 3.05, 8.4), (0, 0.025, 4.4), m["side"], r=0.09))
    for i, z in enumerate((2.02, 6.12)):
        b.add(pk.rounded("Front", (3.06, 0.12, 4.0), (0, f + 0.02, z + 0.28), m["body"], r=0.05))
        y = f - 0.04
        _porthole(b, z, y, 0.16, m["chrome"], m["dark"], m["drum"], m["rubber"], 11 + i, m["clothes"][1 + i:] + m["clothes"][:1 + i])
        b.add(pk.rounded("Fascia", (2.94, 0.08, 0.76), (0, y - 0.01, z + 1.76), m["panel"], r=0.035))
        _coin_unit(b, 0.94, y - 0.02, z + 1.77, m)
        for k in range(3):
            b.add(mk.cylinder("Heat", 0.1, 0.05, (-0.5 + k * 0.32, y - 0.065, z + 1.7), rot=(90, 0, 0), mat=(m["blue"], m["white"], m["red"])[k], verts=14, bevel=0.012), mk.torus("HeatRing", 0.125, 0.014, (-0.5 + k * 0.32, y - 0.055, z + 1.7), rot=(90, 0, 0), mat=m["chrome"], major_segments=16, minor_segments=4))
            b.box("HeatMark", (-0.58 + k * 0.32, y - 0.056, z + 1.93), (-0.42 + k * 0.32, y - 0.05, z + 1.96), m["white"])
        b.box("LampFrame", (-1.36, y - 0.06, z + 1.58), (-0.76, y - 0.05, z + 1.96), m["dark"])
        b.lit(mk.box("Led", (0.5, 0.02, 0.26), (-1.06, y - 0.07, z + 1.77), mat=pk.glow("DR_Led", (80, 255, 150), 3)))
        b.words("LampWord", "OK", 0.2, (-1.06, y - 0.083, z + 1.77), m["dark"])
        b.words("Number", str(7 + i), 0.44, (-1.28, y - 0.024, z + 1.08), m["blue"])
        b.words("Price", "100円 10分", 0.17, (0.98, y - 0.024, z + 1.16), m["red"])
        b.box("Lint", (-1.3, y - 0.035, z - 1.58), (1.3, y - 0.02, z - 1.28), m["side"], bevel=0.012)
        b.box("LintGrip", (-0.4, y - 0.042, z - 1.47), (0.4, y - 0.035, z - 1.39), m["dark"])
    b.box("Split", (-1.6, f - 0.02, 4.28), (1.6, f + 0.02, 4.36), m["dark"])
    for s in (-1, 1):
        for k in range(8):
            b.box("SideVent", (s * 1.6, 0.4, 7.2 + k * 0.12), (s * 1.608, 1.2, 7.26 + k * 0.12), m["dark"])
    b.box("Flue", (-1.5, 0.3, 8.56), (1.5, 1.4, 8.6), m["dark"])
    return b.done()


@prop("MealTicketMachine", pivot="bottom", material="Metal", collide=True, texture=1024, set="Shops")
def meal_ticket_machine():
    """A ramen bar's meal ticket machine: a red header, four rows of lit dishes each with its bowl and price strip under a
    clear cover's frame, the note and coin unit in steel, change lever, ticket tray with a ticket in it, side stripes, lock."""
    b = Build()
    body, red = pk.paint("MT_Body_Paint", (222, 222, 216), rough=0.3, wear=8), pk.paint("MT_Red_Paint", (186, 32, 34), rough=0.3, wear=8)
    dark, chrome = ink("MTDark_Plastic", (16, 16, 19), 0.5), steel("MT_Steel", 160, 0.24)
    white, print_ = ink("MTWhite_Paper", (242, 238, 226), 0.7), ink("MTPrint_Paint", (40, 24, 20), 0.6)
    bowl, broth, noodle, green = ink("MTBowl_Paint", (168, 30, 30), 0.4), ink("MTBroth_Paint", (150, 84, 36), 0.4), ink("MTNoodle_Paint", (236, 206, 128), 0.5), ink("MTGreen_Paint", (74, 130, 60), 0.6)
    f = -0.78
    b.box("Plinth", (-1.4, f + 0.12, 0.0), (1.4, 0.82, 0.18), dark)
    b.add(pk.rounded("Body", (3.0, 1.63, 5.62), (0, 0.035, 2.99), body, r=0.09))
    b.add(pk.rounded("Header", (3.0, 0.14, 0.7), (0, f - 0.02, 5.4), red, r=0.04))
    b.words("Title", "食券", 0.46, (-0.62, f - 0.095, 5.4), white)
    b.words("TitleSub", "RAMEN", 0.3, (0.66, f - 0.095, 5.4), white)
    # the dishes behind their cover
    b.add(mk.box("Board", (2.74, 0.04, 2.58), (0, f - 0.02, 3.68), mat=dark), pk.frame("Cover", 2.82, 2.66, 0.09, 0.09, (0, f - 0.05, 3.68), chrome))
    colours = [(255, 200, 120), (255, 160, 100), (255, 236, 180)]
    for r in range(4):
        for c in range(4):
            x, z = -0.96 + c * 0.64, 4.6 - r * 0.62
            b.lit(mk.box("Button", (0.56, 0.03, 0.52), (x, f - 0.055, z), mat=pk.glow(f"MT_Btn{(r + c) % 3}", colours[(r + c) % 3], 2.5)))
            y = f - 0.076
            half = [(0.2 * math.cos(math.pi * k / 8), -0.16 * math.sin(math.pi * k / 8)) for k in range(9)]
            b.shape("Bowl", half, 0.012, (x, y, z + 0.06), bowl)
            b.box("Foot", (x - 0.07, y - 0.006, z - 0.12), (x + 0.07, y + 0.006, z - 0.09), bowl)
            b.box("Broth", (x - 0.19, y - 0.006, z + 0.06), (x + 0.19, y + 0.006, z + 0.1), (broth, noodle, broth, green)[(r + c) % 4])
            if (r * 3 + c) % 3 != 2:
                b.add(mk.cylinder("Egg", 0.05, 0.012, (x - 0.07, y, z + 0.12), rot=(90, 0, 0), mat=white, verts=10), mk.cylinder("Yolk", 0.026, 0.016, (x - 0.07, y, z + 0.12), rot=(90, 0, 0), mat=noodle, verts=8))
                b.box("Nori", (x + 0.03, y - 0.006, z + 0.08), (x + 0.12, y + 0.006, z + 0.2), print_)
            b.box("Name", (x - 0.24, y - 0.006, z - 0.24), (x + 0.24, y + 0.006, z - 0.15), white)
            b.box("NameInk", (x - 0.2, y - 0.009, z - 0.21), (x - 0.2 + (0.2, 0.27, 0.16, 0.24)[(r * 2 + c) % 4], y - 0.006, z - 0.18), print_)
            b.box("PriceInk", (x + 0.1, y - 0.009, z - 0.215), (x + 0.21, y - 0.006, z - 0.175), red)
    # the money unit
    b.add(pk.rounded("Unit", (2.5, 0.12, 0.94), (0, f - 0.04, 1.8), chrome, r=0.03))
    y = f - 0.1
    b.add(mk.box("NoteFrame", (0.96, 0.05, 0.36), (-0.62, y - 0.02, 1.96), mat=dark, bevel=0.02), mk.box("NoteSlot", (0.72, 0.012, 0.05), (-0.62, y - 0.05, 1.96), mat=chrome), mk.box("NoteArrow", (0.12, 0.008, 0.05), (-0.62, y - 0.048, 2.06), mat=green))
    b.box("CoinPlate", (0.34, y - 0.02, 1.74), (0.62, y, 2.18), dark)
    b.box("CoinSlot", (0.46, y - 0.03, 1.86), (0.5, y - 0.02, 2.1), chrome)
    b.add(mk.cylinder("Lever", 0.1, 0.06, (0.92, y - 0.03, 2.04), rot=(90, 0, 0), mat=dark, verts=14), mk.box("LeverArm", (0.07, 0.05, 0.26), (0.92, y - 0.07, 1.96), mat=red, bevel=0.015))
    b.box("Change", (-1.06, y - 0.012, 1.42), (-0.2, y, 1.64), dark)
    b.words("NoteWord", "千円", 0.09, (-0.96, y - 0.004, 2.2), print_)
    # the ticket tray
    b.add(pk.rounded("Tray", (1.5, 0.2, 0.56), (0, f - 0.05, 0.92), chrome, r=0.05), mk.box("TrayWell", (1.24, 0.03, 0.36), (0, f - 0.145, 0.94), mat=dark), mk.box("Ticket", (0.36, 0.012, 0.22), (0.22, f - 0.166, 0.88), rot=(0, 8, 0), mat=white), mk.box("TicketInk", (0.24, 0.006, 0.04), (0.22, f - 0.175, 0.9), rot=(0, 8, 0), mat=print_))
    b.words("TrayWord", "TICKET", 0.11, (0, f - 0.006, 1.265), red)
    for s in (-1, 1):
        b.box("Stripe", (s * 1.5, -0.6, 0.4), (s * 1.506, 0.7, 0.62), red)
        b.box("StripeThin", (s * 1.5, -0.6, 0.7), (s * 1.506, 0.7, 0.76), red)
        for z in (1.0, 4.9):
            b.add(mk.cylinder("Hinge" if s < 0 else "Lock", 0.07, 0.05 if s > 0 else 0.3, (s * 1.44, f - 0.02, z), rot=(90, 0, 0) if s > 0 else (0, 0, 0), mat=chrome, verts=12))
    return b.done()


def _star(r):
    return [((r if k % 2 == 0 else r * 0.45) * math.sin(math.pi * k / 5), (r if k % 2 == 0 else r * 0.45) * math.cos(math.pi * k / 5)) for k in range(10)][::-1]


def _plush(b, x, y, z, size, turn, fur, light, dark, ears):
    """A soft toy sitting: body, head, muzzle, arms, feet, ears (round, long or pointed), eyes."""
    a = math.radians(turn)

    def at(dx, dy, dz):
        return x + size * (dx * math.cos(a) - dy * math.sin(a)), y + size * (dx * math.sin(a) + dy * math.cos(a)), z + size * dz

    def ball(name, r, p, scale, mat, seg=9, rings=6):
        o = mk.sphere(name, r * size, at(*p), scale=scale, mat=mat, segments=seg, rings=rings)
        o.rotation_euler = (0, 0, a)
        b.add(mk.soften(o))

    ball("Toy", 0.42, (0, 0, 0.38), (1, 0.9, 1), fur)
    ball("Tummy", 0.3, (0, -0.215, 0.36), (1, 0.75, 1.05), light, 9, 6)
    ball("ToyHead", 0.4, (0, -0.06, 0.98), (1.08, 0.95, 0.95), fur, 10, 7)
    ball("Muzzle", 0.16, (0, -0.38, 0.9), (1.2, 0.8, 0.85), light, 7, 5)
    ball("Nose", 0.055, (0, -0.51, 0.95), (1.3, 0.8, 0.9), dark, 6, 4)
    for s in (-1, 1):
        ball("Eye", 0.05, (s * 0.17, -0.41, 1.06), (1, 0.7, 1.1), dark, 6, 4)
        ball("Foot", 0.17, (s * 0.28, -0.34, 0.14), (0.9, 1.2, 0.9), light, 7, 5)
        ball("Arm", 0.14, (s * 0.42, -0.14, 0.5), (0.8, 0.9, 1.5), fur, 7, 5)
        if ears == "long":
            ball("Ear", 0.14, (s * 0.16, 0.0, 1.55), (0.8, 0.5, 2.3), fur, 7, 6)
        elif ears == "point":
            b.add(mk.cylinder("Ear", 0.15 * size, 0.3 * size, at(s * 0.26, -0.04, 1.42), rot=(0, s * 14, turn), mat=fur, verts=8, radius2=0.02))
        else:
            ball("Ear", 0.15, (s * 0.31, -0.02, 1.32), (1, 0.6, 1), fur, 7, 5)


@prop("ClawMachine", pivot="bottom", material="SmoothPlastic", collide=True, texture=1024, set="Shops",
      lights=[dict(at=(0, 0, 5.8), kind="point", color=(255, 120, 200), range=8, brightness=0.8)])
def claw_machine():
    """A crane game: a pink base with its white wave, the prize flap, coin door and slanted control deck, chrome corner posts
    round a case of bears, rabbits and cats sat on the prize floor, the carriage on its rails with a jointed three prong claw
    holding one up, a round shouldered top with its lit sign."""
    b = Build()
    pink, white = pk.plastic("CM_Pink_Plastic", (226, 96, 160), rough=0.25), pk.plastic("CM_White_Plastic", (242, 240, 238), rough=0.25)
    deep, chrome = pk.plastic("CM_Deep_Plastic", (146, 40, 104), rough=0.3), steel("CM_Chrome", 184, 0.14, 0.9)
    dark, yellow = ink("CMDark_Plastic", (16, 14, 20), 0.5), ink("CMYellow_Plastic", (250, 210, 60), 0.35)
    red, blue = pk.plastic("CM_Red_Plastic", (224, 40, 44), rough=0.2), pk.plastic("CM_Blue_Plastic", (56, 140, 240), rough=0.2)
    f, k0 = -2.0, 2.75
    b.box("Plinth", (-1.8, f + 0.14, 0.0), (1.8, 1.95, 0.22), dark)
    b.add(pk.rounded("Base", (3.8, 4.0, 2.56), (0, 0, 1.5), pink, r=0.14))
    # a white wave round the base with a thin yellow one over it
    wave = [(-1.7 + 3.4 * k / 24, 0.62 + 0.13 * math.sin(k * 0.8)) for k in range(25)]
    b.shape("Wave", [(-1.7, -0.02), (1.7, -0.02)] + wave[::-1], 0.012, (0, f - 0.004, 0.34), white)
    b.add(pk.sweep("WaveLine", [(x, f - 0.01, z + 0.44) for x, z in wave], 0.025, yellow, sides=4))
    for s in (-1, 1):
        b.add(mk.extrude_shape("SideWave", [(-1.7, -0.02), (1.7, -0.02)] + wave[::-1], 0.012, (s * 1.904, 0, 0.34), rot=(90, 0, 90 * s), mat=white))
        b.add(pk.text("SideWord", "CATCH!", 0.62, (s * 1.912, 0, 1.9), white, rot=(90, 0, 90 * s), depth=0.004))
    # the prize flap, the coin door
    b.add(pk.rounded("FlapFrame", (1.36, 0.14, 1.02), (0.92, f - 0.04, 1.56), white, r=0.05), mk.box("FlapWell", (1.12, 0.03, 0.78), (0.92, f - 0.105, 1.56), mat=dark), mk.box("Flap", (1.06, 0.03, 0.62), (0.92, f - 0.13, 1.6), rot=(8, 0, 0), mat=deep, bevel=0.012))
    b.words("FlapWord", "PUSH", 0.2, (0.92, f - 0.155, 1.6), white)
    b.add(pk.rounded("CoinDoor", (0.94, 0.1, 0.92), (-0.98, f - 0.02, 1.62), chrome, r=0.03), mk.box("CoinSlot", (0.05, 0.02, 0.22), (-1.18, f - 0.078, 1.8), mat=dark), mk.box("CoinWord", (0.3, 0.012, 0.16), (-0.82, f - 0.076, 1.84), mat=yellow),
          mk.box("Return", (0.32, 0.02, 0.2), (-1.12, f - 0.078, 1.36), mat=dark), mk.cylinder("DoorLock", 0.06, 0.03, (-0.68, f - 0.08, 1.4), rot=(90, 0, 0), mat=dark, verts=10))
    # the deck: slanted, a joystick with its boot, two arrow buttons, the timer
    deck = [(f - 0.34, 2.5), (f - 0.34, 2.68), (f + 0.1, 2.92), (f + 0.1, 2.5)]
    b.add(mk.extrude_shape("Deck", deck, 3.7, (0, 0, 0), rot=(90, 0, 90), mat=white, bevel=0.03))
    slope = math.degrees(math.atan2(0.24, 0.44))

    def on(x, t, lift=0.0):
        return x, f - 0.34 + 0.44 * t - lift * 0.48, 2.68 + 0.24 * t + lift * 0.88

    b.add(mk.cylinder("Boot", 0.17, 0.06, on(-0.95, 0.5, 0.02), rot=(slope, 0, 0), mat=dark, verts=16, radius2=0.1), mk.tube("Stick", on(-0.95, 0.5), on(-0.95, 0.5, 0.36), 0.04, mat=chrome, verts=8), mk.sphere("Knob", 0.13, on(-0.95, 0.5, 0.42), mat=red, segments=14, rings=9))
    for x, mat in ((-0.2, red), (0.42, blue)):
        b.add(mk.cylinder("ButtonRing", 0.2, 0.05, on(x, 0.5, 0.01), rot=(slope, 0, 0), mat=chrome, verts=18), mk.cylinder("Button", 0.155, 0.09, on(x, 0.5, 0.05), rot=(slope, 0, 0), mat=mat, verts=16, bevel=0.02))
    b.add(mk.box("Card", (0.9, 0.3, 0.012), on(1.24, 0.5, 0.004), rot=(slope, 0, 0), mat=yellow))
    for k in range(3):
        b.add(mk.box("CardLine", (0.7 - 0.14 * k, 0.03, 0.012), on(1.2, 0.74 - 0.24 * k, 0.01), rot=(slope, 0, 0), mat=dark))
    # the case
    b.box("Floor", (-1.84, -1.94, 2.74), (1.84, 1.94, 2.84), white)
    b.box("Chute", (0.5, -1.88, 2.84), (0.56, -0.86, 3.3), chrome)
    b.box("Chute", (0.5, -0.9, 2.84), (1.8, -0.84, 3.3), chrome)
    b.box("ChuteHole", (0.56, -1.88, 2.84), (1.8, -0.9, 2.85), dark)
    for x in (-1.84, 1.84):
        for y in (-1.94, 1.94):
            b.add(pk.rounded("Post", (0.16, 0.16, 4.1), (x, y, 4.8), chrome, r=0.04))
    b.box("BackPanel", (-1.78, 1.92, 2.84), (1.78, 1.97, 6.7), deep)
    for k in range(7):  # (stars and spots printed on the back)
        b.add(mk.extrude_shape("Star", _star(0.2 + 0.06 * (k % 3)), 0.012, (-1.4 + k * 0.47, 1.912, 4.6 + 0.55 * math.sin(k * 2.1)), rot=(90, 24 * k, 0), mat=(yellow, white, pink)[k % 3]))
    b.box("SillF", (-1.8, -1.98, 2.74), (1.8, -1.88, 2.9), chrome)
    furs = [pk.plastic(f"CMToy{k}_Cloth", c, rough=0.9) for k, c in enumerate(((196, 140, 88), (244, 190, 208), (150, 176, 226), (238, 226, 200)))]
    light, eye = ink("CMToyLight_Cloth", (246, 236, 220), 0.9), ink("CMToyEye_Plastic", (20, 16, 18), 0.2)
    rng = random.Random(4)
    for k, (x, y) in enumerate(((-1.25, -1.2), (-0.35, -1.25), (-1.3, -0.1), (-0.3, -0.15), (0.75, 0.0), (1.4, 0.3), (-1.15, 1.05), (-0.1, 1.1), (1.05, 1.2))):
        _plush(b, x, y, 2.82, rng.uniform(0.78, 0.92), rng.uniform(-35, 35), furs[k % 4], light, eye, ("round", "long", "point")[k % 3])
    # the gantry and its claw, a bear in it
    cx, cy = 0.3, -0.45
    for y in (-1.86, 1.86):
        b.box("Rail", (-1.8, y - 0.05, 6.5), (1.8, y + 0.05, 6.62), chrome)
    b.box("Bridge", (cx - 0.28, -1.84, 6.42), (cx - 0.18, 1.84, 6.52), chrome)
    b.box("Bridge", (cx + 0.18, -1.84, 6.42), (cx + 0.28, 1.84, 6.52), chrome)
    b.add(pk.rounded("Carriage", (0.72, 0.6, 0.26), (cx, cy, 6.34), white, r=0.05), pk.coil("Cable", (cx, cy, 6.22), (cx, cy, 5.62), 7, 0.07, 0.016, dark))
    b.add(mk.lathe("ClawHub", [(0.0, 5.18), (0.13, 5.18), (0.2, 5.26), (0.2, 5.46), (0.1, 5.58), (0.08, 5.66), (0.0, 5.66)], (cx, cy, 0), mat=chrome, segments=16), mk.torus("HubBand", 0.2, 0.025, (cx, cy, 5.38), mat=pink, major_segments=16, minor_segments=5))
    for k in range(3):
        a = math.tau * k / 3 + 0.4
        pts = [(cx + math.cos(a) * r, cy + math.sin(a) * r, z) for r, z in ((0.14, 5.24), (0.42, 5.1), (0.52, 4.8), (0.46, 4.48), (0.26, 4.28))]
        b.add(pk.sweep("Prong", pts, [0.04, 0.045, 0.04, 0.035, 0.03], chrome, sides=6), mk.sphere("Joint", 0.065, pts[1], mat=dark, segments=8, rings=5))
    _plush(b, cx, cy, 4.12, 0.74, 12, furs[0], light, eye, "round")
    # the top
    b.add(pk.rounded("Top", (3.9, 4.1, 0.94), (0, 0, 7.18), pink, r=0.2), pk.rounded("SignFrame", (3.56, 0.16, 0.72), (0, -2.02, 7.2), white, r=0.06))
    b.lit(mk.extrude_shape("Marquee", round_rect(3.34, 0.54, 0.16), 0.03, (0, -2.115, 7.2), rot=(90, 0, 0), mat=pk.glow("CM_Marquee", (255, 150, 210), 3)), mk.box("CaseLight", (3.3, 3.5, 0.05), (0, 0, 6.69), mat=pk.glow("CM_Case", (255, 230, 245), 2)))
    b.words("Sign", "UFO CATCH", 0.42, (0, -2.135, 7.19), deep)
    for x in (-1.5, 1.5):
        b.add(mk.extrude_shape("SignStar", _star(0.17), 0.012, (x, -2.136, 7.2), rot=(90, 0, 0), mat=red))
    return b.done()


ALIEN = ("..#.....#..", "...#...#...", "..#######..", ".##.###.##.", "###########", "#.#######.#", "#.#.....#.#", "...##.##...")
SHIP = ("....#....", "...###...", "...###...", ".#######.", "#########")


@prop("ArcadeCabinet", pivot="bottom", material="SmoothPlastic", collide=True, texture=1024, set="Shops")
def arcade_cabinet():
    """A game centre's candy cabinet: its white shell drawn from one curved side, edged in black trim, a wedge of stripes on
    each flank, the big screen sunk in its bezel with a game of invaders running, a lit marquee, speakers in the hood, two
    players' sticks and buttons, the coin door with its lit slots, vents and castors."""
    b = Build()
    shell, dark = pk.plastic("AC_Shell_Plastic", (232, 232, 236), rough=0.25), ink("ACDark_Plastic", (14, 14, 18), 0.4)
    trim, chrome = pk.plastic("AC_Trim_Plastic", (28, 28, 34), rough=0.5), steel("AC_Chrome", 176, 0.18, 0.9)
    pink, blue, yellow = ink("ACPink_Plastic", (230, 70, 140), 0.3), ink("ACBlue_Plastic", (40, 90, 210), 0.3), ink("ACYellow_Plastic", (250, 200, 50), 0.3)
    red, white = pk.plastic("AC_Red_Plastic", (224, 40, 40), rough=0.2), ink("ACWhite_Plastic", (244, 244, 244), 0.3)
    green = ink("ACGreen_Plastic", (60, 210, 110), 0.3)
    profile = [(1.4, 0.12), (1.4, 5.7), (1.28, 5.98), (1.0, 6.16), (0.15, 6.2), (-0.28, 6.1), (-0.5, 5.9), (-0.52, 5.66), (-0.2, 5.56), (-0.78, 3.6), (-1.25, 3.5), (-1.72, 3.32), (-1.85, 3.2), (-1.83, 3.02), (-1.6, 2.9), (-1.05, 2.66), (-1.05, 0.12)]
    b.add(mk.extrude_shape("Shell", profile, 2.8, rot=(90, 0, 90), mat=shell, bevel=0.03))
    for s in (-1, 1):
        cheek = mk.extrude_shape("Cheek", [(-0.98, 0.0), (-0.98, 2.66), (-1.62, 2.9), (-1.9, 3.04), (-1.9, 3.24), (-1.3, 3.58), (-0.86, 3.68), (-0.34, 5.5), (-0.62, 5.62), (-0.62, 5.94), (-0.3, 6.16), (0.15, 6.2), (1.02, 6.2), (1.34, 6.02), (1.4, 5.7), (1.4, 0.0)][::-1], 0.14, (s * 1.45, 0, 0), rot=(90, 0, 90), mat=shell, bevel=0.03)
        b.add(cheek)
        edge = [(-0.98, 0.06), (-0.98, 2.66), (-1.62, 2.9), (-1.9, 3.06), (-1.9, 3.24), (-1.3, 3.58), (-0.86, 3.68), (-0.34, 5.5), (-0.62, 5.62), (-0.62, 5.94), (-0.3, 6.16), (0.15, 6.2)]
        b.add(pk.sweep("Trim", [(s * 1.45, y, z) for y, z in edge], 0.055, trim, sides=6))
        # the flank's art: three slanted bands and a disc
        x = s * 1.526
        for k, mat in enumerate((pink, blue, yellow)):
            o = 0.34 * k
            b.add(mk.extrude_shape("Band", [(-0.86, 0.5 + o), (1.3, 2.9 + o), (1.3, 3.16 + o), (-0.86, 0.76 + o)][::-1], 0.012, (x, 0, 0), rot=(90, 0, 90), mat=mat))
        b.add(mk.cylinder("Disc", 0.62, 0.014, (x, 0.35, 4.6), rot=(0, 90, 0), mat=pink, verts=28), mk.cylinder("DiscIn", 0.5, 0.018, (x, 0.35, 4.6), rot=(0, 90, 0), mat=white, verts=28))
        for j, row in enumerate(ALIEN):
            for i, c in enumerate(row):
                if c == "#":
                    b.box("SidePixel", (x + s * 0.002, 0.35 + (i - 5.5) * 0.07, 4.84 - j * 0.07), (x + s * 0.013, 0.35 + (i - 4.5) * 0.07, 4.77 - j * 0.07), blue)
        for y in (-0.7, 1.1):
            b.add(mk.cylinder("Castor", 0.12, 0.1, (s * 1.1, y, 0.12), rot=(0, 90, 0), mat=trim, verts=12))
        b.add(mk.cylinder("Speaker", 0.2, 0.02, (s * 0.9, -0.38, 5.6), rot=(18, 0, 0), mat=dark, verts=16))
    # the tilted screen
    lo, hi = (-0.78, 3.6), (-0.2, 5.56)
    tilt = math.atan2(hi[0] - lo[0], hi[1] - lo[1])
    mid = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)

    def on(x, z, lift):
        """A point of the screen's plane: x across, z up it from its middle, `lift` out of it."""
        return x, mid[0] + z * math.sin(tilt) - lift * math.cos(tilt), mid[1] + z * math.cos(tilt) + lift * math.sin(tilt)

    lean = (-math.degrees(tilt), 0, 0)

    def flat(name, w, h, x, z, lift, mat, thick=0.012):
        return mk.box(name, (w, thick, h), on(x, z, lift), rot=lean, mat=mat)

    for w, h, x, z in ((2.76, 0.2, 0, 0.92), (2.76, 0.2, 0, -0.92), (0.2, 1.7, -1.28, 0), (0.2, 1.7, 1.28, 0)):
        b.add(mk.box("Bezel", (w, 0.14, h), on(x, z, 0.03), rot=lean, mat=trim, bevel=0.03))
    b.lit(flat("Screen", 2.38, 1.66, 0, 0, 0.01, pk.glow("AC_Screen", (120, 200, 255), 3)))
    b.add(flat("Night", 2.2, 1.5, 0, 0, 0.022, dark))
    px = 0.03

    def sprite(rows, x, z, mat, size=px):
        for j, row in enumerate(rows):
            i = 0
            while i < len(row):
                if row[i] == "#":
                    n = 1
                    while i + n < len(row) and row[i + n] == "#":
                        n += 1
                    b.add(flat("Pixel", n * size, size, x + (i + n / 2 - len(row) / 2) * size, z - j * size, 0.032, mat))
                    i += n
                else:
                    i += 1

    for r, mat in enumerate((pink, yellow)):
        for c in range(5):
            sprite(ALIEN, -0.78 + c * 0.39, 0.5 - r * 0.33, mat)
    sprite(SHIP, 0.2, -0.52, green)
    b.add(flat("Shot", 0.02, 0.12, 0.2, -0.36, 0.032, white), flat("Ground", 2.1, 0.02, 0, -0.69, 0.032, green), flat("Score", 0.5, 0.05, -0.74, 0.65, 0.032, white), flat("Score", 0.34, 0.05, 0.84, 0.65, 0.032, red))
    for k in range(3):
        b.add(flat("Shield", 0.28, 0.1, -0.66 + k * 0.66, -0.24, 0.032, green), flat("ShieldGap", 0.1, 0.05, -0.66 + k * 0.66, -0.27, 0.036, dark))
    # the panel
    slope = math.degrees(math.atan2(0.28, 0.94))

    def panel(x, t, lift):
        return x, -1.72 + 0.94 * t - lift * 0.28, 3.32 + 0.28 * t + lift * 0.95

    b.add(mk.box("Overlay", (2.7, 0.8, 0.02), panel(0, 0.42, 0.012), rot=(slope, 0, 0), mat=blue), mk.box("OverlayStripe", (2.7, 0.1, 0.024), panel(0, 0.1, 0.013), rot=(slope, 0, 0), mat=pink))
    for s, ball in ((-1, red), (1, yellow)):
        x0 = s * 0.68
        b.add(mk.cylinder("StickPlate", 0.14, 0.03, panel(x0 - 0.42, 0.42, 0.03), rot=(slope, 0, 0), mat=dark, verts=14), mk.tube("Stick", panel(x0 - 0.42, 0.42, 0.02), panel(x0 - 0.42, 0.42, 0.32), 0.03, mat=chrome, verts=7), mk.sphere("Ball", 0.105, panel(x0 - 0.42, 0.42, 0.38), mat=ball, segments=12, rings=8))
        for k in range(6):
            b.add(mk.cylinder("Btn", 0.075, 0.05, panel(x0 - 0.1 + (k % 3) * 0.2, 0.3 + (k // 3) * 0.24 + 0.05 * (k % 3), 0.04), rot=(slope, 0, 0), mat=(ball, white, green)[k % 3], verts=12, bevel=0.012))
        b.add(mk.cylinder("Start", 0.05, 0.04, panel(s * 0.16, 0.78, 0.03), rot=(slope, 0, 0), mat=white, verts=10))
    b.lit(mk.box("Marquee", (2.5, 0.04, 0.24), (0, -0.53, 5.79), rot=(-4, 0, 0), mat=pk.glow("AC_Marquee", (255, 220, 120), 3)))
    b.words("Title", "KAGE INVADERS", 0.2, (0, -0.557, 5.785), pink)
    # the front below: coin door, kick plate, card
    f = -1.05
    b.add(pk.rounded("CoinDoor", (1.3, 0.08, 1.24), (0, f - 0.02, 1.5), dark, r=0.03), pk.frame("CoinFrame", 1.38, 1.32, 0.05, 0.06, (0, f - 0.03, 1.5), chrome))
    for x in (-0.3, 0.3):
        b.add(mk.box("SlotPlate", (0.36, 0.03, 0.5), (x, f - 0.07, 1.78), mat=chrome, bevel=0.012), mk.box("Slot", (0.04, 0.012, 0.2), (x + 0.08, f - 0.088, 1.8), mat=dark), mk.box("Return", (0.32, 0.03, 0.26), (x, f - 0.07, 1.16), mat=chrome, bevel=0.012), mk.box("ReturnHole", (0.24, 0.012, 0.17), (x, f - 0.088, 1.16), mat=dark))
        b.lit(mk.box("Coin", (0.1, 0.03, 0.22), (x - 0.08, f - 0.085, 1.8), mat=pk.glow("AC_Coin", (255, 60, 60), 3)))
    b.add(mk.cylinder("DoorLock", 0.05, 0.03, (0, f - 0.07, 1.46), rot=(90, 0, 0), mat=chrome, verts=10))
    b.box("Kick", (-1.36, f - 0.03, 0.16), (1.36, f, 0.6), chrome, bevel=0.012)
    b.words("Hundred", "100円", 0.17, (0, f - 0.006, 2.28), red)
    for k in range(7):
        b.box("BackVent", (-0.8, 1.4, 4.4 + k * 0.14), (0.8, 1.41, 4.47 + k * 0.14), dark)
    return b.done()


@prop("KaraokeConsole", pivot="bottom", material="SmoothPlastic", collide=True, texture=1024, set="Shops")
def karaoke_console():
    """The machine under a karaoke room's screen, 5 wide: a lacquered rack with steel edges holding the amplifier (knobs, lit
    meters, sockets) and the player with its drawer; on top the two cordless mics in their cradle, the song search tablet
    in its dock with the list up, the remote and a box of tissues."""
    b = Build()
    black, side = pk.plastic("KC_Black_Plastic", (20, 20, 24), rough=0.18), mk.wood("KC_Wood", srgb(70, 40, 30), srgb(44, 24, 18), scale=4)
    panel, chrome = steel("KC_Panel", 70, 0.4, 0.6), steel("KC_Chrome", 180, 0.16, 0.9)
    dark, white, red, pink = ink("KCDark_Plastic", (9, 9, 12), 0.6), ink("KCWhite_Plastic", (226, 226, 230), 0.4), ink("KCRed_Plastic", (210, 36, 50), 0.3), ink("KCPink_Plastic", (236, 90, 150), 0.4)
    mic, grille = pk.plastic("KC_Mic_Plastic", (206, 208, 214), rough=0.25), steel("KC_Grille", 120, 0.4)
    f = -0.86
    b.box("Plinth", (-2.35, f + 0.12, 0.0), (2.35, 0.8, 0.16), dark)
    for s in (-1, 1):
        b.add(pk.rounded("Cheek", (0.16, 1.8, 2.24), (s * 2.42, 0.0, 1.28), side, r=0.04))
        b.box("CheekEdge", (s * 2.34, f - 0.04, 0.2), (s * 2.5, f - 0.02, 2.36), chrome)
    b.add(pk.rounded("Top", (5.0, 1.84, 0.12), (0, 0, 2.38), black, r=0.035))
    b.box("Back", (-2.34, 0.0, 0.16), (2.34, 0.84, 2.32), dark)
    b.box("ShelfMid", (-2.34, f, 1.16), (2.34, 0.8, 1.24), side)
    b.box("ShelfLow", (-2.34, f, 0.16), (2.34, 0.8, 0.24), side)
    # the amplifier
    b.add(pk.rounded("Amp", (4.4, 0.9, 0.96), (0, f + 0.52, 1.76), panel, r=0.03))
    y = f + 0.06
    b.box("AmpGlass", (-1.72, y - 0.012, 1.74), (0.72, y, 2.12), dark)
    for k in range(5):
        for j in range(4):
            b.lit(mk.box(f"Meter{k}", (0.36, 0.014, 0.05), (-1.48 + k * 0.48, y - 0.018, 1.8 + j * 0.085), mat=pk.glow("KC_Meter", (80, 220, 140), 3)))
    for k in range(6):
        x = -1.6 + k * 0.42
        b.add(mk.cylinder("KnobBase", 0.13, 0.02, (x, y - 0.01, 1.5), rot=(90, 0, 0), mat=dark, verts=16), mk.cylinder("Knob", 0.095, 0.1, (x, y - 0.06, 1.5), rot=(90, 0, 0), mat=black, verts=14, bevel=0.012), mk.box("KnobMark", (0.018, 0.008, 0.07), (x + 0.02 * (k % 3 - 1), y - 0.113, 1.54), rot=(0, 25 * (k % 3 - 1), 0), mat=white))
    b.add(mk.cylinder("Volume", 0.29, 0.03, (1.3, y - 0.012, 1.86), rot=(90, 0, 0), mat=dark, verts=26), mk.cylinder("VolumeKnob", 0.23, 0.16, (1.3, y - 0.08, 1.86), rot=(90, 0, 0), mat=chrome, verts=24, bevel=0.025), mk.box("VolumeMark", (0.03, 0.01, 0.12), (1.38, y - 0.165, 1.98), rot=(0, 34, 0), mat=red))
    b.words("Volume", "VOL", 0.11, (1.3, y - 0.004, 1.48), white)
    for k in range(3):
        b.add(mk.cylinder("Jack", 0.055, 0.04, (1.78 + 0.17 * k, y - 0.015, 1.46), rot=(90, 0, 0), mat=chrome, verts=12), mk.cylinder("JackHole", 0.028, 0.012, (1.78 + 0.17 * k, y - 0.04, 1.46), rot=(90, 0, 0), mat=dark, verts=8))
    b.add(mk.cylinder("Power", 0.09, 0.05, (1.95, y - 0.02, 1.96), rot=(90, 0, 0), mat=red, verts=14))
    # the player
    b.add(pk.rounded("Player", (4.4, 0.9, 0.7), (0, f + 0.52, 0.62), black, r=0.03))
    b.box("Tray", (-1.9, y - 0.02, 0.6), (-0.5, y, 0.76), panel, bevel=0.012)
    b.words("Maker", "KAGE-OKE", 0.2, (0.7, y - 0.004, 0.72), white)
    for k in range(8):
        b.add(mk.box("Key", (0.16, 0.03, 0.08), (-1.8 + k * 0.24, y - 0.012, 0.42), mat=(panel, panel, pink)[k % 3], bevel=0.012))
    for k in range(5):
        b.box("SpeakerSlot", (1.5, y - 0.004, 0.4 + k * 0.09), (2.06, y, 0.44 + k * 0.09), dark)
    # on top: cradle and mics
    b.add(pk.rounded("Cradle", (1.7, 0.86, 0.26), (-1.35, -0.1, 2.56), black, r=0.06), mk.box("CradleStrip", (1.4, 0.02, 0.05), (-1.35, -0.535, 2.56), mat=chrome))
    for x, band in ((-1.75, pink), (-0.95, ink("KCBlue_Plastic", (60, 130, 230), 0.4))):
        b.add(mk.lathe("Mic", [(0.0, 2.6), (0.1, 2.6), (0.11, 2.7), (0.1, 3.0), (0.13, 3.34), (0.15, 3.4), (0.15, 3.44)], (x, -0.1, 0), mat=mic, segments=16, caps=False), mk.lathe("MicBand", [(0.117, 2.84), (0.118, 2.84), (0.122, 2.92)], (x, -0.1, 0), mat=band, segments=16, caps=False),
              mk.lathe("MicHead", [(0.15, 3.44), (0.2, 3.5), (0.215, 3.6), (0.19, 3.72), (0.12, 3.81), (0.0, 3.84)], (x, -0.1, 0), mat=grille, segments=16, caps=False), mk.torus("MicRing", 0.212, 0.02, (x, -0.1, 3.58), mat=chrome, major_segments=18, minor_segments=5), mk.torus("Well", 0.17, 0.03, (x, -0.1, 2.69), mat=chrome, major_segments=18, minor_segments=5),
              mk.box("Switch", (0.05, 0.03, 0.12), (x, -0.215, 3.16), mat=dark, bevel=0.012))
    # the tablet in its dock, a song list on it
    lean = math.radians(-24)

    def on(x, z, lift):
        return 1.35 + x, 0.02 - z * math.sin(lean) - lift * math.cos(lean), 3.0 + z * math.cos(lean) - lift * math.sin(lean)

    b.add(pk.rounded("Dock", (1.5, 0.9, 0.2), (1.35, -0.05, 2.53), black, r=0.05), mk.box("Tablet", (1.44, 0.1, 0.98), on(0, 0, 0), rot=(-24, 0, 0), mat=white, bevel=0.035, segments=2))
    b.lit(mk.box("Screen", (1.24, 0.02, 0.8), on(0, 0, 0.055), rot=(-24, 0, 0), mat=pk.glow("KC_Tablet", (120, 170, 255), 2.5)))

    def flat(w, h, x, z, mat):
        b.add(mk.box("Ui", (w, 0.012, h), on(x, z, 0.069), rot=(-24, 0, 0), mat=mat))

    flat(1.24, 0.14, 0, 0.33, dark)
    flat(0.5, 0.05, -0.3, 0.33, white)
    for k in range(4):
        flat(0.72, 0.1, -0.2, 0.17 - k * 0.14, white)
        flat((0.42, 0.54, 0.34, 0.48)[k], 0.03, -0.3, 0.17 - k * 0.14, dark)
    flat(0.32, 0.24, 0.4, 0.09, pink)
    flat(0.32, 0.18, 0.4, -0.2, red)
    b.add(pk.rounded("Remote", (0.24, 0.72, 0.09), (0.12, -0.3, 2.48), black, r=0.035, rot=(0, 0, 14)))
    for r in range(4):
        for c in range(3):
            b.add(mk.box("RemoteKey", (0.045, 0.05, 0.02), (0.06 + c * 0.06 + (0.3 - r * 0.1) * 0.06, -0.5 + r * 0.1, 2.535), mat=(white, red)[r == 3]))
    for k in range(10):
        b.box("BackVent", (-1.9, 0.84, 0.5 + k * 0.16), (1.9, 0.85, 0.57 + k * 0.16), panel)
    return b.done()


def _driver(b, x, y, z, r, cone, surround, frame, dust):
    """A loudspeaker let into its front: frame with bolts, rubber surround, a hollow cone, its dust cap."""
    _spin(b, "Frame", [(r * 1.14, 0.0), (r * 1.14, 0.03), (r * 1.0, 0.05), (r * 0.98, 0.02)], (x, y, z), frame, 28)
    _spin(b, "Surround", [(r * 0.99, 0.02), (r * 0.93, 0.07), (r * 0.85, 0.06), (r * 0.81, 0.02)], (x, y, z), surround, 28)
    _spin(b, "Cone", [(r * 0.82, 0.03), (r * 0.6, 0.012), (r * 0.3, 0.004)], (x, y, z), cone, 28)
    _spin(b, "Dust", [(r * 0.31, 0.006), (r * 0.26, 0.05), (r * 0.14, 0.08), (0.0, 0.09)], (x, y, z), dust, 18)
    for k in range(8):
        a = math.tau * (k + 0.5) / 8
        _screw(b, x + math.cos(a) * r * 1.07, y - 0.045, z + math.sin(a) * r * 1.07, dust, 0.028)


@prop("KaraokeSpeaker", pivot="bottom", material="SmoothPlastic", collide=True, texture=512, set="Shops")
def karaoke_speaker():
    """A floor speaker on its riser, 1.8 wide: a textured black cabinet with steel corners, two bolted woofers with hollow
    cones, a flared horn over them, the lit power ring, a badge, a handle and sockets."""
    b = Build()
    black, frame = pk.plastic("KS_Black_Plastic", (24, 24, 28), rough=0.6), steel("KS_Frame", 116, 0.34)
    cone, surround, dust = ink("KSCone_Paper", (62, 60, 62), 0.8), pk.plastic("KS_Rubber_Plastic", (20, 20, 22), rough=0.5), steel("KS_Dust", 150, 0.2)
    dark = ink("KSDark_Plastic", (8, 8, 10), 0.7)
    f = -0.75
    b.add(pk.rounded("Riser", (1.9, 1.62, 0.36), (0, 0, 0.18), frame, r=0.05))
    b.box("RiserGap", (-0.8, -0.7, 0.36), (0.8, 0.7, 0.42), dark)
    b.add(pk.rounded("Cabinet", (1.8, 1.5, 3.38), (0, 0, 2.11), black, r=0.05), mk.box("Baffle", (1.62, 0.04, 3.2), (0, f - 0.01, 2.11), mat=dark, bevel=0.012))
    for z in (1.13, 2.2):
        _driver(b, 0, f - 0.03, z, 0.44, cone, surround, frame, dust)
    # the horn: a rounded mouth closing to its throat
    rings = []
    for w, h, out in ((1.34, 0.72, 0.05), (1.24, 0.62, 0.09), (0.8, 0.34, 0.0), (0.3, 0.16, -0.0)):
        rings.append([(x, f - 0.03 - out, 3.16 + z) for x, z in round_rect(w, h, min(w, h) * 0.3)])
    b.add(ring_mesh("Horn", rings, frame), mk.box("Throat", (0.32, 0.02, 0.18), (0, f - 0.036, 3.16), mat=dark))
    for x in (-0.13, 0.13):
        b.box("HornVane", (x - 0.012, f - 0.1, 2.98), (x + 0.012, f - 0.03, 3.34), frame)
    for sx in (-1, 1):
        for sz in (0.5, 3.72):
            for sy in (-0.7, 0.7):
                b.add(mk.sphere("Corner", 0.12, (sx * 0.83, sy, sz), scale=(1, 1, 1), mat=frame, segments=8, rings=6))
        b.add(mk.box("GripWell", (0.012, 0.6, 0.3), (sx * 0.903, 0, 2.9), mat=dark, bevel=0.004), mk.tube("Grip", (sx * 0.915, -0.26, 2.92), (sx * 0.915, 0.26, 2.92), 0.03, mat=surround, verts=6))
    b.box("Badge", (-0.72, f - 0.045, 0.52), (-0.3, f - 0.03, 0.62), dust)
    b.lit(mk.torus("Power", 0.055, 0.016, (0.65, f - 0.04, 0.57), rot=(90, 0, 0), mat=pk.glow("KS_Power", (90, 160, 255), 3), major_segments=12, minor_segments=5))
    b.box("Sockets", (-0.3, 0.75, 0.7), (0.3, 0.765, 1.2), frame)
    return b.done()


@prop("ATM", pivot="bottom", material="Metal", collide=True, texture=1024, set="Shops")
def atm():
    """A bank ATM in a konbini corner: a pale cabinet with a blue waist, the bank's lit band over it, side wings that hide the
    customer's hands, the screen with its menu up, card and book slots in lit frames, a sunk keypad, the cash shutter, the
    help phone on its cord, camera dome, notice and stickers."""
    b = Build()
    body, blue = pk.paint("ATM_Body_Paint", (206, 209, 212), rough=0.3, wear=6), pk.paint("ATM_Blue_Paint", (34, 82, 160), rough=0.3, wear=6)
    dark, black = pk.plastic("ATM_Dark_Plastic", (40, 43, 50), rough=0.4), ink("ATMBlack_Plastic", (10, 11, 14), 0.4)
    metal, key = steel("ATM_Steel", 158, 0.24), pk.plastic("ATM_Key_Plastic", (206, 208, 212), rough=0.35)
    white, navy = ink("ATMWhite_Paper", (242, 242, 238), 0.6), ink("ATMNavy_Paint", (16, 34, 92), 0.5)
    f = -0.95
    b.box("Plinth", (-1.15, f + 0.1, 0.0), (1.15, 1.0, 0.18), black)
    b.add(pk.rounded("Body", (2.4, 2.02, 5.0), (0, 0.09, 2.66), body, r=0.09))
    b.box("Waist", (-1.206, f - 0.002, 1.9), (1.206, 1.0, 2.16), blue)
    b.add(pk.rounded("Crown", (2.5, 2.3, 0.62), (0, -0.05, 5.36), blue, r=0.08))
    b.lit(mk.extrude_shape("BandLit", round_rect(2.16, 0.36, 0.08), 0.03, (0, -1.21, 5.36), rot=(90, 0, 0), mat=pk.glow("ATM_BandLit", (120, 170, 255), 1.5)))
    b.words("Bank", "ATM", 0.34, (-0.62, -1.232, 5.35), navy)
    b.words("Hours", "24時間", 0.22, (0.5, -1.232, 5.35), navy)
    # the wings: shaped shields either side, a shelf between them
    wing = [(f + 0.05, 2.7), (f - 0.72, 2.86), (f - 0.8, 3.06), (f - 0.66, 3.5), (f - 0.36, 4.5), (f - 0.22, 5.0), (f + 0.05, 5.02)]
    for s in (-1, 1):
        b.add(mk.extrude_shape("Wing", wing, 0.09, (s * 1.12, 0, 0), rot=(90, 0, 90), mat=dark, bevel=0.025))
    b.add(pk.rounded("Shelf", (2.16, 0.86, 0.14), (0, f - 0.36, 2.98), metal, r=0.05, rot=(7, 0, 0)))
    b.box("Fascia", (-1.08, f - 0.05, 3.02), (1.08, f, 5.0), dark)
    # the screen, tipped back in its frame
    tip = math.radians(-8)

    def on(x, z, lift):
        return x, f - 0.09 - z * math.sin(tip) * 1.0 - lift * math.cos(tip), 4.28 + z * math.cos(tip) - lift * math.sin(tip)

    b.add(mk.box("Bezel", (1.86, 0.12, 1.3), on(0, 0, 0), rot=(-8, 0, 0), mat=black, bevel=0.03))
    b.lit(mk.box("Screen", (1.62, 0.02, 1.06), on(0, 0, 0.066), rot=(-8, 0, 0), mat=pk.glow("ATM_Screen", (150, 200, 255), 3)))

    def ui(w, h, x, z, mat, lift=0.08):
        b.add(mk.box("Ui", (w, 0.012, h), on(x, z, lift), rot=(-8, 0, 0), mat=mat))

    ui(1.62, 0.18, 0, 0.44, navy)
    ui(0.8, 0.05, -0.3, 0.44, white, 0.088)
    for r in range(2):
        for c in range(3):
            ui(0.44, 0.28, -0.52 + c * 0.52, 0.14 - r * 0.36, (blue, white, blue)[(r + c) % 3])
            ui(0.26, 0.05, -0.52 + c * 0.52, 0.14 - r * 0.36, (white, navy, white)[(r + c) % 3], 0.088)
    ui(1.5, 0.05, 0, -0.44, navy)
    b.add(mk.sphere("Camera", 0.09, (0.78, f - 0.06, 4.94), scale=(1, 0.7, 1), mat=black, segments=12, rings=8), mk.torus("CameraRim", 0.1, 0.018, (0.78, f - 0.055, 4.94), rot=(90, 0, 0), mat=metal, major_segments=14, minor_segments=5))
    # card, book, receipt
    y = f - 0.05
    for x, w, z in ((-0.7, 0.5, 3.4), (0.05, 0.62, 3.4), (0.75, 0.44, 3.4)):
        b.add(mk.box("SlotFrame", (w, 0.08, 0.26), (x, y - 0.03, z), mat=metal, bevel=0.025), mk.box("Slot", (w - 0.14, 0.02, 0.05), (x, y - 0.075, z), mat=black))
    b.lit(mk.box("ReaderLed", (0.36, 0.02, 0.035), (-0.7, y - 0.078, 3.47), mat=pk.glow("ATM_Led", (60, 240, 120), 4)))
    b.add(mk.box("Receipt", (0.26, 0.14, 0.012), (0.75, y - 0.12, 3.39), rot=(-18, 0, 0), mat=white))
    # the keypad
    slope = math.radians(7)

    def deck(x, d, lift):
        return x, f - 0.36 + d * math.cos(slope) - lift * math.sin(slope), 2.98 + d * math.sin(slope) + lift * math.cos(slope)

    b.add(mk.box("PadWell", (0.98, 0.56, 0.02), deck(0.36, -0.08, 0.075), rot=(7, 0, 0), mat=black))
    for r in range(4):
        for c in range(3):
            b.add(mk.box("Key", (0.16, 0.1, 0.05), deck(0.07 + c * 0.19, -0.27 + r * 0.128, 0.1), rot=(7, 0, 0), mat=key, bevel=0.015))
        b.add(mk.box("Fn", (0.24, 0.1, 0.05), deck(0.68, -0.27 + r * 0.128, 0.1), rot=(7, 0, 0), mat=ink(f"ATMFn{r}_Plastic", ((40, 150, 70), (226, 190, 50), (200, 44, 44), (80, 110, 170))[r], 0.4), bevel=0.015))
    b.add(mk.box("CoinWell", (0.5, 0.42, 0.02), deck(-0.62, -0.08, 0.075), rot=(7, 0, 0), mat=black), mk.box("CoinLid", (0.44, 0.2, 0.03), deck(-0.62, 0.02, 0.09), rot=(7, 0, 0), mat=metal, bevel=0.012))
    # the cash shutter under the shelf
    b.add(mk.box("CashFrame", (1.6, 0.1, 0.44), (0.1, f - 0.03, 2.5), mat=metal, bevel=0.03), mk.box("CashShutter", (1.36, 0.03, 0.24), (0.1, f - 0.09, 2.5), mat=dark, bevel=0.012), mk.box("CashEdge", (1.36, 0.02, 0.03), (0.1, f - 0.11, 2.4), mat=metal))
    # the help phone on the left wing's outside
    hx = -1.2
    b.add(pk.rounded("PhoneHook", (0.08, 0.3, 0.86), (hx, -0.35, 3.9), dark, r=0.03), pk.sweep("Handset", [(hx - 0.03, -0.35, 3.58), (hx - 0.045, -0.37, 3.74), (hx - 0.045, -0.37, 4.06), (hx - 0.03, -0.35, 4.22)], [0.045, 0.04, 0.04, 0.045], black, sides=8))
    b.add(pk.sweep("Cord", [(hx - 0.02, -0.35, 3.54), (hx - 0.03, -0.3, 3.2), (hx - 0.03, -0.1, 3.05), (hx - 0.02, 0.05, 3.3), (hx, 0.08, 3.5)], 0.018, black, sides=5))
    # the lower door, notice, stickers
    b.box("DoorLine", (-1.06, f - 0.008, 0.3), (1.06, f, 0.33), dark)
    for s in (-1, 1):
        b.box("DoorLine", (s * 1.06, f - 0.008, 0.3), (s * 1.03, f, 1.82), dark)
        b.box("SideVent", (s * 1.2, 0.3, 0.5), (s * 1.206, 0.9, 1.4), dark)
    b.add(mk.cylinder("DoorLock", 0.08, 0.04, (0.86, f - 0.02, 1.1), rot=(90, 0, 0), mat=metal, verts=14), mk.box("Notice", (0.7, 0.012, 0.9), (-0.55, f - 0.006, 1.12), mat=white), mk.box("NoticeHead", (0.7, 0.016, 0.2), (-0.55, f - 0.008, 1.47), mat=ink("ATMRed_Paint", (204, 40, 44), 0.5)))
    for k in range(4):
        b.box("NoticeInk", (-0.84, f - 0.016, 0.8 + k * 0.13), (-0.84 + (0.5, 0.56, 0.42, 0.54)[k], f - 0.012, 0.84 + k * 0.13), navy)
    b.words("Fraud", "注意", 0.15, (-0.55, f - 0.02, 1.47), white)
    return b.done()


@prop("WaterServer", pivot="bottom", material="SmoothPlastic", collide=True, texture=512, set="Shops", exact=True, normal=256)
def water_server():
    """The office water server: the Bureau's new cooler's own build (props_bureau), its cup tube on the side the map has it."""
    parts, glows = BUILDERS["WaterCooler"]["build"]()[:2]
    for o in glows:
        o.data.materials.clear()
        o.data.materials.append(pk.glow("WServer_Lamp", (120, 220, 170), 3))
    return parts, glows
