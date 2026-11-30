---
name: place-sync-2026-11-30
description: Plan 00 result (2026-11-30): the place already equalled main (613+2 scripts, all 14 markers); play test of all three maps clean; saved v675; how the check was done without rojo
metadata:
  type: project
---

State found on 2026-11-30 (place keeper, negru's machine, Studio opened minimised by `RobloxStudioBeta.exe -task EditPlace`,
no other Studio or Roblox running):
- Every import marker equalled `ImportVersions.luau` already (Maps Agency 45, Campus 40, Lobby 56, Meeting 9, Scenes A-D 14,
  Sets 20, Tokyo A/B 50; Models Agency 18, Campus 16, Core 43, Fx 6, Lobby 24, Meeting 6, Tokyo 24). Someone had imported
  the two newest maps and synced the scripts since the 2026-11-26 notes, so nothing had to be imported or synced.
- Every place script except `Shared.Assets` equalled main at c78fe2bc (615 files).
- Play test: one match each on TaskForceHQ, UniversityCampus, TokyoDistrict by the Debug remote from the Client
  (endMatch, nextMap, fillBots 6, startMatch): all three built (3109 / 4940 / 7448 parts), 608 specs passed, 0 failed.
  Output noise that is not new: Studio DataStore 403s, sound 89104975703515 "not approved for the requester",
  PrintsAgency/Notes/Campus/Tokyo textures "do not load" ([[stuck-texture-packs]]), the Mechanics spec's deliberate "Broken"
  errors, "VFX moment gather failed" from the VfxMoment spec's own negative test. One map warning: Campus "Exam HQ
  Switchboard: the screen can be seen from fewer than 3 of 8 sides" (plan 15's).
- Saved to Roblox (Team Create), not published: place version 675; after the ink folders were deleted (below) and the stills, v676.

**How to fingerprint with no rojo on the machine (this machine has none):** `git show <ref>:<file>` every src script
into one .rbxmx (ModuleScript/Script/LocalScript items named by their place path, Source in CDATA), write it to
`<newest Studio>\content\dg_main.rbxmx`, then in Studio `game:GetObjects("rbxasset://dg_main.rbxmx")` (0.2 s for 8.7 MB)
and compare each place script's `.Source` string to it. No hashes needed. The same file is the sync source: copy `.Source`
with `ScriptEditorService:UpdateSourceAsync`. Delete the dg_*.rbxmx from the content folder when done. `init.server` and
`init.client` of Server and Client are keyed with a trailing "/" by the generator; they are the folder's own script.
**Plan 17 (owner said "Delete the folder", 2026-11-30):** ReplicatedStorage.InkboundAssets (old InkboundModels, 55 meshes incl. Tex_InkSplat1-3, Tex_InkDrop) and the empty ServerStorage.InkboundAssets were deleted from the place; Core InkPad kept. To look at a room with the screen: Studio in front (SetForegroundWindow by PID), play, skipTo Investigation, pause, then a Client BindToRenderStep that sets a Scriptable camera from _G.camTarget; map world coords = layout coords with z + 3000 for HQ and Campus; screen_capture needs capture_id.

**Campus v41 (2026-11-30, place v677):** imported as asset 139329444683321 (shared with the universe), cubes lined up on the old model, old v40 deleted; the three changed scripts copied from an rbxmx of main c025879a; every script equals main; Campus match plays, forensic lab still draws well, texture check now 1 of 1 loads.
