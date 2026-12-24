"""The courthouse steps of God of the New World told for the Bureau (cinema/shots/win_new_world_bureau.py; rebuilt 2026-12-24: it
was a sunrise over an empty square). A white stone courthouse, its portico of six fluted columns, a broad flight of steps down
from its landing, and from their foot an avenue running dead straight away from it (-z), eight blocks on each side and a tower at
its end. The whole city is blacked out: every window and lamp here is dark glass. What lights up, and when, is the scene's own
(src/client/Presentation/SceneDeaths/WinNewWorldBureau.luau): it lays its lit panes over these by the same sums (`panes`, `LAMPS`:
keep the two in step). The star's mark is the landing's front, in the middle (plan.STEPS), looking down the steps (-z)."""

import os

from maps import kit
from maps.venues.sets import plan as P

OX, OZ = P.STEPS
DROP = 6.0  # the square, below the landing
RISE, RUN, COUNT = 0.6, 1.2, 10  # the flight: from the square up to the landing
HALF = 19.0  # the portico's half width
COLUMNS = (-12.5, -7.5, -2.5, 2.5, 7.5, 12.5)
COL_Z, COL_H = 4.0, 13.0
FRONT = 10.0  # the façade (the doors' wall) behind the columns
# the avenue: rows of blocks from the steps outward, each a street apart; how tall (over the street), left (-x) and right
ROWS = 8
ROW_Z, ROW_STEP, HALF_DEEP = -24.0, 19.0, 7.8
KERB, FRONT_X, WIDE = 8.0, 15.0, 16.0
HIGH = ((22, 26), (27, 23), (25, 31), (33, 28), (30, 36), (38, 34), (35, 41), (44, 39))
FLOOR = 4.6
TOWER_Z, TOWER_W, TOWER_H = -172.0, 22.0, 64.0
FAR = ((-52, -96, 24, 46), (50, -110, 26, 52), (-58, -150, 28, 58), (56, -160, 26, 50))  # x, z, width, height, behind the blocks
LAMPS = [(s * 9.6, ROW_Z - ROW_STEP * i) for i in range(ROWS) for s in (-1, 1)] + [(-5.2, -14.2), (5.2, -14.2)]


def panes():
    """Every window: (row, x, y, z, out, width, height, lit); `out` 0 looks at the avenue, 1 at the steps."""
    out = []
    for i in range(ROWS):
        zc = ROW_Z - ROW_STEP * i
        for k, s in enumerate((-1, 1)):
            h = HIGH[i][k]
            near = HIGH[i - 1][k] - 5 if i else 0
            for j in range(int((h - 6) / FLOOR)):
                y = -DROP + 7.2 + FLOOR * j
                for c in range(4):
                    lit = (i * 7 + c * 13 + j * 5 + k * 3) % 10 < 7
                    out.append((i, s * FRONT_X, y, zc - 5.7 + 3.8 * c, 0, 1.9, 2.8, lit))
                if y + DROP > near:
                    for c in range(3):
                        lit = (i * 3 + c * 7 + j * 11 + k * 5) % 10 < 7
                        out.append((i, s * (FRONT_X + 3.0 + 4.8 * c), y, zc + HALF_DEEP, 1, 2.2, 2.8, lit))
    for j in range(11):
        for c in range(5):
            out.append((8, -8.0 + 4.0 * c, -DROP + 8.0 + 4.8 * j, TOWER_Z + 7.0, 1, 2.2, 3.2, (c * 7 + j * 3) % 10 < 8))
    for x, z, wide, high in FAR:
        for j in range(int((high - 14) / 5.5)):
            for c in range(4):
                out.append((9, x - wide / 2 + wide * (c + 0.5) / 4, -DROP + 14 + 5.5 * j, z + 9.0, 1, 2.6, 3.0, (c * 5 + j * 7) % 10 < 6))
    return out


def dark_lamp(s, x, z, h, y):
    """A cast-iron post and its lantern, out."""
    s.lathe("BlackMetal", (x, y, z), [(0.55, 0), (0.55, 0.35), (0.35, 0.6), (0.24, 1.3), (0.17, 1.6), (0.15, h - 1.3), (0.26, h - 1.1), (0.26, h - 0.9)], 10)
    top = y + h - 0.9
    s.box("WindowDark", (x, top + 0.7, z), (0.66, 1.06, 0.66))
    for dx in (-0.4, 0.4):
        for dz in (-0.4, 0.4):
            s.tube("BlackMetal", (x + dx, top, z + dz), (x + dx * 1.25, top + 1.35, z + dz * 1.25), 0.05, 4)
    s.lathe("BlackMetal", (x, top + 1.3, z), [(0.75, 0), (0.6, 0.15), (0.2, 0.7), (0.06, 1.0)], 8)
    s.cylinder("BlackMetal", (x, top - 0.05, z), 0.5, 0.12, 8)


def avenue(s):
    end = TOWER_Z + 8.0
    kit.floor(s, OX - KERB, OZ + end, OX + KERB, OZ - RUN * COUNT, "AsphaltWet", y=-DROP)
    for side in (-1, 1):
        a, b = sorted((side * KERB, side * 34.0))
        kit.floor(s, OX + a, OZ + end, OX + b, OZ - RUN * COUNT, "PaversWarm", y=-DROP + 0.2)
        s.box("Stone", (OX + side * KERB, -DROP + 0.1, OZ + (end - RUN * COUNT) / 2), (0.5, 0.24, -end - RUN * COUNT))
    for i, pair in enumerate(HIGH):
        zc = OZ + ROW_Z - ROW_STEP * i
        for side, high in zip((-1, 1), pair):
            x = OX + side * (FRONT_X + WIDE / 2)
            mat = ("CityFacade", "FacadeTileGrey", "CityFacadeWarm")[(i * 2 + (side > 0)) % 3]
            s.box(mat, (x, high / 2 - DROP, zc), (WIDE, high, HALF_DEEP * 2), skip=("-y",))
            s.box("Stone", (x, high - DROP + 0.3, zc), (WIDE + 0.9, 0.6, HALF_DEEP * 2 + 0.9))
            s.box("Stone", (x, 4.9 - DROP, zc), (WIDE + 0.5, 0.35, HALF_DEEP * 2 + 0.5))
            # (shops along the street, shut)
            for c in (-1, 0, 1):
                s.box("WindowDark", (OX + side * (FRONT_X - 0.04), 2.4 - DROP, zc + 5.0 * c), (0.1, 3.4, 3.9), skip=("-y", "+x" if side > 0 else "-x"))
    # the tower at the end, its crown
    s.box("FacadeTileGrey", (OX, TOWER_H / 2 - DROP, OZ + TOWER_Z), (TOWER_W, TOWER_H, 14.0), skip=("-y",))
    s.box("Stone", (OX, TOWER_H - DROP + 0.5, OZ + TOWER_Z), (TOWER_W + 1.4, 1.0, 15.4))
    s.box("FacadeTileGrey", (OX, TOWER_H - DROP + 5.0, OZ + TOWER_Z), (13.0, 9.0, 9.0), skip=("-y",))
    s.lathe("Stone", (OX, TOWER_H - DROP + 9.5, OZ + TOWER_Z), [(6.0, 0), (5.0, 2.0), (2.4, 6.0), (0.4, 11.0), (0.1, 16.0)], 8)
    for x, z, wide, high in FAR:
        s.box("CityFacade", (OX + x, high / 2 - DROP, OZ + z), (wide, high, 18.0), skip=("-y",))
    lit = ("WindowLit", "DimWarm", "WindowCool")
    show = bool(os.environ.get("DG_PREVIEW"))
    for n, (row, x, y, z, out, wide, high, on) in enumerate(panes()):
        mat = lit[n % 3] if show and on else "WindowDark"
        if out:
            s.box(mat, (OX + x, y, OZ + z + 0.03), (wide, high, 0.1), skip=("-z", "+y", "-y"))
        else:
            side = 1 if x > 0 else -1
            s.box(mat, (OX + x - side * 0.03, y, OZ + z), (0.1, high, wide), skip=("+x" if side > 0 else "-x", "+y", "-y"))
    for x, z in LAMPS:
        dark_lamp(s, OX + x, OZ + z, 9.0, -DROP + (0.2 if abs(x) > KERB else 0.0))


def build(s):
    # The landing the star stands on and the portico's floor, white marble to the doors.
    kit.floor(s, OX - HALF, OZ, OX + HALF, OZ + FRONT, "MarbleWhite")
    kit.stairs(s, OX, OZ - RUN * COUNT, 180, 2 * HALF - 4.0, RISE, RUN, COUNT, "Stone", base=-DROP)
    # (the cheek blocks either side of the flight, a lamp on each)
    for side in (-1, 1):
        x = OX + side * (HALF - 1.0)
        s.box("Stone", (x, -DROP / 2 + 0.6, OZ - RUN * COUNT / 2), (2.0, DROP + 1.2, RUN * COUNT))
        s.box("MarbleWhite", (x, 0.75, OZ - RUN * COUNT / 2), (2.3, 0.3, RUN * COUNT + 0.3))
        dark_lamp(s, x, OZ - 1.2, 5.0, 0.9)
    avenue(s)
    # The portico: six fluted columns, the entablature across them, the attic over it with its middle raised.
    for x in COLUMNS:
        kit.column_round(s, OX + x, OZ + COL_Z, COL_H, 1.0, "MarbleWhite", trim="Stone", flutes=16, collide=False)
    s.box("Stone", (OX, COL_H + 0.9, OZ + COL_Z + 2.5), (2 * HALF, 1.8, 7.0))  # the architrave and frieze
    s.box("MarbleWhite", (OX, COL_H + 2.05, OZ + COL_Z + 2.4), (2 * HALF + 1.2, 0.5, 7.6))  # the cornice
    s.box("Stone", (OX, COL_H + 3.6, OZ + COL_Z + 3.0), (2 * HALF - 1.0, 2.6, 6.0))  # the attic
    s.box("Stone", (OX, COL_H + 5.6, OZ + COL_Z + 3.0), (14.0, 1.4, 5.0))
    s.box("MarbleWhite", (OX, COL_H + 6.4, OZ + COL_Z + 3.0), (14.6, 0.3, 5.4))
    # The façade behind them: stone, tall bronze doors in the middle, a tall window either side.
    door = {"at": HALF, "w": 5.0, "bottom": 0.0, "top": 10.0, "kind": "door", "frame": "Brass"}
    windows = [{"at": HALF + dx, "w": 3.0, "bottom": 2.0, "top": 10.0, "kind": "window", "frame": "Brass",
                "mullions": "Brass", "cols": 2, "rows": 4, "sill": "Stone", "glass": "WindowDark"}
               for dx in (-10.0, 10.0)]
    kit.wall(s, (OX - HALF, OZ + FRONT), (OX + HALF, OZ + FRONT), COL_H + 1.8, thick=1.2, core="Stone",
             side_s="Stone", side_n="Stone", openings=[door] + windows)
    s.box("Brass", (OX - 1.25, 5.0, OZ + FRONT + 0.2), (2.4, 10.0, 0.25))  # the doors, shut
    s.box("Brass", (OX + 1.25, 5.0, OZ + FRONT + 0.2), (2.4, 10.0, 0.25))
    for side in (-1, 1):  # the portico's end walls
        kit.wall(s, (OX + side * HALF, OZ + 1.6), (OX + side * HALF, OZ + FRONT), COL_H + 1.8, thick=1.4,
                 core="Stone", side_s="Stone", side_n="Stone")
