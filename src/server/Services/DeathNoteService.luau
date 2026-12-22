-- Death's Manual (internal id "DeathNote"). Diavolo can write in it at any time during free roam,
-- but never unseen: he stands still for MANUAL_WRITE_TIME seconds with the book open and burning red.
-- A correct full real name kills its owner MANUAL_DELAY seconds of free roam later (the countdown
-- stops during meetings); a wrong name fails silently. Diavolo does not know the Muertos, so a
-- Muerto's name kills the Muerto too. Then the Manual is closed for MANUAL_COOLDOWN seconds.
--
-- A death opens on the book with the victim's real name and the cause written in it (the cutscene
-- plays for everyone at once) and calls a meeting; the ending shows every name written in the
-- match (Match.written).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Causes = require(Shared:WaitForChild("Anim"):WaitForChild("Causes"))
local Config = require(Shared:WaitForChild("Config"))
local Cosmetics = require(Shared:WaitForChild("Cosmetics"))
local DeathLoadout = require(Shared:WaitForChild("DeathLoadout"))
local NameUtil = require(Shared:WaitForChild("NameUtil"))
local Net = require(Shared:WaitForChild("Net"))
local Terms = require(Shared:WaitForChild("Terms"))
local Util = require(Shared:WaitForChild("Util"))
local ManualTiming = require(Shared:WaitForChild("Presentation"):WaitForChild("ManualTiming"))

local CharacterService = require(script.Parent.CharacterService)
local CosmeticsService = require(script.Parent.CosmeticsService)
local Cues = require(script.Parent.Cues)
local Elimination = require(script.Parent.Elimination)
local EventLog = require(script.Parent.EventLog)
local Match = require(script.Parent.Match)
local PassService = require(script.Parent.PassService)
local TextFilter = require(script.Parent.TextFilter)
local RateLimit = require(script.Parent.RateLimit)

local DeathNoteRemote = Net.event("DeathNote")

local DeathNoteService = {}

-- Deaths written and waiting: seconds of free roam left before each takes its victim.
local pending: { { target: any, kira: any, cause: string, matchId: number, entry: any, left: number } } = {}
local ticker: RBXScriptConnection? = nil

local CUE_LEAD = 0.35

local function now(): number
	return workspace:GetServerTimeNow()
end

-- Who salutes at the grave after "A true patriot" (the user's call, 2026-11-08): a Roblox friend of the dead who is in
-- the server, else anyone in it (with a body to cast); nil when there is no one (the faceless figure). The friend
-- checks run side by side and are given a second at most.
local function saluterFor(victim: Player?): number?
	local friends, anyone = {}, {}
	local asked, answered = 0, 0
	for _, other in ipairs(Players:GetPlayers()) do
		if other ~= victim and other.Character then
			table.insert(anyone, other.UserId)
			if victim then
				asked += 1
				task.spawn(function()
					local ok, friend = pcall(victim.IsFriendsWith, victim, other.UserId)
					if ok and friend then
						table.insert(friends, other.UserId)
					end
					answered += 1
				end)
			end
		end
	end
	local deadline = os.clock() + 1
	while answered < asked and os.clock() < deadline do
		task.wait(0.05)
	end
	local pool = if #friends > 0 then friends else anyone
	return if #pool > 0 then pool[math.random(1, #pool)] else nil
end

local function kill(target, kira, cause: string, matchId: number, entry)
	local function stillOn(): boolean
		return Match.id == matchId and Match.active and Match.winner == nil and target.alive
	end
	if not stillOn() then
		return
	end
	-- Free roam stops at once: everyone watches the death, then the meeting starts.
	Match.requestMeeting("death", target)
	-- The book first, then the death: the cutscene opens on the name being written, and the body falls
	-- as that shot ends. The writer's writing style shows only on
	-- the writer's own screen (who wrote is secret while the case runs).
	local data = {
		userId = target.userId,
		publicName = target.publicName,
		cause = cause,
		realName = target.realName,
		written = true,
	}
	-- (a custom death written as the cause: its effect plays on the body as it falls, Presentation/CustomDeaths)
	local custom = Cosmetics.reasonByCause(cause)
	if custom then
		data.reason = custom.style
	end
	-- The case waits while the body falls.
	local fall = Causes.timing(Causes.clipFor(cause))
	local hold = ManualTiming.BOOK + math.max(ManualTiming.HOLD - ManualTiming.BOOK, fall.length + 1.8)
	-- A plain cause with a scene of its own (Causes.shot): the case waits for all of it.
	local shots = Shared:WaitForChild("Cinema"):FindFirstChild("Shots")
	local shotName = Causes.shot(cause)
	local module = if shots and shotName then shots:FindFirstChild(shotName) else nil
	local staged = false
	if module and module:IsA("ModuleScript") then
		staged = true
		hold = ManualTiming.BOOK + (require(module) :: any).length + 0.3
	end
	-- A scene death (Presentation/SceneDeaths): everyone watches its cutscene after the book, then the body; the case
	-- waits for all of it. "A true patriot" is its grave: someone saluting at it (a friend of the dead in the server).
	local scene = Causes.sceneLength(cause)
	if scene > 0 then
		staged = true
		hold = ManualTiming.BOOK + scene + ManualTiming.SCENE_AFTER + 0.4
		if data.reason == "patriot" then
			data.saluter = saluterFor(if typeof(target.player) == "Instance" then target.player else nil)
		end
	end
	local writing = CosmeticsService.style(kira.player, "writing")
	if writing and typeof(kira.player) == "Instance" then
		local others = {}
		for _, player in ipairs(Players:GetPlayers()) do
			if player ~= kira.player then
				table.insert(others, player)
			end
		end
		local mine = table.clone(data)
		mine.writing = writing
		local id = Cues.fire("death", mine, { hold = hold, lead = CUE_LEAD, to = { kira.player } })
		Cues.fire("death", data, { lead = CUE_LEAD, to = others, sameAs = id })
	else
		Cues.fire("death", data, { hold = hold, lead = CUE_LEAD })
	end
	task.delay(CUE_LEAD + ManualTiming.BOOK, function()
		if not stillOn() then
			return
		end
		if kira ~= target then
			kira.stats.kills += 1
		end
		Elimination.eliminate(
			target,
			"dead",
			cause,
			string.format("%s collapsed. Cause of death: %s.", target.publicName, string.lower(cause)),
			{ byKira = true }
		)
		-- (a scene of its own ends on the name and the cause: said here, at its start, it gave the end away)
		if not staged then
			Match.announce(target.publicName .. " is dead", "Cause of death: " .. cause, "danger", true)
		end
		if entry then
			entry.struck = true
		end
	end)
end

-- Why Diavolo cannot start writing right now (nil: he can).
function DeathNoteService.writeProblem(ps): string?
	if not ps.alive or ps.role ~= "Kira" then
		return "role"
	elseif Match.phase ~= "Investigation" or Match.meetingCall ~= nil then
		return "phase"
	elseif ps.writing or ps.hacking then
		return "writing"
	elseif now() < ps.writeReadyAt then
		return "cooldown"
	end
	return nil
end

-- Death's Manual held open while Diavolo picks a name (the owner, 2026-10-25: "make the death manual visible when
-- you pull it out ... so players can spot you"): the book and its pen in his hands for everyone to see, the character
-- marked LManualHeld (his body reads it: Anim/ActingController), until he closes it, writes, or free roam ends.
local function setHolding(ps, on: boolean)
	if (ps.holdingManual == true) == on then
		return
	end
	ps.holdingManual = if on then true else nil
	local character = typeof(ps.player) == "Instance" and ps.player.Character or nil
	if character then
		character:SetAttribute("LManualHeld", if on then true else nil)
	end
	if not ps.writing then
		CharacterService.setWriting(ps.player, on)
		-- No walking with the Manual out (the user's call, 2026-10-27): held in place from the moment it opens.
		if typeof(ps.player) == "Instance" then
			CharacterService.setFrozen(ps.player, on)
		end
	end
end

local function stopWriting(ps)
	ps.writing = nil
	CharacterService.setWriting(ps.player, false)
	CharacterService.setManualGlow(ps.player, false)
	CharacterService.setFrozen(ps.player, false)
	setHolding(ps, false)
end

-- The name is in the book: it dooms its owner (if it matches anyone) and the Manual closes.
local function finishWriting(ps, typed: string, cause: string)
	stopWriting(ps)
	ps.writeReadyAt = now() + Config.MANUAL_COOLDOWN

	-- Diavolo's own name never works; a Muerto's does.
	local target = nil
	for _, other in ipairs(Match.living()) do
		if other ~= ps and NameUtil.matches(typed, other.first, other.last) then
			target = other
			break
		end
	end

	local shown = TextFilter.broadcast(typed, ps.userId) or "(unreadable)"
	-- Every name written, for the ending's page (struck through once it kills).
	local entry = { name = shown, struck = false }
	table.insert(Match.written, entry)
	if target then
		EventLog.add(
			Terms.f(
				'{Hand} ({who}) wrote "{name}" in {grimoire}. {target} was doomed.',
				{ who = ps.publicName, name = shown, target = target.publicName }
			),
			"kill"
		)
		table.insert(pending, {
			target = target,
			kira = ps,
			cause = cause,
			matchId = Match.id,
			entry = entry,
			left = Config.MANUAL_DELAY,
		})
	else
		EventLog.add(
			Terms.f(
				'{Hand} ({who}) wrote "{name}" in {grimoire}, but the name matched no one.',
				{ who = ps.publicName, name = shown }
			),
			"miss"
		)
	end
	Match.notify(ps.player, "Name written.", "secret")
	Match.pushPrivate(ps)
end

-- Diavolo opens the Manual where he stands and writes: frozen, book open and glowing, for the whole
-- writing time. A meeting called in the middle stops it (nothing is written, no cooldown).
local function startWriting(ps, typed: string, cause: string)
	local token = {}
	ps.writing = token
	local player = ps.player
	CharacterService.setFrozen(player, true)
	CharacterService.setWriting(player, true)
	CharacterService.setManualGlow(player, true)
	Match.pushPrivate(ps)
	-- The writer, and only the writer, sees the name go into the book: the same shot for a right name
	-- and a wrong one.
	Cues.fire(
		"manualWrite",
		{ name = TextFilter.broadcast(typed, ps.userId) or "", writing = CosmeticsService.style(player, "writing") },
		{ to = { player }, lead = 0.25 }
	)
	local matchId = Match.id
	-- Dying or resetting while writing (a new body, or this one's health gone) stops it: nothing is written.
	local body = player.Character
	local humanoid = if body then body:FindFirstChildOfClass("Humanoid") else nil
	local function gone(): boolean
		return player.Character ~= body or humanoid == nil or humanoid.Health <= 0 or humanoid.Parent == nil
	end
	local died = if humanoid
		then humanoid.Died:Connect(function()
			if ps.writing == token then
				stopWriting(ps)
				Match.pushPrivate(ps)
			end
		end)
		else nil
	task.delay(Config.MANUAL_WRITE_TIME, function()
		if died then
			died:Disconnect()
		end
		if ps.writing ~= token or Match.id ~= matchId then
			return
		end
		if not ps.alive or Match.phase ~= "Investigation" or gone() then
			stopWriting(ps)
			Match.pushPrivate(ps)
			return
		end
		finishWriting(ps, typed, cause)
	end)
end

local function onWrite(player: Player, payload)
	if type(payload) ~= "table" or type(payload.name) ~= "string" then
		return
	end
	local ps = Match.getLiving(player)
	if not ps then
		return
	end
	local problem = DeathNoteService.writeProblem(ps)
	if problem == "cooldown" then
		Match.notify(player, "Not ready yet.", "bad")
		return
	elseif problem then
		return
	end
	local typed = Util.cleanText(payload.name, Config.NAME_MAX_LENGTH)
	if #typed == 0 then
		return
	end
	-- (one of the plain causes the writer still has, or one of the custom deaths in their loadout that they own: the
	-- choice is made per name, and anything else is the first cause they have, Shared/DeathLoadout)
	local cause =
		DeathLoadout.resolve(CosmeticsService.deathLoadout(player), CosmeticsService.plainCauses(player), payload.cause)
	startWriting(ps, typed, cause)
end

-- The countdowns run only in free roam, so a death never lands in the middle of a meeting.
local function tick(dt: number)
	if
		not Match.active
		or Match.phase ~= "Investigation"
		or Match.meetingCall ~= nil
		or Match.debugPaused
		or #pending == 0
	then
		return
	end
	local due = {}
	for i = #pending, 1, -1 do
		local death = pending[i]
		death.left -= dt
		if death.left <= 0 then
			table.remove(pending, i)
			table.insert(due, 1, death)
		end
	end
	for _, death in ipairs(due) do
		kill(death.target, death.kira, death.cause, death.matchId, death.entry)
	end
end

-- Debug panel: kills a player the way the Manual does (cutscene, collapse, announcement).
function DeathNoteService.debugKill(target, cause: string?)
	local kira = Match.findRole("Kira") or target
	kill(target, kira, cause or "Heart attack", Match.id)
end

-- Debug panel: the Manual can be written in again right now.
function DeathNoteService.debugReady(ps)
	ps.writeReadyAt = 0
	Match.pushPrivate(ps)
end

-- What a player can write, for their Manual's list (onWrite checks again): the custom deaths of their loadout that
-- they own, and the plain causes they still have.
local function readCauses(ps)
	local deaths = {}
	for _, item in ipairs(CosmeticsService.deathLoadout(ps.player)) do
		table.insert(deaths, { cause = item.cause, name = item.name })
	end
	ps.deaths = deaths
	ps.plainCauses = CosmeticsService.plainCauses(ps.player)
end

function DeathNoteService.onMatchStart()
	pending = {}
	for _, ps in ipairs(Match.list) do
		readCauses(ps)
	end
end

function DeathNoteService.onMatchEnd()
	pending = {}
	for _, ps in ipairs(Match.list) do
		if ps.writing then
			stopWriting(ps)
		end
		setHolding(ps, false)
	end
end

-- Free roam is over (a meeting or the end): anyone in the middle of writing stops, and the book goes away.
function DeathNoteService.interrupt()
	for _, ps in ipairs(Match.list) do
		if ps.writing then
			stopWriting(ps)
			Match.pushPrivate(ps)
		end
		setHolding(ps, false)
	end
end

-- The Manual's window opened or closed on the writer's screen.
local function onHold(player: Player, payload)
	if type(payload) ~= "table" or not RateLimit.allow(player, "manualHold", 0.2) then
		return
	end
	local ps = Match.getLiving(player)
	if not ps then
		return
	end
	local open = payload.open == true
	if open and (ps.role ~= "Kira" or Match.phase ~= "Investigation" or Match.meetingCall ~= nil) then
		return
	end
	setHolding(ps, open)
end

function DeathNoteService.init()
	DeathNoteRemote.OnServerEvent:Connect(onWrite)
	Net.event("ManualHold").OnServerEvent:Connect(onHold)
	if ticker then
		ticker:Disconnect()
	end
	ticker = RunService.Heartbeat:Connect(tick)
	-- (a pass bought in a case works at once: Mass Murderer's slots join the Manual's list)
	PassService.Changed:Connect(function(player)
		local ps = Match.active and Match.get(player)
		if ps then
			readCauses(ps)
			Match.pushPrivate(ps)
		end
	end)
	Match.Eliminated:Connect(function(ps)
		if ps.writing then
			stopWriting(ps)
		end
	end)
end

return DeathNoteService
