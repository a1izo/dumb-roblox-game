-- God of the New World told for the Bureau (18.6 s; rebuilt 2026-12-24): the whole city is dark, and somebody walks through
-- it as if it were theirs. The breaker is thrown, and the light comes back street by street, up to their feet.
-- The acting, the cameras, the lever and what lights the people are the shot WinNewWorldBureau
-- (art/scripts/cinema/shots/win_new_world_bureau.py), played on the courthouse steps of the cutscene sets
-- (maps/venues/sets/steps.py); the windows and the lanterns coming on, the sparks and the sounds are here. The "victim" of the
-- scene is its star; the one in the road is the match's own Diavolo (WinCuts.pair).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local Motion = require(script.Parent.Parent.Parent.UI.Core.Motion)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Vfx = require(script.Parent.Parent.Vfx)
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Venues = require(Shared:WaitForChild("Venues"))
local WinCuts = require(Shared:WaitForChild("Cinema"):WaitForChild("WinCuts")) :: any

local SHOT = "WinNewWorldBureau"
-- (as in steps.py: the landing's place, the street below it, the rows of blocks)
local ROOM = Venues.SETS + Vector3.new(1100, 0, 0)
local DROP = 6
local ROW_Z, ROW_STEP, HALF_DEEP, FRONT_X, FLOOR = -24, 19, 7.8, 15, 4.6
local HIGH = { { 22, 26 }, { 27, 23 }, { 25, 31 }, { 33, 28 }, { 30, 36 }, { 38, 34 }, { 35, 41 }, { 44, 39 } }
local TOWER_Z = -172
local FAR = { { -52, -96, 24, 46 }, { 50, -110, 26, 52 }, { -58, -150, 28, 58 }, { 56, -160, 26, 50 } }
-- (as in win_new_world_bureau.py)
local SLAM, FOOT, PORTICO, STOPS = 8.26, 12.5, 14.98, 12.35
local JAWS = Vector3.new(0, 1.2, 1.9)
local GLASS = { Color3.fromRGB(226, 172, 102), Color3.fromRGB(240, 200, 136), Color3.fromRGB(168, 190, 218) }
local FLAME = Color3.fromRGB(255, 214, 150)

-- When a street comes on: 7 is the farthest, 0 the nearest; 8 the tower, 9 the blocks behind.
local function street(i: number): number
	return if i >= 8 then SLAM + 0.34 else SLAM + 0.72 + 0.4 * (7 - i)
end

type Pane = { row: number, at: Vector3, size: Vector3 }

-- Every window with somebody home (`panes` in steps.py, the same sums).
local function panes(): { Pane }
	local list: { Pane } = {}
	local function add(row: number, x: number, y: number, z: number, toSteps: boolean, wide: number, high: number)
		if toSteps then
			table.insert(list, { row = row, at = Vector3.new(x, y, z + 0.1), size = Vector3.new(wide, high, 0.06) })
		else
			local side = if x > 0 then 1 else -1
			table.insert(
				list,
				{ row = row, at = Vector3.new(x - side * 0.1, y, z), size = Vector3.new(0.06, high, wide) }
			)
		end
	end
	for i, pair in ipairs(HIGH) do
		local row = i - 1
		local zc = ROW_Z - ROW_STEP * row
		for k = 0, 1 do
			local s, h = if k == 0 then -1 else 1, pair[k + 1]
			local near = if row > 0 then HIGH[row][k + 1] - 5 else 0
			for j = 0, math.floor((h - 6) / FLOOR) - 1 do
				local y = -DROP + 7.2 + FLOOR * j
				for c = 0, 3 do
					if (row * 7 + c * 13 + j * 5 + k * 3) % 10 < 7 then
						add(row, s * FRONT_X, y, zc - 5.7 + 3.8 * c, false, 1.9, 2.8)
					end
				end
				if y + DROP > near then
					for c = 0, 2 do
						if (row * 3 + c * 7 + j * 11 + k * 5) % 10 < 7 then
							add(row, s * (FRONT_X + 3 + 4.8 * c), y, zc + HALF_DEEP, true, 2.2, 2.8)
						end
					end
				end
			end
		end
	end
	for j = 0, 10 do
		for c = 0, 4 do
			if (c * 7 + j * 3) % 10 < 8 then
				add(8, -8 + 4 * c, -DROP + 8 + 4.8 * j, TOWER_Z + 7, true, 2.2, 3.2)
			end
		end
	end
	for _, block in ipairs(FAR) do
		local x, z, wide, high = block[1], block[2], block[3], block[4]
		for j = 0, math.floor((high - 14) / 5.5) - 1 do
			for c = 0, 3 do
				if (c * 5 + j * 7) % 10 < 6 then
					add(9, x - wide / 2 + wide * (c + 0.5) / 4, -DROP + 14 + 5.5 * j, z + 9, true, 2.6, 3)
				end
			end
		end
	end
	return list
end

local function build(ctx)
	local over = false
	local quiet = Motion.isReduced()
	local folder = ctx.stage.folder
	table.insert(ctx.cleanups, function()
		over = true
	end)

	task.spawn(function()
		ShotPlayer.play(SHOT, {
			at = ctx.zero,
			cast = { victim = ctx.victim, ["agent:1"] = ctx.saluter },
			stop = function()
				return over
			end,
		})
	end)

	local function lit(name: string, at: Vector3, size: Vector3, color: Color3): Part
		local part = Instance.new("Part")
		part.Name = name
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.CastShadow = false
		part.Material = Enum.Material.Neon
		part.Color = color
		part.Transparency = 1
		part.Size = size
		part.Position = ROOM + at
		part.Parent = folder
		return part
	end

	-- The windows and the lanterns, dark until their street comes on: in the order they do.
	local waiting: { { t: number, part: Part } } = {}
	for n, pane in ipairs(panes()) do
		local late = 0.3 * ((n * 0.618034) % 1) ^ 2
		table.insert(waiting, {
			t = street(pane.row) + late,
			part = lit("Pane", pane.at, pane.size, GLASS[n % 3 + 1]),
		})
	end
	local function lantern(t: number, at: Vector3)
		table.insert(waiting, { t = t, part = lit("Lantern", at, Vector3.new(0.7, 1.1, 0.7), FLAME) })
	end
	for i = 0, 7 do
		for _, s in ipairs({ -1, 1 }) do
			lantern(street(i), Vector3.new(s * 9.6, 3, ROW_Z - ROW_STEP * i))
		end
	end
	for _, s in ipairs({ -1, 1 }) do
		lantern(FOOT, Vector3.new(s * 5.2, 2.8, -14.2))
		lantern(PORTICO, Vector3.new(s * 18, 5.7, -1.2))
	end
	table.sort(waiting, function(a, b)
		return a.t < b.t
	end)
	local nextOne = 1
	ctx:during(SLAM, ctx.length + 1, function(t: number)
		while nextOne <= #waiting and waiting[nextOne].t <= t do
			waiting[nextOne].part.Transparency = 0
			nextOne += 1
		end
	end)

	-- The contacts.
	ctx:at(SLAM, function()
		for _, x in ipairs({ -0.3, 0.3 }) do
			Vfx.Emit.burst(ROOM + JAWS + Vector3.new(x, 0, 0), {
				tex = "Spark",
				color = {
					{ 0, Color3.new(1, 1, 1) },
					{ 0.35, Color3.fromRGB(190, 216, 255) },
					{ 1, Color3.fromRGB(255, 176, 84) },
				},
				size = { { 0, 0.16 }, { 1, 0.03 } },
				squash = -2,
				face = "along",
				life = { 0.25, 0.75 },
				speed = { 7, 19 },
				drag = 2,
				accel = Vector3.new(0, -34, 0),
				spread = 80,
				light = 1,
				bright = 3,
			}, 34)
		end
		if not quiet then
			Vfx.Light.flash(ROOM + JAWS + Vector3.new(0, 0.6, 0), Color3.fromRGB(190, 214, 255), 14, 3, 0.3)
		end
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
	local last = ctx.length - 0.4
	until_(0, last, "roofDrone", { volume = 0.8 }, 0.3)
	until_(0, SLAM, "cityWind", nil, 0.3)
	-- the lever: two tries, then everything
	until_(0.75, 1.75, "cityCreak", { volume = 0.7, pitch = 1.1 }, 0.25)
	sound(1.62, "cityStuck", { volume = 0.6 })
	until_(3.1, 4.05, "cityCreak", { volume = 0.8, pitch = 1.18 }, 0.2)
	sound(3.4, "cityStrain", { volume = 0.55, pitch = 1.05 })
	sound(3.92, "cityStuck", { volume = 0.7, pitch = 0.95 })
	sound(4.45, "roofBrush", { volume = 0.5 })
	sound(4.62, "roofBrush", { volume = 0.45, pitch = 1.1 })
	until_(7.1, SLAM - 0.02, "cityCreak", { pitch = 0.92 }, 0.05)
	sound(7.15, "cityStrain")
	sound(SLAM, "citySlam")
	sound(SLAM, "citySpark")
	sound(SLAM + 0.02, "duelBoom", { volume = 0.35 })
	-- somebody strolling
	for k = 0, 3 do
		sound(4.86 + 0.46 * k, "duelStep", { volume = 0.5 + 0.1 * k, pitch = 0.96 + 0.05 * (k % 2) })
	end
	for k = 0, 2 do
		sound(11.12 + 0.46 * k, "duelStep", { volume = 0.45, pitch = 0.96 + 0.05 * (k % 2) })
	end
	sound(STOPS, "duelStep", { volume = 0.7, pitch = 0.9 })
	-- the city: the tower, the streets one by one, each nearer; then it hums, and somewhere it cheers
	sound(SLAM + 0.34, "cityPower")
	for i = 7, 0, -1 do
		local near = (7 - i) / 7
		sound(street(i), "cityStreet", { volume = 0.4 + 0.6 * near, pitch = 0.82 + 0.02 * i })
	end
	sound(FOOT, "cityStreet", { volume = 1.2, pitch = 0.9 })
	sound(FOOT, "duelBoom", { volume = 0.2 })
	sound(FOOT + 0.08, "caseGasp", { volume = 0.6 })
	until_(9.2, last, "cityAlive", nil, 0.35)
	until_(9.6, last, "cityCheer", nil, 0.35)
	until_(SLAM + 0.3, last, "cityHum", nil, 0.3)
	sound(14.12, "cityCuffs")
	sound(14.34, "roofBrush", { volume = 0.6 })
	sound(PORTICO, "cityStreet", { volume = 1, pitch = 0.78 })
	sound(17.0, "caseCoat", { volume = 0.5 })
end

local cut = WinCuts.newWorldBureau
return { length = cut.length, shot = cut.shot, room = true, build = build }
