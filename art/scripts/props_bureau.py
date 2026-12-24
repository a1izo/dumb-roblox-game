"""Bureau HQ's props remade in the owner's quality pass (2026-12-23: "look at all props and old 3d assets that are being
used and make them better quality they feel very low polished"), after the front desk (props_refit.py). What was wrong with
them, side by side in the game: bare boxes with nothing to say what they do, cloudy galvanised steel on everything, black
squares for photographs, a coat like a plank. Each keeps its old key, its old outside size (colliders and seats were
measured on it) and its old lights.

Props face -Y and stand on z = 0. Clean metal here is two close greys: two far ones bake as clouds."""

import math
import random

import modelkit as mk
import propkit as pk
import stationkit as sk
from buildkit import Build, ink, ring_mesh, round_rect, steel
from common import srgb
from props import prop
from props_mapown import _axis, lattice, studs
from props_mapown2 import VENDOR_LIGHT


# Paper on boards --------------------------------------------------------------------------------------


def _face_photo(b, x, y, z, w, h, turn, back, field, who, rng, crossed=None):
    """A mugshot: a white bordered print, its pale field with a height chart, a head and shoulders in shadow."""
    b.add(mk.box("PhotoBack", (w, 0.01, h), (x, y, z), rot=(0, turn, 0), mat=back))
    fw, fh = w * 0.84, h * 0.72
    dz = h * 0.07
    b.add(mk.box("PhotoField", (fw, 0.008, fh), (x, y - 0.007, z + dz), rot=(0, turn, 0), mat=field))
    s = fh / 0.8
    wide = rng.uniform(0.92, 1.1)
    man = [(-0.33 * wide, -0.4), (0.33 * wide, -0.4), (0.31 * wide, -0.24), (0.2, -0.15), (0.07, -0.11), (0.07, -0.05), (0.13, 0.03),
           (0.15, 0.14), (0.1, 0.25), (0.0, 0.29), (-0.1, 0.25), (-0.15, 0.14), (-0.13, 0.03), (-0.07, -0.05), (-0.07, -0.11), (-0.2, -0.15),
           (-0.31 * wide, -0.24)]
    a = math.radians(turn)
    cx, cz = x + dz * math.sin(a), z + dz * math.cos(a)
    b.shape("PhotoMan", [(px * s, pz * s) for px, pz in man], 0.006, (cx, y - 0.013, cz), who, turn=turn)
    if crossed is not None:
        for t in (38, -38):
            b.add(mk.box("PhotoCross", (w * 1.05, 0.006, 0.05), (x, y - 0.02, z + dz), rot=(0, turn + t, 0), mat=crossed))


def _clipping(b, x, y, z, w, h, turn, sheet, dark, rng, head):
    """A newspaper cutting: a headline, a picture, columns of print."""
    base = len(b.parts)
    b.add(mk.box("Clip", (w, 0.01, h), (x, y, z), mat=sheet))
    b.words("ClipHead", head, h * 0.17, (x, y - 0.012, z + h * 0.37), dark)
    b.add(mk.box("ClipRule", (w * 0.88, 0.006, 0.02), (x, y - 0.007, z + h * 0.26), mat=dark),
          mk.box("ClipPicture", (w * 0.4, 0.006, h * 0.36), (x - w * 0.23, y - 0.007, z + h * 0.02), mat=dark))
    for k in range(7):
        zz = z + h * 0.18 - k * h * 0.09
        b.add(mk.box("ClipLine", (w * 0.38, 0.005, 0.022), (x + w * 0.24, y - 0.007, zz), mat=dark))
        if k > 3:
            b.add(mk.box("ClipLine", (w * 0.4, 0.005, 0.022), (x - w * 0.23, y - 0.007, zz), mat=dark))
    _roll(b.parts[base:], (x, y, z), turn)


def _roll(parts, centre, turn):
    """Turns flat things on a board about their middle, in the board's plane."""
    a = math.radians(turn)
    for part in parts:
        dx, dz = part.location.x - centre[0], part.location.z - centre[2]
        part.location.x = centre[0] + dx * math.cos(a) + dz * math.sin(a)
        part.location.z = centre[2] - dx * math.sin(a) + dz * math.cos(a)
        part.rotation_euler.y += a


def _note(b, x, y, z, w, h, turn, mat, pen, rng, lines=4):
    base = len(b.parts)
    b.add(mk.box("Note", (w, 0.01, h), (x, y, z), mat=mat))
    for k in range(lines):
        lw = w * rng.uniform(0.45, 0.82)
        b.add(mk.box("NoteInk", (lw, 0.005, 0.028), (x - (w * 0.84 - lw) / 2, y - 0.007, z + h * 0.32 - k * h * 0.66 / max(1, lines - 1)), mat=pen))
    _roll(b.parts[base:], (x, y, z), turn)


def _map(b, x, y, z, w, h, turn, paper, road, water, red):
    """A piece of a city map with its streets, the river and rings where it happened."""
    base = len(b.parts)
    b.add(mk.box("Map", (w, 0.01, h), (x, y, z), mat=paper))
    for k, (dx, t) in enumerate(((-0.3, 8), (0.02, -4), (0.3, 6))):
        b.add(mk.box("MapRoad", (0.035, 0.005, h * 0.94), (x + dx * w, y - 0.007, z), rot=(0, t, 0), mat=road))
    for dz, t in ((-0.32, 3), (-0.05, -5), (0.25, 4)):
        b.add(mk.box("MapRoad", (w * 0.94, 0.005, 0.035), (x, y - 0.007, z + dz * h), rot=(0, t, 0), mat=road))
    b.shape("MapRiver", [(-w * 0.49, -h * 0.2), (-w * 0.2, -h * 0.24), (w * 0.1, -h * 0.12), (w * 0.49, -h * 0.2), (w * 0.49, -h * 0.1), (w * 0.1, -h * 0.02),
                         (-w * 0.2, -h * 0.14), (-w * 0.49, -h * 0.1)], 0.004, (x, y - 0.01, z), water)
    for dx, dz, r in ((-0.2, 0.22, 0.13), (0.24, 0.3, 0.1), (0.14, -0.34, 0.12)):
        b.add(mk.torus("MapRing", r, 0.014, (x + dx * w, y - 0.014, z + dz * h), rot=(90, 0, 0), mat=red, major_segments=14, minor_segments=3))
    _roll(b.parts[base:], (x, y, z), turn)


@prop("Whiteboard", pivot="bottom", material="SmoothPlastic", collide=True, texture=1024, set="Agency", exact=True, normal=256)
def whiteboard():
    """The case board on wheels. The photographs were black squares and the writing three blue bars: now four faces with one
    struck out, their names, a line of times, a map with rings, notes, and what the Bureau is asking, in marker."""
    b, rng = Build(), random.Random(16)
    alu = steel("WBoard_Alu", 158, 0.3)
    enamel = pk.plastic("WBoard_Plastic", (232, 235, 236), rough=0.12)
    backing = pk.plastic("WBoardRear_Plastic", (112, 118, 126))
    white, field = ink("WBoardBack_Paper", (236, 234, 226), 0.7), ink("WBoardField_Photo", (150, 156, 160), 0.4)
    who, pen = ink("WBoardMan_Photo", (30, 32, 38), 0.4), ink("WBoardPen_Plastic", (22, 26, 38), 0.5)
    red, blue = pk.plastic("WBoardRed_Plastic", (190, 26, 32)), pk.plastic("WBoardBlue_Plastic", (30, 66, 160))
    yellow, paper = ink("WBoardNote_Paper", (240, 210, 96), 0.8), ink("WBoardMap_Paper", (214, 206, 180), 0.8)
    water, tyre = ink("WBoardWater_Paper", (130, 164, 178), 0.8), pk.rubber("WBoard_Tyre")
    felt, dark = ink("WBoard_Felt", (60, 60, 64), 0.9), pk.plastic("WBoardDark_Plastic", (34, 36, 40))
    cz, wide, tall = 3.8, 5.8, 3.8
    b.add(mk.box("Board", (wide - 0.1, 0.04, tall - 0.1), (0, -0.01, cz), mat=enamel), mk.box("Rear", (wide - 0.1, 0.02, tall - 0.1), (0, 0.03, cz), mat=backing))
    for z in (cz + tall / 2 - 0.05, cz - tall / 2 + 0.05):
        b.add(mk.box("FrameRail", (wide - 0.16, 0.12, 0.1), (0, 0, z), mat=alu, bevel=0.02))
        b.add(mk.box("RearRib", (wide - 0.3, 0.05, 0.12), (0, 0.06, cz + (z - cz) * 0.4), mat=alu))
    for x in (-wide / 2 + 0.05, wide / 2 - 0.05):
        b.add(mk.box("FrameSide", (0.1, 0.12, tall), (x, 0, cz), mat=alu, bevel=0.02))
        for z in (cz + tall / 2 - 0.07, cz - tall / 2 + 0.07):
            b.add(mk.box("Corner", (0.2, 0.15, 0.2), (x * 0.985, 0, z), mat=dark, bevel=0.04, segments=2))
    for s in (-1, 1):
        x = s * 3.07
        b.add(mk.box("Post", (0.13, 0.13, 5.5), (x, 0, 3.12), mat=alu, bevel=0.03), mk.box("PostCap", (0.16, 0.16, 0.08), (x, 0, 5.9), mat=dark, bevel=0.02),
              mk.box("Foot", (0.15, 1.86, 0.13), (x, 0, 0.34), mat=alu, bevel=0.03), mk.box("Gusset", (0.1, 0.5, 0.36), (x, 0, 0.55), mat=dark, bevel=0.03),
              mk.cylinder("Pivot", 0.09, 0.3, (s * 2.96, 0, cz), rot=(0, 90, 0), mat=dark, verts=12))
        b.add(mk.cylinder("Knob", 0.17, 0.07, (s * 3.115, 0, cz), rot=(0, 90, 0), mat=dark, verts=6))
        for y in (-0.88, 0.88):
            b.add(mk.cylinder("Castor", 0.13, 0.1, (x, y, 0.13), rot=(0, 90, 0), mat=tyre, verts=14), mk.box("Fork", (0.13, 0.16, 0.14), (x, y, 0.25), mat=dark, bevel=0.02),
                  mk.cylinder("Hub", 0.05, 0.12, (x, y, 0.13), rot=(0, 90, 0), mat=alu, verts=8))
    b.add(mk.box("Cross", (6.0, 0.09, 0.13), (0, 0, 0.82), mat=alu, bevel=0.03))
    f = -0.034
    # What they are asking, in marker, underlined.
    b.words("Title", "WHO IS THE DEATHSINGER?", 0.36, (-0.55, f - 0.004, 5.36), pen)
    b.add(mk.box("Underline", (4.2, 0.005, 0.05), (-0.55, f - 0.004, 5.08), rot=(0, 0.6, 0), mat=red))
    # Four faces with their names, one cleared.
    spots = [(-2.3, 4.42, -3), (-1.25, 4.46, 2), (-0.2, 4.4, -1.5), (0.85, 4.45, 3)]
    for k, (x, z, t) in enumerate(spots):
        _face_photo(b, x, f - 0.006, z, 0.86, 1.08, t, white, field, who, rng, crossed=red if k == 1 else None)
        b.words("Name", ("A", "B", "C", "D")[k], 0.2, (x + 0.02, f - 0.02, z - 0.43), pen)
        b.add(mk.cylinder("Magnet", 0.075, 0.04, (x, f - 0.03, z + 0.48), rot=(90, 0, 0), mat=red if k % 2 else blue, verts=10))
    # The night, hour by hour.
    tz = 3.3
    b.add(mk.box("Timeline", (3.6, 0.005, 0.05), (-0.85, f - 0.003, tz), mat=pen))
    for k, hour in enumerate(("21", "22", "23", "00", "01")):
        x = -2.45 + k * 0.8
        b.add(mk.box("Tick", (0.05, 0.005, 0.2), (x, f - 0.003, tz), mat=pen))
        b.words("Hour", hour, 0.27, (x, f - 0.004, tz + 0.27), blue)
    b.add(mk.torus("Midnight", 0.27, 0.02, (-2.45 + 3 * 0.8, f - 0.006, tz + 0.26), rot=(90, 0, 0), mat=red, major_segments=18, minor_segments=3))
    # Lines from the faces to the hours.
    for (ax, az), (bx, bz) in (((-2.3, 3.86), (-1.65, 3.74)), ((-0.2, 3.84), (-0.05, 3.86)), ((0.85, 3.88), (0.3, 3.62))):
        length, angle = math.hypot(bx - ax, bz - az), -math.degrees(math.atan2(bz - az, bx - ax))
        b.add(mk.box("Link", (length, 0.005, 0.045), ((ax + bx) / 2, f - 0.003, (az + bz) / 2), rot=(0, angle, 0), mat=red))
    # Under it: what is known, and two notes; the map at the right.
    for k, line in enumerate(("NAME + FACE", "HEART STOPS", "NO WEAPON")):
        z = 2.92 - k * 0.32
        b.add(mk.box("Bullet", (0.1, 0.005, 0.1), (-2.56, f - 0.003, z), mat=blue))
        b.words("Known", line, 0.26, (-2.4, f - 0.004, z), pen, align="LEFT")
    for x, z, t, m in ((-0.1, 2.72, 5, yellow), (0.56, 2.46, -6, yellow)):
        _note(b, x, f - 0.006, z, 0.54, 0.54, t, m, pen, rng, lines=4)
    _map(b, 2.02, f - 0.006, 3.72, 1.42, 2.1, 2, paper, white, water, red)
    b.words("MapWords", "4 KM", 0.24, (2.4, f - 0.02, 2.44), red)
    for dx in (-0.6, 0.6):
        b.add(mk.cylinder("Magnet", 0.075, 0.04, (2.02 + dx, f - 0.03, 4.68 - dx * 0.04), rot=(90, 0, 0), mat=blue, verts=10))
    # The tray, its pens and duster.
    tray = cz - tall / 2 - 0.06
    b.add(mk.box("Tray", (4.6, 0.32, 0.04), (0, -0.2, tray), mat=alu), mk.box("TrayLip", (4.6, 0.03, 0.1), (0, -0.345, tray + 0.04), mat=alu, bevel=0.01))
    for x, m, t in ((-1.5, pen, 84), (-0.8, red, 96), (-0.1, blue, 90)):
        a = math.radians(t)
        dx, dy = math.sin(a) * 0.2, math.cos(a) * 0.2
        b.add(mk.tube("Marker", (x - dx, -0.2 - dy, tray + 0.07), (x + dx * 0.4, -0.2 + dy * 0.4, tray + 0.07), 0.05, mat=white, verts=10),
              mk.tube("MarkerCap", (x + dx * 0.4, -0.2 + dy * 0.4, tray + 0.07), (x + dx * 1.25, -0.2 + dy * 1.25, tray + 0.07), 0.055, mat=m, verts=10))
    b.add(pk.rounded("Duster", (0.62, 0.22, 0.1), (1.3, -0.2, tray + 0.12), dark, r=0.03), mk.box("DusterFelt", (0.6, 0.2, 0.05), (1.3, -0.2, tray + 0.045), mat=felt))
    return b.done()


@prop("PinBoard", pivot="centre", material="Wood", collide=True, texture=1024, set="Agency")
def pin_board():
    """The cork board on the wall: its papers were blank. Now newspaper cuttings about the deaths, faces, a map, cards of
    writing and a boarding pass of tape, with red thread from pin to pin."""
    b, rng = Build(), random.Random(7)
    wood = mk.wood("Pin_Wood", srgb(104, 70, 42), srgb(64, 42, 26), scale=5)
    cork = mk.noisy("Pin_Cork", srgb(158, 116, 72), srgb(188, 146, 98), scale=40, roughness=0.9)
    news, white = ink("PinNews_Paper", (206, 198, 172), 0.9), ink("PinWhite_Paper", (232, 228, 214), 0.8)
    card, map_ = ink("PinCard_Paper", (240, 226, 168), 0.9), ink("PinMap_Paper", (200, 206, 184), 0.9)
    field, who = ink("PinField_Photo", (156, 158, 156), 0.4), ink("PinMan_Photo", (34, 34, 40), 0.4)
    dark, red = ink("Pin_Print", (30, 28, 30), 0.8), pk.plastic("Pin_Red", (196, 22, 32))
    water, road = ink("PinWater_Paper", (128, 160, 176), 0.8), ink("PinRoad_Paper", (246, 244, 234), 0.8)
    brass = pk.metal("Pin_Brass", (176, 142, 78), (196, 162, 96), rough=0.35, metallic=0.9)
    w, h = 5.4, 3.4
    b.add(mk.box("Cork", (w, 0.12, h), (0, 0, 0), mat=cork))
    b.add(mk.box("RailT", (w + 0.3, 0.2, 0.2), (0, -0.02, h / 2 + 0.05), mat=wood, bevel=0.035, segments=2),
          mk.box("RailB", (w + 0.3, 0.2, 0.2), (0, -0.02, -h / 2 - 0.05), mat=wood, bevel=0.035, segments=2))
    for s in (-1, 1):
        b.add(mk.box("Stile", (0.2, 0.2, h - 0.1), (s * (w / 2 + 0.05), -0.02, 0), mat=wood, bevel=0.035, segments=2))
        for z in (-h / 2 - 0.05, h / 2 + 0.05):
            b.add(mk.cylinder("Peg", 0.035, 0.02, (s * (w / 2 + 0.05), -0.125, z), rot=(90, 0, 0), mat=brass, verts=8))
    f = -0.066
    _clipping(b, -1.86, f, 0.84, 1.36, 1.36, -3, news, dark, rng, "HEART FAILURE")
    _clipping(b, 1.98, f, -0.74, 1.12, 1.3, 4, news, dark, rng, "12 DEAD")
    _map(b, 0.02, f, 0.78, 1.5, 1.44, 1.5, map_, road, water, red)
    faces = ((1.32, 0.94, 5), (2.18, 0.98, -4), (-0.72, -0.86, -5))
    for k, (x, z, t) in enumerate(faces):
        _face_photo(b, x, f - 0.004, z, 0.74, 0.94, t, white, field, who, rng, crossed=red if k == 1 else None)
    for x, z, ww, hh, t, m in ((-2.14, -0.76, 0.86, 0.62, 4, card), (-1.5, -1.24, 0.8, 0.54, -6, white), (0.3, -0.62, 0.82, 0.6, 3, card), (0.86, -1.24, 0.9, 0.56, -3, white)):
        _note(b, x, f, z, ww, hh, t, m, dark, rng)
    b.words("Question", "?", 0.62, (1.2, f - 0.012, -0.32), red)
    pins = [(-1.84, 1.42), (0.02, 1.38), (1.34, 1.32), (2.16, 1.36), (-0.7, -0.5), (-2.12, -0.54), (0.3, -0.4), (1.98, -0.2), (0.88, -1.04), (-1.5, -1.04)]
    for p in pins:
        b.add(mk.sphere("Pin", 0.055, (p[0], f - 0.09, p[1]), mat=red, segments=8, rings=6), mk.cylinder("PinNeck", 0.022, 0.08, (p[0], f - 0.04, p[1]), rot=(90, 0, 0), mat=red, verts=6))
    for i, j in ((0, 1), (1, 2), (1, 4), (4, 5), (4, 6), (6, 7), (2, 7), (6, 8)):
        a, c = pins[i], pins[j]
        mid = ((a[0] + c[0]) / 2, f - 0.075, (a[1] + c[1]) / 2 - 0.05)
        b.add(pk.sweep("Thread", [(a[0], f - 0.075, a[1]), mid, (c[0], f - 0.075, c[1])], 0.016, red, sides=4))
    return b.done()


# The lobby --------------------------------------------------------------------------------------------


def _seal(b, x, y, z, r, brass, split=False):
    """The Bureau's seal in relief: two rings, a shield with a keyhole eye."""
    for rr, t in ((r, 0.035), (r * 0.8, 0.02)):
        b.add(mk.torus("SealRing", rr, t, (x, y, z), rot=(90, 0, 0), mat=brass, major_segments=32, minor_segments=6))
    s = r * 0.62
    b.shape("SealShield", [(-0.8 * s, 0.8 * s), (0, s), (0.8 * s, 0.8 * s), (0.76 * s, -0.1 * s), (0.42 * s, -0.7 * s), (0, -s), (-0.42 * s, -0.7 * s), (-0.76 * s, -0.1 * s)],
            0.03, (x, y, z), brass, bevel=0.008)
    for k in range(16):
        a = math.tau * k / 16
        b.add(mk.box("SealTick", (0.03, 0.025, r * 0.12), (x + math.sin(a) * r * 0.9, y, z + math.cos(a) * r * 0.9), rot=(0, math.degrees(a), 0), mat=brass))


@prop("ElevatorDoors", pivot="bottom", material="Metal", collide=True, texture=1024, set="Agency")
def elevator_doors():
    """A lift in the core wall. It was two cloudy grey boards: now clean brushed leaves with raised panels and the Bureau's
    seal split across them, set back in a stepped steel jamb and a black stone surround with brass joints, a floor display
    over the doors and a call plate with a key switch."""
    b = Build()
    leaf, jamb = steel("Lift_Steel", 146, 0.26, 0.9), steel("LiftJamb_Steel", 104, 0.3, 0.9)
    stone = mk.noisy("Lift_Stone", srgb(26, 26, 29), srgb(44, 44, 49), scale=14, roughness=0.22)
    brass = pk.metal("Lift_Brass", (182, 146, 78), (206, 170, 98), rough=0.28, metallic=0.9)
    line, black = ink("LiftLine_Brass", (190, 152, 82), 0.4), pk.plastic("Lift_Plastic", (12, 12, 14), rough=0.15)
    dark = ink("Lift_Dark", (8, 8, 9), 0.8)
    b.box("Back", (-2.9, 0.12, 0), (2.9, 0.34, 9.5), dark)
    # The surround: three stones a side and a lintel of two, brass between them, a stepped cornice.
    for s in (-1, 1):
        for z0, z1 in ((0.0, 0.5), (0.54, 3.7), (3.74, 8.16)):
            b.box("Stone", (s * 2.36, -0.2 if z0 else -0.26, z0), (s * 3.05, 0.35, z1), stone, bevel=0.025)
        for z in (0.52, 3.72):
            b.box("Joint", (s * 2.36, -0.18, z - 0.02), (s * 3.04, 0.3, z + 0.02), line)
    b.box("Lintel", (-3.05, -0.2, 8.2), (3.05, 0.35, 9.16), stone, bevel=0.025)
    b.box("Joint", (-3.04, -0.18, 8.16), (3.04, 0.3, 8.2), line)
    b.box("Cornice", (-3.1, -0.3, 9.2), (3.1, 0.35, 9.62), stone, bevel=0.05, segments=2)
    b.box("Joint", (-3.06, -0.24, 9.16), (3.06, 0.3, 9.2), line)
    # The jamb steps in twice to the doors.
    for s in (-1, 1):
        b.box("JambOuter", (s * 2.14, -0.27, 0.06), (s * 2.36, 0.2, 8.16), jamb, bevel=0.02)
        b.box("JambInner", (s * 2.02, -0.14, 0.06), (s * 2.15, 0.2, 8.02), leaf, bevel=0.012)
    b.box("HeadOuter", (-2.36, -0.27, 7.96), (2.36, 0.2, 8.18), jamb, bevel=0.02)
    b.box("HeadInner", (-2.04, -0.14, 7.86), (2.04, 0.2, 7.97), leaf, bevel=0.012)
    # The leaves: a plain field, a raised panel above and below, a kick plate, the closing edges' rubber.
    y = 0.02
    for s in (-1, 1):
        x0, x1 = 0.02, 2.02
        b.box("Leaf", (s * x0, y, 0.08), (s * x1, y + 0.1, 7.9), leaf)
        for z0, z1 in ((1.12, 2.9), (5.5, 7.6)):
            b.box("Panel", (s * 0.34, y - 0.035, z0), (s * 1.74, y, z1), leaf, bevel=0.03)
            b.box("PanelLine", (s * 0.48, y - 0.045, z0 + 0.14), (s * 1.6, y - 0.03, z1 - 0.14), jamb, bevel=0.012)
        b.box("Kick", (s * 0.08, y - 0.025, 0.12), (s * 1.96, y, 0.86), jamb)
        b.add(studs("KickBolt", [(s * x, y - 0.025, z) for x in (0.18, 1.02, 1.86) for z in (0.2, 0.78)], 0.035, 0.015, leaf, facing=(0, -1, 0)))
        b.box("Rubber", (s * 0.0, y - 0.01, 0.08), (s * 0.02, y + 0.08, 7.9), dark)
        for k in range(3):
            zz = 3.06 + k * 0.06
            b.box("Band", (s * 0.02, y - 0.02, zz), (s * 2.02, y, zz + 0.025), jamb)
            b.box("Band", (s * 0.02, y - 0.02, zz + 2.2), (s * 2.02, y, zz + 2.225), jamb)
    _seal(b, 0, y - 0.02, 4.28, 0.86, brass)
    b.box("SealCut", (-0.012, y - 0.075, 3.3), (0.012, y, 5.2), dark)
    # The sill, grooved.
    b.box("Sill", (-2.3, -0.5, 0.0), (2.3, 0.2, 0.05), jamb)
    for k in range(5):
        b.box("Groove", (-2.28, -0.44 + k * 0.1, 0.05), (2.28, -0.4 + k * 0.1, 0.056), dark)
    # The floors over the doors, one lit.
    b.add(pk.rounded("Display", (3.0, 0.1, 0.62), (0, -0.23, 8.68), black, r=0.03))
    b.add(pk.frame("DisplayTrim", 3.1, 0.72, 0.05, 0.07, (0, -0.23, 8.68), brass))
    dim = ink("Lift_Dim", (92, 74, 52), 0.5)
    for k, floor in enumerate(("B1", "1", "2", "3")):
        x = -0.98 + k * 0.56
        if floor == "1":
            b.lit(pk.text("FloorLit", floor, 0.46, (x, -0.29, 8.68), pk.glow("Lift_Floor", (255, 150, 60), 3), depth=0.01))
        else:
            b.words("Floor", floor, 0.4, (x, -0.284, 8.68), dim)
    arrow = mk.extrude_shape("Arrow", [(-0.17, -0.13), (0.17, -0.13), (0.0, 0.17)], 0.02, (1.14, -0.285, 8.68), rot=(90, 0, 0), mat=pk.glow("Lift_Floor", (255, 150, 60), 3))
    b.lit(arrow)
    # The call plate on the right hand stone.
    px = 2.72
    b.add(pk.rounded("Plate", (0.46, 0.05, 1.5), (px, -0.215, 4.3), leaf, r=0.02))
    b.add(pk.frame("PlateTrim", 0.52, 1.56, 0.035, 0.045, (px, -0.215, 4.3), brass))
    for z, points in ((4.62, [(-0.05, -0.035), (0.05, -0.035), (0.0, 0.05)]), (4.18, [(-0.05, 0.035), (0.0, -0.05), (0.05, 0.035)])):
        b.add(mk.torus("ButtonRing", 0.135, 0.025, (px, -0.245, z), rot=(90, 0, 0), mat=brass, major_segments=20, minor_segments=6))
        b.lit(mk.cylinder("Call", 0.12, 0.04, (px, -0.25, z), rot=(90, 0, 0), mat=pk.glow("Lift_Call", (255, 244, 220), 3), verts=20))
        b.shape("CallArrow", points, 0.01, (px, -0.275, z), dark)
    b.add(mk.cylinder("KeySwitch", 0.07, 0.04, (px, -0.25, 3.8), rot=(90, 0, 0), mat=brass, verts=14), mk.box("KeySlot", (0.02, 0.01, 0.07), (px, -0.272, 3.8), mat=dark))
    return b.done()


@prop("SecurityGate", pivot="bottom", material="Metal", collide=True, texture=512, set="Agency", exact=True, normal=256)
def security_gate():
    """A speed gate of the lobby's row. It was a grey crate with a slab on each side: now a slim housing with round ends in
    brushed steel and black glass, a sensor strip with its eyes, smoked glass wings with a steel edge, the card reader in a
    lit ring and the green arrow that says go."""
    b = Build()
    shell, trim = steel("SGate_Chrome", 138, 0.28), steel("SGateTrim_Steel", 92, 0.35)
    black = pk.plastic("SGate_Plastic", (14, 15, 18), rough=0.12)
    smoke = mk.noisy("SGateFlap_Plastic", srgb(44, 62, 74), srgb(62, 82, 96), roughness=0.08)
    edge, dark = ink("SGateEdge_Steel", (170, 178, 186), 0.3), pk.plastic("SGateDark_Plastic", (24, 25, 28))
    white = ink("SGate_Print", (220, 226, 230), 0.5)

    def stadium(w, d, z0, z1, mat, name, bevel=0.0):
        r = w / 2
        pts = []
        for k in range(9):
            a = math.radians(180 + 180 * k / 8)
            pts.append((r * math.cos(a), -d / 2 + r + r * math.sin(a)))
        for k in range(9):
            a = math.radians(180 * k / 8)
            pts.append((r * math.cos(a), d / 2 - r + r * math.sin(a)))
        obj = mk.extrude_shape(name, pts, z1 - z0, (0, 0, (z0 + z1) / 2), mat=mat, bevel=bevel)
        b.add(obj)

    stadium(0.96, 4.9, 0.0, 0.14, dark, "Plinth")
    stadium(1.06, 5.0, 0.14, 2.5, shell, "Body")
    stadium(1.0, 4.94, 2.5, 2.56, trim, "Shadow")
    stadium(1.06, 5.0, 2.56, 3.1, black, "Sensors")
    stadium(1.0, 4.94, 3.1, 3.14, trim, "Shadow")
    stadium(1.18, 5.1, 3.14, 3.32, shell, "Lid", bevel=0.03)
    stadium(1.0, 4.9, 3.32, 3.35, black, "LidGlass")
    for s in (-1, 1):
        x = s * 0.53
        # panels let into the steel, their gaps, a sensor eye every half stud
        for y0, y1 in ((-1.92, -0.12), (0.72, 1.92)):
            b.box("Panel", (x, y0, 0.34), (x + s * 0.02, y1, 2.32), trim, bevel=0.012)
            b.box("PanelFace", (x + s * 0.015, y0 + 0.08, 0.42), (x + s * 0.032, y1 - 0.08, 2.24), shell, bevel=0.01)
        b.add(studs("Eye", [(x + s * 0.002, -1.8 + k * 0.45, 2.7) for k in range(9)], 0.05, 0.015, trim, facing=(s, 0, 0), sides=8))
        # the wing: round cornered glass in a steel edge, out of its slot
        b.box("Slot", (x - s * 0.02, 0.1, 0.5), (x + s * 0.035, 0.5, 2.5), dark, bevel=0.012)
        wing = [(0.0, 0.0), (0.62, 0.0), (0.76, 0.05), (0.84, 0.18), (0.84, 1.42), (0.76, 1.6), (0.6, 1.68), (0.0, 1.68)]
        for name, k, thick, mat in (("WingEdge", 1.0, 0.04, edge), ("Wing", 0.94, 0.06, smoke)):
            pts = [(s * (0.0 + px * k), 0.84 + (pz - 0.84) * k) for px, pz in wing]
            b.shape(name, pts if s > 0 else pts[::-1], thick, (s * 0.54, 0.3, 0.66), mat)
        b.lit(mk.box("Rail", (0.012, 3.4, 0.05), (s * 0.536, 0, 2.97), mat=pk.glow("SGate_Rail", (90, 170, 255), 2)))
    # The end that greets you: an arrow in the black glass, the reader on the lid.
    y = -2.5
    b.lit(mk.extrude_shape("Go", [(-0.05, -0.17), (0.05, -0.17), (0.05, 0.0), (0.16, 0.0), (0.0, 0.18), (-0.16, 0.0), (-0.05, 0.0)], 0.03, (0, y - 0.012, 2.83), rot=(90, 0, 0),
                           mat=pk.glow("SGate_Lamp", (90, 255, 170), 3)))
    b.add(pk.rounded("Reader", (0.72, 0.8, 0.1), (0, -1.86, 3.4), dark, r=0.05))
    b.lit(mk.torus("ReaderRing", 0.25, 0.02, (0, -1.86, 3.455), mat=pk.glow("SGate_Reader", (90, 170, 255), 3), major_segments=24, minor_segments=5))
    b.add(mk.box("CardMark", (0.24, 0.16, 0.006), (0, -1.86, 3.455), rot=(0, 0, 20), mat=white, bevel=0.0))
    for z in (0.62, 1.9):
        b.add(studs("EndBolt", [(-0.12, y - 0.0, z), (0.12, y - 0.0, z)], 0.03, 0.012, trim, facing=(0, -1, 0)))
    return b.done()


@prop("MetalDetector", pivot="bottom", material="SmoothPlastic", collide=False, texture=512, set="Agency", exact=True, normal=256)
def metal_detector():
    """The walk-through detector. It was a white door frame: now two deep panels with ribbed inner faces and a black light
    column each, levelling feet bolted down, a head unit with its display, siren and keypad, and a mat with footprints."""
    b = Build()
    shell = pk.plastic("Det_Grey", (188, 191, 196))
    inner = pk.plastic("DetInner_Plastic", (142, 147, 154))
    dark, black = pk.plastic("Det_Dark", (34, 36, 40)), pk.plastic("DetBlack_Plastic", (12, 12, 14), rough=0.15)
    rubber, yellow = pk.rubber("Det_Mat"), ink("DetWarn_Plastic", (228, 184, 36), 0.6)
    bolt, print_ = steel("Det_Steel", 140), ink("Det_Print", (30, 60, 110), 0.5)
    # The mat: a bevelled edge, ribs, two yellow feet.
    b.box("Mat", (-1.5, -1.6, 0), (1.5, 1.6, 0.05), rubber, bevel=0.03)
    for k in range(13):
        b.box("MatRib", (-1.4, -1.45 + k * 0.24, 0.05), (1.4, -1.39 + k * 0.24, 0.062), dark)
    sole = [(-0.1, -0.36), (0.02, -0.4), (0.12, -0.32), (0.11, -0.1), (0.16, 0.12), (0.12, 0.34), (0.0, 0.42), (-0.12, 0.34), (-0.15, 0.1), (-0.1, -0.12)]
    for s in (-1, 1):
        b.add(mk.extrude_shape("Sole", [(s * px, py) for px, py in (sole if s > 0 else sole[::-1])], 0.014, (s * 0.34, 0.05, 0.066), rot=(0, 0, 180 + s * -6), mat=yellow))
    for s in (-1, 1):
        x = s * 1.75
        b.add(pk.rounded("Panel", (0.36, 1.9, 6.9), (x, 0, 3.67), shell, r=0.09))
        b.box("Foot", (s * 1.45, -1.1, 0.0), (s * 2.05, 1.1, 0.16), dark, bevel=0.04, segments=2)
        b.add(studs("FootBolt", [(s * 1.97, yy, 0.16) for yy in (-0.9, 0.9)], 0.05, 0.03, bolt))
        xi = s * 1.57
        b.box("Inner", (xi, -0.72, 0.45), (xi - s * 0.03, 0.82, 6.9), inner, bevel=0.012)
        for k in range(9):
            b.box("Rib", (xi - s * 0.03, -0.6, 0.85 + k * 0.7), (xi - s * 0.05, 0.7, 0.9 + k * 0.7), shell)
        # the light column up the front edge, its numbers
        b.box("Column", (s * 1.62, -0.985, 0.6), (s * 1.88, -0.93, 6.9), black, bevel=0.012)
        for k in range(10):
            b.lit(mk.box("Zone", (0.13, 0.03, 0.44), (x, -0.99, 0.98 + k * 0.62), mat=pk.glow("Det_Zone", (90, 255, 140), 2.2)))
        b.box("Bumper", (s * 1.93, -0.8, 1.2), (s * 1.955, 0.8, 1.6), dark, bevel=0.01)
        b.add(pk.text("Brand", "KMD 33", 0.36, (s * 1.945, 0, 5.4), print_, rot=(90, 0, s * 90), depth=0.004))
    # The head: the crosspiece, the control unit in it.
    b.add(pk.rounded("Head", (3.9, 1.96, 0.66), (0, 0, 7.42), shell, r=0.12))
    b.box("Under", (-1.5, -0.8, 7.06), (1.5, 0.8, 7.1), inner)
    b.box("Fascia", (-1.6, -1.02, 7.2), (1.6, -0.96, 7.64), black, bevel=0.02)
    b.lit(mk.box("Status", (1.5, 0.03, 0.1), (-0.66, -1.03, 7.42), mat=pk.glow("Det_Status", (90, 255, 140), 3)))
    for k in range(3):
        for j in range(2):
            b.box("Key", (0.34 + k * 0.16, -1.04, 7.31 + j * 0.13), (0.45 + k * 0.16, -1.01, 7.4 + j * 0.13), inner)
    b.lit(pk.text("Readout", "00", 0.3, (1.2, -1.028, 7.42), pk.glow("Det_Readout", (255, 170, 60), 2.5), depth=0.008))
    b.add(pk.rounded("Hump", (1.5, 1.1, 0.34), (0, 0.1, 7.86), dark, r=0.08))
    b.add(mk.cylinder("SirenBase", 0.17, 0.08, (0, 0.1, 8.06), mat=shell, verts=16), mk.lathe("Siren", [(0.14, 0.0), (0.14, 0.12), (0.09, 0.19), (0.0, 0.2)], (0, 0.1, 8.09), mat=yellow, segments=14))
    return b.done()


@prop("XRayScanner", pivot="bottom", material="SmoothPlastic", collide=True, texture=1024, set="Agency", exact=True, normal=256)
def xray_scanner():
    """The lobby's baggage X-ray. It was a bare hood on a table: now a panelled machine with vents, a hatch, an emergency stop
    and the radiation sign, lead curtains with a case half way through them, steel roller tables, trays with a watch and keys
    in the top one, and the guard's screen showing what is inside a bag."""
    b = Build()
    shell, base = pk.plastic("Xray_Plastic", (196, 199, 203)), pk.plastic("XrayPanel_Plastic", (70, 78, 92))
    dark = pk.metal("Xray_Iron", (30, 31, 35), (40, 41, 46), rough=0.5, metallic=0.5)
    alu, roller = steel("Xray_Alu", 142), steel("Xray_Chrome", 176, 0.2)
    belt, curtain = pk.rubber("Xray_Rubber"), mk.noisy("Xray_Leather", srgb(22, 22, 26), srgb(36, 36, 41), roughness=0.75)
    tray, tray_in = pk.plastic("XrayTray_Plastic", (92, 104, 122)), pk.plastic("XrayTrayIn_Plastic", (70, 80, 96))
    yellow, black = ink("XrayWarn_Plastic", (232, 186, 34), 0.5), ink("Xray_Print", (18, 18, 20), 0.6)
    red, brown = pk.plastic("Xray_Red", (196, 28, 30)), mk.noisy("XrayCase_Leather", srgb(84, 50, 30), srgb(108, 68, 42), roughness=0.5)
    brass = pk.metal("Xray_Brass", (176, 142, 78), (200, 166, 96), rough=0.3, metallic=0.9)
    # The machine: a hood with its corners rounded over a dark skirt, a shadow line between, corner posts.
    b.add(pk.rounded("Hood", (3.3, 3.6, 2.5), (0, 0, 3.4), shell, r=0.26))
    b.box("Shadow", (-1.58, -1.7, 2.06), (1.58, 1.7, 2.16), black)
    b.box("Skirt", (-1.6, -1.74, 0.22), (1.6, 1.74, 2.08), base, bevel=0.03)
    b.box("Kick", (-1.48, -1.6, 0.0), (1.48, 1.6, 0.24), black)
    for s in (-1, 1):
        x = s * 1.6
        for y0, y1 in ((-1.62, -0.04), (0.04, 1.62)):
            b.box("SidePanel", (x, y0, 0.34), (x + s * 0.03, y1, 1.96), base, bevel=0.02)
            b.add(studs("PanelScrew", [(x + s * 0.03, y, z) for y in (y0 + 0.12, y1 - 0.12) for z in (0.46, 1.84)], 0.035, 0.014, alu, facing=(s, 0, 0)))
        for k in range(6):
            b.box("Vent", (x + s * 0.025, 0.36, 0.66 + k * 0.13), (x + s * 0.045, 1.3, 0.72 + k * 0.13), black)
        b.box("HoodBand", (s * 1.64, -1.5, 3.0), (s * 1.665, 1.5, 3.1), base)
        b.box("HoodBand", (s * 1.64, -1.5, 3.14), (s * 1.665, 1.5, 3.18), yellow)
        b.words("Brand", "BUREAU SECURITY", 0.27, (s * 1.655, 0, 3.52), base, rot=(90, 0, s * 90))
    # The mouths: a steel lip, the lead curtain parted round a case.
    for s in (-1, 1):
        y = s * 1.8
        b.add(pk.frame("Mouth", 2.5, 1.84, 0.13, 0.12, (0, y, 3.42), alu))
        b.box("MouthDark", (-1.14, y - 0.02, 2.62), (1.14, y + 0.02, 4.24), black)
        for k in range(9):
            x = -1.0 + k * 0.25
            short = 0.62 if s < 0 and 2 <= k <= 6 else 0.0
            b.add(mk.box("Curtain", (0.235, 0.03, 1.56 - short), (x, y + s * (0.05 + 0.02 * (k % 2)), 4.2 - (1.56 - short) / 2), rot=(s * (short * -18), 0, 0), mat=curtain))
    # The bed: alu channels, the belt, rollers out to each end on braced legs.
    b.box("Bed", (-1.12, -4.8, 2.2), (1.12, 4.8, 2.46), base, bevel=0.03)
    b.box("Belt", (-0.98, -2.5, 2.46), (0.98, 2.5, 2.57), belt)
    for s in (-1, 1):
        b.box("Channel", (s * 1.06, -4.8, 2.3), (s * 1.24, 4.8, 2.72), alu, bevel=0.03)
        b.box("Stop", (-1.1, s * 4.7, 2.5), (1.1, s * 4.8, 2.86), alu, bevel=0.03)
        for k in range(8):
            b.add(mk.cylinder("Roller", 0.09, 2.06, (0, s * (2.66 + k * 0.265), 2.55), rot=(0, 90, 0), mat=roller, verts=10))
        for x in (-1.0, 1.0):
            b.box("Leg", (x - 0.09, s * 4.3 - 0.09, 0.08), (x + 0.09, s * 4.3 + 0.09, 2.24), alu, bevel=0.02)
            b.add(mk.cylinder("LegFoot", 0.17, 0.09, (x, s * 4.3, 0.045), mat=belt, verts=12))
        b.box("LegBrace", (-1.0, s * 4.3 - 0.05, 0.7), (1.0, s * 4.3 + 0.05, 0.84), alu)
    # The entrance's face: the sign of radiation, a stop button, the lamp bar over it.
    y = -1.82
    b.shape("Sign", [(-0.3, -0.22), (0.3, -0.22), (0.0, 0.3)], 0.02, (-1.32, y - 0.004, 4.2), yellow)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        pts = [(0.03 * math.cos(a - 0.5), 0.03 * math.sin(a - 0.5)), (0.12 * math.cos(a - 0.5), 0.12 * math.sin(a - 0.5)), (0.13 * math.cos(a), 0.13 * math.sin(a)),
               (0.12 * math.cos(a + 0.5), 0.12 * math.sin(a + 0.5)), (0.03 * math.cos(a + 0.5), 0.03 * math.sin(a + 0.5))]
        b.shape("SignLeaf", pts, 0.01, (-1.32, y - 0.02, 4.14), black)
    for at in ((1.42, y + 0.02, 2.96), (1.42, -y - 0.02, 2.96)):
        s = 1 if at[1] < 0 else -1
        b.add(mk.box("StopPlate", (0.34, 0.04, 0.34), at, mat=yellow, bevel=0.012), mk.cylinder("Stop", 0.11, 0.1, (at[0], at[1] - s * 0.06, at[2]), rot=(90, 0, 0), mat=red, verts=16))
    b.lit(mk.box("Beacon", (1.1, 0.06, 0.12), (0, y - 0.03, 4.5), mat=pk.glow("Xray_Warn", (255, 190, 60), 3)))
    b.box("BeaconHousing", (-0.62, y - 0.02, 4.4), (0.62, y + 0.1, 4.6), black, bevel=0.02)
    # A case going in, tags on its handle.
    cy = -2.22
    b.add(pk.rounded("Case", (1.16, 1.5, 0.42), (0, cy, 2.86), brown, r=0.06))
    b.box("CaseSeam", (-0.59, cy - 0.76, 2.85), (0.59, cy + 0.76, 2.875), black)
    b.add(pk.sweep("CaseHandle", [(-0.2, cy - 0.75, 2.86), (-0.17, cy - 0.88, 2.87), (0.17, cy - 0.88, 2.87), (0.2, cy - 0.75, 2.86)], 0.03, brown, sides=6))
    for x in (-0.38, 0.38):
        b.box("CaseLock", (x - 0.07, cy - 0.775, 2.8), (x + 0.07, cy - 0.745, 2.94), brass, bevel=0.01)
    # Trays waiting, nested, a watch, keys and coins in the top one.
    ty = -4.0
    for k in range(3):
        z = 2.66 + k * 0.1
        b.add(mk.box("Tray", (1.74, 1.12, 0.06), (0, ty, z), mat=tray_in))
    z = 2.86
    for dx, dy, w, d in ((0, -0.58, 1.86, 0.06), (0, 0.58, 1.86, 0.06), (-0.9, 0, 0.06, 1.22), (0.9, 0, 0.06, 1.22)):
        b.add(mk.box("TrayWall", (w, d, 0.36), (dx, ty + dy, z), mat=tray, bevel=0.02))
        b.add(mk.box("TrayLip", (w + 0.05, d + 0.05, 0.04), (dx, ty + dy, z + 0.19), mat=tray))
    b.add(mk.torus("Watch", 0.16, 0.035, (-0.45, ty + 0.1, 2.93), mat=black, major_segments=16, minor_segments=5), mk.cylinder("WatchFace", 0.09, 0.05, (-0.45, ty - 0.06, 2.95), mat=brass, verts=12),
          mk.torus("KeyRing", 0.1, 0.014, (0.3, ty + 0.06, 2.9), mat=roller, major_segments=14, minor_segments=4),
          mk.box("Key", (0.24, 0.07, 0.02), (0.5, ty + 0.02, 2.9), rot=(0, 0, 18), mat=brass), mk.box("Key", (0.24, 0.07, 0.02), (0.44, ty - 0.1, 2.91), rot=(0, 0, -34), mat=roller))
    b.add([mk.cylinder("Coin", 0.05, 0.015, (0.02 + k * 0.09, ty - 0.24 + (k % 2) * 0.1, 2.9), mat=brass, verts=10) for k in range(4)])
    # The guard's screen on its arm: a bag seen through, a gun in blue, a bottle in orange.
    sx, sy, sz = 1.98, -3.1, 4.72
    b.add(pk.sweep("Arm", [(1.2, -3.0, 2.5), (1.62, -3.0, 2.76), (1.9, -3.0, 3.3), (1.96, -3.0, 4.6)], 0.075, alu, sides=8))
    b.add(pk.rounded("Monitor", (1.44, 0.12, 1.04), (sx, sy, sz), dark, r=0.035), pk.rounded("MonitorBack", (0.8, 0.14, 0.6), (sx, sy + 0.1, sz), dark, r=0.04))
    f = sy - 0.066
    b.lit(mk.box("Picture", (1.3, 0.01, 0.86), (sx, f, sz + 0.03), mat=pk.glow("Xray_Picture", (150, 190, 220), 1.4)))
    seen = pk.glow("Xray_Orange", (240, 150, 60), 1.6)
    metal_ = pk.glow("Xray_Blue", (30, 60, 150), 1.4)
    b.lit(mk.extrude_shape("SeenCase", round_rect(0.96, 0.6, 0.08), 0.01, (sx, f - 0.008, sz), rot=(90, 0, 0), mat=pk.glow("Xray_CaseGlow", (226, 190, 130), 1.4)),
          mk.extrude_shape("SeenGun", [(-0.26, 0.1), (0.24, 0.1), (0.24, 0.02), (-0.06, 0.02), (-0.1, -0.16), (-0.22, -0.16), (-0.18, 0.0), (-0.26, 0.02)], 0.01, (sx - 0.12, f - 0.016, sz + 0.08),
                           rot=(90, 14, 0), mat=metal_),
          mk.box("SeenBottle", (0.12, 0.01, 0.34), (sx + 0.32, f - 0.016, sz - 0.04), mat=seen), mk.box("SeenBook", (0.3, 0.01, 0.16), (sx - 0.16, f - 0.016, sz - 0.18), mat=seen))
    b.box("Shelf", (1.46, -3.62, 3.3), (2.16, -2.5, 3.36), alu, bevel=0.015)
    b.box("Keys", (1.5, -3.5, 3.36), (2.02, -2.62, 3.41), dark, bevel=0.012)
    for i in range(3):
        for j in range(7):
            m = red if (i, j) == (0, 6) else yellow if (i, j) == (1, 6) else shell
            b.box("KeyTop", (1.55 + i * 0.15, -3.44 + j * 0.115, 3.41), (1.66 + i * 0.15, -3.36 + j * 0.115, 3.425), m)
    return b.done()


# The offices ------------------------------------------------------------------------------------------


@prop("StaffLockers", pivot="bottom", material="Metal", collide=True, texture=1024, set="Agency", exact=True, normal=256)
def staff_lockers():
    """The changing room's lockers. They were five dark stripes: now navy enamel doors in a grey frame, each pressed with a
    panel, louvres that are cut in, hinges, a number, a recessed latch, a name card; a padlock here, a sticker and a scarf's
    end there, so no two are the same."""
    b, rng = Build(), random.Random(5)
    frame_, door = pk.plastic("SLock_Enamel", (84, 90, 100)), pk.plastic("SLockDoor_Enamel", (52, 66, 92))
    press, dark = pk.plastic("SLockPress_Enamel", (58, 74, 102)), ink("SLock_Dark", (10, 11, 14), 0.8)
    bright, black = steel("SLock_Chrome", 160, 0.25), pk.plastic("SLock_Plastic", (22, 23, 26))
    white, card = ink("SLock_Print", (226, 228, 230), 0.6), ink("SLock_Card", (232, 226, 208), 0.8)
    brass, red = pk.metal("SLock_Brass", (182, 146, 76), (204, 170, 98), rough=0.3, metallic=0.9), pk.plastic("SLock_Red", (170, 34, 38))
    wool, typed = mk.noisy("SLock_Scarf", srgb(120, 32, 38), srgb(146, 46, 50), roughness=0.9), ink("SLock_Ink", (30, 30, 36), 0.8)
    f = -1.2
    b.box("Carcass", (-2.96, f + 0.05, 0.36), (2.96, 1.3, 6.5), frame_)
    b.box("Kick", (-2.86, f + 0.14, 0), (2.86, 1.24, 0.36), dark)
    b.box("Base", (-3.0, f - 0.02, 0.3), (3.0, 1.3, 0.44), frame_, bevel=0.02)
    b.add(sk.wedge("SlopeTop", [(-1.3, 6.5), (1.32, 6.5), (1.32, 6.8), (-1.3, 6.56)], 6.0, 0.0, frame_, bevel=0.02))
    b.box("Inside", (-2.9, f + 0.03, 0.44), (2.9, f + 0.06, 6.48), dark)
    for k in range(6):
        x = -2.95 + k * 1.18
        b.box("Stile", (x - 0.035, f - 0.0, 0.44), (x + 0.035, f + 0.06, 6.5), frame_)
    for k in range(5):
        x = -2.36 + k * 1.18
        w = 1.07
        b.box("Door", (x - w / 2, f - 0.05, 0.48), (x + w / 2, f, 6.46), door, bevel=0.016)
        b.box("Press", (x - w / 2 + 0.12, f - 0.072, 1.72), (x + w / 2 - 0.12, f - 0.04, 5.1), press, bevel=0.024)
        for z0 in (0.78, 5.62):
            for j in range(5):
                zz = z0 + j * 0.13
                b.box("Cut", (x - 0.3, f - 0.054, zz), (x + 0.3, f - 0.045, zz + 0.07), dark)
                b.add(mk.box("Louvre", (0.62, 0.05, 0.03), (x, f - 0.07, zz + 0.075), rot=(34, 0, 0), mat=press))
        for z in (1.1, 3.4, 5.7):
            b.add(mk.cylinder("Hinge", 0.035, 0.3, (x - w / 2 - 0.012, f - 0.045, z), mat=bright, verts=8))
        # number, card, latch
        b.words("Number", f"{k + 11}", 0.34, (x, f - 0.078, 4.78), white)
        b.box("CardFrame", (x - 0.31, f - 0.092, 4.22), (x + 0.31, f - 0.07, 4.5), bright, bevel=0.01)
        b.box("Card", (x - 0.26, f - 0.1, 4.26), (x + 0.26, f - 0.09, 4.46), card)
        b.box("Typed", (x - 0.2, f - 0.104, 4.34), (x + 0.02 + rng.uniform(0, 0.16), f - 0.098, 4.38), typed)
        lx = x + 0.27
        b.box("LatchPlate", (lx - 0.13, f - 0.1, 3.1), (lx + 0.13, f - 0.065, 3.84), bright, bevel=0.02)
        b.box("LatchWell", (lx - 0.08, f - 0.106, 3.16), (lx + 0.08, f - 0.096, 3.5), dark)
        b.box("LatchPull", (lx - 0.07, f - 0.14, 3.42), (lx + 0.07, f - 0.09, 3.5), black, bevel=0.012)
        if k in (1, 3):
            b.add(mk.torus("Shackle", 0.075, 0.018, (lx, f - 0.13, 3.62), rot=(90, 0, 0), mat=bright, major_segments=14, minor_segments=5),
                  mk.box("Padlock", (0.2, 0.07, 0.18), (lx, f - 0.14, 3.51), mat=brass, bevel=0.02))
        else:
            b.add(mk.cylinder("KeyHole", 0.055, 0.02, (lx, f - 0.105, 3.68), rot=(90, 0, 0), mat=brass, verts=12), mk.box("KeySlot", (0.016, 0.01, 0.06), (lx, f - 0.118, 3.68), mat=dark))
    # What people did to them: a sticker, a parking ticket, the scarf shut in a door.
    b.add(mk.cylinder("Sticker", 0.2, 0.01, (0.0 - 0.12, f - 0.078, 2.3), rot=(90, 0, 0), mat=red, verts=20), mk.cylinder("StickerEye", 0.1, 0.01, (-0.12, f - 0.084, 2.3), rot=(90, 0, 0), mat=white, verts=16))
    b.add(mk.box("Memo", (0.4, 0.008, 0.52), (-2.44, f - 0.08, 2.5), rot=(0, 4, 0), mat=card))
    for j in range(4):
        b.add(mk.box("MemoInk", (0.28 - 0.06 * (j % 2), 0.005, 0.02), (-2.44, f - 0.086, 2.64 - j * 0.09), rot=(0, 4, 0), mat=typed))
    b.add(mk.box("Scarf", (0.2, 0.05, 0.62), (1.18 + 0.55, f - 0.085, 0.9), rot=(0, 5, 0), mat=wool, bevel=0.02))
    for j in range(4):
        b.add(mk.box("Fringe", (0.03, 0.03, 0.12), (1.66 + j * 0.05, f - 0.085, 0.55), mat=wool))
    return b.done()


@prop("Photocopier", pivot="bottom", material="SmoothPlastic", collide=True, texture=512, set="Agency", exact=True, normal=256)
def photocopier():
    """The office copier. It was a white crate with a lid: now the machine everyone has fought with, its paper drawers with
    grips and size cards, the dark bay where copies land, the glass bed's head over it on a waist, the feeder on its hinges
    with a stack going in, the tilted panel with its lit buttons and the sorter's trays at the side."""
    b, rng = Build(), random.Random(6)
    shell, mid = pk.plastic("Copier_Plastic", (222, 222, 216)), pk.plastic("CopierMid_Plastic", (166, 170, 174))
    dark, black = pk.plastic("CopierDark_Plastic", (52, 55, 62)), ink("CopierBlack_Plastic", (14, 14, 17), 0.5)
    paper, blue = ink("Copier_Paper", (242, 240, 232), 0.9), pk.plastic("CopierBlue_Plastic", (44, 92, 150))
    green, tyre = pk.plastic("CopierGreen_Plastic", (60, 160, 96)), pk.rubber("Copier_Tyre")
    print_ = ink("Copier_Ink", (60, 62, 70), 0.8)
    x0, x1, f, r = -2.3, 1.3, -1.2, 1.2
    b.box("Plinth", (x0 + 0.1, f + 0.12, 0.1), (x1 - 0.1, r - 0.1, 0.24), black)
    b.add(pk.rounded("Base", (3.6, 2.34, 1.72), ((x0 + x1) / 2, 0.02, 1.08), shell, r=0.05))
    for sx in (x0 + 0.25, x1 - 0.25):
        for y in (-0.92, 0.94):
            b.add(mk.cylinder("Castor", 0.1, 0.09, (sx, y, 0.1), rot=(0, 90, 0), mat=tyre, verts=12))
    for k in range(3):
        z = 0.54 + k * 0.54
        b.box("Drawer", (x0 + 0.08, f - 0.03, z - 0.245), (x1 - 0.08, f + 0.02, z + 0.245), shell, bevel=0.02)
        b.box("Grip", (-0.95, f - 0.036, z + 0.05), (-0.05, f - 0.02, z + 0.19), black)
        b.box("GripLip", (-0.97, f - 0.07, z + 0.17), (-0.03, f - 0.02, z + 0.21), mid, bevel=0.012)
        b.box("SizeCard", (0.62, f - 0.04, z - 0.03), (1.0, f - 0.025, z + 0.15), blue)
        b.words("Size", ("A3", "A4", "B5")[k], 0.17, (0.81, f - 0.044, z + 0.06), paper)
        b.box("Gauge", (x1 - 0.2, f - 0.036, z - 0.12), (x1 - 0.15, f - 0.02, z + 0.1), green if k else black)
    # The bay where copies land: open at the front and left, its waist at the back.
    b.box("BayFloor", (x0, f, 1.94), (x1, r, 2.0), mid, bevel=0.012)
    b.box("Waist", (x0 + 0.02, 0.5, 1.98), (x1, r - 0.02, 2.56), dark)
    b.box("WaistR", (0.62, f + 0.04, 1.98), (x1, r - 0.02, 2.56), shell, bevel=0.03)
    b.add(sk.wedge("BayTray", [(-1.1, 2.0), (0.5, 2.0), (0.5, 2.16), (-1.1, 2.04)], 2.5, -0.84, dark))
    for k in range(4):
        b.add(mk.box("Copy", (1.7, 1.2, 0.014), (-0.8 + rng.uniform(-0.04, 0.04), -0.36, 2.16 + k * 0.016), rot=(4, 0, rng.uniform(-3, 3)), mat=paper))
    for j in range(5):
        b.add(mk.box("CopyInk", (1.2 - 0.2 * (j % 2), 0.05, 0.004), (-0.82, -0.72 + j * 0.16, 2.215 + j * 0.011), rot=(4, 0, 0), mat=print_))
    b.box("WaistDoor", (0.7, f + 0.015, 2.04), (x1 - 0.06, f + 0.05, 2.5), mid, bevel=0.015)
    # The scanner's head, the feeder on it.
    b.add(pk.rounded("Head", (3.66, 2.44, 0.38), ((x0 + x1) / 2, -0.01, 2.75), shell, r=0.06))
    b.box("HeadLine", (x0 - 0.035, f - 0.036, 2.71), (x1 + 0.035, r + 0.02, 2.745), dark)
    b.add(pk.rounded("Lid", (2.9, 2.0, 0.16), (-0.8, 0.14, 3.02), mid, r=0.04))
    b.add(pk.rounded("Feeder", (1.2, 1.94, 0.42), (-1.62, 0.14, 3.26), shell, r=0.09))
    b.box("FeederSlot", (-1.05, -0.62, 3.2), (-1.0, 0.9, 3.34), black)
    b.box("FeederLatch", (-1.86, -0.85, 3.2), (-1.4, -0.81, 3.32), dark, bevel=0.012)
    tray = mk.box("FeedTray", (1.7, 1.6, 0.06), (-0.2, 0.14, 3.36), rot=(0, -12, 0), mat=shell, bevel=0.02)
    b.add(tray)
    for k in range(5):
        b.add(mk.box("Original", (1.5, 1.1, 0.014), (-0.24, 0.14, 3.405 + k * 0.017), rot=(0, -12, rng.uniform(-1.5, 1.5)), mat=paper))
    for y in (-0.5, 0.78):
        b.add(mk.box("Guide", (0.7, 0.05, 0.12), (-0.3, y, 3.42), rot=(0, -12, 0), mat=dark))
    for x in (-1.7, 0.1):
        b.add(mk.cylinder("Hinge", 0.08, 0.4, (x, 1.12, 3.0), rot=(0, 90, 0), mat=dark, verts=10))
    # The panel, leaning to whoever stands there.
    px, py, pz = 0.72, -1.02, 3.03
    base = len(b.parts)
    b.add(pk.rounded("Panel", (1.16, 0.52, 0.1), (px, py, pz), dark, r=0.03))
    b.box("PanelFace", (px - 0.52, py - 0.2, pz + 0.048), (px + 0.52, py + 0.2, pz + 0.056), black)
    for i in range(3):
        for j in range(4):
            b.add(mk.box("Key", (0.07, 0.07, 0.02), (px + 0.2 + i * 0.1, py + 0.14 - j * 0.095, pz + 0.062), mat=mid))
    b.add(mk.cylinder("Start", 0.055, 0.03, (px + 0.47, py - 0.1, pz + 0.065), mat=green, verts=12))
    lit = mk.box("Screen", (0.58, 0.34, 0.012), (px - 0.2, py, pz + 0.06), mat=pk.glow("Copier_Screen", (120, 220, 170), 2))
    sk.tilt_about(b.parts[base:] + [lit], (px, py + 0.2, pz), -24)
    for part in b.parts[base:] + [lit]:
        part.location.z += 0.06
    b.lit(lit)
    b.box("PanelNeck", (px - 0.3, py + 0.02, 2.9), (px + 0.3, py + 0.3, 3.04), dark)
    # The sorter at the side: three trays with paper.
    b.box("SorterPost", (x1, -0.7, 0.5), (x1 + 0.12, 0.9, 2.5), mid, bevel=0.02)
    for k in range(3):
        z = 1.0 + k * 0.52
        b.add(mk.box("SortTray", (1.2, 1.5, 0.05), (x1 + 0.6, 0.1, z), rot=(0, -8, 0), mat=dark, bevel=0.012), mk.box("SortEnd", (0.05, 1.5, 0.1), (x1 + 1.17, 0.1, z + 0.12), mat=dark))
        for j in range((3, 1, 5)[k]):
            b.add(mk.box("Sorted", (0.95, 1.25, 0.014), (x1 + 0.6, 0.1 + rng.uniform(-0.02, 0.02), z + 0.04 + j * 0.017), rot=(0, -8, 0), mat=paper))
    for k in range(6):
        b.box("Vent", (x0 - 0.012, -0.5, 0.7 + k * 0.12), (x0 + 0.01, 0.6, 0.76 + k * 0.12), dark)
    return b.done()


def _coat(b, coat, dark, lining, button):
    """A trench coat on its hanger, front to -Y, its shoulders at the origin: cloth lofted through rings whose folds deepen
    to the hem, open sleeves with straps, a storm flap, wide lapels, a belt tied and hanging."""
    n = 40
    rings = []
    for z, rx, ry, fold in ((0.02, 0.2, 0.13, 0), (-0.07, 0.42, 0.18, 0), (-0.2, 0.62, 0.22, 0), (-0.5, 0.62, 0.24, 0.006), (-1.0, 0.57, 0.23, 0.012), (-1.55, 0.5, 0.21, 0.02), (-1.75, 0.51, 0.215, 0.026),
                            (-2.3, 0.57, 0.25, 0.04), (-2.9, 0.63, 0.29, 0.055), (-3.45, 0.68, 0.32, 0.07)):
        ring = []
        for k in range(n):
            a = math.tau * k / n
            wave = 1 + fold * (math.sin(a * 7 + 0.6) + 0.6 * math.sin(a * 11 + 2.0)) / 0.32
            ring.append((rx * math.cos(a) * wave, ry * math.sin(a) * wave, z + 0.02 * math.sin(a * 3) * fold * 10))
        rings.append(ring)
    out = [ring_mesh("Coat", rings, coat, close=True)]
    # the front edge, one side over the other, and the vent's shadow
    front = [(0.05, -0.25, -0.5), (0.07, -0.245, -1.0), (0.09, -0.225, -1.6), (0.1, -0.25, -2.3), (0.12, -0.3, -2.9), (0.13, -0.335, -3.44)]
    out.append(pk.sweep("FrontEdge", front, 0.02, dark, sides=5))
    for s in (-1, 1):
        out.append(mk.extrude_shape("Lapel", [(0.0, 0.0), (s * 0.18, 0.06), (s * 0.36, -0.22), (s * 0.24, -0.34), (s * 0.31, -0.44), (s * 0.06, -0.98)] if s > 0 else
                                    [(s * 0.06, -0.98), (s * 0.31, -0.44), (s * 0.24, -0.34), (s * 0.36, -0.22), (s * 0.18, 0.06), (0.0, 0.0)], 0.035, (s * 0.02, -0.245, -0.06),
                                    rot=(90 - 4, 0, 0), mat=dark, bevel=0.012))
        # sleeves hang a little bent, heavy at the cuff
        arm = [(s * 0.5, 0.0, -0.17), (s * 0.68, -0.01, -0.42), (s * 0.73, -0.02, -0.95), (s * 0.75, -0.06, -1.5), (s * 0.74, -0.13, -2.05)]
        out.append(pk.sweep("Sleeve", arm, [0.13, 0.175, 0.16, 0.155, 0.165], coat, sides=14))
        out.append(pk.sweep("Cuff", [(s * 0.742, -0.12, -1.94), (s * 0.738, -0.142, -2.13)], [0.178, 0.182], dark, sides=14))
        out.append(mk.torus("CuffStrap", 0.17, 0.02, (s * 0.746, -0.09, -1.72), rot=(12, 0, 0), mat=dark, major_segments=14, minor_segments=4))
        out.append(mk.box("Epaulette", (0.34, 0.13, 0.03), (s * 0.45, -0.02, -0.1), rot=(0, s * 24, 0), mat=dark, bevel=0.012))
        out.append(mk.sphere("Button", 0.03, (s * 0.34, -0.03, -0.03), mat=button, segments=8, rings=5))
        out.append(mk.box("Pocket", (0.05, 0.03, 0.36), (s * 0.36, -0.235, -2.2), rot=(6, s * -16, 0), mat=dark, bevel=0.012))
        for k in range(3):
            out.append(mk.sphere("Button", 0.042, (s * 0.15 + 0.03, -0.262 + 0.012 * k, -1.02 - k * 0.32 - (0.34 if k == 2 else 0)), scale=(1, 0.5, 1), mat=button, segments=10, rings=6))
    out.append(mk.extrude_shape("StormFlap", [(-0.5, 0.0), (-0.1, 0.0), (-0.12, -0.52), (-0.3, -0.62), (-0.5, -0.5)], 0.03, (0, -0.215, -0.3), rot=(90, 0, 0), mat=coat, bevel=0.012))
    # the collar stood up at the back
    collar = [[(rx * math.cos(a), ry * math.sin(a), z) for a in (math.tau * k / 20 for k in range(20))] for z, rx, ry in ((-0.06, 0.24, 0.17), (0.08, 0.2, 0.15), (0.17, 0.22, 0.17), (0.08, 0.29, 0.22))]
    out.append(ring_mesh("Collar", collar, dark))
    out.append(mk.cylinder("CollarInside", 0.15, 0.02, (0, 0, 0.1), mat=lining, verts=16))
    # the belt: round the waist, tied, its two ends hanging
    out.append(ring_mesh("Belt", [[(rx * math.cos(math.tau * k / 24), ry * math.sin(math.tau * k / 24), z) for k in range(24)] for z, rx, ry in ((-1.71, 0.52, 0.225), (-1.7, 0.545, 0.25), (-1.58, 0.54, 0.248), (-1.57, 0.51, 0.22))], dark))
    out += [mk.box("Knot", (0.16, 0.09, 0.15), (0.0, -0.27, -1.64), rot=(0, 12, 0), mat=dark, bevel=0.035, segments=2),
            pk.sweep("BeltEnd", [(0.04, -0.29, -1.7), (0.12, -0.3, -1.95), (0.1, -0.3, -2.3)], 0.045, dark, sides=5), pk.sweep("BeltEnd", [(-0.04, -0.29, -1.7), (-0.1, -0.31, -1.9), (-0.13, -0.3, -2.12)], 0.045, dark, sides=5)]
    out.append(pk.sweep("Loop", [(0.0, 0.06, 0.1), (0.0, 0.05, 0.26), (0.0, 0.0, 0.29)], 0.016, dark, sides=5))
    return out


@prop("CoatStand", pivot="bottom", material="Wood", collide=True, texture=512, set="Agency", exact=True, normal=512)
def coat_stand():
    """The coat stand. The coat was a plank with pipes for arms: now a trench coat that hangs, with folds, sleeves, lapels and
    a tied belt, on a bentwood stand of steamed hooks and curled feet, with a pinched felt hat and a rolled umbrella in the ring."""
    b = Build()
    wood = mk.wood("Coat_Wood", srgb(98, 60, 36), srgb(58, 34, 20), scale=6)
    coat, dark = mk.noisy("Coat_Coat", srgb(142, 116, 78), srgb(160, 134, 94), roughness=0.85), mk.noisy("CoatTrim_Coat", srgb(116, 92, 60), srgb(132, 108, 74), roughness=0.85)
    lining, button = ink("CoatLining_Cloth", (74, 40, 36), 0.8), pk.plastic("Coat_Button", (44, 30, 20))
    felt, band = mk.noisy("Coat_Hat", srgb(46, 46, 52), srgb(60, 60, 66), roughness=0.9), ink("CoatBand_Cloth", (16, 16, 20), 0.6)
    brolly, brass = mk.noisy("Coat_Umbrella", srgb(20, 24, 36), srgb(32, 36, 50), roughness=0.6), pk.metal("Coat_Brass", (176, 142, 78), (200, 166, 96), rough=0.3, metallic=0.9)
    b.add(mk.lathe("Pole", [(0.0, 0.5), (0.1, 0.52), (0.115, 0.7), (0.085, 0.95), (0.08, 3.0), (0.075, 5.6), (0.1, 5.75), (0.1, 5.9), (0.06, 6.02), (0.05, 6.1), (0.1, 6.2), (0.1, 6.3), (0.0, 6.38)], mat=wood, segments=14))
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        c, s = math.cos(a), math.sin(a)

        def at(r, z):
            return (c * r, s * r, z)

        b.add(pk.sweep("Leg", [at(0.08, 1.35), at(0.16, 1.1), at(0.42, 0.72), at(0.66, 0.38), at(0.8, 0.12), at(0.87, 0.05)], [0.05, 0.058, 0.058, 0.056, 0.05, 0.05], wood, sides=8))
        b.add(pk.sweep("Hook", [at(0.05, 5.3), at(0.14, 5.4), at(0.34, 5.5), at(0.52, 5.68), at(0.58, 5.9), at(0.5, 6.02)], [0.04, 0.042, 0.042, 0.04, 0.036, 0.04], wood, sides=8))
        b.add(pk.sweep("HookUp", [at(0.06, 5.75), at(0.2, 5.86), at(0.34, 6.05), at(0.32, 6.2)], [0.034, 0.034, 0.032, 0.036], wood, sides=8))
    b.add(mk.torus("Ring", 0.5, 0.034, (0, 0, 0.64), mat=wood, major_segments=28, minor_segments=7))
    # The coat on the front hook.
    pieces = _coat(b, coat, dark, lining, button)
    a = -math.pi / 4
    turn = math.pi / 4
    for o in pieces:
        x, y, z = o.location
        x, y = x * 0.88, y * 0.88 - 0.1
        o.scale = tuple(v * 0.88 for v in o.scale)
        z *= 0.94
        o.location = (0.2 * math.cos(a) + x * math.cos(turn) - y * math.sin(turn), 0.2 * math.sin(a) + x * math.sin(turn) + y * math.cos(turn), 5.42 + z)
        if o.rotation_mode == "QUATERNION":
            o.rotation_mode = "XYZ"
        o.rotation_euler[2] += turn
    b.add(pieces)
    # The hat, tipped on the back left hook: a pinched crown, a brim turned down in front.
    m = 28
    crown = []
    for z, rx, ry, dent in ((0.0, 0.27, 0.32, 0), (0.12, 0.262, 0.31, 0), (0.24, 0.235, 0.285, 0.12), (0.31, 0.19, 0.24, 0.3), (0.325, 0.1, 0.16, 0.2)):
        ring = []
        for k in range(m):
            t = math.tau * k / m
            squeeze = 1 - dent * max(0.0, -math.sin(t)) * abs(math.cos(t)) * 1.6
            ring.append((rx * math.cos(t) * squeeze, ry * math.sin(t), z - (0.05 if z > 0.3 and abs(math.cos(t)) < 0.5 else 0)))
        crown.append(ring)
    brim = []
    for r, z in ((0.99, 0.0), (1.35, 0.0), (1.62, 0.03), (1.66, 0.05), (1.6, 0.015), (0.99, -0.03)):
        brim.append([(0.27 * r * math.cos(math.tau * k / m), 0.32 * r * math.sin(math.tau * k / m),
                      z + (0.06 * (r - 1) * (2 * abs(math.cos(math.tau * k / m)) ** 2 - 1.1 * max(0, -math.sin(math.tau * k / m))) if r > 1 else 0)) for k in range(m)])
    hat = [ring_mesh("HatCrown", crown, felt, close=True), ring_mesh("HatBrim", brim, felt),
           ring_mesh("HatBand", [[(0.276 * math.cos(math.tau * k / m), 0.327 * math.sin(math.tau * k / m), z) for k in range(m)] for z in (0.01, 0.09)], band)]
    for o in hat:
        o.location = (-0.3, 0.3, 5.9)
        o.rotation_euler = (math.radians(20), math.radians(-18), math.radians(45))
    b.add(hat)
    # The umbrella through the ring, its folds wound round it, its handle a crook.
    ux, uy = 0.36, 0.34
    prof = [(0.03, 0.1), (0.05, 0.3), (0.1, 1.0), (0.13, 1.8), (0.12, 2.15), (0.04, 2.25)]
    rings = []
    for r, z in prof:
        rings.append([(ux + math.cos(t + z * 0.9) * r * (1 + 0.22 * math.cos(6 * t)), uy + math.sin(t + z * 0.9) * r * (1 + 0.22 * math.cos(6 * t)), z) for t in (math.tau * k / 24 for k in range(24))])
    b.add(ring_mesh("Umbrella", rings, brolly, close=True), mk.tube("Ferrule", (ux, uy, 0.02), (ux, uy, 0.12), 0.02, 0.03, mat=brass, verts=8),
          mk.torus("Strap", 0.135, 0.02, (ux, uy, 1.62), mat=band, major_segments=14, minor_segments=4),
          pk.sweep("Crook", [(ux, uy, 2.2), (ux, uy, 2.75), (ux + 0.03, uy, 2.88), (ux + 0.11, uy, 2.94), (ux + 0.19, uy, 2.88), (ux + 0.21, uy, 2.74)], 0.034, wood, sides=8),
          mk.cylinder("Collar", 0.05, 0.06, (ux, uy, 2.3), mat=brass, verts=10))
    return b.done()


@prop("WaterCooler", pivot="bottom", material="SmoothPlastic", collide=True, texture=512, set="Agency", exact=True, normal=256)
def water_cooler():
    """The water cooler. It was a white block with a jar on it: now a moulded cabinet with a grey front, an arched bay with two
    taps and a grated tray, a door for the cups below, a ribbed bottle with its grip and the water's line in it, and a tube
    of paper cups at the side with one hanging out."""
    b = Build()
    white, grey = pk.plastic("Cool_White", (226, 229, 230)), pk.plastic("Cool_Grey", (150, 158, 168))
    dark, chrome = pk.plastic("Cool_Dark", (38, 42, 48)), steel("Cool_Steel", 160, 0.22)
    water, air = mk.noisy("CoolWater_Plastic", srgb(70, 138, 196), srgb(88, 156, 210), roughness=0.08), mk.noisy("CoolAir_Plastic", srgb(146, 194, 224), srgb(164, 208, 232), roughness=0.08)
    red, blue = pk.plastic("Cool_Red", (206, 40, 40)), pk.plastic("Cool_Blue", (40, 104, 206))
    cup, print_ = ink("Cool_Paper", (240, 240, 234), 0.8), ink("Cool_Print", (52, 108, 170), 0.6)
    f = -0.6
    b.add(pk.rounded("Cabinet", (1.2, 1.16, 3.24), (0, 0.02, 1.74), white, r=0.13))
    b.add(pk.rounded("Front", (1.02, 0.1, 3.0), (0, f + 0.0, 1.74), grey, r=0.04))
    # the bay, round at the top
    arch = [(-0.38, -0.44), (0.38, -0.44), (0.38, 0.2)] + [(0.38 * math.cos(math.pi * k / 10), 0.2 + 0.3 * math.sin(math.pi * k / 10)) for k in range(1, 10)] + [(-0.38, 0.2)]
    b.shape("BayRim", [(x * 1.12, z * 1.08) for x, z in arch], 0.05, (0, f - 0.045, 2.5), white, bevel=0.012)
    b.shape("Bay", arch, 0.02, (0, f - 0.068, 2.5), dark)
    b.add(mk.box("TrayBox", (0.84, 0.3, 0.12), (0, f - 0.16, 2.0), mat=white, bevel=0.03, segments=2), mk.box("TrayWell", (0.72, 0.22, 0.02), (0, f - 0.17, 2.062), mat=dark))
    for k in range(7):
        b.add(mk.box("Grate", (0.03, 0.22, 0.02), (-0.3 + k * 0.1, f - 0.17, 2.072), mat=chrome))
    for s, m in ((-1, blue), (1, red)):
        x = s * 0.19
        b.add(mk.cylinder("TapStem", 0.05, 0.16, (x, f - 0.14, 2.66), rot=(90, 0, 0), mat=chrome, verts=12), mk.lathe("Tap", [(0.0, 0.0), (0.04, 0.0), (0.045, 0.12), (0.07, 0.14), (0.07, 0.26), (0.0, 0.28)], (x, f - 0.2, 2.48), mat=chrome, segments=12),
              mk.box("Lever", (0.11, 0.14, 0.05), (x, f - 0.235, 2.79), rot=(18, 0, 0), mat=m, bevel=0.018, segments=2))
    b.lit([mk.cylinder("Lamp", 0.03, 0.02, (s * 0.12, f - 0.056, 3.12), rot=(90, 0, 0), mat=pk.glow("Cool_Lamp", (80, 200, 120) if s < 0 else (255, 120, 60), 3), verts=10) for s in (-1, 1)])
    # the cupboard under it
    b.add(mk.box("Door", (0.84, 0.03, 1.3), (0, f - 0.055, 1.08), mat=white, bevel=0.03, segments=2), mk.box("DoorGrip", (0.3, 0.03, 0.06), (0, f - 0.075, 1.6), mat=dark, bevel=0.012),
          mk.lathe("Drop", [(0.0, -0.16), (0.09, -0.12), (0.115, -0.03), (0.08, 0.06), (0.02, 0.17), (0.0, 0.19)], (0, 0, 0), mat=print_, segments=14))
    drop = b.parts[-1]
    drop.location, drop.scale = (0, f - 0.072, 1.18), (1, 0.12, 1)
    for s in (-1, 1):
        for k in range(8):
            b.box("Vent", (s * 0.595, -0.3, 0.5 + k * 0.1), (s * 0.606, 0.36, 0.55 + k * 0.1), dark)
        for y in (-0.42, 0.46):
            b.add(mk.cylinder("Foot", 0.08, 0.14, (s * 0.44, y, 0.07), mat=dark, verts=10))
    # the bottle, upside down in its collar
    b.add(mk.lathe("Collar", [(0.0, 0.0), (0.5, 0.0), (0.5, 0.06), (0.42, 0.13), (0.27, 0.16), (0.0, 0.16)], (0, 0.02, 3.34), mat=grey, segments=24))
    b.add(mk.lathe("Water", [(0.16, 3.42), (0.18, 3.56), (0.34, 3.7), (0.5, 3.84), (0.52, 3.94), (0.49, 4.0), (0.52, 4.06), (0.52, 4.2), (0.49, 4.26), (0.52, 4.32), (0.52, 4.44)], (0, 0.02, 0), mat=water, segments=28, caps=False),
          mk.lathe("Air", [(0.52, 4.44), (0.52, 4.5), (0.49, 4.56), (0.52, 4.62), (0.52, 4.88), (0.48, 5.0), (0.36, 5.08), (0.3, 5.05), (0.0, 5.05)], (0, 0.02, 0), mat=air, segments=28))
    b.add(mk.torus("WaterLine", 0.522, 0.012, (0, 0.02, 4.44), mat=cup, major_segments=28, minor_segments=4))
    # the cups
    b.add(mk.cylinder("Tube", 0.125, 1.1, (-0.74, 0.1, 2.5), mat=air, verts=14), mk.cylinder("TubeCap", 0.14, 0.06, (-0.74, 0.1, 3.06), mat=grey, verts=14), mk.cylinder("TubeRim", 0.14, 0.06, (-0.74, 0.1, 1.95), mat=grey, verts=14),
          mk.cylinder("Cup", 0.085, 0.24, (-0.74, 0.1, 1.84), mat=cup, verts=12, radius2=0.11))
    for z in (2.15, 2.85):
        b.add(mk.box("Bracket", (0.12, 0.14, 0.07), (-0.62, 0.1, z), mat=grey, bevel=0.015))
    return b.done()


@prop("InterrogationTable", pivot="bottom", material="Metal", collide=True, texture=512, set="Agency", exact=True, normal=256)
def interrogation_table():
    """The interrogation table. It was a grey board with specks on it: now folded steel with a rolled edge on welded legs, the
    cuffs locked through the bar, the tape recorder running with its red lamp, a file open at a face, an ashtray and cold
    coffee."""
    b, rng = Build(), random.Random(3)
    top, leg = steel("Int_Steel", 124, 0.38, 0.7), steel("IntLeg_Steel", 86, 0.45, 0.7)
    dark, chrome = pk.plastic("Int_Dark", (28, 29, 33)), steel("Int_Chrome", 178, 0.2)
    manila, paper = ink("Int_Folder", (206, 172, 110), 0.8), ink("Int_Paper", (236, 232, 220), 0.8)
    field, who, pen = ink("IntField_Photo", (150, 154, 156), 0.4), ink("IntMan_Photo", (32, 33, 38), 0.4), ink("Int_Print", (36, 36, 44), 0.8)
    glass, ash, butt = mk.noisy("IntGlass_Plastic", srgb(96, 110, 112), srgb(116, 130, 132), roughness=0.1), ink("IntAsh_Matte", (66, 64, 62), 0.9), ink("Int_Butt", (226, 206, 166), 0.8)
    cup, coffee, red = ink("Int_Cup", (238, 234, 224), 0.7), ink("Int_Coffee", (48, 26, 14), 0.2), pk.plastic("Int_Red", (176, 28, 30))
    h = 2.66
    b.add(mk.box("Top", (4.4, 2.64, 0.08), (0, 0, h - 0.04), mat=top, bevel=0.03, segments=2))
    for s in (-1, 1):
        b.add(mk.cylinder("RollL", 0.075, 4.4, (0, s * 1.32, h - 0.075), rot=(0, 90, 0), mat=top, verts=12), mk.cylinder("RollE", 0.075, 2.64, (s * 2.2, 0, h - 0.075), rot=(90, 0, 0), mat=top, verts=12))
        for t in (-1, 1):
            b.add(mk.sphere("RollC", 0.078, (s * 2.2, t * 1.32, h - 0.075), mat=top, segments=10, rings=8))
        b.box("ApronL", (-2.0, s * 1.1 - 0.03, h - 0.42), (2.0, s * 1.1 + 0.03, h - 0.08), leg)
        b.box("ApronE", (s * 1.92 - 0.03, -1.1, h - 0.42), (s * 1.92 + 0.03, 1.1, h - 0.08), leg)
        b.box("Brace", (s * 1.92 - 0.05, -1.1, 0.5), (s * 1.92 + 0.05, 1.1, 0.62), leg, bevel=0.015)
        for t in (-1, 1):
            x, y = s * 1.92, t * 1.1
            b.box("Leg", (x - 0.1, y - 0.1, 0.05), (x + 0.1, y + 0.1, h - 0.08), leg, bevel=0.025)
            b.box("Plate", (x - 0.26, y - 0.26, 0), (x + 0.26, y + 0.26, 0.05), leg, bevel=0.012)
            b.add(studs("Bolt", [(x + i * 0.18, y + j * 0.18, 0.05) for i in (-1, 1) for j in (-1, 1)], 0.05, 0.05, chrome))
            b.add(mk.box("Gusset", (0.3, 0.05, 0.3), (x - s * 0.18, y, h - 0.5), rot=(0, 45, 0), mat=leg))
    b.box("BraceLong", (-1.9, -0.05, 0.5), (1.9, 0.05, 0.62), leg, bevel=0.015)
    # The bar with the cuffs through it.
    b.add(mk.box("BarPlate", (0.9, 0.3, 0.03), (0, -0.5, h + 0.015), mat=leg, bevel=0.01), studs("BarBolt", [(s * 0.38, -0.5 + t * 0.09, h + 0.03) for s in (-1, 1) for t in (-1, 1)], 0.028, 0.02, chrome),
          pk.sweep("Bar", [(-0.28, -0.5, h), (-0.28, -0.5, h + 0.13), (-0.22, -0.5, h + 0.18), (0.22, -0.5, h + 0.18), (0.28, -0.5, h + 0.13), (0.28, -0.5, h)], 0.034, chrome, sides=8))
    for s in (-1, 1):
        cx = s * 0.52
        b.add(mk.torus("Cuff", 0.17, 0.028, (cx, -0.86, h + 0.03), rot=(6, s * 4, 0), mat=chrome, major_segments=20, minor_segments=6), mk.box("CuffLock", (0.14, 0.12, 0.05), (cx - s * 0.14, -0.72, h + 0.035), rot=(0, 0, s * 40), mat=chrome, bevel=0.012))
        for k in range(4):
            t = (k + 0.5) / 4
            b.add(mk.torus("Link", 0.04, 0.013, (cx * (1 - t) * 0.7, -0.68 + t * 0.16, h + 0.03 + t * 0.03), rot=(90 * (k % 2), 0, 40 * s), mat=chrome, major_segments=10, minor_segments=4))
    # The recorder.
    rx, ry = -1.35, 0.42
    base = len(b.parts)
    b.add(pk.rounded("Recorder", (0.98, 0.62, 0.17), (rx, ry, h + 0.09), dark, r=0.035), mk.box("Deck", (0.56, 0.3, 0.012), (rx - 0.14, ry + 0.1, h + 0.18), mat=glass))
    for k in (-1, 1):
        b.add(mk.cylinder("Reel", 0.075, 0.014, (rx - 0.14 + k * 0.13, ry + 0.1, h + 0.19), mat=paper, verts=12))
    for k in range(5):
        b.add(mk.box("Key", (0.085, 0.1, 0.04), (rx - 0.36 + k * 0.11, ry - 0.2, h + 0.185), mat=red if k == 0 else chrome, bevel=0.008))
    for k in range(5):
        b.add(mk.box("Grille", (0.2, 0.018, 0.012), (rx + 0.32, ry + 0.2 - k * 0.05, h + 0.18), mat=chrome))
    lamp = mk.cylinder("Rec", 0.022, 0.02, (rx + 0.32, ry - 0.19, h + 0.185), mat=pk.glow("Int_Rec", (255, 50, 40), 3), verts=8)
    sk.turn_about(b.parts[base:] + [lamp], (rx, ry, 0), 14)
    b.lit(lamp)
    # The file.
    fx, fy = 1.02, 0.12
    base = len(b.parts)
    b.box("FileL", (fx - 0.74, fy - 0.5, h), (fx - 0.01, fy + 0.5, h + 0.02), manila)
    b.box("FileR", (fx + 0.01, fy - 0.5, h), (fx + 0.74, fy + 0.5, h + 0.02), manila)
    b.box("SheetR", (fx + 0.05, fy - 0.45, h + 0.02), (fx + 0.7, fy + 0.45, h + 0.036), paper)
    b.box("SheetL", (fx - 0.7, fy - 0.45, h + 0.02), (fx - 0.05, fy + 0.45, h + 0.03), paper)
    b.box("PhotoField", (fx - 0.6, fy - 0.12, h + 0.03), (fx - 0.16, fy + 0.4, h + 0.038), field)
    man = [(-0.2, -0.24), (0.2, -0.24), (0.18, -0.14), (0.05, -0.08), (0.08, 0.02), (0.08, 0.1), (0.0, 0.17), (-0.08, 0.1), (-0.08, 0.02), (-0.05, -0.08), (-0.18, -0.14)]
    b.add(mk.extrude_shape("PhotoMan", man, 0.006, (fx - 0.38, fy + 0.13, h + 0.041), mat=who))
    for k in range(8):
        b.box("Line", (fx + 0.12, fy + 0.34 - k * 0.095, h + 0.036), (fx + 0.6 - 0.16 * rng.random(), fy + 0.37 - k * 0.095, h + 0.04), pen)
    for k in range(2):
        b.box("Line", (fx - 0.62, fy - 0.22 - k * 0.1, h + 0.03), (fx - 0.2, fy - 0.19 - k * 0.1, h + 0.034), pen)
    b.add(sk.pen("Pen", (fx + 0.2, fy - 0.36, h + 0.06), (fx + 0.62, fy - 0.08, h + 0.06), dark, chrome, r=0.022))
    sk.turn_about(b.parts[base:], (fx, fy, 0), -9)
    # The ashtray and the cup.
    ax, ay = -0.5, 0.78
    b.add(mk.lathe("Ashtray", [(0.0, 0.0), (0.26, 0.0), (0.3, 0.09), (0.26, 0.11), (0.21, 0.04), (0.0, 0.035)], (ax, ay, h), mat=glass, segments=20), mk.cylinder("Ash", 0.18, 0.02, (ax, ay, h + 0.045), mat=ash, verts=14))
    for k, t in enumerate((20, 130, 250)):
        a = math.radians(t)
        b.add(mk.tube("Butt", (ax + math.cos(a) * 0.05, ay + math.sin(a) * 0.05, h + 0.06), (ax + math.cos(a) * 0.2, ay + math.sin(a) * 0.2, h + 0.09), 0.026, mat=butt, verts=8))
    b.add(mk.lathe("Cup", [(0.0, 0.0), (0.11, 0.0), (0.15, 0.33), (0.165, 0.34), (0.15, 0.35), (0.135, 0.33), (0.128, 0.26)], (-1.98, -0.42, h), mat=cup, segments=16, caps=False), mk.cylinder("Coffee", 0.13, 0.01, (-1.98, -0.42, h + 0.26), mat=coffee, verts=14))
    return b.done()


@prop("HonorCase", pivot="bottom", material="Metal", collide=True, texture=1024, set="Agency", exact=True, normal=256)
def honor_case():
    """The case for the Bureau's fallen. It was a black box with gold crumbs: now a walnut cabinet with fielded doors, brass
    corners and a stepped felt bed under a brass rail: three framed faces with ribbons, medals in a row, the folded flag in its
    frame, and the plate that names what it is for."""
    b = Build()
    wood, field_ = mk.wood("HCase_Wood", srgb(92, 56, 34), srgb(58, 34, 20), scale=5, roughness=0.35), mk.wood("HCaseField_Wood", srgb(106, 66, 40), srgb(70, 42, 26), scale=5, roughness=0.35)
    brass, line = pk.metal("HCase_Brass", (184, 148, 80), (206, 172, 100), rough=0.25, metallic=0.9), ink("HCaseLine_Brass", (216, 178, 100), 0.4)
    felt, dark = mk.noisy("HCase_Felt", srgb(70, 18, 26), srgb(88, 26, 34), roughness=0.95), ink("HCase_Dark", (16, 14, 14), 0.8)
    paper, pale, who = ink("HCase_Paper", (232, 226, 210), 0.8), ink("HCaseField_Photo", (170, 166, 156), 0.5), ink("HCaseMan_Photo", (44, 42, 44), 0.5)
    navy, star, ribbon = ink("HCase_Cloth", (28, 38, 78), 0.8), ink("HCaseStar_Cloth", (232, 230, 220), 0.8), ink("HCase_Ribbon", (168, 30, 38), 0.7)
    b.box("Kick", (-2.9, -1.08, 0), (2.9, 1.1, 0.16), dark)
    b.box("Plinth", (-3.02, -1.2, 0.12), (3.02, 1.2, 0.34), wood, bevel=0.04, segments=2)
    b.box("Cabinet", (-2.94, -1.12, 0.3), (2.94, 1.16, 2.2), wood)
    f = -1.12
    for k in range(3):
        x = -1.94 + k * 1.94
        b.box("Door", (x - 0.92, f - 0.04, 0.42), (x + 0.92, f, 2.1), wood, bevel=0.02)
        b.box("Field", (x - 0.7, f - 0.06, 0.62), (x + 0.7, f - 0.02, 1.9), field_, bevel=0.045, segments=2)
        b.add(pk.frame("Bead", 1.5, 1.38, 0.03, 0.02, (x, f - 0.045, 1.26), line))
        kx = x + (0.8 if k == 0 else -0.8 if k == 2 else 0.8)
        b.add(mk.sphere("Knob", 0.055, (kx, f - 0.1, 1.3), mat=brass, segments=10, rings=8), mk.cylinder("KnobRose", 0.07, 0.02, (kx, f - 0.045, 1.3), rot=(90, 0, 0), mat=brass, verts=12), mk.box("KeyHole", (0.03, 0.01, 0.08), (kx, f - 0.045, 1.1), mat=dark))
    b.box("TopBoard", (-3.05, -1.23, 2.18), (3.05, 1.23, 2.34), wood, bevel=0.05, segments=2)
    b.box("BrassLine", (-2.98, -1.17, 2.34), (2.98, 1.17, 2.36), line)
    b.box("Felt", (-2.86, -1.05, 2.34), (2.86, 1.05, 2.4), felt)
    b.box("Step", (-2.86, 0.1, 2.38), (2.86, 1.05, 2.62), felt, bevel=0.02)
    # posts and rails: brass, ball topped
    for x in (-2.98, 2.98):
        for y in (-1.15, 1.15):
            b.add(mk.cylinder("Post", 0.04, 1.06, (x, y, 2.86), mat=brass, verts=10), mk.sphere("Ball", 0.068, (x, y, 3.43), mat=brass, segments=10, rings=8), mk.cylinder("PostFoot", 0.075, 0.05, (x, y, 2.38), mat=brass, verts=12))
        for z in (3.36,):
            b.add(mk.tube("Rail", (x, -1.15, z), (x, 1.15, z), 0.03, mat=brass, verts=8))
    for y in (-1.15, 1.15):
        b.add(mk.tube("Rail", (-2.98, y, 3.36), (2.98, y, 3.36), 0.03, mat=brass, verts=8))
    # three faces on easels with a black ribbon over the corner
    for k, x in enumerate((-2.2, -1.2, -0.2)):
        base = len(b.parts)
        y, z = 0.42, 3.02
        b.add(mk.box("Frame", (0.74, 0.07, 0.86), (x, y, z), mat=brass if k == 1 else wood, bevel=0.025, segments=2), mk.box("Mat", (0.6, 0.02, 0.72), (x, y - 0.035, z), mat=paper))
        b.add(mk.box("PhotoField", (0.46, 0.01, 0.56), (x, y - 0.048, z), mat=pale))
        s = 0.62
        man = [(-0.33, -0.44), (0.33, -0.44), (0.3, -0.26), (0.07, -0.13), (0.07, -0.06), (0.13, 0.03), (0.15, 0.14), (0.1, 0.25), (0.0, 0.29), (-0.1, 0.25), (-0.15, 0.14), (-0.13, 0.03), (-0.07, -0.06), (-0.07, -0.13), (-0.3, -0.26)]
        b.shape("PhotoMan", [(px * s, pz * s) for px, pz in man], 0.006, (x, y - 0.056, z), who)
        b.add(mk.box("Mourning", (0.36, 0.012, 0.09), (x + 0.24, y - 0.062, z + 0.32), rot=(0, 45, 0), mat=dark))
        sk.tilt_about(b.parts[base:], (x, y, 2.62), 10)
    # the flag in its frame
    fx, fy, fz = 1.0, 0.45, 2.62
    b.shape("FlagFrame", [(-0.78, 0.0), (0.78, 0.0), (0.0, 0.78)], 0.22, (fx, fy, fz), wood, bevel=0.02)
    b.shape("Flag", [(-0.56, 0.08), (0.56, 0.08), (0.0, 0.64)], 0.02, (fx, fy - 0.115, fz), navy)
    b.add(studs("Star", [(fx + dx, fy - 0.126, fz + dz) for dx, dz in ((-0.32, 0.16), (0, 0.16), (0.32, 0.16), (-0.16, 0.32), (0.16, 0.32), (0, 0.48))], 0.055, 0.01, star, sides=5, facing=(0, -1, 0)))
    # the plate
    b.add(mk.box("PlateBack", (1.3, 0.08, 0.5), (2.12, 0.5, 2.88), rot=(-14, 0, 0), mat=wood, bevel=0.02), mk.box("Plate", (1.18, 0.02, 0.4), (2.12, 0.455, 2.89), rot=(-14, 0, 0), mat=brass, bevel=0.01))
    b.words("PlateWords", "IN MEMORY", 0.2, (2.12, 0.44, 2.9), dark, rot=(76, 0, 0))
    # the medals: ribbon, bar, star and disc, lying on the felt
    for k in range(8):
        x = -2.35 + k * 0.66
        y = -0.52
        z = 2.4
        b.add(mk.box("MedalBar", (0.26, 0.06, 0.03), (x, y + 0.27, z + 0.015), mat=brass, bevel=0.008), mk.box("MedalRibbon", (0.22, 0.3, 0.014), (x, y + 0.11, z + 0.01), mat=ribbon if k % 2 else navy),
              mk.box("MedalStripe", (0.05, 0.3, 0.016), (x, y + 0.11, z + 0.011), mat=star))
        if k % 2:
            b.add(mk.cylinder("Medal", 0.14, 0.035, (x, y - 0.16, z + 0.02), mat=brass, verts=18, bevel=0.008), mk.cylinder("MedalFace", 0.09, 0.012, (x, y - 0.16, z + 0.042), mat=line, verts=14))
        else:
            pts = [((0.17 if j % 2 == 0 else 0.075) * math.sin(math.pi * j / 5), (0.17 if j % 2 == 0 else 0.075) * math.cos(math.pi * j / 5)) for j in range(10)]
            b.add(mk.extrude_shape("MedalStar", pts[::-1], 0.035, (x, y - 0.16, z + 0.02), mat=brass, bevel=0.008), mk.cylinder("MedalFace", 0.05, 0.012, (x, y - 0.16, z + 0.042), mat=line, verts=12))
    b.lit(mk.box("CaseLight", (5.6, 0.07, 0.04), (0, 1.08, 3.32), mat=pk.glow("HCase_Light", (255, 232, 196), 2.5)))
    return b.done()


@prop("CanteenKiosk", pivot="bottom", material="Metal", collide=True, texture=512, set="Agency", exact=True, normal=256)
def canteen_kiosk():
    """The canteen's meal kiosk. Its screen was one glowing blank: now it shows the day's dishes with their prices and an order
    button, in a slim white head on a steel post, with the card reader, its keypad and a receipt curling out."""
    b = Build()
    post, shell = steel("CKiosk_Chrome", 132, 0.3), pk.plastic("CKiosk_White", (222, 224, 226))
    black, dark = pk.plastic("CKiosk_Plastic", (18, 19, 22), rough=0.15), pk.plastic("CKioskDark_Plastic", (44, 47, 54))
    paper = ink("CKiosk_Paper", (244, 242, 234), 0.8)
    key, red, green = ink("CKiosk_Button", (170, 174, 180), 0.5), pk.plastic("CKiosk_Red", (196, 44, 40)), pk.plastic("CKiosk_Green", (50, 160, 90))
    b.add(pk.rounded("Plate", (2.0, 1.7, 0.1), (0, 0, 0.05), dark, r=0.03), studs("Anchor", [(i * 0.86, j * 0.7, 0.1) for i in (-1, 1) for j in (-1, 1)], 0.06, 0.035, key))
    b.add(pk.rounded("Post", (1.16, 0.6, 3.5), (0, 0.1, 1.82), post, r=0.08), mk.box("PostStripe", (0.3, 0.02, 3.1), (0, -0.21, 1.7), mat=dark), mk.box("Door", (0.86, 0.02, 1.3), (0, 0.41, 1.4), mat=dark, bevel=0.01))
    b.words("Forks", "MEALS", 0.34, (0, -0.23, 1.5), shell)
    b.parts[-1].rotation_euler.y = math.radians(-90)
    at = (0, -0.1, 4.46)
    base = len(b.parts)
    b.add(pk.rounded("Head", (2.5, 0.22, 1.84), at, shell, r=0.07), mk.box("Glass", (2.3, 0.02, 1.64), (0, at[1] - 0.112, at[2]), mat=black, bevel=0.008), pk.rounded("HeadBack", (1.5, 0.16, 1.1), (0, at[1] + 0.15, at[2] - 0.1), dark, r=0.05))
    f = at[1] - 0.124
    glows = [mk.box("Screen", (2.16, 0.01, 1.5), (0, f, at[2]), mat=pk.glow("CKiosk_Screen", (28, 60, 84), 1.2)), mk.box("Bar", (2.16, 0.01, 0.24), (0, f - 0.006, at[2] + 0.63), mat=pk.glow("CKiosk_Bar", (70, 150, 200), 1.6))]
    glows.append(pk.text("Menu", "TODAY", 0.2, (-0.68, f - 0.014, at[2] + 0.625), pk.glow("CKiosk_Price", (40, 60, 80), 1), depth=0.003))
    dishes = ((230, 150, 60), (200, 80, 50), (120, 170, 80)) * 2
    for k, rgb in enumerate(dishes):
        x, z = -0.7 + (k % 3) * 0.7, at[2] + 0.22 - (k // 3) * 0.52
        glows += [mk.box("Tile", (0.62, 0.01, 0.46), (x, f - 0.006, z), mat=pk.glow("CKiosk_Tile", (190, 206, 214), 1.4)), mk.cylinder("Bowl", 0.15, 0.01, (x - 0.1, f - 0.014, z + 0.02), rot=(90, 0, 0), mat=pk.glow("CKiosk_BowlRim", (240, 240, 236), 1.6), verts=18),
                  mk.cylinder("Food", 0.115, 0.01, (x - 0.1, f - 0.02, z + 0.02), rot=(90, 0, 0), mat=pk.glow(f"CKiosk_Food{k % 3}", rgb, 1.5), verts=16), mk.box("Price", (0.16, 0.01, 0.06), (x + 0.18, f - 0.014, z - 0.1), mat=pk.glow("CKiosk_Price", (40, 60, 80), 1)),
                  mk.box("Dish", (0.18, 0.01, 0.04), (x + 0.18, f - 0.014, z + 0.08), mat=pk.glow("CKiosk_Price", (40, 60, 80), 1))]
    glows.append(mk.box("Order", (0.7, 0.01, 0.17), (0.66, f - 0.006, at[2] - 0.63), mat=pk.glow("CKiosk_Order", (90, 210, 130), 1.8)))
    sk.tilt_about(b.parts[base:] + glows, at, 14)
    b.lit(glows)
    # The shelf with the reader and the printer.
    b.add(sk.wedge("Ledge", [(-0.72, 3.02), (-0.2, 2.9), (-0.2, 3.42), (-0.72, 3.2)], 1.8, 0.0, shell, bevel=0.03))
    base = len(b.parts)
    b.add(pk.rounded("Reader", (0.56, 0.42, 0.12), (-0.5, -0.5, 3.36), black, r=0.03), mk.box("ReaderScreen", (0.4, 0.12, 0.01), (-0.5, -0.37, 3.423), mat=green))
    for i in range(3):
        for j in range(3):
            b.add(mk.box("Num", (0.09, 0.05, 0.02), (-0.62 + i * 0.12, -0.49 - j * 0.07, 3.425), mat=key if (i, j) != (0, 2) else red))
    b.box("PrinterMouth", (0.2, -0.735, 3.1), (0.76, -0.7, 3.16), black)
    b.add(mk.sheet("Receipt", [[(x, -0.73 - 0.1 * math.sin(t * 1.4) - 0.02, 3.13 - t * 0.17 + 0.05 * t * t * 0.3) for x in (0.27, 0.69)] for t in (0, 0.5, 1.0, 1.5, 2.0, 2.4)], mat=paper, apart=0.006))
    ring = mk.torus("BadgeRing", 0.17, 0.018, (0, -0.225, 2.72), rot=(90, 0, 0), mat=pk.glow("CKiosk_Ring", (120, 220, 170), 3), major_segments=18, minor_segments=4)
    b.lit(ring)
    b.add(mk.cylinder("BadgePad", 0.15, 0.03, (0, -0.215, 2.72), rot=(90, 0, 0), mat=black, verts=16))
    return b.done()


# Machines ---------------------------------------------------------------------------------------------


@prop("SnackVendor", pivot="bottom", material="SmoothPlastic", collide=True, texture=1024, set="Agency", exact=True, normal=256,
      lights=VENDOR_LIGHT)
def snack_vendor():
    """The snack machine. Its snacks were coloured blocks: now pillow bags with their bands and crimped ends, boxes of
    biscuits, bars and cans on their coils behind the window's frame, prices on the rails, a lit name over them, and a side
    panel with its display, keys, coin slot and card reader."""
    b, rng = Build(), random.Random(4)
    body, trim = pk.plastic("SVend_Enamel", (40, 43, 50)), steel("SVendTrim_Steel", 150, 0.28)
    black, liner = pk.plastic("SVend_Plastic", (16, 17, 20)), pk.plastic("SVendLiner_Plastic", (74, 78, 86))
    wire, rail = ink("SVend_Chrome", (176, 180, 186), 0.3), ink("SVendRail_Plastic", (232, 232, 226), 0.5)
    print_, dark, key = ink("SVend_Print", (30, 30, 36), 0.6), ink("SVendDark_Plastic", (8, 8, 10), 0.7), ink("SVend_Button", (188, 192, 198), 0.5)
    tones = [(200, 44, 40), (232, 180, 44), (40, 96, 176), (52, 140, 80), (236, 232, 220), (128, 66, 150), (222, 116, 44)]
    wraps = [ink(f"SVendWrap{i}_Plastic", c, 0.3) for i, c in enumerate(tones)]
    f = -1.5
    b.box("Body", (-2.0, -0.62, 0.2), (2.0, 1.485, 7.1), body, bevel=0.05, segments=2)
    b.box("Kick", (-1.9, -1.36, 0), (1.9, 1.4, 0.22), black)
    b.box("BackPanel", (-1.86, -0.66, 2.0), (0.98, -0.62, 6.5), liner)
    b.box("Side", (0.98, f, 0.2), (2.0, -0.6, 7.1), body, bevel=0.05, segments=2)
    b.box("PillarL", (-2.0, f, 0.2), (-1.82, -0.6, 7.1), body, bevel=0.05, segments=2)
    b.box("Top", (-1.86, f, 6.42), (1.0, -0.6, 7.1), body, bevel=0.03)
    b.box("Lower", (-1.86, f, 0.2), (1.0, -0.6, 1.98), body, bevel=0.03)
    b.add(pk.frame("Window", 2.86, 4.5, 0.07, 0.06, (-0.42, f - 0.0, 4.24), trim))
    # the name, lit
    b.lit(mk.box("Sign", (2.6, 0.03, 0.42), (-0.42, f - 0.02, 6.78), mat=pk.glow("SVend_Light", (226, 240, 255), 2.2)))
    b.words("Name", "SNACKS", 0.36, (-0.42, f - 0.042, 6.77), wraps[0])
    b.lit(mk.box("Strip", (2.6, 0.06, 0.05), (-0.42, -1.3, 6.38), mat=pk.glow("SVend_Light", (226, 240, 255), 2.2)))
    for level in range(5):
        z = 2.2 + level * 0.88
        b.box("Shelf", (-1.84, -1.42, z - 0.04), (0.98, -0.62, z), liner)
        b.box("PriceRail", (-1.84, -1.45, z - 0.1), (0.98, -1.41, z + 0.02), rail)
        kind = (4, 3, 2, 1, 1)[level]
        cols = 5
        for col in range(cols):
            x = -1.58 + col * 0.54
            b.box("Price", (x - 0.1, -1.456, z - 0.07), (x + 0.1, -1.448, z - 0.01), print_)
            coil = [(x + 0.17 * math.cos(a * 1.05), -0.72 - 0.045 * a, z + 0.18 + 0.15 * math.sin(a * 1.05)) for a in range(0, 8)]
            b.add(pk.sweep("Spiral", coil, 0.013, wire, sides=3))
            m = wraps[(col * 2 + level * 3) % len(wraps)]
            m2 = wraps[(col * 2 + level * 3 + 4) % len(wraps)]
            y = -1.17  # (behind the chocolate bar that sticks in DeathAccident: shelf 2, coil 2)
            if kind == 1:  # a pillow bag, crimped, a band and a disc on it
                h, w = 0.6, 0.42
                rings = []
                for t, rx, ry in ((0, 1, 0.08), (0.06, 1, 0.1), (0.2, 0.96, 0.75), (0.5, 0.94, 1.0), (0.8, 0.96, 0.75), (0.94, 1, 0.1), (1, 1, 0.08)):
                    rings.append([(x + rx * w / 2 * math.cos(math.tau * k / 14), y + ry * 0.12 * math.sin(math.tau * k / 14), z + 0.02 + h * t) for k in range(14)])
                b.add(ring_mesh("Bag", rings, m, close=True), mk.box("BagBand", (w * 0.86, 0.03, 0.14), (x, y - 0.115, z + 0.2), mat=m2), mk.cylinder("BagDisc", 0.1, 0.02, (x, y - 0.125, z + 0.4), rot=(90, 0, 0), mat=m2, verts=14))
            elif kind == 2:  # a box of biscuits
                b.add(mk.box("Box", (0.38, 0.2, 0.52), (x, y, z + 0.27), rot=(0, 0, rng.uniform(-3, 3)), mat=m, bevel=0.012), mk.box("BoxFace", (0.32, 0.01, 0.2), (x, y - 0.108, z + 0.36), mat=m2), mk.cylinder("Biscuit", 0.08, 0.012, (x, y - 0.115, z + 0.16), rot=(90, 0, 0), mat=wraps[1], verts=12))
            elif kind == 3:  # bars, two side by side
                for s in (-1, 1):
                    b.add(mk.box("Bar", (0.17, 0.07, 0.5), (x + s * 0.1, y, z + 0.27), rot=(4, 0, s * 2), mat=m, bevel=0.015), mk.box("BarBand", (0.172, 0.075, 0.16), (x + s * 0.1, y - 0.002, z + 0.28), rot=(4, 0, s * 2), mat=m2))
            else:  # cans
                b.add(mk.cylinder("Can", 0.16, 0.5, (x, y, z + 0.27), mat=m, verts=16, bevel=0.02), mk.cylinder("CanBand", 0.163, 0.14, (x, y, z + 0.27), mat=m2, verts=16), mk.cylinder("CanTop", 0.13, 0.03, (x, y, z + 0.525), mat=wire, verts=14))
    # the door for what falls
    b.box("BayRim", (-1.58, f - 0.03, 0.78), (0.58, f + 0.01, 1.58), trim, bevel=0.02)
    b.box("BayDark", (-1.5, f - 0.036, 0.86), (0.5, f - 0.025, 1.5), dark)
    b.add(mk.box("Flap", (1.94, 0.04, 0.54), (-0.5, f - 0.045, 1.2), rot=(5, 0, 0), mat=black, bevel=0.015))
    b.words("Push", "PUSH", 0.24, (-0.5, f - 0.078, 1.18), key)
    # the side panel
    px = 1.48
    b.box("PanelPlate", (px - 0.4, f - 0.02, 2.9), (px + 0.4, f + 0.01, 6.3), black, bevel=0.02)
    b.lit(mk.box("Display", (0.62, 0.02, 0.26), (px, f - 0.03, 5.98), mat=pk.glow("SVend_Display", (90, 255, 140), 2.4)))
    for i in range(3):
        for j in range(4):
            b.add(mk.box("Key", (0.16, 0.03, 0.14), (px - 0.2 + i * 0.2, f - 0.03, 5.56 - j * 0.19), mat=key, bevel=0.01))
    b.add(pk.rounded("CardReader", (0.6, 0.08, 0.44), (px, f - 0.035, 4.36), liner, r=0.02), mk.box("CardSlot", (0.42, 0.016, 0.04), (px, f - 0.077, 4.42), mat=dark), mk.cylinder("CardWave", 0.07, 0.01, (px, f - 0.077, 4.26), rot=(90, 0, 0), mat=wraps[3], verts=12))
    b.add(mk.box("CoinPlate", (0.5, 0.03, 0.5), (px, f - 0.03, 3.62), mat=trim, bevel=0.01), mk.box("CoinSlot", (0.05, 0.01, 0.22), (px - 0.12, f - 0.048, 3.62), mat=dark), mk.box("NoteSlot", (0.04, 0.01, 0.3), (px + 0.12, f - 0.048, 3.62), mat=dark))
    b.box("ReturnRim", (px - 0.24, f - 0.03, 1.5), (px + 0.24, f + 0.01, 1.96), trim, bevel=0.015)
    b.box("Return", (px - 0.18, f - 0.036, 1.56), (px + 0.18, f - 0.025, 1.9), dark)
    b.add(mk.cylinder("Lock", 0.07, 0.03, (px + 0.3, f - 0.015, 2.5), rot=(90, 0, 0), mat=trim, verts=12))
    for k in range(6):
        b.box("RearVent", (-1.2, 1.47, 1.0 + k * 0.16), (1.2, 1.5, 1.08 + k * 0.16), dark)
    return b.done()


@prop("BureauRack", pivot="bottom", material="Metal", collide=True, texture=512, set="Agency", exact=True, normal=256)
def bureau_rack():
    """The server room's rack (ServerRack's place, 24 of them in two rows). The old one was a black box with ten equal
    drawers: now an open frame with its numbered rails and every kind of machine in it, a switch with its cables
    dressed down the side, two disk shelves with their handles, blades, a pulled out drawer with a small screen, a battery at the
    foot; vents and a door with a grid behind, for the rows are walked from both sides."""
    b, rng = Build(), random.Random(11)
    frame_, face = pk.plastic("BRack_Enamel", (40, 43, 50)), pk.plastic("BRackFace_Enamel", (24, 26, 31))
    unit, light = pk.plastic("BRackUnit_Enamel", (66, 71, 80)), pk.plastic("BRackLight_Enamel", (128, 134, 144))
    dark, bright, print_ = ink("BRack_Dark", (8, 9, 11), 0.8), ink("BRack_Chrome", (186, 190, 196), 0.35), ink("BRack_Print", (214, 218, 222), 0.6)
    cables = [ink(f"BRackCable{i}_Plastic", c, 0.5) for i, c in enumerate(((36, 104, 200), (226, 176, 40), (196, 44, 44), (60, 160, 90)))]
    leds = {"g": pk.glow("BRack_Green", (60, 255, 120), 5), "b": pk.glow("BRack_Blue", (80, 170, 255), 5), "a": pk.glow("BRack_Amber", (255, 170, 60), 5)}
    w, f, r = 1.5, -1.5, 1.5
    b.box("Inside", (-1.36, f + 0.16, 0.2), (1.36, r - 0.08, 7.86), dark)
    b.box("Base", (-w, f + 0.05, 0.0), (w, r, 0.22), frame_, bevel=0.03)
    b.box("Roof", (-w, f + 0.05, 7.8), (w, r, 8.0), frame_, bevel=0.03)
    for s in (-1, 1):
        b.box("SidePanel", (s * 1.42, f + 0.2, 0.2), (s * 1.5, r - 0.05, 7.82), frame_)
        b.box("SidePress", (s * 1.495, f + 0.5, 0.7), (s * 1.51, r - 0.3, 7.3), unit, bevel=0.012)
        b.box("Post", (s * 1.34, f + 0.04, 0.2), (s * 1.5, f + 0.22, 7.82), frame_, bevel=0.02)
        b.box("Rail", (s * 1.2, f + 0.06, 0.24), (s * 1.34, f + 0.14, 7.78), light)
        for k in range(15):
            b.box("RailHole", (s * 1.25, f + 0.052, 0.42 + k * 0.5), (s * 1.29, f + 0.064, 0.48 + k * 0.5), dark)

    def panel(z, h, mat=face, out=0.0):
        b.box("Face", (-1.2, f + 0.06 - out, z + 0.015), (1.2, f + 0.18, z + h - 0.015), mat, bevel=0.012)
        for s in (-1, 1):
            b.add(studs("Screw", [(s * 1.27, f + 0.06, z + h / 2)], 0.03, 0.02, bright, facing=(0, -1, 0)))
        return f + 0.06 - out

    def lamp(x, y, z, c, size=0.06):
        b.lit(mk.box("Led", (size, 0.02, size), (x, y - 0.012, z), mat=leds[c]))

    # the battery: a heavy front with its meter
    y = panel(0.26, 1.0, unit)
    for k in range(5):
        b.box("UpsVent", (-1.0, y - 0.01, 0.42 + k * 0.14), (0.0, y + 0.01, 0.49 + k * 0.14), dark)
    b.box("UpsScreen", (0.24, y - 0.015, 0.7), (0.9, y + 0.01, 1.06), dark, bevel=0.0)
    for k in range(4):
        lamp(0.34 + k * 0.13, y - 0.014, 0.88, "g" if k < 3 else "a", 0.08)
    b.add(mk.cylinder("UpsButton", 0.06, 0.03, (0.4, y - 0.01, 0.52), rot=(90, 0, 0), mat=bright, verts=12))
    # two shelves of disks
    for z in (1.3, 2.18):
        y = panel(z, 0.84)
        for i in range(6):
            x = -1.0 + i * 0.36
            for j in range(2):
                zz = z + 0.24 + j * 0.37
                b.box("Disk", (x - 0.16, y - 0.025, zz - 0.165), (x + 0.16, y + 0.01, zz + 0.165), unit, bevel=0.01)
                b.box("DiskGrip", (x - 0.12, y - 0.05, zz - 0.13), (x - 0.06, y - 0.02, zz + 0.13), light)
                lamp(x + 0.08, y - 0.024, zz + 0.1, rng.choice("ggb"), 0.045)
    # blades standing on edge
    y = panel(3.1, 1.24, unit)
    for k in range(9):
        x = -1.0 + k * 0.25
        b.box("Blade", (x - 0.108, y - 0.03, 3.18), (x + 0.108, y + 0.01, 4.26), face, bevel=0.01)
        b.box("BladeLever", (x - 0.05, y - 0.06, 3.22), (x + 0.05, y - 0.03, 3.3), bright)
        for j in range(5):
            b.box("BladeVent", (x - 0.07, y - 0.034, 3.42 + j * 0.1), (x + 0.07, y - 0.028, 3.46 + j * 0.1), dark)
        lamp(x, y - 0.03, 4.1, rng.choice("gggba"), 0.06)
    # the drawer with its little screen
    y = panel(4.42, 0.62, light, out=0.02)
    b.box("Console", (-0.62, y - 0.015, 4.5), (0.24, y + 0.01, 4.96), dark)
    b.lit(mk.box("ConsoleScreen", (0.78, 0.015, 0.38), (-0.19, y - 0.02, 4.73), mat=pk.glow("BRack_Screen", (40, 110, 130), 1.4)))
    for j in range(4):
        b.lit(mk.box("ConsoleLine", (0.5 - 0.12 * (j % 3), 0.01, 0.035), (-0.3 - 0.03 * (j % 3), y - 0.03, 4.86 - j * 0.085), mat=leds["g"]))
    b.add(pk.handle("DrawerPull", 0.74, y, 4.73, 0.5, bright, vertical=False, stand=0.05, r=0.022))
    # the switches with their cables, dressed to the right and down the post
    for n, z in enumerate((5.12, 6.0)):
        y = panel(z, 0.52)
        for i in range(12):
            x = -1.02 + i * 0.155
            for j in range(2):
                b.box("Port", (x - 0.055, y - 0.008, z + 0.12 + j * 0.19), (x + 0.055, y + 0.01, z + 0.23 + j * 0.19), dark)
            lamp(x, y - 0.006, z + 0.46, rng.choice("gggga"), 0.032)
        for i in range(8):
            x = -1.02 + ((i * 5 + n) % 12) * 0.155
            m = cables[(i + n) % 4]
            z0 = z + 0.17 + (i % 2) * 0.19
            end = 1.06 + (i % 3) * 0.05
            b.add(pk.sweep("Cable", [(x, y - 0.0, z0), (x, y - 0.09, z0 - 0.02), (x + 0.12, y - 0.13, z - 0.06 - 0.03 * (i % 3)), (end - 0.2, y - 0.12, z - 0.1 - 0.03 * (i % 3)), (end, y - 0.08, z - 0.3), (end + 0.03, y - 0.06, z - 0.56)], 0.022, m, sides=5))
        b.box("CableBar", (-1.18, y - 0.0, z - 0.32), (1.2, y + 0.1, z - 0.04), unit)
    for k in range(4):
        b.add(pk.sweep("Trunk", [(1.09 + k * 0.045, f - 0.02, 5.5), (1.11 + k * 0.045, f - 0.03, 3.6), (1.1 + k * 0.045, f - 0.02, 1.4), (1.12 + k * 0.045, f + 0.06, 0.6)], 0.024, cables[k], sides=5))
    for z in (4.38, 2.6, 1.26):
        b.add(mk.box("Strap", (0.24, 0.07, 0.06), (1.16, f - 0.02, z), mat=dark))
    # thin servers at the top
    for k in range(3):
        z = 6.66 + k * 0.36
        y = panel(z, 0.35, unit if k % 2 else face)
        b.box("Mesh", (-1.0, y - 0.01, z + 0.09), (0.36, y + 0.01, z + 0.26), dark)
        for i in range(8):
            b.box("MeshRib", (-0.98 + i * 0.17, y - 0.014, z + 0.08), (-0.95 + i * 0.17, y - 0.004, z + 0.27), unit)
        for i, c in enumerate("gb" if k else "ga"):
            lamp(0.56 + i * 0.14, y, z + 0.18, c, 0.06)
        b.box("Tag", (0.84, y - 0.01, z + 0.1), (1.1, y + 0.005, z + 0.25), print_)
    # the back: a door with a grid, its handle and hinges
    grid = lattice("BRackGrid_Steel", (40, 43, 50), (6, 7, 9), 0.12, _axis("X"), _axis("Z"), share=0.4, roughness=0.5)
    b.box("RearDoor", (-1.42, r - 0.06, 0.26), (1.42, r, 7.76), frame_, bevel=0.02)
    b.box("RearGrid", (-1.2, r - 0.01, 0.5), (1.2, r + 0.008, 7.5), grid)
    b.box("RearHandle", (1.24, r - 0.0, 3.8), (1.34, r + 0.05, 4.4), bright, bevel=0.015)
    return b.done()


@prop("MicrofilmReader", pivot="bottom", material="SmoothPlastic", collide=True, texture=512, set="Agency", exact=True, normal=256)
def microfilm_reader():
    """The microfilm reader. Its screen was a blank white glare: now a dim page of an old front page, its headline, picture and
    columns, under a deep cream hood with vents and knobs, over the glass bed threaded from reel to reel, on a drawer
    cabinet with labels."""
    b = Build()
    cream, tan = pk.plastic("Film_Beige", (206, 196, 168)), pk.plastic("FilmTan_Plastic", (150, 138, 112))
    grey, dark, chrome = pk.plastic("Film_Enamel", (92, 98, 108)), pk.plastic("Film_Dark", (28, 28, 32)), steel("Film_Chrome", 165, 0.22)
    film, glass = ink("Film_Film", (70, 40, 22), 0.25), mk.noisy("FilmGlass_Plastic", srgb(58, 74, 82), srgb(76, 94, 102), roughness=0.08)
    card, print_, inkm = ink("Film_Card", (236, 230, 208), 0.8), ink("Film_Print", (40, 38, 40), 0.8), ink("FilmInk_Print", (40, 36, 30), 0.9)
    b.add(pk.rounded("Cabinet", (2.4, 2.2, 2.5), (0, 0.08, 1.35), grey, r=0.05), mk.box("Kick", (2.2, 2.0, 0.12), (0, 0.1, 0.06), mat=dark))
    for z in (0.74, 1.94):
        b.add(mk.box("Drawer", (2.16, 0.06, 1.12), (0, -1.03, z), mat=grey, bevel=0.03, segments=2), mk.box("Card", (0.7, 0.02, 0.3), (0, -1.075, z + 0.26), mat=card))
        b.add(pk.frame("Holder", 0.8, 0.4, 0.04, 0.04, (0, -1.075, z + 0.26), chrome), pk.handle("Pull", 0, -1.06, z - 0.12, 0.8, chrome, vertical=False, stand=0.09, r=0.035))
        for k in range(2):
            b.box("CardInk", (-0.26, -1.09, z + 0.3 - k * 0.09), (0.2 - k * 0.1, -1.084, z + 0.335 - k * 0.09), print_)
    b.add(pk.rounded("Deck", (2.3, 2.14, 0.36), (0, 0.05, 2.8), cream, r=0.07))
    b.box("DeckLine", (-1.16, -1.03, 2.7), (1.16, 1.13, 2.73), tan)
    b.add(mk.box("Bed", (1.0, 0.66, 0.05), (0, -0.55, 3.0), mat=glass, bevel=0.012))
    b.add(pk.frame("BedRim", 1.1, 0.76, 0.05, 0.06, (0, -0.55, 3.0), chrome, rot=(0, 0, 0)))
    for part in b.parts[-4:]:
        dx, dz = part.location.x, part.location.z - 3.0
        part.location = (dx, -0.55 + dz, 3.0)
        part.rotation_euler = (math.radians(90), 0, 0)
    b.add(mk.box("FilmStrip", (1.6, 0.2, 0.012), (0, -0.55, 3.045), mat=film))
    for k in range(9):
        b.add(mk.box("Frame", (0.1, 0.13, 0.004), (-0.68 + k * 0.17, -0.55, 3.053), mat=tan))
    for s in (-1, 1):
        x = s * 0.82
        for z in (3.02, 3.2):
            b.add(mk.cylinder("Flange", 0.29, 0.02, (x, -0.55, z), mat=dark, verts=24))
        for k in range(3):
            a = math.tau * k / 3
            b.add(mk.cylinder("FlangeHole", 0.06, 0.006, (x + 0.16 * math.cos(a), -0.55 + 0.16 * math.sin(a), 3.212), mat=film, verts=10))
        b.add(mk.cylinder("Wound", 0.22, 0.17, (x, -0.55, 3.11), mat=film, verts=20), mk.cylinder("Spindle", 0.045, 0.28, (x, -0.55, 3.14), mat=chrome, verts=10))
    # the hood
    b.add(pk.rounded("Neck", (1.3, 0.8, 0.5), (0, 0.6, 3.2), tan, r=0.06), pk.rounded("Hood", (2.3, 1.5, 1.9), (0, 0.42, 4.2), cream, r=0.14))
    for x0, x1, z0, z1 in ((-1.12, 1.12, 5.0, 5.1), (-1.12, -1.02, 3.36, 5.0), (1.02, 1.12, 3.36, 5.0)):
        b.box("Visor", (x0, -0.72, z0), (x1, -0.2, z1), cream, bevel=0.02)
    b.add(pk.frame("Bezel", 2.02, 1.62, 0.12, 0.08, (0, -0.36, 4.18), dark))
    f = -0.35
    b.lit(mk.box("Page", (1.8, 0.03, 1.4), (0, f, 4.18), mat=pk.glow("Film_Page", (176, 164, 128), 1.1)))
    y = f - 0.02
    b.words("Head", "KILLER", 0.32, (-0.02, y, 4.66), inkm)
    b.box("Rule", (-0.8, y - 0.004, 4.46), (0.8, y, 4.48), inkm)
    b.box("Picture", (-0.8, y - 0.004, 3.86), (-0.1, y, 4.38), inkm)
    for c, x in enumerate((-0.8, 0.02, 0.44)):
        for k in range(10 if c else 3):
            z = (4.36 if c else 3.76) - k * 0.085
            b.box("Line", (x, y - 0.004, z - 0.022), (x + (0.7 if c == 0 else 0.35 - 0.06 * (k % 3 == 2)), y, z), inkm)
    for z in (3.7, 4.1):
        b.add(mk.cylinder("Knob", 0.13, 0.1, (1.19, 0.2, z), rot=(0, 90, 0), mat=dark, verts=18, bevel=0.015), mk.cylinder("KnobCap", 0.07, 0.02, (1.25, 0.2, z), rot=(0, 90, 0), mat=chrome, verts=14))
    for s in (-1, 1):
        for k in range(5):
            b.box("Vent", (s * 1.145, 0.1, 4.44 + k * 0.1), (s * 1.156, 0.9, 4.49 + k * 0.1), dark)
    b.words("Maker", "FR-2", 0.2, (0.84, -1.04, 2.85), tan)
    return b.done()


@prop("CoffeeMachine", pivot="bottom", material="Metal", collide=True, texture=512, set="Agency", exact=True, normal=256)
def coffee_machine():
    """The break room's coffee machine, a foot tall and stared at while the pot fills. It was a black C: now a steel and black
    filter brewer with its tank's gauge, the basket's handle, a glass jug with coffee to its line and light on it, a switch,
    drips on the plate and a spare jug keeping warm on top."""
    b = Build()
    black, steel_ = pk.plastic("Cof_Black", (30, 31, 34)), steel("Cof_Steel", 152, 0.26)
    glass, coffee = mk.noisy("CofGlass_Plastic", srgb(134, 146, 150), srgb(154, 166, 170), roughness=0.06), ink("Cof_Coffee", (50, 26, 14), 0.1)
    water, line = ink("Cof_Water", (96, 156, 206), 0.1), ink("Cof_Print", (226, 228, 230), 0.6)
    b.add(pk.rounded("Base", (1.0, 1.24, 0.16), (0, -0.05, 0.08), black, r=0.04), pk.rounded("Tower", (1.0, 0.62, 1.7), (0, 0.27, 0.92), steel_, r=0.05), pk.rounded("Head", (1.0, 1.2, 0.36), (0, -0.05, 1.62), black, r=0.06))
    b.box("Splash", (-0.42, -0.06, 0.2), (0.42, -0.035, 1.42), black)
    b.box("Trim", (-0.505, -0.655, 1.46), (0.505, 0.3, 1.49), steel_)
    b.box("GaugeBack", (0.495, 0.1, 0.36), (0.51, 0.3, 1.34), black)
    b.box("Gauge", (0.505, 0.15, 0.42), (0.518, 0.25, 1.0), water)
    b.add(mk.lathe("Basket", [(0.16, 1.24), (0.3, 1.46)], (0, -0.32, 0), mat=black, segments=20), mk.box("BasketGrip", (0.12, 0.2, 0.07), (0, -0.7, 1.42), mat=black, bevel=0.02, segments=2))
    b.add(mk.cylinder("Plate", 0.36, 0.03, (0, -0.3, 0.175), mat=steel_, verts=24), mk.cylinder("TopPlate", 0.33, 0.03, (0, 0.22, 1.815), mat=steel_, verts=24))
    for (x, y, z), fill in (((0, -0.3, 0.19), 0.34), ((0, 0.22, 1.83), 0.44)):
        b.add(mk.lathe("Jug", [(0.0, 0.0), (0.29, 0.0), (0.335, 0.08), (0.34, fill)], (x, y, z), mat=coffee, segments=22),
              mk.lathe("JugGlass", [(0.34, fill), (0.325, 0.48), (0.25, 0.6), (0.22, 0.66)], (x, y, z), mat=glass, segments=22, caps=False),
              mk.lathe("JugBand", [(0.235, 0.58), (0.262, 0.58), (0.24, 0.66), (0.235, 0.72), (0.12, 0.75), (0.0, 0.75)], (x, y, z), mat=black, segments=22),
              mk.box("Shine", (0.03, 0.01, 0.26), (x - 0.13, y - 0.316, z + 0.2), rot=(0, 0, -22), mat=glass))
        a = math.radians(-62)
        c, s = math.cos(a), math.sin(a)
        b.add(pk.sweep("JugHandle", [(x + c * r, y + s * r, z + h) for r, h in ((0.24, 0.63), (0.4, 0.65), (0.5, 0.56), (0.5, 0.26), (0.44, 0.14))], 0.04, black, sides=8))
        for k in range(3):
            b.add(mk.box("Mark", (0.09, 0.008, 0.012), (x - 0.03, y - 0.342, z + 0.12 + k * 0.09), mat=line))
    b.box("Switch", (0.18, -0.678, 0.04), (0.36, -0.66, 0.13), steel_, bevel=0.006)
    b.lit(mk.box("Power", (0.09, 0.015, 0.05), (0.27, -0.682, 0.085), mat=pk.glow("Cof_Power", (255, 60, 40), 4)))
    b.words("Hot", "HOT", 0.15, (-0.26, -0.676, 0.085), line)
    return b.done()
