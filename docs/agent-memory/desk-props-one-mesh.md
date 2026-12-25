---
name: desk-props-one-mesh
description: ExecutiveDesk has its phone, pen stand and dossier baked in; anything laid on it can pass through them unseen by the clearance check. Use WriterDesk plus separate props when a scene uses the desk top
metadata:
  type: reference
---

2026-12-25, the owner: "in the diavolo intro the note book is coliding through something on the table". The open Manual lay through the
dossier, the phone and the pen stand of `ExecutiveDesk`, which are one mesh with the desk, so `run_cinema.py --clear` never named them.

**How to apply:** a scene that puts props on a desk uses `WriterDesk` (same size, bare top at 2.7, in `clearance.py` `DESK_TOPS`) with a
`BankerLamp` and the rest as props of their own; then the check sees each of them (it caught the arm in the lamp at once).

Related: [[cutscene-pipeline]].
