--!strict
-- The emote wheel: four slots (up, right, down, left; the user's call of 2026-10-27, it had eight), eight with the
-- More Emotes pass (the user's call of 2026-12-22, it had twelve), a player fills with emotes they own (in the shop's Your look and the inventory's
-- Emotes page), played from the quick-chat page with a click, a tap, the stick or the slot's key. Every other emote
-- waits on the Emotes page until it is put on the wheel. Saved in the profile as `emoteWheel`, a clip id a slot with
-- "" for an empty one; a profile that never changed it has an empty table and gets DEFAULT. Bought emotes land in the
-- first empty slot.
--
-- `count` is how many slots the player has now (`EmoteWheel.count`). Slots past it are kept as saved but hidden, so
-- a pass that is lost and found again brings them back; an emote moved to a slot in sight leaves its hidden one.

local QuickChat = require(script.Parent.QuickChat)

local EmoteWheel = {}

EmoteWheel.PASS = "more_emotes"
EmoteWheel.SLOTS = 4 -- everyone's
EmoteWheel.MORE = 8 -- with the pass: as many as the revolver has chambers

-- Everyone's emotes, leaving a slot for the first one bought.
EmoteWheel.DEFAULT = { "wave", "point", "shrug", "" }

-- How many slots a player has, from the keys of their passes (the server's PassService.list, the client profile's
-- `passes`).
function EmoteWheel.count(passes: any): number
	return if type(passes) == "table" and table.find(passes, EmoteWheel.PASS) then EmoteWheel.MORE else EmoteWheel.SLOTS
end

-- Every slot a saved wheel holds, the hidden ones too (a copy, MORE long; unknown clips become empty, and so does a
-- second copy of a clip).
local function all(saved: any): { string }
	local source = if type(saved) == "table" and #saved > 0 then saved else EmoteWheel.DEFAULT
	local slots = {}
	local seen: { [string]: boolean } = {}
	for index = 1, EmoteWheel.MORE do
		local id = source[index]
		if type(id) == "string" and QuickChat.emote(id) and not seen[id] then
			seen[id] = true
			slots[index] = id
		else
			slots[index] = ""
		end
	end
	return slots
end

local function first(slots: { string }, count: number): { string }
	return table.move(slots, 1, count, 1, {})
end

-- The wheel to save: the slots in sight, and the hidden ones as far as the last that holds something.
local function kept(slots: { string }, count: number): { string }
	local last = count
	for index = count + 1, #slots do
		if slots[index] ~= "" then
			last = index
		end
	end
	return first(slots, last)
end

-- The wheel's slots in sight from a saved one (a copy).
function EmoteWheel.slots(saved: any, count: number?): { string }
	return first(all(saved), count or EmoteWheel.SLOTS)
end

-- The slot in sight an emote is in, or nil.
function EmoteWheel.slotOf(saved: any, clip: string, count: number?): number?
	return table.find(EmoteWheel.slots(saved, count), clip)
end

-- Puts an emote in a slot (taking it out of any other slot it was in); "" empties the slot. A slot out of sight, or
-- none at all, changes nothing. Returns the wheel to save.
function EmoteWheel.set(saved: any, slot: number, clip: string, count: number?): { string }
	local n = count or EmoteWheel.SLOTS
	local slots = all(saved)
	if slot < 1 or slot > n or slot ~= math.floor(slot) then
		return kept(slots, n)
	end
	if clip ~= "" then
		for index, id in ipairs(slots) do
			if id == clip then
				slots[index] = ""
			end
		end
	end
	slots[slot] = clip
	return kept(slots, n)
end

-- Puts an emote in the first empty slot in sight if it is in none of them yet. Returns the wheel to save and the slot
-- (nil when the slots in sight are full).
function EmoteWheel.place(saved: any, clip: string, count: number?): ({ string }, number?)
	local n = count or EmoteWheel.SLOTS
	local slots = all(saved)
	local at = table.find(slots, clip)
	if at and at <= n then
		return kept(slots, n), at
	end
	local empty = table.find(slots, "")
	if not empty or empty > n then
		return kept(slots, n), nil
	end
	if at then
		slots[at] = ""
	end
	slots[empty] = clip
	return kept(slots, n), empty
end

-- Does a profile (the client's payload: owned and passes are lists) let its player use this emote?
function EmoteWheel.owns(profile: any, emote: QuickChat.Emote): boolean
	if not emote.item and not emote.pass then
		return true
	end
	if not profile then
		return false
	end
	if emote.pass and table.find(profile.passes or {}, emote.pass) then
		return true
	end
	return emote.item ~= nil and table.find(profile.owned or {}, emote.item) ~= nil
end

return EmoteWheel
