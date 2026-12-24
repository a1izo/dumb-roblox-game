# Plan 07: the win cutscenes

Read [RULES.md](RULES.md) first. One person for the whole plan (all eight share one clip file and one data file).

## The owner's words

"the winning animations all need revamps"

## What is there now

- Eight win cutscenes, sold in the shop in a Bureau group and a Coven group (`shop-wins-by-side`). Cut keys in
  `src/shared/Cinema/WinCuts.luau`: `finalPage`, `finalPageBureau`, `newWorld`, `newWorldBureau`, `caseClosed`,
  `caseClosedCoven`, `checkmate`, `checkmateCoven` (four scenes, each with a version for the other side).
- The star's acting: `art/scripts/emotes/wins.py` (clips in Animations.blend, Part 10). Cameras, lights, events and
  sounds are data in `WinCuts.luau`; `src/client/Presentation/WinCinema.luau` plays them. Rooms: the Blender venue
  Sets. Reference notes: `art/refs/cinema/Win<Name>.toml`.
- History: re-acted 2026-11-15, redone through the workflow 2026-11-24 (`win-cutscenes-redo-2026-11-24`: cameras that
  frame the actor, key and rim lights, six clips re-acted, every motion check passing), effects on the new kit and
  three cameras fixed 2026-11-26 (`vfx-rollout-4h`). The owner still wants all eight revamped. **The old rule ("one
  actor, one escalating action, an ending held 1.5 s") was met and was not enough.**
- `WinCinema.luau` still calls the old `FxKit` with no flag in the stamp act and the king's burst (`FxKit.shape`,
  `FxKit.light`): plan 16 needs those gone.

## Steps

1. Watch all eight in the place (Debug gallery, Win cutscenes group; button positions in `vfx-rollout-4h`). Stills
   at key moments or a short video each.
2. Ask the owner what is wrong with them, with the stills in front of them: too short, too plain, too lonely (one
   actor), the rooms, the acting, the effects, the endings? And what a win should feel like: name a game or a show
   whose victory moments they love. Write their answer at the top of this plan's Log. **Gate 1: the brief.**
3. Pilot: one scene in both its versions (pick the one the owner likes least). Rebuild it to the brief through the
   loop (reference watched frame by frame, key poses, cameras, light, effects on the strongest beats, sounds, checks,
   a watch in the game). **Gate 2: the owner's yes from the game.**
4. The other three scenes, both versions each.
5. Take `WinCinema`'s unflagged `FxKit` and `Recipes` calls onto the new kit. Settle the win fx flags in
   `Vfx/Pilot.luau` that the rebuild replaces (delete what no cut uses).
6. If a cut's length changes, check the match's Reveal timing (`Config` phase lengths, `RoundService`) still fits.

## Commit recipe

`run_anims.py -- --add <the win clips>` re-exports every clip in the blend: take only the `win...` blocks into
`Part10.luau` and restore the other parts (the 2026-11-24 note says exactly how). Animations.blend is shared: take
your turn. Previews: `review_win.py -- <cut keys> --size=640 --room --build --every=0.5` (local, gitignored).

## Done when

All eight said yes to by the owner from the game; no `FxKit` call left in `WinCinema.luau`; the shop's Preview plays
each with no errors.

## Files

`art/scripts/emotes/wins.py`, `WinCuts.luau`, `WinCinema.luau`, `art/refs/cinema/Win*.toml`, the Sets venue's win
rooms. Shares Animations.blend, the Sets venue and the Fx file.

## Log

| Date | Who | What |
|---|---|---|
| 2026-12-22 | a1izo coordinator | All eight watched in the game. Wrong today: nearly black and white, the star alone, the room lost in darkness, the first second a silhouette, the same slow push in each. checkmateCoven has an empty frame at 4.1 s and a flat pink one at 5.4 s. Waits for the owner's word on which one to pilot. |
- 2026-12-22 (a1izo): the owner's yes to God of the New World (rebuilt) and The Pin (new, Condemned, 1200 Real, with a blue-night Bureau version). Seen in the game, The Pin also in a real win. The win banner covers the middle of every win scene: to fix with the Outros (plan 09).
| 2026-12-23 | a1izo coordinator | The Final Page: rebuilt as a scene with other people in it. The door is being broken down, there is one line left in the book, and they write "Everyone at the door". Three agents come in over the door, stop an inch away and drop. 16.4 s, shot `WinFinalPage`, a new study, four new props (Sets v35, Models Meeting v19). A win can now be a scene like the shop deaths (`scene` in WinCuts). Watched in real matches as the owner's character. Specs 632 passed, 0 failed. In the place, v762, not published, clip sent. Found on the way and fixed: the opening eye held for up to 45 s because downloads went one group after another (now about 5 to 9 s), a hung download could hold the match loading screen for good, and scenes opened with black props (every scene's props are now drawn once behind the match loading screen, on computers). Not checked in the game: Bot5 in the lead (bots wear no win), Reduce motion, a phone. |
| 2026-12-23 | a1izo coordinator | The Final Page, the Bureau's side: rebuilt. A boiler room; the Manual knocks, opens and writes the winner's own name by itself; it goes into the furnace and burns one letter short; they shut the boiler's mouth with a heel. 17.9 s, shot `WinFinalBureau`, new room (sets/boiler.py), five new props (Sets v36, Models Meeting v20). ShotPlayer has `onHeld`. Watched four times in real matches as the owner's character, after the Bureau's own ending. Specs 632 passed, 0 failed. In the place, v767, not published, clip sent. Not checked: Bot5 in the lead, Reduce motion, a phone. FurnaceCoals and FurnaceDoor had a texture still being processed on the first run. |
- 2026-12-23: Case Closed for the Bureau rebuilt (v770; Sets v37 asset 116134629252430, Meeting v21 asset 98342974359448). One red string leaves the board, goes round the office and ends in a bow at the wrist of whoever has been holding the lamp: the match's own Diavolo (`WinCuts.pair`, `Options.other`). New props: CaseBoard, CasePhoto, StringPhoto1 to 3, CaseLantern. Watched in an HQ match as Ace, 632 specs passed. Not seen: Reduce motion, a phone, the shop's preview.
- 2026-12-23: Case Closed for the Coven rebuilt (v774; Sets v38 asset 103197633095972, Meeting v22 asset 120648061645506). Every string on the board leads to one photo and it is theirs; they swap it for the match's own Ace and hold the door while the whole office runs out. The photos carry the players' Roblox head shots and names (a shadow for a bot). The office has a real double door and a corridor now. Also fixed: the photo in the Bureau's version was sunk into the cork. Watched in an HQ match as Diavolo, start to finish; specs 632 passed. Not checked: Reduce motion, a phone, the shop's preview, the photo with a real second player. Next: checkmate.
- 2026-12-24: Checkmate for the Bureau rebuilt (v779; Sets v39 asset 96172481491085, the new pack Scenes v1 asset 104238479370973). Every piece they move on the little board moves a giant one in the dark; the opponent is the match's own Diavolo, and the last knight lands behind their chair. Watched five times in HQ matches as Ace. Found on the way and fixed: the little king fell through its own pawn (it bows the other way now); a win's props were black for up to a second (a win has 2.7 s of black now, `Config.WIN_LEAD`); only the first 88 of the scenes' 91 props were drawn behind the loading screen. Specs 632 passed. Not checked: Reduce motion, a phone, the shop's preview, a second real player as the opponent.
- 2026-12-24: Checkmate for the Coven rebuilt (v784; Sets v40 asset 120456050283249, Scenes v2 asset 87771078760091). A hotel roof in the rain, a red parasol, a chess table; a dozen rifle dots on the star's chest, one pawn, and the dots walk over the board to the match's Ace; the white king let go of on the deck is the sign. The dots are worked out every frame from the bodies (chest, or an arm in front of it). Found on the way: all the game's rain fell as level dashes (Squash over 0): turned in RainController, Drips and Strolls, Tokyo's seen upright. Watched in a match start to finish, 632 specs pass. Not seen: Reduce motion, a phone, the shop's preview, a real second player, the drips and The Long Climb's rain.
- 2026-12-24: God of the New World for the Bureau rebuilt (v787; Sets v41 asset 130817264563518, Scenes v3 asset 123767626100028). The last win. A blacked-out avenue seen from a courthouse landing; the star throws the red lever of the city's switch while the match's own Diavolo strolls up the road with the Manual; the light comes back street by street from the far tower, an agent under every lamp, up to their feet; the book is handed over. The windows are 386 neon panes laid by the same sums as the set (steps.py `panes`). Watched three times in an HQ match as Ace, 632 specs passed. Not seen: Reduce motion, a phone, the shop's preview, a real second player. All the win scenes are now redone.
