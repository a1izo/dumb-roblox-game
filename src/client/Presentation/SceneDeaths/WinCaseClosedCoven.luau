-- Case Closed for the Coven (18.4 s; rebuilt 2026-12-23): every string on the board leads to one photo, and it is theirs.
-- They swap it, and politely hold the door while the whole office runs out to arrest the wrong person.
-- The acting, the cameras and what moves are the shot WinCaseClosedCoven (art/scripts/cinema/shots/win_case_closed_coven.py),
-- played in the office of the cutscene sets (maps/venues/sets/office.py); the faces on the photos and the sounds are here.
-- The "victim" of the scene is its star; the photo they put up is the match's own Ace (WinCuts.pair).

local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Shared = ReplicatedStorage:WaitForChild("Shared")
local NameUtil = require(Shared:WaitForChild("NameUtil"))
local Venues = require(Shared:WaitForChild("Venues"))
local WinCuts = require(Shared:WaitForChild("Cinema"):WaitForChild("WinCuts")) :: any
local WorldFont = require(Shared:WaitForChild("WorldFont"))

local SHOT = "WinCaseClosedCoven"
-- (as in win_case_closed_coven.py)
local ROOM = Venues.SETS + Vector3.new(120, 0, 70)
local OFF, UP, SET, D = 3.62, 4.95, 6.3, 6.9
local OPEN, SHAKE, H, CLICK = 9.12, 13.95, 15.2, 17.7
local AT_DOOR = { 10.44, 10.88, 11.32, 11.76, 12.2 }
local PAPER = Color3.fromRGB(126, 134, 146)
local SHADE = Color3.fromRGB(34, 34, 40)

local function build(ctx)
	local over = false
	table.insert(ctx.cleanups, function()
		over = true
	end)
	local folder = ctx.stage.folder

	-- The room's own lamps nearly out while this plays: or every wall is lit alike.
	local function dim(root: Instance, by: number, near: boolean)
		for _, item in ipairs(root:GetDescendants()) do
			local holder = item.Parent
			if item:IsA("Light") and holder and (holder:IsA("BasePart") or holder:IsA("Attachment")) then
				local at = if holder:IsA("Attachment") then holder.WorldPosition else holder.Position
				if not near or (at - ROOM).Magnitude < 45 then
					local was = item.Brightness
					item.Brightness = was * by
					table.insert(ctx.cleanups, function()
						item.Brightness = was
					end)
				end
			end
		end
	end
	for _, item in ipairs(workspace:GetChildren()) do
		if item ~= folder and not item:IsA("Terrain") and not folder:IsDescendantOf(item) then
			dim(item, 0.2, true)
		end
	end

	-- The double door of the set, shut, stands aside for the shot's own two leaves.
	for _, item in ipairs(workspace:GetDescendants()) do
		if item.Name == "OfficeDoor" and not item:IsDescendantOf(folder) then
			local parts = item:GetDescendants()
			table.insert(parts, item)
			for _, part in ipairs(parts) do
				if part:IsA("BasePart") and (part.Position - ROOM).Magnitude < 20 then
					local was = part.LocalTransparencyModifier
					part.LocalTransparencyModifier = 1
					table.insert(ctx.cleanups, function()
						part.LocalTransparencyModifier = was
					end)
				end
			end
		end
	end

	-- Who is on a photo: their Roblox head shot (a shadow where there is none), their name by hand on the white under it.
	local function face(model: Instance, userId: number?)
		local body = if model:IsA("BasePart") then model else model:FindFirstChildWhichIsA("BasePart", true)
		if not body or not body:IsA("BasePart") then
			return
		end
		local scale = body.Size.Y / 1.8
		local sheet = Instance.new("Part")
		sheet.Name = "Face"
		sheet.Size = Vector3.new(1.46, 1.76, 0.01) * scale
		sheet.Transparency = 1
		sheet.Anchored = true
		sheet.CanCollide = false
		sheet.CanQuery = false
		sheet.CanTouch = false
		sheet.CastShadow = false
		sheet.Parent = folder
		local g = Instance.new("SurfaceGui")
		g.Face = Enum.NormalId.Front
		g.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
		g.CanvasSize = Vector2.new(438, 528)
		g.LightInfluence = 1
		g.Parent = sheet
		local function frame(class: string, parent: Instance, props: { [string]: any }): any
			local item = Instance.new(class) :: any
			item.BorderSizePixel = 0
			for key, value in pairs(props) do
				item[key] = value
			end
			item.Parent = parent
			return item
		end
		local picture = frame("Frame", g, {
			BackgroundColor3 = PAPER,
			ClipsDescendants = true,
			Position = UDim2.fromOffset(27, 27),
			Size = UDim2.fromOffset(384, 396),
		})
		if userId and userId > 0 then
			local shot = frame("ImageLabel", picture, {
				BackgroundTransparency = 1,
				Image = string.format("rbxthumb://type=AvatarHeadShot&id=%d&w=420&h=420", userId),
				Position = UDim2.fromScale(0, 0.03),
				Size = UDim2.fromScale(1, 0.97),
			})
			task.spawn(function()
				ContentProvider:PreloadAsync({ shot })
			end)
		else
			for _, spec in ipairs({ { 0.5, 0.42, 0.36, 0.42 }, { 0.5, 1.02, 0.84, 0.66 } }) do
				local round = frame("Frame", picture, {
					AnchorPoint = Vector2.new(0.5, 0.5),
					BackgroundColor3 = SHADE,
					Position = UDim2.fromScale(spec[1], spec[2]),
					Size = UDim2.fromScale(spec[3], spec[4]),
				})
				local corner = Instance.new("UICorner")
				corner.CornerRadius = UDim.new(0.5, 0)
				corner.Parent = round
			end
		end
		local who = userId and Players:GetPlayerByUserId(userId)
		frame("TextLabel", g, {
			BackgroundTransparency = 1,
			FontFace = WorldFont.hand(),
			Position = UDim2.fromOffset(20, 430),
			Size = UDim2.fromOffset(398, 84),
			Text = if who then NameUtil.publicName(who) else "",
			TextColor3 = Color3.fromRGB(40, 38, 44),
			TextScaled = true,
		})
		ctx:during(0, ctx.length + 1, function()
			if body.Parent then
				-- (the pin stands out in front of the card)
				sheet.CFrame = body.CFrame * CFrame.new(0, 0, -body.Size.Z / 2 + 0.14 * scale)
				g.Enabled = body.Transparency < 1 and body.LocalTransparencyModifier < 1
			else
				g.Enabled = false
			end
		end)
	end

	-- (in the shot's order: theirs on the board, the one that takes its place, theirs again at the end)
	local photos = { ctx.victim, ctx.saluter, ctx.victim }
	local count = 0
	task.spawn(function()
		ShotPlayer.play(SHOT, {
			at = ctx.zero,
			cast = if ctx.victim then { victim = ctx.victim } else {},
			onProp = function(prop: string, model: Instance)
				if prop == "CasePhoto" then
					count += 1
					face(model, photos[count])
				elseif prop == "BankerLamp" then
					dim(model, 0.35, false)
				end
			end,
			stop = function()
				return over
			end,
		})
	end)

	local function sound(t: number, slot: string, options: { [string]: any }?)
		ctx:at(t, function()
			Sfx.play(slot, options)
		end)
	end
	-- (a long one, faded out at t1)
	local function until_(t0: number, t1: number, slot: string, options: { [string]: any }?, fade: number?)
		ctx:at(t0, function()
			local playing = Sfx.play(slot, options)
			if playing then
				table.insert(ctx.cleanups, function()
					playing:Destroy()
				end)
				ctx:atNow(t1, function()
					ctx:tween(playing, fade or 0.12, { Volume = 0 })
				end)
			end
		end)
	end
	local function step(t: number, volume: number)
		sound(t, "caseStep", { volume = volume, pitch = 0.94 + 0.14 * ((t * 7.3) % 1) })
	end
	until_(0, ctx.length - 0.4, "caseRain", { volume = 0.55 }, 0.35)
	-- (somebody passes outside; nobody comes in)
	for k, t in ipairs({ 0.62, 0.98, 1.34, 1.72, 2.1 }) do
		step(t, 0.75 - 0.12 * k)
	end
	sound(1.3, "caseString", { volume = 0.55 })
	sound(OFF, "casePhoto")
	sound(4.1, "casePaper", { volume = 0.4 })
	sound(UP, "casePin")
	sound(6, "casePaper", { volume = 0.35, pitch = 1.1 })
	sound(SET, "caseString", { volume = 0.8, pitch = 1.12 })
	sound(D, "caseSwitch")
	sound(7.55, "caseCrowd")
	sound(8.6, "caseShout")
	sound(OPEN, "caseOpen")
	-- the whole office on its feet
	until_(9.9, 11.9, "caseRush", nil, 0.9)
	for k = 0, 21 do
		local t = 9.7 + 0.13 * k
		step(t, 0.55 + 0.35 * math.sin(math.pi * k / 21))
	end
	for _, t in ipairs(AT_DOOR) do
		sound(t, "caseCoat", { volume = 0.7, pitch = 0.95 + 0.1 * ((t * 5.1) % 1) })
	end
	for _, t in ipairs({ 13.05, 13.22, 13.4 }) do
		step(t, 0.9)
	end
	sound(13.76, "caseShake")
	sound(SHAKE + 0.12, "caseCoat", { volume = 0.35 })
	for _, t in ipairs({ 14.75, 14.92, 15.08 }) do
		step(t, 0.7)
	end
	sound(H + 0.22, "caseShut")
	sound(15.85, "casePaper", { volume = 0.5 })
	sound(16.98, "caseString", { volume = 0.7, pitch = 1.25 })
	sound(CLICK, "caseSwitch", { pitch = 0.94 })
end

local cut = WinCuts.caseClosedCoven
return { length = cut.length, shot = cut.shot, room = true, build = build }
