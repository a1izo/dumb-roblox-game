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
4. More passes: the owner picked **Mass Murderer** (8 death slots) and **Gifting** from the suggestions (below).

## The owner's answers on the passes (2026-11-30)

| Pass | Answer |
|---|---|
| VIP | Yes, as described above |
| More Emotes | Yes, 8 more wheel slots |
| **Mass Murderer** | Yes: Diavolo equips **8 custom deaths instead of 4** (`DeathLoadout.SLOTS`; the owner named it) |
| **Gifting** | Yes: buy VIP, More Emotes or Mass Murderer for a friend in the same server (see "Gifting" below) |
| Double Reál, Director (both coded) | **No**: "double real and director is just the vip i described". Delete the `coins2x` pass and its 2x in `RewardService`, and the `director` pass |
| Director's custom rules | **Free for private server owners**: whoever owns a Roblox private server of the game sets the rules in it, no pass (`DirectorService` drops its `PassService.owns(player, "director")` check; the lobby menu's "Private server" entry already shows only there) |
| Emote Pack (coded) | Not in the owner's list. Default: the pass goes and its pass-only emotes go on sale for Reál; gate 1 confirms |
| Starter Pack, Lobby Radio, Specter Pack, Quest Reroll, Showman, Calligrapher, Wardrobe, Cause of Death, Familiar, Engraved Manual | No |
| Custom Alias (coded) | Goes with plan 19 |

Never: anything that changes your chance of a role, and any paid random reward (Roblox requires the odds shown and
some countries forbid them).

Price ideas to start from (Robux, the owner sets them): packs 49 / 99 / 199 / 399; VIP 299 to 499; More Emotes 149 to
249; Mass Murderer 149 to 249; a gift costs the same as the pass.

## Gifting

Roblox cannot move a game pass to another account, so a gift is a **developer product** per giftable pass (VIP, More
Emotes, Mass Murderer). The buyer picks a player in the same server who does not own that pass yet; the receipt grants
it into **the recipient's** saved profile (`passes` gifted list), and `PassService.owns` counts a gifted pass the same
as a bought one. Traps to design for: the recipient leaving before the receipt is processed (never grant to the wrong
person, never lose the buyer's Robux: hold the gift as pending and grant it the next time the recipient's data is
loaded, or refuse the prompt unless the recipient's data is loaded and saved); a repeated receipt (the `ReceiptLedger`
rules); the recipient buying the pass themselves later (no double perk, nothing breaks); both players told in plain
words. Gifts are logged as economy events.

## Steps

1. **Gate 1:** send the owner the passes above with prices to fill in, and ask: the VIP title (keep "Patron of the
   Arts" or a new one, and what it says), the VIP emote's idea (one line and a reference), whether VIP's 1.5x also
   applies to quest and achievement rewards, and whether the Emote Pack's emotes go on sale for Reál (the default).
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
6. **Mass Murderer:** 8 death slots for owners, 4 for everyone else (`Shared/DeathLoadout.luau`, `ShopService`'s
   `deathSlot`, `UI/Shop/DeathSlots.luau`, the Manual's list in `UI/PrivateScreen.luau`, which lays out up to seven causes
   in two columns today). If the pass is refunded the extra slots hide but are kept. Plans 04 to 06 rebuild the deaths,
   not the slots: no conflict beyond the Manual's screen.
   **For everyone, pass or not (owner, 2026-11-30: "let the 3 plain ones be removed if a user wants to, that applies to
   everyone"):** each player can take any of the three plain causes (Heart attack, Disease, Accident) out of their
   Manual, beside their death slots in the shop's Your look and the inventory, and put them back. Saved in the profile
   (a new migration: everyone starts with all three on). The Manual always keeps at least one cause: the last plain cause
   cannot be removed while no custom death is equipped, and if a refund or an unequip leaves none, Heart attack comes
   back on its own. The server checks a written cause against the player's own list (a removed plain cause is refused
   like an unowned one). The Manual's layout must still fit the most a player can have, 8 custom deaths and the plain
   three (eleven), on phones too.
7. **Gifting** (the section above), then the removals: the `coins2x`, `director` and (if confirmed) `emotes` passes,
   Director's custom rules made free for private server owners.
8. A pass bought mid-session works at once (`PassService.Changed`); purchases logged as economy events
   (`Analytics`; the Studio MCP skill `rbx-instrument-analytics`).
9. **Tests:** `Monetization.spec`, `Emotes.spec` and `DeathLoadout.spec` updated (multipliers, slot counts by pass,
   receipts, gifts); in Studio, a test purchase of every pack, pass and gift (free in Studio), the Reál arriving once,
   the wheel at 12, eight death slots and the Manual's list, a gift landing on the second player, a match end with VIP,
   custom rules in a private server with no pass.
   **Gate 2: the owner tries the Premium tab and the wheel in the game.**

## Done when

Every pack and pass the owner chose exists on Roblox with its id in `Products.luau`, shows in the Premium tab, and gives
what it says in a Studio test; specs pass; no real purchase was made; the owner said yes.

## Files

`Products.luau`, `UI/ShopPanel.luau` and `UI/Shop/*`, `Services/RewardService.luau`, `Services/PassService.luau`,
`EmoteWheel.luau`, `WheelMath.luau`, `UI/Wheel/*`, `Bindings.luau`, `Cosmetics.luau`, the VIP emote's files,
`DeathLoadout.luau`, `UI/Shop/DeathSlots.luau`, `UI/PrivateScreen.luau`, `ShopService`, `DirectorService`,
`MonetizationService` and `ReceiptLedger` (gifts), the profile's gifted passes (a new migration), specs.
Shares `ShopPanel.luau` and `Cosmetics.luau` with plans 04 (tab name) and 19 (alias card), `Products.luau` with 19,
Animations.blend (the VIP emote).

## Log

| Date | Who | What |
|---|---|---|
| 2026-11-30 | a1izo: a18-shop | Gate 1 asked (prices, VIP title and emote, what VIP's 1.5x covers, the old Emote Pack, who creates the passes and products). Checked against the code: the Emote Pack's four emotes are already sold for 250 Reál each; an unallowed cause of death is replaced, not refused; Roblox's receipt does not say who a gift is for, so the server must save that before the purchase window opens; `InventoryPanel`, `QuickChatPanel` and `DirectorPanel` also change. No code yet |
| 2026-12-01 | owner (relayed by the coordinator) | Gate 1 answered, exact words "yes to all", to: (1) packs 500 Reál for 49 Robux, 1,200 for 99, 3,000 for 199, 8,000 for 399; VIP 399, More Emotes 199, Mass Murderer 149; a gift costs the same as the pass. (2) VIP title: a new one, "Death's Favorite", with a slow gold shine, instead of "Patron of the Arts". (3) VIP emote "Take the Throne": a black throne rises from red smoke and you sit looking down on the room. (4) The 1.5x bonus applies to match rewards and quests, not to achievements, the daily streak, emote bonuses or the training reward. (5) Delete the Emote Pack pass; its four emotes are already sold for Reál. (6) The session creates the passes and products through Studio after the owner approves a final list; the owner signs in and switches on the permission; untested, and they cannot be deleted afterwards. Still to name at gate 2 (not in the answered list): VIP XP also counts on the "Most Experience" board (recommended: allow) |
| 2026-12-01 | a1izo: a18-shop | Built without the shop screen (waits for plan 19): VIP 1.5x on match pay and quests, Death's Favorite with a gold shine, 12 wheel slots, 8 death slots, plain causes removable by anyone, gifting on the server, the three passes removed, migration v13, ten pictures (art/export/shop_icons). 400 pure specs pass (main's same subset 371). Seen in a Play test with a copy of this client: the 4 and 12 slot wheel, the inventory's slot rows and plain-cause switches, the Manual with 11 causes, the title's gold gradient moving. Not seen: the shop screen, the server paths in a play test (the place's server is older), a phone, a real purchase. Nothing created on Roblox |
| 2026-12-02 | owner (relayed by the coordinator) | Gate 1b answered, exact words "yes to all", to: "Do you approve this list as it is, or which names, prices, texts or pictures would you change?" (the ten items with their prices, texts and pictures, created NOT for sale, VIP not on sale before Take the Throne exists, nothing deletable afterwards, the owner switches on Studio's permissions for game passes and developer products himself). Nothing is created until the coordinator says "permissions on" |
| 2026-12-22 | a1izo coordinator | The owner said yes to the Premium tab and Take the Throne (their aura-free clip and effect); merged to main. Still to do: create the ten items on Roblox, off sale, once the owner switches on the permissions. Not tested: a real phone, real prices, real purchases. |
