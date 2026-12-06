# The church of Sainte-Aubine (src/levels/war.js, "church with its tower"), as the bombing of the night left it: a Norman
# country church of the Bessin. A Romanesque nave of small coursed limestone with dressed stone at the corners, flat
# buttresses with a set-off, a string under small round-headed windows of leaded glass, a side door of two orders of arches
# on shafts (the outer one cut in saw teeth), a lancet of the 13th century left standing in the flat chevet, a corbel table
# where a wall still reaches the eaves; the tower with its strings, its doorway, its slit, and what is left of the belfry:
# the four corner piers, the springing of the arches of the paired openings, the corbels under the saddleback roof.
# The plan is the game's, whose colliders stay in use: the breaches, the doors, the heights of every stump of wall.
# The roofs are gone (the game has none: the church burnt), so there is no slate here and no cross on the gable.
# Origin: the middle of the nave, at the height the game calls y (0.3 m under the ground there, 0.36 m under the floor);
# x to the east, y up, +z to the south (the tower), -z to the chevet (the altar). Not turned.
import math, random
from mathutils import Vector
from lib import Soup
from town import lin, face, bar, prism, finish
from arms import tube
from landmark import block

CH, LC, YB, T = 0.3, 0.42, -0.9, 0.6            # the height of a course, the length of a stone, the foot of the walls, their thickness
TILE = 2.4                                      # the stone texture has eight rows: one to a course
STONE, INNER, DRESS, CORE, MOSS = 0xc2b8a2, 0xcbc2ae, 0xc9bfa8, 0xa89f8c, 0x6c7850
FIRE = (1.5, 1.0, -1.0)                         # the fire that still burns in the nave
UP = Vector((0, 1, 0))
rnd = random.Random(1944)


def h2(i, j, s=0):
    n = (i * 374761393 + j * 668265263 + s * 362437) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def vnoise(x, y, s=0):
    ix, iy = math.floor(x), math.floor(y); fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = h2(ix, iy, s), h2(ix + 1, iy, s), h2(ix, iy + 1, s), h2(ix + 1, iy + 1, s)
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy


def weather(p, base, inside=False, k=1.0):
    """The colour of stone at p: stained by the rain, dark and green at the foot outside, sooted near the fire inside."""
    x, y, z = p
    n, n2 = vnoise((x + z) * 0.45, y * 0.6, 3), vnoise(x * 1.7 - z * 1.3, y * 1.9, 5)
    k *= 0.84 + 0.22 * n + 0.1 * (n2 - 0.5)
    c = base
    if inside:
        d = math.sqrt((x - FIRE[0]) ** 2 + (y - FIRE[1]) ** 2 * 0.3 + (z - FIRE[2]) ** 2)
        k *= 1 - 0.5 * max(0.0, 1 - d / 7.5) * (0.55 + 0.45 * n)
    else:
        foot = max(0.0, min(1.0, 1 - (y - 0.37 - 0.03 * x) / 1.6))
        m = 0.55 * foot * foot * (0.4 + 0.6 * n2)
        c = tuple(c[i] + (lin(MOSS)[i] - c[i]) * m for i in range(3))
        k *= 1 - 0.3 * foot
    return tuple(min(1.0, v * k) for v in c)


out_t = lambda p: weather(p, lin(STONE))
in_t = lambda p: weather(p, lin(INNER), True)
core_t = lambda p: weather(p, lin(CORE), False, 0.9 + 0.2 * h2(int(p[0] * 7), int(p[2] * 7), int(p[1] * 5)))
def dress(p, k=None, inside=False):
    """One dressed stone: its own shade of the pale limestone."""
    return weather(p, lin(DRESS, (0.9 + 0.2 * rnd.random()) if k is None else k), inside)


def quadN(S, mat, a, b, c, d, want, col, uv=None):
    """A quad that looks towards `want`."""
    P = [Vector(p) for p in (a, b, c, d)]
    uv = list(uv) if uv else [(0, 0), (0.3, 0), (0.3, 0.3), (0, 0.3)]
    if ((P[1] - P[0]).cross(P[2] - P[0]) + (P[2] - P[0]).cross(P[3] - P[0])).dot(Vector(want)) < 0: P.reverse(); uv.reverse()
    S.add([tuple(p) for p in P], [(0, 1, 2, 3)], tint=col, mat=mat, uv=[uv], auto=False)


def triN(S, mat, a, b, c, want, col, uv=None):
    P = [Vector(p) for p in (a, b, c)]
    uv = list(uv) if uv else [(0, 0), (0.3, 0), (0.15, 0.3)]
    if (P[1] - P[0]).cross(P[2] - P[0]).dot(Vector(want)) < 0: P.reverse(); uv.reverse()
    S.add([tuple(p) for p in P], [(0, 1, 2)], tint=col, mat=mat, uv=[uv], auto=False)


def rectN(S, mat, p0, du, dv, want, col, step=1.3, tile=TILE, uo=0.0, vo=0.0):
    """town.face, turned to look towards `want`."""
    p0, du, dv = Vector(p0), Vector(du), Vector(dv)
    if du.cross(dv).dot(Vector(want)) < 0: p0 = p0 + du; du = -du
    face(S, mat, p0, du, dv, col, step=step, tile=tile, uo=uo, vo=vo)


def cut2(a, b, y0, y1, holes):
    """The rectangle [a, b] x [y0, y1] without the holes (c0, c1, ya, yb): a list of rectangles."""
    hs = [h for h in holes if h[1] > a + 1e-6 and h[0] < b - 1e-6 and h[3] > y0 + 1e-6 and h[2] < y1 - 1e-6]
    if not hs: return [(a, b, y0, y1)]
    xs = sorted({a, b} | {min(max(h[k], a), b) for h in hs for k in (0, 1)})
    ys = sorted({y0, y1} | {min(max(h[k], y0), y1) for h in hs for k in (2, 3)})
    out = []
    for ya, yb in zip(ys, ys[1:]):
        if yb - ya < 1e-5: continue
        run = None
        for xa, xb in zip(xs, xs[1:]):
            if xb - xa < 1e-5: continue
            mx, my = (xa + xb) / 2, (ya + yb) / 2
            if any(h[0] < mx < h[1] and h[2] < my < h[3] for h in hs):
                if run: out.append(run); run = None
            elif run: run = (run[0], xb, ya, yb)
            else: run = (xa, xb, ya, yb)
        if run: out.append(run)
    return out


def minus(A, B):
    """The intervals of A without those of B."""
    out = []
    for (a, b) in A:
        cur = a
        for (c, d) in sorted(B):
            if d <= cur + 1e-9 or c >= b - 1e-9: continue
            if c > cur + 1e-9: out.append((cur, c))
            cur = max(cur, d)
        if b > cur + 1e-9: out.append((cur, b))
    return out


def arch(cc, ys, hw, kind='round', n=10):
    """Points (c, y) along an arch from its left springing to its right one: round, or pointed (struck from the springings)."""
    if kind == 'round':
        return [(cc - hw * math.cos(math.pi * i / n), ys + hw * math.sin(math.pi * i / n)) for i in range(n + 1)]
    R, m = 2 * hw, n // 2
    left = [(cc + hw - R * math.cos(math.pi / 3 * i / m), ys + R * math.sin(math.pi / 3 * i / m)) for i in range(m + 1)]
    return left + [(2 * cc - c, y) for (c, y) in reversed(left[:-1])]


# Where a dressed stone lies on the face of a wall, the wall's own face is left out (a face hidden under a stone would
# only darken its neighbours when the shade is baked). The planes are the world's: ('x', pos) is the plane x = pos.
HOLES = {}
def cover(axis, pos, a0, a1, y0, y1): HOLES.setdefault((axis, round(pos, 3)), []).append((min(a0, a1), max(a0, a1), y0, y1))
def holes(axis, pos): return HOLES.get((axis, round(pos, 3)), [])


class Wall:
    """One straight wall of the plan, in courses. It runs along `axis` ('x' or 'z') from c0 to c1; its outer face lies at
    pos and looks towards `out` (+1 or -1) on the other axis; d is the depth behind that face (negative: standing proud).
    prof: (ca, cb, top, rag): what stands, as the game's colliders have it; rag: how many courses the bombing may have
    taken off the top. A stone that would stand across a break is gone, so every broken edge is toothed."""

    def __init__(self, axis, pos, out, c0, c1, t=T, base=YB, seed=0, under=False):
        self.axis, self.pos, self.out, self.c0, self.c1, self.t, self.base, self.seed, self.under = axis, pos, out, c0, c1, t, base, seed, under
        self.n = Vector((out, 0, 0)) if axis == 'z' else Vector((0, 0, out))
        self.e = Vector((0, 0, 1)) if axis == 'z' else Vector((1, 0, 0))
        self.prof, self.keep, self.clean = [], [], []

    def P(self, c, y, d=0.0):
        return (self.pos - self.out * d, y, c) if self.axis == 'z' else (c, y, self.pos - self.out * d)

    def plane(self, d=0.0): return ('x' if self.axis == 'z' else 'z'), self.pos - self.out * d
    def cover(self, ca, cb, y0, y1, d=0.0): cover(*self.plane(d), ca, cb, y0, y1)

    def hat(self, c):
        h = self.base
        for (a, b, H, _) in self.prof:
            if a - 1e-9 <= c <= b + 1e-9: h = max(h, H)
        return h

    def eff(self, c):
        best = None
        for q in self.prof:
            if q[0] - 1e-9 <= c <= q[1] + 1e-9 and (best is None or q[2] > best[2]): best = q
        if best is None: return self.base
        a, b, H, rag = best
        if rag:
            r = h2(math.floor((c - self.c0) / LC), self.seed, 11)
            e = min(rag, 0 if r < 0.5 else 1 if r < 0.86 else 2)
            if b - a > 1.3:
                for end, side in ((a, -1), (b, 1)):
                    if abs(end - (self.c0 if side < 0 else self.c1)) < 1e-6 or any(abs(end - q) < 1e-6 for q in self.clean): continue
                    if self.hat(end + side * 0.05) > H - 0.55: continue
                    d = abs(c - end)
                    e += 2 if d < 0.3 else 1 if d < 0.75 else 0
            H -= CH * e
        for (a2, b2, ymin) in self.keep:
            if a2 - 1e-9 <= c <= b2 + 1e-9: H = max(H, min(best[2], ymin))
        return H

    def course(self, k):
        """Where the course k stands: a list of [a, b]."""
        y1 = self.base + (k + 1) * CH
        marks = sorted({self.c0, self.c1} | {q for q in self.clean if self.c0 < q < self.c1})
        out = []
        for m0, m1 in zip(marks, marks[1:]):
            b0 = self.c0 - (LC / 2 if k % 2 else 0.0)
            j = math.floor((m0 - b0) / LC)
            while b0 + j * LC < m1 - 1e-9:
                a, b = max(m0, b0 + j * LC), min(m1, b0 + (j + 1) * LC); j += 1
                if b - a < 1e-6: continue
                if y1 <= min(self.eff(a + 1e-4), self.eff((a + b) / 2), self.eff(b - 1e-4)) + 1e-6:
                    if out and abs(out[-1][1] - a) < 1e-9: out[-1][1] = b
                    else: out.append([a, b])
        return out

    # ---- faces ----
    def rect(self, S, mat, ca, cb, y0, y1, d, facing, col, step=1.3, tile=TILE):
        """A piece of the wall's face at depth d, seen from outside (facing 1) or from inside (-1)."""
        p0, du, dv = Vector(self.P(ca, y0, d)), self.e * (cb - ca), UP * (y1 - y0)
        sg = 1 if du.cross(dv).dot(self.n * facing) >= 0 else -1
        if sg < 0: p0 = p0 + du; du = -du
        face(S, mat, p0, du, dv, col, step=step, tile=tile, uo=sg * (ca if sg > 0 else cb) / tile, vo=y0 / tile)

    def cross(self, S, mat, c, sgn, y0, y1, d0, d1, col, cut=True, step=1.3):
        """A face across the wall at c (a jamb, a broken end), looking towards sgn along the wall."""
        x0, x1 = sorted((self.pos - self.out * d0, self.pos - self.out * d1))
        for (xa, xb, ya, yb) in (cut2(x0, x1, y0, y1, holes(self.axis, c)) if cut else [(x0, x1, y0, y1)]):
            p0 = (xa, ya, c) if self.axis == 'z' else (c, ya, xa)
            du = Vector((xb - xa, 0, 0)) if self.axis == 'z' else Vector((0, 0, xb - xa))
            rectN(S, mat, p0, du, UP * (yb - ya), self.e * sgn, col, step=step, uo=xa / TILE, vo=ya / TILE)

    def flat(self, S, mat, ca, cb, d0, d1, y, up, col, step=1.3, tile=TILE):
        """A level face: the top of a wall, a sill (up 1), a soffit (up -1)."""
        p0 = Vector(self.P(ca, y, d0))
        rectN(S, mat, p0, self.e * (cb - ca), Vector(self.P(ca, y, d1)) - p0, UP * up, col, step=step, tile=tile, uo=ca / tile, vo=d0 / tile)

    def box(self, S, mat, ca, cb, y0, y1, d0, d1, col, tile=2.0):
        block(S, mat, self.P(ca, y0, d0), self.P(cb, y1, d1), col, tile=tile)

    def uv(self, c, y): return (c / TILE, y / TILE)

    def spandrel(self, S, mat, pts, top, d, facing, col):
        """The face between an arch and the level `top` above it."""
        for (c0, y0), (c1, y1) in zip(pts, pts[1:]):
            if top - min(y0, y1) < 1e-4: continue
            quadN(S, mat, self.P(c0, y0, d), self.P(c1, y1, d), self.P(c1, top, d), self.P(c0, top, d), self.n * facing, col,
                  uv=[self.uv(c0, y0), self.uv(c1, y1), self.uv(c1, top), self.uv(c0, top)])

    def disc(self, S, mat, pts, d, facing, col):
        """The face inside an arch, above its springing."""
        cc, ys = (pts[0][0] + pts[-1][0]) / 2, pts[0][1]
        for (c0, y0), (c1, y1) in zip(pts, pts[1:]):
            triN(S, mat, self.P(cc, ys, d), self.P(c0, y0, d), self.P(c1, y1, d), self.n * facing, col, uv=[self.uv(cc, ys), self.uv(c0, y0), self.uv(c1, y1)])

    def loft(self, S, mat, A, dA, B, dB, centre, col, closed=False):
        """A skin between two outlines at two depths, looking at the middle of the opening (a reveal, a soffit)."""
        n = len(A); cen = Vector(self.P(centre[0], centre[1], (dA + dB) / 2))
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            q = [self.P(A[i][0], A[i][1], dA), self.P(A[j][0], A[j][1], dA), self.P(B[j][0], B[j][1], dB), self.P(B[i][0], B[i][1], dB)]
            mid = sum((Vector(p) for p in q), Vector()) / 4
            quadN(S, mat, q[0], q[1], q[2], q[3], cen - mid, col, uv=[(0, 0), (0.15, 0), (0.15, 0.2), (0, 0.2)])

    def ring(self, S, mat, A, B, d0, d1, col):
        """The stones of an arch between the curves A (inside) and B (outside)."""
        for i in range(len(A) - 1):
            pts = [self.P(c, y, d) for d in (d0, d1) for (c, y) in (A[i], B[i], B[i + 1], A[i + 1])]
            prism(S, mat, pts, col(pts[0]) if callable(col) else col)

    # ---- the masonry ----
    def build(self, S):
        t, base = self.t, self.base
        n = int(math.floor((max(q[2] for q in self.prof) - base) / CH + 1e-6))
        rows = [self.course(k) for k in range(n)]
        ho, hi = holes(*self.plane(0.0)), holes(*self.plane(t))
        for k, iv in enumerate(rows):
            y0, y1 = base + k * CH, base + (k + 1) * CH
            for (a, b) in iv:
                for (ca, cb, ya, yb) in cut2(a, b, y0, y1, ho): self.rect(S, 'stone', ca, cb, ya, yb, 0.0, 1, out_t)
                for (ca, cb, ya, yb) in cut2(a, b, y0, y1, hi): self.rect(S, 'stone', ca, cb, ya, yb, t, -1, in_t)
                for end, sg in ((a, -1), (b, 1)):
                    at_end = abs(end - (self.c0 if sg < 0 else self.c1)) < 1e-6
                    self.cross(S, 'stone', end, sg, y0, y1, 0.0, t, out_t if at_end else core_t)
            for (a, b) in minus(iv, rows[k + 1] if k + 1 < n else []): self.flat(S, 'stone', a, b, 0.0, t, y1, 1, core_t)
            if k or self.under:
                for (a, b) in minus(iv, rows[k - 1] if k else []): self.flat(S, 'stone', a, b, 0.0, t, y0, -1, core_t)


def build():
    S, T_ = Soup(), Soup(); T_.plain = S
    HOLES.clear()
    Tb = lambda y: T_ if y < 4.3 else S                       # what a walker comes close to has its edges planed

    # ---- the plan, as the game's colliders have it (heights rounded down to whole courses) -----------------------------
    nW = Wall('z', -4.5, -1, -8.4, 8.4, seed=1)
    nW.prof = [(-8.4, -6.6, 3.9, 1), (-6.6, -4.4, 0.3, 0), (-4.4, 8.4, 3.9, 1), (-1.0, 4.0, 6.9, 2), (7.4, 8.4, 7.5, 0)]
    nW.keep = [(-3.95, -2.05, 3.9), (-0.95, 0.95, 3.9), (2.05, 3.95, 3.9), (4.0, 8.0, 3.9)]
    nE = Wall('z', 4.5, 1, -8.4, 8.4, seed=2)
    nE.prof = [(-8.4, -3.7, 3.9, 1), (-3.7, -0.3, 0.3, 0), (-0.3, 8.4, 3.9, 1), (-8.0, -5.0, 5.1, 2), (2.5, 8.4, 6.3, 2), (-0.1, 1.3, 7.5, 0)]
    nE.keep = [(-6.95, -5.05, 3.9), (2.05, 3.95, 3.9), (5.05, 6.95, 3.9)]
    nN = Wall('x', -9.0, -1, -4.5, 4.5, seed=3)
    nN.prof = [(-4.5, 0.3, 3.9, 1), (0.3, 2.9, 0.3, 0), (2.9, 4.5, 3.9, 1), (-4.5, -3.9, 7.5, 1), (3.9, 4.5, 6.0, 1), (-3.0, -0.6, 8.1, 2)]
    nN.keep = [(-2.55, -1.05, 7.8)]
    nS = Wall('x', 9.0, 1, -4.5, 4.5, seed=4)
    nS.prof = [(-4.5, 4.5, 3.9, 1), (-4.5, -3.9, 7.5, 0)]
    nS.keep = [(-2.2, 2.2, 3.9)]
    tN = Wall('x', 8.8, -1, -2.6, 2.6, seed=5); tN.prof = [(-2.6, 2.6, 9.3, 0), (-1.4, 1.4, 9.9, 1)]; tN.clean = [-1.4, 1.4]
    tS = Wall('x', 14.0, 1, -2.6, 2.6, seed=6); tS.prof = [(-2.6, 2.6, 9.3, 0), (-1.4, 1.4, 10.5, 1)]; tS.clean = [-1.4, 1.4]
    tW = Wall('z', -2.6, -1, 9.4, 13.4, seed=7); tW.prof = [(9.4, 13.4, 9.3, 0), (10.0, 12.8, 10.2, 1)]; tW.clean = [10.0, 12.8]
    tE = Wall('z', 2.6, 1, 9.4, 13.4, seed=8); tE.prof = [(9.4, 13.4, 9.3, 0), (10.0, 12.8, 10.2, 1)]; tE.clean = [10.0, 12.8]
    pier = lambda px, out, c0, top, rag, seed: (lambda w: (w.prof.append((c0, c0 + 1.2, top, rag)), w)[1])(Wall('z', px, out, c0, c0 + 1.2, t=1.2, base=9.3, seed=seed, under=True))
    pNW, pSW, pNE, pSE = pier(-2.6, -1, 8.8, 12.9, 1, 9), pier(-2.6, -1, 12.8, 11.4, 1, 10), pier(2.6, 1, 8.8, 10.8, 1, 12), pier(2.6, 1, 12.8, 14.1, 0, 13)
    walls = [nW, nE, nN, nS, tN, tS, tW, tE, pNW, pSW, pNE, pSE]

    # ---- dressed stone -----------------------------------------------------------------------------------------------
    def quoins(X, Z, sx, sz, y0, y1, k=0):
        """Long and short stones up a corner: (X, Z), whose two faces look towards sx and sz."""
        y = y0
        while y < y1 - 1e-6:
            yt = min(y + CH, y1)
            lx, lz = (0.72, 0.42) if k % 2 else (0.42, 0.72)
            block(Tb(y), 'plaster', (X - sx * lx, y + 0.005, Z - sz * lz), (X + sx * 0.03, yt - 0.005, Z + sz * 0.03), dress((X, y, Z)))
            cover('x', X, Z - sz * lz, Z, y, yt); cover('z', Z, X - sx * lx, X, y, yt)
            y = yt; k += 1

    def string(W, ca, cb, y0, y1, pr):
        n = max(1, round((cb - ca) / 1.0)); L = (cb - ca) / n
        for i in range(n):
            a, b = ca + i * L, ca + (i + 1) * L
            W.box(Tb(y0), 'plaster', a + 0.004, b - 0.004, y0, y1, -pr, 0.05, dress(W.P((a + b) / 2, y0, 0)))
        W.cover(ca, cb, y0, y1)

    def plinth(W, ca, cb, pr=0.1, d0=0.0):
        """The foot of a wall: a course that stands out, its upper edge splayed."""
        W.rect(S, 'stone', ca, cb, -0.6, 0.75, d0 - pr, 1, out_t, step=1.0)
        n = max(1, round((cb - ca) / 1.0)); L = (cb - ca) / n
        for i in range(n):
            a, b = ca + i * L, ca + (i + 1) * L
            quadN(S, 'plaster', W.P(a, 0.75, d0 - pr), W.P(b, 0.75, d0 - pr), W.P(b, 0.9, d0), W.P(a, 0.9, d0), W.n + UP, dress(W.P((a + b) / 2, 0.8, 0)))
        for c, sg in ((ca, -1), (cb, 1)):
            W.cross(S, 'stone', c, sg, -0.6, 0.75, d0 - pr, d0, out_t, cut=False)
            triN(S, 'plaster', W.P(c, 0.75, d0 - pr), W.P(c, 0.75, d0), W.P(c, 0.9, d0), W.e * sg, dress(W.P(c, 0.8, 0), 0.95))
        if d0 == 0.0: W.cover(ca, cb, -0.9, 0.9)

    def buttress(W, cc, top):
        """A flat buttress, as the Norman builders made them: 80 cm wide, standing out a hand's breadth, less above its set-off."""
        col = lambda y: dress(W.P(cc, y, 0))
        W.box(T_, 'plaster', cc - 0.5, cc + 0.5, -0.6, 0.75, -0.38, 0.02, col(0.4))
        prism(T_, 'plaster', [W.P(cc + s * w, y, d) for (y, w, d0) in ((0.75, 0.5, -0.38), (0.9, 0.4, -0.28)) for (s, d) in ((-1, d0), (1, d0), (1, 0.02), (-1, 0.02))], col(0.8))
        y, k = 0.9, 0
        while y < top - 1e-6:
            yt = min(y + CH, top)
            if abs(y - 2.4) < 1e-6:                                   # the set-off
                prism(T_, 'plaster', [W.P(cc + s * 0.41, yy, d) for (yy, d0) in ((2.4, -0.3), (2.7, -0.14)) for (s, d) in ((-1, d0), (1, d0), (1, 0.02), (-1, 0.02))], col(y))
            else:
                pr = 0.28 if y < 2.4 else 0.14
                cuts = [-0.4, 0.4] if k % 2 else [-0.4, 0.12 if k % 4 else -0.12, 0.4]
                for a, b in zip(cuts, cuts[1:]): W.box(Tb(y), 'plaster', cc + a + 0.004, cc + b - 0.004, y + 0.004, yt - 0.004, -pr, 0.02, col(y))
            y = yt; k += 1
        W.cover(cc - 0.4, cc + 0.4, 0.9, top)

    PAL = [0x27406e, 0x6e2222, 0x2a5a3a, 0x7a5a1e, 0x3a4a58, 0x4a3a5a]
    def glass(W, cc, y0, top, hw, d, facing, mat, k, seed):
        """Leaded glass: small quarries, a border of blue and red, most of the rest grey-green; a few are gone and stopped with rag."""
        nx, ny = max(3, round(2 * hw / 0.15)), max(4, round((top - y0) / 0.19))
        for j in range(ny):
            for i in range(nx):
                a, b, ya, yb = cc - hw + 2 * hw * i / nx, cc - hw + 2 * hw * (i + 1) / nx, y0 + (top - y0) * j / ny, y0 + (top - y0) * (j + 1) / ny
                r, r2 = h2(i, j, seed), h2(j, i, seed + 7)
                c = PAL[(i + j) % 2] if i in (0, nx - 1) or j == 0 else PAL[4 if r < 0.5 else 2 if r < 0.72 else 3 if r < 0.86 else 5]
                col = (0.004, 0.004, 0.005) if r2 > 0.93 else lin(c, k * (0.55 + 0.9 * r2))
                quadN(S, mat, W.P(a, ya, d), W.P(b, ya, d), W.P(b, yb, d), W.P(a, yb, d), W.n * facing, col)

    def window(W, cc, y0, ys, w, kind='round', n=10, sill=False, seed=0):
        """A window in a wall that the game keeps solid: its light is leaded glass, 20 cm behind the face; inside, the splay."""
        hw, t, dg = w / 2, W.t, 0.2
        R = hw + 0.22
        A0, A1, A2 = arch(cc, ys, hw, kind, n), arch(cc, ys, R, kind, n), arch(cc, ys, R + 0.06, kind, n)
        top1 = max(y for _, y in A1)
        TT = Tb(y0)
        W.ring(TT, 'plaster', A0, A1, -0.025, 0.06, dress)                                  # the stones of the arch, and a hood over them
        W.ring(S, 'plaster', A1, A2, -0.07, 0.0, lambda p: dress(p, 1.05))
        W.spandrel(S, 'stone', A1, top1, 0.0, 1, out_t)
        W.cover(cc - R, cc + R, ys, top1); W.cover(cc - hw, cc + hw, y0, ys)
        nj = max(1, round((ys - y0) / CH)); hj = (ys - y0) / nj
        for k in range(nj):                                                                 # the jambs: long and short
            for sd in (-1, 1):
                wj = 0.46 if (k + (sd > 0)) % 2 else 0.3
                a, b = sorted((cc + sd * hw, cc + sd * (hw + wj)))
                W.box(TT, 'plaster', a, b, y0 + k * hj + 0.004, y0 + (k + 1) * hj - 0.004, -0.025, 0.06, dress(W.P(a, y0 + k * hj, 0)))
                W.cover(a, b, y0 + k * hj, y0 + (k + 1) * hj)
        if sill:
            W.box(TT, 'plaster', cc - hw - 0.4, cc + hw + 0.4, y0 - 0.16, y0, -0.07, 0.06, dress(W.P(cc, y0, 0)))
            W.cover(cc - hw - 0.4, cc + hw + 0.4, y0 - 0.16, y0)
        g0 = [(cc - hw + 0.05, y0 + 0.08)] + arch(cc, ys, hw - 0.05, kind, n) + [(cc + hw - 0.05, y0 + 0.08)]      # the light itself
        W.loft(S, 'plaster', [(cc - hw, y0)] + A0 + [(cc + hw, y0)], 0.0, g0, dg, (cc, (y0 + ys) / 2), lambda p: dress(p, 0.95), closed=True)
        gt = max(y for _, y in g0)
        glass(W, cc, y0, gt + 0.02, hw, dg - 0.005, 1, 'flat', 0.3, seed)
        for yy in [y0 + 0.08 + (gt - y0) * f for f in ((0.3, 0.62) if gt - y0 < 2 else (0.18, 0.4, 0.62, 0.84))]:   # the iron bars the panels are tied to
            W.box(S, 'metal', cc - hw, cc + hw, yy, yy + 0.022, dg - 0.03, dg - 0.008, lin(0x1a1a1c))
        hwi, yi0 = hw + 0.25, y0 - 0.35                                                    # inside: the embrasure widens and its sill falls
        B0 = arch(cc, ys, hwi, kind, n); topi = max(y for _, y in B0)
        W.cover(cc - hwi, cc + hwi, yi0, topi, d=t)
        W.spandrel(S, 'stone', B0, topi, t, -1, in_t)
        W.loft(S, 'plaster', [(cc - hwi, yi0)] + B0 + [(cc + hwi, yi0)], t, g0, dg + 0.02, (cc, (y0 + ys) / 2), lambda p: dress(p, 1.0, True), closed=True)
        glass(W, cc, y0, gt + 0.02, hw, dg + 0.012, -1, 'glow', 0.06, seed)                 # the first grey of the day in the glass

    def doorway(W, cc, hw, y0, ys, n=12, R=0.24, sill=0.0, ext=0.0):
        """A round-headed opening through a wall where the game has a square one of the same width and height: plain jambs, a ring of stones."""
        t = W.t; top = ys + hw
        A0, A1 = arch(cc, ys, hw, 'round', n), arch(cc, ys, hw + R, 'round', n)
        for d in (0.0, t): W.cover(cc - hw, cc + hw, y0, top, d=d)
        W.cover(cc - hw - R, cc + hw + R, ys, top + R)
        W.ring(Tb(ys), 'plaster', A0, A1, -0.025, 0.2, dress)
        W.spandrel(S, 'stone', A1, top + R, 0.0, 1, out_t)
        W.spandrel(S, 'stone', A0, top, t, -1, in_t)
        W.loft(S, 'plaster', A0, 0.2, A0, t, (cc, ys), lambda p: dress(p, 0.92))
        nj = max(1, round((ys - y0) / CH)); hj = (ys - y0) / nj
        for k in range(nj):
            for sd in (-1, 1):
                wj = 0.5 if (k + (sd > 0)) % 2 else 0.3
                a, b = sorted((cc + sd * hw, cc + sd * (hw + wj)))
                W.box(Tb(y0), 'plaster', a, b, y0 + k * hj + 0.004, y0 + (k + 1) * hj - 0.004, -0.025, 0.2, dress(W.P(a, y0 + k * hj, 0)))
                W.cover(a, b, y0 + k * hj, y0 + (k + 1) * hj)
        for sd in (-1, 1): W.cross(S, 'stone', cc + sd * hw, -sd, y0, ys, 0.2, t, out_t, cut=False)
        W.flat(S, 'stone', cc - hw, cc + hw, 0.0, t, y0, 1, core_t if not sill else out_t)
        if sill: W.box(Tb(y0), 'plaster', cc - hw - ext, cc + hw + ext, y0 - sill, y0 + 0.012, -0.06 if ext else 0.0, 0.25, dress(W.P(cc, y0, 0)))

    def column(W, c, d, y0, y1):
        """A small shaft with its base and its cushion capital (the abacus above belongs to the impost)."""
        x, _, z = W.P(c, 0, d); col = dress((x, 1.2, z), 1.04)
        block(T_, 'plaster', (x - 0.125, y0, z - 0.125), (x + 0.125, y0 + 0.09, z + 0.125), col)
        tube(S, [(x, y0 + yy, z) for yy in (0.09, 0.13, 0.16, 0.2, 0.24)], [0.125, 0.125, 0.1, 0.112, 0.088], segs=14, up=(0, 0, 1), col=col, mat='plaster', caps=(False, False))
        tube(S, [(x, y0 + 0.24, z), (x, (y0 + y1) / 2, z), (x, y1 - 0.2, z)], 0.085, segs=14, up=(0, 0, 1), col=col, mat='plaster', caps=(False, False))
        tube(S, [(x, y1 - yy, z) for yy in (0.2, 0.17, 0.12, 0.05, 0.0)], [0.085, 0.1, 0.102, 0.125, 0.14], segs=14, n=2.6, up=(0, 0, 1), col=col, mat='plaster', caps=(False, False))

    def portal(W, cc):
        """The side door: a frontispiece 14 cm proud of the wall, two orders of arches on shafts, the outer one cut in saw teeth."""
        F, t, ys = -0.14, W.t, 2.3
        W.cover(cc - 1.9, cc + 1.9, -0.9, 3.9)
        W.cover(cc - 1.24, cc + 1.24, 0.3, 2.3, d=t); W.cover(cc - 1.0, cc + 1.0, 0.3, 3.3, d=t)
        for sd in (-1, 1):
            q = lambda v0, v1: sorted((cc + sd * v0, cc + sd * v1))
            plinth(W, *q(1.44, 1.9), d0=F)
            for k in range(5):                                                                # the pier beside the arch, the two steps of the jamb
                y = 0.3 + k * 0.38
                for (v0, v1, da, db) in ((1.44, 1.9, F, 0.1), (1.22, 1.44, 0.08, 0.34), (1.0, 1.22, 0.30, t)):
                    a, b = q(v0, v1)
                    W.box(T_, 'plaster', a + 0.003, b - 0.003, y + 0.003, y + 0.377, da, db, dress(W.P(a, y, 0)))
            for (v0, v1, da, db) in ((1.46, 1.92, F - 0.03, 0.1), (1.2, 1.46, -0.16, 0.34), (0.98, 1.2, 0.06, t)):      # the impost
                a, b = q(v0, v1)
                W.box(T_, 'plaster', a, b, 2.2, ys, da, db, dress(W.P(a, 2.2, 0), 1.06))
            for k in range(5):                                                                # the pier goes on above the impost
                y = ys + k * 0.32
                a, b = q(1.44, 1.9)
                W.box(T_, 'plaster', a + 0.003, b - 0.003, y + 0.003, y + 0.317, F, 0.05, dress(W.P(a, y, 0)))
            column(W, cc + sd * 1.33, -0.03, 0.31, 2.2); column(W, cc + sd * 1.11, 0.19, 0.31, 2.2)
        A10, A12, A14, A15 = (arch(cc, ys, r, 'round', 14) for r in (1.0, 1.22, 1.44, 1.52))
        W.ring(T_, 'plaster', A12, A14, F, 0.08, dress)                                        # the outer order, the inner one
        W.ring(T_, 'plaster', A10, A12, 0.08, 0.30, dress)
        W.ring(S, 'plaster', A14, A15, F - 0.05, F + 0.02, lambda p: dress(p, 1.06))            # a hood
        W.spandrel(S, 'plaster', A14, 3.9, F, 1, lambda p: dress(p, 0.98))
        W.loft(S, 'plaster', A10, 0.30, A10, t, (cc, ys), lambda p: dress(p, 0.95, True))        # the soffit behind the orders, and the wall over the door seen from the nave
        W.spandrel(S, 'stone', A10, 3.3, t, -1, in_t)
        N = 26                                                                                  # saw teeth round the outer order
        for i in range(N):
            a0, a1 = math.pi * i / N, math.pi * (i + 1) / N; am = (a0 + a1) / 2
            tri = [(cc - 1.25 * math.cos(a0), ys + 1.25 * math.sin(a0)), (cc - 1.25 * math.cos(a1), ys + 1.25 * math.sin(a1)), (cc - 1.41 * math.cos(am), ys + 1.41 * math.sin(am))]
            S.add([W.P(c, y, d) for d in (F - 0.04, F + 0.01) for (c, y) in tri], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], tint=dress(W.P(tri[2][0], tri[2][1], 0), 1.08), mat='plaster',
                  uv=[[(0, 0), (0.1, 0), (0.05, 0.1)]] * 2 + [[(0, 0), (0.1, 0), (0.1, 0.05), (0, 0.05)]] * 3)
        tube(S, [W.P(c, y, 0.045) for (c, y) in arch(cc, ys, 1.045, 'round', 22)], 0.05, segs=8, up=tuple(W.n), col=dress(W.P(cc, 3.3, 0), 1.05), mat='plaster', caps=(False, False))   # a roll on the inner order
        W.flat(S, 'stone', cc - 1.9, cc + 1.9, F, 0.0, 3.9, 1, core_t)
        W.box(T_, 'plaster', cc - 1.44, cc + 1.44, 0.16, 0.312, -0.32, 0.3, dress(W.P(cc, 0.3, 0), 0.9))    # the threshold, worn

    def cornice(W, ca, cb, y=7.5):
        """The corbel table and the course it carries, under the eaves."""
        n = max(1, round((cb - ca) / 0.45))
        for i in range(n):
            c = ca + (i + 0.5) * (cb - ca) / n
            prism(S, 'plaster', [W.P(c + s * 0.085, yy, d) for (yy, d0) in ((y - 0.25, -0.05), (y, -0.2)) for (s, d) in ((-1, d0), (1, d0), (1, 0.02), (-1, 0.02))], dress(W.P(c, y, 0)))
        m = max(1, round((cb - ca) / 0.8))
        for i in range(m): W.box(S, 'plaster', ca + (cb - ca) * i / m + 0.004, ca + (cb - ca) * (i + 1) / m - 0.004, y, y + 0.2, -0.26, W.t, dress(W.P(ca, y, 0), 1.03))

    # the nave: corners, foot, buttresses, the string under the windows
    quoins(-4.5, -9.0, -1, -1, 0.9, 7.2); quoins(4.5, -9.0, 1, -1, 0.9, 5.7); quoins(-4.5, 9.0, -1, 1, 0.9, 7.5); quoins(4.5, 9.0, 1, 1, 0.9, 3.6)
    BUT = {id(nW): [(-7.5, 3.6), (-1.5, 3.9), (1.5, 6.6)], id(nE): [(-7.5, 4.8), (-4.5, 3.6), (1.5, 3.9), (4.5, 6.0), (7.5, 6.0)]}
    for W in (nW, nE):
        for (cc, top) in BUT[id(W)]: buttress(W, cc, top)
    def run(W, pieces, fn, half=0.5):
        """fn on every stretch of the pieces that no buttress stands on."""
        for (a, b) in minus(pieces, [(cc - half, cc + half) for (cc, _) in BUT.get(id(W), [])]):
            if b - a > 0.08: fn(a, b)
    run(nW, [(-9.1, -6.75), (-4.2, 4.1), (7.9, 9.1)], lambda a, b: plinth(nW, a, b))
    run(nE, [(-9.1, -3.9), (-0.1, 9.1)], lambda a, b: plinth(nE, a, b))
    plinth(nN, -4.6, 0.1); plinth(nN, 3.1, 4.6); plinth(nS, -4.6, -2.7); plinth(nS, 2.7, 4.6)
    run(nW, [(-8.26, -6.95), (-4.05, 4.1), (7.9, 8.26)], lambda a, b: string(nW, a, b, 2.08, 2.2, 0.06), 0.4)
    run(nE, [(-8.26, -4.05), (0.05, 8.26)], lambda a, b: string(nE, a, b, 2.08, 2.2, 0.06), 0.4)
    string(nN, -3.76, -0.05, 2.08, 2.2, 0.06); string(nN, 3.25, 3.76, 2.08, 2.2, 0.06)
    for i, (W, cc) in enumerate(((nW, -3.0), (nW, 0.0), (nW, 3.0), (nE, -6.0), (nE, 3.0), (nE, 6.0))): window(W, cc, 2.2, 3.1, 1.0, seed=20 + i)
    window(nN, -1.8, 4.5, 6.3, 0.7, 'pointed', n=10, sill=True, seed=31)                    # one lancet of the three of the chevet
    portal(nW, 6.0)
    cornice(nE, 0.0, 1.3); cornice(nW, 7.4, 8.4)
    block(S, 'plaster', (-4.76, 7.5, 8.4), (-3.9, 7.7, 9.03), dress((-4.5, 7.5, 9)))         # the corner under the gable, and the foot of the gable itself
    prism(S, 'plaster', [(-4.56, 7.7, 8.4), (-3.9, 7.7, 8.4), (-3.9, 7.7, 9.03), (-4.56, 7.7, 9.03), (-4.56, 7.78, 8.4), (-3.9, 8.5, 8.4), (-3.9, 8.5, 9.03), (-4.56, 7.78, 9.03)], dress((-4.5, 8, 9), 0.98))
    # the arch that once opened from the nave into the tower, walled up long ago
    A0, A1 = arch(0.0, 2.3, 1.2, 'round', 12), arch(0.0, 2.3, 1.45, 'round', 12)
    nS.ring(T_, 'plaster', A0, A1, T - 0.06, T + 0.025, lambda p: dress(p, None, True))
    nS.cover(-1.45, 1.45, 2.3, 3.75, d=T)
    nS.spandrel(S, 'stone', A1, 3.75, T, -1, in_t); nS.disc(S, 'stone', A0, T, -1, lambda p: weather(p, lin(INNER, 0.8), True))
    for k in range(7):
        for sd in (-1, 1):
            wj = 0.42 if (k + (sd > 0)) % 2 else 0.25
            a, b = sorted((sd * 1.2, sd * (1.2 + wj))); y = 0.3 + k * 2.0 / 7
            nS.box(T_, 'plaster', a, b, y + 0.004, y + 2.0 / 7 - 0.004, T - 0.06, T + 0.025, dress(nS.P(a, y, T), None, True))
            nS.cover(a, b, y, y + 2.0 / 7, d=T)

    # the tower: corners, foot, two strings, the doorway, the slit
    for (X, sx) in ((-2.6, -1), (2.6, 1)):
        for (ya, yb) in ((0.9, 4.5), (4.65, 9.12)): quoins(X, 14.0, sx, 1, ya, yb)
        for (ya, yb) in ((3.9, 4.5), (4.65, 9.12)): quoins(X, 8.8, sx, -1, ya, yb)
    quoins(-2.6, 8.8, -1, -1, 9.3, 12.6); quoins(-2.6, 14.0, -1, 1, 9.3, 11.1); quoins(2.6, 8.8, 1, -1, 9.3, 10.5); quoins(2.6, 14.0, 1, 1, 9.3, 14.1)
    plinth(tW, 12.7, 14.1); plinth(tS, -2.7, 2.7); plinth(tE, 9.1, 14.1)
    for (ya, yb, pr) in ((4.5, 4.65, 0.07), (9.12, 9.3, 0.09)):
        string(tW, 8.8, 13.95, ya, yb, pr); string(tE, 8.8, 13.95, ya, yb, pr); string(tS, -2.6 - pr, 2.6 + pr, ya, yb, pr)
    doorway(tW, 11.4, 0.8, 0.3, 1.9, sill=0.12)
    doorway(tE, 11.4, 0.3, 5.8, 6.7, n=6, R=0.2, sill=0.16, ext=0.12)

    # the belfry: what is left of the arches of its paired openings, of the wall towards the nave, of the eaves
    def stub(W, cc, ys, a0, a1, n=2, hw=0.575):
        for i in range(n):
            b0, b1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            prism(S, 'plaster', [W.P(cc + r * math.cos(a), ys + r * math.sin(a), d) for d in (0.0, W.t) for (r, a) in ((hw, b0), (hw + 0.26, b0), (hw + 0.26, b1), (hw, b1))], dress(W.P(cc, ys, 0)))
    stub(tS, 0.825, 12.3, 0.0, 1.0); stub(tE, 12.225, 12.3, 0.0, 1.0); stub(tW, 10.575, 12.3, math.pi, math.pi - 0.85)
    for (W, c0, c1, y) in ((tS, 1.2, 1.4, 12.9), (tS, 1.1, 1.4, 13.2), (tS, 1.0, 1.4, 13.5), (tS, 0.88, 1.4, 13.8), (tE, 12.6, 12.8, 12.9), (tE, 12.5, 12.8, 13.2), (tE, 12.4, 12.8, 13.5), (tE, 12.28, 12.8, 13.8),
                           (tN, -1.4, -1.05, 10.2), (tN, -1.4, -1.25, 10.5), (tN, -1.4, -0.95, 10.8), (tN, -1.4, -1.2, 11.4), (tN, -1.4, -1.0, 11.7), (tN, -1.4, -1.28, 12.3), (tN, 1.1, 1.4, 9.9), (tN, 1.25, 1.4, 10.2)):
        W.box(S, 'stone', c0, c1, y, y + CH, 0.0, W.t, out_t, tile=TILE)                        # stones still toothed into the piers
    for z in (12.98, 13.4, 13.82):                                                              # the corbels of the eaves on the pier that stands to its full height
        prism(S, 'plaster', [(2.6 + d, yy, z + s * 0.085) for (yy, d0) in ((13.85, 0.04), (14.1, 0.2)) for (s, d) in ((-1, d0), (1, d0), (1, -0.02), (-1, -0.02))], dress((2.6, 14, z)))
    block(S, 'plaster', (1.4, 14.1, 12.8), (2.86, 14.3, 14.06), dress((2.6, 14.1, 13.4), 1.04))
    block(S, 'plaster', (1.4, 14.3, 12.8), (2.6, 14.5, 14.0), dress((2.6, 14.3, 13.4), 0.98))
    prism(S, 'plaster', [(-2.6, 10.2, 8.8), (-1.4, 11.8, 8.8), (-1.4, 11.8, 8.71), (-2.6, 10.2, 8.71), (-2.6, 10.33, 8.8), (-1.4, 11.93, 8.8), (-1.4, 11.93, 8.71), (-2.6, 10.33, 8.71)], dress((-2, 11, 8.8)))   # the crease of the nave roof
    prism(S, 'plaster', [(2.6, 10.2, 8.8), (2.2, 10.73, 8.8), (2.2, 10.73, 8.71), (2.6, 10.2, 8.71), (2.6, 10.33, 8.8), (2.2, 10.86, 8.8), (2.2, 10.86, 8.71), (2.6, 10.33, 8.71)], dress((2.4, 10.5, 8.8)))
    block(S, 'plaster', (-1.42, 11.62, 9.02), (-1.0, 11.9, 9.42), dress((-1.2, 11.7, 9.2), 1.0, True))          # two corbels under the charred bell beam
    block(S, 'plaster', (-1.42, 11.0, 13.25), (-1.0, 11.28, 13.62), dress((-1.2, 11.1, 13.4), 1.0, True))

    # ---- the walls themselves -----------------------------------------------------------------------------------------
    for W in walls: W.build(S)

    # ---- floors: flags of limestone in rows across the nave; the timber of the tower's floors ---------------------------
    def flags(p):
        d = math.hypot(p[0] - FIRE[0], p[2] - FIRE[2])
        return tuple(v * (0.72 + 0.3 * vnoise(p[0] * 0.8, p[2] * 0.8, 9)) * (1 - 0.55 * max(0.0, 1 - d / 4.5)) for v in lin(0xa39c8c))
    face(S, 'stone', (-4.2, 0.36, 8.7), (8.4, 0, 0), (0, 0, -17.4), flags, step=1.2, tile=4.0)
    face(S, 'stone', (-2.3, 0.36, 13.7), (4.6, 0, 0), (0, 0, -4.6), flags, step=1.2, tile=4.0)
    for (p0, du, n) in (((-4.2, 0.3, -8.7), (0, 0, 17.4), (-1, 0, 0)), ((4.2, 0.3, -8.7), (0, 0, 17.4), (1, 0, 0)), ((-4.2, 0.3, -8.7), (8.4, 0, 0), (0, 0, -1)), ((-2.3, 0.3, 9.1), (0, 0, 4.6), (-1, 0, 0))):
        rectN(S, 'stone', p0, du, (0, 0.06, 0), n, flags, step=3.0)
    oak = lambda k=1.0: lin(0x5a4632, k * (0.8 + 0.4 * rnd.random()))
    for x in (0.34, 1.1, 1.86): bar(S, 'woodH', (x - 0.08, 4.35, 9.4), (x + 0.08, 4.555, 13.4), oak())                       # the joists of the landing
    for (lo, hi) in (((-2.0, 8.88, 9.66), (2.0, 9.095, 9.84)), ((-2.0, 8.88, 11.16), (2.0, 9.095, 11.34)), ((-2.0, 8.88, 12.8), (0.6, 9.095, 12.98)), ((0.6, 8.88, 11.34), (0.78, 9.095, 13.4))):
        bar(S, 'woodH', lo, hi, oak())                                                                                       # the beams of the belfry floor, trimmed round the ladder
    return [('church', finish('church', S, T_, ao=(1.3, 0.6)))]
