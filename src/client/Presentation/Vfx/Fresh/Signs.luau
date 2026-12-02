--!strict
-- The sound of menace, made visible (plan 02, Menacing Pose): heavy ゴ letters that SLAM in round a body one at a time, three
-- to a round (ゴ, ゴ, ゴ, a beat of nothing, ゴ, ゴ, ゴ), each landing with a thud, hanging a moment and crumbling to ash. Not a
-- sign drifting up and fading: a weight arriving.
--
--   gather   none of its own (Fresh/Menace's specks draw in to the chest before the first one lands)
--   hit      every landing: the letter drops from 1.9 times its size to its size in 0.1 s, a white-hot star and a ring flash round
--            it, six sparks, and on one's own screen a small narrowing of the lens
--   body     the letter hangs 1.9 s, shuddering for the first third of a second, dark violet with a bright outline so it reads
--            on a lit floor as well as a dark one (a dark layer laid over, never added)
--   break-up the letter swells a little and goes out in 0.28 s, throwing a few dark flakes of ash
--   residue  the flakes drifting down for a second or two
--
-- Four emitters in all (star, ring, sparks, flakes), kept on ONE held point that is moved to each landing: the budget stays the
-- same however many letters there are. `particles = false` (Low graphics, Reduce motion) keeps the letters alone.

local Clock = require(script.Parent.Parent.Clock)
local Ease = require(script.Parent.Parent.Ease)
local Emit = require(script.Parent.Parent.Emit)
local Palette = require(script.Parent.Parent.Palette)
local Screen = require(script.Parent.Parent.Screen)
local C = require(script.Parent.Common)

local Signs = {}

export type Options = {
	ramp: Palette.Ramp?, -- the pose's own colour (Palette.emote)
	text: string?, -- the letter (ゴ)
	size: number?, -- the letter's height in studs (3.9)
	own: boolean?, -- the body is this player's: a small punch of the lens on each landing
	particles: boolean?, -- the star, ring, sparks and ash at each landing (on; off keeps the letters alone)
	first: number?, -- seconds from the start to the first landing (0.6)
	hold: number?, -- seconds a letter hangs (1.9)
}

export type Handle = {
	stop: () -> (), -- the pose ends: no more land, the ones up go out quickly
	destroy: () -> (), -- gone now
}

-- Where the letters land, as (right, up, toward the viewer) of the body's middle in the VIEWER's frame, and how each leans
-- (degrees). Six places, used in order, so two rounds of three never share a place while the first is still up.
local SLOTS: { { number } } = {
	{ 2.9, 1.4, 0.5, 9 },
	{ -3.0, 2.4, 0.5, -11 },
	{ 0.4, 4.4, 0.3, 4 },
	{ -2.8, 0.1, 0.5, -8 },
	{ 3.1, 2.9, 0.5, 13 },
	{ -1.1, 4.6, 0.3, -5 },
}
local STEP = 0.5 -- seconds between the three letters of a round
local CYCLE = 3.4 -- seconds from the start of one round to the start of the next
local OUTLINE = { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } }

type Letter = {
	gui: BillboardGui,
	labels: { TextLabel },
	at: Vector3,
	lean: number,
	crumbleAt: number,
	done: boolean,
}

local function label(parent: Instance, text: string, colour: Color3, dx: number, dy: number): TextLabel
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1
	l.Position = UDim2.fromScale(dx, dy)
	l.Size = UDim2.fromScale(1, 1)
	l.Text = text
	l.TextScaled = true
	l.FontFace = Font.fromEnum(Enum.Font.GothamBlack)
	l.TextColor3 = colour
	l.TextStrokeTransparency = 1
	l:SetAttribute("KeepFont", true)
	l.Parent = parent
	return l
end

-- Heavy ゴ letters landing round `root`, until stop or destroy.
function Signs.letters(root: BasePart, options: Options?): Handle
	local o = options or {}
	local ramp = C.ramp(o)
	local hot, shade = C.hotter(ramp), C.shadow(ramp)
	local text = o.text or "ゴ"
	local size = o.size or 3.9
	local hold = o.hold or 1.9
	local still = C.still()
	local particles = o.particles ~= false and not still
	local fill = shade[1]
	local outline = ramp[2]:Lerp(Color3.new(1, 1, 1), 0.12)
	local going = true
	local gone = false
	local letters: { Letter } = {}
	local jobs: { () -> () } = {}

	-- (one held point the landing's emitters sit on; it is moved to each landing before they are fired)
	local holder: Part? = nil
	local star: ParticleEmitter? = nil
	local ring: ParticleEmitter? = nil
	local sparks: ParticleEmitter? = nil
	local flakes: ParticleEmitter? = nil
	if particles then
		local point = Emit.point(root.Position)
		holder = point
		star = Emit.make(point, {
			name = "DGSignStar",
			tex = "VfxImpactC",
			ramp = ramp,
			size = C.size("VfxImpactC", 2.4, { { 0, 1 }, { 0.2, 2.4 }, { 1, 2.7 } }),
			alpha = { { 0, 0.15 }, { 0.5, 0.3 }, { 1, 1 } },
			life = 0.55,
			rot = { 0, 360 },
			bright = 1.1,
		})
		ring = Emit.make(point, {
			name = "DGSignRing",
			tex = "VfxShock",
			ramp = ramp,
			size = C.size("VfxShock", 4.6, { { 0, 1.4 }, { 0.5, 4.2 }, { 1, 4.6 } }),
			alpha = { { 0, 0.5 }, { 0.5, 0.7 }, { 1, 1 } },
			life = 0.55,
			rot = { 0, 360 },
			bright = 0.9,
		})
		sparks = Emit.make(point, {
			name = "DGSignSparks",
			tex = "VfxSparks",
			ramp = hot,
			size = { { 0, 0.5 }, { 1, 0.1 } },
			alpha = { { 0, 1 }, { 0.08, 0 }, { 0.7, 0.2 }, { 1, 1 } },
			life = { 0.3, 0.6 },
			speed = { 8, 18 },
			drag = 3,
			accel = Vector3.new(0, -20, 0),
			spread = 180,
			face = "along",
			bright = 1.5,
		})
		flakes = Emit.make(point, {
			name = "DGSignAsh",
			tex = "VfxAshFlakes",
			ramp = shade,
			size = { { 0, 0.6 }, { 1, 0.4 } },
			alpha = { { 0, 1 }, { 0.15, 0.2 }, { 0.75, 0.35 }, { 1, 1 } },
			life = { 1.3, 2 },
			speed = { 0.6, 2.2 },
			spread = 120,
			accel = Vector3.new(0, -1.6, 0),
			rot = { 0, 360 },
			light = 0,
			lit = 0.2,
		})
	end

	local function fire(e: ParticleEmitter?, n: number)
		if e then
			e:Emit(math.max(1, math.floor(n * Emit.share() + 0.5)))
		end
	end

	local function move(at: Vector3)
		if holder then
			holder.Position = at
		end
	end

	local function setFade(letter: Letter, transparency: number)
		for _, l in ipairs(letter.labels) do
			l.TextTransparency = transparency
		end
	end

	local function crumble(letter: Letter)
		if letter.done then
			return
		end
		letter.done = true
		move(letter.at)
		fire(flakes, 6)
		local gui = letter.gui
		table.insert(
			jobs,
			Clock.tween(0.28, Ease.inQuad, function(u: number)
				if gui.Parent then
					setFade(letter, u)
					if not still then
						local grow = size * (1 + 0.1 * u)
						gui.Size = UDim2.fromScale(grow, grow)
					end
				end
			end, function()
				gui:Destroy()
				local at = table.find(letters, letter)
				if at then
					table.remove(letters, at)
				end
			end)
		)
	end

	local function land(k: number)
		local camera = workspace.CurrentCamera
		if not camera or not root.Parent then
			return
		end
		local slot = SLOTS[(k % #SLOTS) + 1]
		local cf = camera.CFrame
		local offset = cf.RightVector * slot[1] + cf.UpVector * slot[2] - cf.LookVector * slot[3]
		local at = root.Position + offset
		local gui = Instance.new("BillboardGui")
		gui.Name = "EmoteSign"
		gui.Adornee = root
		gui.AlwaysOnTop = false
		gui.LightInfluence = 0
		gui.MaxDistance = 80
		gui.StudsOffsetWorldSpace = offset
		gui.Size = UDim2.fromScale(size, size)
		gui:SetAttribute("DGEmote", true)
		local face = Instance.new("Frame")
		face.BackgroundTransparency = 1
		face.Size = UDim2.fromScale(1, 1)
		face.Rotation = slot[4]
		face.Parent = gui
		local labels: { TextLabel } = {}
		for _, d in ipairs(OUTLINE) do
			table.insert(labels, label(face, text, outline, d[1] * 0.06, d[2] * 0.06))
		end
		table.insert(labels, label(face, text, fill, 0, 0))
		local letter: Letter = {
			gui = gui,
			labels = labels,
			at = at,
			lean = slot[4],
			crumbleAt = Clock.now() + hold,
			done = false,
		}
		table.insert(letters, letter)
		gui.Parent = root
		-- (the slam: from 1.9 times its size and clear to its size and solid in 0.1 s; with Reduce motion a soft fade in)
		if still then
			table.insert(
				jobs,
				Clock.tween(0.18, Ease.outQuad, function(u: number)
					setFade(letter, 1 - u)
				end)
			)
		else
			table.insert(
				jobs,
				Clock.tween(0.1, Ease.outQuint, function(u: number)
					local s = size * (1.9 - 0.9 * u)
					gui.Size = UDim2.fromScale(s, s)
					setFade(letter, math.max(0, 1 - u * 3))
				end)
			)
			-- (it shudders where it hit, for the first third of a second)
			local random = Random.new(k * 7 + 3)
			local began = Clock.now()
			table.insert(
				jobs,
				Clock.every(function(_, now)
					local t = now - began
					if letter.done or not gui.Parent then
						return false
					end
					if t > 0.34 then
						gui.StudsOffsetWorldSpace = offset
						return false
					end
					local amount = 0.09 * (1 - t / 0.34)
					gui.StudsOffsetWorldSpace = offset
						+ Vector3.new(random:NextNumber(-amount, amount), random:NextNumber(-amount, amount), 0)
					return true
				end)
			)
		end
		-- (the thud: the star and ring flash a little behind the letter so it stays in front of them, sparks fly)
		if particles then
			move(at + cf.LookVector * 0.5)
			fire(star, 1)
			fire(ring, 1)
			fire(sparks, 6)
		end
		if o.own == true and not still then
			Screen.punch(-1.1, 0.14)
		end
	end

	local began = Clock.now()
	local first = o.first or 0.6
	local k = 0
	local stopLoop = Clock.every(function(_, now)
		if gone then
			return false
		end
		-- (ending quickly: whatever is up goes out within a quarter of a second of stop)
		for _, letter in ipairs(letters) do
			if not letter.done and now >= letter.crumbleAt then
				crumble(letter)
			end
		end
		if not going then
			local any = false
			for _, letter in ipairs(letters) do
				any = any or not letter.done
			end
			return any
		end
		while true do
			local due = began + first + (k // 3) * CYCLE + (k % 3) * STEP
			if now < due then
				break
			end
			land(k)
			k += 1
		end
		return true
	end)

	local function wrapUp()
		if holder then
			local point = holder
			Clock.after(2.6, function()
				point:Destroy()
			end)
		end
	end

	return {
		stop = function()
			if not going then
				return
			end
			going = false
			local now = Clock.now()
			for _, letter in ipairs(letters) do
				letter.crumbleAt = math.min(letter.crumbleAt, now + 0.25)
			end
			wrapUp()
		end,
		destroy = function()
			if gone then
				return
			end
			gone = true
			going = false
			stopLoop()
			for _, cancel in ipairs(jobs) do
				cancel()
			end
			for _, letter in ipairs(letters) do
				letter.done = true
				letter.gui:Destroy()
			end
			if holder then
				holder:Destroy()
			end
		end,
	}
end

return Signs
