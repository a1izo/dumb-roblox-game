-- Name matching for the Death Note and the warrant, and the chat/note name filter.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local NameUtil = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("NameUtil"))

return function(t)
	local describe, it, expect = t.describe, t.it, t.expect

	describe("NameUtil.matches", function()
		it("accepts the exact name", function()
			expect(NameUtil.matches("Haruto Kisaragi", "Haruto", "Kisaragi")).to.equal(true)
		end)
		it("ignores capital letters", function()
			expect(NameUtil.matches("haruto KISARAGI", "Haruto", "Kisaragi")).to.equal(true)
		end)
		it("ignores extra spaces", function()
			expect(NameUtil.matches("   Haruto    Kisaragi  ", "Haruto", "Kisaragi")).to.equal(true)
		end)
		it("rejects a typo", function()
			expect(NameUtil.matches("Haruto Kisarogi", "Haruto", "Kisaragi")).to.equal(false)
		end)
		it("rejects a missing space", function()
			expect(NameUtil.matches("HarutoKisaragi", "Haruto", "Kisaragi")).to.equal(false)
		end)
		it("rejects the reversed order", function()
			expect(NameUtil.matches("Kisaragi Haruto", "Haruto", "Kisaragi")).to.equal(false)
		end)
		it("rejects only a first name", function()
			expect(NameUtil.matches("Haruto", "Haruto", "Kisaragi")).to.equal(false)
		end)
	end)

	describe("NameUtil.containsFullName", function()
		it("finds the name inside a sentence", function()
			expect(NameUtil.containsFullName("I think it's Mei Tachibana!", "Mei", "Tachibana")).to.equal(true)
		end)
		it("finds the name without spaces or with punctuation", function()
			expect(NameUtil.containsFullName("mei.tachibana", "Mei", "Tachibana")).to.equal(true)
			expect(NameUtil.containsFullName("MEITACHIBANA", "Mei", "Tachibana")).to.equal(true)
		end)
		it("finds the reversed name order", function()
			expect(NameUtil.containsFullName("Tachibana Mei", "Mei", "Tachibana")).to.equal(true)
		end)
		it("allows single letters and partial names", function()
			expect(NameUtil.containsFullName("M _ I  T _ C H", "Mei", "Tachibana")).to.equal(false)
			expect(NameUtil.containsFullName("her first name is Mei", "Mei", "Tachibana")).to.equal(false)
		end)
		it("finds the name split over words and over messages", function()
			expect(NameUtil.containsFullName("me i tachi bana", "Mei", "Tachibana")).to.equal(true)
			expect(NameUtil.containsAcross({ "it's mei", "tachibana!" }, "Mei", "Tachibana")).to.equal(true)
			expect(NameUtil.containsAcross({ "Tachi", "bana", "Mei" }, "Mei", "Tachibana")).to.equal(true)
			expect(NameUtil.containsAcross({ "Mei", "is nice" }, "Mei", "Tachibana")).to.equal(false)
		end)
	end)

	describe("NameUtil.publicName", function()
		it("is the username, not the display name", function()
			expect(NameUtil.publicName({ Name = "xX_Walker_77", DisplayName = "Walker" })).to.equal("xX_Walker_77")
		end)
	end)

	describe("NameUtil.twoLines", function()
		it("leaves a short name whole", function()
			expect(NameUtil.twoLines("Vale")).to.equal("Vale")
			expect(NameUtil.twoLines("builderman")).to.equal("builderman")
		end)
		it("breaks a long one at a seam near its middle", function()
			expect(NameUtil.twoLines("xX_NightWatcher_Xx")).to.equal("xX_Night\nWatcher_Xx")
			expect(NameUtil.twoLines("moonlit_detective01")).to.equal("moonlit_\ndetective01")
			expect(NameUtil.twoLines("TheQuietOne_77777")).to.equal("TheQuiet\nOne_77777")
		end)
		it("breaks at the middle when there is no seam, and loses nothing", function()
			expect(NameUtil.twoLines("abcdefghijkl")).to.equal("abcdef\nghijkl")
			local name = "WWWWWWWWWWWWWWWWWWWW"
			expect((string.gsub(NameUtil.twoLines(name), "\n", ""))).to.equal(name)
		end)
	end)

	describe("NameUtil.dealRealNames", function()
		local FIRSTS = { "Mei", "Ren", "Haruto", "Sora" }
		local LASTS = { "Sato", "Ito", "Mori", "Kato" }
		local function names(dealt)
			local out = {}
			for _, name in ipairs(dealt) do
				table.insert(out, name.first .. " " .. name.last)
			end
			return table.concat(out, ", ")
		end

		it("deals the pools in order when no shown name gets in the way", function()
			local dealt = NameUtil.dealRealNames(FIRSTS, LASTS, { { "Builder1" }, { "Nobody_2" } })
			expect(names(dealt)).to.equal("Mei Sato, Ren Ito")
			expect(#FIRSTS).to.equal(4) -- the pools passed in are left alone
		end)
		it("never deals a player a name their own username or display name spells", function()
			local dealt = NameUtil.dealRealNames(FIRSTS, LASTS, { { "xX_m3ei_Mei", "Sato Fan" }, { "Plain" } })
			expect(dealt[1].first).to.equal("Ren")
			expect(dealt[1].last).to.equal("Ito")
			expect(dealt[2].first).to.equal("Mei")
			expect(dealt[2].last).to.equal("Sato")
		end)
		it("never deals a full name another player's username spells, either way round", function()
			local dealt = NameUtil.dealRealNames(FIRSTS, LASTS, { { "Plain" }, { "sato_mei99" } })
			expect(names({ dealt[1] })).to.equal("Mei Ito")
			expect(NameUtil.containsFullName("sato_mei99", dealt[2].first, dealt[2].last)).to.equal(false)
		end)
		it("gives a full table its own names, none of them spelled by anyone, nobody sharing a part", function()
			local pools = require(ReplicatedStorage.Shared.NamePools)
			local shown = {}
			for i = 1, 12 do
				local first, last = pools.FIRST_NAMES[i], pools.LAST_NAMES[i]
				table.insert(shown, { first .. "_" .. last, string.upper(first) .. i })
			end
			local dealt = NameUtil.dealRealNames(pools.FIRST_NAMES, pools.LAST_NAMES, shown)
			expect(#dealt).to.equal(12)
			local seen = {}
			for i, name in ipairs(dealt) do
				expect(seen[name.first]).to.equal(nil)
				expect(seen[name.last]).to.equal(nil)
				seen[name.first], seen[name.last] = true, true
				for _, own in ipairs(shown[i]) do
					local letters = NameUtil.lettersOnly(own)
					expect(string.find(letters, string.lower(name.first), 1, true)).to.equal(nil)
					expect(string.find(letters, string.lower(name.last), 1, true)).to.equal(nil)
				end
				for _, list in ipairs(shown) do
					for _, other in ipairs(list) do
						expect(NameUtil.containsFullName(other, name.first, name.last)).to.equal(false)
					end
				end
			end
		end)
		it("still deals a name when the pools cannot manage that", function()
			local dealt = NameUtil.dealRealNames({ "Mei" }, { "Sato" }, { { "MeiSato" } })
			expect(names(dealt)).to.equal("Mei Sato")
		end)
	end)

	describe("NameUtil.normalize", function()
		it("lowercases, trims and collapses spaces", function()
			expect(NameUtil.normalize("  Ren \t  ITO ")).to.equal("ren ito")
		end)
	end)
end
