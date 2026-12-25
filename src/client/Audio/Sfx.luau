-- One-shot sound effects by name from the asset registry. A slot with no id plays nothing,
-- so every call is safe before the sounds are uploaded.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")

local Assets = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Assets"))
local SoundPicks = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("SoundPicks"))

local AudioCheck = require(script.Parent.AudioCheck)
local Mixer = require(script.Parent.Mixer)

local Sfx = {}

export type Options = {
	group: string?, -- "Sfx" (default), "Ui", "Ambience" or "Outdoor" (heard from outside: muffled indoors)
	volume: number?,
	pitch: number?,
	parent: Instance?, -- a part for positional sound; plays on the listener otherwise
	looped: boolean?,
}

-- One of the takes at random, not the last one and none that is known to be blocked.
local function pickTake(takes: { SoundPicks.Take }, last: SoundPicks.Take?): SoundPicks.Take
	local open = {}
	for _, take in ipairs(takes) do
		if take ~= last and AudioCheck.status(Assets.contentId(take.id)) ~= "failed" then
			table.insert(open, take)
		end
	end
	return if #open > 0 then open[math.random(#open)] else last or takes[1]
end

-- A loop made of several takes: when one ends another begins.
local function follow(sound: Sound, takes: { SoundPicks.Take }, first: SoundPicks.Take)
	local last = first
	sound.Ended:Connect(function()
		if not sound.Parent then
			return
		end
		local take = pickTake(takes, last)
		sound.Volume *= take.volume / last.volume
		last = take
		sound.SoundId = Assets.contentId(take.id)
		sound.TimePosition = 0
		sound:Play()
	end)
end

-- Plays the effect and returns the Sound (nil when the slot is empty). Looped sounds must be
-- destroyed by the caller; one-shots clean themselves up.
function Sfx.play(key: string, options: Options?): Sound?
	local entry = Assets.sfx[key]
	local id = AudioCheck.idFor(entry)
	if not id then
		return nil
	end
	local takes = SoundPicks.takes(key, id)
	local take = if takes then pickTake(takes) else nil
	local own = entry.volume or 1
	local loud = if options and options.volume then options.volume else 1
	local start, stop = SoundPicks.start(key, id), SoundPicks.stop(key, id)
	if take then
		id, own, start, stop = Assets.contentId(take.id), take.volume, take.start or 0, take.stop
	end
	local sound = Instance.new("Sound")
	sound.Name = "Sfx_" .. key
	sound.SoundId = id
	sound.Volume = loud * own
	sound.PlaybackSpeed = (if options and options.pitch then options.pitch else 1) * SoundPicks.speed(key, id)
	local looped = options ~= nil and options.looped == true
	sound.Looped = looped and takes == nil
	sound.SoundGroup = Mixer.group(if options and options.group then options.group else "Sfx")
	sound.Parent = if options and options.parent then options.parent else SoundService
	if looped and takes then
		follow(sound, takes, take :: SoundPicks.Take)
	elseif not looped then
		sound.Ended:Once(function()
			sound:Destroy()
		end)
		task.delay(30, function()
			if sound.Parent then
				sound:Destroy()
			end
		end)
		sound.TimePosition = start
		if stop then
			task.delay(stop / sound.PlaybackSpeed, function()
				if sound.Parent then
					sound:Destroy()
				end
			end)
		end
	end
	sound:Play()
	return sound
end

return Sfx
