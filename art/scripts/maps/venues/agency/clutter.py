"""The second pass's dressing for Bureau HQ's rooms that read empty: the observation room's second
chair and cabinet, the copy room's files and pin board, a sofa corner in the lobby, armchair corners
and a sideboard in the lounge, shelves, a microscope table and a whiteboard in the forensics lab,
boxes of evidence in the lock-up, four training desks, a meeting table and a sideboard on the
operations deck, and a bench, cooler and plants along both corridors.

Every placement keeps the doorways, the stations' worker sides and the corridors' 6 studs clear."""

from maps.venues.agency import fit
from maps.venues.agency import plan as P

L1, L2 = P.L1, P.L2


def p(s, key, x, z, rot=0.0, scale=1.0, y=L1):
    s.prop(key, x, z, rot, scale, y)


def lower(s):
    # Observation: a second chair at the mirror, a filing cabinet between the two doors' walls.
    p(s, "Chair", -54.5, -68.0, -90)
    p(s, "FilingCabinet", -56.6, -62.0, -90)
    # The copy room: cabinets along the north wall west of the door, the shift's pin board east of it.
    for x in (-4.5, -2.1, 0.3):
        p(s, "FilingCabinet", x, -49.4, 0)
    s.prop("PinBoard", 17.0, -48.45, 0, 1.0, L1 + 6.5)
    # The lobby: a sofa corner by the planters, round a low table.
    p(s, "Sofa", 40.0, 13.4, 180)
    p(s, "Sofa", 40.0, 21.8, 0)
    fit.table(s, 40.0, 17.6, 5.0, 2.4, 0, L1, h=1.6)
    # The lounge: two armchair corners with a floor lamp, a sideboard and a cooler by the east glass.
    for cx in (5.0, 25.0):
        p(s, "ClubChair", cx - 3.6, 55.0, -90)
        p(s, "ClubChair", cx + 3.6, 55.0, 90)
        fit.table(s, cx, 55.0, 2.6, 2.6, 0, L1, h=1.6)
    p(s, "FloorLamp", 15.0, 58.0)
    p(s, "Sideboard", 97.3, 30.0, 90)  # (facing the lounge: at -90 its doors faced the glass)
    # (the cooler inside the chamfered glass, facing the lounge: at x 98.6 it stood in the air outside the tower)
    p(s, "WaterCooler", 75.9, 56.9, 45)


def upper(s):
    y = L2
    # Forensics: specimen shelves on the north wall between the doors, a microscope table, a whiteboard.
    for x in (-96.0, -78.0, -70.0):
        p(s, "SpecimenShelf", x, -49.2, 0, 1.0, y)
    # (The lab island in the middle is the room's own: a microscope on it, a chair at it.)
    p(s, "Microscope", -79.0, -58.6, 180, 1.0, y + 3.5)
    p(s, "OfficeChair", -79.0, -55.6, 0, 1.0, y)  # (facing the scope: at 180 it turned its back on it)
    p(s, "Whiteboard", -97.7, -55.0, -90, 1.0, y)
    # The lock-up: boxes of evidence waiting to be logged.
    p(s, "Crate", -45.5, -51.2, 0, 0.6, y)
    p(s, "Crate", -42.8, -51.4, 12, 0.6, y)
    p(s, "Crate", -45.4, -51.2, 6, 0.6, y + 2.45)
    # Training: four desks facing the whiteboard in the east half.
    for x in (-40.0, -32.0):
        for z in (52.0, 60.0):
            fit.desk(s, x, z, 0, y, lamp=False)
    # The operations deck: the briefing table in its north-east corner, a sideboard on its east wall.
    fit.table(s, 46.0, 62.0, 10.0, 5.0, 0, y)
    fit.chairs_round(s, 46.0, 62.0, 10.0, 5.0, 0, y)
    p(s, "Sideboard", 58.4, 46.0, 90, 1.0, y)  # (its doors to the deck: at -90 they faced the wall)
    # The corridor round the core: a bench and a cooler against the outer walls. (The plant at its south-west corner
    # stood in the gap to the interview hall; a wall stands there now, 2026-10-27: lower.interviews.)
    p(s, "Bench", 48.85, -18.0, 90, 0.9, y)
    p(s, "WaterCooler", -15.0, -24.0, -90, 1.0, y)


# The blackout (Bureau HQ's mechanic) ---------------------------------------------------------------------

# Red emergency beacons, dark until someone pulls the breaker: one over each way out of a room and at the fire
# stair, on the wall's face towards the way out (x, z of the door's middle on the wall's face, rot the way it faces).
# They were red bars on the ceiling panels themselves, cutting through them (the owner, 2026-11-01: emergency lights
# are beacons over the doors, leading the way out in a blackout).
EMERGENCY = {
    L1: [(-15.6, -36.0, -90), (-15.6, -10.0, -90),  # the bullpen's doors onto the corridor
         (-30.0, -47.6, 180), (-86.0, -47.6, 180),  # the interview hall's door, security's, from the bullpen
         (8.0, -47.6, 180), (37.0, -47.6, 180),  # the copy room's, the locker room's, onto the corridor
         (49.6, -44.0, 90), (49.6, -20.0, 90),  # the break room's, the night desk's
         (-15.6, 13.0, -90), (-15.6, 60.0, -90),  # the gates' portal, the lounge's door from the bullpen
         (42.5, -14.0, -90)],  # by the fire stair's door
    L2: [(-88.0, -47.6, 180), (-33.0, -47.6, 180), (-7.0, -47.6, 180), (80.0, -47.6, 180),  # the north rooms
         (49.6, -30.0, 90), (59.6, 32.0, 90),  # the canteen's, the director's
         (-84.0, 39.6, 0), (-15.6, 6.0, -90),  # the training room's, the analysts' floor onto the deck
         (42.5, -14.0, -90)],
}


def blackout(s):
    # The main breaker panel on the core's east face, 10 studs past the fire stair's door (the game
    # builds it at this anchor; its door folds flat against the wall).
    s.anchor("breaker", P.CORE[2] + 1.25, L1, -20.0, rot=-90)
    for level, spots in EMERGENCY.items():
        for x, z, rot in spots:
            fit.beacon(s, x, level + 9.3, z, rot)


# Boards and posters where a wall was bare (measured on the built map, 2026-12-25: every stretch over 3.5 studs with
# nothing on it at eye height): x, z on the wall's face, rot facing out of it, width, which (fit.board).
BOARDS = {
    L1: [(-61.5, -47.7, 180, 5.0, 5), (-39.0, -47.7, 180, 6.0, 1), (-22.0, -47.7, 180, 5.0, 2),  # the bullpen
         (-16.3, -29.0, 90, 6.0, 0), (-16.3, -20.4, 90, 4.2, 4), (-16.3, -2.0, 90, 5.4, 3),
         (-38.5, -48.3, 0, 5.4, 4), (-19.0, -48.3, 0, 4.6, 6),  # the interview hall
         (-7.7, -70.4, -90, 5.0, 3), (-7.7, -53.5, -90, 5.4, 6), (23.7, -52.4, 90, 4.4, 1),  # the copy room
         (29.2, -48.3, 0, 5.0, 2), (44.8, -48.3, 0, 5.4, 4),  # the lockers
         (28.4, -47.7, 180, 5.4, 7), (-11.4, -47.7, 180, 4.6, 5),  # the corridor
         (-15.7, -41.6, -90, 4.0, 4), (-15.7, -28.8, -90, 6.4, 0), (-15.7, -18.6, -90, 6.0, 2),
         (35.0, -40.5, 0, 6.4, 5), (42.5, -34.0, -90, 6.0, 6), (-8.5, -36.0, 90, 5.0, 3), (-8.5, -14.0, 90, 6.4, 1),
         (65.5, -40.3, 0, 6.0, 5), (95.4, -40.3, 0, 5.0, 6),  # the break room
         (57.0, -39.7, 180, 6.0, 1), (66.5, -39.7, 180, 5.4, 2), (86.0, -39.7, 180, 7.6, 0), (54.3, 15.7, 0, 4.0, 4),
         (3.5, 43.7, 0, 5.4, 5), (30.5, 43.7, 0, 5.4, 7)],  # the lobby
    L2: [(-45.0, -47.7, 180, 5.0, 2), (-23.0, -47.7, 180, 7.0, 0),  # the analysts
         (-16.3, -43.0, 90, 5.4, 4), (-16.3, -25.0, 90, 7.0, 1),
         (-50.3, -67.2, 90, 5.0, 3), (-49.7, -53.6, -90, 5.4, 6), (-42.6, -48.3, 0, 5.4, 4), (-25.0, -48.3, 0, 4.6, 2),
         (-15.7, -64.0, -90, 6.4, 7), (29.7, -65.0, 90, 6.4, 1), (30.3, -68.8, -90, 6.4, 0), (92.0, -48.3, 0, 6.4, 2),
         (33.8, -47.7, 180, 5.4, 5), (95.6, -47.7, 180, 5.0, 5),
         (-15.7, -29.0, -90, 6.0, 1), (-15.7, -18.5, -90, 6.4, 5),
         (-3.2, -40.5, 0, 6.0, 4), (35.6, -40.5, 0, 7.4, 3), (42.5, -34.0, -90, 6.4, 2),
         (-8.5, -33.0, 90, 7.4, 0), (-8.5, -14.0, 90, 6.0, 6), (59.7, 71.2, 90, 4.6, 1)],
}


def boards(s):
    for level, spots in BOARDS.items():
        for x, z, rot, w, index in spots:
            fit.board(s, x, level + 6.3, z, rot, w, index)
    # The interview rooms' padding, on the wall across from each one's glass.
    fit.acoustic(s, -26.3, 6.4, -66.8, 90, 5, 2)
    fit.acoustic(s, -8.3, 6.4, -66.8, 90, 5, 2)


def build(s):
    lower(s)
    upper(s)
    boards(s)
    blackout(s)
