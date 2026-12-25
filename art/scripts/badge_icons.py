"""The pictures for the game's Roblox badges: 512 x 512, drawn with the same tools, lettering and palette as the premium
shop's icons (shop_icons.py). Roblox shows a badge in a circle, so everything that matters stays inside a round frame.

    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P art/scripts/badge_icons.py -- art/export/badges

Each name is an achievement id in src/shared/Progression/Achievements.luau, where the badge ids go once they exist.
"""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shop_icons as k  # noqa: E402
from shop_icons import BONE, DARKRED, DIM, GOLD, RAISED, RED, STEEL, VOID, XX, YY  # noqa: E402
from shop_icons import aa, over, sd_box, sd_circle, sd_convex, sd_ellipse, sd_segment, union  # noqa: E402

INK = np.array([24, 22, 22], np.float32) / 255


def disc(seed, glow):
    t = np.clip(np.hypot(XX - 256, YY - 230) / 300.0, 0, 1) ** 1.3
    canvas = (RAISED[None, None, :] * 1.25 * (1 - t)[..., None] + VOID[None, None, :] * t[..., None]).astype(np.float32)
    g = np.exp(-(((XX - 256) / 170.0) ** 2 + ((YY - 230) / 150.0) ** 2))
    canvas += glow[None, None, :] * (g * 0.4)[..., None]
    canvas += np.random.default_rng(seed).normal(0, 0.010, canvas.shape[:2])[..., None].astype(np.float32)
    over(canvas, aa(np.abs(sd_circle(256, 256, 243)) - 3.0), BONE, 0.85)
    over(canvas, aa(np.abs(sd_circle(256, 256, 229)) - 1.4), RED, 0.9)
    return np.clip(canvas, 0, 1)


def words(canvas, text, size=54, color=BONE):
    # (the name sits where the circle is still wide)
    k.draw_text(canvas, text, 256, 410, size, color, track=3)


def outline(canvas, d, fill, line=BONE, width=2.2):
    over(canvas, aa(np.roll(np.roll(d, 9, 0), 7, 1)), VOID, 0.65)
    over(canvas, aa(d), fill)
    over(canvas, aa(np.abs(d) - width), line)


def first_case(c):
    # a case folder under a magnifying glass
    outline(c, union(sd_box(246, 222, 122, 82, 6), sd_box(180, 136, 54, 18, 8)), np.array([88, 78, 64], np.float32) / 255)
    for y, w in ((190, 74), (214, 58), (238, 66)):
        over(c, aa(sd_box(190 + w * 0.3, y, w * 0.8, 3.5, 2)), BONE, 0.45)
    over(c, aa(sd_segment(346, 276, 388, 322, 17)), VOID)
    over(c, aa(sd_segment(346, 276, 386, 320, 13)), RED)
    over(c, aa(sd_circle(306, 232, 60)), INK, 0.55)
    over(c, aa(np.abs(sd_circle(306, 232, 60)) - 8), VOID)
    over(c, aa(np.abs(sd_circle(306, 232, 60)) - 5), BONE)
    words(c, "FIRST CASE")


def first_win(c):
    # a stamped seal with a tick
    over(c, aa(np.abs(sd_circle(256, 222, 112)) - 6), RED)
    over(c, aa(np.abs(sd_circle(256, 222, 94)) - 2.4), RED)
    for i in range(24):
        a = math.radians(i * 15)
        over(c, aa(sd_circle(256 + math.sin(a) * 103, 222 - math.cos(a) * 103, 2.6)), BONE, 0.8)
    tick = union(sd_segment(204, 226, 242, 264, 15), sd_segment(242, 264, 312, 176, 15))
    over(c, aa(np.roll(tick, 7, 0)), VOID, 0.7)
    over(c, aa(tick), BONE)
    words(c, "CASE CLOSED", 50)


def win_hand(c):
    k.book(c, 256, 204, 0.86)
    words(c, "WRITTEN")


def win_zero(c):
    # a chess king, standing over one laid down
    fallen = union(sd_segment(150, 330, 238, 330, 13), sd_circle(142, 330, 19))
    outline(c, fallen, DARKRED, RED, 1.6)
    body = union(
        sd_convex([(236, 176), (300, 176), (320, 300), (216, 300)]),
        sd_box(268, 316, 78, 16, 7),
        sd_box(268, 172, 48, 9, 5),
        sd_convex([(232, 162), (222, 118), (314, 118), (304, 162)]),
        sd_box(268, 88, 7, 28, 1),
        sd_box(268, 84, 21, 7, 1),
    )
    outline(c, body, BONE, VOID, 1.4)
    over(c, aa(sd_box(268, 316, 78, 2, 0)), DIM)
    over(c, aa(sd_box(268, 146, 40, 3, 0)), RED)
    words(c, "CHECKMATE")


def win_agent(c):
    # a Bureau shield with a five-pointed star
    shield = sd_convex([(256, 104), (356, 136), (350, 232), (312, 296), (256, 334), (200, 296), (162, 232), (156, 136)])
    outline(c, shield, INK, BONE, 4)
    over(c, aa(np.abs(shield + 16) - 1.6), RED)
    points = [(256 + math.sin(math.radians(i * 72)) * 66, 214 - math.cos(math.radians(i * 72)) * 66) for i in range(5)]
    inner = [(256 + math.sin(math.radians(i * 72 + 36)) * 27, 214 - math.cos(math.radians(i * 72 + 36)) * 27) for i in range(5)]
    star = np.full_like(XX, 1e3)
    for i in range(5):
        tri = sd_convex([points[i], inner[i], (256, 214), inner[i - 1]])
        star = np.minimum(star, tri)
    over(c, aa(star), GOLD)
    words(c, "OPERATIVE")


def win_cultist(c):
    # three candles, the middle one tallest
    for x, top, w in ((172, 236, 24), (340, 224, 24), (256, 178, 30)):
        outline(c, sd_box(x, (top + 330) / 2, w, (330 - top) / 2, 5), BONE * 0.92, VOID, 1.4)
        over(c, aa(sd_box(x - w * 0.5, top + 20, w * 0.22, 26, 5)), DIM, 0.8)
        over(c, aa(sd_segment(x, top, x, top - 14, 2)), VOID)
        over(c, aa(sd_circle(x, top - 36, 46)) * np.clip(1 - np.hypot(XX - x, YY - top + 36) / 46, 0, 1), RED, 0.9)
        flame = sd_convex([(x, top - 74), (x + 11, top - 40), (x + 9, top - 22), (x, top - 12), (x - 9, top - 22), (x - 11, top - 40)])
        over(c, aa(flame), RED)
        over(c, aa(sd_ellipse(x, top - 28, 5, 13)), BONE)
    words(c, "DEVOTED")


def win_butler(c):
    # a silver service bell
    dome = np.maximum(sd_circle(256, 268, 100), YY - 268)
    outline(c, dome, np.array([176, 174, 170], np.float32) / 255, VOID, 1.6)
    shine = np.maximum(np.abs(sd_circle(256, 268, 80)) - 5, np.maximum(YY - 240, XX - 236))
    over(c, aa(shine), BONE)
    outline(c, sd_box(256, 286, 122, 14, 6), INK, BONE, 2.2)
    outline(c, sd_box(256, 160, 9, 12, 2), STEEL, VOID, 1.2)
    outline(c, sd_circle(256, 140, 15), RED, VOID, 1.2)
    for a in (-52, -28, 28, 52):
        s, co = math.sin(math.radians(a)), math.cos(math.radians(a))
        over(c, aa(sd_segment(256 + s * 124, 268 - co * 124, 256 + s * 150, 268 - co * 150, 3.5)), RED)
    words(c, "AT YOUR SERVICE", 38)


def survive10(c):
    # a heart with ten tallies cut in it
    heart = union(
        sd_circle(208, 184, 58),
        sd_circle(304, 184, 58),
        sd_convex([(163, 220), (208, 170), (304, 170), (349, 220), (256, 326)]),
    )
    outline(c, heart, RED, BONE, 3)
    for group in (206, 306):
        for i in range(4):
            x = group - 27 + i * 18
            over(c, aa(sd_segment(x, 178, x + 2, 226, 3.2)), BONE)
        over(c, aa(sd_segment(group - 38, 216, group + 38, 188, 3.2)), BONE)
    words(c, "HARD TO KILL", 48)


def arrest1(c):
    # handcuffs
    for x, tilt in ((176, 1), (336, -1)):
        ring = np.abs(sd_circle(x, 238, 62)) - 11
        outline(c, ring, np.array([170, 170, 174], np.float32) / 255, VOID, 1.6)
        outline(c, sd_box(x + tilt * 40, 184, 24, 17, 5), STEEL, VOID, 1.6)
        over(c, aa(sd_circle(x + tilt * 40, 184, 5)), RED)
    for i, x in enumerate((238, 256, 274)):
        link = np.abs(sd_ellipse(x, 180, 13, 8)) - 2.6
        over(c, aa(link), BONE if i % 2 else RED)
    words(c, "WARRANT SERVED", 40)


def ink1(c):
    # a pen writing one line on a page
    outline(c, sd_box(236, 224, 92, 112, 4), BONE, VOID, 1.4)
    for i, y in enumerate((158, 188, 218)):
        over(c, aa(sd_box(226 - i * 6, y, 62 - i * 6, 2.2, 1)), DIM)
    over(c, aa(sd_segment(168, 286, 252, 286, 3.4)), RED)
    pen = sd_convex([(256, 282), (270, 242), (368, 128), (392, 148), (296, 262)])
    outline(c, pen, INK, RED, 2.4)
    over(c, aa(sd_convex([(256, 282), (270, 242), (296, 262)])), GOLD)
    words(c, "FIRST ENTRY")


BADGES = {
    "first_case": first_case,
    "first_win": first_win,
    "win_hand": win_hand,
    "win_zero": win_zero,
    "win_agent": win_agent,
    "win_cultist": win_cultist,
    "win_butler": win_butler,
    "survive10": survive10,
    "arrest1": arrest1,
    "ink1": ink1,
}


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    out = argv[0] if argv else os.path.join(k.ROOT, "art", "export", "badges")
    os.makedirs(out, exist_ok=True)
    k.ATLAS_DATA = k.load_atlas()
    for seed, (name, draw) in enumerate(BADGES.items()):
        canvas = disc(seed + 40, GOLD * 0.5 if name in ("win_agent", "win_zero") else RED * 0.8)
        draw(canvas)
        k.save(canvas, os.path.join(out, name + ".png"))
        print("badge", name)


if __name__ == "__main__":
    main()
