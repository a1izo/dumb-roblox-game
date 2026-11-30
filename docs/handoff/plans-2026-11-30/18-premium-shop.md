# Plan 18: the premium shop (Robux purchases)

Read [RULES.md](RULES.md) first. Nobody buys anything with real Robux while testing: Studio's test purchases are free.

## The owner's words (2026-11-30)

"make a new plan for implementing monetazation or the so called premium shop, you should be able to buy currency and a
few gamepasses, im thinking vip which is 1.5 exp and 1.5 currency and a special vip title and emote, a more emotes
gamepass which adds 8 slots to the emote wheel because it fits perfectly and suggest some more for me i cant think of
any others"

## What is already built (and why nothing is on sale)

- `src/shared/Products.luau` lists four Reál packs (500 "Pocket of Reál", 1200 "Case budget", 3000 "Bureau grant",
  8000 "Black budget"; Premium members get 10% more) and five passes: `vip` (VIP cosmetics, VIP tag), `coins2x` (Double
  Reál), `alias` (Custom Alias), `emotes` (Emote Pack), `director` (custom rules in private servers). **Every id is 0**:
  none was ever created on Roblox, so the shop hides them all.
- `Services/MonetizationService.luau` handles a pack purchase safely (`ReceiptLedger`: the Reál is saved before Roblox
  is told it was granted, and a repeated receipt is never paid twice). `Services/PassService.luau` checks pass
  ownership, counts a purchase made during the session at once, and has a Studio test list (`Config.STUDIO_PASSES`) and
  a Debug switch.
- What each pass does today: VIP puts "VIP" before the player's title and unlocks the VIP items (the Crimson Revenant
  specter form, the title "Patron of the Arts", `title_vip`); Double Reál doubles a match's Reál (`RewardService`);
  Emote Pack unlocks some emotes (`EmoteWheel.owns`); Director lets a private server's owner set custom rules
  (`DirectorService`); Custom Alias goes away with plan 19.
- The shop has two Robux tabs: "Robux" (shows itself once something is on sale: pack and pass cards with
  `PromptProductPurchase` and `PromptGamePassPurchase`) and "Premium" (the owner's empty tab of 2026-11-16).
- XP and Reál per match: `RewardService` (a match pays roughly 50 to 150 Reál; shop items cost 150 to 1,600).
- The emote wheel has 4 slots (`EmoteWheel.SLOTS`, `WheelMath.SLOTS`, keys 1 to 4 in `Bindings.luau`); it had 8 until
  2026-11 (migration v8 kept the first four).

## What the owner asked for

1. Buy currency: the Reál packs.
2. **VIP**: 1.5x XP and 1.5x Reál, a special VIP title and a VIP emote (plus what VIP already gives).
3. **More Emotes**: 8 more wheel slots, 12 in all.
4. More passes: suggestions below, the owner picks.

## Suggestions for the owner (gate 1 decides)

| Pass | What it gives | Notes |
|---|---|---|
| Double Reál (built) | 2x Reál from matches | Stacks with VIP? Default: multiply (2 x 1.5 = 3x) |
| Director (built) | Custom rules in your own private server | Goes with Roblox's private servers (a price set on the game page) |
| Death Loadout+ | Diavolo equips 8 custom deaths instead of 4 | `DeathLoadout.SLOTS`; fits the same "more slots" idea |
| Starter Pack | Once only: Reál, one suit item and a title, cheap | A pass so it can only be bought once |
| Lobby Radio | Play the game's own music tracks in the lobby for people nearby | Only tracks the game owns (the owner's music ids) |
| Specter Pack | Looks for when you are dead: a ghost colour and a haunt effect of your own | Cosmetic only |
| Quest Reroll | A product: swap one daily quest | A developer product, bought any number of times |

Not recommended: anything that changes your chance of a role (pay to be Diavolo more often: unfair, players leave), and
any paid random reward (Roblox requires the odds shown and some countries forbid them).

Price ideas to start from (Robux, the owner sets them): packs 49 / 99 / 199 / 399; VIP 299 to 499; More Emotes 149 to
249; Double Reál 299; Director 199; Death Loadout+ 149; Starter Pack 99.

## Steps

1. **Gate 1:** send the owner the list above with prices to fill in, and ask: the VIP title (keep "Patron of the Arts"
   or a new one, and what it says), the VIP emote's idea (one line and a reference), whether Double Reál and VIP stack,
   whether VIP's 1.5x also applies to quest and achievement rewards, and what happens to the old Emote Pack (keep it as
   "extra emotes", or fold its emotes into VIP or the shop).
2. **Create the passes and products on Roblox.** The owner does it on the Creator Dashboard (name, price, icon), or
   says yes to an agent doing it through Open Cloud (the Studio MCP skill `rbx-open-cloud-usage`). Icons: 512 x 512, in
   the game's look. Paste the ids into `Products.luau`.
3. **The Premium tab:** everything bought with Robux in one tab (packs first, then passes), each card with its perks,
   "Owned" once bought; the separate "Robux" tab goes. Phone layout and touch sizes (`phone-touch-kit-2026-11-29`),
   `ui-text-style`, `check_terms.py`. The Custom Alias card goes (plan 19).
4. **VIP:** the 1.5x XP and Reál in `RewardService` (a "VIP x1.5" line in the end-of-match rewards), the title
   (`Cosmetics.luau`, source `vip`), the VIP emote through the emote pipeline (`docs/emotes.md`, the animation bar, its
   own effect in full colour; Animations.blend is shared).
5. **More Emotes:** a 12-slot wheel for owners, 4 for everyone else. The slot count comes from the player, not a
   constant; `WheelMath` lays out 12 (30 degrees each, readable on a phone and with a gamepad stick); keys for slots 5 to
   12 in `Bindings.luau` (or a second ring on a modifier, whichever reads better; show the owner); the profile keeps up to
   12 (check no migration or load step trims it); if a pass is refunded, the extra slots hide but are kept.
6. The new passes the owner picked, each in its own commit.
7. A pass bought mid-session works at once (`PassService.Changed`); purchases logged as economy events
   (`Analytics`; the Studio MCP skill `rbx-instrument-analytics`).
8. **Tests:** `Monetization.spec` and `Emotes.spec` updated (multipliers, slot count by pass, receipts); in Studio, a
   test purchase of every pack and pass (free in Studio), the Reál arriving once, the wheel at 12, a match end with VIP.
   **Gate 2: the owner tries the Premium tab and the wheel in the game.**

## Done when

Every pack and pass the owner chose exists on Roblox with its id in `Products.luau`, shows in the Premium tab, and gives
what it says in a Studio test; specs pass; no real purchase was made; the owner said yes.

## Files

`Products.luau`, `UI/ShopPanel.luau` and `UI/Shop/*`, `Services/RewardService.luau`, `Services/PassService.luau`,
`EmoteWheel.luau`, `WheelMath.luau`, `UI/Wheel/*`, `Bindings.luau`, `Cosmetics.luau`, the VIP emote's files, specs.
Shares `ShopPanel.luau` and `Cosmetics.luau` with plans 04 (tab name) and 19 (alias card), `Products.luau` with 19,
Animations.blend (the VIP emote).

## Log

| Date | Who | What |
|---|---|---|
