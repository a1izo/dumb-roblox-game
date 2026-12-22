--!strict
-- Menacing Pose 4 (plan 02): DIO's WRYYY, with time stopped. A fan of knives appears round you one by one and then HANGS, dead still,
-- the only thing in the room that does not move; when you change pose they all drop at once. The stillness is the effect, so a
-- hanging knife has no wobble, no glow pulse and no particles.
--
--   gather   the stop: specks drawn in to the chest (Small.tap's gather) before the first knife
--   hit      0.5 s the release: a crimson star and ring at the chest, sparks, one light (Small.tap)
--   body     twelve knives, one every 0.09 s from 0.55 s, each snapping in from nothing in 0.07 s with a small glint, then hanging
--            still in a fan on the screen round the body, tips out, the flat of the blade to the viewer
--   break-up when the pose ends they fall together, turning, and fade over half a second
--   residue  none: they are gone
--
-- Parts, not particles: 12 knives of five pieces; one emitter for the glints; Small.tap's own few for the release.
-- Reduce motion: they appear together and fade in, no glints, no release flash. Low graphics (`particles = false`): 8 knives, no particles.

local Clock = require(script.Parent.Parent.Clock)
local Ease = require(script.Parent.Parent.Ease)
local Emit = require(script.Parent.Parent.Emit)
local Palette = require(script.Parent.Parent.Palette)
local Small = require(script.Parent.Small)
local C = require(script.Parent.Common)

local Knives = {}

export type Options = {
	ramp: Palette.Ramp?,
	particles: boolean?, -- the release, the glints (on; off on Low graphics, with fewer knives)
	first: number?, -- seconds to the first knife (0.55)
}

export type Handle = { stop: () -> (), destroy: () -> () }

local STEEL = Color3.fromRGB(214, 222, 236)
local EVERY = 0.09
-- (the fan is wider than tall, two rings, the inner one turned half a step: radius right, radius up, angle offset in steps)
local RINGS: { { number } } = { { 3.7, 2.7, 0 }, { 2.6, 1.9, 0.5 } }

type Piece = { size: Vector3, at: CFrame, colour: Color3, steel: boolean, shape: Enum.PartType? }
type Knife = { parts: { Part }, offsets: { CFrame }, frame: CFrame, velocity: Vector3, spin: Vector3 }

function Knives.knives(root: BasePart, options: Options?): Handle
	local o = options or {}
	local ramp = C.ramp(o)
	local hot = C.hotter(ramp)
	local still = C.still()
	local particles = o.particles ~= false and not still
	local count = if o.particles == false then 8 else 12
	local first = o.first or 0.55
	local pieces: { Piece } = {
		{ size = Vector3.new(0.06, 0.36, 1.05), at = CFrame.new(0, 0, -0.12), colour = STEEL, steel = true }, -- the blade
		{ -- its point (a wedge: as tall as the blade at the back, nothing at the front)
			size = Vector3.new(0.06, 0.36, 0.6),
			at = CFrame.new(0, 0, -0.945),
			colour = STEEL,
			steel = true,
			shape = Enum.PartType.Wedge,
		},
		{ size = Vector3.new(0.1, 0.06, 1.0), at = CFrame.new(0, -0.17, -0.12), colour = ramp[2], steel = false }, -- a red edge
		{ size = Vector3.new(0.16, 0.5, 0.09), at = CFrame.new(0, 0, 0.43), colour = ramp[3], steel = false }, -- the guard
		{
			size = Vector3.new(0.12, 0.3, 0.6),
			at = CFrame.new(0, 0, 0.75),
			colour = ramp[3]:Lerp(Color3.new(0, 0, 0), 0.4),
			steel = false,
		}, -- the handle
	}
	local gone = false
	local falling = false
	local knives: { Knife } = {}
	local jobs: { () -> () } = {}

	local holder: Part? = nil
	local glint: ParticleEmitter? = nil
	if particles then
		local point = Emit.point(root.Position)
		holder = point
		glint = Emit.make(point, {
			name = "DGKnifeGlint",
			tex = "VfxGlint",
			ramp = hot,
			size = C.size("VfxGlint", 1.3, { { 0, 0 }, { 0.3, 1.3 }, { 1, 0 } }),
			alpha = { { 0, 0 }, { 0.5, 0.1 }, { 1, 1 } },
			life = 0.55,
			rot = { -14, 14 },
			bright = 2.2,
		})
	end

	-- the release: a star, a ring and sparks at the chest, with the specks drawn in first
	local cancelRelease: () -> () = if particles
		then Small.tap(root.Position, { ramp = ramp, scale = 1.5, gather = true, sparks = 10, lead = first - 0.05 })
		else function() end

	local function build(k: number): Knife?
		local camera = workspace.CurrentCamera
		if not camera or not root.Parent then
			return nil
		end
		local ring = RINGS[(k % #RINGS) + 1]
		local perRing = math.ceil(count / #RINGS)
		local angle = (((k // #RINGS) + ring[3]) / perRing) * math.pi * 2 + 0.3
		local cf = camera.CFrame
		local radial = cf.RightVector * math.cos(angle) + cf.UpVector * math.sin(angle)
		local at = root.Position
			+ cf.UpVector * 0.4
			+ cf.RightVector * math.cos(angle) * ring[1]
			+ cf.UpVector * math.sin(angle) * ring[2]
		-- (the blade lies along the radial line, tip out, and the flat of it faces the viewer)
		local across = radial:Cross(cf.LookVector)
		if across.Magnitude < 0.01 then
			across = cf.UpVector
		end
		local frame = CFrame.lookAt(at, at + radial, across.Unit)
		local parts: { Part } = {}
		local offsets: { CFrame } = {}
		for _, piece in ipairs(pieces) do
			table.insert(
				parts,
				C.part({
					name = "DGKnife",
					size = piece.size * 0.2,
					cframe = frame * piece.at,
					colour = piece.colour,
					transparency = 1,
					material = if piece.steel then Enum.Material.SmoothPlastic else Enum.Material.Neon,
					shape = piece.shape,
				})
			)
			table.insert(offsets, piece.at)
		end
		-- (snap in: from a fifth of its size and clear to full size and solid in 0.07 s; Reduce motion fades in softly at full size)
		table.insert(
			jobs,
			Clock.tween(if still then 0.2 else 0.07, Ease.outQuad, function(u: number)
				for i, part in ipairs(parts) do
					if part.Parent and not falling then
						part.Size = pieces[i].size * (if still then 1 else 0.2 + 0.8 * u)
						part.CFrame = frame * offsets[i]
						part.Transparency = 1 - u
					end
				end
			end)
		)
		if glint and holder then
			holder.Position = at
			glint:Emit(1)
		end
		return { parts = parts, offsets = offsets, frame = frame, velocity = Vector3.zero, spin = Vector3.zero }
	end

	local began = Clock.now()
	local made = 0
	local stopMaking = Clock.every(function(_, now)
		if gone or falling then
			return false
		end
		if still then
			-- (Reduce motion: all of them at once, as the first moment passes)
			if now - began >= first then
				while made < count do
					local knife = build(made)
					if knife then
						table.insert(knives, knife)
					end
					made += 1
				end
				return false
			end
			return true
		end
		while made < count and now - began >= first + made * EVERY do
			local knife = build(made)
			if knife then
				table.insert(knives, knife)
			end
			made += 1
		end
		return made < count
	end)

	local function cleanup()
		for _, knife in ipairs(knives) do
			for _, part in ipairs(knife.parts) do
				part:Destroy()
			end
		end
		table.clear(knives)
		if holder then
			holder:Destroy()
		end
	end

	return {
		stop = function()
			if falling or gone then
				return
			end
			falling = true
			stopMaking()
			cancelRelease()
			local random = Random.new(11)
			for _, knife in ipairs(knives) do
				knife.velocity =
					Vector3.new(random:NextNumber(-2, 2), random:NextNumber(0.5, 3), random:NextNumber(-2, 2))
				knife.spin = Vector3.new(random:NextNumber(-5, 5), random:NextNumber(-5, 5), random:NextNumber(-5, 5))
			end
			local began2 = Clock.now()
			table.insert(
				jobs,
				Clock.every(function(dt, now)
					local u = math.clamp((now - began2) / 0.55, 0, 1)
					for _, knife in ipairs(knives) do
						knife.velocity += Vector3.new(0, -42 * dt, 0)
						local turn = CFrame.Angles(knife.spin.X * dt, knife.spin.Y * dt, knife.spin.Z * dt)
						knife.frame = CFrame.new(knife.frame.Position + knife.velocity * dt)
							* (knife.frame.Rotation * turn)
						for i, part in ipairs(knife.parts) do
							if part.Parent then
								part.CFrame = knife.frame * knife.offsets[i]
								part.Transparency = u
							end
						end
					end
					if u >= 1 then
						cleanup()
						return false
					end
					return true
				end)
			)
		end,
		destroy = function()
			if gone then
				return
			end
			gone = true
			falling = true
			stopMaking()
			cancelRelease()
			for _, cancel in ipairs(jobs) do
				cancel()
			end
			cleanup()
		end,
	}
end

return Knives
