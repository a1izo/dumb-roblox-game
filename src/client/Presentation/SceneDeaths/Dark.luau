-- Taken by the dark (19.6 s, its last 1.6 the name over it; rebuilt 2026-12-23, the owner's mark of 2026-12-22: fix, keep the
-- idea; 2026-11-10: "you completely disappear into the dark"). Lights Out (2013): it is only there when the light is off, so they
-- hold the light on with both hands, and a long black hand politely turns it off for them.
-- The acting, the cameras and what moves are the shot DeathDark (art/scripts/cinema/shots/death_dark.py), played in the hall of
-- the cutscene sets (maps/venues/sets/hallway.py); the bulbs, the torch's beam, the dust and the sounds are here. The staging:
-- art/refs/deaths/dark.md.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Venues = require(Shared:WaitForChild("Venues"))
local Vfx = require(script.Parent.Parent.Vfx)

local SHOT = "DeathDark"
-- (as in death_dark.py: the hall, when its lamps are lit, the moments)
local ROOM = Venues.SETS + Vector3.new(600, 0, 150)
local LAMPS = { -3.4, -14, -24.6 }
local LIT = { { 0, 1.3 }, { 3.05, 5 }, { 6.05, 6.75 }, { 7.3, 8.3 }, { 9.3, 12.1 } }
local CLAP, COMING, LAID, PRESSED = 10.32, 10.75, 11.5, 12.1
local YANK, THUD, GRAB, BEAM, LETGO = 12.55, 12.95, 13.15, 13.55, 14.55
local LANDS, STILL, TAKEN, CLICK, WINDOW = 14.97, 16.55, 17.15, 17.85, 17.95
local NAMED = 18

local WARM = Color3.fromRGB(255, 214, 150)
local TORCH = Color3.fromRGB(255, 244, 214)
local DUST = Color3.fromRGB(150, 138, 124)

local function build(ctx)
	local victim: Model? = nil
	local torches: { Instance } = {}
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
			onProp = function(name: string, model: Instance)
				if name == "HallTorch" then
					table.insert(torches, model) -- (the one on the table, then the one on the floor)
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
	local function limb(name: string): BasePart?
		return if victim then ctx:limb(victim, name) else nil
	end

	-- The bulbs under the shades: lit when the lever is up.
	local bulbs = {}
	for _, z in ipairs(LAMPS) do
		local bulb = Vfx.Emit.point(CFrame.new(ROOM + Vector3.new(0, 7.82, z)), Vector3.new(0.44, 0.44, 0.44))
		bulb.Shape = Enum.PartType.Ball
		bulb.Material = Enum.Material.Neon
		bulb.CastShadow = false
		bulb.Color = WARM
		bulb.Transparency = 0
		bulb.Parent = ctx.stage.folder
		table.insert(bulbs, bulb)
	end
	local function lit(on: boolean)
		for _, bulb in ipairs(bulbs) do
			bulb.Material = if on then Enum.Material.Neon else Enum.Material.SmoothPlastic
			bulb.Color = if on then WARM else Color3.fromRGB(96, 98, 104)
		end
	end
	for k, span in ipairs(LIT) do
		if k > 1 then
			ctx:at(span[1], function()
				lit(true)
			end)
		end
		ctx:at(span[2], function()
			lit(false)
		end)
	end

	-- Dust hanging down the hall, seen in the moon and in the lamps.
	local air = Vfx.Emit.point(CFrame.new(ROOM + Vector3.new(0, 5, -13)), Vector3.new(7, 8, 34))
	air.Parent = ctx.stage.folder
	local motes = Vfx.Emit.make(air, {
		tex = "VfxGlow",
		color = Color3.fromRGB(220, 226, 240),
		size = { { 0, 0 }, { 0.2, 0.05 }, { 0.8, 0.045 }, { 1, 0 } },
		life = { 3, 6 },
		speed = { 0.05, 0.25 },
		spread = 180,
		rate = 26,
		light = 0.4,
		bright = 0.5,
		shape = Enum.ParticleEmitterShape.Box,
	})
	motes.Enabled = true

	-- The torch: a cone of light, a glass that shines, the air lit in front of it.
	local holder = Vfx.Emit.point(CFrame.new(ROOM), Vector3.new(0.46, 0.46, 0.05))
	holder.Material = Enum.Material.Neon
	holder.Color = TORCH
	holder.Transparency = 1
	holder.CastShadow = false
	holder.Parent = ctx.stage.folder
	local spot = Instance.new("SpotLight")
	spot.Face = Enum.NormalId.Front
	spot.Angle = 58
	spot.Range = 50
	spot.Brightness = 14
	spot.Color = TORCH
	spot.Shadows = true
	spot.Enabled = false
	spot.Parent = holder
	local spill = Instance.new("PointLight")
	spill.Range = 7
	spill.Brightness = 0.9
	spill.Color = TORCH
	spill.Enabled = false
	spill.Parent = holder
	local shaft, unshaft
	local function on(yes: boolean)
		spot.Enabled = yes
		spill.Enabled = yes
		holder.Transparency = if yes then 0 else 1
		if shaft then
			shaft.Enabled = yes
		end
	end
	ctx:at(BEAM, function()
		shaft, unshaft = Vfx.Beams.line(Vector3.zero, Vector3.new(0, 0, 1), {
			tex = "VfxGlow",
			color = TORCH,
			width = 0.5,
			width1 = 6,
			light = 1,
			bright = 0.5,
			alpha = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0.55),
				NumberSequenceKeypoint.new(0.5, 0.86),
				NumberSequenceKeypoint.new(1, 1),
			}),
			segments = 6,
		})
		on(true)
	end)
	ctx:during(BEAM, CLICK, function(t)
		local at: CFrame? = nil
		if t < LETGO then
			local arm = limb("Right Arm")
			at = if arm then arm.CFrame * CFrame.new(0, -2.1, -0.1) * CFrame.Angles(math.rad(-90), 0, 0) else nil
		else
			local model = torches[#torches]
			if model and model:IsA("PVInstance") then
				at = (model :: PVInstance):GetPivot() * CFrame.new(0, 0, -0.75)
			end
		end
		if at then
			holder.CFrame = at
			if shaft then
				local a0, a1 = shaft.Attachment0, shaft.Attachment1
				if a0 and a1 then
					a0.WorldPosition = at.Position
					a1.WorldPosition = at.Position + at.LookVector * 11
				end
			end
		end
	end)
	ctx:at(CLICK, function()
		on(false)
		if unshaft then
			unshaft(0)
		end
	end)
	table.insert(ctx.cleanups, function()
		if unshaft then
			unshaft(0)
		end
	end)

	local function puff(at: Vector3, count: number, size: number, speed: number)
		Vfx.Emit.burst(at, {
			tex = "VfxDust",
			color = DUST,
			size = { { 0, size * 0.4 }, { 1, size * 1.6 } },
			alpha = { { 0, 0.62 }, { 1, 1 } },
			life = { 0.6, 1.3 },
			speed = { speed * 0.4, speed },
			drag = 4,
			spread = 80,
			rot = { 0, 360 },
			light = 0,
			lit = 1,
		}, count)
	end
	-- the thud, then the runner's dust all the way down the hall behind them
	ctx:at(THUD, function()
		puff(ROOM + Vector3.new(0.4, 0.2, 1), 12, 1.5, 7)
	end)
	for k = 0, 8 do
		ctx:at(THUD + 0.2 + k * 0.24, function()
			local torso = limb("Torso")
			if torso then
				puff(Vector3.new(torso.Position.X, ROOM.Y + 0.2, torso.Position.Z + 1.5), 4, 1.3, 4)
			end
		end)
	end
	ctx:at(LANDS, function()
		puff(ROOM + Vector3.new(-0.2, 0.2, -5.6), 5, 0.8, 4)
	end)

	-- What the dark does to the picture: a little less colour in it.
	for k, span in ipairs(LIT) do
		local nextOn = if LIT[k + 1] then LIT[k + 1][1] else nil
		ctx:grade(span[2], nextOn, { Saturation = -0.22, Contrast = 0.04 }, 0.05)
	end

	-- Sounds
	until_(0, ctx.length - 0.4, "darkHouse", nil, 0.3)
	sound(0.1, "darkYawn")
	for k, span in ipairs(LIT) do
		sound(span[2] - 0.02, "darkSwitch", { pitch = 0.9 })
		if k > 1 then
			sound(span[1] - 0.02, "darkSwitch")
		end
	end
	-- (every dark longer than the last has it nearer, and louder)
	for k, span in ipairs(LIT) do
		if k > 1 then
			local ends = if LIT[k + 1] then LIT[k + 1][1] else YANK
			until_(span[2] + 0.04, ends, "darkNear", { volume = 0.35 + 0.16 * k, pitch = 0.92 + 0.04 * k }, 0.03)
		end
	end
	sound(1.95, "darkGasp", { volume = 0.7 })
	sound(4.25, "darkSigh")
	sound(5.3, "darkGasp", { volume = 0.8, pitch = 1.05 })
	sound(6.9, "darkGasp", { pitch = 1.12 })
	sound(9.05, "darkSigh", { pitch = 1.05 })
	sound(CLAP - 0.02, "darkClap")
	sound(CLAP + 0.4, "darkPant")
	until_(COMING, LAID + 0.2, "darkCreak", nil, 0.2)
	sound(LAID - 0.04, "darkLay")
	sound(PRESSED + 0.12, "darkHit")
	sound(YANK - 0.04, "darkGrab")
	sound(YANK + 0.08, "darkScream")
	sound(THUD - 0.02, "bodyFall")
	until_(THUD + 0.1, 15.5, "darkDrag", nil, 0.5)
	sound(GRAB, "darkRattle")
	sound(BEAM - 0.02, "darkTorch")
	sound(14.2, "darkScreamFar")
	sound(LANDS - 0.02, "darkDrop")
	for k = 1, 9 do -- (it turns on the boards, slower and slower)
		local u = k / 9
		sound(LANDS + (STILL - LANDS) * u ^ 1.7, "darkSpin", { volume = 1 - 0.7 * u, pitch = 1.1 - 0.02 * k })
	end
	until_(TAKEN - 0.6, TAKEN + 0.5, "darkCreak", { pitch = 0.94 }, 0.2)
	sound(TAKEN - 0.02, "darkLay")
	sound(CLICK - 0.02, "darkTorch", { pitch = 0.9 })
	sound(WINDOW + 0.1, "darkHit", { volume = 0.6, pitch = 0.9 })

	ctx:at(NAMED, function()
		if ctx.closing then
			table.insert(ctx.cleanups, ctx.closing())
		end
	end)
end

return { length = 19.6, closes = true, build = build, shot = SHOT, room = true }
