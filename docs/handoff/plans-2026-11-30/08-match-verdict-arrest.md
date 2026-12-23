# Plan 08: match scenes 1, the Verdict and the Arrest

Read [RULES.md](RULES.md) first. Plans 09 (Outros) and 10 (case intro) are the other match scenes; all three can run at
the same time.

## The owner's words

The screenshot (`art/refs/list_2026-11-30/gallery_match_cutscenes.png`): "Verdict" and "Arrest" are among "the things
from the screen shot" that "all need revamps".

## What is there now

The audit `docs/handoff/animation-audit-match-scenes-2026-11-14.md` (sections "What every one of them shares", 2 and 3,
with what was seen in the game) is the starting point. In short:

- Both are built in Luau with no acting of their own, one camera recipe (a cut to a framing, then one slow creep closer)
  that is the same shot in both, every move the same ease.
- **Verdict** (`src/client/Presentation/Presenters/Verdict.luau`): plays 6.0 s of 7 (4.3 s if nobody is removed); a cut
  at 4.1 s and a creep onto a body that is dissolving; the voted person is seen seated from behind, never their face.
- **Arrest** (`src/client/Presentation/Presenters/Arrest.luau`): about 2.9 s (the match waits 4); two operatives pop in on
  the cut, never move, and read as huge black T-posed blocks in front of the suspect; no cuff on screen.
- Debug: Show tab, "Verdict" and "Arrest" (they use the person picked in People).

## Steps

1. Watch both in the place (a real meeting and vote on bots, and the debug cues). Stills or video. Confirm or correct
   the audit's list. Send the owner the list of what is wrong. **Gate 1.**
2. Decide how each is built. Anything with a body on screen needs real acting: the Blender shot pipeline
   (`Presenters/Shot.luau`, `ShotPlayer`, like the role scenes) or acted clips driven from Luau. Keep the scene's
   job in the match: who was voted out, whether they were Diavolo, the arrest.
3. Pilot: the Arrest (operatives who walk in and cuff a suspect who reacts, cameras that are not the Verdict's).
   **Gate 2: the owner's yes from the game.** Then the Verdict.
4. Timing: these sit inside the vote and reveal phases (`Config` phase lengths, `RoundService`, the audit's run
   lengths). A longer scene needs the match to wait for it: change both together, and check no player is left
   waiting on a frozen screen.
5. Effects on the new kit (`Fresh`): the voted-out dissolve flag `deathDissolve` and the handcuff sparks `deathSparks`
   (both OFF) are replaced or deleted.

## Done when

Both rebuilt, said yes to by the owner, seen in a real match (not only the debug cue), the match's timing still right.

## Files

`Presenters/Verdict.luau`, `Presenters/Arrest.luau`, any new shot module under `art/scripts/cinema/shots/` and its
`src/shared/Cinema/Shots/` data, the acting controller hooks they use. Shares Animations.blend if bodies are acted.

## Log

| Date | Who | What |
|---|---|---|
| 2026-12-22 | a1izo coordinator | Both watched in the game. Verdict: pushes in on a body already dissolving, 0.4 s of an empty chair. Arrest: two black blocks pop in and hide the suspect, no cuffs, an innocent is treated like the guilty. Proposed pilot: Arrest. Waits for the owner. |
- 2026-12-22 (a1izo): the owner's yes to the arrest. Both endings seen through a real arrest in a match (guilty: settled; innocent: the Ace dies, a new Ace is picked). Its lights were lowered for the painted grey suit. Voted out next.
- 2026-12-22 (a1izo): Voted out, first piece built (shot VoteOut, reference: Invasion of the Body Snatchers 1978). Seen in the game by a real vote, by a forced one and with the viewer voted out. Clip sent; on the branch only, waits for the owner's yes.
- 2026-12-22 (a1izo): the Eyes deal, first piece built (shot EyesDeal, reference: Chainsaw Man episode 11, the Future Devil). Seen in the game from a real deal: the player is held, let go after about 12 s, the eyes granted at the end. A death in the middle breaks it off at once and the death plays. Clip sent; on the branch only, waits for the owner's yes.

2026-12-23, a1izo coordinator: Voted out: the owner said yes to it from its clip out of the game. On main.
