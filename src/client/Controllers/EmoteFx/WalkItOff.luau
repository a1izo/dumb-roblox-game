-- Walk It Off (the owner, 2026-12-22: "you walk menacingly while you get hit constantly with dismantles from jjk, you
-- cant see them but you see your blood coming out"). The cuts themselves are never drawn: no line, no flash, no light.
-- One sentence: somebody walks at you while something unseen keeps opening them up (motif: dark blood, thrown). Each
-- cut, at the moment the clip knocks the body (art/scripts/emotes/strolls.py HITS: keep the two together):
--   gather    none: it comes from nowhere, that is the point
--   hit       a splat bursting off the wound for two frames, the drawn one (SceneDeaths/Splat)
--   body      long thin spurts and heavy drops thrown the way the cut went, a dark mist behind them
--   break-up  they fall fast and are gone in under a second
--   residue   a splash on the floor under them every other cut, fading after a few seconds, so they leave a trail
-- Seen by everyone; low graphics keeps the drops alone, Reduce motion every other cut and no burst.

local RunService = game:GetService("RunService")

local LocomotionController = require(script.Parent.Parent.Parent.Anim.LocomotionController)
local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local Splat = require(script.Parent.Parent.Parent.Presentation.SceneDeaths.Splat)
local Vfx = require(script.Parent.Parent.Parent.Presentation.Vfx)
local Common = require(script.Parent.Shared)

type Fx = Common.Fx
-- at: when in the walk's cycle (0 to 1); part and point: the wound, in the part's own frame (studs); way: which way
-- its blood goes, in the body's frame (-Z ahead)
type Hit = { at: number, part: string, point: Vector3, way: Vector3 }

local HITS: { Hit } = {
	{ at = 0.07, part = "Torso", point = Vector3.new(0.9, 0.6, -0.4), way = Vector3.new(1, 0.45, -0.35) },
	{ at = 0.29, part = "Torso", point = Vector3.new(-0.3, 0.1, -0.5), way = Vector3.new(-0.35, 0.3, -1) },
	{ at = 0.46, part = "Left Arm", point = Vector3.new(-0.3, 0.5, -0.2), way = Vector3.new(-1, 0.6, -0.2) },
	{ at = 0.68, part = "Torso", point = Vector3.new(0.2, 0.9, -0.3), way = Vector3.new(0.3, 1, -0.45) },
	{ at = 0.86, part = "Right Arm", point = Vector3.new(0.3, 0, 0), way = Vector3.new(1, 0.15, 0.3) },
}
local STAND = 0.98 -- (the standing loop's cuts fall this much earlier in its own cycle)
local BRIGHT = Color3.fromRGB(176, 8, 18)
local DARK = Color3.fromRGB(64, 0, 5)
local TRAIL = 5 -- seconds a splash on the floor stays
local FAR = 160 -- studs from the camera past which nothing is drawn
local MARKS = 10 -- splashes one body has on the floor at most

-- The spurt: `frame`'s up is the way it goes.
local function spurt(frame: CFrame, low: boolean, calm: boolean)
	local list: { any } = {
		{
			-- the heavy drops
			{
				tex = "VfxEmber",
				color = { { 0, BRIGHT }, { 1, DARK } },
				size = { { 0, 0.34, 0.16 }, { 0.5, 0.26, 0.12 }, { 1, 0.06 } },
				squash = -1.4,
				face = "along",
				life = { 0.4, 0.8 },
				speed = { 7, 19 },
				spread = 26,
				accel = Vector3.new(0, -48, 0),
				drag = 0.7,
				light = 0,
				lit = 0.75,
			},
			if low then 9 else 22,
		},
	}
	if not low then
		-- the long thin ones, the shape of the cut
		table.insert(list, {
			{
				tex = "VfxStreak",
				color = { { 0, BRIGHT }, { 1, DARK } },
				size = { { 0, 0.16, 0.05 }, { 0.35, 0.5, 0.16 }, { 1, 0.14 } },
				alpha = { { 0, 0 }, { 0.6, 0.1 }, { 1, 1 } },
				squash = -1.9,
				face = "along",
				life = { 0.2, 0.42 },
				speed = { 13, 26 },
				spread = 16,
				accel = Vector3.new(0, -26, 0),
				drag = 3,
				light = 0,
				lit = 0.7,
			},
			9,
		})
		table.insert(list, {
			{
				tex = "VfxGlow",
				color = DARK,
				size = { { 0, 0.3 }, { 1, 1.3 } },
				alpha = { { 0, 0.5 }, { 1, 1 } },
				life = { 0.25, 0.5 },
				speed = { 2, 7 },
				spread = 40,
				drag = 4,
				light = 0,
				lit = 0.8,
			},
			3,
		})
	end
	local holder = Vfx.Emit.burst(frame, list)
	if low or calm then
		return
	end
	-- (the drawn splat, off the wound and gone in a blink: what a frame of the hit looks like)
	local burst = Vfx.Emit.make(holder, {
		tex = "VfxGlow",
		color = Color3.fromRGB(150, 20, 24),
		size = { { 0, 1 }, { 0.35, 2.7, 0.6 }, { 1, 3, 0.6 } },
		alpha = { { 0, 0 }, { 0.55, 0.1 }, { 1, 1 } },
		life = { 0.17, 0.26 },
		speed = { 3, 5 },
		rot = { 0, 360 },
		light = 0,
		lit = 0.7,
		z = 0.4,
	})
	burst.Texture = Splat.picture(math.random(1, #Splat.IMAGES))
	burst:Emit(1)
end

local FX: { [string]: Fx } = {}

FX.walkItOff = function(character, preview)
	local root = character:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return Common.nothing
	end
	local low = Vfx.quiet()
	local calm = Vfx.still()
	local was: number? = nil
	local count = 0
	local marks: { BasePart } = {}

	local function land(hit: Hit)
		count += 1
		if calm and count % 2 == 0 then
			return
		end
		local part = character:FindFirstChild(hit.part)
		local camera = workspace.CurrentCamera
		if not part or not part:IsA("BasePart") or part.LocalTransparencyModifier >= 1 then
			return
		end
		local wound = part.CFrame * hit.point
		if not preview then
			-- (every cut heard, by turns two clips and never at one pitch)
			local sound = Sfx.play(if count % 2 == 0 then "emWoundTwo" else "emWound", {
				volume = 0.5,
				pitch = 0.94 + math.random() * 0.14,
				parent = part,
			})
			if sound then
				sound.RollOffMode = Enum.RollOffMode.InverseTapered
				sound.RollOffMinDistance = 6
				sound.RollOffMaxDistance = 40
			end
		end
		if not preview and camera and (camera.CFrame.Position - wound).Magnitude > FAR then
			return
		end
		-- (never twice the same: each goes a little its own way)
		local stray = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 0.7
		local way = root.CFrame:VectorToWorldSpace((hit.way.Unit + stray).Unit)
		local up = if math.abs(way.Y) > 0.95 then Vector3.xAxis else Vector3.yAxis
		spurt(CFrame.lookAt(wound, wound + way, up) * CFrame.Angles(math.rad(-90), 0, 0), low, calm)
		if low or preview or count % 2 == 0 then
			return
		end
		task.delay(0.28, function()
			if not root.Parent then
				return
			end
			local flat = way * Vector3.new(1, 0, 1)
			local floor, normal =
				Vfx.Ground.at(wound + flat * (1.2 + math.random() * 1.6), { character :: Instance }, 9)
			local mark = Splat.ground(Vfx.Emit.folder(), floor, normal, 1.3 + math.random() * 1.6, { hold = TRAIL })
			table.insert(marks, mark)
			if #marks > MARKS then
				table.remove(marks, 1):Destroy()
			end
		end)
	end

	local connection = RunService.Heartbeat:Connect(function()
		local cycle, standing = LocomotionController.cycle(character)
		if not cycle then
			-- (a body the walk is not played on: the shop's, on the standing clip's own clock)
			cycle, standing = (os.clock() / 3) % 1, true
		end
		local now, last = cycle :: number, was
		was = now
		if not last or math.abs(now - last) < 1e-6 then
			return
		end
		local step = (now - last) % 1
		if step > 0.4 then -- (a jump: the walk giving way to standing, a hitch)
			return
		end
		for _, hit in ipairs(HITS) do
			local at = if standing then hit.at * STAND else hit.at
			local since = (now - at) % 1
			if since < step then
				land(hit)
			end
		end
	end)
	return function()
		connection:Disconnect() -- (what is in the air and on the floor lives out its own time)
	end
end

return FX
