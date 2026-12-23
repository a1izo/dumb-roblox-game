"""The Bureau's office of its Sealed win cutscene (src/shared/Cinema/WinCuts.luau caseClosed; the owner, 2026-10-26:
"build extremely high quality and rendered scenes in which every cutscene sits"): a detective's office at night. The
star crouches on the chair at its middle, the desk before them and the evidence board on the north wall beyond it.
Grey plaster over a walnut dado, a grey carpet; in the west wall a window of venetian blinds, the city's cold light
coming through them in stripes across the room; filing cabinets either side of the board, a banker's lamp left on
on one, a bookshelf, a coat stand and a water cooler by the door, a ceiling fan stopped over the desk. The star's
mark is the room's origin (plan.OFFICE)."""

from maps import kit
from maps.venues.sets import plan as P

OX, OZ = P.OFFICE
X0, X1, Z0, Z1, H = -8.5, 8.5, -8.4, 8.0, 12.0
TRIM = {"base": "BlackTrim", "wainscot": ("WoodPanel", 3.4), "rail": "Wood", "crown": "WhiteTrim"}
NIGHT = (150, 175, 230)
LAMP = (255, 214, 150)
DOOR = 5.3  # the middle of the double door in the south wall
CABINET = 5.0  # a filing cabinet's height


def build(s):
    x0, z0, x1, z1 = OX + X0, OZ + Z0, OX + X1, OZ + Z1
    kit.floor(s, x0, z0, x1, z1, "CarpetGrey")
    kit.ceiling(s, x0, z0, x1, z1, H, "CeilingPlasterDark", beams=4.25, beam_mat="Wood")
    # The window in the west wall, left of the star (z -3.5..1.5), and the door in the south wall behind them.
    window = {"at": Z1 + 1.0, "w": 5.0, "bottom": 3.6, "top": 9.6, "kind": "window", "frame": "WhiteTrim",
              "mullions": "WhiteTrim", "cols": 1, "rows": 1, "sill": "WhiteTrim", "glass": "Glass"}
    door = {"at": X1 - DOOR, "w": 5.4, "bottom": 0.0, "top": 7.55, "kind": "gap"}
    runs = [((x0, z0), (x1, z0), []), ((x1, z0), (x1, z1), []), ((x1, z1), (x0, z1), [door]),
            ((x0, z1), (x0, z0), [window])]
    for a, b, ops in runs:
        kit.wall(s, a, b, H, core="ConcreteDark", side_s="PlasterGrey", openings=ops, trim_s=TRIM)
    # The double door, shut (a scene that opens it hides these two and brings its own: WinCaseClosedCoven), its frame, and
    # the corridor beyond it.
    for side in (-1, 1):
        s.prop("OfficeDoor", OX + DOOR + side * 1.35, z1, 180 if side < 0 else 0)
        s.box("Wood", (OX + DOOR + side * 2.78, 3.85, z1), (0.2, 7.7, 0.7))
    s.box("Wood", (OX + DOOR, 7.65, z1), (5.76, 0.22, 0.7))
    s.box("WhiteTrim", (OX + 1.9, 4.4, z1 - 0.32), (0.34, 0.5, 0.06))  # the light switch
    s.box("Brass", (OX + 1.9, 4.42, z1 - 0.37), (0.08, 0.16, 0.08))
    hx0, hx1, hz0, hz1 = OX - 7.0, OX + 17.0, z1 + 0.3, z1 + 6.0
    kit.floor(s, hx0, hz0, hx1, hz1, "CarpetGrey")
    kit.ceiling(s, hx0, hz0, hx1, hz1, 9.0, "CeilingPlasterDark")
    for a, b in (((hx1, hz0), (hx1, hz1)), ((hx1, hz1), (hx0, hz1)), ((hx0, hz1), (hx0, hz0))):
        kit.wall(s, a, b, 9.0, core="ConcreteDark", side_s="PlasterGrey", openings=[], trim_s=TRIM)
    kit.wall(s, (hx1, hz0), (x1, hz0), 9.0, core="ConcreteDark", side_s="PlasterGrey", openings=[], trim_s=TRIM)
    kit.wall(s, (x1, hz0), (OX + DOOR + 2.9, hz0), 9.0, core="ConcreteDark", side_s="PlasterGrey", openings=[], trim_s=TRIM)
    kit.wall(s, (OX + DOOR - 2.9, hz0), (hx0, hz0), 9.0, core="ConcreteDark", side_s="PlasterGrey", openings=[], trim_s=TRIM)
    kit.picture(s, OX + 4.0, 5.4, hz1 - 0.35, 0, w=2.4, h=1.8, frame="Wood", inner="Paper")
    # The blinds: slats across the window inside it, a little apart, their cord and rail; the city's light through
    # them throws stripes on the east wall and the floor.
    for k in range(20):
        s.box("BlindSlat", (x0 + 0.7, 3.75 + k * 0.29, OZ - 1.0), (0.3, 0.05, 4.9))
    s.box("WhiteTrim", (x0 + 0.7, 9.55, OZ - 1.0), (0.4, 0.2, 5.0))
    s.tube("WhiteTrim", (x0 + 0.86, 9.5, OZ + 1.2), (x0 + 0.86, 5.2, OZ + 1.2), 0.025, 4)
    for dx, dz, w, h in ((-16.0, -6.0, 1.0, 34.0), (-22.0, 6.0, 1.0, 40.0)):
        s.box("CityFacade", (x0 + dx, h / 2 - 10.0, OZ + dz), (w, h, 14.0))
    s.light("spot", (x0 - 7.0, 7.4, OZ - 1.0), NIGHT, 30, 1.6, shadows=True, face="Right", angle=34)
    # Filing cabinets either side of the evidence board (the cutscene brings the board and the one on the west), the
    # banker's lamp on the east one, lit; the bookshelf on the east wall, the radiator under the window.
    s.prop("FilingCabinet", OX + 6.6, OZ - 6.8, 180)  # (its drawers to the room)
    s.prop("BankerLamp", OX + 6.6, OZ - 6.8, 180, 1.0, CABINET)
    s.light("point", (OX + 6.6, CABINET + 1.0, OZ - 6.9), LAMP, 10, 0.9, shadows=True)
    s.prop("BookcaseTall", OX + X1 - 1.1, OZ + 1.8, 90)
    s.prop("Radiator", OX + X0 + 0.9, OZ - 1.0, -90, 0.8)
    s.prop("HallCoatStand", OX - 0.4, OZ + 7.0, 0)
    s.prop("WaterCooler", OX - 6.9, OZ + 6.5, 0)
    s.prop("Plant", OX - 6.4, OZ - 5.2, 0, 0.8)
    # The ceiling fan, stopped: its hub on a rod from the ceiling, four blades.
    fx, fz, fy = OX - 0.2, OZ + 2.6, H - 1.6
    s.tube("BlackMetal", (fx, H, fz), (fx, fy, fz), 0.06, 6)
    s.cylinder("BlackMetal", (fx, fy - 0.3, fz), 0.32, 0.4, 14)
    for rot in (20, 110):
        s.box("Wood", (fx, fy - 0.12, fz), (5.2, 0.05, 0.6), rot)
    # The clock over the door, a framed citation and a map on the east wall.
    kit.wall_clock(s, OX - 3.5, 9.6, OZ + Z1 - 0.3, 0, 0.75)
    kit.picture(s, OX + X1 - 0.55, 7.2, OZ - 3.2, 90, w=2.0, h=1.6, frame="Wood", inner="Paper")
    kit.picture(s, OX + X1 - 0.55, 7.0, OZ + 5.4, 90, w=3.2, h=2.4, frame="BlackTrim", inner="Paper")
