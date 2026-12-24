---
name: import-surfaces-white
description: A freshly imported map draws plain white in the game though every picture is approved (2026-12-23, University v43); give it the old import's SurfaceAppearances before deleting the old one
metadata:
  type: reference
---

After an Open Cloud import Studio packs each SurfaceAppearance's pictures online into a texture pack. University v43
(154 surfaces) drew plain white in Edit and in play, though all pictures were approved.

- **Seen:** 88 packs failed with "429 rate limit". Setting `ColorMap` to "" and back, six surfaces at a time every
  3.5 s, got all 154 packed. They were still white. The packs then failed with "No asset content representation found";
  after closing and opening the place they all loaded, and the map was **still** white. Why is not known.
- **What worked:** the old import's surfaces. The old map's SurfaceAppearance on the new mesh drew properly, the new one
  on the old mesh did not. So: keep the old import (ServerStorage, renamed), clone its SurfaceAppearance of the same
  material (part name without the last `_<number>`) onto every new part, look, then delete the old import. Only right
  when the pictures did not change between the two versions.
- **Is a surface packed?** `SerializationService:SerializeInstancesAsync({s})`, look for `rbxassetid://` after
  `TexturePackContent` in the text. That only says a pack exists, not that it draws: always look with `screen_capture`.
- Keep the old import until the new one has been seen in a match. The version check says "Several imports of the same
  file" while both are there; the newest is used.

- **A new prop has no old surface (2026-12-23, the office desk):** it drew white because its new pack was still 406 "being
  generated" (the curl check in [[stuck-texture-packs]]). `MeshPart.TextureID` = the ColorMap, with no SurfaceAppearance, drew
  at once. The five SurfaceAppearances wait in `ServerStorage.DG_PackWaiting` in holders named `<model>/<prop>`. When all five
  packs answer 401, restart Studio, put each back under its mesh, empty that mesh's TextureID, look, save, delete the folder.
  Packs: 139796578112334 desk, 140553046807601 BustStatue, 102008474019984 HallBust, 78208670929225 HallBins,
  100998086509246 HallSignStand.
- **A view set by script must set `Camera.Focus` too:** lamps are only drawn round the focus, so with CFrame alone a far room
  looks pitch black with every lamp on.
- Sets v22 (2026-12-23): all 97 surfaces cloned from the v20 import, and one new to the venue (VinylLab) from the Campus map: all drew at once.

- Models Meeting v9 (2026-12-23): Camcorder waits there too, as `DeathsGambitModels_Meeting/Camcorder`.
- Models Meeting v8 (2026-12-23): CarKey waits there the same way, as `DeathsGambitModels_Meeting/CarKey`.
- Models Meeting v7 (2026-12-23): its nine new props also went in with TextureID; their SurfaceAppearances wait in the same folder, as
  `DeathsGambitModels_Meeting/<prop>`.

Related: [[imports-by-open-cloud]], [[studio-mcp]].
- Models Meeting v10 (2026-12-23): the five gloves too, as `DeathsGambitModels_Meeting/SnapGlove`, `SnapGloveDone`, `SnapGloveBurnt`, `WarGlove`, `WarGloveDone`.
- Models Meeting v11 (2026-12-23): AngelWeep, AngelTake, AngelWings, AngelGrave too, in the same folder.
- Sets v27 and Models Meeting v13 (2026-12-23): MownGreen and MownFringe wait as `DeathsGambitMaps_Sets/<part>` (TextureID, Material Grass: Plastic shone white against the sun); the golf props and the two course trees as `DeathsGambitModels_Meeting/<prop>`.
- **2026-12-24, place v812: 141 of the 142 waiting surfaces are back on their props** (looked at in a play test, all draw). `DG_PackWaiting`
  holds only `DeathsGambitModels_Meeting/Camcorder`, which still drew white. Saved, not published.
