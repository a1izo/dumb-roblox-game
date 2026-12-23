-- Let's dance! (16.4 s, its last 2.4 the name over it: SCENE_AFTER; rebuilt 2026-12-22, the owner's mark: redo). A fight that
-- was already lost, and the one held breath before the cut that ends it. The victim plays the swordsman with the red blade,
-- the killer is the cyborg with the white hair. The acting, the cameras and the lamps are the shot DeathSam
-- (art/scripts/cinema/shots/death_sam.py), played over the desert set (maps/venues/scenes/sam.py); the sparks, the blades'
-- after-images, the blood and the few marks on the picture are here. Red is kept for the blades and the blood.
-- Source notes: art/refs/deaths/sam.md and art/refs/cinema/DeathSam.toml.

local Cast = require(script.Parent.Cast)
local SceneDeaths = require(script.Parent)
local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Splat = require(script.Parent.Splat)
local Vfx = require(script.Parent.Parent.Vfx)

local SHOT = "DeathSam"
-- (as in death_sam.py: where the set stands in its import, and the moments)
local CELL = Vector3.new(3000, 0, 0)
local OPEN, FIRST, SECOND, SLOW, LOCK, CUT, ALONE = 1.9, 2.27, 2.77, 3.15, 4.4, 5.36, 6.1
local THRUST, IN, DROP, PULL, FLICK, KNEE, NAMED = 9.32, 9.4, 10.35, 11.72, 12.36, 13.15, 14

-- The brush character "cut" (art/scripts/ui: UiZanKanji).
local ZAN = "rbxassetid://96312430448376"
local SPARK = Color3.fromRGB(255, 158, 60)
local HOT = Color3.fromRGB(255, 236, 204)
local EDGE = Color3.fromRGB(232, 24, 32)
local LOCKED = Color3.fromRGB(118, 255, 186)

-- A blade in a fist (Costumes murasama and redBlade): its tip and its guard, in the arm's own frame.
type Blade = { slot: string, tip: Vector3, guard: Vector3 }
local LONG: Blade = { slot = "killer", tip = Vector3.new(0, -0.93, -3.78), guard = Vector3.new(0, -1.05, -0.95) }
local SHORT: Blade = { slot = "victim", tip = Vector3.new(0, -0.93, -3.18), guard = Vector3.new(0, -1.05, -0.8) }

local function sparks(at: Vector3, way: Vector3, amount: number, fast: number?)
	local k = fast or 1
	Vfx.Emit.burst(CFrame.lookAt(at, at + way) * CFrame.Angles(math.rad(-90), 0, 0), {
		tex = "VfxEmber",
		color = { { 0, HOT }, { 0.25, SPARK }, { 1, Color3.fromRGB(190, 60, 16) } },
		size = { { 0, 0.13 }, { 1, 0.02 } },
		squash = -2.2,
		face = "along",
		life = { 0.25, 0.7 },
		speed = { 7 * k, 22 * k },
		spread = 46,
		dir = Enum.NormalId.Top,
		accel = Vector3.new(0, -34, 0),
		light = 1,
		lit = 0,
		bright = 3,
	}, amount)
end

-- The after-image of a blade: a strip of light laid between where the blade was and where it is, every frame from t0 to t1,
-- white at the edge and red behind it, each piece gone in a fifth of a second.
local function afterimage(ctx, bodies: { [string]: Model }, blade: Blade, t0: number, t1: number)
	local length = (blade.tip - blade.guard).Magnitude
	local width = length * 0.76
	-- (the blade in a fist at `arm`: its middle a little toward the tip, x out of the flat of it, y along it)
	local function lie(arm: CFrame): CFrame
		local tip, guard = arm * blade.tip, arm * blade.guard
		return CFrame.new(guard:Lerp(tip, 0.62)) * CFrame.fromMatrix(Vector3.zero, arm.RightVector, (tip - guard).Unit)
	end
	-- One strip from where the blade was to where it is.
	local function strip(was: CFrame, now: CFrame)
		local move = now.Position - was.Position
		if move.Magnitude < 0.05 then
			return
		end
		local holder = Vfx.Emit.point(CFrame.new(now.Position), Vector3.new(0.05, 0.05, 0.05))
		local function point(frame: CFrame, shift: number): Attachment
			-- (a beam leaves along its attachment's x and is as wide as its y: the way the blade moves, and the blade)
			local up = frame.UpVector
			local a = Instance.new("Attachment")
			a.Parent = holder
			a.WorldCFrame = CFrame.fromMatrix(frame.Position + up * shift, (move - up * move:Dot(up)).Unit, up)
			return a
		end
		local bands = {}
		for index, band in ipairs({
			{ color = EDGE, width = width, shift = 0, alpha = 0.55, bright = 1.4 },
			{ color = HOT, width = width * 0.2, shift = width * 0.4, alpha = 0.15, bright = 2.6 },
		}) do
			local beam = Vfx.Beams.make(point(was, band.shift), point(now, band.shift), {
				color = band.color,
				width = band.width,
				bright = band.bright,
				light = 1,
				alpha = NumberSequence.new(band.alpha),
				faceCamera = false,
				segments = 1,
				z = index * 0.05,
			}, holder)
			beam.Texture = "" -- (a plain strip: every picture fades at its ends, which would cut the arc in pieces)
			table.insert(bands, { beam = beam, alpha = band.alpha })
		end
		Vfx.Clock.tween(0.2, nil, function(u)
			for _, band in ipairs(bands) do
				band.beam.Transparency = NumberSequence.new(band.alpha + (1 - band.alpha) * u)
			end
		end, function()
			holder:Destroy()
		end)
	end
	local before: CFrame? = nil
	ctx:during(t0, t1, function()
		local body = bodies[blade.slot]
		local arm = body and body:FindFirstChild("Right Arm")
		if not arm or not arm:IsA("BasePart") then
			return
		end
		local was, now = before, arm.CFrame
		before = now
		if not was or (was.Position - now.Position).Magnitude > 6 then
			return
		end
		-- (on a slow machine the arm turns far between two frames: small steps, so the arc stays round)
		local _, turned = was:ToObjectSpace(now):ToAxisAngle()
		local steps = math.clamp(math.ceil(math.abs(turned) / 0.16), 1, 10)
		local last = lie(was)
		for k = 1, steps do
			local next = lie(was:Lerp(now, k / steps))
			strip(last, next)
			last = next
		end
	end)
end

-- The last of the light along the whole horizon, behind the ridge: pale gold at the ground, gone into the cloud above it. The
-- hills and the two of them stand black against it.
local function horizon(ctx)
	local FAR, HIGH, COUNT = 340, 210, 12
	for k = 1, COUNT do
		local a = k * 2 * math.pi / COUNT
		local at = Vector3.new(math.sin(a) * FAR, HIGH / 2 - 30, math.cos(a) * FAR)
		local panel = ctx:part({
			size = Vector3.new(2 * (FAR - 0.5) * math.tan(math.pi / COUNT), HIGH, 1),
			at = at,
			rot = Vector3.new(0, math.deg(a), 0),
			alpha = 1,
			name = "Horizon",
			cast = false,
		})
		local gui = Instance.new("SurfaceGui")
		gui.Face = Enum.NormalId.Front
		gui.LightInfluence = 0
		gui.Brightness = 1.9
		gui.MaxDistance = 0
		gui.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
		gui.CanvasSize = Vector2.new(64, 256)
		local light = Instance.new("Frame")
		light.BorderSizePixel = 0
		light.BackgroundColor3 = Color3.new(1, 1, 1)
		light.Size = UDim2.fromScale(1, 1)
		light.Parent = gui
		local fall = Instance.new("UIGradient")
		fall.Rotation = 90
		fall.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, Color3.fromRGB(150, 134, 112)),
			ColorSequenceKeypoint.new(0.45, Color3.fromRGB(206, 180, 136)),
			ColorSequenceKeypoint.new(1, Color3.fromRGB(246, 222, 172)),
		})
		fall.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.3, 0.7),
			NumberSequenceKeypoint.new(0.62, 0.12),
			NumberSequenceKeypoint.new(1, 0),
		})
		fall.Parent = light
		gui.Parent = panel
	end
end

local function build(ctx)
	horizon(ctx)
	if ctx:set() == nil then
		-- (the import that holds the desert is missing: plain ground, never a fight in the air)
		ctx:part({
			size = Vector3.new(400, 1, 400),
			at = Vector3.new(0, -0.5, 0),
			color = Color3.fromRGB(122, 98, 70),
			material = Enum.Material.Ground,
		})
	end
	local bodies: { [string]: Model } = {}
	local over = false
	table.insert(ctx.cleanups, function()
		over = true
	end)
	local cyborg = Cast.get("raiden")
	task.spawn(function()
		ShotPlayer.play(SHOT, {
			at = ctx.zero,
			base = ctx.origin.Position - CELL,
			cast = if ctx.victim then { victim = ctx.victim } else nil,
			models = if cyborg then { killer = cyborg } else nil,
			onActor = function(slot: string, model: Model)
				bodies[slot] = model
				if slot == "killer" then
					ctx:wear(model, "cyborgHead")
				end
			end,
			stop = function()
				return over
			end,
		})
	end)
	local hud = ctx:layer(4)

	local function chest(slot: string): Vector3
		local body = bodies[slot]
		local torso = body and body:FindFirstChild("Torso")
		return if torso and torso:IsA("BasePart") then torso.Position else ctx:world(Vector3.new(0, 3, 2.5))
	end
	local function sound(t: number, slot: string, options: { [string]: any })
		ctx:at(t, function()
			Sfx.play(slot, options)
		end)
	end

	-- The ground's wind: dust low over the hills, grit across the lens.
	SceneDeaths.emit(ctx, Vector3.new(0, 0.8, -26), Vector3.new(60, 1, 6), {
		tex = "VfxSmoke",
		grid = 8,
		startRandom = true,
		color = Color3.fromRGB(214, 184, 142),
		size = { { 0, 2 }, { 1, 7 } },
		alpha = { { 0, 1 }, { 0.3, 0.88 }, { 1, 1 } },
		life = { 3, 4.5 },
		speed = { 9, 14 },
		dir = Enum.NormalId.Back,
		spread = 8,
		lit = 0.9,
		rate = 9,
	}, 0)

	-- The lock: the blades grind, and spit when the push changes hands.
	ctx:during(0.2, OPEN - 0.05, function(t)
		if (t * 60) % 4 < 1 then
			sparks(ctx:world(Vector3.new(0, 4.55, 0.1)), Vector3.new(-0.7, 0.7, math.sin(t * 9)), 2, 0.6)
		end
	end)
	for _, t in ipairs({ 0.5, 0.95, 1.45, 1.8 }) do
		ctx:at(t, function()
			sparks(ctx:world(Vector3.new(0, 4.55, 0.1)), Vector3.new(-0.5, 1, 0), 14)
			Sfx.play("knifeScrape", { volume = 0.7, pitch = 1.1 + t * 0.2 })
		end)
	end

	-- Thrown open, and two cuts.
	ctx:at(OPEN + 0.06, function()
		local at = ctx:world(Vector3.new(0.4, 4.7, 0.9))
		sparks(at, Vector3.new(0, 0.6, 1), 34, 1.3)
		Vfx.Screen.shake(0.9, 0.3)
		Sfx.play("realmMetal1", { volume = 1.1, pitch = 1.25 })
	end)
	local hits: TextLabel? = nil
	for k, t in ipairs({ FIRST, SECOND }) do
		ctx:at(t, function()
			local at = chest("victim")
			local way = if k == 1 then Vector3.new(0.9, 0.2, 0.5) else Vector3.new(-0.2, 1, 0.5)
			Splat.spray(at + Vector3.new(0, 0.2, -0.5), way, 2)
			sparks(at + Vector3.new(0, 0.3, -0.5), way, 16)
			Vfx.Screen.shake(0.5, 0.2)
			Sfx.play("knifeScrape", { volume = 1, pitch = 1.7 })
			Sfx.play("bodyFall", { volume = 0.6, pitch = 1.6 })
			local label = hits
			if not label then
				label = Instance.new("TextLabel")
				label.Name = "Hits"
				label.BackgroundTransparency = 1
				label.AnchorPoint = Vector2.new(1, 0.5)
				label.Position = UDim2.fromScale(0.93, 0.36)
				label.Size = UDim2.fromScale(0.3, 0.09)
				label.FontFace = Font.fromName("Michroma", Enum.FontWeight.Bold)
				label.TextScaled = true
				label.TextXAlignment = Enum.TextXAlignment.Right
				label.TextColor3 = HOT
				label.TextStrokeColor3 = Color3.fromRGB(60, 24, 10)
				label.TextStrokeTransparency = 0.5
				label.Parent = hud
				hits = label
			end
			label.Text = if k == 1 then "1 HIT" else "2 HITS"
			label.Position = UDim2.fromScale(0.945, 0.36)
			ctx:tween(label, 0.12, { Position = UDim2.fromScale(0.93, 0.36) })
		end)
	end
	afterimage(ctx, bodies, SHORT, OPEN + 0.02, OPEN + 0.16)
	afterimage(ctx, bodies, LONG, OPEN + 0.02, 2.44)
	afterimage(ctx, bodies, LONG, 2.6, 2.86)

	-- The held breath: the world blue and nearly still, the brush character down the right half of the picture.
	ctx:grade(SLOW, CUT, { Saturation = -0.55, Contrast = 0.12, TintColor = Color3.fromRGB(150, 200, 255) }, 0.08)
	ctx:at(SLOW, function()
		if hits then
			hits:Destroy()
		end
		Sfx.play("realmRumble", { volume = 0.8, pitch = 0.7 })
		Sfx.play("realmMetal2", { volume = 0.8, pitch = 0.5 })
		local sign = Instance.new("ImageLabel")
		sign.Name = "Zan"
		sign.BackgroundTransparency = 1
		sign.AnchorPoint = Vector2.new(0.5, 0.5)
		sign.Position = UDim2.fromScale(0.76, 0.5)
		sign.Size = UDim2.fromScale(0.68, 0.68)
		sign.SizeConstraint = Enum.SizeConstraint.RelativeYY
		sign.Image = ZAN
		sign.Rotation = -3
		local paint = Instance.new("UIGradient")
		paint.Rotation = 90
		paint.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.45, 0),
			NumberSequenceKeypoint.new(0.55, 1),
			NumberSequenceKeypoint.new(1, 1),
		})
		paint.Offset = Vector2.new(0, -1)
		paint.Parent = sign
		sign.Parent = hud
		ctx:tween(paint, 0.3, { Offset = Vector2.new(0, 0.6) })
		ctx:tween(sign, LOCK - SLOW, { Size = UDim2.fromScale(0.72, 0.72) }, Enum.EasingStyle.Linear)
		ctx:atNow(LOCK, function()
			sign:Destroy()
		end)
	end)
	for k = 0, 2 do
		sound(SLOW + 0.35 + k * 0.7, "heartbeat", { volume = 0.9, pitch = 0.8 })
	end

	-- The lock on his chest: four corners closing, the line of the cut through them, what is left of his life.
	local function corners(size: number): Frame
		local box = Instance.new("Frame")
		box.Name = "Lock"
		box.BackgroundTransparency = 1
		box.AnchorPoint = Vector2.new(0.5, 0.5)
		box.Size = UDim2.fromScale(size, size)
		box.SizeConstraint = Enum.SizeConstraint.RelativeYY
		for _, x in ipairs({ 0, 1 }) do
			for _, y in ipairs({ 0, 1 }) do
				for _, wide in ipairs({ true, false }) do
					local bar = Instance.new("Frame")
					bar.BorderSizePixel = 0
					bar.BackgroundColor3 = LOCKED
					bar.AnchorPoint = Vector2.new(x, y)
					bar.Position = UDim2.fromScale(x, y)
					bar.Size = if wide then UDim2.new(0.26, 0, 0, 3) else UDim2.new(0, 3, 0.26, 0)
					bar.Parent = box
				end
			end
		end
		return box
	end
	local function life(text: string, color: Color3): TextLabel
		local label = Instance.new("TextLabel")
		label.Name = "Life"
		label.BackgroundTransparency = 1
		label.Size = UDim2.fromScale(0.2, 0.05)
		label.FontFace = Font.fromName("Michroma")
		label.TextScaled = true
		label.TextXAlignment = Enum.TextXAlignment.Left
		label.TextColor3 = color
		label.TextStrokeTransparency = 0.6
		label.Text = text
		label.Parent = hud
		return label
	end
	ctx:at(LOCK + 0.1, function()
		Sfx.play("uiClick", { volume = 1.2, pitch = 1.5 })
		local box = corners(0.62)
		box.Parent = hud
		ctx:tween(box, 0.22, { Size = UDim2.fromScale(0.3, 0.3) }, Enum.EasingStyle.Back)
		local line = Instance.new("Frame")
		line.Name = "CutLine"
		line.BorderSizePixel = 0
		line.BackgroundColor3 = LOCKED
		line.AnchorPoint = Vector2.new(0.5, 0.5)
		line.Position = UDim2.fromScale(0.5, 0.5)
		line.Rotation = 8
		line.Size = UDim2.new(0, 2, 0, 0)
		line.Parent = box
		ctx:tween(line, 0.4, { Size = UDim2.new(0, 2, 1.7, 0) })
		local left = life("0.1%", LOCKED)
		ctx:during(LOCK + 0.1, CUT, function()
			local at = ctx:screen(chest("victim"))
			box.Position = UDim2.fromScale(at.X, at.Y)
			left.Position = UDim2.new(at.X, 0, at.Y, 0) + UDim2.fromScale(0.1, -0.13)
		end)
		ctx:atNow(CUT, function()
			box:Destroy()
			left:Destroy()
		end)
	end)

	-- The cut: the colour comes back on the frame it lands.
	afterimage(ctx, bodies, LONG, CUT - 0.14, CUT + 0.14)
	ctx:at(CUT, function()
		local at = chest("victim") + Vector3.new(0, 0.3, -0.6)
		-- (one line of light, top to bottom: where the blade went)
		local _, fade = Vfx.Beams.line(at + Vector3.new(0, 4.5, 0.4), at + Vector3.new(0, -3.4, -0.3), {
			color = HOT,
			width = 0.34,
			bright = 4,
			z = 1,
		})
		fade(0.35)
		sparks(at, Vector3.new(-0.3, 1, 0.3), 60, 1.5)
		Splat.spray(at, Vector3.new(-0.2, 1, 0.6), 2)
		Splat.spray(at, Vector3.new(-0.7, 0.2, 0.8), 1.4)
		Vfx.Screen.flash(Color3.fromRGB(255, 224, 190), 0.35, 0.22)
		Vfx.Screen.shake(1.4, 0.4)
		Sfx.play("gameDiveImpact", { volume = 1.1, pitch = 1.3 })
		Sfx.play("realmMetal1", { volume = 1.2, pitch = 1.6 })
		Splat.screen(hud, { at = Vector2.new(0.87, 0.24), size = 0.5, image = 2, seed = 4, hold = 0.45, fade = 0.35 })
		Splat.ground(
			ctx.stage.folder,
			ctx:world(Vector3.new(0.2, 0.02, 4.4)),
			Vector3.yAxis,
			2.6,
			{ image = 1, seed = 3 }
		)
		Splat.ground(
			ctx.stage.folder,
			ctx:world(Vector3.new(-0.9, -0.02, 5.6)),
			Vector3.yAxis,
			1.7,
			{ image = 4, seed = 8 }
		)
	end)
	Splat.drips(ctx, function()
		local body = bodies.victim
		local arm = body and body:FindFirstChild("Left Arm")
		return if arm and arm:IsA("BasePart") then arm else nil
	end, Vector3.new(0, -1, 0), ALONE - 0.1, KNEE + 1.5, 0.16)
	for _, t in ipairs({ 6.35, 6.72 }) do
		sound(t, "bodyFall", { volume = 0.35, pitch = 1.8 })
	end

	-- He comes: iron on stones.
	for k, t in ipairs({ 6.9, 7.35, 7.75, 8.12 }) do
		sound(t, "realmMetal2", { volume = 0.3 + k * 0.08, pitch = 1.5 })
	end

	-- The thrust.
	afterimage(ctx, bodies, LONG, THRUST - 0.14, THRUST + 0.04)
	ctx:at(IN - 0.02, function()
		local at = chest("victim")
		Splat.spray(at + Vector3.new(0, 0.1, 0.7), Vector3.new(-0.2, 0.35, 1), 2)
		Splat.spray(at + Vector3.new(-0.3, 0.1, -0.6), Vector3.new(-0.8, 0.5, -0.4), 1.2)
		sparks(at + Vector3.new(0, 0.1, 0.7), Vector3.new(0, 0.4, 1), 18)
		Vfx.Screen.shake(1.1, 0.35)
		Sfx.play("gameDiveImpact", { volume = 1, pitch = 1.6 })
		Sfx.play("knifeScrape", { volume = 1.1, pitch = 1.3 })
		Splat.screen(hud, { at = Vector2.new(0.9, 0.74), size = 0.42, image = 3, seed = 11, hold = 0.7, fade = 0.5 })
		Splat.ground(
			ctx.stage.folder,
			ctx:world(Vector3.new(-0.2, 0.02, 7.4)),
			Vector3.yAxis,
			2.8,
			{ image = 4, seed = 5 }
		)
		-- (what was left of his life, gone)
		local left = life("0.0%", HOT)
		ctx:during(IN, IN + 1.1, function()
			local p = ctx:screen(chest("victim"))
			left.Position = UDim2.new(p.X, 0, p.Y, 0) + UDim2.fromScale(0.12, -0.04)
		end)
		ctx:atNow(IN + 0.8, function()
			ctx:tween(left, 0.25, { TextTransparency = 1, TextStrokeTransparency = 1 })
		end)
		ctx:atNow(IN + 1.1, function()
			left:Destroy()
		end)
	end)
	sound(IN + 0.5, "heartbeat", { volume = 1, pitch = 0.7 })
	sound(IN + 1.4, "heartbeat", { volume = 0.8, pitch = 0.6 })
	-- his sword on the stones
	ctx:at(DROP + 0.6, function()
		Sfx.play("realmMetal1", { volume = 0.9, pitch = 1.9 })
	end)

	-- Out, and the blood thrown off the blade.
	afterimage(ctx, bodies, LONG, PULL - 0.08, PULL + 0.12)
	ctx:at(PULL, function()
		local at = chest("victim") + Vector3.new(0, 0, -0.6)
		Splat.spray(at, Vector3.new(-0.1, 0.5, -1), 2)
		Splat.ground(
			ctx.stage.folder,
			ctx:world(Vector3.new(-0.3, 0.02, 3.6)),
			Vector3.yAxis,
			2.4,
			{ image = 4, seed = 13 }
		)
		Sfx.play("knifeScrape", { volume = 1.1, pitch = 1.5 })
		Vfx.Screen.shake(0.5, 0.25)
	end)
	afterimage(ctx, bodies, LONG, FLICK - 0.2, FLICK + 0.12)
	ctx:at(FLICK, function()
		local body = bodies.killer
		local arm = body and body:FindFirstChild("Right Arm")
		if arm and arm:IsA("BasePart") then
			Splat.spray(arm.CFrame * LONG.tip, Vector3.new(-0.7, -0.4, -0.3), 0.8)
		end
		Sfx.play("knifeScrape", { volume = 0.6, pitch = 2 })
	end)
	ctx:at(KNEE, function()
		Sfx.play("kneel", { volume = 1 })
		Vfx.Emit.burst(ctx:world(Vector3.new(-0.5, 0.2, 6.6)), {
			tex = "VfxSmoke",
			grid = 8,
			startRandom = true,
			color = Color3.fromRGB(196, 164, 122),
			size = { { 0, 0.5 }, { 1, 2 } },
			alpha = { { 0, 0.7 }, { 1, 1 } },
			life = { 0.7, 1.2 },
			speed = { 1.5, 3 },
			spread = 70,
			dir = Enum.NormalId.Top,
			lit = 0.9,
		}, 5)
	end)

	ctx:at(NAMED, function()
		if ctx.closing then
			table.insert(ctx.cleanups, ctx.closing())
		end
	end)
end

return { length = 16.4, closes = true, build = build, shot = SHOT }
