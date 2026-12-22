---
name: testing-without-sync
description: How to try a branch in Studio without writing to the place (a bundled .rbxm swapped in during play) and the six traps in it (crowd never Ready, server first, one require only, role scenes need a match, bundle refs, LocalScript _G)
metadata:
  type: reference
---

A git ref packed as an .rbxm in Studio's `content` folder can replace Server, Shared and Client during a play test.
- Swap the server first, then the client. Never `require` a server module from a tool call afterwards: it is loaded a second
  time and the debug remote stops answering.
- The swap cuts off Tokyo's street people while they are being built: set `ReplicatedStorage.LCrowd` `Ready` to true about
  ten seconds later, or no crowd is drawn. The real game does not do this.
- A role's scene (`cue` `shot` `RoleButler`) plays only during a match. Do not use the `briefing` command before it: its card
  stays on top. The first playing is nearly black while the set's lamps load; judge and record the second.
- A git ref is resolved in the main checkout: name a branch or a commit, not HEAD.
- A LocalScript's `_G` is not the tool's `_G`. `upload_image` takes only http addresses (serve the folder on 127.0.0.1).
Related: [[studio-mcp-play-test-traps]], [[studio-recordings-lie]], [[tokyo-crowd-2026-11]].
