# Plan 11: Diavolo's clipping, Ryuk, the Eyes deal

Read [RULES.md](RULES.md) first. One person: all three parts touch Ryuk.

## The owner's words

"diavolo has a few clipping issues and ryuk is still weird", and "Eyes deal" in the screenshot of scenes that "all
need revamps".

## What is there now

- **RoleDiavolo** (`art/scripts/cinema/shots/role_kira.py`, 19.6 s). With RoleMuerto it is the scene the owner liked.
  Its non-POV cameras were redone 2026-11-14 (`held-camera-and-sides`). It is the longest role scene, and every match
  has a Diavolo, so **its length sets the briefing's length** (`RoundService`: longest role scene + 5 s): do not make it
  longer.
- **The Deathsinger forming on "EAT IT!" stays** (owner, 2026-11-30).
- **Ryuk** (in the code: the `Specter` model, "the Deathsinger" on screen) is eight rigid pieces with no joints
  (`ryuk-is-eight-rigid-parts`; the full study is `docs/handoff/ryuk-specter-findings-2026-11-14.md`). Option 1 (whole-body
  motion) and option 1b (a head that turns, `Presentation/SpecterPose.luau`) are built. The owner still calls him weird,
  which is the case the findings foresaw: the next step is a rig.
- **The Eyes deal** (`src/client/Presentation/Presenters/EyesDeal.luau`, 7.2 s, effects in `EyesDealFx.luau`). The
  audit (`docs/handoff/animation-audit-match-scenes-2026-11-14.md`, section 5) saw: the first 2 s near black, the
  over-shoulder frame a black silhouette with the player a few pixels big, the player not frozen, Ryuk rigid (one tip
  forward, nothing else). Effects flags `eyesDealEyes` and `eyesDealIgnite` are OFF.

## Steps

### A. Diavolo's clipping (start here, no model change)
1. Play RoleDiavolo in the place with three or more avatars with big accessories (long hair, hats, wings, back items,
   face items) as Diavolo, and with a plain one. Log every clip-through: time, what passes into what (an accessory into
   a prop, a hand into the desk, the chip bag into the body, Ryuk into the wall or chair).
2. Fix by moving props, poses or cameras. For accessory clipping use plan 12's accessory guard (plan 12 builds it for
   every scene); if 12 has not landed, agree with its owner who builds it. Story, cuts, voice and length stay.
3. Watch again with the same avatars; before and after stills to the owner.

### B. Ryuk with a body that bends
4. The one-hour test from the findings (option 2b): a skinned cube with bones through the same Open Cloud upload; can
   `Bone.Transform` be driven from Luau; how `Materialize`'s fading behaves on it. Report.
5. Send the owner the choice with pictures and cost: **2b**, one skinned mesh with bones (smooth elbows and a bending
   spine, new to this project), or **2a**, jointed pieces like an R6 (works with the acting tools as they are, but limbs
   swing stiff). **Gate 1.**
6. Build the chosen rig: the model (`art/scripts/props_specter.py`, `specter_head.py`), the Core export (shared file:
   take your turn; check `props-blend-can-be-stale`, `export-restores-binaries`; stay under 20 MB), the import (the place
   keeper's route), a Ryuk actor in `ShotPlayer`, `Materialize` on the new model.
7. Act him in RoleDiavolo: forming, the laugh, leaning over Diavolo, the head turns now done by the rig.
   **Gate 2: the owner's yes on Ryuk in RoleDiavolo from the game.**

### C. The Eyes deal
8. Rebuild the Eyes deal through the loop with the rigged Ryuk: readable from its first frame, the player frozen and
   framed big enough to read, Ryuk acting the deal (the offer, the eyes). Effects on the new kit (settle the two OFF
   flags). **Gate 3.**

## Done when

No clip-through left in RoleDiavolo with the test avatars; Ryuk rigged and acted in both scenes, said yes to by the
owner; the Eyes deal rebuilt and said yes to; RoleDiavolo still 19.6 s or less.

## Files

`role_kira.py`, `props_specter.py`, `specter_head.py`, `SpecterPose.luau`, `Materialize.luau`, `ShotPlayer.luau` (a
Ryuk actor), `EyesDeal.luau`, `EyesDealFx.luau`, Ryuk's catalog entry. Shares the Core props file and Animations.blend;
uses plan 12's accessory guard.

## Log

| Date | Who | What |
|---|---|---|
| 2026-12-22 | a1izo coordinator | Diavolo's clipping: covered by plan 12's guard (hat, hair and mask watched in the game from a clean start: lit from the first frame, hat steady, off only in the shot it would hide the Deathsinger in, mask off for the whole scene). Eyes deal watched: a red wash over everything, the Deathsinger rigid, the player unreadable. The bending body needs an import: jointed pieces or one skinned mesh. Waits for the owner. |
| 2026-12-22 | a1izo coordinator | The Eyes deal rebuilt as a cutscene of its own (see plan 08's log): the Deathsinger stands and turns its head, the acting is the player's. The jointed body still needs an import. |
| 2026-12-23 | a1izo coordinator | The Eyes deal: the owner said yes to it from its clip out of the game. On main. |
| 2026-12-24 | a1izo coordinator | The jointed body is not started. The present model was made from pictures of another work's character, so it is not to be sculpted or animated anew; the way forward is an original design of our own with separate joints. Waits for the owner. The model in the game is untouched. |
