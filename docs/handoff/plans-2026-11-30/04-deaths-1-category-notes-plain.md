# Plan 04: deaths 1, one category, the owner's notes, the three plain deaths

Read [RULES.md](RULES.md) first. Plans 05 and 06 wait for step 2 of this plan.

## The owner's words

"i dont know if the custom deaths have been remade but they still suck", "move the base deaths and custom deaths in the
same categories just deaths", and the screenshot (`art/refs/list_2026-11-30/gallery_match_cutscenes.png`) with
"Death: Heart attack", "Death: Disease", "Death: Accident" among the scenes that "all need revamps".

## What a death is today (`docs/agent-memory/deaths-current-state-2026-11-14.md`, still true)

- **18 deaths.** Three plain ones (`Config.DEATH_CAUSES`: Heart attack, Disease, Accident) and fifteen scene deaths
  (sold in the shop, Cosmetics kind `reason`).
- The plain ones: a collapse clip each (`art/scripts/deaths.py`: `collapseHeart`, `collapseDisease`,
  `collapseAccident`; timing in the generated `src/shared/Anim/DeathTiming.luau`) inside **the table cutscene**
  (`src/client/Presentation/Presenters/Death.luau`): the book, then the same cuts for all three (a wide, a push, two
  0.55 s witness cuts, the body from above).
- The fifteen scene deaths: one Luau module each in `src/client/Presentation/SceneDeaths/`, actor clips in
  `art/scripts/scene_actors.py`, sets in the Blender venue Scenes. **Every scene death's body falls with
  `collapseHeart`.** Diavolo equips four (`death-loadout-2026-11`); the Manual lists them, then the plain three.
- **Have they been remade? Yes.** All fifteen were rebuilt between 2026-11-08 and 2026-11-15 and got the new effects
  on 2026-11-26. So this is a second remake of work the owner has already turned down once: RULES.md's "say what is
  wrong before you build" matters most here.

## Steps

1. **One category: Deaths** (a small commit first).
   - Debug panel, Show tab (`src/client/Debug/DebugPanel.luau`: `GROUPS`, `GROUP_ORDER`, the "Cutscenes (in a match)"
     row): one group called "Deaths" holding all 18. The plain three play as they do now (on the person picked in
     People, or on yourself). The "The 15 scene deaths" button becomes "All deaths" and plays all 18.
   - The shop's and the inventory's "Custom deaths" tab is called "Deaths" (`Cosmetics.SUITS`, `UI/ShopPanel.luau`,
     `UI/InventoryPanel.luau`); the Manual keeps listing the equipped ones first, then the plain causes the player
     kept (plan 18 lets every player remove any of the plain three and owns that part of the Manual's screen).
   - `check_terms.py`, `ui-text-style`.
2. **The owner's notes on all 18.** Play every death in the place (the gallery; `studio-cutscene-testing`) and take
   stills at its key moments, or a short video. For each, write: what it is meant to be (its reference:
   `art/refs/deaths/<style>.md` for the nine from films and games), what reads badly, with times. Read what the owner
   already asked for on each, so nothing is lost: `docs/handoff/big-list-2026-11-14.md` items 4 to 10,
   `docs/handoff/list-2026-11-15.md`, `docs/handoff/list-2026-11-16.md` item 2, `cutscene-quality-bar`. Put it on one
   sheet (a doc or an artifact) and ask the owner to mark each death: **keep / fix these things / redo from nothing**,
   and which one they hate most. **Gate 1.** Copy their marks into this plan's Log: plans 05 and 06 work from them.
3. **The fall every death uses.** Rebuild the three collapses from real reference (filmed collapses: a heart attack,
   a faint from illness, an accident's blow), through the loop and the animation bar. Then give each scene death the
   fall its scene needs, or tell plans 05 and 06 which death should get its own (`Causes.CLIP` today is one clip for
   all).
4. **The table cutscene.** Each plain cause gets its own short scene instead of one set of cuts for all three: a heart
   attack, a disease and an accident should not look alike. Same length budget as today unless the owner agrees.
5. Pilot: **Heart attack**, the whole thing (fall, cameras, effects on its strongest beats). **Gate 2.** Then Disease
   and Accident.
6. Leftovers in this area: `Presentation/CustomDeaths.luau` (its effect table is empty), `Shared/Cinema/DeathCuts.luau`
   (`return {}`), `art/scripts/cinema/deathcuts.py` and `art/scripts/review_deaths.py` (they render nothing): delete
   what the rebuild does not use, with their callers.

## Done when

- The menus show one "Deaths" group or tab.
- The owner's marks for all 18 are in the Log.
- The owner said yes to the three plain deaths, seen in the game.

## Files

`art/scripts/deaths.py`, `Presenters/Death.luau`, `Anim/DeathTiming.luau` (generated), `Presentation/DeathFx.luau` and
`DeathVfx.luau` for the collapses' effects, the gallery part of `DebugPanel.luau`, the tab labels. Shares
Animations.blend and the Fx file.

## Log

| Date | Who | What |
|---|---|---|
| 2026-12-22 | a1izo coordinator | Step 1 done: one Deaths group in the shop, the inventory and the debug panel (3 plain + 15 scene deaths, an All deaths button). All 18 watched in the game. What is wrong, before building: the plain three share one red wash and tell no story; requiem holds one row of clones from 3.7 to 16 s; chip opens on unreadable close-ups; Blackwall is one camera for 23 s; lightning, heart, frost, dark and selection are too dark to read; dark goes bald and has a black gap; sam is flat red and blue frames; sans shows one frame until 25 s; patriot and walrider barely move the camera; god ends on a blank white. Clock and Iron Man are the best. Previews now come home through black (Cinema.comeHome), no grey frame. Gate 1: waits for the owner's keep / fix / redo marks. |
- 2026-12-22 (a1izo): the owner's yes to the new Heart attack (a scene of its own). On main. Disease and Accident next.
- 2026-12-23, a1izo coordinator: **Disease, first piece, waits for the owner** (branch `claude/partner-plans` only). Shot `DeathDisease`, 9.9 s, a new
  room in the Sets venue (`sets/clinic.py`, Sets v22, not imported). They wait for number 42, the board says 41; the cough takes them; the board
  turns 42 and nobody gets up. New for every shot: `shot.label` (text that changes in the scene) and `prop.print` (words on a prop). Seen in a play
  test with Bot5 and with the owner's own character as the victim; 632 specs pass. The room was drawn from thin wedges in plain colours, so its
  real surfaces have not been seen in the game.
- 2026-12-23 (a1izo): the owner's yes to Disease. On main and in the place (v701). Accident next, to the same standard.
- 2026-12-23, a1izo coordinator: **Accident, first piece, waits for the owner** (branch `claude/partner-plans` only). Shot `DeathAccident`, 10.3 s, a new
  set `maps/venues/sets/laundry.py` (a coin laundry at night, Sets v24). A chocolate bar sticks in the snack machine; they rock it, give up, it drops
  behind them, they run back for it and the machine comes down; one arm stands up with the bar. Seen in a play test with Bot5 as the victim (the room
  drawn from thin wedges in plain colours); 632 specs pass. Later the same day: seen again
  with Bot5 and with the owner's own character as the victim, the face lamps tuned in the game, the last camera tilted so the bar lies clear of the
  name card, and the old clip's full-screen white flash taken out of `DeathVfx` (it showed over the scene on every screen). The room's real surfaces
  have not been seen in the game.
- 2026-12-23 (a1izo): "the legs move a bit weird and the chocolate too, fix that and move on withoout waiting for aproval". Fixed: they face where they
  walk, the fall goes back over the heels onto the seat, a braced stance for the shaking, the bar in one grip from the flap until the hand opens, then a
  drop and a slide. Accident goes on main and in the place. A Broken Heart next.
- 2026-12-23 (a1izo): Accident is in the place (v703, saved, not published), watched in a match in its real laundry.
