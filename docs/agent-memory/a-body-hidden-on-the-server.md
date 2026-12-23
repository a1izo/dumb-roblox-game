# A lead who is not in their own scene (2026-12-23)

"Taken by the dark" vanishes the body on the server the moment they die (the owner, 2026-11-10: nothing is left of them), and
the death scene copies the body after that: the copy was see-through for the whole scene, its held torch flying about alone. The
old smoke scene hid it. `RagdollService.collapse` now writes how each part looked (`LWasSeen`) before it hides it, and
`Stage.copyOf` puts that back on the copy. Anything else that hides a body on the server by `Transparency` has to do the same.

Also from this scene:
- `kit.picture` hangs facing the way its angle says: on the east or west wall of a set the angle is `90 * side` (side +1 east);
  the other way round it is inside the wall and only its blank back shows.
- A busy damask paper ("Wallpaper") behind a close face fights it. The hall has its own plain striped paper (`WallHall`).
- Chrome as plain plastic (while the finer surfaces wait) looks like glowing white plastic. Black enamel reads.
- Studio answers "Target is not reachable" to the first upload right after a play test stops: just send it again.
