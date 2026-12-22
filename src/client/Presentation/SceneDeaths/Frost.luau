-- Frozen where they stood (14.4 s, its last 2.4 the name over it, which the case waits for after every scene: SCENE_AFTER; rebuilt 2026-12-22, the owner's mark: redo). They follow somebody's footprints out of the
-- snow, and the footprints are their own; one breath later it is morning, and they are still standing there. The acting,
-- the cameras and the lamps are the shot DeathFrost (art/scripts/cinema/shots/death_frost.py), played here over the
-- scene's own set (maps/venues/scenes/remade.py frost), with the snow, the prints and the two skies.

local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Assets = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Assets"))

local SceneDeaths = require(script.Parent)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local LightingController = require(script.Parent.Parent.Parent.World.LightingController)

local SHOT = "DeathFrost"
-- (as in death_frost.py: where the set stands in its import, when the prints are first seen, when morning comes, the
-- ring's radius, how far apart its prints lie and how far to the side of the way)
local CELL = Vector3.new(7000, 0, 0)
local SEEN, DAWN, NAMED = 4.15, 9.4, 11.6
local RING, STEP, SIDE = 13, 1.2, 0.42

local COLD = Color3.fromRGB(170, 204, 255)

local function ground(ctx)
	if ctx:set() == nil then
		ctx:part({ size = Vector3.new(150, 0.6, 150), at = Vector3.new(0, -0.3, 0), material = Enum.Material.Snow })
	end
	-- the lake under a night's snow (the boots sink a little into it)
	ctx:part({
		size = Vector3.new(160, 0.2, 160),
		at = Vector3.new(0, 0.02, 0),
		color = Color3.fromRGB(226, 234, 246),
		material = Enum.Material.Snow,
		name = "Snowfield",
		cast = false,
	})
	-- the ring of prints: a boot's square pressed in the snow, a low rim pushed up round it
	local prints = {}
	local count = math.floor(2 * math.pi * RING / STEP + 0.5)
	local rng = Random.new(5)
	for k = 0, count - 1 do
		local a = k * STEP / RING
		local side = if k % 2 == 0 then SIDE else -SIDE
		local r = RING + side
		local at = Vector3.new(-RING + r * math.cos(a), 0, r * math.sin(a))
		local yaw = -math.deg(a) + rng:NextNumber(-5, 5)
		for _, piece in ipairs({
			{ Vector3.new(1.34, 0.1, 1.42), 0.105, Color3.fromRGB(236, 242, 251) },
			{ Vector3.new(1.04, 0.1, 1.12), 0.112, Color3.fromRGB(92, 112, 146) },
		}) do
			table.insert(
				prints,
				ctx:part({
					size = piece[1],
					at = at + Vector3.new(0, piece[2], 0),
					rot = Vector3.new(0, yaw, 0),
					color = piece[3],
					material = Enum.Material.Snow,
					name = "Print",
					alpha = 1,
					cast = false,
				})
			)
		end
	end
	ctx:at(SEEN, function()
		for _, part in ipairs(prints) do
			part.Transparency = 0
		end
	end)
end

-- Snow driven across the lens all night, the cold light's glow in it, and a few flakes left over in the morning.
local function weather(ctx)
	local function snow(
		at: Vector3,
		size: Vector3,
		rate: number,
		speed: { number },
		wind: Vector3,
		t0: number,
		t1: number?
	)
		SceneDeaths.emit(ctx, at, size, {
			tex = "Snowflake",
			color = Color3.fromRGB(236, 242, 250),
			size = { { 0, 0.09 }, { 1, 0.07 } },
			alpha = { { 0, 0.1 }, { 0.85, 0.3 }, { 1, 1 } },
			life = { 2.4, 3.6 },
			speed = speed,
			dir = Enum.NormalId.Bottom,
			spread = 14,
			accel = wind,
			rot = { 0, 360 },
			spin = { -60, 60 },
			light = 0.2,
			lit = 0.8,
			rate = rate,
		}, t0, t1)
	end
	snow(Vector3.new(-10, 11, 0), Vector3.new(46, 1, 46), 420, { 6, 10 }, Vector3.new(9, -2, 3), 0, DAWN)
	SceneDeaths.emit(ctx, Vector3.new(-14, 0.8, 0), Vector3.new(4, 1, 44), {
		tex = "VfxSmoke",
		grid = 8,
		startRandom = true,
		color = Color3.fromRGB(190, 210, 240),
		size = { { 0, 2 }, { 1, 6 } },
		alpha = { { 0, 1 }, { 0.3, 0.84 }, { 1, 1 } },
		life = { 2, 3 },
		speed = { 9, 14 },
		dir = Enum.NormalId.Right,
		spread = 8,
		lit = 0.7,
		rate = 14,
	}, 0, DAWN)
	-- the light in the fog behind them (the shot's lamps stand in the same two places)
	for _, glow in ipairs({
		{ Vector3.new(14, 7.5, 39), 0, SEEN },
		{ Vector3.new(4.4, 8, 18), SEEN, DAWN },
	}) do
		SceneDeaths.emit(ctx, glow[1], Vector3.new(0.2, 0.2, 0.2), {
			tex = "VfxGlow",
			color = COLD,
			size = { { 0, 26 }, { 1, 26 } },
			alpha = { { 0, 1 }, { 0.2, 0.62 }, { 0.8, 0.62 }, { 1, 1 } },
			life = { 1, 1 },
			speed = { 0, 0 },
			light = 1,
			lit = 0,
			rate = 4,
		}, glow[2], glow[3])
	end
end

local function build(ctx)
	ground(ctx)
	weather(ctx)
	local over = false
	table.insert(ctx.cleanups, function()
		over = true
	end)
	task.spawn(function()
		ShotPlayer.play(SHOT, {
			at = ctx.zero,
			base = ctx.origin.Position - CELL,
			cast = if ctx.victim then { victim = ctx.victim } else nil,
			stop = function()
				return over
			end,
		})
	end)
	-- (the morning's sky loaded during the night: it came up a second late, over a white lake)
	task.spawn(function()
		local faces = {}
		for _, face in ipairs({ "Bk", "Dn", "Ft", "Lf", "Rt", "Up" }) do
			local id = (Assets :: any).texture("SkySceneMist" .. face)
			if id ~= "" then
				table.insert(faces, id)
			end
		end
		pcall(ContentProvider.PreloadAsync, ContentProvider, faces)
	end)
	ctx:at(DAWN, function()
		LightingController.scene("frostDawn")
	end)
	ctx:at(NAMED, function()
		if ctx.closing then
			table.insert(ctx.cleanups, ctx.closing())
		end
	end)
end

return { length = 14.4, closes = true, build = build }
