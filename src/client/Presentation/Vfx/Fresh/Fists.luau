--!strict
-- Menacing Pose 5 (plan 02): Jotaro's point, ORA ORA. A flurry of see-through fists hammers forward along the pointing arm: a
-- volley of ten, a beat of nothing, a volley again, each fist punching out three studs in an eighth of a second and ending in a
-- small white crack.
--
--   gather   specks drawn in to the chest (Small.tap's gather)
--   hit      0.55 s the release: a star and ring at the chest, sparks, one light (Small.tap), then the first fist
--   body     volleys of ten fists, one every 0.07 s, from scattered places round the arm, each with its forearm behind it, out
--            along the arm and gone; each ends in a crack of light and a few sparks
--   break-up the fists in flight finish and fade; no more come
--   residue  the last sparks
--
-- A pool of six fists (six pieces each), moved and reused; two emitters on one held point for the cracks. Reduce motion: no
-- flurry: three fists stand still in a fan along the arm and fade in. Low graphics (`particles = false`): fewer fists, no cracks.

local Clock = require(script.Parent.Parent.Clock)
local Ease = require(script.Parent.Parent.Ease)
local Emit = require(script.Parent.Parent.Emit)
local Palette = require(script.Parent.Parent.Palette)
local Small = require(script.Parent.Small)
local C = require(script.Parent.Common)

local Fists = {}

export type Options = {
	ramp: Palette.Ramp?,
	particles: boolean?, -- the release and the cracks (on)
	first: number?, -- seconds to the first fist (0.6)
}

export type Handle = { stop: () -> (), destroy: () -> () }

local VOLLEY = 10 -- fists in a volley
local EVERY = 0.07 -- seconds between fists
local PERIOD = 1.7 -- seconds from one volley's start to the next
local FLIGHT = 0.13 -- seconds out
local FADE = 0.16 -- seconds fading at full reach

-- One fist in its own frame (-Z is the way it punches): the hand, four knuckles across the front, the thumb under them, and the
-- forearm streaking behind.
local PIECES: { { size: Vector3, at: CFrame, solid: number } } = {
	{ size = Vector3.new(0.72, 0.68, 0.6), at = CFrame.new(0, 0, 0), solid = 0.8 },
	{ size = Vector3.new(0.16, 0.24, 0.18), at = CFrame.new(-0.27, 0.16, -0.37), solid = 0.95 },
	{ size = Vector3.new(0.16, 0.24, 0.18), at = CFrame.new(-0.09, 0.19, -0.38), solid = 0.95 },
	{ size = Vector3.new(0.16, 0.24, 0.18), at = CFrame.new(0.09, 0.19, -0.38), solid = 0.95 },
	{ size = Vector3.new(0.16, 0.24, 0.18), at = CFrame.new(0.27, 0.16, -0.37), solid = 0.95 },
	{ size = Vector3.new(0.46, 0.44, 1.7), at = CFrame.new(0, -0.02, 1.1), solid = 0.4 },
}

type Fist = { parts: { Part }, born: number, from: Vector3, dir: Vector3, cracked: boolean, live: boolean }

function Fists.fists(character: Model, root: BasePart, options: Options?): Handle
	local o = options or {}
	local ramp = C.ramp(o)
	local hot = C.hotter(ramp)
	local still = C.still()
	local particles = o.particles ~= false and not still
	local volley = if o.particles == false then 6 else VOLLEY
	local first = o.first or 0.6
	local arm = character:FindFirstChild("Right Arm")
	local gone = false
	local going = true
	local random = Random.new(5)
	local pool: { Fist } = {}

	local function make(): Fist
		local parts: { Part } = {}
		for i, piece in ipairs(PIECES) do
			table.insert(
				parts,
				C.part({
					name = "DGFist",
					size = piece.size,
					cframe = root.CFrame,
					colour = if i > 1 and i < 6 then ramp[1]:Lerp(ramp[2], 0.6) else ramp[2],
					transparency = 1,
				})
			)
		end
		return { parts = parts, born = 0, from = Vector3.zero, dir = Vector3.zAxis, cracked = true, live = false }
	end

	local holder: Part? = nil
	local crack: ParticleEmitter? = nil
	local sparks: ParticleEmitter? = nil
	local release: () -> () = function() end
	if particles then
		release =
			Small.tap(root.Position, { ramp = ramp, scale = 1.4, gather = true, sparks = 10, lead = first - 0.05 })
		local point = Emit.point(root.Position)
		holder = point
		crack = Emit.make(point, {
			name = "DGFistCrack",
			tex = "VfxGlint",
			ramp = hot,
			size = C.size("VfxGlint", 1.1, { { 0, 0 }, { 0.3, 1.1 }, { 1, 0 } }),
			alpha = { { 0, 0 }, { 0.5, 0.2 }, { 1, 1 } },
			life = 0.55,
			rot = { 0, 90 },
			bright = 1.6,
		})
		sparks = Emit.make(point, {
			name = "DGFistSparks",
			tex = "VfxSparks",
			ramp = hot,
			size = { { 0, 0.4 }, { 1, 0.08 } },
			alpha = { { 0, 1 }, { 0.08, 0 }, { 0.7, 0.25 }, { 1, 1 } },
			life = { 0.2, 0.4 },
			speed = { 6, 14 },
			drag = 3,
			spread = 180,
			face = "along",
			bright = 1.5,
		})
	end

	-- where the arm points, and where its hand is (an R6 arm hangs down its own -Y)
	local function aim(): (Vector3, Vector3)
		if arm and arm:IsA("BasePart") and arm.Parent then
			local down = -arm.CFrame.UpVector
			return arm.Position + down * 1.0, down
		end
		return root.Position + root.CFrame.LookVector, root.CFrame.LookVector
	end

	local function launch(fist: Fist, now: number)
		local tip, dir = aim()
		local side = dir:Cross(Vector3.yAxis)
		side = if side.Magnitude > 0.05 then side.Unit else root.CFrame.RightVector
		local up = side:Cross(dir).Unit
		-- (scattered round the arm, never on the same spot twice running: an angle and a distance from the arm's line)
		local angle = random:NextNumber(0, math.pi * 2)
		local out = random:NextNumber(0.35, 1.25)
		fist.from = tip + side * math.cos(angle) * out + up * math.sin(angle) * out * 0.9 - dir * 0.9
		fist.dir = (dir + side * random:NextNumber(-0.08, 0.08) + up * random:NextNumber(-0.06, 0.06)).Unit
		fist.born = now
		fist.cracked = false
		fist.live = true
	end

	local function place(fist: Fist, reach: number, solid: number)
		local at = fist.from + fist.dir * reach
		local frame = CFrame.lookAt(at, at + fist.dir)
		for i, part in ipairs(fist.parts) do
			local piece = PIECES[i]
			part.CFrame = frame * piece.at
			part.Transparency = 1 - piece.solid * solid
		end
	end

	local began = Clock.now()
	local launched = 0

	if still then
		-- (Reduce motion: three fists standing in a fan along the arm, faded in once)
		for i = 1, 3 do
			local fist = make()
			table.insert(pool, fist)
			Clock.after(first, function()
				if gone or not going then
					return
				end
				launch(fist, Clock.now())
				Clock.tween(0.3, Ease.outQuad, function(u)
					if not gone and going then
						place(fist, 0.6 + i * 0.7, u * 0.8)
					end
				end)
			end)
		end
	end

	local stopLoop = Clock.every(function(_, now)
		if gone then
			return false
		end
		if still then
			return going
		end
		if going then
			local t = now - began - first
			while t >= 0 do
				local due = (launched // volley) * PERIOD + (launched % volley) * EVERY
				if t < due then
					break
				end
				local fist: Fist? = nil
				for _, one in ipairs(pool) do
					if not one.live then
						fist = one
						break
					end
				end
				if not fist and #pool < 6 then
					local made = make()
					table.insert(pool, made)
					fist = made
				end
				if fist then
					launch(fist, now)
				end
				launched += 1
			end
		end
		local busy = false
		for _, fist in ipairs(pool) do
			if fist.live then
				local age = now - fist.born
				local out = Ease.outQuart(math.clamp(age / FLIGHT, 0, 1))
				local solid = if age < FLIGHT
					then math.min(1, age / 0.03)
					else 1 - math.clamp((age - FLIGHT) / FADE, 0, 1)
				place(fist, out * 3.2, solid)
				if not fist.cracked and age >= FLIGHT * 0.7 then
					fist.cracked = true
					if holder and crack and sparks then
						holder.Position = fist.from + fist.dir * 3.6
						crack:Emit(1)
						sparks:Emit(math.max(1, math.floor(3 * Emit.share() + 0.5)))
					end
				end
				if age >= FLIGHT + FADE then
					fist.live = false
				else
					busy = true
				end
			end
		end
		return going or busy
	end)

	local function destroyAll()
		for _, fist in ipairs(pool) do
			for _, part in ipairs(fist.parts) do
				part:Destroy()
			end
		end
		table.clear(pool)
		if holder then
			holder:Destroy()
		end
	end

	return {
		stop = function()
			if not going or gone then
				return
			end
			going = false
			release()
			Clock.after(0.7, function()
				gone = true
				stopLoop()
				destroyAll()
			end)
		end,
		destroy = function()
			if gone then
				return
			end
			gone = true
			going = false
			stopLoop()
			release()
			destroyAll()
		end,
	}
end

return Fists
