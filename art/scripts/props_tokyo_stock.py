"""Tokyo's shop fittings and street pieces remade in the owner's quality pass (2026-12-24): the konbini's shelves and
magazine rack, the jewellery case, the cosmetics counter, the clothes rail and mannequin, the bar stool, the recycling
bins, the guard rail, the song book, the taxi rank's sign and the bus shelter. Goods were plain coloured blocks and
clothes were planks. Each keeps its old box.

They face -Y and stand on z = 0."""

import math
import random

import bmesh

import modelkit as mk
import propkit as pk
from buildkit import Build, ink, ring_mesh, round_rect, steel
from common import srgb
from props import prop

GOODS = [(196, 36, 40), (244, 200, 56), (36, 100, 184), (238, 236, 228), (52, 140, 76), (232, 118, 36), (140, 60, 150), (36, 36, 42), (240, 150, 180)]


class Goods:
    """A shop's goods in their packets: every kind is a shape with its own print, stood in rows of the same thing."""

    def __init__(self, b, p):
        self.b = b
        self.c = [ink(f"{p}Good{k}_Plastic", c, 0.35) for k, c in enumerate(GOODS)]
        self.white, self.dark = self.c[3], self.c[7]

    def box(self, x, y, z, w, d, h, k):
        c, t = self.c[k % 9], self.c[(k + 3) % 9]
        self.b.box("Pack", (x - w / 2, y, z), (x + w / 2, y + d, z + h), c)
        self.b.box("PackBand", (x - w / 2 - 0.002, y - 0.006, z + h * 0.62), (x + w / 2 + 0.002, y, z + h * 0.86), self.white if k % 9 != 3 else t)
        self.b.box("PackWord", (x - w * 0.3, y - 0.01, z + h * 0.7), (x + w * 0.24, y - 0.006, z + h * 0.78), self.dark)
        self.b.box("PackPicture", (x - w * 0.3, y - 0.006, z + h * 0.14), (x + w * 0.3, y, z + h * 0.5), t)

    def bag(self, x, y, z, w, d, h, k):
        """A crisp bag: pillowed, crimped top and bottom, a round picture."""
        c, t = self.c[k % 9], self.c[(k + 4) % 9]
        rings = []
        for t0, bulge in ((0.0, 0.06), (0.08, 0.1), (0.3, 0.9), (0.6, 1.0), (0.9, 0.12), (1.0, 0.06)):
            hw, hd = w / 2 * (1.0 if bulge < 0.2 else 0.94), max(0.02, d / 2 * bulge)
            rings.append([(x + sx * hw * fx, y + d / 2 + sy * hd * fy, z + h * t0) for sx, sy, fx, fy in ((-1, 0, 1, 0), (-1, -1, 0.6, 0.85), (0, -1, 0, 1), (1, -1, 0.6, 0.85), (1, 0, 1, 0), (1, 1, 0.6, 0.85), (-1, 1, 0.6, 0.85))])
        self.b.add(ring_mesh("Bag", rings, c, close=True))
        self.b.add(mk.cylinder("BagPicture", w * 0.24, 0.02, (x, y - 0.0, z + h * 0.42), rot=(90, 0, 0), mat=t, verts=9))
        self.b.box("BagWord", (x - w * 0.3, y + 0.02, z + h * 0.68), (x + w * 0.3, y + 0.04, z + h * 0.78), self.white)

    def cup(self, x, y, z, r, h, k):
        """A pot of noodles: wider at its lid, a band of print."""
        c = self.c[k % 9]
        self.b.add(mk.lathe("Cup", [(0.0, 0.0), (r * 0.74, 0.0), (r * 0.94, h * 0.92), (r, h * 0.93), (r, h), (0.0, h)], (x, y + r, z), mat=self.white, segments=10))
        self.b.add(mk.lathe("CupBand", [(r * 0.8 + 0.005, h * 0.26), (r * 0.9 + 0.005, h * 0.72)], (x, y + r, z), mat=c, segments=10, caps=False))
        self.b.add(mk.cylinder("CupLid", r * 0.9, 0.012, (x, y + r, z + h + 0.004), mat=c, verts=10))

    def bottle(self, x, y, z, r, h, k):
        c = self.c[k % 9]
        self.b.add(mk.lathe("Bottle", [(0.0, 0.0), (r, 0.0), (r, h * 0.64), (r * 0.4, h * 0.84), (r * 0.4, h * 0.9)], (x, y + r, z), mat=c, segments=9, caps=False), mk.lathe("Label", [(r + 0.005, h * 0.2), (r + 0.005, h * 0.5)], (x, y + r, z), mat=self.white if k % 9 != 3 else self.c[2], segments=9, caps=False),
                   mk.cylinder("Cap", r * 0.46, h * 0.1, (x, y + r, z + h * 0.95), mat=self.dark if k % 2 else self.white, verts=8))

    def can(self, x, y, z, r, h, k):
        c = self.c[k % 9]
        self.b.add(mk.lathe("Can", [(0.0, 0.0), (r * 0.9, 0.0), (r, h * 0.06), (r, h * 0.92), (r * 0.86, h), (0.0, h)], (x, y + r, z), mat=c, segments=9), mk.lathe("CanBand", [(r + 0.004, h * 0.34), (r + 0.004, h * 0.6)], (x, y + r, z), mat=self.white, segments=9, caps=False))

    def row(self, rng, x0, x1, y, z, h, seed):
        """Fills a shelf's front from x0 to x1, two to four of each thing."""
        x, k = x0, seed
        kinds = ("bag", "cup", "box", "bottle", "bag", "box", "can", "tall")
        while x < x1 - 0.4:
            kind, col = kinds[k % len(kinds)], rng.randrange(9)
            w = {"bag": 0.72, "cup": 0.56, "box": 0.58, "bottle": 0.34, "can": 0.36, "tall": 0.44}[kind]
            for _ in range(rng.randrange(2, 4) if w > 0.5 else rng.randrange(3, 5)):
                if x + w > x1:
                    break
                cx = x + w / 2
                if kind == "bag":
                    self.bag(cx, y, z, w - 0.06, 0.42, min(h, 0.96), col)
                elif kind == "cup":
                    self.cup(cx, y, z, w / 2 - 0.03, min(h, 0.62), col)
                elif kind == "bottle":
                    self.bottle(cx, y, z, w / 2 - 0.03, min(h, 0.98), col)
                elif kind == "can":
                    self.can(cx, y, z, w / 2 - 0.025, 0.5, col)
                    if h > 1.0:
                        self.can(cx, y, z + 0.5, w / 2 - 0.025, 0.5, col)
                elif kind == "tall":
                    self.box(cx, y, z, w - 0.05, 0.3, min(h, 0.98), col)
                else:
                    self.box(cx, y, z, w - 0.05, 0.5, 0.58, col)
                x += w
            x += 0.06
            k += 1


@prop("StoreShelf", pivot="bottom", material="Metal", collide=True, texture=1024, set="Shops")
def store_shelf():
    """A konbini's double sided shelf 8 long: slotted uprights, four lipped shelves a side with their price tickets, rows of
    crisps, noodles, boxes, bottles and cans standing as a shop puts them, two or more of a kind, a header rail."""
    b, rng = Build(), random.Random(7)
    white, lip = pk.paint("SS_White_Paint", (216, 218, 220), rough=0.35, wear=8), ink("SSLip_Plastic", (236, 206, 60), 0.4)
    dark, grey = ink("SSDark_Plastic", (26, 27, 30), 0.6), pk.paint("SS_Grey_Paint", (120, 124, 130), rough=0.4, wear=8)
    paper, red = ink("SSPaper_Paper", (244, 243, 236), 0.7), ink("SSRed_Paint", (204, 36, 40), 0.5)
    g = Goods(b, "SS")
    b.box("Spine", (-4.0, -0.08, 0.3), (4.0, 0.08, 5.6), grey)
    b.box("Base", (-4.0, -1.44, 0.0), (4.0, 1.44, 0.34), dark)
    b.box("Header", (-4.0, -0.16, 5.6), (4.0, 0.16, 5.85), red, bevel=0.03)
    for s in (-1, 1):
        b.box("End", (s * 3.96, -1.5, 0.1), (s * 4.06, 1.5, 0.5), white, bevel=0.02)
        b.box("Upright", (s * 3.98, -0.14, 0.3), (s * 4.06, 0.14, 5.7), white, bevel=0.012)
    for side in (-1, 1):
        for i, z in enumerate((0.42, 1.78, 3.08, 4.38)):
            reach = 1.5 - 0.1 * i
            b.box("Shelf", (-3.98, side * 0.08, z - 0.05), (3.98, side * reach, z), white)
            b.box("Lip", (-3.98, side * reach, z - 0.1), (3.98, side * (reach + 0.04), z + 0.08), lip)
            for k in range(8):
                x = -3.6 + k * 1.02 + rng.uniform(-0.1, 0.1)
                b.box("Ticket", (x - 0.16, side * (reach + 0.04), z - 0.07), (x + 0.16, side * (reach + 0.05), z + 0.05), paper)
                b.box("TicketInk", (x - 0.11, side * (reach + 0.05), z - 0.03), (x + 0.05, side * (reach + 0.055), z + 0.015), red if k % 3 == 0 else dark)
            for x in (-3.9, 3.9):
                b.add(mk.extrude_shape("Arm", [(0.0, 0.0), (side * 1.2, 0.0), (0.0, -0.26)][::side], 0.05, (x, side * 0.1, z - 0.05), rot=(90, 0, 90), mat=grey))
            start = len(b.parts)
            g.row(rng, -3.88, 3.88, -(reach - 0.06), z, 1.08 if i < 3 else 1.0, i * 3 + (side > 0) * 2)
            if side > 0:  # (the far side's goods face the other way)
                for o in b.parts[start:]:
                    o.location = (-o.location.x, -o.location.y, o.location.z)
                    o.rotation_euler = (o.rotation_euler.x, o.rotation_euler.y, o.rotation_euler.z + math.pi)
    for side in (-1, 1):
        for x in (-2.0, 2.0):
            b.add(pk.text("HeaderWord", "お菓子" if x < 0 else "SNACKS", 0.24, (x * -side, side * 0.172, 5.72), paper, rot=(90, 0, 0 if side < 0 else 180), depth=0.004))
    return b.done()


FACE = [(0.0, 0.5), (0.18, 0.46), (0.28, 0.3), (0.27, 0.08), (0.2, -0.1), (0.09, -0.2), (0.11, -0.32), (0.42, -0.42), (0.46, -0.6), (-0.46, -0.6), (-0.42, -0.42), (-0.11, -0.32), (-0.09, -0.2), (-0.2, -0.1), (-0.27, 0.08), (-0.28, 0.3), (-0.18, 0.46)][::-1]


@prop("MagazineRack", pivot="bottom", material="SmoothPlastic", collide=True, texture=1024, set="Shops")
def magazine_rack():
    """A konbini's magazine stand under its front window, 8 long: three stepped tiers behind wire rails, magazines with their
    mastheads, cover stars and headline bars, fat comics stacked on the bottom deck, price strips, a header."""
    b, rng = Build(), random.Random(4)
    white, wire = pk.paint("MR_White_Paint", (218, 219, 218), rough=0.35, wear=6), steel("MR_Steel", 160, 0.24)
    paper, dark, skin = ink("MRPages_Paper", (240, 238, 230), 0.8), ink("MRInk_Paint", (22, 22, 28), 0.6), [ink(f"MRSkin{k}_Paint", c, 0.6) for k, c in enumerate(((236, 200, 170), (204, 158, 124)))]
    red = ink("MRRed_Paint", (206, 36, 44), 0.5)
    cover = [ink(f"MRCover{k}_Paper", c, 0.35) for k, c in enumerate(((214, 40, 60), (244, 204, 60), (40, 118, 200), (238, 236, 230), (32, 34, 44), (240, 130, 170), (64, 168, 110), (120, 80, 170)))]
    hair = [ink(f"MRHair{k}_Paint", c, 0.6) for k, c in enumerate(((26, 22, 24), (96, 58, 34), (206, 170, 100)))]
    b.add(mk.extrude_shape("Side", [(0.8, 0.0), (0.8, 3.0), (0.56, 3.0), (-0.72, 1.0), (-0.8, 0.8), (-0.8, 0.0)], 0.08, (-3.96, 0, 0), rot=(90, 0, 90), mat=white, bevel=0.015), mk.extrude_shape("Side", [(0.8, 0.0), (0.8, 3.0), (0.56, 3.0), (-0.72, 1.0), (-0.8, 0.8), (-0.8, 0.0)], 0.08, (3.96, 0, 0), rot=(90, 0, 90), mat=white, bevel=0.015))
    b.box("Back", (-3.92, 0.72, 0.0), (3.92, 0.78, 3.0), white)
    b.box("Kick", (-3.92, -0.66, 0.0), (3.92, 0.7, 0.16), dark)
    b.box("Deck", (-3.92, -0.78, 0.16), (3.92, 0.72, 0.24), white)
    b.box("Header", (-3.96, 0.5, 2.94), (3.96, 0.78, 3.23), red, bevel=0.02)
    b.words("HeaderWord", "雑誌  MAGAZINES", 0.25, (0, 0.486, 3.085), paper)
    # comics in stacks on the deck: bright spines out
    x = -3.7
    while x < 3.4:
        w, z, col = rng.uniform(0.62, 0.8), 0.24, rng.randrange(8)
        for k in range(rng.randrange(2, 5)):
            t = rng.uniform(0.09, 0.13)
            turn = rng.uniform(-3, 3)
            b.add(mk.box("Comic", (w, 0.92, t), (x + w / 2, -0.26, z + t / 2), rot=(0, 0, turn), mat=cover[(col + k) % 8]), mk.box("ComicPages", (w - 0.05, 0.93, t - 0.035), (x + w / 2 + 0.03, -0.25, z + t / 2), rot=(0, 0, turn), mat=paper))
            b.add(mk.box("SpineInk", (w * 0.5, 0.012, t * 0.4), (x + w / 2 - 0.05, -0.726, z + t / 2), rot=(0, 0, turn), mat=paper))
            z += t
        x += w + 0.1
    lean = math.radians(-18)
    for tier, (y, z) in enumerate(((-0.42, 0.98), (-0.02, 1.6), (0.36, 2.2))):
        b.box("Tier", (-3.92, y - 0.12, z - 0.04), (3.92, y + 0.3, z), white)
        b.box("Strip", (-3.92, y - 0.15, z - 0.13), (3.92, y - 0.12, z + 0.02), cover[1])
        for zz in (0.12, 0.26):
            b.add(mk.tube("Wire", (-3.92, y - 0.13, z + zz), (3.92, y - 0.13, z + zz), 0.016, mat=wire, verts=5))
        for k in range(9):
            b.add(mk.tube("WirePost", (-3.88 + k * 0.97, y - 0.13, z), (-3.88 + k * 0.97, y - 0.13, z + 0.26), 0.014, mat=wire, verts=4))
            b.box("Ticket", (-3.7 + k * 0.92, y - 0.158, z - 0.11), (-3.36 + k * 0.92, y - 0.15, z), paper)
        x = -3.84
        while x < 3.2:
            w, h, col = rng.uniform(0.64, 0.76), rng.uniform(0.88, 0.98), rng.randrange(8)
            tilt = rng.uniform(-2, 2)

            def on(dx, dz, lift, x=x, w=w, y=y, z=z, tilt=tilt):
                a = math.radians(tilt)
                u, v = dx * math.cos(a) + dz * math.sin(a), -dx * math.sin(a) + dz * math.cos(a)
                return x + w / 2 + u, y + 0.0 - v * math.sin(lean) - lift * math.cos(lean), z + 0.02 + v * math.cos(lean) - lift * math.sin(lean)

            def slab(name, ww, hh, dx, dz, lift, mat, thick=0.01):
                b.add(mk.box(name, (ww, thick, hh), on(dx, dz, lift), rot=(-18, tilt, 0), mat=mat))

            c, d = cover[col], cover[(col + 1 + rng.randrange(6)) % 8]
            slab("Pages", w, h, 0, h / 2, -0.03, paper, 0.05)
            slab("Cover", w - 0.01, h - 0.01, 0, h / 2, 0.0, c)
            slab("Masthead", w * 0.86, 0.13, 0, h * 0.88, 0.008, d)
            slab("Title", w * 0.6, 0.05, -w * 0.05, h * 0.88, 0.014, paper if d != cover[3] else dark)
            if rng.random() < 0.72:
                face = mk.extrude_shape("Star", [(u * 0.52, v * 0.62) for u, v in FACE], 0.01, on(w * 0.06, h * 0.5, 0.012), rot=(90 - 18, 0, 0), mat=skin[rng.randrange(2)])
                wig = mk.extrude_shape("Hair", [(u * 0.52, v * 0.62) for u, v in ((-0.33, 0.0), (-0.36, 0.34), (-0.2, 0.58), (0.06, 0.62), (0.3, 0.5), (0.36, 0.2), (0.33, 0.0), (0.25, 0.1), (0.22, 0.32), (-0.08, 0.3), (-0.25, 0.14))][::-1], 0.01, on(w * 0.06, h * 0.5, 0.019), rot=(90 - 18, 0, 0), mat=hair[rng.randrange(3)])
                b.add(face, wig)
            else:
                slab("Picture", w * 0.8, h * 0.42, 0, h * 0.54, 0.008, d)
                slab("PictureLow", w * 0.8, h * 0.14, 0, h * 0.4, 0.014, cover[(col + 4) % 8])
            for k in range(3):
                slab("Line", w * rng.uniform(0.3, 0.55), 0.035, -w * 0.18, h * (0.3 - 0.09 * k), 0.02, (paper, cover[1], dark)[(k + col) % 3])
            x += w + 0.02
    return b.done()


@prop("DisplayCase", pivot="bottom", material="SmoothPlastic", collide=True, texture=1024, set="Shops")
def display_case():
    """A jeweller's counter 6 long: a lacquered base in framed panels with brass lines, under a brass framed case with a
    necklace on its bust, ring boxes standing open, watches round their cushions, earrings on a card, price tents, all on
    velvet under a strip light, a tray and loupe on the staff's side. (The top is its frame alone: glass bakes solid.)"""
    b = Build()
    lacquer, panel = pk.plastic("DC_Lacquer_Plastic", (222, 214, 198), rough=0.2), pk.plastic("DC_Panel_Plastic", (238, 232, 218), rough=0.18)
    brass = pk.metal("DC_Brass", (184, 146, 76), (206, 168, 94), rough=0.25, metallic=0.9)
    velvet, cushion = mk.flat("DC_Velvet_Cloth", srgb(52, 22, 60), 0.95), ink("DCCushion_Cloth", (232, 226, 214), 0.9)
    gold, silver = pk.metal("DC_Gold", (214, 172, 80), (236, 196, 104), rough=0.16, metallic=1.0), steel("DC_Silver", 196, 0.12, 0.95)
    stone = [ink(f"DCStone{k}_Plastic", c, 0.05) for k, c in enumerate(((210, 236, 246), (196, 20, 50), (30, 80, 196), (30, 150, 96)))]
    dark, white = ink("DCDark_Plastic", (24, 20, 26), 0.4), ink("DCCard_Paper", (244, 242, 234), 0.7)
    b.box("Plinth", (-2.9, -1.08, 0.0), (2.9, 1.08, 0.24), dark)
    b.add(pk.rounded("Cabinet", (6.0, 2.4, 2.12), (0, 0, 1.28), lacquer, r=0.06))
    b.box("BrassLow", (-3.02, -1.22, 0.3), (3.02, 1.22, 0.36), brass)
    b.box("BrassHigh", (-3.05, -1.25, 2.3), (3.05, 1.25, 2.4), brass, bevel=0.02)
    for side in (-1, 1):
        for k in range(4):
            x = -2.2 + k * 1.467
            b.add(mk.box("Panel", (1.24, 0.03, 1.6), (x, side * 1.21, 1.33), mat=panel, bevel=0.012), pk.frame("PanelLine", 1.02, 1.38, 0.025, 0.02, (x, side * 1.23, 1.33), brass))
            if side > 0:
                b.add(mk.sphere("Knob", 0.05, (x + 0.42, 1.27, 1.6), mat=brass, segments=10, rings=6))
    for s in (-1, 1):
        b.add(mk.box("EndPanel", (0.03, 1.8, 1.6), (s * 3.01, 0, 1.33), mat=panel, bevel=0.012))
        for y in (-1.2, 1.2):
            b.add(pk.rounded("Post", (0.09, 0.09, 1.08), (s * 3.0, y, 2.94), brass, r=0.02))
        b.box("RailEnd", (s * 2.96, -1.24, 3.44), (s * 3.05, 1.24, 3.52), brass)
    for y in (-1.2, 1.2):
        b.box("Rail", (-3.05, y - 0.045, 3.44), (3.05, y + 0.045, 3.52), brass)
    b.box("Velvet", (-2.94, -1.16, 2.4), (2.94, 1.16, 2.47), velvet)
    b.box("Step", (-2.94, 0.3, 2.47), (2.94, 1.16, 2.62), velvet, bevel=0.012)
    b.lit(mk.box("CaseLight", (5.7, 0.14, 0.05), (0, 1.1, 3.42), mat=pk.glow("DC_Light", (255, 244, 230), 3)))
    # the busts with their necklaces
    for i, x in enumerate((-2.2, 0.0, 2.2)):
        rings = [[(x + rx * math.cos(a), 0.72 + ry * math.sin(a), z) for a in (math.tau * k / 18 for k in range(18))] for z, rx, ry in ((2.62, 0.3, 0.14), (2.86, 0.33, 0.17), (3.0, 0.27, 0.15), (3.08, 0.12, 0.1), (3.3, 0.1, 0.09), (3.36, 0.06, 0.05))]
        b.add(ring_mesh("Bust", rings, dark, close=True))
        chain = []
        for k in range(15):
            a = math.pi * k / 14
            chain.append((x + 0.17 * math.cos(a), 0.72 - 0.105 - 0.05 * math.sin(a), 3.04 - 0.16 * math.sin(a)))
        b.add(pk.sweep("Chain", chain, 0.012, (gold, silver, gold)[i], sides=5), mk.sphere("Pendant", 0.04, (x, 0.545, 2.85), scale=(0.9, 0.7, 1.2), mat=stone[i], segments=8, rings=6), mk.torus("PendantRim", 0.042, 0.01, (x, 0.555, 2.85), rot=(90, 0, 0), mat=gold, major_segments=10, minor_segments=4))
    # watches on their cushions
    for k, x in enumerate((-1.35, -0.95, 0.95, 1.35)):
        b.add(mk.soften(mk.cylinder("Cushion", 0.15, 0.24, (x, 0.7, 2.77), rot=(0, 90, 0), mat=cushion, verts=14, bevel=0.03)), mk.torus("Strap", 0.155, 0.03, (x, 0.7, 2.77), rot=(0, 90, 0), mat=(dark, silver, gold, dark)[k], major_segments=16, minor_segments=5),
              mk.cylinder("Watch", 0.085, 0.04, (x, 0.585, 2.88), rot=(48, 0, 0), mat=(silver, silver, gold, gold)[k], verts=14), mk.cylinder("Dial", 0.066, 0.046, (x, 0.583, 2.882), rot=(48, 0, 0), mat=(white, dark, white, dark)[k], verts=12))
    # ring boxes standing open on the lower deck
    for k in range(9):
        x = -2.52 + k * 0.63
        b.add(pk.rounded("RingBox", (0.32, 0.3, 0.14), (x, -0.62, 2.54), dark, r=0.03), mk.box("BoxLining", (0.26, 0.24, 0.02), (x, -0.62, 2.612), mat=cushion), mk.box("BoxLid", (0.32, 0.05, 0.28), (x, -0.45, 2.74), rot=(-14, 0, 0), mat=dark, bevel=0.02), mk.box("LidLining", (0.26, 0.012, 0.22), (x, -0.478, 2.735), rot=(-14, 0, 0), mat=cushion),
              mk.torus("Ring", 0.07, 0.014, (x, -0.63, 2.68), rot=(90, 0, 0), mat=gold if k % 2 else silver, major_segments=12, minor_segments=5), mk.sphere("Stone", 0.032, (x, -0.63, 2.765), mat=stone[k % 4], segments=6, rings=4))
        b.add(mk.box("Price", (0.16, 0.012, 0.09), (x, -0.86, 2.515), rot=(-24, 0, 0), mat=white), mk.box("PriceInk", (0.1, 0.006, 0.02), (x, -0.87, 2.52), rot=(-24, 0, 0), mat=dark))
    return b.done()


@prop("CosmeticsCounter", pivot="bottom", material="SmoothPlastic", collide=True, texture=1024, set="Shops")
def cosmetics_counter():
    """A department store's cosmetics counter 6 long, customers at -Y: a white lacquered base with gold feet and lines and a
    lit niche of perfume, a black glass top carrying testers, open palettes, a lipstick stand, brushes in a cup and a round
    mirror, the brand's tower with its lit name and a giant lipstick."""
    b, rng = Build(), random.Random(12)
    white, black = pk.plastic("CO_White_Plastic", (238, 234, 230), rough=0.16), ink("COBlack_Plastic", (16, 15, 18), 0.12)
    gold = pk.metal("CO_Gold", (206, 164, 92), (228, 188, 112), rough=0.2, metallic=0.95)
    mirror, glassy = steel("CO_Mirror", 206, 0.04, 1.0), [ink(f"COScent{k}_Plastic", c, 0.06) for k, c in enumerate(((240, 176, 170), (236, 206, 130), (150, 180, 220), (190, 130, 190)))]
    lips = [ink(f"COLip{k}_Plastic", c, 0.25) for k, c in enumerate(((190, 24, 48), (214, 90, 110), (130, 24, 60), (226, 120, 96), (160, 60, 70)))]
    blush, pale = ink("COPale_Paint", (246, 226, 218), 0.5), ink("COHair_Cloth", (40, 28, 26), 0.9)
    low, high, deep = 1.5, 2.86, 0.92
    b.box("Plinth", (-2.86, -1.06, 0.0), (2.86, 1.1, 0.22), gold)
    b.add(pk.rounded("Base", (6.0, 2.4 - deep, 3.0), (0, deep / 2, 1.7), white, r=0.06), mk.box("Low", (6.0, deep, low - 0.2), (0, -1.2 + deep / 2, 0.2 + (low - 0.2) / 2), mat=white, bevel=0.05, segments=2), mk.box("High", (6.0, deep, 3.2 - high), (0, -1.2 + deep / 2, (3.2 + high) / 2), mat=white, bevel=0.03))
    for s in (-1, 1):
        b.box("Stile", (s * 2.8, -1.2, low), (s * 3.0, -1.2 + deep, high), white, bevel=0.02)
    for k in range(25):  # (the low front fluted)
        b.add(mk.cylinder("Flute", 0.085, low - 0.44, (-2.76 + k * 0.23, -1.2, (low + 0.24) / 2), mat=white, verts=8))
    b.box("GoldLine", (-3.01, -1.22, low - 0.06), (3.01, -1.18, low), gold)
    b.box("GoldLine", (-3.01, -1.22, high), (3.01, -1.18, high + 0.05), gold)
    b.box("NicheBack", (-2.8, -0.3, low), (2.8, -0.27, high), blush)
    b.lit(mk.box("Shelf", (5.56, deep - 0.08, 0.05), (0, -1.2 + deep / 2, low + 0.025), mat=pk.glow("CO_Shelf", (255, 244, 236), 2)))
    b.add(pk.rounded("Top", (6.1, 2.5, 0.12), (0, 0, 3.25), black, r=0.03))

    def perfume(x, y, z, k, size=1.0):
        c, r = glassy[k % 4], 0.13 * size
        if k % 3 == 0:
            b.add(mk.box("Flacon", (0.26 * size, 0.13 * size, 0.32 * size), (x, y, z + 0.16 * size), mat=c, bevel=0.03 * size, segments=2))
            top = z + 0.32 * size
        elif k % 3 == 1:
            b.add(mk.lathe("Flacon", [(0.0, 0.0), (r * 0.6, 0.0), (r * 1.1, r * 0.7), (r * 1.1, r * 1.3), (r * 0.4, r * 2.2), (0.0, r * 2.2)], (x, y, z), mat=c, segments=14))
            top = z + r * 2.2
        else:
            b.add(mk.lathe("Flacon", [(0.0, 0.0), (r * 0.8, 0.0), (r * 0.8, r * 2.7), (r * 0.3, r * 2.9), (0.0, r * 2.9)], (x, y, z), mat=c, segments=6))
            top = z + r * 2.9
        b.add(mk.cylinder("Collar", 0.045 * size, 0.05 * size, (x, y, top + 0.02 * size), mat=gold, verts=8), mk.cylinder("Stopper", 0.06 * size, 0.11 * size, (x, y, top + 0.09 * size), mat=gold if k % 2 else black, verts=10, bevel=0.012 * size))

    for k in range(9):
        x = -2.4 + k * 0.6
        if k % 3 == 2:
            b.add(mk.box("GiftBox", (0.4, 0.3, 0.44), (x, -0.72, low + 0.27), mat=black, bevel=0.012), mk.box("GiftRibbon", (0.06, 0.31, 0.45), (x, -0.72, low + 0.271), mat=gold), mk.box("GiftRibbon", (0.41, 0.31, 0.06), (x, -0.72, low + 0.3), mat=gold))
        else:
            b.add(mk.cylinder("Riser", 0.2, 0.12 + 0.12 * (k % 2), (x, -0.72, low + 0.11 + 0.06 * (k % 2)), mat=white, verts=18, bevel=0.012))
            perfume(x, -0.72, low + 0.17 + 0.12 * (k % 2), k, 1.25)
    # the tower
    b.add(pk.rounded("Tower", (1.8, 1.0, 2.36), (0, 0.5, 4.49), white, r=0.05), mk.box("TowerCap", (1.9, 1.1, 0.06), (0, 0.5, 5.675), mat=gold), mk.box("TowerFoot", (1.9, 1.1, 0.08), (0, 0.5, 3.35), mat=gold))
    b.add(mk.box("Poster", (1.44, 0.02, 1.2), (0, -0.01, 4.16), mat=blush), pk.frame("PosterFrame", 1.5, 1.26, 0.03, 0.03, (0, -0.015, 4.16), gold))
    face = [(u * 0.92, v * 0.92) for u, v in FACE]
    b.add(mk.extrude_shape("Face", face, 0.012, (0.16, -0.026, 4.12), rot=(90, 0, 0), mat=ink("COSkin_Paint", (232, 190, 164), 0.6)), mk.extrude_shape("Hair", [(u * 0.92, v * 0.92) for u, v in ((-0.36, -0.3), (-0.38, 0.3), (-0.22, 0.56), (0.05, 0.62), (0.3, 0.5), (0.37, 0.2), (0.38, -0.36), (0.26, -0.3), (0.25, 0.2), (0.12, 0.34), (-0.12, 0.34), (-0.26, 0.12), (-0.27, -0.28))][::-1], 0.012, (0.16, -0.034, 4.12), rot=(90, 0, 0), mat=pale))
    b.add(mk.extrude_shape("Mouth", [(-0.08, 0.0), (-0.03, 0.035), (0, 0.022), (0.03, 0.035), (0.08, 0.0), (0, -0.045)][::-1], 0.012, (0.16, -0.034, 4.08), rot=(90, 0, 0), mat=lips[0]))
    for s in (-1, 1):
        b.add(mk.box("Lash", (0.1, 0.01, 0.022), (0.16 + s * 0.11, -0.034, 4.27), rot=(0, s * 8, 0), mat=pale), mk.box("Brow", (0.12, 0.01, 0.018), (0.16 + s * 0.11, -0.034, 4.35), rot=(0, s * 10, 0), mat=pale))
    b.lit(mk.box("Logo", (1.44, 0.04, 0.4), (0, -0.02, 5.22), mat=pk.glow("CO_Logo", (255, 220, 200), 3)))
    b.words("LogoWord", "LUMIERE", 0.3, (0, -0.045, 5.215), black)
    # on the glass: testers on their tray
    b.add(pk.rounded("Tray", (1.5, 0.66, 0.06), (-2.05, -0.62, 3.34), gold, r=0.025))
    for k in range(5):
        perfume(-2.6 + k * 0.28, -0.56 + 0.1 * (k % 2), 3.37, k + 1, 0.92)
    # the lipsticks in their steps
    for r in range(3):
        b.box("Step", (-1.0, -0.96 + r * 0.17, 3.31), (0.0, -0.79 + r * 0.17, 3.37 + r * 0.08), white, bevel=0.012)
        for k in range(6):
            x, y, z = -0.9 + k * 0.16, -0.875 + r * 0.17, 3.37 + r * 0.08
            b.add(mk.cylinder("LipCase", 0.04, 0.12, (x, y, z + 0.06), mat=gold, verts=8), mk.cylinder("Lipstick", 0.028, 0.1, (x, y, z + 0.16), mat=lips[(k + r) % 5], verts=8, radius2=0.016))
    # palettes lying open
    for i, x in enumerate((0.5, 1.12)):
        b.add(mk.box("Palette", (0.5, 0.32, 0.035), (x, -0.8, 3.33), mat=black, bevel=0.012), mk.box("PaletteLid", (0.5, 0.03, 0.32), (x, -0.61, 3.49), rot=(-14, 0, 0), mat=black, bevel=0.012), mk.box("PaletteMirror", (0.42, 0.008, 0.25), (x, -0.63, 3.49), rot=(-14, 0, 0), mat=mirror))
        for r in range(2):
            for c in range(4):
                b.add(mk.box("Pan", (0.09, 0.11, 0.012), (x - 0.165 + c * 0.11, -0.865 + r * 0.13, 3.352), mat=(lips + glassy)[(i * 4 + r * 3 + c * 2) % 9]))
    # the mirror and the brushes
    b.add(mk.cylinder("MirrorFoot", 0.28, 0.05, (2.1, -0.5, 3.335), mat=gold, verts=22, bevel=0.012), mk.cylinder("MirrorStem", 0.035, 0.42, (2.1, -0.5, 3.56), mat=gold, verts=10), mk.torus("MirrorRim", 0.43, 0.04, (2.1, -0.5, 4.18), rot=(82, 0, 0), mat=gold, major_segments=28, minor_segments=6), mk.cylinder("Mirror", 0.42, 0.03, (2.1, -0.5, 4.18), rot=(82, 0, 0), mat=mirror, verts=28))
    b.add(mk.lathe("BrushCup", [(0.0, 0.0), (0.13, 0.0), (0.15, 0.3), (0.13, 0.3), (0.12, 0.06), (0.0, 0.06)], (2.72, -0.66, 3.31), mat=black, segments=14))
    for k in range(6):
        a = math.tau * k / 6
        p, q = (2.72 + 0.05 * math.cos(a), -0.66 + 0.05 * math.sin(a), 3.4), (2.72 + 0.14 * math.cos(a), -0.66 + 0.14 * math.sin(a), 3.8 + 0.08 * (k % 3))
        b.add(mk.tube("Brush", p, q, 0.014, mat=gold, verts=5), mk.sphere("Bristle", 0.045, (q[0], q[1], q[2] + 0.05), scale=(0.8, 0.8, 1.5), mat=pale if k % 2 else lips[1], segments=7, rings=5))
    for s in (-1, 1):
        b.box("EndLine", (s * 3.0, -0.9, 0.4), (s * 3.012, 0.9, 0.44), gold)
        b.box("EndLine", (s * 3.0, -0.9, 2.9), (s * 3.012, 0.9, 2.94), gold)
    return b.done()


def _garment(b, x, top, kind, cloth, trim, metal, wood, rng):
    """A garment on its hanger, seen edge on along the rail: shoulders sloping off the hanger, sleeves hanging, folds
    deepening to the hem. Across the rail is Y, along it X (thin)."""
    turn = rng.uniform(-0.07, 0.07)
    hook = [(x, 0.07 * math.cos(a), top + 0.07 * math.sin(a)) for a in (math.radians(d) for d in (-20, 30, 80, 130, 180, 225, 270))]
    b.add(pk.sweep("Hook", hook + [(x, 0.0, top - 0.24)], 0.014, metal, sides=5))
    neck = top - 0.24
    long, half, thick = {"shirt": (2.1, 0.62, 0.1), "coat": (3.3, 0.68, 0.15), "dress": (3.0, 0.5, 0.1), "knit": (1.9, 0.66, 0.14)}[kind]
    b.add(pk.sweep("Hanger", [(x, -half * 0.9, neck - 0.26), (x, -0.2, neck - 0.06), (x, 0, neck), (x, 0.2, neck - 0.06), (x, half * 0.9, neck - 0.26)], 0.028, wood, sides=5))
    n = 18
    flare = {"shirt": 1.02, "coat": 1.14, "dress": 1.45, "knit": 0.98}[kind]
    rings = []
    for t in (0.0, 0.03, 0.1, 0.3, 0.55, 0.8, 1.0):
        z = neck - 0.04 - long * t
        w = 0.17 if t == 0 else half * (0.55 if t == 0.03 else 0.94 if t == 0.1 else 0.95 + (flare - 0.95) * (t - 0.1) / 0.9)
        if kind == "dress" and t == 0.3:
            w *= 0.82
        d = thick * (0.5 if t < 0.05 else 0.9 + 0.35 * t)
        ring = []
        for k in range(n):
            a = math.tau * k / n
            fold = 1 + 0.45 * t * math.sin(k * 2.4 + x * 7)
            ring.append((x + d * math.sin(a) * fold + turn * w * math.cos(a), w * math.cos(a), z + (0.0 if t > 0.12 else -0.16 * abs(math.cos(a)) * (t > 0)) + 0.03 * t * math.sin(k * 1.9 + x)))
        rings.append(ring)
    b.add(mk.soften(ring_mesh("Garment", rings, cloth, close=True)))
    if kind != "dress":
        for s in (-1, 1):
            y0 = s * half * 0.88
            arm = [(x + turn * y0, y0, neck - 0.3), (x + turn * y0, y0 + s * 0.14, neck - 0.62), (x + turn * y0 + 0.02, y0 + s * 0.17, neck - 1.2), (x + 0.03, y0 + s * 0.14, neck - 1.85)]
            b.add(pk.sweep("Sleeve", arm, [0.11, 0.13, 0.12, 0.11], cloth, sides=8), pk.sweep("Cuff", [arm[-1], (arm[-1][0], arm[-1][1], arm[-1][2] - 0.12)], 0.118, trim, sides=8))
    b.add(ring_mesh("Collar", [[(x + rx * math.sin(math.tau * k / 12), ry * math.cos(math.tau * k / 12), neck + z) for k in range(12)] for z, rx, ry in ((-0.12, thick * 0.8, 0.24), (0.0, thick * 0.7, 0.2), (0.03, thick * 0.5, 0.17), (-0.05, thick * 0.4, 0.15))], trim))
    if kind in ("coat", "shirt"):
        b.add(pk.sweep("Front", [(x - thick * 1.06, 0.03, neck - 0.3), (x - thick * 1.2, 0.03, neck - 1.0), (x - thick * 1.3, 0.04, neck - long * 0.96)], 0.014, trim, sides=4))


@prop("ClothesRack", pivot="bottom", material="Metal", collide=True, texture=1024, set="Shops")
def clothes_rack():
    """A shop's clothes rail 6 long on castors: shirts, knits, coats and dresses on wooden hangers, each with shoulders,
    sleeves and folds, tags hanging, a size divider, two folded jumpers and boots on the shelf below."""
    b, rng = Build(), random.Random(9)
    metal, dark = steel("CR_Chrome", 172, 0.2, 0.9), ink("CRDark_Plastic", (20, 20, 23), 0.5)
    wood = mk.wood("CR_Wood", srgb(150, 106, 64), srgb(110, 74, 42), scale=8)
    cloths = [mk.noisy(f"CR{k}_Cloth", srgb(*[int(c * 0.88) for c in rgb]), srgb(*rgb), scale=20, roughness=0.95) for k, rgb in enumerate(((48, 62, 98), (196, 182, 158), (134, 34, 46), (226, 224, 216), (74, 88, 72), (38, 38, 44), (196, 142, 60), (150, 116, 140)))]
    paper = ink("CRTag_Paper", (244, 240, 228), 0.8)
    b.add(mk.tube("Rail", (-2.92, 0, 4.92), (2.92, 0, 4.92), 0.055, mat=metal, verts=12))
    for s in (-1, 1):
        x = s * 2.92
        b.add(mk.tube("Upright", (x, 0, 0.36), (x, 0, 5.0), 0.06, mat=metal, verts=12), mk.sphere("Finial", 0.085, (x, 0, 4.98), mat=metal, segments=12, rings=8), mk.tube("Foot", (x, -0.86, 0.34), (x, 0.86, 0.34), 0.055, mat=metal, verts=10), mk.cylinder("Joint", 0.09, 0.16, (x, 0, 0.4), mat=metal, verts=12))
        for y in (-0.86, 0.86):
            b.add(mk.cylinder("Castor", 0.13, 0.08, (x, y, 0.13), rot=(0, 90, 0), mat=dark, verts=14), mk.box("Fork", (0.12, 0.09, 0.14), (x, y, 0.27), mat=metal, bevel=0.02))
    for y in (-0.55, -0.18, 0.18, 0.55):
        b.add(mk.tube("ShelfRod", (-2.92, y, 0.44), (2.92, y, 0.44), 0.03, mat=metal, verts=6))
    kinds = ("shirt", "shirt", "knit", "coat", "coat", "dress", "dress", "shirt", "knit", "knit", "coat", "shirt", "shirt", "dress", "coat")
    x = -2.62
    for k, kind in enumerate(kinds):
        cloth, trim = cloths[(k * 3 + k // 4) % 8], cloths[(k * 3 + k // 4 + (0 if kind == "knit" else 5)) % 8]
        _garment(b, x, 4.95, kind, cloth, trim, metal, wood, rng)
        if k % 2 == 0:
            y = -0.7 if kind != "dress" else -0.4
            b.add(mk.box("Tag", (0.012, 0.13, 0.2), (x + 0.02, y - 0.12, 3.3 if kind != "dress" else 4.1), rot=(8, 0, 0), mat=paper))
        x += {"coat": 0.42, "knit": 0.38, "shirt": 0.32, "dress": 0.33}[kind]
    b.add(mk.cylinder("Divider", 0.2, 0.03, (-0.05, 0, 4.92), rot=(0, 90, 0), mat=paper, verts=16))
    # the shelf's folded jumpers and a pair of boots
    for i, (x, col) in enumerate(((-2.0, 6), (-0.9, 0))):
        for k in range(3):
            b.add(mk.soften(pk.rounded("Folded", (0.86, 0.9, 0.17), (x + 0.02 * k, 0.0, 0.56 + k * 0.16), cloths[(col + k * 2) % 8], r=0.07)))
    leather = ink("CRBoot_Leather", (84, 48, 30), 0.4)
    for s in (-1, 1):
        x = 1.5 + s * 0.2
        rings = [[(x + rx * math.cos(a), cy + ry * math.sin(a), z) for a in (math.tau * k / 14 for k in range(14))] for z, cy, rx, ry in ((0.5, -0.1, 0.13, 0.34), (0.6, -0.1, 0.14, 0.35), (0.72, -0.02, 0.13, 0.27), (0.84, 0.1, 0.12, 0.15), (1.3, 0.12, 0.14, 0.16), (1.34, 0.12, 0.13, 0.15))]
        b.add(ring_mesh("Boot", rings, leather, close=True), mk.box("Sole", (0.27, 0.7, 0.05), (x, -0.1, 0.49), mat=dark, bevel=0.015))
    return b.done()


@prop("Mannequin", pivot="bottom", material="SmoothPlastic", collide=True, texture=512, set="Shops", normal=512)
def mannequin():
    """A shop window's figure in the season's clothes: a camel overcoat open over a jumper, its lapels, pockets and belt loops,
    a knotted scarf, slim trousers and boots, one hand on its hip, on a steel disc; the head is the owner's own faceless one."""
    from props_tokyo_shops import mannequin_head

    b = Build()
    skin = pk.plastic("MN_Skin_Plastic", (206, 204, 198), rough=0.22)
    coat, edge = mk.noisy("MN_Coat_Cloth", srgb(150, 112, 70), srgb(166, 126, 82), scale=24, roughness=0.95), mk.noisy("MNTrim_Cloth", srgb(118, 84, 50), srgb(132, 96, 58), scale=24, roughness=0.95)
    knit, scarf = mk.flat("MNKnit_Cloth", srgb(40, 42, 50), 0.95), mk.noisy("MN_Scarf_Cloth", srgb(140, 30, 40), srgb(160, 40, 50), scale=24, roughness=0.95)
    slacks, boot, metal = mk.flat("MNSlacks_Cloth", srgb(34, 36, 46), 0.9), ink("MNBoot_Leather", (26, 20, 18), 0.35), steel("MN_Steel", 150, 0.2)
    b.add(mk.cylinder("Base", 0.9, 0.08, (0, 0, 0.04), mat=metal, verts=36, bevel=0.025), mk.cylinder("Rod", 0.04, 0.8, (0.2, 0.24, 0.45), mat=metal, verts=8))

    def ring(z, cx, cy, rx, ry, n=20, wave=0.0, gap=None):
        out = []
        for k in range(n):
            a = math.tau * k / n
            w = 1 + wave * math.sin(k * 2.2 + 0.4)
            out.append((cx + rx * w * math.cos(a), cy + ry * w * math.sin(a), z))
        return out

    # legs, one a little forward
    for s, fy in ((-1, -0.1), (1, 0.06)):
        x = s * 0.21
        b.add(mk.soften(ring_mesh("Leg", [ring(z, x + s * dx, fy * f, r, r * 1.05, 12) for z, r, dx, f in ((0.5, 0.125, 0.02, 1.0), (0.9, 0.14, 0.02, 1.0), (1.5, 0.15, 0.0, 0.8), (2.2, 0.2, 0.0, 0.4), (2.75, 0.23, 0.0, 0.1))], slacks, close=True)))
        b.add(ring_mesh("Boot", [ring(z, x + s * 0.02, fy + cy, rx, ry, 14) for z, cy, rx, ry in ((0.1, -0.13, 0.13, 0.3), (0.2, -0.13, 0.135, 0.31), (0.32, -0.05, 0.125, 0.23), (0.44, 0.0, 0.125, 0.14), (0.66, 0.0, 0.135, 0.15))], boot, close=True), mk.box("Sole", (0.27, 0.6, 0.05), (x + s * 0.02, fy - 0.13, 0.095), mat=boot, bevel=0.015))
    # jumper: the body under the coat
    b.add(mk.soften(ring_mesh("Jumper", [ring(z, 0, -0.02, rx, ry) for z, rx, ry in ((2.4, 0.4, 0.26), (2.9, 0.38, 0.26), (3.4, 0.4, 0.27), (3.9, 0.46, 0.3), (4.2, 0.48, 0.27), (4.45, 0.3, 0.2), (4.7, 0.16, 0.16))], knit, close=True)))
    # the coat: a skin open down the front, from one edge round the back to the other
    n = 30

    def shell(scale):
        rings = []
        for z, rx, ry, gap, wave in ((1.2, 0.72, 0.52, 34, 0.05), (1.7, 0.67, 0.48, 31, 0.04), (2.3, 0.59, 0.43, 27, 0.03), (2.9, 0.51, 0.38, 24, 0.015), (3.3, 0.5, 0.37, 24, 0.01), (3.8, 0.55, 0.39, 26, 0.0), (4.15, 0.62, 0.36, 28, 0.0), (4.35, 0.55, 0.31, 32, 0.0), (4.5, 0.32, 0.25, 40, 0.0), (4.62, 0.22, 0.21, 48, 0.0)):
            row = []
            for k in range(n + 1):
                a = math.radians(-90 + gap + (360 - 2 * gap) * k / n)
                w = scale + wave * math.sin(k * 1.7)
                row.append((rx * w * math.cos(a), ry * w * math.sin(a), z))
            rings.append(row)
        return rings

    outer, inner = shell(1.0), shell(0.95)
    bm = bmesh.new()
    vo, vi = [[bm.verts.new(p) for p in row] for row in outer], [[bm.verts.new(p) for p in row] for row in inner]
    for j in range(len(vo) - 1):
        for k in range(n):
            bm.faces.new((vo[j][k], vo[j][k + 1], vo[j + 1][k + 1], vo[j + 1][k]))
            bm.faces.new((vi[j][k], vi[j + 1][k], vi[j + 1][k + 1], vi[j][k + 1]))
        for k in (0, n):
            quad = (vo[j][k], vo[j + 1][k], vi[j + 1][k], vi[j][k])
            bm.faces.new(quad if k == 0 else quad[::-1])
    for j in (0, len(vo) - 1):
        for k in range(n):
            quad = (vo[j][k], vi[j][k], vi[j][k + 1], vo[j][k + 1])
            bm.faces.new(quad if j == 0 else quad[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    b.add(mk.soften(mk._obj_from_bm("Coat", bm, coat)))
    mk.smooth(b.parts[-1])
    for k in (0, n):
        b.add(pk.sweep("CoatEdge", [outer[j][k] for j in range(6)], 0.022, edge, sides=5))
    for s in (-1, 1):
        lap = [(0.0, 0.0), (s * 0.2, 0.1), (s * 0.34, -0.14), (s * 0.24, -0.26), (s * 0.3, -0.36), (s * 0.02, -1.0)]
        b.add(mk.extrude_shape("Lapel", lap if s < 0 else lap[::-1], 0.04, (s * 0.15, -0.36, 4.42), rot=(90 - 6, 0, s * 14), mat=edge, bevel=0.012))
        b.add(mk.box("Pocket", (0.26, 0.03, 0.1), (s * 0.45, -0.36, 2.62), rot=(0, 0, s * 38), mat=edge, bevel=0.012), mk.sphere("Button", 0.035, (0.24 if s > 0 else 0.25, -0.385, 3.2 if s > 0 else 2.75), scale=(1, 0.5, 1), mat=boot, segments=8, rings=5))
    # arms: the right hangs, the left's hand is on its hip
    hang = [(-0.3, 0.0, 4.34), (-0.52, 0.0, 4.25), (-0.68, 0.02, 3.98), (-0.76, 0.03, 3.4), (-0.78, -0.02, 2.85), (-0.76, -0.12, 2.5)]
    hip = [(0.3, 0.0, 4.34), (0.52, 0.0, 4.25), (0.7, 0.04, 3.98), (0.86, 0.12, 3.45), (0.88, 0.1, 3.3), (0.74, -0.08, 3.08), (0.58, -0.24, 2.92)]
    for arm, hand in ((hang, (-0.755, -0.15, 2.33)), (hip, (0.5, -0.33, 2.86))):
        b.add(pk.sweep("Sleeve", arm, [0.12, 0.165, 0.17, 0.15, 0.145, 0.14, 0.14][:len(arm)], coat, sides=14))
        mk.soften(b.parts[-1])
        p, q = arm[-2], arm[-1]
        b.add(pk.sweep("Cuff", [tuple(q[i] - (q[i] - p[i]) * 0.3 for i in range(3)), tuple(q[i] + (q[i] - p[i]) * 0.04 for i in range(3))], 0.152, edge, sides=14))
        b.add(mk.soften(mk.sphere("Palm", 0.1, hand, scale=(0.6, 0.9, 1.25), mat=skin, segments=12, rings=8)))
        for k in range(4):
            y = hand[1] - 0.06 + 0.04 * k
            tip = (hand[0] + (0.01 if hand[0] < 0 else 0.12), y - 0.02, hand[2] - (0.24 if hand[0] < 0 else 0.1))
            b.add(pk.sweep("Finger", [(hand[0], y, hand[2] - 0.06), tip], [0.028, 0.02], skin, sides=6))
    # the scarf: two turns, a knot, its tails with a fringe
    for z, r, m in ((4.62, 0.27, 0.095), (4.74, 0.23, 0.085)):
        b.add(mk.soften(mk.torus("Scarf", r, m, (0, -0.02, z), rot=(8, 4, 0), mat=scarf, major_segments=20, minor_segments=8)))
    b.add(mk.soften(mk.sphere("Knot", 0.12, (0.05, -0.3, 4.55), scale=(1.1, 0.7, 1.0), mat=scarf, segments=10, rings=7)))
    for x, drop in ((-0.03, 0.95), (0.14, 0.72)):
        b.add(mk.box("Tail", (0.17, 0.05, drop), (x, -0.36, 4.5 - drop / 2), rot=(-3, 3 if x > 0 else -2, 0), mat=scarf, bevel=0.02))
        for k in range(4):
            b.add(mk.box("Fringe", (0.02, 0.02, 0.09), (x - 0.06 + 0.04 * k, -0.34, 4.46 - drop), mat=scarf))
    b.add(mannequin_head("Head", (0, -0.03, 5.45), 0.95, skin))
    return b.done()


@prop("BarStool", pivot="bottom", material="Metal", collide=True, texture=512, set="Shops")
def bar_stool():
    """A counter stool: a deep buttoned seat with piping and a chrome band on its swivel, a two part column, a foot ring on
    curved spokes, a trumpet base with a rubber edge."""
    b = Build()
    metal, dark = steel("BSt_Chrome", 180, 0.14, 0.92), pk.plastic("BSt_Rubber_Plastic", (24, 24, 26), rough=0.6)
    seat, pipe = mk.flat("BSt_Seat_Leather", srgb(124, 28, 32), 0.45), mk.flat("BSt_Pipe_Leather", srgb(78, 14, 18), 0.4)
    b.add(mk.lathe("Base", [(0.0, 0.03), (0.6, 0.03), (0.61, 0.06), (0.56, 0.1), (0.36, 0.15), (0.17, 0.26), (0.105, 0.46), (0.09, 0.7)], mat=metal, segments=32, caps=False), mk.torus("Edge", 0.59, 0.03, (0, 0, 0.032), mat=dark, major_segments=32, minor_segments=6))
    b.add(mk.cylinder("Column", 0.085, 1.5, (0, 0, 1.3), mat=metal, verts=16), mk.cylinder("Sleeve", 0.12, 0.14, (0, 0, 2.02), mat=dark, verts=16, bevel=0.02), mk.cylinder("Piston", 0.055, 0.7, (0, 0, 2.38), mat=metal, verts=12), mk.cylinder("RingHub", 0.12, 0.13, (0, 0, 1.02), mat=metal, verts=16, bevel=0.015))
    b.add(mk.torus("Ring", 0.47, 0.035, (0, 0, 0.98), mat=metal, major_segments=32, minor_segments=8))
    for k in range(3):
        a = math.tau * k / 3
        b.add(pk.sweep("Spoke", [(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((0.1, 1.04), (0.24, 1.07), (0.38, 1.04), (0.46, 0.98))], 0.024, metal, sides=6))
    b.add(mk.cylinder("Swivel", 0.32, 0.05, (0, 0, 2.72), mat=dark, verts=20), mk.lathe("Band", [(0.0, 2.74), (0.56, 2.74), (0.6, 2.77), (0.6, 2.86), (0.56, 2.88)], mat=metal, segments=32, caps=False))
    b.add(mk.lathe("Seat", [(0.56, 2.86), (0.605, 2.92), (0.61, 3.02), (0.57, 3.12), (0.44, 3.17), (0.22, 3.165), (0.07, 3.13), (0.0, 3.12)], mat=seat, segments=32, caps=False), mk.torus("PipeLow", 0.6, 0.032, (0, 0, 2.9), mat=pipe, major_segments=32, minor_segments=6), mk.torus("PipeHigh", 0.55, 0.03, (0, 0, 3.135), mat=pipe, major_segments=32, minor_segments=6), mk.sphere("Button", 0.05, (0, 0, 3.13), scale=(1, 1, 0.5), mat=pipe, segments=10, rings=6))
    for k in range(8):
        a = math.tau * k / 8
        b.add(pk.sweep("Tuft", [(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((0.06, 3.14), (0.22, 3.178), (0.42, 3.185), (0.54, 3.15))], 0.02, pipe, sides=4))
    return b.done()


@prop("RecycleBins", pivot="bottom", material="SmoothPlastic", collide=True, texture=1024, set="Shops")
def recycle_bins():
    """A konbini's three recycling bins: steel boxes with rounded coloured lids, each mouth shaped to its rubbish in a rubber
    ring, a pictogram and its word, a door with hinges and lock, bags showing under the lids, a can left on top."""
    b = Build()
    body, dark = steel("RB_Steel", 168, 0.32, 0.6), ink("RBDark_Plastic", (16, 16, 19), 0.6)
    white, rubber = ink("RBWhite_Paint", (242, 242, 236), 0.5), pk.plastic("RB_Rubber_Plastic", (28, 28, 30), rough=0.7)
    bag = mk.flat("RBBag_Plastic", srgb(196, 204, 210), 0.3)
    b.box("Plinth", (-1.8, -0.62, 0.0), (1.8, 0.66, 0.14), dark)
    for k, (rgb, word, en) in enumerate((((36, 88, 180), "カン", "CANS"), ((36, 134, 76), "ビン", "GLASS"), ((222, 116, 28), "ペット", "PET"))):
        x = -1.19 + k * 1.19
        lid = pk.plastic(f"RB_Lid{k}_Plastic", rgb, rough=0.25)
        f = -0.62
        b.add(pk.rounded("Bin", (1.14, 1.24, 2.46), (x, 0.0, 1.37), body, r=0.05), mk.box("Bag", (1.17, 1.27, 0.07), (x, 0, 2.6), mat=bag, bevel=0.03))
        b.add(mk.extrude_shape("Lid", [(0.66, 2.62), (0.66, 2.8), (0.58, 2.96), (0.3, 3.05), (-0.2, 3.03), (-0.56, 2.88), (-0.69, 2.74), (-0.69, 2.62)], 1.16, (x, 0, 0), rot=(90, 0, 90), mat=lid, bevel=0.03))
        # the door: a pressed panel, its band of colour, pictogram, hinges, lock
        b.add(mk.box("Door", (0.96, 0.03, 2.1), (x, f - 0.012, 1.34), mat=body, bevel=0.015), mk.box("Band", (0.96, 0.012, 0.92), (x, f - 0.033, 1.86), mat=lid))
        y = f - 0.042
        if k == 0:
            b.box("Icon", (x - 0.1, y - 0.004, 1.86), (x + 0.1, y, 2.2), white, bevel=0.0)
            b.box("IconTop", (x - 0.075, y - 0.004, 2.2), (x + 0.075, y, 2.225), white)
            b.box("IconBand", (x - 0.1, y - 0.008, 1.97), (x + 0.1, y - 0.004, 2.07), lid)
        else:
            w, neck = (0.09, 0.035) if k == 1 else (0.105, 0.05)
            b.shape("Icon", [(-w, 0.0), (w, 0.0), (w, 0.2), (neck, 0.3), (neck, 0.38), (-neck, 0.38), (-neck, 0.3), (-w, 0.2)], 0.006, (x, y - 0.003, 1.84), white)
            b.box("IconBand", (x - w, y - 0.01, 1.92), (x + w, y - 0.006, 1.99), lid)
        b.words("Word", word, 0.2, (x, y - 0.002, 1.68), white)
        b.words("WordEn", en, 0.12, (x, y - 0.002, 1.5), white)
        for z in (0.5, 2.24):
            b.add(mk.cylinder("Hinge", 0.03, 0.16, (x - 0.5, f - 0.03, z), mat=dark, verts=8))
        b.add(mk.cylinder("Lock", 0.05, 0.03, (x + 0.38, f - 0.035, 1.0), rot=(90, 0, 0), mat=dark, verts=12))
        for j in range(4):
            b.box("Vent", (x - 0.28, f - 0.032, 0.5 + j * 0.09), (x + 0.28, f - 0.026, 0.54 + j * 0.09), dark)
        # the mouth on the lid's slope
        slope = math.degrees(math.atan2(0.15, 0.36))
        at = (x, -0.38, 2.965)
        if k == 2:
            b.add(mk.extrude_shape("MouthRing", round_rect(0.66, 0.34, 0.15), 0.05, at, rot=(slope, 0, 0), mat=rubber, bevel=0.012), mk.extrude_shape("Mouth", round_rect(0.54, 0.22, 0.1), 0.06, at, rot=(slope, 0, 0), mat=dark))
        else:
            b.add(mk.cylinder("MouthRing", 0.21 + 0.03 * k, 0.05, at, rot=(slope, 0, 0), mat=rubber, verts=22, bevel=0.012), mk.cylinder("Mouth", 0.15 + 0.03 * k, 0.06, at, rot=(slope, 0, 0), mat=dark, verts=20))
    red = ink("RBCan_Plastic", (200, 30, 40), 0.25)
    b.add(mk.lathe("LeftCan", [(0.0, 0.0), (0.075, 0.0), (0.085, 0.02), (0.085, 0.2), (0.07, 0.225), (0.0, 0.215)], (-0.75, 0.62, 0.14), mat=red, segments=12))
    return b.done()


@prop("GuardRail", pivot="bottom", material="Metal", collide=True, texture=512, set="Shops")
def guard_rail():
    """A pedestrian rail 8 long: steel posts with domed caps on bolted flanges, a round top rail through its collars, a lower
    rail, round bars welded between them, reflectors on the posts, the ward's little plate."""
    b = Build()
    paint = pk.paint("GR_White_Paint", (218, 219, 214), rough=0.4, wear=16)
    bolt, orange = steel("GR_Steel", 120, 0.35), ink("GRReflector_Plastic", (236, 120, 30), 0.15)
    green, white = ink("GRPlate_Paint", (36, 92, 66), 0.5), ink("GRWhite_Paint", (240, 240, 234), 0.6)
    posts = (-3.94, -1.32, 1.32, 3.94)
    b.add(mk.tube("Top", (-4.04, 0, 2.78), (4.04, 0, 2.78), 0.095, mat=paint, verts=14), mk.tube("Low", (-3.94, 0, 0.5), (3.94, 0, 0.5), 0.065, mat=paint, verts=10), mk.tube("High", (-3.94, 0, 2.36), (3.94, 0, 2.36), 0.055, mat=paint, verts=10))
    for s in (-1, 1):
        b.add(mk.sphere("TopCap", 0.095, (s * 4.0, 0, 2.78), scale=(0.75, 1, 1), mat=paint, segments=14, rings=8))
    for x in posts:
        b.add(mk.cylinder("Post", 0.105, 2.84, (x, 0, 1.46), mat=paint, verts=14), mk.sphere("Cap", 0.115, (x, 0, 2.9), scale=(1, 1, 0.9), mat=paint, segments=14, rings=8), mk.cylinder("Flange", 0.17, 0.05, (x, 0, 0.025), mat=paint, verts=16), mk.cylinder("Weld", 0.13, 0.07, (x, 0, 0.08), mat=paint, verts=14, radius2=0.108))
        for a in (45, 135, 225, 315):
            b.add(mk.cylinder("Bolt", 0.022, 0.035, (x + 0.138 * math.cos(math.radians(a)), 0.138 * math.sin(math.radians(a)), 0.066), mat=bolt, verts=6))
        for y in (-1, 1):
            b.add(mk.cylinder("Reflector", 0.055, 0.02, (x, y * 0.108, 2.1), rot=(90, 0, 0), mat=orange, verts=12))
        for dx in (-0.15, 0.15):
            if abs(x + dx) < 3.99:
                b.add(mk.cylinder("Collar", 0.108, 0.05, (x + dx, 0, 2.78), rot=(0, 90, 0), mat=paint, verts=14))
    for x0, x1 in zip(posts, posts[1:]):
        n = 7
        for k in range(1, n):
            b.add(mk.cylinder("Bar", 0.036, 1.86, (x0 + (x1 - x0) * k / n, 0, 1.43), mat=paint, verts=8))
    for s in (-1, 1):
        b.add(mk.box("WardPlate", (0.62, 0.015, 0.2), (0, s * 0.045, 1.6), mat=green), pk.text("WardWord", "影ヶ丘区", 0.12, (0, s * 0.055, 1.6), white, rot=(90, 0, 0 if s < 0 else 180), depth=0.003))
    return b.done()


@prop("SongBook", pivot="bottom", material="SmoothPlastic", collide=False, texture=512, set="Shops")
def song_book():
    """The room's fat song catalogue lying open: a padded cover, pages swelling from the rings to their edge, columns of
    titles and numbers under a heading, coloured index tabs, a pencil in the gutter."""
    b = Build()
    cover, paper = mk.flat("SBk_Cover_Leather", srgb(140, 26, 66), 0.4), ink("SBk_Paper", (238, 234, 222), 0.8)
    print_, pink = ink("SBkInk_Paint", (40, 40, 52), 0.7), ink("SBkPink_Paint", (222, 60, 120), 0.6)
    metal = steel("SBk_Steel", 170, 0.2)
    tabs = [ink(f"SBkTab{k}_Paper", c, 0.6) for k, c in enumerate(((226, 60, 60), (240, 190, 50), (70, 160, 90), (60, 120, 210), (150, 80, 180)))]
    for s in (-1, 1):
        b.add(pk.rounded("Cover", (0.98, 1.4, 0.045), (s * 0.53, 0, 0.0225), cover, r=0.02))
        thick = 0.15 if s < 0 else 0.11

        def top(u, thick=thick):  # (0 at the rings, 1 at the outer edge)
            return 0.045 + thick * (0.35 + 0.65 * math.sin(min(1.0, u * 1.9) * math.pi / 2)) - 0.02 * max(0.0, u - 0.6)

        us = [0, 0.05, 0.14, 0.28, 0.45, 0.62, 0.8, 1.0]
        row = [[(s * (0.04 + 0.88 * u), y, top(u)) for u in us] for y in (-0.65, 0.65)]
        rings = [[(s * 0.04, y, 0.045)] + r + [(s * 0.93, y, 0.045)] for y, r in zip((-0.65, 0.65), row)]
        b.add(ring_mesh("Pages", rings, paper, close=True))

        def patch(u0, u1, y0, y1, mat, lift=0.004, s=s, top=top):
            m = 3
            grid = [[(s * (0.04 + 0.88 * (u0 + (u1 - u0) * i / m)), y, top(u0 + (u1 - u0) * i / m) + lift) for i in range(m + 1)] for y in (y0, y1)]
            b.add(mk.sheet("Print", grid, mat, apart=0.002))

        patch(0.16, 0.92, 0.49, 0.6, pink)
        for k in range(13):
            y = 0.42 - k * 0.075
            patch(0.16, 0.16 + (0.34, 0.26, 0.38, 0.3)[(k + s) % 4], y - 0.028, y, print_)
            patch(0.74, 0.92, y - 0.028, y, pink if k % 5 == 0 else print_)
        for k in range(5):
            y = 0.5 - k * 0.24
            b.add(mk.box("Tab", (0.07, 0.15, 0.03), (s * 0.945, y, 0.09 + 0.01 * (k % 2)), mat=tabs[(k + (s > 0) * 2) % 5], bevel=0.006))
    b.add(mk.cylinder("Spine", 0.05, 1.36, (0, 0, 0.05), rot=(90, 0, 0), mat=cover, verts=10))
    for y in (-0.42, 0.0, 0.42):
        b.add(pk.sweep("Ring", [(0.1 * math.cos(a), y, 0.08 + 0.1 * math.sin(a)) for a in (math.pi * k / 8 for k in range(9))], 0.014, metal, sides=6))
    b.add(mk.cylinder("Pencil", 0.02, 0.62, (0.62, -0.18, 0.175), rot=(90, 0, 62), mat=tabs[1], verts=6), mk.cylinder("Lead", 0.02, 0.07, (0.923, -0.02, 0.175), rot=(90, 0, 62 + 180), mat=paper, verts=6, radius2=0.004))
    return b.done()


@prop("TaxiRankSign", pivot="bottom", material="Metal", collide=False, texture=512, set="Shops", anchor=(0, 0))
def taxi_rank_sign():
    """The taxi rank's post: a lit box in a rounded steel frame with a taxi drawn over its words on both faces, a tapered pole
    with a service door, the rank's rules on a plate, on a bolted foot."""
    b = Build()
    metal, dark = steel("TR_Steel", 96, 0.36, 0.7), ink("TRInk_Plastic", (20, 20, 26), 0.5)
    white, blue = ink("TRWhite_Paint", (240, 240, 234), 0.5), ink("TRBlue_Paint", (30, 70, 150), 0.5)
    b.add(mk.cylinder("Foot", 0.7, 0.12, (0, 0, 0.06), mat=metal, verts=32, bevel=0.02), mk.lathe("Pole", [(0.24, 0.12), (0.22, 0.3), (0.16, 0.42), (0.15, 2.4), (0.13, 2.5), (0.12, 7.3)], mat=metal, segments=18, caps=False), mk.box("Hatch", (0.16, 0.03, 0.5), (0, -0.145, 1.5), mat=dark, bevel=0.01))
    for k in range(6):
        a = math.tau * k / 6
        b.add(mk.cylinder("Bolt", 0.05, 0.06, (0.52 * math.cos(a), 0.52 * math.sin(a), 0.14), mat=dark, verts=6))
    b.add(mk.extrude_shape("Box", round_rect(2.6, 1.9, 0.22), 0.6, (0, 0, 8.2), rot=(90, 0, 0), mat=metal, bevel=0.04), mk.cylinder("Collar", 0.2, 0.16, (0, 0, 7.22), mat=dark, verts=16))
    b.add(mk.box("Rules", (0.9, 0.03, 1.2), (0, -0.2, 5.0), mat=white, bevel=0.01), mk.box("RulesHead", (0.9, 0.012, 0.24), (0, -0.22, 5.48), mat=blue), mk.box("RulesClamp", (0.36, 0.2, 0.08), (0, -0.1, 5.3), mat=metal), mk.box("RulesClamp", (0.36, 0.2, 0.08), (0, -0.1, 4.7), mat=metal))
    for k in range(6):
        b.box("RulesLine", (-0.36, -0.222, 5.24 - k * 0.13), (-0.36 + (0.7, 0.6, 0.66, 0.42, 0.7, 0.5)[k], -0.216, 5.28 - k * 0.13), dark)
    car = [(-0.62, 0.0), (0.62, 0.0), (0.62, 0.17), (0.56, 0.24), (0.36, 0.28), (0.2, 0.48), (-0.24, 0.48), (-0.4, 0.27), (-0.58, 0.23), (-0.62, 0.15)]
    for side in (-1, 1):
        y, turn = side * 0.31, (90, 0, 0 if side < 0 else 180)
        b.lit(mk.extrude_shape("Face", round_rect(2.36, 1.66, 0.14), 0.03, (0, y, 8.2), rot=turn, mat=pk.glow("TR_Face", (252, 214, 70), 3)))
        yy = side * 0.33
        b.add(mk.extrude_shape("Car", car, 0.012, (0, yy, 8.36), rot=turn, mat=dark), pk.text("Taxi", "タクシーのりば", 0.25, (0, yy, 7.98), dark, rot=turn, depth=0.004), pk.text("TaxiEn", "TAXI STAND", 0.2, (0, yy, 7.66), dark, rot=turn, depth=0.004))
        for dx in (-0.36, 0.36):
            b.add(mk.cylinder("CarWheel", 0.12, 0.016, (dx, yy, 8.36), rot=(90, 0, 0), mat=dark, verts=14), mk.cylinder("CarHub", 0.05, 0.022, (dx, yy, 8.36), rot=(90, 0, 0), mat=white, verts=10))
        b.box("CarLamp", (-0.12, yy - 0.006, 8.85), (0.12, yy + 0.006, 8.95), dark)
        for dx in (-0.2, 0.06):
            b.box("CarWindow", (dx, yy - 0.012, 8.66), (dx + 0.18, yy + 0.012, 8.79), white)
    return b.done()


@prop("BusShelter", pivot="bottom", material="Metal", collide=False, solids=True, texture=1024, set="Shops",
      lights=[dict(at=(0, 0.2, 7.6), kind="point", color=(236, 240, 255), range=14, brightness=0.8)])
def bus_shelter():
    """A bus shelter 12 long, open to the kerb (-Y): round steel posts on bolted feet carrying curved ribs and a roof with its
    gutter and strip light, frosted panes in clamps, a lit poster at one end, the route map with its coloured lines, a
    slatted bench on cast legs, a rubbish bin, the stop's name along the fascia."""
    b = Build()
    metal, dark = steel("BSh_Steel", 92, 0.36, 0.7), ink("BShDark_Plastic", (22, 23, 27), 0.5)
    frosted = mk.noisy("BSh_Frosted_Plastic", srgb(160, 170, 178), srgb(172, 182, 190), scale=4, roughness=0.25)
    wood = mk.wood("BSh_Wood", srgb(156, 110, 68), srgb(112, 76, 44))
    white, red, blue, green = ink("BShWhite_Paint", (240, 240, 234), 0.5), ink("BShRed_Paint", (206, 40, 44), 0.5), ink("BShBlue_Paint", (36, 90, 180), 0.5), ink("BShGreen_Paint", (30, 134, 84), 0.5)
    # the roof: a low curve, drawn as one skin, its ribs under it
    curve = [(-2.2, 8.36), (-1.7, 8.52), (-0.9, 8.66), (0.0, 8.72), (1.0, 8.68), (1.8, 8.56), (2.2, 8.44)]
    b.add(mk.extrude_shape("Roof", curve + [(y, z - 0.1) for y, z in curve[::-1]], 12.4, (0, 0, 0), rot=(90, 0, 90), mat=metal, bevel=0.0))
    for x in (-6.0, -2.0, 2.0, 6.0):
        b.add(mk.cylinder("Post", 0.125, 8.1, (x, 1.95, 4.3), mat=metal, verts=16), mk.cylinder("PostFoot", 0.24, 0.08, (x, 1.95, 0.04), mat=metal, verts=18), mk.cylinder("PostCollar", 0.16, 0.3, (x, 1.95, 0.22), mat=dark, verts=16))
        b.add(pk.sweep("Rib", [(x, 1.95, 8.3)] + [(x, y, z - 0.16) for y, z in curve[::-1][1:]], 0.07, metal, sides=8))
        for a in range(4):
            t = math.radians(45 + 90 * a)
            b.add(mk.cylinder("Bolt", 0.03, 0.05, (x + 0.19 * math.cos(t), 1.95 + 0.19 * math.sin(t), 0.1), mat=dark, verts=6))
    for x in (-6.0, 6.0):
        b.add(mk.cylinder("EndPost", 0.125, 8.3, (x, -1.2, 4.2), mat=metal, verts=16), mk.cylinder("PostFoot", 0.24, 0.08, (x, -1.2, 0.04), mat=metal, verts=18), mk.cylinder("PostCollar", 0.16, 0.3, (x, -1.2, 0.22), mat=dark, verts=16))
    b.box("Fascia", (-6.2, -2.3, 8.0), (6.2, -2.2, 8.5), green, bevel=0.03)
    b.box("FasciaLine", (-6.2, -2.31, 8.02), (6.2, -2.3, 8.07), white)
    b.words("Stop", "影ヶ丘駅前", 0.4, (-3.7, -2.312, 8.27), white)
    b.words("StopEn", "KAGEGAOKA STATION", 0.36, (0.5, -2.312, 8.27), white)
    b.add(mk.cylinder("RouteDisc", 0.2, 0.012, (4.6, -2.306, 8.27), rot=(90, 0, 0), mat=white, verts=20))
    b.words("Route", "88", 0.22, (4.6, -2.316, 8.265), green)
    # back panes between the posts, on clamps, with a band of dots at eye height
    for x0, x1 in ((-6.0, -2.0), (-2.0, 2.0), (2.0, 6.0)):
        b.box("Pane", (x0 + 0.2, 1.87, 1.0), (x1 - 0.2, 1.93, 7.4), frosted)
        for z in (1.02, 7.38):
            b.box("PaneRail", (x0 + 0.12, 1.84, z - 0.05), (x1 - 0.12, 1.96, z + 0.05), metal)
        for x in (x0 + 0.18, x1 - 0.18):
            for z in (2.2, 6.2):
                b.add(mk.box("Clamp", (0.2, 0.14, 0.18), (x, 1.9, z), mat=dark, bevel=0.02))
        for k in range(12):
            b.add(mk.cylinder("Dot", 0.07, 0.012, (x0 + 0.42 + k * 0.287, 1.864, 6.9), rot=(90, 0, 0), mat=white, verts=10))
    for x in (-6.0, 6.0):
        b.box("EndPane", (x - 0.03, -1.0, 1.0), (x + 0.03, 1.74, 7.4), frosted)
        for z in (1.02, 7.38):
            b.box("PaneRail", (x - 0.06, -1.1, z - 0.05), (x + 0.06, 1.84, z + 0.05), metal)
    # the poster at the left end
    b.add(mk.extrude_shape("PosterBox", round_rect(2.8, 5.0, 0.1), 0.2, (-5.86, 0.35, 4.3), rot=(90, 0, 90), mat=dark, bevel=0.02))
    b.lit(mk.box("Advert", (0.03, 2.5, 4.7), (-5.75, 0.35, 4.3), mat=pk.glow("BS_Ad", (255, 200, 150), 2)))
    bx = -5.725
    b.box("AdBand", (bx, -0.9, 2.0), (bx + 0.012, 1.6, 3.1), red)
    b.add(pk.text("AdWord", "KAGE COLA", 0.4, (bx + 0.016, 0.35, 2.68), white, rot=(90, 0, 90), depth=0.003), pk.text("AdSmall", "COLD ALL NIGHT", 0.2, (bx + 0.016, 0.35, 2.28), white, rot=(90, 0, 90), depth=0.003))
    b.add(mk.extrude_shape("AdBottle", [(-0.42, 0.0), (0.42, 0.0), (0.46, 0.12), (0.46, 0.7), (0.36, 0.95), (0.44, 1.25), (0.42, 1.6), (0.17, 2.2), (0.16, 2.6), (-0.16, 2.6), (-0.17, 2.2), (-0.42, 1.6), (-0.44, 1.25), (-0.36, 0.95), (-0.46, 0.7), (-0.46, 0.12)], 0.012, (bx, 0.35, 3.3), rot=(90, 0, 90), mat=ink("BShCola_Paint", (70, 24, 20), 0.3)))
    b.box("AdLabel", (bx, -0.06, 4.05), (bx + 0.014, 0.76, 4.5), red)
    b.box("AdCap", (bx, 0.17, 5.9), (bx + 0.014, 0.53, 6.05), white)
    # the route map in its frame, a timetable next to it
    b.add(mk.box("MapPanel", (3.0, 0.08, 2.4), (-3.9, 1.8, 5.0), mat=white), pk.frame("MapFrame", 3.1, 2.5, 0.08, 0.1, (-3.9, 1.78, 5.0), metal))
    b.words("MapTitle", "路線図 ROUTE MAP", 0.2, (-3.9, 1.755, 5.98), dark)
    y = 1.75
    for mat, pts in ((red, ((-5.2, 5.5), (-4.4, 5.5), (-3.9, 5.0), (-2.6, 5.0))), (blue, ((-5.1, 4.2), (-4.4, 4.2), (-3.9, 4.7), (-3.9, 5.6), (-3.0, 5.6))), (green, ((-5.2, 4.8), (-3.5, 4.8), (-3.1, 4.4), (-2.6, 4.4)))):
        b.add(pk.sweep("Line", [(x, y, z) for x, z in pts], 0.035, mat, sides=4))
        for x, z in pts:
            b.add(mk.cylinder("Station", 0.075, 0.02, (x, y - 0.03, z), rot=(90, 0, 0), mat=white, verts=10), mk.torus("StationRim", 0.075, 0.018, (x, y - 0.035, z), rot=(90, 0, 0), mat=dark, major_segments=12, minor_segments=4))
    # the bench
    for k in range(4):
        b.box("Slat", (-1.5, 0.72 + k * 0.27, 1.62), (4.5, 0.94 + k * 0.27, 1.74), wood, bevel=0.025)
    for k in range(2):
        b.add(mk.box("BackSlat", (6.0, 0.08, 0.3), (1.5, 1.74 + 0.03 * k, 2.15 + k * 0.42), rot=(-8, 0, 0), mat=wood, bevel=0.025))
    for x in (-1.1, 1.5, 4.1):
        b.add(pk.sweep("Leg", [(x, 0.72, 0.05), (x, 0.8, 1.0), (x, 0.8, 1.56), (x, 1.62, 1.56), (x, 1.76, 2.0), (x, 1.84, 2.8)], 0.06, metal, sides=8), mk.tube("LegBack", (x, 1.62, 1.56), (x, 1.7, 0.05), 0.06, mat=metal, verts=8))
        if x != 1.5:
            b.add(pk.sweep("ArmRest", [(x, 0.84, 1.7), (x, 0.8, 2.3), (x, 1.2, 2.36), (x, 1.72, 2.3)], 0.05, metal, sides=8))
    # a bin at the right end
    b.add(mk.lathe("Bin", [(0.0, 0.1), (0.36, 0.1), (0.4, 0.2), (0.4, 1.9), (0.43, 1.94), (0.43, 2.06), (0.34, 2.1), (0.32, 1.9)], (5.3, 1.1, 0), mat=green, segments=22, caps=False), mk.cylinder("BinDark", 0.34, 0.02, (5.3, 1.1, 1.88), mat=dark, verts=20))
    for k in range(3):
        b.add(mk.torus("BinBand", 0.405, 0.015, (5.3, 1.1, 0.5 + k * 0.55), mat=metal, major_segments=22, minor_segments=4))
    b.box("StripBox", (-5.1, -0.55, 8.4), (5.1, -0.05, 8.54), metal)
    b.lit(mk.box("Strip", (10.0, 0.4, 0.06), (0, -0.3, 8.36), mat=pk.glow("BS_Strip", (236, 240, 255), 3)))
    return b.done()
