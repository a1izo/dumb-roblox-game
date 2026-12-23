---
name: scene-copies-of-one-player
description: Casting one player into several slots of a shot (ghosts, doubles) works; a bot's copy used to be taken for the bot and hidden (fixed 2026-12-23)
metadata:
  type: project
---

A shot can cast the same userId in several slots (Blackwall gateway's three red copies). Each is a full copy, so recolour
it in `onActor` (see `corrupt` in `SceneDeaths/Blackwall.luau`).

- **Trap, fixed:** a bot's copy keeps the bot tag, so `Characters.byUserId` could return the first copy for the second cast,
  and `Stage:cast` then hid it. The lead was invisible in about half the runs, bots only. Copies now carry `StageCopy`, which `byUserId` skips.
- **Check:** list the models under `workspace.DeathsGambitStage` with their Torso's `LocalTransparencyModifier`. 1 is hidden,
  and a name like `Actor_Actor_Bot5` is a copy of a copy.
- **A light column behind a body** goes 1.8 studs away along the camera's look, or it covers them.
- **Import version numbers** come from the dict in `art/scripts/maps/export.py`, which rewrites `ImportVersions.luau`. Bump it there
  before the export, or the file keeps the old number.
- **After a sync, check that new modules are still in the place** (two were gone once, and the scene played with no picture).

Related: [[new-props-black-at-first]], [[import-surfaces-white]], [[far-camera-jump-black-frames]].
