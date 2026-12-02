--!strict
-- Final Breakdown's own effect (plan 03, 2026-12; it takes the place of the shared aura, the smoke and the slam's dome): his
-- shadow takes over the floor. A long flat shadow of his body, shaped as he stands and moving as he moves, stretches across the
-- ground beside him (Light's giant shadow on the wall in the warehouse scene); as he is thrown back it lunges, the floor inside it
-- breaks like glass with ember light in the cracks and glass flies up; as he folds over it snaps back into his feet.
--
-- By the clip's seconds (art/scripts/emotes/poses.py):
--   0.3 to 1.2   the shadow comes up from his feet (its length grows from nothing), an ember edge round it
--   0.6 to 2.0   the held-in laugh: the shadow shakes with him (it is drawn from his own limbs every frame)
--   2.25         thrown back: the shadow lunges long, three cracks open in it, glass thrown up, a dark mist, his edges lit
--   2.25 to 4.2  the full laugh; the shadow follows every shake
--   4.2          he folds over: the shadow snaps back into his feet
-- It lies flat on the floor, so it never covers his face or anyone else. Seated at a meeting only the light under his face and
-- the lit edges are shown (nothing may lie on the floor there). In a case it is 0.7 of the length. Under Reduce motion the
-- shadow fades in and out where it lies, no lunge or snap, the cracks open without glass flying, nothing shakes.

local Clock = require(script.Parent.Parent.Clock)
local Common = require(script.Parent.Common)
local Ease = require(script.Parent.Parent.Ease)
local Emit = require(script.Parent.Parent.Emit)
local Light = require(script.Parent.Parent.Light)
local Palette = require(script.Parent.Parent.Palette)
local Rim = require(script.Parent.Parent.Rim)
local Screen = require(script.Parent.Parent.Screen)
local Motion = require(script.Parent.Parent.Parent.Parent.UI.Core.Motion)

local Breakdown = {}

export type Options = {
	own: boolean, -- this player's own body (the impact frame is for their screen only)
	seated: boolean, -- at a meeting: nothing on the floor
	inCase: boolean, -- in a case: a shorter shadow
}

local SHADOW = Color3.fromRGB(3, 2, 4)
local EDGE = Color3.fromRGB(255, 96, 36)
local LIGHT = Color3.fromRGB(240, 72, 40)
local CRACK = { Color3.fromRGB(255, 232, 190), Color3.fromRGB(255, 118, 40), Color3.fromRGB(150, 30, 10) }

-- The six boxes of an R6 body and how wide a stripe of shadow each one casts.
local LIMBS = {
	{ name = "Head", width = 1.5 },
	{ name = "Torso", width = 2.1 },
	{ name = "Left Arm", width = 1.05 },
	{ name = "Right Arm", width = 1.05 },
	{ name = "Left Leg", width = 1.05 },
	{ name = "Right Leg", width = 1.05 },
}

local function flat(size: Vector3, material: Enum.Material, color: Color3): Part
	local part = Instance.new("Part")
	part.Name = "DGVfxShadow"
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Size = size
	part.Material = material
	part.Color = color
	part.Transparency = 1
	part.Parent = Emit.folder()
	return part
end

function Breakdown.play(character: Model, options: Options): () -> ()
	local root = character:FindFirstChild("HumanoidRootPart")
	local head = character:FindFirstChild("Head")
	if not root or not root:IsA("BasePart") or not head or not head:IsA("BasePart") then
		return function() end
	end
	local calm = Motion.isReduced()
	local ramp = Palette.emote("finalBreakdown") :: Palette.Ramp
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

	-- A red-orange light under his face from the start: it comes up as the laugh is held in, flares as he is thrown back,
	-- and goes as he folds over.
	local under = Instance.new("Attachment")
	under.Name = "EmoteUnderLight"
	under.Position = Vector3.new(0, -1.2, -0.9)
	under:SetAttribute("DGEmote", true)
	under.Parent = head
	table.insert(made, under)
	local lamp, release = Light.hold(under, LIGHT, 9, 2.2, 1.5)
	table.insert(stops, function()
		release(0.3)
	end)
	at(2.25, function()
		if not calm then
			lamp.Brightness = 7
			Clock.tween(0.7, Ease.outQuad, function(u)
				lamp.Brightness = 7 - 4 * u
			end)
		end
	end)
	at(4.2, function()
		release(1)
	end)

	-- The gather: embers drawn in to his chest in the third of a second before the throw back.
	at(1.9, function()
		Common.gather(root.Position + Vector3.new(0, 0.6, 0), ramp, 2.8, 0.35, 14, 0.45)
	end)

	-- His edges lit as he is thrown back.
	at(2.25, function()
		if not calm then
			table.insert(stops, Rim.glow(character, EDGE, 2, { fill = 0.1, fadeIn = 0.15, fadeOut = 0.6 }))
			if options.own then
				Screen.impact({ character }, 0.07)
			end
		end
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

	-- The floor under him, and the way the shadow lies: to his right and a little ahead, where a camera in front sees it.
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character, workspace.CurrentCamera :: Instance }
	local hit = workspace:Raycast(root.Position + Vector3.new(0, 1, 0), Vector3.new(0, -12, 0), params)
	local floorY = if hit then hit.Position.Y else root.Position.Y - 3
	local floor = Vector3.new(root.Position.X, floorY, root.Position.Z)
	local look = root.CFrame.LookVector
	local ahead = Vector3.new(look.X, 0, look.Z)
	ahead = if ahead.Magnitude > 0.01 then ahead.Unit else Vector3.new(0, 0, -1)
	local along = (CFrame.lookAt(Vector3.zero, ahead) * CFrame.Angles(0, math.rad(-55), 0)).LookVector
	along = Vector3.new(along.X, 0, along.Z).Unit
	local scale = if options.inCase then 0.7 else 1

	-- a stripe of shadow and a thin ember edge under it, for each box of his body
	local limbs = {}
	for _, spec in ipairs(LIMBS) do
		local part = character:FindFirstChild(spec.name)
		if part and part:IsA("BasePart") then
			local bar = flat(Vector3.new(spec.width, 0.05, 1), Enum.Material.SmoothPlastic, SHADOW)
			local edge = flat(Vector3.new(spec.width + 0.3, 0.04, 1), Enum.Material.Neon, EDGE)
			table.insert(made, bar)
			table.insert(made, edge)
			table.insert(limbs, { part = part, width = spec.width, bar = bar, edge = edge })
		end
	end
	local reach = 0 -- how far the shadow falls for each stud of height (0: under his feet, no shadow)
	local seen = 1 -- 1 hidden, 0 solid
	local function project(p: Vector3): Vector3
		local h = math.max(p.Y - floorY, 0)
		return Vector3.new(p.X + along.X * h * reach * scale, floorY + 0.07, p.Z + along.Z * h * reach * scale)
	end
	table.insert(
		stops,
		Clock.every(function()
			if gone or not root.Parent then
				return false
			end
			for _, limb in ipairs(limbs) do
				local part = limb.part
				if part.Parent and reach > 0.03 then
					local up = part.CFrame.UpVector
					local half = part.Size.Y / 2
					local a = project(part.Position + up * half)
					local b = project(part.Position - up * half)
					local mid = (a + b) / 2
					local length = (a - b).Magnitude
					local cf = if length > 0.02 then CFrame.lookAt(mid, b) else CFrame.new(mid)
					limb.bar.CFrame = cf
					limb.bar.Size = Vector3.new(limb.width, 0.05, length + limb.width * 0.6)
					limb.edge.CFrame = cf * CFrame.new(0, -0.01, 0)
					limb.edge.Size = Vector3.new(limb.width + 0.3, 0.04, length + limb.width * 0.6 + 0.3)
					limb.bar.Transparency = seen * 0.9 + 0.08
					limb.edge.Transparency = 0.45 + seen * 0.55
				else
					limb.bar.Transparency = 1
					limb.edge.Transparency = 1
				end
			end
			return true
		end)
	)

	-- It comes up from his feet while he holds the laugh in.
	at(0.3, function()
		Clock.tween(0.9, Ease.outQuad, function(u)
			reach = (if calm then 1.1 else 0.9) * u
			seen = 1 - u
		end)
	end)

	-- Thrown back: it lunges, the floor breaks in it, glass is thrown up, a dark mist rises.
	at(2.25, function()
		if not calm then
			local from = reach
			Clock.tween(0.14, Ease.outExpo, function(u)
				reach = from + (1.6 - from) * u
			end, function()
				Clock.tween(1.5, Ease.inOutSine, function(u)
					reach = 1.6 - 0.4 * u
				end)
			end)
		end
		for k, distance in ipairs({ 2.4, 5, 7.6 }) do
			local point = floor + along * distance * scale
			at(0.08 * (k - 1), function()
				Emit.burst(point + Vector3.new(0, 0.12, 0), {
					tex = "VfxCrackA",
					ramp = CRACK,
					size = { { 0, 5.5 * scale }, { 0.3, 7.5 * scale }, { 1, 7.5 * scale } },
					alpha = { { 0, 1 }, { 0.06, 0.05 }, { 0.65, 0.1 }, { 1, 1 } },
					life = 2.2,
					rot = { 0, 360 },
					face = "flat",
					speed = 0.001,
					light = 1,
					bright = 2.2,
				}, 1)
				if not calm then
					Emit.burst(point + Vector3.new(0, 0.3, 0), {
						tex = "VfxShards",
						ramp = CRACK,
						-- (grows in from nothing and shrinks away: the effect report's "pops in")
						size = { { 0, 0.15 }, { 0.15, 0.6 * scale }, { 0.7, 0.45 * scale }, { 1, 0 } },
						alpha = { { 0, 1 }, { 0.12, 0.05 }, { 0.75, 0.25 }, { 1, 1 } },
						life = { 0.7, 1.1 },
						speed = { 6, 12 },
						spread = { 40, 40 },
						accel = Vector3.new(0, -32, 0),
						rot = { 0, 360 },
						spin = { -240, 240 },
						light = 0.6,
						bright = 1.8,
					}, 6)
				end
			end)
		end
		-- (the dark layer, laid over the floor rather than added to it, so the blow reads in a lit room)
		Emit.burst(floor + along * 3 * scale + Vector3.new(0, 0.4, 0), {
			tex = "VfxMist",
			ramp = Common.shadow(ramp),
			size = { { 0, 3 * scale }, { 1, 6.5 * scale } },
			alpha = { { 0, 1 }, { 0.25, 0.55 }, { 0.75, 0.62 }, { 1, 1 } },
			life = { 1.6, 2.2 },
			speed = { 0.3, 1.1 },
			spread = { 85, 85 },
			rot = { 0, 360 },
			light = 0,
			lit = 0.2,
			z = -1,
		}, 4)
	end)

	-- He folds over: the shadow snaps back into his feet.
	at(4.2, function()
		local from = reach
		Clock.tween(calm and 0.6 or 0.26, Ease.inQuad, function(u)
			reach = from * (1 - u)
			seen = u
		end)
		if not calm then
			Emit.burst(floor + Vector3.new(0, 0.2, 0), {
				tex = "VfxSparks",
				ramp = CRACK,
				size = { { 0, 0.4 }, { 1, 0.06 } },
				alpha = { { 0, 1 }, { 0.1, 0.05 }, { 0.7, 0.3 }, { 1, 1 } },
				life = { 0.4, 0.8 },
				speed = { 4, 9 },
				spread = { 80, 80 },
				drag = 2.5,
				accel = Vector3.new(0, -10, 0),
				face = "along",
				bright = 1.8,
			}, 10)
		end
	end)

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
		for _, limb in ipairs(limbs) do
			limb.bar:Destroy()
			limb.edge:Destroy()
		end
		-- (the cracks already open live out their lives; then everything goes)
		Clock.after(0.6, function()
			for _, instance in ipairs(made) do
				instance:Destroy()
			end
		end)
	end
end

return Breakdown
