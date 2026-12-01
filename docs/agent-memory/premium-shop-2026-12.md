---
name: premium-shop-2026-12
description: Plan 18 (2026-12-01): where VIP's 1.5x, the 12 wheel slots, 8 death slots, removable plain causes and gifting live, the owner's answers, the traps (a receipt never names the friend; extra slots are kept but hidden), what was and was not seen in the game
metadata:
  type: project
---

Owner's answers at gate 1 (2026-12-01, "yes to all"): packs 500/1,200/3,000/8,000 Reál for 49/99/199/399 Robux; VIP 399, More Emotes
199, Mass Murderer 149, a gift costs what its pass costs; VIP title "Death's Favorite" (id `title_vip` kept) with a slow gold shine;
VIP emote "Take the Throne" (a black throne rises from red smoke); 1.5x covers match pay and quests, NOT achievements, the daily
streak, emote bonuses or the training reward; the Emote Pack pass goes (its four emotes were already sold for Reál). Double Reál and
Director passes are gone, private-server owners set rules free.

**Where it lives.** `Shared/Products` (3 passes `vip`, `more_emotes`, `mass_murderer`; 3 gifts; ids 0 until created on Roblox),
`Shared/VipBonus` + `RewardService` + `ProgressRules` (one "VIP x1.5" line, `VipBonus.addLine` keeps it last), `Shared/EmoteWheel`
(`count(passes)`, 4 or 12), `Shared/DeathLoadout` (`count`, 4 or 8; `plain`, `setPlain`, `repair`, `resolve`), `Data/GiftLedger` +
`Services/GiftService` (gifts), `Services/PassService` (`grant`, attribute `LPasses` on every player), `UI/Shop/WheelSlots`,
`DeathSlots`, `PlainCauses` (inventory now; the shop's Your look after plan 19), `UI/Wheel` (layouts by slot count), migration v13.

**Traps.**
- Roblox's receipt names the buyer and the product, never the friend. The choice is saved in the buyer's profile before the purchase
  window opens (`giftPending`); the receipt becomes a gift in hand (`giftCredits`, under the receipt id) that is posted to the friend's
  inbox (data store `LGameGifts_v1`, never their session-locked profile) and collected when their data loads. A gift that cannot be
  posted stays in the buyer's hand, so Robux are never lost.
- Slots past the player's count (a refunded pass) are kept in the profile but hidden: every `EmoteWheel`/`DeathLoadout` function takes
  `count`, and moving an item to a visible slot clears its hidden copy.
- The Manual always keeps one cause: the last plain cause cannot be removed while no custom death is equipped, and `repair` brings Heart
  attack back for good when nothing is left. A cause a player no longer has resolves to the first cause they do have.
- The 3D revolver has eight chambers, so the 12-slot wheel uses the drawn cylinder (`fitRevolver`); a 3D twelve-chamber cylinder would
  need a Core props export and an import.
- Passes cannot be deleted on Roblox once made; create them not for sale and switch them on at publish.

**Checked 2026-12-01:** 400 pure specs passed (371 on main's same subset), looked at in a play test with a copy of this client: the 4 and
12 slot wheel, the inventory's wheel slots, death slots and plain-cause switches, the Manual with 11 causes, the gold title's gradient
moving. **Not seen:** the shop screen (waits for plan 19), the server paths in a play test (the place's server is older: ShopService
`cause`, GiftService, purchase receipts), a phone, a real purchase. Icons: `art/scripts/shop_icons.py`, `art/export/shop_icons/`.
Related: [[death-loadout-2026-11]], [[owner-answers-2026-11-30]], [[studio-play-test-spec-and-client-copy]].
