---
name: cutscene-sweep
description: 2026-12-24, how to play every cutscene, writing style and effect in Studio and get a list of crashes, sounds and effects for each (docs/handoff/harness/Sweep.client.luau); what the first run found; scripts/check_calls.py
metadata:
  type: reference
---

`docs/handoff/harness/Sweep.client.luau` plays the booth's whole catalogue and writes down, for each entry, its length, every sound with
its time, the emitters made and the errors. Its header says how to drive it. Scenes take about 7 minutes, the other 150 about 5.

**How it gets in without touching the place.** Build Shared, Server, Client and Sweep with a small rojo project to
`<Studio version>/content/dgxN.rbxm`, press play, then from execute_luau load it with `game:GetObjects("rbxasset://dgxN.rbxm")` in the Server and
in the Client, put it in place of the running code (clear LGame*, LBotCharacter, DeathsGambit* first). Stop, delete the file. Calls to
execute_luau on the Client while a cutscene runs reset the camera: make one call that waits.

**First run (25 scenes, 6 writing styles, 150 effects).**
- The pin win (both sides) crashed at its explosion and ended 4 s early: a cleanup had deleted `Fresh.Win.wave`. Restored.
  `python scripts/check_calls.py` finds calls to functions that are gone. Run it after deleting code.
- "This is... requiem" had no sound at all, the pin and A New World had 4 or 5. Sounds added from the picks there are.
- Many cutscenes log "No asset content representation found" for plain TextureIDs of props: those props' surfaces sat in
  `ServerStorage.DG_PackWaiting`. Put back in v812; the sweep has not been run again since.

`WinCuts` sound cues take `volume` and `pitch` (shares of the slot's own). An emote played for only 1 s shows 0 emitters when its
effect comes later: not a fault.
