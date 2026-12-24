# A win as a scene

2026-12-23. A cut in `WinCuts` with `scene` and `shot` is played by `SceneDeaths` (module, preset and shot like a shop death),
its "victim" the winner. Length in WinCuts = the shot's LENGTH (a spec checks it). To see one: `allCosmetics`, equip the item
(`ShopRequest`), `forceRole` the owner to that side's lead, start a match, debug cue `win` with the side.

Never `require` a client controller from the command bar or the MCP: it loads a second copy that never started (black screen,
errors that are not in the game).

Handwriting that must be as wide as the pen runs: measure with `TextService:GetTextBoundsAsync`; `TextBounds` of a new label
is wrong until it has been drawn, and the last line was cut short.

A set's room can have more than one user: the archive (sets/archive.py) was made for the old finalPageBureau and is where
the match ending OutroBureau plays. Before a room is taken out, grep its x and z in art/scripts/cinema/shots, not only its
name: the shots write the origin as numbers.

Seen on Case Closed (2026-12-23): the set's own lamps and the lamp props (BankerLamp, BureauFloorLamp) light the room on top
of the shot's lights and every wall comes out the same grey. Turn them down while the scene plays (`dim` in
SceneDeaths/WinCaseClosed.luau) before touching the shot's own lights. To find which lamp does it, turn on one at a time in a
running scene and film it. A win with somebody else in it: `pair = true` in WinCuts, and the scene gets them as `ctx.saluter`.

A player's face on something in a scene: `rbxthumb://type=AvatarHeadShot&id=..&w=420&h=420` on a SurfaceGui, preloaded; bots
have no picture, so draw a shadow (`face` in SceneDeaths/WinCaseClosedCoven.luau). A set's own prop that a shot moves itself
(a door) is put away with LocalTransparencyModifier while the scene plays. A flat prop with a pin or a knob on it: its pivot
"centre" is the middle of the whole box, pin included, so the card sits behind that point (CasePhoto: 0.08).

Seen on Checkmate (2026-12-24): light in the game needs a third to a half of what looks right in the stills, and ivory burns out
first. A set's own mist emitter thickens into a blue wall in a long scene: emitters off while it plays. New props for scenes go
in the prop set "Scenes" (pack DeathsGambitModels_Scenes: the Meeting pack is at its 20 MB); a new set has to be named in
build_props.py, maps/export.py and Tests/Scenes.spec.luau. Look at small falling things up close: the king fell through a pawn
in a view where a hand hid it.
