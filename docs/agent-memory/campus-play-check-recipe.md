---
name: campus-play-check-recipe
description: How to look at a venue's real rooms through the Studio MCP (2026-11-30): Debug preview with a mapId, +3000 z, screen_capture with a camera in Play; and how to export one venue from a worktree
metadata:
  type: reference
---

- Studio in front (AppActivate its pid), start Play, wait about 6 s, then from the Client `ReplicatedStorage.LGameRemotes.Debug:FireServer("preview", {mapId = "UniversityCampus"})` with NO match running (a `startMatch` picks HQ, not the University). The previewed map sits at +3000 z (map z -78 is world 2922). Hide `PlayerGui` ScreenGuis locally to clear the lobby panels. `screen_capture` with `camera_position` and `look_at_position` works in Play and shows 3D at 60 fps; one capture per call (two at once timed out).
- In Edit, the place holds only the bare map meshes (imported at about x +108, y +2012.5, z +2): no lamps or props, so interiors are black.
- A venue export needs `art/source` (only in the main checkout): pull there, copy the changed code files in, run `run_maps.py -- <Venue> --export` (no `--retexture` needed: only missing textures are made, so a new material gets just its own), copy the changed tracked outputs (blend, FBX, Scenes init.luau, ImportVersions, new textures) back to the worktree, `git checkout --` them in main, commit from the worktree.
- Terrazzo is shared by Agency and Tokyo: a Campus-only finish needs its own material (TerrazzoPolished), not an edit of "Terrazzo".
