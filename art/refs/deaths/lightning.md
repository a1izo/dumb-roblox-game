# Struck by Lightning: the new staging (2026-12-23, not built yet)

The owner's mark: fix, keep the idea. Nod: the bishop's round in Caddyshack (the best game of his life, a missed easy putt, a
word to the sky, the bolt). The game's own line stays true: "picked out by a bolt from a clear sky".

**Wrong with the old one:** too dark to read; nobody does anything, they look up and are hit; the text says a clear sky and a
storm rages; nothing pays off.

**One sentence:** the putt of their life stops on the lip, they shake the club at a clear sky, and it answers.

| t (about 14.5 s) | what |
|---|---|
| 0-2.6 | The storm has just passed, gold and washed blue over a golf green on the same hill; somebody bent over the ball |
| 2.6-4.5 | Face, then club and ball: the putt |
| 4.5-7 | Along the grass with the ball: it curls to the hole and stops on the lip |
| 7-8.5 | They stare, then shake the club at the sky, from low under it: nothing up there but blue |
| 8.5 | The bolt (white flash only for the player it belongs to, none under Reduce motion) |
| 9-11 | Stiff, sooty, smoking, club still up; over they go backward like a board |
| 11-13 | The thud shakes the green and the ball drops in the hole |
| 13-14.5 | From above: them, the flag, the scorched grass, the name card |

**How it was going to be built**
- Set: a new file `art/scripts/maps/venues/sets/golf.py` in the Sets venue, far from the other sets (about x 700, z 700). Hill by
  `scenes/parts.heightfield`, the green a mesh of rings with a real hole (radius about 0.4) and a white cup, mown stripes from a
  new surface beside `_grass` in `maps/scenesurf.py`, the bare oak (`parts.bare_tree`), trees round the edge to close the horizon.
- Sky: a new "Clear" in `art/scripts/scene_skies.py`; its six pictures need carrying in the Sets import (`TEXTURES`, as Scenes does).
- Props, set Meeting v12: putter, ball (radius about 0.16), flag pin, golf bag.
- Shot `death_lightning.py`; `SceneDeaths/Lightning.luau` rewritten round ShotPlayer like `Selection.luau`; soot = its stone skins,
  dark; the preset `lightning` in LightingPresets made a bright evening; Cosmetics `scene` = length - 2.4.
