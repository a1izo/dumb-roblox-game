--!strict
-- HQ's roller blinds, the ones pulled part-way down at the curtain wall, sway a little in the draught off the glass
-- (graphics plan, phase 13, the blinds that were baked into the meshes): SceneBuilder makes each as a thin cloth part
-- tagged LMapBlind and this tilts it a degree or so about its top edge, with the wind's own gusts. Only the nearest
-- few within reach move, the rest hang where they were built. Under Reduce motion they hang still.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local LifePatterns = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("LifePatterns"))
local Util = require(script.Parent.Util)

local Blinds = {}

local TAG = "LMapBlind"
local AMP = math.rad(1.4) -- the widest tilt
local PERIOD = 6.5
local REACH = 60
local MOST = 14
local PICK = 0.5

type Piece = { part: BasePart, offset: CFrame } -- the hem's bar and the cord
type Item = { part: BasePart, pieces: { Piece }, base: CFrame, hinge: CFrame, phase: number, moved: boolean, at: Vector3 }

local function put(item: Item, cframe: CFrame)
	if item.part.Parent then
		item.part.CFrame = cframe
		for _, piece in ipairs(item.pieces) do
			piece.part.CFrame = cframe * piece.offset
		end
	end
end

function Blinds.build(index: Util.Index, _mapId: string): Util.Built?
	local items: { Item } = {}
	for _, part in ipairs(CollectionService:GetTagged(TAG)) do
		if part:IsA("BasePart") and index.map:IsAncestorOf(part) then
			local pieces: { Piece } = {}
			for _, child in ipairs(part:GetChildren()) do
				if child:IsA("BasePart") then
					table.insert(pieces, { part = child, offset = part.CFrame:ToObjectSpace(child.CFrame) })
				end
			end
			table.insert(items, {
				part = part,
				pieces = pieces,
				base = part.CFrame,
				hinge = CFrame.new(0, part.Size.Y / 2, 0), -- the top edge, in the part's own space
				phase = LifePatterns.phaseOf(part.Position.X, part.Position.Z, 6.28),
				moved = false,
				at = part.Position,
			})
		end
	end
	if #items == 0 then
		return nil
	end
	local active: { Item } = {}
	local pickedAt = -math.huge

	local function pick(eye: Vector3)
		local near: { { item: Item, d: number } } = {}
		for _, item in ipairs(items) do
			local d = (item.at - eye).Magnitude
			if d <= REACH then
				table.insert(near, { item = item, d = d })
			elseif item.moved then
				item.moved = false
				put(item, item.base)
			end
		end
		table.sort(near, function(a, b)
			return a.d < b.d
		end)
		table.clear(active)
		for i, entry in ipairs(near) do
			if i <= MOST then
				table.insert(active, entry.item)
			elseif entry.item.moved then
				entry.item.moved = false
				put(entry.item, entry.item.base)
			end
		end
	end

	return {
		step = function(env: Util.Env)
			if env.now - pickedAt >= PICK then
				pickedAt = env.now
				pick(env.eye)
			end
			local gust = LifePatterns.gust(env.now)
			for _, item in ipairs(active) do
				if env.reduced then
					if item.moved then
						item.moved = false
						put(item, item.base)
					end
				else
					local tilt = AMP * gust * LifePatterns.sway(env.now, PERIOD, item.phase)
					item.moved = true
					put(item, item.base * item.hinge * CFrame.Angles(tilt, 0, 0) * item.hinge:Inverse())
				end
			end
		end,
		destroy = function()
			for _, item in ipairs(items) do
				if item.moved then
					put(item, item.base)
				end
			end
		end,
	}
end

local kind: Util.Kind = { name = "blinds", maps = { "TaskForceHQ" }, build = Blinds.build }
return kind
