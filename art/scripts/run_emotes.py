"""Rebuild emotes and put only those into the game's files (background Blender; every emote in about a minute when the
files are run side by side):

    blender -b --factory-startup --python art/scripts/run_emotes.py -- free,dances [clip,clip,...] [--save]

run_anims.py writes the whole library again, and every clip in it drifts a hair (docs/agent-memory/griddy-one-leg-hop.md).
This builds every clip of the named files of the emotes package (free, dances, poses, props, older, duos, strolls), or only the
clips named after them, exports each as run_anims does, and swaps its block in the part file of src/shared/Anim/Clips/ that
already holds it, with its length in Index.luau. Several may run at once: they take turns at the files. --save also keeps
the new actions in art/blend/Animations.blend (one at a time, and slow: that file holds hundreds of actions)."""

import importlib
import os
import re
import sys
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402

import animlib  # noqa: E402
import clipfile  # noqa: E402
import common  # noqa: E402

NOT = {"griddy", "griddyWalk"}  # (made on their own: emotes/griddy.py)


class Turn:
    """One process at a time at the part files."""

    def __enter__(self):
        self.path = os.path.join(common.PREVIEWS, ".clips.lock")
        os.makedirs(common.PREVIEWS, exist_ok=True)
        for _ in range(600):
            try:
                os.close(os.open(self.path, os.O_CREAT | os.O_EXCL))
                return
            except FileExistsError:
                time.sleep(0.1)
        raise SystemExit(f"[emotes] {self.path} is still there after a minute: delete it if no other run is going")

    def __exit__(self, *_):
        os.remove(self.path)


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def swap(blocks, lengths):
    """Each clip's lines in the place of its old ones; returns the names no part file has."""
    left = dict(blocks)
    parts = clipfile.part_files()
    for path in parts:
        text = open(path, encoding="utf-8").read()
        new = text
        for name in list(left):
            m = re.search(r"^\t%s = \{\n.*?^\t\},\n" % re.escape(name), new, re.S | re.M)
            if m:
                new = new[: m.start()] + "\n".join(left.pop(name)) + "\n" + new[m.end() :]
        if new != text:
            write(path, new)
    index = os.path.join(os.path.dirname(parts[0]), "Index.luau")
    text = open(index, encoding="utf-8").read()
    for name, length in lengths.items():
        text = re.sub(r"(^\t%s = \{ part = \d+, length = )[\d.]+" % re.escape(name), lambda m, v=length: m.group(1) + v, text, flags=re.M)
    write(index, text)
    return list(left)


def main():
    argv = [a for a in sys.argv[sys.argv.index("--") + 1 :]] if "--" in sys.argv else []
    lists = [a.split(",") for a in argv if not a.startswith("--")]
    clock = time.time()
    if "--save" in argv:
        bpy.ops.wm.open_mainfile(filepath=os.path.join(common.BLEND, "Animations.blend"))
        arm = bpy.data.objects["R6"]
    else:
        import rig

        arm = rig.build_rig()
    import export_anims

    package = types.ModuleType("emotes")  # (importing the package itself would build all of it)
    package.__path__ = [os.path.join(HERE, "emotes")]
    sys.modules["emotes"] = package
    for module in lists[0]:
        importlib.import_module("emotes." + module)
    importlib.import_module("emotes.settle").run()
    if len(lists) > 1:
        names = lists[1]
    else:
        text = "".join(open(os.path.join(HERE, "emotes", f + ".py"), encoding="utf-8").read() for f in lists[0])
        quoted = set(re.findall(r'"([a-z]\w*)"', text))
        names = sorted(n for n in animlib.CLIPS if n in quoted and n not in NOT)
    bpy.context.scene.render.fps = animlib.FPS
    blocks, lengths = {}, {}
    for name in names:
        animlib.build_action(arm, animlib.CLIPS[name])
        action = bpy.data.actions[name]
        length, times, samples, offsets, positions = export_anims.sample_action(arm, action)
        blocks[name] = export_anims.clip_lua(name, action, length, times, samples, offsets, positions)
        lengths[name] = export_anims.fmt(length, 3)
    with Turn():
        missing = swap(blocks, lengths)
    print(f"[emotes] {time.time() - clock:.0f} s; put in:", len(names) - len(missing), " ".join(names))
    if missing:
        print("[emotes] NOT in any part file (a new clip needs run_anims.py --add):", ", ".join(missing))
    if "--save" in argv:
        common.save_blend("Animations.blend")


main()
