-- The Oculus deal, seen only by the Muerto who takes it: the scene EyesDeal (art/scripts/cinema/shots/eyes_deal.py). In the
-- shrine, alone, they put their face into the Deathsinger, and one eye comes back red. The server holds them where they
-- stand until it is over (Services/EyesService); it breaks off when a meeting is called or somebody dies.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Terms = require(Shared:WaitForChild("Terms"))

local Kit = require(script.Parent.Parent.Parent.UI.Kit)
local Mixer = require(script.Parent.Parent.Parent.Audio.Mixer)
local ClientState = require(script.Parent.Parent.Parent.ClientState)
local LightingController = require(script.Parent.Parent.Parent.World.LightingController)
local Cinema = require(script.Parent.Parent.Cinema)
local CueRouter = require(script.Parent.Parent.CueRouter)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)

local C = Kit.color
local LocalPlayer = Players.LocalPlayer

local broken = false
CueRouter.register("death", function()
	broken = true
end)

return function(cue)
	local data = cue.data
	broken = false
	local phase = ClientState.phase()
	Mixer.duck("eyes", true)
	-- (the shrine in its own dark, not in the light of the map they stand on: changed behind the scene's black opening)
	task.spawn(function()
		Cinema.waitUntil(cue.at - 1)
		LightingController.hold("RoomScene")
	end)
	ShotPlayer.play("EyesDeal", {
		at = cue.at,
		cast = { self = LocalPlayer.UserId },
		stop = function()
			return broken or ClientState.phase() ~= phase
		end,
		onCard = function(key)
			if key ~= "deal" then
				return nil
			end
			local seconds = tonumber(data.lifespan) or 90
			return Cinema.card({
				kicker = "Deal made",
				title = Terms.f("{EYES}"),
				subtitle = string.format("You read names from afar. You die in %d seconds.", math.floor(seconds + 0.5)),
				color = C.void,
				textColor = C.red,
				y = 0.8,
			})
		end,
	})
	-- (broken off by a death, whose own scene starts in a moment: only the cut between the two is covered)
	Cinema.homeInBlack(nil, if broken then 0.3 else nil)
	LightingController.hold(nil)
	Mixer.duck("eyes", false)
end
