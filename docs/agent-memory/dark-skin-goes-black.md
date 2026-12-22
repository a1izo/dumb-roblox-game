---
name: dark-skin-goes-black
description: Brown skin turns pure black (0,0,0) in the dark rooms and cutscenes; it is the colour grade's contrast, not the avatar and not a missing head
metadata:
  type: project
---

Seen 2026-12-22 in the meeting intro and the arrest: Bot4 (skin 8D5E40) and Bot5 (5F3E2A) with featureless black heads and
hands next to a suit lit to about 130. Measured: the pixels are exactly 0. With `DeathsGambitGrade.Contrast` held at 0 the same
faces, eyes and mouths are there. The moods add contrast (meeting 0.2, verdict 0.55) and shots add their own on top.

**Why:** real players have these skins; their character has no face in a scene about them.
**How to apply:** never lighten the skin itself. In a new shot, look at it once with Bot5 in the lead part and give the face a
key or an edge light, or lower the shot's contrast. The moods themselves belong to plan 15 (lights) and are not changed yet.
See [[scene-lamps-and-jumps]].
