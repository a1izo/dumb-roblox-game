-- The Tokyo crowd as plain maths: no Humanoids, no parts, nothing in the world. Walkers follow the
-- map's walk graph (layout.crowd: nodes, links, ends, posts), each on a trip from one end of the map to another
-- (the station's doors, the map's edge, a shop's door) by the shortest way, keep to the left of each walk (Japan),
-- wait on the kerb for the walk signal and cross together when it comes, slow and step round a player in
-- their way and, held up for PIN_TIME, walk through them (and each client lets its own player through sooner
-- when a body would trap them: World/Crowd). At the end of its trip a walker leaves the world for a few seconds (it
-- went through a door, or off down the street) and comes back at another end with somewhere new to go. On the way
-- it may stop at a free spot beside the walk (a shop sign to look up at, a vending machine, the river's rail, an
-- awning): it steps off to it, turns to face it, stands a few seconds and steps back on, one walker to a spot. A few
-- stand at posts all match (clerks).
-- Nobody walks through anybody (2026-12-22, the owner: "fix the tokyo npcs so that they dont phase through each other"):
-- a body is BODY_ACROSS studs across its arms, and everything here is measured against that. People wait for the lamp
-- each in a place of their own at the kerb (layout.crowd.slots), keep a body's width apart, let whoever gets to a corner
-- first go first, and turn their shoulders to slip past someone where there is no room for two.
-- Positions are in the map's own coordinates (the server adds nothing: clients add the map's origin).
-- Everything here is deterministic for a given Random, so the specs can step it by hand.

local CrowdSim = {}
CrowdSim.__index = CrowdSim

-- Three kinds of walker, picked when the crowd is made (studs a second; a player walks at 16): a quarter stroll, half
-- walk and a quarter are in a hurry. PACE is the whole range.
CrowdSim.KINDS = {
	{ name = "stroll", share = 0.25, pace = { 7, 9 } },
	{ name = "walk", share = 0.5, pace = { 10, 12 } },
	{ name = "hurry", share = 0.25, pace = { 13, 15 } },
}
CrowdSim.PACE = { 7, 15 }
-- The hub (where the crossings meet: Tokyo's scramble) is where the crowd is meant to be thick enough to disappear in:
-- a trip whose way passes within HUB_REACH studs of it is THROUGH times as likely to be picked.
CrowdSim.THROUGH = 6
CrowdSim.HUB_REACH = 30
CrowdSim.ACCEL = 20 -- studs a second, every second, a walker speeds up by at most...
CrowdSim.DECEL = 30 -- ...and slows down by (it brakes for a stop at a gentler BRAKING)
CrowdSim.TURN = 2 * math.pi -- radians a second: a walker turns no faster than a full turn a second
CrowdSim.BODY_RADIUS = 1.0 -- a walker's body for sight lines: a pillar this wide...
CrowdSim.BODY_HEIGHT = 5.2 -- ...and this tall
CrowdSim.NOTICE = 9 -- studs ahead a walker minds a player in its way
CrowdSim.SIDESTEP = 3.5 -- studs a second a walker drifts across its walk (at a walking pace: nobody slides sideways standing)
CrowdSim.SHOULDER = 2.6 -- how far to one side a player is still minded...
CrowdSim.SQUARELY = 2.0 -- ...and how far to one side they still bar the way (two bodies' half widths)
CrowdSim.PIN_TIME = 1.0 -- seconds held up before a walker steps through whoever blocks it
CrowdSim.STOP_CHANCE = { stroll = 0.2, walk = 0.1, hurry = 0 } -- the chance a walker takes a free spot on a walk it enters
CrowdSim.STAND = { 3, 10 } -- seconds a walker stands at a spot
-- A clerk at a post now and then turns to a player who comes within CLERK_NOTICE studs: up to CLERK_TURN radians off its
-- own way, for LOOK seconds, then back, and not again for COOL seconds (it notices, it does not stare).
CrowdSim.CLERK_NOTICE = 8
CrowdSim.CLERK_TURN = math.rad(40)
CrowdSim.LOOK = { 1.5, 4 }
CrowdSim.COOL = { 4, 9 }
CrowdSim.STOP_TIME = 1.5 -- seconds the whole crowd takes to come to a stop (or start again)
CrowdSim.HURRY = 1.4 -- caught on the crossing when the cars get their light
CrowdSim.AWAY = { 2, 8 } -- seconds a walker is out of the world at the end of a trip, before it comes back at another end
-- A player's name tag hides inside the crowd: COVER_COUNT walkers within COVER_IN studs; it shows
-- again once fewer are within COVER_OUT for COVER_HOLD seconds.
CrowdSim.COVER_COUNT = 2
CrowdSim.COVER_IN = 6
CrowdSim.COVER_OUT = 7
CrowdSim.COVER_HOLD = 0.5

-- What a way costs a trip, in studs of walking: a crossing adds the wait for the lamp, and stepping straight from one
-- crossing onto another (waiting on the roadway) a good deal more, so a trip takes the pavement unless it is far
-- longer.
local CROSSING_COST = 15
local DOUBLE_COST = 100

-- How walkers mind each other (all in studs). A body is ACROSS wide (each side of its middle, arms and all) and DEEP
-- deep (before and behind it). Each looks LOOK ahead for someone in its way, keeps GAP behind them and is held back by
-- anyone within CAP_ZONE of its line; two side by side steer apart to SEP, and someone still BEHIND it by
-- that much counts as alongside (a walker passing). BRAKE: how fast the speed it may keep falls with the gap. A walker
-- steps out to pass only if nobody is coming the other way within ONCOMING. LANE: how far to its left of the walk's
-- middle a walker keeps where there is room, so two coming from opposite ends pass clear of each other; where there is
-- not they turn their shoulders (up to SLIP_MOST) from SLIP_AHEAD studs apart. ARRIVE_CLEAR: a walker does not come in
-- (or start) at an end that somebody is standing within this much of.
local ACROSS, DEEP = 1.95, 0.5
local CELL = 10
local LOOK = 9
local BEHIND = 1.6
local BEFORE = 4 -- studs before the start of a walk that a walker entering it may still be standing
local BESIDE = 1.4 -- studs ahead of it within which someone is alongside
local GAP = 1.9
local CAP_ZONE = 3.8
local SEP = 4.0
local BRAKE = 5
local BRAKING = 20 -- studs a second, every second: how hard a walker brakes to stop behind someone or at a kerb
local VISIT_SPEED = 4.5 -- studs a second, stepping off a walk to a spot and back
local TURN_AHEAD = 1 -- studs before the end of a walk that a walker starts turning for the next
local ONCOMING = 14
local LANE = 2.05
local SLIP_AHEAD = 7
local SLIP_MOST = math.rad(80)
local SLIM = 0.8 -- how wide a body is either side of its middle with its shoulders turned
local CROSS_TIME = 1.4 -- seconds ahead a walker minds someone whose way crosses its own...
local CROSS_CLEAR = 2.9 -- ...if they would come this near
local SAME = 0.6 -- the cosine of the turn between two headings within which walkers hold each other back (about 53 degrees)
local STUCK = 3 -- seconds held back for no good reason before a walker squeezes by...
local SQUEEZE = 1.5 -- ...for this long
local ARRIVE_CLEAR = 4.2
local KERB_BACK = 5.5 -- studs before the kerb that one who finds no place there stops
local KERB_REACH = 14 -- studs before a kerb that a walker who will have to wait there picks its place

-- How far a body reaches either side of a line it stands `off` radians round from facing along.
local function reachAcross(off: number): number
	return ACROSS * math.abs(math.cos(off)) + DEEP * math.abs(math.sin(off))
end

-- How far round to turn the shoulders so that a body reaches no further than `room` either side.
local LEAN = math.atan2(DEEP, ACROSS)
local FULL = math.sqrt(ACROSS * ACROSS + DEEP * DEEP)
local function slipFor(room: number): number
	if room >= ACROSS then
		return 0
	end
	return math.min(SLIP_MOST, LEAN + math.acos(math.clamp(room / FULL, 0, 1)))
end

export type Env = {
	clearFor: number, -- seconds until the cars go, while the walk lamp lets people start (0 otherwise)
	cars: boolean, -- the cars have their light (or amber)
	players: { { x: number, z: number } }, -- living players, in the map's coordinates
	marks: { { x: number, z: number } }?, -- spots nobody walks through (the intro's cast)
}

-- (a walk where two bodies cannot pass clear of each other counts for more, and a single-file one for a lot more: the
-- crowd takes the wide pavements when it can)
local function wayCost(link): number
	return if link.kind == "crossing"
		then 1
		elseif link.oneway then 1.3
		elseif link.single then 4
		elseif link.half < 1.75 then 1.6
		else 1
end

-- A min-heap of { priority, value } pairs (for the routes below).
local function heapPush(heap, priority: number, value: number)
	table.insert(heap, { priority, value })
	local at = #heap
	while at > 1 do
		local up = at // 2
		if heap[up][1] <= heap[at][1] then
			break
		end
		heap[up], heap[at] = heap[at], heap[up]
		at = up
	end
end

local function heapPop(heap): (number, number)
	local top = heap[1]
	local last = table.remove(heap) :: any
	if #heap > 0 then
		heap[1] = last
		local at = 1
		while true do
			local left, right = at * 2, at * 2 + 1
			local least = at
			if left <= #heap and heap[left][1] < heap[least][1] then
				least = left
			end
			if right <= #heap and heap[right][1] < heap[least][1] then
				least = right
			end
			if least == at then
				break
			end
			heap[least], heap[at] = heap[at], heap[least]
			at = least
		end
	end
	return top[1], top[2]
end

-- The cheapest ways to one node. A way is a walk taken from one end (key: walk * 2, plus 1 when taken from its b end);
-- for each, the walk to take next at its far end, never straight back along it (a walk reversed is not a way on: a trip
-- that must not step from one crossing straight onto another could otherwise go up a dead-end spur and back to start
-- again from the pavement, and that is a pointless turn, not a route). `first` is the walk a trip that starts at a node
-- takes. Stepping from one crossing straight onto another costs more than a crossing after a walk.
local function routesTo(graph, target: number): { first: { [number]: number }, nextOf: { [number]: number } }
	local nodes, links = graph.nodes, graph.links
	local best: { [number]: number } = {}
	local nextOf: { [number]: number } = {}
	local first: { [number]: number } = {}
	local firstCost: { [number]: number } = {}
	local heap = {}
	-- Coming to the target by any walk ends the trip.
	for _, index in ipairs(nodes[target].out) do
		local key = index * 2 + (if links[index].a == target then 1 else 0)
		if not (links[index].oneway and key % 2 == 1) then
			best[key] = 0
			heapPush(heap, 0, key)
		end
	end
	while #heap > 0 do
		local distance, key = heapPop(heap)
		if distance <= (best[key] or math.huge) then
			local index = key // 2
			local link = links[index]
			local from = if key % 2 == 0 then link.a else link.b
			-- Whoever comes to `from` by another walk can take this one next.
			for _, before in ipairs(nodes[from].out) do
				if before ~= index then
					local arrivedBy = links[before]
					local cost = link.length * wayCost(link)
					if link.kind == "crossing" then
						cost += CROSSING_COST + (if arrivedBy.kind == "crossing" then DOUBLE_COST else 0)
					end
					local beforeKey = before * 2 + (if arrivedBy.a == from then 1 else 0)
					local against = arrivedBy.oneway and beforeKey % 2 == 1
					if not against and distance + cost < (best[beforeKey] or math.huge) then
						best[beforeKey] = distance + cost
						nextOf[beforeKey] = index
						heapPush(heap, distance + cost, beforeKey)
					end
				end
			end
			-- And a trip that starts at `from` can take it first.
			local start = distance
				+ link.length * wayCost(link)
				+ (if link.kind == "crossing" then CROSSING_COST else 0)
			if start < (firstCost[from] or math.huge) then
				firstCost[from] = start
				first[from] = index
			end
		end
	end
	return { first = first, nextOf = nextOf }
end

-- The graph: every node with the ways out of it, where trips begin and end (data.ends: node, kind "edge" or "door",
-- weight; with none given, every dead end, or every node of a graph without one) and the cheapest way to each end
-- from everywhere.
function CrowdSim.graph(data)
	local nodes, links = {}, {}
	for i, node in ipairs(data.nodes or {}) do
		nodes[i] = { x = node.x, y = node.y or 0, z = node.z, kind = node.kind or "walk", out = {} }
	end
	for _, link in ipairs(data.links or {}) do
		local a, b = nodes[link.a], nodes[link.b]
		if a and b and a ~= b then
			local entry = {
				a = link.a,
				b = link.b,
				kind = link.kind or "walk",
				half = (link.width or 2) / 2,
				oneway = link.oneway == true, -- walked from a to b only
				single = link.single == true, -- too narrow for two to pass: one way at a time
				length = math.sqrt((b.x - a.x) ^ 2 + (b.z - a.z) ^ 2),
			}
			table.insert(links, entry)
			table.insert(a.out, #links)
			table.insert(b.out, #links)
		end
	end
	local graph = {
		nodes = nodes,
		links = links,
		posts = data.posts or {},
		ends = {},
		endWeight = 0,
		hops = {},
		hub = nil, -- where the crossings meet (nil for a map without any)
		through = {}, -- through[a][b]: a trip from end a to end b passes the hub
		spots = {}, -- where a walker may stop on the way, each: x, z, heading, kind, link, s (along the link), taken (by whom)
		spotsAt = {}, -- per link
		slotsAt = {}, -- where people stand waiting for the lamp: slotsAt[node][crossing], in the order they fill
	}
	for _, slot in ipairs(data.slots or {}) do
		local at = graph.slotsAt[slot.node] or {}
		graph.slotsAt[slot.node] = at
		at[slot.link] = at[slot.link] or {}
		table.insert(at[slot.link], { x = slot.x, z = slot.z, heading = math.rad(slot.rot or 0), taken = nil })
	end
	for _, spot in ipairs(data.spots or {}) do
		local link = links[spot.link]
		if link then
			local entry = {
				x = spot.x,
				z = spot.z,
				heading = math.rad(spot.rot or 0),
				kind = spot.kind or "sign",
				link = spot.link,
				s = math.clamp(spot.s or 0, 0, link.length),
			}
			table.insert(graph.spots, entry)
			graph.spotsAt[spot.link] = graph.spotsAt[spot.link] or {}
			table.insert(graph.spotsAt[spot.link], entry)
		end
	end
	-- A run of single-file walks that meet end to end is one narrow way (a corridor): it takes people one way at a
	-- time. Each such walk knows its corridor and which of its two ways is the corridor's forward.
	local corridors = 0
	local function extend(index: number, node: number, forward: boolean)
		while #nodes[node].out == 2 do
			local nextIndex = if nodes[node].out[1] == index then nodes[node].out[2] else nodes[node].out[1]
			local nextLink = links[nextIndex]
			if not nextLink.single or nextLink.corridor then
				return
			end
			nextLink.corridor = corridors
			nextLink.forward = if forward then node == nextLink.a else node == nextLink.b
			index, node = nextIndex, if node == nextLink.a then nextLink.b else nextLink.a
		end
	end
	for index, link in ipairs(links) do
		if link.single and not link.corridor then
			corridors += 1
			link.corridor = corridors
			link.forward = true
			extend(index, link.b, true)
			extend(index, link.a, false)
		end
	end
	local given = data.ends
	if given == nil or #given == 0 then
		given = {}
		for i, node in ipairs(nodes) do
			if #node.out == 1 then
				table.insert(given, { node = i, kind = "edge", weight = 1 })
			end
		end
		if #given < 2 then
			given = {}
			for i = 1, #nodes do
				table.insert(given, { node = i, kind = "edge", weight = 1 })
			end
		end
	end
	for _, entry in ipairs(given) do
		if nodes[entry.node] and (entry.weight or 1) > 0 then
			table.insert(graph.ends, { node = entry.node, kind = entry.kind or "edge", weight = entry.weight or 1 })
			graph.endWeight += entry.weight or 1
		end
	end
	for index, entry in ipairs(graph.ends) do
		graph.hops[index] = routesTo(graph, entry.node)
	end
	-- The hub: the middle of the crossings' middles (nil for a map without any).
	local hx, hz, count = 0, 0, 0
	for _, link in ipairs(links) do
		if link.kind == "crossing" then
			hx += (nodes[link.a].x + nodes[link.b].x) / 2
			hz += (nodes[link.a].z + nodes[link.b].z) / 2
			count += 1
		end
	end
	if count > 0 then
		graph.hub = { x = hx / count, z = hz / count }
		-- through[a][b]: the way from end a to end b passes within HUB_REACH of it.
		for a, from in ipairs(graph.ends) do
			graph.through[a] = {}
			for b, to in ipairs(graph.ends) do
				if a ~= b then
					local routes = graph.hops[b]
					local node, index = from.node, routes.first[from.node]
					local steps = 0
					while index and steps <= #links do
						steps += 1
						local link = links[index]
						local p, q = nodes[link.a], nodes[link.b]
						local ex, ez = q.x - p.x, q.z - p.z
						local along = math.clamp(
							((graph.hub.x - p.x) * ex + (graph.hub.z - p.z) * ez) / math.max(ex * ex + ez * ez, 1e-9),
							0,
							1
						)
						local gap =
							math.sqrt((p.x + ex * along - graph.hub.x) ^ 2 + (p.z + ez * along - graph.hub.z) ^ 2)
						if gap < CrowdSim.HUB_REACH then
							graph.through[a][b] = true
							break
						end
						node = if link.a == node then link.b else link.a
						if node == to.node then
							break
						end
						index = routes.nextOf[index * 2 + (if link.a == node then 1 else 0)]
					end
				end
			end
		end
	end
	return graph
end

function CrowdSim.new(data, rng: Random?)
	local self = setmetatable({}, CrowdSim)
	self.graph = CrowdSim.graph(data)
	self.rng = rng or Random.new()
	self.walkers = {}
	self.scale = 1 -- the crowd's pace, eased towards `target`
	self.target = 1
	self.visible = true -- false between rounds (setShown): nobody is in the world, whatever else they are doing
	self.trips = 0 -- trips finished since the sim began
	self.grid = {} -- where everyone is at the start of a step (see _grid)
	self.was = {} -- where the walker being stepped stood before it (see _hold)
	return self
end

local function other(link, node: number): number
	return if link.a == node then link.b else link.a
end

-- The end (an index into graph.ends) a new trip goes to: chosen by weight, never `from` (the end it starts at); with
-- `through`, trips whose way passes the hub are THROUGH times as likely.
function CrowdSim:_destination(from: number?, through: boolean?): number
	local graph = self.graph
	local ends = graph.ends
	local passes = if through and from then graph.through[from] else nil
	local function weight(index: number): number
		return ends[index].weight * (if passes and passes[index] then CrowdSim.THROUGH else 1)
	end
	local total = 0
	for index = 1, #ends do
		if index ~= from then
			total += weight(index)
		end
	end
	local roll = self.rng:NextNumber() * total
	for index = 1, #ends do
		if index ~= from then
			roll -= weight(index)
			if roll < 0 then
				return index
			end
		end
	end
	return if from == 1 then #ends else 1
end

-- The walk to take next, for a walker that has come to `node` by walk `link`, on the way to end `dest`; nil when the node
-- is the end itself (or there is no way on from it).
function CrowdSim:_next(dest: number, link: number, node: number): number?
	return self.graph.hops[dest].nextOf[link * 2 + (if self.graph.links[link].a == node then 1 else 0)]
end

-- The walk a trip to end `dest` that starts at `node` takes first.
function CrowdSim:_first(dest: number, node: number): number?
	return self.graph.hops[dest].first[node]
end

-- Puts a walker on `link` leaving `from`, and settles what it will do at the far end.
function CrowdSim:_enter(walker, link: number, from: number)
	local graph = self.graph
	local entry = graph.links[link]
	walker.link = link
	walker.from = from
	walker.to = other(entry, from)
	walker.s = 0
	walker.next = self:_next(walker.dest, link, walker.to)
	local onward = walker.next and graph.links[walker.next]
	-- Waiting for the lamp, each stands a little short of the kerb, so a group forms (on the
	-- pavement: never short of a kerb it reaches over the roadway).
	walker.short = if onward and onward.kind == "crossing" and entry.kind ~= "crossing" then 0.5 else 0
	walker.side = if entry.single
		then entry.half * self.rng:NextNumber()
		else math.min(entry.half, LANE + self.rng:NextNumber() * math.max(0, entry.half - LANE))
	walker.linger = 0
	-- Maybe a stop on this walk: the nearest free spot ahead, taken with the walker's own chance (never on a crossing).
	walker.plan, walker.planAt = nil, nil
	local spots = graph.spotsAt[link]
	if spots and entry.kind == "walk" and self.rng:NextNumber() < (CrowdSim.STOP_CHANCE[walker.kind] or 0.1) then
		local nearest = math.huge
		for _, spot in ipairs(spots) do
			local at = if from == entry.a then spot.s else entry.length - spot.s
			if spot.taken == nil and at > 1 and at < nearest then
				walker.plan, walker.planAt, nearest = spot, at, at
			end
		end
	end
end

-- Sends a walker off on a new trip from end `origin` to a fresh end: it starts on the first walk of the way, at its
-- node, with nothing left of its last trip. false when no way leads there.
function CrowdSim:_depart(walker, origin: number): boolean
	local graph = self.graph
	for _ = 1, 8 do
		local dest = self:_destination(origin, true)
		local first = self:_first(dest, graph.ends[origin].node)
		if first then
			walker.origin, walker.dest = origin, dest
			self:_enter(walker, first, graph.ends[origin].node)
			walker.lateral = walker.side
			walker.wait, walker.pinned, walker.speed = 0, 0, 0
			walker.stuck, walker.squeeze, walker.yielding, walker.behind = 0, 0, false, nil
			walker.heading, walker.way = nil, nil
			walker.visit = nil
			walker.passing, walker.waiting, walker.held = false, false, false
			return true
		end
	end
	return false
end

local function cellKey(cx: number, cz: number): number
	return (cx + 100) * 1000 + (cz + 100)
end

-- Where everyone is at the start of a step (a snapshot, so every walker decides from the same moment), binned in
-- CELL-stud squares: 50 bodies are cheap to rebuild each step.
function CrowdSim:_grid()
	local grid = self.grid
	table.clear(grid)
	for _, walker in ipairs(self.walkers) do
		if not walker.standing and walker.shown and (walker.away or 0) <= 0 then
			local key = cellKey(math.floor(walker.x / CELL), math.floor(walker.z / CELL))
			local bucket = grid[key]
			if not bucket then
				bucket = {}
				grid[key] = bucket
			end
			table.insert(bucket, {
				walker = walker,
				x = walker.x,
				z = walker.z,
				dx = walker.dx,
				dz = walker.dz,
				speed = walker.speed,
				-- standing for the lamp or for a pause, which nobody else's moving decides: an obstacle from any side
				fixed = walker.waiting or walker.wait > 0 or walker.visit ~= nil,
				heading = walker.heading or 0,
				id = walker.id,
			})
		end
	end
end

-- Whether anyone is coming the other way within ONCOMING ahead of `walker`, near the sideways place `offset` (studs to
-- its left of where it is now): someone it would walk into if it stepped out there.
function CrowdSim:_oncoming(walker, offset: number): boolean
	local px, pz, dx, dz = walker.x, walker.z, walker.dx, walker.dz
	local nx, nz = dz, -dx
	local reach = math.ceil(ONCOMING / CELL)
	local cx, cz = math.floor(px / CELL), math.floor(pz / CELL)
	for gx = cx - reach, cx + reach do
		for gz = cz - reach, cz + reach do
			local bucket = self.grid[cellKey(gx, gz)]
			if bucket then
				for _, o in ipairs(bucket) do
					if o.walker ~= walker and o.dx * dx + o.dz * dz < -0.3 then
						local rx, rz = o.x - px, o.z - pz
						local ahead = rx * dx + rz * dz
						if ahead > 0 and ahead < ONCOMING and math.abs(rx * nx + rz * nz - offset) < SEP - 0.4 then
							return true
						end
					end
				end
			end
		end
	end
	return false
end

-- The way a walker is looking: along its walk, or, within LOOK_BEND of the end of it, towards where the path goes on
-- round the corner (so it sees whoever stands there, and is not walked into by whoever turns in front of it).
local LOOK_BEND = 5.5

function CrowdSim:_lookAhead(walker, entry, bend: number?): (number, number)
	local reach = walker.s + (bend or LOOK_BEND) - entry.length
	if reach > 0 and walker.next and not walker.kerb then
		local graph = self.graph
		local onward = graph.links[walker.next]
		local from = graph.nodes[walker.to]
		local to = graph.nodes[other(onward, walker.to)]
		local length = math.max(onward.length, 1e-3)
		local along = math.min(reach, length) / length
		-- (aiming at the place it will be, with the sideways offset it carries, not at the walk's line: someone on the
		-- inside of the corner does not swing out away from it first)
		local vx = from.x + (to.x - from.x) * along + walker.dz * walker.lateral - walker.x
		local vz = from.z + (to.z - from.z) * along - walker.dx * walker.lateral - walker.z
		local size = math.sqrt(vx * vx + vz * vz)
		if size > 0.3 then
			return vx / size, vz / size
		end
	end
	return walker.dx, walker.dz
end

-- What the others about a walker ask of it: the speed it may keep (studs a second; huge when nobody is in its way) and
-- the sideways place (studs to the left of the walk's line) it should make for, or nil when nobody is near. Anyone
-- ahead within CAP_ZONE of its line, standing or walking the same way, holds it back so that it keeps GAP behind them;
-- it steers away from anyone alongside, round a slower walker or a standing one if the walk is wide enough, to the
-- right (where those coming the other way keep to) only when none of them is near. Somebody coming the other way sends
-- it further to its left; somebody whose way crosses its own and who will be there first has it wait. Sets walker.slip:
-- how far it turns its shoulders to pass whoever is too near its side.
function CrowdSim:_social(walker, entry): (number, number?, any)
	local px, pz = walker.x, walker.z
	local cx, cz = math.floor(px / CELL), math.floor(pz / CELL)
	local cap, blocker = math.huge, nil
	local needRight, needLeft, near = 0, 0, false
	local besideRight, besideLeft = 0, 0 -- what only those alongside ask (they are asked first, see below)
	local coming = 0 -- how much further left somebody coming the other way asks it to be
	local room = ACROSS -- the room its nearest side has
	walker.cornered = false -- it is somebody standing round the corner that bars its way
	-- It looks along its walk (holding back and steering by what it sees), and, near the end of it, also towards where
	-- the path goes on round the corner (holding back only): whoever stands at the kerb it is turning towards is seen
	-- from the first, and whoever has turned in front of it from the second.
	local lookX, lookZ = self:_lookAhead(walker, entry)
	local bends = lookX * walker.dx + lookZ * walker.dz < 0.98
	for pass = 1, if bends then 2 else 1 do
		local dx, dz = walker.dx, walker.dz
		if pass == 2 then
			dx, dz = lookX, lookZ
		end
		local nx, nz = dz, -dx
		for gx = cx - 1, cx + 1 do
			for gz = cz - 1, cz + 1 do
				local bucket = self.grid[cellKey(gx, gz)]
				if bucket then
					for _, o in ipairs(bucket) do
						local same = o.dx * dx + o.dz * dz
						if o.walker ~= walker then
							local rx, rz = o.x - px, o.z - pz
							local ahead = rx * dx + rz * dz
							local left = rx * nx + rz * nz
							local reach = math.abs(left)
							if o.fixed or same > SAME then
								-- (someone standing may be turned any way: how far they reach across its line, and along it)
								local off = if o.fixed then o.heading - math.atan2(-dx, -dz) else 0
								local wide = reachAcross(off)
								local long = reachAcross(off + math.pi / 2)
								local clear = wide + ACROSS
								if ahead > -BEHIND - long + DEEP and ahead < LOOK and reach < clear + 0.15 then
									if pass == 1 then
										near = true
										if reach < clear + 0.1 then
											-- (someone dead ahead: it steps to the side with more room)
											local awayRight = if reach < 0.3 then walker.lateral >= 0 else left >= 0
											local beside = ahead < BESIDE + long - DEEP
											local need = clear + 0.1 - reach
											if awayRight then
												needRight = math.max(needRight, need)
												if beside then
													besideRight = math.max(besideRight, need)
												end
											else
												needLeft = math.max(needLeft, need)
												if beside then
													besideLeft = math.max(besideLeft, need)
												end
											end
										end
										if
											o.fixed
											and walker.speed > 0.5
											and ahead < 4
											and reach >= wide + SLIM * 0.8
										then
											room = math.min(room, reach - wide)
										end
									end
									-- (one who stands is passed with the shoulders turned; one who walks is followed)
									local bars = if o.fixed then wide + SLIM * 0.8 else CAP_ZONE
									if ahead > 0 and reach < bars then
										local along = math.max(0, o.speed * same)
										local free = ahead - (GAP + long - DEEP)
										local limit = if free >= 0
											then math.sqrt(2 * BRAKING * (free + along * along / (2 * CrowdSim.DECEL)))
											else math.max(0, along + free * BRAKE)
										if limit < cap then
											cap, blocker = limit, o.walker
											walker.cornered = pass == 2 and o.fixed
										end
									end
								end
							elseif pass == 1 and same < -SAME then
								-- somebody coming: both a little further to their left, and shoulders turned if that is not enough
								if ahead > -2 and ahead < LOOK and reach < SEP then
									near = true
									if left < 1.2 then
										coming = math.max(coming, SEP - reach)
									end
									if ahead < SLIP_AHEAD and (o.speed > 0.5 or walker.speed > 0.5) then
										room = math.min(room, reach / 2)
									end
								end
							elseif pass == 1 and walker.speed > 0.5 then
								-- somebody whose way crosses this one's: whoever is there first goes first
								local vx, vz = o.dx * o.speed - dx * walker.speed, o.dz * o.speed - dz * walker.speed
								local speed2 = vx * vx + vz * vz
								if speed2 > 1 and ahead > -0.5 then
									local when = -(rx * vx + rz * vz) / speed2
									if when > 0 and when < CROSS_TIME then
										local mx, mz = rx + vx * when, rz + vz * when
										if mx * mx + mz * mz < CROSS_CLEAR * CROSS_CLEAR then
											-- where the two lines meet, from each of them
											local turn = dx * o.dz - dz * o.dx
											local mine = (rx * o.dz - rz * o.dx) / turn
											local theirs = (rx * dz - rz * dx) / turn
											local first = theirs / math.max(o.speed, 1) - mine / walker.speed
											if first < -0.05 or (first <= 0.05 and o.id < walker.id) then
												local limit = math.max(1.5, walker.speed * 0.5)
												if limit < cap then
													cap, blocker = limit, o.walker
												end
											end
										end
									end
								end
							end
						end
					end
				end
			end
		end
	end
	walker.slip = slipFor(room)
	if not near then
		return cap, nil, blocker
	end
	-- Anyone alongside has to be moved away from, whoever else is further ahead (two side by side in a queue that is
	-- packed round them would each hold still for the other for ever); only when nobody is alongside does what the
	-- people ahead ask decide the steer (round them, if the walk is wide enough).
	if besideRight > 0 or besideLeft > 0 then
		needRight, needLeft = besideRight, besideLeft
	end
	local shift = 0
	if coming > 0 and besideRight == 0 then
		shift = coming
	elseif needRight > 0 and needLeft == 0 then
		shift = -needRight
	elseif needLeft > 0 and needRight == 0 then
		shift = needLeft
	end
	local target = math.clamp(walker.lateral + shift, -entry.half, entry.half)
	if shift < 0 and besideRight == 0 and target > walker.lateral + shift + 0.3 then
		return cap, nil, blocker -- (not enough room to pass on that side: it stays behind them, in its own place)
	end
	if target < walker.lateral and target < 0.3 and self:_oncoming(walker, target - walker.lateral) then
		target = walker.lateral -- (somebody is coming along the side it would step out to: it holds back instead)
	end
	return cap, target, blocker
end

-- Whether `walker`, at `node` and about to enter the single-file walk `link`, must wait: somebody is
-- already on that narrow way (or on the corridor of narrow walks it belongs to) going the other way. Someone who has
-- come to the end of their walk is on their way out of it, not in it.
function CrowdSim:_comingThrough(walker, link: number, node: number): boolean
	local links = self.graph.links
	local mine = links[link]
	local mineForward = (node == mine.a) == mine.forward
	for _, o in ipairs(self.walkers) do
		if o ~= walker and o.shown and not o.standing and (o.away or 0) <= 0 then
			local theirs = links[o.link]
			if theirs.corridor == mine.corridor and o.s < theirs.length - 0.8 then
				if ((o.from == theirs.a) == theirs.forward) ~= mineForward then
					return true
				end
			end
		end
	end
	return false
end

-- Whether a walker held back is waiting for a reason: somebody ahead of it, or somebody ahead of them and so on, is
-- standing for the lamp, a narrow way or a pause, rather than everybody waiting for everybody.
function CrowdSim:_queued(walker): boolean
	local ahead = walker.behind
	for _ = 1, 12 do
		if ahead == nil then
			return false
		end
		if ahead.waiting or ahead.yielding or ahead.wait > 0 then
			return true
		end
		ahead = ahead.behind
	end
	return false
end

-- Whether somebody stands within `radius` of a spot (other than `except`).
function CrowdSim:_crowded(x: number, z: number, radius: number, except): boolean
	for _, o in ipairs(self.walkers) do
		if o ~= except and o.shown and not o.standing and (o.away or 0) <= 0 then
			if (o.x - x) ^ 2 + (o.z - z) ^ 2 < radius * radius then
				return true
			end
		end
	end
	return false
end

-- The end of a trip: the walker is out of the world for a few seconds (through a door, off down the street).
function CrowdSim:_arrive(walker)
	local least, most = CrowdSim.AWAY[1], CrowdSim.AWAY[2]
	walker.away = least + self.rng:NextNumber() * (most - least)
	walker.shown = false
	walker.speed = 0
	walker.next = nil
	self.trips += 1
end

-- Back in the world at an end (by weight, not the one it left by) with somewhere new to go.
function CrowdSim:_return(walker)
	walker.away = 0
	local origin = self:_destination(walker.dest)
	if self:_depart(walker, origin) then
		self:_place(walker)
		self:_face(walker, 0)
		local first = self.graph.links[walker.link]
		if
			self:_crowded(walker.x, walker.z, ARRIVE_CLEAR, walker)
			or (first.single and self:_comingThrough(walker, walker.link, walker.from))
		then
			walker.away = 0.5 -- (somebody stands in the doorway, or comes along the narrow way: a moment longer)
			walker.shown = false
		else
			walker.shown = self.visible
		end
	else
		walker.away = 1 -- (nowhere to go from there: try again in a moment)
	end
end

local function place(self, walker)
	local graph = self.graph
	local entry = graph.links[walker.link]
	local a, b = graph.nodes[walker.from], graph.nodes[walker.to]
	local length = math.max(entry.length, 1e-3)
	local dx, dz = (b.x - a.x) / length, (b.z - a.z) / length
	local t = math.min(walker.s / length, 1) -- (a walker can stand a little before the start of a walk it is about to enter)
	-- (The left of travel: -X when walking along -Z.)
	walker.x = a.x + (b.x - a.x) * t + dz * walker.lateral
	walker.z = a.z + (b.z - a.z) * t - dx * walker.lateral
	walker.y = a.y + (b.y - a.y) * t
	walker.dx, walker.dz = dx, dz
end

function CrowdSim:_place(walker)
	place(self, walker)
end

-- A clerk: turns to a player who comes within CLERK_NOTICE (now and then: it looks for a few seconds, then goes back to
-- its own way and does not notice anybody for a while), by at most CLERK_TURN off the way it faces, eased like any turn.
function CrowdSim:_clerk(walker, dt: number, players)
	local target = walker.home
	if walker.look > 0 then
		walker.look -= dt
		local nearest, nx, nz = CrowdSim.CLERK_NOTICE, nil, nil
		for _, player in ipairs(players) do
			local reach = math.sqrt((player.x - walker.x) ^ 2 + (player.z - walker.z) ^ 2)
			if reach < nearest then
				nearest, nx, nz = reach, player.x, player.z
			end
		end
		if nx then
			local toward = math.atan2(-(nx - walker.x), -(nz - walker.z))
			local off = (toward - walker.home + math.pi) % (2 * math.pi) - math.pi
			target = walker.home + math.clamp(off, -CrowdSim.CLERK_TURN, CrowdSim.CLERK_TURN)
		else
			walker.look = 0 -- (they went away)
		end
	else
		walker.cool -= dt
		if walker.cool <= 0 then
			for _, player in ipairs(players) do
				if (player.x - walker.x) ^ 2 + (player.z - walker.z) ^ 2 < CrowdSim.CLERK_NOTICE ^ 2 then
					walker.look = CrowdSim.LOOK[1] + self.rng:NextNumber() * (CrowdSim.LOOK[2] - CrowdSim.LOOK[1])
					walker.cool = walker.look
						+ CrowdSim.COOL[1]
						+ self.rng:NextNumber() * (CrowdSim.COOL[2] - CrowdSim.COOL[1])
					break
				end
			end
		end
	end
	local turn = (target - walker.heading + math.pi) % (2 * math.pi) - math.pi
	local most = CrowdSim.TURN * 0.35 * dt
	walker.heading = (walker.heading + math.clamp(turn, -most, most) + math.pi) % (2 * math.pi) - math.pi
end

-- A walker at a spot: off the walk to it, facing it a few seconds, and back to where it left the walk (nothing of its
-- trip changes meanwhile). Stepping off and on at VISIT_SPEED, speed eased like any walking; turning as it goes.
function CrowdSim:_visit(walker, dt: number)
	local visit = walker.visit
	local spot = visit.spot
	local forced = nil
	if visit.phase == "stand" then
		walker.speed += math.clamp(-walker.speed, -CrowdSim.DECEL * dt, 0)
		forced = spot.heading
		visit.timer -= dt
		if visit.timer <= 0 then
			visit.phase = "back"
		end
	else
		local goalX, goalZ = spot.x, spot.z
		if visit.phase == "back" then
			goalX, goalZ = visit.leftX, visit.leftZ
		end
		local vx, vz = goalX - walker.x, goalZ - walker.z
		local dist = math.sqrt(vx * vx + vz * vz)
		if dist > 1e-3 then
			walker.dx, walker.dz = vx / dist, vz / dist
		end
		local want = math.min(VISIT_SPEED, 3 * dist + 0.6)
		walker.speed += math.clamp(want - walker.speed, -CrowdSim.DECEL * dt, CrowdSim.ACCEL * dt)
		local step = walker.speed * dt
		if dist <= math.max(step, 0.08) then
			walker.x, walker.z = goalX, goalZ
			walker.speed = 0
			if visit.phase == "to" then
				visit.phase = "stand"
				visit.timer = CrowdSim.STAND[1] + self.rng:NextNumber() * (CrowdSim.STAND[2] - CrowdSim.STAND[1])
			else
				spot.taken = nil
				walker.visit = nil
				place(self, walker)
				return
			end
		else
			walker.x += walker.dx * step
			walker.z += walker.dz * step
			forced = math.atan2(-walker.dx, -walker.dz)
		end
	end
	self:_face(walker, dt, forced)
end

-- A place to wait for the lamp at the far end of a walker's walk: free, near the front and near the walker, with nobody
-- standing on the way to it. nil when the crossing has none left.
function CrowdSim:_slot(walker)
	local at = self.graph.slotsAt[walker.to]
	local list = at and at[walker.next]
	if not list then
		return nil
	end
	local best, least = nil, math.huge
	for order, slot in ipairs(list) do
		if slot.taken == nil then
			local vx, vz = slot.x - walker.x, slot.z - walker.z
			local far = math.max(math.sqrt(vx * vx + vz * vz), 1e-3)
			local cost = order + far * 0.35
			for _, others in pairs(at) do
				for _, o in ipairs(others) do
					if o.taken then
						local rx, rz = o.x - walker.x, o.z - walker.z
						local along = (rx * vx + rz * vz) / far
						if along > 0 and along < far and math.abs(rx * vz - rz * vx) / far < 2.6 then
							cost += 6
						end
					end
				end
			end
			if cost < least then
				best, least = slot, cost
			end
		end
	end
	return best
end

-- A walker with a place at the kerb: walks to it, stands there facing the crossing, and steps off when the lamp gives
-- it time enough to get across, from where it stands.
function CrowdSim:_kerb(walker, dt: number, env: Env)
	local graph = self.graph
	local entry, onward = graph.links[walker.link], graph.links[walker.next]
	local slot = walker.kerb
	walker.waiting = false
	if env.clearFor >= (onward.length + 3) / walker.pace + 0.5 then
		walker.kerbWait -= dt
		if walker.kerbWait <= 0 then
			slot.taken, walker.kerb = nil, nil
			local node = graph.nodes[walker.to]
			local ox, oz = walker.x - node.x, walker.z - node.z
			self:_enter(walker, walker.next, walker.to)
			local far = graph.nodes[walker.to]
			local dx, dz = (far.x - node.x) / onward.length, (far.z - node.z) / onward.length
			walker.s = math.min(ox * dx + oz * dz, onward.length)
			walker.lateral = ox * dz - oz * dx
			place(self, walker)
			return
		end
	end
	local vx, vz = slot.x - walker.x, slot.z - walker.z
	local dist = math.sqrt(vx * vx + vz * vz)
	local want, forced = 0, nil
	if dist > 0.05 then
		walker.dx, walker.dz = vx / dist, vz / dist
		local cap, _, blocker = self:_social(walker, entry)
		walker.behind = blocker
		want = math.min(walker.pace * self.scale, math.sqrt(2 * 12 * dist) + 0.3)
		if walker.squeeze > 0 then
			walker.squeeze -= dt
		else
			walker.stuck = if cap < 1 or walker.blocked then walker.stuck + dt else math.max(0, walker.stuck - dt * 2)
			if walker.stuck >= STUCK then
				walker.stuck, walker.squeeze = 0, SQUEEZE
			end
			want = math.min(want, cap)
		end
		forced = if dist > 1.5 then math.atan2(-walker.dx, -walker.dz) + (walker.slip or 0) else slot.heading
	else
		walker.waiting = true
		forced = slot.heading
	end
	walker.speed += math.clamp(want - walker.speed, -CrowdSim.DECEL * dt, CrowdSim.ACCEL * dt)
	local step = walker.speed * dt
	if dist <= math.max(step, 0.05) then
		walker.x, walker.z = slot.x, slot.z
		walker.speed = 0
	else
		walker.x += walker.dx * step
		walker.z += walker.dz * step
	end
	self:_face(walker, dt, forced)
end

-- Turns a walker towards the way it is going, by at most TURN radians a second: along its walk, and from TURN_AHEAD
-- before the end of it towards the next, so it is already turning as it reaches the corner. Waiting at the kerb, or
-- standing close behind those who are, it faces the crossing. A body that stands still anywhere else keeps its heading.
-- (A walker with no heading yet takes its first at once.)
function CrowdSim:_face(walker, dt: number, forced: number?)
	local graph = self.graph
	local entry = graph.links[walker.link]
	local target = walker.way or walker.heading -- (the way it was going, whichever way its shoulders are turned)
	if walker.heading == nil or walker.speed > 0.5 then
		local lookX, lookZ = self:_lookAhead(walker, entry, TURN_AHEAD)
		target = math.atan2(-lookX, -lookZ)
	end
	local onward = walker.next and graph.links[walker.next]
	if forced then
		target = forced
	elseif
		onward
		and onward.kind == "crossing"
		and walker.speed < 1
		and walker.s > entry.length - 8
		and not graph.slotsAt[walker.to] -- (with places at the kerb, whoever found none queues facing the way they walk)
	then
		local node, far = graph.nodes[walker.to], graph.nodes[other(onward, walker.to)]
		target = math.atan2(node.x - far.x, node.z - far.z)
	end
	walker.way = target
	if walker.heading ~= nil and not forced then
		target += walker.slip or 0
	end
	if walker.heading == nil then
		walker.heading = target
	else
		local turn = (target - walker.heading + math.pi) % (2 * math.pi) - math.pi
		local most = CrowdSim.TURN * dt
		walker.heading = (walker.heading + math.clamp(turn, -most, most) + math.pi) % (2 * math.pi) - math.pi
	end
end

-- Puts a new walker part-way along a trip (a random one between two ends, never on a crossing), so a street is not
-- empty when the crowd is made. false when no trip could be found (a graph with no way between its ends).
function CrowdSim:_seedOnTrip(walker): boolean
	local graph = self.graph
	for _ = 1, 20 do
		local origin = self:_destination(nil)
		local dest = self:_destination(origin, true)
		local target = graph.ends[dest].node
		local node = graph.ends[origin].node
		local index = self:_first(dest, node)
		local route, length = {}, 0
		while index and #route <= #graph.links do
			local link = graph.links[index]
			table.insert(route, { index = index, from = node })
			if link.kind ~= "crossing" then
				length += link.length
			end
			node = other(link, node)
			if node == target then
				break
			end
			index = self:_next(dest, index, node)
		end
		if node == target and length > 0 then
			local roll = self.rng:NextNumber() * length
			for _, step in ipairs(route) do
				local link = graph.links[step.index]
				if link.kind ~= "crossing" then
					if roll < link.length then
						walker.origin, walker.dest = origin, dest
						self:_enter(walker, step.index, step.from)
						walker.s = math.max(0, math.min(roll, link.length - walker.short))
						walker.lateral = walker.side
						place(self, walker)
						self:_face(walker, 0)
						local free = not self:_crowded(walker.x, walker.z, ARRIVE_CLEAR, walker)
						if free and link.single and self:_comingThrough(walker, step.index, step.from) then
							free = false
						end
						if free then
							return true
						end
						break
					end
					roll -= link.length
				end
			end
		end
	end
	return false
end

-- Fills the crowd: `count` walkers part-way along trips between the map's ends (never on a crossing), and one
-- standing body at every post. Whoever was there before is gone.
function CrowdSim:seed(count: number)
	local graph = self.graph
	table.clear(self.walkers)
	for _, spot in ipairs(graph.spots) do
		spot.taken = nil
	end
	for _, at in pairs(graph.slotsAt) do
		for _, list in pairs(at) do
			for _, slot in ipairs(list) do
				slot.taken = nil
			end
		end
	end
	self.visible = true
	for _ = 1, if #graph.ends >= 2 then count else 0 do
		local roll, kind = self.rng:NextNumber(), CrowdSim.KINDS[#CrowdSim.KINDS]
		for _, option in ipairs(CrowdSim.KINDS) do
			roll -= option.share
			if roll < 0 then
				kind = option
				break
			end
		end
		local walker = {
			id = #self.walkers + 1,
			slip = 0, -- how far its shoulders are turned to slip past someone
			kind = kind.name,
			pace = kind.pace[1] + self.rng:NextNumber() * (kind.pace[2] - kind.pace[1]),
			speed = 0,
			lateral = 0,
			pinned = 0,
			wait = 0,
			away = 0,
			stuck = 0,
			squeeze = 0,
			yielding = false,
			passing = false,
			waiting = false,
			standing = false,
			shown = true,
		}
		if self:_seedOnTrip(walker) then
			table.insert(self.walkers, walker)
		end
	end
	for _, post in ipairs(graph.posts) do
		table.insert(self.walkers, {
			x = post.x,
			y = post.y or 0,
			z = post.z,
			heading = math.rad(post.rot or 0),
			home = math.rad(post.rot or 0), -- the way it faces when nobody is by
			look = 0, -- seconds still to spend looking at a player
			cool = 0, -- seconds before it notices another
			speed = 0,
			passing = false,
			waiting = false,
			standing = true,
			shown = true,
		})
	end
end

-- The crowd's pace from now on: 1 walks, 0 comes to a stop (over STOP_TIME).
function CrowdSim:setPace(target: number)
	self.target = math.clamp(target, 0, 1)
end

function CrowdSim:setShown(shown: boolean)
	self.visible = shown
	for _, walker in ipairs(self.walkers) do
		-- (a walker out of the world at the end of its trip stays out of it: it comes back when its time is up)
		walker.shown = shown and (walker.away or 0) <= 0
	end
end

-- How a player ahead holds a walker up: the pace left to it (0 to 1) and which way to step (-1, 0, 1:
-- towards its right, nowhere, towards its left), and whether anyone is close at all.
local function mind(walker, players): (number, number, boolean)
	local pace, step, close = 1, 0, false
	for _, player in ipairs(players) do
		local rx, rz = player.x - walker.x, player.z - walker.z
		if rx * rx + rz * rz < 9 then
			close = true
		end
		local ahead = rx * walker.dx + rz * walker.dz
		local left = rx * walker.dz - rz * walker.dx
		if ahead > 0 and ahead < CrowdSim.NOTICE and math.abs(left) < CrowdSim.SHOULDER then
			-- Step to the side the player is not on. Squarely in the way, slow down the nearer they
			-- are, to a stop at arm's length; with room to pass their shoulder, only ease off.
			step = if left >= 0 then -1 else 1
			local room = if math.abs(left) < CrowdSim.SQUARELY
				then (ahead - 2) / (CrowdSim.NOTICE - 2)
				else 0.5 + ahead / CrowdSim.NOTICE
			pace = math.min(pace, math.clamp(room, 0, 1))
		end
	end
	return pace, step, close
end

-- Onto the next walk from where it stands: its place beside the old walk's line, measured along and across the new one,
-- so it turns the corner without a sideways jump and drifts over to its own side again as it goes.
function CrowdSim:_onto(walker)
	local graph = self.graph
	local node = graph.nodes[walker.to]
	local ox, oz = walker.x - node.x, walker.z - node.z
	self:_enter(walker, walker.next, walker.to)
	local onto = graph.links[walker.link]
	local far = graph.nodes[walker.to]
	local length = math.max(onto.length, 1e-3)
	local dx, dz = (far.x - node.x) / length, (far.z - node.z) / length
	walker.s = math.clamp(ox * dx + oz * dz, -BEFORE, length)
	-- (never pulled in at once: it eases onto a narrower walk)
	walker.lateral = ox * dz - oz * dx
end

-- How far two bodies are in each other, arms and all (0 when they are apart): the least their boxes overlap along any of
-- the boxes' sides.
function CrowdSim.inside(a, b): number
	local x, z = b.x - a.x, b.z - a.z
	local ha, hb = a.heading or 0, b.heading or 0
	local least = math.huge
	for turn = 0, 3 do
		local axis = (if turn < 2 then ha else hb) + (turn % 2) * math.pi / 2
		local over = reachAcross(ha - axis) + reachAcross(hb - axis) - math.abs(x * math.cos(axis) - z * math.sin(axis))
		if over <= 0 then
			return 0
		end
		least = math.min(least, over)
	end
	return least
end

-- How far a walker is in those it must not step into, together: whoever is ahead of it, going its way or standing
-- (somebody coming the other way is slipped past; whoever is behind minds it).
function CrowdSim:_inside(walker): number
	local sum = 0
	local cx, cz = math.floor(walker.x / CELL), math.floor(walker.z / CELL)
	for gx = cx - 1, cx + 1 do
		for gz = cz - 1, cz + 1 do
			for _, o in ipairs(self.grid[cellKey(gx, gz)] or {}) do
				local who = o.walker
				local rx, rz = who.x - walker.x, who.z - walker.z
				if who ~= walker and who.shown and math.abs(rx) < 4.1 and math.abs(rz) < 4.1 then
					if rx * walker.dx + rz * walker.dz > 0.2 then
						if o.fixed or o.dx * walker.dx + o.dz * walker.dz > SAME then
							sum += CrowdSim.inside(walker, who)
						end
					end
				end
			end
		end
	end
	return sum
end

-- Nobody takes a step, or a turn, that puts it further into somebody ahead: what of the step can be kept is kept (on along its
-- walk, or only sideways), the rest is not taken. `was` is where it stood before the step.
function CrowdSim:_hold(walker, was)
	walker.blocked = false
	local brake = math.max(0, was.speed - CrowdSim.DECEL * was.dt) -- (held up it slows as fast as anyone can, never at once)
	if walker.squeeze > 0 or walker.passing or not walker.shown or (walker.away or 0) > 0 then
		return
	end
	local after = self:_inside(walker)
	if after <= 0.02 then
		return
	end
	local x, z, heading = walker.x, walker.z, walker.heading
	walker.x, walker.z, walker.heading = was.x, was.z, was.heading
	local before = self:_inside(walker) + 0.005
	if after <= before then
		walker.x, walker.z, walker.heading = x, z, heading
		return
	end
	-- (the turn alone may be what does not fit)
	walker.x, walker.z = x, z
	if self:_inside(walker) <= before then
		return
	end
	walker.heading = heading
	if walker.link == was.link and not walker.kerb and not walker.visit then
		local lateral = walker.lateral
		walker.lateral = was.lateral
		place(self, walker)
		if self:_inside(walker) <= before then
			return
		end
		walker.s, walker.lateral = was.s, lateral
		place(self, walker)
		if self:_inside(walker) <= before then
			walker.speed, walker.blocked = brake, true
			return
		end
		walker.s, walker.lateral = was.s, was.lateral
		place(self, walker)
	elseif walker.link == was.link then
		walker.x, walker.z = was.x, was.z
	else
		return -- (it has just turned onto its next walk: it sorts itself out from there)
	end
	walker.speed, walker.blocked = brake, true
	if self:_inside(walker) > before then
		walker.heading = was.heading
	end
end

function CrowdSim:step(dt: number, env: Env)
	local was = self.was
	local graph = self.graph
	local ease = dt / CrowdSim.STOP_TIME
	self.scale += math.clamp(self.target - self.scale, -ease, ease)
	self:_grid()
	for _, walker in ipairs(self.walkers) do
		was.x, was.z, was.heading = walker.x, walker.z, walker.heading
		was.s, was.lateral, was.link = walker.s, walker.lateral, walker.link
		was.speed, was.dt = walker.speed, dt
		if (walker.away or 0) > 0 then
			walker.away -= dt
			if walker.away <= 0 then
				self:_return(walker)
			end
			continue
		end
		if walker.standing then
			if walker.shown and walker.home then
				self:_clerk(walker, dt, env.players)
			end
			continue
		end
		if not walker.shown then
			continue
		end
		if walker.visit then
			self:_visit(walker, dt)
			self:_hold(walker, was)
			continue
		end
		if walker.kerb then
			self:_kerb(walker, dt, env)
			self:_hold(walker, was)
			continue
		end
		local entry = graph.links[walker.link]
		local want = walker.pace * self.scale
		local goal = walker.side
		-- A stop it planned on this walk comes due: it steps off to the spot if nobody has taken it meanwhile.
		if walker.plan then
			if walker.s >= walker.planAt - 0.2 and walker.s < walker.planAt + 1.5 then
				local spot = walker.plan
				walker.plan = nil
				if
					spot.taken == nil
					and not walker.waiting
					and not self:_crowded(spot.x, spot.z, ARRIVE_CLEAR, walker)
				then
					spot.taken = walker
					walker.visit = { spot = spot, phase = "to", leftX = walker.x, leftZ = walker.z }
					self:_visit(walker, dt)
					self:_hold(walker, was)
					continue
				end
			elseif walker.s >= walker.planAt + 1.5 then
				walker.plan = nil
			end
		end
		-- The lamp will have it wait: it makes for a place of its own at the kerb.
		local ahead = walker.next and graph.links[walker.next]
		if ahead and ahead.kind == "crossing" and entry.kind ~= "crossing" and entry.length - walker.s < KERB_REACH then
			local far = math.max(entry.length - walker.s, 0) + ahead.length
			if env.clearFor < far / walker.pace + 0.5 then
				local slot = self:_slot(walker)
				if slot then
					slot.taken, walker.kerb = walker, slot
					walker.kerbWait = self.rng:NextNumber() * 0.6
					walker.plan = nil
					self:_kerb(walker, dt, env)
					continue
				end
				-- (none left: it stands back from the kerb, out of the way of whoever comes over or goes by)
				if graph.slotsAt[walker.to] then
					walker.short = math.min(KERB_BACK, entry.length)
				end
			end
		end
		-- The others about it: held back behind someone in its way, steering round or away from them.
		local cap, around, blocker = self:_social(walker, entry)
		walker.behind = blocker
		walker.yielding = false
		if around then
			goal = around
		end
		-- The kerb: wait there until the lamp gives time enough to get across.
		local onward = walker.next and graph.links[walker.next]
		walker.waiting = false
		if onward and onward.kind == "crossing" and walker.s >= entry.length - walker.short then
			local needs = (entry.length - walker.s + onward.length) / walker.pace + 0.5
			if env.clearFor < needs then
				walker.waiting = true
				walker.held = true
			elseif walker.held then
				-- (Nobody steps off at the very same instant.)
				walker.held = false
				walker.wait = self.rng:NextNumber() * 0.6
			end
		end
		local idle = walker.waiting or walker.wait > 0
		-- Where it will stand still on this walk, if it will (the lamp at a kerb, a pause at the end of the walk, a narrow way
		-- that someone is coming along): it brakes to stop there rather than at the last step.
		local toEnd = entry.length - walker.s
		local stopIn = nil
		if onward and onward.kind == "crossing" then
			local remaining = toEnd - walker.short
			if remaining > -0.05 and env.clearFor < (math.max(remaining, 0) + onward.length) / walker.pace + 0.5 then
				stopIn = math.max(remaining, 0)
			end
		elseif toEnd < 9 and walker.next and graph.links[walker.next].single then
			if self:_comingThrough(walker, walker.next, walker.to) then
				stopIn = toEnd
			end
		end
		if stopIn then
			local slow = math.sqrt(2 * BRAKING * stopIn)
			cap = math.min(cap, slow)
			want = math.min(want, slow) -- (squeezing by someone, it still stops at the kerb)
		end
		-- A mark in the way (someone staged for the intro): stop short of it, for as long as it is there.
		if env.marks then
			local pace, step = mind(walker, env.marks)
			want *= pace
			if step ~= 0 then
				goal = step * entry.half
			end
		end
		-- Players in the way: step aside and slow; held up for PIN_TIME, walk through them.
		local pace, step, close = mind(walker, env.players)
		if walker.passing then
			if not close then
				walker.passing = false
				walker.pinned = 0
			end
		else
			if step ~= 0 then
				goal = step * entry.half
			end
			want *= pace
			if pace < 0.25 and not idle and self.scale > 0.5 then
				walker.pinned += dt
				if walker.pinned >= CrowdSim.PIN_TIME then
					walker.passing = true
				end
			else
				walker.pinned = math.max(0, walker.pinned - dt * 0.5)
			end
		end
		if entry.kind == "crossing" and env.cars then
			want *= CrowdSim.HURRY
		end
		-- Held back by someone in its way. A walker held up for STUCK seconds by people who are not themselves waiting
		-- for anything squeezes by for a moment (nobody is stuck for good, however the crowd has knotted itself).
		if walker.squeeze > 0 then
			walker.squeeze -= dt
		else
			if want > 2 and (cap < 1 or walker.blocked) and not idle and not stopIn and not self:_queued(walker) then
				-- (nobody pushes past those in front only to stand at the same red lamp)
				walker.stuck += dt
				if walker.stuck >= STUCK then
					walker.stuck = 0
					walker.squeeze = SQUEEZE
				end
			else
				walker.stuck = math.max(0, walker.stuck - dt * 2)
			end
			want = math.min(want, cap)
		end
		if walker.wait > 0 then
			walker.wait -= dt
		end
		-- Somebody waiting at the kerb stands in the way round the corner: it leaves its line for the next one here
		-- and finds its way past them from there.
		if
			walker.cornered
			and cap < 1
			and not idle
			and walker.speed < 2
			and toEnd < BEFORE
			and ahead
			and ahead.kind ~= "crossing"
			and not ahead.single
		then
			self:_onto(walker)
			place(self, walker)
			self:_face(walker, dt)
			continue
		end
		if idle then
			want = 0
		end
		walker.speed += math.clamp(want - walker.speed, -CrowdSim.DECEL * dt, CrowdSim.ACCEL * dt)
		walker.s += walker.speed * dt
		-- (Held back behind someone and steering round them, it shuffles sideways as it edges on.)
		-- (a narrower walk ahead: it draws in before it gets there)
		-- (and between the people waiting at a kerb, down the lane they leave open)
		if ahead and toEnd < 7 then
			local narrow = math.max(ahead.half, 0.5)
			if graph.slotsAt[walker.to] and ahead.kind ~= "crossing" then
				narrow = math.min(narrow, 0.8)
			end
			goal = math.clamp(goal, -narrow, narrow)
		end
		local steering = if around and math.abs(around - walker.lateral) > 0.05 then 3 else 0
		local slide = dt * CrowdSim.SIDESTEP * math.clamp(math.max(walker.speed, steering) / 6, 0, 1)
		walker.lateral += math.clamp(goal - walker.lateral, -slide, slide)
		-- (A walker whose step took it past the kerb before it had stopped for it looks at the lamp again: it is not let
		-- onto a crossing it has no time for.)
		if walker.s >= entry.length and not walker.waiting and onward and onward.kind == "crossing" then
			if env.clearFor < onward.length / walker.pace + 0.5 then
				walker.waiting = true
				walker.held = true
				walker.speed = 0
			end
		end
		if walker.s >= entry.length and not walker.waiting then
			walker.s = entry.length
			if walker.wait <= 0 and walker.next == nil then
				self:_arrive(walker) -- the end of its trip
			elseif
				walker.wait <= 0
				and graph.links[walker.next].single
				and self:_comingThrough(walker, walker.next, walker.to)
			then
				walker.speed = 0 -- a narrow walk takes one way at a time: it waits here for those coming along it
				walker.yielding = true
			elseif walker.wait <= 0 then
				self:_onto(walker)
			end
		end
		if walker.waiting then
			walker.s = math.min(walker.s, entry.length) -- (braking for the lamp never takes it past the kerb)
		end
		place(self, walker)
		self:_face(walker, dt)
		self:_hold(walker, was)
	end
end

-- Sight lines ------------------------------------------------------------------------------------

-- Whether the straight line between two points (the map's coordinates) passes through one of the
-- bodies ({ x, y, z }: a pillar BODY_RADIUS wide and BODY_HEIGHT tall on its y). A body either end of
-- the line stands inside (someone shoulder to shoulder with a walker) does not block it.
function CrowdSim.blocks(bodies, from: Vector3, to: Vector3): boolean
	local dx, dz = to.X - from.X, to.Z - from.Z
	local span = dx * dx + dz * dz
	local radius = CrowdSim.BODY_RADIUS * CrowdSim.BODY_RADIUS
	for _, body in ipairs(bodies) do
		local fx, fz = body.x - from.X, body.z - from.Z
		local tx, tz = body.x - to.X, body.z - to.Z
		if fx * fx + fz * fz > radius and tx * tx + tz * tz > radius then
			local t = if span > 1e-6 then math.clamp((fx * dx + fz * dz) / span, 0, 1) else 0
			local cx, cz = from.X + dx * t - body.x, from.Z + dz * t - body.z
			if cx * cx + cz * cz < radius then
				local y = from.Y + (to.Y - from.Y) * t
				local base = body.y or 0
				if y >= base and y <= base + CrowdSim.BODY_HEIGHT then
					return true
				end
			end
		end
	end
	return false
end

-- Name tags -----------------------------------------------------------------------------------------

-- How many bodies stand within `radius` of a spot.
function CrowdSim.near(bodies, x: number, z: number, radius: number): number
	local count = 0
	for _, body in ipairs(bodies) do
		if (body.x - x) ^ 2 + (body.z - z) ^ 2 <= radius * radius then
			count += 1
		end
	end
	return count
end

-- One player's cover, stepped: state = { hidden, clear }; returns whether the tag is hidden now.
function CrowdSim.cover(state, bodies, x: number, z: number, dt: number): boolean
	if not state.hidden then
		if CrowdSim.near(bodies, x, z, CrowdSim.COVER_IN) >= CrowdSim.COVER_COUNT then
			state.hidden = true
			state.clear = 0
		end
	elseif CrowdSim.near(bodies, x, z, CrowdSim.COVER_OUT) < CrowdSim.COVER_COUNT then
		state.clear = (state.clear or 0) + dt
		if state.clear >= CrowdSim.COVER_HOLD then
			state.hidden = false
		end
	else
		state.clear = 0
	end
	return state.hidden == true
end

return CrowdSim
