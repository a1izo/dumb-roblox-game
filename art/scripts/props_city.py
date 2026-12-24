"""The switch of the whole city (cinema/shots/win_new_world_bureau.py; the place: maps/venues/sets/steps.py), in the prop set "Scenes".

- CitySwitch: a floor frame like a signalman's: two iron quadrants with a toothed edge, the lever's pin between them 0.55 up, a
  contact box behind it (+Y) with two copper jaws, three fat cables off to the side.
- CitySwitchArm: the lever, red paint worn to the steel, a cross bar for two hands 3.5 over its pin. Along Z; its pivot is the middle
  of the whole, ARM_MIDDLE over the pin."""

import math

import modelkit as mk
import propkit as pk
from common import srgb
from props import prop

PIN = 0.55
ARM_MIDDLE = 1.59  # (the arm runs from 0.42 under its pin to 3.6 over it)


@prop("CitySwitch", pivot="bottom", material="Metal", collide=False, texture=1024, set="Scenes", exact=True)
def city_switch():
    iron = pk.metal("CS_Iron", (34, 38, 40), (62, 66, 68), rough=0.55, metallic=0.75)
    green = mk.noisy("CS_Paint", srgb(46, 66, 58), srgb(30, 44, 40), scale=6, detail=12, roughness=0.5, kind="paint")
    copper = pk.metal("CS_Copper", (150, 82, 46), (212, 132, 82), rough=0.28, metallic=0.95)
    brass = pk.metal("CS_Brass", (150, 112, 48), (206, 164, 84), rough=0.3, metallic=0.9)
    rubber = pk.rubber("CS_Rubber")
    cream = mk.noisy("CS_Porcelain", srgb(226, 218, 200), srgb(200, 190, 170), scale=8, roughness=0.3, kind="plastic")
    parts = [pk.rounded("Plate", (1.5, 1.7, 0.12), (0, 0, 0.06), iron, r=0.04)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(mk.cylinder(f"Bolt{sx}{sy}", 0.08, 0.08, (0.62 * sx, 0.72 * sy, 0.15), mat=brass, verts=6))
    # the quadrants: a sector each side of the arm, its rim toothed
    for s in (-1, 1):
        pts = [(-0.62, 0.1), (0.62, 0.1), (0.3, PIN)]
        n = 26
        for k in range(n + 1):
            a = math.radians(-20 + 85 * (1 - k / n) - 0)
            r = 1.12 + (0.05 if k % 2 else 0.0)
            pts.append((math.sin(a) * r, PIN + math.cos(a) * r))
        pts.append((-0.3, PIN))
        parts.append(mk.extrude_shape(f"Quadrant{s}", pts, 0.08, (0.2 * s, 0, 0), rot=(90, 0, 90), mat=green, bevel=0.012))
        parts.append(mk.cylinder(f"Boss{s}", 0.17, 0.1, (0.28 * s, 0, PIN), rot=(0, 90, 0), mat=brass, verts=24, bevel=0.015))
    parts.append(mk.cylinder("Pin", 0.07, 0.78, (0, 0, PIN), rot=(0, 90, 0), mat=brass, verts=18))
    # the contact box toward the hands, its jaws open upward; two porcelain insulators
    parts += [pk.rounded("Box", (1.0, 0.3, 0.72), (0, 0.98, 0.46), green, r=0.05), mk.box("Lid", (0.86, 0.03, 0.52), (0, 1.14, 0.46), mat=iron, bevel=0.012)]
    for s in (-1, 1):
        parts += [mk.cylinder(f"Insulator{s}", 0.12, 0.2, (0.3 * s, 0.98, 0.9), mat=cream, verts=20, bevel=0.03), mk.cylinder(f"Skirt{s}", 0.16, 0.05, (0.3 * s, 0.98, 0.88), mat=cream, verts=20, bevel=0.015),
                  mk.box(f"JawA{s}", (0.05, 0.2, 0.34), (0.3 * s - 0.05, 0.98, 1.14), mat=copper, bevel=0.012), mk.box(f"JawB{s}", (0.05, 0.2, 0.34), (0.3 * s + 0.05, 0.98, 1.14), mat=copper, bevel=0.012)]
    # the cables, off to the side and into the stone
    for k, y in enumerate((0.8, 0.98, 1.16)):
        parts.append(pk.sweep(f"Cable{k}", [(0.45, y * 0.96, 0.3), (0.8, y, 0.24), (1.3, y + 0.16 * (k - 1), 0.1), (2.2, y + 0.4 * (k - 1) + 0.2, 0.09), (3.2, y + 0.5 * (k - 1) + 0.6, 0.09)], 0.085, rubber, sides=12))
        parts.append(mk.cylinder(f"Gland{k}", 0.12, 0.14, (0.52, y * 0.96, 0.29), rot=(0, 90, 0), mat=brass, verts=16))
    return parts, []


@prop("CitySwitchArm", pivot="centre", material="Metal", collide=False, texture=512, set="Scenes", exact=True)
def city_switch_arm():
    red = mk.noisy("CS_Red", srgb(176, 26, 24), srgb(112, 14, 16), scale=7, detail=14, roughness=0.42, kind="paint")
    steel = pk.metal("CS_Steel", (96, 98, 104), (156, 158, 164), rough=0.28, metallic=0.9)
    brass = pk.metal("CS_Brass2", (150, 112, 48), (206, 164, 84), rough=0.3, metallic=0.9)
    copper = pk.metal("CS_Copper2", (150, 82, 46), (212, 132, 82), rough=0.28, metallic=0.95)
    grip = pk.rubber("CS_Grip")
    parts = [mk.extrude_shape("Bar", [(-0.12, -0.42), (0.12, -0.42), (0.15, 0.0), (0.12, 0.4), (0.075, 3.4), (-0.075, 3.4), (-0.12, 0.4), (-0.15, 0.0)], 0.16, rot=(90, 0, 90), mat=red, bevel=0.025),
             mk.cylinder("Eye", 0.2, 0.2, (0, 0, 0), rot=(0, 90, 0), mat=steel, verts=26, bevel=0.02),
             mk.cylinder("Cross", 0.075, 1.7, (0, 0, 3.5), rot=(0, 90, 0), mat=steel, verts=20), mk.cylinder("Tee", 0.13, 0.3, (0, 0, 3.46), mat=steel, verts=20, bevel=0.02)]
    for s in (-1, 1):
        parts += [mk.cylinder(f"Grip{s}", 0.1, 0.56, (0.5 * s, 0, 3.5), rot=(0, 90, 0), mat=grip, verts=22, bevel=0.03), mk.sphere(f"Ball{s}", 0.115, (0.87 * s, 0, 3.5), mat=brass, segments=18, rings=12)]
    # the latch's rod down its front, the blades that go in the jaws
    parts += [mk.tube("Rod", (0, -0.14, 0.9), (0, -0.1, 3.2), 0.022, mat=brass, verts=8), mk.box("Trigger", (0.3, 0.05, 0.07), (0, -0.16, 3.2), mat=brass, bevel=0.015), mk.box("Dog", (0.1, 0.1, 0.24), (0, -0.14, 0.95), mat=brass, bevel=0.015),
              mk.box("Yoke", (0.74, 0.1, 0.1), (0, 0.06, 1.02), mat=steel, bevel=0.015)]
    for s in (-1, 1):
        parts.append(mk.box(f"Blade{s}", (0.04, 0.4, 0.2), (0.3 * s, 0.16, 1.02), mat=copper, bevel=0.01))
    return parts, []
