"""Map materials: tiling textured materials (colour, normal and roughness maps from scanlib) and
flat materials that the game colours at runtime (glass, neon, screens, the far city).

Textured materials keep their texture after import (a SurfaceAppearance or TextureID on the
MeshPart). Flat materials are listed in src/shared/SceneMaterials.luau with the Roblox colour,
material, transparency and reflectance the game gives them. Textured ones get a fallback there
too (a Roblox material and the texture's average colour), which the game uses when an imported
texture fails to load.
"""

import os

import bpy
import numpy as np

import common
from maps import scanlib

TEX_DIR = os.path.join(common.EXPORT, "textures", "maps")

# name -> (Roblox material, sRGB colour, transparency, reflectance)
FLAT = {
    "PaintSteel": ("Metal", (74, 88, 98), 0, 0),  # the blue-grey enamel of staff lockers (the cutscene sets)
    # Painted service pipes (kit.pipe_run): flat, no texture. The Steel scan tiled over a thin pipe read as lumpy white-grey
    # marble up close in Roblox (2026-11-26), and a flat colour costs no megapixels.
    "PipeSteel": ("Metal", (128, 132, 140), 0, 0.08),
    # Small things set on top of other things (graphics plan phase 12, step 4): cartons, manila folders, mugs and coffee,
    # coats, books. Flat colours, so they cost no megapixels.
    "Cardboard": ("SmoothPlastic", (168, 130, 88), 0, 0),
    "CardboardDark": ("SmoothPlastic", (134, 100, 66), 0, 0),
    "Manila": ("SmoothPlastic", (208, 184, 126), 0, 0),
    "MugWhite": ("SmoothPlastic", (222, 220, 212), 0, 0.05),
    "MugBlue": ("SmoothPlastic", (52, 86, 128), 0, 0.05),
    "Coffee": ("SmoothPlastic", (38, 24, 16), 0, 0.1),
    "CoatTan": ("SmoothPlastic", (150, 124, 90), 0, 0),
    "CoatNavy": ("SmoothPlastic", (36, 42, 62), 0, 0),
    "CoatGrey": ("SmoothPlastic", (88, 90, 96), 0, 0),
    "BagBrown": ("SmoothPlastic", (84, 54, 36), 0, 0.02),  # the campus satchel: leather colour without the Leather texture (megapixels)
    "CoatWhite": ("SmoothPlastic", (216, 216, 208), 0, 0),
    "BookRed": ("SmoothPlastic", (122, 40, 36), 0, 0),
    "BookGreen": ("SmoothPlastic", (48, 84, 62), 0, 0),
    "BookBlue": ("SmoothPlastic", (40, 58, 104), 0, 0),
    "BookTan": ("SmoothPlastic", (170, 148, 106), 0, 0),
    # Tokyo's metro line colours, painted: the band round the station hall and the route map's lines.
    "LinePurple": ("SmoothPlastic", (98, 64, 150), 0, 0.05),
    "LineGreen": ("SmoothPlastic", (54, 140, 84), 0, 0.05),
    "LineOrange": ("SmoothPlastic", (214, 120, 44), 0, 0.05),
    # The Muerto's flat (the cutscene sets): the desk's glossy red top, its monitor's pale glow, and the frosted
    # panels down the walls lit pink from behind (too dim to bloom).
    "LacquerRed": ("SmoothPlastic", (150, 14, 26), 0, 0.14),
    "MonitorPale": ("Neon", (170, 190, 210), 0, 0),
    "FrostPink": ("Neon", (110, 46, 95), 0, 0),  # (set by eye in a play test: darker read maroon, redder crimson)
    "Glass": ("Glass", (150, 180, 210), 0.6, 0.2),
    "GlassDark": ("Glass", (40, 52, 66), 0.35, 0.25),
    "Water": ("Glass", (40, 90, 120), 0.35, 0.3),
    "Puddle": ("Glass", (16, 16, 22), 0.15, 0.35),
    "Screen": ("SmoothPlastic", (14, 16, 22), 0, 0.1),
    # A ceiling panel switched off: pale plastic that takes the room's light (a glowing look there lit nothing).
    "DiffuserOff": ("SmoothPlastic", (150, 154, 160), 0, 0.05),
    # The golf green's sand (cutscene sets)
    # (and the wood round it: leaves by how much sky they see. ModelLibrary.FLAT paints the prop pieces that wear these)
    "LeafDeep": ("SmoothPlastic", (38, 62, 30), 0, 0),
    "LeafMid": ("SmoothPlastic", (64, 90, 44), 0, 0),
    "LeafSun": ("SmoothPlastic", (98, 122, 60), 0, 0),
    "PineDeep": ("SmoothPlastic", (30, 54, 40), 0, 0),
    "PineMid": ("SmoothPlastic", (54, 84, 54), 0, 0),
    "BunkerSand": ("Sand", (214, 194, 148), 0, 0),
    "Foliage": ("Grass", (44, 74, 40), 0, 0),
    "NeonWarm": ("Neon", (255, 214, 160), 0, 0),
    "NeonCool": ("Neon", (200, 225, 255), 0, 0),
    # A fluorescent fitting's diffuser: it reads as lit without blooming (see kit.tube_light).
    "TubeDiffuser": ("Neon", (150, 158, 170), 0, 0),
    # Frosted ceiling panels in rooms people walk into: lit, but too dim to bloom.
    "PanelWarm": ("Neon", (156, 138, 112), 0, 0),
    "PanelCool": ("Neon", (130, 140, 156), 0, 0),
    "NeonRed": ("Neon", (255, 40, 60), 0, 0),
    "NeonPink": ("Neon", (255, 80, 200), 0, 0),
    "NeonCyan": ("Neon", (60, 230, 255), 0, 0),
    "NeonGreen": ("Neon", (100, 255, 140), 0, 0),
    "NeonYellow": ("Neon", (255, 220, 70), 0, 0),
    "NeonBlue": ("Neon", (80, 150, 255), 0, 0),
    "NeonOrange": ("Neon", (255, 130, 50), 0, 0),
    # Windows seen from the street: opaque, so nothing behind them ever shows (the low floors have
    # rooms behind clear glass instead, see buildings.window).
    "WindowLit": ("Neon", (178, 132, 80), 0, 0),
    "WindowCool": ("Neon", (92, 114, 150), 0, 0),
    "WindowDark": ("Glass", (22, 26, 34), 0, 0.35),
    "WindowGlass": ("Glass", (70, 80, 96), 0.55, 0.3),
    # Agency HQ: the tower's floor-to-ceiling glass (clear enough to see the city far below), frosted
    # office glass and the interrogation room's one-way mirror (dark, reflective).
    # Not Roblox's Glass: its own surface pattern smeared every lamp's reflection on the Bureau's big panes into
    # a cloudy blotch (seen in the game, 2026-10-12); plain and see-through, the lamps reflect as points.
    "CurtainGlass": ("SmoothPlastic", (70, 82, 100), 0.72, 0.12),
    # Contact darkness (contact.py): flat layers of near black, one of them 10% dark, stacked under furniture and along
    # the feet of walls so their edges step soft. Only the top face of each is drawn.
    "ContactDark": ("SmoothPlastic", (0, 0, 0), 0.9, 0),
    "GlassFrosted": ("Glass", (196, 204, 212), 0.2, 0.05),
    # (0.6 reflective, the mirror showed the lit room as one beige board, 2026-12-25)
    "MirrorGlass": ("SmoothPlastic", (8, 10, 14), 0.25, 0.06),
    # The city seen from high up (Agency HQ's windows): flat, cheap, dark.
    "CityFacade": ("SmoothPlastic", (40, 42, 52), 0, 0),
    "CityFacadeWarm": ("SmoothPlastic", (54, 48, 46), 0, 0),
    "CityGround": ("SmoothPlastic", (24, 24, 28), 0, 0),
    "CityRoad": ("SmoothPlastic", (15, 15, 19), 0, 0),
    "CityRoof": ("SmoothPlastic", (31, 32, 38), 0, 0),
    # The shallow rooms behind the low windows and in shop windows: a lit room's walls glow
    # softly (nothing lights them at night), a dark room is just dark.
    "RoomLitBack": ("Neon", (150, 118, 84), 0, 0),
    "RoomLitSide": ("Neon", (108, 84, 60), 0, 0),
    "RoomLitCeiling": ("Neon", (186, 156, 118), 0, 0),
    "RoomCoolBack": ("Neon", (86, 102, 132), 0, 0),
    "RoomCoolSide": ("Neon", (62, 74, 98), 0, 0),
    "RoomCoolCeiling": ("Neon", (120, 138, 170), 0, 0),
    "RoomDark": ("SmoothPlastic", (18, 18, 22), 0, 0),
    "CoreDark": ("SmoothPlastic", (14, 15, 18), 0, 0),
    # The Grey Realm (the lobby): the glowing cracks at the rift's rim, and the dark depths of the
    # rift and the rocks' clefts.
    "RiftGlow": ("Neon", (150, 176, 214), 0, 0),
    "Abyss": ("SmoothPlastic", (10, 10, 12), 0, 0),
    # The Grey Realm's second pass: the cold glow of the blade relics, the cloud walls on the horizon, and
    # the city below the rift seen dim and pale (a few faint warm windows, no neon).
    "RelicGlow": ("Neon", (176, 196, 224), 0, 0),
    "CloudBank": ("SmoothPlastic", (126, 130, 138), 0, 0),
    # The underside of the cloud the realm floats on (seen only from under it, on a dive): dark storm cloud,
    # its hanging lobes a little paler where the city's glow catches them.
    "CloudUnder": ("SmoothPlastic", (50, 52, 62), 0, 0),
    "CloudUnderPale": ("SmoothPlastic", (72, 74, 86), 0, 0),
    "DimWindow": ("Neon", (112, 128, 156), 0, 0),
    "DimWarm": ("Neon", (150, 124, 94), 0, 0),
    "DimLamp": ("Neon", (92, 102, 124), 0, 0),
    "DimBand": ("Neon", (106, 120, 146), 0, 0),
    "DimBandWarm": ("Neon", (136, 112, 84), 0, 0),
    # The city under the rift (2026-11-16): its streets' sodium glow, and the lamps at its crossings.
    "CitySodium": ("Neon", (112, 70, 34), 0, 0),
    "CityLamp": ("Neon", (255, 176, 96), 0, 0),
    # The scene deaths' sets (maps/venues/scenes): grass blades, painted signs, cars, blood, the board's screen.
    # The cherry blossom of Tokyo's trees (props_tokyo_trees), by how much light reaches it.
    "BloomPale": ("SmoothPlastic", (255, 214, 226), 0, 0),
    "BloomMid": ("SmoothPlastic", (248, 176, 200), 0, 0),
    "BloomDeep": ("SmoothPlastic", (214, 122, 158), 0, 0),
    "GrassBlade": ("SmoothPlastic", (98, 106, 66), 0, 0),
    "GrassBladeDry": ("SmoothPlastic", (146, 136, 92), 0, 0),
    "VinylGreen": ("SmoothPlastic", (58, 98, 84), 0, 0.05),  # the clinic's padded bench (the cutscene sets)
    "PaintTeal": ("SmoothPlastic", (34, 132, 140), 0, 0.05),
    "PaintWhite": ("SmoothPlastic", (196, 196, 188), 0, 0.05),
    "CarBlue": ("SmoothPlastic", (30, 70, 160), 0, 0.22),
    "CarGrey": ("SmoothPlastic", (112, 114, 120), 0, 0.18),
    "CarRed": ("SmoothPlastic", (120, 22, 28), 0, 0.2),
    "Tyre": ("SmoothPlastic", (20, 20, 22), 0, 0),
    "Chrome": ("Metal", (168, 170, 176), 0, 0.3),
    "TailLamp": ("Neon", (120, 14, 18), 0, 0),
    "HeadLamp": ("SmoothPlastic", (210, 214, 210), 0, 0.3),
    "BloodDry": ("SmoothPlastic", (86, 8, 10), 0, 0.2),
    "Engrave": ("SmoothPlastic", (98, 92, 86), 0, 0),
    # the colossal clock's dial (Their time ran out, 2026-11-15): smooth cream enamel with a little sheen, the chapter
    # ring a shade deeper (the marble's tiles ran round the dial in rings of bricks)
    "DialEnamel": ("SmoothPlastic", (226, 218, 198), 0, 0.06),
    # the clock tower's dial: milk glass lit from behind, under the point where neon blooms
    "WallHall": ("Fabric", (74, 88, 72), 0, 0),  # an old green paper, and its stripe (the hall of the cutscene sets)
    "WallHallStripe": ("Fabric", (60, 72, 59), 0, 0),
    "WindowMoon": ("Neon", (92, 112, 158), 0, 0),
    "DialGlow": ("Neon", (166, 150, 120), 0, 0),
    "DialEnamelDeep": ("SmoothPlastic", (208, 198, 174), 0, 0.06),
    "HazardYellow": ("SmoothPlastic", (226, 180, 30), 0, 0.05),
    "HazardBlack": ("SmoothPlastic", (22, 22, 24), 0, 0.05),
    "BoardScreen": ("SmoothPlastic", (14, 16, 20), 0, 0.12),
    # The Grey Realm's garden (props_garden.py, 2026-11-10): everything grey but the flowers' white petals; still
    # water, and water falling over a stone step. ModelLibrary.FLAT paints the prop pieces that wear these.
    "PetalWhite": ("SmoothPlastic", (236, 236, 230), 0, 0),
    "LeafGrey": ("SmoothPlastic", (66, 68, 66), 0, 0),
    "PondWater": ("Glass", (30, 32, 38), 0.15, 0.35),
    "WaterFall": ("Glass", (196, 200, 206), 0.35, 0.1),
    # Massing: plain blocks at true height, for reviewing a layout before its buildings are made.
    "MassLight": ("SmoothPlastic", (208, 204, 196), 0, 0),
    "MassMid": ("SmoothPlastic", (168, 166, 162), 0, 0),
    "MassWarm": ("SmoothPlastic", (214, 190, 156), 0, 0),
    "MassGlass": ("SmoothPlastic", (128, 146, 166), 0, 0),
    "MassBand": ("SmoothPlastic", (92, 92, 96), 0, 0),
    "MassEnter": ("Neon", (255, 196, 110), 0, 0),
    "MassClosed": ("SmoothPlastic", (64, 64, 70), 0, 0),
}


# Printed sheets (maps/prints.py): one picture a map shows a poster at a time, never as a repeat.
SHEETS = {"PrintsTokyo": "PrintsTokyo.png", "PrintsCampus": "PrintsCampus.png", "PrintsAgency": "PrintsAgency.png",
          "GrimeWall": "GrimeWall.png", "PrintsAgencyNotes": "PrintsAgencyNotes.png",
          "ScratchNames": "ScratchNames.png", "WearOffice": "WearOffice.png",
          # Tokyo's lit rooms, painted shutters and murals (maps/nightlife.py)
          "WindowRooms": "WindowRooms.jpg", "ShutterArt": "ShutterArt.jpg", "WallArt": "WallArt.jpg",
          # HQ's desk screens and wall boards (maps/nightlife.py)
          "ScreenArt": "ScreenArt.jpg", "BoardArt": "BoardArt.jpg",
          # the campus's charts, notices and signboards
          "CampusArt": "CampusArt.jpg"}
# Sheets with a normal map of their own beside them (<name>_normal.jpg).
SHEET_NORMALS = {"ShutterArt"}
# Pictures that give off their own light. The mask that makes them glow is set on the import in Studio (scripts may not:
# docs/agent-memory/tokyo-overhaul-2026-12.md); the game sets how strongly, and shows the flat look here where it is
# missing, so a window is never black.
GLOW = {"WindowRooms": (1.5, (150, 112, 72)), "ScreenArt": (1.6, (70, 104, 130))}

# Sheets whose alpha channel is their shape (maps/grime.py): the game shows them with the surface's
# AlphaMode set to Transparency, and not at all where it cannot (SceneBuilder.dress).
ALPHA = {"GrimeWall", "ScratchNames", "WearOffice"}  # (ScratchNames: maps/scratches.py, WearOffice: maps/wear.py)

# Textured material name fragment -> the Roblox material closest to it (first match wins).
FALLBACK_KIND = [
    ("Prints", "SmoothPlastic"),
    ("WindowRooms", "SmoothPlastic"),
    ("ScreenArt", "SmoothPlastic"),
    ("BoardArt", "SmoothPlastic"),
    ("CampusArt", "SmoothPlastic"),
    ("ShutterArt", "Metal"),
    ("WallArt", "Concrete"),
    ("Grime", "SmoothPlastic"),
    ("Wear", "SmoothPlastic"),
    ("MetalFloor", "DiamondPlate"),
    ("Metal", "Metal"),
    ("Steel", "Metal"),
    ("Brass", "Metal"),
    ("Gold", "Metal"),
    ("ChainLink", "Metal"),
    ("Fabric", "Fabric"),
    ("Tarp", "Fabric"),
    ("RedString", "Fabric"),
    ("Leather", "Leather"),
    ("Bark", "Wood"),
    ("Bamboo", "Wood"),
    ("AshCracked", "Salt"),
    ("Crust", "Salt"),
    ("Basalt", "Basalt"),
    ("RealmShard", "Rock"),
    ("Ash", "Sand"),
    ("RockGrey", "Rock"),
    ("Parquet", "WoodPlanks"),
    ("Damask", "Fabric"),
    ("Rug", "Fabric"),
    ("Timber", "WoodPlanks"),
    ("Snow", "Snow"),
    ("Ice", "Ice"),
    ("Shutter", "CorrodedMetal"),
    ("Marble", "Marble"),
    ("Wood", "WoodPlanks"),
    ("Carpet", "Fabric"),
    ("Wallpaper", "Fabric"),
    ("Tile", "Slate"),
    ("Concrete", "Concrete"),
    ("Plaster", "Plaster"),
    ("Ceiling", "Plaster"),
    ("Brick", "Brick"),
    ("Stone", "Cobblestone"),
    ("Asphalt", "Asphalt"),
    ("Pavers", "Pavement"),
    ("Grass", "Grass"),
    ("Hedge", "LeafyGrass"),
    ("Slate", "Slate"),
    ("Dirt", "Ground"),
]


def fallback_look(name):
    """(Roblox material, sRGB colour) for a textured material whose texture did not load: the
    closest Roblox material and the average colour of its colour map."""
    kind = next((k for key, k in FALLBACK_KIND if key in name), "SmoothPlastic")
    path = os.path.join(TEX_DIR, f"{SHARED.get(name, name)}_color.jpg")
    if name in SHEETS:
        path = os.path.join(common.TEXTURES, SHEETS[name])
    rgb = (128, 128, 128)
    if os.path.exists(path):
        img = bpy.data.images.load(path, check_existing=True)
        px = np.array(img.pixels[:], dtype=np.float32).reshape(-1, img.channels)[:, :3]
        mean = px.mean(axis=0)
        rgb = tuple(int(round(float(c) * 255)) for c in mean)
    return kind, rgb


def tile_size(name):
    """Studs covered by one repeat of a textured material (1 for flat materials)."""
    if name in scanlib.LIBRARY:
        return scanlib.LIBRARY[name][1]
    if name in SHEETS:
        return 1.0
    return 4.0


def is_flat(name):
    return name in FLAT


def _save(name, array, non_color, quality=90):
    """Saves a map as JPEG (much smaller than PNG for noisy textures, which keeps the FBX light)."""
    h, w = array.shape[:2]
    img = bpy.data.images.get(name) or bpy.data.images.new(name, w, h, alpha=False)
    if non_color:
        img.colorspace_settings.name = "Non-Color"
    if array.ndim == 2:
        array = np.stack([array, array, array], axis=-1)
    rgba = np.concatenate([array, np.ones((h, w, 1))], axis=-1).astype(np.float32)
    img.pixels.foreach_set(rgba.ravel())
    path = os.path.join(TEX_DIR, name + ".jpg")
    img.filepath_raw = path
    img.file_format = "JPEG"
    img.save(filepath=path, quality=quality)
    img.filepath = path
    return img


KINDS = ("color", "normal", "rough", "metal")
# Surfaces that wear another's colour and roughness maps (one upload for both) and have a normal map of
# their own: a wall with real relief (maps/relief.py), whose normal map is made for its facets.
SHARED = {"StoneRelief": "Stone"}


def make_textures(names=None, force=False):
    """Makes the textures (skipping ones already on disk unless force) and returns
    {material: {"color": image, "normal": image, "rough": image[, "metal": image]}}. Each map comes
    from scanlib at the size the look rulebook gives it."""
    os.makedirs(TEX_DIR, exist_ok=True)
    out = {}
    for name, (generator, _) in scanlib.LIBRARY.items():
        if names and name not in names:
            continue
        base = SHARED.get(name)
        paths = {kind: os.path.join(TEX_DIR, f"{base if base and kind != 'normal' else name}_{kind}.jpg")
                 for kind in KINDS}
        if not force and all(os.path.exists(paths[kind]) for kind in ("color", "normal", "rough")):
            images = {}
            for kind, path in paths.items():
                if not os.path.exists(path):
                    continue
                img = bpy.data.images.load(path, check_existing=True)
                if kind != "color":
                    img.colorspace_settings.name = "Non-Color"
                images[kind] = img
            out[name] = images
            continue
        maps = generator(scale=2 if name in scanlib.SHARPER else 1)
        if base:
            # (The base surface was made first in this loop, or is on disk.)
            out[name] = {"normal": _save(f"{name}_normal", maps["normal"], True, quality=90)}
            for kind in ("color", "rough"):
                img = bpy.data.images.load(paths[kind], check_existing=True)
                if kind != "color":
                    img.colorspace_settings.name = "Non-Color"
                out[name][kind] = img
            print("[maps] texture", name, "(colour and roughness of " + base + ")")
            continue
        # (The worked surfaces name their own JPEG quality: see worked.QUALITY.)
        fine = name in scanlib.worked.SURFACES
        color_q, rest_q = scanlib.worked.QUALITY.get(name, scanlib.worked.SMOOTH) if fine else (90, 90)
        out[name] = {
            "color": _save(f"{name}_color", maps["color"], False, quality=color_q),
            "normal": _save(f"{name}_normal", maps["normal"], True, quality=rest_q),
            "rough": _save(f"{name}_rough", maps["rough"], True, quality=min(rest_q, 88)),
        }
        if "metal" in maps and float(maps["metal"].max()) > 0.05:
            out[name]["metal"] = _save(f"{name}_metal", maps["metal"], True, quality=88)
        elif os.path.exists(paths["metal"]):
            os.remove(paths["metal"])
        print("[maps] texture", name)
    return out


def material(name, images=None):
    """The Blender material for a map material (textured or flat)."""
    mat = bpy.data.materials.get("M_" + name)
    if mat:
        return mat
    mat = bpy.data.materials.new("M_" + name)
    mat.use_nodes = True
    mat.use_backface_culling = True  # Roblox draws only the front of mesh faces
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    if name in FLAT:
        kind, rgb, alpha, _ = FLAT[name]
        color = common.srgb(*rgb)
        bsdf.inputs["Base Color"].default_value = (*color, 1)
        bsdf.inputs["Roughness"].default_value = 0.3 if kind in ("Metal", "Glass") else 0.6
        bsdf.inputs["Metallic"].default_value = 0.9 if kind == "Metal" else 0.0
        if kind == "Neon":
            bsdf.inputs["Emission Color"].default_value = (*color, 1)
            bsdf.inputs["Emission Strength"].default_value = 3.0
        if alpha > 0:
            bsdf.inputs["Alpha"].default_value = 1 - alpha
        if name.startswith("Bloom"):
            # (for looking at here: the game wears nightlife.blossoms' picture tinted, SurfaceAppearance.Color)
            card = nodes.new("ShaderNodeTexImage")
            card.image = bpy.data.images.load(os.path.join(common.TEXTURES, "BlossomCard.png"), check_existing=True)
            tint = nodes.new("ShaderNodeVectorMath")
            tint.operation = "MULTIPLY"
            tint.inputs[1].default_value = color
            links.new(card.outputs["Color"], tint.inputs[0])
            links.new(tint.outputs["Vector"], bsdf.inputs["Base Color"])
            links.new(card.outputs["Alpha"], bsdf.inputs["Alpha"])
            mat.use_backface_culling = False
        mat.diffuse_color = (*color, 1)
        return mat
    if name in SHEETS:
        sheet = nodes.new("ShaderNodeTexImage")
        sheet.image = bpy.data.images.load(os.path.join(common.TEXTURES, SHEETS[name]), check_existing=True)
        links.new(sheet.outputs["Color"], bsdf.inputs["Base Color"])
        if name in ALPHA:
            links.new(sheet.outputs["Alpha"], bsdf.inputs["Alpha"])
            # (flat maps: see grime.py for why the importer needs them)
            normal = nodes.new("ShaderNodeTexImage")
            normal.image = bpy.data.images.load(os.path.join(common.TEXTURES, name + "_normal.png"), check_existing=True)
            normal.image.colorspace_settings.name = "Non-Color"
            nmap = nodes.new("ShaderNodeNormalMap")
            links.new(normal.outputs["Color"], nmap.inputs["Color"])
            links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
            rough = nodes.new("ShaderNodeTexImage")
            rough.image = bpy.data.images.load(os.path.join(common.TEXTURES, name + "_rough.png"), check_existing=True)
            rough.image.colorspace_settings.name = "Non-Color"
            links.new(rough.outputs["Color"], bsdf.inputs["Roughness"])
        else:
            bsdf.inputs["Roughness"].default_value = 0.75
            if name in SHEET_NORMALS:
                normal = nodes.new("ShaderNodeTexImage")
                normal.image = bpy.data.images.load(os.path.join(common.TEXTURES, name + "_normal.jpg"), check_existing=True)
                normal.image.colorspace_settings.name = "Non-Color"
                nmap = nodes.new("ShaderNodeNormalMap")
                links.new(normal.outputs["Color"], nmap.inputs["Color"])
                links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Metallic"].default_value = 0.0
        return mat
    tex = images[name]
    color = nodes.new("ShaderNodeTexImage")
    color.image = tex["color"]
    links.new(color.outputs["Color"], bsdf.inputs["Base Color"])
    rough = nodes.new("ShaderNodeTexImage")
    rough.image = tex["rough"]
    links.new(rough.outputs["Color"], bsdf.inputs["Roughness"])
    normal = nodes.new("ShaderNodeTexImage")
    normal.image = tex["normal"]
    nmap = nodes.new("ShaderNodeNormalMap")
    links.new(normal.outputs["Color"], nmap.inputs["Color"])
    links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    if "metal" in tex:
        metal = nodes.new("ShaderNodeTexImage")
        metal.image = tex["metal"]
        links.new(metal.outputs["Color"], bsdf.inputs["Metallic"])
    else:
        bsdf.inputs["Metallic"].default_value = 0.0
    return mat


def luau_table(used):
    """src/shared/SceneMaterials.luau: how the game dresses each flat material."""
    lines = [
        "--!strict",
        "-- GENERATED by art/scripts/maps/matlib.py. Map meshes are named Map_<Venue>_<Material>_<n>.",
        "-- Textured materials keep the texture they were imported with (their fallback is used when",
        "-- the texture fails to load); the flat ones are coloured by the game: material, colour,",
        "-- transparency, reflectance. alpha = true: a picture whose alpha channel is its shape (wear on",
        "-- walls); it is not shown at all where its texture is missing.",
        "",
        "return {",
    ]
    for name in sorted(used):
        if name in FLAT:
            kind, rgb, alpha, refl = FLAT[name]
            lines.append(
                f'\t{name} = {{ material = "{kind}", color = {{ {rgb[0]}, {rgb[1]}, {rgb[2]} }}, '
                f"transparency = {alpha}, reflectance = {refl} }},"
            )
        else:
            kind, rgb = fallback_look(name)
            flag = "alpha = true, " if name in ALPHA else ""
            if name in GLOW:
                strength, flat = GLOW[name]
                flag = f"glow = {strength}, "
                kind, rgb = "Neon", flat
            lines.append(
                f'\t{name} = {{ textured = true, {flag}fallback = {{ material = "{kind}", '
                f"color = {{ {rgb[0]}, {rgb[1]}, {rgb[2]} }} }} }},"
            )
    lines.append("}")
    return "\n".join(lines) + "\n"
