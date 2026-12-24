---
name: contact-dark-lifts
description: How far the soft dark strips (contact.py) must stand off ceilings and walls so nothing flickers, and how to read the flicker finds after an export (2026-12-24)
metadata:
  type: project
---

`contact.creases` and `contact.corners` lay the soft dark where walls meet the ceiling and each other (HQ only so far).

- Off a wall: 0.15. At 0.04 the strips fought the grime (0.03), the scuffs (0.07) and the door frames; at 0.1 the black trim.
- Off a ceiling: 0.1. At 0.04 they fought the plaster and slat ceilings that hang a hair under the slab's.
- `check_v2` says "ok" even with flicker finds. Read them in `art/export/scenes/<Venue>.json` ("finds", kind "zfight"): the
  first try had 53, all ours.
- A room's row in `FILL_ROOMS` may carry an eighth number, how far its fill reaches (a long narrow room's far end).

Related: [[bounce-lights-are-the-flat-wash]], [[phase11-keys-bands-phase13-clocks-blinds]].
