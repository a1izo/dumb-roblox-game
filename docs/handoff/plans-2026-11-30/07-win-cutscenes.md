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
