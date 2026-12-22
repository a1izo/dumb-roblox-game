# Plan 03: aura out 2, the four Godhood emotes

Read [RULES.md](RULES.md) first, and **plan 02's sections "What the aura is", "What to build" and "Deleting the aura"**:
they apply here word for word. Plan 02 does Menacing Pose, Blindfold Lift and Write in the Air; the two plans can run
at the same time.

## The owner's words

"i want to get RID of that dumbass fire, i hate that everything relies on it (im talking about the fire from aura and
its 3 levels) everything that uses it should use their own individualized effect"

## The emotes in this plan

All four are in `src/client/Controllers/EmoteFx/Godhood.luau` (the top tier; some play as a short private cutscene with
their own camera).

| Emote (clip) | Aura colours now (colour, accent) | Notes on file |
|---|---|---|
| New World (`newWorld`) | warm white 255,236,180 / 255,255,255 | has a pillar effect of its own |
| Reaper's Eyes (`reapersEyes`) | red 255,30,50 / 255,160,160 | its new-kit flag stayed OFF after two tries (`vfx-rollout-4b-fourth-batch`) |
| Just As Planned (`justAsPlanned`) | red 210,30,40 / 255,200,200 | its red aura did not read on the grey lobby (`phone-fixes-2026-11-29`) |
| Final Breakdown (`finalBreakdown`) | orange-red 230,60,40 / 255,210,170 | the slam on the new kit |

Godhood is the most expensive tier: each of the four must feel like the best effect in the game, and none may look
like another.

## Steps

1. Watch each now in the lobby at rungs 2 to 4 (booth and real lobby). Write one line each: what the emote is, where
   it comes from, what its own effect should say, one reference clip. Send the owner the list. **Gate 1.**
2. Pilot: Just As Planned (its aura did not even read last time). Build, report, lobby stills or video old beside new.
   **Gate 2.**
3. The other three.
4. For each finished emote: out of `AURAS` and `LEVEL`, old branches deleted (`justAsPlanned`, `finalBreakdown` and
   friends also carry the last `FxKit` uses in this file: deleting their old branches removes them, which plan 16
   needs).
5. If plan 02 has emptied its part of `AURAS`, delete the aura (plan 02's list). Otherwise plan 02 does it.

## Checks and done when

As plan 02: report PASS, `fx.verify` 0, the nine Vfx and Emote specs, stylua and selene, a lobby look at each rung and
with Reduce motion and Low graphics. Done when none of the four starts the aura and the owner said yes to each.

## Files

`EmoteFx/Godhood.luau`, `EmoteFx/init.luau` (the aura table only), new files under `Vfx/Fresh/`, catalogue entries, any
private-cutscene camera of these emotes (`Presentation/EmoteCinema.luau`) if an effect needs it. Shares
`EmoteFx/init.luau`, `Catalog` and the Fx file with plan 02.

## Log

| Date | Who | What |
|---|---|---|
| 2026-12-01 | a1izo: a03-aura-godhood | Gate 1 sent. All four recorded in the lobby on 2026-11-30 (place scripts equal to main, 54 of 54 effect files), judged from frame sheets, not as moving video, no sound. As it stands: the shared flame cage over the face on all four, the reds grey-green under the cutscene grade; New World white-out and a one-hand burst; Reaper's Eyes' red eyes hidden by the avatar's hair; Just As Planned's fist hidden by its own camera; Final Breakdown's slam dome over the body. Proposed: a gold sunrise behind (New World), the death god's sight with made-up numbers (Reaper's Eyes), red chess pieces and threads (Just As Planned, the pilot), a flat shadow across the floor that breaks open (Final Breakdown; it was a standing shadow double, changed because plan 02's Menacing pose 3 is a second figure behind the body). No code changed. Waiting on the owner. |
| 2026-12-02 | a1izo (owner) | Gate 2 verdict, exact words: "Yes, brighter reds", answering "Do you say yes to this look and camera style, and do you want the brighter reds and bigger laugh?". Read (coordinator): yes to the look and the camera style; brighter reds from outside as well as in the owner's view; the bigger laugh was not asked for, so it is not enlarged. |
| 2026-12-01 | a1izo (owner) | Gate 1 verdict, exact words: "yes and also change camera angles because rn theyre so random and ass". Read as: yes to the four ideas, Just As Planned first, and new cutscene cameras (that emote's with the pilot, the other three after gate 2). |
| 2026-12-02 | a1izo: a03-aura-godhood | Gate 2 sent for the pilot, Just As Planned. Built `Vfx/Fresh/Planned` (chess board, seven red pieces dropping, threads into the fist, topple at the laugh) and new cutscene cameras (7 shots, front only, grade lightened); out of AURAS, old branch and flag deleted. Seen in the lobby on 2026-12-01: own view clearly better, from outside cleaner but duller red than the old circle (offered brighter). Effect report PASS (after two fixes), nine specs 103/0, fx.verify 0, Reduce motion calm, case and meeting variants run on an idle body. Not seen: Low graphics, phone, a real case. Waiting on the owner. |
| 2026-12-02 | a1izo: a03-aura-godhood | Seen in the game: the first brighter reds for Just As Planned barely changed from outside (the lobby's grey drains lit parts), so the pieces now carry a true-red highlight (not yet seen). Final Breakdown built (a long flat shadow of the body on the floor that lunges at the throw-back, glowing cracks, glass, snaps back into the feet; three new cameras) and seen: no dome or flames, the cracks read strongly, the shadow reads as dark stripes rather than a clear body shape, the cracks were white (made more orange, not yet seen). Both effect reports PASS, nine specs 103/0, fx.verify 0, Reduce motion calm, case and meeting variants run on an idle body. |
| 2026-12-02 | a1izo (owner) | Gate 3 verdict, exact words: "yes to all", answering "Do you say yes to Final Breakdown as it is, and should it try the red floor glow for Just As Planned?". So: Final Breakdown stays as it is; Just As Planned gets an additive red glow on the floor under the board and pieces, then one more look. |
| 2026-12-22 | a1izo coordinator | The owner said yes to the four and to the lighter versions on Low graphics. Aura deleted with plan 02. Not seen: the effects during a case. |
