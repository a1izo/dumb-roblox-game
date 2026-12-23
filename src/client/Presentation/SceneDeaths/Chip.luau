-- Choked on a potato chip (18 s, its last 1.6 the name over it; rebuilt 2026-12-23, the owner's mark of 2026-12-22: fix, keep
-- the idea). Death Note's "I'll take a potato chip... and EAT IT!" gone wrong: to the hidden camera they are only eating a
-- chip, so they make it the grandest one ever eaten; then they need that same camera to notice them.
-- The acting, the cameras and what moves are the shot DeathChip (art/scripts/cinema/shots/death_chip.py), played in the
-- student's bedroom of the cutscene sets (maps/venues/sets/bedroom.py); the red opera, the crumbs, the static, the camera's
-- little light and the sounds are here. The staging: art/refs/deaths/chip.md.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Motion = require(script.Parent.Parent.Parent.UI.Core.Motion)
local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Venues = require(Shared:WaitForChild("Venues"))
local Vfx = require(script.Parent.Parent.Vfx)

local SHOT = "DeathChip"
-- (as in death_chip.py: where they sit, the moments)
local ROOM = Venues.SETS + Vector3.new(480, 0, 150)
local WATCHED, UP, HELD, PLAIN = 2.3, 6.6, 7.9, 9.3
local BITE, HACK = 8.45, 10.5
local GO, BAG_LANDS, THERE = 11.55, 12.17, 13.15
local GLASS, SLAP, FLOOR, CHIN, OUT, SETTLED = 13.4, 14.18, 14.5, 15.2, 15.3, 17.2
local NAMED = 16.4
-- the camera on the floor, and the red light on its face
local CAM = CFrame.new(ROOM + Vector3.new(-6, 0.34, -4.1)) * CFrame.Angles(0, math.rad(-24), math.rad(90))
local LIGHT = Vector3.new(-0.2, 0.56, -0.18)

local WHITE = Color3.new(1, 1, 1)
local GOLD = Color3.fromRGB(255, 206, 110)
local CRUMB = { { 0, Color3.fromRGB(246, 208, 116) }, { 1, Color3.fromRGB(206, 150, 66) } }
local RED = Color3.fromRGB(255, 40, 50)

local function crumbs(at: CFrame | Vector3, count: number, speed: number, spread: number)
	Vfx.Emit.burst(at, {
		tex = "VfxChunk",
		grid = 2,
		startRandom = true,
		color = CRUMB,
		size = { { 0, 0.11 }, { 1, 0.07 } },
		life = { 0.5, 1 },
		speed = { speed * 0.4, speed },
		spread = spread,
		accel = Vector3.new(0, -34, 0),
		drag = 0.6,
		rot = { 0, 360 },
		spin = { -300, 300 },
		light = 0,
		lit = 1,
	}, count)
end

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
	local function bed(t0: number, t1: number, slot: string, volume: number)
		ctx:at(t0, function()
			local playing = Sfx.play(slot, { looped = true, volume = volume })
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
	local function limb(name: string): BasePart?
		return if victim then ctx:limb(victim, name) else nil
	end
	local function mouth(): CFrame
		local head = limb("Head")
		return if head then head.CFrame * CFrame.new(0, -0.22, -0.62) else CFrame.new(ROOM + Vector3.new(0, 4.3, -0.6))
	end
	-- the chip, standing out of the top of the left fist
	local function chip(): Vector3
		local arm = limb("Left Arm")
		return if arm then (arm.CFrame * CFrame.new(0, -1.3, 0)).Position else ROOM + Vector3.new(-1, 6.6, 0)
	end

	-- It takes the light at the top of its way up.
	ctx:at(6.05, function()
		Vfx.Recipes.twinkle(chip() + Vector3.new(0.15, 0.15, 0), { color = GOLD, scale = 0.7 })
	end)

	-- The opera: the room goes red, lines rush in from the edges, gold off the chip all the way round.
	ctx:grade(UP, PLAIN - 0.02, { TintColor = Color3.fromRGB(255, 176, 166), Contrast = 0.12, Saturation = 0 }, 0.06)
	ctx:at(UP, function()
		local layer = ctx:layer(3)
		local picture = Instance.new("Frame") -- (between the black bars)
		picture.BackgroundTransparency = 1
		picture.ClipsDescendants = true
		picture.Position = UDim2.fromScale(0, 0.11)
		picture.Size = UDim2.fromScale(1, 0.78)
		picture.Parent = layer
		local square = Instance.new("Frame")
		square.AnchorPoint = Vector2.new(0.5, 0.5)
		square.BackgroundTransparency = 1
		square.Position = UDim2.fromScale(0.5, 0.5)
		square.Size = UDim2.fromScale(1, 1)
		square.SizeConstraint = Enum.SizeConstraint.RelativeXX
		square.Parent = picture
		local lines = {}
		for k = 1, 60 do
			local a = k / 60 * math.pi * 2 + math.random() * 0.1
			local line = Instance.new("Frame")
			line.AnchorPoint = Vector2.new(0.5, 0.5)
			line.BorderSizePixel = 0
			line.BackgroundColor3 = if k % 4 == 0 then RED else WHITE
			line.Rotation = math.deg(a)
			line.Parent = square
			local fade = Instance.new("UIGradient")
			fade.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 1),
				NumberSequenceKeypoint.new(0.7, 0.35),
				NumberSequenceKeypoint.new(1, 0.1),
			})
			fade.Parent = line
			table.insert(lines, { frame = line, a = a, off = math.random(), long = 0.1 + 0.14 * math.random(), k = k })
		end
		local still = Motion.flashesOff()
		ctx:during(UP, HELD + 0.02, function(t)
			local near = 0.34 - 0.05 * math.sin((t - UP) * 5)
			for _, line in ipairs(lines) do
				local u = if still then 0.5 else (t * 3.4 + line.off) % 1
				local r = near + 0.3 * (1 - u)
				line.frame.Position = UDim2.fromScale(0.5 + math.cos(line.a) * r, 0.5 + math.sin(line.a) * r)
				line.frame.Size = UDim2.fromScale(line.long, if line.k % 5 == 0 then 0.0046 else 0.0022)
				line.frame.BackgroundTransparency = 0.05 + 0.4 * (1 - u)
			end
		end)
		ctx:atNow(HELD, function()
			layer:Destroy()
		end)
	end)
	local last = 0
	ctx:during(UP + 0.05, BITE, function(t)
		if t - last < 1 / 40 then
			return
		end
		last = t
		Vfx.Emit.burst(chip(), {
			tex = "Spark",
			color = { { 0, Color3.fromRGB(255, 244, 206) }, { 1, GOLD } },
			size = { { 0, if t < HELD then 0.26 else 0.14 }, { 1, 0.02 } },
			life = { 0.25, 0.55 },
			speed = { 0.4, 2.2 },
			spread = 180,
			drag = 2,
			light = 1,
			bright = 2.4,
		}, if t < HELD then 3 else 1)
	end)
	ctx:at(HELD + 0.06, function()
		Vfx.Recipes.twinkle(chip() + Vector3.new(0.1, 0.2, 0), { color = GOLD, scale = 1.1 })
	end)

	-- "...and EAT IT!"
	ctx:at(BITE, function()
		local at = mouth()
		crumbs(at * CFrame.Angles(math.rad(-80), 0, 0), 46, 15, 62)
		Vfx.Light.flash(at.Position, GOLD, 9, 1.6, 0.35)
		Vfx.Screen.punch(-3, 0.35)
	end)
	-- a room again; chewing; not chewing
	for k, t in ipairs({ 9.42, 9.72, 10.02 }) do
		ctx:at(t, function()
			crumbs(mouth() * CFrame.Angles(math.rad(-100), 0, 0), 4 - k, 3, 40)
		end)
	end
	ctx:at(HACK, function()
		crumbs(mouth() * CFrame.Angles(math.rad(-85), 0, 0), 7, 9, 22)
	end)

	-- The bag, on the boards, and what was left in it.
	ctx:at(BAG_LANDS, function()
		crumbs(ROOM + Vector3.new(-3.9, 0.35, -3), 26, 11, 70)
	end)

	-- A cheap camera turns its own picture up for a face against the glass (a dark one was a hole in it).
	ctx:grade(GLASS, FLOOR, { Brightness = 0.1, Contrast = -0.22 }, 0.03)

	-- Its picture breaks up as it goes over the edge.
	if not Motion.flashesOff() then
		ctx:at(SLAP, function()
			local layer = ctx:layer(4)
			local picture = Instance.new("Frame")
			picture.BackgroundTransparency = 1
			picture.ClipsDescendants = true
			picture.Position = UDim2.fromScale(0, 0.11)
			picture.Size = UDim2.fromScale(1, 0.78)
			picture.Parent = layer
			local bars = {}
			for _ = 1, 26 do
				local bar = Instance.new("Frame")
				bar.BorderSizePixel = 0
				bar.Parent = picture
				table.insert(bars, bar)
			end
			local shown = 0
			ctx:during(SLAP, FLOOR, function(t)
				if t - shown < 1 / 24 then
					return
				end
				shown = t
				local worse = (t - SLAP) / (FLOOR - SLAP)
				for _, bar in ipairs(bars) do
					local grey = math.random()
					bar.Visible = math.random() < 0.25 + 0.7 * worse
					bar.BackgroundColor3 = Color3.new(grey, grey, grey)
					bar.BackgroundTransparency = 0.55 - 0.35 * worse
					bar.Position = UDim2.fromScale(-0.1 + math.random() * 0.4, math.random())
					bar.Size = UDim2.fromScale(0.3 + math.random() * 0.8, 0.006 + 0.03 * math.random() * worse)
				end
			end)
			ctx:atNow(FLOOR, function()
				layer:Destroy()
			end)
		end)
	end

	-- The floor: it is still on. Down they come.
	ctx:at(FLOOR, function()
		local lamp = Vfx.Emit.point(CAM * CFrame.new(LIGHT), Vector3.new(0.09, 0.09, 0.09))
		lamp.Shape = Enum.PartType.Ball
		lamp.Material = Enum.Material.Neon
		lamp.Color = RED
		lamp.Transparency = 0
		lamp.Parent = ctx.stage.folder
		local glow = Instance.new("PointLight")
		glow.Color = RED
		glow.Range = 2.4
		glow.Brightness = 2
		glow.Parent = lamp
		ctx:during(FLOOR, ctx.length, function(t)
			local on = (t - FLOOR) % 0.9 < 0.5
			lamp.Transparency = if on then 0 else 1
			glow.Enabled = on
		end)
	end)
	ctx:at(CHIN, function()
		local at = ROOM + Vector3.new(-5.3, 0.1, -3)
		Vfx.Emit.burst(at, {
			tex = "VfxDust",
			color = Color3.fromRGB(120, 104, 88),
			size = { { 0, 0.6 }, { 1, 2.4 } },
			alpha = { { 0, 0.6 }, { 1, 1 } },
			life = { 0.6, 1.2 },
			speed = { 2, 6 },
			drag = 4,
			spread = 85,
			rot = { 0, 360 },
			light = 0,
			lit = 1,
		}, 9)
		crumbs(ROOM + Vector3.new(-4.2, 0.1, -3.2), 10, 7, 50)
		Vfx.Screen.shake(1, 0.3)
	end)
	ctx:at(OUT, function()
		crumbs(mouth() * CFrame.Angles(math.rad(-90), 0, 0), 9, 7, 26)
	end)

	-- Sounds
	bed(0, WATCHED, "filmHiss", 0.35)
	bed(GLASS, FLOOR, "filmHiss", 0.5)
	bed(0, UP, "nightCrickets", 0.5)
	bed(PLAIN, ctx.length, "nightCrickets", 0.5)
	sound(0.05, "filmBeep", { volume = 0.4 })
	sound(0.1, "penScratch", { volume = 0.8 })
	sound(0.5, "chipBag", { volume = 0.6 })
	sound(1.42, "chipChew", { volume = 0.6 })
	sound(WATCHED, "penScratch", { volume = 0.9 })
	sound(3.95, "chipBag")
	sound(UP - 0.02, "doorRiser", { volume = 0.9, pitch = 1.15 })
	sound(UP + 0.1, "chairRoll", { volume = 0.5 })
	sound(BITE - 0.02, "chipCrunch")
	sound(BITE, "slam", { volume = 0.6 })
	sound(9.35, "chipChew")
	sound(HACK, "chipGag", { pitch = 1.1 })
	sound(11, "choked", { volume = 0.8 })
	sound(GO + 0.1, "chipBag", { pitch = 1.1 })
	sound(BAG_LANDS - 0.02, "chipBagFall")
	for k, t in ipairs({ GO + 0.4, GO + 0.75, GO + 1.1, THERE - 0.1 }) do
		sound(t, "stumble", { pitch = 0.94 + 0.04 * (k % 3) })
	end
	sound(12.5, "chipGag")
	sound(GLASS + 0.2, "camKnock")
	sound(13.55, "chipGag", { pitch = 0.94 })
	sound(SLAP, "filmDrop", { volume = 0.8, pitch = 1.2 })
	sound(SLAP + 0.04, "filmStatic")
	sound(FLOOR + 0.02, "bodyFall", { volume = 0.5, pitch = 1.15 })
	sound(CHIN - 0.02, "bodyFall")
	sound(OUT, "chipPop")
	for k, t in ipairs({ 15.6, 15.86, 16.1, 16.4, 16.58, 16.73, 16.86, 16.97, 17.07, 17.15, SETTLED }) do
		sound(t, "chipTick", { pitch = 1.1 + 0.03 * k, volume = 1 - 0.06 * k })
	end
	sound(SETTLED + 0.15, "filmBeep", { volume = 0.35 })

	ctx:at(NAMED, function()
		if ctx.closing then
			table.insert(ctx.cleanups, ctx.closing())
		end
	end)
end

return { length = 18, closes = true, build = build, shot = SHOT, room = true }
