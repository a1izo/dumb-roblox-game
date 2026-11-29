---
name: phone-fixes-2026-11-29
description: 2026-11-29 phone layout fixes (iPhone 13 sim 749x388) from the eye-check, how a private-copy client was run for the UI, the Vote/Verdict/Outro moods, auras on Write in the Air and the Godhood four; what stays
metadata:
  type: project
---

**Fixed (phones only; desktop branches untouched), pictures in art/export/previews/eyecheck-2026-11-29/phone/:**
- Lobby menu: on a phone the unfolded menu is a 3-column grid that starts right of the thumbstick (UIPadding from `TouchControls.thumbstick()`),
  cells `PHONE_TOUCH` = 62 layout px tall (44.6 px on screen at the smallest phone scale 0.72, 48 at 0.776); no zigzag, so no 2 px overlap. READY and Menu/Close are
  62 tall too. `TouchControls.thumbstick()` reads Roblox's `ThumbstickEnd` ring (+14 px) in TouchGui; the default (no TouchGui yet) is centre 66 px in, 56 up.
  The Roblox thumbstick on this build is the DYNAMIC one: its frame is a huge zone, only the resting ring marks it.
- Shop: the suit row on phones is `compact` (Kit.tabs): unselected tabs are their icon only (min 62 wide), the chosen one keeps its word; all 8 fit, no fade/arrows.
  Tab height 62 on phones (`suitsHeight()`).
- Tip card (Hud.tipPlacement, phone): centred under the banner unless the identity card's lines run further right; then it starts just right of them.
  Not proven by a picture of the overlap case (the forced Ace case had short lines); the 2 captured cases show it centred and clear.

**Still under 44 px on a phone (not fixed):** Tokens.touch = 48 LAYOUT px, so every Kit button is 37 px at scale 0.776 (window Back, Trial/streak/result buttons, Manual name lines,
action chips are fine at 62). A game-wide fix needs a scale-aware touch height in Kit (not a constant); left for its own pass.

**Traps learned:**
- Studio's capture of a phone-sized play viewport is the FULL screen (843x388: safe-area insets each side) while HUD AbsolutePositions live in the inset area (749x330); ScreenGuis with
  IgnoreGuiInset (Modal) have another origin. Pictures are the truth for "is it on screen"; scans only for sizes/overlaps. Mouse tool coordinates ~ capture x * 1.43.
- Running worktree client code in Play: rojo-build `{Folder > Client $path src/client}` to `content\dgx_x.rbxm`, in the Client DM destroy `PlayerScripts.Client` + all DeathsGambit*/DGIntro ScreenGuis,
  `game:GetObjects("rbxasset://dgx_x.rbxm")[1].Client.Parent = PlayerScripts`: the whole copy runs as THE client (no private-module trouble). But `ReplicatedStorage.Shared` stays the place's
  (old) version: a new function in Shared (e.g. TouchSafe) is nil there. To test a changed shared table (LightingPresets mood) run a LocalScript (`Source` is settable from execute_luau in Play) that requires the REAL module and edits the table.
- Menu clicks need `moveTo` twice then `mouseButtonClick`; the first click after a fresh copy is often eaten.
- Debug keys: `setRole {userId, role="Kira"}` + `manualReady` makes you Diavolo; the Manual is the 3rd chip (R key did not open it). On a phone the Manual opens (scrolling body, 404 canvas in 224 window), NameLine rows 37 px.

**Moods:** the old Vote (ambient 22) is near black (faint shapes); 0155b902's Vote (ambient 0.157 resolved, brightness 0.6, contrast .35) reads: chairs, stage ring, lamp, red creep, clearly dimmer than the Meeting (ambient 0.31). Left as is.
Verdict is the line-art death scene (red outline on near black), by design. Outro not reached (forced win skipped it): by numbers OutroAgency ambient .35, OutroHand .15, neither pure black.
A MenuBlur effect left on by an open wheel blurs every mood picture: disable `Lighting.MenuBlur` before judging.

**Auras (lobby, all emotes owned via Debug allEmotes, Emote remote with the base id):** writeAir shows cream swirls + wisps (flame body not obvious), justAsPlanned a teal/grey ring and wisps (its red aura not visible in the grey lobby grade),
reapersEyes a close-up with a pink rim outline. None looks broken; colours are muted by the lobby grade. Not tried: finalBreakdown, newWorld.
Related: [[eyecheck-2026-11-29]], [[mobile-and-perf-2026-11]].
