--!strict
-- The shop's Premium tab (the owner, 2026-11-30): everything bought with Robux in one place. Packs of Reál first, then the
-- passes, each with what it gives; a pass you own says so. Under a pass, Gift: pick a friend in this server who does not have it,
-- then pay for it (Services/GiftService keeps the choice, asks Roblox and delivers it). A gift already paid for that has not
-- reached anyone is sent from the same button, free. The prices are Roblox's own, read once per visit.
--
-- A thing with no id yet (Shared/Products) is not sold: players do not see it; in Studio its card shows, closed, so the tab can
-- be looked at before the products exist.

local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Net = require(Shared:WaitForChild("Net"))
local Products = require(Shared:WaitForChild("Products"))

local Kit = require(script.Parent.Parent.Kit)

local GiftRequest = Net.event("GiftRequest")
local LocalPlayer = Players.LocalPlayer

local C = Kit.color
local T = Kit.Tokens

local Premium = {}

-- Builds a titled section on the table and returns its grid (UI/ShopPanel).
export type Section = (title: string?, order: number, line: string?) -> Frame
export type Built = { first: GuiButton?, note: string }

local PACK_TEXT = 88 -- a pack's height round its picture and button
local PACK_PICTURE = 112 -- a pack's picture, over its words
local GIFT_PICTURE = 22
local PASS_PAD = 44 -- a pass's height round its two buttons (four lines of perks fit beside them)
local PASS_PICTURE = 82
local BUTTONS = 0.42 -- the share of a pass's row its buttons take, on the right
local GAP = 6
local GUTTER = 8 -- kept clear on the right for the scroll bar

-- What each id costs, once Roblox has said (false: asked, not known).
local prices: { [number]: number | false } = {}
-- The pass whose friend is being picked, by its key.
local giving: string? = nil

local function shows(id: number): boolean
	return id ~= 0 or RunService:IsStudio()
end

-- Is there anything here for this player?
function Premium.hasAny(): boolean
	for _, pack in ipairs(Products.COIN_PACKS) do
		if shows(pack.id) then
			return true
		end
	end
	for _, pass in ipairs(Products.PASSES) do
		if shows(pass.id) then
			return true
		end
	end
	return false
end

-- Leaves the friend list (the tab was left or the shop closed).
function Premium.reset()
	giving = nil
end

local function owns(profile: any, key: string): boolean
	return table.find(profile.passes or {}, key) ~= nil
end

-- "Buy for 399 Robux", or "Buy" until the price is known.
local function priced(word: string, id: number, kind: Enum.InfoType, onKnown: (string) -> ()): string
	local known = prices[id]
	if type(known) == "number" then
		return string.format("%s for %d Robux", word, known)
	end
	if known == nil and id ~= 0 then
		prices[id] = false
		task.spawn(function()
			local ok, info = pcall(function()
				return MarketplaceService:GetProductInfoAsync(id, kind)
			end)
			local price = if ok and type(info) == "table" then info.PriceInRobux else nil
			if type(price) == "number" then
				prices[id] = price
				onKnown(string.format("%s for %d Robux", word, price))
			else
				prices[id] = nil
			end
		end)
	end
	return word
end

-- `across` cards in a row, together as wide as the table.
local function cells(grid: Frame, across: number, height: number)
	local layout = grid:FindFirstChildOfClass("UIGridLayout")
	if layout then
		local gap = layout.CellPadding.X.Offset
		layout.CellSize =
			UDim2.new(1 / across, -math.ceil(gap * (across - 1) / across) - math.ceil(GUTTER / across), 0, height)
	end
end

-- A picture of what is sold (Shared/Products `picture`).
local function picture(id: string, size: number, props: { [string]: any }): ImageLabel
	local image = Instance.new("ImageLabel")
	image.Name = "Picture"
	image.BackgroundTransparency = 1
	image.Image = "rbxassetid://" .. id
	image.ScaleType = Enum.ScaleType.Fit
	image.Size = UDim2.fromOffset(size, size)
	for key, value in pairs(props) do
		(image :: any)[key] = value
	end
	return image
end

-- `width` is the share of the card its words may take, `x` and `y` where they start (clear of the picture).
local function card(
	grid: Frame,
	order: number,
	title: string,
	lines: { string },
	width: number,
	x: number,
	y: number
): Frame
	local holder = Kit.card({ Size = UDim2.fromScale(1, 1), LayoutOrder = order, Parent = grid })
	Kit.text({
		face = "Head",
		text = title,
		size = 22,
		color = C.bone,
		Position = UDim2.fromOffset(x, y),
		Parent = holder,
	})
	Kit.label({
		Text = table.concat(lines, "\n"),
		color = C.dim,
		Position = UDim2.fromOffset(x, y + 32),
		Size = UDim2.new(width, -x, 0, 0),
		Parent = holder,
	})
	return holder
end

-- A button at the foot of a card, `row` rows up from the bottom, `width` of the card wide from its right side. Without
-- `onClick` it is closed.
local function foot(
	holder: Frame,
	row: number,
	width: number,
	text: string,
	variant: string,
	onClick: (() -> ())?
): GuiButton
	local button = Kit.button({
		text = text,
		variant = variant,
		size = "s",
		upper = false,
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, 0, 1, -row * (T.touch + GAP)),
		Size = UDim2.new(width, 0, 0, T.touch),
		Parent = holder,
	}, onClick)
	Kit.setEnabled(button, onClick ~= nil)
	return button
end

-- The wrapped box before a Gift button's words.
local function wrapped(button: GuiButton)
	local label = button:FindFirstChild("Label", true)
	if label then
		picture(Products.GIFT_PICTURE, GIFT_PICTURE, {
			LayoutOrder = 1,
			ZIndex = button.ZIndex + 1,
			Parent = label.Parent,
		})
	end
end

local function buildPacks(section: Section, order: number): GuiButton?
	local first: GuiButton? = nil
	local grid = section("Reál", order, "Roblox Premium members get 10% more.")
	cells(grid, 2, PACK_PICTURE + PACK_TEXT + T.touch)
	for index, pack in ipairs(Products.COIN_PACKS) do
		if shows(pack.id) then
			local holder = card(grid, index, pack.label, { string.format("%d Reál", pack.coins) }, 1, 0, PACK_PICTURE)
			picture(pack.picture, PACK_PICTURE - GAP, {
				AnchorPoint = Vector2.new(0.5, 0),
				Position = UDim2.fromScale(0.5, 0),
				Parent = holder,
			})
			if pack.id == 0 then
				foot(holder, 0, 1, "Not on sale yet", "secondary", nil)
			else
				local button: GuiButton
				local text = priced("Buy", pack.id, Enum.InfoType.Product, function(known: string)
					if button and button.Parent then
						Kit.setText(button, known, false)
					end
				end)
				button = foot(holder, 0, 1, text, "primary", function()
					MarketplaceService:PromptProductPurchase(LocalPlayer, pack.id)
				end)
				first = first or button
			end
		end
	end
	return first
end

local function buildPasses(section: Section, order: number, profile: any, rebuild: () -> ()): GuiButton?
	local first: GuiButton? = nil
	local grid = section("Passes", order, "Bought once, yours for good.")
	cells(grid, 1, PASS_PAD + 2 * T.touch + GAP)
	for index, pass in ipairs(Products.PASSES) do
		local mine = owns(profile, pass.key)
		if shows(pass.id) or mine then
			local holder = card(grid, index, pass.name, pass.perks, 1 - BUTTONS - 0.03, PASS_PICTURE + T.space.m, 0)
			picture(pass.picture, PASS_PICTURE, {
				AnchorPoint = Vector2.new(0, 0.5),
				Position = UDim2.fromScale(0, 0.5),
				Parent = holder,
			})
			local gift = Products.gift(pass.key)
			local waiting = if gift then tonumber((profile.giftsWaiting or {})[gift.key]) or 0 else 0
			if mine then
				foot(holder, 1, BUTTONS, "Owned", "secondary", nil)
			elseif pass.id == 0 then
				foot(holder, 1, BUTTONS, "Not on sale yet", "secondary", nil)
			else
				local button: GuiButton
				local text = priced("Buy", pass.id, Enum.InfoType.GamePass, function(known: string)
					if button and button.Parent then
						Kit.setText(button, known, false)
					end
				end)
				button = foot(holder, 1, BUTTONS, text, "primary", function()
					MarketplaceService:PromptGamePassPurchase(LocalPlayer, pass.id)
				end)
				first = first or button
			end
			if gift and (gift.id ~= 0 or waiting > 0) then
				local button: GuiButton
				local text = if waiting > 0
					then "Send your gift"
					else priced("Gift", gift.id, Enum.InfoType.Product, function(known: string)
						if button and button.Parent then
							Kit.setText(button, known, false)
						end
					end)
				button = foot(holder, 0, BUTTONS, text, if waiting > 0 then "primary" else "secondary", function()
					giving = pass.key
					rebuild()
				end)
				wrapped(button)
				first = first or button
			elseif gift and RunService:IsStudio() then
				wrapped(foot(holder, 0, BUTTONS, "Gift", "secondary", nil))
			end
		end
	end
	return first
end

-- Who the gift is for: everyone else in this server, a friend who has the pass already closed.
local function buildFriends(section: Section, passKey: string, rebuild: () -> ()): Built
	local pass = Products.pass(passKey)
	local name = if pass then pass.name else passKey
	local first: GuiButton? = nil
	local grid = section("Who is it for?", 1, string.format("Give %s to someone in this server.", name))
	cells(grid, 2, T.touch)
	first = Kit.button({
		text = "Back",
		variant = "secondary",
		size = "s",
		Size = UDim2.fromScale(1, 1),
		LayoutOrder = 0,
		Parent = grid,
	}, function()
		giving = nil
		rebuild()
	end)
	local others = {}
	for _, player in ipairs(Players:GetPlayers()) do
		if player ~= LocalPlayer then
			table.insert(others, player)
		end
	end
	table.sort(others, function(a: Player, b: Player)
		return string.lower(a.Name) < string.lower(b.Name)
	end)
	for index, player in ipairs(others) do
		-- (LPasses: the passes each player has, put on them by Services/PassService)
		local has = table.find(string.split(tostring(player:GetAttribute("LPasses") or ""), ","), passKey) ~= nil
		local button = Kit.button({
			text = if has then player.Name .. " has it" else player.Name,
			variant = "secondary",
			size = "s",
			upper = false,
			Size = UDim2.fromScale(1, 1),
			LayoutOrder = index,
			Parent = grid,
		}, function()
			GiftRequest:FireServer({ action = "gift", pass = passKey, userId = player.UserId })
			giving = nil
			rebuild()
		end)
		Kit.setEnabled(button, not has)
	end
	return {
		first = first,
		note = if #others == 0 then "Nobody else is here right now." else "",
	}
end

-- Lays the tab out. `rebuild` lays it out again (the friend list opens and closes in place).
function Premium.build(section: Section, profile: any, rebuild: () -> ()): Built
	if giving then
		return buildFriends(section, giving, rebuild)
	end
	local first = buildPacks(section, 1)
	local second = buildPasses(section, 2, profile, rebuild)
	return { first = first or second, note = "" }
end

return Premium
