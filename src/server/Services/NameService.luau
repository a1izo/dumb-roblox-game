-- The secret real names. Pools are fixed; no two players in a match share a first name or a last name, so a correct
-- name always points to one player. The public name is the Roblox username (NameUtil.publicName), so nobody is
-- dealt a real name that a username in the case spells.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local NamePools = require(Shared:WaitForChild("NamePools"))
local NameUtil = require(Shared:WaitForChild("NameUtil"))
local Util = require(Shared:WaitForChild("Util"))

local CharacterService = require(script.Parent.CharacterService)
local Match = require(script.Parent.Match)

local NameService = {}

function NameService.assign()
	local firsts = Util.shuffle(table.clone(NamePools.FIRST_NAMES), Match.rng)
	local lasts = Util.shuffle(table.clone(NamePools.LAST_NAMES), Match.rng)
	-- (the display name too: the lobby shows it over the head before the case)
	local shown = {}
	for i, ps in ipairs(Match.list) do
		shown[i] = { ps.publicName, ps.player.DisplayName }
	end
	local dealt = NameUtil.dealRealNames(firsts, lasts, shown)
	for i, ps in ipairs(Match.list) do
		ps.first = dealt[i].first
		ps.last = dealt[i].last
		ps.realName = NameUtil.fullName(ps.first, ps.last)
		CharacterService.setDisplayName(ps.player, ps.publicName)
	end
end

return NameService
