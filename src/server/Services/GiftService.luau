-- Gifting a pass to a friend in the same server (the owner, 2026-11-30: VIP, More Emotes and Mass Murderer). Roblox
-- cannot move a game pass to another account, so each is also a developer product (Shared/Products GIFTS) whose
-- receipt gives the pass to the friend chosen. The rules on the data are Data/GiftLedger's; this service asks, pays,
-- posts and collects:
--   1. GiftRequest { action = "gift", pass, userId }: the friend must be in this server, loaded, and without the
--      pass. A gift already in hand is sent at once, free. Otherwise the choice is saved in the buyer's profile and
--      only then does the purchase window open.
--   2. The receipt (MonetizationService) becomes a gift in hand, saved before Roblox hears it was granted.
--   3. The gift is posted to the friend's inbox and leaves the buyer's hand; a friend here collects it at once, one who
--      left collects it when their data next loads.
-- A gift that cannot be posted, or whose friend got the pass in the meantime, stays in the buyer's hand for them to
-- send from the shop. Both players are told what happened.

local DataStoreService = game:GetService("DataStoreService")
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Net = require(Shared:WaitForChild("Net"))
local Products = require(Shared:WaitForChild("Products"))

local Data = script.Parent.Parent:WaitForChild("Data")
local GiftLedger = require(Data:WaitForChild("GiftLedger"))
local ReceiptLedger = require(Data:WaitForChild("ReceiptLedger"))

local Analytics = require(script.Parent.Analytics)
local DataService = require(script.Parent.DataService)
local Match = require(script.Parent.Match)
local PassService = require(script.Parent.PassService)
local RateLimit = require(script.Parent.RateLimit)

local PurchaseGranted = Enum.ProductPurchaseDecision.PurchaseGranted
local NotProcessedYet = Enum.ProductPurchaseDecision.NotProcessedYet

-- Never rename the live store: gifts on their way are in it. Studio test runs use their own.
local STORE_NAME = "LGameGifts_v1" .. (if RunService:IsStudio() then Config.STUDIO_DATASTORE_SUFFIX else "")

local GiftRequest = Net.event("GiftRequest")

local GiftService = {}

local store: DataStore? = nil
do
	local ok, result = pcall(function()
		return DataStoreService:GetDataStore(STORE_NAME)
	end)
	if ok then
		store = result
	end
end

-- Purchase windows open for a gift: ["userId:pass"] = the buyer (so two friends never pay for the same thing at once).
local inFlight: { [string]: Player } = {}
-- Receipts that came and could not be saved yet, by buyer and gift: no new choice may replace theirs.
local unsaved: { [Player]: { [string]: boolean } } = {}
-- A buyer whose gift is being posted (one at a time, so one payment is never posted twice).
local sending: { [Player]: boolean } = {}

local function passName(key: string): string
	local pass = Products.pass(key)
	return if pass then pass.name else key
end

local function giftable(key: string): boolean
	return Products.gift(key) ~= nil
end

local function inboxKey(userId: number): string
	return "gift_" .. userId
end

-- Moves the gifts waiting for a player into their profile (yields).
function GiftService.collect(player: Player)
	local active = store
	local data = DataService.get(player)
	if not active or not data or not DataService.isPersistent(player) then
		return
	end
	local ok, inbox = pcall(function()
		local options = Instance.new("DataStoreGetOptions")
		options.UseCache = false
		return active:GetAsync(inboxKey(player.UserId), options)
	end)
	if not ok then
		warn("[DeathsGambit] Reading gifts failed for " .. player.Name .. ": " .. tostring(inbox))
		return
	end
	if DataService.get(player) ~= data then
		return
	end
	local given, dealt = GiftLedger.collect(data, inbox, giftable)
	if #dealt == 0 then
		return
	end
	for _, entry in ipairs(given) do
		local had = PassService.owns(player, entry.pass)
		PassService.grant(player, entry.pass)
		Analytics.pass(player, "gifted_" .. entry.pass, #PassService.list(player))
		Match.notify(
			player,
			if had
				then string.format("%s sent you %s. You already had it.", entry.fromName, passName(entry.pass))
				else string.format("%s sent you %s.", entry.fromName, passName(entry.pass)),
			"good"
		)
	end
	DataService.push(player)
	-- (out of the inbox only once the profile that holds them is saved: otherwise they are collected again, harmlessly)
	if DataService.saveNow(player) then
		local removed, err = pcall(function()
			active:UpdateAsync(inboxKey(player.UserId), function(old)
				-- (an empty table, not nil: nil would cancel the write and leave the gifts there)
				return GiftLedger.take(old, dealt) or {}
			end)
		end)
		if not removed then
			warn("[DeathsGambit] Clearing gifts failed for " .. player.Name .. ": " .. tostring(err))
		end
	end
end

-- Posts a gift the buyer has in hand to a friend (yields). True when it is on its way.
local function post(buyer: Player, gift: Products.Gift, to: number, toName: string): boolean
	local active = store
	local data = DataService.get(buyer)
	if not data or not DataService.isPersistent(buyer) then
		return false
	end
	local purchaseId = GiftLedger.held(data, gift.key)
	if not purchaseId then
		return false
	end
	local friend = Players:GetPlayerByUserId(to)
	if friend and PassService.owns(friend, gift.pass) then
		GiftLedger.forget(data, gift.key)
		Match.notify(
			buyer,
			string.format("%s already has %s. Your gift is waiting for someone else.", toName, passName(gift.pass)),
			"info"
		)
		return false
	end
	local ok, err = false, "no data store"
	if active then
		ok, err = pcall(function()
			active:UpdateAsync(inboxKey(to), function(old)
				return GiftLedger.post(old, purchaseId, {
					pass = gift.pass,
					from = buyer.UserId,
					fromName = buyer.Name,
					at = os.time(),
				})
			end)
		end)
	end
	if not ok then
		warn("[DeathsGambit] Sending a gift failed: " .. tostring(err))
		Match.notify(buyer, "Your gift could not be sent yet. It is waiting for you.", "bad")
		return false
	end
	-- (the buyer may have left while it was written: their profile table is still this one until it is saved)
	GiftLedger.sent(data, gift.key, purchaseId)
	DataService.saveNow(buyer)
	DataService.push(buyer)
	Analytics.pass(buyer, gift.key, #PassService.list(buyer))
	friend = Players:GetPlayerByUserId(to)
	if friend then
		Match.notify(buyer, string.format("Gift sent. %s has %s now.", toName, passName(gift.pass)), "good")
		task.spawn(GiftService.collect, friend)
	else
		Match.notify(
			buyer,
			string.format("%s left. They get %s when they next join.", toName, passName(gift.pass)),
			"good"
		)
	end
	return true
end

local function send(buyer: Player, gift: Products.Gift, to: number, toName: string)
	if sending[buyer] then
		return
	end
	sending[buyer] = true
	local ok, err = pcall(post, buyer, gift, to, toName)
	sending[buyer] = nil
	if not ok then
		warn("[DeathsGambit] Sending a gift failed: " .. tostring(err))
	end
end

-- A gift's receipt (MonetizationService): saved as a gift in hand, then sent to whom the buyer chose.
function GiftService.processReceipt(receipt, buyer: Player, gift: Products.Gift): Enum.ProductPurchaseDecision
	local data = DataService.get(buyer)
	if not data or not DataService.isPersistent(buyer) then
		return NotProcessedYet
	end
	local waiting = unsaved[buyer] or {}
	unsaved[buyer] = waiting
	waiting[gift.key] = true
	local choice = GiftLedger.chosen(data, gift.key)
	local status, undo = GiftLedger.receive(data, receipt.PurchaseId, gift.key, os.time())
	if status == "duplicate" then
		waiting[gift.key] = nil
		return PurchaseGranted
	elseif status ~= "granted" then
		return NotProcessedYet
	end
	if not DataService.saveNow(buyer) then
		if undo then
			undo()
		end
		DataService.push(buyer)
		return NotProcessedYet
	end
	waiting[gift.key] = nil
	ReceiptLedger.prune(data.receipts, os.time())
	DataService.push(buyer)
	if choice then
		task.spawn(send, buyer, gift, choice.to, choice.toName)
	else
		Match.notify(buyer, "Your gift is waiting. Pick a friend for it in the shop.", "good")
	end
	return PurchaseGranted
end

local function flightKey(userId: number, pass: string): string
	return userId .. ":" .. pass
end

local function onRequest(buyer: Player, payload)
	if type(payload) ~= "table" or payload.action ~= "gift" or not RateLimit.allow(buyer, "gift", 1) then
		return
	end
	local gift = if type(payload.pass) == "string" then Products.gift(payload.pass) else nil
	if not gift or type(payload.userId) ~= "number" then
		return
	end
	if Match.get(buyer) then
		Match.notify(buyer, "Send gifts from the lobby.", "bad")
		return
	end
	local data = DataService.get(buyer)
	if not data or not DataService.isPersistent(buyer) then
		Match.notify(buyer, "Gifts are off while your data is not saving.", "bad")
		return
	end
	local friend = Players:GetPlayerByUserId(payload.userId)
	if not friend or friend == buyer then
		return
	end
	if not DataService.isPersistent(friend) then
		Match.notify(buyer, friend.Name .. " is still joining. Try again in a moment.", "bad")
		return
	end
	if PassService.owns(friend, gift.pass) then
		Match.notify(buyer, string.format("%s already has %s.", friend.Name, passName(gift.pass)), "info")
		return
	end
	local key = flightKey(friend.UserId, gift.pass)
	if inFlight[key] and inFlight[key] ~= buyer then
		Match.notify(buyer, string.format("Someone is already sending %s that.", friend.Name), "bad")
		return
	end
	if GiftLedger.held(data, gift.key) then
		send(buyer, gift, friend.UserId, friend.Name)
		return
	end
	if gift.id == 0 then
		Match.notify(buyer, "Gifts are not on sale yet.", "bad")
		return
	end
	if sending[buyer] or (unsaved[buyer] and unsaved[buyer][gift.key]) then
		Match.notify(buyer, "Your last gift is still on its way. Try again in a moment.", "bad")
		return
	end
	GiftLedger.choose(data, gift.key, friend.UserId, friend.Name, os.time())
	if not DataService.saveNow(buyer) then
		GiftLedger.forget(data, gift.key)
		Match.notify(buyer, "Could not save your choice. Try again.", "bad")
		return
	end
	if buyer.Parent ~= Players then
		return
	end
	inFlight[key] = buyer
	MarketplaceService:PromptProductPurchase(buyer, gift.id)
end

local function release(buyer: Player)
	for key, holder in pairs(inFlight) do
		if holder == buyer then
			inFlight[key] = nil
		end
	end
end

function GiftService.init()
	GiftRequest.OnServerEvent:Connect(onRequest)
	MarketplaceService.PromptProductPurchaseFinished:Connect(function(userId: number, productId: number, bought)
		local gift = Products.giftById(productId)
		local buyer = Players:GetPlayerByUserId(userId)
		if not gift or not buyer then
			return
		end
		release(buyer)
		-- (closed without buying: the choice goes; a receipt that came anyway would leave the gift in hand)
		local data = DataService.get(buyer)
		if not bought and data then
			GiftLedger.forget(data, gift.key)
			DataService.saveSoon(buyer)
		end
	end)
	DataService.ProfileLoaded:Connect(function(player, data)
		for key in pairs(data.giftedPasses) do
			PassService.grant(player, key)
		end
		task.spawn(GiftService.collect, player)
		if next(GiftLedger.waiting(data)) ~= nil then
			task.delay(6, function()
				if player.Parent == Players then
					Match.notify(player, "You have a gift waiting. Send it from the shop.", "info")
				end
			end)
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		release(player)
		unsaved[player] = nil
		sending[player] = nil
	end)
end

return GiftService
