# Plan 05: deaths 2, the nine scenes from films and games

Read [RULES.md](RULES.md) and [plan 04](04-deaths-1-category-notes-plain.md) first. **Wait for plan 04's step 2**: the
owner's marks (keep / fix / redo) for each death are in plan 04's Log. Plan 06 does the other six; the two can run at
the same time if they take turns on the shared files.

## The owner's words

"i dont know if the custom deaths have been remade but they still suck"

## The nine

| Gallery name | Module (`src/client/Presentation/SceneDeaths/`) | Reference notes |
|---|---|---|
| This is... requiem | `Requiem.luau` | `art/refs/deaths/` |
| Blackwall | `Blackwall.luau` | same |
| A GOD.. (Devourer of Gods) | `God.luau` | the owner's spec, no watched clip |
| and I.. am.. (Iron Man) | `IronMan.luau` | the owner's spec, no watched clip |
| Let's dance! (Sam) | `Sam.luau` | same folder |
| Walrider | `Walrider.luau` | same |
| heh, didja really think- (sans) | `Sans.luau` (uses `DeathScreen`) | same |
| A true patriot | `Patriot.luau` (ends in the grave and the saluter) | same |
| Selection | `Selection.luau` | same |

Actors: `art/scripts/scene_actors.py`. Sets: the Blender venue Scenes (`scene-death-sets`). Shared helpers:
`SceneDeaths/init.luau`, `Cast.luau`, `Costumes.luau`, `Sets.luau`, `Splat.luau` (blood).

## What the owner already asked for (do not lose any of it)

`docs/handoff/big-list-2026-11-14.md` items 4 to 10 and `docs/handoff/list-2026-11-15.md`: requiem's slower turns,
Giorno's face and the opening lines; Iron Man's visible core, better falls and the warlord kneeling (never a split:
`r6-one-knee`); Snake's real face, his hat and hair (`list-2026-11-16` item 2); God with no map in the distance and
shake; Sam's sky, the two hits only before the kanji, sparks, blood, the blade-lock opening and better sword trails;
sans' box clear of the body and a better wound; Walrider's doors a second late, nobody standing over the body, a fade to
black and better blood. Faces come from the marketplace, not drawn (2026-11-14). Scene deaths are copied one for one
from their source.

## Steps

1. Read the owner's marks for these nine in plan 04's Log. Keep what is marked keep.
2. For each marked "redo from nothing": watch the source frame by frame and write 8+ beats into its reference file,
   then the loop (key poses, shoot, time, light, effects on the 3 to 6 strongest beats, sound list, checks, watch in the
   game). For each marked "fix": fix exactly what the owner wrote, then watch it again in the game.
3. Pilot: the one of these nine the owner hates most. **Gate: the owner's yes**, then the rest.
4. Move each death's effects off the old `Vfx/Recipes` onto the new kit (`Fresh`, `Moment`, `Palette`). On 2026-11-26
   fifteen `Recipes` calls sat in the scene death modules with no flag; plan 16 can only delete `Recipes` once none is
   left. Same for `DeathScreen` (used by Sans): keep it only if the rebuild uses it.
5. Commit each death on its own, with its sets export if the set changed (the Scenes venue: one at a time with plan 06).

## Done when

Each of the nine is either kept as marked or rebuilt and said yes to by the owner from the game; no `Recipes` call is
left in these nine modules; the gallery plays all nine with no errors.

## Files

The nine modules above and their parts of `scene_actors.py`, the Scenes venue's sets for them, `Cast`/`Costumes`/`Splat`
(small edits). Shares the Scenes venue, Animations.blend and the Fx file with plan 06.

## Log

| Date | Who | What |
|---|---|---|
| 2026-12-22 | a1izo coordinator | Let's dance!, first piece, on `claude/partner-plans`, waits for the owner's yes. A duel at sunset after the end of the Jetstream Sam fight in Metal Gear Rising: blades locked, two hits, blue slow motion with the sign for a cut, the cut, "Play time's over.", run through, one knee under a pale gold sky with the name beside them (16.4 s). Shot `DeathSam`, notes in `art/refs/cinema/DeathSam.toml`, fighters posed by the new `art/scripts/cinema/duel.py`. Seen in the game from real deaths: a bot with brown skin and the player themself. Specs 636 passed, 0 failed. |
| 2026-12-23 | a1izo coordinator | Let's dance!: the owner said yes to it from its clip out of the game. On main. |
| 2026-12-23 | a1izo coordinator | Blackwall gateway: rebuilt on the owner's standing word (go on without waiting). In a car park they press their car key and something else unlocks: a hacker's scan puts the gateway's sign over them, the lights go out row by row, and three red copies of themself walk in. They drop, and the key lands in front of the lens. 14.6 s, shot `DeathGate`, new prop CarKey (Models Meeting v8). Watched as the owner's character and as Bot5. Specs 632 passed, 0 failed. In the place, v715, clip sent. Found on the way: a second copy of the same bot hid the first (fixed in `Characters`/`Stage`), and all scene deaths now hold black 0.5 s, not 0.3, before the set shows. The key wears its plain picture until its finer surface is ready. |
| 2026-12-23 | a1izo coordinator | Walrider: rebuilt on the same word. Somebody searches a dark lab with a camcorder; the thing hunting them is only there in its night vision. Lowered, the doorway is empty; raised again, it is at the lens. Lifted off the floor by nothing, and the dropped camcorder films the rest from the floor until its battery dies. 15 s, shot `DeathFilm`, new prop Camcorder (Models Meeting v9), twelve new sounds. Watched as the owner's character and as Bot5. Specs 632 passed, 0 failed. In the place, v719, clip sent. Not checked in the game: Reduce motion (static and tears are off there by the code). The camcorder wears its plain picture until its finer surface is ready. |
| 2026-12-23 | a1izo coordinator | and I.. am..: rebuilt, and kept as the reference it is (the owner: "it has no point if you dont make it as refrence"). The warlord snaps and nothing happens; he turns his glove, six empty holes; the stones light one after another on the other hand. The snap, white; his army goes to ash, the furthest first, he gets down on one knee and goes last; ash like snow, and the light in the chest goes out. 18.2 s, shot `DeathSnap`, five new glove props with real fingers (Models Meeting v10, asset 72872017016853), ten new sounds. A shot can now have a body bigger than a player's (`scale=`), and the pictures of held props are made ready during the book. Watched as the owner's character and as Bot5. Specs 632 passed, 0 failed. In the place, v727, not published, clip sent. Not checked in the game: Reduce motion (no flash, no rings by the code). The gloves wear their plain picture until Roblox has built the packs. |
| 2026-12-23 | a1izo coordinator | Dead by selection: rebuilt from the owner's chart, phone, night sky and stone angel. Alone in a foggy cemetery they look at the chart (no arrow reaches them), then up at the stars in contempt; when they look down the angel is gone from her grave and the phone says "It's a match!, 2 studs away". A blink, her hands are on their shoulders, and both stand on the grave as stone with their name on the plate. 19 s, shot `DeathSelection`, four new props (Models Meeting v11, asset 135411938844674). Watched as the owner's character and as Bot5. Specs 632 passed, 0 failed. In the place, v735, not published, clip sent. Not checked in the game: Reduce motion. The angel wears her plain picture until her finer surface is ready. |
| 2026-12-23 | a1izo coordinator | The owner: "Skip to the wins". The four left (sans, A GOD.. IS NOT..., This is... requiem, A true patriot) stay as they are; nothing in them was touched. |
| 2026-12-24 | a1izo coordinator | Three of the four to fix are fixed, on the owner's word, with the characters as they were (no new model, no new acting). **sans**: 19 s, it was 30; the long sleep cut by 11 s; the battle screen and the body are one page with a camera over it (nine cuts); the dodge leaves an afterimage; the hit is a black beat, then the cut across the chest; sounds. **A GOD..**: each link is torn off whole, turns over and then bursts, one at a time at first and then faster; the last line of the chat is cut off; no still white; sounds. **A true patriot**: 23 s, it was 25; up from behind the stone, the name, the head, the salute going up, from the side, the face and a tear, up and away over the rows; the camera keeps off the saluting arm's side; sounds. Watched all three in the game's own client, and sans as a real death in a Campus match: no errors, specs 632 passed. The sounds were measured, not listened to. This is... requiem stays as it is. |
