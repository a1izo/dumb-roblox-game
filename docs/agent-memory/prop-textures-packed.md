---
name: prop-textures-packed
description: Props' maps are packed tight since 2026-12-23; before, a prop of many parts got a fifth of its texture
type: project
---

`modelkit.unwrap` left a gap of a fiftieth of the map round every island, so a prop of hundreds of parts (the case stations,
bookshelves) used a fifth of its texture and thin metal and lettering baked black. `texels=` now packs the islands
`ISLAND_GAP` texels apart. It only reaches a prop when that prop is rebuilt. Side by side it is a big gain for props of many
parts and a small one for plain steel furniture: what makes those look cheap is their plain shape, so remake them.
Rounded edges on keyboard keys cost 20,000 triangles on one desk: clear the bevel of anything a few pixels big.
