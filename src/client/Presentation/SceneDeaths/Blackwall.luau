-- Blackwall gateway (14.6 s, its last 2.4 the name over it: SCENE_AFTER; rebuilt 2026-12-23, the owner's mark of 2026-12-22:
-- redo). Somebody looks for their car in an underground car park and presses the key; something else answers. Copies of them
-- made of red error walk in, one after another, until nobody else fits.
-- The acting, the cameras and the lamps are the shot DeathGate (art/scripts/cinema/shots/death_gate.py), played in the car
-- park of the scene deaths' sets (maps/venues/scenes/blackwall.py); the scan, the upload over their head, the red figures,
-- the tubes going out and the sounds are here. Reference: art/refs/cinema/DeathGate.toml.

local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Stage = require(script.Parent.Parent.Stage)
local Suit = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Suit"))
local Vfx = require(script.Parent.Parent.Vfx)
local Fresh = require(script.Parent.Parent.Vfx.Fresh)
local Palette = require(script.Parent.Parent.Vfx.Palette)

local SHOT = "DeathGate"
-- (as in death_gate.py: where the set stands in its import, and the moments)
local CELL = Vector3.new(1000, 0, 0)
local PRESS, RED_AT, SCAN, SCAN_END, FACE = 2.95, 3.5, 3.9, 5.6, 8.7
local OUT = { { 5.98, -2 }, { 6.24, 14 }, { 6.5, 30 }, { 6.5, 46 } } -- when each row of tubes goes, and its z
local IN = { 7.66, 8.26, 9.72 }
local LIGHT, FLOOR, HELLO, NAMED = 9.9, 11.2, 12.05, 12.2
local CAR = Vector3.new(13.2, 1.7, 34)

local RED = Color3.fromRGB(255, 42, 48)
local DEEP = Color3.fromRGB(70, 6, 12)
local CYAN = Color3.fromRGB(94, 246, 255)
local PALE = Color3.fromRGB(255, 226, 220)
-- The error is stepped: hard jumps, twelve a second. A smooth move reads as smoke.
local STEP = 12
local LIMBS = { "Torso", "Head", "Left Arm", "Right Arm", "Left Leg", "Right Leg" }

local function ui(parent: Instance, class: string, props: { [string]: any }): any
	local item = Instance.new(class) :: any
	for key, value in pairs(props) do
		item[key] = value
	end
	item.Parent = parent
	return item
end

-- A body made of the error: every surface dark red, no picture left on it, lit from its edges.
local function corrupt(model: Model)
	for _, item in ipairs(model:GetDescendants()) do
		if
			item:IsA("SurfaceAppearance")
			or item:IsA("Decal")
			or item:IsA("Shirt")
			or item:IsA("Pants")
			or item:IsA("ShirtGraphic")
		then
			item:Destroy()
		elseif item:IsA("BasePart") then
			item.Color = DEEP
			item.Material = Enum.Material.SmoothPlastic
			item.CastShadow = false
			if item:IsA("MeshPart") then
				pcall(function()
					item.TextureID = ""
				end)
			end
		elseif item:IsA("SpecialMesh") then
			item.TextureId = ""
		end
	end
	local edge = Instance.new("Highlight")
	edge.FillColor = RED
	edge.FillTransparency = 0.72
	edge.OutlineColor = RED
	edge.OutlineTransparency = 0
	edge.DepthMode = Enum.HighlightDepthMode.Occluded
	edge.Parent = model
end

-- The gateway's sign: a wall with its middle stone knocked out, a red one turned in the gap. Drawn from plain frames.
local function wall(parent: Instance, color: Color3)
	for row = 0, 2 do
		for col = 0, 2 do
			if row ~= 1 or col ~= 1 then
				ui(parent, "Frame", {
					BorderSizePixel = 0,
					BackgroundColor3 = color,
					AnchorPoint = Vector2.new(0.5, 0.5),
					Position = UDim2.fromScale(0.18 + col * 0.32, 0.18 + row * 0.32),
					Size = UDim2.fromScale(0.27, 0.27),
				})
			end
		end
	end
	return ui(parent, "Frame", {
		Name = "Breach",
		BorderSizePixel = 0,
		BackgroundColor3 = RED,
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(0.2, 0.2),
		Rotation = 45,
	})
end

local function build(ctx)
	local set = ctx:set()
	if set == nil then
		-- (the import that holds the car park is missing: a plain floor and roof)
		for _, y in ipairs({ -0.5, 12.5 }) do
			ctx:part({
				size = Vector3.new(68, 1, 94),
				at = Vector3.new(0, y, 17),
				color = Color3.fromRGB(82, 82, 80),
				material = Enum.Material.Concrete,
			})
		end
	end
	local bodies: { [string]: Model } = {}
	local over = false
	table.insert(ctx.cleanups, function()
		over = true
	end)
	local function sound(t: number, slot: string, options: { [string]: any }?)
		ctx:at(t, function()
			Sfx.play(slot, options)
		end)
	end

	-- whoever sends it: the match suit's shape, all black
	local hacker = Stage.figure()
	for _, item in ipairs(hacker:GetDescendants()) do
		if item:IsA("Shirt") or item:IsA("Pants") then
			item.Color3 = Color3.fromRGB(40, 40, 46)
		elseif item:IsA("BasePart") and string.find(item.Name, "Tie") then
			Suit.paint(item, Color3.fromRGB(12, 12, 14))
		end
	end

	task.spawn(function()
		local who = ctx.victim
		ShotPlayer.play(SHOT, {
			at = ctx.zero,
			base = ctx.origin.Position - CELL,
			cast = if who then { victim = who, ghost1 = who, ghost2 = who, ghost3 = who } else nil,
			models = { hacker = hacker },
			onActor = function(slot: string, model: Model)
				bodies[slot] = model
				if string.find(slot, "ghost") then
					corrupt(model)
				end
			end,
			stop = function()
				return over
			end,
		})
	end)

	local function torso(slot: string): BasePart?
		local body = bodies[slot]
		return if body then ctx:limb(body, "Torso") else nil
	end

	-- The car park's own hum, dead with the last tubes.
	ctx:at(0, function()
		local hum = Sfx.play("mapHeaterHum", { volume = 0.9, looped = true })
		if hum then
			table.insert(ctx.cleanups, function()
				hum:Destroy()
			end)
			ctx:atNow(OUT[3][1], function()
				hum:Stop()
			end)
		end
	end)
	for k = 0, 4 do
		sound(0.12 + k * 0.45, "carKeys", { volume = 0.5, pitch = 0.95 + (k % 3) * 0.06 })
	end

	-- The key, and the car's answers: orange, twice. Then red, by itself.
	local function lamps(color: Color3, seconds: number)
		for side = -1, 1, 2 do
			local lamp = ctx:part({
				size = Vector3.new(0.12, 0.34, 0.8),
				at = CAR + Vector3.new(0, 0, side * 1.55),
				color = color,
				glow = true,
			})
			ctx:atNow(ctx:now() + seconds, function()
				lamp:Destroy()
			end)
		end
	end
	local ORANGE = Color3.fromRGB(255, 158, 44)
	sound(PRESS, "uiClick", { volume = 1 })
	for k, t in ipairs({ PRESS + 0.08, PRESS + 0.34, HELLO, HELLO + 0.3 }) do
		ctx:at(t, function()
			lamps(ORANGE, if k % 2 == 1 then 0.14 else 0.18)
			if k % 2 == 1 then
				Sfx.play("carChirp", { volume = if k == 1 then 0.7 else 1 })
			end
		end)
	end
	ctx:at(RED_AT, function()
		lamps(RED, FLOOR - RED_AT)
		Sfx.play("glitch", { volume = 0.8, pitch = 0.8 })
		Sfx.play("mapBreakerClunk", { volume = 0.5, pitch = 0.7 })
	end)
	for _, t in ipairs({ 4.12, 4.36, 4.6 }) do
		sound(t, "uiClick", { volume = 0.5, pitch = 0.9 })
	end
	for _, t in ipairs({ 5.0, 5.24, 5.48 }) do
		sound(t, "carKeys", { volume = 0.35, pitch = 1.2 })
	end

	-- Through the other one's eye: the world goes dark green, they are outlined, and it is written over their head.
	ctx:grade(SCAN, SCAN_END - 0.06, {
		Saturation = -0.65,
		Contrast = 0.2,
		Brightness = -0.05,
		TintColor = Color3.fromRGB(120, 214, 196),
	}, 0.03)
	local hud = ctx:layer(4)
	ctx:at(SCAN, function()
		local data = Sfx.play("dataScan")
		if data then
			ctx:atNow(SCAN_END, function()
				data:Destroy()
			end)
		end
		local body = bodies.victim
		local outline: Highlight? = nil
		if body then
			local h = Instance.new("Highlight")
			h.FillColor = RED
			h.FillTransparency = 0.82
			h.OutlineColor = RED
			h.Parent = body
			outline = h
		end
		local scan = ui(hud, "Frame", { Name = "Scan", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) })
		-- the sign over the head: the picture in its square, the bar that fills round to the end, the name of it
		local sign = ui(scan, "Frame", {
			Name = "Sign",
			BackgroundColor3 = Color3.fromRGB(24, 4, 8),
			BackgroundTransparency = 0.25,
			BorderSizePixel = 0,
			AnchorPoint = Vector2.new(0.5, 1),
			Size = UDim2.fromScale(0.13, 0.13),
			SizeConstraint = Enum.SizeConstraint.RelativeYY,
		})
		ui(sign, "UIStroke", { Color = RED, Thickness = 2 })
		local mark = ui(sign, "Frame", {
			BackgroundTransparency = 1,
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromScale(0.74, 0.74),
		})
		local breach = wall(mark, PALE)
		local track = ui(sign, "Frame", {
			BackgroundColor3 = Color3.fromRGB(60, 10, 16),
			BorderSizePixel = 0,
			Position = UDim2.fromScale(0, 1.09),
			Size = UDim2.fromScale(1, 0.09),
		})
		local fill = ui(track, "Frame", { BackgroundColor3 = RED, BorderSizePixel = 0, Size = UDim2.fromScale(0, 1) })
		local name = ui(sign, "TextLabel", {
			BackgroundTransparency = 1,
			AnchorPoint = Vector2.new(0, 0),
			Position = UDim2.fromScale(1.16, 0.02),
			Size = UDim2.fromScale(3.4, 0.36),
			FontFace = Font.fromName("Michroma", Enum.FontWeight.Bold),
			TextScaled = true,
			TextXAlignment = Enum.TextXAlignment.Left,
			TextColor3 = Color3.new(1, 1, 1),
			TextStrokeColor3 = Color3.fromRGB(150, 10, 20),
			TextStrokeTransparency = 0,
			Text = "",
		})
		local under = ui(sign, "TextLabel", {
			BackgroundTransparency = 1,
			Position = UDim2.fromScale(1.16, 0.46),
			Size = UDim2.fromScale(3.4, 0.26),
			FontFace = Font.fromName("Michroma"),
			TextScaled = true,
			TextXAlignment = Enum.TextXAlignment.Left,
			TextColor3 = PALE,
			Text = "",
		})
		local full = "BLACKWALL GATEWAY"
		ctx:during(SCAN, SCAN_END, function(t)
			local head = if body then ctx:limb(body, "Head") else nil
			local at = ctx:screen(
				if head then head.Position + Vector3.new(0, 1.5, 0) else ctx:world(Vector3.new(3.4, 6.5, 27))
			)
			sign.Position = UDim2.fromScale(at.X, at.Y)
			local u = math.clamp((t - SCAN - 0.35) / 1.2, 0, 1)
			-- (it fills in jumps, as an upload does)
			u = math.floor(u * 9 + 0.001) / 9
			fill.Size = UDim2.fromScale(u, 1)
			name.Text = string.sub(full, 1, math.floor((t - SCAN) * 34))
			under.Text = if u < 1 then string.format("UPLOAD %d%%", u * 100) else "LET IT IN"
			breach.Size = UDim2.fromScale(0.2 + 0.5 * u * u, 0.2 + 0.5 * u * u)
		end)
		ctx:atNow(SCAN_END, function()
			scan:Destroy()
			if outline then
				outline:Destroy()
			end
		end)
	end)

	-- The tubes go, a row at a time, the farthest first. (Their glass is one mesh with every other row's: a dark cover.)
	local covers: { [number]: { BasePart } } = {}
	local function row(z: number, on: boolean)
		for _, cover in ipairs(covers[z] or {}) do
			cover.Transparency = if on then 1 else 0
		end
		for _, lamp in ipairs(if set then set:GetChildren() else {}) do
			if lamp.Name == "Lamp" and lamp:IsA("BasePart") then
				local light = lamp:FindFirstChildWhichIsA("Light")
				if light and math.abs(ctx.origin:PointToObjectSpace(lamp.Position).Z - z) < 4 then
					light.Enabled = on
				end
			end
		end
	end
	for k, out in ipairs(OUT) do
		covers[out[2]] = {}
		for _, x in ipairs({ -16, 0, 16 }) do
			local cover = ctx:part({
				size = Vector3.new(0.62, 0.17, 5.1),
				at = Vector3.new(x, 11.7, out[2]),
				color = Color3.fromRGB(40, 42, 44),
				alpha = 1,
				cast = false,
			})
			table.insert(covers[out[2]], cover)
		end
		ctx:at(out[1], function()
			row(out[2], false)
			if k < 4 then
				Sfx.play("mapBreakerClunk", { volume = 0.5 + 0.25 * k, pitch = 1.15 - 0.12 * k })
			end
		end)
	end
	-- ... and when it is over the row above them comes back on, as if nothing had been the matter.
	for k, t in ipairs({ 11.62, 11.68, 11.8, 11.86, 11.94 }) do
		ctx:at(t, function()
			row(30, k % 2 == 1)
			if k == 1 or k == 5 then
				Sfx.play("mapBreakerClunk", { volume = 0.35, pitch = 1.5 })
			end
		end)
	end
	sound(OUT[3][1] + 0.05, "mapPowerDown", { volume = 0.8, pitch = 0.8 })
	ctx:grade(OUT[3][1], nil, { Saturation = -0.1, Contrast = 0.14, TintColor = Color3.fromRGB(255, 232, 230) }, 0.1)

	-- The red ones: parts of them knocked sideways twelve times a second, thin bars of red and cyan where the picture of
	-- them tears. The same bars on the victim, more of them for each one that is inside.
	local slabs: { [string]: { BasePart } } = {}
	local rests: { [Motor6D]: CFrame } = {}
	local function bars(slot: string, count: number)
		local list = slabs[slot]
		if not list then
			list = {}
			slabs[slot] = list
			for k = 1, 12 do
				local bar = ctx:part({
					size = Vector3.new(1, 0.1, 0.05),
					at = Vector3.new(0, -60, 0),
					color = if k % 4 == 0 then CYAN elseif k % 5 == 0 then PALE else RED,
					glow = true,
					alpha = 1,
					cast = false,
				})
				table.insert(list, bar)
			end
		end
		local body = bodies[slot]
		local cam = workspace.CurrentCamera.CFrame
		for k, bar in ipairs(list) do
			local limb = if body and k <= count then ctx:limb(body, LIMBS[math.random(#LIMBS)]) else nil
			if limb and math.random() < 0.8 then
				local half = limb.Size / 2
				local spot = limb.CFrame:PointToWorldSpace(
					Vector3.new((math.random() * 2 - 1) * half.X * 1.3, (math.random() * 2 - 1) * half.Y, 0)
				)
				local wide = math.random()
				bar.Size = Vector3.new(0.3 + wide * 1.5, 0.04 + wide * wide * 0.16, 0.05)
				bar.CFrame = CFrame.new(spot - cam.LookVector * 0.75) * cam.Rotation
				bar.Transparency = 0.1 + math.random() * 0.4
			else
				bar.Transparency = 1
			end
		end
	end
	local function knock(slot: string, chance: number)
		local body = bodies[slot]
		if not body then
			return
		end
		for _, joint in ipairs(body:GetDescendants()) do
			if joint:IsA("Motor6D") and joint.Name ~= "RootJoint" then
				local rest = rests[joint]
				if not rest then
					rest = joint.C0
					rests[joint] = rest
				end
				joint.C0 = if math.random() < chance
					then CFrame.new(math.random(-2, 2) * 0.16, 0, math.random(-1, 1) * 0.16) * rest
					else rest
			end
		end
	end
	local last = -1
	ctx:during(OUT[3][1], NAMED, function(t)
		local step = math.floor(t * STEP)
		if step == last then
			return
		end
		last = step
		for k, slot in ipairs({ "ghost1", "ghost2", "ghost3" }) do
			local here = if k == 1
				then t < IN[1]
				elseif k == 2 then t > IN[2] - 0.62 and t < IN[2]
				else t > FACE and t < IN[3]
			knock(slot, if here then (if k == 3 then 0.12 else 0.3) else 0)
			bars(slot, if here then (if k == 3 then 5 else 9) else 0)
		end
		local inside = 0
		for _, at in ipairs(IN) do
			if t > at then
				inside += 1
			end
		end
		-- (full while they hang in the light, dying away once they are on the floor)
		local count = if t < LIGHT then inside * 3 elseif t < FLOOR then 12 else math.floor(9 * (NAMED - t))
		bars("victim", count)
		knock("victim", if t < FLOOR and inside > 0 then 0.06 * inside else 0)
	end)

	-- Each one that goes in: their outline burns red for a moment, and what did not fit falls off in square flakes.
	local inner: Highlight? = nil
	for k, t in ipairs(IN) do
		sound(t - 0.42, "ghostIn", { volume = if k == 3 then 0.6 else 1, pitch = 1.1 - 0.1 * k })
		ctx:at(t, function()
			Sfx.play("glitch", { volume = 1, pitch = 1.1 - 0.12 * k })
			Sfx.play("bodyFall", { volume = 0.5, pitch = 1.3 })
			local chest = torso("victim")
			local body = bodies.victim
			if not chest or not body then
				return
			end
			local h = inner
			if not h then
				h = Instance.new("Highlight")
				h.FillColor = RED
				h.OutlineColor = RED
				h.DepthMode = Enum.HighlightDepthMode.Occluded
				h.Parent = body
				inner = h
			end
			h.FillTransparency = 0.1
			h.OutlineTransparency = 0
			ctx:tween(h, 0.4, { FillTransparency = 1, OutlineTransparency = 0.8 - 0.25 * k })
			Vfx.Screen.shake(0.5 + 0.2 * k, 0.25)
			Vfx.Emit.burst(chest.CFrame, {
				tex = "VfxChunk",
				grid = 2,
				fps = 0,
				startRandom = true,
				color = { { 0, PALE }, { 0.3, RED }, { 1, DEEP } },
				size = { { 0, 0.26 }, { 1, 0.08 } },
				life = { 0.35, 0.9 },
				speed = { 5, 13 },
				spread = 180,
				drag = 3,
				accel = Vector3.new(0, -14, 0),
				light = 0.6,
				bright = 1.6,
			}, 26, Vector3.new(1.6, 2.6, 0.8))
		end)
	end
	sound(FACE, "heartbeat", { volume = 1, pitch = 0.75 })
	sound(FACE + 0.6, "heartbeat", { volume = 1, pitch = 0.75 })
	sound(FACE, "screenStatic", { volume = 0.35, pitch = 0.7 })

	-- It opens. White-red light out of the floor through them.
	sound(LIGHT - 0.1, "gateOpen", { volume = 1 })
	ctx:at(LIGHT, function()
		local chest = torso("victim")
		local at = if chest then ctx.origin:PointToObjectSpace(chest.Position) else Vector3.new(3.4, 3, 27.4)
		-- (it stands behind them from where it is seen: they are the dark shape in the light)
		local away = workspace.CurrentCamera.CFrame.LookVector * Vector3.new(1, 0, 1)
		local foot = CFrame.new(ctx:world(Vector3.new(at.X, 0.05, at.Z)) + away.Unit * 1.7)
		Fresh.pillar(foot, { ramp = Palette.DANGER, height = 11.9, radius = 1.5, seconds = 1.05, lead = 0.06 })
		Vfx.Screen.shake(1.3, 0.7)
		if ctx.victim == game:GetService("Players").LocalPlayer.UserId then
			Vfx.Screen.flash(Color3.fromRGB(255, 200, 196), 0.45, 0.35)
		end
		if inner then
			ctx:tween(inner, 0.2, { FillTransparency = 0.8, OutlineTransparency = 0 })
		end
		Vfx.Emit.burst(foot, {
			tex = "VfxSparks",
			ramp = Palette.DANGER,
			size = { { 0, 0.3 }, { 1, 0.06 } },
			life = { 0.6, 1.1 },
			speed = { 10, 26 },
			spread = 70,
			drag = 2,
			accel = Vector3.new(0, -26, 0),
			face = "along",
			bright = 1.8,
		}, 46, Vector3.new(1.5, 0.2, 1.5))
	end)

	-- Out: nothing left on. The key on the floor, and the car says hello.
	sound(10.62, "carKeyDrop")
	ctx:at(FLOOR, function()
		if inner then
			ctx:tween(inner, 0.5, { FillTransparency = 1, OutlineTransparency = 1 })
		end
		Sfx.play("winCityDie", { volume = 0.7 })
	end)
	sound(FLOOR + 0.2, "bodyFall", { volume = 0.6, pitch = 1.3 })
	sound(FLOOR + 0.5, "bodyFall", { volume = 1 })
	ctx:at(FLOOR + 0.5, function()
		local chest = torso("victim")
		if chest then
			Vfx.Emit.make(chest, {
				tex = "VfxSmoke",
				grid = 8,
				startRandom = true,
				color = Color3.fromRGB(70, 60, 62),
				size = { { 0, 0.5 }, { 1, 2 } },
				alpha = { { 0, 1 }, { 0.25, 0.7 }, { 1, 1 } },
				life = { 1.4, 2.2 },
				speed = { 0.4, 1 },
				spread = 20,
				accel = Vector3.new(0, 1.6, 0),
				lit = 0.6,
				light = 0.1,
				rate = 7,
			})
		end
	end)

	ctx:at(NAMED, function()
		if ctx.closing then
			table.insert(ctx.cleanups, ctx.closing())
		end
	end)
end

return { length = 14.6, closes = true, build = build, shot = SHOT }
