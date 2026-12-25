-- The sounds chosen for the slots the owner has not filled (Shared/SoundPicks).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Assets = require(Shared:WaitForChild("Assets"))
local EmoteMedia = require(Shared:WaitForChild("EmoteMedia"))
local SoundPicks = require(Shared:WaitForChild("SoundPicks"))

return function(t)
	local describe, it, expect = t.describe, t.it, t.expect

	describe("SoundPicks", function()
		it("names only slots the game has, with a real id and a sane volume and start", function()
			for slot, pick in pairs(SoundPicks.sfx) do
				expect(Assets.sfx[slot] ~= nil).to.equal(true)
				expect(string.match(pick.id, "^%d+$") ~= nil).to.equal(true)
				expect(pick.volume > 0 and pick.volume <= 10).to.equal(true)
				expect((pick.start or 0) >= 0 and (pick.start or 0) < 3).to.equal(true)
				expect(pick.stop == nil or pick.stop > 0.05).to.equal(true)
				expect(pick.speed == nil or (pick.speed >= 0.5 and pick.speed <= 3)).to.equal(true)
				for _, take in ipairs(pick.also or {}) do
					expect(string.match(take.id, "^%d+$") ~= nil and take.id ~= pick.id).to.equal(true)
					expect(take.volume > 0 and take.volume <= 5).to.equal(true)
				end
			end
		end)

		it("offers every take of a slot that has several, and none for the rest", function()
			local wet = SoundPicks.sfx.stepWet
			local takes = SoundPicks.takes("stepWet", Assets.contentId(wet.id))
			expect(takes ~= nil and #takes).to.equal(2)
			expect(SoundPicks.takes("stepHard", Assets.contentId(SoundPicks.sfx.stepHard.id))).to.equal(nil)
			expect(SoundPicks.takes("stepWet", "rbxassetid://1")).to.equal(nil)
		end)

		it("gives every music slot a song", function()
			for _, entry in pairs(Assets.music) do
				expect(Assets.audioId(entry) ~= nil).to.equal(true)
			end
		end)

		it("names only dances the game has", function()
			for clip, pick in pairs(SoundPicks.dances) do
				expect(EmoteMedia.SOUNDS[clip] ~= nil).to.equal(true)
				expect(EmoteMedia.sound(clip) ~= nil).to.equal(true)
				local volume, start = EmoteMedia.level(clip)
				expect(volume > 0 and volume <= 2).to.equal(true)
				expect(start >= 0).to.equal(true)
				expect(string.match(pick.id, "^%d+$") ~= nil).to.equal(true)
			end
		end)

		it("leaves only the spoken lines silent", function()
			for slot, entry in pairs(Assets.sfx) do
				if not Assets.audioId(entry) then
					expect(string.sub(slot, 1, 5)).to.equal("voice")
				end
			end
		end)

		it("never plays over an id of the owner's", function()
			for slot, pick in pairs(SoundPicks.sfx) do
				local entry = Assets.sfx[slot]
				if entry.id ~= "" and not pick.over then
					expect(Assets.audioId(entry)).to.equal(Assets.contentId(entry.id))
					expect(SoundPicks.start(slot, Assets.contentId(entry.id))).to.equal(0)
				else
					expect(Assets.audioId(entry)).to.equal(Assets.contentId(pick.id))
				end
			end
		end)
	end)
end
