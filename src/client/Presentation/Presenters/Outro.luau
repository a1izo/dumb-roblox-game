-- The ending. A side with its own scene (data.shot: art/scripts/cinema/shots/outro_diavolo.py and outro_bureau.py) plays the
-- lead's win cutscene when they wear one, the scene, with who won written over its first seconds and who Diavolo was in it,
-- then Death's Manual open on every name written in it. The rest is the older way, for a side without one:
-- everyone still standing is gathered round the table, each celebrating or
-- despairing in their own way (ActingController). It opens on the winning side's lead's win cutscene when
-- they wear one (Presentation/WinCinema, for everyone), else the camera stands in the middle of the table,
-- under the ceiling, and turns slowly across their faces while the winning side is written in;
-- then Death's Manual lies open on every name written in it this match, those that killed struck
-- through (when any name was written), in the Hand's writing style; when the Bureau won without a cutscene
-- of Ace's, the lights find Ace at the table; then they find the Hand. Winners and losers each hear their own music;
-- the roster and rewards follow on the results screen (where another winner's own win cutscene plays first, on their screen alone).
-- The seconds of each part come from the server (RoundService's plan: data.timing).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Terms = require(Shared:WaitForChild("Terms"))
local Venues = require(Shared:WaitForChild("Venues"))
local ManualTiming = require(Shared:WaitForChild("Presentation"):WaitForChild("ManualTiming"))

local ClientState = require(script.Parent.Parent.Parent.ClientState)
local Kit = require(script.Parent.Parent.Parent.UI.Kit)
local MusicController = require(script.Parent.Parent.Parent.Audio.MusicController)
local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local BookStage = require(script.Parent.Parent.BookStage)
local CameraDirector = require(script.Parent.Parent.CameraDirector)
local Cinema = require(script.Parent.Parent.Cinema)
local LightingController = require(script.Parent.Parent.Parent.World.LightingController)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local ShotSolver = require(script.Parent.Parent.ShotSolver)
local StageLight = require(script.Parent.Parent.StageLight)
local WinCinema = require(script.Parent.Parent.WinCinema)

local C = Kit.color
local LocalPlayer = Players.LocalPlayer

-- Turns the camera from the middle of the table across the faces around it. Returns a stopper.
local function sweep(token: number, center: Vector3, seconds: number): () -> ()
	local roof = ShotSolver.ceiling(center + Vector3.new(0, 1, 0), 40)
	local eye = center + Vector3.new(0, math.min(5.2, roof - center.Y - 1.2), 0)
	local began = os.clock()
	local connection = RunService.RenderStepped:Connect(function()
		local t = math.clamp((os.clock() - began) / seconds, 0, 1)
		local eased = t * t * (3 - 2 * t)
		local yaw = math.rad(-60 + eased * 150)
		local look = eye + Vector3.new(math.cos(yaw), -0.12, math.sin(yaw))
		CameraDirector.cut(token, CFrame.lookAt(eye, look), 70 - eased * 12)
	end)
	return function()
		connection:Disconnect()
	end
end

-- Every name written in the Manual this match, those that killed struck through.
local function namesOf(data: any): { BookStage.Line }
	local lines: { BookStage.Line } = {}
	for _, entry in ipairs(if type(data.written) == "table" then data.written else {}) do
		if type(entry) == "table" and type(entry.name) == "string" then
			table.insert(lines, { text = entry.name, struck = entry.struck == true })
		end
	end
	return lines
end

-- The one a win cutscene ends with: Diavolo when the Bureau won, Ace when the Coven did.
local function otherOf(data: any): number?
	return tonumber(if data.winner == "Team" then data.handUserId else data.zeroUserId)
end

-- Who Diavolo was, over the last look.
local function handCard(data: any): (() -> ())?
	if type(data.handPublicName) ~= "string" then
		return nil
	end
	return Cinema.card({
		kicker = Terms.f("{Hand} was"),
		title = data.handPublicName,
		subtitle = if type(data.handRealName) == "string" then "Real name: " .. data.handRealName else nil,
		color = C.void,
		textColor = C.red,
		y = 0.8,
	})
end

-- Where a scene's first picture is taken from (its room is lit while the screen is still black).
local function opensAt(name: string): Vector3
	local shot = ShotPlayer.get(name)
	if not shot or shot.venue == "Meeting" then
		return Venues.MEETING
	end
	local p = shot.camera.p
	return Venues.SETS + Vector3.new(p[1], p[2], p[3])
end

-- The ending as a scene of its own. `title` puts up who won, and takes it down.
local function staged(cue, title: () -> () -> ())
	local data = cue.data
	local timing = if type(data.timing) == "table" then data.timing else {}
	local opening = tonumber(timing.opening) or 0
	local at = cue.at + opening
	if opening > 0 and type(data.centrepiece) == "string" and WinCinema.get(data.centrepiece) then
		local stop = WinCinema.play(
			data.centrepiece,
			{ userId = tonumber(data.lead), other = otherOf(data), at = cue.at, wait = false }
		)
		Cinema.waitUntil(at - (tonumber(timing.dark) or 0) - 0.05)
		local uncover = Cinema.black()
		stop()
		local cool = CameraDirector.warm(opensAt(data.shot))
		task.spawn(function()
			Cinema.waitUntil(at + 0.05)
			cool()
			uncover()
		end)
	end
	LightingController.hold("RoomScene")
	task.spawn(function()
		Cinema.waitUntil(at + 0.35)
		local hide = title()
		task.wait(2.35)
		hide()
	end)
	ShotPlayer.play(data.shot, {
		at = at,
		cast = if type(data.cast) == "table" then data.cast else {},
		onCard = function(key)
			return if key == "name" then handCard(data) else nil
		end,
	})
	LightingController.hold(nil)
	local lines = namesOf(data)
	local bookTime = tonumber(timing.book) or 0
	if #lines > 0 and bookTime > 0 then
		local token = CameraDirector.take(bookTime + 0.5)
		Cinema.letterbox(true)
		local stop =
			BookStage.play(token, lines, bookTime - 0.4, if type(data.writing) == "string" then data.writing else nil)
		task.wait(bookTime)
		stop()
		Cinema.letterbox(false)
		CameraDirector.release(token)
	end
end

return function(cue)
	local data = cue.data
	local handWon = data.winner ~= "Team"
	local participant = ClientState.isParticipant()
	local watching = ClientState.isWatching()
	local won = false
	if participant and type(data.winners) == "table" then
		won = table.find(data.winners, LocalPlayer.UserId) ~= nil
	end
	local winSlot = if handWon then "winHand" else "winAgency"
	MusicController.setOutcome(if not participant or won then winSlot else "defeat")

	local duration = tonumber(data.duration) or 0
	local endAt = cue.at + duration
	Cinema.waitUntil(cue.at)
	local left = endAt - workspace:GetServerTimeNow()
	if not (participant or watching) or left < 2 then
		return
	end

	-- (another winner's own win cutscene comes before their results)
	if participant and won and type(data.private) == "table" then
		for _, entry in ipairs(data.private) do
			if type(entry) == "table" and tonumber(entry.userId) == LocalPlayer.UserId then
				WinCinema.pendingPrivate = entry.cut
				WinCinema.pendingOther = otherOf(data)
			end
		end
	end
	local winnerName = if handWon then Terms.role("Kira", "Name") else Terms.side("Team", "Name")
	local function title(): () -> ()
		return Cinema.card({
			kicker = if participant then (if won then "Victory" else "Defeat") else Terms.phase("Outro"),
			title = Terms.f("{name} wins", { name = winnerName }),
			subtitle = if type(data.reason) == "string" then data.reason else nil,
			color = if handWon then C.blood else C.steel:Lerp(C.void, 0.4),
			typewriter = true,
			y = 0.74,
		})
	end
	if type(data.shot) == "string" and ShotPlayer.exists(data.shot) then
		Sfx.play("bell")
		staged(cue, title)
		return
	end

	local cleanup: { () -> () } = {}
	local token = CameraDirector.take(left + 0.5)
	Cinema.letterbox(true)
	Sfx.play("bell")

	local center = if typeof(data.center) == "Vector3" then data.center else nil
	local lines = namesOf(data)
	local timing = if type(data.timing) == "table" then data.timing else {}
	local bookTime = if #lines > 0 then tonumber(timing.book) or ManualTiming.OUTRO else 0
	local aceTime = tonumber(timing.ace) or 0
	local firstShot = tonumber(timing.opening) or (left - bookTime) * 0.5
	local centrepiece = if type(data.centrepiece) == "string" then data.centrepiece else nil
	local stopCut: (() -> ())? = nil
	if centrepiece and WinCinema.get(centrepiece) then
		-- the lead's win cutscene, on everyone's screen, from the cue's start (it takes the camera itself)
		CameraDirector.release(token)
		stopCut = WinCinema.play(
			centrepiece,
			{ userId = tonumber(data.lead), other = otherOf(data), at = cue.at, wait = false }
		)
	elseif center then
		table.insert(cleanup, sweep(token, center, firstShot))
	end
	-- (never over the lead's win cutscene, 2026-12-22: it stood across the middle of every one of them)
	if not stopCut then
		table.insert(cleanup, title())
	end
	-- A world written by the Hand is washed in red until the end.
	local untint = if handWon
		then Cinema.tint({ TintColor = Color3.fromRGB(255, 190, 190), Saturation = -0.3 }, 1.5)
		else nil

	task.wait(firstShot)
	for index = #cleanup, 1, -1 do
		cleanup[index]()
	end
	if stopCut then
		-- (the cutscene over: the camera back for the names and the lights)
		stopCut()
		token = CameraDirector.take(math.max(1, endAt - workspace:GetServerTimeNow()) + 0.5)
		Cinema.letterbox(true)
	end
	cleanup = {}
	if stopCut then
		local hide = title()
		task.delay(2.6, hide)
	end
	if untint then
		table.insert(cleanup, untint)
	end

	-- Every name written in the Manual.
	if bookTime > 0 then
		local writing = if type(data.writing) == "string" then data.writing else nil
		local stop = BookStage.play(token, lines, bookTime - 0.4, writing)
		task.wait(bookTime)
		stop()
	end

	-- Ace, under the lights, when the Bureau won (and no win cutscene of theirs already showed them).
	local ace = if aceTime > 0 then Cinema.character(tonumber(data.aceUserId)) else nil
	if ace then
		local aceCleanup: { () -> () } = {}
		Sfx.play("gavel")
		table.insert(aceCleanup, Cinema.spotlight(ace, Color3.new(1, 1, 1)))
		table.insert(aceCleanup, Cinema.outline(ace, C.white))
		-- (the room's lamps sink round the table as the lights find them, a cold light lining them from behind)
		local aceWide = ShotSolver.frame(ace, { distance = 8, height = 1.6, angle = -18 })
		local aceRoot = ace:FindFirstChild("HumanoidRootPart")
		if aceRoot and aceRoot:IsA("BasePart") then
			table.insert(aceCleanup, StageLight.dip(aceRoot.Position, 45, 0.35, aceTime))
		end
		table.insert(aceCleanup, StageLight.rim(ace, aceWide.Position, Color3.fromRGB(205, 220, 255), 2.6))
		CameraDirector.cut(token, aceWide, 50)
		CameraDirector.move(token, ShotSolver.frame(ace, { distance = 5.5, height = 1, angle = -8 }), aceTime * 0.9, 42)
		table.insert(
			aceCleanup,
			Cinema.card({
				kicker = Terms.f("{Zero}"),
				title = if type(data.leadPublicName) == "string" then data.leadPublicName else "",
				color = C.void,
				textColor = C.white,
				y = 0.74,
			})
		)
		task.wait(aceTime)
		for index = #aceCleanup, 1, -1 do
			aceCleanup[index]()
		end
	end

	-- The Hand, under the lights.
	local hand = Cinema.character(tonumber(data.handUserId))
	if hand then
		Sfx.play("gavel")
		table.insert(cleanup, Cinema.spotlight(hand, if handWon then C.red else Color3.new(1, 1, 1)))
		table.insert(cleanup, Cinema.outline(hand, C.red))
		-- (the lamps falter and sink round the Hand; a red light from behind when the Hand won, a cold one when not)
		local handWide = ShotSolver.frame(hand, { distance = 9, height = 2, angle = 20 })
		local handRoot = hand:FindFirstChild("HumanoidRootPart")
		if handRoot and handRoot:IsA("BasePart") then
			table.insert(
				cleanup,
				StageLight.dip(handRoot.Position, 45, 0.3, math.max(1, endAt - workspace:GetServerTimeNow()))
			)
		end
		local rimColour = if handWon then Color3.fromRGB(255, 52, 60) else Color3.fromRGB(205, 220, 255)
		table.insert(cleanup, StageLight.rim(hand, handWide.Position, rimColour, 3))
		CameraDirector.cut(token, handWide, 55)
		local rest = math.max(0.5, endAt - workspace:GetServerTimeNow())
		CameraDirector.move(token, ShotSolver.frame(hand, { distance = 5, height = 0.8, angle = 8 }), rest * 0.9, 40)
	end
	if type(data.handPublicName) == "string" then
		table.insert(
			cleanup,
			Cinema.card({
				kicker = Terms.f("{Hand} was"),
				title = data.handPublicName,
				subtitle = if type(data.handRealName) == "string" then "Real name: " .. data.handRealName else nil,
				color = C.void,
				textColor = C.red,
				y = 0.74,
			})
		)
	end

	task.wait(math.max(0, endAt - workspace:GetServerTimeNow() - 0.3))
	for index = #cleanup, 1, -1 do
		cleanup[index]()
	end
	Cinema.letterbox(false)
	CameraDirector.release(token)
end
