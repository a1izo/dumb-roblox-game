--!strict
-- Reaper's Eyes' own effect (plan 03, 2026-12; it takes the place of the shared aura, the red veil and the red mist): the death
-- god's sight. When the hand comes away two red eyes burn open over any hair or mask (a sign drawn on top of it,
-- not a part inside it), a red ring rolls out from them, and glowing red numbers appear round his head and
-- count down while they drift (digits only: made up, never a real name or a real life span).
--
-- By the clip's seconds (art/scripts/emotes/poses.py):
--   0 to 1.75    the hand over the eyes; a faint red breath on the floor round him (nothing else)
--   1.75         the hand comes away: the eyes open (a white-hot slit that settles to red), a ring and a glint out from them
--   1.9 to 3.0   the numbers appear one by one round and above the head, each counting down every half second
--   3.0 to 3.9   they flicker and go out one by one, the eyes dim last
-- The numbers stay over and round the head, above the shoulders, so they never cover a face but his own; in a case or at a meeting
-- this emote does not play (it looks like the Eyes), so there is no variant for either. Under Reduce motion the eyes and numbers
-- fade in and out without the ring, the glint or the flicker, and the numbers hold still.

local Clock = require(script.Parent.Parent.Clock)
local Ease = require(script.Parent.Parent.Ease)
local Emit = require(script.Parent.Parent.Emit)
local Light = require(script.Parent.Parent.Light)
local Palette = require(script.Parent.Parent.Palette)
local Tex = require(script.Parent.Parent.Tex)
local Motion = require(script.Parent.Parent.Parent.Parent.UI.Core.Motion)

local Gaze = {}

export type Options = {
	own: boolean, -- this player's own body (no screen effect is made here; kept for the family's shape)
}

-- (pure: a sign's brightness multiplies its colour until red clips to pink)
local RED = Color3.fromRGB(255, 12, 24)
local RED_HOT = Color3.fromRGB(255, 214, 214)
local RED_DEEP = Color3.fromRGB(150, 6, 22)
local SEEN_AT = 1.75
local COUNT = 9
-- The eyes' sign in studs.
local EYES = Vector2.new(1.5, 0.62)

function Gaze.play(character: Model, options: Options): () -> ()
	local head = character:FindFirstChild("Head")
	local root = character:FindFirstChild("HumanoidRootPart")
	if not head or not head:IsA("BasePart") or not root or not root:IsA("BasePart") then
		return function() end
	end
	local _ = options
	local calm = Motion.isReduced()
	local ramp = Palette.emote("reapersEyes") :: Palette.Ramp
	local gone = false
	local waits: { () -> () } = {}
	local stops: { () -> () } = {}
	local made: { Instance } = {}
	local rng = Random.new()

	local function at(seconds: number, fn: () -> ())
		table.insert(
			waits,
			Clock.after(seconds, function()
				if not gone and head.Parent then
					fn()
				end
			end)
		)
	end

	-- A red breath on the floor round him from the start (additive light, so the lobby's grey does not drain it).
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character, workspace.CurrentCamera :: Instance }
	local hit = workspace:Raycast(root.Position + Vector3.new(0, 1, 0), Vector3.new(0, -12, 0), params)
	local floor = if hit then hit.Position else root.Position - Vector3.new(0, 3, 0)
	if not calm then
		local pool = Emit.point(CFrame.new(floor + Vector3.new(0, 0.16, 0)), Vector3.new(3.4, 0.1, 3.4))
		table.insert(made, pool)
		local _, stop = Emit.hold(pool, {
			tex = "VfxMist",
			ramp = { RED_HOT, RED, RED_DEEP },
			size = { { 0, 3 }, { 1, 4 } },
			alpha = { { 0, 1 }, { 0.25, 0.6 }, { 0.8, 0.65 }, { 1, 1 } },
			life = { 2.4, 3 },
			rate = 3,
			speed = 0.001,
			face = "flat",
			shape = Enum.ParticleEmitterShape.Box,
			light = 1,
			bright = 1.6,
		})
		table.insert(stops, stop)
		at(4.2, stop)
	end

	-- The eyes: a sign that faces the camera, drawn over the hair, only while the face is
	-- toward whoever looks (from behind the head hides it).
	local eyes = Instance.new("BillboardGui")
	eyes.Name = "DGVfxEyes"
	eyes.Adornee = head
	eyes.Size = UDim2.fromScale(EYES.X, EYES.Y)
	eyes.AlwaysOnTop = true
	eyes.LightInfluence = 0
	eyes.MaxDistance = 90
	eyes:SetAttribute("DGEmote", true)
	eyes.Enabled = false
	eyes.Parent = head
	table.insert(made, eyes)
	local halos: { GuiObject } = {}
	local cores: { GuiObject } = {}
	for _, side in ipairs({ -1, 1 }) do
		local glow = Instance.new("ImageLabel")
		glow.BackgroundTransparency = 1
		glow.Image = Tex.id("VfxGlow")
		glow.ImageColor3 = RED
		glow.ImageTransparency = 1
		glow.AnchorPoint = Vector2.new(0.5, 0.5)
		glow.Position = UDim2.fromScale(0.5 + 0.16 * side, 0.5)
		glow.Size = UDim2.fromScale(0.62, 1.5)
		glow.ZIndex = 1
		glow.Parent = eyes
		table.insert(halos, glow)
		local slit = Instance.new("Frame")
		slit.BackgroundColor3 = RED
		slit.BackgroundTransparency = 1
		slit.BorderSizePixel = 0
		slit.AnchorPoint = Vector2.new(0.5, 0.5)
		slit.Position = UDim2.fromScale(0.5 + 0.16 * side, 0.5)
		slit.Size = UDim2.fromScale(0.2, 0.2)
		slit.Rotation = 8 * side
		slit.ZIndex = 2
		slit.Parent = eyes
		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(1, 0)
		corner.Parent = slit
		local heart = Instance.new("Frame")
		heart.BackgroundColor3 = RED_HOT
		heart.BackgroundTransparency = 1
		heart.BorderSizePixel = 0
		heart.AnchorPoint = Vector2.new(0.5, 0.5)
		heart.Position = UDim2.fromScale(0.5, 0.5)
		heart.Size = UDim2.fromScale(0.7, 0.4)
		heart.ZIndex = 3
		heart.Parent = slit
		local inner = Instance.new("UICorner")
		inner.CornerRadius = UDim.new(1, 0)
		inner.Parent = heart
		table.insert(cores, slit)
		table.insert(cores, heart)
	end
	local lit = 0 -- 0 shut, 1 open
	local white = 0 -- the white-hot moment of opening
	local toward = 1 -- 1 the face is toward the viewer, 0 turned away or hidden
	local clear = true -- nothing stands between the viewer and the head
	local sight = RaycastParams.new()
	sight.FilterType = Enum.RaycastFilterType.Exclude
	sight.FilterDescendantsInstances = { character, workspace.CurrentCamera :: Instance }
	-- Can the viewer see `to`? (what is see-through, a map's unseen walls above all, does not count)
	local function sees(from: Vector3, to: Vector3): boolean
		local at = from
		for _ = 1, 6 do
			local hit = workspace:Raycast(at, (to - at) * 0.97, sight)
			if not hit then
				return true
			end
			if hit.Instance.Transparency < 0.8 then
				return false
			end
			at = hit.Position + (to - from).Unit * 0.1
		end
		return true
	end
	local function apply()
		local open = lit * toward
		eyes.Enabled = open > 0.01
		for _, g in ipairs(halos) do
			(g :: ImageLabel).ImageTransparency = 1 - 0.8 * open
		end
		for k, f in ipairs(cores) do
			if k % 2 == 1 then
				f.BackgroundTransparency = 1 - open
			else
				f.BackgroundTransparency = 1 - math.clamp(white * open, 0, 1)
			end
		end
	end
	-- (the sign's offset follows the way the head faces, a stud ahead of the face)
	table.insert(
		stops,
		Clock.every(function()
			if gone or not head.Parent then
				return false
			end
			-- (drawn over his hair, so it is shown only while the face is toward the viewer and nothing but his own body
			-- stands between them)
			local camera = workspace.CurrentCamera
			local face = head.CFrame.LookVector * 0.6 + head.CFrame.UpVector * 0.05
			local way = camera.CFrame.Position - (head.Position + face)
			eyes.StudsOffsetWorldSpace = face
			clear = sees(camera.CFrame.Position, head.Position + face)
			local facing = math.clamp((head.CFrame.LookVector:Dot(way.Unit) - 0.1) / 0.3, 0, 1)
			toward = if clear then facing else 0
			apply()
			return true
		end)
	)

	-- The numbers: small signs round and above the head, digits only, counting down.
	local numbers: {
		{
			gui: BillboardGui,
			label: TextLabel,
			value: number,
			born: number,
			orbit: number,
			radius: number,
			height: number,
			speed: number,
		}
	} =
		{}
	local function pair(): string
		return string.format("%02d", rng:NextInteger(0, 99))
	end
	for k = 1, COUNT do
		local gui = Instance.new("BillboardGui")
		gui.Name = "DGVfxNumber"
		gui.Adornee = head
		-- (one big number over the head, the rest small and further out)
		gui.Size = if k == 1 then UDim2.fromScale(3.4, 1.1) else UDim2.fromScale(1.5, 0.5)
		gui.AlwaysOnTop = true
		gui.LightInfluence = 0
		gui.MaxDistance = 90
		gui.Enabled = false
		gui:SetAttribute("DGEmote", true)
		gui.Parent = head
		table.insert(made, gui)
		local label = Instance.new("TextLabel")
		label.BackgroundTransparency = 1
		label.Size = UDim2.fromScale(1, 1)
		label.Text = pair() .. pair() .. pair()
		label.TextScaled = true
		label.FontFace = Font.fromEnum(Enum.Font.PermanentMarker)
		label.TextColor3 = RED
		label.TextStrokeColor3 = RED_DEEP
		label.TextStrokeTransparency = 0.35
		label.TextTransparency = 1
		label:SetAttribute("KeepFont", true)
		label.Parent = gui
		table.insert(numbers, {
			gui = gui,
			label = label,
			value = rng:NextInteger(100000, 999999),
			born = SEEN_AT + 0.15 + (k - 1) * 0.085,
			orbit = (k / COUNT) * math.pi * 2 + rng:NextNumber(-0.3, 0.3),
			radius = if k == 1 then 0 else 2.3 + 0.9 * rng:NextNumber(),
			height = if k == 1 then 1.9 else 1.15 + 1.9 * ((k * 5) % COUNT) / COUNT, -- (over the head: none crosses a face)
			speed = (if k % 2 == 0 then 1 else -1) * rng:NextNumber(0.25, 0.5),
		})
	end

	local clockStart = Clock.now()
	local showNumbers = false
	table.insert(
		stops,
		Clock.every(function(_, now)
			if gone or not head.Parent then
				return false
			end
			if not showNumbers then
				return true
			end
			local t = now - clockStart
			for _, n in ipairs(numbers) do
				local age = t - n.born
				if age < 0 then
					n.gui.Enabled = false
				else
					n.gui.Enabled = clear
					local angle = n.orbit + (if calm then 0 else n.speed * age)
					n.gui.StudsOffsetWorldSpace = Vector3.new(
						math.cos(angle) * n.radius,
						n.height + (if calm then 0 else 0.15 * math.sin(age * 2 + n.orbit)),
						math.sin(angle) * n.radius
					)
					-- (counts down twice a second; flickers out near the end)
					local value = math.max(0, n.value - math.floor(age * 2) * 37)
					n.label.Text = string.format("%06d", value)
					local fadeIn = math.clamp(age / 0.25, 0, 1)
					local fadeOut = math.clamp((3.9 + (n.orbit % 1) * 0.5 - t) / 0.4, 0, 1)
					local flicker = if calm or fadeOut >= 1
						then 1
						else (if math.noise(now * 22, n.orbit) > 0 then 1 else 0.4)
					n.label.TextTransparency = 1 - fadeIn * fadeOut * flicker * 0.95
					n.label.TextStrokeTransparency = 1 - fadeIn * fadeOut * flicker * 0.65
				end
			end
			return true
		end)
	)

	-- The hand comes away: the eyes open, a ring and a glint go out, a red light is on the face.
	local lamp: PointLight? = nil
	at(SEEN_AT, function()
		showNumbers = true
		clockStart = Clock.now() - SEEN_AT
		Clock.tween(if calm then 0.5 else 0.12, Ease.outQuad, function(u)
			lit = u
			white = 1 - 0.6 * u
			apply()
		end, function()
			Clock.tween(0.6, Ease.inOutSine, function(u)
				white = 0.4 * (1 - u)
				apply()
			end)
		end)
		if calm then
			return
		end
		local from = head.Position + head.CFrame.LookVector * (head.Size.Z / 2 + 0.2)
		Emit.burst(from, {
			{
				{
					tex = "VfxShock",
					ramp = ramp,
					size = { { 0, 1 }, { 0.6, 9 }, { 1, 11 } },
					alpha = { { 0, 0.15 }, { 0.5, 0.55 }, { 1, 1 } },
					life = 0.7,
					face = "camera",
					bright = 1.8,
				},
				1,
			},
			{
				{
					tex = "VfxGlint",
					ramp = { RED_HOT, RED, RED_DEEP },
					size = { { 0, 0.5 }, { 0.2, 2.6 }, { 1, 2.2 } },
					alpha = { { 0, 0 }, { 0.5, 0.1 }, { 1, 1 } },
					life = 0.6,
					rot = { -8, 8 },
					bright = 2.4,
					z = 2,
				},
				1,
			},
		})
		local holder = Emit.point(from)
		table.insert(made, holder)
		local light, release = Light.hold(holder, RED, 7, 1.6, 0.15)
		lamp = light
		table.insert(stops, function()
			release(0.4)
		end)
		Clock.tween(0.5, Ease.outQuad, function(u)
			light.Brightness = 3.4 - 1.8 * u
		end)
	end)

	-- They go: the numbers flicker out one by one, the eyes dim last.
	at(3.85, function()
		Clock.tween(0.7, Ease.inQuad, function(u)
			lit = 1 - u
			apply()
			local l = lamp
			if l and l.Parent then
				l.Brightness = 1.6 * (1 - u)
			end
		end)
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
		eyes.Enabled = false
		for _, n in ipairs(numbers) do
			n.gui.Enabled = false
		end
		Clock.after(0.6, function()
			for _, instance in ipairs(made) do
				instance:Destroy()
			end
		end)
	end
end

return Gaze
