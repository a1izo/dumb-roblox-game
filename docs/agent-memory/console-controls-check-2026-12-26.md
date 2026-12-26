---
name: console-controls-check-2026-12-26
description: Console was switched on for the live game on 2026-12-26; what was checked with an emulated Xbox and why Studio's simulated buttons prove nothing about a controller
metadata:
  type: project
---

`consoleEnabled` is on (PATCH /cloud/v2/universes/10767766818?updateMask=consoleEnabled), at the owner's word, for a play test with friends.
Studio's `SetDeviceAsync("xbox")` shows the lobby at 1920 x 1080 with nothing cut off (put it back with `"default"`).

**Not proven:** `user_keyboard_input` sends ButtonA and the D-pad as `UserInputType.Keyboard`, so Roblox's own menu navigation never sees them.
VirtualInputManager is locked. Only a real controller or Studio's Controller Emulator window can show it.
**Suspect:** D-pad left (emote wheel), right (notes) and up (Controllers/TabView) are bound with ContextActionService at the default priority
even while a menu button is selected, so they may act instead of moving the selection. The left stick is not bound that way. Fix if a
real controller shows it: return Pass for those keys while `GuiService.SelectedObject` is set.
