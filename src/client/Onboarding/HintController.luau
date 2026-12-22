-- The guide's one-time tips for new players, written on a slip under the objectives (under
-- the phase banner on phones). Each tip appears once per profile (the server remembers it in
-- tipsSeen). The X (or "Got it") on a tip closes that tip, and so does a key, G or D-Down, its keycap
-- on "Got it" (the pointer is locked under shift lock and in a case's free roam, so the buttons are
-- out of its reach there: the user's call of 2026-11-03); "Stop tips" turns the whole guide off
-- (tips and the objective list); Settings turns it back on, and "Show all tips again" there resets
-- which tips were seen.
--
-- The tips are the coach of a first case: until a profile has finished one, each tip stays twice as
-- long (it is read while learning everything else at once). What a tip says to press is named for the
-- input in the player's hands (Hints.resolve): a key, a gamepad button, or what to tap.
--
-- Triggers: first match as each role, first time in each phase, first sheet / note pass prompt, a
-- note offered, first death seen, being eliminated.

local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Bindings = require(Shared:WaitForChild("Bindings"))
local Hints = require(Shared:WaitForChild("Hints"))
local Net = require(Shared:WaitForChild("Net"))

local ClientState = require(script.Parent.Parent.ClientState)
local Keys = require(script.Parent.Parent.Input.Keys)
local UI = script.Parent.Parent.UI
local Announcer = require(UI.Announcer)
local Hud = require(UI.Hud)
local Kit = require(UI.Kit)
local Motion = require(UI.Core.Motion)
local Router = require(UI.Core.Router)
local Screens = require(UI.Screens)
local Settings = require(UI.Core.Settings)
local Toasts = require(UI.Toasts)

local LocalPlayer = Players.LocalPlayer

local HintController = {}

local SHOW_TIME = 14
local FIRST_CASE_TIME = 28
local WIDTH = Kit.Tokens.notice.width

local queue: { string } = {}
local shownThisSession: { [string]: boolean } = {}
local running = false
local dismissed = false
local up = false -- a tip is on the screen

local card: CanvasGroup
local tip: any -- the guide's notice (Kit/Notice)

local function seen(id: string): boolean
	if shownThisSession[id] then
		return true
	end
	local profile = ClientState.profile
	return profile ~= nil and type(profile.tipsSeen) == "table" and profile.tipsSeen[id] == true
end

-- No case finished yet on this profile.
local function firstCase(): boolean
	local profile = ClientState.profile
	local stats = if profile then profile.stats else nil
	return type(stats) == "table" and (tonumber(stats.matches) or 0) == 0
end

-- A phase's tip is only worth showing in that phase (one still queued, or still up, when the phase is over goes).
local function stale(id: string): boolean
	local phase = string.match(id, "^phase_(.+)$")
	return phase ~= nil and phase ~= ClientState.phase()
end

-- The panel open on the left that a tip must sit beside rather than cover (the vote), or nil.
local function leftPanel(): GuiObject?
	local window = Router.windowOf("vote")
	return if window and window.Visible then window else nil
end

local function place(beside: GuiObject?)
	local position, anchor = Hud.tipPlacement(beside)
	card.AnchorPoint = anchor
	card.Position = position
end

-- "Got it" wears the key that closes the tip, as the player has it (none on touch: a tap does it).
local function showKey()
	local button = tip.buttons[1]
	local cap = if button then button:FindFirstChild("Keycap", true) else nil
	if cap and cap:IsA("GuiObject") then
		local text = Keys.text("closeTip")
		local label = cap:FindFirstChild("Key")
		if label and label:IsA("TextLabel") then
			label.Text = text
		end
		cap.Visible = text ~= ""
	end
end

-- Whether a key closes the tip (the player's own keys for it, else G and D-Down).
local function closes(key: Enum.KeyCode): boolean
	local saved = Keys.saved()
	for _, platform in ipairs(Bindings.PLATFORMS) do
		if table.find(Bindings.keyCodes("closeTip", platform, saved), key) then
			return true
		end
	end
	return false
end

-- Whether a cutscene is on (Cinema.letterbox): a tip never covers one.
local function inScene(): boolean
	return Screens.hud:GetAttribute("Cinematic") == true
end

local function run()
	running = true
	while #queue > 0 do
		-- Wait for full-screen overlays and for announcements to pass.
		while Router.isBlocking() or Announcer.isShowing() or inScene() do
			task.wait(0.3)
		end
		local id = table.remove(queue, 1)
		local hint = Hints.BY_ID[id]
		if hint and Settings.get("hints") and not stale(id) then
			Net.event("ProfileRequest"):FireServer({ action = "hint", id = id })
			tip:setTitle(hint.title)
			tip:setBody(Keys.resolve(hint.text))
			showKey()
			dismissed = false
			up = true
			local showTime = if firstCase() then FIRST_CASE_TIME else SHOW_TIME
			local beside = leftPanel()
			place(beside)
			Motion.fade(card, true, 0.25)
			Motion.slideIn(card, Vector2.new(0, -10), 0.3)
			local started = os.clock()
			while not dismissed and Settings.get("hints") and not stale(id) and os.clock() - started < showTime do
				task.wait(0.1)
				-- (a cutscene began under it: gone for as long as it plays, its time to read not used up)
				if inScene() then
					local from = os.clock()
					card.Visible = false
					while inScene() and not stale(id) do
						task.wait(0.1)
					end
					card.Visible = true
					started += os.clock() - from
				end
				-- (moved aside when the vote opens under it, and back when it closes)
				local now = leftPanel()
				if now ~= beside then
					beside = now
					place(beside)
				end
			end
			up = false
			local tween = Motion.fade(card, false, 0.3)
			if tween then
				tween.Completed:Wait()
			end
			card.Visible = false
			task.wait(0.4)
		end
	end
	running = false
end

-- Whether a tip is on the screen now (World/QualityNotice waits for it).
function HintController.isUp(): boolean
	return up
end

-- Queues a hint if this profile has not seen it yet.
function HintController.trigger(id: string)
	if seen(id) or not Settings.get("hints") or not Hints.BY_ID[id] then
		return
	end
	shownThisSession[id] = true
	table.insert(queue, id)
	if not running then
		task.spawn(run)
	end
end

local function buildCard()
	-- A guide notice (Kit/Notice): TIP and the X, the tip's title and text, then "Got it" and "Stop tips" (the
	-- whole guide off).
	local notice = Kit.notice({
		Name = "Hint",
		kind = "guide",
		eyebrow = "Tip",
		width = WIDTH,
		Visible = false,
		close = function()
			dismissed = true
		end,
		actions = {
			{
				text = "Got it",
				key = "G",
				onClick = function()
					dismissed = true
				end,
			},
			{
				-- No more tips and no objective list, until the guide is turned on again in Settings.
				text = "Stop tips",
				variant = "ghost",
				onClick = function()
					dismissed = true
					table.clear(queue)
					Settings.set("hints", false)
					Toasts.show("Guide off. Turn it back on in Settings.", "info")
				end,
			},
		},
		Parent = Screens.toast,
	})
	if notice.closeButton then
		notice.closeButton.Name = "CloseTip"
	end
	tip = notice
	card = notice.group
end

function HintController.init()
	buildCard()
	-- (the key that closes the tip; not while typing in the chat)
	UserInputService.InputBegan:Connect(function(input: InputObject, processed: boolean)
		if up and not processed and closes(input.KeyCode) then
			dismissed = true
		end
	end)
	-- (a pad picked up or a keyboard used again: the keycap follows the hands)
	UserInputService.LastInputTypeChanged:Connect(function()
		if up then
			showKey()
		end
	end)

	local lastPhase = ClientState.phase()
	ClientState.PhaseChanged:Connect(function(phase)
		local previous = lastPhase
		lastPhase = phase
		if not ClientState.isLiving() then
			return
		end
		if previous == "Briefing" and phase == "Investigation" then
			local role = ClientState.role()
			if role then
				HintController.trigger("role_" .. role)
			end
		end
		HintController.trigger("phase_" .. phase)
	end)
	Net.event("NoteOffer").OnClientEvent:Connect(function(payload)
		if type(payload) == "table" and payload.state == "offered" then
			HintController.trigger("offer")
		end
	end)
	Net.event("Elimination").OnClientEvent:Connect(function(payload)
		if type(payload) ~= "table" then
			return
		end
		if payload.userId == LocalPlayer.UserId then
			HintController.trigger("eliminated")
		elseif payload.kind == "dead" and ClientState.isParticipant() then
			HintController.trigger("death")
		end
	end)
	ProximityPromptService.PromptShown:Connect(function(prompt: ProximityPrompt)
		if prompt.Name == "LTake" and prompt.ObjectText == "Blank sheet" then
			HintController.trigger("sheet")
		elseif prompt.Name == "LPassNote" then
			HintController.trigger("pass")
		end
	end)
end

return HintController
