---
name: effects-one-build
description: Since 2026-12-24 every effect has one build; Pilot flags and FxKit are gone. How to check effects after a code change.
metadata:
  type: project
---

The switches (`Vfx/Pilot`), the losing builds and `Presentation/FxKit` were deleted on 2026-12-24 (plan 16). Older notes that say
"behind `Pilot.on.x`" describe history. A new look: film old and new, put in the better one, never both.

Checking after a change:
- `FxBooth` from a private copy of the client (`game:GetObjects`) plays every entry that is not `whole`. The whole ones fail there
  (`LightingController` was never started in the copy).
- For wins, scene deaths and writing styles put a LocalScript in the playing client's PlayerScripts that requires the real
  `Client.Presentation.WinCinema` or `Client.Debug.FxBooth` and plays what a workspace attribute names. It is gone when play stops.
- `rojo` style syncs that only update leave deleted scripts in the place: remove them there too, only if their source is unchanged.

See [[studio-scene-preview-check]], [[vfx-close-2026-11-26]].
