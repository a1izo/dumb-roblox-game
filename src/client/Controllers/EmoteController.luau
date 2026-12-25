-- Emotes. The player asks the server, which checks the emote (owned, and allowed where the player is:
-- Shared/EmotePolicy) and keeps it on the body as the "Emote" attribute, with the server time it started
-- (Services/EmoteService); each client draws it on that character as one session (below), ending the one before,
-- and ends it when the server takes it off. A body seen later (a player who joins, one streamed in) picks its emote
-- up mid-way; a Specter's is drawn only for the other Specters. Moving stops an emote
-- (LocomotionController). A looping emote plays on a beat shared by every client (the server's clock), so
-- players doing the same dance move together, and Join in is just the same dance. Emotes with props hold them,
-- wear them or set them down while they play (Anim/EmoteProps: the Core models, plain parts until they are
-- imported). An emote with a sound in Shared/EmoteMedia plays it around the dancer while it lasts, a loop on the
-- same beat as the dance (others' can be muted in Settings; never in a meeting or a cutscene); one with a `face`
-- puts that drawn expression on the head while it plays (once the owner has uploaded it); some have an effect
-- round the body (EmoteFx).
--
-- A session is everything one emote put on one body: its pose track, props, sound, face and effect. It ends,
-- and takes all of them away at once, when the track ends (finished, moved, replaced), the server stops it (a
-- cutscene, the meeting), a stroll or a stance it belongs to ends, or the body goes. Starting another emote on
-- the same body ends the one before first, so nothing of it is left over.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ClipPlayer = require(Shared:WaitForChild("Anim"):WaitForChild("ClipPlayer"))
local Cosmetics = require(Shared:WaitForChild("Cosmetics"))
local Create = require(Shared:WaitForChild("Create"))
local EmoteInfo = require(Shared:WaitForChild("EmoteInfo"))
local EmoteMedia = require(Shared:WaitForChild("EmoteMedia"))
local EmoteProps = require(Shared:WaitForChild("Anim"):WaitForChild("EmoteProps"))
local ManualBook = require(Shared:WaitForChild("ManualBook"))
local ModelLibrary = require(Shared:WaitForChild("ModelLibrary"))
local Models = require(Shared:WaitForChild("Models"))
local Net = require(Shared:WaitForChild("Net"))
local Rarity = require(Shared:WaitForChild("Rarity"))
local Signal = require(Shared:WaitForChild("Signal"))

local LocomotionController = require(script.Parent.Parent.Anim.LocomotionController)
local PoseController = require(script.Parent.Parent.Anim.PoseController)
local Characters = require(script.Parent.Parent.Characters)
local ClientState = require(script.Parent.Parent.ClientState)
local EmoteFx = require(script.Parent.EmoteFx)
local EmoteCamera = require(script.Parent.Parent.Presentation.EmoteCamera)
local EmoteCinema = require(script.Parent.Parent.Presentation.EmoteCinema)
local Materialize = require(script.Parent.Parent.Presentation.Materialize)
local Vfx = require(script.Parent.Parent.Presentation.Vfx)
local Mixer = require(script.Parent.Parent.Audio.Mixer)
local Settings = require(script.Parent.Parent.UI.Core.Settings)

local EmoteRemote = Net.event("Emote")

local EmoteController = {}

-- Fired as (character, session) when an emote starts on a body, and (character, clip, reason) when it ends.
EmoteController.Started = Signal.new()
EmoteController.Ended = Signal.new()
-- Fired as (reason, clip) when the server turned down one of this player's emotes.
EmoteController.Refused = Signal.new()

-- How long a one-shot emote holds its last pose before easing back.
local HOLD = 0.6
local COLOUR = 0.48 -- how much colour is left on this screen while a showpiece plays (Vfx/Screen.colour; 1 all of it)
local vivid: string? = nil -- the last clip of this player's that was given its colour

export type Session = {
	character: Model,
	clip: string,
	started: number, -- os.clock() when it began here
	at: number?, -- server time it began (the server's)
	alive: boolean,
	joined: number?, -- the userId of the dancer it joined
	owned: boolean?, -- false: joined in on a dance this player does not own (the lobby lets anyone)
	from: string?, -- the emote whose press-to-do moment played it (EmoteInfo `context`)
	handle: PoseController.Handle?,
	camera: ((atOnce: boolean?) -> ())?, -- the camera's way back (Presentation/EmoteCinema, EmoteCamera)
	wisp: boolean?, -- ends in the wisp of dust it began with
	cleanups: { () -> () },
	connections: { RBXScriptConnection },
}

local sessions: { [Model]: Session } = {}

function EmoteController.play(emoteId: string)
	EmoteRemote:FireServer(emoteId)
end

-- The emote's press-to-do moment (Shared/EmoteInfo `context`), for this player's own emote.
function EmoteController.press()
	EmoteRemote:FireServer({ press = true })
end

-- Joins in on another player's looping dance, on its beat.
function EmoteController.joinIn(userId: number)
	EmoteRemote:FireServer({ join = userId })
end

-- The emote playing on a body now, if any.
function EmoteController.session(character: Model?): Session?
	return if character then sessions[character] else nil
end

-- Calls `done` once the clip stops playing on the character (it ended, was stopped, or the body went), or,
-- with `alive`, once that says it is over (a stroll lasts as long as its attribute). Only for things played
-- outside a session (the shop window's figure, an ending's pose): a session ends its parts itself.
export type Alive = (() -> boolean)?
local function watch(character: Model, clip: string, done: () -> (), alive: Alive)
	task.spawn(function()
		task.wait(0.3)
		while character.Parent and (if alive then alive() else PoseController.isPlaying(character, clip)) do
			task.wait(0.2)
		end
		done()
	end)
end

-- One prop of an emote: the Core model scaled to its size, or its stand-in part (a Roblox cylinder runs
-- along X, the models along Y: the stand-in is turned to match through its pivot). A prop whose hold is made
-- for a newer Core mesh (`core`) keeps its stand-in until that import is in.
local function build(spec: EmoteProps.Prop): Model
	local current = spec.core == nil or ModelLibrary.version("ModelsCore") >= spec.core
	local model = if current then ModelLibrary.get(spec.model) else nil
	if not model and not current and spec.fallback then
		model = ModelLibrary.get(spec.fallback)
	end
	-- Death's Manual to be opened comes rigged (its board and leaves turn), imported or part-built
	if spec.open ~= nil and spec.model == ManualBook.KEY then
		model = Models.grimoire()
	end
	if model then
		local _, size = model:GetBoundingBox()
		local biggest = math.max(size.X, size.Y, size.Z)
		if biggest > 0 then
			model:ScaleTo(model:GetScale() * spec.size / biggest)
		end
		return model
	end
	local holder = Create("Model", { Name = spec.model }) :: Model
	local part = Create("Part", {
		Size = spec.stand.size,
		Shape = (Enum.PartType :: any)[spec.stand.shape] or Enum.PartType.Block,
		Color = spec.stand.color,
		Material = Enum.Material.SmoothPlastic,
		Parent = holder,
	}) :: BasePart
	if spec.stand.shape == "Cylinder" then
		part.PivotOffset = CFrame.Angles(0, 0, math.rad(-90))
	elseif spec.mount == "floor" then
		part.PivotOffset = CFrame.new(0, -spec.stand.size.Y / 2, 0)
	end
	holder.PrimaryPart = part
	return holder
end
EmoteController.propModel = build

-- The floor under a body: what is really under the root (a step, a slope, a raised plinth), or 3 studs
-- down (where an R6 root's floor is) when nothing is found.
local function floorUnder(character: Model, root: BasePart): Vector3
	-- (in its own world: the game's, or a 3D view's for Your look)
	local world = character:FindFirstAncestorWhichIsA("WorldRoot")
	if not world then
		return root.Position - Vector3.new(0, 3, 0)
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character, workspace.CurrentCamera }
	local hit = world:Raycast(root.Position, Vector3.new(0, -8, 0), params)
	return if hit then hit.Position else root.Position - Vector3.new(0, 3, 0)
end

-- Where a prop goes on a body: a part's middle, or for "floor" the floor under the root, turned the way the
-- body faces.
local function placeOn(character: Model, mount: string, at: CFrame): (CFrame?, BasePart?)
	if mount == "floor" then
		local root = character:FindFirstChild("HumanoidRootPart")
		if not root or not root:IsA("BasePart") then
			return nil, nil
		end
		local look = root.CFrame.LookVector
		local yaw = math.atan2(-look.X, -look.Z)
		return CFrame.new(floorUnder(character, root)) * CFrame.Angles(0, yaw, 0) * at, nil
	end
	local part = character:FindFirstChild(mount)
	if not part or not part:IsA("BasePart") then
		return nil, nil
	end
	return part.CFrame * at, part
end

local function weld(model: Model, to: BasePart)
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			part.Anchored = false
			part.Massless = true
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			-- (a rigged Manual's board and leaves hang from its body on their own joints)
			if not part:FindFirstChild("ManualJoint") then
				Create("WeldConstraint", { Name = "Held", Part0 = to, Part1 = part, Parent = part })
			end
		end
	end
end

-- Lets go of a prop (it stays where it is, anchored).
local function loose(model: Model)
	for _, item in ipairs(model:GetDescendants()) do
		if item:IsA("WeldConstraint") and item.Name == "Held" then
			item:Destroy()
		elseif item:IsA("BasePart") then
			item.Anchored = true
			item.CanCollide = false
			item.CanQuery = false
			item.CanTouch = false
		end
	end
end

-- Runs fn(t) with t from 0 to 1 over `seconds`, then done().
local function over(seconds: number, fn: (number) -> (), done: () -> ())
	local value = Instance.new("NumberValue")
	value.Changed:Connect(fn)
	local tween = TweenService:Create(value, TweenInfo.new(seconds, Enum.EasingStyle.Linear), { Value = 1 })
	tween.Completed:Once(function()
		value:Destroy()
		done()
	end)
	tween:Play()
end

-- Puts an emote's props on the character for as long as the clip plays (Anim/EmoteProps: held in a hand,
-- worn, set on the floor; carried from hand to hand, thrown up and caught, stacked). Returns a function that
-- takes them away. `managed`: a session takes them away; otherwise they also go by themselves when the clip
-- stops (or `alive` says so). Your look uses it too. Every prop carries the attribute "DGEmote", so a copy of
-- the body (a cutscene's double) can leave them out.
function EmoteController.dress(character: Model, clip: string, alive: Alive, managed: boolean?): () -> ()
	local specs = EmoteProps.of(clip)
	if #specs == 0 then
		return function() end
	end
	local made: { Instance } = {}
	local gone = false
	-- A prop leaves the way it came: in the world it comes apart into nothing over a moment (never blinks out of
	-- being, the owner, 2026-10-25); in a view, or with motion turned down, it simply goes.
	local function letGo(item: Instance)
		if item:IsA("Model") and item:IsDescendantOf(workspace) and not Vfx.still() then
			Materialize.vanish(item, { seconds = 0.35, quiet = true, destroy = true })
		else
			item:Destroy()
		end
	end
	local function remove()
		if gone then
			return
		end
		gone = true
		for _, item in ipairs(made) do
			letGo(item)
		end
		table.clear(made)
	end
	-- Floor props stand in the world (or in the view's world for Your look), never in the body.
	local floorHolder: Instance = if character:IsDescendantOf(workspace)
		then workspace.CurrentCamera
		else (character.Parent or character)
	local function after(seconds: number?, fn: () -> ())
		if not seconds or seconds <= 0 then
			fn()
		else
			task.delay(seconds, function()
				if not gone and character.Parent and (alive == nil or alive()) then
					fn()
				end
			end)
		end
	end
	for _, spec in ipairs(specs) do
		local function put(at: CFrame, onFloor: boolean, mountAt: string?): Model?
			local cf, part = placeOn(character, mountAt or spec.mount, at)
			if not cf then
				return nil
			end
			local prop = build(spec)
			prop.Name = "EmoteProp"
			prop:SetAttribute("DGEmote", true)
			prop:PivotTo(cf)
			if onFloor or not part then
				loose(prop)
				prop.Parent = floorHolder
			else
				weld(prop, part)
				prop.Parent = character
			end
			table.insert(made, prop)
			-- (in the world, drawn in over a moment with a glint, never popped out of thin air: the owner, 2026-10-25)
			if character:IsDescendantOf(workspace) and not Vfx.still() then
				Materialize.appear(prop, { seconds = 0.3, quiet = true })
				local at = prop:GetPivot().Position
				Vfx.Emit.burst(at, {
					tex = "VfxFlare",
					color = Color3.fromRGB(240, 236, 226),
					size = { { 0, 0 }, { 0.3, 0.9 }, { 1, 0 } },
					life = 0.3,
					rot = { 0, 90 },
					bright = 1.2,
				}, 1)
			end
			-- Death's Manual opens in the hand
			if spec.open ~= nil and spec.model == ManualBook.KEY then
				local delay = spec.open - (spec.show or 0)
				if delay <= 0 then
					ManualBook.pose(prop, 1, 1)
				else
					after(delay, function()
						ManualBook.open(prop, 0.6)
					end)
				end
			end
			return prop
		end
		local stack = spec.stack
		if stack then
			local at = spec.at
			local copies: { Model } = {}
			for _, t in ipairs(stack.times) do
				local here = at
				local carry = stack.carry
				-- (a copy there from the start is simply there)
				if carry and t > 0 then
					-- in the hand first, then set down on its place
					after(math.max(0, t - carry.lead), function()
						local prop = put(carry.at, false, carry.mount)
						if not prop then
							return
						end
						after(math.min(carry.lead, t), function()
							local fromCf = prop:GetPivot()
							loose(prop)
							prop.Parent = floorHolder
							table.insert(copies, prop)
							over(0.15, function(u: number)
								local target = placeOn(character, "floor", here)
								if target and not gone then
									prop:PivotTo(fromCf:Lerp(target, u))
								end
							end, function()
								local target = placeOn(character, "floor", here)
								if target and not gone then
									prop:PivotTo(target)
								end
							end)
						end)
					end)
				else
					after(t, function()
						local prop = put(here, true)
						if prop then
							table.insert(copies, prop)
						end
					end)
				end
				at = at * stack.step
			end
			-- tumbling down: each copy falls off the one under it, the higher ones further, a quarter turn or
			-- three in the air, and lands flat on the floor (the same way on every screen for this player)
			if stack.topple then
				after(stack.topple, function()
					local seed = 0
					for i = 1, #character.Name do
						seed += string.byte(character.Name, i) * i
					end
					local random = Random.new(seed)
					local heading = random:NextNumber(0, math.pi * 2)
					for k, prop in ipairs(copies) do
						local from = prop:GetPivot()
						local _, size = prop:GetBoundingBox()
						local h = size.Y
						local base = copies[1]:GetPivot().Position
						local spread = heading + random:NextNumber(-0.6, 0.6)
						local reachOut = 0.3 + 0.42 * (k - 1) * random:NextNumber(0.7, 1.2)
						local land = base + Vector3.new(math.cos(spread) * reachOut, 0, math.sin(spread) * reachOut)
						local yaw = CFrame.Angles(0, random:NextNumber(0, math.pi * 2), 0)
						local turns = random:NextInteger(1, 3)
						local fromUp = from.Position - base
						over(0.28 + 0.06 * k, function(u: number)
							if gone then
								return
							end
							local fall = from.Position:Lerp(land, u)
							local y = base.Y + fromUp.Y * (1 - u * u)
							local spin = CFrame.Angles(u * turns * math.pi / 2, 0, 0)
							local turn = (from - from.Position):Lerp(yaw, u)
							prop:PivotTo(
								CFrame.new(Vector3.new(fall.X, y, fall.Z) + Vector3.new(0, h / 2, 0))
									* turn
									* spin
									* CFrame.new(0, -h / 2, 0)
							)
						end, function()
							if not gone then
								prop:PivotTo(CFrame.new(land) * yaw)
							end
						end)
					end
				end)
			end
			continue
		end
		after(spec.show, function()
			local prop = put(spec.at, spec.mount == "floor")
			if not prop then
				return
			end
			local mount, at = spec.mount, spec.at
			-- falling into place from above, tipped a little and levelling out as it comes down, then a thud
			local drop = spec.drop
			if drop then
				local home = prop:GetPivot()
				local tilt = CFrame.Angles(math.rad(10), 0, math.rad(-7))
				local level = CFrame.new()
				prop:PivotTo(home * tilt + Vector3.new(0, drop.height, 0))
				over(drop.time, function(t: number)
					if not gone then
						prop:PivotTo(home * tilt:Lerp(level, t) + Vector3.new(0, drop.height * (1 - t * t), 0))
					end
				end, function()
					if not gone then
						prop:PivotTo(home)
						if character:IsDescendantOf(workspace) then
							EmoteFx.thud(home, spec.size)
						end
					end
				end)
			end
			-- coming up out of the floor, slowing as it arrives (the effect makes the smoke it rises from)
			local rise = spec.rise
			if rise then
				local home = prop:GetPivot()
				prop:PivotTo(home - Vector3.new(0, rise.depth, 0))
				over(rise.time, function(t: number)
					if not gone then
						prop:PivotTo(home - Vector3.new(0, rise.depth * (1 - t) * (1 - t), 0))
					end
				end, function()
					if not gone then
						prop:PivotTo(home)
					end
				end)
			end
			-- sinking down through the floor, and gone
			local sink = spec.sink
			if sink then
				after(sink.at - (spec.show or 0), function()
					local from = prop:GetPivot()
					local _, size = prop:GetBoundingBox()
					over(sink.time, function(t: number)
						if not gone then
							prop:PivotTo(from - Vector3.new(0, (size.Y + 0.2) * t * t, 0))
						end
					end, function()
						local index = table.find(made, prop)
						if index then
							table.remove(made, index)
						end
						prop:Destroy()
					end)
				end)
			end
			for _, move in ipairs(spec.moves or {}) do
				after(move.at - (spec.show or 0), function()
					local toMount = move.mount or mount
					local fromCf = prop:GetPivot()
					loose(prop)
					over(0.18, function(t: number)
						local target = placeOn(character, toMount, move.to)
						if target and not gone then
							prop:PivotTo(fromCf:Lerp(target, t))
						end
					end, function()
						local target, part = placeOn(character, toMount, move.to)
						if target and not gone then
							prop:PivotTo(target)
							-- into a hand it goes with the body (a weld only moves it there); onto the floor it
							-- stays put in the world
							if part then
								weld(prop, part)
								prop.Parent = character
							else
								prop.Parent = floorHolder
							end
						end
					end)
					mount, at = toMount, move.to
				end)
			end
			for _, toss in ipairs(spec.tosses or {}) do
				after(toss.at - (spec.show or 0), function()
					local from = prop:GetPivot()
					loose(prop)
					over(toss.back - toss.at, function(t: number)
						local home = placeOn(character, mount, at)
						if home and not gone then
							local up = 4 * t * (1 - t) * toss.height
							-- spun in its own frame from where it left the hand
							prop:PivotTo(
								CFrame.new(from.Position:Lerp(home.Position, t) + Vector3.new(0, up, 0))
									* (from - from.Position)
									* CFrame.Angles(t * math.pi * 2 * toss.spin, 0, 0)
							)
						end
					end, function()
						local home, part = placeOn(character, mount, at)
						if home and part and not gone then
							prop:PivotTo(home)
							weld(prop, part)
						end
					end)
				end)
			end
			if spec.hide then
				after(spec.hide - (spec.show or 0), function()
					local index = table.find(made, prop)
					if index then
						table.remove(made, index)
					end
					letGo(prop)
				end)
			end
		end)
	end
	if not managed then
		local prepared = ClipPlayer.get(clip)
		if prepared and not prepared.loop and not alive then
			task.delay(prepared.length + HOLD, remove)
		end
		-- Moving stops the emote (and the props go with it).
		watch(character, clip, remove, alive)
	end
	return remove
end

-- Phases of a case in which emote sounds stay quiet: the briefing, the meeting and the vote (people are
-- talking), and the cutscenes.
local QUIET_PHASES = {
	Briefing = true,
	Meeting = true,
	Vote = true,
	Intro = true,
	Verdict = true,
	Outro = true,
	Reveal = true,
}

-- An emote's sound around the dancer, for as long as the emote plays: a loop starts where the dance is on the
-- shared beat (`phase` seconds in), so the music and the moves line up. The part a press of Y plays (`from`: the
-- clip the press was in) has its own (Shared/EmoteMedia.slot). Returns a function that stops it.
function EmoteController.sound(
	character: Model,
	clip: string,
	own: boolean,
	alive: Alive,
	managed: boolean?,
	phase: number?,
	from: string?
): () -> ()
	local item = Cosmetics.emote(clip)
	local slot = EmoteMedia.slot(clip, if item then item.emote else clip, from)
	local id = EmoteMedia.sound(slot)
	local volume, opening = EmoteMedia.level(slot)
	local root = character:FindFirstChild("HumanoidRootPart")
	if not id or not root then
		return function() end
	end
	if not own and Settings.get("emoteMusic") == false then
		return function() end
	end
	if ClientState.isParticipant() and (QUIET_PHASES[ClientState.phase()] or EmoteInfo.of(clip).loud) then
		return function() end
	end
	-- One emote sound a character at a time.
	local playing = root:FindFirstChild("EmoteSound")
	if playing then
		playing:Destroy()
	end
	local prepared = ClipPlayer.get(clip)
	local looped = prepared ~= nil and prepared.loop
	local sound = Instance.new("Sound")
	sound.Name = "EmoteSound"
	sound.SoundId = id
	sound.Volume = volume
	sound.Looped = looped
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	sound.RollOffMinDistance = 8
	sound.RollOffMaxDistance = EmoteMedia.RANGE
	sound.SoundGroup = Mixer.group("Music")
	sound.Parent = root
	local began = os.clock()
	local function start()
		if looped and phase and sound.TimeLength > opening then
			sound.TimePosition = opening + (phase + os.clock() - began) % (sound.TimeLength - opening)
		else
			sound.TimePosition = opening
		end
		sound:Play()
	end
	if sound.IsLoaded then
		start()
	else
		sound.Loaded:Once(start)
	end
	local gone = false
	local function stop()
		if not gone then
			gone = true
			sound:Destroy()
		end
	end
	if not managed then
		watch(character, clip, stop, alive)
	end
	return stop
end

-- Plays one cue on `parent`, cut short where it says so.
local function sounded(cue: EmoteMedia.Cue, parent: Instance): Sound
	local sound = Instance.new("Sound")
	sound.Name = "EmoteCue"
	sound.SoundId = cue.id
	sound.Volume = EmoteMedia.VOLUME * (cue.volume or 1)
	sound.PlaybackSpeed = cue.pitch or 1
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	sound.RollOffMinDistance = 6
	sound.RollOffMaxDistance = EmoteMedia.RANGE
	sound.SoundGroup = Mixer.group("Sfx")
	sound.Parent = parent
	sound.Ended:Once(function()
		sound:Destroy()
	end)
	sound.TimePosition = cue.start or 0
	sound:Play()
	if cue.till then
		task.delay(cue.till, function()
			if sound.Parent then
				-- (a short fade: a clip cut dead clicks)
				TweenService:Create(sound, TweenInfo.new(0.08), { Volume = 0 }):Play()
				task.wait(0.1)
				sound:Destroy()
			end
		end)
	end
	return sound
end

-- Whether a cue is heard on this turn of a loop (0 the first).
local function due(cue: EmoteMedia.Cue, turn: number): boolean
	if cue.once then
		return turn == 0
	end
	return cue.every == nil or turn % cue.every == 0
end

-- Fired as (character, clip, cue index, sound) each time one of an emote's sound cues goes off (for checks).
EmoteController.CueFired = Signal.new()

-- An emote's sound cues (Shared/EmoteMedia CUES) round the dancer, each at its moment of the clip counted from
-- where the emote is (`phase` seconds in when it started here), again on every turn of a loop, for as long as
-- `alive` says. The same quiet rules as the music; a loud cue is never heard in a case, an `own` one only by the
-- dancer. Returns a function that stops them (and any still sounding).
function EmoteController.cues(
	character: Model,
	clip: string,
	own: boolean,
	alive: () -> boolean,
	phase: number?
): () -> ()
	local list = EmoteMedia.cues(clip)
	local root = character:FindFirstChild("HumanoidRootPart")
	if #list == 0 or not root then
		return function() end
	end
	if not own and Settings.get("emoteMusic") == false then
		return function() end
	end
	local participant = ClientState.isParticipant()
	if participant and QUIET_PHASES[ClientState.phase()] then
		return function() end
	end
	local prepared = ClipPlayer.get(clip)
	local length = if prepared then prepared.length else 0
	local looped = prepared ~= nil and prepared.loop and length > 0
	local began = os.clock() - (phase or 0) -- when the clip's own 0 s was, here
	local again = false -- anything left to hear after a loop's first turn
	for _, cue in ipairs(list) do
		again = again or not cue.once
	end
	local sounding: { Sound } = {}
	local gone = false
	local function fire(index: number, cue: EmoteMedia.Cue)
		if (cue.own and not own) or (cue.loud and participant) then
			return
		end
		local sound = sounded(cue, root)
		table.insert(sounding, sound)
		sound.Destroying:Once(function()
			local place = table.find(sounding, sound)
			if place and not gone then
				table.remove(sounding, place)
			end
		end)
		EmoteController.CueFired:Fire(character, clip, index, sound)
	end
	task.spawn(function()
		local turn = 0
		while not gone do
			for index, cue in ipairs(list) do
				local moment = began + turn * length + cue.at
				-- (a cue already behind where the emote started here is skipped, not played late)
				if due(cue, turn) and moment >= began + (phase or 0) - 0.05 then
					local wait = moment - os.clock()
					if wait > 0 then
						task.wait(wait)
					end
					if gone or not alive() or not character.Parent then
						return
					end
					fire(index, cue)
				end
			end
			if not looped or not again then
				return
			end
			turn += 1
		end
	end)
	return function()
		gone = true
		for _, sound in ipairs(sounding) do
			sound:Destroy()
		end
		table.clear(sounding)
	end
end

-- Puts an emote's face (a drawn expression, Shared/EmoteMedia FACES) on the head while it plays; the head's
-- own face comes back after. Nothing while that face has no picture, or on a head with no face decal.
-- Returns a function that puts the own face back.
function EmoteController.face(character: Model, clip: string, alive: Alive, managed: boolean?): () -> ()
	local item = Cosmetics.emote(clip)
	local id = EmoteMedia.face(if item then item.face else nil)
	local head = character:FindFirstChild("Head")
	local decal = if head then head:FindFirstChild("face") else nil
	if not id or not decal or not decal:IsA("Decal") then
		return function() end
	end
	if decal:GetAttribute("OwnFace") == nil then
		decal:SetAttribute("OwnFace", decal.Texture)
	end
	local token = ((decal:GetAttribute("EmoteFace") :: number?) or 0) + 1
	decal:SetAttribute("EmoteFace", token)
	decal.Texture = id
	-- (an avatar's own painted head, Services/DynamicHeads: its picture put away on this screen while the drawn face
	-- shows on its see-through decal, so the two faces never show at once)
	local painted = head:GetAttribute("LHeadTexture")
	if type(painted) == "string" and head:IsA("MeshPart") then
		head.TextureID = ""
		decal.Transparency = 0
	end
	local done = false
	local function undo()
		if done then
			return
		end
		done = true
		-- (a later emote's face stays; it puts the own face back itself)
		if decal.Parent and decal:GetAttribute("EmoteFace") == token then
			decal.Texture = (decal:GetAttribute("OwnFace") :: string?) or decal.Texture
			decal:SetAttribute("OwnFace", nil)
			if type(painted) == "string" and head and head:IsA("MeshPart") then
				head.TextureID = painted
				decal.Transparency = 1
			end
		end
	end
	if not managed then
		watch(character, clip, undo, alive)
	end
	return undo
end

-- An emote's effect round the body (EmoteFx) for as long as it plays (`phase`: seconds into the clip it started
-- at here, for a loop on the shared beat). Returns a function that clears it.
function EmoteController.effect(
	character: Model,
	clip: string,
	preview: boolean?,
	managed: boolean?,
	phase: number?
): () -> ()
	local clear = EmoteFx.play(character, clip, preview, phase)
	local done = false
	local function stop()
		if not done then
			done = true
			clear()
		end
	end
	if not managed then
		watch(character, clip, stop)
	end
	return stop
end

-- An emote's sound for the shop's preview, its music and its moves' own (Shared/EmoteCues): heard as it is (no
-- distance), for `seconds`. Returns a function that stops it.
function EmoteController.previewSound(clip: string, seconds: number): () -> ()
	local playing: { Sound } = {}
	local id = EmoteMedia.sound(clip)
	if id then
		local sound = Instance.new("Sound")
		sound.Name = "EmotePreview"
		sound.SoundId = id
		local volume, opening = EmoteMedia.level(clip)
		sound.Volume = volume
		sound.SoundGroup = Mixer.group("Music")
		sound.Parent = SoundService
		sound.TimePosition = opening
		sound:Play()
		table.insert(playing, sound)
	end
	local gone = false
	local function stop()
		if not gone then
			gone = true
			for _, sound in ipairs(playing) do
				sound:Destroy()
			end
			table.clear(playing)
		end
	end
	local prepared = ClipPlayer.get(clip)
	local length = if prepared then prepared.length else 0
	local turns = if prepared and prepared.loop and length > 0 then math.ceil(seconds / length) else 1
	for _, cue in ipairs(EmoteMedia.cues(clip)) do
		for turn = 0, turns - 1 do
			local at = turn * length + cue.at
			if at < seconds and due(cue, turn) then
				task.delay(at, function()
					if not gone then
						table.insert(playing, sounded(cue, SoundService))
					end
				end)
			end
		end
	end
	task.delay(seconds, stop)
	return stop
end

-- Sessions ---------------------------------------------------------------------------------------------------

local function finish(session: Session, reason: string)
	if not session.alive then
		return
	end
	session.alive = false
	if sessions[session.character] == session then
		sessions[session.character] = nil
	end
	for _, connection in ipairs(session.connections) do
		connection:Disconnect()
	end
	for _, cleanup in ipairs(session.cleanups) do
		task.spawn(cleanup)
	end
	local handle = session.handle
	if handle and handle.playing() then
		handle.stop(0.3, reason)
	end
	local camera = session.camera
	if camera then
		-- (gliding back when the emote ends by itself; at once when the player moved off, or the body went)
		camera(reason ~= "finished" and reason ~= "replaced")
	end
	if session.wisp and reason ~= "replaced" and reason ~= "gone" and session.character.Parent then
		EmoteFx.wisp(session.character)
	end
	-- This player walked out of an emote the server started: it forgets it (no Join in on a dance that stopped).
	if
		session.at
		and (reason == "moved" or reason == "stopped")
		and session.character == Players.LocalPlayer.Character
	then
		EmoteRemote:FireServer({ ended = true })
	end
	EmoteController.Ended:Fire(session.character, session.clip, reason)
end

-- Ends whatever emote a body is in (reason: "replaced", "stopped", "server", "stroll", "stance", "gone"...).
function EmoteController.stopOn(character: Model, reason: string?)
	local session = sessions[character]
	if session then
		finish(session, reason or "stopped")
	end
end

export type StartOptions = {
	pose: boolean?, -- false: the body is posed by someone else (a stroll's walk, a stance), only the rest is put on
	at: number?, -- the server time it began (a one-shot catches up with it)
	catchUp: number?, -- how far a one-shot may catch up (seconds; a beat by default, all of it for a rally)
	mask: string?, -- "upper": the waist up only (PoseController)
	own: boolean?, -- this player's own body (their emote music plays whatever the setting)
	joined: number?,
	owned: boolean?,
	from: string?,
	silent: boolean?, -- no music, no cues (a stance: it is how you stand)
}

-- Starts an emote on a body as one session (ending the one before). Returns the session.
function EmoteController.start(character: Model, clip: string, options: StartOptions?): Session
	local opts: StartOptions = options or {}
	EmoteController.stopOn(character, "replaced")
	local session: Session = {
		character = character,
		clip = clip,
		started = os.clock(),
		at = opts.at,
		alive = true,
		joined = opts.joined,
		owned = opts.owned,
		from = opts.from,
		cleanups = {},
		connections = {},
	}
	sessions[character] = session
	local function alive(): boolean
		return session.alive
	end
	local prepared = ClipPlayer.get(clip)
	local phase: number? = nil
	if prepared and prepared.loop and prepared.length > 0 then
		-- the shared beat: everyone doing this dance is at the same place in it
		phase = workspace:GetServerTimeNow() % prepared.length
	elseif prepared and opts.at then
		-- a one-shot catches up a little with when it began (never more than a beat, unless told)
		phase = math.clamp(workspace:GetServerTimeNow() - opts.at, 0, opts.catchUp or 0.25)
	end
	if opts.pose ~= false and prepared then
		session.handle = PoseController.play(character, clip, {
			emote = true,
			fadeIn = 0.2,
			fadeOut = 0.35,
			duration = if prepared.loop then nil else math.max(0.1, prepared.length + HOLD - (phase or 0)),
			phase = phase,
			mask = opts.mask,
			onEnd = function(reason: string)
				finish(session, reason)
			end,
		})
	end
	table.insert(session.cleanups, EmoteController.dress(character, clip, alive, true))
	if not opts.silent then
		local own = opts.own == true
		table.insert(
			session.cleanups,
			EmoteController.sound(
				character,
				clip,
				own,
				alive,
				true,
				if prepared and prepared.loop then phase else nil,
				opts.from
			)
		)
		table.insert(session.cleanups, EmoteController.cues(character, clip, own, alive, phase))
	end
	table.insert(session.cleanups, EmoteController.face(character, clip, alive, true))
	table.insert(
		session.cleanups,
		EmoteController.effect(character, clip, false, true, if prepared and prepared.loop then phase else nil)
	)
	table.insert(
		session.connections,
		character.Destroying:Once(function()
			finish(session, "gone")
		end)
	)
	-- Every emote begins and ends in a wisp of dust (a stance does not: it is how you stand).
	if not opts.silent then
		session.wisp = true
		EmoteFx.wisp(character)
	end
	-- This player's own showpiece in full colour, for as long as it lasts (outside a case: a place's grade drains the lobby to
	-- near grey, and the effect with it).
	if
		opts.own
		and not opts.silent
		and character == Players.LocalPlayer.Character
		and not ClientState.isParticipant()
		and not ClientState.isWatching()
		-- (a press-to-do branch keeps the colour of the emote it came from: it has no tier of its own)
		and (Rarity.rank(EmoteInfo.of(clip).rarity) >= 3 or (opts.from ~= nil and opts.from == vivid))
	then
		vivid = clip
		table.insert(session.cleanups, Vfx.Screen.colour(COLOUR))
	end
	-- This player's own showpiece: a Godhood emote's private cutscene, timed to the clip (Presentation/
	-- EmoteCinema), or else the camera turning round them (Presentation/EmoteCamera).
	if opts.pose ~= false and opts.own and character == Players.LocalPlayer.Character then
		if prepared and not prepared.loop and EmoteCinema.wants(clip) then
			local zero = workspace:GetServerTimeNow() - (phase or 0)
			session.camera = EmoteCinema.start(character, clip, zero, prepared.length)
		end
		if not session.camera and EmoteCamera.wants(clip) then
			local seconds = if prepared and not prepared.loop then prepared.length + HOLD else math.huge
			session.camera = EmoteCamera.start(character, seconds, clip)
		end
	end
	EmoteController.Started:Fire(character, session)
	return session
end

-- Walks this player's own body to a spot and turns it to face a point (a duo's spot, a place in a group's
-- formation; the server checks it got there in time). A move key pressed meanwhile takes the walk back.
function EmoteController.walkTo(to: Vector3, face: Vector3?, seconds: number?)
	local character = Players.LocalPlayer.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not character or not humanoid or not root or not root:IsA("BasePart") then
		return
	end
	EmoteController.stopOn(character, "moved")
	humanoid:MoveTo(to)
	local connection: RBXScriptConnection
	connection = humanoid.MoveToFinished:Connect(function(reached: boolean)
		connection:Disconnect()
		if reached and face and root.Parent then
			local flat = Vector3.new(face.X, root.Position.Y, face.Z)
			if (flat - root.Position).Magnitude > 0.1 then
				root.CFrame = CFrame.lookAt(root.Position, flat)
			end
		end
	end)
	task.delay((seconds or 4) + 0.5, function()
		if connection.Connected then
			connection:Disconnect()
		end
	end)
end

local function onEmote(payload)
	if type(payload) ~= "table" then
		return
	end
	if type(payload.refused) == "string" then
		EmoteController.Refused:Fire(payload.refused, payload.emote)
		return
	end
	-- Joining a dance: this player walks to their place beside the dancer, or in a group's formation, first.
	local walk = payload.walk
	if type(walk) == "table" and typeof(walk.to) == "Vector3" then
		EmoteController.walkTo(
			walk.to,
			if typeof(walk.face) == "Vector3" then walk.face else nil,
			tonumber(walk.seconds)
		)
	end
end

-- The emote the server keeps on a body (the "Emote" attribute: "clip;at;mask;joined;owned;from"), or nil.
type Kept = { clip: string, at: number, mask: string?, joined: number?, owned: boolean?, from: string? }
local function decode(value: any): Kept?
	if type(value) ~= "string" then
		return nil
	end
	local fields = string.split(value, ";")
	local clip, at = fields[1], tonumber(fields[2])
	if not clip or clip == "" or not at then
		return nil
	end
	return {
		clip = clip,
		at = at,
		mask = if fields[3] == "upper" then "upper" else nil,
		joined = tonumber(fields[4] or ""),
		owned = if fields[5] == "0" then false else nil,
		from = if fields[6] ~= nil and fields[6] ~= "" then fields[6] else nil,
	}
end

-- Draws the server's emote on a body: when it changes, and when the body comes into view with one going (a loop on
-- its shared beat, a one-shot from where it has got to; one already over is left). The server taking it off ends
-- the session it drew (a cutscene, the meeting, a stop, the player walking out of it).
local function watchEmote(character: Model)
	local drawn: Session? = nil
	local function changed(late: boolean)
		local kept = decode(character:GetAttribute("Emote"))
		if not kept then
			local session = drawn
			drawn = nil
			if session and session.alive and sessions[character] == session then
				EmoteController.stopOn(character, "server")
				PoseController.stopEmotes(character, "server")
			end
			return
		end
		local prepared = ClipPlayer.get(kept.clip)
		if not prepared then
			return
		end
		if not prepared.loop and workspace:GetServerTimeNow() > kept.at + prepared.length + HOLD then
			return -- (a one-shot that has run its course: nothing to draw)
		end
		-- (a Specter is unseen by the living: its emote would give it away)
		local mine = Players.LocalPlayer.Character
		if character:GetAttribute("Specter") ~= nil and not (mine and mine:GetAttribute("Specter") ~= nil) then
			return
		end
		PoseController.stopEmotes(character, "replaced")
		drawn = EmoteController.start(character, kept.clip, {
			at = kept.at,
			-- (a body seen mid-way catches all the way up with its one-shot; a fresh one only a beat)
			catchUp = if late then math.huge else nil,
			mask = kept.mask,
			own = Players:GetPlayerFromCharacter(character) == Players.LocalPlayer,
			joined = kept.joined,
			owned = kept.owned,
			from = kept.from,
		})
	end
	character:GetAttributeChangedSignal("Emote"):Connect(function()
		changed(false)
	end)
	changed(true)
end

-- A stroll (the server's "Stroll" attribute; LocomotionController walks the body in it) is a session that
-- lasts as long as the attribute: its props, face and sound.
local function watchStrolls(character: Model)
	local function changed()
		local clip = character:GetAttribute("Stroll")
		local now = sessions[character]
		-- (a Specter is unseen by the living: its stroll's props and sound would give it away)
		local mine = Players.LocalPlayer.Character
		local hidden = character:GetAttribute("Specter") ~= nil and not (mine and mine:GetAttribute("Specter") ~= nil)
		if type(clip) ~= "string" or hidden then
			if now and EmoteInfo.of(now.clip).stroll then
				EmoteController.stopOn(character, "stroll")
			end
			return
		end
		PoseController.stopEmotes(character, "replaced")
		EmoteController.start(character, clip, {
			pose = false,
			own = Players:GetPlayerFromCharacter(character) == Players.LocalPlayer,
		})
	end
	character:GetAttributeChangedSignal("Stroll"):Connect(changed)
	changed()
end

-- A body sitting down at the war table (the server's "Seat" attribute, Shared/Seating): a breath of dust shaken off
-- the chair as the weight lands (the shop overhaul's seats, the owner's Q32; nothing on low graphics).
local function watchSeats(character: Model)
	local was = character:GetAttribute("Seat")
	character:GetAttributeChangedSignal("Seat"):Connect(function()
		local now = character:GetAttribute("Seat")
		local root = character:FindFirstChild("HumanoidRootPart")
		if now ~= nil and was == nil and root and root:IsA("BasePart") then
			task.delay(0.35, function()
				if character:GetAttribute("Seat") ~= nil and root.Parent then
					EmoteFx.thud(CFrame.new(floorUnder(character, root)), 2.6)
				end
			end)
		end
		was = now
	end)
end

function EmoteController.init()
	EmoteRemote.OnClientEvent:Connect(onEmote)
	Characters.each(watchEmote)
	Characters.each(watchStrolls)
	Characters.each(watchSeats)
	-- A stance settled into holds its props and wears its face (no sound: it is how you stand) until it ends.
	LocomotionController.Settled:Connect(function(character: Model, clip: string)
		EmoteController.start(character, clip, { pose = false, silent = true })
	end)
	LocomotionController.Unsettled:Connect(function(character: Model, clip: string)
		local session = sessions[character]
		if session and session.clip == clip and session.handle == nil then
			EmoteController.stopOn(character, "stance")
		end
	end)
end

return EmoteController
