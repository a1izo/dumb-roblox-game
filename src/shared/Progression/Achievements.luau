--!strict
-- Lifetime achievements. Each one checks a number in the profile against a goal; many give
-- a title. badgeId: the Roblox badge to award (BADGES below; 0 = no badge).

local Terms = require(script.Parent.Parent.Terms)

local Achievements = {}

export type Achievement = {
	id: string,
	name: string,
	text: string,
	path: { string }, -- where the number lives in the profile, from data (for example stats.wins)
	goal: number,
	coins: number,
	title: string?, -- cosmetic id of a title it unlocks
	badgeId: number,
}

-- The Roblox badge of each achievement that has one, created 2026-12-26 (pictures: art/scripts/badge_icons.py, which also
-- draws win_cultist, survive10, arrest1 and ink1: not created yet, Roblox gives five free badges a day).
Achievements.BADGES = {
	first_case = 889459981515845,
	first_win = 4344183522759938,
	win_hand = 4434666831974508,
	win_zero = 2638475593876047,
	win_agent = 3623165136642303,
	win_butler = 1694233793425116,
} :: { [string]: number }

local function a(
	id: string,
	name: string,
	text: string,
	path: { string },
	goal: number,
	coins: number,
	title: string?
): Achievement
	return {
		id = id,
		name = name,
		text = text,
		path = path,
		goal = goal,
		coins = coins,
		title = title,
		badgeId = Achievements.BADGES[id] or 0,
	}
end

Achievements.LIST = {
	a("first_case", "First case", "Play your first match.", { "stats", "matches" }, 1, 25),
	a("regular", "Regular", "Play 10 matches.", { "stats", "matches" }, 10, 50),
	a("veteran", "Veteran", "Play 50 matches.", { "stats", "matches" }, 50, 150, "title_veteran"),
	a("career", "Career detective", "Play 100 matches.", { "stats", "matches" }, 100, 250),
	a("lifer", "Lifer", "Play 250 matches.", { "stats", "matches" }, 250, 500, "title_lifer"),
	a("first_win", "Case closed", "Win a match.", { "stats", "wins" }, 1, 25),
	a("winner10", "Closer", "Win 10 matches.", { "stats", "wins" }, 10, 100),
	a("winner50", "Unbeaten", "Win 50 matches.", { "stats", "wins" }, 50, 300, "title_unbeaten"),
	a("winner100", "Legend of the case", "Win 100 matches.", { "stats", "wins" }, 100, 500),
	a("tasks10", "Paperwork", "Work 10 case files.", { "stats", "tasks" }, 10, 25),
	a("tasks100", "Archivist", "Work 100 case files.", { "stats", "tasks" }, 100, 150, "title_archivist"),
	a("tasks500", "Workaholic", "Work 500 case files.", { "stats", "tasks" }, 500, 400),
	a("notes1", "Scrap of paper", "Find a paper note.", { "stats", "notesFound" }, 1, 25),
	a("notes25", "Paper trail", "Find 25 paper notes.", { "stats", "notesFound" }, 25, 200, "title_papertrail"),
	a("votes1", "Pointed finger", Terms.f("Vote for {hand}."), { "stats", "correctVotes" }, 1, 25),
	a(
		"votes25",
		"Sharp eye",
		Terms.f("Vote for {hand} 25 times."),
		{ "stats", "correctVotes" },
		25,
		250,
		"title_sharpeye"
	),
	a("survive10", "Hard to kill", "Survive 10 matches.", { "stats", "survived" }, 10, 100),
	a("survive50", "Unwritten", "Survive 50 matches.", { "stats", "survived" }, 50, 300, "title_unwritten"),
	-- (the Season ledger's titles, earned here since the ledger left the shop, 2026-11-16)
	a("bookkeeper", "Bookkeeper", "Work 250 case files.", { "stats", "tasks" }, 250, 200, "title_s1_bookkeeper"),
	a("accountant", "Death's Accountant", "Play 150 matches.", { "stats", "matches" }, 150, 300, "title_s1_accountant"),
	a("scribe", "Night Scribe", "Find 75 paper notes.", { "stats", "notesFound" }, 75, 200, "title_s2_scribe"),
	a("witness", "The Last Witness", "Survive 25 matches.", { "stats", "survived" }, 25, 300, "title_s2_witness"),
	-- (the lost souls were taken out 2026-11-16: these two count haunts on the map now)
	a("souls10", "Ferryman", "Haunt the living 10 times.", { "stats", "haunts" }, 10, 50),
	a(
		"souls100",
		"Shepherd of souls",
		"Haunt the living 100 times.",
		{ "stats", "haunts" },
		100,
		250,
		"title_shepherd"
	),
	a("ink1", "First entry", Terms.f("Write a name in {grimoire} and see it come true."), { "stats", "kills" }, 1, 25),
	a("ink25", "Writer's callus", "25 names come true.", { "stats", "kills" }, 25, 250, "title_inkstained"),
	a("arrest1", "Warrant served", Terms.f("Arrest {hand} as {zero}."), { "stats", "arrests" }, 1, 50),
	a(
		"arrest10",
		"Handcuffs",
		Terms.f("Arrest {hand} 10 times as {zero}."),
		{ "stats", "arrests" },
		10,
		300,
		"title_handcuffs"
	),
	a("reads10", "Second sight", "Read 10 real names with the eyes.", { "stats", "reads" }, 10, 100),
	a("win_hand", "Written", Terms.f("Win as {hand}."), { "stats", "roles", "Kira", "won" }, 1, 50), -- terms:ok
	a("win_cultist", "Devoted", Terms.f("Win as a {cultist}."), { "stats", "roles", "Follower", "won" }, 1, 50),
	a("win_zero", "Checkmate", Terms.f("Win as {zero}."), { "stats", "roles", "L", "won" }, 1, 50),
	a("win_butler", "At your service", "Win as the Butler.", { "stats", "roles", "Watari", "won" }, 1, 50), -- terms:ok
	a(
		"win_agent",
		Terms.f("{Agent} of the case"),
		Terms.f("Win as an {agent}."),
		{ "stats", "roles", "TaskForce", "won" },
		1,
		50
	),
	a("streak7", "Night shift", "Keep a 7-day streak.", { "streak", "best" }, 7, 100),
} :: { Achievement }

local byId: { [string]: Achievement } = {}
for _, achievement in ipairs(Achievements.LIST) do
	byId[achievement.id] = achievement
end

function Achievements.byId(id: string): Achievement?
	return byId[id]
end

-- The current number for an achievement in a profile.
function Achievements.value(data: any, achievement: Achievement): number
	local node = data
	for _, key in ipairs(achievement.path) do
		if type(node) ~= "table" then
			return 0
		end
		node = node[key]
	end
	return if type(node) == "number" then node else 0
end

return Achievements
