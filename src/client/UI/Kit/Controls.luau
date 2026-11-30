--!strict
-- Things you press, pick, drag and type into. Every control is at least Tokens.touch tall,
-- shows a white focus mark for gamepads, and can be disabled with Controls.setEnabled.
--
--   Controls.button({ text = "Play", variant = "primary", icon = "play", Parent = x }, onClick)
--   Controls.tabs({ items = {{ id = "hats", label = "Hats" }}, selected = "hats" }, onSelect)
--   Controls.nameLine({ text = "Raven", Parent = list }, onClick)
--   Controls.field({ placeholder = "Full name", maxLength = 32, Parent = x })
--   Controls.slider({ Parent = list }, "Music", 0.8, 0, 1, 0.1, onChanged)
--   Controls.toggle({ Parent = list }, "Reduce motion", false, onChanged)
--   Controls.meter({ Parent = x })

local UserInputService = game:GetService("UserInputService")

local HoverGlitch = require(script.Parent.Parent.Core.HoverGlitch)
local Device = require(script.Parent.Parent.Core.Device)
local Motion = require(script.Parent.Parent.Core.Motion)
local UiSound = require(script.Parent.Parent.Core.UiSound)
local Base = require(script.Parent.Base)
local Boil = require(script.Parent.Boil)
local Pointer = require(script.Parent.Pointer)
local GlyphText = require(script.Parent.GlyphText)
local Icon = require(script.Parent.Icon)
local Tokens = require(script.Parent.Tokens)

local Controls = {}

type Props = { [string]: any }

local C = Tokens.color

-- The white mark a gamepad's current selection gets.
local focusMark: Frame = Base.make("Frame", {
	Name = "Focus",
	BackgroundTransparency = 1,
	Size = UDim2.fromScale(1, 1),
})
do
	local stroke = Base.stroke(focusMark, C.white, 2, 0)
	stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	Base.make("Frame", {
		Name = "Underline",
		BackgroundColor3 = C.white,
		BorderSizePixel = 0,
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, 0, 1, 4),
		Size = UDim2.new(1, 0, 0, 3),
		Parent = focusMark,
	})
end

function Controls.focusable(button: GuiObject)
	button.SelectionImageObject = focusMark
end

-- Every size is at least the touch minimum tall; the lettering is spaced capitals, 16 px and up, and 18 px
-- and up on a button inside a window (it is read before it is pressed): Montserrat Bold, Melodrama from 22 px.
local function heightOf(sizeKey: string): number
	if sizeKey == "l" then
		return math.max(60, Tokens.touch)
	end
	return Tokens.touch -- 62 on phones (see Layout): 44 px on screen at the smallest phone scale
end
local TEXT = { s = 16, m = 18, l = 22 }

type Look = {
	bg: Color3, -- the box
	line: Color3, -- the inner frame
	text: Color3,
	thick: number, -- the inner frame's px
}

-- The OMORI button (concept A): a solid box with a thin frame drawn inside it that boils. Primary is ink with a
-- paper frame, secondary paper with an ink frame, danger red. Chosen, it does not change: the red hand comes to it
-- (Kit/Pointer). Pressed, its colours swap for a beat.
local LOOKS: { [string]: Look } = {
	primary = { bg = C.g0, line = C.white, text = C.white, thick = 2 },
	secondary = { bg = C.white, line = C.ink, text = C.ink, thick = 1 },
	ghost = { bg = C.g0, line = C.g6, text = C.white, thick = 1 },
	danger = { bg = C.danger, line = C.white, text = C.white, thick = 2 },
	good = { bg = C.g0, line = C.white, text = C.white, thick = 2 },
	parchment = { bg = C.white, line = C.ink, text = C.ink, thick = 1 },
}

type ButtonState = { look: Look, enabled: boolean, paint: (string) -> (), label: any }
local states: { [GuiObject]: ButtonState } = setmetatable({}, { __mode = "k" }) :: any

-- A button. Props: text, variant ("primary", "danger", "secondary", "ghost", "parchment", "good"),
-- icon (an icon name), key (a key hint such as "E"), size ("s", "m", "l"), width (px), upper
-- (default true), plus frame properties (Size overrides width/size).
function Controls.button(props: Props, onClick: (() -> ())?): TextButton
	local look = LOOKS[props.variant or "secondary"] or LOOKS.secondary
	local sizeKey = props.size or "m"
	local height = heightOf(sizeKey)
	local autoWidth = props.Size == nil and props.width == nil
	local button = Base.hit({
		Name = props.Name or "Button",
		Size = props.Size or UDim2.fromOffset(props.width or 0, height),
		Position = props.Position,
		AnchorPoint = props.AnchorPoint,
		LayoutOrder = props.LayoutOrder,
		ZIndex = props.ZIndex or 1,
		Visible = if props.Visible == nil then true else props.Visible,
		Parent = props.Parent,
	})
	-- (an ink box on a paper sheet stays an ink box: Kit/Paper leaves it alone)
	button:SetAttribute("PaperKeep", true)
	Controls.focusable(button)
	local z = button.ZIndex
	local box = Base.make("Frame", {
		Name = "Box",
		BackgroundColor3 = look.bg,
		BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1),
		ZIndex = z,
		Parent = button,
	})
	local frame = Base.make("Frame", {
		Name = "Frame",
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(4, 4),
		Size = UDim2.new(1, -8, 1, -8),
		ZIndex = z,
		Parent = button,
	})
	local stroke = Base.stroke(frame, look.line, look.thick, 0)
	Boil.attach(frame, 1)
	local row = Base.frame({
		Name = "Row",
		ZIndex = z + 1,
		Size = if autoWidth then UDim2.fromScale(0, 1) else UDim2.fromScale(1, 1),
		AutomaticSize = if autoWidth then Enum.AutomaticSize.X else Enum.AutomaticSize.None,
		Parent = button,
	})
	Base.list(row, Tokens.space.s, true, Enum.HorizontalAlignment.Center)
	Base.pad(row, 0, Tokens.space.l + 4)
	local icon: ImageLabel? = nil
	if props.icon then
		icon = Icon.new({
			name = props.icon,
			size = TEXT[sizeKey] * 1.2,
			color = look.text,
			LayoutOrder = 1,
			ZIndex = z + 1,
			Parent = row,
		})
	end
	local text = props.text or ""
	local label = GlyphText.new({
		Name = "Label",
		face = "Head",
		text = text,
		upper = props.upper ~= false,
		size = TEXT[sizeKey],
		color = look.text,
		tracking = 1.2,
		LayoutOrder = 2,
		ZIndex = z + 1,
		Visible = text ~= "",
		Parent = row,
	})
	if props.key and props.key ~= "" then
		Controls.keycap({ text = props.key, LayoutOrder = 3, ZIndex = z + 1, Parent = row })
	end
	if autoWidth then
		-- As wide as the icon, text and key; the box follows the button (see Base.fit).
		Base.fit(button, row, "X")
	end
	local function paint(state: string)
		local enabled = states[button] == nil or states[button].enabled
		local pressed = state == "press" and enabled
		local bg = if pressed then look.text else look.bg
		local ink = if pressed then look.bg else look.text
		box.BackgroundColor3 = bg
		stroke.Color = if pressed then look.bg else look.line
		label:setColor(ink)
		if icon then
			icon.ImageColor3 = ink
		end
	end
	states[button] = { look = look, enabled = true, paint = paint, label = label }
	local function chosen(on: boolean)
		if on and states[button].enabled then
			Pointer.point(button)
		else
			Pointer.release(button)
		end
	end
	button.MouseEnter:Connect(function()
		chosen(true)
		UiSound.play("uiHover")
	end)
	button.MouseLeave:Connect(function()
		chosen(false)
		paint("rest")
	end)
	button.SelectionGained:Connect(function()
		chosen(true)
	end)
	button.SelectionLost:Connect(function()
		chosen(false)
	end)
	button.MouseButton1Down:Connect(function()
		if states[button].enabled then
			paint("press")
		end
	end)
	button.MouseButton1Up:Connect(function()
		paint("rest")
	end)
	button.Destroying:Once(function()
		Pointer.release(button)
	end)
	if onClick then
		button.Activated:Connect(function()
			if states[button].enabled then
				UiSound.play("uiClick")
				onClick()
			end
		end)
	end
	return button
end

-- Greys a control out and stops it reacting, or brings it back.
function Controls.setEnabled(button: GuiObject, enabled: boolean)
	local state = states[button]
	button.Active = enabled
	if button:IsA("GuiButton") then
		button.Selectable = enabled
	end
	if state then
		state.enabled = enabled
		state.paint("rest")
	end
	for _, item in ipairs(button:GetDescendants()) do
		if item:IsA("TextLabel") then
			item.TextTransparency = if enabled then 0 else Tokens.alpha.disabled
		elseif item:IsA("ImageLabel") then
			item.ImageTransparency = if enabled then 0 else Tokens.alpha.disabled
		end
	end
end

-- Changes a button's text.
function Controls.setText(button: GuiObject, text: string, upper: boolean?)
	local state = states[button]
	local label = state and state.label
	if label then
		label.props.upper = upper ~= false
		label.text = text
		label.frame.Visible = text ~= ""
		label:refresh()
	end
end

-- A square icon-only button (close, back, menu). Props: icon, size (px, default 44), color.
function Controls.iconButton(props: Props, onClick: (() -> ())?): TextButton
	local size = props.size or 44
	local button = Base.hit({
		Name = props.Name or "IconButton",
		Size = UDim2.fromOffset(math.max(size, Tokens.touch), math.max(size, Tokens.touch)),
		Position = props.Position,
		AnchorPoint = props.AnchorPoint,
		LayoutOrder = props.LayoutOrder,
		ZIndex = props.ZIndex or 1,
		Parent = props.Parent,
	})
	Controls.focusable(button)
	local color = props.color or C.dim
	local icon = Icon.new({
		name = props.icon,
		size = size * 0.55,
		color = color,
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		ZIndex = button.ZIndex + 1,
		Parent = button,
	})
	local function lit(on: boolean)
		Motion.tween(icon, { ImageColor3 = if on then C.bone else color }, Tokens.motion.quick)
	end
	HoverGlitch.wire(button)
	button.MouseEnter:Connect(function()
		lit(true)
	end)
	button.MouseLeave:Connect(function()
		lit(false)
	end)
	button.SelectionGained:Connect(function()
		lit(true)
	end)
	button.SelectionLost:Connect(function()
		lit(false)
	end)
	if onClick then
		button.Activated:Connect(onClick)
	end
	return button
end

-- A square chip for the match HUD's action bar: an inked icon with its key in the corner. The
-- name shows on a tag above it on hover and gamepad selection; on touch screens the chip is
-- bigger and the name is written under the icon. Props: icon, label, key, variant ("primary"
-- for what to do now), touch, plus frame properties.
function Controls.actionChip(props: Props, onClick: (() -> ())?): TextButton
	local touch = props.touch == true
	local size = props.chipSize or (if touch then 72 else 56)
	local primary = props.variant == "primary"
	local rest = if primary then C.white else C.raised
	local hover = if primary then C.white:Lerp(C.g6, 0.3) else C.lifted
	local press = if primary then C.g6 else C.page
	local button = Base.hit({
		Name = props.Name or "ActionChip",
		Size = UDim2.fromOffset(size, size),
		LayoutOrder = props.LayoutOrder,
		ZIndex = props.ZIndex or 1,
		Parent = props.Parent,
	})
	Controls.focusable(button)
	local z = button.ZIndex
	local fill = Base.make("Frame", {
		Name = "Fill",
		BackgroundColor3 = rest,
		BackgroundTransparency = if primary then 0 else Tokens.alpha.glass,
		BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1),
		ZIndex = z,
		Parent = button,
	})
	Base.corner(fill, Tokens.radius.key)
	Base.stroke(fill, if primary then C.g6 else C.rule, 1, if primary then 0 else 0.8)
	Icon.new({
		name = props.icon or "help",
		size = 28,
		color = if primary then C.ink else C.bone,
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = if touch then UDim2.new(0.5, 0, 0, 22) else UDim2.fromScale(0.5, 0.5),
		ZIndex = z + 1,
		Parent = button,
	})
	local name = props.label or ""
	local key = props.key or ""
	-- Long gamepad names ("D-Right") go on the tag instead of crowding the icon.
	local shortKey = key ~= "" and #key <= 2
	if shortKey then
		Controls.keycap({
			text = key,
			AnchorPoint = Vector2.new(1, 1),
			Position = UDim2.new(1, -3, 1, -3),
			ZIndex = z + 2,
			Parent = button,
		})
	end
	if touch then
		Base.label({
			Name = "Label",
			Text = name,
			font = "label",
			size = "micro",
			color = C.bone,
			TextXAlignment = Enum.TextXAlignment.Center,
			TextYAlignment = Enum.TextYAlignment.Top,
			AutomaticSize = Enum.AutomaticSize.None,
			AnchorPoint = Vector2.new(0.5, 1),
			Position = UDim2.new(0.5, 0, 1, -2),
			Size = UDim2.new(1, -6, 0, 30),
			ZIndex = z + 1,
			Parent = button,
		})
	end
	-- The name tag sits above the chip, right-aligned so the last chip's tag stays on screen.
	local tag = Base.make("Frame", {
		Name = "Tag",
		BackgroundColor3 = C.void,
		BackgroundTransparency = 0.1,
		BorderSizePixel = 0,
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, 0, 0, -Tokens.space.s),
		Size = UDim2.fromOffset(0, 28),
		AutomaticSize = Enum.AutomaticSize.X,
		Visible = false,
		ZIndex = z + 5,
		Parent = button,
	})
	Base.corner(tag, Tokens.radius.key)
	Base.pad(tag, 0, Tokens.space.s)
	Base.label({
		Text = if key ~= "" and not shortKey then name .. "  (" .. key .. ")" else name,
		font = "label",
		size = "small",
		color = C.bone,
		TextWrapped = false,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		ZIndex = z + 6,
		Parent = tag,
	})
	local function lit(on: boolean, pressed: boolean?)
		tag.Visible = on and not touch
		local color = if pressed then press elseif on then hover else rest
		Motion.tween(fill, { BackgroundColor3 = color }, Tokens.motion.quick)
	end
	HoverGlitch.wire(button)
	button.MouseEnter:Connect(function()
		lit(true)
	end)
	button.MouseLeave:Connect(function()
		lit(false)
	end)
	button.SelectionGained:Connect(function()
		lit(true)
	end)
	button.SelectionLost:Connect(function()
		lit(false)
	end)
	button.MouseButton1Down:Connect(function()
		lit(true, true)
	end)
	button.MouseButton1Up:Connect(function()
		lit(true)
	end)
	if onClick then
		button.Activated:Connect(onClick)
	end
	return button
end

-- A key hint ("E", "Q", "LB"...). Hidden on touch screens.
function Controls.keycap(props: Props): Frame
	local text = props.text or ""
	local frame = Base.make("Frame", {
		Name = "Keycap",
		BackgroundColor3 = C.void,
		BackgroundTransparency = 0.2,
		BorderSizePixel = 0,
		Size = UDim2.fromOffset(0, 22),
		AutomaticSize = Enum.AutomaticSize.X,
		LayoutOrder = props.LayoutOrder,
		Position = props.Position,
		AnchorPoint = props.AnchorPoint,
		ZIndex = props.ZIndex or 1,
		Visible = text ~= "" and not Device.touch(),
		Parent = props.Parent,
	})
	Base.corner(frame, Tokens.radius.key)
	Base.stroke(frame, C.bone, 1, 0.55)
	Base.pad(frame, 0, 6)
	Base.label({
		Name = "Key",
		Text = text,
		font = "mono",
		size = "micro",
		color = C.bone,
		TextWrapped = false,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		TextXAlignment = Enum.TextXAlignment.Center,
		ZIndex = frame.ZIndex + 1,
		Parent = frame,
	})
	return frame
end

-- Bookmark tabs. Props: items ({ { id, label, icon?, dot? } }), selected (id), vertical, rowHeight (a vertical tab's
-- height, the touch size when nil), marker (the shop's: a
-- small white diamond over the selected tab, the owner's direction A), plus frame properties. Returns the frame,
-- select(id) (which also calls onSelect) and setDot(id, on) (the small dot after a tab's label: something new in
-- it).
function Controls.tabs(props: Props, onSelect: (string) -> ()): (Frame, (string) -> (), (string, boolean) -> ())
	local frame = Base.frame({
		Name = props.Name or "Tabs",
		Size = props.Size or UDim2.new(1, 0, 0, Tokens.touch),
		Position = props.Position,
		AnchorPoint = props.AnchorPoint,
		LayoutOrder = props.LayoutOrder,
		ZIndex = props.ZIndex or 1,
		Parent = props.Parent,
	})
	Base.list(frame, Tokens.space.xs, not props.vertical)
	local buttons: { [string]: { button: TextButton, ribbon: any, label: TextLabel, dot: Frame } } = {}
	local current: string? = nil
	local function paint()
		for id, parts in pairs(buttons) do
			local on = id == current
			-- (a compact row, a phone's: only the chosen tab says its word, the rest are their icon)
			if props.compact then
				parts.label.Visible = on
			end
			-- (no tint behind the chosen tab: its words go white and a thick line runs under them)
			parts.ribbon.Edge.Visible = false
			local marker = parts.ribbon:FindFirstChild("Marker")
			if marker then
				marker.Visible = on
			end
			-- (the chosen tab's word goes red: concept A)
			parts.label.TextColor3 = if on then C.danger else C.dim
		end
	end
	local function choose(id: string)
		current = id
		paint()
		UiSound.play("select")
		onSelect(id)
	end
	for index, item in ipairs(props.items or {}) do
		local button = Base.hit({
			Name = "Tab_" .. item.id,
			Size = if props.vertical
				then UDim2.new(1, 0, 0, props.rowHeight or Tokens.touch)
				else UDim2.new(0, 0, 1, 0),
			LayoutOrder = index,
			ZIndex = frame.ZIndex,
			Parent = frame,
		})
		Controls.focusable(button)
		-- The selected tab: a faint white tint with a white edge (left when vertical, below otherwise).
		local ribbon = Base.make("Frame", {
			Name = "Ribbon",
			BackgroundColor3 = C.white,
			BackgroundTransparency = 1,
			BorderSizePixel = 0,
			Size = UDim2.fromScale(1, 1),
			ZIndex = button.ZIndex,
			Parent = button,
		})
		Base.make("Frame", {
			Name = "Edge",
			BackgroundColor3 = C.white,
			BorderSizePixel = 0,
			AnchorPoint = if props.vertical then Vector2.zero else Vector2.new(0, 1),
			Position = if props.vertical then UDim2.fromScale(0, 0) else UDim2.fromScale(0, 1),
			Size = if props.vertical then UDim2.new(0, 4, 1, 0) else UDim2.new(1, 0, 0, 4),
			ZIndex = button.ZIndex + 1,
			Parent = ribbon,
		})
		if props.marker and not props.vertical then
			Base.make("Frame", {
				Name = "Marker",
				BackgroundColor3 = C.white,
				BorderSizePixel = 0,
				AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.new(0.5, 0, 0, 4),
				Size = UDim2.fromOffset(5, 5),
				Rotation = 45,
				Visible = false,
				ZIndex = button.ZIndex + 1,
				Parent = ribbon,
			})
		end
		local row = Base.frame({
			ZIndex = button.ZIndex + 2,
			Size = if props.vertical then UDim2.fromScale(1, 1) else UDim2.fromScale(0, 1),
			AutomaticSize = if props.vertical then Enum.AutomaticSize.None else Enum.AutomaticSize.X,
			Parent = button,
		})
		Base.list(
			row,
			Tokens.space.s,
			true,
			if props.vertical then Enum.HorizontalAlignment.Left else Enum.HorizontalAlignment.Center
		)
		Base.pad(row, 0, Tokens.space.l)
		if item.icon then
			Icon.new({
				name = item.icon,
				size = 20,
				color = C.bone,
				LayoutOrder = 1,
				ZIndex = button.ZIndex + 2,
				Parent = row,
			})
		end
		local label = Base.label({
			Text = if props.textSize then item.label else string.upper(item.label),
			font = "title",
			size = props.textSize or "lead",
			color = C.dim,
			TextWrapped = false,
			AutomaticSize = Enum.AutomaticSize.X,
			Size = UDim2.new(0, 0, 1, 0),
			LayoutOrder = 2,
			ZIndex = button.ZIndex + 2,
			Parent = row,
		})
		-- A small dot after the label: something new in there.
		local dot = Base.make("Frame", {
			Name = "Dot",
			BackgroundColor3 = C.bone,
			BorderSizePixel = 0,
			Size = UDim2.fromOffset(6, 6),
			Visible = item.dot == true,
			LayoutOrder = 3,
			ZIndex = button.ZIndex + 2,
			Parent = row,
		})
		Base.round(dot)
		if not props.vertical then
			Base.fit(button, row, "X")
			if props.compact then
				-- (a tab that is only its icon is still a thumb wide)
				local least = Instance.new("UISizeConstraint")
				least.MinSize = Vector2.new(62, 0)
				least.Parent = button
				row.AnchorPoint = Vector2.new(0.5, 0)
				row.Position = UDim2.fromScale(0.5, 0)
			end
		end
		buttons[item.id] = { button = button, ribbon = ribbon, label = label, dot = dot }
		HoverGlitch.wire(button)
		button.MouseEnter:Connect(function()
			if current ~= item.id then
				label.TextColor3 = C.bone
			end
		end)
		button.MouseLeave:Connect(paint)
		button.Activated:Connect(function()
			choose(item.id)
		end)
	end
	current = props.selected
	paint()
	return frame,
		choose,
		function(id: string, on: boolean)
			local parts = buttons[id]
			if parts then
				parts.dot.Visible = on
			end
		end
end

export type NameLine = {
	button: TextButton,
	name: any,
	setMarked: (boolean) -> (),
	setSelected: (boolean) -> (),
	setRight: (string) -> (),
	setEnabled: (boolean) -> (),
}

-- A name written on a ruled line (the vote, the roster, results). Props: text, sub (small
-- print after the name), right (text at the right), seed, paper (ignored: pages are dark now),
-- plus frame properties. setMarked draws a red line through the name (it is out: danger);
-- setSelected marks it as chosen. A name too long for its line (a Roblox username runs to 20
-- characters) is drawn smaller until it fits, and small print that will not stand beside it goes under it.
function Controls.nameLine(props: Props, onClick: (() -> ())?): NameLine
	local height = props.height or 56
	local onPaper = false
	local ink = C.bone
	local button = Base.hit({
		Name = props.Name or "NameLine",
		Size = props.Size or UDim2.new(1, 0, 0, height),
		LayoutOrder = props.LayoutOrder,
		ZIndex = props.ZIndex or 1,
		Parent = props.Parent,
	})
	Controls.focusable(button)
	local z = button.ZIndex
	local rule = Base.make("Frame", {
		Name = "Rule",
		BackgroundColor3 = if onPaper then C.ink else C.rule,
		BackgroundTransparency = 0.8,
		BorderSizePixel = 0,
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, 1),
		ZIndex = z,
		Parent = button,
	})
	local hover = Base.make("Frame", {
		Name = "Hover",
		BackgroundColor3 = if onPaper then C.parchmentDark else C.lifted,
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1),
		ZIndex = z,
		Parent = button,
	})
	local check = Icon.new({
		name = "check",
		size = 26,
		color = C.white,
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, 6, 0.5, 0),
		Visible = false,
		ZIndex = z + 2,
		Parent = button,
	})
	local name = GlyphText.new({
		face = "Semi",
		text = props.text or "",
		size = math.max(height * 0.46, 18),
		seed = props.seed,
		color = ink,
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, 40, 0.5, 2),
		ZIndex = z + 1,
		Parent = button,
	})
	local sub = Base.label({
		Name = "Sub",
		Text = props.sub or "",
		font = "bodyItalic",
		size = "small",
		color = if onPaper then C.inkDim else C.dim,
		TextWrapped = false,
		AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromScale(0, 1),
		Position = UDim2.new(0, 52 + name.width, 0, 0),
		ZIndex = z + 1,
		Visible = (props.sub or "") ~= "",
		Parent = button,
	})
	local right = GlyphText.new({
		face = "Semi",
		text = props.right or "",
		size = math.max(height * 0.4, 18),
		color = C.white,
		align = "right",
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.new(1, -8, 0.5, 2),
		ZIndex = z + 1,
		Parent = button,
	})
	local strike = Base.make("Frame", {
		Name = "Strike",
		BackgroundColor3 = C.danger,
		BorderSizePixel = 0,
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, 34, 0.5, 2),
		Size = UDim2.fromOffset(0, 3),
		ZIndex = z + 3,
		Parent = button,
	})
	-- The chosen name's mark (concept A): a thin red crosshair ring round its start, boiling.
	local ring = Base.make("Frame", {
		Name = "Ring",
		BackgroundTransparency = 1,
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.new(0, 44, 0.5, 2),
		Size = UDim2.fromOffset(height * 0.95, height * 0.95),
		Visible = false,
		ZIndex = z + 3,
		Parent = button,
	})
	Base.round(ring)
	Base.stroke(ring, C.danger, 1.5, 0)
	for _, across in ipairs({ true, false }) do
		Base.make("Frame", {
			Name = "Hair",
			BackgroundColor3 = C.danger,
			BorderSizePixel = 0,
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = if across then UDim2.new(1.5, 0, 0, 1) else UDim2.new(0, 1, 1.5, 0),
			ZIndex = z + 3,
			Parent = ring,
		})
	end
	Boil.attach(ring, 1)
	local squeeze = Instance.new("UIScale")
	squeeze.Name = "Fit"
	squeeze.Parent = name.frame
	local marked = false
	local function fit()
		local scale = Base.scaleOf(button)
		local width = button.AbsoluteSize.X / scale
		if width <= 0 or name.width <= 0 then
			return
		end
		local room = math.max(width - 48 - (if right.text ~= "" then right.width + 12 else 0), 1)
		local small = if sub.Visible then sub.AbsoluteSize.X / scale else 0
		local under = sub.Visible and name.width + 12 + small > room
		local middle = if under then -8 else 2
		squeeze.Scale = math.min(1, room / name.width)
		local shown = name.width * squeeze.Scale
		name.frame.Position = UDim2.new(0, 40, 0.5, middle)
		strike.Position = UDim2.new(0, 34, 0.5, middle)
		if marked then
			strike.Size = UDim2.fromOffset(shown + 14, 3)
		end
		sub.Position = if under then UDim2.new(0, 40, 0.5, 5) else UDim2.fromOffset(52 + shown, 0)
		sub.Size = if under then UDim2.new(0, 0, 0.5, -5) else UDim2.fromScale(0, 1)
	end
	local enabled = true
	local line: NameLine
	line = {
		button = button,
		name = name,
		setMarked = function(on: boolean)
			marked = on
			local across = if on then name.width * squeeze.Scale + 14 else 0
			Motion.tween(strike, { Size = UDim2.fromOffset(across, 3) }, Tokens.motion.slow)
		end,
		setSelected = function(on: boolean)
			check.Visible = false
			ring.Visible = on
			name:setColor(if on then C.danger else ink)
		end,
		setRight = function(text: string)
			right:set(text)
		end,
		setEnabled = function(on: boolean)
			enabled = on
			button.Active = on
			button.Selectable = on
			name:setTransparency(if on then 0 else Tokens.alpha.disabled)
		end,
	}
	local function lit(on: boolean)
		Motion.tween(hover, { BackgroundTransparency = if on and enabled then 0.6 else 1 }, Tokens.motion.quick)
		rule.BackgroundTransparency = if on and enabled then 0.5 else 0.8
	end
	button.MouseEnter:Connect(function()
		lit(true)
		Pointer.point(button)
	end)
	button.MouseLeave:Connect(function()
		lit(false)
		Pointer.release(button)
	end)
	button.SelectionGained:Connect(function()
		lit(true)
		Pointer.point(button)
	end)
	button.SelectionLost:Connect(function()
		lit(false)
		Pointer.release(button)
	end)
	if onClick then
		button.Activated:Connect(function()
			if enabled then
				onClick()
			end
		end)
	end
	name.Changed:Connect(fit)
	right.Changed:Connect(fit)
	button:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	sub:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
	return line
end

export type PickOption = { id: any, text: string, sub: string? }

-- A grid of names on ruled lines where one can be picked (the vote, an arrest's suspect, a
-- cause of death). Props: paper (ink on a parchment page). Returns render(options, selected,
-- enabled?), which rebuilds the grid and returns its lines.
function Controls.pickGrid(
	parent: GuiObject,
	cellSize: UDim2,
	onPick: (any) -> (),
	props: Props?
): ({ PickOption }, any?, boolean?) -> { NameLine }
	local p = props or {}
	Base.grid(parent, cellSize, Tokens.space.s)
	return function(options: { PickOption }, selected: any?, enabled: boolean?): { NameLine }
		Base.clear(parent)
		local lines = {}
		for index, option in ipairs(options) do
			local line = Controls.nameLine({
				text = option.text,
				sub = option.sub,
				seed = index,
				height = cellSize.Y.Offset,
				paper = p.paper,
				LayoutOrder = index,
				Parent = parent,
			}, function()
				onPick(option.id)
			end)
			line.setSelected(option.id == selected)
			if enabled == false then
				line.setEnabled(false)
			end
			table.insert(lines, line)
		end
		return lines
	end
end

-- An entry in a table of contents (the lobby menu, How to Play chapters): a small numeral and a title
-- that turns white, slides a little to the right and glitches while hovered. Props: text, numeral,
-- icon, size (lettering px, default 30), selected (stays white with a line under it: the open
-- chapter), plus frame properties.
function Controls.entry(props: Props, onClick: (() -> ())?): TextButton
	local size = props.size or 30
	local selected = props.selected == true
	local button = Base.hit({
		Name = props.Name or "Entry",
		Size = props.Size or UDim2.new(1, 0, 0, math.max(Tokens.touch - 6, size * 1.3)),
		LayoutOrder = props.LayoutOrder,
		Position = props.Position,
		ZIndex = props.ZIndex or 1,
		Visible = if props.Visible == nil then true else props.Visible,
		Parent = props.Parent,
	})
	Controls.focusable(button)
	local z = button.ZIndex
	local x = 0
	if props.numeral then
		Base.label({
			Name = "Numeral",
			Text = props.numeral,
			font = "label",
			size = "small",
			color = C.faint,
			TextWrapped = false,
			AutomaticSize = Enum.AutomaticSize.None,
			Size = UDim2.new(0, 34, 1, 0),
			TextXAlignment = Enum.TextXAlignment.Right,
			ZIndex = z,
			Parent = button,
		})
		x = 44
	elseif props.icon then
		Icon.new({
			name = props.icon,
			size = size * 0.7,
			color = C.dim,
			AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.fromScale(0, 0.5),
			ZIndex = z,
			Parent = button,
		})
		x = size * 0.7 + 12
	end
	local title = GlyphText.new({
		face = "Head",
		text = props.text or "",
		size = math.max(size * 0.8, 18),
		seed = props.seed,
		color = C.dim,
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, x, 0.5, 2),
		ZIndex = z,
		Parent = button,
	})
	local underline = Base.make("Frame", {
		Name = "Underline",
		BackgroundColor3 = C.white,
		BorderSizePixel = 0,
		Position = UDim2.new(0, x, 1, -6),
		Size = UDim2.fromOffset(0, 2),
		ZIndex = z,
		Parent = button,
	})
	local function lit(on: boolean)
		title:setColor(if on or selected then C.white else C.dim)
		-- Only the open chapter keeps a line; hovering nudges the title instead.
		Motion.tween(underline, { Size = UDim2.fromOffset(if selected then title.width else 0, 2) }, Tokens.motion.base)
		Motion.tween(
			title.frame,
			{ Position = UDim2.new(0, x + (if on and not selected then 8 else 0), 0.5, 2) },
			Tokens.motion.quick
		)
	end
	if selected then
		lit(true)
		title.Changed:Connect(function()
			lit(true)
		end)
	end
	HoverGlitch.wire(button)
	button.MouseEnter:Connect(function()
		lit(true)
	end)
	button.MouseLeave:Connect(function()
		lit(false)
	end)
	button.SelectionGained:Connect(function()
		lit(true)
	end)
	button.SelectionLost:Connect(function()
		lit(false)
	end)
	if onClick then
		button.Activated:Connect(onClick)
	end
	return button
end

-- A text field written on a line. Props: placeholder, text, maxLength, font ("body",
-- "document", "hand", "mono"), size, multiline, paper (ink on a parchment page), plus frame
-- properties. Returns the frame and the TextBox.
function Controls.field(props: Props): (Frame, TextBox)
	local multiline = props.multiline == true
	local onPaper = false -- the paper fields of the old notebook are ordinary dark fields now
	local lineRest = C.rule
	local frame = Base.frame({
		Name = props.Name or "Field",
		Size = props.Size or UDim2.new(1, 0, 0, if multiline then 120 else Tokens.touch + 4),
		Position = props.Position,
		AnchorPoint = props.AnchorPoint,
		LayoutOrder = props.LayoutOrder,
		ZIndex = props.ZIndex or 1,
		Parent = props.Parent,
	})
	local z = frame.ZIndex
	local box = Base.make("TextBox", {
		Name = "Box",
		BackgroundColor3 = if onPaper then C.parchmentDark else C.void,
		BackgroundTransparency = if onPaper then 0.6 else 0.5,
		BorderSizePixel = 0,
		ClearTextOnFocus = false,
		MultiLine = multiline,
		PlaceholderText = props.placeholder or "",
		PlaceholderColor3 = if onPaper then C.inkDim else C.faint,
		Text = props.text or "",
		TextColor3 = props.color or (if onPaper then C.ink else C.bone),
		TextXAlignment = Enum.TextXAlignment.Left,
		TextYAlignment = if multiline then Enum.TextYAlignment.Top else Enum.TextYAlignment.Center,
		TextWrapped = multiline,
		Size = UDim2.new(1, 0, 1, -4),
		ZIndex = z,
		Parent = frame,
	})
	box.FontFace = (Tokens.font :: any)[props.font or "body"] or Tokens.font.body
	box.TextSize = if type(props.size) == "number"
		then props.size
		else (Tokens.size :: any)[props.size or "lead"] or Tokens.size.lead
	Base.pad(box, Tokens.space.s, Tokens.space.m)
	Controls.focusable(box)
	local line = Base.make("Frame", {
		Name = "Line",
		BackgroundColor3 = lineRest,
		BackgroundTransparency = 0.6,
		BorderSizePixel = 0,
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, 2),
		ZIndex = z + 1,
		Parent = frame,
	})
	box.Focused:Connect(function()
		Motion.tween(line, { BackgroundColor3 = C.white, BackgroundTransparency = 0 }, Tokens.motion.quick)
	end)
	box.FocusLost:Connect(function()
		Motion.tween(line, { BackgroundColor3 = lineRest, BackgroundTransparency = 0.6 }, Tokens.motion.base)
	end)
	local maxLength = props.maxLength
	if maxLength then
		local counter = Base.label({
			Name = "Counter",
			Text = "",
			font = "mono",
			size = "micro",
			color = C.faint,
			TextWrapped = false,
			AutomaticSize = Enum.AutomaticSize.None,
			AnchorPoint = Vector2.new(1, 1),
			Position = UDim2.new(1, -6, 1, -8),
			Size = UDim2.fromOffset(60, 14),
			TextXAlignment = Enum.TextXAlignment.Right,
			ZIndex = z + 1,
			Parent = frame,
		})
		box:GetPropertyChangedSignal("Text"):Connect(function()
			local length = utf8.len(box.Text) or #box.Text
			if length > maxLength then
				box.Text = string.sub(box.Text, 1, (utf8.offset(box.Text, maxLength + 1) or (maxLength + 1)) - 1)
				return
			end
			counter.Text = if length > maxLength * 0.6 then string.format("%d/%d", length, maxLength) else ""
			counter.TextColor3 = if length >= maxLength then C.danger else C.faint
		end)
	end
	return frame, box
end

-- A labelled row: the label on the left, `rightWidth` px on the right for a control.
local function labelledRow(props: Props, label: string, height: number?): (Frame, Frame)
	local row = Base.frame({
		Name = props.Name or "Row",
		Size = props.Size or UDim2.new(1, 0, 0, height or Tokens.touch),
		LayoutOrder = props.LayoutOrder,
		ZIndex = props.ZIndex or 1,
		Parent = props.Parent,
	})
	-- A long label takes a second line inside the row rather than running under the control.
	Base.label({
		Name = "Label",
		Text = label,
		font = "body",
		size = "body",
		color = C.bone,
		TextWrapped = true,
		AutomaticSize = Enum.AutomaticSize.None,
		Size = UDim2.new(0.42, 0, 1, 0),
		ZIndex = row.ZIndex,
		Parent = row,
	})
	local slot = Base.frame({
		Name = "Slot",
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.fromScale(1, 0),
		Size = UDim2.new(0.58, 0, 1, 0),
		ZIndex = row.ZIndex,
		Parent = row,
	})
	return row, slot
end

-- A slider: a thin track filled in white up to the value, and - / + buttons (for gamepads).
-- Returns the row and set(value) (which does not call onChanged).
function Controls.slider(
	props: Props,
	label: string,
	value: number,
	min: number,
	max: number,
	step: number,
	onChanged: (number) -> (),
	format: ((number) -> string)?
): (Frame, (number) -> ())
	local show = format or function(v: number): string
		return string.format("%d%%", math.floor(v * 100 + 0.5))
	end
	local row, slot = labelledRow(props, label)
	local z = row.ZIndex
	local current = value
	local valueLabel = Base.label({
		Text = "",
		font = "mono",
		size = "small",
		color = C.dim,
		TextWrapped = false,
		AutomaticSize = Enum.AutomaticSize.None,
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.fromScale(1, 0),
		Size = UDim2.new(0, 52, 1, 0),
		TextXAlignment = Enum.TextXAlignment.Right,
		ZIndex = z,
		Parent = slot,
	})
	local track = Base.hit({
		Name = "Track",
		Selectable = false,
		Position = UDim2.new(0, Tokens.touch, 0.5, -math.max(24, Tokens.touch) // 2),
		Size = UDim2.new(1, -(Tokens.touch * 2 + 60), 0, math.max(24, Tokens.touch)),
		ZIndex = z,
		Parent = slot,
	})
	-- (a drawn line that boils, and a red nib: concept A)
	Boil.attach(Base.make("Frame", {
		Name = "Line",
		BackgroundColor3 = C.rule,
		BackgroundTransparency = 0.5,
		BorderSizePixel = 0,
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.fromScale(0, 0.5),
		Size = UDim2.new(1, 0, 0, 2),
		ZIndex = z,
		Parent = track,
	}))
	local ink = Base.make("Frame", {
		Name = "Ink",
		BackgroundColor3 = C.white,
		BorderSizePixel = 0,
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.fromScale(0, 0.5),
		Size = UDim2.new(0, 0, 0, 3),
		ZIndex = z + 1,
		Parent = track,
	})
	local nib = Base.make("Frame", {
		Name = "Nib",
		BackgroundColor3 = C.danger,
		BorderSizePixel = 0,
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0, 0.5),
		Size = UDim2.fromOffset(12, 18),
		ZIndex = z + 2,
		Parent = track,
	})
	local function set(newValue: number, notify: boolean?)
		local snapped = math.clamp(math.floor((newValue - min) / step + 0.5) * step + min, min, max)
		current = snapped
		local t = (snapped - min) / math.max(max - min, 1e-6)
		ink.Size = UDim2.new(t, 0, 0, 3)
		nib.Position = UDim2.fromScale(t, 0.5)
		valueLabel.Text = show(snapped)
		if notify then
			onChanged(snapped)
		end
	end
	local function fromX(x: number)
		local t = (x - track.AbsolutePosition.X) / math.max(1, track.AbsoluteSize.X)
		set(min + math.clamp(t, 0, 1) * (max - min), true)
	end
	local dragging = false
	track.InputBegan:Connect(function(input: InputObject)
		local kind = input.UserInputType
		if kind == Enum.UserInputType.MouseButton1 or kind == Enum.UserInputType.Touch then
			dragging = true
			fromX(input.Position.X)
		end
	end)
	local moved = UserInputService.InputChanged:Connect(function(input: InputObject)
		local kind = input.UserInputType
		if dragging and (kind == Enum.UserInputType.MouseMovement or kind == Enum.UserInputType.Touch) then
			fromX(input.Position.X)
		end
	end)
	local ended = UserInputService.InputEnded:Connect(function(input: InputObject)
		local kind = input.UserInputType
		if kind == Enum.UserInputType.MouseButton1 or kind == Enum.UserInputType.Touch then
			dragging = false
		end
	end)
	row.Destroying:Once(function()
		moved:Disconnect()
		ended:Disconnect()
	end)
	Controls.iconButton(
		{ icon = "back", size = 32, Position = UDim2.fromScale(0, 0), ZIndex = z, Parent = slot },
		function()
			set(current - step, true)
		end
	)
	local plus = Controls.iconButton({
		icon = "play",
		size = 32,
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -56, 0, 0),
		ZIndex = z,
		Parent = slot,
	}, function()
		set(current + step, true)
	end)
	local _ = plus
	set(value, false)
	return row, function(newValue: number)
		set(newValue, false)
	end
end

-- An on/off switch: a white disc with a dark tick when on, an empty grey ring when off.
-- Returns the row and set(value) (which does not call onChanged).
function Controls.toggle(
	props: Props,
	label: string,
	value: boolean,
	onChanged: (boolean) -> ()
): (Frame, (boolean) -> ())
	local row, slot = labelledRow(props, label)
	local z = row.ZIndex
	local button = Base.hit({
		Name = "Switch",
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.fromScale(1, 0.5),
		Size = UDim2.fromOffset(Tokens.touch * 2, Tokens.touch),
		ZIndex = z,
		Parent = slot,
	})
	Controls.focusable(button)
	local ring = Base.make("Frame", {
		Name = "Ring",
		BackgroundColor3 = C.white,
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.new(1, -6, 0.5, 0),
		Size = UDim2.fromOffset(32, 32),
		ZIndex = z + 1,
		Parent = button,
	})
	-- (concept A: a square drawn box that boils, and a red X drawn in it when on)
	local stroke = Base.stroke(ring, C.white, 2, 0)
	Boil.attach(ring, 1)
	local mark = Base.frame({ Name = "Cross", ZIndex = z + 2, Parent = ring })
	for _, turn in ipairs({ 45, -45 }) do
		Base.make("Frame", {
			Name = "Stroke",
			BackgroundColor3 = C.danger,
			BorderSizePixel = 0,
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.new(1.15, 0, 0, 3),
			Rotation = turn,
			ZIndex = z + 2,
			Parent = mark,
		})
	end
	local state = value
	local word = Base.label({
		Text = "",
		font = "mono",
		size = "micro",
		color = C.dim,
		TextWrapped = false,
		AutomaticSize = Enum.AutomaticSize.None,
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.new(1, -48, 0.5, 0),
		Size = UDim2.fromOffset(40, 20),
		TextXAlignment = Enum.TextXAlignment.Right,
		ZIndex = z + 1,
		Parent = button,
	})
	local function set(on: boolean, notify: boolean?)
		state = on
		stroke.Color = C.white
		mark.Visible = on
		word.Text = if on then "ON" else "OFF"
		word.TextColor3 = if on then C.bone else C.dim
		if notify then
			onChanged(on)
		end
	end
	button.MouseEnter:Connect(function()
		Pointer.point(button)
	end)
	button.MouseLeave:Connect(function()
		Pointer.release(button)
	end)
	button.Activated:Connect(function()
		set(not state, true)
	end)
	set(value, false)
	return row, function(on: boolean)
		set(on, false)
	end
end

-- A thin meter. Props: color (white; pass the danger colour for a danger meter), height (px, 6), plus frame properties. Returns the
-- frame and set(fraction, animate?).
function Controls.meter(props: Props): (Frame, (number, boolean?) -> ())
	local height = props.height or 6
	local frame = Base.make("Frame", {
		Name = props.Name or "Meter",
		BackgroundColor3 = C.rule,
		BackgroundTransparency = 0.88,
		BorderSizePixel = 0,
		Size = props.Size or UDim2.new(1, 0, 0, height),
		Position = props.Position,
		AnchorPoint = props.AnchorPoint,
		LayoutOrder = props.LayoutOrder,
		ZIndex = props.ZIndex or 1,
		Parent = props.Parent,
	})
	local fill = Base.make("Frame", {
		Name = "Fill",
		BackgroundColor3 = props.color or C.white,
		BorderSizePixel = 0,
		Size = UDim2.fromScale(0, 1),
		ZIndex = frame.ZIndex + 1,
		Parent = frame,
	})
	return frame,
		function(fraction: number, animate: boolean?)
			local target = UDim2.fromScale(math.clamp(fraction, 0, 1), 1)
			if animate then
				Motion.tween(fill, { Size = target }, Tokens.motion.slow)
			else
				fill.Size = target
			end
		end
end

return Controls
