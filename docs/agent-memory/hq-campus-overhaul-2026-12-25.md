---
name: hq-campus-overhaul-2026-12-25
description: "2026-12-25: the headquarters, campus, meeting room and lobby after Tokyo; the late-lamps and stripped-pictures bugs; the import recipe that keeps every surface built"
metadata:
  type: project
---

The owner, 2026-12-25: "publish it and do the same with every other map in the game". v843 was published that day; the result
of this pass is v853, published the same evening at their word.

**What went in:** Agency v51 (asset 77368811851126), Campus v51 (81012070986113), Meeting v11 (76097479681360). Printed
sheets drawn by `maps/nightlife.py`: BoardArt (123600142612812), ScreenArt (107356894236349, glows), CampusArt
(136748634591091), eight cells each. Boards and desk screens at HQ, pictures, periodic table, club boards and window rooms on
campus, notes and maps round the war room's evidence board, brighter lobby (`realm(1.65)`).

**Two bugs that were in every map:**
- *Late lamps.* A map reaches a client over about 2 seconds. LightingController counted the lamps once, so those that came
  after kept their built strength all match (black offices). It now watches the venue and counts again (`lampsStale`).
- *Stripped pictures.* `PreloadAsync` answers "Failure" for a new picture while Roblox still fetches another version of it
  ("No asset content representation found"); `GetAssetFetchStatus` says Loading, and it draws seconds later. TextureDoctor took
  it off the walls for the whole match. It now asks again for a minute before it gives up.

**Import recipe (keeps the packs built, no 429):** insert the new model in ServerStorage, destroy its PackageLink; for each
MeshPart find the old import's part with the same name less `_<n>` and take its SurfaceAppearance (a clone), Material, Color and
TextureID; a material new to the map takes them from another map's part. PivotTo the old pivot, check the Calib cubes match,
swap, play, then delete the old one.
- WindowRooms: clone the SurfaceAppearance of any `Map_Tokyo_WindowRooms_*` (the glow mask is in it).
- Campus BrickRed: SurfaceAppearance.Color (0.78, 1, 1), set by hand in the place; the clone carries it on.
- A sheet with no glow is a plain TextureID part, no SurfaceAppearance.

**Traps:** a leaning prop hides lettering set at its front (the exam signs, the club boards): build the board and its lettering
together (`campus/fit.py` standing_sign, tatekan). A label with several lines of Japanese shrinks to a third: one sign to each
character. The verdict's near black is meant (moods.Verdict), not a fault. A map's version only goes up when its meshes change, so
new lettering needs a script sync, not an import. If an export dies on ImportVersions.luau (errno 22, a file lock), run it again.

Players on graphics under 8 of 10 still see the old lighting. Related: [[realistic-lighting-2026-12-25]],
[[tokyo-overhaul-2026-12]], [[imports-by-open-cloud]].
