"""The match suit painted on the body (a classic Roblox shirt and trousers, 585 x 559): Shared/Suit wears them.

Why painted (2026-12-22, the owner: "fix the suit that the players wear in game"): the cloth shells of props_gameplay.py came
out one black block in the game's night light, half again as wide as the body, with the avatar's own body meshes poking
out of the hands. Paint sits on the body itself and carries its own light and shade, so lapels, pockets, sleeves, creases
and shoes read in the dark.

Run (Blender's python, it has numpy):  python.exe art/scripts/suit_clothing.py   -> art/export/suit/shirt.png, trousers.png
Upload both with Studio's upload_image and put the ids in Suit.CLOTHES (src/shared/Suit.luau).
"""
import os
import struct
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "export", "suit")
W, H, S = 585, 559, 4  # (drawn S times larger, then averaged down)
WOOL = np.array([84, 86, 98], float)
TROUSER = np.array([74, 76, 87], float)
SHIRT = np.array([226, 224, 220], float)
LEATHER = np.array([104, 74, 62], float)
rng = np.random.default_rng(4)

TORSO = dict(front=(231, 74, 128, 128), back=(427, 74, 128, 128), right=(165, 74, 64, 128), left=(361, 74, 64, 128),
             top=(231, 8, 128, 64), bottom=(231, 204, 128, 64))
LIMBS = (dict(side=(19, 355), back=(85, 355), inner=(151, 355), front=(217, 355), top=(217, 289), bottom=(217, 485)),
         dict(front=(308, 355), inner=(374, 355), back=(440, 355), side=(506, 355), top=(308, 289), bottom=(308, 485)))


class Face:
    """One face of a body part, drawn in its own pixels (64 to a stud), S times larger."""

    def __init__(self, w, h, color, alpha=1.0):
        self.w, self.h = w, h
        self.y, self.x = np.mgrid[0:h * S, 0:w * S].astype(float)
        self.x = (self.x + 0.5) / S
        self.y = (self.y + 0.5) / S
        self.rgb = np.ones((h * S, w * S, 3)) * color
        self.a = np.ones((h * S, w * S)) * alpha

    def mask(self, pts, soft=0.35):
        """1 inside a polygon, falling to 0 over `soft` pixels."""
        pts = [np.array(p, float) for p in pts]
        inside = np.zeros_like(self.x, bool)
        dist = np.full_like(self.x, 1e9)
        for p, q in zip(pts, pts[1:] + pts[:1]):
            d = q - p
            t = np.clip(((self.x - p[0]) * d[0] + (self.y - p[1]) * d[1]) / max(1e-9, d @ d), 0, 1)
            dist = np.minimum(dist, np.hypot(self.x - p[0] - t * d[0], self.y - p[1] - t * d[1]))
            if abs(q[1] - p[1]) > 1e-9:
                hit = ((p[1] > self.y) != (q[1] > self.y)) & (self.x < d[0] * (self.y - p[1]) / d[1] + p[0])
                inside ^= hit
        return np.clip(0.5 + np.where(inside, dist, -dist) / soft, 0, 1)

    def line(self, pts, width, soft=0.5):
        m = np.zeros_like(self.x)
        for p, q in zip(pts, pts[1:]):
            p, q = np.array(p, float), np.array(q, float)
            d = q - p
            t = np.clip(((self.x - p[0]) * d[0] + (self.y - p[1]) * d[1]) / max(1e-9, d @ d), 0, 1)
            m = np.maximum(m, np.clip((width / 2 + soft / 2 - np.hypot(self.x - p[0] - t * d[0], self.y - p[1] - t * d[1])) / soft, 0, 1))
        return m

    def blob(self, cx, cy, rx, ry, turn=0.0):
        c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
        u = (self.x - cx) * c + (self.y - cy) * s
        v = -(self.x - cx) * s + (self.y - cy) * c
        return np.exp(-((u / rx) ** 2 + (v / ry) ** 2))

    def shade(self, m, k):
        """Multiplies by k where m is 1."""
        self.rgb *= (1 + (k - 1) * m)[..., None]

    def paint(self, m, color, alpha=None):
        self.rgb = self.rgb * (1 - m[..., None]) + np.array(color, float) * m[..., None]
        if alpha is not None:
            self.a = self.a * (1 - m) + alpha * m

    def weave(self, amount=0.05):
        n = rng.normal(0, 1, (self.h * 2, self.w * 2))
        n = np.kron(n, np.ones((S // 2, S // 2)))
        herring = np.sin((self.x + np.abs((self.y % 8) - 4)) * 2.1)
        self.rgb *= (1 + amount * (0.35 * n + 0.45 * herring))[..., None]

    def down(self):
        a = self.a.reshape(self.h, S, self.w, S).mean((1, 3))
        rgb = (self.rgb * self.a[..., None]).reshape(self.h, S, self.w, S, 3).mean((1, 3)) / np.maximum(a, 1e-6)[..., None]
        return np.clip(rgb, 0, 255), a


def body_shade(f, edge=0.72, foot=0.84):
    """Light from above, falling to the sides: what makes a flat face look round."""
    u = np.abs(f.x / f.w - 0.5) * 2
    f.shade(np.clip((u - 0.55) / 0.45, 0, 1) ** 1.5, edge)
    f.shade(np.clip(f.y / f.h, 0, 1), foot)
    f.shade(np.clip(1 - f.y / (f.h * 0.22), 0, 1), 1.16)


def torso_front():
    f = Face(128, 128, WOOL)
    f.weave()
    body_shade(f)
    for sx in (-1, 1):  # the waist drawn in, and the pull of the button
        f.shade(f.blob(64 + sx * 58, 78, 12, 26), 0.66)
        f.shade(f.blob(64 + sx * 26, 72, 24, 2.6, sx * -24), 0.86)
        f.shade(f.blob(64 + sx * 30, 67, 22, 3.4, sx * -26), 1.1)
        f.shade(f.blob(64 + sx * 34, 18, 18, 14), 1.14)
    f.paint(f.mask([(40, -2), (88, -2), (64, 76)]), SHIRT)
    f.shade(f.mask([(40, -2), (88, -2), (64, 76)]) * (np.clip(np.abs(f.x - 64) / np.maximum(1, 24 * (1 - f.y / 76)), 0, 1) ** 4), 0.62)
    for y in (22, 38):  # (the shirt's placket, mostly under the tie)
        f.shade(f.line([(64, y), (64, y + 1)], 2.2), 0.7)
    for sx in (-1, 1):
        X = lambda x: 64 + sx * x
        point = [(X(2), -2), (X(21), -2), (X(13), 17), (X(3), 4)]
        f.shade(f.mask([(x + sx * 0.5, y + 2) for x, y in point], 2.5), 0.7)
        f.paint(f.mask(point), SHIRT * 1.06)
        # the lapel: its shadow on the jacket first, then the cloth, lighter, with a lit edge
        lapel = [(X(21), -2), (X(43), -2), (X(47), 13), (X(36), 20), (X(43), 25), (X(3), 80), (X(-1), 76), (X(13), 40)]
        f.shade(f.mask([(x + sx * 2.4, y + 2.6) for x, y in lapel], 4.0), 0.56)
        m = f.mask(lapel)
        f.paint(m, WOOL * 1.2)
        f.shade(m * np.clip(f.y / 80, 0, 1), 0.86)
        f.shade(f.line([(X(47), 13), (X(36), 20)], 1.3), 0.5)
        f.shade(f.line([(X(43), 25), (X(3), 80)], 1.1), 1.4)
        f.shade(f.line([(X(21), 0), (X(13), 40), (X(0), 75)], 1.2), 0.6)
        # the hip pocket: a flap with a lit top edge and a shadow under it
        flap = [(X(20), 92), (X(50), 90), (X(51), 100), (X(20), 102)]
        f.shade(f.mask([(x, y + 2) for x, y in flap], 2.5), 0.66)
        f.shade(f.mask(flap), 1.12)
        f.shade(f.line([(X(20), 92), (X(50), 90)], 1.2), 0.55)
    # closed on two buttons, the fronts cut away under them
    f.shade(f.line([(64.5, 77), (66, 100), (74, 128)], 1.6), 0.45)
    f.shade(f.line([(66, 77), (67.6, 100), (76, 128)], 1.2), 1.22)
    for y in (83, 99):
        f.shade(f.blob(61.2, y + 1.2, 4.0, 4.0), 0.6)
        f.paint(np.clip(3.0 - np.hypot(f.x - 60.5, f.y - y), 0, 1), (38, 34, 34))
        f.shade(f.blob(59.7, y - 0.9, 1.2, 1.0), 2.2)
    # the breast pocket with a folded white square
    f.paint(f.mask([(85, 38), (90, 31), (94, 36), (99, 30), (103, 37), (103, 41), (85, 42)]), SHIRT * 0.98)
    welt = [(83, 40.5), (105, 37.5), (105, 43), (83, 46)]
    f.shade(f.mask([(x, y + 1.6) for x, y in welt], 2), 0.68)
    f.paint(f.mask(welt), WOOL * 1.16)
    f.shade(np.clip((f.y - 124) / 4, 0, 1), 0.6)
    return f


def torso_back():
    f = Face(128, 128, WOOL)
    f.weave()
    body_shade(f)
    for sx in (-1, 1):
        f.shade(f.blob(64 + sx * 28, 32, 20, 22), 1.15)  # the shoulder blades
        f.shade(f.blob(64 + sx * 56, 80, 14, 26), 0.68)
        f.shade(f.blob(64 + sx * 22, 74, 26, 2.8, sx * 14), 0.86)
        f.shade(f.line([(64 + sx * 40, 0), (64 + sx * 46, 60), (64 + sx * 44, 128)], 1.0), 0.72)
    f.shade(f.line([(64, 10), (64, 100)], 1.3), 0.6)
    f.shade(f.line([(65.4, 10), (65.4, 100)], 1.0), 1.14)
    f.shade(f.mask([(63, 100), (66.5, 100), (69, 128), (62.5, 128)]), 0.42)  # the vent
    f.shade(f.mask([(38, 9), (90, 9), (84, 12.5), (44, 12.5)], 2.5), 0.6)
    f.paint(f.mask([(40, -2), (88, -2), (91, 9), (37, 9)]), WOOL * 1.18)  # the collar turned down
    f.paint(f.mask([(43, -2), (85, -2), (84, 2), (44, 2)]), SHIRT * 0.95)
    f.shade(np.clip((f.y - 124) / 4, 0, 1), 0.6)
    return f


def torso_side():
    f = Face(64, 128, WOOL * 0.86)
    f.weave()
    f.shade(np.clip(f.y / 128, 0, 1), 0.8)
    f.shade(f.blob(32, 80, 26, 26), 0.8)
    f.shade(f.line([(34, 0), (32, 128)], 1.2), 0.66)
    f.shade(np.clip((f.y - 124) / 4, 0, 1), 0.6)
    return f


def torso_top():
    f = Face(128, 64, WOOL * 1.12)
    f.weave()
    f.shade(f.line([(36, 34), (0, 38)], 1.2), 0.7)
    f.shade(f.line([(92, 34), (128, 38)], 1.2), 0.7)
    r = np.hypot((f.x - 64) / 26, (f.y - 34) / 24)
    f.paint(np.clip((1.12 - r) * 14, 0, 1), WOOL * 1.24)
    f.paint(np.clip((0.86 - r) * 14, 0, 1), SHIRT)
    f.paint(np.clip((0.6 - r) * 14, 0, 1), SHIRT * 0.55)
    return f


def sleeve(kind):
    f = Face(64, 128, WOOL * (0.9 if kind == "inner" else 1.0))
    f.weave()
    body_shade(f, 0.76, 0.82)
    f.shade(f.blob(32, 3, 40, 5), 1.18)
    f.shade(f.line([(-2, 9), (32, 13), (66, 9)], 1.4), 0.62)  # the shoulder's seam
    f.shade(f.line([(-2, 11), (32, 15), (66, 11)], 1.2), 1.16)
    for k, (y, turn, w) in enumerate(((52, 12, 26), (60, -8, 30), (69, 10, 22), (96, -7, 24))):  # folds at the elbow, one over the cuff
        cx = 32 + (-6, 8, -4, 5)[k]
        f.shade(f.blob(cx, y, w, 2.4, turn), 0.76)
        f.shade(f.blob(cx, y - 4, w, 2.4, turn), 1.13)
    if kind in ("side", "inner"):
        f.shade(f.line([(33, 14), (31, 104)], 1.0), 0.78)
    if kind == "back":
        for y in (88, 94, 100):  # the cuff's buttons
            f.shade(f.blob(47, y + 0.8, 2.6, 2.4), 0.6)
            f.paint(np.clip(2.1 - np.hypot(f.x - 46.6, f.y - y), 0, 1), (40, 36, 36))
    f.shade(np.clip((f.y - 100) / 3, 0, 1) * (f.y < 104), 1.14)
    # the shirt's cuff, then the hand: the body's own skin, a few soft lines on it for the fingers
    f.paint((f.y >= 104).astype(float), SHIRT)
    f.shade(np.clip(1 - np.abs(f.y - 104) / 2.2, 0, 1) * (f.y >= 104), 0.5)
    f.shade(np.clip((f.y - 108) / 4, 0, 1) * (f.y < 112), 0.84)
    hand = f.y >= 111.5
    f.rgb[hand] = (70, 40, 34)
    f.a[hand] = 0.0
    f.a = np.where(hand, 0.42 * np.clip(1 - (f.y - 111.5) / 3.5, 0, 1), f.a)  # the cuff's shadow on the skin
    if kind in ("side", "inner"):
        for x in (17, 32, 47):
            f.a = np.maximum(f.a, 0.34 * f.line([(x, 119), (x, 129)], 1.3) * hand)
    elif kind == "front":
        f.a = np.maximum(f.a, 0.3 * f.line([(40, 114), (36, 124), (37, 129)], 1.3) * hand)
    return f


def leg(kind):
    f = Face(64, 128, TROUSER * (0.88 if kind == "inner" else 1.0))
    f.weave()
    body_shade(f, 0.74, 0.86)
    f.shade(np.clip(1 - f.y / 7, 0, 1), 0.55)  # the jacket's shadow
    if kind in ("front", "back"):  # the pressed crease
        f.shade(f.line([(32, 4), (32, 106)], 1.4), 1.34)
        f.shade(f.line([(34, 4), (34, 106)], 2.0), 0.76)
    else:
        f.shade(f.line([(32, 0), (32, 108)], 1.0), 0.74)
        if kind == "side":
            f.shade(f.line([(24, 8), (34, 28)], 1.4), 0.6)  # the pocket's mouth
    for k, (y, turn, w) in enumerate(((56, 9, 24), (63, -8, 26), (96, 8, 26), (102, -7, 28))):
        cx = 32 + (-5, 6, 7, -5)[k]
        f.shade(f.blob(cx, y, w, 2.3, turn), 0.78)
        f.shade(f.blob(cx, y - 3.8, w, 2.3, turn), 1.12)
    # the hem breaking on the shoe
    hem = 108 + (2.0 * np.cos((f.x - 32) / 32 * np.pi) if kind == "front" else 0.0)
    f.shade(np.clip(1 - np.abs(f.y - (hem - 2.4)) / 1.0, 0, 1), 0.72)
    shoe = f.y >= hem
    f.paint(shoe.astype(float), LEATHER)
    f.shade(shoe * np.clip(1 - (f.y - hem) / 4, 0, 1), 0.42)
    if kind == "front":
        f.shade(f.blob(24, 118, 10, 3.4) * shoe, 2.0)  # the toe's shine
        f.shade(f.line([(4, 117), (32, 113.4), (60, 117)], 1.1) * shoe, 0.5)  # the toe cap
        for y in (111.4,):
            f.shade(f.line([(26, y), (38, y)], 1.0) * shoe, 1.9)
    else:
        f.shade(f.blob(30, 116.5, 18, 2.4) * shoe, 1.6)
        f.shade(f.line([(0, 113.5), (64, 112.5)], 0.9) * shoe, 0.6)
    f.paint((f.y >= 123.5).astype(float), (30, 25, 25))
    f.shade(f.line([(0, 123.6), (64, 123.6)], 1.0), 1.9)
    return f


def flat(w, h, color, alpha=1.0, edge=0.8):
    f = Face(w, h, color, alpha)
    f.weave()
    f.shade(np.clip(np.maximum(np.abs(f.x / w - 0.5), np.abs(f.y / h - 0.5)) * 2 - 0.6, 0, 1), edge)
    return f


def put(canvas, face, x, y):
    rgb, a = face.down()
    canvas[y:y + face.h, x:x + face.w, :3] = rgb
    canvas[y:y + face.h, x:x + face.w, 3] = a * 255


def save(canvas, name):
    os.makedirs(OUT, exist_ok=True)
    px = np.clip(np.round(canvas), 0, 255).astype(np.uint8)
    raw = b"".join(b"\0" + px[r].tobytes() for r in range(H))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    with open(os.path.join(OUT, name), "wb") as out:
        out.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0))
                  + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    shirt = np.zeros((H, W, 4))
    pants = np.zeros((H, W, 4))
    for canvas in (shirt,):
        for name, face in (("front", torso_front()), ("back", torso_back()), ("right", torso_side()), ("left", torso_side()),
                           ("top", torso_top()), ("bottom", flat(128, 64, WOOL * 0.5))):
            put(canvas, face, *TORSO[name][:2])
    for limb in LIMBS:
        for kind in ("front", "back", "side", "inner"):
            put(shirt, sleeve(kind), *limb[kind])
            put(pants, leg(kind), *limb[kind])
        put(shirt, flat(64, 64, WOOL * 1.14), *limb["top"])
        put(pants, flat(64, 64, TROUSER * 0.6), *limb["top"])
        put(pants, flat(64, 64, (40, 34, 33)), *limb["bottom"])
        # (the hand's end stays the body's own skin)
    # the trousers' waist under the jacket (hidden by the shirt's torso, there for a body without it)
    for name in ("front", "back", "right", "left", "bottom"):
        x, y, w, h = TORSO[name]
        put(pants, flat(w, h, TROUSER * 0.8), x, y)
    save(shirt, "shirt.png")
    save(pants, "trousers.png")


if __name__ == "__main__":
    main()
