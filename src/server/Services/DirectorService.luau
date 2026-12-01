-- The private-server Director: whoever owns a private (VIP) server of the game can set phase times and maps in it
-- between matches, free (the owner, 2026-11-30: no pass). Everyone in the server is told when the rules change, since
-- custom rules only pay participation rewards.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Net = require(Shared:WaitForChild("Net"))
local SettingsSchema = require(Shared:WaitForChild("SettingsSchema"))

local Match = require(script.Parent.Match)
local RateLimit = require(script.Parent.RateLimit)
local ServerSettings = require(script.Parent.ServerSettings)

local PrivateServerRemote = Net.event("PrivateServer")

local DirectorService = {}

local function canDirect(player: Player): boolean
	return ServerSettings.isVipServer and player.UserId == ServerSettings.ownerId
end

local function payload(player: Player)
	return {
		action = "state",
		vip = ServerSettings.isVipServer,
		canEdit = canDirect(player),
		custom = ServerSettings.isCustom(),
		settings = ServerSettings.get(),
	}
end

local function broadcast()
	for _, player in ipairs(Players:GetPlayers()) do
		PrivateServerRemote:FireClient(player, payload(player))
	end
end

local function onRequest(player: Player, request)
	if type(request) ~= "table" or not RateLimit.allow(player, "director", 0.5) then
		return
	end
	if request.action == "get" then
		PrivateServerRemote:FireClient(player, payload(player))
	elseif request.action == "set" then
		if not canDirect(player) then
			return
		end
		if Match.active then
			Match.notify(player, "Change rules between matches.", "bad")
			return
		end
		ServerSettings.set(request.settings)
		broadcast()
		if ServerSettings.isCustom() then
			for _, other in ipairs(Players:GetPlayers()) do
				Match.notify(other, "Custom rules on. Rewards are reduced.", "info")
			end
		end
	elseif request.action == "reset" and canDirect(player) and not Match.active then
		ServerSettings.set(SettingsSchema.defaults())
		broadcast()
	end
end

function DirectorService.init()
	PrivateServerRemote.OnServerEvent:Connect(onRequest)
	Players.PlayerAdded:Connect(function(player)
		task.delay(2, function()
			if player.Parent == Players then
				PrivateServerRemote:FireClient(player, payload(player))
			end
		end)
	end)
end

return DirectorService
