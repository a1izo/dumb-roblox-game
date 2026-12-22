"""Bakes the acting of a few cutscenes and nothing else (under a minute; run_anims.py -- --add takes ten, since it builds every
emote first and deals every game clip out over the Clips files again):

    DG_ONLY=arrest,role_ace blender -b --factory-startup --python art/scripts/fast_run.py -- run_acting.py [Shot ...] [--keep-blend]

Builds the clips of every actor in the shots DG_ONLY imports (or in the shots named), saves them into
art/blend/Animations.blend (a shared file: take its row in LOCKS.md; --keep-blend leaves it alone) and writes
src/shared/Cinema/Acting/<Shot>.luau. The shot itself is exported by run_cinema.py --export. A new shot module also needs
its line in cinema/shots/__init__.py, or the next full bake drops its acting."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402

import animlib  # noqa: E402
import common  # noqa: E402
import export_anims  # noqa: E402
from cinema.shot import SHOTS  # noqa: E402


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    wanted = [a for a in argv if not a.startswith("--")] or sorted(SHOTS)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(common.BLEND, "Animations.blend"))
    arm = bpy.data.objects["R6"]
    bpy.context.scene.render.fps = animlib.FPS
    for name in wanted:
        clips = sorted(c for c in animlib.CLIPS if c.startswith(name + "_"))
        lines = []
        for c in clips:
            animlib.build_action(arm, animlib.CLIPS[c])
            action = bpy.data.actions[c]
            lines += export_anims.clip_lua(c, action, *export_anims.sample_action(arm, action))
        path = os.path.join(export_anims.ACTING_DIR, name + ".luau")
        export_anims.write_module(path, lines)
        print(f"[acting] {name}: {len(clips)} clips, {os.path.getsize(path) // 1000}k (Roblox takes about 200k)")
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
    if "--keep-blend" not in argv:
        common.save_blend("Animations.blend")


main()
