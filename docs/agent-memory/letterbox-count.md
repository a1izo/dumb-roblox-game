---
name: letterbox-count
description: Cinema.letterbox counts; every true needs a false on every screen, or the HUD is gone for the rest of the match
metadata:
  type: reference
---

`Cinema.letterbox(true/false)` keeps a count, and while it is above zero the HUD is off (`Screens.hud` attribute `Cinematic`).
Until 2026-12-23 the Manual's page put it up on every screen and took it down only on the victim's, so after any written death
everyone else played on with black bars and no HUD. Test a death as a bystander too, and look at the 30 seconds after it.

A panel in `Screens.panels` is not the HUD: it hides itself on that attribute (UI/MeetingPanel).

- Red light on a person and a red tint together burn the face to one flat red. Keep the red lamps weak (about 2) and tint about
  (255, 176, 166); light the face warm.
- The `cctv` picture (contrast up) turns dark skin into a hole: add Brightness 0.1 and Contrast -0.22 over it.
