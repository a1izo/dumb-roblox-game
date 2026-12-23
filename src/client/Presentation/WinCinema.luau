-- The paid win cutscenes (shop overhaul, 2026-10-21; Shared/Cinema/WinCuts): a small set built on this screen far
-- from everything, a copy of the winner acting the cutscene's clip on it (Presentation/Stage) holding what the clip
-- holds (EmoteMeta, through EmoteController.dress), the camera through the cutscene's shots, its screen beats, and the
-- set's own events (candles going out, a city dying, strings snapping, a king falling). The same build plays as the
-- ending's centrepiece for everyone (Presenters/Outro), privately for another winner on the results screen
-- (Presenters/WinPrivate), and as the shop's preview in the lobby.
--
--   local stop = WinCinema.play("checkmate", { userId = 123, at = serverTime, wait = false })
--
-- Everything it made goes when it ends, is stopped, or errors (each step under pcall), and the camera and the screen
-- come back; a lead with no body on this screen (gone from the server) is played by Stage's faceless figure.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Create = require(Shared:WaitForChild("Create"))
local ManualBook = require(Shared:WaitForChild("ManualBook"))
local ModelLibrary = require(Shared:WaitForChild("ModelLibrary"))
local Models = require(Shared:WaitForChild("Models"))
local NameUtil = require(Shared:WaitForChild("NameUtil"))
local Venues = require(Shared:WaitForChild("Venues"))
local WinCuts = require(Shared:WaitForChild("Cinema"):WaitForChild("WinCuts")) :: any
local DeathCuts = require(Shared:WaitForChild("Cinema"):WaitForChild("DeathCuts")) :: any
local DeathLines = require(Shared:WaitForChild("Presentation"):WaitForChild("DeathLines"))
local SceneDeaths = require(script.Parent:WaitForChild("SceneDeaths"))

local Life = require(script.Parent.Parent.Anim.Life)
local PoseController = require(script.Parent.Parent.Anim.PoseController)
local Sfx = require(script.Parent.Parent.Audio.Sfx)
local ClientState = require(script.Parent.Parent.ClientState)
local LightingController = require(script.Parent.Parent.World.LightingController)
local EmoteController = require(script.Parent.Parent.Controllers.EmoteController)
local BookStage = require(script.Parent.BookStage)
local CameraDirector = require(script.Parent.CameraDirector)
local Cinema = require(script.Parent.Cinema)
local CustomDeaths = require(script.Parent.CustomDeaths)
local DeathVfx = require(script.Parent.DeathVfx)
local ShotPlayer = require(script.Parent.ShotPlayer)
local Stage = require(script.Parent.Stage)
local FxKit = require(script.Parent.FxKit)
local Vfx = require(script.Parent.Vfx)
local Fresh = require(script.Parent.Vfx.Fresh)
local Palette = require(script.Parent.Vfx.Palette)
local Pilot = require(script.Parent.Vfx.Pilot)

local WinCinema = {}

-- Far off and high: no map, lobby or set reaches here (where a cut plays when its room is not built).
WinCinema.ORIGIN = CFrame.new(6000, 600, -6000)
-- A win cutscene this player sees before their results (another winner's own: Presenters/Outro sets it, the results
-- screen plays it).
WinCinema.pendingPrivate = nil :: string?
WinCinema.pendingOther = nil :: number?
-- The cutscene playing on this screen now (nil when none is), and the last one's set (for the harness's checks).
WinCinema.current = nil :: string?
WinCinema.lastRefs = nil :: any
local TAIL = 0.35 -- seconds the last frame holds before everything goes

type Refs = {
	parts: { [string]: BasePart },
	props: { [string]: Model },
	lights: { [string]: { light: PointLight, brightness: number } },
	emitters: { [string]: any },
	strings: { { beam: Beam, far: Attachment } },
	buildings: { { gui: SurfaceGui, order: number } },
	sun: any, -- the sun's glow and clouds (makeSun)
	rows: { [number]: { Instance } },
	folder: Instance,
	origin: CFrame,
	star: Model?,
	starName: string?, -- the star's name (a death scene writes it in the Manual)
	token: number?, -- the camera's token (a death scene's book shot takes it over a while)
	cleanups: { () -> () },
}

local function vec(v: any): Vector3
	return Vector3.new(v[1] or 0, v[2] or 0, v[3] or 0)
end

local function rgb(c: any, fallback: Color3?): Color3
	if type(c) ~= "table" then
		return fallback or Color3.new(0.5, 0.5, 0.5)
	end
	return Color3.fromRGB(c[1] or 0, c[2] or 0, c[3] or 0)
end

local function angles(r: any): CFrame
	if type(r) ~= "table" then
		return CFrame.identity
	end
	return CFrame.Angles(math.rad(r[1] or 0), math.rad(r[2] or 0), math.rad(r[3] or 0))
end

-- The same small hash as art/scripts/review_win.py (the city is the same buildings in both).
local function hash3(a: number, b: number, c: number): number
	local x = math.sin(a * 12.9898 + b * 78.233 + c * 37.719) * 43758.5453
	return x - math.floor(x)
end

-- Cut data --------------------------------------------------------------------------------------------------

-- (a scene death is "scene:<style>": Presentation/SceneDeaths plays it)
local function sceneOf(name: string?): string?
	if type(name) == "string" and string.sub(name, 1, 6) == "scene:" then
		local style = string.sub(name, 7)
		return if SceneDeaths.has(style) then style else nil
	end
	return nil
end

function WinCinema.get(name: string?): any
	local style = sceneOf(name)
	if style then
		return { kind = "scene", length = SceneDeaths.length(style) }
	end
	return if name then WinCuts[name] or DeathCuts[name] else nil
end

-- The scene a shop item's Preview plays: a win cutscene's own (`cut`), or a custom death's
-- (Shared/Cinema/DeathCuts, by the item's id); nil for an item with none.
function WinCinema.cutOf(item: any): string?
	if type(item) ~= "table" then
		return nil
	end
	if item.kind == "win" and type(item.cut) == "string" then
		return item.cut
	end
	if item.kind == "reason" and type(item.scene) == "number" and SceneDeaths.has(item.style) then
		return "scene:" .. item.style
	end
	if item.kind == "reason" and DeathCuts[item.id] then
		return item.id
	end
	return nil
end

function WinCinema.length(name: string?): number
	local cut = WinCinema.get(name)
	return if cut then cut.length else 0
end

-- Building --------------------------------------------------------------------------------------------------

-- What a set's part gives off (the VFX kit: Presentation/Vfx): a candle's living flame (its own part is hidden; `out`
-- snuffs it with a curl of smoke), a fire (out until an "ignite" event lights it, the part's height its flames'),
-- rain, low fog.
local EMIT = {
	flame = function(part: BasePart)
		part.Transparency = 1
		local flame =
			Vfx.Recipes.flame(part, { kind = "candle", scale = math.max(part.Size.Y, 0.3) * 0.9, light = false })
		return {
			out = function()
				flame.out()
			end,
		}
	end,
	fire = function(part: BasePart)
		part.Transparency = 1
		local height = math.max(part.Size.Y, 0.3)
		local flame = Vfx.Recipes.flame(part, {
			kind = "fire",
			scale = height,
			color = Color3.fromRGB(255, 128, 52),
			lit = false,
			lightRange = math.max(height * 7, 8),
			lightBrightness = 1.5,
		})
		return {
			out = function()
				flame.out()
			end,
			ignite = function(scale: number?)
				flame.set(scale or 1, 0.35)
			end,
			flare = function(on: boolean)
				flame.flare(on)
			end,
		}
	end,
	-- an open-air fire in its own deep orange (the new flame): as "fire", its light only where the part has none of its own
	blaze = function(part: BasePart)
		part.Transparency = 1
		local height = math.max(part.Size.Y, 0.3)
		local flame = Fresh.flame(part, {
			kind = "fire",
			scale = height,
			ramp = { Color3.fromRGB(255, 214, 120), Color3.fromRGB(255, 104, 22), Color3.fromRGB(120, 22, 6) } :: Palette.Ramp,
			lit = false,
			light = false,
		})
		return {
			out = function()
				flame.out()
			end,
			ignite = function(scale: number?)
				flame.set(scale or 1, 0.35)
			end,
			flare = function(on: boolean)
				flame.flare(on)
			end,
		}
	end,
	rain = function(parent: Instance)
		return Vfx.Emit.make(parent, {
			tex = "VfxStreak",
			color = Color3.fromRGB(170, 184, 210),
			size = 0.07,
			squash = -3,
			face = "along",
			alpha = { { 0, 0.45 }, { 1, 0.85 } },
			light = 0,
			lit = 0.4,
			life = { 0.6, 0.8 },
			rate = 70,
			speed = { 10, 13 },
			dir = Enum.NormalId.Bottom,
			shape = Enum.ParticleEmitterShape.Box,
		})
	end,
	fog = function(parent: Instance)
		return Vfx.Emit.make(parent, {
			tex = "VfxSmoke",
			grid = 8,
			mode = "OneShot",
			color = Color3.fromRGB(214, 218, 226),
			size = { { 0, 8 }, { 1, 14 } },
			alpha = { { 0, 1 }, { 0.4, 0.84 }, { 1, 1 } },
			light = 0,
			lit = 0.6,
			life = { 6, 9 },
			rate = 3,
			speed = { 0.3, 0.8 },
			spread = { 180, 10 },
			rot = { 0, 360 },
			spin = { -6, 6 },
			shape = Enum.ParticleEmitterShape.Box,
		})
	end,
}

-- Smoke rising from a point (a candle put out: its curl of smoke; anything else, a puff that billows and thins).
local function smoke(at: Vector3, folder: Instance, count: number, color: Color3?)
	if count <= 8 and not color then
		Vfx.Emit.burst(at + Vector3.new(0, 0.6, 0), {
			tex = "VfxWisp",
			grid = 4,
			mode = "OneShot",
			color = Color3.fromRGB(200, 200, 204),
			light = 0,
			lit = 0.35,
			size = 1.6,
			alpha = { { 0, 0.15 }, { 0.7, 0.45 }, { 1, 1 } },
			life = 2.4,
			face = "up",
		}, 1)
		return
	end
	Vfx.Emit.burst(at, {
		tex = "VfxSmoke",
		grid = 8,
		mode = "OneShot",
		color = color or Color3.fromRGB(150, 150, 156),
		light = 0,
		lit = 0.6,
		size = { { 0, 0.4 }, { 1, 1.8 } },
		alpha = { { 0, 0.35 }, { 0.6, 0.5 }, { 1, 1 } },
		life = { 0.9, 1.4 },
		speed = { 0.6, 1.4 },
		spread = 25,
		rot = { 0, 360 },
		spin = { -30, 30 },
	}, count)
	local _ = folder
end

local function makePart(spec: any, origin: CFrame, folder: Instance, refs: Refs): BasePart
	local shape = spec.shape or "Block"
	local material = Enum.Material.SmoothPlastic
	if spec.glow then
		material = Enum.Material.Neon
	elseif type(spec.material) == "string" then
		local ok, found = pcall(function()
			return (Enum.Material :: any)[spec.material]
		end)
		if ok and found then
			material = found
		end
	end
	local part = Create("Part", {
		Name = spec.name or "Piece",
		Shape = (Enum.PartType :: any)[shape] or Enum.PartType.Block,
		Size = vec(spec.size),
		CFrame = origin * CFrame.new(vec(spec.at)) * angles(spec.rot),
		Color = rgb(spec.color),
		Material = material,
		Transparency = if spec.hidden then 1 else spec.alpha or 0,
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = not spec.glow and (spec.alpha or 0) < 1,
		Parent = folder,
	}) :: BasePart
	part:SetAttribute("Alpha", spec.alpha or 0)
	if spec.light then
		local light = Create("PointLight", {
			Color = rgb(spec.light.color, Color3.new(1, 1, 1)),
			Range = spec.light.range or 8,
			Brightness = spec.light.brightness or 1,
			Shadows = true,
			Parent = part,
		}) :: PointLight
		if spec.name then
			refs.lights[spec.name] = { light = light, brightness = light.Brightness }
		end
	end
	if spec.emit and EMIT[spec.emit] then
		local emitter = EMIT[spec.emit](part)
		if spec.name then
			refs.emitters[spec.name] = emitter
		end
	end
	if spec.text then
		local gui = Create("SurfaceGui", {
			Name = "Mark",
			Face = (Enum.NormalId :: any)[spec.text.face or "Top"] or Enum.NormalId.Top,
			SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud,
			PixelsPerStud = 60,
			LightInfluence = 0.6,
			Enabled = not spec.text.hidden,
			Parent = part,
		})
		Create("TextLabel", {
			BackgroundTransparency = 1,
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromScale(0.95, 0.5),
			Rotation = spec.text.tilt or -8,
			Text = spec.text.text,
			TextScaled = true,
			TextColor3 = rgb(spec.text.color),
			FontFace = Font.new("rbxasset://fonts/families/" .. (spec.text.font or "Bangers") .. ".json"),
			Parent = gui,
		})
	end
	if spec.name then
		refs.parts[spec.name] = part
	end
	return part
end

local function makeProp(spec: any, origin: CFrame, folder: Instance, refs: Refs)
	local model: Model?
	if spec.key == ManualBook.KEY then
		model = Models.grimoire()
	else
		model = ModelLibrary.get(spec.key)
	end
	-- (dressing that is better missing than a plain block: a tree)
	if not model and spec.optional then
		return
	end
	if model then
		local extents = model:GetExtentsSize()
		local biggest = math.max(extents.X, extents.Y, extents.Z)
		if spec.size and biggest > 0 and math.abs(spec.size / biggest - 1) > 0.02 and spec.key ~= ManualBook.KEY then
			model:ScaleTo(model:GetScale() * spec.size / biggest)
		end
	else
		-- (not imported yet: a plain block of its size)
		local info = ModelLibrary.info(spec.key) :: any
		local size = if info and info.size then Vector3.new(info.size[1], info.size[2], info.size[3]) else Vector3.one
		local biggest = math.max(size.X, size.Y, size.Z)
		size *= (spec.size or biggest) / biggest
		model = Instance.new("Model")
		local block = Create("Part", {
			Size = size,
			CFrame = CFrame.new(0, size.Y / 2, 0),
			Color = rgb(spec.color),
			Material = Enum.Material.SmoothPlastic,
			Parent = model,
		})
		model.PrimaryPart = block
		model.WorldPivot = CFrame.new()
	end
	local m = model :: Model
	m.Name = spec.name or spec.key
	for _, item in ipairs(m:GetDescendants()) do
		if item:IsA("BasePart") then
			item.Anchored = true
			item.CanCollide = false
			item.CanQuery = false
			item.CanTouch = false
			item:SetAttribute("Alpha", item.Transparency)
			if spec.hidden then
				item.Transparency = 1
			end
		end
	end
	m:PivotTo(origin * CFrame.new(vec(spec.at)) * CFrame.Angles(0, math.rad(spec.turn or 0), 0))
	m.Parent = folder
	if spec.open and spec.key == ManualBook.KEY then
		ManualBook.pose(m, 1, 1)
	end
	if spec.name then
		refs.props[spec.name] = m
	end
end

-- The skyline below a roof (WinCuts `city`): rows of dark buildings, the face towards the roof lit with windows.
local function makeCity(spec: any, origin: CFrame, folder: Instance, refs: Refs)
	local row, z = 0, -spec.near
	while -z < spec.far do
		local x = -spec.width / 2
		local k = 0
		while x < spec.width / 2 do
			local w = 14 + 12 * hash3(row, k, spec.seed)
			local h = spec.low + (spec.high - spec.low) * hash3(row + 17, k, spec.seed)
			local d = 18 + 8 * hash3(row, k + 31, spec.seed)
			local building = Create("Part", {
				Name = "Building",
				Size = Vector3.new(w, h, d),
				CFrame = origin * CFrame.new(x + w / 2, spec.ground + h / 2, z - d / 2),
				Color = Color3.fromRGB(20 + math.floor(10 * hash3(row, k, 3)), 20, 26),
				Material = Enum.Material.Concrete,
				Anchored = true,
				CanCollide = false,
				CanQuery = false,
				CanTouch = false,
				CastShadow = false,
				Parent = folder,
			}) :: BasePart
			-- its windows: a few lit rows near the top (where the camera sees them), most of them lit
			local gui = Create("SurfaceGui", {
				Name = "Windows",
				Face = Enum.NormalId.Back,
				SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud,
				PixelsPerStud = 4,
				LightInfluence = 0,
				Brightness = 1.6,
				Parent = building,
			}) :: SurfaceGui
			local cols = math.max(2, math.floor(w / 3.2))
			local rows = math.min(12, math.floor(h / 4.5))
			for r = 0, rows - 1 do
				for c = 0, cols - 1 do
					if hash3(row * 31 + r, k * 17 + c, spec.seed) < 0.55 then
						local warm = hash3(r, c, k + row) < 0.7
						Create("Frame", {
							BorderSizePixel = 0,
							BackgroundColor3 = if warm
								then Color3.fromRGB(255, 212, 150)
								else Color3.fromRGB(196, 210, 255),
							Position = UDim2.fromScale((c + 0.25) / cols, (r * 4.5 + 1.2) / h),
							Size = UDim2.fromScale(0.5 / cols, 2.2 / h),
							Parent = gui,
						})
					end
				end
			end
			table.insert(refs.buildings, { gui = gui, order = -(z - d / 2) + 0.01 * k })
			x += w + 4 + 6 * hash3(row + 5, k, spec.seed)
			k += 1
		end
		z -= 34
		row += 1
	end
end

-- The sun over the city (WinCuts `sun`): a great pale gold disc with its glow, and the banks of cloud over
-- it, which a "sunOut" event draws apart.
local SMOKE_CELL = 128 -- (VfxSmoke: 1024 square, eight frames a side)
local function picture(
	name: string,
	size: Vector2,
	cf: CFrame,
	color: Color3,
	clear: number,
	folder: Instance
): ImageLabel
	local board = Create("Part", {
		Name = name,
		Size = Vector3.new(size.X, size.Y, 0.2),
		CFrame = cf,
		Transparency = 1,
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		Parent = folder,
	})
	local gui = Create("SurfaceGui", {
		Face = Enum.NormalId.Back,
		SizingMode = Enum.SurfaceGuiSizingMode.FixedSize,
		CanvasSize = Vector2.new(256, math.floor(256 * size.Y / size.X)),
		LightInfluence = 0,
		Parent = board,
	})
	return Create("ImageLabel", {
		BackgroundTransparency = 1,
		Size = UDim2.fromScale(1, 1),
		ImageColor3 = color,
		ImageTransparency = clear,
		Parent = gui,
	}) :: ImageLabel
end

local function makeSun(spec: any, origin: CFrame, folder: Instance, refs: Refs)
	local at = origin * CFrame.new(vec(spec.at))
	local size, gold = spec.size, rgb(spec.color)
	local halo = picture("SunGlow", Vector2.new(size * 3.4, size * 3.4), at * CFrame.new(0, 0, -6), gold, 0.62, folder)
	halo.Image = Vfx.Tex.id("VfxGlow")
	local function disc(name: string, wide: number, z: number, color: Color3)
		Create("Part", {
			Name = name,
			Shape = Enum.PartType.Cylinder,
			Size = Vector3.new(1, wide, wide),
			CFrame = at * CFrame.new(0, 0, z) * CFrame.Angles(0, math.pi / 2, 0),
			Color = color,
			Material = Enum.Material.Neon,
			Anchored = true,
			CanCollide = false,
			CanQuery = false,
			CanTouch = false,
			CastShadow = false,
			Parent = folder,
		})
	end
	disc("SunRing", size * 1.05, -2, gold)
	disc("SunDisc", size, 0, gold:Lerp(Color3.new(1, 1, 1), 0.12))
	local banks = {}
	local n = spec.banks or 8
	for k = 1, n do
		local side = if k % 2 == 0 then 1 else -1
		local wide = size * (1.5 + 0.7 * hash3(k, 2, 5))
		local x = side * size * (0.1 + 0.42 * hash3(k, 7, 3))
		local y = size * (-0.55 + 1.1 * (k - 1) / math.max(1, n - 1))
		local cf = at * CFrame.new(x, y, 8 + 2 * k)
		local image = picture("Cloud", Vector2.new(wide, wide * 0.5), cf, rgb(spec.cloud), 0.12, folder)
		image.Image = Vfx.Tex.id("VfxSmoke")
		image.ImageRectSize = Vector2.new(SMOKE_CELL, SMOKE_CELL)
		image.ImageRectOffset = Vector2.new((k * 3) % 8, 2 + k % 3) * SMOKE_CELL
		table.insert(banks, { image = image, side = side, wide = wide })
	end
	refs.sun = { halo = halo, banks = banks, size = size, gold = gold }
end

local function makeBoard(spec: any, origin: CFrame, folder: Instance)
	local n, s = spec.squares, spec.square
	local at = vec(spec.at)
	for i = 0, n - 1 do
		for j = 0, n - 1 do
			Create("Part", {
				Name = "Square",
				Size = Vector3.new(s, 0.5, s),
				CFrame = origin * CFrame.new(at.X - n * s / 2 + s / 2 + i * s, at.Y, at.Z - n * s / 2 + s / 2 + j * s),
				Color = rgb(if (i + j) % 2 == 0 then spec.light else spec.dark),
				Material = Enum.Material.Marble,
				Reflectance = 0.08,
				Anchored = true,
				CanCollide = false,
				CanQuery = false,
				CanTouch = false,
				Parent = folder,
			})
		end
	end
end

-- A chess piece of plain parts (as review_win.py draws them), with the ring that lights it up for a "glow" event.
local function makePiece(
	kind: string,
	color: string,
	x: number,
	z: number,
	origin: CFrame,
	folder: Instance
): { Instance }
	local tone = if color == "white" then Color3.fromRGB(226, 224, 218) else Color3.fromRGB(22, 22, 24)
	local shapes = if kind == "pawn"
		then {
			{ Vector3.new(0.8, 3.2, 3.2), 0.4, "Cylinder" },
			{ Vector3.new(2.6, 1.8, 1.8), 2.1, "Cylinder" },
			{ Vector3.new(1.9, 1.9, 1.9), 3.9, "Ball" },
		}
		else {
			{ Vector3.new(0.9, 3.4, 3.4), 0.45, "Cylinder" },
			{ Vector3.new(3.6, 2.4, 2.4), 2.7, "Cylinder" },
			{ Vector3.new(0.9, 2.9, 2.9), 4.9, "Cylinder" },
		}
	local made: { Instance } = {}
	for _, s in ipairs(shapes) do
		local cylinder = s[3] == "Cylinder"
		table.insert(
			made,
			Create("Part", {
				Shape = if cylinder then Enum.PartType.Cylinder else Enum.PartType.Ball,
				Size = s[1],
				CFrame = origin * CFrame.new(x, s[2], z) * (if cylinder
					then CFrame.Angles(0, 0, math.rad(90))
					else CFrame.identity),
				Color = tone,
				Material = Enum.Material.Marble,
				Anchored = true,
				CanCollide = false,
				CanQuery = false,
				CanTouch = false,
				Parent = folder,
			})
		)
	end
	if color == "white" then
		local ring = Create("Part", {
			Name = "Glow",
			Shape = Enum.PartType.Cylinder,
			Size = Vector3.new(0.12, 3.6, 3.6),
			CFrame = origin * CFrame.new(x, 0.06, z) * CFrame.Angles(0, 0, math.rad(90)),
			Color = Color3.fromRGB(236, 240, 255),
			Material = Enum.Material.Neon,
			Transparency = 1,
			Anchored = true,
			CanCollide = false,
			CanQuery = false,
			CanTouch = false,
			Parent = folder,
		})
		Create("PointLight", { Color = Color3.fromRGB(220, 230, 255), Range = 9, Brightness = 0, Parent = ring })
		table.insert(made, ring)
	end
	return made
end

local function makeStrings(list: any, origin: CFrame, folder: Instance, refs: Refs)
	local holder = Create("Part", {
		Name = "Strings",
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		Transparency = 1,
		Size = Vector3.new(0.1, 0.1, 0.1),
		CFrame = origin,
		Parent = folder,
	})
	for _, s in ipairs(list) do
		local a = Create("Attachment", { WorldPosition = (origin * CFrame.new(vec(s.from))).Position, Parent = holder })
		local b =
			Create("Attachment", { WorldPosition = (origin * CFrame.new(vec(s.to))).Position, Parent = holder }) :: Attachment
		local beam = Create("Beam", {
			Attachment0 = a,
			Attachment1 = b,
			Color = ColorSequence.new(Color3.fromRGB(178, 20, 32)),
			Width0 = 0.07,
			Width1 = 0.07,
			FaceCamera = true,
			LightEmission = 0.15,
			LightInfluence = 0.8,
			Segments = 1,
			Parent = holder,
		}) :: Beam
		table.insert(refs.strings, { beam = beam, far = b })
	end
end

-- Where the cut's room stands in the cutscene sets (WinCuts `room`), when it is built there: the sets come with a case's
-- map, and an import older than the rooms has none (the floor under the mark is how the room is known). Nil
-- elsewhere (the lobby's shop): the cut then plays far off on its own stand-in parts.
local function roomMark(cut: any): CFrame?
	local room = cut.room
	if not room then
		return nil
	end
	local mark = CFrame.new(Venues.SETS + Vector3.new(room.at[1], 0, room.at[2]))
	local hit = workspace:Raycast(mark.Position + Vector3.new(0, 6, 0), Vector3.new(0, -8, 0))
	if hit and math.abs(hit.Position.Y - mark.Position.Y) < 1.2 then
		return mark
	end
	return nil
end

local function build(cut: any, origin: CFrame, folder: Instance, inRoom: boolean): Refs
	local refs: Refs = {
		parts = {},
		props = {},
		lights = {},
		emitters = {},
		strings = {},
		buildings = {},
		rows = {},
		folder = folder,
		origin = origin,
		star = nil,
		cleanups = {},
	}
	for _, spec in ipairs(cut.parts or {}) do
		if not (inRoom and spec.stand) then
			makePart(spec, origin, folder, refs)
		end
	end
	for _, spec in ipairs(cut.props or {}) do
		if not (inRoom and spec.stand) then
			makeProp(spec, origin, folder, refs)
		end
	end
	if cut.city then
		makeCity(cut.city, origin, folder, refs)
	end
	if cut.sun then
		makeSun(cut.sun, origin, folder, refs)
	end
	if cut.board then
		makeBoard(cut.board, origin, folder)
	end
	for _, group in ipairs(cut.pieces or {}) do
		for _, x in ipairs(group.xs) do
			local made = makePiece(group.kind, group.color, x, group.z, origin, folder)
			if group.row then
				refs.rows[group.row] = refs.rows[group.row] or {}
				for _, item in ipairs(made) do
					if item.Name == "Glow" then
						table.insert(refs.rows[group.row], item)
					end
				end
			end
		end
	end
	if cut.strings then
		makeStrings(cut.strings, origin, folder, refs)
	end
	return refs
end

-- Events ----------------------------------------------------------------------------------------------------

local function tween(
	instance: Instance,
	seconds: number,
	props: { [string]: any },
	style: Enum.EasingStyle?,
	dir: Enum.EasingDirection?
)
	local t = TweenService:Create(
		instance,
		TweenInfo.new(seconds, style or Enum.EasingStyle.Sine, dir or Enum.EasingDirection.Out),
		props
	)
	t:Play()
	return t
end

-- Runs `fn(u)` from 0 to 1 over `seconds` (on RenderStepped), then `done`.
local function over(refs: Refs, seconds: number, fn: (number) -> (), done: (() -> ())?)
	local began = os.clock()
	local connection: RBXScriptConnection
	connection = RunService.RenderStepped:Connect(function()
		local u = math.clamp((os.clock() - began) / math.max(seconds, 1e-3), 0, 1)
		fn(u)
		if u >= 1 then
			connection:Disconnect()
			if done then
				done()
			end
		end
	end)
	table.insert(refs.cleanups, function()
		connection:Disconnect()
	end)
end

local function each(event: any): { string }
	if type(event.targets) == "table" then
		return event.targets
	end
	return if event.target then { event.target } else {}
end

local function setShown(item: Instance, shown: boolean)
	local list = if item:IsA("BasePart") then { item } else item:GetDescendants()
	for _, part in ipairs(list) do
		if part:IsA("BasePart") then
			part.Transparency = if shown then (part:GetAttribute("Alpha") :: number? or 0) else 1
		end
	end
end

-- What each event `act` does (WinCuts `events`).
local ACTS: { [string]: (refs: Refs, event: any, cut: any) -> () } = {}

ACTS.show = function(refs, event)
	for _, name in ipairs(each(event)) do
		local item = refs.parts[name] or refs.props[name]
		if item then
			setShown(item, true)
		end
	end
end

ACTS.hide = function(refs, event)
	for _, name in ipairs(each(event)) do
		local item = refs.parts[name] or refs.props[name]
		if item then
			setShown(item, false)
		end
	end
end

-- The pin (WinCuts.pin) ----------------------------------------------------------------------------------------

local function piece(refs: Refs, props: { [string]: any }): BasePart
	local part = Create("Part", {
		Anchored = false,
		Massless = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		TopSurface = Enum.SurfaceType.Smooth,
		BottomSurface = Enum.SurfaceType.Smooth,
	}) :: any
	for key, value in pairs(props) do
		part[key] = value
	end
	part.Parent = refs.folder
	return part
end

local function weldAt(part: BasePart, to: BasePart, at: CFrame): Weld
	part.CFrame = to.CFrame * at
	return Create("Weld", { Name = "Held", Part0 = to, Part1 = part, C0 = at, Parent = part }) :: Weld
end

-- A black band round the star's throat with a steel ring on it (`place`: the ring's middle, torso frame), and the pin the
-- ring draws. "pull" takes ring and pin off in the fist; "spark" burns where they were.
local STEEL = Color3.fromRGB(128, 130, 138)
ACTS.collar = function(refs, event)
	local torso = refs.star and refs.star:FindFirstChild("Torso")
	if not torso or not torso:IsA("BasePart") then
		return
	end
	local band = piece(refs, {
		Name = "Collar",
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(event.tall or 0.14, event.wide or 0.94, event.wide or 0.94),
		Color = Color3.fromRGB(14, 13, 16),
		Material = Enum.Material.Fabric,
	})
	weldAt(band, torso, CFrame.new(0, event.y or 1, 0) * CFrame.Angles(0, 0, math.pi / 2))
	local heart = piece(refs, { Name = "PinRing", Size = Vector3.new(0.05, 0.05, 0.05), Transparency = 1 })
	local home = CFrame.new(vec(event.place))
	weldAt(heart, torso, home)
	local radius, n = event.radius or 0.17, 12
	for k = 1, n do
		local a = k / n * math.pi * 2
		local bit = piece(refs, {
			Name = "PinRingBit",
			Shape = Enum.PartType.Cylinder,
			Size = Vector3.new(2 * math.pi * radius / n * 1.25, 0.06, 0.06),
			Color = STEEL,
			Material = Enum.Material.Metal,
			Reflectance = 0.15,
		})
		weldAt(bit, heart, CFrame.Angles(0, 0, a) * CFrame.new(0, radius, 0))
	end
	local rod = piece(refs, {
		Name = "PinRod",
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(0.46, 0.06, 0.06),
		Color = STEEL,
		Material = Enum.Material.Metal,
		Reflectance = 0.15,
	})
	-- (in the collar until it is pulled: lying along the band)
	weldAt(rod, heart, CFrame.new(-0.22, radius, 0.02))
	refs.parts.Collar = band
	refs.parts.PinRing = heart
	refs.parts.PinRod = rod
end

ACTS.pull = function(refs, event)
	local hand = refs.star and refs.star:FindFirstChild(event.part or "Right Arm")
	local heart, rod = refs.parts.PinRing, refs.parts.PinRod
	if not heart or not rod or not hand or not hand:IsA("BasePart") then
		return
	end
	local old, rodWeld = heart:FindFirstChild("Held"), rod:FindFirstChild("Held") :: Weld?
	local from = hand.CFrame:ToObjectSpace(heart.CFrame)
	if old then
		old:Destroy()
	end
	local grip = weldAt(heart, hand, from)
	local to = CFrame.new(vec(event.grip)) * angles(event.turn)
	local rodFrom, rodTo =
		if rodWeld then rodWeld.C0 else CFrame.identity,
		CFrame.Angles(0, 0, math.rad(58)) * CFrame.new(0, -0.4, 0) * CFrame.Angles(0, 0, math.pi / 2)
	over(refs, event.seconds or 0.2, function(u)
		grip.C0 = from:Lerp(to, u)
		if rodWeld then
			rodWeld.C0 = rodFrom:Lerp(rodTo, u)
		end
	end)
end

-- One spark at the throat, growing over `seconds`: a hot point, bits spat off it, its light on the face; then gone (the
-- blast takes over).
ACTS.spark = function(refs, event)
	local torso = refs.star and refs.star:FindFirstChild("Torso")
	if not torso or not torso:IsA("BasePart") then
		return
	end
	local seconds, big = event.seconds or 1.4, event.size or 0.7
	local offset = CFrame.new(vec(event.place))
	local dot = piece(refs, {
		Name = "Spark",
		Shape = Enum.PartType.Ball,
		Size = Vector3.one * 0.05,
		Material = Enum.Material.Neon,
		Color = Color3.fromRGB(255, 120, 40),
		Anchored = true,
	})
	local light =
		Create("PointLight", { Color = Color3.fromRGB(255, 120, 48), Range = 6, Brightness = 0, Parent = dot })
	local holder = Vfx.Emit.point(torso.CFrame * offset)
	local rays = Vfx.Emit.make(holder, {
		tex = "VfxSparks",
		ramp = { Color3.fromRGB(255, 244, 200), Color3.fromRGB(255, 176, 56), Color3.fromRGB(230, 70, 16) },
		size = { { 0, 0.5 }, { 1, 0.08 } },
		life = { 0.14, 0.36 },
		speed = { 3, 9 },
		spread = 180,
		accel = Vector3.new(0, -8, 0),
		face = "along",
		rate = 46,
		bright = 2.4,
		z = 1,
	})
	local star = Vfx.Emit.make(holder, {
		tex = "VfxGlow",
		color = Color3.fromRGB(255, 150, 50),
		size = 1,
		alpha = { { 0, 1 }, { 0.3, 0.35 }, { 1, 1 } },
		life = 0.16,
		rate = 34,
		speed = 0.001,
		light = 1,
		bright = 1.6,
		z = 1.5,
	})
	table.insert(refs.cleanups, function()
		holder:Destroy()
	end)
	over(refs, seconds, function(u)
		local k = u * u
		local flick = 0.82 + 0.18 * math.sin(u * seconds * 47) * math.cos(u * seconds * 31)
		local at = torso.CFrame * offset
		dot.CFrame = at
		holder.CFrame = at
		dot.Size = Vector3.one * (0.09 + (big - 0.09) * k) * flick
		dot.Color = Color3.fromRGB(255, 112, 30):Lerp(Color3.fromRGB(255, 238, 150), k)
		light.Range = 7 + 17 * k
		light.Brightness = (1.2 + 5 * k) * flick
		light.Color = Color3.fromRGB(255, 104, 40):Lerp(Color3.fromRGB(255, 206, 110), k)
		local glow = (1.6 + 7.5 * k) * big / 0.7
		star.Size = NumberSequence.new(glow * flick)
		rays.Rate = 40 + 90 * k
	end, function()
		dot:Destroy()
		holder:Destroy()
	end)
end

-- The blast: a cluster of burning balls thrown open from one point, white at its heart and orange at its rim, going to
-- red and then to smoke as it climbs; fire sheets and sparks through it, a ring along the ground, petals torn off the
-- bushes, and its light over everything.
local HEAT = {
	{ 0, Color3.fromRGB(255, 250, 226) },
	{ 0.12, Color3.fromRGB(255, 200, 104) },
	{ 0.3, Color3.fromRGB(255, 126, 18) },
	{ 0.5, Color3.fromRGB(200, 44, 6) },
	{ 0.78, Color3.fromRGB(64, 12, 6) },
	{ 1, Color3.fromRGB(22, 14, 14) },
}
local function heatAt(u: number): Color3
	for k = 2, #HEAT do
		local a, b = HEAT[k - 1] :: any, HEAT[k] :: any
		if u <= b[1] then
			return a[2]:Lerp(b[2], (u - a[1]) / (b[1] - a[1]))
		end
	end
	return (HEAT[#HEAT] :: any)[2]
end

ACTS.blast = function(refs, event)
	local at = refs.origin * CFrame.new(vec(event.place))
	local s, seconds = event.scale or 1, event.seconds or 2
	local random = Random.new(23)
	local balls: { { part: BasePart, dir: Vector3, reach: number, size: number, cool: number, late: number } } = {}
	local count = event.count or 64
	for k = 1, count do
		local rim = (k - 1) / (count - 1) -- (0 the heart, 1 the rim)
		local a, y = random:NextNumber(0, math.pi * 2), random:NextNumber(-0.15, 1)
		local flat = math.sqrt(math.max(0, 1 - y * y))
		table.insert(balls, {
			part = piece(refs, {
				Name = "Fireball",
				Shape = Enum.PartType.Ball,
				Size = Vector3.one * 0.1,
				Material = Enum.Material.Neon,
				Anchored = true,
				CFrame = at,
			}),
			dir = Vector3.new(math.cos(a) * flat, y, math.sin(a) * flat),
			reach = s * (0.6 + 9.6 * rim ^ 0.8) * random:NextNumber(0.8, 1.15),
			size = s * (7.4 - 4.8 * rim ^ 0.7) * random:NextNumber(0.75, 1.25),
			cool = 0.75 + 0.45 * rim * random:NextNumber(0.7, 1.3), -- (the rim goes red first)
			late = 0.05 * rim,
		})
	end
	over(refs, seconds, function(u)
		local t = u * seconds
		for _, ball in ipairs(balls) do
			local mine = math.max(0, t - ball.late)
			local open = 1 - (1 - math.clamp(mine / 0.5, 0, 1)) ^ 4
			local age = math.clamp(u * ball.cool * 1.15, 0, 1)
			local swell = open * (1 - math.clamp((age - 0.2) / 0.5, 0, 1) ^ 1.4)
			ball.part.Size = Vector3.one * math.max(0.05, ball.size * swell)
			ball.part.CFrame =
				CFrame.new(at.Position + ball.dir * ball.reach * open + Vector3.new(0, 2.6 * s * u * u, 0))
			ball.part.Color = heatAt(age)
		end
	end, function()
		for _, ball in ipairs(balls) do
			ball.part:Destroy()
		end
	end)
	local fire =
		{ Color3.fromRGB(255, 226, 150), Color3.fromRGB(255, 112, 22), Color3.fromRGB(120, 22, 6) } :: Palette.Ramp
	for k, off in ipairs({
		{ 0, 2, -3, 2.6, 0 },
		{ -5, 1, -4, 1.9, 0.08 },
		{ 5, 2.5, -4, 1.9, 0.12 },
		{ 0, 7, -2, 2.1, 0.3 },
		{ -7, 5, -3, 1.6, 0.42 },
		{ 7, 6, -3, 1.6, 0.5 },
		{ 1, 11, -2, 1.7, 0.62 },
	}) do
		Vfx.Clock.after(off[5], function()
			if refs.folder.Parent then
				Fresh.fireBurst(at * CFrame.new(Vector3.new(off[1], off[2], off[3]) * s), {
					ramp = fire,
					scale = s * off[4],
					lead = if k == 1 then 0.04 else 0.08,
				})
			end
		end)
	end
	Fresh.Win.wave(at * CFrame.new(0, 0.2 - (event.place[2] or 0), 0), { to = 30, from = 2, seconds = 1.1 }, fire[2], s)
	Vfx.Emit.burst(at, {
		{
			{
				tex = "VfxSparks",
				ramp = fire,
				size = { { 0, 1.1 * s }, { 1, 0.1 * s } },
				life = { 0.7, 1.9 },
				speed = { 26 * s, 70 * s },
				drag = 2,
				accel = Vector3.new(0, -26, 0),
				spread = 180,
				face = "along",
				bright = 2.2,
				z = 2,
			},
			70,
		},
		{
			{
				tex = "VfxAshFlakes",
				color = rgb(event.petals, Color3.fromRGB(226, 96, 128)),
				size = { { 0, 0.6 }, { 1, 0.4 } },
				alpha = { { 0, 0 }, { 0.8, 0.2 }, { 1, 1 } },
				life = { 2.5, 5 },
				speed = { 14, 40 },
				drag = 2.2,
				accel = Vector3.new(0, -2.4, 0),
				spread = 180,
				light = 0.2,
				lit = 0.8,
				rot = { 0, 360 },
				spin = { -160, 160 },
			},
			90,
		},
	})
	local sun = piece(refs, {
		Name = "BlastLight",
		Size = Vector3.one * 0.1,
		Transparency = 1,
		Anchored = true,
		CFrame = at * CFrame.new(0, 4, 0),
	})
	local light = Create("PointLight", { Color = fire[1], Range = 60, Brightness = 6, Shadows = true, Parent = sun })
	over(refs, seconds, function(u)
		light.Brightness = 6 * (1 - u) ^ 2
		light.Color = fire[1]:Lerp(Color3.fromRGB(255, 96, 34), math.min(1, u * 2))
	end)
end

ACTS.close = function(refs, event)
	local book = refs.props[event.target]
	if book then
		over(refs, event.seconds or 0.15, function(u)
			ManualBook.pose(book, 1 - u, 1 - u)
		end)
	end
end

ACTS.dim = function(refs, event)
	local entry = refs.lights[event.target]
	if entry then
		tween(entry.light, event.seconds or 0.4, { Brightness = entry.brightness * (event.to or 0) })
	end
end

-- Flames bend towards the star (the copy on the mark).
ACTS.lean = function(refs, event)
	local toward = refs.origin.Position + Vector3.new(0, 3, 0)
	for _, name in ipairs(each(event)) do
		local flame = refs.parts[name]
		if flame then
			local from = flame.CFrame
			local flat = Vector3.new(toward.X - from.X, 0, toward.Z - from.Z)
			local axis = if flat.Magnitude > 0.01 then flat.Unit:Cross(Vector3.yAxis) else Vector3.xAxis
			local bent = CFrame.new(from.Position) * CFrame.fromAxisAngle(axis, math.rad(-28)) * from.Rotation
			tween(flame, event.seconds or 0.8, { CFrame = bent })
			local emitter = refs.emitters[name]
			if emitter and flat.Magnitude > 0.01 then
				emitter.Acceleration = flat.Unit * 2.5
			end
		end
	end
end

ACTS.out = function(refs, event)
	for _, name in ipairs(each(event)) do
		local flame = refs.parts[name]
		local entry = refs.lights[name]
		local emitter = refs.emitters[name]
		if entry then
			tween(entry.light, 0.25, { Brightness = 0 })
		end
		if type(emitter) == "table" then
			-- (a living flame: it goes out with its own curl of smoke)
			emitter.out()
		elseif emitter then
			emitter.Enabled = false
		end
		if flame and type(emitter) ~= "table" then
			tween(flame, 0.15, { Transparency = 1 })
			smoke(flame.Position + Vector3.new(0, 0.2, 0), refs.folder, 8)
		end
	end
end

ACTS.flash = function(refs, event)
	local seconds = event.seconds or 0.3
	for _, name in ipairs(each(event)) do
		local entry = refs.lights[name]
		if entry then
			entry.light.Brightness = event.brightness or 5
			tween(entry.light, seconds, { Brightness = entry.brightness }, Enum.EasingStyle.Exponential)
		end
		local part = refs.parts[name]
		if part and part.Material == Enum.Material.Neon then
			local base = part.Color
			part.Color = rgb(event.color, Color3.new(1, 1, 1))
			tween(part, seconds, { Color = base }, Enum.EasingStyle.Exponential)
		end
	end
end

-- The Manual's pages torn loose: sheets spiralling up round a point, wider and higher, fading at the end.
ACTS.pages = function(refs, event)
	local centre = refs.origin * CFrame.new(vec(event.around))
	local count = event.count or 20
	local seconds = event.seconds or 4
	local sheets: { { part: BasePart, phase: number, speed: number, lift: number, tilt: number } } = {}
	local random = Random.new(41)
	for k = 1, count do
		local sheet = Create("Part", {
			Name = "Page",
			Size = Vector3.new(1.0, 0.03, 1.35),
			Color = Color3.fromRGB(206, 190, 160),
			Material = Enum.Material.SmoothPlastic,
			Anchored = true,
			CanCollide = false,
			CanQuery = false,
			CanTouch = false,
			CastShadow = false,
			CFrame = centre,
			Parent = refs.folder,
		}) :: BasePart
		table.insert(sheets, {
			part = sheet,
			phase = (k / count) * math.pi * 2,
			speed = random:NextNumber(1.6, 2.6),
			lift = random:NextNumber(7, 14),
			tilt = random:NextNumber(-1, 1),
		})
	end
	over(refs, seconds, function(u)
		for _, s in ipairs(sheets) do
			local a = s.phase + u * s.speed * math.pi * 2
			local radius = 1.2 + 4.8 * u
			local at = centre.Position + Vector3.new(math.cos(a) * radius, -1 + s.lift * u, math.sin(a) * radius)
			s.part.CFrame = CFrame.new(at) * CFrame.Angles(a * 1.3, a, s.tilt + u * 4)
			s.part.Transparency = math.clamp((u - 0.75) / 0.25, 0, 1)
		end
	end)
end

-- The city's lights die building by building, the farthest first, over `seconds`.
ACTS.cityOut = function(refs, event)
	local list = table.clone(refs.buildings)
	table.sort(list, function(a, b)
		return a.order > b.order
	end)
	local seconds = event.seconds or 2
	local n = #list
	over(refs, seconds, function(u)
		local upTo = math.floor(u * n + 0.5)
		for k = 1, upTo do
			list[k].gui.Enabled = false
		end
	end)
end

-- The city's lights come back building by building, the nearest first, all in one `color`.
ACTS.cityOn = function(refs, event)
	local list = table.clone(refs.buildings)
	table.sort(list, function(a, b)
		return a.order < b.order
	end)
	local color = rgb(event.color)
	local lit = 0
	over(refs, event.seconds or 1, function(u)
		local upTo = math.floor(u * #list + 0.5)
		for k = lit + 1, upTo do
			local gui = list[k].gui
			for _, pane in ipairs(gui:GetChildren()) do
				if pane:IsA("Frame") then
					pane.BackgroundColor3 = color
				end
			end
			gui.Enabled = true
		end
		lit = math.max(lit, upTo)
	end)
end

-- The cloud over the sun draws apart, its edges catching the gold, and the glow comes up.
ACTS.sunOut = function(refs, event)
	local sun = refs.sun
	if not sun then
		return
	end
	local seconds = event.seconds or 1.5
	tween(sun.halo, seconds, { ImageTransparency = 0.12 }, Enum.EasingStyle.Sine)
	for _, bank in ipairs(sun.banks) do
		local image = bank.image :: ImageLabel
		local gui = image.Parent :: any
		local board = gui.Parent :: BasePart
		tween(board, seconds * 1.6, {
			CFrame = board.CFrame * CFrame.new(bank.side * (sun.size * 0.55 + bank.wide * 0.45), 0, 0),
		}, Enum.EasingStyle.Sine, Enum.EasingDirection.Out)
		tween(image, seconds, { ImageColor3 = (image.ImageColor3 :: Color3):Lerp(sun.gold, 0.55) })
	end
end

-- Loose pages hanging in the air round a point, turning very slowly.
ACTS.pagesHang = function(refs, event)
	local centre = refs.origin * CFrame.new(vec(event.around))
	local random = Random.new(17)
	local sheets = {}
	for _ = 1, event.count or 12 do
		local a = random:NextNumber(0, math.pi * 2)
		local away = random:NextNumber(3.2, 7.5)
		-- (to the sides, never before the star's face)
		local x = math.cos(a) * away
		x += if x < 0 then -2.6 else 2.6
		local at = centre * CFrame.new(x, random:NextNumber(-3.5, 4), math.sin(a) * away * 0.6)
		local sheet = Create("Part", {
			Name = "Page",
			Size = Vector3.new(0.8, 0.03, 1.1),
			Color = Color3.fromRGB(196, 178, 148),
			Material = Enum.Material.SmoothPlastic,
			Anchored = true,
			CanCollide = false,
			CanQuery = false,
			CanTouch = false,
			CastShadow = false,
			CFrame = at * CFrame.Angles(random:NextNumber(-2, 2), a, random:NextNumber(-1, 1)),
			Parent = refs.folder,
		}) :: BasePart
		table.insert(sheets, { part = sheet, home = sheet.CFrame, turn = random:NextNumber(-0.25, 0.25) })
	end
	over(refs, event.seconds or 4, function(u)
		for _, s in ipairs(sheets) do
			s.part.CFrame = (s.home + Vector3.new(0, u * 0.7, 0)) * CFrame.Angles(s.turn * u, s.turn * 2 * u, 0)
		end
	end)
end

-- A string's far end whips to a part (the photo), then the string fades.
ACTS.snap = function(refs, event)
	local s = refs.strings[event.index]
	local target = refs.parts[event.toward]
	if not s or not target then
		return
	end
	local from = s.far.WorldPosition
	local to = target.Position
	over(refs, 0.14, function(u)
		s.far.WorldPosition = from:Lerp(to, u * u)
	end, function()
		s.beam.Color = ColorSequence.new(Color3.fromRGB(230, 40, 50))
		over(refs, 0.6, function(u)
			s.beam.Width0 = 0.07 * (1 - u)
			s.beam.Width1 = 0.07 * (1 - u)
		end)
	end)
end

-- Parts taken into the star's hand (welded to a body part at `grip`, keeping their arrangement).
ACTS.hold = function(refs, event)
	local star = refs.star
	local hand = star and star:FindFirstChild(event.part or "Right Arm")
	if not hand or not hand:IsA("BasePart") then
		return
	end
	local first = refs.parts[each(event)[1]]
	if not first then
		return
	end
	local anchor = hand.CFrame * CFrame.new(vec(event.grip))
	local offset = first.CFrame
	for _, name in ipairs(each(event)) do
		local part = refs.parts[name]
		if part then
			local relative = offset:ToObjectSpace(part.CFrame)
			part.Anchored = false
			part.Massless = true
			part.CFrame = anchor * relative
			Create("WeldConstraint", { Name = "Held", Part0 = hand, Part1 = part, Parent = part })
		end
	end
end

-- Parts put down again, at `place` (the first of them there, the rest kept round it).
ACTS.drop = function(refs, event)
	local first = refs.parts[each(event)[1]]
	if not first then
		return
	end
	local base = first.CFrame
	local goal = refs.origin * CFrame.new(vec(event.place))
	for _, name in ipairs(each(event)) do
		local part = refs.parts[name]
		if part then
			local relative = base:ToObjectSpace(part.CFrame)
			for _, weld in ipairs(part:GetChildren()) do
				if weld.Name == "Held" then
					weld:Destroy()
				end
			end
			part.Anchored = true
			part.CFrame = goal * CFrame.Angles(0, math.rad(-6), 0) * relative
		end
	end
end

-- The stamp's blow: CLOSED on the case file, a puff of dust.
ACTS.stamp = function(refs, event)
	local file = refs.parts[event.target]
	if file then
		local mark = file:FindFirstChild("Mark")
		if mark and mark:IsA("SurfaceGui") then
			mark.Enabled = true
		end
		smoke(file.Position + Vector3.new(0, 0.1, 0), refs.folder, 12, Color3.fromRGB(196, 190, 176))
		FxKit.shape("ring", CFrame.new(file.Position + Vector3.new(0, 0.12, 0)), {
			size = 4.5,
			seconds = 0.3,
			color = Color3.fromRGB(196, 190, 176),
			material = Enum.Material.ForceField,
			transparency = 0.15,
		})
	end
end

-- A model tipped over: turned about the bottom of its far side (away from the star), slowly, then fast.
ACTS.tip = function(refs, event)
	local model = refs.props[event.target]
	if not model then
		return
	end
	local pivot = model:GetPivot()
	local _, size = model:GetBoundingBox()
	local edge = pivot * CFrame.new(0, 0, -size.Z / 2) -- (the far side: -z, away from the star)
	local relative = edge:ToObjectSpace(pivot)
	over(refs, event.seconds or 1.8, function(u)
		local eased = u * u * u
		model:PivotTo(edge * CFrame.Angles(-math.rad(88) * eased, 0, 0) * relative)
	end)
end

-- A model shattered into shards (crimson) that fly out, fall and fade.
ACTS.shatter = function(refs, event)
	local model = refs.props[event.target]
	if not model then
		return
	end
	local cf, size = model:GetBoundingBox()
	setShown(model, false)
	local random = Random.new(7)
	local color = rgb(event.color, Color3.fromRGB(163, 25, 47))
	-- (the FX kit) the king bursts: a spike burst and a dome of crimson light where it stood
	FxKit.shape(
		"spikes",
		cf,
		{ size = size.Magnitude * 1.1, seconds = 0.25, color = color, transparency = 0.15, spin = 30 }
	)
	FxKit.shape(
		"dome",
		cf - Vector3.new(0, size.Y / 2, 0),
		{ size = size.Magnitude * 1.4, seconds = 0.45, color = color, transparency = 0.5 }
	)
	FxKit.light(cf.Position, color, 24, 6, 0.6)
	-- (and the blow itself: a star, a burst, sparks and spikes flung off it)
	Vfx.Recipes.impact(cf, { color = color, scale = math.clamp(size.Magnitude / 4, 0.6, 1.4), shake = false })
	local shards: { BasePart } = {}
	for _ = 1, event.count or 40 do
		local local_ = Vector3.new(
			random:NextNumber(-0.5, 0.5) * size.X,
			random:NextNumber(-0.5, 0.5) * size.Y,
			random:NextNumber(-0.5, 0.5) * size.Z
		)
		local at = cf * local_
		local shard = Create("WedgePart", {
			Name = "Shard",
			Size = Vector3.new(random:NextNumber(0.3, 1.1), random:NextNumber(0.2, 0.8), random:NextNumber(0.4, 1.4)),
			CFrame = CFrame.new(at)
				* CFrame.Angles(random:NextNumber(0, 6.28), random:NextNumber(0, 6.28), random:NextNumber(0, 6.28)),
			Color = if random:NextNumber() < 0.6 then color else Color3.fromRGB(20, 20, 22),
			Material = if random:NextNumber() < 0.5 then Enum.Material.Neon else Enum.Material.Glass,
			Anchored = false,
			CanCollide = false,
			CanQuery = false,
			CanTouch = false,
			Parent = refs.folder,
		}) :: BasePart
		shard.AssemblyLinearVelocity = (at - cf.Position).Unit * random:NextNumber(14, 30) + Vector3.new(0, 10, 0)
		shard.AssemblyAngularVelocity = Vector3.new(random:NextNumber(-8, 8), random:NextNumber(-8, 8), 0)
		table.insert(shards, shard)
	end
	over(refs, 1.8, function(u)
		for _, shard in ipairs(shards) do
			shard.Transparency = math.clamp((u - 0.4) / 0.6, 0, 1)
		end
	end)
end

-- Fires lit (a part made with emit = "fire"): they catch and grow to `scale` of their size; `flare` burns them
-- taller (a file thrown on them).
ACTS.ignite = function(refs, event)
	for _, name in ipairs(each(event)) do
		local fire = refs.emitters[name]
		if type(fire) == "table" and fire.ignite then
			fire.ignite(event.scale)
			if event.flare then
				fire.flare(true)
				task.delay(event.seconds or 1.2, function()
					fire.flare(false)
				end)
			end
		end
		local part = refs.parts[name]
		if part then
			smoke(part.Position, refs.folder, 10, Color3.fromRGB(255, 150, 70))
		end
	end
end

-- Parts burned away (a page, a photo): blackened from their own colour, then gone in a breath of smoke and sparks.
ACTS.char = function(refs, event)
	local seconds = event.seconds or 1.5
	for _, name in ipairs(each(event)) do
		local part = refs.parts[name]
		if part then
			local base = part.Color
			local alpha = part.Transparency
			over(refs, seconds, function(u)
				part.Color = base:Lerp(Color3.fromRGB(26, 20, 16), math.clamp(u / 0.6, 0, 1))
				part.Transparency = alpha + (1 - alpha) * math.clamp((u - 0.55) / 0.45, 0, 1)
			end, function()
				smoke(part.Position, refs.folder, 12, Color3.fromRGB(60, 56, 54))
			end)
		end
	end
end

-- Parts (or a prop) thrown: off whatever held them, along an arc to `to` over `seconds` (`fall`: dropping faster
-- as they go, as a thing falls), turning `spin` turns about x, y and z; hidden where they land with `hide`.
ACTS.fling = function(refs, event)
	local names = each(event)
	local items: { { part: BasePart?, model: Model?, relative: CFrame } } = {}
	local base: CFrame? = nil
	for _, name in ipairs(names) do
		local part = refs.parts[name]
		local model = if part then nil else refs.props[name]
		local cf = if part then part.CFrame elseif model then model:GetPivot() else nil
		if cf then
			base = base or cf
			if part then
				for _, weld in ipairs(part:GetChildren()) do
					if weld.Name == "Held" then
						weld:Destroy()
					end
				end
				part.Anchored = true
			end
			table.insert(items, { part = part, model = model, relative = (base :: CFrame):ToObjectSpace(cf) })
		end
	end
	if not base then
		return
	end
	local from = (base :: CFrame).Position
	local goal = (refs.origin * CFrame.new(vec(event.to))).Position
	local turn = (base :: CFrame).Rotation
	local spin = if type(event.spin) == "table" then vec(event.spin) else Vector3.new(event.spin or 1, 0, 0)
	local arc = event.arc or 1
	over(refs, event.seconds or 1, function(u)
		local down = if event.fall then u * u else u
		local at = Vector3.new(
			from.X + (goal.X - from.X) * u,
			from.Y + (goal.Y - from.Y) * down,
			from.Z + (goal.Z - from.Z) * u
		) + Vector3.new(0, arc * 4 * u * (1 - u), 0)
		local cf = CFrame.new(at)
			* CFrame.Angles(spin.X * u * math.pi * 2, spin.Y * u * math.pi * 2, spin.Z * u * math.pi * 2)
			* turn
		for _, item in ipairs(items) do
			if item.part then
				item.part.CFrame = cf * item.relative
			elseif item.model then
				item.model:PivotTo(cf * item.relative)
			end
		end
	end, function()
		if event.hide then
			for _, item in ipairs(items) do
				setShown((item.part or item.model) :: Instance, false)
			end
		end
	end)
end

-- Words on a part (its `text`, made hidden) shown: a screen's headline, a label.
ACTS.text = function(refs, event)
	for _, name in ipairs(each(event)) do
		local part = refs.parts[name]
		local mark = part and part:FindFirstChild("Mark")
		if mark and mark:IsA("SurfaceGui") then
			mark.Enabled = true
		end
	end
end

-- A string of the board burning: it glows ember-orange along its length, then blackens and thins away.
ACTS.scorch = function(refs, event)
	local s = refs.strings[event.index]
	if not s then
		return
	end
	s.beam.LightEmission = 1
	s.beam.Color = ColorSequence.new(Color3.fromRGB(255, 150, 60))
	local a0 = s.beam.Attachment0
	if a0 then
		smoke(a0.WorldPosition:Lerp(s.far.WorldPosition, 0.5), refs.folder, 6, Color3.fromRGB(255, 120, 50))
	end
	over(refs, event.seconds or 0.9, function(u)
		s.beam.Color = ColorSequence.new(Color3.fromRGB(255, 150, 60):Lerp(Color3.fromRGB(20, 14, 12), u))
		s.beam.LightEmission = 1 - u
		s.beam.Width0 = 0.07 * (1 - u)
		s.beam.Width1 = 0.07 * (1 - u)
	end)
end

-- A row of the white pieces lights up.
ACTS.glow = function(refs, event)
	for _, ring in ipairs(refs.rows[event.row] or {}) do
		if ring:IsA("BasePart") then
			tween(ring, 0.4, { Transparency = 0.15 })
			local light = ring:FindFirstChildOfClass("PointLight")
			if light then
				tween(light, 0.4, { Brightness = 1.6 })
			end
		end
	end
end

-- The VFX kit on a cut's beat (2026-11-15, the user: every cutscene at the death scenes' level of effects): `kind` (FX
-- below) at `place` (the star's floor frame) or on a part, prop or the star's body part (`on`, moved by `offset`), its up
-- along `face` (a floor-frame direction; the floor's up when not given), in `color`, `scale` big, over `seconds`.
local FX: { [string]: (refs: Refs, at: CFrame, event: any, color: Color3, s: number) -> () } = {}
local WHITE = Color3.new(1, 1, 1)

-- a hit: a white star, a burst of its colour, spikes and sparks flung off (Recipes.impact)
FX.impact = function(_, at, event, color, s)
	if Pilot.on.winFxImpact then
		-- (stage 4c: the new impact in the cut's own colour, hitting at once; the event can name a style)
		Fresh.impact(at, {
			style = event.style,
			ramp = Palette.shop(color),
			scale = s,
			ground = event.ground == true,
			shake = false,
			flash = false,
			lead = 0.06,
		})
		return
	end
	Vfx.Recipes.impact(at, {
		color = color,
		scale = s,
		ground = event.ground == true,
		shake = false,
		flash = false,
		spikes = event.spikes ~= false,
	})
end

-- a glint: a star that blooms and closes
FX.glint = function(_, at, _, color, s)
	if Pilot.on.winFxGlint then
		Fresh.glint(at.Position, { ramp = Palette.shop(color), scale = s, lead = 0.06 })
		return
	end
	Vfx.Recipes.twinkle(at.Position, { color = color, scale = s })
end

-- a column of light out of the floor
FX.pillar = function(_, at, event, color, s)
	if Pilot.on.winFxPillar then
		Fresh.pillar(at, {
			ramp = Palette.shop(color),
			height = (event.height or 12) * s,
			radius = (event.radius or 1.2) * s,
			seconds = event.seconds or 1.2,
			lead = 0.06,
		})
		return
	end
	Vfx.Recipes.pillar(at, {
		color = color,
		height = (event.height or 12) * s,
		radius = (event.radius or 1.2) * s,
		seconds = event.seconds or 1.2,
	})
end

-- a shockwave: a ring of light growing flat round `at`'s up, thinning as it goes
FX.wave = function(_, at, event, color, s)
	if Pilot.on.winFxWave then
		Fresh.Win.wave(at, event, color, s)
		return
	end
	Vfx.Beams.wave(at, (event.from or 0.4) * s, (event.to or 9) * s, event.seconds or 0.7, {
		tex = "VfxRingBand",
		color = color,
		width = (event.width or 1.4) * s,
		bright = event.bright or 2.4,
		light = 1,
	})
end

-- lightning from `at` to `to` (floor frame), and its light on the set
FX.bolt = function(refs, at, event, color, s)
	local to = (refs.origin * CFrame.new(vec(event.to))).Position
	local seconds = event.seconds or 0.22
	if Pilot.on.winFxBolt then
		-- (the new arc: forked strokes that jump about for the act's seconds; the light below is unchanged)
		Fresh.arc(at.Position, to, {
			ramp = Palette.shop(color),
			seconds = math.max(seconds, 0.25),
			jag = event.jag,
			shake = false,
			lead = 0.04,
		})
	else
		Vfx.Beams.bolt(at.Position, to, seconds, {
			color = color,
			width = (event.width or 0.9) * s,
			bright = event.bright or 3,
			jag = event.jag,
			pieces = event.pieces or 10,
			rate = 22,
		})
	end
	Vfx.Light.flash(at.Position:Lerp(to, 0.5), color, event.range or 60 * s, event.brightness or 3, seconds + 0.2)
end

-- light thrown on the set, falling away
FX.light = function(_, at, event, color, s)
	Vfx.Light.flash(at.Position, color, event.range or 16 * s, event.brightness or 4, event.seconds or 0.4)
end

-- hot sparks flung out of a point, falling, a glow where they left
FX.sparks = function(_, at, event, color, s)
	if Pilot.on.winFxSparks then
		Fresh.Win.sparks(at, event, color, s)
		Vfx.Light.flash(at.Position, color, 10 * s, 2.5, 0.25)
		return
	end
	local hot = color:Lerp(WHITE, 0.65)
	Vfx.Emit.burst(at, {
		{
			{
				tex = "VfxStreak",
				color = { { 0, WHITE }, { 0.3, hot }, { 1, color } },
				size = { { 0, 0.2 * s }, { 1, 0.03 * s } },
				squash = -2,
				life = { 0.25, 0.7 },
				speed = { 12 * s, 28 * s },
				drag = 3,
				accel = Vector3.new(0, -42, 0),
				spread = event.spread or 75,
				face = "along",
				bright = 2.2,
				light = 1,
				z = 1,
			},
			event.count or 22,
		},
		{
			{
				tex = "VfxGlow",
				color = color,
				size = { { 0, 1.2 * s }, { 0.2, 2.4 * s }, { 1, 2.8 * s } },
				alpha = { { 0, 0.25 }, { 1, 1 } },
				life = 0.28,
				bright = 1.2,
				z = 0.5,
			},
			1,
		},
	})
	Vfx.Light.flash(at.Position, color, 10 * s, 2.5, 0.25)
end

-- a soft bloom of light that swells and fades over `seconds` (a fire flaring, a page catching)
FX.bloom = function(_, at, event, color, s)
	if Pilot.on.winFxBloom then
		Fresh.Win.bloom(at, event, color, s)
		return
	end
	Vfx.Emit.burst(at, {
		tex = "VfxGlow",
		color = color,
		size = { { 0, 1.5 * s }, { 0.3, (event.size or 6) * s }, { 1, (event.size or 6) * 1.2 * s } },
		alpha = { { 0, 0.6 }, { 0.25, 0.2 }, { 1, 1 } },
		life = event.seconds or 0.9,
		bright = event.bright or 1.2,
		z = 0.5,
	}, 1)
end

-- a ring of light facing the camera, opening (a power landing, a vow)
FX.ring = function(_, at, event, color, s)
	if Pilot.on.winFxRing then
		Fresh.Win.ring(at, event, color, s)
		return
	end
	Vfx.Emit.burst(at, {
		tex = "VfxRing",
		color = { { 0, WHITE }, { 0.3, color }, { 1, color } },
		size = { { 0, 0.5 * s }, { 1, (event.size or 9) * s } },
		alpha = { { 0, 0 }, { 0.6, 0.35 }, { 1, 1 } },
		life = event.seconds or 0.45,
		bright = 2,
		z = 2,
	}, 1)
end

-- puffs of dust or smoke kicked out along the floor
FX.dust = function(_, at, event, color, s)
	if Pilot.on.winFxDust then
		Fresh.Win.dust(at, event, color, s)
		return
	end
	Vfx.Emit.burst(at, {
		tex = "VfxDust",
		color = color,
		size = { { 0, 0.8 * s }, { 1, 2.6 * s } },
		alpha = { { 0, 0.55 }, { 1, 1 } },
		life = { 0.6, 1.2 },
		speed = { 3 * s, 7 * s },
		drag = 4,
		spread = event.spread or 85,
		rot = { 0, 360 },
		spin = { -40, 40 },
		light = 0,
		lit = 1,
	}, event.count or 10)
end

-- particles held over a box for `seconds`: "embers" rising off a fire, "motes" of dust drifting in a light, "ash"
-- falling, "drizzle" of sparks off a burning edge
local HELD = {
	embers = function(color: Color3, s: number)
		return {
			tex = "VfxEmber",
			color = { { 0, Color3.fromRGB(255, 236, 170) }, { 0.45, color }, { 1, Color3.fromRGB(110, 26, 8) } },
			size = { { 0, 0.16 * s }, { 1, 0.02 * s } },
			life = { 1.2, 2.4 },
			speed = { 1.5, 4.5 },
			spread = 25,
			accel = Vector3.new(0.8, 3, 0),
			drag = 0.6,
			rate = 30,
			bright = 2.2,
			rot = { 0, 360 },
			spin = { -140, 140 },
		}
	end,
	motes = function(color: Color3, s: number)
		return {
			tex = "VfxGlow",
			color = color,
			size = { { 0, 0 }, { 0.2, 0.09 * s }, { 0.8, 0.07 * s }, { 1, 0 } },
			life = { 3, 5 },
			speed = { 0.05, 0.3 },
			spread = 180,
			accel = Vector3.new(0.05, 0.04, 0),
			rate = 14,
			bright = 0.9,
			light = 0.6,
		}
	end,
	ash = function(color: Color3, s: number)
		return {
			tex = "VfxAsh",
			color = color,
			size = { { 0, 0.18 * s }, { 1, 0.1 * s } },
			life = { 2.5, 4 },
			speed = { 0.4, 1.2 },
			spread = 180,
			accel = Vector3.new(0.4, -1.2, 0),
			rate = 18,
			light = 0,
			lit = 1,
			rot = { 0, 360 },
			spin = { -90, 90 },
		}
	end,
	drizzle = function(color: Color3, s: number)
		return {
			tex = "VfxStreak",
			color = { { 0, WHITE }, { 0.4, color }, { 1, color } },
			size = { { 0, 0.12 * s }, { 1, 0.02 * s } },
			squash = -1.6,
			life = { 0.3, 0.6 },
			speed = { 2, 6 },
			spread = 40,
			accel = Vector3.new(0, -30, 0),
			face = "along",
			rate = 24,
			bright = 2,
		}
	end,
}

for kind, make in pairs(HELD) do
	FX[kind] = function(refs, at, event, color, s)
		local box = vec(event.box or { 1, 0.2, 1 })
		local holder = Vfx.Emit.point(at, box)
		local flag = ("winFx" .. string.upper(string.sub(kind, 1, 1)) .. string.sub(kind, 2)) :: string
		local spec = if (Pilot.on :: any)[flag] then (Fresh.Win.HELD :: any)[kind](color, s) else make(color, s)
		spec.rate = (event.rate or spec.rate) :: number
		spec.shape = Enum.ParticleEmitterShape.Box
		local _, stop = Vfx.Emit.hold(holder, spec)
		local over = false
		local function finish()
			if over then
				return
			end
			over = true
			stop()
			Vfx.Clock.after(Vfx.Emit.longest(spec) + 0.4, function()
				holder:Destroy()
			end)
		end
		Vfx.Clock.after(event.seconds or 2, finish)
		table.insert(refs.cleanups, function()
			finish()
			holder:Destroy()
		end)
	end
end

ACTS.fx = function(refs, event)
	local fx = FX[event.kind]
	if not fx then
		return
	end
	local at: CFrame
	local name = event.on
	local target = if name
		then refs.parts[name] or refs.props[name] or (if refs.star then refs.star:FindFirstChild(name) else nil)
		else nil
	if target then
		local pos = if target:IsA("Model") then target:GetPivot().Position else (target :: BasePart).Position
		at = refs.origin.Rotation + pos + refs.origin:VectorToWorldSpace(vec(event.offset or { 0, 0, 0 }))
	elseif event.place then
		at = refs.origin * CFrame.new(vec(event.place))
	else
		return
	end
	if event.face then
		local up = refs.origin:VectorToWorldSpace(vec(event.face)).Unit
		if math.abs(up.Y) < 0.98 then
			at = CFrame.lookAt(at.Position, at.Position + up) * CFrame.Angles(-math.pi / 2, 0, 0)
		end
	end
	-- (an effect that fails is dropped with a warning; it never ends the cutscene, as a failing step does)
	local ok, err = pcall(fx, refs, at, event, rgb(event.color, Color3.fromRGB(255, 170, 80)), event.scale or 1)
	if not ok then
		warn("[DeathsGambit] win cutscene fx " .. tostring(event.kind) .. ": " .. tostring(err))
	end
end

-- The death scenes' own (Shared/Cinema/DeathCuts) ------------------------------------------------------------------

-- Death's Manual, open in the dark, the lines written in it ("$name": the star's name), as a death in a case opens: it
-- takes the camera for its `seconds` (the scene's shots come after).
ACTS.book = function(refs, event)
	local token = refs.token
	if not token then
		return
	end
	local lines = {}
	-- (a death scene's: one sentence, the star's name and how they died, Shared/Presentation/DeathLines)
	if type(event.cause) == "string" then
		table.insert(lines, { text = DeathLines.sentence(refs.starName or "", event.cause), scatter = true })
	end
	for _, line in ipairs(event.lines or {}) do
		local text = if line.text == "$name" then refs.starName or "" else tostring(line.text)
		table.insert(lines, { text = text, small = line.small == true })
	end
	local seconds = event.seconds or 1.6
	local stop = BookStage.play(token, lines, seconds, nil)
	local stopped = false
	local function once()
		if not stopped then
			stopped = true
			stop()
		end
	end
	task.delay(seconds, once)
	table.insert(refs.cleanups, once)
end

-- The star is acted to the end from here (a death): no breath or glance over it (Anim/Life); the death's own effects
-- on its beats (Presentation/DeathVfx), from when its clip starts.
ACTS.lifeless = function(refs, event, cut)
	if refs.star then
		refs.star:SetAttribute(Life.ATTRIBUTE, 0)
		DeathVfx.play(cut.clip, refs.star, os.clock() + ((cut.clipAt or 0) - (event.at or 0)))
	end
end

-- A custom death's effect on the star (Presentation/CustomDeaths); `hit` seconds on, the body meets the floor.
ACTS.deathFx = function(refs, event)
	if refs.star then
		CustomDeaths.play(event.reason, refs.star, { hit = event.hit })
	end
end

-- A tear: a glint of light running down the star's cheek over `seconds`.
ACTS.tear = function(refs, event)
	local star = refs.star
	local head = if star then star:FindFirstChild("Head") else nil
	if not head or not head:IsA("BasePart") then
		return
	end
	local seconds = event.seconds or 1.2
	local side = event.side or 0.24
	local spark = Vfx.Emit.point(head.CFrame)
	local glint = Vfx.Emit.make(spark, {
		tex = "VfxFlare",
		color = Color3.fromRGB(235, 245, 255),
		size = { { 0, 0.16 }, { 1, 0.04 } },
		life = 0.18,
		rate = 50,
		speed = 0.001,
		light = 1,
		bright = 2,
		z = 2,
	})
	local began = os.clock()
	Vfx.Clock.every(function()
		local u = (os.clock() - began) / seconds
		if u >= 1 or not head.Parent then
			glint.Enabled = false
			Vfx.Clock.after(0.4, function()
				spark:Destroy()
			end)
			return false
		end
		spark.CFrame = head.CFrame * CFrame.new(side, 0.08 - 0.42 * u, -0.61)
		return true
	end)
end

-- The cause of death across the screen, over the star's name.
ACTS.card = function(refs, event)
	table.insert(
		refs.cleanups,
		Cinema.card({
			kicker = tostring(event.kicker or ""),
			title = refs.starName or "",
			subtitle = tostring(event.subtitle or ""),
			color = Color3.fromRGB(196, 32, 44),
			y = 0.74,
		})
	)
end

WinCinema.ACTS = ACTS

-- A torch in an extra's right hand (WinCuts `extras`: torch), its beam down the arm.
local function giveTorch(refs: Refs, who: Model)
	local hand = who:FindFirstChild("Right Arm")
	if not hand or not hand:IsA("BasePart") then
		return
	end
	local body = piece(refs, {
		Name = "Torch",
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(1.1, 0.26, 0.26),
		Color = Color3.fromRGB(20, 20, 24),
		Material = Enum.Material.Metal,
	})
	weldAt(body, hand, CFrame.new(0, -1.25, 0) * CFrame.Angles(0, 0, math.pi / 2))
	local lens = piece(refs, {
		Name = "TorchLens",
		Size = Vector3.new(0.22, 0.05, 0.22),
		Color = Color3.fromRGB(255, 244, 220),
		Material = Enum.Material.Neon,
	})
	weldAt(lens, hand, CFrame.new(0, -1.82, 0))
	Create("SpotLight", {
		Color = Color3.fromRGB(255, 236, 206),
		Face = Enum.NormalId.Bottom,
		Angle = 40,
		Range = 40,
		Brightness = 7,
		Shadows = true,
		Parent = lens,
	})
	local near = Create("Attachment", { Position = Vector3.new(0, 0, 0), Parent = lens })
	local far = Create("Attachment", { Position = Vector3.new(0, -11, 0), Parent = lens })
	Create("Beam", {
		Attachment0 = near,
		Attachment1 = far,
		Width0 = 0.3,
		Width1 = 6,
		FaceCamera = true,
		Color = ColorSequence.new(Color3.fromRGB(255, 232, 206)),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.55),
			NumberSequenceKeypoint.new(0.5, 0.86),
			NumberSequenceKeypoint.new(1, 1),
		}),
		LightEmission = 1,
		LightInfluence = 0,
		Segments = 1,
		Parent = lens,
	})
	Vfx.Emit.hold(near, {
		tex = "VfxGlow",
		color = Color3.fromRGB(255, 236, 210),
		size = 2.6,
		alpha = { { 0, 1 }, { 0.2, 0.45 }, { 0.8, 0.45 }, { 1, 1 } },
		life = 0.5,
		rate = 6,
		speed = 0.001,
		locked = true,
		light = 1,
		bright = 1.4,
		z = 0.5,
	})
end

-- Playing ---------------------------------------------------------------------------------------------------

export type Options = {
	userId: number?, -- the star (nil: the faceless figure)
	other: number?, -- the other one in it, for a cut with a `pair` (WinCuts)
	at: number?, -- the server time its first frame stands at (now when nil)
	wait: boolean?, -- block until it is over (the default); false returns at once with the stopper
	glideBack: boolean?, -- give the camera back with a glide (the shop's preview) instead of a cut
	named: string?, -- the name a set's "$dead" mark reads (the grave after "A true patriot")
	onEnd: (() -> ())?,
}

-- Writes `name` where a set's marks read "$dead" (a headstone's).
local function nameMarks(refs: Refs, name: string)
	for _, part in pairs(refs.parts) do
		local mark = part:FindFirstChild("Mark")
		local label = mark and mark:FindFirstChildOfClass("TextLabel")
		if label and string.find(label.Text, "$dead", 1, true) then
			label.Text = string.gsub(label.Text, "%$dead", function()
				return string.upper(name)
			end)
		end
	end
end

local function perform(name: string, options: Options?): () -> ()
	local cut = WinCinema.get(name)
	local opts = options or {}
	if not cut then
		return function() end
	end
	if cut.scene then
		-- (a rebuilt win: a scene like the shop deaths', its star in the victim's place)
		WinCinema.current = name
		return SceneDeaths.play(cut.scene, {
			victim = opts.userId,
			-- (a win with somebody else in it: the match's Diavolo or Ace; in the shop's preview anyone else here)
			saluter = if cut.pair then opts.other or WinCinema.saluter() else nil,
			at = opts.at,
			wait = opts.wait,
			glideBack = opts.glideBack,
			lit = (opts :: any).lit,
			onEnd = function()
				if WinCinema.current == name then
					WinCinema.current = nil
				end
				if opts.onEnd then
					opts.onEnd()
				end
			end,
		})
	end
	local length = cut.length or 8
	local zero = opts.at or workspace:GetServerTimeNow()
	local camera = workspace.CurrentCamera
	local home, homeFov = if camera then camera.CFrame else CFrame.identity, if camera then camera.FieldOfView else 70
	local stage = Stage.new()
	local room = roomMark(cut)
	local origin = room or WinCinema.ORIGIN
	local refs: Refs? = nil
	local token = CameraDirector.take(length + TAIL + 2)
	local done = false
	local screen: { () -> () } = {}
	local sounds: { Sound } = {}
	local undress: (() -> ())? = nil

	local function finish()
		if done then
			return
		end
		done = true
		if WinCinema.current == name then
			WinCinema.current = nil
		end
		for _, cleanup in ipairs(screen) do
			pcall(cleanup)
		end
		if refs then
			for _, cleanup in ipairs(refs.cleanups) do
				pcall(cleanup)
			end
		end
		if undress then
			pcall(undress)
		end
		for _, sound in ipairs(sounds) do
			pcall(function()
				sound:Destroy()
			end)
		end
		pcall(function()
			stage:destroy()
		end)
		if opts.glideBack then
			Cinema.comeHome(token, home, homeFov)
		else
			CameraDirector.release(token)
		end
		if opts.onEnd then
			task.spawn(opts.onEnd)
		end
	end

	local function step(fn: () -> ())
		if done then
			return
		end
		local ok, err = pcall(fn)
		if not ok then
			warn("[DeathsGambit] win cutscene " .. name .. ": " .. tostring(err))
			finish()
		end
	end

	WinCinema.current = name
	step(function()
		refs = build(cut, origin, stage.folder, room ~= nil)
		WinCinema.lastRefs = refs
		nameMarks(refs :: Refs, opts.named or "")
		-- the star: a copy of the winner (their match look), or the faceless figure
		local source = if opts.userId then opts.userId else Stage.figure()
		local star = stage:cast(source :: any, origin, nil)
		if not star and opts.userId then
			star = stage:cast(Stage.figure() :: any, origin, nil)
		end
		if star then
			local r = refs :: Refs
			r.star = star
			r.token = token
			local who = if opts.userId then Players:GetPlayerByUserId(opts.userId) else nil
			-- (the case's own list first: it names the test bots too)
			r.starName = (if opts.userId then ClientState.publicNameOf(opts.userId) else nil)
				or (if who then NameUtil.publicName(who) else "Unknown")
			-- (a death scene's clip starts later, `clipAt`: until then the star stands in its first frame)
			local clipAt = cut.clipAt or 0
			local elapsed = math.max(0, workspace:GetServerTimeNow() - zero)
			PoseController.bindWhenReady(star, 2)
			PoseController.play(star, cut.clip, { fadeIn = 0, startAt = os.clock() - elapsed + clipAt })
			local function dress()
				if not done then
					undress = EmoteController.dress(star, cut.clip, function()
						return not done
					end)
				end
			end
			if clipAt > elapsed then
				task.delay(clipAt - elapsed, dress)
			else
				dress()
			end
		end
		-- (whoever else is in it: faceless figures, each at a mark of its own, in step with the star)
		for _, extra in ipairs(cut.extras or {}) do
			local mark = origin * CFrame.new(vec(extra.at)) * CFrame.Angles(0, math.rad(extra.turn or 0), 0)
			local other = stage:cast(Stage.figure() :: any, mark, nil)
			if other then
				if extra.torch then
					giveTorch(refs :: Refs, other)
				end
				PoseController.bindWhenReady(other, 2)
				PoseController.play(other, extra.clip, {
					fadeIn = 0,
					startAt = os.clock() - math.max(0, workspace:GetServerTimeNow() - zero),
				})
			end
		end
		Cinema.letterbox(true)
		table.insert(screen, function()
			Cinema.letterbox(false)
		end)
		local grade = cut.grade
		if grade then
			table.insert(
				screen,
				Cinema.tint({
					Saturation = grade.saturation or 0,
					Contrast = grade.contrast or 0,
					Brightness = grade.brightness or 0,
					TintColor = rgb(grade.tint, Color3.new(1, 1, 1)),
				}, 0.3)
			)
		end
		if cut.vignette then
			table.insert(screen, Cinema.vignette(rgb(cut.vignette.color, Color3.new()), cut.vignette.strength))
		end
	end)
	if done then
		return finish
	end

	-- everything timed, in the cutscene's seconds
	local events: { { t: number, fn: () -> (), order: number? } } = {}
	local shots = cut.shots or {}
	for index, shot in ipairs(shots) do
		local nextAt = if shots[index + 1] then shots[index + 1].at else length
		local view =
			CFrame.lookAt((origin * CFrame.new(vec(shot.eye))).Position, (origin * CFrame.new(vec(shot.look))).Position)
		table.insert(events, {
			t = shot.at,
			fn = function()
				if (shot.glide or 0) > 0 then
					CameraDirector.move(token, view, shot.glide, shot.fov, Enum.EasingStyle.Sine)
				else
					CameraDirector.cut(token, view, shot.fov)
				end
			end,
		})
		local to = shot.to
		if to then
			local eye = (origin * CFrame.new(vec(to.eye or shot.eye))).Position
			local look = (origin * CFrame.new(vec(to.look or shot.look))).Position
			table.insert(events, {
				t = shot.at + (shot.glide or 0),
				fn = function()
					local seconds = math.max(0.1, nextAt - shot.at - (shot.glide or 0))
					CameraDirector.move(
						token,
						CFrame.lookAt(eye, look),
						seconds,
						to.fov or shot.fov,
						Enum.EasingStyle.Sine
					)
				end,
			})
		end
	end
	for _, beat in ipairs(cut.beats or {}) do
		table.insert(events, {
			t = beat.at,
			fn = function()
				if beat.kind == "flash" then
					Cinema.flash(rgb(beat.color, Color3.new(1, 1, 1)), beat.strength, beat.seconds)
				elseif beat.kind == "still" then
					Cinema.still(rgb(beat.color, Color3.new(1, 0.16, 0.2)), beat.seconds)
				elseif beat.kind == "shake" then
					CameraDirector.shake(token, beat.strength or 0.1, beat.seconds or 0.3)
				end
			end,
		})
	end
	for _, event in ipairs(cut.events or {}) do
		local act = ACTS[event.act]
		if act then
			table.insert(events, {
				t = event.at,
				fn = function()
					act(refs :: Refs, event, cut)
				end,
			})
		end
	end
	for _, cue in ipairs(cut.sounds or {}) do
		table.insert(events, {
			t = cue.at,
			fn = function()
				local sound = Sfx.play(cue.slot)
				if sound then
					table.insert(sounds, sound)
				end
			end,
		})
	end
	for index, event in ipairs(events) do
		event.order = index
	end
	table.sort(events, function(a, b)
		if a.t ~= b.t then
			return a.t < b.t
		end
		return (a.order :: number) < (b.order :: number)
	end)

	local runner = task.spawn(function()
		for _, event in ipairs(events) do
			Cinema.waitUntil(zero + event.t)
			if done then
				return
			end
			step(event.fn)
		end
		Cinema.waitUntil(zero + length + TAIL)
		finish()
	end)
	-- (a watchdog, whatever happens)
	task.delay(length + TAIL + 3 + math.max(0, zero - workspace:GetServerTimeNow()), finish)
	local function stop()
		if coroutine.status(runner) ~= "dead" and runner ~= coroutine.running() then
			pcall(task.cancel, runner)
		end
		finish()
	end
	if opts.wait ~= false then
		while not done do
			task.wait(0.05)
		end
	end
	return stop
end

-- Plays a win cutscene on this screen: Config.SCENE_LEAD seconds of black first when its set is far from the camera (the
-- engine builds the light there meanwhile: without it the first seconds were silhouettes, or nothing at all), then the
-- scene. `at` is when the black starts; the server allows for it (RoundService.outroPlan). Returns the function that stops
-- it (and puts everything back).
local FAR = 200
function WinCinema.play(name: string, options: Options?): () -> ()
	local cut = WinCinema.get(name)
	local opts: Options = options or {}
	local camera = workspace.CurrentCamera
	local set: Vector3? = nil
	if cut and cut.scene then
		local shot, room = SceneDeaths.shot(cut.scene)
		set = if shot and room then ShotPlayer.opening(shot) else SceneDeaths.ORIGIN.Position
		if shot then
			ShotPlayer.warm(shot, Config.SCENE_LEAD - 0.02, true)
		end
		LightingController.warmSky(cut.scene)
	elseif cut then
		set = (roomMark(cut) or WinCinema.ORIGIN).Position
	end
	-- (a rebuilt win always has its black, however near: its props are drawn behind it)
	local near = camera and set and (camera.CFrame.Position - set).Magnitude < FAR
	if not cut or not set or not camera or (near and not cut.scene) then
		return perform(name, options)
	end
	local zero = (opts.at or workspace:GetServerTimeNow()) + Config.SCENE_LEAD
	local uncover = Cinema.black()
	local cool = CameraDirector.warm(set)
	local stopped, over = false, false
	local inner: (() -> ())? = nil
	local function show()
		cool()
		uncover()
	end
	local late = table.clone(opts) :: any
	late.at = zero
	late.wait = false
	late.lit = true
	late.onEnd = function()
		over = true
		if opts.onEnd then
			opts.onEnd()
		end
	end
	WinCinema.current = name
	local waiting = task.spawn(function()
		Cinema.waitUntil(zero)
		inner = perform(name, late)
		-- (let go once the scene has the camera and has drawn its first frame)
		task.delay(0.05, show)
	end)
	local function stop()
		if stopped then
			return
		end
		stopped = true
		if inner then
			inner()
			show()
			return
		end
		pcall(task.cancel, waiting)
		show()
		WinCinema.current = nil
		late.onEnd()
	end
	if opts.wait ~= false then
		while not over do
			task.wait(0.05)
		end
	end
	return stop
end

-- Plays the cutscene for the local player as the shop's preview (in the lobby, starring them), unless one plays;
-- `onEnd` when it is over.
local previewing: (() -> ())? = nil

-- Who salutes at this player's grave in the Preview of "A true patriot": a friend of theirs in the server first, else
-- anyone in it with a body here; nil (the faceless figure) when they are alone. (In a case the server picks:
-- DeathNoteService.)
function WinCinema.saluter(): number?
	local me = Players.LocalPlayer
	local friends, anyone = {}, {}
	for _, other in ipairs(Players:GetPlayers()) do
		if other ~= me and other.Character then
			table.insert(anyone, other.UserId)
			local ok, friend = pcall(me.IsFriendsWith, me, other.UserId)
			if ok and friend then
				table.insert(friends, other.UserId)
			end
		end
	end
	local pool = if #friends > 0 then friends else anyone
	return if #pool > 0 then pool[math.random(1, #pool)] else nil
end

-- (Returns whether it started: not while another plays or the camera is taken.) A grave played on its own (the debug
-- panel's gallery) has someone else at it and the player's own name on it, as at the end of "A true patriot".
function WinCinema.preview(name: string, onEnd: (() -> ())?): boolean
	if previewing or CameraDirector.busy() then
		return false
	end
	-- a scene death: its own cutscene starring this player (the patriot's grave: someone else at it, their name on it)
	local scene = sceneOf(name)
	if scene then
		local me = Players.LocalPlayer
		local stopper: (() -> ())? = nil
		local cancelled = false
		previewing = function()
			cancelled = true
			if stopper then
				stopper()
			end
		end
		task.spawn(function()
			local saluter = if scene == "patriot" then WinCinema.saluter() else nil
			if cancelled then
				previewing = nil
				if onEnd then
					onEnd()
				end
				return
			end
			stopper = SceneDeaths.play(scene, {
				victim = me.UserId,
				saluter = saluter,
				named = NameUtil.publicName(me),
				wait = false,
				glideBack = true,
				onEnd = function()
					previewing = nil
					if onEnd then
						onEnd()
					end
				end,
			})
		end)
		return true
	end
	local cut = WinCinema.get(name)
	if not cut then
		return false
	end
	local after = if type(cut.after) == "string" and WinCinema.get(cut.after) then cut.after else nil
	local me = Players.LocalPlayer
	local cancelled = false
	local current: (() -> ())? = nil
	local function finished()
		previewing = nil
		if onEnd then
			onEnd()
		end
	end
	-- (a scene that goes on into another: the grave after "A true patriot", someone else at it, the player's name on it)
	local saluter: number? = nil
	if after then
		task.spawn(function()
			saluter = WinCinema.saluter()
		end)
	end
	local grave = cut.kind == "grave"
	previewing = function()
		cancelled = true
		if current then
			current()
		end
	end
	local first = WinCinema.play(name, {
		userId = if grave then WinCinema.saluter() else me.UserId,
		named = if grave then NameUtil.publicName(me) else nil,
		wait = false,
		glideBack = after == nil,
		onEnd = function()
			if not after or cancelled then
				finished()
				return
			end
			current = WinCinema.play(after :: string, {
				userId = saluter,
				named = NameUtil.publicName(me),
				wait = false,
				glideBack = true,
				onEnd = finished,
			})
		end,
	})
	-- (a scene that failed at once has already gone on into the next: keep that one's stopper)
	if current == nil then
		current = first
	end
	return true
end

function WinCinema.previewing(): boolean
	return previewing ~= nil
end

-- Stops the preview playing, if one is (it does not go on into a scene after it).
function WinCinema.stopPreview()
	local stop = previewing
	if stop then
		stop()
	end
end

return WinCinema
