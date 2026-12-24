---
name: texture-overhaul-2026-12
description: 2026-12-24, the owner wants EVERY texture overhauled. What is weak in the 116 map surfaces, the first piece (32 new recipes in maps/newlook.py, not in the game), and how to carry on once the owner has seen it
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

**The first piece.** `art/scripts/maps/newlook.py` has 32 recipes. Nothing in the maps uses them yet. Each keeps the repeat, the pixel size
and the average colour of the surface it replaces, so no megapixels are added and no room's light moves.
`art/scripts/maps/newlook_room.py -- now|new DIR out.png` renders one lit room either way, in Blender. Neither has been seen in Roblox.

**To carry on after the owner's yes.** Move the approved recipes into `scanlib.LIBRARY`, raise `scanlib.REVISION`, export every venue with
`--retexture`, then import. Still to make: Concrete, ConcreteDark, LabFloor, LabWall, Linoleum, the vinyls, Paper, Photo, Rubber, TarpBlue,
Vermilion, RedString, BlindSlat, MarbleWhite. Then the props' own textures, which were not judged one by one.

**Traps.**
- Metal bands: a slope over about 0.012 on brushed metal bends every reflection into stripes.
- Marble veins drawn as the outline of a noise cloud close into rings. Draw them as the lines of a slanted, bent wave.
- Compare colours as numbers in linear light. Side by side crops of the old maps drift in hue across the tile.
