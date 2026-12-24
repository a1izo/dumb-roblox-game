"""Tokyo's metro remade (2026-12-24, the owner's quality pass): the head car and the middle car of the trains that come and go,
and the case opening's car with one door open on its inside, all one design, with that door's leaf. They were white boxes
with dark patches stuck on. Now: brushed steel sides pressed with ribs, the line's purple band, windows that are openings in
the wall (a rubber frame with round corners, the lit inside behind it with its seats, poles and straps), sliding doors set
back in their pockets, a roof with shoulders, bogies with wheels.

Each keeps its old box and pivot (the platforms, the track and the opening are laid out on them). Front at -Y, on z = 0."""

import math

import modelkit as mk
import propkit as pk
from buildkit import Build, ink, ring_mesh, round_rect, steel
from props import prop

L, W, H = 51.0, 8.8, 11.8
HALF = L / 2
OUT = W / 2  # the outer face of the sides
IN = OUT - 0.26  # their inner face
SILL, HEAD = 5.0, 8.2  # the windows' bottom and top
DOOR_TOP = 8.9
EAVES = 10.3  # where the roof's shoulder starts
DOORS = [-HALF + 6.5 + 12.6 * k for k in range(4)]
WINDOWS = [(-HALF + 2.0, 1.7)] + [(y + 6.3, 3.7) for y in DOORS[:3]] + [(HALF - 3.1, 1.9)]  # (middle, width)
DOOR_Y = DOORS[1]  # the opening's open doorway


def _mats(p):
    # (dark steel on purpose: the station's lamps stand right over the cars and bleached a paler one to white)
    return dict(
        steel=steel(p + "_Steel", 90, 0.4, 0.75), plate=steel(p + "_Plate", 66, 0.45, 0.75), leaf=steel(p + "_Leaf", 104, 0.36, 0.75),
        band=ink(p + "Band_Paint", (104, 52, 168), 0.35), pale=ink(p + "Pale_Paint", (186, 158, 220), 0.4),
        rubber=ink(p + "Rubber_Plastic", (15, 15, 17), 0.7), trim=ink(p + "Trim_Plastic", (30, 31, 35), 0.6),
        cream=ink(p + "Cream_Plastic", (150, 148, 138), 0.55), seat=pk.paint(p + "Seat_Cloth", (132, 34, 48), rough=0.9),
        pole=steel(p + "_Pole", 140, 0.2, 0.9), white=ink(p + "White_Plastic", (184, 184, 176), 0.5),
        yellow=ink(p + "Yellow_Paint", (236, 190, 40), 0.5), red=ink(p + "Red_Plastic", (150, 24, 24), 0.4),
        ink=ink(p + "Ink_Paint", (24, 24, 30), 0.5),
        lit=pk.glow(p + "Lit", (96, 99, 92), 1.0), amber=pk.glow(p + "Dest", (255, 160, 60), 3))


def _gasket(b, sx, x, y, z, w, h, mat, r=0.34, edge=0.17, deep=0.22, lift=0.035):
    """A window's rubber: a black frame with round inner corners, its square outer edge lapping the wall."""
    inner = round_rect(w, h, r, 4)
    corner = [(w / 2 + edge, h / 2 + edge), (-w / 2 - edge, h / 2 + edge), (-w / 2 - edge, -h / 2 - edge), (w / 2 + edge, -h / 2 - edge)]
    outer = [corner[k // 5] for k in range(20)]
    import bmesh

    bm = bmesh.new()
    front = [[bm.verts.new((x + sx * lift, y + a, z + c)) for a, c in line] for line in (outer, inner)]
    back = [bm.verts.new((x - sx * deep, y + a, z + c)) for a, c in inner]
    rim = [bm.verts.new((x, y + a, z + c)) for a, c in outer]
    for k in range(20):
        n = (k + 1) % 20
        for a, c in ((front[0], front[1]), (front[1], back), (rim, front[0])):
            quad = [a[k], a[n], c[n], c[k]]
            if (quad[0].co - quad[1].co).length < 1e-6:
                quad = quad[1:]
            bm.faces.new(quad)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.faces[0].normal.x * sx < 0 and abs(bm.faces[0].normal.x) > 0.5:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    b.add(mk._obj_from_bm("Gasket", bm, mat))


def _pocket(b, m, sx, y, w, busy):
    """What is seen through a closed window: the lit far side of the car, dark against it the seat's back, a pole, the
    straps on their rail and a hanging advert."""
    back = sx * 3.32
    a, c = max(-HALF + 0.35, y - w / 2 - 2.2), min(HALF - 0.35, y + w / 2 + 2.2)
    b.lit(mk.box("Lit", (0.04, c - a, HEAD - SILL + 0.9), (back, (a + c) / 2, (SILL + HEAD) / 2), mat=m["lit"]))
    x = sx * 3.62
    b.box("SeatTop", (x - 0.16, max(a, y - w / 2 - 1.2), SILL - 0.3), (x + 0.16, min(c, y + w / 2 + 1.2), SILL + 0.5), m["seat"], bevel=0.05)
    b.box("StrapRail", (x - 0.03, y - w / 2 - 0.1, HEAD - 0.34), (x + 0.03, y + w / 2 + 0.1, HEAD - 0.28), m["trim"])
    n = max(2, round(w / 0.75))
    for k in range(n):
        sy = y - w / 2 + (k + 0.5) * w / n
        b.box("Strap", (x - 0.02, sy - 0.05, HEAD - 0.85), (x + 0.02, sy + 0.05, HEAD - 0.3), m["trim"])
        b.add(mk.torus("StrapRing", 0.13, 0.03, (x, sy, HEAD - 0.98), rot=(0, 90, 0), mat=m["trim"], major_segments=8, minor_segments=3))
    if busy:
        b.box("Pole", (x - 0.05, y + w * 0.22 - 0.05, SILL - 0.2), (x + 0.05, y + w * 0.22 + 0.05, HEAD + 0.2), m["trim"])
        b.box("Hanging", (x - 0.06, y - w * 0.3 - 0.5, HEAD - 0.85), (x - 0.02, y - w * 0.3 + 0.5, HEAD - 0.05), m["pale"])


def _leaf(b, m, sx, x, y, z0, z1, lit=True):
    """One sliding door leaf, 2.18 wide, its window lit from inside."""
    b.box("Leaf", (x - 0.05, y - 1.09, z0), (x + 0.05, y + 1.09, z1), m["leaf"], bevel=0.015)
    f = x + sx * 0.05
    zc, w, h = 6.55, 1.3, 2.9
    if lit:
        b.lit(mk.box("Lit", (0.02, w + 0.1, h + 0.1), (f, y, zc), mat=m["lit"]))
        b.box("PoleShade", (f + sx * 0.008, y - 0.33, zc - h / 2), (f + sx * 0.014, y - 0.24, zc + h / 2), m["trim"])
    _gasket(b, sx, f, y, zc, w, h, m["rubber"], r=0.26, edge=0.1)
    b.box("LeafBand", (f, y - 1.08, 3.35), (f + sx * 0.012, y + 1.08, 4.05), m["band"])
    b.box("LeafLine", (f, y - 1.08, 4.2), (f + sx * 0.012, y + 1.08, 4.28), m["pale"])


def _door(b, m, sx, y):
    """A closed doorway: two leaves set back in the side, the rubber between them, rail, step, lamp and stickers."""
    x = sx * (OUT - 0.17)
    for s in (-1, 1):
        _leaf(b, m, sx, x, y + s * 1.1, 1.55, DOOR_TOP)
        b.box("Reveal", (sx * IN, y + s * 2.2, 1.5), (sx * (OUT + 0.02), y + s * 2.24, DOOR_TOP), m["rubber"])
        b.box("Pull", (x + sx * 0.052, y + s * 0.34 - 0.05, 4.5), (x + sx * 0.06, y + s * 0.34 + 0.05, 4.95), m["trim"])
        b.add(mk.cylinder("Mind", 0.13, 0.01, (x + sx * 0.056, y + s * 0.8, 4.72), rot=(0, 90, 0), mat=m["yellow"], verts=9))
    b.box("Meet", (x - 0.06, y - 0.045, 1.55), (x + sx * 0.075, y + 0.045, DOOR_TOP), m["rubber"])
    _door_trim(b, m, sx, y)


def _door_trim(b, m, sx, y):
    b.box("DoorRail", (sx * (OUT - 0.2), y - 2.24, DOOR_TOP - 0.06), (sx * (OUT + 0.035), y + 2.24, DOOR_TOP + 0.08), m["rubber"])
    b.box("Step", (sx * (OUT - 0.26), y - 2.2, 1.4), (sx * (OUT + 0.05), y + 2.2, 1.55), m["plate"], bevel=0.02)
    b.add(mk.cylinder("DoorLamp", 0.1, 0.06, (sx * (OUT + 0.02), y + 1.7, DOOR_TOP + 0.24), rot=(0, 90, 0), mat=m["red"], verts=12))


def _side(b, m, sx, hollow=None, skip=None):
    """One side of the car. `hollow`: (y0, y1) where the inside is really there (no lit backs behind its windows);
    `skip`: the doorway left open."""
    lo, hi = sx * IN, sx * OUT
    edges = [-HALF] + [e for y in DOORS for e in (y - 2.2, y + 2.2)] + [HALF]
    b.box("Cant", (lo, -HALF, DOOR_TOP), (hi, HALF, EAVES), m["steel"])
    for a, c in zip(edges[::2], edges[1::2]):
        win = next((q for q in WINDOWS if a < q[0] < c), None)
        y, w = win
        b.box("Low", (lo, a, 1.4), (hi, c, SILL), m["steel"])
        b.box("Over", (lo, a, HEAD), (hi, c, DOOR_TOP), m["steel"])
        b.box("PostA", (lo, a, SILL), (hi, y - w / 2, HEAD), m["steel"])
        b.box("PostB", (lo, y + w / 2, SILL), (hi, c, HEAD), m["steel"])
        z, h = (SILL + HEAD) / 2, HEAD - SILL
        _gasket(b, sx, hi, y, z, w, h, m["rubber"])
        if w > 3:  # (the sash's middle bar: the top light tips in)
            b.box("Bar", (hi - sx * 0.16, y - w / 2, HEAD - 0.92), (hi - sx * 0.04, y + w / 2, HEAD - 0.82), m["rubber"])
        if not (hollow and hollow[0] < y < hollow[1]):
            _pocket(b, m, sx, y, w, w > 3)
        f = hi + sx * 0.02
        for zz in (1.95, 2.25, 2.55, 2.85):
            b.box("Rib", (hi - sx * 0.01, a + 0.12, zz), (f, c - 0.12, zz + 0.07), m["leaf"])
        b.box("Band", (hi - sx * 0.01, a, 3.35), (hi + sx * 0.012, c, 4.05), m["band"])
        b.box("Line", (hi - sx * 0.01, a, 4.2), (hi + sx * 0.012, c, 4.28), m["pale"])
        for yy in (a + 0.02, c - 0.02):
            b.box("Edge", (hi - sx * 0.02, yy - 0.02, 1.5), (hi + sx * 0.03, yy + 0.02, DOOR_TOP), m["plate"])
    b.box("TopBand", (hi - sx * 0.01, -HALF + 0.2, 9.62), (hi + sx * 0.012, HALF - 0.2, 9.86), m["band"])
    for y in DOORS:
        if y != skip:
            _door(b, m, sx, y)
        else:
            _door_trim(b, m, sx, y)
    # the car's number, the line's round badge and the lit destination over the middle window
    face = 90 * sx
    b.words("Number", "影-1207", 0.42, (hi + sx * 0.02, WINDOWS[3 if sx > 0 else 1][0], 4.6), m["ink"], rot=(90, 0, face))
    y = WINDOWS[2][0]
    b.box("DestBox", (hi - sx * 0.01, y - 1.5, 8.42), (hi + sx * 0.03, y + 1.5, 8.98), m["rubber"], bevel=0.01)
    b.lit(pk.text("Dest", "影ヶ丘", 0.4, (hi + sx * 0.036, y - sx * 0.7, 8.7), m["amber"], rot=(90, 0, face)),
          pk.text("Dest2", "各停", 0.3, (hi + sx * 0.036, y + sx * 0.7, 8.7), m["amber"], rot=(90, 0, face)))


def _roof(b, m, units, top):
    half = [(OUT, EAVES), (OUT, EAVES + 0.35), (OUT - 0.12, EAVES + 0.72), (OUT - 0.45, EAVES + 1.05), (OUT - 1.1, EAVES + 1.3), (OUT - 2.4, EAVES + 1.46), (0.0, H)]
    pts = half + [(-x, z) for x, z in half[-2::-1]]
    b.add(ring_mesh("Roof", [[(x, y, z) for x, z in pts] for y in (-HALF, HALF)], m["steel"], close=True))
    for sx in (-1, 1):
        b.box("Gutter", (sx * (OUT - 0.02), -HALF, EAVES - 0.05), (sx * (OUT + 0.05), HALF, EAVES + 0.05), m["plate"], bevel=0.015)
        b.box("Walk", (sx * 1.5, -HALF + 1, H - 0.12), (sx * 1.9, HALF - 1, min(top, H + 0.06)), m["plate"])
    if not units:  # (the opening's car: a cable duct down the middle, up to its old height)
        b.box("Duct", (-0.5, -HALF + 1, H - 0.1), (0.5, HALF - 1, top), m["plate"], bevel=0.05)
    for k in range(units):
        y = -HALF + 10 + k * 15.5
        b.add(pk.rounded("AC", (4.6, 5.0, top - H + 0.3), (0, y, (top + H - 0.3) / 2), m["plate"], r=0.16))
        for s in (-1, 1):
            b.add(mk.cylinder("Fan", 0.9, 0.05, (0, y + s * 1.2, top - 0.03), mat=m["trim"], verts=20), mk.torus("FanRim", 0.92, 0.04, (0, y + s * 1.2, top - 0.02), mat=m["steel"], major_segments=16, minor_segments=3))


def _under(b, m, low):
    b.box("Frame", (-OUT + 0.4, -HALF + 0.6, 0.95), (OUT - 0.4, HALF - 0.6, 1.45), m["trim"])
    for a, c, d in ((-13.4, -9.0, 0.1), (-7.6, -2.0, 0.0), (0.4, 3.0, 0.15), (4.4, 10.6, 0.0)):  # (the boxes hung between the bogies)
        b.box("Gear", (-OUT + 0.55, a, 0.25 + d), (OUT - 0.55, c, 1.0), m["trim"], bevel=0.05)
        for sx in (-1, 1):
            b.box("GearLid", (sx * (OUT - 0.56), a + 0.2, 0.42 + d), (sx * (OUT - 0.52), c - 0.2, 0.86), m["plate"])
    for y in (-HALF + 5.2, HALF - 5.2):
        for sx in (-1, 1):
            b.add(pk.rounded("BogieSide", (0.34, 6.0, 0.5), (sx * (OUT - 0.7), y, 0.95), m["trim"], r=0.08))
            for yy in (y - 1.9, y + 1.9):
                b.add(mk.cylinder("Wheel", 0.85, 0.34, (sx * (OUT - 1.1), yy, low + 0.85), rot=(0, 90, 0), mat=m["plate"], verts=16), mk.cylinder("AxleBox", 0.3, 0.3, (sx * (OUT - 0.62), yy, low + 0.85), rot=(0, 90, 0), mat=m["trim"], verts=12))
                b.box("Spring", (sx * (OUT - 0.85), yy - 0.7, 1.05), (sx * (OUT - 0.55), yy - 0.45, 1.4), m["plate"])


def _end(b, m, y, s):
    """A flat end: the wall and the black surround of the gangway to the next car."""
    b.box("End", (-OUT, y - s * 0.3, 1.4), (OUT, y - s * 0.02, EAVES), m["steel"])
    b.box("Surround", (-2.1, y - s * 0.03, 1.5), (2.1, y, 9.4), m["trim"])


def _shell(b, m, units, top, low=0.0):
    _roof(b, m, units, top)
    _under(b, m, low)


def _core(b, m, a, c):
    b.box("Core", (-3.28, a, 1.45), (3.28, c, EAVES), m["trim"])
    b.box("Deck", (-IN, a, 1.4), (IN, c, 1.5), m["trim"])


TRAIN_LIGHTS = [dict(at=(0, -12.0, 9.5), kind="point", color=(236, 244, 255), range=18, brightness=0.9),
                dict(at=(0, 12.0, 9.5), kind="point", color=(236, 244, 255), range=18, brightness=0.9)]


def _car(p, head):
    b, m = Build(letters=0.0), _mats(p)
    _shell(b, m, 3, 12.8)
    _core(b, m, -HALF + 0.25, HALF - 0.25)
    for sx in (-1, 1):
        _side(b, m, sx)
    _end(b, m, HALF, 1)
    b.box("Gangway", (-1.6, HALF - 0.1, 1.6), (1.6, HALF + 0.7, 9.0), m["rubber"], bevel=0.1)
    for k in range(3):
        b.box("Bellows", (-1.68, HALF + 0.08 + k * 0.2, 1.55), (1.68, HALF + 0.16 + k * 0.2, 9.08), m["trim"])
    if not head:
        _end(b, m, -HALF, -1)
        return b.done()
    f = -HALF
    white = pk.glow(p + "Head", (255, 250, 230), 5)
    tail = ink(p + "Tail_Plastic", (150, 20, 20), 0.3)
    glass = pk.dark_glass(p + "Glass", (26, 32, 42))
    b.box("CabWall", (-OUT, f, 1.4), (OUT, f + 0.3, EAVES), m["steel"])
    # the face: a black mask with round corners standing off the end, the windscreen in three panes, a steel apron
    mask = [(x, z + 7.0) for x, z in round_rect(W - 0.5, 6.0, 0.9, 6)]
    b.shape("Mask", mask, 0.34, (0, f - 0.17, 0), m["rubber"], bevel=0.05)
    g = f - 0.35
    for a, c in ((-3.75, -1.35), (1.35, 3.75)):
        pane = [(x + (a + c) / 2, z + 7.45) for x, z in round_rect(c - a, 3.6, 0.3, 4)]
        b.shape("Screen", pane, 0.05, (0, g, 0), glass)
        b.add(pk.sweep("Wiper", [((a + c) / 2 - 0.8, g - 0.07, 5.72), ((a + c) / 2 + 0.25, g - 0.07, 7.7)], 0.03, m["trim"], sides=5))
    door = [(x, z + 5.6) for x, z in round_rect(2.3, 6.6, 0.25, 4)]
    b.shape("CabDoor", door, 0.06, (0, g - 0.01, 0), m["plate"], bevel=0.02)
    b.shape("CabDoorPane", [(x, z + 7.05) for x, z in round_rect(1.6, 2.9, 0.25, 4)], 0.03, (0, g - 0.05, 0), glass)
    b.box("CabHandle", (0.72, g - 0.12, 4.9), (0.8, g - 0.04, 5.6), m["pole"])
    b.box("DestMask", (-2.6, g - 0.04, 9.3), (2.6, g + 0.02, 9.95), m["rubber"], bevel=0.02)
    b.lit(pk.text("FrontDest", "影ヶ丘", 0.46, (-1.1, g - 0.05, 9.62), m["amber"]), pk.text("FrontKind", "各停", 0.38, (1.3, g - 0.05, 9.62), m["amber"]))
    b.add(pk.rounded("Apron", (W - 0.3, 0.5, 2.5), (0, f - 0.2, 2.7), m["steel"], r=0.2))
    b.box("ApronBand", (-OUT + 0.4, f - 0.47, 3.2), (OUT - 0.4, f - 0.44, 3.75), m["band"])
    b.box("ApronLine", (-OUT + 0.4, f - 0.47, 3.86), (OUT - 0.4, f - 0.44, 3.93), m["pale"])
    for sx in (-1, 1):
        b.add(pk.rounded("LampBox", (1.9, 0.14, 0.72), (sx * 3.0, f - 0.47, 2.65), m["rubber"], r=0.06))
        for k, x in enumerate((2.55, 3.1)):
            b.lit(mk.cylinder("Head", 0.2, 0.05, (sx * x, f - 0.55, 2.65), rot=(90, 0, 0), mat=white, verts=18))
            b.add(mk.torus("LampRim", 0.23, 0.035, (sx * x, f - 0.55, 2.65), rot=(90, 0, 0), mat=m["pole"], major_segments=18, minor_segments=5))
        b.add(mk.cylinder("Tail", 0.16, 0.05, (sx * 3.6, f - 0.55, 2.65), rot=(90, 0, 0), mat=tail, verts=14))
        b.add(pk.sweep("GrabRail", [(sx * 4.0, f - 0.36, 4.6), (sx * 4.0, f - 0.56, 4.6), (sx * 4.0, f - 0.56, 6.2), (sx * 4.0, f - 0.36, 6.2)], 0.04, m["pole"], sides=6))
        b.box("Hose", (sx * 1.2 - 0.09, f - 0.6, 0.6), (sx * 1.2 + 0.09, f - 0.42, 1.5), m["rubber"], bevel=0.04)
    b.box("Skirt", (-OUT + 0.3, f - 0.4, 0.35), (OUT - 0.3, f - 0.1, 1.5), m["trim"], bevel=0.06)
    b.add(pk.rounded("Coupler", (1.0, 1.35, 0.7), (0, f - 0.83, 1.2), m["trim"], r=0.1), mk.cylinder("CouplerCone", 0.22, 0.1, (0.1, f - 1.46, 1.2), rot=(90, 0, 0), mat=m["plate"], verts=12, radius2=0.1))
    b.words("CabNumber", "1207", 0.34, (-3.2, f - 0.475, 2.05), m["ink"])
    return b.done()


@prop("TrainHead", pivot="bottom", material="Metal", collide=False, texture=2048, set="Cars", exact=True, ao=0.4, lights=TRAIN_LIGHTS)
def train_head():
    return _car("TH", True)


@prop("TrainMiddle", pivot="bottom", material="Metal", collide=False, texture=2048, set="Cars", exact=True, ao=0.4, lights=TRAIN_LIGHTS)
def train_middle():
    return _car("TM", False)


# The case opening's car ------------------------------------------------------------------------------------
# One door on the +X side stands open on a lit inside, so somebody can be seen standing in it and others sitting (the two
# leaves are TrainDoorLeaf props the scene slides shut inside the wall). Only its +X side is ever seen from outside.


def _far_wall(b, m, y0, y1, floor, roof):
    """The inside's far wall: cream panels, the closed door across from the open one, dark windows, adverts over them."""
    x = -OUT + 0.5
    glass = pk.dark_glass("TOGlass", (20, 26, 38))
    b.box("InnerWall", (x - 0.12, y0, floor), (x, y1, roof), m["cream"])
    for s in (-1, 1):
        y = DOOR_Y + s * 1.1
        b.box("FarLeaf", (x, y - 1.08, floor), (x + 0.05, y + 1.08, 8.9), m["leaf"])
        b.box("FarPane", (x + 0.05, y - 0.62, 5.1), (x + 0.06, y + 0.62, 8.0), glass)
        _gasket(b, 1, x + 0.05, y, 6.55, 1.3, 2.9, m["rubber"], r=0.26, edge=0.1)
        b.box("FarPost", (x, DOOR_Y + s * 2.2, floor), (x + 0.12, DOOR_Y + s * 2.42, roof), m["pole"], bevel=0.02)
        mid = DOOR_Y + s * 5.6
        b.box("FarGlass", (x, mid - 1.85, 5.1), (x + 0.02, mid + 1.85, 8.0), glass)
        _gasket(b, 1, x, mid, 6.55, 3.6, 2.9, m["rubber"])
        b.box("AdRail", (x, DOOR_Y + s * 2.5, 8.42), (x + 0.05, DOOR_Y + s * 8.5, 8.5), m["pole"])
        for k, (paper, stripe) in enumerate(((m["white"], m["red"]), (m["pale"], m["band"]), (m["yellow"], m["ink"]), (m["white"], m["band"]))):
            y = DOOR_Y + s * (3.35 + k * 1.45)
            b.box("Ad", (x, y - 0.66, 8.56), (x + 0.03, y + 0.66, 9.76), paper)
            b.box("AdPicture", (x + 0.03, y - 0.58, 8.64), (x + 0.036, y - 0.02, 9.68), stripe)
            for j in range(3):
                b.box("AdLine", (x + 0.03, y + 0.08, 9.5 - j * 0.24), (x + 0.036, y + 0.56 - 0.1 * j, 9.6 - j * 0.24), m["ink"])
    b.box("FarLintel", (x, DOOR_Y - 2.2, 8.9), (x + 0.1, DOOR_Y + 2.2, roof), m["cream"])
    b.box("ScreenBox", (x + 0.1, DOOR_Y - 1.0, 9.1), (x + 0.2, DOOR_Y + 1.0, 9.8), m["rubber"], bevel=0.02)
    b.lit(pk.text("ScreenWords", "次は 影ヶ丘", 0.3, (x + 0.21, DOOR_Y, 9.46), m["amber"], rot=(90, 0, 90)))


@prop("TrainCarOpen", pivot="bottom", material="Metal", collide=False, texture=2048, set="Cars", exact=True, ao=0.3,
      lights=[dict(at=(0, DOOR_Y, 9.6), kind="point", color=(236, 244, 255), range=16, brightness=1.7)])
def train_car_open():
    """A metro car like the others, hollow round one door on its +X side: the doorway open on a lit inside with the long
    seats, poles, straps, adverts and the ceiling's light strips. Used only by the Tokyo opening."""
    b, m = Build(letters=0.0), _mats("TO")
    floor, roof = 1.5, 10.55
    y0, y1 = DOOR_Y - 8.7, DOOR_Y + 8.7
    _shell(b, m, 0, 12.1, low=0.1)
    _core(b, m, -HALF + 0.25, y0)
    _core(b, m, y1, HALF - 0.25)
    _side(b, m, 1, hollow=(y0, y1), skip=DOOR_Y)
    b.box("FarSide", (-OUT - 0.05, -HALF, 1.4), (-OUT + 0.38, HALF, EAVES), m["steel"])
    _end(b, m, HALF, 1)
    _end(b, m, -HALF, -1)
    vinyl = ink("TOFloor_Plastic", (84, 82, 84), 0.7)
    b.box("Floor", (-OUT + 0.4, y0, 1.35), (IN, y1, floor + 0.08), vinyl)
    b.box("FloorEdge", (OUT - 0.75, DOOR_Y - 2.2, floor + 0.08), (OUT - 0.3, DOOR_Y + 2.2, floor + 0.09), m["yellow"])
    b.box("Ceiling", (-OUT + 0.4, y0, roof - 0.1), (IN, y1, roof), m["cream"])
    for x in (-0.55, 0.15):
        b.box("Vent", (x, y0 + 0.3, roof - 0.14), (x + 0.4, y1 - 0.3, roof - 0.1), m["plate"])
    for y, s in ((y0, 1), (y1, -1)):
        b.box("InnerEnd", (-OUT + 0.4, y, floor), (IN, y + s * 0.08, roof), m["cream"])
        b.box("InnerEndDoor", (-1.2, y + s * 0.08, floor), (1.2, y + s * 0.12, 8.8), m["leaf"])
        b.box("InnerEndPane", (-0.7, y + s * 0.12, 5.2), (0.7, y + s * 0.13, 8.0), m["rubber"])
    for s in (-1, 1):  # the near wall's lining beside the doorway, leaving the leaves their pocket
        b.box("Lining", (OUT - 0.5, DOOR_Y + s * 2.25, floor), (OUT - 0.42, DOOR_Y + s * 4.42, roof), m["cream"])
    _far_wall(b, m, y0, y1, floor, roof)
    for s in (-1, 1):  # the long seats either side of the doorway, along the far wall, their end screens and the rack
        a, c = DOOR_Y + s * 2.6, DOOR_Y + s * 8.5
        x = -OUT + 0.5
        for k in range(5):  # (a cushion to each place)
            p, q = a + (c - a) * k / 5, a + (c - a) * (k + 1) / 5
            lo, hi = min(p, q) + 0.015, max(p, q) - 0.015
            b.box("Seat", (x + 0.05, lo, floor + 1.35), (x + 1.65, hi, floor + 1.85), m["seat"], bevel=0.12, segments=2)
            b.box("SeatBack", (x + 0.02, lo, floor + 1.8), (x + 0.4, hi, floor + 3.4), m["seat"], bevel=0.12, segments=2)
        b.box("SeatBase", (x, min(a, c), floor + 0.08), (x + 1.3, max(a, c), floor + 1.36), m["plate"])
        b.box("Screen", (x, a - 0.04, floor + 1.2), (x + 1.7, a + 0.04, floor + 4.2), m["cream"], bevel=0.03)
        b.add(mk.cylinder("ScreenPole", 0.07, roof - floor, (x + 1.72, a, (roof + floor) / 2), mat=m["pole"], verts=10))
        for k in range(4):
            b.add(mk.cylinder("Rack", 0.035, abs(c - a), (x + 0.35 + 0.3 * k, (a + c) / 2, 8.3), rot=(90, 0, 0), mat=m["pole"], verts=6))
        # poles by the doorway
        b.add(mk.cylinder("Pole", 0.08, roof - floor, (OUT - 0.8, DOOR_Y + s * 2.6, (floor + roof) / 2), mat=m["pole"], verts=12))
        # an advert hanging from the ceiling
        y = DOOR_Y + s * 4.4
        b.box("HungAd", (-0.95, y - 0.02, roof - 1.25), (0.35, y + 0.02, roof - 0.2), m["white"])
        b.box("HungAdPicture", (-0.88, y - 0.028, roof - 1.18), (-0.3, y + 0.028, roof - 0.28), m["band"])
    b.add(mk.cylinder("Pole", 0.08, roof - floor, (0.0, DOOR_Y, (floor + roof) / 2), mat=m["pole"], verts=12))
    rail = roof - 0.9
    b.add(mk.cylinder("Rail", 0.06, y1 - y0 - 0.4, (0.9, DOOR_Y, rail), rot=(90, 0, 0), mat=m["pole"], verts=8))
    for k in range(5):
        b.add(mk.cylinder("RailBracket", 0.04, 0.85, (0.9, y0 + 0.8 + k * (y1 - y0 - 1.6) / 4, roof - 0.5), mat=m["pole"], verts=6))
    for k in range(10):
        y = y0 + 1.2 + k * 1.66
        b.box("Strap", (0.87, y - 0.09, rail - 0.72), (0.93, y + 0.09, rail + 0.04), m["trim"])
        b.add(mk.torus("StrapRing", 0.19, 0.04, (0.9, y, rail - 0.9), rot=(0, 90, 0), mat=m["white"], major_segments=11, minor_segments=4))
    strip = pk.glow("TO_Strip", (236, 242, 250), 3)
    for x in (-1.9, 1.7):
        b.lit(mk.box("Strip", (0.42, y1 - y0 - 0.8, 0.08), (x, DOOR_Y, roof - 0.14), mat=strip))
    return b.done()


@prop("TrainDoorLeaf", pivot="center", material="Metal", collide=False, texture=512, set="Cars", exact=True)
def train_door_leaf():
    """One leaf of the open car's sliding door (2.2 wide, 7.4 tall), the same from both sides and at both edges."""
    b, m = Build(letters=0.0), _mats("TD")
    b.box("Leaf", (-0.035, -1.08, -3.7), (0.035, 1.08, 3.7), m["leaf"])
    glass = pk.dark_glass("TDGlass", (62, 70, 82))
    for s in (-1, 1):
        b.box("Pane", (s * 0.03, -0.62, 0.0), (s * 0.038, 0.62, 2.86), glass)
        _gasket(b, s, s * 0.036, 0, 1.43, 1.3, 2.9, m["rubber"], r=0.26, edge=0.1, deep=0.01, lift=0.014)
        b.box("Edge", (-0.05, s * 1.06, -3.7), (0.05, s * 1.115, 3.7), m["rubber"])
        b.box("LeafBand", (s * 0.03, -1.06, -1.77), (s * 0.047, 1.06, -1.07), m["band"])
        b.box("LeafLine", (s * 0.03, -1.06, -0.92), (s * 0.047, 1.06, -0.84), m["pale"])
    return b.done()
