# Plan 19: Roblox usernames instead of aliases

Read [RULES.md](RULES.md) first.

## The owner's words

"maybe take out aliases and use players roblox username because aliases arent even used anymore theyre kinda
pointless" (2026-11-30)

## What is there now

Every player in a case has two names:

- **An alias**, public: a codename from `NamePools.ALIASES` (or their own, with the Custom Alias pass:
  `Services/AliasService.luau`, checked by `Shared/AliasRules.luau`), set by `Services/NameService.luau` as the
  `Alias` attribute and the Humanoid's display name. It shows on the head tag (`World/NameTags.luau`), in chat, the
  meeting and vote panels, the HUD, notes, the reveal, the briefing ("YOUR ALIAS" caption, `UI/BriefingScreen.luau`),
  the role card, the ghost HUD and follow camera, the death and outro scenes, and the Trial's tip ("Others only see your
  alias").
- **A secret real name** (a first and last name from the pools): learned by staring, written in Death's Manual, blocked
  in chat. **This is the game and stays exactly as it is.**

The change: wherever the alias shows, show the player's Roblox username instead, and delete the alias system.

## Steps

1. List every place an alias is set, stored or shown: `grep -rin alias src` (about 40 files on 2026-11-30, client and
   server, plus `Debug/Bots.luau`, the lobby map, `Data/Migrations.luau`, `DataService`). Write the list in the Log.
2. Server: the public name is `player.Name` (the username, as the owner said; Roblox's display name is a one-line
   switch if the owner prefers it, say so in the report). Debug bots get a plain readable name. Rename the concept in
   the code (no field still called alias holding a username).
3. Delete: the alias pools, `AliasService`, the Custom Alias pass (`Products.luau`; plan 18 also edits that file),
   its shop card and lobby UI, `AliasRules` if nothing else checks names with it (keep the reserved words, including the
   retired name Inkbound, wherever player text is still checked). The profile's saved `alias` field: leave it in old
   saves or drop it with a new migration; never edit an old migration.
4. Texts: the briefing and the role card lose the "YOUR ALIAS" line (you know your own username) and keep "your real
   name"; the Trial's tip says others see your Roblox name and your real name is the secret; `check_terms.py`,
   `ui-text-style`.
5. Check nothing leaks the real name now that the shown name changed: chat still blocks real names; a username that
   happens to equal a pool real name does not give it away (the pools are made-up names; check the chat filter treats
   the two separately).
6. Specs updated (Monetization, Terms, any alias spec); play a case with bots and a second player: head tags show
   usernames, the Manual still needs the real name, staring still reveals it, votes and notes name people by username.
   Stills to the owner. **Gate: the owner's yes.**

## Done when

No alias in the code or on screen; usernames wherever a public name shows; real names unchanged; specs pass; a case
plays with no errors; the owner said yes.

## Files

About 40 files (step 1), mainly `NameService`, `AliasService`, `NamePools`, `AliasRules`, `NameTags`, the UI panels
listed above, `BriefingScreen`, `RoleCard`, `Trial.luau`, `Products.luau`. Shares `Products.luau` and `ShopPanel.luau`
with plan 18, `ShopPanel.luau` with plan 04.

## Log

| Date | Who | What |
|---|---|---|
| 2026-11-30 | a1izo: a19-usernames | Step 1, where the alias lived (`grep -rin alias src`, 334 lines in 61 files). Set: `NameService`, `AliasService`, `NamePools.ALIASES`, `AliasRules`, the `alias` pass in `Products`, `Match` state, `init.server`. Sent or logged: `Match`, `RoundService`, `ArrestService`, `DeathNoteService`, `DebugService`, `Elimination`, `EyesService`, `GhostService`, `HackService`, `MeetingService`, `NoteService`, `RagdollService`, `SabotageService`, `VoteService`, `CharacterService`, `Debug/Bots`. Shown: `ClientState`, `ChatController`, `BriefingScreen`, `RoleCard`, `Hud`, `VotePanel`, `MeetingPanel`, `ButlerPanel`, `PrivateScreen`, `PracticePanel`, `HackScreen`, `NoteOfferSlip`, `RevealScreen`, `GhostHud`, `FollowCam`, presenters `Death`, `Intro`, `Outro`, `NameTags`, `Puppets`, `Models.memorial`, lobby dummies, `TrialController`, `Trial`, `Copy/HowToPlay`, `Copy/Tableaux`, `DebugPanel`, `DebugTools`, `ShopPanel`. Comments only: `CoreGuiController`, `CosmeticsService`, `ProfileService`, `Config`, `Kit/Layout`. Saved profiles keep their `alias` field (`Migrations`, no new step). Left as is: `Governor`'s `ALIAS` table (a list of effect names, nothing to do with players). Also changed: scene deaths and win cuts that wrote a player's display name now write the username. |
| 2026-12-01 | a1izo: a19-usernames | Gate 1 asked. Play tested with no sync (branch code swapped into a play test; the place's scripts equalled main first). 68 spec files: 609 passed, 0 failed; after the memorial fix the five spec files of changed modules: 81 passed. Seen: head tags (drawn over bots by the test), role and corner card, Manual, a death by real name (a username written killed nobody), vote list, voted-out banner, results preview, memorial card, phone vote list and Manual (screen scaled, no device). Not seen: a second real player, chat, staring or hacking, briefing card, arrest window, Butler pick, Trial, a real ending, ghost view, notes. |
| 2026-12-01 | a1izo: a19-usernames | Meeting screen check in a clean play test (window in front, 55 fps). One drawing on the screen, so the overlap in the first gate pictures was the test's reload. Measured and seen: a long username cut 'is dead.' off the war room screen (the aliases' bell line was already cut); fixed with a size per length in MeetingService.setScreen, pictured before and after. Tags at the table: plates of long names touch across the room, stay readable, left alone. |
| 2026-12-02 | a1izo: a19-usernames | Gate 1 answered. The owner, exact words: "yes to all", replying to the open list, which for this plan read: "your yes on the usernames, with the death and voted-out banners in the handwriting font." So: usernames as shown (username, not display name; lobby tags keep display names; own username on the corner card; phone vote list shrinks long names), and the handwriting for names on the death and voted-out banners. Built: Match.announce takes a hand flag (death, voted out, left the case), Cinema.card a hand option (the two death cards), the announcer shrinks the line to fit the screen. |
| 2026-12-22 | a1izo: coordinator | Done, finished here after the session was stopped. Specs in a play test: main 599 passed, this branch 608 passed, 0 failed. A real match with bots given long usernames (branch server and client swapped in, nothing written to the place): death and voted-out banners in the handwriting seen, a 20-W name fits the screen on desktop and at phone size, MeetingService.setScreen itself ran and showed the whole line (TextFits true). On a phone a tip card can cover the start of the longest names for a moment, left alone. Not seen: a second real player, chat, staring or hacking, the arrest window, the Butler's pick, the Trial, a real ending, a real phone. |
