---
name: sound-picks
description: Library sounds for empty slots live in src/shared/SoundPicks.luau, never in Assets.luau; how they were found and measured
metadata:
  type: reference
---

Every sound slot the owner left empty in `Assets.luau` gets a Roblox library sound from `src/shared/SoundPicks.luau` (id, volume,
`start` = seconds of silence to skip). An id the owner writes into `Assets.luau` always wins, so never copy a pick over there.
Finding them: the toolbox API, `https://apis.roblox.com/toolbox-service/v1/marketplace/3?keyword=..&creatorTargetId=7462895450&creatorType=1`
(ProSoundEffects; APMOfficial is 7462718749). Length, loudness and leading silence were measured in Studio; nobody listened by ear.
Still empty on purpose: `voiceAce`, `voiceButler`, `voiceDiavolo`, `voiceMuerto` (spoken lines) and the scene beds and
`musicOperative` (songs: the owner's choice, suggestions were given 2026-12-22).
Since 2026-12-23 a pick may also name a slot Assets does not have (cough, coughHard, ticketDing): SoundPicks adds the slot itself.
