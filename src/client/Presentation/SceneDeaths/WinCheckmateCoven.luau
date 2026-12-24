-- Checkmate told for the Coven (18.9 s; rebuilt 2026-12-24): a dozen red dots sit on their chest; they move one pawn, and the
-- dots walk over to the one who sat opposite.
-- The acting, the cameras and what moves are the shot WinCheckmateCoven (art/scripts/cinema/shots/win_checkmate_coven.py),
-- played on the hotel roof of the cutscene sets (maps/venues/sets/roofrain.py); the dots, their beams, the rain, the volley and
-- the sounds are here. The "victim" of the scene is its star; the one opposite is the match's own Ace (WinCuts.pair).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local Motion = require(script.Parent.Parent.Parent.UI.Core.Motion)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Assets = require(Shared:WaitForChild("Assets"))
local Venues = require(Shared:WaitForChild("Venues"))
local WinCuts = require(Shared:WaitForChild("Cinema"):WaitForChild("WinCuts")) :: any

local SHOT = "WinCheckmateCoven"
-- (as in win_checkmate_coven.py: the table's place, its top, the pawn, the walk off, the king)
local ROOM = Venues.SETS + Vector3.new(1300, 0, 0)
local TOP = 2.71
local PAWN = Vector3.new(0.2, 0, 0.6)
local PAWN_TALL, PAWN_ROUND = 0.56, 0.17
local TAKE, SET = 9.35, 10.05
local GO, EVERY, WALK = 10.98, 0.14, 2.0 -- the dots leave: the first, one after another, how long each is on its way
local HANDS, OFF, HIT, VOLLEY = 14.4, 15.4, 17.78, 18.06
local LASER = Color3.fromRGB(255, 26, 34)
local ROOF_X, ROOF_Y = 33.6, 9.62 -- where the rifles' red lights are: on the roofs either side

-- Each dot: where it sits on the star's chest and on the other one's (in the torso's own space), the way it takes over the
-- board, its rifle's place along the roof. The first is the one that comes over the board; the last goes on up to the brow.
local DOTS = {
	{ sit = { -0.32, 0.3 }, goal = { 0.3, 0.34 }, lane = 0.06, z = -2.4 },
	{ sit = { -0.05, 0.52 }, goal = { -0.42, 0.5 }, lane = -0.22, z = -4 },
	{ sit = { -0.55, 0.06 }, goal = { 0.02, 0.1 }, lane = 0.3, z = 2.3 },
	{ sit = { 0.28, 0.2 }, goal = { 0.56, 0.02 }, lane = -0.05, z = 2 },
	{ sit = { -0.22, -0.12 }, goal = { -0.2, 0.3 }, lane = 0.16, z = -6.5 },
	{ sit = { 0.46, 0.56 }, goal = { 0.12, 0.62 }, lane = -0.34, z = 6 },
	{ sit = { -0.62, 0.62 }, goal = { -0.6, 0.16 }, lane = 0.4, z = 6 },
	{ sit = { 0.08, 0.02 }, goal = { 0.44, 0.7 }, lane = -0.14, z = -7 },
	{ sit = { -0.4, 0.78 }, goal = { -0.08, -0.12 }, lane = 0.24, z = -8.6 },
	{ sit = { 0.62, 0.12 }, goal = { 0.26, -0.08 }, lane = -0.28, z = -1 },
	{ sit = { 0.2, 0.8 }, goal = { -0.34, 0.76 }, lane = 0.1, z = 8.6 },
	{ sit = { -0.12, 0.26 }, goal = { 0, 0.3 }, lane = 0, z = 4, brow = true },
}
local EDGE = -0.44 -- how low on a chest the table's top is
local NEAR, FAR = 1.62, -1.72 -- the table's edges

local function smooth(u: number): number
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end

-- How far along a ray (from, a unit way) a part's box is met, or nil.
local function met(part: BasePart?, from: Vector3, way: Vector3): number?
	if not part then
		return nil
	end
	local o, d = part.CFrame:PointToObjectSpace(from), part.CFrame:VectorToObjectSpace(way)
	local half = part.Size / 2
	local t0, t1 = 0, math.huge
	for _, axis in ipairs({ "X", "Y", "Z" }) do
		local p, v, h = (o :: any)[axis], (d :: any)[axis], (half :: any)[axis]
		if math.abs(v) < 1e-5 then
			if math.abs(p) > h then
				return nil
			end
		else
			local a, b = (-h - p) / v, (h - p) / v
			t0, t1 = math.max(t0, math.min(a, b)), math.min(t1, math.max(a, b))
		end
	end
	return if t0 <= t1 and t0 > 0 then t0 else nil
end

local function build(ctx)
	local over = false
	local quiet = Motion.isReduced()
	local folder = ctx.stage.folder
	table.insert(ctx.cleanups, function()
		over = true
	end)
	local star: Model? = nil
	local foe: Model? = nil

	local function slab(name: string, at: Vector3, size: Vector3): Part
		local part = Instance.new("Part")
		part.Name = name
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.CastShadow = false
		part.Transparency = 1
		part.Size = size
		part.Position = ROOM + at
		part.Parent = folder
		return part
	end

	task.spawn(function()
		ShotPlayer.play(SHOT, {
			at = ctx.zero,
			cast = { victim = ctx.victim, ["agent:1"] = ctx.saluter },
			onActor = function(slot: string, model: Model)
				if slot == "victim" then
					star = model
				elseif slot == "agent:1" then
					foe = model
				end
			end,
			stop = function()
				return over
			end,
		})
	end)

	-- The rain: over the roof but not under the parasol, over the roof beside, its rings on the deck, the parasol's own drips.
	-- (a streak lies along its fall with a squash under 0; over 0 it lies across it)
	local streak, ring = Assets.texture("RainStreak"), Assets.texture("TokyoSplash")
	if streak == "" then
		streak = "rbxasset://textures/particles/smoke_main.dds"
	end
	local function rain(at: Vector3, size: Vector3, fall: number, rate: number)
		local e = Instance.new("ParticleEmitter")
		e.Texture = streak
		e.EmissionDirection = Enum.NormalId.Bottom
		e.Speed = NumberRange.new(74, 78)
		e.Lifetime = NumberRange.new(fall / 76)
		e.Rate = rate * (if quiet then 0.5 else 1)
		e.Size = NumberSequence.new(0.3)
		e.Squash = NumberSequence.new(-9)
		e.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.1, 0.05),
			NumberSequenceKeypoint.new(1, 0.2),
		})
		e.Color = ColorSequence.new(Color3.fromRGB(206, 216, 240))
		e.LightInfluence = 0.12 -- (its own light: the sky behind it is black)
		e.LightEmission = 0.6
		e.Orientation = Enum.ParticleOrientation.VelocityParallel
		e.Shape = Enum.ParticleEmitterShape.Box
		e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
		e.Parent = slab("Rain", at, size)
	end
	local function rings(at: Vector3, size: Vector3, rate: number)
		local e = Instance.new("ParticleEmitter")
		e.Texture = if ring ~= "" then ring else "rbxasset://textures/particles/smoke_main.dds"
		e.EmissionDirection = Enum.NormalId.Top
		e.Speed = NumberRange.new(0.2, 0.4)
		e.Lifetime = NumberRange.new(0.22, 0.34)
		e.Rate = rate * (if quiet then 0.5 else 1)
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.12), NumberSequenceKeypoint.new(1, 0.8) })
		e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) })
		e.Color = ColorSequence.new(Color3.fromRGB(208, 216, 236))
		e.LightInfluence = 0.8
		e.LightEmission = 0.2
		e.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
		e.Shape = Enum.ParticleEmitterShape.Box
		e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
		e.Parent = slab("RainRings", at, size)
	end
	for _, field in ipairs({
		{ 0, -9.6, 32, 10, 380 },
		{ 0, 10.4, 32, 11.4, 400 },
		{ -10.3, 0, 11.4, 9.2, 200 },
		{ 10.3, 0, 11.4, 9.2, 200 },
	}) do
		rain(Vector3.new(field[1], 18, field[2]), Vector3.new(field[3], 1, field[4]), 18, field[5])
		rings(Vector3.new(field[1], 0.1, field[2]), Vector3.new(field[3], 0.05, field[4]), field[5] * 0.35)
	end
	rain(Vector3.new(0, 18, -7), Vector3.new(24, 1, 3), 18, 300) -- (the sheets the cameras look through)
	rain(Vector3.new(0, 18, 7.4), Vector3.new(24, 1, 4), 18, 300)
	rain(Vector3.new(-42, 24, -3), Vector3.new(18, 1, 20), 16, 360)
	for k = 0, 7 do
		local a = k * math.pi / 4
		local e = Instance.new("ParticleEmitter")
		e.Texture = streak
		e.EmissionDirection = Enum.NormalId.Bottom
		e.Speed = NumberRange.new(1, 3)
		e.Acceleration = Vector3.new(0, -60, 0)
		e.Lifetime = NumberRange.new(0.42)
		e.Rate = 16
		e.Size = NumberSequence.new(0.09)
		e.Squash = NumberSequence.new(-3)
		e.Transparency = NumberSequence.new(0.35)
		e.Color = ColorSequence.new(Color3.fromRGB(220, 226, 244))
		e.LightInfluence = 0.6
		e.LightEmission = 0.3
		e.Orientation = Enum.ParticleOrientation.VelocityParallel
		e.Parent = slab("Drips", Vector3.new(4.4 * math.cos(a), 6.15, 4.4 * math.sin(a)), Vector3.new(0.3, 0.05, 0.3))
	end

	-- The dots.
	local function limb(who: Model?, name: string): BasePart?
		local part = who and who:FindFirstChild(name)
		return if part and part:IsA("BasePart") then part else nil
	end
	-- (on a chest, or on the arm that is in front of it)
	local function onChest(who: Model?, x: number, y: number): (Vector3?, Vector3?)
		local torso = limb(who, "Torso")
		if not torso then
			return nil, nil
		end
		local p, out = torso.CFrame:PointToWorldSpace(Vector3.new(x, y, -0.53)), torso.CFrame.LookVector
		local from = p + out * 3
		local far = 3
		for _, name in ipairs({ "Left Arm", "Right Arm" }) do
			local t = met(limb(who, name), from, -out)
			if t and t < far then
				far = t
			end
		end
		return from - out * far, out
	end
	local function onBoard(x: number, z: number): (Vector3, Vector3)
		local up = 0
		local d = (Vector3.new(x, 0, z) - PAWN).Magnitude
		if d < PAWN_ROUND then
			up = PAWN_TALL * math.sqrt(1 - d / PAWN_ROUND)
		end
		return ROOM + Vector3.new(x, TOP + up, z), Vector3.yAxis
	end
	local function onBrow(y: number): (Vector3?, Vector3?)
		local head = limb(foe, "Head")
		if not head then
			return nil, nil
		end
		return head.CFrame:PointToWorldSpace(Vector3.new(0, y, -0.6)), head.CFrame.LookVector
	end
	-- Where dot k is at t.
	local function place(k: number, t: number): (Vector3?, Vector3?)
		local dot = DOTS[k]
		local leaves = GO + EVERY * (k - 1)
		local shake = 0.022
		local jx = shake * (math.sin(t * 5.1 + k * 2.3) + 0.6 * math.sin(t * 11.3 + k))
		local jy = shake * (math.cos(t * 4.3 + k * 1.7) + 0.6 * math.sin(t * 9.7 + k * 3.1))
		if t < leaves then
			local x, y = dot.sit[1], dot.sit[2]
			if k == 1 then
				if t < 0.3 then
					return nil, nil
				elseif t < 1.5 then
					local u = smooth((t - 0.3) / 1.2)
					return onBoard(dot.lane + jx, FAR + 0.5 + (NEAR - FAR - 0.5) * u)
				end
				local u = smooth((t - 1.5) / 0.85)
				return onChest(star, dot.lane + (x - dot.lane) * u + jx, EDGE + (y - EDGE) * u + jy)
			end
			-- (the others slide in from the sides)
			local comes = 2.62 + 0.085 * (k - 2)
			if t < comes then
				return nil, nil
			end
			local u = smooth((t - comes) / 0.42)
			local over_ = 0.16 * math.sin(math.pi * math.clamp((t - comes - 0.3) / 0.35, 0, 1))
			local side = if x < 0 then -1 else 1
			return onChest(
				star,
				side * (0.98 - (0.98 - math.abs(x)) * u - over_ * 0.5) + jx,
				y + 0.5 * (1 - u) * math.cos(k * 2.1) + jy
			)
		end
		local s = smooth((t - leaves) / WALK)
		-- (steps: it goes in little runs)
		s = math.clamp(s + 0.012 * math.sin(s * 40), 0, 1)
		local a, b = 0.2, 0.76
		if s < a then
			local u = s / a
			return onChest(star, dot.sit[1] + (dot.lane - dot.sit[1]) * u, dot.sit[2] + (EDGE - dot.sit[2]) * u)
		elseif s < b then
			local u = (s - a) / (b - a)
			return onBoard(dot.lane + 0.03 * math.sin(u * 14 + k), NEAR + (FAR - NEAR) * u)
		end
		local u = (s - b) / (1 - b)
		if dot.brow then
			local up = smooth((t - leaves - WALK - 0.1) / 0.5)
			if up > 0 then
				return onBrow(-0.5 + 0.78 * up + jy * 0.6)
			end
		end
		-- (the other one faces the other way: their left is the board's other side)
		return onChest(foe, -dot.lane + (dot.goal[1] + dot.lane) * u + jx * u, EDGE + (dot.goal[2] - EDGE) * u + jy * u)
	end

	local seen = {}
	for k, dot in ipairs(DOTS) do
		local side = if k % 2 == 1 then -1 else 1
		local core = slab("Dot", Vector3.zero, Vector3.one * 0.075)
		core.Shape = Enum.PartType.Ball
		core.Material = Enum.Material.Neon
		core.Color = LASER
		local halo = slab("DotHalo", Vector3.zero, Vector3.one * 0.13)
		halo.Shape = Enum.PartType.Ball
		halo.Material = Enum.Material.Neon
		halo.Color = LASER
		local gun = slab("Gun", Vector3.new(side * ROOF_X, ROOF_Y, dot.z), Vector3.one * 0.1)
		local from, to = Instance.new("Attachment"), Instance.new("Attachment")
		from.Parent = gun
		to.Parent = core
		local beam = Instance.new("Beam")
		beam.Attachment0 = from
		beam.Attachment1 = to
		beam.Width0 = 0.025
		beam.Width1 = 0.025
		beam.FaceCamera = true
		beam.Color = ColorSequence.new(LASER)
		beam.LightEmission = 1
		beam.LightInfluence = 0
		beam.Transparency = NumberSequence.new(0.66)
		beam.Enabled = false
		beam.Parent = gun
		seen[k] = { core = core, halo = halo, beam = beam, on = false }
	end
	-- (what they throw back: red on the chin and the shirt)
	local glow = slab("DotGlow", Vector3.zero, Vector3.one * 0.1)
	local lamp = Instance.new("PointLight")
	lamp.Color = LASER
	lamp.Range = 5
	lamp.Brightness = 0
	lamp.Shadows = false
	lamp.Parent = glow
	ctx:during(0, ctx.length + 1, function(t: number)
		local sum, out, count = Vector3.zero, Vector3.zero, 0
		for k, item in ipairs(seen) do
			local at, way = nil, nil
			if t < VOLLEY + 0.05 * k then
				at, way = place(k, t)
			end
			local on = at ~= nil
			if on ~= item.on then
				item.on = on
				item.core.Transparency = if on then 0 else 1
				item.halo.Transparency = if on then 0.72 else 1
				item.beam.Enabled = on
			end
			if at and way then
				item.core.Position = at
				item.halo.Position = at
				sum += at
				out += way
				count += 1
			end
		end
		lamp.Brightness = 0.05 * count
		if count > 0 then
			glow.Position = sum / count + out / count * 0.9
		end
	end)

	-- The volley: what it throws over the deck from both sides.
	if not quiet then
		local flashes = {}
		for _, x in ipairs({ -11, 11 }) do
			local part = slab("Flash", Vector3.new(x, 7, 7), Vector3.one * 0.1)
			local l = Instance.new("PointLight")
			l.Color = Color3.fromRGB(255, 226, 180)
			l.Range = 26
			l.Brightness = 0
			l.Shadows = false
			l.Parent = part
			table.insert(flashes, l)
		end
		for k = 1, #DOTS do
			ctx:at(VOLLEY + 0.05 * (k - 1), function()
				local l = flashes[k % 2 + 1]
				l.Brightness = 3.2
				ctx:tween(l, 0.09, { Brightness = 0 })
			end)
		end
	end

	local function sound(t: number, slot: string, options: { [string]: any }?)
		ctx:at(t, function()
			Sfx.play(slot, options)
		end)
	end
	-- (a long one, faded out at t1)
	local function until_(t0: number, t1: number, slot: string, options: { [string]: any }?, fade: number?)
		ctx:at(t0, function()
			local playing = Sfx.play(slot, options)
			if playing then
				table.insert(ctx.cleanups, function()
					playing:Destroy()
				end)
				ctx:atNow(t1, function()
					ctx:tween(playing, fade or 0.12, { Volume = 0 })
				end)
			end
		end)
	end
	until_(0, ctx.length - 0.4, "roofRain", nil, 0.35)
	until_(0, OFF, "roofPatter", nil, 0.3)
	until_(0, ctx.length - 0.4, "roofDrone", nil, 0.3)
	sound(1.5, "roofBlip", { pitch = 0.9 })
	for k = 2, #DOTS do
		sound(2.62 + 0.085 * (k - 2) + 0.2, "roofBlip", { volume = 0.55, pitch = 0.92 + 0.02 * k })
	end
	sound(3.2, "roofBrush")
	sound(3.52, "roofBrush", { pitch = 1.08, volume = 0.8 })
	sound(5.4, "caseCoat", { volume = 0.6 })
	sound(6.95, "roofBolt")
	sound(7.55, "roofBolt", { pitch = 0.94, volume = 0.6 })
	sound(TAKE - 0.03, "duelTick", { volume = 0.5, pitch = 1.15 })
	sound(SET - 0.03, "duelTick", { pitch = 0.95 })
	sound(SET, "duelBoom", { volume = 0.1 })
	for k = 1, #DOTS do
		sound(GO + EVERY * (k - 1), "roofBlip", { volume = 0.35, pitch = 1.3 - 0.03 * k })
		sound(GO + EVERY * (k - 1) + WALK - 0.15, "roofBlip", { volume = 0.5, pitch = 0.8 + 0.02 * k })
	end
	sound(HANDS, "caseGasp", { volume = 0.45 })
	sound(HANDS + 0.3, "caseCoat", { volume = 0.7 })
	for _, t in ipairs({ 15.55, 15.98, 16.41, 16.8 }) do
		sound(t, "roofStep", { pitch = 0.94 + 0.12 * ((t * 7.3) % 1) })
	end
	sound(HIT - 0.02, "roofKing")
	sound(HIT, "roofStep", { volume = 0.5, pitch = 1.3 })
	for k = 1, #DOTS do
		sound(
			VOLLEY + 0.05 * (k - 1),
			"roofShot",
			{ volume = if k == 1 then 1 else 0.6, pitch = 0.88 + 0.03 * (k * 5 % 9) }
		)
	end
	sound(VOLLEY, "winThunder", { volume = 0.5 })
end

local cut = WinCuts.checkmateCoven
return { length = cut.length, shot = cut.shot, room = true, build = build }
