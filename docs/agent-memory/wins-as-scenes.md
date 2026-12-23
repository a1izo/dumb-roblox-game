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
