---
name: shot-lamp-close-to-a-face
description: A cutscene's "spot" lamp about 2 studs from a face left it black in the game while the Blender still looked fine; use a "point" lamp for a face lit by something right in front of it (2026-12-23, Accident)
metadata:
  type: reference
---

In the Accident death a spot (brightness 6, 96 degrees, no shadows) 2 studs in front of the face did nothing in the game, on two builds. In the same scene
a point lamp at brightness 2.2 lit the face at the flap well. Blender's still showed both as fine, so judge a close face light in the game, with Bot5.

Also: a pick in `SoundPicks` may not go over volume 5 (a spec checks it). Measure `PlaybackLoudness` of a few clips in a play test and take a louder one.

Related: [[look-at-a-room-without-upload]], [[studio-minimised-no-3d]].
