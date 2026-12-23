-- The Final Page (the Coven's shop win, 16.4 s; rebuilt 2026-12-23, the owner's mark of 2026-12-22): the door is being broken
-- down and there is one line left in the book. They take their time, and write "Everyone at the door".
-- The acting, the cameras and what moves are the shot WinFinalPage (art/scripts/cinema/shots/win_final_page.py), played in the
-- study of the cutscene sets (maps/venues/sets/writer.py); the writing, the flames, the agents' torches, the dust, the storm and
-- the sounds are here. The "victim" of the scene is its star: the winner.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")

local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local Motion = require(script.Parent.Parent.Parent.UI.Core.Motion)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Shared = ReplicatedStorage:WaitForChild("Shared")
local ManualBook = require(Shared:WaitForChild("ManualBook"))
local Venues = require(Shared:WaitForChild("Venues"))
local WinCuts = require(Shared:WaitForChild("Cinema"):WaitForChild("WinCuts")) :: any
local WorldFont = require(Shared:WaitForChild("WorldFont"))
local Vfx = require(script.Parent.Parent.Vfx)

local SHOT = "WinFinalPage"
-- (as in win_final_page.py: the study, the moments)
local ROOM = Venues.SETS + Vector3.new(0, 0, 70)
local BANGS = { 0.95, 2.15, 4.2, 5.55 }
local KICK, FLAT, F, DOT, SHUT, BLOW = 7.2, 7.62, 10, 10.62, 13.05, 15.45
local FALLS = { 12.02, 12.12, 12.26 }
local STOPS = { 9.75, 9.95, 9.85 }
local GO = 7.72
local CANDLES = { Vector3.new(-2.8, 4.13, -3.35), Vector3.new(2.55, 4.13, -3), Vector3.new(-2.45, 4.13, -1.95) }
local LIVES = 3 -- (the one that is still burning at the end)
-- how much of the last line is written when (told() in win_final_page.py, whose nib is at the end of it)
local TOLD = {
	{ 3.25, 0 },
	{ 4.2, 0.3 },
	{ 4.5, 0.3 },
	{ 5, 0.42 },
	{ 8.7, 0.65 },
	{ F, 0.78 },
	{ DOT - 0.16, 1 },
}
local LINE = "Everyone at the door"
local WIDE = 0.86 -- studs the line runs on the page
local PIXELS = 400
local INK = Color3.fromRGB(24, 20, 22)
-- (nobody of this case: the page was full before it)
local NAMES = {
	"Harold Finch-Moss",
	"Greta Ohlund",
	"Tomas Reyel",
	"Ines Carraway",
	"Dimitri Vance",
	"Old Mr. Abernathy",
	"Colette Marsh",
	"Rufus Tanaka",
	"Wilhelmina Stroud",
	"Oskar Lindqvist",
	"Peregrine Holt",
	"Yusuf Adler",
	"Marguerite Sloane",
	"Bram Hollis",
	"Nadia Petrova",
	"Cornelius Webb",
	"The man at the gate",
}
local TORCH = Color3.fromRGB(226, 236, 255)
local DUST = Color3.fromRGB(150, 134, 114)

local function told(t: number): number
	for k = 2, #TOLD do
		local a, b = TOLD[k - 1], TOLD[k]
		if t < b[1] then
			return a[2] + (b[2] - a[2]) * math.clamp((t - a[1]) / (b[1] - a[1]), 0, 1)
		end
	end
	return 1
end

local function build(ctx)
	local agents: { [number]: Model } = {}
	local dropped: { Instance } = {}
	local gui: SurfaceGui? = nil
	local last: Frame? = nil
	local stop: TextLabel? = nil
	local reach = 0
	local over = false
	local quiet = Motion.isReduced()
	table.insert(ctx.cleanups, function()
		over = true
	end)

	-- The page: seventeen names, and the ruled line under them.
	local function page(book: Model)
		local sheet, rule = ManualBook.page(book), ManualBook.rule(book)
		if not sheet or not rule then
			return
		end
		local g = Instance.new("SurfaceGui")
		g.Face = Enum.NormalId.Front
		g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		g.PixelsPerStud = PIXELS
		g.LightInfluence = 1
		g.Parent = sheet
		gui = g
		local pitch = rule.pitch * PIXELS
		local left = (rule.margin + 0.07) * PIXELS
		local function line(row: number, text: string, size: number): (Frame, TextLabel)
			local clip = Instance.new("Frame")
			clip.BackgroundTransparency = 1
			clip.ClipsDescendants = true
			clip.Position = UDim2.fromOffset(left, (rule.first + row * rule.pitch) * PIXELS - pitch * 1.42)
			clip.Size = UDim2.fromOffset((rule.size.X - rule.margin - 0.1) * PIXELS, pitch * 1.8)
			clip.Parent = g
			local label = Instance.new("TextLabel")
			label.BackgroundTransparency = 1
			label.Size = UDim2.new(0, rule.size.X * PIXELS, 1, 0)
			label.FontFace = WorldFont.hand()
			label.Text = text
			label.TextSize = size
			label.TextColor3 = INK
			label.TextXAlignment = Enum.TextXAlignment.Left
			label.Parent = clip
			return clip, label
		end
		for k, name in ipairs(NAMES) do
			line(k - 1, name, math.floor(pitch * (0.84 + 0.06 * math.sin(k * 2.7))))
		end
		local clip, label = line(#NAMES, LINE, math.floor(pitch * 0.95))
		-- (as wide as the pen runs)
		local size = math.floor(pitch * 0.95)
		local function wide(at: number): number
			local ask = Instance.new("GetTextBoundsParams")
			ask.Text = LINE
			ask.Font = label.FontFace
			ask.Size = at
			ask.Width = 4000
			local ok, bounds = pcall(TextService.GetTextBoundsAsync, TextService, ask)
			return if ok then bounds.X else at * 7.6
		end
		size = math.clamp(math.floor(size * WIDE * PIXELS / wide(size)), 10, math.floor(pitch * 1.3))
		label.TextSize = size
		reach = wide(size) + 4
		clip.Size = UDim2.fromOffset(0, pitch * 1.8)
		last = clip
		local full, dotLabel = line(#NAMES, ".", label.TextSize)
		full.Position += UDim2.fromOffset(reach - 3, 0)
		dotLabel.Visible = false
		stop = dotLabel
	end

	task.spawn(function()
		ShotPlayer.play(SHOT, {
			at = ctx.zero,
			cast = if ctx.victim then { victim = ctx.victim } else nil,
			onActor = function(slot: string, model: Model)
				local k = tonumber(string.sub(slot, 7)) -- ("agent:1")
				if k then
					agents[k] = model
				end
			end,
			onProp = function(name: string, model: Instance)
				if name == "HallTorch" then
					table.insert(dropped, model)
				elseif name == ManualBook.KEY and model:IsA("Model") then
					task.spawn(page, model)
				end
			end,
			stop = function()
				return over
			end,
		})
	end)

	ctx:during(3.2, F + 1.4, function(t)
		if last then
			last.Size = UDim2.new(0, reach * told(t), 0, last.Size.Y.Offset)
		end
		if stop then
			stop.Visible = t >= DOT
		end
	end)
	ctx:at(SHUT - 0.08, function()
		if gui then
			gui.Enabled = false
		end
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

	-- The candles: they shiver at every blow; the door coming down puts out all but one.
	local flames = {}
	for k, at in ipairs(CANDLES) do
		local wick = Vfx.Emit.point(CFrame.new(ROOM + at))
		wick.Parent = ctx.stage.folder
		flames[k] = Vfx.Recipes.flame(wick, { kind = "candle", scale = 0.36, light = false })
	end
	table.insert(ctx.cleanups, function()
		for _, flame in ipairs(flames) do
			flame.destroy()
		end
	end)
	for k, t in ipairs(BANGS) do
		ctx:at(t + 0.03, function()
			for _, flame in ipairs(flames) do
				flame.set(0.72 - 0.07 * k, 0.05)
			end
		end)
		ctx:at(t + 0.16, function()
			for _, flame in ipairs(flames) do
				flame.set(1, 0.3)
			end
		end)
	end
	ctx:at(FLAT + 0.05, function()
		for k, flame in ipairs(flames) do
			if k == LIVES then
				flame.set(0.3, 0.06)
			else
				flame.out()
			end
		end
	end)
	ctx:at(FLAT + 0.4, function()
		flames[LIVES].set(1, 0.7)
	end)
	ctx:at(BLOW, function()
		flames[LIVES].out()
	end)

	-- Dust: out of the frame at every blow, off the boards when the door lands, splinters with it.
	local function puff(at: Vector3, count: number, size: number, speed: number, box: Vector3?)
		local spec = {
			tex = "VfxDust",
			color = DUST,
			size = { { 0, size * 0.4 }, { 1, size * 1.6 } },
			alpha = { { 0, 0.6 }, { 1, 1 } },
			life = { 0.6, 1.4 },
			speed = { speed * 0.3, speed },
			drag = 4,
			spread = 85,
			rot = { 0, 360 },
			light = 0,
			lit = 1,
		}
		Vfx.Emit.burst(ROOM + at, spec, count, box)
	end
	local function splinters(at: Vector3, count: number, speed: number)
		Vfx.Emit.burst(ROOM + at, {
			tex = "VfxShards",
			color = Color3.fromRGB(196, 152, 104),
			size = { { 0, 0.22 }, { 1, 0.16 } },
			alpha = { { 0, 0 }, { 0.8, 0 }, { 1, 1 } },
			life = { 0.7, 1.2 },
			speed = { speed * 0.4, speed },
			accel = Vector3.new(0, -26, 0),
			spread = 70,
			rot = { 0, 360 },
			spin = { -400, 400 },
			light = 0,
			lit = 1,
		}, count)
	end
	for k, t in ipairs(BANGS) do
		ctx:at(t, function()
			puff(Vector3.new(0, 8.6, 7.9), 5 + 2 * k, 0.8, 3, Vector3.new(4, 0.2, 0.3))
			if k >= 3 then
				splinters(Vector3.new(0.7, 4.6, 7.8), 4 * k, 12)
			end
		end)
	end
	ctx:at(KICK, function()
		splinters(Vector3.new(-1.8, 5, 7.7), 16, 16)
	end)
	ctx:at(FLAT, function()
		puff(Vector3.new(0, 0.3, 3.4), 22, 1.7, 13, Vector3.new(4.6, 0.2, 8))
		splinters(Vector3.new(0, 0.6, 2), 10, 13)
	end)
	for k = 1, 3 do
		ctx:at(FALLS[k] + 0.58, function()
			local torso = agents[k] and ctx:limb(agents[k], "Torso")
			if torso then
				puff(torso.Position - ROOM - Vector3.new(0, 0.3, 0), 6, 1.1, 5)
			end
		end)
	end

	-- The agents' torches: a cone of cold light from each, in the hand and then where it rolls to.
	for k = 1, 3 do
		local glass = Vfx.Emit.point(CFrame.new(ROOM), Vector3.new(0.42, 0.42, 0.05))
		glass.Material = Enum.Material.Neon
		glass.Color = TORCH
		glass.Transparency = 0
		glass.CastShadow = false
		glass.CFrame = CFrame.new(ROOM + Vector3.new(0, -20, 0))
		glass.Parent = ctx.stage.folder
		local spot = Instance.new("SpotLight")
		spot.Face = Enum.NormalId.Front
		spot.Angle = 52
		spot.Range = 34
		spot.Brightness = 3
		spot.Color = TORCH
		spot.Shadows = false
		spot.Enabled = false
		spot.Parent = glass
		local shaft, unshaft = nil, nil
		ctx:at(KICK, function()
			spot.Enabled = true
			shaft, unshaft = Vfx.Beams.line(Vector3.zero, Vector3.new(0, 0, 1), {
				tex = "VfxGlow",
				color = TORCH,
				width = 0.45,
				width1 = 4.6,
				light = 1,
				bright = 0.45,
				alpha = NumberSequence.new({
					NumberSequenceKeypoint.new(0, 0.6),
					NumberSequenceKeypoint.new(0.5, 0.88),
					NumberSequenceKeypoint.new(1, 1),
				}),
				segments = 6,
			})
		end)
		table.insert(ctx.cleanups, function()
			if unshaft then
				unshaft(0)
			end
		end)
		ctx:during(KICK, ctx.length, function(t)
			local at: CFrame? = nil
			if t < FALLS[k] + 0.12 then
				local arm = agents[k] and ctx:limb(agents[k], if k == 1 then "Left Arm" else "Right Arm")
				at = if arm then arm.CFrame * CFrame.new(0, -2.06, -0.1) * CFrame.Angles(math.rad(-90), 0, 0) else nil
			else
				local model = dropped[k]
				if model and model:IsA("PVInstance") then
					at = (model :: PVInstance):GetPivot() * CFrame.new(0, 0, -0.76)
				end
			end
			if at then
				glass.CFrame = at
				if shaft then
					local a0, a1 = shaft.Attachment0, shaft.Attachment1
					if a0 and a1 then
						a0.WorldPosition = at.Position
						a1.WorldPosition = at.Position + at.LookVector * 9
					end
				end
			end
		end)
	end

	-- The storm: one flash in the window once the candle is out.
	ctx:at(BLOW + 0.42, function()
		if quiet then
			return
		end
		local sky = Vfx.Emit.point(CFrame.lookAt(ROOM + Vector3.new(1.5, 8.5, -9.2), ROOM + Vector3.new(0, 3.5, 2)))
		sky.Parent = ctx.stage.folder
		local flash = Instance.new("SpotLight")
		flash.Face = Enum.NormalId.Front
		flash.Angle = 110
		flash.Range = 40
		flash.Brightness = 5
		flash.Color = Color3.fromRGB(196, 212, 255)
		flash.Parent = sky
		ctx:tween(flash, 0.4, { Brightness = 0 }, Enum.EasingStyle.Quad)
	end)

	-- Sounds
	until_(0, ctx.length - 0.35, "pageStorm", nil, 0.3)
	until_(0, BANGS[1], "penScratch", { volume = 4 }, 0.04)
	until_(1.5, BANGS[2], "penScratch", { volume = 4 }, 0.04)
	sound(2.74, "pageInk")
	until_(3.25, BANGS[3], "penScratch", { volume = 5 }, 0.04)
	until_(4.5, BANGS[4], "penScratch", { volume = 5 }, 0.04)
	until_(6.7, KICK, "penScratch", { volume = 4 }, 0.04)
	until_(7.95, F, "penScratch", { volume = 4 }, 0.04)
	until_(F, DOT - 0.16, "penScratch", { volume = 6 }, 0.04)
	for k, t in ipairs(BANGS) do
		sound(t - 0.02, "pageBang", { volume = 0.75 + 0.1 * k, pitch = 1.04 - 0.05 * k })
		sound(t + 0.03, "pageRattle", { volume = 0.6 + 0.1 * k })
	end
	sound(BANGS[4], "pageSplit", { volume = 0.7 })
	sound(KICK - 0.02, "pageSplit")
	sound(FLAT - 0.02, "pageCrash")
	for k = 1, 3 do -- (boots over the door, and stopped)
		for step = 0, 6 do
			local t = GO + 0.08 * k + step * 0.27
			if t < STOPS[k] - 0.05 then
				sound(t, "pageBoot", { pitch = 0.9 + 0.07 * k + 0.03 * (step % 2), volume = 0.75 })
			end
		end
	end
	sound(DOT, "penStop")
	sound(FALLS[1] - 0.02, "pageDrop")
	for k = 1, 3 do
		sound(FALLS[k] + 0.22, "pageFall", { pitch = 0.94 + 0.05 * k, volume = 0.6 })
		sound(FALLS[k] + 0.56, "bodyFall", { pitch = 0.92 + 0.06 * k, volume = 0.8 })
	end
	sound(FALLS[1] + 0.4, "darkDrop", { volume = 0.7 })
	sound(SHUT - 0.02, "bookShut", { volume = 1.2 })
	sound(BLOW - 0.12, "pageBlow")
	sound(BLOW + 0.5, "winThunder", { volume = 0.6 })
end

return { length = WinCuts.finalPage.length, closes = false, build = build, shot = SHOT, room = true }
