--!strict
-- A gameplay moment on the new kit: the dive's crash (Controllers/DiveController). A WORLD effect, so it keeps docs/vfx.md
-- rule 1: grey, bone and soft white.

local Palette = require(script.Parent.Parent.Palette)
local Impact = require(script.Parent.Impact)

local Gameplay = {}

-- The dive's crash into the roof: a heavy blow laid flat on it, in the roof's own dust.
function Gameplay.crash(floor: Vector3, normal: Vector3, scale: number)
	local frame = CFrame.lookAt(floor, floor + normal) * CFrame.Angles(math.rad(-90), 0, 0)
	Impact.slam(frame, { ramp = Palette.WORLD.dust, scale = scale, shake = false, lead = 0.06 })
end

return Gameplay
