---
name: texture-overhaul-2026-12
description: 2026-12-24, the owner wants EVERY texture overhauled. What was weak in the 116 map surfaces, the first 32 (approved, in maps/worked.py, exported) and how to make the rest
metadata:
  type: project
---

The owner asked on 2026-12-24 for "a complete overhaul EVERY texture". New looks go to them as a first piece before the rest.

**What was found.** All 116 colour maps in `art/export/textures/maps` were looked at on contact sheets.
- About 40 read as one flat colour: plasters, carpets, painted trims, leather, cloth, paper, ash, black marble. The cause is in
  `scanlib`: `evened` takes the slow light and dark out, `keep=0` and `contrast` under 1 take the rest.
- Brass, Gold, Steel, DarkMetal, BlackMetal and ChainLink all wear `metal_plate_02`, a photo of patched painted plates. Tiled small it
  reads as cracked tiles or marble (see [[campus-steel-reads-as-marble]]).
- MarbleTeal and MarbleWhite read as blocks with no veins.
- Good as they are: bricks, woods, stone, pavers, grass, rugs, tiles, snow, wallpaper.

**The first 32 (approved by the owner 2026-12-24, in the exports, not imported yet).** `art/scripts/maps/worked.py` holds their recipes and
registers them into `scanlib.LIBRARY`; `scanlib.REVISION` is 2. Each keeps the repeat, the pixel sizes and the average colour its surface had
(baked in as numbers), so no megapixels were added and no room's light moves. Exported: Lobby 57, Meeting 10, Agency 50, Campus 47, Tokyo 52,
Sets 42, Scenes 15 (four parts, on this computer only: too big to commit). Seen in Blender, not in Roblox.
`art/scripts/maps/worked_room.py -- TEXTURES_DIR out.png` renders one lit room in any folder of textures.

**To add more.** Write a recipe in `worked.py`, take its old entry out of `scanlib.LIBRARY`, remake just those with
`matlib.make_textures(names, force=True)` (seconds; `--retexture` remakes all 116), raise `scanlib.REVISION`, export every venue without
`--retexture`, one at a time (24 cores but little free memory). Still to make: Concrete, ConcreteDark, LabFloor, LabWall, Linoleum, the vinyls,
Paper, Photo, Rubber, TarpBlue, Vermilion, RedString, BlindSlat, MarbleWhite. Then the props' own textures, which were not judged one by one.

**Traps.**
- Metal bands: a slope over about 0.012 on brushed metal bends every reflection into stripes.
- Marble veins drawn as the outline of a noise cloud close into rings. Draw them as the lines of a slanted, bent wave.
- Compare colours as numbers in linear light. Side by side crops of the old maps drift in hue across the tile.
- Fine grain makes bigger JPEGs. The Lobby has no spare megabytes, so its ground (RealmAsh) is saved at a lower quality (`worked.QUALITY`).
- A recipe's faint relief (`quiet`) is stored at half size and loses strength: the plasters needed 1.9 times the slope to look as approved.
- To prove an export changes only textures: build the venue with `scanlib.REVISION` set back and compare `export.mesh_digest` with the one in
  its `init.luau`. Scenes never matches (its angel's modifiers), which is known.
- `DeathsGambitMaps_Tokyo.fbx` in git was version 48 while the place had 51 (split exports are not committed), so its growth here is older work.
