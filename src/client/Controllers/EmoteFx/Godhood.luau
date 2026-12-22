-- The four Godhood showpieces (New World, Reaper's Eyes, Just As Planned, Final Breakdown), each with a private cutscene
-- (Presentation/EmoteCinema) and, since plan 03 (2026-12), an effect of its own in Presentation/Vfx/Fresh:
--   New World        Sunrise    a gold sun comes up behind him, rays, the notebook's pages fly into it and burn
--   Reaper's Eyes    Gaze       two red eyes burning open in front of any hair, red numbers counting down round his head
--   Just As Planned  Planned    a chess board, red pieces dropping, threads into the fist, every piece toppling at the laugh
--   Final Breakdown  Breakdown  his shadow long on the floor, lunging as he is thrown back, the floor breaking in it
-- None of them wears the aura. At a meeting nothing stands on the floor; in a case the floor effects are smaller.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local EmotePolicy = require(Shared:WaitForChild("EmotePolicy"))
local Breakdown = require(script.Parent.Parent.Parent.Presentation.Vfx.Fresh.Breakdown)
local Gaze = require(script.Parent.Parent.Parent.Presentation.Vfx.Fresh.Gaze)
local Planned = require(script.Parent.Parent.Parent.Presentation.Vfx.Fresh.Planned)
local Sunrise = require(script.Parent.Parent.Parent.Presentation.Vfx.Fresh.Sunrise)
local ClientState = require(script.Parent.Parent.Parent.ClientState)

local Common = require(script.Parent.Shared)
local nothing = Common.nothing
local mine = Common.mine

type Fx = Common.Fx

local FX: { [string]: Fx } = {}

-- (where this body stands in a case: whether it is seated at a meeting, and whether it is in a case at all)
local function situation(): (boolean, boolean)
	local inCase = ClientState.isParticipant()
	return inCase, inCase and EmotePolicy.SEATED_PHASES[ClientState.phase()] == true
end

FX.newWorld = function(character, preview)
	if preview then
		return nothing
	end
	local inCase, seated = situation()
	return Sunrise.play(character, { own = mine(character), seated = seated, inCase = inCase })
end

FX.reapersEyes = function(character, preview)
	if preview then
		return nothing
	end
	return Gaze.play(character, { own = mine(character) })
end

FX.justAsPlanned = function(character, preview)
	if preview then
		return nothing
	end
	local inCase, seated = situation()
	return Planned.play(character, { own = mine(character), seated = seated, inCase = inCase })
end

FX.finalBreakdown = function(character, preview)
	if preview then
		return nothing
	end
	local inCase, seated = situation()
	return Breakdown.play(character, { own = mine(character), seated = seated, inCase = inCase })
end

return FX
