---
name: sound-picks-2026-12-25
description: The owner chooses every sound and song on a private listening page; how to read the choices and put them in, the new sound slots, footsteps by floor and weather, dance songs
metadata:
  type: project
---

2026-12-25, the owner: "make an artifact here where you list all sounds give me 3-4 options for each and i choose which one sounds best,
same thing for osts but choose them based on ym spotify".

- **The page**: https://claude.ai/artifact/6YigaJ426QQAASW1MoLajA (private, 402 rows). The choices are in its database, collection `picks`,
  one document a slot: `{ slot, choice, note }`. `choice` is an asset id, `none` (nothing fits, read `note`) or empty (undone). A slot with no
  document keeps what is in the game.
- **Putting a choice in**: `SoundPicks.sfx`, `.music` or `.dances` (Shared/SoundPicks), never Assets.luau. When the slot has an id of the
  owner's own in Assets, add `over = true`. Volumes: bring the clip level with its neighbours; the page plays everything at one loudness.
  `stop` cuts a clip that holds several takes to its first.
- An option on the page is only measured (length, loudness, hits) and named, nobody has heard it. A sound the owner already approved in a
  scene stays until they choose.
- **New slots** (silent before): votes, last ten seconds, phase turn, puzzles, hacking, case file and goal done, notes, lobby candles and
  countdown, rewards, steps, jump, landing, Tokyo's murmur (`Audio/Moments`, `Audio/Footsteps`).
- **Footsteps** replace Roblox's one plastic loop. The floor a ray finds is the unseen Collider, and its `Look` is the main one of the whole floor
  ("Concrete" on Tokyo's soaked road), so hard ground under the open sky is `stepWet` in rain and `stepSoft` in snow.
- `defeat` in Assets has the same id as `winAgency` (a paste slip): the pick replaces it.
- **The library**: only ProSoundEffects, APM and Distrokid Official clips are open to every game. Uploads by other users mostly answer 403,
  and many are ripped from other games: never use them.
- `execute_luau`'s `require` in a play test gets its own copy of a module, not the running game's: its state is empty. Test through
  the remotes.

Related: [[sound-picks]], [[emote-sounds]].
