---
name: new-map-materials-and-pivots
description: What broke while importing the clock tower (2026-12-23) - brand-new map materials, spinning props, numbers on signs, bright milk glass
metadata:
  type: project
---

- **A brand-new map material has no old mesh to copy its look from.** The import swap copies Material and Color from
  the old mesh of the same material; for a new Neon one (DialGlow, DimLamp) set both by hand after the swap.
- **A prop that turns is re-centred on its bounding box**, not on the origin its builder used. For a clock hand the
  arbor's offset from the box's middle has to be put back by hand.
- **A sign's letters wear the game's handwriting** whatever font it asks for. Real printed numbers have to be cut as
  mesh from a font (`figure` in `sets/tower.py`).
- **Neon that fills the frame** goes to pure white with a little bloom, and a warm colour a bit too strong turns the
  whole thing yellow. (166, 150, 120) reads as lamp-lit milk glass.
- **Stop, then start a play test in two separate steps**: started right after a stop it silently stays in Edit mode.
