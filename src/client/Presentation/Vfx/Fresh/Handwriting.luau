--!strict
-- Write in the Air (plan 02): light writing, as in the Death Note. A real flowing line of handwriting in gold light follows the
-- finger, the full stop stamps, and then the writing burns away from start to end into embers. A scribble of loops, never a
-- name (real names are secret).
--
--   gather   0.4 s the finger's light comes on with a small glint: the pen is set down
--   body     0.4 to 1.95 s the line flows from the fingertip in loops like joined writing, a soft glow round it
--   hit      2.3 s the full stop: stamped in big and settling, a white-hot star, a ring and sparks, the finger's light flares
--   break-up 2.55 to 3.15 s it burns from the first letter to the last: each piece flushes orange and goes, an ember off it
--   residue  the embers drifting up for a second or more
--
-- Parts (two per piece of line, up to 190 pieces), one emitter for the embers, Small.tap's few for the full stop, one light on the
-- finger. Reduce motion: no loops of the line bouncing, it appears along the finger's path and fades out whole, no flash. Low
-- graphics (`particles = false`): the line without its glow, no embers.

local Clock = require(script.Parent.Parent.Clock)
local Ease = require(script.Parent.Parent.Ease)
local Emit = require(script.Parent.Parent.Emit)
local Palette = require(script.Parent.Parent.Palette)
local Small = require(script.Parent.Small)
local C = require(script.Parent.Common)

local Handwriting = {}

export type Options = {
	ramp: Palette.Ramp?,
	particles: boolean?, -- the glow round the line, the embers, the stars (on)
	from: number?, -- seconds the line starts (0.4)
	to: number?, -- seconds it ends (1.95)
	stop: number?, -- seconds the full stop lands (2.3)
	burn: number?, -- seconds the burning starts (2.55)
}

export type Handle = { stop: () -> (), destroy: () -> () }

local MOST = 190 -- pieces of line
local STEP = 0.07 -- studs the point moves before another piece is laid
local THICK = 0.06
local BURN = 0.6 -- seconds from the first piece burning to the last
local EMBER = Color3.fromRGB(255, 128, 40)

type Piece = { core: Part, glow: Part?, at: number, gone: boolean }

function Handwriting.write(root: BasePart, arm: BasePart, options: Options?): Handle
	local o = options or {}
	local ramp = C.ramp(o)
	local still = C.still()
	local particles = o.particles ~= false
	local from, to = o.from or 0.4, o.to or 1.95
	local stopAt, burnAt = o.stop or 2.3, o.burn or 2.55
	local pieces: { Piece } = {}
	local stamps: { Part } = {}

	local tip = Instance.new("Attachment")
	tip.Name = "DGWriting"
	tip:SetAttribute("DGEmote", true)
	tip.Position = Vector3.new(0, -1.15, 0)
	tip.Parent = arm
	local light = Instance.new("PointLight")
	light.Color = ramp[2]
	light.Range = 7
	light.Brightness = 0
	light.Shadows = false
	light.Parent = tip

	local holder: Part? = nil
	local embers: ParticleEmitter? = nil
	if particles and not still then
		local point = Emit.point(root.Position)
		holder = point
		embers = Emit.make(point, {
			name = "DGWritingEmbers",
			tex = "VfxSparks",
			ramp = { ramp[1], EMBER, Color3.fromRGB(90, 30, 10) },
			size = { { 0, 0.05 }, { 0.15, 0.3 }, { 1, 0.06 } },
			alpha = { { 0, 0.8 }, { 0.15, 0 }, { 0.7, 0.2 }, { 1, 1 } },
			life = { 0.7, 1.5 },
			speed = { 0.6, 2.2 },
			spread = 70,
			accel = Vector3.new(0, 2.6, 0),
			drag = 2,
			rot = { 0, 360 },
			bright = 1.8,
		})
	end

	local began = Clock.now()
	local last: Vector3? = nil
	local travelled = 0
	local stamped = false
	local burning = false
	local burnBegan = 0
	local burnTime = BURN
	local oldest = 1
	local cancelled = false
	local release: () -> () = function() end

	local function segment(a: Vector3, b: Vector3, thick: number, colour: Color3, solid: number): Part
		return C.part({
			name = "DGWritingLine",
			size = Vector3.new(thick, thick, (b - a).Magnitude + thick * 0.8),
			cframe = CFrame.lookAt((a + b) / 2, b),
			colour = colour,
			transparency = 1 - solid,
		})
	end

	-- where the pen is: the fingertip, with the loops of joined writing wound round its path (in the writer's own right and up, so
	-- the finger's left-to-right travel unrolls them into a line of "letters" of uneven height)
	local function pen(u: number): Vector3
		local at = tip.WorldPosition
		if still then
			return at
		end
		local frame = root.CFrame
		local beat = u * math.pi * 2 * 6
		local tall = 0.26 + 0.2 * math.abs(math.sin(u * 11.3)) + (if math.sin(u * 19.7) > 0.8 then 0.28 else 0)
		local swell = math.min(1, u * 8) * math.min(1, (1 - u) * 8)
		return at
			+ frame.RightVector * (math.sin(beat) * 0.2 * swell + (u - 0.5) * 3)
			+ frame.UpVector * (-math.cos(beat) + 0.3) * tall * swell
	end

	local function lay(at: Vector3)
		local previous = last
		if not previous then
			last = at
			return
		end
		local moved = (at - previous).Magnitude
		if moved < STEP or #pieces >= MOST then
			return
		end
		travelled += moved
		local core = segment(previous, at, THICK, ramp[1]:Lerp(ramp[2], 0.5), 1)
		local glow: Part? = nil
		if particles then
			glow = segment(previous, at, THICK * 2.6, ramp[2], 0.16)
		end
		table.insert(pieces, { core = core, glow = glow, at = Clock.now(), gone = false })
		last = at
	end

	local function drop(piece: Piece)
		piece.gone = true
		if holder and embers then
			holder.Position = piece.core.Position
			if Emit.share() > 0.5 or math.random() < 0.5 then
				embers:Emit(1)
			end
		end
		piece.core:Destroy()
		if piece.glow then
			piece.glow:Destroy()
		end
	end

	local function stamp()
		local at = last or tip.WorldPosition
		local camera = workspace.CurrentCamera
		local toward = if camera then (camera.CFrame.Position - at).Unit else root.CFrame.LookVector
		-- (the pen is lifted, drawn across and jabbed in: the dot stands where the finger is then)
		-- (at the end of the line, a little on from its last letter)
		local spot = at + root.CFrame.RightVector * 0.35 - Vector3.new(0, 0.2, 0) + toward * 0.05
		local dot = C.part({
			name = "DGWritingStop",
			shape = Enum.PartType.Ball,
			size = Vector3.one * 0.7,
			cframe = CFrame.new(spot),
			colour = ramp[1],
		})
		table.insert(stamps, dot)
		Clock.tween(if still then 0.01 else 0.18, Ease.outQuad, function(u)
			if dot.Parent then
				dot.Size = Vector3.one * (0.7 - 0.42 * u)
			end
		end)
		if particles and not still then
			release = Small.tap(spot, { ramp = ramp, scale = 1.1, sparks = 10, light = false, lead = 0.02 })
			light.Brightness = 5
			Clock.tween(0.6, Ease.outQuad, function(u)
				if light.Parent and not burning then
					light.Brightness = 5 - 3.8 * u
				end
			end)
		end
	end

	local function destroyAll()
		for _, piece in ipairs(pieces) do
			if not piece.gone then
				piece.core:Destroy()
				if piece.glow then
					piece.glow:Destroy()
				end
			end
		end
		table.clear(pieces)
		for _, dot in ipairs(stamps) do
			dot:Destroy()
		end
		table.clear(stamps)
		tip:Destroy()
		if holder then
			local point = holder
			Clock.after(1.6, function()
				point:Destroy()
			end)
		end
	end

	local function burn(seconds: number)
		if burning then
			return
		end
		burning = true
		burnBegan = Clock.now()
		burnTime = seconds
	end

	local writing = false
	local stopLoop = Clock.every(function(_, now)
		if cancelled then
			return false
		end
		local t = now - began
		if not arm.Parent or not root.Parent then
			destroyAll()
			return false
		end
		if not burning and t >= from and t < to then
			if not writing then
				writing = true
				Clock.tween(0.25, Ease.outQuad, function(u)
					if light.Parent and not stamped then
						light.Brightness = 1.3 * u
					end
				end)
				if particles and not still then
					Small.tap(
						tip.WorldPosition,
						{ ramp = ramp, scale = 0.45, lite = true, sparks = 3, light = false, lead = 0.01 }
					)
				end
			end
			lay(pen((t - from) / (to - from)))
		end
		if not burning and not stamped and t >= stopAt then
			stamped = true
			stamp()
		end
		if not burning and t >= burnAt then
			burn(BURN)
		end
		if burning then
			local u = math.clamp((now - burnBegan) / burnTime, 0, 1)
			if still then
				for _, piece in ipairs(pieces) do
					piece.core.Transparency = u
					if piece.glow then
						piece.glow.Transparency = 0.84 + 0.16 * u
					end
				end
				for _, dot in ipairs(stamps) do
					dot.Transparency = u
				end
			else
				local front = u * (#pieces + 8)
				-- (eight pieces ahead of the burn flush orange before they go)
				for i = oldest, math.min(#pieces, math.floor(front)) do
					local piece = pieces[i]
					piece.core.Color = EMBER
					if piece.glow then
						piece.glow.Color = EMBER
					end
				end
				local gone = math.floor(front) - 8
				while oldest <= gone and oldest <= #pieces do
					drop(pieces[oldest])
					oldest += 1
				end
				if u >= 1 then
					for _, dot in ipairs(stamps) do
						if holder and embers then
							holder.Position = dot.Position
							embers:Emit(4)
						end
						dot.Transparency = 1
					end
				end
			end
			light.Brightness = math.min(light.Brightness, 2 * (1 - u))
			if u >= 1 then
				destroyAll()
				return false
			end
		end
		return true
	end)

	return {
		-- (the emote's end, or walking off: what is written burns away fast)
		stop = function()
			if cancelled then
				return
			end
			release()
			burn(0.35)
		end,
		destroy = function()
			if cancelled then
				return
			end
			cancelled = true
			stopLoop()
			release()
			destroyAll()
		end,
	}
end

return Handwriting
