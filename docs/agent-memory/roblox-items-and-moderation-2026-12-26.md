---
name: roblox-items-and-moderation-2026-12-26
description: The owner's Roblox account was moderated on 2026-12-25 23:44 UTC, seconds after items named "Mass Murderer" were created; the ids of what exists, what is left, and what must not be repeated
metadata:
  type: project
---

**What happened.** The owner asked for the game page, the Robux items, badges and private servers. All ten items were created off sale
through Open Cloud. Roblox's text filter turned "Mass Murderer" and "Gift Mass Murderer" into "#####" (the pictures carried the same
words). About 19 seconds after the pass, and right as the first badge was made, the account was kicked from Team Create and every call
answered 403 "User is moderated". The owner's
notice confirms it: suspended for 1 day from 2026-12-26 00:44 their time, "Real-World Sensitive Events", an automatic decision about the
picture of "Gift Mass Murderer" (asset 91042153721850), which an agent uploaded. The owner's songs were not the reason.

**In the game too:** the pass's shown name in Products.luau and its gift become "More Deaths" (key `mass_murderer` stays) at the next sync.

**Never again:** put a name or a picture's words through a harmless check first, one item, and stop at the first "####". Do not send the
words "Mass Murderer" to Roblox. The agreed plan was "More Deaths" and "Gift More Deaths"; art/export/shop_icons has the new pictures.

**Do nothing on Roblox until the owner says the account is back and what the notice said.** Do not use another account to get round it.

**Exists on Roblox (all off sale; the ids are NOT in Products.luau or Achievements.luau yet):**

| Item | Kind | Id | Robux |
|---|---|---|---|
| vip | pass | 2133328110 | 399 |
| more_emotes | pass | 2133034175 | 199 |
| mass_murderer (name filtered, rename + new picture) | pass | 2133183638 | 149 |
| coins_500 | product | 3752441329 | 49 |
| coins_1200 | product | 3752441377 | 99 |
| coins_3000 | product | 3752441406 | 199 |
| coins_8000 | product | 3752441450 | 399 |
| gift_vip | product | 3752441499 | 399 |
| gift_more_emotes | product | 3752441535 | 199 |
| gift_mass_murderer (name filtered, rename + new picture) | product | 3752441572 | 149 |
| first_case "First case" | badge | 889459981515845 | |

**Left to do:** rename and re-picture the two items; the nine other badges drawn in art/export/badges (art/scripts/badge_icons.py; five
free a day, `expectedCost` 0 so nothing is ever charged); ids into the code, sync, play-test; description, screenshots (Studio's
screen_capture leaves full PNGs in %LOCALAPPDATA%\Roblox\tmp-capture-storage), genre; private servers
(`privateServerPriceRobux` 0 on the universe is free ones, null is off); then publish and put the items on sale together, on the owner's yes.

**Description, not sent:**

    Someone in this room is Diavolo. Write a name in Death's Manual and it comes true.

    Find the killer before the Bureau runs out of agents. Work case files, search for notes, call meetings and vote.

    6 to 12 players
    Five roles: Diavolo, Muerto, Ace, the Butler and the Operatives
    Three maps: the Bureau, a campus and Tokyo at night
    Emotes, custom deaths, quests and daily streaks
    Duels and parkour while you wait
