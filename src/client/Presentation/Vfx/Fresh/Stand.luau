--!strict
-- Menacing Pose 3 (plan 02): Jotaro's Star Platinum stance. Your Stand: a see-through double of your own body, a third bigger,
-- rises behind you and takes up the same pose a little late. It is a copy of your own body with its hair and clothes, its limbs
-- moved after yours every frame, so it holds whatever pose you hold; it stands BEHIND you as the viewer sees it (the far side
-- from the camera), whoever the viewer is, washed in the ramp's colour with a pale outline. (2026-12-22: it was six plain
-- blocks, which read as a pile of blue boxes.)
--
--   gather   specks drawn in to the chest (Small.tap's gather)
--   hit      0.5 s the summoning: a star, a ring and sparks at the chest, one light (Small.tap); the double starts to rise
--   body     the double rises out of you and clears from nothing to half see-through over 0.4 s (it eases past its place and
--            settles), then holds the pose; cold sparks rise off its chest
--   break-up the double fades and sinks back into you in 0.35 s when the pose ends
--   residue  the last sparks drifting up
--
-- One copy of the body and one highlight; one emitter for the sparks. Reduce motion: it fades in where it stands, no rise and no release
-- flash. Low graphics (`particles = false`): the double alone, no release and no sparks.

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

type Limb = { real: BasePart, ghost: BasePart }
type Piece = { part: BasePart, limb: BasePart?, offset: CFrame, clear: number }

-- A copy of the body `k` times its size: bare of scripts, sounds, signs, effects and joints, every piece anchored and touching
-- nothing. The pieces that are not limbs (hair, hats, a bag) remember their place on the limb they hang from.
local function double(character: Model, k: number): (Model?, { [string]: BasePart }, { Piece })
	local was = character.Archivable
	character.Archivable = true
	local ok, copy = pcall(function()
		return character:Clone()
	end)
	character.Archivable = was
	local limbs: { [string]: BasePart } = {}
	local pieces: { Piece } = {}
	if not ok or not copy then
		return nil, limbs, pieces
	end
	copy.Name = "DGStand"
	for _, item in ipairs(copy:GetDescendants()) do
		if
			item:GetAttribute("DGEmote")
			or item:IsA("LuaSourceContainer")
			or item:IsA("Sound")
			or item:IsA("BillboardGui")
			or item:IsA("ParticleEmitter")
			or item:IsA("Beam")
			or item:IsA("Trail")
			or item:IsA("Light")
			or item:IsA("Highlight")
			or item:IsA("ForceField")
		then
			item:Destroy()
		end
	end
	copy:ScaleTo(copy:GetScale() * k)
	for _, name in ipairs(LIMBS) do
		local limb = copy:FindFirstChild(name)
		if limb and limb:IsA("BasePart") then
			limbs[name] = limb
		end
	end
	local held: { [BasePart]: BasePart } = {}
	for _, joint in ipairs(copy:GetDescendants()) do
		if joint:IsA("JointInstance") or joint:IsA("WeldConstraint") then
			local a, b = (joint :: any).Part0, (joint :: any).Part1
			if a and b then
				if limbs[a.Name] == a then
					held[b] = a
				elseif limbs[b.Name] == b then
					held[a] = b
				end
			end
		end
	end
	local humanoid = copy:FindFirstChildOfClass("Humanoid")
	if humanoid then
		-- (kept: a shirt and trousers are only drawn on a body with one)
		humanoid.RequiresNeck = false
		humanoid.BreakJointsOnDeath = false
		humanoid.EvaluateStateMachine = false
		humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	end
	for _, item in ipairs(copy:GetDescendants()) do
		if item:IsA("BasePart") then
			local limb = if limbs[item.Name] == item then nil else held[item] or limbs.Head
			table.insert(pieces, {
				part = item,
				limb = limb,
				offset = if limb then limb.CFrame:ToObjectSpace(item.CFrame) else CFrame.identity,
				clear = item.Transparency,
			})
		end
	end
	for _, item in ipairs(copy:GetDescendants()) do
		if item:IsA("JointInstance") or item:IsA("Constraint") or item:IsA("WeldConstraint") then
			item:Destroy()
		end
	end
	for _, piece in ipairs(pieces) do
		local part = piece.part
		part.Anchored = true
		part.CanCollide = false
		-- (a body's own Humanoid can turn its limbs' touching back on, and the copy then shoves you aside: this group touches no
		-- player's body whatever it says)
		part.CollisionGroup = "Specters"
		part.CanQuery = false
		part.CanTouch = false
		part.CastShadow = false
		part.Transparency = 1
	end
	return copy, limbs, pieces
end

function Stand.stand(character: Model, root: BasePart, options: Options?): Handle
	local o = options or {}
	local ramp = C.ramp(o)
	local hot = C.hotter(ramp)
	local still = C.still()
	local particles = o.particles ~= false and not still
	local first = o.first or 0.5
	local k = o.scale or 1.33
	local copy, ghosts, pieces = double(character, k)
	if not copy then
		return { stop = function() end, destroy = function() end }
	end
	local model: Model = copy
	local limbs: { Limb } = {}
	for name, ghost in pairs(ghosts) do
		local real = character:FindFirstChild(name)
		if real and real:IsA("BasePart") then
			table.insert(limbs, { real = real, ghost = ghost })
		end
	end
	local decals: { Decal } = {}
	for _, item in ipairs(model:GetDescendants()) do
		if item:IsA("Decal") and item.Transparency < 1 then
			table.insert(decals, item)
			item.Transparency = 1
		end
	end
	local wash = Instance.new("Highlight")
	wash.FillColor = ramp[2]
	wash.OutlineColor = ramp[1]
	wash.FillTransparency = 1
	wash.OutlineTransparency = 1
	wash.DepthMode = Enum.HighlightDepthMode.Occluded
	wash.Adornee = model
	wash.Parent = model
	model.Parent = Emit.folder()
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
			end
		end
		for _, piece in ipairs(pieces) do
			if piece.limb then
				piece.part.CFrame = piece.limb.CFrame * piece.offset
			end
			piece.part.Transparency = 1 - (1 - piece.clear) * 0.55 * fade
		end
		for _, decal in ipairs(decals) do
			decal.Transparency = 1 - 0.55 * fade
		end
		wash.FillTransparency = 1 - 0.55 * fade
		wash.OutlineTransparency = 1 - 0.9 * fade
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
			for _, piece in ipairs(pieces) do
				piece.part.Transparency = 1
			end
			for _, decal in ipairs(decals) do
				decal.Transparency = 1
			end
			wash.Enabled = false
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
