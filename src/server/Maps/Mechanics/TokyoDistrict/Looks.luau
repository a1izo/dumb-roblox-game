-- The Tokyo crowd's bodies: CrowdLooks.COUNT R6 rigs built once per server, dressed as civilians (painted clothes and
-- faces, catalog hair, sometimes a bag or an umbrella; never the players' suit) and kept in
-- ReplicatedStorage.LCrowd, never in the world: every client clones them for the walkers it draws. Roblox builds each
-- rig from a description; when it cannot (no web access in a test), a plain rig is put together by hand instead.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Create = require(Shared:WaitForChild("Create"))
local CrowdLooks = require(Shared:WaitForChild("CrowdLooks"))

local Services = script.Parent.Parent.Parent.Parent:WaitForChild("Services")
local CharacterService = require(Services:WaitForChild("CharacterService"))
local CrispAccessories = require(Services:WaitForChild("CrispAccessories"))

local Looks = {}

Looks.FOLDER = "LCrowd"

local LIMBS = { "HeadColor", "LeftArmColor", "RightArmColor", "LeftLegColor", "RightLegColor", "TorsoColor" }

-- R6 by hand: the six parts and the six joints PoseController moves.
local function plainRig(skin: Color3): Model
	local model = Instance.new("Model")
	local function part(name: string, size: Vector3, at: Vector3): Part
		return Create("Part", {
			Name = name,
			Size = size,
			Color = skin,
			Material = Enum.Material.SmoothPlastic,
			CFrame = CFrame.new(at),
			TopSurface = Enum.SurfaceType.Smooth,
			BottomSurface = Enum.SurfaceType.Smooth,
			Parent = model,
		})
	end
	local root = part("HumanoidRootPart", Vector3.new(2, 2, 1), Vector3.new(0, 3, 0))
	root.Transparency = 1
	local torso = part("Torso", Vector3.new(2, 2, 1), Vector3.new(0, 3, 0))
	local head = part("Head", Vector3.new(2, 1, 1), Vector3.new(0, 4.5, 0))
	Create("SpecialMesh", { MeshType = Enum.MeshType.Head, Scale = Vector3.new(1.25, 1.25, 1.25), Parent = head })
	Create(
		"Decal",
		{ Name = "face", Texture = "rbxasset://textures/face.png", Face = Enum.NormalId.Front, Parent = head }
	)
	local limb = Vector3.new(1, 2, 1)
	local rightArm = part("Right Arm", limb, Vector3.new(1.5, 3, 0))
	local leftArm = part("Left Arm", limb, Vector3.new(-1.5, 3, 0))
	local rightLeg = part("Right Leg", limb, Vector3.new(0.5, 1, 0))
	local leftLeg = part("Left Leg", limb, Vector3.new(-0.5, 1, 0))
	local function joint(name: string, home: BasePart, moved: BasePart, c0: CFrame, c1: CFrame)
		Create("Motor6D", { Name = name, Part0 = home, Part1 = moved, C0 = c0, C1 = c1, Parent = home })
	end
	local up = CFrame.new(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0)
	local right = CFrame.new(0, 0, 0, 0, 0, 1, 0, 1, 0, -1, 0, 0)
	local left = CFrame.new(0, 0, 0, 0, 0, -1, 0, 1, 0, 1, 0, 0)
	joint("RootJoint", root, torso, up, up)
	joint("Neck", torso, head, CFrame.new(0, 1, 0) * up, CFrame.new(0, -0.5, 0) * up)
	joint("Right Shoulder", torso, rightArm, CFrame.new(1, 0.5, 0) * right, CFrame.new(-0.5, 0.5, 0) * right)
	joint("Left Shoulder", torso, leftArm, CFrame.new(-1, 0.5, 0) * left, CFrame.new(0.5, 0.5, 0) * left)
	joint("Right Hip", torso, rightLeg, CFrame.new(1, -1, 0) * right, CFrame.new(0.5, 1, 0) * right)
	joint("Left Hip", torso, leftLeg, CFrame.new(-1, -1, 0) * left, CFrame.new(-0.5, 1, 0) * left)
	Create("Humanoid", { RigType = Enum.HumanoidRigType.R6, Parent = model })
	model.PrimaryPart = root
	model:SetAttribute("Plain", true)
	return model
end

local function rigFor(look: CrowdLooks.Look): Model
	local description = Instance.new("HumanoidDescription")
	for _, key in ipairs(LIMBS) do
		(description :: any)[key] = look.skin
	end
	description.HairAccessory = tostring(look.hair)
	local ok, model = pcall(function()
		return Players:CreateHumanoidModelFromDescription(description, Enum.HumanoidRigType.R6)
	end)
	if ok and model then
		return model
	end
	return plainRig(look.skin)
end

local function block(size: Vector3, colour: Color3, cf: CFrame): Part
	return Create("Part", { Size = size, Color = colour, Material = Enum.Material.SmoothPlastic, CFrame = cf })
end

-- Plain dark hair from a few blocks over the head, only for a body that came without its catalog hair.
local function hair(character: Model)
	if character:FindFirstChildWhichIsA("Accessory") then
		return
	end
	CharacterService.attachBuiltTo(character, "LCrowdHair", { "Head" }, function(anchor: CFrame)
		local colour = Color3.fromRGB(28, 24, 24)
		return {
			block(Vector3.new(1.3, 0.34, 1.3), colour, anchor * CFrame.new(0, 0.5, 0.02)),
			block(Vector3.new(1.3, 0.6, 0.3), colour, anchor * CFrame.new(0, 0.2, 0.52)),
			block(Vector3.new(1.2, 0.2, 0.2), colour, anchor * CFrame.new(0, 0.42, -0.56)),
		}
	end)
end

-- The painted clothes and face. Paint lies on the body itself, so a body never comes through its clothes.
local function dress(character: Model, look: CrowdLooks.Look)
	for _, item in ipairs(character:GetChildren()) do
		if item:IsA("Shirt") or item:IsA("Pants") or item:IsA("ShirtGraphic") then
			item:Destroy()
		end
	end
	Create("Shirt", { ShirtTemplate = "rbxassetid://" .. look.top, Parent = character })
	Create("Pants", { PantsTemplate = "rbxassetid://" .. look.legs, Parent = character })
	local head = character:FindFirstChild("Head")
	if head then
		for _, item in ipairs(head:GetChildren()) do
			if item:IsA("Decal") then
				item:Destroy()
			end
		end
		Create("Decal", {
			Name = "face",
			Texture = "rbxassetid://" .. look.face,
			Face = Enum.NormalId.Front,
			Parent = head,
		})
	end
end

-- A backpack on the back, its two straps lying on the chest and over the shoulders (all on the torso, so nothing moves
-- against anything).
local function pack(character: Model, colour: Color3)
	CharacterService.attachBuiltTo(character, "LCarried", { "Torso" }, function(anchor: CFrame)
		local parts = {}
		local dark, metal = colour:Lerp(Color3.new(), 0.35), Color3.fromRGB(150, 150, 154)
		local function add(size: Vector3, col: Color3, at: CFrame, material: Enum.Material?): Part
			local item = block(size, col, anchor * at)
			item.Material = material or Enum.Material.Fabric
			table.insert(parts, item)
			return item
		end
		local function roll(length: number, thick: number, col: Color3, at: CFrame)
			local item = add(Vector3.new(length, thick, thick), col, at)
			item.Shape = Enum.PartType.Cylinder
		end
		local upright = CFrame.Angles(0, 0, math.rad(90))
		-- the bag: a flat back, round shoulders and sides, a pocket with a zip
		add(Vector3.new(1.0, 1.2, 0.5), colour, CFrame.new(0, 0, 0.76))
		add(Vector3.new(1.4, 1.0, 0.42), colour, CFrame.new(0, -0.1, 0.72))
		roll(1.0, 0.5, colour, CFrame.new(0, 0.6, 0.76))
		roll(1.0, 0.5, colour, CFrame.new(0, -0.6, 0.76))
		for _, side in ipairs({ -1, 1 }) do
			roll(1.2, 0.5, colour, CFrame.new(side * 0.5, 0, 0.76) * upright)
			local corner = add(Vector3.new(0.5, 0.5, 0.5), colour, CFrame.new(side * 0.5, 0.6, 0.76))
			corner.Shape = Enum.PartType.Ball
			local foot = add(Vector3.new(0.5, 0.5, 0.5), colour, CFrame.new(side * 0.5, -0.6, 0.76))
			foot.Shape = Enum.PartType.Ball
			-- a strap: up the chest, over the shoulder
			add(Vector3.new(0.24, 1.2, 0.05), dark, CFrame.new(side * 0.68, 0.42, -0.52))
			add(Vector3.new(0.24, 0.05, 1.08), dark, CFrame.new(side * 0.68, 1.02, 0))
			add(Vector3.new(0.3, 0.1, 0.07), metal, CFrame.new(side * 0.68, 0.1, -0.53), Enum.Material.Metal)
		end
		add(Vector3.new(0.92, 0.56, 0.16), dark, CFrame.new(0, -0.34, 1.02))
		add(Vector3.new(0.8, 0.04, 0.03), metal, CFrame.new(0, -0.12, 1.1), Enum.Material.Metal)
		add(Vector3.new(0.34, 0.07, 0.07), dark, CFrame.new(0, 0.9, 0.72))
		return parts
	end)
end

-- What hangs from the left hand: it is on the arm, so it swings with it, clear of the legs.
local function held(character: Model, kind: string)
	CharacterService.attachBuiltTo(character, "LCarried", { "Left Arm" }, function(anchor: CFrame)
		local parts = {}
		local function add(size: Vector3, col: Color3, at: Vector3, material: Enum.Material)
			local item = block(size, col, anchor * CFrame.new(at))
			item.Material = material
			table.insert(parts, item)
		end
		if kind == "case" then
			local leather, dark = Color3.fromRGB(74, 50, 38), Color3.fromRGB(44, 32, 28)
			local brass = Color3.fromRGB(176, 146, 86)
			add(Vector3.new(0.34, 0.86, 1.3), leather, Vector3.new(0, -1.66, 0), Enum.Material.Leather)
			add(Vector3.new(0.38, 0.4, 1.34), dark, Vector3.new(0, -1.42, 0), Enum.Material.Leather)
			add(Vector3.new(0.12, 0.08, 0.5), dark, Vector3.new(0, -1.03, 0), Enum.Material.Leather)
			for _, side in ipairs({ -1, 1 }) do
				add(Vector3.new(0.1, 0.18, 0.08), brass, Vector3.new(0, -1.14, side * 0.23), Enum.Material.Metal)
				add(Vector3.new(0.4, 0.14, 0.12), brass, Vector3.new(0, -1.6, side * 0.4), Enum.Material.Metal)
			end
		else -- a paper shopping bag on two cords, tissue showing at its mouth
			local paper, cord = Color3.fromRGB(196, 168, 128), Color3.fromRGB(92, 70, 52)
			add(Vector3.new(0.42, 0.9, 0.9), paper, Vector3.new(0, -1.78, 0), Enum.Material.Cardboard)
			add(
				Vector3.new(0.34, 0.1, 0.8),
				Color3.fromRGB(232, 222, 214),
				Vector3.new(0, -1.31, 0),
				Enum.Material.Fabric
			)
			add(
				Vector3.new(0.43, 0.12, 0.91),
				Color3.fromRGB(150, 66, 62),
				Vector3.new(0, -1.66, 0),
				Enum.Material.Cardboard
			)
			for _, side in ipairs({ -1, 1 }) do
				add(Vector3.new(0.05, 0.36, 0.05), cord, Vector3.new(0, -1.18, side * 0.22), Enum.Material.Fabric)
			end
			add(Vector3.new(0.07, 0.05, 0.49), cord, Vector3.new(0, -1.02, 0), Enum.Material.Fabric)
		end
		return parts
	end)
end

local PACKS = {
	Color3.fromRGB(52, 62, 92),
	Color3.fromRGB(112, 74, 58),
	Color3.fromRGB(62, 62, 70),
	Color3.fromRGB(94, 100, 74),
	Color3.fromRGB(140, 62, 58),
}

-- An open umbrella held up in the right fist (2026-10-27: it stood beside the body, nobody holding it). World/Crowd
-- raises the arm with the umbrellaHold clip, and the grip is where that fist then is in the torso's frame (measured
-- in a play test: it moves under a twentieth of a stud as the body walks): a hooked handle, a steel shaft, eight ribs
-- under a canopy of eight panels, a ferrule on the crown (about 30 parts: every client clones it for its walkers).
local FIST = Vector3.new(1.0, -0.15, -1.55)
local CANOPY = 2.3 -- the canopy's reach from the shaft
local CROWN = 3.35 -- its crown, over the torso's middle (a head's top is at 2.1)
local DROP = 0.8 -- how far its rim hangs below the crown

-- Two wedges filling the triangle a, b, c (as Maps/SceneBuilder lays its floors), `thickness` thick.
local function triangle(a: Vector3, b: Vector3, c: Vector3, thickness: number): { WedgePart }
	local ab, ac, bc = b - a, c - a, c - b
	local abd, acd, bcd = ab:Dot(ab), ac:Dot(ac), bc:Dot(bc)
	if abd > acd and abd > bcd then
		c, a = a, c
	elseif acd > bcd and acd > abd then
		a, b = b, a
	end
	ab, ac, bc = b - a, c - a, c - b
	local right = ac:Cross(ab)
	if right.Magnitude < 1e-6 or bc.Magnitude < 1e-6 then
		return {}
	end
	right = right.Unit
	local up = bc:Cross(right).Unit
	local back = bc.Unit
	local height = math.abs(ab:Dot(up))
	local made = {}
	for index = 1, 2 do
		local depth = if index == 1 then math.abs(ab:Dot(back)) else math.abs(ac:Dot(back))
		if height < 0.02 or depth < 0.02 then
			continue
		end
		local wedge = Instance.new("WedgePart")
		wedge.Size = Vector3.new(thickness, height, depth)
		wedge.CFrame = if index == 1
			then CFrame.fromMatrix((a + b) / 2, right, up, back)
			else CFrame.fromMatrix((a + c) / 2, -right, up, -back)
		table.insert(made, wedge)
	end
	return made
end

local function umbrella(character: Model, colour: Color3)
	CharacterService.attachBuiltTo(character, "LUmbrella", { "Torso" }, function(anchor: CFrame)
		local parts: { BasePart } = {}
		local steel = Color3.fromRGB(46, 46, 52)
		local grip = Color3.fromRGB(26, 22, 20)
		local clear = colour.R > 0.7 -- (the clear plastic kind)
		local function at(v: Vector3): Vector3
			return anchor:PointToWorldSpace(v)
		end
		local function rod(a: Vector3, b: Vector3, thick: number, col: Color3, material: Enum.Material?): Part
			local from, to = at(a), at(b)
			local along = to - from
			local up = if math.abs(along.Unit.Y) > 0.99 then anchor.RightVector else anchor.UpVector
			local item = block(
				Vector3.new(along.Magnitude, thick, thick),
				col,
				CFrame.lookAt((from + to) / 2, to, up) * CFrame.Angles(0, math.rad(90), 0)
			)
			item.Shape = Enum.PartType.Cylinder
			item.Material = material or Enum.Material.SmoothPlastic
			table.insert(parts, item)
			return item
		end
		local x, z = FIST.X, FIST.Z
		local function on(y: number, dx: number?, dz: number?): Vector3
			return Vector3.new(x + (dx or 0), y, z + (dz or 0))
		end
		-- the handle: a straight grip in the fist, then its hook curling round to the back
		rod(on(FIST.Y - 0.3), on(FIST.Y + 0.35), 0.2, grip)
		rod(on(FIST.Y - 0.3), on(FIST.Y - 0.55, 0, 0.12), 0.18, grip)
		rod(on(FIST.Y - 0.55, 0, 0.12), on(FIST.Y - 0.6, 0, 0.36), 0.18, grip)
		rod(on(FIST.Y - 0.6, 0, 0.36), on(FIST.Y - 0.42, 0, 0.52), 0.18, grip)
		-- the shaft up to the crown, and the ferrule over it
		rod(on(FIST.Y + 0.3), on(CROWN), 0.09, steel, Enum.Material.Metal)
		rod(on(CROWN), on(CROWN + 0.38), 0.07, steel, Enum.Material.Metal)
		-- the canopy: eight panels from the crown to the rim, a rib under each panel's edge
		local crown = on(CROWN)
		local rim: { Vector3 } = {}
		for k = 0, 7 do
			local angle = math.rad(k * 45 + 22.5)
			rim[k + 1] = on(CROWN - DROP, math.cos(angle) * CANOPY, math.sin(angle) * CANOPY)
		end
		for k = 1, 8 do
			local a, b = rim[k], rim[k % 8 + 1]
			for _, wedge in ipairs(triangle(at(crown), at(a), at(b), 0.05)) do
				wedge.Color = colour
				wedge.Material = Enum.Material.Fabric
				wedge.Transparency = if clear then 0.55 else 0
				table.insert(parts, wedge)
			end
			rod(crown - Vector3.new(0, 0.06, 0), a - Vector3.new(0, 0.06, 0), 0.05, steel, Enum.Material.Metal)
		end
		return parts
	end)
end

-- One body, ready to clone: dressed, with no script, name tag or health bar, and nothing a ray or a
-- touch can find.
local function body(index: number, look: CrowdLooks.Look): Model
	local model = rigFor(look)
	model.Name = string.format("Body%02d", index)
	for _, item in ipairs(model:GetDescendants()) do
		if item:IsA("Script") or item:IsA("LocalScript") then
			item:Destroy()
		end
	end
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		humanoid.BreakJointsOnDeath = false
		humanoid.RequiresNeck = false
	end
	dress(model, look)
	hair(model)
	if look.carry == "pack" then
		pack(model, PACKS[index % #PACKS + 1])
	elseif look.carry then
		held(model, look.carry)
	end
	-- (its catalog hair rebuilt as a MeshPart, as every player's accessories are: the old kind leave the whole body
	-- blocky, and the crowd must look like the players)
	CrispAccessories.sharpen(model)
	if look.umbrella then
		umbrella(model, look.umbrella)
	end
	for _, item in ipairs(model:GetDescendants()) do
		if item:IsA("BasePart") then
			item.Anchored = item.Name == "HumanoidRootPart"
			item.CanCollide = false
			item.CanQuery = false
			item.CanTouch = false
			item.Massless = true
		end
	end
	return model
end

local building = false

-- Builds the bodies (once; it waits on Roblox for each rig). Returns the folder straight away: the
-- bodies arrive in it one by one, and clients use whichever are there.
function Looks.ensure(): Folder
	local existing = ReplicatedStorage:FindFirstChild(Looks.FOLDER)
	if existing and existing:IsA("Folder") then
		return existing
	end
	local folder = Create("Folder", { Name = Looks.FOLDER, Parent = ReplicatedStorage }) :: Folder
	if not building then
		building = true
		task.spawn(function()
			for index = 1, CrowdLooks.COUNT do
				local ok, result = pcall(body, index, CrowdLooks.make(index))
				if ok then
					result.Parent = folder
				else
					warn("[DeathsGambit] Could not build crowd body " .. index .. ": " .. tostring(result))
				end
			end
			folder:SetAttribute("Ready", true)
			building = false
		end)
	end
	return folder
end

return Looks
