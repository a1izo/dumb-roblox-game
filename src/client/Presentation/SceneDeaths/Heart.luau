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
local Venues = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Venues"))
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

-- Where the wine goes: { x, z, radius, from, to } on the cloth. Out of the glass, round the plate, under their half, and
-- between the two.
local RUN = {
	{ 0.56, 0.4, 0.4, 7.98, 8.7 },
	{ 0.24, 0.34, 0.34, 8.15, 9.0 },
	{ 0.86, 0.22, 0.34, 8.2, 9.2 },
	{ 0.52, 0.04, 0.3, 8.3, 9.2 },
	{ 0.12, 0.74, 0.38, 8.3, 9.6 },
	{ -0.18, 0.3, 0.27, 8.5, 9.6 },
	{ 0.42, -0.22, 0.27, 8.6, 9.7 },
	{ 0.93, -0.2, 0.3, 8.8, 10 },
	{ -0.52, 0.42, 0.33, 8.8, 10.2 },
	{ -0.34, 0.9, 0.34, 9, 10.8 },
	{ 0.4, -0.52, 0.24, 9, 10.2 },
	{ 0.97, -0.62, 0.26, 9.4, 10.9 },
	{ -0.88, 0.24, 0.3, 9.4, 10.9 },
	{ 0.42, -0.86, 0.23, 9.6, 10.9 },
	{ -1.0, -0.12, 0.22, 10.2, 11.8 },
	{ 0.36, -1.18, 0.24, 10.3, 11.9 },
	{ 0.08, -1.34, 0.17, 11, 12.3 },
}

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
		if item:IsA("BasePart") then
			item.Color = Color3.fromRGB(30, 30, 34)
		end
	end
	local function gloves(model: Model)
		for _, side in ipairs({ "Right Arm", "Left Arm" }) do
			ctx:attach(model, side, {
				size = Vector3.new(1.1, 0.6, 1.1),
				at = Vector3.new(0, -0.73, 0),
				color = WHITE,
				material = Enum.Material.Fabric,
				name = "Glove",
			})
			ctx:attach(model, side, {
				size = Vector3.new(1.14, 0.1, 1.14),
				at = Vector3.new(0, -0.44, 0),
				color = Color3.fromRGB(222, 219, 210),
				material = Enum.Material.Fabric,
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
						item.Material = Enum.Material.Glass
						item.Color = GLASS
						item.Transparency = 0.62
						item.Reflectance = 0.12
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
	for index, spot in ipairs(RUN) do
		local stain = ctx:part({
			shape = "Cylinder",
			size = Vector3.new(0.012, 0.05, 0.05),
			at = here(Vector3.new(spot[1], TOP + 0.004 + index * 0.0004, spot[2])),
			rot = Vector3.new(0, 0, 90),
			color = WINE,
			alpha = 1,
			cast = false,
			name = "Wine",
		})
		stain.Reflectance = 0.04
		ctx:during(spot[4], ctx.length + 1, function(t)
			local u = math.clamp((t - spot[4]) / (spot[5] - spot[4]), 0, 1)
			local across = 2 * spot[3] * (1 - (1 - u) ^ 2.4)
			stain.Transparency = 0
			stain.Size = Vector3.new(0.012, across, across * (0.86 + 0.12 * ((index * 7) % 3) / 2))
		end)
	end

	-- a piano somewhere, their own heart over it; both stop at the crack
	local piano = Sfx.play("mapPianoFar", { group = "Ambience", looped = true, volume = 1.2 })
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

return { length = 12.4, closes = true, build = build }
