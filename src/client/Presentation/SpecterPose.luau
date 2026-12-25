-- The Deathsinger's (Ryuk's) head and the two things that hang off him, moved on their own (the owner, 2026-11-14:
-- "head turn, no import"). The model is eight rigid MeshParts with no joints (docs/handoff/ryuk-specter-findings-2026-11-14.md),
-- but four of them are not the body: the head (Specter_Face, Specter_Hair and the two eye glows), the mane
-- (Specter_Collar) and the gear (Specter_Gear: belt, skirt, chain). Each frame this turns the head about his neck, and
-- the hair, the mane and the gear hang off it and off the body on springs (2026-12-25): thrown by how he moves and
-- turns, swinging past and settling, the mane breathing while he stands. Nothing here changes the model or needs an
-- import. Client only; it does nothing to a model without those parts (the stand-in). His arms and legs are one piece
-- with his body: they cannot bend.
--
--   local pose = SpecterPose.new(model)               -- nil when the parts are not there
--   SpecterPose.apply(pose, pitch, yaw, roll)         -- degrees, every frame, before or after the model is moved
--
-- pitch + looks down, yaw + turns to his left, roll + tilts his head to his left. The turn is kept to what the neck
-- hides (checked on the exported model in Blender, 2026-11-14: no gap at the neck up to 25 degrees of yaw, 15 down and
-- 10 up of pitch, 10 of roll); more is cut off at those.
--
-- Moving the model afterwards (PivotTo) carries these parts with it, so the order within a frame does not matter: each
-- call sets the parts from the model's pivot as it is then, never from the last call.

local SpecterPose = {}

-- Where the pieces turn about, in the model's own frame (x right, y up, z back, the way it faces -z) as an offset from
-- the middle of the face piece, in studs at the size the model was made (read off the exported model: the face piece's
-- middle at (0.156, -0.889, 6.999) in Blender, the neck at (0, -0.70, 6.45), the shoulders at (0, -0.2, 6.0), the hips
-- at (0, 0.12, 3.9)); scaled by how big the face piece is now.
local FACE_DIAGONAL = 2.4776 -- the face piece's size, as made, corner to corner
local NECK = Vector3.new(0.156, -0.549, 0.189)
local SHOULDERS = Vector3.new(0.156, -0.999, 0.689)
local HIPS = Vector3.new(0.156, -3.099, 1.009)

local HEAD_PARTS = { "Specter_Face", "Specter_Glow", "Specter_Glow2" }
local HAIR_PARTS = { "Specter_Hair" }
local MANE_PARTS = { "Specter_Collar" }
local GEAR_PARTS = { "Specter_Gear" }

local PITCH_DOWN, PITCH_UP, YAW, ROLL = 15, 10, 25, 10 -- degrees

-- How each hanging piece swings. rate: how fast it swings back (a second). damp: under 1 it swings past and settles.
-- drag: degrees it is thrown for each stud a second he moves. whip: degrees for each degree a second he turns. most: the
-- most degrees it may leave its place (the gear holds the wrists' bracelets and the shoes: past 1.5 about the hips they
-- would leave the hands and the feet).
type Swing = { rate: number, damp: number, drag: number, whip: number, most: number }
local HAIR: Swing = { rate = 2.6, damp = 0.4, drag = 0.7, whip = 0.05, most = 3 }
local MANE: Swing = { rate = 1.5, damp = 0.32, drag = 2.6, whip = 0.12, most = 7 }
local GEAR: Swing = { rate = 1.1, damp = 0.35, drag = 0.7, whip = 0.03, most = 1.5 }
local STEP = 1 / 120 -- seconds a spring is worked out in
local JUMP = 4 -- studs in one frame: he was put somewhere else, not moved there

type Piece = { part: BasePart, rest: CFrame } -- (rest: where it sits in the model's frame)
type Spring = { at: Vector3, speed: Vector3 } -- (pitch, yaw and roll in degrees, and how fast they change)
export type Pose = {
	model: Model,
	flip: CFrame, -- the model's frame is its pivot's, turned half way round when it came in facing +z
	head: { Piece },
	hair: { Piece },
	mane: { Piece },
	gear: { Piece },
	neck: Vector3,
	shoulders: Vector3,
	hips: Vector3,
	middle: Vector3, -- of his head
	hairSpring: Spring,
	maneSpring: Spring,
	gearSpring: Spring,
	was: CFrame, -- where he stood, and how his head was turned, the frame before
	headWas: CFrame,
	age: number,
	last: number,
}

local function part(model: Model, name: string): BasePart?
	local found = model:FindFirstChild(name, true)
	return if found and found:IsA("BasePart") then found else nil
end

local function pieces(model: Model, names: { string }, frame: CFrame): { Piece }
	local list: { Piece } = {}
	for _, name in ipairs(names) do
		local found = part(model, name)
		if found then
			table.insert(list, { part = found, rest = frame:ToObjectSpace(found.CFrame) })
		end
	end
	return list
end

-- The pose for `model` as it stands now (call it after it is scaled and set up, before it is moved or turned by a
-- pose of its own). nil when it has no head piece or no body: the hand-built stand-in has neither.
function SpecterPose.new(model: Model): Pose?
	local face = part(model, "Specter_Face")
	local body = model.PrimaryPart
	if not face or not body then
		return nil
	end
	local pivot = model:GetPivot()
	-- (the head is thrust forward of the body's middle: if it is on the +z side of it, the model came in backwards)
	local flip = CFrame.identity
	if pivot:PointToObjectSpace(face.Position).Z > pivot:PointToObjectSpace(body.Position).Z then
		flip = CFrame.Angles(0, math.pi, 0)
	end
	local frame = pivot * flip
	local scale = face.Size.Magnitude / FACE_DIAGONAL
	local middle = frame:PointToObjectSpace(face.Position)
	return {
		model = model,
		flip = flip,
		head = pieces(model, HEAD_PARTS, frame),
		hair = pieces(model, HAIR_PARTS, frame),
		mane = pieces(model, MANE_PARTS, frame),
		gear = pieces(model, GEAR_PARTS, frame),
		neck = middle + NECK * scale,
		shoulders = middle + SHOULDERS * scale,
		hips = middle + HIPS * scale,
		middle = middle,
		hairSpring = { at = Vector3.zero, speed = Vector3.zero },
		maneSpring = { at = Vector3.zero, speed = Vector3.zero },
		gearSpring = { at = Vector3.zero, speed = Vector3.zero },
		was = frame,
		headWas = CFrame.identity,
		age = 0,
		last = os.clock(),
	}
end

local function about(point: Vector3, turn: CFrame): CFrame
	return CFrame.new(point) * turn * CFrame.new(-point)
end

-- One hanging piece, `dt` on: `move` is how fast he moves (studs a second) and `spin` how fast he turns (degrees a
-- second), both in his own frame; `idle` is where it hangs by itself.
local function swing(spring: Spring, how: Swing, move: Vector3, spin: Vector3, idle: Vector3, dt: number): CFrame
	local thrown = Vector3.new((move.Y - move.Z) * how.drag, 0, move.X * how.drag) - spin * how.whip
	if thrown.Magnitude > how.most then
		thrown = thrown.Unit * how.most
	end
	local goal, omega = thrown + idle, 2 * math.pi * how.rate
	local left = dt
	while left > 0 do
		local h = math.min(left, STEP)
		left -= h
		spring.speed += ((goal - spring.at) * omega * omega - spring.speed * 2 * how.damp * omega) * h
		spring.at += spring.speed * h
	end
	if spring.at.Magnitude > how.most then
		spring.at = spring.at.Unit * how.most
		spring.speed *= 0.5
	end
	return CFrame.fromEulerAnglesYXZ(math.rad(spring.at.X), math.rad(spring.at.Y), math.rad(spring.at.Z))
end

-- How fast something turned from one frame to the next, in its own frame (degrees a second).
local function spun(from: CFrame, to: CFrame, dt: number): Vector3
	local axis, angle = (from.Rotation:Inverse() * to.Rotation):ToAxisAngle()
	return if angle < 1e-5 or dt <= 0 then Vector3.zero else axis * math.deg(angle) / dt
end

-- Turns the pieces: the head by the angles given (degrees), the hair, the mane and the gear by how he and his head move.
function SpecterPose.apply(pose: Pose?, pitch: number?, yaw: number?, roll: number?)
	if not pose or not pose.model.Parent then
		return
	end
	local frame = pose.model:GetPivot() * pose.flip
	local nod = math.clamp(pitch or 0, -PITCH_UP, PITCH_DOWN)
	local turn = CFrame.fromEulerAnglesYXZ(
		-math.rad(nod),
		math.rad(math.clamp(yaw or 0, -YAW, YAW)),
		math.rad(math.clamp(roll or 0, -ROLL, ROLL))
	)
	local head = about(pose.neck, turn)
	for _, piece in ipairs(pose.head) do
		piece.part.CFrame = frame * head * piece.rest
	end

	local now = os.clock()
	local dt = math.clamp(now - pose.last, 0, 0.1)
	pose.last = now
	pose.age += dt
	local move, spin, nodding = Vector3.zero, Vector3.zero, Vector3.zero
	if dt > 0 and (frame.Position - pose.was.Position).Magnitude < JUMP then
		move = frame:VectorToObjectSpace(frame.Position - pose.was.Position) / dt
		spin = spun(pose.was, frame, dt)
		nodding = spun(pose.headWas, turn, dt)
	end
	pose.was, pose.headWas = frame, turn

	local hair = about(pose.middle, swing(pose.hairSpring, HAIR, move, spin + nodding, Vector3.zero, dt))
	for _, piece in ipairs(pose.hair) do
		piece.part.CFrame = frame * head * hair * piece.rest
	end
	-- (the mane lifts and falls with his breath, never at one rate)
	local breath = Vector3.new(
		1.7 * math.sin(pose.age * 1.7) + 0.6 * math.sin(pose.age * 2.9),
		0.6 * math.sin(pose.age * 0.9),
		0.8 * math.sin(pose.age * 1.15)
	)
	local mane = about(pose.shoulders, swing(pose.maneSpring, MANE, move, spin, breath, dt))
	for _, piece in ipairs(pose.mane) do
		piece.part.CFrame = frame * mane * piece.rest
	end
	local gear =
		about(pose.hips, swing(pose.gearSpring, GEAR, move, spin, Vector3.new(0, 0.3 * math.sin(pose.age), 0), dt))
	for _, piece in ipairs(pose.gear) do
		piece.part.CFrame = frame * gear * piece.rest
	end
end

return SpecterPose
