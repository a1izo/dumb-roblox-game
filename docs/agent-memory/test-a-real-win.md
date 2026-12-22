---
name: test-a-real-win
description: How to see a win cutscene through a real win in a test match, and why the plain Outro plays instead
metadata:
  type: reference
---

The win cutscene on everyone's screen belongs to the side's lead (Ace for the Bureau). To see one for real: force yourself
Ace, start the match, equip it with `ShopRequest:FireServer({action="equip",itemId=...})`, then the debug `win` command.

- If the Ace has changed (a false arrest kills the Ace and picks another), the plain Outro plays.
- A preview (`WinCinema.preview`) does nothing while you are dead: `revive` first.
- After `endMatch`, wait for the lobby before `startMatch`.
