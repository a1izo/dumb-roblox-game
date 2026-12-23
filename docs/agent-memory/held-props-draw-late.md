---
name: held-props-draw-late
description: A prop swapped in a hand mid shot is missing for a fifth of a second and its picture is black for three; how both were fixed (2026-12-23)
metadata:
  type: project
---

Seen on the gloves of "and I.. am.." (shot DeathSnap), which change model at the snap.

- **Black for its first three seconds.** A picture nothing has drawn yet comes up as its smallest size first, and an atlas's
  smallest size is black. `ShotPlayer.warm` keeps a speck of every prop in view while the book is written in; since 2026-12-23
  it does that for what actors hold (`actor.props`), not only for what stands about. `PreloadAsync` alone did not help.
- **A bare hand between two models.** The new one takes about 0.2 s to appear. Let the old one stay on that long:
  `hold(A, t1=T + 0.2)`, `hold(B, t0=T)`.
- **Lamps that "went out" at a cut** were on, only far too weak beside the shot before. Test it live before looking for a bug:
  raise `Brightness` to 20 on the enabled ShotLamps and watch the recording.
- `shot.event(t, "line", words=[["I", 0.0], ...])`: the key is `words`. With `text` nothing shows and nothing complains.
- `emitter:FastForward()` is not allowed to our scripts; use `Emit`.

Related: [[cutscene-pipeline]], [[import-surfaces-white]].
