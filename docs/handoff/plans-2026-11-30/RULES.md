# Rules for every plan in this folder

Read this before you start any plan from [README.md](README.md). The plans are written for agents and for people;
"you" is whoever carries the plan out. "The owner" means the game's owners: a1izo, who gave the answers these plans
come from, and their partner negru. Send gate pictures to whichever of them gave you the plan, and they settle it
between them. Write to them in plain words: they read results, not code.

## Read first

Everyone:
- `CLAUDE.md`, then `docs/agent-memory/README.md` and `INDEX.md`. From the index at least: `owner-answers-2026-11-30`,
  `workflow`, `protect-user-assets-edits`, `owner-rejected-changes`, `parallel-agent-merges`, `windows-lf-endings`,
  `studio-mcp`, `studio-mcp-play-test-traps`, `place-script-check`, `imports-by-open-cloud`.

Cutscene plans (04 to 13):
- `cutscene-pipeline` (first), `cutscene-quality-bar` (every round of the owner's feedback so far), `animation-bar`,
  `cutscene-footwork`, `cutscene-life-layer`, the `r6-*` notes, `held-camera-and-sides`, `studio-cutscene-testing`,
  `debug-cutscene-gallery`, `fast-run-launcher`, `review-stills`, `motion-report`, `spacing-strip`, `shape-lint`.
- `docs/handoff/animation-cutscene-plan-2026-11-13.md`, Part 3 (the loop: watch, one sentence, a real reference
  watched frame by frame, key poses, shoot, time, light, effects, checks, watch in the game, report).

Effects plans (02, 03, 16, and the effects inside 04 to 10):
- `docs/vfx.md` (house rules, how to test, the flag table), `docs/emotes.md`,
  `docs/handoff/vfx-rework-plan-2026-11-16.md` (Part 3 is the bar; "Decided by the owner": shop effects in full colour),
  the notes `vfx-booth-and-catalogue`, `vfx-effect-report`, `texture-check`, `vfx-pilot-redo-traps`,
  `vfx-oneshot-sheet-life`, `vfx-moment-envelope`, `vfx-palette-ramps`.

Map plans (14, 15):
- `own-furniture-2026-11`, `props-blend-can-be-stale`, `export-restores-binaries`, `mesh-triangle-limit`,
  `check-v2-reach`, `collision-matches-drawing`, `maps-not-symmetrical`, `floor-change-walls`, `lighting-rework-2026-11`,
  `lighting-sweep-2026-11`, `bounce-lights-are-the-flat-wash`, `docs/handoff/graphics-and-crowd-plan-2026-11-13.md`.

## The lesson of November: the checks are a floor, the owner's eye is the bar

The deaths and the win cutscenes were redone through the whole workflow in November. They passed the motion report,
the strips, the lints and the effect report, and the owner still says "they still suck". So every revamp in this
folder works like this:

1. **Say what is wrong before you build.** Watch the current version in the game. Write down, with stills and times,
   what reads badly and what the reference has that ours lacks. Send that list to the owner and let them correct it.
   Their correction is the brief.
2. **One piece first.** Build the first piece only (the plan names it), show it to the owner from the game (stills
   or a short video from the place, not a Blender preview) and wait for a yes before the rest.
3. **Two turn-downs and stop.** If the owner turns the same piece down twice, stop and report what you tried.
4. Passing a check never makes something done. Looking at it in the game, and the owner's yes, does.

## Working rules

- Never stage, format or check out `src/shared/Assets.luau` (it holds the owner's own music ids), and never touch
  `art/rig`. Add files by name, never `git add -A` or `git add .`.
- Someone else pushes to `main` all day. Before a commit, check for `MERGE_HEAD` and conflict markers; fetch and merge
  before a push; after a merge, rebuild generated binaries as `parallel-agent-merges` says.
- Luau, Python and docs work goes in your own git worktree. Exports that need files git does not track (the blends,
  `art/export`) run in the main checkout, and an upload is only accepted from the main checkout's `art/export`.
- Python here writes CRLF unless told otherwise: `newline="\n"`. Run stylua and selene on the files you changed only.
  After any player-facing text change run `scripts/check_terms.py`; UI text follows `ui-text-style`.
- One piece, one commit. The message ends with what the owner must do to see it (a script sync; an import, with the
  file and its version).
- Never publish the place. Change the place (imports, script syncs, saving) only by the route plan 00 uses, and only
  one person at a time.
- Never re-add anything in `owner-rejected-changes`. Never change RoleMuerto. RoleAce and RoleButler are approved:
  only plan 13 touches them, and only to add beats.
- No emojis anywhere. Effects: no ink (no splatters, blots or drips of it), no `Trail` instances, never hide another
  player, a full-screen flash only for the player it belongs to, nothing that shakes, flashes or spins under Reduce
  motion.
- Effect textures may be made by our scripts, taken from free texture packs (free for use in a game; write the source
  and licence next to the file) or AI-generated (owner, 2026-11-30). Every texture still passes `check_textures` and
  the eye.
- Never buy anything with real Robux. Studio's test purchases are free; creating passes or products on Roblox needs the
  owner's yes.
- If the new version is not clearly better than the old, keep the old and say so.
- Say plainly what you did not check and what you did not see in the game.
- Something learned that will matter next time goes into `docs/agent-memory` (one fact per file, a line in `INDEX.md`).
- When you finish (or stop), set your plan's State in README.md's table and add a line to the Log at the bottom of
  your plan.

## Shared files: one person at a time

These are rebuilt as a whole, so two people rebuilding one at the same time lose each other's work. Before you
rebuild one, take it on the board in [LOCKS.md](LOCKS.md) (your coordinator does this), pull `main`, build, commit,
push straight away, then free it there. `LOCKS.md` is also where anyone asks the place keeper to bring merged work into
the place.

| Shared file | What it is | Plans that rebuild it | How to share it |
|---|---|---|---|
| The place | The Roblox place: imports, script syncs, saves | 00, and any plan bringing its work in | One person at a time; never during another's import |
| `art/blend/Animations.blend` | Every acted clip (`run_anims.py`) | 01, 04, 05, 06, 07, 08 to 10 (if they act bodies), 11, 12, 13 | Keep main's blend after a merge and re-run `run_anims.py -- --add <your clips>`; commit only your clips' blocks (`win-cutscenes-redo-2026-11-24` shows how) |
| Scenes venue | The death scenes' sets (`MapsScenes`) | 05, 06 | Export, import and push in one go |
| Sets venue | The win rooms (`MapsSets`) | 07 | Same |
| Map venues and `art/scripts/maps` code | `MapsAgency`, `MapsCampus`, `MapsTokyo` and the shared builders | 14, 15 | 15 starts after 14 is merged |
| Core props file | Ryuk, the Bureau badge, suits (`ModelsCore`) | 11, 12 (only if the badge model changes) | Same as a venue |
| Fx props file | Effect textures and shapes (`ModelsFx`) | 02, 03, 04 to 07 (only for a new texture), 16 | Prefer the textures already in it; one Fx version bump at a time |
| `src/client/Controllers/EmoteFx/init.luau` | The aura table (`AURAS`, `LEVEL`) | 02, 03 | Small edits; merge carefully; whoever finishes second deletes the aura |
| `UI/ShopPanel.luau`, `Shared/Cosmetics.luau`, `Shared/Products.luau` | The shop screen, the item list, the Robux products | 04 (tab name), 18, 19 | Small edits; merge carefully |

## Reporting

At the end (or at each gate) write to the owner in plain words: what changed, pictures from the game, what you did
not see, what they must do to see it, what is next. No code in the report unless they ask.
