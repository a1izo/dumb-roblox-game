# Plan 15: painted walls with a sheen, contact shadows, each room's fill light

Read [RULES.md](RULES.md) first. **Starts after plan 14 is merged** (both export the University).

## The owner's words

"yes" to a sheen on painted walls and to more contact shadows (dark strips in ceiling creases and wall corners).

## What is there now

- **Painted walls** are fully matt: the plaster looks (`PlasterLight`, `PlasterGrey`, `PlasterDark`, `PlasterCream`,
  `PlasterGreen` in `art/scripts/maps/scanlib.py`) have roughness about 0.62. The live test of 2026-11-14
  (`graphics-and-crowd-plan-2026-11-13.md`, Phase 10 result) found that 0.35 to 0.5 turns the cream plaster a cool
  lilac-grey, because the walls then reflect the dark blue sky. **The owner was not reminded of that side effect when
  they said yes**, so the goal is a sheen that keeps each wall's colour.
- **Contact darkness** (`art/scripts/maps/contact.py`): stepped dark strips under furniture and along the feet of
  walls, ON in Bureau HQ only (`CONTACT_DARKNESS` in the Agency venue). Extending them to ceiling creases and the inside
  corners of walls is the "more contact shadows" the owner said yes to. It changes meshes.
- **Fill light per room** (`FILL_ROOMS`): first guesses waiting to be tuned by eye in the game
  (`phase11-keys-bands-phase13-clocks-blinds`): HQ observation 0.4, security 0.6, copy room 0.6, lockers 0.5,
  39F forensics 0.7, lock-up 0.6, server 0.5; University exam HQ 0.4, proctor 0.5, club locker room 0.4, kitchen 0.5,
  booth 0.5. The kitchen's strip lights under the hoods are also "to tune live".
- Triangle room left: HQ about 2,000 under its line (110,692 of 112,761), the University about 3,000.

## Steps

1. **The sheen, tried live first.** In a play test, swap a flat roughness map onto a plaster wall at run time (the
   `EditableImage` trick in `surface-roughness-live-test-2026-11`, no upload) and find a roughness that gives a sheen
   under a lamp while the wall keeps its colour. Try warming the colour map to offset the blue, the map's grade, and a
   higher roughness (0.5 to 0.55). Stills of each try beside today's wall, HQ and the University. **Gate 1: the owner
   picks.** If no try keeps the colour, show the best and let the owner choose.
2. Write the chosen values in `scanlib.py` for the plaster looks only; `--retexture` exports of the venues that use
   them.
3. **Contact shadows in creases and corners**, HQ first: extend `contact.py` to the line where wall meets ceiling and
   to inside wall corners; keep within the triangle room; `check_v2` (z-fighting finds). Stills from the place.
   **Gate 2.** Then the University and Tokyo if the owner wants them there too (Tokyo has almost no triangle room).
4. **Fill light per room.** In a play test, try each room's factor by eye (with the room's key light on), write the
   chosen numbers into the code, and do a lights-only export (`export-restores-binaries`: put the FBX and blend back,
   commit the data and scripts).
5. The place keeper imports each venue (plan 00's route). Before and after stills of each room to the owner.

## Done when

Painted walls with a sheen the owner picked, in the colours they had; contact shadows in creases and corners in HQ (and
wherever else the owner said); every `FILL_ROOMS` factor tuned in the game; `check_v2` ok on every venue exported;
imports in the place.

## Files

`art/scripts/maps/scanlib.py` (plaster looks), `art/scripts/maps/contact.py`, the venues' `__init__.py` and lighting
data, the venue exports. Shares the Agency, Campus and Tokyo venues and `art/scripts/maps` with plan 14.

## Log

| Date | Who | What |
|---|---|---|
| 2026-12-22 | a1izo coordinator | The sheen cannot be judged live: made-at-runtime textures are blocked by an experience security setting (the owner's), and local roughness maps change nothing. It needs that setting or a test import. Contact shadows and room light wait for plan 14's yes. |
| 2026-12-24 | a1izo coordinator | The sheen is skipped (the owner's word). HQ: soft dark in 62 ceiling creases and 63 inside corners (`contact.creases`, `contact.corners`), no flicker finds, 111,754 of 112,761 triangles before the last lift. The seven rooms looked at in the game: only the observation room changed (fill 0.72, reach 15). Maps Agency 49, asset 98506595584551, seen in a match, 632 tests pass. Left: the University's five rooms, Tokyo's bright spawn. |
| 2026-12-24 | a1izo coordinator | The University's five rooms looked at in the game: fill lights kept. Fixed instead: pale squares round the arched windows (`arch_head` `face_in`) and the canteen kitchen's bleached floor. Maps Campus 46, asset 128593658351092, seen in the proctor's office and the kitchen, 632 tests pass, place v803. No strips on the University or Tokyo (no triangles to spare). |
| 2026-12-24 | a1izo coordinator | Tokyo's bright spawn: two street lamps stood seven studs apart at the scramble's north corner. The avenue's one (`ave_nw` 78) is gone; the zebra reads as paint again. The meshes did not change (still Maps Tokyo 51), so scripts only. Seen in a match, 632 tests pass, place v806. This plan is done. |
