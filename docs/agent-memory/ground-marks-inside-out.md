---
name: ground-marks-inside-out
description: Vfx.Ground.mark drew nothing anywhere until 2026-12-23 (its frame was mirrored); a mirrored CFrame.fromMatrix hides a part's decals without any error
metadata:
  type: reference
---

`CFrame.fromMatrix(at, x, y, z)` needs `z = x:Cross(y)`. `Ground.mark` passed the opposite, so the pad was inside out: the decal
was there, right place, right transparency, and nobody could see it. Fixed 2026-12-23 with Struck by Lightning. Since then the
scorches and cracks written into the older effects (Fresh/Impact, Fire, Floor, Shine, Recipes, the emotes' stomp) show too.

- Tint marks grey (about 90 to 150): the pictures are dark already, near black gives a hole.
- A thing that is there by every property and still not seen: put a plain copy beside it (no rotation) and take a picture.
- A very thin prop gets a very small picture and bakes blank (the golf putter came out black): give it `exact=True`.
- A library sound's crack may lie a second into the file. Find the loudest moment (`PlaybackLoudness` with `TimePosition`), not the
  first sound over a threshold, and set the pick's `start` just before it.

Related: [[sound-picks]], [[import-surfaces-white]], [[held-props-draw-late]].
