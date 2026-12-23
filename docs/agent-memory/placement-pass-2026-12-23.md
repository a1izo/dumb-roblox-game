---
name: placement-pass-2026-12-23
description: What was wrong with where props stood on the three maps, how it was found, and that it is in the place (v697)
type: project
---

The owner, 2026-12-23: "theres some placement bugs most predominantly in the office map but im sure on the other too".
`art/scripts/find_placement.py` (new) lists props that stand wrong: a plain back in the open, a front to the wall, a chair
turned from its desk, a prop in a wall or in another prop. Tree crowns, easels and island cases show up and are fine: look
at each with `run_maps.py --eyes`. `find_defects.py` looks at the map's own faces.

Fixed in the scripts:
- Agency: the forensics chair, the operations sideboard, two whiteboards, a copier, a sofa, two water coolers, the coat
  stands and bins; 28 flickering overlaps of contact shadows with rugs (contact.py lifts them on a rug).
- Campus: snow-covered props stood in heated halls (four notice boards, two signs, two busts, a bin: now cork boards and the
  Hall... props, `props_refit._dry`); the chemistry chalkboard faced the wall; a cork board was behind a chalkboard; lab coats
  hung over a window.
- Tokyo: 180 flickering door frames on the small fronts (buildings.py), four air conditioners.

**Why:** a wall prop placed by coordinates alone lands on a window or inside the wall: read the wall's solids first (Campus
science hall west wall: face x 49.4, piers z 37.4 to 44.2, 47.8 to 53.2, 56.8 to 62.2, 83.8 on).
**How to apply:** one Blender map render at a time beside Studio: four at once ran the graphics card out of memory and hung.
Two finder runs or prop builds together are fine.

All of it is exported and in the place since v697 (Maps Agency 46, Campus 44, Tokyo 51; Models Agency 19, Campus 17).
