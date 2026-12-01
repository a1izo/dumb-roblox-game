---
name: dead-code-scan-2026-12
description: How to tell dead code from live code here (require graph with the by-name loaders, test hooks that look dead), and that most of art/export/previews is tracked in git
metadata:
  type: reference
---

Found 2026-11-30 to 2026-12-01 (plan 01).

- **A name search proves little.** Walk the requires from the four scripts that run by themselves (`server/init`,
  `client/init`, `first/Cover`, `character/Animate`) over `rojo sourcemap`. These load by name, so add their edges by
  hand: `Anim/Clips/init` (parts), `Tasks/PuzzleSet` (puzzles), `UI/TaskScreen` (puzzle views), `Maps/SceneBuilder`
  (venue scenes), `Maps/Mechanics` (by map id), `RoundService` and `ShotPlayer` (Cinema/Shots), `Anim/ClipPlayer`
  (Cinema/Acting), `Presentation/Cutscenes` (presenters), `SceneDeaths/init` (its MODULES table), `EmoteFx/init`
  (families), `Vfx/Catalog` (by path). Names in `Assets.luau` are often built from a prefix (`"inv_" .. mapId`,
  `"AppleSpin" .. k`).
- **A function with no caller in `src` may be a test hook**, run from the command bar or by `docs/handoff/harness`
  (`DuoService.partner`, `rallyOf`, `asked`; `DiveController.diving`, `brake`; `StrollWalker.cameraTurned`; the
  `state()`, `count()`, `isActive()` readers; `FxBooth.reportAll`). Read the comment above it before deleting.
- **`art/export/previews` is only partly untracked.** `cinema/`, `anims/`, `emotes/`, `wins/` and `_*` are ignored;
  the loose prop, map and sheet pictures and `vfx/`, `badge/`, `deaths/` are in git (377 MB on 2026-11-30), so
  deleting them is a change to the shared repo and frees nothing in `.git`.

**How to apply:** scan before deleting, and ask the owner about anything that is not plainly dead.
