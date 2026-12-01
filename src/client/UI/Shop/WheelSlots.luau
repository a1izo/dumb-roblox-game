--!strict
-- The wheel's slots under an emote you own (Shared/EmoteWheel), in the inventory's and the shop's Your look: numbered
-- buttons, the slot holding this emote lit, four in a row, or twelve in two rows of six with More Emotes. A click puts
-- the emote in that slot (the one that was there waits on the Emotes page), a click on the lit one takes it off.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EmoteWheel = require(Shared:WaitForChild("EmoteWheel"))
local Net = require(Shared:WaitForChild("Net"))

local Kit = require(script.Parent.Parent.Kit)

local ProfileRequest = Net.event("ProfileRequest")

local WheelSlots = {}

local PER_ROW = 6
local GAP = 4

-- Builds the buttons into `parent`, as wide as it, `rowHeight` a row. `pressed` is called with the slot's own state
-- (whether it held this emote) before the server is asked. Returns the note for under the buttons and their height.
function WheelSlots.build(
	parent: Instance,
	profile: any,
	emote: string,
	rowHeight: number,
	pressed: ((boolean) -> ())?
): (string, number)
	local count = EmoteWheel.count(profile.passes)
	local at = EmoteWheel.slotOf(profile.emoteWheel, emote, count)
	local perRow = math.min(count, PER_ROW)
	local rows = math.ceil(count / perRow)
	local height = rows * rowHeight + (rows - 1) * GAP
	local block = Kit.frame({ Name = "Wheel", Size = UDim2.new(1, 0, 0, height), Parent = parent })
	for index = 1, count do
		local column = (index - 1) % perRow
		local row = math.floor((index - 1) / perRow)
		local here = index == at
		Kit.button({
			text = tostring(index),
			variant = if here then "primary" else "secondary",
			size = "s",
			Position = UDim2.new(column / perRow, column * GAP / perRow, 0, row * (rowHeight + GAP)),
			Size = UDim2.new(1 / perRow, -GAP * (perRow - 1) / perRow, 0, rowHeight),
			Parent = block,
		}, function()
			if pressed then
				pressed(here)
			end
			ProfileRequest:FireServer({ action = "emoteWheel", slot = index, emote = if here then "" else emote })
		end)
	end
	return if at then string.format("In slot %d. Click it again to remove.", at) else "Pick a wheel slot.", height
end

return WheelSlots
