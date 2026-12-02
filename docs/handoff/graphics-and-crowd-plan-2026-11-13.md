> **Superseded 2026-11-30 by plans 14 and 15 in [plans-2026-11-30](plans-2026-11-30/README.md) for the floor and wall sheen still wanted; the other work was carried out 2026-11-13 to 2026-11-29 (status tables at the end).**

# Graphics plan, part two, and the Tokyo crowd's logic

Written 2026-11-13 for another agent to carry out. The owner's words: "something like this for photo ref, and do all
of those, and while youre at it fix the logic of the npcs on the tokyo map".

This follows `docs/handoff/graphics-plan-2026-11-12.md` (phases 1 to 7: shadows, the wet street, coloured light from
signs, contact darkness, visible air, rim light, the low-quality notice). Every rule in that file still applies here:
look before and after at Quality 21 through the player's real camera, tune live first, one commit per phase, the
checks before every commit, say loudly when an export bumps a venue's version. Read it first, and its reading list.

There are two parts. Part A is graphics (phases 8 to 15). Part B is the Tokyo crowd (phases C1 to C6). They touch
different files and can be done by two agents at once, with one caution at the end of this file.

## Before you start

On 2026-11-13 the working tree held another agent's uncommitted work on phases 1 to 7 (`lightbook.py`,
`SceneBuilder.luau`, `LightingController.luau`, the venue files, and new `World/AirFx.luau`, `World/RimLight.luau`,
`World/QualityNotice.luau`). Check `git log` and `git status` to see what has landed. Do not redo a landed phase,
and do not start a graphics phase here on top of someone else's uncommitted edits to the same files.

## The owner's reference pictures

Both are in `docs/handoff/refs/`. They are the target for interiors. Open them before every capture you judge.

**`ref-office-single-key.png`: a small office lit by one ceiling panel.** What makes it work:

- One key light. The ceiling panel is the brightest thing in frame and lights the middle of the room. A desk lamp
  is the only other source and it is small and warm-white.
- The light falls off hard. The far wall under the panel is bright, the near third of the frame is close to black,
  and the furniture nearest the camera is a silhouette that frames the picture.
- Every object is grounded: a dark line where wall meets floor, darkness under the desks and behind the cabinet.
- Two-tone walls: a dark lower band and a pale upper wall. The paint is slightly glossy, so the wall catches a soft
  streak of the lamp.
- A cool teal-blue grade with low saturation. One or two small colour accents only (a red poster, a blue folder).
- Detail everywhere, none of it loud: ceiling tile grid, pipes on the wall, a cork board with paper, a filing
  cabinet with labels, boxes on top of a cupboard, a wall clock.
- Fine film grain and a soft glow round the lamp.

**`ref-lab-corridor-red.webp`: a dark corridor beside a lit lab.** What makes it work:

- The corridor has almost no light of its own. It is lit by what spills from the lab through a glass wall and by
  one red exit sign at the far end.
- The red sign colours the wall, the ceiling and the floor near it, then stops. Red is the only strong colour.
- The floor is glossy and mirrors both the red sign and the white lab light as long soft streaks.
- You see into a lit room from a dark one. The window frames are black bars against the bright room.
- Inside the lab the light is local: strips under the wall cabinets, small task lights on the benches, pools not a
  flood.
- Overhead signs and a door at the end give the eye somewhere to go.

**Where the owner's standing rules override the pictures.** Do not break these to get closer to a reference:

- Map ambient stays between 32 and 56 on its brightest channel and `bloomThreshold` stays at 1.8 or more
  (`src/server/Tests/LightingPresets.spec.luau`). On 2026-11-12 the owner said rooms were "blindingly strong in most
  places, completely unlit in others". So get the contrast from shadows, baked darkness and where lamps are placed,
  never from lowering the fill. A silhouette must always show and a face up close must read.
- No heavy blur. The owner had a global depth of field deleted.
- Every light sits in a visible source. Never two lit lamps within 3 studs. Stay inside each venue's `lamp_budget`.
- No layout changes. Walls, doors and props that decide sight lines stay where they are.

# Part A: graphics

## Phase 8: one finished room per map

**Why.** Three finished rooms set the bar for everything else and show the owner the direction early, before the
work is spread over three maps.

**The rooms.**

| Map | Room | Reference | Camera |
|---|---|---|---|
| HQ | one small office or the archive (a room with one ceiling fitting and a desk) | the office picture | from the doorway, eye height, looking at the far wall |
| University | the forensic lab and the corridor outside it | the corridor picture | in the corridor, looking along the glass wall |
| Tokyo | the mouth of the arcade from the crossing (the first Tokyo camera in the earlier plan) | neither: neon over wet road | the earlier plan's camera |

Pick the exact HQ room by walking the map in a play test: the one whose shape is nearest the picture. Write the
room and the camera position into this file under this table when you have chosen.

**Chosen 2026-11-13 from the venue plans, confirmed in a play test 2026-11-14** (the place has Agency v34, Campus v33,
Tokyo v48 imported). World positions are the venue's local studs plus 3000 in z. The University camera moved: from
the hall's south end at z 100 it stood against the roped-off stair.

| Map | Room | Camera (world) | Look at (world) | Why |
|---|---|---|---|---|
| HQ | the sergeant's office, 38F (`plan.ROOMS_L1["sergeant"]`, x -100..-76, z 53..75): one downlight that casts shadows, a desk, two bookshelves and two filing cabinets, a dark wood floor, a wood dado, blinds on its glass | (-77.5, 5.5, 3058.5) | (-92, 3.5, 3066) | The only 38F room with one ceiling fitting, one desk and the furniture the office picture has. The one door is on its east wall at z 58 to 62, so this is the view from the doorway toward the desk and the bookshelves, with the night city in the west glass. |
| University | the forensic medicine lab (`campus.plan.FORENSIC`, x 68..108, z 37.4..72) and the science hall outside it (`SCI_HALL`, x 49.4..68), glass between them at x 68 (z 39.4 to 51.7 and 58.3 to 71.2) | (53.5, 5.5, 3086) | (67, 5, 3050) | The hall is the corridor: four cool panels (two of them cast shadows). The lab has three cool panels (one casts) and a small point light at its south wall's sign. Looking north along the glass wall from the hall's south end. |
| Tokyo | the arcade's mouth from the crossing | (-60, 8, 2935) | (0, 2, 2905) | The camera from the earlier plan. |

**Steps.**
1. Capture each room now, at Quality 21 and at Quality 3. Save them as `docs/handoff/refs/before-<map>-q21.jpg`
   and `before-<map>-q3.jpg`.
2. Put the capture beside its reference and write down, in one list per room, what the reference has that the
   capture lacks. Use the bullet lists above as the checklist.
3. Phases 9 to 13 each begin in these three rooms and only then go to the rest of the map.
4. When phases 9 to 13 are done in a room, capture it again as `after-<map>-q21.jpg` and `after-<map>-q3.jpg`
   and show the owner the pairs before rolling out.

**Done when.** The owner has seen before and after pairs for the three rooms and has said which parts to keep.
(2026-11-14: before pairs for all three; after pairs for HQ and the University once phase 11 was in; Tokyo has had no change yet.)

**Before pictures and what each lacks (2026-11-14).** `docs/handoff/refs/before-<map>-q21.jpg` and `-q3.jpg`, taken
through the player's real camera in a play test (UI hidden, camera pinned, quality set from the client). Judged
against the two references.

HQ, the sergeant's office, against the office picture:
- No key. The ceiling fitting is out of frame and nothing in frame is the brightest thing. The room is lit evenly, warm
  everywhere, so the eye has nowhere to go. The picture has one hard panel and a lamp.
- No falloff. The near third of the frame is a lit wood floor, not a near-black silhouette. The filing cabinet at the
  left edge is lit like everything else.
- Weak grounding. No dark line where the floor meets the glass sill, nothing dark under the desk or behind the
  shelves, though contact darkness is on in v34.
- Walls: one wood dado wall, the rest is glass, so there is no two-tone paint and no glossy streak. The wood floor is
  matt.
- Grade: saturated warm wood under a deep blue sky, where the picture is low-saturation cool teal. The accents are
  right (red and blue binders, a yellow folder).
- Detail it has: a ceiling tile grid, labelled filing cabinet drawers, shelves with boxes and binders, blinds, a
  monitor and a mug. Detail it lacks: pipes on the wall, a cork board with paper, a clock, boxes on top of a
  cupboard, scuffs, a desk lamp.
- No glow round a lamp, no grain visible at this size.

University, the science hall beside the forensic lab, against the corridor picture:
- The corridor is not dark. Four panels light the white ceiling, the pale walls and the terrazzo evenly, so nothing
  reads as "lit by what spills from the lab".
- The lab is not the bright place. Seen through the glass it is no brighter than the hall; nothing spills onto the
  hall floor.
- No red. There is no exit sign and no coloured light anywhere.
- The floor is matt terrazzo: no streaks of the lab's light or of a sign.
- Black window frames are there, but against a room that is no brighter than the hall.
- The lab has no task light, no strips under cabinets, no pools; it is flat.
- Something to go to at the end: the arch at the far end and the lab plaque are there, a sign overhead is not.

Tokyo, the crossing and the arcade's mouth (no reference; the target is neon over a wet road):
- Good: the road is dark grey and shows rain rings and a sheen under the lamps; the alley has a pink lantern and warm
  windows; the signs tint nearby walls.
- Missing: long soft streaks of the neon on the road (Roblox has no real reflections, so a roughness and sheen job,
  phase 10), air in the alley (the haze is faint), a clear brightest point for the eye.

Quality 3 against 21, all three rooms: the lamps do not turn to blocks here. The differences are softer texture
detail, less reflection in glass, and in Tokyo the big sign blows out to white, the lamp halos and the glow round
signs are gone and the shop windows go flat. The office and the hall look nearly the same at both levels.

## Phase 9: shading baked into the map meshes

**Why.** Roblox has no ambient occlusion you can control, and on low quality levels its lighting falls back to
coarse blocks. Darkness baked into the mesh itself shows for every player on every device. This is the biggest
single gain left, and it is what grounds every object in the office picture.

**What exists.** The map generator (`art/scripts/maps/mesher.py`, `export.py`) writes no vertex colours today. The
earlier plan's phase 4 proposed thin gradient strips instead. If phase 4 has landed, keep its strips where they
look good and add this on top. If it has not, do this instead of it.

**Steps.**
1. Prove the route first, with one mesh. In Blender, give one small HQ wall mesh a vertex colour layer that
   darkens it toward the floor, export it as its own FBX, import it into a scratch place, and look at Quality 21
   and Quality 3. Check two cases: a mesh with a SurfaceAppearance and a mesh with a plain colour. Roblox applies
   FBX vertex colours to a MeshPart, but whether they still show under a SurfaceAppearance must be seen, not
   assumed. If they do not show under a SurfaceAppearance, stop and report: the fallback is phase 4's strips plus
   darkening painted into each material's colour map near edges.
2. Work out the darkness per vertex in the generator, after a venue's meshes are built: for each vertex, cast
   about 32 rays over the hemisphere of its normal against the venue's whole geometry (`mathutils.bvhtree`), reach
   6 studs, and take the share that hit something. Props count as blockers (use their collision boxes from the
   catalog), so a desk darkens the floor under it.
3. A big flat wall has vertices only at its corners, so the darkness has nowhere to sit. Add edge loops 0.5 and
   1.5 studs in from every inner crease (wall to floor, wall to wall, wall to ceiling) and round each prop's
   footprint. Count the triangles of every mesh after: Studio refuses 20,000 or more per mesh
   (`docs/agent-memory/mesh-triangle-limit.md`).
4. Cap the strength: the darkest vertex keeps 55 percent of its colour. Aim for "you would miss it if it went".
5. Make it an option per venue (`BAKE_SHADE = True` in the venue module, as `STOP_POOLS` is), on for Agency first.
6. This changes meshes: the venue's version goes up and the owner must import the new FBX. Say so.
7. Props: check whether the prop bake (`art/scripts/props.py`) already bakes occlusion into each prop's colour
   texture. If not, add it there the same way for the props in the three rooms first.

**Done when.** In the HQ room at Quality 3, with every lamp's contribution gone to blocks, corners and the floor
under furniture are still visibly darker than open floor, and at Quality 21 nothing reads as a painted stripe.

**Result 2026-11-14: step 1 failed, so the phase stops here.** Seen in a play test at Quality 21 with the real camera,
on three 8 by 8 stud meshes built at run time with `EditableMesh` (the same size and grid the plan asks for) and lit
alike: a MeshPart with a plain colour and a vertex colour that falls from 4% at the foot to full at 6 studs shows the
gradient clearly; the same mesh with a SurfaceAppearance (a map's own concrete maps) shows NO gradient, and is
identical to the control without vertex colours. Roblox ignores vertex colours under a SurfaceAppearance, and all 114
textured map materials have one. Only the 85 flat materials (glass, neon, light fittings, a few paints) have none, and
those are mostly the ones that should not be shaded. Not tried: an FBX through the importer (a test file with the same
three walls was built in Blender and its colours read back, but never imported); the renderer path is the same, so it
is not expected to differ.
What was built and then taken out: a baker (`maps/bakeshade.py`, rays over each vertex's hemisphere against a BVH
of the venue and its props, grid cuts along creases, a byte colour layer) that ran on Agency in 8 to 35 seconds. It
worked, but only a vertex-colour route could use it. The fallback the plan names is the strips of phase 4 (done for
furniture and wall feet in HQ). Extending them to the ceiling creases and the inside corners of walls is the way
left; it changes meshes, so it needs the owner's yes and a re-import. Step 7 needs nothing: `props.py` already bakes
occlusion into every prop's colour map (`ao`, 0.6 by default).

## Phase 10: glossy floors and a sheen on painted walls

**Why.** The corridor picture is half reflection. The office picture's wall catches the lamp. Today most surfaces
are fully matt.

**Steps.**
1. Live, in the University corridor: on the floor mesh, read its SurfaceAppearance maps, then try a plain grey
   RoughnessMap value by swapping in a test texture from Studio's own content folder (the trick in
   `docs/agent-memory/lighting-rework-2026-11.md`, 2026-11-06, needs no upload). Try roughness 0.15, 0.25, 0.35.
   Also try `Lighting.EnvironmentSpecularScale` from 0.6 to 1.
2. Find the value where the exit sign and the lab's light show as long soft streaks and the floor does not become
   a mirror. Polished vinyl and stone want about 0.2 to 0.3. Painted walls want about 0.5 to 0.6, down from fully
   rough.
3. Write the values in `art/scripts/maps/scanlib.py` for those materials only: lab and corridor vinyl, HQ's lobby
   stone, HQ's office floors, the painted wall looks. Carpet, concrete, brick and snow stay rough.
4. This needs retextured exports and new texture uploads (`--retexture`, `docs/agent-memory/imports-by-open-cloud.md`).
   The owner asked for this work on 2026-11-13. Still list every upload in your report.
5. Tokyo's road is the earlier plan's phase 2. Do not redo it. Use the same roughness for puddles on pavements if
   phase 2 left them dry.

**Done when.** From the corridor camera the floor shows the red of the exit sign and the white of the lab as soft
streaks, and a player standing on it is not mirrored sharply.

**Result 2026-11-14: measured and tried live, no scanlib change made.** Tried in a play test at Quality 21 in the
University's science hall (floor `Map_Campus_Terrazzo_1`, one mesh for the whole campus's terrazzo; wall
`Map_Campus_PlasterCream_1`), swapping a flat roughness map in at run time (`SurfaceAppearance.RoughnessMapContent` from a
4 by 4 `EditableImage`, written with `WritePixelsBuffer`) and a red test light at the hall's far end for an exit sign.
- The plan's premise is wrong for floors: they are already glossy. Measured means of the roughness maps in
  `art/export/textures/maps`: Terrazzo 0.21, TerrazzoDark 0.20, MarbleBlack 0.14, MarbleWhite 0.15, TileWhite 0.12,
  TileChecker 0.15, VinylLab 0.30, VinylClinic 0.30, Linoleum 0.34, WoodFloor 0.34, WoodFloorDark 0.41, Parquet 0.30,
  TileMetroFloor 0.30, AsphaltWet 0.23; the painted walls 0.62 (PlasterLight, Grey, Dark); carpet 0.95, concrete 0.74.
  The floors read matt because nothing bright and narrow is there for their gloss to catch, and because they are pale.
- `Lighting.EnvironmentSpecularScale` 0.3 against 0.9: no visible change indoors. It is not the lever.
- A flat roughness of 0.12 on the pale floor removes the terrazzo's mottle and shows a pale sheen; it does not make
  streaks. Roblox has no reflections, only specular highlights from lights and a reflected sky, so the reference's
  mirrored red sign cannot be made by roughness. A red light of 1.2 / range 16 at the far end did colour the end wall,
  ceiling and the floor near it and fade out within about 25 studs: the "red sign tints its surroundings then stops"
  half of the picture works. The streak half would need a fake (a soft light-coloured strip laid on the floor under
  each sign, as contact darkness lays dark ones).
- A darker floor (the mesh's `Color` at 105, 110, 120) with roughness 0.18 reads as a polished corridor and shows the
  red sheen best. That is a finish change for the whole terrazzo floor of the campus, so it is the owner's call.
- Painted walls: 0.35 and 0.5 both turn the cream plaster cool lilac-grey, because the lowered roughness lets the dark blue
  sky reflect in them. It is a grade change, not a sheen, and it moves toward the office picture's cool teal.
  Not rolled out. If wanted, change the plaster looks in `scanlib.py` (`rough=` on PlasterLight, PlasterGrey, PlasterDark,
  PlasterCream, PlasterGreen) together with a look at that map's preset grade; it needs a `--retexture` export and a
  re-import of the venue's FBX.

## Phase 11: light placed like the pictures

**Why.** Both pictures get their mood from where the light is not.

**Steps.**
1. One key per small room. In each small office, store and interview room, one ceiling fitting is the key and
   casts shadows (phase 1 of the earlier plan added the option). Any second ceiling fitting in a room under about
   200 square studs becomes a dead fitting on the venue's deliberate pattern, or goes. A desk lamp stays as the
   small second source.
2. Dark corridor, lit room. Where a corridor runs beside a room with interior glass (the University lab, HQ's
   glazed offices and security), take the corridor's own lamps down to one in three and let the room light it
   through the glass. Check the corridor still reads: a silhouette must show along its whole length.
3. Exit signs that light. Over each door that has one, the sign gets one small light in its own colour (red in
   HQ, where the beacons already are; green or red on the University, whichever its signs are), range 12 to 16,
   brightness 0.6 to 1.0, at the sign's face. One per sign. Keep `check_v2`'s `lamps` rule passing.
4. Local light in work rooms. In the lab, the canteen kitchen and HQ's print room, add strip lights under wall
   cabinets (`kit.tube_light`, short, cool white, range 6) and lower the ceiling pools over the same benches so
   the room is lit from its work surfaces.
5. Two-tone walls. Agency already has dados (`docs/agent-memory/agency-interiors-2026-11.md`). Give the offices
   and corridors that lack one a darker lower band 3.5 studs high. University corridors too.
6. Tune live, then write the numbers, export (lights only do not bump the version; the dado changes meshes and
   does).

**Done when.** The HQ room has one clear key and a near-black foreground with readable silhouettes, and the
University corridor is lit mostly by the lab and the exit sign.

**Result 2026-11-14 (HQ's office and the University's hall and lab; lights only, so no import and no version change).**
What made both rooms flat was not the fill or the lamps: it was the "Bounce" lights. `SceneBuilder` hangs a round,
shadowless PointLight (range up to 20) under every ceiling pool on Agency, Campus and Tokyo; with every light in the hall
off and the ambient, environment and directional light zeroed the frame was black, and with only those Bounce lights cut to a
quarter both rooms went from an even wash to a bright middle with a dark foreground (the office picture). They also lit the
neighbouring rooms through the walls. What was built:
- `lightbook.fit_fill` (run at export for venues with `FIT_FILL`, Agency and Campus): each Bounce light's range is kept to
  its room (the median wall distance from sixteen rays at its height, glass counted, times 1.25, 10 to 20), and a venue's
  `FILL_ROOMS` rows `(x0, z0, x1, z1, y0, y1, factor)` turn the fill down in the rooms they name. SceneBuilder reads the
  optional `fill` and `fillRange` of a light, so lights without them build as before.
- Keyed rooms: HQ's sergeant's office 0.4 (`agency/__init__.py`), the University's science hall 0.3
  (`campus/__init__.py`); the forensic lab's three panels 0.8 to 1.1 (`campus/faculties.py`) so it is the lit room beside the
  dark hall. A rule from the room's shape alone was tried first and rejected: it gave the four pools of one hall 0.38, 0.89,
  0.49 and 0.35 (the arches and the lab's door gaps look open to a ray).
- Measured (mean luminance of the same frame, 0 to 1): hall 0.434 to 0.292, its far-left wall 0.369 to 0.171, its floor
  0.567 to 0.380; HQ's office 0.195 to 0.156, its floor 0.157 to 0.122; the bullpen, which only got the range limit,
  0.192 to 0.178 with the same floor. Pictures: `docs/handoff/refs/after-hq-q21.jpg`, `after-hq-q3.jpg`,
  `after-uni-q21.jpg`, `after-uni-q3.jpg`; Tokyo's room was not touched.
- To reach the place: Rojo sync of `SceneBuilder.luau` and the two `Scenes/<Venue>/Dressing` data modules. Agency stays at
  v34 and Campus at v33, so nothing greyboxes. Looked at live by writing the exported numbers onto the built Bounce lights
  (the place's Dressing data predated the export); the real pipeline was not played.
- Not done from the plan: exit signs that light (needs a sign mesh in the hall, a Campus version bump and an import; a green
  test light, 0.9 / range 14 at the arch over the hall's far end, tinted the end wall, ceiling and floor and faded out well),
  strip lights under cabinets in the lab, a darker lower band on the hall's wall, keying the other small rooms and HQ's glazed
  offices (add rows to `FILL_ROOMS`: the factor is the look to tune), Tokyo, the frame rate. The hall's pools still sit at
  full strength and 20 studs of range elsewhere.

**Result 2026-11-29 (finished; Blender previews only, not seen in Roblox).** One key per small room (rooms up to about 700 studs
squared with two pools: HQ lockers, the University's exam headquarters, club locker room and kitchen; the second fitting is dead on
the room's pattern); the north corridor leg beside HQ's clear glass and the science hall keep one fitting in three or four lit;
darker 3.5 bands on HQ's interview hall, copy room, lockers' corridor side and the two corridors' west walls (the University's
plaster already carries a 3.0 dado); cool strips under the kitchen's extractor hoods (neither the kitchen nor HQ's copy room has
wall cabinets); `FILL_ROOMS` rows for HQ's other small and glazed rooms and the University's small rooms, first guesses to tune live.
Tokyo untouched on purpose. See `docs/agent-memory/phase11-keys-bands-phase13-clocks-blinds.md`.

## Phase 12: surface detail

**Why.** The cold rooms (HQ security, the University lab) were noted as flat. The pictures are full of small quiet
detail.

**Steps.**
1. Ceilings: a tile grid on office ceilings (a normal-mapped material, not geometry), and runs of pipe or conduit
   along one wall near the ceiling in service rooms and corridors.
2. Walls: `matlib.py` already has alpha looks for wear. Add a small set: scuffs at chair height, a stain under a
   pipe joint, a darker patch round a light switch, tape marks. Place them from the generator with a seeded
   random, at most three per wall, never repeated side by side.
3. Paper: cork boards with pinned sheets, labels on cabinet drawers, a wall clock, a fire notice by each door.
   The Agency has framed prints (`PrintsAgency`); do the same for notices.
4. Things on top of things: boxes on cupboards, files on desks, a mug, a coat on a chair. Use props that exist in
   the venue's own set (`docs/agent-memory/own-furniture-2026-11.md`: no prop stands in two case maps).
5. Do not block a walk or change a hiding place. Run `check_v2` and `find_ghosts.py` after.

**Done when.** A capture of the HQ room, with the lamp turned off live, still reads as a real office from its
shapes and surfaces alone.

## Phase 13: things that move

**Why.** A room where nothing moves reads as a model, however well it is lit.

**Steps.** All client-side, built from the map's own parts, off in Low quality mode (`Motion.isLow()`), still
under Reduce motion (`Motion.isReduced()`). Follow the pattern of `World/LampHaze.luau` and `World/AirFx.luau`.

- HQ: a slow ceiling fan in two rooms, blinds that sway a little by the outside glass, rain running down the
  outside glass, a monitor whose picture changes every few seconds, one tube that buzzes and flickers (the dead
  and flickering fittings exist; add the sound).
- University: breath in the cold outdoors (a faint puff at each walking character's head, own client only if
  cost matters), snow sliding off a roof edge now and then, a lab machine with a blinking light, a clock whose
  hand moves.
- Tokyo: neon that flickers on two or three signs on a fixed pattern, steam from vents and from the ramen bar,
  hanging signs and cables that sway, vending machine screens that cycle, drips from awnings.

One kind of thing per commit. Read the frame rate before and after with a whole street or floor in view.

**Done when.** Standing still for ten seconds anywhere in the three finished rooms, at least two things move.

**Status 2026-11-17 (code written, committed, not pushed, not yet seen in Studio).** Built as `World/MapLife` plus kinds in
`World/Life` (see `docs/agent-memory/map-life-phase-13.md`): HQ ceiling fans in the sergeant's office and the break room,
desk monitors that change picture, standby lights, server-rack LEDs, a tired archive tube (buzz sound slot ready, no
sound exists); University breath puffs, snow sliding off eaves, a blinking alarm lamp on each fume hood, a tired
science-hall lamp, heater embers; Tokyo neon stutter on three signs, sway of noren, chochin and lantern strings,
turning mirror balls, vending, arcade and claw screens that cycle, steam off the ramen counter and grills, drips off
awnings in the rain. Skipped (baked in the meshes, needs a re-export): HQ blinds that sway, a clock's moving hand,
vents. Already there before: rain running on HQ's glass, the CCTV screens, the clock tower's hands, snow off
trees. To judge: stand ten seconds in each of the three rooms, then read the frame rate before and after.

**Status 2026-11-29 (the baked items).** The wall clocks' hands (the `kit.wall_clock` ones, including phase 12's) and HQ's pulled-down
roller blinds are now parts the game makes (`scene.clock(wall=True)`, `scene.blind`, SceneBuilder), turned by `World/Life/Clocks` (a plausible
night, a game minute every ten seconds, the same on every client) and `World/Life/Blinds` (about a degree of sway, the 14 nearest). Off in
Low graphics and still under Reduce motion. The `WallClock` prop's hands are in the Models mesh and still do not move. Vents: no vent mesh
exists in HQ's service rooms or Tokyo, so no puffs were made. Imports owed: Maps Agency v45, Maps Campus v40.

## Phase 14: characters

**Why.** The game is about staring at faces, and the characters are the plainest thing on screen. R6 stays (the
owner's decision, `docs/agent-memory/r6-cutscene-redo.md`).

**Steps.**
1. Look at a suited R6 character under the HQ room's key at 6 studs. Note what reads cheap.
2. Suits (`src/shared/Suit.luau`): a cloth normal map and a roughness map so the jacket catches the key and the
   shirt does not. Check the bloom rule holds on pale skin and white shirts.
3. Never re-add suit fists (`docs/agent-memory/owner-rejected-changes.md`).
4. The rim light is the earlier plan's phase 6. If it landed, judge it in the three rooms and tune it there.

**Done when.** A character standing in the dark third of the HQ room separates from the wall behind, and one under
the key shows cloth, not flat colour.

## Phase 15: the look at low quality

**Why.** Most players are on phones or Automatic. A script cannot raise their setting. The notice (earlier phase
7) only tells them.

**Steps.**
1. Capture the three rooms at Quality 1, 3, 5 and 10, on the play-test client.
2. Find what breaks at each level (lamps as blocks, no shadows, no pools) and what still holds (baked shading,
   materials, grade, fog, motion).
3. In `LightingController.luau`, read the client's quality level and, under the level where pools are lost,
   blend toward a low-quality variant of the preset: a little more fill inside the spec's limits, a stronger
   grade, more haze. The aim is a flat but deliberate picture, not a broken dark one.
4. Phones: check the result with `DGForceDevice` (`docs/agent-memory/mobile-and-perf-2026-11.md`).

**Done when.** The Quality 3 captures of the three rooms look like a darker, simpler version of the same game,
with no room that is plain black or evenly grey.

# Part B: the Tokyo crowd

The owner asked for the crowd's logic to be fixed and did not say which behaviour looks wrong. The list below is
from reading the code on 2026-11-13. It was not watched in a play test. **Before changing anything, watch the
crowd for five minutes** in a play test of `TokyoDistrict` (the scramble, the arcade, one dead-end street, the
station doors) and tick off which of these you see. If the owner names something not on this list, that comes
first.

## How it works today

- `art/scripts/maps/venues/tokyo/crowd.py` lays the walk graph: 261 nodes, 270 links, 6 of them crossings, 4
  posts. It is written to `src/server/Maps/Scenes/Tokyo/Layout/init.luau` by the Tokyo export.
- `src/server/Maps/Mechanics/TokyoDistrict/CrowdSim.luau` moves 50 walkers as numbers. `Crowd.luau` beside it
  keeps the history for sight lines and name-tag cover. `init.luau` steps it and sends snapshots five times a
  second.
- `src/client/World/Crowd.luau` draws bodies between snapshots, 0.3 seconds late.
- `src/server/Tests/CrowdSim.spec.luau` steps the sim by hand. It is deterministic for a given `Random`.

## What is wrong, from the code

1. **Walkers do not see each other.** `CrowdSim:step` minds players and the intro's marks and nothing else. Two
   walkers can stand on the same spot, a fast one walks through a slow one, and a group waiting at a kerb is
   spread only by a random 0 to 3 studs along the walk.
2. **Nobody is going anywhere.** `_pick` chooses a random way on at every node. Walkers wander, double back
   across the district, and at each of the graph's 14 dead ends they walk to the end, stand for 2.5 to 7
   seconds and walk back. The dead ends are the barricades at the map's edge, where a person would leave.
3. **Everyone jogs at one speed.** `PACE` is 13.5 to 16 studs a second. A player moves at 16. The whole crowd
   moves at a player's full speed, all alike.
4. **Starts, stops and turns snap.** `walker.speed = want` has no acceleration, so a walker goes from full pace
   to zero in one step. At a node the heading jumps to the next link's direction.
5. **Pauses have no reason.** 12 percent of walks end in a 1.5 to 4 second stop at whatever node is there,
   facing the way they were walking. Nobody turns to a shop window or looks at a phone.
6. **Waiting at the kerb faces the wrong way.** A waiting walker keeps the heading of the pavement it arrived on,
   not of the crossing it is waiting for.
7. **The crowd is thin where it matters.** 50 walkers are seeded evenly over 2,541 studs of walks, about one per
   51 studs. Name-tag cover needs 2 walkers within 5 studs. The scramble, which is meant to be the place to
   vanish into, is rarely that dense.
8. **Faults in the graph.** Two links are laid twice (114 to 115, and 149 to 256), which doubles the odds of
   those turns. 27 links are 1 stud wide or less, where a walker cannot keep left or step round anyone.
9. **On the client.** A body's ground height is looked up every 0.4 seconds, so bodies step up and down kerbs
   late. Bodies beyond the device cap appear and vanish with no fade. The clerks at the four posts stand with no
   life at all.

## What must not change

- The server holds no bodies. The sim stays plain maths and deterministic, so the specs can step it.
- Walkers block sight lines where clients saw them (`Crowd.bodiesAt`, `DRAWN_BEHIND`).
- A walker held up for `PIN_TIME` steps through the player, and the client lets its own player through sooner.
  This was the owner's call on 2026-10-27: collision kept, nobody stuck.
- Walkers keep left. Crossings are walked only on the walk signal. Nobody walks over a station or a spawn
  (`MapContract.validateCrowd`).
- Snapshots go by an unreliable remote, which has a small size limit. Measure the encoded snapshot
  (`MapSync.encode`) before adding a field or a walker.

## Phase C1: fix the graph

In `crowd.py`: `Walks.link` skips a pair that is already linked. `_tie` and `join` are where the doubles come
from. For the narrow links, try to move the node pair to a wider line; where the pavement really is that narrow,
mark the link `single = true` so the sim sends walkers along it one way at a time. Add both as rules in
`check_v2` (no double link, no link under 1.5 wide without `single`). Tokyo export, lights and layout only: the
version should not change, check that it did not.

## Phase C2: trips, not wandering

1. In `crowd.py`, mark the nodes people come from and go to as `ends`: each barricade end, each station door, and
   a door node for the konbini, the ramen bar, the game centre and the arcade's far end. Give each a weight
   (station and scramble streets heavy, lanes light).
2. In `CrowdSim`, each walker has a destination. Its route is the shortest path over the graph (261 nodes: work
   it out once per trip). `_pick` follows the route. Keep the "not straight onto another crossing" rule.
3. At a map-edge end the walker is set `shown = false`, waits 2 to 8 seconds, and comes back in at an edge end
   with a new destination. At a door end it does the same (it went inside). The client already hides a walker
   that is not shown and already shows a moved walker at its new place at once (`LEAP`).
4. Seed the round with walkers already part-way along trips, so the street is not empty at the start.

## Phase C3: walkers that mind each other

1. A coarse grid over the walkers, rebuilt each step (50 bodies: cheap).
2. Following: a walker with a slower one ahead on its own side within 4 studs matches its pace, or, if the walk
   is wide enough and nobody is coming, moves out and passes.
3. Oncoming on a narrow walk: the one nearer its end goes first, the other waits at its node.
4. Standing: no two standing walkers within 1.6 studs. At a kerb, each takes the nearest free place in two or
   three rows across the walk's width.
5. Never let this trap a player: the existing step-through and yield rules run after it and win.

## Phase C4: how they move

1. Three kinds of walker, picked at seeding: strollers at 7 to 9 studs a second (a quarter of them), walkers at
   10 to 12 (half), people in a hurry at 13 to 15 (a quarter). Check the walk clip's speed follows
   (`LocomotionController.setSpeed`) so feet do not slide.
2. Speed eases: about 20 studs a second squared up and 30 down.
3. Turns ease: the heading turns at no more than 360 degrees a second, and a walker starts its turn a stud before
   the node.
4. At a kerb, turn to face the crossing while waiting.
5. `HURRY` on the crossing stays.

## Phase C5: pauses with a reason

1. In `crowd.py`, lay pause spots beside the walks with a facing: shop windows, vending machines, the route map
   in the station hall, the railing over the river, under an awning. A spot holds one walker.
2. A walker passing a free spot takes it with a small chance, steps off the walk to it, turns to its facing,
   stands 3 to 10 seconds, and goes on with its trip. Remove the old placeless pause.
3. A standing walker plays a small idle (looking at a phone, looking up at a sign, shifting weight). Use
   `Anim/Life` (`docs/agent-memory/cutscene-life-layer.md`) for breath and glances. A new clip needs the
   animation pipeline: one phone clip is enough to start. Send the idle's kind in the snapshot only if the size
   allows, otherwise pick it on the client from the walker's number.
4. The four clerks get the same life layer and, now and then, a turn of the head toward a player who comes
   within 8 studs.

## Phase C6: density and the client

1. Weight trips so that more of them pass through the scramble, the arcade and the station doors. Measure, in a
   spec, how often 2 walkers are within 5 studs of the scramble's centre over a five-minute run: aim for most of
   the walk phase.
2. Only then consider raising `Crowd.WALKERS` from 50 (the client already caps what it draws at 18 to 40 by
   device). Measure the snapshot size and the frame rate on a phone first.
3. Ground height: look it up every frame for bodies within 20 studs of the camera, keep 0.4 seconds beyond.
4. Bodies entering or leaving the drawn set fade over 0.3 seconds, or are only swapped while off screen.

## Tests and the done-test

Add to `CrowdSim.spec.luau`, one or more per phase: no two walkers within 1.2 studs after a five-minute run with
no players; no walker ever on a crossing while the cars have had their light for more than its crossing time;
every trip ends at an end node; no walker turns back mid-walk except at a blocked single-file link; speed never
changes by more than the acceleration allows in a step; the same `Random` seed gives the same run. Keep every
existing spec passing: where one encodes the old wandering (a dead end's linger, the placeless pause), change it
with the behaviour and say so in the commit.

**Done when.** Watching the scramble for two full lamp cycles in a play test: groups form at the kerbs in rows
and face the road, they cross together and thin out, nobody walks through anybody but a player who blocked them,
nobody stands facing a wall, people of different speeds pass each other, and people leave at the map's edges
and others arrive.

# Working at the same time as the lighting agent

- Part B's Lua (`CrowdSim.luau`, `Crowd.luau`, `World/Crowd.luau`, the spec) is nobody else's. Start there.
- Part B's `crowd.py` changes reach the game through a Tokyo export, which rewrites everything under
  `src/server/Maps/Scenes/Tokyo/`. On 2026-11-13 the lighting agent had uncommitted Tokyo exports. Export Tokyo
  only after their work is on main and merged into yours, and commit only the files your change is meant to
  alter.
- Part A waits for phases 1 to 7 to land. It builds on their lamps, shadows and effects.
- Fetch and merge origin before every push. Never stage `src/shared/Assets.luau`.

# Report after each phase

As in the earlier plan: what changed and where to look, before and after pictures, the frame rate, which imports
are needed (file name and version) or "script sync only", what was checked and what was not seen. Add what you
learned to `docs/agent-memory/` (lighting notes in `lighting-rework-2026-11.md`; the crowd deserves a file of its
own once its first phase lands).

## Status of Part B, 2026-11-13 (carried out by another agent)

How the crowd was watched, with the numbers before the rework, is in `docs/agent-memory/tokyo-crowd-2026-11.md`
(`scripts/crowd/watch.luau`, run through the bundle in `docs/agent-memory/spec-bundle-via-rbxasset.md`). Every item of
"What is wrong, from the code" was confirmed except 9, which is on the client and needs a drawn crowd.

| Phase | State | What the owner has to do |
|---|---|---|
| C1 graph | Done: no double links, 21 of the 27 narrow walks widened, the 6 left marked `single`; `check_v2` and `MapContract` hold both rules. Tokyo export changed only the layout data: Maps v47 kept. | Script sync only |
| C2 trips | Done: 20 ends in the layout (hall doors, edge barricades, three shop doors, the arcade's far end, the dead ends), a route table per end, trips with 2 to 8 s out of the world at each end, walkers seeded part-way along trips. No more U-turns or dead-end lingering. The placeless pause stays for C5. Tokyo export: layout data only, Maps v47 kept. | Script sync only |
| C3 mind each other | Done: a grid snapshot each step, gap-keeping behind anyone ahead, passing on wide walks when nobody is coming, kerb groups in rows (two abreast), one way at a time on single-file corridors, arrivals and pauses only at free spots, a stuck timer so nothing freezes. Pairs closer than 1.2 studs: 0.45% before, 0.033% now, the crowd as busy as before. Still shoulder brushes of a frame or two at corners. | Script sync only |
| C4 how they move | Done: strollers, walkers and people in a hurry (7 to 9, 10 to 12, 13 to 15), eased speed and braking in time, turns at most a full turn a second that start a stud before the corner, facing the crossing while waiting at the kerb, and routes that never turn back. The client already follows any pace (the stride follows the ground covered). | Script sync only |
| C1b graph clean-up | Done: 8 nodes merged into neighbours less than 3 studs off (255 nodes, 261 links); `check_v2` ok; Maps v47 kept. Queues from two links meeting at one corner hub can still stand within a stud of each other while they wait. | Script sync only |
| C5 pauses with a reason | Done: 55 pause spots (shop signs, awnings, vending machines, the river rail), each with a facing; walkers step off to a free one, face it for 3 to 10 s, step back and go on, one walker to a spot; the placeless pause is gone; standing bodies get Anim/Life and a small idle (existing clips); clerks turn their bodies towards a player within 8 studs now and then. Not done: a new phone clip (existing idles used), a head-only turn for the clerks. Maps v47 kept. | Script sync only |
| C6 density and the client | Done: 90 walkers (the walk lamp has two or more at the scramble's middle 55% of the time, was 12 to 27%), trips weighted towards the hub, the draw cap strict (it was exceeded near the camera), ground looked up every frame within 20 studs, bodies fade over 0.3 s as they enter or leave. Snapshot 588 of 900 bytes, sim 0.34 ms a step. NOT measured: a phone's frame rate. | Script sync only, then the done-test in a play test |

Not done from Part B: the done-test itself (needs the owner's Rojo sync, the place's scripts being older than main); more body looks (45 exist, 90 walkers repeat them); fixing how a turn maps sideways offsets (walkers released together from side-by-side places at a kerb brush at the turn) and the queues from two walks that meet at one corner hub (they can stand within a stud for a whole red).

## Status of Part A, phases 11, 12, 14, 15 (carried out 2026-11-26 by another agent)

| Phase | State | What the owner has to do |
|---|---|---|
| 14 characters | Looked at: a suited R6 body under HQ's sergeant's-office key at 6 studs (`refs/p14-suit-under-key.jpg`, `p14-suit-dark-east.jpg`). The cut reads, the wool was flat colour; in the dark east the body separates from the wood and blinds. Suit wool re-baked (`suitwool` look, roughness 0.85 to 0.62, stronger weave normal, 256 px kept): Core 43. Not seen in Roblox (a local texture cannot be put on a SurfaceAppearance live). Rim light not judged: it rims real players only, and the test bodies were bots. | Import `DeathsGambitModels_Core.fbx` v43, script sync, then look at a suited player under a key |
| 15 low quality | Done: captures at levels 1, 3, 5, 10, 21 (`refs/p15-*.jpg`); bloom is what is lost between 10 and 5; maps take `LightingPresets.lowness` variant (more colour, contrast, air, fill under 55/255); `LightingController` reads the quality level. Spec 15 of 15 passed in a rojo bundle. Controller not run in the place. | Script sync |
| 11 light like the pictures | FINISHED 2026-11-29 (Maps Agency 45, Maps Campus 40; previews only): keys, dark corridor, bands, kitchen strips, `FILL_ROOMS` rows to tune live (see the Phase 11 result). Earlier: step 3 done (exit signs): a new green sign and light at the science hall's far wall, every exit light 8/0.4 to 13/0.8, Campus 36. Not done: strip lights under cabinets (the lab has no wall cabinets), a darker lower band on the hall wall (it already has a wood dado), keying more small rooms (`FILL_ROOMS` factors are tuned by eye, not blind), Tokyo. | Import Campus v36 and look at the hall from its south end |
| 12 surface detail | Built 2026-11-26 (Maps Agency 38, Maps Campus 37) and finished 2026-11-29 (Maps Agency 44, Maps Campus 39; seen in Blender previews only, not in Roblox): wear marks (scuffs, tape marks, switch grime, stains under pipe joints), pipe runs near ceilings, small notices and clocks in HQ's security office, interview hall, copy, locker, break rooms and corridor, and in the University's labs and science hall. See `docs/agent-memory/surface-detail-phase-12.md`. Part 2: the pipe stain drawn per wall colour (four tones in the one stain cell; colour carries the softness), things on top of things in HQ 38F's service rooms and the University's labs and hall (`venues/*/tidy.py`), 39F wear, pipe runs, notices and clocks, the canteen and library wear, notices and clocks. See `docs/agent-memory/phase12-part2-tidy-stain-tones.md`. | Import Maps Agency v44 and Maps Campus v39 (no Models file changed), then look at the copy room's and interview hall's pipe stains, the locker room's coats and the forensic lab's crates |

Phase 12 note: the HQ sergeant's office walls east and south are wood dado plus a blinds window with no solid wall above it, so a clock or notice has no wall to stand on without an edit of the partition; the room's candidates are the west bookshelf wall (shelves) and the door's outer face. Do it with a Blender preview of the room before an export.

Phase 12 result 2026-11-26: the ceiling tile grid already existed in the `Ceiling` surfaces (a normal-mapped 4 x 4 joint), drawer labels already sit on the Agency's `BureauCabinet`, cork boards are the `PinBoard` prop. Added: `maps/wear.py` (WearOffice sheet, Agency only, 0.26 MP), `kit.wear`, `kit.pipe_run`, the `AgencyNotes` print sheet (0.26 MP) with `fit.notice`, geometry fire notices for the campus (it is 0.07 MP over its line and stays so: its wear is drawn from the grime sheet's own cells). Agency 125.20 / 127.66 MP, 107,838 / 112,761 triangles; Campus 160.35 MP (unchanged), 161,927 / 166,763 triangles. The sergeant's office was left alone (see the note above). Left: step 4 (things on top of things), Tokyo, 39F, the canteen and library.

Phase 12 part 2 result 2026-11-29: the stain (WearOffice cell 1) is now four patches, one per wall family (light, grey, dark, pale), each a darker, quarter-duller version of its wall, so it reads as damp on every wall and its rim vanishes into the wall (the engine's alpha cut-off is left alone). Step 4 is done as map geometry from flat materials (no props file, no megapixels): cartons, mugs, folders, coats on a rail and a briefcase in HQ's security, interview, copy, locker and break rooms; wooden crates, books, mugs, a satchel and white lab coats in the forensic lab, chemistry lab, specimen room and science hall. 39F got wear on every partition but the director's, pipe runs (forensics, lockup, servers, archive, corridor), notices by doors and clocks; the campus cafeteria got scuffs, switch plates, notices and a clock, and the library wear, notices and clocks. Agency 125.20 / 127.66 MP, 110,692 / 112,761 triangles; Campus 160.35 MP (unchanged), 163,787 / 166,763 triangles; no budget exception added. Left: Tokyo (no triangle allowance, a wear sheet would add megapixels), the sergeant's office, a look in Roblox.

### Done-test, 2026-11-29 (another agent, play test on Tokyo, scripts = main at 8e817825)

Watched in a play test (`MapService.build("TokyoDistrict")` + `Mechanics.adopt`, lamps turned to WALK, a server-side sampler
at 5 Hz over about two lamp cycles, stills from `screen_capture` with its own camera) and on the real layout through the
bundle (`watch.luau`, seed 2, 300 s). Results and the exact method are in `docs/agent-memory/crowd-done-test-2026-11-29.md`.
Kerb groups, crossing together, thinning, passing, leaving and arriving: seen. "Nobody walks through anybody": 0.06 to 0.08% of pair samples under 1.2 studs, 0.011% under 0.6; no walker stepping through anyone. The spec "Tokyo's crowd adds
nobody" (expected 91, got 19) was the spec: its toy walk was 40 studs long and seeding drops a walker with no free place,
the live crowd has 90 walkers (94 records with the 4 clerks). The spec's walk is 600 studs now. Still open: the two leftovers
(side-by-side release at a turn; two queues meeting at a corner hub) are not fixed.

