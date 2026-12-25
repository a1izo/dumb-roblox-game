---
name: realistic-lighting-2026-12-25
description: The place was on the flat lighting style (Soft) all along; it is Realistic now, every place has its own numbers for it, and the cutscene sets stand all the time
metadata:
  type: project
---

**What was wrong.** `Lighting.LightingStyle` in the place was `Soft`: no reflections, no real pools, no grain on a surface. Every light level
in `LightingPresets` had been tuned under it. It is `Realistic` now (place v824, set in the project file too).

**What to know before touching a light**
- A script can read `LightingStyle` but not write it. It is a setting of the place.
- Roblox draws the realistic style only from quality level 15 (saved graphics 8 of 10). Under that it draws the flat one, and those players must
  get the old numbers or everything blows out. So the presets keep the old numbers, and `real` on a preset holds what changes under the
  realistic style. `LightingPresets.realness` says how much of it a client gets; Automatic hides its level, so it gets a mix.
- The same lamp reads about half as bright under Realistic. Defaults are in `LightingPresets.REAL`. Places that differ have their own:
  the campus grounds (snow throws the light back, so far less), the lobby (`realm`, mostly fill), the meeting room, and the scene deaths
  (`staged`, much less than a map; `ironMan` and `clock` less again).
- To tune: a test copy of the client with a dial that writes `real` numbers and calls `LightingController.setDebugMood(nil)`, filmed in play.

**The cutscene sets stand all the time.** `MapService` builds them once as `workspace.LGameSets`. They used to come with a case's map, so a
death or win tried in the lobby's shop played on no ground and in no room.

**Speed:** 16.7 ms in the middle, 19.1 ms at the 95th on the owner's computer in HQ, the same as before.

Related: [[lighting-rework-2026-11]], [[shadow-lamps-ceiling-clearance]], [[low-quality-variant-phase-15]]
