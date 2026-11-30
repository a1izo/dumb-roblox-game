-- The Season ledger (season dates, tiers, rewards paid once each, a new season starting again; the case's points
-- in ProgressRules.apply, switched off 2026-11-16 when the Ledger left the shop), and the season's emote sold now.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Cosmetics = require(Shared:WaitForChild("Cosmetics"))
local Progression = Shared:WaitForChild("Progression")
local Ledger = require(Progression:WaitForChild("Ledger"))
local ProgressRules = require(Progression:WaitForChild("ProgressRules"))
local ShopRotation = require(Shared:WaitForChild("ShopRotation"))

local Migrations = require(script.Parent.Parent:WaitForChild("Data"):WaitForChild("Migrations"))

local DAY = 86400

return function(t)
	local describe, it, expect = t.describe, t.it, t.expect

	describe("Season ledger", function()
		it("runs seasons of six weeks from its first day", function()
			local start = Ledger.START
			expect(Ledger.season(start - 1)).to.equal(0)
			expect(Ledger.season(start)).to.equal(1)
			expect(Ledger.season(start + 42 * DAY - 1)).to.equal(1)
			expect(Ledger.season(start + 42 * DAY)).to.equal(2)
			local from, to = Ledger.bounds(2)
			expect(from).to.equal(start + 42 * DAY)
			expect(to - from).to.equal(42 * DAY)
			expect(Ledger.name(1)).to.equal("The Season of Names")
		end)
		it("pays each tier once, coins or the season's things, and starts again in a new season", function()
			local record = { season = 0, points = 0, tier = 0 }
			expect(#Ledger.add(record, 1, 99)).to.equal(0)
			local reached = Ledger.add(record, 1, 151)
			expect(#reached).to.equal(2)
			expect(reached[1].tier).to.equal(1)
			expect(reached[2].reward.coins).to.equal(72)
			expect(#Ledger.add(record, 1, 0)).to.equal(0)
			reached = Ledger.add(record, 1, 750)
			expect(reached[#reached].tier).to.equal(10)
			expect(reached[#reached].reward.coins).to.equal(Ledger.PURSES[10])
			expect(reached[#reached - 1].reward.item).to.equal("title_s1_bookkeeper")
			reached = Ledger.add(record, 1, 99999)
			expect(reached[#reached].tier).to.equal(Ledger.TIERS)
			expect(reached[#reached].reward.item).to.equal("emote_new_world")
			expect(#Ledger.add(record, 1, 500)).to.equal(0)
			reached = Ledger.add(record, 2, 100)
			expect(record.points).to.equal(100)
			expect(#reached).to.equal(1)
			expect(reached[1].reward.item).to.equal(nil)
			local view = Ledger.view(record, 3)
			expect(view.points).to.equal(0)
		end)
		it("names season things that exist", function()
			for _, season in pairs(Ledger.SEASONS) do
				for tier, id in pairs(season.items) do
					local item = Cosmetics.byId(id) :: any
					-- (the season's own things, pieces from the shop, the titles now earned as achievements, or a specter
					-- form no longer sold since The dead left the shop)
					local earned = item ~= nil
						and (
							item.source == "season"
							or item.source == "achievement"
							or item.source == "retired"
							or item.price ~= nil
						)
					expect(earned and tier <= Ledger.TIERS and tier % 3 == 0).to.equal(true)
				end
			end
		end)
		it("writes no points and pays no tiers now that the Ledger is out of the shop (2026-11-16)", function()
			local data = Migrations.defaults(0)
			local now = Ledger.START + 3 * DAY
			data.ledger = { season = 1, points = 95, tier = 0 }
			local summary = {
				won = true,
				role = "L",
				side = "Team",
				survived = true,
				tasks = 0,
				notesFound = 0,
				correctVotes = 0,
				kills = 0,
				reads = 0,
				arrests = 0,
				duties = 0,
				reports = 0,
				rigs = 0,
				ghost = false,
				xpBefore = 0,
			} :: any
			local result = ProgressRules.apply(data, summary, now)
			expect(ProgressRules.LEDGER).to.equal(false)
			expect(result.ledger).to.equal(nil)
			expect(data.ledger.points).to.equal(95)
			for _, line in ipairs(result.lines) do
				expect(string.find(line.label, "Ledger", 1, true)).to.equal(nil)
			end
		end)
		it("sells the season's emote in the shop now, for 1200", function()
			local newWorld = Cosmetics.byId("emote_new_world") :: any
			expect(newWorld.source).to.equal("shop")
			expect(newWorld.price).to.equal(1200)
			expect(ShopRotation.fullPrice(newWorld, Ledger.START + DAY)).to.equal(1200)
		end)
	end)
end
