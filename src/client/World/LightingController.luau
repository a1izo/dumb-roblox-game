-- The lighting on this screen: the venue the camera is in (lobby, map or meeting room) sets
-- the base look, the match phase lays a mood over it, and the Low graphics setting trims it
-- (see LightingPresets). Everything is blended slowly and is local to this client.
--
-- It also tunes the venue's own lamps: the strongest few cast hard shadows (the "keys"), the
-- rest are fill, and a mood scales the two groups apart: a single cold key over the meeting
-- table, lamps dying in a blackout, a blackout around the verdict's spotlight.

local CollectionService = game:GetService("CollectionService")
local ContentProvider = game:GetService("ContentProvider")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Assets = require(Shared:WaitForChild("Assets"))
local Create = require(Shared:WaitForChild("Create"))
local LightingPresets = require(Shared:WaitForChild("LightingPresets"))
local Signal = require(Shared:WaitForChild("Signal"))
local Venues = require(Shared:WaitForChild("Venues"))

local ClientState = require(script.Parent.Parent.ClientState)
local CueRouter = require(script.Parent.Parent.Presentation.CueRouter)
local Settings = require(script.Parent.Parent.UI.Core.Settings)
local Screens = require(script.Parent.Parent.UI.Screens)
local Textures = require(script.Parent.Parent.UI.Kit.Textures)
local Governor = require(script.Parent.Governor)

local LightingController = {}

-- Fired as (venue, preset) when the venue or its preset changes.
LightingController.Changed = Signal.new()

local BLEND = 3.5 -- seconds for a change of venue or mood
local ZONE_BLEND = 1.2 -- seconds for stepping into or out of a part of a map with its own look
local LOOK_TAG = "LLookZone"
local RIFT_TAG = "LRift" -- the rift's marker in the lobby (its heights: CloudY, RoofY)
local CITY_NEAR = 220 -- studs over the landing roof from which a diver sees the city's own look
local CREEP_BLEND = 0.6 -- the vote's slow creep, applied in small steps

-- gain: how much brighter a lamp built for shadows was built (SceneBuilder's SHADOW_GAIN), for the lamp to be as bright
-- as its neighbours while it casts them; without them it is brought back down by this.
-- kind and angle: which of the look's lamp scales it takes (LightingPresets.Real), and a spot's angle as built.
type Lamp = {
	brightness: number,
	range: number,
	shadows: boolean,
	canShadow: boolean,
	gain: number,
	kind: string,
	angle: number?,
}

local atmosphere: Atmosphere
local grade: ColorCorrectionEffect
local bloom: BloomEffect
local sky: Sky
local defaultFaces: { [string]: string } = {} -- Roblox's own sky, for venues without a sky of their own
local skyShown = "" -- what the Sky shows now ("" = Roblox's night sky, "realm", or a map's sky name)
local pendingApply = false -- a change of look came during a lightning flash
local vignetteHolder: Frame
local currentKey = ""
local currentPreset: LightingPresets.Preset = LightingPresets.lobby
local currentVenue = "lobby"
local currentZone: string? = nil -- the part of a map (or the lobby's depths) the camera is in, with a look of its own
local currentLook: LightingPresets.Look? = nil
local defaultLatitude = Lighting.GeographicLatitude -- (the place's own, for every look that does not aim the sun)
local flashing = false
local debugKey: string? = nil -- "lobby", "meeting" or "map:<mapId>", set from the debug panel
local heldMood: string? = nil -- a mood a cutscene holds over the phase's (LightingController.hold)
local debugMood: string? = nil -- a phase id (or "OutroHand" / "OutroAgency"), from the debug panel
local sceneKey: string? = nil -- a scene death playing on this screen (SceneDeaths): LightingPresets.scenes key
local winner: string? = nil -- the winning side once the ending starts
local phaseStartedAt = 0
local blendEndsAt = 0 -- os.clock() when the blend in progress finishes

-- Every lamp met, with its values as built. Never a weak table: Roblox drops an instance's weak entry while the instance is
-- still in the world, so a lamp forgotten during a meeting was measured again already brightened, and the map came back
-- about twice as bright after every trip away, to plain white (found 2026-12-26). gatherLamps lets go of the lamps that
-- left the game.
local lamps: { [Light]: Lamp } = {}
local keys: { [Light]: boolean } = {}
local lampModel: Instance? = nil
local lampVenue = ""
local lampKeyCount = -1
-- A map reaches a client over several frames, its lamps last: the ones that came after the first count were never tuned
-- and stood at their built strength for the whole match (found 2026-12-25). So a lamp that arrives later asks for a recount.
local lampsStale = false
local lampWatch: RBXScriptConnection? = nil

local function focus(): Vector3
	local camera = workspace.CurrentCamera
	if not camera then
		return Venues.LOBBY
	end
	-- A scripted camera (a cutscene's shot, a map's fly-over) is lit by where it is, not by the body it left behind:
	-- a role cutscene on the sets was lit with the map's exposure, bloom and lightning, and blew out (2026-10-27).
	if camera.CameraType == Enum.CameraType.Scriptable then
		return camera.CFrame.Position
	end
	local subject = camera.CameraSubject
	if subject and subject:IsA("Humanoid") and subject.RootPart then
		return subject.RootPart.Position
	elseif subject and subject:IsA("BasePart") then
		return subject.Position
	end
	return camera.Focus.Position
end

-- Lamps --------------------------------------------------------------------------------------

local function lampPosition(light: Light): Vector3?
	local parent = light.Parent
	if parent and parent:IsA("Attachment") then
		return parent.WorldPosition
	elseif parent and parent:IsA("BasePart") then
		return parent.Position
	end
	return nil
end

-- The venue's lamps.
local venueLamps: { Light } = {}
-- A key is held until a lamp this many studs nearer comes along, so walking about never trades shadows back and
-- forth between two lamps (the owner, 2026-11-01: lamps popping and shadows jumping as you walk). The keys used to be
-- re-picked from scratch every 40 studs, every one of them at once.
local KEY_HOLD = 14
-- A lamp on another floor (more than this far above or below) is scored as this much further away: the shadows
-- that matter are the room's you are in, not the one over the ceiling.
local FLOOR_GAP = 9
local OTHER_FLOOR = 30

-- Picks the keys: the lamps built to cast shadows nearest the camera first, then the strongest
-- nearest, the ones that are keys already holding on. Returns the lamps whose key state changed.
local function pickKeys(keyCount: number): { Light }
	local here = focus()
	local scored = {}
	for _, light in ipairs(venueLamps) do
		local lamp = lamps[light]
		local at = lampPosition(light)
		-- Only lamps the map builder marked clear of every mesh may cast shadows: a lamp inside its own fitting (a
		-- desk lamp's bulb in its shade, a panel's light in its face) is blacked out by it the moment it does, so
		-- walking up to one turned it off (the owner, 2026-11-01).
		if lamp and lamp.canShadow and at and light.Parent and light.Enabled then
			local distance = (at - here).Magnitude
			-- Lamps made for shadows win within reach; beyond that the nearest strong ones.
			local score = distance - (if lamp.shadows then 60 else 0) - math.min(20, lamp.brightness * lamp.range * 0.2)
			if math.abs(at.Y - here.Y) > FLOOR_GAP then
				score += OTHER_FLOOR
			end
			if keys[light] then
				score -= KEY_HOLD
			end
			table.insert(scored, { light = light, score = score })
		end
	end
	table.sort(scored, function(a, b)
		return a.score < b.score
	end)
	local fresh: { [Light]: boolean } = {}
	for index = 1, math.min(keyCount, #scored) do
		fresh[scored[index].light] = true
	end
	local changed = {}
	for light in pairs(keys) do
		if not fresh[light] then
			table.insert(changed, light)
		end
	end
	for light in pairs(fresh) do
		if not keys[light] then
			table.insert(changed, light)
		end
	end
	keys = fresh
	return changed
end

local function kindOf(light: Light): string
	if light:IsA("SpotLight") then
		return "spot"
	elseif light:IsA("SurfaceLight") then
		return "surface"
	end
	return if light.Parent and light.Parent.Name == "Bounce" then "bounce" else "point"
end

-- Finds the venue's lamps (once per venue and build) and picks the ones that cast shadows.
local function gatherLamps(venue: string, keyCount: number)
	local model = workspace:FindFirstChild(
		if venue == "lobby" then "LGameLobby" elseif venue == "sets" then "LGameSets" else "LGameMap"
	)
	if model == lampModel and venue == lampVenue and keyCount == lampKeyCount and not lampsStale then
		return
	end
	lampsStale = false
	if model ~= lampModel then
		if lampWatch then
			lampWatch:Disconnect()
			lampWatch = nil
		end
		if model then
			lampWatch = model.DescendantAdded:Connect(function(item)
				if item:IsA("Light") then
					lampsStale = true
				end
			end)
		end
	end
	lampModel = model
	lampVenue = venue
	lampKeyCount = keyCount
	table.clear(venueLamps)
	for light in pairs(lamps) do
		if not light:IsDescendantOf(game) then
			lamps[light] = nil
		end
	end
	if model then
		for _, item in ipairs(model:GetDescendants()) do
			-- (Emergency lamps are World/Blackout's: they stay off, then on, whatever the look.)
			if item:IsA("Light") and not (item.Parent and item.Parent:HasTag("LMapEmergency")) then
				local at = lampPosition(item)
				if at and Venues.at(at) == venue then
					if not lamps[item] then
						lamps[item] = {
							brightness = item.Brightness,
							range = item.Range,
							shadows = item.Shadows,
							-- Only a lamp built to cast shadows (the meeting room's spotlight rig) is ever given them. Lamps
							-- given shadows here as the camera came near went dark in HQ, even placed clear of every mesh
							-- (the owner, 2026-11-01: "as soon as I walk in a certain radius the light just turns off";
							-- the other maps, with no lamp given shadows, kept theirs).
							canShadow = item.Shadows,
							gain = if item.Shadows
								then math.max(1, tonumber(item:GetAttribute("LShadowGain")) or 1)
								else 1,
							kind = kindOf(item),
							angle = if item:IsA("SpotLight") then item.Angle else nil,
						}
					end
					table.insert(venueLamps, item)
				end
			end
		end
	end
	pickKeys(keyCount)
end

-- The venue's lamps within `radius` of a point (a cutscene's light cue: Presentation/StageLight).
function LightingController.lampsNear(at: Vector3, radius: number): { Light }
	local near = {}
	for _, light in ipairs(venueLamps) do
		local where = lampPosition(light)
		if light.Parent and where and (where - at).Magnitude <= radius then
			table.insert(near, light)
		end
	end
	return near
end

-- What a lamp is worth under the look: its built brightness scaled by the look, and a lamp built for shadows that is not
-- casting them now (it is not one of the keys) taken back off its gain.
local function brightnessOf(lamp: Lamp, key: boolean, look: LightingPresets.Look): number
	local scale = (if key then look.keyScale else look.fillScale) * ((look.kinds :: any)[lamp.kind] or 1)
	if lamp.canShadow and lamp.gain > 1 then
		-- (the realistic style draws a lamp just as bright with shadows as without, so little of the gain is wanted there)
		scale *= if key then look.shadowGain else 1 / lamp.gain
	end
	return lamp.brightness * scale
end

-- The brightness a lamp should have right now (the flicker returns lamps to this).
function LightingController.lampBrightness(light: Light): number?
	local lamp = lamps[light]
	local look = currentLook
	if not lamp or not look then
		return nil
	end
	return brightnessOf(lamp, keys[light] == true, look)
end

local function applyLamps(look: LightingPresets.Look, time: number)
	gatherLamps(currentVenue, look.keyLights)
	local info = TweenInfo.new(time, Enum.EasingStyle.Sine)
	for light, lamp in pairs(lamps) do
		if light.Parent and lampVenue == currentVenue then
			local at = lampPosition(light)
			if at and Venues.at(at) ~= currentVenue then
				-- A key of the venue the camera has left: it would go on drawing its shadows for nobody.
				light.Shadows = false
			elseif at then
				local key = keys[light] == true
				local target = brightnessOf(lamp, key, look)
				light.Range = lamp.range * look.rangeScale * (if lamp.kind == "bounce" then look.bounceReach else 1)
				if lamp.angle and light:IsA("SpotLight") then
					light.Angle = math.max(lamp.angle, math.min(LightingPresets.WIDEST, lamp.angle * look.widen))
				end
				light.Shadows = key
				if time > 0 then
					TweenService:Create(light, info, { Brightness = target }):Play()
				else
					light.Brightness = target
				end
			end
		end
	end
end

-- The look ---------------------------------------------------------------------------------------

local function moodName(): string
	if debugMood then
		return debugMood
	end
	-- (a scene death keeps its own look: no phase lays its mood over it)
	if sceneKey then
		return "Scene"
	end
	if heldMood then
		return heldMood
	end
	-- (the cutscene sets keep their own look: no phase lays its mood over them)
	if currentVenue == "sets" then
		return "Sets"
	end
	local public = ClientState.public
	if not public.active or currentVenue == "lobby" then
		return "Lobby"
	end
	if public.phase == "Outro" then
		return if winner == "Team" then "OutroAgency" else "OutroHand"
	end
	-- A map's blackout (a Muerto's sabotage): the map sets BlackoutUntil (server time).
	local map = workspace:FindFirstChild("LGameMap")
	local blackout = if map then map:GetAttribute("BlackoutUntil") else nil
	if public.phase == "Investigation" and type(blackout) == "number" and workspace:GetServerTimeNow() < blackout then
		return "Blackout"
	end
	return public.phase
end

local function moodOf(name: string): LightingPresets.Mood
	return LightingPresets.moods[name] or LightingPresets.NEUTRAL
end

-- How far through the current phase (0 to 1).
local function progress(): number
	local endsAt = tonumber(ClientState.public.endsAt) or 0
	local span = endsAt - phaseStartedAt
	if span <= 0 then
		return 0
	end
	return math.clamp((workspace:GetServerTimeNow() - phaseStartedAt) / span, 0, 1)
end

local function setVignette(strength: number, time: number)
	local image = vignetteHolder:FindFirstChildOfClass("ImageLabel")
	if image then
		local info = TweenInfo.new(time, Enum.EasingStyle.Sine)
		TweenService:Create(image, info, { ImageTransparency = 1 - strength }):Play()
	end
end

local SKY_FACES = { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" }
local GLOW_SIZE = 24 -- degrees across the realm's sun is drawn (a great soft glow, not a disc)

-- The clock and latitude that put the sun nearest `aim` (a direction): Roblox places the sun from those two, so they
-- are searched for here rather than worked out (and kept: the answer never changes).
local aimed: { [string]: { latitude: number, clock: number } } = {}
-- (fine: every hour of the day, then refined round the best, for a scene death's low dusk or morning sun; the venues
-- keep the four-hour search their looks were set by)
local function aimSun(aim: Vector3, fine: boolean?): (number, number)
	local key = string.format("%.3f,%.3f,%.3f,%s", aim.X, aim.Y, aim.Z, tostring(fine == true))
	local found = aimed[key]
	if found then
		return found.latitude, found.clock
	end
	local best, bestLatitude, bestClock = -2, Lighting.GeographicLatitude, Lighting.ClockTime
	local function try(clock: number, latitude: number)
		Lighting.ClockTime = clock
		Lighting.GeographicLatitude = latitude
		local d = Lighting:GetSunDirection():Dot(aim.Unit)
		if d > best then
			best, bestLatitude, bestClock = d, latitude, clock
		end
	end
	if fine then
		for clock = 0, 23 do
			for latitude = -88, 88, 4 do
				try(clock, latitude)
			end
		end
		local c0, l0 = bestClock, bestLatitude
		for dc = -1, 1, 0.1 do
			for dl = -4, 4, 0.5 do
				try((c0 + dc) % 24, math.clamp(l0 + dl, -89, 89))
			end
		end
	else
		for _, clock in ipairs({ 12, 0, 6, 18 }) do
			for latitude = -88, 88, 2 do
				try(clock, latitude)
			end
		end
	end
	aimed[key] = { latitude = bestLatitude, clock = bestClock }
	return bestLatitude, bestClock
end

-- The sky a look asks for: a map's own overcast faces (no stars, no moon's disc), the Grey Realm's
-- (nothing at all: World/RealmSky lays its clouds over it), or Roblox's night sky (the meeting room's
-- windowless war room never shows it). A map whose sky textures are not imported yet keeps Roblox's
-- faces but loses the stars and the moon all the same: it is raining or snowing there.
local function applySky(look: LightingPresets.Look)
	local want = if look.realmSky then (if look.sunAim then "realmSun" else "realm") else (look.sky or "")
	if want == skyShown then
		return
	end
	local faces: { [string]: string }? = nil
	if look.sky then
		local found = {}
		-- (every sky's side faces are named by the way skies.py's camera looked, but Roblox shows SkyboxLf toward +X
		-- and SkyboxRt toward -X: seen 2026-11-08 as a hard seam down the scene deaths' nebula, and as cloud bands
		-- that did not meet on the maps' skies; the two swap here)
		for _, face in ipairs(SKY_FACES) do
			local file = if face == "Lf" then "Rt" elseif face == "Rt" then "Lf" else face
			local id = Assets.texture("Sky" .. look.sky .. file)
			if id == "" then
				found = nil
				break
			end
			found[face] = id
		end
		faces = found
	end
	for _, face in ipairs(SKY_FACES) do
		(sky :: any)["Skybox" .. face] = if faces then faces[face] else defaultFaces[face]
	end
	local open = want == ""
	local glow = want == "realmSun"
	sky.StarCount = if open then 2500 else 0
	sky.CelestialBodiesShown = open or glow
	sky.MoonAngularSize = if open then 14 else 0
	sky.SunAngularSize = if glow then GLOW_SIZE elseif open then 8 else 0
	-- (A sky still waiting for its textures is asked for again on the next change of look.)
	skyShown = if look.sky and not faces then "" else want
end

-- A lean of the grade toward an effect's colour (lean below): saturation added, the tint pulled toward a colour.
local lean = { saturation = 0, tint = nil :: Color3?, amount = 0 }

local function graded(look: LightingPresets.Look): { [string]: any }
	local tint = look.tint
	if lean.tint and lean.amount > 0 then
		tint = tint:Lerp(lean.tint, lean.amount)
	end
	return {
		Saturation = math.clamp(look.saturation + lean.saturation, -1, 1),
		Contrast = look.contrast,
		TintColor = tint,
	}
end

local function apply(look: LightingPresets.Look, time: number)
	local previous = currentLook
	currentLook = look
	blendEndsAt = os.clock() + time
	local info = TweenInfo.new(time, Enum.EasingStyle.Sine)
	-- The hour is never blended: from the Grey Realm's afternoon to a map's midnight the sun would
	-- sweep back across the sky. It changes at once, with the venue.
	local aim = look.sunAim
	if aim then
		local latitude, clock = aimSun(aim, sceneKey ~= nil)
		Lighting.GeographicLatitude = latitude
		Lighting.ClockTime = clock
	elseif not previous or previous.clockTime ~= look.clockTime or previous.sunAim then
		Lighting.GeographicLatitude = defaultLatitude
		Lighting.ClockTime = look.clockTime
	end
	applySky(look)
	TweenService:Create(Lighting, info, {
		Brightness = look.brightness,
		ExposureCompensation = look.exposure,
		Ambient = look.ambient,
		OutdoorAmbient = look.outdoorAmbient,
		EnvironmentDiffuseScale = look.envDiffuse,
		EnvironmentSpecularScale = look.envSpecular,
	}):Play()
	TweenService:Create(atmosphere, info, {
		Density = look.density,
		Haze = look.haze,
		Glare = look.glare,
		Color = look.atmosphereColor,
		Decay = look.decay,
	}):Play()
	TweenService:Create(grade, info, graded(look)):Play()
	TweenService:Create(bloom, info, {
		Intensity = look.bloom,
		Size = look.bloomSize,
		Threshold = look.bloomThreshold,
	}):Play()
	bloom.Enabled = look.bloom > 0
	setVignette(look.vignette, time)
	applyLamps(look, time)
end

-- The graphics quality this client is drawn at (Enum.QualityLevel's value: 0 = Automatic, 1 to 21), nil when it cannot be
-- read. Under LightingPresets.LOW_UNDER Roblox draws no bloom, so a map takes its low-quality variant (resolve).
local function qualityLevel(): number?
	local ok, level = pcall(function()
		return (settings() :: any).Rendering.QualityLevel
	end)
	if ok and typeof(level) == "EnumItem" then
		return (level :: any).Value
	end
	-- (2026-11-29, eye check: settings() is refused to game scripts in a Studio play test, "lacking capability Plugin",
	-- so the variant never applied there; the saved level of the player's own graphics setting, 0 = Automatic and 1 to
	-- 10, is readable and stands for Enum.QualityLevel's 1 to 21 as 2n - 1)
	local okSaved, saved = pcall(function()
		return (UserSettings():GetService("UserGameSettings") :: any).SavedQualityLevel
	end)
	if okSaved and typeof(saved) == "EnumItem" then
		local value = (saved :: any).Value
		return if value <= 0 then 0 else math.min(21, 2 * value - 1)
	end
	return nil
end
local quality: number? = qualityLevel()

-- How much of a place's realistic numbers this screen gets (LightingPresets.Real). The style is the place's own property,
-- which no game script may write (default.project.json asks for Realistic; it is set in Studio, in Lighting).
local function realness(): number
	if Lighting.LightingStyle ~= Enum.LightingStyle.Realistic then
		return 0
	end
	return LightingPresets.realness(quality, UserInputService.TouchEnabled and not UserInputService.MouseEnabled)
end

local function resolve(): LightingPresets.Look
	return LightingPresets.resolve(currentPreset, moodOf(moodName()), {
		-- (only the maps: the Grey Realm is grey on purpose and the meeting room is lit by its own key)
		lowness = if currentVenue == "map" then LightingPresets.lowness(quality) else 0,
		low = Settings.get("lowGraphics") == true,
		noGlow = Governor.cut("glow"),
		fewShadows = Governor.cut("shadows"),
		shadows = tonumber(Settings.get("shadowQuality")) or 1,
		progress = progress(),
		real = realness(),
	})
end

-- The part of a map the camera is in that has a look of its own (the metro under Tokyo): the
-- name of its preset in LightingPresets.maps, from the invisible boxes the map builder tags
-- (SceneBuilder.LOOK_TAG, attribute Preset), or nil.
local function lookZone(position: Vector3): string?
	for _, zone in ipairs(CollectionService:GetTagged(LOOK_TAG)) do
		if zone:IsA("BasePart") then
			local p = zone.CFrame:PointToObjectSpace(position)
			local half = zone.Size / 2
			if math.abs(p.X) <= half.X and math.abs(p.Y) <= half.Y and math.abs(p.Z) <= half.Z then
				local name = zone:GetAttribute("Preset")
				if type(name) == "string" and LightingPresets.maps[name] then
					return name
				end
			end
		end
	end
	return nil
end

-- Far under the lobby on a dive into the rift: under the cloud the realm floats on ("lobbyBelow"), and the
-- last stretch over the city ("lobbyCity"); nil above the cloud's underside.
local function depthZone(position: Vector3): string?
	for _, marker in ipairs(CollectionService:GetTagged(RIFT_TAG)) do
		local cloudY, roofY = marker:GetAttribute("CloudY"), marker:GetAttribute("RoofY")
		if type(cloudY) == "number" and type(roofY) == "number" and marker:IsDescendantOf(workspace) then
			if position.Y < roofY + CITY_NEAR then
				return "lobbyCity"
			elseif position.Y < cloudY then
				return "lobbyBelow"
			end
			return nil
		end
	end
	return nil
end

-- The map built in the world (outside a match, a debug preview has no map id in the state).
local function builtMapId(): string?
	local model = workspace:FindFirstChild("LGameMap")
	local id = if model then model:GetAttribute("MapId") else nil
	return if type(id) == "string" then id else nil
end

local function update(force: boolean?, cut: boolean?)
	local position = focus()
	local venue = if sceneKey then "scene" else Venues.at(position)
	local mapId = if type(ClientState.public.mapId) == "string" then ClientState.public.mapId else nil
	if (mapId == nil or mapId == "") and venue == "map" then
		mapId = builtMapId()
	end
	if debugKey then
		venue = string.match(debugKey, "^(%a+)") or venue
		mapId = string.match(debugKey, "^map:(.+)$") or mapId
	end
	local zone = if debugKey
		then nil
		elseif venue == "map" then lookZone(position)
		elseif venue == "lobby" then depthZone(position)
		else nil
	currentZone = zone
	local mood = if venue == "sets" and not debugMood then "Sets" else moodName()
	local key = venue
		.. ":"
		.. (if sceneKey then sceneKey elseif venue == "map" then (zone or mapId or "") else (zone or ""))
		.. ":"
		.. mood
	if key == currentKey and not force then
		return
	end
	-- (a cut to the sets or back is a cut: the look changes with it, never blended across it)
	local instant = currentKey == ""
		or cut
		or venue == "sets"
		or currentVenue == "sets"
		or venue == "scene"
		or currentVenue == "scene"
	local preset = if sceneKey
		then (LightingPresets.scenes[sceneKey] or LightingPresets.sets)
		elseif zone then (LightingPresets.maps[zone] or (LightingPresets :: any)[zone] or LightingPresets.pick(
			venue,
			mapId
		))
		else LightingPresets.pick(venue, mapId)
	local venueChanged = venue ~= currentVenue
	local presetChanged = preset ~= currentPreset
	currentKey = key
	currentVenue = venue
	currentPreset = preset
	if not flashing then
		-- Stepping into or out of a zone (down to the metro) changes quicker than a venue.
		apply(resolve(), if instant then 0 elseif presetChanged and not venueChanged then ZONE_BLEND else BLEND)
	else
		-- A lightning flash owns the exposure for a moment: the new look is applied when it ends.
		pendingApply = true
	end
	if venueChanged or presetChanged or instant then
		LightingController.Changed:Fire(venue, currentPreset)
	end
end

-- A showpiece emote's moment on this player's own screen (Controllers/EmoteFx): the grade gives back `saturation`
-- (the Grey Realm takes nearly all colour away) and its tint leans `amount` toward `tint`, over `seconds`; unlean
-- puts it back. The venue's look stays underneath (a change of venue meanwhile keeps the lean).
function LightingController.lean(saturation: number, tint: Color3?, amount: number?, seconds: number?)
	lean.saturation = saturation
	lean.tint = tint
	lean.amount = amount or 0
	if currentLook then
		TweenService:Create(grade, TweenInfo.new(seconds or 0.6, Enum.EasingStyle.Sine), graded(currentLook)):Play()
	end
end

function LightingController.unlean(seconds: number?)
	LightingController.lean(0, nil, 0, seconds or 1.2)
end

-- A scene death's own look (LightingPresets.scenes) while it plays, on this screen; nil gives the camera's back.
function LightingController.scene(key: string?)
	if sceneKey == key then
		return
	end
	sceneKey = key
	update(true)
end

-- Loads the sky a scene is about to stand under, while something else is on the screen: a sky shown for the first time
-- comes up a second late, over a plain colour.
function LightingController.warmSky(key: string)
	local look = LightingPresets.scenes[key]
	if not (look and look.sky) then
		return
	end
	local faces = {}
	for _, face in ipairs(SKY_FACES) do
		local id = Assets.texture("Sky" .. look.sky .. face)
		if id ~= "" then
			table.insert(faces, id)
		end
	end
	task.spawn(function()
		pcall(ContentProvider.PreloadAsync, ContentProvider, faces)
	end)
end

-- The scene look in force (LightingPresets.scenes key), nil when none: a shot that sets one and clears it later (the
-- Manual's, Presentation/BookStage) checks it is still its own before clearing, so it never ends a scene death's look.
function LightingController.currentScene(): string?
	return sceneKey
end

-- A cutscene in the room lit by its own lamps holds a mood under them, on this screen, whatever the phase's is (the
-- verdict's phase is almost black: Presenters/Verdict); nil gives the phase's back. A cut, never a blend.
function LightingController.hold(name: string?)
	if heldMood == name then
		return
	end
	heldMood = name
	update(true, true)
end

-- Debug panel: forces a lighting preset (nil to follow the camera again).
function LightingController.setDebugPreset(key: string?)
	debugKey = key
	update(true)
end

-- Debug panel: forces a mood (nil to follow the phase again).
function LightingController.setDebugMood(name: string?)
	debugMood = name
	update(true)
end

function LightingController.venue(): string
	return currentVenue
end

-- The look being applied (what a slow ambient motion breathes around), nil before the first apply.
function LightingController.look(): LightingPresets.Look?
	return currentLook
end

-- True when no blend or flash is moving the lighting (a module that nudges it by hand waits for this).
function LightingController.settled(): boolean
	return os.clock() >= blendEndsAt and not flashing
end

function LightingController.atmosphere(): Atmosphere
	return atmosphere
end

function LightingController.preset(): LightingPresets.Preset
	return currentPreset
end

-- The name of the look the camera's part of the map has ("TokyoDistrict_Inside", "..._Under"), or
-- nil in the open (the audio and the weather ask whether the player is in a building).
function LightingController.zone(): string?
	return currentZone
end

-- The exposure's part of a lightning flash (World/Lightning strikes: the light through the windows, the lamps
-- dipping): the scene blows out for a moment, twice, by `amount` (1 in the open, less inside away from the glass).
-- The pulses are the strike's; `pulses` is { exposure, seconds } pairs at full strength.
LightingController.PULSES = { { 1.6, 0.06 }, { 0.2, 0.08 }, { 1.1, 0.05 } }

function LightingController.lightning(amount: number?)
	local k = math.clamp(amount or 1, 0, 1)
	-- (no storm reaches the cutscene sets' rooms)
	if flashing or currentVenue == "sets" or k <= 0 then
		return
	end
	flashing = true
	task.spawn(function()
		local base = if currentLook then currentLook.exposure else currentPreset.exposure
		for _, pulse in ipairs(LightingController.PULSES) do
			Lighting.ExposureCompensation = base + pulse[1] * k
			task.wait(pulse[2])
		end
		flashing = false
		if pendingApply then
			pendingApply = false
			apply(resolve(), ZONE_BLEND)
		else
			Lighting.ExposureCompensation = base
		end
	end)
end

-- The names Roblox gives the effects a new place's Lighting starts with.
local STOCK_EFFECTS = {
	Atmosphere = true,
	Bloom = true,
	Blur = true,
	ColorCorrection = true,
	DepthOfField = true,
	SunRays = true,
}

function LightingController.init()
	for _, child in ipairs(Lighting:GetChildren()) do
		local ours = child.Name == "DeathsGambitAtmosphere"
			or child.Name == "DeathsGambitGrade"
			or child.Name == "DeathsGambitBloom"
			or child.Name == "DeathsGambitSky"
		-- (and the place's own stock effects, by their default names: a second Atmosphere overrode ours, and its
		-- Bloom, DepthOfField and SunRays laid themselves over the look, 2026-11-02; the client's own effects, the menu
		-- blur and the brightness setting's grade, have names of their own and stay)
		local stock = (child:IsA("Atmosphere") or child:IsA("PostEffect")) and STOCK_EFFECTS[child.Name] == true
		if ours or stock or child:IsA("Sky") then
			child:Destroy()
		end
	end
	atmosphere = Create("Atmosphere", { Name = "DeathsGambitAtmosphere", Parent = Lighting })
	grade = Create("ColorCorrectionEffect", { Name = "DeathsGambitGrade", Parent = Lighting })
	bloom = Create("BloomEffect", { Name = "DeathsGambitBloom", Parent = Lighting })
	-- Roblox's own night sky (stars and a small moon) until a look asks for another (applySky).
	sky = Create("Sky", {
		Name = "DeathsGambitSky",
		StarCount = 2500,
		CelestialBodiesShown = true,
		MoonAngularSize = 14,
		SunAngularSize = 8,
		Parent = Lighting,
	})
	for _, face in ipairs(SKY_FACES) do
		defaultFaces[face] = (sky :: any)["Skybox" .. face]
	end
	-- The mood's vignette, under the HUD.
	vignetteHolder = Create("Frame", {
		Name = "Vignette",
		BackgroundTransparency = 1,
		Size = UDim2.fromScale(1, 1),
		Parent = Screens.world,
	})
	local function drawVignette()
		vignetteHolder:ClearAllChildren()
		local id = Textures.id("UiVignette")
		if id ~= "" then
			Create("ImageLabel", {
				BackgroundTransparency = 1,
				Image = id,
				ImageColor3 = Color3.new(0, 0, 0),
				ImageTransparency = 1 - (if currentLook then currentLook.vignette else 0.2),
				Size = UDim2.fromScale(1, 1),
				Parent = vignetteHolder,
			})
		end
	end
	drawVignette()
	Textures.whenReady(drawVignette)

	update(true)
	ClientState.PublicChanged:Connect(function()
		if not ClientState.public.active then
			winner = nil
		end
		update()
	end)
	ClientState.PhaseChanged:Connect(function()
		phaseStartedAt = workspace:GetServerTimeNow()
		update()
	end)
	CueRouter.register("outro", function(cue)
		winner = if type(cue.data) == "table" then cue.data.winner else nil
		update(true)
	end)
	Settings.Changed:Connect(function(key)
		if key == "lowGraphics" or key == "shadowQuality" then
			lampKeyCount = -1
			update(true)
		end
	end)
	Governor.Changed:Connect(function()
		update(true)
	end)
	-- A cut to another venue (a cutscene's first shot on the sets, the cut back) is lit on its own frame, not up to
	-- half a second later.
	RunService.RenderStepped:Connect(function()
		if not debugKey and not sceneKey and Venues.at(focus()) ~= currentVenue then
			update()
		end
	end)
	task.spawn(function()
		while true do
			task.wait(0.5)
			-- (the player may change the setting, or Automatic may move it, at any time)
			local level = qualityLevel()
			if level ~= quality then
				quality = level
				update(true)
			end
			update()
			if lampsStale and currentLook and not flashing then
				applyLamps(currentLook, 0)
			end
			-- Move the shadow-casting keys along with the camera (one lamp at a time as you walk, held: pickKeys).
			local look = currentLook
			if look and lampVenue == currentVenue and not flashing then
				local info = TweenInfo.new(1, Enum.EasingStyle.Sine)
				for _, light in ipairs(pickKeys(look.keyLights)) do
					local lamp = lamps[light]
					if lamp and light.Parent then
						local key = keys[light] == true
						light.Shadows = key
						TweenService:Create(light, info, {
							Brightness = brightnessOf(lamp, key, look),
						}):Play()
					end
				end
			end
			-- The vote's red creeps in over the phase.
			if not flashing and moodOf(moodName()).creep then
				apply(resolve(), CREEP_BLEND)
			end
		end
	end)
end

return LightingController
