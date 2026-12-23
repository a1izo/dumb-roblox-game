"""Props remade in the quality pass the owner asked for on 2026-12-23 ("look at all props and old 3d assets that are being
used and make them better quality they feel very low polished"). Each one is finished on every side a player can see, since
most of them stand free in a room, and each says why the old one failed.

Props face -Y and stand on z = 0; a station's look stands on the game's invisible desk at the design origin
(props_stations.py)."""

import random

import bpy
import modelkit as mk
import propkit as pk
import stationkit as sk
from common import srgb
from props import BUILDERS, prop

LAMP_WARM = (255, 214, 150)
# The terminal's face, where the old front desk had it (the game's own screen goes here).
RECEPTION_SCREEN = (0.9, -0.5, 4.5, 2.0, 1.25, 12)


@prop("BureauReception", pivot="bottom", material="Wood", collide=False, texture=1024, set="Agency", anchor=(0, 0),
      screen=RECEPTION_SCREEN)
def bureau_reception():
    """Bureau HQ's front desk. The hotel desk that stood here (StationReception) has a key wall behind it, and in the open
    lobby its bare back was a seven stud board in front of the sign wall. This one is an island, low enough to see over:
    toward the lifts (-Y) charcoal stone either side of a walnut bay with the Bureau's name in brass, a high counter with the
    check-in terminal and a low end for a wheelchair; toward the sign wall (+Y) the officer's side, with its worktop, drawers,
    pigeonholes, screen, telephone and lamp."""
    rng = random.Random(38)
    wood = mk.wood("Rcp_Wood", srgb(104, 68, 42), srgb(56, 35, 22), scale=4)
    slat = mk.wood("RcpSlat_Wood", srgb(118, 78, 48), srgb(66, 42, 26), scale=5)
    stone = mk.noisy("Rcp_Stone", srgb(40, 42, 47), srgb(62, 64, 70), scale=5, roughness=0.35)
    top = mk.noisy("RcpTop_Stone", srgb(196, 192, 184), srgb(228, 224, 216), roughness=0.25)
    brass = pk.metal("Rcp_Brass", (170, 134, 70), (210, 172, 94), rough=0.3, metallic=0.9)
    # (Thin metal bakes black at this size: letters and lines are a bright brass paint.)
    line = mk.flat("Rcp_Letters", srgb(224, 184, 100), 0.45)
    black = pk.paint("Rcp_Black", (22, 22, 24), rough=0.4)
    dark = pk.plastic("Rcp_Plastic", (26, 26, 29))
    key = pk.plastic("Rcp_Button", (56, 56, 61))
    paper = mk.noisy("Rcp_Paper", srgb(222, 216, 198), srgb(240, 236, 222), roughness=0.9)
    manila = mk.noisy("Rcp_Manila", srgb(196, 164, 104), srgb(216, 186, 126), roughness=0.9)
    cover = pk.plastic("Rcp_Cover", (84, 22, 26))
    navy = pk.plastic("Rcp_Navy", (30, 40, 66))
    white = pk.plastic("Rcp_White", (214, 212, 204))
    ink = mk.flat("Rcp_Ink", srgb(26, 24, 30), 0.6)
    x, y, z, w, h, tilt = RECEPTION_SCREEN
    x0, xm, x1 = -4.5, -2.7, 4.5  # the low end, where it steps up, the far end
    front, back = -1.55, 1.75  # the stone's face, the officer's edge
    high, low, work = 3.6, 2.9, 2.75
    parts, glows = [], []

    def block(name, a, b, mat, bevel=0.0):
        """A box between two corners."""
        size = tuple(b[k] - a[k] for k in range(3))
        parts.append(mk.box(name, size, tuple((a[k] + b[k]) / 2 for k in range(3)), mat=mat, bevel=bevel))

    # The front: a shadow gap at the floor, stone slabs with open joints, a brass line over the gap.
    block("Plinth", (x0 + 0.12, front + 0.16, 0.0), (x1 - 0.12, front + 0.5, 0.3), black)
    block("Core", (x0 + 0.05, front + 0.06, 0.28), (xm, front + 0.34, low - 0.12), black)
    block("Core", (xm, front + 0.06, 0.28), (x1 - 0.05, front + 0.34, high - 0.12), black)
    for a, b, up in ((x0, xm - 0.02, low), (xm + 0.02, -1.62, high), (1.62, 3.04, high), (3.08, x1, high)):
        for z0, z1 in ((0.3, 1.34), (1.38, up - 0.14)):
            block("Slab", (a, front, z0), (b, front + 0.1, z1), stone)
    block("Kick", (x0 + 0.04, front + 0.02, 0.265), (x1 - 0.04, front + 0.08, 0.3), line)
    # The walnut bay between them: upright slats on a dark board, the name on a black band across it.
    block("Bay", (-1.58, front + 0.02, 0.3), (1.58, front + 0.1, high - 0.14), black)
    n = 15
    for k in range(n):
        sx = -1.5 + 3.0 * k / (n - 1)
        for z0, z1 in ((0.34, 2.02), (2.86, high - 0.16)):
            block("Slat", (sx - 0.07, front - 0.07, z0), (sx + 0.07, front + 0.04, z1), slat)
    block("Band", (-1.58, front - 0.09, 2.04), (1.58, front + 0.04, 2.84), black, bevel=0.015)
    for zz in (2.09, 2.79):
        block("BandLine", (-1.54, front - 0.105, zz - 0.015), (1.54, front - 0.08, zz + 0.015), line)
    parts.append(pk.text("Name", "THE BUREAU", 0.42, (0, front - 0.125, 2.44), line, depth=0.03))
    parts.append(pk.text("NameJp", "受付", 0.4, (2.33, front - 0.03, 2.75), line, depth=0.03))
    # The ends: walnut in two panels between stiles, on the same shadow gap.
    for side, face, up in ((-1, x0, low), (1, x1, high)):
        inner = face - side * 0.3
        lo, hi = min(face, inner), max(face, inner)
        block("End", (lo + (0.03 if side < 0 else 0), front + 0.1, 0.28), (hi - (0.03 if side > 0 else 0), back, up - 0.12), wood)
        block("EndPlinth", (lo + 0.06, front + 0.3, 0.0), (hi - 0.06, back - 0.14, 0.3), black)
        a, b = sorted((face, face - side * 0.05))
        mid = (front + back) / 2 + 0.05
        for y0, y1 in ((front + 0.1, front + 0.28), (mid - 0.09, mid + 0.09), (back - 0.18, back)):
            block("Stile", (a, y0, 0.3), (b, y1, up - 0.14), slat, bevel=0.012)
        for z0, z1 in ((0.3, 0.52), (up - 0.34, up - 0.14)):
            block("Rail", (a + 0.002, front + 0.28, z0), (b - 0.002, back - 0.18, z1), slat, bevel=0.012)
    # The step between the two heights, seen from the low end.
    block("Step", (xm - 0.02, front + 0.1, low - 0.12), (xm + 0.2, -0.55, high - 0.12), wood, bevel=0.012)
    # The tops: pale stone over a brass line, a lit strip under the visitors' overhang.
    block("TopHigh", (xm - 0.1, front - 0.42, high - 0.12), (x1 + 0.08, -0.5, high + 0.02), top, bevel=0.035)
    block("TopLow", (x0 - 0.08, front - 0.42, low - 0.12), (xm + 0.02, 0.0, low + 0.02), top, bevel=0.035)
    block("CapR", (x1 - 0.36, -0.52, high - 0.12), (x1 + 0.08, back + 0.06, high + 0.02), top, bevel=0.03)
    block("CapL", (x0 - 0.08, -0.02, low - 0.12), (x0 + 0.36, back + 0.06, low + 0.02), top, bevel=0.03)
    block("LineHigh", (xm - 0.04, front - 0.34, high - 0.17), (x1 + 0.02, front - 0.3, high - 0.12), line)
    block("LineLow", (x0 - 0.02, front - 0.34, low - 0.17), (xm - 0.04, front - 0.3, low - 0.12), line)
    for a, b, up in ((xm + 0.05, x1 - 0.1, high), (x0 + 0.1, xm - 0.15, low)):
        glows.append(mk.box("Strip", (b - a, 0.05, 0.03), ((a + b) / 2, front - 0.12, up - 0.14),
                            mat=pk.glow("Rcp_Strip", LAMP_WARM, 2.5)))
    # The officer's side: the worktop, its edge, the board behind the knees, two pedestals.
    block("Work", (x0 + 0.3, front + 0.34, work - 0.1), (x1 - 0.3, 1.2, work), wood, bevel=0.02)
    block("WorkEdge", (x0 + 0.3, 1.19, work - 0.12), (x1 - 0.3, 1.24, work + 0.005), line)
    block("Modesty", (x0 + 0.3, front + 0.34, 0.1), (x1 - 0.3, front + 0.42, work - 0.1), wood)
    for lo, hi, drawers in ((-4.2, -2.7, 3), (2.7, 4.2, 2)):
        block("Pedestal", (lo, front + 0.42, 0.12), (hi, 1.02, work - 0.1), wood, bevel=0.015)
        block("PedestalFoot", (lo + 0.06, front + 0.5, 0.0), (hi - 0.06, 0.9, 0.12), black)
        cx, tall = (lo + hi) / 2, (work - 0.26) / drawers
        fronts = []
        for k in range(drawers):
            fronts += sk.drawer(f"Dr{lo}{k}", cx, -1.02, 0.16 + tall * (k + 0.5), hi - lo, tall, slat, line, brass=True)
        parts.extend(sk.turn_about(fronts, (cx, 0, 0), 180))
        for part, dx in ((p, 0) for p in fronts):
            part.location.x += dx
    # Cable tray and a tower computer in the knee hole, a foot rail.
    block("Tray", (-2.6, front + 0.44, 2.2), (2.6, front + 0.74, 2.26), black)
    parts.append(sk.cable("Lead", [(0.5, -0.7, work), (0.55, -0.95, 2.45), (1.6, -0.95, 2.3), (1.9, -0.6, 1.5)], dark, r=0.03))
    block("Tower", (1.7, -0.85, 0.12), (2.3, 0.55, 1.62), dark, bevel=0.03)
    block("TowerFace", (1.76, 0.545, 0.2), (2.24, 0.57, 1.54), key, bevel=0.01)
    for k in range(3):
        block("TowerSlot", (1.82, 0.565, 1.3 - k * 0.16), (2.18, 0.58, 1.38 - k * 0.16), dark)
    glows.append(mk.box("TowerLed", (0.05, 0.02, 0.05), (2.1, 0.585, 0.8), mat=pk.glow("Rcp_Led", (120, 200, 255), 4)))
    parts.append(mk.tube("FootRail", (-2.7, -0.4, 0.45), (1.7, -0.4, 0.45), 0.045, mat=line, verts=10))
    # Pigeonholes under the high counter: forms, folders, a stack of visitor cards.
    py0, py1, pz0, pz1 = -1.15, -0.56, work, high - 0.12
    block("HoleBack", (xm + 0.2, py0 - 0.05, pz0), (x1 - 0.3, py0, pz1), wood)
    cells = 8
    cw = (x1 - 0.3 - xm - 0.2) / cells
    for k in range(cells + 1):
        cx = xm + 0.2 + k * cw
        block("HoleSide", (cx - 0.02, py0, pz0), (cx + 0.02, py1, pz1), wood)
    for k in range(cells):
        cx = xm + 0.2 + (k + 0.5) * cw
        if k in (1, 4, 6):
            block("Shelf", (cx - cw / 2, py0, pz0 + 0.34), (cx + cw / 2, py1, pz0 + 0.37), wood)
        for level in ((0.0, 0.37) if k in (1, 4, 6) else (0.0,)):
            if (k, level) == (6, 0.37):
                continue
            tall = rng.uniform(0.08, 0.22)
            parts.append(mk.box("Stack", (cw - 0.12, 0.5, tall), (cx, -0.86 + rng.uniform(-0.03, 0.05), pz0 + level + tall / 2 + 0.002),
                                rot=(0, 0, rng.uniform(-3, 3)), mat=(paper, manila, paper, navy)[(k + int(level * 5)) % 4]))
    # The visitors' counter: the terminal and its keyboard, the bell, the register, a card holder.
    term, led = sk.lcd("Term_", RECEPTION_SCREEN, dark, key, stand_to=high + 0.02, border=0.08, back=0.16, foot=(1.0, 0.6))
    parts += term
    glows += led
    c = high + 0.02
    parts += sk.keyboard("Kb_", x, -1.45, c, dark, key, w=1.6, d=0.5, numpad=False)
    parts += [mk.lathe("Bell", [(0.2, 0.0), (0.2, 0.03), (0.18, 0.1), (0.12, 0.17), (0.04, 0.2), (0.0, 0.2)], (-1.95, -1.5, c + 0.02),
                       mat=brass, segments=18),
              mk.cylinder("BellBase", 0.23, 0.03, (-1.95, -1.5, c + 0.015), mat=black, verts=18),
              mk.cylinder("BellPin", 0.025, 0.06, (-1.95, -1.5, c + 0.24), mat=brass, verts=6)]
    parts += sk.open_book("Reg_", -0.9, -1.3, c, cover, paper, ink, rng, yaw=-5, w=1.15, d=0.75)
    parts += sk.pen("RegPen", (-0.2, -1.6, c + 0.03), (0.0, -1.3, c + 0.03), ink, brass)
    parts += [mk.box("CardFoot", (0.9, 0.34, 0.05), (3.2, -1.4, c + 0.025), mat=black, bevel=0.01),
              mk.box("CardPlate", (0.84, 0.05, 0.46), (3.2, -1.36, c + 0.27), rot=(-14, 0, 0), mat=brass, bevel=0.01),
              pk.text("CardText", "ID", 0.3, (3.2, -1.45, c + 0.27), ink, rot=(76, 0, 0), depth=0.006)]
    # The low end: a clipboard of the visitors' form.
    parts += [mk.box("Board", (0.8, 1.05, 0.03), (-3.6, -1.1, low + 0.036), rot=(0, 0, 8), mat=wood, bevel=0.01),
              mk.box("BoardSheet", (0.7, 0.88, 0.012), (-3.6, -1.14, low + 0.058), rot=(0, 0, 8), mat=paper),
              mk.box("BoardClip", (0.34, 0.12, 0.05), (-3.67, -0.62, low + 0.07), rot=(0, 0, 8), mat=pk.chrome(), bevel=0.01)]
    parts += sk.written("BoardInk", -3.6, -1.14, low + 0.068, ink, rng, lines=7, w=0.52, d=0.7, yaw=8)
    # The worktop: the officer's screen with its keyboard and mouse, the telephone, the lamp, a mug, papers, visitor passes.
    desk = []
    ofs, led = sk.lcd("Ofs_", (0.0, 0.0, work + 1.0, 1.7, 1.05, 6), dark, key, stand_to=work, border=0.07, back=0.16, foot=(0.8, 0.5))
    desk += ofs + [mk.box("OfsFace", (1.7, 0.03, 1.05), (0.0, -0.06, work + 1.0), rot=(-6, 0, 0), mat=pk.dark_glass("Rcp_Glass", (14, 20, 30)))]
    desk += led
    sk.turn_about(desk, (0, 0, 0), 180)
    for part in desk:
        part.location.x += -0.55
        part.location.y += 0.05
    parts += [p for p in desk if p not in led]
    glows += led
    parts += sk.keyboard("Kb2_", -0.55, 0.78, work, dark, key, w=1.5, d=0.5, numpad=True, yaw=180)
    parts += sk.mouse("M_", -1.6, 0.8, work, dark, key)
    ph, lines = sk.desk_phone("Ph_", 1.15, 0.45, work, dark, key, dark, yaw=168, lines=3)
    parts += ph
    glows += lines
    parts += [mk.lathe("LampBase", [(0.0, 0.0), (0.2, 0.0), (0.2, 0.05), (0.08, 0.12), (0.06, 0.4), (0.09, 0.55), (0.03, 0.6),
                                    (0.03, 1.15), (0.0, 1.15)], (2.1, 0.85, work + 0.005), mat=brass, segments=14),
              mk.lathe("LampShade", [(0.22, 1.5), (0.4, 1.05), (0.38, 1.05), (0.2, 1.48)], (2.1, 0.85, work + 0.005),
                       mat=pk.plastic("Rcp_Shade", (232, 222, 196)), segments=20, caps=False)]
    glows.append(mk.sphere("Bulb", 0.12, (2.1, 0.85, work + 1.29), mat=pk.glow("Rcp_Bulb", LAMP_WARM, 3), segments=10, rings=6))
    parts += sk.mug("Mug_", -2.3, 0.7, work, navy, inside=ink, handle_yaw=30)
    parts += sk.papers("Pp_", 3.35, 0.5, work, paper, rng, n=5, yaw=6)
    parts += sk.folder("Fl_", -3.3, 0.45, work, manila, paper, yaw=-7)
    for k, tone in enumerate((navy, cover, navy, white)):
        parts += sk.binder(f"Bn{k}_", 2.95 + k * 0.33, -0.2, work, tone, white, yaw=180, d=0.62, h=0.82)
    # (Keys and small fronts are a few pixels each: their rounded edges cost 20,000 triangles and crowded the bake.)
    for part in parts:
        if any(word in part.name for word in ("_Key", "_Num", "LineKey", "Drawer", "Holder", "Case")):
            part.modifiers.clear()
    return parts, glows


def _dry(key):
    """A campus prop without the snow lying on it, for one that stands indoors (2026-12-23: signs, a bust and the bins stood
    in heated halls with snow on them)."""
    built = BUILDERS[key]["build"]()
    dry = [part for part in built[0] if not any(m and "_Snow" in m.name for m in part.data.materials)]
    for part in built[0]:
        if part not in dry:
            bpy.data.objects.remove(part, do_unlink=True)
    return (dry, *built[1:])


@prop("HallSignStand", pivot="bottom", material="Wood", collide=True, texture=512, set="Campus")
def hall_sign_stand():
    """ExamSignStand, indoors."""
    return _dry("ExamSignStand")


@prop("HallBust", pivot="bottom", material="Slate", collide=True, texture=512, set="Campus")
def hall_bust():
    """BustStatue, indoors."""
    return _dry("BustStatue")


@prop("HallBins", pivot="bottom", material="WoodPlanks", collide=True, texture=256, set="Campus", exact=True)
def hall_bins():
    """BinStore, indoors."""
    return _dry("BinStore")
