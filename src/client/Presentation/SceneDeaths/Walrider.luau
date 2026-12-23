-- Walrider (plan 05, rebuilt 2026-12-23 after the owner's "Redo"). A dark lab, a camcorder with night vision, and
-- somebody who is only there on the film. The acting, the cameras and the lamps are the shot DeathFilm
-- (art/scripts/cinema/shots/death_film.py, notes in art/refs/cinema/DeathFilm.toml); here is what the camcorder does to the
-- picture, the body made of swarm, the blood, the sounds and the name.

local TweenService = game:GetService("TweenService")

local Motion = require(script.Parent.Parent.Parent.UI.Core.Motion)
local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Splat = require(script.Parent.Splat)
local Stage = require(script.Parent.Parent.Stage)
local Textures = require(script.Parent.Parent.Parent.UI.Kit.Textures)
local Vfx = require(script.Parent.Parent.Vfx)

local SHOT = "DeathFilm"
local CELL = Vector3.new(2000, 0, 0)
-- When the picture is the camcorder's own.
local FILM = { { 2.4, 5.0 }, { 6.7, 8.1 }, { 10.4, 14.3 } }
local NEAR = 4.62
local FACE = 7.4
local GRAB, LET = 8.22, 8.34
local STAB, FREE, DOWN = 11.3, 12.0, 12.75
local SEES, FLAT = 12.95, 14.3
-- Bursts of static on the film: when, and how long.
local BURSTS = {
	{ 2.4, 0.1 },
	{ 4.02, 0.07 },
	{ NEAR - 0.05, 0.13 },
	{ 4.92, 0.08 },
	{ 6.7, 0.08 },
	{ FACE - 0.03, 0.1 },
	{ 7.98, 0.12 },
	{ 10.4, 0.12 },
	{ STAB, 0.08 },
	{ SEES + 0.04, 0.08 },
	{ 13.7, 0.06 },
	{ 14.02, 0.28 },
}

local PALE = Color3.fromRGB(206, 216, 210)
local SOOT = Color3.fromRGB(16, 18, 18)
local INK = Color3.fromRGB(226, 255, 232)
local RED = Color3.fromRGB(255, 58, 50)
local MONO = Font.fromName("RobotoMono", Enum.FontWeight.Medium)

local function ui(parent: Instance, class: string, props: { [string]: any }): any
	local item = Instance.new(class) :: any
	for key, value in pairs(props) do
		item[key] = value
	end
	item.Parent = parent
	return item
end

local function filming(t: number): boolean
	for _, span in ipairs(FILM) do
		if t >= span[1] and t < span[2] then
			return true
		end
	end
	return false
end

-- The body: no suit, no skin, pale and half see-through, holes where a face looks out, and the swarm that makes it
-- coming off every limb. Returns what shows it and hides it.
local function haunt(model: Model): (boolean) -> ()
	local shown: { [BasePart]: number } = {}
	local swarm: { ParticleEmitter } = {}
	for _, item in ipairs(model:GetDescendants()) do
		local worn = item:IsA("Shirt") or item:IsA("Pants") or item:IsA("Decal")
		if worn or (item:IsA("BasePart") and string.find(item.Name, "Tie")) then
			item:Destroy()
		end
	end
	for _, item in ipairs(model:GetChildren()) do
		if item:IsA("BasePart") and item.Name ~= "HumanoidRootPart" then
			item.Color = PALE
			item.Material = Enum.Material.SmoothPlastic
			item.CastShadow = false
			shown[item] = 0.42
			local wide = item.Name == "Torso"
			table.insert(
				swarm,
				Vfx.Emit.make(item, {
					tex = "VfxSmoke",
					grid = 8,
					startRandom = true,
					color = PALE,
					size = { { 0, 0.7 }, { 0.5, if wide then 2.2 else 1.5 }, { 1, 0.9 } },
					alpha = { { 0, 1 }, { 0.2, 0.55 }, { 0.7, 0.75 }, { 1, 1 } },
					life = { 0.5, 1.1 },
					speed = { 0.4, 1.6 },
					spread = 180,
					rot = { 0, 360 },
					spin = { -60, 60 },
					accel = Vector3.new(0, 1.2, 0),
					drag = 1,
					light = 0.2,
					lit = 0.5,
					rate = if wide then 26 else 14,
				})
			)
			table.insert(
				swarm,
				Vfx.Emit.make(item, {
					tex = "VfxChunk",
					grid = 2,
					fps = 0,
					startRandom = true,
					color = SOOT,
					size = { { 0, 0.05 }, { 0.3, 0.13 }, { 1, 0.04 } },
					life = { 0.3, 0.8 },
					speed = { 1.5, 5 },
					spread = 180,
					drag = 3,
					rot = { 0, 360 },
					light = 0,
					lit = 0.2,
					rate = if wide then 60 else 32,
				})
			)
		end
	end
	local head = model:FindFirstChild("Head")
	if head and head:IsA("BasePart") then
		for _, hole in ipairs({
			{ Vector3.new(0.4, 0.5, 0.3), Vector3.new(-0.27, 0.1, -0.52), 12 },
			{ Vector3.new(0.4, 0.5, 0.3), Vector3.new(0.27, 0.1, -0.52), -12 },
			{ Vector3.new(0.34, 0.62, 0.3), Vector3.new(0, -0.44, -0.5), 0 },
		}) do
			local pit = Instance.new("Part")
			pit.Name = "Hollow"
			pit.Size = hole[1]
			pit.Color = SOOT
			pit.Material = Enum.Material.SmoothPlastic
			pit.CanCollide = false
			pit.CanQuery = false
			pit.CanTouch = false
			pit.CastShadow = false
			pit.Massless = true
			ui(pit, "SpecialMesh", { MeshType = Enum.MeshType.Sphere })
			pit.CFrame = head.CFrame * CFrame.new(hole[2]) * CFrame.Angles(0, 0, math.rad(hole[3]))
			ui(pit, "WeldConstraint", { Part0 = head, Part1 = pit })
			pit.Parent = model
			shown[pit] = 0.06
		end
	end
	return function(on: boolean)
		for part, alpha in pairs(shown) do
			part.Transparency = if on then alpha else 1
		end
		for _, emitter in ipairs(swarm) do
			emitter.Enabled = on
			if not on then
				emitter:Clear()
			end
		end
	end
end

local function build(ctx)
	local set = ctx:set()
	if set == nil then
		-- (the import that holds the lab is missing: a plain floor and three walls)
		for _, box in ipairs({
			{ Vector3.new(20, 1, 36), Vector3.new(0, -0.5, -1) },
			{ Vector3.new(1, 12, 36), Vector3.new(-10, 6, -1) },
			{ Vector3.new(1, 12, 36), Vector3.new(10, 6, -1) },
			{ Vector3.new(20, 12, 1), Vector3.new(0, 6, 16) },
		}) do
			ctx:part({
				size = box[1],
				at = box[2],
				color = Color3.fromRGB(96, 106, 112),
				material = Enum.Material.Concrete,
			})
		end
	end
	-- The power is out: every lamp of the room is off, and the glass of its tubes is dark.
	for _, lamp in ipairs(if set then set:GetDescendants() else {}) do
		if lamp:IsA("Light") then
			lamp.Enabled = false
		end
	end
	for _, z in ipairs({ -7, -12.5, -17 }) do
		for _, x in ipairs({ -3, 3 }) do
			ctx:part({
				size = Vector3.new(5.2, 0.2, 0.7),
				at = Vector3.new(x, 10.72, z),
				color = Color3.fromRGB(52, 56, 58),
				cast = false,
			})
		end
	end

	local bodies: { [string]: Model } = {}
	local show: ((boolean) -> ())? = nil
	local over = false
	table.insert(ctx.cleanups, function()
		over = true
	end)
	local function sound(t: number, slot: string, options: { [string]: any }?)
		ctx:at(t, function()
			Sfx.play(slot, options)
		end)
	end
	local function loop(t0: number, t1: number, slot: string, options: { [string]: any })
		options.looped = true
		ctx:at(t0, function()
			local playing = Sfx.play(slot, options)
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

	task.spawn(function()
		ShotPlayer.play(SHOT, {
			at = ctx.zero,
			base = ctx.origin.Position - CELL,
			cast = if ctx.victim then { victim = ctx.victim } else nil,
			models = { thing = Stage.figure() },
			onActor = function(slot: string, model: Model)
				bodies[slot] = model
				if slot == "thing" then
					show = haunt(model)
					show(false)
				end
			end,
			stop = function()
				return over
			end,
		})
	end)
	local function limb(slot: string, name: string): BasePart?
		local body = bodies[slot]
		return if body then ctx:limb(body, name) else nil
	end

	-- What the camcorder makes of it: everything pale green, grain that never sits still, its marks and its battery.
	local film = ctx:layer(3)
	film.Visible = false
	ui(film, "Frame", {
		Name = "Lines",
		BackgroundTransparency = 1,
		Size = UDim2.fromScale(1, 1),
	})
	for k = 0, 71 do
		ui(film.Lines, "Frame", {
			BackgroundColor3 = Color3.new(0, 0, 0),
			BackgroundTransparency = 0.88,
			BorderSizePixel = 0,
			Position = UDim2.fromScale(0, k / 72),
			Size = UDim2.fromScale(1, 1 / 180),
		})
	end
	-- (the static stays inside the picture, off the black bars)
	local plate = ui(film, "Frame", {
		BackgroundTransparency = 1,
		ClipsDescendants = true,
		Position = UDim2.fromScale(0, 0.11),
		Size = UDim2.fromScale(1, 0.78),
	})
	local function grain(alpha: number, tile: number): any
		return ui(plate, "ImageLabel", {
			BackgroundTransparency = 1,
			Image = Textures.id("UiGrain"),
			ImageTransparency = alpha,
			ScaleType = Enum.ScaleType.Tile,
			TileSize = UDim2.fromOffset(tile, tile),
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromScale(1.4, 1.4),
		})
	end
	local fine, coarse = grain(0.72, 220), grain(1, 520)
	for _, side in ipairs({ 0, 180 }) do -- (the picture falls off toward the edges)
		local edge = ui(film, "Frame", {
			BackgroundColor3 = Color3.new(0, 0, 0),
			BorderSizePixel = 0,
			AnchorPoint = Vector2.new(side / 180, 0),
			Position = UDim2.fromScale(side / 180, 0.11),
			Size = UDim2.fromScale(0.28, 0.78),
		})
		ui(edge, "UIGradient", {
			Rotation = side,
			Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0.25),
				NumberSequenceKeypoint.new(0.5, 0.75),
				NumberSequenceKeypoint.new(1, 1),
			}),
		})
	end
	local function label(text: string, at: UDim2, right: boolean?, color: Color3?): any
		return ui(film, "TextLabel", {
			BackgroundTransparency = 1,
			AnchorPoint = Vector2.new(if right then 1 else 0, 0.5),
			Position = at,
			Size = UDim2.fromScale(0.3, 0.042),
			FontFace = MONO,
			TextScaled = true,
			TextXAlignment = if right then Enum.TextXAlignment.Right else Enum.TextXAlignment.Left,
			TextColor3 = color or INK,
			TextStrokeTransparency = 0.6,
			Text = text,
		})
	end
	for _, corner in ipairs({ { 0.06, 0.17, 0, 0 }, { 0.94, 0.17, 1, 0 }, { 0.06, 0.83, 0, 1 }, { 0.94, 0.83, 1, 1 } }) do
		for _, size in ipairs({ UDim2.new(0.03, 0, 0, 2), UDim2.new(0, 2, 0.05, 0) }) do
			ui(film, "Frame", {
				BackgroundColor3 = INK,
				BackgroundTransparency = 0.25,
				BorderSizePixel = 0,
				AnchorPoint = Vector2.new(corner[3], corner[4]),
				Position = UDim2.fromScale(corner[1], corner[2]),
				Size = size,
			})
		end
	end
	local dot = ui(film, "Frame", {
		BackgroundColor3 = RED,
		BorderSizePixel = 0,
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.fromScale(0.075, 0.215),
		Size = UDim2.fromScale(0.026, 0.026),
		SizeConstraint = Enum.SizeConstraint.RelativeYY,
	})
	ui(dot, "UICorner", { CornerRadius = UDim.new(1, 0) })
	label("REC", UDim2.fromScale(0.097, 0.215))
	local clock = label("", UDim2.fromScale(0.075, 0.785))
	local low = label("", UDim2.fromScale(0.925, 0.785), true, RED)
	local cell = ui(film, "Frame", {
		BackgroundTransparency = 1,
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.fromScale(0.92, 0.215),
		Size = UDim2.fromScale(0.085, 0.036),
		SizeConstraint = Enum.SizeConstraint.RelativeYY,
	})
	local rim = ui(cell, "UIStroke", { Color = INK, Thickness = 2 })
	local bars = {}
	for k = 1, 3 do
		bars[k] = ui(cell, "Frame", {
			BackgroundColor3 = INK,
			BorderSizePixel = 0,
			AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.fromScale(0.08 + (k - 1) * 0.3, 0.5),
			Size = UDim2.fromScale(0.24, 0.66),
		})
	end
	-- (a tear across the picture while the static is on it)
	local tears = {}
	for k = 1, 5 do
		tears[k] = ui(plate, "Frame", {
			BackgroundColor3 = INK,
			BackgroundTransparency = 0.5,
			BorderSizePixel = 0,
			Size = UDim2.fromScale(1, 0.01),
			Visible = false,
		})
	end
	for _, span in ipairs(FILM) do
		ctx:grade(span[1], span[2], {
			Saturation = -0.62, -- (with the shot's own that is all of it; past it the colours come back turned round)
			Contrast = 0.34,
			Brightness = 0.04,
			TintColor = Color3.fromRGB(150, 255, 176),
		}, 0)
		loop(span[1], span[2], "filmHiss", { volume = 0.35 })
	end
	local wasFilm, lastStep = false, -1
	local calm = Motion.isReduced()
	ctx:during(0, ctx.length, function(t)
		local on = filming(t)
		if on ~= wasFilm then
			wasFilm = on
			film.Visible = on
		end
		if show then
			-- (their own eyes never see it)
			show(on and (t >= 4.06 and t < 5.0 or t >= FACE))
		end
		if not on then
			return
		end
		local step = math.floor(t * 24)
		if step == lastStep then
			return
		end
		lastStep = step
		local rough = false
		for _, burst in ipairs(BURSTS) do
			if t >= burst[1] and t < burst[1] + burst[2] then
				rough = not calm -- (no bursts across the screen under Reduce motion)
			end
		end
		fine.Position = UDim2.fromScale(0.5 + math.random() * 0.2 - 0.1, 0.5 + math.random() * 0.2 - 0.1)
		coarse.Position = UDim2.fromScale(0.5 + math.random() * 0.3 - 0.15, 0.5 + math.random() * 0.3 - 0.15)
		fine.ImageTransparency = if rough then 0.2 else 0.7 + math.random() * 0.06
		coarse.ImageTransparency = if rough then 0.1 else 1
		for _, tear in ipairs(tears) do
			tear.Visible = rough or (not calm and math.random() < 0.012)
			tear.Position = UDim2.fromScale(0, math.random())
			tear.Size = UDim2.fromScale(1, 0.004 + math.random() * (if rough then 0.05 else 0.006))
			tear.BackgroundTransparency = 0.35 + math.random() * 0.5
		end
		dot.Visible = t % 1 < 0.6
		clock.Text = string.format("00:41:%02d:%02d", 12 + math.floor(t), math.floor((t % 1) * 24))
		local left = if t < 5 then 2 elseif t < 11 then 1 else 0
		local flash = t % 0.5 < 0.3
		for k, bar in ipairs(bars) do
			bar.Visible = k <= left and (left > 1 or flash)
			bar.BackgroundColor3 = if left > 1 then INK else RED
		end
		rim.Color = if left > 1 then INK else RED
		low.Text = if left < 2 and flash then "BATTERY LOW" else ""
	end)
	for _, burst in ipairs(BURSTS) do
		sound(
			burst[1],
			"filmStatic",
			{ volume = if burst[2] > 0.1 then 0.9 else 0.5, pitch = 0.9 + math.random() * 0.3 }
		)
	end
	for _, t in ipairs({ 6.75, 7.25, 10.5, 11.0, 11.5, 12.0, 12.5, 13.0, 13.5, 14.0 }) do
		sound(t, "filmBeep", { volume = 0.35, pitch = 1.1 })
	end

	-- The room, the steps, the breath; the zoom, the chair.
	loop(0, ctx.length, "filmRoom", { volume = 0.8 })
	sound(0.25, "gaspScared", { volume = 0.45, pitch = 0.92 })
	sound(1.35, "gaspScared", { volume = 0.4, pitch = 0.88 })
	sound(2.3, "filmBeep", { volume = 0.9 })
	sound(3.5, "chairRoll", { volume = 1 })
	sound(4.1, "filmZoom", { volume = 0.6 })
	sound(4.06, "bell", { volume = 0.35, pitch = 0.5 })
	sound(NEAR, "gaspScared", { volume = 1, pitch = 1.05 })
	sound(5.75, "gaspScared", { volume = 0.5, pitch = 0.85 })
	sound(FACE, "swarmRush", { volume = 1, pitch = 0.8 })
	sound(FACE, "slam", { volume = 0.6, pitch = 0.7 })
	loop(4.06, 5.0, "swarmBuzz", { volume = 0.35, pitch = 0.8 })
	loop(FACE, STAB + 1.6, "swarmBuzz", { volume = 0.8, pitch = 0.85 })
	loop(SEES, FLAT, "swarmBuzz", { volume = 1, pitch = 0.95 })

	-- Taken: with their own eyes there is only soot in the air round them.
	sound(GRAB - 0.08, "swarmRush", { volume = 1 })
	sound(GRAB + 0.05, "gaspScared", { volume = 1, pitch = 1.15 })
	sound(GRAB + 0.55, "choked", { volume = 1 })
	sound(LET + 0.66, "filmDrop", { volume = 1 })
	ctx:at(GRAB, function()
		local chest = limb("victim", "Torso")
		if not chest then
			return
		end
		local soot = Vfx.Emit.make(chest, {
			tex = "VfxChunk",
			grid = 2,
			fps = 0,
			startRandom = true,
			color = SOOT,
			size = { { 0, 0.05 }, { 0.3, 0.17 }, { 1, 0.05 } },
			life = { 0.4, 1 },
			speed = { 3, 9 },
			spread = 180,
			drag = 4,
			rot = { 0, 360 },
			light = 0,
			lit = 0.4,
			rate = 110,
		})
		local smoke = Vfx.Emit.make(chest, {
			tex = "VfxSmoke",
			grid = 8,
			startRandom = true,
			color = Color3.fromRGB(40, 44, 46),
			size = { { 0, 0.8 }, { 1, 3 } },
			alpha = { { 0, 1 }, { 0.2, 0.72 }, { 1, 1 } },
			life = { 0.6, 1.2 },
			speed = { 0.5, 2 },
			spread = 180,
			rot = { 0, 360 },
			spin = { -80, 80 },
			light = 0,
			lit = 1,
			rate = 16,
		})
		ctx:atNow(FREE, function()
			soot.Enabled = false
			smoke.Enabled = false
		end)
	end)

	-- The hand through them.
	ctx:at(STAB, function()
		Sfx.play("stabbed", { volume = 1 })
		Sfx.play("bodyFall", { volume = 0.7, pitch = 1.4 })
		Vfx.Screen.shake(0.7, 0.25)
		local chest = limb("victim", "Torso")
		if chest then
			local front = chest.CFrame.LookVector
			Splat.spray(chest.Position + front * 0.6, front, 2.4)
		end
	end)
	ctx:at(STAB + 0.1, function()
		Splat.ground(ctx.stage.folder, ctx:world(Vector3.new(-0.2, 0.03, 5.6)), Vector3.yAxis, 4.2, { image = 4 })
	end)
	Splat.drips(ctx, function()
		return limb("victim", "Torso")
	end, Vector3.new(0, -0.8, -0.5), STAB + 0.15, FREE, 0.12, 1)
	sound(FREE, "swarmRush", { volume = 0.7, pitch = 1.2 })
	sound(FREE + 0.26, "bodyFall", { volume = 0.6, pitch = 1.3 })
	sound(DOWN, "bodyFall", { volume = 1 })
	sound(SEES + 0.05, "bell", { volume = 0.4, pitch = 0.45 })
	sound(13.4, "swarmRush", { volume = 1, pitch = 0.75 })

	-- Flat: the picture goes to a line, to a dot, to nothing.
	ctx:at(FLAT, function()
		Sfx.play("filmBeep", { volume = 0.8, pitch = 0.6 })
		local off = ctx:layer(3)
		ui(off, "Frame", {
			BackgroundColor3 = Color3.new(0, 0, 0),
			BorderSizePixel = 0,
			Size = UDim2.fromScale(1, 1),
		})
		local last = ui(off, "Frame", {
			BackgroundColor3 = INK,
			BorderSizePixel = 0,
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.45),
			Size = UDim2.fromScale(0.8, 0.006),
		})
		TweenService:Create(last, TweenInfo.new(0.22, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
			Size = UDim2.fromScale(0, 0.004),
		}):Play()
	end)

	ctx:at(DOWN + 0.05, function()
		if ctx.closing then
			table.insert(ctx.cleanups, ctx.closing())
		end
	end)
end

return { length = 15, closes = true, build = build, shot = SHOT }
