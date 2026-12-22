# Plan 13: Ace and the Butler, a little longer

Read [RULES.md](RULES.md) first.

## The owner's words

"butler and ace are perfect just a bit short"

So: **change nothing that is there.** Add new beats that make each a few seconds longer.

## What is there now

- **RoleAce** (`art/scripts/cinema/shots/role_ace.py`, 16.6 s, data `src/shared/Cinema/Shots/RoleAce.luau`): Ace at his
  screens, the Butler bringing the tea (the Butler inside RoleAce is the clip `RoleAce_butler`), the stare, the wide with
  the Butler leaving, the cut to black. Reference `art/refs/cinema/RoleAce.toml` (the measured walk, the tray).
- **RoleButler** (`art/scripts/cinema/shots/role_butler.py`, 12 s, `LENGTH = LINE_END + 2.4`): after the anime's
  Watari; he squares a cup on the tray in his pantry, carries it on one hand, the line "Is something the matter?".
  Reference `art/refs/cinema/RoleButler.toml`, note `butler-scene-rebuild-2026-11-17`.
- **Length limit:** the briefing lasts as long as the match's longest role scene plus 5 s (`Config.BRIEFING_HOLD`,
  `RoundService`). Every match has a Diavolo, whose scene is 19.6 s. Keep both scenes at **19.6 s or less** and the
  briefing does not get longer for anyone.

## Steps

1. Watch both in the place. Propose 2 to 4 s of new beats for each, written as one line per beat with where it goes
   and why it fits the story (for example, for the Butler: the pantry before he picks up the tray, or a beat after the
   line; for Ace: more of him at work at the screens before the tea, or a longer hold at the end), each with a reference
   moment from the source. Send the proposal to the owner. **Gate 1.**
2. Build: insert the beats; everything after an inserted beat moves later by the same amount and is otherwise
   untouched (the same acting, cameras, light, effects, voice and captions, only shifted). Keep RoleAce's Butler and
   the RoleButler scene consistent if a shared beat changes.
3. Checks: `run_cinema.py -- <Shot> --clear` 0, `--lint`, the motion report on the new parts, `fast_run.py` for stills;
   acting files under 200k; then `run_anims.py -- --add` for the changed clips (Animations.blend: take your turn).
4. Watch both in the place: the old part must look exactly as before. **Gate 2: the owner's yes.**

## Done when

Both longer by the beats the owner chose, each 19.6 s or less, the old parts unchanged, the owner said yes from the game.

## Files

`role_ace.py`, `role_butler.py`, their data and acting under `src/shared/Cinema/`, their reference files. Shares
Animations.blend. Does not touch the old modules `role_l.py` and `role_watari_old.py` (plan 01 deletes them).

## Log

| Date | Who | What |
|---|---|---|
| 2026-12-22 | a1izo coordinator | Proposal, nothing built. Ace 16.6 s to at most 19.6 s: he stacks one more sugar cube without looking before the tea, and drops one in the cup at the end. Butler 12.3 s to about 15.8 s: he pours the tea first, and at the end sets the cup within reach, bows and steps back. Waits for the owner's yes. |
- 2026-12-22 (a1izo): the owner asked for the Butler's arms to be fixed. He carries the tray by both handles and offers it on one knee, 16.2 s. Seen in the game, on main, in the place (v686). check_motion marks him for mirrored arms (two hands on one tray) and for no wind-up before five moves.
- 2026-12-22 (a1izo): the owner's yes to the longer Ace and the Butler. Plan done.
