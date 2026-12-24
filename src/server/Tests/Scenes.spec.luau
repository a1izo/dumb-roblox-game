-- Every venue is a Blender scene with an FBX of its own: the lobby and the meeting room carry the
-- anchors their Luau builds at, and nothing points at the two retired imports (InkboundMaps.fbx,
-- InkboundModels.fbx): every scene names its own file and every prop belongs to a named set.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local ModelCatalog = require(Shared:WaitForChild("ModelCatalog"))
local TaskTypes = require(Shared:WaitForChild("Tasks"):WaitForChild("TaskTypes"))

local Maps = script.Parent.Parent:WaitForChild("Maps")
local SceneBuilder = require(Maps:WaitForChild("SceneBuilder"))

local VENUES = { "Lobby", "Meeting", "Agency", "Campus", "Tokyo" }
local SETS = {
	Core = true,
	Tokyo = true,
	Agency = true,
	Campus = true,
	Lobby = true,
	Meeting = true,
	Scenes = true,
	Cars = true,
	Shops = true,
}

return function(t)
	local describe, it, expect = t.describe, t.it, t.expect

	describe("Scenes", function()
		for _, venue in ipairs(VENUES) do
			it(venue .. " is a scene with an FBX of its own", function()
				local data = SceneBuilder.data(venue)
				expect(data ~= nil).to.equal(true)
				expect(data.fbx).to.equal("DeathsGambitMaps_" .. venue .. ".fbx")
				expect(data.meshPrefix).to.equal("Map_" .. venue .. "_")
				expect(data.calibration).to.equal("Calib_" .. venue)
			end)
		end

		it("gives the lobby every anchor it builds at", function()
			local anchors = SceneBuilder.data("Lobby").layout.anchors
			local missing = {}
			-- The one board (Most Wins), the throne's seat and plaque, the duel's two slates.
			local names = { "spawn", "wins", "throne", "throneplaque", "duel1", "duel2" }
			for _, name in ipairs({ "academyGate", "dummy1", "dummy2", "dummy3" }) do
				table.insert(names, name)
			end
			-- Twelve candle stones, five tableaux.
			for index = 1, 12 do
				table.insert(names, "ready" .. index)
			end
			for index = 1, 5 do
				table.insert(names, "tableau" .. index)
			end
			-- An altar for each case-file drill, the Manual, the arrest (drill id "warrant") and the Oculus.
			for index = 1, #TaskTypes.LIST + 3 do
				table.insert(names, "drill" .. index)
			end
			-- The mini-games: the Spire Ascent's pad, centre and ten checkpoints, the rift's shape and the roof far
			-- under it (the duel's stones are above).
			for _, name in ipairs({ "pkStart", "pkCenter", "rift", "landing" }) do
				table.insert(names, name)
			end
			for index = 1, 10 do
				table.insert(names, "pk" .. index)
			end
			for _, name in ipairs(names) do
				if not anchors[name] then
					table.insert(missing, name)
				end
			end
			expect(table.concat(missing, ", ")).to.equal("")
		end)

		it("keeps only the three games the user kept in the lobby", function()
			-- (the rift dive, the Spire Ascent and the name duel: the others were removed for good on 2026-11-05)
			local anchors = SceneBuilder.data("Lobby").layout.anchors
			for _, name in ipairs({
				"bell",
				"sweep",
				"sweepPad",
				"lanternStart",
				"lantern1",
				"runeStart",
				"runeCenter",
				"rune1",
			}) do
				expect(anchors[name]).to.equal(nil)
			end
		end)

		it("puts the spawn on the terrace, above the plaza", function()
			local anchors = SceneBuilder.data("Lobby").layout.anchors
			expect(anchors.spawn.y > 5).to.equal(true)
			expect(anchors.spawn.rot).to.equal(0)
		end)

		it("leaves no wall of text in the lobby", function()
			local anchors = SceneBuilder.data("Lobby").layout.anchors
			for _, name in ipairs({
				"howto",
				"nextCase",
				"xp",
				"weekly",
				"quests",
				"parkourBoard",
				"runesBoard",
				"academyTitle",
				"academyLine",
			}) do
				expect(anchors[name]).to.equal(nil)
			end
		end)

		it("puts the landing roof far under the rift's middle, wider than the rift", function()
			local anchors = SceneBuilder.data("Lobby").layout.anchors
			local rift, landing = anchors.rift, anchors.landing
			expect(landing.y < -150).to.equal(true)
			expect(math.abs(landing.x - rift.x) < 1).to.equal(true)
			expect(math.abs(landing.z - rift.z) < 1).to.equal(true)
			expect(landing.w > 2 * rift.rx).to.equal(true)
			expect(landing.h > 2 * rift.rz).to.equal(true)
		end)

		it("gives the meeting room its screen, board, a place for everyone and the Specters' spots", function()
			local anchors = SceneBuilder.data("Meeting").layout.anchors
			expect(anchors.screen ~= nil).to.equal(true)
			expect(anchors.board ~= nil).to.equal(true)
			local seats = 0
			while anchors["seat" .. (seats + 1)] do
				seats += 1
				local seat = anchors["seat" .. seats]
				-- Inside the room (60 x 60), clear of the table (26 across).
				local reach = Vector3.new(seat.x, 0, seat.z).Magnitude
				expect(reach > 15 and math.abs(seat.x) < 29 and math.abs(seat.z) < 29).to.equal(true)
			end
			expect(seats >= Config.MAX_PLAYERS).to.equal(true)
			expect(anchors.gallery8 ~= nil).to.equal(true)
		end)
	end)

	describe("ModelCatalog", function()
		it("puts every prop in a named set (none left in the retired InkboundModels.fbx)", function()
			local stray = {}
			for key, info in pairs(ModelCatalog :: any) do
				if not SETS[info.set or ""] then
					table.insert(stray, key)
				end
			end
			table.sort(stray)
			expect(table.concat(stray, ", ")).to.equal("")
		end)
	end)
end
