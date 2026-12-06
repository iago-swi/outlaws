# The jarl's hall of Jarnvik (src/levels/north.js: "the jarl's great hall", built there by longhouse() and the block that
# calls it), modelled as a great hall of the tenth century in the manner of the reconstructions at Borg, Fyrkat and
# Trelleborg: stave walls on a sill of field stones, raking posts under the eaves, a great shingled roof under snow whose
# ridge sweeps up to crossed dragon boards, two smoke louvres, a gabled porch with a carved portal, round shields on the
# walls; inside, the stave walls again, two rows of roof posts, tie beams, purlins and rafters under the open roof.
# It stands on the game's own plan, whose colliders stay in use: walls 27 x 9.5 m, 0.32 thick and 2.9 high (their tops are
# the wall plate and the tie beams: the game's ceiling is a collider there and nothing is drawn of it); the great door
# 3.2 x 2.8 in the south wall, the back door 1.6 x 2.1 and two window openings in the north wall; eight roof posts; five
# steps and a landing before the great door, the steps behind the back door. The game keeps what must work as its own:
# the leaves of both doors (they can be broken), the skulls on the portal, the hearth and its fire, the furniture, the
# hangings, the braziers, the people. The raking posts are for the eye only (the game has no colliders there).
# Origin: the middle of the hall at the level the game builds it on (yf in longhouse(): the floor is 0.06 above it).
# Axes: the world's own, as the hall's block uses them: x along the hall (east), y up, +z the front (south, the village).
# (longhouse() itself counts the other way round, turned by a quarter: its local z is x here, its local x is -z here.)
import math, random
from mathutils import Vector
from lib import Soup
from town import lin, face, bar, finish
from arms import tube, ball, cr

TAU = math.tau
rnd = random.Random(985)
UP = Vector((0, 1, 0))

L, W, T, H = 13.5, 4.75, 0.32, 2.9                       # half length, half width, thickness and height of the walls
FL = 0.06                                                 # the floor
EW, EY, RY0, XR = 5.65, 2.30, 8.10, 14.2                  # the roof: half width and height of the eaves, the ridge in the middle, half length
NC = 22                                                   # courses of shingles on each slope
SV, SH = 14 / NC, 20 / NC                                 # where the porch's valleys end; where the smoke holes begin (both at the edge of a course)
PX = (RY0 - EY) * SV                                      # the porch: half width at the eaves ...
PY, ZF = EY + PX, 5.95                                    # ... its ridge, its front edge
LOUV, LW = (2.7, -8.1), 0.6                               # the smoke holes: where along the ridge, half length
TAR, DARKT, TIMBER, NEW = 0x2c221b, 0x4a3220, 0x6a4a30, 0x9a7a54
RED, YELLOW, SNOW, SNOW2, GREY = 0x9a3a22, 0xd0a030, 0xe9f1fa, 0xcfdcec, 0x7a808a

# the ground about the hall, measured in the game (heights against the origin; rows of z, x from -15 to 15 in steps of 1.5)
GZ = (-9, -8, -7, -6.5, -6, -5.5, -4.9, 4.9, 5.5, 6, 6.5, 7, 8, 9, 10)
GH = ((0.12, 0.12, 0.12, 0.10, 0.07, 0.02, -0.03, -0.09, -0.15, -0.20, -0.25, -0.24, -0.23, -0.20, -0.16, -0.10, -0.04, -0.02, -0.03, -0.03, -0.03),
      (0.13, 0.11, 0.08, 0.04, -0.01, -0.04, -0.09, -0.14, -0.20, -0.26, -0.32, -0.30, -0.29, -0.27, -0.24, -0.20, -0.14, -0.13, -0.13, -0.12, -0.11),
      (0.13, 0.09, 0.04, -0.03, -0.08, -0.11, -0.14, -0.19, -0.25, -0.31, -0.38, -0.36, -0.35, -0.34, -0.32, -0.29, -0.25, -0.23, -0.23, -0.21, -0.19),
      (0.10, 0.06, 0.01, -0.06, -0.11, -0.14, -0.17, -0.22, -0.27, -0.33, -0.40, -0.39, -0.38, -0.37, -0.36, -0.34, -0.31, -0.29, -0.27, -0.25, -0.23),
      (0.07, 0.03, -0.02, -0.09, -0.14, -0.17, -0.20, -0.24, -0.29, -0.35, -0.41, -0.41, -0.40, -0.40, -0.40, -0.38, -0.36, -0.34, -0.32, -0.30, -0.27),
      (0.04, -0.00, -0.05, -0.12, -0.17, -0.19, -0.22, -0.27, -0.31, -0.37, -0.43, -0.43, -0.43, -0.43, -0.44, -0.43, -0.41, -0.39, -0.37, -0.34, -0.31),
      (0.00, -0.04, -0.09, -0.15, -0.20, -0.23, -0.25, -0.29, -0.33, -0.40, -0.46, -0.46, -0.45, -0.47, -0.49, -0.49, -0.48, -0.46, -0.42, -0.39, -0.36),
      (-0.55, -0.61, -0.68, -0.76, -0.84, -0.94, -1.04, -1.12, -1.19, -1.23, -1.26, -1.21, -1.15, -1.10, -1.06, -1.02, -0.99, -0.96, -0.92, -0.87, -0.81),
      (-0.58, -0.65, -0.72, -0.80, -0.89, -0.99, -1.09, -1.17, -1.25, -1.28, -1.32, -1.26, -1.21, -1.16, -1.10, -1.06, -1.02, -0.98, -0.95, -0.89, -0.82),
      (-0.61, -0.68, -0.76, -0.84, -0.92, -1.02, -1.11, -1.19, -1.27, -1.30, -1.34, -1.29, -1.25, -1.20, -1.14, -1.10, -1.06, -1.02, -0.98, -0.92, -0.84),
      (-0.63, -0.71, -0.79, -0.87, -0.96, -1.05, -1.14, -1.22, -1.29, -1.33, -1.36, -1.33, -1.29, -1.24, -1.19, -1.14, -1.10, -1.05, -1.01, -0.94, -0.86),
      (-0.66, -0.74, -0.82, -0.91, -1.00, -1.08, -1.16, -1.24, -1.32, -1.35, -1.38, -1.36, -1.33, -1.28, -1.23, -1.18, -1.13, -1.08, -1.03, -0.97, -0.88),
      (-0.71, -0.80, -0.89, -0.98, -1.07, -1.14, -1.21, -1.29, -1.36, -1.40, -1.43, -1.42, -1.41, -1.36, -1.31, -1.26, -1.21, -1.15, -1.09, -1.02, -0.93),
      (-0.76, -0.85, -0.94, -1.04, -1.13, -1.19, -1.25, -1.31, -1.36, -1.39, -1.41, -1.42, -1.43, -1.40, -1.36, -1.31, -1.26, -1.20, -1.13, -1.05, -0.96),
      (-0.79, -0.88, -0.97, -1.07, -1.15, -1.21, -1.27, -1.28, -1.29, -1.28, -1.28, -1.31, -1.34, -1.35, -1.37, -1.32, -1.27, -1.20, -1.13, -1.05, -0.97))


def ground(x, z):
    fx = min(19.999, max(0.0, (x + 15.0) / 1.5)); i = int(fx); tx = fx - i
    z = min(GZ[-1], max(GZ[0], z))
    j = max(k for k in range(len(GZ) - 1) if GZ[k] <= z)
    tz = (z - GZ[j]) / (GZ[j + 1] - GZ[j])
    row = lambda r: GH[r][i] + (GH[r][i + 1] - GH[r][i]) * tx
    return row(j) + (row(j + 1) - row(j)) * tz


# ---- small tools ------------------------------------------------------------------------------------------------------
_perm = list(range(256)); random.Random(5).shuffle(_perm)


def _hash(i, j):
    return _perm[(_perm[i & 255] + j) & 255] / 255.0


def vnoise(x, y):
    i, j = math.floor(x), math.floor(y); fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = _hash(i, j), _hash(i + 1, j), _hash(i, j + 1), _hash(i + 1, j + 1)
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy


def fbm(x, y, o=3):
    s, a, t = 0.0, 0.5, 0.0
    for k in range(o):
        s += a * vnoise(x, y); t += a; x, y, a = x * 2.03 + 11.3, y * 2.03 + 5.7, a * 0.5
    return s / t


def smooth(a, b, v):
    t = min(1.0, max(0.0, (v - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mul(c, k):
    return tuple(min(1.0, v * k) for v in c)


def mix(a, b, t):
    return tuple(a[k] + (b[k] - a[k]) * t for k in range(3))


class Net:
    """Faces that share their corners where place and colour agree (so that a curved surface shades smoothly)."""
    def __init__(self):
        self.v, self.ix, self.f, self.uv, self.col = [], {}, [], [], {}

    def vert(self, p, col):
        key = (round(p[0], 4), round(p[1], 4), round(p[2], 4), round(col[0], 3), round(col[1], 3), round(col[2], 3))
        i = self.ix.get(key)
        if i is None:
            i = self.ix[key] = len(self.v)
            q = (float(p[0]), float(p[1]), float(p[2]))
            while q in self.col: q = (q[0], q[1] + 1e-5, q[2])                 # the same place in another colour
            self.v.append(q); self.col[q] = col
        return i

    def poly(self, pts, cols, facing, uvs=None):
        """A face through pts (in order round), turned to look along `facing`. cols: one colour, or one for each corner."""
        pts = [Vector(p) for p in pts]; n = Vector((0, 0, 0)); m = len(pts)
        for i in range(m):
            a, b = pts[i], pts[(i + 1) % m]
            n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
        if n.length < 1e-10: return
        order = list(range(m)) if n.dot(Vector(facing)) >= 0 else list(reversed(range(m)))
        if isinstance(cols[0], (int, float)): cols = [cols] * m
        idx, uu = [], []
        for i in order:
            k = self.vert(pts[i], cols[i])
            if k in idx: continue
            idx.append(k); uu.append(uvs[i] if uvs else (0.0, 0.0))
        if len(idx) < 3: return
        self.f.append(tuple(idx)); self.uv.append(uu)

    def flush(self, S, mat):
        if self.f: S.add(self.v, self.f, tint=lambda p: self.col[p], mat=mat, uv=self.uv, auto=False)


NETS = {}


def net(mat):
    if mat not in NETS: NETS[mat] = Net()
    return NETS[mat]


def beam(S, mat, p0, p1, w, h, col, up=(0, 1, 0), seg=1.7, tile=2.0):
    """A timber from p0 to p1: w across, h towards `up`. Shared corners (Blender planes its edges), cut along its length."""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; ln = d.length
    if ln < 1e-4: return
    t = d / ln; sx = t.cross(Vector(up))
    if sx.length < 1e-4: sx = t.cross(Vector((1, 0, 0)))
    sx.normalize(); sy = sx.cross(t).normalized()
    if min(w, h) < 0.06 and hasattr(S, 'plain'): S = S.plain
    n = max(1, math.ceil(ln / seg)); uo = rnd.random()
    verts, faces, uvs = [], [], []
    for i in range(n + 1):
        c = p0 + d * (i / n)
        for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1)): verts.append(tuple(c + sx * (a * w / 2) + sy * (b * h / 2)))
    acr = (0.0, w, w + h, 2 * w + h, 2 * (w + h))
    for i in range(n):
        for k in range(4):
            a, b = i * 4 + k, i * 4 + (k + 1) % 4
            faces.append((a, b, b + 4, a + 4))
            u0, u1, v0, v1 = uo + ln * i / n / tile, uo + ln * (i + 1) / n / tile, acr[k] / tile, acr[k + 1] / tile
            uvs.append([(v0, u0), (v1, u0), (v1, u1), (v0, u1)] if mat == 'wood' else [(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
    faces.append((3, 2, 1, 0)); faces.append((n * 4, n * 4 + 1, n * 4 + 2, n * 4 + 3))
    uvs += [[(0, 0), (w / tile, 0), (w / tile, h / tile), (0, h / tile)]] * 2
    S.add(verts, faces, tint=col, mat=mat, uv=uvs)


def block(S, mat, lo, hi, col, tile=2.0):
    """A box from corner lo to corner hi with shared corners, its texture laid flat on each of its six faces (as landmark.block)."""
    lo, hi = tuple(min(a, b) for a, b in zip(lo, hi)), tuple(max(a, b) for a, b in zip(lo, hi))
    if min(hi[k] - lo[k] for k in range(3)) < 1e-4: return
    if min(hi[k] - lo[k] for k in range(3)) < 0.06 and hasattr(S, 'plain'): S = S.plain
    V = [(x, y, z) for y in (lo[1], hi[1]) for (x, z) in ((lo[0], lo[2]), (hi[0], lo[2]), (hi[0], hi[2]), (lo[0], hi[2]))]
    F = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    UV = []
    for f in F:
        P = [V[i] for i in f]
        k = min(range(3), key=lambda a: max(p[a] for p in P) - min(p[a] for p in P))
        UV.append([((p[2] if k == 0 else p[0]) / tile, (p[2] if k == 1 else p[1]) / tile) for p in P])
    S.add(V, F, tint=col, mat=mat, uv=UV)


def ribbon(S, pts, hw, to3, th, col, mat='wood'):
    """A board sawn to a curved outline: its middle line pts (in the plane), half widths hw, th thick. to3(u, v, t) places it."""
    n = len(pts); verts, faces, uvs = [], [], []
    ln = 0.0
    for i in range(n):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]; l = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / l, tx / l
        lft = (pts[i][0] + nx * hw[i], pts[i][1] + ny * hw[i]); rgt = (pts[i][0] - nx * hw[i], pts[i][1] - ny * hw[i])
        for (p, t) in ((lft, th / 2), (rgt, th / 2), (rgt, -th / 2), (lft, -th / 2)): verts.append(tuple(to3(p[0], p[1], t)))
    for i in range(n - 1):
        l2 = ln + math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
        for k in range(4):
            a, b = i * 4 + k, i * 4 + (k + 1) % 4
            faces.append((a, b, b + 4, a + 4))
            uvs.append([(k * 0.11, ln / 2), ((k + 1) * 0.11, ln / 2), ((k + 1) * 0.11, l2 / 2), (k * 0.11, l2 / 2)])
        ln = l2
    faces.append((3, 2, 1, 0)); faces.append(((n - 1) * 4, (n - 1) * 4 + 1, (n - 1) * 4 + 2, (n - 1) * 4 + 3))
    uvs += [[(0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)]] * 2
    S.add(verts, faces, tint=col, mat=mat, uv=uvs)


def spline(pts, hw, n=4):
    """Points along a smooth line through pts (2D), with the half widths between."""
    P = cr([(p[0], p[1], 0.0) for p in pts], n)
    out, wid = [], []
    for i, p in enumerate(P):
        f = i / n; k = min(len(hw) - 2, int(f)); t = f - k
        out.append((p.x, p.y)); wid.append(hw[k] + (hw[k + 1] - hw[k]) * t)
    return out, wid


def boulder(S, c, size, col, top=None):
    """A field stone: a box with its corners knocked off, no two alike. c: the middle of its foot; size: (along x, height, along z)."""
    hx, hy, hz = size[0] / 2, size[1], size[2] / 2
    j = lambda v: v * (0.82 + 0.3 * rnd.random())
    k = 0.62
    V = []
    for (yy, kk) in ((0.0, 0.9), (hy * 0.55, 1.0), (hy, k)):
        for (sx, sz) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            V.append((c[0] + sx * j(hx) * kk, c[1] + yy * (0.9 + 0.2 * rnd.random()) if yy else c[1] - 0.05, c[2] + sz * j(hz) * kk))
    F = [(3, 2, 1, 0), (8, 9, 10, 11)]
    for r in (0, 4):
        for i in range(4): F.append((r + i, r + (i + 1) % 4, r + 4 + (i + 1) % 4, r + 4 + i))
    cols = {}
    for i, p in enumerate(V): cols[p] = top if (top and i >= 8) else mul(col, 0.85 + 0.3 * rnd.random())
    S.add(V, F, tint=lambda p: cols[p], mat='rock')


# ---- the roof's shape ---------------------------------------------------------------------------------------------------
def ridge(x):
    a = max(0.0, abs(x) - 5.0) / (XR - 5.0)
    return RY0 + 0.9 * a * a


def rp(x, s, sd):
    """A point of the roof: s from the eaves (0) to the ridge (1); sd = 1 the front slope, -1 the back."""
    return Vector((x, EY + s * (ridge(x) - EY), sd * EW * (1 - s)))


def ry(x, z):
    return EY + (1 - abs(z) / EW) * (ridge(x) - EY)


def xv(s):
    return max(0.0, PX - (RY0 - EY) * s)


def panels(sd, s0, s1, porch=True, holes=True):
    """The band s0..s1 of a slope, without the porch and the smoke holes: [(left edge(s), right edge(s))]."""
    m = (s0 + s1) / 2; cuts = []
    if porch and sd > 0 and m < SV: cuts.append((lambda s: -xv(s), lambda s: xv(s)))
    if holes and m > SH:
        for hx in LOUV: cuts.append((lambda s, a=hx - LW: a, lambda s, b=hx + LW: b))
    cuts.sort(key=lambda c: c[0](m))
    out, cur = [], (lambda s: -XR)
    for (a, b) in cuts: out.append((cur, a)); cur = b
    out.append((cur, lambda s: XR))
    return out


def strips(sd, s0, s1, step=1.3, **kw):
    out = []
    for (fa, fb) in panels(sd, s0, s1, **kw):
        a0, b0, a1, b1 = fa(s0), fb(s0), fa(s1), fb(s1)
        n = max(1, math.ceil(max(b0 - a0, b1 - a1) / step))
        out.append([(a0 + (b0 - a0) * i / n, a1 + (b1 - a1) * i / n) for i in range(n + 1)])
    return out


def shingle_col():
    c = lin(0x5c4838, 0.8 + 0.45 * rnd.random())
    return mix(c, lin(0x9a8262), 0.5) if rnd.random() < 0.12 else c


def roof(S, T_):
    N, U = net('shingle'), net('woodH')
    dark, under = lin(0x241a14), lin(0x6a5038, 0.8)
    for sd in (1, -1):
        out = Vector((0, -0.3, sd))
        for k in range(NC):                                                       # the courses of shingles, each standing proud of the one below
            s0, s1 = k / NC, (k + 1) / NC; c = shingle_col()
            for st in strips(sd, s0, s1):
                for (a0, a1), (b0, b1) in zip(st, st[1:]):
                    A, B, C, D = rp(a0, s0, sd) + UP * 0.05, rp(b0, s0, sd) + UP * 0.05, rp(b1, s1, sd), rp(a1, s1, sd)
                    N.poly([A, B, C, D], c, UP, [(a0 / 3, k / 8), (b0 / 3, k / 8), (b1 / 3, (k + 1) / 8), (a1 / 3, (k + 1) / 8)])
                    lo = 0.14 if k == 0 else 0.0
                    N.poly([A, B, rp(b0, s0, sd) - UP * lo, rp(a0, s0, sd) - UP * lo], mul(c, 0.45), out, [(a0 / 3, k / 8), (b0 / 3, k / 8), (b0 / 3, k / 8 + 0.02), (a0 / 3, k / 8 + 0.02)])
        rows = [0.0, 1 - W / EW, 0.31, 0.46, SV, 0.76, SH, 1.0]                     # the boards under the roof
        for s0, s1 in zip(rows, rows[1:]):
            for st in strips(sd, s0, s1, step=1.4, porch=s1 < 0.2):
                for (a0, a1), (b0, b1) in zip(st, st[1:]):
                    P = [rp(a0, s0, sd), rp(b0, s0, sd), rp(b1, s1, sd), rp(a1, s1, sd)]
                    U.poly([p - UP * 0.14 for p in P], under, -UP, [(p.x / 2, (p.y + abs(p.z)) / 2) for p in P])
        for x in [i * 0.9 for i in range(-14, 15)] + [-13.95, 13.95]:              # the rafters
            sa = 0.012
            if sd > 0 and abs(x) < xv(1 - W / EW) + 0.1: sa = 1 - (W - 0.12) / EW
            sb = SH - 0.01 if any(abs(x - hx) < LW for hx in LOUV) else 0.992
            beam(S, 'woodH', rp(x, sa, sd) - UP * 0.235, rp(x, sb, sd) - UP * 0.235, 0.1, 0.17, lin(0x5a4230, 0.9 + 0.2 * rnd.random()), up=(0, 1, sd), seg=2.2)
        knots = [-XR + 0.02, -12.4, -10.8, -9.45, -8.1, -6.75, -5.4, -2.7, 0.0, 2.7, 5.4, 6.75, 8.1, 9.45, 10.8, 12.4, XR - 0.02]
        for a, b in zip(knots, knots[1:]):                                        # a board under the edge of the eaves; the purlin on the roof posts
            if sd > 0 and a in (-2.7, 0.0): continue                             # (the porch stands here)
            if sd > 0 and b == -2.7: b = -PX
            if sd > 0 and a == 2.7: a = PX
            beam(S, 'woodH', rp(a, 0.004, sd) - UP * 0.2, rp(b, 0.004, sd) - UP * 0.2, 0.06, 0.16, dark, up=(0, 1, 0), seg=3)
        sp = 1 - 1.9 / EW
        for a, b in zip(knots, knots[1:]):
            a, b = max(a, -L + 0.2), min(b, L - 0.2)
            beam(T_, 'woodH', rp(a, sp, sd) - UP * 0.49, rp(b, sp, sd) - UP * 0.49, 0.22, 0.24, lin(0x5a4230), seg=3)
    knots = [-L + 0.2, -12.4, -10.8, -9.45, -8.1 - LW, None, -8.1 + LW, -6.75, -5.4, -2.7, 0.0, 2.7 - LW, None, 2.7 + LW, 5.4, 6.75, 8.1, 9.45, 10.8, 12.4, L - 0.2]
    for a, b in zip(knots, knots[1:]):                                            # the ridge beam, and the two boards that cap the ridge
        if a is None or b is None: continue
        beam(S, 'woodH', (a, ridge(a) - 0.62, 0), (b, ridge(b) - 0.62, 0), 0.2, 0.24, lin(0x5a4230), seg=3)
    knots = [-XR, -12.4, -10.8, -9.45, -8.1 - LW, None, -8.1 + LW, -6.75, -5.4, -2.7, 0.0, 2.7 - LW, None, 2.7 + LW, 5.4, 6.75, 8.1, 9.45, 10.8, 12.4, XR]
    for a, b in zip(knots, knots[1:]):
        if a is None or b is None: continue
        for sd in (1, -1):
            P = [Vector((a, ridge(a) + 0.09, 0)), Vector((b, ridge(b) + 0.09, 0)), rp(b, 0.955, sd) + UP * 0.07, rp(a, 0.955, sd) + UP * 0.07]
            U.poly(P, dark, UP, [(p.x / 2, abs(p.z) / 2) for p in P])
            U.poly([P[3], P[2], P[2] - UP * 0.06, P[3] - UP * 0.06], mul(dark, 0.7), (0, 0, sd), [(p.x / 2, 0.0) for p in P])


# ---- snow ---------------------------------------------------------------------------------------------------------------
PATCH = ((-9.3, 1.5, 0.72), (9.9, 2.0, 0.78), (5.5, 0.8, 0.56), (-5.1, 0.75, 0.62), (-12.5, 0.7, 0.5))      # on the side of the sun: where the wind and the day have bared the shingles between the drifts (middle, half width, how far up)


def snow_depth(x, s, sd):
    """How deep the snow lies on the shingles (below nought: none, the shingles show)."""
    z = sd * EW * (1 - s)
    d = 0.09 + 0.12 * fbm(x * 0.23 + 3.1, z * 0.5 + 1.7) + 0.04 * fbm(x * 0.9 + 9.0, z * 1.3, 2)
    d += 0.22 * smooth(0.74, 1.0, s) + 0.17 * (1 - smooth(0.0, 0.2, s))                   # drifts on the ridge and along the eaves
    bare = 0.0
    if sd > 0:
        for (cx, hw, top) in PATCH:
            w = (fbm(s * 5.0 + cx, cx * 0.7, 2) - 0.5) * 1.5
            v = s + 0.14 * (fbm(x * 0.8, cx, 2) - 0.5)
            bare = max(bare, (1 - smooth(hw * 0.6, hw, abs(x - cx + w))) * (1 - smooth(top - 0.1, top + 0.04, v)) * smooth(0.15, 0.25, v))
    else:
        bare = 0.6 * smooth(0.52, 0.64, fbm(x * 0.17 + 27.0, s * 0.7, 2)) * smooth(0.08, 0.22, s) * (1 - smooth(0.6, 0.85, s))
    for hx in LOUV:                                                                         # melted round the smoke holes
        bare = max(bare, 1 - smooth(1.0, 2.3, math.hypot((x - hx) / 1.4, z / 1.7)))
    d -= bare * (d + 0.1)
    if sd > 0 and s < SV + 0.1:                                                             # lying deep in the valleys of the porch
        d += (0.25 - d) * (1 - smooth(0.0, 1.0, abs(x) - xv(s)))
    return max(d, -0.1)


def snow_col(x, z):
    return mix(lin(SNOW), lin(SNOW2), 0.9 * fbm(x * 0.6 + 2.0, z * 0.6 + 7.0, 2))


def snow_quad(N, P, D):
    """One face of the snow: P its corners on the roof, D the depth of snow at each."""
    if max(D) <= -0.03: return
    Q = [p + UP * (0.02 + d) for p, d in zip(P, D)]                               # where there is none it goes under the shingles: its edge follows their courses
    N.poly(Q, [snow_col(q.x, q.z) for q in Q], UP, [(q.x / 5, q.z / 5) for q in Q])


def snow(S):
    N = net('ground')
    rows = [0.0, 0.5 / NC] + [k / NC for k in range(1, NC)] + [1 - 0.5 / NC, 1.0]
    for sd in (1, -1):
        for s0, s1 in zip(rows, rows[1:]):
            sts = strips(sd, s0, s1, step=1.0)
            for st in sts:
                for (a0, a1), (b0, b1) in zip(st, st[1:]):
                    snow_quad(N, [rp(a0, s0, sd), rp(b0, s0, sd), rp(b1, s1, sd), rp(a1, s1, sd)], [snow_depth(a0, s0, sd), snow_depth(b0, s0, sd), snow_depth(b1, s1, sd), snow_depth(a1, s1, sd)])
                if s0 == 0.0:                                                               # the roll of snow that hangs over the eaves
                    o = Vector((0, 0, sd))
                    for (a0, _), (b0, _) in zip(st, st[1:]):
                        da, db = snow_depth(a0, 0, sd), snow_depth(b0, 0, sd)
                        if max(da, db) < 0.04: continue
                        da, db = max(da, 0.0), max(db, 0.0)
                        A, B = rp(a0, 0, sd), rp(b0, 0, sd)
                        A0, B0 = A + UP * (0.02 + da), B + UP * (0.02 + db)
                        A1, B1 = A + o * (0.06 + 0.5 * da) + UP * (0.02 + 0.5 * da), B + o * (0.06 + 0.5 * db) + UP * (0.02 + 0.5 * db)
                        A2, B2 = A + o * (0.05 + 0.3 * da) - UP * 0.03, B + o * (0.05 + 0.3 * db) - UP * 0.03
                        for quad in ((A0, B0, B1, A1), (A1, B1, B2, A2)):
                            N.poly(quad, [snow_col(q.x, q.z) for q in quad], Vector((0, 0.4, sd)), [(q.x / 5, q.z / 5) for q in quad])
            for sx in (-1, 1):                                                              # its edge on the barge boards
                da, db = max(0.0, snow_depth(sx * XR, s0, sd)), max(0.0, snow_depth(sx * XR, s1, sd))
                if max(da, db) < 0.04: continue
                A, B = rp(sx * XR, s0, sd), rp(sx * XR, s1, sd); o = Vector((sx, 0, 0))
                quad = (A + UP * (0.02 + da), B + UP * (0.02 + db), B + o * 0.13 + UP * 0.1, A + o * 0.13 + UP * 0.1)
                N.poly(quad, [snow_col(q.x, q.z + 3) for q in quad], Vector((sx, 0.5, 0)), [(q.z / 5, q.y / 5) for q in quad])


# ---- walls ----------------------------------------------------------------------------------------------------------------
def stave_col():
    c = mix(lin(DARKT), lin(TIMBER), rnd.random())
    c = mul(c, 0.85 + 0.3 * rnd.random())
    return mix(c, lin(NEW), 0.75) if rnd.random() < 0.1 else c


def staves(og, along, out, length, y0f, y1f, holes, inside=False, wd=0.25):
    """Upright planks. og: the lower left corner seen from the side the wall faces (at height 0); along x up = out.
    y0f(a), y1f(a): the foot and the top of the wall at a; holes: (a0, a1, y0, y1)."""
    N = net('wood'); og, along, out = Vector(og), Vector(along), Vector(out)
    nst = max(1, round(length / wd)); wd = length / nst
    edges = sorted({h[k] for h in holes for k in (0, 1)})
    cham = 0.012 if inside else 0.035
    for k in range(nst):
        a0, a1 = k * wd, (k + 1) * wd
        base = mul(stave_col(), 1.25) if inside else stave_col()
        lift = 0.004 if inside else 0.02 + 0.016 * rnd.random()                 # (inside they lie in one plane: no chink shows the night through)
        tk, vo = rnd.randrange(8), rnd.random()
        xs = [a0] + [e for e in edges if a0 + 1e-4 < e < a1 - 1e-4] + [a1]
        for b0, b1 in zip(xs, xs[1:]):
            m = (b0 + b1) / 2
            spans = [(None, None)]                                               # None: the wall's own foot or top
            for h in holes:
                if not (h[0] < m < h[1]): continue
                new = []
                for (ya, yb) in spans:
                    lo, hi = (y0f(m) if ya is None else ya), (y1f(m) if yb is None else yb)
                    if h[2] > lo + 0.02: new.append((ya, min(hi, h[2])))
                    if h[3] < hi - 0.02: new.append((max(lo, h[3]), yb))
                spans = new
            prof = [(b0, 0.0), (b0 + cham, lift)] if not inside and b0 == a0 and b1 - b0 > 3 * cham else [(b0, lift)]
            prof += [(b1 - cham, lift), (b1, 0.0)] if not inside and b1 == a1 and b1 - b0 > 3 * cham else [(b1, lift)]
            for (ya, yb) in spans:
                yl = lambda a: y0f(a) if ya is None else ya
                yh = lambda a: y1f(a) if yb is None else yb
                if yh(m) - yl(m) < 0.03: continue
                nv = max(1, math.ceil((yh(m) - yl(m)) / (3.3 if inside else 2.2)))
                for (pa, da), (pb, db) in zip(prof, prof[1:]):
                    for j in range(nv):
                        f0, f1 = j / nv, (j + 1) / nv
                        C = [(pa, yl(pa) + (yh(pa) - yl(pa)) * f0, da), (pb, yl(pb) + (yh(pb) - yl(pb)) * f0, db), (pb, yl(pb) + (yh(pb) - yl(pb)) * f1, db), (pa, yl(pa) + (yh(pa) - yl(pa)) * f1, da)]
                        P = [og + along * a + UP * y + out * d for (a, y, d) in C]
                        cols = [mul(base, (0.45 if d == 0.0 and len(prof) > 2 else 1.0) * (0.72 + 0.28 * smooth(0.0, 0.8, y - yl(a)))) for (a, y, d) in C]
                        N.poly(P, cols, out, [((tk + (a - a0) / wd if inside else tk + 0.1 + 0.8 * (a - a0) / wd) / 8, y / 2 + vo) for (a, y, d) in C])


def walls(S, T_):
    tar = lin(TAR)
    yu = lambda x, z: ry(x, z) - 0.12                                            # the underside of the roof boards
    # outside: the long walls, then the gables up to the roof
    staves((-L, 0, W), (1, 0, 0), (0, 0, 1), 2 * L, lambda a: 0.0 if abs(a - L) < 2.62 else 0.46, lambda a: 2.88, [(L - 1.6, L + 1.6, 0.0, 2.8)])
    staves((L, 0, -W), (-1, 0, 0), (0, 0, -1), 2 * L, lambda a: 0.0 if 1.02 < a < 2.98 else 0.46, lambda a: 2.88,
           [(1.2, 2.8, 0.0, 2.1), (L - 3.64, L - 2.84, 1.0, 1.72), (L - 9.58, L - 8.78, 1.0, 1.72)])
    staves((L, 0, W), (0, 0, -1), (1, 0, 0), 2 * W, lambda a: 0.46, lambda a: yu(L, W - a), [(W - 0.3, W + 0.3, 6.25, 6.95)])
    staves((-L, 0, -W), (0, 0, 1), (-1, 0, 0), 2 * W, lambda a: 0.46, lambda a: yu(L, a - W), [(W - 0.3, W + 0.3, 6.25, 6.95)])
    # inside
    li, wi = L - T, W - T
    staves((li, 0, wi), (-1, 0, 0), (0, 0, -1), 2 * li, lambda a: FL if abs(a - li) < 2.62 else 0.44, lambda a: 3.5, [(li - 1.6, li + 1.6, 0.0, 2.8)], inside=True)
    staves((-li, 0, -wi), (1, 0, 0), (0, 0, 1), 2 * li, lambda a: FL if 10.52 < a - li < 12.48 else 0.44, lambda a: 3.5,
           [(li + 10.7, li + 12.3, 0.0, 2.1), (li + 2.84, li + 3.64, 1.0, 1.72), (li + 8.78, li + 9.58, 1.0, 1.72)], inside=True)
    staves((li, 0, -wi), (0, 0, 1), (-1, 0, 0), 2 * wi, lambda a: 0.44, lambda a: yu(li, a - wi) + 0.05, [(wi - 0.3, wi + 0.3, 6.25, 6.95)], inside=True)
    staves((-li, 0, wi), (0, 0, -1), (1, 0, 0), 2 * wi, lambda a: 0.44, lambda a: yu(li, wi - a) + 0.05, [(wi - 0.3, wi + 0.3, 6.25, 6.95)], inside=True)
    # the sill beam on the stones, the wall plate under the rafters, a beam across each gable at the same height
    for (xa, xb) in ((-L, -2.62), (2.62, L)): bar(T_, 'woodH', (xa, 0.04, W - 0.35), (xb, 0.46, W + 0.05), tar, seg=3.7)
    for (xa, xb) in ((-L, 10.52), (12.48, L)): bar(T_, 'woodH', (xa, 0.04, -W - 0.05), (xb, 0.46, -W + 0.35), tar, seg=3.7)
    for sx in (-1, 1): bar(T_, 'woodH', (sx * (L - 0.35), 0.04, -W), (sx * (L + 0.05), 0.46, W), tar, seg=3.3)
    for sd in (-1, 1): bar(T_, 'woodH', (-L - 0.04, 2.86, sd * (W - 0.36)), (L + 0.04, 3.12, sd * (W + 0.06)), lin(0x3a2c22), seg=3.4)
    for sx in (-1, 1):
        bar(T_, 'woodH', (sx * (L - 0.37), 2.86, -W), (sx * (L + 0.07), 3.12, W), lin(0x3a2c22), seg=3.3)
        yk = 5.97                                                      # a collar high in the gable, and the frame of the wind-eye under the ridge
        zk = EW * (1 - (yk + 0.2 - EY) / (ridge(L) - EY)) - 0.05
        bar(T_, 'woodH', (sx * (L - 0.36), yk, -zk), (sx * (L + 0.06), yk + 0.2, zk), lin(0x3a2c22))
        for (z0, z1, y0, y1) in ((-0.38, -0.3, 6.17, 7.03), (0.3, 0.38, 6.17, 7.03), (-0.38, 0.38, 6.95, 7.03), (-0.42, 0.42, 6.17, 6.25)):
            bar(T_, 'wood', (sx * (L - 0.35), y0, z0), (sx * (L + 0.05), y1, z1), lin(RED, 0.8))
    for sx in (-1, 1):                                                          # the corner posts: whole trunks
        for sd in (-1, 1):
            c = lin(0x3a2a20, 0.9 + 0.2 * rnd.random())
            tube(S, [(sx * (L - 0.08), y, sd * (W - 0.08)) for y in (0.05, 0.9, 1.9, 2.9, 3.16)], 0.21, segs=8, up=(0, 0, 1), col=c, mat='wood')
    # the frames of the doors and windows, through the thickness of the wall; thresholds
    fr = lin(0x34261c)
    for sx in (-1, 1): bar(T_, 'wood', (sx * 1.6, 0.0, W - 0.38), (sx * 1.8, 2.92, W + 0.05), fr)
    bar(T_, 'woodH', (-1.8, 2.8, W - 0.38), (1.8, 2.94, W + 0.06), fr)
    bar(T_, 'woodH', (-1.6, 0.0, W - 0.36), (1.6, FL, W - 0.15), lin(0x4a3828))
    for x in (10.52, 12.3): bar(T_, 'wood', (x, 0.0, -W - 0.05), (x + 0.18, 2.22, -W + 0.38), fr)
    bar(T_, 'woodH', (10.52, 2.1, -W - 0.06), (12.48, 2.24, -W + 0.38), fr)
    bar(T_, 'woodH', (10.7, 0.0, -W + 0.15), (12.3, FL, -W + 0.36), lin(0x4a3828))
    for wx in (3.24, 9.18):
        for (xa, xb, ya, yb) in ((wx - 0.48, wx - 0.4, 0.92, 1.8), (wx + 0.4, wx + 0.48, 0.92, 1.8), (wx - 0.4, wx + 0.4, 1.72, 1.8), (wx - 0.4, wx + 0.4, 0.92, 1.0)):
            bar(T_, 'wood', (xa, ya, -W - 0.045), (xb, yb, -W + T + 0.02), fr)
        bar(T_, 'woodH', (wx - 0.55, 0.86, -W - 0.1), (wx + 0.55, 0.92, -W), fr)
        sh = wx - 0.98                                                           # the shutter, slid aside on its rail
        bar(T_, 'wood', (sh - 0.42, 0.98, -W - 0.1), (sh + 0.42, 1.76, -W - 0.04), lin(0x5a4230))
        for yy in (1.1, 1.58): bar(T_, 'woodH', (sh - 0.44, yy, -W - 0.13), (sh + 0.44, yy + 0.07, -W - 0.1), lin(0x2a2019))
        bar(T_, 'woodH', (wx - 1.5, 1.8, -W - 0.11), (wx + 0.55, 1.86, -W - 0.04), lin(0x2a2019))
    # the floor of trodden earth
    face(S, 'ground', (-li, FL, wi), (2 * li, 0, 0), (0, 0, -2 * wi), lin(0x6a5a48), step=1.4, tile=5.0)


def raking_posts(S, T_):
    front = [-11.9, -9.7, -7.5, -5.3, 5.3, 7.5, 9.7, 11.9]
    back = [-12.4, -7.65, -5.67, -3.69, -1.71, 0.27, 2.25, 4.23, 6.21, 8.19, 10.17, 12.9]
    ca, sa = math.cos(math.radians(21)), math.sin(math.radians(21))
    for sd, xs in ((1, front), (-1, back)):
        for x in xs:
            c = lin(0x3c2c22, 0.85 + 0.35 * rnd.random())
            top = Vector((x, 2.84, sd * (W + 0.1)))
            g = ground(x, sd * (W + 1.4))
            ln = (2.84 - g + 0.35) / ca
            foot = top + Vector((0, -ca, sd * sa)) * ln
            beam(T_, 'wood', foot, top, 0.2, 0.2, c, up=(0, sa, sd * ca), seg=2.6)
            bar(S, 'wood', (x - 0.09, 0.46, sd * W), (x + 0.09, 2.86, sd * (W + 0.085)), mul(c, 0.9))                 # the stud it leans on
            bar(T_, 'woodH', (x - 0.16, 2.62, sd * (W + 0.03)), (x + 0.16, 2.86, sd * (W + 0.2)), mul(c, 0.8))          # and the block under the plate
            zf = foot.z - sd * 0.3 * sa / ca
            boulder(S, (x, g - 0.02, zf), (0.62, 0.2, 0.56), lin(0x4a4e56), top=lin(SNOW, 0.9))


def foundation(S):
    """The sill of field stones, course by course down to the ground."""
    sides = (((-L, W), (1, 0), (0, 1), 2 * L), ((L, -W), (-1, 0), (0, -1), 2 * L), ((L, W), (0, -1), (1, 0), 2 * W), ((-L, -W), (0, 1), (-1, 0), 2 * W))
    levels = [0.22, -0.14, -0.5, -0.88, -1.28, -1.7]
    for si, (og, al, ou, length) in enumerate(sides):
        P = lambda a, o: (og[0] + al[0] * a + ou[0] * o, og[1] + al[1] * a + ou[1] * o)
        for ci in range(len(levels) - 1):
            y1, y0 = levels[ci], levels[ci + 1]
            a = -0.2 - 0.4 * rnd.random()
            while a < length + 0.15:
                ln = 0.45 + 0.75 * rnd.random() ** 1.5; a0, a1 = a, min(a + ln, length + 0.2); a += ln
                m = (a0 + a1) / 2; x, z = P(m, 0.3)
                if y1 < ground(x, z) - 0.02: continue
                if si == 0 and abs(x) < (2.62 if ci == 0 else 3.1): continue                 # the steps and the great door
                if si == 1 and 10.45 < x < 12.55: continue                                   # the back door
                dep = 0.1 + 0.08 * rnd.random() + 0.035 * ci
                cx, cz = P(m, dep / 2 - 0.1)
                size = (a1 - a0 - 0.02, y1 - y0 - 0.01, dep + 0.2) if al[0] else (dep + 0.2, y1 - y0 - 0.01, a1 - a0 - 0.02)
                c = lin(0x464a52, 0.6 + 0.5 * rnd.random())
                if rnd.random() < 0.3: c = mix(c, lin(0x7a6a5a), 0.5)
                V = []
                hx, hz = size[0] / 2, size[2] / 2
                for (yy, kk) in ((y0, 0.95), ((y0 + y1) / 2 + 0.08 * (rnd.random() - 0.5), 1.03), (y1 + 0.05 * (rnd.random() - 0.6), 0.86)):
                    for (sx, sz) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        V.append((cx + sx * hx * kk * (0.94 + 0.08 * rnd.random()), yy + 0.03 * (rnd.random() - 0.5), cz + sz * hz * kk * (0.94 + 0.08 * rnd.random())))
                F = [(8, 9, 10, 11)]
                for r in (0, 4):
                    for i in range(4): F.append((r + i, r + (i + 1) % 4, r + 4 + (i + 1) % 4, r + 4 + i))
                cols = {p: mul(c, 0.85 + 0.3 * rnd.random()) for p in V}
                S.add(V, F, tint=lambda p: cols[p], mat='rock')
                if ci == 0: net('ground').poly([(p[0], p[1] + 0.02, p[2]) for p in V[8:]], lin(SNOW, 0.95), UP, [(p[0] / 5, p[2] / 5) for p in V[8:]])      # snow on the ledge
        g0 = min(ground(*P(length * f, 0.3)) for f in (0, 0.25, 0.5, 0.75, 1)) - 0.3      # the dark between the stones
        a, b = P(0, 0.0), P(length, 0.0)
        face(S, 'flat', (a[0], g0, a[1]), (b[0] - a[0], 0, b[1] - a[1]), (0, 0.2 - g0, 0), lin(0x16161a), step=3.0)


def banks(S):
    """Snow blown against the foot of the walls."""
    N = net('ground')
    sides = (((-L, W), (1, 0), (0, 1), 2 * L), ((L, -W), (-1, 0), (0, -1), 2 * L), ((L, W), (0, -1), (1, 0), 2 * W), ((-L, -W), (0, 1), (-1, 0), 2 * W))
    for si, (og, al, ou, length) in enumerate(sides):
        P = lambda a, o: (og[0] + al[0] * a + ou[0] * o, og[1] + al[1] * a + ou[1] * o)
        n = round((length + 1.2) / 1.1)
        def row(i):
            a = -0.6 + (length + 1.2) * i / n
            out = []
            for (o, h) in ((0.1, 0.2), (0.42, 0.13), (0.8, 0.02), (1.25, -0.1)):
                x, z = P(a, o)
                k = 0.5 + fbm(x * 0.7 + 3.0, z * 0.7 + 8.0, 2)
                out.append(Vector((x, ground(x, z) + (h * k if h > 0 else h), z)))
            return out
        for i in range(n):
            x, z = P(-0.6 + (length + 1.2) * (i + 0.5) / n, 0.5)
            if si == 0 and abs(x) < 3.7: continue
            if si == 1 and 10.0 < x < 13.0: continue
            A, B = row(i), row(i + 1)
            for j in range(3):
                Q = [A[j], B[j], B[j + 1], A[j + 1]]
                N.poly(Q, [snow_col(q.x, q.z) for q in Q], UP, [(q.x / 5, q.z / 5) for q in Q])


def steps(S, T_):
    """The five steps and the landing before the great door, the step behind the back door: slabs, where the game has its boxes."""
    for li, (top, hw, z0, z1) in enumerate(((-1.2, 3.0, 7.95, 8.65), (-0.9, 2.9, 7.25, 7.95), (-0.6, 2.8, 6.55, 7.25), (-0.3, 2.7, 5.85, 6.55), (0.0, 2.6, 4.6, 5.85))):
        zs = [z0, z1] if z1 - z0 < 1.0 else [z0, z0 + 0.62, z1]
        for za, zb in zip(zs, zs[1:]):
            n = 4 + (li + (za > z0)) % 2
            xs = [-hw] + sorted(-hw + 2 * hw * (i + 0.3 * (rnd.random() - 0.5)) / n for i in range(1, n)) + [hw]
            for xa, xb in zip(xs, xs[1:]):
                block(T_, 'stone', (xa + 0.006, top - 0.17, za + 0.006), (xb - 0.006, top, zb), lin(GREY, 0.82 + 0.3 * rnd.random()), tile=3.0)
        block(S, 'stone', (-hw + 0.035, -2.0, z0 + 0.03), (hw - 0.035, top - 0.17, z1), lin(GREY, 0.62), tile=3.0)
    block(T_, 'stone', (10.55, -0.5, -W - 0.51), (12.45, -0.3, -W - 0.01), lin(GREY, 0.9), tile=3.0)
    block(T_, 'stone', (10.62, -0.86, -W - 1.01), (12.38, -0.66, -W - 0.51), lin(GREY, 0.8), tile=3.0)
    block(T_, 'stone', (10.7, -0.3, -W - 0.04), (12.3, 0.0, -W + 0.16), lin(GREY, 1.0), tile=3.0)


# ---- the frame inside -----------------------------------------------------------------------------------------------------
def frame(S, T_):
    wood = lambda k=1.0: lin(0x5a4230, k * (0.88 + 0.24 * rnd.random()))
    for x in (-8.1, -2.7, 2.7, 8.1):
        ytop = ry(x, 1.9) - 0.61
        for sd in (-1, 1):
            z = sd * 1.9; c = lin(0x4e382a, 0.9 + 0.2 * rnd.random())
            tube(S, [(x, y, z) for y in (FL, 1.0, 1.45)], [0.215, 0.21, 0.205], segs=8, up=(0, 0, 1), col=c, mat='wood', caps=(False, False))
            tube(S, [(x, y, z) for y in (1.45, 1.5, 1.82, 1.87)], [0.205, 0.235, 0.235, 0.2], segs=8, up=(0, 0, 1), mat='wood', caps=(False, False),
                 col=lambda i, k, p: lin(RED) if i in (1, 2) else c)                                  # a carved and painted band at the height of the eye
            for yy in (1.58, 1.74): tube(S, [(x, yy - 0.02, z), (x, yy + 0.02, z)], 0.245, segs=8, up=(0, 0, 1), col=lin(YELLOW, 0.9), mat='flat', caps=(False, False))
            tube(S, [(x, y, z) for y in (1.87, 2.9, 4.2, ytop)], [0.2, 0.195, 0.19, 0.185], segs=8, up=(0, 0, 1), col=c, mat='wood', caps=(False, True))
            boulder(S, (x, FL - 0.03, z), (0.62, 0.07, 0.62), lin(0x5a5f68))                          # the stone it stands on
            bar(T_, 'woodH', (x - 0.42, ytop - 0.14, z - 0.13), (x + 0.42, ytop, z + 0.13), wood(0.9))   # a bolster under the purlin
            for sx in (-1, 1): beam(T_, 'woodH', (x + sx * 0.14, ytop - 0.95, z), (x + sx * 0.9, ytop - 0.1, z), 0.1, 0.14, wood(), up=(0, 0, 1))
            beam(T_, 'woodH', (x, 2.2, z + sd * 0.16), (x, 2.94, z + sd * 0.95), 0.1, 0.14, wood(), up=(0, 1, -sd))                 # braces to the tie beam
        beam(T_, 'woodH', (x, 3.01, -W + T - 0.02), (x, 3.01, W - T + 0.02), 0.2, 0.26, wood(0.95), seg=1.2)                       # the tie beam, wall to wall
        beam(T_, 'woodH', (x, ytop - 0.3, -1.9), (x, ytop - 0.3, 1.9), 0.16, 0.2, wood(), seg=1.3)                                 # the collar between the heads of the posts
        if not any(abs(x - hx) < 0.1 for hx in LOUV):
            beam(T_, 'wood', (x, ytop - 0.2, 0), (x, ridge(x) - 0.72, 0), 0.14, 0.14, wood(), up=(0, 0, 1))
        for sd in (-1, 1):
            beam(T_, 'woodH', (x, ytop - 0.2, sd * 0.2), (x, ry(x, 1.0) - 0.45, sd * 1.0), 0.09, 0.12, wood(), up=(1, 0, 0))


# ---- gables, dragons --------------------------------------------------------------------------------------------------------
def dragon(S, T_, apex, e1, nrm, k, th=0.075):
    """A barge board that runs on past the ridge and ends as a dragon's head, sawn out of the plank and picked out in red and yellow.
    apex: where the boards cross; e1: the way the head looks (level); nrm: across the plank; k: its size."""
    apex, e1, nrm = Vector(apex), Vector(e1), Vector(nrm)
    to3 = lambda u, v, t: apex + e1 * (u * k) + UP * (v * k) + nrm * t
    dark = lin(0x30241c)
    flat = lambda r, t: (t if abs(nrm.x) > 0.5 else r, r, t if abs(nrm.z) > 0.5 else r)          # a disc lying on the plank
    pts, hw = spline([(-0.34, -0.38), (0.0, 0.0), (0.27, 0.36), (0.40, 0.76), (0.43, 1.12), (0.58, 1.42), (0.86, 1.53), (1.13, 1.47)], [0.15, 0.15, 0.14, 0.12, 0.115, 0.14, 0.125, 0.05])
    ribbon(S, pts, hw, to3, th, dark)
    pts, hw = spline([(0.55, 1.24), (0.82, 1.27), (1.04, 1.2)], [0.065, 0.045, 0.02])                          # the lower jaw
    ribbon(S, pts, hw, to3, th, dark)
    pts, hw = spline([(0.66, 1.56), (0.5, 1.72), (0.3, 1.78), (0.2, 1.68)], [0.07, 0.05, 0.035, 0.012])        # the crest, curling back
    ribbon(S, pts, hw, to3, th, dark)
    pts, hw = spline([(0.03, 0.05), (0.27, 0.36), (0.40, 0.76), (0.43, 1.12), (0.55, 1.36)], [0.06, 0.06, 0.05, 0.05, 0.03])
    ribbon(S, pts, hw, to3, th + 0.024, lin(RED), mat='flat')                                                  # a band of red down the neck
    for sgn in (-1, 1):
        ball(S, to3(0.80, 1.55, sgn * (th / 2 + 0.004)), flat(0.04 * k, 0.012), lin(YELLOW, 1.1), 'flat', segs=6, rings=4)
        for (u, v) in ((0.2, 0.3), (0.37, 0.62), (0.44, 0.96), (0.47, 1.24)):                                  # studs of yellow on the band
            ball(S, to3(u, v, sgn * (th / 2 + 0.014)), flat(0.026 * k, 0.008), lin(YELLOW), 'flat', segs=5, rings=3)
    tube(S, [to3(0.88, 1.36, 0), to3(1.08, 1.33, 0), to3(1.22, 1.4, 0), to3(1.27, 1.5, 0)], [0.022 * k, 0.02 * k, 0.014 * k, 0.004], segs=5, up=nrm, col=lin(RED, 1.2))


def gables(S, T_):
    dark = lin(0x30241c)
    for sx in (-1, 1):
        nrm = Vector((sx, 0, 0)); rg = ridge(XR)
        for sd in (1, -1):
            x = sx * (XR + (0.045 if sd > 0 else 0.125))
            a, b = rp(XR, -0.035, sd), rp(XR, 1.0, sd)
            a.x = b.x = x
            dn = (b - a).normalized(); n2 = Vector((0, dn.z * sd, -dn.y * sd)); n2 = n2 if n2.y > 0 else -n2
            beam(T_, 'wood', a - n2 * 0.07, b - n2 * 0.07 - dn * 0.1, 0.075, 0.3, dark, up=n2, seg=1.5)
            beam(S, 'flat', a + n2 * 0.045, b + n2 * 0.045 - dn * 0.3, 0.1, 0.05, lin(RED, 0.9), up=n2, seg=3)      # its upper edge picked out in red
            dragon(S, T_, (x, rg + 0.02, 0), (0, 0, -sd), nrm, 1.25, th=0.085)
        # the roof boards run out over the gable on the ends of the purlins and the ridge beam
        for (z, y) in ((0.0, rg - 0.62), (1.9, ry(XR, 1.9) - 0.49), (-1.9, ry(XR, 1.9) - 0.49), (W - 0.15, ry(XR, W - 0.15) - 0.42), (-W + 0.15, ry(XR, W - 0.15) - 0.42)):
            bar(T_, 'woodH', (sx * (L - 0.1), y - 0.11, z - 0.1), (sx * (XR + 0.02), y + 0.11, z + 0.1), lin(0x3a2c22))


# ---- the smoke louvres ------------------------------------------------------------------------------------------------------
def louvre(S, T_, hx):
    N, U, G = net('shingle'), net('woodH'), net('ground')
    dark, yb = lin(0x33271e), ridge(hx)
    zc = EW * (1 - SH)
    for sd in (-1, 1):
        beam(T_, 'woodH', rp(hx - LW - 0.1, SH, sd) + UP * 0.07, rp(hx + LW + 0.1, SH, sd) + UP * 0.07, 0.14, 0.2, dark)       # a curb round the hole
        for sx in (-1, 1):
            beam(T_, 'woodH', rp(hx + sx * (LW + 0.05), SH, sd) + UP * 0.07, (hx + sx * (LW + 0.05), yb + 0.1, 0), 0.1, 0.2, dark, up=(0, 1, sd))
            bar(T_, 'wood', (hx + sx * LW - 0.05, yb - 0.5, sd * zc - 0.05), (hx + sx * LW + 0.05, yb + 0.5, sd * zc + 0.05), dark)
        bar(T_, 'woodH', (hx - LW - 0.16, yb + 0.46, sd * zc - 0.06), (hx + LW + 0.16, yb + 0.56, sd * zc + 0.06), dark)
    x0, x1, ze, ye, yr = hx - LW - 0.4, hx + LW + 0.4, 0.95, yb + 0.3, yb + 0.98
    lp = lambda x, s, sd: Vector((x, ye + s * (yr - ye), sd * ze * (1 - s)))
    for sd in (-1, 1):
        for k in range(3):
            s0, s1 = k / 3, (k + 1) / 3; c = shingle_col()
            A, B, C, D = lp(x0, s0, sd) + UP * 0.04, lp(x1, s0, sd) + UP * 0.04, lp(x1, s1, sd), lp(x0, s1, sd)
            N.poly([A, B, C, D], c, UP, [(x0 / 3, k / 8), (x1 / 3, k / 8), (x1 / 3, (k + 1) / 8), (x0 / 3, (k + 1) / 8)])
            N.poly([A, B, lp(x1, s0, sd) - UP * (0.08 if k == 0 else 0), lp(x0, s0, sd) - UP * (0.08 if k == 0 else 0)], mul(c, 0.45), (0, -0.3, sd), [(0, 0)] * 4)
        P = [lp(x0, 0, sd), lp(x1, 0, sd), lp(x1, 1, sd), lp(x0, 1, sd)]
        U.poly([p - UP * 0.08 for p in P], lin(0x4a3828), -UP, [(p.x / 2, p.z / 2) for p in P])
        for x in (x0, x1):                                                       # barge boards
            beam(T_, 'wood', lp(x, -0.06, sd) - UP * 0.03, lp(x, 1.0, sd) - UP * 0.03, 0.06, 0.2, dark, up=(0, 1, sd))
        Q = [lp(x0, 0.28, sd), lp(x1, 0.28, sd), lp(x1, 1, sd), lp(x0, 1, sd)]    # a little snow, where the smoke has not melted it
        D = [0.0, 0.0, 0.07, 0.07]
        Q2 = [q + UP * (0.03 + d) for q, d in zip(Q, D)]
        G.poly(Q2, [snow_col(q.x, q.z) for q in Q2], UP, [(q.x / 5, q.z / 5) for q in Q2])
    for x in (x0, x1):
        S.add([(x, ye - 0.05, -ze * 0.9), (x, ye - 0.05, ze * 0.9), (x, yr - 0.08, 0)], [(0, 1, 2)], tint=dark, mat='wood', uv=[[(0, 0), (0.9, 0), (0.45, 0.4)]], auto=False)
        S.add([(x, ye - 0.05, -ze * 0.9), (x, ye - 0.05, ze * 0.9), (x, yr - 0.08, 0)], [(2, 1, 0)], tint=dark, mat='wood', uv=[[(0.45, 0.4), (0.9, 0), (0, 0)]], auto=False)
    beam(T_, 'woodH', (x0 - 0.04, yr + 0.02, 0), (x1 + 0.04, yr + 0.02, 0), 0.12, 0.1, dark)


# ---- the porch and its portal -------------------------------------------------------------------------------------------------
def pp(x, z):
    return Vector((x, PY - abs(x), z))


def zvalley(x):
    return EW * (1 - (PX - abs(x)) / (RY0 - EY))


def plait(S, p0, p1, side, depth, amp, period, r, cols, step=0.085, third=True):
    """Two bands plaited along the line p0..p1 on a face (side: across the line, in the face; depth: out of it), and a thin third one."""
    p0, p1, side, depth = Vector(p0), Vector(p1), Vector(side), Vector(depth)
    ln = (p1 - p0).length; n = max(8, round(ln / step)); k = TAU / period
    for sg, col in ((1, cols[0]), (-1, cols[1])):
        path = []
        for i in range(n + 1):
            t = ln * i / n
            path.append(p0 + (p1 - p0) * (i / n) + side * (sg * amp * math.sin(k * t)) + depth * (r * 0.55 + sg * r * 0.5 * math.cos(k * t)))
        tube(S, path, (r, r * 0.6), segs=5, up=depth, col=col, mat='flat')
        for q in (path[0], path[-1]):                                            # each band ends in a small head
            ball(S, tuple(q + depth * 0.01), (r * 1.7, r * 1.7, r * 1.1), col, 'flat', segs=6, rings=4)
    if third:
        path = []
        for i in range(n + 1):
            t = ln * i / n
            path.append(p0 + (p1 - p0) * (i / n) + side * (amp * 1.45 * math.sin(k * t / 2 + 0.8)) + depth * (r * 0.5 + r * 0.45 * math.sin(k * t + 0.4)))
        tube(S, path, r * 0.42, segs=4, up=depth, col=cols[2], mat='flat')


def porch(S, T_):
    N, U, G = net('shingle'), net('woodH'), net('ground')
    dark, wood = lin(0x30241c), lin(0x4e382a)
    NP = 14
    for sx in (-1, 1):
        nrm = Vector((sx, 1, 0)).normalized()
        for j in range(NP):                                                      # courses of shingles down each side, from the valley to the front
            xa, xb = PX * (1 - j / NP), PX * (1 - (j + 1) / NP); c = shingle_col()
            za, zb = zvalley(xa), zvalley(xb)
            n = max(1, math.ceil((ZF - zb) / 1.2))
            for i in range(n):
                f0, f1 = i / n, (i + 1) / n
                A, B = pp(sx * xa, za + (ZF - za) * f0) + UP * 0.05, pp(sx * xa, za + (ZF - za) * f1) + UP * 0.05
                C, D = pp(sx * xb, zb + (ZF - zb) * f1), pp(sx * xb, zb + (ZF - zb) * f0)
                N.poly([A, B, C, D], c, UP, [(A.z / 3, j / 8), (B.z / 3, j / 8), (C.z / 3, (j + 1) / 8), (D.z / 3, (j + 1) / 8)])
                lo = 0.12 if j == 0 else 0.0
                N.poly([A, B, B - UP * (0.05 + lo), A - UP * (0.05 + lo)], mul(c, 0.45), (sx, -0.3, 0), [(0, 0)] * 4)
        # the boards under it, as far as they are seen: before the wall
        zw = W + 0.02
        cut = lambda z: max(0.0, PX - (RY0 - EY) * (1 - min(z, EW) / EW))        # how far out the porch reaches at z
        zs = [zw, 5.2, EW, ZF]
        for z0, z1 in zip(zs, zs[1:]):
            P = [pp(0, z0), pp(sx * cut(z0), z0), pp(sx * cut(z1), z1), pp(0, z1)]
            U.poly([p - UP * 0.12 for p in P], lin(0x6a5038, 0.8), -UP, [(p.z / 2, p.x / 2) for p in P])
        P = [pp(sx * PX, EW), pp(sx * PX, ZF)]                                    # the edge of its eaves, beside the great roof
        U.poly([P[0] + UP * 0.05, P[1] + UP * 0.05, P[1] - UP * 0.14, P[0] - UP * 0.14], dark, (sx, 0, 0), [(0, 0)] * 4)
        # the snow on it: deep, and as deep as on the great roof where the two meet
        rows = [0.0, 0.08, 0.3, 0.55, 0.8, 0.93, 1.0]
        for t0, t1 in zip(rows, rows[1:]):
            xa, xb = PX * (1 - t0), PX * (1 - t1)
            za, zb = zvalley(xa), zvalley(xb)
            n = 4
            dep = lambda x, z: 0.25 + 0.05 * (1 - abs(x) / PX) + 0.06 * fbm(x * 0.9 + 4.0, z * 0.9, 2) - 0.1 * smooth(ZF - 0.5, ZF, z)
            for i in range(n):
                f0, f1 = i / n, (i + 1) / n
                P = [pp(sx * xa, za + (ZF - za) * f0), pp(sx * xa, za + (ZF - za) * f1), pp(sx * xb, zb + (ZF - zb) * f1), pp(sx * xb, zb + (ZF - zb) * f0)]
                D = [dep(p.x, p.z) for p in P]
                if i == 0: D[0] = D[3] = 0.25
                snow_quad(G, P, D)
                if i == n - 1:                                                   # its edge over the barge board
                    Q = [P[1] + UP * (0.02 + D[1]), P[2] + UP * (0.02 + D[2]), P[2] + Vector((0, 0.1, 0.14)), P[1] + Vector((0, 0.1, 0.14))]
                    G.poly(Q, [snow_col(q.x, q.z) for q in Q], (0, 0.4, 1), [(q.x / 5, q.z / 5) for q in Q])
            if t0 == 0.0:
                for (z0, z1) in ((EW + 0.02, ZF),):                              # and over the short eaves
                    A, B = pp(sx * PX, z0), pp(sx * PX, z1); o = Vector((sx, 0, 0))
                    Q = [A + UP * 0.27, B + UP * 0.17, B + o * 0.12 + UP * 0.1, A + o * 0.12 + UP * 0.12]
                    G.poly(Q, [snow_col(q.x, q.z) for q in Q], (sx, 0.5, 0), [(q.x / 5, q.z / 5) for q in Q])
                    Q = [Q[3], Q[2], B + o * 0.08 - UP * 0.02, A + o * 0.08 - UP * 0.02]
                    G.poly(Q, [snow_col(q.x, q.z) for q in Q], (sx, 0.1, 0), [(q.x / 5, q.z / 5) for q in Q])
        # barge boards crossing in two dragons' heads
        z = ZF + (0.04 if sx > 0 else 0.115)
        a, b = Vector((sx * (PX + 0.16), PY - PX - 0.16, z)), Vector((0, PY, z))
        dn = (b - a).normalized(); n2 = Vector((sx * 0.7071, 0.7071, 0))
        beam(T_, 'wood', a - n2 * 0.06, b - n2 * 0.06 - dn * 0.08, 0.07, 0.26, dark, up=n2, seg=1.4)
        beam(S, 'flat', a + n2 * 0.045, b + n2 * 0.045 - dn * 0.26, 0.095, 0.045, lin(RED, 0.9), up=n2, seg=3)
        dragon(S, T_, (0, PY + 0.02, z), (-sx, 0, 0), (0, 0, 1), 0.6, th=0.07)
        # the purlin on this side, a rafter under the overhang, a strut from the post
        beam(T_, 'woodH', (sx * 1.7, PY - 1.7 - 0.24, W + 0.05), (sx * 1.7, PY - 1.7 - 0.24, ZF + 0.02), 0.14, 0.16, wood)
        beam(T_, 'woodH', (sx * (PX - 0.1), PY - PX + 0.1 - 0.22, ZF - 0.14), (0, PY - 0.22, ZF - 0.14), 0.08, 0.14, wood, up=n2)
        beam(T_, 'woodH', (sx * 2.25, 2.35, 5.2), (sx * 2.25, 3.12, ZF - 0.1), 0.12, 0.12, wood, up=(0, 1, -1))
        # the portal: a great plank each side of the door, carved with plaited beasts; a block on its head
        bar(T_, 'wood', (sx * 1.9, 0.0, 4.8), (sx * 2.6, 2.86, 5.2), lin(0x3a2a20))
        bar(T_, 'woodH', (sx * 1.86, 0.0, 4.78), (sx * 2.64, 0.16, 5.24), lin(0x30241c))
        bar(T_, 'woodH', (sx * 1.84, 2.86, 4.78), (sx * 2.66, 3.0, 5.26), lin(0x30241c))
        for (xa, xb, ya, yb) in ((1.93, 1.98, 0.2, 2.82), (2.52, 2.57, 0.2, 2.82), (1.98, 2.52, 0.2, 0.25), (1.98, 2.52, 2.77, 2.82)):
            bar(S, 'flat', (sx * xa, ya, 5.2), (sx * xb, yb, 5.222), lin(RED, 0.85))
        plait(S, (sx * 2.25, 0.36, 5.2), (sx * 2.25, 2.66, 5.2), (1, 0, 0), (0, 0, 1), 0.14, 0.575, 0.032, (lin(0x8a3420), lin(0x9a7a54), lin(0xc09030)))
    # the beam over the door, carved along its front; the boarded gable on it; the ridge beam
    bar(T_, 'woodH', (-2.57, 3.0, W + 0.03), (2.57, 3.28, 5.24), lin(0x3a2a20))
    for yy in (3.03, 3.235): bar(S, 'flat', (-2.5, yy, 5.24), (2.5, yy + 0.022, 5.26), lin(RED, 0.85))
    plait(S, (-2.4, 3.14, 5.24), (2.4, 3.14, 5.24), (0, 1, 0), (0, 0, 1), 0.055, 0.48, 0.026, (lin(0x8a3420), lin(0xc09030), None), step=0.1, third=False)
    staves((-2.6, 0, 5.12), (1, 0, 0), (0, 0, 1), 5.2, lambda a: 3.28, lambda a: max(3.28, PY - abs(a - 2.6) - 0.1), [], wd=0.2)
    net('flat').poly([(-2.78, 3.1, W + 0.012), (2.78, 3.1, W + 0.012), (0, PY - 0.13, W + 0.012)], lin(0x1a1410), (0, 0, 1))      # the wall behind, up to the porch roof
    beam(T_, 'woodH', (0, PY - 0.24, W + 0.05), (0, PY - 0.24, ZF + 0.02), 0.16, 0.2, wood)
    bar(T_, 'wood', (-0.09, 3.28, 5.12), (0.09, PY - 0.3, 5.21), lin(0x30241c))                               # the king post the skull hangs on


# ---- the shields on the walls ---------------------------------------------------------------------------------------------------
def shield(S, c, nz, r, c1, c2, kind):
    """A round shield hung on a wall that faces nz along z: boards painted in one colour, in quarters or in halves, a rim of hide, an iron boss."""
    N = net('flat'); c = Vector(c); f = Vector((0, 0, nz)); seg = 16
    P = lambda a, rad, d: c + Vector((math.cos(a) * rad, math.sin(a) * rad, nz * d))
    rim = lin(0xb8a888, 0.8)
    for i in range(seg):
        a0, a1 = TAU * i / seg + 0.3, TAU * (i + 1) / seg + 0.3
        q = i * 4 // seg
        col = lin(c1) if kind == 0 or (kind == 1 and q % 2 == 0) or (kind == 2 and q < 2) else lin(c2)
        col = mul(col, 0.92 + 0.16 * ((i * 7) % 5) / 5)
        N.poly([P(a0, 0.08, 0.062), P(a1, 0.08, 0.062), P(a1, r - 0.04, 0.045), P(a0, r - 0.04, 0.045)], col, f)
        N.poly([P(a0, r - 0.04, 0.052), P(a1, r - 0.04, 0.052), P(a1, r, 0.045), P(a0, r, 0.045)], rim, f)
        N.poly([P(a0, r, 0.045), P(a1, r, 0.045), P(a1, r, 0.0), P(a0, r, 0.0)], mul(rim, 0.6), P(a0, 1, 0) - c)
    ball(S, tuple(c + f * 0.06), (0.095, 0.095, 0.075), lin(0x9a9ea6), 'metal', segs=8, rings=5)


def shields(S):
    cols = (0x8a1c1c, 0xc8a030, 0x1c4a7a, 0xe8e0d0); other = (0xe8e0d0, 0x1c1814, 0xe8e0d0, 0x8a1c1c)
    for e in (-1, 1):
        for i in range(4): shield(S, (e * (4.2 + i * 2.2), 1.6, W + 0.04), 1, 0.42, cols[i], other[i], (i + (e > 0)) % 3)
    for x, c1, c2, kind in ((-11.34, 0xc8a030, 0x8a1c1c, 1), (-10.39, 0xc8a030, 0x1c1814, 0), (-9.44, 0x1c4a7a, 0xe8e0d0, 2)):
        shield(S, (x, 1.15, -W - 0.04), -1, 0.36, c1, c2, kind)


def finish_hall(name, S, T_, ao, samples=48):
    """town.finish (bevel the woodwork, join it to the flat faces, bake the shading), with the number of rays to choose."""
    import bpy
    from lib import make_mesh, paint, shade
    a = make_mesh(name, S, smooth_angle=30.0); paint(a, S)
    b = make_mesh(name + 'Trim', T_, smooth_angle=30.0); paint(b, T_)
    bpy.context.view_layer.objects.active = b
    mod = b.modifiers.new('Bevel', 'BEVEL')
    mod.width = 0.011; mod.segments = 1; mod.limit_method = 'ANGLE'; mod.angle_limit = math.radians(40)
    bpy.ops.object.modifier_apply(modifier='Bevel')
    b.data.shade_smooth()
    mod = b.modifiers.new('Normals', 'WEIGHTED_NORMAL'); mod.keep_sharp = False; mod.weight = 60; mod.mode = 'FACE_AREA'
    bpy.ops.object.modifier_apply(modifier='Normals')
    bpy.ops.object.select_all(action='DESELECT')
    a.select_set(True); b.select_set(True); bpy.context.view_layer.objects.active = a
    bpy.ops.object.join()
    if samples: shade(a, dist=ao[0], strength=ao[1], samples=samples, floor=0.0, floor_k=0.5)
    return a


def hall(count=False):
    S, T_ = Soup(), Soup(); T_.plain = S
    tri = lambda fs: sum(len(f) - 2 for f in fs)
    last = [0, 0, 0]
    for fn in (foundation, banks, walls, raking_posts, steps, roof, snow, frame, gables, lambda S, T_: [louvre(S, T_, hx) for hx in LOUV], porch, shields):
        fn(S, T_) if fn not in (foundation, banks, snow, shields) else fn(S)
        if count:
            now = [tri(S.f), len(T_.f), sum(tri(n.f) for n in NETS.values())]
            print('COUNT %-14s plain %6d  bevelled boxes %5d faces  nets %6d' % (getattr(fn, '__name__', 'louvres'), now[0] - last[0], now[1] - last[1], now[2] - last[2]), flush=True)
            last = now
    if count: print('COUNT nets', {k: tri(n.f) for k, n in NETS.items()}, 'total plain', tri(S.f) + sum(tri(n.f) for n in NETS.values()), 'bevel faces', len(T_.f), flush=True)
    for mat, n in NETS.items(): n.flush(S, mat)
    return S, T_


def build():
    import os
    return [('hall', finish_hall('hall', *hall(), ao=(1.3, 0.6), samples=int(os.environ.get('LH_AO', '48'))))]
