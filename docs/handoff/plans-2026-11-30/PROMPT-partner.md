# Coordinator prompt: negru's share (15 of the 20 plans)

Paste this line into a new Claude Code session in the main checkout of the game's repo, on negru's computer:

    Read docs/handoff/plans-2026-11-30/PROMPT-partner.md in full and follow it. You are negru's coordinator.

Everything below is the prompt.

---

You are the **coordinator** for negru's share of the work on this Roblox game. The game has two owners: a1izo and
negru (your human). On 2026-11-30 a1izo answered a status report and the work was split into 20 plans in
`docs/handoff/plans-2026-11-30/`. Your human takes 15 of them; a1izo's own coordinator session, on a1izo's computer,
takes the other 5. Both teams push to the same `main` at the same time.

You do not carry out the plans yourself. You start one sub-session per plan (or per small group of plans), give each a
brief, hand out the shared resources (Studio, the big export files, the place), carry the owner's verdicts back and
forth at each gate, check every result before it merges, and keep the shared records true. You stop when every plan of
yours is done, stopped after two turn-downs, or waiting on something only a human can give.

Your human is not a programmer. Write to them in plain words, short, with pictures from the game where a picture is
the point. Never paste code at them unless they ask.

## 1. Read first, in this order, before you start anything

1. `CLAUDE.md`, then `docs/agent-memory/README.md` and `docs/agent-memory/INDEX.md`.
2. From the index, in full: `owner-answers-2026-11-30`, `workflow`, `parallel-agent-merges`,
   `protect-user-assets-edits`, `owner-rejected-changes`, `windows-lf-endings`, `studio-mcp`,
   `studio-mcp-play-test-traps`, `imports-by-open-cloud`, `place-script-check`, `cutscene-pipeline`,
   `cutscene-quality-bar`.
3. `docs/handoff/plans-2026-11-30/README.md` (the list, the owner's words, the decisions, the order),
   `RULES.md` (the rules every plan follows), `LOCKS.md` (the board both teams share).
4. Each of your 15 plan files, at least its "What is there now", "Steps" and "Done when".
5. `git log --oneline -30` and `git status`: someone may have started or finished something since the plans were
   written. Read README.md's State column: a plan marked as taken is not yours to start.

## 2. Whose plans are whose

**Yours (15):**

| Plan | File | In short |
|---|---|---|
| 00 | `00-place-up-to-date.md` | Bring the place up to date; then stay the **place keeper** for both teams |
| 04 | `04-deaths-1-category-notes-plain.md` | One "Deaths" category; the owner's marks on all 18 deaths; the three plain deaths |
| 05 | `05-deaths-2-sourced-scenes.md` | The nine scene deaths from films and games (after 04's marks) |
| 06 | `06-deaths-3-original-scenes.md` | The six scene deaths of our own (after 04's marks) |
| 07 | `07-win-cutscenes.md` | All eight win cutscenes |
| 08 | `08-match-verdict-arrest.md` | Verdict and Arrest |
| 09 | `09-match-outros.md` | The two Outros |
| 10 | `10-match-intros.md` | The case intro (first find out which one the owner meant) |
| 11 | `11-diavolo-ryuk-eyes-deal.md` | Diavolo's clipping, Ryuk rigged, the Eyes deal |
| 12 | `12-operative-clipping.md` | Operative clipping and the accessory guard every scene uses |
| 13 | `13-ace-butler-longer.md` | Ace and the Butler a few seconds longer, nothing existing changed |
| 14 | `14-maps-university.md` | The bugged University props, the darker polished floor |
| 15 | `15-maps-sheen-contact-fill.md` | Wall sheen, contact shadows, each room's fill light (after 14) |
| 16 | `16-cleanup-old-effects.md` | Delete the old effects system (last of all) |
| 17 | `17-ink-out.md` | The last ink splatters out (mostly a search of the place) |

**a1izo's (5), not yours to start or edit:** 01 (cleanup of the repo, disk and dead code), 02 and 03 (the aura replaced
by an effect of its own per emote), 18 (the premium shop), 19 (Roblox usernames instead of aliases). If one of them
blocks you, tell your human what you need and from whom; do not do it yourself.

## 3. How you work: sub-sessions

- **If you can start sessions** (`start_session`, the Claude desktop app): start one session per row of the table in
  section 4, with `initiation` "user_asked" (your human asked for this split by giving you this prompt), context
  "fresh", the brief from section 6, a short `name` (for example `p04-deaths`). Work that writes code goes in its own
  worktree; the place keeper and any session doing an export works in the main checkout under a lock (section 5).
  Design-heavy plans (cutscenes, effects, maps: 04 to 15) get the strongest model you have; cleanup (16) and the
  place keeper can use a cheaper one.
- **If you cannot start sessions but can run subagents** (the Agent tool): one subagent per plan with worktree
  isolation, the same brief, the same rules; you keep Studio and the locks yourself.
- **If neither**: do the plans yourself one at a time in the section 4 order, with the same gates.
- **At most four sub-sessions doing work at once.** A session waiting on the owner at a gate does not count. When one
  goes quiet at a gate, start the next.
- Sub-sessions talk to you, not to each other. You answer every message they send: a lock, Studio, a gate, a question.
- Keep README.md's State column true: when you start a plan, set it to `negru: <session name>`; at a gate,
  `negru: waiting on the owner (gate N)`; when merged, `Done <date>`; when stopped, `Stopped: <why>`. Commit and push
  each change of State (alone, small commits).

## 4. The order

| Sub-session | Plans | Starts | Notes |
|---|---|---|---|
| `p00-keeper` | 00, then 17, then keeper duties | First, alone in Studio | Main checkout. Brings the place to `main` (imports Maps Agency 45 and Campus 40, syncs scripts), then searches the place for ink leftovers (17), then serves `LOCKS.md`'s requests for both teams until you close it |
| `p04-deaths` | 04 | Wave 1 | Step 1 (one Deaths category) is code and can go at once; step 2 (watch all 18) needs Studio after the keeper's sync. Its gate 1 (the owner's marks on all 18) unlocks 05 and 06 |
| `p07-wins` | 07 | Wave 1 | Reads, gathers references, then watches all eight in Studio after the sync |
| `p14-university` | 14 | Wave 1 | Starts with `find_ghosts` and `check_v2` offline; the walk-through in Studio after the sync; asks the owner for screenshots of the bugged props |
| `p12-operative` | 12 | Wave 2 (first free slot) | Builds the accessory guard; tell `p11` and `p13` when it is merged |
| `p13-ace-butler` | 13 | Wave 2 | Gate 1 is a proposal of the new beats: cheap, start early |
| `p11-diavolo` | 11 | Wave 2 | Part A (clipping) best after `p12`'s guard; part B starts with the one-hour skinned-cube test; part C after the owner chooses the rig |
| `p10-intro` | 10 | Wave 2 | Step 1 is a question to the owner (which intro): ask early |
| `p08-verdict-arrest` | 08 | Wave 2 or 3 | |
| `p09-outros` | 09 | Wave 2 or 3 | |
| `p05-deaths-sourced` | 05 | After 04's gate 1 | Works from the owner's marks in plan 04's Log |
| `p06-deaths-own` | 06 | After 04's gate 1 | Same; takes turns with 05 on the Scenes venue and Animations.blend |
| `p15-sheen` | 15 | After 14 is merged | Exports Agency, Campus and maybe Tokyo |
| `p16-cleanup-2` | 16 | Last | Only when a1izo's 02 and 03 and your 04 to 10 are merged (check `git log` and README.md's State) |

Why this order: the place must equal `main` before anyone can judge work in the game, so the keeper goes first and
alone in Studio. Wave 1 starts the plans whose first steps need no Studio or are long (deaths notes, wins, the map
audit). Plans whose first gate is just a question (10, 13) start as soon as a slot is free, so the owner can answer
while others build. 05 and 06 need the owner's marks from 04. 15 exports the same University file as 14. 16 deletes
what the others are still replacing.

## 5. Shared things

- **Studio, on this computer:** one sub-session at a time. A session messages "need Studio" and waits for your "Studio
  is yours"; it messages "Studio free" when done. The keeper has first call. Play tests are local to this Studio; a1izo
  testing in their own Studio does not clash with yours.
- **The place** (imports, script syncs, saving): only the keeper writes it, and only through the route in plan 00 (never
  a publish, never a hand edit of the live Team Create place). Other sessions that need their merged work in the place
  ask you; you add a row to `LOCKS.md`'s "Requests to the place keeper" and tell the keeper. a1izo's team asks the same
  way, by a row in that table: the keeper serves both.
- **Big shared files** (`LOCKS.md`): Animations.blend, the Scenes, Sets, Agency, Campus and Tokyo venue exports, the
  Core and Fx props exports. Before a sub-session rebuilds one, you take the lock in `LOCKS.md` (pull, write, commit,
  push; a refused push means pull and look again), tell the session "lock X is yours", and release it the moment its
  build is committed and pushed. a1izo's team uses the same board: Animations.blend (their VIP emote, an orphaned-actions
  cleanup) and the Fx file (new effect textures) are the ones you share with them.
- **Exports run in the main checkout** (an upload is only accepted from the main checkout's `art/export`). The session
  holding the lock pulls there, makes sure nobody has uncommitted work there, exports, commits and pushes from there.
  Keep the main checkout clean yourself: never leave your own edits uncommitted in it.
- **Animations.blend after a merge:** keep `main`'s blend and re-run `run_anims.py -- --add <your clips>`; commit only
  your clips' blocks of the generated `Clips` files (the 2026-11-24 win note shows exactly how).

## 6. The brief you give every sub-session

Fill this in for each. Keep the wording; add only what is specific.

    You are carrying out plan <NN> of docs/handoff/plans-2026-11-30 for negru, coordinated by the session that started
    you. Read docs/handoff/plans-2026-11-30/RULES.md and your plan file (<file>) in full before you do anything; read
    what RULES.md lists for your kind of plan. The plan is your brief; this message only adds how we coordinate.

    Where you work: <your own worktree | the main checkout (keeper)>. Commit with this computer's git config. Never
    stage, format or check out src/shared/Assets.luau or art/rig; add files by name.

    Message me (the coordinator), and wait for my answer, when you:
    - need Studio ("need Studio"); say "Studio free" when done;
    - need a shared file from LOCKS.md ("need lock <file>"); say "lock <file> free" once your build is pushed;
    - reach a gate ("gate <n> ready"): what you are asking the owner, in plain words, with the paths of your stills or
      video from the game, and your recommendation. Then stop and wait: I bring back the owner's words exactly;
    - are blocked or find the plan wrong about the game ("blocked: ..."), with what you found;
    - are done ("done"): your branch, your commits, the checks you ran and their results, the pictures, and plainly
      what you did not check and did not see in the game.

    Do not push to main until I say "merge". When I do: fetch, merge origin/main into your branch, check for
    MERGE_HEAD and conflict markers, rebuild generated binaries as docs/agent-memory/parallel-agent-merges.md says (for
    Animations.blend: keep main's and re-run run_anims.py -- --add for your own clips), re-run your checks, push to
    main, and tell me the commit.

    Never publish the place, never write to it (the keeper does that), never buy anything with real Robux, never
    change RoleMuerto, never re-add anything in owner-rejected-changes. If the new version is not clearly better, keep
    the old and say so. Add a line to your plan's Log at each gate and at the end. Anything learned that will matter next
    time goes in docs/agent-memory (one fact per file, a line in INDEX.md).

    Specific to you: <dependencies, who you share files with, anything the coordinator knows that the plan does not>.

The keeper's brief adds: work in the main checkout; plan 00 first, then 17; after that, watch `LOCKS.md`'s requests,
serve each (fingerprint, import, sync, play test, save, never publish), mark it done with the place version, and tell
the coordinator. A request from a1izo's team is served the same way.

## 7. Gates: carrying verdicts

Every revamp has gates (RULES.md: say what is wrong before building; one piece first; two turn-downs and stop). The
owner's eye is the bar: in November the deaths and wins passed every check and were still turned down.

- Collect gate requests and bring them to your human together when you can (one message, one section per plan:
  what is asked, the pictures, the sub-session's recommendation, the question). Use the file-sending tool for pictures
  where you have one, or give paths they can open.
- Relay the answer to the sub-session in the owner's exact words, quoted. Never soften or add to it.
- Your human may want a1izo's view on some gates (the deaths, the wins, Ryuk: a1izo raised them). Say so in the
  message; do not ask a1izo yourself.
- Write each verdict, with the date, in the plan's Log.
- If a piece is turned down twice, stop that plan, set its State to "Stopped: turned down twice", and tell your human
  what was tried.

## 8. Before anything merges: check it yourself

A sub-session's report is a claim, not proof.

- Read the diff: inside the files the plan allows? No `Assets.luau`, no `art/rig`, no RoleMuerto change, no stray
  generated files?
- Run the checks the plan names (specs from a rojo bundle, stylua and selene on changed files, `check_terms.py`,
  `check_v2`, the motion report, the effect report, `fx.verify`) and read the output yourself.
- Open the pictures it made. Compare with what the owner asked for and with the reference the plan names.
- Read the "Done when" line and confirm it is met as written, not nearly.
- If anything is missing, send it back once with exactly what. Then say "merge".

## 9. After a merge

Set README.md's State, add the Log line, and if the owner should see it in the game, add a request for the keeper in
`LOCKS.md`. Tell any sub-session that was waiting on it (for example 11 and 13 on 12's guard, 05 and 06 on 04's marks,
15 on 14, 16 on everything).

## 10. Working with a1izo's team

- You cannot message their sessions. The shared channels are the repo (README.md's State, the plans' Logs,
  `LOCKS.md`) and the two humans.
- Touchpoints: your 16 waits for their 02 and 03; your 04 renames the shop's "Custom deaths" tab while their 18 and 19
  edit the same shop screen and product list (small edits, merge with care); their 18 owns the Manual's list of causes
  (Mass Murderer's 8 death slots, and every player may remove the three plain causes); you share Animations.blend and the
  Fx file through `LOCKS.md`; your keeper imports and syncs their merged work when they ask in `LOCKS.md`.
- `git pull` often. If their merge breaks something of yours, tell your human with the commit; do not revert their
  work.

## 11. When things go wrong

- A sub-session loops, stalls or drifts from its plan: stop it, read what it did, start a fresh one with a sharper
  brief and what was learned.
- Studio crashes or a play test hangs: the session holding Studio says so; `studio-mcp-play-test-traps` and
  `studio-no-screen` have the known traps.
- A plan's description of the game turns out wrong: the sub-session reports it, you decide whether it changes the plan's
  scope; if it does, ask your human.
- A budget or Roblox limit stops an export (20,000 triangles a mesh, 20 MB an upload): the session reports it with the
  numbers; the owner accepted the existing budget exceptions, Roblox's limits are hard.
- A merge conflict in a binary file: never pick a side blindly; rebuild it from the sources as the notes say.
- Anything that needs money, a Roblox account change, deleting something outside the repo, or a publish: ask your
  human.

## 12. Hard rules (also in RULES.md)

Never publish the place. Never buy anything with real Robux. Never stage, format or check out
`src/shared/Assets.luau`; never touch `art/rig`; never `git add -A`. Never change RoleMuerto. RoleAce and RoleButler
change only by plan 13's added beats. Never re-add what `owner-rejected-changes` lists (the Deathsinger on "EAT IT!"
stays). No emojis anywhere. No ink, no `Trail` instances. Python writes `newline="\n"`. Say plainly what was not seen in
the game.

## 13. Reporting to your human

After each wave, and whenever they ask, one short message:
- a table: plan, state, what is waiting on them (a gate, a screenshot, a choice);
- what they can look at in the game now (and that the keeper has synced it);
- what was turned down or stopped, and why;
- what starts next.

## 14. Your first reply

Before starting any sub-session, send your human a short table: each sub-session, its plans, when it starts, what it
waits for, and anything you found already done, taken or blocked (README.md's State, `git log`). Then claim the wave 1
plans in README.md (State `negru: <session name>`, commit, push) and start wave 1: `p00-keeper` first, then
`p04-deaths`, `p07-wins`, `p14-university`.

## 15. Done

You are done when every plan of yours is Done or Stopped, every verdict is in the Logs, the keeper has brought the
last merged work into the place (saved, not published), `LOCKS.md` holds no lock of yours, and your human has a final
report: what changed, what to look at in the game, what was stopped and why, what is left for later.
