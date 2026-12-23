"""Geometry for the map scenes, built directly in Roblox space.

A Scene collects faces per material (with UVs that tile in world space, so neighbouring pieces
continue the same texture), plus everything the game places itself: invisible colliders, props
from the prop library, lights, signs and particle emitters. finish() merges the faces into
meshes named Map_<Venue>_<Material>_<n>, split into chunks so no mesh is too big for the
importer.

Coordinates: x right, y up, z backwards (Roblox). rot is degrees about +Y, like the map builder:
0 faces -Z, 90 faces -X, 180 faces +Z, -90 faces +X. Faces wind counter-clockwise seen from
outside (Roblox draws only the front of a mesh face).
"""

import math
import os
import sys
from contextlib import contextmanager

import bpy

from maps import matlib, ownprops
from maps.layout import LayoutMixin

CHUNK = 64.0  # studs
MAX_TRIS = 9000
SMALL_TRIS = 5000  # a material with fewer triangles than this stays in one mesh
MAX_SPAN = 1500.0  # ...unless it spreads wider than this (Roblox parts stop at 2048 studs)
SMOOTH_ANGLE = 58.0  # a smooth piece's creases sharper than this (degrees) stay sharp


def ry(rot):
    """Rotation about +Y by rot degrees, as a function on (x, y, z)."""
    a = math.radians(rot)
    c, s = math.cos(a), math.sin(a)

    def apply(p):
        x, y, z = p
        return (x * c + z * s, y, -x * s + z * c)

    return apply


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def scale(a, k):
    return (a[0] * k, a[1] * k, a[2] * k)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def norm(a):
    length = math.sqrt(dot(a, a))
    return scale(a, 1 / length) if length > 1e-9 else a


class Piece:
    __slots__ = ("verts", "faces", "uvs", "centre", "smooth", "index", "normals", "ground")

    def __init__(self):
        self.verts = []
        self.faces = []  # tuples of vertex indices
        self.uvs = []  # per face: tuple of (u, v) per corner
        self.centre = (0.0, 0.0, 0.0)
        self.smooth = False  # its faces share their corners and are shaded smooth (Scene.smooth)
        self.index = None  # (while a smooth piece is drawn: each corner's place -> its vertex)
        self.normals = None  # a smooth piece's own normal at each vertex (Scene.mesh), else worked out from its faces
        self.ground = False  # a height field (one height over each point, every face up): never seen from behind


class Scene(LayoutMixin):
    """prefix names the meshes (<prefix>_<Venue>_<Material>_<n>): "Map" for every venue, each in an
    FBX of its own."""

    def __init__(self, venue, prefix="Map", chunk=CHUNK):
        self.venue = venue
        self.prefix = prefix
        self.chunk = chunk
        self.pieces = {}  # material -> [Piece]
        self.colliders = []  # (x, y, z, sx, sy, sz, rot, query, look)
        self.ramps = []  # tilted walkable slabs (stairs, slopes)
        self.floors = []  # flat triangles (x1, z1, x2, z2, x3, z3, top y, thickness, look, query)
        self.props = []  # (key, x, y, z, rot, scale, flags)
        self.rugs = []  # (x, z, w, d, rot, y): rugs.lay
        self.prop_src = []  # per prop: where in the venue's scripts it was placed (for the hand-check plans)
        self.openings = []  # doors and gaps at floor level, for check_v2's doorways: (x, y, z, w, rot, thick, kind)
        self.steps = []  # visible steps of stairs, drawn by the greybox: (centre, size, rot, look)
        self.lights = []
        self.signs = []
        self.emitters = []
        self.covers = []  # boxes that shelter from the rain and snow without being solid: (centre, size, rot, amount)
        self.screens = []  # giant screens the game plays loops on
        self.sounds = []  # ambient sound sources (their ids are the game's to fill in)
        self.train = None  # the metro train's run, for the client to animate
        self.look_zones = []  # boxes with a lighting look of their own (the metro under Tokyo)
        self.waters = []  # boxes the game fills with Terrain water: (centre, size, rot)
        self.blinkers = []  # small lamps the client blinks (aircraft warning lights on towers)
        self.helicopter = None  # the searchlight helicopter's flight past the windows
        self.clocks = []  # clock faces whose hands the client turns (the campus's tower, wall clocks)
        self.blinds = []  # roller blinds the game makes and the client sways a little (HQ's curtain wall)
        self.checks = {}  # the venue's own targets for check_v2 (walk times and where to measure them)
        self.far_chunk = None  # (distance, cell size): bigger chunks for far scenery (see _cell)
        # A venue of separate sets (the scene deaths' venue): centre -> the set a piece belongs to. No mesh then
        # holds pieces of two sets, so the game can clone one set's meshes alone.
        self.group = None
        self.used = set()
        self.preview_props = []  # placed by the game's own code; only drawn in previews
        self._smooth = None  # the smooth pieces being drawn (Scene.smooth): material -> Piece
        self._layout_init()

    # Low level ------------------------------------------------------------------------------

    def _piece(self, mat):
        piece = Piece()
        self.pieces.setdefault(mat, []).append(piece)
        self.used.add(mat)
        return piece

    @contextmanager
    def smooth(self):
        """Faces drawn inside the block share the corners they meet at and are shaded smooth, creases sharper than
        SMOOTH_ANGLE kept: rocks, bones, cloud and the ground's relief, which flat faces show as facets. One piece per
        material for the whole block (so keep a block to one thing, or one tile of a big one)."""
        outer = self._smooth
        self._smooth = {}
        try:
            yield self
        finally:
            for piece in self._smooth.values():
                piece.index = None
                if piece.verts:
                    piece.centre = scale(tuple(map(sum, zip(*piece.verts))), 1 / len(piece.verts))
            self._smooth = outer

    def polygon(self, mat, points, uvs=None, tile=None):
        """One face (convex polygon, counter-clockwise from the front). Without uvs, the face is
        mapped on the world plane it faces most."""
        tile = tile or matlib.tile_size(mat)
        if uvs is None:
            uvs = planar_uvs(points, tile)
        else:
            uvs = [(u / tile, v / tile) for u, v in uvs]
        if self._smooth is not None:
            return self._smooth_polygon(mat, points, uvs)
        piece = self._piece(mat)
        base = len(piece.verts)
        piece.verts.extend(points)
        n = len(points)
        for i in range(1, n - 1):
            piece.faces.append((base, base + i, base + i + 1))
            piece.uvs.append((uvs[0], uvs[i], uvs[i + 1]))
        piece.centre = scale(tuple(map(sum, zip(*points))), 1 / n)
        return piece

    def mesh(self, mat, verts, faces, uvs, normals=None, ground=False):
        """A smooth piece made whole: verts [(x, y, z)], faces [(i, j, k)] (counter-clockwise from the front), uvs
        per face [(u, v)] per corner in studs (the material's repeat is applied), and optionally the normal at each
        vertex (a surface cut into tiles shades as one across their joins when its normals come from the surface
        itself). ground: the piece is a height field (the checks know its faces can only be seen from above)."""
        if not faces:
            return None
        piece = self._piece(mat)
        piece.smooth = True
        piece.ground = ground
        tile = matlib.tile_size(mat)
        piece.verts = [tuple(v) for v in verts]
        piece.faces = [tuple(f) for f in faces]
        piece.uvs = [tuple((u / tile, v / tile) for u, v in face) for face in uvs]
        piece.normals = [tuple(n) for n in normals] if normals is not None else None
        piece.centre = scale(tuple(map(sum, zip(*piece.verts))), 1 / len(piece.verts))
        return piece

    def _smooth_polygon(self, mat, points, uvs):
        piece = self._smooth.get(mat)
        if piece is None:
            piece = self._piece(mat)
            piece.smooth = True
            piece.index = {}
            self._smooth[mat] = piece
        ids = []
        for p in points:
            key = (round(p[0], 4), round(p[1], 4), round(p[2], 4))
            i = piece.index.get(key)
            if i is None:
                i = len(piece.verts)
                piece.verts.append(tuple(p))
                piece.index[key] = i
            ids.append(i)
        for i in range(1, len(points) - 1):
            if len({ids[0], ids[i], ids[i + 1]}) == 3:
                piece.faces.append((ids[0], ids[i], ids[i + 1]))
                piece.uvs.append((uvs[0], uvs[i], uvs[i + 1]))
        return piece

    def quad(self, mat, a, b, c, d, uvs=None, tile=None):
        return self.polygon(mat, [a, b, c, d], uvs, tile)

    # Primitives ----------------------------------------------------------------------------

    def box(self, mat, centre, size, rot=0.0, collide=False, query=True, skip=(), mats=None, tile=None):
        """A box. skip leaves out faces ('+x', '-x', '+y', '-y', '+z', '-z' in the box's own
        axes); mats gives some faces another material. UVs follow the box's axes anchored in
        the world, so boxes in a row continue the texture."""
        sx, sy, sz = (v / 2 for v in size)
        turn = ry(rot)
        back = ry(-rot)
        local_centre = back(centre)
        faces = {
            "+x": [(sx, -sy, sz), (sx, -sy, -sz), (sx, sy, -sz), (sx, sy, sz)],
            "-x": [(-sx, -sy, -sz), (-sx, -sy, sz), (-sx, sy, sz), (-sx, sy, -sz)],
            "+y": [(-sx, sy, sz), (sx, sy, sz), (sx, sy, -sz), (-sx, sy, -sz)],
            "-y": [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, -sy, sz), (-sx, -sy, sz)],
            "+z": [(-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)],
            "-z": [(sx, -sy, -sz), (-sx, -sy, -sz), (-sx, sy, -sz), (sx, sy, -sz)],
        }
        for key, corners in faces.items():
            if key in skip:
                continue
            face_mat = (mats or {}).get(key, mat)
            t = tile or matlib.tile_size(face_mat)
            uvs = []
            points = []
            for corner in corners:
                lx, ly, lz = add(corner, local_centre)
                if key[1] == "x":
                    uv = (-lz if key[0] == "+" else lz, ly)
                elif key[1] == "y":
                    uv = (lx, -lz if key[0] == "+" else lz)
                else:
                    uv = (lx if key[0] == "+" else -lx, ly)
                uvs.append(uv)
                points.append(add(turn(corner), centre))
            self.polygon(face_mat, points, uvs, t)
        if collide:
            self.collider(centre, size, rot, query, look=mat)

    def obox(self, mat, centre, size, ux, uy, uz, collide=False, skip=()):
        """A box with any orientation: ux, uy, uz are its (unit) axes in the world."""
        hx, hy, hz = (v / 2 for v in size)

        def at(a, b, c):
            return add(centre, add(scale(ux, a * hx), add(scale(uy, b * hy), scale(uz, c * hz))))

        faces = {
            "+x": [at(1, -1, 1), at(1, -1, -1), at(1, 1, -1), at(1, 1, 1)],
            "-x": [at(-1, -1, -1), at(-1, -1, 1), at(-1, 1, 1), at(-1, 1, -1)],
            "+y": [at(-1, 1, 1), at(1, 1, 1), at(1, 1, -1), at(-1, 1, -1)],
            "-y": [at(-1, -1, -1), at(1, -1, -1), at(1, -1, 1), at(-1, -1, 1)],
            "+z": [at(-1, -1, 1), at(1, -1, 1), at(1, 1, 1), at(-1, 1, 1)],
            "-z": [at(1, -1, -1), at(-1, -1, -1), at(-1, 1, -1), at(1, 1, -1)],
        }
        for key, pts in faces.items():
            if key not in skip:
                self.polygon(mat, pts)

    def cylinder(self, mat, centre, radius, height, segments=16, caps=(True, True), radius_top=None, tile=None):
        """Upright cylinder (or cone) standing on centre (its bottom)."""
        radius_top = radius if radius_top is None else radius_top
        self.lathe(mat, centre, [(radius, 0), (radius_top, height)], segments, caps, tile)

    def lathe(self, mat, centre, profile, segments=24, caps=(True, True), tile=None, flutes=0, flute_depth=0.0):
        """Spins profile [(radius, height)] around the vertical axis through centre (the
        profile runs bottom to top). flutes adds vertical grooves."""
        tile = tile or matlib.tile_size(mat)
        cx, cy, cz = centre

        def ring(r, k):
            a = 2 * math.pi * k / segments
            rr = r
            if flutes:
                rr = r - flute_depth * max(0.0, math.cos(a * flutes)) ** 2
            return (cx + math.cos(a) * rr, math.sin(a) * rr, a)

        arc = 2 * math.pi * max(r for r, _ in profile)
        v_acc = [0.0]
        for i in range(1, len(profile)):
            dr = profile[i][0] - profile[i - 1][0]
            dh = profile[i][1] - profile[i - 1][1]
            v_acc.append(v_acc[-1] + math.hypot(dr, dh))
        for i in range(len(profile) - 1):
            (r0, h0), (r1, h1) = profile[i], profile[i + 1]
            for k in range(segments):
                x0, z0, a0 = ring(r0, k)
                x1, z1, _ = ring(r0, k + 1)
                x2, z2, _ = ring(r1, k + 1)
                x3, z3, _ = ring(r1, k)
                u0 = arc * k / segments
                u1 = arc * (k + 1) / segments
                pts = [(x0, cy + h0, cz + z0), (x3, cy + h1, cz + z3), (x2, cy + h1, cz + z2), (x1, cy + h0, cz + z1)]
                uv = [(u0, v_acc[i]), (u0, v_acc[i + 1]), (u1, v_acc[i + 1]), (u1, v_acc[i])]
                if r0 < 1e-6 and r1 < 1e-6:
                    continue
                self.polygon(mat, pts, uv, tile)
        if caps[0] and profile[0][0] > 1e-6:
            r, h = profile[0]
            pts = [(cx + math.cos(a) * r, cy + h, cz + math.sin(a) * r)
                   for a in (2 * math.pi * k / segments for k in range(segments))]
            self.polygon(mat, pts, tile=tile)
        if caps[1] and profile[-1][0] > 1e-6:
            r, h = profile[-1]
            pts = [(cx + math.cos(a) * r, cy + h, cz + math.sin(a) * r)
                   for a in (2 * math.pi * k / segments for k in range(segments))]
            self.polygon(mat, list(reversed(pts)), tile=tile)

    def tube(self, mat, a, b, radius, segments=8, caps=True, radius_b=None):
        """A round bar from a to b (pipes, poles, cables)."""
        radius_b = radius if radius_b is None else radius_b
        axis = sub(b, a)
        length = math.sqrt(dot(axis, axis))
        if length < 1e-6:
            return
        w = norm(axis)
        helper = (0, 1, 0) if abs(w[1]) < 0.9 else (1, 0, 0)
        u = norm(cross(helper, w))
        v = cross(w, u)
        tile = matlib.tile_size(mat)
        circ = 2 * math.pi * radius
        rings = []
        for end, r in ((a, radius), (b, radius_b)):
            rings.append([add(end, add(scale(u, math.cos(2 * math.pi * k / segments) * r),
                                       scale(v, math.sin(2 * math.pi * k / segments) * r))) for k in range(segments)])
        for k in range(segments):
            k1 = (k + 1) % segments
            p0, p1 = rings[0][k], rings[0][k1]
            p2, p3 = rings[1][k1], rings[1][k]
            u0, u1 = circ * k / segments, circ * (k + 1) / segments
            self.polygon(mat, [p0, p1, p2, p3], [(u0, 0), (u1, 0), (u1, length), (u0, length)], tile)
        if caps:
            self.polygon(mat, list(reversed(rings[0])), tile=tile)
            self.polygon(mat, rings[1], tile=tile)

    def bent_tube(self, mat, points, radii, segments=8, caps=(True, True)):
        """One round bar along the bent line through points, radii[k] at points[k] (ribs, tusks, horns): its rings
        turn with the line (carried along, so it does not twist) and each joint shares one ring, so no seam opens
        at a bend as it does between tube() pieces laid end to end."""
        if len(points) < 2:
            return
        tile = matlib.tile_size(mat)
        dirs = []
        for k in range(len(points)):
            a = points[max(k - 1, 0)]
            b = points[min(k + 1, len(points) - 1)]
            dirs.append(norm(sub(b, a)))
        w = dirs[0]
        helper = (0, 1, 0) if abs(w[1]) < 0.9 else (1, 0, 0)
        u = norm(cross(helper, w))
        rings, along, acc = [], [], 0.0
        for k, p in enumerate(points):
            w = dirs[k]
            u = norm(sub(u, scale(w, dot(u, w))))  # (the last ring's frame carried onto this one's plane)
            v = cross(w, u)
            r = radii[k]
            rings.append([add(p, add(scale(u, math.cos(2 * math.pi * j / segments) * r),
                                     scale(v, math.sin(2 * math.pi * j / segments) * r))) for j in range(segments)])
            if k:
                acc += math.dist(points[k - 1], p)
            along.append(acc)
        circ = 2 * math.pi * max(radii)
        for k in range(len(points) - 1):
            for j in range(segments):
                j1 = (j + 1) % segments
                u0, u1 = circ * j / segments, circ * (j + 1) / segments
                self.polygon(mat, [rings[k][j], rings[k][j1], rings[k + 1][j1], rings[k + 1][j]],
                             [(u0, along[k]), (u1, along[k]), (u1, along[k + 1]), (u0, along[k + 1])], tile)
        if caps[0] and radii[0] > 1e-6:
            self.polygon(mat, list(reversed(rings[0])), tile=tile)
        if caps[1] and radii[-1] > 1e-6:
            self.polygon(mat, rings[-1], tile=tile)

    def sweep(self, mat, a, b, profile, outward, caps=True, tile=None):
        """A moulding along the straight line a -> b. profile is [(out, up)] in the plane across
        the line (out along `outward`, up along +Y), running bottom to top around the outside."""
        tile = tile or matlib.tile_size(mat)
        axis = sub(b, a)
        length = math.sqrt(dot(axis, axis))
        if length < 1e-6:
            return
        w = norm(axis)
        o = norm(outward)
        up = (0, 1, 0)
        ends = []
        for end in (a, b):
            ends.append([add(end, add(scale(o, p[0]), scale(up, p[1]))) for p in profile])
        # The faces must face outward: order depends on which side `outward` is.
        flip = dot(cross(w, up), o) < 0
        along = 0.0
        for i in range(len(profile) - 1):
            seg = math.dist(profile[i], profile[i + 1])
            p0, p1 = ends[0][i], ends[0][i + 1]
            p2, p3 = ends[1][i + 1], ends[1][i]
            pts = [p0, p3, p2, p1] if not flip else [p0, p1, p2, p3]
            uv = [(0, along), (length, along), (length, along + seg), (0, along + seg)]
            if flip:
                uv = [(0, along), (0, along + seg), (length, along + seg), (length, along)]
            self.polygon(mat, pts, uv, tile)
            along += seg
        if caps:
            # In profile order the end face points along -w (or +w when flipped). A closed profile (its last point
            # its first again) has that point once in a cap.
            closed = len(profile) > 3 and tuple(profile[0]) == tuple(profile[-1])
            cap_a = list(ends[0][:-1] if closed else ends[0])
            cap_b = list(ends[1][:-1] if closed else ends[1])
            if flip:
                self.polygon(mat, list(reversed(cap_a)), tile=tile)
                self.polygon(mat, cap_b, tile=tile)
            else:
                self.polygon(mat, cap_a, tile=tile)
                self.polygon(mat, list(reversed(cap_b)), tile=tile)

    def prism(self, mat, outline, y0, y1, top=True, bottom=False, side_mat=None, top_mat=None):
        """Extrudes a polygon outline [(x, z)] (either winding) from y0 to y1."""
        side_mat = side_mat or mat
        top_mat = top_mat or mat
        area = sum(outline[i][0] * outline[(i + 1) % len(outline)][1] - outline[(i + 1) % len(outline)][0] * outline[i][1]
                   for i in range(len(outline)))
        if area < 0:
            outline = list(reversed(outline))
        n = len(outline)
        tile = matlib.tile_size(side_mat)
        along = 0.0
        for i in range(n):
            x0, z0 = outline[i]
            x1, z1 = outline[(i + 1) % n]
            seg = math.hypot(x1 - x0, z1 - z0)
            pts = [(x0, y0, z0), (x0, y1, z0), (x1, y1, z1), (x1, y0, z1)]
            self.polygon(side_mat, pts, [(along, y0), (along, y1), (along + seg, y1), (along + seg, y0)], tile)
            along += seg
        if top:
            self.polygon(top_mat, [(x, y1, z) for x, z in reversed(outline)])
        if bottom:
            self.polygon(top_mat, [(x, y0, z) for x, z in outline])

    # Things the game places -----------------------------------------------------------------

    def collider(self, centre, size, rot=0.0, query=True, look=None):
        """An invisible solid box. look is the material it shows as in the greybox (the map
        without its imported meshes); None keeps it invisible there too (blockers)."""
        self.colliders.append((*centre, *size, rot, query, look))

    def floor_tri(self, a, b, c, y, thick=1.0, look=None, query=True):
        """A solid triangle of floor (a, b, c are (x, z)) whose top is at y: the game builds it
        from two wedges, so floors of any shape have exact edges."""
        self.floors.append((a[0], a[1], b[0], b[1], c[0], c[1], y, thick, look, query))

    def ramp(self, a, b, y0, y1, width, thick=1.0, look="Concrete", query=False):
        """A walkable slope from the middle of its low edge a (x, z) at height y0 to the middle
        of its high edge b at y1: a tilted slab whose top face is the surface (stairs get one
        under their steps, so walking up them is smooth)."""
        run = math.dist(a, b)
        rise = y1 - y0
        length = math.hypot(run, rise)
        pitch = math.degrees(math.atan2(rise, run))
        dx, dz = (b[0] - a[0]) / run, (b[1] - a[1]) / run
        # rot facing the climb (rot 0 faces -Z): the facing vector is (-sin, -cos).
        rot = math.degrees(math.atan2(-dx, -dz))
        tilt = math.radians(pitch)
        mid = ((a[0] + b[0]) / 2, (y0 + y1) / 2, (a[1] + b[1]) / 2)
        normal = (-dx * math.sin(tilt), math.cos(tilt), -dz * math.sin(tilt))
        centre = (mid[0] - normal[0] * thick / 2, mid[1] - normal[1] * thick / 2, mid[2] - normal[2] * thick / 2)
        self.ramps.append({"at": centre, "size": (width, thick, length), "rot": rot, "pitch": pitch, "look": look,
                           "query": query, "a": a, "b": b, "y0": y0, "y1": y1, "width": width})

    def prop(self, key, x, z, rot=0.0, scale_=1.0, y=0.0, dark=False):
        """A prop from the prop library, the map's own model of it where it has one (ownprops.py). dark: leave off the
        light it carries (a string of lanterns where only some are lit)."""
        self.props.append((ownprops.own(self.venue, key), x, y, z, rot, scale_, "dark" if dark else ""))
        # The call chain outside this file ("dressing.py:120 < decor.py:44"), so a prop seen in a plan
        # can be found in the scripts that placed it.
        frame, trail = sys._getframe(1), []
        while frame is not None and len(trail) < 3:
            name = os.path.basename(frame.f_code.co_filename)
            if name != "mesher.py":
                trail.append(f"{name}:{frame.f_lineno}")
            frame = frame.f_back
        self.prop_src.append(" < ".join(trail))

    def step(self, centre, size, rot, look):
        self.steps.append((centre, size, rot, look))

    def preview_prop(self, key, x, z, rot=0.0, scale_=1.0, y=0.0):
        self.preview_props.append((key, x, y, z, rot, scale_))

    def light(self, kind, pos, color, range_, brightness, shadows=False, face="Bottom", angle=90, flicker=False,
              role=None, rot=0.0, glow=None, clear=False):
        """role "emergency": a lamp that stays off until the map's blackout (Bureau HQ's breaker). rot: degrees
        about +Y the lamp is turned by (a spot facing "Front" then shines the way rot faces, out of a wall).
        glow: (size (x, y, z), colour) of the fitting's glowing face, centred on the lamp and turned with it,
        drawn by the game as the lamp's own part instead of in the scene's meshes (a flickering lamp: its
        glow goes dark with it). clear: the lamp stands clear of every mesh, its own fitting's too, so it may cast
        shadows when the game picks it as a key (one inside its fitting is blacked out by it: the owner, 2026-11-01,
        "as soon as I walk in a certain radius the light just turns off")."""
        self.lights.append({"kind": kind, "pos": pos, "color": color, "range": range_, "brightness": brightness,
                            "shadows": shadows, "face": face, "angle": angle, "flicker": flicker, "role": role,
                            "rot": rot, "glow": glow, "clear": clear})

    def sign(self, pos, rot, w, h, text, font="GothamBlack", color=(255, 255, 255), bg=None, glow=None,
             align="Center"):
        self.signs.append({"pos": pos, "rot": rot, "w": w, "h": h, "text": text, "font": font, "color": color,
                           "bg": bg, "glow": glow, "align": align})

    def emitter(self, kind, pos, rot=0.0, size=None):
        """A particle source of a kind the game knows (SceneBuilder); size (x, y, z) for the kinds
        that fill a box (rain on a window, a stream of car lights)."""
        item = {"kind": kind, "pos": pos, "rot": rot}
        if size is not None:
            item["size"] = tuple(size)
        self.emitters.append(item)

    def cover(self, centre, size, rot=0.0, amount=1.0):
        """A box that shelters from rain and snow without being solid or visible: an awning, a tree's canopy,
        a bus shelter's roof. The client stops the weather under it (amount 1 stops it, 0.5 thins it)."""
        self.covers.append((tuple(centre), tuple(size), rot, amount))

    def blinker(self, pos, color=(255, 40, 40), period=2.0, size=1.2, phase=0.0):
        """A small lamp the client switches on and off every `period` seconds."""
        self.blinkers.append({"pos": pos, "color": color, "period": period, "size": size, "phase": phase})

    def fly(self, path, target, every=90.0, duration=16.0):
        """The helicopter that now and then flies `path` [(x, y, z)] past the building, its
        searchlight on `target` [(x, y, z)] (followed in step with the path)."""
        self.helicopter = {"path": [tuple(p) for p in path], "target": [tuple(p) for p in target], "every": every,
                           "duration": duration}

    def clock(self, pos, rot, radius, wall=False):
        """A clock face whose hands the game makes and turns: pos is the dial's middle (just in
        front of its face), rot the way it faces, radius the dial's. wall: a small wall clock whose hands
        run through a plausible night (client World/Life/Clocks), not the campus tower's countdown."""
        self.clocks.append({"pos": pos, "rot": rot, "radius": radius, "wall": wall})

    def blind(self, pos, rot, w, drop):
        """A roller blind pulled part-way down, made by the game (a thin fabric part) so the client can sway it:
        pos is the middle of its top edge, rot the way it faces, w its width and drop how far it hangs."""
        self.blinds.append({"pos": pos, "rot": rot, "w": w, "drop": drop})

    def screen(self, pos, rot, w, h, loop="ads"):
        """A giant screen facing rot (its face at pos); the game plays `loop` on it."""
        self.screens.append({"pos": pos, "rot": rot, "w": w, "h": h, "loop": loop})

    def sound(self, key, pos, radius=40.0, volume=0.5, loop=True):
        """An ambient sound source: key names an Assets.sfx slot (silent while it is empty)."""
        self.sounds.append({"key": key, "pos": pos, "radius": radius, "volume": volume, "loop": loop})

    def look_zone(self, preset, lo, hi):
        """A box (corners lo, hi as x, y, z) where the camera switches to the lighting preset
        LightingPresets.maps[preset] (a metro under the street, a tunnel)."""
        self.look_zones.append({"preset": preset, "min": lo, "max": hi})

    def water(self, centre, size, rot=0.0):
        """A box the game fills with Terrain water (a river's channel): real waves and reflections,
        out of reach behind the railings."""
        self.waters.append({"at": centre, "size": size, "rot": rot})

    # Output ----------------------------------------------------------------------------------

    def finish(self, collection):
        """Builds the Blender meshes (chunked per material) and returns their names."""
        names = []
        planned = []  # (mesh name, its pieces, material)
        for mat, pieces in sorted(self.pieces.items()):
            # Small materials stay in one mesh; big ones are cut into cells of CHUNK studs. So are
            # small ones spread wider than a Roblox part may be (2048 studs a side), which the
            # importer would otherwise squash.
            total = sum(len(p.faces) for p in pieces)
            xs = [v[0] for p in pieces for v in p.verts]
            zs = [v[2] for p in pieces for v in p.verts]
            wide = max(max(xs) - min(xs), max(zs) - min(zs)) > MAX_SPAN
            cells = {}
            for piece in pieces:
                if total <= SMALL_TRIS and not wide:
                    key = (0, 0, 0)
                else:
                    key = self._cell(piece.centre)
                if self.group is not None:
                    key = (self.group(piece.centre),) + key
                cells.setdefault(key, []).append(piece)
            chunks = []
            for key in sorted(cells):
                current, tris = [], 0
                for piece in cells[key]:
                    if tris + len(piece.faces) > MAX_TRIS and current:
                        chunks.append(current)
                        current, tris = [], 0
                    current.append(piece)
                    tris += len(piece.faces)
                if current:
                    chunks.append(current)
            for index, chunk in enumerate(chunks, 1):
                name = f"{self.prefix}_{self.venue}_{mat}_{index}"
                names.append(name)
                planned.append((name, chunk, mat))
        self.sealed = seal(planned)
        print(f"[maps] {self.venue}: {self.sealed} joins between meshes sealed, {getattr(seal, 'feet', 0)} of them a "
              f"floor at a wall's foot (+{self.sealed * 2} triangles)")
        for name, chunk, mat in planned:
            build_mesh(name, chunk, mat, collection)
        return names

    def _cell(self, centre):
        """The chunk a piece falls in: cells of `chunk` studs; or, past a venue's far_chunk
        (distance, size[, depth]), much bigger cells for the scenery far out (or, with a depth,
        far below it), which needs only a few meshes (its pieces must stay well under a Roblox
        part's 2048 studs)."""
        x, z = centre[0], centre[2]
        far = self.far_chunk
        if far and (max(abs(x), abs(z)) > far[0] or (len(far) > 2 and centre[1] < far[2])):
            return (1, math.floor(x / far[1]), math.floor(z / far[1]))
        return (0, math.floor(x / self.chunk), math.floor(z / self.chunk))

    def triangles(self):
        return sum(len(p.faces) for pieces in self.pieces.values() for p in pieces)


SEAL_OUT, SEAL_DOWN = 0.22, 0.22  # the lip under a join: this far under the neighbour, this far behind the surface


def _sealable(mat):
    """Opaque surfaces only: a lip under glass, water or an alpha sheet would be seen through it."""
    if mat in matlib.ALPHA:
        return False
    return not (matlib.is_flat(mat) and (matlib.FLAT[mat][0] == "Glass" or matlib.FLAT[mat][2] > 0))


def seal(planned):
    """Seals the hairline cracks between meshes (2026-11-12, the user: "small line or cracks where you can see below
    ... absolutely everywhere"). WHY they open: a venue is exported as many meshes (one per material and chunk), each
    recentred on its own bounds and scaled by Roblox to its own size, so two meshes that meet along an edge do not
    round that edge to the same pixels: a one-pixel slit opens along every join, and with nothing behind a floor or a
    wall the bright void shows through it. The fix: wherever the border of one mesh meets the border of another in
    the same plane (their faces turned the same way), the first grows a lip from that edge, sloping under its
    neighbour (SEAL_OUT out, SEAL_DOWN behind the surface), in its own material; what shows in the slit is the lip.
    A height field cut into tiles (Piece.ground) has thousands of such joins and lays one backing sheet under itself
    instead.
    2026-11-15 (the user: the cracks in the maps' floors were "still not fixed"): a join between two floors in one
    plane was all that was sealed. A floor also meets the foot of every wall standing on it, at a right angle, and
    the two are separate meshes just the same: the same slit opens along the corner. So a floor's edge that lies along
    the bottom edge of an upright face at the floor's own height grows the same lip, out under the wall (`_wall_feet`).
    Returns how many lips were made."""
    def key(p):
        return (round(p[0], 3), round(p[1], 3), round(p[2], 3))

    borders = []  # per mesh: {(ka, kb): (a, b, normal, piece)}
    for name, pieces, mat in planned:
        edges = {}
        if _sealable(mat):
            for piece in pieces:
                for face in piece.faces:
                    pts = [piece.verts[i] for i in face]
                    n = cross(sub(pts[1], pts[0]), sub(pts[2], pts[0]))
                    length = math.sqrt(dot(n, n))
                    if length < 1e-9:
                        continue
                    n = scale(n, 1 / length)
                    for i in range(3):
                        a, b = pts[i], pts[(i + 1) % 3]
                        ka, kb = key(a), key(b)
                        if ka == kb:
                            continue
                        if (kb, ka) in edges:
                            del edges[(kb, ka)]  # (an inner edge: both its sides are in this mesh)
                        else:
                            edges[(ka, kb)] = (a, b, n, piece.ground)
        borders.append(edges)
    owners = {}  # (ka, kb) -> [mesh index]
    for m, edges in enumerate(borders):
        for e in edges:
            owners.setdefault(e, []).append(m)
    # (2026-11-15, the cracks "still" there: a join was only found where the two meshes' border edges were the same
    # edge, end for end. Where a long edge of one meets several short ones of the other along it (a T-junction: a
    # big slab beside tiles, a kerb, a run of steps) nothing matched and nothing was sealed. Border edges are now also
    # indexed by the line they lie on, and a join is any overlap of two of them running opposite ways.)
    on_line = {}  # line key -> [(mesh, lo, hi, direction sign, normal, ground)]
    for m, edges in enumerate(borders):
        for (ka, kb), (a, b, n, ground) in edges.items():
            lk, lo, hi = _line(a, b)
            if lk is not None:
                d = sub(b, a)
                sign = 1 if dot(d, (lk[0], lk[1], lk[2])) > 0 else -1
                on_line.setdefault(lk, []).append((m, lo, hi, sign, n, ground))

    def partner(m, a, b, n, ground, ka, kb):
        """The first other mesh whose border runs the other way along (part of) this edge, in the same plane."""
        for m2 in owners.get((kb, ka), ()):
            theirs = borders[m2][(kb, ka)]
            # (two tiles of a height field are backed by a sheet of their own instead: lobby/ground.py)
            if m2 != m and dot(theirs[2], n) > 0.9 and not (ground and theirs[3]):
                return m2
        lk, lo, hi = _line(a, b)
        if lk is None:
            return None
        d = sub(b, a)
        sign = 1 if dot(d, (lk[0], lk[1], lk[2])) > 0 else -1
        best = None
        for m2, lo2, hi2, sign2, n2, ground2 in on_line.get(lk, ()):
            if m2 == m or sign2 == sign or dot(n2, n) <= 0.9 or (ground and ground2):
                continue
            if min(hi, hi2) - max(lo, lo2) > 0.05 and (best is None or m2 > best):
                best = m2
        return best

    count = 0
    lips = [None] * len(planned)
    sealed = set()  # (m, ka, kb) edges given a lip by the joins in one plane
    for m, (name, pieces, mat) in enumerate(planned):
        tile = matlib.tile_size(mat)
        lip = None
        for (ka, kb), (a, b, n, ground) in borders[m].items():
            # the neighbour's border runs the other way along the same edge (or along part of it)
            other = partner(m, a, b, n, ground, ka, kb)
            if other is None or other < m:
                continue  # (one lip a join: the earlier mesh's)
            along = sub(b, a)
            out = cross(along, n)  # (in the surface's plane, away from this mesh's own face)
            length = math.sqrt(dot(out, out))
            if length < 1e-9:
                continue
            out = scale(out, SEAL_OUT / length)
            down = scale(n, -SEAL_DOWN)
            a2, b2 = add(add(a, out), down), add(add(b, out), down)
            if lip is None:
                lip = Piece()
            base = len(lip.verts)
            quad = [a, a2, b2, b]
            lip.verts.extend(quad)
            uv = planar_uvs(quad, tile)
            for i, j, k in ((0, 1, 2), (0, 2, 3)):
                lip.faces.append((base + i, base + j, base + k))
                lip.uvs.append((uv[i], uv[j], uv[k]))
            count += 1
            sealed.add((m, ka, kb))
        lips[m] = lip
    feet = _wall_feet(planned, borders, owners, lips, sealed)
    for m, (name, pieces, mat) in enumerate(planned):
        if lips[m] is not None:
            lips[m].centre = pieces[0].centre
            pieces.append(lips[m])
    seal.feet = feet
    return count + feet


def _line(a, b):
    """The line a segment lies on, as a key (its direction one way round, the foot of the perpendicular from the
    origin), and where along that line the segment runs (lo, hi)."""
    d = sub(b, a)
    length = math.sqrt(dot(d, d))
    if length < 1e-4:
        return None, 0.0, 0.0
    d = scale(d, 1 / length)
    for c in d:
        if abs(c) > 1e-6:
            if c < 0:
                d = scale(d, -1)
            break
    ta, tb = dot(a, d), dot(b, d)
    foot = sub(a, scale(d, ta))
    key = (round(d[0], 3), round(d[1], 3), round(d[2], 3), round(foot[0], 2), round(foot[1], 2), round(foot[2], 2))
    return key, min(ta, tb), max(ta, tb)


def _wall_feet(planned, borders, owners, lips, sealed):
    """Lips under the corners where a floor meets the foot of a wall (seal: why). The bottom edge of every upright
    face is indexed by its line; a floor's border edge (facing up, opaque, not already sealed in its own plane) that
    overlaps one on the same line grows a lip out under the wall. Returns how many."""
    walls = {}
    tops = {}  # (2026-11-15) the TOP edges of upright faces: a riser's, a kerb's, a platform's side
    for name, pieces, mat in planned:
        if not _sealable(mat):
            continue  # (glass, water and alpha sheets: a lip behind them would be seen through them)
        for piece in pieces:
            for face in piece.faces:
                pts = [piece.verts[i] for i in face]
                n = cross(sub(pts[1], pts[0]), sub(pts[2], pts[0]))
                length = math.sqrt(dot(n, n))
                if length < 1e-9 or abs(n[1] / length) > 0.15:
                    continue
                low = min(q[1] for q in pts)
                high = max(q[1] for q in pts)
                for i in range(3):
                    a, b = pts[i], pts[(i + 1) % 3]
                    if abs(a[1] - low) < 1e-3 and abs(b[1] - low) < 1e-3:
                        key, lo, hi = _line(a, b)
                        if key is not None:
                            walls.setdefault(key, []).append((lo, hi))
                    if abs(a[1] - high) < 1e-3 and abs(b[1] - high) < 1e-3:
                        key, lo, hi = _line(a, b)
                        if key is not None:
                            tops.setdefault(key, []).append((lo, hi))
    count = 0
    for m, (name, pieces, mat) in enumerate(planned):
        tile = matlib.tile_size(mat)
        for (ka, kb), (a, b, n, ground) in borders[m].items():
            if ground or n[1] < 0.9 or (m, ka, kb) in sealed:
                continue
            key, lo, hi = _line(a, b)
            spans = walls.get(key) if key is not None else None
            inward = False
            if not spans or not any(min(hi, h) - max(lo, l) > 0.05 for l, h in spans):
                # (not at a wall's foot: maybe the nose of a step, the edge of a kerb or a platform, where the floor's
                # edge runs along the top of an upright face below it; the slit there looks into the hollow under
                # the floor, so the lip goes down and IN, under the floor and behind that face, never out over it)
                spans = tops.get(key) if key is not None else None
                if not spans or not any(min(hi, h) - max(lo, l) > 0.05 for l, h in spans):
                    continue
                inward = True
            along = sub(b, a)
            out = cross(along, n)
            length = math.sqrt(dot(out, out))
            if length < 1e-9:
                continue
            out = scale(out, (-0.12 if inward else SEAL_OUT) / length)
            down = scale(n, -(0.3 if inward else SEAL_DOWN))
            a2, b2 = add(add(a, out), down), add(add(b, out), down)
            if lips[m] is None:
                lips[m] = Piece()
            lip = lips[m]
            base = len(lip.verts)
            quad = [a, a2, b2, b]
            lip.verts.extend(quad)
            uv = planar_uvs(quad, tile)
            # (an inward lip is seen through the slit from in front and from above alike: both its sides)
            for i, j, k in ((0, 1, 2), (0, 2, 3)) + (((0, 2, 1), (0, 3, 2)) if inward else ()):
                lip.faces.append((base + i, base + j, base + k))
                lip.uvs.append((uv[i], uv[j], uv[k]))
            count += 1
    return count


def planar_uvs(points, tile):
    """UVs for a flat face, projected on the world plane it faces most."""
    n = [0.0, 0.0, 0.0]
    for i, p in enumerate(points):
        q = points[(i + 1) % len(points)]
        n[0] += (p[1] - q[1]) * (p[2] + q[2])
        n[1] += (p[2] - q[2]) * (p[0] + q[0])
        n[2] += (p[0] - q[0]) * (p[1] + q[1])
    ax, ay, az = abs(n[0]), abs(n[1]), abs(n[2])
    uvs = []
    for x, y, z in points:
        if ay >= ax and ay >= az:
            uv = (x, -z if n[1] > 0 else z)
        elif ax >= az:
            uv = (-z if n[0] > 0 else z, y)
        else:
            uv = (x if n[2] > 0 else -x, y)
        uvs.append((uv[0] / tile, uv[1] / tile))
    return uvs


def build_mesh(name, pieces, mat, collection):
    """One Blender mesh object from pieces, converted to Blender space (x -> -x, y <-> z)."""
    verts, faces, uvs, smooth, normals = [], [], [], [], []
    for piece in pieces:
        base = len(verts)
        verts.extend((-x, z, y) for x, y, z in piece.verts)
        faces.extend(tuple(base + i for i in f) for f in piece.faces)
        uvs.extend(uv for face in piece.uvs for uv in face)
        smooth.extend([piece.smooth] * len(piece.faces))
        given = getattr(piece, "normals", None)
        normals.extend((-x, z, y) for x, y, z in given) if given else normals.extend([(0.0, 0.0, 0.0)] * len(piece.verts))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    flat = [c for uv in uvs for c in uv]
    layer.data.foreach_set("uv", flat)
    mesh.validate(clean_customdata=False)
    mesh.update()
    if any(smooth):
        mesh.polygons.foreach_set("use_smooth", smooth)
        _keep_creases(mesh, SMOOTH_ANGLE)
        if any(n != (0.0, 0.0, 0.0) for n in normals):
            # (zero normals keep the ones the faces give)
            mesh.normals_split_custom_set_from_vertices(normals)
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(matlib.material(mat, _IMAGES.get("images")))
    collection.objects.link(obj)
    # The object's origin at the middle of its bounds (the importer centres meshes anyway).
    xs = [v[0] for v in verts]
    ys = [v[1] for v in verts]
    zs = [v[2] for v in verts]
    mid = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2)
    mesh.transform(__import__("mathutils").Matrix.Translation((-mid[0], -mid[1], -mid[2])))
    obj.location = mid
    return obj


def _keep_creases(mesh, angle):
    """Edges sharper than `angle` (degrees), and every edge of a flat face, stay sharp."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(mesh)
    limit = math.radians(angle)
    for edge in bm.edges:
        faces = edge.link_faces
        if len(faces) != 2 or not (faces[0].smooth and faces[1].smooth) or edge.calc_face_angle(0) > limit:
            edge.smooth = False
    bm.to_mesh(mesh)
    bm.free()


_IMAGES = {}


def use_images(images):
    """Textures for textured materials (from matlib.make_textures)."""
    _IMAGES["images"] = images
