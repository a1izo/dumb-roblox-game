-- The premium shop (plan 18): VIP's 1.5x on a case's pay and its quests, the wheel's twelve slots and the death
-- loadout's eight by pass (the extra slots kept when a pass goes), the plain causes anyone may take out of the Manual
-- (one always stays), and gifts (a payment is a gift in hand until it is posted, never twice, never to the wrong
-- friend).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Cosmetics = require(Shared:WaitForChild("Cosmetics"))
local DeathLoadout = require(Shared:WaitForChild("DeathLoadout"))
local EmoteWheel = require(Shared:WaitForChild("EmoteWheel"))
local Products = require(Shared:WaitForChild("Products"))
local ProgressRules = require(Shared:WaitForChild("Progression"):WaitForChild("ProgressRules"))
local VipBonus = require(Shared:WaitForChild("VipBonus"))

local Data = script.Parent.Parent:WaitForChild("Data")
local GiftLedger = require(Data:WaitForChild("GiftLedger"))
local Migrations = require(Data:WaitForChild("Migrations"))

local DAY = 86400

local function joined(list: { string }): string
	return table.concat(list, ",")
end

-- An ownership rule that owns exactly these ids.
local function owning(...: string): (Cosmetics.Item) -> boolean
	local ids = {}
	for _, id in ipairs({ ... }) do
		ids[id] = true
	end
	return function(item: Cosmetics.Item): boolean
		return ids[item.id] == true
	end
end

-- The first eight custom deaths, by id.
local function deaths(count: number): { string }
	local list = {}
	for _, item in ipairs(Cosmetics.ofKind("reason")) do
		if #list < count then
			table.insert(list, item.id)
		end
	end
	return list
end

local function summary(overrides)
	local base = {
		role = "TaskForce",
		side = "Team",
		won = true,
		survived = true,
		tasks = 5,
		notesFound = 1,
		correctVotes = 1,
		kills = 0,
		reads = 0,
		arrests = 0,
		duties = 0,
		reports = 0,
		rigs = 0,
		xpBefore = 0,
	}
	for key, value in pairs(overrides or {}) do
		base[key] = value
	end
	return base
end

local function blankProfile()
	return Migrations.defaults(0)
end

return function(t)
	local describe, it, expect = t.describe, t.it, t.expect

	describe("VIP's bonus", function()
		it("adds half again, halves rounded up", function()
			local coins, xp = VipBonus.extra(100, 50)
			expect(coins).to.equal(50)
			expect(xp).to.equal(25)
			coins, xp = VipBonus.extra(15, 5)
			expect(coins).to.equal(8)
			expect(xp).to.equal(3)
			coins, xp = VipBonus.extra(0, 0)
			expect(coins).to.equal(0)
			expect(xp).to.equal(0)
		end)
		it("shows as one line, kept at the end, whoever added to it", function()
			local lines = { { label = "Case closed", coins = 20, xp = 30 } }
			VipBonus.addLine(lines, 10, 15)
			table.insert(lines, { label = "Quest: Win a match", coins = 80, xp = 80 })
			VipBonus.addLine(lines, 40, 40)
			expect(#lines).to.equal(3)
			expect(lines[3].label).to.equal(VipBonus.LABEL)
			expect(lines[3].coins).to.equal(50)
			expect(lines[3].xp).to.equal(55)
			VipBonus.addLine(lines, 0, 0)
			expect(#lines).to.equal(3)
			local none = {}
			VipBonus.addLine(none, 0, 0)
			expect(#none).to.equal(0)
		end)
		it("pays half again on the quests a case finishes, and on nothing else in the progress", function()
			local now = 20000 * DAY
			local function played(vip: boolean)
				local data = blankProfile()
				data.quests.daily = { period = 20000, items = { { id = "d_win1", progress = 0, done = false } } }
				return ProgressRules.apply(data, summary({ vip = vip }), now)
			end
			local plain, vip = played(false), played(true)
			-- (Win a match pays 80 coins and 80 xp; half again is 40 and 40; the achievements are the same both times)
			expect(vip.coins - plain.coins).to.equal(40)
			expect(vip.xp - plain.xp).to.equal(40)
			local found = nil
			for _, line in ipairs(vip.lines) do
				if line.label == VipBonus.LABEL then
					found = line
				end
			end
			expect(found ~= nil and found.coins).to.equal(40)
			for _, line in ipairs(plain.lines) do
				expect(line.label ~= VipBonus.LABEL).to.equal(true)
			end
		end)
	end)

	describe("The emote wheel's slots", function()
		it("are four, and twelve with More Emotes", function()
			expect(EmoteWheel.count(nil)).to.equal(4)
			expect(EmoteWheel.count({})).to.equal(4)
			expect(EmoteWheel.count({ "vip", "mass_murderer" })).to.equal(4)
			expect(EmoteWheel.count({ "vip", "more_emotes" })).to.equal(12)
			expect(Products.pass(EmoteWheel.PASS) ~= nil).to.equal(true)
			expect(#EmoteWheel.slots({}, 12)).to.equal(12)
			expect(#EmoteWheel.slots({})).to.equal(4)
		end)
		it("start with everyone's three and empty slots", function()
			local slots = EmoteWheel.slots({}, 12)
			expect(slots[1]).to.equal("wave")
			for index = 4, 12 do
				expect(slots[index]).to.equal("")
			end
		end)
		it("take an emote in any of the twelve, and only with the pass", function()
			local wheel = EmoteWheel.set({}, 9, "bow", 12)
			expect(EmoteWheel.slotOf(wheel, "bow", 12)).to.equal(9)
			-- (without the pass the ninth is out of sight and a slot there cannot be set)
			expect(EmoteWheel.slotOf(wheel, "bow", 4)).to.equal(nil)
			expect(joined(EmoteWheel.set({}, 9, "bow", 4)):find("bow")).to.equal(nil)
			expect(EmoteWheel.set({}, 13, "bow", 12)[13]).to.equal(nil)
		end)
		it("keep the extra slots when the pass goes, and give them back with it", function()
			local wheel = EmoteWheel.set({}, 9, "bow", 12)
			-- (a change made without the pass: slot 2 set, the hidden ninth still there)
			wheel = EmoteWheel.set(wheel, 2, "salute", 4)
			expect(wheel[9]).to.equal("bow")
			expect(EmoteWheel.slotOf(wheel, "salute", 12)).to.equal(2)
			expect(EmoteWheel.slotOf(wheel, "bow", 12)).to.equal(9)
		end)
		it("move an emote out of a hidden slot instead of copying it", function()
			local wheel = EmoteWheel.set({}, 9, "bow", 12)
			wheel = EmoteWheel.set(wheel, 2, "bow", 4)
			expect(EmoteWheel.slotOf(wheel, "bow", 12)).to.equal(2)
			expect(EmoteWheel.slots(wheel, 12)[9]).to.equal("")
			local placed, at = EmoteWheel.place(EmoteWheel.set({}, 9, "bow", 12), "bow", 4)
			expect(at).to.equal(4)
			expect(EmoteWheel.slots(placed, 12)[9]).to.equal("")
		end)
		it("put a bought emote in the first empty slot in sight", function()
			local wheel = { "wave", "point", "shrug", "bow", "" }
			local _, at = EmoteWheel.place(wheel, "salute", 4)
			expect(at).to.equal(nil)
			local placed
			placed, at = EmoteWheel.place(wheel, "salute", 12)
			expect(at).to.equal(5)
			expect(EmoteWheel.slotOf(placed, "salute", 12)).to.equal(5)
		end)
		it("never hold a clip twice, or one that is not an emote", function()
			local slots = EmoteWheel.slots({ "wave", "wave", "nonsense", "", "bow", "bow" }, 12)
			expect(slots[1]).to.equal("wave")
			expect(slots[2]).to.equal("")
			expect(slots[3]).to.equal("")
			expect(slots[5]).to.equal("bow")
			expect(slots[6]).to.equal("")
		end)
	end)

	describe("The death loadout's slots", function()
		it("are four, and eight with Mass Murderer", function()
			expect(DeathLoadout.count(nil)).to.equal(4)
			expect(DeathLoadout.count({ "vip", "more_emotes" })).to.equal(4)
			expect(DeathLoadout.count({ "mass_murderer" })).to.equal(8)
			expect(Products.pass(DeathLoadout.PASS) ~= nil).to.equal(true)
			expect(#DeathLoadout.slots({}, 8)).to.equal(8)
		end)
		it("take eight deaths with the pass and write all eight they own", function()
			local ids = deaths(8)
			expect(#ids).to.equal(8)
			local saved = {}
			for index, id in ipairs(ids) do
				saved = DeathLoadout.set(saved, index, id, 8)
			end
			expect(joined(saved)).to.equal(joined(ids))
			expect(#DeathLoadout.usable(saved, owning(table.unpack(ids)), 8)).to.equal(8)
			expect(#DeathLoadout.usable(saved, owning(table.unpack(ids)), 4)).to.equal(4)
			expect(#DeathLoadout.usable(saved, owning(table.unpack(ids)))).to.equal(4)
		end)
		it("keep the deaths in the extra slots when the pass goes", function()
			local ids = deaths(6)
			local saved = {}
			for index, id in ipairs(ids) do
				saved = DeathLoadout.set(saved, index, id, 8)
			end
			-- (a death taken out without the pass: the hidden fifth and sixth stay)
			saved = DeathLoadout.remove(saved, ids[1], 4)
			expect(saved[5]).to.equal(ids[5])
			expect(saved[6]).to.equal(ids[6])
			expect(DeathLoadout.slotOf(saved, ids[5], 8)).to.equal(5)
			expect(DeathLoadout.slotOf(saved, ids[5], 4)).to.equal(nil)
			-- (a hidden slot cannot be set, and a full four give no place for a bought death)
			local _, at = DeathLoadout.place(saved, deaths(8)[8], 4)
			expect(at).to.equal(1)
			local full = DeathLoadout.set(saved, 1, ids[1], 4)
			_, at = DeathLoadout.place(full, deaths(8)[8], 4)
			expect(at).to.equal(nil)
			_, at = DeathLoadout.place(full, deaths(8)[8], 8)
			expect(at).to.equal(7)
		end)
		it("move a death out of a hidden slot instead of copying it", function()
			local ids = deaths(6)
			local saved = DeathLoadout.set({}, 6, ids[6], 8)
			saved = DeathLoadout.set(saved, 1, ids[6], 4)
			expect(DeathLoadout.slotOf(saved, ids[6], 8)).to.equal(1)
			expect(DeathLoadout.slots(saved, 8)[6]).to.equal("")
		end)
	end)

	describe("The plain causes of death", function()
		it("are all there for a profile that never took one out", function()
			expect(joined(DeathLoadout.plain(nil, 0))).to.equal(joined(Config.DEATH_CAUSES))
			expect(joined(DeathLoadout.plain({}, 0))).to.equal(joined(Config.DEATH_CAUSES))
			expect(next(blankProfile().removedCauses)).to.equal(nil)
		end)
		it("can each be taken out and put back by anyone", function()
			local removed = DeathLoadout.setPlain({}, "Disease", false, 0)
			expect(removed ~= nil and removed.Disease).to.equal(true)
			expect(joined(DeathLoadout.plain(removed, 0))).to.equal("Heart attack,Accident")
			removed = DeathLoadout.setPlain(removed, "Disease", true, 0)
			expect(joined(DeathLoadout.plain(removed, 0))).to.equal(joined(Config.DEATH_CAUSES))
		end)
		it("never leave the Manual with none: the last one stays while no custom death is equipped", function()
			local removed = DeathLoadout.setPlain({}, "Heart attack", false, 0)
			removed = DeathLoadout.setPlain(removed, "Disease", false, 0)
			expect(joined(DeathLoadout.plain(removed, 0))).to.equal("Accident")
			expect(DeathLoadout.setPlain(removed, "Accident", false, 0)).to.equal(nil)
			-- (with a custom death equipped the last plain one may go)
			local all = DeathLoadout.setPlain(removed, "Accident", false, 1)
			expect(all ~= nil).to.equal(true)
			expect(#DeathLoadout.plain(all, 1)).to.equal(0)
		end)
		it("bring Heart attack back on its own when nothing else is left", function()
			local all: any = {}
			for _, cause in ipairs(Config.DEATH_CAUSES) do
				all = DeathLoadout.setPlain(all, cause, false, 1)
			end
			expect(#DeathLoadout.plain(all, 1)).to.equal(0)
			-- (the custom death is lost: nothing is left, so Heart attack is in the Manual again, and saved so)
			expect(joined(DeathLoadout.plain(all, 0))).to.equal("Heart attack")
			local repaired, back = DeathLoadout.repair(all, 0)
			expect(back).to.equal(true)
			expect(repaired["Heart attack"]).to.equal(nil)
			expect(repaired.Disease).to.equal(true)
			expect(joined(DeathLoadout.plain(repaired, 0))).to.equal("Heart attack")
			local _, again = DeathLoadout.repair(all, 1)
			expect(again).to.equal(false)
		end)
		it("refuse what is not a plain cause", function()
			expect(DeathLoadout.setPlain({}, "Falling piano", false, 0)).to.equal(nil)
			expect(DeathLoadout.setPlain({}, 7, false, 0)).to.equal(nil)
			expect(DeathLoadout.setPlain({}, nil, false, 0)).to.equal(nil)
			local cleaned = DeathLoadout.repair({ ["Falling piano"] = true, Disease = true, junk = 4 }, 0)
			expect(next(cleaned)).to.equal("Disease")
			expect(cleaned["Falling piano"]).to.equal(nil)
		end)
		it("turn a cause that is not theirs into the first cause they still have", function()
			local heart = Cosmetics.byId(deaths(1)[1]) :: Cosmetics.Item
			-- Heart attack removed: asking for it writes Disease
			expect(DeathLoadout.resolve({}, { "Disease", "Accident" }, "Heart attack")).to.equal("Disease")
			expect(DeathLoadout.resolve({}, { "Disease", "Accident" }, "Accident")).to.equal("Accident")
			expect(DeathLoadout.resolve({}, { "Disease", "Accident" }, 12)).to.equal("Disease")
			-- no plain cause left: the first custom death
			expect(DeathLoadout.resolve({ heart }, {}, "Heart attack")).to.equal(heart.cause)
			expect(DeathLoadout.resolve({ heart }, {}, heart.cause)).to.equal(heart.cause)
			-- nothing at all (cannot be: the Manual always has one): a heart attack, as it always did
			expect(DeathLoadout.resolve({}, {}, "Disease")).to.equal("Heart attack")
		end)
	end)

	describe("Gifts", function()
		it("each give one of the passes, and are developer products of their own", function()
			for _, gift in ipairs(Products.GIFTS) do
				expect(Products.pass(gift.pass) ~= nil).to.equal(true)
				expect(Products.gift(gift.pass) == gift).to.equal(true)
				expect(gift.id == 0 or Products.giftById(gift.id) == gift).to.equal(true)
				expect(string.sub(gift.key, 1, 5)).to.equal("gift_")
			end
			expect(#Products.GIFTS).to.equal(3)
			expect(Products.giftById(0)).to.equal(nil) -- (an unset id never matches)
			expect(Products.gift("coins2x")).to.equal(nil)
			expect(Products.gift("director")).to.equal(nil)
		end)
		it("have no pass for what was taken out, and no id twice", function()
			for _, gone in ipairs({ "coins2x", "director", "emotes", "alias" }) do
				expect(Products.pass(gone)).to.equal(nil)
			end
			local keys = {}
			for _, pass in ipairs(Products.PASSES) do
				expect(keys[pass.key]).to.equal(nil)
				keys[pass.key] = true
			end
			expect(#Products.PASSES).to.equal(3)
		end)
		it("turn a payment into one gift in hand, once, however often the receipt comes", function()
			local data = blankProfile()
			local status, undo = GiftLedger.receive(data, "r1", "gift_vip", 100)
			expect(status).to.equal("granted")
			expect(GiftLedger.held(data, "gift_vip")).to.equal("r1")
			expect(GiftLedger.waiting(data).gift_vip).to.equal(1)
			expect((GiftLedger.receive(data, "r1", "gift_vip", 101))).to.equal("duplicate")
			expect(GiftLedger.waiting(data).gift_vip).to.equal(1)
			expect((GiftLedger.receive(data, "", "gift_vip", 101))).to.equal("invalid")
			expect((GiftLedger.receive(data, nil, "gift_vip", 101))).to.equal("invalid")
			-- (the save failed: the payment is undone, and Roblox will send the receipt again)
			expect(undo ~= nil).to.equal(true)
			if undo then
				undo()
			end
			expect(GiftLedger.held(data, "gift_vip")).to.equal(nil)
			expect(next(GiftLedger.waiting(data))).to.equal(nil)
			expect((GiftLedger.receive(data, "r1", "gift_vip", 102))).to.equal("granted")
		end)
		it("hold the choice the buyer made until the purchase window closes", function()
			local data = blankProfile()
			GiftLedger.choose(data, "gift_vip", 77, "Friend", 50)
			local choice = GiftLedger.chosen(data, "gift_vip")
			expect(choice ~= nil and choice.to).to.equal(77)
			expect(choice ~= nil and choice.toName).to.equal("Friend")
			expect(GiftLedger.chosen(data, "gift_more_emotes")).to.equal(nil)
			GiftLedger.forget(data, "gift_vip")
			expect(GiftLedger.chosen(data, "gift_vip")).to.equal(nil)
		end)
		it("leave the hand when posted, with the choice, and the oldest goes first", function()
			local data = blankProfile()
			GiftLedger.receive(data, "b", "gift_vip", 200)
			GiftLedger.receive(data, "a", "gift_vip", 100)
			GiftLedger.choose(data, "gift_vip", 5, "X", 1)
			expect(GiftLedger.held(data, "gift_vip")).to.equal("a")
			GiftLedger.sent(data, "gift_vip", "a")
			expect(GiftLedger.held(data, "gift_vip")).to.equal("b")
			expect(GiftLedger.chosen(data, "gift_vip")).to.equal(nil)
			GiftLedger.sent(data, "gift_vip", "b")
			expect(next(GiftLedger.waiting(data))).to.equal(nil)
			expect(data.giftCredits.gift_vip).to.equal(nil)
		end)
		it("sit in the inbox under their receipt, and a second post of it changes nothing", function()
			local entry = { pass = "vip", from = 1, fromName = "A", at = 10 }
			local inbox = GiftLedger.post(nil, "r1", entry)
			inbox = GiftLedger.post(inbox, "r1", { pass = "vip", from = 2, fromName = "B", at = 20 })
			expect(inbox.r1.from).to.equal(1)
			inbox = GiftLedger.post(inbox, "r2", { pass = "more_emotes", from = 3, fromName = "C", at = 30 })
			local count = 0
			for _ in pairs(inbox) do
				count += 1
			end
			expect(count).to.equal(2)
		end)
		it("land in the friend's profile once, in the order they were sent, and clear from the inbox", function()
			local friend = blankProfile()
			local inbox = {
				r2 = { pass = "more_emotes", from = 3, fromName = "C", at = 30 },
				r1 = { pass = "vip", from = 1, fromName = "A", at = 10 },
				r3 = { pass = "vip", from = 2, fromName = "B", at = 20 },
			}
			local given, dealt = GiftLedger.collect(friend, inbox, function(pass: string): boolean
				return Products.gift(pass) ~= nil
			end)
			-- (the second VIP gives nothing new, but is dealt with)
			expect(#given).to.equal(2)
			expect(given[1].pass).to.equal("vip")
			expect(given[2].pass).to.equal("more_emotes")
			expect(#dealt).to.equal(3)
			expect(friend.giftedPasses.vip.from).to.equal(1)
			expect(friend.giftedPasses.vip.receipt).to.equal("r1")
			expect(friend.giftedPasses.more_emotes.fromName).to.equal("C")
			expect(GiftLedger.take(inbox, dealt)).to.equal(nil)
			-- again: nothing new
			local resent = { r1 = { pass = "vip", from = 1, fromName = "A", at = 10 } }
			local again = GiftLedger.collect(friend, resent, function()
				return true
			end)
			expect(#again).to.equal(0)
		end)
		it("leave a gift of a pass this version does not know where it is", function()
			local friend = blankProfile()
			local inbox = { r1 = { pass = "future_pass", from = 1, fromName = "A", at = 10 } }
			local given, dealt = GiftLedger.collect(friend, inbox, function(pass: string): boolean
				return Products.gift(pass) ~= nil
			end)
			expect(#given).to.equal(0)
			expect(#dealt).to.equal(0)
			expect(friend.giftedPasses.future_pass).to.equal(nil)
			expect(GiftLedger.take(inbox, dealt) ~= nil).to.equal(true)
			-- (malformed entries are never collected)
			local odd = { a = "junk", b = { pass = 4 } }
			local g, d = GiftLedger.collect(friend, odd, function()
				return true
			end)
			expect(#g + #d).to.equal(0)
		end)
	end)

	describe("The profile", function()
		it("gains the premium shop's fields at v13 and loses nothing", function()
			expect(Migrations.CURRENT >= 13).to.equal(true)
			local old = blankProfile()
			old.v = 12
			old.removedCauses = nil
			old.giftedPasses = nil
			old.giftPending = nil
			old.giftCredits = nil
			old.emoteWheel = { "wave", "", "", "", "", "", "", "", "bow", "", "", "salute" }
			old.deathLoadout = { "", "", "", "", "", "", "", deaths(1)[1] }
			local data = Migrations.migrate(old, 0)
			expect(data.v).to.equal(Migrations.CURRENT)
			expect(next(data.removedCauses)).to.equal(nil)
			expect(next(data.giftedPasses)).to.equal(nil)
			expect(next(data.giftPending)).to.equal(nil)
			expect(next(data.giftCredits)).to.equal(nil)
			expect(data.emoteWheel[9]).to.equal("bow")
			expect(data.emoteWheel[12]).to.equal("salute")
			expect(data.deathLoadout[8]).to.equal(deaths(1)[1])
			-- (everyone starts with all three plain causes)
			expect(joined(DeathLoadout.plain(data.removedCauses, 0))).to.equal(joined(Config.DEATH_CAUSES))
		end)
	end)
end
