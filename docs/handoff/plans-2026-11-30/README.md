# The 2026-11-30 list and its plans

The owner's answers of 2026-11-30, turned into separate plans. Each plan is its own file in this folder and stands
alone: hand one file to one agent or one person. Everyone reads [RULES.md](RULES.md) first.

Picture: `art/refs/list_2026-11-30/gallery_match_cutscenes.png` (the debug panel's row of match cutscenes).

## The owner's words (kept as written)

1. "i want to get RID of that dumbass fire, i hate that everything relies on it (im talking about the fire from aura
   and its 3 levels) everything that uses it should use their own individualized effect"
2. "we need a cleanup session in general theres a lot unused stuff"
3. "i dont care for it, but there are some university map assets that are bugged and need revamped" ("it" = the size
   budget exceptions)
4. "yeah sure" (to: the Deathsinger forming on "EAT IT!" in Diavolo's scene, keep or remove)
5. "yes" (to: a darker polished University floor, a sheen on painted walls, more contact shadows)
6. "wdym" (to: where effect textures come from, and which effects are the bar; see Open questions)
7. "butler and ace are perfect just a bit short, diavolo has a few clipping issues and ryuk is still weird, operative
   has a few clipping issues with player accesories and the id when camera zooms in, i dont know if the custom deaths
   have been remade but they still suck, and the things from the screen shot and the winning animations all need
   revamps"
8. "move the base deaths and custom deaths in the same categories just deaths. make the list and plan of what needs to
   be done, separate all plans so that i can take some for my agents and my partner can take some for his"

Later the same day:

9. "yes ofc" (to: may agents use free texture packs or AI-generated pictures for effects)
10. "yes, but also theres still remnants of "ink splatters" and stuff so clear that out" (the "yes" to: keep Ink Game's
    emotes and Jujutsu Shenanigans' hits as the bar)
11. "make a new plan for implementing monetazation or the so called premium shop, you should be able to buy currency and
    a few gamepasses, im thinking vip which is 1.5 exp and 1.5 currency and a special vip title and emote, a more emotes
    gamepass which adds 8 slots to the emote wheel because it fits perfectly and suggest some more for me i cant think of
    any others"
12. "also maybe take out aliases and use players roblox username because aliases arent even used anymore theyre kinda
    pointless"

## Decisions taken from these words

- The aura (the body flame with 3 levels) goes. Every emote that wears it gets an effect of its own. No shared body
  flame replaces it. (Plans 02, 03.)
- The size budget exceptions stand (Fx 4 and Fx 5 lines in `art/budget.json`, the University's 0.07 megapixels over).
  Roblox's hard limits still hold (20,000 triangles a mesh, 20 MB an upload).
- The Deathsinger forming on "EAT IT!" stays. ("yeah sure" read as keep. Say so if you meant remove.)
- Yes to the darker polished University floor, the painted-wall sheen and contact shadows in ceiling creases and wall
  corners. (Plans 14, 15.)
- RoleAce and RoleButler are approved as they are. They only get longer: new beats added, nothing existing changed.
  (Plan 13.)
- Base deaths (Heart attack, Disease, Accident) and custom deaths are one category, **Deaths**, in the plans and in the
  game's menus. (Plans 04, 05, 06.)
- Effect textures may come from free texture packs (free for use in a game; note the source and licence) and from
  AI-generated pictures, as well as our own scripts. The bar stays Ink Game's emotes and Jujutsu Shenanigans' hits.
- Every leftover ink splatter goes. (Plan 17.)
- A premium shop: Reál packs, VIP (1.5x XP and Reál, a VIP title and emote), More Emotes (12 wheel slots), more passes
  for the owner to pick. (Plan 18.)
- Aliases go: the public name in a case is the Roblox username. The secret real name stays. (Plan 19.)
- Every player, pass or not, may remove any of the three plain causes from their Manual ("let the 3 plain ones be
  removed if a user wants to, that apllies to everyone"); at least one cause always stays. (Plan 18.)

## Who takes what

a1izo asked for two coordinator prompts, negru's team taking 75% of the plans and a1izo's the rest. Each prompt starts a
coordinator session that splits its share into sub-sessions, carries the owner's verdicts at the gates, checks the work
before it merges and keeps this table and the Logs true.

| Team | Plans | Prompt |
|---|---|---|
| negru (15) | 00, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16, 17 | [PROMPT-partner.md](PROMPT-partner.md) |
| a1izo (5) | 01, 02, 03, 18, 19 | [PROMPT-a1izo.md](PROMPT-a1izo.md) |

negru's side holds the place keeper (plan 00): the only one who imports into, syncs and saves the place, for both teams.
The two teams share big files through [LOCKS.md](LOCKS.md) and ask the keeper for syncs there.

On 2026-12-22 a1izo asked their coordinator to do negru's unfinished plans too (04 to 17): negru's team had done 00, most
of 14 and the place side of 17, and had not begun the rest.

## The plans

"Shares" lists the shared files a plan rebuilds: two plans that share one must not rebuild it at the same moment (see
RULES.md, "Shared files"). Studio = needs the Roblox place open.

| # | Plan | In plain words | Studio | Can start | Shares | State |
|---|---|---|---|---|---|---|
| 00 | [Place up to date](00-place-up-to-date.md) | Bring the two newest maps and the newest code into the game, so everyone can judge their work there | Yes, all of it | Now | The place | Done 2026-11-30 (place v675) |
| 01 | [Cleanup 1: repo, disk, dead code](01-cleanup-repo-disk-dead-code.md) | Delete old copies, old branches, dead code and leftovers that nothing uses (about 10 GB of disk) | One play test | Now | Animations.blend (once) | Done 2026-12-22 |
| 02 | [Aura out 1: Menacing, Blindfold, Write in the Air](02-aura-out-poses-props-older.md) | Their own effect for Menacing Pose (all six forms), Blindfold Lift and Write in the Air | For pictures | Now | EmoteFx/init, Fx file | Done 2026-12-22 |
| 03 | [Aura out 2: the four Godhood emotes](03-aura-out-godhood.md) | Their own effect for New World, Reaper's Eyes, Just As Planned, Final Breakdown; then the aura is deleted | For pictures | Now | EmoteFx/init, Fx file | Done 2026-12-22 |
| 04 | [Deaths 1: one category, the owner's notes, the three plain deaths](04-deaths-1-category-notes-plain.md) | One "Deaths" group in the menus; watch all 18 deaths and get your marks; remake Heart attack, Disease, Accident | Yes | Now | Animations.blend, Fx file | a1izo: done. Heart attack, Disease and Accident are remade, on main and in the place |
| 05 | [Deaths 2: the nine from films and games](05-deaths-2-sourced-scenes.md) | Remake requiem, Blackwall, God, Iron Man, Sam, Walrider, sans, patriot, selection as you marked them | Yes | After 04's notes | Scenes venue, Animations.blend, Fx file | a1izo: Marked 2026-12-22: six to redo, three to fix; Let's dance! done (owner's yes 2026-12-23), Blackwall gateway (v715), Walrider (v719) I.. am.. (v727) and Dead by selection (v735) done: all to redo are in; the four to fix (sans, god, requiem, patriot) stay as they are: the owner said skip to the wins (2026-12-23) |
| 06 | [Deaths 3: the six of our own](06-deaths-3-original-scenes.md) | Remake broken heart, frost, lightning, potato chip, clock, dark as you marked them | Yes | After 04's notes | Scenes venue, Animations.blend, Fx file | a1izo: Marked 2026-12-22: two to redo, four to fix. Both redone (Frozen, A Broken Heart) Struck by Lightning, Choked on a Potato Chip, Their Time Ran Out and Taken by the Dark, in the place (v757): this plan is done, bar any marks |
| 07 | [Win cutscenes](07-win-cutscenes.md) | Revamp all eight win cutscenes, one first for your verdict | Yes | Now | Sets venue, Animations.blend, Fx file | a1izo: God of the New World and The Pin done (owner's yes 2026-12-22), The Final Page for both sides (v762, v767) and Case Closed for the Bureau (v770) and for the Coven (v774) and Checkmate for the Bureau (v779) and the Coven (v784) and God of the New World for the Bureau (v787) done: all of them |
| 08 | [Match scenes 1: Verdict and Arrest](08-match-verdict-arrest.md) | Revamp the voted-out scene and the arrest | Yes | Now | Animations.blend if acted | a1izo: Done: Arrest (owner's yes 2026-12-22), Voted out (2026-12-23) |
| 09 | [Match scenes 2: the two Outros](09-match-outros.md) | Revamp the end of a case for the Bureau and for Diavolo | Yes | Now | Animations.blend if acted | a1izo: Diavolo's ending done (owner's yes 2026-12-23); the Bureau's too (owner's yes 2026-12-23), both in the place (v697) |
| 10 | [Match scenes 3: the case intro](10-match-intros.md) | Find which intro you saw, then revamp the case openings | Yes | Now | Animations.blend | a1izo: Done 2026-12-24, in the place (v799) |
| 11 | [Diavolo, Ryuk and the Eyes deal](11-diavolo-ryuk-eyes-deal.md) | Fix Diavolo's clipping, give Ryuk a body that bends, remake the Eyes deal | Yes | Now | Core props, Animations.blend | a1izo: Clipping and Eyes deal done (owner's yes 2026-12-23); the jointed body waits for its upload |
| 12 | [Operative clipping](12-operative-clipping.md) | Stop player accessories and the ID card clipping in the Operative scene (and build the fix every scene can use) | Yes | Now | Animations.blend, Core props (maybe) | a1izo: The hiding taken out at the owner's word (2026-12-23); the badge camera moved instead. Done |
| 13 | [Ace and Butler, longer](13-ace-butler-longer.md) | Add a few seconds of new beats to both, change nothing you liked | Yes | Now | Animations.blend | Done 2026-12-22 (owner's yes to both) |
| 14 | [University map](14-maps-university.md) | Find and remake the bugged University props; the darker polished floor | Yes | Now (best after 00) | Campus venue | a1izo: done, v43 in the place (v694) |
| 15 | [Walls sheen, contact shadows, room light](15-maps-sheen-contact-fill.md) | Painted walls catch the light, dark creases and corners, each room's fill light tuned | Yes | After 14 | Agency, Campus, Tokyo venues | Done 2026-12-24. Office (v801) and University (v803) done; sheen skipped (owner). Tokyo's bright spawn done (v806) |
| 16 | [Cleanup 2: the old effects code](16-cleanup-old-effects.md) | Delete the old effects system once the plans above no longer use it | Yes | Last | Fx file | Done 2026-12-24 (place v805); three unused pictures leave with the next Fx export |
| 17 | [Ink out](17-ink-out.md) | Find and remove the last ink splatters (likely old leftovers in the place itself) | Yes | Now | The place, Core props (with 11 or 12) | a1izo: Repo side done; old folders wait for the owner |
| 18 | [Premium shop](18-premium-shop.md) | Reál packs, VIP, More Emotes, Mass Murderer (8 death slots) and gifting, all in the Premium tab; Double Reál and Director passes removed | For tests | Now | ShopPanel, Products, Animations.blend (VIP emote) | a1izo: on main; items on Roblox wait for the owner |
| 19 | [Usernames instead of aliases](19-usernames-not-aliases.md) | Show each player's Roblox username in a case; delete the alias system; real names stay secret | For a test case | Now | ShopPanel, Products | Done 2026-12-22 |

### Order in short

- **Start any time:** 00, 01, 02, 03, 04, 07, 08, 09, 10, 11, 12, 13, 14, 17, 18, 19.
- **After 04's notes from you:** 05 and 06.
- **After 14:** 15.
- **Last, once 02 to 10 are merged:** 16.
- 00 should run early: everything else is judged in the game, and the game is behind the repo today.
- Every revamp shows you its first piece and waits for your yes before doing the rest.

### Picking plans so two people never collide

- One person per plan.
- Plans that share a row in RULES.md's "Shared files" table can still run at the same time, as long as their owners
  take turns on that file (a quick message: "taking Animations.blend", "done").
- These work in completely separate places and never collide: 02 or 03 (emote effects), 04 to 06 (deaths), 07 (wins),
  08 to 10 (match scenes), 11 (Diavolo), 12 (Operative), 13 (Ace and Butler), 14 and 15 (maps).
- 18 (premium shop) and 19 (usernames) both edit the shop screen and the product list, and 04 renames a shop tab: fine
  at the same time, but merge with care.
- Only one person at a time changes the place itself (imports, script syncs, saving). Plan 00 sets up how.

## Open questions for the owner

1. **The Manual's, the Trial's and the braziers' fire** (not the aura): the new flame looked worse in the lobby, so
   they still use the old one. Default: keep the old flame for good, and plan 16 deletes the unused new one.
2. **Remote branches** `wip/scene-deaths` and `wip/scene-sets` on GitHub: fully merged. Plan 01 asks before deleting
   them.
3. **Premium shop:** the passes are chosen (VIP, More Emotes, Mass Murderer, gifting; private-server rules free for
   server owners). Still open, asked at plan 18's first gate: the prices, the VIP title and emote, the old Emote Pack.
4. Answered 2026-11-30: effect textures may come from free packs and AI pictures; the bar stays Ink Game's emotes and
   Jujutsu Shenanigans' hits.

## Not planned (say if you want any of these)

- Three emotes the motion check marked "redo, low": The Long Climb, Dice Tower, Pre-Dawn Bonk
  (`docs/handoff/emote-motion-report-2026-11-16.md`).
- The Tokyo crowd's two leftovers: walkers released side by side brush at a turn; two queues meeting at one corner
  stand too close (`docs/agent-memory/crowd-done-test-2026-11-29.md`).
- The frame rate on a real phone, and in a full lobby, has never been measured.
- Tokyo got none of the room lighting and surface detail work (no triangles left in its budget).
- The meeting intro: rebuilt 2026-11-17, no verdict from you yet.
