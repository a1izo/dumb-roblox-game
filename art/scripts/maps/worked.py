"""Surfaces built from a scan's grain (2026-12-24, the owner: "a complete overhaul EVERY texture"): drawn metal, loop pile
carpet, trowelled plaster, brushed gloss paint, polished marble with veins, cloth, leather and ash. Laid out as plain scans (scanlib.surface)
these read as one flat colour in the game, and the metals, on a photo of patched painted plates, as cracked tiles.

Each has the average colour, the repeat and the pixel sizes its surface had before, so no room's light or mood moved and no texture
memory was added. Registered into scanlib.LIBRARY like the rugs and facades. maps/worked_room.py shows a lit room in them."""

import zlib
import numpy as np

import lookbook
from maps import scanlib
from maps.scanlib import LUMA, _slopes, _tilt, _unit, drift, evened, grade, load, shuffled, smoothstep, to_linear, to_srgb


def _blur(a, along_u, along_v):
    """A smooth (gaussian) blur that wraps, its reach in pixels each way."""
    fv = np.fft.fftfreq(a.shape[0])[:, None]
    fu = np.fft.fftfreq(a.shape[1])[None, :]
    return np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * np.pi ** 2 * ((fu * along_u) ** 2 + (fv * along_v) ** 2))))


def _level(a, spread):
    """Centred on 0 with this standard deviation, its far outliers held in."""
    a = a - a.mean()
    return (np.clip(a / max(1e-6, a.std()), -3, 3) * spread).astype(np.float32)


def _grain(scan, size, n, seed, reach=0.02):
    """The scan's own fine grain (luminance), every broad patch of what was photographed taken out."""
    maps = shuffled(evened(load(scan, size // n), 1.0, reach, normals=True), n, seed)
    return to_linear(np.clip(maps["color"], 0, 1)) @ LUMA, maps


def _flat(colour, size):
    goal = to_linear(np.array(colour, dtype=np.float32) / 255.0)
    return grade(np.full((size, size, 3), 0.5, dtype=np.float32), colour, 0.0), goal


def _out(color, normal, rough, metal=None):
    out = {"color": np.clip(color, 0, 1), "normal": np.clip(normal * 0.5 + 0.5, 0, 1),
           "rough": np.clip(scanlib.half(rough.astype(np.float32)), 0.03, 1)}
    if metal is not None:
        out["metal"] = np.clip(scanlib.half(metal.astype(np.float32)), 0, 1)
    return out


def _tinted(colour, tone, size, second=None, mask=None):
    """The surface's colour made lighter and darker by `tone` (a share, 0 = as it is), drifting to `second` under `mask`."""
    base, _ = _flat(colour, size)
    lin = to_linear(base)
    if second is not None:
        other, _ = _flat(second, size)
        lin = lin * (1 - mask[..., None]) + to_linear(other) * mask[..., None]
    return to_srgb(lin * np.maximum(0.05, 1 + tone)[..., None]).astype(np.float32)


def metal(colour, seed, rough, brush=0.05, tarnish=None, amount=0.0, size=256):
    """Drawn metal: the scratches of the plate scan pulled out along one way, as a mill or a cloth leaves them; a little
    tarnish in slow patches; no plates, no peeling."""
    grain, _ = _grain("metal_plate_02", size, 1, seed)
    fine = _level(_blur(grain - _blur(grain, 0.1, 5.0), size * 0.07, 0.4), 1.0)
    broad = _level(_blur(grain, size * 0.22, 1.6), 1.0)
    nick = _level(grain - _blur(grain, 2.2, 2.2), 1.0)
    streak = 0.8 * fine + 0.12 * broad
    r = np.random.default_rng(seed)
    patch = _blur(smoothstep(0.35, 0.95, drift(r, size, 1.0, 9.0, 1.8)) * (1 + 0.5 * broad), size * 0.05, 1.0).clip(0, 1) * amount
    tone = brush * streak + brush * 0.35 * np.clip(nick, -1.5, 3)
    color = _tinted(colour, tone, size, tarnish, patch if tarnish else None)
    sx, sy = _slopes(streak, 0.012)
    normal = _tilt(np.dstack([np.zeros((size, size)), np.zeros((size, size)), np.ones((size, size))]).astype(np.float32), sx, sy)
    return _out(color, normal, rough + 0.02 * streak + 0.18 * patch, np.ones((size, size), dtype=np.float32) * (1 - 0.35 * patch))


def carpet(scan, colour, seed, size, n, fleck=0.16, tiles=0, wear=0.07):
    """Loop pile seen as pile: each tuft its own light and dark, the pile lying a little this way and that. Carpet tiles
    are laid quarter turned, one with the pile and one across, as a fitter lays them."""
    grain, maps = _grain(scan, size, n, seed)
    height = maps["height"]
    tuft = _level(_blur(grain, 0.7, 0.7), 1.0) + 0.8 * _level(_blur(height, 0.8, 0.8), 1.0)
    clump = _level(_blur(grain, 3.0, 3.0) - _blur(grain, 9.0, 9.0), 1.0)
    r = np.random.default_rng(seed)
    lie = _level(drift(r, size, 1.0, 7.0, 2.2), 1.0)
    tone = fleck * 0.62 * tuft + fleck * 0.42 * clump + wear * lie
    relief = _level(_blur(height, 0.6, 0.6), 1.0)
    sx, sy = _slopes(relief, 0.42)
    if tiles:
        v, u = np.mgrid[0:size, 0:size] * tiles // size
        turned = (u + v) % 2
        tone = tone + np.where(turned == 1, 0.075, -0.075)
        across = _level(_blur(grain, 0.6, 7.0), 1.0)
        along = _level(_blur(grain, 7.0, 0.6), 1.0)
        tone = tone + 0.06 * np.where(turned == 1, across, along)
    color = _tinted(colour, tone, size)
    normal = _tilt(np.dstack([np.zeros((size, size)), np.zeros((size, size)), np.ones((size, size))]).astype(np.float32), sx, sy)
    out = {"color": color, "normal": normal, "rough": np.full((size, size), 0.95, dtype=np.float32)}
    if tiles:
        out = scanlib.joints(out, tiles, tiles, 0.0026, 0.42, 0.7)
    return _out(out["color"], out["normal"], out["rough"])


def plaster(colour, seed, size, tone=0.034, relief=1.9):
    """A painted plaster wall: the trowel's long strokes under the paint and the roller's fine stipple over them. Even from
    across the room (no clouds), a hand's work up close."""
    grain, maps = _grain("white_plaster_02", size, 1, seed, 0.05)
    _, rolled = _grain("beige_wall_001", size, 1, seed + 5, 0.03)
    trowel = _level(_blur(grain, 5.0, 1.6), 1.0)
    pore = _level(np.minimum(0, grain - _blur(grain, 2.0, 2.0)), 1.0)
    stipple = _level(to_linear(np.clip(rolled["color"], 0, 1)) @ LUMA, 1.0)
    color = _tinted(colour, tone * (0.7 * trowel + 0.45 * pore + 0.45 * stipple), size)
    normal = maps["normal"] * np.array([1.1 * relief, 1.1 * relief, 1.0], dtype=np.float32)
    sx, sy = _slopes(stipple, 0.10 * relief)
    return _out(color, _tilt(_unit(normal), sx, sy), 0.62 + 0.05 * trowel)


def paint(colour, seed, size, rough=0.4, tone=0.03):
    """Gloss paint on a trim: the brush's strokes along it, a few chips' worth of dull."""
    grain, _ = _grain("beige_wall_001", size, 1, seed)
    stroke = _level(_blur(grain, size * 0.16, 0.7), 1.0)
    r = np.random.default_rng(seed)
    rub = _level(drift(r, size, 1.0, 6.0, 2.2), 1.0)
    sx, sy = _slopes(stroke, 0.10)
    up = np.dstack([np.zeros((size, size)), np.zeros((size, size)), np.ones((size, size))]).astype(np.float32)
    return _out(_tinted(colour, tone * stroke + tone * 0.8 * rub, size), _tilt(up, sx, sy), rough + 0.05 * stroke + 0.05 * rub)


def _warp(field, du, dv):
    size = field.shape[0]
    v, u = np.mgrid[0:size, 0:size]
    return field[(v + dv.astype(int)) % size, (u + du.astype(int)) % size]


def marble(colour, vein, seed, size, slabs=2, strength=0.75, rough=0.12, cloud=0.10):
    """Polished slabs with veins: thin bright lines that wander, split and fade, over the stone's own cloudy ground."""
    r = np.random.default_rng(seed)
    grain, _ = _grain("granite_tile", size, 2, seed)
    ground = _level(drift(r, size, 1.0, 12.0, 2.0), 1.0)
    v, u = np.mgrid[0:size, 0:size] / size
    lines = np.zeros((size, size), dtype=np.float32)
    # (Veins run across the stone one way, bent by its folds; finer ones cross them and join up. Drawn as the lines of a
    # slanted wave, never as the outline of a cloud: outlines close into rings, which no stone has.)
    for weight, au, av, bend, width in ((1.0, 1, 2, 0.9, 0.016), (0.6, 2, 3, 1.1, 0.013), (0.45, -3, 2, 1.0, 0.011),
                                        (0.3, 5, 4, 1.3, 0.016), (0.22, -4, 7, 1.4, 0.018)):
        fold = 0.75 * (drift(r, size, 1.0, 2.5, 2.6) - 0.5) + 0.13 * (drift(r, size, 4.0, 30.0, 2.0) - 0.5)
        wave = (au * u + av * v + bend * fold * 1.25 + r.uniform()) % 1.0
        near = np.minimum(wave, 1 - wave)
        thick = width * (0.35 + 1.5 * np.square(drift(r, size, 1.0, 9.0, 2.0)))
        fade = smoothstep(0.38, 0.72, drift(r, size, 1.0, 7.0, 2.0))
        lines = np.maximum(lines, weight * fade * (np.exp(-np.square(near / thick)) + 0.16 * np.exp(-near / (thick * 5))))
    lines = _blur(lines, 0.6, 0.6)
    # (each slab was cut from its own place in the stone)
    v, u = np.mgrid[0:size, 0:size] * slabs // size
    cut = np.zeros_like(lines)
    tint = np.zeros_like(lines)
    for i in range(slabs):
        for j in range(slabs):
            where = (u == i) & (v == j)
            cut[where] = np.roll(lines, (int(r.integers(size)), int(r.integers(size))), axis=(0, 1))[where]
            tint[where] = r.uniform(-0.10, 0.10)
    tone = cloud * ground + 0.5 * min(cloud, 0.1) * _level(grain, 1.0) + tint * min(1.0, cloud * 10)
    color = _tinted(colour, tone, size, vein, np.clip(cut * strength, 0, 1).astype(np.float32))
    up = np.dstack([np.zeros((size, size)), np.zeros((size, size)), np.ones((size, size))]).astype(np.float32)
    out = scanlib.joints({"color": color, "normal": up, "rough": np.full((size, size), rough, dtype=np.float32) + 0.05 * cut},
                         slabs, slabs, 0.0016, 0.55, 0.5)
    return _out(out["color"], out["normal"], out["rough"])


def scanned(scan, colour, seed, size, n, tone=0.12, relief=1.6, rough=0.8, keep=0.0, reach=0.05, broad=0.05, organic=True):
    """The scan with its own light and dark turned up until it reads (cloth's weave, hide's creases, ash's grit)."""
    base = evened(load(scan, size // n), 1.0, reach, normals=organic)
    maps = shuffled(base, n, seed) if organic else scanlib.side_by_side(base, n)
    luma = to_linear(np.clip(maps["color"], 0, 1)) @ LUMA
    r = np.random.default_rng(seed)
    shade = _level(luma, 1.0) + 0.7 * _level(maps["height"], 1.0)
    color = _tinted(colour, tone * 0.75 * shade + broad * _level(drift(r, size, 1.0, 6.0, 2.2), 1.0), size)
    if keep:
        color = color * (1 - keep) + grade(np.clip(maps["color"], 0, 1), colour, 1.0, 1.2) * keep
    normal = _unit(maps["normal"] * np.array([relief, relief, 1.0], dtype=np.float32))
    return _out(color, normal, rough + 0.08 * _level(maps["rough"], 1.0))


def _up(size):
    return np.dstack([np.zeros((size, size)), np.zeros((size, size)), np.ones((size, size))]).astype(np.float32)


def _cracks(r, size, thin=0.0025):
    """Hairline cracks: a few long bent lines that come and go (the lines of a slanted wave, as marble's veins)."""
    v, u = np.mgrid[0:size, 0:size] / size
    out = np.zeros((size, size), dtype=np.float32)
    for weight, au, av in ((1.0, 1, 1), (0.7, -1, 2)):
        fold = 0.5 * (drift(r, size, 1.0, 3.0, 2.2) - 0.5) + 0.22 * (drift(r, size, 5.0, 40.0, 1.7) - 0.5)
        wave = (au * u + av * v + 1.6 * fold + r.uniform()) % 1.0
        fade = smoothstep(0.55, 0.72, drift(r, size, 1.0, 5.0, 2.0))
        out = np.maximum(out, weight * fade * np.exp(-np.square(np.minimum(wave, 1 - wave) / thin)))
    return out


def formwork(colour, seed, size, cols=2, rows=4, tone=0.075, rough=0.8):
    """Cast concrete as it leaves its boards: panels with a seam between them, each poured a shade apart, the ties' round
    holes, air bubbles, and rain's long stains down it."""
    grain, maps = _grain("concrete_wall_008", size, 2, seed)
    r = np.random.default_rng(seed)
    cloud = _level(drift(r, size, 1.0, 14.0, 1.9), 1.0)
    stain = _level(_blur(_level(drift(r, size, 6.0, 60.0, 1.4), 1.0), 1.5, size * 0.12), 1.0)
    fine = _level(grain, 1.0)
    pores = smoothstep(2.1, 2.6, _level(_blur(r.normal(0, 1, (size, size)), 1.3, 1.3), 1.0))
    v, u = np.mgrid[0:size, 0:size] / size
    pu, pv = np.floor(u * cols).astype(int) % cols, np.floor(v * rows).astype(int) % rows
    shade = r.normal(0, 0.035, (rows, cols))[pv, pu]
    hole = np.zeros((size, size), dtype=np.float32)
    ring = np.zeros((size, size), dtype=np.float32)
    lu, lv = (u * cols) % 1.0, (v * rows) % 1.0
    for a in (0.18, 0.82):
        d = np.hypot((lu - a) / cols, (lv - 0.5) / rows)
        hole = np.maximum(hole, 1 - smoothstep(0.0045, 0.0062, d))
        ring = np.maximum(ring, np.exp(-np.square((d - 0.0075) / 0.0018)))
    crack = _cracks(r, size, 0.0018)
    t = tone * (0.55 * cloud + 0.55 * stain + 0.5 * fine) + shade - 0.45 * hole + 0.05 * ring - 0.3 * pores - 0.35 * crack
    height = _level(maps["height"], 1.0) * 0.4 - 3.5 * hole - 1.8 * pores - 1.5 * crack
    sx, sy = _slopes(height, 0.32)
    normal = _tilt(_unit(maps["normal"]), sx, sy)
    out = scanlib.joints({"color": _tinted(colour, t, size), "normal": normal,
                          "rough": np.full((size, size), rough, dtype=np.float32) + 0.04 * fine}, cols, rows, 0.002, 0.68, 0.7)
    return _out(out["color"], out["normal"], out["rough"])


def slab(colour, seed, size, tone=0.09, rough=0.7, cuts=0):
    """A worn concrete floor: its aggregate rubbed through, tyre and boot scuffs, hairline cracks; cuts: sawn joints."""
    grain, maps = _grain("concrete_floor_worn_001", size, 2, seed)
    r = np.random.default_rng(seed)
    cloud = _level(drift(r, size, 1.0, 16.0, 1.8), 1.0)
    stone = _level(_blur(r.normal(0, 1, (size, size)), 1.6, 1.6), 1.0)
    chips = smoothstep(1.7, 2.3, stone) * smoothstep(0.4, 0.75, drift(r, size, 2.0, 12.0, 1.8))
    # (Scuffs run every way: along and across the scan only, they wove into cloth.)
    swept = _level(_blur(r.normal(0, 1, (size, size)), 1.0, 1.0), 1.0)
    bend = 14.0 * (drift(r, size, 1.0, 5.0, 2.0) - 0.5) * size / 256
    scuff = _level(_blur(_warp(_blur(swept, size * 0.02, 0.8), bend * 1.7, bend * 2.3), 0.7, 0.7), 1.0)
    grit = _level(_blur(r.normal(0, 1, (size, size)), 0.8, 0.8), 1.0)
    fine = _level(grain, 1.0)
    crack = _cracks(r, size, 0.0016)
    t = tone * (0.7 * cloud + 0.3 * scuff + 0.12 * fine + 0.4 * grit) + 0.2 * chips - 0.45 * crack
    sx, sy = _slopes(_level(maps["height"], 1.0) * 0.4 - 2.0 * crack, 0.3)
    out = {"color": _tinted(colour, t, size), "normal": _tilt(_unit(maps["normal"]), sx, sy),
           "rough": np.full((size, size), rough, dtype=np.float32) + 0.05 * cloud + 0.04 * fine}
    if cuts:
        out = scanlib.joints(out, cuts, cuts, 0.0024, 0.5, 1.2)
    return _out(out["color"], out["normal"], out["rough"])


def vinyl(colour, light, dark, seed, size, tiles=6, rough=0.3):
    """Vinyl tiles: chips of a lighter and a darker colour pressed through each, the swirl of one laid across its neighbour's."""
    r = np.random.default_rng(seed)
    v, u = np.mgrid[0:size, 0:size] * tiles // size
    turned = (u + v) % 2 == 1

    def flecks(sigma, over):
        a = r.normal(0, 1, (size, size))
        along, across = _level(_blur(a, sigma * 3.0, sigma), 1.0), _level(_blur(a, sigma, sigma * 3.0), 1.0)
        field = np.where(turned, along, across)
        return smoothstep(over, over + 0.5, field).astype(np.float32)

    pale, deep = flecks(size / 620.0, 1.15), flecks(size / 560.0, 1.3)
    swirl = np.where(turned, _level(_blur(r.normal(0, 1, (size, size)), 26, 5), 1.0), _level(_blur(r.normal(0, 1, (size, size)), 5, 26), 1.0))
    wear = _level(drift(r, size, 1.0, 5.0, 2.2), 1.0)
    shade = r.normal(0, 0.022, (tiles, tiles))[v, u]
    base = _tinted(colour, 0.02 * swirl + 0.02 * wear + shade, size, light, 0.55 * pale)
    lin = to_linear(base)
    lin = lin * (1 - 0.5 * deep[..., None]) + to_linear(_flat(dark, size)[0]) * 0.5 * deep[..., None]
    out = scanlib.joints({"color": to_srgb(lin).astype(np.float32), "normal": _up(size),
                          "rough": np.full((size, size), rough, dtype=np.float32) + 0.04 * wear}, tiles, tiles, 0.0016, 0.35, 0.5)
    return _out(out["color"], out["normal"], out["rough"])


def paper(colour, seed, size, tone=0.022, rough=0.8, handled=1.0):
    """Paper that has been handled: its fibres, a few long soft creases, corners gone a little brown."""
    grain, _ = _grain("Paper001", size, 1, seed)
    r = np.random.default_rng(seed)
    fibre = _level(_blur(grain, 2.2, 0.5) + _blur(grain, 0.5, 2.2), 1.0)
    crease = _cracks(r, size, 0.006)
    age = _level(drift(r, size, 1.0, 5.0, 2.0), 1.0)
    sx, sy = _slopes(0.3 * fibre + 5.0 * handled * _blur(crease, 1.5, 1.5), 0.04)
    return _out(_tinted(colour, tone * fibre + tone * 0.9 * age - 0.07 * handled * crease, size), _tilt(_up(size), sx, sy), rough + 0.03 * fibre)


def rubber(colour, seed, size, ribs=16, rough=0.82):
    """Ribbed rubber, a little dust in its grooves."""
    r = np.random.default_rng(seed)
    v, _ = np.mgrid[0:size, 0:size] / size
    rib = 0.5 + 0.5 * np.cos(2 * np.pi * ribs * v)
    crown = smoothstep(0.25, 0.6, rib).astype(np.float32)
    grain = _level(_blur(r.normal(0, 1, (size, size)), 0.7, 0.7), 1.0)
    dust = _level(drift(r, size, 1.0, 12.0, 1.8), 1.0)
    sx, sy = _slopes(crown * 3.0, 0.22)
    return _out(_tinted(colour, 0.16 * (1 - crown) * (1 + 0.5 * dust) + 0.07 * grain + 0.06 * dust, size),
                _tilt(_up(size), sx, sy), rough + 0.05 * (1 - crown))


def tarp(colour, seed, size):
    """Woven plastic sheet: flat tapes over and under each other, with the soft folds it was packed in."""
    r = np.random.default_rng(seed)
    n = 32
    v, u = np.mgrid[0:size, 0:size] / size
    over = (np.floor(u * n) + np.floor(v * n)) % 2
    a, b = np.abs((u * n) % 1.0 - 0.5) * 2, np.abs((v * n) % 1.0 - 0.5) * 2
    tape = np.where(over == 1, 1 - a ** 3 * 0.8 - 0.25 * b ** 2, 1 - b ** 3 * 0.8 - 0.25 * a ** 2)
    fold = _level(drift(r, size, 1.0, 5.0, 2.4), 1.0)
    sheen = np.where(over == 1, 0.05, -0.05)
    sx, sy = _slopes(1.2 * tape + 5.0 * _blur(fold, 2, 2), 0.16)
    return _out(_tinted(colour, 0.16 * (tape - tape.mean()) + sheen + 0.08 * fold, size), _tilt(_up(size), sx, sy), 0.5 - 0.06 * over)


def twine(colour, seed, size, strands=8):
    """Twisted cotton: strands lying slantwise, each round, with loose fibre."""
    r = np.random.default_rng(seed)
    v, u = np.mgrid[0:size, 0:size] / size
    wave = (strands * u + strands * v) % 1.0
    round_ = np.sqrt(np.clip(1 - np.square(2 * wave - 1), 0, 1))
    fuzz = _level(r.normal(0, 1, (size, size)), 1.0)
    sx, sy = _slopes(round_, 0.5)
    return _out(_tinted(colour, 0.34 * (round_ - round_.mean()) + 0.05 * fuzz, size), _tilt(_up(size), sx, sy), 0.9 + 0.0 * round_)


# name -> (its average colour in the game, studs one repeat covers, where it is seen (lookbook), a faint relief (half size normal
# map), its recipe). The colour a recipe names is where it starts; `_fitted` ends it on the average.
RECIPES = {
    "Brass": ((170, 140, 89), 4, "wall", False, lambda s: metal((186, 146, 74), 86, 0.28, 0.055, (112, 78, 40), 0.3, s)),
    "Gold": ((206, 175, 114), 4, "wall", False, lambda s: metal((220, 180, 96), 87, 0.2, 0.045, (170, 122, 58), 0.2, s)),
    "Steel": ((148, 149, 152), 4, "wall", False, lambda s: metal((150, 152, 158), 85, 0.32, 0.05, (112, 114, 120), 0.4, s)),
    "DarkMetal": ((61, 62, 67), 4, "wall", False, lambda s: metal((62, 64, 70), 84, 0.42, 0.075, (44, 44, 48), 0.5, s)),
    "BlackMetal": ((39, 38, 43), 4, "wall", False, lambda s: metal((32, 32, 36), 83, 0.46, 0.09, (46, 46, 50), 0.5, s)),
    "ChainLink": ((113, 117, 123), 4, "wall", False, lambda s: metal((116, 120, 126), 88, 0.45, 0.05, (92, 88, 82), 0.5, s)),
    "CarpetRed": ((87, 23, 27), 12, "floor", False, lambda s: carpet("Carpet015", (96, 18, 24), 16, s, 4)),
    "CarpetGreen": ((34, 57, 44), 12, "floor", False, lambda s: carpet("Carpet015", (32, 62, 45), 69, s, 4)),
    "CarpetPurple": ((55, 27, 67), 12, "floor", False, lambda s: carpet("Carpet015", (58, 26, 70), 68, s, 4)),
    "CarpetGrey": ((58, 62, 71), 12, "floor", False, lambda s: carpet("Carpet016", (60, 64, 74), 15, s, 2)),
    "CarpetNavy": ((34, 40, 54), 12, "floor", False, lambda s: carpet("Carpet016", (36, 43, 60), 46, s, 2)),
    "CarpetTile": ((70, 74, 82), 7, "floor", False, lambda s: carpet("Carpet016", (72, 76, 84), 66, s, 1, 0.15, 4, 0.03)),
    "CarpetTileBlue": ((36, 47, 74), 7, "floor", False, lambda s: carpet("Carpet016", (36, 51, 82), 67, s, 1, 0.15, 4, 0.03)),
    "PlasterDark": ((46, 49, 56), 10, "wall", True, lambda s: plaster((46, 50, 56), 22, s, 0.05)),
    "PlasterLight": ((148, 144, 135), 10, "wall", True, lambda s: plaster((150, 144, 132), 23, s)),
    "PlasterGrey": ((103, 110, 120), 10, "wall", True, lambda s: plaster((104, 110, 120), 42, s)),
    "PlasterCream": ((165, 157, 138), 10, "wall", True, lambda s: plaster((168, 156, 132), 108, s)),
    "PlasterGreen": ((93, 106, 98), 10, "wall", True, lambda s: plaster((92, 106, 96), 109, s)),
    "CeilingPlaster": ((194, 190, 181), 16, "ceiling", True, lambda s: plaster((196, 190, 178), 57, s, 0.024)),
    "CeilingPlasterDark": ((59, 60, 65), 16, "ceiling", True, lambda s: plaster((58, 60, 66), 58, s, 0.04)),
    "MarbleBlack": ((40, 40, 42), 16, "floor", True, lambda s: marble((34, 33, 36), (176, 170, 160), 11, s)),
    "MarbleTeal": ((37, 56, 60), 12, "floor", True, lambda s: marble((34, 58, 62), (140, 168, 164), 13, s, 2, 0.6, 0.1)),
    "Leather": ((50, 35, 32), 2, "wall", False, lambda s: scanned("brown_leather", (48, 31, 25), 104, s, 1, 0.2, 1.8, 0.46)),
    "FabricRed": ((113, 32, 38), 2, "wall", False, lambda s: scanned("velour_velvet", (124, 26, 32), 101, s, 1, 0.13, 1.6, 0.85, organic=False)),
    "Fabric": ((41, 40, 46), 2, "wall", False, lambda s: scanned("rough_linen", (44, 44, 50), 100, s, 1, 0.2, 1.8, 0.9, organic=False)),
    "RealmAsh": ((95, 96, 100), 22, "ground", True, lambda s: scanned("moon_01", (96, 96, 100), 150, s, 2, 0.13, 1.7, 0.85)),
    "Ash": ((111, 112, 116), 22, "ground", True, lambda s: scanned("moon_01", (112, 112, 116), 50, s, 2, 0.12, 1.7, 0.85)),
    "WhiteTrim": ((217, 214, 208), 4, "wall", True, lambda s: paint((218, 214, 204), 89, s, 0.4, 0.022)),
    "CreamTrim": ((193, 185, 166), 4, "wall", True, lambda s: paint((196, 184, 160), 90, s, 0.4, 0.026)),
    "BlackTrim": ((39, 38, 44), 4, "wall", True, lambda s: paint((26, 26, 30), 91, s, 0.35, 0.09)),
    "RedTrim": ((141, 36, 41), 4, "wall", True, lambda s: paint((150, 22, 32), 92, s, 0.4, 0.05)),
    "PaintYellow": ((216, 190, 97), 4, "wall", True, lambda s: paint((222, 190, 60), 94, s, 0.45, 0.035)),
    # The last fifteen flat ones (2026-12-25).
    "Concrete": ((114, 116, 117), 16, "wall", False, lambda s: formwork((114, 114, 116), 20, s)),
    "ConcreteDark": ((64, 64, 68), 16, "floor", False, lambda s: slab((64, 64, 68), 21, s, 0.1)),
    "LabFloor": ((142, 152, 161), 16, "floor", False, lambda s: slab((140, 152, 160), 307, s, 0.06, 0.45, 2)),
    "LabWall": ((115, 125, 131), 12, "wall", False, lambda s: formwork((112, 122, 128), 308, s, 2, 3, 0.06)),
    "Linoleum": ((119, 94, 74), 12, "floor", True, lambda s: vinyl((122, 92, 66), (168, 138, 104), (70, 48, 34), 64, s, 6, 0.34)),
    "VinylLab": ((151, 162, 158), 12, "floor", True, lambda s: vinyl((150, 162, 156), (196, 206, 200), (96, 112, 108), 62, s)),
    "VinylClinic": ((187, 198, 198), 12, "floor", True, lambda s: vinyl((186, 196, 200), (220, 226, 228), (132, 150, 158), 63, s)),
    "Paper": ((224, 221, 210), 2, "wall", True, lambda s: paper((226, 220, 205), 97, s)),
    "Photo": ((71, 73, 75), 2, "wall", True, lambda s: paper((70, 72, 74), 98, s, 0.05, 0.35, 0.5)),
    "Rubber": ((38, 39, 40), 4, "wall", False, lambda s: rubber((30, 30, 32), 96, s)),
    "TarpBlue": ((46, 79, 145), 2, "wall", False, lambda s: tarp((36, 78, 150), 102, s)),
    "Vermilion": ((161, 55, 48), 4, "wall", True, lambda s: paint((170, 44, 32), 93, s, 0.3, 0.06)),
    "RedString": ((160, 42, 45), 2, "wall", False, lambda s: twine((170, 24, 32), 103, s)),
    "BlindSlat": ((147, 141, 123), 4, "wall", True, lambda s: paint((150, 140, 118), 95, s, 0.5, 0.05)),
    "MarbleWhite": ((198, 197, 192), 12, "floor", True, lambda s: marble((206, 203, 196), (112, 114, 120), 12, s, 2, 0.8, 0.14, 0.04)),
}


# Surfaces of one hue: only their light and dark vary. JPEG rounds hue in blocks of 16 pixels, and on a tone this even one step of
# it is a square patch of purple or green on a lit wall.
ONE_HUE = {name for name in RECIPES if name.startswith(("Plaster", "Ceiling"))} | {"CarpetGrey", "CarpetNavy", "CarpetTile", "CarpetTileBlue"}


# Roblox stores colour in steps of 8 (of 255), 4x4 pixels at a time. On a dark smooth surface one step is a seventh of its
# brightness, so faint tones came out as square blotches of pink and green (the HQ's dark ceiling, 2026-12-24). A fine
# grain makes each block hold both sides of the step, and they even out.
GRAINED = {name for name in RECIPES if "Plaster" in name} | {"BlackTrim", "BlackMetal", "DarkMetal", "ConcreteDark", "Photo"}


def _one_hue(color):
    """The same brightness everywhere, with the tint of the whole picture's average (the split JPEG itself uses)."""
    bright = color @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    tint = color.reshape(-1, 3).mean(axis=0) - bright.mean()
    return np.clip(bright[..., None] + tint, 0, 1).astype(np.float32)


def _fitted(name, scale):
    average, studs, where, quiet, recipe = RECIPES[name]
    out = recipe(min(lookbook.LARGEST, lookbook.pixels(studs, where) * scale))
    lin = to_linear(out["color"])
    goal = to_linear(np.array(average, dtype=np.float32) / 255.0)
    out["color"] = to_srgb(lin * (goal / lin.reshape(-1, 3).mean(axis=0))[None, None, :]).astype(np.float32)
    if name in ONE_HUE:
        out["color"] = _one_hue(out["color"])
    if name in GRAINED:
        size = out["color"].shape[0]
        grain = np.random.default_rng(zlib.crc32(name.encode())).normal(0, 3.5 / 255, (size, size, 1))
        out["color"] = np.clip(out["color"] + grain, 0, 1).astype(np.float32)
    if quiet:
        out["normal"] = scanlib.half(out["normal"])
    return out


SURFACES = {name: ((lambda scale=1, name=name: _fitted(name, scale)), spec[1]) for name, spec in RECIPES.items()}
# JPEG quality of (the colour map, the others). A smooth surface needs its colour map near lossless: at 82 the faint tones
# turned into square patches of tint, plain to see on a lit wall in Roblox (2026-12-24). A busy one hides them. The Lobby, the only
# map with RealmAsh, is at its file size limit.
QUALITY = {"RealmAsh": (68, 54), "CarpetRed": (80, 70), "CarpetGreen": (80, 72), "CarpetPurple": (80, 72), "CarpetGrey": (82, 68),
           "CarpetNavy": (82, 68), "CarpetTile": (82, 68), "CarpetTileBlue": (82, 68), "Ash": (80, 72), "MarbleBlack": (88, 68)}
QUALITY.update({name: (82, 74) for name in GRAINED})
QUALITY.update({name: (84, 72) for name in ("Concrete", "ConcreteDark", "LabFloor", "LabWall", "Linoleum", "VinylLab", "VinylClinic", "MarbleWhite")})
SMOOTH = (95, 78)
