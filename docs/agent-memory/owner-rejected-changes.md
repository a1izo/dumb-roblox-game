---
name: owner-rejected-changes
description: Changes the owner explicitly rejected and had removed (never re-add them), and one still unresolved
metadata:
  type: feedback
---

The owner had these taken out; do not bring them back (or anything like them) unless the owner asks:

- **Modelled suit fists** (SuitHandL / SuitHandR, see-through arms, Suit.HAND 0.7; de4b91f and the cuff/pen part of
  8831a50): removed 2026-11-01 at the owner's word ("remove the hand things"). Hands are the classic skin hand at
  the arm's end (Suit.HAND 0.35), the arm solid. The fist meshes and their builder were deleted too (Core v34,
  2026-11-03).
- **Hiding hats, hair and masks in close shots** (the accessory guard, 2026-12-22): removed 2026-12-23
  ([[never-hide-to-fix-clipping]]).
- **Resolved 2026-11-30, it stays: the Deathsinger forming on "EAT IT!" in Diavolo's role scene** (394e2a9,
  re-applied as 63e7a2a). The owner had once said "ignore his commit for the shinigami" (2026-10-28); asked "keep or
  remove?" on 2026-11-30 they answered "yeah sure", read as keep ([[owner-answers-2026-11-30]]). Do not remove it.

**Why:** both were pushed by an agent on its own judgement after the owner had decided otherwise; one came back after
being removed.
**How to apply:** before changing something another agent or the owner settled, check this list and the git log for
a revert; when the owner rejects a change, add it here.
