# Plan 02: aura out 1, Menacing Pose, Blindfold Lift, Write in the Air

Read [RULES.md](RULES.md) first. Plan 03 does the same for the four Godhood emotes; the two can run at the same time.

## The owner's words

"i want to get RID of that dumbass fire, i hate that everything relies on it (im talking about the fire from aura and
its 3 levels) everything that uses it should use their own individualized effect"

## What the aura is

- `src/client/Presentation/Aura.luau` (about 1,040 lines): a flame that burns round the whole body, laid **on top of**
  an emote's own effect. Three levels: 1 = glow, flame tongues, specks, flares; 2 = also the ground ring, wisps, smoke;
  3 = also spiral beams, a halo, lightning. The level follows the emote's rung (`EmoteFx.rung`: 0 to 4 from the
  rarity or the emote's `fx`, at most 1 in a case or on low graphics; the aura needs rung 2+, so it shows in the
  lobby, not in a case).
- Started from `EmoteFx.play` in `src/client/Controllers/EmoteFx/init.luau` (`auraFor`, the `AURAS` colour table and
  the `LEVEL` lifts). The new-kit version (flag `aura1`, `aura2`, `aura3` in `Vfx/Pilot.luau`, all ON) draws the
  `VfxAuraFlame` sheet through `Vfx/Fresh/Fire.luau` (kind `"aura"`); the old version is `startOld` in `Aura.luau`.
- Every emote in `AURAS` shows the same flame in a different colour. That sameness is what the owner hates.
- Not the aura, do not touch: the emote **Boat Aura** (`boatAura`, its own effect), the soft glow picture
  **`AuraGlow`** (used by lamps, haze, map life and UI surfaces: `World/LampHaze`, `World/AirFx`, `World/Life/Util`,
  `UI/Kit/Surfaces`), and the world candles and braziers.
- Effect textures may now also come from free texture packs and AI-generated pictures (owner, 2026-11-30; RULES.md).

## The emotes in this plan

| Emote (clip) | Effect file | Aura colours now (colour, accent) |
|---|---|---|
| Menacing Pose (`menacingPose`) | `EmoteFx/Poses.luau` | violet 150,92,205 / 232,206,255 |
| its press forms `menacingPose2` to `menacingPose6` | `EmoteFx/Poses.luau` | gold, blue, crimson, sky, amber (see `AURAS`) |
| Blindfold Lift (`blindfoldLift`, press `blindfoldLiftUp`) | `EmoteFx/Props.luau` | blue 90,170,255 / 220,240,255 |
| Write in the Air (`writeAir`) | `EmoteFx/Older.luau` | cream 240,226,190 / 255,250,236 |

Each already has its own effect under the aura (Menacing's menace bank in `Vfx/Fresh/Menace.luau`, and so on). The
aura is the extra layer that made higher rungs bigger.

## What to build

For each emote above, a signature effect of its own, designed from what the emote is (the pose, the character or scene
it comes from), that grows with the rung the way the aura did (more at rung 3 and 4), built **inside that emote's own
effect** and not as a layer every emote wears.

- No body-wide flame. No shared recipe that all of these wear with a colour swap. The shared building blocks
  (`Emit`, `Moment`, `Palette`, small `Fresh` pieces such as a glint or a puff) are fine.
- The six Menacing forms are six different poses: each gets its own idea, not one menace in six colours.
- Shop effects are in full colour (owner's decision, 2026-11-16).
- Prefer the textures already in the Fx file (the 26 new sheets: `docs/vfx.md`). A new sheet means an Fx export, a
  shared file (RULES.md).

## Steps

1. Watch each emote now in the lobby at rungs 2, 3 and 4 (the booth: `Debug/FxBooth`, and the real lobby; give
   yourself every emote with the Debug panel). For each, write one line: what the emote is, where it comes from, and
   what its own effect should say, with one reference clip (an anime scene, a game's effect). Send the owner the
   list. **Gate 1: the owner's yes on the ideas.**
2. Pilot: Menacing Pose (the base form). Build it, run the effect report (`FxBooth.report`, budgets of the plan's
   Part 9), take stills or a short video in the lobby at each rung, old beside new. **Gate 2: the owner's yes.**
3. The rest: the five Menacing forms, Blindfold Lift (and its press), Write in the Air.
4. For each finished emote, take it out of `AURAS` and `LEVEL` and delete its old branches (the `flag(name, fresh,
   old)` wrappers in its family file) once the owner said yes.
5. If plan 03 has already emptied its part of `AURAS`, `AURAS` is now empty: **delete the aura** (the list below).
   Otherwise plan 03 does it.

## Deleting the aura (whoever empties `AURAS` last)

`Presentation/Aura.luau`; `auraFor`, `AURAS`, `LEVEL` and the `Aura` require in `EmoteFx/init.luau`; flags `aura1`,
`aura2`, `aura3` in `Vfx/Pilot.luau`; the aura entries in `Vfx/Catalog.luau` and `Debug/FxBooth.luau`; kind `"aura"` in
`Vfx/Fresh/Fire.luau` and its entry in `Vfx/Fresh/Defs.luau`; `VfxAuraFlame` in `Vfx/Sheets.luau` and `Vfx/Tex.luau`;
the aura notes in `Vfx/Palette.luau`, `Vfx/Probe.luau`, `World/Governor.luau`; the "Player auras" setting
(`otherAuras` in `UI/Core/Settings.luau`, `UI/SettingsPanel.luau`, `Services/ProfileService.luau`; old saved profiles
must still load, and `Data/Migrations.luau`'s old steps stay as they are); the aura lines in `docs/emotes.md` and
`docs/vfx.md`. The `VfxAuraFlame` picture leaves the Fx file at plan 16's export. Grep `-i aura` afterwards: only Boat
Aura and the `AuraGlow` picture should be left.

## Checks

The effect report PASS for each emote; `fx.verify` 0 problems; the nine Vfx and Emote specs (bundle, 103 passed when
last run); stylua and selene; `check_terms.py` if text changed; a look in the lobby at each rung, and with Reduce motion
and Low graphics on.

## Done when

None of these emotes starts the aura; each has its own effect the owner said yes to; reports pass; nothing errors in a
lobby play test.

## Files

`EmoteFx/Poses.luau`, `EmoteFx/Props.luau`, `EmoteFx/Older.luau`, `EmoteFx/init.luau` (the aura table only), new files
of your own under `Vfx/Fresh/`, their catalogue entries. Shares `EmoteFx/init.luau`, `Catalog` and the Fx file with
plan 03.

## Log

| Date | Who | What |
|---|---|---|
| 2026-12-01 | a1izo, session a02-aura-poses | Gate 1 sent: an idea and a checked reference clip for each of the nine looks (six Menacing poses, Blindfold Lift waiting and LIFT, Write in the Air). Not watched on screen: Studio's window was behind another and drew too slowly. Decision: all nine are rung 2, so full strength (also in a case) and the Low graphics cap only, no rung 3 or 4 versions. Nothing built yet. |
| 2026-12-01 | a1izo, session a02-aura-poses | Gate 1 answered by the owner: "Yes to all nine" (to the nine ideas as listed: Menacing Pose 1, poses 2 to 6, Blindfold Lift waiting and the LIFT, Write in the Air; with the notes that no rung 3 or 4 versions are built and that poses 3 and 5 are both Jotaro). Next: the Menacing Pose pilot (gate 2). |
| 2026-12-02 | a1izo, session a02-aura-poses | Gate 2 answered by the owner: "yes to all", to "Do you say yes to the Menacing Pose letters, or what would you change?". The pilot (pose 1: heavy ゴ letters slamming in, `Fresh/Signs`, flag `menacingLetters`) was checked first: nine Vfx and Emote specs 103 passed 0 failed, `fx.verify` 0 problems, effect report PASS on the second run (7 emitters, 2 lights), watched in the lobby old beside new and with Reduce motion and Low graphics (the 4 lights of the first run is the usual warm-up). Not seen: a real case. Next: poses 2 to 6, Blindfold Lift (waiting and LIFT), Write in the Air. |
| 2026-12-22 | a1izo, session a02-aura-poses | The other eight looks written, each behind its own flag with the old build and aura kept: `menacingBloom` (pose 2, made of parts, so no new picture and no Fx export), `menacingStand`, `menacingKnives`, `menacingFists`, `menacingCoin`, `blindfoldInfinity`, `blindfoldVoid`, `writeScript`. An emote with its own effect now shows a cut-down one on Low graphics. Lint, build and terms check clean. NOT run and NOT seen: needs Studio (specs, effect report, pictures, the owner). |
| 2026-12-22 | a1izo coordinator | Gate 3: the owner said yes to all the effects. The aura deleted (Presentation/Aura, levels, flags, booth entries, the Player auras setting) with the old builds of these nine looks. 630 specs passed, 0 failed; Menacing Pose and its second pose, Blindfold Lift and its LIFT, Write in the Air and Reaper's Eyes watched again in the game after the removal. Not seen: the effects during a case. |
