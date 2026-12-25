"""The Tokyo crowd's wardrobe and faces, painted (Shared/CrowdLooks wears them; same painter as the players' suit).

Why painted (2026-12-25, the owner: "they look hideous and sometimes their bodies clip with their clothes"): a third of the crowd
wore clothes built from boxes, laid on the arms so skin came through at the shoulders. Paint cannot come through anything. A long
coat's or a skirt's lower half is painted on the legs, so it walks with them.

Run (Blender's python, it has numpy):  python.exe art/scripts/crowd_clothing.py [name...]   -> art/export/crowd/*.png
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import suit_clothing as sc  # noqa: E402
from suit_clothing import H, LIMBS, S, TORSO, W, Face, body_shade, flat, put  # noqa: E402

OUT = os.path.normpath(os.path.join(sc.HERE, "..", "export", "crowd"))
sc.OUT = OUT


def col(*c):
    return np.array(c, float)


WHITE, INK, SKIN_SHADE = col(228, 227, 222), col(34, 33, 38), col(70, 40, 34)


# ---- cloth ----------------------------------------------------------------------------------------------------------
def knit(f, amount=0.09, wide=3.2):
    """Rows of stitches."""
    row = np.sin(f.y * 2 * np.pi / wide)
    stitch = np.sin((f.x + np.abs((f.y % wide) - wide / 2) * 0.8) * 2 * np.pi / wide)
    f.rgb *= (1 + amount * (0.5 * row + 0.6 * stitch))[..., None]


def denim(f, amount=0.07):
    n = sc.rng.normal(0, 1, f.x.shape)
    twill = np.sin((f.x + f.y) * 3.0)
    f.rgb *= (1 + amount * (0.5 * n + 0.5 * twill))[..., None]


def quilt(f, step=17.0, start=6.0):
    """A down jacket: fat rolls with a stitched line between them."""
    u = ((f.y - start) % step) / step
    f.rgb *= (0.7 + 0.52 * np.sin(np.clip(u, 0, 1) * np.pi) ** 0.7)[..., None]
    f.shade(np.clip(1 - np.abs(u - 0.3) / 0.12, 0, 1), 1.16)
    f.shade(np.clip(1 - np.minimum(u, 1 - u) * step / 1.0, 0, 1), 0.55)
    f.shade(np.clip(np.sin(f.x * 0.9 + np.floor((f.y - start) / step) * 2.1) * 0.5, 0, 1) * (1 - np.sin(u * np.pi)), 0.72)


def cloth(f, kind):
    if kind == "knit":
        knit(f)
    elif kind == "denim":
        denim(f)
    elif kind == "quilt":
        quilt(f)
    elif kind == "smooth":
        f.weave(0.02)
    else:
        f.weave(0.045)


def folds(f, rows, k=0.8):
    for cx, y, w, turn in rows:
        f.shade(f.blob(cx, y, w, 2.6, turn), k)
        f.shade(f.blob(cx, y - 4, w, 2.6, turn), 2 - k - 0.06)


def button(f, x, y, r=2.6, c=(38, 34, 34)):
    f.shade(f.blob(x + 0.6, y + 1.2, r + 1, r + 1), 0.62)
    f.paint(np.clip(r + 0.4 - np.hypot(f.x - x, f.y - y), 0, 1), c)
    f.shade(f.blob(x - 0.8, y - 0.9, 1.1, 0.9), 1.9)


def ribs(f, y0, y1, c):
    m = np.clip((f.y - y0) / 0.6, 0, 1) * np.clip((y1 - f.y) / 0.6, 0, 1)
    f.paint(m, c)
    f.shade(m * (np.sin(f.x * 2.2) > 0), 0.8)
    f.shade(np.clip(1 - np.abs(f.y - y0) / 1.4, 0, 1), 0.6)


# ---- what is inside an open front -----------------------------------------------------------------------------------
def tie(f, c, stripe=None):
    m = f.mask([(59, 0), (69, 0), (67.5, 9), (70.5, 56), (64, 78), (57.5, 56), (60.5, 9)])
    f.shade(f.mask([(60, 2), (71, 2), (73, 56), (66, 80), (59, 56)], 3), 0.72)
    f.paint(m, c)
    if stripe is not None:
        f.paint(m * (np.sin((f.x + f.y) * 0.62) > 0.55), stripe)
    f.shade(m * np.clip((f.x - 64) / 7, 0, 1), 0.7)
    f.shade(f.line([(59.5, 9), (68.5, 9)], 1.3) * m, 0.45)
    f.shade(f.line([(62, 14), (60.5, 52)], 1.2) * m, 1.3)


def shirt_collar(f, c=WHITE, gap=2):
    for sx in (-1, 1):
        point = [(64 + sx * gap, -2), (64 + sx * 22, -2), (64 + sx * 15, 17), (64 + sx * (gap + 1), 5)]
        f.shade(f.mask([(x, y + 2.2) for x, y in point], 2.6), 0.68)
        f.paint(f.mask(point), c * 1.05)


def scarf(f, c):
    wrap = f.mask([(30, -2), (98, -2), (92, 15), (64, 21), (36, 15)], 1.5)
    f.shade(f.mask([(30, 1), (98, 1), (92, 19), (64, 26), (36, 19)], 4), 0.6)
    f.paint(wrap, c)
    f.shade(wrap * (0.5 + 0.5 * np.sin((f.y + np.abs(f.x - 64) * 0.24) * 0.9)), 0.76)
    end = f.mask([(70, 14), (84, 11), (88, 58), (74, 60)], 1.0)
    f.shade(f.mask([(72, 16), (87, 14), (91, 61), (77, 63)], 4), 0.62)
    f.paint(end, c * 0.96)
    f.shade(end * (np.sin(f.x * 1.3) > 0.4), 0.84)
    f.shade(end * (f.y > 53) * (np.sin(f.x * 2.6) > 0), 0.55)


# ---- torsos ---------------------------------------------------------------------------------------------------------
def base_front(c, kind):
    f = Face(128, 128, c)
    cloth(f, kind)
    body_shade(f, 0.74, 0.86)
    if kind != "quilt":
        folds(f, ((30, 74, 24, -18), (98, 80, 24, 18), (40, 108, 30, 8), (92, 112, 28, -9)), 0.86)
        for sx in (-1, 1):
            f.shade(f.blob(64 + sx * 34, 20, 20, 14), 1.1)
    return f


def front(g):
    c, kind, style = g["c"], g.get("cloth", "wool"), g["style"]
    if style == "suit":
        sc.WOOL = c
        sc.SHIRT = g.get("shirt", WHITE)
        f = sc.torso_front()
        if "tie" in g:
            keep = f.mask([(43, -2), (85, -2), (64, 74)], 0.8)
            t = Face(128, 128, c)
            t.rgb = f.rgb.copy()
            tie(t, g["tie"], g.get("stripe"))
            shirt_collar(t, sc.SHIRT)
            f.rgb = f.rgb * (1 - keep[..., None]) + t.rgb * keep[..., None]
        if g.get("badge") is not None:  # a school's crest on the breast pocket
            f.paint(f.mask([(88, 40), (100, 38), (100, 49), (94, 54), (88, 50)]), g["badge"])
            f.shade(f.line([(94, 40), (94, 52)], 1.2), 1.5)
        if g.get("bow") is not None:
            b = g["bow"]
            for sx in (-1, 1):
                wing = [(64, 12), (64 + sx * 15, 6), (64 + sx * 16, 20), (64, 15)]
                f.shade(f.mask([(x, y + 2.5) for x, y in wing], 3), 0.6)
                f.paint(f.mask(wing), b)
                f.shade(f.line([(64, 13.5), (64 + sx * 13, 13)], 1.3), 0.6)
                f.paint(f.mask([(64, 14), (64 + sx * 8, 34), (64 + sx * 3, 35)]), b * 0.86)
            f.paint(f.mask([(61, 9.5), (67, 9.5), (67, 17), (61, 17)]), b * 1.14)
        return f
    f = base_front(c, kind)
    if style == "coat":  # a long coat, two rows of buttons, belted if asked
        inner = f.mask([(44, -2), (84, -2), (66, 46)])
        f.paint(inner, g.get("inner", INK))
        f.shade(inner * np.clip(f.y / 46, 0, 1), 0.7)
        if "tie" in g:
            keep = inner
            t = Face(128, 128, c)
            t.rgb = f.rgb.copy()
            tie(t, g["tie"])
            shirt_collar(t)
            f.rgb = f.rgb * (1 - keep[..., None]) + t.rgb * keep[..., None]
        for sx in (-1, 1):
            X = lambda x: 64 + sx * x
            lapel = [(X(20), -2), (X(48), -2), (X(54), 16), (X(40), 24), (X(48), 31), (X(4), 54), (X(-2), 46), (X(12), 26)]
            f.shade(f.mask([(x + sx * 2.4, y + 3) for x, y in lapel], 4.5), 0.58)
            f.paint(f.mask(lapel), c * 1.13)
            f.shade(f.line([(X(54), 16), (X(40), 24)], 1.4), 0.5)
            f.shade(f.line([(X(48), 31), (X(4), 54)], 1.2), 1.25)
        f.shade(f.line([(78, 46), (80, 128)], 1.6), 0.5)
        f.shade(f.line([(80, 46), (82, 128)], 1.2), 1.16)
        for y in (56, 74, 110):
            for x in (50, 72):
                button(f, x, y, 2.8, np.array(c) * 0.42)
        if g.get("belt"):
            band = f.mask([(-2, 86), (130, 86), (130, 98), (-2, 98)])
            f.shade(f.mask([(-2, 88), (130, 88), (130, 102), (-2, 102)], 3), 0.62)
            f.paint(band, c * 0.92)
            f.shade(f.line([(0, 88), (128, 88)], 1.0), 1.2)
            f.paint(f.mask([(55, 84), (71, 84), (71, 100), (55, 100)]) * (1 - f.mask([(58, 87), (68, 87), (68, 97), (58, 97)])), c * 0.4)
        if g.get("scarf") is not None:
            scarf(f, g["scarf"])
    elif style == "overcoat":  # single-breasted, worn over something, open to the waist
        sc.WOOL, sc.SHIRT = c, g.get("inner", INK)
        f = sc.torso_front()
        if g.get("turtle") is not None:
            t = g["turtle"]
            v = f.mask([(43, -2), (85, -2), (64, 74)], 0.8)
            f.paint(v, t)
            f.shade(v * (np.sin(f.x * 1.5) > 0.2), 0.9)
            f.shade(v * np.clip(np.abs(f.x - 64) / np.maximum(1, 23 * (1 - f.y / 76)), 0, 1) ** 3, 0.55)
            f.paint(f.mask([(47, -2), (81, -2), (79, 9), (49, 9)]), t * 1.12)
            f.shade(f.line([(49, 10), (79, 10)], 1.8), 0.55)
        if g.get("scarf") is not None:
            scarf(f, g["scarf"])
    elif style == "zip":  # a puffer, a bomber or a track top
        f.shade(f.line([(64, 0), (64, 128)], 4.4), 0.62)
        f.paint(f.line([(64, 0), (64, 128)], 1.7), (150, 150, 152))
        f.shade(f.line([(64, 0), (64, 128)], 1.7) * (np.sin(f.y * 3.4) > 0), 0.5)
        if kind == "quilt":
            f.paint(f.mask([(36, -2), (92, -2), (88, 13), (40, 13)]), c * 1.12)
            f.shade(f.line([(38, 14), (90, 14)], 2.4), 0.5)
            f.shade(f.line([(64, -1), (64, 13)], 2), 0.6)
        else:
            f.paint(f.mask([(50, -2), (78, -2), (64, 24)]), g.get("inner", WHITE))
            f.shade(f.mask([(50, -2), (78, -2), (64, 24)]) * np.clip(1 - f.y / 10, 0, 1), 0.7)
            for sx in (-1, 1):
                band = [(64 + sx * 12, -2), (64 + sx * 23, -2), (64 + sx * 4, 28), (64, 25)]
                f.paint(f.mask(band), g.get("trim", c * 0.7))
                f.shade(f.mask(band) * (np.sin((f.x - f.y) * 1.6) > 0), 0.82)
        for sx in (-1, 1):
            f.shade(f.line([(64 + sx * 28, 84), (64 + sx * 42, 106)], 2.4), 0.45)
            f.shade(f.line([(64 + sx * 29.6, 83), (64 + sx * 43.6, 105)], 1.1), 1.3)
        ribs(f, 116, 129, g.get("trim", c * 0.72))
    elif style == "hoodie":
        for sx in (-1, 1):  # the hood's two sides meeting under the chin
            side = [(64 + sx * 34, -2), (64 + sx * 10, -2), (64 - sx * 2, 23), (64 + sx * 14, 26), (64 + sx * 32, 12)]
            f.shade(f.mask([(x, y + 3) for x, y in side], 5), 0.62)
            f.paint(f.mask(side), c * 1.1)
            f.shade(f.line([(64 + sx * 10, -1), (64 - sx * 2, 23)], 1.6), 0.6)
        f.paint(f.mask([(54, -2), (74, -2), (64, 18)]), g.get("inner", WHITE))
        for sx in (-1, 1):
            f.shade(f.line([(64 + sx * 9, 24), (64 + sx * 10, 51)], 3.2), 0.7)
            f.paint(f.line([(64 + sx * 8, 23), (64 + sx * 9, 50)], 1.9), WHITE * 0.94)
        pouch = [(38, 78), (90, 78), (101, 100), (101, 114), (27, 114), (27, 100)]
        f.shade(f.mask([(x, y + 1.6) for x, y in pouch], 3), 0.76)
        f.paint(f.mask(pouch), c * 0.98)
        for sx in (-1, 1):
            f.shade(f.line([(64 + sx * 26, 79), (64 + sx * 37, 100)], 2.2), 0.5)
        f.shade(f.line([(38, 78.6), (90, 78.6)], 1.2), 0.62)
        ribs(f, 118, 129, c * 0.86)
    elif style == "knit":
        if g.get("cable"):
            for cx in (38, 64, 90):
                for ph in (0, np.pi):
                    x = cx + 4.6 * np.sin(f.y * 0.3 + ph)
                    m = np.clip(1.9 - np.abs(f.x - x) * 0.6, 0, 1)
                    f.shade(m, 1.14)
                    f.shade(np.clip(1 - np.abs(f.x - x - 3.2), 0, 1), 0.74)
        if g.get("turtle"):
            f.paint(f.mask([(43, -2), (85, -2), (82, 12), (46, 12)]), c * 1.1)
            f.shade(f.mask([(43, -2), (85, -2), (82, 12), (46, 12)]) * (np.sin(f.x * 1.9) > 0), 0.85)
            f.shade(f.line([(46, 13), (82, 13)], 2.6), 0.55)
        else:
            shirt_collar(f, g.get("inner", WHITE), 1)
            f.paint(f.mask([(48, -2), (80, -2), (64, 9)]), g.get("inner", WHITE) * 0.9)
        if g.get("stripes") is not None:
            for y in (34, 46, 58):
                f.paint(np.clip(2.6 - np.abs(f.y - y), 0, 1), g["stripes"])
        ribs(f, 117, 129, c * 0.88)
    elif style == "cardigan":
        v = f.mask([(44, -2), (84, -2), (64, 62)])
        f.paint(v, g.get("inner", WHITE))
        f.shade(v * np.clip(np.abs(f.x - 64) / np.maximum(1, 22 * (1 - f.y / 62)), 0, 1) ** 4, 0.6)
        if "tie" in g:
            t = Face(128, 128, c)
            t.rgb = f.rgb.copy()
            tie(t, g["tie"], g.get("stripe"))
            f.rgb = f.rgb * (1 - v[..., None]) + t.rgb * v[..., None]
        shirt_collar(f, g.get("inner", WHITE), 1)
        for sx in (-1, 1):
            band = [(64 + sx * 20, -2), (64 + sx * 27, -2), (64 + sx * 5, 66), (64 - sx * 1, 62)]
            f.shade(f.mask([(x + sx * 2, y + 1) for x, y in band], 3), 0.7)
            f.paint(f.mask(band), c * 1.12)
        f.shade(f.line([(66, 62), (66, 118)], 1.4), 0.55)
        for y in (68, 84, 100, 113):
            button(f, 62, y, 2.2, g.get("buttons", c * 0.45))
        ribs(f, 119, 129, c * 0.88)
    elif style == "shirt":
        f.shade(f.line([(61, 12), (61, 128)], 1.0), 0.8)
        f.shade(f.line([(67, 12), (67, 128)], 1.0), 0.8)
        for y in (30, 48, 66, 84, 102):
            button(f, 64, y, 1.5, (188, 186, 182))
        if "tie" in g:
            t = Face(128, 128, c)
            t.rgb = f.rgb.copy()
            m = f.mask([(59, 0), (69, 0), (67.5, 9), (71.5, 82), (64, 98), (56.5, 82), (60.5, 9)])
            f.shade(f.mask([(61, 3), (72, 3), (75, 84), (67, 102), (59, 84)], 3), 0.75)
            f.paint(m, g["tie"])
            f.shade(m * np.clip((f.x - 64) / 8, 0, 1), 0.7)
            f.shade(f.line([(59.5, 9), (68.5, 9)], 1.4) * m, 0.45)
        shirt_collar(f, c, 1)
        f.shade(f.mask([(80, 36), (102, 36), (102, 58), (91, 62), (80, 58)]), 0.95)
        f.shade(f.line([(80, 36), (102, 36)], 1.4), 0.7)
        for a, b in (((80, 36), (80, 58)), ((102, 36), (102, 58)), ((80, 58), (91, 62)), ((91, 62), (102, 58))):
            f.shade(f.line([a, b], 1.0), 0.82)
        if g.get("lanyard") is not None:
            for sx in (-1, 1):
                f.paint(f.line([(64 + sx * 17, 0), (64 + sx * 2, 66)], 2.4), g["lanyard"])
            f.shade(f.mask([(54, 68), (76, 68), (76, 98), (54, 98)], 3), 0.72)
            f.paint(f.mask([(53, 66), (75, 66), (75, 95), (53, 95)]), (240, 240, 240))
            f.paint(f.mask([(57, 71), (65, 71), (65, 82), (57, 82)]), (120, 140, 160))
            for y in (86, 90):
                f.paint(f.line([(57, y), (71, y)], 1.2), (90, 92, 98))
    elif style == "sailor":
        navy = g["trim"]
        for sx in (-1, 1):
            flap = [(64 + sx * 46, -2), (64 + sx * 16, -2), (64, 50), (64 + sx * 7, 56), (64 + sx * 42, 24)]
            f.shade(f.mask([(x, y + 3) for x, y in flap], 4), 0.66)
            f.paint(f.mask(flap), navy)
            for d in (5.0, 8.4):
                f.paint(f.line([(64 + sx * (46 - d), -1), (64 + sx * (42 - d), 22), (64 + sx * (4 + d * 0.3), 50 - d * 0.9)], 1.1), WHITE)
        f.paint(f.mask([(49, -2), (79, -2), (64, 40)]), c * 0.95)
        red = g["bow"]
        for sx in (-1, 1):
            tail = [(64, 50), (64 + sx * 17, 86), (64 + sx * 7, 90), (64 - sx * 1, 56)]
            f.shade(f.mask([(x + 1, y + 3) for x, y in tail], 4), 0.66)
            f.paint(f.mask(tail), red)
            f.shade(f.line([(64, 54), (64 + sx * 11, 84)], 1.4), 0.7)
        f.paint(f.mask([(58, 46), (70, 46), (69, 57), (59, 57)]), red * 1.12)
    elif style == "gakuran":
        f.paint(f.mask([(42, -2), (86, -2), (84, 9), (44, 9)]), c * 1.25)
        f.shade(f.line([(44, 10), (84, 10)], 2), 0.5)
        f.shade(f.line([(64, 0), (64, 128)], 1.5), 0.45)
        f.shade(f.line([(66, 10), (66, 128)], 1.2), 1.3)
        for y in (18, 40, 62, 84, 106):
            button(f, 61, y, 3.0, (196, 160, 78))
        f.shade(f.line([(82, 38), (102, 36)], 1.6), 0.5)
    elif style == "denim":
        v = f.mask([(42, -2), (86, -2), (76, 128), (54, 128)])
        f.paint(v, g.get("inner", WHITE))
        f.shade(v * np.clip((np.abs(f.x - 64) - 10) / 10, 0, 1), 0.64)
        folds(f, ((64, 70, 14, 8), (64, 104, 14, -8)), 0.9)
        for sx in (-1, 1):
            X = lambda x: 64 + sx * x
            coll = [(X(20), -2), (X(44), -2), (X(48), 17), (X(24), 23)]
            f.shade(f.mask([(x, y + 3) for x, y in coll], 4), 0.6)
            f.paint(f.mask(coll), c * 1.14)
            f.shade(f.line([(X(16), 24), (X(11), 128)], 1.6), 0.55)
            pocket = [(X(26), 38), (X(50), 38), (X(50), 60), (X(38), 65), (X(26), 60)]
            f.shade(f.mask([(X(26), 38), (X(50), 38), (X(50), 46), (X(38), 51), (X(26), 46)]), 1.12)
            for a, b in zip(pocket, pocket[1:] + pocket[:1]):
                f.paint(f.line([a, b], 0.8), (188, 146, 92))
            f.paint(f.line([(X(19), 26), (X(14), 116)], 0.8), (188, 146, 92))
            f.paint(f.line([(X(26), 66), (X(20), 116)], 0.7), (188, 146, 92))
            button(f, X(38), 46, 1.8, (170, 150, 120))
            f.shade(f.mask([(X(12), 116), (X(66), 116), (X(66), 130), (X(12), 130)]), 0.86)
            f.paint(f.line([(X(12), 116), (X(66), 116)], 0.8), (188, 146, 92))
    f.shade(np.clip((f.y - 124) / 4, 0, 1), 0.7)
    return f


def back(g):
    c, kind, style = g["c"], g.get("cloth", "wool"), g["style"]
    if style in ("suit", "overcoat"):
        sc.WOOL, sc.SHIRT = c, g.get("shirt", WHITE) if style == "suit" else np.array(g.get("turtle", INK), float)
        f = sc.torso_back()
    else:
        f = Face(128, 128, c)
        cloth(f, kind)
        body_shade(f, 0.74, 0.86)
        if kind != "quilt":
            folds(f, ((44, 40, 30, 12), (88, 46, 30, -12), (64, 92, 40, 3)), 0.88)
        if style == "hoodie":
            hood = [(28, -2), (100, -2), (96, 30), (64, 48), (32, 30)]
            f.shade(f.mask([(x, y + 4) for x, y in hood], 6), 0.6)
            f.paint(f.mask(hood), c * 1.08)
            f.shade(f.line([(64, 0), (64, 47)], 1.5), 0.62)
            f.shade(f.blob(64, 6, 24, 9), 0.6)
        elif style == "sailor":
            flap = [(18, -2), (110, -2), (110, 46), (18, 46)]
            f.shade(f.mask([(18, 0), (110, 0), (110, 50), (18, 50)], 4), 0.66)
            f.paint(f.mask(flap), g["trim"])
            for d in (4.5, 8.0):
                f.paint(f.line([(18 + d, -1), (18 + d, 46 - d), (110 - d, 46 - d), (110 - d, -1)], 1.1), WHITE)
        elif style == "denim":
            f.paint(f.line([(0, 34), (128, 34)], 0.9), (188, 146, 92))
            f.shade(f.line([(0, 35.6), (128, 35.6)], 1.2), 0.7)
            for sx in (-1, 1):
                f.paint(f.line([(64 + sx * 24, 35), (64 + sx * 18, 116)], 0.8), (188, 146, 92))
            f.shade(f.mask([(-2, 116), (130, 116), (130, 130), (-2, 130)]), 0.86)
        elif style == "coat":
            f.shade(f.line([(64, 14), (64, 128)], 1.4), 0.66)
            f.paint(f.mask([(26, -2), (102, -2), (98, 11), (30, 11)]), c * 1.12)
            f.shade(f.line([(28, 12), (100, 12)], 2.2), 0.55)
            if g.get("belt"):
                f.shade(f.mask([(-2, 88), (130, 88), (130, 102), (-2, 102)], 3), 0.62)
                f.paint(f.mask([(-2, 86), (130, 86), (130, 98), (-2, 98)]), c * 0.92)
        elif style == "gakuran":
            f.paint(f.mask([(42, -2), (86, -2), (84, 8), (44, 8)]), c * 1.25)
        elif style == "shirt":
            f.shade(f.line([(0, 22), (128, 22)], 1.2), 0.78)
            f.shade(f.line([(60, 22), (60, 100)], 1.0), 0.84)
            f.shade(f.line([(68, 22), (68, 100)], 1.0), 0.84)
            f.paint(f.mask([(42, -2), (86, -2), (84, 8), (44, 8)]), c * 1.04)
            f.shade(f.line([(44, 9), (84, 9)], 1.4), 0.7)
        if style in ("zip", "hoodie", "knit", "cardigan"):
            ribs(f, 117, 129, g.get("trim", c * 0.86) if style == "zip" else c * 0.86)
    if g.get("scarf") is not None:
        w = f.mask([(26, -2), (102, -2), (98, 13), (30, 13)], 1.2)
        f.paint(w, g["scarf"])
        f.shade(w * (0.5 + 0.5 * np.sin(f.y * 0.95)), 0.78)
        f.shade(f.line([(28, 14), (100, 14)], 2.4), 0.55)
    return f


def side(g):
    f = Face(64, 128, g["c"] * 0.9)
    cloth(f, g.get("cloth", "wool"))
    f.shade(np.clip(f.y / 128, 0, 1), 0.82)
    f.shade(f.blob(32, 78, 26, 28), 0.82)
    if g["style"] in ("zip", "hoodie", "knit", "cardigan"):
        ribs(f, 117, 129, g.get("trim", g["c"] * 0.8) if g["style"] == "zip" else g["c"] * 0.8)
    else:
        f.shade(f.line([(33, 0), (32, 128)], 1.2), 0.68)
    if g.get("belt"):
        f.paint(f.mask([(-2, 86), (66, 86), (66, 98), (-2, 98)]), g["c"] * 0.8)
        f.shade(f.line([(0, 99), (64, 99)], 2), 0.6)
    return f


def top(g):
    """The shoulders from above, the neck's hole in the middle."""
    f = Face(128, 64, g["c"] * 1.08)
    cloth(f, "smooth" if g.get("cloth") == "quilt" else g.get("cloth", "wool"))
    r = np.hypot((f.x - 64) / 27, (f.y - 32) / 25)
    collar = g.get("scarf", g.get("turtle") if g["style"] == "overcoat" else None)
    f.shade(np.clip((1.3 - r) * 5, 0, 1), 0.72)
    f.paint(np.clip((1.12 - r) * 12, 0, 1), g["c"] * 1.16 if collar is None or collar is True else collar)
    f.paint(np.clip((0.8 - r) * 12, 0, 1), np.array(g.get("inner", g.get("shirt", WHITE)), float) * 0.6)
    return f


def arm(g, kind):
    c, material, style = g.get("sleeve", g["c"]), g.get("cloth", "wool"), g["style"]
    f = Face(64, 128, c * (0.9 if kind == "inner" else 1.0))
    cloth(f, material)
    body_shade(f, 0.76, 0.84)
    end = 110.0
    if material != "quilt":
        f.shade(f.line([(-2, 8), (32, 11), (66, 8)], 1.3), 0.68)
        folds(f, ((26, 50, 28, 11), (38, 59, 30, -8), (28, 70, 24, 10), (36, 95, 26, -7)), 0.8)
    if style in ("zip", "hoodie", "knit", "cardigan"):
        ribs(f, end - 9, end, g.get("trim", c * 0.8) if style == "zip" else c * 0.86)
        if g.get("stripes") is not None:
            for y in (36, 48, 60):
                f.paint(np.clip(2.6 - np.abs(f.y - y), 0, 1), g["stripes"])
    elif style in ("suit", "gakuran", "overcoat"):
        if style != "overcoat":
            f.paint(np.clip((f.y - 104) / 0.6, 0, 1), WHITE)
            f.shade(np.clip(1 - np.abs(f.y - 104) / 2, 0, 1), 0.55)
        if kind == "back":
            for y in (88, 95):
                button(f, 47, y, 1.9, (196, 160, 78) if style == "gakuran" else (40, 36, 36))
    elif style == "coat":
        strap = f.mask([(-2, 90), (66, 90), (66, 98), (-2, 98)])
        f.shade(f.mask([(-2, 92), (66, 92), (66, 101), (-2, 101)], 2.6), 0.66)
        f.paint(strap, c * 1.06)
    elif style in ("shirt", "sailor", "denim"):
        cuff = g.get("trim", c) if style == "sailor" else c
        m = np.clip((f.y - 99) / 0.6, 0, 1)
        f.paint(m, cuff * 1.02)
        f.shade(f.line([(0, 99), (64, 99)], 1.3), 0.66)
        if style == "sailor":
            for y in (102, 105):
                f.paint(f.line([(0, y), (64, y)], 1.0), WHITE)
    f.shade(np.clip(1 - np.abs(f.y - end + 1) / 1.6, 0, 1), 0.7)
    hand = f.y >= end
    f.rgb[hand] = SKIN_SHADE
    f.a = np.where(hand, 0.42 * np.clip(1 - (f.y - end) / 3.6, 0, 1), f.a)
    if kind in ("side", "inner"):
        for x in (17, 32, 47):
            f.a = np.maximum(f.a, 0.32 * f.line([(x, 118), (x, 129)], 1.3) * hand)
    return f


# ---- legs -----------------------------------------------------------------------------------------------------------
def shoe(f, g, kind, y0):
    """What is on the foot, from y0 down."""
    c, style = np.array(g["shoe"], float), g.get("foot", "leather")
    on = np.clip((f.y - y0) / 0.6, 0, 1)
    f.paint(on, c, 1.0)
    f.shade(on * np.clip(1 - (f.y - y0) / 4, 0, 1), 0.5)
    sole = 122.5 if style != "sneaker" else 119.5
    if style == "sneaker":
        if kind == "front":
            for y in (110, 113.4, 116.8):
                if y > y0 + 1:
                    f.paint(f.line([(22, y), (42, y)], 1.2) * on, (238, 238, 236))
        else:
            f.paint(f.mask([(12, 118), (26, 108), (36, 108), (24, 118)]) * on, g.get("flash", col(232, 232, 230)))
        f.paint((f.y >= sole).astype(float), (232, 230, 224))
        f.shade(f.line([(0, sole + 0.3), (64, sole + 0.3)], 1.0), 0.6)
        f.shade(f.line([(0, 124.6), (64, 124.6)], 0.8), 0.76)
    else:
        if kind == "front":
            f.shade(f.blob(25, 117, 11, 3.6) * on, 1.75)
            f.shade(f.line([(4, 116), (32, 112.5), (60, 116)], 1.1) * on, 0.55)
        else:
            f.shade(f.blob(30, 115, 18, 2.6) * on, 1.45)
        if style == "boot":
            for y in (y0 + 6, y0 + 11):
                f.shade(f.blob(32, y, 30, 1.6, 4), 0.72)
        f.paint((f.y >= sole).astype(float), (28, 24, 24))


def limb(g, kind, left):
    """One face of a leg. `left` is the leg whose inner edge is on the other side of the picture."""
    style, c = g["style"], np.array(g["c"], float)
    f = Face(64, 128, c * (0.88 if kind == "inner" else 1.0))
    if style in ("slacks", "jeans"):
        cloth(f, "denim" if style == "jeans" else "wool")
        body_shade(f, 0.74, 0.88)
        hem = g.get("hem", 108)
        if style == "slacks" and kind in ("front", "back"):
            f.shade(f.line([(32, 4), (32, hem)], 1.4), 1.26)
            f.shade(f.line([(34, 4), (34, hem)], 2.0), 0.8)
        else:
            f.shade(f.line([(32, 0), (32, hem)], 1.0), 0.76)
        if style == "jeans":
            f.shade(f.blob(32, 50, 20, 26), 1.18 if kind == "front" else 1.0)  # the knee worn pale
            if kind == "side":
                f.paint(f.line([(34, 0), (34, hem)], 0.8), (176, 138, 90))
            if kind == "back":
                pocket = [(14, 8), (50, 8), (50, 32), (32, 40), (14, 32)]
                for a, b in zip(pocket, pocket[1:] + pocket[:1]):
                    f.paint(f.line([a, b], 0.8), (176, 138, 90))
        folds(f, ((27, 56, 24, 9), (38, 64, 26, -8), (32, hem - 11, 26, 8), (30, hem - 5, 28, -6)), 0.8)
        f.shade(np.clip(1 - np.abs(f.y - hem + 2.4) / 1.0, 0, 1), 0.72)
        shoe(f, g, kind, hem)
    else:  # a skirt: pleats to its hem, then bare leg, tights or socks
        hem = g["hem"]
        cloth(f, "wool")
        if g.get("tartan") is not None:
            for step, w, k in ((21, 3.0, 0.5), (21, 0.9, 0.9)):
                for a in (f.x, f.y):
                    f.paint(np.clip(w - np.abs((a + (0 if w > 1 else 9)) % step - step / 2), 0, 1) * k * 0.7, g["tartan"])
        if style == "pleats":
            u = (f.x % 10.67) / 10.67
            f.rgb *= (0.74 + 0.42 * u)[..., None]
            f.shade(np.clip(1 - np.minimum(u, 1 - u) * 10.67 / 0.9, 0, 1), 0.55)
        else:
            f.shade(0.5 + 0.5 * np.sin(f.x * 0.36 + f.y * 0.02), 0.84)
            f.shade(0.5 + 0.5 * np.sin(f.x * 0.8 + 1.0), 0.93)
        f.shade(np.clip(1 - f.y / 8, 0, 1), 0.7)
        f.shade(np.clip(1 - np.abs(f.y - hem + 3) / 0.8, 0, 1), 0.76)
        below = np.clip((f.y - hem) / 0.6, 0, 1)
        legs = g.get("legs")
        if legs is None:  # the body's own skin, with the skirt's shadow on it
            f.rgb = f.rgb * (1 - below[..., None]) + SKIN_SHADE * below[..., None]
            f.a = f.a * (1 - below) + below * 0.5 * np.clip(1 - (f.y - hem) / 9, 0, 1)
        else:
            f.paint(below, legs)
            f.shade(below * (np.abs(f.x - 32) / 32) ** 2, 0.7)
            f.shade(below * np.clip(1 - (f.y - hem) / 9, 0, 1), 0.5)
        if g.get("socks") is not None:
            y0 = g.get("sockTop", 74)
            on = np.clip((f.y - y0) / 0.6, 0, 1)
            f.paint(on, g["socks"], 1.0)
            f.shade(on * (np.abs(f.x - 32) / 32) ** 2, 0.72)
            f.shade(on * (np.sin(f.x * 2.2) > 0) * (f.y < y0 + 7), 0.84)
            f.shade(f.line([(0, y0), (64, y0)], 1.0), 0.7)
        shoe(f, g, kind, g.get("shoeTop", 111))
    if g.get("coat") is not None:  # the lower half of the coat over it, open at the front
        cc, y1 = np.array(g["coat"], float), g.get("coatHem", 58)
        coat = Face(64, 128, cc * (0.88 if kind == "inner" else 1.0))
        cloth(coat, g.get("coatCloth", "wool"))
        coat.shade(np.clip((np.abs(f.x / 64 - 0.5) * 2 - 0.55) / 0.45, 0, 1) ** 1.5, 0.8)
        folds(coat, ((26, 24, 10, 80), (44, 34, 10, 86)), 0.86)
        coat.shade(np.clip(1 - np.abs(f.y - y1 + 3) / 0.9, 0, 1), 0.72)
        inner_x = 64 - f.x if left else f.x  # distance from the outer edge
        if kind == "front":  # the opening runs down the middle of the body and widens
            m = np.clip(y1 - f.y, 0, 1) * np.clip((62 - f.y * 0.16) - inner_x, 0, 1)
            edge = np.clip(1 - np.abs((61 - f.y * 0.16) - inner_x) / 1.2, 0, 1) * (f.y < y1)
        elif kind == "back":
            m = np.clip(y1 - f.y, 0, 1) * np.clip((63.4 - np.clip(f.y - 22, 0, 99) * 0.06) - inner_x, 0, 1)
            edge = np.clip(1 - np.abs(62.4 - inner_x) / 1.0, 0, 1) * (f.y > 22) * (f.y < y1)
        else:
            m, edge = np.clip(y1 - f.y, 0, 1), 0 * f.x
        f.shade(np.clip(1 - np.abs(f.y - y1 - 3) / 5, 0, 1) * (f.y >= y1), 0.55)
        f.rgb = f.rgb * (1 - m[..., None]) + coat.rgb * m[..., None]
        f.a = np.maximum(f.a, m)
        f.shade(edge, 0.55)
    f.shade(np.clip(1 - f.y / 3, 0, 1), 0.7)
    return f


NAVY, BLACK, GREY, CAMEL, CREAM = col(58, 66, 98), col(50, 50, 57), col(118, 120, 128), col(178, 148, 108), col(214, 204, 184)
OLIVE, BRICK, TEAL, PLUM, SAGE = col(98, 102, 74), col(146, 66, 58), col(62, 104, 112), col(98, 62, 86), col(142, 156, 134)
DENIM, RUST, SAND, BROWN = col(86, 110, 148), col(164, 98, 62), col(190, 176, 150), col(104, 76, 58)

TOPS = {
    "suitBlack": dict(style="suit", c=BLACK * 1.15, tie=col(108, 34, 42)),
    "suitGrey": dict(style="suit", c=GREY * 0.9, tie=NAVY * 0.9, stripe=col(170, 176, 190)),
    "suitNavy": dict(style="suit", c=NAVY, tie=col(134, 130, 126), shirt=col(196, 212, 230)),
    "suitWoman": dict(style="suit", c=col(96, 90, 96), shirt=col(236, 230, 222)),
    "trench": dict(style="coat", c=CAMEL, belt=True, tie=col(66, 60, 72)),
    "trenchWoman": dict(style="coat", c=SAND * 1.06, belt=True, scarf=col(150, 66, 62)),
    "coatNavy": dict(style="overcoat", c=NAVY * 0.86, turtle=col(196, 190, 180)),
    "coatCharcoal": dict(style="overcoat", c=col(78, 78, 84), scarf=col(132, 118, 98)),
    "coatRose": dict(style="coat", c=col(176, 134, 128), inner=CREAM),
    "puffer": dict(style="zip", c=col(66, 68, 76), cloth="quilt"),
    "pufferRed": dict(style="zip", c=BRICK, cloth="quilt", trim=col(60, 40, 42)),
    "bomber": dict(style="zip", c=OLIVE, cloth="smooth", trim=col(52, 54, 46), inner=col(214, 212, 206)),
    "hoodieGrey": dict(style="hoodie", c=col(146, 148, 152)),
    "hoodieTeal": dict(style="hoodie", c=TEAL),
    "hoodieBlack": dict(style="hoodie", c=col(62, 62, 68), inner=col(140, 60, 56)),
    "knitCream": dict(style="knit", c=CREAM, cloth="knit", cable=True, turtle=True),
    "knitRust": dict(style="knit", c=RUST, cloth="knit"),
    "knitStripe": dict(style="knit", c=col(222, 218, 208), cloth="knit", stripes=NAVY),
    "cardigan": dict(style="cardigan", c=SAGE, cloth="knit"),
    "cardiganSchool": dict(style="cardigan", c=col(196, 176, 142), cloth="knit", tie=BRICK, stripe=NAVY),
    "shirtOffice": dict(style="shirt", c=WHITE, cloth="smooth", lanyard=col(52, 88, 148)),
    "shirtTie": dict(style="shirt", c=col(196, 210, 228), cloth="smooth", tie=NAVY * 0.8),
    "blazerBoy": dict(style="suit", c=NAVY * 1.05, tie=BRICK, stripe=col(206, 176, 98), badge=col(206, 176, 98)),
    "blazerGirl": dict(style="suit", c=col(110, 78, 66), bow=BRICK * 1.15, badge=col(206, 176, 98)),
    "sailor": dict(style="sailor", c=WHITE, cloth="smooth", trim=NAVY * 0.9, bow=col(176, 44, 50)),
    "gakuran": dict(style="gakuran", c=col(56, 56, 68)),
    "denim": dict(style="denim", c=DENIM, cloth="denim", inner=col(226, 222, 212)),
}
BLACKSHOE, BROWNSHOE, WHITESHOE = col(66, 60, 62), col(112, 74, 52), col(206, 204, 200)
BOTTOMS = {
    "slacksBlack": dict(style="slacks", c=BLACK * 1.1, shoe=BLACKSHOE),
    "slacksGrey": dict(style="slacks", c=GREY * 0.86, shoe=BLACKSHOE),
    "slacksNavy": dict(style="slacks", c=NAVY * 0.94, shoe=BROWNSHOE),
    "chinos": dict(style="slacks", c=SAND * 0.92, shoe=BROWNSHOE),
    "jeans": dict(style="jeans", c=DENIM * 0.86, shoe=WHITESHOE, foot="sneaker", hem=106, flash=NAVY),
    "jeansBlack": dict(style="jeans", c=col(62, 62, 70), shoe=col(72, 70, 72), foot="sneaker", hem=106),
    "jeansWide": dict(style="jeans", c=col(130, 148, 172), shoe=BRICK, foot="sneaker", hem=110),
    "trousersWoman": dict(style="slacks", c=col(92, 86, 92), shoe=BLACKSHOE, hem=110),
    "skirtNavy": dict(style="pleats", c=NAVY * 0.9, hem=46, socks=col(58, 58, 70), sockTop=74, shoe=BROWNSHOE * 0.8, shoeTop=113),
    "skirtPlaid": dict(style="pleats", c=col(120, 112, 108), tartan=BRICK, hem=44, socks=WHITE, sockTop=88, shoe=BROWNSHOE * 0.8, shoeTop=113),
    "skirtLong": dict(style="long", c=col(124, 84, 66), hem=94, legs=col(52, 48, 54), shoe=col(74, 58, 52), foot="boot", shoeTop=100),
    "skirtBlack": dict(style="long", c=col(66, 64, 72), hem=58, legs=col(60, 54, 60), shoe=BLACKSHOE, foot="boot", shoeTop=96),
    # the lower half of each long coat, over what is under it
    "trenchLegs": dict(style="slacks", c=BLACK * 1.1, shoe=BLACKSHOE, coat=CAMEL, coatHem=60),
    "trenchWomanLegs": dict(style="long", c=col(70, 62, 70), hem=70, legs=col(60, 54, 60), shoe=col(80, 60, 54), foot="boot", shoeTop=94, coat=SAND * 1.06, coatHem=64),
    "coatNavyLegs": dict(style="jeans", c=col(70, 72, 82), shoe=BROWNSHOE, hem=108, coat=NAVY * 0.86, coatHem=52),
    "coatCharcoalLegs": dict(style="slacks", c=GREY * 0.8, shoe=BLACKSHOE, coat=col(78, 78, 84), coatHem=56),
    "coatRoseLegs": dict(style="long", c=CREAM * 0.9, hem=82, legs=col(66, 58, 62), shoe=BLACKSHOE, foot="boot", shoeTop=98, coat=col(176, 134, 128), coatHem=54),
}


def make_top(name):
    g, canvas = TOPS[name], np.zeros((H, W, 4))
    for part, face in (("front", front(g)), ("back", back(g)), ("right", side(g)), ("left", side(g)), ("top", top(g)),
                       ("bottom", flat(128, 64, g["c"] * 0.5))):
        put(canvas, face, *TORSO[part][:2])
    for at in LIMBS:
        for kind in ("front", "back", "side", "inner"):
            put(canvas, arm(g, kind), *at[kind])
        put(canvas, flat(64, 64, g.get("sleeve", g["c"]) * 1.08), *at["top"])
    return canvas


def make_bottom(name):
    g, canvas = BOTTOMS[name], np.zeros((H, W, 4))
    for index, at in enumerate(LIMBS):  # the first is the body's right leg: its inner edge is on the right of the front picture
        for kind in ("front", "back", "side", "inner"):
            put(canvas, limb(g, kind, (index == 1) != (kind == "back")), *at[kind])
        put(canvas, flat(64, 64, np.array(g["c"], float) * 0.6), *at["top"])
        put(canvas, flat(64, 64, (40, 34, 33)), *at["bottom"])
    for part in ("front", "back", "right", "left", "bottom"):
        x, y, w, h = TORSO[part]
        put(canvas, flat(w, h, np.array(g.get("coat", g["c"]), float) * 0.8), x, y)
    return canvas


def main():
    asked = [a for a in sys.argv[1:] if not a.startswith("-")]
    for names, make, prefix in ((TOPS, make_top, "top"), (BOTTOMS, make_bottom, "legs")):
        for name in names:
            if not asked or name in asked:
                sc.rng = np.random.default_rng(sum(map(ord, name)))
                sc.save(make(name), "%s_%s.png" % (prefix, name))
                print(prefix, name, flush=True)


if __name__ == "__main__":
    main()
