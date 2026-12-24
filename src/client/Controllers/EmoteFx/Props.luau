-- The prop emotes' accents (S12): the bat, the blindfold, the towers, the strawberry, the phone, the Manual,
-- the apple toss, the chocolate, the forty seconds. Moved unchanged from the old one-file
-- Controllers/EmoteFx.luau (V2.1).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local ManualBook = require(Shared:WaitForChild("ManualBook"))
local Create = require(Shared:WaitForChild("Create"))
local Vfx = require(script.Parent.Parent.Parent.Presentation.Vfx)
local Fresh = require(script.Parent.Parent.Parent.Presentation.Vfx.Fresh)
local Palette = require(script.Parent.Parent.Parent.Presentation.Vfx.Palette)
local Motion = require(script.Parent.Parent.Parent.UI.Core.Motion)

local Common = require(script.Parent.Shared)
local nothing = Common.nothing
local floorUnder = Common.floorUnder
local mine = Common.mine
local CRIMSON = Common.CRIMSON
local after = Common.after
local onBeats = Common.onBeats
local burst = Common.burst
local pieces = Common.pieces
local accent = Common.accent

type Fx = Common.Fx

local FX: { [string]: Fx } = {}

-- The prop emotes' accents (S12) -------------------------------------------------------------------------------

-- On the new kit (the VFX kit). One sentence: three knocks on the head
-- and then one from on high that breaks the dawn over the floor, warm light and a ring of dust (motif: wood, dust, dawn light).
-- The five moments, by the clip (knocks at 0.75, 1.25 and 1.75 s, the big one at 2.55 s):
--   gather    2.29 to 2.55 s  specks of warm light drawn in to where the bat will land
--   hit       0.75, 1.25, 1.75 s the knock: a white-hot star on the bat tip, wood chips, a dust puff (Fresh.tap, small)
--             2.55 s             the blow from on high: a warm blow on the floor with its white core, star and ring (Fresh.impact, sharp), the light
--   body      2.55 s on       the dark puff laid over, the floor's chips thrown, a roll of dust out round him, the cracks
--   break-up  2.6 to 3.4 s    the chips fall, the roll thins out
--   residue   3 to 5 s        warm ash hanging in the dawn light and one thread of smoke
local DAWN = Palette.pair(Color3.fromRGB(255, 170, 90), Color3.fromRGB(255, 205, 140))
local BONK_LEAD = 0.26
FX.preDawnBonk = function(character, preview)
	local root = character:FindFirstChild("HumanoidRootPart")
	if preview or not root then
		return nothing
	end
	local gone = false
	local function over()
		return gone
	end
	local function knock(big: boolean)
		local arm = character:FindFirstChild("Right Arm")
		if arm and arm:IsA("BasePart") then
			local tip = (arm.CFrame * CFrame.new(0, -1.0, -1.6)).Position
			-- (the big blow's own chips come from Fresh.impact; under Reduce motion it is skipped, so the bat's chips stay)
			if not big or Motion.isReduced() then
				Common.pieces(tip, Color3.fromRGB(170, 120, 70), if big then 12 else 7, 0.22, 7)
			end
			if not big then
				Fresh.tap(tip, { ramp = DAWN, scale = 0.7, sparks = 5, lite = true, light = false, lead = 0.04 })
			end
		end
	end
	for _, t in ipairs({ 0.75, 1.25, 1.75 }) do
		after(root, over, t, function()
			knock(false)
		end)
	end
	if not Motion.isReduced() then
		-- (the blow lands on 2.55 s: the call comes BONK_LEAD earlier, so its gather draws in before the beat)
		after(root, over, 2.55 - BONK_LEAD, function()
			local ground =
				floorUnder((root :: BasePart).Position + (root :: BasePart).CFrame.LookVector * 1.6, character)
			Fresh.impact(CFrame.new(ground), {
				style = "sharp",
				ramp = DAWN,
				scale = 1.0,
				ground = true,
				lead = BONK_LEAD,
			})
		end)
	end
	after(root, over, 2.55, function()
		knock(true)
	end)
	return function()
		gone = true
	end
end

-- Blindfold Lift. Waiting: Gojo's Infinity, things drifting in and stopping dead at a bubble nobody sees (Fresh/Infinity). The
-- LIFT: the eyes light and a window of starry void opens behind him, then snaps shut (Fresh/Void).
local BLUE = Palette.pair(Color3.fromRGB(90, 170, 255), Color3.fromRGB(220, 240, 255))
FX.blindfoldLift = function(character, preview)
	local root = character:FindFirstChild("HumanoidRootPart")
	if preview or not root or not root:IsA("BasePart") then
		return nothing
	end
	return Fresh.infinity(root, { ramp = BLUE, particles = not Vfx.quiet() }).stop
end

FX.blindfoldLiftUp = function(character, preview)
	local head = character:FindFirstChild("Head")
	local root = character:FindFirstChild("HumanoidRootPart")
	if not head or not head:IsA("BasePart") or not root or not root:IsA("BasePart") then
		return nothing
	end
	-- (the eyes are there from the start, unlit, and light as the blindfold goes up at 0.9 s)
	local eyes: { BasePart } = {}
	for _, side in ipairs({ -0.2, 0.2 }) do
		local eye = Create("Part", {
			Name = "EmoteEyes",
			Size = Vector3.new(0.22, 0.13, 0.06),
			Color = BLUE[1],
			Material = Enum.Material.Neon,
			Transparency = 1,
			CanCollide = false,
			CanQuery = false,
			CanTouch = false,
			Massless = true,
			CastShadow = false,
			CFrame = head.CFrame * CFrame.new(side, 0.12, -head.Size.Z / 2 - 0.03),
			Parent = character,
		}) :: BasePart
		eye:SetAttribute("DGEmote", true)
		Create("WeldConstraint", { Part0 = head, Part1 = eye, Parent = eye })
		table.insert(eyes, eye)
	end
	local gone = false
	after(
		head,
		function()
			return gone
		end,
		0.9,
		function()
			for _, eye in ipairs(eyes) do
				eye.Transparency = 0
			end
			if not preview then
				Create("PointLight", {
					Color = BLUE[2],
					Range = 9,
					Brightness = if Motion.isReduced() then 1.2 else 3,
					Shadows = false,
					Parent = eyes[1],
				})
			end
		end
	)
	local window: { stop: () -> () }? = nil
	if not preview then
		window = Fresh.void(root, eyes, {
			ramp = BLUE,
			particles = not Vfx.quiet(),
			own = Common.mine(character),
			lead = 0.9,
		})
	end
	return function()
		gone = true
		if window then
			window.stop()
		end
		for _, eye in ipairs(eyes) do
			eye:Destroy()
		end
	end
end

-- The Dice Tower. One sentence: each die set down clicks with a cold white star on its face and the tower, when it falls,
-- throws up a puff of dust (motif: dice, pale light). The five moments, by the clip (dice at 0.9 to 4.6 s, the topple 1.6 s
-- after ADD ONE):
--   gather    none (the die is already coming down by the clip's own hand)
--   hit       each die (0.1 s after its time, as before): a four-point star, a ring and a few sparks on its top (Fresh.tap)
--   body      the topple (ADD ONE, one time in two): a soft pale blow on the floor, dust rolling out (Fresh.impact, soft)
--   break-up  the dust thins out and the sparks fall
--   residue   a faint thread of smoke and a few flakes where the tower stood, 2 to 3 s
local DICE = Palette.pair(Color3.fromRGB(232, 236, 250), Color3.fromRGB(255, 255, 255))
-- The Sugar Tower. One sentence:
-- each sugar cube set down catches the light with a small crystal glint and the first with a bigger two-star one, and when the tower
-- comes down a soft blow and a puff of white dust fly (motif: sugar crystals, pale light; the dice's is a click).
--   gather    the first cube's glint draws specks in (0.2 s) before it lands
--   hit       each cube (0.1 s after its time): a small white-blue star and sparks (Fresh.tap, lite); the first a two-star glint (Fresh.glint)
--   body      the topple (ADD ONE, one time in two): a soft pale blow on the floor, dust rolling out (Fresh.impact soft, in the sugar white)
--   break-up  the sparks fall and the dust thins out
--   residue   a faint haze and the last grains lying on the floor, 2 to 3 s
local SUGAR_RAMP = Palette.pair(Color3.fromRGB(214, 224, 255), Color3.fromRGB(255, 255, 255))
local function towerFx(at: { number }, base: Vector3, step: number, topple: number?, sugar: boolean?): Fx
	return function(character, preview)
		local root = character:FindFirstChild("HumanoidRootPart")
		if preview or not root or not root:IsA("BasePart") then
			return nothing
		end
		local gone = false
		local function over()
			return gone
		end
		local floor = floorUnder(root.Position, character)
		local look = root.CFrame.LookVector
		local yaw = math.atan2(-look.X, -look.Z)
		local foot = CFrame.new(floor) * CFrame.Angles(0, yaw, 0) * CFrame.new(base)
		for k, t in ipairs(at) do
			-- (the first cube of a tower, or the one added, lands with the two-star glint and its gather; the rest with a small star)
			local first = sugar == true and k == 1
			local lead = if first then 0.2 else 0.06
			after(root, over, t + 0.1 - lead, function()
				local top = (foot * CFrame.new(0, step * (k - 0.5), 0)).Position
				if sugar == true then
					if first then
						Fresh.glint(top, { ramp = SUGAR_RAMP, scale = 0.55, lead = lead })
					else
						Fresh.tap(top, { ramp = SUGAR_RAMP, scale = 0.45, lite = true, sparks = 5, lead = lead })
					end
					return
				end
				Fresh.tap(top, { ramp = DICE, scale = 0.55, sparks = 4, lead = 0.06 })
			end)
		end
		if topple then
			after(root, over, topple + 0.3, function()
				Fresh.impact(CFrame.new(floor + Vector3.new(0, 0.05, 0)) * foot.Rotation, {
					style = "soft",
					ramp = if sugar == true then SUGAR_RAMP else DICE,
					scale = 0.55,
					ground = true,
					lead = 0.04,
				})
			end)
		end
		return function()
			gone = true
		end
	end
end
FX.sugarTower = towerFx({ 1.0, 1.8, 2.6, 3.4, 4.6 }, Vector3.new(1.45, 0, -0.7), 0.42, nil, true)
FX.sugarTowerAdd = towerFx({ 1.3 }, Vector3.new(1.45, 2.1, -0.7), 0.42, nil, true)
FX.sugarTowerTopple = towerFx({ 1.3 }, Vector3.new(1.45, 2.1, -0.7), 0.42, 1.6, true)
FX.diceTower = towerFx({ 0.9, 1.6, 2.3, 3.0, 3.7, 4.6 }, Vector3.new(-0.05, 0, -1.35), 0.42)
FX.diceTowerAdd = towerFx({ 1.3 }, Vector3.new(-0.05, 2.52, -1.35), 0.42)
FX.diceTowerTopple = towerFx({ 1.3 }, Vector3.new(-0.05, 2.52, -1.35), 0.42, 1.6)

-- On the new kit (the VFX kit). One sentence: a strawberry plucked and
-- bitten, a pink sparkle where it is picked and a pink burst of juice where it is eaten (motif: sugar and fruit, sweet pink light).
-- The five moments (the clip loops every 4 s):
--   gather    0.88 to 1.0 s and 2.68 to 2.8 s  specks of pink drawn in to the strawberry
--   hit       1.0 s (picked): a two-star pink glint with a light (Fresh.glint); 2.8 s (eaten): a pink star and a burst of juice (Fresh.tap + Fresh.smokePuff)
--   body      the stars close, the juice rolls up
--   break-up  the juice thins out
--   residue   a faint pink mist and a few drifting specks for 2 s
local BERRY = Palette.pair(Color3.fromRGB(255, 120, 150), Color3.fromRGB(255, 214, 226))
local BERRY_LEAD = 0.12
FX.strawberryOnTop = function(character, preview, phase)
	local root = character:FindFirstChild("HumanoidRootPart")
	if preview or not root then
		return nothing
	end
	local gone = false
	onBeats(
		root,
		function()
			return gone
		end,
		4.0,
		{ 1.0 - BERRY_LEAD, 2.8 - BERRY_LEAD },
		phase,
		function(at)
			local arm = character:FindFirstChild("Right Arm")
			if not arm or not arm:IsA("BasePart") then
				return
			end
			local pos = (arm.CFrame * CFrame.new(0, -1.15, -0.12)).Position
			if at < 2 then
				Fresh.glint(pos, { ramp = BERRY, scale = 0.7, lead = BERRY_LEAD })
			else
				Fresh.tap(pos, { ramp = BERRY, scale = 0.6, gather = true, lite = true, sparks = 8, lead = BERRY_LEAD })
				Fresh.smokePuff(pos, { ramp = BERRY, scale = 0.3, rise = 1.0, lead = BERRY_LEAD })
			end
		end
	)
	return function()
		gone = true
	end
end

-- Two-Finger Grip: the phone's screen lights the face.
FX.twoFingerGrip = function(character, preview)
	local arm = character:FindFirstChild("Right Arm")
	if preview or not arm or not arm:IsA("BasePart") then
		return nothing
	end
	local at = Create("Attachment", { Name = "EmoteScreen", Position = Vector3.new(0, -1.6, -0.3), Parent = arm })
	at:SetAttribute("DGEmote", true)
	Create("PointLight", {
		Color = Color3.fromRGB(200, 225, 255),
		Range = 5,
		Brightness = 1.6,
		Shadows = false,
		Parent = at,
	})
	-- (the screen's own cold glow in the dark)
	Vfx.Emit
		.make(at, {
			tex = "VfxGlow",
			color = Color3.fromRGB(190, 215, 255),
			size = 1.6,
			alpha = { { 0, 1 }, { 0.05, 0.55 }, { 0.95, 0.55 }, { 1, 1 } },
			life = 4,
			rate = 1 / 3.8,
			locked = true,
			light = 1,
			bright = 0.7,
		})
		:Emit(1)
	return function()
		at:Destroy()
	end
end

-- Furious Scribbling: shavings of paper scratched up off the page by the pen, and on the Manual's open page the
-- name being written, stroke by stroke, line by line (the page the game writes on: ManualBook.page).
-- The Death's Manual held in the hand (a rigged book among the emote's props).
local function heldManual(character: Model): Model?
	for _, item in ipairs(character:GetChildren()) do
		if item:IsA("Model") and item.Name == "EmoteProp" and item:GetAttribute("ManualScale") ~= nil then
			return item
		end
	end
	return nil
end

local function scribbleOn(character: Model, gone: () -> boolean, strokes: number, every: number, red: boolean?)
	task.spawn(function()
		local book: Model? = nil
		for _ = 1, 20 do
			book = heldManual(character)
			if book or gone() then
				break
			end
			task.wait(0.05)
		end
		if not book or gone() then
			return
		end
		local sheet = ManualBook.page(book)
		local rule = ManualBook.rule(book)
		if not sheet or not rule then
			return
		end
		local gui = Create("SurfaceGui", {
			Name = "EmoteScribble",
			Face = Enum.NormalId.Front,
			SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud,
			PixelsPerStud = 60,
			LightInfluence = 0.6,
			Parent = sheet,
		}) :: SurfaceGui
		local random = Random.new(7)
		for k = 0, strokes - 1 do
			if gone() or not gui.Parent then
				return
			end
			local row = math.floor(k / 4) % rule.count
			local col = k % 4
			local y = (rule.first + rule.pitch * row) / rule.size.Y
			local x0 = rule.margin / rule.size.X
			local w = (1 - 2 * x0) / 4
			Create("Frame", {
				BackgroundColor3 = if red then Color3.fromRGB(180, 20, 30) else Color3.fromRGB(14, 12, 16),
				BorderSizePixel = 0,
				AnchorPoint = Vector2.new(0, 0.5),
				Position = UDim2.fromScale(x0 + w * col, y),
				Size = UDim2.new(w * random:NextNumber(0.55, 0.95), 0, 0, if red then 6 else 3),
				Rotation = random:NextNumber(-3, 3),
				Parent = gui,
			})
			task.wait(every)
		end
	end)
end

FX.furiousScribbling = function(character, preview)
	local arm = character:FindFirstChild("Right Arm")
	if not arm or not arm:IsA("BasePart") then
		return nothing
	end
	local gone = false
	local function over()
		return gone
	end
	scribbleOn(character, over, 60, 0.2)
	if not preview then
		onBeats(arm, over, 2.4, { 0.4, 1.2, 2.0 }, nil, function()
			pieces((arm.CFrame * CFrame.new(0, -1.6, -0.3)).Position, Color3.fromRGB(236, 226, 200), 4, 0.1, 2.5)
		end)
	end
	return function()
		gone = true
	end
end

-- WRITE IT: the name written huge in red, the slash flaring red across the page with a spray of red sparks.
FX.furiousScribblingSlash = function(character, preview)
	local arm = character:FindFirstChild("Right Arm")
	if not arm or not arm:IsA("BasePart") then
		return nothing
	end
	local gone = false
	local function over()
		return gone
	end
	scribbleOn(character, over, 4, 0.18, true)
	after(arm, over, 1.2, function()
		if preview then
			return
		end
		local tip = (arm.CFrame * CFrame.new(0, -1.6, -0.3)).Position
		burst(tip, {
			color = ColorSequence.new(CRIMSON),
			count = if Motion.isReduced() then 6 else 16,
			size = 0.18,
			speed = NumberRange.new(3, 6),
			life = NumberRange.new(0.3, 0.6),
			spread = 120,
			gravity = 12,
			light = 0.6,
		})
		if not Motion.isReduced() then
			-- (the stroke itself: a red slash flaring across the page, a star at the pen)
			Vfx.Emit.burst(CFrame.lookAt(tip, tip + arm.CFrame.LookVector), {
				{
					{
						tex = "VfxSlash",
						color = { { 0, Color3.fromRGB(255, 120, 120) }, { 1, CRIMSON } },
						size = { { 0, 1.2 }, { 0.2, 3.2 }, { 1, 3.6 } },
						alpha = { { 0, 0 }, { 0.5, 0.25 }, { 1, 1 } },
						life = 0.28,
						rot = { -30, -10 },
						light = 0.5,
						bright = 1.3,
						z = 1,
					},
					1,
				},
				{
					{
						tex = "VfxFlare",
						color = Color3.fromRGB(255, 200, 200),
						size = { { 0, 0.3 }, { 0.25, 2.2 }, { 1, 0 } },
						life = 0.22,
						rot = { 0, 360 },
						bright = 1.5,
						z = 1.2,
					},
					1,
				},
			})
			local flare = Create("Part", {
				Name = "EmoteFlare",
				Size = Vector3.new(0.2, 0.2, 0.2),
				CFrame = CFrame.new(tip),
				Transparency = 1,
				Anchored = true,
				CanCollide = false,
				CanQuery = false,
				CanTouch = false,
				Parent = workspace.CurrentCamera,
			}) :: BasePart
			local light =
				Create("PointLight", { Color = CRIMSON, Range = 9, Brightness = 6, Parent = flare }) :: PointLight
			TweenService:Create(light, TweenInfo.new(0.6, Enum.EasingStyle.Quad), { Brightness = 0 }):Play()
			task.delay(0.7, function()
				flare:Destroy()
			end)
		end
	end)
	return function()
		gone = true
	end
end

-- TOSS: the apple is taken at the top of its flight by an unseen death god, in a puff of black feathers.
local FEATHERS = ColorSequence.new(Color3.fromRGB(16, 14, 18), Color3.fromRGB(40, 36, 44))
FX.appleTossThrow = accent(2.0, { 1.15 }, function(character)
	local root = character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		-- (where the apple's flight peaks: thrown 7 studs up off the raised hand)
		local peak = (root.CFrame * CFrame.new(1.4, 8.5, -0.6)).Position
		Vfx.Emit.burst(peak, {
			{
				{
					tex = "VfxFeather",
					color = FEATHERS,
					light = 0,
					lit = 0.6,
					size = { { 0, 0.45 }, { 1, 0.38 } },
					alpha = { { 0, 0 }, { 0.8, 0.1 }, { 1, 1 } },
					life = { 1.2, 2 },
					speed = { 2, 5 },
					spread = 180,
					accel = Vector3.new(0, -3, 0),
					drag = 2.5,
					rot = { 0, 360 },
					spin = { -200, 200 },
				},
				14,
			},
			{
				{
					tex = "VfxSmoke",
					grid = 8,
					mode = "OneShot",
					color = Color3.fromRGB(16, 14, 18),
					light = 0,
					lit = 0.3,
					size = { { 0, 1 }, { 1, 2.8 } },
					alpha = { { 0, 0.35 }, { 0.6, 0.55 }, { 1, 1 } },
					life = { 0.7, 1.1 },
					speed = { 1.5, 3.5 },
					drag = 3,
					spread = 180,
					rot = { 0, 360 },
					spin = { -40, 40 },
				},
				5,
			},
		})
	end
end)

-- Chocolate Snap: crumbs of chocolate off each bite.
FX.chocolateSnap = accent(3.2, { 0.75, 1.95 }, function(character)
	local head = character:FindFirstChild("Head")
	if head and head:IsA("BasePart") then
		pieces(
			(head.CFrame * CFrame.new(0.2, -0.3, -0.7)).Position,
			Color3.fromRGB(96, 58, 36),
			10,
			0.16,
			6,
			head.CFrame.LookVector
		)
	end
end)

-- Forty Seconds: at forty (3.45 s) a red pulse rings out from him, a heartbeat.
FX.fortySeconds = function(character, preview)
	local root = character:FindFirstChild("HumanoidRootPart")
	if preview or not root or not root:IsA("BasePart") then
		return nothing
	end
	local gone = false
	after(
		root,
		function()
			return gone
		end,
		3.45,
		function()
			-- (a heartbeat: two red pulses out across the floor, lub and dub, a red glow under him beating with them,
			-- the light throbbing; his own screen kicks with each beat)
			local floor = floorUnder(root.Position, character)
			local calm = Motion.isReduced()
			local own = mine(character)
			for k, beat in ipairs({ 0, 0.28 }) do
				Vfx.Clock.after(beat, function()
					local strength = if k == 1 then 1 else 0.7
					Vfx.Beams.wave(CFrame.new(floor + Vector3.new(0, 0.08, 0)), 0.8, 14 * strength, 0.9, {
						tex = "VfxRingBand",
						color = Color3.fromRGB(230, 50, 64),
						width = 1.6 * strength,
						light = 0.6,
						bright = 1.2,
					})
					Vfx.Emit.burst(CFrame.new(floor + Vector3.new(0, 0.06, 0)), {
						tex = "VfxGlow",
						color = CRIMSON,
						size = { { 0, 3 }, { 0.2, 8 * strength }, { 1, 9 * strength } },
						alpha = { { 0, 0.2 }, { 1, 1 } },
						life = 0.6,
						speed = 0.001,
						face = "flat",
						light = 0.7,
						bright = 0.9,
					}, 1)
					Vfx.Light.flash(floor + Vector3.new(0, 2, 0), CRIMSON, 16, 3 * strength, 0.4)
					if own and not calm then
						Vfx.Screen.punch(2.5 * strength, 0.2)
					end
				end)
			end
		end
	)
	return function()
		gone = true
	end
end

-- Take the Throne (the VIP's emote, plan 18, 2026-12-01): "a black throne rises from red smoke
-- and you sit looking down on the room". Full colour, crimson, the shop's own look (no ink, no Trail). One sentence: red
-- smoke boils up round the spot, the throne rises out of it (EmoteController raises the prop, 0.3 to 1.8 s), a red-white
-- star flares at its crest as it arrives, he lands on the seat in a ring of red sparks, and embers lift off the stone while he
-- sits; as he hops off the smoke comes back and the throne goes down into it. The five moments, by the clip:
--   gather    0.0 to 0.3 s   the first red smoke on the floor
--   hit       1.8 s           the star at the crest (Fresh.glint) as the throne arrives; 2.95 s the landing (Fresh.impact, soft)
--   body      0.3 to 3.0 s    the smoke bank (Fresh.mist) with its dark layer; 3.0 s on, embers lifting off the throne
--   break-up  6.9 to 8.4 s    the smoke again, the throne sinking into it
--   residue   the embers hang in the air until the end
local THRONE = Palette.pair(Color3.fromRGB(230, 10, 26), Color3.fromRGB(255, 120, 100))
-- (pure reds: the lobby's grade drains anything paler to grey)
local THRONE_SMOKE = { Color3.fromRGB(255, 48, 40), Color3.fromRGB(200, 8, 20), Color3.fromRGB(60, 0, 6) }
FX.takeTheThrone = function(character, preview, phase)
	local root = character:FindFirstChild("HumanoidRootPart")
	if preview or not root or not root:IsA("BasePart") then
		return nothing
	end
	local gone = false
	local began = phase or 0
	local made: { () -> () } = {}
	local function at(seconds: number, fn: () -> ())
		task.delay(math.max(0, seconds - began), function()
			if not gone and root.Parent then
				fn()
			end
		end)
	end
	local floorAt = floorUnder(root.Position, character) + Vector3.new(0, 0.15, 0)
	local calm = Motion.isReduced()
	local quiet = Vfx.quiet()

	-- the smoke boiling out of the floor round the spot, `rate` puffs a second
	local base = Vfx.Emit.point(floorAt + Vector3.new(0, 0.4, 0.2), Vector3.new(6, 0.5, 5))
	table.insert(made, function()
		base:Destroy()
	end)
	local function bank(from: number, to: number, rate: number)
		at(from, function()
			local share = if quiet then 0.35 elseif calm then 0.6 else 1
			local smoke = Fresh.Small.loop(base, {
				{
					tex = "VfxSmokePuff",
					ramp = THRONE_SMOKE,
					size = { { 0, 1.2 }, { 0.3, 3.4 }, { 1, 5 } },
					alpha = { { 0, 1 }, { 0.12, 0.2 }, { 0.6, 0.45 }, { 1, 1 } },
					life = { 2.1, 2.5 },
					speed = { 0.6, 1.8 },
					spread = 25,
					accel = Vector3.new(0, 0.9, 0),
					drag = 0.8,
					rot = { 0, 360 },
					shape = Enum.ParticleEmitterShape.Box,
					light = 0.3,
					lit = 0,
					bright = 1.5,
					rate = rate * share,
				},
				{
					-- (a darker roll under it, laid over)
					tex = "VfxSmokePuff",
					ramp = Fresh.Small.shadow(THRONE_SMOKE),
					size = { { 0, 1.5 }, { 1, 4.4 } },
					alpha = { { 0, 1 }, { 0.2, 0.4 }, { 0.7, 0.65 }, { 1, 1 } },
					life = { 2.1, 2.4 },
					speed = { 0.3, 0.9 },
					drag = 0.8,
					rot = { 0, 360 },
					shape = Enum.ParticleEmitterShape.Box,
					light = 0,
					lit = 0,
					z = -1,
					rate = rate * 0.4 * share,
				},
			})
			table.insert(made, smoke.destroy)
			at(to, smoke.stop)
		end)
	end
	bank(0.05, 2.4, 14)
	bank(2.4, 6.6, 3)
	bank(6.6, 7.1, 9)

	-- red light on the stone: one behind the back, so its edge is cut out of the dark, one low in front, up the plinth
	for _, lamp in ipairs({
		{ at = Vector3.new(0, 6, 2.6), range = 13, bright = 5 },
		{ at = Vector3.new(0, 0.8, -3.6), range = 8, bright = 1.8 },
	}) do
		at(0.2, function()
			local holder = Vfx.Emit.point(floorAt + root.CFrame:VectorToWorldSpace(lamp.at))
			local _, release = Vfx.Light.hold(holder, THRONE[2], lamp.range, lamp.bright, 1.2)
			table.insert(made, function()
				holder:Destroy()
			end)
			at(7.2, function()
				release(1)
			end)
		end)
	end

	-- the throne arrives at its full height (the throne's crest is 8.5 studs up)
	at(1.75, function()
		local crest = floorAt + root.CFrame:VectorToWorldSpace(Vector3.new(0, 8.3, 0.84))
		table.insert(made, Fresh.glint(crest, { ramp = THRONE, scale = 1.8 }))
	end)
	-- he lands on the seat
	at(2.95, function()
		local seat = floorAt + Vector3.new(0, 2.6, 0)
		table.insert(
			made,
			Fresh.Small.tap(seat, { ramp = THRONE, scale = 1.6, sparks = 12, lite = true, light = false })
		)
	end)
	-- embers lifting off the stone while he sits
	if not quiet then
		at(3.0, function()
			local air = Vfx.Emit.point(floorAt + Vector3.new(0, 3.5, 0.2), Vector3.new(3.2, 4, 3))
			local embers = Fresh.Small.loop(air, {
				{
					tex = "VfxAshFlakes",
					ramp = THRONE,
					size = { { 0, 0.22 }, { 1, 0.08 } },
					alpha = { { 0, 1 }, { 0.2, 0.2 }, { 0.8, 0.35 }, { 1, 1 } },
					life = { 2.5, 4 },
					speed = { 0.4, 1.1 },
					spread = 30,
					accel = Vector3.new(0, 0.9, 0),
					rot = { 0, 360 },
					spin = { -40, 40 },
					shape = Enum.ParticleEmitterShape.Box,
					light = 0.7,
					lit = 0.3,
					bright = 1.6,
					rate = if calm then 3 else 9,
				},
			})
			table.insert(made, function()
				embers.destroy()
				air:Destroy()
			end)
			at(6.9, function()
				embers.stop()
			end)
		end)
	end
	return function()
		gone = true
		for _, undo in ipairs(made) do
			undo()
		end
	end
end

return FX
