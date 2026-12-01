-- The emote wheel (Q, anywhere; quick chat's phrases are gone since typed proximity chat came back, 2026-10-31).
-- The emotes are the wheel (UI/Wheel: the four
-- slots of Shared/EmoteWheel (twelve with More Emotes) round a ring, pointed at with the mouse, a stick or a finger, played with a click, a
-- tap, A, letting go of Q, or the slot's key, 1 to 4 and on); the rest wait on the inventory's Emotes page until put on it. An
-- emote that cannot be played where you are (one made for the lobby only, in a case) is locked, with the reason.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Bindings = require(Shared:WaitForChild("Bindings"))
local EmoteWheel = require(Shared:WaitForChild("EmoteWheel"))
local QuickChat = require(Shared:WaitForChild("QuickChat"))

local EmoteController = require(script.Parent.Parent.Controllers.EmoteController)
local Actions = require(script.Parent.Parent.Input.Actions)
local ClientState = require(script.Parent.Parent.ClientState)
local Device = require(script.Parent.Core.Device)
local Kit = require(script.Parent.Kit)
local Router = require(script.Parent.Core.Router)
local Screens = require(script.Parent.Screens)
local Wheel = require(script.Parent.Wheel)

local T = Kit.Tokens

local QuickChatPanel = {}

-- Layout (design px).
local WIDTH = 470
local PAD = T.space.l
-- (the wheel's height depends on how many slots the player has: Wheel.heightFor)
local function wheelHeight(): number
	local profile = ClientState.profile
	return Wheel.heightFor(EmoteWheel.count(profile and profile.passes))
end
local function pageHeight(): number
	return PAD * 2 + wheelHeight()
end
-- How far up from the bottom of the screen the wheel stands: clear of the action bar on a computer; low on a touch
-- screen, where the height is short (a phone's wheel ran off the top of the screen, 2026-11-13).
local BOTTOM = 150 -- (was 96: the wheel sat low on a desktop screen, the user's word 2026-11-19)
local BOTTOM_TOUCH = T.space.l
-- The slot a key plays: the wheel's slot keys (1 to 4, 5 to 12 with More Emotes, unless the player set their own,
-- Shared/Bindings).
local function slotFor(key: Enum.KeyCode): number?
	local profile = ClientState.profile
	local saved = profile and profile.keybinds or nil
	for index = 1, EmoteWheel.count(profile and profile.passes) do
		if table.find(Bindings.keys("slot" .. index, "keyboard", saved), key.Name) then
			return index
		end
	end
	return nil
end

local panel: Frame
local sizeLimit: UISizeConstraint?
local emotesPage: Frame
local wheelHolder: Frame
local wheelScale: UIScale
local tab = "emotes"
local keyConnection: RBXScriptConnection? = nil

function QuickChatPanel.toggle()
	Router.toggle("quickChat")
end

function QuickChatPanel.close()
	Router.close("quickChat", "user")
end

-- The wheel asks to play an emote: it goes to the server, and the page closes.
local function play(emote: QuickChat.Emote)
	EmoteController.play(emote.id)
	QuickChatPanel.close()
end

-- The wheel stands on its own over the world: no panel behind it (the old grey box).
local function backing()
	local surface = panel and panel:FindFirstChild("Surface")
	if surface and surface:IsA("GuiObject") then
		surface.Visible = tab ~= "emotes"
	end
end

-- Lays the page out for the wheel.
local function arrange()
	local bottom = if Device.touch() then BOTTOM_TOUCH else BOTTOM
	panel.Position = UDim2.new(0.5, 0, 1, -bottom)
	local wheelHigh = wheelHeight()
	panel.Size = UDim2.new(0.9, 0, 0, pageHeight())
	wheelHolder.Size = UDim2.fromOffset(WIDTH, wheelHigh)
	if sizeLimit then
		sizeLimit.MaxSize = Vector2.new(WIDTH + PAD * 2, pageHeight())
	end
	emotesPage.Size = UDim2.fromScale(1, 1)
	emotesPage.Visible = true
	backing()
	-- A narrow or short screen shrinks the wheel to fit: across, and from the top of the screen down to its place.
	task.defer(function()
		local scale = Kit.Base.scaleOf(emotesPage)
		local width = emotesPage.AbsoluteSize.X / scale
		local fit = if width > 0 then math.min(1, width / WIDTH) else 1
		local screen = panel.Parent :: GuiBase2d
		local room = screen.AbsoluteSize.Y / Kit.Base.scaleOf(panel) - bottom - T.space.s - PAD * 2
		if room > 0 then
			fit = math.min(fit, room / wheelHigh)
		end
		wheelScale.Scale = fit
		local height = math.ceil(PAD * 2 + wheelHigh * fit)
		panel.Size = UDim2.new(0.9, 0, 0, height)
		if sizeLimit then
			sizeLimit.MaxSize = Vector2.new(WIDTH + PAD * 2, height)
		end
	end)
end

local function onKey(input: InputObject, processed: boolean)
	if processed or tab ~= "emotes" then
		return
	end
	local index = slotFor(input.KeyCode)
	if index then
		Wheel.playSlot(index)
	end
end

function QuickChatPanel.init()
	local page, content = Kit.page({
		Name = "QuickChat",
		tone = "raised",
		padding = PAD,
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -96),
		Size = UDim2.new(0.9, 0, 0, pageHeight()),
		Visible = false,
		-- (over the pop-ups in the same layer, such as the daily streak card)
		ZIndex = 5,
		Parent = Screens.panels,
	})
	panel = page
	sizeLimit = Kit.Base.maxSize(panel, Vector2.new(720, pageHeight()))

	-- Emotes: the wheel alone (no caption over it since 2026-11-05, the user's word).
	emotesPage = Kit.frame({ Name = "Emotes", Parent = content })
	wheelHolder = Kit.frame({
		Name = "WheelHolder",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 0),
		Size = UDim2.fromOffset(WIDTH, wheelHeight()),
		Parent = emotesPage,
	})
	wheelScale = Kit.Base.make("UIScale", { Parent = wheelHolder })
	Wheel.mount(wheelHolder, play)

	ClientState.ProfileChanged:Connect(function()
		Wheel.refresh()
		-- (a pass bought or lost changes how many slots there are, and so how tall the wheel stands)
		if panel.Visible and tab == "emotes" then
			arrange()
		end
	end)
	-- The page's view (one now: the emotes, on Q).
	local function view(id: string, page: string, allowed: (any) -> boolean)
		Router.register(id, {
			layer = "panel",
			window = panel,
			allowed = allowed,
			show = function()
				tab = page
				arrange()
				panel.Visible = true
				Wheel.shown(page == "emotes")
				if keyConnection then
					keyConnection:Disconnect()
					keyConnection = nil
				end
				if page == "emotes" then
					keyConnection = UserInputService.InputBegan:Connect(onKey)
				end
			end,
			hide = function()
				if tab ~= page then
					return
				end
				panel.Visible = false
				Wheel.shown(false)
				if keyConnection then
					keyConnection:Disconnect()
					keyConnection = nil
				end
			end,
			firstSelection = function()
				return Wheel.first()
			end,
		})
	end
	view("quickChat", "emotes", Actions.emotesAllowed)
end

return QuickChatPanel
