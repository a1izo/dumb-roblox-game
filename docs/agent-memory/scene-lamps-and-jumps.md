---
name: scene-lamps-and-jumps
description: Four traps found building Voted out and Diavolo's ending (2026-12-22), shadowed scene lamps are about 3x dimmer, the war room's balcony, bodies that must jump on a cut, a bot's wardrobe copy
metadata:
  type: reference
---

- **A shot's lamp with shadows (the default of `shot.light("spot")`) lights about a third of the same lamp without.** Blender
  does not show it. Key lamps that read right in the stills need 2.5 to 3 times the brightness in the game.
- **The war room has a balcony floor at y 12, 3.5 studs deep, round the walls** (not along the screen). A lamp above it lights
  nothing under it: at the records door hang it at x 24.4 or less, or under 11.
- **A body that has to be elsewhere after a cut:** key its path at `cut - 0.001` and again at `cut`. The exporter keeps both
  (`_path_lines(..., cuts)`), so it jumps on the cut. Keyed at 30 a second only, it slid for a frame.
- **The verdict and ending phases are nearly black.** A scene played in them holds its own room light:
  `LightingController.hold("RoomScene")` before, `hold(nil)` after. The big screen goes off with `fx "screen"`.
- **Turning a head:** plus is the body's left. Work it out with `local_of` (`atan2(-lx, -lz)`), never by eye: the arrest's
  witnesses looked away from the suspect for a day.
- Bots stood in scenes in their own clothes, with the real body showing behind: the copy kept for the map intros
  (`LOwnLooks`) still carried the bot's tag. Copies of a body lose their tags now.

Related: [[lights-for-the-painted-suit]], [[shadow-lamps-ceiling-clearance]], [[cutscene-pipeline]].
