-- The lobby, the loud side of the design. At the top centre, the Death's Gambit ransom-note title with the
-- quote under it ("Diavolo" in red Aktura, the only word of it that glitches; the rest floats very gently).
-- On the left, from a quarter of the way down: the READY button, the queue status, and the menu (Quests,
-- Shop...) in a zigzag, each entry floating on its own beat; while a case is running, "Spectate" is its last
-- entry (for everyone, players who joined during the case too).
-- On a touch screen the menu entries fold away behind one "Menu" entry under READY: Roblox's thumbstick takes
-- the lower left of the screen, and a column of buttons over it ate the taps meant for moving (2026-11-13).
-- On the right, your card: rank seal, XP, coins, and the way to your profile and the leaderboards. On a touch
-- screen it ends just above Roblox's jump button, and on a phone it is cut down to your portrait, name and
-- coins over the two buttons.
--
-- Only the wordmark and the red "Diavolo" blip, every few seconds; READY, the menu and the profile buttons
-- stay still and blip once when hovered (Core/HoverGlitch). The lobby comes in from black (UI/LobbyIntro) on
-- joining and on coming back from a case, then plays its entrance: the title cards fall in, everything else
-- glitches in over 1.5 s. The VHS
-- look belongs to the lobby only, so this page turns Glitch off while you are in a case or watching one.
-- "Hide UI" in the menu hides all of it (and chat) to look at the world; an eye button at the top left brings
-- it back. For a Specter waiting here (away from the case, hidden), "Spectate" takes them back in as a ghost.
-- How to Play lives in Settings (and on H). The HUD's phase banner is hidden here, so the queue status
-- lives on this page.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Net = require(Shared:WaitForChild("Net"))
local Terms = require(Shared:WaitForChild("Terms"))
local TouchSafe = require(Shared:WaitForChild("UI"):WaitForChild("TouchSafe"))

local ClientState = require(script.Parent.Parent.ClientState)
local DirectorPanel = require(script.Parent.DirectorPanel)
local Device = require(script.Parent.Core.Device)
local Glitch = require(script.Parent.Core.Glitch)
local LobbyChrome = require(script.Parent.Core.LobbyChrome)
local Kit = require(script.Parent.Kit)
local LobbyIntro = require(script.Parent.LobbyIntro)
local MapPreloader = require(script.Parent.Parent.World.MapPreloader)
local Motion = require(script.Parent.Core.Motion)
local Router = require(script.Parent.Core.Router)
local TouchControls = require(script.Parent.Core.TouchControls)
local TrialObjective = require(script.Parent.Parent.Onboarding.TrialObjective)
local Screens = require(script.Parent.Screens)

local C = Kit.color
local T = Kit.Tokens

local ReadyRemote = Net.event("Ready")
local WatchRemote = Net.event("Watch")

local LobbyPanel = {}

-- `vip`: only in a private server you own; `running`: only while a case is running; `action`: not a screen
-- but something done at once.
local MENU = {
	{ text = "Quests", screen = "quests" },
	{ text = "Shop", screen = "shop" },
	{ text = "Inventory", screen = "inventory" },
	{ text = "Emotes", screen = "quickChat" },
	{ text = "Party", screen = "party" },
	{ text = "Settings", screen = "settings" },
	{ text = "Private server", screen = "director", vip = true },
	{ text = "Hide UI", action = "hide" },
	{ text = "Spectate", action = "spectate", running = true },
}

-- The zigzag: every other menu entry is pushed this far right.
local ZIGZAG = { pc = 40, phone = 20 }
-- Where the left column starts, down from the top of the screen.
local COLUMN_TOP = { pc = 0.25, phone = 0.13 }
local DIAVOLO = "Diavolo"
-- A phone's touch targets (Ready, Menu, a menu entry) in layout pixels: 62 is 44.6 px on the screen at the smallest
-- phone scale (0.72), and more on a larger one.
local PHONE_TOUCH = 62
-- The phone's unfolded menu: three columns of cells this wide, this far apart.
local GRID_CELL = 160
local GRID_GAP = 4
-- Where the title's letters come to rest, from the top of the screen (level with Roblox's buttons).
local TITLE_TOP = 6

local menu: Frame
local titleBlock: Frame
local wordmark: any
local wordmarkHolder: CanvasGroup
local quoteGroup: CanvasGroup
local quoteFloat: Frame
local quoteGlitch: any
local diavoloGlitch: any
local contents: Frame
local menuRows: { { wrap: CanvasGroup, glitch: any } } = {}
local profileAnchor: Frame
local profileGroup: CanvasGroup
local profileGlitch: any
local profilePage: Frame
local profileContent: Frame
local rankSeal: Frame
local sealSize = 64
-- The rank and the XP bar are left off the phone's short card (they are in the Profile window).
local rankText: any = nil
local setXp: ((number, boolean?) -> ())? = nil
local xpLabel: TextLabel? = nil
local coinsLabel: TextLabel
local statusGroup: CanvasGroup
local statusGlitch: any
local statusLabel: TextLabel
local readyHolder: CanvasGroup
local readyGlitch: any
local readyButton: TextButton
-- The touch screen's "Menu" entry (folds the menu away), and whether the menu is unfolded.
local toggleHolder: Frame
local menuOpen = false
local saveWarning: TextLabel
local linkGlitches: { any } = {}
local lastCoins: number? = nil
local lastReady: boolean? = nil
local lastRank = ""
-- The lobby stays hidden behind the intro's black until its entrance plays.
local introHidden = true
local lastVisible: boolean? = nil
local lastRunning: boolean? = nil
-- Built further down (the menu entries depend on the lobby state).
local buildContents: (boolean) -> ()
local returning = false

local columnShare = COLUMN_TOP.pc
-- Two invisible probes: one filling the full-screen layer, one at the corner of the HUD layer (which starts
-- under Roblox's top bar). Between them they say how tall the screen is and where the HUD layer begins.
local screenProbe: Frame
local hudProbe: Frame

-- The column starts `columnShare` of the way down the whole screen.
local function placeColumn()
	if not menu or not screenProbe or not hudProbe then
		return
	end
	local inset = hudProbe.AbsolutePosition.Y - screenProbe.AbsolutePosition.Y
	local top = columnShare * screenProbe.AbsoluteSize.Y - inset
	menu.AnchorPoint = Vector2.new(0, 0)
	menu.Position = UDim2.fromOffset(T.space.l, math.floor(top / Kit.Base.scaleOf(menu)))
end

local function lobbyView(): boolean
	return not ClientState.isParticipant() and not ClientState.isWatching()
end

local eyeButton: GuiObject

local function applyVisibility()
	local view = lobbyView()
	local shown = view and not introHidden and not LobbyChrome.isHidden()
	menu.Visible = shown
	-- (on a touch screen the Trial's panel takes the top right and there is no room for both: the card waits
	-- until the panel has gone, 2026-11-13)
	profileGroup.Visible = shown and not (Device.touch() and TrialObjective.shown())
	-- (the title stands in the full-screen layer, which a cutscene's frame does not hide as it hides the HUD: it showed
	-- over the scene deaths the shop previews, 2026-11-09)
	titleBlock.Visible = shown and Screens.hud:GetAttribute("Cinematic") ~= true
	if eyeButton then
		eyeButton.Visible = view and not introHidden and LobbyChrome.isHidden()
	end
end

-- A transparent CanvasGroup the glitch can blink; marked so a hovered button inside glitches through it.
local function wrapper(props: { [string]: any }): CanvasGroup
	local group = Kit.Base.make("CanvasGroup", {
		Name = props.Name or "Wrap",
		BackgroundTransparency = 1,
		Size = props.Size or UDim2.fromScale(1, 1),
		Position = props.Position,
		AnchorPoint = props.AnchorPoint,
		LayoutOrder = props.LayoutOrder,
		Parent = props.Parent,
	}) :: CanvasGroup
	group:SetAttribute("GlitchWrap", true)
	return group
end

-- A list places its items itself, so a glitch could not shake one sideways. A glitching element in a list
-- therefore sits in a slot of its own size: the list places the slot, the glitch shakes what is inside it.
local function slot(group: GuiObject, order: number, parent: Instance)
	local holder = Kit.frame({ Name = group.Name .. "Slot", Size = group.Size, LayoutOrder = order, Parent = parent })
	group.Position = UDim2.new()
	group.Parent = holder
	group:GetPropertyChangedSignal("Size"):Connect(function()
		holder.Size = group.Size
	end)
end

-- A very slight, endless up-and-down drift (nothing under reduced motion).
local function float(gui: GuiObject, amplitude: number, seconds: number, delay: number)
	if Motion.isReduced() then
		return
	end
	local base = gui.Position
	gui.Position = base + UDim2.fromOffset(0, -amplitude)
	task.delay(delay, function()
		if gui.Parent then
			TweenService:Create(
				gui,
				TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true),
				{ Position = base + UDim2.fromOffset(0, amplitude) }
			):Play()
		end
	end)
end

local function updateProfile()
	local profile = ClientState.profile
	if not profile then
		if rankText then
			rankText:set("")
		end
		return
	end
	if profile.rankName ~= lastRank then
		lastRank = profile.rankName
		if rankText then
			rankText:set(profile.rankName)
		end
		Kit.clear(rankSeal)
		Kit.seal({
			size = sealSize,
			color = C.white,
			text = string.sub(profile.rankName, 1, 1),
			portrait = Players.LocalPlayer.UserId,
			Parent = rankSeal,
		})
	end
	local function coinsText(value: number): string
		return string.format("%d Reál", math.floor(value + 0.5))
	end
	if lastCoins and lastCoins ~= profile.coins then
		Motion.countUp(coinsLabel, lastCoins, profile.coins, 0.6, coinsText)
	else
		coinsLabel.Text = coinsText(profile.coins)
	end
	lastCoins = profile.coins
	if setXp and xpLabel then
		if profile.nextRankXp then
			local span = math.max(1, profile.nextRankXp - profile.rankXp)
			setXp((profile.xp - profile.rankXp) / span, true)
			xpLabel.Text = string.format("%d / %d XP   Next: %s", profile.xp, profile.nextRankXp, profile.nextRankName)
		else
			setXp(1, true)
			xpLabel.Text = string.format("%d XP   Max rank", profile.xp)
		end
	end
	saveWarning.Visible = profile.persistent == false
end

local function onReady()
	local lobby = ClientState.lobby
	ReadyRemote:FireServer(not (lobby and lobby.ready))
end

local function buildReady(ready: boolean)
	if readyButton then
		readyButton:Destroy()
	end
	readyButton = Kit.button({
		text = if ready then "Cancel ready" else "Ready",
		icon = if ready then "cross" else "play",
		variant = if ready then "secondary" else "primary",
		size = "l",
		Size = UDim2.fromOffset(
			if Kit.Layout.isPhone() then 260 else 320,
			if Kit.Layout.isPhone() then PHONE_TOUCH else 60
		),
		Parent = readyHolder,
	}, onReady)
end

-- A case is running that can be watched (not when it is closing).
local function caseRunning(): boolean
	local state = ClientState.public
	return state.active == true and state.phase ~= "Reveal" and state.phase ~= "Outro"
end

-- The lobby's entrance, once the intro's black has gone: the title cards fall in, in line, and everything
-- else glitches in over about 1.5 s, a little apart.
function LobbyPanel.playEntrance()
	introHidden = false
	applyVisibility()
	if not menu.Visible then
		return
	end
	if wordmark then
		wordmark:play()
	end
	local order: { { any } } = {
		{ quoteGroup, quoteGlitch },
		{ readyHolder, readyGlitch },
		{ statusGroup, statusGlitch },
	}
	for _, row in ipairs(menuRows) do
		table.insert(order, { row.wrap, row.glitch })
	end
	table.insert(order, { profileGroup, profileGlitch })
	for index, item in ipairs(order) do
		local group, glitch = item[1], item[2]
		-- Hidden until its turn; if glitching is off (reduced motion) it simply appears then.
		group.GroupTransparency = 1
		task.delay(0.35 + (index - 1) * 0.07, function()
			group.GroupTransparency = 0
			glitch:enter(true)
		end)
	end
end

-- Coming back from a case (or from watching one): the lobby waits until the results are closed, then comes in through
-- the loading screen (UI/LobbyIntro).
local function returnToLobby()
	if returning then
		return
	end
	returning = true
	introHidden = true
	LobbyChrome.setHidden(false)
	applyVisibility()
	task.spawn(function()
		while Router.isBlocking() do
			task.wait(0.2)
		end
		returning = false
		if lobbyView() then
			LobbyIntro.comeBack(MapPreloader.lobby, LobbyPanel.playEntrance)
		else
			introHidden = false
			applyVisibility()
		end
	end)
end

local function updateLobby()
	local lobby = ClientState.lobby
	local visible = lobbyView()
	-- The VHS look belongs to the lobby: in a case (or watching one) nothing glitches.
	Glitch.setEnabled(visible)
	if visible and lastVisible == false then
		returnToLobby()
	end
	if not visible then
		-- Pulled into a case (or watching one): the UI is never left hidden.
		LobbyChrome.setHidden(false)
	end
	lastVisible = visible
	-- "Spectate" comes and goes with the case.
	local running = caseRunning()
	if running ~= lastRunning then
		lastRunning = running
		buildContents(Kit.Layout.isPhone())
	end
	applyVisibility()
	if not lobby then
		statusLabel.Text = "Connecting"
		return
	end
	local status
	if lobby.searching then
		status = "Finding players"
	elseif lobby.countdown then
		status = string.format("Starting in %d", lobby.countdown)
	elseif lobby.matchRunning then
		status = "Match in progress. Ready up for the next one."
	else
		status = string.format("%d/%d ready   Next: %s", lobby.readyCount, lobby.needed, tostring(lobby.nextMap or "?"))
	end
	statusLabel.Text = status
	statusLabel.TextColor3 = if lobby.countdown then C.white else C.dim
	local ready = lobby.ready == true
	if ready ~= lastReady then
		lastReady = ready
		buildReady(ready)
	end
end

-- The menu: one row per entry, every other one pushed right (the zigzag). Each entry sits in a floating
-- frame, inside a wrapper the glitch blinks.
function buildContents(phone: boolean)
	for _, row in ipairs(menuRows) do
		row.glitch:destroy()
	end
	table.clear(menuRows)
	contents:ClearAllChildren()
	-- On a phone's unfolded menu the entries are a grid that starts right of Roblox's thumbstick (a column of
	-- them ran down under it) and every one is a touch target tall (44 px on the screen, whatever the scale).
	local grid = phone and Device.touch() and menuOpen
	local rowHeight = if phone then PHONE_TOUCH else 54
	if grid then
		local scale = Kit.Base.scaleOf(contents)
		local stick = TouchControls.thumbstick()
		local indent = 0
		if stick then
			indent = math.max(0, math.ceil((stick.Max.X + TouchSafe.GAP - contents.AbsolutePosition.X) / scale))
		end
		local pad = Instance.new("UIPadding")
		pad.PaddingLeft = UDim.new(0, indent)
		pad.Parent = contents
		contents.Size = UDim2.new(0, indent + 3 * GRID_CELL + 2 * GRID_GAP, 0, 0)
		local layoutGrid = Kit.grid(contents, UDim2.fromOffset(GRID_CELL, rowHeight), GRID_GAP)
		layoutGrid.SortOrder = Enum.SortOrder.LayoutOrder
	else
		contents.Size = UDim2.new(1, 0, 0, 0)
		Kit.list(contents, 0)
	end
	local shown = 0
	local running = caseRunning()
	-- On a touch screen the entries show only while the menu is unfolded (the thumbstick lives under them).
	local folding = Device.touch()
	toggleHolder:ClearAllChildren()
	toggleHolder.Visible = folding
	-- (a little taller than a row: it is the one thing a thumb has to find)
	toggleHolder.Size = UDim2.new(1, 0, 0, if phone then PHONE_TOUCH else 60)
	if folding then
		Kit.entry({
			text = if menuOpen then "Close" else "Menu",
			size = if phone then 30 else 42,
			seed = 0,
			Size = UDim2.new(0, if phone then 240 else 300, 1, 0),
			Parent = toggleHolder,
		}, function()
			menuOpen = not menuOpen
			task.defer(buildContents, Kit.Layout.isPhone())
		end)
		if not menuOpen then
			return
		end
	end
	for _, item in ipairs(MENU) do
		if (item.vip and not DirectorPanel.state.vip) or (item.running and not running) then
			continue
		end
		shown += 1
		local indent = if shown % 2 == 0 and not grid then (if phone then ZIGZAG.phone else ZIGZAG.pc) else 0
		local row = Kit.frame({
			Name = item.text,
			Size = UDim2.new(1, 0, 0, rowHeight),
			LayoutOrder = shown,
			Parent = contents,
		})
		local drift = Kit.frame({
			Name = "Float",
			Position = UDim2.fromOffset(indent, 0),
			Size = UDim2.new(1, -indent, 1, 0),
			Parent = row,
		})
		local wrap = wrapper({
			Name = "Wrap",
			Size = if grid then UDim2.fromScale(1, 1) else UDim2.new(0, if phone then 240 else 300, 1, 0),
			Parent = drift,
		})
		Kit.entry({
			text = item.text,
			size = if grid then 26 elseif phone then 30 else 42,
			seed = shown,
			Size = UDim2.fromScale(1, 1),
			Parent = wrap,
		}, function()
			if folding then
				menuOpen = false
				task.defer(buildContents, Kit.Layout.isPhone())
			end
			if item.action == "hide" then
				Router.closeAll()
				LobbyChrome.setHidden(true)
			elseif item.action == "spectate" then
				-- A Specter waiting here goes back in as a ghost; anyone else starts watching.
				if ClientState.isAway() then
					Net.event("Ghost"):FireServer({ action = "rejoin" })
				else
					WatchRemote:FireServer({ action = "watch" })
				end
			elseif item.screen then
				Router.toggle(item.screen)
			end
		end)
		table.insert(menuRows, { wrap = wrap, glitch = Glitch.attach(wrap, { loop = false, enter = false }) })
		float(drift, 2, 2.6 + (shown % 3) * 0.45, shown * 0.55)
	end
end

-- The quote: the lead words, "Diavolo" in red Aktura (in its own glitching wrapper) and the rest, set on
-- one baseline. The whole line floats very gently; only "Diavolo" glitches.
local function buildQuote(phone: boolean)
	if diavoloGlitch then
		diavoloGlitch:destroy()
		diavoloGlitch = nil
	end
	Kit.clear(quoteFloat)
	local tagline = Terms.TAGLINE
	local at = string.find(tagline, DIAVOLO, 1, true)
	local leadText = if at then string.gsub(string.sub(tagline, 1, at - 1), "%s+$", "") else tagline
	local tailText = if at then string.gsub(string.sub(tagline, at + #DIAVOLO), "^%s+", "") else ""
	local size = if phone then 16 else 22
	local wordSize = if phone then 22 else 30
	local lead =
		Kit.text({ face = "Semi", text = leadText, size = size, atlas = true, color = C.bone, Parent = quoteFloat })
	local word: any = nil
	local wordHolder: CanvasGroup? = nil
	if at then
		local holder = Kit.Base.make("CanvasGroup", {
			Name = "Diavolo",
			BackgroundTransparency = 1,
			Parent = quoteFloat,
		}) :: CanvasGroup
		word = Kit.text({ face = "Title", text = DIAVOLO, size = wordSize, color = C.danger, Parent = holder })
		wordHolder = holder
	end
	local tail =
		Kit.text({ face = "Semi", text = tailText, size = size, atlas = true, color = C.bone, Parent = quoteFloat })
	local semi = Kit.GlyphText.face("Semi")
	local title = Kit.GlyphText.face("Title")
	local function place()
		local gap = size * 0.3
		local semiAscent = semi.ascent * size / semi.em
		local titleAscent = if word then title.ascent * wordSize / title.em else 0
		local baseline = math.max(semiAscent, titleAscent)
		local x = 0
		lead.frame.Position = UDim2.fromOffset(x, baseline - semiAscent)
		x += lead.width
		local height = baseline - semiAscent + lead.height
		if word and wordHolder then
			x += gap
			wordHolder.Size = UDim2.fromOffset(math.ceil(word.width), math.ceil(word.height))
			wordHolder.Position = UDim2.fromOffset(x, baseline - titleAscent)
			x += word.width
			height = math.max(height, baseline - titleAscent + word.height)
		end
		if tailText ~= "" then
			x += gap
		end
		tail.frame.Position = UDim2.fromOffset(x, baseline - semiAscent)
		x += tail.width
		-- Room above and below for the float.
		quoteGroup.Size = UDim2.fromOffset(math.ceil(x), math.ceil(height) + 8)
	end
	lead.Changed:Connect(place)
	tail.Changed:Connect(place)
	if word then
		word.Changed:Connect(place)
	end
	place()
	if wordHolder then
		diavoloGlitch = Glitch.attach(wordHolder, { loop = true, enter = false, band = false })
	end
end

local function buildTitle()
	-- The title block sits in the full-screen layer so it can rise level with Roblox's own buttons.
	titleBlock = Kit.frame({
		Name = "LobbyTitle",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, TITLE_TOP),
		Size = UDim2.fromOffset(0, 0),
		AutomaticSize = Enum.AutomaticSize.XY,
		ZIndex = 10,
		Visible = false,
		Parent = Screens.world,
	})
	-- (the title and its quote keep their own lettering and stand still: the owner, 2026-11-01)
	titleBlock:SetAttribute("NoBoil", true)
	Kit.list(titleBlock, T.space.xs, false, Enum.HorizontalAlignment.Center)
	-- The ransom letters are built into this by layout() (they are cut at a size per device).
	wordmarkHolder = Kit.Base.make("CanvasGroup", {
		Name = "Wordmark",
		BackgroundTransparency = 1,
		LayoutOrder = 1,
		Parent = titleBlock,
	}) :: CanvasGroup
	slot(wordmarkHolder, 1, titleBlock)
	Glitch.attach(wordmarkHolder, { loop = true, enter = false })
	quoteGroup = Kit.Base.make("CanvasGroup", {
		Name = "Quote",
		BackgroundTransparency = 1,
		LayoutOrder = 2,
		Parent = titleBlock,
	}) :: CanvasGroup
	slot(quoteGroup, 2, titleBlock)
	quoteFloat = Kit.frame({ Name = "Float", Position = UDim2.fromOffset(0, 4), Parent = quoteGroup })
	-- The rest of the quote never glitches; this handle only plays its entrance.
	quoteGlitch = Glitch.attach(quoteGroup, { loop = false, enter = false })
	float(quoteFloat, 2, 2.4, 0)
end

local function buildMenu()
	menu = Kit.frame({
		Name = "LobbyMenu",
		Size = UDim2.fromOffset(460, 0),
		AutomaticSize = Enum.AutomaticSize.Y,
		Visible = false,
		Parent = Screens.hud,
	})
	Kit.list(menu, T.space.s)
	readyHolder = wrapper({ Name = "Ready", Size = UDim2.new(1, 0, 0, 60), LayoutOrder = 1, Parent = menu })
	slot(readyHolder, 1, menu)
	readyGlitch = Glitch.attach(readyHolder, { loop = false, enter = false })
	-- (right under READY, above the thumbstick's part of the screen)
	toggleHolder = Kit.frame({ Name = "MenuToggle", Size = UDim2.new(1, 0, 0, 37), LayoutOrder = 2, Parent = menu })
	-- The status line and the rule under it glitch in together.
	statusGroup = wrapper({ Name = "Status", Size = UDim2.new(1, 0, 0, 34), LayoutOrder = 3, Parent = menu })
	slot(statusGroup, 3, menu)
	statusLabel = Kit.label({
		font = "label",
		size = "small",
		color = C.dim,
		TextWrapped = false,
		AutomaticSize = Enum.AutomaticSize.None,
		Size = UDim2.new(1, 0, 0, 22),
		Parent = statusGroup,
	})
	Kit.rule({
		color = C.white,
		transparency = 0.5,
		thickness = 2,
		Position = UDim2.new(0, 0, 1, -4),
		Parent = statusGroup,
	})
	statusGlitch = Glitch.attach(statusGroup, { loop = false, enter = false })
	contents = Kit.frame({
		Name = "Contents",
		Size = UDim2.new(1, 0, 0, 0),
		AutomaticSize = Enum.AutomaticSize.Y,
		LayoutOrder = 4,
		Parent = menu,
	})
	DirectorPanel.Changed:Connect(function()
		buildContents(Kit.Layout.isPhone())
	end)
end

local function buildProfile()
	-- The card hangs by its bottom right corner from a point the layout places (see placeProfile): the glitch
	-- shakes the card, never the point.
	profileAnchor = Kit.frame({ Name = "ProfileAnchor", Size = UDim2.fromOffset(0, 0), Parent = Screens.hud })
	-- The card sits in a CanvasGroup so it can glitch in with the rest.
	profileGroup = Kit.Base.make("CanvasGroup", {
		Name = "ProfileGroup",
		BackgroundTransparency = 1,
		AnchorPoint = Vector2.new(1, 1),
		Size = UDim2.fromOffset(T.notice.width, 0),
		AutomaticSize = Enum.AutomaticSize.Y,
		Visible = false,
		Parent = profileAnchor,
	}) :: CanvasGroup
	profileGlitch = Glitch.attach(profileGroup, { loop = false, enter = false })
	local page, content = Kit.page({
		Name = "ProfileCard",
		tone = "raised",
		-- (no panel: your name and numbers float over the world, concept A)
		alpha = 1,
		padding = T.notice.padding,
		autoHeight = true,
		Size = UDim2.new(1, 0, 0, 0),
		Parent = profileGroup,
	})
	profilePage = page
	profileContent = content
	Kit.list(content, T.space.xs)
end

-- What the card holds, built again for the device. A desktop or a tablet gets all of it: rank seal, name,
-- rank, XP bar, coins and the two buttons. A phone gets a short one (portrait, name and coins, then the
-- buttons): it has to fit above the jump button and still leave room over it for the pop-ups. The rank and
-- the XP are in the Profile window.
local function buildCard(phone: boolean)
	for _, glitch in ipairs(linkGlitches) do
		glitch:destroy()
	end
	table.clear(linkGlitches)
	Kit.clear(profileContent)
	sealSize = if phone then 44 else 64
	local beside = if phone then 54 else 78
	local top = Kit.frame({
		Name = "Top",
		Size = UDim2.new(1, 0, 0, if phone then 44 else 68),
		LayoutOrder = 1,
		Parent = profileContent,
	})
	rankSeal = Kit.frame({ Name = "RankSeal", Size = UDim2.fromOffset(sealSize, sealSize), Parent = top })
	-- Your name in the serif (names are Melodrama), the rank under it in mono.
	Kit.text({
		face = "Head",
		text = Players.LocalPlayer.DisplayName,
		size = if phone then 30 else 36,
		color = C.bone,
		maxWidth = T.notice.width - beside - 2 * T.notice.padding,
		Position = UDim2.fromOffset(beside, if phone then -4 else -2),
		Parent = top,
	})
	local coinsRow: Frame
	if phone then
		rankText, setXp, xpLabel = nil, nil, nil
		coinsRow = Kit.frame({
			Name = "Coins",
			Position = UDim2.fromOffset(beside, 22),
			Size = UDim2.new(1, -beside, 0, 22),
			Parent = top,
		})
	else
		local rankLabel = Kit.label({
			Text = "",
			font = "monoBold",
			size = "small",
			color = C.bone,
			TextWrapped = false,
			AutomaticSize = Enum.AutomaticSize.XY,
			Size = UDim2.fromOffset(0, 0),
			Position = UDim2.fromOffset(beside, 44),
			Parent = top,
		})
		rankLabel.TextStrokeColor3 = C.g0
		rankLabel.TextStrokeTransparency = 0.5
		rankText = {
			set = function(_, text: string)
				rankLabel.Text = string.upper(text)
			end,
		}
		local _bar
		_bar, setXp = Kit.meter({ height = 5, LayoutOrder = 2, Parent = profileContent })
		xpLabel = Kit.label({ font = "mono", size = "small", color = C.dim, LayoutOrder = 3, Parent = profileContent })
		coinsRow =
			Kit.frame({ Name = "Coins", Size = UDim2.new(1, 0, 0, 28), LayoutOrder = 4, Parent = profileContent })
	end
	Kit.list(coinsRow, T.space.s, true)
	Kit.icon({ name = "real", size = if phone then 18 else 22, color = C.bone, LayoutOrder = 1, Parent = coinsRow })
	coinsLabel = Kit.label({
		font = "monoBold",
		size = "body",
		color = C.bone,
		TextWrapped = false,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		LayoutOrder = 2,
		Parent = coinsRow,
	})
	saveWarning = Kit.label({
		Text = "Progress isn't saving.",
		size = "micro",
		color = C.red,
		Visible = false,
		LayoutOrder = 5,
		Parent = profileContent,
	})
	-- Your profile and the leaderboards open from the card, side by side (so the card stays short). Each
	-- sits in a wrapper that blips like the rest of the lobby.
	local links = Kit.frame({
		Name = "Links",
		Size = UDim2.new(1, 0, 0, math.max(48, T.touch)),
		LayoutOrder = 6,
		Parent = profileContent,
	})
	local linksLayout = Kit.list(links, T.space.s, true)
	linksLayout.VerticalAlignment = Enum.VerticalAlignment.Bottom
	for index, item in ipairs({ { "Profile", "profile" }, { "Leaderboards", "leaderboards" } }) do
		local wrap = wrapper({
			Name = item[1],
			Size = UDim2.new(0.5, -T.space.xs, 0, math.max(40, T.touch)),
			LayoutOrder = index,
			Parent = links,
		})
		Kit.button({
			text = item[1],
			variant = "secondary",
			size = "s",
			Size = UDim2.fromScale(1, 1),
			Parent = wrap,
		}, function()
			Router.toggle(item[2])
		end)
		linkGlitches[index] = Glitch.attach(wrap, { loop = false, enter = false })
	end
	-- (no panel behind it: every line gets a dark edge so it reads over the bright lobby)
	for _, item in ipairs(profileContent:GetDescendants()) do
		if item:IsA("TextLabel") and not item:FindFirstAncestorWhichIsA("TextButton") then
			item.TextStrokeColor3 = C.g0
			item.TextStrokeTransparency = 0.5
		end
	end
	lastRank = ""
	lastCoins = nil
	updateProfile()
end

-- The card sits at the bottom right on every device (the top right is where pop-ups like the daily streak
-- go). On a touch screen Roblox's jump button is there too, under the HUD, and a card left on it takes the
-- jump tap: there the card ends just above the button, wherever the button really is on this screen.
local function placeProfile()
	if not profileAnchor or not hudProbe then
		return
	end
	local jump = TouchControls.jump()
	if not jump then
		-- (the same right edge as every notice above it: the zone's own margin, no more)
		Kit.Layout.place(profileAnchor, "bottomRight", Vector2.new(0, -T.space.l))
		return
	end
	-- From screen pixels to the HUD layer's own: it starts at the probe and is scaled for the device.
	local floor = (TouchSafe.floorAbove(jump) - hudProbe.AbsolutePosition.Y) / Kit.Base.scaleOf(profileAnchor)
	profileAnchor.AnchorPoint = Vector2.new(1, 1)
	profileAnchor.Position = UDim2.new(1, -T.space.l, 0, math.floor(floor))
end

local function layout(class: string)
	local phone = class == "phone"
	-- The ransom letters are cut at a size, so the title is built again for the device. Its wrapper takes
	-- the letters' size (a fixed size, so the glitch's ghosts never make it grow).
	Kit.clear(wordmarkHolder)
	-- On a phone the title stays small enough to clear Roblox's buttons at the top left.
	local size = if phone then 26 else 58
	-- The letters fall in from above and start larger, so the wrapper (which clips) leaves room around them;
	-- the block is raised by the same amount so the letters still come to rest at the top of the screen.
	local padTop, padSide = math.ceil(size * 1.1), math.ceil(size * 0.7)
	wordmark = Kit.ransom({
		text = Terms.GAME,
		size = size,
		Position = UDim2.fromOffset(padSide, padTop),
		Parent = wordmarkHolder,
	})
	titleBlock.Position = UDim2.new(0.5, 0, 0, TITLE_TOP - padTop)
	local letters = wordmark.frame
	local function fit()
		local width = letters.AbsoluteSize.X / Kit.Base.scaleOf(letters)
		wordmarkHolder.Size = UDim2.fromOffset(math.ceil(width) + 2 * padSide, math.ceil(wordmark.height) + padTop + 6)
	end
	letters:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
	if titleBlock.Visible then
		wordmark:play()
	end
	buildQuote(phone)
	columnShare = if phone then COLUMN_TOP.phone else COLUMN_TOP.pc
	placeColumn()
	menu.Size = UDim2.fromOffset(if phone then 300 else 460, 0)
	readyHolder.Size = UDim2.new(1, 0, 0, if phone then PHONE_TOUCH else 60)
	profileGroup.Size = UDim2.fromOffset(if phone then T.notice.phoneWidth else T.notice.width, 0)
	buildCard(phone)
	placeProfile()
	buildContents(phone)
	lastReady = nil
	updateLobby()
end

function LobbyPanel.init()
	screenProbe = Kit.frame({ Name = "LobbyScreenProbe", Parent = Screens.world })
	-- While the UI is hidden, this eye under Roblox's buttons brings it back.
	local eye = Kit.iconButton(
		{ Name = "ShowUI", icon = "eye", size = 44, color = C.white, Parent = Screens.hud },
		function()
			LobbyChrome.setHidden(false)
		end
	)
	Kit.Layout.place(eye, "topLeft")
	eye.Visible = false
	eyeButton = eye
	LobbyChrome.Changed:Connect(function()
		applyVisibility()
	end)
	TrialObjective.Changed:Connect(function()
		if menu and profileGroup and titleBlock then
			applyVisibility()
		end
	end)
	Screens.hud:GetAttributeChangedSignal("Cinematic"):Connect(function()
		if titleBlock and menu and profileGroup then
			applyVisibility()
		end
	end)
	hudProbe = Kit.frame({ Name = "LobbyHudProbe", Size = UDim2.fromOffset(0, 0), Parent = Screens.hud })
	buildTitle()
	buildMenu()
	buildProfile()
	ClientState.ProfileChanged:Connect(updateProfile)
	ClientState.LobbyChanged:Connect(updateLobby)
	ClientState.PublicChanged:Connect(updateLobby)
	ClientState.WatchChanged:Connect(updateLobby)
	Kit.Layout.watch(layout)
	screenProbe:GetPropertyChangedSignal("AbsoluteSize"):Connect(placeColumn)
	hudProbe:GetPropertyChangedSignal("AbsolutePosition"):Connect(placeColumn)
	hudProbe:GetPropertyChangedSignal("AbsolutePosition"):Connect(placeProfile)
	TouchControls.Changed:Connect(placeProfile)
	-- With a window open, the lobby behind it stops blipping and the scan band stays off it.
	Router.Changed:Connect(function()
		Glitch.setQuiet(Router.anyOpen("modal"))
	end)
	placeColumn()
	updateProfile()
	updateLobby()
end

-- Your card at the bottom right (pop-ups such as the daily streak sit just above it).
function LobbyPanel.profileCard(): GuiObject
	return profilePage
end

-- The READY button, for gamepad selection.
function LobbyPanel.readyButton(): TextButton
	return readyButton
end

return LobbyPanel
