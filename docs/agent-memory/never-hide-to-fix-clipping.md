---
name: never-hide-to-fix-clipping
description: Owner's word 2026-12-23, never hide or remove hats, hair, masks, props or people to get rid of clipping; move the camera, the hand or the prop
metadata:
  type: feedback
---

On 2026-12-22 an "accessory guard" (plan 12) hid a hat, hair or mask in a close shot when it stood in front of a face or a
prop. The owner saw it: "why are assets disappearing just to ensure not clipping, that's not what I asked you to do". It was
taken out of every scene on 2026-12-23 (3071fe9c). Never bring it back.

**Why:** players dress their avatar; a scene that stars them must show them as they are.
**How to apply:** clear a shot by moving the camera (in front and level with the thing: hair and brims are then always behind
it, see role_operative.py's badge), the hand or the prop, and test it with a tall hat, long hair and a mask on. If something
must be hidden or cut down (a crowd's size too), say it to the owner in plain words before it ships.
