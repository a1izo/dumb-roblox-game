# Who holds what (the board both teams share)

Two teams work on `main` from two computers: a1izo's coordinator session and negru's coordinator session, each with
its own sub-sessions. This file is how they avoid rebuilding the same thing at the same time, and how they ask the
place keeper for something. Only a coordinator edits it (sub-sessions ask their coordinator).

**How to take a lock:** `git pull`, check the row is free, write your name, time (UTC) and plan in "Held by", commit
this file alone ("Lock: <file> for plan NN"), push. If the push is refused, pull and check again: someone else may have
taken it. **How to release:** clear the row, commit, push, the moment the build is committed and pushed. A lock held
more than 24 hours with no push from its holder may be questioned through the humans, never just taken.

## Shared files

| Shared file | Held by (who, since when, plan) |
|---|---|
| The place (imports, script syncs, saves) | a1izo, 2026-12-25 22:57 UTC: the rest of the owner's sounds, play test, save |
| `art/blend/Animations.blend` (clip builds, `run_anims.py`) |  |
| Scenes venue export (death sets) | |
| Sets venue export (win rooms) | |
| Agency venue export | |
| Campus venue export | |
| Tokyo venue export | |
| `art/blend/Props.blend`, the Agency and Campus prop sets | free |
| Core props export (Ryuk, badge, suits) | |
| Fx props export (effect textures) | |

Smaller shared Luau files (`UI/ShopPanel.luau`, `Shared/Cosmetics.luau`, `Shared/Products.luau`,
`Controllers/EmoteFx/init.luau`, `Debug/DebugPanel.luau`) need no lock: small edits, merge with care.

## Requests to the place keeper

The place keeper (plan 00's session on negru's side) brings merged work into the place: imports and script syncs,
then a play test and a save (never a publish). Anyone may add a line; the keeper marks it done with the place version.

| Asked by | When (UTC) | What (commit on main, files to import, why) | Done (place version, date) |
|---|---|---|---|
| a1izo coordinator | 2026-12-25 | Script sync of this commit, no imports: the notebook in Diavolo's intro, Ryuk's hair, mane and belt on springs, the owner's own songs back on the role cards. | Done: place v860, 2026-12-25 (Tokyo match, Diavolo's intro and the Eyes deal watched, 638 specs 0 failed, saved not published) |
| a1izo coordinator | 2026-12-25 | The headquarters, campus, meeting room and lobby overhaul: Maps Agency 51 (77368811851126), Campus 51 (81012070986113), Meeting 11 (76097479681360) and the script sync of this commit. | Done: place v853, 2026-12-25 (all three maps, the lobby and a meeting played, 636 specs 0 failed), saved, then published 2026-12-25 at the owner's word |
| a1izo coordinator | 2026-12-25 | The last fifteen surfaces on 149 map pieces, the cherry trees' flowers and the boiler shovel's surface, by hand in Edit (no imports, scripts as in 6ac814db). | Done: place v843, 2026-12-25 (all three maps played, 636 specs 0 failed, saved not published) |
| a1izo coordinator | 2026-12-25 | The pin explosion, then the realistic lighting style with its script sync (no imports). | Done: place v821 published 2026-12-25 at the owner's word; v824 (lighting) saved, not published. 636 specs 0 failed |
| a1izo coordinator | 2026-12-25 | Script sync of main at 65c8ec36 and seven maps with the 32 new surfaces: Lobby 57, Meeting 10, Agency 50, Campus 47, Tokyo 52, Sets 42, Scenes 15 (asset ids in docs/agent-memory/texture-overhaul-2026-12.md) | Done: place v820, 2026-12-25 (all three maps played, 634 specs 0 failed, saved not published) |
| a1izo coordinator | 2026-12-24 | Script syncs of main and the imports Models Agency 20 and 21 (90459313798843), Campus 18 (82589204031222) and 19 (83181995053776), Cars 1 to 3 (128896328596604), Shops 1 (137311384274285), Tokyo 26 (106710050901689), Maps Campus 45 and 46 (128593658351092), Maps Agency 49 (98506595584551): the wins, the emotes, the old props, the metro trains, the case openings, the rooms, the effects cleanup. | Done: place v787, v790, v796, v799, v801, v803, v805, v806, 2026-12-24 (saved, not published) |
| a1izo coordinator | 2026-12-23 | Script sync of main at d032b8b3 and the imports Maps Sets v37 (asset 116134629252430) and Models Meeting v21 (asset 98342974359448): Case Closed for the Bureau. | Done: place v770, 2026-12-23 (watched in an HQ match, 632 specs 0 failed, saved not published) |
| a1izo coordinator | 2026-12-23 | Script sync of main at 0d8fe786 and the imports Maps Sets v38 (asset 103197633095972) and Models Meeting v22 (asset 120648061645506): Case Closed for the Coven. | Done: place v774, 2026-12-23 |
| a1izo coordinator | 2026-12-23 | Script sync of main at 18ce116a and the import of Maps Sets v24 (asset 138817864622984): the Accident death and its coin laundry; the clinic's plant off the wall. | Done: place v703, 2026-12-23 (the death watched in an HQ match in its real room, 632 specs 0 failed, saved not published, the old Sets copy deleted) |
| a1izo coordinator | 2026-12-23 | Script sync of main at 6f0532de and the import of Maps Sets v22 (asset 92146818442462): the Disease death and its clinic. | Done: place v701, 2026-12-23 (the death watched in an HQ match in its real room, the other cutscene rooms looked at, 632 specs 0 failed, saved not published, the old Sets copy deleted) |
| a1izo coordinator | 2026-12-23 | Script sync of main at ba61aeb7 and six imports: Models Agency v19 (124160972346987), Models Campus v17 (106871750004481), Maps Agency v46 (134182798421078), Maps Campus v44 (76502531847982), Maps Tokyo v51 A (73683460557619) and B (131097627500370). The new office desk, the Bureau's ending, the placement fixes. | Done: place v699, 2026-12-23 (all three maps looked at in a match, 632 specs 0 failed, saved not published, old copies deleted). Five new props (BureauReception, BustStatue, HallBust, HallBins, HallSignStand) wear their plain picture; their SurfaceAppearances wait in ServerStorage.DG_PackWaiting until Roblox has built the texture packs |
| a1izo coordinator | 2026-12-23 | Script sync of main at cbf6f941 with the four Campus scripts, and the import of Maps Campus v43 (asset 110563474821391): Voted out, Diavolo's ending, Eyes deal, Frozen Where They Stood, Let's dance!, the University kitchen, morgue doors and lights. | Done: place v694, 2026-12-23 (HQ and University matches played, 636 specs 0 failed, saved not published; the map's surfaces are the v41 import's, see import-surfaces-white) |
| a1izo coordinator | 2026-12-22 | Script sync of main at 9acfd4ec, no imports: the arrest, heart attack, God of the New World, The Pin, longer Ace, the new run, Walk It Off; walk emotes give the speed back; tips hide during scenes. | Done: place v688, 2026-12-22 (an HQ match played to a real arrest, 636 specs 0 failed on the code before the last two small fixes, saved not published; the four Campus scripts still wait for the map upload) |
| a1izo coordinator | 2026-12-22 | Script sync of main at 8acde148, no imports: the painted match suit, the emote wheel with eight slots, Tokyo's crowd keeping apart, the Butler's arms. | Done: place v686, 2026-12-22 (Tokyo match played, 636 specs 0 failed, saved not published; the four Campus scripts still wait for the map upload) |
| a1izo coordinator | 2026-12-22 | Script sync of main at 908a543a, no imports: sounds for empty slots (SoundPicks), pictures on the Premium tab, the plain case opening gone, no name tag on cutscene doubles. | Done: place v685, 2026-12-22 (University and HQ matches played, 637 specs 0 failed, saved not published; the four Campus scripts still wait for the map upload) |
| a1izo coordinator | 2026-12-22 | Script sync of the newest main, no imports (takes the place of the 2026-12-02 request below): plans 01, 02, 03, 18, 19. Then a play test and a save. | Done: place v683, 2026-12-22 (University match played, 634 specs 0 failed, saved not published; the four Campus scripts wait for the v42 import) |
| a1izo coordinator | 2026-12-02 | Script sync of main at 84f6cc26, no imports: plan 02's Menacing Pose letters (flag menacingLetters), plan 01's dead-code removals (Fate, MapAction, unused helpers), plan 19's Custom Alias pass removal. Then a play test and a save. | Done: place v683, 2026-12-22 (University match played, 634 specs 0 failed, saved not published; the four Campus scripts wait for the v42 import) |
| negru coordinator (plan 14) | 2026-11-30 | Import Maps Campus v41 (4ebe0b56, asset 139329444683321), sync SceneMaterials, ImportVersions, Scenes/Campus | Done: place v677, 2026-11-30 (Campus match played, 608 specs 0 failed, saved not published) |
