"""The station's and the street's things (set "Tokyo"; the vehicles are in props_cars.py, the metro in
props_train.py): the bus shelter and stop sign, the taxi-rank
sign, ticket gates and machines, the hanging platform sign, benches, coin lockers and the
station clock.

Cars are built from their side profile (extruded across their width), a glass cabin with its
pillars and roof, then lamps, bumpers, plates, mirrors and wheels. Everything faces -Y (a car's
front) and stands on z = 0."""

import math

from mathutils import Matrix

import modelkit as mk
import propkit as pk
from common import srgb
from props import prop


def _profile(name, points, width, mat, bevel=0.12):
    """A side profile [(y, z)] extruded `width` across X (centred)."""
    return mk.extrude_shape(name, points, width, rot=(90, 0, 90), mat=mat, bevel=bevel)


# The bus stop and the taxi rank ---------------------------------------------------------------------------


@prop("BusStopSign", pivot="bottom", material="Metal", collide=False, solids=True, texture=512, set="Tokyo", anchor=(0, 0))
def bus_stop_sign():
    """The bus stop's post: a round sign with the stop's name on top, the lit timetable box below,
    a weighted base."""
    steel = pk.metal("BP_Steel", (150, 152, 158), (180, 182, 188), rough=0.35, metallic=0.5)
    green = pk.plastic("BP_Green", (30, 140, 90))
    white = pk.plastic("BP_White", (240, 240, 236))
    parts = [mk.cylinder("Base", 0.8, 0.4, (0, 0, 0.2), mat=steel, verts=16),
             mk.cylinder("Pole", 0.12, 8.2, (0, 0, 4.3), mat=steel, verts=10),
             mk.cylinder("Disc", 0.9, 0.12, (0, 0, 8.3), rot=(90, 0, 0), mat=green, verts=28),
             mk.cylinder("DiscIn", 0.72, 0.14, (0, 0, 8.3), rot=(90, 0, 0), mat=white, verts=28),
             mk.box("TimeBox", (1.6, 0.4, 2.2), (0, 0, 4.8), mat=steel, bevel=0.05)]
    ink = pk.plastic("BP_Ink", (30, 30, 34))
    for side in (1, -1):
        parts += pk.label("Stop", "影ヶ丘駅", 0.28, (0, -side * 0.08, 8.4), ink, rot=(90, 0, 0 if side > 0 else 180))
        parts += pk.label("Bus", "バス", 0.24, (0, -side * 0.08, 8.0), ink, rot=(90, 0, 0 if side > 0 else 180))
    glows = [mk.box("Timetable", (1.3, 0.05, 1.8), (0, -0.22, 4.8), mat=pk.glow("BP_Lit", (150, 156, 164), 2))]
    return parts, glows


# The station ----------------------------------------------------------------------------------------------


@prop("TicketGate", pivot="bottom", material="Metal", collide=True, texture=512, set="Tokyo", normal=256)
def ticket_gate():
    """An automatic ticket gate cabinet between two lanes, the passage along Y (in at -Y), built inside the box the
    station's gate line was laid round (2.8 across with its flaps, 5.1 long, 3.47 high): a cabinet in pale enamel on a
    dark plinth, brushed steel panels down both sides with their sensor windows and a rubber bumper, a dark top deck;
    for each lane an IC card reader glowing at the entry end, the ticket slot and its return; a small screen tilted to
    the entry; the orange flaps standing out into both lanes; a green arrow on the entry end, a red bar on the exit,
    blue guide lights along the deck's edges."""
    body = pk.paint("TG_Body", (210, 210, 206), rough=0.32, wear=10)
    dark = pk.metal("TG_Top", (28, 30, 34), (48, 50, 56), rough=0.45, metallic=0.3)
    steel = pk.metal("TG_Steel", (164, 168, 174), (206, 210, 214), rough=0.36, metallic=0.6, scale=40)
    chrome = pk.chrome("TG_Chrome")
    rubber = pk.plastic("TG_Rubber", (22, 22, 24), rough=0.8)
    flap = pk.plastic("TG_Flap", (232, 116, 38), rough=0.4)
    sensor = mk.noisy("TG_Sensor", srgb(8, 10, 14), srgb(26, 30, 38), roughness=0.08)
    ink = pk.plastic("TG_Ink", (24, 24, 28))
    parts = [
        mk.box("Plinth", (2.08, 4.88, 0.14), (0, 0, 0.07), mat=dark, bevel=0.03),
        pk.rounded("Body", (2.2, 5.0, 3.0), (0, 0, 1.62), body, r=0.12),
        pk.rounded("Deck", (2.36, 5.1, 0.16), (0, 0, 3.2), dark, r=0.05),
        # The screen's pod in the middle of the deck, its face tilted to whoever comes in.
        pk.rounded("Pod", (0.56, 0.5, 0.22), (0, -0.95, 3.36), dark, r=0.05, rot=(-14, 0, 0)),
    ]
    for sx in (-1, 1):
        x = sx * 1.1
        parts += [
            # Brushed steel down the side, in two panels, the sensor windows in a row, the bumper under them.
            mk.box("SidePanel", (0.03, 2.05, 1.5), (x + sx * 0.005, -1.06, 1.85), mat=steel, bevel=0.01),
            mk.box("SidePanel", (0.03, 2.05, 1.5), (x + sx * 0.005, 1.06, 1.85), mat=steel, bevel=0.01),
            mk.box("Bumper", (0.07, 4.7, 0.16), (x + sx * 0.02, 0, 0.62), mat=rubber, bevel=0.02),
            mk.box("Kick", (0.04, 4.7, 0.42), (x + sx * 0.005, 0, 0.32), mat=dark),
            # The lane's reader on its raised pad, the slot and the return in their chrome lips.
            pk.rounded("ReaderPad", (0.82, 0.92, 0.1), (sx * 0.58, -1.75, 3.31), dark, r=0.03, rot=(-8, 0, 0)),
            mk.box("Slot", (0.56, 0.18, 0.04), (sx * 0.58, -0.45, 3.3), mat=chrome, bevel=0.01),
            mk.box("SlotMouth", (0.4, 0.04, 0.02), (sx * 0.58, -0.45, 3.325), mat=ink),
            mk.box("Return", (0.56, 0.24, 0.04), (sx * 0.58, 1.55, 3.3), mat=chrome, bevel=0.01),
            mk.box("ReturnMouth", (0.4, 0.1, 0.02), (sx * 0.58, 1.55, 3.325), mat=ink),
            # The flap standing out into the lane, on its hub.
            pk.rounded("Flap", (0.3, 0.86, 1.02), (sx * 1.24, 0.35, 2.25), flap, r=0.05),
            mk.box("FlapHub", (0.08, 0.3, 1.14), (sx * 1.13, 0.35, 2.25), mat=dark, bevel=0.02),
        ]
        for y in (-1.6, -0.6, 0.6, 1.6):
            parts.append(mk.box("Sensor", (0.02, 0.32, 0.14), (x + sx * 0.022, y, 2.3), mat=sensor, bevel=0.01))
    # The ends: a dark cap panel on each, the arrow's lamp housing on it.
    for sy in (-1, 1):
        parts.append(mk.box("EndCap", (1.7, 0.04, 2.2), (0, sy * 2.505, 1.75), mat=dark, bevel=0.01))
    parts += pk.label("IC", "IC", 0.22, (0, -2.53, 1.9), pk.plastic("TG_White", (240, 240, 236)))
    glows = []
    for sx in (-1, 1):
        glows += [mk.box("Reader", (0.6, 0.66, 0.02), (sx * 0.58, -1.75, 3.37), rot=(-8, 0, 0),
                         mat=pk.glow("TG_Reader", (80, 170, 255), 3)),
                  mk.box("Guide", (0.02, 4.6, 0.05), (sx * 1.18, 0, 3.12), mat=pk.glow("TG_Guide", (80, 170, 255), 2))]
    glows += [mk.box("Screen", (0.42, 0.02, 0.15), (0, -1.205, 3.37), rot=(-14, 0, 0),
                     mat=pk.glow("TG_Screen", (120, 220, 255), 3)),
              mk.box("Arrow", (0.5, 0.03, 0.34), (0, -2.535, 2.55), mat=pk.glow("TG_Green", (90, 255, 170), 4)),
              mk.box("NoEntry", (0.5, 0.03, 0.14), (0, 2.535, 2.55), mat=pk.glow("TG_Red", (255, 60, 60), 4))]
    return parts, glows


@prop("TicketMachine", pivot="bottom", material="Metal", collide=True, texture=1024, set="Tokyo")
def ticket_machine():
    """A ticket and IC-card machine as a Tokyo station has them in a row: a cabinet in pale enamel on a dark kick
    plate, its front sunk in a frame; a canopy curving out over it from its top, a lamp along its underside; the fare
    map under it, the lines in their colours with the stations dotted along them, a red dot for here, the fares
    beside; a touch screen tilted back in its bezel on a console standing out of the face, a row of buttons under it;
    a chrome coin plate with its slot, a note slot lit green round its mouth, a card reader glowing blue in a chrome
    ring; a speaker grille; the ticket outlet sunk behind a chrome lip and a smoked flap, a change cup beside it;
    seams and a vent down the sides."""
    body = pk.paint("TM_Body", (214, 216, 218), rough=0.3, wear=8)
    dark = pk.metal("TM_Dark", (30, 32, 36), (46, 48, 52), rough=0.4, metallic=0.3)
    chrome = pk.chrome("TM_Chrome")
    white = pk.plastic("TM_White", (244, 244, 240))
    ink = pk.plastic("TM_Ink", (24, 24, 30))
    smoke = pk.dark_glass("TM_Smoke")
    lines = [pk.plastic("TM_Green", (60, 170, 70)), pk.plastic("TM_Orange", (236, 120, 40)),
             pk.plastic("TM_Blue", (40, 110, 200))]
    front = -1.05
    parts = [mk.box("Kick", (3.0, 1.9, 0.32), (0, 0.06, 0.16), mat=dark, bevel=0.03),
             pk.rounded("Body", (3.2, 2.1, 5.4), (0, 0, 0.3 + 2.7), body, r=0.12)]
    parts += pk.frame("Face", 3.0, 5.0, 0.07, 0.04, (0, front - 0.01, 3.05), dark)
    # The canopy, curving out from the cabinet's top (its back sits down on it) to a lip over the face.
    canopy = [(1.05, 6.0), (0.4, 6.2), (-0.3, 6.22), (-0.9, 6.14), (-1.3, 5.98), (-1.46, 5.86), (-1.46, 5.76),
              (-1.32, 5.8), (-0.9, 5.94), (-0.3, 6.0), (0.4, 5.9), (1.05, 5.6)]
    parts.append(mk.extrude_shape("Canopy", canopy, 3.3, rot=(90, 0, 90), mat=dark, bevel=0.03))
    # The fare map in its frame, under the canopy.
    board_z = 5.0
    parts += [mk.box("Board", (2.8, 0.04, 0.95), (0, front - 0.03, board_z), mat=white)]
    parts += pk.frame("BoardFrame", 2.92, 1.06, 0.06, 0.07, (0, front - 0.04, board_z), dark)
    y_line = front - 0.06

    def run(name, a, b, mat, w=0.05):
        (x0, z0), (x1, z1) = a, b
        length = math.hypot(x1 - x0, z1 - z0)
        angle = -math.degrees(math.atan2(z1 - z0, x1 - x0))
        return mk.box(name, (length + w, 0.02, w), ((x0 + x1) / 2, y_line, (z0 + z1) / 2), rot=(0, angle, 0), mat=mat)

    routes = [[(-1.25, 4.98), (0.2, 4.98), (0.55, 5.18)],  # the green, round the middle
              [(-1.2, 4.66), (-0.2, 4.84), (0.9, 5.2)],  # the orange, across
              [(0.35, 4.6), (0.35, 5.3)]]  # the blue, up
    stations = []
    for route, mat in zip(routes, lines):
        for a, b in zip(route, route[1:]):
            parts.append(run("Line", a, b, mat))
            stations += [a, b]
    for x, z in sorted(set(stations)):
        parts.append(mk.cylinder("Station", 0.045, 0.03, (x, y_line - 0.01, z), rot=(90, 0, 0), mat=white, verts=10))
        parts.append(mk.cylinder("StationRing", 0.065, 0.02, (x, y_line, z), rot=(90, 0, 0), mat=ink, verts=10))
    parts += pk.label("Title", "きっぷ・ICカード", 0.17, (0, front - 0.06, board_z + 0.36), ink)
    for k, line in enumerate(("影ヶ丘 140", "中央 180", "港 210")):
        parts += pk.label("Fare", line, 0.1, (1.05, front - 0.06, board_z + 0.08 - k * 0.16), ink)
    # The console standing out of the face, its top sloped back, the screen in its bezel on it.
    p1, p2 = (front - 0.5, 3.24), (front + 0.05, 4.02)
    parts.append(mk.extrude_shape("Console", [(front + 0.05, 2.95), (front - 0.5, 3.12), p1, p2], 2.5,
                                  rot=(90, 0, 90), mat=dark, bevel=0.03))
    tilt = math.degrees(math.atan2(p2[0] - p1[0], p2[1] - p1[1]))
    mid = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
    out = (-math.cos(math.radians(tilt)), math.sin(math.radians(tilt)))  # (the slope's outward normal, y and z)
    parts.append(mk.box("Bezel", (2.24, 0.03, 0.82), (0, mid[0] + out[0] * 0.012, mid[1] + out[1] * 0.012),
                        rot=(-tilt, 0, 0), mat=ink, bevel=0.01))
    # Buttons under the console: cancel in red, call in yellow, the rest white.
    red, yellow = pk.plastic("TM_Red", (210, 50, 44)), pk.plastic("TM_Yellow", (236, 196, 40))
    for k, x in enumerate((-0.9, -0.45, 0.0, 0.45, 0.9)):
        parts.append(mk.cylinder("Button", 0.09, 0.07, (x, front - 0.03, 2.72), rot=(90, 0, 0),
                                 mat={0: red, 4: yellow}.get(k, white), verts=12, bevel=0.015))
        parts.append(mk.cylinder("ButtonRim", 0.115, 0.03, (x, front - 0.01, 2.72), rot=(90, 0, 0), mat=chrome, verts=12))
    # The money and the cards.
    parts += [pk.rounded("CoinPlate", (0.5, 0.06, 0.62), (-1.0, front - 0.03, 2.25), chrome, r=0.04),
              mk.box("CoinSlot", (0.06, 0.04, 0.3), (-1.0, front - 0.07, 2.3), mat=ink),
              pk.rounded("NoteMouth", (0.86, 0.08, 0.13), (0.15, front - 0.04, 2.3), ink, r=0.03),
              mk.torus("CardRing", 0.27, 0.03, (1.05, front - 0.03, 2.28), rot=(90, 0, 0), mat=chrome, major_segments=24,
                       minor_segments=6)]
    for k, (body_text, x) in enumerate((("硬貨", -1.0), ("紙幣", 0.15), ("IC", 1.05))):
        parts += pk.label("Hint", body_text, 0.09, (x, front - 0.012, 1.94 - (0.02 if k == 0 else 0.0)), ink)
    # The speaker grille.
    parts.append(mk.box("Grille", (0.56, 0.03, 0.3), (-1.0, front - 0.02, 1.68), mat=ink, bevel=0.01))
    for k in range(4):
        parts.append(mk.box("GrilleBar", (0.5, 0.03, 0.025), (-1.0, front - 0.04, 1.58 + k * 0.066), mat=chrome))
    # The ticket outlet sunk behind its lip, the flap over it; the change cup.
    parts += pk.frame("Outlet", 1.4, 0.52, 0.07, 0.1, (-0.3, front - 0.05, 1.08), chrome)
    parts += [mk.box("OutletMouth", (1.28, 0.06, 0.38), (-0.3, front - 0.02, 1.08), mat=ink),
              mk.box("Flap", (1.24, 0.02, 0.2), (-0.3, front - 0.07, 1.2), rot=(18, 0, 0), mat=smoke),
              pk.rounded("Cup", (0.8, 0.36, 0.38), (1.0, front - 0.13, 1.06), chrome, r=0.08),
              mk.box("CupHollow", (0.64, 0.24, 0.18), (1.0, front - 0.18, 1.14), mat=ink, bevel=0.03)]
    # The sides: a seam where the front's panel meets them, a vent low at the back.
    for sx in (-1, 1):
        parts.append(pk.seam("Seam", (sx * 1.605, -0.7, 0.35), (sx * 1.605, -0.7, 5.62), dark))
        for obj in pk.louvres("Vent", 0, 0, 0, 0.9, 0.7, dark, count=5):
            obj.data.transform(obj.matrix_basis)
            obj.matrix_basis = Matrix.Translation((sx * 1.62, 0.45, 1.0)) @ Matrix.Rotation(math.radians(-90 * sx), 4, "Z")
            parts.append(obj)
    glows = [mk.box("Screen", (2.0, 0.03, 0.66), (0, mid[0] + out[0] * 0.03, mid[1] + out[1] * 0.03), rot=(-tilt, 0, 0),
                    mat=pk.glow("TM_Screen", (120, 200, 255), 3)),
             mk.box("HoodLamp", (3.0, 0.3, 0.04), (0, -1.0, 5.885), rot=(18, 0, 0), mat=pk.glow("TM_Lamp", (240, 244, 255), 3)),
             mk.box("NoteRim", (0.96, 0.03, 0.22), (0.15, front - 0.015, 2.3), mat=pk.glow("TM_NoteLit", (90, 230, 120), 3)),
             mk.cylinder("CardPad", 0.24, 0.02, (1.05, front - 0.025, 2.28), rot=(90, 0, 0), verts=20,
                         mat=pk.glow("TM_Card", (80, 170, 255), 3)),
             mk.cylinder("Here", 0.05, 0.03, (-0.2, y_line - 0.02, 4.84), rot=(90, 0, 0), verts=10,
                         mat=pk.glow("TM_Here", (255, 60, 50), 3))]
    return parts, glows


@prop("StationSignHanging", pivot="centre", material="Metal", collide=False, texture=1024, set="Tokyo")
def station_sign_hanging():
    """A lit double-faced platform sign hung on two rods from the ceiling: a slim aluminium box with
    rounded ends, each face a lit panel in its frame with the line's colour band, the platform
    roundels and のりば 1・2 / Platforms with arrows either way; the rods' turnbuckles and their
    ceiling plates."""
    frame = pk.metal("SH_Alu", (150, 154, 160), (186, 190, 196), rough=0.3, metallic=0.8)
    dark = pk.metal("SH_Frame", (30, 30, 34), (46, 46, 50), rough=0.4, metallic=0.4)
    ink = pk.plastic("SH_Ink", (20, 22, 30))
    band = pk.plastic("SH_Band", (40, 140, 70))
    white = pk.plastic("SH_White", (246, 246, 240))
    parts = [pk.rounded("Box", (10.3, 0.56, 1.9), (0, 0, 0), dark, r=0.12),
             mk.box("Spine", (10.32, 0.1, 0.08), (0, 0, 0.92), mat=frame)]
    for x in (-4.2, 4.2):
        parts += [mk.cylinder("Rod", 0.05, 2.2, (x, 0, 2.08), mat=frame, verts=10),
                  mk.box("Lug", (0.3, 0.12, 0.2), (x, 0, 1.02), mat=frame, bevel=0.02),
                  mk.cylinder("Turnbuckle", 0.08, 0.3, (x, 0, 1.7), mat=frame, verts=8),
                  mk.cylinder("CeilPlate", 0.3, 0.08, (x, 0, 3.31), mat=dark, verts=16, bevel=0.02)]
    glows = []
    for side in (1, -1):
        y = -side * 0.285
        rot = (90, 0, 0 if side > 0 else 180)
        parts += pk.frame("Rim", 10.0, 1.66, 0.08, 0.04, (0, y - side * 0.01, 0), frame, rot=(0, 0, 0))
        glows.append(mk.box("Face", (9.84, 0.02, 1.5), (0, y, 0), mat=pk.glow("SH_Face", (236, 238, 232), 2.5)))
        yy = y - side * 0.025
        parts.append(mk.box("Band", (9.84, 0.01, 0.16), (0, yy + side * 0.008, -0.62), mat=band))
        for k, n in enumerate(("1", "2")):
            cx = (-4.2 + k * 0.85) * side
            parts += [mk.cylinder("Roundel", 0.3, 0.01, (cx, yy + side * 0.006, 0.1), rot=(90, 0, 0), mat=band, verts=20)]
            parts += pk.label("Num", n, 0.36, (cx, yy - side * 0.002, 0.1), white, rot=rot)
        parts += pk.label("Main", "のりば", 0.5, (-1.0 * side, yy, 0.22), ink, rot=rot)
        parts += pk.label("En", "Platforms 1・2", 0.26, (-1.0 * side, yy, -0.32), ink, rot=rot)
        parts += pk.label("ArrowL", "←", 0.7, (-2.75 * side, yy, 0.05), ink, rot=rot)
        parts += pk.label("ArrowR", "→", 0.7, (3.9 * side, yy, 0.05), ink, rot=rot)
        parts += pk.label("Exit", "出口 Exit", 0.24, (2.6 * side, yy, 0.05), ink, rot=rot)
    return parts, glows


@prop("PlatformBench", pivot="bottom", material="Metal", collide=True, texture=512, set="Tokyo")
def platform_bench():
    """A platform bench: four moulded seats on a steel beam and two legs."""
    steel = pk.metal("PB_Steel", (80, 82, 88), (110, 112, 118))
    seat = pk.plastic("PBe_Seat", (60, 110, 170))
    parts = [mk.box("Beam", (6.2, 0.3, 0.3), (0, 0.1, 1.5), mat=steel)]
    for x in (-2.4, 2.4):
        parts += [mk.box("Leg", (0.3, 0.3, 1.5), (x, 0.1, 0.75), mat=steel), mk.box("Foot", (0.6, 1.2, 0.1), (x, 0.1, 0.05),
                                                                                 mat=steel)]
    for k in range(4):
        x = -2.25 + k * 1.5
        parts += [pk.rounded("Seat", (1.35, 1.3, 0.2), (x, -0.1, 1.75), seat, r=0.1),
                  pk.rounded("Back", (1.35, 0.2, 1.4), (x, 0.55, 2.5), seat, r=0.1)]
    return parts, []


@prop("CoinLockers", pivot="bottom", material="Metal", collide=True, texture=1024, set="Tokyo")
def coin_lockers():
    """A bank of coin lockers 6 wide: doors of three sizes with numbers and lock panels, the
    payment panel with its screen in the middle, a header sign."""
    body = pk.paint("CL_Body", (200, 204, 208), rough=0.3, wear=10)
    door = pk.paint("CL_Door", (170, 186, 200), rough=0.3, wear=8)
    dark = pk.metal("CL_Dark", (40, 42, 46), (60, 62, 66))
    white = pk.plastic("CL_White", (244, 244, 240))
    ink = pk.plastic("CL_Ink", (24, 24, 30))
    parts = [pk.rounded("Body", (6.0, 2.6, 6.8), (0, 0, 3.5), body, r=0.06),
             mk.box("Header", (6.0, 0.1, 0.6), (0, -1.32, 6.6), mat=pk.plastic("CL_Header", (30, 60, 130)))]
    parts += pk.label("Title", "コインロッカー COIN LOCKERS", 0.22, (0, -1.38, 6.6), white)
    n = 1
    for col, x in enumerate((-2.25, -0.75, 2.25)):
        rows = (5, 3, 4)[col]
        h = 6.0 / rows
        for r in range(rows):
            z = 0.3 + h * (r + 0.5)
            parts.append(mk.box("Door", (1.4, 0.06, h - 0.1), (x, -1.32, z), mat=door, bevel=0.02))
            parts.append(mk.box("Plate", (0.4, 0.03, 0.2), (x - 0.4, -1.36, z + h / 2 - 0.25), mat=white))
            parts += pk.label("Num", str(n), 0.14, (x - 0.4, -1.39, z + h / 2 - 0.25), ink)
            parts.append(mk.box("Lock", (0.25, 0.05, 0.35), (x + 0.5, -1.37, z), mat=dark))
            n += 1
    parts.append(mk.box("PayPanel", (1.4, 0.08, 6.0), (0.75, -1.32, 3.3), mat=dark))
    glows = [mk.box("Screen", (1.0, 0.05, 0.8), (0.75, -1.38, 4.4), mat=pk.glow("CL_Screen", (120, 200, 255), 3)),
             mk.box("Reader", (0.6, 0.05, 0.6), (0.75, -1.38, 3.3), mat=pk.glow("CL_Reader", (80, 180, 255), 3))]
    return parts, glows


@prop("StationClock", pivot="centre", material="Metal", collide=False, texture=1024, set="Tokyo")
def station_clock():
    """A double-faced station clock hung from the ceiling on its rod (the kept box: 2.6 across, 0.68
    deep, 4.9 from the canopy to the case's foot): a deep round case with a rolled rim, white backlit
    faces under a bezel ring, a minute track of sixty ticks with bold hour bars, the station's
    number plate, black hands with a red seconds hand and its counterweight; a clamp collar, the
    rod, and the canopy on the ceiling."""
    case = pk.metal("SC_Case", (30, 30, 34), (48, 48, 52), rough=0.35, metallic=0.5)
    chrome = pk.chrome("SC_Chrome")
    ink = pk.plastic("SC_Ink", (18, 18, 20))
    red = pk.plastic("SC_Red", (210, 30, 36))
    R, cz, depth = 1.3, -1.15, 0.56
    face_r = R - 0.16
    parts = [mk.cylinder("Case", R - 0.04, depth, (0, 0, cz), rot=(90, 0, 0), mat=case, verts=48, bevel=0.06),
             mk.cylinder("Collar", 0.18, 0.3, (0, 0, cz + R + 0.1), mat=case, verts=14, bevel=0.02),
             mk.cylinder("Rod", 0.07, 2.1, (0, 0, cz + R + 1.25), mat=chrome, verts=12),
             mk.cylinder("Nut", 0.11, 0.1, (0, 0, cz + R + 0.3), mat=chrome, verts=6),
             mk.lathe("Canopy", [(0.0, 2.3), (0.32, 2.3), (0.32, 2.35), (0.26, 2.45), (0.0, 2.45)], (0, 0, 0), mat=case, segments=20)]
    glows = []
    for side in (1, -1):
        y = -side * (depth / 2 + 0.005)
        ring_y = -side * (depth / 2 + 0.01)
        parts.append(mk.torus("Bezel", R - 0.1, 0.04, (0, ring_y, cz), rot=(90, 0, 0), mat=chrome, major_segments=48,
                              minor_segments=6))
        glows.append(mk.cylinder("Face", face_r, 0.01, (0, y, cz), rot=(90, 0, 0), mat=pk.glow("SC_Face", (244, 244, 238), 2),
                                 verts=48))
        yy = y - side * 0.008
        for k in range(60):
            a = math.radians(k * 6)
            hour = k % 5 == 0
            length = 0.24 if hour else 0.07
            width = 0.08 if hour else 0.018
            r = face_r - 0.06 - length / 2
            parts.append(mk.box("Tick", (width, 0.01, length), (math.sin(a) * r * side, yy, cz + math.cos(a) * r),
                                rot=(0, k * 6 * side, 0), mat=ink))
        parts += pk.label("Plate", "KAGEGAOKA", 0.07, (0, yy - side * 0.002, cz + 0.42), ink,
                          rot=(90, 0, 0 if side > 0 else 180))
        hz = yy - side * 0.012
        for nm, ln, wd, ang, m, dz in (("Hour", 0.62, 0.09, 52, ink, 0.0), ("Minute", 0.92, 0.06, -20, ink, -0.012),
                                       ("Second", 0.98, 0.02, 165, red, -0.024)):
            a = math.radians(ang)
            off = ln / 2 - 0.12
            parts.append(mk.box(nm, (wd, 0.012, ln), (math.sin(a) * off * side, hz - side * -dz, cz + math.cos(a) * off),
                                rot=(0, ang * side, 0), mat=m))
        parts += [mk.cylinder("Weight", 0.06, 0.012, (math.sin(math.radians(345)) * 0.22 * side, hz - side * 0.024,
                                                      cz + math.cos(math.radians(345)) * 0.22), rot=(90, 0, 0), mat=red, verts=10),
                  mk.cylinder("Pin", 0.06, 0.04, (0, hz - side * 0.01, cz), rot=(90, 0, 0), mat=ink, verts=12)]
    return parts, glows
