-- The cosmetic shop: buy with coins earned in matches, then equip in the lobby. Items from
-- the daily rotation can only be bought while they are featured; VIP and earned items
-- cannot be bought at all. An emote is not worn: a bought one goes on the emote wheel's first
-- empty slot (EmoteService), and so is a custom death: it goes in the first empty death slot
-- (Shared/DeathLoadout: four, eight with Mass Murderer), and the slot buttons move it. The plain causes of death are
-- taken out of the Manual and put back here too. It also keeps what the shop needs to remember for browsing
-- (Shared/ShopBrowse): the new cards already looked at. The wishlist was taken out of the shop on 2026-11-16 (the
-- user's word); old wishlists are only emptied of bought cards.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Cosmetics = require(Shared:WaitForChild("Cosmetics"))
local DeathLoadout = require(Shared:WaitForChild("DeathLoadout"))
local Net = require(Shared:WaitForChild("Net"))
local ShopBrowse = require(Shared:WaitForChild("ShopBrowse"))
local ShopRotation = require(Shared:WaitForChild("ShopRotation"))

local Analytics = require(script.Parent.Analytics)
local CosmeticsService = require(script.Parent.CosmeticsService)
local DataService = require(script.Parent.DataService)
local EmoteService = require(script.Parent.EmoteService)
local Match = require(script.Parent.Match)
local PassService = require(script.Parent.PassService)
local RateLimit = require(script.Parent.RateLimit)

local ShopRequest = Net.event("ShopRequest")

local ShopService = {}

-- Can this item be bought right now? Returns (ok, reason).
function ShopService.canBuy(item: Cosmetics.Item, now: number): (boolean, string)
	if not ShopRotation.priceOf(item, now) then
		return false, "That item cannot be bought."
	end
	if ShopRotation.rotates(item, now) then
		if not ShopRotation.isFeatured(item.id, now) then
			return false, "Not for sale today."
		end
	elseif item.source ~= "shop" then
		return false, "That item cannot be bought."
	end
	return true, ""
end

-- The wishlist and Fate, taken out of the shop on 2026-11-16 (the user's word).
local WISHLIST = false

-- The new cards of a suit, looked at (their "New" ribbons go).
local function markSeen(player: Player, ids: any)
	local data = DataService.get(player)
	if not data or type(ids) ~= "table" then
		return
	end
	local now = os.time()
	local changed = false
	for index, id in ipairs(ids) do
		local item = if type(id) == "string" then Cosmetics.byId(id) else nil
		if index > 200 then
			break
		elseif item and ShopBrowse.isNew(item, now) and not data.shopSeen[id] then
			data.shopSeen[id] = true
			changed = true
		end
	end
	if changed then
		ShopBrowse.prune(data.shopSeen, now)
		DataService.push(player)
		DataService.saveSoon(player)
	end
end

-- On arriving: the wished cards in Today's hand (bought ones leave the wishlist).
function ShopService.announceWishes(player: Player)
	local data = DataService.get(player)
	if not data then
		return
	end
	local owns = function(item: Cosmetics.Item): boolean
		return CosmeticsService.owns(player, item)
	end
	for id in pairs(data.wishlist) do
		local item = Cosmetics.byId(id)
		if not item or owns(item) then
			data.wishlist[id] = nil
		end
	end
	-- (the wishlist was taken out of the shop 2026-11-16: no pings for it any more)
	if not WISHLIST then
		return
	end
	local found = ShopBrowse.wishedToday(data.wishlist, owns, ShopRotation.dayOf(os.time()))
	if #found == 0 then
		return
	end
	local names = {}
	for _, item in ipairs(found) do
		table.insert(names, item.name)
	end
	Match.notify(
		player,
		string.format(
			"On sale from your wishlist: %s.",
			if #names == 1 then names[1] else table.concat(names, ", ", 1, #names - 1) .. " and " .. names[#names]
		),
		"good"
	)
end

-- How many death slots the player has now.
local function deathSlots(player: Player): number
	return DeathLoadout.count(PassService.list(player))
end

-- After the loadout or the plain causes change: a Manual with nothing left in it gets Heart attack back.
local function keepOneCause(player: Player, data)
	local removed, back = DeathLoadout.repair(data.removedCauses, #CosmeticsService.deathLoadout(player))
	data.removedCauses = removed
	if back then
		Match.notify(player, "Heart attack is back in your Manual.", "info")
	end
end

-- ShopRequest "cause": { cause, on }, a plain cause into the player's Manual or out of it (everyone's choice, no
-- pass: Shared/DeathLoadout).
local function setCause(player: Player, payload)
	local data = DataService.get(player)
	if not data or type(payload.on) ~= "boolean" then
		return
	end
	if Match.get(player) then
		Match.notify(player, "Change your Manual in the lobby.", "bad")
		return
	end
	local custom = #CosmeticsService.deathLoadout(player)
	local removed = DeathLoadout.setPlain(data.removedCauses, payload.cause, payload.on, custom)
	if not removed then
		if table.find(Config.DEATH_CAUSES, payload.cause) then
			Match.notify(player, "Your Manual needs one cause. Equip a custom death first.", "bad")
		end
		return
	end
	data.removedCauses = removed
	DataService.push(player)
	DataService.saveSoon(player)
end

local function onRequest(player: Player, payload)
	if type(payload) ~= "table" then
		return
	end
	if not RateLimit.allow(player, "shop", 0.3) then
		return
	end
	if payload.action == "seen" then
		markSeen(player, payload.itemIds)
		return
	elseif payload.action == "cause" then
		setCause(player, payload)
		return
	end
	if type(payload.itemId) ~= "string" then
		return
	end
	local data = DataService.get(player)
	local item = Cosmetics.byId(payload.itemId)
	if not data or not item then
		return
	end
	if Match.get(player) then
		Match.notify(player, "Change cosmetics in the lobby.", "bad")
		return
	end
	local action = payload.action
	if action == "wish" then
		-- (the wishlist was taken out 2026-11-16)
		return
	end
	if action == "turn" then
		-- A card of Today's hand turned over (only to see it).
		if ShopRotation.turn(data.shopTurned, ShopRotation.dayOf(os.time()), item.id) then
			DataService.push(player)
			DataService.saveSoon(player)
		end
		return
	end
	if action == "buy" then
		if CosmeticsService.owns(player, item) then
			Match.notify(player, "You already own " .. item.name .. ".", "info")
			return
		end
		local ok, reason = ShopService.canBuy(item, os.time())
		if not ok then
			Match.notify(player, reason, "bad")
			return
		end
		local price = ShopRotation.priceOf(item, os.time()) :: number
		if data.coins < price then
			Match.notify(player, "Not enough Reál for " .. item.name .. ".", "bad")
			return
		end
		data.coins -= price
		Analytics.coins(player, -price, data.coins, "Shop", item.id)
		data.owned[item.id] = true
		data.wishlist[item.id] = nil
		if item.kind == "emote" then
			local slot = EmoteService.placeBought(player, data, item.emote)
			Match.notify(
				player,
				if slot
					then string.format("Bought %s. Added to wheel slot %d.", item.name, slot)
					else "Bought " .. item.name .. ".",
				"good"
			)
		elseif item.kind == "reason" then
			local loadout, slot = DeathLoadout.place(data.deathLoadout, item.id, deathSlots(player))
			data.deathLoadout = loadout
			Match.notify(
				player,
				if slot
					then string.format("Bought %s. Added to death slot %d.", item.name, slot)
					else "Bought " .. item.name .. ".",
				"good"
			)
		else
			data.equipped[Cosmetics.slotOf(item)] = item.id
			Match.notify(player, "Bought and equipped " .. item.name .. ".", "good")
		end
		CosmeticsService.grantSets(player)
		CosmeticsService.grantMilestones(player)
	elseif action == "equip" then
		if item.kind == "emote" or not CosmeticsService.owns(player, item) then
			return
		end
		if item.kind == "reason" then
			-- (a death takes the first empty slot; the slot buttons put one in another)
			local loadout, slot = DeathLoadout.place(data.deathLoadout, item.id, deathSlots(player))
			data.deathLoadout = loadout
			if not slot then
				Match.notify(player, "All your death slots are full. Pick a slot.", "bad")
				return
			end
		else
			data.equipped[Cosmetics.slotOf(item)] = item.id
		end
	elseif action == "deathSlot" then
		-- A custom death into one of the player's death slots (payload.slot, from 1), or out of its slot (payload.clear).
		if item.kind ~= "reason" or not CosmeticsService.owns(player, item) then
			return
		end
		if payload.clear == true then
			data.deathLoadout = DeathLoadout.remove(data.deathLoadout, item.id, deathSlots(player))
		elseif type(payload.slot) == "number" then
			data.deathLoadout = DeathLoadout.set(data.deathLoadout, payload.slot, item.id, deathSlots(player))
		else
			return
		end
		keepOneCause(player, data)
	elseif action == "unequip" then
		if item.kind == "reason" then
			data.deathLoadout = DeathLoadout.remove(data.deathLoadout, item.id, deathSlots(player))
			keepOneCause(player, data)
		else
			local slot = Cosmetics.slotOf(item)
			if data.equipped[slot] == item.id then
				data.equipped[slot] = nil
			end
		end
	elseif action == "stance" then
		-- An emote that can be a stance becomes yours (picked again: none).
		if not item.stance or not CosmeticsService.owns(player, item) then
			return
		end
		data.stance = if data.stance == item.id then "" else item.id
	else
		return
	end
	DataService.push(player)
	DataService.saveSoon(player)
	CosmeticsService.apply(player)
end

function ShopService.init()
	ShopRequest.OnServerEvent:Connect(onRequest)
	DataService.ProfileLoaded:Connect(function(player)
		-- (a moment after arriving, once the lobby is on screen)
		task.delay(6, function()
			if player.Parent then
				ShopService.announceWishes(player)
			end
		end)
	end)
end

return ShopService
