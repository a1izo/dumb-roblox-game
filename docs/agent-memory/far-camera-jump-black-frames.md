---
name: far-camera-jump-black-frames
description: After a far camera jump the engine draws about 68 black frames while it rebuilds its light: hide it behind black
metadata:
  type: project
---

Measured 2026-12-22: cutting the camera to a set hundreds of studs away gives about 68 frames of black or grey before the
place is lit.

**How to apply:** cut behind a black screen and wait (`CameraDirector.warm`, `Config.SCENE_LEAD` 1.6 s, `Cinema.comeHome`).
A test session that ran many client reloads can stay black for 4 s or blow out its colours: restart the play test before
you call it a bug.
