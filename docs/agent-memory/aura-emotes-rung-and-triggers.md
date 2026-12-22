---
name: aura-emotes-rung-and-triggers
description: The nine aura looks of plan 02 (Menacing Pose and its five forms, Blindfold Lift, Write in the Air) are all rung 2, a case does not cap rungs, and how to start each one in a Play client
metadata:
  type: reference
---

Found 2026-11-30/12-01 while carrying out plan 02 (docs/handoff/plans-2026-11-30/02-aura-out-poses-props-older.md).

- Menacing Pose, Blindfold Lift and Write in the Air are rarity "epic" = effect rung 2 (`EmoteInfo` FX_BY_RARITY; the five
  Menacing forms say `fx = 2` in `EmoteMeta`). No rung 3 or 4 exists for them. `EmotePolicy.fxRung` returns the rung as it
  is, so a case does not cap it (the aura burns in a case too); only Low graphics caps it at 1. At 1, Blindfold Lift and
  Write in the Air (RUNG = 2 in `EmoteFx/init`) show nothing of their own. All nine get aura level 2 from the `LEVEL` table.
- Start them from a Play client: `LGameRemotes.Debug:FireServer("allEmotes")` (saved to that player's profile),
  `LGameRemotes.Emote:FireServer("menacingPose")`, then `FireServer({ press = true })` steps menacingPose2, 3, 4 ... and
  back (the numbered ids are not accepted directly; also `blindfoldLift` + a press = the LIFT, `writeAir`). `{ stop = true }` ends it.
  The setting `emoteCamera = false` (ProfileRequest "settings") keeps the showpiece camera off for stills.
- The aura's emitters are named `DGAura`, other effect emitters `DGVfx` (under `Camera.DGVfx`): count them to see an effect is up.
- An `execute_luau` call that waits more than about 4 s fails with "Target is not reachable"; poll in short calls.
- Studio ids change when Studio is reopened: always call `list_roblox_studios` first. A Studio behind another window
  draws about 14 fps and the Governor thins effects, so no honest pictures until it is in front.
- 2026-12-22: the aura is deleted (`Presentation/Aura`, its levels, flags and the "Player auras" setting). Each of the nine has its
  own effect (`Presentation/Vfx/Fresh/`: Signs, Bloom, Stand, Knives, Fists, Coin, Infinity, Void, Handwriting) with no flag and no
  old build, and needs rung 1 only, so Low graphics thins it instead of dropping it. A runtime error inside one only prints
  "VFX step failed" and the effect stops: read the console when testing.
