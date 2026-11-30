---
name: usernames-in-cases
description: Plan 19 (2026-11-30): the public name in a case is the Roblox username (NameUtil.publicName), aliases are gone; what a 20-character name needs on screen and how real names are kept clear of it
metadata:
  type: project
---

- `NameUtil.publicName(player)` is the one place the shown name comes from (`player.Name`; the owner may prefer
  `DisplayName`, a one-line change). State records and payloads call it `publicName`, never `name`: in several of them
  `name` means the secret real name.
- `NameUtil.dealRealNames` never deals a real name that a username or display name in the case spells: it would give
  the secret away and the chat filter would block the username.
- Usernames run to 20 characters with digits and underscores (aliases were 12 letters). Name rows
  (`Kit.nameLine`) shrink the name to fit and put the small print under it; the memorial card breaks it over two
  labels (`NameUtil.twoLines`; one label with a line break drew only the first line on the card).
- Seen 2026-12-01 in the game: the gothic Title face on the death banner makes mixed-case usernames harder to read (an
  x looks like an r, a gap after a capital N). Asked at gate 1; follow the owner's answer.
- On a phone the vote list draws 17 to 19 character names at about two thirds size.
- The Custom Alias pass, `AliasService` and `AliasRules` are deleted; old saves keep an unused `alias` field.
