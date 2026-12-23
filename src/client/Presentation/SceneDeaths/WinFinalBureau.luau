-- The Final Page told for the Bureau (17.9 s; rebuilt 2026-12-23, the owner's mark of 2026-12-22): the book has begun to
-- write their own name by itself. It goes into the furnace, and the fire gets there one letter before the end of it.
-- The acting, the cameras and what moves are the shot WinFinalBureau (art/scripts/cinema/shots/win_final_bureau.py), played
-- in the boiler room of the cutscene sets (maps/venues/sets/boiler.py); the name, the fire, the burning page and the sounds
-- are here. The "victim" of the scene is its star: the winner.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")

local ClientState = require(script.Parent.Parent.Parent.ClientState)
local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local Motion = require(script.Parent.Parent.Parent.UI.Core.Motion)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Shared = ReplicatedStorage:WaitForChild("Shared")
local ManualBook = require(Shared:WaitForChild("ManualBook"))
local Venues = require(Shared:WaitForChild("Venues"))
local WinCuts = require(Shared:WaitForChild("Cinema"):WaitForChild("WinCuts")) :: any
local WorldFont = require(Shared:WaitForChild("WorldFont"))
local Vfx = require(script.Parent.Parent.Vfx)

local SHOT = "WinFinalBureau"
-- (as in win_final_bureau.py: the boiler room, the moments)
local ROOM = Venues.SETS + Vector3.new(120, 0, 150)
local B, C, D = 2.9, 5.1, 6.7
local KNOCKS = { 0.55, 1.2, 1.75 }
local BURST, SLAP, THROW, LAND, F, G = 2.3, 6.35, 8.72, 9.35, 11, 12.6
local ROAR, HUSH, CATCH, KICK, CLANG = 12.35, 13.05, 14.45, 16.6, 16.87
local BED = Vector3.new(-0.25, 2.6, -8.1) -- (the book, in the coals)
local MOUTH = Vector3.new(0, 3.6, -5.6)

local PIXELS = 300
local INK = Color3.fromRGB(26, 14, 18)
local FIRE = Color3.fromRGB(255, 112, 24)
local RED = Color3.fromRGB(255, 52, 28)

-- How far across a word's letters reach: its first k of them, in studs, at a height that makes the whole `wide` studs wide
-- (never higher than `high`). The height comes first.
local function measure(text: string, font: Font, wide: number, high: number): (number, { number })
	local function width(piece: string): number
		local ask = Instance.new("GetTextBoundsParams")
		ask.Text = piece
		ask.Font = font
		ask.Size = 100
		ask.Width = 9000
		local ok, bounds = pcall(TextService.GetTextBoundsAsync, TextService, ask)
		return if ok then bounds.X else #piece * 42
	end
	local whole = width(text)
	local high_ = math.min(high, wide / math.max(1, whole) * 100)
	local reach = { [0] = 0 }
	for k = 1, #text do
		reach[k] = width(string.sub(text, 1, k)) * high_ / 100
	end
	return high_, reach
end

-- The width of the first `letters` of it (a fraction: that much of the next one).
local function upTo(reach: { number }, letters: number): number
	local n = #reach
	local k = math.clamp(math.floor(letters), 0, n)
	local a, b = reach[k] or 0, reach[math.min(n, k + 1)] or 0
	return a + (b - a) * math.clamp(letters - k, 0, 1)
end

local function build(ctx)
	local over = false
	local quiet = Motion.isReduced()
	table.insert(ctx.cleanups, function()
		over = true
	end)
	local name = (if ctx.victim then ClientState.publicNameOf(ctx.victim) else nil) or "Nobody"
	local count = #name
	local font = WorldFont.hand()

	-- The name across the middle of the open page. `letters(t)`: how many of them are there.
	type Page = { gui: SurfaceGui, clip: Frame, reach: { number }, burns: { any }, size: Vector2 }
	local function page(book: Model, letters: (number) -> number, t0: number, t1: number): Page?
		local sheet, rule = ManualBook.page(book), ManualBook.rule(book)
		if not sheet or not rule then
			return nil
		end
		local g = Instance.new("SurfaceGui")
		g.Face = Enum.NormalId.Front
		g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		g.PixelsPerStud = PIXELS
		g.LightInfluence = 1
		g.Parent = sheet
		local size, reach = measure(name, font, rule.size.X - rule.margin - 0.24, 0.62)
		local clip = Instance.new("Frame")
		clip.BackgroundTransparency = 1
		clip.ClipsDescendants = true
		clip.Position = UDim2.fromOffset((rule.margin + 0.08) * PIXELS, (rule.size.Y * 0.5 - size * 0.85) * PIXELS)
		clip.Size = UDim2.fromOffset(0, size * 1.7 * PIXELS)
		clip.Parent = g
		local label = Instance.new("TextLabel")
		label.BackgroundTransparency = 1
		label.Size = UDim2.new(0, 4000, 1, 0)
		label.FontFace = font
		label.Text = name
		label.TextSize = size * PIXELS
		label.TextColor3 = INK
		label.TextXAlignment = Enum.TextXAlignment.Left
		label.ZIndex = 2
		label.Parent = clip
		ctx:during(t0, t1, function(t)
			local k = letters(t)
			-- (a hair over: a letter's tail runs past its own width)
			local wide = if k <= 0 then 0 else upTo(reach, k) + 0.02
			clip.Size = UDim2.new(0, wide * PIXELS, 0, clip.Size.Y.Offset)
		end)
		return { gui = g, clip = clip, reach = reach, burns = {}, size = rule.size }
	end

	-- What the fire does to a page: holes that grow in from its edges, black, with a thread of ember and a brown scorch round
	-- them; from the right they come fastest, where the last letter would be.
	local function burn(p: Page)
		local rng = Random.new(5)
		local seeds = {}
		-- (uneven on purpose: many small bites of every size, none in line with the next)
		for k = 0, 17 do
			table.insert(seeds, {
				p.size.X + rng:NextNumber(-0.05, 0.1),
				p.size.Y * (k + rng:NextNumber(0, 1)) / 18,
				rng:NextNumber(0.55, 1.3),
			})
		end
		for k = 0, 11 do
			for _, y in ipairs({ p.size.Y + rng:NextNumber(-0.04, 0.1), rng:NextNumber(-0.1, 0.04) }) do
				table.insert(seeds, { p.size.X * (k + rng:NextNumber(0, 1)) / 12, y, rng:NextNumber(0.4, 1.15) })
			end
		end
		for _, seed in ipairs(seeds) do
			local rings = {}
			for layer, look in ipairs({
				{ Color3.fromRGB(92, 48, 18), 0.35, 0.11 },
				{ Color3.fromRGB(255, 128, 34), 0, 0.022 },
				{ Color3.fromRGB(9, 7, 7), 0, 0 },
			}) do
				local ring = Instance.new("Frame")
				ring.AnchorPoint = Vector2.new(0.5, 0.5)
				ring.Position = UDim2.fromOffset(seed[1] * PIXELS, seed[2] * PIXELS)
				ring.BorderSizePixel = 0
				ring.BackgroundColor3 = look[1]
				ring.BackgroundTransparency = look[2]
				ring.ZIndex = 2 + layer
				ring.Visible = false
				ring.Parent = p.gui
				local corner = Instance.new("UICorner")
				corner.CornerRadius = UDim.new(0.5, 0)
				corner.Parent = ring
				table.insert(rings, { ring = ring, more = look[3] })
			end
			table.insert(p.burns, { rings = rings, pace = seed[3] })
		end
		ctx:during(LAND + 0.3, G + 0.1, function(t)
			-- (slow at first; it takes the last of it in one go)
			local u = math.clamp((t - LAND - 0.3) / (F - LAND - 0.3), 0, 1)
			local v = math.clamp((t - F) / (G - 0.12 - F), 0, 1)
			local r = 0.13 * u + 0.4 * v * v
			for _, one in ipairs(p.burns) do
				for _, ring in ipairs(one.rings) do
					local d = 2 * (r * one.pace + ring.more * math.min(1, r * 9)) * PIXELS
					ring.ring.Visible = d > 1
					ring.ring.Size = UDim2.fromOffset(d, d)
				end
			end
		end)
	end

	-- On the scrap: the name, one letter short.
	local function scrap(model: Instance, held: boolean)
		local body = if model:IsA("BasePart") then model else model:FindFirstChildWhichIsA("BasePart", true)
		if not body or not body:IsA("BasePart") then
			return
		end
		local wide, high = body.Size.X, body.Size.Y
		local sheet = Instance.new("Part")
		sheet.Name = "ScrapWords"
		sheet.Size = Vector3.new(wide * 0.86, high * 0.8, 0.01)
		sheet.Transparency = 1
		sheet.CanCollide = false
		sheet.CanQuery = false
		sheet.CanTouch = false
		sheet.Massless = true
		sheet.CastShadow = false
		sheet.CFrame = body.CFrame * CFrame.new(0, 0, -body.Size.Z / 2 - 0.012)
		if held then
			local weld = Instance.new("WeldConstraint")
			weld.Part0, weld.Part1 = body, sheet
			weld.Parent = sheet
		else
			sheet.Anchored = true
		end
		sheet.Parent = model
		local g = Instance.new("SurfaceGui")
		g.Face = Enum.NormalId.Front
		g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		g.PixelsPerStud = 400
		g.LightInfluence = 1
		g.Parent = sheet
		local label = Instance.new("TextLabel")
		label.BackgroundTransparency = 1
		label.Size = UDim2.fromScale(1, 1)
		label.FontFace = font
		label.Text = string.sub(name, 1, math.max(1, count - 1))
		label.TextColor3 = INK
		label.TextScaled = true
		label.TextXAlignment = Enum.TextXAlignment.Center
		label.Parent = g
	end

	-- How many letters are there: all but two while they watch, one more in the fire, and it has begun on the last.
	local short = math.max(1, count - 2)
	local function pen(u: number, from: number, to: number): number
		-- (a letter at a time, a breath between two)
		local at = from + (to - from) * math.clamp(u, 0, 1)
		local k = math.floor(at)
		return math.min(to, k + math.clamp((at - k) * 1.35, 0, 1))
	end
	local function inRoom(t: number): number
		return pen((t - B - 0.12) / (C - B - 0.3), 0, short)
	end
	local function inFire(t: number): number
		if t < 11.95 then
			return pen((t - 11.3) / 0.5, short, math.max(short, count - 1))
		end
		return math.max(short, count - 1) + 0.45 * math.clamp((t - 12.12) / 0.3, 0, 1)
	end

	local books = 0
	task.spawn(function()
		ShotPlayer.play(SHOT, {
			at = ctx.zero,
			cast = if ctx.victim then { victim = ctx.victim } else nil,
			onProp = function(prop: string, model: Instance)
				if prop == ManualBook.KEY and model:IsA("Model") then
					books += 1
					local which = books
					task.spawn(function()
						if which == 1 then
							page(model, inRoom, B - 0.2, D)
						else
							local p = page(model, inFire, LAND, G + 0.2)
							if p then
								burn(p)
							end
						end
					end)
				elseif prop == "BurntScrap" then
					scrap(model, false)
				end
			end,
			onHeld = function(prop: string, model: Instance)
				if prop == "BurntScrap" then
					scrap(model, true)
				end
			end,
			stop = function()
				return over
			end,
		})
	end)

	-- The fire: a glowing bed under the coals, flames along both sides of it (the middle is the camera's), small ones round
	-- the book once it lies there. It goes red and stands up in the mouth when the name is one letter short; then it is a fire.
	local glow = Instance.new("Part")
	glow.Name = "Embers"
	glow.Anchored = true
	glow.CanCollide = false
	glow.CanQuery = false
	glow.CanTouch = false
	glow.CastShadow = false
	glow.Material = Enum.Material.Neon
	glow.Color = Color3.fromRGB(214, 74, 18)
	glow.Size = Vector3.new(3.9, 0.1, 4.7)
	glow.CFrame = CFrame.new(ROOM + Vector3.new(0, 1.96, -8.2))
	glow.Parent = ctx.stage.folder
	local flames = {}
	local function flame(at: Vector3, height: number, color: Color3, lit: boolean)
		local wick = Vfx.Emit.point(CFrame.new(ROOM + at))
		wick.Parent = ctx.stage.folder
		local one = Vfx.Recipes.flame(wick, { kind = "fire", color = color, scale = height, light = false, lit = lit })
		table.insert(flames, one)
		return one
	end
	table.insert(ctx.cleanups, function()
		for _, one in ipairs(flames) do
			one.destroy()
		end
	end)
	local bed = {}
	for k, at in ipairs({
		Vector3.new(-1.7, 2.2, -6.9),
		Vector3.new(1.65, 2.2, -7.3),
		Vector3.new(-1.65, 2.2, -8.7),
		Vector3.new(1.7, 2.2, -9.1),
		Vector3.new(0.3, 2.1, -6.5),
	}) do
		table.insert(bed, flame(at, if k == 5 then 0.75 else 1.25 + 0.2 * (k % 3), FIRE, true))
	end
	local round = {}
	for _, at in ipairs({
		Vector3.new(0.85, 2.5, -7.5),
		Vector3.new(0.9, 2.5, -8.9),
		Vector3.new(-0.6, 2.45, -6.7),
		Vector3.new(-1.4, 2.5, -9.6),
	}) do
		table.insert(round, flame(at, 0.7, FIRE, false))
	end
	local red = {}
	for _, at in ipairs({
		Vector3.new(-0.9, 2.6, -6.6),
		Vector3.new(0.9, 2.6, -6.7),
		Vector3.new(0, 2.7, -7.4),
	}) do
		table.insert(red, flame(at, 2.1, RED, false))
	end
	ctx:at(LAND + 0.05, function()
		for _, one in ipairs(bed) do
			one.set(0.55, 0.08)
		end
	end)
	ctx:at(LAND + 0.45, function()
		for _, one in ipairs(bed) do
			one.set(1.1, 0.8)
		end
		for _, one in ipairs(round) do
			one.set(1, 1.1)
		end
	end)
	ctx:at(ROAR, function()
		for _, one in ipairs(red) do
			one.set(1, 0.12)
		end
		ctx:tween(glow, 0.15, { Color = Color3.fromRGB(255, 40, 20) })
	end)
	ctx:at(HUSH, function()
		for _, one in ipairs(red) do
			one.set(0, 0.16)
		end
		for _, one in ipairs(round) do
			one.set(0, 0.3)
		end
		for _, one in ipairs(bed) do
			one.set(0.6, 0.25)
		end
		ctx:tween(glow, 0.4, { Color = Color3.fromRGB(150, 48, 14) })
	end)

	-- Embers: thrown up by the book, and out of the mouth.
	local function embers(at: Vector3, count_: number, speed: number, dir: Vector3?, color: Color3?)
		Vfx.Emit.burst(
			CFrame.lookAt(ROOM + at, ROOM + at + (dir or Vector3.new(0, 1, 0.01))) * CFrame.Angles(math.rad(-90), 0, 0),
			{
				tex = "VfxEmber",
				color = color or Color3.fromRGB(255, 176, 92),
				size = { { 0, 0.09 }, { 1, 0 } },
				life = { 0.5, 1.5 },
				speed = { speed * 0.3, speed },
				accel = Vector3.new(0, 3, 0),
				drag = 1.6,
				spread = 48,
				bright = 1.4,
			},
			count_
		)
	end
	ctx:at(LAND, function()
		embers(BED, 34, 9)
		embers(MOUTH - Vector3.new(0, 0.6, 0), 14, 8, Vector3.new(0, 0.5, 1))
	end)
	if not quiet then
		ctx:at(ROAR + 0.03, function()
			embers(MOUTH, 40, 16, Vector3.new(0, 0.35, 1), Color3.fromRGB(255, 96, 60))
		end)
	end
	ctx:at(13.72, function()
		embers(MOUTH + Vector3.new(0.2, 0.2, 0), 8, 5, Vector3.new(0.1, 1, 0.5))
	end)
	-- (soot off the door as it shuts)
	ctx:at(CLANG, function()
		Vfx.Emit.burst(ROOM + Vector3.new(0, 3.6, -5), {
			tex = "VfxDust",
			color = Color3.fromRGB(74, 66, 62),
			size = { { 0, 0.4 }, { 1, 1.7 } },
			alpha = { { 0, 0.62 }, { 1, 1 } },
			life = { 0.7, 1.5 },
			speed = { 1.5, 5 },
			drag = 4,
			spread = 85,
			rot = { 0, 360 },
			light = 0,
			lit = 1,
		}, 14, Vector3.new(3.2, 2.6, 0.2))
	end)

	local function sound(t: number, slot: string, options: { [string]: any }?)
		ctx:at(t, function()
			Sfx.play(slot, options)
		end)
	end
	-- (a long one, faded out at t1)
	local function until_(t0: number, t1: number, slot: string, options: { [string]: any }?, fade: number?)
		ctx:at(t0, function()
			local playing = Sfx.play(slot, options)
			if playing then
				table.insert(ctx.cleanups, function()
					playing:Destroy()
				end)
				ctx:atNow(t1, function()
					ctx:tween(playing, fade or 0.12, { Volume = 0 })
				end)
			end
		end)
	end
	until_(0, ctx.length - 0.4, "boilerHum", nil, 0.35)
	until_(0, CLANG, "winFire", { volume = 0.5 }, 0.06)
	until_(9, G, "winFire", { volume = 0.9 }, 0.1)
	for k, t in ipairs(KNOCKS) do
		sound(t - 0.01, "boilerKnock", { volume = 0.7 + 0.15 * k, pitch = 1.06 - 0.06 * k })
	end
	sound(BURST - 0.02, "boilerBurst")
	sound(BURST + 0.06, "boilerPages")
	until_(B + 0.1, C, "penScratch", { volume = 6 }, 0.04)
	sound(SLAP - 0.02, "bookShut", { volume = 1.5 })
	sound(SLAP - 0.01, "boilerKnock", { volume = 0.7 })
	for k, t in ipairs({ 7.1, 7.45, 7.8, 8.15 }) do
		sound(t, "pageBoot", { pitch = 0.95 + 0.05 * (k % 2), volume = 0.8 })
	end
	sound(THROW - 0.12, "boilerThrow")
	sound(LAND - 0.02, "boilerCoal")
	sound(LAND + 0.05, "boilerCatch")
	sound(10, "boilerHeart")
	sound(10.75, "boilerHeart", { volume = 1.1 })
	until_(11.3, 11.85, "penScratch", { volume = 6 }, 0.04)
	sound(11.55, "boilerHeart", { volume = 1.2 })
	until_(12.12, ROAR + 0.05, "penScratch", { volume = 6 }, 0.03)
	until_(ROAR - 0.05, HUSH, "boilerRoar", nil, 0.14)
	sound(13.55, "boilerBreath")
	sound(CATCH - 0.03, "boilerPaper")
	sound(16.28, "boilerPaper", { volume = 0.6, pitch = 0.92 })
	for k, t in ipairs({ 15.95, 16.25 }) do
		sound(t, "pageBoot", { pitch = 0.95 + 0.05 * (k % 2), volume = 0.8 })
	end
	sound(KICK, "pageBoot", { pitch = 1.1 })
	sound(CLANG - 0.02, "boilerDoor")
end

return { length = WinCuts.finalPageBureau.length, closes = false, build = build, shot = SHOT, room = true }
