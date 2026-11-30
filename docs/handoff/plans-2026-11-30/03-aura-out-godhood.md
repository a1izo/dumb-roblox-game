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
