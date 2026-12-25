--!strict
-- The pin win's explosion (WinCuts.pin and pinBureau, WinCinema's "blast"): a garden going up in one breath. The old one was a
-- heap of plain glowing balls over fire that added itself up to white; this one is built of rolling billows that hide one another,
-- so it has an inside and an outside. It stands about 20 studs wide and high (scale 1.25) and keeps clear of the camera.
--
--   flash      a star and a white heart, gone in a fifth of a second: the only white in it
--   fire       billows thrown open from the point, each white-hot, then yellow, orange, dark red and at last soot
--   cloud      the hot middle climbing after them and rolling over at the top
--   roil       low fire that keeps boiling at the foot until the garden's own fires have caught
--   soot       black smoke that breaks out between the billows and eats them
--   ground     a ring, and dust and low fire racing out along the grass
--   streamers  burning pieces thrown in arcs, each drawing a line of fire and smoke behind it
--   bits       stone, sparks, and the petals torn off the trees
--
-- Matter hides (little `light`), only the flash and the sparks add. It is over in about 3 seconds.
--
-- Blast.warm() goes first, seconds ahead: a sheet's sharp picture only loads once it has been drawn, and until then every billow
-- is one flat square of colour (seen 2026-12-25).

local ContentProvider = game:GetService("ContentProvider")

local Motion = require(script.Parent.Parent.Parent.Parent.UI.Core.Motion)
local Clock = require(script.Parent.Parent.Clock)
local Emit = require(script.Parent.Parent.Emit)
local Tex = require(script.Parent.Parent.Tex)
local C = require(script.Parent.Common)
local Win = require(script.Parent.Win)

local Blast = {}

export type Options = {
	scale: number?,
	petals: Color3?, -- the trees' own colour
	floor: number?, -- how far under `at` the ground is
}

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

local ORANGE = rgb(255, 122, 26)
local HOT = { rgb(255, 250, 222), rgb(255, 206, 110), ORANGE }

-- What a billow of fire goes through; `slow` keeps the hot colours longer (1 is quick, 2 the middle, which cools last). It ends a
-- dull red-brown, not black: the fire under it still lights it.
local function cooling(slow: number): { { any } }
	return {
		{ 0, rgb(255, 224, 160) },
		{ 0.08 * slow, rgb(255, 146, 46) },
		{ 0.2 * slow, rgb(255, 104, 20) },
		{ 0.35 * slow, rgb(228, 78, 14) },
		{ 0.46 * slow, rgb(140, 40, 13) },
		{ 0.57 * slow, rgb(64, 28, 19) },
		{ 1, rgb(30, 20, 18) },
	}
end

local SOOT = { { 0, rgb(96, 42, 20) }, { 0.2, rgb(46, 27, 21) }, { 1, rgb(24, 18, 18) } }

local SHEETS = {
	"VfxSmokePuff",
	"VfxFireBurst",
	"VfxSmokePlume",
	"VfxFire",
	"VfxImpactA",
	"VfxShock",
	"VfxSparks",
	"VfxShards",
	"VfxAshFlakes",
	"VfxGlow",
}

-- Loads the pictures ahead of the blast: fetched, then each drawn all but unseen in front of the camera so its sharp one comes in.
function Blast.warm()
	local ids: { any } = {}
	for _, name in ipairs(SHEETS) do
		table.insert(ids, Tex.id(name))
	end
	task.spawn(function()
		pcall(ContentProvider.PreloadAsync, ContentProvider, ids)
		for _ = 1, 3 do
			local camera = workspace.CurrentCamera
			for _, name in ipairs(SHEETS) do
				Emit.burst(camera.CFrame * CFrame.new(0, 0, -12), {
					{ { tex = name, size = 9, alpha = 0.995, life = 1, light = 0, locked = true }, 1 },
				})
			end
			task.wait(1)
		end
	end)
end

-- A burning piece thrown from `from` at `velocity`, falling, its fire and smoke left hanging along its path.
local function streamer(from: Vector3, velocity: Vector3, s: number, seconds: number): () -> ()
	local holder = Emit.point(from)
	local trail = Emit.make(holder, {
		tex = "VfxGlow",
		ramp = { rgb(255, 226, 150), ORANGE, rgb(120, 24, 6) },
		size = { { 0, 1.1 * s }, { 0.3, 0.7 * s }, { 1, 0.1 * s } },
		alpha = { { 0, 0 }, { 0.6, 0.3 }, { 1, 1 } },
		life = { 0.22, 0.42 },
		speed = { 0, 1 },
		spread = 180,
		light = 0.8,
		bright = 2,
		rate = 64,
		z = 0.9,
	})
	local smoke = Emit.make(holder, {
		tex = "VfxSmokePlume",
		color = { { 0, rgb(150, 62, 26) }, { 0.2, rgb(74, 42, 32) }, { 1, rgb(28, 22, 22) } },
		size = { { 0, 0.5 * s }, { 1, 2.2 * s, 0.4 * s } },
		alpha = { { 0, 1 }, { 0.12, 0.45 }, { 0.6, 0.7 }, { 1, 1 } },
		life = { 0.7, 1.1 },
		speed = { 0, 1 },
		spread = 180,
		accel = Vector3.new(0, 2, 0),
		rot = { 0, 360 },
		light = 0,
		lit = 0.2,
		rate = 22,
		z = 0.4,
	})
	local age, at, v = 0, from, velocity
	local cancel = Clock.every(function(dt)
		age += dt
		v += Vector3.new(0, -46, 0) * dt
		v *= 1 - math.min(1, 0.55 * dt)
		at += v * dt
		holder.CFrame = CFrame.new(at)
		if age >= seconds then
			trail.Enabled = false
			smoke.Enabled = false
			return false
		end
		return nil
	end)
	Clock.after(seconds + 1.2, function()
		holder:Destroy()
	end)
	return function()
		cancel()
		holder:Destroy()
	end
end

-- The explosion at `at` (upright). Returns a cancel that takes away whatever is still flying.
function Blast.play(at: CFrame, options: Options?): () -> ()
	local o: Options = options or {}
	local s = o.scale or 1
	local pos = at.Position
	local ground = CFrame.new(pos - Vector3.new(0, o.floor or 0, 0))
	local random = Random.new(23)
	local cancels: { () -> () } = {}
	local live = true
	local still = C.still() -- (Reduce motion: no white star, nothing turning)
	local function later(seconds: number, fn: () -> ())
		Clock.after(seconds, function()
			if live then
				fn()
			end
		end)
	end
	local function burst(where: CFrame, layers: { any }, size: Vector3?)
		local holder = Emit.burst(where, layers, nil, size)
		table.insert(cancels, function()
			holder:Destroy()
		end)
	end

	-- the flash
	if not still and not Motion.flashesOff() then
		burst(at, {
			{
				{
					tex = "VfxImpactA",
					ramp = HOT,
					size = C.size("VfxImpactA", 17 * s, { { 0, 6 * s }, { 0.12, 17 * s }, { 0.4, 0 }, { 1, 0 } }),
					alpha = { { 0, 0.1 }, { 0.2, 0.3 }, { 0.4, 1 }, { 1, 1 } },
					life = 0.55,
					bright = 3,
					z = 5,
				},
				1,
			},
			{
				{
					tex = "VfxGlow",
					color = { { 0, rgb(255, 250, 230) }, { 1, rgb(255, 150, 50) } },
					size = { { 0, 8 * s }, { 0.35, 24 * s }, { 1, 30 * s } },
					alpha = { { 0, 0.1 }, { 0.3, 0.3 }, { 1, 1 } },
					life = 0.24,
					bright = 2.4,
					z = 4,
				},
				1,
			},
		})
	end
	burst(at, {
		{
			{
				-- (the heat in its heart: the billows glow through it for the first second)
				tex = "VfxGlow",
				color = { { 0, rgb(255, 214, 130) }, { 0.3, rgb(255, 136, 40) }, { 1, rgb(190, 44, 8) } },
				size = { { 0, 9 * s }, { 0.25, 19 * s }, { 1, 24 * s } },
				alpha = { { 0, 0.2 }, { 0.3, 0.42 }, { 1, 1 } },
				life = 1.25,
				speed = 5 * s,
				bright = 1.5,
				z = 3,
			},
			1,
		},
	})
	-- the fire, thrown open: three throws that cool at their own pace, so hot and cold lie side by side
	local function billows(slow: number, size: number, count: number, slowest: number, fastest: number, z: number)
		return {
			{
				tex = "VfxSmokePuff",
				color = cooling(slow),
				size = {
					{ 0, size * 0.4 * s },
					{ 0.1, size * 0.8 * s, size * 0.2 * s },
					{ 1, size * 1.25 * s, size * 0.25 * s },
				},
				alpha = { { 0, 0 }, { 0.62, 0.04 }, { 0.82, 0.45 }, { 1, 1 } },
				life = { 2.1, 2.6 },
				speed = { slowest * s, fastest * s },
				drag = 5,
				accel = Vector3.new(0, 6, 0),
				spread = 92,
				rot = { 0, 360 },
				spin = if still then nil else { -30, 30 },
				light = 0.1,
				bright = 2.3,
				z = z,
			},
			count,
		}
	end
	burst(at * CFrame.new(0, 0, 1.5 * s), {
		billows(0.8, 5, 18, 26, 44, 0),
		billows(1.15, 5.6, 14, 14, 32, 0.5),
		billows(1.55, 5.8, 10, 4, 18, 1),
		{
			{
				-- (the torn, burning heart in front of them)
				tex = "VfxFireBurst",
				color = {
					{ 0, rgb(255, 252, 230) },
					{ 0.2, rgb(255, 196, 84) },
					{ 0.5, ORANGE },
					{ 1, rgb(120, 24, 6) },
				},
				size = { { 0, 6 * s, 1 * s }, { 0.2, 10 * s, 2 * s }, { 1, 12 * s, 2 * s } },
				alpha = { { 0, 0 }, { 0.2, 0.25 }, { 0.5, 0.75 }, { 1, 1 } },
				life = { 1.1, 1.5 },
				speed = { 2 * s, 12 * s },
				drag = 4,
				spread = 80,
				rot = { 0, 360 },
				light = 0.6,
				bright = 1.4,
				z = 1.5,
			},
			3,
		},
	})
	-- the hot middle climbs, and rolls over at the top
	for step = 0, 2 do
		later(0.08 + step * 0.13, function()
			burst(at * CFrame.new(0, 2 * s, 1.5 * s), {
				{
					{
						tex = "VfxSmokePuff",
						color = cooling(1.65 - step * 0.2),
						size = { { 0, 2.6 * s }, { 0.2, 5 * s, 1 * s }, { 1, 8 * s, 1.5 * s } },
						alpha = { { 0, 0.1 }, { 0.05, 0 }, { 0.65, 0.05 }, { 0.85, 0.5 }, { 1, 1 } },
						life = { 2.2, 2.7 },
						speed = { (40 - step * 10) * s, (52 - step * 11) * s },
						drag = 3.4,
						accel = Vector3.new(0, 7, 0),
						spread = 20 + step * 5,
						rot = { 0, 360 },
						spin = if still then nil else { -40, 40 },
						light = 0.1,
						bright = 2.3,
						z = 0.8,
					},
					7,
				},
			}, Vector3.new(4, 1, 3) * s)
		end)
	end
	-- the foot goes on boiling until the garden's own fires have caught
	local foot = Emit.point(ground * CFrame.new(0, 1.2 * s, 4 * s), Vector3.new(15, 0.6, 4) * s)
	local roil = Emit.make(foot, {
		tex = "VfxSmokePuff",
		color = cooling(1.7),
		size = { { 0, 2 * s }, { 0.3, 3.6 * s, 0.8 * s }, { 1, 5.6 * s, 1 * s } },
		alpha = { { 0, 0.6 }, { 0.06, 0.05 }, { 0.35, 0.2 }, { 0.62, 1 }, { 1, 1 } },
		life = { 2.1, 2.4 },
		speed = { 4 * s, 9 * s },
		drag = 1.2,
		accel = Vector3.new(0, 5, 0),
		spread = 24,
		rot = { 0, 360 },
		spin = if still then nil else { -40, 40 },
		light = 0.2,
		bright = 1.4,
		z = 1.2,
		rate = 22,
	})
	local lick = Emit.make(foot, {
		tex = "VfxFire",
		ramp = { rgb(255, 214, 120), ORANGE, rgb(150, 30, 6) },
		size = { { 0, 2.5 * s }, { 0.3, 5 * s, 1.4 * s }, { 1, 2 * s } },
		alpha = { { 0, 1 }, { 0.15, 0.1 }, { 0.6, 0.35 }, { 1, 1 } },
		life = { 0.5, 0.8 },
		speed = { 5 * s, 10 * s },
		spread = 10,
		face = "up",
		light = 0.7,
		bright = 1.5,
		z = 1.6,
		rate = 24,
	})
	Clock.after(0.9, function()
		roil.Enabled = false
	end)
	Clock.after(1.5, function()
		lick.Enabled = false
	end)
	Clock.after(4.2, function()
		foot:Destroy()
	end)
	table.insert(cancels, function()
		foot:Destroy()
	end)
	-- the soot breaks out between them
	later(0.14, function()
		burst(at * CFrame.new(0, 4 * s, 2 * s), {
			{
				{
					tex = "VfxSmokePuff",
					color = SOOT,
					size = { { 0, 2 * s }, { 0.2, 4 * s, 1 * s }, { 1, 7 * s, 1.4 * s } },
					alpha = { { 0, 1 }, { 0.12, 0.25 }, { 0.6, 0.4 }, { 1, 1 } },
					life = { 2.2, 2.7 },
					speed = { 18 * s, 32 * s },
					drag = 4,
					accel = Vector3.new(0, 9, 0),
					spread = 90,
					rot = { 0, 360 },
					spin = if still then nil else { -20, 20 },
					light = 0,
					lit = 0.25,
					z = 0.6,
				},
				9,
			},
		})
	end)

	-- the ground: a ring, dust rolling out, low fire inside it
	Win.wave(ground * CFrame.new(0, 0.2, 0), { to = 24, from = 2, seconds = 0.8, bright = 1.8 }, ORANGE, s)
	burst(ground * CFrame.new(0, 1.2 * s, 0), {
		{
			{
				tex = "VfxSmokePuff",
				color = {
					{ 0, rgb(255, 170, 84) },
					{ 0.12, rgb(196, 112, 62) },
					{ 0.35, rgb(96, 66, 52) },
					{ 1, rgb(38, 30, 28) },
				},
				size = { { 0, 1.2 * s }, { 0.2, 2.4 * s, 0.6 * s }, { 1, 4.4 * s, 1 * s } },
				alpha = { { 0, 0.4 }, { 0.08, 0.3 }, { 0.3, 0.6 }, { 0.62, 1 }, { 1, 1 } },
				life = { 2.1, 2.5 },
				speed = { 38 * s, 50 * s },
				drag = 4.2,
				accel = Vector3.new(0, 1.6, 0),
				shape = Enum.ParticleEmitterShape.Cylinder,
				shapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
				rot = { 0, 360 },
				spin = if still then nil else { -50, 50 },
				light = 0.05,
				lit = 0.2,
				z = -0.4,
			},
			18,
		},
	}, Vector3.new(4, 0.4, 4) * s)

	-- burning pieces, thrown in arcs all round (none of them straight at the camera)
	local count = 6
	for k = 1, count do
		local a = (k - 1) / count * math.pi * 2 + random:NextNumber(-0.2, 0.2)
		local out = random:NextNumber(14, 26) * s
		local up = random:NextNumber(24, 38) * s
		table.insert(
			cancels,
			streamer(
				pos + Vector3.new(0, 1, 0),
				Vector3.new(math.cos(a) * out, up, math.sin(a) * out * 0.5),
				s * random:NextNumber(0.7, 1.15),
				random:NextNumber(0.9, 1.35)
			)
		)
	end
	burst(at, {
		{
			{
				tex = "VfxSparks",
				ramp = HOT,
				size = { { 0, 1.1 * s }, { 1, 0.1 * s } },
				life = { 0.5, 1.7 },
				speed = { 30 * s, 84 * s },
				drag = 2,
				accel = Vector3.new(0, -30, 0),
				spread = 100,
				face = "along",
				bright = 2.4,
				z = 2,
			},
			64,
		},
		{
			{
				tex = "VfxShards",
				color = { { 0, rgb(255, 150, 60) }, { 0.15, rgb(92, 60, 48) }, { 1, rgb(40, 32, 32) } },
				size = { { 0, 0.5 * s, 0.25 * s }, { 1, 0.4 * s, 0.2 * s } },
				alpha = { { 0, 0 }, { 0.85, 0 }, { 1, 1 } },
				life = { 0.9, 1.7 },
				speed = { 20 * s, 44 * s },
				drag = 1.6,
				accel = Vector3.new(0, -60, 0),
				spread = 78,
				rot = { 0, 360 },
				spin = if still then nil else { -420, 420 },
				light = 0,
				lit = 0.3,
				z = 1.2,
			},
			22,
		},
		{
			{
				tex = "VfxAshFlakes",
				color = o.petals or rgb(226, 96, 128),
				size = { { 0, 0.42 }, { 1, 0.3 } },
				alpha = { { 0, 0 }, { 0.8, 0.2 }, { 1, 1 } },
				life = { 2.5, 5 },
				speed = { 18, 58 },
				drag = 2.2,
				accel = Vector3.new(0, -2.4, 0),
				spread = 180,
				light = 0.2,
				lit = 0.8,
				rot = { 0, 360 },
				spin = if still then nil else { -160, 160 },
			},
			70,
		},
	})
	return function()
		live = false
		for _, cancel in ipairs(cancels) do
			cancel()
		end
	end
end

return Blast
