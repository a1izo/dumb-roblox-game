# Plan 09: match scenes 2, the two Outros

Read [RULES.md](RULES.md) first. Plans 08 and 10 are the other match scenes; all three can run at the same time.

## The owner's words

The screenshot: "Outro: The Bureau" and "Outro: Diavolo" are among the scenes that "all need revamps".

## What is there now

From `docs/handoff/animation-audit-match-scenes-2026-11-14.md`, section 4 (with what was seen in the game):

- `src/client/Presentation/Presenters/Outro.luau`, 10 to 15.5 s, 3 or 4 camera moves, no acting of its own. It ends a
  case: the winners' lead turns (Ace for the Bureau, the Hand for Diavolo), then the Manual's page with the case's
  names.
- Faults seen: Ace's turn and the Hand's turn are the same shot twice; the sweep camera has no face within 3 studs and
  nothing in the lens; the Manual page shows only 4 to 5 of its 18 lines at the end. The Manual shot was black under
  the colour grade; a fix for the Manual's set went in 2026-11-15 (`manual-stage-dark-frames`), check it holds here.
- In a debug run Ace's turn only plays if the cue is sent by hand (the debug outro cue carries no timing).
- The win cutscenes (plan 07) are a separate thing: the Outro is the case's ending for everyone; know how the two follow
  each other in the Reveal phase and do not make them repeat each other.

## Steps

1. Watch both in a real case ending on each side (bots: `forceRole`, `fillBots`, `startMatch`, then let the right side
   win) and by the debug cue. Stills or video. Send the owner what is wrong. **Gate 1.**
2. Rebuild through the loop. Two different scenes: the Bureau's ending and Diavolo's ending should not share a shot.
   The lead acts (real clips); the Manual page reads.
3. Pilot: Outro: Diavolo. **Gate 2.** Then the Bureau's.
4. Keep inside the Reveal phase (`Config`: Reveal = 30 s, shared with the win cutscene); change the timing in the
   match only together with the scene.

## Done when

Both rebuilt, said yes to by the owner from a real case ending, the Reveal phase's timing still right.

## Files

`Presenters/Outro.luau`, `Presentation/BookStage.luau` (the Manual page, if needed), any new shot module and its data.
Shares Animations.blend if bodies are acted.

## Log

| Date | Who | What |
|---|---|---|
| 2026-12-22 | a1izo coordinator | Both watched in the game. A table sweep with empty chairs, the same shots for both sides, the last shot an empty staircase. Proposed pilot: Diavolo's outro. Waits for the owner. |
- 2026-12-22 (a1izo): Diavolo's ending, first piece built (shot OutroDiavolo, reference: The Usual Suspects 1995). Seen in the game after forced wins: with and without a win cutscene before it, with a name in the Manual, with few alive. Not seen: a win by votes or deaths alone, or with several real players. The who-won banner no longer covers win cutscenes. Clip sent; on the branch only, waits for the owner's yes. The Bureau's ending still goes the old way.

2026-12-23, a1izo coordinator: Diavolo's ending: the owner said yes to it from its clip out of the game. On main.

2026-12-23, a1izo coordinator: the Bureau's ending, first piece built (shot OutroBureau): the lead shelves the Manual, looks back, the dead stand there and salute. Watched in the game after forced wins: nobody dead, four dead with Ace among them, six dead, light and dark skin. Not seen: a win by votes, several real players. Clip sent; on the branch only, waits for the owner's yes.

2026-12-23, a1izo coordinator: the Bureau's ending: the owner said yes. On main, in the place (v697, not published). It ran there after a forced win with no errors.
