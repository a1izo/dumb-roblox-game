-- Struck by lightning (16.4 s, its last 2.1 the name over it; rebuilt 2026-12-23, the owner's mark of 2026-12-22: fix, keep the
-- idea). The putt of their life stops on the lip, they shake the club at a clear sky, and it answers. The bishop's round in
-- Caddyshack.
-- The acting, the cameras, the ball and the flag are the shot DeathLightning (art/scripts/cinema/shots/death_lightning.py),
-- played on the golf hill of the cutscene sets (maps/venues/sets/golf.py); the bolt, the soot, the smoke, the scorched grass
-- and the sounds are here. The staging: art/refs/deaths/lightning.md.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Motion = require(script.Parent.Parent.Parent.UI.Core.Motion)
local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Skin = require(script.Parent.Skin)
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Venues = require(Shared:WaitForChild("Venues"))
local Vfx = require(script.Parent.Parent.Vfx)

local SHOT = "DeathLightning"
-- (as in death_lightning.py: the hole on the hill, where they stand, the moments)
local HOLE = Venues.SETS + Vector3.new(700, 0, 760)
local FEET = HOLE + Vector3.new(-0.55, 0, 4.5)
local TAP, STOPPED, STRUCK, NEAR, COUGH, TIP, DOWN, DROP = 4.15, 6.7, 10.4, 10.95, 11.45, 12.2, 12.9, 13.2
local SHAKES = { 9.14, 9.41, 9.68 }
local NAMED = 14.3
local LIFT = Vector3.new(0, 0.07, 0) -- marks lie this much over the grass, or it covers them
local CLUB = CFrame.new(0, -1.34, -0.04) -- from the putter's middle to its head

local WHITE = Color3.new(1, 1, 1)
local BLUE = Color3.fromRGB(116, 164, 255)
local SOOT = Color3.fromRGB(27, 25, 24)
local SMOKE = Color3.fromRGB(66, 64, 64)

local function build(ctx)
	local victim: Model? = nil
	local over = false
	table.insert(ctx.cleanups, function()
		over = true
	end)
	task.spawn(function()
		ShotPlayer.play(SHOT, {
			at = ctx.zero,
			cast = if ctx.victim then { victim = ctx.victim } else nil,
			onActor = function(slot: string, model: Model)
				if slot == "victim" then
					victim = model
				end
			end,
			stop = function()
				return over
			end,
		})
	end)

	local function sound(t: number, slot: string, options: { [string]: any }?)
		ctx:at(t, function()
			Sfx.play(slot, options)
		end)
	end
	local function limb(name: string): BasePart?
		return if victim then ctx:limb(victim, name) else nil
	end
	-- the club's head, wherever the hand has it
	local function tip(): Vector3
		local club = victim and victim:FindFirstChild("GolfPutter")
		if club and club:IsA("Model") then
			return (club:GetPivot() * CLUB).Position
		end
		return FEET + Vector3.new(1.2, 8.4, 0)
	end

	-- The bolt: down out of nothing into the head of the club, a thin white crack with its branches, there twice.
	ctx:at(STRUCK, function()
		local hit = tip()
		local top = hit + Vector3.new(10, 95, 26)
		local pieces: { BasePart } = {}
		local function crack(from: Vector3, to: Vector3, width: number, rounds: number, bend: number)
			local path = { from, to }
			local off = (to - from).Magnitude * bend
			for _ = 1, rounds do
				local finer = {}
				for k = 1, #path - 1 do
					local a, b = path[k], path[k + 1]
					local way = (b - a).Unit
					local side = way:Cross(Vector3.zAxis).Unit
					local out = side * (math.random() * 2 - 1) + way:Cross(side) * (math.random() - 0.5)
					table.insert(finer, a)
					table.insert(finer, a:Lerp(b, 0.4 + 0.2 * math.random()) + out * off)
				end
				table.insert(finer, to)
				path = finer
				off *= 0.52
			end
			for k = 1, #path - 1 do
				local a, b = path[k], path[k + 1]
				local thin = width * (1 - 0.55 * (k / #path))
				for _, layer in ipairs({ { thin, WHITE, 0 }, { thin * 3.2, BLUE, 0.82 } }) do
					local piece = Vfx.Emit.point(
						CFrame.lookAt(a:Lerp(b, 0.5), b) * CFrame.Angles(0, math.rad(90), 0),
						Vector3.new((b - a).Magnitude + thin * 0.6, layer[1], layer[1])
					)
					piece.Shape = Enum.PartType.Cylinder
					piece.Material = Enum.Material.Neon
					piece.Color = layer[2]
					piece.Transparency = layer[3]
					piece:SetAttribute("Solid", layer[3])
					table.insert(pieces, piece)
				end
			end
			return path
		end
		local trunk = crack(top, hit, 0.62, 5, 0.085)
		for _, spec in ipairs({
			{ 0.4, Vector3.new(-16, -17, 4), 0.3 },
			{ 0.55, Vector3.new(15, -15, 3), 0.27 },
			{ 0.7, Vector3.new(-11, -11, 2), 0.22 },
			{ 0.8, Vector3.new(7, -6, 1), 0.16 },
		}) do
			local from = trunk[math.floor(#trunk * spec[1])]
			crack(from, from + spec[2], spec[3], 3, 0.14)
		end
		local function show(alpha: number)
			for _, piece in ipairs(pieces) do
				local solid = piece:GetAttribute("Solid") :: number
				piece.Transparency = solid + (1 - solid) * alpha
			end
		end
		table.insert(ctx.cleanups, function()
			for _, piece in ipairs(pieces) do
				piece:Destroy()
			end
		end)
		if not Motion.flashesOff() then
			ctx:atNow(STRUCK + 0.12, function()
				show(0.75)
			end)
			ctx:atNow(STRUCK + 0.17, function()
				show(0)
			end)
		end
		ctx:during(STRUCK + 0.3, STRUCK + 0.52, function(t)
			show(math.clamp((t - STRUCK - 0.3) / 0.2, 0, 1))
		end)
		Vfx.Light.flash(hit, Color3.fromRGB(214, 228, 255), 46, 9, 0.5)
		Vfx.Emit.burst(hit, {
			tex = "Spark",
			color = { { 0, WHITE }, { 1, Color3.fromRGB(255, 190, 96) } },
			size = { { 0, 0.22 }, { 1, 0.05 } },
			squash = -2,
			face = "along",
			life = { 0.3, 0.7 },
			speed = { 10, 26 },
			drag = 2,
			accel = Vector3.new(0, -30, 0),
			spread = 180,
			light = 1,
			bright = 3,
		}, 50)
		Vfx.Screen.shake(1.6, 0.5)
		if ctx.victim == Players.LocalPlayer.UserId then
			Vfx.Screen.flash(WHITE, 0.4, 0.3)
		end
		Vfx.Ground.mark(
			FEET + LIFT,
			Vector3.yAxis,
			"VfxScorch",
			7,
			Color3.fromRGB(116, 108, 98),
			8,
			{ transparency = 0.05 }
		)
		Vfx.Ground.mark(
			FEET + LIFT,
			Vector3.yAxis,
			"VfxCrack",
			9,
			Color3.fromRGB(90, 80, 66),
			8,
			{ transparency = 0.25 }
		)
	end)
	if not Motion.flashesOff() then
		ctx:grade(STRUCK, STRUCK + 0.4, { Brightness = -0.24, Contrast = 0.25, Saturation = -0.2 }, 0.02)
	end

	-- Burnt black, from the club down.
	ctx:at(STRUCK + 0.1, function()
		if victim then
			Skin.over(ctx, victim, { color = SOOT, material = Enum.Material.Slate, alpha = 0.2, head = 0.46 })
		end
	end)
	-- the last of the current in them
	ctx:during(STRUCK, NEAR + 0.75, function(t)
		if math.random() < 0.55 + 0.5 * math.max(0, t - NEAR) then
			return
		end
		local names = { "Head", "Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg" }
		local a, b = limb(names[math.random(#names)]), limb(names[math.random(#names)])
		if a and b and a ~= b then
			local function skinOf(p: BasePart): Vector3
				return (p.CFrame * CFrame.new(math.random() - 0.5, (math.random() - 0.5) * 1.6, -0.62)).Position
			end
			Vfx.Beams.bolt(skinOf(a), skinOf(b), 0.08, {
				color = Color3.fromRGB(196, 218, 255),
				width = 0.13,
				jag = 0.35,
				pieces = 6,
				bright = 4,
				light = 0.4,
			})
		end
	end)

	-- Smoke off the hair, the shoulders and the club; thinner once they lie.
	local function smoke(part: BasePart?, at: Vector3, size: number, rate: number): ParticleEmitter?
		if not part then
			return nil
		end
		local a = Instance.new("Attachment")
		a.Position = at
		a.Parent = part
		return Vfx.Emit.make(a, {
			tex = "VfxSmoke",
			grid = 8,
			startRandom = true,
			color = SMOKE,
			size = { { 0, 0.35 * size }, { 0.4, 1.1 * size }, { 1, 2.3 * size } },
			alpha = { { 0, 1 }, { 0.12, 0.25 }, { 0.5, 0.55 }, { 1, 1 } },
			life = { 1.5, 2.4 },
			speed = { 0.9, 1.8 },
			spread = 16,
			accel = Vector3.new(0.5, 1.4, 1.2),
			drag = 0.4,
			rot = { 0, 360 },
			spin = { -30, 30 },
			light = 0,
			lit = 0.8,
			rate = rate,
		})
	end
	ctx:at(STRUCK + 0.15, function()
		local made = {
			smoke(limb("Head"), Vector3.new(0, 0.7, 0), 1, 9),
			smoke(limb("Torso"), Vector3.new(-0.7, 1, 0), 0.8, 5),
			smoke(limb("Torso"), Vector3.new(0.6, 0.2, -0.5), 0.8, 5),
			smoke(limb("Left Arm"), Vector3.new(0, -1, 0), 0.6, 5),
			smoke(limb("Right Arm"), Vector3.new(0, -1.1, 0), 0.6, 6),
		}
		ctx:atNow(DOWN + 0.6, function()
			for _, emitter in pairs(made) do
				emitter.Rate *= 0.45
			end
		end)
	end)
	-- a cough, and what comes out with it
	ctx:at(COUGH + 0.03, function()
		local head = limb("Head")
		if head then
			Vfx.Emit.burst(head.CFrame * CFrame.new(0, -0.2, -0.7) * CFrame.Angles(math.rad(-90), 0, 0), {
				tex = "VfxSmoke",
				grid = 8,
				startRandom = true,
				color = Color3.fromRGB(52, 50, 50),
				size = { { 0, 0.25 }, { 0.3, 0.8 }, { 1, 1.7 } },
				alpha = { { 0, 0.3 }, { 0.5, 0.6 }, { 1, 1 } },
				life = { 0.9, 1.5 },
				speed = { 3, 6 },
				spread = 14,
				accel = Vector3.new(0, 1, 0),
				drag = 3,
				rot = { 0, 360 },
				light = 0,
				lit = 0.8,
			}, 9)
		end
	end)

	-- Down like a board: wet grass thrown up along the back, and the whole green jumps.
	ctx:at(DOWN, function()
		for k = 0, 2 do
			Vfx.Emit.burst(FEET + Vector3.new(0, 0.1, 0.8 + 1.9 * k), {
				{
					{
						tex = "VfxEmber",
						color = Color3.fromRGB(126, 150, 74),
						size = { { 0, 0.2 }, { 1, 0.14 } },
						squash = -1.4,
						face = "along",
						alpha = { { 0, 0 }, { 0.8, 0 }, { 1, 1 } },
						life = { 0.4, 0.8 },
						speed = { 8, 17 },
						spread = 75,
						accel = Vector3.new(0, -34, 0),
						light = 0,
						lit = 1,
					},
					16,
				},
				{
					{
						tex = "VfxSmoke",
						grid = 8,
						startRandom = true,
						color = Color3.fromRGB(70, 66, 62),
						size = { { 0, 0.8 }, { 1, 3 } },
						alpha = { { 0, 0.6 }, { 1, 1 } },
						life = { 0.7, 1.3 },
						speed = { 2, 5 },
						spread = 85,
						drag = 3,
						rot = { 0, 360 },
						light = 0,
						lit = 0.9,
					},
					4,
				},
			})
		end
		Vfx.Screen.shake(0.8, 0.35)
	end)

	-- Sounds: birds after the rain, until the bolt; then only the sizzling. They come back when it is over.
	local function birds(t0: number, t1: number, volume: number)
		ctx:at(t0, function()
			local playing = Sfx.play("greenBirds", { looped = true, volume = volume })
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
	birds(0, STRUCK - 0.02, 1)
	birds(DROP + 0.7, ctx.length, 0.7)
	sound(0.3, "stormLeaves", { volume = 0.8 })
	sound(2.7, "sighDown", { volume = 0.8 })
	sound(TAP - 0.01, "putt")
	sound(STOPPED + 0.75, "groanLost", { volume = 0.8 })
	for k, t in ipairs(SHAKES) do
		sound(t, "clubSwish", { pitch = 0.94 + 0.05 * k })
	end
	sound(STRUCK - 0.03, "boltStrike")
	sound(STRUCK, "boltZap", { volume = 0.8 })
	sound(NEAR, "boltZap", { volume = 0.35, pitch = 1.2 })
	sound(NEAR + 0.1, "sizzleOut")
	sound(COUGH, "coughSmoke")
	sound(TIP - 0.1, "boardCreak")
	sound(DOWN - 0.02, "grassFall")
	sound(DOWN - 0.02, "bodyFall", { volume = 0.7 })
	sound(DROP + 0.3, "ballCup")
	sound(DROP + 0.62, "sizzleOut", { volume = 0.4 })

	ctx:at(NAMED, function()
		if ctx.closing then
			table.insert(ctx.cleanups, ctx.closing())
		end
	end)
end

return { length = 16.4, closes = true, build = build, shot = SHOT, room = true }
