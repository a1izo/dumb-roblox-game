"""The Agency's fit-out kit: partitions with doors and glass (clear glass lets a letter flash through,
frosted glass, closed blinds, walls and the one-way mirror do not), closed doors, counters and
tables built with the scene (so a sheet of paper rests exactly on them), stairs that are solid
underneath with an invisible guard over their rails, balcony railings, ceiling fittings, and desks
whose lamps really light.

Rotations follow the map kit: rot 0 faces -Z, 90 faces -X, 180 faces +Z, -90 faces +X. A wall
from a to b has its "n" side at (dz, -dx) of its direction: north for a wall running east, east
for one running south."""

import math

from maps import city, kit, lightbook
from maps import geo2d as g2

WARM = (255, 214, 170)
LAMP = (255, 206, 150)
COOL = (200, 216, 255)
DOOR_H = 8.4
GUARD = 12.0  # the invisible wall over a railing or a stair's rail: nobody climbs over


def facing(dx, dz):
    """The rot that faces direction (dx, dz)."""
    return math.degrees(math.atan2(-dx, -dz))


def turn(rot, lx, lz):
    """A local (x, z) offset turned by rot (the map kit's ry)."""
    a = math.radians(rot)
    return (lx * math.cos(a) + lz * math.sin(a), -lx * math.sin(a) + lz * math.cos(a))


# Walls -------------------------------------------------------------------------------------------------

GLASS = {
    # kind: (pane material, blinds, a flash passes)
    "clear": ("Glass", False, True),
    "frosted": ("GlassFrosted", False, False),
    "blinds": ("Glass", True, False),
    "mirror": ("MirrorGlass", False, False),
}


# Every inner wall built so far, (a, b, thickness): the curtain wall puts a mullion where one meets its glass
# (shell.flush). Emptied for each build (reset).
JOINS = []


def reset():
    JOINS.clear()


def partition(s, a, b, y0, y1, mat_n="PlasterGrey", mat_s="PlasterGrey", doors=(), glass=None, spans=None,
              sill=3.2, head=9.4, thick=0.6, trim=True, core=None, dado_n=None, dado_s=None, wear=False, dado_h=None):
    """An inner wall from a to b (x, z) between floor y0 and ceiling y1. doors: [(distance from a
    to the door's middle, width)]. glass: a GLASS kind for windows along the wall above waist
    height, all along it between the doors, or only over spans [(u0, u1)] when given.
    dado_n / dado_s: the lower wall of that side in another finish up to a rail, (material, rail material[,
    stiles every so many studs]): two-tone paint, or panelling when stiles are given. dado_h: their height, DADO_H unless given (the plain-wall bands are 3.5, graphics plan phase 11 step 5; never
    on a wall with a window sill, 3.2). wear: scuffs, tape marks and the
    dirt round a switch on both faces (kit.wear, graphics plan phase 12); only the rooms that get used."""
    JOINS.append((tuple(a), tuple(b), thick))
    length = math.dist(a, b)
    ops = []
    for at, w in doors:
        ops.append({"at": at, "w": w, "bottom": y0, "top": y0 + DOOR_H, "kind": "door", "frame": "DarkMetal",
                    "casing": 0.3})
    if glass:
        pane, blinds, through = GLASS[glass]
        if spans is None:
            cuts = sorted((at - w / 2 - 0.8, at + w / 2 + 0.8) for at, w in doors)
            spans, cursor = [], 0.6
            for c0, c1 in cuts:
                spans.append((cursor, c0))
                cursor = c1
            spans.append((cursor, length - 0.6))
        for u0, u1 in spans:
            if u1 - u0 < 1.4:
                continue
            ops.append({"at": (u0 + u1) / 2, "w": u1 - u0, "bottom": y0 + sill, "top": y0 + head, "kind": "window",
                        "frame": "BlackMetal", "mullions": "BlackMetal", "cols": max(1, round((u1 - u0) / 4.5)),
                        "rows": 1, "glass": pane, "blinds": blinds, "blinds_side": 1, "slat": "CreamTrim",
                        "sill": "BlackMetal", "casing": 0.2, "see_through": through})
    trims = {"base": "BlackTrim", "grime": True, "wear": wear} if trim else None

    def dado(spec):
        if not spec:
            return trims
        # (A side with a dado always has its skirting, even on a wall otherwise left bare.)
        out = dict(trims or {"base": "BlackTrim", "grime": True, "wear": wear}, wainscot=(spec[0], dado_h or DADO_H), rail=spec[1])
        if len(spec) > 2:
            out["stiles"] = spec[2]
        return out

    # (Up to the ceiling: no top, which only lay over other walls' tops above it and flickered with them.)
    kit.wall(s, a, b, y1, thick=thick, base=y0, core=core or mat_n, side_n=mat_n, side_s=mat_s, openings=ops,
             trim_n=dado(dado_n), trim_s=dado(dado_s), covered=True)


# A dado's rail: under a glass partition's sill (3.2) and its casings (from 3.0), clear of both.
DADO_H = 2.8


def notice(s, x, z, out, y, w, index):
    """A small notice from the Bureau's own sheet (maps/prints.py "AgencyNotes": 0 the fire notice, 1 a duty roster, 2 a
    memo, 3 a handwritten note, 4 "authorised persons only", 5 a cleaning rota) taped to a wall face: x, z at the face,
    out the unit vector (x, z) away from it, y its middle, w its width (a sheet of paper's height is 1.414 times that).
    Two scraps of tape at its top corners, the wear sheet's tape marks being where such a notice came down."""
    from maps import prints

    h = w * prints.TALL
    right = (out[1], -out[0])
    f = (x + out[0] * 0.10, z + out[1] * 0.10)
    a = (f[0] - right[0] * w / 2, f[1] - right[1] * w / 2)
    b = (f[0] + right[0] * w / 2, f[1] + right[1] * w / 2)
    prints.paste(s, "AgencyNotes", a, b, y - h / 2, y + h / 2, out, index)
    rot = math.degrees(math.atan2(-right[1], right[0]))
    for sign in (-1, 1):
        c = (f[0] + right[0] * sign * (w / 2 - 0.12) + out[0] * 0.02, f[1] + right[1] * sign * (w / 2 - 0.12) + out[1] * 0.02)
        s.box("CreamTrim", (c[0], y + h / 2 - 0.08, c[1]), (0.22, 0.1, 0.02), rot + sign * 8)


def closed_door(s, x, z, rot, y=0.0, w=4.0, leaf="WoodPanel", sign=None):
    """A shut door flat on a wall face (x, z at the face, rot facing out of it): frame, leaf, a
    handle, and an optional plate over it."""
    back = turn(rot, 0, -0.08)
    s.box("DarkMetal", (x + back[0], y + DOOR_H / 2 + 0.15, z + back[1]), (w + 0.6, DOOR_H + 0.3, 0.16), rot)
    front = turn(rot, 0, -0.18)
    s.box(leaf, (x + front[0], y + DOOR_H / 2, z + front[1]), (w, DOOR_H, 0.1), rot)
    h = turn(rot, w / 2 - 0.5, -0.3)
    s.box("Steel", (x + h[0], y + 3.6, z + h[1]), (0.12, 0.5, 0.12), rot)
    if sign:
        p = turn(rot, 0, -0.26)
        s.box("BlackTrim", (x + p[0], y + DOOR_H + 1.0, z + p[1]), (w * 0.8, 0.8, 0.06), rot)
        q = turn(rot, 0, -0.3)
        s.sign((x + q[0], y + DOOR_H + 1.0, z + q[1]), rot, w * 0.75, 0.7, sign, "GothamBold", (230, 230, 230), None)


def framed(s, x, y, z, rot, w, index, frame="Wood", border=0.18):
    """A framed print from the Agency's sheet (maps/prints.py: 0 and 1 citations, 2 the city at night, 3 the tower's
    blueprint, 4 the evacuation plan, 5 the recording notice) on a wall face: x, z at the face, y its middle, rot
    facing out of the wall, w the print's width (its height is a sheet of paper's, 1.414 times that)."""
    from maps import prints  # (it needs Blender to draw the sheet; the checks import this module without it)

    h = w * prints.TALL
    c = turn(rot, 0, -0.07)
    s.box(frame, (x + c[0], y, z + c[1]), (w + border * 2, h + border * 2, 0.14), rot, skip=("+z",))
    out = turn(rot, 0, -1)
    right = turn(rot, 1, 0)
    f = turn(rot, 0, -0.18)  # (0.04 proud of the frame's face: closer, the two flickered)
    a = (x + f[0] - right[0] * w / 2, z + f[1] - right[1] * w / 2)
    b = (x + f[0] + right[0] * w / 2, z + f[1] + right[1] * w / 2)
    prints.paste(s, "Agency", a, b, y - h / 2, y + h / 2, out, index)


def board(s, x, y, z, rot, w, index):
    """A board or poster from BoardArt (nightlife.draw_board: 0 the precincts' map, 1 the night shift, 2 notices on cork,
    3 who answers to whom, 4 "power cut? take the stairs", 5 "look twice", 6 the green notice board, 7 the towers' heights)
    on a wall face: x, z at the face, y its middle, rot facing out of the wall, w its width (half as high)."""
    from maps import nightlife, shopfronts

    h = w / 2
    c, out, right = turn(rot, 0, -0.06), turn(rot, 0, -1), turn(rot, 1, 0)
    s.box("BlackTrim", (x + c[0], y, z + c[1]), (w + 0.12, h + 0.12, 0.12), rot, skip=("+z",))
    f = turn(rot, 0, -0.16)
    a, b = ((x + f[0] + right[0] * k * w / 2, z + f[1] + right[1] * k * w / 2) for k in (-1, 1))
    u0, v0, u1, v1 = nightlife.board_cell(index)
    shopfronts.facing_quad(s, "BoardArt", [(a[0], y - h / 2, a[1]), (b[0], y - h / 2, b[1]), (b[0], y + h / 2, b[1]),
                                           (a[0], y + h / 2, a[1])], (out[0], 0, out[1]),
                           [(u1, v0), (u0, v0), (u0, v1), (u1, v1)])


def acoustic(s, x, y, z, rot, cols, rows, size=2.4):
    """Padded squares on a wall face, as an interview room has: x, z the middle of the panel at the face, y its middle."""
    for i in range(cols):
        for j in range(rows):
            p = turn(rot, (i - (cols - 1) / 2) * (size + 0.12), -0.12)
            s.box("Fabric" if (i + j) % 2 else "PlasterDark",
                  (x + p[0], y + (j - (rows - 1) / 2) * (size + 0.12), z + p[1]), (size, size, 0.24), rot, skip=("+z",))


# The office desk's CRT (props_agency's BureauDesk), measured on the model: its face's sides (the desk's own x), and its
# foot and head (y, z). The face leans back a little.
SCREEN_X, SCREEN_FOOT, SCREEN_HEAD = (-1.28, 1.08), (3.515, 0.341), (4.827, 0.479)


def screens(s):
    """What each desk's computer was left showing (nightlife.ScreenArt), over the model's own plain glowing face."""
    from maps import nightlife, shopfronts

    last = None
    for k, p in enumerate([p for p in s.props if p[0] == "BureauDesk"]):
        _, x, y, z, rot, size = p[:6]
        index = (k * 5 + int(abs(x) * 3 + abs(z) * 7)) % 8
        index = (index + 1) % 8 if index == last else index  # (two desks back to back never show the same)
        last = index

        def at(lx, foot):
            q = turn(rot, lx * size, (foot[1] - 0.03) * size)
            return (x + q[0], y + foot[0] * size, z + q[1])

        u0, v0, u1, v1 = nightlife.screen_cell(index)
        out = turn(rot, 0, -1)
        lo, hi = SCREEN_X[0] + 0.05, SCREEN_X[1] - 0.05
        foot, head = (SCREEN_FOOT[0] + 0.05, SCREEN_FOOT[1] + 0.005), (SCREEN_HEAD[0] - 0.05, SCREEN_HEAD[1] - 0.005)
        shopfronts.facing_quad(s, "ScreenArt", [at(lo, foot), at(hi, foot), at(hi, head), at(lo, head)], (out[0], 0, out[1]),
                               [(u1, v0), (u0, v0), (u0, v1), (u1, v1)])


def plaque(s, x, y, z, rot, w, h, text, fg=(236, 232, 220), bg=(24, 24, 28), glow=None):
    """A sign board on a wall face (room names, directions)."""
    p = turn(rot, 0, -0.06)
    s.box("BlackTrim", (x + p[0], y, z + p[1]), (w + 0.2, h + 0.2, 0.08), rot)
    q = turn(rot, 0, -0.12)
    s.sign((x + q[0], y, z + q[1]), rot, w, h, text, "GothamBold", fg, bg, glow=glow)


# Furniture made with the scene --------------------------------------------------------------------------


def counter(s, x, z, rot, w, d=2.4, h=3.5, y=0.0, top="WhiteTrim", body="PlasterGrey"):
    s.box(body, (x, y + h / 2 - 0.05, z), (w, h - 0.1, d), rot)
    s.box(top, (x, y + h - 0.05, z), (w + 0.2, 0.1, d + 0.2), rot)
    s.collider((x, y + h / 2, z), (w, h, d), rot, True, body)
    return y + h + 0.05


def table(s, x, z, w, d, rot=0.0, y=0.0, top="Wood", legs="BlackMetal", h=2.75):
    """A table (its top at y + 2.8, where sheets of paper rest)."""
    s.box(top, (x, y + h - 0.1, z), (w, 0.2, d), rot)
    for dx in (-w / 2 + 0.3, w / 2 - 0.3):
        for dz in (-d / 2 + 0.3, d / 2 - 0.3):
            p = turn(rot, dx, dz)
            s.box(legs, (x + p[0], y + (h - 0.2) / 2, z + p[1]), (0.2, h - 0.2, 0.2), rot)
    s.collider((x, y + h / 2 + 0.025, z), (w, h + 0.05, d), rot, True, top)
    return y + h + 0.05


def chairs_round(s, x, z, w, d, rot=0.0, y=0.0, key="Chair"):
    """Chairs at a table's two long sides, facing it."""
    for side in (1, -1):
        for k in (-1, 1) if w > 4.5 else (0,):
            p = turn(rot, k * w / 4, side * (d / 2 + 1.2))
            s.prop(key, x + p[0], z + p[1], rot + (0 if side > 0 else 180), 1.0, y)


# Desks ---------------------------------------------------------------------------------------------------

# Where the base Desk prop's lamp bulb is, from the desk's middle (Roblox local x, y, z).
DESK_LAMP = (2.4, 3.8, 0.06)


def desk(s, x, z, rot, y=0.0, lamp=True, chair=True, key="Desk"):
    """A desk (its CRT, papers and lamp), its chair on the side it faces, and the lamp's light."""
    s.prop(key, x, z, rot, 1.0, y)
    if chair:
        c = turn(rot, 0, -2.9)
        s.prop("OfficeChair", x + c[0], z + c[1], rot + 180, 1.0, y)
    if lamp:
        lx, ly, lz = DESK_LAMP
        p = turn(rot, lx, lz)
        s.light("point", (x + p[0], y + ly, z + p[1]), LAMP, 13, 0.8)


def desk_pair(s, x, z, rot, y=0.0, lamps=(True, False)):
    """Two desks back to back (a detectives' pair), rot facing the first one's chair side."""
    back = turn(rot, 0, 1.75)
    desk(s, x - back[0], z - back[1], rot, y, lamps[0])
    desk(s, x + back[0], z + back[1], rot + 180, y, lamps[1])


def desk_row(s, a, b, count, rot, y=0.0, lamp_every=2):
    for k in range(count):
        t = (k + 0.5) / count
        desk(s, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, rot, y, k % lamp_every == 0)


def screen_divider(s, x, z, rot, w, y=0.0, h=5.0, mat="Fabric"):
    """A low cubicle screen: fabric on a steel frame (it breaks sight lines at desk height)."""
    s.box(mat, (x, y + h / 2, z), (w, h, 0.4), rot)
    s.box("Steel", (x, y + h + 0.05, z), (w + 0.1, 0.1, 0.5), rot)
    for u in (-w / 2, w / 2):
        p = turn(rot, u, 0)
        s.box("Steel", (x + p[0], y + h / 2, z + p[1]), (0.12, h, 0.5), rot)
    s.collider((x, y + h / 2, z), (w, h, 0.4), rot, True, mat)


# Lights -------------------------------------------------------------------------------------------------

# After hours, but readable: the fittings left on light a little further and brighter than their
# nominal values (the game scales every lamp again by the map's preset).
ROOM_BRIGHTNESS = 1.35
ROOM_RANGE = 1.25


def panel(s, x, z, ceiling, w=4.0, d=1.2, color=WARM, range_=18, brightness=0.9, rot=0.0, on=True, flicker=False,
          shadows=False):
    """A frosted ceiling panel; off after hours unless on (the fitting is there either way).
    flicker: a tired tube that now and then cuts out for half a second (the client does it, rarely).
    shadows: its lamp may be given shadows (lightbook.pool)."""
    s.box("DarkMetal", (x, ceiling - 0.08, z), (w + 0.3, 0.16, d + 0.3), rot, skip=("+y",))
    if on:
        glow = "PanelWarm" if color[0] > color[2] else "PanelCool"
        # (Clear of the face's mesh, so the lamp may cast shadows: inside it, its own face blacked it out. A tired
        # lamp's face is its own part, which casts no shadow, so its light stays in it.)
        if flicker:
            # The face is the lamp's own part, so it goes dark with the light (in the scene's meshes it could not).
            lightbook.pool(s, (x, ceiling - 0.17, z), color, brightness * ROOM_BRIGHTNESS, flicker=True,
                           glow=lightbook.glow_of(glow, (w, 0.04, d)), rot=rot)
        else:
            s.box(glow, (x, ceiling - 0.17, z), (w, 0.04, d), rot, skip=("+y",))
            lightbook.pool(s, (x, ceiling - 0.55, z), color, brightness * ROOM_BRIGHTNESS, shadows=shadows)
    else:
        s.box("DiffuserOff", (x, ceiling - 0.17, z), (w, 0.04, d), rot, skip=("+y",))


def downlight(s, x, z, ceiling, color=WARM, range_=16, brightness=0.8, on=True, flicker=False, shadows=False):
    """A small round downlight in the ceiling. Its lamp is a round light just under the lens (lightbook: a spot
    down leaves a room's walls black in Roblox)."""
    s.cylinder("DarkMetal", (x, ceiling - 0.12, z), 0.55, 0.12, 12)
    if on:
        s.cylinder("NeonWarm" if color[0] > color[2] else "NeonCool", (x, ceiling - 0.16, z), 0.4, 0.04, 12)
        lightbook.pool(s, (x, ceiling - 0.5, z), color, brightness * ROOM_BRIGHTNESS, flicker=flicker, shadows=shadows)
    else:
        s.cylinder("DiffuserOff", (x, ceiling - 0.16, z), 0.4, 0.04, 12)


def ceiling_lights(s, rect, ceiling, kind, over, spacing=14.0, dead=(), flicker=(), color=WARM, range_=20.0,
                   brightness=0.9, size=None, shadows=()):
    """A room's ceiling fittings (lightbook's rules): one kind ("panel", "tube" or "downlight"), on the room's grid,
    turned along its long side, a lit fitting in the cell over each point of `over` (its desks, stations, doors).
    dead: points whose cells get a fitting that is off (a deliberate row, a corridor's far end); flicker: points
    whose lit fitting is a tired one; shadows: points whose lit fitting's lamp may cast shadows (the lamp over the
    room's main feature, one or two to a room and never two within 20 studs: the game gives shadows to the few
    nearest the camera, lightbook.pool). Returns the cells lit."""
    rot = lightbook.long_rot(rect)
    reach = lightbook.reach(spacing, range_) / ROOM_RANGE
    lit = lightbook.snap(rect, spacing, over)
    tired = set(lightbook.snap(rect, spacing, flicker))
    keyed = set(lightbook.snap(rect, spacing, shadows))
    off = [c for c in lightbook.snap(rect, spacing, dead) if c not in lit]
    for (x, z), on in [(c, True) for c in lit] + [(c, False) for c in off]:
        key = on and (x, z) in keyed
        if kind == "panel":
            w = size or 4.0
            panel(s, x, z, ceiling, w=w, color=color, range_=reach, brightness=brightness, rot=rot, on=on,
                  flicker=on and (x, z) in tired, shadows=key)
        elif kind == "tube":
            kit.tube_light(s, x, ceiling, z, length=size or 6.0, rot=rot, color=color,
                           range_=reach * ROOM_RANGE, brightness=brightness * ROOM_BRIGHTNESS, on=on,
                           flicker=on and (x, z) in tired, pool=True, shadows=key)
        elif kind == "downlight":
            downlight(s, x, z, ceiling, color=color, range_=reach, brightness=brightness, on=on,
                      flicker=on and (x, z) in tired, shadows=key)
        else:
            raise ValueError(kind)
    return lit


def beacon(s, x, y, z, rot):
    """A red emergency beacon over a doorway, on the wall's face that rot faces: dark until the blackout (World/Blackout
    lights it), when it leads the way out. Never on a ceiling fitting."""
    p = turn(rot, 0, -0.15)
    s.box("RedTrim", (x + p[0], y, z + p[1]), (1.2, 0.45, 0.3), rot)
    q = turn(rot, 0, -0.31)
    s.box("NeonRed", (x + q[0], y, z + q[1]), (0.9, 0.25, 0.04), rot)
    r = turn(rot, 0, -lightbook.WALL_OUT)
    s.light("point", (x + r[0], y, z + r[1]), lightbook.EMERGENCY, 22, 0.9, role="emergency", rot=rot, face="Front")


def wall_lamp(s, x, y, z, rot, color=COOL, range_=16, brightness=0.8):
    """A caged bulkhead lamp on a wall face (stair wells, service corners)."""
    p = turn(rot, 0, -0.2)
    s.box("BlackMetal", (x + p[0], y, z + p[1]), (1.4, 0.8, 0.4), rot)
    q = turn(rot, 0, -0.42)
    s.box("NeonCool" if color[2] >= color[0] else "NeonWarm", (x + q[0], y, z + q[1]), (1.1, 0.5, 0.04), rot)
    r = turn(rot, 0, -lightbook.WALL_OUT)
    lightbook.wall(s, (x + r[0], y, z + r[1]), rot, color, range_, brightness)


def exit_sign(s, x, y, z, rot):
    kit.exit_sign(s, x, y, z, rot)
    p = turn(rot, 0, -0.3)
    # (range 8 and 0.4 until 2026-11-26: the sign tints the wall round it, but the corridor picture has it colour the whole
    # end of the hall, the ceiling and the floor near it, so 13 and 0.8, graphics plan phase 11 step 3)
    lightbook.wall(s, (x + p[0], y, z + p[1]), rot, lightbook.EXIT, 13, 0.8)


# Stairs and rails ----------------------------------------------------------------------------------------


def stairs(s, g, a, b, y0, y1, width, mat="ConcreteDark", side_mat="ConcreteDark", step=0.7, rails=(True, True),
           rail_mat="Steel", glass=None):
    """A straight flight from a (at y0) to b (at y1), solid under its steps (nobody walks into
    its side or under it) with rails on the sides asked for and an invisible guard over them."""
    city.stairs(s, g, a, b, y0, y1, width, mat, side_mat, step=step)
    run = math.dist(a, b)
    d = ((b[0] - a[0]) / run, (b[1] - a[1]) / run)
    n = g2.normal_left(d)
    rot = g2.rot_of(n)
    rise = y1 - y0
    count = max(2, round(abs(rise) / 0.7))
    low = min(y0, y1)
    for i in range(count):
        t0, t1 = i / count, (i + 1) / count
        c = (a[0] + d[0] * run * (t0 + t1) / 2, a[1] + d[1] * run * (t0 + t1) / 2)
        under = min(y0 + rise * t0, y0 + rise * t1) - 0.2 - low
        if under > 0.4:
            s.collider((c[0], low + under / 2, c[1]), (width, under, run / count), rot, False, None)
        top = max(y0 + rise * t0, y0 + rise * t1)
        for side, on in zip((1, -1), rails):
            if on:
                p = (c[0] + n[0] * side * (width / 2 + 0.15), c[1] + n[1] * side * (width / 2 + 0.15))
                s.collider((p[0], top + GUARD / 2, p[1]), (0.3, GUARD, run / count + 0.05), rot, False, None)
    for side, on in zip((1, -1), rails):
        if not on:
            continue
        p = (a[0] + n[0] * side * (width / 2 - 0.1), a[1] + n[1] * side * (width / 2 - 0.1))
        q = (b[0] + n[0] * side * (width / 2 - 0.1), b[1] + n[1] * side * (width / 2 - 0.1))
        s.tube(rail_mat, (p[0], y0 + 3.4, p[1]), (q[0], y1 + 3.4, q[1]), 0.1, 8)
        if glass:
            pts = [(p[0], y0 + 0.4, p[1]), (q[0], y1 + 0.4, q[1]), (q[0], y1 + 3.3, q[1]), (p[0], y0 + 3.3, p[1])]
            s.polygon(glass, pts)
            s.polygon(glass, pts[::-1])
        else:
            for t in (0.0, 0.25, 0.5, 0.75, 1.0):
                x = p[0] + (q[0] - p[0]) * t
                z = p[1] + (q[1] - p[1]) * t
                yy = y0 + rise * t
                s.tube(rail_mat, (x, yy, z), (x, yy + 3.4, z), 0.06, 6, caps=False)


def balcony(s, points, y, glass="Glass", mat="Steel", h=3.6, guard=True):
    """A glass balustrade along a floor's edge, with the invisible guard over it (a flash seen
    through it passes: its collider lets sight lines through). guard=False for glass screens on
    a floor, where there is nothing to fall from."""
    for i in range(len(points) - 1):
        a, b = points[i], points[i + 1]
        length = math.dist(a, b)
        if length < 0.1:
            continue
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        rot = g2.rot_of(((b[0] - a[0]) / length, (b[1] - a[1]) / length))
        s.box(glass, (mid[0], y + h / 2, mid[1]), (length, h - 0.4, 0.06), rot)
        s.box(mat, (mid[0], y + h, mid[1]), (length + 0.1, 0.16, 0.24), rot)
        s.box(mat, (mid[0], y + 0.15, mid[1]), (length, 0.3, 0.24), rot)
        count = max(1, round(length / 4.0))
        for k in range(count + 1):
            px = a[0] + (b[0] - a[0]) * k / count
            pz = a[1] + (b[1] - a[1]) * k / count
            s.box(mat, (px, y + h / 2, pz), (0.14, h, 0.14), rot)
        s.collider((mid[0], y + h / 2, mid[1]), (length, h, 0.4), rot, False, None)
        if guard:
            s.collider((mid[0], y + h + GUARD / 2, mid[1]), (length, GUARD, 0.4), rot, False, None)


def railing(s, points, y, h=3.4, mat="Steel"):
    """A steel rail (a landing's edge over a stair), solid for movement, with its guard."""
    for i in range(len(points) - 1):
        a, b = points[i], points[i + 1]
        kit.railing(s, [a, b], h=h, mat=mat, base=y, collide=False)
        length = math.dist(a, b)
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        rot = g2.rot_of(((b[0] - a[0]) / length, (b[1] - a[1]) / length))
        s.collider((mid[0], y + h / 2, mid[1]), (length, h, 0.4), rot, False, None)
        s.collider((mid[0], y + h + GUARD / 2, mid[1]), (length, GUARD, 0.4), rot, False, None)


def floor_faces(s, poly, y, mat, holes=()):
    """The visible floor of a room (convex pieces, minus holes) at y."""
    pieces = g2.subtract_all([g2.ccw(p) for p in g2.convex_pieces(poly)], [g2.ccw(h) for h in holes])
    for piece in pieces:
        if abs(g2.area(piece)) > 0.05:
            city.up_face(s, mat, piece, y)


def _offset_poly(poly, insets):
    """The polygon with each edge moved in by its own inset (poly counter-clockwise in the math plane)."""
    n = len(poly)
    lines = []
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        length = math.dist(a, b)
        d = ((b[0] - a[0]) / length, (b[1] - a[1]) / length)
        inward = (-d[1], d[0])
        lines.append(((a[0] + inward[0] * insets[i], a[1] + inward[1] * insets[i]), d))
    out = []
    for i in range(n):
        (p, d), (q, e) = lines[i - 1], lines[i]
        den = d[0] * e[1] - d[1] * e[0]
        t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
        out.append((p[0] + d[0] * t, p[1] + d[1] * t))
    return out


def _line_spans(poly, axis, value):
    """Where the line x = value (axis 0) or z = value (axis 1) runs inside the polygon: [(start, end)] along the
    other axis."""
    hits = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if (a[axis] - value) * (b[axis] - value) < 0:
            t = (value - a[axis]) / (b[axis] - a[axis])
            hits.append(a[1 - axis] + (b[1 - axis] - a[1 - axis]) * t)
    hits.sort()
    return [(hits[k], hits[k + 1]) for k in range(0, len(hits) - 1, 2)]


def coffers(s, poly, ceiling, xs, zs, insets, mat="WoodPanel", w=0.7, depth=0.8):
    """A coffered ceiling under a finished one at `ceiling`: a band round the room `insets[i]` off each edge of poly
    (a wall's face, or clear of the curtain wall's blinds and mullions), and beams across it on the lines x in xs and
    z in zs, ending in the band. Keep the room's fittings in the cells, off the lines. The beams running along x sit
    a hair shallower, so where two cross their undersides never lie in one plane."""
    poly = list(poly)
    if g2.area(poly) < 0:
        poly.reverse()
        insets = list(insets[-2::-1]) + [insets[-1]]  # edge i of the reversed polygon is edge n - 2 - i
    outer = _offset_poly(poly, insets)
    inner = _offset_poly(poly, [v + w for v in insets])
    bottom = ceiling - depth
    n = len(poly)
    for i in range(n):
        o0, o1 = outer[i], outer[(i + 1) % n]
        i0, i1 = inner[i], inner[(i + 1) % n]
        city.down_face(s, mat, [o0, o1, i1, i0], bottom)
        a, b = poly[i], poly[(i + 1) % n]
        length = math.dist(a, b)
        inward = (-(b[1] - a[1]) / length, (b[0] - a[0]) / length)
        city.vquad(s, mat, i0, i1, bottom, ceiling, inward)  # (its outer face looks at the wall or out of the glass)
    for x in xs:
        for z0, z1 in _line_spans(inner, 0, x):
            s.box(mat, (x, ceiling - depth / 2, (z0 + z1) / 2), (w, depth, z1 - z0), skip=("+y", "+z", "-z"))
    for z in zs:
        for x0, x1 in _line_spans(inner, 1, z):
            s.box(mat, ((x0 + x1) / 2, ceiling - (depth - 0.02) / 2, z), (x1 - x0, depth - 0.02, w),
                  skip=("+y", "+x", "-x"))


def ceiling_faces(s, poly, y, mat, holes=()):
    pieces = g2.subtract_all([g2.ccw(p) for p in g2.convex_pieces(poly)], [g2.ccw(h) for h in holes])
    for piece in pieces:
        if abs(g2.area(piece)) > 0.05:
            city.down_face(s, mat, piece, y)
