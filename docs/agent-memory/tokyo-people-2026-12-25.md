---
name: tokyo-people-2026-12-25
description: "2026-12-25: the Tokyo crowd is 45 hand-matched people in painted clothes and faces; how to add one, what catalog hair works, and the merged white trim"
---

The owner: "they look hideous and sometimes their bodies clip with their clothes". A third of the crowd wore clothes built from
boxes (skin came through at the shoulders), the rest had hair and faces picked at random.

**Now:** `Shared/CrowdLooks.PEOPLE` lists 45 people by hand: face, top, legs, hair, skin, what they carry. Clothes are painted by
`art/scripts/crowd_clothing.py` (27 tops, 17 legs; a coat's or skirt's lower half is on the trousers picture, so it cannot come
apart from the legs), faces by `crowd_faces.py` (11). Never go back to clothes made of parts.

**To add clothes:** run the script with one name (a few at a time side by side, one takes about 8 s), copy the PNG into Studio's
`content` folder, then `AssetService:CreateEditableImageAsync(Content.fromUri("rbxasset://..."))` and `CreateAssetAsync(image,
Enum.AssetType.Image, {CreatorId = 409214934, CreatorType = User})` in Edit mode. 55 pictures took 30 s, owned by the owner, so
nothing to share. `upload_image` only takes web addresses.

**Hair:** the ids in `CrowdLooks.HAIR` were all seen on a head. 18862423214 sits off the head. Long hair cuts through a
backpack, so those bodies carry something in the hand.

**Look at them** in a real match (Debug remote: nextMap, fillBots, startMatch, skipCutscenes, nextPhase, pause), not under a test
lamp: skin paler than (212, 178, 152) burns out under the street lamps.

**Same day, the street:** Tokyo's crossings glowed. They are merged with all other WhiteTrim, so SceneBuilder tints the whole
material on that map (`SurfaceAppearance.Color` works at run time). `Puddle` was a black ten-sided disc on the road; it is now
invisible, the wet asphalt picture has its own puddles.
