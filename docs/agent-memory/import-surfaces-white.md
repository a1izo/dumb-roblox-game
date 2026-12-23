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

Related: [[imports-by-open-cloud]], [[studio-mcp]].
