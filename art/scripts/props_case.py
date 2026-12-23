"""The case board and what hangs from it (the win "Case Closed": cinema/shots/win_case_closed.py, the room:
maps/venues/sets/office.py), in the set "Meeting" with the other props of rooms nobody walks in.

- CaseBoard: a cork board in a walnut frame: a street map with three rings on it, photos, cuttings, notes, and red string from
  pin to pin. The place in its middle is left for CasePhoto. Its face to -Y, its pivot in its middle.
- CasePhoto: the photo in the middle: a white border round a grey picture (the game may lay a face over it).
- StringPhoto1..3: the photos hung from the string by a peg: three rooms at night, and at the edge of each the same lamp, held
  by the same hand. The peg's jaws are 0.69 over the pivot.
- OfficeDoor: one leaf of the office's double door: walnut, a frosted pane in the upper half, a brass pull and kick plate, the
  same on both faces. It stands on its foot; the pull is at its +x end, the hinges at the other.
- CaseLantern: a policeman's bull's-eye lantern: black enamel, a brass-rimmed lens to -Y, a wire handle; its pivot in its
  middle, the grip of the handle 0.80 over it."""

import math
import random

import modelkit as mk
import propkit as pk
from common import srgb
from props import prop

RED = srgb(186, 22, 32)
W, H = 10.4, 5.8
FACE = -0.12  # the cork's surface (y)


def silhouette(name, x, z, s, y, mat):
    """Head and shoulders, flat."""
    parts = [mk.cylinder(f"{name}Head", 0.2 * s, 0.012, (x, y, z + 0.14 * s), rot=(90, 0, 0), mat=mat, verts=20)]
    pts = [(-0.42, -0.42), (0.42, -0.42), (0.4, -0.2), (0.26, -0.06), (0.09, 0.0), (0.09, 0.08), (-0.09, 0.08), (-0.09, 0.0), (-0.26, -0.06), (-0.4, -0.2)]
    parts.append(mk.extrude_shape(f"{name}Body", [(px * s, pz * s) for px, pz in pts], 0.012, (x, y, z), (90, 0, 0), mat=mat))
    return parts


@prop("CaseBoard", pivot="centre", material="Wood", collide=False, texture=1024, set="Meeting", exact=True)
def case_board():
    rng = random.Random(12)
    cork = mk.noisy("Cb_Cork", srgb(142, 98, 58), srgb(186, 138, 88), scale=60, detail=12, roughness=0.95)
    wood = mk.wood("Cb_Walnut", srgb(84, 50, 28), srgb(48, 27, 15), scale=3, roughness=0.45)
    brass = pk.metal("Cb_Brass", (150, 112, 48), (206, 164, 84), rough=0.3, metallic=0.9)
    cream = mk.noisy("Cb_Cream", srgb(226, 214, 186), srgb(208, 192, 158), scale=10, roughness=0.95)
    news = mk.noisy("Cb_News", srgb(206, 200, 182), srgb(186, 178, 158), scale=12, roughness=0.95)
    white = mk.flat("Cb_White", srgb(236, 232, 222), 0.7)
    yellow = mk.flat("Cb_Yellow", srgb(232, 204, 96), 0.9)
    ink = mk.flat("Cb_Ink", srgb(34, 32, 36), 0.9)
    grey = mk.flat("Cb_Grey", srgb(120, 116, 110), 0.9)
    pic = [mk.noisy(f"Cb_Pic{k}", srgb(*a), srgb(*b), scale=3, roughness=0.5) for k, (a, b) in enumerate((
        ((150, 146, 138), (178, 174, 164)), ((126, 130, 138), (152, 156, 162)), ((164, 152, 128), (186, 174, 150))))]
    dark = mk.flat("Cb_Dark", srgb(46, 44, 48), 0.7)
    river = mk.flat("Cb_River", srgb(128, 160, 178), 0.9)
    road = mk.flat("Cb_Road", srgb(150, 134, 108), 0.9)
    pin = mk.flat("Cb_Pin", RED, 0.25)
    string = mk.flat("Cb_String", RED, 0.8)
    parts = [mk.box("Cork", (W - 0.5, 0.2, H - 0.5), (0, -0.02, 0), mat=cork),
             mk.box("Back", (W - 0.3, 0.06, H - 0.3), (0, 0.12, 0), mat=wood)]
    for z in (-1, 1):
        parts.append(pk.rounded(f"FrameH{z}", (W, 0.34, 0.3), (0, 0, z * (H / 2 - 0.15)), wood, r=0.05))
        parts.append(mk.box(f"LineH{z}", (W - 0.62, 0.03, 0.04), (0, -0.17, z * (H / 2 - 0.27)), mat=brass))
    for x in (-1, 1):
        parts.append(pk.rounded(f"FrameV{x}", (0.3, 0.34, H - 0.5), (x * (W / 2 - 0.15), 0, 0), wood, r=0.05))
        for z in (-1, 1):
            parts.append(pk.rounded(f"Corner{x}{z}", (0.46, 0.05, 0.46), (x * (W / 2 - 0.2), -0.17, z * (H / 2 - 0.2)), brass, r=0.02))
    y = FACE

    def sheet(name, x, z, w, h, mat, tilt=0.0, lift=0.0):
        parts.append(mk.box(name, (w, 0.014, h), (x, y - 0.012 - lift, z), rot=(0, tilt, 0), mat=mat))

    def on(x, z, tilt, dx, dz):  # a point of a tilted sheet
        a = math.radians(tilt)
        return x + dx * math.cos(a) + dz * math.sin(a), z - dx * math.sin(a) + dz * math.cos(a)

    def photo(name, x, z, s, tilt, k):
        sheet(f"{name}Border", x, z, 1.02 * s, 1.24 * s, white, tilt, 0.012)
        px, pz = on(x, z, tilt, 0, 0.09 * s)
        sheet(f"{name}Pic", px, pz, 0.86 * s, 0.9 * s, pic[k % 3], tilt, 0.022)
        for obj in silhouette(name, 0, 0, 0.86 * s, 0, dark):
            obj.rotation_euler = (obj.rotation_euler[0], math.radians(tilt), 0)
            ox, oz = obj.location.x, obj.location.z
            cx, cz = on(px, pz, tilt, ox, oz - 0.08 * s)
            obj.location = (cx, y - 0.036, cz)
            parts.append(obj)

    def lines(name, x, z, w, count, step, tilt=0.0, mat=grey, lift=0.024):
        for i in range(count):
            lw = w * rng.uniform(0.62, 1.0) if i % 4 != 3 else w * 0.4
            lx, lz = on(x, z, tilt, -(w - lw) / 2, -i * step)
            parts.append(mk.box(f"{name}L{i}", (lw, 0.006, 0.028), (lx, y - lift, lz), rot=(0, tilt, 0), mat=mat))

    # the street map, on the right as one looks at it in the picture (-Y): its streets, the river, three rings
    mx, mz = 3.0, 0.85
    sheet("Map", mx, mz, 3.3, 2.7, cream, 1.5)
    for k in range(7):
        parts.append(mk.box(f"StreetV{k}", (0.035 if k % 3 else 0.08, 0.006, 2.6), (mx - 1.42 + 0.47 * k + rng.uniform(-0.05, 0.05), y - 0.022, mz), rot=(0, 1.5 + rng.uniform(-3, 3), 0), mat=road))
    for k in range(6):
        parts.append(mk.box(f"StreetH{k}", (3.16, 0.006, 0.035 if k % 2 else 0.08), (mx, y - 0.0225, mz - 1.12 + 0.45 * k), rot=(0, 1.5 + rng.uniform(-3, 3), 0), mat=road))
    for k in range(6):
        parts.append(mk.box(f"River{k}", (0.68, 0.006, 0.2), (mx - 1.36 + 0.54 * k, y - 0.0235, mz - 0.35 + 0.42 * math.sin(k * 0.9)), rot=(0, -28 * math.cos(k * 0.9), 0), mat=river))
    rings = ((mx - 0.85, mz + 0.62), (mx + 0.75, mz + 0.25), (mx - 0.1, mz - 0.78))
    for k, (x, z) in enumerate(rings):
        parts.append(mk.torus(f"Ring{k}", 0.2, 0.022, (x, y - 0.028, z), (90, 0, 0), mat=pin, major_segments=24, minor_segments=6))
    # the photos
    spots = [(-3.95, 1.55, 1.0, -5, 0), (-2.55, 1.75, 0.92, 4, 1), (-4.0, -0.15, 0.95, 3, 2), (-2.3, -1.65, 1.0, -4, 0), (1.6, -1.75, 0.95, 5, 1), (4.1, -1.7, 0.95, -6, 2)]
    for k, (x, z, s, tilt, look) in enumerate(spots):
        photo(f"Photo{k}", x, z, s, tilt, look)
    # cuttings: a headline over columns
    for k, (x, z, w, h, tilt, head) in enumerate(((-0.55, 1.95, 2.4, 1.05, -2, "FOURTH DEATH THIS WEEK"), (-3.7, -1.85, 1.35, 1.3, 5, "NO MARKS"), (2.95, -1.55, 1.2, 1.3, 2, "WHO IS IT"))):
        sheet(f"News{k}", x, z, w, h, news, tilt)
        size = min(0.24, w * 0.82 / (0.62 * len(head)))
        tx, tz = on(x, z, tilt, 0, h / 2 - 0.2)
        parts.append(pk.text(f"Head{k}", head, size, (tx, y - 0.024, tz), ink, rot=(90, -0.0, 0), depth=0.004))
        cols = 3 if w > 2 else 2
        for c in range(cols):
            cw = (w - 0.2) / cols
            cx, cz = on(x, z, tilt, -w / 2 + 0.1 + cw * (c + 0.5), h / 2 - 0.42)
            lines(f"News{k}C{c}", cx, cz, cw - 0.1, int((h - 0.5) / 0.085), 0.085, tilt)
    # notes
    for k, (x, z, w, h, tilt, mat) in enumerate(((-1.05, -1.9, 0.95, 0.85, 6, yellow), (0.35, -2.15, 1.0, 0.65, -4, cream), (-2.55, 0.25, 0.85, 0.8, -7, yellow), (4.45, 2.0, 0.7, 0.8, 4, yellow))):
        sheet(f"Note{k}", x, z, w, h, mat, tilt, 0.006)
        nx, nz = on(x, z, tilt, 0, h / 2 - 0.18)
        lines(f"Note{k}", nx, nz, w - 0.2, int((h - 0.25) / 0.13), 0.13, tilt, ink, 0.03)
    # the pins and the string: everything runs to the middle, and one goes on to the last pin (-4.0, -1.0): the string that leaves
    middle = (-0.35, 0.62)
    ends = [(x + 0.02, z + 0.5 * s) for x, z, s, _, _ in spots] + [(rings[0][0], rings[0][1] + 0.0), (rings[2][0], rings[2][1])]
    last = (-4.0, -1.0)
    for k, (x, z) in enumerate([*ends, middle, last]):
        parts.append(mk.sphere(f"Pin{k}", 0.075, (x, y - 0.13, z), mat=pin, segments=14, rings=10))
        parts.append(mk.tube(f"Needle{k}", (x, y - 0.1, z), (x, y, z), 0.016, mat=brass, verts=8))

    def thread(name, a, b, sag=0.05):
        mid = ((a[0] + b[0]) / 2, y - 0.112, (a[1] + b[1]) / 2 - sag)
        for i, (p, q) in enumerate((((a[0], y - 0.1, a[1]), mid), (mid, (b[0], y - 0.1, b[1])))):
            parts.append(mk.tube(f"{name}{i}", p, q, 0.022, mat=string, verts=8))

    for k, e in enumerate(ends):
        thread(f"String{k}", middle, e, 0.03 + 0.02 * (k % 3))
    thread("StringLast", middle, last, 0.06)
    thread("StringMap", (rings[0][0], rings[0][1]), (rings[1][0], rings[1][1]), 0.02)
    thread("StringMap2", (rings[1][0], rings[1][1]), (rings[2][0], rings[2][1]), 0.02)
    return parts, []


@prop("CasePhoto", pivot="centre", material="SmoothPlastic", collide=False, texture=256, set="Meeting", exact=True)
def case_photo():
    white = mk.noisy("Cp_White", srgb(238, 234, 224), srgb(224, 218, 204), scale=12, roughness=0.7)
    pic = mk.noisy("Cp_Pic", srgb(58, 58, 64), srgb(78, 78, 84), scale=3, roughness=0.4)
    pin = mk.flat("Cp_Pin", RED, 0.25)
    return [mk.box("Border", (1.5, 0.03, 1.8), (0, 0, 0), mat=white, bevel=0.006),
            mk.box("Picture", (1.28, 0.012, 1.32), (0, -0.017, 0.13), mat=pic),
            mk.sphere("Pin", 0.09, (0, -0.08, 0.8), mat=pin, segments=16, rings=10)], []


def _hung(which):
    """A photo hung from the string: the picture is built flat, in layers."""
    rng = random.Random(40 + which)
    n = f"Sp{which}_"
    white = mk.noisy(n + "White", srgb(238, 234, 224), srgb(224, 218, 204), scale=12, roughness=0.7)
    wall = mk.noisy(n + "Wall", srgb(*((62, 72, 92), (74, 66, 80), (58, 78, 80))[which]), srgb(*((44, 52, 70), (52, 46, 60), (40, 56, 60))[which]), scale=2, roughness=0.5)
    floor = mk.flat(n + "Floor", srgb(38, 36, 42), 0.6)
    pale = mk.flat(n + "Pale", srgb(196, 198, 200), 0.6)
    dark = mk.flat(n + "Dark", srgb(20, 20, 26), 0.6)
    glow = [mk.flat(n + f"Glow{k}", srgb(*c), 0.5) for k, c in enumerate(((112, 96, 74), (176, 140, 84), (244, 206, 120), (255, 246, 214)))]
    sleeve = mk.flat(n + "Sleeve", srgb(28, 28, 36), 0.6)
    skin = mk.flat(n + "Hand", srgb(206, 206, 208), 0.6)  # (a white glove)
    peg = mk.wood(n + "Peg", srgb(206, 168, 116), srgb(168, 126, 78), scale=9, roughness=0.7)
    wire = pk.metal(n + "Wire", (120, 120, 124), (170, 170, 174), rough=0.35, metallic=0.9)
    w, h = 1.2, 1.44
    top = -0.16
    cz = top - h / 2
    parts = [mk.box("Border", (w, 0.026, h), (0, 0, cz), mat=white, bevel=0.005)]
    pw, ph = 1.02, 1.06
    pz = cz + 0.1
    y = -0.014

    def flat(name, x, z, sx, sz, mat, k, tilt=0.0):
        parts.append(mk.box(name, (sx, 0.006, sz), (x, y - 0.0028 * k, pz + z), rot=(0, tilt, 0), mat=mat))

    def disc(name, x, z, r, mat, k):
        parts.append(mk.cylinder(name, r, 0.006, (x, y - 0.0028 * k, pz + z), rot=(90, 0, 0), mat=mat, verts=32))

    flat("Wall", 0, 0, pw, ph, wall, 1)
    flat("Floor", 0, -0.36, pw, 0.34, floor, 2)
    if which == 0:  # an alley door, a chalked outline
        flat("Door", -0.2, 0.06, 0.3, 0.52, dark, 2)
        flat("Pane", -0.2, 0.16, 0.18, 0.2, pale, 3)
    elif which == 1:  # a window, a chair tipped over
        flat("Window", -0.2, 0.16, 0.42, 0.44, pale, 2)
        flat("Bar", -0.2, 0.16, 0.03, 0.44, dark, 3)
        flat("Bar2", -0.2, 0.16, 0.42, 0.03, dark, 3)
        flat("Seat", -0.12, -0.28, 0.24, 0.05, dark, 4, 62)
        flat("Leg", -0.02, -0.34, 0.24, 0.035, dark, 4, 8)
    else:  # a desk, an open book
        flat("Desk", -0.16, -0.12, 0.56, 0.06, dark, 3)
        flat("DeskLeg", -0.38, -0.27, 0.05, 0.3, dark, 3)
        flat("DeskLeg2", 0.06, -0.27, 0.05, 0.3, dark, 3)
        flat("Page", -0.24, -0.06, 0.15, 0.05, pale, 4, -8)
        flat("Page2", -0.09, -0.06, 0.15, 0.05, pale, 4, 8)
    if which != 2:  # (the outline on the floor)
        pts = [(-0.34, -0.36), (-0.2, -0.32), (-0.06, -0.38), (0.1, -0.33), (0.14, -0.42), (-0.04, -0.46), (-0.22, -0.44), (-0.34, -0.36)]
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            parts.append(mk.tube(f"Chalk{k}", (a[0], y - 0.012, pz + a[1]), (b[0], y - 0.012, pz + b[1]), 0.012, mat=pale, verts=6))
    # the lamp at the edge of the picture: the hand on its ring, the light round it
    lx, lz = (0.33, 0.3, 0.34)[which], (0.05, -0.04, 0.12)[which]
    disc("Halo", lx - 0.03, lz, 0.17, glow[0], 5)
    disc("Halo2", lx - 0.03, lz, 0.125, glow[1], 6)
    flat("LampBody", lx, lz, 0.13, 0.19, dark, 7)
    disc("Lens", lx - 0.02, lz, 0.062, glow[2], 8)
    disc("Heart", lx - 0.02, lz, 0.034, glow[3], 9)
    flat("Arm", (lx + pw / 2) / 2 + 0.03, lz + 0.18, pw / 2 - lx + 0.02, 0.13, sleeve, 8)
    disc("Fist", lx + 0.0, lz + 0.17, 0.062, skin, 9)
    # the peg
    for s in (-1, 1):
        leg = pk.rounded(f"Peg{s}", (0.13, 0.06, 0.52), (0, 0.045 * s, -0.04), peg, r=0.014, rot=(5 * s, 0, 0))
        parts.append(leg)
    parts.append(pk.coil("Spring", (-0.075, 0, 0.02), (0.075, 0, 0.02), 4, 0.05, 0.012, wire))
    return parts, []


for _k in range(3):
    prop(f"StringPhoto{_k + 1}", pivot="centre", material="SmoothPlastic", collide=False, texture=512, set="Meeting", exact=True)(
        lambda k=_k: _hung(k))


@prop("CaseLantern", pivot="centre", material="Metal", collide=False, texture=512, set="Meeting", exact=True)
def case_lantern():
    black = pk.metal("Cl_Enamel", (22, 22, 26), (44, 44, 50), rough=0.35, metallic=0.55)
    brass = pk.metal("Cl_Brass", (158, 116, 48), (214, 170, 88), rough=0.28, metallic=0.95)
    lens = mk.flat("Cl_Lens", srgb(255, 238, 190), 0.1)
    core = mk.flat("Cl_Core", srgb(255, 252, 236), 0.1)
    parts = [mk.lathe("Body", [(0.0, -0.62), (0.44, -0.62), (0.46, -0.58), (0.46, -0.5), (0.41, -0.47), (0.41, 0.34), (0.45, 0.37), (0.45, 0.42),
                               (0.3, 0.56), (0.24, 0.58), (0.24, 0.66), (0.33, 0.68), (0.32, 0.72), (0.14, 0.82), (0.0, 0.84)], mat=black, segments=36),
             mk.torus("RimLow", 0.455, 0.028, (0, 0, -0.52), mat=brass), mk.torus("RimHigh", 0.445, 0.026, (0, 0, 0.395), mat=brass)]
    for k in range(10):  # the vents round the chimney
        a = 2 * math.pi * k / 10
        parts.append(mk.cylinder(f"Vent{k}", 0.036, 0.05, (0.235 * math.cos(a), 0.235 * math.sin(a), 0.62), rot=(90, 0, math.degrees(a) + 90), mat=brass, verts=10))
    # the lens in its barrel
    parts.append(mk.cylinder("Barrel", 0.35, 0.34, (0, -0.42, -0.04), rot=(90, 0, 0), mat=black, verts=36, bevel=0.015))
    parts.append(mk.torus("Bezel", 0.335, 0.045, (0, -0.6, -0.04), (90, 0, 0), mat=brass, major_segments=36))
    glass = mk.sphere("Lens", 0.32, (0, -0.57, -0.04), scale=(1, 0.3, 1), mat=lens, segments=28, rings=16)
    parts.append(glass)
    parts.append(mk.sphere("Core", 0.16, (0, -0.6, -0.04), scale=(1, 0.46, 1), mat=core, segments=20, rings=12))
    for a in (45, 135, 225, 315):
        parts.append(mk.sphere(f"Screw{a}", 0.026, (0.335 * math.cos(math.radians(a)), -0.64, -0.04 + 0.335 * math.sin(math.radians(a))), mat=black, segments=8, rings=6))
    # two bow handles at its back, the wire over its top
    for z in (-0.2, 0.18):
        parts.append(mk.torus(f"Bow{z}", 0.15, 0.024, (0, 0.44, z), (0, 0, 0), mat=brass, major_segments=20, minor_segments=8))
    for s in (-1, 1):
        parts.append(mk.sphere(f"Ear{s}", 0.055, (0.42 * s, 0, 0.44), mat=brass, segments=12, rings=8))
    arc = [(0.43 * math.cos(a), 0, 0.44 + 0.62 * math.sin(a)) for a in (math.pi * k / 16 for k in range(17))]
    parts.append(pk.sweep("Handle", arc, 0.028, brass, sides=8, caps=True))
    parts.append(mk.tube("HandleGrip", (-0.17, 0, 1.035), (0.17, 0, 1.035), 0.055, mat=black, verts=14))
    return parts, []


@prop("OfficeDoor", pivot="bottom", material="WoodPlanks", collide=False, texture=512, set="Meeting", exact=True)
def office_door():
    wood = mk.wood("Od_Walnut", srgb(104, 62, 36), srgb(60, 33, 18), scale=3, roughness=0.45)
    glass = mk.noisy("Od_Frost", srgb(188, 200, 202), srgb(166, 180, 184), scale=26, roughness=0.55)
    brass = pk.metal("Od_Brass", (150, 112, 48), (206, 164, 84), rough=0.3, metallic=0.9)
    w, h = 2.66, 7.5
    parts = [pk.rounded("Leaf", (w, 0.1, h), (0, 0, h / 2), wood, r=0.02)]
    for s in (-1, 1):
        y = 0.07 * s
        for x in (-w / 2 + 0.21, w / 2 - 0.21):
            parts.append(pk.rounded(f"Stile{x}{s}", (0.42, 0.08, h), (x, y, h / 2), wood, r=0.02))
        for z, t in ((0.45, 0.9), (3.2, 0.5), (h - 0.24, 0.48)):
            parts.append(pk.rounded(f"Rail{z}{s}", (w - 0.8, 0.078, t), (0, y, z), wood, r=0.02))
        parts.append(pk.rounded(f"Panel{s}", (w - 1.16, 0.06, 1.76), (0, y * 0.95, 1.93), wood, r=0.03))
        parts.append(mk.box(f"Pane{s}", (w - 0.84, 0.02, 3.6), (0, 0.062 * s, 5.24), mat=glass))
        parts.append(mk.box(f"Kick{s}", (w - 0.3, 0.012, 0.6), (0, 0.117 * s, 0.42), mat=brass, bevel=0.004))
        parts.append(pk.rounded(f"Plate{s}", (0.2, 0.02, 0.9), (w / 2 - 0.21, 0.118 * s, 3.75), brass, r=0.008))
        parts.append(mk.tube(f"Pull{s}", (w / 2 - 0.21, 0.26 * s, 3.42), (w / 2 - 0.21, 0.26 * s, 4.08), 0.04, mat=brass, verts=12))
        for z in (3.42, 4.08):
            parts.append(mk.tube(f"Post{z}{s}", (w / 2 - 0.21, 0.11 * s, z), (w / 2 - 0.21, 0.27 * s, z), 0.035, mat=brass, verts=10))
    return parts, []
