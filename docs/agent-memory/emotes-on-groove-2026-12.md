---
name: emotes-on-groove-2026-12
description: 2026-12-24 every emote rebuilt on art/scripts/emotes/groove.py in the Bite by Night manner (loose stance, weight, real steps); the fast exporter run_emotes.py; what filming on a slim avatar showed
metadata:
  type: project
---

The owner asked for "a redo of all emotes", moving "somewhat like" Bite by Night ([[bite-by-night-movement]]). What was wrong
with nearly all: legs together at attention, the arms frozen, only the top half acting.

- **groove.py**: `sway` (weight from hip to hip, the head late), `breathe` (held poses), `fidget` (sat ones, hands kept),
  `punch` (film captures made bigger and onto the beat), and `feet` LAST (both soles stand where put, the legs lean to them,
  steps with a height and, if wanted, a point to pass through).
- **run_emotes.py -- free,dances [clip,clip]** builds those files' clips and swaps only their blocks into Clips/PartN.luau
  (five files side by side: 25 s for all 91). `run_anims.py` still rewrites everything with drift: not for this.
- Numbers first: `check_anims.check_clip` + `failures(r, True)`, `check_props.py`, `check_motion.py --emotes`. A foot 0.6 studs
  under the floor was a shadowed variable, not a pose.
- **Film every emote on the owner's own slim avatar** (CharacterMesh arms): Groove's arms, copied from Roblox's own clip, slid
  0.8 out of the shoulders, unseen on a block body. Keep an arm's slide outward near nothing.
- Emotes a test profile does not own (VIP throne, Godhood) or that need two: set the body's "Emote" attribute from the server,
  `"clip;servertime;;;;"`, on you and on a bot.
- `VfxMist` was a soft SQUARE (seen behind Jackpot Shuffle): rounded, worn through `REMADE` in Vfx/Tex.luau until the next Fx import.
- The Trial's wisp whited out private cutscenes for a new player: it now waits behind the camera while one plays.
