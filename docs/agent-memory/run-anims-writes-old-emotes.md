---
name: run-anims-writes-old-emotes
description: run_anims.py --add rewrites every Clips/PartN.luau from Animations.blend, which holds OLD emotes since 2026-12-24; check out the Clips folder after it (2026-12-24)
metadata:
  type: project
---

The emotes were redone through `run_emotes.py`, which swaps blocks straight into `src/shared/Anim/Clips/PartN.luau` and does
not save them in `Animations.blend`. So `run_anims.py -- --add <Clip>` for a cutscene writes about 90 old emotes back over the
good ones (and drops clips such as winFollowers).

- After any `--add` for a cutscene: `git checkout HEAD -- src/shared/Anim/Clips`. The cutscene's own clips live in
  `src/shared/Cinema/Acting/`, so nothing of it is lost.
- **Freshly uploaded pictures can fail to load for some minutes** though Roblox lists them as approved: the open metro car
  drew solid black in one take and right in the next. Ask `ContentProvider:GetAssetFetchStatus` before judging a black prop.
- **Metal and lit windows for the metro station** are baked dark (steel about 90 of 255): its lamps stand right over the cars
  and bleach a paler steel to white, as they did the lifts.

Related: [[emotes-on-groove-2026-12]], [[props-remake-2026-12]], [[new-props-black-at-first]].
