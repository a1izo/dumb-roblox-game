--!strict
-- The death slots under a custom death you own (Shared/DeathLoadout), in the shop's Your look and the inventory:
-- numbered buttons, the slot holding this death lit, four in a row, or eight in two rows with Mass Murderer. A click
-- puts the death in that slot (the one that was there leaves the loadout), a click on the lit one takes it out.
-- Diavolo writes from them in a case.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Cosmetics = require(Shared:WaitForChild("Cosmetics"))
local DeathLoadout = require(Shared:WaitForChild("DeathLoadout"))
local Net = require(Shared:WaitForChild("Net"))

local Kit = require(script.Parent.Parent.Kit)

local ShopRequest = Net.event("ShopRequest")

local DeathSlots = {}

local PER_ROW = 4
local GAP_BETWEEN = 4

-- A card's chip for a death in a slot ("Slot 2"), or nil when it is in none.
function DeathSlots.chip(profile: any, item: Cosmetics.Item): { text: string, filled: boolean }?
	local at = if profile
		then DeathLoadout.slotOf(profile.deathLoadout, item.id, DeathLoadout.count(profile.passes))
		else nil
	return if at then { text = "Slot " .. at, filled = true } else nil
end

-- Builds the buttons into `parent`, starting `from` of the way across it (0 to 1) with `gap` pixels between, a row as
-- tall as `rowHeight` (without one, the parent's height, as one row). Returns the note for under them and the height
-- they take (0 without a `rowHeight`).
function DeathSlots.build(
	parent: Instance,
	profile: any,
	item: Cosmetics.Item,
	from: number,
	gap: number,
	rowHeight: number?
): (string, number)
	local count = DeathLoadout.count(profile.passes)
	local at = DeathLoadout.slotOf(profile.deathLoadout, item.id, count)
	local rows = math.ceil(count / PER_ROW)
	local height = if rowHeight then rows * rowHeight + (rows - 1) * GAP_BETWEEN else 0
	local block = Kit.frame({
		Name = "DeathSlots",
		Position = UDim2.new(from, if from > 0 then gap / 2 else 0, 0, 0),
		Size = UDim2.new(1 - from, if from > 0 then -gap / 2 else 0, if rowHeight then 0 else 1, height),
		Parent = parent,
	})
	for index = 1, count do
		local column = (index - 1) % PER_ROW
		local row = math.floor((index - 1) / PER_ROW)
		local here = index == at
		Kit.button({
			text = tostring(index),
			variant = if here then "primary" else "secondary",
			size = "s",
			Position = UDim2.new(
				column / PER_ROW,
				column * GAP_BETWEEN / PER_ROW,
				if rowHeight then 0 else row / rows,
				if rowHeight then row * (rowHeight + GAP_BETWEEN) else 0
			),
			Size = UDim2.new(
				1 / PER_ROW,
				-GAP_BETWEEN * (PER_ROW - 1) / PER_ROW,
				if rowHeight then 0 else 1 / rows,
				if rowHeight then rowHeight else 0
			),
			Parent = block,
		}, function()
			ShopRequest:FireServer({ action = "deathSlot", itemId = item.id, slot = index, clear = here })
		end)
	end
	return if at then string.format("In slot %d. Click it again to remove.", at) else "Pick a death slot.", height
end

return DeathSlots
