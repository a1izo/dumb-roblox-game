-- heh, didja really think- (art/refs/deaths/sans.md; 19 s since 2026-12-24, it was 30): a flat battle screen, black everywhere, the victim small
-- and upright in the upper middle in black and white; under him the battle box with the red soul, the HP line and the
-- FIGHT / ACT / ITEM / MERCY buttons. Asleep (Z's) while the soul pushes the box over to FIGHT; FIGHT; he sidesteps the
-- first slash; the speech bubble types "heh, didja really think you would be" and the second slash cuts it off; the
-- red damage number; hunched down holding the wound. Our own pixel lettering and drawing (the layout copied).
-- (2026-12-24: it held one still frame for 24 s. The long sleep is 11 s shorter, and the picture is cut like a film: the
-- battle screen and the body in it are one flat page, and `VIEWS` below is a camera over that page.)

local SceneDeaths = require(script.Parent)
local DeathScreen = require(script.Parent.Parent.DeathScreen)
local Cinema = require(script.Parent.Parent.Cinema)
local Motion = require(script.Parent.Parent.Parent.UI.Core.Motion)

local RED = Color3.fromRGB(255, 0, 0)
local ORANGE = Color3.fromRGB(255, 127, 39)
local YELLOW = Color3.fromRGB(255, 255, 0)
local WHITE = Color3.new(1, 1, 1)

local LENGTH = 19
local SKIP = 11 -- seconds of the sleep at the head of the body's clip that are not played
-- the soul: at the box's left edge, over FIGHT, down on the button; the button pressed
local BEGUN, WALKED, ARRIVED, LIT, PRESSED = 1.6, 2.9, 8.0, 9.2, 12.75
local DODGE, TALK, HIT, DOWN = 12.98, 13.25, 14.8, 16.5
-- the flat page's own lens: far off and narrow, so that the picture reads as drawn on it
local EYE, LOOK, FOV = Vector3.new(0, 4.6, -70), Vector3.new(0, -0.6, 0), 12.6
local HALF = math.tan(math.rad(FOV / 2))
-- the page's battle screen is 4:3 in the middle of it: across the screen (0 to 1) to across the page
local function across(x: number): number
	local size = workspace.CurrentCamera.ViewportSize
	return 0.5 + (x - 0.5) * (4 / 3) / (size.X / math.max(size.Y, 1))
end
-- Each cut: from, how near (1 the whole page), the page's point in the middle of the frame, and where it drifts to by
-- the next. The bars take a tenth of the frame at the top and the bottom: the whole page is seen at 0.9.
local function views()
	return {
		{ 0, 0.9, 0.5, 0.505, 0.9, 0.5, 0.505 }, -- the whole battle: asleep on his turn
		{ 3.0, 2.2, across(0.48), 0.6, 2.3, across(0.39), 0.6 }, -- the soul shoves the box along
		{ 4.8, 2.1, 0.51, 0.28, 2.4, 0.51, 0.25 }, -- he nods, catches himself, sleeps on
		{ 7.3, 0.9, 0.5, 0.505, 0.9, 0.49, 0.505 }, -- the box comes over FIGHT and drops on it
		{ 10.1, 2.3, across(0.23), 0.8, 2.6, across(0.22), 0.84 }, -- FIGHT, the soul in it
		{ 11.5, 3.1, 0.5, 0.2, 3.3, 0.5, 0.195 }, -- his face, still asleep
		{ 12.6, 1.75, 0.53, 0.3, 1.85, 0.54, 0.29 }, -- the press, the dodge, the talk
		{ HIT, 2.7, 0.455, 0.27, 2.45, 0.46, 0.28 }, -- cut off
		{ 16.35, 0.9, 0.5, 0.505, 0.96, 0.49, 0.47 }, -- down, and the number
	}
end

local function label(parent: Instance, text: string, x: number, y: number, w: number, h: number, color: Color3)
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1
	l.Font = Enum.Font.Arcade
	l.TextScaled = true
	l.TextColor3 = color
	l.Text = text
	l.AnchorPoint = Vector2.new(0, 0.5)
	l.Position = UDim2.fromScale(x, y)
	l.Size = UDim2.fromScale(w, h)
	l.TextXAlignment = Enum.TextXAlignment.Left
	l.Parent = parent
	return l
end

-- Undertale's soul: a 7 x 6 bitmap
local HEART = { ".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..." }
-- the damage font's 9: a chunky two-pixel stroke, 6 x 9
local NINE = { ".XXXX.", "XX..XX", "XX..XX", "XX..XX", ".XXXXX", "....XX", "....XX", "XX..XX", ".XXXX." }

-- A bitmap of square pixels filling `holder` (each "X" one cell), optionally under a one-cell dark outline so it reads
-- over the picture; returns the cells.
local function pixels(holder: Frame, rows: { string }, color: Color3, outline: Color3?)
	local h, w = #rows, #rows[1]
	local cells = {}
	local function cell(col: number, row: number, c: Color3, z: number, grow: number)
		local px = Instance.new("Frame")
		px.BorderSizePixel = 0
		px.BackgroundColor3 = c
		px.Position = UDim2.fromScale((col - 1 - grow) / w, (row - 1 - grow) / h)
		px.Size = UDim2.fromScale((1 + 2 * grow) / w + 0.004, (1 + 2 * grow) / h + 0.004)
		px.ZIndex = z
		px.Parent = holder
		table.insert(cells, px)
	end
	for row, bits in ipairs(rows) do
		for col = 1, w do
			if string.sub(bits, col, col) == "X" then
				if outline then
					cell(col, row, outline, 1, 0.45)
				end
				cell(col, row, color, 2, 0)
			end
		end
	end
	return cells
end

local function box(parent: Instance, x: number, y: number, w: number, h: number, color: Color3, thick: number)
	local f = Instance.new("Frame")
	f.BackgroundTransparency = 1
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(x, y)
	f.Size = UDim2.fromScale(w, h)
	local s = Instance.new("UIStroke")
	s.Color = color
	s.Thickness = thick
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = f
	f.Parent = parent
	return f, s
end

local function build(ctx)
	SceneDeaths.box(ctx, Vector3.new(220, 80, 220), Vector3.new(0, -30, 0), Color3.new(0, 0, 0))
	ctx:light(Vector3.new(0, 6, -10), WHITE, 30, 1.5)
	ctx:light(Vector3.new(0, 10, 4), WHITE, 20, 0.5)
	local victim =
		ctx:actor(ctx.victim or "figure", CFrame.lookAt(Vector3.zero, Vector3.new(0, 0, -1)), "sceneSansVictim", -SKIP)
	-- the flat camera: far off, a narrow lens, the victim small in the upper middle
	-- (2026-11-14, the user's picture sans_box_overlap: the battle box lay over his legs. He stands higher and a little
	-- smaller in the frame now: his feet end at 0.46 of its height, the box begins at 0.49.)
	ctx:grade(0, nil, { Saturation = -1, Contrast = 0.45, Brightness = 0.02 }, 0.05)

	-- the UI
	local ui = Instance.new("Frame") -- the page: everything drawn sits on it, and the camera's nearness is its size
	ui.Name = "Page"
	ui.BackgroundTransparency = 1
	ui.Parent = ctx:layer(3)
	local strokes: { UIStroke } = {}
	local area = Instance.new("Frame")
	area.BackgroundTransparency = 1
	area.AnchorPoint = Vector2.new(0.5, 0.5)
	area.Position = UDim2.fromScale(0.5, 0.5)
	area.Size = UDim2.fromScale(1, 1)
	local ratio = Instance.new("UIAspectRatioConstraint")
	ratio.AspectRatio = 4 / 3
	ratio.Parent = area
	area.Parent = ui
	local battle, edge = box(area, 0.5, 0.62, 0.2, 0.26, WHITE, 3)
	table.insert(strokes, edge)
	-- the soul: Undertale's pixel heart (2026-11-10, the user: "pixelated"), a 7 x 6 bitmap of red squares
	local soul = Instance.new("Frame")
	soul.BackgroundTransparency = 1
	soul.AnchorPoint = Vector2.new(0.5, 0.5)
	soul.Size = UDim2.fromScale(0.14, 0.12)
	soul.Position = UDim2.fromScale(0.5, 0.5)
	soul.Parent = battle
	pixels(soul, HEART, RED)
	label(area, "DEATH   LV 19   HP", 0.14, 0.785, 0.32, 0.035, WHITE)
	local hpBack = Instance.new("Frame")
	hpBack.BorderSizePixel = 0
	hpBack.BackgroundColor3 = RED
	hpBack.Position = UDim2.fromScale(0.47, 0.77)
	hpBack.Size = UDim2.fromScale(0.12, 0.03)
	hpBack.Parent = area
	local hpFill = hpBack:Clone()
	hpFill.BackgroundColor3 = YELLOW
	hpFill.Position = UDim2.fromScale(0, 0)
	hpFill.Size = UDim2.fromScale(1, 1)
	hpFill.Parent = hpBack
	label(area, "KR  92 / 92", 0.61, 0.785, 0.2, 0.035, WHITE)
	local buttons = {}
	for i, spec in ipairs({ { "FIGHT", "/" }, { "ACT", "*" }, { "ITEM", "&" }, { "MERCY", "x" } }) do
		local x = 0.14 + (i - 1) * 0.2
		local frame, stroke = box(area, x + 0.07, 0.88, 0.145, 0.07, ORANGE, 3)
		table.insert(strokes, stroke)
		local icon = label(frame, spec[2], 0.06, 0.5, 0.22, 0.8, ORANGE)
		icon.TextXAlignment = Enum.TextXAlignment.Center
		local name = label(frame, spec[1], 0.3, 0.5, 0.66, 0.7, ORANGE)
		buttons[i] = { frame = frame, stroke = stroke, icon = icon, name = name }
	end
	-- the camera over the page: the lens turned and narrowed exactly as far as the page is moved and grown. A blow shakes
	-- both together (`jolt`), as one screen.
	local base = CFrame.lookAt(EYE, LOOK)
	local jolt, joltAt, joltFor = 0, 0, 1
	local function shake(amount: number, seconds: number)
		if not Motion.shakeOff() then
			jolt, joltAt, joltFor = amount, ctx:now(), seconds
		end
	end
	local cuts = views()
	ctx:camera(0, LENGTH, function(t)
		local n = 1
		while cuts[n + 1] and t >= cuts[n + 1][1] do
			n += 1
		end
		local v = cuts[n]
		local till = if cuts[n + 1] then cuts[n + 1][1] else LENGTH
		local u = math.clamp((t - v[1]) / (till - v[1]), 0, 1)
		u = u * u * (3 - 2 * u)
		local near = v[2] + (v[5] - v[2]) * u
		local x, y = v[3] + (v[6] - v[3]) * u, v[4] + (v[7] - v[4]) * u
		local left = 1 - (t - joltAt) / joltFor
		if jolt > 0 and left > 0 then
			x += math.noise(t * 23, 1.7) * jolt * left * left / near
			y += math.noise(t * 23, 8.3) * jolt * left * left / near
		end
		ui.Size = UDim2.fromScale(near, near)
		ui.Position = UDim2.fromScale(0.5 - x * near, 0.5 - y * near)
		for _, stroke in ipairs(strokes) do
			stroke.Thickness = 3 * near
		end
		local size = workspace.CurrentCamera.ViewportSize
		local wide = size.X / math.max(size.Y, 1)
		local toward = base:PointToWorldSpace(Vector3.new((2 * x - 1) * HALF * wide, (1 - 2 * y) * HALF, -1))
		return CFrame.lookAt(EYE, toward), math.deg(2 * math.atan(HALF / near))
	end)
	-- where a point of the scene is on the page (0 to 1), whatever the camera is doing
	local function onPage(world: Vector3): Vector2
		local size = workspace.CurrentCamera.ViewportSize
		local p = base:PointToObjectSpace(ctx.origin:PointToObjectSpace(world))
		local wide = size.X / math.max(size.Y, 1)
		return Vector2.new(0.5 + p.X / -p.Z / (HALF * wide) / 2, 0.5 - p.Y / -p.Z / HALF / 2)
	end

	-- the soul walks to the box's left edge first; only once it is pressing the edge does the box move with it, slowly
	-- left to FIGHT; then it presses the bottom edge and the box drops onto the button
	-- (2026-11-10, the user: the box moves only when the heart pushes its edges)
	ctx:during(0, LENGTH, function(t)
		local walk = math.clamp((t - BEGUN) / (WALKED - BEGUN), 0, 1)
		walk = walk * walk * (3 - 2 * walk)
		local soulX = 0.5 - 0.41 * walk + 0.006 * math.sin(t * 7) * (1 - walk)
		local push = math.clamp((t - WALKED) / (ARRIVED - WALKED), 0, 1)
		local down = math.clamp((t - ARRIVED) / 0.35, 0, 1)
		local soulY = 0.5 + 0.38 * down
		local drop = math.clamp((t - ARRIVED - 0.35) / (LIT - ARRIVED - 0.35), 0, 1)
		battle.Position = UDim2.fromScale(0.5 - 0.29 * push, 0.62 + 0.18 * drop)
		soul.Position = UDim2.fromScale(soulX, soulY)
	end)
	-- it begins as a battle does: black, and the soul alone, blinking (the body is drawn by the time the screen comes on)
	local before = Instance.new("Frame")
	before.BorderSizePixel = 0
	before.BackgroundColor3 = Color3.new(0, 0, 0)
	before.Position = UDim2.fromScale(-1, -1)
	before.Size = UDim2.fromScale(3, 3)
	before.ZIndex = 9
	before.Parent = ui
	local alone = Instance.new("Frame")
	alone.BackgroundTransparency = 1
	alone.AnchorPoint = Vector2.new(0.5, 0.5)
	alone.Position = UDim2.fromScale(0.5, 0.62)
	alone.Size = UDim2.fromScale(0.0373, 0.0312)
	alone.SizeConstraint = Enum.SizeConstraint.RelativeYY
	alone.ZIndex = 10
	alone.Parent = ui
	pixels(alone, HEART, RED)
	ctx:during(0, BEGUN, function(t)
		alone.Visible = t < 0.8 or math.floor((t - 0.8) / 0.13) % 2 == 1 or t > 1.35
	end)
	for k = 0, 2 do
		ctx:sound(0.93 + k * 0.26, "holdTick", { volume = 0.8, pitch = 1.1 })
	end
	ctx:sound(BEGUN, "roofBlip", { volume = 0.5, pitch = 0.5 })
	ctx:at(BEGUN, function()
		before:Destroy()
		alone:Destroy()
	end)
	-- his breath, slow; the box dragged along in small low notes; FIGHT lights
	for _, t in ipairs({ 2.0, 3.8, 5.9, 8.4, 10.9 }) do
		ctx:sound(t, "sighDown", { volume = if t == 5.9 then 0.34 else 0.2, pitch = 0.8 })
	end
	for k = 0, 17 do
		ctx:sound(WALKED + k * 0.28, "roofBlip", { volume = 0.3, pitch = if k % 2 == 0 then 0.34 else 0.3 })
	end
	ctx:sound(ARRIVED + 0.35, "roofBlip", { volume = 0.5, pitch = 0.45 })
	ctx:sound(LIT, "select", { volume = 0.9 })
	ctx:sound(PRESSED, "holdTick", { volume = 1.2, pitch = 0.8 })
	ctx:at(LIT, function()
		local b = buttons[1]
		b.stroke.Color = YELLOW
		b.name.TextColor3 = YELLOW
		-- (2026-11-12, the user: the heart stopped being pixelated on FIGHT; it is the same bitmap now)
		b.icon.Text = ""
		local heart = Instance.new("Frame")
		heart.BackgroundTransparency = 1
		heart.AnchorPoint = Vector2.new(0.5, 0.5)
		heart.Position = UDim2.fromScale(0.5, 0.5)
		heart.Size = UDim2.fromScale(0.62, 0.62)
		heart.SizeConstraint = Enum.SizeConstraint.RelativeYY
		heart.Parent = b.icon
		pixels(heart, HEART, RED)
		soul.Visible = false
	end)
	ctx:at(PRESSED, function()
		local b = buttons[1]
		b.frame.BackgroundTransparency = 0.6
		b.frame.BackgroundColor3 = YELLOW
		task.delay(0.12, function()
			b.frame.BackgroundTransparency = 1
		end)
	end)
	-- Z's off the sleeping head
	ctx:at(0.2, function()
		local h = victim and ctx:limb(victim, "Head")
		if h then
			DeathScreen.zzz(h, PRESSED - 0.3)
		end
	end)

	local function headScreen(): Vector2
		local h = victim and ctx:limb(victim, "Head")
		return if h then onPage(h.Position) else Vector2.new(0.5, 0.25)
	end
	local function torsoScreen(): Vector2
		local h = victim and ctx:limb(victim, "Torso")
		return if h then onPage(h.Position) else Vector2.new(0.5, 0.33)
	end
	-- the slash (2026-11-12, the user: "make the slashing VFX more dramatic"): Undertale's crescent, built of square
	-- pixels, swept on corner to corner in 0.1 s, white-hot as it goes and red behind, a white flash and a hard shake
	-- as it lands, then it thins from its edges and blinks out
	local function slash(at: Vector2, angle: number, len: number, life: number, weight: number)
		local holder = Instance.new("Frame")
		holder.BackgroundTransparency = 1
		holder.AnchorPoint = Vector2.new(0.5, 0.5)
		-- (the crescent bulges off its own middle: set back by that, so that its belly crosses `at`)
		local size = workspace.CurrentCamera.ViewportSize
		holder.Position = UDim2.fromScale(at.X - 0.17 * len * size.Y / math.max(size.X, 1), at.Y - 0.15 * len)
		holder.Size = UDim2.fromScale(len, len)
		holder.SizeConstraint = Enum.SizeConstraint.RelativeYY
		holder.Rotation = angle
		holder.ZIndex = 5
		holder.Parent = ui
		local G = 30
		local cells = {}
		for i = 0, G - 1 do
			for j = 0, G - 1 do
				local u, v = (i + 0.5) / G, (j + 0.5) / G
				-- along the chord from the top right to the bottom left, and how far off it toward the bulge
				local sAlong = ((u - 0.88) * -0.76 + (v - 0.06) * 0.88) / (0.76 * 0.76 + 0.88 * 0.88)
				local px, py = 0.88 - 0.76 * sAlong, 0.06 + 0.88 * sAlong
				local off = ((u - px) * 0.88 + (v - py) * 0.76) / math.sqrt(0.76 * 0.76 + 0.88 * 0.88)
				if sAlong > 0 and sAlong < 1 then
					local bulge = math.sin(math.pi * sAlong)
					local outer, inner = 0.3 * bulge, 0.3 * bulge - 0.13 * bulge ^ 0.7 - 0.012
					if off <= outer and off >= inner then
						local c = Instance.new("Frame")
						c.BorderSizePixel = 0
						c.BackgroundColor3 = WHITE
						c.Position = UDim2.fromScale(i / G, j / G)
						c.Size = UDim2.fromScale(1 / G + 0.003, 1 / G + 0.003)
						c.Visible = false
						c.Parent = holder
						table.insert(
							cells,
							{ frame = c, s = sAlong, depth = (outer - off) / math.max(outer - inner, 1e-3) }
						)
					end
				end
			end
		end
		local start = ctx:now()
		local landed = false
		ctx:during(start, start + life + 0.4, function(t)
			local k = t - start
			for _, c in ipairs(cells) do
				local shown = k >= c.s * 0.1
				-- thinning: the crescent's edges go first, its middle last
				local gone = k > life * (0.55 + 0.45 * (1 - math.abs(c.depth - 0.5) * 2))
				c.frame.Visible = shown and not gone and (k < life * 0.85 or math.floor(k * 30) % 2 == 0)
				local age = k - c.s * 0.1
				c.frame.BackgroundColor3 = if age < 0.05 then WHITE else RED
			end
			if not landed and k >= 0.1 then
				landed = true
				Cinema.flash(WHITE, 0.45 * weight, 0.12)
				shake(0.06 * weight, 0.45)
			end
		end)
		task.delay(life + 0.45, function()
			holder:Destroy()
		end)
		return holder
	end
	-- the first slash cuts the air where he stood: he is a step aside already, and what he left there fades
	ctx:at(DODGE - 0.06, function()
		if not victim then
			return
		end
		victim.Archivable = true
		local left = victim:Clone()
		for _, item in ipairs(left:GetDescendants()) do
			if item:IsA("BasePart") then
				item.Anchored = true
				item.CastShadow = false
			elseif item:IsA("Humanoid") or item:IsA("Animator") or item:IsA("BillboardGui") then
				item:Destroy()
			end
		end
		left.Name = "Afterimage"
		left.Parent = ctx.stage.folder
		for _, item in ipairs(left:GetDescendants()) do
			if (item:IsA("BasePart") or item:IsA("Decal")) and item.Transparency < 1 then
				item.Transparency = 0.45
			end
		end
		ctx:fadeOut(left, 0.4)
	end)
	ctx:at(DODGE, function()
		slash(Vector2.new(0.5, torsoScreen().Y), 0, 0.3, 0.5, 0.6)
	end)
	ctx:sound(DODGE - 0.04, "clubSwish", { volume = 0.9, pitch = 1.25 })
	ctx:sound(DODGE + 0.02, "clockSwing", { volume = 0.8, pitch = 1.3 })
	-- the speech bubble types "heh, didja really think you would be"
	local bubble: Frame? = nil
	local said: TextLabel? = nil
	ctx:at(TALK, function()
		local b = Instance.new("Frame")
		b.BackgroundColor3 = WHITE
		b.BorderSizePixel = 0
		b.AnchorPoint = Vector2.new(0, 0.5)
		b.Size = UDim2.fromScale(0.2, 0.11)
		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(0.18, 0)
		corner.Parent = b
		local tail = Instance.new("Frame")
		tail.BackgroundColor3 = WHITE
		tail.BorderSizePixel = 0
		tail.AnchorPoint = Vector2.new(0.5, 0.5)
		tail.Position = UDim2.fromScale(0, 0.5)
		tail.Size = UDim2.fromScale(0.17, 0.17)
		tail.SizeConstraint = Enum.SizeConstraint.RelativeYY
		tail.Rotation = 45
		tail.Parent = b
		local text = Instance.new("TextLabel")
		text.BackgroundTransparency = 1
		text.Position = UDim2.fromScale(0.07, 0.1)
		text.Size = UDim2.fromScale(0.88, 0.8)
		text.Font = Enum.Font.Arcade
		text.TextScaled = true
		text.TextWrapped = true
		text.TextColor3 = Color3.new(0, 0, 0)
		text.TextXAlignment = Enum.TextXAlignment.Left
		text.TextYAlignment = Enum.TextYAlignment.Top
		text.Text = "heh, didja really think you would be"
		text.MaxVisibleGraphemes = 0
		text.Parent = b
		b.Parent = ui
		bubble, said = b, text
	end)
	ctx:during(TALK, HIT, function(t)
		if bubble and said then
			local p = headScreen()
			bubble.Position = UDim2.fromScale(p.X + 0.06, p.Y)
			said.MaxVisibleGraphemes = math.max(0, math.floor((t - TALK - 0.05) / 1.4 * 36))
		end
	end)
	for k = 0, 17 do
		ctx:sound(TALK + 0.08 + k * 0.078, "roofBlip", { volume = 0.45, pitch = 0.62 + (k * 5 % 4) * 0.03 })
	end
	-- the second slash: a red cut across his chest, the bubble emptied, a star over his head; the wound stays
	local wound: Frame? = nil
	ctx:sound(HIT, "clubSwish", { volume = 1, pitch = 0.95 })
	ctx:sound(HIT + 0.05, "stabbed", { volume = 1 })
	ctx:sound(HIT + 0.05, "slam", { volume = 0.8, pitch = 1.15 })
	ctx:at(HIT, function()
		if said then
			said.Text = ""
		end
		local at = torsoScreen()
		slash(at, 8, 0.42, 0.6, 1.5)
		-- for a beat there is nothing but the cut
		if not Motion.flashesOff() then
			local dark = Instance.new("Frame")
			dark.BorderSizePixel = 0
			dark.BackgroundColor3 = Color3.new(0, 0, 0)
			dark.Size = UDim2.fromScale(3, 3)
			dark.Position = UDim2.fromScale(-1, -1)
			dark.ZIndex = 4
			dark.Parent = ui
			task.delay(0.11, function()
				dark:Destroy()
			end)
		end
		local star = label(ui, "*", at.X - 0.01, at.Y - 0.12, 0.03, 0.04, WHITE)
		task.delay(0.5, function()
			star:Destroy()
		end)
		-- the wound (2026-11-14, the user: "make the line wound on the body more high quality": it was one thin red
		-- bar). A gash in the battle's own pixels, from his shoulder down across the chest: a point at each end,
		-- three pixels deep at its middle, bright along its heart and dark at its lips; it opens along its length
		-- white, turns red, and three drops run down from it, each in its own time, and stop.
		local w = Instance.new("Frame")
		w.BackgroundTransparency = 1
		w.AnchorPoint = Vector2.new(0.5, 0.5)
		w.Size = UDim2.fromScale(0.105, 0.105)
		w.SizeConstraint = Enum.SizeConstraint.RelativeYY
		w.Parent = ui
		wound = w
		local G = 15
		local DARK, LIP = Color3.fromRGB(96, 0, 0), Color3.fromRGB(34, 0, 0)
		local cells = {}
		local function cell(col: number, row: number, color: Color3, z: number, along: number)
			local px = Instance.new("Frame")
			px.BorderSizePixel = 0
			px.BackgroundColor3 = WHITE
			px.Position = UDim2.fromScale(col / G, row / G)
			px.Size = UDim2.fromScale(1 / G + 0.004, 1 / G + 0.004)
			px.ZIndex = z
			px.Visible = false
			px.Parent = w
			table.insert(cells, { frame = px, color = color, along = along })
		end
		for i = 0, G - 1 do
			local along = i / (G - 1)
			local deep = math.floor(1 + 2.2 * math.sin(math.pi * along) + 0.5)
			local col = G - 1 - i
			local top = i - math.floor(deep / 2)
			-- the dark lips above and below, then the gash itself: its middle row bright
			cell(col, top - 1, LIP, 1, along)
			cell(col, top + deep, LIP, 1, along)
			for k = 0, deep - 1 do
				local heart = deep >= 3 and k == math.floor(deep / 2)
				cell(col, top + k, if heart then RED elseif deep == 1 then RED else DARK, 2, along)
			end
		end
		local opened = ctx:now()
		ctx:during(opened, opened + 0.5, function(t)
			local k = t - opened
			for _, c in ipairs(cells) do
				local age = k - c.along * 0.09
				c.frame.Visible = age >= 0
				c.frame.BackgroundColor3 = if age < 0.06 then WHITE else c.color
			end
		end)
		for n, drop in ipairs({ { 9, 0.55, 5 }, { 5, 1.3, 7 }, { 11, 2.2, 3 } }) do
			local col, wait, run = drop[1], drop[2], drop[3]
			local row0 = (G - 1 - col) + 2
			local px = Instance.new("Frame")
			px.BorderSizePixel = 0
			px.BackgroundColor3 = if n == 2 then RED else DARK
			px.Position = UDim2.fromScale(col / G, row0 / G)
			px.Size = UDim2.fromScale(1 / G + 0.004, 1 / G + 0.004)
			px.ZIndex = 2
			px.Visible = false
			px.Parent = w
			ctx:during(opened + wait, LENGTH, function(t)
				-- a cell at a time, slower as it runs out; its trail stays behind it
				local fell = math.min(run, math.floor(math.sqrt(math.max(0, t - opened - wait)) * 3.2))
				px.Visible = true
				px.Size = UDim2.fromScale(1 / G + 0.004, (1 + fell) / G + 0.004)
			end)
		end
	end)
	ctx:at(HIT + 0.3, function()
		if bubble then
			bubble:Destroy()
			bubble = nil
		end
	end)
	ctx:during(HIT, LENGTH, function()
		if wound then
			local p = torsoScreen()
			wound.Position = UDim2.fromScale(p.X, p.Y)
		end
	end)
	-- he goes down, and the damage (2026-11-12, the user: "the 9999999 number more accurate to Undertale"): 9999999, seven nines
	-- in the battle's chunky pixel digits, red under a dark rim, hopping up off him and dropping back as the game's do
	local damage: Frame? = nil
	ctx:at(DOWN, function()
		local row = Instance.new("Frame")
		row.BackgroundTransparency = 1
		row.AnchorPoint = Vector2.new(0.5, 1)
		row.Size = UDim2.fromScale(0.3, 0.075)
		local list = Instance.new("UIListLayout")
		list.FillDirection = Enum.FillDirection.Horizontal
		list.Padding = UDim.new(0.018, 0)
		list.HorizontalAlignment = Enum.HorizontalAlignment.Center
		list.Parent = row
		for _ = 1, 7 do
			local d = Instance.new("Frame")
			d.BackgroundTransparency = 1
			d.Size = UDim2.fromScale(0.125, 1)
			d.Parent = row
			pixels(d, NINE, RED, Color3.fromRGB(20, 0, 0))
		end
		row.Parent = ui
		damage = row
	end)
	ctx:during(DOWN, LENGTH, function(t)
		if damage then
			local p = headScreen()
			local u = math.clamp((t - DOWN) / 0.45, 0, 1)
			local hop = math.sin(math.pi * u) * 0.05
			damage.Position = UDim2.fromScale(p.X, math.max(p.Y - 0.06 - hop, 0.16))
		end
	end)
	ctx:sound(HIT + 0.55, "wineDrip", { volume = 0.5 })
	ctx:sound(DOWN, "darkHit", { volume = 0.8, pitch = 1.2 })
	ctx:sound(DOWN + 0.28, "bodyFall", { volume = 0.45 })
end

return { length = LENGTH, build = build }
