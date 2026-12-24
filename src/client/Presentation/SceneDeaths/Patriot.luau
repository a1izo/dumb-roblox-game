-- A true patriot (art/refs/deaths/patriot.md; 23 s since 2026-12-24, it was 25): no death acted, only the grave: the one saluting (a Roblox friend
-- of the dead in the server, else anyone in it: ctx.saluter) at a pale headstone with the dead's name on it, in a
-- military cemetery in sunlit morning mist (rows of small headstones, a big bare tree, sun shafts from the upper
-- left). Up from behind the headstone to the one standing at it; the name, over their shoulder; the head comes up; the
-- salute; the two of them from the side, the stone and the friend; the face, and one tear; up and away over the rows.
-- Subtitles adapted with the dead's name. (2026-12-24: the faces were cut off by the bars, the saluting arm stood in
-- front of the lens, and the hand going up was never seen. The camera stays off that arm's side now, their left.)

local SceneDeaths = require(script.Parent)
local Vfx = require(script.Parent.Parent.Vfx)

local STONE = Color3.fromRGB(232, 228, 214)
local DARK_STONE = Color3.fromRGB(86, 78, 70)
local GRAVE = Vector3.new(0, 0, -3.8)

-- The cemetery of parts (the scene's set before it was modelled): only when the Scenes import is missing.
local function standIn(ctx): BasePart
	-- ground, misty walls far off, the light
	ctx:part({
		size = Vector3.new(160, 1, 160),
		at = Vector3.new(0, -0.5, -20),
		color = Color3.fromRGB(96, 104, 78),
		material = Enum.Material.Grass,
	})
	for _, w in ipairs({
		{ Vector3.new(160, 60, 2), Vector3.new(0, 30, -90) },
		{ Vector3.new(160, 60, 2), Vector3.new(0, 30, 50) },
		{ Vector3.new(2, 60, 160), Vector3.new(-70, 30, -20) },
		{ Vector3.new(2, 60, 160), Vector3.new(70, 30, -20) },
	}) do
		ctx:part({ size = w[1], at = w[2], color = Color3.fromRGB(226, 222, 206), cast = false })
	end
	ctx:part({
		size = Vector3.new(160, 2, 160),
		at = Vector3.new(0, 60, -20),
		color = Color3.fromRGB(240, 236, 220),
		cast = false,
	})
	-- veils of mist at distances, fog drifting low
	for _, z in ipairs({ -22, -34, -48 }) do
		ctx:part({
			size = Vector3.new(140, 40, 0.2),
			at = Vector3.new(0, 20, z),
			color = Color3.fromRGB(232, 228, 214),
			alpha = 0.55,
			cast = false,
		})
	end
	for _, x in ipairs({ -26, 26 }) do
		ctx:part({
			size = Vector3.new(0.2, 40, 120),
			at = Vector3.new(x, 20, -20),
			color = Color3.fromRGB(232, 228, 214),
			alpha = 0.6,
			cast = false,
		})
	end
	for _, at in ipairs({
		Vector3.new(0, 1, -8),
		Vector3.new(-14, 1, -20),
		Vector3.new(14, 1, -20),
		Vector3.new(0, 1, 8),
	}) do
		local fog = SceneDeaths.emit(ctx, at, Vector3.new(24, 1, 24), {
			tex = "VfxSmoke",
			grid = 8,
			mode = "OneShot",
			color = Color3.fromRGB(236, 232, 220),
			size = { { 0, 8 }, { 1, 14 } },
			alpha = { { 0, 1 }, { 0.4, 0.82 }, { 1, 1 } },
			light = 0,
			lit = 0.7,
			life = { 7, 10 },
			rate = 3,
			speed = { 0.2, 0.6 },
			spread = { 180, 10 },
			rot = { 0, 360 },
		})
		fog:Emit(10)
	end
	ctx:light(Vector3.new(-20, 30, -10), Color3.fromRGB(255, 244, 220), 80, 2.2, true)
	ctx:light(Vector3.new(3, 8, -6), Color3.fromRGB(240, 236, 226), 24, 1.4)
	ctx:light(Vector3.new(0.8, 3.2, -1.0), Color3.fromRGB(250, 244, 230), 9, 1.3)
	ctx:light(Vector3.new(-2.5, 6, -3.5), Color3.fromRGB(250, 244, 230), 14, 0.9)
	-- the big bare tree behind
	local trunk = Vector3.new(-9, 0, -16)
	ctx:part({
		size = Vector3.new(1.6, 16, 1.6),
		at = trunk + Vector3.new(0, 8, 0),
		color = Color3.fromRGB(40, 34, 30),
		material = Enum.Material.Wood,
		shape = "Cylinder",
		rot = Vector3.new(0, 0, 90),
	})
	for k = 1, 7 do
		local a = k * 51
		ctx:part({
			size = Vector3.new(0.4, 7 - k * 0.4, 0.4),
			at = trunk + Vector3.new(math.cos(math.rad(a)) * 2, 12 + k * 0.6, math.sin(math.rad(a)) * 2),
			rot = Vector3.new(0, a, 38 - (k % 3) * 12),
			color = Color3.fromRGB(40, 34, 30),
			material = Enum.Material.Wood,
		})
	end
	-- the rows of headstones (none where the cameras stand)
	for zi, z in ipairs({ -10, -16, -22, -28, -34, 6, 12 }) do
		for x = -24, 24, 4 do
			if not (math.abs(x) < 5 and z > -12 and z < 10) and not (x < -4 and z > 2) then
				local xs = x + (if zi % 2 == 0 then 1.5 else 0)
				local color = if (xs + z) % 3 == 0 then STONE else DARK_STONE
				ctx:part({
					size = Vector3.new(1.3, 1.9, 0.32),
					at = Vector3.new(xs, 0.95, z),
					color = color,
					material = Enum.Material.Marble,
				})
				ctx:part({
					size = Vector3.new(0.32, 1.3, 1.3),
					at = Vector3.new(xs, 1.9, z),
					color = color,
					material = Enum.Material.Marble,
					shape = "Cylinder",
					rot = Vector3.new(0, 90, 0),
				})
			end
		end
	end
	-- the grave: a pale headstone, the name on it, a few white flowers
	local stone = ctx:part({
		size = Vector3.new(2.0, 2.5, 0.4),
		at = GRAVE + Vector3.new(0, 1.25, 0),
		color = STONE,
		material = Enum.Material.Marble,
		name = "Grave",
	})
	ctx:part({
		size = Vector3.new(0.4, 2.0, 2.0),
		at = GRAVE + Vector3.new(0, 2.5, 0),
		color = STONE,
		material = Enum.Material.Marble,
		shape = "Cylinder",
		rot = Vector3.new(0, 90, 0),
	})
	for k = 0, 5 do
		ctx:part({
			size = Vector3.new(0.24, 0.24, 0.24),
			at = GRAVE + Vector3.new(-0.5 + k * 0.2, 0.12, 0.6 + (k % 2) * 0.15),
			color = Color3.fromRGB(250, 250, 244),
			shape = "Ball",
		})
	end

	ctx:grade(0, nil, {
		Saturation = -0.35,
		Contrast = 0.05,
		TintColor = Color3.fromRGB(255, 246, 228),
	}, 0.1)
	return stone
end

local function build(ctx)
	-- the cemetery (modelled: art/scripts/maps/venues/scenes/patriot.py), lit by its own look: the low sun through the
	-- mist behind the saluter, its rays through the oak's branches
	local stone: BasePart? = nil
	if ctx:set() then
		ctx:sunRays(0.09, 0.6)
		-- (a soft fill on the faces from the front-left, the sky's own light; never enough to wash them out)
		ctx:light(Vector3.new(-3.5, 6, -5.5), Color3.fromRGB(255, 240, 220), 15, 0.6)
		ctx:light(Vector3.new(0.6, 1.6, -1.2), Color3.fromRGB(250, 242, 226), 5, 0.25)
	else
		stone = standIn(ctx)
	end
	-- the dead's name on the headstone's face (the modelled stone's face stands at z = -3.59)
	local function engrave(text: string, y: number, h: number)
		local plate = ctx:part({
			size = Vector3.new(1.8, h, 0.05),
			at = GRAVE + Vector3.new(0, y, 0.23),
			alpha = 1,
			cast = false,
			name = "Engraving",
		})
		local l = ctx:text(plate, Enum.NormalId.Back, text, Color3.fromRGB(70, 66, 60), Enum.Font.Merriweather)
		l.TextScaled = true
		return l
	end
	engrave("IN MEMORY OF", 2.15, 0.3)
	local nameLabel = engrave(string.upper(ctx.victimName), 1.62, 0.5)
	nameLabel.Name = "DeadName"
	engrave("A TRUE PATRIOT", 1.1, 0.3)
	engrave("WHO SAVED THE WORLD", 0.75, 0.24)
	ctx.grave = stone

	-- the one saluting, facing the grave
	-- (the friend's own avatar dressed as Snake: his fatigues and bandana from the marketplace, their own head; no one
	-- else in the server: Snake himself, Cast's costume on its own)
	local who: any = "cast:snake"
	if ctx.saluter then
		who = SceneDeaths.Cast.dressed(ctx.saluter, "snake") or ctx.saluter
	end
	local saluter = ctx:actor(who, CFrame.lookAt(Vector3.zero, GRAVE), "scenePatriotSaluter")
	-- (2026-11-15, every cutscene at the death scenes' level, kept to the reference's sunlit morning mist: dust and
	-- pollen drifting slow through the sun's shafts round the saluter and the grave)
	SceneDeaths.emit(ctx, Vector3.new(0, 4.5, -1.5), Vector3.new(12, 7, 12), {
		tex = "VfxGlow",
		color = Color3.fromRGB(255, 240, 214),
		size = { { 0, 0 }, { 0.2, 0.08 }, { 0.8, 0.06 }, { 1, 0 } },
		life = { 4, 6 },
		speed = { 0.05, 0.25 },
		spread = 180,
		accel = Vector3.new(0.12, 0.02, 0),
		rate = 14,
		bright = 0.8,
		light = 0.5,
	})
	local name = ctx.victimName

	-- 0.0 low behind the headstone, rising past its shoulder: the friend beyond it, head bowed, the sun behind them
	ctx:shot(0.0, Vector3.new(-2.5, 1.5, -8.6), Vector3.new(-0.5, 2.7, -2), 40, {
		eye = Vector3.new(-2.9, 3.7, -9.2),
		look = Vector3.new(-0.2, 3.5, -1),
	})
	ctx:say(0.8, "They gave their life for this place.", 2.6)
	-- 3.8 the name, from beside their left shoulder and in past it
	ctx:shot(3.8, Vector3.new(-4.7, 4.2, 0.9), Vector3.new(-0.1, 1.9, -3.6), 40, {
		eye = Vector3.new(-2.6, 2.7, -1.0),
		look = GRAVE + Vector3.new(0, 1.7, 0),
		fov = 34,
	})
	ctx:say(4.1, name .. " was a real hero.", 2.6)
	-- 7.0 the head comes up
	ctx:shot(7.0, Vector3.new(-1.7, 4.0, -4.6), Vector3.new(0, 4.45, 0), 34)
	-- 8.3 the salute, from the waist up, slowly round toward the front of them
	ctx:shot(8.3, Vector3.new(-3.4, 3.7, -5.6), Vector3.new(0.35, 4.0, 0), 38, {
		eye = Vector3.new(-1.4, 3.6, -6.0),
		look = Vector3.new(0.3, 4.1, 0),
	})
	ctx:say(9.4, name .. " was a true patriot.", 2.8)
	-- 12.6 from the side: the stone, the friend, the rows going off into the mist
	ctx:shot(12.6, Vector3.new(-10.5, 2.3, -4.2), Vector3.new(0, 3.2, -1.9), 36, {
		eye = Vector3.new(-10.5, 2.3, -0.6),
		look = Vector3.new(0, 3.2, -1.9),
	})
	-- 16.0 the face, saluting, nearer all the time; a tear
	ctx:shot(16.0, Vector3.new(-1.5, 4.3, -4.4), Vector3.new(0.2, 4.5, 0), 34, {
		eye = Vector3.new(-1.2, 4.35, -3.4),
		look = Vector3.new(0.15, 4.5, 0),
	})
	-- 19.4 up and away over the rows, to the end
	ctx:shot(19.4, Vector3.new(-3.0, 4.2, -9.5), Vector3.new(0, 3.0, -1.5), 44, {
		eye = Vector3.new(-6.0, 15.0, -24.0),
		look = Vector3.new(0, 2.0, 4),
		fov = 50,
	})
	-- the morning: air over the field, birds far off, the stone's quiet, the sleeve going up, one bell at the end
	ctx:sound(0, "clockWind", { volume = 0.35, looped = true })
	ctx:sound(0, "greenBirds", { volume = 0.5, looped = true })
	ctx:sound(6.9, "darkSigh", { volume = 0.35 })
	ctx:sound(8.55, "caseCoat", { volume = 0.8 })
	ctx:sound(9.12, "roofBrush", { volume = 0.35 })
	ctx:sound(18.2, "darkSigh", { volume = 0.3, pitch = 0.92 })
	ctx:sound(19.4, "bell", { volume = 0.5 })
	-- a tear down the cheek
	ctx:at(17.2, function()
		local h = saluter and ctx:limb(saluter, "Head")
		if not h then
			return
		end
		local spark = Vfx.Emit.point(h.CFrame)
		local glint = Vfx.Emit.make(spark, {
			tex = "VfxGlow",
			color = Color3.fromRGB(235, 245, 255),
			size = { { 0, 0.09 }, { 1, 0.03 } },
			life = 0.18,
			rate = 50,
			speed = 0.001,
			light = 1,
			bright = 2,
			z = 2,
		})
		local began = os.clock()
		Vfx.Clock.every(function()
			local u = (os.clock() - began) / 1.6
			if u >= 1 or not h.Parent then
				glint.Enabled = false
				Vfx.Clock.after(0.4, function()
					spark:Destroy()
				end)
				return false
			end
			spark.CFrame = h.CFrame * CFrame.new(-0.24, 0.08 - 0.42 * u, -0.61)
			return true
		end)
	end)
end

return { length = 23, build = build }
