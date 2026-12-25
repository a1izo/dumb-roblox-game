-- The look: venue presets under phase moods, the vote's creeping red, Low graphics, and the
-- bloom threshold that keeps lit avatars from glowing.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local LightingPresets = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("LightingPresets"))

local function redness(color: Color3): number
	return color.R - (color.G + color.B) / 2
end

return function(t)
	local describe, it, expect = t.describe, t.it, t.expect
	local agency = LightingPresets.pick("map", "TaskForceHQ")

	describe("LightingPresets.pick", function()
		it("finds each venue and falls back to Bureau HQ for unknown maps", function()
			expect(LightingPresets.pick("lobby")).to.equal(LightingPresets.lobby)
			expect(LightingPresets.pick("meeting")).to.equal(LightingPresets.meeting)
			expect(LightingPresets.pick("map", "Nowhere")).to.equal(agency)
		end)
	end)

	describe("LightingPresets.resolve", function()
		it("keeps the venue's look in the investigation", function()
			local look = LightingPresets.resolve(agency, LightingPresets.moodFor("Investigation"))
			expect(look.exposure).to.be.near(agency.exposure)
			expect(look.keyScale).to.be.near(agency.lamps)
		end)
		it("gives the meeting a strong key light and dark edges", function()
			local look = LightingPresets.resolve(LightingPresets.meeting, LightingPresets.moodFor("Meeting"))
			expect(look.keyScale > 1).to.equal(true)
			expect(look.fillScale < 0.5).to.equal(true)
		end)
		it("lets red creep in over the vote", function()
			local vote = LightingPresets.moodFor("Vote")
			local early = LightingPresets.resolve(LightingPresets.meeting, vote, { progress = 0 })
			local late = LightingPresets.resolve(LightingPresets.meeting, vote, { progress = 1 })
			expect(redness(late.tint) > redness(early.tint)).to.equal(true)
			expect(late.exposure < early.exposure).to.equal(true)
		end)
		it("picks the ending's grade from the winning side", function()
			expect(LightingPresets.moodFor("Outro", "Kira")).to.equal(LightingPresets.moods.OutroHand)
			expect(LightingPresets.moodFor("Outro", "Team")).to.equal(LightingPresets.moods.OutroAgency)
		end)
		it("puts the lamps out in Bureau HQ's blackout: dark, with a red cast", function()
			local base = LightingPresets.resolve(agency, LightingPresets.moodFor("Investigation"))
			local dark = LightingPresets.resolve(agency, LightingPresets.moods.Blackout)
			expect(LightingPresets.moods.Blackout ~= nil).to.equal(true)
			expect(dark.keyScale).to.equal(0)
			expect(dark.fillScale).to.equal(0)
			expect(dark.exposure < base.exposure).to.equal(true)
			expect(redness(dark.tint) > redness(base.tint)).to.equal(true)
		end)
		it("drops bloom and haze and most shadows on Low graphics", function()
			local look = LightingPresets.resolve(agency, LightingPresets.NEUTRAL, { low = true })
			expect(look.bloom).to.equal(0)
			expect(look.haze).to.equal(0)
			expect(look.keyLights <= 2).to.equal(true)
		end)
		it("maps lowness from the graphics quality: none from level 7 up, all of it at level 1", function()
			expect(LightingPresets.lowness(21)).to.equal(0)
			expect(LightingPresets.lowness(LightingPresets.LOW_UNDER)).to.equal(0)
			expect(LightingPresets.lowness(1)).to.equal(1)
			expect(LightingPresets.lowness(3) > LightingPresets.lowness(5)).to.equal(true)
			expect(LightingPresets.lowness(nil)).to.equal(0)
			expect(LightingPresets.lowness(0)).to.be.near(0.25)
		end)
		it(
			"gives a map at a low quality a plainer look: more colour and depth, fill under the cap, no bloom change",
			function()
				for _, mapId in ipairs({ "TokyoDistrict", "TaskForceHQ", "UniversityCampus" }) do
					local p = LightingPresets.maps[mapId]
					local full = LightingPresets.resolve(p, LightingPresets.NEUTRAL, { lowness = 0 })
					local low = LightingPresets.resolve(p, LightingPresets.NEUTRAL, { lowness = 1 })
					expect(low.saturation > full.saturation).to.equal(true)
					expect(low.contrast > full.contrast).to.equal(true)
					expect(low.density >= full.density).to.equal(true)
					expect(low.bloom).to.equal(full.bloom)
					local brightest = math.max(low.ambient.R, low.ambient.G, low.ambient.B)
					expect(brightest <= math.max(56 / 255, full.ambient.R, full.ambient.G, full.ambient.B) + 1e-6).to.equal(
						true
					)
					-- (the fill is never lowered to make room)
					expect(brightest >= math.max(full.ambient.R, full.ambient.G, full.ambient.B) - 1e-6).to.equal(true)
					expect(LightingPresets.resolve(p, LightingPresets.NEUTRAL).saturation).to.equal(full.saturation)
				end
			end
		)
		it("keeps the rebuilt maps readable at night", function()
			-- Maps rebuilt at full size get a night you can see in (the moods still darken them). Noir since
			-- 2026-11-02, seen in play tests at full quality: the fill stays low so the lamps' pools are the
			-- light (at 66 and up it lit every surface evenly and the rooms read flat) but above the 28 at
			-- which HQ read black, so an unlit corner still shows a silhouette.
			for _, mapId in ipairs({ "TokyoDistrict", "TaskForceHQ", "UniversityCampus" }) do
				local p = LightingPresets.maps[mapId]
				local brightest = math.max(p.ambient.R, p.ambient.G, p.ambient.B)
				expect(p.exposure >= 0).to.equal(true)
				expect(brightest >= 32 / 255 - 1e-6).to.equal(true)
				expect(brightest <= 56 / 255 + 1e-6).to.equal(true) -- (Color3 keeps float32: 56 / 255 read back is a hair over)
				-- Mist and haze make the mood, but another player must stay recognisable at ~80 studs.
				expect(p.density <= 0.45).to.equal(true)
				local grim = LightingPresets.resolve(p, LightingPresets.moods.Blackout)
				expect(grim.exposure < p.exposure).to.equal(true)
			end
		end)
		it("rains on Tokyo outside and keeps the rain's amount in the shops and the metro", function()
			local tokyo = LightingPresets.maps.TokyoDistrict
			expect(tokyo.rain >= 1).to.equal(true)
			-- Indoors the cells stop under the roof by themselves and the rain is heard muffled, so
			-- the amount stays; only the street has lightning.
			for _, id in ipairs({ "TokyoDistrict_Inside", "TokyoDistrict_Under" }) do
				expect(LightingPresets.maps[id].rain).to.equal(tokyo.rain)
				expect(LightingPresets.maps[id].lightning).to.equal(false)
			end
		end)
		it("snows on the campus, inside and out, and nowhere else", function()
			local campus = LightingPresets.maps.UniversityCampus
			local inside = LightingPresets.maps.UniversityCampus_Inside
			expect(campus.snow > 0).to.equal(true)
			expect(campus.rain).to.equal(0)
			expect(campus.lightning).to.equal(false)
			-- Indoors the flakes stop under the roof by themselves; the amount stays, so prints keep
			-- appearing outside the windows.
			expect(inside.snow).to.equal(campus.snow)
			expect(inside.exposure <= campus.exposure).to.equal(true)
			for id, p in pairs(LightingPresets.maps) do
				if string.sub(id, 1, #"UniversityCampus") ~= "UniversityCampus" then
					expect(p.snow).to.equal(0)
				end
			end
			expect(LightingPresets.lobby.snow).to.equal(0)
			expect(LightingPresets.meeting.snow).to.equal(0)
		end)
		it("gives the lobby the realm's sky (no sun) and keeps every other venue's", function()
			expect(LightingPresets.lobby.realmSky).to.equal(true)
			expect(LightingPresets.meeting.realmSky).to.equal(nil)
			for _, p in pairs(LightingPresets.maps) do
				expect(p.realmSky).to.equal(nil)
			end
		end)
		it("hangs each map's own overcast sky over it and its inside looks, and none over the rest", function()
			-- It rains or snows on all three maps: no stars, no moon's disc, the map's cloud instead.
			local skies = { TokyoDistrict = "Tokyo", TaskForceHQ = "Agency", UniversityCampus = "Campus" }
			for id, p in pairs(LightingPresets.maps) do
				local own = skies[id] or skies[string.match(id, "^(%a+)_") or ""]
				expect(own ~= nil).to.equal(true)
				expect(p.sky).to.equal(own)
				expect(LightingPresets.resolve(p, LightingPresets.NEUTRAL).sky).to.equal(own)
			end
			expect(LightingPresets.lobby.sky).to.equal(nil)
			expect(LightingPresets.meeting.sky).to.equal(nil)
			expect(LightingPresets.resolve(LightingPresets.lobby, LightingPresets.NEUTRAL).realmSky).to.equal(true)
		end)
		it("uses the realistic numbers only where Roblox draws the realistic style", function()
			expect(LightingPresets.realness(LightingPresets.REAL_FROM - 1)).to.equal(0)
			expect(LightingPresets.realness(LightingPresets.REAL_FROM)).to.equal(1)
			expect(LightingPresets.realness(21, true)).to.equal(1)
			-- (Automatic hides the level: a phone leans to the flat look, a computer to the realistic one)
			local phone, computer = LightingPresets.realness(0, true), LightingPresets.realness(0, false)
			expect(phone > 0 and phone < computer and computer < 1).to.equal(true)
			expect(LightingPresets.realness(nil, false)).to.equal(computer)
		end)
		it("leaves the flat look as it was and lifts every place under the realistic style", function()
			local places = { lobby = LightingPresets.lobby, meeting = LightingPresets.meeting }
			for id, p in pairs(LightingPresets.maps) do
				places[id] = p
			end
			for _, p in pairs(places) do
				local flat = LightingPresets.resolve(p, LightingPresets.NEUTRAL)
				local none = LightingPresets.resolve(p, LightingPresets.NEUTRAL, { real = 0 })
				local full = LightingPresets.resolve(p, LightingPresets.NEUTRAL, { real = 1 })
				expect(none.exposure).to.equal(flat.exposure)
				expect(none.kinds.spot).to.equal(1)
				expect(none.shadowGain).to.equal(1)
				expect(none.widen).to.equal(1)
				expect(full.exposure > flat.exposure).to.equal(true)
				expect(full.ambient.G > flat.ambient.G).to.equal(true)
				expect(full.envDiffuse <= 1 and full.envSpecular <= 1).to.equal(true)
			end
		end)
		it("never lets bloom catch lit skin", function()
			for _, venue in ipairs({ "lobby", "meeting" }) do
				expect(LightingPresets.pick(venue).bloomThreshold >= 1.8).to.equal(true)
			end
			for _, p in pairs(LightingPresets.maps) do
				expect(p.bloomThreshold >= 1.8).to.equal(true)
			end
		end)
	end)
end
