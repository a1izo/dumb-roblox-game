# Plan 12: the Operative's clipping, and an accessory guard for every scene

Read [RULES.md](RULES.md) first.

## The owner's words

"operative has a few clipping issues with player accesories and the id when camera zooms in"

## What is there now

- **RoleOperative** (`art/scripts/cinema/shots/role_operative.py`, 19.0 s), rebuilt 2026-11-17: the Operative gears up
  at a locker (the badge, the cuffs, the earpiece, the tie) and walks out. Reference: `art/refs/cinema/RoleOperative.toml`.
  Notes: `operative-gearup-lessons` (the badge case is 0.86 studs; the insert needs the lens 2 to 3 studs away at fov
  18 to 24, and the arm hides it unless the lens sits above the arm line).
- The badge: the `BureauBadge` Core prop (Core 42, `badge-remake-2026-11-17`). **Shot C, 5.2 to 8.0 s**, is the badge
  insert: a slow arc round the case at fov 24 to 18. The "ID when the camera zooms in" is most likely there, or in the
  close shots at 11.9 to 13.7 s (fov 27 to 23).
- The scene stars the player's own avatar, accessories and all. The Luau stage (`Presentation/Stage.luau`) collects an
  actor's accessories (`self.worn`) for `keepSight`; check what the Blender shot player (`ShotPlayer.luau`) does with
  them. Nothing today stops a hat, hair or back item passing through a locker door, a prop or the camera.

## Steps

1. Reproduce. Play RoleOperative in the place as the Operative with three or more avatars with big accessories (long
   hair, a tall hat, wings or a back item, a face item) and one plain avatar. Log every clip: time, which accessory into
   what. At the ID: what exactly passes through what (the card through the case, a finger through it, hair in front of
   it, the camera inside something). Stills of each.
2. **The accessory guard** (one piece of code every scene that stars a player can use: role scenes, deaths, wins).
   For each shot, an accessory that would pass into a prop or come between the camera and the subject's face is hidden
   for that shot; accessories that stay clear stay on. Never strip the player's look in wide shots, never leave them
   bald in every frame. Decide per accessory and shot, from the shot's camera and the props' boxes. Put it where both
   `ShotPlayer` and `Stage` can call it.
3. The ID: fix the case, the hand pose or the camera so nothing passes through it at shot C's lens; check from the shot
   camera with `review_stills.py` and then in the game. If the badge model itself is wrong, that is a Core props change
   (shared file).
4. Watch again in the place with the same avatars. Before and after stills to the owner. **Gate: the owner's yes.**
5. Tell plans 11 and 13 the guard is in (Diavolo has accessory clipping too).

## Done when

No clip-through in RoleOperative with the test avatars, the ID clean at every zoom, the guard merged and used by
RoleOperative, the owner said yes.

## Files

`role_operative.py`, `ShotPlayer.luau` and/or `Stage.luau` (the guard), the badge prop only if needed. Shares
Animations.blend if poses change, the Core props file if the badge changes.

## Log

| Date | Who | What |
|---|---|---|
| 2026-12-22 | a1izo coordinator | AccessoryGuard built and in every shot scene (Presentation/AccessoryGuard): in a close shot it hides a worn piece that stands between the camera and the face or prop; a mask stays off for the whole scene. Scenes now wait for their light behind black (SCENE_LEAD 1.6), so no dark opening. Watched in the game: Operative with hat, hair and mask, and with hair only; Diavolo with all three; Ace and Butler with a plain avatar. Not watched: the real briefing. 634 specs passed. Waits for the owner's yes. |
| 2026-12-23 | a1izo coordinator | The accessory guard taken out of every scene: the owner never asked for things to disappear. The badge close-up filmed from in front and level with the case instead. Watched in the game with a tall hat, long hair and a gas mask: Operative, Diavolo, Ace, Butler, arrest, eyes deal, heart attack. 632 specs pass. |
