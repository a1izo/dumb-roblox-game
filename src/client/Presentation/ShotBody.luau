--!strict
-- What a cutscene does to a body beside its acting (ShotPlayer's events): "breath", a puff of fog from the mouth in the
-- cold; "frozen", a night of frost and snow on them: pale all over, snow lying on what faces up, a few icicles.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Create = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Create"))

local Vfx = require(script.Parent.Vfx)

local ShotBody = {}

local FOG = Color3.fromRGB(206, 222, 246)
local SNOW = Color3.fromRGB(238, 243, 250)
local RIME = Color3.fromRGB(206, 222, 238)

local function limb(model: Model, name: string): BasePart?
	local part = model:FindFirstChild(name)
	return if part and part:IsA("BasePart") then part else nil
end

-- `last`: the last one, thin and slow.
function ShotBody.breath(model: Model, last: boolean?)
	local head = limb(model, "Head")
	if not head then
		return
	end
	local mouth = head.Position + head.CFrame.LookVector * 0.75 - head.CFrame.UpVector * 0.25
	-- (a burst goes the way its frame's up points: turned to go out from the face)
	Vfx.Emit.burst(CFrame.new(mouth) * head.CFrame.Rotation * CFrame.Angles(math.rad(-90), 0, 0), {
		tex = "VfxSmoke",
		grid = 8,
		startRandom = true,
		color = FOG,
		size = { { 0, 0.25 }, { 1, if last then 1.9 else 1.4 } },
		alpha = { { 0, if last then 0.72 else 0.55 }, { 1, 1 } },
		life = if last then { 1.4, 1.8 } else { 0.8, 1.2 },
		speed = if last then { 0.4, 0.7 } else { 1.2, 2 },
		spread = 16,
		drag = 1.5,
		accel = Vector3.new(0, if last then 0.9 else 0.5, 0),
		rot = { 0, 360 },
		lit = 0.5,
	}, if last then 5 else 4)
end

local function lump(model: Model, on: BasePart, at: CFrame, size: Vector3, color: Color3)
	local part = Create("Part", {
		Name = "Snow",
		Shape = Enum.PartType.Block,
		Size = size,
		Color = color,
		Material = Enum.Material.Snow,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		Massless = true,
		CFrame = at,
	}) :: Part
	Create("SpecialMesh", { MeshType = Enum.MeshType.Sphere, Parent = part })
	Create("WeldConstraint", { Part0 = on, Part1 = part, Parent = part })
	part.Parent = model
end

-- Snow lying along the side of a limb that faces up.
local function cover(model: Model, on: BasePart, rng: Random, count: number, thick: number)
	local frame, half = on.CFrame, on.Size / 2
	-- the limb's own axis that points most nearly up, and the two across it
	local best, sign, dot = Vector3.yAxis, 1, -1
	for _, axis in ipairs({ Vector3.xAxis, Vector3.yAxis, Vector3.zAxis }) do
		local up = frame:VectorToWorldSpace(axis).Y
		if math.abs(up) > dot then
			best, sign, dot = axis, if up >= 0 then 1 else -1, math.abs(up)
		end
	end
	local reach = math.abs(half:Dot(best))
	for _ = 1, count do
		local spot = Vector3.new(
			rng:NextNumber(-half.X, half.X) * 0.8,
			rng:NextNumber(-half.Y, half.Y) * 0.8,
			rng:NextNumber(-half.Z, half.Z) * 0.8
		)
		spot = spot * (Vector3.one - best) + best * (sign * reach)
		local wide = rng:NextNumber(0.5, 0.95)
		lump(
			model,
			on,
			CFrame.new(frame:PointToWorldSpace(spot)) * CFrame.Angles(0, rng:NextNumber(0, 6), 0),
			Vector3.new(wide, thick * rng:NextNumber(0.7, 1.2), wide * rng:NextNumber(0.8, 1.2)),
			SNOW
		)
	end
end

function ShotBody.frozen(model: Model)
	local rng = Random.new(8)
	for _, item in ipairs(model:GetChildren()) do
		if item:IsA("BasePart") and item.Transparency < 1 then
			item.Color = item.Color:Lerp(RIME, 0.6)
		end
	end
	-- (frost over the cloth and the hair as well, whatever they wear)
	Create("Highlight", {
		Name = "Rime",
		FillColor = RIME,
		FillTransparency = 0.62,
		OutlineTransparency = 1,
		DepthMode = Enum.HighlightDepthMode.Occluded,
		Adornee = model,
		Parent = model,
	})
	local head = limb(model, "Head")
	local torso = limb(model, "Torso")
	local left, right = limb(model, "Left Arm"), limb(model, "Right Arm")
	if head then
		-- the snow on the head lies on whatever they have there
		local top = head.Position.Y + head.Size.Y / 2
		for _, item in ipairs(model:GetChildren()) do
			local handle = if item:IsA("Accessory") then item:FindFirstChild("Handle") else nil
			if handle and handle:IsA("BasePart") and handle.Transparency < 1 then
				local offset = handle.Position - head.Position
				if Vector2.new(offset.X, offset.Z).Magnitude < 0.7 and offset.Y > -0.8 then
					top = math.max(top, math.min(handle.Position.Y + handle.Size.Y * 0.42, head.Position.Y + 1.7))
				end
			end
		end
		for k = 0, 6 do
			local a = k * 1.05
			local r = if k == 0 then 0 else 0.42
			local wide = if k == 0 then 1.25 else rng:NextNumber(0.6, 0.85)
			lump(
				model,
				head,
				CFrame.new(
					head.Position.X + math.cos(a) * r,
					top - (if k == 0 then 0.02 else 0.1),
					head.Position.Z + math.sin(a) * r
				),
				Vector3.new(wide, if k == 0 then 0.42 else 0.3, wide),
				SNOW
			)
		end
	end
	if torso then
		-- (the shoulders)
		for k = 0, 7 do
			local x = (k / 7 - 0.5) * 2 * 1.35
			if math.abs(x) > 0.5 then
				local at = torso.CFrame * Vector3.new(x, 1.02, rng:NextNumber(-0.3, 0.3))
				lump(model, torso, CFrame.new(at), Vector3.new(0.75, 0.3, 0.85), SNOW)
			end
		end
	end
	for _, arm in ipairs({ left, right }) do
		if arm then
			cover(model, arm, rng, 7, 0.26)
			-- icicles off the sleeve
			for _ = 1, 4 do
				local at = arm.CFrame * Vector3.new(rng:NextNumber(-0.3, 0.3), rng:NextNumber(-0.95, 0.1), 0)
				local long = rng:NextNumber(0.3, 0.7)
				lump(
					model,
					arm,
					CFrame.new(at - Vector3.new(0, 0.5 + long / 2, 0)),
					Vector3.new(0.09, long, 0.09),
					Color3.fromRGB(196, 218, 240)
				)
			end
		end
	end
	for _, name in ipairs({ "Left Leg", "Right Leg" }) do
		local leg = limb(model, name)
		if leg then
			-- the drift against their boots
			for k = 0, 4 do
				local a = k * 1.3
				local at = leg.CFrame * Vector3.new(0, -1, 0)
					+ Vector3.new(math.cos(a) * 0.55, 0.12, math.sin(a) * 0.55)
				lump(model, leg, CFrame.new(at), Vector3.new(0.95, 0.55, 0.95), SNOW)
			end
		end
	end
end

return ShotBody
