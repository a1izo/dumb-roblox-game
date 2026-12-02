---
name: vfx-own-effect-pilot-2026-12
description: 2026-12-01/02 plan 03 pilot (Just As Planned's own effect): what the lobby showed about the aura, how the new effect was built and tested without writing into the place, and the traps (flat Neon pieces, effect-report rules, Studio frame rate, temporary profile)
metadata:
  type: project
---

**What the aura looked like in the real lobby (2026-11-30, the four Godhood emotes):** a cage of flame tongues and white wire loops over
the face on every one; the cutscene grade drained reds to grey-green until the loud beat; New World's own view was white for 2.5 s and its
burst fired at the right fist only; the avatar's hair hid Reaper's Eyes' red eyes; Just As Planned's fist shot sat behind the arm; Final
Breakdown's slam dome covered the body at the throw-back. Frames: `art/export/previews` is not on this machine, the sheets are in the
coordinator's notes folder, not the repo.

**Just As Planned's new effect** is `Presentation/Vfx/Fresh/Planned.luau` (chess board, pieces dropping, threads to the fist, topple at 4.95 s),
called from `EmoteFx/Godhood.luau`; its cameras are in `Shared/Anim/EmoteMeta.luau` (seven shots, front only). It is not in `AURAS`; no Pilot flag.
Meeting (`EmotePolicy.SEATED_PHASES`) gets no floor items, a case gets 3/4 size, Reduce motion gets no fall, topple, ring or shake.

**Traps:**
- A flat Neon piece draws only a silhouette. A dark SmoothPlastic body under a half-clear Neon shell (shell `Rest` attribute) gives a rim.
- The effect report fails "pops in" for a long-lived particle that is born solid or does not shrink away, and "no dark layer" when every layer
  adds light: grow a shard in from nothing and give the laugh a `light = 0` mist. Run the report twice; the first (warm-up) counts extra lights.
- Cameras can be checked before Studio: `review_emote.py --cinema` through a wrapper (the shot list is read from `EmoteMeta`), plus stand-in
  pieces; it caught a right arm filling the frame at 6.8 s.
- A play test of the Studio MCP uses temporary data ("progress will not be saved"), so `allEmotes` and Reduce motion
  (`ProfileRequest {action = "settings", values = {reduceMotion = true}}`) do not persist.
- A running Studio can sit at 15 fps behind another window although `AppActivate` returns True; count frames, and re-check after the play starts.

Related: [[emote-video-capture-2026-11]], [[vfx-booth-and-catalogue]], [[vfx-effect-report]].
