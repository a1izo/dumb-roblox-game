-- Their time ran out (17.2 s, its last 1.6 the name over it; rebuilt 2026-12-23, the owner's mark of 2026-12-22: fix, keep the
-- idea). Harold Lloyd's clock, and the Manual's forty seconds: they hang on the red hand of the tower clock and hold it one second
-- short of forty, and forget the watch on their own wrist.
-- The acting, the cameras and what moves are the shot DeathClock (art/scripts/cinema/shots/death_clock.py), played on the clock
-- tower of the cutscene sets (maps/venues/sets/tower.py); the shaken dust, the silence, the sand and the sounds are here. The
-- staging: art/refs/deaths/clock.md.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Motion = require(script.Parent.Parent.Parent.UI.Core.Motion)
local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Venues = require(Shared:WaitForChild("Venues"))
local Vfx = require(script.Parent.Parent.Vfx)

local SHOT = "DeathClock"
-- (as in death_clock.py: the ledge, the moments)
local TOWER = Venues.SETS + Vector3.new(1000, 0, 300)
local HUB = TOWER + Vector3.new(0, 16.5, 3.1)
local RING = 11.6
local LEAP, GRAB = 3.22, 3.62
local TICKS = { 0.6, 1.6, 2.6, 3.6, 4.6, 5.6 } -- 34 .. 39
local DUE, PULLED, AGAIN, DEAD = 6.6, 6.84, 7.08, 7.5
local SWING, SMALL, WATCH, WATCH40, PALE = 9.2, 11.35, 12.4, 13.15, 13.6
local RUN, FREE, FORTY = 14.1, 15.75, 16
local NAMED = 15.6

-- (dark, for a dial that glows behind it)
local SAND = Color3.fromRGB(150, 116, 70)
local SAND_DARK = Color3.fromRGB(84, 62, 38)
local STONE = Color3.fromRGB(170, 162, 146)
local GRAINS = { { 0, Color3.fromRGB(140, 106, 62) }, { 1, Color3.fromRGB(82, 60, 36) } }

local function onDial(seconds: number, r: number): Vector3
	local a = math.rad(seconds * 6)
	return HUB + Vector3.new(math.sin(a) * r, math.cos(a) * r, 0)
end

-- Dust shaken off the iron and the stone at a place, thin and falling.
local function shaken(at: Vector3, count: number, size: Vector3)
	Vfx.Emit.burst(at, {
		tex = "VfxDust",
		color = STONE,
		size = { { 0, 0.35 }, { 1, 1.6 } },
		alpha = { { 0, 0.72 }, { 1, 1 } },
		life = { 0.8, 1.8 },
		speed = { 0.3, 1.4 },
		spread = 180,
		accel = Vector3.new(0.6, -5, 0.4),
		drag = 1.4,
		rot = { 0, 360 },
		light = 0,
		lit = 1,
	}, count, size)
end

-- The sand a part of them runs out as: grains poured from all of it, the wind drawing them out along the dial.
local function pour(part: BasePart, count: number)
	Vfx.Emit.burst(
		part.CFrame,
		{
			{
				{
					tex = "VfxChunk",
					grid = 2,
					startRandom = true,
					color = GRAINS,
					size = { { 0, 0.13 }, { 0.7, 0.1 }, { 1, 0.04 } },
					alpha = { { 0, 0 }, { 0.8, 0.1 }, { 1, 1 } },
					life = { 1.3, 2.4 },
					speed = { 0.1, 0.9 },
					spread = 180,
					accel = Vector3.new(2.6, -11, 1.2),
					drag = 0.35,
					rot = { 0, 360 },
					light = 0,
					lit = 0.9,
				},
				count,
			},
			{
				{
					tex = "VfxDust",
					color = { { 0, SAND }, { 1, SAND_DARK } },
					size = { { 0, 0.3 }, { 1, 1.5 } },
					alpha = { { 0, 0.45 }, { 1, 1 } },
					life = { 0.9, 1.9 },
					speed = { 0.1, 0.6 },
					spread = 180,
					accel = Vector3.new(3, -7, 1),
					drag = 0.8,
					rot = { 0, 360 },
					light = 0,
					lit = 0.9,
				},
				math.ceil(count / 9),
			},
		} :: any,
		nil,
		part.Size
	)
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
	-- (a long one, cut short)
	local function until_(t0: number, t1: number, slot: string, options: { [string]: any }?)
		ctx:at(t0, function()
			local playing = Sfx.play(slot, options)
			if playing then
				ctx:atNow(t1, function()
					ctx:tween(playing, 0.12, { Volume = 0 })
				end)
			end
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

	-- Every second lands in the whole tower.
	for k, t in ipairs(TICKS) do
		ctx:at(t, function()
			shaken(onDial(33 + k, RING), 5, Vector3.new(1.6, 1.6, 0.5))
			if t >= GRAB - 0.1 then
				shaken(TOWER + Vector3.new(-9, 0.2, 1.2), 6, Vector3.new(9, 0.2, 2))
			end
		end)
	end
	-- The forty: it comes, it is dragged back, it comes again, and it stops.
	for _, t in ipairs({ DUE, PULLED, AGAIN }) do
		ctx:at(t, function()
			local at = onDial(39.3, RING)
			shaken(at, 7, Vector3.new(2, 2, 0.6))
			Vfx.Emit.burst(HUB, {
				tex = "Spark",
				color = { { 0, Color3.fromRGB(255, 236, 190) }, { 1, Color3.fromRGB(255, 150, 60) } },
				size = { { 0, 0.16 }, { 1, 0.02 } },
				life = { 0.3, 0.8 },
				speed = { 4, 11 },
				spread = 70,
				accel = Vector3.new(0, -24, 0),
				light = 1,
				bright = 2.5,
			}, 14)
			if not Motion.flashesOff() then
				Vfx.Screen.punch(-2, 0.3)
			end
		end)
	end
	ctx:at(DEAD, function()
		shaken(onDial(39, 8), 14, Vector3.new(14, 10, 0.6))
	end)

	-- The watch gets there. The colour goes out of everything they are.
	ctx:grade(WATCH40, PALE, { Saturation = -0.25, Contrast = 0.05 }, 0.12)
	ctx:grade(PALE, nil, { Saturation = -0.3, Contrast = 0.04 }, 0.8)
	ctx:at(PALE + 0.1, function()
		if not victim then
			return
		end
		for _, p in ipairs(victim:GetDescendants()) do
			if p:IsA("BasePart") and p.Transparency < 1 and p.Name ~= "HumanoidRootPart" then
				local _, _, v = p.Color:ToHSV()
				ctx:tween(p, 0.7, { Color = SAND_DARK:Lerp(SAND, 0.25 + 0.75 * v) })
				if p:IsA("MeshPart") and p.TextureID ~= "" then
					task.delay(0.55, function()
						p.TextureID = ""
					end)
				end
			elseif p:IsA("Shirt") or p:IsA("Pants") or p:IsA("ShirtGraphic") then
				task.delay(0.6, function()
					p:Destroy()
				end)
			end
		end
	end)
	-- They run out: the shoes first, then up; the arm on the ring is last.
	ctx:at(RUN, function()
		if not victim then
			return
		end
		local held = ctx:limb(victim, "Right Arm")
		local list = {}
		for _, p in ipairs(victim:GetDescendants()) do
			if p:IsA("BasePart") and p.Transparency < 1 and p.Name ~= "HumanoidRootPart" then
				local last = held
					and (p == held or (p.Position - held.Position).Magnitude < 0.9 and p.Size.Magnitude < 1.6)
				table.insert(list, { part = p, y = if last then math.huge else p.Position.Y })
			end
		end
		table.sort(list, function(a, b)
			return a.y < b.y
		end)
		local low, high = math.huge, -math.huge
		for _, item in ipairs(list) do
			if item.y < math.huge then
				low, high = math.min(low, item.y), math.max(high, item.y)
			end
		end
		for _, item in ipairs(list) do
			local p = item.part
			local wait = if item.y == math.huge
				then FREE - RUN - 0.35
				else (item.y - low) / math.max(0.1, high - low) * 1.05
			task.delay(wait, function()
				if not p.Parent then
					return
				end
				local big = math.clamp(p.Size.X * p.Size.Y * p.Size.Z, 0.05, 2)
				-- (three pours as it goes, so that it runs and does not pop)
				for k = 0, 2 do
					task.delay(k * 0.14, function()
						if p.Parent then
							pour(p, math.floor(16 + 40 * big))
						end
					end)
				end
				ctx:tween(p, 0.45, { Transparency = 1 })
				for _, d in ipairs(p:GetDescendants()) do
					if d:IsA("Decal") or d:IsA("Texture") then
						ctx:tween(d, 0.35, { Transparency = 1 })
					end
				end
			end)
		end
	end)
	ctx:at(FORTY, function()
		shaken(onDial(40, RING), 10, Vector3.new(2.4, 2.4, 0.6))
		shaken(TOWER + Vector3.new(0, 0.2, 1.2), 16, Vector3.new(30, 0.2, 2))
	end)

	-- Sounds. The tower's own beat, and the town under it.
	bed(0, ctx.length, "clockWind", 0.6)
	bed(0, DEAD, "clockTown", 0.5)
	for k, t in ipairs(TICKS) do
		sound(t, "towerTick", { volume = 0.85 + 0.08 * k, pitch = 1 })
	end
	for k, t in ipairs({ 0.3, 0.62, 0.94, 1.26, 1.58, 1.9, 2.22, 2.54, 2.82, 3.06 }) do
		sound(t, "stumble", { volume = if t < 2.2 then 0.35 else 0.9, pitch = 1.05 + 0.05 * (k % 2) })
	end
	sound(LEAP, "clockLeap")
	sound(LEAP + 0.02, "clockSwing", { volume = 0.7 })
	sound(GRAB - 0.02, "clockGrab")
	sound(4.62, "clockGrunt", { volume = 0.7 })
	until_(4.6, 5.3, "clockGroan", { volume = 0.45 })
	sound(5.66, "clockGrunt", { pitch = 0.94 })
	sound(DUE, "towerTick", { volume = 1.3, pitch = 0.9 })
	until_(DUE - 0.3, DEAD + 0.05, "clockGroan")
	until_(PULLED - 0.05, DEAD + 0.1, "clockStrain")
	sound(PULLED, "clockGrind", { volume = 0.8 })
	sound(AGAIN, "clockGrind", { pitch = 0.86 })
	sound(DEAD, "clockStop")
	sound(8.6, "clockPant", { volume = 0.7 })
	sound(SWING, "clockSwing")
	sound(SWING + 0.45, "clockYell")
	sound(10.7, "sighDown", { volume = 0.8 })
	-- (the watch, small, in all that quiet)
	sound(SMALL, "watchTick", { volume = 0.7, pitch = 2.7 })
	sound(12.05, "watchTick", { volume = 0.8, pitch = 2.7 })
	sound(WATCH + 0.22, "watchTick", { volume = 1.2, pitch = 2.6 })
	sound(WATCH40, "watchTick", { volume = 1.7, pitch = 2.3 })
	sound(PALE + 0.05, "gaspScared", { volume = 0.7 })
	sound(RUN, "ashFall", { volume = 0.5 })
	sound(FORTY, "towerTick", { volume = 1.5 })
	sound(FORTY + 0.03, "clockBell")

	ctx:at(NAMED, function()
		if ctx.closing then
			table.insert(ctx.cleanups, ctx.closing())
		end
	end)
end

return { length = 17.2, closes = true, build = build, shot = SHOT, room = true }
