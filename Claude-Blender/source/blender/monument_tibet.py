# Che La Monastery (src/levels/tibet.js): the assembly hall (dukhang) at the head of the great stair, and its kitchen.
# A Tibetan hall in the manner of Tashilhunpo or Sakya on a small scale: whitewashed walls that lean in as they rise, the
# dark red frieze of tamarisk twigs (penbey) under the roof between two white rows of beam ends, with gilt medallions;
# windows in black surrounds that widen to the foot, each under a canopy of beam ends and a pleated valance; a portico of
# tapering red columns with bracket capitals; on the roof the wheel of the Dharma between two deer, victory banners at the
# corners, a gilded roof with upturned corners over the sanctuary. Inside: the floor, the walls, eight pillars carrying
# painted beams and rafters, the gallery round three sides with its posts and rails.
# Both stand on the game's own plan, whose colliders stay in use: walls, openings, floors, columns, posts and rails here
# are where they are there (the walls lean in from the game's wall line at the ground, never out over it).
# Origins: 'hall' = the middle of the hall at the level its room is built on (the floor is 0.06 above, the ground 0.05
# below); x to the east, +z the front (south: the portico, the great stair). 'kitchen' = the middle of the kitchen at the
# level of its room; x along its width, +z its open front (turned towards the hall by the game).
import math
from mathutils import Vector
from lib import Soup, lathe
from town import lin, face, bar, prism, finish
from arms import tube, ball

TAU = math.tau
WHITE, CREAM, STONE = 0xfaf2e2, 0xf2e0b6, 0xd8d0c0
MAROON, RED, DKRED = 0x7a2420, 0xa01c1c, 0x5a1814
BLACK, SLATE, BROWN = 0x15120f, 0x2a2018, 0x3a2016
GOLD, GILT, BRASS = 0xd9b23a, 0xd8a62c, 0xc9a050
BLUE, GREEN, YELLOW = 0x24489a, 0x2a7a4a, 0xe0a82a
OAK, FLOOR = 0x9a5a34, 0x6a3a22
PENBEY = (0.27, 0.06, 0.11)                      # over the straw of the thatch texture: the dark red-brown of the twigs
UP, DOWN = (0, 1, 0), (0, -1, 0)


# ---- shapes --------------------------------------------------------------------------------------------------------------
def q4(S, mat, pts, col, want, uv=None):
    """One four-sided face, turned to face `want`."""
    a, b, c, d = (Vector(p) for p in pts)
    n = (b - a).cross(c - a)
    if n.length < 1e-10: n = (c - a).cross(d - a)
    if n.dot(Vector(want)) < 0:
        pts = list(pts)[::-1]; uv = list(uv)[::-1] if uv else None
    S.add(pts, [(0, 1, 2, 3)], tint=col, mat=mat, uv=[list(uv)] if uv else None, auto=False)


def tri(S, mat, pts, col, want):
    a, b, c = (Vector(p) for p in pts)
    n = (b - a).cross(c - a)
    if n.length < 1e-9: return
    if n.dot(Vector(want)) < 0: pts = [pts[0], pts[2], pts[1]]
    S.add(pts, [(0, 1, 2)], tint=col, mat=mat, auto=False)


def lines(a0, a1, cuts=(), step=1.3):
    """Places from a0 to a1 no further apart than step, with every cut among them."""
    pts = sorted({a0, a1} | {c for c in cuts if a0 + 1e-6 < c < a1 - 1e-6})
    out = [pts[0]]
    for p, q in zip(pts, pts[1:]):
        n = max(1, math.ceil((q - p) / step - 1e-6))
        out += [p + (q - p) * i / n for i in range(1, n + 1)]
    return out


def grid(S, mat, P, us, vs, col, want, holes=(), tile=2.0, cell=None):
    """A face over the grid us x vs, mapped by P(u, v), without the cells inside the holes (u0, u1, v0, v1). The baked shade
    is stored per vertex, so the grid is the measure of its detail. cell(u, v): a colour for each cell (hard edges)."""
    a, b, c = Vector(P(us[0], vs[0])), Vector(P(us[1], vs[0])), Vector(P(us[0], vs[1]))
    rev = (b - a).cross(c - a).dot(Vector(want)) < 0
    idx, verts, faces, uvs = {}, [], [], []
    def vert(i, j):
        if (i, j) not in idx: idx[(i, j)] = len(verts); verts.append(tuple(P(us[i], vs[j])))
        return idx[(i, j)]
    for j in range(len(vs) - 1):
        for i in range(len(us) - 1):
            uc, vc = (us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2
            if any(h[0] < uc < h[1] and h[2] < vc < h[3] for h in holes): continue
            ij = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if rev: ij.reverse()
            uv = [(us[p] / tile, vs[q] / tile) for p, q in ij]
            if cell: S.add([tuple(P(us[p], vs[q])) for p, q in ij], [(0, 1, 2, 3)], tint=cell(uc, vc), mat=mat, uv=[uv], auto=False)
            else: faces.append(tuple(vert(p, q) for p, q in ij)); uvs.append(uv)
    if faces: S.add(verts, faces, tint=col, mat=mat, uv=uvs, auto=False)


AX = {'x': 0, 'y': 1, 'z': 2}
def abox(S, lo, hi, col, mat='flat', skip='', seg=None, ends=None, tile=2.0):
    """A plain box, every face apart (hard edges). skip: the faces left out, of x X y Y z Z (a small letter: the low side);
    ends: {face: colour} for faces of another colour; seg: cut along its longest side (for the baked shade)."""
    lo, hi = tuple(min(a, b) for a, b in zip(lo, hi)), tuple(max(a, b) for a, b in zip(lo, hi))
    size = [hi[k] - lo[k] for k in range(3)]
    if min(size) < 1e-5: return
    ax = max(range(3), key=lambda k: size[k])
    n = max(1, math.ceil(size[ax] / seg)) if seg else 1
    for name in 'xXyYzZ':
        if name in skip: continue
        k, top = AX[name.lower()], name.isupper()
        a1, a2 = [q for q in range(3) if q != k]
        c = (ends or {}).get(name, col)
        want = [0, 0, 0]; want[k] = 1 if top else -1
        m = n if ax in (a1, a2) else 1
        for i in range(m):
            l2, h2 = list(lo), list(hi)
            if m > 1: l2[ax] = lo[ax] + size[ax] * i / m; h2[ax] = lo[ax] + size[ax] * (i + 1) / m
            pts = []
            for (s1, s2) in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = [0, 0, 0]; p[k] = hi[k] if top else lo[k]; p[a1] = (h2 if s1 else l2)[a1]; p[a2] = (h2 if s2 else l2)[a2]
                pts.append(tuple(p))
            q4(S, mat, pts, c, want, uv=[(p[a1] / tile + (p[k] / tile if k != 1 else 0), p[a2] / tile + (p[k] / tile if k == 1 else 0)) for p in pts])


def turned(S, c, prof, mat='flat', segs=14, mod=None):
    """A turned shape about the vertical through c = (x, z). prof: [(radius, height, colour of the band up to the next)]."""
    rows, cols = [], []
    for i, (r, y, col) in enumerate(prof[:-1]):
        r1, y1 = prof[i + 1][0], prof[i + 1][1]
        e = min(0.002, abs(y1 - y) * 0.2) * (1 if y1 >= y else -1)
        rows += [(r, y + (e if i else 0)), (r1, y1 - (e if i < len(prof) - 2 else 0))]; cols += [col, col]
    v, f = lathe(rows, c=(c[0], 0.0, c[1]), segs=segs, mod=mod)
    ys = [y for (_, y) in rows]
    def tint(p):
        k = min(range(len(ys)), key=lambda q: abs(ys[q] - p[1]))
        return cols[k]
    S.add(v, f, tint=tint, mat=mat)


def wedge(T_, x, z, axis, l0, l1, y0, y1, d, col, mat='wood'):
    """A bracket: a block along x or z, longer at the top than at the foot."""
    if axis == 'x': P = lambda l, y, s: (x + l, y, z + s)
    else: P = lambda l, y, s: (x + s, y, z + l)
    pts = [P(-l0 / 2, y0, -d / 2), P(l0 / 2, y0, -d / 2), P(l0 / 2, y0, d / 2), P(-l0 / 2, y0, d / 2),
           P(-l1 / 2, y1, -d / 2), P(l1 / 2, y1, -d / 2), P(l1 / 2, y1, d / 2), P(-l1 / 2, y1, d / 2)]
    prism(T_, mat, pts, col)


class Side:
    """One wall seen from outside: `a` runs along it from its left end, y up, o out. The outer face leans in by k a metre."""
    def __init__(s, og, right, out, width, k=0.0625, t=0.7, top=9.7):
        s.og, s.r, s.o, s.w, s.k, s.t, s.top = Vector(og), Vector(right), Vector(out), width, k, t, top
    def lean(s, y): return s.k * min(max(y, 0.0), s.top)
    def P(s, a, y, o=0.0): return tuple(s.og + s.r * a + Vector((0, y, 0)) + s.o * (o - s.lean(y)))
    def F(s, a, y):                                 # on the face itself, its ends drawn in to the corners
        l = s.lean(y); return s.P(min(max(a, l), s.w - l), y)
    def I(s, a, y, o=0.0): return tuple(s.og + s.r * a + Vector((0, y, 0)) - s.o * (s.t + o))      # on the inside face (o: into the room)


def wbar(S, sd, a0, a1, y0, y1, o0, o1, col, mat='flat', seg=2.6, tile=2.0):
    """A box lying against a wall, leaning with it."""
    if hasattr(S, 'plain') and min(a1 - a0, y1 - y0, o1 - o0) < 0.06: S = S.plain
    n = max(1, math.ceil((a1 - a0) / seg))
    verts, faces, uvs = [], [], []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        verts += [sd.P(a, y0, o0), sd.P(a, y1, o0), sd.P(a, y1, o1), sd.P(a, y0, o1)]
    for i in range(n):
        for k in range(4):
            p, q = i * 4 + k, i * 4 + (k + 1) % 4
            faces.append((p, q, q + 4, p + 4))
    faces.append((3, 2, 1, 0)); faces.append((n * 4, n * 4 + 1, n * 4 + 2, n * 4 + 3))
    coord = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        coord += [(a, y0 + o0), (a, y1 + o0), (a, y1 + o1 + (y1 - y0)), (a, y0 + o1 + (y1 - y0) * 2 + o1 - o0)]
    for f in faces: uvs.append([(coord[i][0] / tile, coord[i][1] / tile) for i in f])
    S.add(verts, faces, tint=col, mat=mat, uv=uvs)


def studs(S, sd, a0, a1, y0, y1, o0, o1, pitch, wid, side, end, top=False, shift=0.0):
    """A row of beam ends standing out of a wall: the end of each in its own colour (end: one colour or several in turn)."""
    n = max(1, round((a1 - a0) / pitch)); step = (a1 - a0) / n
    ends = end if isinstance(end, list) else [end]
    for i in range(n):
        a = a0 + (i + 0.5 + shift) * step
        if a + wid / 2 > a1 + 1e-6: continue
        A, B = a - wid / 2, a + wid / 2
        q4(S, 'flat', [sd.P(A, y0, o1), sd.P(B, y0, o1), sd.P(B, y1, o1), sd.P(A, y1, o1)], ends[i % len(ends)], sd.o)
        q4(S, 'flat', [sd.P(A, y0, o0), sd.P(A, y0, o1), sd.P(A, y1, o1), sd.P(A, y1, o0)], side, -sd.r)
        q4(S, 'flat', [sd.P(B, y0, o0), sd.P(B, y0, o1), sd.P(B, y1, o1), sd.P(B, y1, o0)], side, sd.r)
        q4(S, 'flat', [sd.P(A, y0, o0), sd.P(B, y0, o0), sd.P(B, y0, o1), sd.P(A, y0, o1)], side, DOWN)
        if top: q4(S, 'flat', [sd.P(A, y1, o0), sd.P(B, y1, o0), sd.P(B, y1, o1), sd.P(A, y1, o1)], side, UP)


def boss(S, sd, a, y, r, depth, col, o=0.0, segs=10, mat='metal', flat=False):
    """A round boss on a wall: a gilt medallion, the brass head of a nail."""
    prof = [(r, 0.0), (r * 0.9, depth * 0.5), (r * 0.55, depth * 0.85), (0.0, depth)] if not flat else [(r, 0.0), (r, depth), (r * 0.6, depth), (r * 0.5, depth * 1.6), (0.0, depth * 1.9)]
    v, f = lathe(prof, segs=segs)
    S.add([sd.P(a + p[0], y + p[2], o + p[1]) for p in v], f, tint=col, mat=mat)


def valance(S, P, a0, a1, drop, stripes, pitch=0.12, amp=0.035):
    """A pleated valance hanging from a0..a1. P(a, down, o) -> a point; stripes: [(share of the drop, colour)] from the top."""
    n = max(2, round((a1 - a0) / pitch))
    f0 = 0.0
    for share, col in stripes:
        f1 = f0 + share
        for i in range(n):
            aa, bb = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            oa, ob = (amp if i % 2 == 0 else -amp), (amp if i % 2 else -amp)
            g0, g1 = 0.35 + 0.65 * f0, 0.35 + 0.65 * f1                       # gathered at the top, loose at the hem
            k = 1.0 if i % 2 else 0.86
            S.add([P(aa, f0 * drop, oa * g0), P(bb, f0 * drop, ob * g0), P(bb, f1 * drop, ob * g1), P(aa, f1 * drop, oa * g1)], [(0, 1, 2, 3)],
                  tint=tuple(v * k for v in col), mat='cloth', auto=False)
        f0 = f1


SHAM_W = [(0.5, lin(0xf2ecdc)), (0.2, lin(0xb02a20)), (0.3, lin(BLUE))]            # the valance of a window: white, a red and a blue stripe
SHAM_Y = [(0.55, lin(YELLOW)), (0.2, lin(0xb02a20)), (0.25, lin(BLUE))]            # of the portico: saffron


def surround(S, sd, a0, a1, y0, y1, foot=None, o=0.03):
    """The black painted surround of an opening, wider at the foot (foot: where it ends below; None: on the ground)."""
    bk = lin(BLACK)
    yb = foot if foot is not None else -0.1
    yt = y1 + 0.14
    ext = lambda y: 0.52 + (0.3 - 0.52) * (y - yb) / (yt - yb)
    P = lambda a, y: sd.P(a, y, o)
    ya = y0 if foot is not None else yb
    for s, e in ((-1, a0), (1, a1)):
        q4(S, 'flat', [P(e + s * ext(ya), ya), P(e, ya), P(e, y1), P(e + s * ext(y1), y1)], bk, sd.o)
    q4(S, 'flat', [P(a0 - ext(y1), y1), P(a1 + ext(y1), y1), P(a1 + ext(yt), yt), P(a0 - ext(yt), yt)], bk, sd.o)
    if foot is not None: q4(S, 'flat', [P(a0 - ext(yb), yb), P(a1 + ext(yb), yb), P(a1 + ext(y0), y0), P(a0 - ext(y0), y0)], bk, sd.o)


def canopy(S, T_, sd, a0, a1, y, sham=SHAM_W, reach=1.0):
    """Over an opening whose head is at y: the lintel, a row of beam ends, a board, a slab of slate, the valance."""
    red, wh = lin(0x8a2018), lin(0xf2ecdc)
    wbar(T_, sd, a0 - 0.26, a1 + 0.26, y - 0.012, y + 0.13, -0.3, 0.08, red, 'wood', seg=9)
    studs(S, sd, a0 - 0.24, a1 + 0.24, y + 0.13, y + 0.24, 0.0, 0.2 * reach, 0.2, 0.1, lin(DKRED), wh)
    wbar(S, sd, a0 - 0.34, a1 + 0.34, y + 0.24, y + 0.34, -0.1, 0.3 * reach, lin(0x7a1c18), 'flat', seg=9)
    wbar(S, sd, a0 - 0.48, a1 + 0.48, y + 0.34, y + 0.41, -0.1, 0.42 * reach, lin(SLATE), 'flat', seg=9)
    if sham: valance(S, lambda a, dn, o: sd.P(a, y + 0.34 - dn, 0.42 * reach - 0.015 + o), a0 - 0.46, a1 + 0.46, 0.23, sham)


def leaf(S, T_, pl, a0, a1, y0, y1, col, strap, rows, per, ring=None, o=0.0):
    """A door leaf of planks standing open against the wall: straps across it with the heads of the nails, a ring to pull."""
    wbar(T_, pl, a0, a1, y0, y1, o, o + 0.07, col, 'wood', seg=9)
    for s in (a0 + 0.03, a1 - 0.09): wbar(S, pl, s, s + 0.06, y0 + 0.02, y1 - 0.02, o + 0.07, o + 0.082, tuple(v * 0.75 for v in col), 'wood', seg=9)
    for i in range(rows):
        yy = y0 + (y1 - y0) * (i + 0.5) / rows
        wbar(S, pl, a0 + 0.01, a1 - 0.01, yy - 0.045, yy + 0.045, o + 0.07, o + 0.084, strap, 'metal', seg=9)
        for k in range(per): boss(S, pl, a0 + (a1 - a0) * (k + 0.5) / per, yy, 0.05, 0.04, tuple(min(1.0, v * 1.15) for v in strap), o + 0.084, segs=6)
    if ring is not None:
        ym = (y0 + y1) / 2 - 0.2
        boss(S, pl, ring, ym, 0.12, 0.05, strap, o + 0.084, segs=10, flat=True)
        tube(S, [pl.P(ring + math.sin(TAU * k / 12) * 0.1, ym - 0.1 + math.cos(TAU * k / 12) * 0.1, o + 0.13) for k in range(13)], 0.014, segs=5, up=(0.3, 0.2, 1), col=strap, mat='metal', caps=(False, False))


def column(S, T_, x, z, y0, y1, r0=0.29, r1=0.22, segs=14):
    """A red column that tapers, on a block of stone: a gilt cushion at its foot, bands of gold and blue under its head."""
    R, G, B_ = lin(RED), lin(GILT), lin(BLUE)
    bar(T_, 'stone', (x - 0.31, y0 - 0.04, z - 0.31), (x + 0.31, y0 + 0.13, z + 0.31), lin(STONE, 0.85), tile=1.5)
    h = y1 - (y0 + 0.13)
    rr = lambda f: r0 + (r1 - r0) * f
    yy = lambda f: y0 + 0.13 + h * f
    f1, f2, f3, f4 = 1 - 0.46 / h, 1 - 0.40 / h, 1 - 0.26 / h, 1 - 0.20 / h
    turned(S, (x, z), [(r0 + 0.01, yy(0), G), (r0 + 0.035, y0 + 0.18, G), (r0, y0 + 0.24, R), (rr(0.3), yy(0.3), R), (rr(0.62), yy(0.62), R), (rr(f1), yy(f1), G), (rr(f2), yy(f2), B_), (rr(f3), yy(f3), G), (rr(f4), yy(f4), R), (r1, y1, None)], segs=segs)


def capital(S, T_, x, z, y, axis, d=0.32):
    """On a column's head at y: the block, the short bracket, the long bracket in two steps. Returns the height of its top (+0.62)."""
    G = lin(GILT)
    bar(T_, 'flat', (x - 0.24, y, z - 0.24), (x + 0.24, y + 0.12, z + 0.24), G)
    wedge(T_, x, z, axis, 0.62, 1.02, y + 0.12, y + 0.34, d, lin(GREEN), 'flat')
    wedge(T_, x, z, axis, 1.3, 1.7, y + 0.34, y + 0.47, d, lin(BLUE), 'flat')
    wedge(T_, x, z, axis, 1.92, 2.3, y + 0.47, y + 0.62, d, lin(BLUE, 1.25), 'flat')
    for (l, ya) in ((0.6, y + 0.125), (1.28, y + 0.345), (1.9, y + 0.475)):                    # a line of gold along the foot of each
        for s in (-1, 1):
            if axis == 'x': abox(S, (x - l / 2, ya, z + s * d / 2), (x + l / 2, ya + 0.035, z + s * (d / 2 + 0.012)), G, skip='xXyY' + ('z' if s > 0 else 'Z'))
            else: abox(S, (x + s * d / 2, ya, z - l / 2), (x + s * (d / 2 + 0.012), ya + 0.035, z + l / 2), G, skip='zZyY' + ('x' if s > 0 else 'X'))
    return y + 0.62


def gyaphib(S, w, d, h, y, ridge=0.4, up=0.6, curve=1.8):
    """The gilded roof over the sanctuary: eaves w x d at height y, the ridge along x, the four corners turned up; sheets of gilt
    copper in ribs down the slope, a ridge with a head at each end, the hips ending in a curl, the ganjira on the middle."""
    ew, ed, rx = w / 2, d / 2, w / 2 * ridge
    g, dk = lin(GOLD), lin(0x7a1c18)
    sides = [((-rx, 0), (rx, 0), (-ew, ed), (ew, ed)), ((rx, 0), (-rx, 0), (ew, -ed), (-ew, -ed)), ((-rx, 0), (-rx, 0), (-ew, -ed), (-ew, ed)), ((rx, 0), (rx, 0), (ew, ed), (ew, -ed))]
    def pt(sd, s, t, drop=0.0):
        tx, tz = sd[0][0] + (sd[1][0] - sd[0][0]) * s, sd[0][1] + (sd[1][1] - sd[0][1]) * s
        bx, bz = sd[2][0] + (sd[3][0] - sd[2][0]) * s, sd[2][1] + (sd[3][1] - sd[2][1]) * s
        return (tx + (bx - tx) * t, y + h * (1 - t) ** curve + up * abs(2 * s - 1) ** 4 * t ** 3 - drop, tz + (bz - tz) * t)
    NS, NT = 16, 6
    for sd in sides:
        out = ((sd[2][0] + sd[3][0]) / 2, 0.0, (sd[2][1] + sd[3][1]) / 2)
        for i in range(NS):
            c = tuple(v * (1.0 if i % 2 else 0.66) for v in g)
            for j in range(NT):
                for drop in (0.0, 0.09):
                    if drop and j < 2: continue
                    P4 = [pt(sd, i / NS, j / NT, drop), pt(sd, (i + 1) / NS, j / NT, drop), pt(sd, (i + 1) / NS, (j + 1) / NT, drop), pt(sd, i / NS, (j + 1) / NT, drop)]
                    for t3 in ((P4[0], P4[1], P4[2]), (P4[0], P4[2], P4[3])): tri(S, 'flat' if drop else 'metal', list(t3), dk if drop else c, DOWN if drop else UP)
            q4(S, 'metal', [pt(sd, i / NS, 1.0), pt(sd, (i + 1) / NS, 1.0), pt(sd, (i + 1) / NS, 1.0, 0.09), pt(sd, i / NS, 1.0, 0.09)], tuple(v * 0.8 for v in g), out)
    for sd in sides[:2]:                                                       # the hips, each ending in a curl turned up
        for s in (0.0, 1.0):
            P = [Vector(pt(sd, s, j / NT)) + Vector((0, 0.05, 0)) for j in range(NT + 1)]
            dr = Vector((P[-1].x - P[-2].x, 0, P[-1].z - P[-2].z)).normalized()
            P += [P[-1] + dr * 0.22 + Vector((0, 0.14, 0)), P[-1] + dr * 0.34 + Vector((0, 0.4, 0)), P[-1] + dr * 0.26 + Vector((0, 0.62, 0))]
            tube(S, P, [0.085] * (NT + 1) + [0.08, 0.06, 0.025], segs=6, col=g, mat='metal')
    yr = y + h + 0.06
    tube(S, [(-rx - 0.2, yr, 0), (rx + 0.2, yr, 0)], 0.13, segs=8, up=(0, 0, 1), col=g, mat='metal')
    for s in (-1, 1):
        ball(S, (s * (rx + 0.22), yr + 0.1, 0), (0.17, 0.2, 0.15), g, 'metal', segs=8, rings=5)
        tube(S, [(s * (rx + 0.25), yr + 0.2, 0), (s * (rx + 0.42), yr + 0.42, 0), (s * (rx + 0.36), yr + 0.66, 0)], [0.09, 0.06, 0.02], segs=6, up=(0, 0, 1), col=g, mat='metal')
    lt = tuple(min(1.0, v * 1.2) for v in g)
    turned(S, (0, 0), [(0.36, yr - 0.02, g), (0.4, yr + 0.1, lt), (0.2, yr + 0.2, g), (0.17, yr + 0.34, lt), (0.33, yr + 0.56, lt), (0.36, yr + 0.7, g), (0.24, yr + 0.86, g), (0.1, yr + 0.94, lt), (0.2, yr + 1.03, g),
                       (0.1, yr + 1.12, lt), (0.15, yr + 1.2, g), (0.05, yr + 1.3, lt), (0.1, yr + 1.42, lt), (0.0, yr + 1.62, None)], mat='metal', segs=12)


def gyaltsen(S, x, y, z):
    """A victory banner of gilt copper: a drum hung with three pleated valances under a small dome and a jewel."""
    g = lin(GOLD); dk, lt = tuple(v * 0.62 for v in g), tuple(min(1.0, v * 1.2) for v in g)
    pleat = lambda px, py, pz, r, th: ((px * 1.07, py, pz * 1.07) if round(th / TAU * 16) % 2 else (px * 0.95, py, pz * 0.95)) if r > 0.2 else (px, py, pz)
    turned(S, (x, z), [(0.38, y, dk), (0.4, y + 0.07, g), (0.25, y + 0.16, g), (0.25, y + 0.24, lt), (0.31, y + 0.26, g), (0.34, y + 0.62, dk), (0.27, y + 0.64, lt), (0.31, y + 0.67, g), (0.34, y + 1.02, dk),
                       (0.27, y + 1.04, lt), (0.31, y + 1.07, g), (0.33, y + 1.4, lt), (0.36, y + 1.44, g), (0.2, y + 1.6, g), (0.07, y + 1.68, lt), (0.13, y + 1.78, lt), (0.05, y + 1.88, g), (0.0, y + 2.1, None)],
           mat='metal', segs=16, mod=lambda px, py, pz, r, th: pleat(px, py - 0.0, pz, r, th) if (y + 0.25 < py < y + 1.42) else (px, py, pz))


def wheel(S, x, y, z, R=0.72):
    """The wheel of the Dharma, facing +z, on a lotus: eight spokes, the rim, a jewel at the end of each spoke."""
    g = lin(GOLD); lt = tuple(min(1.0, v * 1.2) for v in g)
    turned(S, (x, z), [(0.5, y, g), (0.52, y + 0.07, lt), (0.3, y + 0.16, g), (0.2, y + 0.24, lt), (0.3, y + 0.34, lt), (0.1, y + 0.42, g), (0.07, y + 0.6, None)], mat='metal', segs=12)
    cy = y + 0.5 + R
    tube(S, [(x + math.cos(TAU * k / 20) * R, cy + math.sin(TAU * k / 20) * R, z) for k in range(21)], (0.06, 0.08), segs=6, up=(0, 0, 1), col=g, mat='metal', caps=(False, False))
    for k in range(8):
        a = TAU * k / 8; c, s = math.cos(a), math.sin(a)
        tube(S, [(x + c * 0.1, cy + s * 0.1, z), (x + c * (R + 0.1), cy + s * (R + 0.1), z)], [0.045, 0.03], segs=5, up=(0, 0, 1), col=lt, mat='metal')
        ball(S, (x + c * (R + 0.16), cy + s * (R + 0.16), z), 0.075, g, 'metal', segs=6, rings=4)
    ball(S, (x, cy, z), (0.17, 0.17, 0.11), lt, 'metal', segs=10, rings=6)


def deer(S, x, y, z, f, horn=False, k=1.3):
    """A deer lying with its legs folded under it, its head raised towards the wheel (f: +1 or -1, the way it looks along x)."""
    g = lin(GOLD); lt = tuple(min(1.0, v * 1.15) for v in g)
    P = lambda a, b, c=0.0: (x + f * a * k, y + b * k, z + c * k)
    tube(S, [P(-0.52, 0.27), P(-0.4, 0.3), P(-0.1, 0.33), P(0.18, 0.36), P(0.34, 0.42), P(0.4, 0.5)], [(0.1 * k, 0.1 * k), (0.2 * k, 0.2 * k), (0.21 * k, 0.21 * k), (0.2 * k, 0.21 * k), (0.15 * k, 0.17 * k), (0.09 * k, 0.1 * k)], segs=8, up=(0, 0, 1), col=g, mat='metal')
    tube(S, [P(0.3, 0.45), P(0.4, 0.66), P(0.47, 0.86), P(0.5, 0.98)], [0.12 * k, 0.09 * k, 0.075 * k, 0.07 * k], segs=7, up=(0, 0, 1), col=g, mat='metal')
    tube(S, [P(0.44, 1.0), P(0.56, 1.03), P(0.7, 1.04), P(0.78, 1.03)], [(0.085 * k, 0.07 * k), (0.085 * k, 0.09 * k), (0.055 * k, 0.06 * k), (0.035 * k, 0.04 * k)], segs=7, up=(0, 0, 1), col=lt, mat='metal')
    for s in (-1, 1):
        tube(S, [P(0.47, 1.07, s * 0.06), P(0.4, 1.2, s * 0.13), P(0.38, 1.26, s * 0.15)], [0.035 * k, 0.04 * k, 0.012 * k], segs=5, up=(0, 0, 1), col=g, mat='metal')        # ears
        tube(S, [P(0.22, 0.24, s * 0.15), P(0.42, 0.12, s * 0.14), P(0.62, 0.05, s * 0.12)], [0.07 * k, 0.05 * k, 0.035 * k], segs=5, up=(0, 0, 1), col=g, mat='metal')      # forelegs, folded forward
        ball(S, P(-0.3, 0.2, s * 0.17), (0.2 * k, 0.15 * k, 0.09 * k), g, 'metal', segs=7, rings=5)                                                                       # haunches
        tube(S, [P(-0.2, 0.08, s * 0.2), P(0.04, 0.05, s * 0.21)], [0.05 * k, 0.035 * k], segs=5, up=(0, 0, 1), col=g, mat='metal')
    ball(S, P(-0.56, 0.36), 0.06 * k, lt, 'metal', segs=6, rings=4)                                                                                                       # the tail
    if horn: tube(S, [P(0.5, 1.1), P(0.47, 1.3), P(0.4, 1.46)], [0.03 * k, 0.025 * k, 0.008 * k], segs=5, up=(0, 0, 1), col=lt, mat='metal')
    abox(S, (x - 0.75 * k, y - 0.02, z - 0.3 * k), (x + 0.75 * k, y + 0.08, z + 0.3 * k), tuple(v * 0.8 for v in g), 'metal', skip='y')


def hanging(S, x, z, y0, y1, cols, r=0.34):
    """Round a pillar: a drum of silk in bands of colour, pleated, a frill between the bands."""
    n = len(cols); hh = (y1 - y0) / n
    prof = []
    for i, c in enumerate(cols):
        ya = y1 - i * hh
        prof += [(r * 0.86, ya, c), (r, ya - 0.05, c), (r * 1.04, ya - hh + 0.1, lin(GILT)), (r * 1.12, ya - hh + 0.02, c)]
    prof.append((r * 1.12, y0, None))
    pleat = lambda px, py, pz, rr, th: (px * 1.06, py, pz * 1.06) if round(th / TAU * 16) % 2 else (px * 0.94, py, pz * 0.94)
    turned(S, (x, z), prof, mat='cloth', segs=16, mod=pleat)


# ---- the hall --------------------------------------------------------------------------------------------------------------
W2, D2, T, HC, GH = 13.0, 9.0, 0.7, 7.0, 3.66
SIDES = {'s': Side((-W2, 0, D2), (1, 0, 0), (0, 0, 1), 26.0), 'n': Side((W2, 0, -D2), (-1, 0, 0), (0, 0, -1), 26.0),
         'e': Side((W2, 0, D2), (0, 0, -1), (1, 0, 0), 18.0), 'w': Side((-W2, 0, -D2), (0, 0, 1), (-1, 0, 0), 18.0)}
# the openings of room() in tibet.js, along each wall from its left end seen from outside: (a0, a1, y0, y1, kind)
OPEN = {'s': [(11.3, 14.7, 0.0, 3.4, 'door'), (2.7, 4.3, 4.5, 5.7, 'win'), (21.7, 23.3, 4.5, 5.7, 'win')],
        'n': [(4.1, 5.9, 0.0, 2.4, 'side')],
        'e': [(6.5, 8.3, 0.0, 2.4, 'side'), (3.6, 5.2, 4.5, 5.7, 'win'), (10.2, 11.8, 4.5, 5.7, 'win')],
        'w': [(8.2, 9.8, 4.5, 5.7, 'win'), (12.8, 14.4, 4.5, 5.7, 'win')]}


def shell(S, T_, sides, opens, top, wall_tint, inner, y_in0, y_in1, foot=-0.12, cuts_in=()):
    """The four walls: the outside faces leaning in, the inside faces upright, the sides of every opening between them."""
    wh = lin(WHITE)
    for key, sd in sides.items():
        ops = opens.get(key, [])
        holes = [o[:4] for o in ops]
        us = lines(0.0, sd.w, [c for o in ops for c in o[:2]], 1.35)
        grid(S, 'plaster', sd.F, us, lines(foot, top, [0.0] + [c for o in ops for c in o[2:4]], 1.25), wall_tint, sd.o, holes, tile=3.0)
        ui = lines(sd.t, sd.w - sd.t, [c for o in ops for c in o[:2]], 1.35)
        grid(S, 'plaster', sd.I, ui, lines(y_in0, y_in1, list(cuts_in) + [c for o in ops for c in o[2:4]], 1.3), None, -sd.o, holes, tile=3.0, cell=inner)
        for (a0, a1, y0, y1, kind) in ops:
            ys = lines(y0, y1, (), 0.9)
            rv = tuple(v * 0.94 for v in wh)
            for ya, yb in zip(ys, ys[1:]):
                q4(S, 'plaster', [sd.P(a0, ya), sd.I(a0, ya), sd.I(a0, yb), sd.P(a0, yb)], rv, sd.r, uv=[(0, ya / 3), (0.23, ya / 3), (0.23, yb / 3), (0, yb / 3)])
                q4(S, 'plaster', [sd.P(a1, ya), sd.I(a1, ya), sd.I(a1, yb), sd.P(a1, yb)], rv, -sd.r, uv=[(0, ya / 3), (0.23, ya / 3), (0.23, yb / 3), (0, yb / 3)])
            q4(S, 'plaster', [sd.P(a0, y1), sd.P(a1, y1), sd.I(a1, y1), sd.I(a0, y1)], tuple(v * 0.8 for v in wh), DOWN, uv=[(0, 0), (0.5, 0), (0.5, 0.23), (0, 0.23)])
            if y0 > 0.5: q4(S, 'plaster', [sd.P(a0, y0), sd.P(a1, y0), sd.I(a1, y0), sd.I(a0, y0)], wh, UP, uv=[(0, 0), (0.5, 0), (0.5, 0.23), (0, 0.23)])


def frieze(S, sd, y0, deep=1.34, med=2.3, gap=0.36, upper=True, row_h=0.25, stud=0.15, mr=0.27, low=0.1, cap=0.14):
    """Under the roof line, from y0 up: a ledge, a row of white beam ends, the band of tamarisk twigs with its gilt medallions,
    a second row of beam ends, the slate and the clay that cover it. Returns the height of its top."""
    dk, wh, sl = lin(0x34160f), lin(0xf4eee0), lin(SLATE)
    def span(y, o): l = sd.lean(y); return l - o, sd.w - l + o
    def ledge(ya, yb, o, col, back=-0.25): a, b = span((ya + yb) / 2, o); wbar(S, sd, a, b, ya, yb, back, o, col, 'flat', seg=6.6)
    def row(ya, yb):
        a, b = span((ya + yb) / 2, 0.02)
        wbar(S, sd, a, b, ya, yb, -0.25, 0.02, dk, 'flat', seg=6.6)
        e = (yb - ya - stud) / 2
        studs(S, sd, a + 0.1, b - 0.1, ya + e, yb - e, 0.02, 0.13, gap, stud, tuple(v * 0.7 for v in wh), wh)
    y = y0
    ledge(y, y + low, 0.07, sl); y += low
    row(y, y + row_h); y += row_h
    ledge(y, y + 0.09, 0.09, sl); y += 0.09
    a, b = span(y + deep / 2, 0.03)
    def twigs(p):
        k = 0.86 + 0.24 * (math.sin(p[0] * 12.9898 + p[1] * 78.233 + p[2] * 37.719) * 43758.5453 % 1.0)
        return tuple(v * k for v in PENBEY)
    grid(S, 'thatch', lambda u, v: sd.P(u, v, 0.03), lines(a, b, (), 1.5), lines(y, y + deep, (), 0.7), twigs, sd.o, tile=0.8)
    if med:
        n = max(2, round((b - a) / med))
        for i in range(n): boss(S, sd, a + (b - a) * (i + 0.5) / n, y + deep / 2, mr, 0.07, lin(GOLD), 0.03, segs=14 if mr > 0.2 else 8)
    y += deep
    ledge(y, y + 0.09, 0.09, sl); y += 0.09
    if upper: row(y, y + row_h); y += row_h
    ledge(y, y + 0.11, 0.17, sl); y += 0.11
    ledge(y, y + cap, 0.09, lin(0xd9cfb6)); y += cap
    return y


def hall():
    S, T_ = Soup(), Soup(); T_.plain = S
    wh, red, gilt = lin(WHITE), lin(RED), lin(GILT)
    def wall_tint(p):                                 # whitewash, dusty towards the ground
        k = 0.84 + 0.16 * min(1.0, max(0.0, (p[1] + 0.1) / 1.6))
        return tuple(v * k for v in wh)
    def inner(u, v):                                  # inside: a dark red dado under a line of gold and blue, cream above, a painted band under the ceiling
        if v < 1.0: return lin(0xa03428, 1.2)
        if v < 1.07: return gilt
        if v < 1.14: return lin(BLUE)
        if v < 6.2: return lin(CREAM)
        if v < 6.27: return lin(BLUE)
        if v < 6.34: return gilt
        return lin(0x8a2a22)
    shell(S, T_, SIDES, OPEN, 7.2, wall_tint, inner, 0.06, HC, cuts_in=(1.0, 1.07, 1.14, 6.2, 6.27, 6.34))
    top = 0.0
    for key, sd in SIDES.items():
        top = frieze(S, sd, 7.2)
        for (a0, a1, y0, y1, kind) in OPEN[key]:
            if kind == 'win':
                surround(S, sd, a0, a1, y0, y1, foot=y0 - 0.32)
                canopy(S, T_, sd, a0, a1, y1)
                fr = lin(0x7a1c18)
                for (b0, b1) in ((a0, a0 + 0.06), (a1 - 0.06, a1)): wbar(T_, sd, b0, b1, y0, y1, -0.26, -0.14, fr, 'wood', seg=9)
                wbar(T_, sd, a0, a1, y1 - 0.06, y1, -0.26, -0.14, fr, 'wood', seg=9)
                wbar(T_, sd, a0 - 0.1, a1 + 0.1, y0 - 0.07, y0 + 0.012, -0.3, 0.09, fr, 'wood', seg=9)
            elif kind == 'side':
                surround(S, sd, a0, a1, y0, y1)
                canopy(S, T_, sd, a0, a1, y1)
                leaf(S, T_, sd, a1 + 0.03, a1 + 1.75, 0.02, y1 - 0.04, lin(0x8a5a36), lin(0x3a3632), 3, 4, ring=a1 + 1.45, o=0.035)
                wbar(S, sd, a0, a1, -0.1, 0.0, -0.36, 0.0, lin(STONE, 0.85), 'stone', seg=9)                             # the sill, and a stone before it
                wbar(T_, sd, a0 - 0.2, a1 + 0.2, -0.12, -0.025, 0.0, 0.36, lin(STONE, 0.8), 'stone', seg=9)
    # ---- floors: boards inside, the sills of the doors level with the game's --------------------------------------------
    fl = lin(0x9a623a, 1.2)
    grid(S, 'woodH', lambda u, v: (u, 0.06, v), lines(-12.3, 12.3, (), 1.4), lines(-8.3, 8.3, (), 1.4), fl, UP)
    abox(S, (-1.7, 0.0, 8.3), (1.7, 0.06, 8.65), fl, 'woodH', skip='xXyz')                                             # the tongue of the floor in each doorway, then the sill
    abox(S, (12.3, 0.0, 0.7), (12.65, 0.06, 2.5), fl, 'woodH', skip='xzZy')
    abox(S, (7.1, 0.0, -8.65), (8.9, 0.06, -8.3), fl, 'woodH', skip='xXyZ')
    st = lin(STONE, 0.9)
    abox(S, (-1.7, -0.1, 8.6), (1.7, 0.0, 8.99), st, 'stone', skip='xXyzZ', tile=1.5)
    abox(S, (-7.0, -0.1, 8.99), (7.0, 0.0, 9.41), st, 'stone', skip='yz', seg=1.2, tile=1.5)                           # the step along the portico
    face(S, 'stone', (-7.6, -0.015, 9.41), (0, 0, 3.05), (15.2, 0, 0), lin(0xcfc6b4, 0.9), step=0.8, tile=1.5)         # its flags
    abox(S, (-7.6, -0.1, 9.41), (7.6, -0.015, 12.46), lin(0xcfc6b4, 0.75), 'stone', skip='yYz', tile=1.5)
    # ---- the roof: clay on the flat, the raised roof of the sanctuary under its gilded cover ----------------------------
    face(S, 'plaster', (-12.3, 9.4, -8.3), (0, 0, 16.6), (24.6, 0, 0), lin(0xb9a98c), step=3.2, tile=3.0)
    lw, ld, ly = 4.5, 3.2, 11.2
    box = {'s': Side((-lw, 0, ld), (1, 0, 0), (0, 0, 1), 2 * lw, k=0), 'n': Side((lw, 0, -ld), (-1, 0, 0), (0, 0, -1), 2 * lw, k=0),
           'e': Side((lw, 0, ld), (0, 0, -1), (1, 0, 0), 2 * ld, k=0), 'w': Side((-lw, 0, -ld), (0, 0, 1), (-1, 0, 0), 2 * ld, k=0)}
    for key, sd in box.items():
        grid(S, 'plaster', sd.P, lines(0, sd.w, (), 1.6), lines(9.4, 9.96, (), 1.0), lin(0xf2ead8), sd.o, tile=3.0)
        frieze(S, sd, 9.96, deep=0.44, med=1.5, gap=0.4, upper=False, mr=0.15)
        n = 3 if sd.w > 7 else 2
        for i in range(n):                                                      # small windows, black
            a = sd.w * (i + 0.5) / n
            q4(S, 'flat', [sd.P(a - 0.42, 9.5, 0.03), sd.P(a + 0.42, 9.5, 0.03), sd.P(a + 0.34, 9.9, 0.03), sd.P(a - 0.34, 9.9, 0.03)], lin(BLACK), sd.o)
    gyaphib(S, 11.6, 8.4, 1.75, ly)
    # ---- the ornaments of the roof ----------------------------------------------------------------------------------------
    zf = D2 - SIDES['s'].lean(top) - 0.5
    abox(S, (-3.1, top - 0.05, zf - 0.42), (3.1, top + 0.2, zf + 0.42), lin(0x7a1c18), 'flat', skip='y', seg=1.5)
    abox(S, (-3.2, top + 0.2, zf - 0.5), (3.2, top + 0.27, zf + 0.5), lin(GOLD, 0.8), 'metal', skip='y', seg=1.5)
    wheel(S, 0.0, top + 0.27, zf)
    deer(S, -2.1, top + 0.27, zf, 1, horn=True); deer(S, 2.1, top + 0.27, zf, -1)
    for sx in (-1, 1):
        for sz in (-1, 1): gyaltsen(S, sx * (W2 - 1.15), top - 0.02, sz * (D2 - 1.15))
    # ---- the portico -------------------------------------------------------------------------------------------------------
    ZC, YB = 11.4, 4.08                                # the line of the columns; the foot of the beams
    for px in (-6.0, -2.4, 2.4, 6.0):
        column(S, T_, px, ZC, -0.015, YB - 0.62)
        capital(S, T_, px, ZC, YB - 0.62, 'x')
        bar(T_, 'woodH', (px - 0.13, YB, 8.7), (px + 0.13, YB + 0.34, ZC - 0.16), red)                                # a beam from each column to the wall
    for sx in (-1, 1): bar(T_, 'woodH', (sx * 7.12 - 0.13, YB, 8.7), (sx * 7.12 + 0.13, YB + 0.34, ZC - 0.16), red)
    bar(T_, 'woodH', (-7.25, YB, ZC - 0.16), (7.25, YB + 0.34, ZC + 0.16), red, seg=1.2)                             # the beam on the columns, the plate on the wall
    bar(T_, 'woodH', (-7.25, YB, 8.62), (7.25, YB + 0.34, 8.9), red, seg=2.4)
    for i, x0 in enumerate([-7.0 + k * 0.5 for k in range(28)]):                                                    # the beam painted in panels, where it shows between the columns from inside
        abox(S, (x0 + 0.05, YB + 0.06, ZC - 0.172), (x0 + 0.45, YB + 0.28, ZC - 0.16), lin(BLUE if i % 2 else GREEN), skip='xXyYZ')
    yr = YB + 0.34
    dk, whs = lin(0x7a1c18), lin(0xf4eee0)
    n = 44
    for i in range(n + 1):                                                                                           # rafters from the wall over the beam, their ends white
        x = -7.2 + 14.4 * i / n
        abox(S, (x - 0.055, yr, 8.7), (x + 0.055, yr + 0.12, ZC + 0.4), dk, skip='Yz', ends={'Z': whs}, seg=1.6)
    face(S, 'woodH', (-7.25, yr + 0.12, 8.6), (14.5, 0, 0), (0, 0, ZC + 0.16 - 8.6), lin(0x6a1c18), step=1.3)        # the boards on them, seen from below
    P_s = Side((-W2, 0, ZC + 0.16), (1, 0, 0), (0, 0, 1), 26.0, k=0)                                                # the front of the portico, and its two ends
    P_e = Side((7.25, 0, ZC + 0.16), (0, 0, -1), (1, 0, 0), ZC + 0.16 - 8.7, k=0)
    P_w = Side((-7.25, 0, 8.7), (0, 0, 1), (-1, 0, 0), ZC + 0.16 - 8.7, k=0)
    for sd, a0, a1 in ((P_e, 0.0, P_e.w), (P_w, 0.0, P_w.w)):
        studs(S, sd, a0 + 0.1, a1 - 0.1, yr, yr + 0.12, 0.0, 0.24, 0.33, 0.11, dk, whs)
    for sd, a0, a1 in ((P_s, 5.75, 20.25), (P_e, 0.0, P_e.w), (P_w, 0.0, P_w.w)):
        e = 0.42 if sd is P_s else 0.0
        b0, b1 = (a0 - e, a1 + e) if sd is P_s else ((a0 - 0.42, a1) if sd is P_e else (a0, a1 + 0.42))
        wbar(S, sd, b0, b1, yr + 0.12, yr + 0.24, -0.3, 0.3, dk, 'flat', seg=3)
        studs(S, sd, a0, a1, yr + 0.125, yr + 0.235, 0.3, 0.42, 0.33, 0.11, lin(DKRED), [lin(BLUE), lin(GREEN)], shift=0.0)
        c0, c1 = (a0 - 0.56, a1 + 0.56) if sd is P_s else ((a0 - 0.56, a1) if sd is P_e else (a0, a1 + 0.56))
        wbar(S, sd, c0, c1, yr + 0.24, yr + 0.34, -0.3, 0.56, lin(SLATE), 'flat', seg=3)
        d0, d1 = (a0 - 0.26, a1 + 0.26) if sd is P_s else ((a0 - 0.26, a1) if sd is P_e else (a0, a1 + 0.26))
        valance(S, lambda a, dn, o, sd=sd: sd.P(a, yr - dn, 0.26 + o), d0, d1, 0.3, SHAM_Y)
    face(S, 'plaster', (-7.75, yr + 0.34, 8.5), (0, 0, ZC + 0.16 + 0.5 - 8.5), (15.5, 0, 0), lin(0xb9a98c), step=2.2, tile=3.0)       # clay on the portico's roof
    # ---- the great door: its frame, the tiers of beam ends over it, the two leaves standing open against the wall --------
    DZ = 9.04
    D_s = Side((-W2, 0, DZ), (1, 0, 0), (0, 0, 1), 26.0, k=0)
    fr = lin(0xb02a1e)
    for s in (-1, 1): bar(T_, 'wood', (s * 1.69, 0.0, 8.7), (s * 1.94, 3.4, DZ), fr, seg=1.2)
    bar(T_, 'woodH', (-2.1, 3.388, 8.66), (2.1, 3.64, DZ + 0.02), fr)
    wbar(S, D_s, 10.9, 15.1, 3.64, 3.73, -0.3, 0.06, gilt, 'flat', seg=9)
    studs(S, D_s, 10.95, 15.05, 3.73, 3.85, 0.0, 0.16, 0.24, 0.12, lin(DKRED), [lin(BLUE), lin(GREEN), lin(RED)], top=True)
    studs(S, D_s, 10.95, 15.05, 3.85, 3.97, 0.0, 0.28, 0.24, 0.12, lin(DKRED), [lin(GREEN), lin(RED), lin(BLUE)], shift=0.5)
    wbar(S, D_s, 10.9, 15.1, 3.73, 3.97, -0.3, 0.0, lin(0x7a1c18), 'flat', seg=9)
    wbar(S, D_s, 10.6, 15.4, 3.97, 4.05, -0.3, 0.4, lin(SLATE), 'flat', seg=9)
    brass = lin(BRASS)
    leaf(S, T_, D_s, 13 - 3.62, 13 - 1.96, 0.03, 3.37, lin(0xc03020, 1.25), brass, 5, 5, ring=13 - 3.62 + 0.28)
    leaf(S, T_, D_s, 13 + 1.96, 13 + 3.62, 0.03, 3.37, lin(0xc03020, 1.25), brass, 5, 5, ring=13 + 3.62 - 0.28)
    # ---- inside: pillars, beams, rafters, the boards of the ceiling ---------------------------------------------------------
    face(S, 'woodH', (-12.3, HC, -8.3), (24.6, 0, 0), (0, 0, 16.6), lin(0xa87048), step=2.1)
    FL = [lin(0x2a5ac8), lin(0xf4f4f0), lin(0xc82a22), lin(0x2a9a4a), lin(0xe8c020)]
    for px in (-4.6, 4.6):
        for i, pz in enumerate((5.2, 1.6, -2.0, -5.6)):
            column(S, T_, px, pz, 0.06, 5.88, 0.3, 0.22)
            capital(S, T_, px, pz, 5.88, 'z')
            hanging(S, px, pz, 3.6, 5.5, [FL[(i + k) % 5] for k in range(4)], r=0.33)
        bar(T_, 'woodH', (px - 0.15, 6.5, -8.3), (px + 0.15, 6.86, 8.3), red, seg=1.2)
        for k in range(27):                                                    # the beams painted in panels, both sides
            z0 = -8.0 + k * 0.6
            for s in (-1, 1): abox(S, (px + s * 0.15, 6.56, z0 + 0.06), (px + s * 0.162, 6.8, z0 + 0.54), [lin(BLUE), lin(GREEN), gilt][k % 3], skip='zZyY' + ('x' if s > 0 else 'X'))
    for k in range(33):
        z = -8.0 + k * 0.5
        abox(S, (-12.3, 6.86, z - 0.06), (12.3, HC, z + 0.06), lin(0x34508a), skip='xXY', seg=4.2)
    # ---- the gallery round three sides: boards on joists, a beam along its edge on posts, the rail ---------------------------
    oak, gr = lin(OAK), lin(RED)
    jo, ok2 = tuple(v * 0.7 for v in gr), tuple(v * 0.8 for v in oak)
    for (x0, x1, z0, z1, edge) in ((-12.3, -9.9, -2.0, 8.3, 'E'), (9.9, 12.3, -4.0, 8.3, 'W'), (-9.9, 9.9, 5.9, 8.3, 'N')):
        mat = 'woodH' if edge == 'N' else 'wood'
        face(S, mat, (x0, GH, z0), (0, 0, z1 - z0), (x1 - x0, 0, 0), oak, step=1.2)
        face(S, mat, (x0, GH - 0.16, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), tuple(v * 0.7 for v in oak), step=1.2)
        if edge == 'N':                                                         # the south gallery: its edge towards the hall, joists from the wall
            abox(S, (x0, GH - 0.16, z0), (x1, GH, z0 + 0.05), ok2, mat, skip='xXyYZ', seg=1.5)
            bar(T_, 'woodH', (x0 - 0.1, GH - 0.4, z0 - 0.1), (x1 + 0.1, GH - 0.16, z0 + 0.1), gr, seg=1.5)
            for k in range(27):
                x = x0 + 0.345 + k * 0.735
                abox(S, (x - 0.05, GH - 0.28, z0 + 0.1), (x + 0.05, GH - 0.16, z1), jo, skip='Yz', seg=1.3)
        else:
            xe, sg = (x1, 1) if edge == 'E' else (x0, -1)                       # the edge towards the hall, and the way it faces
            q4(S, mat, [(xe, GH - 0.16, z0), (xe, GH - 0.16, 5.9), (xe, GH, 5.9), (xe, GH, z0)], ok2, (sg, 0, 0), uv=[(0, 0), (0, 4), (0.08, 4), (0.08, 0)])
            q4(S, mat, [(x0, GH - 0.16, z0), (x1, GH - 0.16, z0), (x1, GH, z0), (x0, GH, z0)], ok2, (0, 0, -1), uv=[(0, 0), (0, 1.2), (0.08, 1.2), (0.08, 0)])
            bar(T_, 'wood', (xe - 0.1, GH - 0.4, z0), (xe + 0.1, GH - 0.16, 5.8), gr, seg=1.5)
            n = round((z1 - z0) / 0.75)
            for k in range(n):
                z = z0 + (k + 0.5) * (z1 - z0) / n
                abox(S, (x0 if edge == 'E' else xe + 0.1, GH - 0.28, z - 0.05), (xe - 0.1 if edge == 'E' else x1, GH - 0.16, z + 0.05), jo, skip='YxX', seg=1.3)
    for (px, pz) in ((-9.9, 5.9), (-9.9, 1.9), (-9.9, -2.0), (9.9, 5.9), (9.9, 0.9), (9.9, -4.0), (-3.3, 5.9), (3.3, 5.9)):      # the posts under it
        bar(T_, 'wood', (px - 0.1, 0.06, pz - 0.1), (px + 0.1, GH - 0.42, pz + 0.1), gr, seg=1.2)
        bar(T_, 'flat', (px - 0.17, GH - 0.42, pz - 0.17), (px + 0.17, GH - 0.36, pz + 0.17), gilt)
        bar(T_, 'stone', (px - 0.16, 0.06, pz - 0.16), (px + 0.16, 0.16, pz + 0.16), lin(STONE, 0.85), tile=1.5)
    def rail(ax, az, bx, bz):
        L = math.hypot(bx - ax, bz - az); n = round(L / 1.5)
        for (ya, yb, e) in ((0.93, 1.0, 0.05), (0.45, 0.51, 0.03), (0.1, 0.16, 0.03)):
            if abs(bx - ax) < 0.01: bar(T_, 'wood', (ax - e, GH + ya, min(az, bz)), (ax + e, GH + yb, max(az, bz)), gr, seg=1.5)
            else: bar(T_, 'woodH', (min(ax, bx), GH + ya, az - e), (max(ax, bx), GH + yb, az + e), gr, seg=1.5)
        for i in range(n + 1):
            x, z = ax + (bx - ax) * i / n, az + (bz - az) * i / n
            bar(T_, 'wood', (x - 0.045, GH, z - 0.045), (x + 0.045, GH + 0.93, z + 0.045), gr)
            abox(S, (x - 0.06, GH + 1.0, z - 0.06), (x + 0.06, GH + 1.05, z + 0.06), gilt, skip='y')
    rail(-9.9, -2.0, -9.9, 5.9); rail(-9.9, 5.9, 9.9, 5.9); rail(9.9, 5.9, 9.9, -4.0); rail(9.9, -4.0, 12.3, -4.0)
    return S, T_


# ---- the kitchen -----------------------------------------------------------------------------------------------------------
def kitchen():
    """A low service building, open towards the hall: whitewashed walls, a timber over the opening, a small frieze, brushwood
    stacked on the roof's edge, the smoke hole over the stove. Black with soot inside."""
    S, T_ = Soup(), Soup(); T_.plain = S
    w, d, h, t = 7.0, 4.6, 2.9, 0.4
    sides = {'s': Side((-w / 2, 0, d / 2), (1, 0, 0), (0, 0, 1), w, k=0.05, t=t, top=3.7), 'n': Side((w / 2, 0, -d / 2), (-1, 0, 0), (0, 0, -1), w, k=0.05, t=t, top=3.7),
             'e': Side((w / 2, 0, d / 2), (0, 0, -1), (1, 0, 0), d, k=0.05, t=t, top=3.7), 'w': Side((-w / 2, 0, -d / 2), (0, 0, 1), (-1, 0, 0), d, k=0.05, t=t, top=3.7)}
    opens = {'s': [(0.7, 6.3, 0.0, 2.5, 'door')]}
    wh, soot = lin(WHITE), lin(0xb0a28c)
    def wall_tint(p):
        k = 0.82 + 0.18 * min(1.0, max(0.0, (p[1] + 0.1) / 1.3))
        return tuple(v * k for v in wh)
    inner = lambda u, v: tuple(c * (0.95 - 0.5 * v / h) for c in soot)
    shell(S, T_, sides, opens, 2.95, wall_tint, inner, 0.06, h, foot=-1.2)
    for key, sd in sides.items(): top = frieze(S, sd, 2.95, deep=0.3, med=None, gap=0.33, upper=False, row_h=0.2, stud=0.11, low=0.07, cap=0.1)
    # floor of stamped earth, the sill, the ceiling on poles
    grid(S, 'ground', lambda u, v: (u, 0.06, v), lines(-3.1, 3.1, (), 1.1), lines(-1.9, 1.9, (), 1.0), lin(0x7a6a56), UP, tile=5.0)
    abox(S, (-2.8, 0.0, 1.9), (2.8, 0.06, 2.1), lin(0x7a6a56), 'ground', skip='xXyz', tile=5.0)
    bar(T_, 'woodH', (-2.8, -0.12, 2.08), (2.8, 0.0, 2.34), lin(0x4a3626))
    face(S, 'woodH', (-3.1, h, -1.9), (6.2, 0, 0), (0, 0, 3.8), lin(0x3a2a1e, 0.8), step=1.3)
    for k in range(13):
        x = -3.0 + k * 0.5
        abox(S, (x - 0.05, h - 0.11, -1.9), (x + 0.05, h, 1.9), lin(0x2e2018), skip='zZY', seg=1.3)
    # the opening: a post against each pier, the timber across, a row of beam ends over it
    sd = sides['s']; br = lin(0x4a3020)
    for (a0, a1) in ((0.52, 0.71), (6.29, 6.48)): wbar(T_, sd, a0, a1, 0.0, 2.5, -0.3, 0.07, br, 'wood', seg=9)
    wbar(T_, sd, 0.4, 6.6, 2.49, 2.74, -0.34, 0.09, br, 'woodH', seg=1.4)
    studs(S, sd, 0.5, 6.5, 2.74, 2.85, 0.0, 0.16, 0.3, 0.1, lin(0x3a2016), lin(0xf2ecdc))
    # the roof: clay, brushwood for the fire stacked along three edges, the smoke hole
    face(S, 'plaster', (-3.3, top - 0.2, -2.1), (0, 0, 4.2), (6.6, 0, 0), lin(0xb9a98c), step=2.2, tile=3.0)
    tw = (0.2, 0.13, 0.11)
    for (lo, hi) in (((-3.3, top, -2.25), (3.3, top + 0.28, -1.9)), ((-3.45, top, -2.2), (-3.1, top + 0.24, 1.7)), ((3.1, top, -2.2), (3.45, top + 0.26, 1.2))):
        abox(S, lo, hi, tw, 'thatch', skip='y', seg=1.1, tile=0.7)
    bar(T_, 'plaster', (-1.7 - 0.36, top - 0.2, -1.25 - 0.36), (-1.7 + 0.36, top + 0.45, -1.25 + 0.36), tuple(v * 0.8 for v in wh), tile=3.0)
    bar(T_, 'flat', (-1.7 - 0.2, top + 0.45, -1.25 - 0.2), (-1.7 + 0.2, top + 0.47, -1.25 + 0.2), lin(0x0e0c0a))
    for s in (-1, 1): bar(T_, 'stone', (-1.7 + s * 0.3 - 0.07, top + 0.45, -1.25 - 0.4), (-1.7 + s * 0.3 + 0.07, top + 0.62, -1.25 + 0.4), lin(0x8a8070), tile=1.5)
    bar(T_, 'stone', (-1.7 - 0.5, top + 0.62, -1.25 - 0.5), (-1.7 + 0.5, top + 0.7, -1.25 + 0.5), lin(0x6a6258), tile=1.5)
    return S, T_


def build():
    return [('hall', finish('hall', *hall(), ao=(1.3, 0.42))), ('kitchen', finish('kitchen', *kitchen(), ao=(1.0, 0.45)))]
