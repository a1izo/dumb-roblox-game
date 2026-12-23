-- Case Closed (18.9 s; rebuilt 2026-12-23, the owner's mark of 2026-12-22): one red string leaves the board. It goes round
-- the office and ends at the wrist of whoever has been holding the lamp for them.
-- The acting, the cameras and what moves are the shot WinCaseClosed (art/scripts/cinema/shots/win_case_closed.py), played in
-- the office of the cutscene sets (maps/venues/sets/office.py); the string, the lantern's light and the sounds are here. The
-- "victim" of the scene is its star, the "saluter" the one with the lamp: the match's own Diavolo (WinCuts.pair).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Venues = require(Shared:WaitForChild("Venues"))
local WinCuts = require(Shared:WaitForChild("Cinema"):WaitForChild("WinCuts")) :: any
local WorldFont = require(Shared:WaitForChild("WorldFont"))

local SHOT = "WinCaseClosed"
-- (as in win_case_closed.py: the office, the moments, the pins and what the string goes round)
local ROOM = Venues.SETS + Vector3.new(120, 0, 70)
local C, D, F = 5, 7.1, 11
local PLUCK, SWEEP, GRAB, FOUND, TAKE, CLICK, L = 4.34, 9, 10.3, 13.75, 16, 17.35, 17.65
local OUT = 18.55 -- (the lantern's shutter)
local PIN = Vector3.new(4, 4.75, -7.5)
local POLE = Vector3.new(5.6, 4.5, 4.3)
local COAT = Vector3.new(-4.6, 4.72, 4.9)
local RED = Color3.fromRGB(196, 22, 34)
local THICK = 0.042
local LAMP = Color3.fromRGB(255, 226, 178)

local function build(ctx)
	local over = false
	table.insert(ctx.cleanups, function()
		over = true
	end)
	local folder = ctx.stage.folder
	local star: Model? = nil
	local helper: Model? = nil

	-- A thread: `count` thin pieces laid from point to point.
	type Thread = { parts: { BasePart } }
	local function thread(count: number): Thread
		local parts = {}
		for _ = 1, count do
			local piece = Instance.new("Part")
			piece.Name = "RedString"
			piece.Shape = Enum.PartType.Cylinder
			piece.Material = Enum.Material.Fabric
			piece.Color = RED
			piece.Size = Vector3.new(0.1, THICK, THICK)
			piece.Anchored = true
			piece.CanCollide = false
			piece.CanQuery = false
			piece.CanTouch = false
			piece.CastShadow = false
			piece.CFrame = CFrame.new(ROOM + Vector3.new(0, -20, 0))
			piece.Parent = folder
			table.insert(parts, piece)
		end
		return { parts = parts }
	end
	local function lay(t: Thread, points: { Vector3 })
		for k, piece in ipairs(t.parts) do
			local a, b = points[k], points[k + 1]
			if a and b and (b - a).Magnitude > 1e-3 then
				local long = (b - a).Magnitude + THICK * 0.6
				if math.abs(piece.Size.X - long) > 0.004 then
					piece.Size = Vector3.new(long, THICK, THICK)
				end
				piece.CFrame = CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, math.rad(90), 0)
			else
				piece.CFrame = CFrame.new(ROOM + Vector3.new(0, -20, 0))
			end
		end
	end
	-- A stretch from a to b in n pieces: it sags with its length, and hums (`shake`: how far, up and down).
	local function stretch(a: Vector3, b: Vector3, n: number, shake: number, into: { Vector3 })
		local sag = 0.011 * (b - a).Magnitude
		for k = if #into > 0 then 1 else 0, n do
			local u = k / n
			local swell = math.sin(math.pi * u)
			table.insert(into, a:Lerp(b, u) + Vector3.new(0, (shake - sag) * swell, shake * 0.4 * swell))
		end
	end

	local PIECES = 8
	local runs = { thread(PIECES * 2), thread(PIECES * 2), thread(PIECES * 2) }
	-- (round the lamp's pole; round the coat's neck, twice)
	local function around(centre: Vector3, radius: number, turns: number, rise: number)
		local n = 14 * turns
		local points = {}
		for k = 0, n do
			local a = 2 * math.pi * k / 14
			table.insert(
				points,
				ROOM + centre + Vector3.new(math.cos(a) * radius, rise * (k / n - 0.5), math.sin(a) * radius)
			)
		end
		lay(thread(n), points)
	end
	around(POLE, 0.1, 2, 0.13)
	around(COAT, 0.66, 2, 0.16)

	local function hand(model: Model?, side: string, along: number): Vector3?
		local arm = model and model:FindFirstChild(side)
		if arm and arm:IsA("BasePart") then
			return (arm.CFrame * CFrame.new(0, -along * arm.Size.Y / 2, 0)).Position
		end
		return nil
	end
	-- Which hand has the string at t, and on which of its three stretches.
	local function held(t: number): (number?, Vector3?)
		if t >= 4.05 and t < PLUCK then
			return 1, hand(star, "Right Arm", 0.92)
		elseif t >= C and t < D then
			return 1, hand(star, "Left Arm", 0.92)
		elseif t >= 9.4 and t < GRAB then
			return 2, hand(star, "Left Arm", 0.92)
		elseif t >= F and t < TAKE then
			return 3, hand(star, "Left Arm", 0.92)
		end
		return nil, nil
	end

	-- The bow at the wrist: twice round the sleeve, two loops and two ends.
	local wraps = { thread(4), thread(4) }
	local bow = { thread(9), thread(9), thread(3), thread(3) }
	local function wrist(): Vector3?
		local arm = helper and helper:FindFirstChild("Right Arm")
		if not arm or not arm:IsA("BasePart") then
			return nil
		end
		local x, z = arm.Size.X / 2 + 0.03, arm.Size.Z / 2 + 0.03
		local y = -arm.Size.Y * 0.3
		for k, wrap in ipairs(wraps) do
			local h = y + 0.05 * k
			local ring = {}
			for _, c in ipairs({ { x, z }, { -x, z }, { -x, -z }, { x, -z }, { x, z } }) do
				table.insert(ring, arm.CFrame * Vector3.new(c[1], h, c[2]))
			end
			lay(wrap, ring)
		end
		-- (on the side the camera sees: their right, a little up)
		local knot = arm.CFrame * CFrame.new(x + 0.02, y + 0.07, 0)
		for k = 1, 2 do
			local s = if k == 1 then 1 else -1
			local loop = {}
			for i = 0, 9 do
				local a = 2 * math.pi * i / 9
				local out = 0.21 * (1 - math.cos(a))
				local wide = 0.13 * math.sin(a)
				table.insert(loop, knot * Vector3.new(0.02 + 0.1 * out, wide - out * 0.12, s * out))
			end
			lay(bow[k], loop)
			local tail = {}
			for i = 0, 3 do
				table.insert(
					tail,
					knot * Vector3.new(0.03 + 0.015 * i, -0.02, s * 0.07 * i) - Vector3.new(0, 0.11 * i, 0)
				)
			end
			lay(bow[2 + k], tail)
		end
		return knot.Position
	end

	ctx:during(0, ctx.length + 1, function(t)
		local finish = wrist() or (ROOM + Vector3.new(-3.6, 4.3, -2.9))
		local hum = 0
		if t > PLUCK and t < PLUCK + 2.4 then
			local d = t - PLUCK
			hum = 0.15 * math.exp(-2.6 * d) * math.sin(58 * d)
		end
		local which, at = held(t)
		local ends = { { ROOM + PIN, ROOM + POLE }, { ROOM + POLE, ROOM + COAT }, { ROOM + COAT, finish } }
		for k, run in ipairs(runs) do
			local a, b = ends[k][1], ends[k][2]
			local shake = hum * (if k == 1 then 1 elseif k == 2 then 0.55 else 0.4)
			local points: { Vector3 } = {}
			if which == k and at then
				-- (over the top of the fist: it runs through the fingers)
				stretch(a, at, PIECES, shake, points)
				stretch(at, b, PIECES, shake, points)
			else
				stretch(a, b, PIECES * 2, shake, points)
			end
			lay(run, points)
		end
	end)

	-- The lantern: a lens that glows and the light it throws, carried by the shot's own prop.
	local lens = Instance.new("Part")
	lens.Name = "Lens"
	lens.Shape = Enum.PartType.Cylinder
	lens.Material = Enum.Material.Neon
	lens.Color = Color3.fromRGB(255, 232, 184)
	lens.Size = Vector3.new(0.05, 0.5, 0.5)
	local mouth = Instance.new("Part")
	mouth.Name = "Light"
	mouth.Transparency = 1
	mouth.Size = Vector3.new(0.2, 0.2, 0.2)
	for _, part in ipairs({ lens, mouth }) do
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.CastShadow = false
		part.Parent = folder
	end
	local beam = Instance.new("SpotLight")
	beam.Face = Enum.NormalId.Front
	beam.Angle = 66
	beam.Range = 26
	beam.Brightness = 3
	beam.Color = LAMP
	beam.Shadows = true
	beam.Parent = mouth
	local spill = Instance.new("PointLight")
	spill.Range = 6
	spill.Brightness = 0.45
	spill.Color = LAMP
	spill.Shadows = false
	spill.Parent = mouth
	local lantern: Instance? = nil
	ctx:during(0, ctx.length + 1, function(t)
		local body = lantern
			and (if lantern:IsA("BasePart") then lantern else lantern:FindFirstChildWhichIsA("BasePart", true))
		if not body or not body:IsA("BasePart") then
			return
		end
		local at = body.CFrame
		lens.CFrame = at * CFrame.new(0, -0.27, -0.6) * CFrame.Angles(0, math.rad(90), 0)
		mouth.CFrame = at * CFrame.new(0, -0.27, -0.95)
		local lit = t < OUT
		beam.Enabled, spill.Enabled = lit, lit
		lens.Material = if lit then Enum.Material.Neon else Enum.Material.SmoothPlastic
		lens.Color = if lit then Color3.fromRGB(255, 232, 184) else Color3.fromRGB(92, 84, 68)
	end)

	-- The room's own lamps nearly out while this plays: on top of the lantern they lit every wall alike (seen 2026-12-23).
	local function dim(root: Instance, by: number, near: boolean)
		for _, item in ipairs(root:GetDescendants()) do
			local holder = item.Parent
			if item:IsA("Light") and holder and (holder:IsA("BasePart") or holder:IsA("Attachment")) then
				local at = if holder:IsA("Attachment") then holder.WorldPosition else holder.Position
				if not near or (at - ROOM).Magnitude < 45 then
					local was = item.Brightness
					item.Brightness = was * by
					table.insert(ctx.cleanups, function()
						item.Brightness = was
					end)
				end
			end
		end
	end
	for _, item in ipairs(workspace:GetChildren()) do
		if item ~= folder and not item:IsA("Terrain") and not folder:IsDescendantOf(item) then
			dim(item, 0.2, true)
		end
	end

	-- The photo in the middle of the board: nobody yet.
	local function question(model: Instance)
		local body = if model:IsA("BasePart") then model else model:FindFirstChildWhichIsA("BasePart", true)
		if not body or not body:IsA("BasePart") then
			return
		end
		local sheet = Instance.new("Part")
		sheet.Name = "Nobody"
		sheet.Size = Vector3.new(1.26, 1.3, 0.01)
		sheet.Transparency = 1
		sheet.Anchored = true
		sheet.CanCollide = false
		sheet.CanQuery = false
		sheet.CanTouch = false
		sheet.CastShadow = false
		sheet.CFrame = body.CFrame * CFrame.new(0, 0.13, -body.Size.Z / 2 + 0.135) -- (the pin stands out in front of it)
		sheet.Parent = model
		local g = Instance.new("SurfaceGui")
		g.Face = Enum.NormalId.Front
		g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		g.PixelsPerStud = 200
		g.LightInfluence = 1
		g.Parent = sheet
		local mark = Instance.new("TextLabel")
		mark.BackgroundTransparency = 1
		mark.Size = UDim2.fromScale(1, 1)
		mark.FontFace = WorldFont.hand()
		mark.Text = "?"
		mark.TextColor3 = Color3.fromRGB(236, 232, 222)
		mark.TextScaled = true
		mark.Parent = g
	end

	task.spawn(function()
		local cast: { [string]: number } = {}
		if ctx.victim then
			cast.victim = ctx.victim
		end
		if ctx.saluter and ctx.saluter ~= ctx.victim then
			cast["agent:1"] = ctx.saluter
		end
		ShotPlayer.play(SHOT, {
			at = ctx.zero,
			cast = cast,
			onActor = function(slot: string, model: Model)
				if slot == "victim" then
					star = model
				else
					helper = model
				end
			end,
			onProp = function(prop: string, model: Instance)
				if prop == "CaseLantern" then
					lantern = model
				elseif prop == "CasePhoto" then
					question(model)
				elseif prop == "BureauFloorLamp" or prop == "BankerLamp" then
					dim(model, 0.35, false)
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
	until_(0, ctx.length - 0.4, "caseRain", nil, 0.35)
	until_(FOUND, OUT, "caseLow", nil, 0.1)
	sound(3.05, "casePaper", { volume = 0.5 })
	sound(PLUCK, "caseString")
	sound(PLUCK + 0.03, "caseHum", { volume = 0.8 })
	sound(PLUCK + 0.08, "caseLamp", { volume = 0.6 })
	for _, t in ipairs({ 5.1, 5.56, 6.02, 6.48, 6.92, 9.36, 9.68, 10, 11.2, 11.8, 12.4, 13, 13.5 }) do
		sound(t, "caseStep", { volume = if t > 11 then 0.6 else 0.85, pitch = 0.94 + 0.12 * ((t * 7.3) % 1) })
	end
	sound(7.42, "casePaper")
	sound(SWEEP, "caseLamp", { volume = 0.7, pitch = 1.08 })
	sound(GRAB - 0.03, "caseCoat")
	sound(GRAB + 0.1, "caseStand")
	sound(FOUND, "caseFound")
	sound(TAKE + 0.12, "caseLamp")
	sound(16.55, "caseGasp")
	sound(CLICK - 0.02, "caseCuff")
	sound(L + 0.1, "caseCuff", { volume = 0.3, pitch = 0.9 })
	sound(OUT, "caseOff")
end

local cut = WinCuts.caseClosed
return { length = cut.length, shot = cut.shot, room = true, build = build }
