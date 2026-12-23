# Plan 06: deaths 3, the six scenes of our own

Read [RULES.md](RULES.md) and [plan 04](04-deaths-1-category-notes-plain.md) first. **Wait for plan 04's step 2**: the
owner's marks for each death are in plan 04's Log. Plan 05 does the nine from films and games; the two can run at the
same time if they take turns on the shared files.

## The owner's words

"i dont know if the custom deaths have been remade but they still suck"

## The six

Made from nothing on 2026-11-11 (the owner's word of 2026-11-10 on the old custom deaths), not copied from a source,
so **none has a reference file**. That may be why they read weakest: give each a real reference before rebuilding.

| Gallery name | Module (`src/client/Presentation/SceneDeaths/`) |
|---|---|
| A broken heart | `Heart.luau` |
| Frost | `Frost.luau` |
| Lightning | `Lightning.luau` |
| Choked on a potato chip | `Chip.luau` |
| Their time ran out (the clock) | `Clock.luau` |
| Dark (the hallway) | `Dark.luau` |

Actors: `art/scripts/scene_actors.py`; sets: the Blender venue Scenes; the clock's hands, pendulum and wristwatch are
Core props (Core 40). Notes: `clock-scene-2026-11-15`, `scene-death-hits-and-blood`.

## What the owner already asked for (do not lose any of it)

`docs/handoff/list-2026-11-15.md`: no body through the parapet in the broken heart (the letter over the parapet into
the canal), no landing in the desk in the potato chip, the clock remade and "better altogether", more blood where there
is blood. The dark hallway was never judged in its real room (`big-list-2026-11-14`, "Left").

## Steps

1. Read the owner's marks for these six in plan 04's Log. Keep what is marked keep.
2. For each one to redo, find a real reference first: a film or anime scene that does the same death well (a frozen
   death, a lightning strike, a choking, time running out, a heart giving out, something taking a person in the dark).
   Write `art/refs/deaths/<style>.md` with 8+ beats from it, and send the owner the references (one line each) before
   building. Then the loop, as plan 05.
3. Pilot: the one of these six the owner hates most. **Gate: the owner's yes**, then the rest.
4. Move each death's effects off `Vfx/Recipes` onto the new kit, so plan 16 can delete `Recipes`.
5. Commit each death on its own, with its sets export if the set changed (Scenes venue: one at a time with plan 05;
   Core props if the clock's props change).

## Done when

Each of the six is kept as marked or rebuilt and said yes to by the owner from the game; each rebuilt one has a
reference file; no `Recipes` call is left in these six modules.

## Files

The six modules and their parts of `scene_actors.py`, their sets in the Scenes venue, shared helpers in small edits.
Shares the Scenes venue, Animations.blend and the Fx file with plan 05.

## Log

| Date | Who | What |
|---|---|---|
| 2026-12-22 | a1izo coordinator | Frozen Where They Stood, first piece, on `claude/partner-plans`, waits for the owner's yes. They follow footprints in the snow and the prints are their own; hard cut to morning, frozen in the same pose; from above, one ring of prints under their name (14.4 s: the scene ends on the name, the body in the case is not shown after it). Shot `DeathFrost`, notes in `art/refs/cinema/DeathFrost.toml`. Seen in the game from real deaths: a bot, a bot with brown skin, the player themself. Found and fixed on the way, for every death with a scene: the dead player's own screen had "You died" over the scene, and their ghost standing up took the camera away before its end. |
| 2026-12-23 | a1izo coordinator | Frozen Where They Stood: the owner said yes to it from its clip out of the game. On main. |
| 2026-12-23 | a1izo coordinator | A Broken Heart: rebuilt on the owner's standing word (go on without waiting). A table for two at closing time; the waiter brings the other half of their china heart (12.4 s: the scene and the name). Shot `DeathBroken`, room `sets/bistro.py`, props `props_dinner.py`, notes `art/refs/cinema/DeathBroken.toml`. Watched in a match on the owner's own character and on Bot5. In the place, v707, saved, not published. Specs 632 passed, 0 failed. |
| 2026-12-23 | a1izo coordinator | Struck by Lightning: started, nothing built. The staging and how to build it are in `art/refs/deaths/lightning.md`. The old scene is still the one in the place. |
| 2026-12-23 | a1izo coordinator | Struck by Lightning: rebuilt on the owner's standing word. The bishop's round in Caddyshack: the putt of their life stops on the lip, they shake the club at a clear sky, one bolt; black and smoking they cough, go over like a board, and the ball drops (16.4 s). Shot `DeathLightning`, hill `sets/golf.py` (Sets v27), props `props_golf.py` (Meeting models v13), sky `SceneClear`, notes `art/refs/cinema/DeathLightning.toml`. Watched in a match on the owner's own character and on Bot5. Found on the way: `Vfx.Ground.mark` drew nothing anywhere (docs/agent-memory/ground-marks-inside-out.md), so older effects now show the scorches and cracks written into them; those were not looked at one by one. Reduce motion not tried. In the place, v740, saved, not published. Specs 632 passed, 0 failed. |
| 2026-12-23 | a1izo coordinator | Choked on a Potato Chip: rebuilt on the owner's standing word, the Death Note line kept. To the hidden camera they are only eating a chip, so they make it the grandest one ever eaten; it goes down the wrong way, and they need that same camera to notice; the last piece rolls to its lens (18 s). Shot `DeathChip`, room `sets/bedroom.py` (Sets v28), props `props_chip.py` (Meeting models v14), notes `art/refs/deaths/chip.md`. Watched in a match on the owner's own character and on Bot5. Found on the way: after every written death the black bars stayed and the HUD was gone for everyone but the victim (Presenters/Death.luau); fixed, and the meeting's side notes go while a scene plays. Reduce motion not tried. In the place, v747, saved, not published. Specs 632 passed, 0 failed. |
| 2026-12-23 | a1izo coordinator | Their Time Ran Out: rebuilt on the owner's standing word. Harold Lloyd on the clock in Safety Last!: they hang on the hand of the tower clock and hold it one second short of forty, and forget the watch on their own wrist (17.2 s). Shot `DeathClock`, tower `sets/tower.py` (Sets v30), props `props_clock.py` (Meeting models v16), night preset `clock`, notes `art/refs/deaths/clock.md`. Watched in a match on the owner's own character and on Bot5. The sky stays black behind the town. Reduce motion not tried. In the place, v751, saved, not published. Specs 632 passed, 0 failed. |
| 2026-12-23 | a1izo coordinator | Taken by the Dark: rebuilt on the owner's standing word. Lights Out: it is only there when the light is off, so they hold the switch with both hands, and a long black hand politely turns it off for them (19.6 s). Shot `DeathDark`, hall `sets/hallway.py` (Sets v34), props `props_dark.py` (Meeting models v18), `Dark.luau`, 19 sounds measured and levelled. Found on the way: this death empties the body on the server at once, so its scene had an invisible lead; `RagdollService` now notes how each part looked and `Stage.copyOf` gives it back to the copy. Seen in a match on the owner's character and on Bot5 (dark skin) as a bystander, the match went on into the meeting; specs 632 passed. In the place as v757, clip sent, not published. Not tried: Reduce motion. |
