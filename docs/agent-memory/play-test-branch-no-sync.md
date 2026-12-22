---
name: play-test-branch-no-sync
description: Run a branch's server AND client inside a play test of the real place with no sync (rbxm in Studio's content folder, swap in both play datamodels), verified 2026-12-01, with the traps
metadata:
  type: reference
---

Worked on 2026-12-01 (plan 19). Nothing is written to the place: stopping play throws it all away. Extends
[[spec-bundle-via-rbxasset]] and [[phone-fixes-2026-11-29]] to the server.

1. `rojo build` a Folder holding `Shared`, `Server`, `Client` ($path src/...) into `<newest Studio>\content\x.rbxm`
   (a new name per build; rojo needs an aftman.toml above the folder). Check first that the place's scripts equal the
   branch's base ([[place-script-check]]).
2. Play. Server datamodel: `GetObjects("rbxasset://x.rbxm")`, destroy `ServerScriptService.Server`, wait, destroy
   workspace `LGameLobby`/`LGameMap`, the `LBotCharacter` models and the two LGame chat channels, replace
   `ReplicatedStorage.Shared`, parent the new `Server`. It boots like a fresh server (391 models found again).
3. Client datamodel: destroy `PlayerScripts.Client` and the DeathsGambit*/DG* ScreenGuis, replace
   `ReplicatedStorage.Shared`, parent the new `Client`. Disable `DGIntro` and `DGLoading`. This call can end in
   "Target is not reachable" and still have run: look before repeating it.
4. Delete the .rbxm from the content folder, stop play, confirm Edit.

Traps:
- The boot's own spec run dies of "Script timeout" (it does with main's code too). Run the specs after, one file per
  thread: `TestRunner.run({ GetChildren = function() return { spec } end })`, summing its printed counts.
- Do that BEFORE or AFTER a match, never during one: after the full run in mid-match the client got no more State
  events ("invocation queue exhausted for State"), probably a spec that rebuilds the remotes.
- `require` of a copy of a UI module (to call something private) rebuilds the screen guis and wipes the HUD. Redo the
  client swap afterwards.
- Bots are not Players: they never have head tags. For a picture of tags, a clone of NameTags with `build` exported
  draws the real tag over them (then redo the client swap).
- The Manual's 20 s death does not come while the debug pause is on.
- Studio read 15 fps (not in front) and `screen_capture` still drew the 3D world, unlike 2026-11-14
  ([[studio-mcp-play-test-traps]]): take one capture before giving up on stills.
- Phone layout with no device emulator: Workspace attribute `DGForceDevice = "phone"`, then set every `DeviceScale`
  UIScale to viewport width / 965 (an iPhone held sideways in design pixels).
