--!strict
-- Blindfold Lift, the LIFT (plan 02): the blindfold goes up and Gojo shows his eyes. The eyes flare, a round window of starry void
-- tears open behind you for a moment, then snaps shut.
--
--   gather   0.2 s before the hit: specks drawn in to between the eyes
--   hit      the eyes flare (a star between them, one at the chest; the one light is the eyes' own, EmoteFx/Props), and the window bursts open from nothing in 0.16 s with
--            a ring of blue light round its edge
--   body     about 1.4 s: deep black with a blue rim, stars turning slowly in it, two soft violet clouds, a few stars that twinkle
--   break-up it snaps shut, first flat to a slit, then to nothing, with a white glint where it was
--   residue  a few stars left drifting down
--
-- One round sign and up to thirty-two stars; emitters for the clouds and the sparks. The window faces the viewer and stands on
-- the far side of the body, so it never covers you. Reduce motion: it fades in and out, no flare, no punch. Low graphics
-- (`particles = false`): the window and twelve stars.

local Clock = require(script.Parent.Parent.Clock)
local Ease = require(script.Parent.Parent.Ease)
local Emit = require(script.Parent.Parent.Emit)
local Moment = require(script.Parent.Parent.Moment)
local Palette = require(script.Parent.Parent.Palette)
local Screen = require(script.Parent.Parent.Screen)
local Small = require(script.Parent.Small)
local C = require(script.Parent.Common)

local Void = {}

export type Options = {
	ramp: Palette.Ramp?,
	particles: boolean?, -- the flare, the clouds, the sparks (on)
	own: boolean?, -- this player's own body: a small punch of the lens
	lead: number?, -- seconds from the start to the hit (0.9)
}

export type Handle = { stop: () -> (), destroy: () -> () }

local ACROSS = 7.6 -- studs, the window's width
local OPEN = 0.16
local HOLD = 1.35
local SHUT = 0.2

type Star = { part: Part, x: number, y: number, size: number, phase: number }

function Void.void(root: BasePart, eyes: { BasePart }, options: Options?): Handle
	local o = options or {}
	local ramp = C.ramp(o)
	local hot = C.hotter(ramp)
	local still = C.still()
	local particles = o.particles ~= false
	local lead = o.lead or 0.9
	local random = Random.new(9)
	local gone = false
	local made: { Instance } = {}
	local jobs: { () -> () } = {}
	local cancels: { () -> () } = {}

	local function middle(): Vector3
		if #eyes >= 2 and eyes[1].Parent then
			return (eyes[1].Position + eyes[2].Position) / 2
		end
		return root.Position + Vector3.new(0, 1.6, 0)
	end

	if particles and not still then
		-- the eyes' flare and the chest's answer, its gather drawn in before the beat
		Clock.after(math.max(0, lead - 0.2), function()
			if gone then
				return
			end
			table.insert(
				cancels,
				Small.tap(
					middle(),
					{ ramp = ramp, scale = 0.8, gather = true, lite = true, sparks = 4, light = false, lead = 0.2 }
				)
			)
			table.insert(
				cancels,
				Small.tap(root.Position, { ramp = ramp, scale = 1.7, sparks = 14, light = false, lead = 0.2 })
			)
		end)
	end

	local function openWindow()
		local camera = workspace.CurrentCamera
		if gone or not camera or not root.Parent then
			return
		end
		local look = camera.CFrame.LookVector
		local flat = Vector3.new(look.X, 0, look.Z)
		flat = if flat.Magnitude > 0.01 then flat.Unit else Vector3.zAxis
		local centre = root.Position + Vector3.new(0, 1.5, 0) + flat * 2.4
		-- (the plane of the window faces the viewer: right and up in it, `front` toward the viewer)
		local right = flat:Cross(Vector3.yAxis).Unit
		local up = Vector3.yAxis
		local front = -flat
		-- (a round sign that faces the viewer: a cylinder of this size shows its flat sides round the rim)
		local plane = Emit.point(centre)
		table.insert(made, plane)
		local sign = Instance.new("BillboardGui")
		sign.Name = "DGVoid"
		sign.Adornee = plane
		sign.LightInfluence = 0
		sign.MaxDistance = 200
		sign.Size = UDim2.fromScale(0.1, 0.1)
		sign:SetAttribute("DGEmote", true)
		sign.Parent = plane
		local function round(across: number, colour: Color3, z: number): Frame
			local disc = Instance.new("Frame")
			disc.BorderSizePixel = 0
			disc.BackgroundColor3 = colour
			disc.BackgroundTransparency = 1
			disc.AnchorPoint = Vector2.new(0.5, 0.5)
			disc.Position = UDim2.fromScale(0.5, 0.5)
			disc.Size = UDim2.fromScale(across, across)
			disc.ZIndex = z
			local corner = Instance.new("UICorner")
			corner.CornerRadius = UDim.new(1, 0)
			corner.Parent = disc
			disc.Parent = sign
			return disc
		end
		local rim = round(1, ramp[2], 1)
		local deep = round(0.95, Color3.fromRGB(4, 5, 14), 2)
		local stars: { Star } = {}
		for i = 1, if particles then 32 else 12 do
			local r = math.sqrt(random:NextNumber()) * (ACROSS / 2 - 0.3)
			local a = random:NextNumber(0, math.pi * 2)
			local size = random:NextNumber(0.06, if i <= 4 then 0.3 else 0.14)
			local part = C.part({
				name = "DGVoidStar",
				shape = Enum.PartType.Ball,
				size = Vector3.one * size,
				cframe = CFrame.new(centre),
				colour = if i % 3 == 0 then ramp[2] else ramp[1],
				transparency = 1,
			})
			table.insert(made, part)
			table.insert(stars, { part = part, x = r * math.cos(a), y = r * math.sin(a), size = size, phase = a * 3 })
		end

		local holder: Part? = nil
		local clouds: ParticleEmitter? = nil
		local glints: ParticleEmitter? = nil
		if particles then
			local point = Emit.point(centre + front * 0.35, Vector3.new(0.2, 0.2, 0.2))
			holder = point
			table.insert(made, point)
			clouds = Emit.make(point, {
				name = "DGVoidCloud",
				tex = "VfxMist",
				color = Color3.fromRGB(104, 74, 210),
				size = { { 0, 3 }, { 1, 5.4 } },
				alpha = { { 0, 1 }, { 0.3, 0.55 }, { 0.7, 0.7 }, { 1, 1 } },
				life = 1.3,
				rot = { 0, 360 },
				spin = if still then 0 else { -20, 20 },
				locked = true,
				light = 0.8,
				bright = 1,
			})
			glints = Emit.make(point, {
				name = "DGVoidGlint",
				tex = "VfxGlint",
				ramp = hot,
				size = C.size("VfxGlint", 2.6, { { 0, 0 }, { 0.3, 2.6 }, { 1, 0 } }),
				alpha = { { 0, 0 }, { 0.5, 0.1 }, { 1, 1 } },
				life = 0.55,
				bright = 2.3,
			})
			clouds:Emit(2)
		end

		local opened = Clock.now()
		local shut = false
		if o.own == true and not still then
			Screen.punch(3, 0.3)
		end
		table.insert(
			jobs,
			Clock.every(function(_, now)
				if gone then
					return false
				end
				local t = now - opened
				local wide: number
				local tall: number
				local solid = 1
				if t < OPEN then
					local u = t / OPEN
					wide = if still then 1 else Ease.outBack(u)
					tall = wide
					solid = if still then u else 1
				elseif t < OPEN + HOLD then
					wide, tall = 1, 1
				else
					-- (shut: flat to a slit, then gone)
					local u = math.clamp((t - OPEN - HOLD) / SHUT, 0, 1)
					if still then
						wide, tall, solid = 1, 1, 1 - u
					else
						tall = math.max(0.03, 1 - math.min(1, u * 1.7))
						wide = 1 - math.max(0, u * 1.7 - 1) / 0.7
					end
					if u >= 1 and not shut then
						shut = true
						if glints and not still then
							glints:Emit(1)
						end
						rim.BackgroundTransparency = 1
						deep.BackgroundTransparency = 1
					end
				end
				if not shut then
					local flatten = math.max(0.03, tall)
					sign.Size = UDim2.fromScale(ACROSS * 1.05 * wide, ACROSS * 1.05 * tall)
					rim.BackgroundTransparency = 1 - solid
					deep.BackgroundTransparency = 1 - solid
					for i, star in ipairs(stars) do
						local turn = if still then 0 else t * 0.22
						local x = star.x * math.cos(turn) - star.y * math.sin(turn)
						local y = star.x * math.sin(turn) + star.y * math.cos(turn)
						star.part.CFrame =
							CFrame.new(centre + front * 0.14 + right * x * wide + up * y * wide * math.min(1, flatten))
						local twinkle = if still or i > 8 then 1 else 0.55 + 0.45 * math.sin(now * 9 + star.phase)
						star.part.Transparency = 1 - solid * twinkle
					end
					return true
				end
				-- (the last stars drift down and go)
				local u = math.clamp((t - OPEN - HOLD - SHUT) / 0.8, 0, 1)
				for i, star in ipairs(stars) do
					if i > 8 then
						star.part.Transparency = 1
					else
						star.part.Position -= Vector3.new(0, 0.012, 0)
						star.part.Transparency = u
					end
				end
				if u >= 1 then
					for _, item in ipairs(made) do
						if item ~= holder then
							item:Destroy()
						end
					end
					if holder then
						holder:Destroy()
					end
					return false
				end
				return true
			end)
		)
	end

	local cancelMoment = Moment.play(middle(), { lead = lead, hit = openWindow })

	local function clear()
		cancelMoment()
		for _, cancel in ipairs(cancels) do
			cancel()
		end
		for _, cancel in ipairs(jobs) do
			cancel()
		end
		for _, item in ipairs(made) do
			item:Destroy()
		end
	end

	return {
		-- (the emote's end: whatever has not happened does not; a window already open closes by its own clock, which is
		-- shorter than the clip that is left)
		stop = function()
			if gone then
				return
			end
			gone = true
			clear()
		end,
		destroy = function()
			if gone then
				return
			end
			gone = true
			clear()
		end,
	}
end

return Void
