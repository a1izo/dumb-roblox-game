-- The HUD in a match, drawn with the Notch kit. It is the quiet side of the design: steady, grey, and red
-- only for danger (the last ten seconds, Diavolo's side). Nothing in a match glitches.
--   phase banner  (top centre)   the phase in Melodrama on a dark bar; under it one plain shadowed line:
--                                the clock (equal-width digits: in free roam, the time until a meeting is
--                                called anyway), the Bureau's task bar, and the place under it. Hidden
--                                while a cutscene plays.
--   objectives    (top left)     lines, filled in by the objective tracker
--   identity      (bottom left)  your ID seal, role, username and, one per line, what you
--                                carry and can do
--   actions       (bottom right) square chips with an icon and a key, from Input/Actions;
--                                the name shows on hover
-- On touch screens the identity card moves to the left middle and the actions become a grid
-- of bigger chips on the right edge, clear of the thumbstick and the jump button. Between
-- matches the lobby panel takes over and the HUD stays out of the way.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Roles = require(Shared:WaitForChild("Roles"))
local Bindings = require(Shared:WaitForChild("Bindings"))
local Terms = require(Shared:WaitForChild("Terms"))

local Actions = require(script.Parent.Parent.Input.Actions)
local ClientState = require(script.Parent.Parent.ClientState)
local Clock = require(script.Parent.Core.Clock)
local Glitch = require(script.Parent.Core.Glitch)
local Motion = require(script.Parent.Core.Motion)
local Router = require(script.Parent.Core.Router)
local UiSound = require(script.Parent.Core.UiSound)
local Kit = require(script.Parent.Kit)
local Keys = require(script.Parent.Parent.Input.Keys)
local Screens = require(script.Parent.Screens)

local C = Kit.color
local T = Kit.Tokens

local Hud = {}

-- Seal emblem per role (the seal is only on your own screen).
local ROLE_ICON = {
	Kira = "hand",
	Follower = "cultist",
	L = "zero",
	Watari = "butler",
	TaskForce = "agency",
}

-- Icon per action id.
local ACTION_ICON = {
	quickChat = "palm",
	note = "note",
	ability = "grimoire",
	ability2 = "eye",
	tasks = "check",
	help = "help",
}

-- Phase banner
local banner: Frame
local bannerText: any
local clockLabel: any
local clockShadow: any
local bannerGlitch: any
local clockIcon: ImageLabel
local marks: Frame
local infoLabel: TextLabel
local bannerExtra: Frame

-- Identity
local badge: Frame
local seal: Frame
local sealHolder: Frame
local roleText: any
local nameLabel: TextLabel
local abilities: Frame
local alliesLabel: TextLabel
local cardHint: TextLabel

-- Objectives and actions
local objectives: Frame
local objectivesNotice: any -- the notice around them (Kit/Notice)
local objectivesHeld = false -- shown only while Tab (or the pad's D-Up) is held: Controllers/TabView
local syncObjectives: () -> () = function() end
local actionBar: Frame
local actionKey = ""

local lastPhase = ""
local lastRole = ""
local lastAbilities = ""

-- Touch screens: chips per row in the action grid.
local TOUCH_COLUMNS = 3
local TOUCH_CHIP = 72

-- Phase banner --------------------------------------------------------------------------------

-- The Bureau's task bar: a thin track that fills as case files are done (nobody's share is shown).
local TASK_BAR_WIDTH = 120
local barFill: Frame? = nil
local barDone = 0
local barLabel: TextLabel? = nil

local function renderMarks(done: number, total: number)
	if not barFill then
		Kit.clear(marks)
		local track = Kit.Base.make("Frame", {
			Name = "TaskBar",
			BackgroundColor3 = C.g4,
			BorderSizePixel = 0,
			Size = UDim2.fromOffset(TASK_BAR_WIDTH, 6),
			LayoutOrder = 1,
			Parent = marks,
		})
		barFill = Kit.Base.make("Frame", {
			Name = "Fill",
			BackgroundColor3 = C.white,
			BorderSizePixel = 0,
			Size = UDim2.fromScale(0, 1),
			Parent = track,
		}) :: Frame
		barLabel = Kit.label({
			Text = "",
			font = "label",
			size = "micro",
			color = C.g6,
			TextWrapped = false,
			AutomaticSize = Enum.AutomaticSize.XY,
			Size = UDim2.fromOffset(0, 0),
			LayoutOrder = 2,
			Parent = marks,
		})
	end
	if done > barDone and done > 0 then
		UiSound.play("fileDone")
	end
	barDone = done
	local share = if total > 0 then math.clamp(done / total, 0, 1) else 0
	if barFill then
		barFill.Size = UDim2.fromScale(share, 1)
	end
	if barLabel then
		barLabel.Text = string.format("%d%%", math.floor(share * 100))
	end
end

local function updateBanner()
	local state = ClientState.public
	-- Only for those in the case or watching it (the lobby has its own title), and the cutscene's own card
	-- says where you are, so the banner steps aside while one plays.
	local inCase = ClientState.isParticipant() or ClientState.isWatching()
	banner.Visible = state.active == true and inCase and not Actions.CUTSCENE_PHASES[state.phase]
	if not state.active then
		lastPhase = "Lobby"
		return
	end
	local phase = state.phase
	if phase ~= lastPhase then
		lastPhase = phase
		if banner.Visible then
			UiSound.play("phaseTurn")
		end
		bannerText:set(Terms.phase(phase))
		bannerGlitch:enter()
		Motion.slideIn(banner, Vector2.new(0, -24), T.motion.slow)
	end
	local bar = state.taskBar
	marks.Visible = bar ~= nil and (bar.total or 0) > 0
	if bar then
		renderMarks(bar.done or 0, bar.total or 0)
	end
	if not ClientState.isLiving() then
		infoLabel.Text = if ClientState.isParticipant() then "Spectating" else "Watching"
		infoLabel.TextColor3 = C.white
	else
		infoLabel.Text = tostring(state.mapName or "")
		infoLabel.TextColor3 = C.g6
	end
end

local function clockText(seconds: number): string
	if not ClientState.public.active then
		return clockLabel.text
	end
	-- The last ten seconds are in red (danger).
	local urgent = seconds <= 10
	clockLabel:setColor(if urgent then C.danger else C.bone)
	clockIcon.ImageColor3 = if urgent then C.danger else C.dim
	local text = Clock.format(seconds)
	clockShadow:set(text)
	return text
end

-- Identity -------------------------------------------------------------------------------------

local function alliesText(private): string
	local parts = {}
	for _, ally in ipairs(private.allies or {}) do
		local info = Roles.get(ally.role)
		table.insert(
			parts,
			string.format("%s: %s%s", info.display, ally.publicName, if ally.alive then "" else " (dead)")
		)
	end
	return table.concat(parts, "   ")
end

-- What you carry and what you can do right now, one line each.
local function abilityLines(private, phase: string): { string }
	local list = {}
	if private.carrying == "blank" then
		table.insert(list, "Blank sheet")
	elseif private.carrying == "note" then
		table.insert(list, "Written note")
	end
	if private.eyes then
		table.insert(list, Terms.f("{Eyes}: {s}s left", { s = private.eyes.lifeLeft }))
	end
	if private.learned and #private.learned > 0 then
		table.insert(list, string.format("Names known: %d", #private.learned))
	end
	if private.role == "Kira" and phase == "Investigation" then
		local left = math.ceil((tonumber(private.writeReadyAt) or 0) - workspace:GetServerTimeNow())
		table.insert(
			list,
			if private.writing
				then "Writing"
				elseif left > 0 then "Manual closed"
				else Keys.resolve("Manual ready ({key.manual})")
		)
	end
	if private.isAce then
		table.insert(
			list,
			if private.fakeAce
				then Terms.f("Fake {zero}")
				elseif private.arrestUsed then "Arrest used"
				else Keys.resolve("Arrest ready ({key.arrest})")
		)
	end
	if not private.bellUsed and phase == "Investigation" then
		table.insert(list, "Bell: 1 ring")
	end
	return list
end

local function renderAbilities(list: { string })
	local key = table.concat(list, "|")
	if key == lastAbilities then
		return
	end
	lastAbilities = key
	Kit.clear(abilities)
	for index, text in ipairs(list) do
		local line = Kit.frame({
			Name = "Ability",
			Size = UDim2.new(1, 0, 0, 0),
			AutomaticSize = Enum.AutomaticSize.Y,
			LayoutOrder = index,
			Parent = abilities,
		})
		-- A small grey square marks each line.
		Kit.Base.make("Frame", {
			Name = "Mark",
			BackgroundColor3 = C.dim,
			BorderSizePixel = 0,
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromOffset(5, 10),
			Size = UDim2.fromOffset(6, 6),
			Parent = line,
		})
		Kit.label({
			Text = text,
			size = "small",
			Position = UDim2.fromOffset(16, 0),
			Size = UDim2.new(1, -16, 0, 0),
			Parent = line,
		})
	end
	abilities.Visible = #list > 0
end

local function rebuildSeal(role: string, color: Color3)
	if seal then
		seal:Destroy()
	end
	seal = Kit.seal({
		size = 60,
		color = color,
		icon = ROLE_ICON[role] or "agency",
		-- Your own Roblox head shot (only ever on your own screen); the role icon shows until it loads.
		portrait = Players.LocalPlayer.UserId,
		ZIndex = 3,
		Parent = sealHolder,
	})
end

local function updateBadge()
	local participant = ClientState.isParticipant()
	local phase = ClientState.phase()
	badge.Visible = participant and phase ~= "Vote" and not Actions.CUTSCENE_PHASES[phase]
	if not participant then
		return
	end
	local private = ClientState.private
	local me = ClientState.me()
	local role = private.role or "TaskForce"
	local info = Roles.get(role)
	local hostile = role == "Kira" or role == "Follower"
	local color = if hostile then C.danger else C.g6
	if role .. tostring(private.inMatch) ~= lastRole then
		lastRole = role .. tostring(private.inMatch)
		rebuildSeal(role, color)
		roleText:set(if private.inMatch then info.display else "")
		roleText:setColor(if hostile then C.danger else C.bone)
	end
	local status = if me then Terms.status(me.status) else ""
	nameLabel.Text = string.format("%s   %s", tostring(me and me.publicName or ""), status)
	alliesLabel.Text = alliesText(private)
	alliesLabel.Visible = alliesLabel.Text ~= ""
	renderAbilities(abilityLines(private, phase))
	cardHint.Text = if Kit.Layout.isTouch() then "Hold for role card" else Keys.resolve("{key.card}: role card")
end

-- Actions ---------------------------------------------------------------------------------------

local function renderActions()
	local view = Router.view()
	local touch = Kit.Layout.isTouch()
	-- The meeting panel carries its own buttons; keys still work while the bar is hidden.
	local hideForMeeting = view.phase == "Meeting"
		or view.phase == "Vote"
		or Actions.CUTSCENE_PHASES[view.phase] == true
	local available = if view.participant and not hideForMeeting then Actions.available(view) else {}
	-- On a touch screen the player may have hidden some buttons (Settings > Controls > Touch).
	local touchLayout = Bindings.touchLayout(Keys.saved())
	if touch then
		local shown = {}
		for _, action in ipairs(available) do
			if not touchLayout.hide[action.id] then
				table.insert(shown, action)
			end
		end
		available = shown
	end
	-- Rebuild only when the buttons, their labels or the key hints change.
	local parts = {}
	for _, action in ipairs(available) do
		table.insert(parts, action.id .. "=" .. action.label(view) .. "=" .. Actions.hint(action))
	end
	local key = table.concat(parts, "|") .. (if touch then "|touch" .. touchLayout.size else "")
	if key == actionKey then
		return
	end
	actionKey = key
	Kit.clear(actionBar)
	for index, action in ipairs(available) do
		Kit.actionChip({
			icon = ACTION_ICON[action.id],
			label = action.label(view),
			key = Actions.hint(action),
			variant = if action.variant == "primary" then "primary" else nil,
			touch = touch,
			chipSize = if touch then math.floor(TOUCH_CHIP * touchLayout.size) else nil,
			LayoutOrder = index,
			Parent = actionBar,
		}, action.run)
	end
end

-- Layout ----------------------------------------------------------------------------------------

local function layout(class: string)
	local touch = class == "phone" or class == "tablet"
	for _, child in ipairs(actionBar:GetChildren()) do
		if child:IsA("UIGridStyleLayout") then
			child:Destroy()
		end
	end
	if touch then
		badge.AnchorPoint = Vector2.new(0, 0.5)
		badge.Position = UDim2.new(0, 12, 0.55, 0)
		-- A grid of big chips on the right edge (or the left, as the player set it), filled from that edge,
		-- above the jump button; their size and height are the player's too (Settings > Controls > Touch).
		local own = Bindings.touchLayout(Keys.saved())
		local chip = math.floor(TOUCH_CHIP * own.size)
		local left = own.side == "left"
		actionBar.AnchorPoint = Vector2.new(if left then 0 else 1, 0.5)
		actionBar.Position = UDim2.new(if left then 0 else 1, if left then 12 else -12, own.height, 0)
		actionBar.Size = UDim2.fromOffset(chip * TOUCH_COLUMNS + T.space.s * (TOUCH_COLUMNS - 1), 0)
		actionBar.AutomaticSize = Enum.AutomaticSize.Y
		local grid = Kit.grid(actionBar, UDim2.fromOffset(chip, chip), T.space.s)
		grid.StartCorner = if left then Enum.StartCorner.TopLeft else Enum.StartCorner.TopRight
		grid.HorizontalAlignment = if left then Enum.HorizontalAlignment.Left else Enum.HorizontalAlignment.Right
		-- (the identity card sits on the left middle: on the left side the chips go below it)
		if left then
			badge.Position = UDim2.new(0, 12, own.height - 0.2, 0)
		end
		objectivesNotice:setWidth(250)
	else
		Kit.Layout.place(badge, "bottomLeft")
		-- One row of chips, as wide as they need, growing to the left.
		Kit.Layout.place(actionBar, "bottomRight")
		actionBar.Size = UDim2.fromOffset(0, 56)
		actionBar.AutomaticSize = Enum.AutomaticSize.X
		Kit.list(actionBar, T.space.s, true, Enum.HorizontalAlignment.Right)
		objectivesNotice:setWidth(T.notice.width)
	end
	bannerText:setSize(if class == "phone" then T.size.title else T.size.heading)
	actionKey = ""
	renderActions()
end

-- Setup -----------------------------------------------------------------------------------------

local function buildBanner()
	-- A CanvasGroup, so the whole banner can blink when the phase changes.
	banner = Kit.Base.make("CanvasGroup", {
		Name = "PhaseBanner",
		BackgroundTransparency = 1,
		Size = UDim2.fromOffset(0, 0),
		AutomaticSize = Enum.AutomaticSize.XY,
		Visible = false,
		Parent = Screens.hud,
	}) :: any
	Kit.Layout.place(banner, "topCenter", Vector2.new(0, -6))
	Kit.list(banner, T.space.xs, false, Enum.HorizontalAlignment.Center)
	-- The phase in big lowercase (concept A), boiling, with a dark edge so it reads over a bright room.
	local phaseLabel = Kit.label({
		Text = "",
		font = "title",
		size = 46,
		color = C.bone,
		TextWrapped = false,
		AutomaticSize = Enum.AutomaticSize.XY,
		Size = UDim2.fromOffset(0, 0),
		LayoutOrder = 1,
		Parent = banner,
	})
	phaseLabel:SetAttribute("KeepFont", true)
	phaseLabel.TextStrokeColor3 = C.g0
	phaseLabel.TextStrokeTransparency = 0.6
	Kit.Boil.attach(phaseLabel, 1, 0.2)
	bannerText = {
		set = function(_, text: string)
			phaseLabel.Text = string.lower(text)
		end,
		setSize = function(_, size: number)
			phaseLabel.TextSize = size + 12
		end,
	}
	-- A thin line under it with the one sparkle (the only other place a sparkle goes is a tip).
	local line = Kit.frame({ Name = "Line", Size = UDim2.fromOffset(280, 16), LayoutOrder = 4, Parent = banner })
	Kit.Boil.attach(Kit.Base.make("Frame", {
		Name = "Rule",
		BackgroundColor3 = C.bone,
		BackgroundTransparency = 0.3,
		BorderSizePixel = 0,
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.fromScale(0, 0.5),
		Size = UDim2.new(1, 0, 0, 1),
		Parent = line,
	}))
	local spark = Kit.label({
		Text = "✦",
		font = "body",
		size = 16,
		color = C.bone,
		TextWrapped = false,
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		AutomaticSize = Enum.AutomaticSize.XY,
		Size = UDim2.fromOffset(0, 0),
		Parent = line,
	})
	Kit.Boil.attach(spark, 1)
	-- The clock, the rounds and the place: plain lines with a soft shadow, no panel behind them.
	local inner = Kit.frame({
		Name = "Inner",
		Size = UDim2.fromOffset(0, 0),
		AutomaticSize = Enum.AutomaticSize.XY,
		LayoutOrder = 2,
		Parent = banner,
	})
	Kit.list(inner, T.space.xxs, false, Enum.HorizontalAlignment.Center)
	local row = Kit.frame({
		Name = "Clock",
		Size = UDim2.fromOffset(0, 32),
		AutomaticSize = Enum.AutomaticSize.X,
		LayoutOrder = 1,
		Parent = inner,
	})
	Kit.list(row, T.space.m, true, Enum.HorizontalAlignment.Center)
	clockIcon = Kit.icon({ name = "clock", size = 20, color = C.dim, LayoutOrder = 1, Parent = row })
	-- The digits get a dark copy 2 px down and right, so they read over a bright room.
	local clockHolder = Kit.frame({
		Name = "ClockDigits",
		Size = UDim2.fromOffset(0, 0),
		AutomaticSize = Enum.AutomaticSize.XY,
		LayoutOrder = 2,
		Parent = row,
	})
	clockShadow = Kit.num({
		text = "0:00",
		size = 26,
		color = C.g0,
		Position = UDim2.fromOffset(2, 2),
		ZIndex = 1,
		Parent = clockHolder,
	})
	clockShadow:setTransparency(0.35)
	clockLabel = Kit.num({ text = "0:00", size = 26, color = C.bone, ZIndex = 2, Parent = clockHolder })
	marks = Kit.frame({
		Name = "Rounds",
		Size = UDim2.fromOffset(0, 14),
		AutomaticSize = Enum.AutomaticSize.X,
		LayoutOrder = 3,
		Parent = row,
	})
	Kit.list(marks, 4, true, Enum.HorizontalAlignment.Center)
	infoLabel = Kit.label({
		Text = "",
		font = "mono",
		size = "small",
		upper = true,
		color = C.g6,
		TextWrapped = false,
		AutomaticSize = Enum.AutomaticSize.XY,
		Size = UDim2.fromOffset(0, 0),
		LayoutOrder = 2,
		Parent = inner,
	})
	infoLabel.TextStrokeColor3 = C.g0
	infoLabel.TextStrokeTransparency = 0.45
	Clock.bind(clockLabel, clockText)
	-- Room under the panel for controls that belong with the phase (the Deathsinger HUD).
	bannerExtra = Kit.frame({
		Name = "Extra",
		Size = UDim2.fromOffset(0, 0),
		AutomaticSize = Enum.AutomaticSize.XY,
		LayoutOrder = 3,
		Parent = banner,
	})
	-- A one-time glitch when the phase changes (the HUD itself never loops).
	bannerGlitch = Glitch.attach(banner, { loop = false, enter = false })
end

local function buildBadge()
	local page, content = Kit.page({
		Name = "Identity",
		tone = "raised",
		-- (no panel: who you are floats over the world, concept A)
		alpha = 1,
		padding = T.notice.padding,
		autoHeight = true,
		Size = UDim2.fromOffset(T.notice.width, 0),
		Visible = false,
		Parent = Screens.hud,
	})
	badge = page
	Kit.list(content, T.space.s)
	-- The seal beside who you are; below it, a line per thing you carry or can do.
	local top = Kit.frame({
		Name = "Top",
		Size = UDim2.new(1, 0, 0, 0),
		AutomaticSize = Enum.AutomaticSize.Y,
		LayoutOrder = 1,
		Parent = content,
	})
	sealHolder = Kit.frame({ Name = "SealHolder", Size = UDim2.fromOffset(60, 60), Parent = top })
	local column = Kit.frame({
		Name = "Column",
		Position = UDim2.fromOffset(72, 0),
		Size = UDim2.new(1, -72, 0, 0),
		AutomaticSize = Enum.AutomaticSize.Y,
		Parent = top,
	})
	Kit.list(column, 2)
	-- The role in big lowercase, boiling; username and state in mono under it.
	local roleLabel = Kit.label({
		Text = "",
		font = "title",
		size = 44,
		color = C.bone,
		TextWrapped = false,
		AutomaticSize = Enum.AutomaticSize.XY,
		Size = UDim2.fromOffset(0, 0),
		LayoutOrder = 1,
		Parent = column,
	})
	roleLabel:SetAttribute("KeepFont", true)
	roleLabel.TextStrokeColor3 = C.g0
	roleLabel.TextStrokeTransparency = 0.6
	Kit.Boil.attach(roleLabel, 1, 0.2)
	roleText = {
		set = function(_, text: string)
			roleLabel.Text = string.lower(text)
		end,
		setColor = function(_, color: Color3)
			roleLabel.TextColor3 = color
		end,
	}
	nameLabel = Kit.label({ font = "mono", size = "small", LayoutOrder = 2, Parent = column })
	alliesLabel = Kit.label({ size = "micro", color = C.dim, LayoutOrder = 3, Parent = column })
	abilities = Kit.frame({
		Name = "Abilities",
		Size = UDim2.new(1, 0, 0, 0),
		AutomaticSize = Enum.AutomaticSize.Y,
		Visible = false,
		LayoutOrder = 2,
		Parent = content,
	})
	Kit.list(abilities, T.space.xxs)
	cardHint = Kit.label({ font = "mono", size = "micro", color = C.dim, LayoutOrder = 3, Parent = content })
end

function Hud.init()
	buildBanner()
	buildBadge()
	-- The list floats over the world with no box (concept A): mono lines with drawn boxes, top left.
	local objectivesGroup = Kit.frame({
		Name = "ObjectivesPanel",
		Size = UDim2.fromOffset(T.notice.width, 0),
		AutomaticSize = Enum.AutomaticSize.Y,
		-- (always shown: with no lines it is empty and takes no room)
		Visible = true,
		Parent = Screens.hud,
	})
	Kit.Layout.place(objectivesGroup, "topLeft", Vector2.new(0, 4))
	Kit.list(objectivesGroup, T.space.xs)
	objectivesNotice = {
		group = objectivesGroup,
		setWidth = function(_, width: number)
			objectivesGroup.Size = UDim2.fromOffset(width, 0)
		end,
	}
	objectives = objectivesGroup
	syncObjectives = function()
		local any = false
		for _, child in ipairs(objectives:GetChildren()) do
			if child:IsA("GuiObject") then
				any = true
			end
		end
		objectivesNotice.group.Visible = any and objectivesHeld
	end
	objectives.ChildAdded:Connect(syncObjectives)
	objectives.ChildRemoved:Connect(syncObjectives)
	-- Its layout (a row, or a grid on touch screens) is set by layout().
	actionBar = Kit.frame({ Name = "ActionBar", Parent = Screens.hud })

	local function refresh()
		updateBanner()
		updateBadge()
		renderActions()
	end
	ClientState.PublicChanged:Connect(refresh)
	ClientState.PrivateChanged:Connect(refresh)
	ClientState.WatchChanged:Connect(refresh)
	UserInputService.LastInputTypeChanged:Connect(renderActions)
	Kit.Layout.watch(layout)
	-- The touch layout is part of the player's key set: a change re-lays the buttons.
	local lastTouch = ""
	ClientState.ProfileChanged:Connect(function()
		local own = Bindings.touchLayout(Keys.saved())
		local hidden = {}
		for id in pairs(own.hide) do
			table.insert(hidden, id)
		end
		table.sort(hidden)
		local now = string.format("%s %.2f %.2f %s", own.side, own.size, own.height, table.concat(hidden, ","))
		if now ~= lastTouch then
			lastTouch = now
			if Kit.Layout.isTouch() then
				layout(Kit.Layout.class())
			end
		end
	end)
	refresh()
	-- Cooldowns (the Manual, sabotage) run out between state pushes: look again every second.
	task.spawn(function()
		while true do
			task.wait(1)
			if ClientState.phase() == "Investigation" and ClientState.isParticipant() then
				refresh()
			end
		end
	end)
end

-- Where the phase banner (phase, clock, place) ends on screen, in absolute pixels, or nil while it is hidden.
-- The announcer slams in under it.
function Hud.bannerBottom(): number?
	if not banner or not banner.Visible then
		return nil
	end
	return banner.AbsolutePosition.Y + banner.AbsoluteSize.Y
end

-- The container the objective tracker fills with lines (inside a notice that hides when it is empty).
function Hud.objectives(): Frame
	return objectives
end

-- Shows or hides the objectives (held open by Controllers/TabView).
function Hud.setObjectivesShown(shown: boolean)
	objectivesHeld = shown
	syncObjectives()
end

-- The identity card on the HUD; pressing and holding it shows the full role card.
function Hud.badge(): Frame
	return badge
end

-- The slot under the phase banner's plate, centred with it (the Specter HUD lives there).
function Hud.bannerExtra(): Frame
	return bannerExtra
end

-- Where a HUD piece ends, in design pixels from the top of the safe area (0 while hidden).
local function bottomOf(gui: GuiObject): number
	if not gui.Visible then
		return 0
	end
	local scale = Kit.Base.scaleOf(gui)
	return (gui.AbsolutePosition.Y + gui.AbsoluteSize.Y - Screens.hud.AbsolutePosition.Y) / scale
end

-- Where the guide's tips go: under the objectives on the left, or under the phase banner on
-- phones (where the identity card takes the left side); beside `clear` instead when it is given and shown (a panel
-- open on the left, the vote, which a tip under the objectives would cover). Returns a position and an anchor.
function Hud.tipPlacement(clear: GuiObject?): (UDim2, Vector2)
	if Kit.Layout.isPhone() then
		local y = bottomOf(banner) + T.space.s
		-- Centred under the banner, unless that lands on the identity card's lines (they run well past the card):
		-- then it starts just right of the furthest of them.
		local scale = Kit.Base.scaleOf(Screens.hud)
		local origin = Screens.hud.AbsolutePosition.X
		local right = 0
		for _, gui in ipairs({ badge, objectivesNotice.group }) do
			if gui.Visible then
				for _, item in ipairs(gui:GetDescendants()) do
					if item:IsA("TextLabel") and item.Visible and item.Text ~= "" and item.TextTransparency < 1 then
						right = math.max(right, item.AbsolutePosition.X + item.TextBounds.X)
					end
				end
				right = math.max(right, gui.AbsolutePosition.X + gui.AbsoluteSize.X)
			end
		end
		local centred = Screens.hud.AbsoluteSize.X / 2 - T.notice.phoneWidth * scale / 2
		local start = right + T.space.s * scale - origin
		if right > 0 and start > centred then
			return UDim2.new(0, math.floor(start / scale), 0, y), Vector2.new(0, 0)
		end
		return UDim2.new(0.5, 0, 0, y), Vector2.new(0.5, 0)
	end
	if clear and clear.Visible then
		local scale = Kit.Base.scaleOf(clear)
		local origin = Screens.hud.AbsolutePosition
		local right = (clear.AbsolutePosition.X + clear.AbsoluteSize.X - origin.X) / scale
		local top = (clear.AbsolutePosition.Y - origin.Y) / scale
		return UDim2.new(0, right + T.space.m, 0, top), Vector2.new(0, 0)
	end
	return UDim2.new(0, T.space.l, 0, math.max(bottomOf(objectivesNotice.group), T.space.l) + T.space.m),
		Vector2.new(0, 0)
end

return Hud
