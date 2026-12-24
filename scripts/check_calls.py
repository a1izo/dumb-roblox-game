"""Calls to functions that no longer exist: `Module.name(...)` and `Kit.Module.name(...)` where the module required under
that name has no such function. The other checks do not see these: on 2026-12-24 a cleanup deleted Fresh.Win.wave, which the pin's
explosion still called, and the win stopped dead at its climax.

    python scripts/check_calls.py        (about a second; prints what it finds, exit code 1 if anything)"""

import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


def files():
    for folder, _, names in os.walk(ROOT):
        for name in names:
            if name.endswith(".luau"):
                path = os.path.join(folder, name)
                with open(path, encoding="utf-8") as f:
                    yield os.path.basename(folder) if name == "init.luau" else name[:-5], path, f.read()


def main():
    all_files = list(files())
    # (modules that share a name are taken together: a miss is then surely a miss)
    made = {}
    for name, _, text in all_files:
        names = made.setdefault(name, set())
        names.update(m.group(2) for m in re.finditer(r"^\s*(?:function\s+)?(\w+)[.:](\w+)(?:\s*=|\s*[(<])", text, re.M))
        names.update(m.group(1) for m in re.finditer(r"^\s*(\w+)\s*=", text, re.M))
        names.update(re.findall(r"\[\"(\w+)\"\]\s*=", text))
    bad = set()
    for _, path, text in all_files:
        required = {}
        for m in re.finditer(r"local (\w+)(?::[^=\n]+)? = \(?require\(([^\n]*)\)", text):
            last = re.findall(r"(?:\.|WaitForChild\(\")(\w+)", m.group(2))
            if last and last[-1] != "Parent":
                required[m.group(1)] = last[-1]
        code = re.sub(r"--[^\n]*", "", text)
        for a, b, n in re.findall(r"(?<![\w.:])(\w+)\.([A-Z]\w+)\.(\w+)\(", code):
            if a in required and b in made and n not in made[b]:
                bad.add((os.path.relpath(path), f"{a}.{b}.{n}"))
        for a, n in re.findall(r"(?<![\w.:])(\w+)\.(\w+)\(", code):
            if required.get(a) in made and n not in made[required[a]]:
                bad.add((os.path.relpath(path), f"{a}.{n}"))
    for path, call in sorted(bad):
        print(f"{path}: {call} does not exist")
    print(f"{len(made)} modules, {len(bad)} calls to nothing")
    sys.exit(1 if bad else 0)


main()
