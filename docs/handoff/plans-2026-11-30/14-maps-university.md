# Plan 14: the University map, bugged props and a darker floor

Read [RULES.md](RULES.md) first. Plan 15 waits for this one (both export the University). Best started after plan 00
has brought the place up to date, so you look at the current map.

## The owner's words

"there are some university map assets that are bugged and need revamped", and "yes" to a darker polished University
floor.

## What is there now

- The University (`UniversityCampus`, venue Campus): `art/scripts/maps/venues/campus/`, the map file
  `DeathsGambitMaps_Campus.fbx` (Maps Campus 40 in the repo) and its props `DeathsGambitModels_Campus` (Models Campus 16;
  own furniture, `own-furniture-2026-11`, `art/scripts/maps/ownprops.py`).
- Budget: Campus is 0.07 megapixels over its texture line; the owner accepted that (2026-11-30). 163,787 of 166,763
  triangles used (the line, not Roblox's limit; a single mesh must stay under 20,000).
- **The owner named no asset.** Nothing in the notes lists a bugged University prop, so the first job is to find them.
- The floor: one terrazzo mesh for the whole campus (`Map_Campus_Terrazzo_1`). The live test of 2026-11-14
  (`graphics-and-crowd-plan-2026-11-13.md`, Phase 10 result): the mesh colour at 105, 110, 120 with roughness 0.18
  read as a polished corridor and caught the red of the exit sign best.

## Steps

1. Ask the owner for screenshots or names of the bugged assets. Meanwhile find them yourself: walk every room and the
   grounds in the place (a play test or the Debug map preview), run `find_ghosts.py` and `check_v2.py Campus` and read
   their finds, and look for props floating or sunk, stretched or missing textures, props facing a wall, flickering
   overlaps (z-fighting), see-through faces, props through walls, grey boxes, things you walk into that are not drawn.
   A list with a still of each. **Gate 1: the owner confirms the list and adds theirs.**
2. Remake each bugged prop to the own-furniture standard (semi-real, its own model, footprint rules), or fix its
   placement if only the placement is wrong.
3. The darker polished floor: set the terrazzo's colour and roughness in the export (`art/scripts/maps/scanlib.py` /
   the Campus materials; a `--retexture` export if the maps change). Then measure the rooms (`room_light.py`): a darker
   floor makes rooms darker, so check none goes too dark (`lighting-sweep-2026-11`).
4. Export Campus, `check_v2` ok, `budget.py`, Blender previews; the place keeper imports it (plan 00's route).
5. Before and after stills from the place of every fixed prop and of the floor in the science hall and a corridor.
   **Gate 2: the owner's yes.**

## Done when

Every asset on the agreed list is fixed and seen in the game; the floor is the darker polished one; `check_v2` ok; the
import is in the place; the owner said yes.

## Files

`art/scripts/maps/venues/campus/`, `ownprops.py` (Campus models), `scanlib.py` (the terrazzo only), the Campus exports.
Shares the Campus venue and `art/scripts/maps` with plan 15 (15 starts after this is merged).

## Log

| Date | Who | What |
|---|---|---|
| 2026-11-30 | p14 | Offline: check_v2 Campus ok, find_ghosts and the prop sheet show no bugged prop (only 8 small stretched Stone faces on a roof edge, see side-session notes plan14-campus-finds.md). Play-test walk of library, science hall, foyer, classroom: nothing bugged seen; exam hall, cafeteria, club, grounds, vehicles, clock tower not yet seen. Owner has not named the props (gate 1 open). Floor built: Campus-only TerrazzoPolished (105/110/120, rough 0.18), Maps Campus 41, budget unchanged. Not yet seen in the game: needs the v41 import and a script sync. |
| 2026-12-22 | a1izo coordinator | Walked every room and the grounds in the game. Bugged: the canteen kitchen (plain black boxes as cookers, pots and hoods that read as marble) and the morgue fridge (same marble). Both used the scanned Steel, a scratched plate. Rebuilt with PipeSteel: cookers with ovens, knobs and grates, stock pots, woks, a rice cooker, canopied hoods; steel morgue doors. Maps Campus v42, check_v2 ok, 166,399 of 166,763 triangles, no new textures. Seen only in Blender: the game needs the import. Science hall, club lockers and the microfilm room are very dark; left for plan 15. Waits for the owner's yes. |
| 2026-12-23 | a1izo coordinator | Maps Campus v43 imported and seen in a University match: kitchen, morgue doors, forensic lab, science hall, lockers, microfilm room, exam hall, foyer, library, avenue. It first drew plain white; the old import's surfaces fixed it. Place v694, saved, not published. |
