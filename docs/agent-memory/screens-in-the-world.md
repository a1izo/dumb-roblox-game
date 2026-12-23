---
name: screens-in-the-world
description: Phone and sign screens on parts in a scene - portraits stay blank, a page lies sideways, and a grey grade can turn hair green (Dead by selection, 2026-12-23)
metadata:
  type: project
---

Learned on the phone of "Dead by selection" (`SceneDeaths/Selection.luau`).

- **A ViewportFrame in a SurfaceGui on a part drew nothing.** Use a real picture: an uploaded image, or
  `rbxthumb://type=AvatarHeadShot&id=<userId>&w=420&h=420`. Test bots have negative ids and no headshot: show their first letter.
- **A SurfaceGui on a part's Top face stands along the part's x.** Make a phone's glass long in X and turn it
  `CFrame.Angles(0, math.pi / 2, 0)`, or the page lies on its side.
- **Draining to grey:** the preset's Saturation and a `ctx:grade` add up. Below -1 colours turn over (pink hair went green).
  Aim for a sum just short of -1.
- **Turning somebody to stone:** solid stone skins lose the face and the suit's folds. Stone skins at transparency 0.3
  (head and hats 0.55) over the untouched body read as carved.
- Lamps for a night set outdoors: Brightness 1 to 4. The 5 to 9 used indoors burns the stone white.

Related: [[black-and-white-over-a-scene]], [[held-props-draw-late]], [[cutscene-pipeline]].
