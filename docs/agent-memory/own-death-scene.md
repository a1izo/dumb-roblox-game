# Always test a death as the dead player too

A death's scene looks fine when a bot dies. On the dead player's own screen (found 2026-12-22) "You died" lay over the
whole scene, and their ghost standing up about 9 s in took the camera away before its end. Now `WorldFx` stays silent for
a cause with a scene of its own, and `CameraDirector.take(seconds, true)` keeps the camera through a new body.

A new death scene should end on its own picture with the name over it: `closes = true` in its `SceneDeaths` module, and
`ctx.closing()` puts the card up. Then the body in the unlit map is never shown after it.

Two traps when testing (2026-12-22): the debug command `skipCutscenes` also turns the vote's scene off, so leave it out
to see Voted out; and running the specs in a play session breaks the match in it, so run them last.
