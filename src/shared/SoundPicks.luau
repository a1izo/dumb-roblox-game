--!strict
-- Sounds chosen for the slots the owner has not filled (their word of 2026-12-22: "for the sfx pick any you find online").
-- All are free sounds from Roblox's Creator Store, most of them from the Pro Sound Effects and APM libraries Roblox
-- licenses for every experience. They only ever fill a gap: an id the owner puts in Shared/Assets always plays instead.
--
-- volume: the clip measured in Studio and brought level with the owner's own sounds. start: seconds of silence at the head
-- of the clip, skipped so that a hit lands on its moment (Audio/Sfx). stop: seconds it plays for, when the clip holds
-- several takes one after another. speed: how fast it plays. also: other takes of the same thing, one of them picked each time; a
-- loop with others plays them one after another. over: the owner chose this one over the id in Shared/Assets.
-- fallback: what plays while Roblox blocks it (with over).
--
-- Require this before reading Assets.sfx for an id (Audio/AudioCheck and Services/ClipLengths do).

local Assets = require(script.Parent.Assets)

local SoundPicks = {}

export type Take = { id: string, volume: number, start: number?, stop: number? }
export type Pick = {
	id: string,
	volume: number,
	start: number?,
	stop: number?,
	speed: number?,
	also: { Take }?,
	over: boolean?,
	fallback: string?,
}

SoundPicks.sfx = {
	uiHover = { id = "9119717950", volume = 0.45 }, -- Switch Clicks Metallic Dull Pops 7 (ProSoundEffects)
	toast = { id = "9126073001", volume = 1.2 }, -- Synth Sparkle Tone High Pitch Bell Tone Ding (ProSoundEffects)
	coin = { id = "9113849731", volume = 0.6 }, -- Coin Throws 2 (ProSoundEffects)
	flashChime = { id = "9126073001", volume = 1.6, start = 0.09 }, -- Synth Sparkle Tone High Pitch Bell Tone Ding (ProSoundEffects)
	select = { id = "9120089181", volume = 0.9 }, -- Toggle Switches Moviola Editing Machine 7 (ProSoundEffects)
	holdTick = { id = "12222170", volume = 1 }, -- switch.wav (Roblox)
	slam = { id = "9125404320", volume = 0.82 }, -- Boom Impact Deep Distant Thumping Hits Boomi (ProSoundEffects)
	glitch = { id = "9126160991", volume = 0.62, start = 0.35, stop = 0.55, speed = 1.7 }, -- Video Static Distortion Short And Long Burst (ProSoundEffects)
	stamp = { id = "9125482360", volume = 1.35, start = 0.28 }, -- Date Stamp Big Office Impact Squeak Reverber (ProSoundEffects)
	error = { id = "9120757022", volume = 1.6 }, -- Window Knocks 8 (ProSoundEffects)
	flatline = { id = "9114373480", volume = 2, stop = 8 }, -- Fast Beeps Turn On Constant Alarm Like 2 (ProSoundEffects)
	bell = { id = "9113804175", volume = 2.4 }, -- Church Bell Single Hits Double At Head 2 (ProSoundEffects)
	gavel = { id = "9114559389", volume = 0.81 }, -- Gavel Hits Big Impacts Reverberant 5 (ProSoundEffects)
	eyesOpen = { id = "9120697984", volume = 1.14, start = 0.43 }, -- Whoosh By Howling Wind Light Rumbling 6 (ProSoundEffects)
	wisp = { id = "9114618924", volume = 3.5 }, -- Glass Tinks 5 (ProSoundEffects)
	hauntWhisper = { id = "9126213993", volume = 2.47, start = 0.20 }, -- Whisper Bursts Unintelligible Eerie Evil Gho (ProSoundEffects)
	hauntMist = { id = "9114229142", volume = 4, start = 0.67 }, -- Eerie Wind Distant Airy Swells 1 (ProSoundEffects)
	hauntFlicker = { id = "9114247527", volume = 3.8 }, -- Electricity Static 23 (ProSoundEffects)
	tokyoStationBed = { id = "9112888887", volume = 2.25 }, -- Train Station 2 (ProSoundEffects)
	introTokyoDrone = { id = "9125637103", volume = 5 }, -- Magic Growl Eerie Tonal Swells Sporadic Ratt (ProSoundEffects)
	bookShut = { id = "9118833191", volume = 0.7 }, -- Scrapbook Close 1 (ProSoundEffects)
	doorRiser = { id = "9126102694", volume = 0.73 }, -- Time Warp Searing Build Up Large Suck Rumble (ProSoundEffects)
	mapOfficeHum = { id = "9112838060", volume = 1.88 }, -- Office Hallway Ambience 2 (ProSoundEffects)
	mapRainGlass = { id = "9112856768", volume = 4.4 }, -- Rain On Window 3 (ProSoundEffects)
	mapServerHum = { id = "9112825373", volume = 10 }, -- Machine Room 3 (ProSoundEffects)
	mapPhoneRing = { id = "9117304992", volume = 4 }, -- Phone Ring Czech Mid- 1950S Dual Bell 3 (ProSoundEffects)
	mapSirenFar = { id = "9112871933", volume = 3.46 }, -- Siren Composite 2 (ProSoundEffects)
	mapHelicopter = { id = "9125390086", volume = 0.43 }, -- Bell Huey Helicopter Short Maneuver Overhead (ProSoundEffects)
	mapWindSnow = { id = "9125515916", volume = 2.3 }, -- Eastern Wind Constant Resonant Humming Ambie (ProSoundEffects)
	mapHeaterHum = { id = "9125446564", volume = 0.15 }, -- Command Room Tone Deep Air Conditioning Hum (ProSoundEffects)
	mapTowerBell = { id = "9113804171", volume = 3.2 }, -- Church Bell Single Hits Double At Head 4 (ProSoundEffects)
	mapBreakerClunk = { id = "9125626478", volume = 3.4 }, -- Lever Mechanism Crank Clicks Big Metal Clunk (ProSoundEffects)
	mapPowerDown = { id = "9117869522", volume = 1.38, start = 0.43 }, -- Power Down 3 (ProSoundEffects)
	mapPowerUp = { id = "9117887138", volume = 2.5, start = 0.31 }, -- Power Up Sweeteners 3 (ProSoundEffects)
	mapCarHorn = { id = "9114402206", volume = 0.64, start = 0.20 }, -- Ferrari 308 Car Honking Dual Air Horns 1 (ProSoundEffects)
	mapCarPass = { id = "9120392379", volume = 3.3, start = 0.35, stop = 8 }, -- Vehicle Pass By Through Water 2 (ProSoundEffects)
	mapPianoFar = { id = "76529307551065", volume = 0.5, over = true, fallback = "1838635121" }, -- In The Pool On Old Piano, the owner's upload; else Sad End (APMOfficial)
	-- (the owner: "a lot of them cycling through": seven newsreaders and a weather report)
	mapNewsRadio = {
		id = "9117088979", -- News Report Single Voice Talking Male 4 (ProSoundEffects)
		volume = 1.61,
		also = {
			{ id = "9117089087", volume = 1.61 },
			{ id = "9117088813", volume = 1.61 },
			{ id = "9117088690", volume = 1.61 },
			{ id = "9117088825", volume = 1.61 },
			{ id = "9117089056", volume = 1.61 },
			{ id = "9117089172", volume = 1.61 },
			{ id = "9120626872", volume = 2.2 },
		},
	},
	mapWindWaste = { id = "9114057128", volume = 6 }, -- Desert Wind Whistley Light Gusts 2 (ProSoundEffects)
	mapRiftHum = { id = "9114353038", volume = 2 }, -- Evil Drone Deep Airy Swell 1 (ProSoundEffects)
	winRain = { id = "1516791621", volume = 1.25 }, -- Rain Effect (Roblox)
	winBookShut = { id = "9113549210", volume = 0.9 }, -- Book Impact 2 (ProSoundEffects)
	winCandleOut = { id = "9120439676", volume = 3 }, -- Vocal Blows 2 (ProSoundEffects)
	winThunder = { id = "9120016256", volume = 1.11 }, -- Thunder Cracks Big Rumbling Blasts Booming 3 (ProSoundEffects)
	winWind = { id = "9119462099", volume = 1 }, -- Spiraling Wind Data Tunnel Travelling 1 (ProSoundEffects)
	winPagesTear = { id = "9118182688", volume = 0.84, start = 0.65 }, -- Rip Paper 17 (ProSoundEffects)
	winCityDie = { id = "9117871125", volume = 0.78 }, -- Power Down 1 (ProSoundEffects)
	winGodhood = { id = "9126005605", volume = 1.81, start = 0.18 }, -- Sting Rumble Deep Church Bell Ringing Hummin (ProSoundEffects)
	winOfficeHum = { id = "9112838060", volume = 0.75 }, -- Office Hallway Ambience 2 (ProSoundEffects)
	winStringSnap = { id = "9113453106", volume = 0.67, start = 0.13 }, -- Blade Scrape Guitar String 2 (ProSoundEffects)
	winStamp = { id = "9125482087", volume = 1.32, start = 0.11 }, -- Date Stamp Big Office Impact Squeak Reverber (ProSoundEffects)
	winVoid = { id = "9113732046", volume = 0.55 }, -- Cavernous Winds Empty Eerie Gusts Tonal 1 (ProSoundEffects)
	winKingFall = { id = "9118693444", volume = 0.24, start = 0.24 }, -- Rocks Tumble 1 (ProSoundEffects)
	winShatter = { id = "9114590265", volume = 1.18 }, -- Glass Break 2 (ProSoundEffects)
	winPiecesLight = { id = "9119447936", volume = 2, start = 0.52 }, -- Sparkle Bell Tree Wind Chimes 1 (ProSoundEffects)
	winArchive = { id = "9116969965", volume = 2 }, -- Morning Birds 2 (ProSoundEffects)
	winPageRip = { id = "9125724621", volume = 0.61 }, -- Paper Tear Fast Harsh Rip Rustling Movement  (ProSoundEffects)
	winMatchStrike = { id = "71757268954484", volume = 0.72 }, -- match strike/ignite (Alika0946)
	winPageBurn = { id = "139669129335038", volume = 0.27 }, -- Burning (Random Games By Me)
	winBagSeal = { id = "9117410289", volume = 2.4, start = 0.24 }, -- Plastic Bag Handling Crunchy Cellophane 12 (ProSoundEffects)
	winPress = { id = "9112879448", volume = 1.07 }, -- Street Crowd 2 (ProSoundEffects)
	winShutters = { id = "9113689411", volume = 0.43 }, -- Camera Surreal 35 Mm Motor Drive Shutter 1 (ProSoundEffects)
	winCourtBell = { id = "9113804573", volume = 1.17, start = 0.50 }, -- Church Bell Tolling 2 (ProSoundEffects)
	winFire = { id = "9112780462", volume = 2.5, start = 0.46 }, -- Fireplace Constant Burning Flame 4 (ProSoundEffects)
	winFireRoar = { id = "9114428748", volume = 0.41, start = 0.31 }, -- Fireball Burning Whoosh By 2 (ProSoundEffects)
	winPieceFlick = { id = "9114125742", volume = 0.53 }, -- Dominoes Smack 3 (ProSoundEffects)
	winFarClatter = { id = "9117266254", volume = 1.6, start = 0.56 }, -- Pebble Drop Roll Stone Impact On Concrete 1 (ProSoundEffects)
	bodyFall = { id = "9113481839", volume = 1.5, start = 0.08 }, -- Body Fall Wood 2 (ProSoundEffects)
	trainDoors = { id = "9114301371", volume = 3.6, stop = 2.9 }, -- Elevated New York City Subway Door 2 (ProSoundEffects)
	penStop = { id = "9117286180", volume = 2.5 }, -- Pen Taps Many Versions 5 (ProSoundEffects)
	bookImpact = { id = "9113549210", volume = 1.85 }, -- Book Impact 2 (ProSoundEffects)
	screenStatic = { id = "9125773804", volume = 0.5 }, -- Police Radio Call Male Voice Scratchy Static (ProSoundEffects)
	introEyeOpen = { id = "9125641284", volume = 2.1, start = 0.3 }, -- Magic Synth Stinger Glassine Multi Tone Burs (ProSoundEffects)
	introAmbience = { id = "9114353539", volume = 0.69 }, -- Evil Drone Eerie 2 (ProSoundEffects)
	loadAppleFall = { id = "9125805781", volume = 0.87, start = 0.08 }, -- Rising Whoosh Hissing Build Up Ascending Swo (ProSoundEffects)
	loadAppleCatch = { id = "9113818931", volume = 1.1 }, -- Cloth Flap 12 (ProSoundEffects)
	realmDrone = { id = "9112795571", volume = 0.26 }, -- Hollow Rumble 2 (ProSoundEffects)
	-- (slots of their own: Assets.luau does not name them, an id written there would win)
	ticketDing = { id = "9114303091", volume = 0.6, start = 0.1 }, -- Elevator Bell Synth Chimes 6 (ProSoundEffects)
	cough = { id = "9113948412", volume = 0.9, start = 0.2 }, -- Cough Dry 2 (ProSoundEffects)
	coughHard = { id = "9113948416", volume = 0.7, start = 0.1 }, -- Cough Dry 3 (ProSoundEffects)
	machineButton = { id = "9114214520", volume = 2 }, -- Dvd Player Button 12 (ProSoundEffects)
	machineTurn = { id = "9116982658", volume = 0.65 }, -- Motor Whir Big Machine Swivels 2 (ProSoundEffects)
	machineShake = { id = "9116797013", volume = 5 }, -- Metal Rattle Thick Shake 1 (ProSoundEffects)
	machineDrop = { id = "9113704038", volume = 0.9 }, -- Candy Machine Coin Drops Insert Vending 4 (ProSoundEffects)
	machineCreak = { id = "9116604303", volume = 2.7 }, -- Metal Door Creak 2 (ProSoundEffects)
	machineCrash = { id = "9116546593", volume = 0.72, start = 0.1 }, -- Metal Crash 4 (ProSoundEffects)
	laundryDone = { id = "9113084010", volume = 0.9, start = 0.25 }, -- Alarm Beeps 4 (ProSoundEffects)
	-- A broken heart
	dishDown = { id = "9117656338", volume = 1.6, stop = 0.89 }, -- Plates Moving Dishes 2 (ProSoundEffects)
	domeLift = { id = "9117852307", volume = 2, start = 0.18 }, -- Pot Lid Metal Scrapes 1 (ProSoundEffects)
	heartCrack = { id = "9114858605", volume = 0.6, start = 0.2 }, -- Ice Crackle Large Block Cracks 2 (ProSoundEffects)
	glassTip = { id = "9125740909", volume = 5, start = 0.16 }, -- Pipe Ring Offs Soft Ringing Clinking Impacts (ProSoundEffects)
	wineDrip = { id = "9126190654", volume = 0.6, start = 1.5 }, -- Water Drips Into Filled Bowl Cave Water Drop (ProSoundEffects)
	billDown = { id = "9125557102", volume = 0.5 }, -- File Folder Picking Up Setting Down Flapping (ProSoundEffects)
	carChirp = { id = "9113718962", volume = 1.35, start = 0.15 }, -- Car Alarm Chirp 1 (ProSoundEffects)
	carKeys = { id = "9116176803", volume = 4 }, -- Keys Jingle 1 (ProSoundEffects)
	carKeyDrop = { id = "9116179357", volume = 0.3, start = 0.25 }, -- Keys Movement 17 (ProSoundEffects)
	dataScan = { id = "9114647895", volume = 2, start = 0.12 }, -- Graphic Movement Computer Scrolling Beeps 1 (ProSoundEffects)
	ghostIn = { id = "9114274627", volume = 4 }, -- Electric Whoosh Bys In Groups Buzzy 9 (ProSoundEffects)
	gateOpen = { id = "9125973984", volume = 0.9, start = 0.15 }, -- Spaceship Blast High Pitch Energy Charge Up (ProSoundEffects)
	-- Walrider
	filmBeep = { id = "9118777239", volume = 5 }, -- Scanner Beeps 5 (ProSoundEffects)
	filmZoom = { id = "9119015058", volume = 2.6 }, -- Servo Short Bursts Whir Mostly Slow Jerky 1 (ProSoundEffects)
	filmHiss = { id = "9120426781", volume = 0.4 }, -- Video Static Distortion Short Bursts Rizzy 7 (ProSoundEffects)
	filmStatic = { id = "9120426781", volume = 0.5, start = 0.25 }, -- Video Static Distortion Short Bursts Rizzy 7 (ProSoundEffects)
	filmDrop = { id = "9117507083", volume = 0.5, start = 1.2 }, -- Plastic Drop 4 (ProSoundEffects)
	filmRoom = { id = "9112775175", volume = 0.95 }, -- Eerie Ambience 1 (ProSoundEffects)
	chairRoll = { id = "9120658777", volume = 4.5 }, -- Wheel Squeak Old Squeaky Wheel No Grease 2 (ProSoundEffects)
	gaspScared = { id = "9114029789", volume = 0.45 }, -- Death Gasp Pained Gasps Short Inhales 1 (ProSoundEffects)
	swarmBuzz = { id = "9113752989", volume = 0.6 }, -- Central Core Hive Buzzing Insect Swarm 1 (ProSoundEffects)
	swarmRush = { id = "9120736182", volume = 0.4, start = 0.5 }, -- Whoosh Suction 1 (ProSoundEffects)
	-- and I.. am.. (2026-12-23)
	armourMove = { id = "9113157481", volume = 0.3, start = 0.18 }, -- Armor Metal Clanks To Ground 1 (ProSoundEffects)
	ashFall = { id = "9118769842", volume = 5 }, -- Sand Pour Falling On Cement Shaking Bag 5 (ProSoundEffects)
	ashRush = { id = "9119679154", volume = 1.6, start = 0.2 }, -- Surf Sweeteners High Pitch Water Sprays 21 (ProSoundEffects)
	coreDown = { id = "9117870559", volume = 0.7 }, -- Power Down 1 (ProSoundEffects)
	fingerSnap = { id = "9114427347", volume = 1.5 }, -- Finger Snap 12 (ProSoundEffects)
	snapWave = { id = "9125934472", volume = 1.4 }, -- Shockwave Impact Huge Whooshing In Build Up (ProSoundEffects)
	stoneHum = { id = "9125548386", volume = 0.45 }, -- Energy Pass Bys Slow Buzzing Synth Drone Hum (ProSoundEffects)
	stoneIn = { id = "9125730331", volume = 1.3 }, -- Phasey Synth Mostly Short Bursts Bleeps Beep (ProSoundEffects)
	stoneRing = { id = "9126073318", volume = 1 }, -- Synth Sparkle Tone High Pitch Bell Tone Ding (ProSoundEffects)
	warWind = { id = "9114228918", volume = 0.35 }, -- Eerie Wind Constant 4 (ProSoundEffects)
	-- (Dead by selection, 2026-12-23)
	phonePing = { id = "9125397351", volume = 1.4 }, -- Blip Tone Single High Pitch Synth Blip Stacc (ProSoundEffects)
	nightCrickets = { id = "9112764546", volume = 0.45 }, -- Crickets Night 1 (ProSoundEffects)
	owlFar = { id = "9117181540", volume = 0.6 }, -- Owl Hooting Reverberant Several 1 (ProSoundEffects)
	sighDown = { id = "9113586280", volume = 5 }, -- Breath Exhale 20 (ProSoundEffects)
	starFall = { id = "9125646918", volume = 2.5, start = 0.9 }, -- Magic Whooshes Pass Bys Metallic Shimmering (ProSoundEffects)
	stoneDrag = { id = "9125883698", volume = 1.5 }, -- Rock Scrape On Concrete Constant Dragging (ProSoundEffects)
	stoneTake = { id = "9117508898", volume = 0.22, start = 0.45 }, -- Plastic Flashlight 8 (ProSoundEffects)
	-- (Struck by Lightning, 2026-12-23)
	greenBirds = { id = "9112748214", volume = 2.4 }, -- Birds Exterior Ambience 1 (ProSoundEffects)
	stormLeaves = { id = "9120018216", volume = 1.2, start = 0.2 }, -- Thunder Distant Boom Thud Rapid Hits 21 (ProSoundEffects)
	putt = { id = "9114626660", volume = 3 }, -- Golf Ball Impact On Concrete Exterior 1 (ProSoundEffects)
	clubSwish = { id = "9119637509", volume = 3, start = 1.3 }, -- Stick Swishes 1 (ProSoundEffects)
	groanLost = { id = "9116453396", volume = 4 }, -- Male Reaction 1 (ProSoundEffects)
	boltStrike = { id = "9116282544", volume = 0.8, start = 1.57 }, -- Lightning Strike Sharp Hissing Crack 1 (ProSoundEffects)
	boltZap = { id = "9114277402", volume = 0.9, start = 0.12 }, -- Electric Zaps 6 (ProSoundEffects)
	sizzleOut = { id = "9119166424", volume = 0.8, start = 0.15 }, -- Sizzle Short And Explosive Sear 11 (ProSoundEffects)
	coughSmoke = { id = "9113948417", volume = 1.6 }, -- Cough Human Male Reflex 1 (ProSoundEffects)
	boardCreak = { id = "9117979625", volume = 5 }, -- Purse Creak 7 (ProSoundEffects)
	grassFall = { id = "9113470020", volume = 0.7, start = 0.5 }, -- Body Fall Hay 2 (ProSoundEffects)
	ballCup = { id = "9117475241", volume = 0.7 }, -- Plastic Cup 5 (ProSoundEffects)
	-- (Choked on a Potato Chip, 2026-12-23)
	chipBag = { id = "9117410302", volume = 2, start = 0.3 }, -- Plastic Bag Handling Crunchy Cellophane 13 (ProSoundEffects)
	chipBagFall = { id = "9118183599", volume = 4.5 }, -- Ripped Chip Bag Drop 1 (ProSoundEffects)
	chipChew = { id = "9114224859", volume = 5, start = 0.8 }, -- Eating Chips 1 (ProSoundEffects)
	chipCrunch = { id = "9113660664", volume = 1.4 }, -- Cactus Crunches 1 (ProSoundEffects)
	chipGag = { id = "9120445392", volume = 0.9 }, -- Vocal Gag Choking Hocking Throaty 7 (ProSoundEffects)
	chipPop = { id = "9117848644", volume = 0.35, start = 0.13 }, -- Pops Mouth Popping Multiple Versions 7 (ProSoundEffects)
	chipTick = { id = "9117475241", volume = 0.16 }, -- Plastic Cup 5 (ProSoundEffects)
	camKnock = { id = "9116199223", volume = 0.5, start = 0.55 }, -- Knock On Glass 2 (ProSoundEffects)
	stumble = { id = "9120880067", volume = 2.6 }, -- Wood Grab Muted Thuds 15 (ProSoundEffects)
	choked = { id = "9113800064", volume = 0.55, start = 0.3 }, -- Choking Vocal 14 (ProSoundEffects)
	stabbed = { id = "9114487171", volume = 0.8 }, -- Flesh Stab 8 (ProSoundEffects)
	-- (Their Time Ran Out, 2026-12-23)
	towerTick = { id = "9116673678", volume = 0.2 }, -- Metal Impact Heavy Clunking Hits Scraping 1 (ProSoundEffects)
	watchTick = { id = "9116673678", volume = 0.09 }, -- Metal Impact Heavy Clunking Hits Scraping 1, played high (ProSoundEffects)
	clockGroan = { id = "9116636395", volume = 0.55 }, -- Metal Groan Grinding 6 (ProSoundEffects)
	clockGrind = { id = "9116493799", volume = 1.2 }, -- Mechanical Sweeteners Gear Grinds 3 (ProSoundEffects)
	clockStop = { id = "9125925375", volume = 0.7 }, -- Servo Shut Off Giant Machine Mechanical Quick (ProSoundEffects)
	clockStrain = { id = "9116457545", volume = 0.6, start = 0.25 }, -- Male Vocal Grunts Coughs Panting 3 (ProSoundEffects)
	clockGrunt = { id = "9116453659", volume = 0.7 }, -- Male Reaction 5 (ProSoundEffects)
	clockLeap = { id = "9125651836", volume = 1.2 }, -- Male Scream Short Yelling Bursts (ProSoundEffects)
	clockYell = { id = "9116452494", volume = 1.2, start = 0.2 }, -- Male Laugh 2 (ProSoundEffects)
	clockPant = { id = "9125573322", volume = 0.5 }, -- Gasps Male Deep Breaths Fast Pants Frightened (ProSoundEffects)
	clockGrab = { id = "9125681841", volume = 1.3 }, -- Metal Pole Grabs Big Single Smacking Thunks (ProSoundEffects)
	clockSwing = { id = "9125442175", volume = 0.6, start = 0.3 }, -- Cloth Whooshes Fast Whooshes Rumbling Pass Bys (ProSoundEffects)
	clockBell = { id = "9113804436", volume = 1, start = 1.6 }, -- Church Bell Tolling 1 (ProSoundEffects)
	clockWind = { id = "9113286782", volume = 4 }, -- Barstow Wind Light Blustery Low Howl 1 (ProSoundEffects)
	clockTown = { id = "9112759541", volume = 0.8 }, -- City Night Ambience 1 (ProSoundEffects)
	-- (Taken by the Dark, 2026-12-23)
	darkHouse = { id = "9113203785", volume = 1.6 }, -- Attic Wind Whistley Cold Hollow 1 (ProSoundEffects)
	darkYawn = { id = "9116453396", volume = 3.6 }, -- Male Reaction 1 (ProSoundEffects)
	darkSwitch = { id = "9120484192", volume = 1.2 }, -- Wall Light Switch 2 (ProSoundEffects)
	darkNear = { id = "9114353261", volume = 0.8, start = 1.5 }, -- Evil Drone Deep Unsetting Rumbly Keening 1 (ProSoundEffects)
	darkGasp = { id = "9125572450", volume = 0.6 }, -- Gasps Male Deep Breaths Fast Pants Frightened (ProSoundEffects)
	darkSigh = { id = "9113586280", volume = 4.5 }, -- Breath Exhale 20 (ProSoundEffects)
	darkClap = { id = "9119909331", volume = 2.6 }, -- Table Hit Hand Smacks On Wood Table 12 (ProSoundEffects)
	darkPant = { id = "9125573322", volume = 0.5 }, -- Gasps Male Deep Breaths Fast Pants Frightened (ProSoundEffects)
	darkCreak = { id = "9120829478", volume = 0.5 }, -- Wood Creak 1 (ProSoundEffects)
	darkLay = { id = "9113533383", volume = 3.5 }, -- Body Pats Cloth Hits 12 (ProSoundEffects)
	darkHit = { id = "9125484367", volume = 0.42 }, -- Deep Hits Big Reverberant Booms Rumbling Tail (ProSoundEffects)
	darkGrab = { id = "9116258509", volume = 0.38 }, -- Leg Grab Toss Body 1 (ProSoundEffects)
	darkScream = { id = "9125651408", volume = 0.34 }, -- Male Scream Short Yelling Bursts (ProSoundEffects)
	darkScreamFar = { id = "9125905515", volume = 1.8 }, -- Scream Pass Bys Individuals Running Yelling (ProSoundEffects)
	darkDrag = { id = "9113464705", volume = 2.8, start = 0.7 }, -- Bloody Body Drag 1 (ProSoundEffects)
	darkRattle = { id = "9117853414", volume = 1.8 }, -- Pot Rattle 3 (ProSoundEffects)
	darkTorch = { id = "9114481260", volume = 1.6 }, -- Flashlight Switch Plastic Slides On Off 15 (ProSoundEffects)
	darkDrop = { id = "9116614920", volume = 0.5, start = 0.52 }, -- Metal Drop Dropping Metal Flashlight 3 (ProSoundEffects)
	darkSpin = { id = "9126268243", volume = 1 }, -- Wood Hits Soft Hits With Short Hand Slide (ProSoundEffects)
	-- The Final Page (SceneDeaths/WinFinalPage)
	pageStorm = { id = "9112857056", volume = 0.9 }, -- Rain On Window 2 (ProSoundEffects)
	pageBang = { id = "9120906491", volume = 0.2, start = 0.68 }, -- Wood Impact 10 (ProSoundEffects)
	pageRattle = { id = "9118061607", volume = 0.27, start = 0.14 }, -- Rattle Door Rattle Various Versions 4 (ProSoundEffects)
	pageSplit = { id = "9126242477", volume = 0.27, start = 0.18 }, -- Wood Crate Smash Crunching Cracking Splinter (ProSoundEffects)
	pageCrash = { id = "9120957463", volume = 0.14, start = 0.22 }, -- Wood Roof Crash 1 (ProSoundEffects)
	pageBoot = { id = "9120880067", volume = 0.96 }, -- Wood Grab Muted Thuds 15 (ProSoundEffects)
	pageDrop = { id = "9119872797", volume = 0.78 }, -- Synth Whomps 8 (ProSoundEffects)
	pageFall = { id = "9113481839", volume = 0.54, start = 0.08 }, -- Body Fall Wood 2 (ProSoundEffects)
	pageInk = { id = "9113559637", volume = 0.7 }, -- Bowl Tap Hitting Whisk On Glass 1 (ProSoundEffects)
	pageBlow = { id = "9113702955", volume = 4 }, -- Candles Blow Out Airy Breath Exhale 2 (ProSoundEffects)
	-- The Final Page for the Bureau (SceneDeaths/WinFinalBureau)
	caseRain = { id = "9112856768", volume = 4 }, -- Rain On Window 3 (ProSoundEffects)
	caseLow = { id = "9112824733", volume = 0.35 }, -- Low Rumble 2 (ProSoundEffects)
	casePaper = { id = "9117230665", volume = 2.4 }, -- Paper Movement Pulling From Holder 12 (ProSoundEffects)
	caseString = { id = "9120433309", volume = 1.6 }, -- Violin String Pluck Single Notes 7 (ProSoundEffects)
	caseHum = { id = "9117324437", volume = 1.1, start = 0.33 }, -- Piano Strings Dinging Impacts 4 (ProSoundEffects)
	caseLamp = { id = "9116525396", volume = 1.3, start = 0.98 }, -- Metal Box Lid Movements 11 (ProSoundEffects)
	caseStep = { id = "9120880067", volume = 2.2 }, -- Wood Grab Muted Thuds 15 (ProSoundEffects)
	caseCoat = { id = "9113819701", volume = 0.8, start = 0.12 }, -- Cloth Flap 13 (ProSoundEffects)
	caseStand = { id = "9114495280", volume = 4, start = 1.42 }, -- Floor Creaks Short Med Wood Creaks 10 (ProSoundEffects)
	caseFound = { id = "9117323309", volume = 0.42, start = 0.08 }, -- Piano Strings Attack 4 (ProSoundEffects)
	caseGasp = { id = "9125572450", volume = 0.7, start = 0.07 }, -- Gasps Male Deep Breaths Fast Pants Frightened (ProSoundEffects)
	caseCuff = { id = "9114764161", volume = 2.2, start = 1.38 }, -- Handcuff Movement 14 (ProSoundEffects)
	caseOff = { id = "9114480271", volume = 4.5, start = 0.17 }, -- Flashlight On Off Clicks 13 (ProSoundEffects)
	casePhoto = { id = "9117310183", volume = 3.2, start = 0.08 }, -- Photograph Paper 9 (ProSoundEffects)
	casePin = { id = "9120490110", volume = 1.8, start = 0.05 }, -- Wall Switch Turning On Off Clicking Thunks 4 (ProSoundEffects)
	caseSwitch = { id = "9120484518", volume = 1.1 }, -- Wall Light Switch 2 (ProSoundEffects)
	caseCrowd = { id = "9114013354", volume = 5, start = 1 }, -- Crowd Reaction 4 (ProSoundEffects)
	caseShout = { id = "9114360486", volume = 1.4, start = 0.08 }, -- Excited Foreign Crowd 3 (ProSoundEffects)
	caseRush = { id = "9114012583", volume = 0.8, start = 1.75 }, -- Crowd Panic 2 (ProSoundEffects)
	caseOpen = { id = "9120839870", volume = 2, start = 0.95 }, -- Wood Door Open Soft Close 4 (ProSoundEffects)
	caseShut = { id = "9113817450", volume = 4, start = 1.28 }, -- Closet Door 7 (ProSoundEffects)
	caseShake = { id = "9114816002", volume = 1.1 }, -- Homey Handshake 11 (ProSoundEffects)
	duelHall = { id = "9118747853", volume = 1 }, -- Rumble Ambience Interior Wind Turbo Shaft 5 (ProSoundEffects)
	duelTick = { id = "9114560560", volume = 1.1 }, -- Gavel Movement Light Wood Impacts 5 (ProSoundEffects)
	duelGrind = { id = "9125883255", volume = 1.1, start = 0.2 }, -- Rock Scrape Huge Boulder Movement Across Dirt (ProSoundEffects)
	duelStop = { id = "9118613863", volume = 0.28 }, -- Rock Impact 22 (ProSoundEffects)
	duelSlam = { id = "9125393362", volume = 0.65, start = 0.95 }, -- Big Rocks Drop Interior Muffled Some Debris (ProSoundEffects)
	duelBoom = { id = "9120769331", volume = 0.22, start = 0.2 }, -- Wind Whoosh Sonic Boom Low End Impact 1 (ProSoundEffects)
	duelRattle = { id = "9120924745", volume = 0.3 }, -- Wood Lattice Hit Rattle Med Impact 1 (ProSoundEffects)
	duelAir = { id = "9113077334", volume = 1.2, start = 0.75 }, -- Air Whoosh Heavy Bys And Impacts 1 (ProSoundEffects)
	duelChair = { id = "9126241222", volume = 0.4 }, -- Wood Crash Interior Chair Dropping Concrete (ProSoundEffects)
	duelStep = { id = "9120880067", volume = 2.2 }, -- Wood Grab Muted Thuds 15 (ProSoundEffects)
	duelKing = { id = "9126249054", volume = 0.4 }, -- Wood Drop 4X4 Board Tip Fall On Ground Roll (ProSoundEffects)
	duelEnd = { id = "9117314551", volume = 0.5 }, -- Piano Keys Impact 1 (ProSoundEffects)
	roofRain = { id = "1516791621", volume = 2.2 }, -- Rain Effect (Roblox)
	roofPatter = { id = "9112854242", volume = 5 }, -- Rain On Canvas 2 (ProSoundEffects)
	roofDrone = { id = "9112795571", volume = 0.3 }, -- Hollow Rumble 2 (ProSoundEffects)
	roofBlip = { id = "9125397583", volume = 0.4 }, -- Blip Tone Single High Pitch Synth Blip Stacc (ProSoundEffects)
	roofBrush = { id = "9113534108", volume = 0.9, start = 0.32 }, -- Body Pats Cloth Hits 24 (ProSoundEffects)
	roofBolt = { id = "9116347612", volume = 0.25, start = 0.12 }, -- Machine Gun 11 (ProSoundEffects)
	roofStep = { id = "9117942768", volume = 4 }, -- Puddle Impact Small Footsteps 1 (ProSoundEffects)
	roofKing = { id = "9126249052", volume = 0.8, start = 0.1 }, -- Wood Drop Impacts On Concrete Small Pieces 1 (ProSoundEffects)
	roofShot = { id = "9114725473", volume = 0.2, start = 0.68 }, -- Gun Retort 3 (ProSoundEffects)
	-- God of the New World for the Bureau (measured in play 2026-12-24)
	cityWind = { id = "9112759541", volume = 1.1, start = 1 }, -- City Night Ambience 1 (ProSoundEffects)
	cityAlive = { id = "9112759541", volume = 1.8, start = 1.5 }, -- City Night Ambience 1 (ProSoundEffects)
	cityCheer = { id = "9119562307", volume = 1.1, start = 1.5 }, -- Stadium Crowd 1 (ProSoundEffects)
	cityHum = { id = "9112889082", volume = 3 }, -- Transformer Hum 1 (ProSoundEffects)
	cityCreak = { id = "9126282061", volume = 0.5, start = 0.6 }, -- Wood Strain Stress Metal Creaking Squeaking (ProSoundEffects)
	cityStuck = { id = "9116260150", volume = 0.9 }, -- Lever Two Large Metal Pulls 3 (ProSoundEffects)
	cityStrain = { id = "9116451911", volume = 0.9 }, -- Male Grunts Two Men Fighting With Spear 7 (ProSoundEffects)
	citySlam = { id = "9116673678", volume = 0.32, start = 0.08 }, -- Metal Impact Heavy Clunking Hits Scraping 1 (ProSoundEffects)
	citySpark = { id = "9116275998", volume = 0.4, start = 0.05 }, -- Lightning Flashes Quick Electrical Bursts 13 (ProSoundEffects)
	cityPower = { id = "9114583503", volume = 0.55, start = 0.05 }, -- Giant Servo Motor Powering Up 2 (ProSoundEffects)
	cityStreet = { id = "9118242144", volume = 1.2, start = 0.14 }, -- Robot Footsteps Large Metal Clunks Heavy 21 (ProSoundEffects)
	cityCuffs = { id = "9113760351", volume = 1.1 }, -- Chain Movement 5 (ProSoundEffects)
	boilerHum = { id = "9125446564", volume = 0.25 }, -- Command Room Tone Deep Air Conditioning Hum (ProSoundEffects)
	boilerKnock = { id = "9114079968", volume = 0.75 }, -- Dinosaur Footsteps Boomy Thumps 6 (ProSoundEffects)
	boilerBurst = { id = "9118833698", volume = 0.55, start = 1.36 }, -- Scrapbook Close 5 (ProSoundEffects)
	boilerPages = { id = "9118835414", volume = 1.3, start = 0.34 }, -- Scrapbook Open And Turn Pages 2 (ProSoundEffects)
	boilerThrow = { id = "9120742716", volume = 0.35 }, -- Whoosh Thick Quick Multiple Variations 2 (ProSoundEffects)
	boilerCoal = { id = "9125884196", volume = 1.6, start = 0.44 }, -- Rocks Tumble Falling Down Cliff Grit Scatter (ProSoundEffects)
	boilerCatch = { id = "9125616715", volume = 0.6 }, -- Kerosene Explosion Whooshing Poofs Crackling (ProSoundEffects)
	boilerHeart = { id = "9119882039", volume = 0.8 }, -- Synth Whomps 38 (ProSoundEffects)
	boilerRoar = { id = "9114432334", volume = 1.3, start = 0.24 }, -- Fire Burst 10 (ProSoundEffects)
	boilerBreath = { id = "9113702967", volume = 4 }, -- Candles Blow Out Airy Breath Exhale 1 (ProSoundEffects)

	-- The emotes' moves (Shared/EmoteCues names them; each clip measured in Studio on 2026-12-24)
	emStep = { id = "9114523345", volume = 1.35 }, -- Foot Stomp 3 (ProSoundEffects)
	emStepTwo = { id = "9114523358", volume = 1.1 }, -- Foot Stomp 4 (ProSoundEffects)
	emHeel = { id = "9119920545", volume = 0.5, start = 1.08 }, -- Tap On Window 11 (ProSoundEffects)
	emLand = { id = "9113524237", volume = 0.5 }, -- Body Impact 2 (ProSoundEffects)
	emScuff = { id = "9117188909", volume = 1.5 }, -- Paint Canvas 22 (ProSoundEffects)
	emClap = { id = "9114763105", volume = 0.7 }, -- Hand Clap Single Hits 13 (ProSoundEffects)
	emFive = { id = "9114796961", volume = 0.7 }, -- High Five Handshake 3 (ProSoundEffects)
	emShake = { id = "9114771586", volume = 1 }, -- Handshakes 2 (ProSoundEffects)
	emPalm = { id = "9120980030", volume = 1 }, -- Wrist Grab 43 (ProSoundEffects)
	emWhoosh = { id = "9120742729", volume = 0.7 }, -- Whoosh Thick Quick Multiple Variations 1 (ProSoundEffects)
	emWhooshBig = { id = "9120742716", volume = 0.5 }, -- Whoosh Thick Quick Multiple Variations 2 (ProSoundEffects)
	emSwish = { id = "9113305296", volume = 1 }, -- Baseball Bat Swing 2 (ProSoundEffects)
	emCloth = { id = "9113818339", volume = 0.55 }, -- Cloth Flap 1 (ProSoundEffects)
	emClothSoft = { id = "9113820124", volume = 0.22 }, -- Cloth Flap 20 (ProSoundEffects)
	emCoin = { id = "9113850466", volume = 1, start = 0.4 }, -- Coin Toss Large Metal Flipped 4 (ProSoundEffects)
	emCatch = { id = "9113299053", volume = 0.5, start = 0.3 }, -- Baseball Baseball Catch 2 (ProSoundEffects)
	emApple = { id = "9113138343", volume = 1, start = 0.6 }, -- Apple Chew 1 (ProSoundEffects)
	emCube = { id = "9117479166", volume = 0.55 }, -- Plastic Cup 16 (ProSoundEffects)
	emDie = { id = "9114073812", volume = 0.85 }, -- Dice Roll Roll On Pavement 8 (ProSoundEffects)
	emTumble = { id = "9117267583", volume = 3.8 }, -- Pebbles Movement 14 (ProSoundEffects)
	emFork = { id = "9114529680", volume = 2.1 }, -- Fork On Plate 44 (ProSoundEffects)
	emSnap = { id = "9113542363", volume = 0.8, start = 0.1 }, -- Bone Cracks 10 (ProSoundEffects)
	emSpark = { id = "9119834248", volume = 1 }, -- Synth Sparkle Tone High Pitch Tone Burst 4 (ProSoundEffects)
	emGlint = { id = "9126072453", volume = 0.5, start = 0.25 }, -- Synth Sparkle Tone High Pitch Bell Tone Burs (ProSoundEffects)
	emBonk = { id = "9120885468", volume = 0.65 }, -- Wood Hit Giant Wood Beam Dull Thuds Knocks 7 (ProSoundEffects)
	emBonkBig = { id = "9125380872", volume = 0.9, start = 0.6 }, -- Baseball Wood Bat Hits Hard Ball Power Whack (ProSoundEffects)
	emPuppet = { id = "9113921754", volume = 0.33 }, -- Coral On Granite 2 (ProSoundEffects)
	emSlab = { id = "9113807062", volume = 0.6, start = 0.4 }, -- Cinder Block Slide On Stone Surface Course 2 (ProSoundEffects)
	emHiss = { id = "9116496074", volume = 1 }, -- Medium Pressure Air Release 6 (ProSoundEffects)
	emServo = { id = "9118920576", volume = 0.8 }, -- Servo Motor 13 (ProSoundEffects)
	emPowerDown = { id = "9119903219", volume = 1.15, start = 0.15 }, -- Synth Zap Tones Descending Throbby 3 (ProSoundEffects)
	emPowerUp = { id = "9119819540", volume = 0.9 }, -- Synth Roar Flangy Ascend Short Bursts 4 (ProSoundEffects)
	emBeep = { id = "9113938822", volume = 1.9 }, -- Cordless Phone Sony Digital 900 29 (ProSoundEffects)
	emDrum = { id = "9113343286", volume = 0.7 }, -- Bass Drum Various Hits 3 (ProSoundEffects)
	emPages = { id = "9125633461", volume = 2, start = 0.4 }, -- Magazine Paper Flutter Single Page Passing B (ProSoundEffects)
	emWings = { id = "9113444618", volume = 2.4, start = 0.38 }, -- Bird Wing Flaps Pigeon Two 2 (ProSoundEffects)
	emFire = { id = "9114447022", volume = 1.1, start = 0.25 }, -- Fire Whoosh 19 (ProSoundEffects)
	emChoir = { id = "9125604611", volume = 0.7 }, -- Heavenly Presence Lower Pitch Choral Drone E (ProSoundEffects)
	emCrowd = { id = "9120974402", volume = 0.7, start = 0.4 }, -- Wrestling Crowd 4 (ProSoundEffects)
	emStroke = { id = "9117187720", volume = 2.2, start = 0.08 }, -- Paint Canvas 11 (ProSoundEffects)
	emHmm = { id = "9116453396", volume = 1.9 }, -- Male Reaction 1 (ProSoundEffects)
	emChuckle = { id = "9116452672", volume = 0.7, start = 0.45 }, -- Male Laugh 3 (ProSoundEffects)
	emEvil = { id = "9116239118", volume = 0.65, start = 0.15 }, -- Laugh Evil Male Various Versions 1 (ProSoundEffects)
	emCackle = { id = "9116239313", volume = 0.7, start = 0.4 }, -- Laugh Evil Male Various Versions 4 (ProSoundEffects)
	emRacket = { id = "9119985541", volume = 1, start = 1.28 }, -- Tennis Ball Exterior Hitting With Racket 1 (ProSoundEffects)
	emWound = { id = "9114485646", volume = 1.4, start = 0.38 }, -- Flesh Slash 10 (ProSoundEffects)
	emWoundTwo = { id = "9114483898", volume = 0.9 }, -- Flesh Slash 14 (ProSoundEffects)
	kneel = { id = "9113469691", volume = 0.28, start = 0.48 }, -- Body Fall Dirt 1 (ProSoundEffects)
	mapTubeBuzz = { id = "9112889082", volume = 5 }, -- Transformer Hum 1 (ProSoundEffects)
	boilerPaper = { id = "9125723592", volume = 2.4, start = 0.44 }, -- Paper Movement Cu Handling Grabs Flips Waving (ProSoundEffects)
	boilerDoor = { id = "9125661443", volume = 0.5, start = 0.16 }, -- Metal Bangs Shaking Large Aircraft Fuselage (ProSoundEffects)
	-- 2026-12-25: moments of play that made no sound at all. The owner has chosen from the sound page; the ones they turned
	-- down play the first of the new options until they choose again (docs/agent-memory/sound-picks-2026-12-25.md).
	voteCast = { id = "9114348266", volume = 1.45 }, -- Envelope Slam Down 3 (ProSoundEffects)
	voteOther = { id = "9118106802", volume = 1.6 }, -- Record Sleeve Pulled Out Back In 9 (ProSoundEffects)
	lastSeconds = { id = "9114215204", volume = 1.75, stop = 0.39 }, -- Dvd Player Button 7 (ProSoundEffects)
	phaseTurn = { id = "9114630613", volume = 0.57, stop = 4.8 }, -- Gong No Hit 2 (ProSoundEffects)
	puzzlePick = { id = "9117309702", volume = 1.35 }, -- Photograph Paper 3 (ProSoundEffects)
	puzzleRight = { id = "9114132095", volume = 0.25 }, -- Door Chime 2 (ProSoundEffects)
	puzzleWrong = { id = "9120757555", volume = 1.75, stop = 0.19 }, -- Window Knocks 15 (ProSoundEffects)
	hackStart = { id = "9113405222", volume = 1.5 }, -- Beeps Squawks Static Sporadic Buzzy Bursts 2 (ProSoundEffects)
	hackRight = { id = "9113400139", volume = 1.2 }, -- Beeps Simple Multiple Variations 8 (ProSoundEffects)
	hackWrong = { id = "9126117155", volume = 0.56 }, -- Tone Clusters Bursts Of High Pitch Beeps Ui (ProSoundEffects)
	fileDone = { id = "9118833449", volume = 0.4 }, -- Scrapbook Close 3 (ProSoundEffects)
	objectiveDone = { id = "9119802022", volume = 1.3 }, -- Synth Chime Single Synth Tone 2 (ProSoundEffects)
	noteArrive = { id = "9125723208", volume = 2.5, start = 0.18 }, -- Paper Movement Cu Handling Grabs Flips Wavin (ProSoundEffects)
	noteBurn = { id = "9114447022", volume = 0.55, start = 0.19 }, -- Fire Whoosh 19 (ProSoundEffects)
	candleLight = { id = "9120930385", volume = 2.6, stop = 0.87 }, -- Wood Matches 4 (ProSoundEffects)
	candleOut = { id = "9114440272", volume = 0.4, start = 0.4 }, -- Fire Whoosh 20 (ProSoundEffects)
	countTick = { id = "9117028601", volume = 1.2 }, -- Moviola Toggle Switch Single Clicks Sharp 6 (ProSoundEffects)
	rewardClaim = { id = "9113849011", volume = 0.8 }, -- Coins Drop Wood Table Hits Brass Gear 6 (ProSoundEffects)
	stepHard = { id = "9118247951", volume = 0.48 }, -- Robot Footsteps On Concrete 1 (ProSoundEffects)
	stepWood = { id = "9125817534", volume = 0.32 }, -- Robot Footsteps On Wood Various Constant Spe (ProSoundEffects)
	stepSoft = { id = "9113562156", volume = 0.26, start = 0.24, stop = 0.6 }, -- Boxer Feet Shuffle 3 (ProSoundEffects)
	-- (the owner: "variations of 20 and 4")
	stepWet = {
		id = "9117942473", -- Puddle Impact Big Puddle Splash Footsteps 20 (ProSoundEffects)
		volume = 1.3,
		stop = 0.6,
		also = { { id = "9117940443", volume = 0.65, stop = 0.6 } }, -- the same, 4
	},
	stepMetal = { id = "9125818607", volume = 0.07, start = 0.05, stop = 0.6 }, -- Robot Footsteps Walking Slowly Metal Surface (ProSoundEffects)
	mapCrowd = { id = "9112879470", volume = 0.9 }, -- Street Crowd 1 (ProSoundEffects)
	-- 2026-12-25: library sounds the owner chose over their own uploads.
	uiClick = { id = "9119717523", volume = 1, over = true }, -- Switch Click On Or Off Toggle Button 2 (ProSoundEffects)
	uiOpen = { id = "9125654187", volume = 1.4, start = 0.15, over = true }, -- Map Movement Opening Closing Rustling Paper (ProSoundEffects)
	clockTick = { id = "9117029050", volume = 0.8, over = true }, -- Moviola Toggle Switch Single Clicks Sharp 14 (ProSoundEffects)
	pageTurn = { id = "9118835414", volume = 0.6, over = true }, -- Scrapbook Open And Turn Pages 2 (ProSoundEffects)
	penScratch = { id = "9117286784", volume = 1.2, over = true }, -- Pen Write Cu Scribble On Paper 1 (ProSoundEffects)
	handcuffs = { id = "9116171586", volume = 2.8, over = true }, -- Keys Grab Set Down 24 (ProSoundEffects)
	mapCityHum = { id = "9112759731", volume = 0.3, over = true }, -- City Night Ambience 3 (ProSoundEffects)
	mapStationChime = { id = "9114134656", volume = 1.6, over = true }, -- Door Chime Various Two Three Note Melodies 2 (ProSoundEffects)
	realmFar1 = { id = "9113802327", volume = 1, start = 0.35, over = true }, -- Choral Wind Exhale Breath Eerie 4 (ProSoundEffects)
	gameCheckpoint = { id = "9126073001", volume = 1.2, start = 0.09, over = true }, -- Synth Sparkle Tone High Pitch Bell Tone Ding (ProSoundEffects)
	gameRune = { id = "9119407604", volume = 2, start = 0.16, over = true }, -- Spaceship Bridge 50 (ProSoundEffects)
	gameThrow = { id = "9120972321", volume = 2, over = true }, -- Wood Whoosh Slicing Air Quick Swings 4 (ProSoundEffects)
	gameDiveImpact = { id = "9113470802", volume = 0.6, start = 0.5, over = true }, -- Body Fall Heavy Rustle 2 (ProSoundEffects)
	gameDiveCrash = { id = "9117972870", volume = 1.1, start = 0.24, over = true }, -- Punch Thud 2 (ProSoundEffects)
	knifeScrape = { id = "9113453540", volume = 0.6, start = 0.4, over = true }, -- Blade Scrape Slide Metal Bar Against Knife 1 (ProSoundEffects)
	crows = { id = "9118067220", volume = 1, over = true }, -- Raven 13 (ProSoundEffects)
	stoneCrack = { id = "9125869495", volume = 3, over = true }, -- Rock Cracks Rock Hitting Rock Impact Debris (ProSoundEffects)
	heartbeat = { id = "9113041746", volume = 2.6, speed = 1.6, over = true }, -- Acoustic Whomps 2 (ProSoundEffects)
	gameFinish = { id = "9116395179", volume = 6, over = true }, -- Magic Glows Soft Clusters Of Chiming Hits 6 (ProSoundEffects)
	gameWrong = { id = "9118588165", volume = 1, start = 0.05, over = true }, -- Rock Drop On Concrete Drops Breaks 10 (ProSoundEffects)
} :: { [string]: Pick }

-- Songs for the music slots. The owner's own uploads (their word, 2026-12-25: no songs from Roblox's licensed libraries);
-- the ones of 2026-12-26 have the song they took the place of as their fallback.
SoundPicks.music = {
	intro = { id = "108820679374799", volume = 0.35, over = true, fallback = "129636839800962" }, -- It Follows: Title
	results = { id = "128161164730434", volume = 0.5, over = true, fallback = "70827276394245" }, -- Persona 5: Sunset Bridge
	vote = { id = "90910271623739", volume = 0.4, over = true, fallback = "90401963211160" }, -- Hollow Knight: Hornet
	musicOperative = { id = "79254916125102", volume = 0.35, over = true, fallback = "129636839800962" }, -- Hollow Knight: Mantis Lords
	bedButler = { id = "100387728375716", volume = 0.35, over = true, fallback = "85538418554276" }, -- Silent Hill 2: The Day of Night
	bedAce = { id = "79120041210915", volume = 0.35, over = true, fallback = "102705059219535" }, -- Night Life in Twin Peaks
	bedDiavolo = { id = "132995375905574", volume = 0.3 }, -- Deltarune: ANOTHER HIM
	bedMuerto = { id = "90401963211160", volume = 0.3 }, -- Fear & Hunger 2 Termina: Under The Sulfur Sun
	-- A cover its maker put on Roblox through DistroKid. Compared with the real song: same tune, a recording of its own.
	defeat = { id = "110301431002910", volume = 1, over = true }, -- By Your Side (OMORI), Comfy Chillout Edit by Misaki
} :: { [string]: Pick }

-- Songs for the emotes, by clip (Shared/EmoteMedia SOUNDS wins). start: where in the song the emote begins. An emote that
-- copies something real plays that thing's own music (the owner, 2026-12-25); the rest wait for the owner's choices and
-- uploads (docs/agent-memory/emote-reference-songs.md lists every one).
SoundPicks.dances = {
	animatronicWelcome = { id = "120683235010406", volume = 0.5, start = 22.4 }, -- JT Music: Join Us for a Bite (Remastered), sung
	-- Songs Roblox links to Jujutsu Shenanigans, by Sushi, on DistroKid (the owner, 2026-12-26: "use jjs sounds for everything
	-- else"). The emotes that copy something keep these until their own song is uploaded.
	dance = { id = "102381037061740", volume = 0.5, start = 6.6 }, -- Switching Spots
	dance2 = { id = "136208016606825", volume = 0.5, start = 47.3 }, -- Fever
	dance3 = { id = "107703621534236", volume = 0.5, start = 0.2 }, -- Peak
	twoLeggedBop = { id = "122611731399518", volume = 0.5, start = 12.6 }, -- The Same as Him!!!
	theClassic = { id = "80546329417672", volume = 0.5, start = 60.5 }, -- Outgoing
	bouncePump = { id = "115455369185748", volume = 0.5, start = 1 }, -- Malfunction
	puppetDance = { id = "108134338254237", volume = 0.5, start = 39.2 }, -- Adaptation
	glitchStep = { id = "100342664971650", volume = 0.5, start = 43 }, -- Broken Stalls
	goalCelebration = { id = "123462196064122", volume = 0.5, start = 0.6 }, -- The One Who Stands
	takeTheL = { id = "79094308247449", volume = 0.5, start = 4 }, -- A Whiff
	twoWeeksNotice = { id = "71645985853741", volume = 0.5, start = 22.6 }, -- Cash Register
	jackpotShuffle = { id = "127012663233191", volume = 0.5, start = 0.6 }, -- Desperate Gamble
	nahIdWin = { id = "138256217765012", volume = 0.5, start = 11 }, -- The Strongest
	blindfoldLift = { id = "97242468209506", volume = 0.5, start = 34.8 }, -- That One Scene With The Spinning Gojo
	boatAura = { id = "110319777022724", volume = 0.5, start = 10.6 }, -- THE LEGEND himself!!!
	ratDance = { id = "115455369185748", volume = 0.5, start = 1 }, -- Malfunction
	bunnyEars = { id = "102381037061740", volume = 0.5, start = 6.6 }, -- Switching Spots
	mushroomStroll = { id = "79817911287935", volume = 1.5, start = 60 }, -- Walk Ahead
	puppetPop = { id = "136208016606825", volume = 0.5, start = 47.3 }, -- Fever
	officeParty = { id = "71645985853741", volume = 0.5, start = 22.6 }, -- Cash Register
	smilingLord = { id = "76753896623319", volume = 0.9, start = 0.2 }, -- His Overwhelming Intensity
	excuseMeSir = { id = "122611731399518", volume = 0.5, start = 12.6 }, -- The Same as Him!!!
	excuseMeSirUp = { id = "122611731399518", volume = 0.5, start = 12.6 }, -- The Same as Him!!!
	theLongClimb = { id = "133653807213950", volume = 0.5, start = 56.6 }, -- Head of the Hei
	griddy = { id = "93806472702660", volume = 0.5, start = 0.9 }, -- United Trio
	walkItOff = { id = "80546329417672", volume = 0.5, start = 60.5 }, -- Outgoing
	impossibleLean = { id = "79094308247449", volume = 0.5, start = 4 }, -- A Whiff
	jawlineCheck = { id = "107703621534236", volume = 0.5, start = 0.2 }, -- Peak
	menacingPose = { id = "101593085288560", volume = 0.5, start = 24.9 }, -- Cursed Showdown
	menacingPose2 = { id = "101593085288560", volume = 0.5, start = 24.9 }, -- Cursed Showdown
	menacingPose3 = { id = "101593085288560", volume = 0.5, start = 24.9 }, -- Cursed Showdown
	menacingPose4 = { id = "101593085288560", volume = 0.5, start = 24.9 }, -- Cursed Showdown
	menacingPose5 = { id = "101593085288560", volume = 0.5, start = 24.9 }, -- Cursed Showdown
	menacingPose6 = { id = "101593085288560", volume = 0.5, start = 24.9 }, -- Cursed Showdown
	itsYou = { id = "123462196064122", volume = 0.5, start = 0.6 }, -- The One Who Stands
	blindfoldLiftUp = { id = "138256217765012", volume = 0.5, start = 11 }, -- The Strongest
	justAsPlanned = { id = "138174948335297", volume = 0.35, start = 7.5 }, -- The Assassin
	furiousScribbling = { id = "87717761641632", volume = 0.5, start = 14.5 }, -- Strawdoll
	chip = { id = "76848394549125", volume = 0.5, start = 18.1 }, -- Imagination
	chipAndPen = { id = "87717761641632", volume = 0.5, start = 14.5 }, -- Strawdoll
	writeAir = { id = "113229731680054", volume = 0.5, start = 44.6 }, -- Defile Their Meaning
	fortySeconds = { id = "108134338254237", volume = 0.5, start = 39.2 }, -- Adaptation
	newWorld = { id = "131649240815291", volume = 0.5, start = 21.5 }, -- Infinitely Expanding
	takeTheThrone = { id = "138256217765012", volume = 0.5, start = 11 }, -- The Strongest
	finalBreakdown = { id = "78684437820826", volume = 0.5, start = 61.7 }, -- Unequally Saved
	matchPointServe = { id = "93806472702660", volume = 0.5, start = 0.9 }, -- United Trio
	think = { id = "76848394549125", volume = 0.5, start = 18.1 }, -- Imagination
	aceCrouch = { id = "102890330623699", volume = 0.8, start = 18.4 }, -- Metamorphosis
	chairPerch = { id = "76848394549125", volume = 0.5, start = 18.1 }, -- Imagination
	deducing = { id = "100342664971650", volume = 0.5, start = 43 }, -- Broken Stalls
	sugarTower = { id = "79817911287935", volume = 1.5, start = 60 }, -- Walk Ahead
	sugarTowerAdd = { id = "79817911287935", volume = 1.5, start = 60 }, -- Walk Ahead
	strawberryOnTop = { id = "79817911287935", volume = 1.5, start = 60 }, -- Walk Ahead
	footScratch = { id = "71645985853741", volume = 0.5, start = 22.6 }, -- Cash Register
	hairTwirl = { id = "102890330623699", volume = 0.8, start = 18.4 }, -- Metamorphosis
	diceTower = { id = "127012663233191", volume = 0.5, start = 0.6 }, -- Desperate Gamble
	diceTowerAdd = { id = "127012663233191", volume = 0.5, start = 0.6 }, -- Desperate Gamble
	chocolateSnap = { id = "79094308247449", volume = 0.5, start = 4 }, -- A Whiff
	appleBite = { id = "113229731680054", volume = 0.5, start = 44.6 }, -- Defile Their Meaning
	appleToss = { id = "80546329417672", volume = 0.5, start = 60.5 }, -- Outgoing
	reapersCackle = { id = "76753896623319", volume = 0.9, start = 0.2 }, -- His Overwhelming Intensity
	reapersEyes = { id = "101593085288560", volume = 0.5, start = 24.9 }, -- Cursed Showdown
} :: { [string]: Pick }

-- The clip a slot plays, when it is the pick that plays and not the owner's own.
function SoundPicks.start(slot: string, contentId: string): number
	local pick = SoundPicks.sfx[slot]
	if pick and pick.start and Assets.contentId(pick.id) == contentId then
		return pick.start
	end
	return 0
end

-- How long it plays for (nil: to its end).
function SoundPicks.stop(slot: string, contentId: string): number?
	local pick = SoundPicks.sfx[slot]
	return if pick and Assets.contentId(pick.id) == contentId then pick.stop else nil
end

-- How fast it plays.
function SoundPicks.speed(slot: string, contentId: string): number
	local pick = SoundPicks.sfx[slot]
	return if pick and pick.speed and Assets.contentId(pick.id) == contentId then pick.speed else 1
end

-- The takes a slot can play, when it is the pick that plays and it has others beside it (nil: only the one).
function SoundPicks.takes(slot: string, contentId: string): { Take }?
	local pick = SoundPicks.sfx[slot]
	if not pick or not pick.also or Assets.contentId(pick.id) ~= contentId then
		return nil
	end
	local list: { Take } = { { id = pick.id, volume = pick.volume, start = pick.start, stop = pick.stop } }
	for _, take in ipairs(pick.also) do
		table.insert(list, take)
	end
	return list
end

local function put(entry: any, pick: Pick)
	if pick.over then
		entry.id, entry.volume = pick.id, pick.volume
		entry.fallbackId = pick.fallback or entry.fallbackId
	elseif entry.fallbackId == "" then
		entry.fallbackId = pick.id
		if entry.id == "" then
			entry.volume = pick.volume
		end
	end
end

for slot, pick in pairs(SoundPicks.sfx) do
	local entry = Assets.sfx[slot]
	if not entry then
		(Assets.sfx :: any)[slot] = { id = "", ref = slot, fallbackId = pick.id, volume = pick.volume }
	else
		put(entry, pick)
	end
end
for slot, pick in pairs(SoundPicks.music) do
	put(Assets.music[slot], pick)
end

return SoundPicks
