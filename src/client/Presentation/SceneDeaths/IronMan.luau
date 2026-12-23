-- and I.. am.. (18.2 s, its last 2.35 the name over it; rebuilt 2026-12-23, the owner's mark of 2026-12-22: redo). The
-- warlord snaps his fingers and nothing happens: the six stones are on the other hand.
-- The acting, the cameras and the lamps are the shot DeathSnap (art/scripts/cinema/shots/death_snap.py), played on the
-- battlefield of the scene deaths' sets (maps/venues/scenes/ironman.py). The stones, the light they throw, the army and the
-- ash it turns to, the burnt arm, the light in the chest and the sounds are here. Reference: art/refs/cinema/DeathSnap.toml.

local ContentProvider = game:GetService("ContentProvider")

local Cast = require(script.Parent.Cast)
local Cinema = require(script.Parent.Parent.Cinema)
local ModelLibrary = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("ModelLibrary"))
local Motion = require(script.Parent.Parent.Parent.UI.Core.Motion)
local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Stage = require(script.Parent.Parent.Stage)
local Vfx = require(script.Parent.Parent.Vfx)

local SHOT = "DeathSnap"
-- (as in death_snap.py: where the set stands in its import, and the moments)
local CELL = Vector3.new(4000, 0, 0)
local SNAP1, GLOW, LIT, SNAP2 = 3.12, 5.1, 6.15, 9.62
local AFTER, KNEE, SIT, DARK, NAMED = 9.9, 11.95, 13.9, 15.6, 15.8
local EACH = 0.24 -- between two stones
local LORD_GOES = 12.95

local STONES = {
	Color3.fromRGB(168, 84, 255),
	Color3.fromRGB(64, 140, 255),
	Color3.fromRGB(255, 48, 58),
	Color3.fromRGB(255, 146, 34),
	Color3.fromRGB(70, 236, 112),
	Color3.fromRGB(255, 222, 74),
}
-- (props_tokens.py HAND_STONES, in the arm's own frame)
local SOCKETS = {
	Vector3.new(0.39, -1.12, 0.5),
	Vector3.new(0.2, -1.16, 0.53),
	Vector3.new(0, -1.17, 0.54),
	Vector3.new(-0.2, -1.16, 0.53),
	Vector3.new(-0.39, -1.12, 0.5),
	Vector3.new(0, -0.78, 0.65),
}
local CORE_ON, CORE_OFF = Color3.fromRGB(190, 234, 255), Color3.fromRGB(26, 30, 36)
local WHITE = Color3.new(1, 1, 1)
local EMBER = Color3.fromRGB(255, 122, 44)
local ASH = Color3.fromRGB(92, 82, 76)
local WIND = Vector3.new(5.5, 1.6, 1.4)

-- A body that turns to ash: each piece chars, breaks up into flakes and goes off on the wind, the head and the hands first.
local function toAsh(ctx, model: Model, seconds: number, flakes: number)
	local pieces: { BasePart } = {}
	for _, item in ipairs(model:GetDescendants()) do
		if item:IsA("BasePart") and item.Name ~= "HumanoidRootPart" and item.Transparency < 1 then
			table.insert(pieces, item)
		end
	end
	local top, low = -math.huge, math.huge
	for _, p in ipairs(pieces) do
		top, low = math.max(top, p.Position.Y), math.min(low, p.Position.Y)
	end
	for _, p in ipairs(pieces) do
		local share = (top - p.Position.Y) / math.max(0.1, top - low)
		task.delay(seconds * 0.7 * math.clamp(share + math.random() * 0.2 - 0.1, 0, 1), function()
			if not p.Parent then
				return
			end
			local small = p.Size.Magnitude < 1.2
			local cloud = Vfx.Emit.make(p, {
				tex = "VfxChunk",
				grid = 2,
				fps = 0,
				startRandom = true,
				color = { { 0, Color3.fromRGB(46, 38, 34) }, { 0.3, ASH }, { 1, Color3.fromRGB(150, 138, 128) } },
				size = { { 0, 0.16 }, { 0.3, 0.24 }, { 1, 0.04 } },
				life = { 1, 2.2 },
				speed = { 0.2, 1.6 },
				spread = 180,
				accel = WIND,
				drag = 0.6,
				rot = { 0, 360 },
				spin = { -220, 220 },
				light = 0,
				lit = 1,
				rate = 0,
			})
			cloud:Emit(if small then math.ceil(flakes * 0.3) else flakes)
			local sparks = Vfx.Emit.make(p, {
				tex = "VfxEmber",
				color = { { 0, Color3.fromRGB(255, 190, 110) }, { 1, EMBER } },
				size = { { 0, 0.1 }, { 1, 0 } },
				life = { 0.4, 1.1 },
				speed = { 0.2, 1.4 },
				spread = 180,
				accel = WIND,
				light = 1,
				bright = 1.8,
				rate = 0,
			})
			sparks:Emit(math.ceil(flakes * 0.3))
			for _, item in ipairs(p:GetChildren()) do
				if item:IsA("Decal") then
					ctx:tween(item, 0.25, { Transparency = 1 })
				end
			end
			p.CastShadow = false
			ctx:tween(p, 0.4, { Transparency = 1, Color = Color3.fromRGB(40, 34, 30) })
		end)
	end
end

local function build(ctx)
	-- (the gloves' pictures are asked for while the book is still being written in, or the first of them comes up bare)
	task.spawn(function()
		local gloves = {}
		for _, key in ipairs({ "WarGlove", "WarGloveDone", "SnapGlove", "SnapGloveDone", "SnapGloveBurnt" }) do
			local glove = ModelLibrary.get(key)
			if glove then
				table.insert(gloves, glove)
			end
		end
		-- (a picture is only fetched in full for something in the view: a set of them lies under the ground he stands on)
		local pictures: { any } = {}
		for k, glove in ipairs(gloves) do
			for _, piece in ipairs(glove:GetDescendants()) do
				if piece:IsA("BasePart") then
					piece.Anchored = true
					piece.CanCollide, piece.CanQuery, piece.CanTouch = false, false, false
				end
				if piece:IsA("MeshPart") and piece.TextureID ~= "" then
					table.insert(pictures, piece.TextureID)
				end
			end
			glove:PivotTo(ctx:frame(CFrame.new(k * 2 - 6, -4, -8)))
			glove.Parent = ctx.stage.folder
		end
		pcall(ContentProvider.PreloadAsync, ContentProvider, pictures)
	end)
	if ctx:set() == nil then
		-- (the import that holds the battlefield is missing: bare ground and a wall)
		ctx:part({
			size = Vector3.new(200, 1, 200),
			at = Vector3.new(0, -0.5, -20),
			color = Color3.fromRGB(70, 58, 48),
			material = Enum.Material.Mud,
		})
		ctx:part({
			size = Vector3.new(9, 6, 1),
			at = Vector3.new(0.5, 3, 3),
			color = Color3.fromRGB(104, 96, 88),
			material = Enum.Material.Concrete,
		})
	end

	local bodies: { [string]: Model } = {}
	local over = false
	table.insert(ctx.cleanups, function()
		over = true
	end)
	local function limb(slot: string, name: string): BasePart?
		local body = bodies[slot]
		return if body then ctx:limb(body, name) else nil
	end
	local function sound(t: number, slot: string, options: { [string]: any }?)
		ctx:at(t, function()
			Sfx.play(slot, options)
		end)
	end
	local function loop(t0: number, t1: number, slot: string, options: { [string]: any })
		options.looped = true
		ctx:at(t0, function()
			local playing = Sfx.play(slot, options)
			if playing then
				table.insert(ctx.cleanups, function()
					playing:Destroy()
				end)
				ctx:atNow(t1, function()
					playing:Destroy()
				end)
			end
		end)
	end

	-- The army: rows of them in the smoke, each from its own moment of the stance.
	local army: { Model } = {}
	for k = 1, 15 do
		local row = (k - 1) // 5
		local at = Vector3.new(-11 + ((k - 1) % 5) * 5.4 + (row % 2) * 2.4, 0, -12.5 - row * 4.2)
		local one =
			ctx:actor("cast:army", CFrame.lookAt(at, Vector3.new(0, 0, 4)), "sceneIronSoldier", -((k * 2.3) % 18))
		if one then
			ctx:wear(one, "spear")
			ctx:wear(one, "soldierHelmet")
			for _, item in ipairs(one:GetDescendants()) do
				if item:IsA("Decal") then
					item:Destroy() -- (nobody in that army is smiling)
				end
			end
			table.insert(army, one)
		end
	end

	-- The stones and the light in the chest, on whoever has them.
	local stones: { { part: BasePart, light: PointLight } } = {}
	local chest: { BasePart } = {}
	local chestLight: PointLight? = nil
	local chestBloom: ParticleEmitter? = nil
	local function equip(body: Model)
		for i, at in ipairs(SOCKETS) do
			local big = i == 6
			local gem = ctx:attach(body, "Right Arm", {
				size = if big then Vector3.new(0.3, 0.3, 0.16) else Vector3.new(0.16, 0.16, 0.12),
				at = at,
				color = Color3.fromRGB(18, 16, 16),
				shape = "Ball",
				glow = false,
				cast = false,
				name = "Stone",
			})
			if gem then
				local mesh = Instance.new("SpecialMesh")
				mesh.MeshType = Enum.MeshType.Sphere
				mesh.Parent = gem
				local light = Instance.new("PointLight")
				light.Color = STONES[i]
				light.Range = if big then 9 else 6
				light.Brightness = 0
				light.Shadows = false
				light.Parent = gem
				gem.Transparency = 1
				stones[i] = { part = gem, light = light }
			end
		end
		local reactor = ctx:wear(body, "arcReactor")
		for _, piece in ipairs(if reactor then reactor:GetDescendants() else {}) do
			if piece:IsA("MeshPart") and string.find(piece.Name, "_Light", 1, true) then
				piece.Material = Enum.Material.Neon
				piece.TextureID = ""
				piece.Color = CORE_ON
				piece.CastShadow = false
				table.insert(chest, piece)
			end
		end
		-- (2026-11-14, the owner: "make the core heart visible")
		local core = ctx:attach(body, "Torso", {
			size = Vector3.new(0.26, 0.26, 0.26),
			at = Vector3.new(0, 0.33, -0.6),
			color = CORE_ON,
			glow = true,
			shape = "Ball",
			name = "ReactorCore",
		})
		if core then
			table.insert(chest, core)
			chestBloom = Vfx.Emit.make(core, {
				tex = "VfxGlow",
				color = CORE_ON,
				size = { { 0, 0.9 }, { 1, 1.1 } },
				alpha = { { 0, 0.72 }, { 1, 1 } },
				life = 0.7,
				speed = 0.01,
				light = 1,
				bright = 1.2,
				rate = 5,
				z = 0.8,
			})
			local light = Instance.new("PointLight")
			light.Color = CORE_ON
			light.Range = 7
			light.Brightness = 1.6
			light.Shadows = false
			light.Parent = core
			chestLight = light
		end
	end

	task.spawn(function()
		ShotPlayer.play(SHOT, {
			at = ctx.zero,
			base = ctx.origin.Position - CELL,
			cast = if ctx.victim then { victim = ctx.victim } else nil,
			models = { warlord = Cast.get("warlord") or Stage.figure() },
			onActor = function(slot: string, model: Model)
				bodies[slot] = model
				if slot == "victim" then
					equip(model)
				end
			end,
			stop = function()
				return over
			end,
		})
	end)

	-- Smoke and ash over the field, all of it going the same way.
	local function air(at: Vector3, size: Vector3, spec: { [string]: any }): ParticleEmitter
		local box = ctx:part({ size = size, at = at, alpha = 1, cast = false })
		return Vfx.Emit.make(box, spec)
	end
	local smoke = air(Vector3.new(0, 1, -24), Vector3.new(46, 2, 10), {
		tex = "VfxSmoke",
		grid = 8,
		startRandom = true,
		color = Color3.fromRGB(84, 66, 58),
		size = { { 0, 6 }, { 1, 15 } },
		alpha = { { 0, 1 }, { 0.25, 0.72 }, { 1, 1 } },
		life = { 5, 8 },
		speed = { 0.6, 1.6 },
		spread = 25,
		accel = Vector3.new(0.5, 0, 0),
		rot = { 0, 360 },
		spin = { -8, 8 },
		light = 0,
		lit = 0.8,
		rate = 5,
	})
	smoke:Emit(16)
	air(Vector3.new(0, 7, -5), Vector3.new(30, 12, 20), {
		tex = "VfxEmber",
		color = EMBER,
		size = { { 0, 0.05 }, { 0.5, 0.08 }, { 1, 0 } },
		life = { 2, 4 },
		speed = { 0.3, 1.2 },
		spread = 180,
		accel = Vector3.new(1.4, 0.3, 0.2),
		light = 1,
		bright = 1.4,
		rate = 16,
	})
	loop(0, SNAP2, "warWind", { volume = 0.9 })
	loop(AFTER + 0.4, ctx.length, "warWind", { volume = 0.7, pitch = 0.86 })

	-- He has it in his hand. He thinks.
	sound(0.5, "armourMove", { volume = 0.8, pitch = 0.85 })
	sound(1.3, "armourMove", { volume = 0.6, pitch = 0.75 })
	sound(SNAP1, "fingerSnap", { volume = 1, pitch = 0.8 })
	sound(3.86, "armourMove", { volume = 0.5, pitch = 0.95 })
	-- Six colours over his face, from somewhere below him.
	ctx:at(GLOW, function()
		local box =
			ctx:part({ size = Vector3.new(0.2, 0.2, 0.2), at = Vector3.new(1.0, 4.6, -3.2), alpha = 1, cast = false })
		local light = Instance.new("PointLight")
		light.Range = 9
		light.Shadows = false
		light.Brightness = 0
		light.Parent = box
		ctx:during(GLOW, 5.7, function(t)
			local k = math.clamp((t - GLOW) / 0.6, 0, 0.999)
			light.Color = STONES[math.floor(k * 6) + 1]
			light.Brightness = 5 * math.min(1, k * 4)
		end)
		ctx:atNow(5.7, function()
			box:Destroy()
		end)
	end)
	sound(GLOW, "stoneRing", { volume = 0.5 })

	-- One stone, then the next. Each is a blow: a flash, a streak down the arm, a bolt that bites the shoulder.
	local function bolt(from: Vector3, to: Vector3, color: Color3, seconds: number, width: number)
		Vfx.Beams.bolt(from, to, seconds, { color = color, width = width, bright = 2.4, pieces = 7 })
	end
	for i = 1, 6 do
		ctx:at(LIT + (i - 1) * EACH, function()
			local gem = stones[i]
			if not gem then
				return
			end
			gem.part.Transparency = 0
			gem.part.Color = STONES[i]
			gem.part.Material = Enum.Material.Neon
			gem.light.Brightness = 7
			ctx:tween(gem.light, 0.5, { Brightness = 0.7 })
			Vfx.Emit.burst(gem.part.Position, {
				tex = "VfxFlare",
				color = STONES[i],
				size = { { 0, 0.3 }, { 0.2, 1.7 }, { 1, 0 } },
				life = 0.3,
				rot = { 0, 360 },
				bright = 2.2,
				z = 0.6,
			}, 1)
			local arm = limb("victim", "Right Arm")
			local torso = limb("victim", "Torso")
			if arm and torso then
				bolt(gem.part.Position, (arm.CFrame * CFrame.new(0.3, 0.9, 0.55)).Position, STONES[i], 0.18, 0.09)
				bolt(
					(arm.CFrame * CFrame.new(-0.3, 0.9, 0.55)).Position,
					(torso.CFrame * CFrame.new(0, 0.33, -0.6)).Position,
					STONES[i],
					0.2,
					0.07
				)
			end
			Sfx.play("stoneIn", { volume = 0.7 + i * 0.06, pitch = 0.8 + i * 0.07 })
		end)
	end
	loop(LIT + 0.3, SNAP2, "stoneHum", { volume = 0.7 })
	-- All of them at once is more than an arm can hold: it crawls over the arm, the dust runs toward it, stones leave the floor.
	local nextBolt = 0
	ctx:during(LIT + 6 * EACH, SNAP2, function(t)
		if t < nextBolt then
			return
		end
		local close = (t - LIT) / (SNAP2 - LIT)
		nextBolt = t + 0.14 - 0.08 * close
		local arm = limb("victim", "Right Arm")
		if arm then
			local color = STONES[math.random(1, 6)]
			local side = if math.random() < 0.5 then 0.6 else -0.6
			local a = arm.CFrame * CFrame.new(math.random() - 0.5, -0.9, 0.62)
			local b = arm.CFrame * CFrame.new(side, 0.9 + math.random() * 0.5, 0.4 - math.random())
			bolt(a.Position, b.Position, color, 0.12, 0.05 + 0.05 * close)
		end
	end)
	ctx:at(LIT + 5 * EACH, function()
		local rise = air(Vector3.new(0.4, 0.2, -0.6), Vector3.new(8, 0.2, 5), {
			tex = "VfxChunk",
			grid = 2,
			fps = 0,
			startRandom = true,
			color = Color3.fromRGB(70, 60, 54),
			size = { { 0, 0.05 }, { 0.2, 0.16 }, { 1, 0.1 } },
			life = { 0.9, 1.6 },
			speed = { 1, 3 },
			spread = 12,
			accel = Vector3.new(0, 3, 0),
			rot = { 0, 360 },
			spin = { -90, 90 },
			light = 0,
			lit = 1,
			rate = 40,
		})
		ctx:atNow(SNAP2, function()
			rise.TimeScale = 0 -- (it all hangs where it is)
			ctx:atNow(AFTER, function()
				rise:Clear()
				rise.Enabled = false
			end)
		end)
	end)
	ctx:during(LIT, SNAP2, function(t)
		local all = math.clamp((t - LIT - 6 * EACH) / 1.5, 0, 1)
		for _, gem in ipairs(stones) do
			if all > 0 and gem.light then
				gem.light.Brightness = 0.7 + 0.5 * all + 0.3 * math.sin(t * 23)
			end
		end
	end)

	-- The snap. One small dry sound, no air in the room, white; then it arrives.
	sound(SNAP2, "fingerSnap", { volume = 2, pitch = 0.92 })
	ctx:at(SNAP2 + 0.05, function()
		Cinema.flash(WHITE, 1, 1.15)
		local hand = limb("victim", "Right Arm")
		if hand then
			Vfx.Light.flash((hand.CFrame * CFrame.new(0, -1.2, 0)).Position, WHITE, 60, 8, 0.8)
		end
	end)
	sound(AFTER, "snapWave", { volume = 1.2, pitch = 0.8 })
	ctx:at(AFTER, function()
		Vfx.Screen.shake(1.6, 0.8)
		-- (the arm and the stones have given all they had)
		for i, gem in ipairs(stones) do
			gem.light.Brightness = 0
			gem.part.Material = Enum.Material.Slate
			gem.part.Color = STONES[i]:Lerp(Color3.fromRGB(14, 12, 12), 0.86)
		end
		if not Motion.isReduced() then
			for i, color in ipairs({ WHITE, STONES[4], STONES[1] }) do
				task.delay(0.07 * (i - 1), function()
					Vfx.Beams.wave(CFrame.new(ctx:world(Vector3.new(0.5, 0.4, -1))), 1, 46, 1.3, {
						tex = "VfxRingBand",
						color = color,
						width = 0.8,
						light = 0.8,
						bright = 1.3,
					})
				end)
			end
		end
		local arm = limb("victim", "Right Arm")
		if arm then
			for _, spec in ipairs({
				{
					tex = "VfxSmoke",
					grid = 8,
					startRandom = true,
					color = Color3.fromRGB(96, 90, 86),
					size = { { 0, 0.4 }, { 1, 1.7 } },
					alpha = { { 0, 0.7 }, { 1, 1 } },
					life = { 1.2, 2 },
					speed = { 0.4, 1 },
					accel = Vector3.new(0.8, 1.6, 0.2),
					rot = { 0, 360 },
					light = 0,
					lit = 1,
					rate = 9,
				},
				{
					tex = "VfxEmber",
					color = EMBER,
					size = { { 0, 0.08 }, { 1, 0 } },
					life = { 0.5, 1.2 },
					speed = { 0.3, 1.2 },
					spread = 70,
					accel = Vector3.new(0.8, 1.6, 0),
					light = 1,
					bright = 1.7,
					rate = 12,
				},
			}) do
				local emitter = Vfx.Emit.make(arm, spec)
				ctx:atNow(DARK, function()
					emitter.Rate = emitter.Rate * 0.4
				end)
			end
		end
	end)

	-- The army goes, the furthest first.
	for k = #army, 1, -1 do
		ctx:at(AFTER + 0.35 + (#army - k) * 0.11, function()
			toAsh(ctx, army[k], 1.1, 16)
		end)
	end
	loop(AFTER + 0.3, LORD_GOES + 1.3, "ashFall", { volume = 0.8 })
	sound(AFTER + 0.8, "ashRush", { volume = 0.9, pitch = 0.8 })
	sound(AFTER + 1.7, "ashRush", { volume = 0.7, pitch = 0.95 })
	sound(KNEE, "bodyFall", { volume = 1, pitch = 0.7 })
	sound(KNEE + 0.05, "armourMove", { volume = 1, pitch = 0.7 })
	ctx:at(LORD_GOES, function()
		local lord = bodies.warlord
		if lord then
			toAsh(ctx, lord, 0.85, 60)
		end
		Sfx.play("ashRush", { volume = 1, pitch = 0.7 })
	end)

	-- What is left of all of them comes down on the one who did it, like snow.
	ctx:at(SIT, function()
		local snow = air(Vector3.new(0, 8, -1.4), Vector3.new(16, 1, 8), {
			tex = "VfxChunk",
			grid = 2,
			fps = 0,
			startRandom = true,
			color = Color3.fromRGB(172, 160, 150),
			size = { { 0, 0.05 }, { 0.2, 0.1 }, { 1, 0.05 } },
			life = { 4, 6 },
			speed = { 0.4, 0.9 },
			spread = 20,
			dir = Enum.NormalId.Bottom,
			accel = Vector3.new(0.35, -0.25, 0),
			rot = { 0, 360 },
			spin = { -60, 60 },
			light = 0,
			lit = 1,
			rate = 42,
		})
		snow:Emit(60)
		Sfx.play("bodyFall", { volume = 0.5, pitch = 1.1 })
	end)
	sound(14.5, "gaspScared", { volume = 0.35, pitch = 0.75 })

	-- The light in the chest goes the way a failing lamp does: it sags, catches twice, each catch weaker, and is out.
	local function core(share: number, seconds: number)
		if chestLight then
			ctx:tween(chestLight, seconds, { Brightness = 1.6 * share })
		end
		for _, piece in ipairs(chest) do
			ctx:tween(piece, seconds, { Color = CORE_OFF:Lerp(CORE_ON, share) })
			if share <= 0 then
				piece.Material = Enum.Material.SmoothPlastic
			end
		end
		if chestBloom then
			chestBloom.Rate = 5 * share
			chestBloom.Enabled = share > 0
		end
	end
	for _, step in ipairs({
		{ 14.6, 0.5, 0.3 },
		{ 14.95, 0.9, 0.06 },
		{ 15.1, 0.3, 0.25 },
		{ 15.45, 0.55, 0.05 },
		{ DARK, 0, 0.35 },
	}) do
		ctx:at(step[1], function()
			core(step[2], step[3])
		end)
	end
	sound(DARK, "coreDown", { volume = 1 })
	sound(DARK + 0.42, "armourMove", { volume = 0.45, pitch = 0.8 })

	-- (and the name finishes the sentence)
	ctx:at(NAMED, function()
		if ctx.closing then
			table.insert(ctx.cleanups, ctx.closing())
		end
	end)
	-- (the picture goes before the name does: the room's own light is never seen coming back)
	ctx:at(ctx.length - 0.55, function()
		local black = ctx:layer(1)
		black.BackgroundColor3 = Color3.new()
		ctx:tween(black, 0.45, { BackgroundTransparency = 0 })
	end)
end

return { length = 18.2, closes = true, build = build, shot = SHOT }
