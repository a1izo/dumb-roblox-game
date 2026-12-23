"""The scene deaths' skies, drawn (no photographs): the six faces Roblox's Sky takes for each, written to
art/export/textures/SkyScene<Name><Face>.png and carried into Roblox on quads in the Scenes venue's FBX (its TEXTURES),
like the maps' skies (skies.py). SceneDeaths shows them through LightingPresets.scenes (World/LightingController).

    Mist     A true patriot: a pale overcast morning, the sun a soft glow through the mist at the upper left
    Dusk     Let's dance!: a desert dusk, gold at the horizon, brown-grey above, long streaks of cloud
    Ember    and I.. am..: a battlefield's orange dusk under drifting smoke
    Requiem  This is... requiem: the star void, violet with magenta and green nebulae, dense white stars
    God      A GOD.. IS NOT... AFRAID OF...: a purple sky of stars and nebulae, magenta and cyan
    Night    Dead by selection: a clear night over a city: deep blue, the Milky Way across it high ahead, thick with
             stars, a faint warm glow along the horizon
    Storm    Struck by lightning, A broken heart: low torn cloud at night, a pale seam along the horizon
    Clear    Struck by lightning: just after a storm, blue overhead, its bank of cloud going off to the south (+z), gold where
             the sun is coming in from the north (-z)
    Void     Their time ran out: a grey fog all round

    blender -b --factory-startup --python art/scripts/scene_skies.py [-- Mist Dusk ...]

Faces keep skies.py's names (the way its camera looks), but Roblox shows SkyboxLf toward +X and SkyboxRt toward -X:
World/LightingController swaps the two for every sky (seen 2026-11-08 as a seam down the nebula, and checked on the
maps' skies the same night: their cloud bands met only with the swap).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import common  # noqa: E402
import skies  # noqa: E402
from maps import scanlib  # noqa: E402

# Where each sky's sun stands (a direction toward it; LightingPresets.scenes aims Roblox's sun the same way).
SUNS = {
    "Mist": (0.5, 0.26, 0.83),
    "Dusk": (0.55, 0.16, 0.82),
    "Ember": (-0.28, 0.10, -0.95),
    "Clear": (0.55, 0.42, -0.72),
}


def _unit(v):
    v = np.asarray(v, dtype=np.float64)
    return v / np.linalg.norm(v)


def directions(forward, up, size):
    forward, up = np.array(forward, dtype=np.float64), np.array(up, dtype=np.float64)
    right = np.cross(forward, up)
    y, x = (np.mgrid[0:size, 0:size] + 0.5) / size * 2 - 1
    d = forward[None, None, :] + x[..., None] * right[None, None, :] + y[..., None] * up[None, None, :]
    return d / np.sqrt((d * d).sum(axis=-1, keepdims=True))


def fbm(d, seed, octaves=5, waves=12, base=2.0, gain=0.55):
    """Smooth noise over directions in about -1..1: waves at random angles, octave over octave."""
    r = np.random.default_rng(seed)
    total = np.zeros(d.shape[:2])
    amp, f, norm = 1.0, base, 0.0
    for _ in range(octaves):
        for _ in range(waves):
            k = _unit(r.normal(size=3))
            total += amp * np.sin((d @ k) * f * np.pi + r.uniform(0, 2 * np.pi))
            norm += amp
        amp *= gain
        f *= 2.1
    return total / norm * 2.4


def stars(d, seed, count, size):
    """Points of light: `count` stars over the sphere, splatted where they land on this face (d: its directions)."""
    r = np.random.default_rng(seed)
    pts = r.normal(size=(count, 3))
    pts /= np.linalg.norm(pts, axis=1, keepdims=True)
    bright = r.uniform(0.2, 1.0, count) ** 3
    h, w = d.shape[:2]
    # the face's own axes, from its corner directions
    f = _unit(d[h // 2, w // 2])
    right = _unit(d[h // 2, -1] - d[h // 2, 0])
    up = _unit(d[-1, w // 2] - d[0, w // 2])
    out = np.zeros((h, w))
    pf = pts @ f
    ok = pf > 0.3
    x = (pts[ok] @ right) / pf[ok]
    y = (pts[ok] @ up) / pf[ok]
    b = bright[ok]
    inside = (np.abs(x) < 1) & (np.abs(y) < 1)
    px = ((x[inside] + 1) / 2 * w).astype(int).clip(0, w - 1)
    py = ((y[inside] + 1) / 2 * h).astype(int).clip(0, h - 1)
    b = b[inside]
    np.maximum.at(out, (py, px), b)
    big = b > 0.45
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        np.maximum.at(out, ((py[big] + dy).clip(0, h - 1), (px[big] + dx).clip(0, w - 1)), b[big] * 0.4)
    return out


def rgb(c):
    return np.array(c, dtype=np.float64) / 255.0


def gradient(elev, stops):
    """A colour per pixel from its elevation (-1 down .. 1 up) through stops [(elev, (r, g, b))]."""
    out = np.zeros(elev.shape + (3,))
    es = [e for e, _ in stops]
    for ch in range(3):
        out[..., ch] = np.interp(elev, es, [rgb(c)[ch] for _, c in stops])
    return out


def glow(d, sun, width, power=1.0):
    cos = np.clip(d @ _unit(sun), -1, 1)
    return np.exp(-(1 - cos) / width) * power


def mist(d, size):
    elev = d[..., 1]
    sky = gradient(elev, [(-1, (214, 210, 198)), (0.0, (236, 232, 220)), (0.12, (226, 224, 216)),
                          (0.45, (204, 206, 206)), (1, (186, 190, 196))])
    cloud = fbm(d * np.array([1, 2.2, 1]), 11, octaves=5)
    sky *= 1 + 0.05 * cloud[..., None]
    g = glow(d, SUNS["Mist"], 0.06, 0.35) + glow(d, SUNS["Mist"], 0.006, 0.6)
    sky += g[..., None] * rgb((255, 246, 222))
    return sky


def dusk(d, size):
    elev = d[..., 1]
    sky = gradient(elev, [(-1, (120, 92, 64)), (-0.02, (226, 168, 104)), (0.04, (240, 196, 126)),
                          (0.16, (206, 150, 96)), (0.4, (150, 112, 86)), (1, (84, 72, 72))])
    streak = fbm(d * np.array([0.6, 5.0, 0.6]), 21, octaves=5)
    band = np.exp(-((elev - 0.14) / 0.12) ** 2)
    sky *= (1 - 0.18 * np.clip(streak, 0, 1) * band)[..., None]
    sky += (0.12 * np.clip(streak, 0, 1) * band * glow(d, SUNS["Dusk"], 0.5, 1.0))[..., None] * rgb((255, 210, 150))
    g = glow(d, SUNS["Dusk"], 0.05, 0.5) + glow(d, SUNS["Dusk"], 0.004, 1.2)
    sky += g[..., None] * rgb((255, 224, 160))
    return sky


def ember(d, size):
    elev = d[..., 1]
    sky = gradient(elev, [(-1, (70, 44, 36)), (-0.02, (214, 120, 62)), (0.03, (244, 152, 78)),
                          (0.14, (196, 98, 54)), (0.35, (112, 58, 46)), (1, (40, 32, 38))])
    smoke = np.clip(fbm(d * np.array([1.0, 1.6, 1.0]), 31, octaves=6) * 0.7 + 0.1, 0, 1)
    sky *= (1 - 0.55 * smoke * np.clip(elev * 4 + 0.6, 0, 1))[..., None]
    g = glow(d, SUNS["Ember"], 0.04, 0.45) + glow(d, SUNS["Ember"], 0.004, 1.0)
    sky += g[..., None] * rgb((255, 196, 120))
    return sky


def nebula(d, size, base, clouds, seed, star_count, star_tint=(255, 255, 255)):
    sky = np.ones(d.shape[:2] + (3,)) * rgb(base)
    for k, (colour, amount, scale) in enumerate(clouds):
        n = fbm(d * scale, seed + k * 7, octaves=6, waves=10)
        warp = fbm(d * scale * 0.5, seed + k * 7 + 3, octaves=3, waves=8)
        m = np.clip(n * 0.65 + warp * 0.45 + 0.05, 0, 1) ** 1.4
        sky += (m * amount)[..., None] * rgb(colour)
    dust = np.clip(fbm(d * 3.0, seed + 99, octaves=6) * 0.5 + 0.2, 0, 1)
    sky *= (0.7 + 0.3 * dust)[..., None]
    s = stars(d, seed + 5, star_count, size)
    sky += s[..., None] * rgb(star_tint) * 1.4
    return sky


def requiem(d, size):
    """2026-11-10, the user: "the sky isnt accurate". The anime's rewind is a BRIGHT galaxy, not a dark one: violet and
    blue cores, pink veils, green patches, dense bright stars and a white glow."""
    sky = nebula(d, size, (40, 22, 86), [((168, 96, 255), 1.7, 1.0), ((255, 104, 214), 1.25, 1.4),
                                         ((90, 140, 255), 1.0, 0.8), ((80, 236, 160), 0.85, 1.8)], 41, 30000,
                 (255, 250, 255))
    # a band of bright galaxy light across the sky, and the white glow where the light breaks through
    band = np.exp(-((d @ _unit((0.2, 0.9, 0.35))) / 0.28) ** 2)
    core = np.clip(fbm(d * 1.4, 77, octaves=5) * 0.5 + 0.5, 0, 1) ** 2
    sky += (band * core * 0.55)[..., None] * rgb((236, 214, 255))
    sky += glow(d, (-0.7, 0.2, -0.6), 0.05, 0.9)[..., None] * rgb((255, 250, 240))
    return sky


def god(d, size):
    return nebula(d, size, (52, 18, 100), [((160, 60, 240), 0.95, 0.9), ((240, 70, 200), 0.8, 1.3),
                                           ((70, 220, 255), 0.5, 1.7)], 51, 8000, (240, 230, 255))


def night(d, size):
    """A clear night over a city (Dead by selection, 2026-11-10: "up to the starry night sky"). The Milky Way crosses
    high ahead of the victim (who faces -Z): its pole is tipped so the band climbs from the left, passes about 65
    degrees up in front, and comes down at the right."""
    elev = d[..., 1]
    sky = gradient(elev, [(-1, (5, 6, 10)), (-0.06, (20, 22, 32)), (0.0, (40, 38, 46)), (0.07, (24, 28, 46)),
                          (0.25, (12, 17, 36)), (0.6, (7, 10, 24)), (1, (4, 6, 17))])
    pole = _unit((0.5, 0.42, 0.76))
    lat = d @ pole
    wide = np.exp(-(lat / 0.24) ** 2)
    core = np.exp(-(lat / 0.085) ** 2)
    cloud = np.clip(fbm(d * 2.2, 61, octaves=6) * 0.6 + 0.5, 0, 1)
    lanes = np.clip(fbm(d * np.array([4.0, 4.0, 4.0]), 67, octaves=5) * 0.9 + 0.4, 0, 1)
    up = np.clip(elev * 3.5 + 0.15, 0, 1)  # (nothing of it shows through the city haze at the horizon)
    sky += (wide * (0.3 + 0.7 * cloud) * (0.4 + 0.6 * lanes) * up * 0.85)[..., None] * rgb((140, 154, 206))
    sky += (core * cloud * lanes * up * 0.62)[..., None] * rgb((240, 216, 190))
    # stars: everywhere, and many more along the band; a few big ones, cool and warm
    field = stars(d, 71, 26000, size)
    dense = stars(d, 72, 120000, size) * np.clip(wide * 1.6, 0, 1)
    bright = stars(d, 73, 1100, size)
    sky += ((field * 0.9 + dense * 0.8) * up)[..., None] * rgb((226, 232, 255))
    tint = np.clip(fbm(d * 9.0, 79, octaves=3) * 0.5 + 0.5, 0, 1)[..., None]
    sky += (bright * up)[..., None] * 2.2 * (rgb((190, 214, 255)) * tint + rgb((255, 226, 190)) * (1 - tint))
    # the city under it: a warm haze along the horizon
    haze = np.exp(-(np.abs(elev) / np.where(elev > 0, 0.07, 0.03)) ** 2)
    sky += (haze * 0.2)[..., None] * rgb((255, 196, 140))
    return sky


def storm(d, size):
    """A storm at night (Struck by lightning, A broken heart, 2026-11-11): low heavy cloud in torn layers, lit from
    below by a pale glow along the horizon, darker overhead; the clouds' edges catching light."""
    elev = d[..., 1]
    sky = gradient(elev, [(-1, (14, 15, 18)), (-0.04, (54, 56, 64)), (0.0, (96, 98, 108)), (0.08, (70, 72, 82)),
                          (0.3, (44, 46, 54)), (1, (24, 25, 30))])
    big = np.clip(fbm(d * np.array([1.0, 2.6, 1.0]), 81, octaves=6) * 0.9 + 0.5, 0, 1)
    torn = np.clip(fbm(d * np.array([2.2, 5.0, 2.2]), 83, octaves=5) * 1.0 + 0.45, 0, 1)
    up = np.clip(elev * 2.5 + 0.2, 0, 1)
    shade = 0.45 + 0.75 * big * (0.55 + 0.45 * torn)
    sky *= np.where(elev[..., None] > -0.02, shade[..., None], 1.0)
    rim = np.clip(big - 0.5, 0, 1) * np.clip(1 - torn, 0, 1)
    sky += (rim * 0.35 * up)[..., None] * rgb((170, 176, 192))
    return sky


def clear(d, size):
    """Just after a storm: washed blue overhead, gold low in the north where the sun comes in; the storm's own bank going off to
    the south, lit from the front: slate below, cream along its heaped tops."""
    elev = d[..., 1]
    sun = _unit(SUNS["Clear"])
    flat = np.array([sun[0], 0.0, sun[2]]) / np.hypot(sun[0], sun[2])
    toward = (d @ flat + 1) / 2
    cool = gradient(elev, [(-1, (92, 104, 104)), (-0.02, (176, 200, 208)), (0.06, (158, 194, 216)), (0.22, (104, 160, 206)),
                           (0.55, (54, 112, 176)), (1, (34, 84, 152))])
    warm = gradient(elev, [(-1, (120, 110, 84)), (-0.02, (255, 226, 164)), (0.07, (250, 222, 170)), (0.24, (166, 194, 208)),
                           (0.55, (70, 126, 184)), (1, (34, 84, 152))])
    share = np.clip(toward, 0, 1)[..., None] ** 2.2
    sky = cool * (1 - share) + warm * share
    # the bank: its top edge heaped, billows inside it shaded from the sun's side
    round_ = np.clip((0.62 - toward) / 0.5, 0, 1) ** 0.6
    squash = np.array([1.0, 1.35, 1.0])

    def heap(way):
        """Heaped cloud: round lumps with dark creases between them, smaller ones on the big ones."""
        out = 0.55 * fbm(way * squash, 101, octaves=2, base=2.2)
        for k, (f, a) in enumerate(((5.0, 0.42), (10.5, 0.24), (21.0, 0.13), (43.0, 0.06))):
            out = out + a * (1.9 * np.abs(fbm(way * squash, 103 + k, octaves=1, waves=9, base=f)) - 0.55)
        return out

    lumps = heap(d)
    level = np.stack([d[..., 0], np.full_like(elev, 0.12), d[..., 2]], axis=-1)
    level /= np.linalg.norm(level, axis=-1, keepdims=True)
    top = 0.04 + (0.3 + 0.3 * fbm(level, 109, octaves=3, base=2.6) + 0.05 * fbm(level, 127, octaves=1, base=7.0)) * round_ + 0.028 * lumps
    body = np.clip((top - elev) / 0.02, 0, 1) * np.clip(round_ * 4, 0, 1)
    e = 0.022
    lit = np.clip((lumps - heap(d + np.array([0.0, e, 0.0]) + 0.7 * e * flat)) * 2.5 + 0.5, 0, 1)
    high = np.clip((elev - 0.02) / np.maximum(top, 0.05), 0, 1)
    shade = np.clip(0.15 + 0.85 * lit * high ** 0.8, 0, 1)[..., None]
    bank = rgb((74, 86, 106)) * (1 - shade) + rgb((250, 236, 212)) * shade
    rain = np.clip(1 - elev / 0.09, 0, 1)[..., None] * 0.7
    bank = bank * (1 - rain) + rgb((112, 126, 142)) * rain
    a = (body * np.clip(elev * 40 + 1, 0, 1))[..., None]
    sky = sky * (1 - a) + bank * a
    # a few torn scraps it left behind, thin and gold-edged; none of them overhead
    scrap = np.clip(fbm(d * np.array([1.4, 5.5, 1.4]), 113, octaves=6) * 1.5 - 0.42, 0, 1) * np.exp(-(((elev - 0.3) / 0.13) ** 2))
    sky += (0.75 * scrap)[..., None] * (rgb((255, 240, 214)) - sky)
    g = glow(d, SUNS["Clear"], 0.05, 0.22) + glow(d, SUNS["Clear"], 0.0012, 0.9)
    sky += g[..., None] * rgb((255, 232, 184))
    return sky


def void(d, size):
    """The grey nowhere of Their time ran out: a pale fog all round, brighter where it thins high ahead."""
    elev = d[..., 1]
    sky = gradient(elev, [(-1, (52, 52, 56)), (-0.1, (84, 84, 88)), (0.05, (120, 120, 124)), (0.4, (96, 96, 100)),
                          (1, (66, 66, 70))])
    drift = np.clip(fbm(d * 1.6, 91, octaves=5) * 0.5 + 0.5, 0, 1)
    sky *= (0.9 + 0.12 * drift)[..., None]
    sky += glow(d, (0.0, 0.35, -1.0), 0.08, 0.25)[..., None] * rgb((220, 220, 226))
    return sky


SKIES = {"Mist": (mist, 512), "Dusk": (dusk, 512), "Ember": (ember, 512), "Requiem": (requiem, 1024),
         "God": (god, 1024), "Night": (night, 1024), "Storm": (storm, 512), "Void": (void, 512), "Clear": (clear, 1024)}


def make(name):
    fn, size = SKIES[name]
    paths = []
    for key, (forward, up) in skies.FACES.items():
        d = directions(forward, up, size)
        srgb = np.clip(fn(d, size), 0, 1).astype(np.float32)
        rgba = np.concatenate([srgb, np.ones((size, size, 1), dtype=np.float32)], axis=-1)
        img = bpy.data.images.new(f"SkyScene{name}{key}", size, size, alpha=False)
        img.pixels.foreach_set(rgba.ravel())
        path = os.path.join(common.TEXTURES, f"SkyScene{name}{key}.png")
        img.filepath_raw = path
        img.file_format = "PNG"
        img.save()
        bpy.data.images.remove(img)
        paths.append(path)
    print("[scene skies]", name)
    return paths


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for sky_name in argv or list(SKIES):
        make(sky_name)
    _ = scanlib  # (the textures folder exists once scanlib is loaded)
