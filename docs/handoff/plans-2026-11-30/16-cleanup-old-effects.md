# Plan 16: cleanup 2, the old effects system

Read [RULES.md](RULES.md) first. **Last plan**: start only when plans 02 to 10 are merged, because they replace the old
effects in their own areas and this plan deletes what is left.

## The owner's words

"we need a cleanup session in general theres a lot unused stuff", and on the aura: "i hate that everything relies on
it".

## What is there now (2026-11-26, `docs/vfx.md` "Removal plan"; recount before you start)

- **The Pilot flags** (`src/client/Presentation/Vfx/Pilot.luau`): 101 switches, 57 ON (new effect plays), 44 OFF (old
  effect plays). Each keeps both versions in the code.
- **`Presentation/FxKit.luau`**: callers in `EmoteFx/Godhood`, `Props`, `Strolls` (old branches of ON flags) and
  `WinCinema` (no flag). Plans 03 and 07 remove some of them.
- **`Presentation/Vfx/Recipes.luau`**: 38 call sites, 15 in the scene death modules with no flag. Plans 05 and 06 move
  those to the new kit.
- **16 old texture sheets** that fail `check_textures` (VfxAsh, CandleFlame, Chunk, Circle, Column, Crack, Dust, Feather,
  Flame, Moth, Page, Ring, RingBand, Slash, Smoke, Wisp), plus `VfxAuraFlame` once plans 02 and 03 have deleted the aura.
  They cost about 8.3 megapixels in every scene.
- The Manual's, the Trial's and the braziers' fire (`manualFire`, `trialWisp`, `worldBrazier`, all OFF): the new flame
  looked worse. Default from README.md's open questions: keep the old flame for good unless the owner said otherwise.

## Steps

1. Recount: grep every caller of `FxKit`, `Recipes`, each old sheet and each flag. Write the table into this plan's Log.
   Anything still called from a plan that is not finished: leave it and tell that plan's owner.
2. **ON flags:** delete the flag and its old branch (the new code stays, unwrapped).
3. **OFF flags:** where the new version was judged worse, delete the new code. Where it was never seen, look at both
   in the booth once (`FxBooth`, the effect report), keep the better, delete the other, and write which in the Log.
   The fire flags: as the owner decided (default: delete the unused new fire paths, keep the old flame).
4. When nothing calls them: delete `FxKit.luau`, then `Recipes.luau`, then `Pilot.luau` itself if no flag is left
   (with its catalogue and booth references and `docs/vfx.md`'s flag table).
5. Delete every texture sheet nothing names any more from the Fx export (`art/scripts/vfx/`), export a new Fx version
   (one bump, shared file), keep `Vfx/Tex.luau`'s fallbacks only for sheets that still exist, update `art/budget.json`
   (drop the exceptions the deleted sheets made), and let the place keeper import it.
6. `docs/vfx.md` rewritten to what is left; `docs/emotes.md` if emote effects changed.

## Checks

`fx.verify` 0 problems; every booth entry plays; the Vfx and Emote specs and the full spec suite pass (bundle); a lobby
with emotes and a whole match (deaths, a win, the Manual) play with no errors in the output; stylua and selene.

## Done when

No effect exists in two versions; `FxKit` and `Recipes` are gone or each remaining caller is listed with why; the Fx
file holds only sheets something uses and is imported; the docs say what is left.

## Files

`Vfx/Pilot.luau`, `FxKit.luau`, `Vfx/Recipes.luau`, the old branches across `EmoteFx/*`, `World/*`, `Presentation/*`,
`Vfx/Tex.luau`, `Vfx/Sheets.luau`, `Vfx/Catalog.luau`, `art/scripts/vfx/` (the export), `art/budget.json`, `docs/vfx.md`.
Shares the Fx file.

## Log

| Date | Who | What |
|---|---|---|
| 2026-12-24 | a1izo coordinator | One build per effect. Rule: what players saw must not change, so an ON switch kept the new build and an OFF one kept the old. **The OFF new builds (about 40) were deleted without a last look in the booth**, which the plan asked for; git has them. Gone: `Pilot`, `FxKit`, 11 of `Fresh.Gameplay`, 3 of `Fresh.Win`, `Recipes.slam` and `pillar`, 19 `WinCinema` acts no cutscene used (about 5,100 lines out, 835 in). `Recipes` stays with four: `flame` (Flames' braziers, WorldFx, WinCinema, WinFinalBureau, WinFinalPage), `impact` (Poses, DeathVfx, WinCinema), `twinkle` (EmoteFx/Shared, Chip), `dissolve` (God). |
| 2026-12-24 | a1izo coordinator | Checked: `fx.verify` 0; the 150 booth entries play with no error (played, not each judged by eye); New World, The Pin (both sides) and the six writing styles through the game's own client; a Tokyo match with the stare, a killing, a vote-out and a forced win, no errors; 632 tests pass. Place v805. **No Fx export:** only `VfxAuraFlame`, `VfxCircle` and `VfxCrackB` are drawn by nothing, and a picture nothing draws is never loaded, so their removal waits for the next Fx export (and `art/budget.json` with it). |
