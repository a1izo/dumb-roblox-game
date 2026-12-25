-- The Tokyo crowd, drawn on this client. The server only sends where each walker is, five times a
-- second (the MapSync snapshots, Maps/Mechanics/TokyoDistrict); here every walker gets a body cloned
-- from the ones the server built (ReplicatedStorage.LCrowd), glides between snapshots BEHIND seconds
-- late, and walks with the same clips as the players (LocomotionController.adopt). A body is in the
-- way like anyone would be (the Crowd collision group: only characters bump into it) until its walker
-- has been held up long enough to step through whoever blocks it; and on this screen it lets this player through
-- as soon as it would trap them: pressed against it for a moment, or walking into it and getting nowhere (the
-- user's call of 2026-10-27: their collision kept, nobody stuck in them). Nobody in the crowd has a name tag,
-- and nothing here can be clicked, touched or seen by a ray.
-- Fewer are drawn on slower devices: the nearest up to the device's cap (however thick the crowd about the camera is);
-- bodies far off are posed less often, and cast no shadow on phones. A body that comes into the drawn set or leaves it
-- fades over FADE seconds (a walker that goes through a door fades where it stood), and one within GROUND_NEAR studs of
-- the camera looks for the ground under it every frame, so it steps up and down a kerb on time. A body that stands still (at the kerb, at a
-- shop sign, a clerk at a counter) is alive: it breathes, shifts its weight and glances (Anim/Life, the DGLife
-- attribute), and now and then, up to the waist, checks a watch or looks round (an idle clip of its own, picked by its
-- number, one every few seconds while it stands).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Create = require(Shared:WaitForChild("Create"))
local CrowdLooks = require(Shared:WaitForChild("CrowdLooks"))
local MapSync = require(Shared:WaitForChild("MapSync"))
local Net = require(Shared:WaitForChild("Net"))
local Venues = require(Shared:WaitForChild("Venues"))

local LocomotionController = require(script.Parent.Parent.Anim.LocomotionController)
local PoseController = require(script.Parent.Parent.Anim.PoseController)
local Responsive = require(script.Parent.Parent.UI.Core.Responsive)
local Governor = require(script.Parent.Governor)
local Away = require(script.Parent.Away)

local Crowd = {}

local BEHIND = 0.3 -- seconds late the crowd is drawn (the server tests sight lines against the same)
local KEEP = 8 -- snapshots kept
local STALE = 3 -- seconds without a snapshot before the street is cleared
local CAP = { phone = 18, tablet = 26, console = 32, desktop = 40 } -- bodies drawn at most beyond that
local FAR = 70 -- studs from the camera beyond which a body is posed every third frame
local GROUND_EVERY = 0.4 -- seconds between looks at the ground under a body
local GROUND_NEAR = 20 -- studs from the camera within which it is every frame
local FADE = 0.3 -- seconds a body takes to come into the drawn set, or to leave it
local INSIDE = 0.8 -- studs: a body this deep in this player lets them through (nobody gets stuck)
local PRESSED = 2.4 -- studs between the two: pressed against it...
local PRESSED_TIME = 0.35 -- ...this long, it lets this player through
local BLOCKED = 2.9 -- studs: walking into it and getting nowhere this close lets them through at once
local APART = 3.6 -- studs apart again before it is in the way once more
local LEAP = 10 -- studs between two snapshots that no walk covers: the walker was put somewhere new
local FOLDER = "LCrowd"
local LIFE = "DGLife" -- Anim/Life's attribute: how much of a breath, a weight and glances a body is given
local STILL = 0.3 -- studs a second below which a body counts as standing still
local LIVELY_AFTER = 0.5 -- seconds standing before it gets its life
-- small idles, picked by number: the clip and how long it is (a clip that is not told how long runs for ever)
local IDLES =
	{ { "idleWatch", 3.2 }, { "idleLook", 3.4 }, { "idleGlance", 2.2 }, { "idleHand", 2.8 }, { "idleSleeve", 2.6 } }
local IDLE_AFTER = { 2.5, 6 } -- seconds standing before its first idle, and the gap between them
local IDLE_NEAR = 45 -- studs from the camera within which a standing body idles

type Rig = {
	model: Model,
	root: BasePart,
	torso: BasePart?,
	standing: boolean,
	pressedAt: number?, -- since when this player has been pressed against it
	yielding: boolean, -- it lets this player through (until they are APART)
	drawn: boolean,
	passing: boolean,
	ground: number,
	groundAt: number,
	far: boolean,
	parts: { BasePart }, -- everything that is drawn of it, faded as one
	decals: { { decal: Decal, base: number } },
	alpha: number, -- 0 not there, 1 wholly there
	leaving: boolean, -- fading out
	stillFor: number, -- seconds it has stood still
	lively: boolean, -- it has its life (DGLife)
	idleAt: number, -- seconds standing, when its next idle starts
	idles: number, -- how many it has had
	idling: string?, -- the idle clip playing
}

local folder: Folder
local rigs: { [number]: Rig } = {}
local snapshots: { MapSync.Snapshot } = {}
local heardAt = 0
local chosenAt = 0
local wanted: { [number]: boolean } = {} -- which walkers this device draws
local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Include

local function map(): Instance?
	return workspace:FindFirstChild("LGameMap")
end

-- The bodies the server built, in order, once they are all there.
local function bodies(): { Model }?
	local store = ReplicatedStorage:FindFirstChild(FOLDER)
	if not store or store:GetAttribute("Ready") ~= true then
		return nil
	end
	local list = {}
	for _, item in ipairs(store:GetChildren()) do
		if item:IsA("Model") then
			table.insert(list, item)
		end
	end
	table.sort(list, function(a, b)
		return a.Name < b.Name
	end)
	return if #list > 0 then list else nil
end

local function clear()
	for number, rig in pairs(rigs) do
		rig.model:Destroy()
		rigs[number] = nil
	end
	table.clear(snapshots)
	table.clear(wanted)
end

local function build(number: number, standing: boolean): Rig?
	local store = bodies()
	local current = map()
	if not store or not current then
		return nil
	end
	local seed = (current:GetAttribute("CrowdSeed") :: number?) or 0
	local model = store[CrowdLooks.bodyFor(number, seed, standing, #store)]:Clone()
	model.Name = "Walker" .. number
	-- (a clerk at a counter has put their umbrella away)
	local carried = model:FindFirstChild("LUmbrella")
	if standing and carried then
		carried:Destroy()
	end
	local root = model:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		model:Destroy()
		return nil
	end
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	if humanoid then
		-- (No state machine: the body is moved from here, never by physics.)
		pcall(function()
			humanoid.EvaluateStateMachine = false
		end)
	end
	if Responsive.class() == "phone" then
		for _, item in ipairs(model:GetDescendants()) do
			if item:IsA("BasePart") then
				item.CastShadow = false
			end
		end
	end
	local torso = model:FindFirstChild("Torso")
	if torso and torso:IsA("BasePart") then
		torso.CollisionGroup = "Crowd"
		torso.CanCollide = true
	end
	model.PrimaryPart = root
	local parts, decals = {}, {}
	for _, item in ipairs(model:GetDescendants()) do
		if item:IsA("BasePart") then
			table.insert(parts, item)
		elseif item:IsA("Decal") then
			table.insert(decals, { decal = item, base = item.Transparency })
		end
	end
	return {
		model = model,
		root = root,
		torso = if torso and torso:IsA("BasePart") then torso else nil,
		standing = standing,
		pressedAt = nil,
		yielding = false,
		drawn = false,
		passing = false,
		ground = Venues.MAP.Y,
		groundAt = 0,
		far = false,
		parts = parts,
		decals = decals,
		alpha = 0,
		leaving = false,
		stillFor = 0,
		lively = false,
		idleAt = IDLE_AFTER[1] + (number % 5) * 0.6,
		idles = 0,
		idling = nil,
	}
end

local function setDrawn(rig: Rig, drawn: boolean)
	if rig.drawn == drawn then
		return
	end
	rig.drawn = drawn
	rig.model.Parent = if drawn then folder else nil
	rig.leaving = false
	if drawn then
		rig.alpha = 0
		for _, part in ipairs(rig.parts) do
			part.LocalTransparencyModifier = 1
		end
		for _, item in ipairs(rig.decals) do
			item.decal.Transparency = 1
		end
		LocomotionController.adopt(rig.model)
		rig.far = false
		-- (one with an umbrella holds it up in its right fist, the walk going on beneath: Looks seats the grip there)
		if rig.model:FindFirstChild("LUmbrella") then
			PoseController.play(rig.model, "umbrellaHold", { fadeIn = 0 })
		end
	end
end

local function setPassing(rig: Rig, passing: boolean)
	if rig.passing ~= passing then
		rig.passing = passing
		if rig.torso then
			rig.torso.CollisionGroup = if passing then "CrowdPass" else "Crowd"
		end
	end
end

-- The ground under a spot of the street (the map's solid parts), looked up now and then.
local function groundUnder(rig: Rig, x: number, z: number, now: number, near: boolean): number
	if near or now - rig.groundAt >= GROUND_EVERY then
		rig.groundAt = now + math.random() * 0.1
		local current = map()
		local scene = if current then current:FindFirstChild("Scene") else nil
		local solids = if scene then scene:FindFirstChild("Solids") else nil
		if solids then
			rayParams.FilterDescendantsInstances = { solids }
			local hit = workspace:Raycast(Vector3.new(x, Venues.MAP.Y + 4, z), Vector3.new(0, -8, 0), rayParams)
			rig.ground = if hit then hit.Position.Y else Venues.MAP.Y
		end
	end
	return rig.ground
end

-- Which walkers to draw: all of them near the camera, the nearest of the rest up to the cap.
local function choose(walkers: { MapSync.Walker }, camera: Vector3)
	table.clear(wanted)
	local most = CAP[Responsive.class()] or CAP.desktop
	if Governor.low("crowd") then
		most = math.floor(most / 2)
	end
	local list = {}
	for number, walker in ipairs(walkers) do
		if walker.shown then
			local distance = (Vector3.new(walker.x, 0, walker.z) + Venues.MAP - camera).Magnitude
			table.insert(list, { number = number, distance = distance })
		end
	end
	table.sort(list, function(a, b)
		return a.distance < b.distance
	end)
	for index = 1, math.min(most, #list) do
		wanted[list[index].number] = true
	end
end

local function onSnapshot(data)
	local snapshot = MapSync.decode(data)
	if not snapshot then
		return
	end
	heardAt = os.clock()
	if #snapshot.walkers == 0 then
		-- Nobody about (the round is over, or the map is going).
		for _, rig in pairs(rigs) do
			setDrawn(rig, false)
		end
		table.clear(snapshots)
		return
	end
	local newest = snapshots[#snapshots]
	if newest and snapshot.time <= newest.time then
		if newest.time - snapshot.time < 10 then
			return -- an old one arriving late
		end
		table.clear(snapshots) -- a new match's clock
	end
	table.insert(snapshots, snapshot)
	while #snapshots > KEEP do
		table.remove(snapshots, 1)
	end
end

local moved: { BasePart } = {}
local places: { CFrame } = {}

-- A body that is no longer wanted fades where it stands, then leaves.
local function retire(rig: Rig)
	if rig.drawn then
		rig.leaving = true
	end
end

-- One step of a fade: in while it is wanted, out once it is retired.
local function fade(rig: Rig, dt: number)
	if not rig.drawn then
		return
	end
	local goal = if rig.leaving then 0 else 1
	if rig.alpha == goal then
		return
	end
	rig.alpha = if goal == 1 then math.min(1, rig.alpha + dt / FADE) else math.max(0, rig.alpha - dt / FADE)
	for _, part in ipairs(rig.parts) do
		part.LocalTransparencyModifier = 1 - rig.alpha
	end
	for _, item in ipairs(rig.decals) do
		item.decal.Transparency = item.base + (1 - item.base) * (1 - rig.alpha)
	end
	if rig.alpha == 0 and rig.leaving then
		setDrawn(rig, false)
	end
end

-- A body that stands still gets its life and now and then a small idle; one that moves loses them. Whatever goes
-- wrong here (a clip missing, a body not yet bound) must never stop the crowd being drawn, so it is all protected.
local function liven(number: number, rig: Rig, speed: number, standing: boolean, dt: number, nearCamera: boolean)
	rig.stillFor = if speed < STILL or standing then rig.stillFor + dt else 0
	local lively = rig.stillFor > LIVELY_AFTER and nearCamera
	if lively ~= rig.lively then
		rig.lively = lively
		pcall(function()
			rig.model:SetAttribute(LIFE, if lively then 1 else 0)
		end)
	end
	if rig.idling and rig.stillFor == 0 then
		local id = rig.idling
		rig.idling = nil
		pcall(PoseController.stop, rig.model, id, 0.25)
	end
	if lively and rig.stillFor >= rig.idleAt and not rig.model:FindFirstChild("LUmbrella") then
		local id, length = IDLES[(number + rig.idles) % #IDLES + 1][1], IDLES[(number + rig.idles) % #IDLES + 1][2]
		rig.idles += 1
		rig.idleAt = rig.stillFor
			+ length
			+ IDLE_AFTER[1]
			+ ((number * 7 + rig.idles * 3) % 10) / 10 * (IDLE_AFTER[2] - IDLE_AFTER[1])
		local ok, handle = pcall(
			PoseController.play,
			rig.model,
			id,
			{ mask = "upper", emote = true, fadeIn = 0.35, fadeOut = 0.4, duration = length }
		)
		rig.idling = if ok and handle then id else nil
	end
end

local parked = false

local function draw(dt: number)
	local current = map()
	local started = if current then current:GetAttribute("SyncEpoch") else nil
	if not current or type(started) ~= "number" then
		if next(rigs) ~= nil then
			clear()
		end
		return
	end
	-- (2026-11-15) a cutscene far off: nobody in the street is in sight, so none is posed or moved until the camera
	-- comes back (the bodies are hidden once, not rebuilt: they come back where the snapshots have them)
	if Away.now() then
		if not parked then
			parked = true
			for _, rig in pairs(rigs) do
				setDrawn(rig, false)
			end
		end
		return
	end
	parked = false
	local clock = os.clock()
	if #snapshots == 0 or clock - heardAt > STALE then
		for _, rig in pairs(rigs) do
			setDrawn(rig, false)
		end
		return
	end
	-- The two snapshots around the moment being drawn.
	local t = workspace:GetServerTimeNow() - started - BEHIND
	local a, b = snapshots[1], nil
	for index, snapshot in ipairs(snapshots) do
		if snapshot.time <= t then
			a, b = snapshot, snapshots[index + 1]
		end
	end
	local w = if b and b.time > a.time then math.clamp((t - a.time) / (b.time - a.time), 0, 1) else 0
	local camera = workspace.CurrentCamera
	local eye = if camera then camera.CFrame.Position else Venues.MAP
	if clock - chosenAt > 0.5 then
		chosenAt = clock
		choose(a.walkers, eye)
	end
	local character = Players.LocalPlayer.Character
	local own = if character then character:FindFirstChild("HumanoidRootPart") else nil
	-- (this player pushing to move and getting nowhere)
	local body = if character then character:FindFirstChildOfClass("Humanoid") else nil
	local stuck = body ~= nil
		and own ~= nil
		and own:IsA("BasePart")
		and body.MoveDirection.Magnitude > 0.5
		and Vector3.new(own.AssemblyLinearVelocity.X, 0, own.AssemblyLinearVelocity.Z).Magnitude < 2
	table.clear(moved)
	table.clear(places)
	for number, walker in ipairs(a.walkers) do
		local rig = rigs[number]
		if not walker.shown or not wanted[number] then
			if rig then
				retire(rig)
			end
			continue
		end
		if rig and rig.standing ~= walker.standing then
			rig.model:Destroy()
			rig = nil
		end
		if not rig then
			rig = build(number, walker.standing)
			if not rig then
				continue -- (the bodies are not built yet)
			end
			rigs[number] = rig
		end
		local known = rig :: Rig
		local x, z, heading, speed = walker.x, walker.z, walker.heading, 0
		local after = if b then b.walkers[number] else nil
		-- (A walker that is suddenly somewhere else, a fresh crowd at the start of a round, is
		-- shown there at once: nobody slides across the street.)
		local stride = if after then math.sqrt((after.x - walker.x) ^ 2 + (after.z - walker.z) ^ 2) else 0
		if after and after.shown and stride <= LEAP then
			x += (after.x - x) * w
			z += (after.z - z) * w
			heading += MapSync.turnBetween(heading, after.heading) * w
			speed = stride / math.max(b.time - a.time, 0.05)
		end
		local at = Vector3.new(x + Venues.MAP.X, 0, z + Venues.MAP.Z)
		local fromEye = (at - eye).Magnitude
		local ground = groundUnder(known, at.X, at.Z, clock, fromEye < GROUND_NEAR)
		known.leaving = false
		setDrawn(known, true)
		LocomotionController.setSpeed(known.model, if walker.standing then 0 else speed)
		liven(number, known, speed, walker.standing, dt, fromEye < IDLE_NEAR)
		-- Stepping through someone, already inside this player, or about to trap them: no bump.
		local gap = if own ~= nil and own:IsA("BasePart")
			then (Vector3.new(own.Position.X, 0, own.Position.Z) - at).Magnitude
			else math.huge
		if gap >= APART then
			known.pressedAt = nil
			known.yielding = false
		elseif not known.yielding then
			if gap < PRESSED then
				known.pressedAt = known.pressedAt or clock
				known.yielding = clock - known.pressedAt >= PRESSED_TIME
			else
				known.pressedAt = nil
			end
			-- (walking into it and getting nowhere: through at once)
			if gap < BLOCKED and stuck then
				known.yielding = true
			end
		end
		setPassing(known, walker.passing or gap < INSIDE or known.yielding)
		local far = fromEye > FAR
		if far ~= known.far then
			known.far = far
			PoseController.setEvery(known.model, if far then 3 else 1)
		end
		table.insert(moved, known.root)
		-- (An R6 root is 3 studs above the soles.)
		table.insert(places, CFrame.new(at.X, ground + 3, at.Z) * CFrame.Angles(0, heading, 0))
	end
	-- Walkers the newest snapshots no longer list.
	for number, rig in pairs(rigs) do
		if number > #a.walkers then
			setDrawn(rig, false)
		end
	end
	if #moved > 0 then
		workspace:BulkMoveTo(moved, places, Enum.BulkMoveMode.FireCFrameChanged)
	end
	for _, rig in pairs(rigs) do
		fade(rig, dt)
	end
end

function Crowd.init()
	Away.setMap(Venues.MAP)
	folder = Create("Folder", { Name = "DeathsGambitCrowd", Parent = workspace }) :: Folder
	Net.unreliable("MapSync").OnClientEvent:Connect(onSnapshot)
	-- A new map starts with an empty street.
	workspace.ChildRemoved:Connect(function(child)
		if child.Name == "LGameMap" then
			clear()
		end
	end)
	RunService.PreSimulation:Connect(draw)
end

-- How many people of the crowd are drawn within `reach` studs of a place (their murmur follows it, Audio/Moments).
function Crowd.near(at: Vector3, reach: number): number
	local near = 0
	for _, rig in pairs(rigs) do
		if rig.drawn and (rig.root.Position - at).Magnitude <= reach then
			near += 1
		end
	end
	return near
end

-- For the debug panel: how many bodies are out.
function Crowd.count(): number
	local drawn = 0
	for _, rig in pairs(rigs) do
		if rig.drawn then
			drawn += 1
		end
	end
	return drawn
end

return Crowd
