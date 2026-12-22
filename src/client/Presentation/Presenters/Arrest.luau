-- Ace makes an arrest: the scene at the war table made in Blender (art/scripts/cinema/shots/arrest.py), one ending for a
-- guilty suspect and one for an innocent, and the stamp that says which. (The black shapes that popped in either side of
-- the suspect left the game on 2026-12-22.)

local ClientState = require(script.Parent.Parent.Parent.ClientState)
local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local Motion = require(script.Parent.Parent.Parent.UI.Core.Motion)
local Kit = require(script.Parent.Parent.Parent.UI.Kit)
local Screens = require(script.Parent.Parent.Parent.UI.Screens)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)

local C = Kit.color

local function stamp(innocent: boolean): () -> ()
	local mark = Kit.stamp({
		text = if innocent then "Innocent" else "Arrested",
		color = if innocent then C.steel else C.red,
		width = 440,
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.78),
		ZIndex = 5,
		Parent = Screens.cinematic,
	})
	Motion.pop(mark)
	Sfx.play("stamp")
	return function()
		mark:Destroy()
	end
end

return function(cue)
	-- Players in the case and spectators watching it (the cues carry only public things).
	if not (ClientState.isParticipant() or ClientState.isWatching()) then
		return
	end
	local data = cue.data
	if type(data.shot) ~= "string" then
		return
	end
	ShotPlayer.play(data.shot, {
		at = cue.at,
		cast = if type(data.cast) == "table" then data.cast else {},
		onCard = function(key)
			return if key == "result" then stamp(data.result == "innocent") else nil
		end,
	})
end
