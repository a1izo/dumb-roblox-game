"""Buildings for the big map scenes, at real scale: a ground floor of 14 studs and 12 studs for
every floor above it (a player is about 5.2 studs tall).

A building is given as the plans give it: a footprint polygon [(x, z)], a number of floors, a kind
and a style (see STYLE_KEYS below; venues/tokyo/plan.py sets them per building). build() makes:

- the body: every wall of the footprint, dressed in the style's cladding with windows sized to
  12-stud floors (recessed glass, frames and sills; lit, cool, curtained or dark rooms), floor
  bands, corner piers. Walls hidden against a neighbour stay plain, as blank side walls do.
- the ground floor: shutters, lit display windows or a lobby, with a fascia sign; or nothing when
  the building holds an interior (venues build the room there, with its doors).
- the roof: parapet, roof deck and rooftop plant (water tanks, AC units, a stair hut, antennas,
  billboards), and signs: stacked vertical signs on a corner, fascia and rooftop signs (the
  game draws their words).
- colliders: the solid body (from the first floor up where there is an interior).

massing() still draws a plain block at true height (layout reviews); far() a cheap block for the
city beyond the map.
"""

import math
import random

from maps import city, lightbook, nightlife, shopfronts
from maps import geo2d as g2

FLOOR_GF = 14.0
FLOOR_UP = 12.0
# Spaces the stacked vertical signs keep out of, (footprint, y0, y1): a venue's roofs over a street (Tokyo's
# arcade). A sign whose box would cross one is left out of its stack. Venues fill it before their buildings.
KEEP_OUT = []
SILL = 3.0  # window sill above the floor
HEAD = 9.6  # window head above the floor
ROOM_DEPTH = 3.0  # the rooms behind the low windows
ROOMS_BELOW = 38.0  # windows whose sill is lower than this get a room behind clear glass
CORE_INSET = 4.5  # the dark core inside every body (deeper than any room or shop set)
PIER_SOLID = 16.0  # how high a corner pier is solid from the ground (above, nobody reaches)

STYLE_KEYS = (
    "clad",  # cladding material of the upper floors
    "trim",  # frames, bands, parapet caps
    "windows",  # "punched", "band", "curtain", "balcony", "tin"
    "bay",  # window bay width
    "lit",  # share of lit rooms
    "ground",  # "shutters", "display", "lobby", "interior", "tin"
    "fascia",  # (text, colour) for the ground floor's sign
    "vsign",  # [(text, colour), ...] stacked vertical signs on a front corner
    "roof",  # rooftop items: "tank", "ac", "hut", "antenna", ("billboard", text, colour)
    "screen",  # a giant screen on the front: (width, height)
)

SIGN_COLOURS = {
    "white": ((244, 240, 230), (24, 24, 28)),
    "yellow": ((250, 214, 70), (30, 24, 20)),
    "red": ((210, 30, 40), (255, 250, 240)),
    "pink": ((250, 110, 190), (255, 255, 255)),
    "blue": ((40, 110, 220), (255, 255, 255)),
    "green": ((40, 170, 100), (255, 255, 255)),
    "orange": ((250, 140, 40), (30, 20, 16)),
    "purple": ((150, 70, 200), (255, 255, 255)),
    "cyan": ((60, 210, 240), (20, 24, 30)),
    "black": ((24, 24, 28), (250, 214, 70)),
    # Quieter boards, so a street is not all of one shout.
    "wood": ((78, 50, 34), (246, 228, 192)),
    "navy": ((28, 42, 78), (240, 236, 222)),
    "forest": ((34, 74, 58), (244, 236, 212)),
    "char": ((40, 40, 44), (236, 232, 222)),
    "cream": ((236, 224, 196), (58, 40, 30)),
    "wine": ((96, 30, 40), (244, 230, 206)),
}


def height(floors):
    return FLOOR_GF + FLOOR_UP * (floors - 1)


def floor_levels(floors):
    """The height of every floor above the ground floor."""
    return [FLOOR_GF + FLOOR_UP * k for k in range(floors - 1)]


def grow(poly, d):
    """The polygon pushed outward by d (mitred corners)."""
    p = g2.ccw(poly)
    n = len(p)
    out = []
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        e0 = (b[0] - a[0], b[1] - a[1])
        e1 = (c[0] - b[0], c[1] - b[1])
        l0, l1 = math.hypot(*e0), math.hypot(*e1)
        # Counter-clockwise in the math plane: outside is to the right of each edge.
        n0 = (e0[1] / l0, -e0[0] / l0)
        n1 = (e1[1] / l1, -e1[0] / l1)
        m = (n0[0] + n1[0], n0[1] + n1[1])
        ml = math.hypot(*m)
        if ml < 1e-6:
            out.append((b[0] + n0[0] * d, b[1] + n0[1] * d))
            continue
        m = (m[0] / ml, m[1] / ml)
        k = d / max(0.25, m[0] * n0[0] + m[1] * n0[1])
        out.append((b[0] + m[0] * k, b[1] + m[1] * k))
    return out


class Edge:
    """One wall of a footprint: from a to b, running t, facing out along n (x, z)."""

    def __init__(self, a, b):
        self.a, self.b = a, b
        self.length = math.dist(a, b)
        self.t = ((b[0] - a[0]) / self.length, (b[1] - a[1]) / self.length)
        self.n = (self.t[1], -self.t[0])
        self.rot = g2.rot_of(self.t)
        self.party = 0.0  # height up to which a neighbour hides it (0: open)
        self.front = False
        self.recesses = None  # the building's Recesses (set by build)
        # (Set by build: the wall's own material, the neighbours close enough to stand in front of its windows,
        # and [(u0, u1, y0, y1)] of what is fixed on it over them: the giant screen, the vertical signs.)
        self.clad = None
        self.near = ()
        self.near_far = ()  # (...and those close enough to meet an awning)
        self.blocks = []

    def at(self, u, depth=0.0):
        return (self.a[0] + self.t[0] * u + self.n[0] * depth, self.a[1] + self.t[1] * u + self.n[1] * depth)

    def quad(self, s, mat, u0, u1, y0, y1, depth=0.0):
        """A face on the wall plane (pushed out by depth), facing out."""
        if u1 - u0 < 0.01 or y1 - y0 < 0.01:
            return
        city.vquad(s, mat, self.at(u0, depth), self.at(u1, depth), y0, y1, self.n)

    def box(self, s, mat, u, y, depth, size, skip=()):
        """A box on the wall: size (along, up, out), centred at u, y and depth out from the wall."""
        x, z = self.at(u, depth)
        s.box(mat, (x, y, z), size, self.rot, skip=skip)

    def cover(self, s, u, y, depth, size, amount=1.0):
        """A box that shelters from rain and snow (an awning): like box, but invisible and not solid."""
        x, z = self.at(u, depth)
        s.cover((x, y, z), size, self.rot, amount)

    def niche(self, s, u0, u1, y0, y1, depth, side, back=None, floor=None, ceiling=None, front=0.0):
        """A closed recess in the wall from u0 to u1 and y0 to y1, from `front` back to `depth`
        (both measured into the wall): jambs, and a back, floor and soffit when given, every face
        looking into it, so nothing behind the wall can show through."""
        p0, p1 = self.at(u0, -front), self.at(u1, -front)
        q0, q1 = self.at(u0, -depth), self.at(u1, -depth)
        city.vquad(s, side, p0, q0, y0, y1, self.t)
        city.vquad(s, side, p1, q1, y0, y1, (-self.t[0], -self.t[1]))
        if ceiling:
            city.down_face(s, ceiling, [p0, q0, q1, p1], y1)
        if floor:
            # At street level the sidewalk runs on under the building: sit a hair over it.
            city.up_face(s, floor, [p0, p1, q1, q0], y0 + (0.09 if abs(y0) < 0.05 else 0.0))
        if back:
            self.quad(s, back, u0, u1, y0, y1, -depth)


def edges_of(poly):
    p = g2.ccw(poly)
    out = []
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        if math.dist(a, b) > 0.3:
            out.append(Edge(a, b))
    return out


class Recesses:
    """Everything set back into one building's walls (rooms behind clear glass, shop sets, lobbies,
    doorways, shutters): each must stay inside the footprint and clear of all the others at its
    height, or it would show through a wall round a corner (from behind, so as a hole) or cross
    another room. Where a recess does not fit, it is trimmed at its ends as far as allowed, made
    shallower, or not made at all (the caller closes the opening another way)."""

    def __init__(self, poly):
        self.poly = g2.ccw(poly)
        self.inner = grow(self.poly, -0.1)
        self.placed = []  # (convex quad, y0, y1)

    def fits(self, quad, y0, y1):
        q = g2.ccw(quad)
        want = abs(g2.area(q))
        if want < 1e-4:
            return False
        # Its back corners well inside (its front lies on the wall itself).
        if not all(g2.contains(self.inner, p) for p in quad[2:]):
            return False
        inside = g2.intersect(self.poly, q)
        if not inside or abs(g2.area(inside)) < want - 0.02:
            return False
        for other, a, b in self.placed:
            if y0 < b - 0.01 and a < y1 - 0.01:
                hit = g2.intersect(other, q)
                if hit and abs(g2.area(hit)) > 0.02:
                    return False
        return True

    def take(self, e, u0, u1, depth, y0, y1, need=None):
        """Claims the recess from u0 to u1 along edge e, `depth` into its wall (from the wall's
        face), y0 to y1 high. need (n0, n1): what must stay covered when trimming its ends (the
        opening in front of it). Returns the (u0, u1) claimed, or None."""
        n0, n1 = need if need else (u0, u1)
        lefts = [0.0]
        while u0 + lefts[-1] + 0.25 <= n0 + 1e-6:
            lefts.append(lefts[-1] + 0.25)
        rights = [0.0]
        while u1 - rights[-1] - 0.25 >= n1 - 1e-6:
            rights.append(rights[-1] + 0.25)
        for a, b in sorted(((u0 + i, u1 - j) for i in lefts for j in rights), key=lambda ab: ab[0] - ab[1]):
            quad = [e.at(a, 0.0), e.at(b, 0.0), e.at(b, -depth), e.at(a, -depth)]
            if self.fits(quad, y0, y1):
                self.placed.append((g2.ccw(quad), y0, y1))
                return (a, b)
        return None

    def deepest(self, e, u0, u1, depths, y0, y1):
        """The first of `depths` at which the recess u0..u1 fits whole (claimed), or None."""
        for depth in depths:
            if self.take(e, u0, u1, depth, y0, y1) is not None:
                return depth
        return None


def recess(e, u0, u1, depth, y0, y1, need=None):
    """Recesses.take on e's building (anything goes when the edge belongs to no building)."""
    if e.recesses is None:
        return (u0, u1)
    return e.recesses.take(e, u0, u1, depth, y0, y1, need)


def recess_depth(e, u0, u1, depths, y0, y1):
    if e.recesses is None:
        return depths[0]
    return e.recesses.deepest(e, u0, u1, depths, y0, y1)


# Windows -------------------------------------------------------------------------------------------


def room_light(rng, lit):
    """What a window shows: a lit room, a cool-lit one (TV, office), curtains, or darkness."""
    r = rng.random()
    if r < lit * 0.7:
        return "lit"
    if r < lit:
        return "cool"
    if r < lit + 0.12:
        return "curtain"
    return "dark"


def room_picture(s, e, u0, u1, y0, y1, out, look, rng):
    """A lit room seen through a window: one of the sixteen painted for it (nightlife.WindowRooms), cropped to it."""
    pool = {"lit": nightlife.WARM, "cool": nightlife.COOL, "curtain": nightlife.CURTAIN}[look]
    shopfronts.picture(s, "WindowRooms", e, u0, u1, y0, y1, out, nightlife.room_cell(rng.choice(pool), u1 - u0, y1 - y0))


SET_BACK = 0.7  # how far behind its glass a low window's room starts


class _Void:
    """A scene that keeps nothing: a covered window is still worked out against it, so it draws its
    random look and takes its recess like any other and the windows after it stay as they were."""

    def __getattr__(self, name):
        return lambda *args, **kwargs: None


# A neighbour standing this close in front of a wall (or against it) covers its windows: a window there
# would look at a wall a stud away, or run on behind the neighbour's corner.
COVER_REACH = (0.6, 1.2, 1.8)
CANOPY_ROOM = 9.0  # how far ahead of a door the space its canopy may take is looked at


def covered(e, u0, u1, y0, y1):
    """True when something stands in front of the window u0..u1, y0..y1 on edge e: a neighbour
    (taller than its sill) within COVER_REACH, or what is fixed on the wall (e.blocks)."""
    for a, b, lo, hi in e.blocks:
        if u0 < b and u1 > a and y0 < hi and y1 > lo:
            return True
    for k in range(5):
        u = u0 + 0.1 + (u1 - u0 - 0.2) * k / 4
        for out in COVER_REACH:
            p = e.at(u, out)
            if any(h > y0 + 0.5 and g2.contains(poly, p) for poly, h in e.near):
                return True
    return False


def joined_ends(e, tall):
    """[start, end]: whether a neighbour taller than `tall` carries on past each end of edge e (in
    line with its wall, or across it, either side of it)."""
    out = []
    for u, step in ((0.0, -1.0), (e.length, 1.0)):
        points = (e.at(u + step * 0.3, 0.3), e.at(u + step * 0.3, -0.3))
        out.append(any(h > tall and g2.contains(poly, p) for poly, h in e.near for p in points))
    return out


def clear_ahead(e, u0, u1, reach):
    """How far out from edge e (between u0 and u1) the nearest neighbour stands, up to `reach`."""
    out = 0.5
    while out < reach:
        for k in range(5):
            p = e.at(u0 + (u1 - u0) * k / 4, out)
            if any(g2.contains(poly, p) for poly, _ in e.near_far):
                return out
        out += 0.5
    return reach


def band(s, e, mat, y, out, size, over, back, tall=None):
    """A box along edge e (size: (up, out)), `over` past each end, round the corner; but at an end
    where a neighbour taller than `tall` (y) carries on, `back` short of it, clear of whatever band
    runs along the neighbour's wall at the same height (in the same plane the two would flicker); and
    nowhere a neighbour that tall stands against the wall (it would lie inside it)."""
    tall = y if tall is None else tall
    joined = joined_ends(e, tall)
    count = max(1, int(e.length / 0.25))
    against = [any(h > tall and g2.contains(poly, e.at(e.length * k / count, 0.4)) for poly, h in e.near)
               for k in range(count + 1)]
    k = 0
    while k <= count:
        if against[k]:
            k += 1
            continue
        k0 = k
        while k <= count and not against[k]:
            k += 1
        k1 = k - 1
        lo, hi = e.length * k0 / count, e.length * k1 / count
        lo = lo + back if k0 > 0 or joined[0] else lo - over
        hi = hi - back if k1 < count or joined[1] else hi + over
        if hi - lo > 0.1:
            e.box(s, mat, (lo + hi) / 2, y, out, (hi - lo, size[0], size[1]))


def window(s, e, u0, u1, y0, y1, frame, rng, lit, depth=0.45, sill=True, mullion=True, room=False, reach=0.5,
           level=None):
    """A recessed window between u0..u1 and y0..y1 on edge e, the glass set `depth` back: a picture of
    a lit room (behind clear glass with `room`), or dark glass. Where something covers it (covered), the wall goes on
    plain instead ("covered")."""
    if e.clad and not isinstance(s, _Void) and covered(e, u0, u1, y0, y1):
        window(_Void(), e, u0, u1, y0, y1, frame, rng, lit, depth, sill, mullion, room, reach, level)
        e.quad(s, e.clad, u0, u1, y0, y1)
        return "covered"
    look = room_light(rng, lit)
    if look == "dark":
        e.quad(s, "WindowDark", u0, u1, y0, y1, -depth)
    elif room and recess(e, u0, u1, depth + SET_BACK, y0, y1) is not None:
        # Near enough to look into: the glass, and the room a little way behind it.
        e.quad(s, "WindowGlass", u0, u1, y0, y1, -depth)
        e.niche(s, u0, u1, y0, y1, depth + SET_BACK, frame, floor=frame, ceiling=frame, front=depth)
        room_picture(s, e, u0, u1, y0, y1, -depth - SET_BACK, look, rng)
    else:
        room_picture(s, e, u0, u1, y0, y1, -depth, look, rng)
    # Reveals: the jambs and head of the opening, facing into it (and the bottom where no sill
    # covers it).
    p0, p1 = e.at(u0), e.at(u1)
    q0, q1 = e.at(u0, -depth), e.at(u1, -depth)
    city.vquad(s, frame, p0, q0, y0, y1, e.t)
    city.vquad(s, frame, p1, q1, y0, y1, (-e.t[0], -e.t[1]))
    city.down_face(s, frame, [p0, q0, q1, p1], y1)
    if sill:
        # (Far up, only the faces the street sees: the sill's front and underside.)
        e.box(s, frame, (u0 + u1) / 2, y0 - 0.12, 0.1, (u1 - u0 + 0.5, 0.24, 0.9 + depth),
              skip=("+z", "-x", "+x") if y0 > 36 else ("+z",))
    else:
        city.up_face(s, frame, [p0, p1, q1, q0], y0)
    if mullion and u1 - u0 > 3.2:
        e.box(s, frame, (u0 + u1) / 2, (y0 + y1) / 2, -depth + 0.08, (0.18, y1 - y0, 0.16),
              skip=("+z", "+y", "-y", "-x", "+x") if y0 > 36 else ("+z", "+y", "-y"))
    return look


# Walls ----------------------------------------------------------------------------------------------


def plain_wall(s, e, y0, y1, mat):
    e.quad(s, mat, 0, e.length, y0, y1)


def bays(length, bay, margin=1.4):
    """Window bays along a wall: [(u0, u1)] of each bay (between piers)."""
    usable = length - 2 * margin
    if usable <= 2.5:
        return []
    count = max(1, int(usable / bay))
    width = usable / count
    return [(margin + k * width, margin + (k + 1) * width) for k in range(count)]


def room_at(style, sill_y):
    """Whether a window with its sill at sill_y gets a room behind clear glass: the low floors,
    above any real room of an interior (build() sets rooms_from)."""
    return style.get("rooms_from", 0.0) <= sill_y - SILL < ROOMS_BELOW - SILL and sill_y < ROOMS_BELOW


def punched(s, e, y0, y1, levels, style, rng):
    """Walls with a window in every bay of every floor."""
    clad, trim = style["clad"], style["trim"]
    bay = style.get("bay", 7.0)
    win = min(bay - 1.6, style.get("win", 4.6))
    spans = bays(e.length, bay)
    if not spans:
        plain_wall(s, e, y0, y1, clad)
        return
    for k, level in enumerate(levels):
        top = levels[k + 1] if k + 1 < len(levels) else y1
        wy0, wy1 = level + SILL, min(level + HEAD, top - 1.0)
        # Wall strips below and above the windows, piers between them.
        e.quad(s, clad, 0, e.length, level, wy0)
        e.quad(s, clad, 0, e.length, wy1, top)
        cursor = 0.0
        for u0, u1 in spans:
            mid = (u0 + u1) / 2
            w0, w1 = mid - win / 2, mid + win / 2
            e.quad(s, clad, cursor, w0, wy0, wy1)
            look = window(s, e, w0, w1, wy0, wy1, trim, rng, style.get("lit", 0.45), room=room_at(style, wy0))
            cursor = w1
            if look != "covered" and k < 3 and win > 2.6 and rng.random() < 0.2:
                shopfronts.unit(s, e, mid, wy0 - 1.35)  # (a machine under every fifth window, as they are)
        e.quad(s, clad, cursor, e.length, wy0, wy1)
        # A band at the floor line.
        band(s, e, trim, level + 0.15, 0.15, (0.3, 0.3), 0.15, 0.35)


def ribbon(s, e, y0, y1, levels, style, rng):
    """Continuous window bands between projecting floor slabs (offices)."""
    clad, trim = style["clad"], style["trim"]
    pane = style.get("bay", 4.0)
    for k, level in enumerate(levels):
        top = levels[k + 1] if k + 1 < len(levels) else y1
        wy0, wy1 = level + 3.4, min(level + 10.4, top - 0.8)
        e.quad(s, clad, 0, e.length, level, wy0)
        e.quad(s, clad, 0, e.length, wy1, top)
        # The slab: its underside a hair over the floor line, where a punched neighbour's band has its own.
        slab = (clad, level + 0.425, 0.45, (0.75, 0.9), 0.45, 0.95)
        if e.length < 3.0:
            band(s, e, *slab)
            e.quad(s, clad, 0, e.length, wy0, wy1)
            continue
        e.quad(s, clad, 0, 0.8, wy0, wy1)
        e.quad(s, clad, e.length - 0.8, e.length, wy0, wy1)
        # Panes of (about) `pane` studs filling the band exactly, so no slit is left at its end.
        count = max(1, round((e.length - 1.6) / pane))
        width = (e.length - 1.6) / count
        open_ = 0
        for i in range(count):
            u, u1 = 0.8 + width * i, 0.8 + width * (i + 1)
            look = window(s, e, u, u1, wy0, wy1, trim, rng, style.get("lit", 0.5), depth=0.3, sill=False,
                          mullion=False, room=room_at(style, wy0), reach=0.0)
            if look != "covered":
                open_ += 1
                e.box(s, trim, u1, (wy0 + wy1) / 2, 0.02, (0.25, wy1 - wy0, 0.25), skip=("+z", "+y", "-y"))
        if open_:
            # (None where every pane of the floor is covered: in a slot a stud wide it would run into the
            # neighbour's.)
            band(s, e, *slab)


def curtain(s, e, y0, y1, levels, style, rng):
    """A glass curtain wall: a mullion grid over tinted glass, some floors lit behind it."""
    trim = style["trim"]
    lit = style.get("lit", 0.35)
    e.quad(s, "GlassDark", 0, e.length, y0, y1)
    e.quad(s, "CoreDark", 0, e.length, y0, y1, -0.6)
    for k, level in enumerate(levels):
        top = levels[k + 1] if k + 1 < len(levels) else y1
        e.box(s, trim, e.length / 2, level + 0.3, 0.15, (e.length, 0.6, 0.3))
        # (Room by room, two bays each: a floor lit end to end in one flat sheet was a white slab in the sky.)
        rooms = max(1, round((e.length - 1.2) / 7.0)) if e.length > 2.0 else 0
        busy = rng.random() < lit * 1.3
        for i in range(rooms):
            if rng.random() < (0.75 if busy else 0.12):
                w = (e.length - 1.2) / rooms
                room_picture(s, e, 0.6 + w * i, 0.6 + w * (i + 1), level + 1.2, top - 1.2, -0.05,
                             "cool" if rng.random() < 0.75 else "lit", rng)
    step = style.get("bay", 4.0)
    count = max(1, round(e.length / step))
    for i in range(count + 1):
        e.box(s, trim, e.length * i / count, (y0 + y1) / 2, 0.15, (0.35, y1 - y0, 0.3))


def balconies(s, e, y0, y1, levels, style, rng):
    """Flats: a balcony across each bay of every floor, sliding doors behind, AC units and some
    washing hung out."""
    clad, trim = style["clad"], style["trim"]
    bay = style.get("bay", 9.0)
    spans = bays(e.length, bay, margin=0.8)
    if not spans:
        plain_wall(s, e, y0, y1, clad)
        return
    for k, level in enumerate(levels):
        top = levels[k + 1] if k + 1 < len(levels) else y1
        head = min(top, level + 9.8)
        e.quad(s, clad, 0, e.length, level, level + 1.0)
        e.quad(s, clad, 0, e.length, head, top)
        cursor = 0.0
        for u0, u1 in spans:
            e.quad(s, clad, cursor, u0 + 0.6, level + 1.0, head)
            window(s, e, u0 + 0.6, u1 - 0.6, level + 1.0, head, trim, rng, style.get("lit", 0.45), depth=0.4,
                   sill=False, room=room_at(style, level + 1.0 + SILL), level=level + 1.0)
            cursor = u1 - 0.6
            mid = (u0 + u1) / 2
            width = u1 - u0 - 0.4
            e.box(s, "ConcreteDark", mid, level + 0.4, 1.6, (width, 0.8, 3.2))
            e.box(s, style.get("panel", clad), mid, level + 2.1, 3.1, (width, 2.6, 0.25))
            e.box(s, trim, mid, level + 3.6, 3.1, (width, 0.2, 0.3))
            if rng.random() < 0.6:
                e.box(s, "WhiteTrim", u0 + 1.6, level + 1.9, 1.2, (2.2, 1.8, 1.0))  # AC unit
            if rng.random() < 0.3:
                e.box(s, rng.choice(("FabricRed", "CreamTrim", "Fabric")), mid + 1.0, level + 5.0, 2.4,
                      (3.0, 1.8, 0.1))  # washing
        e.quad(s, clad, cursor, e.length, level + 1.0, head)


def tin(s, e, y0, y1, levels, style, rng):
    """Yokocho upper floors: tin or boards, a small window per bay."""
    clad, trim = style["clad"], style["trim"]
    for k, level in enumerate(levels):
        top = levels[k + 1] if k + 1 < len(levels) else y1
        e.quad(s, clad, 0, e.length, level, level + 4.0)
        e.quad(s, clad, 0, e.length, level + 8.5, top)
        u = 0.0
        for u0, u1 in bays(e.length, 6.0, margin=1.0):
            mid = (u0 + u1) / 2
            e.quad(s, clad, u, mid - 1.6, level + 4.0, level + 8.5)
            window(s, e, mid - 1.6, mid + 1.6, level + 4.0, level + 8.5, trim, rng, style.get("lit", 0.55), depth=0.3,
                   room=room_at(style, level + 4.0))
            u = mid + 1.6
        e.quad(s, clad, u, e.length, level + 4.0, level + 8.5)


FACADES = {"punched": punched, "band": ribbon, "curtain": curtain, "balcony": balconies, "tin": tin}


# The ground floor ---------------------------------------------------------------------------------------


def fascia(s, e, text, colour, y=11.4, h=3.0, u0=None, u1=None):
    """A lit shop sign board across a ground floor, the words drawn by the game."""
    u0 = 0.6 if u0 is None else u0
    u1 = e.length - 0.6 if u1 is None else u1
    # Only along the stretch no neighbour stands in front of: the longest clear run. A neighbour within 1.8
    # studs counts (as for windows: covered), and right at the wall a stud wider than its walls (its corner
    # piers and its own fascia stand out that far). (Across a neighbour's corner, or into the slot between
    # two buildings, the board went on behind them, its words cut off.)
    tall = [poly for poly, top in e.near if top > y - h / 2]
    around = [grow(poly, 1.0) for poly in tall]
    runs, start, u = [], None, u0
    while u <= u1 + 1e-6:
        blocked = (any(g2.contains(poly, e.at(u, 0.3)) for poly in around)
                   or any(g2.contains(poly, e.at(u, out)) for poly in tall for out in COVER_REACH))
        if not blocked and start is None:
            start = u
        if (blocked or u + 0.25 > u1 + 1e-6) and start is not None:
            runs.append((start, u - 0.25 if blocked else u))
            start = None
        u += 0.25
    if not runs:
        return
    r0, r1 = max(runs, key=lambda r: r[1] - r[0])
    if (r0, r1) != (u0, u1) and r1 - r0 < u1 - u0 - 0.1:
        u0, u1 = (r0 + 0.2 if r0 > u0 else r0), (r1 - 0.2 if r1 < u1 else r1)
    if u1 - u0 < 2.0:
        return
    bg, fg = SIGN_COLOURS.get(colour, SIGN_COLOURS["white"])
    # (Its back lies on the wall: left out, as where a door's canopy runs through it the two would flicker.)
    e.box(s, "BlackTrim", (u0 + u1) / 2, y, 0.35, (u1 - u0, h + 0.3, 0.7), skip=("+z",))
    x, z = e.at((u0 + u1) / 2, 0.75)
    s.sign((x, y, z), e.rot, u1 - u0 - 0.6, h - 0.4, text, "GothamBlack", fg, bg, glow=bg)
    lightbook.sign_glow(s, (x, y, z), e.rot, bg, (u1 - u0 - 0.6) * (h - 0.4))


def shutters(s, e, style, rng):
    """Shops after hours: most of them down, a few still open (shopfronts.parade)."""
    shopfronts.parade(s, e, 0.0, e.length, style, rng, 0.3)


def display(s, e, style, rng):
    """Shops still open, one or two shut."""
    shopfronts.parade(s, e, 0.0, e.length, style, rng, 0.62)


SET_DEPTH = 4.0
BOTTLES = ("GlassDark", "Glass", "LacquerRed", "Brass", "GlassDark", "PaintTeal")


def tin_front(s, e, style, rng):
    """A tiny bar's frontage: upright cedar boards on a granite plinth round a sliding lattice door (two leaves of thin
    slats over the glass, a solid kick panel, a timber frame), the lit room behind it (a counter with its stools, a
    shelf of bottles, the paper menu strips on the back wall), a lit upright sign by the door, an awning.
    (2026-11-09, "keep polishing the maps": the fronts were bare boards round a flat glowing hole.)"""
    mid = e.length / 2
    half = min(2.2, e.length / 2 - 0.8)
    depth = recess_depth(e, mid - half, mid + half, (SET_DEPTH, 3.0, 2.0), 0.0, 7.6) if half > 0.8 else None
    if depth is not None:
        a, b = mid - half, mid + half
        e.quad(s, "TimberBoards", 0, a, 1.0, 9.0)
        e.quad(s, "TimberBoards", b, e.length, 1.0, 9.0)
        e.quad(s, "TimberBoards", a, b, 7.6, 9.0)
        # the plinth: dark granite to knee height, standing a little proud of the boards
        for u0, u1 in ((0.0, a), (b, e.length)):
            if u1 - u0 > 0.05:
                e.box(s, "Slate", (u0 + u1) / 2, 0.5, 0.05, (u1 - u0, 1.0, 0.1), skip=("+z",))
        e.quad(s, "WindowGlass", a, b, 0, 7.6, -0.3)
        e.niche(s, a, b, 0.0, 7.6, depth, "RoomLitSide", back="RoomLitBack", floor="WoodFloorDark",
                ceiling="RoomLitCeiling")
        # the door's frame (posts and head in dark timber) and its two sliding leaves
        for u in (a - 0.12, b + 0.12):
            e.box(s, "Wood", u, 3.9, 0.05, (0.34, 7.8, 0.3))  # (0.05 into the opening: 0.01 off the niche's side they flickered)
        e.box(s, "Wood", mid, 7.9, 0.1, (half * 2 + 0.6, 0.3, 0.4))
        e.box(s, "Wood", mid, 0.08, 0.0, (half * 2 + 0.2, 0.16, 0.5))  # the sill
        e.box(s, "Wood", mid, 3.8, -0.22, (0.16, 7.6, 0.12))  # the leaves' meeting stiles
        for side in (-1, 1):
            # each leaf: a timber kick rail, frosted panes to the middle rail, clear panes over it, split by a muntin
            c = mid + side * half / 2
            w = half - 0.1
            e.box(s, "Wood", c, 0.6, -0.22, (w, 1.0, 0.1), skip=("+z",))
            e.quad(s, "GlassFrosted", c - w / 2, c + w / 2, 1.1, 4.2, -0.26)
            for y in (4.2, 7.45):
                e.box(s, "Wood", c, y, -0.22, (w, 0.16, 0.1), skip=("+z",))
            e.box(s, "Wood", c, 4.0, -0.22, (0.1, 6.8, 0.08), skip=("+z",))
            e.box(s, "Brass", c - side * (w / 2 - 0.25), 3.6, -0.14, (0.08, 0.5, 0.06), skip=("+z",))  # the pull
        # the room: the counter, its stools, a shelf of bottles and the menu on the back wall
        e.box(s, "Wood", mid, 1.8, -(depth - 0.8), (half * 2 - 0.4, 3.6, 1.2))  # the counter
        e.box(s, "WoodFloorDark", mid, 3.66, -(depth - 0.85), (half * 2 - 0.3, 0.12, 1.4))  # its top
        if depth >= 3.0:
            for u in (mid - half * 0.5, mid + half * 0.5):
                e.box(s, "Leather", u, 2.3, -(depth - 2.0), (0.7, 0.18, 0.7), skip=("-y",))
                e.box(s, "BlackMetal", u, 1.15, -(depth - 2.0), (0.12, 2.2, 0.12), skip=("+y", "-y"))
        e.box(s, "Wood", mid, 5.0, -(depth - 0.2), (half * 2 - 0.5, 0.1, 0.36), skip=("+z",))
        for k in range(int((half * 2 - 0.8) / 0.42)):
            u = a + 0.55 + k * 0.42
            hh = rng.choice((0.55, 0.7, 0.85))
            e.box(s, rng.choice(BOTTLES), u, 5.05 + hh / 2, -(depth - 0.2), (0.16, hh, 0.16), skip=("-y", "+z"))
        for k in range(int((half * 2 - 0.6) / 0.62)):
            u = a + 0.6 + k * 0.62
            e.box(s, "CreamTrim", u, 6.7 + rng.uniform(-0.05, 0.05), -(depth - 0.03), (0.4, 1.1, 0.02),
                  skip=("+z", "-y", "+y"))
        # a lattice window in the boards on the wider side, the room's light behind it
        lo, hi = (0.0, a) if a > e.length - b else (b, e.length)
        if hi - lo > 4.4:
            c = (lo + hi) / 2 + (0.5 if lo == 0.0 else -0.5) * 0.6
            shopfronts.picture(s, "WindowRooms", e, c - 1.2, c + 1.2, 3.4, 6.0, 0.03, nightlife.room_cell(12 if rng.random() < 0.6 else 15, 2.4, 2.6))
            for u in (-1.25, -0.75, -0.25, 0.25, 0.75, 1.25):
                e.box(s, "Wood", c + u, 4.7, 0.12, (0.13, 2.9, 0.16), skip=("+z",))
            for y in (3.3, 6.1):
                e.box(s, "Wood", c, y, 0.14, (2.9, 0.18, 0.24), skip=("+z",))
        # the upright sign beside the door, lit, its name down it, above heads
        name = (style.get("fascia") or ("酒場", None))[0]
        glyphs = "\n".join(ch for ch in name if ch != " ")[:11]
        side = -1 if rng.random() < 0.5 else 1
        u = a - 0.75 if side < 0 else b + 0.75
        if (side < 0 and a > 1.4) or (side > 0 and e.length - b > 1.4):
            e.box(s, "WhiteTrim", u, 6.9, 0.22, (0.9, 2.6, 0.36))
            x, z = e.at(u, 0.41)
            s.sign((x, 6.9, z), e.rot, 0.8, 2.5, glyphs, "GothamBlack", (40, 22, 18), bg=(226, 200, 158),
                   glow=(255, 214, 160))
    else:
        e.quad(s, "TimberBoards", 0, e.length, 1.0, 9.0)
        e.quad(s, "Slate", 0, e.length, 0, 1.0)
    e.quad(s, style["clad"], 0, e.length, 9.0, FLOOR_GF)
    e.box(s, "Shutter", e.length / 2, 9.6, 0.7, (e.length, 0.25, 1.4))
    e.cover(s, e.length / 2, 9.6, 0.7, (e.length, 0.8, 1.4))  # the awning over the door


GROUNDS = {"shutters": shutters, "display": display, "lobby": shopfronts.lobby, "tin": tin_front}


# Roofs, signs, screens ---------------------------------------------------------------------------------


def facing_open(e, others, top, reach=14.0):
    """True when nothing taller than `top` stands within `reach` studs in front of edge e (a sign
    up there on that side can be seen)."""
    for frac in (0.2, 0.5, 0.8):
        for out in (1.0, reach / 2, reach):
            p = e.at(e.length * frac, out)
            if any(h > top and g2.contains(poly, p) for poly, h in others):
                return False
    return True


def roof(s, poly, top, style, rng, edges, others=()):
    # (A hair over the top of the walls, which rooms inside may bring up to the same height.)
    for piece in g2.convex_pieces(poly):
        city.up_face(s, "ConcreteDark", piece, top + 0.02)
    trim = style["trim"]
    for e in edges:
        if getattr(e, "party", 0.0) >= top - 0.1:
            continue  # a neighbour as tall stands against this side: no parapet between the roofs
        e.quad(s, style["clad"], 0, e.length, top, top + 1.6)
        # The parapet's inner face and its cap.
        city.vquad(s, "ConcreteDark", e.at(0, -0.6), e.at(e.length, -0.6), top, top + 1.6, (-e.n[0], -e.n[1]))
        band(s, e, trim, top + 1.7, -0.3, (0.2, 0.8), 0.1, 0.12, tall=top - 0.1)
    c = g2.centroid(poly)
    area = abs(g2.area(poly))
    for item in style.get("roof", ()):
        name = item[0] if isinstance(item, tuple) else item
        if name == "tank" and area > 150:
            x, z = c[0] + rng.uniform(-3, 3), c[1] + rng.uniform(-3, 3)
            for dx, dz in ((-1.6, -1.6), (1.6, -1.6), (-1.6, 1.6), (1.6, 1.6)):
                s.box("DarkMetal", (x + dx, top + 2.0, z + dz), (0.3, 4.0, 0.3))
            s.cylinder("Steel", (x, top + 4.0, z), 2.4, 4.2, segments=14)
        elif name == "ac":
            for _ in range(int(min(6, area / 120))):
                x, z = c[0] + rng.uniform(-6, 6), c[1] + rng.uniform(-6, 6)
                if g2.contains(poly, (x, z)):
                    s.box("WhiteTrim", (x, top + 1.1, z), (2.4, 2.2, 1.4), rng.uniform(0, 90))
        elif name == "hut" and area > 200:
            x, z = c[0] + rng.uniform(-4, 4), c[1] + rng.uniform(-4, 4)
            s.box(style["clad"], (x, top + 4.0, z), (7.0, 8.0, 7.0), 0, skip=("-y",))
            s.box("ConcreteDark", (x, top + 8.2, z), (7.6, 0.4, 7.6))
        elif name == "antenna":
            s.tube("DarkMetal", (c[0], top, c[1]), (c[0], top + 18.0, c[1]), 0.2, 6)
            s.box("NeonRed", (c[0], top + 18.3, c[1]), (0.6, 0.6, 0.6))
        elif name == "billboard":
            _, words, colour = item
            # On the side the street sees, and never facing a taller neighbour close by.
            front = max(edges, key=lambda e: e.length + (1000 if e.front else 0)
                        + (2000 if facing_open(e, others, top + 4.0) else 0))
            u = front.length / 2
            bw = min(front.length - 2, 24.0)
            bg, fg = SIGN_COLOURS.get(colour, SIGN_COLOURS["white"])
            for du in (-bw / 3, bw / 3):
                x, z = front.at(u + du, -2.0)
                s.box("DarkMetal", (x, top + 4.0, z), (0.5, 8.0, 0.5))
            x, z = front.at(u, -2.0)
            s.box("DarkMetal", (x, top + 11.0, z), (bw, 7.0, 0.6), front.rot)
            sx, sz = front.at(u, -1.6)
            s.sign((sx, top + 11.0, sz), front.rot, bw - 1.0, 6.0, words, "GothamBlack", fg, bg, glow=bg)
            lightbook.sign_glow(s, (sx, top + 11.0, sz), front.rot, bg, (bw - 1.0) * 6.0)


def sign_corner(e, others, top, reach=6.0):
    """Where along edge e the stack of vertical signs goes: 1.4 from whichever of its corners has
    open air on both sides of the stack (a neighbour close by would hide its panels), or None."""
    for u in (1.4, e.length - 1.4):
        clear = True
        for side in (1, -1):
            for out in (0.6, 1.5, 2.6):
                for along in (1.0, reach / 2, reach):
                    p = e.at(u + side * along, out)
                    if any(h > FLOOR_GF and g2.contains(poly, p) for poly, h in others):
                        clear = False
        if clear:
            return u
    return None


def vertical_signs(s, e, top, signs, u=1.4):
    """Stacked vertical signs on a front corner, one per floor: a box standing out from the
    wall with a lit panel and words on both faces."""
    y = FLOOR_GF + 0.6
    for k, (words, colour) in enumerate(signs):
        if y + 10.0 > top:
            break
        bg, fg = SIGN_COLOURS.get(colour, SIGN_COLOURS["white"])
        # The box stands 2.8 out from the wall, 1.3 thick; a panel on each of its broad sides.
        x, z = e.at(u, 1.45)
        if any(y - 0.3 < y1 and y + 10.3 > y0 and g2.contains(poly, (x, z)) for poly, y0, y1 in KEEP_OUT):
            # (Through the arcade's roof and its trusses, it was.)
            y += FLOOR_UP
            continue
        s.box("BlackTrim", (x, y + 5.0, z), (1.3, 10.6, 2.8), e.rot)
        for side in (1, -1):
            px, pz = x + e.t[0] * side * 0.81, z + e.t[1] * side * 0.81
            face = math.degrees(math.atan2(-e.t[0] * side, -e.t[1] * side))
            s.sign((px, y + 5.0, pz), face, 2.4, 9.6, "\n".join(words), "GothamBlack",
                   fg, bg, glow=bg if side > 0 else None)
            if side > 0:
                lightbook.sign_glow(s, (px, y + 5.0, pz), face, bg, 2.4 * 9.6)
        y += FLOOR_UP


def vertical_signs_box(top, signs, u):
    """(u0, u1, y0, y1) the stack of vertical_signs takes on its wall (None when none fits)."""
    count = 0
    y = FLOOR_GF + 0.6
    while count < len(signs) and y + 10.0 <= top:
        count += 1
        y += FLOOR_UP
    if not count:
        return None
    return (u - 0.75, u + 0.75, FLOOR_GF + 0.3, FLOOR_GF + 0.6 + FLOOR_UP * (count - 1) + 10.4)


def screen_place(e, top, size):
    """(u, y, w, h) of the giant screen on edge e: its middle, and the size of its face."""
    w, h = size
    w = min(w, e.length - 2)
    return e.length / 2, min(top - h / 2 - 4, FLOOR_GF + 8 + h / 2), w, h


def screen(s, e, top, size):
    """A giant screen on the front: its frame and a dark face the game plays loops on."""
    u, y, w, h = screen_place(e, top, size)
    e.box(s, "BlackMetal", u, y, 0.6, (w + 1.6, h + 1.6, 1.2))
    e.quad(s, "Screen", u - w / 2, u + w / 2, y - h / 2, y + h / 2, 1.25)
    x, z = e.at(u, 1.3)
    s.screen((x, y, z), e.rot, w, h)
    # The screen's glow on the street below it (a crossing lit by its screens).
    gx, gz = e.at(u, 8.0)
    s.light("spot", (gx, y - h / 2, gz), (196, 204, 255), lightbook.MAX_RANGE, 1.3, False, "Bottom", 120)


# Building ----------------------------------------------------------------------------------------------


def blocked_ahead(e, others, reach):
    """True when a neighbouring building stands within `reach` studs in front of edge e."""
    for frac in (0.1, 0.3, 0.5, 0.7, 0.9):
        for out in (1.0, reach / 2, reach):
            p = e.at(e.length * frac, out)
            if any(g2.contains(poly, p) for poly, _ in others):
                return True
    return False


def party_heights(poly, others, top):
    """For each edge of poly: how high neighbours stand against the whole of it (0 when any
    part of it is open). A wall only partly against a neighbour is built in full: left out, its
    open part would be a hole into the building."""
    result = []
    for e in edges_of(poly):
        count = max(4, int(e.length / 0.5))
        lowest = None
        for k in range(count + 1):
            p = e.at(0.1 + (e.length - 0.2) * k / count, 0.6)
            h = 0.0
            for other_poly, other_top in others:
                if g2.contains(other_poly, p):
                    h = max(h, min(other_top, top))
            lowest = h if lowest is None else min(lowest, h)
            if lowest == 0.0:
                break
        result.append(lowest or 0.0)
    return result


def core_pieces(poly, inset):
    """The body's dark core: the footprint less a band `inset` deep behind every outside wall, as convex
    pieces. (It was each convex piece cut back along its own sides that lay on a wall; a footprint that is
    not convex is cut into triangles fanned from a corner, whose sides there are diagonals, so the core
    reached the corner, and on a bending street front a side spans two walls: it stood in two Tokyo
    lobbies and over a shop's shutter.)"""
    p = g2.ccw(poly)
    pieces = [g2.ccw(piece) for piece in g2.convex_pieces(p)]
    for i in range(len(p)):
        wa, wb = p[i], p[(i + 1) % len(p)]
        length = math.dist(wa, wb)
        if length < 1e-6:
            continue
        t = ((wb[0] - wa[0]) / length, (wb[1] - wa[1]) / length)
        n = (t[1], -t[0])  # out of the building
        ia, ib = (wa[0] - n[0] * inset, wa[1] - n[1] * inset), (wb[0] - n[0] * inset, wb[1] - n[1] * inset)
        band = [(wa, wb), (wb, ib), (ib, ia), (ia, wa)]  # counter-clockwise: the band on each side's left
        kept = []
        for q in pieces:
            inside = q
            for a, b in band:
                inside = g2.clip_halfplane(inside, a, b, keep_left=True)
                if not inside:
                    break
            if not inside or abs(g2.area(inside)) < 1e-4:
                kept.append(q)
                continue
            # q less the band: its parts outside the band's sides, one after another
            rest = q
            for a, b in band:
                outside = g2.clip_halfplane(rest, a, b, keep_left=False)
                if outside and abs(g2.area(outside)) > 1e-4:
                    kept.append(g2.ccw(outside))
                rest = g2.clip_halfplane(rest, a, b, keep_left=True)
                if not rest:
                    break
        pieces = kept
    return [q for q in pieces if abs(g2.area(q)) > 1.0]


def build(s, b, style, others=(), fronts=None, y=0.0):
    """Builds one building. others: [(poly, top)] of its neighbours; fronts: the indices of the
    edges (counter-clockwise order, from edges_of) that face a street."""
    poly = b["poly"]
    floors = b["floors"]
    top = y + height(floors)
    rng = random.Random(b["name"])
    edges = edges_of(poly)
    recesses = Recesses(poly)
    for e, h in zip(edges, party_heights(poly, others, top)):
        e.party = h
        e.recesses = recesses
    for i in fronts or ():
        edges[i].front = True
    # In the order given (the venue lists the main front first).
    front_edges = [edges[i] for i in fronts or ()] or sorted(edges, key=lambda e: -e.length)[:1]
    signs_at = None
    if style.get("vsign"):
        for e in front_edges:
            u = sign_corner(e, others, top)
            if u is not None:
                signs_at = (e, u)
                break
    screen_edge = max(front_edges, key=lambda e: e.length) if style.get("screen") else None
    # What would stand in front of a window: the neighbours near each wall, the screen's frame, the signs.
    for e in edges:
        e.clad = style["clad"]
        xs, zs = (e.a[0], e.b[0]), (e.a[1], e.b[1])
        e.near_far = [(p, h) for p, h in others
                      if min(q[0] for q in p) < max(xs) + CANOPY_ROOM and max(q[0] for q in p) > min(xs) - CANOPY_ROOM
                      and min(q[1] for q in p) < max(zs) + CANOPY_ROOM and max(q[1] for q in p) > min(zs) - CANOPY_ROOM]
        reach = COVER_REACH[-1] + 0.5
        e.near = [(p, h) for p, h in e.near_far
                  if min(q[0] for q in p) < max(xs) + reach and max(q[0] for q in p) > min(xs) - reach
                  and min(q[1] for q in p) < max(zs) + reach and max(q[1] for q in p) > min(zs) - reach]
        if signs_at and signs_at[0] is e:
            box = vertical_signs_box(top, style["vsign"], signs_at[1])
            if box:
                e.blocks.append(box)
        if e is screen_edge:
            u, sy, w, h = screen_place(e, top, style["screen"])
            e.blocks.append((u - w / 2 - 0.9, u + w / 2 + 0.9, sy - h / 2 - 0.9, sy + h / 2 + 0.9))
    levels = [y + level for level in floor_levels(floors)]
    facade = FACADES.get(style.get("windows", "punched"))
    interior = style.get("ground") == "interior"
    # The solid body: all of it, or above the rooms of an interior (one floor, or two).
    rooms = style.get("rooms", 1) if interior else 0
    bottom = y + (FLOOR_GF + FLOOR_UP * (rooms - 1) if rooms else 0.0)
    style = dict(style, rooms_from=bottom, kind=b["kind"], deck=[])
    # A glass tower stands on a stone ground floor: shop fronts framed in see-through glass showed the backs of their rooms.
    street = dict(style, clad="Slate") if style["clad"] == "GlassDark" else style
    for e in edges:
        hidden = e.party
        if hidden < 1.0:
            # On down a little below the pavement, so no view skimming the street finds the seam; a hair
            # behind the ground floor's faces, which it overlaps (in their plane the two would flicker).
            e.quad(s, style["clad"], 0, e.length, y - 0.5, y + 0.03, -0.06)
        if hidden < FLOOR_GF - 0.5 and not interior:
            ground = GROUNDS.get(style.get("ground", "shutters"), shutters) if e.front else None
            if ground:
                e.clad = street["clad"]
                ground(s, e, street, rng)
                e.clad = style["clad"]
            else:
                shopfronts.blank(s, e, y, y + FLOOR_GF, street["clad"], rng)
        if levels and hidden < top - 0.5:
            if hidden > levels[0] + 0.5:
                plain_wall(s, e, hidden, top, style["clad"])
            elif e.front or e.length > 8:
                # Balconies stick out 3.2 studs: facing a neighbour closer than that, the flats
                # get plain windows on that side instead of balconies through its wall.
                face = facade
                if facade is balconies and blocked_ahead(e, others, 4.0):
                    face = punched
                face(s, e, levels[0], top, levels, style, rng)
            else:
                plain_wall(s, e, levels[0], top, style["clad"])
        if hidden < top - 0.5:
            x, z = e.at(0, 0.25)
            pier = style["trim"] if style.get("windows") == "curtain" else style["clad"]
            s.box(pier, (x, (max(y, hidden) + top) / 2, z), (0.8, top - max(y, hidden), 0.8), e.rot)
            if hidden < 1.0:
                # The corner pier stands a little proud of the walls: solid where people walk.
                s.collider((x, y + PIER_SOLID / 2, z), (0.8, PIER_SOLID, 0.8), e.rot, False, None)
        if e.front and style.get("one_sign") and not interior and hidden < 1:
            fascia(s, e, *style["fascia"], y=11.6, h=2.4)
    if signs_at:
        vertical_signs(s, signs_at[0], top, style["vsign"], signs_at[1])
    if screen_edge:
        screen(s, screen_edge, top, style["screen"])
    roof(s, poly, top, style, rng, edges, others)
    city.floor(s, poly, top, max(1.0, top - bottom), look=style["clad"])
    # A dark core inside the body, deeper than any room or shop set: whatever the street sees
    # past a window's edge or a shutter's is dark wall, never the sky.
    for core in core_pieces(poly, CORE_INSET):
        s.prism("CoreDark", core, max(bottom, y), top - 0.5, top=False)
    return top


# Massing: a plain block at true height ------------------------------------------------------------------

MASS_BODY = {
    "glass": "MassGlass",
    "bar": "MassWarm",
    "koban": "MassWarm",
    "karaoke": "MassMid",
    "edge": "MassMid",
    "station": "MassLight",
}


def massing(s, b, y=0.0, collide=True):
    poly = b["poly"]
    floors = b["floors"]
    top = y + height(floors)
    body = MASS_BODY.get(b["kind"], "MassLight")
    ground = "MassEnter" if b.get("use") else "MassClosed"
    s.prism(ground, poly, y, y + FLOOR_GF - 0.3, top=False)
    # The floor, inset a little so neighbours stay apart in the plans.
    for piece in g2.convex_pieces(grow(poly, -0.6)):
        city.up_face(s, "MassEnter" if b.get("use") else "MassMid", piece, y + 0.05)
    s.prism(body, poly, y + FLOOR_GF - 0.3, top, top=True)
    for level in floor_levels(floors):
        s.prism("MassBand", grow(poly, 0.25), y + level - 0.3, y + level + 0.3, top=True, bottom=True)
    s.prism("MassBand", grow(poly, 0.3), top, top + 1.2, top=True, top_mat="MassMid")
    if collide:
        city.floor(s, poly, top, top - y, look=body)
    return top


def far(s, poly, floors, seed, y=0.0, lit=0.35, bay=7.0):
    """A building beyond the map (maps/skyline.py): a block in a night facade, its lit windows over the glass (lit:
    about the share lit), a parapet and a roof. bay: how far out it stands, as the old window spacing said it
    (7 near, wider far out): the near ones get a cornice and a lift room."""
    from maps import skyline

    near = bay <= 7.0
    return skyline.block(s, poly, floors, random.Random(seed), y=y, lit=lit * 0.8, detail=1 if near else 0,
                         most=22 if near else 12, rooms=near)
