"""Shared tools for building a prop from corners and outlines (props_bureau, props_cars and the later remakes): clean steel
(two close greys: two far ones bake as clouds), flat printed colours, a Build that collects parts and glows, skins drawn
through rings of points."""

import math

import modelkit as mk
import propkit as pk
from common import srgb


def steel(name, v=150, rough=0.32, metallic=0.85):
    """Clean brushed steel of brightness v (its name ends in "Brushed", the scan kind that keeps a big face plain)."""
    return pk.metal(name.rsplit("_", 1)[0] + name.rsplit("_", 1)[1] + "_Brushed", (v - 6, v - 3, v), (v + 6, v + 9, v + 14), rough=rough, metallic=metallic)


def ink(name, rgb, rough=0.6):
    return mk.flat(name, srgb(*rgb), rough)


class Build:
    """The parts of one prop, with boxes given by two corners."""

    def __init__(self, letters=0.004):
        """letters: how thick the words stand (0: only their fronts, a quarter of the triangles)."""
        self.parts, self.glows, self.letters = [], [], letters

    def add(self, *things):
        for thing in things:
            self.parts += thing if isinstance(thing, (list, tuple)) else [thing]

    def lit(self, *things):
        for thing in things:
            self.glows += thing if isinstance(thing, (list, tuple)) else [thing]

    def box(self, name, a, b, mat, bevel=0.0, segments=1):
        lo, hi = [min(p, q) for p, q in zip(a, b)], [max(p, q) for p, q in zip(a, b)]
        obj = mk.box(name, tuple(h - l for l, h in zip(lo, hi)), tuple((l + h) / 2 for l, h in zip(lo, hi)), mat=mat,
                     bevel=bevel, segments=segments)
        self.parts.append(obj)
        return obj

    def shape(self, name, points, depth, at, mat, bevel=0.0, turn=0):
        """An outline [(x, z)] standing up, facing -Y, `depth` thick."""
        obj = mk.extrude_shape(name, points, depth, at, rot=(90, turn, 0), mat=mat, bevel=bevel)
        self.parts.append(obj)
        return obj

    def words(self, name, body, size, at, mat, rot=(90, 0, 0), align="CENTER"):
        self.parts.append(pk.text(name, body, size, at, mat, rot=rot, depth=self.letters, align=align))

    def done(self):
        return self.parts, self.glows


def round_rect(w, h, r, steps=4):
    """The outline of a rectangle with round corners, about (0, 0)."""
    out = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(steps + 1):
            a = math.radians(a0 + 90 * k / steps)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def ring_mesh(name, rings, mat, close=False):
    """A skin through rings of points (each as long as the others), open or closed at its ends."""
    import bmesh

    bm = bmesh.new()
    grid = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(grid, grid[1:]):
        for j in range(n):
            bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    if close:
        bm.faces.new(grid[0][::-1])
        bm.faces.new(grid[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = mk._obj_from_bm(name, bm, mat)
    mk.smooth(obj)
    return obj
