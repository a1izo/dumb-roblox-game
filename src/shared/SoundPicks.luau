--!strict
-- Sounds chosen for the slots the owner has not filled (their word of 2026-12-22: "for the sfx pick any you find online").
-- All are free sounds from Roblox's Creator Store, most of them from the Pro Sound Effects and APM libraries Roblox
-- licenses for every experience. They only ever fill a gap: an id the owner puts in Shared/Assets always plays instead.
--
-- volume: the clip measured in Studio and brought level with the owner's own sounds. start: seconds of silence at the head
-- of the clip, skipped so that a hit lands on its moment (Audio/Sfx).
--
-- Require this before reading Assets.sfx for an id (Audio/AudioCheck and Services/ClipLengths do).

local Assets = require(script.Parent.Assets)

local SoundPicks = {}

export type Pick = { id: string, volume: number, start: number? }

SoundPicks.sfx = {
	uiHover = { id = "10066931761", volume = 1.2 }, -- RBLX UI Hover 01 (Roblox)
	toast = { id = "9126073001", volume = 1.2 }, -- Synth Sparkle Tone High Pitch Bell Tone Ding (ProSoundEffects)
	coin = { id = "9113849731", volume = 0.6 }, -- Coin Throws 2 (ProSoundEffects)
	flashChime = { id = "9126108836", volume = 1.03 }, -- Tonal Beeps Modulated Ring Various Pitches U (ProSoundEffects)
	select = { id = "9125531911", volume = 0.35, start = 0.18 }, -- Electronic Blips Sharp Crystalline Beeps Gat (ProSoundEffects)
	holdTick = { id = "12222170", volume = 1 }, -- switch.wav (Roblox)
	slam = { id = "9125404320", volume = 0.82 }, -- Boom Impact Deep Distant Thumping Hits Boomi (ProSoundEffects)
	glitch = { id = "9120426323", volume = 1.6 }, -- Video Static Distortion Short Bursts Rizzy 3 (ProSoundEffects)
	stamp = { id = "9125482360", volume = 1.35, start = 0.28 }, -- Date Stamp Big Office Impact Squeak Reverber (ProSoundEffects)
	error = { id = "9113085665", volume = 0.8 }, -- Alarm Buzzer 3 (ProSoundEffects)
	flatline = { id = "120522903801665", volume = 0.45 }, -- Cardio monitor flatline (Friendly_Joemama)
	bell = { id = "1835336539", volume = 1.12 }, -- Death Toll Church Bell (APMOfficial)
	gavel = { id = "9114559389", volume = 0.81 }, -- Gavel Hits Big Impacts Reverberant 5 (ProSoundEffects)
	eyesOpen = { id = "9120697984", volume = 1.14, start = 0.43 }, -- Whoosh By Howling Wind Light Rumbling 6 (ProSoundEffects)
	wisp = { id = "9114618924", volume = 3.5 }, -- Glass Tinks 5 (ProSoundEffects)
	hauntWhisper = { id = "9126213993", volume = 2.47, start = 0.20 }, -- Whisper Bursts Unintelligible Eerie Evil Gho (ProSoundEffects)
	hauntMist = { id = "9114229142", volume = 4, start = 0.67 }, -- Eerie Wind Distant Airy Swells 1 (ProSoundEffects)
	hauntFlicker = { id = "9114246318", volume = 2.23, start = 0.65 }, -- Electricity Static 1 (ProSoundEffects)
	tokyoStationBed = { id = "9112888887", volume = 2.25 }, -- Train Station 2 (ProSoundEffects)
	introTokyoDrone = { id = "9114353056", volume = 1.1 }, -- Evil Drone Deep Airy Swell 2 (ProSoundEffects)
	bookShut = { id = "9118833191", volume = 0.7 }, -- Scrapbook Close 1 (ProSoundEffects)
	doorRiser = { id = "9126102694", volume = 0.73 }, -- Time Warp Searing Build Up Large Suck Rumble (ProSoundEffects)
	mapOfficeHum = { id = "9112838060", volume = 1.88 }, -- Office Hallway Ambience 2 (ProSoundEffects)
	mapRainGlass = { id = "9112855479", volume = 1.05 }, -- Rain On Water 3 (ProSoundEffects)
	mapServerHum = { id = "4799902395", volume = 1.02 }, -- Server Room Ambience (InfiniteGalaxiiBoy)
	mapPhoneRing = { id = "9117304992", volume = 4 }, -- Phone Ring Czech Mid- 1950S Dual Bell 3 (ProSoundEffects)
	mapSirenFar = { id = "9112871933", volume = 3.46 }, -- Siren Composite 2 (ProSoundEffects)
	mapHelicopter = { id = "9125390086", volume = 0.43 }, -- Bell Huey Helicopter Short Maneuver Overhead (ProSoundEffects)
	mapWindSnow = { id = "9114228832", volume = 1.1 }, -- Eerie Wind Constant 2 (ProSoundEffects)
	mapHeaterHum = { id = "171186876", volume = 0.28 }, -- Vending Machine Hum (Loopable!) (Zusik)
	mapTowerBell = { id = "9113804189", volume = 2.53 }, -- Church Bell Single Hits Double At Head 3 (ProSoundEffects)
	mapBreakerClunk = { id = "9125626484", volume = 2.35, start = 0.13 }, -- Lever Mechanism Crank Clicks Big Metal Clunk (ProSoundEffects)
	mapPowerDown = { id = "9117869522", volume = 1.38, start = 0.43 }, -- Power Down 3 (ProSoundEffects)
	mapPowerUp = { id = "9117882661", volume = 1.51, start = 0.99 }, -- Power Up Accelerating Motors 3 (ProSoundEffects)
	mapCarHorn = { id = "9114402206", volume = 0.64, start = 0.20 }, -- Ferrari 308 Car Honking Dual Air Horns 1 (ProSoundEffects)
	mapCarPass = { id = "9120392725", volume = 0.69, start = 0.43 }, -- Vehicle Pass By Through Water 3 (ProSoundEffects)
	mapPianoFar = { id = "1838635121", volume = 0.5 }, -- Sad End (Solo Piano) (APMOfficial)
	mapNewsRadio = { id = "9117088979", volume = 1.61 }, -- News Report Single Voice Talking Male 4 (ProSoundEffects)
	mapWindWaste = { id = "102354126031648", volume = 0.3 }, -- desert_wind_loop (Vibe Shift Studios)
	mapRiftHum = { id = "9114353261", volume = 0.82 }, -- Evil Drone Deep Unsetting Rumbly Keening 1 (ProSoundEffects)
	winRain = { id = "1516791621", volume = 1.25 }, -- Rain Effect (Roblox)
	winBookShut = { id = "9113549210", volume = 0.9 }, -- Book Impact 2 (ProSoundEffects)
	winCandleOut = { id = "9113702955", volume = 2 }, -- Candles Blow Out Airy Breath Exhale 2 (ProSoundEffects)
	winThunder = { id = "9120016256", volume = 1.11 }, -- Thunder Cracks Big Rumbling Blasts Booming 3 (ProSoundEffects)
	winWind = { id = "71822814157422", volume = 0.52 }, -- Rooftop night wind loop (CringeMustache)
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
	bodyFall = { id = "9113480915", volume = 0.93 }, -- Body Fall Thud 2 (ProSoundEffects)
	trainDoors = { id = "87008566532209", volume = 0.6 }, -- Train Door Close Chime (SoundgoodizerNC)
	penStop = { id = "9117286180", volume = 2.5 }, -- Pen Taps Many Versions 5 (ProSoundEffects)
	bookImpact = { id = "9113526423", volume = 0.88, start = 0.22 }, -- Body Impact 9 (ProSoundEffects)
	screenStatic = { id = "9118027586", volume = 2.05, start = 0.11 }, -- Radio Static 9 (ProSoundEffects)
	introEyeOpen = { id = "9116418035", volume = 2.77, start = 0.67 }, -- Magic Tone Falling Shimmer Flanged 3 (ProSoundEffects)
	introAmbience = { id = "9112795583", volume = 0.21 }, -- Hollow Rumble 3 (ProSoundEffects)
	loadAppleFall = { id = "9125806038", volume = 2.1 }, -- Rising Whoosh Hissing Build Up Ascending Swo (ProSoundEffects)
	loadAppleCatch = { id = "9113730389", volume = 0.97 }, -- Catch Ball 2 (ProSoundEffects)
	realmDrone = { id = "9112795571", volume = 0.26 }, -- Hollow Rumble 2 (ProSoundEffects)
	-- (slots of their own: Assets.luau does not name them, an id written there would win)
	ticketDing = { id = "9114302200", volume = 1.5 }, -- Elevator Bell Synth Chimes 4 (ProSoundEffects)
	cough = { id = "9113948416", volume = 0.85 }, -- Cough Dry 3 (ProSoundEffects)
	coughHard = { id = "9113948412", volume = 1, start = 0.1 }, -- Cough Dry 2 (ProSoundEffects)
	machineButton = { id = "9117060548", volume = 0.6 }, -- Nasa Transmission Beep 4 (ProSoundEffects)
	machineTurn = { id = "9113917214", volume = 0.8 }, -- Copy Machine 6 (ProSoundEffects)
	machineShake = { id = "9116797013", volume = 5 }, -- Metal Rattle Thick Shake 1 (ProSoundEffects)
	machineDrop = { id = "9113704038", volume = 0.9 }, -- Candy Machine Coin Drops Insert Vending 4 (ProSoundEffects)
	machineCreak = { id = "9116604318", volume = 4 }, -- Metal Door Creak 3 (ProSoundEffects)
	machineCrash = { id = "9120257204", volume = 1 }, -- Trash Can Knock Over Metal Garbage Can 1 (ProSoundEffects)
	laundryDone = { id = "9113084010", volume = 0.9, start = 0.25 }, -- Alarm Beeps 4 (ProSoundEffects)
	-- A broken heart
	dishDown = { id = "9117656325", volume = 2.2 }, -- Plates Moving Dishes 4 (ProSoundEffects)
	domeLift = { id = "9117852733", volume = 1.8 }, -- Pot Lid Metal Scrapes 2 (ProSoundEffects)
	heartCrack = { id = "9114858583", volume = 0.7 }, -- Ice Crackle Large Block Cracks 1 (ProSoundEffects)
	glassTip = { id = "9114596712", volume = 1.1 }, -- Glass Clinks 22 (ProSoundEffects)
	wineDrip = { id = "9114175929", volume = 1.6 }, -- Drip Plop Series Of Dribbles 5 (ProSoundEffects)
	billDown = { id = "9125557068", volume = 1.4 }, -- File Folder Picking Up Setting Down Flapping (ProSoundEffects)
	carChirp = { id = "9113719092", volume = 1.6 }, -- Car Alarm Chirp 4 (ProSoundEffects)
	carKeys = { id = "9116176803", volume = 4 }, -- Keys Jingle 1 (ProSoundEffects)
	carKeyDrop = { id = "9116172359", volume = 3.5 }, -- Keys Grab Set Down 32 (ProSoundEffects)
	dataScan = { id = "9114647751", volume = 2.6 }, -- Graphic Movement Computer Scrolling Beeps 1 (ProSoundEffects)
	ghostIn = { id = "9125522066", volume = 2.2 }, -- Electric Whoosh Bys Singles Low End Synth Bu (ProSoundEffects)
	gateOpen = { id = "9114314399", volume = 0.45 }, -- Energy Blasts 4 (ProSoundEffects)
	-- Walrider
	filmBeep = { id = "9118777239", volume = 5 }, -- Scanner Beeps 5 (ProSoundEffects)
	filmZoom = { id = "9119015058", volume = 2.6 }, -- Servo Short Bursts Whir Mostly Slow Jerky 1 (ProSoundEffects)
	filmHiss = { id = "9126160908", volume = 0.5 }, -- Video Static Distortion Buzzy Glitchy (ProSoundEffects)
	filmStatic = { id = "9120425687", volume = 0.6 }, -- Video Static Distortion Short Bursts Rizzy 2 (ProSoundEffects)
	filmDrop = { id = "9117507177", volume = 1 }, -- Plastic Drop 6 (ProSoundEffects)
	filmRoom = { id = "9112775414", volume = 1 }, -- Eerie Ambience 2 (ProSoundEffects)
	chairRoll = { id = "9120658777", volume = 4.5 }, -- Wheel Squeak Old Squeaky Wheel No Grease 2 (ProSoundEffects)
	gaspScared = { id = "9125572450", volume = 0.6 }, -- Gasps Male Deep Breaths Fast Pants Frightened (ProSoundEffects)
	swarmBuzz = { id = "9113752989", volume = 0.6 }, -- Central Core Hive Buzzing Insect Swarm 1 (ProSoundEffects)
	swarmRush = { id = "9125990638", volume = 1 }, -- Spirit Whooshes Low End Airy Growls Fast Bys (ProSoundEffects)
	-- and I.. am.. (2026-12-23)
	armourMove = { id = "9113157049", volume = 0.35 }, -- Armor Metal 15 (ProSoundEffects)
	ashFall = { id = "9118769842", volume = 5 }, -- Sand Pour Falling On Cement Shaking Bag 5 (ProSoundEffects)
	ashRush = { id = "9114157694", volume = 0.8 }, -- Doppler Whooshes Crackly Airy Bursts 1 (ProSoundEffects)
	coreDown = { id = "9117870559", volume = 0.7 }, -- Power Down 1 (ProSoundEffects)
	fingerSnap = { id = "9114427347", volume = 1.5 }, -- Finger Snap 12 (ProSoundEffects)
	snapWave = { id = "9119661511", volume = 0.9 }, -- Sub Boom Slapback Element 1 (ProSoundEffects)
	stoneHum = { id = "9125548386", volume = 0.45 }, -- Energy Pass Bys Slow Buzzing Synth Drone Hum (ProSoundEffects)
	stoneIn = { id = "9125973984", volume = 0.8 }, -- Spaceship Blast High Pitch Energy Charge Up (ProSoundEffects)
	stoneRing = { id = "9126073318", volume = 1 }, -- Synth Sparkle Tone High Pitch Bell Tone Ding (ProSoundEffects)
	warWind = { id = "9114228774", volume = 0.35 }, -- Eerie Wind Constant 1 (ProSoundEffects)
	-- (Dead by selection, 2026-12-23)
	phonePing = { id = "9125397351", volume = 1.4 }, -- Blip Tone Single High Pitch Synth Blip Stacc (ProSoundEffects)
	nightCrickets = { id = "9112764546", volume = 0.45 }, -- Crickets Night 1 (ProSoundEffects)
	owlFar = { id = "9117181540", volume = 0.6 }, -- Owl Hooting Reverberant Several 1 (ProSoundEffects)
	sighDown = { id = "9113586280", volume = 5 }, -- Breath Exhale 20 (ProSoundEffects)
	starFall = { id = "9125646918", volume = 2.5, start = 0.9 }, -- Magic Whooshes Pass Bys Metallic Shimmering (ProSoundEffects)
	stoneDrag = { id = "9125883698", volume = 1.5 }, -- Rock Scrape On Concrete Constant Dragging (ProSoundEffects)
	stoneTake = { id = "9117406577", volume = 0.8, start = 0.35 }, -- Plaster Cracking 1 (ProSoundEffects)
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
	choked = { id = "9113800060", volume = 0.9 }, -- Choking Vocal 15 (ProSoundEffects)
	stabbed = { id = "9114487369", volume = 1 }, -- Flesh Stab 11 (ProSoundEffects)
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
} :: { [string]: Pick }

-- The clip a slot plays, when it is the pick that plays and not the owner's own.
function SoundPicks.start(slot: string, contentId: string): number
	local pick = SoundPicks.sfx[slot]
	if pick and pick.start and Assets.contentId(pick.id) == contentId then
		return pick.start
	end
	return 0
end

for slot, pick in pairs(SoundPicks.sfx) do
	local entry = Assets.sfx[slot]
	if not entry then
		(Assets.sfx :: any)[slot] = { id = "", ref = slot, fallbackId = pick.id, volume = pick.volume }
	elseif entry.fallbackId == "" then
		entry.fallbackId = pick.id
		if entry.id == "" then
			entry.volume = pick.volume
		end
	end
end

return SoundPicks
