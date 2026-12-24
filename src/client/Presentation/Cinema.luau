-- Building blocks for cutscenes, all local to this client: letterbox bars, Aktura title cards that cut in
-- with a videotape glitch, captions, dips to black, colour grades, flashes, vignettes, depth of field,
-- spotlights mounted under the ceiling, outlines, and a hold-to-skip button. Every helper returns (or
-- cleans up) what it made. Camera positions come from ShotSolver.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Create = require(Shared:WaitForChild("Create"))
local Terms = require(Shared:WaitForChild("Terms"))

local Kit = require(script.Parent.Parent.UI.Kit)
local Glitch = require(script.Parent.Parent.UI.Core.Glitch)
local Motion = require(script.Parent.Parent.UI.Core.Motion)
local Screens = require(script.Parent.Parent.UI.Screens)
local UiSound = require(script.Parent.Parent.UI.Core.UiSound)
local Characters = require(script.Parent.Parent.Characters)
local CameraDirector = require(script.Parent.CameraDirector)
local Lens = require(script.Parent.Lens)
local ShotSolver = require(script.Parent.ShotSolver)

local C = Kit.color
local T = Kit.Tokens

local Cinema = {}

local topBar: Frame
local bottomBar: Frame
local letterboxCount = 0

local function now(): number
	return workspace:GetServerTimeNow()
end

-- Waits until the given server time (does nothing if it has passed).
function Cinema.waitUntil(serverTime: number)
	local left = serverTime - now()
	if left > 0 then
		task.wait(left)
	end
end

-- The character of a player by user id, if it is in the world.
function Cinema.character(userId: number?): Model?
	if not userId then
		return nil
	end
	local character = Characters.byUserId(userId)
	if character and character.Parent and character:FindFirstChild("HumanoidRootPart") then
		return character
	end
	return nil
end

-- Letterbox ------------------------------------------------------------------------------------

function Cinema.letterbox(on: boolean)
	letterboxCount = math.max(0, letterboxCount + (if on then 1 else -1))
	local show = letterboxCount > 0
	local height = if show then 0.11 else 0
	Motion.tween(topBar, { Size = UDim2.new(1, 0, height, 0) }, 0.4)
	Motion.tween(bottomBar, { Size = UDim2.new(1, 0, height, 0) }, 0.4)
	-- (and the film camera's lens while the frame is up: Presentation/Lens)
	Lens.set(show)
	-- The HUD (the identity card, the action chips, the list) goes while the frame is up: it sat over the line
	-- typed in the bottom bar (World/PlayerDisplay keeps the player's own HUD setting under this).
	Screens.hud:SetAttribute("Cinematic", show)
end

-- Title cards -----------------------------------------------------------------------------------

export type CardOptions = {
	title: string,
	subtitle: string?,
	kicker: string?, -- a small line above the title
	color: Color3?, -- the bar behind the title (black by default; red for danger)
	textColor: Color3?,
	y: number?, -- vertical position, 0..1 (0.72 by default)
	typewriter: boolean?, -- cut the title in letter by letter after the glitch
	hand: boolean?, -- the title is a player's name: in the handwriting, as the username is written
}

local function fadeAway(group: CanvasGroup)
	local tween = Motion.fade(group, false, 0.3)
	if tween then
		tween.Completed:Once(function()
			group:Destroy()
		end)
	else
		group:Destroy()
	end
end

-- The title in Aktura on a bar that glitches in, the subtitle cut in beneath it. Returns a function that
-- hides it.
function Cinema.card(options: CardOptions): () -> ()
	local group = Instance.new("CanvasGroup")
	group.Name = "Card"
	group.BackgroundTransparency = 1
	group.AnchorPoint = Vector2.new(0.5, 0.5)
	group.Position = UDim2.fromScale(0.5, options.y or 0.72)
	group.Size = UDim2.new(1, 0, 0, 200)
	group.Parent = Screens.cinematic
	local column = Kit.frame({ Parent = group })
	local list = Kit.list(column, T.space.xs, false, Enum.HorizontalAlignment.Center)
	list.VerticalAlignment = Enum.VerticalAlignment.Center
	if options.kicker then
		Kit.label({
			Text = string.upper(options.kicker),
			font = "label",
			size = "small",
			color = C.dim,
			TextXAlignment = Enum.TextXAlignment.Center,
			TextWrapped = false,
			AutomaticSize = Enum.AutomaticSize.XY,
			Size = UDim2.fromOffset(0, 0),
			LayoutOrder = 1,
			Parent = column,
		})
	end
	local banner, title = Kit.banner({
		text = if options.hand then options.title else Kit.mixedCase(options.title),
		face = if options.hand then "Semi" else "Title",
		size = if Kit.Layout.isPhone() then T.size.heading else T.size.display,
		tone = options.color or C.g0,
		ink = options.textColor or C.white,
		LayoutOrder = 2,
		Parent = column,
	})
	banner.Rotation = -2
	local subtitle: any = nil
	if options.subtitle and options.subtitle ~= "" then
		subtitle = Kit.text({
			face = "Semi",
			text = options.subtitle,
			size = 28,
			color = C.bone,
			align = "center",
			maxWidth = 900,
			LayoutOrder = 3,
			Parent = column,
		})
	end
	local glitch = Glitch.attach(group, { loop = false })
	UiSound.play("slam")
	if options.typewriter then
		title:write(0.9)
		if subtitle then
			task.delay(0.6, function()
				subtitle:write(0.8)
			end)
		end
	elseif subtitle then
		subtitle:write(0.5)
	end
	local closed = false
	return function()
		if closed then
			return
		end
		closed = true
		glitch:destroy()
		fadeAway(group)
	end
end

-- A line of dialogue at the bottom of the screen, for `seconds`. Returns a function that removes it early.
function Cinema.subtitle(text: string, seconds: number?): () -> ()
	local group = Instance.new("CanvasGroup")
	group.Name = "Subtitle"
	group.BackgroundTransparency = 1
	group.AnchorPoint = Vector2.new(0.5, 1)
	group.Position = UDim2.new(0.5, 0, 0.87, 0)
	group.Size = UDim2.new(0.8, 0, 0, 60)
	group.Parent = Screens.cinematic
	Kit.label({
		Text = text,
		font = "label",
		size = "lead",
		color = C.white,
		TextXAlignment = Enum.TextXAlignment.Center,
		TextStrokeTransparency = 0.4,
		TextWrapped = true,
		Size = UDim2.fromScale(1, 1),
		Parent = group,
	})
	Motion.fade(group, true, 0.2)
	local closed = false
	local function close()
		if not closed then
			closed = true
			fadeAway(group)
		end
	end
	if seconds then
		task.delay(seconds, close)
	end
	return close
end

-- A spoken line (a shot's "line" event), typed in the bottom letterbox bar word by word as it is said: white serif
-- (Melodrama) words, a shouted one red, bigger and shaking for a moment. words: { text, seconds from the line's start,
-- 1 when shouted }; `stretch` scales those times (a voiced cutscene slowed to its clip); the line fades after `seconds`.
-- {placeholders} in a word are the game's names (Shared/Terms). Returns a function that removes it early.
function Cinema.line(words: { { any } }, seconds: number, stretch: number?): () -> ()
	local k = stretch or 1
	local phone = Kit.Layout.isPhone()
	local group = Instance.new("CanvasGroup")
	group.Name = "Line"
	group.BackgroundTransparency = 1
	group.AnchorPoint = Vector2.new(0.5, 0.5)
	group.Position = UDim2.fromScale(0.5, 0.945)
	group.Size = UDim2.fromScale(0.86, 0)
	group.AutomaticSize = Enum.AutomaticSize.Y
	group.Parent = Screens.cinematic
	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.Wraps = true
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.VerticalAlignment = Enum.VerticalAlignment.Bottom
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Padding = UDim.new(0, if phone then 7 else 11)
	layout.Parent = group
	local size, shoutSize = if phone then 24 else 34, if phone then 30 else 44
	local closed = false
	for index, word in ipairs(words) do
		local text = Terms.f(tostring(word[1] or ""))
		local at = (tonumber(word[2]) or 0) * k
		local shout = word[3] == 1
		task.delay(at, function()
			if closed then
				return
			end
			local glyphs = Kit.text({
				face = "Semi",
				text = text,
				size = if shout then shoutSize else size,
				color = if shout then C.danger else C.white,
				LayoutOrder = index,
				Parent = group,
			})
			glyphs:write(math.clamp(0.04 * #text, 0.08, 0.3))
			if shout and not Motion.isReduced() then
				-- a small shake as it lands, settling in a third of a second
				local frame = glyphs.frame
				task.spawn(function()
					for step = 1, 8 do
						if closed or not frame.Parent then
							return
						end
						local fade = 1 - step / 8
						frame.Position = UDim2.fromOffset(math.random(-3, 3) * fade, math.random(-2, 2) * fade)
						task.wait(0.04)
					end
					frame.Position = UDim2.new()
				end)
			end
		end)
	end
	local function close()
		if not closed then
			closed = true
			fadeAway(group)
		end
	end
	task.delay(seconds * k, close)
	return close
end
export type CaptionLine = { text: string, color: Color3?, size: any?, font: string?, head: boolean? }

-- A caption over a cutscene, low on the left, above the letterbox: a small kicker ("YOU ARE") and its
-- lines (a line with head = true is written out in the heading face, `size` in pixels). Fades in;
-- fades out on close() or after `seconds`.
function Cinema.caption(kicker: string, lines: { CaptionLine }, seconds: number?): () -> ()
	local group = Instance.new("CanvasGroup")
	group.Name = "Caption"
	group.BackgroundTransparency = 1
	group.AnchorPoint = Vector2.new(0, 1)
	group.Position = UDim2.new(0.06, 0, 0.84, 0)
	group.Size = UDim2.new(0.5, 0, 0, 0)
	group.AutomaticSize = Enum.AutomaticSize.Y
	group.Parent = Screens.cinematic
	Kit.list(group, T.space.xs)
	Kit.label({
		Text = kicker,
		font = "label",
		size = "micro",
		color = C.dim,
		TextStrokeTransparency = 0.6,
		LayoutOrder = 0,
		Parent = group,
	})
	for index, line in ipairs(lines) do
		if line.head then
			local text = Kit.text({
				face = "Head",
				text = line.text,
				size = if type(line.size) == "number" then line.size else T.size.heading + 6,
				color = line.color or C.bone,
				LayoutOrder = index,
				Parent = group,
			})
			text:write(0.6)
		else
			Kit.label({
				Text = line.text,
				font = line.font or "body",
				size = line.size or "small",
				color = line.color or C.white,
				TextStrokeTransparency = 0.5,
				LayoutOrder = index,
				Parent = group,
			})
		end
	end
	Motion.fade(group, true, 0.25)
	local closed = false
	local function close()
		if not closed then
			closed = true
			fadeAway(group)
		end
	end
	if seconds then
		task.delay(seconds, close)
	end
	return close
end

-- A longer black: fades to black over `cover` seconds, shows what `during` puts up (a card, under
-- the black's own layer so it shows on it; it returns its closer) for `hold` seconds, then closes it
-- and fades back over `uncover`. Returns when the screen is clear again.
function Cinema.blackout(cover: number, hold: number, uncover: number, during: (() -> (() -> ())?)?)
	local frame = Kit.Base.make("Frame", {
		Name = "Blackout",
		BackgroundColor3 = C.void,
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1),
		ZIndex = 0,
		Parent = Screens.cinematic,
	})
	local tween = Motion.tween(frame, { BackgroundTransparency = 0 }, cover)
	if tween then
		tween.Completed:Wait()
	end
	frame.BackgroundTransparency = 0
	local close = if during then during() else nil
	task.wait(hold)
	if close then
		close()
	end
	local out = Motion.tween(frame, { BackgroundTransparency = 1 }, uncover)
	if out then
		out.Completed:Wait()
	end
	frame:Destroy()
end

-- A quick dip to black between two shots: covers, calls `during`, uncovers.
function Cinema.dip(seconds: number?, during: (() -> ())?)
	local half = (seconds or 0.3) / 2
	local frame = Kit.Base.make("Frame", {
		Name = "Dip",
		BackgroundColor3 = C.void,
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1),
		ZIndex = 5,
		Parent = Screens.cinematic,
	})
	local tween = Motion.tween(frame, { BackgroundTransparency = 0 }, half)
	if tween then
		tween.Completed:Wait()
	end
	if during then
		during()
	end
	local out = Motion.tween(frame, { BackgroundTransparency = 1 }, half)
	if out then
		out.Completed:Once(function()
			frame:Destroy()
		end)
	else
		frame:Destroy()
	end
end

-- Screen effects ----------------------------------------------------------------------------------

-- A colour grade on this screen only. Returns a function that fades it out and removes it.
function Cinema.tint(props: { [string]: any }, fadeIn: number?): () -> ()
	local camera = workspace.CurrentCamera
	local effect = Create("ColorCorrectionEffect", { Name = "CinemaTint", Parent = camera })
	Motion.tween(effect, table.clone(props), fadeIn or 0.4)
	return function()
		local tween =
			Motion.tween(effect, { Saturation = 0, Contrast = 0, TintColor = Color3.new(1, 1, 1), Brightness = 0 }, 0.5)
		if tween then
			tween.Completed:Once(function()
				effect:Destroy()
			end)
		else
			effect:Destroy()
		end
	end
end

-- Softens everything but the subject (depth of field). Returns a remover.
function Cinema.focus(distance: number, radius: number?): () -> ()
	local effect = Create("DepthOfFieldEffect", {
		Name = "CinemaFocus",
		FarIntensity = 0,
		NearIntensity = 0,
		FocusDistance = distance,
		InFocusRadius = radius or 6,
		Parent = workspace.CurrentCamera,
	})
	Motion.tween(effect, { FarIntensity = 0.18, NearIntensity = 0.08 }, 0.4)
	return function()
		effect:Destroy()
	end
end

-- A full-screen colour flash that fades out.
function Cinema.flash(color: Color3, strength: number?, seconds: number?)
	if Motion.flashesOff() then
		return
	end
	local frame = Kit.Base.make("Frame", {
		BackgroundTransparency = 1 - (strength or 0.6),
		BackgroundColor3 = color,
		BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1),
		ZIndex = 4,
		Parent = Screens.cinematic,
	})
	local tween = Motion.tween(frame, { BackgroundTransparency = 1 }, seconds or 0.5)
	if tween then
		tween.Completed:Once(function()
			frame:Destroy()
		end)
	else
		frame:Destroy()
	end
end

-- A dramatic still: for a beat the picture goes to a hard, high-contrast monochrome in `color` (the
-- anime's red-and-black freeze), then eases back. Lands on a triumph (a bite, a checkmate).
function Cinema.still(color: Color3, seconds: number?)
	if Motion.flashesOff() then
		return
	end
	local life = seconds or 0.3
	local effect = Create("ColorCorrectionEffect", {
		Name = "CinemaStill",
		Saturation = -1,
		Contrast = 0.9,
		Brightness = -0.04,
		TintColor = color,
		Parent = workspace.CurrentCamera,
	})
	task.delay(life * 0.55, function()
		local tween = Motion.tween(
			effect,
			{ Saturation = 0, Contrast = 0, Brightness = 0, TintColor = Color3.new(1, 1, 1) },
			life * 0.45
		)
		if tween then
			tween.Completed:Once(function()
				effect:Destroy()
			end)
		else
			effect:Destroy()
		end
	end)
end

-- The anime's heart-attack beat: over a frozen black-and-white frame, `model` flashes in `color`. A copy of it is
-- drawn over the picture from this camera (on a full-screen layer of its own, under the letterbox's bars), so it
-- keeps its colour while the world below has lost its own. With `strength` 1 it flashes solid and fades over
-- `seconds`, and a second copy swells out from him as it fades (the beat's shockwave); a weaker beat is fainter.
function Cinema.blink(model: Model, color: Color3, seconds: number?, strength: number?)
	local camera = workspace.CurrentCamera
	local Players = game:GetService("Players")
	local power = strength or 1
	local life = seconds or 0.7
	local gui = Create("ScreenGui", {
		Name = "ShotBlink",
		IgnoreGuiInset = true,
		ScreenInsets = Enum.ScreenInsets.None,
		ResetOnSpawn = false,
		DisplayOrder = 59,
		Parent = Players.LocalPlayer:WaitForChild("PlayerGui"),
	})
	local archivable = model.Archivable
	model.Archivable = true
	-- (where he is on the screen: the swell grows out from there)
	local root = model.PrimaryPart or model:FindFirstChildWhichIsA("BasePart")
	local point = if root then camera:WorldToViewportPoint(root.Position) else camera.ViewportSize / 2
	local view = camera.ViewportSize
	local anchor = Vector2.new(math.clamp(point.X / view.X, 0, 1), math.clamp(point.Y / view.Y, 0, 1))
	local function layer(transparency: number): ViewportFrame
		local frame = Create("ViewportFrame", {
			AnchorPoint = anchor,
			Position = UDim2.fromScale(anchor.X, anchor.Y),
			Size = UDim2.fromScale(1, 1),
			BackgroundTransparency = 1,
			Ambient = Color3.new(0.75, 0.75, 0.75),
			LightColor = Color3.new(1, 1, 1),
			ImageColor3 = color,
			ImageTransparency = transparency,
			Parent = gui,
		}) :: ViewportFrame
		local eye = Create("Camera", { CFrame = camera.CFrame, FieldOfView = camera.FieldOfView, Parent = frame })
		frame.CurrentCamera = eye :: Camera
		local ok, copy = pcall(function()
			return model:Clone()
		end)
		if ok and copy then
			-- (a flat silhouette: every part white and bare, so the frame's red tint makes it one solid red, not his
			-- clothes' colours showing pink through it)
			for _, item in ipairs(copy:GetDescendants()) do
				if
					item:IsA("LuaSourceContainer")
					or item:IsA("Sound")
					or item:IsA("BillboardGui")
					or item:IsA("Decal")
					or item:IsA("SurfaceAppearance")
					or item:IsA("Shirt")
					or item:IsA("Pants")
					or item:IsA("ShirtGraphic")
				then
					item:Destroy()
				elseif item:IsA("MeshPart") then
					item.TextureID = ""
				elseif item:IsA("SpecialMesh") then
					item.TextureId = ""
				end
				if item:IsA("BasePart") then
					item.Color = Color3.new(1, 1, 1)
					item.Material = Enum.Material.SmoothPlastic
				end
			end
			copy.Parent = frame
		end
		return frame
	end
	local solid = layer(1 - power)
	local swell = layer(1 - 0.75 * power)
	model.Archivable = archivable
	-- the flash: on at once, gone fast; the echo: his red shape pushing out from him, growing and thinning
	local TweenService = game:GetService("TweenService")
	TweenService:Create(swell, TweenInfo.new(life, Enum.EasingStyle.Quart, Enum.EasingDirection.Out), {
		Size = UDim2.fromScale(1.5, 1.5),
	}):Play()
	TweenService:Create(swell, TweenInfo.new(life, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
		ImageTransparency = 1,
	}):Play()
	task.delay(0.08, function()
		TweenService:Create(solid, TweenInfo.new(0.22, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			ImageTransparency = 1,
		}):Play()
	end)
	task.delay(life + 0.05, function()
		gui:Destroy()
	end)
end

-- A hard cut to black (under the cards, so a title can come up on it). Returns a remover (it can fade out).
function Cinema.black(): (number?) -> ()
	local frame = Kit.Base.make("Frame", {
		Name = "CutToBlack",
		BackgroundColor3 = C.void,
		BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1),
		ZIndex = 0,
		Parent = Screens.cinematic,
	})
	return function(seconds: number?)
		local tween = if seconds then Motion.tween(frame, { BackgroundTransparency = 1 }, seconds) else nil
		if tween then
			tween.Completed:Wait()
		end
		frame:Destroy()
	end
end

-- Gives the camera back where it was (`home`) after a scene. Near by it glides there; from a far-off set it cuts to black and
-- comes up at home once the light there is built (CameraDirector.warm): the glide used to fly through the empty sky.
local HOME_FAR, HOME_FRAMES, HOME_SECONDS = 400, 72, 1.6

-- Black from now until the light round the camera is built, then up; `before` runs just before it lifts. (For a scene that
-- gives the camera back by itself from a far-off set: call it as the scene ends. `seconds`: the longest it stays black.)
function Cinema.homeInBlack(before: (() -> ())?, seconds: number?)
	local longest = seconds or HOME_SECONDS
	local uncover = Cinema.black()
	task.spawn(function()
		local from = os.clock()
		for _ = 1, HOME_FRAMES do
			RunService.RenderStepped:Wait()
			if os.clock() - from > longest then
				break
			end
		end
		if before then
			before()
		end
		uncover(0.3)
	end)
end

function Cinema.comeHome(token: number, home: CFrame, fov: number)
	local view = workspace.CurrentCamera
	if not view or (view.CFrame.Position - home.Position).Magnitude < HOME_FAR then
		CameraDirector.move(token, home, 0.6, fov, Enum.EasingStyle.Quint)
		task.delay(0.6, function()
			CameraDirector.release(token)
		end)
		return
	end
	CameraDirector.cut(token, home, fov)
	Cinema.homeInBlack(function()
		CameraDirector.release(token)
	end)
end

-- A slash across the screen (the Muerto's DELETE; the owner, 2026-10-28: one line travelling the screen, then "give
-- them some curve, more impact"): a crescent drawn in a blink from edge to edge along the pen's stroke, through
-- `origin` (0..1 of the screen) at `along` degrees (the way the stroke goes), bowed to the side `bend` says (+1 or -1,
-- the way the arm swings), fat in the middle and tapering to nothing at the ends. Its first two frames are an impact
-- frame (a black blade edged in white, the screen washed in `color`); then it burns white-hot in `color`, sparks fly
-- off it, and it thins away.
function Cinema.slash(
	color: Color3,
	strength: number?,
	seconds: number?,
	origin: Vector2?,
	along: number?,
	bend: number?
)
	if Motion.flashesOff() then
		return
	end
	local life = seconds or 0.35
	local s = math.clamp(strength or 0.6, 0, 1)
	local at = origin or Vector2.new(0.5, 0.5)
	local holder = Kit.Base.make("Frame", {
		Name = "Slash",
		BackgroundColor3 = color,
		BackgroundTransparency = 1 - 0.3 * s,
		BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1),
		ZIndex = 4,
		ClipsDescendants = true,
		Parent = Screens.cinematic,
	})
	local view = holder.AbsoluteSize
	local centre = Vector2.new(at.X * view.X, at.Y * view.Y)
	local angle = math.rad(along or -32)
	local dir = Vector2.new(math.cos(angle), math.sin(angle))
	local normal = Vector2.new(-dir.Y, dir.X) * (if (bend or 1) >= 0 then 1 else -1)
	local span = view.Magnitude * 1.15 -- (from edge to edge wherever it crosses)
	local bow = span * 0.16
	local thick = view.Y * (0.022 + 0.03 * s)
	-- the arc: through the centre at its middle, its ends bowed back (a quadratic curve)
	local function point(u: number): Vector2
		return centre + dir * ((u - 0.5) * span) + normal * (bow * (4 * u * (1 - u) - 1))
	end
	-- three layers, each drawn solid and faded as a whole (a CanvasGroup), so where the arc's pieces overlap they
	-- never stack into stripes: a wide haze, the glow, and the blade on them; each piece a capsule, so they join
	-- smoothly round the curve
	local layers = {}
	for n, spec in ipairs({ { 3.8, 0.22 }, { 2.2, 0.55 }, { 1, 1 } }) do
		layers[n] = {
			scale = spec[1],
			alpha = spec[2],
			group = Kit.Base.make("CanvasGroup", {
				BackgroundTransparency = 1,
				Size = UDim2.fromScale(1, 1),
				GroupTransparency = 1,
				ZIndex = 5 + n,
				Parent = holder,
			}) :: CanvasGroup,
		}
	end
	local count = 48
	local pieces = {}
	for k = 0, count - 1 do
		local u0, u1 = k / count, (k + 1) / count
		local a, b = point(u0), point(u1)
		local mid = (a + b) / 2
		local d = b - a
		local width = math.max(1, thick * math.sin(math.pi * (u0 + u1) / 2) ^ 0.8) -- (the crescent: fat in the middle)
		local piece = { u = u0, width = width, frames = {} }
		for n, layer in ipairs(layers) do
			local w = width * layer.scale
			local frame = Kit.Base.make("Frame", {
				AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.fromOffset(mid.X, mid.Y),
				Size = UDim2.fromOffset(d.Magnitude + w, w), -- (overlapping its neighbours by its round ends)
				Rotation = math.deg(math.atan2(d.Y, d.X)),
				BackgroundColor3 = Color3.new(1, 1, 1),
				BorderSizePixel = 0,
				Visible = false,
				Parent = layer.group,
			})
			Create("UICorner", { CornerRadius = UDim.new(0.5, 0), Parent = frame })
			piece.frames[n] = frame
		end
		piece.length = d.Magnitude
		table.insert(pieces, piece)
	end
	-- sparks off the blade, flung out on its outer side
	local sparks = {}
	for _ = 1, 16 do
		local u = 0.15 + math.random() * 0.7
		local from = point(u)
		local fly = (normal * (0.4 + math.random()) + dir * (math.random() - 0.5))
			* view.Y
			* (0.08 + math.random() * 0.14)
		local size = math.random(3, 7)
		local spark = Kit.Base.make("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromOffset(from.X, from.Y),
			Size = UDim2.fromOffset(size * 2.5, size),
			Rotation = math.deg(math.atan2(fly.Y, fly.X)),
			BackgroundColor3 = color:Lerp(Color3.new(1, 1, 1), math.random() * 0.6),
			BackgroundTransparency = 1,
			BorderSizePixel = 0,
			ZIndex = 9,
			Parent = holder,
		})
		Create("UICorner", { CornerRadius = UDim.new(0.5, 0), Parent = spark })
		table.insert(sparks, { u = u, from = from, fly = fly, frame = spark })
	end
	local travel = math.min(0.09, life * 0.3) -- (the head crosses the screen in this long)
	local impact = 2 / 60 -- (the impact frame)
	local tints = { color, color:Lerp(Color3.new(1, 1, 1), 0.2), color:Lerp(Color3.new(1, 1, 1), 0.88) }
	local start = os.clock()
	local connection: RBXScriptConnection
	connection = RunService.RenderStepped:Connect(function()
		local e = os.clock() - start
		if e >= life or not holder.Parent then
			connection:Disconnect()
			holder:Destroy()
			return
		end
		local head = e / travel
		local fade = if e <= travel then 0 else (e - travel) / (life - travel)
		local inverted = e < impact
		holder.BackgroundColor3 = if inverted then Color3.new(1, 1, 1) else color
		holder.BackgroundTransparency = if inverted then 1 - 0.5 * s else 1 - 0.3 * s * (1 - math.min(1, e / 0.12))
		local thin = 1 - 0.85 * fade -- (it thins away)
		for _, layer in ipairs(layers) do
			layer.group.GroupTransparency = 1 - layer.alpha * (1 - fade) ^ 1.3
		end
		for _, piece in ipairs(pieces) do
			local shown = piece.u <= head
			-- (just behind the head it burns white)
			local hot = math.clamp(1 - (head - piece.u) * 1.5, 0, 1)
			for n, frame in ipairs(piece.frames) do
				frame.Visible = shown
				if shown then
					local w = math.max(1, piece.width * layers[n].scale * thin)
					frame.Size = UDim2.fromOffset(piece.length + w, w)
					frame.BackgroundColor3 = if inverted
						then (if n == 3 then Color3.new(0, 0, 0) else Color3.new(1, 1, 1))
						else tints[n]:Lerp(Color3.new(1, 1, 1), hot * (if n == 3 then 1 else 0.5))
				end
			end
		end
		for _, spark in ipairs(sparks) do
			if spark.u <= head then
				local k = math.clamp((e - spark.u * travel) / (life * 0.8), 0, 1)
				local p = spark.from + spark.fly * (1 - (1 - k) ^ 2)
				spark.frame.Position = UDim2.fromOffset(p.X, p.Y)
				spark.frame.BackgroundTransparency = k
			end
		end
	end)
end

-- A coloured vignette at the edges of the screen. Returns a function that removes it.
function Cinema.vignette(color: Color3?, strength: number?): () -> ()
	local holder = Kit.frame({ Name = "Vignette", Parent = Screens.cinematic })
	local edge = strength or 0.35
	local sides = {
		{ UDim2.fromScale(1, edge), UDim2.fromScale(0, 0), 90 },
		{ UDim2.fromScale(1, edge), UDim2.fromScale(0, 1 - edge), -90 },
		{ UDim2.fromScale(edge, 1), UDim2.fromScale(0, 0), 0 },
		{ UDim2.fromScale(edge, 1), UDim2.fromScale(1 - edge, 0), 180 },
	}
	for _, side in ipairs(sides) do
		local frame = Kit.Base.make("Frame", {
			BackgroundTransparency = 0,
			BackgroundColor3 = color or C.g0,
			BorderSizePixel = 0,
			Size = side[1],
			Position = side[2],
			Parent = holder,
		})
		Create("UIGradient", {
			Rotation = side[3],
			Transparency = NumberSequence.new(0.35, 1),
			Parent = frame,
		})
	end
	return function()
		holder:Destroy()
	end
end

local cctvStart = -math.huge
-- What a hidden security camera sees (the last shot of Diavolo's study): the picture black and white and flat,
-- dark at the corners, scan lines over it, a red REC light blinking and the time ticking in the corner. Returns a
-- remover (safe to call twice). `mild`: less contrast, for a dark building (the Bureau's night watch).
function Cinema.cctv(label: string?, mild: boolean?): () -> ()
	local grade = Create("ColorCorrectionEffect", {
		Name = "CinemaCctv",
		Saturation = -1,
		Contrast = if mild then 0.12 else 0.3,
		Brightness = if mild then 0.05 else 0.03,
		TintColor = Color3.fromRGB(222, 240, 228),
		Parent = workspace.CurrentCamera,
	})
	local closeVignette = Cinema.vignette(Color3.new(0, 0, 0), 0.24)
	local holder = Kit.frame({ Name = "Cctv", Parent = Screens.cinematic })
	for i = 0, 89 do
		Kit.Base.make("Frame", {
			BackgroundColor3 = Color3.new(0, 0, 0),
			BackgroundTransparency = 0.86,
			BorderSizePixel = 0,
			Size = UDim2.new(1, 0, 0, 1),
			Position = UDim2.fromScale(0, i / 90),
			Parent = holder,
		})
	end
	local function text(name: string, position: UDim2, anchor: Vector2, align: Enum.TextXAlignment): TextLabel
		return Create("TextLabel", {
			Name = name,
			AnchorPoint = anchor,
			Position = position,
			Size = UDim2.fromScale(0.3, 0.05),
			BackgroundTransparency = 1,
			Font = Enum.Font.Code,
			TextScaled = true,
			TextColor3 = Color3.fromRGB(235, 235, 235),
			TextStrokeTransparency = 0.5,
			TextXAlignment = align,
			Parent = holder,
		}) :: TextLabel
	end
	local rec = text("Rec", UDim2.fromScale(0.04, 0.14), Vector2.zero, Enum.TextXAlignment.Left)
	rec.Text = "● REC   " .. (label or "CAM 01")
	rec.TextColor3 = Color3.fromRGB(235, 40, 40)
	local clock = text("Clock", UDim2.fromScale(0.96, 0.86), Vector2.new(1, 1), Enum.TextXAlignment.Right)
	local start = os.clock()
	-- (one night, one clock: it runs on from feed to feed)
	if start - cctvStart > 60 then
		cctvStart = start
	end
	local since = cctvStart
	local open = true
	task.spawn(function()
		while open do
			local seconds = 3 * 3600 + 12 * 60 + 7 + (os.clock() - since)
			clock.Text = string.format(
				"%02d:%02d:%02d:%02d",
				math.floor(seconds / 3600) % 24,
				math.floor(seconds / 60) % 60,
				math.floor(seconds) % 60,
				math.floor((seconds % 1) * 30)
			)
			rec.TextTransparency = if math.floor((os.clock() - start) * 2) % 2 == 0 then 0 else 0.7
			task.wait(1 / 30)
		end
	end)
	return function()
		if not open then
			return
		end
		open = false
		grade:Destroy()
		holder:Destroy()
		closeVignette()
	end
end

-- World effects ---------------------------------------------------------------------------------

-- A hard spotlight shining down on a character, hung just under the ceiling (never above the
-- roof, where it would light nothing). Returns a remover.
function Cinema.spotlight(character: Model, color: Color3?, seconds: number?): () -> ()
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return function() end
	end
	local roof = ShotSolver.ceiling(root.Position, 20)
	local height = math.min(14, (roof - root.Position.Y) - 1)
	local rig = Create("Part", {
		Name = "CinemaSpotlight",
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		Transparency = 1,
		Size = Vector3.new(0.2, 0.2, 0.2),
		CFrame = CFrame.lookAt(root.Position + Vector3.new(0, math.max(height, 4), 0), root.Position),
		Parent = workspace.CurrentCamera,
	})
	Create("SpotLight", {
		Face = Enum.NormalId.Front,
		Angle = 50,
		Range = 28,
		Brightness = 7,
		Color = color or Color3.new(1, 1, 1),
		Shadows = true,
		Parent = rig,
	})
	local function remove()
		rig:Destroy()
	end
	if seconds then
		task.delay(seconds, remove)
	end
	return remove
end

-- An outline around a character (or any model). Returns a remover.
function Cinema.outline(model: Instance, color: Color3, seconds: number?): () -> ()
	local highlight = Create("Highlight", {
		Adornee = model,
		FillColor = color,
		FillTransparency = 0.8,
		OutlineColor = color,
		OutlineTransparency = 0,
		DepthMode = Enum.HighlightDepthMode.Occluded,
		Parent = workspace.CurrentCamera,
	})
	local function remove()
		highlight:Destroy()
	end
	if seconds then
		task.delay(seconds, remove)
	end
	return remove
end

-- A "Skip" button at the bottom right. Returns a remover.
function Cinema.skipButton(onSkip: () -> ()): () -> ()
	local button = Kit.button({
		text = "Skip",
		variant = "ghost",
		size = "s",
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, -24, 1, -24),
		ZIndex = 6,
		Parent = Screens.cinematic,
	}, onSkip)
	return function()
		button:Destroy()
	end
end

function Cinema.init()
	-- (the bars lie under the HUD, over the world: a cutscene's frame never cuts off your name card or the phase's
	-- timer, as it did over them, 2026-10-25; the cutscene's own captions are on the cinematic layer above both)
	topBar = Kit.Base.make("Frame", {
		Name = "LetterboxTop",
		BackgroundColor3 = Color3.new(0, 0, 0),
		BorderSizePixel = 0,
		Size = UDim2.new(1, 0, 0, 0),
		ZIndex = 50,
		Parent = Screens.world,
	})
	bottomBar = Kit.Base.make("Frame", {
		Name = "LetterboxBottom",
		BackgroundColor3 = Color3.new(0, 0, 0),
		BorderSizePixel = 0,
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, 0),
		ZIndex = 50,
		Parent = Screens.world,
	})
end

return Cinema
