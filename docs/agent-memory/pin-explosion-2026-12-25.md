---
name: pin-explosion-2026-12-25
description: The pin win's explosion remade (Vfx/Fresh/Blast); how a fireball is built from our sheets, and why big sheets must be warmed up first
metadata:
  type: project
---

The owner asked for this one effect to be remade and shown before and after, nothing else. `Vfx/Fresh/Blast.luau`, played by `ACTS.blast`
in `WinCinema` for `pin` and `pinBureau`. The owner saw it on 2026-12-25 and said to publish it and to go on improving the graphics without waiting
for approval.

What worked, for the next fire or explosion:

- **Warm the pictures up.** The first time an 8 x 8 sheet is drawn, Roblox shows its smallest version for up to half a second: every
  billow is a flat coloured square. `PreloadAsync` alone is not enough; draw each sheet once, at 0.995 transparency in front of the
  camera, seconds ahead (`Blast.warm`).
- **Billows, not glow.** VfxSmokePuff with `light` about 0.1, `bright` about 2.3 and a colour that runs white, yellow, orange, red,
  brown hides what is behind it, so it reads as a body of fire. Additive fire (`light` 1) piles up to flat white.
- **Three throws that cool at different speeds** put hot and cold side by side. One colour for all of it is a flat sheet.
- Yellow under this scene's grade turns olive: keep the second colour orange (255,146,46), not yellow.
- Keep it 10 studs or more clear of the camera (throw is about speed / drag). Large stones near the lens look like black blocks.
- Burning pieces: a glow trail plus thin smoke. Puffs on the trail look like caterpillars.
- Light: one white light with shadows for the flash, one orange without shadows, or the agents nearest the camera stay grey.
- Film each version in a fresh play test with a private copy of the client ([[studio-play-test-spec-and-client-copy]]).
