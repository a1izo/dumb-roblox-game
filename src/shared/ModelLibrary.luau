--!strict
-- The props and scenes made in Blender (art/export/DeathsGambitModels_<Set>.fbx for the props,
-- DeathsGambitMaps_<Venue>.fbx for each venue's scene) after they are imported with Studio's 3D
-- importer. The importer drops its result into Workspace; install() (server, at
-- start) moves every import it can find into ReplicatedStorage.DeathsGambitAssets, so it is
-- hidden, anchored and reachable from clients. get(key) then returns a ready model: scaled to
-- the size in ModelCatalog, turned upright, glow parts turned Neon, and pivoted at its bottom
-- centre ("bottom") or its middle ("centre"). Without an import it returns nil and callers
-- build their part-made stand-ins, so the game works either way.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Catalog = require(script.Parent.ModelCatalog)
local Expected = require(script.Parent.ImportVersions)

local ModelLibrary = {}

export type Info = {
	size: { number },
	pivot: string,
	material: string,
	collide: boolean,
	glow: { { number } }?,
	lights: { any }?, -- the lights it carries (placed by the map builder, see SceneBuilder)
	flames: { { number } }?, -- where its flames burn: { x, y, z, height } from its pivot (World/Flames lights them)
	anchor: { number }?, -- where maps put its foot (x, z from its pivot), when not the middle
	set: string?, -- which import it comes in ("Core": DeathsGambitModels_Core.fbx, "Tokyo": DeathsGambitModels_Tokyo.fbx)
	base: string?, -- a map's own model of a shared prop: the prop it stands for (shown until its set's import lands)
	-- A station look's slot for the game's screen: the middle of its face from the station's
	-- origin (x, y, z), its size (w, h) and how far its top leans back (degrees).
	screen: { at: { number }, size: { number }, tilt: number? }?,
	tris: number?, -- triangles, for the debug line-up
	-- A prop in pieces that move by themselves (Death's Manual, see ManualBook): the pieces' meshes
	-- are <key>_<part>; hinge: a point of the line each turns about, from the pivot; turn: how far
	-- each turns to lie open (degrees); page: the open page the game writes on, and its ruling.
	parts: { string }?,
	hinge: { [string]: { number } }?,
	turn: { [string]: number }?,
	page: {
		at: { number },
		size: { number },
		first: number,
		pitch: number,
		count: number,
		margin: number,
	}?,
}

local STORE_NAME = "DeathsGambitAssets"
-- The case maps' and the lobby's scenes are built by the server alone (into Workspace, which sends each player only
-- the map in play), so they are kept in ServerStorage, off every player's device: before 2026-11-11 a phone held all
-- five venues' templates (about 67 MB of imports) on top of the map it stood in.
local SERVER_STORE_NAME = "DeathsGambitServerAssets"
local SERVER_ONLY = { MapsLobby = true, MapsMeeting = true, MapsAgency = true, MapsCampus = true, MapsTokyo = true }
-- (the specs add a made-up kind of their own)
ModelLibrary.SERVER_ONLY = SERVER_ONLY
local PREFIX = "DeathsGambit"
local BIN_NAME = "DeathsGambitSuperseded"

local templates: { [string]: Model | false } = {}
local index: { [string]: Instance }? = nil

-- Axis-aligned turns tried when the imported model's shape does not match the catalog.
local TURNS = {
	CFrame.identity,
	CFrame.Angles(-math.pi / 2, 0, 0),
	CFrame.Angles(math.pi / 2, 0, 0),
	CFrame.Angles(0, 0, math.pi / 2),
	CFrame.Angles(0, math.pi / 2, 0),
}

local function store(): Instance?
	return ReplicatedStorage:FindFirstChild(STORE_NAME)
end

-- The server's own store (nil on a player's device).
local function serverStore(): Instance?
	if not RunService:IsServer() then
		return nil
	end
	return game:GetService("ServerStorage"):FindFirstChild(SERVER_STORE_NAME)
end

-- Every store this side can see: the shared one, and on the server its own.
local function stores(): { Instance }
	local list = {}
	local shared, own = store(), serverStore()
	if shared then
		table.insert(list, shared)
	end
	if own then
		table.insert(list, own)
	end
	return list
end

local function isMeshSource(instance: Instance): boolean
	return instance:IsA("MeshPart")
		or (instance:IsA("Model") and instance:FindFirstChildWhichIsA("MeshPart", true) ~= nil)
end

local importVersion: (Instance) -> (string, number, boolean)

-- The store's imports, the ones to trust first: our versioned exports, newest first, then anything else
-- (an import from before the versions, or from the game's old name, that nobody has deleted).
local function importsInOrder(root: Instance): { Instance }
	local list = {}
	for order, child in ipairs(root:GetChildren()) do
		local _, version, marked = importVersion(child)
		table.insert(list, { item = child, rank = (if marked then 1e6 else 0) + version, order = order })
	end
	table.sort(list, function(a, b)
		if a.rank ~= b.rank then
			return a.rank > b.rank
		end
		return a.order < b.order
	end)
	local out = {}
	for _, entry in ipairs(list) do
		table.insert(out, entry.item)
	end
	return out
end

-- name -> the first mesh (or model of meshes) with that name in the store, the newest import's first.
local function buildIndex(): { [string]: Instance }
	local found = {}
	for _, root in ipairs(stores()) do
		for _, import in ipairs(importsInOrder(root)) do
			for _, item in ipairs(import:GetDescendants()) do
				if found[item.Name] == nil and isMeshSource(item) then
					found[item.Name] = item
				end
			end
		end
	end
	return found
end

-- The import (a child of the store) that holds `item`.
local function importOf(item: Instance): Instance?
	local roots = stores()
	local at: Instance? = item
	while at and not table.find(roots, at.Parent :: Instance) do
		at = at.Parent
	end
	return at
end

-- The mesh called `name`; with `within`, from that import when it has one (a prop's pieces must come
-- from the same import as its body: two imports stand in different places, and a body from one with
-- pieces from another made a prop as wide as the gap between them, which the scaling then shrank to
-- nothing).
local function findSource(name: string, within: Instance?): Instance?
	if within then
		for _, item in ipairs(within:GetDescendants()) do
			if item.Name == name and isMeshSource(item) then
				return item
			end
		end
	end
	if not index then
		index = buildIndex()
	end
	local hit = (index :: { [string]: Instance })[name]
	if hit and hit.Parent then
		return hit
	end
	-- Something may have arrived since (replication, a late install): look once more.
	index = buildIndex()
	return (index :: { [string]: Instance })[name]
end

-- True for a model or folder that came from our importer runs (by name, or because it holds
-- several meshes named after catalog props).
local function looksImported(instance: Instance): boolean
	if not (instance:IsA("Model") or instance:IsA("Folder")) then
		return false
	end
	local name = instance.Name
	if name == STORE_NAME or name == BIN_NAME or name == SERVER_STORE_NAME then
		return false
	end
	if string.sub(name, 1, #PREFIX) == PREFIX then
		return instance:FindFirstChildWhichIsA("MeshPart", true) ~= nil
	end
	local known = 0
	for _, item in ipairs(instance:GetDescendants()) do
		local name = item.Name
		local ours = (Catalog :: any)[name] ~= nil or string.find(name, "^Map_")
		if item:IsA("MeshPart") and ours then
			known += 1
			if known >= 3 then
				return true
			end
		end
	end
	return false
end

local function quiet(root: Instance)
	for _, item in ipairs(root:GetDescendants()) do
		if item:IsA("BasePart") then
			item.Anchored = true
			item.CanCollide = false
			item.CanQuery = false
			item.CanTouch = false
		end
	end
end

-- Calibration --------------------------------------------------------------------------------
-- Studio's importer may scale, turn or move what it imports. Each export carries three cubes,
-- <prefix>_O at the origin, _X 64 studs along x and _Y 64 studs up; where they land tells
-- exactly how the import was changed.

export type Calibration = { toLocal: CFrame, scale: number }

local calibrations: { [string]: Calibration | false } = {}

local function positionOf(source: Instance): Vector3?
	if source:IsA("BasePart") then
		return source.Position
	elseif source:IsA("Model") then
		return (source :: Model):GetBoundingBox().Position
	end
	return nil
end

-- The import's calibration from the cubes named prefix_O/_X/_Y, or nil when they are missing.
-- toLocal turns an imported CFrame back into the one it was exported with (before scaling).
function ModelLibrary.calibration(prefix: string): Calibration?
	local cached = calibrations[prefix]
	if cached ~= nil then
		return if cached then cached else nil
	end
	local o, x, y = findSource(prefix .. "_O"), findSource(prefix .. "_X"), findSource(prefix .. "_Y")
	local po = o and positionOf(o)
	local px = x and positionOf(x)
	local py = y and positionOf(y)
	if not (po and px and py) then
		calibrations[prefix] = false
		return nil
	end
	local ex, ey = px - po, py - po
	if ex.Magnitude < 1e-3 or ey.Magnitude < 1e-3 then
		calibrations[prefix] = false
		return nil
	end
	local right = ex.Unit
	local up = (ey - right * ey:Dot(right)).Unit
	local found = {
		toLocal = CFrame.fromMatrix(po, right, up, right:Cross(up)):Inverse(),
		scale = ex.Magnitude / 64,
	}
	calibrations[prefix] = found
	return found
end

-- Whether build() gives every prop a half turn about the vertical axis, for an importer that turns
-- the mesh data (the cubes cannot show that: they only tell where the importer put each mesh).
-- Blender makes props face -Z and the file holds them that way. On 2026-09-29 the debug Prop gallery
-- showed every front facing away from its red arrow, but on 2026-10-05, in the Studio of that day
-- (0.741) the half turn ON left them backwards, so the default is OFF. The gallery's
-- "Flip facing + gallery" button tries the other setting at once.
local HALF_TURN = CFrame.Angles(0, math.pi, 0)
local facingTurn = CFrame.identity

-- True while build() gives every prop that half turn. The debug Prop gallery says so in its
-- message, so a place that still runs scripts from before the fix is easy to tell.
function ModelLibrary.facingTurned(): boolean
	return facingTurn ~= CFrame.identity
end

-- Turns the half turn on or off and forgets every prop built so far (the debug Prop gallery's
-- "Flip facing" uses it to find out which way this Studio's import needs).
function ModelLibrary.setFacingTurned(on: boolean)
	facingTurn = if on then HALF_TURN else CFrame.identity
	templates = {}
end

-- What the import and the built prop look like (orientations in degrees), for the Output.
function ModelLibrary.describeFacing(key: string): string
	local source = ModelLibrary.source(key)
	local model = ModelLibrary.get(key)
	if not source or not model then
		return key .. ": not imported"
	end
	local function yaw(cf: CFrame): string
		local rx, ry, rz = cf:ToOrientation()
		return string.format("%d/%d/%d", math.round(math.deg(rx)), math.round(math.deg(ry)), math.round(math.deg(rz)))
	end
	local part = if source:IsA("BasePart") then source else source:FindFirstChildWhichIsA("BasePart", true)
	local primary = model.PrimaryPart
	local text = string.format(
		"%s: source %s orientation %s; built primary %s, pivot %s, half turn %s",
		key,
		source.ClassName,
		if part then yaw(part.CFrame) else "?",
		if primary then yaw(primary.CFrame) else "none",
		yaw(model:GetPivot()),
		tostring(ModelLibrary.facingTurned())
	)
	model:Destroy()
	return text
end

-- The turn that undoes the importer's rotation of a prop: from the cubes in the prop's own file
-- (Calib_Props<Set>, such as Calib_PropsCore in DeathsGambitModels_Core.fbx), else nil. Each file is
-- measured on its own: two imports can come in turned differently.
local function importTurn(set: string?): CFrame?
	local cal = ModelLibrary.calibration("Calib_Props" .. (if set and set ~= "" then set else "Core"))
	return if cal then cal.toLocal.Rotation else nil
end

local function describeTurn(prefix: string): string
	local cal = ModelLibrary.calibration(prefix)
	if not cal then
		return prefix .. ": no calibration cubes"
	end
	local rx, ry, rz = cal.toLocal:Inverse():ToOrientation()
	return string.format(
		"%s: turned %d/%d/%d degrees, scale %.3f",
		prefix,
		math.round(math.deg(rx)),
		math.round(math.deg(ry)),
		math.round(math.deg(rz)),
		cal.scale
	)
end

-- Versions -----------------------------------------------------------------------------------
-- Every export carries a marker mesh DeathsGambit<Kind>_Version_<n>. When the same kind was imported more
-- than once, only the newest import is used; older ones are set aside so old and new meshes never mix.

-- The import's kind and version from its marker, and whether it has one (without, the kind is
-- the folder's own name: an early import, or your own models).
function importVersion(root: Instance): (string, number, boolean)
	for _, item in ipairs(root:GetDescendants()) do
		local kind, version = string.match(item.Name, "^DeathsGambit(%a+)_Version_(%d+)$")
		if kind then
			return kind, tonumber(version) or 0, true
		end
	end
	return root.Name, 0, false
end

-- The version of the newest import of a kind ("ModelsCore", "ModelsLobby"...; the marker's middle), or 0
-- when none is there yet. For what only a newer export carries (the icons the Core models brought in
-- version 6). Asked again until an import of that kind turns up.
local versions: { [string]: number } = {}
function ModelLibrary.version(kind: string): number
	local known = versions[kind]
	if known then
		return known
	end
	local newest = 0
	for _, root in ipairs(stores()) do
		for _, child in ipairs(root:GetChildren()) do
			if child:IsA("Model") or child:IsA("Folder") then
				local found, version, marked = importVersion(child)
				if marked and found == kind then
					newest = math.max(newest, version)
				end
			end
		end
	end
	if newest > 0 then
		versions[kind] = newest
	end
	return newest
end

local function supersede(item: Instance)
	local ServerStorage = game:GetService("ServerStorage")
	local bin = ServerStorage:FindFirstChild(BIN_NAME)
	if not bin then
		bin = Instance.new("Folder")
		bin.Name = BIN_NAME
		bin.Parent = ServerStorage
	end
	item.Parent = bin
end

-- Sets aside all but the newest import of each kind. Returns the older imports set aside.
local function setAsideOlder(root: Instance): { string }
	local groups: { [string]: { { item: Instance, version: number, order: number } } } = {}
	for order, child in ipairs(root:GetChildren()) do
		if child:IsA("Model") or child:IsA("Folder") then
			local kind, version = importVersion(child)
			groups[kind] = groups[kind] or {}
			table.insert(groups[kind], { item = child, version = version, order = order })
		end
	end
	local setAside = {}
	for kind, list in pairs(groups) do
		if #list > 1 then
			table.sort(list, function(a, b)
				if a.version ~= b.version then
					return a.version > b.version
				end
				return a.order > b.order
			end)
			for index = 2, #list do
				local older = list[index]
				supersede(older.item)
				table.insert(setAside, string.format("%s (version %d)", kind, older.version))
			end
		end
	end
	return setAside
end

-- Moves the imports of a server-only kind (SERVER_ONLY) from `shared` to `own`. Returns how many it moved.
function ModelLibrary.keepServerOnly(shared: Instance, own: Instance): number
	local moved = 0
	for _, child in ipairs(shared:GetChildren()) do
		if child:IsA("Model") or child:IsA("Folder") then
			local kind, _, marked = importVersion(child)
			if marked and SERVER_ONLY[kind] then
				child.Parent = own
				moved += 1
			end
		end
	end
	return moved
end

-- Server, once at start (before any map is built): moves imports that were left in Workspace,
-- ReplicatedStorage or ServerStorage into ReplicatedStorage.DeathsGambitAssets and reports what
-- the game can use.
function ModelLibrary.install(): { found: number, missing: { string } }
	local root = store()
	if not root then
		local folder = Instance.new("Folder")
		folder.Name = STORE_NAME
		folder.Parent = ReplicatedStorage
		root = folder
	end
	local rootInstance = root :: Instance
	local moved = {}
	local containers = { workspace, ReplicatedStorage, game:GetService("ServerStorage") }
	for _, container in ipairs(containers) do
		for _, child in ipairs(container:GetChildren()) do
			if child ~= rootInstance and looksImported(child) then
				quiet(child)
				child.Parent = rootInstance
				table.insert(moved, container.Name .. "." .. child.Name)
			end
		end
	end
	quiet(rootInstance)
	local setAside = setAsideOlder(rootInstance)
	-- The venues only the server builds from go to its own store.
	local ServerStorage = game:GetService("ServerStorage")
	local own = ServerStorage:FindFirstChild(SERVER_STORE_NAME)
	if not own then
		own = Instance.new("Folder")
		own.Name = SERVER_STORE_NAME
		own.Parent = ServerStorage
	end
	ModelLibrary.keepServerOnly(rootInstance, own :: Instance)
	for _, extra in ipairs(setAsideOlder(own :: Instance)) do
		table.insert(setAside, extra)
	end
	index = buildIndex()
	templates = {}
	calibrations = {}
	versions = {}

	local found, missing = 0, {}
	for key in pairs(Catalog :: any) do
		if (index :: { [string]: Instance })[key] then
			found += 1
		else
			table.insert(missing, key)
		end
	end
	table.sort(missing)
	local total = found + #missing
	if #moved > 0 then
		print(
			"[DeathsGambit] Moved imported models into ReplicatedStorage."
				.. STORE_NAME
				.. ": "
				.. table.concat(moved, ", ")
		)
	end
	if found == 0 then
		print(
			"[DeathsGambit] No Blender models imported yet: the game uses its part-built stand-ins. "
				.. "Import art/export/DeathsGambitModels_<Set>.fbx and DeathsGambitMaps_<Venue>.fbx with Studio's 3D importer (art/README.md)."
		)
	else
		print(string.format("[DeathsGambit] Blender models: %d of %d found.", found, total))
		if #missing > 0 and RunService:IsStudio() then
			warn("[DeathsGambit] Missing Blender models (built from parts instead): " .. table.concat(missing, ", "))
		end
	end
	local scenes = 0
	local venues = {}
	for name in pairs(index :: { [string]: Instance }) do
		if string.sub(name, 1, 4) == "Map_" then
			scenes += 1
		end
		local venue, version = string.match(name, "^DeathsGambitMaps(%a+)_Version_(%d+)$")
		if venue then
			table.insert(venues, venue .. " v" .. version)
		end
	end
	table.sort(venues)
	if #venues > 0 then
		print(string.format("[DeathsGambit] Scene imports: %s (%d meshes).", table.concat(venues, ", "), scenes))
	elseif RunService:IsStudio() then
		print(
			"[DeathsGambit] No scenes imported yet (every venue is a greybox): import art/export/DeathsGambitMaps_<Venue>.fbx."
		)
	end
	if #setAside > 0 then
		warn(
			"[DeathsGambit] Several imports of the same file: using the newest, ignoring "
				.. table.concat(setAside, ", ")
				.. ". Delete the old copies in Studio to keep the place small."
		)
	end
	-- Imports older than the scripts were written for (a checkout that was never pulled imports old files: the owner's,
	-- 2026-10-24, showed none of the new props and nothing said why). Said loudly in Studio, and kept on the store for
	-- the client's notice (World/ImportNotice).
	-- (2026-10-25: a file never imported is listed too: the owner's place had never had the Fx set and the notice
	-- said nothing of it)
	local stale = {}
	for kind, wanted in pairs(Expected :: any) do
		local have = ModelLibrary.version(kind)
		if have < wanted then
			-- ("ModelsCore" -> DeathsGambitModels_Core.fbx, "MapsLobby" -> DeathsGambitMaps_Lobby.fbx)
			local file = "DeathsGambit" .. (string.gsub(kind, "^(%a-s)(%u)", "%1_%2")) .. ".fbx"
			table.insert(
				stale,
				if have > 0
					then string.format("%s (v%d here, v%d wanted)", file, have, wanted)
					else string.format("%s (not imported yet)", file)
			)
		end
	end
	table.sort(stale)
	rootInstance:SetAttribute("StaleImports", if #stale > 0 then table.concat(stale, "; ") else nil)
	if #stale > 0 and RunService:IsStudio() then
		warn(
			"[DeathsGambit] OUT OF DATE IMPORTS: "
				.. table.concat(stale, "; ")
				.. ". Pull the latest code first (git pull in your Lgame folder), then import these files again from"
				.. " art/export with Studio's 3D importer. Until then those props show as stand-ins."
		)
	end
	if found > 0 or scenes > 0 then
		-- Every props file (one per set), measured apart.
		local prefixes, seen = {}, {}
		for _, info in pairs(Catalog :: any) do
			local set = (info :: Info).set
			if set and set ~= "" and not seen[set] then
				seen[set] = true
				table.insert(prefixes, "Calib_Props" .. set)
			end
		end
		table.sort(prefixes)
		local lines = {}
		for _, prefix in ipairs(prefixes) do
			table.insert(lines, describeTurn(prefix))
		end
		print(
			"[DeathsGambit] Import check: "
				.. table.concat(lines, "; ")
				.. ". Props get a half turn: "
				.. (if facingTurn ~= CFrame.identity then "ON" else "OFF")
				.. " (debug Prop gallery: every front should face its red arrow)."
		)
	end
	rootInstance:SetAttribute("Installed", true)
	return { found = found, missing = missing }
end

local function partsOf(instance: Instance): { BasePart }
	local parts = {}
	if instance:IsA("BasePart") then
		table.insert(parts, instance)
	end
	for _, item in ipairs(instance:GetDescendants()) do
		if item:IsA("BasePart") then
			table.insert(parts, item)
		end
	end
	return parts
end

-- <key>_Glow, <key>_Glow2, ... in order.
local function glowSources(key: string, within: Instance?): { Instance }
	local list = {}
	local first = findSource(key .. "_Glow", within)
	if first and (not within or first:IsDescendantOf(within)) then
		table.insert(list, first)
		local n = 2
		while true do
			local extra = findSource(key .. "_Glow" .. n, within)
			if not extra or (within and not extra:IsDescendantOf(within)) then
				break
			end
			table.insert(list, extra)
			n += 1
		end
	end
	return list
end

local function vector(values: { number }): Vector3
	return Vector3.new(values[1], values[2], values[3])
end

local function absolute(v: Vector3): Vector3
	return Vector3.new(math.abs(v.X), math.abs(v.Y), math.abs(v.Z))
end

-- How different two sizes are in shape (ignoring overall scale).
local function shapeError(a: Vector3, b: Vector3): number
	local na = a / math.max(a.X, a.Y, a.Z, 1e-3)
	local nb = b / math.max(b.X, b.Y, b.Z, 1e-3)
	return (na - nb).Magnitude
end

-- The flat colours a tiled prop's pieces can wear (art/scripts/maps/matlib.py FLAT; the piece is named
-- <Key>_<Colour>): painted here, with no texture, since the importer brings no picture for them. The lobby's garden
-- (props_garden.py, 2026-11-10): white petals, grey leaves, still and falling water.
local FLAT: { [string]: { color: Color3, material: Enum.Material, transparency: number, reflectance: number } } = {
	PetalWhite = {
		color = Color3.fromRGB(236, 236, 230),
		material = Enum.Material.SmoothPlastic,
		transparency = 0,
		reflectance = 0,
	},
	LeafGrey = {
		color = Color3.fromRGB(66, 68, 66),
		material = Enum.Material.SmoothPlastic,
		transparency = 0,
		reflectance = 0,
	},
	PondWater = {
		color = Color3.fromRGB(30, 32, 38),
		material = Enum.Material.Glass,
		transparency = 0.15,
		reflectance = 0.35,
	},
	-- (the wood round the golf green: props_golf.py, 2026-12-23)
	LeafDeep = {
		color = Color3.fromRGB(38, 62, 30),
		material = Enum.Material.SmoothPlastic,
		transparency = 0,
		reflectance = 0,
	},
	LeafMid = {
		color = Color3.fromRGB(64, 90, 44),
		material = Enum.Material.SmoothPlastic,
		transparency = 0,
		reflectance = 0,
	},
	LeafSun = {
		color = Color3.fromRGB(98, 122, 60),
		material = Enum.Material.SmoothPlastic,
		transparency = 0,
		reflectance = 0,
	},
	-- (the cherry blossom: props_tokyo_trees.py, 2026-12-25)
	BloomPale = {
		color = Color3.fromRGB(255, 214, 226),
		material = Enum.Material.SmoothPlastic,
		transparency = 0,
		reflectance = 0,
	},
	BloomMid = {
		color = Color3.fromRGB(248, 176, 200),
		material = Enum.Material.SmoothPlastic,
		transparency = 0,
		reflectance = 0,
	},
	BloomDeep = {
		color = Color3.fromRGB(214, 122, 158),
		material = Enum.Material.SmoothPlastic,
		transparency = 0,
		reflectance = 0,
	},
	PineDeep = {
		color = Color3.fromRGB(30, 54, 40),
		material = Enum.Material.SmoothPlastic,
		transparency = 0,
		reflectance = 0,
	},
	PineMid = {
		color = Color3.fromRGB(54, 84, 54),
		material = Enum.Material.SmoothPlastic,
		transparency = 0,
		reflectance = 0,
	},
	WaterFall = {
		color = Color3.fromRGB(196, 200, 206),
		material = Enum.Material.Glass,
		transparency = 0.35,
		reflectance = 0.1,
	},
}

local function paintFlat(part: BasePart, flat, name: string?)
	if name and name:sub(1, 5) == "Bloom" and part:FindFirstChildWhichIsA("SurfaceAppearance") then
		-- (the cherry's cards wear a picture of blossom, tinted, set on the import in Studio)
		return
	end
	part.Color = flat.color
	part.Material = flat.material
	part.Transparency = flat.transparency
	part.Reflectance = flat.reflectance
	local appearance = part:FindFirstChildWhichIsA("SurfaceAppearance")
	if appearance then
		appearance:Destroy()
	end
	if part:IsA("MeshPart") then
		pcall(function()
			(part :: MeshPart).TextureID = ""
		end)
	end
end

local function prepareGlow(part: BasePart, colour: { number }?)
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Material = Enum.Material.Neon
	if colour then
		part.Color = Color3.fromRGB(colour[1], colour[2], colour[3])
	end
	local appearance = part:FindFirstChildWhichIsA("SurfaceAppearance")
	if appearance then
		appearance:Destroy()
	end
	if part:IsA("MeshPart") then
		pcall(function()
			(part :: MeshPart).TextureID = ""
		end)
	end
	part:SetAttribute("DeathsGambitGlow", true)
end

local function build(key: string): Model?
	local info = (Catalog :: any)[key] :: Info?
	local source = findSource(key)
	if not info or not source then
		return nil
	end
	local model = Instance.new("Model")
	model.Name = key
	-- Kept when dress() renames the copy, so clients know which prop a mesh belongs to.
	model:SetAttribute("DeathsGambitProp", key)
	local import = importOf(source :: Instance)
	local main = source:Clone()
	main.Parent = model
	for _, part in ipairs(partsOf(main)) do
		part.Anchored = true
		part.CanCollide = info.collide
		part.CanQuery = info.collide
		part.CanTouch = false
		part.CastShadow = true
		local material = (Enum.Material :: any)[info.material]
		if material then
			part.Material = material
		end
	end
	for n, glowSource in ipairs(glowSources(key, import)) do
		local glow = glowSource:Clone()
		for _, part in ipairs(partsOf(glow)) do
			prepareGlow(part, info.glow and info.glow[n])
		end
		glow.Parent = model
	end
	-- Pieces that move by themselves come with the prop. An import from before it had them is not
	-- used at all: callers then build their stand-in, which has them.
	for _, name in ipairs(info.parts or {}) do
		local pieceSource = findSource(key .. "_" .. name, import)
		if not pieceSource or (import and not pieceSource:IsDescendantOf(import)) then
			model:Destroy()
			return nil
		end
		local piece = pieceSource:Clone()
		for _, part in ipairs(partsOf(piece)) do
			part.Anchored = true
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			part.CastShadow = true
			local material = (Enum.Material :: any)[info.material]
			if material then
				part.Material = material
			end
			local flat = FLAT[name]
			if flat then
				paintFlat(part, flat, name)
				part.CastShadow = false -- (petals, leaves and water by the hundred: no shadows from them)
			end
		end
		piece.Parent = model
	end

	-- Upright and facing -Z (the way it was made): undo the importer's turn, measured by the
	-- calibration cubes. Without them, pick the turn that makes the shape match the catalog
	-- (which cannot tell front from back).
	local expected = vector(info.size)
	local cf, size = model:GetBoundingBox()
	model.WorldPivot = CFrame.new(cf.Position)
	local measured = importTurn(info.set)
	if measured then
		model:PivotTo(measured * model:GetPivot())
		cf, size = model:GetBoundingBox()
		model.WorldPivot = CFrame.new(cf.Position)
	else
		local bestTurn, bestError = CFrame.identity, math.huge
		for _, turn in ipairs(TURNS) do
			local err = shapeError(absolute(turn:VectorToWorldSpace(size)), expected)
			if err < bestError - 1e-3 then
				bestTurn, bestError = turn, err
			end
		end
		if bestTurn ~= CFrame.identity then
			model:PivotTo(model:GetPivot() * bestTurn)
			model.WorldPivot = CFrame.new(model:GetPivot().Position)
			cf, size = model:GetBoundingBox()
		end
	end
	-- Then the half turn, when it is on (see facingTurn), about the prop's own centre so it stays
	-- where it is.
	local centre = cf.Position
	model:PivotTo(CFrame.new(centre) * facingTurn * CFrame.new(-centre) * model:GetPivot())
	cf, size = model:GetBoundingBox()
	model.WorldPivot = CFrame.new(cf.Position)

	-- Scale to the catalog size (the importer may have used another unit).
	local largest = math.max(expected.X, expected.Y, expected.Z)
	local actual = math.max(size.X, size.Y, size.Z)
	if actual > 0 then
		model:ScaleTo(largest / actual)
	end
	cf, size = model:GetBoundingBox()
	local pivot = if info.pivot == "bottom" then cf.Position - Vector3.new(0, size.Y / 2, 0) else cf.Position
	local primary = partsOf(main)[1]
	if primary then
		model.PrimaryPart = primary
		-- With a primary part the pivot takes that part's orientation, which carries the half turn
		-- above (and any measured turn), and PivotTo would then undo it: a prop placed upright at a
		-- yaw faced the importer's way again. The part's own pivot offset keeps the pivot upright, at
		-- the bottom or centre of the prop, so PivotTo(position * yaw) places it as it was made.
		primary.PivotOffset = primary.CFrame:Inverse() * CFrame.new(pivot)
	else
		model.WorldPivot = CFrame.new(pivot)
	end
	return model
end

-- True when the prop has been imported.
function ModelLibrary.has(key: string): boolean
	local cached = templates[key]
	if cached ~= nil then
		return cached ~= false
	end
	return findSource(key) ~= nil
end

-- A fresh copy of the prop, or nil when it is not imported.
function ModelLibrary.get(key: string): Model?
	local template = templates[key]
	if template == nil then
		local ok, result = pcall(build, key)
		if not ok then
			warn("[DeathsGambit] Could not prepare model " .. key .. ": " .. tostring(result))
		end
		template = if ok and result then result else false
		templates[key] = template
	end
	if template == false then
		return nil
	end
	return (template :: Model):Clone()
end

-- The catalog entry for a prop (size, pivot, anchor, lights, screen slot...), or nil.
function ModelLibrary.info(key: string): Info?
	return (Catalog :: any)[key]
end

-- Dresses a gameplay part with a prop: the prop is placed at part.CFrame * offset (scaled if
-- asked) and parented to the part, and the part turns invisible. The part keeps its tags,
-- attributes, prompts and collisions, so gameplay does not change. Returns the prop, or nil
-- when it is not imported (the part then stays as it was).
function ModelLibrary.dress(part: BasePart, key: string, offset: CFrame?, scale: number?): Model?
	local model = ModelLibrary.get(key)
	if not model then
		return nil
	end
	if scale and math.abs(scale - 1) > 1e-3 then
		model:ScaleTo(model:GetScale() * scale)
	end
	model.Name = "Visual"
	model:PivotTo(part.CFrame * (offset or CFrame.identity))
	model.Parent = part
	part.Transparency = 1
	for _, child in ipairs(part:GetChildren()) do
		if child:IsA("Decal") or child:IsA("Texture") then
			child.Transparency = 1
		end
	end
	return model
end

-- The size the prop was made at (studs).
function ModelLibrary.size(key: string): Vector3?
	local info = (Catalog :: any)[key] :: Info?
	return if info then vector(info.size) else nil
end

-- The imported mesh (or model of meshes) called `name`, as it came from the importer.
function ModelLibrary.source(name: string): Instance?
	return findSource(name)
end

-- Every imported mesh whose name starts with `prefix`.
function ModelLibrary.sourcesWithPrefix(prefix: string): { Instance }
	if not index then
		index = buildIndex()
	end
	local list = {}
	for name, item in pairs(index :: { [string]: Instance }) do
		if string.sub(name, 1, #prefix) == prefix then
			table.insert(list, item)
		end
	end
	table.sort(list, function(a, b)
		return a.Name < b.Name
	end)
	return list
end

-- A texture id from an imported mesh: its SurfaceAppearance colour map or its TextureID.
function ModelLibrary.textureOf(instance: Instance): string?
	for _, part in ipairs(partsOf(instance)) do
		local appearance = part:FindFirstChildWhichIsA("SurfaceAppearance")
		if appearance then
			local ok, id = pcall(function()
				return (appearance :: any).ColorMap
			end)
			if ok and type(id) == "string" and id ~= "" then
				return id
			end
		end
		if part:IsA("MeshPart") then
			local id = (part :: MeshPart).TextureID
			if id ~= "" then
				return id
			end
		end
	end
	return nil
end

-- A texture that came in on a carrier quad named "Tex_<name>" with the same import.
function ModelLibrary.carrierTexture(name: string): string?
	local source = findSource("Tex_" .. name)
	return if source then ModelLibrary.textureOf(source) else nil
end

return ModelLibrary
