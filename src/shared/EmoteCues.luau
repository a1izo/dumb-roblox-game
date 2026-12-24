--!strict
-- The sounds of the emotes' moves (2026-12-24: until then every emote was silent). Each emote's cues, in order: a foot
-- landing, a slap, a crunch, a cube set down. The music under a dance is not here: that is the owner's to pick
-- (Shared/EmoteMedia SOUNDS). An emote the owner gives cues of its own in EmoteMedia.CUES plays those instead.
--
-- The moments come from the clips themselves as they were made again on 2026-12-24 (where a sole comes down, where a
-- hand stops dead: docs/agent-memory/emote-sounds.md) and from the effects (Controllers/EmoteFx), so sound, move and
-- effect meet. A clip that is made again needs its row looked at again.
--
-- A cue: { at, slot, volume?, options? }. `slot` is a name in Shared/Assets sfx (or Shared/SoundPicks), so an id the
-- owner puts there is heard here too. A clip whose sound grows into its hit starts that much earlier.

local EmoteCues = {}

export type Options = {
	pitch: number?, -- 1 when left out
	till: number?, -- cut short after this many seconds (clips with more in them than the one hit)
	every: number?, -- in a loop: only every so many turns (a laugh, a sigh: not the same one every second)
	once: boolean?, -- in a loop: the first turn only
	loud: boolean?, -- kept quiet in a case (it would carry, or pass for something that happened)
}
export type Row = { any } -- { at: number, slot: string, volume: number?, options: Options? }

-- Feet: two different soles by turns, so a run of steps is not one sound over and over.
local function steps(times: { number }, volume: number?, pitch: number?): { Row }
	local rows = {}
	for k, at in ipairs(times) do
		local slot = if k % 2 == 1 then "emStep" else "emStepTwo"
		table.insert(rows, { at, slot, volume or 0.6, { pitch = (pitch or 1) * (1 + ((k * 7) % 5 - 2) * 0.02) } })
	end
	return rows
end

-- One sound at several moments.
local function each(times: { number }, slot: string, volume: number?, options: Options?): { Row }
	local rows = {}
	for _, at in ipairs(times) do
		table.insert(rows, { at, slot, volume, options })
	end
	return rows
end

local function all(...: { Row }): { Row }
	local rows = {}
	for _, list in ipairs({ ... }) do
		table.move(list, 1, #list, #rows + 1, rows)
	end
	table.sort(rows, function(a, b)
		return a[1] < b[1]
	end)
	return rows
end

EmoteCues.ROWS = {
	-- Everyone's
	wave = { { 0.2, "emCloth", 0.5 }, { 0.98, "emSwish", 0.25 }, { 1.32, "emSwish", 0.2, { pitch = 1.1 } } },
	point = { { 0.14, "emSwish", 0.8 }, { 0.24, "emCloth", 0.9 } },
	cheer = all(
		{ { 0.15, "emCrowd", 0.35, { till = 2, loud = true } }, { 0.45, "emSwish", 0.6 }, { 1.28, "emSwish", 0.6 } },
		steps({ 0.47, 1.02, 1.72 }, 0.8)
	),
	laugh = { { 0, "emChuckle", 0.7, { every = 3 } } },
	dance = steps({ 0, 0.52, 0.62, 1.02 }, 0.5),
	salute = { { 0.42, "emCloth", 0.7 }, { 0.53, "emHeel", 0.9 }, { 1.45, "emCloth", 0.6 } },
	bow = { { 0.15, "emClothSoft", 0.6 }, { 1.5, "emClothSoft", 0.5 } },
	shrug = { { 0.3, "emCloth", 0.7 }, { 0.75, "emHmm", 0.5 }, { 1.3, "emCloth", 0.5 } },
	facepalm = { { 0.4, "emSwish", 0.3 }, { 0.56, "emPalm", 0.9 }, { 1.05, "sighDown", 0.35 } },
	highFive = { { 0.4, "emSwish", 0.5 }, { 0.57, "emFive", 1 } },
	handshake = { { 0.45, "emShake", 0.9 }, { 1.7, "emCloth", 0.4 } },

	-- Dances
	dance2 = all(
		steps({ 0.74, 1.7, 1.87 }, 0.6),
		{ { 0.18, "emSwish", 0.35 }, { 1.35, "emSwish", 0.3 }, { 1.95, "emSwish", 0.35, { pitch = 0.92 } } }
	),
	dance3 = {
		{ 0.32, "emWhoosh", 0.45 },
		{ 0.85, "emWhoosh", 0.4, { pitch = 1.08 } },
		{ 1.5, "emStep", 0.8 },
	},
	officeParty = all(
		steps({ 0.5, 0.97, 1.68, 2.75, 2.87, 4.75, 5.08, 5.7, 6.1 }, 0.6),
		{ { 1.28, "emSwish", 0.35 }, { 1.73, "emClap", 0.8 }, { 3.5, "emWhoosh", 0.4 } }
	),
	twoLeggedBop = steps({ 0, 0.3, 0.6, 0.9, 1.2, 1.5, 1.8, 2.1 }, 0.4, 1.35),
	boatAura = all(
		steps({ 1.02, 1.65, 2.52, 3.25, 4.2, 5.12, 5.68 }, 0.45),
		{ { 3.02, "emSwish", 0.35 }, { 4.6, "emSwish", 0.45 }, { 5.1, "emSwish", 0.35 } }
	),
	jackpotShuffle = all(
		steps({ 0.63, 1.43, 2.23, 3.03 }, 0.65),
		{ { 0, "emCoin", 0.35, { till = 0.6 } }, { 1.6, "emCoin", 0.3, { till = 0.6, pitch = 1.12 } } }
	),
	theClassic = all(
		steps({ 0.72, 1.37, 1.68, 2.8, 3.43, 4.53, 4.78, 5.92 }, 0.6),
		{ { 0.48, "emSwish", 0.35 }, { 2.15, "emSwish", 0.4 }, { 5.6, "emSwish", 0.4 } }
	),
	smilingLord = all(
		steps({ 0.35, 1.02, 1.9, 3.07 }, 0.55),
		each({ 1.58, 4.77 }, "emHeel", 0.8, { pitch = 0.75 }),
		{ { 0.3, "emSpark", 0.3 }, { 2.1, "emSwish", 0.4 }, { 3.05, "emWhoosh", 0.4 } }
	),
	bouncePump = all(
		steps({ 0.58, 0.95, 1.35, 2.22, 2.98, 6.25 }, 0.6),
		each({ 1.15, 1.75, 4.77 }, "emSwish", 0.35),
		each({ 2.3, 5.92 }, "emClap", 0.5)
	),
	ratDance = steps({ 0.27, 0.75 }, 0.65, 1.1),
	bunnyEars = all(
		steps({ 0.16, 0.52, 0.88, 1.25 }, 0.45, 1.2),
		{ { 0, "emSpark", 0.18 }, { 0.73, "emSpark", 0.15, { pitch = 1.12 } } }
	),
	puppetDance = all(
		each({ 0.2, 0.7, 1.2, 1.7 }, "caseString", 0.28, { pitch = 1.25, till = 0.45 }),
		each({ 0.32, 0.82, 1.32, 1.82 }, "emPuppet", 0.55)
	),
	puppetPop = all(
		steps({ 2.75, 3.37, 6.3 }, 0.6),
		each({ 0.28, 1.05, 1.67, 2.05, 2.7, 3.6 }, "emPuppet", 0.5),
		each({ 0, 3.48 }, "caseString", 0.25, { pitch = 1.25, till = 0.45 })
	),
	excuseMeSir = steps({ 0.4, 0.77, 1.2, 1.57 }, 0.6, 0.92),
	excuseMeSirUp = { { 0.4, "emWhoosh", 0.5 }, { 0.75, "emSpark", 0.5 }, { 1.15, "emStep", 0.6 } },
	glitchStep = all(
		each({ 0.6, 1.6 }, "glitch", 0.2, { till = 0.3 }),
		each({ 0.2, 0.82, 1.4, 2.02 }, "emServo", 0.35, { till = 0.3 }),
		steps({ 0.83, 1.83, 2.19 }, 0.5)
	),
	goalCelebration = {
		{ 0.35, "emStep", 0.8 },
		{ 0.6, "emStepTwo", 0.8 },
		{ 0.65, "emWhoosh", 0.7 },
		{ 1.26, "emLand", 1 },
		{ 1.3, "emCrowd", 0.8, { till = 1.7, loud = true } },
	},
	takeTheL = steps({ 0, 0.73, 0.98, 1.33 }, 0.65),
	twoWeeksNotice = all(
		steps({ 0.5, 0.75, 0.92, 1.08, 1.25, 1.42, 1.78 }, 0.7),
		{ { 0.3, "emCloth", 0.8 }, { 1.88, "winPageRip", 0.5, { till = 0.4 } }, { 2.18, "emPages", 1 } }
	),
	animatronicWelcome = all(
		each({ 1.17, 1.75, 2.95, 4.18, 5.38, 5.98, 6.57, 8.98 }, "emServo", 0.4, { till = 0.32 }),
		steps({ 1.57, 3.37, 5.15, 6.97, 8.75 }, 0.5, 0.85)
	),

	-- Poses
	impossibleLean = { { 0.18, "emSwish", 0.5 }, { 0.6, "emWhoosh", 0.7 }, { 3.68, "emHeel", 0.9 } },
	nahIdWin = {
		{ 0.05, "emWhooshBig", 0.35, { once = true, pitch = 0.8 } },
		{ 0.1, "emCloth", 0.5, { once = true } },
	},
	jawlineCheck = { { 0.22, "emCloth", 0.6 }, { 1.8, "emGlint", 0.7 } },
	theEyebrow = { { 0.8, "emDrum", 0.8, { till = 0.25 } } },
	itsYou = { { 0.1, "emSwish", 0.8 }, { 0.25, "emLand", 0.6 }, { 0.26, "emDrum", 0.6, { till = 0.25 } } },
	menacingPose = {
		{ 0.05, "emCloth", 0.7, { once = true } },
		{ 0.55, "slam", 0.45, { once = true, till = 2.5 } },
	},
	menacingPose2 = { { 0.05, "emCloth", 0.7, { once = true } }, { 0.5, "emSpark", 0.5, { once = true } } },
	menacingPose3 = { { 0.05, "emCloth", 0.7, { once = true } }, { 0.2, "emWhooshBig", 0.6, { once = true } } },
	menacingPose4 = {
		{ 0.05, "emCloth", 0.7, { once = true } },
		{ 0.5, "clockTick", 0.6, { once = true, till = 0.5, pitch = 0.7 } },
	},
	menacingPose5 = {
		{ 0.05, "emCloth", 0.7, { once = true } },
		{ 0.4, "emSwish", 0.5, { once = true } },
		{ 0.55, "emSwish", 0.5, { once = true, pitch = 1.1 } },
		{ 0.7, "emSwish", 0.5, { once = true, pitch = 0.95 } },
		{ 0.85, "emSwish", 0.5, { once = true, pitch = 1.06 } },
	},
	menacingPose6 = { { 0.05, "emCloth", 0.7, { once = true } }, { 0.4, "emCoin", 0.5, { once = true, till = 0.6 } } },
	lowBattery = {
		{ 0.5, "emBeep", 0.5, { loud = true } },
		{ 1.3, "emBeep", 0.45, { loud = true, pitch = 0.9 } },
		{ 1.75, "emPowerDown", 0.6, { till = 2.2, loud = true } },
		{ 2.7, "sizzleOut", 0.3, { till = 0.6, loud = true } },
	},
	lowBatteryCharge = {
		{ 0.35, "emPowerUp", 0.6 },
		{ 0.45, "boltZap", 0.25, { till = 0.3 } },
		{ 1.07, "emLand", 0.5 },
		{ 1.45, "emSpark", 0.7 },
	},
	deducing = { { 1.0, "emHmm", 0.4, { every = 4 } } },
	think = { { 1.9, "emHmm", 0.35, { every = 5, pitch = 0.94 } } },
	aceCrouch = { { 1.83, "emClothSoft", 0.35, { every = 2 } } },
	footScratch = each({ 0.3, 0.88, 1.4, 1.95 }, "emScuff", 0.5),
	hairTwirl = { { 0.1, "emClothSoft", 0.35, { once = true } } },
	twoFingerGrip = { { 0.1, "emClothSoft", 0.4, { once = true } }, { 0.8, "phonePing", 0.3, { every = 4 } } },
	reapersCackle = { { 0, "emCackle", 0.55, { every = 3, loud = true } } },

	-- The cutscene emotes
	justAsPlanned = {
		{ 1.95, "introTokyoDrone", 0.45, { till = 3, loud = true } },
		{ 3.55, "emLand", 0.8 },
		{ 3.55, "emDrum", 0.9, { till = 0.25 } },
		{ 4.9, "emEvil", 0.8, { loud = true } },
		{ 4.98, "duelRattle", 0.5 },
		{ 7.75, "emGlint", 0.8 },
	},
	finalBreakdown = all(steps({ 0.95, 1.85, 3.2, 3.87, 4.55, 5.13 }, 0.5), {
		{ 0, "introTokyoDrone", 0.4, { till = 2.4, loud = true } },
		{ 2.25, "winShatter", 0.4, { loud = true } },
		{ 2.3, "emEvil", 0.9, { loud = true } },
		{ 4.25, "emDrum", 0.9, { till = 0.25 } },
	}),
	newWorld = {
		{ 0.2, "emChoir", 0.6, { till = 6, loud = true } },
		{ 1.1, "emPages", 0.8 },
		{ 2.2, "emPages", 0.9, { pitch = 1.1 } },
		{ 3.1, "emFire", 0.8, { loud = true } },
		{ 3.42, "slam", 0.5, { loud = true } },
	},
	reapersEyes = {
		{ 1.3, "emWhooshBig", 0.5 },
		{ 1.75, "eyesOpen", 0.5, { loud = true } },
		{ 2.4, "heartbeat", 0.6, { loud = true } },
	},

	-- With props
	coinFlip = { { 0.55, "emCoin", 0.8, { till = 0.8 } }, { 1.35, "emCatch", 0.5 }, { 1.55, "emPalm", 0.6 } },
	appleBite = { { 0.93, "emApple", 1 } },
	appleToss = {
		{ 0.42, "emSwish", 0.4 },
		{ 1.25, "emCatch", 0.6 },
		{ 1.47, "emSwish", 0.4 },
		{ 2.3, "emCatch", 0.6 },
	},
	appleTossThrow = { { 0.3, "emWhoosh", 0.7 }, { 1.12, "emWings", 0.8 } },
	chip = { { 0.45, "chipBag", 0.5, { till = 0.9 } } },
	chipEat = { { 0.3, "chipCrunch", 0.8 }, { 0.75, "chipChew", 0.4, { till = 1.2 } } },
	chipAndPen = {
		{ 1.0, "duelChair", 0.7 }, -- (the desk comes down, then the chair and what is on it)
		{ 1.25, "emLand", 0.9 },
		{ 1.5, "emCatch", 0.5 },
		{ 1.62, "chipBag", 0.4, { till = 0.4 } },
		{ 1.95, "caseStand", 0.3, { till = 0.8 } },
		{ 3.2, "penScratch", 0.7, { till = 1.4 } },
		{ 4.95, "chipBag", 0.6, { till = 0.5 } },
		{ 7.05, "chipCrunch", 1 },
		{ 7.5, "chipChew", 0.35, { till = 0.6 } },
		{ 9.1, "emSlab", 0.35, { till = 0.9, pitch = 1.2 } },
	},
	writeAir = {
		{ 0.35, "emStroke", 0.6, { till = 0.8 } },
		{ 1.2, "emStroke", 0.6, { till = 0.8, pitch = 1.08 } },
		{ 2.23, "emGlint", 0.5 },
	},
	furiousScribbling = { { 0.05, "penScratch", 0.7, { till = 2.2, pitch = 1.15 } } },
	furiousScribblingSlash = {
		{ 0.05, "penScratch", 0.8, { till = 1, pitch = 1.2 } },
		{ 1.1, "emSwish", 0.7 },
		{ 1.2, "winPageRip", 0.5, { till = 0.4 } },
		{ 1.7, "bookShut", 0.8 },
	},
	preDawnBonk = all(each({ 0.75, 1.25, 1.75 }, "emBonk", 0.8), {
		{ 0.57, "emStep", 0.6 },
		{ 1.07, "emStepTwo", 0.6 },
		{ 1.57, "emStep", 0.6 },
		{ 2.2, "emWhoosh", 0.7 },
		{ 2.55, "emBonkBig", 1 },
	}),
	blindfoldLift = { { 0.1, "emCloth", 0.5, { once = true } } },
	blindfoldLiftUp = {
		{ 0.35, "emCloth", 0.8 },
		{ 0.55, "emWhooshBig", 0.6 },
		{ 0.9, "emGlint", 0.7 },
	},
	chairPerch = { { 1.65, "caseStand", 0.2, { every = 2, till = 0.8 } } },
	takeTheThrone = {
		{ 0, "emHiss", 0.5, { till = 2 } },
		{ 0.3, "emSlab", 0.7, { till = 1.5 } },
		{ 1.8, "slam", 0.35, { till = 2.5 } },
		{ 1.82, "emGlint", 0.6 },
		{ 2.3, "emSwish", 0.6 },
		{ 2.95, "emLand", 0.8 },
		{ 6.9, "emHiss", 0.4, { till = 1.4 } },
		{ 7.0, "emSlab", 0.6, { till = 1, pitch = 0.92 } },
		{ 7.67, "emStep", 0.8 },
	},
	sugarTower = each({ 1.1, 1.9, 2.7, 3.5, 4.7 }, "emCube", 0.8, { till = 0.12 }),
	sugarTowerAdd = { { 1.4, "emCube", 0.9, { till = 0.12 } } },
	sugarTowerTopple = { { 1.4, "emCube", 0.9, { till = 0.12 } }, { 1.65, "emTumble", 0.7, { pitch = 1.9 } } },
	diceTower = each({ 1.0, 1.7, 2.4, 3.1, 3.8, 4.7 }, "emDie", 0.7, { till = 0.12 }),
	diceTowerAdd = { { 1.4, "emDie", 0.8, { till = 0.12 } } },
	diceTowerTopple = { { 1.4, "emDie", 0.8, { till = 0.12 } }, { 1.65, "emDie", 1, { pitch = 0.92 } } },
	strawberryOnTop = {
		{ 0.9, "emFork", 0.8 },
		{ 2.75, "emFork", 0.6, { pitch = 1.1 } },
		{ 3.0, "chipChew", 0.3, { till = 0.6 } },
	},
	chocolateSnap = {
		{ 0.15, "chipBag", 0.25, { till = 0.4 } },
		{ 0.75, "emSnap", 1 },
		{ 1.95, "emSnap", 0.9, { pitch = 0.94 } },
	},
	fortySeconds = all(each({ 0.85, 1.3, 1.75, 2.2, 2.65, 3.1 }, "clockTick", 0.6, { till = 0.3 }), {
		{ 3.45, "heartbeat", 0.9, { loud = true } },
	}),

	-- Strolls, standing (walking, the body's own steps are heard; Walk It Off's cuts: EmoteFx/WalkItOff)
	theLongClimb = steps({ 0, 0.55, 0.98, 1.45 }, 0.55, 0.85),
	griddy = each({ 0.47, 0.95, 1.43, 1.93 }, "emHeel", 0.8),
	mushroomStroll = steps({ 0, 1.62 }, 0.35, 1.25),

	-- Duos (the rally's hits: DuoController)
	matchPointServe = steps({ 0.28, 0.68 }, 0.3, 1.2),
	cuffedLead = { { 0.3, "cityCuffs", 0.35, { every = 2, till = 0.8, loud = true } } },
} :: { [string]: { Row } }

return EmoteCues
