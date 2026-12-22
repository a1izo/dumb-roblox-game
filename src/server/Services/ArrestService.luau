-- Ace's arrest and the Butler's succession.
--
-- Ace (role id "L") is secret: only the Butler knows who holds the title. Once per match, during a
-- meeting or the vote, Ace points at a living player. A Coven player is arrested and removed; an
-- innocent one walks free and Ace dies instead. Either way the arrest reveals Ace to everyone.
--
-- When Ace dies, the Butler (role id "Watari") has BUTLER_PICK_TIME seconds to name the next Ace:
-- any other living player, once per match. The new Ace gets a fresh arrest. A Coven player named by
-- mistake is told they hold a fake title: their arrest fizzles and shows them up as a fake Ace.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Net = require(Shared:WaitForChild("Net"))
local Terms = require(Shared:WaitForChild("Terms"))

local Cues = require(script.Parent.Cues)
local Elimination = require(script.Parent.Elimination)
local EventLog = require(script.Parent.EventLog)
local Match = require(script.Parent.Match)

local ArrestRemote = Net.event("Arrest")
local ButlerPickRemote = Net.event("ButlerPick")

local ArrestService = {}

-- The Butler's pick in progress: who may pick, until when, and its match.
local pick: { butler: any, endsAt: number, matchId: number }? = nil

local function now(): number
	return workspace:GetServerTimeNow()
end

-- The arrest scene (art/scripts/cinema/shots/arrest.py: ArrestGuilty and ArrestInnocent), everyone at the war table: the
-- suspect in the scene's one place, the others round them, the nearest first. Returns how long it runs (0: no scene). `to`: these players only (the debug panel).
local LEAD = 0.5
function ArrestService.play(suspect, result: string, to: { Player }?): number
	local name = if result == "innocent" then "ArrestInnocent" else "ArrestGuilty"
	local shots = Shared:WaitForChild("Cinema"):FindFirstChild("Shots")
	local module = if shots then shots:FindFirstChild(name) else nil
	if not module or not module:IsA("ModuleScript") then
		return 0
	end
	local shot = require(module) :: any
	local cast: { [string]: number } = { suspect = suspect.userId }
	local places = math.max(12, #Match.list)
	local seat = table.find(Match.list, suspect) or 1
	local others = {}
	for i, ps in ipairs(Match.list) do
		if ps.alive and ps ~= suspect then
			local round = (i - seat) % places
			table.insert(others, {
				userId = ps.userId,
				far = math.min(round, places - round) * 2 + (if round * 2 > places then 1 else 0),
			})
		end
	end
	table.sort(others, function(a, b)
		return a.far < b.far
	end)
	for k, other in ipairs(others) do
		cast["everyone:" .. k] = other.userId
	end
	Cues.fire(
		"arrest",
		{ shot = name, cast = cast, userId = suspect.userId, publicName = suspect.publicName, result = result },
		{ lead = LEAD, hold = if to then nil else shot.length, to = to }
	)
	return LEAD + shot.length
end

-- Why this player cannot arrest right now (nil: they can).
function ArrestService.problem(ps): string?
	if not ps.alive or not ps.isAce then
		return "role"
	elseif Match.phase ~= "Meeting" and Match.phase ~= "Vote" then
		return "phase"
	elseif ps.arrestUsed then
		return "used"
	end
	return nil
end

-- What the arrest comes to, once its scene is over: the names, and who leaves the match.
local function settle(ace, suspect, result: string)
	if result == "innocent" then
		EventLog.add(
			Terms.f("{Zero} ({who}) arrested innocent {suspect} and died.", {
				who = ace.publicName,
				suspect = suspect.publicName,
			}),
			"arrest"
		)
		Match.announce(
			Terms.f("{who} was {zero}", { who = ace.publicName }),
			Terms.f("{suspect} was innocent. {Zero} paid with their life.", { suspect = suspect.publicName }),
			"kira"
		)
		Elimination.eliminate(
			ace,
			"dead",
			"False arrest",
			Terms.f("{who} ({zero}) died after arresting an innocent player.", { who = ace.publicName }),
			{}
		)
		return
	end
	if result == "hand" then
		ace.stats.arrestedKira = true
	end
	EventLog.add(
		Terms.f("{Zero} ({who}) arrested {suspect}, who was {role}.", {
			who = ace.publicName,
			suspect = suspect.publicName,
			role = Terms.role(suspect.role, "a"),
		}),
		"arrest"
	)
	Match.announce(
		Terms.f("{who} was {zero}: {suspect} arrested", { who = ace.publicName, suspect = suspect.publicName }),
		if result == "hand"
			then Terms.f("{suspect} was {HAND}!", { suspect = suspect.publicName })
			else Terms.f("{suspect} was a {cultist}.", { suspect = suspect.publicName }),
		"team"
	)
	Elimination.eliminate(
		suspect,
		"arrested",
		nil,
		Terms.f("{suspect} was arrested by {zero}.", { suspect = suspect.publicName }),
		{}
	)
end

-- Ace arrests `suspect` (checked by the caller). Returns false if nothing happened.
function ArrestService.arrest(ace, suspect, force: boolean?): boolean
	if not force and ArrestService.problem(ace) then
		return false
	end
	if not suspect or not suspect.alive or suspect == ace then
		return false
	end
	ace.arrestUsed = true
	Match.pushPrivate(ace)
	if ace.fakeAce then
		-- A Coven player wearing the title: nothing happens, and now everyone knows.
		EventLog.add(
			Terms.f("{who} tried to arrest {suspect} with a fake title.", {
				who = ace.publicName,
				suspect = suspect.publicName,
			}),
			"arrest"
		)
		Match.announce(
			Terms.f("A fake {zero}!"),
			Terms.f("{who}'s arrest on {suspect} failed.", {
				who = ace.publicName,
				suspect = suspect.publicName,
			}),
			"danger"
		)
		return true
	end
	local result = if suspect.role == "Kira" then "hand" elseif suspect.role == "Follower" then "cultist" else "innocent"
	-- The scene shows how it went, so nothing is said before it ends; the clock stands still for it.
	local seconds = ArrestService.play(suspect, result)
	if seconds <= 0 then
		settle(ace, suspect, result)
		return true
	end
	Match.phaseEndsAt += seconds
	Match.pushState()
	local matchId = Match.id
	task.delay(seconds, function()
		if Match.active and Match.id == matchId then
			settle(ace, suspect, result)
		end
	end)
	return true
end

local function onArrest(player: Player, suspectUserId)
	if type(suspectUserId) ~= "number" then
		return
	end
	local ace = Match.getLiving(player)
	if not ace then
		return
	end
	local problem = ArrestService.problem(ace)
	if problem == "phase" then
		Match.notify(player, "Only during a meeting.", "bad")
		return
	elseif problem == "used" then
		Match.notify(player, "Arrest already used.", "bad")
		return
	elseif problem then
		return
	end
	ArrestService.arrest(ace, Match.getByUserId(suspectUserId))
end

-- Succession ---------------------------------------------------------------------------------

local function candidates(butler): { { userId: number, publicName: string } }
	local list = {}
	for _, ps in ipairs(Match.living()) do
		if ps ~= butler then
			table.insert(list, { userId = ps.userId, publicName = ps.publicName })
		end
	end
	return list
end

local function closePick()
	if pick and pick.butler.player.Parent == Players then
		ButlerPickRemote:FireClient(pick.butler.player, { open = false })
	end
	pick = nil
end

-- Makes `chosen` the new Ace, named by the Butler.
function ArrestService.appoint(butler, chosen)
	Match.successionUsed = true
	chosen.isAce = true
	chosen.arrestUsed = false
	chosen.appointedAt = os.clock() -- (the Bureau's lead at the end is the Ace named last: RoundService)
	if Match.isKiraSide(chosen) then
		chosen.fakeAce = true
		Match.notify(
			chosen.player,
			Terms.f("You were named {zero}, but your arrest won't work. Bluff or stay quiet."),
			"secret"
		)
	else
		-- The title makes them Ace for good (their old role shows at the reveal as Ace).
		chosen.role = "L"
		Match.notify(chosen.player, Terms.f("You are the new {zero}. You have one arrest."), "good")
	end
	EventLog.add(
		Terms.f("{Butler} ({butler}) named {who} the next {zero}{fake}.", {
			butler = butler.publicName,
			who = chosen.publicName,
			fake = if chosen.fakeAce then Terms.f(" (fake)") else "",
		}),
		"succession"
	)
	Match.announce(Terms.f("A new {zero}"), Terms.f("{Butler} picked a successor."), "team")
	Match.pushAllPrivate()
end

local function onPick(player: Player, chosenUserId)
	local current = pick
	if not current or type(chosenUserId) ~= "number" then
		return
	end
	if current.butler.player ~= player or not current.butler.alive or current.matchId ~= Match.id then
		return
	end
	local chosen = Match.getByUserId(chosenUserId)
	if not chosen or not chosen.alive or chosen == current.butler then
		return
	end
	closePick()
	ArrestService.appoint(current.butler, chosen)
end

-- Ace has died: the Butler (if alive, and the pick unused) chooses the next one.
local function startSuccession()
	if Match.successionUsed or Match.winner then
		return
	end
	local butler = Match.findRole("Watari")
	if not butler or not butler.alive then
		EventLog.add(Terms.f("{Zero} died with no successor."), "succession")
		return
	end
	local endsAt = now() + Config.BUTLER_PICK_TIME
	local matchId = Match.id
	pick = { butler = butler, endsAt = endsAt, matchId = matchId }
	ButlerPickRemote:FireClient(butler.player, {
		open = true,
		endsAt = endsAt,
		candidates = candidates(butler),
	})
	Match.notify(
		butler.player,
		Terms.f("{Zero} is dead. Pick the next one in {n}s.", { n = Config.BUTLER_PICK_TIME }),
		"secret"
	)
	task.delay(Config.BUTLER_PICK_TIME, function()
		if pick and pick.matchId == matchId and pick.endsAt == endsAt then
			closePick()
			Match.successionUsed = true
			EventLog.add(Terms.f("No successor picked."), "succession")
		end
	end)
end

-- Bots and the debug panel: the Butler's pick, made now.
function ArrestService.botPick(butler)
	if not pick or pick.butler ~= butler then
		return
	end
	local list = candidates(butler)
	local choice = list[Match.rng:NextInteger(1, math.max(1, #list))]
	if choice then
		local chosen = Match.getByUserId(choice.userId)
		closePick()
		if chosen then
			ArrestService.appoint(butler, chosen)
		end
	end
end

-- Debug panel: serves a real arrest on this player now, as Ace would (any phase).
function ArrestService.debugServe(suspect)
	local ace = Match.ace()
	if not ace or ace == suspect then
		ace = { publicName = "Ace", stats = {}, player = suspect.player, isAce = true, fakeAce = false }
	end
	ArrestService.arrest(ace, suspect, true)
end

function ArrestService.pending()
	return pick
end

function ArrestService.onMatchEnd()
	closePick()
end

function ArrestService.init()
	ArrestRemote.OnServerEvent:Connect(onArrest)
	ButlerPickRemote.OnServerEvent:Connect(onPick)
	Match.Eliminated:Connect(function(ps)
		if pick and pick.butler == ps then
			closePick()
			Match.successionUsed = true
		end
		if ps.isAce and not ps.fakeAce then
			-- The pick waits until the death's own announcements are out.
			task.defer(startSuccession)
		end
		if pick and pick.butler.alive then
			-- Someone on the list is gone: send the Butler a fresh one.
			ButlerPickRemote:FireClient(pick.butler.player, {
				open = true,
				endsAt = pick.endsAt,
				candidates = candidates(pick.butler),
			})
		end
	end)
end

return ArrestService
