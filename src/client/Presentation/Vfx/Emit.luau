--!strict
-- The VFX kit's particles: emitters made from plain specs, a burst emitted once from a point (cleaned up after its
-- longest life), and an emitter held on a part or attachment (Emit.hold) until let go, when it stops making particles
-- and lets the last ones live out. Every emitter is unlit (its own light) unless the spec says otherwise, and is
-- watched by the kit's clock (held still with it for pictures).
--
-- A spec (all optional but tex):
--   tex     texture name (Vfx/Tex), grid = 8 | {x, y} for a flipbook, fps, mode = "Loop" | "OneShot" | "PingPong" |
--           "Random", blend (blend flipbook frames), startRandom, variants (true: one random cell, held; the 2x2 and 4x4
--           random sheets do it unasked). The new sheets (Vfx/Sheets) need none of grid, fps and mode: a one-shot's rate
--           is set from the life so its last frame lands at the death
--   color   Color3 | ColorSequence | { {t, Color3}, ... };  ramp  { core, body, edge } (Vfx/Palette) in place of color:
--           white-hot at birth, the body through the middle, the edge at death
--   size    number | { {t, size, envelope?}, ... };  alpha  { {t, transparency}, ... } (0 = solid)
--   life    {min, max} | number;  speed {min, max} | number;  spread  number | {x, y};  dir  Enum.NormalId
--   accel   Vector3;  drag  number;  rot {min, max};  spin {min, max};  squash { {t, v}, ... } | number
--   light   LightEmission (1 adds as light);  lit  LightInfluence (0 unlit);  bright  Brightness;  z  ZOffset
--   face    "camera" | "up" (camera, world up) | "along" (velocity parallel) | "flat" (velocity perpendicular)
--   locked  LockedToPart;  rate;  inherit  VelocityInheritance;  shape  Enum.ParticleEmitterShape, shapeStyle,
--   shapeInOut, shapePartial;  timeScale;  wind (WindAffectsDrag)
--   foot    studs up off the floor a burst's picture is held (Emit.FOOT of its size for a sheet that stands ON the floor:
--           without it the floor cuts the picture through its middle in a straight line)

local ContentProvider = game:GetService("ContentProvider")

local Tex = require(script.Parent.Tex)
local Clock = require(script.Parent.Clock)
local Sheets = require(script.Parent.Sheets)
local Palette = require(script.Parent.Palette)
local Probe = require(script.Parent.Probe)
local Device = require(script.Parent.Parent.Parent.UI.Core.Device)
local Governor = require(script.Parent.Parent.Parent.World.Governor)

local Emit = {}

export type Spec = { [string]: any }

local function numberSeq(value: any, default: number): NumberSequence
	if value == nil then
		return NumberSequence.new(default)
	elseif type(value) == "number" then
		return NumberSequence.new(value)
	elseif typeof(value) == "NumberSequence" then
		return value
	end
	local keys = {}
	for _, p in ipairs(value) do
		table.insert(keys, NumberSequenceKeypoint.new(p[1], p[2], p[3] or 0))
	end
	-- (a sequence must start at 0 and end at 1)
	if keys[1].Time > 0 then
		table.insert(keys, 1, NumberSequenceKeypoint.new(0, keys[1].Value, keys[1].Envelope))
	end
	if keys[#keys].Time < 1 then
		table.insert(keys, NumberSequenceKeypoint.new(1, keys[#keys].Value, keys[#keys].Envelope))
	end
	return NumberSequence.new(keys)
end

local function colorSeq(value: any): ColorSequence
	if value == nil then
		return ColorSequence.new(Color3.new(1, 1, 1))
	elseif typeof(value) == "Color3" then
		return ColorSequence.new(value)
	elseif typeof(value) == "ColorSequence" then
		return value
	end
	local keys = {}
	for _, p in ipairs(value) do
		table.insert(keys, ColorSequenceKeypoint.new(p[1], p[2]))
	end
	if keys[1].Time > 0 then
		table.insert(keys, 1, ColorSequenceKeypoint.new(0, keys[1].Value))
	end
	if keys[#keys].Time < 1 then
		table.insert(keys, ColorSequenceKeypoint.new(1, keys[#keys].Value))
	end
	return ColorSequence.new(keys)
end

local function range(value: any, default: number): NumberRange
	if value == nil then
		return NumberRange.new(default)
	elseif type(value) == "number" then
		return NumberRange.new(value)
	end
	return NumberRange.new(value[1], value[2] or value[1])
end

local FACES = {
	camera = Enum.ParticleOrientation.FacingCamera,
	up = Enum.ParticleOrientation.FacingCameraWorldUp,
	along = Enum.ParticleOrientation.VelocityParallel,
	flat = Enum.ParticleOrientation.VelocityPerpendicular,
}

-- The longest a particle of this spec lives (seconds).
function Emit.longest(spec: Spec): number
	local life = spec.life
	if life == nil then
		return 1
	elseif type(life) == "number" then
		return life
	end
	return life[2] or life[1]
end

-- A new emitter on `parent` from the spec (Rate 0 unless the spec gives one).
function Emit.make(parent: Instance, spec: Spec): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Name = spec.name or "DGVfx"
	e.Texture = Tex.id(spec.tex or "VfxGlow")
	e.Color = if spec.ramp ~= nil then Palette.sequence(spec.ramp) else colorSeq(spec.color)
	e.Size = numberSeq(spec.size, 1)
	e.Transparency = numberSeq(spec.alpha, 0)
	e.Lifetime = range(spec.life, 1)
	e.Speed = range(spec.speed, 0)
	local spread = spec.spread or 0
	e.SpreadAngle = if type(spread) == "number" then Vector2.new(spread, spread) else Vector2.new(spread[1], spread[2])
	e.EmissionDirection = spec.dir or Enum.NormalId.Top
	e.Acceleration = spec.accel or Vector3.zero
	e.Drag = spec.drag or 0
	e.Rotation = range(spec.rot, 0)
	e.RotSpeed = range(spec.spin, 0)
	if spec.squash ~= nil then
		e.Squash = numberSeq(spec.squash, 0)
	end
	e.LightEmission = spec.light or 1
	e.LightInfluence = spec.lit or 0
	e.Brightness = spec.bright or 1
	e.ZOffset = spec.z or 0
	e.Orientation = FACES[spec.face or "camera"] or Enum.ParticleOrientation.FacingCamera
	e.LockedToPart = spec.locked == true
	e.Rate = (spec.rate or 0) * Emit.share()
	e.VelocityInheritance = spec.inherit or 0
	e.TimeScale = spec.timeScale or 1
	e.WindAffectsDrag = spec.wind == true
	if spec.shape then
		e.Shape = spec.shape
		e.ShapeStyle = spec.shapeStyle or Enum.ParticleEmitterShapeStyle.Volume
		e.ShapeInOut = spec.shapeInOut or Enum.ParticleEmitterShapeInOut.Outward
		e.ShapePartial = spec.shapePartial or 1
	end
	-- (a flipbook sheet always plays as one: before 2026-11-12 an effect that forgot its grid drew the whole sheet,
	-- sixteen little clouds in rows, on every particle; the user's "dotted" dissolve in Dead by selection and Iron Man.
	-- Vfx/Sheets decides the grid, mode and rate: the new sheets by their declared mode once their picture is in the
	-- place, a look-alike old texture by its own grid until then)
	local name = spec.tex or ""
	local plan = Sheets.plan(spec, if Sheets.NEW[name] then Tex.real(name) else true, Tex.FALLBACK)
	if plan then
		local grid = plan.grid
		if type(grid) == "number" then
			e.FlipbookLayout = if grid == 2
				then Enum.ParticleFlipbookLayout.Grid2x2
				elseif grid == 4 then Enum.ParticleFlipbookLayout.Grid4x4
				else Enum.ParticleFlipbookLayout.Grid8x8
		else
			e.FlipbookLayout = Enum.ParticleFlipbookLayout.Custom
			e.FlipbookSizeX = grid[1]
			e.FlipbookSizeY = grid[2]
		end
		e.FlipbookMode = (Enum.ParticleFlipbookMode :: any)[plan.mode]
		e.FlipbookFramerate = range(plan.fps, 30)
		e.FlipbookStartRandom = plan.startRandom
		e.FlipbookBlendFrames = plan.blend
	end
	e.Parent = parent
	Clock.watch(e)
	if Probe.on then
		Probe.emit(e, spec)
	end
	return e
end

-- The folder every loose effect part lives in (in the camera: this client's only, never replicated, never hit).
function Emit.folder(): Instance
	local camera = workspace.CurrentCamera
	local folder = camera:FindFirstChild("DGVfx")
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = "DGVfx"
		folder.Parent = camera
	end
	return folder :: Instance
end

-- An unseen anchored point to emit from (cleaned up by whoever made it).
function Emit.point(at: CFrame | Vector3, size: Vector3?): Part
	local p = Instance.new("Part")
	p.Name = "DGVfxPoint"
	p.Size = size or Vector3.new(0.05, 0.05, 0.05)
	p.CFrame = if typeof(at) == "CFrame" then at else CFrame.new(at)
	p.Transparency = 1
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Parent = Emit.folder()
	return p
end

-- Emits `count` particles of the spec once from `at` (its up the emitters' Top), and cleans up after the last dies.
-- With several specs, each with its own count: Emit.burst(at, { {spec, count}, ... }).
-- The share of the particles asked for that are made: all on a computer, fewer on a phone or tablet, fewer still
-- in Low quality mode or once the governor has cut effects (2026-11-11: most players come from phones). Every
-- effect's rate and burst passes through it, the scene deaths' too.
-- (2026-11-15, the user: "fix the lag esp during cutscenes": the governor waits six slow seconds before a cut and a
-- cutscene is over in ten, so the kit keeps its own quick watch on the frame rate too: running under 40 frames a
-- second for about a second, every new burst and emitter makes fewer particles; under 26, fewer still. It eases back as
-- the frames come back.)
local pace = 60
game:GetService("RunService").Heartbeat:Connect(function(dt)
	if dt > 0 and dt < 1 then
		pace += (1 / dt - pace) * math.min(1, dt * 1.2)
	end
end)

local function pressure(): number
	return if pace < 26 then 0.45 elseif pace < 40 then 0.7 else 1
end

function Emit.share(): number
	if Governor.low("emoteFx") then
		return 0.4 * pressure()
	end
	return (if Device.touch() then 0.6 else 1) * pressure()
end

function Emit.burst(at: CFrame | Vector3, spec: Spec | { any }, count: number?, size: Vector3?): Part
	local holder = Emit.point(at, size)
	local list = if (spec :: any).tex ~= nil or (spec :: any)[1] == nil
		then { { spec, count or 1 } }
		else spec :: { any }
	local longest = 0
	for _, entry in ipairs(list) do
		local s, n = entry[1], entry[2]
		local from: Instance = holder
		if s.foot then
			local lifted = Instance.new("Attachment")
			lifted.Position = Vector3.new(0, s.foot, 0)
			lifted.Parent = holder
			from = lifted
		end
		local e = Emit.make(from, s)
		local made = math.max(1, math.floor(n * Emit.share() + 0.5))
		e:Emit(made)
		if Probe.on then
			Probe.burst(e, n, made)
		end
		longest = math.max(longest, Emit.longest(s))
	end
	Clock.after(longest + 0.25, function()
		holder:Destroy()
	end)
	return holder
end

-- How far above its floor the middle of VfxDustRoll is held, as a share of its size: the dust stands on row 0.88 of its cell, and
-- Roblox draws a particle TWICE its Size across (measured 2026-12-25), so 0.38 of the picture is 0.76 of the size.
-- Throw such a picture level (no spread): tilted down, the floor cuts it again.
Emit.FOOT = 0.76

-- The sheets a match's own effects play (the deaths, the blows, the dive), drawn ahead of time by Emit.warm.
Emit.MATCH = {
	"VfxSmokePuff",
	"VfxDustRoll",
	"VfxImpactA",
	"VfxImpactB",
	"VfxImpactC",
	"VfxShock",
	"VfxShards",
	"VfxSmoke",
	"VfxDust",
	"VfxCrackA",
	"VfxMist",
	"VfxGlint",
	"VfxSparks",
	"VfxAshFlakes",
}

-- Makes sheets sharp before they are needed. A sheet's sharp picture only loads once it has been drawn: until then every puff
-- is a flat square for up to half a second. So each is fetched, then drawn all but unseen in front of the camera.
function Emit.warm(names: { string }, rounds: number?)
	local ids: { any } = {}
	for _, name in ipairs(names) do
		table.insert(ids, Tex.id(name))
	end
	task.spawn(function()
		pcall(ContentProvider.PreloadAsync, ContentProvider, ids)
		for _ = 1, rounds or 3 do
			for i, name in ipairs(names) do
				Emit.burst(workspace.CurrentCamera.CFrame * CFrame.new(0, 0, -12), {
					{ { tex = name, size = 9, alpha = 0.995, life = 1, light = 0, locked = true }, 1 },
				})
				if i % 3 == 0 then
					task.wait()
				end
			end
			task.wait(1)
		end
	end)
end

-- An emitter held on `parent` (a part or an attachment), making particles at its rate until the returned stop is
-- called; then it makes no more and goes once the last has lived out.
function Emit.hold(parent: Instance, spec: Spec): (ParticleEmitter, () -> ())
	local e = Emit.make(parent, spec)
	local stopped = false
	return e,
		function()
			if stopped then
				return
			end
			stopped = true
			e.Enabled = false
			Clock.after(Emit.longest(spec) + 0.25, function()
				e:Destroy()
			end)
		end
end

return Emit
