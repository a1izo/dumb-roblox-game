"""Architecture kit for the map scenes: walls with doors and windows and their trims, floors,
ceilings, columns, railings, stairs, light fixtures, and the city beyond the windows.

All functions take a mesher.Scene first and work in Roblox studs (see mesher.py). Walls are
given by the two ends of their centre line on the floor (x, z); their "n" side is on the right
when you walk from a to b seen from above with -z up (n = the direction rotated 90 degrees).
"""

import math
import random

from maps import lightbook
from maps.mesher import add, cross, norm, ry, scale, sub

WARM = (255, 214, 170)
COOL = (190, 210, 255)


def wall_frame(a, b):
    ax, az = a
    bx, bz = b
    length = math.hypot(bx - ax, bz - az)
    t = ((bx - ax) / length, 0.0, (bz - az) / length)
    n = (t[2], 0.0, -t[0])
    rot = math.degrees(math.atan2(-t[2], t[0]))
    return length, t, n, rot


def point_on(a, t, along, y=0.0):
    return (a[0] + t[0] * along, y, a[1] + t[2] * along)


# Trims -----------------------------------------------------------------------------------------

BASEBOARD = [(0, 0), (0.14, 0), (0.14, 0.5), (0.08, 0.62), (0, 0.66)]
CHAIR_RAIL = [(0, -0.12), (0.1, -0.08), (0.14, 0.0), (0.1, 0.08), (0, 0.12)]
# Trims stop this short of their wall's own ends. At a corner the next wall runs across the end, its outer face
# in the plane of the trims' end caps (they flickered there, on the outside of the building); short of it the caps
# lie inside that wall, clear of the floor's edge strip a building's shell keeps 0.03 inside its face.
TRIM_INSET = 0.08
# A casing's posts run this far into the opening, over the lining's edge. Level with the jamb, a post's inner face
# lay in the face of a wall carried on flush with the jamb (the post buried in it), and the two flickered.
CASING_LAP = 0.04


def crown(h):
    # (Its top a hair under the wall's: level with it, the two flickered.)
    return [(0, h - 0.9), (0.12, h - 0.8), (0.28, h - 0.5), (0.4, h - 0.22), (0.46, h - 0.1), (0.46, h - 0.02),
            (0, h - 0.02)]


# Wear ------------------------------------------------------------------------------------------------
# Dirt gathers low and scuffs sit beside doors (lookbook.py). A wall face with trim spec "grime": True
# gets a band of dirt along its foot, and the doors in it a scuff or two on either side, pasted from
# the grime sheet (maps/grime.py) as quads 0.03 studs off the face. Nothing is added where an opening
# is, and the pieces are picked by a hash of where the wall stands, so a map is the same every run.

GRIME = "GrimeWall"
GRIME_OFFSET = 0.03
BAND_ALONG = 8.0  # studs one tile of a foot band covers along the wall
BAND_HIGH = 2.0
BAND_V = ((0.75, 1.0), (0.5, 0.75), (0.25, 0.5))  # light, medium, heavy
SCUFF_CELLS = (0, 2, 3, 1)  # kicks, a cart's streak, spots, a rub (at hand height)
SCUFF_SIZE = 2.0  # studs, both ways


def _hash(*values):
    h = 2166136261
    for v in values:
        h = ((h ^ (int(round(v * 100)) & 0xFFFFFFFF)) * 16777619) & 0xFFFFFFFF
    return h


def overlay(s, a, b, y0, y1, out, u_a, u_b, v0, v1, sheet=None):
    """A quad of the grime sheet (or another alpha sheet, `sheet`) on an upright face from ground point a to b (x, z), facing out (x, z),
    between heights y0 and y1: u_a and u_b the sheet's u at a and at b, v0 and v1 its v at the foot and
    the top. The right way round whichever way the face was given."""
    right = (out[1], -out[0])  # to the right of someone looking at the face
    if (b[0] - a[0]) * right[0] + (b[1] - a[1]) * right[1] < 0:
        a, b, u_a, u_b = b, a, u_b, u_a
    s.polygon(sheet or GRIME, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])],
              uvs=[(u_a, v0), (u_b, v0), (u_b, v1), (u_a, v1)], tile=1.0)


def grime(s, a, t, outward, length, spans, doors, ops, base, seed):
    """The wear on one face of a wall from a (x, z) along t, facing outward: a foot band over each
    unbroken span, scuffs beside the doors."""
    out = (outward[0], outward[2])
    off = (out[0] * GRIME_OFFSET, out[1] * GRIME_OFFSET)

    def ground(u):
        return (a[0] + t[0] * u + off[0], a[1] + t[2] * u + off[1])

    for i, (u0, u1) in enumerate(spans):
        if u1 - u0 < 0.8:
            continue
        h = _hash(seed, i, u0)
        v0, v1 = BAND_V[(0, 0, 1, 1, 1, 2)[h % 6]]
        shift = (h >> 8) % 800 / 100.0
        # (The quad stops a tenth short of the picture's top, which is empty: no edge line shows.)
        overlay(s, ground(u0), ground(u1), base, base + BAND_HIGH * 0.9, out,
                (u0 + shift) / BAND_ALONG, (u1 + shift) / BAND_ALONG, v0, v0 + (v1 - v0) * 0.9)
    for j, (d0, d1) in enumerate(doors):
        for side in (-1, 1):
            h = _hash(seed, j, side, d0)
            if h % 5 == 0:
                continue  # not every door has been kicked
            cell = SCUFF_CELLS[(h >> 4) % 4]
            u0 = d0 - 0.15 - SCUFF_SIZE if side < 0 else d1 + 0.15
            u1 = u0 + SCUFF_SIZE
            y0 = base + (2.2 if cell == 1 else 0.05)
            y1 = y0 + SCUFF_SIZE
            if u0 < 0.1 or u1 > length - 0.1:
                continue
            clash = False
            for op in ops:
                o0, o1 = op["at"] - op["w"] / 2, op["at"] + op["w"] / 2
                if o1 > u0 - 0.05 and o0 < u1 + 0.05 and op.get("top", base + 8.5) > y0 and op.get("bottom", base) < y1:
                    clash = True
                    break
            if clash:
                continue
            c0 = cell * 0.25
            ua, ub = (c0 + 0.25, c0) if side < 0 else (c0, c0 + 0.25)  # mirrored on the left of a door
            overlay(s, ground(u0), ground(u1), y0, y1, out, ua, ub, 0.0, 0.25)


# Small wear (graphics plan phase 12): scuffs at chair height, tape marks, the dirt round a light switch, and stains under
# the joints of a pipe run, pasted from the wear sheet (maps/wear.py) like the grime. A wall face whose trim spec has
# "wear": True gets up to three, of three different kinds in a row, picked by a hash of where the wall stands.

WEAR = "WearOffice"
STAIN_TONES = ("light", "grey", "dark", "pale")  # = wear.STAIN_TONES (that file needs Blender to import)
WEAR_CELLS = {"scuff": 0, "stain": 1, "switch": 2, "tape": 3}
# A venue that cannot afford the wear sheet's megapixels ("wear": "grime" in a trim spec) wears the grime sheet's own cells
# instead: kicks for scuffs, spots and runs for a stain, the soft rub round a switch; no tape marks.
GRIME_WEAR_CELLS = {"scuff": 0, "stain": 3, "switch": 1}
WEAR_OFFSET = 0.07  # off a bare face (the grime is 0.03: two alpha layers within 0.02 of each other flicker); notices hang at 0.10
PLATE = (0.34, 0.55, 0.12)  # a light switch's plate: across, up, deep


def wear_quad(s, kind, a, b, y0, y1, out, flip=False, sheet=None, tone="light"):
    """One mark of the wear sheet on an upright face from ground point a to b (x, z), facing out (x, z), between y0 and y1.
    tone: the wall family a stain lands on, one of wear.STAIN_TONES ("light", "grey", "dark", "pale"): the stain cell holds
    a patch drawn for each."""
    if sheet == "grime":
        cell = GRIME_WEAR_CELLS.get(kind)
        if cell is not None:
            ua, ub = (cell * 0.25 + 0.25, cell * 0.25) if flip else (cell * 0.25, cell * 0.25 + 0.25)
            overlay(s, a, b, y0, y1, out, ua, ub, 0.0, 0.25)
        return
    cell = WEAR_CELLS[kind]
    c, row = cell % 2, cell // 2
    u0, u1, v0, v1 = c * 0.5, c * 0.5 + 0.5, row * 0.5, row * 0.5 + 0.5
    if kind == "stain":  # one quadrant of the cell, drawn for this wall family
        q = STAIN_TONES.index(tone)
        u0, v0 = u0 + (q % 2) * 0.25, v0 + (q // 2) * 0.25
        u1, v1 = u0 + 0.25, v0 + 0.25
    if flip:
        u0, u1 = u1, u0
    overlay(s, a, b, y0, y1, out, u0, u1, v0, v1, sheet=WEAR)


def _clash(ops, u0, u1, y0, y1, base):
    for op in ops:
        o0, o1 = op["at"] - op["w"] / 2, op["at"] + op["w"] / 2
        if o1 > u0 - 0.05 and o0 < u1 + 0.05 and op.get("top", base + 8.5) > y0 and op.get("bottom", base) < y1:
            return True
    return False


def wear(s, a, t, outward, length, spans, doors, ops, base, seed, dado=False, sheet=None):
    """The wear on one face of a wall from a (x, z) along t, facing outward: 0 to 3 marks on the unbroken stretches
    (never on glass, a door or a casing), each of a different kind from the one before it and 2 studs clear of it."""
    r = random.Random(seed)
    out = (outward[0], outward[2])
    rot = math.degrees(math.atan2(-t[2], t[0]))

    def ground(u, d=WEAR_OFFSET):
        return (a[0] + t[0] * u + out[0] * d, a[1] + t[2] * u + out[1] * d)

    kinds = ["scuff", "tape", "switch"] if sheet != "grime" else ["scuff", "switch"]
    if dado:
        # A dado is dark and 2.8 high, so every scuff (0.65..2.65 up) would be dark on dark and unseen in the game
        # (seen in Roblox 2026-11-26): that face takes only the marks that sit above it (tape, a switch).
        kinds.remove("scuff")
    r.shuffle(kinds)
    placed = []  # (u0, u1)
    for kind in kinds[: r.choice((0, 1, 1, 2, 2, 3))]:  # (3 means all the kinds there are)
        if kind == "switch":
            if not doors:
                continue
            d0, d1 = r.choice(doors)
            side = r.choice((-1, 1))
            for side in (side, -side):
                uc = d1 + 0.5 if side > 0 else d0 - 0.5
                u0, u1 = uc - 0.7, uc + 0.7
                y0, y1 = base + 3.5, base + 4.9
                if u0 < 0.1 or u1 > length - 0.1 or _clash(ops, u0, u1, y0, y1, base):
                    continue
                if any(u1 > p0 - 2.0 and u0 < p1 + 2.0 for p0, p1 in placed):
                    continue
                wear_quad(s, "switch", ground(u0), ground(u1), y0, y1, out, sheet=sheet)
                c = ground(uc, 0.06)
                s.box("CreamTrim", (c[0], base + 4.2, c[1]), (PLATE[0], PLATE[1], PLATE[2]), rot)
                placed.append((u0, u1))
                break
            continue
        size = 2.0
        y0 = base + ((0.65 if sheet != "grime" else 1.2) if kind == "scuff" else 4.6)
        for _ in range(10):
            span = r.choice([sp for sp in spans if sp[1] - sp[0] > size + 0.8] or [None])
            if span is None:
                break
            u0 = r.uniform(span[0] + 0.4, span[1] - 0.4 - size)
            u1 = u0 + size
            if _clash(ops, u0, u1, y0, y0 + size, base) or any(u1 > p0 - 2.0 and u0 < p1 + 2.0 for p0, p1 in placed):
                continue
            wear_quad(s, kind, ground(u0), ground(u1), y0, y0 + size, out, flip=r.random() < 0.5, sheet=sheet)
            placed.append((u0, u1))
            break


def pipe_run(s, a, b, y, out, radius=0.2, off=0.38, mat="PipeSteel", clamp="DarkMetal", step=6.0, joint=9.0, seed=0,
             sheet=None, tone="light"):
    """A run of pipe along a wall face from ground point a to b (x, z) at height y, standing `off` out from the face
    (out: the unit vector away from the wall): clamps every `step` studs, a collar at every joint, and a damp stain on
    the wall under the first two or three collars. 8-sided: about 250 triangles a 25-stud run."""
    length = math.dist(a, b)
    d = ((b[0] - a[0]) / length, (b[1] - a[1]) / length)
    rot = math.degrees(math.atan2(-d[1], d[0]))

    def at(u, away):
        return (a[0] + d[0] * u + out[0] * away, a[1] + d[1] * u + out[1] * away)

    p0, p1 = at(0.0, off), at(length, off)
    s.tube(mat, (p0[0], y, p0[1]), (p1[0], y, p1[1]), radius, 8)
    count = max(1, int(length // step))
    for k in range(count):
        u = (length / count) * (k + 0.5)
        c = at(u, (off + radius) / 2 - 0.02)
        s.box(clamp, (c[0], y, c[1]), (0.3, radius * 2 + 0.12, off + radius + 0.04), rot)
    r = random.Random(seed)
    joints = []
    u = joint * r.uniform(0.35, 0.8)
    while u < length - 1.0:
        c0, c1 = at(u - 0.22, off), at(u + 0.22, off)
        s.tube(clamp, (c0[0], y, c0[1]), (c1[0], y, c1[1]), radius * 1.4, 8)
        joints.append(u)
        u += joint * r.uniform(0.85, 1.15)
    for u in joints[:3]:
        if r.random() < 0.75:
            wear_quad(s, "stain", at(u - 1.0, WEAR_OFFSET), at(u + 1.0, WEAR_OFFSET), y - radius * 1.4 - 2.1,
                      y - radius * 1.4 - 0.1, out, flip=r.random() < 0.5, sheet=sheet, tone=tone)


def trims(s, a, t, outward, spans, height, spec, base=0.0):
    """Mouldings along one face of a wall. spans: [(start, end)] along the wall where the face is
    unbroken at floor level. spec keys: base, wainscot (material, height), rail, crown."""
    for u0, u1 in spans:
        if u1 - u0 < 0.05:
            continue
        p0 = point_on(a, t, u0, base)
        p1 = point_on(a, t, u1, base)
        if spec.get("wainscot"):
            # (mat, height[, gap]): a gap keeps its back off the wall's plane, where another wall's end can lie.
            mat, top = spec["wainscot"][:2]
            gap = spec["wainscot"][2] if len(spec["wainscot"]) > 2 else 0.0
            mid_u = (u0 + u1) / 2
            centre = add(point_on(a, t, mid_u, base + top / 2), scale(outward, 0.04 + gap / 2))
            rot = math.degrees(math.atan2(-t[2], t[0]))
            s.box(mat, centre, (u1 - u0, top, 0.08 - gap), rot, skip=("-y",))
            rail = spec.get("rail", "Wood")
            s.sweep(rail, add(p0, (0, top, 0)), add(p1, (0, top, 0)),
                    [(o + 0.08, h) for o, h in CHAIR_RAIL], outward)
            if spec.get("stiles"):
                # Panelling: upright stiles on the wainscot between the skirting and the rail, one at each end of the
                # run and the rest evenly between, about `stiles` studs apart.
                count = max(1, round((u1 - u0) / spec["stiles"]))
                low, high = BASEBOARD[-1][1], top - CHAIR_RAIL[-1][1]
                for k in range(count + 1):
                    u = min(max(u0 + (u1 - u0) * k / count, u0 + 0.1), u1 - 0.1)
                    # (A hair off the wainscot's face, so its back never lies in that face's plane, and only 0.02 proud
                    # of it: where a wall meets a curtain wall, the broad mullion's side lies 0.15 out from the wall's
                    # face, and a stile's face there flickered with it. Top and foot hide under the rail and skirting.)
                    c = add(point_on(a, t, u, base + (low + high) / 2), scale(outward, 0.085 + 0.01))
                    s.box(rail, c, (0.2, high - low, 0.02), math.degrees(math.atan2(-t[2], t[0])), skip=("+y", "-y"))
        if spec.get("base"):
            s.sweep(spec["base"], p0, p1, [(o + (0.08 if spec.get("wainscot") else 0), h) for o, h in BASEBOARD],
                    outward)
        if spec.get("crown"):
            s.sweep(spec["crown"], p0, p1, crown(height - base), outward)


def wall(s, a, b, height, *, thick=1.0, base=0.0, core="PlasterDark", side_n=None, side_s=None,
         openings=(), trim_n=None, trim_s=None, collide=True, top=None, covered=False):
    """A wall from a to b with doors and windows cut out. covered: a floor rests on its top (no top
    face: it would lie in the floor's plane and flicker with it).

    openings: dicts with at (distance from a to the middle), w, bottom, top, and kind:
      "door"   open doorway with a frame (and casings when frame is given)
      "window" glass, sill, frame and mullions; blinds=True adds slats on the n side
      "gap"    a plain hole
    Returns (length, t, n)."""
    side_n = side_n or core
    side_s = side_s or core
    length, t, n, rot = wall_frame(a, b)
    ops = sorted(openings, key=lambda o: o["at"])
    mats = {"-z": side_n, "+z": side_s, "+y": top or core, "-y": core, "+x": core, "-x": core}
    # Openings whose spans overlap (a window over a door, the same window on every storey) are cut
    # as one column: the wall fills only between them, below the lowest and above the highest.
    groups = []  # [u0, u1, [(u0, u1, bottom, top)]]
    for op in ops:
        u0 = max(0.0, op["at"] - op["w"] / 2)
        u1 = min(length, op["at"] + op["w"] / 2)
        span = (u0, u1, op.get("bottom", base), op.get("top", min(height, base + 8.5)))
        if groups and u0 < groups[-1][1] - 0.02:
            groups[-1][1] = max(groups[-1][1], u1)
            groups[-1][2].append(span)
        else:
            groups.append([u0, u1, [span]])
    cursor = 0.0
    segments = []  # (u0, u1, y0, y1, is_lintel)
    for g0, g1, spans in groups:
        if g0 - cursor > 0.02:
            segments.append((cursor, g0, base, height, False))
        y = base
        for u0, u1, bottom, top_y in sorted(spans, key=lambda sp: sp[2]):
            if bottom - y > 0.02:
                segments.append((g0, g1, y, bottom, y > base + 0.02))
            # A narrower opening in the column: wall at its sides for its height.
            for s0, s1 in ((g0, u0), (u1, g1)):
                if s1 - s0 > 0.02:
                    segments.append((s0, s1, max(y, bottom), top_y, bottom > base + 0.02))
            y = max(y, top_y)
        if height - y > 0.02:
            segments.append((g0, g1, y, height, True))
        cursor = g1
    if length - cursor > 0.02:
        segments.append((cursor, length, base, height, False))
    for u0, u1, y0, y1, lintel in segments:
        centre = point_on(a, t, (u0 + u1) / 2, (y0 + y1) / 2)
        skip = () if lintel else ("-y",)
        if covered and y1 >= height - 1e-6:
            skip = skip + ("+y",)
        s.box(core, centre, (u1 - u0, y1 - y0, thick), rot, collide=collide, skip=skip, mats=mats)
    for op in ops:
        opening(s, a, t, n, rot, thick, base, op, collide)
    # Trims run along the floor between doors, up to each door's casing (or its opening).
    doors = []
    for o in ops:
        if o.get("bottom", base) <= base + 0.05:
            edge = o.get("casing", 0.35) if o.get("frame") and o.get("kind", "door") == "door" else 0.0
            doors.append((o["at"] - o["w"] / 2 - edge, o["at"] + o["w"] / 2 + edge))
    spans, cursor = [], 0.0
    for d0, d1 in doors:
        spans.append((cursor, max(cursor, d0)))
        cursor = max(cursor, d1)
    spans.append((cursor, length))
    runs = [(max(u0, TRIM_INSET), min(u1, length - TRIM_INSET)) for u0, u1 in spans]
    if trim_n:
        trims(s, add3(a, scale(n, thick / 2)), t, n, runs, height, trim_n, base)
        if trim_n.get("grime"):
            grime(s, add3(a, scale(n, thick / 2)), t, n, length, spans, doors, ops, base, _hash(a[0], a[1], 1))
        if trim_n.get("wear"):
            wear(s, add3(a, scale(n, thick / 2)), t, n, length, spans, doors, ops, base, _hash(a[0], a[1], 3),
                 dado=bool(trim_n.get("wainscot")), sheet="grime" if trim_n.get("wear") == "grime" else None)
    if trim_s:
        trims(s, add3(a, scale(n, -thick / 2)), t, scale(n, -1), runs, height, trim_s, base)
        if trim_s.get("grime"):
            grime(s, add3(a, scale(n, -thick / 2)), t, scale(n, -1), length, spans, doors, ops, base,
                  _hash(a[0], a[1], 2))
        if trim_s.get("wear"):
            wear(s, add3(a, scale(n, -thick / 2)), t, scale(n, -1), length, spans, doors, ops, base,
                 _hash(a[0], a[1], 4), dado=bool(trim_s.get("wainscot")),
                 sheet="grime" if trim_s.get("wear") == "grime" else None)
    return length, t, n


def add3(a2, v):
    return (a2[0] + v[0], a2[1] + v[2])


def opening(s, a, t, n, rot, thick, base, op, collide):
    kind = op.get("kind", "door")
    u0 = op["at"] - op["w"] / 2
    u1 = op["at"] + op["w"] / 2
    bottom = op.get("bottom", base)
    top_y = op.get("top", base + 8.5)
    frame = op.get("frame")
    if kind in ("door", "gap") and bottom <= base + 0.05 and top_y - bottom >= 6 and hasattr(s, "openings"):
        # A way through at floor level: check_v2 keeps the space in front of it clear.
        x, _, z = point_on(a, t, op["at"])
        s.openings.append((round(x, 3), round(bottom, 3), round(z, 3), round(u1 - u0, 3), round(rot, 2), thick, kind))
    if kind == "door" and bottom <= base + 0.05 and op.get("threshold", True):
        # The floor across the wall's thickness (the rooms' floors stop at its faces): a threshold a
        # hair proud of both, so no dark slot shows under the door.
        mat = op.get("threshold") if isinstance(op.get("threshold"), str) else (frame or "ConcreteDark")
        s.box(mat, point_on(a, t, op["at"], bottom - 0.12), (u1 - u0, 0.3, thick + 0.06), rot, skip=("-y",))
    if kind == "gap":
        return
    if frame:
        # Linings inside the opening and casings on both faces. Casings on both faces; none (casing 0) on an
        # arched opening, whose arch head and voussoirs frame it instead (a square casing there overlaps the
        # brick and flickers); its lining then stops at the wall's faces too (proud of them, it lay in the
        # plane of the arch's corner fills).
        casing = op.get("casing", 0.35)
        lining, deep = 0.12, thick + (0.1 if casing > 0 else 0.0)
        for u in (u0 + lining / 2, u1 - lining / 2):
            s.box(frame, point_on(a, t, u, (bottom + top_y) / 2), (lining, top_y - bottom, deep), rot)
        s.box(frame, point_on(a, t, op["at"], top_y - lining / 2), (u1 - u0, lining, deep), rot)
        if kind == "window":
            s.box(frame, point_on(a, t, op["at"], bottom + lining / 2), (u1 - u0, lining, deep), rot)
        if kind == "window":
            post_y, post_h = (bottom + top_y) / 2, top_y - bottom + casing * 2
        else:
            post_y, post_h = (bottom + top_y + casing) / 2, top_y - bottom + casing
        for side in ((1, -1) if casing > 0 else ()):
            off = scale(n, side * (thick / 2 + 0.05))
            for u in (u0 - casing / 2 + CASING_LAP / 2, u1 + casing / 2 - CASING_LAP / 2):
                s.box(frame, add(point_on(a, t, u, post_y), off), (casing + CASING_LAP, post_h, 0.1), rot)
            s.box(frame, add(point_on(a, t, op["at"], top_y + casing / 2), off), (u1 - u0 + casing * 2, casing, 0.12),
                  rot)
    if kind == "window":
        sill_mat = op.get("sill", frame or "WhiteTrim")
        # (Its top a hair over the wall below, so the two never flicker.)
        s.box(sill_mat, point_on(a, t, op["at"], bottom - 0.06), (u1 - u0 + 0.6, 0.16, thick + 0.5), rot)
        glass = op.get("glass", "Glass")
        if glass:
            s.box(glass, point_on(a, t, op["at"], (bottom + top_y) / 2), (u1 - u0, top_y - bottom, 0.06), rot,
                  skip=("+x", "-x", "+y", "-y"))
        mull = op.get("mullions", frame or "BlackMetal")
        cols = op.get("cols", max(1, round((u1 - u0) / 3)))
        rows = op.get("rows", 2)
        for i in range(1, cols):
            u = u0 + (u1 - u0) * i / cols
            s.box(mull, point_on(a, t, u, (bottom + top_y) / 2), (0.12, top_y - bottom, 0.16), rot)
        for j in range(1, rows):
            y = bottom + (top_y - bottom) * j / rows
            s.box(mull, point_on(a, t, op["at"], y), (u1 - u0, 0.12, 0.16), rot)
        if op.get("blinds"):
            # A Venetian blind inside the opening, just in front of the glass: its head rail under the
            # frame, the slats, a heavier bottom rail and two ladder cords. (The slats used to hang 0.35 out
            # from the wall with nothing holding them; in a dark room they floated.)
            side = op.get("blinds_side", 1)
            slat_mat = op.get("slat", "CreamTrim")
            lining = 0.12 if frame else 0.0
            width = u1 - u0 - 2 * lining - 0.06
            depth = 0.2
            rail_top = top_y - lining
            first = bottom + lining + 0.18
            count = max(1, int((rail_top - 0.3 - first) / 0.42) + 1)
            tilt = math.radians(28)

            def at(u, y, out):
                return add(point_on(a, t, u, y), scale(n, side * out))

            s.box(slat_mat, at(op["at"], rail_top - 0.12, depth), (width, 0.24, 0.3), rot)
            s.box(slat_mat, at(op["at"], first - 0.1, depth), (width, 0.07, 0.3), rot)
            for k in range(count):
                y = first + 0.2 + k * 0.42
                if y > rail_top - 0.34:
                    break
                uy = norm(add(scale((0, 1, 0), math.cos(tilt)), scale(n, math.sin(tilt) * side)))
                uz = norm(cross(t, uy))
                s.obox(slat_mat, at(op["at"], y, depth), (width, 0.03, 0.26), t, uy, uz)
            for f in (0.22, 0.78):
                u = u0 + (u1 - u0) * f
                for out in (depth - 0.13, depth + 0.13):
                    s.box("BlackTrim", at(u, (first + rail_top - 0.24) / 2, out),
                          (0.025, rail_top - 0.24 - first + 0.1, 0.025), rot)
        if collide and op.get("block", True):
            # Windows block movement and, like the solid walls they replace, sight lines too
            # (so who can see a letter flash does not change).
            s.collider(point_on(a, t, op["at"], (bottom + top_y) / 2), (u1 - u0, top_y - bottom, thick), rot,
                       query=op.get("see_through", False) is False)


# Floors and ceilings -----------------------------------------------------------------------------


def floor(s, x1, z1, x2, z2, mat, y=0.0, thick=1.0, collide=True, border=None, sides=False):
    """A floor slab with its top at y. border = (material, width) inlays a band around it."""
    x1, x2 = min(x1, x2), max(x1, x2)
    z1, z2 = min(z1, z2), max(z1, z2)
    if collide:
        s.collider(((x1 + x2) / 2, y - thick / 2, (z1 + z2) / 2), (x2 - x1, thick, z2 - z1))
    if border:
        bmat, w = border
        top_rect(s, mat, x1 + w, z1 + w, x2 - w, z2 - w, y)
        top_rect(s, bmat, x1, z1, x2, z1 + w, y)
        top_rect(s, bmat, x1, z2 - w, x2, z2, y)
        top_rect(s, bmat, x1, z1 + w, x1 + w, z2 - w, y)
        top_rect(s, bmat, x2 - w, z1 + w, x2, z2 - w, y)
    else:
        top_rect(s, mat, x1, z1, x2, z2, y)
    if sides:
        s.box(mat, ((x1 + x2) / 2, y - thick / 2, (z1 + z2) / 2), (x2 - x1, thick, z2 - z1), skip=("+y", "-y"))


def top_rect(s, mat, x1, z1, x2, z2, y, step=32.0):
    """An upward face over a rectangle, cut into tiles of at most `step` studs (so big floors
    fall into several chunks)."""
    xs = _cuts(x1, x2, step)
    zs = _cuts(z1, z2, step)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            a, b = xs[i], xs[i + 1]
            c, d = zs[j], zs[j + 1]
            s.polygon(mat, [(a, y, d), (b, y, d), (b, y, c), (a, y, c)])


def bottom_rect(s, mat, x1, z1, x2, z2, y, step=32.0):
    xs = _cuts(x1, x2, step)
    zs = _cuts(z1, z2, step)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            a, b = xs[i], xs[i + 1]
            c, d = zs[j], zs[j + 1]
            s.polygon(mat, [(a, y, c), (b, y, c), (b, y, d), (a, y, d)])


def _cuts(a, b, step):
    count = max(1, math.ceil((b - a) / step))
    return [a + (b - a) * i / count for i in range(count + 1)]


def ceiling(s, x1, z1, x2, z2, h, mat, beams=None, beam_mat="WhiteTrim", beam_depth=0.8, beam_w=0.8, roof=True):
    """A ceiling at height h; beams = spacing of a coffer grid hanging below it. roof adds a
    collider over it, so the rain (which looks up for a roof) stops indoors."""
    bottom_rect(s, mat, x1, z1, x2, z2, h)
    if roof:
        s.collider(((x1 + x2) / 2, h + 0.3, (z1 + z2) / 2), (abs(x2 - x1), 0.6, abs(z2 - z1)))
    if beams:
        x = x1 + beams
        while x < x2 - 0.5:
            s.box(beam_mat, (x, h - beam_depth / 2, (z1 + z2) / 2), (beam_w, beam_depth, z2 - z1), skip=("+y",))
            x += beams
        z = z1 + beams
        while z < z2 - 0.5:
            s.box(beam_mat, ((x1 + x2) / 2, h - beam_depth / 2 - 0.01, z), (x2 - x1, beam_depth, beam_w), skip=("+y",))
            z += beams


# Columns, railings, stairs ------------------------------------------------------------------------


def column_round(s, x, z, h, r, mat, trim="WhiteTrim", flutes=12, base=0.0, collide=True):
    s.lathe(trim, (x, base, z), [(r + 0.35, 0), (r + 0.35, 0.5), (r + 0.2, 0.7), (r + 0.1, 0.95)], 24)
    s.lathe(mat, (x, base, z), [(r, 0.95), (r, h - 1.1)], 32, caps=(False, False), flutes=flutes,
            flute_depth=r * 0.12 if flutes else 0)
    s.lathe(trim, (x, base, z), [(r + 0.05, h - 1.1), (r + 0.2, h - 0.8), (r + 0.45, h - 0.45),
                                 (r + 0.5, h - 0.3), (r + 0.5, h)], 24)
    if collide:
        s.collider((x, base + h / 2, z), (r * 2, h, r * 2))


def column_square(s, x, z, h, w, mat, trim="BlackTrim", base=0.0, collide=True, rot=0.0):
    s.box(trim, (x, base + 0.35, z), (w + 0.5, 0.7, w + 0.5), rot, skip=("-y",))
    s.box(mat, (x, base + h / 2, z), (w, h, w), rot, skip=("-y", "+y"))
    s.box(trim, (x, base + h - 0.3, z), (w + 0.4, 0.6, w + 0.4), rot, skip=("+y",))
    if collide:
        s.collider((x, base + h / 2, z), (w + 0.5, h, w + 0.5), rot)


def railing(s, points, h=3.2, mat="BlackMetal", post_every=3.0, base=0.0, glass=None, collide=True):
    """A rail along a polyline [(x, z)] with posts and a lower bar (or glass panels)."""
    for i in range(len(points) - 1):
        a = (points[i][0], base, points[i][1])
        b = (points[i + 1][0], base, points[i + 1][1])
        s.tube(mat, add(a, (0, h, 0)), add(b, (0, h, 0)), 0.12, 8)
        length = math.dist(a, b)
        count = max(1, round(length / post_every))
        for k in range(count + 1):
            p = add(a, scale(sub(b, a), k / count))
            s.tube(mat, p, add(p, (0, h, 0)), 0.08, 6, caps=False)
        if glass:
            mid = scale(add(a, b), 0.5)
            _, t, n, rot = wall_frame((a[0], a[2]), (b[0], b[2]))
            s.box(glass, add(mid, (0, h * 0.5, 0)), (length, h * 0.8, 0.05), rot)
        else:
            s.tube(mat, add(a, (0, h * 0.45, 0)), add(b, (0, h * 0.45, 0)), 0.06, 6)
        if collide:
            _, t, n, rot = wall_frame((a[0], a[2]), (b[0], b[2]))
            mid = scale(add(a, b), 0.5)
            s.collider(add(mid, (0, h / 2, 0)), (length, h, 0.4), rot)


def stairs(s, x, z, rot, width, rise, run, steps, mat, side_mat=None, base=0.0, collide=True):
    """A straight flight starting at (x, z) and climbing towards the direction rot faces."""
    side_mat = side_mat or mat
    turn = ry(rot)
    for i in range(steps):
        p = add((x, 0, z), turn((0, 0, -run * (i + 0.5))))
        top = rise * (i + 1)
        centre = (p[0], base + top / 2, p[2])
        s.box(mat, centre, (width, top, run), rot, skip=("-y",), mats={"+x": side_mat, "-x": side_mat},
              collide=collide)


# Lights ---------------------------------------------------------------------------------------------


def panel_light(s, x, y, z, w=4.0, d=2.0, color=WARM, range_=24, brightness=1.1, frame="DarkMetal", rot=0.0,
                shadows=False, soft=False):
    """A ceiling panel with its light. soft: a frosted diffuser that reads as lit without
    blooming (rooms people walk into), instead of a bright neon face."""
    s.box(frame, (x, y - 0.08, z), (w + 0.3, 0.16, d + 0.3), rot, skip=("+y",))
    warm = color[0] > color[2]  # the panel glows the colour its light is
    if soft:
        glow = "PanelWarm" if warm else "PanelCool"
    else:
        glow = "NeonWarm" if warm else "NeonCool"
    s.box(glow, (x, y - 0.17, z), (w, 0.04, d), rot, skip=("+y",))
    lightbook.ceiling(s, (x, y - lightbook.CEILING_DROP, z), color, range_, brightness, shadows)


def tube_light(s, x, y, z, length=6.0, rot=0.0, color=(226, 236, 255), range_=18, brightness=0.7, tubes=2,
               shadows=False, on=True, flicker=False, pool=False):
    """A fluorescent fitting on a ceiling at height y: a steel housing with its tubes behind a
    ribbed diffuser, and one light under it. Dimmer than a panel, and it does not bloom. on=False: the
    fitting is there, dark; flicker: a tired one that cuts out now and then."""
    s.box("Steel", (x, y - 0.12, z), (length + 0.2, 0.24, 0.5 + 0.35 * tubes), rot, skip=("+y",))
    a = math.radians(rot)
    for k in range(tubes):
        off = (k - (tubes - 1) / 2) * 0.35
        dx, dz = off * math.sin(a), off * math.cos(a)
        s.box("TubeDiffuser" if on else "DiffuserOff", (x + dx, y - 0.3, z + dz), (length - 0.2, 0.14, 0.18), rot)
    for u in (-length / 2 + 0.15, length / 2 - 0.15):
        dx, dz = u * math.cos(a), -u * math.sin(a)
        s.box("DarkMetal", (x + dx, y - 0.3, z + dz), (0.2, 0.3, 0.5 + 0.35 * tubes), rot)
    if on and pool:
        # (a noir pool down from under the diffusers: lightbook.pool; brightness as given is the pool's)
        lightbook.pool(s, (x, y - 0.7, z), color, brightness, flicker=flicker, shadows=shadows)
    elif on:
        # (under the diffusers, clear of them: a lamp inside a mesh blacks itself out when it casts shadows)
        lightbook.ceiling(s, (x, y - 0.7, z), color, range_, brightness, shadows, flicker=flicker, clear=True)


def pendant(s, x, ceiling_y, z, drop=4.0, shade="BlackMetal", color=WARM, range_=22, brightness=1.4,
            shadows=False, wide=1.4, point=False, lit=True):
    """A lamp hanging on its rod under a shade. point: a round lamp in the shade's mouth instead of a spot down
    (a small room's only light: a spot lights the floor under it and leaves the walls black in Roblox)."""
    low = ceiling_y - drop
    s.tube("BlackMetal", (x, ceiling_y, z), (x, low + 0.6, z), 0.04, 5, caps=False)
    s.lathe(shade, (x, low, z), [(wide, 0), (wide * 0.9, 0.2), (wide * 0.45, 0.55), (0.18, 0.7), (0.16, 0.9)], 20,
            caps=(False, True))
    s.lathe(shade, (x, low + 0.02, z), [(0.16, 0.88), (0.45 * wide - 0.04, 0.55), (0.9 * wide - 0.04, 0.2),
                                        (wide - 0.05, 0.02)], 20, caps=(False, False))
    s.lathe("NeonWarm", (x, low + 0.25, z), [(0.25, -0.05), (0.3, 0.1), (0.25, 0.3), (0.0, 0.34)], 10)
    # (the shade solid where a head or a jump meets it; it sees nothing through it)
    s.collider((x, low + 0.45, z), (wide * 1.6, 0.9, wide * 1.6), 0.0, False, None)
    # (lit=False: one of a cluster whose light another shade of it gives, so the lamps do not stack)
    if not lit:
        return
    if point:
        # (just under the shade's mouth: in the bulb's mesh it blacked itself out when it cast shadows)
        s.light("point", (x, low - 0.3, z), color, range_, brightness, shadows, clear=True)
    else:
        s.light("spot", (x, low + 0.2, z), color, range_, brightness, shadows, "Bottom", 80)
        s.lights[-1]["hang"] = True  # (SceneBuilder gives it a bounce light, or the hall's walls stay black)


def chandelier(s, x, ceiling_y, z, r=2.4, drop=5.0, arms=8, color=WARM, range_=34, brightness=1.6, shadows=True):
    low = ceiling_y - drop
    s.tube("Brass", (x, ceiling_y, z), (x, low + 1.2, z), 0.06, 6, caps=False)
    s.lathe("Brass", (x, low, z), [(0.0, -0.4), (0.35, -0.2), (0.5, 0.3), (0.25, 0.8), (0.12, 1.2)], 16)
    for k in range(arms):
        a = 2 * math.pi * k / arms
        tip = (x + math.cos(a) * r, low + 0.5, z + math.sin(a) * r)
        s.tube("Brass", (x, low + 0.2, z), tip, 0.05, 5)
        s.cylinder("Brass", add(tip, (0, -0.1, 0)), 0.18, 0.2, 10)
        s.cylinder("CreamTrim", add(tip, (0, 0.1, 0)), 0.08, 0.5, 8)
        s.lathe("NeonWarm", add(tip, (0, 0.6, 0)), [(0.0, 0), (0.09, 0.08), (0.05, 0.22), (0.0, 0.28)], 8)
    s.light("point", (x, low + 0.4, z), color, range_, brightness, shadows)


def sconce(s, x, y, z, rot, color=WARM, range_=14, brightness=0.9):
    turn = ry(rot)
    back = add((x, y, z), turn((0, 0, 0.05)))
    s.box("Brass", back, (0.5, 0.9, 0.1), rot)
    arm = add((x, y + 0.1, z), turn((0, 0, -0.35)))
    s.box("Brass", arm, (0.12, 0.12, 0.6), rot)
    shade = add((x, y + 0.2, z), turn((0, 0, -0.65)))
    s.lathe("CreamTrim", (shade[0], shade[1] - 0.1, shade[2]), [(0.32, 0), (0.22, 0.55)], 12, caps=(False, False))
    s.lathe("NeonWarm", (shade[0], shade[1] - 0.05, shade[2]), [(0.0, 0), (0.12, 0.1), (0.0, 0.3)], 8)
    lightbook.wall(s, (shade[0], shade[1] + 0.2, shade[2]), rot, color, range_, brightness)


def spotlight_rig(s, x, y, z, color=(255, 236, 214), range_=26, brightness=5, angle=60, shadows=True):
    s.lathe("BlackMetal", (x, y - 0.9, z), [(0.9, 0), (0.95, 0.2), (0.7, 0.8), (0.3, 1.0)], 16, caps=(False, True))
    s.lathe("NeonWarm", (x, y - 0.85, z), [(0.0, 0.0), (0.6, 0.05)], 16, caps=(False, False))
    s.tube("BlackMetal", (x, y, z), (x, y + 3, z), 0.06, 6)
    s.light("spot", (x, y - 1.0, z), color, range_, brightness, shadows, "Bottom", angle)


# Outside -------------------------------------------------------------------------------------------


def skyline(s, cx, cz, half_x, half_z, seed, count=28, reach=(1.3, 1.9), height=(40, 120), arc=(0.0, 360.0)):
    """A ring of dark towers with lit windows far outside the playable area. arc limits it to
    the directions (degrees, 0 = +z, 90 = +x) where it can be seen."""
    rng = random.Random(seed)
    for i in range(count):
        angle = math.radians(arc[0] + (arc[1] - arc[0]) * (i + 0.5) / count) + rng.uniform(-0.05, 0.05)
        r = rng.uniform(*reach)
        x = cx + math.sin(angle) * half_x * r
        z = cz + math.cos(angle) * half_z * r
        w = rng.uniform(18, 36)
        d = rng.uniform(18, 36)
        h = rng.uniform(*height)
        rot = math.degrees(angle) + rng.uniform(-20, 20)
        s.box("ConcreteDark", (x, h / 2 - 2, z), (w, h, d), rot, skip=("-y",))
        # Roof parapet and a few lit windows on the side that faces the map.
        s.box("BlackTrim", (x, h - 2 + 0.6, z), (w + 0.6, 1.2, d + 0.6), rot, skip=("-y",))
        turn = ry(rot)
        towards_centre = norm((cx - x, 0, cz - z))
        # Pick the tower face that points most towards the middle.
        faces = [((0, 0, -1), d / 2, w), ((0, 0, 1), d / 2, w), ((-1, 0, 0), w / 2, d), ((1, 0, 0), w / 2, d)]
        best = max(faces, key=lambda f: sum(a * b for a, b in zip(turn(f[0]), towards_centre)))
        normal, dist, width = best
        normal_w = turn(normal)
        side = turn((normal[2], 0, -normal[0]))
        floors = int((h - 6) / 4)
        cols = int(width / 3.2)
        for fy in range(floors):
            for fx in range(cols):
                if rng.random() > 0.28:
                    continue
                u = -width / 2 + 1.6 + fx * 3.2
                y = 4 + fy * 4 - 2
                centre = add((x, y, z), add(scale(normal_w, dist + 0.05), scale(side, u)))
                mat = "WindowLit" if rng.random() < 0.7 else "WindowCool"
                s.obox(mat, centre, (1.6, 1.8, 0.05), side, (0, 1, 0), normal_w,
                       skip=("-z", "+x", "-x", "+y", "-y"))


# Wall dressing -----------------------------------------------------------------------------------
# Each item hangs on a wall face at (x, y, z) and faces the direction rot (like props).


def _on_wall(x, y, z, rot, out):
    turn = ry(rot)
    p = turn((0, 0, -out))
    return (x + p[0], y, z + p[2])


def whiteboard(s, x, y, z, rot, w=6.0, h=3.4, scribbles=True):
    s.box("Steel", _on_wall(x, y, z, rot, 0.08), (w + 0.3, h + 0.3, 0.16), rot)
    s.box("Paper", _on_wall(x, y, z, rot, 0.17), (w, h, 0.03), rot)
    s.box("Steel", _on_wall(x, y - h / 2 - 0.2, z, rot, 0.3), (w, 0.1, 0.4), rot)
    if scribbles:
        turn = ry(rot)
        for i, (u, v, lw, mat) in enumerate(((-1.8, 0.9, 2.2, "BlackTrim"), (-1.5, 0.4, 1.6, "BlackTrim"),
                                              (0.9, 0.7, 1.8, "RedTrim"), (-1.9, -0.3, 2.6, "BlackTrim"),
                                              (0.8, -0.6, 2.0, "BlackTrim"))):
            p = turn((u * w / 6, 0, -0.2))
            s.box(mat, (x + p[0], y + v * h / 3.4, z + p[2]), (lw * w / 6, 0.07, 0.02), rot)


def picture(s, x, y, z, rot, w=2.4, h=3.0, frame="Wood", inner="Paper", border=0.2):
    s.box(frame, _on_wall(x, y, z, rot, 0.07), (w, h, 0.14), rot)
    s.box(inner, _on_wall(x, y, z, rot, 0.165), (w - border * 2, h - border * 2, 0.02), rot)


def wall_clock(s, x, y, z, rot, r=1.0):
    centre = _on_wall(x, y, z, rot, 0.1)
    turn = ry(rot)
    normal = turn((0, 0, -1))
    s.tube("BlackMetal", add(centre, scale(normal, -0.1)), add(centre, scale(normal, 0.08)), r, 20)
    face = add(centre, scale(normal, 0.12))
    side = turn((1, 0, 0))
    pts = [add(face, add(scale(side, math.cos(a) * (r - 0.1)), (0, math.sin(a) * (r - 0.1), 0)))
           for a in (2 * math.pi * k / 20 for k in range(20))]
    s.polygon("Paper", list(reversed(pts)))  # side x up points into the wall, so wind it backwards
    # The hands are the game's own parts (a dial point just in front of the face, SceneBuilder makes them and the
    # client's World/Life/Clocks turns them): they used to be two baked boxes, which could not move.
    s.clock(face, rot, r - 0.1, wall=True)


def exit_sign(s, x, y, z, rot):
    s.box("BlackTrim", _on_wall(x, y, z, rot, 0.1), (1.6, 0.6, 0.2), rot)
    s.box("NeonGreen", _on_wall(x, y, z, rot, 0.21), (1.4, 0.45, 0.02), rot)
    p = _on_wall(x, y, z, rot, 0.23)
    s.sign(p, rot, 1.3, 0.4, "EXIT", "GothamBlack", (235, 255, 235), None)


def extinguisher(s, x, z, rot, y=0.0):
    p = _on_wall(x, 0, z, rot, 0.35)
    s.cylinder("RedTrim", (p[0], y + 1.6, p[2]), 0.28, 1.4, 12)
    s.collider((p[0], y + 1.6, p[2]), (0.6, 1.5, 0.6), rot, False, None)
    s.lathe("BlackMetal", (p[0], y + 3.0, p[2]), [(0.2, 0), (0.12, 0.25), (0.06, 0.4)], 8)
    s.box("BlackMetal", _on_wall(x, y + 2.4, z, rot, 0.05), (0.5, 0.2, 0.1), rot)


def vent(s, x, y, z, rot, w=2.0, h=1.0):
    s.box("DarkMetal", _on_wall(x, y, z, rot, 0.05), (w, h, 0.1), rot)
    count = int(h / 0.2)
    for i in range(count):
        s.box("BlackMetal", _on_wall(x, y - h / 2 + 0.12 + i * 0.2, z, rot, 0.12), (w - 0.2, 0.05, 0.04), rot)


# Outdoors -------------------------------------------------------------------------------------------


def gable_roof(s, x1, z1, x2, z2, h, rise, mat="Slate", gable="BrickRed", overhang=1.2, trim="Stone", thick=0.5):
    """A pitched roof over a rectangle (walls up to h), the ridge along its longer side and
    rise studs above h, with gable walls filling both ends."""
    along_x = (x2 - x1) >= (z2 - z1)
    if along_x:
        a0, a1, c0, c1 = x1, x2, z1, z2
        axis, across = (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)

        def pt(a, c, y):
            return (a, y, c)
    else:
        a0, a1, c0, c1 = z1, z2, x1, x2
        axis, across = (0.0, 0.0, 1.0), (1.0, 0.0, 0.0)

        def pt(a, c, y):
            return (c, y, a)

    mid = (c0 + c1) / 2
    half_in = (c1 - c0) / 2
    half = half_in + overhang
    drop = overhang * rise / half_in
    run_h = rise + drop
    slope = math.hypot(half, run_h)
    centre_a = (a0 + a1) / 2
    for side in (-1, 1):
        n = norm(add((0.0, half, 0.0), scale(across, side * run_h)))
        eave = pt(centre_a, mid + side * half, h - drop)
        ridge = pt(centre_a, mid, h + rise)
        centre = add(scale(add(eave, ridge), 0.5), scale(n, -thick / 2))
        uz = cross(axis, n)
        s.obox(mat, centre, (a1 - a0 + overhang * 2, thick, slope), axis, n, uz)
    for a in (a0, a1):
        tri = [pt(a, c0, h), pt(a, c1, h), pt(a, mid, h + rise - 0.25)]
        s.polygon(gable, tri)
        s.polygon(gable, list(reversed(tri)))
    s.tube(trim, pt(a0 - overhang, mid, h + rise + 0.05), pt(a1 + overhang, mid, h + rise + 0.05), 0.28, 6)


def pyramid_roof(s, x, z, w, base_y, height, mat="Slate", finial="Brass"):
    """A square spire roof (clock towers)."""
    hw = w / 2
    apex = (x, base_y + height, z)
    corners = [(x - hw, base_y, z - hw), (x + hw, base_y, z - hw), (x + hw, base_y, z + hw), (x - hw, base_y, z + hw)]
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        s.polygon(mat, [b, a, apex])
    s.tube(finial, apex, add(apex, (0, 2.5, 0)), 0.12, 6)
    s.lathe(finial, add(apex, (0, 0.6, 0)), [(0.0, 0), (0.35, 0.3), (0.0, 0.7)], 10)


def lantern_post(s, x, z, h=10.0, shadows=False, flicker=False, color=WARM, collide=True, glow=None, y=0.0):
    """A cast-iron lamp post with a glass lantern, standing on the ground at height y."""
    s.lathe("BlackMetal", (x, y, z), [(0.55, 0), (0.55, 0.35), (0.35, 0.6), (0.24, 1.3), (0.17, 1.6), (0.15, h - 1.3),
                                      (0.26, h - 1.1), (0.26, h - 0.9)], 10)
    top = y + h - 0.9
    s.box("NeonWarm", (x, top + 0.7, z), (0.7, 1.1, 0.7))
    for dx in (-0.4, 0.4):
        for dz in (-0.4, 0.4):
            s.tube("BlackMetal", (x + dx, top, z + dz), (x + dx * 1.25, top + 1.35, z + dz * 1.25), 0.05, 4)
    s.lathe("BlackMetal", (x, top + 1.3, z), [(0.75, 0), (0.6, 0.15), (0.2, 0.7), (0.06, 1.0)], 8)
    s.cylinder("BlackMetal", (x, top - 0.05, z), 0.5, 0.12, 8)
    s.light("spot", (x, top + 0.3, z), color, h + 14, 2.6, shadows, "Bottom", 80, flicker)
    if glow if glow is not None else shadows:
        s.light("point", (x, top + 0.8, z), color, 9, 0.7, False, flicker=flicker)
    if collide:
        s.collider((x, y + h / 2, z), (0.6, h, 0.6))


def bollard_light(s, x, z, color=WARM):
    s.lathe("BlackMetal", (x, 0, z), [(0.35, 0), (0.3, 2.2), (0.35, 2.4), (0.0, 2.6)], 10)
    s.box("NeonWarm", (x, 2.0, z), (0.5, 0.35, 0.5))
    s.light("point", (x, 2.0, z), color, 8, 0.6)


def hedge(s, x1, z1, x2, z2, h, collide=True):
    x1, x2 = min(x1, x2), max(x1, x2)
    z1, z2 = min(z1, z2), max(z1, z2)
    s.box("Hedge", ((x1 + x2) / 2, h / 2, (z1 + z2) / 2), (x2 - x1, h, z2 - z1), skip=("-y",), collide=collide)


def puddle(s, x, z, rx, rz, y=0.03, seed=0):
    import random as _r

    rng = _r.Random(seed or int(x * 7 + z * 13))
    pts = []
    count = 14
    for k in range(count):
        a = 2 * math.pi * k / count
        wob = 0.8 + rng.random() * 0.35
        pts.append((x + math.cos(a) * rx * wob, y, z + math.sin(a) * rz * wob))
    s.polygon("Puddle", list(reversed(pts)))


def pier_wall(s, x1, z1, x2, z2, h, pier_every=12.0, mat="BrickRed", pier="Stone", thick=1.4, collide_h=12.0):
    """A brick boundary wall with stone piers and coping."""
    length, t, n, rot = wall_frame((x1, z1), (x2, z2))
    mid = ((x1 + x2) / 2, h / 2, (z1 + z2) / 2)
    s.box(mat, mid, (length, h, thick), rot, skip=("-y",))
    s.box(pier, (mid[0], h + 0.2, mid[2]), (length + 0.4, 0.4, thick + 0.5), rot, skip=("-y",))
    count = max(1, round(length / pier_every))
    for i in range(count + 1):
        p = point_on((x1, z1), t, length * i / count, 0)
        s.box(pier, (p[0], (h + 1.2) / 2, p[2]), (thick + 0.8, h + 1.2, thick + 0.8), rot, skip=("-y",))
        s.lathe(pier, (p[0], h + 1.2, p[2]), [(0.9, 0), (0.5, 0.5), (0.0, 0.9)], 4)
    s.collider((mid[0], collide_h / 2, mid[2]), (length, collide_h, thick), rot)


# Furniture built with the scene (so its size matches gameplay exactly) ----------------------------


def counter(s, x, z, rot, w, top="MarbleWhite", body="WhiteTrim", h=3.5, d=2.4):
    """A counter with cupboard doors on its front (the side rot faces); top at height h."""
    s.box(body, (x, h / 2 - 0.05, z), (w, h - 0.1, d), rot)
    s.box(top, (x, h - 0.05, z), (w + 0.2, 0.1, d + 0.2), rot)
    s.collider((x, h / 2, z), (w, h, d), rot)
    turn = ry(rot)
    doors = max(1, int(w / 2))
    for i in range(doors):
        u = -w / 2 + (i + 0.5) * w / doors
        p = turn((u, 0, -d / 2 - 0.02))
        s.box("BlackTrim", (x + p[0], h * 0.45, z + p[2]), (w / doors - 0.2, h * 0.7, 0.04), rot)
        # (The handle's back stands inside the door, 0.03 off the door's own back: at 0.02, inside or not, the two
        # read as faces that flicker.)
        k = turn((u + w / doors * 0.3, 0, -d / 2 - 0.07))
        s.box("Steel", (x + k[0], h * 0.62, z + k[2]), (0.1, 0.5, 0.08), rot)


def table(s, x, z, w, d, top="Wood", legs="BlackMetal", h=2.75, rot=0.0, collide=True):
    """A table whose top is at height h (sheets of paper rest on 2.8)."""
    s.box(top, (x, h - 0.1, z), (w, 0.2, d), rot)
    turn = ry(rot)
    for dx in (-w / 2 + 0.3, w / 2 - 0.3):
        for dz in (-d / 2 + 0.3, d / 2 - 0.3):
            p = turn((dx, 0, dz))
            s.box(legs, (x + p[0], (h - 0.2) / 2, z + p[2]), (0.2, h - 0.2, 0.2), rot)
    if collide:
        s.collider((x, h / 2, z), (w, h, d), rot)
