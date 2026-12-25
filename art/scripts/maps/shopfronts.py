"""The street level of a night city's buildings (the 2026-12 Tokyo overhaul): a parade of open shops, painted shutters and
service doors, each with its own sign and awning; four kinds of lobby; and what hangs on a wall nobody opens.

buildings.py calls these for its ground floors; the viaduct's arches (venues/tokyo/edges.py) use the same parade. A wall is
a buildings.Edge: u runs along it, depth out of it.
"""

import math

from maps import city, lightbook, nightlife, prints

TOP = 9.4  # the height a shop's opening and its head take; the sign board stands over it
OPEN = 8.6
HEAD = 14.0
AWNINGS = ("Fabric", "FabricRed", "TarpBlue", "PaintTeal", "CoatTan", "BookGreen")
SIGN_TONES = ("wood", "navy", "forest", "char", "cream", "wine", "white", "yellow", "blue", "orange", "green", "pink")
DEPTHS = (4.0, 3.0, 2.0)


def facing_quad(s, mat, pts, towards, uvs=None):
    """A flat face through pts, turned to look towards a direction (x, y, z)."""
    n = city.cross(city.sub(pts[1], pts[0]), city.sub(pts[2], pts[0]))
    if n[0] * towards[0] + n[1] * towards[1] + n[2] * towards[2] < 0:
        pts = list(reversed(pts))
        uvs = list(reversed(uvs)) if uvs else None
    if uvs:
        s.polygon(mat, pts, uvs, 1.0)
    else:
        s.polygon(mat, pts)


def picture(s, mat, e, u0, u1, y0, y1, out, cell):
    """Part `cell` (u0, v0, u1, v1) of a picture on edge e's wall, the right way round from the street."""
    a, b = e.at(u0, out), e.at(u1, out)
    c0, v0, c1, v1 = cell
    facing_quad(s, mat, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], (e.n[0], 0, e.n[1]),
                [(c1, v0), (c0, v0), (c0, v1), (c1, v1)])


def blade(s, mat, p, d, long, wide, bend=0.2):
    """A leaf or petal from p along d (seen from both sides)."""
    side = (-d[2], 0.0, d[0])
    k = math.hypot(side[0], side[2]) or 1.0
    side = (side[0] / k * wide / 2, 0.0, side[2] / k * wide / 2)
    m = tuple(p[i] + d[i] * long * 0.55 for i in range(3))
    t = (p[0] + d[0] * long, p[1] + d[1] * long - bend * long, p[2] + d[2] * long)
    a, b = tuple(m[i] + side[i] for i in range(3)), tuple(m[i] - side[i] for i in range(3))
    for tri in ((p, a, t), (p, t, b)):  # (folded along its middle, and both sides split along the same line)
        s.polygon(mat, list(tri))
        s.polygon(mat, list(reversed(tri)))


def plant(s, x, z, rng, y=0.0, size=1.0, pot="BlackTrim"):
    """A potted plant of real leaves arching out of its pot."""
    s.cylinder(pot, (x, y, z), 0.6 * size, 1.4 * size, segments=10, radius_top=0.75 * size)
    for k in range(16):
        a, up = rng.uniform(0, math.tau), rng.uniform(0.55, 1.45)
        d = (math.cos(a) * math.cos(up), math.sin(up), math.sin(a) * math.cos(up))
        blade(s, rng.choice(("LeafMid", "LeafDeep", "LeafSun", "LeafDeep")), (x, y + 1.3 * size, z), d,
              size * rng.uniform(1.5, 3.0), size * rng.uniform(0.4, 0.7), rng.uniform(0.1, 0.35))


def awning(s, e, u0, u1, y, colour, reach=2.6, drop=1.1):
    """A cloth awning in broad stripes: its slope, its hanging edge, its two ends and the arms under it."""
    from maps import buildings

    reach = min(reach, buildings.clear_ahead(e, u0, u1, 7.0) / 2 - 0.2) if e.near_far else reach
    if reach < 1.0:
        return
    count = max(3, round((u1 - u0) / 1.5) | 1)
    out = (e.n[0], 2.0, e.n[1])
    w = (u1 - u0) / count
    for k in range(count):
        mat = colour if k % 2 == 0 else "CreamTrim"
        a, b = u0 + w * k, u0 + w * (k + 1)
        p, q = e.at(a, 0.05), e.at(b, 0.05)
        r, t = e.at(b, reach), e.at(a, reach)
        slope = [(p[0], y, p[1]), (q[0], y, q[1]), (r[0], y - drop, r[1]), (t[0], y - drop, t[1])]
        facing_quad(s, mat, slope, out)
        facing_quad(s, mat, slope, (-out[0], -out[1], -out[2]))
        hang = [(t[0], y - drop - 0.6, t[1]), (r[0], y - drop - 0.6, r[1]), (r[0], y - drop, r[1]), (t[0], y - drop, t[1])]
        facing_quad(s, mat, hang, (e.n[0], 0, e.n[1]))
        facing_quad(s, mat, hang, (-e.n[0], 0, -e.n[1]))
    for u, way in ((u0 + 0.05, -1), (u1 - 0.05, 1)):
        p, r = e.at(u, 0.05), e.at(u, reach)
        end = [(p[0], y, p[1]), (r[0], y - drop, r[1]), (p[0], y - drop, p[1])]
        for d in (1, -1):
            facing_quad(s, colour, end, (e.t[0] * d, 0, e.t[1] * d))
    e.cover(s, (u0 + u1) / 2, y - drop / 2, reach / 2, (u1 - u0, drop + 0.4, reach))


# What a shop shows through its window ---------------------------------------------------------------------------

STOCK = ("BookRed", "BookGreen", "BookBlue", "BookTan", "PaintTeal", "MugWhite", "Cardboard", "Manila", "CoatTan", "MugBlue")


def _goods(s, e, u0, u1, d, rng):
    """Shelves to the ceiling, packed: tins, boxes, bottles in runs of one kind as a shop stocks them."""
    w = u1 - u0
    shelf = rng.choice(("WhiteTrim", "Wood", "Steel"))
    for y in (1.0, 2.9, 4.8):
        e.box(s, shelf, (u0 + u1) / 2, y, -(d - 0.55), (w - 0.5, 0.12, 0.95))
        u = u0 + 0.4
        while u < u1 - 0.8:
            mat, n = rng.choice(STOCK), rng.randint(1, 3)
            iw, ih = rng.uniform(0.5, 1.0), rng.uniform(0.7, 1.5)
            round_ = rng.random() < 0.16
            for _ in range(n):
                if u + iw > u1 - 0.4:
                    break
                if round_:
                    x, z = e.at(u + iw / 2, -(d - 0.55))
                    s.cylinder(mat, (x, y + 0.06, z), iw * 0.4, ih, segments=6)
                else:
                    e.box(s, mat, u + iw / 2, y + 0.06 + ih / 2, -(d - 0.5), (iw * 0.92, ih, 0.6), skip=("-y", "+z"))
                u += iw
            u += rng.uniform(0.1, 0.35)


def _clothes(s, e, u0, u1, d, rng):
    """A rail of coats, folded piles under it, two dressed forms by the glass."""
    w = u1 - u0
    x0, x1 = e.at(u0 + 0.5, -(d - 0.9)), e.at(u1 - 0.5, -(d - 0.9))
    s.tube("Steel", (x0[0], 6.2, x0[1]), (x1[0], 6.2, x1[1]), 0.06, 6)
    u = u0 + 0.8
    while u < u1 - 0.8:
        h = rng.uniform(2.2, 3.4)
        e.box(s, rng.choice(("CoatTan", "CoatNavy", "CoatGrey", "CoatWhite", "BookRed", "BookGreen", "PaintTeal")), u, 6.05 - h / 2,
              -(d - 0.9), (0.2, h, 1.1), skip=("+y",))
        u += rng.uniform(0.42, 0.6)
    e.box(s, "Wood", (u0 + u1) / 2, 1.7, -(d - 0.8), (w - 0.8, 0.14, 1.3))
    u = u0 + 1.0
    while u < u1 - 0.8:
        for k in range(rng.randint(1, 2)):
            e.box(s, rng.choice(("CoatTan", "CoatNavy", "CoatWhite", "BookBlue", "CoatGrey")), u, 1.94 + k * 0.32, -(d - 0.8), (0.95, 0.3, 0.95),
                  skip=("-y",))
        u += 1.25
    if d >= 3.0:
        for u in ([u0 + 1.4, u1 - 1.4] if w > 6 else [u0 + 1.3]):
            x, z = e.at(u, -1.25)
            coat = rng.choice(("CoatTan", "CoatNavy", "CoatWhite", "BookGreen"))
            s.cylinder("Steel", (x, 0.0, z), 0.5, 0.08, segments=10)
            s.tube("Steel", (x, 0.0, z), (x, 2.2, z), 0.05, 5)
            s.lathe(coat, (x, 1.7, z), [(0.85, 0.0), (0.62, 1.4), (0.66, 2.3), (0.72, 2.9), (0.26, 3.2), (0.0, 3.25)], 8)
            s.lathe("MugWhite", (x, 4.9, z), [(0.16, 0.0), (0.17, 0.25), (0.34, 0.5), (0.36, 0.85), (0.2, 1.15), (0.0, 1.2)], 7)


def _books(s, e, u0, u1, d, rng):
    w = u1 - u0
    for y in (0.6, 2.2, 3.8, 5.4):
        e.box(s, "Wood", (u0 + u1) / 2, y, -(d - 0.45), (w - 0.3, 0.12, 0.8))
        u = u0 + 0.25
        while u < u1 - 0.5:
            bw = rng.uniform(0.34, 0.7)
            h = rng.uniform(0.85, 1.35)
            if rng.random() < 0.93:
                e.box(s, rng.choice(("BookRed", "BookGreen", "BookBlue", "BookTan", "Manila", "CoatGrey")), u + bw / 2, y + 0.06 + h / 2,
                      -(d - 0.4), (bw * 0.94, h, 0.6), skip=("-y", "+z"))
            u += bw
    # a table of covers face up by the glass
    if d >= 3.0:
        e.box(s, "Wood", (u0 + u1) / 2, 1.9, -1.2, (w * 0.7, 0.14, 1.4))
        for k in range(int(w * 0.7 / 0.9)):
            e.box(s, rng.choice(STOCK), (u0 + u1) / 2 - w * 0.32 + k * 0.9, 2.05 + 0.1 * (k % 2), -1.2 + 0.3 * (k % 2 - 0.5), (0.65, 0.16 + 0.2 * (k % 2), 0.9),
                  skip=("-y",))


def _flowers(s, e, u0, u1, d, rng):
    """Buckets in steps up to the back wall, every one full."""
    rows = [(0.0, 1.0), (1.3, 1.9), (2.6, 2.8)] if d >= 3.0 else [(0.0, 0.8)]
    for y, back in rows:
        if y:
            e.box(s, "Wood", (u0 + u1) / 2, y - 0.08, -(back + 0.2), (u1 - u0 - 0.4, 0.16, 1.0))
        u = u0 + 0.8
        while u < u1 - 0.6:
            x, z = e.at(u, -back)
            s.cylinder(rng.choice(("Steel", "PaintTeal", "MugWhite")), (x, y, z), 0.32, 0.8, segments=6, radius_top=0.42)
            head = rng.choice(("BloomPale", "BloomMid", "BloomDeep", "PaintYellow", "PetalWhite", "BookRed", "LineOrange", "LinePurple"))
            for k in range(6):
                a, up = rng.uniform(0, math.tau), rng.uniform(0.9, 1.5)
                dd = (math.cos(a) * math.cos(up), math.sin(up), math.sin(a) * math.cos(up))
                long = rng.uniform(0.9, 1.6)
                if k % 2 == 0:
                    blade(s, rng.choice(("LeafMid", "LeafSun")), (x, y + 0.6, z), dd, long, 0.34, 0.05)
                t = (x + dd[0] * long, y + 0.6 + dd[1] * long, z + dd[2] * long)
                for q in range(2):
                    b = a + q * 1.6 + 0.4
                    blade(s, head, (t[0] - math.cos(b) * 0.2, t[1], t[2] - math.sin(b) * 0.2), (math.cos(b), 0.35, math.sin(b)), 0.34, 0.26, 0.1)
            u += rng.uniform(0.85, 1.1)


def _counter(s, e, u0, u1, d, rng):
    """A place to eat: a counter and stools, lamps over it, cups and jars on the shelf, the menu up on the wall."""
    w = u1 - u0
    mid = (u0 + u1) / 2
    e.box(s, rng.choice(("WoodPanel", "Wood")), mid, 1.75, -(d - 0.95), (w - 0.6, 3.5, 0.9), skip=("-y",))
    e.box(s, "WoodFloorDark", mid, 3.57, -(d - 1.0), (w - 0.4, 0.14, 1.25))
    e.box(s, "Wood", mid, 5.2, -(d - 0.22), (w - 0.8, 0.1, 0.4))
    u = u0 + 0.7
    while u < u1 - 0.6:
        x, z = e.at(u, -(d - 0.24))
        s.cylinder(rng.choice(("MugWhite", "GlassDark", "MugBlue", "PaintTeal", "CoatTan")), (x, 5.25, z), rng.uniform(0.1, 0.17), rng.uniform(0.3, 0.75), segments=5)
        u += rng.uniform(0.55, 0.95)
    for k in range(max(2, int(w / 1.9))):
        u = u0 + (w * (k + 0.5) / max(2, int(w / 1.9)))
        if d >= 3.0:
            x, z = e.at(u, -(d - 2.15))
            s.cylinder("Leather", (x, 2.2, z), 0.42, 0.2, segments=8)
            s.tube("BlackMetal", (x, 0.0, z), (x, 2.2, z), 0.06, 5)
        if k % 2 == 0:
            x, z = e.at(u, -(d - 1.0))
            s.tube("BlackTrim", (x, 6.4, z), (x, OPEN - 0.02, z), 0.03, 4)
            s.lathe("PanelWarm", (x, 5.85, z), [(0.1, 0.0), (0.42, 0.12), (0.4, 0.4), (0.12, 0.62)], 8)
    for k in range(int((w - 1.0) / 0.8)):
        e.box(s, "CreamTrim", u0 + 0.9 + k * 0.8, 6.9, -(d - 0.03), (0.5, 1.2, 0.03), skip=("+z",))


KINDS = {"goods": _goods, "clothes": _clothes, "books": _books, "flowers": _flowers, "counter": _counter}
WALLS = {"goods": ("PlasterLight", "TileWhite"), "clothes": ("PlasterGrey", "WoodFloor"), "books": ("WoodPanel", "WoodFloorDark"),
         "flowers": ("PlasterLight", "Slate"), "counter": ("WoodPanel", "WoodFloorDark")}
# What a shop's name says it sells (names of the venue's styles): the rest are general goods.
SELLS = {"書店": "books", "文具": "books", "靴": "clothes", "古着": "clothes", "帽子": "clothes", "花屋": "flowers", "パン": "counter",
         "カフェ": "counter", "喫茶": "counter", "果物": "goods"}


def shop(s, e, u0, u1, kind, rng, depth):
    """The open shop between u0 and u1: its room, stock, window or open front, and its light."""
    back, floor = WALLS[kind]
    e.niche(s, u0, u1, 0.0, OPEN, depth, back, back=back, floor=floor, ceiling="Ceiling")
    KINDS[kind](s, e, u0, u1, depth, rng)
    w = u1 - u0
    for k in range(2 if w > 7 else 1):
        u = (u0 + u1) / 2 + ((k - 0.5) * w * 0.46 if w > 7 else 0)
        e.box(s, "PanelWarm", u, OPEN - 0.07, -depth * 0.5, (min(2.6, w * 0.4), 0.1, 0.5), skip=("+y",))
    x, z = e.at((u0 + u1) / 2, -min(depth * 0.45, 1.5))
    lightbook.ceiling(s, (x, OPEN - lightbook.CEILING_DROP, z), (255, 216, 170) if kind in ("counter", "books") else (255, 232, 206), 12, 0.7)
    # the front: a door leaf at one end, glass over a low wall for the rest, thin frames
    door = min(3.4, w * 0.4)
    left = rng.random() < 0.5
    d0, d1 = (u0, u0 + door) if left else (u1 - door, u1)
    g0, g1 = (d1, u1) if left else (u0, d0)
    base = rng.choice(("Wood", "DarkMetal", "Slate"))
    frame = rng.choice(("BlackMetal", "Wood", "DarkMetal"))
    if kind != "flowers":  # (a florist's front stands open)
        e.quad(s, "WindowGlass", g0, g1, 1.4, OPEN, -0.3)
        e.box(s, base, (g0 + g1) / 2, 0.7, -0.15, (g1 - g0, 1.4, 0.34), skip=("-y",))
        n = max(1, round((g1 - g0) / 3.2))
        for k in range(n + 1):
            e.box(s, frame, g0 + (g1 - g0) * k / n, (1.4 + OPEN) / 2, -0.26, (0.16, OPEN - 1.4, 0.2), skip=("-y", "+y"))
        e.box(s, frame, (g0 + g1) / 2, 6.9, -0.26, (g1 - g0, 0.12, 0.18))
        if rng.random() < 0.7:  # a poster stuck inside the glass
            p = g0 + rng.uniform(0.3, max(0.35, (g1 - g0) - 1.6))
            a, b = e.at(p, -0.24), e.at(p + 1.1, -0.24)
            prints.paste(s, "Tokyo", a, b, 3.0, 4.55, e.n, rng.choice((0, 1, 3, 4)))
        e.quad(s, "WindowGlass", d0, d1, 0.0, OPEN, -0.42)
        for u in (d0 + 0.1, d1 - 0.1):
            e.box(s, frame, u, 3.7, -0.4, (0.2, 7.4, 0.16), skip=("-y",))
        e.box(s, frame, (d0 + d1) / 2, 7.4, -0.4, (door, 0.2, 0.18))
        e.box(s, frame, (d0 + d1) / 2, 0.3, -0.4, (door, 0.6, 0.14), skip=("-y",))
        e.box(s, "Steel", (d1 - 0.5) if left else (d0 + 0.5), 3.7, -0.25, (0.08, 1.7, 0.1))
        a, b = (d0 + d1) / 2 - 0.55, (d0 + d1) / 2 + 0.55
        x, z = e.at((a + b) / 2, -0.33)
        s.sign((x, 4.9, z), e.rot, 1.2, 0.5, "営業中", "GothamBlack", (250, 244, 226), (44, 74, 64))


def closed(s, e, u0, u1, style, rng, deck):
    """A shutter down in its frame: painted (a card off the deck), or plain with paper on it."""
    e.niche(s, u0, u1, 0.0, TOP, 0.35, "DarkMetal", floor="ConcreteDark", ceiling="DarkMetal")
    if rng.random() < 0.72:
        wide = u1 - u0 > 12.6  # (one picture over more than that is pulled out of shape: two shutters and a post)
        mid = (u0 + u1) / 2
        for a, b in ((u0, mid - 0.15), (mid + 0.15, u1)) if wide else ((u0, u1),):
            if not deck:
                deck.extend(rng.sample(range(9), 9))
            picture(s, "ShutterArt", e, a, b, 0.0, OPEN, -0.35, nightlife.shutter_cell(deck.pop()))
        if wide:
            e.box(s, "DarkMetal", mid, OPEN / 2, -0.2, (0.36, OPEN, 0.34), skip=("-y", "+y", "+z"))
    else:
        e.quad(s, "Shutter", u0, u1, 0.0, OPEN, -0.35)
        for _ in range(rng.randint(1, 3)):
            p, y = rng.uniform(u0 + 0.4, max(u0 + 0.5, u1 - 1.7)), rng.uniform(3.2, 5.0)
            a, b = e.at(p, -0.3), e.at(p + 1.2, -0.3)
            prints.paste(s, "Tokyo", a, b, y, y + 1.7, e.n, rng.randrange(6))
            break
    e.quad(s, "DarkMetal", u0, u1, OPEN, TOP, -0.35)
    e.box(s, "DarkMetal", (u0 + u1) / 2, OPEN + 0.35, 0.05, (u1 - u0, 0.9, 0.8))


def service(s, e, u0, u1, style, rng):
    """The way up: a steel door in a recess under a lit fanlight, letter boxes, a meter with its pipe, a buzzer."""
    clad = style["clad"]
    mid = (u0 + u1) / 2
    w = min(3.6, u1 - u0 - 0.4)
    if u1 - u0 > 6.5:
        mid = u0 + w / 2 + 0.6 if rng.random() < 0.5 else u1 - w / 2 - 0.6
    a, b = mid - w / 2, mid + w / 2
    e.quad(s, clad, u0, a, 0, TOP)
    e.quad(s, clad, b, u1, 0, TOP)
    e.quad(s, clad, a, b, 8.4, TOP)
    e.niche(s, a, b, 0.0, 8.4, 0.9, clad, back="DarkMetal", floor="Slate", ceiling=clad)
    e.box(s, rng.choice(("PaintTeal", "PaintSteel", "Steel", "Wood", "BookGreen")), mid, 3.6, -0.8, (w - 0.5, 7.2, 0.16), skip=("-y", "+z"))
    e.box(s, "Steel", b - 0.7, 3.5, -0.66, (0.12, 0.8, 0.14))
    e.box(s, "DarkMetal", mid, 1.0, -0.7, (w - 0.9, 1.2, 0.04), skip=("+z",))
    e.quad(s, "PanelWarm", a + 0.3, b - 0.3, 7.4, 8.2, -0.84)
    if rng.random() < 0.3:
        x, z = e.at(mid, 0.4)
        lightbook.facade(s, (x, 7.9, z), lightbook.facing(e.n[0], e.n[1]), (255, 206, 156), 16, 0.8)
    e.box(s, "BlackMetal", mid, 8.75, 0.3, (w + 0.8, 0.14, 1.1))
    # beside it, on whichever side has the room
    left, right = a - u0, u1 - b
    lo, hi = (u0, a) if left >= right else (b, u1)
    if hi - lo > 2.2:
        c = (lo + hi) / 2
        cols = min(4, int((hi - lo - 0.6) / 0.85))
        for i in range(cols):
            for j in range(3):
                e.box(s, "Steel", c + (i - (cols - 1) / 2) * 0.82, 3.3 + j * 0.62, 0.12, (0.76, 0.56, 0.24), skip=("+z",))
        e.box(s, "BlackMetal", c, 5.35, 0.2, (cols * 0.82 + 0.2, 0.1, 0.44))
        if hi - lo > 4.5:
            m = lo + 0.8
            e.box(s, "MugWhite", m, 6.6, 0.25, (0.8, 1.1, 0.5), skip=("+z",))
            e.box(s, "Steel", m, 3.0, 0.14, (0.14, 6.0, 0.14), skip=("-y",))
    e.box(s, "Steel", b + 0.35 if right > 0.7 else a - 0.35, 4.4, 0.05, (0.34, 0.7, 0.1), skip=("+z",))


def parade(s, e, u0, u1, style, rng, open_share, force=None):
    """Fills the ground floor of edge e from u0 to u1 with bays: open shops (about open_share of them), shutters and
    service doors, a sign board and often an awning over each. force: the kind of shop every bay is (None: mixed)."""
    from maps import buildings

    clad = style["clad"]
    length = u1 - u0
    if length < 3.2:
        e.quad(s, clad, u0, u1, 0, HEAD)
        return
    count = max(1, round((length - 0.8) / rng.choice((9.5, 10.5, 12.0))))
    # uneven widths, so no two fronts line up
    parts = [rng.uniform(0.8, 1.2) for _ in range(count)]
    unit = (length - 0.8) / sum(parts)
    deck = style.setdefault("deck", [])
    names = style.get("names") or ["喫茶 ミモザ"]
    first = style.get("fascia")
    u = u0 + 0.4
    e.quad(s, clad, u0, u, 0, TOP)
    had_door = False
    for k, part in enumerate(parts):
        a, b = u + 0.3, u + part * unit - 0.3
        e.quad(s, clad, u, a, 0, TOP)
        e.quad(s, clad, b, b + 0.3, 0, TOP)
        for p in (a, b):  # slim posts between the fronts
            e.box(s, style["trim"], p, TOP / 2, 0.08, (0.36, TOP, 0.3), skip=("-y", "+z"))
        if first and k == 0 and not style.get("named"):
            (name, tone), style["named"] = first, True  # (the building's own name once, on its main front)
        else:
            name, tone = rng.choice([n for n in names if not first or n != first[0]]), rng.choice(SIGN_TONES)
        depth = buildings.recess_depth(e, a, b, DEPTHS, 0.0, TOP) if b - a > 3.4 else None
        roll = rng.random()
        board = True
        if force or (depth and roll < open_share):
            kind = force or next((v for word, v in SELLS.items() if word in name), "goods")
            if depth is None:
                closed(s, e, a, b, style, rng, deck)
            else:
                e.quad(s, "DarkMetal", a, b, OPEN, TOP)
                shop(s, e, a, b, kind, rng, depth)
            if rng.random() < 0.7:
                awning(s, e, a - 0.1, b + 0.1, TOP + 0.05, rng.choice(AWNINGS))
        elif not had_door and (roll > 0.86 or b - a <= 3.4 or (k == count - 1 and count > 1)):
            had_door = True
            service(s, e, a, b, style, rng)
            board = False
        else:
            closed(s, e, a, b, style, rng, deck)
            if rng.random() < 0.3:
                awning(s, e, a - 0.1, b + 0.1, TOP + 0.05, rng.choice(AWNINGS), 2.0, 0.9)
        if board and not style.get("one_sign"):
            h = rng.choice((1.9, 2.3, 2.7))
            buildings.fascia(s, e, name, tone, y=TOP + 0.55 + h / 2, h=h, u0=a + rng.uniform(0, 0.6), u1=b - rng.uniform(0, 0.6))
        u = b + 0.3
    e.quad(s, clad, u, u1, 0, TOP)
    e.quad(s, clad, u0, u1, TOP, HEAD)
    e.box(s, style["trim"], (u0 + u1) / 2, HEAD - 0.3, 0.12, (u1 - u0, 0.5, 0.36), skip=("+z",))


# Lobbies --------------------------------------------------------------------------------------------------------


def lobby(s, e, style, rng):
    """The building's entrance, by what the building is: an office's lifts or its reception, a block of flats' letter
    boxes, a hotel's desk. It stands off the middle, with shops or doors either side where the wall is long."""
    from maps import buildings

    kind = {"apartment": "flats", "hotel": "hotel", "glass": "lifts"}.get(style.get("kind"), rng.choice(("lifts", "desk")))
    w = min({"flats": 8.0, "hotel": 13.0, "lifts": 12.0, "desk": 11.0}[kind], e.length - 1.6)
    room = e.length - w
    a = room / 2 if room < 9 else (0.8 if rng.random() < 0.5 else room - 0.8)
    b = a + w
    depth = buildings.recess_depth(e, a, b, (4.0, 3.0, 2.4), 0.0, 10.0) if w >= 3 else None
    if depth is None:
        parade(s, e, 0.0, e.length, style, rng, 0.45)
        return
    if style.get("fascia") and w > 5:
        buildings.fascia(s, e, *style["fascia"], y=12.6, h=1.8, u0=a, u1=b)
    side = dict(style, fascia=None)
    for lo, hi in ((0.0, a), (b, e.length)):
        parade(s, e, lo, hi, side, rng, 0.36)
    e.quad(s, style["clad"], a, b, 10.0, HEAD)
    back, wall, floor, light = {
        "lifts": ("MarbleBlack", "PlasterGrey", "MarbleBlack", (226, 236, 255)),
        "desk": ("WoodPanel", "PlasterLight", "MarbleWhite", (255, 222, 180)),
        "flats": ("FacadeTileGrey", "PlasterLight", "Slate", (255, 214, 164)),
        "hotel": ("Damask", "WoodPanel", "MarbleBlack", (255, 206, 150)),
    }[kind]
    e.niche(s, a, b, 0.0, 10.0, depth, wall, back=back, floor=floor, ceiling="Ceiling")
    mid = (a + b) / 2
    # the front: tall panes, a pair of doors with long pulls, a mat inside
    e.quad(s, "WindowGlass", a, b, 0, 10.0, -0.3)
    metal = "Brass" if kind == "hotel" else "DarkMetal"
    n = max(2, round(w / 3.4))
    for k in range(n + 1):
        e.box(s, metal, a + w * k / n, 5.0, -0.22, (0.2, 10.0, 0.26), skip=("-y",))
    e.box(s, metal, mid, 7.6, -0.22, (w, 0.22, 0.24))
    e.box(s, metal, mid, 0.15, -0.22, (w, 0.3, 0.2), skip=("-y",))
    for du in (-0.35, 0.35):
        e.box(s, "Steel" if kind != "hotel" else "Brass", mid + du, 3.8, -0.06, (0.1, 2.6, 0.12))
    e.box(s, "Rubber", mid, 0.12, -1.1, (min(5.0, w - 1.0), 0.05, 1.3), skip=("-y",))
    if kind == "lifts":
        for du in ((-w / 5, w / 5) if w > 8 else (0.0,)):
            for half in (-0.95, 0.95):
                e.box(s, "Steel", mid + du + half, 3.7, -(depth - 0.08), (1.84, 7.2, 0.12), skip=("+z", "-y"))
            e.box(s, "Brass", mid + du, 7.5, -(depth - 0.1), (4.3, 0.24, 0.24), skip=("+z",))
            for sd in (-2.05, 2.05):
                e.box(s, "Brass", mid + du + sd, 3.7, -(depth - 0.1), (0.24, 7.4, 0.24), skip=("+z", "-y"))
            x, z = e.at(mid + du, -(depth - 0.25))
            s.sign((x, 8.2, z), e.rot, 0.9, 0.6, rng.choice(("1", "3", "5", "7")), "GothamBlack", (255, 170, 70), (12, 12, 14))
        e.box(s, "Steel", mid, 4.0, -(depth - 0.05), (0.4, 0.9, 0.1), skip=("+z",))
        e.box(s, "Leather", a + 1.0, 1.4, -depth / 2 - 0.2, (1.2, 0.5, depth - 1.6))
        e.box(s, "BlackMetal", a + 1.0, 0.6, -depth / 2 - 0.2, (0.9, 1.1, depth - 2.0), skip=("-y",))
    elif kind == "flats":
        cols = int((w * 0.5) / 0.95)
        for i in range(cols):
            for j in range(4):
                e.box(s, "Steel", a + 0.9 + i * 0.95, 2.4 + j * 0.8, -(depth - 0.2), (0.88, 0.73, 0.4), skip=("+z",))
                e.box(s, "BlackTrim", a + 0.9 + i * 0.95, 2.6 + j * 0.8, -(depth - 0.42), (0.6, 0.08, 0.05), skip=("+z",))
        e.quad(s, "PanelWarm", b - 3.0, b - 0.8, 0.2, 7.4, -(depth - 0.05))
        e.box(s, "Wood", b - 1.9, 3.7, -(depth - 0.12), (0.14, 7.2, 0.14), skip=("+z",))
        e.box(s, "Wood", b - 1.9, 7.4, -(depth - 0.12), (2.5, 0.2, 0.2), skip=("+z",))
        p, q = e.at(a + 0.9, -(depth - 0.05)), e.at(a + 2.1, -(depth - 0.05))
        prints.paste(s, "Tokyo", p, q, 6.2, 7.9, e.n, 1)
        x, z = e.at(a + 1.0, -1.5)
        plant(s, x, z, rng, size=0.8, pot="BrickRed")
    else:
        c = min(7.0, w - 3.0)
        off = rng.choice((-1, 1)) * (w - c) / 2 * 0.5
        e.box(s, "WoodPanel" if kind == "hotel" else "MarbleWhite", mid + off, 1.8, -(depth - 1.0), (c, 3.6, 1.2), skip=("-y",))
        e.box(s, "MarbleBlack", mid + off, 3.66, -(depth - 1.0), (c + 0.3, 0.14, 1.5))
        x, z = e.at(mid + off - c / 3, -(depth - 1.1))
        s.lathe("Brass", (x, 3.73, z), [(0.3, 0.0), (0.08, 0.1), (0.06, 0.9), (0.0, 0.95)], 9)
        s.lathe("PanelWarm", (x, 4.5, z), [(0.42, 0.0), (0.26, 0.55), (0.0, 0.56)], 10)
        for k in range(int(c / 0.7)):  # the key rack, or the tenants' plates
            for j in range(3):
                e.box(s, "Brass" if kind == "hotel" else "Steel", mid + off - c / 2 + 0.5 + k * 0.7, 5.4 + j * 0.7, -(depth - 0.06),
                      (0.42, 0.42, 0.08), skip=("+z",))
        far = a + 1.3 if off > 0 else b - 1.3
        x, z = e.at(far, -1.5)
        plant(s, x, z, rng)
        if kind == "hotel":
            for du in (-w / 4, w / 4):
                x, z = e.at(mid + du, -depth / 2)
                s.tube("Brass", (x, 8.6, z), (x, 9.98, z), 0.04, 5)
                s.lathe("PanelWarm", (x, 7.4, z), [(0.0, 0.0), (0.5, 0.2), (0.62, 0.62), (0.5, 1.04), (0.0, 1.24)], 12)
    for du in (-w / 4, w / 4):
        e.box(s, "PanelCool" if kind == "lifts" else "PanelWarm", mid + du, 9.93, -depth / 2, (1.6, 0.08, 0.7), skip=("+y",))
    x, z = e.at(mid, -min(depth / 2, 1.6))
    lightbook.ceiling(s, (x, 9.9 - lightbook.CEILING_DROP, z), light, 14, 0.7)
    # the canopy: across an alley from another door it takes half the way over at most, so the two never meet
    deep = min(4.0, max(1.0, buildings.clear_ahead(e, a - 1.0, b + 1.0, buildings.CANOPY_ROOM) / 2 - 0.1))
    lo, hi = max(0.1, a - 0.8), min(e.length - 0.1, b + 0.8)
    e.box(s, metal if kind == "hotel" else style["trim"], (lo + hi) / 2, 10.6, deep / 2, (hi - lo, 0.5, deep), skip=("+z",))
    for k in range(max(2, int(w / 4))):
        u = a + w * (k + 0.5) / max(2, int(w / 4))
        e.box(s, "PanelWarm", u, 10.33, deep * 0.6, (0.7, 0.06, 0.7), skip=("+y",))
    e.cover(s, mid, 10.6, deep / 2, (hi - lo, 0.8, deep))


# Walls nobody opens ------------------------------------------------------------------------------------------------


def unit(s, e, u, y, rng=None):
    """An air conditioner on its brackets: the case, the dark fan, the pipe into the wall."""
    e.box(s, "MugWhite", u, y, 0.5, (2.2, 1.6, 0.9), skip=("+z",))
    e.quad(s, "DarkMetal", u - 0.95, u + 0.35, y - 0.6, y + 0.6, 0.99)
    e.box(s, "BlackMetal", u, y - 0.86, 0.45, (1.7, 0.12, 0.9))
    e.box(s, "CreamTrim", u + 1.25, y + 1.0, 0.12, (0.16, 2.4, 0.16), skip=("+z",))


def drainpipe(s, e, u, y0, y1):
    e.box(s, "PipeSteel", u, (y0 + y1) / 2, 0.22, (0.32, y1 - y0, 0.32), skip=("-y", "+y"))
    y = y0 + 3.0
    while y < y1:
        e.box(s, "DarkMetal", u, y, 0.22, (0.5, 0.16, 0.46), skip=("+z",))
        y += 8.0


def blank(s, e, y0, y1, clad, rng):
    """A plain side wall as people see it down an alley: a drainpipe, conduits to a box, air conditioners, a vent."""
    e.quad(s, clad, 0, e.length, y0, y1)
    if e.length < 5 or y0 > 1:
        return
    drainpipe(s, e, 0.9 if rng.random() < 0.5 else e.length - 0.9, y0, y1)
    u = 3.0
    while u < e.length - 3.0:
        roll = rng.random()
        if roll < 0.35:
            unit(s, e, u, rng.uniform(7.6, 9.4))
        elif roll < 0.55:
            e.box(s, "Steel", u, 4.6, 0.2, (1.3, 2.0, 0.4), skip=("+z",))
            e.box(s, "PipeSteel", u, (5.6 + y1) / 2, 0.12, (0.14, y1 - 5.6, 0.14), skip=("+z",))
        elif roll < 0.75:
            a, b = e.at(u - 0.6, 0.04), e.at(u + 0.6, 0.04)
            prints.paste(s, "Tokyo", a, b, 3.6, 5.3, e.n, rng.randrange(6))
        elif roll < 0.9:
            e.box(s, "DarkMetal", u, 8.4, 0.12, (2.0, 1.4, 0.24), skip=("+z",))
            for k in range(4):
                e.box(s, "Steel", u, 7.95 + k * 0.3, 0.27, (1.8, 0.08, 0.12), skip=("+z",))
        u += rng.uniform(4.5, 7.5)


def mural(s, e, u0, u1, y0, y1, index, out=0.05):
    picture(s, "WallArt", e, u0, u1, y0, y1, out, nightlife.wall_cell(index % 4))
