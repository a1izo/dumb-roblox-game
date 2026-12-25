"""The pictures for the premium shop's passes and products on Roblox (plan 18): 512 x 512, the game's look (the near
black of the UI, paper white lettering in the game's own Head face, the red of its danger colour, gold for VIP).
Ten icons: the four Real packs, the three passes (VIP, More Emotes, More Deaths, which the game calls Mass Murderer) and the three gifts.

Run with Blender's own Python (numpy and the image writer are in it; no other packages):

    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P art/scripts/shop_icons.py -- art/export/shop_icons

The lettering is cut from the game's glyph atlas (art/export/textures/UiHead1.png, its metrics in
src/shared/UI/GlyphFonts.luau), so no font file is needed. Nothing here is uploaded: an icon goes to Roblox only when
the owner has approved the list (docs/handoff/plans-2026-11-30/18-premium-shop.md).
"""

import math
import os
import re
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ATLAS = os.path.join(ROOT, "art", "export", "textures", "UiHead1.png")
METRICS = os.path.join(ROOT, "src", "shared", "UI", "GlyphFonts.luau")

W = 512
YY, XX = np.mgrid[0:W, 0:W].astype(np.float32)
XX += 0.5
YY += 0.5

# The game's palette (Kit/Tokens) and VIP's gold (World/TitleAnimator).
VOID = np.array([14, 14, 14], np.float32) / 255
RAISED = np.array([40, 38, 36], np.float32) / 255
BONE = np.array([232, 228, 220], np.float32) / 255
DIM = np.array([167, 162, 154], np.float32) / 255
RED = np.array([210, 30, 30], np.float32) / 255
DARKRED = np.array([112, 18, 22], np.float32) / 255
GOLD = np.array([224, 172, 72], np.float32) / 255
GOLD_LIGHT = np.array([255, 246, 214], np.float32) / 255
GOLD_DARK = np.array([140, 98, 34], np.float32) / 255
STEEL = np.array([92, 94, 102], np.float32) / 255


# -- drawing ---------------------------------------------------------------------------------------------------------


def aa(d):
    """A signed distance in pixels (negative inside) as an antialiased mask."""
    return np.clip(0.5 - d, 0.0, 1.0)


def over(canvas, mask, color, alpha=1.0):
    m = (mask * alpha)[..., None]
    col = np.asarray(color, np.float32)
    if col.ndim == 1:
        col = col[None, None, :]
    canvas[:] = canvas * (1 - m) + col * m


def sd_circle(cx, cy, r):
    return np.hypot(XX - cx, YY - cy) - r


def sd_ellipse(cx, cy, rx, ry):
    return (np.hypot((XX - cx) / rx, (YY - cy) / ry) - 1.0) * min(rx, ry)


def sd_box(cx, cy, hw, hh, r=0.0):
    qx = np.abs(XX - cx) - (hw - r)
    qy = np.abs(YY - cy) - (hh - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def sd_segment(ax, ay, bx, by, r):
    px, py = XX - ax, YY - ay
    dx, dy = bx - ax, by - ay
    h = np.clip((px * dx + py * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(px - dx * h, py - dy * h) - r


def sd_convex(points):
    """A convex polygon (any winding) as the farthest of its edge lines."""
    pts = [np.array(p, np.float32) for p in points]
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    sign = 1.0 if area > 0 else -1.0
    d = None
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        e = b - a
        n = np.array([e[1], -e[0]], np.float32) / (np.hypot(*e) or 1) * sign
        di = (XX - a[0]) * n[0] + (YY - a[1]) * n[1]
        d = di if d is None else np.maximum(d, di)
    return d


def union(*ds):
    out = ds[0]
    for d in ds[1:]:
        out = np.minimum(out, d)
    return out


def background(seed, glow=None):
    r = np.hypot(XX - 256, YY - 226) / 330.0
    t = np.clip(r, 0, 1) ** 1.3
    canvas = (RAISED[None, None, :] * (1 - t)[..., None] + VOID[None, None, :] * t[..., None]).astype(np.float32)
    if glow is not None:
        g = np.exp(-(((XX - 256) / 200.0) ** 2 + ((YY - 230) / 170.0) ** 2))
        canvas += glow[None, None, :] * (g * 0.34)[..., None]
    rng = np.random.default_rng(seed)
    canvas += rng.normal(0, 0.010, canvas.shape[:2])[..., None].astype(np.float32)
    # the frame: a paper line, a red line inside it, a tick in each corner
    over(canvas, aa(np.abs(sd_box(256, 256, 236, 236, 12)) - 1.5), BONE, 0.55)
    over(canvas, aa(np.abs(sd_box(256, 256, 224, 224, 8)) - 0.8), RED, 0.75)
    return np.clip(canvas, 0, 1)


# -- lettering from the game's glyph atlas ---------------------------------------------------------------------------


def load_atlas():
    img = bpy.data.images.load(ATLAS)
    img.colorspace_settings.name = "Non-Color"
    h, w = img.size[1], img.size[0]
    px = np.array(img.pixels[:], np.float32).reshape(h, w, 4)[::-1]
    alpha = px[..., 3]
    cover = alpha if alpha.min() < 0.99 else px[..., 0]
    text = open(METRICS, encoding="utf-8").read()
    i = text.index("\tHead = {")
    j = text.index("\n\t},", i)
    block = text[i:j]
    glyphs = {}
    for m in re.finditer(r'\["(.)"\] = \{ (\d+), (-?\d+), (-?\d+), (-?\d+), (-?\d+), (-?\d+), (-?\d+), ([\d.]+) \}', block):
        ch = m.group(1)
        glyphs[ch] = tuple(float(m.group(k)) for k in range(3, 10))  # x, y, w, h, ox, top, advance
    space = float(re.search(r'\[" "\] = \{ ([\d.]+) \}', block).group(1))
    em = float(re.search(r"em = (\d+)", block).group(1))
    return cover, glyphs, space, em


ATLAS_DATA = None


def resize(a, nh, nw):
    nh, nw = max(1, int(round(nh))), max(1, int(round(nw)))
    h, w = a.shape
    xs = np.linspace(0, w - 1, nw)
    ys = np.linspace(0, h - 1, nh)
    tmp = np.stack([np.interp(xs, np.arange(w), row) for row in a], 0)
    return np.stack([np.interp(ys, np.arange(h), tmp[:, c]) for c in range(nw)], 1)


def text_width(text, size, track=0.0):
    cover, glyphs, space, em = ATLAS_DATA
    k = size / em
    width = 0.0
    for ch in text:
        width += (space if ch == " " else glyphs[ch][6] if ch in glyphs else space) * k + track
    return width - track


def draw_text(canvas, text, cx, baseline, size, color, track=0.0, alpha=1.0, shadow=True, acute=()):
    """Draws `text` centred on cx, its baseline at `baseline`, `size` px to the em (the game's Head face). `acute`: the
    positions of letters to put an acute accent on (the face has no accented capitals; the game's money is Real with one)."""
    cover, glyphs, space, em = ATLAS_DATA
    k = size / em
    pen = cx - text_width(text, size, track) / 2
    layer = np.zeros((W, W), np.float32)
    for position, ch in enumerate(text):
        if ch == " " or ch not in glyphs:
            pen += space * k + track
            continue
        x, y, w, h, ox, top, adv = glyphs[ch]
        g = cover[int(y) : int(y + h), int(x) : int(x + w)]
        g = resize(g, h * k, w * k)
        gx = int(round(pen + ox * k))
        gy = int(round(baseline - top * k))
        gh, gw = g.shape
        x0, y0 = max(gx, 0), max(gy, 0)
        x1, y1 = min(gx + gw, W), min(gy + gh, W)
        if x1 > x0 and y1 > y0:
            layer[y0:y1, x0:x1] = np.maximum(layer[y0:y1, x0:x1], g[y0 - gy : y1 - gy, x0 - gx : x1 - gx])
        if position in acute:
            mid = gx + gw / 2
            top_y = gy - 0.16 * size
            layer = np.maximum(layer, aa(sd_segment(mid - 0.07 * size, top_y + 0.13 * size, mid + 0.07 * size, top_y, max(1.2, size * 0.028))))
        pen += adv * k + track
    if shadow:
        shifted = np.zeros_like(layer)
        s = max(2, int(size / 28))
        shifted[s:, s:] = layer[:-s, :-s]
        over(canvas, shifted, VOID, 0.75 * alpha)
    over(canvas, layer, color, alpha)


def gild(canvas, mask_fn):
    """Gold shading over what `mask_fn` drew: a vertical gradient from the light to the dark of the gold."""
    t = np.clip((YY - 60) / 300.0, 0, 1)[..., None]
    col = GOLD_LIGHT[None, None, :] * (1 - t) ** 2 + GOLD[None, None, :] * (1 - (1 - t) ** 2) * (1 - t * 0.0)
    col = col * (1 - 0.35 * t) + GOLD_DARK[None, None, :] * (0.35 * t)
    return col.astype(np.float32)


# -- emblems ---------------------------------------------------------------------------------------------------------


def coin(canvas, cx, cy, rx=62, ry=22, thick=15, face=BONE, red=True):
    """A coin: its edge, its top, a red ring on the top."""
    side = union(sd_ellipse(cx, cy + thick, rx, ry), sd_box(cx, cy + thick / 2, rx, thick / 2))
    over(canvas, aa(side), DIM * 0.62)
    over(canvas, aa(side) * np.clip((YY - (cy + thick * 0.35)) / 4, 0, 1), VOID, 0.22)
    top = sd_ellipse(cx, cy, rx, ry)
    over(canvas, aa(top), face)
    over(canvas, aa(np.abs(sd_ellipse(cx, cy, rx * 0.72, ry * 0.72)) - 1.6), RED if red else DIM, 0.95)
    over(canvas, aa(np.abs(top) - 1.0), VOID, 0.35)


def stack(canvas, cx, base, count, rx=62, ry=22, thick=15, lean=0.0):
    for i in range(count):
        coin(canvas, cx + lean * i, base - i * (thick - 2), rx, ry, thick)


def crown(canvas, cx, cy, s=1.0):
    """VIP's crown: five points over a band, red stones, gold lit from above."""
    def p(x, y):
        return (cx + x * s, cy + y * s)

    pts = [p(-100, 40), p(-100, -34), p(-50, 6), p(0, -64), p(50, 6), p(100, -34), p(100, 40)]
    body = union(
        sd_convex([pts[0], pts[1], pts[2], p(-50, 40)]),
        sd_convex([pts[2], pts[3], pts[4], p(50, 40), p(-50, 40)]),
        sd_convex([pts[4], pts[5], pts[6], p(50, 40)]),
    )
    band = sd_box(cx, cy + 46 * s, 108 * s, 17 * s, 5 * s)
    shape = union(body, band)
    col = np.zeros((W, W, 3), np.float32)
    t = np.clip((YY - (cy - 70 * s)) / (130 * s), 0, 1)[..., None]
    col[:] = GOLD_LIGHT[None, None, :] * (1 - t) + GOLD[None, None, :] * np.clip(t * 1.6, 0, 1) * (1 - np.clip(t - 0.55, 0, 1) * 1.6)
    col = col * (1 - np.clip(t - 0.5, 0, 1) * 0.9) + GOLD_DARK[None, None, :] * np.clip(t - 0.5, 0, 1) * 0.9
    over(canvas, aa(shape + 0.0) * 0.0 + aa(shape), np.clip(col, 0, 1))
    over(canvas, aa(np.abs(shape) - 1.4), VOID, 0.55)
    for x, y in [(-100, -34), (0, -64), (100, -34)]:
        over(canvas, aa(sd_circle(cx + x * s, cy + (y - 14) * s, 9 * s)), GOLD_LIGHT)
        over(canvas, aa(sd_circle(cx + x * s, cy + (y - 14) * s, 9 * s) + 3), RED)
    for x in (-62, 0, 62):
        over(canvas, aa(sd_ellipse(cx + x * s, cy + 46 * s, 9 * s, 7 * s)), RED)
        over(canvas, aa(np.abs(sd_ellipse(cx + x * s, cy + 46 * s, 9 * s, 7 * s)) - 1.2), GOLD_LIGHT)


def wheel(canvas, cx, cy, radius=128, plate=27):
    """The emote wheel: eight chambers, the four everyone has in paper, the four More Emotes adds in red."""
    for k in range(8):
        a = math.radians(k * 45)
        x, y = cx + math.sin(a) * radius, cy - math.cos(a) * radius
        new = k % 2 == 1
        over(canvas, aa(sd_circle(x, y, plate + 5)), VOID, 0.9)
        over(canvas, aa(np.abs(sd_circle(x, y, plate + 5)) - 1.5), STEEL, 1.0)
        over(canvas, aa(sd_circle(x, y, plate - 4)), RED if new else BONE)
        over(canvas, aa(np.abs(sd_circle(x, y, plate - 4)) - 1.2), VOID, 0.45)
    over(canvas, aa(np.abs(sd_circle(cx, cy, radius + 44)) - 2.0), STEEL, 0.8)


def book(canvas, cx, cy, k=1.0):
    """Death's Manual: a black cover with a red edge, a paper rim, a red eye, tally strokes and a ribbon."""
    over(canvas, aa(sd_box(cx + 12 * k, cy + 12 * k, 112 * k, 148 * k, 8 * k)), VOID, 0.8)
    over(canvas, aa(sd_box(cx, cy, 112 * k, 148 * k, 8 * k)), DARKRED)
    over(canvas, aa(sd_box(cx - 6 * k, cy, 106 * k, 142 * k, 5 * k)), np.array([22, 20, 20], np.float32) / 255)
    over(canvas, aa(np.abs(sd_box(cx - 6 * k, cy, 94 * k, 130 * k, 3 * k)) - 1.4), BONE, 0.75)
    over(canvas, aa(sd_box(cx - 100 * k, cy, 10 * k, 148 * k, 4 * k)), DARKRED * 0.7)
    eye = sd_ellipse(cx - 6 * k, cy - 6 * k, 50 * k, 26 * k)
    over(canvas, aa(eye), BONE)
    over(canvas, aa(np.abs(eye) - 2.0), RED)
    over(canvas, aa(sd_circle(cx - 6 * k, cy - 6 * k, 18 * k)), RED)
    over(canvas, aa(sd_circle(cx - 6 * k, cy - 6 * k, 8 * k)), VOID)
    # four tally strokes and the fifth across them under the eye: the deaths in the book
    for i in range(4):
        x = cx + (-40 + i * 20) * k
        over(canvas, aa(sd_segment(x, cy + 58 * k, x + 4 * k, cy + 100 * k, 2.4)), BONE, 0.9)
    over(canvas, aa(sd_segment(cx - 48 * k, cy + 92 * k, cx + 26 * k, cy + 64 * k, 2.4)), BONE, 0.9)
    # the ribbon bookmark
    ribbon = [
        (cx + 56 * k, cy + 148 * k),
        (cx + 82 * k, cy + 148 * k),
        (cx + 82 * k, cy + 190 * k),
        (cx + 69 * k, cy + 176 * k),
        (cx + 56 * k, cy + 190 * k),
    ]
    over(canvas, aa(sd_convex(ribbon)), RED)


def gift_box(canvas, cx, cy, tint=RED):
    over(canvas, aa(sd_box(cx + 8, cy + 14, 112, 86, 6)), VOID, 0.8)
    over(canvas, aa(sd_box(cx, cy + 20, 104, 74, 6)), np.array([46, 44, 42], np.float32) / 255)
    over(canvas, aa(np.abs(sd_box(cx, cy + 20, 104, 74, 6)) - 1.4), BONE, 0.6)
    over(canvas, aa(sd_box(cx, cy - 50, 118, 26, 6)), np.array([60, 58, 55], np.float32) / 255)
    over(canvas, aa(np.abs(sd_box(cx, cy - 50, 118, 26, 6)) - 1.4), BONE, 0.7)
    # the ribbon, up and across, and its bow
    over(canvas, aa(sd_box(cx, cy + 14, 15, 94, 0)), tint)
    over(canvas, aa(sd_box(cx, cy - 50, 15, 26, 0)), tint * 1.12)
    for sx in (-1, 1):
        loop = sd_ellipse(cx + sx * 40, cy - 94, 36, 22)
        over(canvas, aa(loop), tint)
        over(canvas, aa(np.abs(loop) - 1.8), VOID, 0.6)
        over(canvas, aa(sd_ellipse(cx + sx * 40, cy - 94, 20, 10)), VOID, 0.55)
    over(canvas, aa(sd_circle(cx, cy - 90, 15)), tint * 1.2)
    over(canvas, aa(np.abs(sd_circle(cx, cy - 90, 15)) - 1.4), VOID, 0.6)


# -- the ten icons ---------------------------------------------------------------------------------------------------


def pack_icon(amount, seed, piles):
    canvas = background(seed, glow=RED * 0.5)
    for cx, base, count, scale in piles:
        # (the number stands over the lower part of the picture: the piles sit clear above it)
        stack(canvas, cx, base - 38, count, rx=62 * scale, ry=22 * scale, thick=15 * scale)
    draw_text(canvas, str(amount), 256, 424, 116, BONE, track=2)
    draw_text(canvas, "REAL", 256, 466, 34, RED, track=14, shadow=False, acute=(2,))
    return canvas


def vip_icon():
    canvas = background(11, glow=GOLD * 0.8)
    crown(canvas, 256, 170, 1.25)
    draw_text(canvas, "VIP", 256, 410, 150, GOLD, track=6)
    draw_text(canvas, "x1.5", 256, 462, 42, BONE, track=8, shadow=False)
    return canvas


def more_emotes_icon():
    canvas = background(12, glow=RED * 0.5)
    wheel(canvas, 256, 196, plate=34)
    draw_text(canvas, "+4", 256, 232, 96, BONE)
    draw_text(canvas, "EMOTES", 256, 432, 76, BONE, track=4)
    draw_text(canvas, "8 SLOTS", 256, 468, 28, RED, track=10, shadow=False)
    return canvas


def murderer_icon():
    canvas = background(13, glow=RED * 0.9)
    book(canvas, 250, 160, 0.78)
    # (Roblox's filter blanks the words "Mass Murderer" in an item's name, so the picture does not say them either)
    draw_text(canvas, "MORE", 256, 352, 50, BONE, track=10)
    draw_text(canvas, "DEATHS", 256, 420, 74, BONE, track=2)
    draw_text(canvas, "8 SLOTS", 256, 464, 28, RED, track=10, shadow=False)
    return canvas


def gift_icon(seed, name, size, line2=None):
    canvas = background(seed, glow=RED * 0.55)
    gift_box(canvas, 256, 200)
    draw_text(canvas, "GIFT", 256, 388, 96, BONE, track=10)
    draw_text(canvas, name, 256, 450, size, GOLD if name == "VIP" else RED, track=4)
    if line2:
        draw_text(canvas, line2, 256, 494, 28, BONE, track=8, shadow=False)
    return canvas


ICONS = {
    "pack_500": lambda: pack_icon(500, 1, [(256, 322, 5, 1.4)]),
    "pack_1200": lambda: pack_icon(1200, 2, [(172, 326, 5, 1.1), (342, 326, 7, 1.1)]),
    "pack_3000": lambda: pack_icon(3000, 3, [(130, 328, 5, 0.95), (382, 328, 6, 0.95), (256, 332, 9, 0.95)]),
    "pack_8000": lambda: pack_icon(
        8000,
        4,
        [(256, 284, 10, 0.8), (166, 312, 7, 0.8), (346, 312, 8, 0.8), (100, 334, 4, 0.8), (412, 334, 5, 0.8), (256, 338, 6, 0.8)],
    ),
    "pass_vip": vip_icon,
    "pass_more_emotes": more_emotes_icon,
    "pass_mass_murderer": murderer_icon,
    "gift_vip": lambda: gift_icon(21, "VIP", 70),
    "gift_more_emotes": lambda: gift_icon(22, "MORE EMOTES", 52),
    "gift_mass_murderer": lambda: gift_icon(23, "MORE DEATHS", 52),
}


def save(canvas, path):
    img = bpy.data.images.new(os.path.basename(path), W, W, alpha=True)
    img.colorspace_settings.name = "Non-Color"
    rgba = np.concatenate([np.clip(canvas, 0, 1), np.ones((W, W, 1), np.float32)], axis=2)[::-1]
    img.pixels.foreach_set(rgba.ravel())
    img.file_format = "PNG"
    img.filepath_raw = path
    img.save()
    bpy.data.images.remove(img)


def sheet(made, path):
    """All ten at half size in a grid (five across), for looking at them together."""
    half = W // 2
    cols, rows = 5, 2
    canvas = np.zeros((rows * half, cols * half, 3), np.float32)
    for index, name in enumerate(ICONS):
        small = made[name].reshape(half, 2, half, 2, 3).mean(axis=(1, 3))
        r, c = divmod(index, cols)
        canvas[r * half : (r + 1) * half, c * half : (c + 1) * half] = small
    img = bpy.data.images.new("sheet", cols * half, rows * half, alpha=True)
    img.colorspace_settings.name = "Non-Color"
    rgba = np.concatenate([canvas, np.ones(canvas.shape[:2] + (1,), np.float32)], axis=2)[::-1]
    img.pixels.foreach_set(rgba.ravel())
    img.file_format = "PNG"
    img.filepath_raw = path
    img.save()
    bpy.data.images.remove(img)


def main():
    global ATLAS_DATA
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    out = argv[0] if argv else os.path.join(ROOT, "art", "export", "shop_icons")
    only = set(argv[1:])
    os.makedirs(out, exist_ok=True)
    ATLAS_DATA = load_atlas()
    made = {}
    for name, make in ICONS.items():
        if only and name not in only:
            continue
        made[name] = make()
        save(made[name], os.path.join(out, name + ".png"))
        print("icon", name)
    if not only:
        sheet(made, os.path.join(out, "sheet.png"))


if __name__ == "__main__":
    main()
