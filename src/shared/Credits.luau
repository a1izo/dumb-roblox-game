--!strict
-- What Settings > Credits lists: the games a scene of ours nods to and who made them. Plain data, one row each. It says
-- what was the inspiration and nothing about any agreement: a line a company asks for goes in word for word as its `note`.

export type Row = { work: string, by: string, scenes: { string }, note: string? }

local Credits: { Row } = {
	{ work = "Undertale", by = "Toby Fox", scenes = { "heh, didja really think-" } },
	{ work = "Metal Gear Solid 3: Snake Eater", by = "Konami", scenes = { "A true patriot" } },
	{ work = "Metal Gear Rising: Revengeance", by = "Konami", scenes = { "Let's dance!" } },
	{ work = "Terraria Calamity Mod", by = "the Calamity Mod team", scenes = { "A GOD.. IS NOT... AFRAID OF..." } },
}

return Credits
