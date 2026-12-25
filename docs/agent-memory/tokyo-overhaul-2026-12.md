---
name: tokyo-overhaul-2026-12
description: "The Tokyo map's street-level overhaul (2026-12-25): what was wrong, the shop parade, painted shutters, pictures of rooms that glow, new cherry trees, and what each costs"
metadata:
  type: project
---

Owner, 2026-12-25: "theres a lot of issues with the tokyo map now that you and i look at it so ill need you to give it an
overhaul". A walk down every street (49 views, eye height 6.4, one every 62 studs) found, worst first: plain shutters along most
streets, one dark lobby repeated on every block, blank walls (worst under the expressway), lit windows as flat white boards,
cherry trees like balloons, lantern strings at head height, unlit east streets, bare bar alleys.

- **Street level:** `maps/shopfronts.py`. `parade()` fills a wall with uneven bays: open shops of five kinds (goods, clothes,
  books, flowers, counter), painted shutters, service doors, each with its own sign and often an awning. `lobby()` has four
  kinds (lifts, desk, flats, hotel). `blank()` dresses side walls. The viaduct's arches use the same parade.
- **Pictures:** `maps/nightlife.py` paints WindowRooms (sixteen lit rooms), ShutterArt (nine shutters) and WallArt (four murals);
  run it with `-- rooms shutters walls`. Rules as for prints: invented names, no faces, nothing about alcohol or gambling.
- **Pictures that glow:** a script cannot set `SurfaceAppearance.EmissiveMaskContent` in a running game, only Studio's Edit mode can.
  After EVERY import: the importer gives a colour-only picture a TextureID and NO SurfaceAppearance, so on each `Map_Tokyo_WindowRooms_*` part make one in Edit (ColorMap = that TextureID, EmissiveMaskContent = the white image 76083455193771, EmissiveStrength 1.5); the game sets
  the strength (matlib GLOW, SceneBuilder.dress). Without the mask the window falls back to one flat glowing colour.
- **Cherry blossom:** the tree (`props_tokyo_trees.tree_sakura`) hangs cards of a painted spray (`nightlife.blossoms`, BlossomCard.png, `-- blossoms`)
  round its twigs. The three meshes `TreeSakura_BloomPale/Mid/Deep` need this set by hand in Edit after EVERY import of Models Tokyo:
  a SurfaceAppearance with ColorMap 112377187891747 (512 by 512; the first, 352 by 352, never drew: [[stuck-texture-packs]]), AlphaMode Transparency, Color (255,226,236) / (252,190,212) / (222,136,172), and
  DoubleSided on. ModelLibrary leaves them alone when it finds one, else paints flat pink squares. Their normals point out of the whole crown
  (build_props), so it is lit as one round thing. 3,684 triangles; smooth balls read as balloons and folded kites as torn paper.
- **In the place (v833):** Maps Tokyo 55 in three parts: 74387429920182, 116475893416882, 138381874227070. Models Tokyo 28 is 137955062217355; only the
  tree was then taken from Models Tokyo 29 (74736509748670), so the other props kept their built pictures.
- **A map's version goes up only when its shapes change.** Moving trees or benches changes the scene data, not the FBX: sync scripts, no new import.
- **Cost:** triangles go to what nobody looks at. Sills and frames above 36 studs keep only the faces the street sees. A lantern
  string cost 12,000 triangles for seven small lanterns; it is 3,700 now. Every open shop has a lamp, so the share of open shops
  is also the lamp count (check_v2's lamp_budget).

Related: [[imports-by-open-cloud]], [[import-surfaces-white]].
