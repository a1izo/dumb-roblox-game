---
name: look-at-a-room-without-upload
description: A new map room can be seen in a play test with no upload and no EditableMesh (switched off for this game) by drawing its exported triangles from thin WedgeParts (2026-12-23, the clinic)
metadata:
  type: reference
---

EditableMesh now answers "not accessible" in this game (a security setting: the owner's, leave it), and uploads only work from the approved
folder (do not copy files there to get round it). What worked for the Disease death's clinic:

- Import the exported FBX in Blender, keep the faces inside the room's box, write each material's vertices and triangles as a Luau string module.
- In the play test's Client, two WedgeParts a triangle, 0.02 thick, set behind the face. 1,800 triangles took a second or two.
- Pack the scene data with the version number of the import that is in the place, or the whole venue falls back to grey boxes.
- Colours are each material's `fallback` colour in SmoothPlastic: light, shapes, cameras and acting can be judged, surfaces cannot. Say so.
- Let the briefing end before a debug `kill`: a scene that starts under it opens with a second of black.

Related: [[testing-without-sync]], [[vertex-colours-ignored-under-surfaceappearance]].
