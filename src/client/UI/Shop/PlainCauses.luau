--!strict
-- The three plain causes of death as switches (Shared/DeathLoadout): everyone's choice, beside the death slots in the
-- shop's Your look and the inventory. A lit one is in your Manual; a click takes it out or puts it back. The last one
-- cannot be taken out while no custom death is equipped, since the Manual keeps one cause.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Cosmetics = require(Shared:WaitForChild("Cosmetics"))
local DeathLoadout = require(Shared:WaitForChild("DeathLoadout"))
local Net = require(Shared:WaitForChild("Net"))

local Kit = require(script.Parent.Parent.Kit)

local ShopRequest = Net.event("ShopRequest")

local C = Kit.color

local PlainCauses = {}

local LABEL_HEIGHT = 22
local GAP = 4
-- (each switch's share of the row, by how long its word is)
local SHARE = { 0.4, 0.3, 0.3 }

-- How many custom deaths the profile can write now (as the server counts them: equipped and owned).
local function customCount(profile: any, owns: (Cosmetics.Item) -> boolean): number
	return #DeathLoadout.usable(profile.deathLoadout, owns, DeathLoadout.count(profile.passes))
end

-- Builds the line and the switches into `parent`, the switches `rowHeight` tall. `owns` is the screen's ownership
-- rule. Returns the height taken.
function PlainCauses.build(parent: Instance, profile: any, owns: (Cosmetics.Item) -> boolean, rowHeight: number): number
	local height = LABEL_HEIGHT + GAP + rowHeight
	local block = Kit.frame({ Name = "PlainCauses", Size = UDim2.new(1, 0, 0, height), Parent = parent })
	Kit.label({
		Text = "Plain causes in your Manual",
		size = "small",
		color = C.dim,
		TextWrapped = false,
		AutomaticSize = Enum.AutomaticSize.None,
		Size = UDim2.new(1, 0, 0, LABEL_HEIGHT),
		Parent = block,
	})
	local custom = customCount(profile, owns)
	local held = DeathLoadout.plain(profile.removedCauses, custom)
	local left = 0
	for index, cause in ipairs(Config.DEATH_CAUSES) do
		local on = table.find(held, cause) ~= nil
		local share = SHARE[index] or 1 / #Config.DEATH_CAUSES
		local button = Kit.button({
			Name = "Cause" .. index,
			text = cause,
			variant = if on then "primary" else "secondary",
			size = "s",
			upper = false,
			Position = UDim2.new(left, if index > 1 then GAP / 2 else 0, 0, LABEL_HEIGHT + GAP),
			Size = UDim2.new(share, if index == 2 then -GAP else -GAP / 2, 0, rowHeight),
			Parent = block,
		}, function()
			ShopRequest:FireServer({ action = "cause", cause = cause, on = not on })
		end)
		-- (the last cause the Manual has stays in it)
		if on and custom == 0 and #held == 1 then
			Kit.setEnabled(button, false)
		end
		left += share
	end
	return height
end

return PlainCauses
