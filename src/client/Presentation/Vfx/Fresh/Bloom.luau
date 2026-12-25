--!strict
-- Menacing Pose 2 (plan 02): Giorno, Gold Experience gives life. Life springs up: gold shoots climb out of the floor round your
-- feet, unrolling leaves as they go, each opening a five-petal flower at its tip, while butterflies lift off and circle you.
--
--   gather   specks drawn in to the chest (Small.tap's gather)
--   hit      0.5 s the release: a gold star and ring at the chest, sparks, one light (Small.tap)
--   body     seven shoots grow one after another over about a second (each curling as it climbs), leaves opening along them, a
--            flower popping open at each tip with a puff of gold pollen; three butterflies flap round you
--   break-up when the pose ends the flowers close and everything sinks back into the floor, the butterflies lift away and fade
--   residue  the last pollen drifting up
--
-- All of it is parts shaped by a sphere mesh (a leaf, a petal and a wing are squashed spheres): no new picture, no particles but
-- the pollen. It is polished gold, lit by its own soft light, and only the flowers' hearts glow: all of it glowing was flat yellow
-- shapes with no form (2026-12-25). Reduce motion: the garden is there at once and fades in, the butterflies hang still. Low graphics
-- (`particles = false`): four shoots, one butterfly, no pollen.

local Clock = require(script.Parent.Parent.Clock)
local Ease = require(script.Parent.Parent.Ease)
local Emit = require(script.Parent.Parent.Emit)
local Palette = require(script.Parent.Parent.Palette)
local Small = require(script.Parent.Small)
local C = require(script.Parent.Common)

local Bloom = {}

export type Options = {
	ramp: Palette.Ramp?,
	particles: boolean?, -- the release, the pollen, the full garden (on)
	first: number?, -- seconds to the release (0.5)
	floor: number?, -- studs from the root down to the floor (3)
}

export type Handle = { stop: () -> (), destroy: () -> () }

-- Where the shoots stand, as (degrees round the body, studs out, height in studs): low at the front so nobody's face is crossed.
local SHOOTS: { { number } } = {
	{ 90, 2.3, 2.6 },
	{ 250, 2.6, 3.0 },
	{ 150, 2.0, 1.7 },
	{ 30, 2.9, 1.9 },
	{ 200, 3.2, 2.2 },
	{ 320, 2.2, 1.3 },
	{ 120, 3.4, 1.4 },
}
local SEGMENTS = 9 -- pieces of one stem
local STAGGER = 0.11 -- seconds between shoots
local GROW = 0.75 -- seconds for a shoot to reach its height

local GOLD = Enum.Material.SmoothPlastic

-- A squashed sphere: a block part wearing a sphere mesh, so it can be as thin and long as a leaf.
local function leaf(size: Vector3, colour: Color3, material: Enum.Material?): Part
	local p = C.part({
		name = "DGBloom",
		size = size,
		cframe = CFrame.identity,
		colour = colour,
		transparency = 1,
		material = material,
	})
	local mesh = Instance.new("SpecialMesh")
	mesh.MeshType = Enum.MeshType.Sphere
	mesh.Parent = p
	if material == GOLD then
		p.Reflectance = 0.16
	end
	return p
end

type Piece = { part: Part, size: Vector3, at: CFrame, from: number, to: number, solid: number }

type Shoot = { pieces: { Piece }, born: number, tip: Vector3, popped: boolean, base: Vector3 }

type Fly = { body: Part, left: Part, right: Part, phase: number, radius: number, height: number, speed: number }

function Bloom.bloom(root: BasePart, options: Options?): Handle
	local o = options or {}
	local ramp = C.ramp(o)
	local still = C.still()
	local particles = o.particles ~= false
	local first = o.first or 0.5
	local floor = root.Position - Vector3.new(0, o.floor or 3, 0)
	local gold, pale, deep = ramp[2], ramp[1], ramp[3]:Lerp(ramp[2], 0.35)
	local yaw = math.atan2(-root.CFrame.LookVector.X, -root.CFrame.LookVector.Z)
	local turn = CFrame.Angles(0, yaw, 0)
	local random = Random.new(21)
	local count = if particles then #SHOOTS else 4
	local shoots: { Shoot } = {}
	local flies: { Fly } = {}

	local holder: Part? = nil
	local pollen: ParticleEmitter? = nil
	local release: () -> () = function() end
	if particles and not still then
		release =
			Small.tap(root.Position, { ramp = ramp, scale = 1.5, gather = true, sparks = 10, lead = first - 0.05 })
	end
	if particles then
		local point = Emit.point(floor)
		holder = point
		pollen = Emit.make(point, {
			name = "DGBloomPollen",
			tex = "VfxGlint",
			ramp = C.hotter(ramp),
			size = { { 0, 0 }, { 0.3, 0.42 }, { 1, 0 } },
			alpha = { { 0, 0.1 }, { 0.6, 0.2 }, { 1, 1 } },
			life = { 0.7, 1.5 },
			speed = { 0.6, 2.4 },
			spread = 180,
			accel = Vector3.new(0, 1.2, 0),
			drag = 2,
			rot = { 0, 90 },
			bright = 1.8,
		})
	end

	-- the light the gold is seen by, coming up as the garden grows
	local lamp = Emit.point(floor + Vector3.new(0, 1.6, 0))
	local glow = Instance.new("PointLight")
	glow.Color = Color3.fromRGB(255, 214, 140)
	glow.Range = 9
	glow.Brightness = 0
	glow.Parent = lamp

	-- one shoot's pieces, laid out in the world now and revealed as it grows (from..to are shares of the growth)
	local function plant(k: number): Shoot
		local spec = SHOOTS[k]
		local around = turn * CFrame.Angles(0, math.rad(spec[1]), 0)
		local out = around.LookVector
		local base = floor + out * spec[2]
		local height = spec[3]
		local side = around.RightVector
		local curl = random:NextNumber(0.25, 0.55) * (if k % 2 == 0 then 1 else -1)
		local function point(u: number): Vector3
			return base + Vector3.new(0, height * u, 0) + side * math.sin(u * math.pi * 1.5) * curl + out * u * u * 0.35
		end
		local pieces: { Piece } = {}
		for i = 1, SEGMENTS do
			local a, b = point((i - 1) / SEGMENTS), point(i / SEGMENTS)
			local long = (b - a).Magnitude
			local thick = 0.16 * (1 - 0.6 * (i / SEGMENTS))
			local frame = CFrame.lookAt((a + b) / 2, b)
			local part = leaf(Vector3.new(thick, thick, long * 1.5), deep, GOLD)
			table.insert(pieces, {
				part = part,
				size = part.Size,
				at = frame,
				from = (i - 1) / SEGMENTS * 0.8,
				to = i / SEGMENTS * 0.8,
				solid = 1,
			})
		end
		-- (two leaves up the stem, one on each side)
		for i, u in ipairs({ 0.34, 0.62 }) do
			local at = point(u)
			local way = side * (if i == 1 then 1 else -1) + Vector3.new(0, 0.5, 0)
			local long = 0.55 + height * 0.1
			local frame = CFrame.lookAt(at, at + way) * CFrame.new(0, 0, -long / 2) * CFrame.Angles(0, 0, math.rad(35))
			local part = leaf(Vector3.new(long * 0.55, 0.06, long), gold, GOLD)
			table.insert(
				pieces,
				{ part = part, size = part.Size, at = frame, from = u * 0.8, to = u * 0.8 + 0.2, solid = 0.85 }
			)
		end
		-- (the flower: five petals round a pale heart, its face turned up and out so it is seen from standing height)
		local tip = point(1)
		local facing = CFrame.lookAt(tip, tip + (Vector3.new(0, 1, 0) + out * 0.9).Unit, side)
		local wide = 0.34 + height * 0.07
		for i = 0, 4 do
			local frame = facing * CFrame.Angles(0, 0, math.rad(i * 72 + k * 17)) * CFrame.new(0, wide * 0.62, -0.04)
			local part = leaf(Vector3.new(wide * 0.8, wide * 1.15, 0.1), if i % 2 == 0 then pale else gold, GOLD)
			table.insert(pieces, { part = part, size = part.Size, at = frame, from = 0.8, to = 1, solid = 0.9 })
		end
		local heart = leaf(Vector3.new(wide * 0.6, wide * 0.6, 0.22), gold:Lerp(Color3.fromRGB(255, 150, 40), 0.45))
		heart.Material = Enum.Material.Neon
		table.insert(pieces, {
			part = heart,
			size = heart.Size,
			at = facing * CFrame.new(0, 0, -0.1),
			from = 0.82,
			to = 1,
			solid = 1,
		})
		return { pieces = pieces, born = 0, tip = tip, popped = false, base = base }
	end

	local function butterfly(i: number): Fly
		local body = leaf(Vector3.new(0.09, 0.09, 0.38), deep, GOLD)
		local left = leaf(Vector3.new(0.46, 0.04, 0.34), pale, GOLD)
		local right = leaf(Vector3.new(0.46, 0.04, 0.34), pale, GOLD)
		return {
			body = body,
			left = left,
			right = right,
			phase = i * 2.1,
			radius = 2.1 + i * 0.35,
			height = -0.4 + i * 0.85,
			speed = 1.5 - i * 0.2,
		}
	end

	-- grows a shoot to `u` of its height (0 gone, 1 full), `fade` its solidity
	local function show(shoot: Shoot, u: number, fade: number)
		for _, piece in ipairs(shoot.pieces) do
			local p = math.clamp((u - piece.from) / math.max(0.01, piece.to - piece.from), 0, 1)
			if p <= 0 then
				piece.part.Transparency = 1
			else
				local grow = if still then 1 else Ease.outBack(p)
				piece.part.Size = piece.size * math.max(0.05, grow)
				piece.part.CFrame = piece.at
				piece.part.Transparency = 1 - piece.solid * fade * math.min(1, p * 2)
			end
		end
	end

	local function flap(fly: Fly, now: number, age: number, fade: number, lift: number)
		local a = fly.phase + (if still then 0 else age * fly.speed)
		local bob = if still then 0 else math.sin(now * 3 + fly.phase) * 0.25
		local at = root.Position
			+ turn * Vector3.new(math.cos(a) * fly.radius, fly.height + bob + lift, math.sin(a) * fly.radius)
		local ahead = turn * Vector3.new(-math.sin(a), 0, math.cos(a))
		local frame = CFrame.lookAt(at, at + ahead)
		local open = if still then 0.5 else math.sin(now * 16 + fly.phase) * 0.9 + 0.2
		fly.body.CFrame = frame
		fly.left.CFrame = frame * CFrame.Angles(0, 0, -open) * CFrame.new(-0.25, 0, 0)
		fly.right.CFrame = frame * CFrame.Angles(0, 0, open) * CFrame.new(0.25, 0, 0)
		fly.body.Transparency = 1 - fade
		fly.left.Transparency = 1 - 0.85 * fade
		fly.right.Transparency = 1 - 0.85 * fade
	end

	local began = Clock.now()
	local leaving = false
	local leftAt = 0
	local gone = false
	local planted = false

	local function destroyAll()
		for _, shoot in ipairs(shoots) do
			for _, piece in ipairs(shoot.pieces) do
				piece.part:Destroy()
			end
		end
		for _, fly in ipairs(flies) do
			fly.body:Destroy()
			fly.left:Destroy()
			fly.right:Destroy()
		end
		table.clear(shoots)
		table.clear(flies)
		lamp:Destroy()
		if holder then
			local point = holder
			Clock.after(1.6, function()
				point:Destroy()
			end)
		end
	end

	local stopLoop = Clock.every(function(_, now)
		if gone then
			return false
		end
		local t = now - began
		if not planted then
			if t < first then
				return not leaving
			end
			planted = true
			for k = 1, count do
				local shoot = plant(k)
				shoot.born = now + (if still then 0 else (k - 1) * STAGGER)
				table.insert(shoots, shoot)
			end
			for i = 1, if particles then 3 else 1 do
				table.insert(flies, butterfly(i))
			end
		end
		local down = if leaving then math.clamp((now - leftAt) / 0.55, 0, 1) else 0
		for _, shoot in ipairs(shoots) do
			local u = math.clamp((now - shoot.born) / GROW, 0, 1)
			local fade = if still then math.clamp((now - shoot.born) / 0.4, 0, 1) else 1
			-- (a gentle push upward that slows: the growth of something alive, not a lift)
			local grown = if still then 1 else Ease.outCubic(u)
			show(shoot, grown * (if still then 1 else 1 - down), fade * (1 - down))
			if not shoot.popped and u >= 0.85 and not leaving then
				shoot.popped = true
				if holder and pollen then
					holder.Position = shoot.tip
					pollen:Emit(math.max(1, math.floor(7 * Emit.share() + 0.5)))
				end
			end
		end
		local age = t - first
		glow.Brightness = 1.5 * math.clamp(age / 0.9, 0, 1) * (1 - down)
		for _, fly in ipairs(flies) do
			flap(fly, now, age, math.clamp(age / 0.6, 0, 1) * (1 - down), if still then 0 else down * 2)
		end
		if leaving and down >= 1 then
			destroyAll()
			return false
		end
		return true
	end)

	return {
		stop = function()
			if leaving or gone then
				return
			end
			leaving = true
			leftAt = Clock.now()
			release()
			if not planted then
				gone = true
				stopLoop()
				destroyAll()
			end
		end,
		destroy = function()
			if gone then
				return
			end
			gone = true
			stopLoop()
			release()
			destroyAll()
		end,
	}
end

return Bloom
