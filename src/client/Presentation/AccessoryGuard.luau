-- Keeps what an actor wears (a hat, hair, wings) out of a cutscene's way. Each shot of a scene is judged by itself:
-- an accessory goes see-through on this screen when, in a shot close enough to matter,
--   - the camera is inside it,
--   - it stands between the lens and another actor's face, or a prop somebody holds or the scene shows, or
--   - it runs through a prop, another actor or the set.
-- Hair only ever goes for the camera inside it or an insert (a prop filling the frame): nobody is shot bald from behind.
-- It stays away until the next cut and is back in the shot after (a mask, once off, stays off: a face that gains and loses
-- one from cut to cut is a mistake to the eye). Wide shots never strip a look, and nothing here
-- touches a player's own covered face: that is their look. (The Operative's badge behind a hat's brim, 2026-12-22.)
--
--   local guard = AccessoryGuard.new()
--   guard:add(actor)      -- a body on the set
--   guard:watch(prop)     -- something the lens must see and nothing may run through
--   guard:step()          -- every frame, once the camera stands

local AccessoryGuard = {}
AccessoryGuard.__index = AccessoryGuard

local NEAR = 0.35 -- studs round a part that count as the camera being inside it
local CLOSE = 13 -- studs of world the frame is tall at the accessory: more is a wide shot, left alone
local SMALL = 3.5 -- studs: a watched prop bigger than this is scenery, not something to be looked at
local FACE = 0.12 -- the share of the frame's height another actor's face must fill to be worth clearing the view for
local INSERT = 0.35 -- and a prop, near the middle of the frame (MIDDLE of its width and height): the shot is about it
local MIDDLE = 0.3
local WIDER = 2 -- on the cut the view is cleared this much wider round it, so nothing goes in the middle of the shot
local FADE = 0.12 -- seconds an accessory takes to go, mid-shot (at once on a cut)
local LOOK = 0.1 -- seconds between the slower checks (what runs through what)
local TIGHT = 0.8 -- an accessory's box is bigger than its shape: this much of it counts
local CUT_MOVE, CUT_TURN = 1.5, math.cos(math.rad(9)) -- a camera that jumps this far between two frames has cut

type Worn = {
	parts: { BasePart },
	owner: Model,
	hair: boolean,
	face: boolean,
	hidden: boolean,
	shown: number,
	applied: number,
}
export type Guard = typeof(setmetatable(
	{} :: {
		worn: { Worn },
		actors: { Model },
		props: { Instance },
		last: CFrame?,
		clock: number,
		looked: number,
	},
	AccessoryGuard
))

function AccessoryGuard.new(): Guard
	return setmetatable(
		{ worn = {}, actors = {}, props = {}, last = nil, clock = os.clock(), looked = 0 },
		AccessoryGuard
	)
end

function AccessoryGuard.add(self: Guard, actor: Model)
	table.insert(self.actors, actor)
	for _, item in ipairs(actor:GetChildren()) do
		if item:IsA("Accessory") then
			local parts: { BasePart } = {}
			for _, part in ipairs(item:GetDescendants()) do
				if part:IsA("BasePart") then
					table.insert(parts, part)
				end
			end
			if #parts > 0 then
				table.insert(self.worn, {
					parts = parts,
					owner = actor,
					hair = item.AccessoryType == Enum.AccessoryType.Hair
						or parts[1]:FindFirstChild("HairAttachment") ~= nil,
					face = item.AccessoryType == Enum.AccessoryType.Face
						or parts[1]:FindFirstChild("FaceFrontAttachment") ~= nil,
					hidden = false,
					shown = 1,
					applied = 1,
				})
			end
		end
	end
end

function AccessoryGuard.watch(self: Guard, prop: Instance)
	table.insert(self.props, prop)
end

-- The geometry -----------------------------------------------------------------------------------

-- Is `point` inside a box, its half sizes grown by `grow` studs?
function AccessoryGuard.inside(frame: CFrame, size: Vector3, point: Vector3, grow: number): boolean
	local at = frame:PointToObjectSpace(point)
	local half = size / 2 + Vector3.one * grow
	return math.abs(at.X) <= half.X and math.abs(at.Y) <= half.Y and math.abs(at.Z) <= half.Z
end

-- Does the straight line from `a` to `b` pass through a box?
function AccessoryGuard.crosses(frame: CFrame, size: Vector3, a: Vector3, b: Vector3): boolean
	local from = frame:PointToObjectSpace(a)
	local along = frame:PointToObjectSpace(b) - from
	local half = size / 2
	local enter, leave = 0, 1
	for _, axis in ipairs({ "X", "Y", "Z" }) do
		local start, step, limit = (from :: any)[axis], (along :: any)[axis], (half :: any)[axis]
		if math.abs(step) < 1e-6 then
			if math.abs(start) > limit then
				return false
			end
		else
			local t1, t2 = (-limit - start) / step, (limit - start) / step
			enter = math.max(enter, math.min(t1, t2))
			leave = math.min(leave, math.max(t1, t2))
			if enter > leave then
				return false
			end
		end
	end
	return true
end

-- Do two boxes overlap? (The separating axis test, their faces' axes only: near enough for a hat and a door.)
function AccessoryGuard.overlap(a: CFrame, aSize: Vector3, b: CFrame, bSize: Vector3): boolean
	local gap = b.Position - a.Position
	local function apart(axis: Vector3): boolean
		local function reach(frame: CFrame, size: Vector3): number
			return math.abs(frame.XVector:Dot(axis)) * size.X / 2
				+ math.abs(frame.YVector:Dot(axis)) * size.Y / 2
				+ math.abs(frame.ZVector:Dot(axis)) * size.Z / 2
		end
		return math.abs(gap:Dot(axis)) > reach(a, aSize) + reach(b, bSize)
	end
	for _, frame in ipairs({ a, b }) do
		if apart(frame.XVector) or apart(frame.YVector) or apart(frame.ZVector) then
			return false
		end
	end
	return true
end

-- The shot ---------------------------------------------------------------------------------------

type Target = { frame: CFrame, size: Vector3, owner: Model?, off: number }

local BODY = { "Head", "Torso", "Left Arm", "Right Arm" }

local function boxOf(item: Instance): (CFrame?, Vector3)
	if item:IsA("Model") then
		return item:GetBoundingBox()
	elseif item:IsA("BasePart") then
		return item.CFrame, item.Size
	end
	return nil, Vector3.zero
end

-- How many studs of world the frame is tall at `point` (math.huge behind the lens or out of the frame).
local function frameAt(camera: Camera, point: Vector3): number
	local view, on = camera:WorldToViewportPoint(point)
	if not on or view.Z <= 0 then
		return math.huge
	end
	return 2 * view.Z * math.tan(math.rad(camera.FieldOfView) / 2)
end

local function central(camera: Camera, point: Vector3): boolean
	local at, view = camera:WorldToViewportPoint(point), camera.ViewportSize
	return math.abs(at.X / view.X - 0.5) < MIDDLE and math.abs(at.Y / view.Y - 0.5) < MIDDLE
end

-- How far from the middle of the frame, 0 to about 0.7.
local function offMiddle(camera: Camera, point: Vector3): number
	local at, view = camera:WorldToViewportPoint(point), camera.ViewportSize
	return Vector2.new(at.X / view.X - 0.5, at.Y / view.Y - 0.5).Magnitude
end

local function targets(self: Guard, camera: Camera): { Target }
	local list: { Target } = {}
	for _, actor in ipairs(self.actors) do
		local head = actor:FindFirstChild("Head")
		if head and head:IsA("BasePart") and 1.2 / frameAt(camera, head.Position) > FACE then
			-- (a face is only there to be seen from its front)
			local toLens = (camera.CFrame.Position - head.Position).Unit
			if head.CFrame.LookVector:Dot(toLens) > 0.1 then
				table.insert(
					list,
					{
						frame = head.CFrame,
						size = Vector3.new(1.2, 1.2, 1.2),
						owner = actor,
						off = offMiddle(camera, head.Position),
					}
				)
			end
		end
	end
	for _, prop in ipairs(self.props) do
		if prop:IsDescendantOf(workspace) then
			local frame, size = boxOf(prop)
			local tall = math.max(size.X, size.Y, size.Z)
			if
				frame
				and tall <= SMALL
				and tall / frameAt(camera, frame.Position) > INSERT
				and central(camera, frame.Position)
			then
				table.insert(list, { frame = frame, size = size, owner = nil, off = offMiddle(camera, frame.Position) })
			end
		end
	end
	return list
end

-- Does a body part (anyone's) already stand in front of `point`?
local function behindBody(self: Guard, eye: Vector3, point: Vector3, except: Model?): boolean
	for _, actor in ipairs(self.actors) do
		if actor ~= except then
			for _, name in ipairs(BODY) do
				local part = actor:FindFirstChild(name)
				if part and part:IsA("BasePart") then
					local size = if name == "Head" then Vector3.new(1.2, 1.2, 1.2) else part.Size
					if AccessoryGuard.crosses(part.CFrame, size, eye, point) then
						return true
					end
				end
			end
		end
	end
	return false
end

-- Nine points of a target, as the lens sees it: its middle, and out to each side and corner.
local function points(camera: Camera, target: Target, wide: number): { Vector3 }
	local middle, size = target.frame.Position, target.size
	local out = math.max(size.X, size.Y, size.Z) * 0.32 * wide
	local right, up = camera.CFrame.RightVector * out, camera.CFrame.UpVector * out
	local list = {}
	for x = -1, 1 do
		for y = -1, 1 do
			table.insert(list, middle + right * x + up * y)
		end
	end
	return list
end

-- (an insert is cleared of a brim's whole box; a face, of what really hides it)
local function covers(worn: Worn, eye: Vector3, point: Vector3, share: number): boolean
	for _, part in ipairs(worn.parts) do
		if AccessoryGuard.crosses(part.CFrame, part.Size * share, eye, point) then
			return true
		end
	end
	return false
end

-- Does it run through a prop, someone else or the set?
local function runsThrough(self: Guard, worn: Worn, around: OverlapParams): boolean
	for _, part in ipairs(worn.parts) do
		local size = part.Size * (TIGHT - 0.15)
		for _, prop in ipairs(self.props) do
			if prop:IsDescendantOf(workspace) then
				local frame, box = boxOf(prop)
				if
					frame
					and math.max(box.X, box.Y, box.Z) <= SMALL
					and AccessoryGuard.overlap(part.CFrame, size, frame, box * TIGHT)
				then
					return true
				end
			end
		end
		for _, actor in ipairs(self.actors) do
			if actor ~= worn.owner then
				for _, name in ipairs(BODY) do
					local body = actor:FindFirstChild(name)
					if
						body
						and body:IsA("BasePart")
						and AccessoryGuard.overlap(part.CFrame, size, body.CFrame, body.Size * TIGHT)
					then
						return true
					end
				end
			end
		end
		for _, met in ipairs(workspace:GetPartBoundsInBox(part.CFrame, size, around)) do
			if met.Transparency < 0.9 then
				return true
			end
		end
	end
	return false
end

function AccessoryGuard.step(self: Guard)
	local camera = workspace.CurrentCamera
	if not camera or #self.worn == 0 then
		return
	end
	local now, here = os.clock(), camera.CFrame
	local passed = now - self.clock
	self.clock = now
	local last = self.last
	self.last = here
	local cut = last == nil
		or (last.Position - here.Position).Magnitude > CUT_MOVE
		or last.LookVector:Dot(here.LookVector) < CUT_TURN
	if cut then
		for _, worn in ipairs(self.worn) do
			worn.hidden = worn.hidden and worn.face
		end
	end

	local eye = here.Position
	local look = cut or now - self.looked >= LOOK
	local seen: { { owner: Model?, points: { Vector3 }, off: number } } = {}
	local faces: { [Model]: number } = {}
	local around: OverlapParams? = nil
	if look then
		self.looked = now
		for _, target in ipairs(targets(self, camera)) do
			local clear = {}
			if target.owner then
				faces[target.owner] = target.off
			end
			for _, point in ipairs(points(camera, target, if cut and not target.owner then WIDER else 1)) do
				if not behindBody(self, eye, point, target.owner) then
					table.insert(clear, point)
				end
			end
			if #clear >= 3 then
				table.insert(seen, { owner = target.owner, points = clear, off = target.off })
			end
		end
		local params = OverlapParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		local out: { Instance } = {}
		for _, actor in ipairs(self.actors) do
			table.insert(out, actor)
		end
		for _, player in ipairs(game:GetService("Players"):GetPlayers()) do
			if player.Character then
				table.insert(out, player.Character)
			end
		end
		params.FilterDescendantsInstances = out
		around = params
	end

	for _, worn in ipairs(self.worn) do
		if not worn.hidden and worn.parts[1].Parent then
			for _, part in ipairs(worn.parts) do
				if AccessoryGuard.inside(part.CFrame, part.Size, eye, NEAR) then
					worn.hidden = true
				end
			end
			if not worn.hidden and look then
				for _, target in ipairs(seen) do
					-- (the shot is of the wearer's own face, not of the thing beside it: a face gone bald is worse than a pen
					-- half hidden; the heart attack's head on the desk, 2026-12-22)
					local mine = faces[worn.owner]
					local about = target.owner == nil and mine ~= nil and mine < target.off
					if target.owner ~= worn.owner and not about and not (worn.hair and target.owner) then
						local hit = 0
						for _, point in ipairs(target.points) do
							if covers(worn, eye, point, if target.owner or worn.hair then TIGHT else 1) then
								hit += 1
							end
						end
						if hit >= 2 then
							worn.hidden = true
							break
						end
					end
				end
				if
					not worn.hidden
					and not worn.hair
					and around
					and frameAt(camera, worn.parts[1].Position) <= CLOSE
					and runsThrough(self, worn, around)
				then
					worn.hidden = true
				end
			end
		end
		local goal = if worn.hidden then 0 else 1
		worn.shown = if cut
			then goal
			elseif goal < worn.shown then math.max(goal, worn.shown - passed / FADE)
			else math.min(goal, worn.shown + passed / FADE)
		if worn.shown ~= worn.applied then
			worn.applied = worn.shown
			for _, part in ipairs(worn.parts) do
				part.LocalTransparencyModifier = 1 - worn.shown
			end
		end
	end
end

return AccessoryGuard
