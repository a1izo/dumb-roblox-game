---
name: black-and-white-over-a-scene
description: Colour effects add up; Saturation -1 on top of a scene's own -0.37 turned yellow stripes blue (2026-12-23, Walrider)
metadata:
  type: reference
---

Every ColorCorrectionEffect in the game adds to the others. A scene's lighting preset (Saturation -0.25) and the shot's
`grade` (-0.12) are already there, so a tint with Saturation -1 goes past grey and the colours come back turned round.
Give the tint only what is missing: -1 minus the preset's and the shot's own.

- A light's reach makes a pale thing stand out in a white room: a spot whose Range ends just past the thing leaves the
  wall behind it dark.
- `ctx:layer()` lies over the black bars, not under them: put full-screen static in a clipped frame from 0.11 to 0.89.
- SoundPicks volumes may go to 5 at most (the test). A quieter clip needs another clip.

Related: [[scene-copies-of-one-player]].
