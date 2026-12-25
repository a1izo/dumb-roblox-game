-- The "what now?" list at the top left: one to three short lines for your role and
-- the current phase, struck through (in grey) as you do them. Built from your own state only
-- (Objectives module). Part of the guide: hidden when the player turns the guide off.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Objectives = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Objectives"))

local ClientState = require(script.Parent.Parent.ClientState)
local Hud = require(script.Parent.Hud)
local Kit = require(script.Parent.Kit)
local Keys = require(script.Parent.Parent.Input.Keys)
local Settings = require(script.Parent.Core.Settings)
local UiSound = require(script.Parent.Core.UiSound)

local C = Kit.color

local ObjectiveTracker = {}

local lastKey = ""
local open: { [string]: boolean } = {} -- the goals still to do at the last look

local function line(parent: Instance, entry, index: number)
	local row = Kit.frame({
		Name = "Objective" .. index,
		Size = UDim2.new(1, 0, 0, 0),
		AutomaticSize = Enum.AutomaticSize.Y,
		LayoutOrder = index,
		Parent = parent,
	})
	-- A square mark: hollow while to do, filled once done.
	local mark = Kit.Base.make("Frame", {
		Name = "Mark",
		BackgroundColor3 = if entry.done then C.g6 else C.g5,
		BackgroundTransparency = if entry.done then 0 else 1,
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(0, 5),
		Size = UDim2.fromOffset(10, 10),
		Parent = row,
	})
	if not entry.done then
		Kit.Base.stroke(mark, C.bone, 2, 0)
	end
	Kit.Boil.attach(mark, 1)
	local label = Kit.label({
		Text = if entry.done
			then "<s>" .. string.upper(Keys.resolve(entry.text)) .. "</s>"
			else string.upper(Keys.resolve(entry.text)),
		font = "mono",
		size = "body",
		color = if entry.done then C.faint else C.bone,
		Position = UDim2.fromOffset(20, 0),
		Size = UDim2.new(1, -20, 0, 0),
		Parent = row,
	})
	label.RichText = true
	-- (no box behind it: a dark edge keeps it readable over a bright room)
	label.TextStrokeColor3 = C.g0
	label.TextStrokeTransparency = 0.6
end

local function render()
	local container = Hud.objectives()
	local guideOn = Settings.get("hints") == true
	local lines = if ClientState.isParticipant() and guideOn
		then Objectives.lines(ClientState.role(), ClientState.phase(), ClientState.private, ClientState.isLiving())
		else {}
	local parts = {}
	for _, entry in ipairs(lines) do
		table.insert(parts, (if entry.done then "1" else "0") .. entry.text)
	end
	local key = table.concat(parts, "|")
	if key == lastKey then
		return
	end
	lastKey = key
	local still: { [string]: boolean } = {}
	for _, entry in ipairs(lines) do
		if not entry.done then
			still[entry.text] = true
		elseif open[entry.text] then
			UiSound.play("objectiveDone")
		end
	end
	open = still
	Kit.clear(container)
	for index, entry in ipairs(lines) do
		line(container, entry, index)
	end
end

function ObjectiveTracker.init()
	ClientState.PublicChanged:Connect(render)
	ClientState.PrivateChanged:Connect(render)
	Settings.Changed:Connect(function(key)
		if key == "hints" then
			render()
		end
	end)
	Kit.Layout.Changed:Connect(function()
		lastKey = ""
		render()
	end)
	render()
end

return ObjectiveTracker
