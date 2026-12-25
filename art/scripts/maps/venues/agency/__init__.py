"""Agency HQ: the Agency's 38th and 39th floors of the Kagegaoka Central Tower, at night. 38F is
where the lifts arrive: the lobby under a double-height atrium, the bullpen, the interrogation
suite behind its one-way mirror, the security office. A grand stair climbs the atrium to 39F's
operations deck facing the video wall; round it lie the forensics lab, the evidence lock-up, the
server room, the archive, the canteen and the director's glass office. A fire stair in the core is
the second way between the floors. Out of the glass, Kagegaoka lies 440 studs down.

Built for the map TaskForceHQ: the gameplay spots are placed here with the architecture and
exported with it (src/server/Maps/Scenes/Agency/). The layout is in plan.py.
"""

from maps import catalog, city
from maps.venues.agency import clutter, fit, gameplay, lower, mood, outside, shell, tidy, upper
from maps.venues.agency import plan as P

FORMAT = 2
MAP_ID = "TaskForceHQ"
# Textures the map's own FBX carries: the six faces of its sky (art/scripts/skies.py; not shown by the
# game yet, see art/README.md).
TEXTURES = ["SkyAgency" + face for face in ("Ft", "Bk", "Lf", "Rt", "Up", "Dn")]

# Plan renders: the camera just under each floor's ceiling, looking down.
PLAN_LEVELS = [("38F", 12.6), ("39F", 26.6)]

# Massing renders (--massing): (camera, target, lens); a player-sized figure for scale.
MASSING_VIEWS = [
    ((140.0, 160.0, 160.0), (0.0, 0.0, 0.0), 24),
    ((-160.0, 150.0, -140.0), (0.0, 0.0, 0.0), 24),
]
FIGURES = [(18.0, 0.0, 14.0, 0.0)]

# Night views for --preview: (camera, target, lens), at a player's height.
VIEWS = [
    ((20.0, 5.5, 40.0), (12.0, 18.0, -6.0), 14),  # the lobby from the sign wall, up to the video wall
    ((-10.0, 5.5, 22.0), (-60.0, 4.0, 8.0), 16),  # through the gates into the bullpen
    ((-66.0, 5.5, -52.0), (-80.0, 4.0, -72.0), 16),  # the security office
    ((-54.0, 5.5, -54.0), (-40.0, 5.0, -66.0), 16),  # the observation room, through the mirror
    ((17.0, 19.5, 46.0), (17.0, 20.0, -6.0), 14),  # the operations deck facing the video wall
    ((-70.0, 19.5, -52.0), (-80.0, 17.0, -72.0), 16),  # the forensics lab
    ((40.0, 19.5, -52.0), (80.0, 18.0, -66.0), 16),  # the archive's aisles
    ((66.0, 19.5, 26.0), (100.0, 10.0, 60.0), 16),  # the director's office and the view
    ((0.0, 19.5, 70.0), (-200.0, -300.0, 500.0), 18),  # down to Kagegaoka from the south glass
    ((47.0, 5.5, -10.0), (30.0, 6.0, -24.0), 14),  # the fire stair through its door
    ((60.0, 5.5, 60.0), (100.0, 6.0, 30.0), 16),  # the lounge in the cut corner
    ((0.0, 90.0, 0.0), (0.0, 0.0, 0.1), 12),  # the floor from above (no roof in the preview)
]

# check_v2's targets for this map: the walk (seconds) from each corner of 38F to the opposite
# corner of 39F, the stairs included. Tighter than Tokyo's (30-45 s): two compact floors, so a
# case's 6 to 12 players keep running into each other.
# Ceiling pools stop at their own floor at export (lightbook.stop_pools; seen in a play test, 2026-11-06).
STOP_POOLS = True
# The pools' soft fill is kept to its room at export (lightbook.fit_fill, the owner's graphics plan, 2026-11-14), and turned
# down in the rooms listed here so a pool keys them: (x0, z0, x1, z1, y0, y1, factor). The sergeant's office: one downlight, a
# desk, the owner's office reference.
FIT_FILL = True
FILL_ROOMS = [
    (-100.0, 53.0, -76.0, 75.0, 0.0, 14.0, 0.4),  # the sergeant's office (tuned live 2026-11-14)
    # Graphics plan phase 11 step 1 (2026-11-29): the other small rooms and the glazed offices, keyed by their one pool.
    # Looked at in the game 2026-12-24: all kept but the observation room's, whose far half was plain black.
    (-58.0, -75.0, -44.0, -48.0, 0.0, 14.0, 0.72, 15.0),  # the observation room (the eighth: how far the fill reaches)
    (-100.0, -75.0, -58.0, -48.0, 0.0, 14.0, 0.6),  # security (glazed, the monitors' spill is its own light)
    (-8.0, -75.0, 24.0, -48.0, 0.0, 14.0, 0.6),  # the copy room (glazed)
    (24.0, -75.0, 50.0, -48.0, 0.0, 14.0, 0.5),  # the lockers (one key now)
    (-100.0, -75.0, -50.0, -48.0, 14.0, 28.0, 0.7),  # 39F forensics (glazed)
    (-50.0, -75.0, -16.0, -48.0, 14.0, 28.0, 0.6),  # 39F lock-up
    (-16.0, -75.0, 30.0, -48.0, 14.0, 28.0, 0.5),  # 39F server room (glazed)
]

CHECKS = {
    "walk": (18.0, 25.0),
    "corners": [[(-96.0, P.L1, -71.0), (84.0, P.L2, 44.0)], [(96.0, P.L1, -71.0), (-96.0, P.L2, 71.0)],
                [(-96.0, P.L1, 71.0), (96.0, P.L2, -71.0)], [(70.0, P.L1, 50.0), (-96.0, P.L2, -71.0)]],
    # (lightbook's rules, 2026-11-01: at most this many lit lamps reach any point at eye height on either floor)
    "lamp_budget": 12,
    "lamp_levels": [P.L1, P.L2],
}


def preview(s):
    """What the game builds itself, for the previews: the station looks, the tip box, the board."""
    cat = catalog.load()
    for st in s_layout(s)["stations"]:
        info = cat.get(st["prop"], {})
        ax, az = info.get("anchor") or (0.0, 0.0)
        dx, dz = fit.turn(st["rot"], -ax, -az)
        s.prop(st["prop"], st["x"] + dx, st["z"] + dz, st["rot"], 1.0, st["y"])


_LAST = {}


def s_layout(s):
    return _LAST.get("layout") or {"stations": []}


L1_POOL_LIFT = 1.4

# Contact darkness (contact.py; the owner's graphics plan, 2026-11-13, phase 4): soft dark under the furniture and along
# the feet of the walls. ON since 2026-11-13 (the owner's yes): it added the ContactDark meshes, Agency v33, so the game
# builds HQ as a grey box until DeathsGambitMaps_Agency.fbx v33 is imported. Set to False and export again to take it
# off (the version goes up again).
CONTACT_DARKNESS = True


def build(s):
    g = city.Ground(s)
    fit.reset()
    shell.build(s, g)
    lower.build(s, g)
    upper.build(s, g)
    shell.flush(s)  # the curtain wall, now that every inner wall is known (a mullion where one meets the glass)
    clutter.build(s)
    tidy.build(s)
    fit.screens(s)
    outside.build(s)
    gameplay.build(s)
    mood.build(s)
    g.finish()
    if CONTACT_DARKNESS:
        from maps import contact

        print(f"  contact darkness: {contact.under_props(s, P.LEVELS)} pieces of furniture, "
              f"{contact.wall_bases(s, P.LEVELS)} walls, {contact.creases(s, (P.CEIL1, P.CEIL2))} creases, "
              f"{contact.corners(s, P.LEVELS, (P.CEIL1, P.CEIL2))} corners")
    # 38F's look (approved in a play test, 2026-11-02) was partly 39F's pools shining down through the slab; since the
    # pools stop at their own floor (lightbook.stop_pools), 38F's own pools make up for it (judged in the bullpen).
    for li in s.lights:
        if li.get("pool") and li["pos"][1] < P.CEIL1:
            li["brightness"] = round(li["brightness"] * L1_POOL_LIFT, 2)
    s.set_bounds(*P.BOUNDS)
    s.checks = CHECKS
    s.far_chunk = (150.0, 1400.0)
    _LAST["layout"] = s.layout
