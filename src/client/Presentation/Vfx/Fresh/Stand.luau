--!strict
-- Menacing Pose 3 (plan 02): Jotaro's Star Platinum stance. Your Stand: a see-through double of your own body, a third bigger,
-- rises behind you and takes up the same pose a little late. It is built from your own six limbs, copied every frame and eased
-- after you, so it holds whatever pose you hold; it stands BEHIND you as the viewer sees it (the far side from the camera),
-- whoever the viewer is, with a thin pale outline so it reads as a figure and not as a glow.
--
--   gather   specks drawn in to the chest (Small.tap's gather)
--   hit      0.5 s the summoning: a star, a ring and sparks at the chest, one light (Small.tap); the double starts to rise
--   body     the double rises out of you and clears from nothing to half see-through over 0.4 s (it eases past its place and
--            settles), then holds the pose; cold sparks rise off its chest
--   break-up the double fades and sinks back into you in 0.35 s when the pose ends
--   residue  the last sparks drifting up
--
-- Parts: six limbs and one outline; one emitter for the sparks. Reduce motion: it fades in where it stands, no rise and no release
-- flash. Low graphics (`particles = false`): the double alone, no outline.

local Clock = require(script.Parent.Parent.Clock)
local Ease = require(script.Parent.Parent.Ease)
local Emit = require(script.Parent.Parent.Emit)
local Palette = require(script.Parent.Parent.Palette)
local Small = require(script.Parent.Small)
local C = require(script.Parent.Common)

local Stand = {}

export type Options = {
	ramp: Palette.Ramp?,
	particles: boolean?, -- the release, the rising sparks and the outline (on)
	first: number?, -- seconds to the summoning (0.5)
	scale: number?, -- how much bigger than you (1.33)
}

export type Handle = { stop: () -> (), destroy: () -> () }

local LIMBS = { "Head", "Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg" }
-- (an R6 head part is 2 x 1 x 1 under a head-shaped mesh: a copy of the part alone would be a wide slab)
local HEAD = Vector3.new(1.2, 1.2, 1.2)

type Limb = { real: BasePart, ghost: Part, size: Vector3 }

function Stand.stand(character: Model, root: BasePart, options: Options?): Handle
	local o = options or {}
	local ramp = C.ramp(o)
	local hot = C.hotter(ramp)
	local still = C.still()
	local particles = o.particles ~= false and not still
	local first = o.first or 0.5
	local k = o.scale or 1.33
	local model = Instance.new("Model")
	model.Name = "DGStand"
	model.Parent = Emit.folder()
	local limbs: { Limb } = {}
	for _, name in ipairs(LIMBS) do
		local real = character:FindFirstChild(name)
		if real and real:IsA("BasePart") then
			local size = (if name == "Head" then HEAD else real.Size) * k
			local ghost = C.part({
				name = "DGStandLimb",
				size = size,
				cframe = real.CFrame,
				colour = ramp[2],
				transparency = 1,
			})
			ghost.Parent = model
			table.insert(limbs, { real = real, ghost = ghost, size = size })
		end
	end
	local outline: Highlight? = nil
	if o.particles ~= false then
		local h = Instance.new("Highlight")
		h.FillTransparency = 1
		h.OutlineColor = ramp[1]
		h.OutlineTransparency = 1
		h.DepthMode = Enum.HighlightDepthMode.Occluded
		h.Adornee = model
		h.Parent = model
		outline = h
	end
	local gone = false
	local leaving = false
	local began = Clock.now()
	local leftAt = 0
	local sparks: ParticleEmitter? = nil
	local release: () -> () = function() end
	if particles then
		release =
			Small.tap(root.Position, { ramp = ramp, scale = 1.6, gather = true, sparks = 12, lead = first - 0.05 })
		for _, limb in ipairs(limbs) do
			if limb.real.Name == "Torso" then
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
					shape = Enum.ParticleEmitterShape.Box,
				})
			end
		end
	end

	local owed = 0
	local stopLoop = Clock.every(function(dt, now)
		if gone then
			return false
		end
		local camera = workspace.CurrentCamera
		if not camera or not root.Parent then
			return true
		end
		local t = now - began
		local u = math.clamp((t - first) / 0.4, 0, 1)
		local fade = u
		local lift = if still then 1 else Ease.outBack(u)
		if leaving then
			local down = math.clamp((now - leftAt) / 0.35, 0, 1)
			fade = u * (1 - down)
			lift = if still then 1 else lift * (1 - 0.6 * down)
		end
		-- (behind: along the floor away from the viewer, a little high so the bigger feet clear the floor)
		local look = camera.CFrame.LookVector
		local flat = Vector3.new(look.X, 0, look.Z)
		flat = if flat.Magnitude > 0.01 then flat.Unit else Vector3.zAxis
		local shift = (flat * 1.9 + Vector3.new(0, 1.05, 0)) * lift
		local centre = root.Position
		local ease = if still or t < first then 1 else 1 - math.exp(-dt * 9)
		for _, limb in ipairs(limbs) do
			if limb.real.Parent then
				local c = limb.real.CFrame
				local target = CFrame.new(centre + (c.Position - centre) * k + shift) * c.Rotation
				limb.ghost.CFrame = limb.ghost.CFrame:Lerp(target, ease)
				limb.ghost.Transparency = 1 - 0.45 * fade
			end
		end
		if outline then
			outline.OutlineTransparency = 1 - 0.8 * fade
		end
		if sparks and fade > 0.8 and not leaving then
			owed += 6 * dt * Emit.share()
			local n = math.floor(owed)
			if n > 0 then
				owed -= n
				sparks:Emit(n)
			end
		end
		if leaving and now - leftAt >= 0.35 then
			-- (the last sparks live on their own limb a moment more)
			for _, limb in ipairs(limbs) do
				limb.ghost.Transparency = 1
			end
			Clock.after(1.6, function()
				model:Destroy()
			end)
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
			model:Destroy()
		end,
	}
end

return Stand
