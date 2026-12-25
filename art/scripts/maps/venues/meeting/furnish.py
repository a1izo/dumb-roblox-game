"""The war room's furnishings: the round table and its twelve chairs, Zero's screen wall with its
speaker columns and red neon, the case wall of pinned photographs and red string round the
evidence board, the west wall's bookcases, sideboard and clock, radiators under the windows, the
corners' club chairs, globe, drinks trolley and old case files; the sconces and lamps. The anchors
for what the game builds (the screen, the board, the seats, the Specters' spots) go in here too."""

import math
import random

from maps import kit, shopfronts
from maps.venues.meeting import plan as P

IN = P.IN
CHAIR_SCALE = 1.3  # src/shared/Seating.luau's SCALE

# What is pinned up round the evidence board: pieces of the BoardArt sheet (its pixels: left, top, right, foot), notes,
# parts of the precincts' map and the towers' drawing. (They were blank white cards, 2026-12-25.)
CARDS = ((160, 805, 286, 971), (20, 22, 180, 124), (406, 801, 484, 906), (560, 830, 760, 996), (28, 847, 133, 988),
         (336, 22, 500, 124), (190, 14, 340, 240), (314, 924, 470, 997), (312, 798, 387, 894), (770, 822, 930, 996),
         (550, 304, 986, 490), (166, 130, 330, 240))


def table(s):
    s.prop("WarTable", 0.0, 0.0, 0.0)
    # Round colliders for the table (the prop does not collide): six turned bars make a disc.
    for k in range(6):
        s.collider((0.0, 1.65, 0.0), (2 * P.TABLE_R, 3.3, 7.0), k * 30.0, True, "Wood")
    # The chairs at 1.3 (shop overhaul, 2026-10-21): everyone sits in them for a meeting now, and an R6 body is four
    # studs across with its arms, so the arms rest on the chair's arms instead of through them.
    for x, z, rot in P.chairs():
        s.prop("WarChair", x, z, rot, CHAIR_SCALE)
    for k, (x, z, rot) in enumerate(P.seats()):
        s.anchor(f"seat{k + 1}", x, 0.0, z, rot)
        s.spawn(x, z, 0.0, rot=rot)
    s.anchor("centre", 0.0, 0.0, 0.0, 0.0)


def screen_wall(s):
    x, y, z, rot, w, h = P.SCREEN
    s.anchor("screen", x, y, z, rot, w=w, h=h)
    face = -IN
    # The bezel round the game's screen, a dais of shadow under it, the red neon either side.
    for bx in (-w / 2 - 0.7, w / 2 + 0.7):
        s.box("BlackMetal", (bx, y, face + 0.35), (1.4, h + 2.8, 0.7), collide=True, query=False)
    for by in (y - h / 2 - 0.7, y + h / 2 + 0.7):
        s.box("BlackMetal", (0.0, by, face + 0.35), (w + 2.8, 1.4, 0.7), collide=True, query=False)
    s.box("Screen", (0.0, y, face + 0.05), (w + 0.2, h + 0.2, 0.1))
    for nx in (-w / 2 - 1.7, w / 2 + 1.7):
        s.box("NeonRed", (nx, y, face + 0.15), (0.16, h + 1.0, 0.16))
        s.light("point", (nx, y, face + 1.4), (255, 40, 60), 12, 0.7)
    for sx in (-1, 1):
        s.prop("SpeakerColumn", sx * P.SPEAKERS[0], P.SPEAKERS[1], 180.0)  # (to the room, not the wall)
    s.box("Brass", (0.0, 2.2, face + 0.08), (7.0, 0.9, 0.12))
    s.sign((0.0, 2.2, face + 0.16), 180, 6.6, 0.75, "WAR ROOM", "SpecialElite", (30, 22, 14), None)


def case_wall(s):
    """The east wall: the board (the game's), and round it photographs, clippings and index cards
    pinned to the damask, red string strung between the pins."""
    x, y, z, rot, w, h = P.BOARD
    s.anchor("board", x, y, z, rot, w=w, h=h)
    # (Proud of the wainscot's face, IN - 0.08: flush, the two drew over each other and flickered.)
    face = IN - 0.12
    rng = random.Random(55)
    pins = []
    for k, (zc, yc) in enumerate(((14.5, 8.5), (19.5, 6.0), (16.0, 4.0), (21.5, 9.5), (13.5, 10.5), (18.5, 11.0),
                                  (-13.0, 9.0), (-15.5, 5.5), (-12.0, 4.2), (-16.3, 11.0), (24.3, 5.0), (13.0, 6.5))):
        left, top, right, foot = CARDS[k]
        size = 2.35 if right - left > foot - top else 2.7
        wz, hy = size * min(1.0, (right - left) / (foot - top)), size * min(1.0, (foot - top) / (right - left))
        tilt = math.radians(rng.uniform(-6, 6))
        # (Each pinned over the last, a hair proud of it: overlapping in one plane they flickered.)
        lay = face - 0.02 * k

        def at(u, v):
            du, dv = u * wz / 2, v * hy / 2
            return (lay, yc + dv * math.cos(tilt) + du * math.sin(tilt), zc + du * math.cos(tilt) - dv * math.sin(tilt))

        u0, u1, v0, v1 = left / 1024, right / 1024, 1 - foot / 1024, 1 - top / 1024
        shopfronts.facing_quad(s, "BoardArt", [at(-1, -1), at(1, -1), at(1, 1), at(-1, 1)], (-1, 0, 0),
                               [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        pin = (lay - 0.1, yc + hy / 2 - 0.2, zc)
        s.box("RedTrim", pin, (0.14, 0.14, 0.14))
        pins.append(pin)
    board_pins = [(face - 0.12, y + h / 2 - 0.6, z + w / 2 - 0.8), (face - 0.12, y - h / 2 + 0.8, z + w / 2 - 1.2),
                  (face - 0.12, y + h / 2 - 0.9, z - w / 2 + 0.8), (face - 0.12, y - 1.0, z - w / 2 + 1.0)]
    links = [(0, 1), (1, 2), (0, 4), (4, 5), (3, 5), (2, 10), (6, 7), (7, 8), (6, 9)]
    for a, b in links:
        s.tube("RedString", pins[a], pins[b], 0.025, 4)
    for k, bp in enumerate(board_pins):
        target = pins[(0, 2, 6, 8)[k]]
        s.tube("RedString", bp, target, 0.025, 4)


def west_wall(s):
    x = -IN
    s.prop("Sideboard", x + 1.3, 0.0, -90.0)
    for z in (-7.8, -12.4, 7.8, 12.4):
        s.prop("BookcaseTall", x + 0.95, z, -90.0)
    s.prop("WallClock", x + 0.3, 0.0, -90.0, 1.0, 9.6)
    s.prop("BankerLamp", x + 1.6, -3.4, -90.0, 1.0, 4.88)  # on the sideboard (4.88 tall since its rebuild)
    for z in (-22.0, 22.0):
        s.prop("FilingCabinet", x + 1.1, z, -90.0)


def south_wall(s):
    z = IN
    for x in P.WINDOWS:
        s.prop("Radiator", x, z - 0.45, 0.0)
    # The corners: club chairs round the trolley, the globe.
    s.prop("ClubChair", -23.5, 24.0, 150.0)
    s.prop("ClubChair", -26.0, 17.5, 110.0)
    s.prop("DrinksTrolley", -26.8, 24.5, 90.0)
    s.prop("FloorLamp", -26.8, 12.8, 0.0)
    s.prop("FloorGlobe", 25.0, 24.0, 30.0)
    s.prop("FloorLamp", 26.8, 18.5, 0.0)


def corners(s):
    s.prop("CaseFiles", 26.5, -26.8, 190.0)
    s.prop("CaseFiles", -26.4, -26.6, 170.0)
    s.prop("FloorLamp", -24.0, -26.8, 0.0)


def lights(s):
    y = 8.0
    for zz in (-18.7, 27.6):
        kit.sconce(s, IN - 0.05, y, zz, 90, range_=14, brightness=0.8)
    for xx in (-9.5, 9.5):
        kit.sconce(s, xx, y, IN - 0.05, 0, range_=14, brightness=0.8)
    for zz in (-19.0, 19.0):
        kit.sconce(s, -IN + 0.05, y, zz, -90, range_=14, brightness=0.8)
    for xx in (-25.0, 25.0):
        kit.sconce(s, xx, y, -IN + 0.05, 180, range_=14, brightness=0.8)
    # A red glow under the wainscot rail, round the room (between its features).
    for (ax, az), (bx, bz) in (((-28.8, -29.35), (-17.5, -29.35)), ((17.5, -29.35), (28.8, -29.35)),
                               ((-28.8, 29.35), (28.8, 29.35)), ((-29.35, -28.8), (-29.35, 28.8)),
                               ((29.35, -18.5), (29.35, -10.0)), ((29.35, 10.0), (29.35, 28.8))):
        s.box("NeonRed", ((ax + bx) / 2, 0.85, (az + bz) / 2), (max(0.1, abs(bx - ax)), 0.1, max(0.1, abs(bz - az))))
    # Its light comes from the strip: lamps just off the wall, not hanging in the room.
    for x, z in ((0.0, 28.7), (-28.7, 0.0), (28.7, 20.0)):
        s.light("point", (x, 1.0, z), (255, 40, 60), 12, 0.5)


def spots(s):
    for k, (x, z, rot) in enumerate(P.gallery_spots()):
        s.anchor(f"gallery{k + 1}", x, P.GALLERY_Y, z, rot)


def build(s):
    table(s)
    screen_wall(s)
    case_wall(s)
    west_wall(s)
    south_wall(s)
    corners(s)
    lights(s)
    spots(s)
