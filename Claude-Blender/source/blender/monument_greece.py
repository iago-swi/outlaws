# The temple of Athena on the hill of Ithaca (src/levels/greece.js), a model of its own: a Doric peripteral temple of six by
# eleven columns on the game's plan, whose colliders stay in use. The platform of three steps, the columns (same places, same
# foot), the cella (same walls, same door, same floor and ceiling heights) stand where the game has them; what the game does
# not walk on (entablature, pediments, roof) is drawn as such a temple has it.
# Origin: the middle of the temple (the game's x = 0, z = -57) on the ground of the hill top (the game's y = 16); x as in the
# game, y up, +z the front (the sacred stair, the door of the cella).
import math, random
from mathutils import Vector
from lib import Soup
from town import lin, face, cut, finish

TAU = math.tau
MARBLE, BLUE, NAVY, RED, GOLD, BRONZE, CEDAR = 0xf0e9d8, 0x44699c, 0x2b4470, 0xb4604a, 0xd9b23a, 0x9a7030, 0xc9a274
SY = 1.1                                             # the top of the platform (stylobate): the game's y0 + 1.2
XA, ZA = 6.5, 12.5                                   # the axes of the colonnades
R0, R1, HS = 0.46, 0.37, 6.40                        # a column: radius at the foot (the game's), under the capital; height of the shaft
A0 = SY + 6.82                                       # the top of the capitals = the underside of the architrave
A1 = A0 + 0.72                                       # architrave | frieze
F1 = A1 + 0.76                                       # frieze | cornice
G1 = F1 + 0.34                                       # the top of the cornice (geison)
AH, TW = 0.42, 0.52                                  # half the thickness of the architrave; the width of a triglyph
OG = 0.50                                            # how far the cornice stands out from the frieze
SL, XE = 0.262, 7.50                                 # the slope of the roof (14.7 degrees); the eaves
CZ, CW, CD, CT = -1.2, 4.2, 8.0, 0.5                 # the cella: its middle, half its width, half its depth, its walls
ZT = ZA + AH - 0.07                                  # the plane of the tympanum
rnd = random.Random(41)


def mar(k=1.0): return lin(MARBLE, k)
def var(k=1.0, d=0.07): return lin(MARBLE, k * (1 - d / 2 + d * rnd.random()))
def yr(a): return G1 + 0.07 + (XE - abs(a)) * SL     # the height of the roof (its tiles) above a point


class Fr:
    """One side of the building seen from outside: a to the right, y up, o outwards (0 front, 1 east, 2 back, 3 west)."""
    U = ((1, 0), (0, -1), (-1, 0), (0, 1)); N = ((0, 1), (1, 0), (0, -1), (-1, 0))

    def __init__(self, k, cz=0.0): self.k = k % 4; self.u = Fr.U[self.k]; self.n = Fr.N[self.k]; self.cz = cz
    def P(self, a, y, o): return (a * self.u[0] + o * self.n[0], y, a * self.u[1] + o * self.n[1] + self.cz)
    def D(self, a, y, o): return (a * self.u[0] + o * self.n[0], y, a * self.u[1] + o * self.n[1])


def poly(S, mat, pts, col, out, tile=3.0):
    """One flat convex face whose front looks towards `out`; its texture lies flat on it, in metres."""
    pts = [tuple(p) for p in pts]
    a = Vector(pts[0]); n = Vector((0, 0, 0))
    for i in range(1, len(pts) - 1): n += (Vector(pts[i]) - a).cross(Vector(pts[i + 1]) - a)
    if n.length < 1e-12: return
    if n.dot(Vector(out)) < 0: pts.reverse(); n = -n
    k = max(range(3), key=lambda i: abs(n[i]))
    uv = [((p[2] if k == 0 else p[0]) / tile, (p[2] if k == 1 else p[1]) / tile) for p in pts]
    S.add(pts, [tuple(range(len(pts)))], tint=col, mat=mat, uv=[uv], auto=False)


def lq(S, fr, mat, pts, col, out, tile=3.0): poly(S, mat, [fr.P(*p) for p in pts], col, fr.D(*out), tile)


def lbox(S, fr, mat, a0, a1, y0, y1, o0, o1, col, faces='aAyYoO', seg=None):
    """The chosen faces of a box in a side's own measures (a/A its ends, y/Y below and above, o/O behind and in front),
    cut along its length every `seg` metres. col: a colour, or a function that gives one for each length."""
    n = max(1, math.ceil((a1 - a0) / seg - 1e-6)) if seg else 1
    for i in range(n):
        b0, b1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        c = col() if callable(col) else col
        F = {'a': ([(b0, y0, o0), (b0, y0, o1), (b0, y1, o1), (b0, y1, o0)], (-1, 0, 0)), 'A': ([(b1, y0, o0), (b1, y0, o1), (b1, y1, o1), (b1, y1, o0)], (1, 0, 0)),
             'y': ([(b0, y0, o0), (b1, y0, o0), (b1, y0, o1), (b0, y0, o1)], (0, -1, 0)), 'Y': ([(b0, y1, o0), (b1, y1, o0), (b1, y1, o1), (b0, y1, o1)], (0, 1, 0)),
             'o': ([(b0, y0, o0), (b1, y0, o0), (b1, y1, o0), (b0, y1, o0)], (0, 0, -1)), 'O': ([(b0, y0, o1), (b1, y0, o1), (b1, y1, o1), (b0, y1, o1)], (0, 0, 1))}
        for f in faces:
            if (f == 'a' and i) or (f == 'A' and i < n - 1): continue
            lq(S, fr, mat, F[f][0], c, F[f][1])


def tblock(T_, mat, lo, hi, col, tile=3.0):
    """A box with shared corners (Blender planes its edges), its texture laid flat on each face."""
    V = [(x, y, z) for y in (lo[1], hi[1]) for (x, z) in ((lo[0], lo[2]), (hi[0], lo[2]), (hi[0], hi[2]), (lo[0], hi[2]))]
    F = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    UV = []
    for f in F:
        P = [V[i] for i in f]
        k = min(range(3), key=lambda a: max(p[a] for p in P) - min(p[a] for p in P))
        UV.append([((p[2] if k == 0 else p[0]) / tile, (p[2] if k == 1 else p[1]) / tile) for p in P])
    T_.add(V, F, tint=col, mat=mat, uv=UV)


def fblock(T_, fr, a0, a1, y0, y1, o0, o1, col):
    lo, hi = fr.P(a0, y0, o0), fr.P(a1, y1, o1)
    tblock(T_, 'plaster', tuple(min(a, b) for a, b in zip(lo, hi)), tuple(max(a, b) for a, b in zip(lo, hi)), col)


def kq(S, P, UV, tint):
    """A face of the roof (the game's roof tiles), its front upwards."""
    n = (Vector(P[1]) - Vector(P[0])).cross(Vector(P[3]) - Vector(P[0]))
    if n.y < 0: P, UV = P[::-1], UV[::-1]
    UV = [(p[2] * 0.0003, 0.125 + p[0] * 0.0005) for p in P]
    S.add(P, [tuple(range(len(P)))], tint=tint, mat='kawara', uv=[UV], auto=False)


def turned(S, prof, c, segs, col, mat='plaster', tile=3.0):
    """A profile [(radius, height)] turned about the vertical through c, its outside to the right of the way it runs."""
    V, F, UV = [], [], []
    for (r, y) in prof:
        for i in range(segs): V.append((c[0] + r * math.cos(TAU * i / segs), c[1] + y, c[2] + r * math.sin(TAU * i / segs)))
    L = [0.0]
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]): L.append(L[-1] + math.hypot(r1 - r0, y1 - y0))
    rm = max(r for r, _ in prof)
    for j in range(len(prof) - 1):
        for i in range(segs):
            a, b = j * segs + i, j * segs + (i + 1) % segs
            F.append((a, a + segs, b + segs, b))
            u0, u1 = i / segs * TAU * rm / tile, (i + 1) / segs * TAU * rm / tile
            UV.append([(u0, L[j] / tile), (u0, L[j + 1] / tile), (u1, L[j + 1] / tile), (u1, L[j] / tile)])
    S.add(V, F, tint=col, mat=mat, uv=UV, auto=False)


# ---- the platform ------------------------------------------------------------------------------------------------------
def crepidoma(S):
    """Three steps all round (the game's three slabs): every block of its own shade, a shadow joint at the foot of each riser."""
    for i in range(3):
        y1 = 0.3 + 0.4 * i; y0 = y1 - 0.4
        for k in range(4):
            fr = Fr(k)
            half, D = (8.3 - 0.45 * i, 14.3 - 0.45 * i) if k % 2 == 0 else (14.3 - 0.45 * i, 8.3 - 0.45 * i)
            n = round(2 * half / 1.3)
            for j in range(n):
                a0, a1 = -half + 2 * half * j / n, -half + 2 * half * (j + 1) / n
                yb = y0 + 0.045 if i else y0
                lq(S, fr, 'plaster', [(a0, yb, D), (a1, yb, D), (a1, y1, D), (a0, y1, D)], var(0.98, 0.09), (0, 0, 1))
                if i:
                    lq(S, fr, 'plaster', [(a0, yb, D - 0.025), (a1, yb, D - 0.025), (a1, yb, D), (a0, yb, D)], mar(0.75), (0, -1, 0))
                    lq(S, fr, 'plaster', [(a0, y0, D - 0.025), (a1, y0, D - 0.025), (a1, yb, D - 0.025), (a0, yb, D - 0.025)], mar(0.62), (0, 0, 1))
                if i < 2:
                    b0, b1 = max(a0, -(half - 0.45)), min(a1, half - 0.45)
                    lq(S, fr, 'plaster', [(a0, y1, D), (a1, y1, D), (b1, y1, D - 0.45), (b0, y1, D - 0.45)], var(1.0, 0.07), (0, 1, 0))


def pavement(S):
    """The top of the platform: slabs, a column on every second one, with open joints over a darker bed."""
    xs = [-7.4] + [-5.85 + 1.3 * k for k in range(10)] + [7.4]
    zs = [-13.4] + [-11.875 + 1.25 * k for k in range(20)] + [13.4]
    g = 0.004
    poly(S, 'plaster', [(-7.4, SY - 0.1, -13.4), (7.4, SY - 0.1, -13.4), (7.4, SY - 0.1, 13.4), (-7.4, SY - 0.1, 13.4)], mar(0.55), (0, 1, 0))
    for x0, x1 in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            if x0 >= -CW and x1 <= CW and z0 >= CZ - CD and z1 <= CZ + CD: continue          # under the floor of the cella
            xa, xb = x0 + (g if x0 > -7.4 else 0), x1 - (g if x1 < 7.4 else 0)
            za, zb = z0 + (g if z0 > -13.4 else 0), z1 - (g if z1 < 13.4 else 0)
            poly(S, 'plaster', [(xa, SY, za), (xb, SY, za), (xb, SY, zb), (xa, SY, zb)], var(1.0, 0.08), (0, 1, 0))


# ---- the columns -------------------------------------------------------------------------------------------------------
NF, NB = 20, 4
SHAFT = []                                            # one profile for all thirty: (height, radius) with the swelling of the shaft
for _j in range(NB + 1):
    _t = _j / NB
    SHAFT.append((HS * _t, R0 - (R0 - R1) * _t + 0.05 * _t * (1 - _t)))
CAPITAL = [(0.345, HS), (0.378, HS), (0.378, HS + 0.03), (0.425, HS + 0.085), (0.462, HS + 0.135), (0.490, HS + 0.175), (0.502, HS + 0.202), (0.497, HS + 0.215)]   # the rings, the swelling echinus


def column(S, T_, x, z):
    """Twenty flutes that meet in sharp edges, the shaft swelling a little (entasis); annulets, echinus and a square abacus."""
    per = NF * 3
    k0 = 0.96 + 0.07 * rnd.random()
    V, F, UV, tint = [], [], [], {}
    for j, (y, r) in enumerate(SHAFT):
        w = 0.9 + 0.1 * min(1.0, y / 1.2)                                         # weathered towards the foot
        for k in range(per):
            th = TAU * k / per
            rad = r if k % 3 == 0 else r * 0.949
            p = (x + rad * math.cos(th), SY + y, z + rad * math.sin(th))
            V.append(p); tint[p] = lin(MARBLE, k0 * w * (1.0 if k % 3 == 0 else 0.86))
    for j in range(NB):
        for k in range(per):
            a, b = j * per + k, j * per + (k + 1) % per
            F.append((a, a + per, b + per, b))
            UV.append([(k / per * 0.9, SHAFT[j][0] / 3), (k / per * 0.9, SHAFT[j + 1][0] / 3), ((k + 1) / per * 0.9, SHAFT[j + 1][0] / 3), ((k + 1) / per * 0.9, SHAFT[j][0] / 3)])
    S.add(V, F, tint=lambda p: tint[p], mat='plaster', uv=UV, auto=False)
    turned(S, CAPITAL, (x, SY, z), NF, lin(MARBLE, k0 * 1.02))
    tblock(T_, 'plaster', (x - 0.51, SY + HS + 0.215, z - 0.51), (x + 0.51, A0, z + 0.51), lin(MARBLE, k0 * 1.03))


def columns(S, T_):
    for i in range(6):
        for s in (-1, 1): column(S, T_, -XA + i * 2.6, s * ZA)
    for i in range(1, 10):
        for s in (-1, 1): column(S, T_, s * XA, -ZA + i * 2.5)


# ---- walls of squared stone --------------------------------------------------------------------------------------------
def ashlar(S, fr, a0, a1, o, rows, facing=1, block=1.3, holes=(), k=1.0, gap=0.004, first=None, bed=0.1):
    """Courses of blocks with open joints over a darker bed set `bed` behind them. rows: [(y0, y1)]; holes: (a0, a1, y0, y1).
    facing: 1 = the face looks outwards (+o), -1 inwards."""
    out = (0, 0, facing)
    for (xa, xb, ya, yb) in cut(a1 - a0, rows[0][0], rows[-1][1], [(h[0] - a0, h[1] - a0, h[2], h[3]) for h in holes]):
        lq(S, fr, 'plaster', [(a0 + xa, ya, o - facing * bed), (a0 + xb, ya, o - facing * bed), (a0 + xb, yb, o - facing * bed), (a0 + xa, yb, o - facing * bed)], mar(0.55 * k), out)
    for i, (y0, y1) in enumerate(rows):
        bl = first if (i == 0 and first) else block
        n = max(1, round((a1 - a0) / bl)); w = (a1 - a0) / n
        edges = [a0 + w * j for j in range(n + 1)]
        if i % 2 and n > 1: edges = [a0] + [a0 + w * (j + 0.5) for j in range(n)] + [a1]
        for b0, b1 in zip(edges, edges[1:]):
            pieces = [(b0, b1, y0, y1)]
            for (h0, h1, hy0, hy1) in holes:
                nxt = []
                for (p0, p1, q0, q1) in pieces:
                    if hy1 <= q0 + 1e-6 or hy0 >= q1 - 1e-6 or h1 <= p0 or h0 >= p1: nxt.append((p0, p1, q0, q1)); continue
                    if p0 < h0: nxt.append((p0, h0, q0, q1))
                    if p1 > h1: nxt.append((h1, p1, q0, q1))
                    if hy1 < q1 - 1e-6: nxt.append((max(p0, h0), min(p1, h1), hy1, q1))
                pieces = nxt
            c = lin(MARBLE, k * (0.95 + 0.1 * rnd.random()))
            for (p0, p1, q0, q1) in pieces:
                if p1 - p0 < 0.03: continue
                lq(S, fr, 'plaster', [(p0 + gap, q0 + gap, o), (p1 - gap, q0 + gap, o), (p1 - gap, q1 - gap, o), (p0 + gap, q1 - gap, o)], c, out)


def coffers(S, x0, x1, z0, z1, nx, nz, y, depth, rail, frame, side, ground, mat='plaster', mat2='plaster'):
    """A ceiling seen from below: a grid of beams with a sunk panel in every field."""
    cw, cd = (x1 - x0) / nx, (z1 - z0) / nz
    dn = (0, -1, 0)
    for i in range(nx):
        for j in range(nz):
            ax, bx, az, bz = x0 + cw * i, x0 + cw * (i + 1), z0 + cd * j, z0 + cd * (j + 1)
            r = rail / 2
            O = [(ax, y, az), (bx, y, az), (bx, y, bz), (ax, y, bz)]
            I = [(ax + r, y, az + r), (bx - r, y, az + r), (bx - r, y, bz - r), (ax + r, y, bz - r)]
            T = [(p[0], y + depth, p[2]) for p in I]
            c = frame() if callable(frame) else frame
            mid = ((ax + bx) / 2, y, (az + bz) / 2)
            for q in range(4):
                q2 = (q + 1) % 4
                poly(S, mat, [O[q], O[q2], I[q2], I[q]], c, dn)
                e = ((I[q][0] + I[q2][0]) / 2, y, (I[q][2] + I[q2][2]) / 2)
                poly(S, mat, [I[q], I[q2], T[q2], T[q]], side, (mid[0] - e[0], 0, mid[2] - e[2]))
            poly(S, mat2, T, ground, dn)


# ---- the cella ----------------------------------------------------------------------------------------------------------
DOOR = (-1.2, 1.2, SY, SY + 4.2)
ROWS_OUT = [(SY + 0.22, SY + 1.32)] + [(SY + 1.32 + 0.46 * i, SY + 1.32 + 0.46 * (i + 1)) for i in range(13)]       # to SY + 7.30
ROWS_IN = [(SY + 0.06, SY + 1.26)] + [(SY + 1.26 + 0.46 * i, SY + 1.26 + 0.46 * (i + 1)) for i in range(11)]       # to SY + 6.32


def cella(S, T_):
    """The house of the goddess: walls of marble in courses over a course of tall slabs, pilasters (antae) at the corners, a
    crowning band; the same inside, with a floor of slabs and a ceiling of cedar. The doorway and the walls are the game's."""
    for k in range(4):
        fr = Fr(k, CZ)
        half, D = (CW, CD) if k % 2 == 0 else (CD, CW)
        holes = (DOOR,) if k == 0 else ()
        # outside: the foot, the tall slabs, the courses
        for (b0, b1) in (((-half - 0.05, -1.2), (1.2, half + 0.05)) if k == 0 else ((-half - 0.05, half + 0.05),)):
            lbox(S, fr, 'plaster', b0, b1, SY, SY + 0.22, D, D + 0.05, lambda: var(0.97), 'OY', seg=1.6)
        ashlar(S, fr, -half + 0.78, half - 0.78, D + 0.02, ROWS_OUT[:1], block=1.55, holes=holes, k=1.0, bed=0.12)
        lbox(S, fr, 'plaster', -half + 0.78, half - 0.78, SY + 1.30, SY + 1.32, D, D + 0.02, mar(0.95), 'Y')
        ashlar(S, fr, -half + 0.78, half - 0.78, D, ROWS_OUT[1:], block=1.3, holes=holes, k=1.0)
        # the antae: a pilaster on each corner, with its capital
        for s in (-1, 1):
            e0, e1 = (half - 0.8, half + 0.04) if s > 0 else (-half - 0.04, -half + 0.8)
            ashlar(S, fr, e0, e1, D + 0.04, [(SY + 0.22, SY + 1.32)] + [(SY + 1.32 + 0.92 * i, SY + 1.32 + 0.92 * (i + 1)) for i in range(6)] + [(SY + 6.84, SY + 7.02)], block=9, k=1.03, bed=0.14)
            ei = e0 if s > 0 else e1
            lq(S, fr, 'plaster', [(ei, SY + 0.22, D), (ei, SY + 0.22, D + 0.04), (ei, SY + 7.02, D + 0.04), (ei, SY + 7.02, D)], mar(0.9), (-s, 0, 0))
            c0, c1, inner = e0 - 0.03, e1 + 0.03, 'a' if s > 0 else 'A'
            lbox(S, fr, 'plaster', c0, c1, SY + 7.02, SY + 7.08, D, D + 0.07, mar(1.02), 'Oy' + inner)
            lbox(S, fr, 'plaster', c0, c1, SY + 7.08, SY + 7.24, D, D + 0.055, mar(1.0), 'O' + inner)
            lbox(S, fr, 'plaster', c0 - 0.02, c1 + 0.02, SY + 7.24, SY + 7.30, D, D + 0.09, mar(1.03), 'Oy' + inner)
        # the crown of the wall under the ceiling of the colonnade
        lbox(S, fr, 'plaster', -half - 0.05, half + 0.05, SY + 7.30, SY + 7.36, D, D + 0.05, lambda: var(1.0, 0.04), 'Oy', seg=2.0)
        lbox(S, fr, 'plaster', -half - 0.07, half + 0.07, SY + 7.36, SY + 7.47, D, D + 0.07, lin(RED, 0.9), 'Oy', seg=2.0)
        lbox(S, fr, 'plaster', -half - 0.1, half + 0.1, SY + 7.47, A1, D, D + 0.1, lambda: var(1.02, 0.04), 'Oy', seg=2.0)
        # inside
        hi, Di = half - CT, D - CT
        ashlar(S, fr, -hi, hi, Di, ROWS_IN[:1], facing=-1, block=1.5, holes=holes, k=0.98)
        ashlar(S, fr, -hi, hi, Di, ROWS_IN[1:], facing=-1, block=1.3, holes=holes, k=0.98)
        lbox(S, fr, 'plaster', -hi, hi, SY + 6.32, SY + 6.38, Di - 0.03, Di, mar(1.0), 'oy', seg=2.0)
        lbox(S, fr, 'plaster', -hi, hi, SY + 6.38, SY + 6.52, Di - 0.02, Di, lin(RED, 0.85), 'oy', seg=2.0)
        lbox(S, fr, 'plaster', -hi, hi, SY + 6.52, SY + 6.60, Di - 0.05, Di, mar(1.0), 'oy', seg=2.0)
    # the floor: light slabs within a border of dark stone (the mosaic lies on it), a sill in the doorway
    x0, x1, z0, z1 = -CW + CT, CW - CT, CZ - CD + CT, CZ + CD - CT
    yf = SY + 0.06
    poly(S, 'plaster', [(x0, yf - 0.03, z0), (x1, yf - 0.03, z0), (x1, yf - 0.03, z1), (x0, yf - 0.03, z1)], mar(0.5), (0, 1, 0))
    nx, nz = 6, 12
    for i in range(nx):
        for j in range(nz):
            xa, xb, za, zb = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz
            edge = i in (0, nx - 1) or j in (0, nz - 1)
            c = lin(0xa9a59c, 0.9 + 0.2 * rnd.random()) if edge else var(0.98, 0.08)
            poly(S, 'plaster', [(xa + 0.004, yf, za + 0.004), (xb - 0.004, yf, za + 0.004), (xb - 0.004, yf, zb - 0.004), (xa + 0.004, yf, zb - 0.004)], c, (0, 1, 0))
    zd = CZ + CD - CT / 2                                                         # the floor ends in the middle of the wall, as the game's does
    poly(S, 'plaster', [(-1.2, yf, z1), (1.2, yf, z1), (1.2, yf, zd), (-1.2, yf, zd)], lin(0xa9a59c, 1.0), (0, 1, 0))
    poly(S, 'plaster', [(-1.2, SY, zd), (1.2, SY, zd), (1.2, yf, zd), (-1.2, yf, zd)], mar(0.9), (0, 0, 1))
    # the ceiling: beams of cedar, the fields between them painted blue
    coffers(S, x0, x1, z0, z1, 4, 8, SY + 6.6, 0.11, 0.34, lambda: lin(CEDAR, 0.9 + 0.2 * rnd.random()), lin(CEDAR, 0.9), lin(0x7fa6de, 1.0), mat='woodH', mat2='plaster')
    door(S, T_)


def door(S, T_):
    """The doorway: its sides and its head, a frame of two bands with a cornice over it, the two leaves of bronze thrown open."""
    fr = Fr(0, CZ)
    y0, y1 = SY, SY + 4.2
    for s in (-1, 1):
        lq(S, fr, 'plaster', [(s * 1.2, y0, CD - CT), (s * 1.2, y0, CD + 0.05), (s * 1.2, y1, CD + 0.05), (s * 1.2, y1, CD - CT)], mar(0.98), (-s, 0, 0))            # the side of the opening
        a0, a1 = (1.2, 1.37) if s > 0 else (-1.37, -1.2)
        lbox(S, fr, 'plaster', a0, a1, y0, y1 + 0.17, CD, CD + 0.05, mar(1.02), 'O', seg=1.4)
        b0, b1 = (1.37, 1.54) if s > 0 else (-1.54, -1.37)
        lbox(S, fr, 'plaster', b0, b1, y0, y1 + 0.34, CD, CD + 0.08, mar(1.04), 'O' + ('A' if s > 0 else 'a'), seg=1.4)
        lq(S, fr, 'plaster', [(s * 1.37, y0, CD + 0.05), (s * 1.37, y0, CD + 0.08), (s * 1.37, y1 + 0.17, CD + 0.08), (s * 1.37, y1 + 0.17, CD + 0.05)], mar(0.9), (-s, 0, 0))
    lq(S, fr, 'plaster', [(-1.2, y1, CD - CT), (1.2, y1, CD - CT), (1.2, y1, CD + 0.05), (-1.2, y1, CD + 0.05)], mar(0.95), (0, -1, 0))                          # the head of the opening
    lbox(S, fr, 'plaster', -1.2, 1.2, y1, y1 + 0.17, CD, CD + 0.05, mar(1.02), 'O', seg=1.3)
    lbox(S, fr, 'plaster', -1.37, 1.37, y1 + 0.17, y1 + 0.34, CD, CD + 0.08, mar(1.04), 'Oy', seg=1.4)
    lbox(S, fr, 'plaster', -1.62, 1.62, y1 + 0.34, y1 + 0.40, CD, CD + 0.10, mar(1.03), 'OyaA', seg=1.7)
    lbox(S, fr, 'plaster', -1.62, 1.62, y1 + 0.40, y1 + 0.47, CD, CD + 0.115, lin(RED, 0.9), 'OyaA', seg=1.7)
    lbox(S, fr, 'plaster', -1.70, 1.70, y1 + 0.47, y1 + 0.60, CD, CD + 0.20, mar(1.05), 'OyYaA', seg=1.7)
    # inside: the head of the opening on the inner face is the wall's own; the leaves stand open outside, at right angles to the wall
    bz = lin(BRONZE, 1.5)
    for s in (-1, 1):
        a0, a1 = (1.24, 1.36) if s > 0 else (-1.36, -1.24)
        o0, o1 = CD + 0.02, CD + 1.22
        lbox(S, fr, 'metal', a0, a1, y0 + 0.02, y1 - 0.02, o0, o1, lin(BRONZE, 1.15), 'aAYO')
        for (af, sg) in ((a0, -1), (a1, 1)):                                      # both faces: a frame of rails, three panels, bosses
            e = af + sg * 0.018
            def bar(o_a, o_b, ya, yb):
                P4 = [(e, ya, o_a), (e, ya, o_b), (e, yb, o_b), (e, yb, o_a)]
                lq(S, fr, 'metal', P4, bz, (sg, 0, 0))
                for (p, q, out) in (((ya, o_a), (ya, o_b), (0, -1, 0)), ((yb, o_a), (yb, o_b), (0, 1, 0)), ((ya, o_a), (yb, o_a), (0, 0, -1)), ((ya, o_b), (yb, o_b), (0, 0, 1))):
                    lq(S, fr, 'metal', [(af, p[0], p[1]), (e, p[0], p[1]), (e, q[0], q[1]), (af, q[0], q[1])], lin(BRONZE, 1.1), out)
            bar(o0 + 0.03, o0 + 0.15, y0 + 0.05, y1 - 0.05); bar(o1 - 0.15, o1 - 0.03, y0 + 0.05, y1 - 0.05)
            for yy in (y0 + 0.05, y0 + 1.25, y0 + 2.62, y1 - 0.19): bar(o0 + 0.15, o1 - 0.15, yy, yy + 0.14)
            for yy in (y0 + 0.72, y0 + 2.0, y0 + 3.3):
                for oo in (o0 + 0.42, o1 - 0.42):
                    apex = (af + sg * 0.05, yy, oo)
                    R = [(af, yy - 0.07, oo - 0.07), (af, yy - 0.07, oo + 0.07), (af, yy + 0.07, oo + 0.07), (af, yy + 0.07, oo - 0.07)]
                    for q in range(4): lq(S, fr, 'metal', [R[q], R[(q + 1) % 4], apex], lin(GOLD, 0.9), (sg, 0, 0))


# ---- the ceiling of the colonnade -----------------------------------------------------------------------------------------
def pteron(S):
    """Coffers of marble between the cella and the architrave, their grounds blue: what one sees looking up in the colonnade."""
    xi, zi = XA - AH, ZA - AH
    fr_c = lambda: var(1.0, 0.05)
    args = (A1, 0.13, 0.26, fr_c, mar(0.95), lin(0x7fa6de, 1.0))
    coffers(S, -xi, xi, CZ + CD, zi, 12, 5, *args)                               # before the door
    coffers(S, -xi, xi, -zi, CZ - CD, 12, 3, *args)                              # behind
    coffers(S, CW, xi, CZ - CD, CZ + CD, 2, 16, *args)
    coffers(S, -xi, -CW, CZ - CD, CZ + CD, 2, 16, *args)


# ---- the entablature ---------------------------------------------------------------------------------------------------------
GLYPH = [(0.0, -0.04), (0.043, 0.0), (0.130, 0.0), (0.173, -0.04), (0.217, 0.0), (0.303, 0.0), (0.347, -0.04), (0.390, 0.0), (0.477, 0.0), (0.52, -0.04)]


def triglyph_centres(Lh, sp):
    """Along one side: a triglyph over every column and over every space between; the last one stands on the corner, and the
    two metopes next to it share what that takes."""
    m = round(Lh / sp)
    c = [j * sp for j in range(-m, m + 1)]
    end = Lh + AH + 0.01 - TW / 2
    e = end - Lh
    c[0], c[-1] = -end, end
    c[1] -= e / 2; c[-2] += e / 2
    return c


def entablature(S, k):
    fr = Fr(k)
    Lh, D, sp = (XA, ZA, 1.3) if k % 2 == 0 else (ZA, XA, 1.25)
    cols = [-Lh + 2 * sp * i for i in range(round(Lh / sp) + 1)]
    op = D + AH + 0.01; om = op - 0.04                                           # the face of the triglyphs, of the metopes
    E = Lh + AH                                                                   # the corner of the architrave
    # the architrave: beams from column to column, a fillet (taenia) along the top
    edges = [-E] + cols[1:-1] + [E]
    for b0, b1 in zip(edges, edges[1:]):
        c = var(1.0, 0.08)
        lbox(S, fr, 'plaster', b0, b1, A0, A1 - 0.07, D + AH - 0.5, D + AH, c, 'O', seg=1.3)
        i0, i1 = max(b0, -(Lh - AH)), min(b1, Lh - AH)
        lbox(S, fr, 'plaster', i0, i1, A0, A1, D - AH, D - AH + 0.5, c, 'o', seg=1.3)
        s0, s1 = (b0, b1) if k % 2 == 0 else (i0, i1)
        lbox(S, fr, 'plaster', s0, s1, A0, A0 + 0.5, D - AH, D + AH, lin(MARBLE, 0.95), 'y', seg=1.3)
    lbox(S, fr, 'plaster', -E - 0.03, E + 0.03, A1 - 0.07, A1, D + AH, D + AH + 0.03, lin(RED, 0.95), 'Oy', seg=1.3)
    # the frieze: triglyphs and metopes
    C = triglyph_centres(Lh, sp)
    yt = F1 - 0.085
    for j, c in enumerate(C):
        a0 = c - TW / 2
        last, first = j == len(C) - 1, j == 0
        prof = [list(p) for p in GLYPH]
        if first: prof[0][1] = 0.0                                                # on the corner the triglyph is whole to its edge
        if last: prof[-1][1] = 0.0
        navy = lin(NAVY, 1.0)
        for (d0, e0), (d1, e1) in zip(prof, prof[1:]):
            sh = navy if abs(e0 - e1) < 1e-6 else lin(NAVY, 0.75)
            lq(S, fr, 'plaster', [(a0 + d0, A1, op + e0), (a0 + d1, A1, op + e1), (a0 + d1, yt, op + e1), (a0 + d0, yt, op + e0)], sh, (0, 0, 1))
        lq(S, fr, 'plaster', [(a0, yt, op), (a0 + TW, yt, op), (a0 + TW, F1, op), (a0, F1, op)], navy, (0, 0, 1))
        for q in (2, 5): lq(S, fr, 'plaster', [(a0 + prof[q][0], yt, op), (a0 + prof[q + 1][0], yt, om), (a0 + prof[q + 2][0], yt, op)], lin(NAVY, 0.6), (0, -1, 0))
        if not first:
            lq(S, fr, 'plaster', [(a0, yt, om), (a0 + 0.043, yt, op), (a0, yt, op)], lin(NAVY, 0.6), (0, -1, 0))
            lq(S, fr, 'plaster', [(a0, yt, om), (a0, yt, op), (a0, F1, op), (a0, F1, om)], navy, (-1, 0, 0))
        if not last:
            lq(S, fr, 'plaster', [(a0 + TW, yt, om), (a0 + 0.477, yt, op), (a0 + TW, yt, op)], lin(NAVY, 0.6), (0, -1, 0))
            lq(S, fr, 'plaster', [(a0 + TW, yt, om), (a0 + TW, yt, op), (a0 + TW, F1, op), (a0 + TW, F1, om)], navy, (1, 0, 0))
        # under it on the architrave: the regula and its six drops
        r0, r1 = a0 - (0.03 if first else 0), a0 + TW + (0.03 if last else 0)
        lbox(S, fr, 'plaster', r0, r1, A1 - 0.125, A1 - 0.07, D + AH, D + AH + 0.03, lin(BLUE, 0.9), 'OyaA')
        for i in range(6):
            g = a0 + TW * (i + 0.5) / 6
            yb, yg = A1 - 0.163, A1 - 0.125
            B4 = [(g - 0.026, yb, D + AH), (g + 0.026, yb, D + AH), (g + 0.026, yb, D + AH + 0.034), (g - 0.026, yb, D + AH + 0.034)]
            T4 = [(g - 0.018, yg, D + AH), (g + 0.018, yg, D + AH), (g + 0.018, yg, D + AH + 0.028), (g - 0.018, yg, D + AH + 0.028)]
            gc = mar(1.05)
            lq(S, fr, 'plaster', B4, gc, (0, -1, 0))
            lq(S, fr, 'plaster', [B4[3], B4[2], T4[2], T4[3]], gc, (0, 0, 1))
            lq(S, fr, 'plaster', [B4[0], B4[3], T4[3], T4[0]], gc, (-1, 0, 0))
            lq(S, fr, 'plaster', [B4[1], B4[2], T4[2], T4[1]], gc, (1, 0, 0))
    for c0, c1 in zip(C, C[1:]):                                                  # the metopes: a red ground, a round shield in low relief
        m0, m1 = c0 + TW / 2, c1 - TW / 2
        lq(S, fr, 'plaster', [(m0, A1, om), (m1, A1, om), (m1, F1 - 0.07, om), (m0, F1 - 0.07, om)], lin(RED, 0.8 + 0.1 * rnd.random()), (0, 0, 1))
        lbox(S, fr, 'plaster', m0, m1, F1 - 0.07, F1, om, om + 0.02, mar(1.0), 'Oy')
        cx, cy, rr = (m0 + m1) / 2, (A1 + F1 - 0.07) / 2, 0.235
        sc = var(1.04, 0.05)
        ring = [(cx + rr * math.cos(TAU * i / 12), cy + rr * math.sin(TAU * i / 12), om + 0.012) for i in range(12)]
        for i in range(12):
            lq(S, fr, 'plaster', [ring[i], ring[(i + 1) % 12], (cx, cy, om + 0.06)], sc, (0, 0, 1))
            lq(S, fr, 'plaster', [(ring[i][0], ring[i][1], om), (ring[(i + 1) % 12][0], ring[(i + 1) % 12][1], om), ring[(i + 1) % 12], ring[i]], mar(0.85), (ring[i][0] - cx, ring[i][1] - cy, 0))
    # the cornice: a bed, the sloping underside with its mutules (blue on red), the upright face, a crowning moulding
    og = op + OG
    Ei, Eo = E + 0.03, E + 0.01 + OG
    n = math.ceil(2 * Eo / 1.3)
    for i in range(n):
        t0, t1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
        c = var(1.0, 0.07)
        lq(S, fr, 'plaster', [(Ei * t0, F1, op + 0.02), (Ei * t1, F1, op + 0.02), (Ei * t1, F1 + 0.10, op + 0.02), (Ei * t0, F1 + 0.10, op + 0.02)], mar(1.0), (0, 0, 1))
        lq(S, fr, 'plaster', [(Ei * t0, F1 + 0.10, op + 0.02), (Ei * t1, F1 + 0.10, op + 0.02), (Eo * t1, F1, og), (Eo * t0, F1, og)], lin(RED, 0.8), (0, -1, 0))
        lq(S, fr, 'plaster', [(Eo * t0, F1, og), (Eo * t1, F1, og), (Eo * t1, F1 + 0.25, og), (Eo * t0, F1 + 0.25, og)], c, (0, 0, 1))
        e2 = Eo + 0.03
        lq(S, fr, 'plaster', [(Eo * t0, F1 + 0.25, og), (Eo * t1, F1 + 0.25, og), (e2 * t1, F1 + 0.28, og + 0.03), (e2 * t0, F1 + 0.28, og + 0.03)], mar(0.96), (0, -0.7, 0.7))
        lq(S, fr, 'plaster', [(e2 * t0, F1 + 0.28, og + 0.03), (e2 * t1, F1 + 0.28, og + 0.03), (e2 * t1, G1, og + 0.03), (e2 * t0, G1, og + 0.03)], mar(1.04), (0, 0, 1))
    M = list(C) + [(a + b) / 2 for a, b in zip(C, C[1:])]
    sl = 0.10 / (OG - 0.02)                                                       # the fall of the underside
    for c in M:
        o0, o1 = op + 0.07, og - 0.05
        ya, yb = F1 + 0.10 - (o0 - op - 0.02) * sl - 0.032, F1 + 0.10 - (o1 - op - 0.02) * sl - 0.032
        a0, a1 = c - TW / 2, c + TW / 2
        bl = lin(BLUE, 0.95)
        lq(S, fr, 'plaster', [(a0, ya, o0), (a1, ya, o0), (a1, yb, o1), (a0, yb, o1)], bl, (0, -1, 0))
        lq(S, fr, 'plaster', [(a0, yb, o1), (a1, yb, o1), (a1, yb + 0.032, o1), (a0, yb + 0.032, o1)], bl, (0, 0, 1))
        lq(S, fr, 'plaster', [(a0, ya, o0), (a0, yb, o1), (a0, yb + 0.032, o1), (a0, ya + 0.032, o0)], lin(BLUE, 0.7), (-1, 0, 0))
        lq(S, fr, 'plaster', [(a1, ya, o0), (a1, yb, o1), (a1, yb + 0.032, o1), (a1, ya + 0.032, o0)], lin(BLUE, 0.7), (1, 0, 0))


# ---- the gables ----------------------------------------------------------------------------------------------------------------
def relief(S, fr, pts, o0, d, col, mat='plaster', sides=True):
    """A convex outline [(a, y)] standing d proud of the plane o0."""
    lq(S, fr, mat, [(a, y, o0 + d) for a, y in pts], col, (0, 0, 1))
    if not sides: return
    ca, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    dk = tuple(v * 0.8 for v in col)
    for (a0, y0), (a1, y1) in zip(pts, pts[1:] + pts[:1]):
        lq(S, fr, mat, [(a0, y0, o0), (a1, y1, o0), (a1, y1, o0 + d), (a0, y0, o0 + d)], dk, ((a0 + a1) / 2 - ca, (y0 + y1) / 2 - cy, 0))


def limb(x0, y0, x1, y1, w0, w1=None):
    w1 = w0 if w1 is None else w1
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L / 2, dx / L / 2
    return [(x0 + nx * w0, y0 + ny * w0), (x0 - nx * w0, y0 - ny * w0), (x1 - nx * w1, y1 - ny * w1), (x1 + nx * w1, y1 + ny * w1)]


def oval(cx, cy, rx, ry, n=10, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    return [(cx + rx * math.cos(TAU * i / n) * c - ry * math.sin(TAU * i / n) * s, cy + rx * math.cos(TAU * i / n) * s + ry * math.sin(TAU * i / n) * c) for i in range(n)]


# the figures of the gable, each in its own measures (1 = its height standing; x towards the way it faces), as parts
# (outline, how far it stands out, what it is)
def fig_athena():
    return [([(-0.17, 0.0), (0.17, 0.0), (0.12, 0.56), (-0.12, 0.56)], 0.08, 'body'), ([(-0.12, 0.56), (0.12, 0.56), (0.155, 0.80), (-0.155, 0.80)], 0.09, 'body'),
            (oval(0, 0.895, 0.062, 0.085, 8), 0.10, 'body'), (limb(0.0, 0.95, 0.0, 1.12, 0.14, 0.05), 0.07, 'crest'),
            (limb(-0.14, 0.78, -0.30, 0.84, 0.065, 0.05), 0.07, 'body'), (limb(-0.30, 0.84, -0.33, 1.0, 0.05, 0.045), 0.07, 'body'),
            (limb(-0.33, 0.0, -0.33, 1.2, 0.024), 0.05, 'spear'), (limb(-0.33, 1.2, -0.33, 1.3, 0.05, 0.005), 0.05, 'gold'),
            (limb(0.14, 0.78, 0.27, 0.56, 0.065, 0.05), 0.07, 'body'), (oval(0.30, 0.50, 0.2, 0.2, 14), 0.13, 'shield'), (oval(0.30, 0.50, 0.06, 0.06, 6), 0.16, 'boss')]


def fig_stride():
    return [(limb(-0.02, 0.48, -0.27, 0.0, 0.11, 0.06), 0.06, 'body'), (limb(0.02, 0.48, 0.20, 0.26, 0.12, 0.085), 0.08, 'body'), (limb(0.20, 0.27, 0.21, 0.0, 0.075, 0.055), 0.08, 'body'),
            (limb(0.0, 0.43, 0.06, 0.80, 0.19, 0.24), 0.08, 'body'), (oval(0.10, 0.90, 0.064, 0.075, 8), 0.09, 'body'), (limb(0.0, 0.93, 0.16, 1.02, 0.07, 0.03), 0.07, 'crest'),
            (limb(0.0, 0.78, -0.17, 0.88, 0.065, 0.05), 0.06, 'body'), (limb(-0.40, 0.99, 0.44, 0.82, 0.022), 0.045, 'spear'),
            (oval(0.24, 0.60, 0.175, 0.175, 12), 0.13, 'shield'), (oval(0.24, 0.60, 0.05, 0.05, 6), 0.155, 'boss')]


def fig_kneel():
    return [(limb(-0.32, 0.045, -0.05, 0.06, 0.07, 0.07), 0.06, 'body'), (limb(-0.05, 0.06, -0.02, 0.36, 0.09, 0.11), 0.07, 'body'),
            (limb(0.0, 0.35, 0.22, 0.30, 0.11, 0.085), 0.08, 'body'), (limb(0.22, 0.31, 0.24, 0.0, 0.075, 0.055), 0.08, 'body'),
            (limb(0.0, 0.32, 0.04, 0.64, 0.19, 0.23), 0.08, 'body'), (oval(0.07, 0.735, 0.064, 0.075, 8), 0.09, 'body'), (limb(-0.03, 0.77, 0.13, 0.85, 0.07, 0.03), 0.07, 'crest'),
            (limb(-0.24, 0.50, 0.52, 0.66, 0.022), 0.045, 'spear'), (oval(0.25, 0.49, 0.17, 0.17, 12), 0.13, 'shield'), (oval(0.25, 0.49, 0.05, 0.05, 6), 0.155, 'boss')]


def fig_fallen():
    return [(limb(0.10, 0.25, 0.44, 0.11, 0.19, 0.17), 0.07, 'body'), (oval(0.02, 0.34, 0.066, 0.075, 8), 0.08, 'body'), (limb(-0.06, 0.38, 0.06, 0.44, 0.06, 0.03), 0.06, 'crest'),
            (limb(0.10, 0.22, 0.05, 0.0, 0.06, 0.05), 0.08, 'body'), (limb(0.44, 0.11, 0.74, 0.15, 0.115, 0.085), 0.07, 'body'), (limb(0.74, 0.15, 1.0, 0.035, 0.07, 0.05), 0.07, 'body'),
            (oval(0.30, 0.17, 0.15, 0.15, 12), 0.12, 'shield'), (oval(0.30, 0.17, 0.045, 0.045, 6), 0.145, 'boss')]


def pediment(S, T_, k):
    """One gable: the floor of the cornice, the blue field with Athena between fighting, kneeling and fallen warriors, the
    raking cornice with its gutter (sima), and the three acroteria in gold."""
    fr = Fr(k)
    og = ZA + AH + 0.01 + OG
    HX = XE - 0.30 / SL                                                           # where the raking cornice comes down on the level one
    yt = lambda a: yr(a) - 0.37                                                   # the top of the field
    # the floor
    lbox(S, fr, 'plaster', -XE + 0.04, XE - 0.04, G1 - 0.1, G1, ZT, og + 0.03, lambda: var(1.0, 0.05), 'Y', seg=1.3)
    # the field, in upright strips
    n = 16
    for i in range(n):
        a0, a1 = -HX + 2 * HX * i / n, -HX + 2 * HX * (i + 1) / n
        P = [(a0, G1, ZT), (a1, G1, ZT), (a1, yt(a1), ZT), (a0, yt(a0), ZT)]
        lq(S, fr, 'plaster', P, lin(BLUE, 0.95), (0, 0, 1))
    # the raking cornice and the gutter over it
    for s in (-1, 1):
        m = 6
        for i in range(m):
            a0, a1 = s * HX * i / m, s * HX * (i + 1) / m
            c = var(1.0, 0.06)
            lq(S, fr, 'plaster', [(a0, yt(a0), ZT), (a1, yt(a1), ZT), (a1, yt(a1), og), (a0, yt(a0), og)], mar(0.92), (0, -1, 0))
            lq(S, fr, 'plaster', [(a0, yt(a0), og), (a1, yt(a1), og), (a1, yr(a1) - 0.11, og), (a0, yr(a0) - 0.11, og)], c, (0, 0, 1))
        ae = XE - 0.04 / SL
        lq(S, fr, 'plaster', [(s * HX, G1, og), (s * ae, G1, og), (s * HX, yr(HX) - 0.11, og)], var(1.0, 0.06), (0, 0, 1))
        m = 7
        for i in range(m):
            a0, a1 = s * XE * i / m, s * XE * (i + 1) / m
            c = var(1.03, 0.05)
            lq(S, fr, 'plaster', [(a0, yr(a0) - 0.11, og), (a1, yr(a1) - 0.11, og), (a1, yr(a1) - 0.11, og + 0.05), (a0, yr(a0) - 0.11, og + 0.05)], mar(0.85), (0, -1, 0))
            lq(S, fr, 'plaster', [(a0, yr(a0) - 0.11, og + 0.05), (a1, yr(a1) - 0.11, og + 0.05), (a1, yr(a1) + 0.07, og + 0.05), (a0, yr(a0) + 0.07, og + 0.05)], c, (0, 0, 1))
            lq(S, fr, 'plaster', [(a0, yr(a0) + 0.07, og + 0.05), (a1, yr(a1) + 0.07, og + 0.05), (a1, yr(a1) + 0.07, og - 0.07), (a0, yr(a0) + 0.07, og - 0.07)], c, (0, 1, 0))
            lq(S, fr, 'plaster', [(a0, yr(a0) - 0.02, og - 0.07), (a1, yr(a1) - 0.02, og - 0.07), (a1, yr(a1) + 0.07, og - 0.07), (a0, yr(a0) + 0.07, og - 0.07)], c, (0, 0, -1))
    # the figures
    kinds = {'body': lambda: var(1.06, 0.04), 'crest': lambda: lin(RED, 1.0), 'spear': lambda: lin(GOLD, 0.8), 'gold': lambda: lin(GOLD, 1.0), 'boss': lambda: lin(GOLD, 1.0)}
    def put(parts, x, s, flip, shield):
        for (pts, d, kind) in parts:
            P = [(x + flip * s * px, G1 + s * py) for (px, py) in pts]
            if kind in ('shield',): relief(S, fr, P, ZT, d * 1.0, lin(shield, 0.95), mat='metal' if shield == GOLD else 'plaster')
            elif kind in ('gold', 'boss', 'spear'): relief(S, fr, P, ZT, d, kinds[kind](), mat='metal', sides=kind != 'boss')
            else: relief(S, fr, P, ZT, d, kinds[kind]())
    put(fig_athena(), 0.0, 1.22, 1, GOLD)
    sh = (RED, NAVY, GOLD) if k == 0 else (NAVY, RED, GOLD)
    for s in (-1, 1):
        put(fig_stride(), s * 1.5, 1.12, s, sh[0])
        put(fig_kneel(), s * 2.95, 1.0, -s, sh[1])
        put(fig_fallen(), s * 3.85, 1.05, s, sh[2])
        relief(S, fr, [(s * 5.22 + px, G1 + py) for (px, py) in oval(0, 0.105, 0.1, 0.1, 10)], ZT, 0.1, lin(sh[1], 0.95))
    # the acroteria: a palmette of gold on the top of the gable, a smaller one on each corner, each on its block
    ya = yr(0) + 0.07
    fblock(T_, fr, -0.34, 0.34, ya - 0.12, ya + 0.16, og - 0.42, og + 0.06, mar(1.03))
    palmette(S, fr, 0.0, ya + 0.16, og - 0.18, 1.0, 7)
    for s in (-1, 1):
        fblock(T_, fr, s * (XE - 0.56), s * (XE + 0.04), G1, G1 + 0.3, og - 0.46, og + 0.06, mar(1.03))
        palmette(S, fr, s * (XE - 0.26), G1 + 0.3, og - 0.2, 0.62, 5)


def slab(S, fr, pts, oc, t, col, mat='metal'):
    """A convex outline [(a, y)] as a plate of thickness t about the plane oc, seen from both sides."""
    lq(S, fr, mat, [(a, y, oc + t / 2) for a, y in pts], col, (0, 0, 1))
    lq(S, fr, mat, [(a, y, oc - t / 2) for a, y in pts], col, (0, 0, -1))
    ca, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    dk = tuple(v * 0.75 for v in col)
    for (a0, y0), (a1, y1) in zip(pts, pts[1:] + pts[:1]):
        lq(S, fr, mat, [(a0, y0, oc - t / 2), (a1, y1, oc - t / 2), (a1, y1, oc + t / 2), (a0, y0, oc + t / 2)], dk, ((a0 + a1) / 2 - ca, (y0 + y1) / 2 - cy, 0))


def palmette(S, fr, a, y, o, h, leaves):
    """Leaves spread like a hand over two scrolls: the ornament on a gable (h: its height)."""
    g = lin(GOLD)
    for i in range(leaves):
        ang = (i - (leaves - 1) / 2) * (2.5 / (leaves - 1))                       # from the upright
        L = h * (0.98 - 0.4 * (abs(ang) / 1.25) ** 1.5) - 0.2 * h
        dx, dy = math.sin(ang), math.cos(ang)
        nx, ny = dy, -dx
        bx, by = a + dx * 0.16 * h, y + 0.2 * h + dy * 0.1 * h
        w = 0.085 * h
        P = [(bx + nx * w * 0.35, by + ny * w * 0.35), (bx + dx * L * 0.62 + nx * w, by + dy * L * 0.62 + ny * w), (bx + dx * L, by + dy * L),
             (bx + dx * L * 0.62 - nx * w, by + dy * L * 0.62 - ny * w), (bx - nx * w * 0.35, by - ny * w * 0.35)]
        slab(S, fr, P, o, 0.07 * h, tuple(v * (1.0 if i % 2 == 0 else 0.86) for v in g))
    for s in (-1, 1):
        slab(S, fr, oval(a + s * 0.2 * h, y + 0.15 * h, 0.15 * h, 0.15 * h, 8), o, 0.09 * h, g)
    slab(S, fr, [(a - 0.11 * h, y), (a + 0.11 * h, y), (a + 0.08 * h, y + 0.3 * h), (a - 0.08 * h, y + 0.3 * h)], o, 0.1 * h, tuple(v * 0.9 for v in g))


# ---- the roof ----------------------------------------------------------------------------------------------------------------------
def roof(S):
    """Tiles of marble: ten rows of flat tiles up each slope, a cover tile over every joint, an antefix at the foot of each
    (the game's roof material, so that it carries whoever lands on it as the game's own roof does)."""
    ZR = ZA + AH + 0.01 + OG - 0.07                                               # between the gutters of the two gables
    NR, NC = 10, 40
    cw = 2 * ZR / NC                                                              # the width of a tile
    tint = (1.0, 0.95, 0.87)
    for s in (-1, 1):
        out = (s * SL, 1, 0)
        for j in range(NR):
            x0, x1 = XE - XE * j / NR, XE - XE * (j + 1) / NR
            y0, y1 = yr(x0) + 0.028, yr(x1)
            for i in range(10):
                z0, z1 = -ZR + 2 * ZR * i / 10, -ZR + 2 * ZR * (i + 1) / 10
                P = [(s * x0, y0, z0), (s * x0, y0, z1), (s * x1, y1, z1), (s * x1, y1, z0)]
                UV = [(z0 / (cw * 4), j / 4), (z1 / (cw * 4), j / 4), (z1 / (cw * 4), (j + 1) / 4), (z0 / (cw * 4), (j + 1) / 4)]
                kq(S, P, UV, tuple(v * (0.93 + 0.07 * rnd.random()) for v in tint))
                yb = G1 if j == 0 else yr(x0)
                poly(S, 'plaster', [(s * x0, yb, z0), (s * x0, yb, z1), (s * x0, y0, z1), (s * x0, y0, z0)], mar(0.98 if j == 0 else 0.8), (s, 0, 0))
        for i in range(10):                                                       # under the edge of the eaves
            z0, z1 = -ZR + 2 * ZR * i / 10, -ZR + 2 * ZR * (i + 1) / 10
            poly(S, 'plaster', [(s * (XE - 0.05), G1, z0), (s * XE, G1, z0), (s * XE, G1, z1), (s * (XE - 0.05), G1, z1)], mar(0.8), (0, -1, 0))
        for i in range(1, NC):                                                    # the cover tiles, and the antefixes
            zc = -ZR + cw * i
            m = 3
            for q in range(m):
                x0, x1 = XE - (XE - 0.1) * q / m, XE - (XE - 0.1) * (q + 1) / m
                for sz in (-1, 1):
                    P = [(s * x0, yr(x0) + 0.02, zc + sz * 0.085), (s * x1, yr(x1) + 0.02, zc + sz * 0.085), (s * x1, yr(x1) + 0.10, zc), (s * x0, yr(x0) + 0.10, zc)]
                    v0, v1 = (XE - x0) / (XE / NR * 4), (XE - x1) / (XE / NR * 4)
                    u0, u1 = (zc + sz * 0.085) / (cw * 4), zc / (cw * 4)
                    UV = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
                    kq(S, P, UV, tint)
            ya = G1 + 0.02
            A = [(-0.105, 0.0), (0.105, 0.0), (0.125, 0.16), (0.07, 0.27), (0.0, 0.32), (-0.07, 0.27), (-0.125, 0.16)]
            P = [(s * (XE + 0.012), ya + py, zc + pz) for (pz, py) in A]
            if s > 0: P.reverse()
            S.add(P, [tuple(range(len(P)))], tint=mar(1.05), mat='cloth', auto=False)
            D4 = [(0.0, 0.07), (0.045, 0.16), (0.0, 0.25), (-0.045, 0.16)]
            P = [(s * (XE + 0.016), ya + py, zc + pz) for (pz, py) in D4]
            if s > 0: P.reverse()
            S.add(P, [(0, 1, 2, 3)], tint=lin(RED, 0.9), mat='cloth', auto=False)
    for i in range(10):                                                           # the ridge
        z0, z1 = -ZR + 2 * ZR * i / 10, -ZR + 2 * ZR * (i + 1) / 10
        for s in (-1, 1):
            P = [(s * 0.14, yr(0.14) + 0.01, z0), (s * 0.14, yr(0.14) + 0.01, z1), (0, yr(0) + 0.13, z1), (0, yr(0) + 0.13, z0)]
            UV = [(z0 / (cw * 4), 0.0), (z1 / (cw * 4), 0.0), (z1 / (cw * 4), 0.05), (z0 / (cw * 4), 0.05)]
            kq(S, P, UV, tint)


def temple():
    S, T_ = Soup(), Soup(); T_.plain = S
    crepidoma(S); pavement(S); columns(S, T_); cella(S, T_); pteron(S)
    for k in range(4): entablature(S, k)
    for k in (0, 2): pediment(S, T_, k)
    roof(S)
    return S, T_


def build(): return [('temple', finish('temple', *temple(), ao=(1.5, 0.6)))]
