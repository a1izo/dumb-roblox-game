"""The cutscene sets: small stages the role cutscenes and the win cutscenes play on, away from every map
(the game builds them once, at Venues.SETS). Nobody walks here; only cutscene cameras see them, so each
set is built for its shots: lit by what is in it (a desk lamp, candles, a wall of monitors), dark where
the camera does not look.

    study       Diavolo's study at night: panelled walls, books, a desk under the tall rainy window
    shrine      the Muertos' candlelit shrine: stone, an altar, a figure above it
    ace         Ace's dark room of monitors, a single armchair facing them
    pantry      the Butler's pantry next door: the tea things, one warm lamp
    locker      the Bureau's locker room: steel lockers, a bench, fluorescent light
    flat        the Muerto's bare flat over the city: a lone desk, red neon through the glass behind it
    warehouse   the abandoned warehouse of the finale: steel, crates, moonlight through the roof

and the win cutscenes' rooms (src/shared/Cinema/WinCuts.luau, each cut's room):

    writer      the Coven's Sealed one: a study at night, the tall window running with rain, books, a globe
    office      the Bureau's Sealed one: a detective's office, the city's light through venetian blinds
    hall        the Bureau's Godhood one: a vast stone hall, the chessboard sunk in its marble floor, the moon
    rooftop     the Coven's Godhood one: a tar roof over the city, a water tank, a radio mast, the stair hut

and each paid one told for the other side (the user, 2026-10-27: every shop win cutscene for both Ace and the Coven):

    archive     the evidence archive at dawn, steel shelving, light through high windows (the Bureau's match ending)
    boiler      The Final Page for the Bureau: the boiler room in the cellar, its firebox open
    steps       New World for the Bureau: a courthouse's portico and steps at the head of an avenue, the city blacked out
    den         Case Closed for the Coven: the detective's study turned over at night, a fire in its stone fireplace
    clinic      the death Disease: a waiting room at night, the bench in the corner, the number board
    laundry     the death Accident: a coin laundry at night, washers, dryers, room for its snack machine
    bistro      the death A broken heart: a small restaurant at closing time, chairs up, one table still laid
    bedroom     the death Choked on a potato chip: a student's bedroom at night, a desk under the window, a hidden camera
    tower       the death Their time ran out: a lit clock face high over a street at night, the ledge under it
    hallway     the death Taken by the dark: the upstairs hall of an old house at night, a window with the moon in it
    golf        the death Struck by lightning: a golf green on a hill, a storm just gone (the one set under an open sky by day)
    roofrain    Checkmate for the Coven: an old hotel's roof terrace in the rain, its red sign, the city and two roofs beside it
"""

import os

from maps.venues.sets import (ace, archive, bedroom, bistro, boiler, clinic, den, flat, golf, hall, hallway, laundry, locker, office, roofrain, rooftop, shrine, steps, study, tower,
                               warehouse, writer)
from maps.venues.sets import plan as P

FORMAT = 2
# The sky over the golf green, carried in this import on its own quads (scene_skies.py), like the scene deaths' skies.
TEXTURES = ["SkySceneClear" + face for face in ("Ft", "Bk", "Lf", "Rt", "Up", "Dn")]

PLAN_LEVELS = [("floor", 3.0)]

VIEWS = [
    ((0.0, 6.0, 9.0), (0.0, 5.0, -9.0), 20),  # the study towards the window
    ((120.0, 6.0, 12.0), (120.0, 6.0, -14.0), 20),  # the shrine's nave to the altar
    ((236.0, 5.5, 7.0), (240.0, 5.0, -9.0), 20),  # Ace's room to the monitors
    ((258.0, 5.0, 5.0), (256.0, 3.0, -5.0), 20),  # the pantry
    ((360.0, 5.5, 6.0), (360.0, 4.0, -6.0), 20),  # the locker room
    ((360.0, 5.0, 66.0), (360.0, 3.5, 56.0), 20),  # the Muerto's flat, the desk against the window
    ((520.0, 12.0, 24.0), (520.0, 3.0, 0.0), 22),  # the warehouse floor
    ((2.4, 5.8, 70.4), (0.25, 2.9, 67.9), 20),  # the writer's room, over the star's shoulder to the window
    ((118.0, 6.2, 72.6), (120.0, 4.0, 62.0), 20),  # the office, to the evidence board
    ((720.0, 2.2, 17.0), (720.0, 3.4, -1.0), 20),  # the hall from behind the star, down the board
    ((903.2, 2.4, 8.5), (900.0, 3.2, -6.0), 20),  # the rooftop to its edge
    ((243.0, 6.0, 77.0), (240.0, 3.5, 64.0), 20),  # the archive, past the star to the table and the windows
    ((123.4, 5.6, 158.0), (119.6, 4.0, 142.0), 20),  # the boiler room, past the table to the boiler
    ((483.0, 5.5, 76.0), (480.0, 2.5, 62.5), 20),  # the den, from behind the armchair to the fire
    ((1100.0, -3.0, -30.0), (1100.0, 6.0, 6.0), 20),  # the steps from the square up to the portico
    ((603.4, 4.6, 60.6), (600.0, 3.0, 70.0), 20),  # the clinic, from under the board to the bench
    ((726.0, 4.6, 71.5), (717.0, 3.4, 58.0), 20),  # the coin laundry, from the window to the washers and the dryers
    ((846.6, 4.6, 60.4), (836.0, 3.0, 61.0), 20),  # the restaurant, across the table to the street window
    ((472.4, 6.4, 144.0), (481.5, 2.6, 151.5), 20),  # the bedroom, from over the bookcase to the desk and the bed
    ((1014.0, 6.0, 345.0), (1000.0, 14.0, 300.0), 20),  # the clock tower, from out over the street
    ((602.4, 6.0, 156.0), (600.0, 4.2, 126.0), 20),  # the upstairs hall, down to its window
    ((703.0, 2.4, 752.0), (699.0, 3.0, 768.0), 20),  # the green, over the hole to the oak
    ((1302.0, 3.2, 7.0), (1300.0, 0.5, -5.0), 20),  # the rain roof, over the crate to the edge
]

# Ceiling pools stop at their own floor at export (lightbook.stop_pools), on every map since 2026-11-06.
STOP_POOLS = True

CHECKS = {"symmetry": None}


def build(s):
    only = os.environ.get("DG_SET") if os.environ.get("DG_PREVIEW") else None
    if only:  # (a cutscene's preview needs its own set alone; never an export)
        globals()[only].build(s)
        s.set_bounds(*P.BOUNDS)
        s.checks = CHECKS
        return
    study.build(s)
    shrine.build(s)
    ace.build(s)
    locker.build(s)
    flat.build(s)
    warehouse.build(s)
    writer.build(s)
    office.build(s)
    hall.build(s)
    rooftop.build(s)
    archive.build(s)
    boiler.build(s)
    den.build(s)
    steps.build(s)
    roofrain.build(s)
    clinic.build(s)
    laundry.build(s)
    bistro.build(s)
    bedroom.build(s)
    tower.build(s)
    hallway.build(s)
    golf.build(s)
    s.set_bounds(*P.BOUNDS)
    s.checks = CHECKS
