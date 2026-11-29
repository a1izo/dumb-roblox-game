---
name: crowd-done-test-2026-11-29
description: The Tokyo crowd's done-test run in a play test (2026-11-29): what was seen, the numbers, why "Tokyo's crowd adds nobody" failed (toy graph too short, not a 19-walker crowd) and how to run the same test
metadata:
  type: project
---

Done-test of plan Part B ([[tokyo-crowd-2026-11]]) with the place's scripts at main 8e817825 (C1 to C6 all in).

- **Live crowd size:** `Crowd.record(1)` after `MapService.build` + `Mechanics.adopt` returned 94 records: 90 walkers + 4 clerks, all
  shown. The spec failure "expected 91, got 19" in `Mechanics.spec` was the spec: its toy graph was one 40-stud walk and
  `CrowdSim:seed` leaves out a walker that finds no free place (C3's `_crowded`), so only about 17 of 90 fit. The walk is 600
  studs now (gives 91). Not a regression of the sim. Mechanics.spec is not in the bundle: run it in a play test.
- **Seen (stills in `art/export/previews/crowd-2026-11-29/`, untracked):** groups waiting at the scramble's kerbs in loose
  rows facing the crossing, crossing in the walk phase and spreading, the crossing empty in CARS, a cluster of bodies round a
  player standing in the crossing (that is the player blocking them). Night light makes stills dark.
- **Numbers (server sampler, 5 Hz, ~100 s, lamps from WALK):** pairs closer than 1.2 studs 0.06 to 0.08%, closer than 0.6 0.011%; 0 walkers stepping through someone; people appear and leave about 125 times in 100 s (edge and door trips);
  passes of a slower walker by a faster one with the same heading counted ~180; walkers standing facing a wall (not at a
  spot or a kerb): 0 samples. Watcher (seed 2, 300 s): 410 trips, 0 u-turns, 0% kerb waiters not facing the crossing, 2+
  within 5 studs of the scramble middle 44% of the WALK lamp.
- **Not fixed:** walkers released side by side at a kerb brush at the turn; queues from two walks meeting at one hub stand
  within a stud (C3/C4 notes). Both need slots at the kerb, not a patch.
- **Method traps:** the machine has no `python` on PATH: run `bundle.py` with Blender's python
  (`C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe`) with `rojo` on PATH. In play the Edit
  datamodel is not available: start the play test only after the bundle runs. `screen_capture` takes `camera_position` and
  `look_at_position`: the game's camera ignores a Scriptable camera set from a Client call. The game's own client
  `World/Crowd` DID draw bodies here after cloning and `init()`ing a copy beside it (31 humanoids), so use the clone.
  A play test needs `ShowWindow(h, 4)` for real 3D, back to 7 afterwards.

