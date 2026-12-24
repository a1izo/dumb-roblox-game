--!strict
-- Two of the win cutscenes' "fx" act kinds (Presentation/WinCinema's FX table calls these; the others are drawn there). Each
-- takes what the act already gives (the frame `at`, the cut's `color`, `scale`, the event's own numbers). A win cut is a
-- shop effect, so it wears the cut's own colour at full strength: white-hot at the core, the colour as the body, a darker
-- shade of it at the edge (Palette.shop), never a grey.
--
--   sparks   hot streaks flung out of a point, a star at the point
--   dust     dust rolled out along the floor both ways from a point (the roll the impact leaves)
--
-- The dust lands at once (a small lead of 0.06 s), because the cut's beat is the event's time.

local Emit = require(script.Parent.Parent.Emit)
local Palette = require(script.Parent.Parent.Palette)
local C = require(script.Parent.Common)
local Smoke = require(script.Parent.Smoke)

local Win = {}

local WHITE = Color3.new(1, 1, 1)
local BLACK = Color3.new(0, 0, 0)

-- A cut's colour as a full-colour ramp.
function Win.ramp(color: Color3): Palette.Ramp
	return Palette.shop(color)
end

-- A matter ramp (dust, ash): the colour lit at birth, the colour, then a darker shade of it (no white-hot core: matter is laid over).
local function matter(color: Color3): Palette.Ramp
	return { color:Lerp(WHITE, 0.3), color, color:Lerp(BLACK, 0.55) }
end

-- Hot sparks flung out of `at`, falling, a star where they left.
function Win.sparks(at: CFrame, event: { [string]: any }, color: Color3, s: number)
	local ramp = Win.ramp(color)
	Emit.burst(at, {
		{
			{
				tex = "VfxSparks",
				ramp = C.hotter(ramp),
				size = { { 0, 0.6 * s }, { 1, 0.1 * s } },
				alpha = { { 0, 1 }, { 0.08, 0 }, { 0.7, 0.2 }, { 1, 1 } },
				life = { 0.25, 0.7 },
				speed = { 12 * s, 28 * s },
				drag = 3,
				accel = Vector3.new(0, -42, 0),
				spread = event.spread or 75,
				face = "along",
				bright = 1.6,
				z = 1,
			},
			math.min(event.count or 22, 22),
		},
		{
			{
				tex = "VfxGlint",
				ramp = C.hotter(ramp),
				size = C.size("VfxGlint", 2.2 * s, { { 0, 0 }, { 0.3, 2.2 * s }, { 1, 0 } }),
				alpha = { { 0, 0 }, { 0.5, 0.1 }, { 1, 1 } },
				life = 0.55,
				rot = { -14, 14 },
				bright = 2.2,
				z = 2,
			},
			1,
		},
	})
end

-- Dust rolled out along the floor both ways from `at` (the floor frame's look and the opposite).
function Win.dust(at: CFrame, _event: { [string]: any }, color: Color3, s: number)
	local ramp = matter(color)
	Smoke.dustKick(at, { ramp = ramp, scale = 0.6 * s, dir = at.LookVector, lead = 0.06 })
	Smoke.dustKick(at, { ramp = ramp, scale = 0.6 * s, dir = -at.LookVector, lead = 0.06 })
end

return Win
