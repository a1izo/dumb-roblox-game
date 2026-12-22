--!strict
-- Blindfold Lift, waiting (plan 02): Gojo's Infinity. Things drift in at you and STOP, dead, at a bubble nobody can see: pebbles,
-- dust and sparks fly in from all sides, slow to nothing about three and a half studs out and hang there, each one marking the
-- wall it hit with a small blue ripple, until it loses heart and crumbles.
--
--   gather   the first pieces coming in
--   hit      each arrival: the piece stops, a ripple and a star open on the bubble where it touched
--   body     up to eighteen pieces hanging round you, more arriving all the time
--   break-up each fades where it hangs after a few seconds; when the emote ends they all drop and fade
--   residue  the last ripples
--
-- A pool of small parts, moved and reused; two emitters on one held point for the ripples, a small release as it switches on. Reduce motion: the pieces are simply
-- there, hanging, fading in and out. Low graphics (`particles = false`): eight pieces, no ripples.

local Clock = require(script.Parent.Parent.Clock)
local Ease = require(script.Parent.Parent.Ease)
local Emit = require(script.Parent.Parent.Emit)
local Palette = require(script.Parent.Parent.Palette)
local Small = require(script.Parent.Small)
local C = require(script.Parent.Common)

local Infinity = {}

export type Options = {
	ramp: Palette.Ramp?,
	particles: boolean?, -- the ripples, the full swarm (on)
}

export type Handle = { stop: () -> (), destroy: () -> () }

local BUBBLE = 3.5 -- studs from the chest: where everything stops
local FROM = 7.5 -- studs it comes from
local FLIGHT = 0.85 -- seconds in
local HANG = 3.4 -- seconds hanging
local FADE = 0.6

type Bit = {
	part: Part,
	kind: number, -- 1 pebble, 2 spark, 3 mote
	dir: Vector3,
	born: number,
	stop: number, -- its own distance from the chest
	tilt: CFrame,
	size: Vector3,
	stopped: boolean,
	live: boolean,
	drop: Vector3,
}

function Infinity.infinity(root: BasePart, options: Options?): Handle
	local o = options or {}
	local ramp = C.ramp(o)
	local hot = C.hotter(ramp)
	local still = C.still()
	local particles = o.particles ~= false
	local most = if particles then 18 else 8
	local every = if particles then 0.2 else 0.45
	local random = Random.new(31)
	local bits: { Bit } = {}

	local holder: Part? = nil
	local ripple: ParticleEmitter? = nil
	local star: ParticleEmitter? = nil
	if particles and not still then
		local point = Emit.point(root.Position)
		holder = point
		ripple = Emit.make(point, {
			name = "DGInfinityRipple",
			tex = "VfxShock",
			ramp = ramp,
			size = C.size("VfxShock", 1.7, { { 0, 0.4 }, { 0.5, 1.5 }, { 1, 1.7 } }),
			alpha = { { 0, 0.25 }, { 0.5, 0.5 }, { 1, 1 } },
			life = 0.55,
			rot = { 0, 360 },
			bright = 1.4,
		})
		star = Emit.make(point, {
			name = "DGInfinityStar",
			tex = "VfxGlint",
			ramp = hot,
			size = C.size("VfxGlint", 0.9, { { 0, 0 }, { 0.3, 0.9 }, { 1, 0 } }),
			alpha = { { 0, 0 }, { 0.5, 0.15 }, { 1, 1 } },
			life = 0.55,
			rot = { -20, 20 },
			bright = 2.1,
		})
	end

	local function chest(): Vector3
		return root.Position + Vector3.new(0, 0.5, 0)
	end
	-- (it switches on: a small cold star and ring at the chest, one light)
	local release: () -> () = if particles and not still
		then Small.tap(chest(), { ramp = ramp, scale = 1.0, sparks = 6, lead = 0.05 })
		else function() end

	local function make(): Bit
		local roll = #bits % 5
		local kind = if roll == 0 or roll == 3 then 1 elseif roll == 4 then 3 else 2
		local size = if kind == 1
			then Vector3.new(random:NextNumber(0.2, 0.42), random:NextNumber(0.18, 0.34), random:NextNumber(0.2, 0.4))
			elseif kind == 2 then Vector3.new(0.07, 0.07, 0.6)
			else Vector3.new(0.13, 0.13, 0.13)
		local part = C.part({
			name = "DGInfinityBit",
			size = size,
			cframe = root.CFrame,
			colour = if kind == 1 then Color3.fromRGB(88, 92, 104) elseif kind == 2 then ramp[1] else ramp[2],
			transparency = 1,
			material = if kind == 1 then Enum.Material.Slate else Enum.Material.Neon,
			shape = if kind == 3 then Enum.PartType.Ball else nil,
		})
		return {
			part = part,
			kind = kind,
			dir = Vector3.xAxis,
			born = 0,
			stop = BUBBLE,
			tilt = CFrame.identity,
			size = size,
			stopped = false,
			live = false,
			drop = Vector3.zero,
		}
	end

	local function launch(bit: Bit, now: number)
		-- (from anywhere round the front, sides and back, between knee height and above the head: never up out of the floor)
		local angle = random:NextNumber(0, math.pi * 2)
		local rise = random:NextNumber(-0.35, 0.75)
		bit.dir = Vector3.new(math.cos(angle), rise, math.sin(angle)).Unit
		bit.born = now
		bit.stop = BUBBLE + random:NextNumber(-0.25, 0.25)
		bit.tilt = CFrame.Angles(random:NextNumber(0, 6), random:NextNumber(0, 6), random:NextNumber(0, 6))
		bit.stopped = false
		bit.live = true
		bit.drop = Vector3.zero
	end

	local function place(bit: Bit, distance: number, solid: number, stretch: number)
		local at = chest() + bit.dir * distance + bit.drop
		if bit.kind == 2 then
			bit.part.Size = Vector3.new(bit.size.X, bit.size.Y, bit.size.Z * stretch)
			bit.part.CFrame = CFrame.lookAt(at, at - bit.dir)
		else
			bit.part.CFrame = CFrame.new(at) * bit.tilt
		end
		bit.part.Transparency = 1 - solid
	end

	local began = Clock.now()
	local due = 0
	local leaving = false
	local leftAt = 0
	local gone = false

	local function destroyAll()
		for _, bit in ipairs(bits) do
			bit.part:Destroy()
		end
		table.clear(bits)
		if holder then
			local point = holder
			Clock.after(0.8, function()
				point:Destroy()
			end)
		end
	end

	local stopLoop = Clock.every(function(dt, now)
		if gone then
			return false
		end
		if not root.Parent then
			return true
		end
		if not leaving and now - began >= due then
			due += every
			local free: Bit? = nil
			for _, bit in ipairs(bits) do
				if not bit.live then
					free = bit
					break
				end
			end
			if not free and #bits < most then
				local made = make()
				table.insert(bits, made)
				free = made
			end
			if free then
				launch(free, now)
			end
		end
		local down = if leaving then math.clamp((now - leftAt) / 0.5, 0, 1) else 0
		for _, bit in ipairs(bits) do
			if bit.live then
				local age = now - bit.born
				local u = if still then 1 else math.clamp(age / FLIGHT, 0, 1)
				-- (in fast, then stopped short: most of the way in the first third, the last of it crawling)
				local distance = FROM + (bit.stop - FROM) * Ease.outQuint(u)
				local solid = if still then math.clamp(age / FADE, 0, 1) else math.clamp(age / 0.15, 0, 1)
				local over = age - FLIGHT - HANG
				if over > 0 then
					solid *= 1 - math.clamp(over / FADE, 0, 1)
				end
				if leaving then
					bit.drop += Vector3.new(0, -14 * dt * down, 0)
					solid *= 1 - down
				end
				place(bit, distance, solid, if u < 0.5 then 1 + (1 - u * 2) * 1.6 else 1)
				if not bit.stopped and not leaving and u >= 0.6 then
					bit.stopped = true
					if holder and ripple and star then
						holder.Position = chest() + bit.dir * (bit.stop + 0.1)
						ripple:Emit(1)
						star:Emit(1)
					end
				end
				if over >= FADE then
					bit.live = false
				end
			end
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

return Infinity
