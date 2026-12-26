--!strict
-- Robux products. Create them on the Creator Dashboard (Monetization > Developer Products /
-- Passes) and paste the ids here. An id of 0 hides the button and the server ignores it.

local Products = {}

-- (`picture`: its image on the Premium tab, art/scripts/shop_pictures.py)

export type CoinPack = { key: string, id: number, picture: string, coins: number, label: string }
export type Pass = { key: string, id: number, picture: string, name: string, perks: { string } }
export type Gift = { key: string, id: number, pass: string, name: string }

-- Developer products: coin packs (bought any number of times).
Products.COIN_PACKS = {
	{ key = "coins_500", id = 3752441329, picture = "91525186542340", coins = 500, label = "Pocket of Reál" },
	{ key = "coins_1200", id = 3752441377, picture = "130121305380816", coins = 1200, label = "Case budget" },
	{ key = "coins_3000", id = 3752441406, picture = "109412973093619", coins = 3000, label = "Bureau grant" },
	{ key = "coins_8000", id = 3752441450, picture = "94075592198820", coins = 8000, label = "Black budget" },
} :: { CoinPack }

-- Game passes (bought once). What each does: VIP in Shared/VipBonus and the items whose source is "vip"; More Emotes in
-- Shared/EmoteWheel; More Deaths in Shared/DeathLoadout. (More Deaths was "Mass Murderer": Roblox filters that name and
-- suspended the account over it on 2026-12-26, so the key keeps it and nothing a player or Roblox reads does.)
Products.PASSES = {
	{
		key = "vip",
		id = 2133328110,
		picture = "112330780191563",
		name = "VIP",
		perks = { "1.5x XP and Reál", "Death's Favorite title", "VIP tag and cosmetics" },
	},
	{
		key = "more_emotes",
		id = 2133034175,
		picture = "109700642666011",
		name = "More Emotes",
		perks = { "8 emote wheel slots" },
	},
	{
		key = "mass_murderer",
		id = 2133183638,
		picture = "121301359522239",
		name = "More Deaths",
		perks = { "8 death slots" },
	},
} :: { Pass }

-- Gifts: a game pass cannot be moved to another account, so each pass that can be given to a friend has a developer
-- product of its own; its receipt puts the pass in the friend's saved profile (Services/GiftService).
Products.GIFTS = {
	{ key = "gift_vip", id = 3752441499, pass = "vip", name = "Gift VIP" },
	{ key = "gift_more_emotes", id = 3752441535, pass = "more_emotes", name = "Gift More Emotes" },
	{ key = "gift_mass_murderer", id = 3752441572, pass = "mass_murderer", name = "Gift More Deaths" },
} :: { Gift }

-- The wrapped box beside a Gift button.
Products.GIFT_PICTURE = "109023356285843"

-- Premium members get this much more from coin packs.
Products.PREMIUM_BONUS = 0.1

function Products.packById(productId: number): CoinPack?
	if productId == 0 then
		return nil
	end
	for _, pack in ipairs(Products.COIN_PACKS) do
		if pack.id == productId then
			return pack
		end
	end
	return nil
end

function Products.pass(key: string): Pass?
	for _, pass in ipairs(Products.PASSES) do
		if pass.key == key then
			return pass
		end
	end
	return nil
end

function Products.passById(passId: number): Pass?
	if passId == 0 then
		return nil
	end
	for _, pass in ipairs(Products.PASSES) do
		if pass.id == passId then
			return pass
		end
	end
	return nil
end

-- The gift that gives a pass, or nil.
function Products.gift(passKey: string): Gift?
	for _, gift in ipairs(Products.GIFTS) do
		if gift.pass == passKey then
			return gift
		end
	end
	return nil
end

function Products.giftById(productId: number): Gift?
	if productId == 0 then
		return nil
	end
	for _, gift in ipairs(Products.GIFTS) do
		if gift.id == productId then
			return gift
		end
	end
	return nil
end

-- Coins granted for a pack, with the Premium bonus when it applies.
function Products.coinsFor(pack: CoinPack, premium: boolean): number
	if premium then
		return math.floor(pack.coins * (1 + Products.PREMIUM_BONUS) + 0.5)
	end
	return pack.coins
end

return Products
