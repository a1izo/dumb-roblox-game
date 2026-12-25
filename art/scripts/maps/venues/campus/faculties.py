"""The two faculties.

Law & Letters (法文館), dark brick with pointed windows and a hipped roof:
- The arcade along its east face leads into its long entrance hall. The stair up is roped off.
- Student affairs lies behind service windows. Tomorrow's sealed exam papers wait there in the
  Exam Paper Vault.
- The seminar room has its chalkboard; the professor's office is lined with books.

The Faculty of Science (理学部), red brick with round-arched windows:
- Its hall runs north to south. Its stair is roped off.
- The forensic medicine lab (the Forensic Medicine Lab's autopsy table) has glass onto the hall.
- The chemistry lab lies beyond it, with the spare Chemistry Lab Bench, fume hoods and benches
  (a sheet on one).
- The specimen room is lined with jars; the lecture room is shut."""

from maps import city, kit
from maps.venues.campus import fit, masonry
from maps.venues.campus import plan as P

C = P.CEIL


def ceiling(s, r, mat="Ceiling", holes=()):
    x0, z0, x1, z1 = r
    fit.ceiling_faces(s, P.box(x0, z0, x1, z1), C, mat, holes=[P.box(*h) for h in holes])
    s.collider(((x0 + x1) / 2, C + 0.5, (z0 + z1) / 2), (x1 - x0, 1.0, z1 - z0), 0, True, None)


HALF = P.GF / 2  # a closed stair's half landing
SHAFT = 9.0  # how high the dark stairwell rises over the ceiling's opening


def stair_well(x, z_foot, z_top, width=5.0):
    """The opening in the ceiling over a closed stair's upper flight (x0, z0, x1, z1): the one against the
    wall, at x."""
    return (x - width / 2, min(z_foot, z_top), x + width / 2, max(z_foot, z_top))


def closed_stair(s, g, x, z_foot, z_top, width=5.0, landing_z=None, mat="Stone", side="WoodPanel", turn=-1,
                 face="PlasterCream"):
    """A stair up to the storeys nobody visits, its foot roped off: a flight on the hall's side (`turn`: -1
    west of x, 1 east) from z_foot to a half landing at z_top (against the wall at landing_z), and the upper
    flight turning back against the wall (at x) over a solid base, climbing on up through an opening in the
    ceiling (stair_well) into a dark stairwell; a locked steel gate across the landing at the upper flight's
    foot. The upper flight's end towards the hall is finished like a wall (`face`, a wood dado), with a
    cupboard door under the stairs."""
    x1 = x + turn * width
    fit.stairs(s, g, (x1, z_foot), (x1, z_top), 0.0, HALF, width, mat, side, step=0.7)
    lx0, lx1 = min(x, x1) - width / 2, max(x, x1) + width / 2
    z0, z1 = sorted((z_top, landing_z))
    fit.BLOCKERS.append((lx0, z0, lx1, z1))  # (no window behind the landing)
    s.box(mat, ((lx0 + lx1) / 2, HALF / 2, (z0 + z1) / 2), (lx1 - lx0, HALF, z1 - z0), collide=True,
          mats={"+x": side, "-x": side, "+z": side, "-z": side})
    # The upper flight's solid base, then the flight.
    f0, f1 = sorted((z_foot, z_top))
    s.box(side, (x, HALF / 2, (f0 + f1) / 2), (width, HALF, f1 - f0), collide=True, skip=("+y",))
    fit.stairs(s, g, (x, z_top), (x, z_foot), HALF, P.GF, width, mat, side, step=0.7, rails=(False, False))
    s.ramps[-1]["closed"] = True  # (it climbs on into the dark: check_v2 looks for no floor at its head)
    # Its end towards the hall: a wall face up to the ceiling, a dado, the cupboard door under the stairs.
    out = 1 if z_foot > z_top else -1
    ez = z_foot + out * 0.08
    s.box(face, (x, C / 2, ez), (width, C, 0.16), skip=("-y", "+y"))
    s.box("WoodPanel", (x, 2.0, ez + out * 0.04), (width, 4.0, 0.12), skip=("-y",))
    s.box("BlackTrim", (x, 4.05, ez + out * 0.06), (width, 0.12, 0.16))
    fit.closed_door(s, x, ez + out * 0.1, 180 if out > 0 else 0, 0.0, 3.2, "WoodPanel")
    wx0, wz0, wx1, wz1 = stair_well(x, z_foot, z_top, width)
    fit.WELLS.append((wx0, wz0, wx1, wz1))
    top = C + SHAFT
    for p, q, out in (((wx0, wz0), (wx1, wz0), (0, 1)), ((wx1, wz0), (wx1, wz1), (-1, 0)),
                      ((wx1, wz1), (wx0, wz1), (0, -1)), ((wx0, wz1), (wx0, wz0), (1, 0))):
        # (a hair into the shaft: where a wall of the building runs along the well, the two shared a plane)
        p, q = (p[0] + out[0] * 0.02, p[1] + out[1] * 0.02), (q[0] + out[0] * 0.02, q[1] + out[1] * 0.02)
        city.vquad(s, "CoreDark", p, q, C, top, out)
    city.down_face(s, "CoreDark", P.box(wx0, wz0, wx1, wz1), top)
    # The gate across the landing, at the second flight's foot: bars, rails, a chain and its padlock.
    gz = z_top + (0.3 if z_landing_side(z_top, landing_z) > 0 else -0.3)
    gx0, gx1 = x - width / 2 + 0.15, x + width / 2 - 0.15
    bars = int((gx1 - gx0) / 0.45)
    for k in range(bars + 1):
        bx = gx0 + (gx1 - gx0) * k / bars
        s.box("DarkMetal", (bx, HALF + 3.1, gz), (0.12, 6.2, 0.12))
    for y in (HALF + 0.3, HALF + 5.9):
        s.box("DarkMetal", ((gx0 + gx1) / 2, y, gz), (gx1 - gx0 + 0.2, 0.22, 0.2))
    s.box("Steel", (x + 0.6, HALF + 3.0, gz), (1.6, 0.18, 0.3), 25.0)
    s.box("Brass", (x + 0.6, HALF + 2.6, gz), (0.45, 0.55, 0.25))
    s.collider((x, HALF + 3.1, gz), (gx1 - gx0, 6.2, 0.4), 0.0, False, None)
    dz = 0.4 if z_top < z_foot else -0.4
    fit.roped_off(s, (x1 - width / 2, z_foot + dz), (x1 + width / 2, z_foot + dz))


def z_landing_side(z_top, landing_z):
    """Which way from the flight's top the landing lies (+1 or -1 along z)."""
    return 1 if landing_z > z_top else -1


# Law & Letters ------------------------------------------------------------------------------------------

LAW = P.LAW
LX0, LZ0, LX1, LZ1 = P.inner(LAW)  # -148.6, -108.6, -83.4, -51.4


def law_exterior(s):
    masonry.shell(s, LAW, P.EAVES["law"], P.DOORS["law"], brick="BrickDark", storeys=[0.0, P.GF, P.GF + P.UP],
                  seed=6)
    masonry.hip_roof(s, LAW, P.EAVES["law"], 10.0)
    masonry.arcade(s, P.ARCADE, h=12.0, brick="BrickDark")
    # On the covered walk's open face over its arches, where the forecourt sees it. (It hung on the building's
    # own wall inside the walk, behind the brick over the arches: from outside nobody saw it.)
    fit.plaque(s, P.ARCADE[2] + 0.05, 11.15, -80.0, -90, 7.0, 1.0, "法文館  LAW & LETTERS", (236, 214, 150),
               (26, 20, 18), font="Garamond")
    fit.wall_lamp(s, -95.0, 9.8, LAW[3] + 0.3, 180, color=fit.WARM, range_=20, brightness=1.0)


def law_rooms(s, g):
    for r, mat in ((P.LAW_HALL, "Stone"), (P.AFFAIRS, "CarpetTile"), (P.SEMINAR, "Linoleum"),
                   (P.PROFESSOR, "WoodFloorDark")):
        fit.floor_faces(s, P.rect_of(r), 0.0, mat)
    # Plaster over the hall, the seminar room and the professor's office; office tiles over student affairs.
    well = stair_well(-85.9, -85.6, -100.0)
    ceiling(s, (LX0, LZ0, LX1, LZ1), "CeilingPlaster", holes=[well])
    fit.ceiling_faces(s, P.rect_of(P.AFFAIRS), C - 0.06, "Ceiling")
    fit.coffers(s, *P.LAW_HALL, C, spacing=8.0, wall=0.3, holes=[well])
    fit.partition(s, (-98.0, LZ0), (-98.0, LZ1), 0.0, C, "PlasterLight", "PlasterLight",
                  doors=[(-90.0 - LZ0, 4.4), (-66.0 - LZ0, 5.0)], glass="clear", spans=[(30.0, 39.3), (45.9, 56.4)])
    fit.partition(s, (LX0, -80.0), (-98.0, -80.0), 0.0, C, "PlasterLight", "PlasterLight", doors=[(-126.0 - LX0, 4.4)])
    fit.partition(s, (-122.0, LZ0), (-122.0, -80.3), 0.0, C, "WoodPanel", "PlasterLight")
    for r, name in ((P.LAW_HALL, "Law & Letters"), (P.AFFAIRS, "student affairs"), (P.SEMINAR, "the seminar room"),
                    (P.PROFESSOR, "the professor's office")):
        s.zone("interior", P.rect_of(r), 0.0, name=name)
    s.look_zone("UniversityCampus_Inside", (LX0, 0.0, LZ0), (LX1, C, LZ1))
    # The hall: the roped-off stair along its outer wall, benches, the faculty's notices.
    closed_stair(s, g, -85.9, -85.6, -100.0, landing_z=LZ0, turn=-1)
    s.prop("Bench", -97.0 + 1.0, -58.0, -90)
    s.prop("DisplayCase", -97.0 + 1.3, -73.0, -90)
    s.prop("UmbrellaStand", -85.0, -53.0, 0)
    s.prop("Plant", -85.2, -74.2, 0)
    for z in (-60.0, -76.0, -92.0):
        kit.pendant(s, -91.0, C, z, drop=3.0, shade="Brass", color=fit.WARM, range_=20, brightness=fit.PENDANT_ROOM,
                    wide=1.1)
    fit.plaque(s, -97.7, 10.2, -60.0, -90, 5.4, 0.9, "学務課  STUDENT AFFAIRS")


def affairs(s):
    s.station("Fingerprint", "Exam Paper Vault", -140.0, -77.2, 180, prop="StationVault")
    for x, z in ((-126.0, -70.0), (-114.0, -70.0), (-126.0, -59.5), (-114.0, -59.5)):
        fit.desk(s, x, z, 0, lamp=x == -126.0)
    for x in (-146.2, -143.7):
        s.prop("FilingCabinet", x, -52.6, 0)
    s.prop("Photocopier", -104.0, -53.0, 0)
    s.prop("Whiteboard", -147.5, -62.0, -90)
    s.prop("KeroseneHeater", -106.0, -76.0, 0)
    s.prop("CoatStand", -101.0, -78.0, 0)
    for z in (-73.5, -71.0):
        s.prop("Crate", -146.6, z, 12 * (z > -72), 0.6)
    for x, z in ((-120.0, -66.0), (-130.0, -55.0)):
        fit.panel(s, x, z, C, brightness=0.85, range_=20, shadows=(x, z) == (-120.0, -66.0))
    fit.panel(s, -106.0, -60.0, C, on=False)
    s.sound("mapHeaterHum", (-106.0, 2.0, -76.0), 14.0, 0.2)


def seminar(s):
    top = fit.table(s, -135.0, -94.0, 14.0, 4.0, 0, 0.0)
    fit.chairs_round(s, -135.0, -94.0, 14.0, 4.0, 0)
    s.sheet(-136.0, top, -94.0, spare=True)
    # The chalkboard on the west wall, today's lecture still on it.
    s.box("WoodPanel", (LX0 + 0.3, 7.0, -94.0), (0.4, 6.0, 16.0), collide=True, query=False)
    fit.LOW_BLOCKERS.append((LX0, -102.0, LX0 + 0.5, -86.0, 0.6))  # (no window behind the board)
    s.box("BlackTrim", (LX0 + 0.52, 7.0, -94.0), (0.06, 5.2, 15.0))
    s.sign((LX0 + 0.6, 8.2, -94.0), -90, 13.0, 1.6, "刑法 第三十八条  罪を犯す意思", "GothamBold", (224, 224, 214), None)
    s.sign((LX0 + 0.6, 6.2, -94.0), -90, 13.0, 1.2, "INTENT  →  MOTIVE  →  OPPORTUNITY", "GothamBold", (200, 200, 190),
           None)
    for z in (-104.0, -100.6):
        s.prop("Bookshelf", -123.2, z, 90)
    for x in (-132.0, -138.0):
        fit.room_pendant(s, x, C, -94.0, drop=3.5, shade="BlackMetal", range_=18, brightness=0.9, wide=1.0)


def professor(s):
    s.prop("ExecutiveDesk", -110.0, -101.0, 180)
    s.prop("OfficeChair", -110.0, -104.2, 180)
    s.light("point", (-107.8, 4.2, -101.2), fit.LAMP, 14, 0.9)
    for x in (-119.4, -116.0, -104.0, -100.6):
        s.prop("Bookshelf", x, -107.6, 180)
    s.prop("Sofa", -110.0, -83.0, 0)
    s.prop("CoatStand", -100.0, -83.0, 0)
    s.prop("KeroseneHeater", -119.8, -86.0, 0)
    fit.room_pendant(s, -110.0, C, -94.0, drop=3.5, shade="Brass", range_=18, brightness=0.8, wide=1.0)


# The Faculty of Science --------------------------------------------------------------------------------

SCI = P.SCIENCE
SX0, SZ0, SX1, SZ1 = P.inner(SCI)  # 49.4, 37.4, 148.6, 108.6


def science_exterior(s):
    masonry.shell(s, SCI, P.EAVES["science"], P.DOORS["science"], brick="BrickRed", storeys=[0.0, P.GF, P.GF + P.UP],
                  arch="round", seed=7)
    masonry.hip_roof(s, SCI, P.EAVES["science"], 10.0)
    fit.plaque(s, 58.0, 13.0, SCI[1] - 0.05, 0, 8.0, 1.2, "理学部  FACULTY OF SCIENCE", (236, 214, 150), (26, 20, 18),
               font="Garamond")
    fit.wall_lamp(s, 63.0, 9.8, SCI[1] - 0.3, 0, color=fit.WARM, range_=20, brightness=1.0)
    fit.wall_lamp(s, SCI[0] - 0.3, 9.8, 78.0, 90, color=fit.WARM, range_=20, brightness=1.0)


def science_rooms(s, g):
    for r, mat in ((P.SCI_HALL, "TerrazzoPolished"), (P.FORENSIC, "VinylLab"), (P.CHEMISTRY, "VinylLab"),
                   (P.SPECIMENS, "WoodFloorDark"), (P.LECTURE_ROOM, "WoodFloor")):
        fit.floor_faces(s, P.rect_of(r), 0.0, mat)
    ceiling(s, (SX0, SZ0, SX1, SZ1), holes=[stair_well(52.2, 90.0, 104.0)])
    fit.partition(s, (68.0, SZ0), (68.0, SZ1), 0.0, C, "TileWhite", "PlasterLight",
                  doors=[(55.0 - SZ0, 5.0), (90.0 - SZ0, 4.4)], glass="clear", spans=[(2.0, 14.3), (20.9, 33.8)],
                  wear=True)
    fit.partition(s, (68.0, 72.0), (SX1, 72.0), 0.0, C, "TileWhite", "PlasterLight", doors=[(88.0 - 68.0, 4.4)],
                  wear=True)
    fit.partition(s, (108.0, SZ0), (108.0, 71.7), 0.0, C, "TileWhite", "TileWhite", doors=[(55.0 - SZ0, 4.4)],
                  wear=True)
    fit.partition(s, (108.0, 72.3), (108.0, SZ1), 0.0, C, "PlasterLight", "PlasterLight")
    fit.closed_door(s, 107.7, 90.0, 90, 0.0, 4.0, "WoodPanel", sign="講義室 LECTURE ROOM")
    for r, name in ((P.SCI_HALL, "the Faculty of Science"), (P.FORENSIC, "the forensic medicine lab"),
                    (P.CHEMISTRY, "the chemistry lab"), (P.SPECIMENS, "the specimen room")):
        s.zone("interior", P.rect_of(r), 0.0, name=name)
    s.look_zone("UniversityCampus_Inside", (SX0, 0.0, SZ0), (108.0, C, SZ1))
    s.look_zone("UniversityCampus_Inside", (108.0, 0.0, SZ0), (SX1, C, 72.0))
    # (The shut lecture room too: nobody goes in, but no snow may fall in it, seen through its windows.)
    s.look_zone("UniversityCampus_Inside", (108.0, 0.0, 72.0), (SX1, C, SZ1))
    # The hall: the roped-off stair at its south end, a bench, notices.
    closed_stair(s, g, 52.2, 90.0, 104.0, landing_z=SZ1, mat="TileMetroGrey", turn=1)
    s.prop("Bench", 50.4 + 0.9, 60.0, -90)
    s.prop("DisplayCase", 66.3, 80.0, 90)
    s.prop("Plant", 50.8, 40.0, 0)
    # (The hall is lit by the lab through its glass and by the exit sign: of its four fittings one in four stays lit, the one
    # over the stair end past the lab's glass, the others dead on the pattern. Graphics plan phase 11 step 2.)
    # (2026-12-22, plan 15: with the darker floor one was too dark, the owner: "add light". Every other one is lit, the new
    # one dimmer.)
    for z in (48.0, 66.0, 84.0, 100.0):
        fit.panel(s, 58.0, z, C, color=fit.COOL, brightness=0.75 if z == 84.0 else 0.5, range_=18, rot=90, on=z in (48.0, 84.0),
                  shadows=z == 84.0)
    fit.plaque(s, 67.7, 10.2, 46.0, 90, 5.8, 0.9, "法医学教室  FORENSIC MEDICINE", (240, 236, 226), (26, 40, 60))
    # The way out at the hall's far end: a green exit sign on the blank wall beside the door (2026-11-26, the owner's
    # corridor picture: the hall is dark and its end is coloured by one small sign; graphics plan phase 11 step 3).
    fit.exit_sign(s, 53.0, 10.4, SZ0, 180)


def forensic(s):
    s.station("Forensics", "Forensic Medicine Lab", 88.0, 56.0, 0, prop="StationAutopsy")
    # The morgue fridge on the east wall: two rows of three steel doors.
    # (the plain steel, not the scanned one: that is a scratched plate that read as marble)
    s.box("DarkMetal", (106.4, 4.2, 44.0), (2.6, 8.4, 11.0), collide=True)
    for row in range(2):
        for col in range(3):
            z = 40.4 + col * 3.6
            y = 2.4 + row * 3.8
            s.box("PipeSteel", (105.03, y, z), (0.14, 3.2, 3.2))
            s.box("BlackMetal", (104.9, y, z + 1.2), (0.16, 0.8, 0.2))
    s.box("BlackMetal", (100.0, 7.6, 71.6), (6.0, 3.6, 0.3))
    s.box("NeonCool", (100.0, 7.6, 71.42), (5.6, 3.2, 0.04))
    s.light("point", (100.0, 7.6, 70.6), fit.COOL, 10, 0.5)
    s.prop("SpecimenShelf", 76.0, 70.8, 0)
    s.prop("SkeletonModel", 72.0, 66.0, 150)
    top = fit.table(s, 99.0, 64.0, 6.0, 3.0, 0, 0.0, top="WhiteTrim", legs="Steel")
    s.prop("Microscope", 99.5, 64.0, 180, 1.0, top)
    s.prop("OfficeChair", 99.0, 61.4, 180)
    s.prop("FilingCabinet", 69.4, 40.0, -90)
    # (The lab is the lit room beside the hall's dark: the owner's corridor reference, graphics plan phase 11. 0.8 -> 1.1.)
    for x, z in ((80.0, 46.0), (96.0, 46.0), (88.0, 66.0)):
        fit.panel(s, x, z, C, color=fit.COOL, brightness=1.1, range_=20, shadows=(x, z) == (88.0, 66.0))
    fit.plaque(s, 107.7, 10.2, 62.0, 90, 5.0, 0.9, "化学実験室  CHEMISTRY", (240, 236, 226), (26, 40, 60))
    # Surface detail (graphics plan phase 12, 2026-11-26): one run of pipe along the labs' south wall over the monitor and the
    # periodic table (the supply to the chemistry bench and the shower), the fire notice at each door, the cork board
    # and a clock on the wall between the two labs. Nothing here uses a texture the campus did not already carry.
    kit.pipe_run(s, (68.6, 71.7), (148.0, 71.7), C - 1.1, (0.0, -1.0), seed=11, sheet="grime")
    kit.pipe_run(s, (67.7, 38.2), (67.7, 107.4), C - 1.1, (-1.0, 0.0), seed=12, sheet="grime")
    fit.notice(s, 107.7, 51.6, (-1.0, 0.0), 6.0, 1.0)
    fit.notice(s, 91.8, 71.7, (0.0, -1.0), 6.0, 1.0)
    s.prop("PinBoard", 107.6, 67.3, 90, 1.0, 6.2)  # (the chalkboard stood in front of it at 63.5)
    kit.wall_clock(s, 107.7, 9.4, 67.3, 90, 0.6)


def chemistry(s):
    s.station("Forensics", "Chemistry Lab Bench", 118.0, 39.9, 180, prop="StationLabBench", spare=True)
    for z in (44.0, 52.0, 60.0, 68.0):
        s.prop("FumeHood", 147.2, z, 90)
    tops = []
    for z in (51.0, 63.0):
        tops.append(fit.counter(s, 125.0, z, 0, 16.0, d=3.0, h=3.5, top="BlackTrim", body="WhiteTrim"))
    s.sheet(121.0, tops[1], 63.0)
    for x in (119.0, 131.0):
        s.prop("Microscope", x, 51.0, 180, 1.0, tops[0])
        for j in range(4):
            s.cylinder("Glass", (x + 2.0 + j * 0.45, tops[0], 51.4), 0.16, 0.8, 8)
    # A class's work left on the benches (2026-12-25: two bare counters in a white room): over the middle of each a rack of
    # reagents, a sink at its end, burners on their hoses, flasks, stools along both sides.
    bottles = ("BookBlue", "Coffee", "GlassFrosted", "PaintYellow", "BookGreen", "Glass", "MugWhite")
    for n, z in enumerate((51.0, 63.0)):
        top = tops[n]
        for x in (120.6, 125.0, 129.4):
            s.box("PipeSteel", (x, top + 0.9, z), (0.08, 1.8, 0.08))
        for level in (0.95, 1.75):
            s.box("Wood", (125.0, top + level, z), (9.2, 0.08, 0.7))
            for k in range(17):
                if (k * 7 + n * 3 + int(level * 10)) % 5 == 0:
                    continue
                tall = 0.34 + 0.05 * ((k * 5 + n) % 4)
                bx = 120.9 + k * 0.512
                s.cylinder(bottles[(k * 3 + n + int(level * 4)) % 7], (bx, top + level + 0.04, z), 0.14, tall, 8)
                s.cylinder("BlackTrim", (bx, top + level + 0.04 + tall, z), 0.07, 0.1, 6)
        s.box("PipeSteel", (117.9, top - 0.02, z), (1.5, 0.06, 1.7))
        s.box("DarkMetal", (117.9, top + 0.015, z), (1.2, 0.03, 1.4))
        s.tube("Chrome", (117.9, top, z + 0.95), (117.9, top + 1.1, z + 0.95), 0.06, 6)
        s.tube("Chrome", (117.9, top + 1.1, z + 0.95), (117.9, top + 1.0, z + 0.3), 0.05, 6)
        for x, dz in ((122.6, -0.95), (127.2, 0.95), (123.4, 0.95)):
            s.cylinder("DarkMetal", (x, top, z + dz), 0.24, 0.07, 10)
            s.cylinder("Brass", (x, top + 0.07, z + dz), 0.06, 0.62, 8)
            s.tube("LineOrange", (x + 0.05, top + 0.12, z + dz), (x + 0.7, top + 0.04, z + dz * 0.45), 0.035, 5)
        for k in range(4):
            fx = 128.4 + k * 0.62
            s.cylinder("Glass", (fx, top, z - 0.95), 0.24, 0.42, 10, radius_top=0.08)
            s.cylinder("Glass", (fx, top + 0.42, z - 0.95), 0.08, 0.22, 8)
            s.cylinder(("LineGreen", "LineOrange", "LinePurple", "BookBlue")[(k + n) % 4], (fx, top + 0.01, z - 0.95), 0.2, 0.16, 10,
                       radius_top=0.15)
        for x in (120.0, 124.0, 128.0, 131.6):
            for dz, rot in ((-2.6, 180), (2.6, 0)):
                if (x, dz) not in ((124.0, 2.6), (131.6, -2.6)):
                    s.prop("CounterStool", x, z + dz, rot)
    # The periodic table on the wall toward the specimen room, over the shelves; the clubs' cork by the door.
    fit.picture(s, 136.0, 7.4, 71.7, 0, 9.0, 0)
    fit.picture(s, 108.3, 6.2, 44.5, -90, 6.0, 5)
    # The safety shower and the eye wash by the door.
    s.tube("Steel", (110.0, 0.0, 70.8), (110.0, 9.0, 70.8), 0.12, 8)
    s.cylinder("PaintYellow", (110.0, 9.0, 70.0), 0.7, 0.3, 12)
    s.tube("PaintYellow", (110.0, 7.0, 70.4), (110.0, 5.6, 70.0), 0.04, 5)
    for x, z in ((118.0, 45.0), (132.0, 45.0), (125.0, 66.0), (141.0, 56.0)):
        fit.panel(s, x, z, C, color=fit.COOL, brightness=0.8, range_=20, shadows=(x, z) == (125.0, 66.0))
    fit.notice(s, 108.3, 58.4, (1.0, 0.0), 6.0, 1.0)
    fit.notice(s, 108.3, 51.6, (1.0, 0.0), 6.0, 1.0)


def specimens(s):
    fit.notice(s, 84.6, 72.3, (0.0, 1.0), 6.0, 1.0)
    for x in (74.0, 80.0, 86.0, 94.0, 100.0):
        s.prop("SpecimenShelf", x, 107.4, 0)
    s.prop("DisplayCase", 88.0, 90.0, 0)
    s.prop("DisplayCase", 88.0, 96.5, 180)
    s.prop("SkeletonModel", 104.0, 78.0, -120)
    top = fit.table(s, 76.0, 80.0, 6.0, 3.0, 90, 0.0)
    s.prop("Microscope", 76.0, 79.0, -90, 1.0, top)
    for x, z in ((80.0, 90.0), (98.0, 90.0), (88.0, 102.0), (88.0, 80.0)):
        fit.panel(s, x, z, C, color=fit.COOL, brightness=0.75, range_=18, shadows=(x, z) == (88.0, 80.0))


def build(s, g):
    law_exterior(s)
    law_rooms(s, g)
    affairs(s)
    seminar(s)
    professor(s)
    science_exterior(s)
    science_rooms(s, g)
    forensic(s)
    chemistry(s)
    specimens(s)
