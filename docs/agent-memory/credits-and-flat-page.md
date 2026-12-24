---
name: credits-and-flat-page
description: Where the references are credited and what the credits may say; the camera over the flat battle page; a scene's sounds; recordings stop at 30 s
---

2026-12-24, after fixing sans, A GOD.. and A true patriot.

- **Credits**: `src/shared/Credits.luau`, shown in Settings, Credits. Every work, person or meme a scene, emote or role nods
  to has a row there (the owner's word). A new reference gets its row in the same commit. It says "inspired" and nothing
  about permission; a line a company asks for in writing goes in word for word as the row's `note`.
- **The flat page** (`SceneDeaths/Sans.luau`): the drawn screen and the 3D body behind it move as one. The lens narrows and
  turns by exactly what the page Frame grows and moves, so a cut is a row in `views()`. Put anything drawn on the page
  (`ui`), place it with `onPage(world)`, never `ctx:screen`, and shake with the scene's own `shake`.
- **Playing a clip from its middle**: `ctx:actor(who, at, clip, -11)` skips its first 11 s. No new clip is needed to shorten
  a long wait.
- **`ctx:sound(t, slot, options, till)`** plays a sound in a scene death and stops it when the scene ends.
- Hold the picture back for the first 1.5 s of a scene that starts close: an avatar is not drawn at once.
- Studio's recorder stops at 30 s without saying so: record one scene at a time.
