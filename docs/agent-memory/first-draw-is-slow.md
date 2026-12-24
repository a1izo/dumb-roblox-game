# The first time a prop is drawn it has no picture

2026-12-23. PreloadAsync only downloads. The first time a prop is on screen its picture takes about 2 s more (grey, white or
black until then); after that it is ready at once for the rest of the match, also as a new clone. So `ShotPlayer.warm(names,
seconds, true)` draws every scene's props behind the match loading screen (`MapPreloader.behindBlack`, set in
`init.client.luau`; not on touch screens). A new scene is in it by itself, through `SceneDeaths.names()`.

Downloads go side by side (`MapPreloader`, 8 groups at once): one after another the join took 35 s and more, each group
waiting for its slowest picture. No group is waited for longer than 12 s: one that hung held the loading screen up for good.

The warm-up must have every prop in plain view: one that stands behind another is not drawn at all. Until 2026-12-24 the grid had
88 places with the rest behind them, and the newest scenes' props still came up black. `ShotPlayer.warm` now makes a place for each.
Measured the same day: 2.2 to 2.6 s from the first time on screen to the full picture, downloaded or not. So a win cutscene has
`Config.WIN_LEAD` (2.7 s) of black; every other scene keeps `SCENE_LEAD` (1.6 s).
