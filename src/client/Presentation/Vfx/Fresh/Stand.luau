--!strict
-- Menacing Pose 3 (plan 02): Jotaro's Star Platinum stance. Your Stand: a see-through double of your own body, a third bigger,
-- rises behind you and takes up the same pose a half-beat late. It is built from your own limbs, copied every frame, so it holds
-- whatever pose you hold; it stands BEHIND you as the viewer sees it (the far side from the camera), whoever the viewer is.
--
--   gather   specks drawn in to the chest (Small.tap's gather)
--   hit      0.5 s the summoning: a star, a ring and sparks at the chest, one light (Small.tap); the double starts to rise
--   body     the double rises and clears from nothing to a third see-through over 0.4 s (it eases out past its place and settles),
--            then holds the pose; cold sparks rise off its shoulders
--   break-up the double fades and sinks back into you in 0.35 s when the pose ends
--   residue  the last sparks drifting up
--
-- Parts: six limbs, copied; one emitter for the sparks. Reduce motion: it fades in where it stands, no rise and no release flash.
-- Low graphics (`particles = false`): the double alone.

local Clock = require(script.Parent.Parent.Clock)
local Ease = require(script.Parent.Parent.Ease)
local Emit = require(script.Parent.Parent.Emit)
local Palette = require(script.Parent.Parent.Palette)
local Small = require(script.Parent.Small)
local C = require(script.Parent.Common)

local Stand = {}

export type Options = {
	ramp: Palette.Ramp?,
	particles: boolean?, -- the release and the rising sparks (on)
	first: number?, -- seconds to the summoning (0.5)
	scale: number?, -- how much bigger than you (1.33)
}

export type Handle = { stop: () -> (), destroy: () -> () }

local LIMBS = { "Head", "Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg" }

type Limb = { real: BasePart, ghost: Part }

function Stand.stand(character: Model, root: BasePart, options: Options?): Handle
	local o = options or {}
	local ramp = C.ramp(o)
	local hot = C.hotter(ramp)
	local still = C.still()
	local particles = o.particles ~= false and not still
	local first = o.first or 0.5
	local k = o.scale or 1.33
	local limbs: { Limb } = {}
	for _, name in ipairs(LIMBS) do
		local real = character:FindFirstChild(name)
		if real and real:IsA("BasePart") then
			table.insert(limbs, {
				real = real,
				ghost = C.part({
					name = "DGStand",
					size = real.Size * k,
					cframe = real.CFrame,
					colour = ramp[2],
					transparency = 1,
					material = Enum.Material.Neon,
				}),
			})
		end
	end
	local gone = false
	local leaving = false
	local began = Clock.now()
	local leftAt = 0
	local sparks: ParticleEmitter? = nil
	local release: () -> () = function() end
	if particles then
		release = Small.tap(root.Position, { ramp = ramp, scale = 1.6, gather = true, sparks = 12, lead = first - 0.05 })
		local torso = character:FindFirstChild("Torso")
		for _, limb in ipairs(limbs) do
			if limb.real == torso then
				sparks = Emit.make(limb.ghost, {
					name = "DGStandSparks",
					tex = "VfxSparks",
					ramp = hot,
					size = { { 0, 0.4 }, { 1, 0.1 } },
					alpha = { { 0, 1 }, { 0.1, 0.1 }, { 0.7, 0.3 }, { 1, 1 } },
					life = { 0.9, 1.5 },
					speed = { 1, 3 },
					spread = 50,
					accel = Vector3.new(0, 2.5, 0),
					drag = 1,
					face = "along",
					bright = 1.6,
					rate = 0, -- (set below, after it starts)
					shape = Enum.ParticleEmitterShape.Box,
				})
			end
		end
	end

	local function destroyAll()
		for _, limb in ipairs(limbs) do
			limb.ghost:Destroy()
		end
		table.clear(limbs)
	end

	local stopLoop = Clock.every(function(_, now)
		if gone then
			return false
		end
		local camera = workspace.CurrentCamera
		if not camera then
			return true
		end
		local t = now - began
		local rise: number
		local fade: number
		if leaving then
			local u = math.clamp((now - leftAt) / 0.35, 0, 1)
			rise = 1 - u * 0.6
			fade = 1 - u
		else
			rise = math.clamp((t - first) / 0.4, 0, 1)
			fade = rise
		end
		local cf = camera.CFrame
		local lift = if still then 1 else Ease.outBack(if leaving then rise else math.clamp((t - first) / 0.4, 0, 1))
		-- (behind: the far side from the viewer, a little high so the feet clear the floor)
		local shift = (cf.LookVector * 1.9 + Vector3.new(0, 1.05, 0)) * (if still then 1 else lift)
		local centre = root.Position
		for _, limb in ipairs(limbs) do
			if limb.real.Parent then
				local c = limb.real.CFrame
				limb.ghost.Size = limb.real.Size * k
				limb.ghost.CFrame = CFrame.new(centre + (c.Position - centre) * k + shift) * c.Rotation
				limb.ghost.Transparency = 1 - 0.55 * fade
			end
		end
		if sparks then
			sparks.Rate = if fade > 0.8 and not leaving then 6 * Emit.share() else 0
		end
		if leaving and now - leftAt >= 0.35 then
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

return Stand
