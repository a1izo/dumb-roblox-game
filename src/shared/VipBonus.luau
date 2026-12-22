--!strict
-- VIP's 1.5x XP and Reál (the owner, 2026-11-30; what it covers, 2026-12-01): on what a case pays (the match reward,
-- Services/RewardService) and on the quests it finishes (Progression/ProgressRules). Not on achievements, the daily
-- streak, the emote collection's bonuses or the training reward. The results show it as one line.

local VipBonus = {}

VipBonus.MULTIPLIER = 1.5
VipBonus.LABEL = "VIP x1.5"

export type Line = { label: string, coins: number, xp: number }

-- What VIP adds on top of these (whole numbers, halves up).
function VipBonus.extra(coins: number, xp: number): (number, number)
	local more = VipBonus.MULTIPLIER - 1
	return math.floor(coins * more + 0.5), math.floor(xp * more + 0.5)
end

-- Puts a bonus on the results' one VIP line, which goes to the end: under everything it has multiplied so far.
function VipBonus.addLine(lines: { Line }, coins: number, xp: number)
	for index, line in ipairs(lines) do
		if line.label == VipBonus.LABEL then
			table.remove(lines, index)
			coins += line.coins
			xp += line.xp
			break
		end
	end
	if coins ~= 0 or xp ~= 0 then
		table.insert(lines, { label = VipBonus.LABEL, coins = coins, xp = xp })
	end
end

return VipBonus
