--!strict
-- The match's clock and the lobby's, heard: the last ten seconds of a round tick, and the lobby counts down to its start.
-- And the street's people: a murmur of talk that grows with how many of Tokyo's crowd are around the camera.

local TweenService = game:GetService("TweenService")

local ClientState = require(script.Parent.Parent.ClientState) :: any
local UiSound = require(script.Parent.Parent.UI.Core.UiSound)
local Crowd = require(script.Parent.Parent.World.Crowd) :: any
local Sfx = require(script.Parent.Sfx)

local Moments = {}

local LAST = 10
local TIMED = { Investigation = true, Meeting = true, Vote = true }

local MURMUR_REACH = 70 -- studs around the camera
local MURMUR_FULL = 14 -- this many people near make the full murmur

local murmur: Sound? = nil
local murmurFull = 1

local function talk()
	local camera = workspace.CurrentCamera
	local near = if camera then Crowd.near(camera.CFrame.Position, MURMUR_REACH) else 0
	if near == 0 and not murmur then
		return
	end
	if not murmur then
		murmur = Sfx.play("mapCrowd", { group = "Outdoor", looped = true })
		if not murmur then
			return
		end
		murmurFull = murmur.Volume
		murmur.Volume = 0
	end
	local sound = murmur :: Sound
	TweenService:Create(sound, TweenInfo.new(1), { Volume = murmurFull * math.min(1, near / MURMUR_FULL) }):Play()
end

local lastSecond = -1
local lastCount: number? = nil

function Moments.init()
	task.spawn(function()
		while true do
			task.wait(0.1)
			local seconds = -1
			if TIMED[ClientState.phase()] and (ClientState.isParticipant() or ClientState.isWatching()) then
				seconds = math.ceil(ClientState.timeLeft())
			end
			if seconds ~= lastSecond then
				lastSecond = seconds
				if seconds >= 1 and seconds <= LAST then
					UiSound.play("lastSeconds")
				end
			end
		end
	end)
	task.spawn(function()
		while true do
			task.wait(1)
			talk()
		end
	end)
	ClientState.LobbyChanged:Connect(function()
		local lobby = ClientState.lobby
		local count = if type(lobby) == "table" and type(lobby.countdown) == "number" then lobby.countdown else nil
		if count and count ~= lastCount and count <= LAST and not ClientState.isParticipant() then
			UiSound.play("countTick")
		end
		lastCount = count
	end)
end

return Moments
