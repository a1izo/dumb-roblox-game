---
name: new-props-black-at-first
description: A cutscene's props drew solid black for their first 2 to 6 seconds in every session; ShotPlayer.warm shows a speck of each during the book (2026-12-23)
metadata:
  type: project
---

A prop wearing `MeshPart.TextureID` that no camera has shown yet draws black until its picture is ready, however early
`ContentProvider:PreloadAsync` fetched it (seen in A Broken Heart: table, dome and heart, one after the other).

- `ShotPlayer.warm(shot, seconds)` keeps an 0.08 stud copy of each of the shot's props in the view, under the lower bar.
  `Presenters/Death` calls it while the book is written. With it nothing was black from the first frame.
- A scene death says which shot it plays: `return { ..., shot = SHOT }`, and `room = true` when it plays in the real
  cutscene rooms (then the book also warms that room's lamps, not the scenes' empty origin).
- **Glass:** `Enum.Material.Glass` bends what stands behind it into dark lumps. A wine glass reads better as
  SmoothPlastic, transparency 0.75, reflectance 0.25.
- **`Studio video_capture` records the sound too:** `ffmpeg -af volumedetect` on the mp4, and clips can go to the owner with it.

Related: [[import-surfaces-white]], [[far-camera-jump-black-frames]].
