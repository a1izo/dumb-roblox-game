---
name: emote-video-capture-2026-11
description: 2026-11-30 how to record a lobby emote with the Studio MCP's video_capture and cut frames with ffmpeg; the clip's second 0 in the video; what a second camera does and does not show
metadata:
  type: reference
---

`video_capture` records an emote far better than stills (a still lands 3 to 8 s late). In one message, in this order:
`video_capture` start (Client), `execute_luau` (Client: `task.wait(1)`,
`ReplicatedStorage.LGameRemotes.Emote:FireServer("<clip>")`, `task.wait(clip length + 2)`), `video_capture` stop. The
result gives the mp4 under `%LOCALAPPDATA%\Roblox\tmp-capture-storage`; copy it out at once. ffmpeg is installed on
a1izo's computer.

- With that `task.wait(1)`, the clip's second 0 fell at about video second 1.17 (check it on the first camera cut:
  `ffmpeg -vf "select='gt(scene,0.12)',showinfo"`).
- Frame sheet: `ffmpeg -ss 1.17 -t <seconds> -i x.mp4 -vf "fps=1/0.4:round=up,scale=468:-2,tile=4x4" -frames:v 1 s.jpg`.
- Own view of a Godhood emote includes the private cutscene (the place's own client; no private copy needed when the
  place's scripts match main, see [[place-script-check]]).
- A second camera (a `BindToRenderStep` at `Enum.RenderPriority.Last.Value + 50` that sets CFrame and FOV and hides
  every ScreenGui and camera PostEffect) is NOT a clean bystander view: the cutscene's lens zooms and some of its colour
  still showed through. Say so with such pictures.
- Studio must be in front (60 fps count first). `AppActivate` returned True while another app stayed on top: ask the
  person to click the window.

Related: [[studio-mcp-play-test-traps]], [[vfx-rollout-4f]].
