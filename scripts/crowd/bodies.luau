-- Counts bodies of the Tokyo crowd standing in each other, arms and all: steps the bundle's CrowdSim over the real walk
-- graph with the scramble's lamps going round, as watch.luau does, and tests every two bodies near each other as the
-- boxes they are (an R6 body is 4 studs across its arms and 1 deep, turned the way it faces). How to run: watch.luau.
--   require(root.Tools.bodies)(root, 1, 120)   -- seed, seconds
-- "touching" is the number of pairs in each other at any moment, on average; "deep" those by more than half a stud.

local ACROSS, DEEP = 1.95, 0.5 -- half a body's width and depth
local DT = 1 / 30

-- How far two bodies are in each other (0 when they are apart): the least of the boxes' overlaps along their four sides.
local function inside(a, b): number
	local least = math.huge
	local x, z = b.x - a.x, b.z - a.z
	local ha, hb = a.facing or a.heading, b.facing or b.heading
	local axes = { ha, ha + math.pi / 2, hb, hb + math.pi / 2 }
	for _, axis in axes do
		local ux, uz = math.cos(axis), -math.sin(axis)
		local reach = 0
		for _, h in { ha, hb } do
			reach += ACROSS * math.abs(math.cos(h) * ux - math.sin(h) * uz) + DEEP * math.abs(
				math.sin(h) * ux + math.cos(h) * uz
			)
		end
		local over = reach - math.abs(x * ux + z * uz)
		if over <= 0 then
			return 0
		end
		least = math.min(least, over)
	end
	return least
end

return function(root: Instance, seed: number?, seconds: number?, count: number?): string
	local r = root :: any
	local CrowdSim = require(r.Server.Maps.Mechanics.TokyoDistrict.CrowdSim)
	local Cycle = require(r.Shared.ScrambleCycle)
	local data = require(r.Server.Maps.TokyoLayout).crowd
	local sim = CrowdSim.new(data, Random.new(seed or 1))
	sim:seed(count or 64)
	local kinds: { [string]: { number } } = {}
	local places: { [string]: number } = {}
	local samples, touching, deep, shown, moving, stuck = 0, 0, 0, 0, 0, 0
	local started = os.clock()
	for frame = 1, math.round((seconds or 120) / DT) do
		local t = frame * DT
		local phase = Cycle.at(0, t)
		sim:step(DT, { clearFor = Cycle.clearFor(0, t), cars = phase == "CARS" or phase == "AMBER", players = {} })
		if frame % 200 == 0 then
			task.wait() -- (Studio drops the call when its thread is held too long)
		end
		if frame % 6 == 0 then
			samples += 1
			local list = {}
			for _, w in sim.walkers do
				if w.shown and not w.standing then
					table.insert(list, w)
					shown += 1
					if w.speed > 1 then
						moving += 1
					elseif not w.waiting and not w.visit and not sim:_queued(w) then
						stuck += 1
					end
				end
			end
			for i, a in list do
				for j = i + 1, #list do
					local b = list[j]
					if math.abs(a.x - b.x) < 4.2 and math.abs(a.z - b.z) < 4.2 then
						local over = inside(a, b)
						if over > 0.05 then
							touching += 1
							if over > 0.5 then
								deep += 1
							end
							local dot = a.dx * b.dx + a.dz * b.dz
							local still = (if a.speed < 0.5 then 1 else 0) + (if b.speed < 0.5 then 1 else 0)
							local crossing = sim.graph.links[a.link].kind == "crossing"
								or sim.graph.links[b.link].kind == "crossing"
							local kind = (
								if a.visit or b.visit
									then "visit"
									elseif crossing then "crossing"
									elseif a.link == b.link then "one walk"
									else "corner"
							)
								.. (if still == 2
									then ", both still"
									elseif still == 1 then ", one still"
									else ", both walking")
								.. (if dot < -0.3 then ", opposite" elseif dot > 0.6 then ", same way" else ", across")
							local entry = kinds[kind] or { 0, 0 }
							kinds[kind] = entry
							entry[1] += 1
							entry[2] += if over > 0.5 then 1 else 0
							local key = string.format("%d,%d", math.round(a.x / 8) * 8, math.round(a.z / 8) * 8)
							places[key] = (places[key] or 0) + 1
						end
					end
				end
			end
		end
	end
	local out = {
		string.format(
			"seed %d: touching %.2f pairs at any moment, deep %.2f; %.0f shown, %.0f walking, %.1f held for nothing; trips %d; %.1f s to run",
			seed or 1,
			touching / samples,
			deep / samples,
			shown / samples,
			moving / samples,
			stuck / samples,
			sim.trips,
			os.clock() - started
		),
	}
	local function top(map, most, format)
		local keys = {}
		for key in map do
			table.insert(keys, key)
		end
		table.sort(keys, function(p, q)
			local a, b = map[p], map[q]
			return (if type(a) == "table" then a[1] else a) > (if type(b) == "table" then b[1] else b)
		end)
		for index = 1, math.min(most, #keys) do
			table.insert(out, format(keys[index], map[keys[index]]))
		end
	end
	top(kinds, 14, function(key, value)
		return string.format("  %-44s %.2f  deep %.2f", key, value[1] / samples, value[2] / samples)
	end)
	local where = {}
	table.insert(out, "  worst places:")
	top(places, 8, function(key, value)
		table.insert(where, string.format("(%s) %.2f", key, value / samples))
		return ""
	end)
	table.insert(out, "  " .. table.concat(where, "  "))
	return table.concat(out, "\n")
end
