--!strict
-- The VFX kit's textures by name ("VfxFlame", "VfxBurst"...; art/scripts/vfx/textures.py draws them): the id of each
-- one's carrier quad in the Fx props import (DeathsGambitModels_Fx.fbx, ModelLibrary.carrierTexture), or a stand-in
-- from Roblox's own particle textures until that file is imported. In the harness place (workspace attribute
-- DGVfxLocal) they are read from Studio's content folder, where the harness puts the PNGs, so play tests show the
-- real textures with nothing uploaded.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ModelLibrary = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ModelLibrary"))

local Tex = {}

-- Roblox's own textures standing in until the import (the closest look each has).
local STAND_IN: { [string]: string } = {
	VfxFlame = "rbxasset://textures/particles/fire_main.dds",
	VfxCandleFlame = "rbxasset://textures/particles/fire_main.dds",
	VfxSmoke = "rbxasset://textures/particles/smoke_main.dds",
	VfxDust = "rbxasset://textures/particles/smoke_main.dds",
	VfxWisp = "rbxasset://textures/particles/smoke_main.dds",
}
local SPARKLE = "rbxasset://textures/particles/sparkles_main.dds"

-- The new library's names (V1.1 to V1.6, in the Fx props file from ModelsFx 4) and the OLD texture each one wears while
-- the place has only ModelsFx 3: the closest look among the old names, so the live place never shows a sparkle while it
-- waits for the import. Every value is an old name (never another key here), so one step always ends at an old texture,
-- which is the real one when the place has the old file and a Roblox stand-in when it has nothing.
Tex.FALLBACK = {
	VfxSmokePuff = "VfxSmoke",
	VfxSmokePlume = "VfxSmoke",
	VfxDustRoll = "VfxDust",
	VfxMist = "VfxSmoke",
	VfxImpactA = "VfxBurst",
	VfxImpactB = "VfxBurst",
	VfxImpactC = "VfxBurst",
	VfxShock = "VfxRing",
	VfxGlint = "VfxFlare",
	VfxSparks = "VfxStreak",
	VfxSlashA = "VfxSlash",
	VfxSlashB = "VfxSlash",
	VfxArc = "VfxStreak",
	VfxEnergyWisp = "VfxWisp",
	VfxAshFlakes = "VfxAsh",
	VfxShards = "VfxChunk",
	VfxPaper = "VfxPage",
	VfxFeatherTumble = "VfxFeather",
	VfxCrackA = "VfxCrack",
	VfxCrackB = "VfxCrack",
	VfxScorch = "VfxSmoke",
	VfxSigil = "VfxCircle",
	-- ModelsFx 5 (V1.2's light fire sheets): the old flames, until the place has the Fx file at 5
	VfxFire = "VfxFlame",
	VfxFireBurst = "VfxBurst",
	VfxCandle = "VfxCandleFlame",
} :: { [string]: string }

-- Remade after the Fx file was imported: worn in place of the file's own until its next import (then take the line out).
local REMADE: { [string]: string } = {
	VfxMist = "rbxassetid://127818090399681", -- 2026-12-24: round, where the file's was a soft square
	-- 2026-12-25 (art/scripts/vfx/redraw.py): these were flat cartoon shapes; same grids, same share of the cell
	VfxSmokePuff = "rbxassetid://128208293514783", -- (this and the next are 16 finer frames now: Vfx/Sheets)
	VfxDustRoll = "rbxassetid://71826521332931",
	VfxDust = "rbxassetid://105445199343462",
	VfxSmoke = "rbxassetid://92162980828255",
	VfxChunk = "rbxassetid://133682032894407",
	VfxAsh = "rbxassetid://109836626401364",
	VfxFeather = "rbxassetid://93568859194573",
	VfxMoth = "rbxassetid://109134145055046",
	VfxBurst = "rbxassetid://119323551447411",
	VfxImpactC = "rbxassetid://132776919457623",
}

-- Old names that wear a newer picture of the same thing (same grid, same loop): the first flames were plain cones.
local WEARS: { [string]: string } = {
	VfxFlame = "VfxFire",
	VfxCandleFlame = "VfxCandle",
}

local found: { [string]: string } = {}

-- The texture's id ("" for none at all).
function Tex.id(name: string): string
	if workspace:GetAttribute("DGVfxLocal") then
		return "rbxasset://textures/dg_vfx_harness/" .. name .. ".png"
	end
	local known = found[name]
	if known then
		return known
	end
	local id = REMADE[name] or ModelLibrary.carrierTexture(WEARS[name] or name)
	if id and id ~= "" then
		found[name] = id
		return id
	end
	local old = Tex.FALLBACK[name]
	if old then
		return Tex.id(old)
	end
	return STAND_IN[name] or SPARKLE
end

-- True when the real texture is there (imported, or the harness's), not a stand-in.
function Tex.real(name: string): boolean
	if workspace:GetAttribute("DGVfxLocal") then
		return true
	end
	if found[name] then
		return true
	end
	local id = REMADE[name] or ModelLibrary.carrierTexture(name)
	return id ~= nil and id ~= ""
end

return Tex
