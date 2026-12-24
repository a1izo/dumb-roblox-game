---
name: emote-sounds
description: How the emotes' own sounds and effects are timed to their clips (EmoteCues, emote_moments.py), and why the old sound check called blocked sounds fine
metadata:
  type: reference
---

2026-12-24, the owner: "a bunch missing or not matching the situation". Every emote was silent (EmoteMedia SOUNDS and CUES all
empty). Now:

- `src/shared/EmoteCues.luau` holds each emote's cues `{ at, slot, volume, options }`; the slots (`em...`) are in SoundPicks.
  An emote the owner fills in `EmoteMedia.CUES` plays those instead. Dance music (`EmoteMedia.SOUNDS`) stays the owner's choice.
- The moments come from the clips: `python scripts/emote_moments.py [clip...]` (sole down, hand stops, hands meet). When a clip is
  made again, rerun it and move the row in EmoteCues and the times in `Controllers/EmoteFx`. On 2026-12-24 eighteen effects were
  still on the old clips' times (the high five flashed 0.16 s after the slap, the chip threw crumbs with nobody biting).
- Specs: a cue out of order, past its clip or on a slot with no sound fails, and so does a shop emote with no sound.
- A cue that is only for the first turn of a loop needs `once`; `every = n` for a voice in a short loop.
- Walk It Off's cuts are heard from its effect, the rally's hits from DuoController.

**ContentProvider:PreloadAsync calls every id a success**, a private sound and even a script's id. The old "301 of 301 audio ids play"
proved nothing. A `Sound` parented into the game with `IsLoaded` true is the only proof (AudioCheck does this now). It found
`realmDrone` (89104975703515) blocked: the owner's upload is not shared with this experience, the pick plays instead.

Measuring a clip: play it from 0 in a play test in a SoundGroup at 0.02 and read `PlaybackLoudness` by `TimePosition` every 0.05 s.
Titles lie: "Body Fall Dirt 1" hits 0.5 s in and eight times louder than a step.

**Is a surface built? Look, in a play test** (the curl check answers 406 for everything now): clone the mesh with the SurfaceAppearance
into a lit row far from the map and take a `screen_capture`; white means not built yet. On 2026-12-24 141 of the 142 in
`ServerStorage.DG_PackWaiting` drew, only the Camcorder was white.

Related: [[sound-picks]], [[import-surfaces-white]], [[stuck-texture-packs]], [[play-test-branch-no-sync]].
