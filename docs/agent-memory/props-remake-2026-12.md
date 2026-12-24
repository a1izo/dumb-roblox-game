---
name: props-remake-2026-12
description: How the old props were remade in the owner's quality pass (December 2026), the quick look, the bake traps, and what is still old
metadata:
  type: project
---

The owner, 2026-12-23: "look at all props and old 3d assets that are being used and make them better quality they feel very
low polished". Standing word: put it in and go on, no gate for each piece.

- Where: `props_bureau.py` (office), `props_cars.py`, `props_tokyo_machines.py`, `props_tokyo_stock.py`,
  `props_campus_remade.py`, on the helpers of `buildkit.py`. A remade prop keeps its old key, box and pivot
  (`FIT_TO_KEPT` for the cars), so no map moves.
- Look before you bake: `blender -b --factory-startup --python art/scripts/look_props.py -- out.png KEY KEY` renders the
  unbaked shapes in 10 to 20 seconds, several side by side. A bake takes about 25 seconds a prop (`run_props.py -- KEY
  --preview`), and only one process at a time may write Props.blend.
- Sheet steel is the scan kind "brushed" in modelkit (`buildkit.steel`): "steel" came out blotchy like concrete.
- Snow on something: `snow_on(..., tuck=True, least=60)` sinks its edge into the body and drops the crumbs; without it the
  snow stood off the cars like torn paper.
- Snow on a parked car: `drift` in props_mapown2 (a pillow per roof and lid, rounded shoulder, edge sunk into the panel). The campus
  map also had its own flat snow boards over the old cars; they are gone (Maps Campus 45).
- `run_maps.py -- Agency --export` is case sensitive: a wrong name exports EVERY venue. Check `git status` afterwards.
- A white or steel prop that is bleached in a room: look at the lamps over it first (the lifts had three at brightness 19).
- Do not stylua `src/server/Maps/Scenes`: the exporter's own layout is what is committed.
- Prop files are uploaded whole and Roblox takes 20 MB: Tokyo's was full, so the cars of both street maps are the set
  "Cars" (DeathsGambitModels_Cars) and Tokyo's remade machines and shop stock are the set "Shops". The Meeting set is full too.
  A new set needs: `VENUE_SETS` in build_props.py, `VERSION` in maps/export.py, `SETS` in Scenes.spec.luau, budget.py. Moving a
  prop between sets needs no new bake: change its "set" property in Props.blend, then export both sets.
- The metro (TrainHead, TrainMiddle, TrainCarOpen, TrainDoorLeaf) is `props_train.py`, in the set "Cars": its windows are openings with a lit pane behind.
- Roblox takes 20,000 triangles a mesh. Look at the "tris" of every remade prop before exporting: the first cars had 24,000 to
  33,000. Words were the cheapest cut (`Build(letters=0.0)`: only their fronts), then tyres and round corners. Aim for 18,500.
- Order of imports in props.py matters: props_mapown2 reads other builders' lights when it is imported.

Related: [[imports-by-open-cloud]], [[import-surfaces-white]], [[props-blend-can-be-stale]].
