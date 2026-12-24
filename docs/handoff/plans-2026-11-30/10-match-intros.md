# Plan 10: match scenes 3, the case intro

Read [RULES.md](RULES.md) first. Plans 08 and 09 are the other match scenes; all three can run at the same time.

## The owner's words

The screenshot: "Intro" is among the scenes that "all need revamps".

## First find out which intro the owner saw

There are two kinds, and the debug button can play either:

- **The three map intros**, made in Blender, one per map, about 25 s each: `IntroAgency`, `IntroCampus`, `IntroTokyo`
  (`art/scripts/cinema/shots/intro_*.py`, data in `src/shared/Cinema/Shots/`). `RoundService` picks the map's own
  (`INTRO_SHOTS`). These are what players see at the start of every real case. IntroCampus was re-acted on 2026-11-15.
- **A Luau fallback**, `src/client/Presentation/Presenters/Intro.luau` (15 s): plays only when there is no map intro,
  which on a live map never happens (`luau-intro-is-fallback`). The debug panel's "Intro" button sends the intro cue;
  pressed in the lobby (no map), it most likely plays this fallback.

Step 1 is to check which one the button plays in the lobby and on each map, then ask the owner which they meant (send a
still of each). If they meant the fallback, the right fix is to delete it and make the debug button play a map intro
(in the lobby: let the person pick the map), not to polish a scene no player sees.

## Steps

1. As above. **Gate 1: the owner says which intro(s), and what is wrong with them** (send stills or a video of each
   map intro from the place).
2. Pilot: the map intro the owner likes least. Rebuild through the loop (reference, key poses, cameras, light, effects,
   sounds, checks, a watch in a real case start with several players and bots). **Gate 2.**
3. The other two.
4. Keep the intro's job: every player's avatar somewhere on the map, the Grimoire landing. If its length changes,
   `CutLength` and the briefing timing must follow (`RoundService`).
5. Remove the Luau fallback if the owner agrees (and its debug path), or keep it as the plainest safe fallback.

## Done when

The intro(s) the owner named are rebuilt and said yes to from a real case start on that map; the debug button plays
what players actually see.

## Files

`art/scripts/cinema/shots/intro_agency.py`, `intro_campus.py`, `intro_tokyo.py`, their data and acting in
`src/shared/Cinema/`, `Presenters/Intro.luau`, the Show tab's Intro button. Shares Animations.blend.

## Log

| Date | Who | What |
|---|---|---|
| 2026-12-22 | a1izo coordinator | The debug panel's Intro plays the map's own intro; players never see the plain fallback. Waits for the owner: which intro was meant, and may the unused fallback go. |
| 2026-12-24 | a1izo coordinator | All three openings gone over, cuts, lengths and stories kept (the owner's word: no gate per piece). Office: calmer brighter feeds, a red alarm, the last shot ends on the figure turning round with the Manual. Campus: the hall in wood and warm light, the stare lit, the book lands in powder snow. Tokyo: calmer platform, both faces lit, and the metro remade (`props_train.py`). Filmed and looked at on all three maps; 632 tests pass; saved as place v799. Not seen: Reduce motion, a phone, several real players. |
