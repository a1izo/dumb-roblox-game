-- Each map's own mechanic, kept in one place so nothing else checks map ids:
--   TokyoDistrict    : the scramble's lights, its cars and the crowd that crosses with them
--   UniversityCampus : tracks in the snow, seen by everyone
--   TaskForceHQ      : nothing of its own (the Muerto's blackout darkens every map)
-- A mechanic is a module returning { start, stop, onPhase?, onPhaseEnd?, stageMarks?, debug? }.
-- Every hook runs protected: a bug in a map's mechanic warns, it never ends a match.

local Services = script.Parent.Parent:WaitForChild("Services")
local Match = require(Services:WaitForChild("Match"))

export type Context = {
	map: any, -- MapService's info for the built map (model, layout, origin, builder, zones...)
	rng: Random,
	matchId: number,
}

export type Mechanic = {
	start: (Context) -> (),
	stop: () -> (),
	onPhase: ((string) -> ())?,
	onPhaseEnd: ((string) -> ())?,
	stageMarks: (({ any }) -> ())?, -- the intro's cast (each with .cf): marks the map keeps clear
	debug: ((string, any) -> string?)?,
}

local Mechanics = {}

local current: Mechanic? = nil
local currentId: string? = nil

local function call(name: string, ...: any)
	local mechanic = current :: any
	local fn = mechanic and mechanic[name]
	if type(fn) ~= "function" then
		return nil
	end
	local ok, result = pcall(fn, ...)
	if not ok then
		warn(
			string.format("[DeathsGambit] %s's mechanic failed in %s: %s", tostring(currentId), name, tostring(result))
		)
		return nil
	end
	return result
end

local function moduleFor(mapId: string): Mechanic?
	local child = script:FindFirstChild(mapId)
	if not child or not child:IsA("ModuleScript") then
		return nil
	end
	local ok, mechanic = pcall(require, child)
	if not ok then
		warn("[DeathsGambit] " .. mapId .. "'s mechanic did not load: " .. tostring(mechanic))
		return nil
	end
	return mechanic :: Mechanic
end

function Mechanics.start(map)
	Mechanics.stop()
	if not map or type(map.id) ~= "string" then
		return
	end
	current = moduleFor(map.id)
	currentId = map.id
	call("start", { map = map, rng = Match.rng, matchId = Match.id } :: Context)
end

-- Runs a mechanic given as a table, as if it were map `id`'s (the specs use it).
function Mechanics.adopt(id: string, mechanic: Mechanic, context: Context?)
	Mechanics.stop()
	current = mechanic
	currentId = id
	call("start", context or { map = { id = id }, rng = Match.rng, matchId = Match.id } :: Context)
end

function Mechanics.stop()
	if current then
		call("stop")
	end
	current = nil
	currentId = nil
	-- Whatever the mechanic changed about sight goes back to normal.
	Match.occluder = nil
	Match.sightScale = { eyes = 1 }
end

function Mechanics.onPhase(phase: string)
	call("onPhase", phase)
end

function Mechanics.onPhaseEnd(phase: string)
	call("onPhaseEnd", phase)
end

function Mechanics.stageMarks(cast: { any }?)
	if type(cast) == "table" then
		call("stageMarks", cast)
	end
end

-- The debug panel: passes a command to the running map's mechanic.
function Mechanics.debug(command: string, args: any): string?
	return call("debug", command, args)
end

function Mechanics.currentId(): string?
	return currentId
end

return Mechanics
