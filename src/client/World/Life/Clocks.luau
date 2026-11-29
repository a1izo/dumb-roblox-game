--!strict
-- The small wall clocks in HQ and the campus keep time (graphics plan, phase 13, the clocks that were baked into the
-- meshes): SceneBuilder makes each clock's two hands as parts of their own ("Dial" with an "Hour" and a "Minute" hand,
-- tagged LMapWallClock) and this turns them. The time is a plausible night and the same on every client (a server
-- time, LifePatterns.clockMinutes), a game minute every ten seconds. Only the clocks near the camera are kept right;
-- the rest are put straight when the camera comes by. Under Reduce motion the hands stand where they were built.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local LifePatterns = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("LifePatterns"))
local Util = require(script.Parent.Util)

local Clocks = {}

local TAG = "LMapWallClock"
local REACH = 70 -- studs from the camera within which a clock is kept running
local EVERY = 0.5 -- seconds between turns of the hands (a step of the minute hand is a twentieth of a degree)

type Item = { dial: BasePart, hour: BasePart, minute: BasePart, builtHour: CFrame, builtMinute: CFrame }

local function place(dial: BasePart, hand: BasePart, angle: number)
	local reach = (hand:GetAttribute("Reach") :: number?) or 0
	local lift = (hand:GetAttribute("Lift") :: number?) or 0.05
	hand.CFrame = dial.CFrame * CFrame.Angles(0, 0, angle) * CFrame.new(0, reach, -lift)
end

function Clocks.build(index: Util.Index, _mapId: string): Util.Built?
	local items: { Item } = {}
	for _, model in ipairs(CollectionService:GetTagged(TAG)) do
		if model:IsA("Model") and index.map:IsAncestorOf(model) then
			local dial = model:FindFirstChild("Dial")
			local hour = model:FindFirstChild("Hour")
			local minute = model:FindFirstChild("Minute")
			if
				dial
				and dial:IsA("BasePart")
				and hour
				and hour:IsA("BasePart")
				and minute
				and minute:IsA("BasePart")
			then
				table.insert(items, {
					dial = dial,
					hour = hour,
					minute = minute,
					builtHour = hour.CFrame,
					builtMinute = minute.CFrame,
				})
			end
		end
	end
	if #items == 0 then
		return nil
	end
	local last = -math.huge
	local moved = false
	return {
		step = function(env: Util.Env)
			if env.reduced then
				if moved then
					moved = false
					for _, item in ipairs(items) do
						item.hour.CFrame = item.builtHour
						item.minute.CFrame = item.builtMinute
					end
				end
				return
			end
			if env.now - last < EVERY then
				return
			end
			last = env.now
			local hourAngle, minuteAngle =
				LifePatterns.handAngles(LifePatterns.clockMinutes(workspace:GetServerTimeNow()))
			for _, item in ipairs(items) do
				if item.dial.Parent and (item.dial.Position - env.eye).Magnitude <= REACH then
					moved = true
					place(item.dial, item.hour, hourAngle)
					place(item.dial, item.minute, minuteAngle)
				end
			end
		end,
		destroy = function()
			for _, item in ipairs(items) do
				if item.hour.Parent then
					item.hour.CFrame = item.builtHour
					item.minute.CFrame = item.builtMinute
				end
			end
		end,
	}
end

local kind: Util.Kind = { name = "clocks", maps = { "TaskForceHQ", "UniversityCampus" }, build = Clocks.build }
return kind
