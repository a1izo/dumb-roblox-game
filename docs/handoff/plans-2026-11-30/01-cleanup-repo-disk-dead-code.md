# Plan 01: cleanup 1, the repo, the disk and dead code

Read [RULES.md](RULES.md) first. Studio only for the final play test.

## The owner's words

"we need a cleanup session in general theres a lot unused stuff"

## Scope

Everything unused that **no other plan in this folder is working on**. The old effects system (FxKit, Recipes, the
Pilot flags, the old texture sheets) is plan 16, the aura is plans 02 and 03, the death leftovers are plan 04. Do not
delete inside a file another plan owns (README.md lists them).

## A. Disk and git (found 2026-11-30)

1. **Nine old worktrees** in `.claude/worktrees` take 8.8 GB: `audit-match-scenes-96eb11`, `audit-stages-3bc3d2`,
   `campus-react-84a4e7`, `death-loadout`, `diavolo-ryuk-bc9da4`, `motion-report-573df9`, `pilot-ace-101c0e`,
   `strip-silhouette-e1b676`, `watch-match-scenes-670155`. On 2026-11-30 each was clean and fully merged into `main`.
   Check again (`git -C <dir> status --porcelain` empty, `git rev-list --count main..<branch>` 0), then
   `git worktree remove` each and delete its branch.
2. **24 local branches**, all merged into `main` (`git branch --merged main`): the `claude/*` ones above, `m0` to `m9`,
   `art-pass`, `debug-tools`, `overhaul-2`, `pass2-fixes`, `pass2-ui`. Delete them locally.
3. **Two remote branches**, `origin/wip/scene-deaths` and `origin/wip/scene-sets`, merged. Deleting them on GitHub
   changes the shared repo: ask the owner first.
4. **About 1 GB of half-written git packs** (`git count-objects -v` shows "garbage: 23", `tmp_pack_*`). Make sure no
   git process is running (no other session mid-push), then `git gc --prune=now`.
5. **534 MB of review pictures** in `art/export/previews` (untracked, gitignored). Deleting them cannot be undone. List
   the folders with size and date, send the list to the owner, delete only what they agree to.

## B. Dead code and leftovers (check each before deleting)

- Old cutscene modules kept "until the owner approves the rebuild", in `art/scripts/cinema/shots/`: `role_l.py` (old
  RoleAce; approved 2026-11-30), `role_watari_old.py` (old Butler; approved), `role_taskforce.py` (old Operative),
  `meeting_intro.py` (old meeting intro). Careful: `role_operative.py` names `role_taskforce`, `meeting_arrival.py`
  names `meeting_intro`, `role_watari_old.py` names `role_l`. Move any helper still used into the new module first,
  then delete, then check `run_cinema.py -- <Shot> --clear` still gives 0 for RoleAce, RoleButler, RoleOperative,
  MeetingIntro and the exports are unchanged.
- `art/scripts/emotes/wins_old.py`: nothing imports it.
- The wager: its UI was removed 2026-11-16 (`ecbf94f6`) but `Services/WagerService` still starts
  (`src/server/init.server.luau`, `RoundService`). Remove the service, its remotes and specs. Old profiles must still
  load: leave saved fields alone, or add a migration (never edit an old migration).
- Lost souls: `GhostService.luau` has `LOST_SOULS = false` and the code behind it. Remove the code and the flag.
- Orphaned Blender actions in `art/blend/Animations.blend`: Parade March and Not My Problem (removed 2026-11-16). Shared
  file: take your turn (RULES.md).
- Art for things that are gone: the verdict style stills and the other files `verdict-styles-removed` lists as unused;
  any `art/` file nothing in `art/scripts` or `src` names.
- Then a real scan for dead Luau, not just names: modules no `require` reaches from the three entry scripts, functions
  nobody calls, remotes nobody fires, settings nobody reads, Debug panel buttons for removed features. A name search
  on 2026-11-30 found every module named somewhere, so this needs the require graph. **Send the owner the list of
  anything not obviously dead before deleting it.**
- Specs for deleted code go with it.
- `src/shared/Assets.luau`: never edit. If ids in it look unused, list them for the owner.

## C. Docs

- `docs/handoff`: put a first line on each finished or superseded file ("Finished 2026-11-xx" or "Superseded by
  ..."). Do not move files: their paths are cited all over the notes.
- `docs/agent-memory`: notes that describe things that no longer exist (see `deaths-current-state-2026-11-14` for the
  death notes it lists as stale). Fix or delete each, and its INDEX line. Never delete an owner decision.

## Done when

- The worktrees and merged branches are gone, git garbage is cleaned, and the disk freed is written in the Log.
- Every deletion is in the Log (file, why it was unused).
- stylua and selene are clean on changed files, the specs pass in a rojo bundle, and a match plays on one map with no
  errors in the output.

## Log

| Date | Who | What |
|---|---|---|
| 2026-11-30 | a01-cleanup | Gate 1 asked: six questions (the review pictures; 377 MB of them are in git, not only local as A5 says; the two wip branches; the old Operative and meeting intro modules; Fate; the removed verdict styles' props). |
| 2026-12-01 | a01-cleanup | Deleted so far (branch, not pushed). Never imported or required: `role_l.py`, `role_watari_old.py` (both rebuilds approved), `wins_old.py`, `UI/Core/Scope.luau`. Called by nothing: PuzzleKit bits and flipped, Util pick and count, Responsive pick, TitleFonts ids, Paper swap, Builder block, CollisionGroups assign, LobbyPanel readyButton, Life forget, GlyphText atlases, Ransom hide, Pose clear, StoneFigures hold. Named by no code or export: the BoneStool, DiceGame, ShrineDoor and Chip.001 textures. Fired by no client since 2026-10-18: the MapAction remote and Mechanics.init. Lost souls, client half: the objective line, the wisps, the unused jump and duties calls. Docs: 17 handoff files marked finished or superseded; stale agent notes fixed. |
| 2026-12-01 | a01-cleanup | Gate 1 answered, the owner's exact words "yes to all", to these recommendations as the coordinator listed them: (1) "Old cutscene pictures and videos on this PC (181 MB): delete them. This is permanent." (2) "Pictures in the shared project (377 MB): keep them, removing only those of props that no longer exist." (3) "negru's two old GitHub branches: delete them and tell negru. Everything in them is already in the main version." (4) "Old Operative scene and meeting intro files: keep them until you approve the new versions." (5) "Leftover code for Fate's card draw: delete it." (6) "Six leftover verdict props: leave them until their model file is rebuilt anyway." |
| 2026-12-01 | a01-cleanup | Answer 5 done: `Shared/Fate.luau`, its tests (the Ledger's tests kept, the file is now `Ledger.spec.luau`), `Rarity.fateGroup` (only Fate read it) and the `Fate` remote are gone. The "fate" request ShopService still ignores is plan 18's file. |
| 2026-12-01 | a01-cleanup | Answer 2 done: 20 review pictures of props that are in no catalog and have no builder removed from git (`art/export/previews/prop_*.png`: BoneStool, BreakerPanel, DiceGame, HatCap, HatCirclet, HatCowl, HatDiavolo, HatGraveSilk, HatTopper, HatTrench, HoodPickup, Hydrant, MeetingTable, Notebook, ShrineDoor, StoneNotebook, SuitHandL, SuitHandR, TipBox, VendingMachine; 7.2 MB). The other pictures in git stay. |
| 2026-12-01 | a01-cleanup | Answers 1 and 3 done, confirmed by the owner in this session too ("Yes, delete" to both). Deleted for good from the main checkout's `art/export/previews`, all untracked, re-checked just before: `cinema/` 308 files 177.5 MB, `anims/` 11 videos 2.8 MB, `_st.png` 0.3 MB (180.7 MB freed). Deleted on GitHub: `wip/scene-deaths` (was 98a46c3d) and `wip/scene-sets` (was 0da3e12b), both with 0 commits outside main; negru to be told by the owner. The rest of part A (worktrees, local branches, git gc) is still held. |
| 2026-12-01 | a01-cleanup | Part A done, confirmed by the owner in this session ("Yes, clean up"). Nine old worktrees removed (each clean and an ancestor of main, re-checked just before: audit-match-scenes-96eb11, audit-stages-3bc3d2, campus-react-84a4e7, death-loadout, diavolo-ryuk-bc9da4, motion-report-573df9, pilot-ace-101c0e, strip-silhouette-e1b676, watch-match-scenes-670155); with them went files that were not in git: 77 pictures and videos from 2026-11-15 and a Blender backup (campus-react), 2 cutscene files, a backup and a copy of the R6 rig that is byte-identical to the main checkout's (pilot-ace), and pycache. 24 local branches deleted, all merged into main: those nine worktrees' branches, art-pass, debug-tools, m0-foundations to m9-polish, overhaul-2, pass2-fixes, pass2-ui. Left: main, the five sub-session branches and a19-push-pass (plan 19's, not on this plan's list). `git gc --prune=now` ran with no git process active. Freed in the repo folder: worktrees 14,294 MB to 5,333 MB, `.git` 9,806 MB to 5,619 MB (1.0 GiB of half-written pack garbage and 1.4 GiB of loose objects gone, packs 7.2 to 5.5 GiB), about 13.2 GB in all; with the 180.7 MB of old pictures before it. The drive's own free space read 34.5 GB before and 25.9 GB after: something else on the drive grew by more than that in the meantime (not from this repo). |
| 2026-12-01 | a01-cleanup | The four orphaned Blender actions (paradeMarch, paradeMarchWalk, notMyProblem, notMyProblemWalk) are out of `art/blend/Animations.blend`, under the lock the coordinator took in 37aada66: one save of main's own blend, same compression, no .blend1. Checked by reopening it: 257 actions became 253, the rest unchanged (frame ranges, fake users), objects and scenes unchanged, and every remaining action exports as a clip. No export run; no clip file changed. |
| 2026-12-22 | a1izo: coordinator | Done, finished here after the session was stopped. Deleted (out of the game since 2026-11-16): `WagerService`, `Shared/Wager`, `Wager.spec`, the `Wager` remote and its calls; the server half of the lost souls in `GhostService` with the unused `jump` and `collect` requests; the `duties`, `wagerCoins`, `wagersWon` stats; `Match.nearestArea`; stale README lines. Saved profiles keep their old `duties` field. The reward lines go with plan 18. Checks: 601 specs passed, 0 failed (608 before, less the 7 wager specs); a full match on Bureau HQ with the branch swapped in: death, ghost, haunt, lobby and back, a vote, a real ending, no errors of ours; `run_cinema --clear` 0 problems for RoleAce, RoleButler, RoleOperative, MeetingIntro. |
