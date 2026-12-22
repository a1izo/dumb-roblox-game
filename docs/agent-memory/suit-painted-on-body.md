---
name: suit-painted-on-body
description: 2026-12-22 the match suit is painted on the R6 body (Suit.luau, art/scripts/suit_clothing.py), replacing the bolted-on cloth meshes the owner called broken; what bites (late BodyColors, CharacterMesh lumps, colours compared in a test, black suits in black sets)
metadata:
  type: project
---

The owner asked on 2026-12-22 to "fix the suit that the players wear in game". The jacket and trousers are now drawn on
the body's own six parts, so nothing can clip, float or lag behind a pose. `suit-cloth-phase-14` describes the old one.
- A player's BodyColors can arrive after the suit and paint the hands and sleeves over: `Suit.bare` runs again one frame later.
- A CharacterMesh (an old body package) makes lumps under the paint: it is taken off with the suit.
- A part keeps a colour in 8 bits: compare `ToHex()`, not the Color3.
- A dark suit in a dark set needs a real light from behind; raising the ambient only greys the picture.
Seen in the lobby, in a Tokyo match, at the Bureau HQ and on the Butler's scene figure. Never add fists to it (owner).
Related: [[suit-cloth-phase-14]], [[recorder-and-suit-in-tests]], [[owner-rejected-changes]].
