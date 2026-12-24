--!strict
-- The paid win cutscenes (shop overhaul, 2026-10-21; the owner's Q35): four small sets each built on every screen that
-- plays them (Presentation/WinCinema), starring a copy of the winner, 8 seconds each; and each of the four told for the
-- other side (2026-10-28, the user's ask: a scene for both Ace and the Coven), in a room of its own. Plain data, so the art scripts
-- read it too (art/scripts/review_win.py renders a set through its shots): numbers, strings, booleans and tables only.
--
-- Everything is in the star's floor frame: x to its right, y up, z behind it; the star's mark is the origin, facing -z.
-- What the star does is its clip (art/scripts/emotes/wins.py); what it holds is the clip's EmoteMeta props.
--
-- Rebuilt ones (from 2026-12-23) are scenes instead, as the shop deaths are: `scene` is their module's key in
-- Presentation/SceneDeaths, `shot` the shot made in Blender it plays (Shared/Cinema/Shots), `length` that shot's, `clip` only
-- the move on the shop's card. The rest of the fields are for the cuts still built here.
--
--   side      "coven" or "bureau" (the cosmetic's side: Cosmetics kind "win")
--   clip      the star's clip; length: seconds
--   grade     the screen's colour while it plays (saturation, contrast, brightness, tint)
--   vignette  its strength and colour
--   props     Core models: key, at (their pivot), turn (degrees about y), size (the biggest side; the model is scaled
--             to it), name (for the events), color (a stand-in's, until the import has the model), stand (dressing
--             for the stand-in room only)
--   room      the cut's room in the cutscene sets (art/scripts/maps/venues/sets: name, at = its mark's x and z there):
--             where it is built (a case's map is loaded) the cut plays in it; elsewhere (the lobby's shop) on its parts
--   parts     plain parts: name, shape (Block, Cylinder: along x, Ball), size, at (the middle), rot (degrees, x y z),
--             color, material, alpha (transparency), glow (Neon), light ({ color, range, brightness }), emit (an
--             effect: "flame", "fire" (out until an "ignite" event), "rain", "fog"), text ({ text, face, color, hidden,
--             tilt (degrees; a stamp's -8 when not given), font (a Roblox font family; Bangers when not given) }) on
--             a face of it, hidden,
--             stand (a stand-in for the room: walls, a floor, built only where the room is not)
--   city      the skyline below a roof: rows of buildings with lit windows (WinCinema.city, review_win.py city)
--   board     a chessboard: middle, squares across, square size, the two colours
--   shots     the camera, as EmoteCinema's: at, eye, look, fov, glide (seconds of easing from the shot before), to
--   beats     screen beats: flash (color, strength, seconds), still (color, seconds: the red-and-black freeze), shake (strength, seconds)
--   events    what happens on the set and when: at, act, and the act's own fields (WinCinema.ACTS)
--   sounds    cue slots at times (Shared/EmoteMedia.CUES style: the ids are the owner's)

return {
	-- The Final Page (rebuilt 2026-12-23): one line left in the book, and the door being broken down behind them.
	finalPage = {
		side = "coven",
		clip = "winFinalPage", -- (the shop card's move)
		scene = "winFinalPage",
		shot = "WinFinalPage",
		length = 16.4,
	},

	-- The Coven's Godhood one: a rooftop over a night city under a red sky. The winner walks to the edge, opens the
	-- Manual and its pages tear loose and spiral round them while the city's lights die block by block; it ends with
	-- the arms spread over the dark city, in Godhood's crimson.
	-- (Rebuilt 2026-12-22, the owner: the win most in need; the moment they love is Gojo hanging in the air. The winner
	-- walks between their kneeling followers, the Manual's pages tear loose, then up off the roof and out over the
	-- city, turned to face the ones who kneel, the sun behind their head: art/refs/cinema/WinNewWorld.toml.)
	newWorld = {
		side = "coven",
		clip = "winNewWorld",
		length = 11.5,
		room = { name = "rooftop", at = { 900, 0 } },
		grade = { saturation = 0.12, contrast = 0.12, brightness = 0.02, tint = { 255, 236, 226 } },
		vignette = { strength = 0.35, color = { 40, 4, 10 } },
		-- the ones who kneel, either side of the winner's way to the edge
		extras = {
			{ clip = "winFollowers", at = { -3.6, 0, 3.4 }, turn = -8 },
			{ clip = "winFollowersB", at = { 3.6, 0, 3.0 }, turn = 9 },
			{ clip = "winFollowersB", at = { -4.4, 0, -0.6 }, turn = -12 },
			{ clip = "winFollowers", at = { 4.5, 0, -1.0 }, turn = 11 },
			{ clip = "winFollowers", at = { -7.6, 0, 1.6 }, turn = -18 },
			{ clip = "winFollowersB", at = { 7.4, 0, 1.4 }, turn = 17 },
		},
		props = {
			-- (stand-ins: crates by the stair hut where the roof is not built)
			{ key = "Crate", stand = true, at = { 14.5, 0, 12.5 }, size = 4, color = { 90, 70, 44 } },
			{ key = "Crate", stand = true, at = { 15.6, 0, 8.2 }, turn = 20, size = 3.2, color = { 90, 70, 44 } },
		},
		parts = {
			{
				name = "Roof",
				stand = true,
				size = { 40, 1, 36 },
				at = { 0, -0.5, -1 },
				color = { 66, 66, 70 },
				material = "Concrete",
			},
			{
				stand = true,
				size = { 40, 1.4, 0.7 },
				at = { 0, 0.7, -6.9 },
				color = { 74, 73, 76 },
				material = "Concrete",
			},
			{
				stand = true,
				size = { 0.7, 1.4, 36 },
				at = { -19.65, 0.7, -1 },
				color = { 74, 73, 76 },
				material = "Concrete",
			},
			{
				stand = true,
				size = { 0.7, 1.4, 36 },
				at = { 19.65, 0.7, -1 },
				color = { 74, 73, 76 },
				material = "Concrete",
			},
			-- a water tank on legs, the radio mast with its red light, the stair hut
			{
				stand = true,
				shape = "Cylinder",
				size = { 5, 4, 4 },
				rot = { 0, 0, 90 },
				at = { -9, 4, 7 },
				color = { 40, 42, 46 },
				material = "Metal",
			},
			{
				stand = true,
				size = { 0.3, 1.5, 0.3 },
				at = { -10.4, 0.75, 5.6 },
				color = { 30, 30, 34 },
				material = "Metal",
			},
			{
				stand = true,
				size = { 0.3, 1.5, 0.3 },
				at = { -7.6, 0.75, 5.6 },
				color = { 30, 30, 34 },
				material = "Metal",
			},
			{
				stand = true,
				size = { 0.3, 1.5, 0.3 },
				at = { -10.4, 0.75, 8.4 },
				color = { 30, 30, 34 },
				material = "Metal",
			},
			{
				stand = true,
				size = { 0.3, 1.5, 0.3 },
				at = { -7.6, 0.75, 8.4 },
				color = { 30, 30, 34 },
				material = "Metal",
			},
			{
				stand = true,
				shape = "Cylinder",
				size = { 14, 0.25, 0.25 },
				rot = { 0, 0, 90 },
				at = { 8, 7, 5 },
				color = { 50, 50, 56 },
				material = "Metal",
			},
			{
				name = "Beacon",
				shape = "Ball",
				size = { 0.4, 0.4, 0.4 },
				at = { 8, 14.1, 5 },
				color = { 190, 20, 34 },
				glow = true,
				light = { color = { 255, 40, 50 }, range = 10, brightness = 1.2 },
			},
			{ stand = true, size = { 5, 7, 4 }, at = { 11, 3.5, 10 }, color = { 54, 54, 58 }, material = "Concrete" },
			-- the red sky behind the city, a brighter band along its horizon
			{ name = "Sky", size = { 2200, 900, 2 }, at = { 0, 180, -660 }, color = { 92, 10, 18 }, glow = true },
			{ name = "Horizon", size = { 2200, 90, 2 }, at = { 0, -30, -650 }, color = { 206, 58, 34 }, glow = true },
			-- gold from the sun's side along the deck, before the winner leaves it
			{
				name = "Rim",
				size = { 1, 1, 1 },
				at = { 0, 6, -11 },
				alpha = 1,
				light = { color = { 255, 150, 84 }, range = 30, brightness = 1.7 },
			},
			-- the winner in the air: gold on the shoulders from the sun, and a soft light on the face from the roof's side
			{
				name = "AirRim",
				size = { 1, 1, 1 },
				at = { 1.5, 15, -20.5 },
				alpha = 1,
				light = { color = { 255, 190, 104 }, range = 15, brightness = 1.3 },
			},
			{
				name = "AirFace",
				size = { 1, 1, 1 },
				at = { -3.5, 10.5, -8.5 },
				alpha = 1,
				light = { color = { 255, 206, 190 }, range = 17, brightness = 0.5 },
			},
			{
				name = "Fill",
				size = { 1, 1, 1 },
				at = { 3, 9, 15 },
				alpha = 1,
				light = { color = { 214, 176, 190 }, range = 34, brightness = 2.4 },
			},
		},
		-- the great gold sun, and the cloud over it (WinCinema.makeSun): `at` its middle, `size` the disc's
		sun = { at = { 0, 184, -640 }, size = 150, color = { 246, 178, 88 }, cloud = { 150, 30, 30 }, banks = 9 },
		-- the city: rows of buildings from 40 to 240 studs out, their tops from 40 below the roof to 10 above it
		city = { near = 44, far = 250, width = 300, ground = -80, low = 40, high = 88, seed = 7 },
		shots = {
			-- low on the deck behind them: the walk between the kneeling, the sun they walk to still behind its cloud
			{
				at = 0,
				eye = { 0.5, 1.5, 11.5 },
				look = { 0, 4.6, -6 },
				fov = 52,
				to = { eye = { 0.3, 1.5, 7.6 }, look = { 0, 4.4, -6 }, fov = 48 },
			},
			-- from past the edge: the Manual opened, the pages, the face going still
			{
				at = 2.4,
				eye = { 2.4, 3.1, -9.6 },
				look = { 0, 4.7, -4.5 },
				fov = 44,
				to = { eye = { 1.5, 4.0, -8.8 }, look = { 0, 4.9, -4.5 }, fov = 38 },
			},
			-- on the deck: the soles leave it
			{
				at = 4.2,
				eye = { -2.7, 0.5, -1.7 },
				look = { 0, 1.0, -4.7 },
				fov = 46,
				to = { eye = { -2.9, 0.5, -1.4 }, look = { 0, 3.2, -6.4 }, fov = 50 },
			},
			-- from behind the ones who kneel: very small before the sun, turning, as the city goes dark and comes back red
			{
				at = 5.4,
				eye = { 0.6, 2.5, 15.5 },
				look = { 0, 7.0, -16 },
				fov = 52,
				to = { eye = { 0.2, 2.7, 13.5 }, look = { 0, 8.6, -16 }, fov = 46 },
			},
			-- near, from under them, up to the face: the ring of the sun behind the head; then held
			{
				at = 8.0,
				eye = { -1.7, 7.8, -1.5 },
				look = { 0, 10.2, -16 },
				fov = 27,
				to = { eye = { 0.2, 9.3, -0.5 }, look = { 0, 12.7, -16 }, fov = 20 },
			},
		},
		beats = {
			{ at = 3.1, kind = "flash", color = { 255, 190, 120 }, strength = 0.22, seconds = 0.25 },
			{ at = 7.0, kind = "flash", color = { 255, 206, 120 }, strength = 0.28, seconds = 0.5 },
			{ at = 7.0, kind = "shake", strength = 0.06, seconds = 0.5 },
		},
		events = {
			{
				at = 0,
				act = "fx",
				kind = "ash",
				place = { 0, 14, -2 },
				box = { 30, 1, 22 },
				seconds = 8,
				color = { 190, 120, 90 },
				rate = 20,
			},
			{ at = 3.1, act = "pages", around = { 0, 5.6, -2 }, count = 22, seconds = 5.2 },
			-- rings of gold on the wet deck, as on water, from under the soles as they leave it
			{
				at = 4.5,
				act = "fx",
				kind = "wave",
				place = { 0, 0.12, -4.5 },
				color = { 255, 190, 96 },
				to = 9,
				width = 0.5,
				seconds = 1.2,
			},
			{
				at = 4.85,
				act = "fx",
				kind = "wave",
				place = { 0, 0.12, -4.5 },
				color = { 255, 190, 96 },
				to = 14,
				width = 0.6,
				seconds = 1.5,
			},
			-- the city goes dark, building by building; the cloud parts off the sun; the city comes back red
			{ at = 5.5, act = "cityOut", seconds = 1.2 },
			{ at = 6.5, act = "sunOut", seconds = 1.5 },
			{ at = 7.1, act = "cityOn", seconds = 0.8, color = { 255, 62, 46 } },
			{
				at = 8.0,
				act = "fx",
				kind = "embers",
				place = { 0, 5.0, -16.5 },
				box = { 9, 0.4, 5 },
				seconds = 3.4,
				color = { 255, 170, 80 },
				rate = 16,
			},
			{ at = 8.0, act = "pagesHang", around = { 0, 11.6, -16.6 }, count = 14 },
		},
		sounds = {
			{ at = 0, slot = "winWind" },
			-- (four steps over the wet deck)
			{ at = 0.45, slot = "roofStep", volume = 0.5 },
			{ at = 0.9, slot = "roofStep", volume = 0.55, pitch = 0.94 },
			{ at = 1.36, slot = "roofStep", volume = 0.6, pitch = 1.04 },
			{ at = 1.82, slot = "roofStep", volume = 0.65, pitch = 0.97 },
			{ at = 2.8, slot = "boilerPages", volume = 0.7 },
			{ at = 3.1, slot = "winPagesTear" },
			{ at = 3.1, slot = "duelAir", volume = 0.6 },
			-- the soles leave the deck; the rings run out over the water
			{ at = 4.5, slot = "snapWave", volume = 0.35, pitch = 1.3 },
			{ at = 4.5, slot = "starFall", volume = 0.4, pitch = 0.8 },
			{ at = 5.4, slot = "winCityDie" },
			{ at = 6.9, slot = "winGodhood" },
			{ at = 7.1, slot = "mapPowerUp", volume = 0.5, pitch = 0.8 },
			{ at = 8.0, slot = "winFire", volume = 0.35 },
			{ at = 8.0, slot = "boilerPaper", volume = 0.5, pitch = 0.85 },
		},
	},

	-- The Pin (the owner, 2026-12-22: "Build the pin win"): cornered in a garden at night by agents with torches, the
	-- winner hooks the ring at their throat and tears it out; the light goes, one spark burns at the throat, and the
	-- garden goes up. Out of the fire they come, the pin held up.
	pin = {
		side = "coven",
		clip = "winPin",
		length = 14,
		grade = { saturation = 0.6, contrast = 0.1, brightness = 0.02, tint = { 255, 214, 216 } },
		vignette = { strength = 0.25, color = { 24, 2, 8 } },
		extras = {
			{ clip = "winHunter", at = { -0.4, 0, -14.5 }, turn = 178, torch = true },
			{ clip = "winHunterB", at = { 4.6, 0, -16.5 }, turn = 164, torch = true },
			{ clip = "winHunterB", at = { -5.4, 0, -17.0 }, turn = 197, torch = true },
		},
		props = {
			{ key = "TreeSakura", name = "Bush1", optional = true, at = { -4.6, 0, -3.6 }, turn = 318, size = 8.4 },
			{ key = "TreeSakura", name = "Bush2", optional = true, at = { 4.9, 0, -3.2 }, turn = 130, size = 8.8 },
			{ key = "TreeSakura", name = "Bush3", optional = true, at = { -8.6, 0, -6.0 }, turn = 183, size = 10 },
			{ key = "TreeSakura", name = "Bush4", optional = true, at = { 8.9, 0, -6.2 }, turn = 353, size = 10.4 },
			{ key = "LobbyRoseBush", name = "Bush5", optional = true, at = { -5.6, 0, -9.4 }, turn = 333, size = 6.0 },
			{ key = "LobbyRoseBush", name = "Bush6", optional = true, at = { 6.2, 0, -9.8 }, turn = 271, size = 6.2 },
			{ key = "LobbyRoseBush", name = "Bush7", optional = true, at = { -11.5, 0, -8 }, turn = 14, size = 7.5 },
			{ key = "LobbyRoseBush", name = "Bush8", optional = true, at = { 11.8, 0, -8.4 }, turn = 238, size = 7.5 },
			{ key = "TreeSakura", name = "Tree1", optional = true, at = { -10, 0, -17 }, turn = 127, size = 17 },
			{ key = "TreeSakura", name = "Tree2", optional = true, at = { 10.5, 0, -18 }, turn = 332, size = 18 },
			{ key = "TreeSakura", name = "Tree3", optional = true, at = { -20, 0, -13 }, turn = 26, size = 18 },
			{ key = "TreeSakura", name = "Tree4", optional = true, at = { 20, 0, -14 }, turn = 80, size = 19 },
			{ key = "TreeSakura", name = "Tree5", optional = true, at = { 0, 0, -30 }, turn = 57, size = 20 },
			{ key = "TreeSakura", name = "Tree6", optional = true, at = { -14, 0, -29 }, turn = 190, size = 19 },
			{ key = "TreeSakura", name = "Tree7", optional = true, at = { 15, 0, -30 }, turn = 240, size = 20 },
			{ key = "TreeSakura", name = "Tree8", optional = true, at = { -9, 0, 12 }, turn = 126, size = 16 },
			{ key = "TreeSakura", name = "Tree9", optional = true, at = { 9.5, 0, 14 }, turn = 194, size = 17 },
			{ key = "TreeSakura", name = "Tree10", optional = true, at = { -19, 0, 8 }, turn = 278, size = 18 },
			{ key = "TreeSakura", name = "Tree11", optional = true, at = { 19, 0, 9 }, turn = 52, size = 18 },
			{ key = "TreeSakura", name = "Tree12", optional = true, at = { 0, 0, 25 }, turn = 293, size = 20 },
			{ key = "TreeSakura", name = "Tree13", optional = true, at = { -13, 0, 24 }, turn = 127, size = 19 },
			{ key = "TreeSakura", name = "Tree14", optional = true, at = { 14, 0, 25 }, turn = 6, size = 19 },
			{ key = "LobbyRoseBush", name = "Back1", optional = true, at = { -4.6, 0, 6.6 }, turn = 110, size = 5 },
			{ key = "LobbyRoseBush", name = "Back2", optional = true, at = { 4.8, 0, 7.4 }, turn = 208, size = 5.4 },
			{ key = "LobbyRoseBush", name = "Back3", optional = true, at = { -8, 0, 4.4 }, turn = 143, size = 5.6 },
			{ key = "LobbyRoseBush", name = "Back4", optional = true, at = { 8.4, 0, 4.0 }, turn = 93, size = 5.6 },
		},
		parts = {
			{ size = { 150, 1, 150 }, at = { 0, -0.5, 0 }, color = { 30, 40, 26 }, material = "Grass" },
			{ size = { 3.4, 0.1, 60 }, at = { 0, 0.02, -14 }, color = { 74, 62, 54 }, material = "Ground" },
			{ size = { 700, 300, 2 }, at = { 0, 60, -74 }, color = { 54, 6, 18 }, glow = true },
			{ size = { 700, 300, 2 }, at = { 0, 60, 60 }, color = { 44, 5, 12 }, glow = true },
			{
				name = "Fire1",
				size = { 1.4, 3.6, 1.4 },
				at = { -4.2, 0.43, 3.4 },
				color = { 255, 128, 52 },
				emit = "blaze",
			},
			{
				name = "Fire2",
				size = { 1.8, 4.4, 1.8 },
				at = { 3.9, 0.53, 4.2 },
				color = { 255, 128, 52 },
				emit = "blaze",
			},
			{
				name = "Fire3",
				size = { 1.9, 4.8, 1.9 },
				at = { -7.6, 0.58, 1.2 },
				color = { 255, 128, 52 },
				emit = "blaze",
			},
			{
				name = "Fire4",
				size = { 1.8, 4.6, 1.8 },
				at = { 7.9, 0.55, 0.6 },
				color = { 255, 128, 52 },
				emit = "blaze",
			},
			{
				name = "Fire5",
				size = { 3.0, 7.5, 3.0 },
				at = { 0.8, 0.9, 8.5 },
				color = { 255, 128, 52 },
				emit = "blaze",
			},
			{
				name = "Fire6",
				size = { 3.2, 8.0, 3.2 },
				at = { -5.6, 0.96, 9.5 },
				color = { 255, 128, 52 },
				emit = "blaze",
			},
			{
				name = "Fire7",
				size = { 3.4, 8.5, 3.4 },
				at = { 6.6, 1.02, 10.5 },
				color = { 255, 128, 52 },
				emit = "blaze",
			},
			{ name = "Fire8", size = { 2.8, 7, 2.8 }, at = { -11, 0.84, 6 }, color = { 255, 128, 52 }, emit = "blaze" },
			{
				name = "Fire9",
				size = { 2.8, 7, 2.8 },
				at = { 11.5, 0.84, 5.5 },
				color = { 255, 128, 52 },
				emit = "blaze",
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { -42, 16.6, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { -36, 14.7, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { -30, 14.0, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { -24, 14.7, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { -18, 16.6, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { -12, 16.6, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { -6, 14.7, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{ shape = "Ball", size = { 0.7, 0.7, 0.7 }, at = { 0, 14.0, -52 }, color = { 255, 206, 140 }, glow = true },
			{ shape = "Ball", size = { 0.7, 0.7, 0.7 }, at = { 6, 14.7, -52 }, color = { 255, 206, 140 }, glow = true },
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { 12, 16.6, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { 18, 16.6, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { 24, 14.7, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { 30, 14.0, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { 36, 14.7, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { 42, 16.6, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				name = "Garden",
				size = { 1, 1, 1 },
				at = { 0, 8.5, -5 },
				alpha = 1,
				light = { color = { 255, 74, 118 }, range = 24, brightness = 2 },
			},
			{
				name = "GardenFar",
				size = { 1, 1, 1 },
				at = { 0, 10, -13 },
				alpha = 1,
				light = { color = { 255, 88, 120 }, range = 36, brightness = 2.6 },
			},
			{
				name = "Face",
				size = { 1, 1, 1 },
				at = { 2.6, 5.6, -6.5 },
				alpha = 1,
				light = { color = { 255, 70, 66 }, range = 15, brightness = 2.4 },
			},
			{
				name = "Trees",
				size = { 1, 1, 1 },
				at = { 0, 8, 14 },
				alpha = 1,
				light = { color = { 224, 44, 40 }, range = 36, brightness = 3 },
			},
			{
				name = "BlazeBack",
				size = { 1, 1, 1 },
				at = { 0, 6, 6 },
				alpha = 1,
				light = { color = { 255, 96, 24 }, range = 34, brightness = 3.4 },
			},
			{
				name = "BlazeSide",
				size = { 1, 1, 1 },
				at = { -7, 3, -1.5 },
				alpha = 1,
				light = { color = { 255, 120, 40 }, range = 18, brightness = 2 },
			},
		},
		shots = {
			-- behind them, between the two banks of bushes: three torches come out of the trees
			{
				at = 0,
				eye = { 3.6, 4.5, 8.8 },
				look = { 0.9, 4.0, -8 },
				fov = 36,
				to = { eye = { 2.7, 4.6, 7.2 }, look = { 0.9, 4.2, -8 }, fov = 34 },
			},
			-- the throat: the fist comes in, hooks the ring
			{
				at = 2.4,
				eye = { -1.9, 4.4, -6.0 },
				look = { 0.42, 4.2, -0.5 },
				fov = 23,
				to = { eye = { -1.5, 4.3, -5.4 }, look = { 0.45, 4.2, -0.5 }, fov = 20 },
			},
			-- torn out wide and held; the dark; the spark
			{
				at = 4.42,
				eye = { 0.6, 4.4, -10.2 },
				look = { 1.0, 4.4, 0 },
				fov = 22,
				to = { eye = { 0.1, 4.2, -8.0 }, look = { 0.15, 4.25, 0 }, fov = 16 },
			},
			-- from behind the agents: a point of light, then all of it
			{
				at = 7.35,
				eye = { 2.4, 2.6, -29 },
				look = { 0, 6.2, 0 },
				fov = 46,
				to = { eye = { 2.8, 2.2, -31 }, look = { 0, 7.6, 0 }, fov = 50 },
			},
			-- low in front of the fire: they walk out of it
			{
				at = 9.7,
				eye = { -1.8, 1.7, -11.4 },
				look = { 0, 3.7, 0 },
				fov = 40,
				to = { eye = { -1.0, 2.6, -10.4 }, look = { 0, 3.9, -2.6 }, fov = 38 },
			},
			-- the pin beside the face; held
			{
				at = 11.5,
				eye = { 0.4, 4.2, -9.6 },
				look = { 0.4, 4.55, -2.6 },
				fov = 32,
				to = { eye = { 0.3, 4.3, -8.6 }, look = { 0.35, 4.6, -2.6 }, fov = 29 },
			},
		},
		beats = {
			{ at = 4.45, kind = "shake", strength = 0.08, seconds = 0.2 },
			{ at = 7.82, kind = "shake", strength = 0.7, seconds = 1.1 },
		},
		events = {
			{ at = 0, act = "dim", target = "BlazeBack", to = 0, seconds = 0.01 },
			{ at = 0, act = "dim", target = "BlazeSide", to = 0, seconds = 0.01 },
			{ at = 0, act = "collar", place = { 0.3, 0.97, -0.62 } },
			{
				at = 0,
				act = "fx",
				kind = "motes",
				place = { 0, 6, -2 },
				box = { 26, 9, 22 },
				seconds = 5.2,
				color = { 255, 150, 170 },
				rate = 10,
			},
			{ at = 3.3, act = "fx", kind = "glint", on = "PinRing", color = { 255, 232, 214 }, scale = 0.45 },
			{ at = 4.4, act = "pull", part = "Right Arm", grip = { 0, -1.28, 0 }, seconds = 0.12 },
			{
				at = 4.46,
				act = "fx",
				kind = "sparks",
				on = "Collar",
				offset = { 0.3, 0, -0.7 },
				color = { 255, 190, 110 },
				scale = 0.3,
				count = 10,
			},
			{ at = 4.9, act = "fx", kind = "glint", on = "PinRing", color = { 255, 232, 214 }, scale = 0.25 },
			-- the light goes
			{ at = 5.3, act = "dim", target = "Garden", to = 0.02, seconds = 0.8 },
			{ at = 5.3, act = "dim", target = "GardenFar", to = 0.25, seconds = 0.8 },
			{ at = 5.3, act = "dim", target = "Face", to = 0.0, seconds = 0.8 },
			{ at = 5.3, act = "dim", target = "Trees", to = 0.2, seconds = 0.8 },
			-- the spark, the blast
			{ at = 6.2, act = "spark", place = { 0.05, 1.0, -0.66 }, seconds = 1.62, size = 0.75 },
			{ at = 7.8, act = "blast", place = { 0, 2.5, 0 }, scale = 1.25, seconds = 1.8 },
			{ at = 7.95, act = "hide", targets = { "Bush1", "Bush2", "Back1", "Back2", "Back3", "Back4" } },
			{
				at = 8.2,
				act = "ignite",
				targets = { "Fire1", "Fire2", "Fire3", "Fire4", "Fire5", "Fire6", "Fire7", "Fire8", "Fire9" },
			},
			{
				at = 8.4,
				act = "fx",
				kind = "embers",
				place = { 0, 0.6, 3 },
				box = { 26, 0.6, 14 },
				seconds = 5.4,
				color = { 255, 140, 56 },
				rate = 46,
				scale = 1.3,
			},
			{ at = 8.8, act = "dim", target = "BlazeBack", to = 1, seconds = 1 },
			{ at = 8.8, act = "dim", target = "BlazeSide", to = 1, seconds = 1 },
			{ at = 9.6, act = "dim", target = "Face", to = 0.7, seconds = 0.6 },
			{ at = 12.25, act = "fx", kind = "glint", on = "PinRing", color = { 255, 226, 180 }, scale = 0.2 },
		},
		sounds = {
			{ at = 0, slot = "winWind" },
			{ at = 0, slot = "nightCrickets", volume = 0.6 },
			-- the agents' torches click on, one after another; they come closer
			{ at = 0.35, slot = "darkTorch", volume = 0.9 },
			{ at = 0.75, slot = "darkTorch", volume = 0.7, pitch = 1.08 },
			{ at = 1.05, slot = "darkTorch", volume = 0.6, pitch = 0.94 },
			{ at = 1.5, slot = "grassFall", volume = 0.3, pitch = 1.3 },
			{ at = 2.4, slot = "heartbeat", volume = 0.6 },
			{ at = 3.25, slot = "handcuffs" },
			{ at = 3.6, slot = "heartbeat", volume = 0.8 },
			{ at = 4.4, slot = "winStringSnap" },
			{ at = 4.45, slot = "caseCuff", volume = 0.5, pitch = 1.3 },
			-- the dark: a heart, a spark, a held breath
			{ at = 5.1, slot = "winCandleOut", volume = 0.7 },
			{ at = 5.6, slot = "heartbeat", volume = 1 },
			{ at = 6.2, slot = "winMatchStrike" },
			{ at = 6.9, slot = "sizzleOut", volume = 0.35 },
			{ at = 7.8, slot = "winThunder" },
			{ at = 7.8, slot = "winFireRoar" },
			{ at = 7.8, slot = "snapWave" },
			{ at = 8.1, slot = "boilerRoar", volume = 0.6 },
			{ at = 8.4, slot = "winFire" },
			-- they walk out of it
			{ at = 10.17, slot = "duelStep", volume = 0.5 },
			{ at = 10.48, slot = "duelStep", volume = 0.55, pitch = 0.94 },
			{ at = 10.83, slot = "duelStep", volume = 0.6, pitch = 1.03 },
			{ at = 11.17, slot = "duelStep", volume = 0.65, pitch = 0.97 },
			{ at = 12.2, slot = "winPieceFlick" },
		},
	},

	-- Case Closed (rebuilt 2026-12-23): one red string leaves the board, goes all the way round the office, and ends at the
	-- wrist of whoever has been holding the lamp for them.
	caseClosed = {
		side = "bureau",
		clip = "winCaseClosed",
		scene = "winCaseClosed",
		shot = "WinCaseClosed",
		length = 18.9,
		pair = true, -- (somebody else in it: the match's Diavolo)
	},

	-- Checkmate (rebuilt 2026-12-23 as a scene): every move on the little board moves a giant piece in the dark.
	checkmate = {
		side = "bureau",
		clip = "winCheckmate",
		scene = "winCheckmate",
		shot = "WinCheckmate",
		length = 18.4,
		pair = true, -- (the one opposite: the match's Diavolo)
	},

	-- Each paid one told for the other side (the user, 2026-10-27: every shop win cutscene for both Ace and the Coven;
	-- the item's `cross`, played when the other side wins and no paid one of its own is worn):

	-- The Final Page for the Bureau (rebuilt 2026-12-23): the book writes their name by itself, and goes into the furnace one
	-- letter short.
	finalPageBureau = {
		side = "bureau",
		clip = "winFinalPageBureau",
		scene = "winFinalBureau",
		shot = "WinFinalBureau",
		length = 17.9,
	},

	-- God of the New World for the Bureau: the whole city is dark, and somebody walks through it as if it were theirs; the
	-- breaker is thrown and the light comes back street by street, up to their feet (Presentation/SceneDeaths/WinNewWorldBureau).
	newWorldBureau = {
		side = "bureau",
		clip = "winNewWorldBureau",
		scene = "winNewWorldBureau",
		shot = "WinNewWorldBureau",
		length = 18.6,
		pair = true, -- (the one in the road: the match's Diavolo)
	},

	-- Case Closed for the Coven (rebuilt 2026-12-23 as a scene): the photo on the board is theirs, until they swap it.
	caseClosedCoven = {
		side = "coven",
		clip = "winCaseClosedCoven",
		scene = "winCaseClosedCoven",
		shot = "WinCaseClosedCoven",
		length = 18.4,
		pair = true,
	},

	-- Checkmate for the Coven: a hotel roof in the rain, a dozen rifles' red dots on their chest; they move one pawn, and the
	-- dots walk over to the one opposite (Presentation/SceneDeaths/WinCheckmateCoven).
	checkmateCoven = {
		side = "coven",
		clip = "winCheckmateCoven",
		scene = "winCheckmateCoven",
		shot = "WinCheckmateCoven",
		length = 18.9,
		pair = true, -- (the one opposite: the match's Ace)
	},

	-- The Pin told for the Bureau: a blue night with a moon behind it, and it is the Coven that has the agent cornered.
	-- The same act, shots and fire (keep the two in step); only the night's colours are its own.
	pinBureau = {
		side = "bureau",
		clip = "winPin",
		length = 14,
		grade = { saturation = 0.6, contrast = 0.1, brightness = 0.02, tint = { 214, 226, 255 } },
		vignette = { strength = 0.25, color = { 2, 6, 20 } },
		extras = {
			{ clip = "winHunter", at = { -0.4, 0, -14.5 }, turn = 178, torch = true },
			{ clip = "winHunterB", at = { 4.6, 0, -16.5 }, turn = 164, torch = true },
			{ clip = "winHunterB", at = { -5.4, 0, -17.0 }, turn = 197, torch = true },
		},
		props = {
			{ key = "TreeSakura", name = "Bush1", optional = true, at = { -4.6, 0, -3.6 }, turn = 318, size = 8.4 },
			{ key = "TreeSakura", name = "Bush2", optional = true, at = { 4.9, 0, -3.2 }, turn = 130, size = 8.8 },
			{ key = "TreeSakura", name = "Bush3", optional = true, at = { -8.6, 0, -6.0 }, turn = 183, size = 10 },
			{ key = "TreeSakura", name = "Bush4", optional = true, at = { 8.9, 0, -6.2 }, turn = 353, size = 10.4 },
			{ key = "LobbyRoseBush", name = "Bush5", optional = true, at = { -5.6, 0, -9.4 }, turn = 333, size = 6.0 },
			{ key = "LobbyRoseBush", name = "Bush6", optional = true, at = { 6.2, 0, -9.8 }, turn = 271, size = 6.2 },
			{ key = "LobbyRoseBush", name = "Bush7", optional = true, at = { -11.5, 0, -8 }, turn = 14, size = 7.5 },
			{ key = "LobbyRoseBush", name = "Bush8", optional = true, at = { 11.8, 0, -8.4 }, turn = 238, size = 7.5 },
			{ key = "TreeSakura", name = "Tree1", optional = true, at = { -10, 0, -17 }, turn = 127, size = 17 },
			{ key = "TreeSakura", name = "Tree2", optional = true, at = { 10.5, 0, -18 }, turn = 332, size = 18 },
			{ key = "TreeSakura", name = "Tree3", optional = true, at = { -20, 0, -13 }, turn = 26, size = 18 },
			{ key = "TreeSakura", name = "Tree4", optional = true, at = { 20, 0, -14 }, turn = 80, size = 19 },
			{ key = "TreeSakura", name = "Tree5", optional = true, at = { 0, 0, -30 }, turn = 57, size = 20 },
			{ key = "TreeSakura", name = "Tree6", optional = true, at = { -14, 0, -29 }, turn = 190, size = 19 },
			{ key = "TreeSakura", name = "Tree7", optional = true, at = { 15, 0, -30 }, turn = 240, size = 20 },
			{ key = "TreeSakura", name = "Tree8", optional = true, at = { -9, 0, 12 }, turn = 126, size = 16 },
			{ key = "TreeSakura", name = "Tree9", optional = true, at = { 9.5, 0, 14 }, turn = 194, size = 17 },
			{ key = "TreeSakura", name = "Tree10", optional = true, at = { -19, 0, 8 }, turn = 278, size = 18 },
			{ key = "TreeSakura", name = "Tree11", optional = true, at = { 19, 0, 9 }, turn = 52, size = 18 },
			{ key = "TreeSakura", name = "Tree12", optional = true, at = { 0, 0, 25 }, turn = 293, size = 20 },
			{ key = "TreeSakura", name = "Tree13", optional = true, at = { -13, 0, 24 }, turn = 127, size = 19 },
			{ key = "TreeSakura", name = "Tree14", optional = true, at = { 14, 0, 25 }, turn = 6, size = 19 },
			{ key = "LobbyRoseBush", name = "Back1", optional = true, at = { -4.6, 0, 6.6 }, turn = 110, size = 5 },
			{ key = "LobbyRoseBush", name = "Back2", optional = true, at = { 4.8, 0, 7.4 }, turn = 208, size = 5.4 },
			{ key = "LobbyRoseBush", name = "Back3", optional = true, at = { -8, 0, 4.4 }, turn = 143, size = 5.6 },
			{ key = "LobbyRoseBush", name = "Back4", optional = true, at = { 8.4, 0, 4.0 }, turn = 93, size = 5.6 },
		},
		parts = {
			{ size = { 150, 1, 150 }, at = { 0, -0.5, 0 }, color = { 30, 40, 26 }, material = "Grass" },
			{ size = { 3.4, 0.1, 60 }, at = { 0, 0.02, -14 }, color = { 74, 62, 54 }, material = "Ground" },
			{ size = { 700, 300, 2 }, at = { 0, 60, -74 }, color = { 12, 26, 58 }, glow = true },
			{ size = { 700, 300, 2 }, at = { 0, 60, 60 }, color = { 8, 18, 44 }, glow = true },
			{
				name = "Fire1",
				size = { 1.4, 3.6, 1.4 },
				at = { -4.2, 0.43, 3.4 },
				color = { 255, 128, 52 },
				emit = "blaze",
			},
			{
				name = "Fire2",
				size = { 1.8, 4.4, 1.8 },
				at = { 3.9, 0.53, 4.2 },
				color = { 255, 128, 52 },
				emit = "blaze",
			},
			{
				name = "Fire3",
				size = { 1.9, 4.8, 1.9 },
				at = { -7.6, 0.58, 1.2 },
				color = { 255, 128, 52 },
				emit = "blaze",
			},
			{
				name = "Fire4",
				size = { 1.8, 4.6, 1.8 },
				at = { 7.9, 0.55, 0.6 },
				color = { 255, 128, 52 },
				emit = "blaze",
			},
			{
				name = "Fire5",
				size = { 3.0, 7.5, 3.0 },
				at = { 0.8, 0.9, 8.5 },
				color = { 255, 128, 52 },
				emit = "blaze",
			},
			{
				name = "Fire6",
				size = { 3.2, 8.0, 3.2 },
				at = { -5.6, 0.96, 9.5 },
				color = { 255, 128, 52 },
				emit = "blaze",
			},
			{
				name = "Fire7",
				size = { 3.4, 8.5, 3.4 },
				at = { 6.6, 1.02, 10.5 },
				color = { 255, 128, 52 },
				emit = "blaze",
			},
			{ name = "Fire8", size = { 2.8, 7, 2.8 }, at = { -11, 0.84, 6 }, color = { 255, 128, 52 }, emit = "blaze" },
			{
				name = "Fire9",
				size = { 2.8, 7, 2.8 },
				at = { 11.5, 0.84, 5.5 },
				color = { 255, 128, 52 },
				emit = "blaze",
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { -42, 16.6, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { -36, 14.7, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { -30, 14.0, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { -24, 14.7, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { -18, 16.6, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { -12, 16.6, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { -6, 14.7, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{ shape = "Ball", size = { 0.7, 0.7, 0.7 }, at = { 0, 14.0, -52 }, color = { 255, 206, 140 }, glow = true },
			{ shape = "Ball", size = { 0.7, 0.7, 0.7 }, at = { 6, 14.7, -52 }, color = { 255, 206, 140 }, glow = true },
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { 12, 16.6, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { 18, 16.6, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { 24, 14.7, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { 30, 14.0, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { 36, 14.7, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				shape = "Ball",
				size = { 0.7, 0.7, 0.7 },
				at = { 42, 16.6, -52 },
				color = { 255, 206, 140 },
				glow = true,
			},
			{
				name = "Garden",
				size = { 1, 1, 1 },
				at = { 0, 8.5, -5 },
				alpha = 1,
				light = { color = { 84, 128, 255 }, range = 24, brightness = 1.2 },
			},
			{
				name = "GardenFar",
				size = { 1, 1, 1 },
				at = { 0, 10, -13 },
				alpha = 1,
				light = { color = { 96, 146, 255 }, range = 36, brightness = 1.5 },
			},
			{
				name = "Face",
				size = { 1, 1, 1 },
				at = { 2.6, 5.6, -6.5 },
				alpha = 1,
				light = { color = { 176, 200, 255 }, range = 15, brightness = 1.1 },
			},
			{
				name = "Trees",
				size = { 1, 1, 1 },
				at = { 0, 8, 14 },
				alpha = 1,
				light = { color = { 60, 96, 214 }, range = 36, brightness = 2 },
			},
			{
				name = "BlazeBack",
				size = { 1, 1, 1 },
				at = { 0, 6, 6 },
				alpha = 1,
				light = { color = { 255, 96, 24 }, range = 34, brightness = 3.4 },
			},
			{
				name = "BlazeSide",
				size = { 1, 1, 1 },
				at = { -7, 3, -1.5 },
				alpha = 1,
				light = { color = { 255, 120, 40 }, range = 18, brightness = 2 },
			},
		},
		shots = {
			-- behind them, between the two banks of bushes: the Coven's three torches come out of the trees
			{
				at = 0,
				eye = { 3.6, 4.5, 8.8 },
				look = { 0.9, 4.0, -8 },
				fov = 36,
				to = { eye = { 2.7, 4.6, 7.2 }, look = { 0.9, 4.2, -8 }, fov = 34 },
			},
			-- the throat: the fist comes in, hooks the ring
			{
				at = 2.4,
				eye = { -1.9, 4.4, -6.0 },
				look = { 0.42, 4.2, -0.5 },
				fov = 23,
				to = { eye = { -1.5, 4.3, -5.4 }, look = { 0.45, 4.2, -0.5 }, fov = 20 },
			},
			-- torn out wide and held; the dark; the spark
			{
				at = 4.42,
				eye = { 0.6, 4.4, -10.2 },
				look = { 1.0, 4.4, 0 },
				fov = 22,
				to = { eye = { 0.1, 4.2, -8.0 }, look = { 0.15, 4.25, 0 }, fov = 16 },
			},
			-- from behind the Coven: a point of light, then all of it
			{
				at = 7.35,
				eye = { 2.4, 2.6, -29 },
				look = { 0, 6.2, 0 },
				fov = 46,
				to = { eye = { 2.8, 2.2, -31 }, look = { 0, 7.6, 0 }, fov = 50 },
			},
			-- low in front of the fire: they walk out of it
			{
				at = 9.7,
				eye = { -1.8, 1.7, -11.4 },
				look = { 0, 3.7, 0 },
				fov = 40,
				to = { eye = { -1.0, 2.6, -10.4 }, look = { 0, 3.9, -2.6 }, fov = 38 },
			},
			-- the pin beside the face; held
			{
				at = 11.5,
				eye = { 0.4, 4.2, -9.6 },
				look = { 0.4, 4.55, -2.6 },
				fov = 32,
				to = { eye = { 0.3, 4.3, -8.6 }, look = { 0.35, 4.6, -2.6 }, fov = 29 },
			},
		},
		beats = {
			{ at = 4.45, kind = "shake", strength = 0.08, seconds = 0.2 },
			{ at = 7.82, kind = "shake", strength = 0.7, seconds = 1.1 },
		},
		events = {
			{ at = 0, act = "dim", target = "BlazeBack", to = 0, seconds = 0.01 },
			{ at = 0, act = "dim", target = "BlazeSide", to = 0, seconds = 0.01 },
			{ at = 0, act = "collar", place = { 0.3, 0.97, -0.62 } },
			{
				at = 0,
				act = "fx",
				kind = "motes",
				place = { 0, 6, -2 },
				box = { 26, 9, 22 },
				seconds = 5.2,
				color = { 190, 210, 255 },
				rate = 10,
			},
			{ at = 3.3, act = "fx", kind = "glint", on = "PinRing", color = { 255, 232, 214 }, scale = 0.45 },
			{ at = 4.4, act = "pull", part = "Right Arm", grip = { 0, -1.28, 0 }, seconds = 0.12 },
			{
				at = 4.46,
				act = "fx",
				kind = "sparks",
				on = "Collar",
				offset = { 0.3, 0, -0.7 },
				color = { 255, 190, 110 },
				scale = 0.3,
				count = 10,
			},
			{ at = 4.9, act = "fx", kind = "glint", on = "PinRing", color = { 255, 232, 214 }, scale = 0.25 },
			-- the light goes
			{ at = 5.3, act = "dim", target = "Garden", to = 0.02, seconds = 0.8 },
			{ at = 5.3, act = "dim", target = "GardenFar", to = 0.25, seconds = 0.8 },
			{ at = 5.3, act = "dim", target = "Face", to = 0.0, seconds = 0.8 },
			{ at = 5.3, act = "dim", target = "Trees", to = 0.2, seconds = 0.8 },
			-- the spark, the blast
			{ at = 6.2, act = "spark", place = { 0.05, 1.0, -0.66 }, seconds = 1.62, size = 0.75 },
			{ at = 7.8, act = "blast", place = { 0, 2.5, 0 }, scale = 1.25, seconds = 1.8 },
			{ at = 7.95, act = "hide", targets = { "Bush1", "Bush2", "Back1", "Back2", "Back3", "Back4" } },
			{
				at = 8.2,
				act = "ignite",
				targets = { "Fire1", "Fire2", "Fire3", "Fire4", "Fire5", "Fire6", "Fire7", "Fire8", "Fire9" },
			},
			{
				at = 8.4,
				act = "fx",
				kind = "embers",
				place = { 0, 0.6, 3 },
				box = { 26, 0.6, 14 },
				seconds = 5.4,
				color = { 255, 140, 56 },
				rate = 46,
				scale = 1.3,
			},
			{ at = 8.8, act = "dim", target = "BlazeBack", to = 1, seconds = 1 },
			{ at = 8.8, act = "dim", target = "BlazeSide", to = 1, seconds = 1 },
			{ at = 9.6, act = "dim", target = "Face", to = 0.7, seconds = 0.6 },
			{ at = 12.25, act = "fx", kind = "glint", on = "PinRing", color = { 255, 226, 180 }, scale = 0.2 },
		},
		sounds = {
			{ at = 0, slot = "winWind" },
			{ at = 0, slot = "nightCrickets", volume = 0.6 },
			-- the agents' torches click on, one after another; they come closer
			{ at = 0.35, slot = "darkTorch", volume = 0.9 },
			{ at = 0.75, slot = "darkTorch", volume = 0.7, pitch = 1.08 },
			{ at = 1.05, slot = "darkTorch", volume = 0.6, pitch = 0.94 },
			{ at = 1.5, slot = "grassFall", volume = 0.3, pitch = 1.3 },
			{ at = 2.4, slot = "heartbeat", volume = 0.6 },
			{ at = 3.25, slot = "handcuffs" },
			{ at = 3.6, slot = "heartbeat", volume = 0.8 },
			{ at = 4.4, slot = "winStringSnap" },
			{ at = 4.45, slot = "caseCuff", volume = 0.5, pitch = 1.3 },
			-- the dark: a heart, a spark, a held breath
			{ at = 5.1, slot = "winCandleOut", volume = 0.7 },
			{ at = 5.6, slot = "heartbeat", volume = 1 },
			{ at = 6.2, slot = "winMatchStrike" },
			{ at = 6.9, slot = "sizzleOut", volume = 0.35 },
			{ at = 7.8, slot = "winThunder" },
			{ at = 7.8, slot = "winFireRoar" },
			{ at = 7.8, slot = "snapWave" },
			{ at = 8.1, slot = "boilerRoar", volume = 0.6 },
			{ at = 8.4, slot = "winFire" },
			-- they walk out of it
			{ at = 10.17, slot = "duelStep", volume = 0.5 },
			{ at = 10.48, slot = "duelStep", volume = 0.55, pitch = 0.94 },
			{ at = 10.83, slot = "duelStep", volume = 0.6, pitch = 1.03 },
			{ at = 11.17, slot = "duelStep", volume = 0.65, pitch = 0.97 },
			{ at = 12.2, slot = "winPieceFlick" },
		},
	},
}
