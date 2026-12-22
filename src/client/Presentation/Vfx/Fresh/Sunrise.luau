--!strict
-- New World's own effect (plan 03, 2026-12; it takes the place of the shared aura, the white column of light and the floor
-- circle): a god's sunrise. A gold sun comes up BEHIND him as his arms open, slow rays fan out from it, the notebook's pages
-- rise round him and, as the arms are thrown wide, fly into the sun and burn. He stands as a dark shape against the gold.
--
-- By the clip's seconds (art/scripts/emotes/poses.py):
--   0.2 to 2.3   a low dawn: the sun rises from the floor behind him, small, with a few rays; pages begin to spiral up
--   2.3 to 3.42  the arms rise and open: the sun climbs and swells, the rays lengthen
--   3.42         the arms thrown wide: the sun flares, the rays fan out wide, a gold ring crosses the floor, the pages fly into
--                the sun and burn as paper, his edges are lit gold
--   3.5 to 6     the sun holds and breathes, gold ash drifts down, a pool of gold light lies on the floor in front of him
--   5.6 to 6.5   it all sets: the sun sinks a little and goes out
-- Nothing stands in front of him, so it never covers his face or another player. Seated at a meeting only his lit edges and the
-- ash are shown. In a case the sun is smaller and nearer. Under Reduce motion the sun fades in where it stands, the rays hold
-- still, nothing flares, rings or shakes, and the pages are not shown.

local Beams = require(script.Parent.Parent.Beams)
local Clock = require(script.Parent.Parent.Clock)
local Ease = require(script.Parent.Parent.Ease)
local Emit = require(script.Parent.Parent.Emit)
local Light = require(script.Parent.Parent.Light)
local Palette = require(script.Parent.Parent.Palette)
local Rim = require(script.Parent.Parent.Rim)
local Tex = require(script.Parent.Parent.Tex)
local Scatter = require(script.Parent.Scatter)
local Screen = require(script.Parent.Parent.Screen)
local Shape = require(script.Parent.Parent.Shape)
local Motion = require(script.Parent.Parent.Parent.Parent.UI.Core.Motion)

local Sunrise = {}

export type Options = {
	own: boolean, -- this player's own body (the shake is for their screen only)
	seated: boolean, -- at a meeting: no sun, no pages
	inCase: boolean, -- in a case: a smaller sun, nearer
}

-- (deep: the cutscene's and the lobby's grades turn a pale gold to olive and white)
local GOLD = Color3.fromRGB(255, 160, 36)
local GOLD_HOT = Color3.fromRGB(255, 216, 116)
local GOLD_DEEP = Color3.fromRGB(255, 104, 8)
local DARK = Color3.fromRGB(26, 12, 4)
local RAYS = 11

function Sunrise.play(character: Model, options: Options): () -> ()
	local root = character:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return function() end
	end
	local calm = Motion.isReduced()
	local ramp = Palette.emote("newWorld") :: Palette.Ramp
	local gone = false
	local waits: { () -> () } = {}
	local stops: { () -> () } = {}
	local made: { Instance } = {}

	local function at(seconds: number, fn: () -> ())
		table.insert(
			waits,
			Clock.after(seconds, function()
				if not gone and root.Parent then
					fn()
				end
			end)
		)
	end

	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character, workspace.CurrentCamera :: Instance }
	local hit = workspace:Raycast(root.Position + Vector3.new(0, 1, 0), Vector3.new(0, -12, 0), params)
	local floor = if hit then hit.Position else root.Position - Vector3.new(0, 3, 0)
	local look = root.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	flat = if flat.Magnitude > 0.01 then flat.Unit else Vector3.new(0, 0, -1)
	local base = CFrame.lookAt(floor, floor + flat) -- (forward is -Z: behind him is +Z)
	local small = if options.inCase then 0.65 else 1
	local distance = (if options.inCase then 6 else 9) -- studs behind him

	-- His lit edges as the arms are thrown wide (gold), whatever the place.
	-- (seated there is no sun to stand against, so only the edges; standing, he goes dark against it with a gold edge)
	if options.seated then
		at(3.42, function()
			if not calm then
				table.insert(stops, Rim.glow(character, GOLD, 2.6, { fill = 0.06, fadeIn = 0.2, fadeOut = 0.8 }))
			end
		end)
	else
		local shade = Instance.new("Highlight")
		shade.Name = "DGVfxShade"
		shade.FillColor = DARK
		shade.OutlineColor = GOLD
		shade.FillTransparency = 1
		shade.OutlineTransparency = 1
		shade.DepthMode = Enum.HighlightDepthMode.Occluded
		shade:SetAttribute("DGEmote", true)
		shade.Adornee = character
		shade.Parent = character
		table.insert(made, shade)
		local function dark(from: number, to: number, seconds: number)
			Clock.tween(seconds, Ease.inOutSine, function(u)
				if shade.Parent then
					local k = from + (to - from) * u
					shade.FillTransparency = 1 - 0.72 * k
					shade.OutlineTransparency = 1 - 0.9 * k
				end
			end)
		end
		at(0.7, function()
			dark(0, 0.45, 1.4)
		end)
		at(2.9, function()
			dark(0.45, 1, 0.5)
		end)
		at(5.6, function()
			dark(1, 0, 0.8)
		end)
		table.insert(stops, function()
			dark((1 - shade.FillTransparency) / 0.72, 0, 0.3)
		end)
	end

	-- Gold ash drifting down round him from the flare on (a held point over his head), all the way to the end.
	local ash = Emit.point(base * CFrame.new(0, 7, 0), Vector3.new(5, 0.1, 5))
	table.insert(made, ash)
	at(3.3, function()
		local _, stop = Emit.hold(ash, {
			tex = "VfxAshFlakes",
			ramp = ramp,
			size = { { 0, 0.5 }, { 1, 0.3 } },
			alpha = { { 0, 1 }, { 0.15, 0.15 }, { 0.8, 0.3 }, { 1, 1 } },
			life = { 2.4, 3.4 },
			rate = 9,
			speed = { 1.5, 3 },
			dir = Enum.NormalId.Bottom,
			spread = 12,
			shape = Enum.ParticleEmitterShape.Box,
			bright = 1.5,
		})
		table.insert(stops, stop)
		at(2.4, stop)
	end)

	if options.seated then
		return function()
			if gone then
				return
			end
			gone = true
			for _, cancel in ipairs(waits) do
				cancel()
			end
			for _, stop in ipairs(stops) do
				stop()
			end
			Clock.after(0.5, function()
				for _, instance in ipairs(made) do
					instance:Destroy()
				end
			end)
		end
	end

	-- The sun: a round disc in two soft glows, a sign that faces whoever looks, hung in the air behind him. (It was two balls:
	-- the big one was wide enough to swallow him, and both showed their flat facets.) -----------------------------
	local hang = Emit.point(base * CFrame.new(0, 3, distance))
	table.insert(made, hang)
	local sun = Instance.new("BillboardGui")
	sun.Name = "DGVfxSun"
	sun.Adornee = hang
	sun.AlwaysOnTop = false
	sun.LightInfluence = 0
	sun.Brightness = 1.6
	sun.MaxDistance = 300
	sun.Size = UDim2.fromScale(1, 1)
	sun:SetAttribute("DGEmote", true)
	sun.Parent = hang
	table.insert(made, sun)
	local function glow(across: number, colour: Color3): ImageLabel
		local image = Instance.new("ImageLabel")
		image.BackgroundTransparency = 1
		image.Image = Tex.id("VfxGlow")
		image.ImageColor3 = colour
		image.ImageTransparency = 1
		image.AnchorPoint = Vector2.new(0.5, 0.5)
		image.Position = UDim2.fromScale(0.5, 0.5)
		image.Size = UDim2.fromScale(across, across)
		image.Parent = sun
		return image
	end
	local halo = glow(1, GOLD_DEEP)
	local bloom = glow(0.62, GOLD)
	local disc = Instance.new("Frame")
	disc.BorderSizePixel = 0
	disc.BackgroundColor3 = Color3.new(1, 1, 1)
	disc.BackgroundTransparency = 1
	disc.AnchorPoint = Vector2.new(0.5, 0.5)
	disc.Position = UDim2.fromScale(0.5, 0.5)
	disc.Size = UDim2.fromScale(0.3, 0.3)
	disc.ZIndex = 2
	disc.Parent = sun
	local round = Instance.new("UICorner")
	round.CornerRadius = UDim.new(1, 0)
	round.Parent = disc
	local warm = Instance.new("UIGradient")
	warm.Rotation = 90
	warm.Color = ColorSequence.new(GOLD_HOT, GOLD)
	warm.Parent = disc
	local rise = 0 -- 0 hidden at the floor, 1 high behind his head
	local swell = 0 -- 0 small, 1 full size
	local flare = 0 -- the flash at the throw (1 at the hit, then back to 0)
	local appear = 0 -- 0 invisible, 1 solid
	local function centre(): Vector3
		local height = -0.5 + (if calm then 1 else rise) * (if options.inCase then 5.2 else 6.6)
		return (base * CFrame.new(0, 3 + height, distance)).Position
	end
	local fan = 0 -- how far the rays are spread (0 narrow, 1 wide)
	local turn = 0 -- the rays' slow turn (radians)

	-- the rays: long thin beams from the sun, spread in the plane facing him, widening outward and fading at the far end
	local rays: { { beam: Beam, from: Attachment, to: Attachment, angle: number, length: number } } = {}
	for k = 1, RAYS do
		local holder = Emit.point(CFrame.new(), Vector3.new(0.05, 0.05, 0.05))
		table.insert(made, holder)
		local a0 = Instance.new("Attachment")
		a0.Parent = holder
		local a1 = Instance.new("Attachment")
		a1.Parent = holder
		local beam = Beams.make(a0, a1, {
			tex = "VfxColumn",
			color = if k % 2 == 0 then GOLD else GOLD_HOT,
			width = 0.4,
			width1 = 3.6,
			bright = 1.6,
			light = 1,
			alpha = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0.35),
				NumberSequenceKeypoint.new(0.7, 0.7),
				NumberSequenceKeypoint.new(1, 1),
			}),
			z = -1,
		}, holder)
		beam.Enabled = false
		table.insert(rays, {
			beam = beam,
			from = a0,
			to = a1,
			angle = (k - 1) / (RAYS - 1) * math.pi - math.pi / 2, -- (a half circle: up and to both sides, none into the floor)
			length = 14 + 6 * ((k * 7) % 5) / 4,
		})
	end

	local lamp: PointLight? = nil
	local glowPoint = Emit.point(base * CFrame.new(0, 5, distance))
	table.insert(made, glowPoint)
	local light, release = Light.hold(glowPoint, GOLD, 30 * small, 2.2, 1.2)
	lamp = light
	table.insert(stops, function()
		release(0.5)
	end)

	table.insert(
		stops,
		Clock.every(function()
			if gone or not root.Parent then
				return false
			end
			local c = centre()
			local size = (5 + 5 * swell + 2 * flare) * small
			hang.Position = c
			sun.Size = UDim2.fromScale(size / 0.3, size / 0.3)
			disc.BackgroundTransparency = 1 - appear
			bloom.ImageTransparency = 1 - 0.95 * appear
			halo.ImageTransparency = 1 - (0.7 + 0.2 * flare) * appear
			if lamp then
				glowPoint.Position = c
			end
			for _, ray in ipairs(rays) do
				local spread = ray.angle * (0.35 + 0.65 * fan)
				local a = spread + turn
				-- (in the plane across his back: x to his right, y up)
				local dir = base:VectorToWorldSpace(Vector3.new(math.sin(a), math.cos(a), 0))
				ray.from.WorldPosition = c
				ray.to.WorldPosition = c + dir * ray.length * small * (0.5 + 0.5 * math.min(1, appear + flare))
				ray.beam.Enabled = appear > 0.02
				ray.beam.Brightness = 1.2 + 1.2 * appear + 1.4 * flare
			end
			return true
		end)
	)

	-- It comes up (a low dawn), climbs and swells with the arms, flares at the throw, breathes, sets ------------------
	at(0.2, function()
		Clock.tween(2.1, Ease.outQuad, function(u)
			appear = u
			rise = 0.18 * u
			swell = 0
			fan = 0.2 * u
		end)
	end)
	at(2.3, function()
		Clock.tween(1.12, Ease.inOutSine, function(u)
			rise = 0.18 + 0.52 * u
			swell = 0.55 * u
			fan = 0.2 + 0.3 * u
		end)
	end)
	at(3.42, function()
		if lamp then
			lamp.Brightness = 4
			Clock.tween(1.4, Ease.outQuad, function(u)
				lamp.Brightness = 4 - 1.6 * u
			end)
		end
		Clock.tween(0.5, Ease.outQuad, function(u)
			rise = 0.7 + 0.3 * u
			swell = 0.55 + 0.45 * u
			fan = 0.5 + 0.5 * u
			flare = if calm then 0 else math.sin(u * math.pi * 0.5)
		end, function()
			Clock.tween(1.2, Ease.inOutSine, function(u)
				flare = if calm then 0 else 1 - u
			end)
		end)
		if calm then
			return
		end
		-- a gold ring across the floor and a star in the sun's heart, and the ray fan turning slowly from then on
		Beams.wave(base * CFrame.new(0, 0.12, 0), 1, 16 * small, 0.7, {
			tex = "VfxRingBand",
			color = GOLD,
			width = 1.8,
			light = 1,
			bright = 1.5,
		})
		Emit.burst(centre(), {
			tex = "VfxGlint",
			ramp = { GOLD_HOT, GOLD, GOLD_DEEP },
			size = { { 0, 2 }, { 0.25, 16 * small }, { 1, 12 * small } },
			alpha = { { 0, 0 }, { 0.5, 0.15 }, { 1, 1 } },
			life = 0.9,
			rot = { 0, 10 },
			bright = 2,
			z = 4,
		}, 1)
		table.insert(
			stops,
			Clock.every(function(dt)
				turn += dt * 0.05
				return not gone
			end)
		)
		if options.own then
			Screen.shake(0.6, 0.3)
		end
	end)
	at(5.6, function()
		Clock.tween(0.9, Ease.inQuad, function(u)
			appear = 1 - u
			rise = 1 - 0.25 * u
			if lamp then
				lamp.Brightness = 2.4 * (1 - u)
			end
		end)
	end)

	-- A pool of gold light on the floor in front of him, cast from the sun (additive: the lobby's grey does not drain it)
	if not calm then
		local pool = Emit.point(base * CFrame.new(0, 0.16, -2.5 * small), Vector3.new(5 * small, 0.1, 5 * small))
		table.insert(made, pool)
		at(2.6, function()
			local _, stop = Emit.hold(pool, {
				tex = "VfxMist",
				ramp = { GOLD_HOT, GOLD, GOLD_DEEP },
				size = { { 0, 3.4 * small }, { 1, 4.4 * small } },
				alpha = { { 0, 1 }, { 0.2, 0.45 }, { 0.8, 0.5 }, { 1, 1 } },
				life = { 2.6, 3.4 },
				rate = 5,
				speed = 0.001,
				face = "flat",
				shape = Enum.ParticleEmitterShape.Box,
				light = 1,
				bright = 1.6,
			})
			table.insert(stops, stop)
			at(3, stop)
		end)
	end

	-- The pages of the notebook spiral up round him, then fly into the sun at the throw and burn there --------------
	if not calm then
		local pages = {}
		for k = 1, 7 do
			local page = Shape.part("page", "VfxPage")
			page.Anchored = true
			page.CanCollide = false
			page.CanQuery = false
			page.CanTouch = false
			page.CastShadow = false
			page.Material = Enum.Material.SmoothPlastic
			page.Size = page.Size * 1.15
			page.Transparency = 1
			page.Parent = Emit.folder()
			table.insert(made, page)
			table.insert(
				pages,
				{ part = page, phase = k / 7 * math.pi * 2, radius = 3.1 + (k % 3) * 0.55, lift = (k - 1) / 7 }
			)
		end
		local began = Clock.now()
		local sent = false
		table.insert(
			stops,
			Clock.every(function(_, now)
				if gone or not root.Parent then
					return false
				end
				local t = now - began
				local middle = Vector3.new(root.Position.X, floor.Y, root.Position.Z)
				for _, p in ipairs(pages) do
					if not p.flying then
						local a = p.phase + t * 1.1
						local y = 0.6 + ((p.lift + t / 3.4) % 1) * 6.2
						local pos = middle + Vector3.new(math.cos(a) * p.radius, y, math.sin(a) * p.radius)
						local face = CFrame.lookAt(pos, Vector3.new(middle.X, pos.Y, middle.Z))
						p.part.CFrame = face
							* CFrame.Angles(math.sin(t * 3 + p.phase) * 0.35, 0, math.sin(t * 2.3 + p.phase) * 0.25)
						p.part.Transparency = math.max(0.05, 1 - t / 0.8)
					end
				end
				return true
			end)
		)
		at(3.42, function()
			if sent then
				return
			end
			sent = true
			local sun = centre()
			for _, p in ipairs(pages) do
				p.flying = true
				local from = p.part.Position
				local control = (from + sun) / 2 + Vector3.new(0, 3, 0)
				Clock.tween(0.9 + 0.05 * (p.lift * 7 % 3), Ease.inCubic, function(u)
					local a = from:Lerp(control, u)
					local b = control:Lerp(sun, u)
					local pos = a:Lerp(b, u)
					p.part.CFrame = CFrame.new(pos) * CFrame.Angles(u * 5, u * 7, 0)
					p.part.Transparency = 0.05 + 0.95 * u * u
				end, function()
					p.part:Destroy()
				end)
			end
			-- the burn: one scatter of burning paper at the sun as they arrive
			Clock.after(0.9, function()
				if not gone then
					Scatter.scatter(
						CFrame.new(sun),
						{ kind = "paper", ramp = ramp, scale = 1.4 * small, count = 14, flash = false, lead = 0.1 }
					)
				end
			end)
		end)
	end

	return function()
		if gone then
			return
		end
		gone = true
		for _, cancel in ipairs(waits) do
			cancel()
		end
		for _, stop in ipairs(stops) do
			stop()
		end
		for _, ray in ipairs(rays) do
			ray.beam.Enabled = false
		end
		-- (the sun and halo fade out; what is already in the air lives out its life; then everything goes)
		local was = appear
		Clock.tween(0.4, Ease.outQuad, function(u)
			local k = was * (1 - u)
			disc.BackgroundTransparency = 1 - k
			bloom.ImageTransparency = 1 - 0.95 * k
			halo.ImageTransparency = 1 - 0.7 * k
		end)
		Clock.after(0.8, function()
			for _, instance in ipairs(made) do
				instance:Destroy()
			end
		end)
	end
end

return Sunrise
