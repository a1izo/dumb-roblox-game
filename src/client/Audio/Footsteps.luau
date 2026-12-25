--!strict
-- The sound of walking (2026-12-25): one step each time a stride plants a foot (Anim/LocomotionController.Footfall), by
-- what is underfoot, in place of Roblox's one looped plastic patter for every floor. The map's floors say what they are
-- in their Look attribute (server Maps/SceneBuilder, names from Shared/SceneMaterials). A jump and a landing too.

local Players = game:GetService("Players")

local LocomotionController = require(script.Parent.Parent.Anim.LocomotionController) :: any
local Characters = require(script.Parent.Parent.Characters) :: any
local LightingController = require(script.Parent.Parent.World.LightingController) :: any
local Shelter = require(script.Parent.Parent.World.Shelter) :: any
local Sfx = require(script.Parent.Sfx)

local Footsteps = {}

local HEAR = 60 -- studs: past this a step is not played at all
local STEP_LONGEST = 0.6 -- seconds a step may ring (some library clips hold several steps)
local WEATHER = 0.15 -- how much rain or snow it takes to wet or cover open ground
local ROOF = 90 -- studs up that a roof keeps it off
local OTHERS = 0.8 -- how loud other people's steps are beside your own
-- Roblox's own character sounds that these take the place of.
local STOCK = { Running = true, Jumping = true, Landing = true }

-- What a floor sounds like, by the first word found in its look's name.
local LOOKS: { { any } } = {
	{ "Wet", "stepWet" },
	{ "Puddle", "stepWet" },
	{ "Metal", "stepMetal" },
	{ "Steel", "stepMetal" },
	{ "Grat", "stepMetal" },
	{ "Wood", "stepWood" },
	{ "Tatami", "stepSoft" },
	{ "Carpet", "stepSoft" },
	{ "Rug", "stepSoft" },
	{ "Grass", "stepSoft" },
	{ "Snow", "stepSoft" },
	{ "Dirt", "stepSoft" },
	{ "Soil", "stepSoft" },
	{ "Leaves", "stepSoft" },
	{ "RealmAsh", "stepSoft" },
}
local MATERIALS: { [Enum.Material]: string } = {
	[Enum.Material.Wood] = "stepWood",
	[Enum.Material.WoodPlanks] = "stepWood",
	[Enum.Material.Metal] = "stepMetal",
	[Enum.Material.DiamondPlate] = "stepMetal",
	[Enum.Material.CorrodedMetal] = "stepMetal",
	[Enum.Material.Grass] = "stepSoft",
	[Enum.Material.LeafyGrass] = "stepSoft",
	[Enum.Material.Fabric] = "stepSoft",
	[Enum.Material.Carpet] = "stepSoft",
	[Enum.Material.Snow] = "stepSoft",
	[Enum.Material.Sand] = "stepSoft",
	[Enum.Material.Ground] = "stepSoft",
	[Enum.Material.Mud] = "stepSoft",
}

-- The slot for a floor: its look's name first, then its material.
function Footsteps.slotFor(look: string?, material: Enum.Material?): string
	if look then
		for _, entry in ipairs(LOOKS) do
			if string.find(look, entry[1], 1, true) then
				return entry[2]
			end
		end
		return "stepHard"
	end
	return if material then MATERIALS[material] or "stepHard" else "stepHard"
end

local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude

-- Hard ground under the open sky is wet when it rains and white when it snows, whatever the floor is made of.
local function weathered(slot: string, at: Vector3): string
	if slot ~= "stepHard" then
		return slot
	end
	local preset = LightingController.preset()
	if preset.rain < WEATHER and preset.snow < WEATHER then
		return slot
	end
	local open = Shelter.index():above(at) < 0.5
		and workspace:Raycast(at, Vector3.new(0, ROOF, 0), Shelter.rayParams()) == nil
	if not open then
		return slot
	end
	return if preset.rain >= WEATHER then "stepWet" else "stepSoft"
end

local function floorUnder(character: Model, root: BasePart): string
	rayParams.FilterDescendantsInstances = { character }
	local hit = workspace:Raycast(root.Position, Vector3.new(0, -8, 0), rayParams)
	if not hit then
		return "stepHard"
	end
	local look = hit.Instance:GetAttribute("Look")
	local slot = Footsteps.slotFor(if type(look) == "string" then look else nil, hit.Material)
	return weathered(slot, root.Position)
end

local function play(character: Model, slot: string, volume: number)
	local root = character:FindFirstChild("HumanoidRootPart")
	local camera = workspace.CurrentCamera
	if not root or not root:IsA("BasePart") or not camera then
		return
	end
	if (root.Position - camera.CFrame.Position).Magnitude > HEAR then
		return
	end
	local own = character == Players.LocalPlayer.Character
	local sound = Sfx.play(slot, {
		parent = root,
		volume = volume * (if own then 1 else OTHERS),
		pitch = 0.93 + math.random() * 0.14,
	})
	if sound then
		sound.RollOffMode = Enum.RollOffMode.InverseTapered
		sound.RollOffMinDistance = 8
		sound.RollOffMaxDistance = HEAR
		task.delay(STEP_LONGEST, function()
			if sound.Parent then
				sound:Destroy()
			end
		end)
	end
end

local function hush(root: Instance)
	local function quiet(item: Instance)
		if item:IsA("Sound") and STOCK[item.Name] then
			item.Volume = 0
		end
	end
	for _, item in ipairs(root:GetChildren()) do
		quiet(item)
	end
	root.ChildAdded:Connect(quiet)
end

local function watch(character: Model)
	local root = character:WaitForChild("HumanoidRootPart", 10)
	local humanoid = character:WaitForChild("Humanoid", 10)
	if not root or not humanoid or not humanoid:IsA("Humanoid") then
		return
	end
	hush(root)
	humanoid.StateChanged:Connect(function(_, state)
		if state == Enum.HumanoidStateType.Jumping then
			play(character, "moveJump", 0.6)
		elseif state == Enum.HumanoidStateType.Landed then
			play(character, "moveLand", 0.8)
		end
	end)
end

function Footsteps.init()
	Characters.each(function(character: Model)
		task.spawn(watch, character)
	end)
	LocomotionController.Footfall:Connect(function(character: Model)
		-- (a ghost makes no sound)
		if character:GetAttribute("Specter") ~= nil then
			return
		end
		local root = character:FindFirstChild("HumanoidRootPart")
		if not root or not root:IsA("BasePart") then
			return
		end
		local flat = root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)
		play(character, floorUnder(character, root), math.clamp(flat.Magnitude / 16, 0.35, 1))
	end)
end

return Footsteps
