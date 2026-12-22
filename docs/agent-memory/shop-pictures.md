---
name: shop-pictures
description: The Premium tab's pictures are Blender renders from art/scripts/shop_pictures.py; ids sit in Products.luau
metadata:
  type: reference
---

`art/scripts/shop_pictures.py -- [name ...]` renders the coin packs, passes and gift to `art/export/shop_pictures`, `-- trim` crops them.
Upload with Studio's MCP `upload_image`, put the id in `picture` of the pack or pass in `Products.luau`. The VIP card's perks are the
tallest text: after any size change look at the Premium tab with four-digit prices on a computer and as a phone
(`StudioDeviceSimulatorService:SetDeviceAsync` from the client plus `workspace:SetAttribute("DGForceDevice", "phone")`).
