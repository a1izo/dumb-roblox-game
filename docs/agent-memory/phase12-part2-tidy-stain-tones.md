---
name: phase12-part2-tidy-stain-tones
description: Phase 12 part 2 (2026-11-29): the pipe stain drawn per wall colour (colour carries the softness, alpha stays a cut-off), "things on top of things" in HQ 38F and the University labs (venues/*/tidy.py), 39F wear + pipes + notices, canteen and library wear; Maps Agency 44 / Campus 39 to import; traps
metadata:
  type: project
---

Finished from [[surface-detail-phase-12]] and [[phase12-fixes-agency43-campus38]]. Seen in Blender previews only (not in Roblox).

**The stain.** `wear.py` `_stain(r, wall)` draws four 2 x 2 stud patches (128 px each, 64 px a stud) in quadrants of the same
stain cell of `WearOffice` (no new megapixels): tones `light` (PlasterLight), `grey` (PlasterGrey), `dark` (PlasterDark and
ConcreteDark), `pale` (TileMetroGrey). The softness is in COLOUR, not alpha, because Roblox treats the sheet's alpha as a cut-off
near 0.5: alpha is 0.92 wherever the patch is more than a trace (stippled rim), and the colour runs from the wall's own colour at
the rim to a darker, quarter-duller, slightly brown version of it at the heart, with a tide line just inside the rim. So the rim
vanishes into the wall and the edge reads soft whatever the engine does with alpha. `kit.pipe_run(..., tone="light"|"grey"|"dark"|"pale")`
picks the quadrant (`kit.wear_quad(..., tone=)`); each call site names the wall colour it lands on (side `n` of a wall running
east is north, of one running south is east: read `mat_n` / `mat_s` of the partition). Campus stains still come from the grime
sheet (no new sheet there). Preview: tan copy-room wall reads damp; grey interview hall, corridor and 39F walls read as a
darker grey patch of the same hue (no tan mud).

**Things on top of things.** `venues/agency/tidy.py` (archive cartons: body, lid, tape, hand hole; mugs; folders and sheets; coats on
a wooden rail; a briefcase) and `venues/campus/tidy.py` (own look: wood specimen crates, book stacks, enamel mugs, a satchel, white
lab coats). Map geometry from flat materials (new flat entries in matlib FLAT: Cardboard, CardboardDark, Manila, MugWhite, MugBlue, Coffee,
CoatTan/Navy/Grey/White, BookRed/Green/Blue/Tan, BagBrown), no props file, so no Models version change and no megapixels. Seeded per
place; a stack never repeats its neighbour's shape. Where: Agency security (cartons on two west cabinets, mugs and a folder at the
CCTV counter, a briefcase by the duty desk), interview rooms (cartons in room 1's corner, coats in room 2), copy room (cartons on
two cabinets, folder and mug on the table, a carton on the fax counter), locker room (cartons on three locker banks, coat rail, a
briefcase), break room (mugs, folders, carton on the counter, coat rail). Campus forensic lab (crates on the shelf and oak cabinet, mug,
books, satchel), chemistry (mug, books, lab-coat rail), specimen room (crates on two shelves, mug, books), science hall (coat rail,
satchel).

**39F and the left-out rooms.** `upper.py` wraps `fit.partition` so every partition has `wear=True` except the director's two (damask).
Pipe runs: forensics (east wall, tone light), lockup (dark), servers (grey), archive (grey), corridor (grey). Notices by doors where the
wall is solid (glass walls have no solid stretch: a first try put notices in glass), clocks in forensics, archive and canteen.
Campus cafeteria: the walls are masonry shell, not partitions, so `campus/tidy.py` `mark()` / `switch()` paste grime-sheet scuffs,
switch plates and notices by hand and a clock hangs over the north door; library: wear on the two long partitions, notices and clocks
by the circulation door and the reading room's west wall. Sergeant's office and Tokyo untouched (Tokyo has no triangle allowance and
a wear sheet would add megapixels).

**Traps.**
- A prop's front is its local -z (rot 0 faces -z): put a carton's hand hole and a satchel's buckle on -z, or `finders.oneside` flags the
  face seen from the room.
- Things standing on a PROP (cabinet, shelf, locker) need a bottom face: props are not in the map mesh, so the finder sees up under a
  skipped bottom into the box. Only a box stacked on another map box may skip -y.
- Do not stand things on the fume hoods: the flue stands up through the top (crates floated).
- Campus has no `Leather` texture: using it added 0.04 MP to a venue already 0.07 over. A flat `BagBrown` costs none.
- The notice and wall-clock helpers are not interchangeable between maps (Agency `AgencyNotes` sheet; Campus builds its notice from boxes).

**Numbers.** Agency 125.20 / 127.66 MP, 110,692 / 112,761 triangles (was 107,864; +2,828); Campus 160.35 MP (unchanged, the old 0.07 overrun),
163,787 / 166,763 triangles (was 161,941; +1,846). No budget exception added. Imports owed: Maps Agency 44, Maps Campus 39 (no Models file changed).

**Why:** the plan's phase 12 steps 2 and 4 and the rooms it left out. **How to apply:** pick the stain tone from the wall's material; check a new
thing for oneside finds with `check_v2.py <Venue>` after an export.

**Checks (final).** budget.py: no new exception, Campus still the old 0.07 MP over. `check_v2` Agency and Campus ok (Agency finds zfight 28 = the old rugs); a first Agency run flagged 7 z-fights (tape strip 0.015 over the lid, neighbouring coat sleeves) and 2 oneside finds (hand holes on the back), a Campus run one z-fight (cafeteria scuff on its wood dado): all fixed. `find_ghosts.py` flagged the mugs, floor cartons, briefcase, satchel and books (a body walks into them): each now carries a small `s.collider` when it stands within reach (below y 4.8); nothing of `tidy.py` is listed after. Run it as `blender -b --factory-startup --python art/scripts/find_ghosts.py -- Agency Campus --out DIR`; the other scripts need Blender's bundled python (`.../Blender 5.2/5.2/python/bin/python.exe`), the system python is a Store stub.
