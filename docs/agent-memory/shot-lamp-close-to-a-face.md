---
name: shot-lamp-close-to-a-face
description: A cutscene lamp level with the front of a face only grazes it and leaves it dark in the game; put it well in front, on the camera's side, at 5 to 6 for dark skin, and tune it live in slow motion (2026-12-23, Accident)
metadata:
  type: reference
---

In the Accident death the face stayed near black through three builds. The lamps stood level with the front of the face, so the light skimmed past it.
What worked for Bot5 (dark skin): a point lamp about 1.5 studs in front of the face and a stud to the camera's side, brightness 5 to 6, range 8. The
Blender still showed the bad ones as fine, so judge a close face light in the game.

**How to tune:** in a play test set `ShotRate` to 0.12 on the LocalPlayer, start a video, kill Bot5, then move the `ShotLamp` part and change its light
every 1.2 s. Six tries fit in the first shot.

Two more from the same scene:
- A cause with its own scene still runs the old clip's effects on the body in the map (`DeathVfx`). A full-screen flash there shows over the scene, on
  every screen. No `Screen.flash` in `DeathVfx`.
- A pick in `SoundPicks` may not go over volume 5 (a spec checks it). Measure `PlaybackLoudness` in a play test and take a louder clip instead.

Related: [[look-at-a-room-without-upload]], [[studio-minimised-no-3d]].
