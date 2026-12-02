# Plan 00: bring the place up to date

Read [RULES.md](RULES.md) first. Needs Studio for all of it. One person; this person becomes the "place keeper" who
also brings later plans' work in the same way.

## Why

Everything in the other plans is judged in the game, and the game is behind the repo. The owner has been told the
place is behind; this plan makes it equal to `main`.

## What is there now (from the notes, 2026-11-30; read the place itself before trusting this)

- Last recorded save: place v668 (2026-11-26), not published. A later session (2026-11-29) played the place and
  found its scripts equal to `main` at commit `8e817825`, but did not save a sync of its own fixes.
- Recorded imports: Maps Agency 43, Maps Campus 38, Models Core 43, Fx 6, Lobby 56, Meeting 9, Scenes 14, Sets 20,
  Tokyo 50. The repo (`src/shared/ImportVersions.luau`) wants **Maps Agency 45** and **Maps Campus 40**; every other
  number already matches.
- Scripts changed on `main` since `8e817825`: `git log --oneline 8e817825..origin/main -- src` (eight commits on
  2026-11-29: eye-check fixes, phone layout and touch heights, phase 12 data, phase 11 lights, phase 13 clocks and
  blinds, the crowd spec).
- If the scripts are synced without the two imports, HQ and the University build as grey boxes. Do both together.

## Steps

1. Open the place. Read every venue's version marker (`DeathsGambitMaps<Venue>_Version_<n>` and the models' markers)
   and compare with `ImportVersions.luau`. Fingerprint the place's scripts against `main` (`place-script-check`).
   Write down what differs. If someone else changed the place since 2026-11-29, stop and ask the owner.
2. Import `art/export/DeathsGambitMaps_Agency.fbx` (v45) and `art/export/DeathsGambitMaps_Campus.fbx` (v40) by the
   Open Cloud route (`imports-by-open-cloud`, `fx-v6-fire-redo` for the request shapes): upload from the main
   checkout, insert into ServerStorage, check the marker, remove the PackageLink, pivot onto the old model's pivot,
   swap, delete the old, share the asset with the universe. Split a file over 20 MB (`run_maps --split`).
3. Sync the scripts to `main` (the rbxm route in `workflow`), then fingerprint again: every script must match.
4. Play test: one match on each of the three maps (debug: `nextMap`, `fillBots`, `startMatch`). Read the output for
   errors. Run the specs from a rojo bundle (`spec-bundle-via-rbxasset`).
5. Look, with stills, at what was never seen in Roblox: HQ's copy room and interview hall pipe stains, the locker
   room's coats and cartons, the University forensic lab's crates and lab coats, a wall clock's hands moving, HQ's
   blinds swaying, the University kitchen's strip lights under the hoods. Note anything broken; do not fix it here
   (14 and 15 own the maps).
6. Save the place (not publish). Write the version number, the asset ids and what was seen into a new note
   (`docs/agent-memory/place-sync-2026-11-30.md`, a line in INDEX.md) and into this plan's Log.

## Done when

- Every marker equals `ImportVersions.luau` and every script equals `main`.
- A match on each map runs with no errors in the output; the specs pass (or each failure is listed with its cause).
- The place is saved, not published, and the note exists.

## Files

Touches the place only, plus notes. No code change, unless a script fails to load: then fix it in its own commit and
say so.

## After this plan

Each later plan ends with "the owner must sync scripts" or "import X". The place keeper does that the same way:
fingerprint, import, sync, play test, save, note.

## Log

| Date | Who | What |
|---|---|---|
| 2026-11-30 | place keeper (negru) | Place already equal to main: all 14 markers match ImportVersions, 615 scripts identical (found by comparing against an rbxmx of main in Studio, no rojo here). Played TaskForceHQ, UniversityCampus, TokyoDistrict with bots: all built, 608 specs 0 failed. Saved v675 (not published). Not seen by eye: step 5 stills (3D needs Studio in front on the owner's screen). Note: place-sync-2026-11-30. |
| 2026-11-30 | place keeper (negru) | Step 5 looked at in play with the owner's go-ahead (Studio in front): HQ copy room (copiers, wall clock with hands drawn), locker room (lockers, cartons on top; coats not clear from this angle), an interview room door, University forensic lab (benches, microscope, skeleton, cabinets, books) all draw cleanly. Not confirmed by eye: pipe stains, whether the clock hand moves, blinds swaying, kitchen strip lights. Stills in the coordinator's notes folder place-stills-2026-11-30. Place saved v676 (not published). |
