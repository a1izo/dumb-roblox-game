--!strict
-- How the Tokyo crowd looks. The server builds each body once (Maps/Mechanics/TokyoDistrict/Looks) and every client
-- clones them for its walkers; which body a walker wears is worked out from its number and the match's seed, the same on
-- every client. They are civilians, never in the players' suit (the owner, 2026-10-28).
--
-- Forty-five people, each put together by hand (2026-12-25, the owner: "they look hideous and sometimes their bodies clip
-- with their clothes"; they had been mixed at random, a third of them in clothes built from boxes). Clothes and faces are
-- painted (art/scripts/crowd_clothing.py and crowd_faces.py), so nothing can come through them; hair is from the catalog.
-- Long hair never goes with a backpack: the two cut through each other.

local CrowdLooks = {}

-- the classic shirt and trouser pictures, and the faces
CrowdLooks.TOPS = {
	suitBlack = 83945762872663,
	suitGrey = 137046880206052,
	suitNavy = 75140224244765,
	suitWoman = 90287633504846,
	trench = 83487816165733,
	trenchWoman = 99833832271680,
	coatNavy = 128338055094961,
	coatCharcoal = 140073864200081,
	coatRose = 110233295473866,
	puffer = 125220583808078,
	pufferRed = 73130392048943,
	bomber = 105758515022913,
	hoodieGrey = 79069378178607,
	hoodieTeal = 140506470749564,
	hoodieBlack = 132505090771557,
	knitCream = 103275061639187,
	knitRust = 102838722029012,
	knitStripe = 102010063412896,
	cardigan = 91189923365279,
	cardiganSchool = 107321031358613,
	shirtOffice = 127658256404980,
	shirtTie = 124676631708951,
	blazerBoy = 121838349601177,
	blazerGirl = 116977500666105,
	sailor = 112457483360137,
	gakuran = 121415879747917,
	denim = 134488464571091,
} :: { [string]: number }
CrowdLooks.LEGS = {
	slacksBlack = 74412731057074,
	slacksGrey = 122029521146116,
	slacksNavy = 84406782759425,
	chinos = 138426980008380,
	jeans = 71777683758484,
	jeansBlack = 85318102397590,
	jeansWide = 83991353245142,
	trousersWoman = 88745538376044,
	skirtNavy = 108685636897783,
	skirtPlaid = 94015679267845,
	skirtLong = 87699483513859,
	skirtBlack = 122942596078375,
	trenchLegs = 116431314338065,
	trenchWomanLegs = 130706341900956,
	coatNavyLegs = 122141621614244,
	coatCharcoalLegs = 115133726885111,
	coatRoseLegs = 80287830490860,
} :: { [string]: number }
CrowdLooks.FACES = {
	man1 = 88104476831066,
	man2 = 81820525446746,
	man3 = 131653795243641,
	man4 = 132264850556805,
	man5 = 86392847060873,
	manMask = 84087792201046,
	woman1 = 140121798854300,
	woman2 = 120040047612079,
	woman3 = 136056773751227,
	woman4 = 81317063162971,
	womanMask = 88446121607326,
} :: { [string]: number }
-- catalog hair (one the catalog takes down only drops that body back to hair built from a few parts)
CrowdLooks.HAIR = {
	sidePart = 140337901235139,
	receding = 17694876242,
	sweep = 114955226312669,
	middle = 13206026793,
	messyPart = 16499957125,
	bowl = 15277825360,
	fluffy = 18652855805,
	quiff = 98495643417523,
	crop = 12670613421,
	stylishPart = 115269684526684,
	tousled = 78101123874367,
	shortFluffy = 135813241586266,
	layered = 17452142149,
	longBangs = 132886363872505,
	layeredLong = 98673872219491,
	bob = 15702973337,
	shortBob = 93946293493948,
	neatBob = 127869072130548,
	roundBob = 137817691295365,
	brownLong = 103424013914603,
	brownLayered = 110383955118187,
	brownBob = 15703095452,
	brownShort = 139470311088222,
	lowBun = 73185568193351,
	neatBun = 100637001383417,
	messyBun = 137858225629518,
	shortGirl = 17403235542,
	shortLayered = 120551556425232,
	looseBun = 93431114240473,
} :: { [string]: number }

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

-- (kept a little dark: the street lamps bleach anything paler)
CrowdLooks.SKIN = {
	rgb(212, 178, 152),
	rgb(204, 166, 138),
	rgb(196, 157, 128),
	rgb(184, 144, 113),
	rgb(166, 124, 93),
	rgb(156, 112, 82),
	rgb(122, 86, 64),
	rgb(96, 66, 50),
}
CrowdLooks.UMBRELLAS = { rgb(38, 38, 46), rgb(44, 56, 96), rgb(200, 204, 208) }

-- face, top, legs, hair, skin, and what they carry: a school or day pack ("pack"), a briefcase ("case"), a paper
-- shopping bag ("shopping") or an umbrella (1 to 3 of UMBRELLAS)
local PEOPLE: { { any } } = {
	{ "man1", "suitBlack", "slacksBlack", "sidePart", 2, "case" },
	{ "woman1", "trenchWoman", "trenchWomanLegs", "brownLong", 1 },
	{ "man1", "hoodieGrey", "jeans", "fluffy", 3, "pack" },
	{ "woman4", "sailor", "skirtNavy", "bob", 1, "pack" },
	{ "man4", "trench", "trenchLegs", "receding", 4, "umbrella1" },
	{ "woman2", "suitWoman", "trousersWoman", "neatBun", 2, "case" },
	{ "man5", "puffer", "jeansBlack", "stylishPart", 3 },
	{ "woman1", "cardigan", "skirtLong", "longBangs", 2, "shopping" },
	{ "man3", "shirtOffice", "slacksGrey", "bowl", 1 },
	{ "manMask", "coatCharcoal", "coatCharcoalLegs", "sweep", 5 },
	{ "woman4", "knitCream", "jeansWide", "brownBob", 2 },
	{ "man2", "suitGrey", "slacksGrey", "quiff", 3, "umbrella2" },
	{ "woman3", "blazerGirl", "skirtPlaid", "shortBob", 1, "pack" },
	{ "man1", "denim", "chinos", "messyPart", 6 },
	{ "woman1", "coatRose", "coatRoseLegs", "lowBun", 2, "shopping" },
	{ "man5", "blazerBoy", "slacksGrey", "middle", 1, "pack" },
	{ "woman2", "puffer", "skirtBlack", "layeredLong", 3 },
	{ "man1", "knitRust", "chinos", "layered", 4 },
	{ "womanMask", "knitStripe", "trousersWoman", "messyBun", 2, "shopping" },
	{ "man3", "coatNavy", "coatNavyLegs", "sidePart", 2, "umbrella3" },
	{ "woman4", "hoodieTeal", "jeans", "shortLayered", 1 },
	{ "man2", "shirtTie", "slacksNavy", "crop", 3, "case" },
	{ "woman1", "sailor", "skirtNavy", "roundBob", 2, "pack" },
	{ "man1", "gakuran", "slacksBlack", "bowl", 1, "pack" },
	{ "woman3", "trenchWoman", "trenchWomanLegs", "neatBob", 7, "umbrella3" },
	{ "man5", "bomber", "jeansBlack", "tousled", 5 },
	{ "woman2", "cardiganSchool", "skirtPlaid", "shortGirl", 1, "pack" },
	{ "manMask", "hoodieBlack", "jeansBlack", "shortFluffy", 8 },
	{ "woman1", "knitCream", "skirtLong", "layeredLong", 3 },
	{ "man4", "suitNavy", "slacksNavy", "receding", 4, "umbrella1" },
	{ "woman4", "denim", "skirtBlack", "brownLayered", 6 },
	{ "man3", "cardiganSchool", "slacksNavy", "fluffy", 2, "pack" },
	{ "woman2", "coatRose", "coatRoseLegs", "brownShort", 2, "umbrella3" },
	{ "man2", "coatCharcoal", "coatCharcoalLegs", "quiff", 3, "case" },
	{ "womanMask", "blazerGirl", "skirtPlaid", "roundBob", 1, "pack" },
	{ "man1", "pufferRed", "jeans", "sweep", 3, "pack" },
	{ "woman3", "shirtOffice", "skirtBlack", "looseBun", 2 },
	{ "man5", "knitStripe", "jeansWide", "middle", 4 },
	{ "woman1", "suitWoman", "skirtBlack", "lowBun", 2, "case" },
	{ "man4", "coatNavy", "coatNavyLegs", "crop", 3 },
	{ "woman4", "pufferRed", "jeansWide", "longBangs", 1 },
	{ "man1", "suitNavy", "slacksNavy", "stylishPart", 2, "case" },
	{ "woman2", "hoodieGrey", "jeansBlack", "neatBob", 5, "pack" },
	{ "man3", "trench", "trenchLegs", "layered", 1, "case" },
	{ "manMask", "gakuran", "slacksBlack", "crop", 2, "pack" },
}

CrowdLooks.COUNT = #PEOPLE

export type Look = {
	name: string,
	face: number,
	top: number,
	legs: number,
	hair: number,
	skin: Color3,
	carry: string?, -- "pack", "case", "shopping"
	umbrella: Color3?,
}

-- The look of body `index` (1 to COUNT).
function CrowdLooks.make(index: number): Look
	local person = PEOPLE[(index - 1) % #PEOPLE + 1]
	local carry = person[6] :: string?
	local umbrella = if carry then string.match(carry, "^umbrella(%d)$") else nil
	return {
		name = person[1] .. " " .. person[2],
		face = CrowdLooks.FACES[person[1]],
		top = CrowdLooks.TOPS[person[2]],
		legs = CrowdLooks.LEGS[person[3]],
		hair = CrowdLooks.HAIR[person[4]],
		skin = CrowdLooks.SKIN[person[5]],
		carry = if umbrella then nil else carry,
		umbrella = if umbrella then CrowdLooks.UMBRELLAS[tonumber(umbrella) :: number] else nil,
	}
end

-- Which body walker `number` wears, of `count` built: spread over all of them.
function CrowdLooks.bodyFor(number: number, seed: number, _standing: boolean, count: number): number
	if count <= 0 then
		return 0
	end
	return (number * 7 + seed) % count + 1
end

return CrowdLooks
