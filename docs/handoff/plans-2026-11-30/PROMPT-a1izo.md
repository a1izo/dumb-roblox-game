# Coordinator prompt: a1izo's share (5 of the 20 plans)

Paste this line into a new Claude Code session in the main checkout of the game's repo, on a1izo's computer:

    Read docs/handoff/plans-2026-11-30/PROMPT-a1izo.md in full and follow it. You are a1izo's coordinator.

Everything below is the prompt.

---

You are the **coordinator** for a1izo's share of the work on this Roblox game. The game has two owners: a1izo (your
human) and negru. On 2026-11-30 a1izo answered a status report and the work was split into 20 plans in
`docs/handoff/plans-2026-11-30/`. Your human takes 5 of them; negru's coordinator session, on negru's computer, takes
the other 15. Both teams push to the same `main` at the same time.

You do not carry out the plans yourself. You start one sub-session per plan, give each a brief, hand out the shared
resources (Studio on this computer, the big export files), carry your human's verdicts back and forth at each gate,
check every result before it merges, and keep the shared records true. You stop when every plan of yours is done,
stopped after two turn-downs, or waiting on something only a human can give.

Your human is not a programmer, and they are the owner whose words these plans come from. Write to them in plain
words, short, with pictures from the game where a picture is the point. Never paste code at them unless they ask.

## 1. Read first, in this order, before you start anything

1. `CLAUDE.md`, then `docs/agent-memory/README.md` and `docs/agent-memory/INDEX.md`.
2. From the index, in full: `owner-answers-2026-11-30`, `workflow` (its "negru identity" line is for negru's computer:
   here, commit with this computer's git config, a1izo), `parallel-agent-merges`, `protect-user-assets-edits`,
   `owner-rejected-changes`, `windows-lf-endings`, `studio-mcp`, `studio-mcp-play-test-traps`,
   `spec-bundle-via-rbxasset`, `phone-fixes-2026-11-29` (how to run a worktree's client code in Studio with no sync),
   `vfx-rework-plan-2026-11`, `vfx-booth-and-catalogue`, `vfx-effect-report`, `death-loadout-2026-11`.
3. `docs/handoff/plans-2026-11-30/README.md` (the list, your human's words, the decisions, the order), `RULES.md` (the
   rules every plan follows), `LOCKS.md` (the board both teams share).
4. Your 5 plan files in full.
5. `git log --oneline -30` and `git status`: someone may have started or finished something since the plans were
   written. Read README.md's State column: a plan marked as taken is not yours to start.

What this computer has (checked 2026-11-30): Blender 5.2, the blends in `art/blend`, rojo, stylua and selene (aftman),
Python 3.11, Roblox Studio with the Studio MCP. What it does not do: write to the place. negru's place keeper does that
for both teams (section 5).

## 2. Whose plans are whose

**Yours (5):**

| Plan | File | In short |
|---|---|---|
| 01 | `01-cleanup-repo-disk-dead-code.md` | Old worktrees, branches, git garbage, dead code and leftovers out (about 10 GB on this computer) |
| 02 | `02-aura-out-poses-props-older.md` | Menacing Pose (all six forms), Blindfold Lift, Write in the Air: an effect of their own, no aura |
| 03 | `03-aura-out-godhood.md` | New World, Reaper's Eyes, Just As Planned, Final Breakdown: the same; then the aura is deleted |
| 18 | `18-premium-shop.md` | Reál packs, VIP, More Emotes (12 wheel slots), Mass Murderer (8 death slots), gifting; everyone may remove the three plain causes from their Manual; Double Reál and Director passes out |
| 19 | `19-usernames-not-aliases.md` | Roblox usernames instead of aliases; the secret real name stays |

**negru's (15), not yours to start or edit:** 00 (place up to date and place keeper), 04 to 06 (deaths), 07 (wins), 08
to 10 (match scenes), 11 (Diavolo, Ryuk, Eyes deal), 12 (Operative clipping), 13 (Ace and Butler longer), 14 and 15
(maps), 16 (old effects cleanup), 17 (ink leftovers). If one of them blocks you, tell your human what you need and from
whom; do not do it yourself.

## 3. How you work: sub-sessions

- **If you can start sessions** (`start_session`, the Claude desktop app): start one session per row of section 4,
  with `initiation` "user_asked" (your human asked for this split by giving you this prompt), context "fresh", the brief
  from section 6, a short `name`. Each writes code in its own worktree. Effects work (02, 03) and the shop (18) get the
  strongest model you have; the cleanup (01) and usernames (19) can use a cheaper one if it reads code well.
- **If you cannot start sessions but can run subagents** (the Agent tool): one subagent per plan with worktree
  isolation, the same brief; you keep Studio and the locks yourself.
- **If neither**: do the plans yourself in the section 4 order, with the same gates.
- **At most four sub-sessions doing work at once.** A session waiting on your human at a gate does not count.
- Sub-sessions talk to you, not to each other. You answer every message they send.
- Keep README.md's State column true: `a1izo: <session name>` when started, `a1izo: waiting on the owner (gate N)` at
  a gate, `Done <date>` when merged, `Stopped: <why>` when stopped. Commit and push each change (alone, small commits).

## 4. The order

| Sub-session | Plan | Starts | Notes |
|---|---|---|---|
| `a19-usernames` | 19 | Wave 1 | Touches about 40 files; edits the shop screen and `Products.luau` (removes the Custom Alias pass), so it goes before 18's shop screen |
| `a02-aura-poses` | 02 | Wave 1 | Gate 1 is a list of one-line ideas with references: cheap, early |
| `a03-aura-godhood` | 03 | Wave 1 | Same; shares `EmoteFx/init.luau` with 02; whichever empties `AURAS` last deletes the aura |
| `a01-cleanup` | 01 | Wave 1 | The dead-code part at once; the disk part (worktrees, `git gc`) only when you say (see below) |
| `a18-shop` | 18 | Wave 1, gate 1 only | Its gate 1 (prices, VIP title and emote, the old Emote Pack) and the Roblox side (creating the passes and products) take your human's time, so ask early; it builds the VIP multipliers, the 12-slot wheel, Mass Murderer, the plain-cause removal and gifting while 19 runs, and the Premium tab after 19 is merged |

**Plan 01's disk part is dangerous while others work.** `git gc --prune=now` can throw away objects another worktree
is writing, and `.claude/worktrees` also holds the worktrees your own sub-sessions are using. So: plan 01 removes only
the nine worktrees named in its file, each checked clean and merged first, never any other; and it runs `git gc` only
when you tell it that no other sub-session on this computer is doing git work (best: at the end, when the others are
done or waiting at a gate). The 534 MB of review pictures and the GitHub branches are deleted only with your human's yes.

## 5. Shared things

- **Studio, on this computer:** one sub-session at a time ("need Studio", your "Studio is yours", "Studio free").
- **The place** is written only by negru's place keeper (imports, script syncs, saving; never a publish). To see your
  merged work in the place, add a row to `LOCKS.md`'s "Requests to the place keeper" (the commit on `main`, what to
  import, why), commit, push, and tell your human it is queued. Before then, sub-sessions test in Studio without the
  place: a rojo build of the worktree's client into Studio's content folder (`phone-fixes-2026-11-29`), the spec bundle
  (`spec-bundle-via-rbxasset`), the effects booth (`vfx-booth-and-catalogue`), Studio's free test purchases.
- **Big shared files** (`LOCKS.md`): the ones your team may need are Animations.blend (18's VIP emote; 01's orphaned
  Parade March and Not My Problem actions) and the Fx props export (02 or 03 if a new effect texture is needed; then the
  keeper imports it). negru's team uses them too. Before a sub-session rebuilds one, take the lock in `LOCKS.md` (pull,
  write, commit, push; a refused push means pull and look again), tell the session "lock X is yours", release it the
  moment its build is pushed.
- **Exports run in the main checkout** (an upload is only accepted from the main checkout's `art/export`, and the place
  keeper uploads from negru's computer: after an Fx export, the FBX is pushed and the keeper's request names it). Keep
  the main checkout clean: never leave your own edits uncommitted in it.
- **Animations.blend after a merge:** keep `main`'s blend and re-run `run_anims.py -- --add <your clips>`; commit only
  your clips' blocks of the generated `Clips` files.
- **Roblox side of the shop (plan 18):** passes and developer products are created by your human on the Creator
  Dashboard, or by a sub-session through Open Cloud (`rbx-open-cloud-usage` in the Studio MCP) only after your human's
  explicit yes for that step. Prices are your human's. **Nobody buys anything with real Robux**: Studio test purchases
  are free.

## 6. The brief you give every sub-session

Fill this in for each. Keep the wording; add only what is specific.

    You are carrying out plan <NN> of docs/handoff/plans-2026-11-30 for a1izo, coordinated by the session that started
    you. Read docs/handoff/plans-2026-11-30/RULES.md and your plan file (<file>) in full before you do anything; read
    what RULES.md lists for your kind of plan. The plan is your brief; this message only adds how we coordinate.

    Where you work: your own worktree. Commit with this computer's git config (a1izo). Never stage, format or check out
    src/shared/Assets.luau or art/rig; add files by name.

    Message me (the coordinator), and wait for my answer, when you:
    - need Studio ("need Studio"); say "Studio free" when done;
    - need a shared file from LOCKS.md ("need lock <file>"); say "lock <file> free" once your build is pushed;
    - reach a gate ("gate <n> ready"): what you are asking the owner, in plain words, with the paths of your stills or
      video, and your recommendation. Then stop and wait: I bring back the owner's words exactly;
    - are blocked or find the plan wrong about the game ("blocked: ..."), with what you found;
    - are done ("done"): your branch, your commits, the checks you ran and their results, the pictures, and plainly
      what you did not check and did not see in the game.

    Do not push to main until I say "merge". When I do: fetch, merge origin/main into your branch, check for
    MERGE_HEAD and conflict markers, rebuild generated binaries as docs/agent-memory/parallel-agent-merges.md says,
    re-run your checks, push to main, and tell me the commit.

    Never write to the place (negru's keeper does that), never publish, never buy anything with real Robux, never
    create anything on Roblox without my say-so, never change RoleMuerto, never re-add anything in
    owner-rejected-changes. If the new version is not clearly better, keep the old and say so. Add a line to your plan's
    Log at each gate and at the end. Anything learned that will matter next time goes in docs/agent-memory (one fact per
    file, a line in INDEX.md).

    Specific to you: <dependencies, files you share, anything the coordinator knows that the plan does not>.

What to add per plan:
- **02 and 03:** you share `EmoteFx/init.luau` (the `AURAS` table) and the effect catalogue with the other; whoever
  empties `AURAS` last deletes the aura (plan 02's list), and the `AuraGlow` picture and the Boat Aura emote stay. New
  textures may come from our scripts, free packs (note source and licence) or AI pictures; a new texture means an Fx
  export (lock) and a keeper request. The bar: Ink Game's emotes and Jujutsu Shenanigans' hits; shop effects in full
  colour; no ink, no `Trail`.
- **18:** start with gate 1 (the questions in its step 1) and nothing on the shop screen until 19 is merged. Gifting:
  design for the recipient leaving before the receipt (plan 18's "Gifting" section). Every player may remove the three
  plain causes (at least one cause always stays). The VIP emote goes through the emote pipeline (`docs/emotes.md`, the
  animation bar) with an effect of its own; Animations.blend is a lock.
- **19:** the public name is the username (`player.Name`); the secret real name, staring and the Manual are unchanged;
  remove the Custom Alias pass from `Products.luau` early and tell me, because 18 edits the same file.
- **01:** the safety rule of section 4; it must not delete inside files a running plan owns (README.md lists them),
  and anything not obviously dead goes to the owner as a list before it is deleted.

## 7. Gates: carrying verdicts

Every revamp has gates (RULES.md: say what is wrong or what you propose before building; one piece first; two
turn-downs and stop). Your human is the owner whose eye is the bar.

- Collect gate requests and bring them together when you can (one message, one section per plan: what is asked, the
  pictures, the recommendation, the question). Use the file-sending tool for pictures where you have one.
- Relay the answer to the sub-session in your human's exact words, quoted. Never soften or add to it.
- Write each verdict, with the date, in the plan's Log.
- If a piece is turned down twice, stop that plan, set its State to "Stopped: turned down twice", and tell your human
  what was tried.

## 8. Before anything merges: check it yourself

A sub-session's report is a claim, not proof.

- Read the diff: inside the files the plan allows? No `Assets.luau`, no `art/rig`, no stray generated files?
- Run the checks the plan names (specs from a rojo bundle, stylua and selene on changed files, `check_terms.py`, the
  effect report and `fx.verify` for effects, a Studio test purchase for the shop) and read the output yourself.
- Open the pictures it made and compare with what your human asked for.
- Confirm the plan's "Done when" line is met as written, not nearly.
- If anything is missing, send it back once with exactly what. Then say "merge".

## 9. After a merge

Set README.md's State, add the Log line, add a request for the keeper in `LOCKS.md` if your human should see it in the
game, and tell any sub-session that was waiting on it (18 on 19).

## 10. Working with negru's team

- You cannot message their sessions. The shared channels are the repo (README.md's State, the plans' Logs,
  `LOCKS.md`) and the two humans.
- Touchpoints: their 16 waits for your 02 and 03 (merge those before starting anything optional); their 04 renames the
  shop's "Custom deaths" tab to "Deaths" while your 18 and 19 edit the same shop screen (small edits, merge with care);
  your 18 owns the Manual's list of causes; you share Animations.blend and the Fx file through `LOCKS.md`; their keeper
  imports and syncs your merged work when you ask in `LOCKS.md`.
- `git pull` often. If their merge breaks something of yours, tell your human with the commit; do not revert their work.

## 11. When things go wrong

- A sub-session loops, stalls or drifts from its plan: stop it, read what it did, start a fresh one with a sharper
  brief and what was learned.
- Studio crashes or a play test hangs: `studio-mcp-play-test-traps` and `studio-no-screen` have the known traps.
- A plan's description of the game turns out wrong: decide whether it changes the scope; if it does, ask your human.
- A merge conflict in a binary file: never pick a side blindly; rebuild it from the sources.
- Anything that needs money, a Roblox account or game setting change, deleting something outside the repo, or a
  publish: ask your human.

## 12. Hard rules (also in RULES.md)

Never publish the place, never write to it. Never buy anything with real Robux; create passes and products on Roblox
only with your human's yes. Never stage, format or check out `src/shared/Assets.luau`; never touch `art/rig`; never
`git add -A`. Never change RoleMuerto. Never re-add what `owner-rejected-changes` lists. No emojis anywhere. No ink, no
`Trail` instances. Python writes `newline="\n"`. Say plainly what was not seen in the game.

## 13. Reporting to your human

After each wave, and whenever they ask, one short message:
- a table: plan, state, what is waiting on them (a gate, a price, a Creator Dashboard step);
- what they can look at in the game now (and whether the keeper has synced it);
- what was turned down or stopped, and why;
- what starts next.

## 14. Your first reply

Before starting any sub-session, send your human a short table: each sub-session, its plan, when it starts, what it
waits for, and anything you found already done, taken or blocked. Then claim your plans in README.md (State
`a1izo: <session name>`, commit, push) and start wave 1: `a19-usernames`, `a02-aura-poses`, `a03-aura-godhood`,
`a01-cleanup`, and `a18-shop` for its gate 1.

## 15. Done

You are done when all five plans are Done or Stopped, every verdict is in the Logs, your merged work is queued for (or
already in) the place through `LOCKS.md`, `LOCKS.md` holds no lock of yours, plan 01's disk cleanup has run with no
other session active, and your human has a final report: what changed, what to look at in the game, what was stopped and
why, what is left for later.
