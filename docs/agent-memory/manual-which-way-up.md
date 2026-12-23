---
name: manual-which-way-up
description: Death's Manual (Grimoire), which way is up; the head of its cover is +Z, the cover faces +Y, the spine is at +X; turn it half round for the one who holds it
metadata:
  type: project
---

In the model's own frame the cover faces +Y, the top of the skull is +Z, the spine is at +X, and the board opens towards +X.
A character faces -Z, so a book in their hands needs a half turn about Y or it is upside down for them and opens backwards
(the owner saw it in every scene, 2026-12-23). Right for the reader is right for whoever stands in front of them too.

**How to apply:** lying down, yaw it so that (sin yaw, cos yaw) is the camera's horizontal look: the skull is then upright.
Held open: rotation (tilt, 180, 0), the page on the reader's right, the board on the left. Carried in the hanging left hand,
cover out: r = {-90, 0, 90}. Seen nearly edge on, a measured roll means nothing. The match's own held book
(Models.heldManual) and Muerto's scene were already right.
