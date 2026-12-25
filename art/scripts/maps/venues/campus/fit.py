"""The campus fit-out kit, copied from Agency HQ's (agency/fit.py), not imported, so each venue can
change its own:
- partitions with doors and glass (clear glass lets a letter flash through; frosted glass,
  closed blinds and walls do not);
- closed doors and plaques;
- counters and tables built with the scene, so a sheet of paper rests exactly on them;
- stairs that are solid underneath with an invisible guard over their rails, balcony
  railings;
- ceiling fittings;
- desks whose lamps really light.

Added here:
- a stair foot closed with a rope and a sign;
- the build check that keeps every station's worker side clear.

Rotations follow the map kit: rot 0 faces -Z, 90 faces -X, 180 faces +Z, -90 faces +X. A wall
from a to b has its "n" side at (dz, -dx) of its direction: north for a wall running east, east
for one running south."""

import math

from maps import catalog, city, kit, lightbook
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


def poster(s, x, y, z, rot, w, h, sheet, off=0.04):
    """Poster number `sheet` of the campus's printed sheet (maps/prints.py), pasted on the wall at
    (x, z) and facing rot; off: how far it stands off the wall (one pasted over another's edge
    takes a little more). Its sheets are 1 wide to 1.414 high."""
    from maps import prints

    out, along = turn(rot, 0, -1), turn(rot, 1, 0)
    a = (x - along[0] * w / 2 + out[0] * off, z - along[1] * w / 2 + out[1] * off)
    b = (x + along[0] * w / 2 + out[0] * off, z + along[1] * w / 2 + out[1] * off)
    prints.paste(s, "Campus", a, b, y - h / 2, y + h / 2, out, sheet)


def picture(s, x, y, z, rot, w, index, frame="BlackTrim"):
    """A chart or picture from CampusArt (nightlife.draw_campus: 0 the periodic table, 1 the campus map, 2 moths, 3 the
    ginkgo, 4 tomorrow's timetable, 5 the clubs' notices on cork, 7 the lake in oils) on a wall face: x, z at the face,
    y its middle, rot facing out of the wall, w its width (half as high)."""
    from maps import nightlife, shopfronts

    h = w / 2
    c, out, right = turn(rot, 0, -0.06), turn(rot, 0, -1), turn(rot, 1, 0)
    s.box(frame, (x + c[0], y, z + c[1]), (w + 0.12, h + 0.12, 0.12), rot, skip=("+z",))
    f = turn(rot, 0, -0.16)
    a, b = ((x + f[0] + right[0] * k * w / 2, z + f[1] + right[1] * k * w / 2) for k in (-1, 1))
    u0, v0, u1, v1 = nightlife.board_cell(index)
    shopfronts.facing_quad(s, "CampusArt", [(a[0], y - h / 2, a[1]), (b[0], y - h / 2, b[1]), (b[0], y + h / 2, b[1]),
                                            (a[0], y + h / 2, a[1])], (out[0], 0, out[1]),
                           [(u1, v0), (u0, v0), (u0, v1), (u1, v1)])


def standing_sign(s, x, z, rot, text, snow=True):
    """A white board standing on its own feet, lettered down its front, facing rot. (Built here: the ExamSignStand and
    HallSignStand models lean towards the reader, and the lettering stood inside their boards, 2026-12-25.)"""
    def at(lx, y, lz):
        p = turn(rot, lx, lz)
        return (x + p[0], y, z + p[1])

    s.box("BlackTrim", at(0, 3.75, 0.03), (2.7, 6.5, 0.14), rot, collide=True)
    s.box("CreamTrim", at(0, 3.75, -0.06), (2.4, 6.2, 0.08), rot, skip=("+z",))
    for sx in (-1.05, 1.05):
        s.box("BlackTrim", at(sx, 0.12, 0), (0.18, 0.24, 2.0), rot)
        s.tube("BlackTrim", at(sx, 0.2, 0.9), at(sx, 2.2, 0.1), 0.07, 6)
    if snow:
        s.box("Snow", at(0, 7.07, 0.02), (2.74, 0.16, 0.34), rot, skip=("-y",))
    # (A sign to each character: one tall label shrank them all to a third of this.)
    each = min(1.9, 5.8 / len(text))
    for k, letter in enumerate(text):
        s.sign(at(0, 3.75 + ((len(text) - 1) / 2 - k) * each, -0.13), rot, 1.9, each * 1.12, letter, "GothamBlack",
               (20, 20, 22), None)


def tatekan(s, x, z, cell):
    """A club's painted signboard, leaning back on its frame and facing -z: z is its foot. cell: nightlife.tatekan_cell."""
    from maps import nightlife, shopfronts

    lean = math.tan(math.radians(8))
    w, lo, hi = 2.9, 0.35, 8.75

    def p(u, y, back=0.0):
        return (x + u, y, z + (y - lo) * lean + back)

    u0, v0, u1, v1 = nightlife.tatekan_cell(cell)
    shopfronts.facing_quad(s, "CampusArt", [p(-w, lo), p(w, lo), p(w, hi), p(-w, hi)], (0, 0, -1),
                           [(u1, v0), (u0, v0), (u0, v1), (u1, v1)])
    shopfronts.facing_quad(s, "Wood", [p(-w, lo, 0.12), p(w, lo, 0.12), p(w, hi, 0.12), p(-w, hi, 0.12)], (0, 0, 1))
    for a, b in (((-w, lo), (w, lo)), ((w, lo), (w, hi)), ((w, hi), (-w, hi)), ((-w, hi), (-w, lo))):
        s.tube("BlackTrim", p(*a, 0.05), p(*b, 0.05), 0.12, 6)
    for u in (-w + 0.4, w - 0.4):
        s.tube("Wood", p(u, 0.0, 0.26), p(u, hi, 0.26), 0.14, 6)
        s.tube("Wood", p(u, hi - 0.8, 0.3), (x + u, 0.0, z + 4.0), 0.13, 6)
    s.tube("Wood", p(-w + 0.4, 3.0, 0.3), p(w - 0.4, 3.0, 0.3), 0.11, 6)
    top = p(0, hi + 0.16, 0.05)
    s.box("Snow", top, (2 * w + 0.2, 0.2, 0.45), 0)
    s.collider((x, 4.4, z + 0.8), (2 * w + 0.2, 8.8, 1.6), 0, True, "Wood")


def acoustic(s, x, y, z, rot, cols, rows, size=2.4):
    """Padded squares on a wall face, as a band room has: x, z the middle at the face, y its middle."""
    for i in range(cols):
        for j in range(rows):
            p = turn(rot, (i - (cols - 1) / 2) * (size + 0.12), -0.12)
            s.box("Fabric" if (i + j) % 2 else "WoodPanel",
                  (x + p[0], y + (j - (rows - 1) / 2) * (size + 0.12), z + p[1]), (size, size, 0.24), rot, skip=("+z",))


# Walls -------------------------------------------------------------------------------------------------

GLASS = {
    # kind: (pane material, blinds, a flash passes)
    "clear": ("Glass", False, True),
    "frosted": ("GlassFrosted", False, False),
    "blinds": ("Glass", True, False),
}


# Every inner wall built so far, (a, b, thickness): masonry.shell keeps its windows clear of where they meet
# the outer walls. Emptied for each build (reset).
JOINS = []
# Things built against an outer wall that no window may open behind, as rectangles (x0, z0, x1, z1), with the
# clearance a window keeps from them along the wall as a fifth number when it is not masonry.spaced's own.
BLOCKERS = []
# The same for what stands only as high as the ground floor's windows (a flight of stairs, a blackboard): the
# storeys above keep theirs.
LOW_BLOCKERS = []
# Stairwells rising through the ceiling against an outer wall: no upper storey's window opens on them (its lit
# room behind the glass stood in the well, seen from the stairs below).
WELLS = []


def reset():
    JOINS.clear()
    BLOCKERS.clear()
    LOW_BLOCKERS.clear()
    WELLS.clear()


# The rooms' plaster walls (2026-10-15: they read as flat grey boxes): a warm cream over a dado, dark walnut
# panelling in the old halls (their plaster, PlasterLight), a painted sage band in the 1960s block (PlasterGrey).
# A face asked for in one of these plasters gets the cream and its dado: (dado material, height), its rail.
DADO = {
    "PlasterLight": (("WoodPanel", 3.0, 0.03), "Wood"),
    "PlasterGrey": (("PlasterGreen", 3.0, 0.03), "BlackTrim"),  # (under the ground floor's sills, 3.2 and up)
}
CREAM = "PlasterCream"


def dressed(mat, trims):
    """(the face's material, its mouldings) for a room's wall face asked for in `mat` with `trims` (a kit.trims
    spec, or None)."""
    if mat not in DADO or trims is None:
        return (CREAM if mat in DADO else mat), trims
    wainscot, rail = DADO[mat]
    return CREAM, dict(trims, wainscot=wainscot, rail=rail)


def partition(s, a, b, y0, y1, mat_n="PlasterLight", mat_s="PlasterLight", doors=(), glass=None, spans=None,
              sill=3.2, head=9.4, thick=0.6, trim=True, core=None, door_frame="DarkMetal", wear=False):
    """An inner wall from a to b (x, z) between floor y0 and ceiling y1. doors: [(distance from a
    to the door's middle, width)]. glass: a GLASS kind for windows along the wall above waist
    height, all along it between the doors, or only over spans [(u0, u1)] when given. wear: kicks, the rub round a
    switch and a plate (kit.wear, graphics plan phase 12), drawn from the grime sheet: the campus has no megapixels
    to spare for a sheet of its own."""
    JOINS.append((tuple(a), tuple(b), thick))
    length = math.dist(a, b)
    ops = []
    for at, w in doors:
        ops.append({"at": at, "w": w, "bottom": y0, "top": y0 + DOOR_H, "kind": "door", "frame": door_frame,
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
    trims = {"base": "BlackTrim", "grime": True, "wear": "grime" if wear else False} if trim else None
    side_n, trim_n = dressed(mat_n, trims)
    side_s, trim_s = dressed(mat_s, trims)
    kit.wall(s, a, b, y1, thick=thick, base=y0, core=core or side_n, side_n=side_n, side_s=side_s, openings=ops,
             trim_n=trim_n, trim_s=trim_s)


def notice(s, x, z, out, y, w):
    """A notice on a wall face, made of parts (the campus has no megapixels for a sheet of notices): a white sheet, a dark
    header with a yellow rule under it, a green arrow, and bars of text; read as the fire notice. x, z at the face, out the
    unit vector (x, z) away from it, y its middle, w its width (its height is a sheet of paper's, 1.414 times that)."""
    h = w * 1.414
    right = (out[1], -out[0])
    rot = math.degrees(math.atan2(-right[1], right[0]))

    def at(u, v, depth):
        return (x + right[0] * u + out[0] * depth, y + v, z + right[1] * u + out[1] * depth)

    s.box("WhiteTrim", at(0, 0, 0.05), (w, h, 0.05), rot)
    s.box("BlackTrim", at(0, h * 0.37, 0.085), (w, h * 0.26, 0.02), rot)
    s.box("PaintYellow", at(0, h * 0.235, 0.085), (w, h * 0.025, 0.02), rot)
    for k, width in enumerate((0.72, 0.6, 0.66)):
        s.box("DarkMetal", at(0, h * 0.1 - k * h * 0.075, 0.08), (w * width, h * 0.022, 0.01), rot)
    s.box("PaintTeal", at(-w * 0.1, -h * 0.28, 0.08), (w * 0.46, h * 0.07, 0.01), rot)
    s.box("PaintTeal", at(w * 0.19, -h * 0.28, 0.08), (w * 0.1, h * 0.15, 0.01), rot, skip=())
    for sign in (-1, 1):
        s.box("CreamTrim", at(sign * (w / 2 - 0.12), h / 2 - 0.08, 0.095), (0.22, 0.1, 0.02), rot + sign * 8)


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


def plaque(s, x, y, z, rot, w, h, text, fg=(236, 232, 220), bg=(24, 24, 28), glow=None, font="GothamBold"):
    """A sign board on a wall face (room names, directions)."""
    p = turn(rot, 0, -0.06)
    s.box("BlackTrim", (x + p[0], y, z + p[1]), (w + 0.2, h + 0.2, 0.08), rot)
    q = turn(rot, 0, -0.12)
    s.sign((x + q[0], y, z + q[1]), rot, w, h, text, font, fg, bg, glow=glow)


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


# Lights -------------------------------------------------------------------------------------------------

# After hours, but readable: the fittings left on light a little further and brighter than their
# nominal values (the game scales every lamp again by the map's preset).
ROOM_BRIGHTNESS = 1.35
# A brass pendant that lights an old room on its own (the library's circulation desk and rare books room, Law &
# Letters' hall, the clock tower's foot): lightbook's level for such rooms on every map.
PENDANT_ROOM = lightbook.PENDANT_ROOM
ROOM_RANGE = 1.25


def room_tube(s, x, ceiling, z, length=6.0, rot=0.0, range_=16, brightness=0.6, on=True, shadows=False):
    """kit.tube_light with the rooms' scaling (ROOM_RANGE, ROOM_BRIGHTNESS), like every other ceiling fitting
    here: the stacks and the lockers hung theirs straight from the kit and stayed a step darker than the rest."""
    kit.tube_light(s, x, ceiling, z, length=length, rot=rot, range_=range_ * ROOM_RANGE,
                   brightness=brightness * ROOM_BRIGHTNESS, on=on, shadows=shadows)


def room_pendant(s, x, ceiling, z, drop=3.5, shade="BlackMetal", color=WARM, range_=18, brightness=0.9, wide=1.0,
                 scaled=True):
    """kit.pendant for a small room lit by it alone: a round lamp in the shade, scaled like the other fittings
    (scaled=False: a room its pendant already lit well enough, only the round lamp)."""
    k_range, k_bright = (ROOM_RANGE, ROOM_BRIGHTNESS) if scaled else (1.0, 1.0)
    kit.pendant(s, x, ceiling, z, drop=drop, shade=shade, color=color, range_=range_ * k_range,
                brightness=brightness * k_bright, wide=wide, point=True)


def panel(s, x, z, ceiling, w=4.0, d=1.2, color=WARM, range_=18, brightness=0.9, rot=0.0, on=True, shadows=False):
    """A frosted ceiling panel; off after hours unless on (the fitting is there either way). shadows: its lamp may be
    given shadows (lightbook.pool: one to a room, over what the room is for)."""
    s.box("DarkMetal", (x, ceiling - 0.08, z), (w + 0.3, 0.16, d + 0.3), rot, skip=("+y",))
    if on:
        glow = "PanelWarm" if color[0] > color[2] else "PanelCool"
        s.box(glow, (x, ceiling - 0.17, z), (w, 0.04, d), rot, skip=("+y",))
        lightbook.ceiling(s, (x, ceiling - lightbook.CEILING_DROP, z), color, range_ * ROOM_RANGE,
                          brightness * ROOM_BRIGHTNESS, shadows)
    else:
        s.box("DiffuserOff", (x, ceiling - 0.17, z), (w, 0.04, d), rot, skip=("+y",))


def downlight(s, x, z, ceiling, color=WARM, range_=16, brightness=0.8, angle=90):
    """A small round downlight in the ceiling, lighting straight down."""
    s.cylinder("DarkMetal", (x, ceiling - 0.12, z), 0.55, 0.12, 12)
    s.cylinder("NeonWarm" if color[0] > color[2] else "NeonCool", (x, ceiling - 0.16, z), 0.4, 0.04, 12)
    s.light("spot", (x, ceiling - 0.4, z), color, range_ * ROOM_RANGE, brightness * ROOM_BRIGHTNESS, False, "Bottom",
            angle)


def wall_lamp(s, x, y, z, rot, color=WARM, range_=16, brightness=0.8, inside=False):
    """A caged bulkhead lamp on a wall face: over a door outside (shining out over the ground, not into the
    building), or inside (a round light, washing its wall too)."""
    p = turn(rot, 0, -0.2)
    s.box("BlackMetal", (x + p[0], y, z + p[1]), (1.4, 0.8, 0.4), rot)
    q = turn(rot, 0, -0.42)
    s.box("NeonCool" if color[2] >= color[0] else "NeonWarm", (x + q[0], y, z + q[1]), (1.1, 0.5, 0.04), rot)
    r = turn(rot, 0, -lightbook.WALL_OUT)
    lamp = lightbook.wall if inside else lightbook.facade
    lamp(s, (x + r[0], y, z + r[1]), rot, color, range_, brightness)


def exit_sign(s, x, y, z, rot):
    kit.exit_sign(s, x, y, z, rot)
    p = turn(rot, 0, -0.3)
    # (range 8 and 0.4 until 2026-11-26: the sign tints the wall round it, but the corridor picture has it colour the whole
    # end of the hall, the ceiling and the floor near it, so 13 and 0.8, graphics plan phase 11 step 3)
    lightbook.wall(s, (x + p[0], y, z + p[1]), rot, lightbook.EXIT, 13, 0.8)


# Stairs and rails ----------------------------------------------------------------------------------------


def stairs(s, g, a, b, y0, y1, width, mat="Stone", side_mat="Stone", step=0.7, rails=(True, True),
           rail_mat="BlackMetal", glass=None):
    """A straight flight from a (at y0) to b (at y1), solid under its steps (nobody walks into
    its side or under it) with rails on the sides asked for and an invisible guard over them."""
    city.stairs(s, g, a, b, y0, y1, width, mat, side_mat, step=step)
    run = math.dist(a, b)
    d = ((b[0] - a[0]) / run, (b[1] - a[1]) / run)
    n = g2.normal_left(d)
    # (No ground-floor window behind a flight against an outer wall: its steps cut across the glass.)
    corners = [(p[0] + n[0] * k * width / 2, p[1] + n[1] * k * width / 2) for p in (a, b) for k in (1, -1)]
    LOW_BLOCKERS.append((min(c[0] for c in corners), min(c[1] for c in corners), max(c[0] for c in corners),
                         max(c[1] for c in corners), 0.6))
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


def balcony(s, points, y, glass="Glass", mat="BlackMetal", h=3.6, guard=True, rails="Wood"):
    """A balustrade along a floor's edge (glass panes in a timber and iron frame) with the
    invisible guard over it (a flash seen through it passes: its collider lets sight lines
    through)."""
    for i in range(len(points) - 1):
        a, b = points[i], points[i + 1]
        length = math.dist(a, b)
        if length < 0.1:
            continue
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        rot = g2.rot_of(((b[0] - a[0]) / length, (b[1] - a[1]) / length))
        s.box(glass, (mid[0], y + h / 2, mid[1]), (length, h - 0.4, 0.06), rot)
        s.box(rails, (mid[0], y + h, mid[1]), (length + 0.1, 0.2, 0.3), rot)
        s.box(mat, (mid[0], y + 0.15, mid[1]), (length, 0.3, 0.24), rot)
        count = max(1, round(length / 4.0))
        for k in range(count + 1):
            px = a[0] + (b[0] - a[0]) * k / count
            pz = a[1] + (b[1] - a[1]) * k / count
            s.box(mat, (px, y + h / 2, pz), (0.16, h, 0.16), rot)
        s.collider((mid[0], y + h / 2, mid[1]), (length, h, 0.4), rot, False, None)
        if guard:
            s.collider((mid[0], y + h + GUARD / 2, mid[1]), (length, GUARD, 0.4), rot, False, None)


def railing(s, points, y, h=3.4, mat="BlackMetal", guard=GUARD):
    """An iron rail (a slope's or a bridge's edge), solid for movement, with its guard."""
    for i in range(len(points) - 1):
        a, b = points[i], points[i + 1]
        kit.railing(s, [a, b], h=h, mat=mat, base=y, collide=False)
        length = math.dist(a, b)
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        rot = g2.rot_of(((b[0] - a[0]) / length, (b[1] - a[1]) / length))
        s.collider((mid[0], y + h / 2, mid[1]), (length, h, 0.4), rot, False, None)
        if guard:
            s.collider((mid[0], y + h + guard / 2, mid[1]), (length, guard, 0.4), rot, False, None)


def roped_off(s, a, b, y=0.0, text="関係者以外立入禁止  STAFF ONLY"):
    """A stair foot (or any opening) closed with a rope between two brass posts and a small sign
    on a stand; an invisible wall across it."""
    length = math.dist(a, b)
    d = ((b[0] - a[0]) / length, (b[1] - a[1]) / length)
    rot = g2.rot_of(d)
    for p in (a, b):
        s.cylinder("Brass", (p[0], y, p[1]), 0.35, 0.1, 10)
        s.cylinder("Brass", (p[0], y + 0.1, p[1]), 0.08, 2.8, 8)
        s.lathe("Brass", (p[0], y + 2.9, p[1]), [(0.0, 0.0), (0.16, 0.05), (0.14, 0.25), (0.0, 0.3)], 8)
    sag = [(a[0] + (b[0] - a[0]) * t, y + 2.7 - 0.6 * math.sin(math.pi * t), a[1] + (b[1] - a[1]) * t)
           for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
    for p, q in zip(sag, sag[1:]):
        s.tube("FabricRed", p, q, 0.08, 6)
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    n = g2.normal_left(d)
    sign_at = (mid[0] - n[0] * 0.6, mid[1] - n[1] * 0.6)
    face = g2.rot_of(d)
    s.box("BlackMetal", (sign_at[0], y + 0.8, sign_at[1]), (0.1, 1.6, 0.1), face)
    s.box("CreamTrim", (sign_at[0], y + 2.0, sign_at[1]), (2.6, 0.9, 0.06), face)
    back = (sign_at[0] - n[0] * 0.05, sign_at[1] - n[1] * 0.05)
    s.sign((back[0], y + 2.0, back[1]), facing(-n[0], -n[1]), 2.4, 0.7, text, "GothamBold", (40, 30, 26), None)
    s.collider((mid[0], y + 6.0, mid[1]), (length, 12.0, 0.6), rot, False, None)


def floor_faces(s, poly, y, mat, holes=()):
    """The visible floor of a room (convex pieces, minus holes) at y."""
    pieces = g2.subtract_all([g2.ccw(p) for p in g2.convex_pieces(poly)], [g2.ccw(h) for h in holes])
    for piece in pieces:
        if abs(g2.area(piece)) > 0.05:
            city.up_face(s, mat, piece, y)


def _runs(lo, hi, cuts):
    """The parts of lo..hi outside the spans `cuts` [(c0, c1)]."""
    out = [(lo, hi)]
    for c0, c1 in cuts:
        nxt = []
        for a, b in out:
            if c1 <= a or c0 >= b:
                nxt.append((a, b))
                continue
            if c0 > a:
                nxt.append((a, c0))
            if c1 < b:
                nxt.append((c1, b))
        out = nxt
    return [(a, b) for a, b in out if b - a > 0.3]


def coffers(s, x0, z0, x1, z1, y, spacing=8.0, mat="CreamTrim", depth=0.7, w=0.6, wall=0.0, holes=()):
    """Plaster beams under a ceiling at y in both directions, every `spacing` studs: the coffered
    ceiling of the old halls (look-only). wall: how far the walls' faces stand in from the rectangle's
    edges (half their thickness when the rectangle runs along their middles), so the cornice round the
    edge sits against them instead of inside them. holes: openings in the ceiling (x0, z0, x1, z1) the
    beams stop at."""
    nx = max(1, round((x1 - x0) / spacing))
    nz = max(1, round((z1 - z0) / spacing))
    for i in range(1, nx):
        x = x0 + (x1 - x0) * i / nx
        cuts = [(h[1], h[3]) for h in holes if h[0] - w / 2 < x < h[2] + w / 2]
        for a, b in _runs(z0, z1, cuts):
            s.box(mat, (x, y - depth / 2, (a + b) / 2), (w, depth, b - a), skip=("+y",))
    for j in range(1, nz):
        z = z0 + (z1 - z0) * j / nz
        cuts = [(h[0], h[2]) for h in holes if h[1] - w / 2 < z < h[3] + w / 2]
        for a, b in _runs(x0, x1, cuts):
            s.box(mat, ((a + b) / 2, y - depth / 2 - 0.01, z), (b - a, depth, w), skip=("+y",))
    # A moulding round the edge, where the ceiling meets the walls.
    inset = wall - 0.03 + w / 2 if wall else 0.0  # (0.03 into the wall: no seam, no shared plane)
    for (a, b), (ix, iz) in zip((((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))),
                                ((0, 1), (-1, 0), (0, -1), (1, 0))):
        cx, cz = (a[0] + b[0]) / 2 + ix * inset, (a[1] + b[1]) / 2 + iz * inset
        horizontal = abs(a[1] - b[1]) < 1e-6
        size = (abs(b[0] - a[0]), depth * 0.6, w) if horizontal else (w, depth * 0.6, abs(b[1] - a[1]))
        s.box(mat, (cx, y - depth * 0.3, cz), size, skip=("+y",))


def ceiling_faces(s, poly, y, mat, holes=()):
    pieces = g2.subtract_all([g2.ccw(p) for p in g2.convex_pieces(poly)], [g2.ccw(h) for h in holes])
    for piece in pieces:
        if abs(g2.area(piece)) > 0.05:
            city.down_face(s, mat, piece, y)


# The build check: every station's worker side stays clear -------------------------------------------------

CLEAR = 5.0  # studs round the worker spot, on the station's working side
WORKER = 2.6  # the worker spot, in front of the station's middle (check_v2)


def clear_of_stations(s):
    """Fails the build when a collidable prop or a piece of furniture (a collider low enough to
    be furniture, not a wall or a floor) stands within CLEAR studs of a station's worker spot, on
    the side the station faces. Walls count only when they stand in front of the worker."""
    cat = catalog.load()
    stations = s.layout["stations"] + s.spare["stations"]
    problems = []
    obstacles = []
    for key, x, y, z, rot, sc, *_ in s.props:
        info = cat.get(key)
        if not info or not info["collide"] or key.startswith("Station"):
            continue
        sx, sy, sz = (v * sc for v in info["size"])
        obstacles.append((key, g2.rect(x, z, sx, sz, rot), y, y + sy, False))
    for c in s.colliders:
        x, y, z, sx, sy, sz, rot, query, look = c
        if not query or sy < 0.6:
            continue
        wall = max(sx, sz) > 12.0 or sy > 9.0 or min(sx, sz) <= 1.0  # walls, and the sills under glass
        obstacles.append((look or "a blocker", g2.rect(x, z, sx, sz, rot), y - sy / 2, y + sy / 2, wall))
    for st in stations:
        fx, fz = turn(st["rot"], 0, -1)
        wx, wz = st["x"] + fx * WORKER, st["z"] + fz * WORKER
        desk_poly = g2.rect(st["x"], st["z"], 5.2, 3.2, st["rot"])
        points = []
        steps = int(CLEAR / 0.5)
        for i in range(-steps, steps + 1):
            for j in range(-steps, steps + 1):
                px, pz = wx + i * 0.5, wz + j * 0.5
                if math.hypot(px - wx, pz - wz) > CLEAR:
                    continue
                ahead = (px - st["x"]) * fx + (pz - st["z"]) * fz
                if ahead < 1.6:  # behind the station's front: its own desk and the wall it backs on
                    continue
                points.append((px, pz, (px - wx) * fx + (pz - wz) * fz))
        for name, poly, y0, y1, wall in obstacles:
            if y1 < st["y"] + 0.5 or y0 > st["y"] + 5.0:
                continue
            if g2.intersect(g2.ccw(poly), g2.ccw(desk_poly)):
                continue  # the station's own collider, or what it stands on
            box = g2.bbox(poly)
            for px, pz, forward in points:
                if wall and forward < 0.5:
                    continue
                if box[0] <= px <= box[2] and box[1] <= pz <= box[3] and g2.contains(poly, (px, pz)):
                    problems.append(f"{st['name']}: {name} within {CLEAR:.0f} studs of its worker spot "
                                    f"(near {px:.1f}, {pz:.1f})")
                    break
    if problems:
        raise ValueError("stations not clear:\n  " + "\n  ".join(sorted(set(problems))))
