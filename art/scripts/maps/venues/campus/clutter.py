"""The second pass's dressing for the campus rooms that read empty: the science corridor's notice
boards, benches and founder's bust; lab benches, fume hoods and shelves in the labs; more shelves
and a reading table in the rare books room; the Law hall's notices and bench; the seminar room's
lectern; the band's mics and monitors; the kotatsu room's TV, shoe lockers and lamp; the film club's
second row; the newsroom's shelves and pin board; the foyer's queue posts; the guard's desk; the
vestibule's bench; posters along the club corridor.

Every placement keeps the doorways, the stations' worker sides and the walking lanes clear."""

from maps.venues.campus import fit
from maps.venues.campus import plan as P

GY = P.GALLERY_Y


def science(s):
    # The corridor: notices between the doors, a bench by the forensic lab, a water cooler, the
    # founder's bust at the far end.
    # (cork boards on the wall between the windows: the snow-roofed NoticeBoard belongs outdoors)
    for z in (40.8, 88.5):
        s.prop("PinBoard", 49.54, z, -90, 1.0, 5.4)
    s.prop("Bench", 67.0, 45.0, 90)
    s.prop("WaterCooler", 66.9, 64.0, 90)
    s.prop("HallBust", 62.2, 106.4, 180)  # (beside the stair's landing, not in it)
    s.prop("Plant", 65.4, 104.6, 0)
    # The forensic lab: two fume hoods on the south wall, a second microscope table, a whiteboard.
    for x in (80.0, 96.0):
        s.prop("FumeHood", x, 38.9, 180)
    top = fit.table(s, 76.0, 56.0, 6.0, 2.6, 0)
    s.prop("Microscope", 75.0, 56.2, 180, 1.0, top)
    s.prop("Typewriter", 77.4, 56.0, 180, 1.0, top)
    s.prop("OfficeChair", 75.0, 58.6, 0)  # (facing the bench and what is on it)
    s.prop("Whiteboard", 106.4, 61.2, 90)  # (facing the bench: at -90 it faced the wall)
    # The chemistry lab: specimen shelves on the north wall, a whiteboard by the door.
    for x in (116.0, 122.0, 128.0):
        s.prop("SpecimenShelf", x, 71.0, 0)
    s.prop("Whiteboard", 109.6, 66.0, -90)  # (facing the lab: at 90 it faced the wall)


def library(s):
    # The rare books room: shelves along the north wall's east end, a reading table with a lamp.
    for x in (131.0, 134.4, 137.8, 141.2):
        s.prop("Bookshelf", x, -107.6, 180, 1.0, GY)
    s.prop("ReadingTable", 112.0, -93.0, 0, 1.0, GY)
    s.collider((112.0, GY + 1.4, -93.0), (10.0, 2.8, 4.0), 0, True, "WoodFloor")
    fit.chairs_round(s, 112.0, -93.0, 10.0, 4.0, 0, GY)


def law(s):
    s.prop("Bench", -96.8, -100.0, -90)
    s.prop("HallBust", -95.6, -106.6, 0)  # (beside the stair's landing, not in it)
    # The seminar room: a lectern at the chalkboard, a coat stand by the door.
    s.prop("Lectern", -145.0, -86.0, -90)
    s.prop("CoatStand", -123.4, -85.4, 0)


def clubs(s):
    # The band room: two vocal mics in front of the drums, a monitor speaker either side.
    for x in (-123.0, -115.0):
        s.prop("MicStand", x, 94.0, 0)
    for x in (-127.4, -110.8):
        s.prop("KaraokeSpeaker", x, 98.0, 180)
    # The kotatsu room: a TV on the north wall, shoe lockers by the door, a floor lamp in the corner.
    s.screen((-139.0, 6.5, 108.3), 0, 5.0, 3.0, "news")
    s.box("BlackTrim", (-139.0, 6.5, 108.45), (5.4, 3.4, 0.2))
    s.prop("ShoeLockers", -133.4, 78.6, 180)
    s.prop("FloorLamp", -147.2, 107.2, 0)
    # The film club: a second row of chairs behind the first.
    for z in (62.2, 64.7):
        s.prop("Chair", -99.6, z, -90)
    fit.poster(s, -107.7, 7.0, 64.7, -90, 3.1, 4.4, 0)  # the film society's winter screening
    # The newsroom: a bookshelf of back issues, the pin board of leads, a bundle of papers.
    s.prop("Bookshelf", -147.7, 66.0, -90)
    s.prop("PinBoard", -144.0, 70.5, 0, 1.0, 6.5)
    s.prop("Crate", -129.6, 64.6, 0, 0.5)
    # The club corridor: the bigger posters on its south wall (only posters: it is 6 wide), printed
    # like the rest (maps/prints.py): the go club, the photo club, the light music club's live on 12/24.
    # (Each hangs clear of the door frames: the rooms' doors are at -139, -119 and -99, 4.4 wide.)
    for x, sheet in ((-143.2, 5), (-123.1, 1), (-104.0, 2)):
        fit.poster(s, x, 6.5, 76.7, 0, 2.55, 3.6, sheet, off=0.06)


def foyer(s):
    # Queue posts guiding the candidates to the halls' doors, a plant by the exam office.
    for x in (-26.0, -14.0):
        s.prop("QueuePosts", x, -71.0, 90)
    # The vestibule: a bench along its west wall.
    s.prop("Bench", -27.4, -56.0, -90)


def booth(s):
    s.prop("FilingCabinet", 15.2, 105.3, 90)


# What hangs on the walls that were bare (2026-12-25; the bare stretches measured on the built walls): (x, z at the face, rot
# out of the wall, width, CampusArt's picture, y of its middle).
PICTURES = [
    (-50.0, -78.3, 0, 12.0, 7, 9.0), (-20.0, -78.3, 0, 12.0, 4, 9.0), (10.0, -78.3, 0, 12.0, 7, 9.0),  # the exam hall
    (-53.0, -77.7, 180, 7.0, 4, 6.8), (-20.0, -77.7, 180, 6.0, 4, 6.4),  # exam HQ, the foyer
    (59.4, -63.7, 180, 4.8, 1, 6.6), (71.7, -59.6, 90, 5.4, 7, 6.6),  # the library's hall
    (71.7, -86.0, 90, 8.0, 1, 6.8), (71.7, -74.6, 90, 6.0, 3, 6.6),  # microfilm
    (72.3, -103.6, -90, 6.0, 7, 6.4), (110.0, -84.3, 0, 7.0, 3, 6.4), (98.0, -84.3, 0, 6.0, 7, 6.4),  # the stacks
    (-98.3, -99.4, 90, 8.0, 7, 7.0), (-121.7, -95.0, -90, 8.0, 3, 6.8), (-110.0, -80.3, 0, 7.0, 2, 7.6),  # the professor
    (-97.7, -99.0, -90, 6.4, 1, 6.4), (-97.7, -83.2, -90, 5.4, 5, 6.2),  # the law hall
    (-139.0, -80.3, 0, 7.0, 7, 7.0), (-122.3, -91.4, 90, 6.4, 5, 6.4),  # the seminar room
    (-131.8, -79.7, 180, 5.4, 4, 6.6), (-113.0, -79.7, 180, 8.0, 1, 6.8),  # student affairs
    (67.7, 75.2, 90, 5.6, 2, 6.4), (67.7, 100.4, 90, 7.0, 1, 6.6),  # the science hall
    (68.3, 80.0, -90, 8.0, 2, 7.0), (68.3, 101.0, -90, 7.0, 3, 6.8), (98.6, 72.3, 180, 8.0, 3, 6.8),  # the specimen room
    (107.7, 100.0, 90, 8.0, 2, 6.8), (82.2, 71.7, 0, 5.4, 3, 6.4),  # ...and the forensic lab
    (-125.1, 70.7, 0, 4.4, 5, 6.2), (-104.6, 70.7, 0, 4.8, 5, 6.4), (-92.9, 70.7, 0, 4.8, 7, 6.4),  # the club house
    (-125.4, 71.3, 180, 4.8, 5, 6.4), (-107.4, 71.3, 180, 5.4, 1, 6.4), (-92.9, 71.3, 180, 4.8, 5, 6.4),
    (-145.0, 77.3, 180, 5.4, 7, 6.4), (-129.3, 98.6, 90, 6.4, 5, 6.6), (-92.9, 77.3, 180, 4.8, 5, 6.4),
    (-108.7, 103.0, -90, 6.0, 5, 6.4),
]


def pictures(s):
    for x, z, rot, w, index, y in PICTURES:
        fit.picture(s, x, y, z, rot, w, index, frame="Brass" if index == 7 else "BlackTrim")
    # The band room is padded on both its long walls.
    fit.acoustic(s, -128.7, 6.2, 92.0, -90, 8, 2)
    fit.acoustic(s, -109.3, 6.2, 85.0, 90, 5, 2)


def build(s):
    science(s)
    library(s)
    law(s)
    clubs(s)
    foyer(s)
    booth(s)
    pictures(s)
