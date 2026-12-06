# The church of St Nicholas in Stalnogorsk (src/levels/russia.js, CHURCH): a Moscow parish church of the seventeenth century on
# the game's own plan, whose colliders stay in use. A whitewashed cube of 9 x 9 m with pilaster strips, a cornice of brick
# dentils and a row of keel-shaped gables (kokoshniki) under five onion domes; a low refectory and a bell tower with a tented
# roof to the west, an apse to the east; carved window surrounds, two porches, snow on the roofs. The inside is modelled too
# (walls, vaults, floors): the screen of icons, the candles, the chandelier and the people are the game's own.
# Origin: the middle of the cube at the level F of the game's code (6 cm under its floors); x to the east (the apse), -x to the
# west (refectory, tower), y up, +z to the south. The model is not turned.
import math, random
from mathutils import Vector
from lib import Soup, lathe
from town import lin, face, bar, prism, finish
from arms import tube, ball, cr

TAU = math.tau
UP = Vector((0, 1, 0))
WH, TRIM, PLINTH, FIELD = 0xf0ece2, 0xf6f4ec, 0xcfcbc0, 0xa2503c
GREEN, BLUE, GOLD, SNOW, IRON = 0x4a7a5a, 0x2a4a8a, 0xd8b040, 0xe6eaf0, 0x1c1c20
INWALL, DADO, VAULT, FLOOR = 0xeee8d8, 0x8a6a48, 0xe8dcc0, 0x9a8c7a
C = 4.5                                             # half the cube
rnd = random.Random(1974)


# ---- tools ------------------------------------------------------------------------------------------------------------
class Fr:
    """A wall seen from outside: a point of it is og + right a + up y + out o, and right x up = out."""
    def __init__(s, og, out):
        s.og = Vector((og[0], 0.0, og[2])); s.o = Vector(out).normalized(); s.r = UP.cross(s.o)

    def P(s, a, y, o=0.0):
        v = s.og + s.r * a + s.o * o
        return (v.x, y, v.z)

    def at(s, a, o=0.0):
        v = s.og + s.r * a + s.o * o
        return Fr((v.x, 0, v.z), s.o)


def fbox(S, fr, a0, a1, y0, y1, o0, o1, col, mat='flat', skip='', step=9.0, tile=3.0):
    """A box on a wall. Faces: f front, k back, l, r, t top, b bottom (skip: those left out)."""
    r, o, P = fr.r, fr.o, fr.P
    da, dy, do = a1 - a0, y1 - y0, o1 - o0
    F = {'f': (P(a0, y0, o1), r * da, UP * dy), 'k': (P(a1, y0, o0), r * -da, UP * dy), 'r': (P(a1, y0, o1), o * -do, UP * dy),
         'l': (P(a0, y0, o0), o * do, UP * dy), 't': (P(a0, y1, o1), r * da, o * -do), 'b': (P(a0, y0, o0), r * da, o * do)}
    for k, (p0, du, dv) in F.items():
        if k not in skip: face(S, mat, p0, du, dv, col, step=step, tile=tile)


def lines(lo, hi, marks, softs, step):
    xs = [lo, hi] + [m for m in marks if lo + 1e-4 < m < hi - 1e-4]
    for m in softs:
        if lo + 0.04 < m < hi - 0.04 and all(abs(m - x) > 0.05 for x in xs): xs.append(m)
    xs.sort()
    out = [xs[0]]
    for x in xs[1:]:
        if x - out[-1] < 1e-4: continue
        a = out[-1]; n = max(1, math.ceil((x - a) / step - 1e-6))
        for k in range(1, n + 1): out.append(a + (x - a) * k / n)
    return out


def panel(S, fr, a0, a1, y0, y1, col, holes=(), mat='plaster', o=0.0, step=1.3, soft=0.2, tile=3.0, edge='lrbt'):
    """The face of a wall between a0..a1 and y0..y1 without the holes (a0, a1, y0, y1). The shade is baked per vertex: lines of
    the grid run along every hole and along the panel's own edges (edge), and again `soft` beside them, so that it stays near what casts it."""
    am, ym, asf, ysf = [], [], [], []
    for (ha, hb, hc, hd) in holes:
        am += [ha, hb]; ym += [hc, hd]; asf += [ha - soft, hb + soft]; ysf += [hc - soft, hd + soft]
    if 'l' in edge: asf.append(a0 + soft)
    if 'r' in edge: asf.append(a1 - soft)
    if 'b' in edge: ysf.append(y0 + soft)
    if 't' in edge: ysf.append(y1 - soft)
    A, Y = lines(a0, a1, am, asf, step), lines(y0, y1, ym, ysf, step)
    idx, V, F, U = {}, [], [], []
    def vid(i, j):
        if (i, j) not in idx: idx[(i, j)] = len(V); V.append(fr.P(A[i], Y[j], o))
        return idx[(i, j)]
    for j in range(len(Y) - 1):
        for i in range(len(A) - 1):
            ma, my = (A[i] + A[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2
            if any(h[0] < ma < h[1] and h[2] < my < h[3] for h in holes): continue
            F.append((vid(i, j), vid(i + 1, j), vid(i + 1, j + 1), vid(i, j + 1)))
            U.append([(A[i] / tile, Y[j] / tile), (A[i + 1] / tile, Y[j] / tile), (A[i + 1] / tile, Y[j + 1] / tile), (A[i] / tile, Y[j + 1] / tile)])
    if F: S.add(V, F, tint=col, mat=mat, uv=U, auto=False)


def poly(S, pts, col, want, mat='flat', centre=None, uv=None):
    """A flat polygon as a fan (about its first point, or about `centre`), turned to face `want`."""
    pts = [tuple(p) for p in pts]
    if centre is not None:
        V = [tuple(centre)] + pts; F = [(0, i, i % len(pts) + 1) for i in range(1, len(pts) + 1)]
    else:
        V = pts; F = [(0, i, i + 1) for i in range(1, len(pts) - 1)]
    best = max(F, key=lambda f: (Vector(V[f[1]]) - Vector(V[f[0]])).cross(Vector(V[f[2]]) - Vector(V[f[0]])).length)
    a, b, c = (Vector(V[k]) for k in best)
    if (b - a).cross(c - a).dot(Vector(want)) < 0: F = [(f[0], f[2], f[1]) for f in F]
    U = None
    if uv: U = [[uv(V[k]) for k in f] for f in F]
    S.add(V, F, tint=col, mat=mat, uv=U, auto=False)


def path(pts, closed=False, step=1.4):
    """Nodes (x, z, nx, nz) along the corners pts = [(x, z)]: a node moved by o (nx, nz) lies on the line o beside the path (the
    corners are mitred). The outside is to the side (dz, -dx) of the way along."""
    P = [Vector((p[0], p[1])) for p in pts]; n = len(P)
    edges = n if closed else n - 1
    en = []
    for i in range(edges):
        d = (P[(i + 1) % n] - P[i]).normalized(); en.append(Vector((d.y, -d.x)))
    out = []
    for i in range(n):
        if closed or 0 < i < n - 1:
            n1, n2 = en[(i - 1) % edges], en[i % edges]; mn = (n1 + n2) / (1 + n1.dot(n2))
        else: mn = en[0] if i == 0 else en[-1]
        out.append((P[i].x, P[i].y, mn.x, mn.y))
        if i < edges:
            q = P[(i + 1) % n]; k = max(1, math.ceil((q - P[i]).length / step - 1e-6))
            for s in range(1, k):
                p = P[i].lerp(q, s / k); out.append((p.x, p.y, en[i].x, en[i].y))
    return out


def ngon(cx, cz, ap, n=8, phase=None):
    """The corners of a regular polygon whose flats lie `ap` from its middle (a flat faces +x unless phase says otherwise)."""
    ph = math.pi / n if phase is None else phase
    rv = ap / math.cos(math.pi / n)
    return [(cx + rv * math.cos(ph + TAU * k / n), cz + rv * math.sin(ph + TAU * k / n)) for k in range(n)]


def sweep(S, nodes, prof, col, mat='flat', closed=True, tile=3.0, caps=''):
    """A profile [(o, y)], given from the bottom up its outside, carried along nodes (see path): cornices, plinths, drums, roofs.
    caps: 's' / 'e' close the start / the end of an open one back to the wall (o = 0)."""
    n, m = len(nodes), len(prof)
    V = [(x + o * nx, y, z + o * nz) for (x, z, nx, nz) in nodes for (o, y) in prof]
    ul = [0.0]
    for i in range(1, n + 1):
        a, b = nodes[i - 1], nodes[i % n]; ul.append(ul[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    vl = [0.0]
    for j in range(1, m): vl.append(vl[-1] + math.hypot(prof[j][0] - prof[j - 1][0], prof[j][1] - prof[j - 1][1]))
    F, U, flip = [], [], None
    for i in range(n if closed else n - 1):
        i2 = (i + 1) % n
        for j in range(m - 1):
            q = [i * m + j, i2 * m + j, i2 * m + j + 1, i * m + j + 1]
            uv = [(ul[i] / tile, vl[j] / tile), (ul[i + 1] / tile, vl[j] / tile), (ul[i + 1] / tile, vl[j + 1] / tile), (ul[i] / tile, vl[j + 1] / tile)]
            ks = [k for k in range(4) if (Vector(V[q[k]]) - Vector(V[q[k - 1]])).length > 1e-6]
            if len(ks) < 3: continue
            if flip is None:
                p = [Vector(V[q[k]]) for k in ks]
                nrm = (p[1] - p[0]).cross(p[2] - p[0])
                do, dy = prof[j + 1][0] - prof[j][0], prof[j + 1][1] - prof[j][1]
                nx, nz = nodes[i][2] + nodes[i2][2], nodes[i][3] + nodes[i2][3]
                want = Vector((nx * dy, -do * math.hypot(nx, nz), nz * dy))
                if nrm.length > 1e-9 and want.length > 1e-9: flip = nrm.dot(want) < 0
            F.append([q[k] for k in ks]); U.append([uv[k] for k in ks])
    if flip: F = [list(reversed(f)) for f in F]; U = [list(reversed(u)) for u in U]
    S.add(V, [tuple(f) for f in F], tint=col, mat=mat, uv=U, auto=False)
    if not closed:
        for end, i, j in (('s', 0, 1), ('e', n - 1, n - 2)):
            if end not in caps: continue
            x, z, nx, nz = nodes[i]
            pts = [(x + o * nx, y, z + o * nz) for (o, y) in prof] + [(x, prof[-1][1], z), (x, prof[0][1], z)]
            poly(S, pts, col, (x - nodes[j][0], 0, z - nodes[j][1]), mat=mat, centre=(x + 0.02 * nx, (prof[0][1] + prof[-1][1]) / 2, z + 0.02 * nz))


def spots(pts, pitch, closed=False):
    """Places (x, z, nx, nz) every `pitch` along each straight run between the corners pts, evenly spread over the run."""
    out = []; n = len(pts)
    for i in range(n if closed else n - 1):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % n]); L = (b - a).length; d = (b - a) / L
        k = max(1, round(L / pitch))
        for s in range(k):
            p = a + d * ((s + 0.5) * L / k); out.append((p.x, p.y, d.y, -d.x))
    return out


def curve_spots(nodes, pitch):
    """The same along a curve given by its nodes."""
    ln = [0.0]
    for a, b in zip(nodes, nodes[1:]): ln.append(ln[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    k = max(1, round(ln[-1] / pitch)); out = []
    for s in range(k):
        d = (s + 0.5) * ln[-1] / k
        i = max(j for j in range(len(ln) - 1) if ln[j] <= d)
        f = (d - ln[i]) / (ln[i + 1] - ln[i]); a, b = nodes[i], nodes[i + 1]
        nx, nz = a[2] + (b[2] - a[2]) * f, a[3] + (b[3] - a[3]) * f; l = math.hypot(nx, nz)
        out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, nx / l, nz / l))
    return out


def reveal(S, fr, a0, a1, y0, y1, o_hi, o_lo, col, mat='flat', sides='lrtb', step=1.2):
    """The inside of an opening through a wall between the depths o_hi and o_lo: its jambs (l, r), head (t) and sill (b)."""
    d = o_hi - o_lo
    if 'l' in sides: face(S, mat, fr.P(a0, y0, o_hi), fr.o * -d, UP * (y1 - y0), col, step=step)
    if 'r' in sides: face(S, mat, fr.P(a1, y0, o_lo), fr.o * d, UP * (y1 - y0), col, step=step)
    if 'b' in sides: face(S, mat, fr.P(a0, y0, o_hi), fr.r * (a1 - a0), fr.o * -d, col, step=step)
    if 't' in sides: face(S, mat, fr.P(a0, y1, o_lo), fr.r * (a1 - a0), fr.o * d, col, step=step)


# ---- ornament -----------------------------------------------------------------------------------------------------------
def keel(n=5):
    """A keel arch of half-width 1, from its right foot over the point to its left foot: a round arch drawn up to a point."""
    half = [(math.cos(math.radians(62 * k / n)), math.sin(math.radians(62 * k / n))) for k in range(n + 1)] + [(0.27, 1.01), (0.11, 1.13), (0.0, 1.3)]
    return half + [(-u, v) for (u, v) in reversed(half[:-1])]


def kokoshnik(S, fr, ac, y0, w, h, front, back, col, field=None, bands=((1.0, 0.0), (0.84, -0.05), (0.7, -0.1)), top=None, n=5, backface=True):
    """A keel-shaped gable standing on y0, 2 w wide and h high, its face `front` before the wall and its back at `back`. bands: (size,
    depth behind the face) of its orders from the outside in; the last is the edge of its field (field None: open underneath, a hood)."""
    K = keel(n); N = len(K)
    pt = lambda s, k, o: fr.P(ac + K[k][0] * w * s, y0 + K[k][1] * h / 1.3 * s, o)
    def strip(A, B, c):
        S.add(A + B, [(i, i + 1, N + i + 1, N + i) for i in range(N - 1)], tint=c, mat='flat', auto=False)
    for k in range(len(bands) - 1):
        (s0, d0), (s1, d1) = bands[k], bands[k + 1]
        strip([pt(s0, i, front + d0) for i in range(N)], [pt(s1, i, front + d0) for i in range(N)], col)       # the face of this order
        strip([pt(s1, i, front + d0) for i in range(N)], [pt(s1, i, front + d1) for i in range(N)], col)       # the step down to the next
    s0, d0 = bands[0]; sl, dl = bands[-1]
    strip([pt(s0, i, back) for i in range(N)], [pt(s0, i, front + d0) for i in range(N)], top or col)          # over the top, to its back
    if field is not None: poly(S, [pt(sl, i, front + dl) for i in range(N)], field, fr.o, centre=fr.P(ac, y0 + h * sl * 0.36, front + dl))
    else: strip([pt(sl, i, front + dl) for i in range(N)], [pt(sl, i, back) for i in range(N)], col)
    if backface: poly(S, [pt(s0, i, back) for i in range(N)], col, -fr.o, centre=fr.P(ac, y0 + h * 0.36, back))


def colonnette(S, fr, a, y0, h, r, o, col, segs=8):
    """A small column with a base, a bead half-way up and a capital."""
    m = h / 2
    prof = [(r * 1.5, 0.0), (r * 1.5, 0.07), (r, 0.11), (r, m - 0.1), (r * 1.6, m - 0.04), (r * 1.6, m + 0.04), (r, m + 0.1), (r, h - 0.11), (r * 1.5, h - 0.07), (r * 1.5, h), (0.0, h)]
    v, f = lathe(prof, c=fr.P(a, y0, o), segs=segs)
    S.add(v, f, tint=col, mat='flat')


def cornice_prof(yb, k=1.0, top_in=0.3):
    P = [(0.0, 0.0), (0.07, 0.0), (0.07, 0.10), (0.02, 0.10), (0.02, 0.30), (0.11, 0.30), (0.11, 0.40), (0.04, 0.40), (0.04, 0.64), (0.20, 0.64), (0.20, 0.76),
         (0.30, 0.80), (0.30, 0.90), (-top_in / k, 0.90)]
    return [(o * k, yb + y * k) for (o, y) in P]


def cornice(S, pts, yb, col, k=1.0, closed=False, top_in=0.3, nodes=None, caps=''):
    """The cornice of whitewashed brick: a band, a course of bricks set on edge (saw teeth), a band, a course of dentils, the shelf."""
    sweep(S, nodes or path(pts, closed), cornice_prof(yb, k, top_in), col, closed=closed, caps=caps)
    P = (lambda pitch: curve_spots(nodes, pitch)) if nodes else (lambda pitch: spots(pts, pitch, closed))
    for (x, z, nx, nz) in P(0.24 * k):                                          # saw teeth
        f = Fr((x, 0, z), (nx, 0, nz)); p = 0.11 * k
        V = [f.P(-p, yb + 0.10 * k, 0.02 * k), f.P(0, yb + 0.10 * k, 0.105 * k), f.P(p, yb + 0.10 * k, 0.02 * k), f.P(-p, yb + 0.30 * k, 0.02 * k), f.P(0, yb + 0.30 * k, 0.105 * k), f.P(p, yb + 0.30 * k, 0.02 * k)]
        S.add(V, [(0, 1, 4, 3), (1, 2, 5, 4), (0, 2, 1)], tint=col, mat='flat', auto=False)
    for (x, z, nx, nz) in P(0.3 * k):                                           # dentils
        f = Fr((x, 0, z), (nx, 0, nz))
        fbox(S, f, -0.075 * k, 0.075 * k, yb + 0.43 * k, yb + 0.64 * k, 0.04 * k, 0.17 * k, col, skip='kt')


def window(S, fr, ac, y0, w, h, trim, field, t=None, k=1.0, snow=None, sunk=0.0):
    """A window in its carved surround (nalichnik): small columns with a bead on a sill carried by two corbels, an entablature, a
    keel-arched head; dark glass behind an iron grille. t: the thickness of the wall when the opening goes through it (the pane seen
    from inside glows with the day); None: a blind window on an uncut wall."""
    f = fr.at(ac, -sunk); hw, y1 = w / 2, y0 + h
    iron = lin(IRON)
    og = -0.16 if t else 0.012 + sunk                                           # where the glass is
    if t: reveal(S, f, -hw, hw, y0, y1, 0.0, og, lin(WH, 0.92))
    face(S, 'flat', f.P(-hw, y0, og), f.r * w, UP * h, lambda p: lin(0x3a4c62, 0.55 + 0.6 * (p[1] - y0) / h), step=h / 2 + 0.01)
    for a in ((-w / 6, w / 6) if w > 0.6 else (0.0,)): fbox(S, f, a - 0.02, a + 0.02, y0, y1, og + 0.06, og + 0.085, iron, skip='ktb')
    nb = max(2, round(h / 0.42))
    for i in range(1, nb): fbox(S, f, -hw, hw, y0 + h * i / nb - 0.02, y0 + h * i / nb + 0.02, og + 0.07, og + 0.095, iron, skip='klr')
    if t:                                                                       # from inside: the reveal, the day in the panes, the bars against it
        oi = -t + 0.12
        reveal(S, f, -hw, hw, y0, y1, oi, -t, lin(INWALL, 0.95), mat='plaster')
        face(S, 'glow', f.P(hw, y0, oi), f.r * -w, UP * h, lambda p: tuple(v * (0.75 + 0.5 * (p[1] - y0) / h) for v in (0.50, 0.55, 0.62)), step=h / 2 + 0.01)
        for a in (-w / 6, w / 6): fbox(S, f, a - 0.016, a + 0.016, y0, y1, oi - 0.03, oi - 0.004, lin(0x14161a), skip='ftb')
        for i in range(1, nb): fbox(S, f, -hw, hw, y0 + h * i / nb - 0.016, y0 + h * i / nb + 0.016, oi - 0.028, oi - 0.004, lin(0x14161a), skip='flr')
    b = -0.02 - sunk
    fbox(S, f, -hw - 0.34 * k, hw + 0.34 * k, y0 - 0.13 * k, y0, b, 0.21 * k, trim, skip='k')                                   # the sill and its corbels
    for s in (-1, 1): fbox(S, f, s * (hw + 0.17 * k) - 0.07 * k, s * (hw + 0.17 * k) + 0.07 * k, y0 - 0.32 * k, y0 - 0.13 * k, b, 0.13 * k, trim, skip='kt')
    for s in (-1, 1): colonnette(S, f, s * (hw + 0.17 * k), y0, h, 0.07 * k, 0.1 * k, trim)
    fbox(S, f, -hw - 0.3 * k, hw + 0.3 * k, y1, y1 + 0.12 * k, b, 0.19 * k, trim, skip='k')                                      # the entablature
    fbox(S, f, -hw - 0.36 * k, hw + 0.36 * k, y1 + 0.12 * k, y1 + 0.19 * k, b, 0.25 * k, trim, skip='k')
    kokoshnik(S, f, 0, y1 + 0.19 * k, hw + 0.3 * k, 0.72 * k, 0.21 * k, b, trim, field, bands=((1.0, 0.0), (0.8, -0.05 * k), (0.6, -0.1 * k)), n=4, backface=False)
    if snow:
        fbox(S, f, -hw + 0.01, hw - 0.01, y0, y0 + 0.05, max(og + 0.1, -0.05), 0.2 * k, snow, skip='kb')


def portal(S, T_, fr, w, h, trim, field, hood_w, hood_out):
    """A doorway: small columns beside it, a painted field under a keel-arched hood of sheet iron carried on two brackets."""
    hw = w / 2
    for s in (-1, 1):
        colonnette(S, fr, s * (hw + 0.17), 0.0, h, 0.085, 0.1, trim)
        fbox(S, fr, s * (hw + 0.17) - 0.15, s * (hw + 0.17) + 0.15, h, h + 0.14, 0.0, 0.26, trim, skip='k')                       # impost
        fbox(S, fr, s * (hw + 0.38) - 0.09, s * (hw + 0.38) + 0.09, -0.15, h, 0.0, 0.07, trim, skip='kb')                           # a strip outside each column
    fbox(S, fr, -hw - 0.3, hw + 0.3, h, h + 0.1, 0.0, 0.06, trim, skip='k')                                                     # the lintel's moulding
    kokoshnik(S, fr, 0, h + 0.14, hw + 0.2, 0.85, 0.07, 0.0, trim, field, bands=((1.0, 0.0), (0.84, -0.03), (0.72, -0.055)), n=5, backface=False)
    v, f = lathe([(0.0, -0.02), (0.13, -0.02), (0.15, 0.0), (0.13, 0.02), (0.0, 0.02)], segs=10)                                 # a gilt nimbus in the field
    P = fr.P(0, h + 0.14 + 0.3, 0.025)
    S.add([tuple(Vector(P) + fr.r * p[0] + UP * p[2] + fr.o * p[1]) for p in v], f, tint=lin(GOLD), mat='metal')
    yb = h + 0.3
    kokoshnik(S, fr, 0, yb, hood_w, hood_w * 0.95, hood_out, 0.0, trim, None, bands=((1.0, 0.0), (0.88, -0.04), (0.8, -0.08)), top=lin(GREEN), n=6, backface=False)
    for s in (-1, 1):                                                           # the brackets
        a = s * hood_w * 0.9
        pts = [fr.P(a - 0.08, yb - 0.5, 0.0), fr.P(a + 0.08, yb - 0.5, 0.0), fr.P(a + 0.08, yb - 0.38, 0.14), fr.P(a - 0.08, yb - 0.38, 0.14),
               fr.P(a - 0.08, yb + 0.02, 0.0), fr.P(a + 0.08, yb + 0.02, 0.0), fr.P(a + 0.08, yb + 0.02, hood_out * 0.8), fr.P(a - 0.08, yb + 0.02, hood_out * 0.8)]
        prism(S, 'flat', pts, trim)
        fbox(S, fr, a - 0.13, a + 0.13, yb - 0.02, yb + 0.06, 0.0, hood_out + 0.02, trim, skip='k')


def slope(S, EL, ER, RR, RL, col, mat='flat', nu=6, nv=4, lift=0.0, t0=0.0, ragged=0.0, tile=2.0):
    """A roof slope between its eaves (EL to ER, left to right seen from outside) and its ridge (RL to RR; the same point for a hip).
    lift, t0, ragged: a layer of snow on it, from a ragged line t0 of the way up."""
    EL, ER, RR, RL = Vector(EL), Vector(ER), Vector(RR), Vector(RL)
    nrm = (ER - EL).cross((RL + RR) / 2 - EL).normalized()
    V, F, low = [], [], []
    for i in range(nu + 1):
        s = i / nu; e, r = EL.lerp(ER, s), RL.lerp(RR, s)
        ta = t0 + ((rnd.random() - 0.5) * 2 * ragged if ragged else 0.0)
        for j in range(nv + 1):
            t = ta + (1 - ta) * j / nv
            V.append(tuple(e.lerp(r, t) + nrm * lift))
        if lift: low.append(tuple(e.lerp(r, max(0.0, ta - 0.03))))
    ix = lambda i, j: i * (nv + 1) + j
    for i in range(nu):
        for j in range(nv):
            q = [ix(i, j), ix(i + 1, j), ix(i + 1, j + 1), ix(i, j + 1)]
            q = [q[k] for k in range(4) if (Vector(V[q[k]]) - Vector(V[q[k - 1]])).length > 1e-6]
            if len(q) >= 3: F.append(tuple(q))
    S.add(V, F, tint=col, mat=mat, auto=False, uv=[[(V[k][0] / tile + V[k][2] / tile, V[k][1] / tile) for k in f] for f in F])
    if lift:                                                                    # the lower edge of the snow
        n0 = len(low)
        S.add(low + [V[ix(i, 0)] for i in range(nu + 1)], [(i, i + 1, n0 + i + 1, n0 + i) for i in range(nu)], tint=col, mat=mat, auto=False)


def seams(S, EL, ER, RR, RL, col, pitch=0.55, upto=1.0, h=0.045, w=0.022):
    """The standing seams of a roof of sheet iron: up the slope, square to the eaves, stopping at a hip."""
    EL, ER, RR, RL = Vector(EL), Vector(ER), Vector(RR), Vector(RL)
    e = ER - EL; Le = e.length; e /= Le
    g = (RL + RR) / 2 - (EL + ER) / 2; u = g - e * g.dot(e)
    nrm = e.cross(u).normalized()
    xl, xr = (RL - EL).dot(e), (RR - EL).dot(e)
    k = max(2, round(Le / pitch))
    for i in range(1, k):
        x = Le * i / k
        f = min(upto, x / xl if x < xl - 1e-6 else (Le - x) / (Le - xr) if x > xr + 1e-6 else 1.0)
        if f < 0.04: continue
        a, b = EL + e * x, EL + e * x + u * f
        V = [tuple(a - e * w), tuple(b - e * w), tuple(b + nrm * h), tuple(a + nrm * h), tuple(a + e * w), tuple(b + e * w)]
        S.add(V, [(0, 3, 2, 1), (4, 5, 2, 3)], tint=col, mat='flat', auto=False)


def cloister(S, cx, cz, hx, hz, y0, rise, col, nu=6, nv=6, tile=3.0):
    """A closed vault over a room: four curved sides rising from the walls to one point."""
    for (ux, uz, hu, hv) in ((1, 0, hx, hz), (0, 1, hz, hx), (-1, 0, hx, hz), (0, -1, hz, hx)):
        vx, vz = -uz, ux
        V, F, U = [], [], []
        for i in range(nu + 1):
            th = i / nu * math.pi / 2; u = math.cos(th)
            for j in range(nv + 1):
                v = (2 * j / nv - 1) * u
                V.append((cx + ux * u * hu + vx * v * hv, y0 + rise * math.sin(th), cz + uz * u * hu + vz * v * hv))
                U.append((v * hv / tile, th * hu / tile))
        ix = lambda i, j: i * (nv + 1) + j
        for i in range(nu):
            for j in range(nv):
                q = [ix(i, j), ix(i, j + 1), ix(i + 1, j + 1), ix(i + 1, j)]
                q = [q[k] for k in range(4) if (Vector(V[q[k]]) - Vector(V[q[k - 1]])).length > 1e-6]
                if len(q) >= 3: F.append(q)
        a, b, c = (Vector(V[k]) for k in F[0][:3])
        if (b - a).cross(c - a).dot(Vector((cx, y0 - 1, cz)) - a) < 0: F = [list(reversed(f)) for f in F]
        S.add(V, [tuple(f) for f in F], tint=col, mat='plaster', uv=[[U[k] for k in f] for f in F], auto=False)


def cross(S, T_, x, y, z, s, col):
    """An Orthodox cross on its ball: the long bar, the short one above it, the slanted one below; its face to the west and the east."""
    ball(S, (x, y + 0.14 * s, z), 0.15 * s, col, 'metal', segs=8, rings=6)
    t = 0.036 * s
    bar(T_, 'metal', (x - t, y + 0.22 * s, z - t), (x + t, y + 2.3 * s, z + t), col)
    bar(T_, 'metal', (x - t, y + 1.5 * s - t, z - 0.52 * s), (x + t, y + 1.5 * s + t, z + 0.52 * s), col)
    bar(T_, 'metal', (x - t, y + 1.9 * s - t, z - 0.26 * s), (x + t, y + 1.9 * s + t, z + 0.26 * s), col)
    L, dy, yc = 0.32 * s, 0.12 * s, y + 0.9 * s                                  # the foot bar, its north end the higher
    prism(T_ if 2 * t >= 0.06 else S, 'metal', [(x - t, yc + dy - t, z - L), (x + t, yc + dy - t, z - L), (x + t, yc - dy - t, z + L), (x - t, yc - dy - t, z + L),
                                                (x - t, yc + dy + t, z - L), (x + t, yc + dy + t, z - L), (x + t, yc - dy + t, z + L), (x - t, yc - dy + t, z + L)], col)


ONION = [(0.60, 0.0), (0.66, 0.04), (0.80, 0.16), (0.93, 0.36), (1.00, 0.66), (0.95, 0.96), (0.80, 1.22), (0.58, 1.42), (0.38, 1.58), (0.22, 1.76), (0.10, 1.96), (0.035, 2.14), (0.0, 2.24)]


def onion(S, cx, y, cz, R, col, segs=18, stars=None):
    """An onion dome of greatest radius R standing on y: a narrow neck, widest a third of the way up, drawn out to a point."""
    P = [(max(0.0, p.x) * R, y + p.y * R) for p in cr(ONION, 2)]
    P = [P[0]] + [p for i, p in enumerate(P[1:], 1) if p[1] - P[i - 1][1] > 1e-5]
    P[-1] = (0.0, P[-1][1])
    v, f = lathe(P, c=(cx, 0, cz), segs=segs)
    S.add(v, f, tint=col, mat='metal')
    if stars:                                                                   # stars of gold leaf: eight points each
        for row, (j, n) in enumerate(((5, 9), (8, 10), (11, 9), (14, 7), (16, 5))):
            (r0, y0), (r1, y1), (r, yy) = P[j - 1], P[j + 1], P[j]
            dr, dy = r1 - r0, y1 - y0; l = math.hypot(dr, dy); dr /= l; dy /= l
            for k in range(n):
                th = TAU * (k + 0.5 * (row % 2)) / n; cs, sn = math.cos(th), math.sin(th)
                nrm = Vector((dy * cs, -dr, dy * sn)); upt = Vector((dr * cs, dy, dr * sn)); side = upt.cross(nrm)
                c = Vector((cx + r * cs, yy, cz + r * sn)) + nrm * 0.02
                size = R * (0.105 if row < 3 else 0.085)
                pts = [tuple(c + (side * math.cos(TAU * q / 16) + upt * math.sin(TAU * q / 16)) * (size if q % 2 == 0 else size * 0.42)) for q in range(16)]
                poly(S, pts, stars, nrm, mat='metal', centre=tuple(c + nrm * 0.012))
    return P[-1][1]


def slit(S, fr, y0, w, h, frame, dark, fw=0.06, proud=0.05, n=5):
    """A narrow window with a round head on a wall that is not cut: a dark pane in a raised frame."""
    hw = w / 2
    arc = [(hw * math.cos(math.pi * k / n), y0 + h + hw * math.sin(math.pi * k / n)) for k in range(n + 1)]
    inner = [(hw, y0)] + arc + [(-hw, y0)]
    k2 = (hw + fw) / hw
    outer = [(hw + fw, y0 - fw)] + [(a * k2, y0 + h + (y - y0 - h) * k2) for (a, y) in arc] + [(-hw - fw, y0 - fw)]
    N = len(inner)
    poly(S, [fr.P(a, y, 0.014) for (a, y) in inner], dark, fr.o, centre=fr.P(0, y0 + h * 0.6, 0.014))
    I, O, B = [fr.P(a, y, proud) for (a, y) in inner], [fr.P(a, y, proud) for (a, y) in outer], [fr.P(a, y, -0.03) for (a, y) in outer]
    S.add(O + I, [(i, i + 1, N + i + 1, N + i) for i in range(N - 1)], tint=frame, mat='flat', auto=False)
    S.add(B + O, [(i, i + 1, N + i + 1, N + i) for i in range(N - 1)], tint=frame, mat='flat', auto=False)
    fbox(S, fr, -hw - fw - 0.03, hw + fw + 0.03, y0 - fw - 0.05, y0 - fw + 0.01, -0.03, proud + 0.04, frame, skip='k')                # its sill


def arcade(S, cx, cz, R, p, ys, yt, n, col, phase=0.0, m=4):
    """A band of small arches round a drum, standing p before it: each a round arch on two short legs."""
    D = TAU / n; r = 0.36 * D * R; leg = r * 0.9
    for k in range(n):
        a0 = phase + k * D
        L = [(-D / 2, ys - leg), (-0.36 * D, ys - leg), (-0.36 * D, ys)] + [(-0.36 * D * math.cos(math.pi * i / m), ys + r * math.sin(math.pi * i / m)) for i in range(1, m)] + [(0.36 * D, ys), (0.36 * D, ys - leg), (D / 2, ys - leg)]
        P = lambda a, y, rad: (cx + rad * math.cos(a0 + a), y, cz + rad * math.sin(a0 + a))
        V, F = [], []
        for (a, y) in L: V += [P(a, y, R + p), P(a, yt, R + p), P(a, y, R - 0.01)]
        for i in range(len(L) - 1):
            b, c = i * 3, (i + 1) * 3
            if abs(L[i + 1][0] - L[i][0]) > 1e-6: F.append((b, b + 1, c + 1, c))        # the face of the band
            F.append((b + 2, b, c, c + 2))                                              # under it
        S.add(V, F, tint=col, mat='flat', auto=False)


def drum(S, T_, cx, cz, R, y0, yr, y1, Ro, dome, cs, segs=16, nwin=8, narc=16, stars=None):
    """A drum with its narrow windows, a band of small arches and a cornice, the onion on it and the cross."""
    wall, trim = lin(WH), lin(TRIM)
    ring = [(cx, cz, math.cos(TAU * k / segs), math.sin(TAU * k / segs)) for k in range(segs)]
    ra = 0.36 * TAU / narc * R; ys = y1 - 0.5 - 1.9 * ra                         # the arches under the cornice; the windows between the foot and them
    yw = yr + 0.62; hwn = ys - 0.9 * ra - 0.22 - yw
    prof = [(R + 0.16, y0), (R + 0.16, yr + 0.2), (R + 0.04, yr + 0.3), (R, yr + 0.3), (R, yw), (R, yw + hwn * 0.5), (R, yw + hwn), (R, y1 - 0.5),
            (R + 0.07, y1 - 0.5), (R + 0.07, y1 - 0.4), (R + 0.16, y1 - 0.32), (R + 0.16, y1 - 0.2), (R + 0.25, y1 - 0.13), (R + 0.25, y1 - 0.03), (R - 0.2, y1)]
    sweep(S, ring, prof, wall, mat='plaster')
    w = min(0.3, R * 0.27)
    for k in range(nwin):
        a = TAU * (k + 0.5) / nwin
        f = Fr((cx + R * math.cos(a), 0, cz + R * math.sin(a)), (math.cos(a), 0, math.sin(a)))
        slit(S, f, yw, w, hwn - w / 2, trim, lin(0x10141c))
    arcade(S, cx, cz, R, 0.06, ys, y1 - 0.5, narc, trim, phase=TAU / narc / 2)
    top = onion(S, cx, y1 - 0.02, cz, Ro, dome, segs=20 if Ro > 1.2 else 16, stars=stars)
    cross(S, T_, cx, top - 0.12 * cs, cz, cs, lin(GOLD))


def bell(S, x, y, z, s, col):
    """A bell hanging from y: its shoulder, its waist, its lip turned out; dark inside."""
    prof = [(0.55, -0.8), (0.5, -0.74), (0.4, -0.6), (0.32, -0.4), (0.28, -0.2), (0.25, -0.1), (0.18, -0.03), (0.06, 0.0), (0.0, 0.0)]
    v, f = lathe([(r * s, yy * s) for (r, yy) in prof], c=(x, y, z), segs=12)
    S.add(v, f, tint=col, mat='metal')
    poly(S, [(x + 0.5 * s * math.cos(TAU * k / 12), y - 0.72 * s, z + 0.5 * s * math.sin(TAU * k / 12)) for k in range(12)], lin(0x120e08), (0, -1, 0))
    ball(S, (x, y - 0.78 * s, z), 0.07 * s, lin(0x2a2420), 'metal', segs=6, rings=4)
    tube(S, [(x, y, z), (x, y + 0.12, z)], 0.035 * s + 0.01, segs=5, col=lin(0x2a2420), mat='metal')


def room_in(S, cx, cz, hx, hz, y0, y1, holes, wall, dado, ydado=1.25):
    """The inside faces of a room's four walls. holes: {side: [(at, width, y0, y1)]}, at along x (n, s) or z (e, w)."""
    sides = {'n': (Fr((cx, 0, cz - hz), (0, 0, 1)), hx, 1, cx), 's': (Fr((cx, 0, cz + hz), (0, 0, -1)), hx, -1, cx),
             'e': (Fr((cx + hx, 0, cz), (-1, 0, 0)), hz, 1, cz), 'w': (Fr((cx - hx, 0, cz), (1, 0, 0)), hz, -1, cz)}
    for side, (fr, half, sg, mid) in sides.items():
        hs = [(sg * (at - mid) - ww / 2, sg * (at - mid) + ww / 2, ya, yb) for (at, ww, ya, yb) in holes.get(side, [])]
        panel(S, fr, -half, half, y0, ydado, dado, hs, edge='lrb')
        panel(S, fr, -half, half, ydado, y1, wall, hs, edge='lrt')
        cuts = sorted((h[0], h[1]) for h in hs if h[2] < ydado < h[3]); a = -half                       # a rail over the dado, between the doors
        for (ha, hb) in cuts + [(half, half)]:
            if ha - a > 0.02: fbox(S, fr, a, ha, ydado - 0.03, ydado + 0.03, 0.0, 0.025, lin(DADO, 0.6), skip='k', step=1.4)
            a = hb
    return sides


# ---- the church ---------------------------------------------------------------------------------------------------------
def church():
    S, T_ = Soup(), Soup(); T_.plain = S
    wall, trim, snow, green, field = lin(WH), lin(TRIM), lin(SNOW), lin(GREEN), lin(FIELD)
    plc = lambda p: lin(PLINTH, 0.7 + 0.3 * min(1.0, max(0.0, (p[1] + 0.3) / 0.8)))
    inw, dado, floor = lin(INWALL), lin(DADO), lin(FLOOR)
    YW, YC = 0.66, 6.1                                  # the top of the plinth, the foot of the cube's cornice
    PL = [(0.2, -0.9), (0.2, -0.3), (0.2, 0.1), (0.2, 0.5), (0.22, 0.52), (0.22, 0.58), (0.1, 0.66), (0.0, 0.66)]

    # ---- the cube: four walls in three bays between pilaster strips, the cornice, a row of kokoshniki, the roof ----
    for fr, kind in ((Fr((0, 0, C), (0, 0, 1)), 'win'), (Fr((0, 0, -C), (0, 0, -1)), 'win'), (Fr((C, 0, 0), (1, 0, 0)), 'apse'), (Fr((-C, 0, 0), (-1, 0, 0)), 'ref')):
        for s in (-1, 1):                                                       # the corners: a broad strip and a narrower one on it
            a0, a1 = sorted((s * 3.62, s * (C + 0.09))); fbox(S, fr, a0, a1, YW, YC, 0.0, 0.09, wall, 'plaster', skip='kb', step=1.3)
            a0, a1 = sorted((s * 4.02, s * (C + 0.18))); fbox(S, fr, a0, a1, YW, YC, 0.09, 0.18, wall, 'plaster', skip='kb', step=1.3)
            a0, a1 = sorted((s * 3.58, s * (C + 0.22))); fbox(S, fr, a0, a1, YC - 0.2, YC, 0.0, 0.22, trim, skip='kt')
        if kind == 'win':
            for s in (-1, 1):
                fbox(S, fr, s * 1.45 - 0.18, s * 1.45 + 0.18, YW, YC, 0.0, 0.1, wall, 'plaster', skip='kb', step=1.3)
                fbox(S, fr, s * 1.45 - 0.22, s * 1.45 + 0.22, YC - 0.2, YC, 0.0, 0.14, trim, skip='kt')
                a0, a1 = sorted((s * 1.63, s * 3.62))
                panel(S, fr, a0, a1, YW, YC, wall, [(s * 2.5 - 0.45, s * 2.5 + 0.45, 2.6, 4.8)])
                window(S, fr, s * 2.5, 2.6, 0.9, 2.2, trim, field, t=0.5, snow=snow)
            panel(S, fr, -1.27, 1.27, YW, YC, wall)
            kokoshnik(S, fr, 0, 2.3, 0.5, 1.15, 0.07, 0.0, trim, lin(0x34506e), bands=((1.0, 0.0), (0.84, -0.03), (0.7, -0.055)), n=4, backface=False)       # an icon case in the middle bay
            fbox(S, fr, -0.62, 0.62, 2.18, 2.3, 0.0, 0.14, trim, skip='k')
            fbox(S, fr, -0.5, 0.5, 2.3, 2.34, 0.02, 0.13, snow, skip='kb')
        else:
            hole = (-2.72, 2.72, YW, 4.6) if kind == 'apse' else (-3.5, 3.5, YW, 4.7)
            panel(S, fr, -3.62, 3.62, YW, YC, wall, [hole])
        for ac in (-3.0, 0.0, 3.0): kokoshnik(S, fr, ac, 7.0, 1.5, 1.55, 0.14, -0.22, trim, field, bands=((1.0, 0.0), (0.86, -0.06), (0.73, -0.12)), top=green)
    SQ = [(C, C), (-C, C), (-C, -C), (C, -C)]
    cornice(S, SQ, YC, trim, closed=True)
    E, apex = C + 0.14, (0.0, 9.3, 0.0)
    for (ux, uz) in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        rx, rz = uz, -ux
        EL, ER = (ux * E - rx * E, 7.0, uz * E - rz * E), (ux * E + rx * E, 7.0, uz * E + rz * E)
        slope(S, EL, ER, apex, apex, green, nu=8, nv=5)
        seams(S, EL, ER, apex, apex, lin(GREEN, 1.15), upto=0.5)
        slope(S, EL, ER, apex, apex, snow, nu=10, nv=4, lift=0.09, t0=0.33, ragged=0.06)

    # ---- five drums and their domes: the middle one gilded, the others blue with gold stars ----
    drum(S, T_, 0, 0, 1.05, 8.3, 8.75, 12.3, 1.5, lin(GOLD), 1.1)
    for sx in (-1, 1):
        for sz in (-1, 1): drum(S, T_, sx * 2.7, sz * 2.7, 0.7, 7.5, 7.95, 10.75, 1.0, lin(BLUE), 0.75, narc=12, stars=lin(GOLD))

    # ---- the plinth round the whole church, open at the two doors ----
    for pts in ([(-6.15, 3.5), (-C, 3.5), (-C, C), (C, C), (C, 2.7)], [(C, -2.7), (C, -C), (-C, -C), (-C, -3.5), (-10, -3.5), (-10, -1.75), (-13.5, -1.75), (-13.5, -1.0)],
                [(-13.5, 1.0), (-13.5, 1.75), (-10, 1.75), (-10, 3.5), (-8.35, 3.5)]):
        pts = list(reversed(pts))                                               # (the way along that has the outside on its (dz, -dx) side)
        sweep(S, path(pts), PL, plc, mat='plaster', closed=False, caps='se')

    # ---- the apse: half an oval, three small windows, its own cornice, a half-dome of sheet iron, a small cross ----
    AX, AZ = 2.3, 2.7
    def apse_at(t):
        nx, nz = math.cos(t) / AX, math.sin(t) / AZ; l = math.hypot(nx, nz)
        return (C + AX * math.cos(t), AZ * math.sin(t), nx / l, nz / l)
    AN = [apse_at(-math.pi / 2 + math.pi * k / 20) for k in range(21)]
    sweep(S, AN, PL, plc, mat='plaster', closed=False)
    sweep(S, AN, [(0, YW), (0, 1.5), (0, 2.5), (0, 3.4), (0, 4.02)], wall, mat='plaster', closed=False)
    cornice(S, None, 4.02, trim, k=0.6, nodes=AN, top_in=0.5)
    for t in (-75, -26, 26, 75):
        x, z, nx, nz = apse_at(math.radians(t)); fbox(S, Fr((x, 0, z), (nx, 0, nz)), -0.14, 0.14, YW, 4.02, -0.06, 0.07, wall, 'plaster', skip='kb', step=1.3)
    for t in (-51, 0, 51):
        x, z, nx, nz = apse_at(math.radians(t)); window(S, Fr((x, 0, z), (nx, 0, nz)), 0, 2.05, 0.46, 1.15, trim, field, k=0.62, snow=snow, sunk=0.04)
    YA, HA = 4.56, 1.5
    def conch(t, ph, lift=0.0):
        cp = math.cos(ph)
        return (C + (AX + 0.2 + lift) * cp * math.cos(t), YA + (HA + lift) * math.sin(ph), (AZ + 0.2 + lift) * cp * math.sin(t))
    NT, NP = 16, 6
    for (lift, p0, col) in ((0.0, 0.0, green), (0.07, 0.6, snow)):
        V = [conch(-math.pi / 2 + math.pi * i / NT, p0 + ((rnd.random() - 0.5) * 0.16 if lift and j == 0 else 0.0) + (math.pi / 2 - p0) * j / NP, lift) for i in range(NT + 1) for j in range(NP + 1)]
        F = []
        for i in range(NT):
            for j in range(NP):
                q = [i * (NP + 1) + j, (i + 1) * (NP + 1) + j, (i + 1) * (NP + 1) + j + 1, i * (NP + 1) + j + 1]
                q = [q[k] for k in range(4) if (Vector(V[q[k]]) - Vector(V[q[k - 1]])).length > 1e-6]
                if len(q) >= 3: F.append(tuple(q))
        a, b, c = (Vector(V[k]) for k in F[0][:3])
        if (b - a).cross(c - a).dot(a - Vector((C, YA, 0))) < 0: F = [tuple(reversed(f)) for f in F]
        S.add(V, F, tint=col, mat='flat', auto=False)
    for i in range(1, NT, 2):                                                    # its seams
        t = -math.pi / 2 + math.pi * i / NT
        tube(S, [conch(t, math.pi / 2 * j / 5 * 0.62, 0.012) for j in range(6)], 0.022, segs=4, col=lin(GREEN, 1.15), caps=(False, False))
    sweep(S, AN, [(0.2, YA - 0.02), (0.24, YA - 0.02), (0.24, YA + 0.04), (0.2, YA + 0.05)], lin(GREEN, 0.9), closed=False)                 # the edge of the eaves
    cross(S, T_, C + 0.75, YA + HA - 0.1, 0.0, 0.5, lin(GOLD))

    # ---- the refectory: low walls, its own cornice, a hipped roof of green sheet iron ----
    YR = 3.98                                                                   # the foot of its cornice (which is 0.72 high)
    RS, RN, RW = Fr((-7.25, 0, 3.5), (0, 0, 1)), Fr((-7.25, 0, -3.5), (0, 0, -1)), Fr((-10, 0, 0), (-1, 0, 0))
    for fr in (RS, RN):
        a0, a1 = (-2.75 - 0.09, -2.35) if fr is RS else (2.35, 2.75 + 0.09)     # the pilaster strip at its west corner
        fbox(S, fr, a0, a1, YW, YR, 0.0, 0.09, wall, 'plaster', skip='kb', step=1.3)
        fbox(S, fr, a0 - 0.04, a1 + 0.04, YR - 0.16, YR, 0.0, 0.13, trim, skip='kt')
    panel(S, RS, -2.35, -1.1, YW, YR, wall, edge='ltb'); panel(S, RS, 1.1, 2.75, YW, YR, wall, edge='tb')
    panel(S, RS, -1.1, 1.1, -0.15, YR, wall, [(-0.8, 0.8, 0.0, 2.5)], edge='t')
    panel(S, RN, -2.75, 2.35, YW, YR, wall, [(-0.45, 0.45, 1.6, 3.2)], edge='rtb')
    window(S, RN, 0, 1.6, 0.9, 1.6, trim, field, t=0.45, k=0.8, snow=snow)
    for s in (-1, 1):
        a0, a1 = sorted((s * 1.75, s * 3.1)); panel(S, RW, a0, a1, YW, YR, wall)
        a0, a1 = sorted((s * 3.1, s * 3.59)); fbox(S, RW, a0, a1, YW, YR, 0.0, 0.09, wall, 'plaster', skip='kb', step=1.3)
        fbox(S, RW, a0 - 0.04, a1 + 0.04, YR - 0.16, YR, 0.0, 0.13, trim, skip='kt')
    cornice(S, [(-10, 1.75), (-10, 3.5), (-C, 3.5)][::-1], YR, trim, k=0.8)
    cornice(S, [(-C, -3.5), (-10, -3.5), (-10, -1.75)][::-1], YR, trim, k=0.8)
    YE, YRG, XE = 4.7, 6.0, -10.24                                              # eaves, ridge, the west eaves
    for s in (1, -1):                                                           # the two long slopes, and half a hip each side of the tower
        EL, ER, RR, RL = (XE, YE, s * 3.74), (-C, YE, s * 3.74), (-C, YRG, 0.0), (-7.0, YRG, 0.0)
        if s < 0: EL, ER, RR, RL = ER, EL, RL, RR
        slope(S, EL, ER, RR, RL, green, nu=6, nv=4); seams(S, EL, ER, RR, RL, lin(GREEN, 1.15), upto=0.42)
        slope(S, EL, ER, RR, RL, snow, nu=8, nv=4, lift=0.09, t0=0.3, ragged=0.06)
    EL, ER, RP = (XE, YE, -3.74), (XE, YE, 3.74), (-7.0, YRG, 0.0)
    slope(S, EL, ER, RP, RP, green, nu=6, nv=4); seams(S, EL, ER, RP, RP, lin(GREEN, 1.15), upto=0.42)
    slope(S, EL, ER, RP, RP, snow, nu=8, nv=4, lift=0.09, t0=0.3, ragged=0.06)

    # ---- the bell tower: a square base in two storeys, an eight-sided belfry open on every face, a tented roof ----
    TX, HT = -11.75, 1.75
    TW, TS, TN, TE = Fr((TX - HT, 0, 0), (-1, 0, 0)), Fr((TX, 0, HT), (0, 0, 1)), Fr((TX, 0, -HT), (0, 0, -1)), Fr((TX + HT, 0, 0), (1, 0, 0))
    YS, YT = 4.62, 7.9                                                          # the string course, the foot of the cornice
    for fr in (TW, TS, TN, TE):
        lo = YW if fr is not TE else YS + 0.28
        for s in (-1, 1):
            a0, a1 = sorted((s * 1.37, s * (HT + 0.09)))
            if fr is not TE: fbox(S, fr, a0, a1, lo, YS, 0.0, 0.09, wall, 'plaster', skip='kb', step=1.3)
            fbox(S, fr, a0, a1, YS + 0.28, YT, 0.0, 0.09, wall, 'plaster', skip='kb', step=1.3)
            fbox(S, fr, min(a0, a1) - 0.04, max(a0, a1) + 0.04, YT - 0.16, YT, 0.0, 0.13, trim, skip='kt')
        panel(S, fr, -1.37, 1.37, YS + 0.28, YT, wall, edge='lrt' if fr is TE else 'lrtb')
        if fr is TW:
            panel(S, fr, -1.37, -1.0, YW, YS, wall, edge='lt'); panel(S, fr, 1.0, 1.37, YW, YS, wall, edge='rt')
            panel(S, fr, -1.0, 1.0, -0.15, YS, wall, [(-0.7, 0.7, 0.0, 2.6)], edge='t')
        elif fr is not TE:
            panel(S, fr, -1.37, 1.37, YW, YS, wall)
            kokoshnik(S, fr, 0, 1.9, 0.48, 1.1, 0.07, 0.0, trim, lin(0x34506e), bands=((1.0, 0.0), (0.84, -0.03), (0.7, -0.055)), n=4, backface=False)
            fbox(S, fr, -0.6, 0.6, 1.78, 1.9, 0.0, 0.14, trim, skip='k'); fbox(S, fr, -0.5, 0.5, 1.9, 1.94, 0.02, 0.13, snow, skip='kb')
        if fr is not TE: window(S, fr, 0, 5.55, 0.5, 1.2, trim, field, k=0.66, snow=snow)
    TQ = [(TX + HT, HT), (TX - HT, HT), (TX - HT, -HT), (TX + HT, -HT)]
    sweep(S, path(TQ, True), [(0.0, YS), (0.08, YS), (0.08, YS + 0.1), (0.15, YS + 0.14), (0.15, YS + 0.23), (0.0, YS + 0.28)], trim)
    cornice(S, TQ, YT, trim, closed=True, top_in=0.5)
    AP, YB, YBT = 1.62, 8.8, 11.45                                              # the belfry: its flats from the middle, its floor, the foot of its cornice
    side = 2 * AP * math.tan(math.pi / 8); ow, ysp, isd = 0.42, 10.45, (AP - 0.4) * math.tan(math.pi / 8)
    arc = [(ow * math.cos(math.pi * k / 8), ysp + ow * math.sin(math.pi * k / 8)) for k in range(9)]
    for k in range(8):
        a = TAU * k / 8; fr = Fr((TX + AP * math.cos(a), 0, AP * math.sin(a)), (math.cos(a), 0, math.sin(a)))
        for (o, hs, sg) in ((0.0, side / 2, 1), (-0.4, isd, -1)):                # its outer face, its inner face
            V = [fr.P(-hs, YB, o), fr.P(hs, YB, o), fr.P(-hs, 9.3, o), fr.P(-ow, 9.3, o), fr.P(ow, 9.3, o), fr.P(hs, 9.3, o), fr.P(-hs, ysp, o), fr.P(-ow, ysp, o), fr.P(ow, ysp, o), fr.P(hs, ysp, o), fr.P(-hs, YBT, o), fr.P(hs, YBT, o)]
            n0 = len(V)
            F = [(0, 1, 5, 4), (0, 4, 3, 2), (2, 3, 7, 6), (4, 5, 9, 8), (6, 7, n0 + 17, 10), (8, 9, 11, n0 + 1)]
            for (x, y) in arc: V += [fr.P(x, y, o), fr.P(x, YBT, o)]
            F += [(n0 + 2 * i + 2, n0 + 2 * i, n0 + 2 * i + 1, n0 + 2 * i + 3) for i in range(8)]
            if sg < 0: F = [tuple(reversed(f)) for f in F]
            S.add(V, F, tint=wall, mat='flat', auto=False)
        reveal(S, fr, -ow, ow, 9.3, ysp, 0.0, -0.4, lin(WH, 0.95), sides='lrb')
        V = [fr.P(x, y, 0.0) for (x, y) in arc] + [fr.P(x, y, -0.4) for (x, y) in arc]
        S.add(V, [(i, i + 1, 9 + i + 1, 9 + i) for i in range(8)], tint=lin(WH, 0.95), mat='flat', auto=False)
        fbox(S, fr, -ow - 0.06, ow + 0.06, 9.3, 9.36, -0.02, 0.07, trim, skip='kb'); fbox(S, fr, -ow, ow, 9.36, 9.4, -0.3, 0.05, snow, skip='kb')            # the sill of the opening, snow on it
        fbox(S, fr, -side / 2, side / 2, 9.9, 9.98, 0.0, 0.05, trim, skip='klr'); fbox(S, fr, -side / 2, -ow, ysp - 0.08, ysp, 0.0, 0.06, trim, skip='kl'); fbox(S, fr, ow, side / 2, ysp - 0.08, ysp, 0.0, 0.06, trim, skip='kr')
        kokoshnik(S, fr, 0, 12.06, side / 2 + 0.1, 0.62, 0.3, 0.05, trim, field, bands=((1.0, 0.0), (0.8, -0.05), (0.62, -0.1)), top=green, n=4)       # a small gable at the foot of the tent
    OCT = ngon(TX, 0, AP)
    for (x, z) in OCT:                                                          # a roll up each corner of the belfry
        v, f = lathe([(0.07, YB), (0.07, YBT)], c=(x, 0, z), segs=6); S.add(v, f, tint=trim, mat='flat')
    sweep(S, path(OCT, True, step=0.8), [(0.0, YBT), (0.07, YBT), (0.07, YBT + 0.1), (0.02, YBT + 0.1), (0.02, YBT + 0.3), (0.16, YBT + 0.36), (0.16, YBT + 0.46), (0.3, YBT + 0.52), (0.3, YBT + 0.62), (-0.2, YBT + 0.65)], trim)
    for (x, z, nx, nz) in spots(OCT, 0.26, True):
        fbox(S, Fr((x, 0, z), (nx, 0, nz)), -0.06, 0.06, YBT + 0.13, YBT + 0.3, 0.02, 0.12, trim, skip='kt')
    poly(S, [(x, YB + 0.002, z) for (x, z) in ngon(TX, 0, AP - 0.38)], lin(0x8a8478), (0, 1, 0), mat='stone', centre=(TX, YB + 0.002, 0), uv=lambda p: (p[0] / 2, p[2] / 2))       # the ringers' floor
    poly(S, [(x, YBT + 0.2, z) for (x, z) in ngon(TX, 0, AP - 0.38)], lin(0x3a2e24), (0, -1, 0), centre=(TX, YBT + 0.2, 0))                                                        # boards over their heads
    for sx in (-1, 1):                                                          # the corners of the square base, under snow
        for sz in (-1, 1):
            cq, v1, v2, tp = (TX + sx * 2.02, YB, sz * 2.02), (TX + sx * AP, YB, sz * AP * math.tan(math.pi / 8)), (TX + sx * AP * math.tan(math.pi / 8), YB, sz * AP), (TX + sx * 1.15, YB + 0.75, sz * 1.15)
            for (a, b) in ((v1, cq), (cq, v2)):
                poly(S, [a, b, tp], green, (sx, 2, sz)); poly(S, [tuple(Vector(a).lerp(Vector(tp), 0.12) + Vector((0, 0.07, 0))), tuple(Vector(b).lerp(Vector(tp), 0.25) + Vector((0, 0.07, 0))), tuple(Vector(tp) + Vector((sx * 0.05, 0.04, sz * 0.05)))], snow, (sx, 2, sz))
    bar(T_, 'woodH', (TX - 1.2, 10.9, -0.08), (TX + 1.2, 11.06, 0.08), lin(0x3a2a1c))                                            # the bells on their beam
    for (dx, s) in ((0.0, 1.0), (-0.86, 0.5), (0.86, 0.5)): bell(S, TX + dx, 10.9, 0.0, s, lin(0x8a6a2a))
    YTN, YTP, RTP = 12.1, 16.5, 0.24                                            # the tent: its eaves, its top, the half-width of its top
    tent = lambda y: (AP + 0.02) + (RTP - AP - 0.02) * (y - 12.5) / (YTP - 12.5)       # the flats from the middle, at height y
    TP = [(0.3, YTN), (0.02, 12.5)] + [(tent(y) - AP, y) for y in (13.5, 14.5, 15.5, YTP)]
    sweep(S, path(OCT, True, step=0.8), TP, green)
    sweep(S, path(OCT, True, step=0.8), [(0.31, YTN + 0.07), (0.13, 12.4)], snow)       # snow on its skirt
    rv = 1 / math.cos(math.pi / 8)
    for k in range(8):
        a = math.pi / 8 + TAU * k / 8
        tube(S, [(TX + (AP + 0.3) * rv * math.cos(a), YTN + 0.03, (AP + 0.3) * rv * math.sin(a)), (TX + (AP + 0.03) * rv * math.cos(a), 12.52, (AP + 0.03) * rv * math.sin(a)), (TX + (RTP + 0.01) * rv * math.cos(a), YTP, (RTP + 0.01) * rv * math.sin(a))],
             0.04, segs=4, col=lin(GREEN, 1.2), caps=(False, False))
    for (y, ph, k) in ((13.0, 0.0, 1.0), (14.55, math.pi / 4, 0.74)):               # two rows of small dormers
        for q in range(4):
            a = ph + TAU * q / 4; of = tent(y) + 0.06
            fr = Fr((TX, 0, 0), (math.cos(a), 0, math.sin(a)))
            wd, hd = 0.27 * k, 0.6 * k
            fbox(S, fr, -wd, wd, y, y + hd, of - 0.5, of, trim, skip='kb')
            slit(S, fr.at(0, of), y + 0.1 * k, 0.2 * k, 0.26 * k, trim, lin(0x0c0e12), fw=0.04, proud=0.03, n=4)
            g0, g1, gt = fr.P(-wd - 0.06, y + hd, of + 0.05), fr.P(wd + 0.06, y + hd, of + 0.05), fr.P(0, y + hd + 0.3 * k, of + 0.05)
            b0, b1, bt = fr.P(-wd - 0.06, y + hd, of - 0.6), fr.P(wd + 0.06, y + hd, of - 0.6), fr.P(0, y + hd + 0.3 * k, of - 0.6)
            poly(S, [g0, g1, gt], trim, fr.o)
            poly(S, [g0, gt, bt, b0], snow, -fr.r + UP); poly(S, [g1, b1, bt, gt], snow, fr.r + UP)
    v, f = lathe([(RTP * rv + 0.05, YTP - 0.04), (RTP * rv + 0.05, YTP + 0.04), (0.2, YTP + 0.1), (0.2, YTP + 0.45), (0.27, YTP + 0.5), (0.27, YTP + 0.56), (0.0, YTP + 0.58)], c=(TX, 0, 0), segs=12)
    S.add(v, f, tint=trim, mat='flat')
    top = onion(S, TX, YTP + 0.55, 0.0, 0.5, lin(GOLD), segs=14)
    cross(S, T_, TX, top - 0.08, 0.0, 0.66, lin(GOLD))

    # ---- the two doors: steps, a carved doorway, a hood ----
    stone = lin(0x8a8478)
    bar(T_, 'stone', (-15.5, -0.45, -1.1), (-13.5, -0.15, 1.1), stone)
    bar(T_, 'stone', (-8.35, -0.45, 3.5), (-6.15, -0.15, 5.0), stone)
    portal(S, T_, TW, 1.4, 2.6, trim, lin(0x34506e), 1.22, 1.0)
    portal(S, T_, RS.at(0), 1.6, 2.5, trim, lin(0x34506e), 1.3, 0.85)

    # ---- inside: the cube under a closed vault ----
    YV = 5.3
    room_in(S, 0, 0, 4.0, 4.0, 0.06, YV, {'w': [(0, 2.4, 0.0, 3.2)], 'n': [(-2.5, 0.9, 2.6, 4.8), (2.5, 0.9, 2.6, 4.8)], 's': [(-2.5, 0.9, 2.6, 4.8), (2.5, 0.9, 2.6, 4.8)]}, inw, dado)
    sweep(S, path([(-4, 4), (4, 4), (4, -4), (-4, -4)], True), [(0.0, YV - 0.2), (0.05, YV - 0.2), (0.05, YV - 0.12), (0.11, YV - 0.08), (0.11, YV), (0.0, YV)], lin(TRIM, 0.95))
    cloister(S, 0, 0, 4.0, 4.0, YV, 7.0 - YV, lin(VAULT))
    stonef = lambda x0, x1, z0, z1, y=0.06, c=floor: face(S, 'stone', (x0, y, z1), (x1 - x0, 0, 0), (0, 0, z0 - z1), c, step=1.0, tile=2.0)
    stonef(-4, 4, -4, 4)
    # ---- inside: the refectory under a low barrel vault, the passage under the tower under a small closed vault ----
    YRV, RZ = 3.45, 3.05
    R = room_in(S, -7.25, 0, 2.3, RZ, 0.06, YRV, {'e': [(0, 2.4, 0.0, 3.2)], 'w': [(0, 1.5, 0.0, 2.4)], 's': [(-7.25, 1.6, 0.0, 2.5)], 'n': [(-7.25, 0.9, 1.6, 3.2)]}, inw, dado)
    NB = 10
    vy = lambda z: YRV + (4.5 - YRV) * math.sqrt(max(0.0, 1 - (z / RZ) ** 2))
    zs = [RZ * math.cos(math.pi * i / NB) for i in range(NB + 1)]
    V = [(-9.55 + 4.6 * j / 4, vy(z), z) for z in zs for j in range(5)]         # the vault, and the wall under it at each end
    F = [((i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1, i * 5 + j) for i in range(NB) for j in range(4)]
    S.add(V, F, tint=lin(VAULT), mat='plaster', uv=[[(V[k][0] / 3, V[k][2] / 3) for k in f] for f in F], auto=False)
    for i in range(NB):
        z0, z1 = zs[i], zs[i + 1]
        for side in ('e', 'w'):
            fr, sg = R[side][0], R[side][2]
            a0, a1 = sorted((sg * z0, sg * z1))
            poly(S, [fr.P(a0, YRV, 0), fr.P(a1, YRV, 0), fr.P(a1, vy(a1), 0), fr.P(a0, vy(a0), 0)], inw, fr.o, mat='plaster', uv=lambda p: (p[2] / 3, p[1] / 3))
    stonef(-9.55, -4.95, -RZ, RZ)
    room_in(S, TX, 0, 1.3, 1.3, 0.06, 3.0, {'w': [(0, 1.4, 0.0, 2.6)], 'e': [(0, 1.4, 0.0, 2.4)]}, inw, dado)
    cloister(S, TX, 0, 1.3, 1.3, 3.0, 1.35, lin(VAULT), nu=5, nv=4)
    stonef(-13.05, -10.45, -1.3, 1.3)
    # ---- the doorways through the walls: jambs, heads, and the thresholds (6 cm under the floors, as the colliders are) ----
    sill, jamb = lin(0x7c7468), lin(INWALL, 0.93)
    def doorway(x0, x1, hz, h, f0, f1):
        """Through a wall across x between x0 and x1, 2 hz wide; the floors reach in to f0 and f1 from either side."""
        fr = Fr((x1, 0, 0), (1, 0, 0))                                          # (right = -z)
        reveal(S, fr, -hz, hz, 0.0, h, 0.0, x0 - x1, jamb, mat='plaster', sides='lrt')
        if f0 > x0: stonef(x0, f0, -hz, hz)
        if f1 < x1: stonef(f1, x1, -hz, hz)
        stonef(max(x0, f0), min(x1, f1), -hz, hz, 0.0, sill)
        if f0 > x0: poly(S, [(f0, 0, -hz), (f0, 0, hz), (f0, 0.06, hz), (f0, 0.06, -hz)], sill, (1, 0, 0))
        if f1 < x1: poly(S, [(f1, 0, -hz), (f1, 0, hz), (f1, 0.06, hz), (f1, 0.06, -hz)], sill, (-1, 0, 0))
    doorway(-4.95, -4.0, 1.2, 3.2, -4.725, -4.25)                                # refectory to cube
    doorway(-10.0, -9.55, 0.75, 2.4, -10.0, -9.775)                               # tower to refectory: the refectory's wall ...
    doorway(-10.45, -10.0, 0.7, 2.4, -10.225, -10.0)                              # ... and the tower's, 5 cm narrower each side
    for s in (-1, 1): poly(S, [(-10.0, 0, s * 0.7), (-10.0, 0, s * 0.75), (-10.0, 2.4, s * 0.75), (-10.0, 2.4, s * 0.7)], jamb, (1, 0, 0), mat='plaster')
    doorway(-13.5, -13.05, 0.7, 2.6, -13.5, -13.275)                              # the west door
    fr = Fr((-7.25, 0, 3.5), (0, 0, 1))                                          # the south door
    reveal(S, fr, -0.8, 0.8, 0.0, 2.5, 0.0, -0.45, jamb, mat='plaster', sides='lrt')
    stonef(-8.05, -6.45, 3.05, 3.275); stonef(-8.05, -6.45, 3.275, 3.5, 0.0, sill)
    poly(S, [(-8.05, 0, 3.275), (-6.45, 0, 3.275), (-6.45, 0.06, 3.275), (-8.05, 0.06, 3.275)], sill, (0, 0, 1))
    return S, T_


def build(): return [('church', finish('church', *church(), ao=(1.3, 0.62)))]
