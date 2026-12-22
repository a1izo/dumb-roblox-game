---
name: studio-play-test-spec-and-client-copy
description: 2026-12-01 recipe that worked: run the repo's pure specs in a Play test's Server datamodel from a bundle with its own Shared root, and run a worktree's whole client (with its Shared) in Play to look at UI; the traps (content folder of the RUNNING Studio, Net recreates remotes, LocalScript _G, mouse coordinates)
metadata:
  type: reference
---

**Specs, never in the Edit datamodel.** `Net.luau`, required in a server context, destroys and recreates `ReplicatedStorage.LGameRemotes`:
loading specs in Edit would write into the shared Team Create place. Start a Play test, then in the **Server** datamodel:
bundle = `rojo build` of a scratch folder holding a copy of `src/shared`, `src/server/Data`, `TestRunner` and the pure specs, with every
`ReplicatedStorage:WaitForChild("Shared")` rewritten to `script:FindFirstAncestor("DGSpecsRoot"):WaitForChild("Shared")` (root named
`DGSpecsRoot`). `game:GetObjects("rbxasset://<name>.rbxm")[1]`, `require(root.Server.Tests.TestRunner).run(root.Server.Tests)` inside
`task.spawn`, log lines collected with `LogService.MessageOut`, read from `_G` in a second call (a call must finish in about 4 s).
Build the same bundle from `git archive origin/main src` as the baseline. Specs that need Services, Maps, ModelLibrary, StarterPlayer or
workspace are left out (about 45 of 70 are pure). 2026-12-01: 400 passed on the premium branch, 371 on main's same subset.

**The .rbxm goes in the content folder of the RUNNING Studio**, not the newest version folder (`Get-Process RobloxStudioBeta` shows
the path; 2026-12-01 they differed). Delete the bundles afterwards, stop the Play test, confirm `get_studio_state` says Edit.

**A worktree's client in Play (to look at UI).** `rojo build` `{ Folder DGX: Client = src/client, Shared = src/shared }`; in the Client
datamodel destroy `PlayerScripts.Client`, every `DeathsGambit*` and `DGIntro` ScreenGui and the place's `ReplicatedStorage.Shared`, then
parent the copy's Shared to ReplicatedStorage and its Client to PlayerScripts: it runs as THE client with its own Shared. The place's
server is still the old one, so inject a profile from the client (`ClientState.profile.passes = {...}`, `ClientState.ProfileChanged:Fire`).
- `execute_luau` modules are private copies. To reach the game's real modules, put a `LocalScript` in PlayerScripts with `Source` set
  (it runs); its `_G` is NOT the one `execute_luau` sees: report through `script:SetAttribute`.
- A fake match for the Manual: set `ClientState.public` (`active`, `phase = "Investigation"`, `players = { { userId, alive = true } }`)
  and `ClientState.private` (`inMatch`, `role = "Kira"`, `deaths`, `plainCauses`), fire `PrivateChanged`, then `Router.open("grimoire")`;
  repeat for a few seconds, the server's pushes overwrite it.
- `mouse_input` coordinates are not the capture's: here x_mouse = (x_capture + 7) / 1.24 and y_mouse = (y_capture + 49) / 1.93; click a
  known card first to check the mapping. The first click often picks a neighbour.
- Check 60 fps (a 2 s `RenderStepped` count) before any still; with Studio behind another window a capture shows no 3D.
Related: [[spec-bundle-via-rbxasset]], [[studio-mcp-play-test-traps]], [[phone-fixes-2026-11-29]].
