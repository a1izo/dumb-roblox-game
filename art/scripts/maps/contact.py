"""Contact darkness: the soft dark where things meet the floor (the owner's graphics plan, 2026-11-13, phase 4; promised
to him on 2026-11-01). Roblox computes no ambient occlusion a script can steer, so a desk on carpet or a wall on a
floor reads as pasted on. Two things are laid on a floor as flat, near-black, mostly clear boxes of the look
"ContactDark", stacked from the widest and faintest to the narrowest and darkest so their edges step into a soft one
(a texture would do it in one, but a texture is an upload the owner has to agree to):

- under each piece of furniture (a desk, table, sofa, cabinet, shelf: its footprint from the prop catalog, grown by
  FURNITURE_GROW), and
- along the foot of each wall, on both sides, as a soft line.

Strength: about a third black under the thing itself, falling to a tenth at the rim, so it is "missed if it went", not
a drawn patch. It changes the venue's meshes, so a venue that uses it goes
up a version and the owner has to import its new FBX (a venue's CONTACT_DARKNESS = True switches it on).
"""

import math

from maps import catalog, rugs

LOOK = "ContactDark"
LIFT = 0.04  # over the floor, the first layer; each further one a hair higher
STEP = 0.012
# The layers, from the widest in, each how far past its edge: every one is the same look (one layer is 10% black, see
# matlib), so where they overlap they add up: four on the middle of a desk's footprint are about 34%, one at the rim 10%.
FURNITURE = (0.7, 0.4, 0.2, 0.0)  # past a footprint
WALL = (1.5, 0.9, 0.45)  # out of a wall's face: three at its foot are about 27%
CREASE = (1.7, 1.0, 0.45)  # out from a wall along the ceiling
CREASE_LIFT = 0.1  # under the ceiling: clear of the plaster and slat ceilings hung a hair below the slab's
CORNER = (1.1, 0.65, 0.3)  # out from an inside corner along each wall
CORNER_LIFT = 0.15  # off the wall: over its grime (0.03), its scuffs (0.07) and the door frames' faces, or they flicker
FURNITURE_WORDS = ("Desk", "Table", "Sofa", "Cabinet", "Bookshelf", "Bookcase", "Shelf", "Shelving", "Counter", "Bench",
                   "Locker", "Fridge", "Rack", "Bed", "Cabin")
FLOOR_SLACK = 0.35  # a prop or wall whose foot is this near a level stands on it
FLAT_ONLY = ("+z", "-z", "+x", "-x", "-y")  # only the top face of a layer is drawn
WALL_MIN_HEIGHT = 6.0
WALL_MAX_THICK = 1.6


def looks_like_furniture(key):
    return any(word in key for word in FURNITURE_WORDS)


def _on_rug(s, x, z, reach, floor):
    """Whether something of half-size reach at (x, z) stands on a rug: its layers then go over the rug, or the two
    flicker where they lie in one plane."""
    for rx, rz, w, d, rot, y in s.rugs:
        a = math.radians(rot)
        dx, dz = x - rx, z - rz
        lx, lz = dx * math.cos(a) - dz * math.sin(a), dx * math.sin(a) + dz * math.cos(a)
        if abs(y - floor) < 0.1 and abs(lx) < w / 2 + reach and abs(lz) < d / 2 + reach:
            return True
    return False


def under_props(s, levels, keys=None):
    """A stack of layers under each piece of furniture that stands on one of `levels` (the floors' heights). Returns how
    many pieces got one."""
    cat = catalog.load()
    done = 0
    for key, x, y, z, rot, sc, *rest in s.props:
        info = cat.get(key)
        if info is None or (keys is not None and key not in keys) or not looks_like_furniture(key):
            continue
        floor = next((lv for lv in levels if abs(y - lv) <= FLOOR_SLACK), None)
        if floor is None:
            continue
        w, h, d = info["size"]
        w, d = w * sc, d * sc
        if w * d < 1.5 or h * sc < 1.2:
            continue
        lift = LIFT + (rugs.HEIGHT if _on_rug(s, x, z, max(w, d) / 2, floor) else 0.0)
        for k, grow in enumerate(FURNITURE):
            s.box(LOOK, (x, floor + lift + STEP * k, z), (w + 2 * grow, 0.02, d + 2 * grow), rot, skip=FLAT_ONLY)
        done += 1
    return done


def wall_bases(s, levels):
    """A soft line along the foot of each wall (a tall thin collider standing on a level), on both its sides. Returns how
    many walls got one."""
    done = 0
    for cx, cy, cz, sx, sy, sz, rot, _query, look in s.colliders:
        if look == "CurtainGlass" or sy < WALL_MIN_HEIGHT or min(sx, sz) > WALL_MAX_THICK:
            continue
        floor = next((lv for lv in levels if abs((cy - sy / 2) - lv) <= FLOOR_SLACK), None)
        if floor is None:
            continue
        a = math.radians(rot)
        local_x, local_z = (math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))  # the box's axes in the plan
        if sx <= sz:  # thin in x: the wall runs along its z
            length, thick, across = sz, sx, local_x
        else:
            length, thick, across = sx, sz, local_z
        for k, out in enumerate(WALL):
            size = (out, 0.02, length) if sx <= sz else (length, 0.02, out)
            for side in (1, -1):
                off = side * (thick / 2 + out / 2)
                s.box(LOOK, (cx + across[0] * off, floor + LIFT + STEP * k, cz + across[1] * off), size, rot,
                      skip=FLAT_ONLY)
        done += 1
    return done


# Where walls meet the ceiling and each other (the owner's yes, 2026-11-30: "dark strips in ceiling creases and wall corners").

DOWN_ONLY = ("+y", "+z", "-z", "+x", "-x")
TOUCH = 0.5  # two walls this near each other meet


def _walls(s):
    """The tall thin colliders standing square to the map, not glass: (x0, x1, z0, z1, foot, top, along x)."""
    out = []
    for cx, cy, cz, sx, sy, sz, rot, _query, look in s.colliders:
        if look == "CurtainGlass" or sy < WALL_MIN_HEIGHT or min(sx, sz) > WALL_MAX_THICK or max(sx, sz) < 2.0:
            continue
        turn = rot % 180
        if min(turn, 180 - turn) > 0.5 and abs(turn - 90) > 0.5:
            continue
        if abs(turn - 90) <= 0.5:
            sx, sz = sz, sx
        out.append((cx - sx / 2, cx + sx / 2, cz - sz / 2, cz + sz / 2, cy - sy / 2, cy + sy / 2, sx > sz))
    return out


def creases(s, ceilings):
    """A soft line on the ceiling along the top of each wall that reaches it, on both sides. Returns how many walls got one."""
    done = 0
    for x0, x1, z0, z1, _foot, top, along in _walls(s):
        ceiling = next((c for c in ceilings if abs(top - c) <= 1.1), None)
        if ceiling is None:
            continue
        for k, out in enumerate(CREASE):
            y = ceiling - CREASE_LIFT - STEP * k
            for side in (1, -1):
                if along:
                    z = (z1 + out / 2) if side > 0 else (z0 - out / 2)
                    s.box(LOOK, ((x0 + x1) / 2, y, z), (x1 - x0, 0.02, out), 0, skip=DOWN_ONLY)
                else:
                    x = (x1 + out / 2) if side > 0 else (x0 - out / 2)
                    s.box(LOOK, (x, y, (z0 + z1) / 2), (out, 0.02, z1 - z0), 0, skip=DOWN_ONLY)
        done += 1
    return done


def corners(s, levels, ceilings):
    """A soft upright line on both walls of each inside corner: where the end of one wall meets the face of another. Returns
    how many corners got one."""
    walls = _walls(s)
    done = 0
    seen = set()
    for ax0, ax1, az0, az1, afoot, atop, _ in (w for w in walls if w[6]):  # (a runs along x, b along z)
        for bx0, bx1, bz0, bz1, bfoot, btop, _ in (w for w in walls if not w[6]):
            foot, top = max(afoot, bfoot), min(atop, btop)
            if top - foot < WALL_MIN_HEIGHT or ax0 > bx1 + TOUCH or ax1 < bx0 - TOUCH or az0 > bz1 + TOUCH or az1 < bz0 - TOUCH:
                continue
            level = next((c for c in levels if abs(foot - c) <= FLOOR_SLACK), foot)
            ceiling = next((c for c in ceilings if abs(top - c) <= 1.1), top)
            for sx in (1, -1):  # the four quarters round the crossing: a corner is where both walls run on into it
                for sz in (1, -1):
                    face_x, face_z = (bx1 if sx > 0 else bx0), (az1 if sz > 0 else az0)
                    run_a = (ax1 - face_x) if sx > 0 else (face_x - ax0)
                    run_b = (bz1 - face_z) if sz > 0 else (face_z - bz0)
                    if min(run_a, run_b) < CORNER[0]:
                        continue
                    spot = (round(face_x, 1), round(face_z, 1), sx, sz, level)
                    if spot in seen:
                        continue
                    seen.add(spot)
                    height, middle = ceiling - level - 0.1, (ceiling + level) / 2
                    for k, out in enumerate(CORNER):
                        off = CORNER_LIFT + STEP * k
                        s.box(LOOK, (face_x + sx * out / 2, middle, face_z + sz * off), (out, height, 0.02), 0,
                              skip=("+y", "-y", "+x", "-x", "-z" if sz > 0 else "+z"))
                        s.box(LOOK, (face_x + sx * off, middle, face_z + sz * out / 2), (0.02, height, out), 0,
                              skip=("+y", "-y", "+z", "-z", "-x" if sx > 0 else "+x"))
                    done += 1
    return done
