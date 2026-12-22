--!strict
-- Menacing Pose 6 (plan 02): Kira, the hand beside the face, Killer Queen. A coin flips up by the raised hand, a thumb clicks
-- (a small カチッ), and it bursts into a small soft explosion. Over and over, once every two seconds: the quiet man's habit.
--
--   gather   the coin's flight: it springs off the fingers, turning over and over, and hangs at the top; a glint crosses it
--   hit      the click: カチッ beside the hand, and the coin is a small ball of amber fire with a white heart, a ring, sparks
--   body     the fire rolls open and thins (the sheet's own erosion)
--   break-up a puff of dark smoke climbs where it was
--   residue  a few sparks drifting down
--
-- One coin (two discs), four emitters on one held point, a flash of light on each click. Reduce motion: the
-- coin rises without turning, no click flash, the fire alone and dimmer. Low graphics (`particles = false`): the coin and the
-- word, no fire.

local Clock = require(script.Parent.Parent.Clock)
local Ease = require(script.Parent.Parent.Ease)
local Emit = require(script.Parent.Parent.Emit)
local Light = require(script.Parent.Parent.Light)
local Palette = require(script.Parent.Parent.Palette)
local C = require(script.Parent.Common)

local Coin = {}

export type Options = {
	ramp: Palette.Ramp?,
	particles: boolean?, -- the fire, smoke, sparks and light (on)
	first: number?, -- seconds to the first flip (0.3)
}

export type Handle = { stop: () -> (), destroy: () -> () }

local PERIOD = 2 -- seconds from one flip to the next
local FLIGHT = 0.75 -- seconds in the air before the click
local RISE = 2.0 -- studs above the fingers at the top

function Coin.coin(character: Model, root: BasePart, options: Options?): Handle
	local o = options or {}
	local ramp = C.ramp(o)
	local hot, shade = C.hotter(ramp), C.shadow(ramp)
	local still = C.still()
	local particles = o.particles ~= false
	local first = o.first or 0.3
	local arm = character:FindFirstChild("Left Arm")
	local gone = false
	local going = true

	local function fingers(): Vector3
		if arm and arm:IsA("BasePart") and arm.Parent then
			return arm.Position - arm.CFrame.UpVector * 1.15
		end
		return root.Position + Vector3.new(0, 1.5, 0)
	end

	-- (a Cylinder part's round faces are on its X axis: two thin discs, the face a shade paler than the rim)
	local rim = C.part({
		name = "DGCoin",
		shape = Enum.PartType.Cylinder,
		size = Vector3.new(0.1, 0.62, 0.62),
		cframe = root.CFrame,
		colour = ramp[2],
		transparency = 1,
		material = Enum.Material.Metal,
	})
	local face = C.part({
		name = "DGCoinFace",
		shape = Enum.PartType.Cylinder,
		size = Vector3.new(0.13, 0.42, 0.42),
		cframe = root.CFrame,
		colour = ramp[1],
		transparency = 1,
	})

	local holder: Part? = nil
	local fire: ParticleEmitter? = nil
	local heart: ParticleEmitter? = nil
	local sparks: ParticleEmitter? = nil
	local smoke: ParticleEmitter? = nil
	if particles then
		local point = Emit.point(root.Position)
		holder = point
		fire = Emit.make(point, {
			name = "DGCoinFire",
			tex = "VfxFireBurst",
			ramp = ramp,
			size = C.size("VfxFireBurst", 3.2, { { 0, 1.4 }, { 0.2, 3.2 }, { 1, 3.8 } }),
			alpha = { { 0, 1 }, { 0.04, 0.05 }, { 0.6, 0.2 }, { 1, 1 } },
			life = 2.1,
			rot = { 0, 360 },
			bright = if still then 0.8 else 1.1,
			z = 1,
		})
		smoke = Emit.make(point, {
			name = "DGCoinSmoke",
			tex = "VfxSmokePuff",
			ramp = shade,
			size = C.size("VfxSmokePuff", 2.4, { { 0, 1 }, { 1, 2.8 } }),
			alpha = { { 0, 1 }, { 0.25, 0.5 }, { 0.7, 0.7 }, { 1, 1 } },
			life = 2.1,
			accel = Vector3.new(0, 1.6, 0),
			drag = 1,
			light = 0,
			lit = 0.2,
			z = -1,
		})
		if not still then
			heart = Emit.make(point, {
				name = "DGCoinHeart",
				tex = "VfxImpactC",
				ramp = hot,
				size = C.size("VfxImpactC", 2.4, { { 0, 1 }, { 0.2, 2.4 }, { 1, 2.6 } }),
				alpha = { { 0, 0 }, { 0.5, 0.15 }, { 1, 1 } },
				life = 0.55,
				rot = { 0, 360 },
				bright = 2.2,
				z = 2,
			})
			sparks = Emit.make(point, {
				name = "DGCoinSparks",
				tex = "VfxSparks",
				ramp = hot,
				size = { { 0, 0.45 }, { 1, 0.08 } },
				alpha = { { 0, 1 }, { 0.08, 0 }, { 0.7, 0.25 }, { 1, 1 } },
				life = { 0.4, 0.9 },
				speed = { 7, 16 },
				drag = 2.5,
				accel = Vector3.new(0, -18, 0),
				spread = 180,
				face = "along",
				bright = 1.6,
			})
		end
	end

	local function fireOne(e: ParticleEmitter?, n: number)
		if e then
			e:Emit(math.max(1, math.floor(n * Emit.share() + 0.5)))
		end
	end

	local function word(at: Vector3)
		local gui = Instance.new("BillboardGui")
		gui.Name = "EmoteSign"
		gui.Adornee = root
		gui.LightInfluence = 0
		gui.MaxDistance = 80
		gui.StudsOffsetWorldSpace = at - root.Position + Vector3.new(0, 0.9, 0)
		gui.Size = UDim2.fromScale(2.6, 1.2)
		gui:SetAttribute("DGEmote", true)
		local label = Instance.new("TextLabel")
		label.BackgroundTransparency = 1
		label.Size = UDim2.fromScale(1, 1)
		label.Text = "カチッ"
		label.TextScaled = true
		label.FontFace = Font.fromEnum(Enum.Font.GothamBlack)
		label.TextColor3 = ramp[1]
		label.TextStrokeColor3 = shade[1]
		label.TextStrokeTransparency = 0
		label.Rotation = -9
		label:SetAttribute("KeepFont", true)
		label.Parent = gui
		gui.Parent = root
		Clock.tween(0.8, Ease.inCubic, function(u)
			if label.Parent then
				label.TextTransparency = u
				label.TextStrokeTransparency = u
			end
		end, function()
			gui:Destroy()
		end)
	end

	local function click(at: Vector3)
		rim.Transparency = 1
		face.Transparency = 1
		word(at)
		if holder then
			holder.Position = at
			fireOne(fire, 1)
			fireOne(heart, 1)
			fireOne(sparks, 12)
			fireOne(smoke, 1)
		end
		if particles and not still then
			Light.flash(at, ramp[2], 12, 3, 0.45)
		end
	end

	local began = Clock.now()
	local clicks = 0
	local stopLoop = Clock.every(function(_, now)
		if gone then
			return false
		end
		if not going then
			return false
		end
		local t = now - began - first
		if t < 0 then
			return true
		end
		local n = math.floor(t / PERIOD)
		local age = t - n * PERIOD
		local from = fingers()
		if age < FLIGHT then
			local u = age / FLIGHT
			local at = from + Vector3.new(0, RISE * Ease.outCubic(u), 0)
			local camera = workspace.CurrentCamera
			local toward = if camera then (camera.CFrame.Position - at).Unit else root.CFrame.LookVector
			local frame = CFrame.lookAt(at, at + toward)
				* CFrame.Angles(0, math.pi / 2, 0)
				* CFrame.Angles(0, 0, if still then 0 else u * math.pi * 7)
			rim.CFrame = frame
			face.CFrame = frame
			rim.Transparency = 0
			face.Transparency = 0
		elseif clicks <= n then
			clicks = n + 1
			click(from + Vector3.new(0, RISE, 0))
		end
		return true
	end)

	local function cleanup(after: number)
		rim:Destroy()
		face:Destroy()
		if holder then
			local point = holder
			Clock.after(after, function()
				point:Destroy()
			end)
		end
	end

	return {
		stop = function()
			if not going or gone then
				return
			end
			going = false
			stopLoop()
			cleanup(2.4)
		end,
		destroy = function()
			if gone then
				return
			end
			gone = true
			if going then
				going = false
				stopLoop()
				cleanup(0)
			elseif holder then
				holder:Destroy()
			end
		end,
	}
end

return Coin
