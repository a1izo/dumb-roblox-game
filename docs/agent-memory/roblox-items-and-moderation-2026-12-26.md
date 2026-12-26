---
name: roblox-items-and-moderation-2026-12-26
description: The owner's Roblox account was moderated on 2026-12-25 23:44 UTC, seconds after items named "Mass Murderer" were created; it is back; the ids of what exists, what is left, and what must not be repeated
metadata:
  type: project
---

**What happened.** The owner asked for the game page, the Robux items, badges and private servers. All ten items were created off sale
through Open Cloud. Roblox's text filter turned "Mass Murderer" and "Gift Mass Murderer" into "#####" (the pictures carried the same
words). About 19 seconds after the pass, and right as the first badge was made, the account was kicked from Team Create and every call
answered 403 "User is moderated". The owner's
notice confirms it: suspended for 1 day from 2026-12-26 00:44 their time, "Real-World Sensitive Events", an automatic decision about the
picture of "Gift Mass Murderer" (asset 91042153721850), which an agent uploaded. The owner's songs were not the reason.

**In the game too:** the pass's shown name in Products.luau and its gift are "More Deaths" (key `mass_murderer` stays), in the place since v875.

**Never again:** put a name or a picture's words through a harmless check first, one item, and stop at the first "####". Do not send the
words "Mass Murderer" to Roblox. "More Deaths" and "Gift More Deaths" passed the filter, and so did their new pictures.

**The account came back on 2026-12-26.** Everything below is on Roblox and connected in Products.luau and Achievements.luau.

**Items, all OFF SALE until the matching version is published (owner's yes, then both together):**

| Item | Kind | Id | Robux |
|---|---|---|---|
| vip | pass | 2133328110 | 399 |
| more_emotes | pass | 2133034175 | 199 |
| mass_murderer, shown as More Deaths | pass | 2133183638 | 149 |
| coins_500 | product | 3752441329 | 49 |
| coins_1200 | product | 3752441377 | 99 |
| coins_3000 | product | 3752441406 | 199 |
| coins_8000 | product | 3752441450 | 399 |
| gift_vip | product | 3752441499 | 399 |
| gift_more_emotes | product | 3752441535 | 199 |
| gift_mass_murderer, shown as Gift More Deaths | product | 3752441572 | 149 |

Put on sale: PATCH `/game-passes/v1/universes/{u}/game-passes/{id}` and `/developer-products/v2/universes/{u}/developer-products/{id}`, multipart, `isForSale` and `price`.

**Badges made (6 of 10, ids in `Achievements.BADGES`):** first_case, first_win, win_hand, win_zero, win_agent, win_butler.
**Badges left (4):** win_cultist "Devoted", survive10 "Hard to kill", arrest1 "Warrant served", ink1 "First entry"; pictures in art/export/badges.
Only five are free a day (UTC); a sixth answers "Expected badge cost is different". Always send `expectedCost` 0 so nothing is charged.

**Page:** the description and eight pictures are up (art/export/page; first is the owner's own drawing, its red splash and veins turned to black ink because thumbnails may not show heavy blood; the owner agreed), private servers are free (`privateServerPriceRobux` 0).
Page pictures: upload each as an Image with `assetPrivacy` "openUse", then PATCH `/assets/v1/assets/{placeId}?updateMask=previews` as
MULTIPART with the form field `request` = `{"assetId":..,"previews":[{"asset":"assets/<id>","altText":".."}]}`. As JSON it answers 404.
The list replaces what is there. The genre has no API: the owner sets it in the Creator Dashboard. No trailer yet.

**Ages 16+ on the page** is Roblox's default for every new game, not a fault of ours (docs: production/publishing/kids-and-select, read 2026-12-26). Under-16s need
from the owner: a verified account, 2-Step Verification, and a refundable fee or two months of Plus/Premium; and from the game 100 plays by highly
engaged 16+ players in 60 days. Progress: Creator Hub > the game > Publish Settings > Manage Audience.
