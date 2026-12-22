--!strict
-- Name comparison rules shared by Death's Manual, the chat filter
-- and the paper-note check.

local NameUtil = {}

-- Lowercase, trim and collapse runs of whitespace. Capital letters and extra spaces
-- do not matter when a name is typed; every other difference counts as a mistake.
function NameUtil.normalize(text: string): string
	local lowered = string.lower(text)
	local collapsed = string.gsub(lowered, "%s+", " ")
	return (string.gsub(collapsed, "^%s*(.-)%s*$", "%1"))
end

function NameUtil.fullName(first: string, last: string): string
	return first .. " " .. last
end

-- The name everyone sees in a case, on its results and in its scenes: the Roblox username. The secret real name
-- is another thing entirely. (Roblox's display name instead: return player.DisplayName.)
function NameUtil.publicName(player: any): string
	return player.Name
end

-- True when a typed name is exactly "First Last" apart from case and spacing.
function NameUtil.matches(typed: string, first: string, last: string): boolean
	return NameUtil.normalize(typed) == NameUtil.normalize(first .. " " .. last)
end

-- "Haruto  K." -> "harutok"
function NameUtil.lettersOnly(text: string): string
	local lowered = string.lower(text)
	return (string.gsub(lowered, "[^a-z]", ""))
end

-- True when the text contains the full real name, ignoring case, spacing and punctuation,
-- in either name order. Single letters and partial names do not match.
function NameUtil.containsFullName(text: string, first: string, last: string): boolean
	local haystack = NameUtil.lettersOnly(text)
	local forward = string.lower(first .. last)
	local backward = string.lower(last .. first)
	return string.find(haystack, forward, 1, true) ~= nil or string.find(haystack, backward, 1, true) ~= nil
end

-- A long name in two lines, for a small card: a username runs to 20 characters and has no spaces to break at. Up to
-- TWO_LINES_FROM - 1 characters it stays whole. Otherwise it breaks near its middle, after an underscore, before a
-- capital that follows a small letter, or before the first digit of a number, and at the middle when it has none of
-- those near enough.
NameUtil.TWO_LINES_FROM = 11
function NameUtil.twoLines(name: string): string
	local length = #name
	if length < NameUtil.TWO_LINES_FROM then
		return name
	end
	local middle = length / 2
	local best: number? = nil
	for cut = 2, length - 2 do
		local last, first = string.sub(name, cut, cut), string.sub(name, cut + 1, cut + 1)
		local seam = (last == "_" and first ~= "_")
			or (string.match(last, "%l") ~= nil and string.match(first, "%u") ~= nil)
			or (string.match(last, "%a") ~= nil and string.match(first, "%d") ~= nil)
		if seam and (best == nil or math.abs(cut - middle) < math.abs(best - middle)) then
			best = cut
		end
	end
	local cut = if best and math.abs(best - middle) <= 3 then best else math.ceil(middle)
	return string.sub(name, 1, cut) .. "\n" .. string.sub(name, cut + 1)
end

-- Does a shown name spell this word with its letters ("xX_Mei_Xx" spells "Mei")?
local function spells(shown: string, word: string): boolean
	return string.find(NameUtil.lettersOnly(shown), string.lower(word), 1, true) ~= nil
end

export type RealName = { first: string, last: string }

-- A real name for each player, from the two shuffled pools, no first or last name twice. `shown` lists, player by
-- player, the names others can see of them (username, display name). Nobody is dealt a first or last name their own
-- shown names spell, and no full name that any shown name spells: it would give the secret away, and the chat filter
-- would block the username as a real name. In order otherwise: the i-th player gets the i-th of each pool.
-- (If the pools could not manage that, a player gets the next free pair as it comes.)
function NameUtil.dealRealNames(firsts: { string }, lasts: { string }, shown: { { string } }): { RealName }
	local freeFirst = table.clone(firsts)
	local freeLast = table.clone(lasts)
	local function ownSpells(player: number, word: string): boolean
		for _, name in ipairs(shown[player]) do
			if spells(name, word) then
				return true
			end
		end
		return false
	end
	local function anyHolds(first: string, last: string): boolean
		for _, names in ipairs(shown) do
			for _, name in ipairs(names) do
				if NameUtil.containsFullName(name, first, last) then
					return true
				end
			end
		end
		return false
	end
	local function choose(player: number): (number, number)
		for f, first in ipairs(freeFirst) do
			if not ownSpells(player, first) then
				for l, last in ipairs(freeLast) do
					if not ownSpells(player, last) and not anyHolds(first, last) then
						return f, l
					end
				end
			end
		end
		return 1, 1
	end
	local dealt = {}
	for player = 1, #shown do
		local f, l = choose(player)
		table.insert(
			dealt,
			{ first = table.remove(freeFirst, f) :: string, last = table.remove(freeLast, l) :: string }
		)
	end
	return dealt
end

-- True when the full real name runs across these messages, one after another (a name typed a word at a time).
function NameUtil.containsAcross(messages: { string }, first: string, last: string): boolean
	return NameUtil.containsFullName(table.concat(messages, " "), first, last)
end

return NameUtil
