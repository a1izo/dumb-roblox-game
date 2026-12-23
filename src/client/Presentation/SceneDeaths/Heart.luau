-- A broken heart (12.4 s, its last 2.4 the name over it: SCENE_AFTER; rebuilt 2026-12-23, the owner's mark of 2026-12-22:
-- redo). A table for two at closing time. They brought half a china heart; the waiter brings the other half, on a plate.
-- The acting, the cameras, the lamps and the things on the table are the shot DeathBroken
-- (art/scripts/cinema/shots/death_broken.py), played in the restaurant of the cutscene sets (maps/venues/sets/bistro.py);
-- the candle's flame, the glass, the waiter's gloves, the wine on the cloth and the sounds are here.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Fresh = require(script.Parent.Parent.Vfx.Fresh)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local Stage = require(script.Parent.Parent.Stage)
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Suit = require(Shared:WaitForChild("Suit"))
local Venues = require(Shared:WaitForChild("Venues"))
local Vfx = require(script.Parent.Parent.Vfx)

local SHOT = "DeathBroken"
-- (as in death_broken.py: the floor under the table's middle, the cloth's height, the moments)
local TABLE = Venues.SETS + Vector3.new(840, 0, 60)
local TOP = 2.25
local SET, LIFT, CRACK, HEAD, FELL, OUT, BILL, NAMED = 3.0, 4.42, 6.3, 7.58, 7.98, 8.06, 9.6, 10
local BEATS = { 0.5, 1.5, 2.45, 3.3, 4.1, 4.85, 5.5, 6.0 }
local WICK = Vector3.new(0.865, TOP + 1.27, -1.18)
local MOUTH = Vector3.new(0.6, TOP + 0.12, 0.42) -- the fallen glass's rim

local WINE = Color3.fromRGB(104, 6, 20)
local WHITE = Color3.fromRGB(240, 238, 232)
local GLASS = Color3.fromRGB(226, 236, 240)

-- Where the wine goes, on the cloth: each run is a line of { x, z, how wide }, from the glass's mouth to where it stops.
-- Round the plate, under their half, and between the two.
local RUNS = {
	{ from = 7.98, to = 9.1, way = { { 0.6, 0.42, 0.16 }, { 0.42, 0.4, 0.42 }, { 0.2, 0.44, 0.36 } } },
	{
		from = 8.35,
		to = 11.6,
		way = {
			{ 0.5, 0.2, 0.3 },
			{ 0.46, -0.1, 0.2 },
			{ 0.43, -0.45, 0.15 },
			{ 0.44, -0.8, 0.14 },
			{ 0.36, -1.08, 0.17 },
			{ 0.2, -1.32, 0.13 },
		},
	},
	{
		from = 8.4,
		to = 11.2,
		way = {
			{ 0.1, 0.46, 0.34 },
			{ -0.25, 0.46, 0.27 },
			{ -0.6, 0.34, 0.22 },
			{ -0.9, 0.1, 0.17 },
			{ -1.05, -0.2, 0.12 },
		},
	},
	{ from = 8.3, to = 10.6, way = { { 0.2, 0.6, 0.36 }, { -0.05, 0.88, 0.34 }, { -0.35, 1.05, 0.27 } } },
	{
		from = 8.3,
		to = 10.8,
		way = { { 0.76, 0.24, 0.3 }, { 0.98, 0, 0.23 }, { 1.06, -0.35, 0.17 }, { 1.02, -0.72, 0.13 } },
	},
}
local STEP = 0.075 -- between two of a run's drops

local function build(ctx)
	local function here(at: Vector3): Vector3
		return ctx.origin:PointToObjectSpace(TABLE + at)
	end

	-- the candle, until it goes
	local wick =
		ctx:part({ size = Vector3.new(0.05, 0.05, 0.05), at = here(WICK), alpha = 1, cast = false, name = "Wick" })
	local flame = Fresh.flame(wick, { kind = "candle", scale = 0.34, plain = true, light = false })
	table.insert(ctx.cleanups, function()
		flame.destroy()
	end)
	ctx:at(OUT, function()
		flame.out()
		Sfx.play("winCandleOut")
	end)

	-- the waiter: the match suit's dark cousin, and white gloves
	local waiter = Stage.figure()
	for _, item in ipairs(waiter:GetDescendants()) do
		if item:IsA("Shirt") or item:IsA("Pants") then
			item.Color3 = Color3.fromRGB(92, 92, 104)
		elseif item:IsA("BasePart") and string.find(item.Name, "Tie") and not string.find(item.Name, "Clip") then
			Suit.paint(item, Color3.fromRGB(20, 20, 24))
		end
	end
	local function gloves(model: Model)
		for _, side in ipairs({ "Right Arm", "Left Arm" }) do
			ctx:attach(model, side, {
				size = Vector3.new(1.1, 0.6, 1.1),
				at = Vector3.new(0, -0.73, 0),
				color = WHITE,
				material = Enum.Material.SmoothPlastic,
				name = "Glove",
			})
			ctx:attach(model, side, {
				size = Vector3.new(1.14, 0.1, 1.14),
				at = Vector3.new(0, -0.44, 0),
				color = Color3.fromRGB(222, 219, 210),
				material = Enum.Material.SmoothPlastic,
				name = "Cuff",
			})
		end
	end

	local over = false
	table.insert(ctx.cleanups, function()
		over = true
	end)
	task.spawn(function()
		ShotPlayer.play(SHOT, {
			at = ctx.zero,
			cast = if ctx.victim then { victim = ctx.victim } else nil,
			models = { waiter = waiter },
			onActor = function(slot, model)
				if slot == "waiter" then
					gloves(model)
				end
			end,
			onProp = function(name, model)
				-- (the prop bakes solid: here it is glass)
				if name ~= "WineGlass" then
					return
				end
				for _, item in ipairs(model:GetDescendants()) do
					if item:IsA("SurfaceAppearance") then
						item:Destroy()
					elseif item:IsA("MeshPart") then
						item.TextureID = ""
						-- (not the Glass material: it bends what is behind it into a dark lump)
						item.Material = Enum.Material.SmoothPlastic
						item.Color = GLASS
						item.Transparency = 0.68
						item.Reflectance = 0.25
						item.CastShadow = false
					end
				end
			end,
			stop = function()
				return over
			end,
		})
	end)

	-- the wine: a splash where the glass comes down, then the stain, finding its way
	ctx:at(FELL - 0.03, function()
		Vfx.Emit.burst(CFrame.new(TABLE + MOUTH) * CFrame.Angles(0, 0, math.rad(-62)), {
			tex = "VfxEmber",
			color = WINE,
			size = { { 0, 0.11 }, { 1, 0.05 } },
			alpha = { { 0, 0 }, { 0.8, 0.1 }, { 1, 1 } },
			life = { 0.25, 0.5 },
			speed = { 2.5, 6 },
			spread = 34,
			accel = Vector3.new(0, -30, 0),
			light = 0,
			lit = 1,
		}, 26)
	end)
	local laid = 0
	for _, run in ipairs(RUNS) do
		local whole = 0
		for k = 2, #run.way do
			whole += Vector2.new(run.way[k][1] - run.way[k - 1][1], run.way[k][2] - run.way[k - 1][2]).Magnitude
		end
		local passed = 0
		for k = 2, #run.way do
			local a, b = run.way[k - 1], run.way[k]
			local long = Vector2.new(b[1] - a[1], b[2] - a[2]).Magnitude
			local count = math.ceil(long / STEP)
			for i = if k == 2 then 0 else 1, count do
				local u = i / count
				local far = (passed + long * u) / whole -- (how far down the run: it slows as it goes)
				local born = run.from + (run.to - run.from) * far ^ 1.6
				local wide = 2 * (a[3] + (b[3] - a[3]) * u) * (1 + 0.07 * math.sin(laid * 2.1))
				laid += 1
				local stain = ctx:part({
					shape = "Cylinder",
					size = Vector3.new(0.012, 0.05, 0.05),
					at = here(
						Vector3.new(a[1] + (b[1] - a[1]) * u, TOP + 0.004 + laid * 0.0002, a[2] + (b[2] - a[2]) * u)
					),
					rot = Vector3.new(0, 0, 90),
					color = WINE,
					alpha = 1,
					cast = false,
					name = "Wine",
				})
				ctx:during(born, ctx.length + 1, function(t)
					local across = wide * (1 - (1 - math.clamp((t - born) / 0.9, 0, 1)) ^ 2.4)
					stain.Transparency = 0
					stain.Size = Vector3.new(0.012, across, across)
				end)
			end
			passed += long
		end
	end

	-- a piano somewhere, their own heart over it; both stop at the crack
	local piano = Sfx.play("mapPianoFar", { group = "Ambience", looped = true, volume = 0.8 })
	if piano then
		table.insert(ctx.cleanups, function()
			piano:Destroy()
		end)
		ctx:at(CRACK, function()
			ctx:tween(piano, 0.12, { Volume = 0 })
		end)
	end
	for k, t in ipairs(BEATS) do
		ctx:at(t, function()
			Sfx.play("heartbeat", { volume = 0.35 + k * 0.08 })
		end)
	end
	ctx:at(SET - 0.02, function()
		Sfx.play("dishDown")
	end)
	ctx:at(LIFT, function()
		Sfx.play("domeLift")
	end)
	ctx:at(CRACK - 0.02, function()
		Sfx.play("heartCrack")
	end)
	ctx:at(HEAD - 0.02, function()
		Sfx.play("bodyFall", { volume = 0.8 })
	end)
	ctx:at(FELL - 0.02, function()
		Sfx.play("glassTip")
	end)
	ctx:at(8.7, function()
		Sfx.play("wineDrip")
	end)
	ctx:at(10.9, function()
		Sfx.play("wineDrip", { pitch = 0.92 })
	end)
	ctx:at(BILL - 0.03, function()
		Sfx.play("billDown")
	end)
	ctx:at(NAMED, function()
		if ctx.closing then
			table.insert(ctx.cleanups, ctx.closing())
		end
	end)
end

return { length = 12.4, closes = true, build = build, shot = SHOT, room = true }
