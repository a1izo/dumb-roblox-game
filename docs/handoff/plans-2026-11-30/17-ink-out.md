# Plan 17: the last of the ink splatters out

Read [RULES.md](RULES.md) first.

## The owner's words

"theres still remnants of "ink splatters" and stuff so clear that out" (2026-11-30)

## Background

The game was once called Inkbound and had an ink look: ink splats behind titles, a red ink splatter behind the shop's
chosen price (September and October 2026). The owner later turned ink down; `docs/vfx.md` has "no ink" as a house rule.
Some of it is still around.

## What a search of the repo found (2026-11-30)

- **No live code** draws the ink splat pictures any more (`InkSplat1`, `InkSplat2`, `InkSplat3`, `InkDrop`). The
  pictures still sit next to the Core props export (`art/export/DeathsGambitModels_Core.fbm/`). Check whether the Core
  FBX itself still carries them on carrier quads; if it does, take them out at the next Core export (a shared file:
  plans 11 and 12 also export Core, so do it together with one of them).
- **Old Inkbound export folders** in `art/export` (`InkboundMaps*.fbm`, `InkboundModels*.fbm`; untracked, tens of MB):
  leftovers, delete.
- **"Inkbound" fallbacks** in the Blender scripts: `art/scripts/common.py` (reads `inkbound_` properties of old blends)
  and `art/scripts/propkit.py` (the `InkboundJP` font). Remove if no blend still needs them; the retired name stays
  reserved in `AliasRules` and the specs (plan 19 may delete `AliasRules`: keep the reservation wherever names are
  checked).
- Things that look like ink but were asked for, **ask before touching**:
  - RoleMuerto's red slashes on the Manual's page (`inkslash` events, `ShotPlayer.luau` "InkSlashes"): RoleMuerto is
    the owner's favourite scene and is never changed without their word.
  - Requiem's speed lines, partly dark-blue strokes copied from the anime (`SceneDeaths/Requiem.luau`).
  - The blood splats in Let's dance! and Walrider (`SceneDeaths/Splat.luau`): blood the owner asked for. If they read
    as black ink in the dark grade, say so.
- Not ink: the UI's "paper and pencil" look (`ui-direction-2026-10-28`), the Manual's writing colour, colour names
  like `C.ink` in the UI palette.

**The repo search found no splatter that still shows**, so what the owner sees is probably in the place itself: old
Inkbound-era models, decals or textures that no script makes any more.

## Steps

1. Ask the owner for a screenshot of where they saw ink splatters, or the screen they were on.
2. Search the place (Studio, read only): every `Decal`, `Texture`, `ImageLabel`, `ImageButton`, `ParticleEmitter`,
   `Beam` and `SurfaceAppearance` whose picture is an ink texture or whose name holds Ink, Splat, Blot or Spatter;
   any `Inkbound*` model or folder in Workspace, ReplicatedStorage, ServerStorage, StarterGui. List each with where it
   is and a still. **Gate: the owner confirms the list.**
3. Remove them: code and art in the repo; leftovers in the place through the place keeper (plan 00's route, saved, not
   published). Old instances in the place are deleted only with the owner's yes.
4. Delete the old Inkbound export folders and the unused fallbacks.

## Done when

The owner sees no ink splatter where they saw them; the place search finds none; the leftover files are gone; specs pass.

## Files

The place, `art/export` leftovers, `art/scripts/common.py`, `art/scripts/propkit.py`, the Core export (with plan 11 or
12). Not RoleMuerto, Requiem or the blood without the owner's word.

## Log

| Date | Who | What |
|---|---|---|
| 2026-11-30 | place keeper (negru) | Step 2 read-only search done: no Decal/Texture/ImageLabel/Particle with ink pictures in the place; leftover is ReplicatedStorage.InkboundAssets (old InkboundModels, 55 meshes, incl. Tex_InkSplat1-3, Tex_InkDrop) and an empty ServerStorage.InkboundAssets; nothing in src uses them. Waiting for the owner's confirmation (gate) before deleting. |
| 2026-11-30 | place keeper (negru) | Owner said delete the folder: removed ReplicatedStorage.InkboundAssets (57 instances: old InkboundModels incl. Tex_InkSplat1-3, Tex_InkDrop) and the empty ServerStorage.InkboundAssets; Core InkPad kept. Place saved v676 (not published). Still open: Core FBX carriers, old export folders, Blender fallbacks (repo side). |
| 2026-12-22 | a1izo coordinator | Repo side: the Core FBX carries no ink picture (searched), no blend carries an old inkbound name (nine checked), the Blender fallbacks are gone. Left: the 13 Inkbound*.fbm folders in art/export (145 MB, not on GitHub); 29 retired pictures in them have no other copy, so the owner is asked before they go. |
| 2026-12-24 | a1izo coordinator | The 13 Inkbound*.fbm folders are no longer on disk (searched the main checkout and every worktree); this session's record shows no deletion by it, so who removed them is unknown. Nothing is left to do here. |
