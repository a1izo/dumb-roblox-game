-- The debug panel's server side (F2 in a play test). It lets a tester drive every part of the
-- game alone: start a match at once on any map, skip or pause phases, change roles mid-match,
-- kill / vote out / arrest / revive anyone, hand out the Oculus, names and paper, call meetings,
-- sabotage, fill the task bar, add test bots that play, preview maps and cutscenes, and change
-- the profile.
--
-- Who may use it: only the user ids in Config.DEBUG_USER_IDS (realALEXTEM and Kenshi_89), in a Studio play test
-- (Config.STUDIO_DEBUG) as in a live server. Test bots work in live servers too. Allowed players
-- get the attribute LDebug, which shows the panel on their screen.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Cosmetics = require(Shared:WaitForChild("Cosmetics"))
local ModelCatalog = require(Shared:WaitForChild("ModelCatalog"))
local ModelLibrary = require(Shared:WaitForChild("ModelLibrary"))
local NameUtil = require(Shared:WaitForChild("NameUtil"))
local Net = require(Shared:WaitForChild("Net"))
local Products = require(Shared:WaitForChild("Products"))
local RoleLogic = require(Shared:WaitForChild("RoleLogic"))
local Terms = require(Shared:WaitForChild("Terms"))
local TimeUtil = require(Shared:WaitForChild("Progression"):WaitForChild("TimeUtil"))

local Server = script.Parent.Parent
local Migrations = require(Server:WaitForChild("Data"):WaitForChild("Migrations"))
local Maps = Server:WaitForChild("Maps")
local MapContract = require(Maps:WaitForChild("MapContract"))
local Mechanics = require(Maps:WaitForChild("Mechanics"))
local SceneBuilder = require(Maps:WaitForChild("SceneBuilder"))

local ArrestService = require(script.Parent.ArrestService)
local CaseFileService = require(script.Parent.CaseFileService)
local CharacterService = require(script.Parent.CharacterService)
local DataService = require(script.Parent.DataService)
local DeathNoteService = require(script.Parent.DeathNoteService)
local Elimination = require(script.Parent.Elimination)
local EventLog = require(script.Parent.EventLog)
local EyesService = require(script.Parent.EyesService)
local GhostService = require(script.Parent.GhostService)
local MapService = require(script.Parent.MapService)
local Match = require(script.Parent.Match)
local MatchmakingService = require(script.Parent.MatchmakingService)
local MonetizationService = require(script.Parent.MonetizationService)
local NoteService = require(script.Parent.NoteService)
local PassService = require(script.Parent.PassService)
local RoleService = require(script.Parent.RoleService)
local RoundService = require(script.Parent.RoundService)
local SabotageService = require(script.Parent.SabotageService)
local TaskBarService = require(script.Parent.TaskBarService)
local VoteService = require(script.Parent.VoteService)

local Bots = require(Server:WaitForChild("Debug"):WaitForChild("Bots"))

local DebugRemote = Net.event("Debug")
local BriefingRemote = Net.event("Briefing")
local RevealRemote = Net.event("Reveal")

local DebugService = {}

local IS_STUDIO = RunService:IsStudio()
DebugService.ENABLED = (IS_STUDIO and Config.STUDIO_DEBUG == true) or #(Config.DEBUG_USER_IDS or {}) > 0

local watching: { [Player]: boolean } = {}
local previewInfo = nil

-- Only the users in Config.DEBUG_USER_IDS, in a Studio play test as in a live server.
function DebugService.allowed(player: Player): boolean
	return table.find(Config.DEBUG_USER_IDS or {}, player.UserId) ~= nil
end

local function reply(player: Player, text: string, kind: string?)
	Match.notify(player, "[debug] " .. text, kind or "secret")
end

-- Everyone who can be targeted: the match's players first, then the rest of the server.
local function person(userId: any)
	if type(userId) ~= "number" then
		return nil, nil
	end
	local ps = Match.getByUserId(userId)
	local player = if ps then ps.player else Players:GetPlayerByUserId(userId) or Bots.byUserId(userId)
	return ps, player
end

local function rootOf(player: any): BasePart?
	local character = player and player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root else nil
end

local function teleport(player: any, cframe: CFrame)
	local character = player and player.Character
	if character then
		character:PivotTo(cframe + Vector3.new(0, 3, 0))
	end
end

-- Snapshot -----------------------------------------------------------------------------------

local function snapshot(viewer: Player)
	if Match.active then
		previewInfo = nil -- a match replaced the preview
	end
	local people = {}
	local seen = {}
	local function add(player: any)
		if not player or seen[player] then
			return
		end
		seen[player] = true
		local ps = Match.get(player)
		table.insert(people, {
			userId = player.UserId,
			name = player.Name,
			role = if ps then ps.role else nil,
			realName = if ps then ps.realName else nil,
			alive = if ps then ps.alive else nil,
			status = if ps then ps.status else nil,
			bot = Bots.is(player),
			me = player == viewer,
			ready = MatchmakingService.isReady(player),
			eyes = if ps and ps.eyes then math.ceil(ps.eyes.lifeLeft) else nil,
			carrying = if ps and ps.carrying then ps.carrying.kind else nil,
			tasks = if ps then ps.tasksThisRound else nil,
			ace = ps ~= nil and ps.isAce,
			fakeAce = ps ~= nil and ps.fakeAce,
			forced = RoleService.debugForced[player.UserId],
		})
	end
	for _, ps in ipairs(Match.list) do
		add(ps.player)
	end
	for _, player in ipairs(Players:GetPlayers()) do
		add(player)
	end
	for _, bot in ipairs(Bots.list) do
		add(bot)
	end
	local passes = {}
	for _, pass in ipairs(Products.PASSES) do
		table.insert(passes, { key = pass.key, name = pass.name, owned = PassService.owns(viewer, pass.key) })
	end
	local roles = {}
	for _, id in ipairs(RoleLogic.ALL) do
		table.insert(roles, { id = id, name = Terms.role(id, "Name") })
	end
	local data = DataService.get(viewer)
	local places = { stations = {}, areas = {} }
	local map = Match.map or previewInfo
	if map then
		for _, station in ipairs(map.stations or {}) do
			table.insert(places.stations, { id = station.id, name = station.name })
		end
		for _, area in ipairs(map.areas or {}) do
			table.insert(places.areas, area.name)
		end
	end
	return {
		places = places,
		match = {
			active = Match.active,
			phase = Match.phase,
			round = Match.round,
			endsAt = Match.phaseEndsAt,
			paused = Match.debugPaused,
			mapId = Match.mapId,
			mapName = Match.mapName,
			winner = Match.winner,
			nextMap = MapService.nextMapId(),
			running = MatchmakingService.isRunning(),
			taskBar = Match.taskBar,
		},
		settings = {
			timeScale = Config.STUDIO_TIME_SCALE,
			skipCutscenes = Config.STUDIO_SKIP_PRESENTATION,
			scenes = not SceneBuilder.disabled,
			botsAuto = Bots.autoPlay,
			botsKill = Bots.handKills,
			voteTarget = Bots.voteTarget,
			botsAllowed = true, -- (live servers too since 2026-11-19, the user's word: only debug users ever get the panel)
			previewing = previewInfo ~= nil,
		},
		people = people,
		maps = MapService.list(),
		roles = roles,
		passes = passes,
		profile = if data then { coins = data.coins, xp = data.xp } else nil,
	}
end

local function pushSnapshots()
	for player in pairs(watching) do
		if player.Parent == Players then
			DebugRemote:FireClient(player, "snapshot", snapshot(player))
		else
			watching[player] = nil
		end
	end
end

-- Commands -------------------------------------------------------------------------------------

local function needMatch(player: Player): boolean
	if not Match.active then
		reply(player, "No match is running.", "bad")
		return false
	end
	return true
end

local function needTarget(player: Player, args): any
	local ps = Match.getByUserId(if type(args) == "table" then args.userId else nil)
	if not ps then
		reply(player, "Pick someone who is in the match.", "bad")
	end
	return ps
end

local UNIQUE = { Kira = true, L = true, Watari = true }

local PHASES = { Intro = true, Briefing = true, Investigation = true, Meeting = true, Vote = true }
-- The order of the phases inside a cycle (free roam, then its meeting).
local ROUND_ORDER = { Investigation = 1, Meeting = 2, Vote = 3, Verdict = 4 }

local COMMANDS: { [string]: (Player, any) -> () } = {}

-- Match flow

COMMANDS.startMatch = function(player)
	if MatchmakingService.isRunning() then
		reply(player, "A match is already running.", "bad")
		return
	end
	if previewInfo then
		MapService.destroy()
		previewInfo = nil
	end
	local list = {}
	for _, other in ipairs(Players:GetPlayers()) do
		table.insert(list, other)
	end
	for _, bot in ipairs(Bots.list) do
		table.insert(list, bot)
	end
	while #list > Config.MAX_PLAYERS do
		table.remove(list)
	end
	if MatchmakingService.startNow(list) then
		reply(player, string.format("Starting on %s with %d players.", MapService.nextMapName(), #list), "good")
	else
		reply(player, "Could not start (the match loop is busy).", "bad")
	end
end

COMMANDS.nextMap = function(player, args)
	if type(args) == "table" and MapService.forceNext(tostring(args.mapId)) then
		reply(player, "The next match is on " .. MapService.nextMapName() .. ".", "good")
	end
end

COMMANDS.nextPhase = function(player)
	if needMatch(player) then
		Match.phaseEndsAt = workspace:GetServerTimeNow()
		reply(player, "Ending " .. Terms.phase(Match.phase) .. ".")
	end
end

COMMANDS.skipTo = function(player, args)
	if not needMatch(player) or type(args) ~= "table" or not PHASES[args.phase] then
		return
	end
	local round = if type(args.round) == "number" then math.floor(args.round) else nil
	local phase = args.phase
	if (phase == "Intro" or phase == "Briefing") and Match.phase ~= "Intro" then
		reply(player, "The intro and briefing only come once, at the start.", "bad")
		return
	end
	if round then
		local here = ROUND_ORDER[Match.phase] or 0
		local later = round > Match.round or (round == Match.round and (ROUND_ORDER[phase] or 0) > here)
		if not later then
			reply(player, "That point of the match has passed (or does not exist).", "bad")
			return
		end
	end
	Match.debugSkipTo = { phase = phase, round = round }
	Match.phaseEndsAt = workspace:GetServerTimeNow()
	reply(player, "Skipping to " .. Terms.phase(args.phase) .. (if round then " of round " .. round else "") .. ".")
end

COMMANDS.pause = function(player)
	if needMatch(player) then
		Match.debugPaused = not Match.debugPaused
		Match.pushState()
		reply(player, if Match.debugPaused then "Phase timer paused." else "Phase timer running.")
	end
end

COMMANDS.addTime = function(player, args)
	if not needMatch(player) then
		return
	end
	local seconds = if type(args) == "table" then tonumber(args.seconds) or 0 else 0
	local now = workspace:GetServerTimeNow()
	Match.phaseEndsAt = math.max(now + 1, Match.phaseEndsAt + seconds)
	Match.pushState()
	reply(player, string.format("%+d s (%d s left).", seconds, math.floor(Match.phaseEndsAt - now)))
end

COMMANDS.timeScale = function(player, args)
	local scale = if type(args) == "table" then tonumber(args.value) else nil
	if scale and scale > 0 then
		Config.STUDIO_TIME_SCALE = scale
		reply(player, string.format("Phase lengths x%.2f (from the next phase on).", scale))
	end
end

COMMANDS.skipCutscenes = function(player)
	Config.STUDIO_SKIP_PRESENTATION = not Config.STUDIO_SKIP_PRESENTATION
	reply(player, if Config.STUDIO_SKIP_PRESENTATION then "Cutscene phases skipped." else "Cutscene phases play.")
end

COMMANDS.win = function(player, args)
	if not needMatch(player) then
		return
	end
	local side = if type(args) == "table" and args.side == "Kira" then "Kira" else "Team"
	Match.declareWinner(side, "Debug: forced win.")
	reply(player, (if side == "Kira" then Terms.role("Kira", "Name") else Terms.side("Team", "Name")) .. " wins.")
end

COMMANDS.endMatch = function(player)
	if not needMatch(player) then
		return
	end
	Match.debugFastEnd = true
	Match.debugSkipTo = nil
	Match.declareWinner("Team", "Debug: the match was ended.")
	Match.phaseEndsAt = workspace:GetServerTimeNow()
	reply(player, "Ending the match (no outro).")
end

-- Roles

COMMANDS.setRole = function(player, args)
	if not needMatch(player) then
		return
	end
	local ps = needTarget(player, args)
	local role = if type(args) == "table" then args.role else nil
	if not ps or not table.find(RoleLogic.ALL, role) then
		return
	end
	local old = ps.role
	if old == role then
		return
	end
	-- Unique roles swap with whoever held them, so there is still one Hand, Zero and Butler.
	if UNIQUE[role] then
		for _, other in ipairs(Match.list) do
			if other ~= ps and other.role == role then
				other.role = old
				Match.notify(other.player, "[debug] Your role is now " .. Terms.role(old, "Name") .. ".", "secret")
			end
		end
	end
	ps.role = role
	ps.writeReadyAt = 0
	ps.sabotageReadyAt = 0
	ps.arrestUsed = false
	ps.fakeAce = false
	-- Ace's title follows the Ace role.
	for _, other in ipairs(Match.list) do
		if other.role == "L" then
			other.isAce = true
		elseif not other.fakeAce then
			other.isAce = false
		end
	end
	EventLog.add(string.format("Debug: %s became %s.", ps.publicName, Terms.role(role, "a")), "role")
	Match.pushAllPrivate()
	Match.notify(ps.player, "[debug] Your role is now " .. Terms.role(role, "Name") .. ".", "secret")
	reply(player, string.format("%s is now %s.", ps.publicName, Terms.role(role, "Name")), "good")
end

COMMANDS.forceRole = function(player, args)
	if type(args) ~= "table" or type(args.userId) ~= "number" then
		return
	end
	local role = args.role
	if role == nil or role == "" then
		RoleService.debugForced[args.userId] = nil
		reply(player, "Role for the next match: random.")
	elseif table.find(RoleLogic.ALL, role) then
		RoleService.debugForced[args.userId] = role
		reply(player, "Role for the next match: " .. Terms.role(role, "Name") .. ".")
	end
end

-- People

COMMANDS.kill = function(player, args)
	local ps = needTarget(player, args)
	if ps and ps.alive then
		-- (a plain cause, or a custom death's: its scene plays)
		local known = type(args.cause) == "string"
			and (table.find(Config.DEATH_CAUSES, args.cause) ~= nil or Cosmetics.reasonByCause(args.cause) ~= nil)
		local cause = if known then args.cause else "Heart attack"
		DeathNoteService.debugKill(ps, cause)
	end
end

COMMANDS.voteOut = function(player, args)
	local ps = needTarget(player, args)
	if not ps or not ps.alive then
		return
	end
	-- The real verdict: cutscene, announcement, and removal at the climax.
	VoteService.present({
		counts = { { name = ps.publicName, count = 3, userId = ps.userId }, { name = "Skip", count = 1 } },
		removed = ps,
		votesAgainst = 3,
		valid = {},
		tie = false,
		total = 4,
	})
end

COMMANDS.arrest = function(player, args)
	local ps = needTarget(player, args)
	if ps and ps.alive then
		ArrestService.debugServe(ps)
	end
end

COMMANDS.leave = function(player, args)
	local ps, target = person(if type(args) == "table" then args.userId else nil)
	if Bots.is(target) then
		Bots.remove(target)
		reply(player, target.Name .. " removed.")
	elseif ps and ps.alive then
		Elimination.eliminate(ps, "left", nil, ps.publicName .. " left the investigation.", {})
		Match.announce(ps.publicName .. " left the case", "They disconnected.", "neutral", true)
	end
end

COMMANDS.revive = function(player, args)
	local ps = needTarget(player, args)
	if not ps or ps.alive then
		return
	end
	ps.alive = true
	ps.status = "alive"
	ps.cause = nil
	ps.eliminatedRound = nil
	GhostService.forget(ps.player)
	local character = ps.player.Character
	if character then
		character:SetAttribute("LHeldBody", nil)
		character:SetAttribute("Specter", nil)
	end
	CharacterService.load(ps.player)
	Match.pushState()
	Match.pushAllPrivate()
	reply(player, ps.publicName .. " is alive again.", "good")
end

COMMANDS.eyes = function(player, args)
	local ps = needTarget(player, args)
	if ps and ps.alive then
		EyesService.debugGrant(ps)
		reply(player, Terms.f("{who} has {eyes}.", { who = ps.publicName }))
	end
end

COMMANDS.learnAll = function(player, args)
	local ps = needTarget(player, args)
	if ps then
		EyesService.debugLearnAll(ps)
		reply(player, ps.publicName .. " now knows every real name.")
	end
end

COMMANDS.manualReady = function(player, args)
	local ps = needTarget(player, args)
	if ps then
		DeathNoteService.debugReady(ps)
		ps.sabotageReadyAt = 0
		Match.pushPrivate(ps)
		reply(player, ps.publicName .. ": the Manual and sabotage are ready.")
	end
end

COMMANDS.sabotage = function(player, args)
	local ps = needTarget(player, args)
	local kind = if type(args) == "table" then args.kind else nil
	if ps and ps.alive and type(kind) == "string" then
		local ok = SabotageService.run(ps, kind, true)
		reply(
			player,
			if ok then "Sabotage: " .. kind .. "." else "That sabotage did not work here.",
			if ok then "good" else "bad"
		)
	end
end

COMMANDS.meeting = function(player)
	if needMatch(player) then
		Match.requestMeeting("bell", nil)
		reply(player, "Meeting called.")
	end
end

COMMANDS.taskBar = function(player, args)
	if needMatch(player) then
		local share = if type(args) == "table" then tonumber(args.share) or 0.9 else 0.9
		TaskBarService.debugFill(share)
		reply(player, string.format("Task bar at %d / %d.", Match.taskBar.done, Match.taskBar.total))
	end
end

COMMANDS.butlerPick = function(player)
	local pending = ArrestService.pending()
	if pending then
		ArrestService.botPick(pending.butler)
		reply(player, "The Butler picked at random.")
	else
		reply(player, "The Butler has nothing to pick right now.", "bad")
	end
end

COMMANDS.sheet = function(player, args)
	local ps = needTarget(player, args)
	if ps and ps.alive then
		reply(player, if NoteService.debugGiveSheet(ps) then "Blank sheet given." else "They already carry paper.")
	end
end

COMMANDS.flash = function(player, args)
	local ps = needTarget(player, args)
	if ps and ps.alive then
		local station = CaseFileService.debugFinish(ps)
		reply(player, if station then "Case file finished at " .. station .. "." else "No station nearby.")
	end
end

COMMANDS.freeze = function(player, args)
	local _, target = person(if type(args) == "table" then args.userId else nil)
	if target then
		CharacterService.setFrozen(target, args.on == true)
		reply(player, if args.on then "Frozen." else "Unfrozen.")
	end
end

-- Fly or noclip for a real player (not a bot): the server flags them and their own client obeys (DebugPanel.init).
local POWERS = { fly = "LDebugFly", noclip = "LDebugNoclip" }
COMMANDS.power = function(player, args)
	local attribute = if type(args) == "table" and type(args.power) == "string" then POWERS[args.power] else nil
	local target = if type(args) == "table" and type(args.userId) == "number" then Players:GetPlayerByUserId(args.userId) else nil
	if not attribute or not target then
		reply(player, "Pick a real player in People first (bots cannot fly).", "bad")
		return
	end
	local on = args.on == true
	target:SetAttribute(attribute, if on then true else nil)
	reply(player, string.format("%s %s for %s.", args.power, if on then "on" else "off", target.Name), "good")
end

COMMANDS.tpTo = function(player, args)
	local _, target = person(if type(args) == "table" then args.userId else nil)
	local root = rootOf(target)
	if root then
		teleport(player, root.CFrame * CFrame.new(0, 0, 4))
	end
end

COMMANDS.bring = function(player, args)
	local _, target = person(if type(args) == "table" then args.userId else nil)
	local root = rootOf(player)
	if root and target then
		teleport(target, root.CFrame * CFrame.new(0, 0, -4))
	end
end

COMMANDS.tpPlace = function(player, args)
	local place = if type(args) == "table" then args.place else nil
	local map = Match.map or previewInfo
	if place == "lobby" then
		teleport(player, MapService.lobbySpawn())
	elseif place == "map" and map then
		teleport(player, map.spawns[1])
	elseif place == "meeting" and Match.map and Match.map.meeting then
		teleport(player, Match.map.meeting.seats[1])
	elseif type(place) == "string" and string.sub(place, 1, 8) == "station:" and map then
		for _, station in ipairs(map.stations) do
			if station.id == string.sub(place, 9) then
				teleport(player, station.desk.CFrame * CFrame.new(0, -1.5, -3.5))
			end
		end
	elseif type(place) == "string" and string.sub(place, 1, 5) == "area:" and map then
		local area = map.areas[tonumber(string.sub(place, 6)) or 0]
		if area then
			teleport(player, CFrame.new(area.position))
		end
	else
		reply(player, "Nothing to go to (no match or preview for that).", "bad")
	end
end

-- Test bots

COMMANDS.addBots = function(player, args)
	local count = if type(args) == "table" then tonumber(args.count) or 1 else 1
	local made = Bots.add(count)
	reply(player, string.format("Added %d bot(s). They join the next match (READY or Start match).", #made), "good")
end

COMMANDS.fillBots = function(player, args)
	local wanted =if type(args) == "table" then tonumber(args.total) or Config.MIN_PLAYERS else Config.MIN_PLAYERS
	local count = #Players:GetPlayers() + #Bots.list
	if count < wanted then
		Bots.add(wanted - count)
	end
	reply(player, string.format("%d players and bots in the server.", #Players:GetPlayers() + #Bots.list))
end

COMMANDS.removeBots = function(player)
	Bots.removeAll()
	reply(player, "All bots removed.")
end

COMMANDS.botsAuto = function(player)
	Bots.autoPlay = not Bots.autoPlay
	reply(player, if Bots.autoPlay then "Bots play on their own." else "Bots only follow orders.")
end

COMMANDS.botsKill = function(player)
	Bots.handKills = not Bots.handKills
	reply(player, if Bots.handKills then "A bot Hand writes names." else "A bot Hand spares everyone.")
end

COMMANDS.botsVote = function(player, args)
	local target = if type(args) == "table" then args.target else nil
	Bots.voteTarget = if target == "skip" or type(target) == "number" then target else nil
	reply(player, "Bots vote: " .. (if target == "skip" then "skip" elseif target then "for the pick" else "at random"))
end

COMMANDS.botOrder = function(player, args)
	if type(args) ~= "table" then
		return
	end
	local _, bot = person(args.userId)
	if not Bots.is(bot) then
		reply(player, "Pick a bot first.", "bad")
		return
	end
	local root = rootOf(player)
	reply(player, Bots.order(bot, tostring(args.action), args.target, if root then root.Position else nil))
end

-- Maps and the world

COMMANDS.preview = function(player, args)
	if Match.active or MatchmakingService.isRunning() then
		reply(player, "Map previews only work between matches.", "bad")
		return
	end
	local mapId = if type(args) == "table" then tostring(args.mapId) else ""
	local ok, info = pcall(MapService.build, mapId)
	if not ok then
		reply(player, "The map failed to build: " .. tostring(info), "bad")
		return
	end
	info.model:SetAttribute("Preview", true)
	previewInfo = info
	teleport(player, info.spawns[1])
	reply(player, "Previewing " .. info.name .. ". Close the preview to go back.", "good")
end

COMMANDS.closePreview = function(player)
	if previewInfo then
		MapService.destroy()
		previewInfo = nil
	end
	teleport(player, MapService.lobbySpawn())
end

COMMANDS.scenes = function(player)
	SceneBuilder.disabled = not SceneBuilder.disabled
	MapService.rebuildLobby()
	if previewInfo and not Match.active then
		local id = previewInfo.id
		MapService.destroy()
		previewInfo = MapService.build(id)
		previewInfo.model:SetAttribute("Preview", true)
	end
	reply(
		player,
		if SceneBuilder.disabled
			then "Greybox lobby, meeting room and maps (the next map too)."
			else "Blender scenes (when imported; the next map too)."
	)
end

COMMANDS.contract = function(player)
	local info = Match.map or previewInfo
	if not info then
		reply(player, "Build a map first (start a match or preview one).", "bad")
		return
	end
	local problems = MapContract.validateBuilt(info)
	for _, problem in ipairs(MapContract.validateCrowd(info.layout or {})) do
		table.insert(problems, problem)
	end
	for _, problem in ipairs(problems) do
		warn("[DeathsGambit debug] " .. info.name .. ": " .. problem)
	end
	reply(
		player,
		if #problems == 0 then "Map contract: all clear." else #problems .. " problem(s), listed in the Output.",
		if #problems == 0 then "good" else "bad"
	)
end

-- The running map's own mechanic (Maps/Mechanics): Tokyo's "status", "walk" and "cars" (turn the
-- lamps) and the campus's "tracks" (how many prints).
COMMANDS.mechanic = function(player, args)
	if not needMatch(player) then
		return
	end
	local command = if type(args) == "table" and type(args.command) == "string" then args.command else "status"
	local answer = Mechanics.debug(command, args)
	reply(
		player,
		answer or string.format("%s's mechanic has no '%s'.", tostring(Mechanics.currentId() or "This map"), command),
		if answer then nil else "bad"
	)
end

-- Every imported prop in a row far from the lobby, each with a red arrow where its front
-- should face (-Z, the way props are made and placed). A prop whose front does not follow its
-- arrow is turned wrong.
local GALLERY_AT = Vector3.new(0, 0, -400)
local GALLERY_ROW = 10 -- props per row
local GALLERY_ROW_GAP = 26 -- studs between rows

-- A player-sized dummy (5 studs tall) at the start of each row, to judge a prop's scale.
local function galleryDummy(folder: Instance, at: Vector3)
	local grey = Color3.fromRGB(150, 150, 156)
	for _, spec in ipairs({
		{ Vector3.new(2, 2, 1), Vector3.new(0, 3, 0) },
		{ Vector3.new(1.2, 1.2, 1.2), Vector3.new(0, 4.6, 0) },
		{ Vector3.new(0.9, 2, 0.9), Vector3.new(-0.5, 1, 0) },
		{ Vector3.new(0.9, 2, 0.9), Vector3.new(0.5, 1, 0) },
		{ Vector3.new(0.8, 2, 0.8), Vector3.new(-1.45, 3, 0) },
		{ Vector3.new(0.8, 2, 0.8), Vector3.new(1.45, 3, 0) },
	}) do
		local part = Instance.new("Part")
		part.Anchored = true
		part.CanCollide = false
		part.Size = spec[1]
		part.Color = grey
		part.CFrame = CFrame.new(at + spec[2])
		part.Parent = folder
	end
end

-- Every prop (or one set's: args.set = "Tokyo") in rows, each beside a red arrow that points the
-- way its front should face (-Z), with its name and triangle count, a dummy and a lamp per row.
COMMANDS.propGallery = function(player, args)
	local existing = workspace:FindFirstChild("DeathsGambitPropGallery")
	local flip = type(args) == "table" and args.flip == true
	if flip then
		-- Tries the other facing: the half turn off if it was on, on if it was off, then builds the gallery again.
		ModelLibrary.setFacingTurned(not ModelLibrary.facingTurned())
	end
	if existing then
		existing:Destroy()
		if not flip then
			teleport(player, MapService.lobbySpawn())
			reply(player, "Prop gallery closed.")
			return
		end
	end
	for _, key in ipairs({ "Chair", "Car", "Bench", "Desk" }) do
		print("[DeathsGambit] Facing check: " .. ModelLibrary.describeFacing(key))
	end
	local only = if type(args) == "table" and type(args.set) == "string" then args.set else nil
	local folder = Instance.new("Folder")
	folder.Name = "DeathsGambitPropGallery"
	folder.Parent = workspace
	local keys = {}
	for key, info in pairs(ModelCatalog) do
		if not only or (info :: any).set == only then
			table.insert(keys, key)
		end
	end
	table.sort(keys)
	local shown = 0
	local x, row, widest = 6, 0, 0
	local function rowStart(index: number)
		local z = index * GALLERY_ROW_GAP -- rows run away from the camera, which faces +Z
		galleryDummy(folder, GALLERY_AT + Vector3.new(0, 0, z))
		return z
	end
	local rowZ = rowStart(0)
	for index, key in ipairs(keys) do
		if index > 1 and (index - 1) % GALLERY_ROW == 0 then
			local lamp = Instance.new("Part")
			lamp.Anchored = true
			lamp.CanCollide = false
			lamp.Transparency = 1
			lamp.CFrame = CFrame.new(GALLERY_AT + Vector3.new(x / 2, 18, rowZ))
			lamp.Parent = folder
			local light = Instance.new("PointLight")
			light.Range = math.max(30, x / 2)
			light.Brightness = 1.5
			light.Parent = lamp
			widest = math.max(widest, x)
			row += 1
			x = 6
			rowZ = rowStart(row)
		end
		local info = (ModelCatalog :: any)[key]
		local model = ModelLibrary.get(key)
		local size = ModelLibrary.size(key) or Vector3.new(4, 4, 4)
		local width = math.max(size.X, 4)
		local at = GALLERY_AT + Vector3.new(x + width / 2, 0, rowZ)
		if model then
			model:PivotTo(CFrame.new(at + Vector3.new(0, if info.pivot == "centre" then size.Y / 2 else 0, 0)))
			model.Parent = folder
			shown += 1
		end
		local arrow = Instance.new("Part")
		arrow.Anchored = true
		arrow.CanCollide = false
		arrow.Material = Enum.Material.Neon
		arrow.Color = if model then Color3.fromRGB(230, 30, 40) else Color3.fromRGB(120, 120, 120)
		arrow.Size = Vector3.new(0.3, 0.3, 3)
		arrow.CFrame = CFrame.new(at + Vector3.new(0, 0.2, -size.Z / 2 - 1.5))
		arrow.Parent = folder
		local label = Instance.new("BillboardGui")
		label.Size = UDim2.fromOffset(180, 34)
		label.StudsOffsetWorldSpace = Vector3.new(0, size.Y + 1.5, size.Z / 2 + 1.5)
		label.AlwaysOnTop = true
		label.Adornee = arrow
		label.Parent = arrow
		local text = Instance.new("TextLabel")
		text.BackgroundTransparency = 1
		text.Size = UDim2.fromScale(1, 1)
		text.Font = Enum.Font.GothamBold
		text.TextColor3 = Color3.new(1, 1, 1)
		text.TextStrokeTransparency = 0.3
		text.TextScaled = true
		text.Text = key
			.. (if model then "" else " (not imported)")
			.. (if info.tris then string.format(", %d tris", info.tris) else "")
		text.Parent = label
		x += width + 3
	end
	widest = math.max(widest, x)
	local floor = Instance.new("Part")
	floor.Anchored = true
	floor.Size = Vector3.new(widest + 10, 1, (row + 1) * GALLERY_ROW_GAP + 20)
	floor.CFrame = CFrame.new(GALLERY_AT + Vector3.new(widest / 2, -0.5, row * GALLERY_ROW_GAP / 2))
	floor.Color = Color3.fromRGB(40, 40, 44)
	floor.Parent = folder
	teleport(player, CFrame.lookAt(GALLERY_AT + Vector3.new(6, 0, -18), GALLERY_AT + Vector3.new(6, 0, 0)))
	reply(
		player,
		string.format(
			"Prop gallery%s: %d of %d props. Each front should face its red arrow.%s",
			if only then " (" .. only .. ")" else "",
			shown,
			#keys,
			if ModelLibrary.facingTurned() then " Half-turn ON." else " Half-turn OFF."
		)
	)
end

-- Presentation

COMMANDS.cue = function(player, args)
	if type(args) ~= "table" then
		return
	end
	local ps = Match.getByUserId(args.userId)
	local problem = RoundService.debugCue(tostring(args.kind), player, ps, args.extra)
	if problem then
		reply(player, problem, "bad")
	end
end

COMMANDS.announce = function(player, args)
	local tone = if type(args) == "table" then args.tone else "neutral"
	Match.announce("Debug announcement", "This is how a " .. tostring(tone) .. " announcement looks.", tone)
	for _, kind in ipairs({ "info", "good", "bad", "secret" }) do
		Match.notify(player, "A " .. kind .. " notification.", kind)
	end
end

COMMANDS.briefing = function(player, args)
	local role = if type(args) == "table" and table.find(RoleLogic.ALL, args.role) then args.role else "TaskForce"
	BriefingRemote:FireClient(player, {
		role = role,
		realName = "Kenji Mori",
		allies = {},
		hint = if role == "Watari" then Terms.f('The 2nd letter of {Hand}\'s last name is "O".') else nil,
		playerCount = 8,
		followers = 1,
		mapName = MapService.nextMapName(),
		duration = 12,
	})
end

COMMANDS.results = function(player, args)
	local winner = if type(args) == "table" and args.winner == "Kira" then "Kira" else "Team"
	local roster = {}
	for i, id in ipairs(RoleLogic.ALL) do
		table.insert(roster, {
			userId = if i == 1 then player.UserId else -i,
			-- (usernames run to 20 characters: the long ones show how the results sheet takes them)
			publicName = if i == 1
				then NameUtil.publicName(player)
				else ({ "Moth_2009", "xX_NightWatcher_Xx", "Vale", "TheQuietOne_77777" })[i - 1] or "Player" .. i,
			realName = "Test Name " .. i,
			role = id,
			status = if i == 2 then "dead" else "alive",
			cause = if i == 2 then "Heart attack" else nil,
		})
	end
	RevealRemote:FireClient(player, {
		winner = winner,
		reason = "Debug: a preview of the results screen.",
		mapName = MapService.nextMapName(),
		players = roster,
		events = EventLog.all(),
		rewards = {
			coins = 120,
			xp = 150,
			won = true,
			lines = { { "Played the case", 20, 30 }, { "Won", 60, 80 }, { "Case files", 40, 40 } },
		},
		duration = 20,
	})
end

-- Profile

local function profileOf(player: Player)
	local data = DataService.get(player)
	if not data then
		reply(player, "Your profile is not loaded.", "bad")
	end
	return data
end

COMMANDS.coins = function(player, args)
	local data = profileOf(player)
	if data then
		data.coins = math.max(0, data.coins + (tonumber(args and args.amount) or 500))
		DataService.push(player)
	end
end

COMMANDS.xp = function(player, args)
	local data = profileOf(player)
	if data then
		data.xp = math.max(0, data.xp + (tonumber(args and args.amount) or 500))
		DataService.push(player)
	end
end

COMMANDS.dayPlus = function(player)
	TimeUtil.setOffset(TimeUtil.offset() + 86400)
	DataService.push(player)
	reply(player, "Jumped a day ahead (streaks, quests, shop).")
end

COMMANDS.weekPlus = function(player)
	TimeUtil.setOffset(TimeUtil.offset() + 7 * 86400)
	DataService.push(player)
	reply(player, "Jumped a week ahead.")
end

COMMANDS.allCosmetics = function(player)
	local data = profileOf(player)
	if data then
		for _, item in ipairs(Cosmetics.ITEMS) do
			data.owned[item.id] = true
		end
		DataService.push(player)
		reply(player, "Every cosmetic unlocked.", "good")
	end
end

-- Gives another person in the server every cosmetic and emote, picked by username (or display name): exact match
-- first, then a prefix. Only debug users can send it (DebugService.allowed above).
COMMANDS.giveEveryone = function(player, args)
	local wanted = if type(args) == "table" and type(args.name) == "string" then string.lower(args.name) else ""
	wanted = string.gsub(wanted, "^%s+", "")
	wanted = string.gsub(wanted, "%s+$", "")
	if wanted == "" then
		reply(player, "Type a username first.", "bad")
		return
	end
	local found: Player? = nil
	local prefixes = {}
	for _, other in ipairs(Players:GetPlayers()) do
		local name, display = string.lower(other.Name), string.lower(other.DisplayName)
		if name == wanted or display == wanted then
			found = other
			break
		end
		if string.sub(name, 1, #wanted) == wanted or string.sub(display, 1, #wanted) == wanted then
			table.insert(prefixes, other)
		end
	end
	if not found and #prefixes == 1 then
		found = prefixes[1]
	end
	if not found then
		reply(
			player,
			if #prefixes > 1 then "More than one player starts with that: type more of it." else "Nobody in this server is called that.",
			"bad"
		)
		return
	end
	local data = DataService.get(found)
	if not data then
		reply(player, found.Name .. "'s profile is not loaded yet.", "bad")
		return
	end
	local count = 0
	for _, item in ipairs(Cosmetics.ITEMS) do
		if not data.owned[item.id] then
			data.owned[item.id] = true
			count += 1
		end
	end
	DataService.push(found)
	DataService.saveSoon(found)
	reply(player, string.format("Gave %s everything (%d new).", found.Name, count), "good")
	if found ~= player then
		reply(found, "Everything has been unlocked for you.", "good")
	end
end

-- Every emote in the catalog (shop, mastery and pass emotes alike), and nothing else.
COMMANDS.allEmotes = function(player)
	local data = profileOf(player)
	if data then
		local count = 0
		for _, item in ipairs(Cosmetics.ITEMS) do
			if item.kind == "emote" and not data.owned[item.id] then
				data.owned[item.id] = true
				count += 1
			end
		end
		DataService.push(player)
		DataService.saveSoon(player)
		reply(player, string.format("Every emote unlocked (%d new).", count), "good")
	end
end

-- Resets one part of the profile to what a new player starts with.
local RESETTABLE = {
	tipsSeen = true,
	training = true,
	trial = true,
	streak = true,
	quests = true,
	achievements = true,
	titles = true,
	mastery = true,
	owned = true,
	equipped = true,
	stats = true,
	weekly = true,
}

COMMANDS.reset = function(player, args)
	local data = profileOf(player)
	local key = if type(args) == "table" then args.key else nil
	if not data then
		return
	end
	local defaults = Migrations.defaults(Config.STARTING_COINS)
	if key == "all" then
		for field in pairs(RESETTABLE) do
			data[field] = defaults[field]
		end
		data.coins = defaults.coins
		data.xp = 0
	elseif RESETTABLE[key] then
		data[key] = defaults[key]
	else
		return
	end
	DataService.push(player)
	reply(player, "Reset: " .. tostring(key) .. ".")
end

COMMANDS.pass = function(player, args)
	if type(args) == "table" and type(args.key) == "string" then
		PassService.debugSet(player, args.key, args.on == true)
		DataService.push(player)
		reply(player, args.key .. (if args.on then " pass on." else " pass off."))
	end
end

COMMANDS.receipt = function(player, args)
	local key = if type(args) == "table" then args.key else nil
	for _, pack in ipairs(Products.COIN_PACKS) do
		if pack.key == key then
			local decision = MonetizationService.processReceipt({
				PlayerId = player.UserId,
				ProductId = pack.id,
				PurchaseId = "debug-" .. os.clock(),
				CurrencySpent = 0,
			})
			reply(
				player,
				"Receipt for "
					.. key
					.. ": "
					.. decision.Name
					.. (
						if decision == Enum.ProductPurchaseDecision.NotProcessedYet
							then " (Studio data is temporary unless API access is on, so nothing can be saved)"
							else ""
					)
			)
			return
		end
	end
	reply(player, "Unknown product " .. tostring(key), "bad")
end

-- Setup -----------------------------------------------------------------------------------------

function DebugService.init()
	if not DebugService.ENABLED then
		return
	end
	Bots.init()
	local function onPlayer(player: Player)
		if DebugService.allowed(player) then
			player:SetAttribute("LDebug", true)
		end
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in ipairs(Players:GetPlayers()) do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		watching[player] = nil
	end)
	DebugRemote.OnServerEvent:Connect(function(player: Player, command: any, args: any)
		if typeof(player) ~= "Instance" or not DebugService.allowed(player) or type(command) ~= "string" then
			return
		end
		if command == "watch" then
			watching[player] = args == true or nil
			if args == true then
				DebugRemote:FireClient(player, "snapshot", snapshot(player))
			end
			return
		end
		local handler = COMMANDS[command]
		if not handler then
			return
		end
		local ok, err = pcall(handler, player, args)
		if not ok then
			warn("[DeathsGambit debug] " .. command .. " failed: " .. tostring(err))
			reply(player, command .. " failed: " .. tostring(err), "bad")
		end
		task.defer(pushSnapshots)
	end)
	task.spawn(function()
		while true do
			task.wait(1)
			pushSnapshots()
		end
	end)
	print("[DeathsGambit] Debug panel enabled for its testers.")
end

return DebugService
