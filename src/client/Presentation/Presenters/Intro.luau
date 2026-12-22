-- "Case opening": the map's own intro, made in Blender (art/scripts/cinema/shots/intro_*.py), with the case card writing
-- itself in over it. (A plain Luau opening for maps without one left the game on 2026-12-22: every map has its own.)

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Terms = require(Shared:WaitForChild("Terms"))

local ClientState = require(script.Parent.Parent.Parent.ClientState)
local Cinema = require(script.Parent.Parent.Cinema)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)

return function(cue)
	-- Players in the case and spectators watching it (the cues carry only public things).
	if not (ClientState.isParticipant() or ClientState.isWatching()) then
		return
	end
	local data = cue.data
	if type(data.shot) ~= "string" or not ShotPlayer.exists(data.shot) then
		return
	end
	local mapName = if type(data.mapName) == "string" then data.mapName else ""
	local caseNumber = tonumber(data.caseNumber) or 0
	local count = tonumber(data.playerCount) or #ClientState.public.players
	ShotPlayer.play(data.shot, {
		at = cue.at,
		cast = if type(data.cast) == "table" then data.cast else {},
		onCard = function(key)
			if key ~= "case" then
				return nil
			end
			return Cinema.card({
				kicker = string.format("Case %04d", caseNumber),
				title = mapName,
				subtitle = Terms.f("{count} suspects. One of them is {hand}.", { count = count }),
				typewriter = true,
				y = 0.7,
			})
		end,
	})
end
