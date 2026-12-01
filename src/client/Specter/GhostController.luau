-- Being a Specter on this client: flying (camera-relative, up and down, straight through
-- walls) and the real names of the living when the server says you may see them.
-- Spectators from the lobby fly the same way, and get nothing else.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Bindings = require(Shared:WaitForChild("Bindings"))
local Create = require(Shared:WaitForChild("Create"))
local Net = require(Shared:WaitForChild("Net"))

local ClientState = require(script.Parent.Parent.ClientState)
local Characters = require(script.Parent.Parent.Characters)

local GhostRemote = Net.event("Ghost")
local LocalPlayer = Players.LocalPlayer
local playerGui = LocalPlayer:WaitForChild("PlayerGui")

local GhostController = {}

local SPEED = 26
local LIFT = 18

local flight: { velocity: LinearVelocity, align: AlignOrientation, attachment: Attachment }? = nil
local touchLift = 0
local nameTags: { [number]: BillboardGui } = {}
local names: { [string]: string } = {}

-- Touch buttons in the Specter HUD hold these: 1 = up, -1 = down, 0 = neither.
function GhostController.setTouchLift(value: number)
	touchLift = value
end

local function ownHumanoid(): Humanoid?
	local character = LocalPlayer.Character
	return if character then character:FindFirstChildOfClass("Humanoid") else nil
end

local function stopFlight()
	if flight then
		flight.velocity:Destroy()
		flight.align:Destroy()
		flight.attachment:Destroy()
		flight = nil
	end
end

local function startFlight(character: Model)
	stopFlight()
	local root = character:FindFirstChild("HumanoidRootPart")
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not root or not root:IsA("BasePart") or not humanoid then
		return
	end
	humanoid.PlatformStand = true
	local attachment = Create("Attachment", { Name = "SpecterFlight", Parent = root })
	local velocity = Create("LinearVelocity", {
		Attachment0 = attachment,
		RelativeTo = Enum.ActuatorRelativeTo.World,
		MaxForce = 1e6,
		VectorVelocity = Vector3.zero,
		Parent = root,
	})
	local align = Create("AlignOrientation", {
		Attachment0 = attachment,
		Mode = Enum.OrientationAlignmentMode.OneAttachment,
		MaxTorque = 1e6,
		Responsiveness = 18,
		CFrame = root.CFrame - root.Position,
		Parent = root,
	})
	flight = { velocity = velocity, align = align, attachment = attachment }
end

-- Whether any key of a flight action is held (the player's own keys or the defaults, Shared/Bindings).
local function held(id: string): boolean
	local profile = ClientState.profile
	local saved = profile and profile.keybinds or nil
	for _, platform in ipairs(Bindings.PLATFORMS) do
		for _, name in ipairs(Bindings.keys(id, platform, saved)) do
			local ok, key = pcall(function()
				return (Enum.KeyCode :: any)[name]
			end)
			if ok and key then
				if platform == "gamepad" then
					if UserInputService:IsGamepadButtonDown(Enum.UserInputType.Gamepad1, key) then
						return true
					end
				elseif UserInputService:IsKeyDown(key) then
					return true
				end
			end
		end
	end
	return false
end

local function lift(): number
	local up = held("flyUp")
	local down = held("flyDown")
	local value = touchLift
	if up then
		value = 1
	elseif down then
		value = -1
	end
	return value
end

local function steer()
	local current = flight
	local humanoid = ownHumanoid()
	local camera = workspace.CurrentCamera
	if not current or not humanoid or not camera then
		return
	end
	-- While following someone the ghost waits where it is.
	if camera.CameraSubject ~= humanoid then
		current.velocity.VectorVelocity = Vector3.zero
		return
	end
	local move = humanoid.MoveDirection
	local velocity = Vector3.new(move.X, 0, move.Z) * SPEED + Vector3.new(0, lift() * LIFT, 0)
	current.velocity.VectorVelocity = velocity
	local look = camera.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	if flat.Magnitude > 0.01 then
		current.align.CFrame = CFrame.lookAt(Vector3.zero, flat.Unit)
	end
end

-- Real names ----------------------------------------------------------------------------------

local function clearNames()
	for _, tag in pairs(nameTags) do
		tag:Destroy()
	end
	nameTags = {}
end

local function refreshNameTags()
	clearNames()
	if not ClientState.isSpecter() then
		return
	end
	for key, realName in pairs(names) do
		local userId = tonumber(key)
		local character = Characters.byUserId(userId)
		local head = if character then character:FindFirstChild("Head") else nil
		if userId and head and head:IsA("BasePart") then
			local gui = Create("BillboardGui", {
				Name = "SpecterSight",
				Adornee = head,
				AlwaysOnTop = true,
				LightInfluence = 0,
				MaxDistance = 90,
				Size = UDim2.fromOffset(220, 26),
				StudsOffset = Vector3.new(0, 4.2, 0),
				ResetOnSpawn = false,
				Parent = playerGui,
			})
			Create("TextLabel", {
				BackgroundTransparency = 1,
				Size = UDim2.fromScale(1, 1),
				Text = string.upper(realName),
				TextColor3 = Color3.fromRGB(244, 245, 247),
				TextStrokeColor3 = Color3.fromRGB(8, 9, 11),
				TextStrokeTransparency = 0.3,
				TextScaled = true,
				FontFace = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.Bold),
				Parent = gui,
			})
			nameTags[userId] = gui
		end
	end
end

local function onGhost(payload)
	if type(payload) ~= "table" then
		return
	end
	if payload.action == "names" and type(payload.names) == "table" then
		names = payload.names
		refreshNameTags()
	end
end

local function onCharacter(character: Model)
	stopFlight()
	local function check()
		local ghost = character:GetAttribute("Specter") or character:GetAttribute("Spectator")
		if ghost and character == LocalPlayer.Character and not flight then
			startFlight(character)
		end
	end
	character:GetAttributeChangedSignal("Specter"):Connect(check)
	character:GetAttributeChangedSignal("Spectator"):Connect(check)
	check()
end

function GhostController.init()
	GhostRemote.OnClientEvent:Connect(onGhost)
	LocalPlayer.CharacterAdded:Connect(onCharacter)
	if LocalPlayer.Character then
		onCharacter(LocalPlayer.Character)
	end
	RunService.RenderStepped:Connect(function()
		if flight then
			steer()
		end
	end)
	ClientState.PhaseChanged:Connect(function()
		if not ClientState.isSpecter() and not ClientState.isAway() then
			names = {}
			clearNames()
		end
	end)
	-- Name tags follow respawns of the living.
	ClientState.PublicChanged:Connect(function()
		if next(names) ~= nil then
			refreshNameTags()
		end
	end)
end

return GhostController
