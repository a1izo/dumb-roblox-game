"""The Tokyo crowd's faces: calm, painted, one picture each (Shared/CrowdLooks.FACES). The head stretches a face decal sideways,
so everything is drawn narrow (faces.py has the same SQUASH).

Run (Blender's python):  python.exe art/scripts/crowd_faces.py [name...]   -> art/export/crowd/face_*.png (256 px)
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import suit_clothing as sc  # noqa: E402
from suit_clothing import Face  # noqa: E402

N, Q = 256, 0.62
OUT = os.path.normpath(os.path.join(sc.HERE, "..", "export", "crowd"))
INK, LIP, BLUSH, SHADOW = (30, 24, 26), (150, 84, 78), (214, 112, 100), (96, 58, 46)


def X(x):
    return (0.5 + (x - 0.5) * Q) * N


class Pic(Face):
    def __init__(self):
        super().__init__(N, N, np.array(SHADOW, float), 0.0)

    def lay(self, m, color, alpha=1.0):
        """Paint over what is there, keeping what is clear clear."""
        a = np.clip(m, 0, 1) * alpha
        out = a + self.a * (1 - a)
        self.rgb = (np.array(color, float) * a[..., None] + self.rgb * (self.a * (1 - a))[..., None]) / np.maximum(out, 1e-6)[..., None]
        self.a = out

    def oval(self, x, y, rx, ry, soft=1.2):
        d = np.hypot((self.x - X(x)) / (rx * Q * N), (self.y - y * N) / (ry * N))
        return np.clip((1 - d) * ry * N / soft + 0.5, 0, 1)

    def pen(self, pts, w0, w1=None, color=INK, alpha=1.0):
        """A stroke that goes from w0 to w1 thick."""
        w1 = w0 if w1 is None else w1
        n, m = len(pts) - 1, 0
        for k in range(n):
            a, b = pts[k], pts[k + 1]
            m = np.maximum(m, self.line([(X(a[0]), a[1] * N), (X(b[0]), b[1] * N)], (w0 + (w1 - w0) * (k + 0.5) / n) * N, 1.2))
        self.lay(m, color, alpha)


def arc(x0, y0, x1, y1, bend, n=14):
    return [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + bend * 4 * t * (1 - t)) for t in np.linspace(0, 1, n + 1)]


def eyes(f, y=0.46, rx=0.066, ry=0.062, lid=0.3, iris=(74, 48, 36), lash=0.0, tilt=0.0, line=0.02, look=0.0):
    for s in (-1, 1):
        cx = 0.5 + s * 0.152
        ball = f.oval(cx, y, rx, ry)
        top = y - ry + 2 * ry * lid  # the lid comes down over the ball
        slope = (f.x - X(cx)) / (Q * N) * -tilt * s * 1.0
        cut = np.clip((f.y - (top + slope) * N) / 1.2 + 0.5, 0, 1)
        f.lay(ball * cut, (240, 236, 230))
        disc = f.oval(cx + look, y + 0.006, rx * 0.66, ry * 0.92) * ball * cut
        f.lay(disc, iris)
        f.lay(f.oval(cx + look, y - 0.012, rx * 0.66, ry * 0.7) * disc, np.array(iris) * 0.45, 0.8)
        f.lay(f.oval(cx + look, y + 0.008, rx * 0.3, ry * 0.44) * disc, (16, 12, 14))
        f.lay(f.oval(cx + look - 0.018, y - 0.014, rx * 0.17, ry * 0.2) * ball * cut, (255, 255, 255))
        f.lay(ball * cut * np.clip(1 - (f.y - (top + slope) * N) / (0.03 * N), 0, 1), (60, 40, 40), 0.42)  # the lid's shadow
        a, b = cx - s * rx * 1.02, cx + s * rx * 1.16
        ya, yb = top + 0.012 + tilt * 0.03, top + 0.006 - tilt * 0.05
        f.pen(arc(a, ya + 0.012, b, yb + 0.006, -0.02), line * 0.8, line * 1.25)
        if lash:
            f.pen(arc(b - s * 0.004, yb + 0.004, b + s * 0.03 * lash, yb - 0.026 * lash, 0.003, 4), line * 1.0, line * 0.3)
        f.pen(arc(cx - s * rx * 0.5, y + ry * 1.05, cx + s * rx * 0.9, y + ry * 0.9, 0.01), 0.008, 0.008, SHADOW, 0.45)
        f.pen(arc(a, ya - 0.026, b, yb - 0.022, -0.014), 0.007, 0.007, SHADOW, 0.4)  # the fold over it


def brows(f, y=0.355, thick=0.026, thin=0.012, tilt=0.0, bend=-0.014, color=INK, alpha=0.92, half=0.078):
    for s in (-1, 1):
        cx = 0.5 + s * 0.156
        f.pen(arc(cx - s * half, y + tilt, cx + s * half * 1.1, y - tilt * 0.4, bend), thick, thin, color, alpha)


def nose(f, y=0.585, w=0.03, alpha=0.4):
    f.pen(arc(0.5 - w, y, 0.5 + w, y, 0.009), 0.01, 0.01, SHADOW, alpha)
    f.lay(f.oval(0.5 + w * 0.6, y - 0.045, 0.012, 0.045, 6), SHADOW, alpha * 0.32)


def mouth(f, y=0.7, half=0.066, bend=0.004, lip=None, width=0.0125):
    if lip is not None:
        f.lay(f.oval(0.5, y + 0.012, half * 0.74, 0.021, 2.5), lip, 0.62)
        f.lay(f.oval(0.5, y - 0.008, half * 0.66, 0.014, 2.5), lip, 0.5)
    f.pen(arc(0.5 - half, y, 0.5 + half, y, bend), width * 0.75, width * 0.75, (92, 44, 42))
    f.lay(f.oval(0.5, y + 0.045, half * 0.6, 0.01, 3), SHADOW, 0.22)


def blush(f, alpha=0.3):
    for s in (-1, 1):
        d = np.hypot((f.x - X(0.5 + s * 0.215)) / (0.062 * Q * N), (f.y - 0.6 * N) / (0.032 * N))
        f.lay(np.exp(-d ** 2), BLUSH, alpha)


def glasses(f, color=(36, 34, 40), rx=0.1, ry=0.078, y=0.462, w=0.013):
    for s in (-1, 1):
        cx = 0.5 + s * 0.152
        ring = np.clip(f.oval(cx, y, rx, ry) - f.oval(cx, y, rx - w * 1.5, ry - w), 0, 1)
        f.lay(f.oval(cx, y, rx, ry), (220, 230, 240), 0.1)
        f.lay(ring, color)
        f.pen([(cx + s * rx, y - 0.012), (cx + s * 0.36, y - 0.03)], w, w, color)
    f.pen(arc(0.5 - 0.054, y - 0.012, 0.5 + 0.054, y - 0.012, -0.012), w, w, color)


def mask(f, color=(226, 232, 236)):
    pts = [(0.27, 0.6), (0.5, 0.552), (0.73, 0.6), (0.715, 0.75), (0.62, 0.835), (0.5, 0.85), (0.38, 0.835), (0.285, 0.75)]
    shape = [(X(x), y * N) for x, y in pts]
    f.lay(f.mask([(x, y + 3) for x, y in shape], 5), SHADOW, 0.4)
    m = f.mask(shape, 1.4)
    f.lay(m, color)
    for y in (0.64, 0.7, 0.76):
        f.lay(m * f.line([(X(px), py * N) for px, py in arc(0.27, y + 0.01, 0.73, y + 0.01, -0.012)], 1.4), (120, 132, 144), 0.55)
    f.lay(m * np.clip(np.abs(f.x - N / 2) / (0.235 * Q * N), 0, 1) ** 3, (104, 116, 130), 0.4)
    f.pen(arc(0.36, 0.585, 0.64, 0.585, -0.03), 0.009, 0.009, (170, 178, 186))
    for s in (-1, 1):
        f.pen(arc(0.5 + s * 0.225, 0.61, 0.5 + s * 0.42, 0.52, 0.0, 4), 0.009, 0.009, (222, 228, 232))
        f.pen(arc(0.5 + s * 0.212, 0.75, 0.5 + s * 0.42, 0.66, 0.0, 4), 0.009, 0.009, (222, 228, 232))


def lines(f):
    """An older face."""
    for s in (-1, 1):
        f.pen(arc(0.5 + s * 0.075, 0.6, 0.5 + s * 0.105, 0.69, 0.0, 5), 0.009, 0.006, SHADOW, 0.5)
        f.pen(arc(0.5 + s * 0.1, 0.545, 0.5 + s * 0.2, 0.545, 0.012), 0.008, 0.006, SHADOW, 0.45)
    for y in (0.25, 0.285):
        f.pen(arc(0.4, y, 0.6, y, -0.008), 0.006, 0.006, SHADOW, 0.3)


def draw(name):
    f = Pic()
    woman = name.startswith("w")
    if woman:
        blush(f, 0.34)
    if name == "man1":
        eyes(f, lid=0.3), brows(f), nose(f), mouth(f)
    elif name == "man2":  # tired, end of the shift
        eyes(f, lid=0.46, tilt=-0.2), brows(f, y=0.365, tilt=-0.01, thick=0.022), nose(f), mouth(f, bend=-0.007)
    elif name == "man3":
        eyes(f, lid=0.3, ry=0.052), brows(f, thick=0.02), nose(f), mouth(f, half=0.055), glasses(f)
    elif name == "man4":
        eyes(f, lid=0.4, ry=0.05, iris=(66, 50, 44)), lines(f), brows(f, color=(74, 68, 68), thick=0.03), nose(f, w=0.036), mouth(f, bend=-0.004)
    elif name == "man5":
        eyes(f, lid=0.24, tilt=0.25, look=0.012), brows(f, y=0.36, tilt=0.014, thick=0.028), nose(f), mouth(f, bend=0.008, half=0.056)
    elif name == "manMask":
        eyes(f, lid=0.34), brows(f, thick=0.024), mask(f)
    elif name == "woman1":
        eyes(f, lid=0.2, ry=0.07, lash=1, line=0.022), brows(f, y=0.345, thick=0.015, thin=0.008, alpha=0.8), nose(f, w=0.02, alpha=0.3), mouth(f, half=0.048, bend=0.009, lip=(196, 92, 92))
    elif name == "woman2":
        eyes(f, lid=0.34, ry=0.064, lash=1.2, tilt=0.2, line=0.022), brows(f, y=0.352, thick=0.014, thin=0.008, tilt=0.006, alpha=0.8), nose(f, w=0.02, alpha=0.3), mouth(f, half=0.05, bend=0.003, lip=(168, 62, 70))
    elif name == "woman3":
        eyes(f, lid=0.24, ry=0.06, lash=0.8, line=0.02), brows(f, y=0.34, thick=0.014, thin=0.008, alpha=0.8), nose(f, w=0.02, alpha=0.3), mouth(f, half=0.046, bend=0.006, lip=(196, 98, 94)), glasses(f, (112, 74, 58), 0.104, 0.086)
    elif name == "woman4":  # her eyes on something across the street
        eyes(f, lid=0.26, ry=0.068, lash=1, line=0.022, look=-0.016, iris=(92, 62, 44)), brows(f, y=0.342, thick=0.015, thin=0.008, tilt=-0.006, alpha=0.8), nose(f, w=0.02, alpha=0.3), mouth(f, half=0.04, bend=0.012, lip=(204, 104, 98))
    elif name == "womanMask":
        eyes(f, lid=0.24, ry=0.068, lash=1.1, line=0.022), brows(f, y=0.345, thick=0.014, thin=0.008, alpha=0.8), mask(f, (238, 226, 228))
    return f


def main():
    os.makedirs(OUT, exist_ok=True)
    sc.W, sc.H, sc.OUT = N, N, OUT
    for name in sys.argv[1:] or ("man1", "man2", "man3", "man4", "man5", "manMask", "woman1", "woman2", "woman3", "woman4", "womanMask"):
        canvas = np.zeros((N, N, 4))
        f = draw(name)
        rgb, a = f.down()
        clear = a < 0.004  # (a clear pixel keeps the shadow's colour, so no dark or white edge comes with it)
        rgb[clear] = SHADOW
        canvas[..., :3], canvas[..., 3] = rgb, a * 255
        sc.save(canvas, "face_%s.png" % name)
        print(name, flush=True)


if __name__ == "__main__":
    main()
