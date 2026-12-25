--!strict
-- The look of the game: "noir night". Cold moonlight, warm lamps that cast hard shadows, deep
-- blacks, a slightly washed-out grade and a little haze; bloom only on real light sources
-- (its threshold sits above lit skin, so avatars never glow), red kept for what matters.
--
-- Two layers make the final look, blended by the client (World/LightingController):
--   * a venue preset: the lobby, the meeting room and each map;
--   * a phase mood on top: strong, but always blended slowly. A blackout falls near-black
--     and red, the meeting gets a harsh cold light over the table, the vote
--     darkens while red creeps in, the verdict and the ending black out around the
--     cutscene's spotlight.
-- resolve() combines them (and the Low graphics setting) into the values to apply.

local LightingPresets = {}

export type Preset = {
	clockTime: number,
	brightness: number,
	exposure: number,
	ambient: Color3,
	outdoorAmbient: Color3,
	envDiffuse: number,
	envSpecular: number,
	-- Atmosphere
	density: number,
	haze: number,
	glare: number,
	atmosphereColor: Color3,
	decay: Color3,
	-- colour grade
	saturation: number,
	contrast: number,
	tint: Color3,
	-- bloom
	bloom: number,
	bloomSize: number,
	bloomThreshold: number,
	-- the venue's own lamps: brightness and reach, and how many of the strongest cast shadows
	lamps: number,
	lampRange: number,
	keyLights: number,
	-- weather: 0 = none, 1 = downpour; snow likewise (0 = none, 1 = a blizzard)
	rain: number,
	lightning: boolean,
	snow: number,
	-- The Grey Realm's sky: no moon or stars, and the layered moving clouds (World/RealmSky).
	realmSky: boolean?,
	-- Where the sun should stand (a direction from the world's middle): the clock and latitude that put it nearest are
	-- searched for (World/LightingController), and it shows as a great soft glow. Nil: the clock alone places it, and a
	-- realm sky shows none.
	sunAim: Vector3?,
	-- A map's own overcast sky: the six faces Sky<name>Ft..Dn (art/scripts/skies.py, carried in its FBX).
	-- Under it there are no stars and no moon's disc; the moon is only a dim cold light through the cloud.
	sky: string?,
	-- What changes under Roblox's realistic lighting (realReady below); a place without one of its own takes REAL.
	real: Real?,
}

-- Every number above was judged under the "Soft" lighting style, a flat look with no gloss and no shape, which the place
-- was set to until 2026-12-25. Under "Realistic" the same lamps read about half as bright, so a client that draws it gets
-- these on top. Roblox only draws it from graphics level REAL_FROM up and falls back to the flat one below, where these
-- would blow every wall out: that is why both sets of numbers stay.
export type Real = {
	exposure: number, -- added
	ambient: number, -- times the fill (ambient and outdoorAmbient)
	envDiffuse: number, -- times
	envSpecular: number, -- times
	bloom: number, -- times
	bloomThreshold: number, -- added
	-- times the lamps' brightness, by what they are
	spot: number,
	bounce: number, -- the round light low under a ceiling pool (SceneBuilder's SOFT)
	reach: number, -- times that light's range: at the flat style's, a room's walls and floor went black between its lamps
	point: number,
	surface: number,
	shadow: number, -- of the gain a lamp built for shadows carries, how much is kept while it casts them
	widen: number, -- times a spot's angle (up to WIDEST): its edge is sharp here and was a blur there
}

export type Mood = {
	exposure: number, -- added
	brightness: number, -- times the preset's
	ambient: number, -- times the preset's ambient colours
	saturation: number, -- added
	contrast: number, -- added
	tint: Color3, -- the grade leans towards this colour...
	tintAmount: number, -- ...by this much (0 to 1)
	density: number, -- added to the haze
	bloom: number, -- times the bloom
	key: number, -- times the key lamps (the ones casting shadows)
	fill: number, -- times every other lamp
	vignette: number, -- darkened screen edges, 0 to 1
	-- The vote only: over the phase, the grade leans further towards this colour and darkens.
	creep: { tint: Color3, amount: number, exposure: number }?,
}

export type Look = {
	clockTime: number,
	brightness: number,
	exposure: number,
	ambient: Color3,
	outdoorAmbient: Color3,
	envDiffuse: number,
	envSpecular: number,
	density: number,
	haze: number,
	glare: number,
	atmosphereColor: Color3,
	decay: Color3,
	saturation: number,
	contrast: number,
	tint: Color3,
	bloom: number,
	bloomSize: number,
	bloomThreshold: number,
	keyScale: number,
	fillScale: number,
	rangeScale: number,
	keyLights: number,
	vignette: number,
	sky: string?,
	realmSky: boolean,
	sunAim: Vector3?,
	-- the lamps by kind, the shadow lamps' gain and the spots' angle (Real; all 1 under the flat style)
	kinds: { spot: number, bounce: number, point: number, surface: number },
	shadowGain: number,
	widen: number,
	bounceReach: number, -- times the bounce lights' range (Real.reach)
}

local rgb = Color3.fromRGB

local function preset(p: Preset): Preset
	return p
end

-- Realistic lighting ---------------------------------------------------------------------------

-- Tuned in a play test at full quality through the player's own camera (2026-12-25, HQ's rooms).
LightingPresets.REAL = {
	exposure = 0.65,
	ambient = 1.75,
	envDiffuse = 1.9,
	envSpecular = 1.75,
	bloom = 0.85,
	bloomThreshold = 0.4,
	spot = 1.8,
	bounce = 2.2,
	reach = 1,
	point = 0.9,
	surface = 0.6,
	shadow = 0.42,
	widen = 1.45,
} :: Real

-- REAL with some of it changed.
local function real(overrides: { [string]: number }): Real
	local r: { [string]: any } = table.clone(LightingPresets.REAL :: any)
	for key, value in pairs(overrides) do
		r[key] = value
	end
	return r :: any
end

-- The Grey Realm's: its light is the sky's glow and its fill, hardly any of it lamps.
local function realm(exposure: number?): Real
	return real({
		exposure = exposure or 0.85,
		ambient = 1.5,
		envDiffuse = 1.5,
		bloom = 1,
		bloomThreshold = 0.2,
		point = 0.5,
	})
end

-- A scene death's: each was lit by hand with its own few lamps close to the actors, so it needs far less than a map
-- (at a map's gains the candle scene burnt out and the snow scene lost its night sky).
local function staged(overrides: { [string]: number }?): Real
	local r: { [string]: any } = table.clone(real({
		exposure = 0.12,
		ambient = 1.2,
		envDiffuse = 1.1,
		envSpecular = 1.4,
		bloomThreshold = 0.3,
		spot = 1.15,
		bounce = 1.4,
		point = 0.7,
		shadow = 0.6,
	}) :: any)
	for key, value in pairs(overrides or {}) do
		r[key] = value
	end
	return r :: any
end

LightingPresets.WIDEST = 150 -- degrees: the widest a spot is opened to
-- Enum.QualityLevel's value from which Roblox draws the realistic style (seen 2026-12-25: 15 does, 14 does not).
LightingPresets.REAL_FROM = 15
-- On Automatic no script can tell which one is drawn. A computer usually sits high and a phone in between, so each gets a
-- mix that reads under either: a little moody under the realistic style, a little bright under the flat one.
local AUTO_COMPUTER = 0.85
local AUTO_TOUCH = 0.35

-- How much of a place's Real numbers a client gets, 0 to 1 (`level` as for lowness).
function LightingPresets.realness(level: number?, touch: boolean?): number
	if level == nil or level <= 0 then
		return if touch then AUTO_TOUCH else AUTO_COMPUTER
	end
	return if level >= LightingPresets.REAL_FROM then 1 else 0
end

-- Venues -------------------------------------------------------------------------------------

-- The lobby: the Grey Realm (remade 2026-11-04 to the user's reference videos), a flat grey wasteland under one
-- blinding glow low in the north: the sun stands there as a great soft disc, the haze brightening to white round it
-- and falling to near-black away from it, so whatever stands between you and it is a dark silhouette against the light
-- (from the spawn, the throne on its rock). The ground stays a deep dusk (the calls of 2026-10-06 and 2026-10-10: dark,
-- with the ground ahead still easy to see and pools of pale light where people gather); almost no colour left. The
-- clouds and their slow breathing are World/RealmSky's; these are the values it breathes around.
LightingPresets.lobby = preset({
	clockTime = 14.5,
	brightness = 1.3,
	exposure = -0.3,
	ambient = rgb(56, 60, 67),
	outdoorAmbient = rgb(70, 74, 82),
	envDiffuse = 0.5,
	envSpecular = 0.3,
	density = 0.36,
	haze = 2.1,
	glare = 1.5,
	atmosphereColor = rgb(176, 178, 184),
	decay = rgb(30, 32, 38),
	saturation = -0.68,
	contrast = 0.21,
	tint = rgb(212, 218, 230),
	bloom = 0.25,
	bloomSize = 18,
	bloomThreshold = 2.2,
	lamps = 1,
	lampRange = 1,
	keyLights = 3,
	rain = 0,
	lightning = false,
	snow = 0,
	realmSky = true,
	sunAim = Vector3.new(0, math.sin(math.rad(8)), -math.cos(math.rad(8))),
	-- (still a dusk against the glow in the north, but a face and the rock behind it can be made out; a stop up again the
	-- same day: the statues, the stones and the ground's own detail were lost in one dark grey, 2026-12-25)
	real = realm(1.65),
})

-- A dive into the rift, under the cloud the realm floats on: the night over Kagegaoka. Still no sun (the cloud
-- is overhead) and the hour is the realm's (it never changes mid-fall); the light is the city's, from far
-- below, cool and dim. A dark haze closes the far horizons, so neither the cloud deck's edge nor the
-- city's is seen; the cloud's lobes overhead stand out a little paler than the deck. A touch of colour
-- comes back (the warm windows far down). Set by World/LightingController from the camera's depth.
-- (2026-11-05, "a black screen after you jump in": the haze was 0.4 thick and near black while the city lies 620 studs
-- under the cloud, so for most of the fall the city could drown in it and leave the screen black until the last
-- stretch. Thinner and a shade lighter, so the streets' lamps and the lit windows show from the cloud down.)
LightingPresets.lobbyBelow = preset({
	clockTime = 14.5,
	brightness = 0.35,
	exposure = -0.15,
	ambient = rgb(46, 48, 60),
	outdoorAmbient = rgb(58, 56, 70),
	envDiffuse = 0.4,
	envSpecular = 0.3,
	density = 0.26,
	haze = 1.3,
	glare = 0,
	atmosphereColor = rgb(40, 40, 56),
	decay = rgb(52, 40, 40),
	saturation = -0.5,
	contrast = 0.18,
	tint = rgb(214, 218, 232),
	bloom = 0.35,
	bloomSize = 20,
	bloomThreshold = 2.0,
	lamps = 1,
	lampRange = 1,
	keyLights = 3,
	rain = 0,
	lightning = false,
	snow = 0,
	realmSky = true,
	real = realm(),
})

-- The last stretch of a dive, nearing the city: the haze thins, so the roof coming up is sharp.
LightingPresets.lobbyCity = preset({
	clockTime = 14.5,
	brightness = 0.35,
	exposure = -0.1,
	ambient = rgb(52, 50, 60),
	outdoorAmbient = rgb(64, 60, 70),
	envDiffuse = 0.4,
	envSpecular = 0.3,
	density = 0.18,
	haze = 0.9,
	glare = 0,
	atmosphereColor = rgb(40, 38, 52),
	decay = rgb(56, 42, 40),
	saturation = -0.42,
	contrast = 0.18,
	tint = rgb(218, 220, 232),
	bloom = 0.4,
	bloomSize = 20,
	bloomThreshold = 2.0,
	lamps = 1,
	lampRange = 1,
	keyLights = 3,
	rain = 0,
	lightning = false,
	snow = 0,
	realmSky = true,
	real = realm(),
})

-- The meeting room: one hard key light over the table, the rest of the room dim but readable. 2026-11-24 (the owner:
-- "way too dark"): measured in a play test, the Meeting phase resolved to ambient 10 of 255, brightness 0.24 and grade
-- contrast 0.46 (preset times the Meeting mood), and faces, seats and walls were black. Raised so the table, the
-- seats, faces and the walls read as shapes; the Meeting mood no longer scales the fill down (see moods.Meeting).
LightingPresets.meeting = preset({
	clockTime = 0,
	brightness = 1.0,
	exposure = 0.2,
	ambient = rgb(73, 71, 84),
	outdoorAmbient = rgb(69, 67, 80),
	envDiffuse = 0.7,
	envSpecular = 0.3,
	density = 0.18,
	haze = 0.4,
	glare = 0,
	atmosphereColor = rgb(40, 34, 42),
	decay = rgb(40, 22, 26),
	saturation = -0.2,
	contrast = 0.2,
	tint = rgb(240, 238, 244),
	bloom = 0.3,
	bloomSize = 16,
	bloomThreshold = 2.4,
	lamps = 1,
	lampRange = 1,
	keyLights = 3,
	rain = 0,
	lightning = false,
	snow = 0,
	-- (its own lamps light it, 2026-12-25: on fill alone the wood and leather were grey and the lampshades looked switched off)
	real = real({ exposure = 0.75, ambient = 1.2, envDiffuse = 1.4, spot = 1.45, point = 6, surface = 1 }),
})

LightingPresets.maps = {
	-- Agency HQ: the Agency's floors high in a tower, after hours, lit as noir (the owner, 2026-11-01): warm amber
	-- pools under the fittings over the desks and stations, the walkways between them a cold blue-grey that still
	-- shows a body and, up close, a face. Desk lamps, monitors and the city's glow through the glass do the rest. The
	-- haze is thin, so Kagegaoka's lights 440 studs down still show, fading into a violet night towards the horizon;
	-- rain streams down the glass, and lightning comes in through it (World/Lightning).
	TaskForceHQ = preset({
		-- (balanced, 2026-11-12, the owner: "blindingly strong in most places, completely unlit in others": more fill,
		-- a gentler grade, the pools softened in SceneBuilder; each map keeps a grade of its own. Tuned live at full
		-- quality through the player's camera)
		clockTime = 0,
		brightness = 1.2,
		exposure = 0.15,
		-- (the fill turned right down, seen in a play test at full quality, 2026-11-02: at 44, 49, 66 it lit every
		-- surface evenly and the rooms read flat; this low, the lamps' pools are the light and a corner still reads)
		-- (greyer and a little up, 2026-12-25: a wall no lamp reached was plain navy)
		ambient = rgb(38, 39, 51),
		outdoorAmbient = rgb(41, 43, 59),
		envDiffuse = 0.28,
		envSpecular = 0.4,
		-- (thinner, 2026-11-16, the user of the view from the windows: "make it look like its not baseplate": at 0.22
		-- and 1.7 the city 440 studs down was one even violet plane under its scattered window lights)
		density = 0.16,
		haze = 1.2,
		glare = 0.05,
		atmosphereColor = rgb(84, 74, 118),
		decay = rgb(52, 40, 76),
		saturation = -0.1,
		contrast = 0.1,
		tint = rgb(236, 241, 255),
		bloom = 0.7,
		bloomSize = 26,
		-- (2.2, seen in a play test at full quality, 2026-11-06: pale skin under the brightest pool glowed at 1.5
		-- and still at 1.8 and was clean at 2.2; the fittings keep their glow, lit white surfaces lose their halo)
		bloomThreshold = 2.2,
		lamps = 1,
		lampRange = 1,
		keyLights = 6,
		rain = 0.7,
		lightning = true,
		snow = 0,
		sky = "Agency",
		-- (bounce and reach, 2026-12-25: the two office floors were black between the lamps)
		real = real({ exposure = 0.5, ambient = 1.9, envDiffuse = 2.3, spot = 0.95, bounce = 1.8, reach = 1.55 }),
	}),
	-- University Campus: the eve of the entrance exam, a winter night in light snow. Low snow
	-- clouds glow a faint orange with the city's light and the snow on the ground throws the warm
	-- lamps, heaters and windows back up, while the shadows stay a cold blue. The ambient keeps an
	-- unlit corner legible, and the haze is thin enough to see from the gate to the clock tower.
	UniversityCampus = preset({
		-- (noir, tuned in a Studio play test at full quality through the player's own camera, 2026-11-02: the fill and
		-- the moon lit every surface evenly; turned down, the lamps, windows and neon carve the night)
		-- (balanced, 2026-11-12, the owner: "blindingly strong in most places, completely unlit in others": more fill,
		-- a gentler grade, the pools softened in SceneBuilder; each map keeps a grade of its own. Tuned live at full
		-- quality through the player's camera)
		clockTime = 0,
		brightness = 0.6,
		exposure = 0.1,
		ambient = rgb(36, 40, 56),
		outdoorAmbient = rgb(52, 58, 84),
		envDiffuse = 0.35,
		envSpecular = 0.4,
		density = 0.4,
		haze = 2.2,
		glare = 0,
		atmosphereColor = rgb(116, 106, 116),
		decay = rgb(92, 70, 64),
		saturation = 0,
		contrast = 0.08,
		tint = rgb(255, 244, 230),
		bloom = 0.45,
		bloomSize = 22,
		bloomThreshold = 1.9,
		lamps = 1,
		lampRange = 1,
		keyLights = 6,
		rain = 0,
		lightning = false,
		snow = 0.85,
		sky = "Campus",
		-- (the snow throws every lamp back: at a room's gain the paths under the posts were white. Its glow on the walls is the
		-- fill, 2026-12-25: the brick was black away from a lamp)
		real = real({ exposure = 0.28, ambient = 3, envDiffuse = 2.8, spot = 0.55, bounce = 1.4, point = 0.6 }),
	}),
	-- Inside the campus buildings: a plainer look a step darker than the snow outside, so lit
	-- plaster and tiles never blow out. The snow stays at the outdoor amount: the flakes stop
	-- under the roof on their own, the wind is heard muffled, and footprints keep appearing on
	-- the lawns seen through the windows. Picked by the interiors' look zones.
	UniversityCampus_Inside = preset({
		-- (noir, tuned in a Studio play test at full quality through the player's own camera, 2026-11-02: the fill and
		-- the moon lit every surface evenly; turned down, the lamps, windows and neon carve the night)
		-- (balanced, 2026-11-12, the owner: "blindingly strong in most places, completely unlit in others": more fill,
		-- a gentler grade, the pools softened in SceneBuilder; each map keeps a grade of its own. Tuned live at full
		-- quality through the player's camera)
		clockTime = 0,
		brightness = 0.5,
		exposure = 0,
		ambient = rgb(39, 39, 48),
		outdoorAmbient = rgb(41, 41, 52),
		envDiffuse = 0.25,
		envSpecular = 0.3,
		density = 0,
		haze = 0,
		glare = 0,
		atmosphereColor = rgb(124, 104, 100),
		decay = rgb(92, 70, 64),
		saturation = -0.08,
		contrast = 0.08,
		tint = rgb(248, 242, 238),
		bloom = 0.2,
		bloomSize = 14,
		bloomThreshold = 2.6,
		lamps = 1,
		lampRange = 1,
		keyLights = 4,
		rain = 0,
		lightning = false,
		snow = 0.85,
		sky = "Campus",
		real = real({ exposure = 0.38, spot = 1.05, bounce = 1.7, reach = 1.5 }),
	}),
	-- Tokyo District: neon night in the rain, but readable. A violet night glow fills the
	-- streets so nothing is pitch black, lamps and shop windows make the pools of light, and the
	-- haze is thin enough to see down the long avenues of a big map.
	-- A readable night: the ambient alone keeps an unlit alley legible; the light comes from real
	-- fixtures (street lights, shopfronts, signs, lanterns). The city runs on past the map to the
	-- haze (the night sky's own violet), which swallows its far skyline, so there is no edge to
	-- see; low down the haze takes the warm glow of a city's lights.
	TokyoDistrict = preset({
		-- (noir, tuned in a Studio play test at full quality through the player's own camera, 2026-11-02: the fill and
		-- the moon lit every surface evenly; turned down, the lamps, windows and neon carve the night)
		-- (balanced, 2026-11-12, the owner: "blindingly strong in most places, completely unlit in others": more fill,
		-- a gentler grade, the pools softened in SceneBuilder; each map keeps a grade of its own. Tuned live at full
		-- quality through the player's camera)
		clockTime = 0,
		brightness = 0.7,
		exposure = 0.1,
		ambient = rgb(38, 34, 56),
		outdoorAmbient = rgb(58, 52, 88),
		envDiffuse = 0.4,
		envSpecular = 0.6,
		density = 0.4,
		haze = 3.3,
		glare = 0.1,
		atmosphereColor = rgb(98, 88, 140),
		decay = rgb(132, 66, 74),
		saturation = 0.12,
		contrast = 0.1,
		tint = rgb(244, 236, 255),
		bloom = 0.9,
		bloomSize = 24,
		bloomThreshold = 1.8,
		lamps = 1,
		lampRange = 1,
		keyLights = 6,
		rain = 1,
		lightning = true,
		snow = 0,
		sky = "Tokyo",
	}),
	-- Under Tokyo: the station hall and the metro. Cool and dim like a real platform at night,
	-- lit by its fluorescent fittings alone; the street's glow and rain stay up top. Picked by
	-- the camera being inside the map's "look zone" boxes (SceneBuilder), not by map id.
	TokyoDistrict_Under = preset({
		-- (noir, tuned in a Studio play test at full quality through the player's own camera, 2026-11-02: the fill and
		-- the moon lit every surface evenly; turned down, the lamps, windows and neon carve the night)
		-- (balanced, 2026-11-12, the owner: "blindingly strong in most places, completely unlit in others": more fill,
		-- a gentler grade, the pools softened in SceneBuilder; each map keeps a grade of its own. Tuned live at full
		-- quality through the player's camera)
		clockTime = 0,
		brightness = 0.4,
		exposure = 0,
		ambient = rgb(28, 31, 38),
		outdoorAmbient = rgb(28, 31, 38),
		envDiffuse = 0.2,
		envSpecular = 0.3,
		density = 0,
		haze = 0,
		glare = 0,
		atmosphereColor = rgb(60, 64, 76),
		decay = rgb(40, 42, 50),
		saturation = -0.1,
		contrast = 0.1,
		tint = rgb(236, 242, 255),
		bloom = 0.2,
		bloomSize = 12,
		bloomThreshold = 2.6,
		lamps = 1,
		lampRange = 1,
		keyLights = 4,
		rain = 1,
		lightning = false,
		snow = 0,
		sky = "Tokyo",
		real = real({ exposure = 0.55 }),
	}),
	-- Inside Tokyo's shops and rooms: the street's exposure and bloom would blow their lit walls
	-- out to white, so indoors the camera takes a plainer look, a step darker than the street.
	-- Picked by the interiors' look zones, like the metro's.
	TokyoDistrict_Inside = preset({
		-- (noir, tuned in a Studio play test at full quality through the player's own camera, 2026-11-02: the fill and
		-- the moon lit every surface evenly; turned down, the lamps, windows and neon carve the night)
		-- (balanced, 2026-11-12, the owner: "blindingly strong in most places, completely unlit in others": more fill,
		-- a gentler grade, the pools softened in SceneBuilder; each map keeps a grade of its own. Tuned live at full
		-- quality through the player's camera)
		clockTime = 0,
		brightness = 0.5,
		exposure = 0,
		ambient = rgb(32, 30, 44),
		outdoorAmbient = rgb(36, 34, 50),
		envDiffuse = 0.25,
		envSpecular = 0.3,
		density = 0,
		haze = 0,
		glare = 0,
		atmosphereColor = rgb(110, 86, 140),
		decay = rgb(70, 40, 80),
		saturation = -0.05,
		contrast = 0.08,
		tint = rgb(246, 240, 250),
		bloom = 0.2,
		bloomSize = 14,
		bloomThreshold = 2.6,
		lamps = 1,
		lampRange = 1,
		keyLights = 4,
		rain = 1,
		lightning = false,
		snow = 0,
		sky = "Tokyo",
		real = real({ exposure = 0.5, spot = 1.5 }),
	}),
} :: { [string]: Preset }

-- The preset for a venue ("lobby", "map", "meeting"); map presets need the map id.
-- The cutscene sets: night interiors lit only by what is in them (a desk lamp, candles, monitors, the
-- moon through a skylight). Very little ambient so the dark stays dark, no fog to speak of (the rooms are
-- small), a touch more bloom for the flames and screens.
LightingPresets.sets = preset({
	clockTime = 0,
	brightness = 0.2,
	exposure = 0,
	ambient = rgb(14, 14, 18),
	outdoorAmbient = rgb(16, 18, 26),
	envDiffuse = 0.25,
	envSpecular = 0.35,
	fogStart = 200,
	fogEnd = 1200,
	fogColor = rgb(8, 8, 12),
	density = 0.05,
	haze = 0,
	glare = 0,
	atmosphereColor = rgb(30, 30, 40),
	decay = rgb(20, 18, 24),
	saturation = -0.2,
	contrast = 0.3,
	tint = rgb(244, 240, 236),
	bloom = 0.45,
	bloomSize = 20,
	bloomThreshold = 1.8,
	lamps = 1,
	lampRange = 1,
	keyLights = 3,
	rain = 0,
	lightning = false,
	snow = 0,
})

-- The scene deaths' own looks (Presentation/SceneDeaths, set while one plays: World/LightingController.scene), each lit
-- like a map of its own: its sky (art/scripts/scene_skies.py), its sun aimed where the sky's glow is, its mist and its
-- grade. Asked 2026-11-08 after the first sets: "why are the scenarios so low quality?" (they had been lit by whatever
-- map look the far-off camera fell in, then pushed brighter in the grade until faces blew out).
local function scene(overrides: { [string]: any }): Preset
	local p: { [string]: any } = {
		clockTime = 0,
		brightness = 0,
		exposure = 0,
		ambient = rgb(30, 30, 34),
		outdoorAmbient = rgb(30, 30, 34),
		envDiffuse = 0.4,
		envSpecular = 0.4,
		density = 0,
		haze = 0,
		glare = 0,
		atmosphereColor = rgb(120, 120, 130),
		decay = rgb(60, 60, 70),
		saturation = 0,
		contrast = 0.1,
		tint = rgb(255, 255, 255),
		bloom = 0.35,
		bloomSize = 22,
		bloomThreshold = 1.6,
		lamps = 1,
		lampRange = 1,
		keyLights = 2,
		rain = 0,
		lightning = false,
		snow = 0,
		real = staged(),
	}
	for key, value in pairs(overrides) do
		p[key] = value
	end
	return p :: any
end

local function aim(x: number, y: number, z: number): Vector3
	return Vector3.new(x, y, z).Unit
end

LightingPresets.scenes = {
	-- A military cemetery in a sunlit morning mist: the sun low at the upper left behind the saluter (rim light, the
	-- mist glowing round it), soft cream fill, the rows fading into the mist.
	patriot = scene({
		clockTime = 9,
		sunAim = aim(0.5, 0.26, 0.83),
		brightness = 1.4,
		exposure = -0.1,
		ambient = rgb(118, 116, 110),
		outdoorAmbient = rgb(150, 146, 136),
		envDiffuse = 0.6,
		envSpecular = 0.3,
		density = 0.42,
		haze = 2.2,
		glare = 0.9,
		atmosphereColor = rgb(228, 224, 212),
		decay = rgb(196, 188, 172),
		saturation = -0.32,
		contrast = 0.06,
		tint = rgb(255, 247, 232),
		bloom = 0.35,
		bloomSize = 30,
		bloomThreshold = 1.4,
		sky = "SceneMist",
	}),
	-- An underground car park: fluorescent fittings only, a warm haze hanging under the soffit.
	blackwall = scene({
		ambient = rgb(44, 44, 42),
		outdoorAmbient = rgb(30, 30, 30),
		density = 0.3,
		atmosphereColor = rgb(126, 122, 104),
		decay = rgb(70, 66, 56),
		contrast = 0.12,
		tint = rgb(255, 246, 226),
		bloom = 0.45,
	}),
	-- The asylum's lab: cold, blue-grey, the white tiled room beyond burning under its tubes.
	walrider = scene({
		ambient = rgb(34, 40, 46),
		outdoorAmbient = rgb(30, 34, 40),
		density = 0.18,
		atmosphereColor = rgb(96, 108, 118),
		decay = rgb(50, 56, 62),
		saturation = -0.25,
		contrast = 0.16,
		tint = rgb(222, 234, 246),
		bloom = 0.5,
	}),
	-- Desert hills at dusk: the sun low and gold to the front-left of the over-the-shoulder shots, long shadows.
	sam = scene({
		clockTime = 17.5,
		-- (2026-12-22, from the source: a pale gold sky with grey in it, dark hills, everyone lit from one side. The
		-- red dusk of 2026-11 drowned the picture in one colour; red is for the blades and the blood now)
		sunAim = aim(0.62, 0.2, 0.76),
		brightness = 2.4,
		exposure = -0.1,
		ambient = rgb(92, 84, 76),
		outdoorAmbient = rgb(126, 112, 94),
		envDiffuse = 0.5,
		envSpecular = 0.5,
		density = 0.3,
		haze = 1.7,
		glare = 0.6,
		atmosphereColor = rgb(226, 200, 156),
		decay = rgb(150, 124, 92),
		saturation = -0.34,
		contrast = 0.1,
		tint = rgb(255, 249, 230),
		bloom = 0.35,
		sky = "SceneDusk",
	}),
	-- A battlefield's orange dusk under smoke: the sun low behind the warlord's army (silhouettes), ember fill.
	ironMan = scene({
		real = staged({ exposure = -0.3 }),
		clockTime = 18,
		sunAim = aim(-0.28, 0.1, -0.95),
		brightness = 2.0,
		exposure = 0.18,
		ambient = rgb(112, 80, 68),
		outdoorAmbient = rgb(156, 108, 84),
		envDiffuse = 0.5,
		density = 0.34,
		haze = 1.8,
		glare = 0.6,
		atmosphereColor = rgb(210, 128, 78),
		decay = rgb(120, 60, 40),
		saturation = -0.05,
		contrast = 0.14,
		tint = rgb(255, 224, 196),
		bloom = 0.35,
		sky = "SceneEmber",
	}),
	-- An old cemetery at night in fog (the user's second picture, 2026-11-11), the stars over it (2026-11-10: "up to
	-- the starry night sky"): no sun, a blue night fill, a fog that swallows the far stones and leaves the sky
	-- overhead, nearly no colour (the picture is black and white); the scene's own lamps do the rest (the candles,
	-- the phone's glow, the moon).
	selection = scene({
		clockTime = 14,
		ambient = rgb(30, 36, 58),
		outdoorAmbient = rgb(40, 48, 78),
		envDiffuse = 0.45,
		envSpecular = 0.3,
		density = 0.34,
		haze = 1.6,
		atmosphereColor = rgb(74, 80, 96),
		decay = rgb(46, 48, 58),
		saturation = -0.55,
		contrast = 0.16,
		tint = rgb(228, 236, 255),
		bloom = 0.45,
		bloomThreshold = 1.9,
		sky = "SceneNight",
	}),
	-- The star void of the requiem: no sun, the nebula sky all round, violet fill.
	requiem = scene({
		clockTime = 14,
		ambient = rgb(40, 28, 60),
		outdoorAmbient = rgb(56, 38, 80),
		envDiffuse = 0.35,
		envSpecular = 0.35,
		contrast = 0.12,
		bloom = 0.25,
		bloomThreshold = 2.2,
		-- (as the god's sky: nothing of the maps shows far off)
		density = 0.42,
		atmosphereColor = rgb(26, 14, 48),
		decay = rgb(26, 14, 48),
		sky = "SceneRequiem",
	}),
	-- The Devourer's purple sky.
	god = scene({
		clockTime = 14,
		ambient = rgb(52, 30, 76),
		outdoorAmbient = rgb(70, 40, 96),
		envDiffuse = 0.35,
		envSpecular = 0.35,
		contrast = 0.1,
		bloom = 0.25,
		bloomThreshold = 2.2,
		-- (thick purple air and no haze: the sky's stars stay clear, anything far off, the maps, is gone into it)
		density = 0.5,
		atmosphereColor = rgb(58, 26, 92),
		decay = rgb(58, 26, 92),
		sky = "SceneGod",
	}),
	-- The six custom deaths remade as scene deaths (2026-11-11): a restaurant at closing time (A broken heart), a
	-- frozen lake under the stars (Frozen where they stood), a storm on a hilltop (Struck by lightning), a dark study
	-- (Choked on a potato chip), a clock tower over a town at night (Their time ran out), a dark hallway (Taken by the
	-- dark). The scenes' own lamps do most of the lighting.
	-- (2026-12-23: a restaurant at closing time, one candle; the scene's own lamps light it)
	heart = scene({
		clockTime = 0,
		brightness = 0.2,
		ambient = rgb(24, 25, 30),
		outdoorAmbient = rgb(18, 20, 28),
		envDiffuse = 0.25,
		envSpecular = 0.5,
		density = 0.04,
		haze = 0,
		atmosphereColor = rgb(34, 30, 34),
		decay = rgb(20, 18, 22),
		saturation = -0.12,
		contrast = 0.2,
		tint = rgb(252, 248, 242),
		bloom = 0.4,
		bloomThreshold = 1.8,
		sky = "SceneStorm",
	}),
	frost = scene({
		clockTime = 14,
		ambient = rgb(44, 54, 76),
		outdoorAmbient = rgb(60, 74, 104),
		envDiffuse = 0.5,
		envSpecular = 0.5,
		density = 0.18,
		haze = 0.9,
		atmosphereColor = rgb(120, 140, 176),
		decay = rgb(60, 70, 96),
		saturation = -0.25,
		contrast = 0.14,
		tint = rgb(214, 230, 255),
		bloom = 0.4,
		bloomThreshold = 1.9,
		sky = "SceneNight",
	}),
	-- (the same lake the morning after: white, flat and quiet)
	frostDawn = scene({
		clockTime = 9,
		sunAim = aim(-0.55, 0.34, -0.76),
		brightness = 1.5,
		exposure = -0.15,
		ambient = rgb(112, 120, 134),
		outdoorAmbient = rgb(142, 152, 170),
		envDiffuse = 0.6,
		envSpecular = 0.3,
		density = 0.4,
		haze = 2,
		atmosphereColor = rgb(214, 222, 234),
		decay = rgb(178, 190, 208),
		saturation = -0.3,
		contrast = 0.08,
		tint = rgb(236, 243, 255),
		bloom = 0.25,
		bloomThreshold = 2,
		sky = "SceneMist",
	}),
	-- A golf green an hour before sunset, the storm just gone by (2026-12-23): a low warm sun from the north, a washed blue
	-- sky, the air clean, the shadows long and still blue.
	lightning = scene({
		clockTime = 16.5,
		sunAim = aim(0.55, 0.42, -0.72),
		brightness = 2.6,
		exposure = -0.05,
		ambient = rgb(84, 92, 108),
		outdoorAmbient = rgb(118, 128, 146),
		envDiffuse = 0.6,
		envSpecular = 0.5,
		density = 0.2,
		haze = 0.8,
		glare = 0.3,
		atmosphereColor = rgb(206, 218, 230),
		decay = rgb(150, 152, 160),
		saturation = 0,
		contrast = 0.1,
		tint = rgb(255, 250, 238),
		bloom = 0.3,
		bloomThreshold = 1.8,
		sky = "SceneClear",
	}),
	-- A student's bedroom after midnight (2026-12-23). No draining of colour here: the hidden camera's black and white is
	-- laid over it, and colours past grey turn over.
	chip = scene({
		clockTime = 0,
		brightness = 0.2,
		ambient = rgb(40, 41, 50),
		outdoorAmbient = rgb(24, 27, 38),
		envDiffuse = 0.25,
		envSpecular = 0.35,
		density = 0.04,
		haze = 0,
		atmosphereColor = rgb(30, 32, 44),
		decay = rgb(18, 20, 30),
		saturation = 0,
		contrast = 0.12,
		tint = rgb(255, 249, 240),
		bloom = 0.35,
		bloomThreshold = 1.8,
		sky = "SceneStorm",
	}),
	-- The clock tower over the town at night (2026-12-23): the lit dial is the light, the town below stays dark.
	clock = scene({
		real = staged({ exposure = -0.05 }),
		clockTime = 0,
		brightness = 0.6,
		ambient = rgb(56, 61, 82),
		outdoorAmbient = rgb(72, 80, 114),
		envDiffuse = 0.35,
		envSpecular = 0.3,
		density = 0.3,
		haze = 1.8,
		atmosphereColor = rgb(70, 84, 128),
		decay = rgb(44, 52, 86),
		saturation = 0.02,
		contrast = 0.12,
		tint = rgb(255, 250, 242),
		bloom = 0.3,
		bloomThreshold = 1.9,
		sky = "SceneNight",
	}),
	dark = scene({
		ambient = rgb(26, 27, 34),
		outdoorAmbient = rgb(20, 21, 28),
		saturation = -0.06,
		contrast = 0.12,
		tint = rgb(255, 248, 238),
		bloom = 0.5,
	}),
	-- The Final Page's study: candles, green walls and books, a stormy night in the window (2026-12-23).
	winFinalPage = scene({
		clockTime = 0,
		brightness = 0.2,
		ambient = rgb(44, 40, 42),
		outdoorAmbient = rgb(26, 30, 44),
		envDiffuse = 0.25,
		envSpecular = 0.35,
		density = 0.04,
		haze = 0,
		atmosphereColor = rgb(30, 34, 48),
		decay = rgb(18, 20, 30),
		saturation = -0.2,
		contrast = 0.04,
		tint = rgb(250, 250, 248),
		bloom = 0.25,
		bloomThreshold = 2.2,
		sky = "SceneStorm",
	}),
	-- (the same told for the Bureau: the boiler room)
	winFinalBureau = scene({
		clockTime = 0,
		brightness = 0.2,
		ambient = rgb(27, 25, 29),
		outdoorAmbient = rgb(26, 30, 44),
		envDiffuse = 0.25,
		envSpecular = 0.35,
		density = 0.04,
		haze = 0,
		atmosphereColor = rgb(30, 34, 48),
		decay = rgb(18, 20, 30),
		saturation = -0.3,
		contrast = 0.06,
		tint = rgb(250, 250, 248),
		bloom = 0.25,
		bloomThreshold = 2.2,
		sky = "SceneStorm",
	}),
	-- (Case Closed: the office at night, a policeman's lantern, the moon through the blinds)
	winCaseClosed = scene({
		clockTime = 0,
		brightness = 0.2,
		ambient = rgb(21, 22, 30),
		outdoorAmbient = rgb(30, 36, 52),
		envDiffuse = 0.12,
		envSpecular = 0.35,
		density = 0.04,
		haze = 0,
		atmosphereColor = rgb(30, 34, 48),
		decay = rgb(18, 20, 30),
		saturation = -0.08,
		contrast = 0.1,
		tint = rgb(252, 250, 246),
		bloom = 0.3,
		bloomThreshold = 2,
		sky = "SceneNight",
	}),
	winCaseClosedCoven = scene({
		clockTime = 0,
		brightness = 0.2,
		ambient = rgb(21, 22, 30),
		outdoorAmbient = rgb(30, 36, 52),
		envDiffuse = 0.12,
		envSpecular = 0.35,
		density = 0.04,
		haze = 0,
		atmosphereColor = rgb(30, 34, 48),
		decay = rgb(18, 20, 30),
		saturation = -0.08,
		contrast = 0.1,
		tint = rgb(252, 250, 246),
		bloom = 0.3,
		bloomThreshold = 2,
		sky = "SceneNight",
	}),
	winCheckmate = scene({
		clockTime = 0,
		brightness = 0.2,
		ambient = rgb(21, 22, 30),
		outdoorAmbient = rgb(30, 36, 52),
		envDiffuse = 0.12,
		envSpecular = 0.35,
		density = 0.04,
		haze = 0,
		atmosphereColor = rgb(30, 34, 48),
		decay = rgb(18, 20, 30),
		saturation = 0,
		contrast = 0.1,
		tint = rgb(252, 250, 246),
		bloom = 0.3,
		bloomThreshold = 2,
		sky = "SceneNight",
	}),
	-- The hotel's roof in the rain (Checkmate for the Coven, 2026-12-24): the lamps are the shot's and the set's own.
	winCheckmateCoven = scene({
		clockTime = 0,
		brightness = 0.2,
		ambient = rgb(24, 25, 36),
		outdoorAmbient = rgb(32, 38, 58),
		envDiffuse = 0.14,
		envSpecular = 0.6,
		density = 0.16,
		haze = 0.4,
		atmosphereColor = rgb(44, 42, 62),
		decay = rgb(30, 24, 40),
		saturation = 0.04,
		contrast = 0.09,
		tint = rgb(252, 249, 248),
		bloom = 0.35,
		bloomThreshold = 1.7,
		sky = "SceneNight",
	}),
	-- The blacked-out avenue and the courthouse over it (God of the New World for the Bureau, 2026-12-24): a moon behind thin
	-- cloud; every other light is the shot's or comes on in the scene.
	winNewWorldBureau = scene({
		clockTime = 0,
		brightness = 0.25,
		ambient = rgb(26, 29, 42),
		outdoorAmbient = rgb(34, 41, 62),
		envDiffuse = 0.16,
		envSpecular = 0.6,
		density = 0.2,
		haze = 0.6,
		atmosphereColor = rgb(40, 46, 70),
		decay = rgb(26, 26, 40),
		saturation = 0.04,
		contrast = 0.07,
		tint = rgb(252, 251, 255),
		bloom = 0.35,
		bloomThreshold = 1.6,
		sky = "SceneNight",
	}),
	-- Death's Manual alone in the dark (Presentation/BookStage, set while its shot plays): the page and the ink lit, the
	-- floor and the lid (near-black parts) staying black. The set stands far above the world, which Venues.at counts as the
	-- lobby, so without this look the shot was lit by whatever look the camera had just left (the meeting's: ambient 0.03,
	-- contrast 0.53) for its first two seconds and then blended into the lobby's over 3.5 s: a black frame under the grade.
	-- The set's own lamp lights nothing (a point light of brightness 40, or a bulb right over the page, left the page black
	-- while point lights lit the lobby's floor): the page is lit by the ambient light, which is why it is this high. Seen
	-- in a play test 2026-11-15 (the owner's "manual yes"; docs/handoff/animation-audit-match-scenes-2026-11-14.md).
	manual = scene({
		ambient = rgb(176, 170, 164),
		outdoorAmbient = rgb(176, 170, 164),
		envDiffuse = 0.5,
		envSpecular = 0.3,
		saturation = -0.4,
		contrast = 0.12,
		tint = rgb(255, 246, 236),
		bloom = 0.4,
	}),
	-- sans' battle screen: black, the victim lit flat by the scene's own lamps.
	sans = scene({ ambient = rgb(0, 0, 0), outdoorAmbient = rgb(0, 0, 0), bloom = 0.2 }),
} :: { [string]: Preset }

function LightingPresets.pick(venue: string, mapId: string?): Preset
	if venue == "meeting" then
		return LightingPresets.meeting
	elseif venue == "sets" then
		return LightingPresets.sets
	elseif venue == "map" then
		return LightingPresets.maps[mapId or ""] or LightingPresets.maps.TaskForceHQ
	end
	return LightingPresets.lobby
end

-- Phase moods ---------------------------------------------------------------------------------

local WHITE = Color3.new(1, 1, 1)

local function mood(overrides: { [string]: any }): Mood
	local m: { [string]: any } = {
		exposure = 0,
		brightness = 1,
		ambient = 1,
		saturation = 0,
		contrast = 0,
		tint = WHITE,
		tintAmount = 0,
		density = 0,
		bloom = 1,
		key = 1,
		fill = 1,
		vignette = 0.2,
	}
	for key, value in pairs(overrides) do
		m[key] = value
	end
	return m :: any
end

LightingPresets.NEUTRAL = mood({})

-- Keyed by phase id, plus the two endings and the blackout.
LightingPresets.moods = {
	Meeting = mood({
		exposure = 0.3,
		brightness = 1.2,
		ambient = 1.1,
		saturation = -0.2,
		contrast = 0,
		tint = rgb(205, 222, 255),
		tintAmount = 0.55,
		bloom = 0.8,
		key = 1.5,
		fill = 0.35,
		vignette = 0.6,
	}),
	Vote = mood({
		-- (2026-11-29 eye check: after the meeting's own brightness fix the vote room read as pure black, ambient 21 of
		-- 255, only a skull face over the red creep; up to ambient about 40, still the dimmest living phase)
		exposure = -0.1,
		brightness = 0.6,
		ambient = 0.55,
		saturation = -0.25,
		contrast = 0.15,
		tint = rgb(205, 222, 255),
		tintAmount = 0.4,
		key = 1.25,
		fill = 0.22,
		vignette = 0.75,
		creep = { tint = rgb(255, 70, 70), amount = 0.6, exposure = -0.35 },
	}),
	Verdict = mood({
		exposure = -1.4,
		brightness = 0.1,
		ambient = 0.08,
		saturation = -0.5,
		contrast = 0.35,
		key = 0.12,
		fill = 0.04,
		vignette = 1,
	}),
	-- (the war room under a scene's own lamps, whatever the phase's look is: held by Presenters/Verdict and Outro)
	RoomScene = mood({
		exposure = 0.15,
		brightness = 0.7,
		ambient = 0.7,
		saturation = -0.2,
		contrast = 0.1,
		tint = rgb(205, 222, 255),
		tintAmount = 0.35,
		key = 0.9,
		fill = 0.3,
		vignette = 0.7,
	}),
	OutroHand = mood({
		exposure = -0.8,
		brightness = 0.2,
		ambient = 0.15,
		saturation = -0.15,
		contrast = 0.35,
		tint = rgb(255, 64, 64),
		tintAmount = 0.7,
		key = 0.25,
		fill = 0.08,
		vignette = 1,
	}),
	-- A blackout (a Muerto's sabotage): every lamp out but the red emergency ones,
	-- the city's glow through the glass, a red cast.
	Blackout = mood({
		exposure = -1.6,
		brightness = 0.05,
		ambient = 0.06,
		saturation = -0.4,
		contrast = 0.3,
		tint = rgb(255, 80, 80),
		tintAmount = 0.25,
		key = 0,
		fill = 0,
		vignette = 0.9,
	}),
	OutroAgency = mood({
		exposure = -0.4,
		brightness = 0.8,
		ambient = 0.35,
		saturation = -0.75,
		contrast = 0.25,
		tint = rgb(236, 244, 255),
		tintAmount = 0.8,
		key = 0.5,
		fill = 0.2,
		vignette = 0.8,
	}),
} :: { [string]: Mood }

-- The mood for a phase id (the ending needs the winning side: "Kira" or "Team").
function LightingPresets.moodFor(phase: string, winner: string?): Mood
	if phase == "Outro" then
		return if winner == "Team" then LightingPresets.moods.OutroAgency else LightingPresets.moods.OutroHand
	end
	return LightingPresets.moods[phase] or LightingPresets.NEUTRAL
end

-- Resolving ----------------------------------------------------------------------------------

local function scaled(color: Color3, factor: number): Color3
	return Color3.new(
		math.clamp(color.R * factor, 0, 1),
		math.clamp(color.G * factor, 0, 1),
		math.clamp(color.B * factor, 0, 1)
	)
end

-- The graphics quality levels under this have lost the bloom (seen 2026-11-26 in the three finished rooms: a window's
-- halo, a neon strip's glow and a sign's bloom are there at level 10 and gone at level 5; the lamps, their pools and the
-- grade hold down to level 1). It is also where the notice that asks players to raise the setting starts
-- (World/QualityNotice).
LightingPresets.LOW_UNDER = 7
-- How much of the low-quality variant a client at this level gets, 0 to 1: nothing from LOW_UNDER up, all of it at
-- level 1. `level` is Enum.QualityLevel's value (0 = Automatic, which could be anything, so a quarter of it; nil when
-- it cannot be read: nothing).
function LightingPresets.lowness(level: number?): number
	if level == nil then
		return 0
	elseif level <= 0 then
		return 0.25
	end
	return math.clamp((LightingPresets.LOW_UNDER - level) / (LightingPresets.LOW_UNDER - 1), 0, 1)
end

-- What a map's low-quality variant adds at lowness 1 (resolve): the glow the bloom gave is made up by colour and
-- depth, so the picture is a plainer version of the same one and not a dull one. The fill stays under the owner's cap
-- (the maps' ambient is held to 32..56 on its brightest channel by the spec).
local LOW_SATURATION = 0.1
local LOW_CONTRAST = 0.06
local LOW_DENSITY = 0.08
local LOW_FILL = 0.12
local FILL_CAP = 55 / 255

export type Options = {
	lowness: number?, -- LightingPresets.lowness of the client's graphics quality (maps only): the low-quality variant
	low: boolean?, -- the Low graphics setting: both of the cuts below
	noGlow: boolean?, -- no bloom, haze or glare, thinner air (World/Governor's second cut)
	fewShadows: boolean?, -- at most two shadow-casting lamps, shorter lamp range (its third)
	shadows: number?, -- the Shadows setting: 0 low (as fewShadows), 1 normal (the preset's keys), 2 high (two more)
	progress: number?, -- how far through the phase (0 to 1), for moods that creep
	real: number?, -- LightingPresets.realness: how much of the place's Real numbers (0 = the flat style's own)
}

-- The values to apply for a venue preset under a mood.
function LightingPresets.resolve(p: Preset, m: Mood, options: Options?): Look
	local o = options or {}
	local noGlow = o.low == true or o.noGlow == true
	local fewShadows = o.low == true or o.fewShadows == true or o.shadows == 0
	local tint = p.tint:Lerp(m.tint, math.clamp(m.tintAmount, 0, 1))
	local exposure = p.exposure + m.exposure
	local creep = m.creep
	if creep then
		local t = math.clamp(o.progress or 0, 0, 1)
		tint = tint:Lerp(creep.tint, creep.amount * t)
		exposure += creep.exposure * t
	end
	local k = math.clamp(o.lowness or 0, 0, 1)
	-- (the fill rises only up to the cap, and never lowers a preset that is above it already)
	local fill = 1
	if k > 0 then
		local brightest =
			math.max(p.ambient.R, p.ambient.G, p.ambient.B, p.outdoorAmbient.R, p.outdoorAmbient.G, p.outdoorAmbient.B)
		fill = math.max(1, math.min(1 + LOW_FILL * k, FILL_CAP / math.max(brightest, 0.001)))
	end
	local r = p.real or LightingPresets.REAL
	local much = math.clamp(o.real or 0, 0, 1)
	-- (a factor of the realistic set, by how much of it this client gets)
	local function times(value: number): number
		return 1 + (value - 1) * much
	end
	fill *= times(r.ambient)
	return {
		clockTime = p.clockTime,
		brightness = p.brightness * m.brightness,
		exposure = exposure + r.exposure * much,
		ambient = scaled(p.ambient, m.ambient * fill),
		outdoorAmbient = scaled(p.outdoorAmbient, m.ambient * fill),
		envDiffuse = math.min(1, p.envDiffuse * times(r.envDiffuse)),
		envSpecular = math.min(1, p.envSpecular * times(r.envSpecular)),
		density = math.clamp((p.density + m.density) * (if noGlow then 0.6 else 1) * (1 + LOW_DENSITY * k), 0, 1),
		haze = if noGlow then 0 else p.haze,
		glare = if noGlow then 0 else p.glare,
		atmosphereColor = p.atmosphereColor,
		decay = p.decay,
		saturation = math.clamp(p.saturation + m.saturation + LOW_SATURATION * k, -1, 1),
		contrast = math.clamp(p.contrast + m.contrast + LOW_CONTRAST * k, -1, 1),
		tint = tint,
		bloom = if noGlow then 0 else p.bloom * m.bloom * times(r.bloom),
		bloomSize = p.bloomSize,
		bloomThreshold = p.bloomThreshold + r.bloomThreshold * much,
		keyScale = p.lamps * m.key,
		fillScale = p.lamps * m.fill,
		rangeScale = p.lampRange * (if fewShadows then 0.8 else 1),
		keyLights = if fewShadows
			then math.min(2, p.keyLights)
			elseif o.shadows == 2 then p.keyLights + 2
			else p.keyLights,
		vignette = m.vignette,
		sky = p.sky,
		realmSky = p.realmSky == true,
		sunAim = p.sunAim,
		kinds = {
			spot = times(r.spot),
			bounce = times(r.bounce),
			point = times(r.point),
			surface = times(r.surface),
		},
		shadowGain = times(r.shadow),
		widen = times(r.widen),
		bounceReach = times(r.reach),
	}
end

return LightingPresets
