--!strict
-- What Diavolo can write as the cause of death: his death loadout (four slots of custom deaths he owns, eight with
-- the Mass Murderer pass, 2026-11-30; filled in the shop's Your look and the inventory's Custom deaths page) and the
-- plain causes. Saved in the profile as `deathLoadout`, an item id a slot with "" for an empty one (a profile that
-- never filled it has an empty table), and `removedCauses`, the plain causes the player has taken out ([cause] =
-- true). A death takes one slot at most.
--
-- The plain causes are everyone's, and everyone may take any of them out of their Manual and put it back (the owner,
-- 2026-11-30). The Manual always keeps one cause: the last plain one stays while no custom death is equipped, and if
-- nothing is left (a custom death taken out or lost), Heart attack comes back on its own.
--
-- The choice is made per name (the Manual already asks for a cause with every name): the Manual lists what the server
-- says the player may write, and the server checks the choice again when the name arrives (`resolve`). A cause that is
-- not theirs to write, a removed plain one or a death that is not in a slot or not owned, never plays: the write
-- becomes the first cause they still have. Bought deaths land in the first empty slot (as bought emotes do on the
-- wheel, Shared/EmoteWheel).
--
-- `count` is how many slots the player has now (`DeathLoadout.count`). Slots past it are kept as saved but hidden, so
-- a pass that is lost and found again brings them back; a death moved to a slot in sight leaves its hidden one.

local Config = require(script.Parent.Config)
local Cosmetics = require(script.Parent.Cosmetics)

local DeathLoadout = {}

DeathLoadout.PASS = "mass_murderer"
DeathLoadout.SLOTS = 4 -- everyone's
DeathLoadout.MORE = 8 -- with the pass

-- The cause that comes back when none is left.
local LAST = Config.DEATH_CAUSES[1]

-- How many slots a player has, from the keys of their passes (the server's PassService.list, the client profile's
-- `passes`).
function DeathLoadout.count(passes: any): number
	return if type(passes) == "table" and table.find(passes, DeathLoadout.PASS)
		then DeathLoadout.MORE
		else DeathLoadout.SLOTS
end

-- A custom death's id, or nil for anything else (a plain string that names another kind of item, a stray value).
local function reasonId(id: any): string?
	if type(id) ~= "string" then
		return nil
	end
	local item = Cosmetics.byId(id)
	return if item and item.kind == "reason" then id else nil
end

-- Every slot a saved loadout holds, the hidden ones too (a copy, MORE long): an id that is not a custom death, or is
-- already in an earlier slot, becomes empty.
local function all(saved: any): { string }
	local slots = {}
	local seen: { [string]: boolean } = {}
	for index = 1, DeathLoadout.MORE do
		local id = reasonId(if type(saved) == "table" then saved[index] else nil)
		if id and not seen[id] then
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

-- The loadout to save: the slots in sight, and the hidden ones as far as the last that holds something.
local function kept(slots: { string }, count: number): { string }
	local last = count
	for index = count + 1, #slots do
		if slots[index] ~= "" then
			last = index
		end
	end
	return first(slots, last)
end

-- The slots in sight from a saved loadout (a copy).
function DeathLoadout.slots(saved: any, count: number?): { string }
	return first(all(saved), count or DeathLoadout.SLOTS)
end

-- The slot in sight a death is in, or nil.
function DeathLoadout.slotOf(saved: any, id: string, count: number?): number?
	return table.find(DeathLoadout.slots(saved, count), id)
end

-- Puts a death in a slot (taking it out of any other slot it was in); "" empties the slot. An id that is not a
-- custom death, or a slot that is not in sight, changes nothing. Returns the loadout to save.
function DeathLoadout.set(saved: any, slot: number, id: string, count: number?): { string }
	local n = count or DeathLoadout.SLOTS
	local slots = all(saved)
	if slot < 1 or slot > n or slot ~= math.floor(slot) then
		return kept(slots, n)
	end
	if id == "" then
		slots[slot] = ""
		return kept(slots, n)
	end
	if not reasonId(id) then
		return kept(slots, n)
	end
	for index, other in ipairs(slots) do
		if other == id then
			slots[index] = ""
		end
	end
	slots[slot] = id
	return kept(slots, n)
end

-- Takes a death out of its slot, in sight or hidden. Returns the loadout to save.
function DeathLoadout.remove(saved: any, id: string, count: number?): { string }
	local slots = all(saved)
	for index, other in ipairs(slots) do
		if other == id then
			slots[index] = ""
		end
	end
	return kept(slots, count or DeathLoadout.SLOTS)
end

-- Puts a death in the first empty slot in sight if it is in none of them yet. Returns the loadout to save and the slot
-- (nil when the slots in sight are full, or it is not a custom death).
function DeathLoadout.place(saved: any, id: string, count: number?): ({ string }, number?)
	local n = count or DeathLoadout.SLOTS
	local slots = all(saved)
	if not reasonId(id) then
		return kept(slots, n), nil
	end
	local at = table.find(slots, id)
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
	slots[empty] = id
	return kept(slots, n), empty
end

-- The deaths the player can write now: those in a slot in sight that they own, in slot order. `owns(item)` is the
-- caller's ownership rule (the server's CosmeticsService.owns).
function DeathLoadout.usable(saved: any, owns: (Cosmetics.Item) -> boolean, count: number?): { Cosmetics.Item }
	local list = {}
	for _, id in ipairs(DeathLoadout.slots(saved, count)) do
		local item = if id ~= "" then Cosmetics.byId(id) else nil
		if item and owns(item) then
			table.insert(list, item)
		end
	end
	return list
end

-- The plain causes the player's Manual holds, in their usual order, with `custom` custom deaths usable: those not
-- removed, or Heart attack alone when that would leave nothing at all.
function DeathLoadout.plain(removed: any, custom: number): { string }
	local list = {}
	for _, cause in ipairs(Config.DEATH_CAUSES) do
		if not (type(removed) == "table" and removed[cause] == true) then
			table.insert(list, cause)
		end
	end
	if #list == 0 and custom <= 0 then
		table.insert(list, LAST)
	end
	return list
end

-- The removed causes to save after the plain ones or the loadout changed (a copy): only real plain causes, and Heart
-- attack back for good when nothing else is left. Returns also whether it came back.
function DeathLoadout.repair(removed: any, custom: number): ({ [string]: boolean }, boolean)
	local out: { [string]: boolean } = {}
	local gone = 0
	for _, cause in ipairs(Config.DEATH_CAUSES) do
		if type(removed) == "table" and removed[cause] == true then
			out[cause] = true
			gone += 1
		end
	end
	if gone == #Config.DEATH_CAUSES and custom <= 0 then
		out[LAST] = nil
		return out, true
	end
	return out, false
end

-- Takes a plain cause out of the Manual (`on` false) or puts it back. Returns the removed causes to save, or nil when
-- it cannot be done: not a plain cause, or it is the last cause the Manual would have.
function DeathLoadout.setPlain(removed: any, cause: any, on: boolean, custom: number): { [string]: boolean }?
	if type(cause) ~= "string" or not table.find(Config.DEATH_CAUSES, cause) then
		return nil
	end
	local out = DeathLoadout.repair(removed, custom)
	if on then
		out[cause] = nil
		return out
	end
	local left = DeathLoadout.plain(out, custom)
	if custom <= 0 and #left == 1 and left[1] == cause then
		return nil
	end
	out[cause] = true
	return out
end

-- The cause to write for a request: one of the player's plain causes as asked, or the cause of one of the `usable`
-- deaths as asked; anything else (a removed cause, a death not equipped, not owned, not real, a wrong type) is the
-- first cause they still have.
function DeathLoadout.resolve(usable: { Cosmetics.Item }, plain: { string }, asked: any): string
	if type(asked) == "string" then
		if table.find(plain, asked) then
			return asked
		end
		for _, item in ipairs(usable) do
			if item.cause == asked then
				return asked
			end
		end
	end
	return plain[1] or (usable[1] and usable[1].cause) or LAST
end

return DeathLoadout
