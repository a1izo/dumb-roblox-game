--!strict
-- Just As Planned's own effect (plan 03, 2026-12-01; it takes the place of the shared aura and the old red circle): a
-- game already won. A chess board lights up under him, red pieces drop onto it one by one, red threads run from them
-- into his fist and pull tight as it closes, and at the laugh every piece topples at once.
--
-- By the clip's seconds (art/scripts/emotes/poses.py):
--   0.1 to 0.9   the board lights from his feet outward
--   0.45 to 2.35 seven pieces drop onto it, a tick and a ring of sparks under each
--   2.05, 7.75   a small red glint on one eye (the stare, the last look)
--   2.55 to 3.25 five threads run from the pieces into his right fist, slack
--   3.55         the fist closes: the threads snap tight, the pieces lean in to him
--   4.95         the laugh: the threads break, every piece topples outward, a red ring crosses the floor
--   8.45         the pieces sink into the board and the board goes out from his feet
-- Everything lies on the floor round him or under his chest, so nothing covers his face or another player. Seated at
-- a meeting only the glints and the fist are shown (nothing may stand on the floor there). In a case it is all
-- three quarters the size. Under Reduce motion the pieces fade in and out where they stand: no fall, topple or ring.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ModelLibrary = require(Shared:WaitForChild("ModelLibrary"))

local Beams = require(script.Parent.Parent.Beams)
local Clock = require(script.Parent.Parent.Clock)
local Common = require(script.Parent.Common)
local Ease = require(script.Parent.Parent.Ease)
local Emit = require(script.Parent.Parent.Emit)
local Light = require(script.Parent.Parent.Light)
local Palette = require(script.Parent.Parent.Palette)
local Rim = require(script.Parent.Parent.Rim)
local Screen = require(script.Parent.Parent.Screen)
local Motion = require(script.Parent.Parent.Parent.Parent.UI.Core.Motion)

local Planned = {}

export type Options = {
	own: boolean, -- this player's own body (the shake is for their screen only)
	seated: boolean, -- at a meeting: nothing on the floor
	inCase: boolean, -- in a case: smaller, clear of the others
}

local BOARD_DARK = Color3.fromRGB(9, 5, 8)
-- (the owner, gate 2, 2026-12-02: "Yes, brighter reds": the lobby's grey drained the first reds to brick, so the squares, the
-- pieces' shells and the board's lamp are all pushed up)
local SQUARE = Color3.fromRGB(255, 16, 48)
local PIECE = Color3.fromRGB(122, 8, 22)
local SHELL = Color3.fromRGB(255, 22, 54)
local PIECE_HOT = Color3.fromRGB(255, 52, 70)
local THREAD = Color3.fromRGB(255, 46, 64)
local RED = Color3.fromRGB(240, 28, 52)
local EYE = { Color3.fromRGB(255, 214, 214), Color3.fromRGB(255, 26, 48), Color3.fromRGB(110, 0, 16) }

local CELL = 1.15 -- one square of the board (studs)
local FIRST_THREAD, TAUT, LAUGH, LEAVE = 2.55, 3.55, 4.95, 8.45

-- The pieces: when each lands, where (degrees round him from straight ahead, positive to his right; studs out), which
-- piece, how tall, and when its thread sets out (none for the three that would run it through his body).
-- Never even, and none straight ahead, where the camera looks from.
local PIECES = {
	{ at = 0.45, angle = 52, out = 3.9, kind = "ChessQueen", tall = 2.8, thread = 2.55 },
	{ at = 0.8, angle = -101, out = 4.1, kind = "ChessKing", tall = 3.3, thread = 2.85 },
	{ at = 1.15, angle = 133, out = 3.7, kind = "ChessKing", tall = 3.0, thread = 3.15 },
	{ at = 1.45, angle = -56, out = 3.5, kind = "ChessQueen", tall = 2.4, thread = 2.7 },
	{ at = 1.75, angle = 178, out = 4.2, kind = "ChessQueen", tall = 3.1 },
	{ at = 2.05, angle = 94, out = 3.2, kind = "ChessKing", tall = 3.5, thread = 3.0 },
	{ at = 2.35, angle = -143, out = 3.6, kind = "ChessQueen", tall = 2.6 },
}

local function quiet(part: BasePart)
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
end

local function slab(size: Vector3, at: CFrame, color: Color3, material: Enum.Material): Part
	local part = Instance.new("Part")
	part.Name = "DGVfxBoard"
	quiet(part)
	part.Size = size
	part.CFrame = at
	part.Color = color
	part.Material = material
	part.Transparency = 1
	part.Parent = Emit.folder()
	return part
end

-- A chess piece `tall` studs high: a body of lit crimson (its own paint taken off, so the board's light shapes it) in a
-- thin glowing shell, its pivot at its foot; a plain post when the Core props are not in the place.
local function makePiece(kind: string, tall: number): (Model, { BasePart })
	local model = ModelLibrary.get(kind)
	if model then
		local size = model:GetExtentsSize()
		if size.Y > 0.01 then
			model:ScaleTo(model:GetScale() * tall / size.Y)
		end
	else
		local made = Instance.new("Model")
		local post = Instance.new("Part")
		post.Size = Vector3.new(tall * 0.32, tall, tall * 0.32)
		post.CFrame = CFrame.new(0, tall / 2, 0)
		post.Parent = made
		made.WorldPivot = CFrame.new()
		model = made
	end
	local piece = model :: Model
	piece.Name = "DGVfxPiece"
	local parts: { BasePart } = {}
	local solids: { BasePart } = {}
	for _, item in ipairs(piece:GetDescendants()) do
		if item:IsA("SurfaceAppearance") then
			item:Destroy()
		elseif item:IsA("BasePart") then
			table.insert(solids, item)
		end
	end
	for _, item in ipairs(solids) do
		quiet(item)
		if item:IsA("MeshPart") then
			item.TextureID = ""
		end
		item.Material = Enum.Material.SmoothPlastic
		item.Color = PIECE
		item.Transparency = 1
		table.insert(parts, item)
		local shell = item:Clone()
		shell.Name = "Shell"
		shell.Size = item.Size * 1.05
		shell.Material = Enum.Material.Neon
		shell.Color = SHELL
		shell.Transparency = 1
		-- (the shell settles half clear over a dark body: the edges, where it is thickest, glow and the middle stays deep, so the
		-- piece has a shape and a rim instead of one flat red)
		shell:SetAttribute("Rest", 0.2)
		shell.Parent = item.Parent
		table.insert(parts, shell)
	end
	piece.Parent = Emit.folder()
	return piece, parts
end

-- A true-red fill and edge on a piece (a Highlight is not drained by the lobby's grey the way a lit part is: the owner, gate 2,
-- "Yes, brighter reds"; the first brighter version only lifted the part colours and read nearly the same from outside).
local function glowOn(model: Model): Highlight
	local h = Instance.new("Highlight")
	h.Name = "DGVfxPieceGlow"
	h.FillColor = Color3.fromRGB(255, 14, 44)
	h.OutlineColor = Color3.fromRGB(255, 84, 92)
	h.FillTransparency = 1
	h.OutlineTransparency = 1
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Adornee = model
	h:SetAttribute("DGEmote", true)
	h.Parent = model
	return h
end

local function fade(parts: { BasePart }, to: number, seconds: number)
	local from, goal = {}, {}
	for k, part in ipairs(parts) do
		from[k] = part.Transparency
		-- (a part with a rest value never gets clearer than it: the glowing shell)
		goal[k] = if to >= 1 then to else math.max(to, (part:GetAttribute("Rest") :: number?) or 0)
	end
	Clock.tween(seconds, Ease.outQuad, function(u)
		for k, part in ipairs(parts) do
			if part.Parent then
				part.Transparency = from[k] + (goal[k] - from[k]) * u
			end
		end
	end)
end

local function colour(parts: { BasePart }, from: Color3, to: Color3, seconds: number)
	Clock.tween(seconds, Ease.outQuad, function(u)
		for _, part in ipairs(parts) do
			if part.Parent then
				-- (a glowing shell comes back to its own colour, not the body's)
				part.Color = from:Lerp(if part:GetAttribute("Rest") ~= nil then SHELL else to, u)
			end
		end
	end)
end

-- A ring of red sparks thrown out low from under a piece, with a flat flash of a ring.
local function tick(at: Vector3, ramp: Palette.Ramp, size: number)
	Emit.burst(at, {
		{
			{
				tex = "VfxShock",
				ramp = ramp,
				size = { { 0, 0.6 * size }, { 0.5, 2.6 * size }, { 1, 3 * size } },
				alpha = { { 0, 0.15 }, { 0.5, 0.55 }, { 1, 1 } },
				life = 0.55,
				face = "flat",
				speed = 0.001,
				bright = 1.4,
			},
			1,
		},
		{
			{
				tex = "VfxSparks",
				ramp = ramp,
				size = { { 0, 0.35 * size }, { 1, 0.06 } },
				alpha = { { 0, 0 }, { 0.7, 0.25 }, { 1, 1 } },
				life = { 0.3, 0.6 },
				speed = { 5 * size, 11 * size },
				spread = { 82, 82 },
				drag = 3,
				accel = Vector3.new(0, -14, 0),
				face = "along",
				bright = 1.8,
			},
			7,
		},
	})
end

-- A small red glint on one eye, drawn a stud toward the camera so hair or a mask does not hide it.
local function glint(head: BasePart, calm: boolean)
	local at = (head.CFrame * CFrame.new(0.2, 0.14, -(head.Size.Z / 2) - 0.08)).Position
	Emit.burst(at, {
		{
			{
				tex = "VfxGlint",
				ramp = EYE,
				size = { { 0, 0.4 }, { 0.2, 1.25 }, { 1, 1.1 } },
				alpha = { { 0, 0 }, { 0.6, 0.05 }, { 1, 1 } },
				life = 0.6,
				rot = { -6, 6 },
				bright = 2.6,
				z = 1.2,
			},
			1,
		},
		{
			{
				tex = "VfxMist",
				ramp = { EYE[2], EYE[3], EYE[3] },
				size = { { 0, 0.35 }, { 1, 0.55 } },
				alpha = { { 0, 1 }, { 0.15, 0.25 }, { 0.7, 0.5 }, { 1, 1 } },
				life = 0.9,
				bright = 1.6,
				z = 1.1,
			},
			1,
		},
	})
	if not calm then
		Light.flash(at, RED, 5, 2.5, 0.6)
	end
end

function Planned.play(character: Model, options: Options): () -> ()
	local root = character:FindFirstChild("HumanoidRootPart")
	local head = character:FindFirstChild("Head")
	local arm = character:FindFirstChild("Right Arm")
	local torso = character:FindFirstChild("Torso")
	if not root or not root:IsA("BasePart") or not head or not head:IsA("BasePart") then
		return function() end
	end
	local calm = Motion.isReduced()
	local ramp = Palette.emote("justAsPlanned") :: Palette.Ramp
	local small = if options.inCase then 0.75 else 1
	local gone = false
	local waits: { () -> () } = {}
	local stops: { () -> () } = {}
	local made: { Instance } = {}
	local fading: { BasePart } = {} -- every part that fades out when the effect is cleared

	local function at(seconds: number, fn: () -> ())
		table.insert(
			waits,
			Clock.after(seconds, function()
				if not gone and root.Parent then
					fn()
				end
			end)
		)
	end

	-- the floor under him, square to the way he faces as the emote begins
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character, workspace.CurrentCamera :: Instance }
	local hit = workspace:Raycast(root.Position + Vector3.new(0, 1, 0), Vector3.new(0, -12, 0), params)
	local floor = if hit then hit.Position else root.Position - Vector3.new(0, 3, 0)
	local look = root.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	flat = if flat.Magnitude > 0.01 then flat.Unit else Vector3.new(0, 0, -1)
	local base = CFrame.lookAt(floor, floor + flat)

	-- where the threads end: the closed hand
	local function fist(): Vector3
		if arm and arm:IsA("BasePart") then
			return (arm.CFrame * CFrame.new(0, -1.05, 0)).Position
		end
		return (root.CFrame * CFrame.new(1, 0.5, -1.2)).Position
	end

	-- one red light on the board that every beat lifts
	local lamp: PointLight? = nil
	local function pulse(brightness: number, rest: number, seconds: number)
		local light = lamp
		if light and light.Parent then
			-- (under Reduce motion no beat flashes it: it only goes to where it rests)
			local peak = if calm then rest else brightness
			Clock.tween(seconds, Ease.outQuad, function(u)
				light.Brightness = peak + (rest - peak) * u
			end)
		end
	end

	-- The board and the pieces (not at a meeting, where nothing may stand on the floor) ----------------------
	type Square = { part: Part, ring: number }
	local squares: { Square } = {}
	local board: Part? = nil
	local poolEmitter: ParticleEmitter? = nil -- (the floor's red pool, below)
	type Piece = {
		model: Model,
		parts: { BasePart },
		foot: CFrame, -- where it stands
		outward: Vector3,
		half: number, -- from its middle to the edge it tips over
		tall: number,
		down: boolean, -- it has landed
		lean: number, -- degrees it leans in to him (negative: tipping outward)
		glow: Highlight?, -- its true-red fill and edge
	}
	local pieces: { [number]: Piece } = {}

	local function stand(piece: Piece, lift: number)
		-- (the flat axis square to "outward": turning about it carries the top outward)
		local axis = -piece.outward:Cross(Vector3.yAxis).Unit
		local hinge = piece.foot.Position + piece.outward * (if piece.lean < 0 then piece.half else -piece.half)
		local turn = CFrame.fromAxisAngle(axis, math.rad(-piece.lean))
		local placed = CFrame.new(hinge) * turn * CFrame.new(-hinge) * piece.foot
		piece.model:PivotTo(placed + Vector3.new(0, lift, 0))
	end

	if not options.seated then
		local plate = slab(
			Vector3.new(8 * CELL + 0.3, 0.06, 8 * CELL + 0.3) * Vector3.new(small, 1, small),
			base * CFrame.new(0, 0.04, 0),
			BOARD_DARK,
			Enum.Material.SmoothPlastic
		)
		board = plate
		table.insert(made, plate)
		table.insert(fading, plate)
		for i = 0, 7 do
			for j = 0, 7 do
				if (i + j) % 2 == 0 then
					local x, z = (i - 3.5) * CELL * small, (j - 3.5) * CELL * small
					local square = slab(
						Vector3.new(CELL * small - 0.05, 0.04, CELL * small - 0.05),
						base * CFrame.new(x, 0.085, z),
						SQUARE,
						Enum.Material.Neon
					)
					table.insert(made, square)
					table.insert(fading, square)
					table.insert(
						squares,
						{ part = square, ring = math.max(math.abs(i - 3.5), math.abs(j - 3.5)) - 0.5 }
					)
				end
			end
		end
		at(0.1, function()
			Clock.tween(0.6, Ease.outQuad, function(u)
				plate.Transparency = 1 - 0.9 * u
			end)
		end)
		for _, square in ipairs(squares) do
			-- (the squares light ring by ring outward from his feet, each flaring as it comes on)
			at(0.15 + square.ring * 0.2, function()
				fade({ square.part }, 0.1, 0.3)
				if not calm then
					colour({ square.part }, PIECE_HOT, SQUARE, 0.5)
				end
			end)
		end
		-- A pool of additive red light on the floor under the board and the pieces. Lit parts are drained by the lobby's grey
		-- (the owner, gate 3: "yes to all" to a red floor glow); light added on top of it is not, as the old red circle showed.
		local pool = Emit.point(base * CFrame.new(0, 0.16, 0), Vector3.new(7.2 * small, 0.1, 7.2 * small))
		table.insert(made, pool)
		local poolRamp = { Color3.fromRGB(255, 72, 84), Color3.fromRGB(236, 14, 42), Color3.fromRGB(110, 0, 14) }
		at(0.3, function()
			local emitter, stopPool = Emit.hold(pool, {
				tex = "VfxMist",
				ramp = poolRamp,
				size = { { 0, 3.6 * small }, { 1, 4.6 * small } },
				alpha = { { 0, 1 }, { 0.2, 0.45 }, { 0.8, 0.5 }, { 1, 1 } },
				life = { 2.6, 3.4 },
				rate = 6,
				speed = 0.001,
				face = "flat",
				shape = Enum.ParticleEmitterShape.Box,
				light = 1,
				bright = 1.8,
			})
			poolEmitter = emitter
			table.insert(stops, stopPool)
			at(LEAVE - 0.3, stopPool)
		end)
		local glow = Emit.point(base * CFrame.new(0, 1.2, -0.5))
		table.insert(made, glow)
		local light, release = Light.hold(glow, RED, 17 * small, 2.4, 0.2)
		lamp = light
		table.insert(stops, function()
			release(0.4)
		end)

		for k, spec in ipairs(PIECES) do
			local fall = 0.22
			at(spec.at - (if calm then 0 else fall), function()
				local tall = spec.tall * small
				local model, parts = makePiece(spec.kind, tall)
				local angle = math.rad(spec.angle)
				local offset = Vector3.new(math.sin(angle), 0, -math.cos(angle)) * spec.out * small
				local place = base * CFrame.new(offset.X, 0.1, offset.Z)
				local outward = (place.Position - (base * CFrame.new(0, 0.1, 0)).Position).Unit
				local extents = model:GetExtentsSize()
				local piece: Piece = {
					model = model,
					parts = parts,
					foot = place,
					outward = outward,
					half = math.min(extents.X, extents.Z) * 0.42,
					tall = tall,
					down = false,
					lean = 0,
				}
				pieces[k] = piece
				table.insert(made, model)
				local glow = glowOn(model)
				piece.glow = glow
				Clock.tween(0.3, Ease.outQuad, function(u)
					if glow.Parent then
						glow.FillTransparency = 1 - 0.45 * u
						glow.OutlineTransparency = 1 - 0.85 * u
					end
				end)
				for _, part in ipairs(parts) do
					table.insert(fading, part)
				end
				local function land()
					if gone then
						return
					end
					piece.down = true
					stand(piece, 0)
					if not calm then
						tick(place.Position + Vector3.new(0, 0.1, 0), ramp, small)
						colour(parts, PIECE_HOT, PIECE, 0.45)
					end
					pulse(4.2, 2.4 + 0.15 * k, 0.35)
				end
				if calm then
					fade(parts, 0.04, 0.3)
					land()
					return
				end
				stand(piece, 3.5)
				fade(parts, 0.04, 0.1)
				Clock.tween(fall, Ease.inQuad, function(u)
					if not gone and model.Parent then
						stand(piece, 3.5 * (1 - u))
					end
				end, land)
			end)
		end
	end

	-- The threads from the pieces into his fist ----------------------------------------------------------------
	type Thread = { beam: Beam, holder: Part, from: Attachment, to: Attachment, piece: Piece, reach: number, sag: number }
	local threads: { Thread } = {}
	if not options.seated then
		for k, spec in ipairs(PIECES) do
			local sets = spec.thread
			if sets then
				at(math.max(sets, FIRST_THREAD), function()
					local piece = pieces[k]
					if not piece then
						return
					end
					local holder = Emit.point(piece.foot)
					table.insert(made, holder)
					local a0 = Instance.new("Attachment")
					a0.Parent = holder
					local a1 = Instance.new("Attachment")
					a1.Parent = holder
					local beam = Beams.make(a0, a1, {
						tex = "VfxRingBand",
						color = THREAD,
						width = 0.28,
						bright = 4,
						light = 0.7,
						segments = 14,
					}, holder)
					local thread: Thread = {
						beam = beam,
						holder = holder,
						from = a0,
						to = a1,
						piece = piece,
						reach = 0,
						sag = 1.8 * small,
					}
					table.insert(threads, thread)
					Clock.tween(0.22, Ease.outQuad, function(u)
						thread.reach = u
					end)
				end)
			end
		end
		table.insert(
			stops,
			Clock.every(function()
				if gone or not root.Parent then
					return false
				end
				local hand = fist()
				for _, thread in ipairs(threads) do
					if thread.holder.Parent then
						local top = (thread.piece.model:GetPivot() * CFrame.new(0, thread.piece.tall * 0.9, 0)).Position
						local tip = top:Lerp(hand, thread.reach)
						-- (each end's right is down or up, so the curve's size is how far the thread hangs)
						thread.from.WorldCFrame = CFrame.fromMatrix(top, -Vector3.yAxis, Vector3.xAxis)
						thread.to.WorldCFrame = CFrame.fromMatrix(tip, Vector3.yAxis, Vector3.xAxis)
						thread.beam.CurveSize0 = thread.sag * thread.reach
						thread.beam.CurveSize1 = thread.sag * thread.reach
					end
				end
				return true
			end)
		)
	end

	-- The eye: the stare and the last look --------------------------------------------------------------------
	at(2.05, function()
		glint(head, calm)
	end)
	at(7.75, function()
		glint(head, calm)
	end)

	-- The fist closes: the threads snap tight, the pieces lean in, a knot of light in the hand -----------------
	local under: SpotLight? = nil
	at(TAUT, function()
		local hand = fist()
		Emit.burst(hand, {
			{
				{
					tex = "VfxGlint",
					ramp = EYE,
					size = { { 0, 0.5 }, { 0.2, 2 }, { 1, 1.6 } },
					alpha = { { 0, 0 }, { 0.5, 0.1 }, { 1, 1 } },
					life = 0.55,
					rot = { 20, 35 },
					bright = 2.4,
					z = 0.8,
				},
				1,
			},
			{
				{
					tex = "VfxSparks",
					ramp = ramp,
					size = { { 0, 0.3 }, { 1, 0.05 } },
					alpha = { { 0, 0 }, { 0.7, 0.3 }, { 1, 1 } },
					life = { 0.3, 0.55 },
					speed = { 4, 9 },
					spread = 180,
					drag = 3,
					face = "along",
					bright = 1.8,
				},
				10,
			},
		})
		if not calm then
			Light.flash(hand, RED, 9, 3, 0.5)
		end
		pulse(4.6, 2.8, 0.5)
		for _, thread in ipairs(threads) do
			Clock.tween(0.16, Ease.outCubic, function(u)
				thread.sag = 1.8 * small * (1 - u)
				if thread.beam.Parent then
					-- (it thickens as it takes the strain, then thins to a wire)
					local width = 0.28 + 0.3 * math.sin(u * math.pi)
					thread.beam.Width0, thread.beam.Width1 = width, width
				end
			end)
		end
		if not calm then
			for _, piece in pairs(pieces) do
				Clock.tween(0.18, Ease.outBack, function(u)
					if piece.down and not gone and piece.model.Parent then
						piece.lean = 7 * u
						stand(piece, 0)
					end
				end)
			end
		end
		if torso and torso:IsA("BasePart") then
			local point = Instance.new("Attachment")
			point.Name = "EmoteUnderlight"
			point.Position = Vector3.new(0, 0.4, -1.4)
			point:SetAttribute("DGEmote", true)
			point.Parent = torso
			table.insert(made, point)
			local spot = Instance.new("SpotLight")
			spot.Color = RED
			spot.Face = Enum.NormalId.Top
			spot.Angle = 70
			spot.Range = 9
			spot.Brightness = 0
			spot.Shadows = false
			spot.Parent = point
			under = spot
			Clock.tween(0.7, Ease.inOutSine, function(u)
				spot.Brightness = 1.8 * u
			end)
		end
	end)
	-- (a quiver of light runs out over the board while he grins)
	at(4.2, function()
		if calm then
			return
		end
		for _, square in ipairs(squares) do
			at(square.ring * 0.1, function()
				colour({ square.part }, PIECE_HOT, SQUARE, 0.4)
			end)
		end
	end)

	-- The laugh: checkmate -------------------------------------------------------------------------------------
	at(LAUGH, function()
		for _, thread in ipairs(threads) do
			-- (broken: it hangs slack again and goes)
			Clock.tween(0.3, Ease.outQuad, function(u)
				thread.sag = 2.6 * u
				thread.reach = 1 - 0.5 * u
				if thread.beam.Parent then
					thread.beam.Width0, thread.beam.Width1 = 0.28 * (1 - u), 0.28 * (1 - u)
				end
			end, function()
				thread.holder:Destroy()
			end)
		end
		pulse(6.6, 3.2, 0.9)
		local flare = poolEmitter
		if flare and flare.Parent and not calm then
			flare:Emit(9) -- (the floor flares with the blow)
		end
		local spot = under
		if spot and spot.Parent and not calm then
			spot.Brightness = 5
			Clock.tween(0.9, Ease.outQuad, function(u)
				spot.Brightness = 5 - 3 * u
			end)
		end
		if calm then
			for _, piece in pairs(pieces) do
				fade(piece.parts, 0.55, 0.6)
			end
			return
		end
		for _, square in ipairs(squares) do
			colour({ square.part }, Color3.fromRGB(255, 96, 104), SQUARE, 0.7)
		end
		table.insert(stops, Rim.glow(character, RED, 2.6, { fill = 0.08, fadeIn = 0.15, fadeOut = 0.8 }))
		if not options.seated then
			-- the blow from his feet: a red ring crossing the board, a hot edge ahead of it
			Beams.wave(base * CFrame.new(0, 0.16, 0), 1, 9 * small, 0.6, {
				tex = "VfxRingBand",
				color = PIECE_HOT,
				width = 1.4,
				light = 0.8,
				bright = 1.6,
			})
			Emit.burst(base.Position + Vector3.new(0, 0.2, 0), {
				tex = "VfxShock",
				ramp = ramp,
				size = { { 0, 3 * small }, { 0.4, 12 * small }, { 1, 15 * small } },
				alpha = { { 0, 0 }, { 0.45, 0.45 }, { 1, 1 } },
				life = 0.6,
				face = "flat",
				speed = 0.001,
				bright = 2.2,
			}, 1)
			-- the dark layer, laid over the board rather than added to it (so the blow still reads in a lit room)
			Emit.burst(base.Position + Vector3.new(0, 0.4, 0), {
				tex = "VfxMist",
				ramp = Common.shadow(ramp),
				size = { { 0, 3 * small }, { 1, 6.5 * small } },
				alpha = { { 0, 1 }, { 0.25, 0.55 }, { 0.75, 0.62 }, { 1, 1 } },
				life = { 1.6, 2.2 },
				speed = { 0.3, 1.1 },
				spread = { 85, 85 },
				rot = { 0, 360 },
				light = 0,
				lit = 0.2,
				z = -1,
			}, 4)
		end
		if options.own then
			Screen.shake(0.9, 0.4)
		end
		local order = 0
		for _, piece in pairs(pieces) do
			local stagger = (order % 4) * 0.045
			order += 1
			at(stagger, function()
				if not piece.model.Parent then
					return
				end
				local from = piece.lean
				colour(piece.parts, PIECE_HOT, PIECE, 0.8)
				Clock.tween(0.34, Ease.inQuad, function(u)
					if not gone and piece.model.Parent then
						piece.lean = from + (-90 - from) * u
						stand(piece, 0)
					end
				end, function()
					if gone or not piece.model.Parent then
						return
					end
					-- (one spray of glass each: all seven land together, so nothing more)
					local tip = piece.foot.Position + piece.outward * (piece.half + piece.tall * 0.75)
					Emit.burst(tip + Vector3.new(0, 0.3, 0), {
						tex = "VfxShards",
						ramp = ramp,
						-- (grows in from nothing and shrinks away as it dies: the effect report's "pops in")
						size = { { 0, 0.15 * small }, { 0.15, 0.55 * small }, { 0.7, 0.4 * small }, { 1, 0 } },
						alpha = { { 0, 1 }, { 0.12, 0.1 }, { 0.75, 0.25 }, { 1, 1 } },
						life = { 0.55, 0.9 },
						speed = { 5, 10 },
						spread = { 50, 50 },
						accel = Vector3.new(0, -34, 0),
						rot = { 0, 360 },
						spin = { -240, 240 },
						light = 0.5,
						bright = 1.5,
					}, 5)
					-- (one hop off the floor and down again)
					Clock.tween(0.2, Ease.linear, function(v)
						if not gone and piece.model.Parent then
							piece.lean = -90 + 9 * math.sin(v * math.pi)
							stand(piece, 0)
						end
					end)
				end)
			end)
		end
		-- red motes lifting off the fallen pieces while he laughs
		local plate = board
		if plate then
			local rising = Emit.point(base * CFrame.new(0, 0.3, 0), Vector3.new(7 * small, 0.1, 7 * small))
			table.insert(made, rising)
			local _, stop = Emit.hold(rising, {
				tex = "VfxSparks",
				ramp = ramp,
				size = { { 0, 0.26 }, { 1, 0.05 } },
				alpha = { { 0, 1 }, { 0.15, 0.1 }, { 0.7, 0.35 }, { 1, 1 } },
				life = { 1.4, 2.4 },
				rate = 14,
				speed = { 0.4, 1.4 },
				accel = Vector3.new(0, 0.8, 0),
				shape = Enum.ParticleEmitterShape.Box,
				bright = 1.6,
			})
			table.insert(stops, stop)
			at(2.2, stop)
		end
	end)
	at(6.9, function()
		local spot = under
		if spot and spot.Parent then
			Clock.tween(0.6, Ease.inOutSine, function(u)
				spot.Brightness = 2 - 1.3 * u
			end)
		end
	end)

	-- As he comes to rest: the pieces sink into the board, and the board goes out from his feet -----------------
	at(LEAVE, function()
		for _, piece in pairs(pieces) do
			fade(piece.parts, 1, 0.6)
			local glow = piece.glow
			if glow then
				Clock.tween(0.6, Ease.outQuad, function(u)
					if glow.Parent then
						glow.FillTransparency = 0.55 + 0.45 * u
						glow.OutlineTransparency = 0.15 + 0.85 * u
					end
				end)
			end
			local foot = piece.foot
			Clock.tween(0.6, Ease.inQuad, function(u)
				if not gone and piece.model.Parent then
					piece.foot = foot - Vector3.new(0, 0.7 * u, 0)
					stand(piece, 0)
				end
			end)
		end
		for _, square in ipairs(squares) do
			at(square.ring * 0.1, function()
				fade({ square.part }, 1, 0.35)
			end)
		end
		local plate = board
		if plate then
			at(0.25, function()
				fade({ plate }, 1, 0.45)
			end)
		end
		pulse(3.2, 0, 0.7)
		local spot = under
		if spot and spot.Parent then
			Clock.tween(0.6, Ease.outQuad, function(u)
				spot.Brightness = 0.7 * (1 - u)
			end)
		end
	end)

	return function()
		if gone then
			return
		end
		gone = true
		for _, cancel in ipairs(waits) do
			cancel()
		end
		for _, stop in ipairs(stops) do
			stop()
		end
		for _, thread in ipairs(threads) do
			thread.holder:Destroy()
		end
		for _, piece in pairs(pieces) do
			if piece.glow then
				piece.glow:Destroy()
			end
		end
		local live: { BasePart } = {}
		for _, part in ipairs(fading) do
			if part.Parent and part.Transparency < 1 then
				table.insert(live, part)
			end
		end
		fade(live, 1, 0.25)
		local spot = under
		if spot then
			spot:Destroy()
		end
		-- (the sparks already out live their lives; then everything goes)
		Clock.after(0.6, function()
			for _, instance in ipairs(made) do
				instance:Destroy()
			end
		end)
	end
end

return Planned
