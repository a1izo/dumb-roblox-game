"""Tokyo's karaoke box and konbini extras (set "Tokyo"): the karaoke console with its cordless mics
and song-search tablet, a mic stand, a floor speaker, a mirror ball, a song book, a tambourine, a
drinks tray, and for the konbini a magazine rack and a bank ATM.

Built to the semi-real standard (propkit). They face -Y and stand on z = 0 (the mirror ball hangs:
its pivot is its centre)."""

import math
import random

from mathutils import Euler, Vector

import modelkit as mk
import propkit as pk
from common import srgb
from props import prop


@prop("MicStand", pivot="bottom", material="Metal", collide=True, texture=512, set="Tokyo")
def mic_stand():
    """A boom mic stand: a weighted round base, a telescopic column, the boom tilted toward -Y and a
    wired mic in its clip."""
    chrome = pk.chrome("MS_Chrome")
    black = pk.plastic("MS_Black", (24, 24, 28))
    grille = pk.metal("MS_Grille", (70, 70, 74), (100, 100, 106), rough=0.5, metallic=0.7)
    top = (0, -1.3, 5.6)
    parts = [mk.cylinder("Base", 0.7, 0.12, (0, 0, 0.06), mat=black, verts=24, bevel=0.03),
             mk.cylinder("Column", 0.07, 3.6, (0, 0, 1.9), mat=chrome, verts=10),
             mk.cylinder("Sleeve", 0.05, 1.2, (0, 0, 4.2), mat=chrome, verts=10),
             mk.cylinder("Clutch", 0.12, 0.25, (0, 0, 3.7), mat=black, verts=12),
             mk.tube("Boom", (0, 0.5, 4.6), top, 0.04, mat=chrome, verts=8),
             mk.cylinder("Counter", 0.14, 0.4, (0, 0.6, 4.55), rot=(70, 0, 0), mat=black, verts=10),
             mk.tube("Clip", top, (0, -1.42, 5.52), 0.06, mat=black, verts=8),
             mk.tube("MicBody", (0, -1.42, 5.52), (0, -1.95, 5.22), 0.1, radius_end=0.12, mat=black, verts=12),
             mk.sphere("MicHead", 0.19, (0, -2.08, 5.15), mat=grille, segments=12, rings=8),
             mk.tube("Cable", (0, -1.42, 5.48), (0.08, -0.15, 0.15), 0.025, mat=black, verts=4)]
    return parts, []


@prop("MirrorBall", pivot="centre", material="Metal", collide=False, texture=512, set="Tokyo")
def mirror_ball():
    """A mirror ball 1.6 across on its chain and motor, hung from the ceiling: hundreds of little square mirrors,
    each set at its own glint, with dark grout between them."""
    import bmesh

    rng = random.Random(9)
    mirrors = [pk.metal(f"MB_Mirror{k}", (150 + 30 * k, 156 + 30 * k, 166 + 30 * k), (200 + 18 * k, 204 + 18 * k,
               212 + 16 * k), rough=0.05, metallic=1.0, scale=40) for k in range(3)]
    grout = pk.metal("MB_Grout", (40, 40, 44), (60, 60, 66), rough=0.6, metallic=0.4)
    chrome = pk.chrome("MB_Chrome")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=0.8)
    tiles = list(bm.faces)
    bmesh.ops.inset_individual(bm, faces=tiles, thickness=0.012, depth=0.004)
    bm.faces.index_update()
    tile_ids = set(f.index for f in tiles)  # (each tile one of the three glints; the inset's rims keep the grout)
    ball = mk._obj_from_bm("Ball", bm, grout)
    for m in mirrors:
        ball.data.materials.append(m)
    for poly in ball.data.polygons:
        poly.use_smooth = False
        if poly.index in tile_ids:
            poly.material_index = 1 + rng.randrange(3)
    parts = [ball,
             mk.cylinder("Motor", 0.18, 0.3, (0, 0, 0.94), mat=chrome, verts=12),  # (down on the ball's top)
             mk.cylinder("Chain", 0.03, 1.45, (0, 0, 1.8), mat=chrome, verts=4),
             mk.cylinder("Mount", 0.25, 0.08, (0, 0, 2.55), mat=chrome, verts=12)]
    return parts, []


@prop("Tambourine", pivot="bottom", material="SmoothPlastic", collide=False, texture=512, set="Tokyo")
def tambourine():
    """A karaoke room's tambourine lying on its side: a red plastic ring with its jingles."""
    ring = pk.plastic("TB_Ring", (200, 30, 40))
    jingle = pk.chrome("TB_Jingle")
    parts = [mk.torus("Ring", 0.45, 0.07, (0, 0, 0.07), mat=ring, major_segments=24, minor_segments=6)]
    for k in range(6):
        a = 2 * math.pi * k / 6
        parts.append(mk.cylinder("Jingle", 0.08, 0.04, (math.cos(a) * 0.45, math.sin(a) * 0.45, 0.14), mat=jingle,
                                 verts=8))
    return parts, []


@prop("DrinksTray", pivot="bottom", material="SmoothPlastic", collide=True, texture=512, set="Tokyo")
def drinks_tray():
    """A tray of the night's drinks: highballs, an oolong tea, a beer mug, coasters and a menu card."""
    rng = random.Random(9)
    tray = pk.plastic("DT_Tray", (30, 30, 34))
    glass = pk.metal("DT_Glass", (170, 190, 200), (210, 220, 228), rough=0.05, metallic=0.1)
    drinks = [pk.plastic("DT_Highball", (220, 200, 120)), pk.plastic("DT_Oolong", (120, 70, 30)),
              pk.plastic("DT_Beer", (230, 170, 40)), pk.plastic("DT_Melon", (90, 200, 90))]
    foam = pk.plastic("DT_Foam", (244, 240, 230))
    parts = [mk.box("Tray", (2.0, 1.3, 0.06), (0, 0, 0.03), mat=tray, bevel=0.02)]
    for k, (x, y) in enumerate(((-0.6, -0.3), (-0.1, 0.3), (0.45, -0.25), (0.7, 0.35))):
        h = rng.uniform(0.5, 0.75)
        parts += [mk.lathe("Glass", [(0.0, 0.0), (0.16, 0.0), (0.18, h), (0.165, h), (0.15, 0.04), (0.0, 0.04)],
                           (x, y, 0.06), mat=glass, segments=14),
                  mk.cylinder("Drink", 0.155, h * 0.8, (x, y, 0.1 + h * 0.4), mat=drinks[k], verts=14)]
        if k == 2:  # (a head of foam up to the rim)
            parts.append(mk.cylinder("Foam", 0.158, 0.07, (x, y, 0.1 + h * 0.8 + 0.035), mat=foam, verts=14))
    parts.append(mk.box("Menu", (0.5, 0.05, 0.7), (-0.75, 0.45, 0.4), rot=(-12, 0, 0), mat=pk.plastic("DT_Menu", (240, 70, 120))))
    return parts, []
