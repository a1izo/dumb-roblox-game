"""Lists props that stand wrong in a venue (candidates for a look by eye, never fixes): a piece with a plain back that
stands in the open or faces the wall, a chair turned from its desk, a prop inside a wall or inside another prop. (The
owner, 2026-12-23: "theres some placement bugs most predominantly in the office map".) find_defects.py looks at the map's
own faces; this one looks at the props.

    blender -b --factory-startup --python art/scripts/find_placement.py -- [venues...] [--out FILE]

Props face -Z at rot 0 and turn as the game turns them (90 faces -X)."""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common  # noqa: E402
import find_defects  # noqa: E402
from maps import catalog  # noqa: E402

# Pieces with a plain back, which want a wall (or a twin's back) behind them.
BACKED = """Whiteboard Photocopier WaterCooler WaterServer Sideboard FilingCabinet BureauCabinet StaffLockers OakLockers
CoinLockers ShoeLockers Bookshelf BookcaseTall ArchiveShelf NoticeBoard CorkBoard PinBoard EvidenceBoard WardBoard ChalkBoard
VendingWhite VendingBlue SnackVendor DrinkFridge CupVendor TicketMachine MealTicketMachine ATM CanteenChiller CoffeeMachine
OakCabinet HonorCase CardCatalog MagazineRack ServerRack FumeHood SoapstoneHood Radiator ArcadeCabinet Washer DryerStack
BureauCooler UprightPiano KaraokeConsole EvidenceRack StoreShelf OakDisplayCase SpecimenShelf""".split()
SEATS = """OfficeChair ChairOffice BureauChair BankerChair LectureChair WarChair Chair BentwoodChair""".split()
TABLES = """Desk BureauDesk ProfessorDesk ExecutiveDesk ExamDesk ReadingTable Table WarTable InterrogationTable Station
KaraokeConsole MicrofilmReader ForensicScope""".split()
WALL_TALL = 2.5  # a solid at least this tall is a wall to a cabinet (a low wall under glass is one)
CLOSE = 1.3  # studs: how far off its wall a backed piece may stand


def axes(rot):
    a = math.radians(rot)
    return (-math.sin(a), -math.cos(a)), (math.cos(a), -math.sin(a))  # the way it faces, its right hand


def inside(box, x, z, grow=0.0):
    cx, cz, w, d, rot = box
    f, r = axes(rot)
    dx, dz = x - cx, z - cz
    return abs(dx * r[0] + dz * r[1]) <= w / 2 + grow and abs(dx * f[0] + dz * f[1]) <= d / 2 + grow


def overlap(a, b):
    """How deep two turned boxes reach into each other (0: apart)."""
    least = 1e9
    for rot in (a[4], b[4]):
        for ax in axes(rot):
            reach = 0.0
            for cx, cz, w, d, turn in (a, b):
                f, r = axes(turn)
                reach += abs(f[0] * ax[0] + f[1] * ax[1]) * d / 2 + abs(r[0] * ax[0] + r[1] * ax[1]) * w / 2
            least = min(least, reach - abs((a[0] - b[0]) * ax[0] + (a[1] - b[1]) * ax[1]))
    return max(0.0, least)


def check(scene, cat):
    solids = [((x, z, w, d, rot), y - h / 2, y + h / 2) for x, y, z, w, h, d, rot, _, _ in scene.colliders]
    walls = [s for s in solids if s[2] - s[1] >= WALL_TALL]
    props, finds = [], []
    for (key, x, y, z, rot, scale, _), src in zip(scene.props, scene.prop_src):
        size = (cat.get(key) or {}).get("size")
        if size:
            props.append((key, (x, z, size[0] * scale, size[2] * scale, rot), y, y + size[1] * scale, src))

    def ray(box, y0, y1, way, skip):
        """How far from the box's edge, that way, the nearest wall or big prop stands (the middle of three rays)."""
        f, r = axes(box[4])
        out = []
        for side in (-0.35, 0.0, 0.35):
            sx, sz = box[0] + r[0] * box[2] * side, box[1] + r[1] * box[2] * side
            for k in range(0, 60):
                t = way * (box[3] / 2 - 0.2 + k * 0.1)
                px, pz = sx + f[0] * t, sz + f[1] * t
                mid = min((y0 + y1) / 2, y0 + 1.5)
                if any(lo < mid < hi and inside(b, px, pz) for b, lo, hi in walls) or any(
                        n != skip and p[2] < mid < p[3] and p[3] - p[2] > 3.5 and inside(p[1], px, pz)
                        for n, p in enumerate(props)):
                    break
            out.append(k * 0.1 - 0.2)
        return sorted(out)[1]

    for n, (key, box, y0, y1, src) in enumerate(props):
        at = f"{key:<18} ({box[0]:.1f}, {y0:.1f}, {box[1]:.1f}) rot {box[4]:g}  {src}"
        if key in BACKED:
            behind, ahead = ray(box, y0, y1, -1, n), ray(box, y0, y1, 1, n)
            if ahead < 1.5 and behind > ahead:
                finds.append(("faces_wall", behind, f"{at}  ahead {ahead:.1f} behind {behind:.1f}"))
            elif behind > CLOSE:
                finds.append(("open_back", behind, f"{at}  behind {behind:.1f}"))
        if key in SEATS:
            near = [(math.dist(box[:2], p[1][:2]), p) for p in props if p[0] in TABLES or p[0].startswith("Station")]
            near = [q for q in near if q[0] < 5.0 and abs(q[1][2] - y0) < 1.5]
            if near:
                _, p = min(near, key=lambda q: q[0])
                f, _ = axes(box[4])
                dx, dz = p[1][0] - box[0], p[1][1] - box[1]
                turn = math.degrees(math.acos(max(-1, min(1, (dx * f[0] + dz * f[1]) / max(1e-6, math.hypot(dx, dz))))))
                if turn > 75 and not inside(p[1], box[0] + f[0] * 2.0, box[1] + f[1] * 2.0, 0.4):
                    finds.append(("chair_away", turn, f"{at}  {turn:.0f} degrees off {p[0]}"))
        for b, lo, hi in walls:
            if min(hi, y1) - max(lo, y0) > 0.5 and b[2] * b[3] < 4000:
                deep = overlap(box, b)
                own = inside(b, box[0], box[1]) and inside(box, b[0], b[1])  # (the prop's own block)
                if deep > 0.45 and not own:
                    finds.append(("in_wall", deep, f"{at}  {deep:.2f} into a solid at ({b[0]:.1f}, {b[1]:.1f}) {b[2]:.1f}x{b[3]:.1f}"))
        for m in range(n + 1, len(props)):
            other = props[m]
            if abs(other[1][0] - box[0]) < 14 and abs(other[1][1] - box[1]) < 14 and min(other[3], y1) - max(other[2], y0) > 0.4:
                deep = overlap(box, other[1])
                if deep > 0.4:
                    finds.append(("in_prop", deep, f"{at}  {deep:.2f} into {other[0]} ({other[1][0]:.1f}, {other[1][1]:.1f}) {other[4]}"))
    return sorted(finds, key=lambda f: (f[0], -f[1]))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = argv[argv.index("--out") + 1] if "--out" in argv else None
    venues = [a for a in argv if a in find_defects.VENUES] or ["Agency", "Campus", "Tokyo"]
    cat, lines = catalog.load(), []
    for venue in venues:
        common.clear_scene()
        finds = check(find_defects.build(venue), cat)
        counts = {}
        for kind, _, text in finds:
            counts[kind] = counts.get(kind, 0) + 1
            lines.append(f"{venue} {kind:<11} {text}")
        print(f"[placement] {venue}: {counts}")
    if out:
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")
    else:
        print("\n".join(lines))


if __name__ == "__main__":
    main()
