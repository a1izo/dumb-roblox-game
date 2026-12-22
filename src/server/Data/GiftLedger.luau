--!strict
-- The data of gifting (Services/GiftService), as plain rules on tables so the specs can pin them.
--
-- A gift is a developer product, and Roblox's receipt says who paid and for what, never for whom. So the choice is
-- saved in the buyer's profile before the purchase window opens (`giftPending`), and the receipt turns the payment
-- into a gift in hand (`giftCredits`, under the receipt's id) that is then delivered: posted to the friend's inbox (a
-- data store of its own, never their profile, which another server may hold), from which the server they are in moves
-- it into their profile (`giftedPasses`). A gift paid for stays in hand until it is posted, so the buyer's Robux are
-- never lost and nobody they did not choose ever gets it; a receipt, a post or a collection that comes twice changes
-- nothing.

local GiftLedger = {}

export type Choice = { to: number, toName: string, at: number }
export type Entry = { pass: string, from: number, fromName: string, at: number }

-- Saves whom the buyer chose for a gift, before the purchase window opens.
function GiftLedger.choose(data: any, giftKey: string, to: number, toName: string, now: number)
	data.giftPending[giftKey] = { to = to, toName = toName, at = now }
end

-- Whom the buyer chose for a gift, or nil.
function GiftLedger.chosen(data: any, giftKey: string): Choice?
	local choice = data.giftPending[giftKey]
	return if type(choice) == "table" and type(choice.to) == "number" then choice else nil
end

-- Drops the choice (a purchase window closed without buying).
function GiftLedger.forget(data: any, giftKey: string)
	data.giftPending[giftKey] = nil
end

-- A gift's receipt: the payment becomes a gift in hand, recorded with the receipt so it is never counted twice.
-- status: "granted", "duplicate" or "invalid"; undo for when the save fails (as ReceiptLedger).
function GiftLedger.receive(data: any, purchaseId: any, giftKey: string, now: number): (string, (() -> ())?)
	if type(data) ~= "table" or type(purchaseId) ~= "string" or purchaseId == "" or giftKey == "" then
		return "invalid", nil
	end
	if data.receipts[purchaseId] ~= nil then
		return "duplicate", nil
	end
	data.receipts[purchaseId] = now
	local hand = data.giftCredits[giftKey] or {}
	hand[purchaseId] = now
	data.giftCredits[giftKey] = hand
	local undone = false
	return "granted",
		function()
			if undone then
				return
			end
			undone = true
			data.receipts[purchaseId] = nil
			hand[purchaseId] = nil
			if next(hand) == nil then
				data.giftCredits[giftKey] = nil
			end
		end
end

-- The oldest gift of a kind in hand (its receipt's id), or nil.
function GiftLedger.held(data: any, giftKey: string): string?
	local oldest: string? = nil
	local oldestAt = math.huge
	for id, at in pairs(data.giftCredits[giftKey] or {}) do
		if at < oldestAt or (at == oldestAt and (oldest == nil or id < oldest)) then
			oldest, oldestAt = id, at
		end
	end
	return oldest
end

-- A gift is posted: it leaves the hand, and the choice it was bought with.
function GiftLedger.sent(data: any, giftKey: string, purchaseId: string)
	local hand = data.giftCredits[giftKey]
	if hand then
		hand[purchaseId] = nil
		if next(hand) == nil then
			data.giftCredits[giftKey] = nil
		end
	end
	data.giftPending[giftKey] = nil
end

-- How many gifts of each kind are in hand: { [giftKey] = count }.
function GiftLedger.waiting(data: any): { [string]: number }
	local out = {}
	for giftKey, hand in pairs(data.giftCredits or {}) do
		local count = 0
		for _ in pairs(hand) do
			count += 1
		end
		if count > 0 then
			out[giftKey] = count
		end
	end
	return out
end

-- The inbox with a gift in it, under its receipt's id (posting the same receipt again changes nothing).
function GiftLedger.post(inbox: any, purchaseId: string, entry: Entry): { [string]: Entry }
	local out = if type(inbox) == "table" then inbox else {}
	if out[purchaseId] == nil then
		out[purchaseId] = entry
	end
	return out
end

-- Moves what an inbox holds into a profile: a pass is given once however often it arrives. Returns the gifts that gave
-- something new (in the order they were sent) and the ids now dealt with, to take out of the inbox. A gift of a pass
-- this server does not know (`giftable` false: a newer version's) is left in the inbox.
function GiftLedger.collect(data: any, inbox: any, giftable: (string) -> boolean): ({ Entry }, { string })
	local ids = {}
	for id, entry in pairs(if type(inbox) == "table" then inbox else {}) do
		if type(entry) == "table" and type(entry.pass) == "string" and giftable(entry.pass) then
			table.insert(ids, id)
		end
	end
	table.sort(ids, function(a, b)
		local ta, tb = inbox[a].at or 0, inbox[b].at or 0
		if ta ~= tb then
			return ta < tb
		end
		return a < b
	end)
	local given = {}
	for _, id in ipairs(ids) do
		local entry = inbox[id]
		if data.giftedPasses[entry.pass] == nil then
			data.giftedPasses[entry.pass] =
				{ from = entry.from, fromName = entry.fromName, at = entry.at, receipt = id }
			table.insert(given, entry)
		end
	end
	return given, ids
end

-- The inbox without these ids, or nil when nothing is left in it.
function GiftLedger.take(inbox: any, ids: { string }): any
	if type(inbox) ~= "table" then
		return nil
	end
	for _, id in ipairs(ids) do
		inbox[id] = nil
	end
	return if next(inbox) == nil then nil else inbox
end

return GiftLedger
