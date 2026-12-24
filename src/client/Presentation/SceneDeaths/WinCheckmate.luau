-- Checkmate (18.4 s; rebuilt 2026-12-23): every piece they move on the little board moves a giant one in the dark, and the last
-- touch closes the ring round the one who sat opposite.
-- The acting, the cameras and what moves are the shot WinCheckmate (art/scripts/cinema/shots/win_checkmate.py), played in the
-- hall of the cutscene sets (maps/venues/sets/hall.py); the lamp's light, the dust and the sounds are here.
-- The "victim" of the scene is its star; the one opposite is the match's own Diavolo (WinCuts.pair).

local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Sfx = require(script.Parent.Parent.Parent.Audio.Sfx)
local ShotPlayer = require(script.Parent.Parent.ShotPlayer)
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Venues = require(Shared:WaitForChild("Venues"))
local Vfx = require(script.Parent.Parent.Vfx)
local WinCuts = require(Shared:WaitForChild("Cinema"):WaitForChild("WinCuts")) :: any

local SHOT = "WinCheckmate"
-- (as in win_checkmate.py: the moves, the giants' way and when, the other one's flight, the king)
local ROOM = Venues.SETS + Vector3.new(720, 0, 0)
local TICKS = { 2.4, 7.2, 10.12, 12.95 }
local GRINDS = { { 2.85, 4.7, 9, 6, 9, -12 }, { 7.3, 8.7, -9, 6, -9, -12 }, { 13.1, 13.78, 21, -18, 3, -18 } }
local DROP, FELL = 10.3, 10.62
local RISE, FLOOR, RUN, STOP, TIP, KNEES = 10.6, 11.1, 12.1, 13.72, 15.75, 16.78
local WARM = Color3.fromRGB(255, 208, 148)
local DUST = Color3.fromRGB(150, 146, 150)
local MOUTH = 8.75 -- how far under the lamp's middle its shade opens

local function build(ctx)
	local over = false
	table.insert(ctx.cleanups, function()
		over = true
	end)
	-- (the hall's mist thickens into a blue wall by the middle of the scene: none of it while this plays)
	for _, item in ipairs(workspace:GetDescendants()) do
		if item:IsA("ParticleEmitter") and item.Parent and item.Parent:IsA("BasePart") then
			local at = (item.Parent :: BasePart).Position - ROOM
			if item.Enabled and math.abs(at.X) < 45 and math.abs(at.Z) < 65 and math.abs(at.Y) < 60 then
				item.Enabled = false
				item:Clear()
				table.insert(ctx.cleanups, function()
					item.Enabled = true
				end)
			end
		end
	end
	task.spawn(function()
		ShotPlayer.play(SHOT, {
			at = ctx.zero,
			cast = { victim = ctx.victim, ["agent:1"] = ctx.saluter },
			onProp = function(prop: string, model: Instance)
				-- (in the black before the scene: the little king stood white for its first second)
				task.spawn(function()
					ContentProvider:PreloadAsync({ model })
				end)
				if prop ~= "DuelLamp" then
					return
				end
				local body = if model:IsA("BasePart") then model else model:FindFirstChildWhichIsA("BasePart", true)
				if body and body:IsA("BasePart") then
					local at = Instance.new("Attachment")
					at.CFrame = CFrame.new(0, -MOUTH, 0) * CFrame.Angles(-math.pi / 2, 0, 0)
					at.Parent = body
					local spot = Instance.new("SpotLight")
					spot.Face = Enum.NormalId.Front
					spot.Angle = 96
					spot.Range = 22
					spot.Brightness = 0.95
					spot.Color = WARM
					spot.Shadows = true
					spot.Parent = at
				end
			end,
			stop = function()
				return over
			end,
		})
	end)

	local function puff(x: number, z: number, count: number, size: number, speed: number)
		Vfx.Emit.burst(ROOM + Vector3.new(x, 0.3, z), {
			tex = "VfxDust",
			color = DUST,
			size = { { 0, size * 0.4 }, { 1, size * 1.7 } },
			alpha = { { 0, 0.72 }, { 1, 1 } },
			life = { 0.7, 1.6 },
			speed = { speed * 0.4, speed },
			drag = 4,
			spread = 85,
			rot = { 0, 360 },
			light = 0,
			lit = 1,
		}, count)
	end
	-- (round a giant's foot)
	local function ring(x: number, z: number, count: number, size: number, speed: number)
		for k = 0, 7 do
			local a = k * math.pi / 4
			puff(x + 2.7 * math.cos(a), z + 2.7 * math.sin(a), count, size, speed)
		end
	end
	for _, g in ipairs(GRINDS) do
		local t = g[1]
		while t < g[2] do
			local u = (t - g[1]) / (g[2] - g[1])
			ctx:at(t, function()
				local x, z = g[3] + (g[5] - g[3]) * u, g[4] + (g[6] - g[4]) * u
				puff(x - 2, z, 2, 1.4, 4)
				puff(x + 2, z, 2, 1.4, 4)
			end)
			t += 0.12
		end
		ctx:at(g[2], function()
			ring(g[5], g[6], 2, 1.6, 7)
		end)
	end
	ctx:at(FELL, function()
		ring(9, -6, 5, 2.4, 13)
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
	until_(0, ctx.length - 0.4, "duelHall", nil, 0.35)
	for k, t in ipairs(TICKS) do
		sound(t - 0.03, "duelTick", { pitch = 1.06 - 0.03 * k })
	end
	for k, g in ipairs(GRINDS) do
		until_(g[1], g[2], "duelGrind", { pitch = if k == 3 then 1.15 else 0.95 }, 0.1)
		sound(g[2] - 0.02, "duelStop", { pitch = if k == 3 then 0.85 else 1 })
		sound(g[2], "duelRattle", { volume = 0.18 })
	end
	sound(DROP - 0.02, "duelAir")
	sound(FELL - 0.02, "duelSlam")
	sound(FELL - 0.02, "duelBoom")
	sound(FELL + 0.02, "duelRattle", { pitch = 0.95 })
	sound(FELL + 0.1, "caseGasp", { volume = 0.55 })
	sound(RISE + 0.36, "duelChair")
	for _, t in ipairs({ FLOOR, 11.36, 11.66, RUN, 12.34, 12.55, 12.76, 12.97, 13.18, 13.38, 13.56 }) do
		sound(t, "duelStep", { volume = 0.8, pitch = 0.95 + 0.1 * ((t * 7.3) % 1) })
	end
	sound(STOP, "bodyFall", { volume = 0.5 })
	sound(TIP + 0.38, "duelKing")
	sound(KNEES, "bodyFall", { volume = 0.35 })
	sound(KNEES + 0.1, "duelEnd")
end

local cut = WinCuts.checkmate
return { length = cut.length, shot = cut.shot, room = true, build = build }
