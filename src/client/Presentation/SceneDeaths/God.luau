-- A GOD.. IS NOT... AFRAID OF... (art/refs/deaths/god.md; 17 s since 2026-11-12): the victim IS the Devourer of Gods,
-- a colossal armoured cosmic serpent (our own models of its look: GodHead, GodBody, GodTail in Core, props_god.py)
-- coiling through a purple sky of stars. "A GOD DOES NOT FEAR DEATH!" in an old game's chat at the bottom left, then
-- spammed faster and faster while the god falls apart: glowing fractures run from the tail to the head, and each link
-- they pass BREAKS (2026-11-12, the user: "you can barely notice his body crumbling"): a flash, its plates flung off
-- as shards, magenta smoke, the rest of it going to ash, the gap travelling up the body to the head. The head alone
-- shudders with light, flares, and the screen goes white SLOWLY, then fades to black, and in the bottom right, in
-- purple, as Terraria says it: "<Name> has been defeated!" ("Player" when there is no player).
-- (2026-12-24: the break-up was one pink smear with nothing in it to see. Each link is torn off whole now, turns over in
-- the open, and only then bursts; the first ones come one at a time with the camera on them, then faster and faster.)

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local SceneDeaths = require(script.Parent)
local Motion = require(script.Parent.Parent.Parent.UI.Core.Motion)
local Vfx = require(script.Parent.Parent.Vfx)
local ModelLibrary = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ModelLibrary"))

local MAGENTA = Color3.fromRGB(255, 60, 220)
local CYAN = Color3.fromRGB(60, 230, 255)
local CRACK = Color3.fromRGB(255, 240, 255)
local PLATE = Color3.fromRGB(40, 30, 64)
local SEGMENTS = 20
local SCALE = 1.5 -- the serpent's size over the models' own (the head 10 studs wide)
local CRACK_FROM, CRACK_TO = 4.1, 9.0 -- the fractures run from the tail to the head between these
local BREAK_AFTER = 0.5 -- a link is torn off this long after its cracks light
local LOOSE = 0.5 -- and turns over in the open this long before it bursts
local FLARE = 10.4 -- the head flares
local BURST = 11.1 -- and bursts; the white comes up slowly over WHITE_IN, and goes down to black as soon as it is there
local WHITE_FROM, WHITE_IN = 11.0, 1.5
local BLACK_AT, BLACK_IN = 12.55, 1.2
local DEFEATED_AT = 14.0 -- the purple line, on the black
local LENGTH = 17.0
local LAVENDER = Color3.fromRGB(150, 154, 206)
local DEFEATED = Color3.fromRGB(175, 75, 255) -- (Terraria's own purple for a boss's defeat)

-- One link of the serpent: its model (or a stand-in part), the length it takes along the body, its crack parts.
local function link(ctx, key: string, scale: number, standIn: Vector3)
	local model = ModelLibrary.get(key)
	local cracks = {}
	local plates = {}
	if model then
		model:ScaleTo(model:GetScale() * scale)
		for _, p in ipairs(model:GetDescendants()) do
			if p:IsA("BasePart") then
				p.Anchored = true
				p.CanCollide = false
				p.CanQuery = false
				p.CanTouch = false
				if string.find(p.Name, "_Cracks", 1, true) then
					p.Material = Enum.Material.Neon
					p.Color = CRACK
					p.Transparency = 1
					if p:IsA("MeshPart") then
						p.TextureID = ""
					end
					p.CastShadow = false
					table.insert(cracks, p)
				elseif not string.find(p.Name, "_Glow", 1, true) then
					table.insert(plates, p)
				end
			end
		end
		model.Parent = ctx.stage.folder
		local _, size = model:GetBoundingBox()
		return { model = model, length = size.Z, cracks = cracks, plates = plates, pivot = model:GetPivot() }
	end
	local part = ctx:part({ size = standIn * scale, color = PLATE, material = Enum.Material.Metal })
	local m = Instance.new("Model")
	part.Parent = m
	m.PrimaryPart = part
	m.Parent = ctx.stage.folder
	return { model = m, length = standIn.Z * scale, cracks = {}, plates = { part }, pivot = m:GetPivot() }
end

local function build(ctx)
	-- (2026-11-14, the user: "the map being visible in the distance": this scene has no set, only sky, and its wide
	-- cameras saw the maps far below the scenes' common origin. It plays much higher now, so they lie far under every
	-- frame, and its look (LightingPresets.scenes.god) carries a thick purple air that takes anything that far off.)
	ctx.origin = ctx.origin + Vector3.new(0, 5000, 0)
	if not ctx:imported() then
		SceneDeaths.box(ctx, Vector3.new(500, 400, 500), Vector3.new(0, -150, 0), Color3.fromRGB(44, 16, 86))
	end
	SceneDeaths.emit(ctx, Vector3.new(0, 20, 0), Vector3.new(160, 100, 160), {
		tex = "VfxEmber",
		color = Color3.new(1, 1, 1),
		size = { { 0, 0.1 }, { 0.5, 0.35 }, { 1, 0.1 } },
		life = { 4, 7 },
		speed = { 0.1, 0.3 },
		spread = 180,
		bright = 2.6,
		light = 1,
		rate = 120,
	}):Emit(400)
	ctx:light(Vector3.new(0, 30, 20), Color3.fromRGB(230, 200, 255), 120, 1.3)
	ctx:light(Vector3.new(-30, 0, -20), MAGENTA, 90, 1.1)
	ctx:light(Vector3.new(30, 10, -20), CYAN, 90, 1.0)

	-- the serpent: the head, the body's rings tapering to the tail
	local links = {}
	table.insert(links, link(ctx, "GodHead", SCALE, Vector3.new(6.7, 5.8, 9.7)))
	for i = 1, SEGMENTS do
		local s = SCALE * (1 - (i / SEGMENTS) * 0.45)
		table.insert(links, link(ctx, "GodBody", s, Vector3.new(8.2, 6.4, 4.7)))
	end
	table.insert(links, link(ctx, "GodTail", SCALE * 0.55, Vector3.new(4.7, 4.7, 5.5)))

	-- the path: a slow coil through the sky (scene space), the head leading; the serpent walked along it by arc length
	local function path(s: number, t: number): Vector3
		local a = s * 0.07 - t * 0.5
		return Vector3.new(
			math.sin(a) * 40 + math.sin(s * 0.03) * 6,
			16 + math.sin(a * 1.7 + 1) * 10,
			math.cos(a) * 28 - 10
		)
	end
	local STEP = 0.5
	local spot: { [number]: Vector3 } = {} -- where each link is, or was when it was torn off (scene space)
	-- a link torn off: from where, how fast and turning how, since when
	local loose: { [number]: { from: CFrame, speed: Vector3, spin: Vector3, at: number } } = {}
	local frozen: number? = nil -- scene time the coil seized up at (the fractures have reached the head)
	local headFrame = CFrame.new()
	local function place(t: number)
		-- (the coil slows as it cracks, then stops dead)
		local tt = if frozen
			then frozen - math.max(0, frozen - CRACK_FROM) * 0.5
			else t - math.max(0, t - CRACK_FROM) * 0.5
		local s, prev, walked = 0, path(0, tt), 0
		local want = 0 -- the arc distance the next link's middle wants
		local n = 1
		local lastPos = prev
		while n <= #links and s < 200 do
			s += STEP
			local p = path(s, tt)
			local d = (p - prev).Magnitude
			while n <= #links and walked + d >= want do
				local f = (want - walked) / math.max(d, 1e-3)
				local pos = prev:Lerp(p, f)
				local ahead = pos + (prev - p).Unit * 2 -- toward the head
				local cf = CFrame.lookAt(ctx:world(pos), ctx:world(ahead))
				local wiggle = CFrame.Angles(0, 0, math.sin(tt * 2 + n * 0.5) * 0.12)
				local torn = loose[n]
				if torn then
					local k = t - torn.at
					local slow = k * (1 - 0.35 * math.min(k, 1))
					links[n].model:PivotTo(
						(torn.from + torn.speed * slow)
							* CFrame.Angles(torn.spin.X * k, torn.spin.Y * k, torn.spin.Z * k)
					)
				else
					-- (it thrashes as it is taken apart: the end that is left lashes hardest)
					local hurt = math.clamp((t - CRACK_FROM - 0.5) / 2.5, 0, 1) * (n / #links)
					local lash = Vector3.new(0, math.sin(t * 9 - n * 0.7) * 2.2 * hurt, 0)
					links[n].model:PivotTo((cf + lash) * wiggle)
					spot[n] = pos + lash
				end
				if n == 1 then
					headFrame = cf
				end
				local half = links[n].length / 2
				want += half + (if links[n + 1] then links[n + 1].length / 2 else 0) - 0.4 * SCALE
				n += 1
				lastPos = pos
			end
			walked += d
			prev = p
		end
		return lastPos
	end
	ctx:during(0, LENGTH, function(t)
		place(t)
	end)

	-- the chat at the bottom left: the boast, then spammed
	local chat = ctx:layer(3)
	local log = Instance.new("Frame")
	log.BackgroundTransparency = 1
	log.AnchorPoint = Vector2.new(0, 1)
	log.Position = UDim2.fromScale(0.02, 0.86)
	log.Size = UDim2.fromScale(0.6, 0.4)
	log.ClipsDescendants = true
	log.Parent = chat
	local list = Instance.new("UIListLayout")
	list.VerticalAlignment = Enum.VerticalAlignment.Bottom
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Parent = log
	local lines = 0
	local function say(text: string, color: Color3)
		lines += 1
		local l = Instance.new("TextLabel")
		l.BackgroundTransparency = 1
		l.Size = UDim2.new(1, 0, 0, 26)
		l.Font = Enum.Font.Arcade
		l.TextSize = 24
		l.TextColor3 = color
		l.TextStrokeTransparency = 0.1
		l.TextXAlignment = Enum.TextXAlignment.Left
		l.Text = text
		l.LayoutOrder = lines
		l.Parent = log
		if lines > 14 then
			local oldest
			for _, c in ipairs(log:GetChildren()) do
				if c:IsA("TextLabel") and (not oldest or c.LayoutOrder < oldest.LayoutOrder) then
					oldest = c
				end
			end
			if oldest then
				oldest:Destroy()
			end
		end
		return l
	end
	local BOAST = "A GOD DOES NOT FEAR DEATH!"
	ctx:at(0.4, function()
		say(BOAST, CYAN)
	end)
	ctx:at(2.8, function()
		say(BOAST, CYAN)
	end)
	local spam = 4.4
	while spam < BURST - 0.25 do
		local t = spam
		ctx:at(t, function()
			say(BOAST, if math.floor(t * 2) % 4 == 0 then MAGENTA else CYAN)
		end)
		spam += math.max(0.14, 0.5 - (spam - 4.4) * 0.07)
	end
	-- (the last one does not get to its end)
	ctx:at(BURST - 0.05, function()
		say("A GOD DOES NOT FEA", MAGENTA)
	end)

	-- the fractures: each link's cracks light up in turn from the tail to the head, light leaking from the plates
	-- (their colour lifting toward white); a moment later the link BREAKS: a flash, its plates flung off as shards,
	-- magenta smoke, sparks, the rest of it gone to ash. The coil seizes when the cracks reach the head.
	local gone = {}
	local function breakLink(n: number)
		local l = links[n]
		gone[n] = true
		local pos = l.model:GetPivot().Position
		local size = SCALE * (if n == #links then 0.6 else 1 - (n / #links) * 0.45)
		Vfx.Emit.burst(
			pos,
			{
				{
					{
						tex = "VfxChunk",
						color = { { 0, LAVENDER }, { 1, PLATE } },
						size = { { 0, 1.5 * size }, { 0.7, 1.1 * size }, { 1, 0 } },
						life = { 1.4, 2.4 },
						speed = { 9 * size, 20 * size },
						spread = 180,
						accel = Vector3.new(0, -16, 0),
						drag = 0.5,
						rot = { 0, 360 },
						spin = { -260, 260 },
						lit = 0.8,
					},
					22,
				},
				{
					{
						tex = "VfxFlare",
						color = CRACK,
						size = { { 0, 3 * size }, { 0.2, 13 * size }, { 1, 0 } },
						life = 0.26,
						speed = 0.01,
						light = 1,
						bright = 3,
					},
					1,
				},
				{
					{
						tex = "VfxSmoke",
						color = { { 0, MAGENTA }, { 1, Color3.fromRGB(70, 36, 130) } },
						size = { { 0, 3 * size }, { 1, 10 * size } },
						alpha = { { 0, 0.72 }, { 0.5, 0.84 }, { 1, 1 } },
						life = { 1.4, 2.4 },
						speed = { 2, 6 },
						spread = 180,
						rot = { 0, 360 },
						spin = { -30, 30 },
						light = 0.3,
						bright = 1,
					},
					3,
				},
				{
					{
						tex = "Spark",
						color = { { 0, Color3.new(1, 1, 1) }, { 1, if n % 2 == 0 then CYAN else MAGENTA } },
						size = { { 0, 0.35 * size }, { 1, 0.05 } },
						squash = -3,
						face = "along",
						life = { 0.4, 1.0 },
						speed = { 24, 46 },
						drag = 2.5,
						spread = 180,
						light = 1,
						bright = 3,
					},
					20,
				},
			} :: any,
			nil,
			Vector3.new(4, 4, 4) * size
		)
		Vfx.Light.flash(pos, if n % 2 == 0 then CYAN else MAGENTA, 56 * SCALE, 9, 0.45)
		local all = {}
		for _, p in ipairs(l.model:GetDescendants()) do
			if p:IsA("BasePart") and p.Transparency < 1 then
				table.insert(all, p)
			end
		end
		Vfx.Recipes.dissolve(all, 0.2, {
			tint = LAVENDER,
			glow = MAGENTA,
			wind = Vector3.new(0, 0, 0),
			rise = 1.4,
			scale = 5 * size,
			fade = 0.35,
		})
	end
	-- torn off: thrown out from the coil, turning
	local function tear(n: number)
		local from = links[n].model:GetPivot()
		local out = from.Position - ctx:world(Vector3.new(0, 14, -10))
		out = Vector3.new(out.X, out.Y * 0.5, out.Z).Unit
		local side = if n % 2 == 0 then 1 else -1
		loose[n] = {
			from = from,
			speed = out * (9 + n % 3 * 3) + Vector3.new(0, side * 7, 0),
			spin = Vector3.new(1.1 + n % 3 * 0.8, side * 1.7, side * (1.4 + n % 4 * 0.6)),
			at = ctx:now(),
		}
		Vfx.Light.flash(from.Position, CRACK, 40 * SCALE, 6, 0.3)
	end
	-- (slowly at first, a link at a time, then faster and faster up to the head)
	local function cracksAt(n: number): number
		return CRACK_FROM + (CRACK_TO - CRACK_FROM) * ((#links - n) / (#links - 1)) ^ 0.62
	end
	for n = #links, 1, -1 do
		local at = cracksAt(n)
		ctx:sound(at, "heartCrack", { volume = 0.35 + 0.25 * (n % 2), pitch = 0.75 + (n * 7 % 5) * 0.08 })
		local l = links[n]
		ctx:at(at, function()
			for _, c in ipairs(l.cracks) do
				TweenService:Create(c, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
					Transparency = 0,
				}):Play()
			end
			local pos = l.model:GetPivot().Position
			Vfx.Light.flash(pos, CRACK, 24 * SCALE, 3, 0.4)
			if n == 1 then
				frozen = ctx:now()
			end
		end)
		if n > 1 then
			ctx:at(at + BREAK_AFTER + LOOSE, function()
				breakLink(n)
				Vfx.Screen.shake(0.7, 0.25)
			end)
			ctx:sound(at + BREAK_AFTER, "duelStop", { volume = 0.7, pitch = 0.7 + (n % 4) * 0.07 })
			if n % 2 == 0 then
				ctx:sound(at + BREAK_AFTER + LOOSE, "duelBoom", { volume = 0.5, pitch = 0.9 + (n % 3) * 0.1 })
			end
			ctx:at(at + BREAK_AFTER, function()
				tear(n)
				-- (2026-11-14, "add shake": every link's break is felt, harder the nearer the head it is, the heaviest
				-- on each fourth; uneven on purpose, never a steady rumble)
				local near = 1 - n / #links
				Vfx.Screen.shake(
					if n % 4 == 0 or n > #links - 3 then 2.1 + near * 1.7 else 0.8 + near * 1.2,
					if n % 4 == 0 or n > #links - 3 then 0.5 else 0.26
				)
			end)
		end
		-- the cracks pulse while they spread, and the plates pale toward the light inside (until the link breaks)
		ctx:during(at + 0.35, FLARE, function(t)
			if gone[n] then
				return
			end
			local u = math.clamp((t - at) / math.max(BREAK_AFTER, FLARE - at), 0, 1)
			local pulse = 0.5 + 0.5 * math.sin(t * 17 + n)
			for _, c in ipairs(l.cracks) do
				c.Transparency = 0.15 * pulse
			end
			for _, p in ipairs(l.plates) do
				p.Color = PLATE:Lerp(Color3.fromRGB(230, 200, 255), u * 0.4)
			end
		end)
	end
	-- its passes before it cracks: the weight of it going by is felt (the boasts land with it)
	for _, pass in ipairs({ { 1.5, 1.8, 1.0 }, { 2.8, 1.4, 0.6 }, { 3.6, 0.6, 0.3 } }) do
		ctx:at(pass[1], function()
			Vfx.Screen.shake(pass[2], pass[3])
		end)
	end
	-- the head alone: it shudders with light, more and more
	ctx:during(CRACK_TO, FLARE, function(t)
		local u = (t - CRACK_TO) / (FLARE - CRACK_TO)
		if math.floor(t * 8) ~= (ctx :: any).godBeat then
			(ctx :: any).godBeat = math.floor(t * 8)
			Vfx.Screen.shake(0.5 + u * 2.0, 0.2)
			Vfx.Light.flash(headFrame.Position, CRACK, 30 * SCALE, 2 + u * 4, 0.2)
		end
	end)
	-- the flare: the head goes white and bursts, the screen comes up white, slowly
	local white: Frame? = nil
	ctx:at(FLARE, function()
		local l = links[1]
		for _, p in ipairs(l.plates) do
			p.Material = Enum.Material.Neon
			p.Color = Color3.new(1, 1, 1)
			if p:IsA("MeshPart") then
				p.TextureID = ""
			end
		end
		local at = headFrame.Position
		for i = 0, 2 do
			Vfx.Clock.after(i * 0.15, function()
				Vfx.Beams.wave(CFrame.new(at) * CFrame.Angles(0, 0, i * 0.6), 1, 50 + i * 25, 1.4, {
					tex = "VfxRingBand",
					color = if i == 1 then MAGENTA else CRACK,
					width = 1.6 - i * 0.4,
					light = 1,
					bright = 2,
				})
			end)
		end
		Vfx.Light.flash(at, Color3.new(1, 1, 1), 90, 8, 1.2)
		Vfx.Screen.shake(3.6, 1.1)
	end)
	ctx:at(BURST, function()
		breakLink(1)
		Vfx.Screen.shake(4.6, 1.4)
	end)
	ctx:at(WHITE_FROM, function()
		local layer = ctx:layer(8)
		local w = Instance.new("Frame")
		-- (flashes off: it goes down into the dark at once, there is no white)
		w.BackgroundColor3 = if Motion.flashesOff() then Color3.new(0, 0, 0) else Color3.new(1, 1, 1)
		w.BorderSizePixel = 0
		w.Size = UDim2.fromScale(1, 1)
		w.BackgroundTransparency = 1
		w.Parent = layer
		white = w
		TweenService:Create(w, TweenInfo.new(WHITE_IN, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut), {
			BackgroundTransparency = 0,
		}):Play()
		-- the chat fades under the white
		for _, c in ipairs(log:GetChildren()) do
			if c:IsA("TextLabel") then
				TweenService:Create(c, TweenInfo.new(WHITE_IN * 0.8), {
					TextTransparency = 1,
					TextStrokeTransparency = 1,
				}):Play()
			end
		end
	end)
	-- the white goes down to black
	ctx:at(BLACK_AT, function()
		if white then
			TweenService:Create(white, TweenInfo.new(BLACK_IN, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut), {
				BackgroundColor3 = Color3.new(0, 0, 0),
			}):Play()
		end
	end)
	-- on the black, bottom right, in Terraria's purple: who was defeated
	ctx:at(DEFEATED_AT, function()
		local layer = ctx:layer(9)
		local name = ctx.victimName
		if name == nil or name == "" or name == "Unknown" then
			name = "Player"
		end
		local l = Instance.new("TextLabel")
		l.BackgroundTransparency = 1
		l.AnchorPoint = Vector2.new(1, 1)
		l.Position = UDim2.fromScale(0.975, 0.95)
		l.Size = UDim2.fromScale(0.7, 0.07)
		l.FontFace = Font.new("rbxasset://fonts/families/ComicNeueAngular.json", Enum.FontWeight.Bold)
		l.TextScaled = true
		l.TextXAlignment = Enum.TextXAlignment.Right
		l.TextColor3 = DEFEATED
		l.TextTransparency = 1
		l.Text = name .. " has been defeated!"
		local stroke = Instance.new("UIStroke")
		stroke.Color = Color3.fromRGB(20, 6, 30)
		stroke.Thickness = 2
		stroke.Transparency = 1
		stroke.Parent = l
		local cap = Instance.new("UITextSizeConstraint")
		cap.MaxTextSize = 34
		cap.Parent = l
		l.Parent = layer
		TweenService:Create(l, TweenInfo.new(0.25), { TextTransparency = 0 }):Play()
		TweenService:Create(stroke, TweenInfo.new(0.25), { Transparency = 0 }):Play()
	end)

	-- the sound of it: the deep of the sky, the weight going by, a rise to the flare, the burst, and then nothing
	ctx:sound(0, "introTokyoDrone", { volume = 0.7, pitch = 0.8 }, BURST)
	ctx:sound(0.9, "duelAir", { volume = 1, pitch = 0.6 })
	ctx:sound(2.7, "swarmRush", { volume = 0.9, pitch = 0.6 })
	ctx:sound(CRACK_TO, "doorRiser", { volume = 0.6 }, BURST)
	ctx:sound(FLARE, "gateOpen", { volume = 0.7, pitch = 0.8 })
	ctx:sound(BURST, "duelSlam", { volume = 0.8, pitch = 0.75 })
	ctx:sound(BURST + 0.05, "snapWave", { volume = 0.7, pitch = 0.7 })

	-- cameras: under its path as it comes over; the head from in front; on the tail as the first links go, along with the
	-- break; back to see what is left of it; the head
	local function headAt(): Vector3
		return ctx.origin:PointToObjectSpace(headFrame.Position)
	end
	local function facing(): Vector3
		local v = ctx.origin:VectorToObjectSpace(headFrame.LookVector)
		return Vector3.new(v.X, 0, v.Z).Unit
	end
	local under = path(0, 1.9) + Vector3.new(0, -13, 9)
	ctx:camera(0, 2.5, function()
		return CFrame.lookAt(under, headAt()), 56
	end)
	ctx:camera(2.5, 4.1, function(t)
		local h = headAt()
		return CFrame.lookAt(h + facing() * (31 - (t - 2.5) * 2) + Vector3.new(0, 5, 0), h), 44
	end)
	local on: Vector3? = nil
	local last = 0
	ctx:camera(4.1, 7.0, function(t)
		-- (the link that is going, or has just gone)
		local n = #links
		while n > 2 and t >= cracksAt(n - 1) + BREAK_AFTER * 0.6 do
			n -= 1
		end
		local want = spot[n] or Vector3.new(0, 14, -8)
		local was = on or want
		local now = was:Lerp(want, 1 - math.exp(-3.2 * math.clamp(t - last, 0, 0.1)))
		on, last = now, t
		local out = now - Vector3.new(0, 14, -10)
		out = Vector3.new(out.X, 0, out.Z).Unit
		local ahead = (spot[math.max(1, n - 4)] or now) - now
		return CFrame.lookAt(now + out * 27 + Vector3.new(0, 5, 0) + ahead * 0.25, now + ahead * 0.35), 50
	end)
	ctx:camera(7.0, 8.9, function(t)
		local a = (t - 5) * 0.16
		local eye = Vector3.new(math.sin(a) * 50, 21, math.cos(a) * 50)
		return CFrame.lookAt(eye, (spot[6] or Vector3.new(0, 14, -8)):Lerp(Vector3.new(0, 14, -8), 0.5)), 58
	end)
	ctx:camera(8.9, LENGTH, function(t)
		local h = headAt()
		local push = math.clamp((t - 8.9) / (BURST - 8.9), 0, 1)
		return CFrame.lookAt(h + facing() * (34 - push * 11) + Vector3.new(0, 6 - push * 3, 0), h), 44
	end)
	ctx:grade(0, nil, { Saturation = 0.15, Contrast = 0.2, TintColor = Color3.fromRGB(240, 220, 255) }, 0.1)
end

return { length = LENGTH, build = build }
