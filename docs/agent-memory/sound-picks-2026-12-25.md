---
name: sound-picks-2026-12-25
description: The owner chooses every sound and song on a private listening page; how to read the choices and put them in, the new sound slots, footsteps by floor and weather, dance songs
metadata:
  type: project
---

2026-12-25, the owner: "make an artifact here where you list all sounds give me 3-4 options for each and i choose which one sounds best,
same thing for osts but choose them based on ym spotify".

- **The page**: https://claude.ai/artifact/6YigaJ426QQAASW1MoLajA (private, 431 rows). The choices are in its database, collection `picks`,
  one document a slot: `{ slot, choice, note, at }`. `choice` is an asset id, `none` ("None of these", so find new options, `note` may say
  what for) or empty (undone). A slot with no document keeps what is in the game. **This is the owner's one page**: they were annoyed
  (2026-12-25) that a second copy split their choices. Never send them to another one.
- The copy on the PC, `Desktop/roblox games/sound-picks` (http://localhost:8765, choices in `picks.json`), only exists because an artifact
  cannot hold Spotify's or YouTube's player (other sites are blocked; the Spotify connector's own app fails in it too). If choices turn up there,
  move them over: put them in the artifact's `choices.json` (`{ slot: { choice, note, at } }`), and the page takes each one that is newer than its own.
- **Putting a choice in**: `SoundPicks.sfx`, `.music` or `.dances` (Shared/SoundPicks), never Assets.luau. When the slot has an id of the
  owner's own in Assets, add `over = true`. Volumes: bring the clip level with its neighbours; the page plays everything at one loudness.
  `stop` cuts a clip that holds several takes to its first.
- **In the game (v864)**: the owner's list of 105. `Pick` has `also` (other takes: a random one each time, a loop plays them one after another, so the
  newsreaders cycle and wet steps vary) and `speed` (the title glitch). Jump and landing sounds are gone, nobody can jump.
- **Everything is decided (v866)**: the owner sent the rest and said "the rest just go with recommended i cant be bothered". So every slot they left
  plays the recommended option, and the ones they turned down (heartbeat, gaspScared, machineButton, winCandleOut, gameFinish, gameWrong) play a
  new sound. Don't send them back to the page. `winMatchStrike` keeps the old one: the recommended clip is next to silent.
- **"figure out the imports without bothering me"** (songs): Roblox has covers put there by the distributors themselves, creators DistrokidOfficial
  (7135127272) and TooLostOfficial (11051342035), free for every experience. In the game: `defeat`
  110301431002910 (By Your Side, by Misaki). **A title there proves nothing**: compare the tune with the store's 30 s preview (chroma, all keys and
  speeds) and then the waveform. Every "Gaming Legends" track (Mantis Lords, Hornet's Dance, Spider Dance, City of Tears) only borrows the title;
  "another him" 139403654397147 is the original slowed down, so a repost: not used. No true cover of the others was found.
- **The main spots have the owner's own uploads** (2026-12-26, they sent the ids): intro 108820679374799, vote 90910271623739, results
  128161164730434, musicOperative 79254916125102, bedButler 100387728375716, bedAce 79120041210915, mapPianoFar 76529307551065. Each has the song it
  replaced as `fallback`, which plays while Roblox blocks it. Butler and Ace were blocked on that day ("not approved for the requester"): when they
  play, measure them and set their volume. Muerto keeps the old song: "coldnt choose". The files are the original recordings, uploaded by the owner,
  who was told a copyright claim would land on their account. Never upload or rip songs for them.
- **JJS songs on the emotes** (v869, Jujutsu Shenanigans): the public songs Roblox links to it, by Sushi on DistrokidOfficial, play on the 11 plain
  dances and on every emote in [[emote-reference-songs]] but Animatronic Welcome, until that emote's own song is uploaded. The owner said not to
  spend more on checking them and to use them. Left out: "Merging Spectrum" 80767112039125, which matches the anime's "Hollow Purple" at 0.99, same
  speed and key. The others were not cleared either way. If one goes silent, Roblox took it down: take its lines out of SoundPicks. The famous songs
  in that game's emotes are private to it, so none of those can play here.
- Measure loudness in Studio (`PlaybackLoudness`), not from the downloaded file: short quiet clips come out up to 15 times louder in Studio
  (the gate and the scan did). A song by a small artist is mastered loud: the vote plays at 0.18.
- An option on the page is only measured (length, loudness, hits) and named, nobody has heard it. A sound the owner already approved in a
  scene stays until they choose.
- **New slots** (silent before): votes, last ten seconds, phase turn, puzzles, hacking, case file and goal done, notes, lobby candles and
  countdown, rewards, steps, jump, landing, Tokyo's murmur (`Audio/Moments`, `Audio/Footsteps`).
- **Footsteps** replace Roblox's one plastic loop. The floor a ray finds is the unseen Collider, and its `Look` is the main one of the whole floor
  ("Concrete" on Tokyo's soaked road), so hard ground under the open sky is `stepWet` in rain and `stepSoft` in snow.
- `defeat` in Assets has the same id as `winAgency`. On the page the owner moved `defeat` to Nanami's End of Journey (Spotify, 2026-12-25), so it waits for their upload.
- **Songs: never with lyrics** (2026-12-25, the owner: "the music options dont have to be only from my liked songs, just in a similar taster, what
  IS mandatory tho is that theyre all without lyrics"). Any song close to their taste may be offered, liked or not, as long as nobody sings
  words in it. Still no APM, DistroKid or other library songs ("what are these horrible music suggestions", "dont choose from robloxs
  licesned music libraries"), dances included. They kept every song of their own. The `ref` names in Assets.music are out of date; the real
  names came from `MarketplaceService:GetProductInfo`: soundtracks of Black Souls, Fear & Hunger 2 Termina, NieR Automata, OMORI, Persona 5
  Royal, Calamity, Deltarune. Match that taste.
- **How to check a song has no lyrics**: `https://lrclib.net/api/search?track_name=&artist_name=` says `instrumental` or gives the words. Five
  requests at a time, more gets errors. It does not catch humming or chopped voices, so also look at the credits: a singer named there (Lyn on
  "Tokyo Daylight") means leave it out. The search on Spotify may return another version or another artist: compare name and artist.
- The 144 songs now on the page passed that check. The owner's own "Faltering Prayer" (NieR, `winAgency`) may have sung vocals, and the
  four uploads without a real name cannot be checked: the owner was told.
- An option taken from Spotify is saved as `sp:<track id>`: a wish, not a sound the game can play. The owner uploads the file, then its id goes
  into `SoundPicks.dances` or `.music`. Never rip or upload songs for them. Explicit songs are left out.
- Until then the role cards play the owner's own uploads again, and the dances are silent, except the emotes that copy something
  real: those get its own music, sung or not ([[emote-reference-songs]]).
- **The library**: only ProSoundEffects, APM, Distrokid Official and Too Lost clips are open to every game. Uploads by other users mostly answer 403,
  and many are ripped from other games: never use them.
- `execute_luau`'s `require` in a play test gets its own copy of a module, not the running game's: its state is empty. Test through
  the remotes.

Related: [[sound-picks]], [[emote-sounds]].
