---
name: studio-recordings-lie
description: Studio's video recorder crushes dark areas, and a test bundle is cached under its name until play restarts
metadata:
  type: project
---

2026-12-22, two hours lost to each: `video_capture` comes out much darker than the game in dark scenes (suits and floors go fully
black). Judge light with `screen_capture`; brighten a recording (ffmpeg `eq=gamma=1.4`) before showing it to the owner and say so.
`GetObjects("rbxasset://name.rbxm")` keeps the first file it read under that name: give a rebuilt bundle a new name and restart play,
or the test shows the old version.
Far sets need warming: `CameraDirector.warm(ShotPlayer.opening(shot))` about 9 s before a preview, else the first seconds are black
(see [[far-camera-jump-black-frames]]). Start the recorder before the play call, not after.
