---
name: recorder-and-suit-in-tests
description: Studio's recorder stops at 30 s, and the match suit takes off everything worn below the head
metadata:
  type: project
---

Two facts for testing cutscenes (2026-12-22): `video_capture` ends by itself at 30 s, so record long scenes in parts. In a
match the suit (Suit.luau) removes body accessories, so wings, scarves and swords never reach a scene: test with hats,
hair and face pieces only.
