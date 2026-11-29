---
name: phone-touch-kit-2026-11-29
description: 2026-11-29 phone touch targets: Tokens.touch is 62 layout px on phones (Kit/Layout syncs it), 48 elsewhere; scan of PlayerGui buttons under 44 px on screen went 139 to 10 (debug panel only)
metadata:
  type: project
---

`Kit/Layout.luau` sets `Tokens.touch` = 62 while `Responsive.class()` is "phone" (44.6 px on screen at the smallest phone scale 0.72), 48 otherwise;
it listens to `Responsive.Changed`, and screens read `Tokens.touch` when they build. `Kit.button` heights come from `heightOf` (was a load-time table).
Hard-coded heights raised with `math.max(N, Tokens.touch)`: settings tab rows, slider track hit area (visual line unchanged), lobby profile/leaderboards links,
shop browse row, Hack/Arrest/Butler/Practice big buttons. Desktop and tablet stay at 48 / the old numbers.

Scan (Play, DGForceDevice=phone, 749x388, scale 0.776, every TextButton/ImageButton in PlayerGui incl. built-but-hidden windows, AbsoluteSize.Y < 44):
before 139 of 166, after 10 of 166 (all DebugPanel buttons, dev only). Visible-only: 4 of 6 before (Trial and streak buttons 37 px), 0 of the player UI after.
Settings window picture fits (818x314 on an 843 wide capture, body scrolls). 640x360 and 733x391 were not run (the viewport cannot be set in Play); the
layout width at scale 0.72 is 889 and windows already clamp. Not seen: the Death's Manual name lines (they build on demand).
Pictures: art/export/previews/eyecheck-2026-11-29/phone/touch_*.jpg. Method: [[phone-fixes-2026-11-29]].
