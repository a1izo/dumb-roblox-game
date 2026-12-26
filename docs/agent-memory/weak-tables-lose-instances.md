---
name: weak-tables-lose-instances
description: A weak table keyed by an Instance forgets it while it is still in the world; it made every map brighter after each meeting until it was plain white (found and fixed 2026-12-26)
metadata:
  type: project
---

Roblox may drop an entry of `setmetatable({}, { __mode = "k" })` keyed by an Instance as soon as no Luau code holds that instance, even
though it is still in the game. Measured in a play test: 270 lamps in, 0 left after 0.1 s, all 270 still on the map.

**What it broke:** `World/LightingController` kept each lamp's built brightness that way. In a meeting or a cutscene the map's lamps were
forgotten, then measured again already brightened, so HQ's bounce lights went 0.64, 1.41, 3.10, 6.83 (times 2.2 a trip) and the
room went white. In the live game from the realistic lighting (v824) to v872 at least.
**How to apply:** keep "as built" values in a strong table and prune what left the game, or in an attribute. A weak table is only
for things that may be forgotten. When a map looks too bright, compare a lamp's Brightness on the server and on the client first.

A trap in the same check: `screen_capture` with a camera position puts the camera back afterwards, and the look follows the
camera, so the light blends toward wherever it stood. For a true picture hold the camera with RenderStepped, wait 5 s, then capture without a position.
