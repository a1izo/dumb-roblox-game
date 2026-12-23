"""The writer's study (the win "The Final Page": cinema/shots/win_final_page.py, the room: maps/venues/sets/writer.py), in the
set "Meeting" with the other props of rooms nobody walks in.

- WriterDesk: an old writing table, a green leather top with a gilt line, two shallow drawers, turned legs; the sitter at +Y.
- WriterChair: a high carved chair, its seat and back in dark red leather with brass nails; the sitter faces -Y.
- WriterDoor: the leaf of a heavy panelled door, cracked by what is hitting it from outside; it stands on its foot, its face to
  -Y, its pivot under its middle.
- WriterInk: a bottle of ink with a brass collar."""

import math

import modelkit as mk
import propkit as pk
from common import srgb
from props import prop
from props_mapown import turned

WALNUT, WALNUT_DARK = srgb(92, 54, 30), srgb(52, 28, 15)


@prop("WriterDesk", pivot="bottom", material="WoodPlanks", collide=False, texture=1024, set="Meeting", exact=True)
def writer_desk():
    wood = mk.wood("Wd_Walnut", WALNUT, WALNUT_DARK, scale=3, roughness=0.42)
    leather = mk.noisy("Wd_Leather", srgb(24, 58, 42), srgb(36, 78, 56), scale=22, roughness=0.55)
    gilt = pk.metal("Wd_Gilt", (150, 112, 48), (206, 164, 84), rough=0.3, metallic=0.9)
    parts = [pk.rounded("Top", (6.6, 3.0, 0.2), (0, 0, 2.59), wood, r=0.06),
             pk.rounded("Lip", (6.34, 2.76, 0.12), (0, 0, 2.45), wood, r=0.04),
             pk.rounded("Inlay", (5.9, 2.36, 0.03), (0, 0, 2.692), leather, r=0.012)]
    for x, y, w, d in ((0, 1.22, 5.96, 0.03), (0, -1.22, 5.96, 0.03), (2.97, 0, 0.03, 2.46), (-2.97, 0, 0.03, 2.46)):
        parts.append(mk.box(f"Line{x}{y}", (w, d, 0.02), (x, y, 2.695), mat=gilt))
    for y in (-1.22, 1.22):
        parts.append(pk.rounded(f"Apron{y}", (5.7, 0.14, 0.62), (0, y, 2.1), wood, r=0.03))
    for x in (-2.92, 2.92):
        parts.append(pk.rounded(f"Side{x}", (0.14, 2.3, 0.62), (x, 0, 2.1), wood, r=0.03))
    for x in (-1.5, 1.5):  # (the drawers, on the sitter's side, and their blind twins on the other)
        for y in (-1.3, 1.3):
            s = 1 if y > 0 else -1
            parts.append(pk.rounded(f"Drawer{x}{y}", (2.4, 0.06, 0.42), (x, y, 2.1), wood, r=0.025))
            for dx in (-0.62, 0.62):
                parts.append(mk.lathe(f"Knob{x}{y}{dx}", [(0.0, -0.08), (0.05, -0.08), (0.05, -0.02), (0.1, 0.02), (0.09, 0.08), (0.0, 0.11)],
                                      (0, 0, 0), mat=gilt, segments=16))
                parts[-1].rotation_euler = (math.radians(-90 * s), 0, 0)
                parts[-1].location = (x + dx, y + 0.08 * s, 2.1)
    leg = [(0.0, 0.0), (0.09, 0.0), (0.13, 0.06), (0.09, 0.14), (0.12, 0.2), (0.1, 0.26), (0.2, 0.42), (0.21, 0.5), (0.13, 0.62),
           (0.11, 0.68), (0.18, 0.74), (0.18, 1.0), (0.0, 1.0)]
    for x in (-2.86, 2.86):
        for y in (-1.16, 1.16):
            parts.append(turned(f"Leg{x}{y}", leg, (x, y, 0.0), (x, y, 2.42), wood, segments=18))
    for x in (-2.86, 2.86):
        parts.append(mk.tube(f"Rail{x}", (x, -1.16, 0.5), (x, 1.16, 0.5), 0.07, mat=wood, verts=12))
    parts.append(mk.tube("Stretcher", (-2.86, 0, 0.5), (2.86, 0, 0.5), 0.07, mat=wood, verts=12))
    return parts, []


@prop("WriterChair", pivot="bottom", material="WoodPlanks", collide=False, texture=1024, set="Meeting", exact=True)
def writer_chair():
    wood = mk.wood("Wc_Walnut", WALNUT, WALNUT_DARK, scale=4, roughness=0.42)
    hide = mk.noisy("Wc_Hide", srgb(84, 18, 22), srgb(116, 30, 32), scale=14, roughness=0.5)
    brass = pk.metal("Wc_Brass", (150, 112, 48), (206, 164, 84), rough=0.3, metallic=0.9)
    parts = [pk.rounded("Frame", (2.1, 1.96, 0.24), (0, 0, 1.4), wood, r=0.05), pk.rounded("Seat", (1.94, 1.8, 0.3), (0, 0, 1.55), hide, r=0.12),
             pk.rounded("Back", (1.66, 0.2, 2.3), (0, 0.94, 3.35), hide, r=0.09)]
    leg = [(0.0, 0.0), (0.08, 0.0), (0.12, 0.05), (0.08, 0.14), (0.13, 0.4), (0.09, 0.6), (0.13, 0.7), (0.13, 1.0), (0.0, 1.0)]
    for x in (-0.9, 0.9):
        parts.append(turned(f"Front{x}", leg, (x, -0.84, 0.0), (x, -0.84, 1.34), wood, segments=16))
        parts.append(pk.rounded(f"Post{x}", (0.22, 0.24, 4.7), (x * 1.04, 0.94, 2.35), wood, r=0.05))
        parts.append(mk.lathe(f"Finial{x}", [(0.0, 0.0), (0.1, 0.0), (0.07, 0.06), (0.15, 0.2), (0.1, 0.34), (0.0, 0.4)], (x * 1.04, 0.94, 4.68), mat=wood,
                              segments=18))
        parts.append(mk.tube(f"Low{x}", (x, -0.84, 0.5), (x, 0.94, 0.5), 0.06, mat=wood, verts=10))
    parts.append(pk.rounded("Crest", (1.8, 0.2, 0.34), (0, 0.94, 4.62), wood, r=0.07))
    parts.append(pk.rounded("Crown", (0.9, 0.18, 0.26), (0, 0.94, 4.78), wood, r=0.09))
    parts.append(pk.rounded("Foot", (1.8, 0.16, 0.2), (0, 0.94, 2.1), wood, r=0.05))
    nails = [(x, 0.82, z) for x in (-0.76, 0.76) for z in [2.3 + 0.21 * k for k in range(11)]] + [(-0.6 + 0.2 * k, 0.82, z) for k in range(7) for z in (2.27, 4.42)]
    for k, p in enumerate(nails):
        parts.append(mk.sphere(f"Nail{k}", 0.045, p, mat=brass, segments=8, rings=6))
    return parts, []


@prop("WriterDoor", pivot="bottom", material="WoodPlanks", collide=False, texture=1024, set="Meeting", exact=True)
def writer_door():
    wood = mk.wood("Wr_Oak", srgb(98, 58, 32), srgb(56, 30, 16), scale=3, roughness=0.5)
    raw = mk.wood("Wr_Raw", srgb(206, 164, 112), srgb(168, 122, 74), scale=6, roughness=0.8)
    iron = pk.metal("Wr_Iron", (34, 34, 38), (72, 72, 78), rough=0.5, metallic=0.7)
    brass = pk.metal("Wr_Brass", (150, 112, 48), (206, 164, 84), rough=0.3, metallic=0.9)
    w, h = 3.7, 7.5
    parts = [pk.rounded("Leaf", (w, 0.2, h), (0, 0, h / 2), wood, r=0.03)]
    for face in (-1, 1):
        y = 0.13 * face
        for x in (-w / 2 + 0.25, 0.0, w / 2 - 0.25):
            parts.append(pk.rounded(f"Stile{x}{face}", (0.44, 0.1, h - 0.04), (x, y, h / 2), wood, r=0.03))
        for z, t in ((0.4, 0.76), (3.1, 0.5), (h - 0.3, 0.56)):
            parts.append(pk.rounded(f"Rail{z}{face}", (w - 0.1, 0.1, t), (0, y * 1.09, z), wood, r=0.03))
        for x in (-0.82, 0.82):
            for z, t in ((1.82, 1.86), (5.1, 3.2)):
                parts.append(pk.rounded(f"Panel{x}{z}{face}", (0.86, 0.09, t), (x, 0.1 * face, z), wood, r=0.04))
        parts.append(mk.cylinder(f"Rose{face}", 0.17, 0.05, (w / 2 - 0.28, 0.2 * face, 3.15), rot=(90, 0, 0), mat=brass, verts=24, bevel=0.012))
        parts.append(mk.sphere(f"Knob{face}", 0.17, (w / 2 - 0.28, 0.4 * face, 3.15), mat=brass, segments=20, rings=14))
        parts.append(mk.cylinder(f"Neck{face}", 0.06, 0.2, (w / 2 - 0.28, 0.28 * face, 3.15), rot=(90, 0, 0), mat=brass, verts=14))
    for z in (0.95, 3.8, 6.6):  # (the hinges, torn off with it)
        parts.append(pk.rounded(f"Strap{z}", (1.3, 0.05, 0.2), (-w / 2 + 0.6, -0.2, z), iron, r=0.02))
        parts.append(mk.cylinder(f"Pin{z}", 0.09, 0.42, (-w / 2 - 0.04, -0.14, z), mat=iron, verts=14))
        for dx in (0.25, 0.65, 1.05):
            parts.append(mk.sphere(f"Bolt{z}{dx}", 0.05, (-w / 2 + dx, -0.23, z), mat=iron, segments=10, rings=6))
    # where it is giving way: splits of raw wood beside the lock and across a panel
    for k, (x, z, a, n) in enumerate(((1.2, 3.8, 7, 1.9), (1.36, 2.6, -10, 1.3), (0.86, 4.8, 13, 1.6), (0.66, 5.7, -6, 1.1), (1.5, 4.7, 3, 1.0))):
        jag = [(-0.012, -0.5), (0.03, -0.3), (0.012, -0.22), (0.075, -0.02), (0.04, 0.06), (0.06, 0.2), (0.0, 0.5), (-0.03, 0.24), (-0.012, 0.14),
               (-0.07, 0.0), (-0.03, -0.1), (-0.055, -0.26)]
        for mat, grow, y in ((raw, 1.35, -0.2), (iron, 0.62, -0.212)):
            obj = mk.extrude_shape(f"Split{k}{grow}", [(px * grow, pz * n) for px, pz in jag], 0.03, (x, y, z), (90, 0, 0), mat=mat)
            obj.rotation_euler = (math.radians(90), math.radians(a), 0)
            parts.append(obj)
    return parts, []


@prop("WriterInk", pivot="bottom", material="SmoothPlastic", collide=False, texture=256, set="Meeting", exact=True)
def writer_ink():
    glass = mk.flat("Wi_Glass", srgb(16, 20, 30), 0.12)
    brass = pk.metal("Wi_Brass", (150, 112, 48), (206, 164, 84), rough=0.3, metallic=0.9)
    paper = mk.flat("Wi_Label", srgb(214, 200, 166), 0.8)
    return [mk.lathe("Bottle", [(0.0, 0.0), (0.27, 0.0), (0.3, 0.04), (0.3, 0.3), (0.22, 0.4), (0.13, 0.44), (0.13, 0.5), (0.0, 0.5)], mat=glass, segments=32),
            mk.lathe("Collar", [(0.13, 0.43), (0.165, 0.44), (0.165, 0.52), (0.11, 0.53), (0.09, 0.46)], mat=brass, segments=28, caps=False),
            pk.rounded("Label", (0.3, 0.02, 0.18), (0, -0.3, 0.18), paper, r=0.008)], []
