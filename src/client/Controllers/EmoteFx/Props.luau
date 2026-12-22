-- The prop emotes' accents (S12): the bat, the blindfold, the towers, the strawberry, the phone, the Manual,
-- the apple toss, the chocolate, the forty seconds. Moved unchanged from the old one-file
-- Controllers/EmoteFx.luau (V2.1).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local ManualBook = require(Shared:WaitForChild("ManualBook"))
local Create = require(Shared:WaitForChild("Create"))
local FxKit = require(script.Parent.Parent.Parent.Presentation.FxKit)
local Vfx = require(script.Parent.Parent.Parent.Presentation.Vfx)
local Fresh = require(script.Parent.Parent.Parent.Presentation.Vfx.Fresh)
local Palette = require(script.Parent.Parent.Parent.Presentation.Vfx.Palette)
local Pilot = require(script.Parent.Parent.Parent.Presentation.Vfx.Pilot)
local Motion = require(script.Parent.Parent.Parent.UI.Core.Motion)

local Common = require(script.Parent.Shared)
local EmoteFx = Common.EmoteFx
local nothing = Common.nothing
local floorUnder = Common.floorUnder
local mine = Common.mine
local CRIMSON = Common.CRIMSON
local after = Common.after
local onBeats = Common.onBeats
local burst = Common.burst
local pieces = Common.pieces
local lowerSole = Common.lowerSole
local accent = Common.accent

type Fx = Common.Fx

local FX: { [string]: Fx } = {}

-- The prop emotes' accents (S12) -------------------------------------------------------------------------------

-- Pre-Dawn Bonk: chips of wood off the bat and dust at the feet with each knock; the last one from on high
-- cracks with a warm flash of dawn and a ring of dust.
local WOOD = ColorSequence.new(Color3.fromRGB(170, 120, 70), Color3.fromRGB(110, 76, 44))
-- On the new kit (stage 4b second batch, Pilot.on.preDawnBonk; false = the old build). One sentence: three knocks on the head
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
	local fresh = Pilot.on.preDawnBonk
	local gone = false
	local function over()
		return gone
	end
	local function knock(big: boolean)
		local arm = character:FindFirstChild("Right Arm")
		if arm and arm:IsA("BasePart") then
			local tip = (arm.CFrame * CFrame.new(0, -1.0, -1.6)).Position
			if fresh then
				-- (the big blow's own chips come from Fresh.impact; under Reduce motion it is skipped, so the bat's chips stay)
				if not big or Motion.isReduced() then
					Common.pieces(tip, Color3.fromRGB(170, 120, 70), if big then 12 else 7, 0.22, 7)
				end
				if not big then
					Fresh.tap(tip, { ramp = DAWN, scale = 0.7, sparks = 5, lite = true, light = false, lead = 0.04 })
				end
			else
				burst(tip, {
					color = WOOD,
					count = if big then 18 else 8,
					size = 0.22,
					speed = NumberRange.new(4, 8),
					life = NumberRange.new(0.3, 0.6),
					spread = 80,
					gravity = 24,
					light = 0,
				})
			end
		end
		local sole = lowerSole(character)
		if sole and not fresh then
			EmoteFx.thud(CFrame.new(sole), if big then 5 else 1.4)
		end
	end
	for _, t in ipairs({ 0.75, 1.25, 1.75 }) do
		after(root, over, t, function()
			knock(false)
		end)
	end
	if fresh and not Motion.isReduced() then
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
		if Motion.isReduced() or fresh then
			return
		end
		local ground = floorUnder((root :: BasePart).Position + (root :: BasePart).CFrame.LookVector * 1.6, character)
		FxKit.rocks(ground, 1.8, 9)
		FxKit.shape("dome", CFrame.new(ground), {
			size = 5,
			seconds = 0.35,
			color = Color3.fromRGB(168, 150, 120),
			material = Enum.Material.ForceField,
			transparency = 0.3,
		})
		local glow = Create("PointLight", {
			Color = Color3.fromRGB(255, 170, 90),
			Range = 14,
			Brightness = 5,
			Shadows = false,
			Parent = root,
		}) :: PointLight
		TweenService:Create(glow, TweenInfo.new(0.9, Enum.EasingStyle.Quad), { Brightness = 0 }):Play()
		task.delay(1.0, function()
			glow:Destroy()
		end)
	end)
	return function()
		gone = true
	end
end

-- Blindfold Lift: blue motes drifting round him while the blindfold is on (Infinity, idling).
local INFINITY = ColorSequence.new(Color3.fromRGB(170, 220, 255), Color3.fromRGB(90, 160, 255))
-- On the new kit (stage 4b third batch, Pilot.on.blindfoldLift for the waiting loop and Pilot.on.blindfoldLiftUp for the LIFT, one
-- flag each; false = the old build). One sentence:
-- a sorcerer behind a blindfold in a sphere of cold blue light, stars of it on the skin of the sphere and rings passing out, and
-- when the blindfold goes up the eyes flare and the sphere opens (motif: cold light, the void). The five moments:
--   gather    0.0 s            the loop starts with its motes already turning; at LIFT (0.9 s) none: the aura draws in
--   hit       0.9 s (LIFT)     a white-hot star in each eye and the sphere opening (Fresh.tap on each eye, one soft blow at the chest)
--   body      the loop         stars on the skin of the sphere and a ring now and then; the aura is the emote's own, unchanged
--   break-up  the loops stop with the emote
--   residue   the last stars of the sphere drift out for 1 to 2 s
local BLUE = Palette.pair(Color3.fromRGB(90, 170, 255), Color3.fromRGB(220, 240, 255))
FX.blindfoldLift = function(character, preview)
	local root = character:FindFirstChild("HumanoidRootPart")
	if preview or not root or not root:IsA("BasePart") then
		return nothing
	end
	local at = Create("Attachment", { Name = "EmoteInfinity", Parent = root })
	at:SetAttribute("DGEmote", true)
	-- (motes on the skin of a sphere round him, a faint blue field breathing, now and then a thin ring of it
	-- passing out through the air)
	local calm = Motion.isReduced()
	if Pilot.on.blindfoldLift then
		-- (two layers, the aura being the emote's own bank: little four-point stars on the skin of the sphere, and the thin ring)
		Vfx.Emit.make(at, {
			tex = "VfxGlint",
			ramp = BLUE,
			size = { { 0, 0 }, { 0.3, 0.3 }, { 1, 0 } },
			alpha = { { 0, 0.3 }, { 0.25, 0 }, { 0.7, 0.2 }, { 1, 1 } },
			life = { 1.2, 2.0 },
			speed = { 0.3, 0.8 },
			spread = 180,
			rot = { 0, 90 },
			bright = 1.6,
			rate = if calm then 3 else 9,
			shape = Enum.ParticleEmitterShape.Sphere,
			shapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		})
		if not calm then
			Vfx.Emit.make(at, {
				tex = "VfxShock",
				ramp = BLUE,
				size = { { 0, 2 }, { 1, 8 } },
				alpha = { { 0, 0.75 }, { 0.4, 0.7 }, { 1, 1 } },
				life = 1.4,
				rate = 0.6,
				locked = true,
				light = 0.8,
				bright = 1.2,
			})
		end
		return function()
			at:Destroy()
		end
	end
	Vfx.Emit.make(at, {
		tex = "VfxEmber",
		color = INFINITY,
		size = { { 0, 0 }, { 0.2, 0.14 }, { 1, 0 } },
		life = { 1.2, 2.0 },
		speed = { 0.3, 0.8 },
		spread = 180,
		bright = 1.4,
		rate = if calm then 3 else 10,
		shape = Enum.ParticleEmitterShape.Sphere,
		shapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
	})
	Vfx.Emit.make(at, {
		tex = "VfxGlow",
		color = Color3.fromRGB(120, 180, 255),
		size = { { 0, 6 }, { 0.5, 7 }, { 1, 6 } },
		alpha = { { 0, 1 }, { 0.3, 0.86 }, { 0.7, 0.86 }, { 1, 1 } },
		life = 3,
		rate = 0.7,
		locked = true,
		light = 0.6,
		bright = 0.7,
		z = -1,
	})
	if not calm then
		Vfx.Emit.make(at, {
			tex = "VfxRing",
			color = Color3.fromRGB(170, 215, 255),
			size = { { 0, 2 }, { 1, 8 } },
			alpha = { { 0, 0.8 }, { 0.4, 0.7 }, { 1, 1 } },
			life = 1.2,
			rate = 0.6,
			locked = true,
			light = 0.8,
			bright = 0.9,
		})
	end
	return function()
		at:Destroy()
	end
end

-- LIFT: as the blindfold goes up (0.9 s) the eyes light blue, a cold blue light comes up on him and the motes
-- burst out into a sphere round him (Infinity).
FX.blindfoldLiftUp = function(character, preview)
	local head = character:FindFirstChild("Head")
	local root = character:FindFirstChild("HumanoidRootPart")
	if not head or not head:IsA("BasePart") or not root then
		return nothing
	end
	local gone = false
	local parts: { BasePart } = {}
	after(
		head,
		function()
			return gone
		end,
		0.9,
		function()
			for _, side in ipairs({ -0.2, 0.2 }) do
				local part = Create("Part", {
					Name = "EmoteEyes",
					Size = Vector3.new(0.2, 0.12, 0.06),
					Color = Color3.fromRGB(110, 200, 255),
					Material = Enum.Material.Neon,
					CanCollide = false,
					CanQuery = false,
					CanTouch = false,
					Massless = true,
					CastShadow = false,
					CFrame = head.CFrame * CFrame.new(side, 0.12, -head.Size.Z / 2 - 0.03),
					Parent = character,
				}) :: BasePart
				part:SetAttribute("DGEmote", true)
				Create("WeldConstraint", { Part0 = head, Part1 = part, Parent = part })
				table.insert(parts, part)
			end
			if preview then
				return
			end
			Create("PointLight", {
				Color = Color3.fromRGB(120, 190, 255),
				Range = 10,
				Brightness = if Motion.isReduced() then 1.5 else 4,
				Shadows = false,
				Parent = parts[1],
			})
			local torso = character:FindFirstChild("Torso")
			if torso and torso:IsA("BasePart") then
				local fresh = Pilot.on.blindfoldLiftUp
				if fresh then
					-- (the new kit: a bright star in each eye and a larger one at the chest with the sphere's sparks thrown out of it;
					-- the sphere, the floor ring, the rim and the flash below are the old build's)
					if not Motion.isReduced() then
						-- (fourth batch, a second try at the budget: one star between the eyes, not one in each, and no light from the
						-- chest's star: the eyes' own lamp and the flash below are the lights)
						Fresh.tap(
							(parts[1].Position + parts[#parts].Position) / 2,
							{ ramp = BLUE, scale = 0.8, lite = true, sparks = 4, light = false, lead = 0.04 }
						)
						Fresh.tap(
							torso.Position,
							{ ramp = BLUE, scale = 1.5, lite = true, sparks = 16, light = false, lead = 0.04 }
						)
					end
				else
					burst(torso.Position, {
						color = INFINITY,
						count = if Motion.isReduced() then 10 else 30,
						size = 0.18,
						speed = NumberRange.new(5, 7),
						life = NumberRange.new(0.5, 0.8),
						spread = 180,
						light = 1,
					})
				end
				if not Motion.isReduced() then
					-- (Infinity unveiled: a star in each eye, a sphere of pale blue opening round him and fading, a ring
					-- of it out along the floor, his edges lit blue a moment)
					local cold = Color3.fromRGB(140, 200, 255)
					if not fresh then
						for _, eye in ipairs(parts) do
							Vfx.Emit.burst(eye.Position, {
								tex = "VfxFlare",
								color = Color3.fromRGB(200, 235, 255),
								size = { { 0, 0.2 }, { 0.25, 2.4 }, { 1, 0 } },
								life = 0.45,
								rot = { 0, 45 },
								spin = 90,
								bright = 1.6,
							}, 1)
						end
					end
					Vfx.Shape.grow("sphere", CFrame.new(torso.Position), {
						size = 11,
						from = 0.2,
						seconds = 0.45,
						fade = 0.5,
						color = cold,
						material = Enum.Material.ForceField,
						transparency = 0.1,
					})
					local floor = floorUnder(torso.Position, character)
					Vfx.Beams.wave(CFrame.new(floor + Vector3.new(0, 0.1, 0)), 1, 14, 0.6, {
						tex = "VfxRingBand",
						color = cold,
						width = 1.4,
						light = 0.7,
						bright = 1.1,
					})
					Vfx.Rim.glow(character, cold, 0.8, { fill = 0.1, fadeIn = 0.15, fadeOut = 0.8 })
					Vfx.Light.flash(torso.Position, cold, 18, 3, 0.5)
				end
			end
		end
	)
	return function()
		gone = true
		for _, part in ipairs(parts) do
			part:Destroy()
		end
	end
end

-- Blindfold Lift on effects of its own, no aura (plan 02; Pilot.on.blindfoldInfinity and blindfoldVoid, false = the builds above
-- with the aura). Waiting: Gojo's Infinity, things drifting in and stopping dead at a bubble nobody sees (Fresh/Infinity). The
-- LIFT: the eyes light and a window of starry void opens behind him, then snaps shut (Fresh/Void).
local infinityOld = FX.blindfoldLift
FX.blindfoldLift = function(character, preview, phase)
	if not Pilot.on.blindfoldInfinity then
		return infinityOld(character, preview, phase)
	end
	local root = character:FindFirstChild("HumanoidRootPart")
	if preview or not root or not root:IsA("BasePart") then
		return nothing
	end
	return Fresh.infinity(root, { ramp = BLUE, particles = not Vfx.quiet() }).stop
end

local liftOld = FX.blindfoldLiftUp
FX.blindfoldLiftUp = function(character, preview, phase)
	if not Pilot.on.blindfoldVoid then
		return liftOld(character, preview, phase)
	end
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

-- The towers: a glint off each cube or die as it is set down; when one comes down, a puff of dust off the floor
-- and a scatter of sparkles.
local SUGAR = ColorSequence.new(Color3.fromRGB(255, 255, 255), Color3.fromRGB(230, 236, 255))
-- On the new kit for the Dice Tower (stage 4b second batch, Pilot.on.diceTower, passed as `useFresh`; false = the old build; the
-- Sugar Tower keeps its own). One sentence: each die set down clicks with a cold white star on its face and the tower, when it
-- falls, throws up a puff of dust (motif: dice, pale light). The five moments, by the clip (dice at 0.9 to 4.6 s, the topple 1.6 s
-- after ADD ONE):
--   gather    none (the die is already coming down by the clip's own hand)
--   hit       each die (0.1 s after its time, as before): a four-point star, a ring and a few sparks on its top (Fresh.tap)
--   body      the topple (ADD ONE, one time in two): a soft pale blow on the floor, dust rolling out (Fresh.impact, soft)
--   break-up  the dust thins out and the sparks fall
--   residue   a faint thread of smoke and a few flakes where the tower stood, 2 to 3 s
local DICE = Palette.pair(Color3.fromRGB(232, 236, 250), Color3.fromRGB(255, 255, 255))
-- On the new kit for the Sugar Tower (stage 4b third batch, Pilot.on.sugarTower, `sugar` below; false = the old build). One sentence:
-- each sugar cube set down catches the light with a small crystal glint and the first with a bigger two-star one, and when the tower
-- comes down a soft blow and a puff of white dust fly (motif: sugar crystals, pale light; the dice's is a click).
--   gather    the first cube's glint draws specks in (0.2 s) before it lands
--   hit       each cube (0.1 s after its time): a small white-blue star and sparks (Fresh.tap, lite); the first a two-star glint (Fresh.glint)
--   body      the topple (ADD ONE, one time in two): a soft pale blow on the floor, dust rolling out (Fresh.impact soft, in the sugar white)
--   break-up  the sparks fall and the dust thins out
--   residue   a faint haze and the last grains lying on the floor, 2 to 3 s
local SUGAR_RAMP = Palette.pair(Color3.fromRGB(214, 224, 255), Color3.fromRGB(255, 255, 255))
local function towerFx(
	at: { number },
	base: Vector3,
	step: number,
	topple: number?,
	useFresh: (() -> boolean)?,
	sugar: boolean?
): Fx
	return function(character, preview)
		local root = character:FindFirstChild("HumanoidRootPart")
		if preview or not root or not root:IsA("BasePart") then
			return nothing
		end
		local gone = false
		local function over()
			return gone
		end
		local fresh = useFresh ~= nil and useFresh()
		local floor = floorUnder(root.Position, character)
		local look = root.CFrame.LookVector
		local yaw = math.atan2(-look.X, -look.Z)
		local foot = CFrame.new(floor) * CFrame.Angles(0, yaw, 0) * CFrame.new(base)
		for k, t in ipairs(at) do
			-- (the first cube of a tower, or the one added, lands with the two-star glint and its gather; the rest with a small star)
			local first = sugar == true and k == 1
			local lead = if first then 0.2 else 0.06
			after(root, over, t + 0.1 - (if fresh then lead else 0), function()
				local top = (foot * CFrame.new(0, step * (k - 0.5), 0)).Position
				if fresh and sugar == true then
					if first then
						Fresh.glint(top, { ramp = SUGAR_RAMP, scale = 0.55, lead = lead })
					else
						Fresh.tap(top, { ramp = SUGAR_RAMP, scale = 0.45, lite = true, sparks = 5, lead = lead })
					end
					return
				end
				if fresh then
					Fresh.tap(top, { ramp = DICE, scale = 0.55, sparks = 4, lead = 0.06 })
					return
				end
				burst(top, {
					color = SUGAR,
					count = 4,
					size = 0.25,
					speed = NumberRange.new(0.5, 1.5),
					life = NumberRange.new(0.25, 0.45),
					spread = 180,
					light = 1,
				})
			end)
		end
		if topple then
			after(root, over, topple + 0.3, function()
				if fresh then
					Fresh.impact(CFrame.new(floor + Vector3.new(0, 0.05, 0)) * foot.Rotation, {
						style = "soft",
						ramp = if sugar == true then SUGAR_RAMP else DICE,
						scale = 0.55,
						ground = true,
						lead = 0.04,
					})
					return
				end
				EmoteFx.thud(foot, 3)
				burst((foot * CFrame.new(0, 0.4, 0)).Position, {
					color = SUGAR,
					count = 14,
					size = 0.2,
					speed = NumberRange.new(2, 4),
					life = NumberRange.new(0.4, 0.7),
					spread = 120,
					gravity = 6,
					light = 1,
				})
			end)
		end
		return function()
			gone = true
		end
	end
end
local function sugarOn(): boolean
	return Pilot.on.sugarTower
end
FX.sugarTower = towerFx({ 1.0, 1.8, 2.6, 3.4, 4.6 }, Vector3.new(1.45, 0, -0.7), 0.42, nil, sugarOn, true)
FX.sugarTowerAdd = towerFx({ 1.3 }, Vector3.new(1.45, 2.1, -0.7), 0.42, nil, sugarOn, true)
FX.sugarTowerTopple = towerFx({ 1.3 }, Vector3.new(1.45, 2.1, -0.7), 0.42, 1.6, sugarOn, true)
FX.diceTower = towerFx({ 0.9, 1.6, 2.3, 3.0, 3.7, 4.6 }, Vector3.new(-0.05, 0, -1.35), 0.42, nil, function()
	return Pilot.on.diceTower
end)
FX.diceTowerAdd = towerFx({ 1.3 }, Vector3.new(-0.05, 2.52, -1.35), 0.42, nil, function()
	return Pilot.on.diceTower
end)
FX.diceTowerTopple = towerFx({ 1.3 }, Vector3.new(-0.05, 2.52, -1.35), 0.42, 1.6, function()
	return Pilot.on.diceTower
end)

-- Strawberry on Top: a soft pink sparkle off the strawberry as it is picked and as it is eaten, a warm light on it.
local PINK = ColorSequence.new(Color3.fromRGB(255, 190, 210), Color3.fromRGB(255, 120, 150))
-- On the new kit (stage 4b third batch, Pilot.on.strawberryOnTop; false = the old build below). One sentence: a strawberry plucked and
-- bitten, a pink sparkle where it is picked and a pink burst of juice where it is eaten (motif: sugar and fruit, sweet pink light).
-- The five moments (the clip loops every 4 s):
--   gather    0.88 to 1.0 s and 2.68 to 2.8 s  specks of pink drawn in to the strawberry
--   hit       1.0 s (picked): a two-star pink glint with a light (Fresh.glint); 2.8 s (eaten): a pink star and a burst of juice (Fresh.tap + Fresh.smokePuff)
--   body      the stars close, the juice rolls up
--   break-up  the juice thins out
--   residue   a faint pink mist and a few drifting specks for 2 s
local BERRY = Palette.pair(Color3.fromRGB(255, 120, 150), Color3.fromRGB(255, 214, 226))
local BERRY_LEAD = 0.12
local strawberryFresh: Fx = function(character, preview, phase)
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
local strawberryOld: Fx
FX.strawberryOnTop = function(character, preview, phase)
	return (if Pilot.on.strawberryOnTop then strawberryFresh else strawberryOld)(character, preview, phase)
end
strawberryOld = accent(4.0, { 1.0, 2.8 }, function(character)
	local arm = character:FindFirstChild("Right Arm")
	if arm and arm:IsA("BasePart") then
		burst((arm.CFrame * CFrame.new(0, -1.15, -0.12)).Position, {
			color = PINK,
			count = 10,
			size = 0.2,
			speed = NumberRange.new(1, 2.5),
			life = NumberRange.new(0.4, 0.8),
			spread = 180,
			gravity = -1,
			light = 1,
		})
	end
end)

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
			-- the light throbbing; his own screen kicks with each beat) [the old build; the new kit's is fortyFresh below]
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

-- The fourth batch, on the new kit (stage 4b): the Penned prop emotes below keep their idea, colour and beat, each behind its own
-- flag in Vfx/Pilot (false = the old build above, which stays as it was). Penned is an accent: 60 particles, 2 big sprites, 6
-- emitters, 1 light.
local flag = Common.flag
local beats = Common.beats
local throwing = Common.throwing

-- Two-Finger Grip: the phone's screen lights the face. The lamp is the old build's; the screen's glow is a soft cold bank with a
-- few specks of dust turning in its light (a loop, two emitters).
local SCREEN_RAMP = Palette.pair(Color3.fromRGB(190, 215, 255), Color3.fromRGB(240, 248, 255))
local function gripFresh(character: Model, preview: boolean): () -> ()
	local arm = character:FindFirstChild("Right Arm")
	if preview or not arm or not arm:IsA("BasePart") then
		return nothing
	end
	local at = Create("Attachment", { Name = "EmoteScreen", Position = Vector3.new(0, -1.6, -0.3), Parent = arm })
	at:SetAttribute("DGEmote", true)
	local lamp = Create("PointLight", {
		Color = Color3.fromRGB(200, 225, 255),
		Range = 5,
		Brightness = 1.6,
		Shadows = false,
		Parent = at,
	})
	lamp:SetAttribute("DGEmote", true)
	local loop = Fresh.Small.loop(at, {
		{
			-- (the screen's own white-hot core: a small star that swells and dims, like a notification light)
			tex = "VfxGlint",
			ramp = Fresh.Small.hotter(SCREEN_RAMP),
			size = { { 0, 0.2 }, { 0.5, 0.7 }, { 1, 0.2 } },
			alpha = { { 0, 1 }, { 0.2, 0.15 }, { 0.8, 0.3 }, { 1, 1 } },
			life = 1.8,
			rate = 0.55,
			locked = true,
			bright = 2.2,
			z = 1,
		},
		{
			tex = "VfxMist",
			ramp = SCREEN_RAMP,
			size = { { 0, 1.1 }, { 1, 1.8 } },
			alpha = { { 0, 1 }, { 0.3, 0.5 }, { 0.7, 0.6 }, { 1, 1 } },
			life = { 2, 2.6 },
			speed = 0.05,
			rate = 0.7,
			light = 0.9,
			lit = 0.1,
			bright = 1,
			locked = true,
		},
		{
			tex = "VfxSparks",
			ramp = SCREEN_RAMP,
			size = { { 0, 0.2 }, { 1, 0.06 } },
			alpha = { { 0, 1 }, { 0.2, 0.2 }, { 0.8, 0.4 }, { 1, 1 } },
			life = { 1.4, 2 },
			speed = { 0.2, 0.6 },
			spread = 180,
			rot = { 0, 360 },
			rate = 3,
			bright = 1.2,
		},
	})
	return function()
		loop.destroy()
		at:Destroy()
	end
end
FX.twoFingerGrip = flag("twoFingerGrip", gripFresh, FX.twoFingerGrip)

-- Furious Scribbling: shavings of paper scratched up off the page by the pen (a few loose pieces of paper, thrown and falling) and
-- the name written on the page as before (scribbleOn).
local scribblingOld: Common.Fx = FX.furiousScribbling
local function scribblingFresh(character: Model, preview: boolean): () -> ()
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
		onBeats(arm, over, 2.4, { 0.3, 1.1, 1.9 }, nil, function()
			local tip = (arm.CFrame * CFrame.new(0, -1.6, -0.3)).Position
			Fresh.flecks(
				throwing(tip, Vector3.yAxis),
				{ ramp = Palette.WORLD.bone, scale = 0.5, count = 4, fall = 10, lead = 0.1 }
			)
		end)
	end
	return function()
		gone = true
	end
end
FX.furiousScribbling = flag("furiousScribbling", scribblingFresh, scribblingOld)

-- WRITE IT: the name written huge in red and the slash flaring red across the page with a red star and sparks at the pen.
local WRITE_RAMP = Palette.pair(CRIMSON, Color3.fromRGB(255, 200, 200))
local function slashFresh(character: Model, preview: boolean): () -> ()
	local arm = character:FindFirstChild("Right Arm")
	if not arm or not arm:IsA("BasePart") then
		return nothing
	end
	local gone = false
	local function over()
		return gone
	end
	scribbleOn(character, over, 4, 0.18, true)
	local lead = 0.16
	after(arm, over, 1.2 - lead, function()
		if preview then
			return
		end
		local tip = (arm.CFrame * CFrame.new(0, -1.6, -0.3)).Position
		if Motion.isReduced() then
			Fresh.tap(tip, { ramp = WRITE_RAMP, scale = 0.4, lite = true, sparks = 6, lead = lead })
		else
			-- (the stroke: a red slash flaring across the page, a dark halo under it, and the star and sparks at the pen; the full
			-- slash recipe is eight emitters, too many for an accent, so this is its band and halo only)
			local frame = CFrame.lookAt(tip, tip + arm.CFrame.LookVector)
			Fresh.tap(tip, { ramp = WRITE_RAMP, scale = 0.5, lite = true, sparks = 8, lead = lead })
			Vfx.Clock.after(lead, function()
				Vfx.Emit.burst(frame, {
					{
						{
							tex = "VfxSlashA",
							ramp = WRITE_RAMP,
							size = { { 0, 1.2 }, { 0.3, 3.2 }, { 1, 3.6 } },
							alpha = { { 0, 0 }, { 0.5, 0.2 }, { 1, 1 } },
							life = 0.55,
							rot = { -30, -10 },
							bright = 1.3,
							z = 1,
						},
						1,
					},
					{
						{
							tex = "VfxMist",
							ramp = Fresh.Small.shadow(WRITE_RAMP),
							size = { { 0, 1.5 }, { 1, 3 } },
							alpha = { { 0, 1 }, { 0.25, 0.6 }, { 0.8, 0.75 }, { 1, 1 } },
							life = 0.9,
							light = 0,
							z = -1,
						},
						1,
					},
				})
			end)
		end
	end)
	return function()
		gone = true
	end
end
FX.furiousScribblingSlash = flag("furiousScribbling", slashFresh, FX.furiousScribblingSlash)

-- TOSS: the apple is taken at the top of its flight by an unseen death god, in a puff of black feathers and dark smoke.
local FEATHER_RAMP = Palette.ramp(Color3.fromRGB(96, 90, 104), Color3.fromRGB(26, 24, 32), Color3.fromRGB(8, 8, 10))
FX.appleTossThrow = flag(
	"appleTossThrow",
	beats(2.0, { 1.15 }, 0.2, function(character, lead)
		local root = character:FindFirstChild("HumanoidRootPart")
		if root and root:IsA("BasePart") then
			-- (where the apple's flight peaks: thrown 7 studs up off the raised hand)
			local peak = (root.CFrame * CFrame.new(1.4, 8.5, -0.6)).Position
			Fresh.flecks(throwing(peak, Vector3.yAxis), {
				tex = "VfxFeatherTumble",
				ramp = FEATHER_RAMP,
				scale = 1.1,
				count = 9,
				fall = 5,
				lead = lead,
			})
			Fresh.breath(peak, { ramp = Palette.WORLD.soot, scale = 2.4, lead = lead })
		end
	end),
	FX.appleTossThrow
)

-- Chocolate Snap: crumbs of chocolate off each bite, thrown out along the face and falling.
local CHOCOLATE_RAMP = Palette.pair(Color3.fromRGB(96, 58, 36), Color3.fromRGB(196, 150, 112))
FX.chocolateSnap = flag(
	"chocolateSnap",
	beats(3.2, { 0.75, 1.95 }, 0.1, function(character, lead)
		local head = character:FindFirstChild("Head")
		if head and head:IsA("BasePart") then
			local bite = (head.CFrame * CFrame.new(0.2, -0.3, -0.7)).Position
			Fresh.flecks(throwing(bite, head.CFrame.LookVector + Vector3.new(0, 0.3, 0)), {
				tex = "VfxShards",
				ramp = CHOCOLATE_RAMP,
				scale = 0.5,
				count = 6,
				fall = 26,
				lead = lead,
			})
		end
	end),
	FX.chocolateSnap
)

-- Forty Seconds: at forty (3.45 s) a heartbeat: two red pulses (lub and dub) ring out across the floor, a red glow under him
-- beating with them, the light throbbing, his own screen kicking with each beat. Each pulse: a ring, a red-hot bank flat on
-- the floor and a dark layer under it; one light, on the lub.
local HEART_RAMP = Palette.pair(Color3.fromRGB(230, 50, 64), Color3.fromRGB(255, 214, 220))
local function fortyFresh(character: Model, preview: boolean): () -> ()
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
			local floor = floorUnder(root.Position, character)
			local calm = Motion.isReduced()
			local own = mine(character)
			for k, beat in ipairs({ 0, 0.28 }) do
				Vfx.Clock.after(beat, function()
					local strength = if k == 1 then 1 else 0.7
					Vfx.Emit.burst(CFrame.new(floor + Vector3.new(0, 0.08, 0)), {
						{
							{
								tex = "VfxShock",
								ramp = HEART_RAMP,
								size = { { 0, 1 }, { 0.5, 11 * strength }, { 1, 14 * strength } },
								alpha = { { 0, 0.5 }, { 0.5, 0.7 }, { 1, 1 } },
								life = 0.8,
								face = "flat",
								speed = 0.001,
								bright = 1.1,
								z = 1,
							},
							1,
						},
						{
							{
								tex = "VfxMist",
								ramp = HEART_RAMP,
								size = { { 0, 2 }, { 0.3, 6 * strength }, { 1, 7 * strength } },
								alpha = { { 0, 0.3 }, { 0.5, 0.5 }, { 1, 1 } },
								life = 0.7,
								face = "flat",
								speed = 0.001,
								light = 0.8,
								bright = 1,
								z = 0.5,
							},
							1,
						},
						{
							{
								tex = "VfxMist",
								ramp = Fresh.Small.shadow(HEART_RAMP),
								size = { { 0, 3 }, { 1, 7.5 * strength } },
								alpha = { { 0, 1 }, { 0.25, 0.55 }, { 0.8, 0.75 }, { 1, 1 } },
								life = 0.9,
								face = "flat",
								speed = 0.001,
								light = 0,
								z = -1,
							},
							1,
						},
					})
					if k == 1 then
						Vfx.Light.flash(floor + Vector3.new(0, 2, 0), HEART_RAMP[2], 16, 3, 0.45)
					end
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
FX.fortySeconds = flag("fortySeconds", fortyFresh, FX.fortySeconds)

-- Take the Throne (the VIP's emote, plan 18, 2026-12-01; a new effect, no old build): "a black throne rises from red smoke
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
