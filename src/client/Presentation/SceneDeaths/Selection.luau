-- Dead by selection (19 s, its last 2.1 the name over it; rebuilt 2026-12-23, the owner's mark of 2026-12-22: redo). Every
-- line on the chart passes them by, until somebody picks them: the angel on the grave.
-- The acting, the cameras and the lamps are the shot DeathSelection (art/scripts/cinema/shots/death_selection.py), played
-- in the clear corner of the cemetery (maps/venues/scenes/selection.py). The phone's pages, the candles, the falling stars,
-- the stone and the sounds are here. References: art/refs/deaths/selection.md (the owner's), art/refs/cinema/DeathSelection.toml.

local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Assets = require(Shared:WaitForChild("Assets"))
local ModelLibrary = require(Shared:WaitForChild("ModelLibrary"))

local Fresh = require(script.Parent.Parent.Vfx.Fresh)
local Motion = require(script.Parent.Parent.Parent.UI.Core.Motion)
local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Vfx = require(script.Parent.Parent.Vfx)

local SHOT = "DeathSelection"
-- (as in death_selection.py: where the set stands in its import, the grave, and the moments)
local CELL = Vector3.new(5000, 0, 0)
local GRAVE = Vector3.new(-2.5, -0.9, 11.8)
local PLATE = Vector3.new(-2.5, 1.78, 9.2)
local CHART, SIGH, STARS, PING, BACK, MATCH = 2.9, 5.7, 7.6, 9.75, 10.6, 11.3
local TRIP, THERE, STONE, DARK, GRAVE_AT = 13.72, 13.86, 14.25, 15.0, 15.25
local NAMED, OUT = 16.9, 17.9

-- (art/export/textures/AngelFace.png, a render of the prop AngelWeep: a live picture of a model does not draw on a screen
-- that stands in the world)
local ANGEL_FACE = "rbxassetid://82391807013246"

local PAPER = Color3.fromRGB(246, 244, 237)
local APP = Color3.fromRGB(16, 18, 26)
local PALE = Color3.fromRGB(232, 236, 246)
local DIM = Color3.fromRGB(128, 136, 156)
local RED = Color3.fromRGB(226, 48, 62)
local SCREEN_LIGHT = Color3.fromRGB(196, 214, 255)
local ROCK = Color3.fromRGB(182, 181, 176)
-- The falling stars: when, and where from and to, across the frame and up it (studs, 34 up the lens).
local FALLS = {
	{ 7.95, Vector2.new(-13, 13), Vector2.new(4, -6) },
	{ 8.3, Vector2.new(15, 10), Vector2.new(-4, 3) },
	{ 8.75, Vector2.new(-6, 14), Vector2.new(13, 2) },
	{ 8.95, Vector2.new(17, 14), Vector2.new(3, -9) },
	{ 9.3, Vector2.new(-17, 6), Vector2.new(-3, -8) },
}

local function ui(parent: Instance, class: string, props: { [string]: any }): any
	local item = Instance.new(class)
	for k, v in pairs(props) do
		item[k] = v
	end
	item.Parent = parent
	return item
end

local function words(
	parent: Instance,
	text: string,
	y: number,
	height: number,
	color: Color3,
	font: Enum.Font
): TextLabel
	return ui(parent, "TextLabel", {
		BackgroundTransparency = 1,
		Font = font,
		Text = text,
		TextColor3 = color,
		TextScaled = true,
		Position = UDim2.fromScale(0.05, y),
		Size = UDim2.fromScale(0.9, height),
	})
end

local function round(parent: Instance, radius: number)
	ui(parent, "UICorner", { CornerRadius = UDim.new(radius, 0) })
end

-- The first page: nobody. The owner's chart on its paper, and a ring that beats around the last dot. Returns the ring.
local function chartPage(parent: Instance): (Frame, Frame)
	local page = ui(parent, "Frame", { BackgroundColor3 = APP, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1) })
	words(page, "Matches", 0.045, 0.045, DIM, Enum.Font.GothamMedium)
	words(page, "0", 0.09, 0.1, PALE, Enum.Font.GothamBold)
	local paper = ui(page, "Frame", {
		BackgroundColor3 = PAPER,
		BorderSizePixel = 0,
		Position = UDim2.fromScale(0.04, 0.215),
		Size = UDim2.fromScale(0.92, 0.575),
		ClipsDescendants = true,
	})
	round(paper, 0.03)
	ui(paper, "ImageLabel", {
		BackgroundTransparency = 1,
		Image = Assets.texture("SelectionChart"),
		Size = UDim2.fromScale(1, 1),
	})
	local ring = ui(paper, "Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(0.219, 0.867),
		Size = UDim2.fromScale(0.2, 0.16),
	})
	round(ring, 1)
	ui(ring, "UIStroke", { Color = RED, Thickness = 7, Transparency = 1 })
	words(page, "You", 0.835, 0.05, RED, Enum.Font.GothamBold)
	return page, ring
end

-- A round picture. Under it the first letter of the name, for as long as the picture takes (a body with no account has none).
local function portrait(parent: Instance, x: number, image: string, name: string?)
	local frame = ui(parent, "Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundColor3 = Color3.fromRGB(58, 66, 88),
		BorderSizePixel = 0,
		Position = UDim2.fromScale(x, 0.42),
		Size = UDim2.fromOffset(196, 196),
	})
	round(frame, 1)
	ui(frame, "UIStroke", { Color = PALE, Thickness = 5 })
	if name then
		words(frame, string.upper(string.sub(name, 1, 1)), 0.2, 0.6, PALE, Enum.Font.GothamBold)
	end
	if image ~= "" then
		round(
			ui(
				frame,
				"ImageLabel",
				{ BackgroundTransparency = 1, Image = image, Size = UDim2.fromScale(1, 1), ZIndex = 2 }
			),
			1
		)
	end
end

local function headshot(userId: number?): string
	return if userId and userId > 0
		then string.format("rbxthumb://type=AvatarHeadShot&id=%d&w=420&h=420", userId)
		else ""
end

local function matchPage(parent: Instance, userId: number?, name: string): Frame
	local page = ui(parent, "Frame", { BackgroundColor3 = APP, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1) })
	words(page, "It's a match!", 0.12, 0.11, PALE, Enum.Font.GothamBold)
	portrait(page, 0.27, headshot(userId), name)
	portrait(page, 0.73, ANGEL_FACE)
	-- the heart between them (two rounds and a square stood on its corner)
	local heart = ui(page, "Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundTransparency = 1,
		Name = "Heart",
		Position = UDim2.fromScale(0.5, 0.42),
		Size = UDim2.fromOffset(92, 92),
		ZIndex = 3,
	})
	ui(heart, "UIScale", { Name = "Beat", Scale = 1 })
	for _, spec in ipairs({ { 0.32, 0.36, 0 }, { 0.68, 0.36, 0 }, { 0.5, 0.54, 45 } }) do
		local piece = ui(heart, "Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			BackgroundColor3 = RED,
			BorderSizePixel = 0,
			Position = UDim2.fromScale(spec[1], spec[2]),
			Rotation = spec[3],
			Size = UDim2.fromScale(0.51, 0.51),
			ZIndex = 3,
		})
		if spec[3] == 0 then
			round(piece, 1)
		end
	end
	words(page, "2 studs away", 0.6, 0.065, DIM, Enum.Font.GothamMedium)
	local button = ui(page, "Frame", {
		BackgroundColor3 = RED,
		BorderSizePixel = 0,
		Position = UDim2.fromScale(0.14, 0.75),
		Size = UDim2.fromScale(0.72, 0.085),
	})
	round(button, 1)
	words(button, "Say hello", 0.24, 0.52, Color3.new(1, 1, 1), Enum.Font.GothamBold)
	return page
end

-- Whether this piece is a face worn over the head's own (an avatar's mask with painted eyes).
local function worn(item: BasePart): boolean
	local owner = item:FindFirstAncestorOfClass("Accessory")
	return owner ~= nil
		and (
			owner.AccessoryType == Enum.AccessoryType.Face
			or item:FindFirstChild("FaceFrontAttachment") ~= nil
			or item:FindFirstChild("FaceCenterAttachment") ~= nil
		)
end

-- Flesh, cloth, hat and hair to stone, from the shoulders outward: every piece gets a stone skin that comes up over it.
local function toStone(ctx, model: Model, phone: Instance?)
	local torso = ctx:limb(model, "Torso")
	if not torso then
		return
	end
	local from = (torso.CFrame * CFrame.new(0, 1, 0)).Position
	for _, item in ipairs(model:GetDescendants()) do
		if
			item:IsA("BasePart")
			and item.Name ~= "HumanoidRootPart"
			and item.Transparency < 1
			and not (phone and item:IsDescendantOf(phone))
		then
			local skin = item:Clone()
			for _, child in ipairs(skin:GetDescendants()) do
				if child:IsA("Decal") then
					child.Color3 = Color3.fromRGB(120, 120, 118)
					child.Transparency = 1
				elseif not child:IsA("DataModelMesh") then
					child:Destroy()
				end
			end
			skin.Name = "StoneSkin"
			skin.Anchored = false
			skin.Massless = true
			skin.CanCollide = false
			skin.CanQuery = false
			skin.CanTouch = false
			skin.Material = Enum.Material.Limestone
			local _, _, v = item.Color:ToHSV()
			skin.Color = ROCK:Lerp(Color3.fromRGB(104, 103, 100), 0.55 * (1 - v))
			skin.Transparency = 1
			if skin:IsA("MeshPart") then
				skin.TextureID = ""
			end
			local mesh = skin:FindFirstChildWhichIsA("DataModelMesh")
			if mesh then
				mesh.Scale *= 1.004
				if mesh:IsA("SpecialMesh") then
					mesh.TextureId = ""
				end
			else
				skin.Size = item.Size + Vector3.one * 0.012
			end
			skin.CFrame = item.CFrame
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = item
			weld.Part1 = skin
			weld.Parent = skin
			skin.Parent = item
			local far = math.clamp(((item.Position - from).Magnitude - 0.6) / 3.4, 0, 1)
			task.delay(0.42 * far, function()
				if not skin.Parent then
					return
				end
				-- (a worn face keeps its painted eyes: they show through the stone)
				local mask = worn(item)
				ctx:tween(skin, 0.24, { Transparency = if mask then 0.35 else 0 })
				for _, child in ipairs(skin:GetChildren()) do
					if child:IsA("Decal") then
						ctx:tween(child, 0.24, { Transparency = 0 })
					end
				end
				-- (stone through and through: nothing of the old colour at its edges)
				if mask then
					return
				end
				task.delay(0.26, function()
					item.Transparency = 1
					for _, child in ipairs(item:GetChildren()) do
						if child:IsA("Decal") then
							child.Transparency = 1
						end
					end
				end)
			end)
		end
	end
end

local function build(ctx)
	if ctx:set() == nil then
		-- (the import that holds the cemetery is missing: bare grass)
		ctx:part({
			size = Vector3.new(90, 1, 90),
			at = Vector3.new(0, -0.5, 0),
			color = Color3.fromRGB(52, 58, 48),
			material = Enum.Material.Grass,
		})
	end
	task.spawn(function()
		local face = headshot(ctx.victim)
		ContentProvider:PreloadAsync(if face ~= "" then { ANGEL_FACE, face } else { ANGEL_FACE })
	end)
	local victim: Model? = nil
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

	-- The phone: its glass lit, its pages, and the light it throws on the face over it.
	local phone: Model? = nil
	local screen: SurfaceGui? = nil
	local glow: PointLight? = nil
	local ring: Frame? = nil
	local first: Frame? = nil
	local second: Frame? = nil
	local function lit(share: number, seconds: number)
		if screen then
			ctx:tween(screen, seconds, { Brightness = 1.5 * share })
		end
		if glow then
			ctx:tween(glow, seconds, { Brightness = 1.3 * share })
		end
	end
	ctx:during(0, ctx.length, function()
		local model = victim and victim:FindFirstChild("Smartphone")
		if phone or not model or not model:IsA("Model") then
			return
		end
		phone = model
		local k = model:GetScale()
		local arm: BasePart? = nil
		for _, item in ipairs(model:GetDescendants()) do
			if item:IsA("BasePart") then
				arm = arm or item
				if string.find(item.Name, "_Glow", 1, true) then
					item.Material = Enum.Material.SmoothPlastic
					item.Color = APP
				end
			elseif item:IsA("Light") then
				item:Destroy()
			end
		end
		if not arm then
			return
		end
		-- (the model's +Y is its glass and +Z its top; a picture on a Top face stands along the part's x)
		local glass =
			ctx:part({ size = Vector3.new(0.92, 0.012, 0.46) * k, color = APP, cast = false, name = "Glass" }) :: Part
		glass.Anchored = false
		glass.Massless = true
		glass.CFrame = model:GetPivot() * CFrame.new(0, 0.052 * k, 0) * CFrame.Angles(0, math.pi / 2, 0)
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = arm
		weld.Part1 = glass
		weld.Parent = glass
		glass.Parent = model
		local gui = ui(glass, "SurfaceGui", {
			Face = Enum.NormalId.Top,
			SizingMode = Enum.SurfaceGuiSizingMode.FixedSize,
			CanvasSize = Vector2.new(460, 920),
			LightInfluence = 0,
			Brightness = 1.5,
		})
		screen = gui
		first, ring = chartPage(gui)
		local light = Instance.new("PointLight")
		light.Color = SCREEN_LIGHT
		light.Range = 6
		light.Brightness = 1.3
		light.Shadows = false
		light.Parent = glass
		glow = light
	end)
	-- the ring beats twice around the dot at the bottom: this one
	for _, t in ipairs({ CHART + 0.95, CHART + 1.45 }) do
		ctx:at(t, function()
			local stroke = ring and ring:FindFirstChildOfClass("UIStroke")
			if ring and stroke then
				stroke.Transparency = 0
				ring.Size = UDim2.fromScale(0.34, 0.272)
				ctx:tween(ring, 0.3, { Size = UDim2.fromScale(0.2, 0.16) })
				ctx:tween(stroke, 0.45, { Transparency = 1 }, Enum.EasingStyle.Quint)
			end
		end)
		sound(t, "phonePing", { volume = 0.35, pitch = 0.55 })
	end
	ctx:at(SIGH, function()
		lit(0.25, 0.6)
	end)
	ctx:at(PING, function()
		if screen and victim then
			second = matchPage(screen, ctx.victim, ctx.victimName)
			if first then
				first:Destroy()
			end
		end
		lit(1.25, 0.08)
	end)
	ctx:during(PING, OUT, function(t)
		local heart = second and second:FindFirstChild("Heart")
		local beat = heart and heart:FindFirstChild("Beat")
		if beat and beat:IsA("UIScale") then
			beat.Scale = 1 + 0.14 * math.max(0, math.sin((t - MATCH) * 7.4)) ^ 4
		end
	end)

	-- The candles at the foot of the grave. They go out one after another, with nobody near them.
	local info = ModelLibrary.info("AngelGrave")
	for i, spec in ipairs(if info and info.flames then info.flames else {}) do
		local wick = ctx:part({
			size = Vector3.new(0.05, 0.05, 0.05),
			at = GRAVE + Vector3.new(spec[1], spec[2], spec[3]),
			alpha = 1,
			cast = false,
			name = "Wick",
		})
		local flame = Fresh.flame(wick, { kind = "candle", scale = 0.3, plain = true, light = false })
		table.insert(ctx.cleanups, function()
			flame.destroy()
		end)
		ctx:at(BACK + 0.06 * i, function()
			flame.out()
		end)
	end

	-- Mist, low between the stones.
	local mist = Vfx.Emit.make(
		ctx:part({ size = Vector3.new(46, 0.6, 34), at = Vector3.new(-2, 0.7, 12), alpha = 1, cast = false }),
		{
			tex = "VfxSmoke",
			grid = 8,
			startRandom = true,
			color = Color3.fromRGB(150, 164, 190),
			size = { { 0, 5 }, { 1, 9 } },
			alpha = { { 0, 1 }, { 0.3, 0.72 }, { 0.7, 0.72 }, { 1, 1 } },
			life = { 7, 10 },
			speed = { 0.05, 0.2 },
			spread = 180,
			accel = Vector3.new(0.12, 0, 0),
			rot = { 0, 360 },
			spin = { -5, 5 },
			light = 0.15,
			lit = 0.25,
			rate = 9,
		}
	)
	mist:Emit(60)

	-- The sky: stars fall, and every one of them passes.
	ctx:at(STARS, function()
		if Motion.isReduced() then
			return
		end
		for _, fall in ipairs(FALLS) do
			ctx:atNow(fall[1], function()
				local view = workspace.CurrentCamera.CFrame
				local function point(at: Vector2): Vector3
					return (view * CFrame.new(at.X, at.Y, -34)).Position
				end
				local from, to = point(fall[2]), point(fall[3])
				local holder = ctx:part({ size = Vector3.one * 0.05, at = Vector3.zero, alpha = 1, cast = false })
				holder.CFrame = CFrame.new(from)
				local a, b = Instance.new("Attachment"), Instance.new("Attachment")
				a.Parent, b.Parent = holder, holder
				local streak =
					Vfx.Beams.make(a, b, { color = Color3.fromRGB(226, 236, 255), width = 1.3, bright = 9 }, holder)
				streak.FaceCamera = true
				streak.LightInfluence = 0
				streak.Transparency = NumberSequence.new({
					NumberSequenceKeypoint.new(0, 0),
					NumberSequenceKeypoint.new(0.2, 0.35),
					NumberSequenceKeypoint.new(1, 1),
				})
				local t0 = fall[1]
				ctx:during(t0, t0 + 0.75, function(t)
					local u = math.clamp((t - t0) / 0.7, 0, 1)
					local lead = 1 - (1 - u) ^ 1.6
					a.WorldPosition = from:Lerp(to, lead)
					b.WorldPosition = from:Lerp(to, math.max(0, lead - 0.4 * math.sin(math.pi * u)))
					streak.Width0 = 1.3 * math.sin(math.pi * u)
					streak.Width1 = 0
				end)
				ctx:atNow(t0 + 0.8, function()
					holder:Destroy()
				end)
			end)
		end
	end)

	-- Nobody was looking for as long as the light was out.
	ctx:at(TRIP, function()
		local shut = ctx:layer(4)
		shut.BackgroundColor3 = Color3.new()
		shut.BackgroundTransparency = 0
		ctx:atNow(THERE + 0.02, function()
			shut:Destroy()
		end)
	end)
	ctx:at(STONE, function()
		if not victim then
			return
		end
		toStone(ctx, victim, phone)
		for _, side in ipairs({ -1, 1 }) do
			local torso = ctx:limb(victim, "Torso")
			if torso then
				Vfx.Emit.burst((torso.CFrame * CFrame.new(side * 1.3, 1.05, 0)).Position, {
					tex = "VfxDust",
					color = Color3.fromRGB(168, 166, 160),
					size = { { 0, 0.15 }, { 1, 0.7 } },
					alpha = { { 0, 0.45 }, { 1, 1 } },
					life = { 0.5, 1.1 },
					speed = { 0.3, 1.2 },
					spread = 180,
					accel = Vector3.new(0, -2.4, 0),
					lit = 1,
				}, 14)
			end
		end
	end)
	ctx:at(DARK, function()
		lit(1, 0.05)
	end)

	-- The plate: it had been waiting for a name.
	ctx:at(DARK, function()
		local plate =
			ctx:part({ size = Vector3.new(2.6, 0.72, 0.02), at = PLATE, alpha = 1, cast = false, name = "Plate" })
		local light = ctx:text(
			plate,
			Enum.NormalId.Front,
			ctx.victimName,
			Color3.fromRGB(214, 212, 204),
			Enum.Font.Garamond,
			0.72
		)
		light.Position = UDim2.new(0.5, 2, 0.5, 3)
		local cut = light:Clone()
		cut.TextColor3 = Color3.fromRGB(38, 38, 36)
		cut.Position = UDim2.fromScale(0.5, 0.5)
		cut.Parent = light.Parent
	end)
	ctx:at(OUT, function()
		lit(0, 0.18)
	end)

	-- Sounds: the crickets stop the moment something is wrong.
	loop(0, BACK + 0.1, "nightCrickets", { volume = 0.8 })
	loop(0, ctx.length, "winWind", { volume = 0.5, pitch = 0.8 })
	sound(1.1, "owlFar", { volume = 0.6 })
	sound(SIGH, "sighDown", { volume = 0.9 })
	for i, fall in ipairs(FALLS) do
		if i % 2 == 1 then
			sound(fall[1], "starFall", { volume = 0.45, pitch = 0.9 + 0.08 * i })
		end
	end
	sound(9.15, "stoneDrag", { volume = 0.3, pitch = 0.8 })
	sound(PING, "phonePing", { volume = 1 })
	sound(PING + 0.16, "phonePing", { volume = 1, pitch = 1.26 })
	sound(BACK + 0.1, "winCandleOut", { volume = 0.9 })
	sound(BACK + 0.4, "winCandleOut", { volume = 0.6, pitch = 0.9 })
	sound(MATCH + 0.45, "phonePing", { volume = 0.5, pitch = 1.5 })
	sound(13.3, "stoneDrag", { volume = 0.7 })
	sound(TRIP, "hauntFlicker", { volume = 0.8 })
	sound(THERE, "slam", { volume = 0.8, pitch = 1.1 })
	sound(THERE + 0.05, "gaspScared", { volume = 0.6 })
	sound(STONE, "stoneTake", { volume = 1 })
	sound(GRAVE_AT, "mapTowerBell", { volume = 0.5, pitch = 0.8 })
	sound(OUT, "phonePing", { volume = 0.35, pitch = 0.45 })

	ctx:at(NAMED, function()
		if ctx.closing then
			table.insert(ctx.cleanups, ctx.closing())
		end
	end)
	-- (the picture goes before the name does: the room's own light is never seen coming back)
	ctx:at(ctx.length - 0.55, function()
		local black = ctx:layer(1)
		black.BackgroundColor3 = Color3.new()
		ctx:tween(black, 0.45, { BackgroundTransparency = 0 })
	end)
end

return { length = 19, closes = true, build = build, shot = SHOT }
