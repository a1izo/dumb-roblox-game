-- Finds out which music and sound ids this experience can actually play. An id fails when the
-- audio is private to another creator, was not shared with this experience, or was moderated;
-- Roblox then plays silence. Each failed id is swapped for the slot's fallbackId, and Studio
-- prints one line per blocked slot with what to do about it.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")

local Assets = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Assets"))
local SoundPicks = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("SoundPicks")) -- (fills the slots with no id)

local AudioCheck = {}

local WAIT = 30 -- seconds an id gets to load before it counts as blocked

export type Status = "ok" | "failed" | "pending" | "empty"

-- content id -> status
local statuses: { [string]: Status } = {}
local changed = Instance.new("BindableEvent")
AudioCheck.Changed = changed.Event
AudioCheck.done = false

function AudioCheck.status(contentId: string?): Status
	if not contentId or contentId == "" then
		return "empty"
	end
	return statuses[contentId] or "pending"
end

-- The id to play for an audio entry: the upload unless it is known to fail, then the fallback
-- unless that fails too. nil means silence.
function AudioCheck.idFor(entry: Assets.Audio?): string?
	if not entry then
		return nil
	end
	local primary = Assets.contentId(entry.id)
	local fallback = Assets.contentId(entry.fallbackId)
	if primary ~= "" and statuses[primary] ~= "failed" then
		return primary
	end
	if fallback ~= "" and statuses[fallback] ~= "failed" then
		return fallback
	end
	return nil
end

-- Slot status for the debug panel: "ok", "fallback", "blocked", "no id" or "checking".
function AudioCheck.slotStatus(entry: Assets.Audio?): string
	if not entry then
		return "no id"
	end
	local primary = Assets.contentId(entry.id)
	local fallback = Assets.contentId(entry.fallbackId)
	if primary == "" and fallback == "" then
		return "no id"
	end
	local main = AudioCheck.status(if primary ~= "" then primary else fallback)
	if main == "pending" then
		return "checking"
	elseif main == "ok" then
		return if primary ~= "" then "ok" else "fallback"
	end
	if primary ~= "" and fallback ~= "" and AudioCheck.status(fallback) == "ok" then
		return "fallback"
	end
	return "blocked"
end

local function collect(): { [string]: { string } }
	-- content id -> the slots that use it
	local uses: { [string]: { string } } = {}
	local function add(label: string, entry: Assets.Audio)
		for _, id in ipairs({ entry.id, entry.fallbackId }) do
			local contentId = Assets.contentId(id)
			if contentId ~= "" then
				uses[contentId] = uses[contentId] or {}
				table.insert(uses[contentId], label)
			end
		end
	end
	for slot, entry in pairs(Assets.music) do
		add("music " .. slot, entry)
	end
	for key, entry in pairs(Assets.sfx) do
		add("sound " .. key, entry)
	end
	for key, pick in pairs(SoundPicks.sfx) do
		for _, take in ipairs(pick.also or {}) do
			add("sound " .. key, { id = take.id, ref = key, fallbackId = "" })
		end
	end
	return uses
end

local function report(uses: { [string]: { string } })
	local blocked = {}
	local total, ok = 0, 0
	for contentId, labels in pairs(uses) do
		total += 1
		if statuses[contentId] == "ok" then
			ok += 1
		else
			table.sort(labels)
			table.insert(
				blocked,
				string.format("%s (%s)", table.concat(labels, ", "), string.match(contentId, "%d+") or contentId)
			)
		end
	end
	table.sort(blocked)
	print(string.format("[DeathsGambit] Audio check: %d of %d audio ids play.", ok, total))
	if #blocked > 0 then
		warn(
			"[DeathsGambit] Audio blocked (silent until fixed): "
				.. table.concat(blocked, "; ")
				.. ". Audio must be owned by you or your group and shared with this experience:"
				.. " Creator Hub > Creations > Audio > the track > Permissions > add this experience"
				.. " (or click 'share access' on the error above). Audio uploaded by someone else"
				.. " only works if it is public in the Creator Store."
		)
	end
	-- Two slots on one id is usually a paste mistake.
	local seen = {}
	for slot, entry in pairs(Assets.music) do
		if entry.id ~= "" then
			if seen[entry.id] then
				warn(
					string.format(
						"[DeathsGambit] Music %s and %s use the same id (%s).",
						seen[entry.id],
						slot,
						entry.id
					)
				)
			else
				seen[entry.id] = slot
			end
		end
	end
end

-- The ids worth asking about. In Studio all of them, for the report; in the game only the ones a pick stands in for,
-- where knowing changes what is played (loading every sound at the door would cost a phone a lot for nothing).
local function asked(uses: { [string]: { string } }): { string }
	local list = {}
	if RunService:IsStudio() then
		for contentId in pairs(uses) do
			table.insert(list, contentId)
		end
		return list
	end
	for _, slots in ipairs({ Assets.music :: any, Assets.sfx :: any }) do
		for _, entry in pairs(slots) do
			local primary = Assets.contentId(entry.id)
			if primary ~= "" and entry.fallbackId ~= "" and not table.find(list, primary) then
				table.insert(list, primary)
			end
		end
	end
	return list
end

-- Client, once at start: loads the ids and records which ones fail. A silent Sound has to be in the game and say
-- it is loaded: ContentProvider:PreloadAsync calls every id a success, a private one and even one that is no sound at
-- all (found 2026-12-24, docs/agent-memory/emote-sounds.md).
function AudioCheck.init()
	task.spawn(function()
		local uses = collect()
		local folder = Instance.new("Folder")
		folder.Name = "AudioCheck"
		folder.Parent = SoundService
		local left = 0
		for _, contentId in ipairs(asked(uses)) do
			left += 1
			local sound = Instance.new("Sound")
			sound.Volume = 0
			sound.SoundId = contentId
			sound.Parent = folder
			local function loaded()
				if statuses[contentId] ~= "ok" then
					statuses[contentId] = "ok"
					left -= 1
				end
			end
			sound.Loaded:Once(loaded)
			if sound.IsLoaded then
				loaded()
			end
		end
		local started = os.clock()
		while left > 0 and os.clock() - started < WAIT do
			task.wait(0.5)
		end
		for _, sound in ipairs(folder:GetChildren()) do
			local contentId = (sound :: Sound).SoundId
			if statuses[contentId] ~= "ok" then
				statuses[contentId] = "failed"
			end
		end
		AudioCheck.done = true
		if RunService:IsStudio() then
			report(uses)
		end
		changed:Fire()
		-- (one that was only slow still counts when it comes in)
		task.wait(WAIT)
		folder:Destroy()
	end)
end

return AudioCheck
