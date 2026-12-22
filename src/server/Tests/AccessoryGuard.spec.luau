-- The accessory guard's boxes (Presentation/AccessoryGuard): what counts as inside, in the way and running through.

local StarterPlayer = game:GetService("StarterPlayer")

local function guardModule(): ModuleScript?
	local node: Instance? = StarterPlayer:FindFirstChild("StarterPlayerScripts")
	for _, part in ipairs({ "Client", "Presentation", "AccessoryGuard" }) do
		node = if node then node:FindFirstChild(part) else nil
	end
	return if node and node:IsA("ModuleScript") then node else nil
end

return function(t)
	local describe, it, expect = t.describe, t.it, t.expect

	local module = guardModule()
	if not module then
		return
	end
	local Guard = require(module) :: any

	describe("Accessory guard", function()
		local turned = CFrame.new(10, 5, 0) * CFrame.Angles(0, math.rad(90), 0)
		local size = Vector3.new(4, 2, 1) -- (turned: 1 wide on X, 4 on Z)

		it("knows a camera inside a turned box from one beside it", function()
			expect(Guard.inside(turned, size, Vector3.new(10, 5, 1.8), 0)).to.equal(true)
			expect(Guard.inside(turned, size, Vector3.new(11.8, 5, 0), 0)).to.equal(false)
			expect(Guard.inside(turned, size, Vector3.new(10.7, 5, 0), 0.35)).to.equal(true)
		end)

		it("sees what stands between the lens and its subject", function()
			expect(Guard.crosses(turned, size, Vector3.new(0, 5, 0), Vector3.new(20, 5, 0))).to.equal(true)
			expect(Guard.crosses(turned, size, Vector3.new(0, 8, 0), Vector3.new(20, 8, 0))).to.equal(false)
		end)

		it("lets off a box behind the subject", function()
			expect(Guard.crosses(turned, size, Vector3.new(0, 5, 0), Vector3.new(8, 5, 0))).to.equal(false)
		end)

		it("finds two boxes running through each other", function()
			local near, far = CFrame.new(10, 5, 2.2), CFrame.new(12, 5, 0)
			expect(Guard.overlap(turned, size, near, Vector3.one)).to.equal(true)
			expect(Guard.overlap(turned, size, far, Vector3.one)).to.equal(false)
		end)
	end)
end
