"""Redraws the oldest effect sheets, which were flat cartoon shapes (2026-12-25), from the rendered ones.

    blender -b --factory-startup --python art/scripts/vfx/redraw.py -- <folder to write in>

Every picture keeps its name, its grid and how much of its cell it fills, so no effect that uses it needs new numbers; its average
brightness is the old one's too. Uploaded by hand and named in Vfx/Tex.luau (REMADE) until the next Fx import.
"""

import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.normpath(os.path.join(HERE, "..", "..", "export", "textures"))
# The pictures as they were, for their size and brightness, and the puff they were made from while it still had 64 frames: when run
# again, take these from commit a6af6d92 into a folder and name it in DG_VFX_OLD.
OLD = os.environ.get("DG_VFX_OLD", TEX)


def load(name, folder=TEX):
    img = bpy.data.images.load(os.path.join(folder, name + ".png"))
    img.colorspace_settings.name = "Non-Color"
    img.alpha_mode = "CHANNEL_PACKED"
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[::-1].copy()  # top row first


def save(out, name, a):
    h, w = a.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.colorspace_settings.name = "Non-Color"
    img.alpha_mode = "CHANNEL_PACKED"
    img.pixels.foreach_set(np.clip(a, 0, 1)[::-1].astype(np.float32).ravel())
    img.filepath_raw = os.path.join(out, name + ".png")
    img.file_format = "PNG"
    img.save()
    print("wrote", name, w, h)


def cells(a, grid):
    c = a.shape[0] // grid
    return [a[r * c : (r + 1) * c, k * c : (k + 1) * c] for r in range(grid) for k in range(grid)]


def sheet(frames, grid):
    return np.vstack([np.hstack(frames[r * grid : (r + 1) * grid]) for r in range(grid)])


def box(frames, cut=0.12):
    """The part of the cell all the frames together fill: cx, cy, longest side (shares of the cell)."""
    m = np.max([f[..., 3] for f in frames], axis=0) > cut
    ys, xs = np.where(m)
    n = m.shape[0]
    return (xs.min() + xs.max() + 1) / 2 / n, (ys.min() + ys.max() + 1) / 2 / n, max(np.ptp(xs), np.ptp(ys)) / n


def place(src, size, src_box, to_box, angle=0.0):
    """`src` drawn into a cell of `size` so that src_box lands on to_box (4 samples a pixel, premultiplied)."""
    n = src.shape[0]
    p = src.copy()
    p[..., :3] *= p[..., 3:]
    w = size
    total = np.zeros((size, w, 4), np.float32)
    ca, sa = np.cos(angle), np.sin(angle)
    k = src_box[2] / to_box[2]
    for oy in (0.25, 0.75):
        for ox in (0.25, 0.75):
            y, x = np.mgrid[0:size, 0:w].astype(np.float32)
            u = (x + ox) / size - to_box[0]
            v = (y + oy) / size - to_box[1]
            sx = ((u * ca - v * sa) * k + src_box[0]) * n - 0.5
            sy = ((u * sa + v * ca) * k + src_box[1]) * n - 0.5
            x0, y0 = np.floor(sx).astype(int), np.floor(sy).astype(int)
            fx, fy = (sx - x0)[..., None], (sy - y0)[..., None]

            def at(yy, xx):
                ok = (yy >= 0) & (yy < n) & (xx >= 0) & (xx < n)
                return p[np.clip(yy, 0, n - 1), np.clip(xx, 0, n - 1)] * ok[..., None]

            total += (at(y0, x0) * (1 - fx) + at(y0, x0 + 1) * fx) * (1 - fy)
            total += (at(y0 + 1, x0) * (1 - fx) + at(y0 + 1, x0 + 1) * fx) * fy
    total /= 4
    a = total[..., 3:]
    total[..., :3] = np.where(a > 1e-4, total[..., :3] / np.maximum(a, 1e-4), 0)
    return total


def grey(a):
    return a[..., :3].mean(axis=2)


def mean(a):
    w = a[..., 3]
    return float((grey(a) * w).sum() / max(w.sum(), 1e-6))


def bright(a, want):
    """Grey, its light and dark kept, moved to the average `want`; the colour runs on under the clear parts (no dark rims)."""
    g = grey(a)
    m = mean(a)
    gain = want / max(m, 1e-3)
    g = np.where(g * gain > 0.9, 0.9 + (1 - np.exp(-(g * gain - 0.9) * 4)) * 0.1, g * gain)
    out = np.empty_like(a)
    edge = a[..., 3] < 0.02
    g = np.where(edge, want, g)
    out[..., :3] = g[..., None]
    out[..., 3] = a[..., 3]
    return out


def fade(a, share):
    a = a.copy()
    a[..., 3] *= share
    return a


def dust():
    old = cells(load("VfxDust", OLD), 4)
    src = cells(load("VfxSmokePuff", OLD), 8)
    pick = [int(round(v)) for v in np.linspace(21, 57, 16)]
    fr = [src[i] for i in pick]
    b, t = box(fr), box(old)
    return bright(sheet([place(f, 256, b, t) for f in fr], 4), 0.84)


def smoke():
    old = cells(load("VfxSmoke", OLD), 8)
    src = cells(load("VfxSmokePuff", OLD), 8)
    b, t = box(src), box(old, 0.06)
    t = (0.5, 0.5, min(0.86, t[2] * 1.06))
    # as thick as the old one was at each moment, a little firmer: it is laid in many layers
    strong = [float(np.percentile(f[..., 3][f[..., 3] > 0.03], 80)) if (f[..., 3] > 0.03).any() else 0.0 for f in old]
    fr = []
    for i in range(64):
        j = int(round(15 + 41 * (i / 63) ** 0.95))
        fr.append(fade(place(src[j], 128, b, t), min(1.0, strong[i] * 1.15)))
    return bright(sheet(fr, 8), mean(load("VfxSmoke", OLD)))


def chunk():
    old = cells(load("VfxChunk", OLD), 2)
    src = cells(load("VfxShards"), 4)
    out = []
    for f, i in zip(old, (0, 5, 10, 13)):
        out.append(place(src[i], 256, box([src[i]]), box([f])))
    return bright(sheet(out, 2), 0.72)


def ash():
    old = cells(load("VfxAsh", OLD), 4)
    src = cells(load("VfxAshFlakes"), 4)
    return bright(sheet([place(f, 128, box(src), box(old)) for f in src], 4), max(0.55, mean(load("VfxAsh", OLD))))


def feather():
    """A flight feather, quill down: fine barbs that lie along the shaft, a few splits in the vane, down at its foot."""
    h, w = 1536, 768
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    y = (y + 0.5) / h
    x = ((x + 0.5) / w - 0.5) * 0.5  # in the height's units
    shaft = 0.035 * np.sin((y - 0.1) * 2.6) - 0.012
    side = x - shaft
    t = np.clip((y - 0.025) / 0.8, 0, 1)
    full = np.sin(np.pi * t**0.62) ** 0.55
    left = side < 0
    half = np.where(left, 0.135, 0.092) * full
    s = np.abs(side)
    # a barb leaves the shaft and climbs: this number is the same all along one barb
    barb = y + s * np.where(left, 1.15, 1.45) - s * s * 1.6
    rng = np.random.default_rng(8)
    one = rng.random(4096).astype(np.float32)
    k = np.where(left, 0, 2048) + np.clip(barb * 260, 0, 2000)
    i = k.astype(int)
    f = k - i
    fine = one[i] * (1 - f) + one[i + 1] * f
    k2 = np.where(left, 0, 2048) + np.clip(barb * 38, 0, 2000)
    i2 = k2.astype(int)
    f2 = k2 - i2
    f2 = f2 * f2 * (3 - 2 * f2)
    lock = one[i2 + 700] * (1 - f2) + one[i2 + 701] * f2
    edge = half * (0.93 + 0.05 * fine + 0.09 * (lock - 0.5))
    a = np.clip((edge - s) / 0.004, 0, 1)
    for at, on_left, wide, deep in ((0.34, True, 0.007, 0.35), (0.55, False, 0.008, 0.25), (0.69, True, 0.01, 0.2), (0.86, True, 0.009, 0.3)):
        r = np.clip((s / np.maximum(half, 1e-3) - deep) / (1 - deep), 0, 1)
        cut = np.exp(-(((barb - at) / (wide * r + 1e-4)) ** 2)) * (left == on_left) * (r > 0)
        a *= 1 - np.clip(cut * 1.4, 0, 1)
    g = 0.78 + 0.2 * (fine - 0.5) + 0.18 * (lock - 0.5) - 0.2 * (s / np.maximum(half, 1e-3)) ** 2 * (~left) + 0.05 * left
    g -= 0.16 * np.exp(-((s / 0.012) ** 2))
    # down at the foot: loose, thin
    down = np.clip((y - 0.72) / 0.1, 0, 1)
    a *= 1 - down * (0.25 + 0.65 * (fine < 0.5))
    q = np.clip((0.0022 + 0.0062 * np.clip(y, 0, 1) - np.abs(side)) / 0.0022, 0, 1) * (y > 0.05) * (y < 0.985)
    g = g * (1 - q) + (0.97 - 0.25 * np.clip(side / 0.008, 0, 1)) * q
    a = np.maximum(a, q)
    out = np.empty((h, w, 4), np.float32)
    out[..., :3] = np.clip(g, 0, 1)[..., None]
    out[..., 3] = a
    # drawn three times as fine and brought down, so the edges are smooth
    p = out.copy()
    p[..., :3] *= p[..., 3:]
    p = p.reshape(h // 3, 3, w // 3, 3, 4).mean(axis=(1, 3))
    al = p[..., 3:]
    p[..., :3] = np.where(al > 1e-4, p[..., :3] / np.maximum(al, 1e-4), 0.78)
    return p


def fbm(h, w, seed, base=6, octaves=5):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        n = base * 2**o
        g = rng.random((n + 2, n + 2)).astype(np.float32)
        y = np.linspace(0, n, h, endpoint=False)
        x = np.linspace(0, n, w, endpoint=False)
        yi, xi = y.astype(int), x.astype(int)
        fy, fx = (y - yi)[:, None], (x - xi)[None, :]
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        a = g[np.ix_(yi, xi)] * (1 - fx) + g[np.ix_(yi, xi + 1)] * fx
        b = g[np.ix_(yi + 1, xi)] * (1 - fx) + g[np.ix_(yi + 1, xi + 1)] * fx
        out += amp * (a * (1 - fy) + b * fy)
        tot += amp
        amp *= 0.55
    return out / tot


def rays(n, seed, count, reach, thick, core, soft):
    """Uneven rays of light out of a small heart: no two alike, thin at the tip, so it never reads as a drawn star."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    x = (x + 0.5) / n * 2 - 1
    y = (y + 0.5) / n * 2 - 1
    r = np.hypot(x, y) + 1e-6
    out = np.zeros((n, n), np.float32)
    ang = np.arange(count) / count * 2 * np.pi + rng.normal(0, 0.55 * np.pi / count, count)
    length = reach * np.clip(rng.gamma(4, 0.16, count), 0.3, 1.0)
    length[rng.integers(0, count, 3)] = reach
    for a, l in zip(ang, length):
        ca, sa = np.cos(a), np.sin(a)
        along = x * ca + y * sa
        side = np.abs(-x * sa + y * ca)
        t = np.clip(along / l, 0, 1)
        w = thick * (0.5 + l) * (1 - t) ** 1.2 + 0.0015
        ray = np.exp(-((side / w) ** 2)) * (along > 0) * (1 - t) ** soft
        out = 1 - (1 - out) * (1 - np.clip(ray * (0.55 + 0.45 * rng.random()), 0, 1))
    heart = np.exp(-((r / core) ** 2)) + 0.28 * np.exp(-((r / (core * 3)) ** 2))
    out = 1 - (1 - out) * (1 - np.clip(heart, 0, 1))
    return out * np.clip((0.985 - r) / 0.06, 0, 1)


def light(a):
    out = np.ones(a.shape + (4,), np.float32)
    out[..., 3] = a
    return out


def burst():
    return light(rays(1024, 11, 46, 0.95, 0.024, 0.15, 0.7))


def impact_c():
    old = cells(load("VfxImpactC", OLD), 4)
    fr = []
    for i, f in enumerate(old):
        m = f[..., 3]
        if not (m > 0.03).any():
            fr.append(light(np.zeros((256, 256), np.float32)))
            continue
        reach = min(0.95, box([f], 0.05)[2] * 1.06)
        t = i / 15
        a = rays(256, 23, 21, reach, 0.05 * (1 - 0.6 * t), 0.2 * reach * (1 - 0.75 * t), 0.9)
        # it breaks up as it goes, as the old one thinned
        gone = np.clip((fbm(256, 256, 5) - (t - 0.35) * 0.9) * 5, 0, 1) if t > 0.35 else 1
        fr.append(light(a * gone * float(np.percentile(m[m > 0.03], 95))))
    return sheet(fr, 4)


def moth():
    n = 384
    fine = fbm(n, n, 31, 24, 4)
    broad = fbm(n, n, 32, 5, 4)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    x = (x + 0.5) / n * 2 - 1
    y = (y + 0.5) / n * 2 - 1
    out = []
    for open_ in (1.0, 0.66, 0.3, 0.66):  # as the old four: open, half, nearly shut, half
        ax = np.abs(x) / open_
        g = np.full((n, n), 0.7, np.float32)
        alpha = np.zeros((n, n), np.float32)

        def wing(cx, cy, tilt, long, wide, taper, dark):
            nonlocal g, alpha
            u = (ax - cx) * np.cos(tilt) + (y - cy) * np.sin(tilt)
            v = -(ax - cx) * np.sin(tilt) + (y - cy) * np.cos(tilt)
            t = np.clip(u / long, 0, 1)
            half = wide * np.sin(np.pi * np.clip(t, 0, 1) ** taper) ** 0.62
            scallop = 0.018 * np.sin(t * 34) * (t > 0.45)
            d = np.minimum(half + scallop - np.abs(v), np.minimum(u, long - u))
            a = np.clip(d / 0.012, 0, 1) * (u > 0) * (u < long)
            # veins fan from the root; bands run across; the rim is darker and furred
            fan = np.arctan2(v, u + 0.05)
            vein = np.exp(-((np.abs(((fan * 7.5) % 1) - 0.5) / 0.06) ** 2)) * (t > 0.08)
            band = 0.5 + 0.5 * np.sin(t * 15 + 3.5 * broad + np.abs(v) * 5)
            c = 0.62 + 0.2 * band + 0.24 * (fine - 0.5) - 0.17 * vein
            c -= 0.26 * np.exp(-(d / 0.045) ** 2)
            sp = np.hypot(u - long * 0.6, v + wide * 0.08)
            c = np.where(sp < 0.075, 0.2 + 0.2 * fine, c)
            c = np.where(sp < 0.036, 0.93, c)
            c += 0.12 * np.exp(-((sp - 0.088) / 0.014) ** 2)
            c -= dark
            g = g * (1 - a) + c * a
            alpha = np.maximum(alpha, a)

        wing(0.03, 0.02, 0.62, 0.62, 0.23, 0.78, 0.07)  # hind wing, under
        wing(0.03, -0.1, -0.36, 0.95, 0.25, 1.35, 0.0)  # fore wing
        # the furred body
        top, foot = -0.27, 0.34
        t = np.clip((y - top) / (foot - top), 0, 1)
        half = 0.088 * np.sin(np.pi * np.clip(t * 0.86 + 0.13, 0, 1)) ** 0.7 * (1 - 0.35 * t)
        d = half * (0.9 + 0.35 * fine) - np.abs(x)
        a = np.clip(d / 0.016, 0, 1) * (y > top) * (y < foot)
        seg = 0.5 + 0.5 * np.sin(t * 46)
        c = 0.74 - 0.24 * (np.abs(x) / np.maximum(half, 0.01)) - 0.15 * seg * (t > 0.42) + 0.42 * (fine - 0.5)
        g = g * (1 - a) + c * a
        alpha = np.maximum(alpha, a)
        # feathered feelers
        s = np.clip((-0.25 - y) / 0.27, 0, 1)
        line = 0.03 + 0.17 * s**1.4
        a = np.clip((0.007 + 0.02 * np.sin(np.pi * s) * (0.5 + 0.5 * np.sin(y * 210)) - np.abs(np.abs(x) - line)) / 0.008, 0, 1)
        a *= (y < -0.25) & (y > -0.52)
        g = g * (1 - a) + 0.62 * a
        alpha = np.maximum(alpha, a)
        f = np.empty((n, n, 4), np.float32)
        f[..., :3] = np.clip(g, 0.05, 1)[..., None]
        f[..., 3] = alpha
        out.append(place(f, 256, (0.5, 0.5, 1), (0.5, 0.5, 0.94)))
    a = sheet(out, 2)
    return a


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :]
    out = os.path.abspath(argv[0])
    want = argv[1:]
    os.makedirs(out, exist_ok=True)
    for name, fn in (
        ("VfxDust", dust),
        ("VfxSmoke", smoke),
        ("VfxChunk", chunk),
        ("VfxAsh", ash),
        ("VfxFeather", feather),
        ("VfxMoth", moth),
        ("VfxBurst", burst),
        ("VfxImpactC", impact_c),
    ):
        if not want or name in want:
            save(out, name, fn())


main()
