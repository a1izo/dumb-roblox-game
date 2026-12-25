--!strict
-- What Settings > Credits lists: every work, person and joke a scene, an emote or a role of ours nods to, and who made
-- it (2026-12-24, the owner: "list every refrence in the credits"). Plain data, one row each. It says what was the
-- inspiration and nothing about any agreement: a line a company asks for goes in word for word as its `note`.
-- Where each one comes from is written down in art/refs (cinema, deaths, emotes). A new reference gets its row here.

-- by: who made it. inspired: what in this game, by the names players see.
export type Row = { work: string, by: string?, inspired: { string }, note: string? }
export type Group = { title: string, rows: { Row } }

local Credits: { Group } = {
	{
		title = "Anime and manga",
		rows = {
			{
				work = "Death Note", -- terms:ok
				by = "Tsugumi Ohba and Takeshi Obata",
				inspired = {
					"the Deathsinger",
					"the Manual",
					"the roles and their scenes",
					"the opening scenes",
					"God of the New World",
					"Choked on a Potato Chip",
					"Potato chip",
					"Thinker",
					"Ace's Crouch",
					"Write in the Air",
					"Apple Bite",
					"Apple Toss",
					"Deducing",
					"Just As Planned",
					"Reaper's Cackle",
					"Reaper's Eyes",
					"Final Breakdown",
					"New World",
					"Foot Scratch",
					"Hair Twirl",
					"Chair Perch",
					"Take the Throne",
					"Sugar Tower",
					"Strawberry on Top",
					"Chip and Pen",
					"Furious Scribbling",
					"Dice Tower",
					"Chocolate Snap",
					"Forty Seconds",
					"Match Point",
				},
				note = "Every idea here that comes from Death Note is inspired by the original.", -- terms:ok
			},
			{
				work = "JoJo's Bizarre Adventure",
				by = "Hirohiko Araki",
				inspired = { "the name Diavolo", "This is... requiem", "It's You", "Menacing Pose" },
			},
			{
				work = "Jujutsu Kaisen",
				by = "Gege Akutami",
				inspired = { "Nah, I'd Win", "Blindfold Lift", "Jackpot Shuffle", "Walk It Off" },
			},
			{
				work = "Chainsaw Man",
				by = "Tatsuki Fujimoto",
				inspired = { "The Pin", "the deal for the eyes" },
			},
			{ work = "Re:Zero", by = "Tappei Nagatsuki", inspired = { "The Long Climb" } },
			{ work = "VERITY", by = "ThatMob", inspired = { "The Smiling Lord" } },
		},
	},
	{
		title = "Games",
		rows = {
			{ work = "Undertale", by = "Toby Fox", inspired = { "heh, didja really think-" } },
			{ work = "Metal Gear Solid 3: Snake Eater", by = "Konami", inspired = { "A true patriot" } },
			{ work = "Metal Gear Rising: Revengeance", by = "Konami", inspired = { "Let's dance!" } },
			{
				work = "Terraria Calamity Mod",
				by = "the Calamity Mod team",
				inspired = { "A GOD.. IS NOT... AFRAID OF..." },
			},
			{ work = "Terraria", by = "Re-Logic", inspired = { "A GOD.. IS NOT... AFRAID OF..." } },
			{ work = "Cyberpunk 2077", by = "CD PROJEKT RED", inspired = { "Blackwall gateway" } },
			{ work = "Outlast", by = "Red Barrels", inspired = { "Walrider" } },
			{ work = "Five Nights at Freddy's", by = "Scott Cawthon", inspired = { "Animatronic Welcome" } },
			{ work = "Fortnite", by = "Epic Games", inspired = { "The Classic", "Bounce Pump", "Take the L" } },
			{ work = "Ink Game on Roblox", inspired = { "Walk It Off" } }, -- terms:ok
			{ work = "Bite by Night on Roblox", inspired = { "how players move and emote" } },
			{ work = "The classic chat emotes", by = "Roblox", inspired = { "the free emotes" } },
		},
	},
	{
		title = "Film and television",
		rows = {
			{ work = "Avengers: Endgame", by = "Marvel Studios", inspired = { "and I.. am.." } },
			{ work = "Safety Last!", by = "Harold Lloyd", inspired = { "Their Time Ran Out" } },
			{ work = "Caddyshack", by = "Harold Ramis", inspired = { "Struck by Lightning" } },
			{ work = "Lights Out", by = "David F. Sandberg", inspired = { "Taken by the Dark" } },
			{ work = "The Shining", by = "Stanley Kubrick", inspired = { "Frozen Where They Stood" } },
			{ work = "Final Destination 2", by = "David R. Ellis", inspired = { "death by accident" } },
			{ work = "Contagion", by = "Steven Soderbergh", inspired = { "death by disease" } },
			{ work = "Beetlejuice", by = "Tim Burton", inspired = { "death by disease" } },
			{ work = "Dr. Strangelove", by = "Stanley Kubrick", inspired = { "the meeting room" } },
			{ work = "The Godfather", by = "Francis Ford Coppola", inspired = { "the meeting room" } },
			{ work = "Invasion of the Body Snatchers", by = "Philip Kaufman", inspired = { "the vote out" } },
			{ work = "Fool Me Once", by = "Harlan Coben and Netflix", inspired = { "the arrest" } },
			{ work = "The Usual Suspects", by = "Bryan Singer", inspired = { "the Coven's ending" } },
			{ work = "Cold Case", by = "Meredith Stiehm and CBS", inspired = { "the Bureau's ending" } },
			{ work = "End of Watch", by = "David Ayer", inspired = { "the Operative's scene" } },
			{ work = "Zero Dark Thirty", by = "Kathryn Bigelow", inspired = { "the Operative's scene" } }, -- terms:ok
			{ work = "Doctor Who", by = "Steven Moffat and the BBC", inspired = { "Dead by selection" } },
			{ work = "The Boys", by = "Garth Ennis and Darick Robertson", inspired = { "Excuse Me, Sir" } },
			{ work = "Star Trek: The Next Generation", by = "Gene Roddenberry", inspired = { "Facepalm" } },
		},
	},
	{
		title = "Dances, music and sport",
		rows = {
			{ work = "The Griddy", by = "Allen Davis", inspired = { "Griddy" } },
			{ work = "Bye Bye Bye", by = "*NSYNC and Darrin Henson", inspired = { "Puppet Pop" } },
			{ work = "I Want You Back", by = "*NSYNC and Brotherhood", inspired = { "Office Party" } },
			{ work = "Join Us for a Bite", by = "JT Music", inspired = { "Animatronic Welcome" } },
			{
				work = "Hornet and Mantis Lords, from Hollow Knight",
				by = "Christopher Larkin",
				inspired = { "the vote's music", "the Operative's scene" },
			},
			{ work = "Title, from It Follows", by = "Disasterpeace", inspired = { "the opening's music" } },
			{ work = "Sunset Bridge, from Persona 5", by = "ATLUS", inspired = { "the results' music" } },
			{
				work = "The Day of Night, from Silent Hill 2",
				by = "Akira Yamaoka",
				inspired = { "the Butler's scene" },
			},
			{ work = "Night Life in Twin Peaks", by = "Angelo Badalamenti", inspired = { "Ace's scene" } },
			{
				work = "in the pool, from Chainsaw Man: Reze Arc",
				by = "Kensuke Ushio",
				inspired = { "the piano on the campus" },
			},
			{
				work = "By Your Side, from OMORI",
				by = "the OMORI music team, arranged by Misaki",
				inspired = { "the music when you lose" },
			},
			{
				work = "Switching Spots, Desperate Gamble, The Strongest, Cursed Showdown and other songs",
				by = "Sushi",
				inspired = { "the music of most dances and emotes" },
			},
			{ work = "Smooth Criminal", by = "Michael Jackson", inspired = { "Impossible Lean" } },
			{ work = "Caramelldansen", by = "Caramell", inspired = { "Bunny Ears" } },
			{ work = "The Rat Dance, to Chess Type Beat", by = "Joyful", inspired = { "Rat Dance" } },
			{ work = "The goal celebration", by = "Cristiano Ronaldo", inspired = { "Goal Celebration" } },
			{ work = "The People's Eyebrow", by = "Dwayne Johnson", inspired = { "The Eyebrow" } },
			{ work = "Pacu Jalur boat racing", by = "the people of Riau", inspired = { "Boat Aura" } },
		},
	},
	{
		title = "Memes",
		rows = {
			{ work = "Tung Tung Tung Sahur", inspired = { "Pre-Dawn Bonk" } },
			{ work = "Smurf Cat", inspired = { "Mushroom Stroll" } },
			{ work = "The mewing jawline check", inspired = { "Jawline Check" } },
			{ work = "Corporate escape", inspired = { "Two Weeks' Notice" } },
			{ work = "The dancing dogs", inspired = { "Two-Legged Bop" } },
			{ work = "The two finger phone grip", inspired = { "Two-Finger Grip" } },
			{ work = "Glitch step edits", inspired = { "Glitch Step" } },
		},
	},
}

return Credits
