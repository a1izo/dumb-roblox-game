-- The first effects, written before the accent passes: Diavolo's chip and pen, Apple Bite, the puppets, Write
-- in the Air, Ace's crouch and L's chair. Moved unchanged from the old one-file Controllers/EmoteFx.luau (V2.1).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Create = require(Shared:WaitForChild("Create"))
local Cinema = require(script.Parent.Parent.Parent.Presentation.Cinema)
local Vfx = require(script.Parent.Parent.Parent.Presentation.Vfx)
local Fresh = require(script.Parent.Parent.Parent.Presentation.Vfx.Fresh)
local Palette = require(script.Parent.Parent.Parent.Presentation.Vfx.Palette)
local Motion = require(script.Parent.Parent.Parent.UI.Core.Motion)

local Common = require(script.Parent.Shared)
local nothing = Common.nothing
local floorUnder = Common.floorUnder
local after = Common.after

type Fx = Common.Fx

local FX: { [string]: Fx } = {}

-- Diavolo's Potato Chip, timed to the clip (art/scripts/emotes/props.py): at the bite (7.05 s) the crisp bursts
-- into glittering crumbs and a warm light flares on the face (no flare under reduced motion); as he stands, a
-- low cloud of grey dust rises round the desk (8.95 s) as it all sinks into the floor (EmoteMeta `sink`, 9.1 s),
-- and settles (9.5 s).
-- On the new kit (the VFX kit). One sentence: a villain's crisp bitten in the
-- dark, a gold star on the lips and crumbs thrown, then the desk sinking in a roll of dust (motif: crumbs, salt, dust). The five moments:
--   gather    6.85 to 7.05 s  specks of gold drawn in to the lips
--   hit       7.05 s          the bite: a gold star (Fresh.tap, light on the face), crumbs thrown forward and up
--   body      7.05 to 7.6 s   the crumbs tumble and fall
--   break-up  8.95 s          the desk goes down in a roll of dust along the floor (Fresh.dustKick)
--   residue   7.1 to 9 s, 9.5 s  grains of salt hanging in the light; a thin puff of dust where the desk stood
local CHIP_GOLD = Palette.pair(Color3.fromRGB(240, 190, 90), Color3.fromRGB(255, 236, 190))
local CHIP_LEAD = 0.2
FX.chipAndPen = function(character, preview)
	local root = character:FindFirstChild("HumanoidRootPart")
	local head = character:FindFirstChild("Head")
	if preview or not root or not root:IsA("BasePart") or not head or not head:IsA("BasePart") then
		return nothing
	end
	local calm = Motion.isReduced()
	local gone = false
	local made: { Instance } = {}
	local function at(seconds: number, fn: () -> ())
		task.delay(seconds, function()
			if not gone and root.Parent then
				fn()
			end
		end)
	end
	local floor = floorUnder(root.Position, character)
	local look = root.CFrame.LookVector
	local yaw = math.atan2(-look.X, -look.Z)
	-- the bite: crumbs from the mouth, and the flare
	local mouth = Create("Attachment", { Name = "EmoteCrumbs", Position = Vector3.new(0, -0.25, -0.6), Parent = head })
	mouth:SetAttribute("DGEmote", true)
	table.insert(made, mouth)
	-- the crunch: a gold star at the lips, the crisp burst into tumbling crumbs, a glitter of salt hanging in the
	-- flare's light (the crumbs thrown forward and up out of the mouth)
	local function crunch()
		local out = head.CFrame * CFrame.new(0, -0.25, -0.6) * CFrame.Angles(math.rad(-65), 0, 0)
		-- (the star and the light come from the tap that gathered just before; here the crisp breaks into crumbs, and a few
		-- grains of salt hang in the light a second or two: the residue)
		Vfx.Emit.burst(out, {
			{
				{
					tex = "VfxChunk",
					grid = 2,
					fps = 0,
					startRandom = true,
					color = { { 0, Color3.fromRGB(255, 220, 130) }, { 1, Color3.fromRGB(214, 158, 64) } },
					light = 0.1,
					lit = 0.7,
					size = { { 0, 0.1 }, { 0.15, 0.26 }, { 0.8, 0.2 }, { 1, 0 } },
					alpha = { { 0, 0.9 }, { 0.15, 0 }, { 0.8, 0 }, { 1, 1 } },
					life = { 0.6, 1.0 },
					speed = { 5, 10 },
					spread = 55,
					accel = Vector3.new(0, -30, 0),
					rot = { 0, 360 },
					spin = { -400, 400 },
				},
				24,
			},
			{
				{
					tex = "VfxSparks",
					ramp = CHIP_GOLD,
					size = { { 0, 0.34 }, { 1, 0.08 } },
					alpha = { { 0, 1 }, { 0.15, 0.1 }, { 0.75, 0.3 }, { 1, 1 } },
					life = { 1.3, 2.0 },
					speed = { 1, 3 },
					spread = 70,
					accel = Vector3.new(0, -2.5, 0),
					drag = 2,
					rot = { 0, 90 },
					bright = 1.5,
				},
				if calm then 4 else 8,
			},
		})
	end
	if not calm then
		-- (the gather: specks drawn in to the lips as a gold star blooms on the bite and the light comes up on the face)
		at(7.05 - CHIP_LEAD, function()
			local lips = head.CFrame * CFrame.new(0, -0.25, -0.6)
			Fresh.tap(
				lips.Position,
				{ ramp = CHIP_GOLD, scale = 0.9, gather = true, lite = true, sparks = 6, lead = CHIP_LEAD }
			)
		end)
	end
	at(7.05, function()
		crunch()
	end)
	-- the dust round the desk as it goes down
	local desk = CFrame.new(floor) * CFrame.Angles(0, yaw, 0) * CFrame.new(0, 0, -0.4)
	at(8.95 - 0.04, function()
		Fresh.dustKick(desk, { ramp = Palette.WORLD.dust, scale = 1.5, lead = 0.04 })
	end)
	at(9.5 - 0.12, function()
		Fresh.smokePuff(
			desk.Position + Vector3.new(0, 0.6, 0),
			{ ramp = Palette.WORLD.dust, scale = 0.5, rise = 1.2, lead = 0.12 }
		)
	end)
	return function()
		gone = true
		for _, instance in ipairs(made) do
			instance:Destroy()
		end
	end
end

-- Puppet Dance: the marionette's strings, pale threads from far overhead down to each wrist and knee and the
-- crown of the head, jerked with every pull (they hang from the body's own root, so they go where it goes).
local STRING = Color3.fromRGB(226, 220, 204)
FX.puppetDance = function(character, preview)
	local root = character:FindFirstChild("HumanoidRootPart")
	if preview or not root or not root:IsA("BasePart") then
		return nothing
	end
	local made: { Instance } = {}
	local ends = {
		{ "Right Arm", Vector3.new(0, -0.95, 0), Vector3.new(1.6, 10, -0.2) },
		{ "Left Arm", Vector3.new(0, -0.95, 0), Vector3.new(-1.6, 10, -0.2) },
		{ "Right Leg", Vector3.new(0, 0.1, -0.5), Vector3.new(0.6, 10, -0.8) },
		{ "Left Leg", Vector3.new(0, 0.1, -0.5), Vector3.new(-0.6, 10, -0.8) },
		{ "Head", Vector3.new(0, 0.5, 0), Vector3.new(0, 10, 0) },
	}
	for _, spec in ipairs(ends) do
		local limb = character:FindFirstChild(spec[1])
		if limb and limb:IsA("BasePart") then
			local low = Create("Attachment", { Name = "EmoteString", Position = spec[2], Parent = limb })
			local high = Create("Attachment", { Name = "EmoteString", Position = spec[3], Parent = root })
			low:SetAttribute("DGEmote", true)
			high:SetAttribute("DGEmote", true)
			local beam = Create("Beam", {
				Attachment0 = low,
				Attachment1 = high,
				Color = ColorSequence.new(STRING),
				Transparency = NumberSequence.new({
					NumberSequenceKeypoint.new(0, 0.25),
					NumberSequenceKeypoint.new(0.7, 0.45),
					NumberSequenceKeypoint.new(1, 1),
				}),
				Width0 = 0.035,
				Width1 = 0.035,
				FaceCamera = true,
				LightInfluence = 0.6,
				Segments = 2,
				Parent = low,
			})
			table.insert(made, low)
			table.insert(made, high)
			table.insert(made, beam)
		end
	end
	return function()
		for _, instance in ipairs(made) do
			instance:Destroy()
		end
	end
end

-- Ace's Crouch: a cold lamp straight overhead, as in his interview room, and dust drifting slowly in its light.
-- On the new kit (the VFX kit). The lamp (Cinema.spotlight) and its shaft are unchanged. One sentence: the interview-room lamp clicks on over a still
-- body, a ring of cold light opens on the floor and dust turns in the shaft over a low cold haze (motif: dust, cold light). The
-- five moments:
--   gather    0.0 to 0.12 s  specks drawn in to the lamp
--   hit       0.12 s         the lamp's white-hot star (Fresh.glint) and a ring of cold light on the floor (Fresh.tap, flat)
--   body      0.12 s on      motes of dust turning in the shaft, a thin haze pooled on the floor with a dark layer under it
--   break-up  the loops end with the emote (gone at once, as the old dust was)
--   residue   the motes hang in the shaft the whole time it is held
local COLD = Palette.pair(Color3.fromRGB(196, 212, 232), Color3.fromRGB(236, 243, 255))
local function interviewRoom(character: Model, preview: boolean): () -> ()
	local root = character:FindFirstChild("HumanoidRootPart")
	if preview or not root or not root:IsA("BasePart") then
		return nothing
	end
	local removeLight = Cinema.spotlight(character, Color3.fromRGB(196, 212, 232))
	-- the lamp's shaft of light down through the dusty air
	local _, endShaft = Vfx.Beams.line(root.Position + Vector3.new(0, 14, 0), root.Position - Vector3.new(0, 3, 0), {
		tex = "VfxColumn",
		color = Color3.fromRGB(196, 212, 232),
		width = 6.5,
		width1 = 9,
		bright = 0.22,
		light = 1,
		speed = -0.6,
		repeats = 9,
	})
	local calm = Motion.isReduced()
	-- (the dust fills a still box of air round him, not one that follows the body; the haze lies on the floor under it)
	local air = Vfx.Emit.point(root.Position, Vector3.new(5, 5, 5))
	local low = Vfx.Emit.point(floorUnder(root.Position, character) + Vector3.new(0, 0.3, 0), Vector3.new(5, 0.2, 5))
	local motes = Fresh.Small.loop(air, {
		{
			tex = "VfxAshFlakes",
			ramp = COLD,
			size = { { 0, 0.14 }, { 1, 0.1 } },
			alpha = { { 0, 1 }, { 0.25, 0.25 }, { 0.75, 0.3 }, { 1, 1 } },
			life = { 3, 5 },
			speed = { 0.1, 0.35 },
			spread = 180,
			accel = Vector3.new(0, -0.05, 0),
			rot = { 0, 360 },
			spin = { -20, 20 },
			shape = Enum.ParticleEmitterShape.Box,
			light = 0.4,
			lit = 0.5,
			bright = 1.2,
			rate = if calm then 2 else 5,
		},
	})
	local haze = Fresh.Small.loop(low, {
		{
			tex = "VfxMist",
			ramp = COLD,
			size = { { 0, 3.5 }, { 1, 5.5 } },
			alpha = { { 0, 1 }, { 0.2, 0.2 }, { 0.7, 0.3 }, { 1, 1 } },
			life = { 3, 4.5 },
			speed = { 0.1, 0.3 },
			accel = Vector3.new(0, 0.2, 0),
			rot = { 0, 360 },
			shape = Enum.ParticleEmitterShape.Box,
			light = 0.3,
			lit = 0.5,
			rate = if calm then 0.5 else 0.8,
		},
		{
			-- (the dark layer under the haze: laid over, never added)
			tex = "VfxMist",
			ramp = Fresh.Small.shadow(COLD),
			size = { { 0, 3 }, { 1, 5 } },
			alpha = { { 0, 1 }, { 0.25, 0.65 }, { 0.8, 0.75 }, { 1, 1 } },
			life = { 3, 4.5 },
			speed = { 0.1, 0.3 },
			shape = Enum.ParticleEmitterShape.Box,
			light = 0,
			lit = 0.2,
			z = -1,
			rate = if calm then 0.3 else 0.5,
		},
	})
	local stopIgnition = nothing
	if not calm then
		-- (the lamp: the one that Cinema.spotlight just made, nearest to him; the star lands as the shaft fills)
		local lamp = root.Position + Vector3.new(0, 10, 0)
		local best = math.huge
		for _, rig in ipairs(workspace.CurrentCamera:GetChildren()) do
			if rig.Name == "CinemaSpotlight" and rig:IsA("BasePart") then
				local d = (rig.Position - root.Position).Magnitude
				if d < best then
					best = d
					lamp = rig.Position
				end
			end
		end
		local floorAt = floorUnder(root.Position, character) + Vector3.new(0, 0.08, 0)
		local a = Fresh.glint(lamp, { ramp = COLD, scale = 1.6, lead = 0.12 })
		local b = Fresh.tap(
			CFrame.new(floorAt),
			{ ramp = COLD, scale = 1.5, flat = true, sparks = 3, light = false, lead = 0.12 }
		)
		stopIgnition = function()
			a()
			b()
		end
	end
	return function()
		stopIgnition()
		removeLight()
		endShaft(0.5)
		-- (gone at once with its owner, as the old dust was)
		motes.destroy()
		haze.destroy()
		air:Destroy()
		low:Destroy()
	end
end

FX.aceCrouch = function(character, preview)
	return interviewRoom(character, preview)
end

-- Chair Perch: L's interview room, the same cold lamp and drifting dust as his crouch.
FX.chairPerch = function(character, preview)
	return interviewRoom(character, preview)
end

-- Bye Bye Bye (Puppet Pop): the band dance it as marionettes; the same strings as Puppet Dance.
FX.puppetPop = function(character, preview, phase)
	return FX.puppetDance(character, preview, phase)
end

local throwing = Common.throwing

-- Apple Bite: the crunch (0.93 s) sprays juice and flecks of the apple's white flesh out of the mouth, falling, with a few chips
-- of the red skin. The five moments: gather none (a bite), hit 0.93 s a small cream-white star at the lips with its sparks of
-- juice (Fresh.tap), body red skin chips thrown out along the face and falling (Fresh.flecks, shards), break-up they thin out,
-- residue none (a bite).
local FLESH_RAMP = Palette.pair(Color3.fromRGB(250, 240, 214), Color3.fromRGB(255, 252, 242))
local SKIN_RAMP = Palette.pair(Color3.fromRGB(170, 24, 32), Color3.fromRGB(255, 170, 170))
local function appleBiteFresh(character: Model, preview: boolean): () -> ()
	local head = character:FindFirstChild("Head")
	if preview or not head or not head:IsA("BasePart") then
		return nothing
	end
	local gone = false
	local lead = 0.1
	after(
		head,
		function()
			return gone
		end,
		0.93 - lead,
		function()
			local mouth = (head.CFrame * CFrame.new(0, -0.3, -0.75)).Position
			local way = head.CFrame:VectorToWorldSpace(Vector3.new(0, 0.5, -1)).Unit
			Fresh.tap(mouth, { ramp = FLESH_RAMP, scale = 0.45, lite = true, sparks = 9, light = false, lead = lead })
			Fresh.flecks(throwing(mouth, way), {
				tex = "VfxShards",
				ramp = SKIN_RAMP,
				scale = 0.4,
				count = 5,
				fall = 26,
				lead = lead,
			})
		end
	)
	return function()
		gone = true
	end
end
FX.appleBite = appleBiteFresh

-- Write in the Air: a flowing line of gold light off the fingertip, the full stop stamped, the writing burnt away into embers
-- (Fresh/Handwriting). A scribble, never a name.
local WRITE = Palette.pair(Color3.fromRGB(255, 226, 170), Color3.fromRGB(255, 250, 236))
FX.writeAir = function(character, preview)
	local arm = character:FindFirstChild("Right Arm")
	local root = character:FindFirstChild("HumanoidRootPart")
	if preview or not arm or not arm:IsA("BasePart") or not root or not root:IsA("BasePart") then
		return nothing
	end
	return Fresh.write(root, arm, { ramp = WRITE, particles = not Vfx.quiet() }).stop
end

return FX
