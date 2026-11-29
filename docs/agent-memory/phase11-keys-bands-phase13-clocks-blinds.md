---
name: phase11-keys-bands-phase13-clocks-blinds
description: "2026-11-29 phase 11 finished (one key per small room, dark corridor, dado bands, kitchen hood strips, FILL_ROOMS rows still to tune live) and phase 13's baked items (wall-clock hands and HQ blinds as game-made parts, no vents exist); Maps Agency 45 + Campus 40 to import"
metadata:
  type: project
---

Written without Studio, Blender previews only (`art/export/previews/graphics-2026-11-29/eye_Agency_*`, `eye_Campus_*`). Follows [[bounce-lights-are-the-flat-wash]], [[map-life-phase-13]], [[phase12-part2-tidy-stain-tones]].

**Rule used for "small room".** Nothing in HQ is under 200 studs squared; the rule was applied to rooms up to about 700 studs squared that held two ceiling pools: one stays the key (casts shadows), the other becomes a dead fitting on the room's pattern (`fit.ceiling_lights(..., dead=)`, `fit.panel(on=False)`, `fit.room_tube(on=False)`). Done: HQ lockers, Campus exam headquarters, club locker room, cafeteria kitchen (its panels: one dimmer, one dead).

**Dark corridor.** `corridor_lights` (both HQ floors): the north leg beside the copy room's and the server room's clear glass keeps 1 lit fitting of its 3 lit + 1 dead (west and east legs unchanged). Campus science hall: of its 4 panels only the one at z 84 stays lit; the lab's glass, the green exit sign and the 0.3 fill do the rest. A silhouette still reads along both (previews).

**Bands.** `fit.partition(dado_h=3.5)` (default stays `DADO_H` 2.8: a glazed wall's sill is 3.2, so only solid walls get 3.5): HQ 38F interview hall's two long walls, copy room's east wall (copy side), lockers' south wall (corridor side), the corridor's west wall; 39F corridor's west wall. Campus has none to add: every plaster face already gets cream over a 3.0 dado (`fit.DADO`), the rest is tile or masonry.

**Skipped on purpose.**
- Step 4 (strips under wall cabinets): HQ's copy room has no wall cabinets (its north wall is the curtain glass, the west wall a pigeonhole unit). The Campus kitchen has extractor hoods, so each of its three gets a cool strip under it (2 boxes + a point light, range 7, 0.5) and its panels went down. TO TUNE LIVE.
- Tokyo: its pools are street and arcade pools, not rooms; `fit_fill` there would shrink streets' fill on a guess. Untouched.
- Vents: no vent meshes exist (`kit.vent` has no caller; the water cooler's grille is a prop part), so no puffs.

**FILL_ROOMS factors still to tune live** (first guesses, marked in the code): HQ observation 0.4, security 0.6, copy room 0.6, lockers 0.5, 39F forensics 0.7, lock-up 0.6, server 0.5 (sergeant 0.4 and Campus hall 0.3 were tuned in 2026-11-14); Campus exam HQ 0.4, proctor 0.5, club locker room 0.4, kitchen 0.5, booth 0.5.

**Phase 13, baked items.** Two new Scene primitives and Dressing fields:
- `scene.clock(pos, rot, radius, wall=True)`: `kit.wall_clock` no longer bakes two hand boxes; the game builds Dial + Hour + Minute (SceneBuilder, thinner hands close to the paper face) tagged `LMapWallClock`, and `World/Life/Clocks` turns them: `LifePatterns.clockMinutes(serverNow)` = 22:40 at second 0, a game minute every 10 s (same on every client); still under Reduce motion. The campus tower keeps its own `LMapClock` countdown. Prop clocks (the `WallClock` prop, 4 on 39F, security, observation) are in the Models mesh and still do not move.
- `scene.blind(pos, rot, w, drop)`: HQ's pulled-down roller blinds at the curtain wall (about a fifth of the bays) are cloth parts tagged `LMapBlind`; `World/Life/Blinds` tilts the 14 nearest within 60 studs about their top edge, at most 1.4 degrees, with the wind's gusts (`LifePatterns`).
Both kinds are off in Low graphics (MapLife) and still under Reduce motion.

**Numbers.** Agency 125.20 / 127.66 MP, 110,254 / 112,761 triangles (-438: hands and blinds left the mesh); Campus 160.35 MP (the old 0.07 overrun, unchanged), 163,727 / 166,763 triangles. No budget exception. check_v2 ok on both; find_ghosts lists none of the new work.

**Imports owed.** Maps Agency v45 and Maps Campus v40 (`DeathsGambitMaps_Agency.fbx`, `..._Campus.fbx`; no Models file changed). Script sync: `SceneBuilder`, `LifePatterns`, `MapLife`, `Life/Clocks`, `Life/Blinds`, and the data modules `Scenes/Agency` and `Scenes/Campus` (init, Dressing, Geometry). Until the imports the old scene runs with the old baked hands; once the data is synced but the import is not, the game greyboxes the venue.

**Traps.** The generator writes the versions into `ImportVersions.luau` and `Scenes/<Venue>/init.luau` itself (the digest moved with the meshes), no hand bump needed. A wall-clock dial lies on the paper face, so its hands sit 0.05 and 0.08 in front of it; the tower's 0.18 and 0.3 are for a big dial.
