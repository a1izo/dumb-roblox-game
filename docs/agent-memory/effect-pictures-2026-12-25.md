---
name: effect-pictures-2026-12-25
description: 2026-12-25 the ten cartoon effect sheets (dust, smoke, chunks, ash, feather, moth, burst, impact, puff, dust roll) redrawn from renders; 16 frames of 256, dust stands on the floor (Emit.FOOT), sheets drawn ahead (Emit.warm), a particle is drawn at TWICE its Size
---
What made the effects look cheap was three old cartoon sheets (dust, chunks, smoke) used in about 60 places. Ten sheets are new
pictures now, uploaded as Images and listed in `Vfx/Tex.luau` REMADE (they win over the ids in Assets.luau, which is the owner's file).
- `art/scripts/vfx/redraw.py` draws eight of them; it needs the old pictures of commit a6af6d92 in DG_VFX_OLD. SmokePuff and DustRoll
  come from `tex_smoke.py`. VfxDustRoll.png also had the new, softer `soft_foot` laid over the finished sheet, so a fresh build
  will be close to it and not identical.
- **SmokePuff and DustRoll are 4 x 4 sheets of 256 pixels now**, not 8 x 8 of 128: the flipbook rate caps at 30, so 64 frames never got
  past their start in a puff under 2.1 s, and 128 pixels is a blur at that size. Grid lives in `Sheets.luau`, `Styles.luau` and the spec.
- **Roblox draws a particle twice its Size across** (measured with posts beside a puff). The dust roll sat half under the floor and
  ended in a straight line for this reason. `foot = size * Emit.FOOT` (0.76) lifts it; throw it level, with no `spread`.
- Sheets are blurry the first time they are drawn: `Emit.warm(Emit.MATCH)` draws them once after joining and in the loading screen.
- `Shine.pillar` was three solid Neon tubes (a flat yellow post); it is two VfxColumn beams with soft sides now. `Bloom` (Menacing
  Pose 2) is polished gold with a lamp and only the flowers' hearts glow. Neon on a whole shape has no form: keep it for small hearts.
- `check_textures.py` fails nine of the ten on `fill` or `tone`. They keep the cell share of the pictures they replace, so nothing
  in the code had to be resized; judged by eye in the game instead.

**How to apply:** film an effect in the booth before and after, and look at its bottom edge. Related: [[vfx-oneshot-sheet-life]],
[[vfx-fresh-recipes]], [[texture-check]].
