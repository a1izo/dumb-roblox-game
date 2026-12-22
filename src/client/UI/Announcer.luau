-- Big announcements across the upper middle of the screen (rounds, deaths, votes): the title
-- slams in as Aktura lettering on a bar (red for danger, black otherwise; a title holding a player's name is in the
-- handwriting instead), and the subtitle is cut in beneath it, always clear of the bar. In a case the slam sits under the HUD's phase banner, so the phase,
-- clock and place stay readable. While a full-screen overlay is up (the briefing, the results, your own
-- elimination) the queue waits, and anything older than a few seconds is dropped instead of
-- shown late.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Net = require(Shared:WaitForChild("Net"))

local Kit = require(script.Parent.Kit)
local Glitch = require(script.Parent.Core.Glitch)
local Hud = require(script.Parent.Hud)
local Motion = require(script.Parent.Core.Motion)
local Router = require(script.Parent.Core.Router)
local UiSound = require(script.Parent.Core.UiSound)
local Screens = require(script.Parent.Screens)

local C = Kit.color
local T = Kit.Tokens

local Announcer = {}

local MAX_AGE = 6
local MAX_AGE_SCENE = 16 -- (one that waited for a cutscene to end: a death's or a vote's, never the ending's)

-- tone -> bar colour, lettering colour
local TONES = {
	neutral = { C.g0, C.white },
	danger = { C.danger, C.white },
	kira = { C.danger, C.white },
	team = { C.g0, C.white },
}

local queue = {}
local running = false
local group: CanvasGroup
local titleHolder: Frame
local subtitleText: any
local glitch: any
local probe: Frame

local function run()
	running = true
	while #queue > 0 do
		local oldest = MAX_AGE
		while Router.isBlocking() or Screens.hud:GetAttribute("Cinematic") == true do
			if Screens.hud:GetAttribute("Cinematic") == true then
				oldest = MAX_AGE_SCENE
			end
			task.wait(0.2)
		end
		local item = table.remove(queue, 1)
		if os.clock() - item.at <= oldest then
			local tone = TONES[item.tone] or TONES.neutral
			Kit.clear(titleHolder)
			-- Under the HUD's phase banner when it is up (12 px below it), else in the upper middle.
			local hudBottom = Hud.bannerBottom()
			local scale = Kit.Base.scaleOf(group)
			group.Position = if hudBottom
				then UDim2.new(0.5, 0, 0, math.floor((hudBottom - probe.AbsolutePosition.Y) / scale) + 12)
				else UDim2.fromScale(0.5, 0.18)
			-- A title with a player's name is in the handwriting, as the username is written, and shrinks until the
			-- whole line fits the screen (a username is up to 20 characters; a letter is about 0.56 of the size wide).
			local size = if Kit.Layout.isPhone() then T.size.display else 72
			if item.hand then
				local room = group.AbsoluteSize.X / scale - 80
				size = math.clamp(math.floor(room / (#item.title * 0.56 + 1.4)), 28, size)
			end
			local bannerFrame = Kit.banner({
				text = if item.hand then item.title else Kit.mixedCase(item.title),
				face = if item.hand then "Semi" else "Title",
				underline = false,
				size = size,
				tone = tone[1],
				ink = tone[2],
				AnchorPoint = Vector2.new(0.5, 0),
				Position = UDim2.fromScale(0.5, 0),
				Rotation = -2,
				Parent = titleHolder,
			})
			bannerFrame.Rotation = -2
			-- The subtitle sits under the bar, whatever height the bar comes out at.
			local function placeSubtitle()
				subtitleText.frame.Position = UDim2.new(0.5, 0, 0, bannerFrame.Size.Y.Offset + 14)
			end
			bannerFrame:GetPropertyChangedSignal("Size"):Connect(placeSubtitle)
			placeSubtitle()
			subtitleText:set(item.subtitle or "")
			group.GroupTransparency = 0
			group.Visible = true
			glitch:enter()
			UiSound.play("slam")
			-- The slam: in from a little larger, settling hard.
			local scale = Instance.new("UIScale")
			scale.Scale = if Motion.isReduced() then 1 else 1.25
			scale.Parent = bannerFrame
			Motion.tween(scale, { Scale = 1 }, 0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
			subtitleText:write(0.6)
			task.wait(if #queue > 0 then 2.2 else 3.2)
			local tween = Motion.fade(group, false, 0.3)
			if tween then
				tween.Completed:Wait()
			end
			group.Visible = false
		end
	end
	running = false
end

-- True while an announcement is on screen (the guide's tips wait for it to pass).
function Announcer.isShowing(): boolean
	return group ~= nil and group.Visible
end

function Announcer.show(titleText: string, subtitle: string?, tone: string?, hand: boolean?)
	table.insert(queue, { title = titleText, subtitle = subtitle, tone = tone, hand = hand == true, at = os.clock() })
	if #queue > 4 then
		table.remove(queue, 1)
	end
	if not running then
		task.spawn(run)
	end
end

function Announcer.init()
	group = Instance.new("CanvasGroup")
	group.Name = "Announcement"
	group.AnchorPoint = Vector2.new(0.5, 0)
	group.Position = UDim2.fromScale(0.5, 0.18)
	group.Size = UDim2.new(1, 0, 0, 220)
	group.BackgroundTransparency = 1
	group.BorderSizePixel = 0
	group.Visible = false
	titleHolder = Kit.frame({ Name = "Title", Size = UDim2.new(1, 0, 0, 140), Parent = group })
	subtitleText = Kit.text({
		face = "Semi",
		text = "",
		size = 28,
		color = C.bone,
		align = "center",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 118),
		Parent = group,
	})
	group.Parent = Screens.overlay
	probe = Kit.frame({ Name = "AnnouncerProbe", Size = UDim2.fromOffset(0, 0), Parent = Screens.overlay })
	glitch = Glitch.attach(group, { loop = false, enter = false })
	-- (never across a cutscene: the one on screen goes, and the next waits or grows too old)
	Screens.hud:GetAttributeChangedSignal("Cinematic"):Connect(function()
		if Screens.hud:GetAttribute("Cinematic") == true then
			group.Visible = false
		end
	end)
	Net.event("Announce").OnClientEvent:Connect(function(payload)
		if type(payload) == "table" and type(payload.title) == "string" then
			Announcer.show(payload.title, payload.subtitle, payload.tone, payload.hand == true)
		end
	end)
end

return Announcer
