-- A second skin over a whole body (stone, soot): every piece of it, clothes, hat and hair too, gets a copy of itself just
-- over it in one colour and one material, not quite solid, so the folds, the hair and the face still show through.
-- Nothing of theirs is taken off or hidden. The skins go with the body.

local Skin = {}

export type Look = {
	color: Color3,
	material: Enum.Material,
	alpha: number, -- how much of what is under it shows
	head: number?, -- the same for the head and what is worn on it
	from: Vector3?, -- it spreads from here, over `spread` seconds
	spread: number?,
	seconds: number?,
	skip: Instance?, -- a thing they hold that keeps its own looks
}

function Skin.over(ctx, model: Model, look: Look)
	for _, item in ipairs(model:GetDescendants()) do
		if
			item:IsA("BasePart")
			and item.Name ~= "HumanoidRootPart"
			and item.Transparency < 1
			and not (look.skip and item:IsDescendantOf(look.skip))
		then
			local skin = item:Clone()
			for _, child in ipairs(skin:GetDescendants()) do
				if not child:IsA("DataModelMesh") then
					child:Destroy()
				end
			end
			skin.Name = "SceneSkin"
			skin.Anchored = false
			skin.Massless = true
			skin.CanCollide = false
			skin.CanQuery = false
			skin.CanTouch = false
			skin.CastShadow = false
			skin.Material = look.material
			skin.Color = look.color
			skin.Transparency = 1
			if skin:IsA("MeshPart") then
				skin.TextureID = ""
			end
			local mesh = skin:FindFirstChildWhichIsA("DataModelMesh")
			if mesh then
				mesh.Scale *= 1.01
				if mesh:IsA("SpecialMesh") then
					mesh.TextureId = ""
				end
			else
				skin.Size = item.Size + Vector3.one * 0.02
			end
			skin.CFrame = item.CFrame
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = item
			weld.Part1 = skin
			weld.Parent = skin
			skin.Parent = item
			local onHead = item.Name == "Head" or item:FindFirstAncestorOfClass("Accessory") ~= nil
			local alpha = if onHead then look.head or look.alpha else look.alpha
			local function on()
				if skin.Parent then
					ctx:tween(skin, look.seconds or 0.1, { Transparency = alpha })
				end
			end
			if look.from then
				local far = math.clamp(((item.Position - look.from).Magnitude - 0.6) / 3.4, 0, 1)
				task.delay((look.spread or 0) * far, on)
			else
				on()
			end
		end
	end
end

return Skin
