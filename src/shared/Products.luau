--!strict
-- Robux products. Create them on the Creator Dashboard (Monetization > Developer Products /
-- Passes) and paste the ids here. An id of 0 hides the button and the server ignores it.

local Products = {}

export type CoinPack = { key: string, id: number, coins: number, label: string }
export type Pass = { key: string, id: number, name: string, perks: { string } }
export type Gift = { key: string, id: number, pass: string, name: string }

-- Developer products: coin packs (bought any number of times).
Products.COIN_PACKS = {
	{ key = "coins_500", id = 0, coins = 500, label = "Pocket of Reál" },
	{ key = "coins_1200", id = 0, coins = 1200, label = "Case budget" },
	{ key = "coins_3000", id = 0, coins = 3000, label = "Bureau grant" },
	{ key = "coins_8000", id = 0, coins = 8000, label = "Black budget" },
} :: { CoinPack }

-- Game passes (bought once). What each does: VIP in Shared/VipBonus and the items whose source is "vip"; More Emotes in
-- Shared/EmoteWheel; Mass Murderer in Shared/DeathLoadout.
Products.PASSES = {
	{
		key = "vip",
		id = 0,
		name = "VIP",
		perks = { "1.5x XP and Reál", "Death's Favorite title", "VIP tag and cosmetics" },
	},
	{ key = "more_emotes", id = 0, name = "More Emotes", perks = { "12 emote wheel slots" } },
	{ key = "mass_murderer", id = 0, name = "Mass Murderer", perks = { "8 death slots" } },
} :: { Pass }

-- Gifts: a game pass cannot be moved to another account, so each pass that can be given to a friend has a developer
-- product of its own; its receipt puts the pass in the friend's saved profile (Services/GiftService).
Products.GIFTS = {
	{ key = "gift_vip", id = 0, pass = "vip", name = "Gift VIP" },
	{ key = "gift_more_emotes", id = 0, pass = "more_emotes", name = "Gift More Emotes" },
	{ key = "gift_mass_murderer", id = 0, pass = "mass_murderer", name = "Gift Mass Murderer" },
} :: { Gift }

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
