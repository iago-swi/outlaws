# What grows and what lives in the three chapters: cactus, fir, broadleaf trees, bushes, rocks; horse, cow, ox, goat, hen.
# The game draws each of them many times over (src/props.js, instanced), or once as an animal of its own; each stands on
# the origin as the game's own shape does, in game coordinates (y up, an animal faces +z), and is about as large.
# Colours the game chooses are left white and named in the material ('flat@coat', 'flat@leaf0').
import bmesh, math, random
from mathutils import Vector, noise
from lib import Soup
from town import lin
from arms import tube, ball, cr, blade, fin

TAU = math.tau
W1 = (1.0, 1.0, 1.0)


def ico(sub):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    V_ = [Vector(v.co) for v in bm.verts]; F = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return V_, F


# ---- rocks -------------------------------------------------------------------------------------------------------------
def rock(seed, sub=3):
    """A boulder about one metre in radius, a quarter less in height: lumps, then flat breaks where pieces came away."""
    S = Soup(); r = random.Random(seed * 31 + sub)
    P, F = ico(sub)
    off = Vector((seed * 7.13, seed * 3.7, -seed * 5.1))
    P = [p * (1 + 0.24 * noise.noise(p * 1.25 + off)) for p in P]
    for c in range(6 + sub * 3):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1) * 0.75, r.gauss(0, 1))).normalized(); h = 0.6 + 0.32 * r.random()
        P = [p - d * (p.dot(d) - h) if p.dot(d) > h else p for p in P]
    P = [Vector((p.x, p.y * 0.75, p.z)) for p in P]
    tint = {}
    V_ = [tuple(p) for p in P]
    for p, v in zip(P, V_):
        k = 0.84 + 0.16 * noise.noise(p * 2.3 + off) + 0.05 * math.sin(p.y * 9 + seed)        # strata; darker where it meets the ground
        k *= 0.72 + 0.28 * min(1.0, (p.y + 0.75) / 0.5)
        tint[v] = (min(1.0, k), min(1.0, k), min(1.0, k * 0.98))
    S.add(V_, F, tint=lambda p: tint[p], mat='flat')
    return S


def bush(seed, spiky=0.5, n=9, rings=4):
    """A low bush about one metre in radius, standing a little into the ground: a dome of twigs, dark inside, pale at the tips."""
    S = Soup(); r = random.Random(seed)
    V_, tint, rows = [], {}, []
    for j in range(rings + 1):
        ph = (j / (rings + 0.6)) * math.pi / 2
        y0, rad = math.sin(ph) * 0.95, math.cos(ph)
        row = []
        for k in range(n):
            a = TAU * (k + 0.5 * (j % 2)) / n + r.random() * 0.2
            out = 1.0 - spiky * 0.5 + spiky * r.random() if j else 1.0
            p = (math.cos(a) * rad * out, (y0 * (0.8 + 0.4 * r.random()) if j else -0.3), math.sin(a) * rad * out)
            row.append(len(V_)); V_.append(p)
            q = 0.5 + 0.5 * out if j else 0.4
            tint[p] = (q, q, q)
        rows.append(row)
    top = (0.05, 1.0, 0.03); V_.append(top); tint[top] = (0.9, 0.9, 0.9)
    F = []
    for a, b in zip(rows, rows[1:]):
        for k in range(n):
            k2 = (k + 1) % n
            F.append((a[k], a[k2], b[k])); F.append((a[k2], b[k2], b[k]))
    for k in range(n): F.append((rows[-1][k], rows[-1][(k + 1) % n], len(V_) - 1))
    S.add(V_, F, tint=lambda p: tint[p], mat='flat')
    return S


# ---- trees -------------------------------------------------------------------------------------------------------------
def ribbed(S, path, rad, ribs, col, up=(0, 0, 1)):
    """A cactus limb: a tube whose section is fluted (`ribs` ridges), darker in the grooves."""
    segs = ribs * 2
    P = [Vector(p) for p in path]; N = len(P); upv = Vector(up)
    V_, tint, F = [], {}, []
    for i in range(N):
        t = (P[min(i + 1, N - 1)] - P[max(i - 1, 0)]).normalized()
        u = t.cross(upv).normalized(); v = u.cross(t).normalized()
        for k in range(segs):
            a = TAU * k / segs; rr = rad[i] * (1.0 if k % 2 == 0 else 0.84)
            p = tuple(P[i] + u * (math.cos(a) * rr) + v * (math.sin(a) * rr))
            V_.append(p); tint[p] = tuple(c * (1.08 if k % 2 == 0 else 0.72) for c in col)
    for i in range(N - 1):
        for k in range(segs):
            a = i * segs + k; b = i * segs + (k + 1) % segs
            F.append((a, b, b + segs, a + segs))
    F.append(tuple(reversed(range(segs)))); F.append(tuple((N - 1) * segs + k for k in range(segs)))
    S.add(V_, F, tint=lambda p: tint[p], mat='flat')


def cactus():
    """A saguaro as high as the game's (3.8 m): a fluted column and two arms that turn upward."""
    S = Soup(); G = lin(0x4f7a3c)
    ribbed(S, [(0, -0.2, 0), (0, 0.4, 0), (0, 1.6, 0), (0, 2.8, 0), (0, 3.4, 0), (0, 3.66, 0), (0, 3.79, 0), (0, 3.84, 0)], [0.27, 0.3, 0.315, 0.305, 0.29, 0.24, 0.14, 0.04], 10, G)
    for pts, r0 in (([(0.22, 1.72, 0), (0.6, 1.76, 0), (0.95, 1.92, 0), (1.06, 2.3, 0), (1.06, 2.9, 0), (1.06, 3.22, 0)], 0.2), ([(-0.22, 2.36, 0), (-0.5, 2.4, 0), (-0.78, 2.56, 0), (-0.86, 2.9, 0), (-0.86, 3.36, 0), (-0.86, 3.56, 0)], 0.175)):
        P = cr(pts, 2)
        rad = [r0 * (1.0 if i < len(P) - 3 else (0.9, 0.62, 0.2)[i - len(P) + 3]) for i in range(len(P))]
        ribbed(S, P, rad, 8, G)
    return S


def pine(tiers=8, n=8, seed=5):
    """A fir as high as the game's (9.6 m): a trunk, and tiers of boughs whose tips hang, dark underneath."""
    S = Soup(); r = random.Random(seed)
    tube(S, [(0, -0.3, 0), (0, 3.0, 0), (0, 9.0, 0)], [0.3, 0.2, 0.03], segs=5, up=(0, 0, 1), col=lin(0x4a3220), caps=(False, False))
    for t in range(tiers):
        f = t / (tiers - 1)
        y0 = 1.75 + f * 6.5; R = 2.35 * (1 - f * 0.85); h = 2.5 - f * 1.0
        rot = r.random() * TAU
        V_, tint = [], {}
        for k in range(n):
            a = rot + TAU * k / n; long = k % 2 == 0
            rr = R * (1.0 if long else 0.66) * (0.9 + 0.2 * r.random())
            p = (math.cos(a) * rr, y0 + (-0.26 * R / 2.35 - 0.1 if long else 0.16), math.sin(a) * rr)
            V_.append(p); q = 1.25 if long else 0.85; tint[p] = (q, q, q)
        apex = (0.0, y0 + h, 0.0); under = (0.0, y0 + h * 0.34, 0.0)
        V_ += [apex, under]; tint[apex] = (0.8, 0.8, 0.8); tint[under] = (0.3, 0.3, 0.3)
        F = [(k, (k + 1) % n, n) for k in range(n)] + [((k + 1) % n, k, n + 1) for k in range(n)]
        S.add(V_, F, tint=lambda p: tint[p], mat='flat@light' if t % 2 else 'flat@dark')       # the game names the two greens (white with snow in Jarnvik)
    return S


def blob(seed, sub=3, clumps=15):
    """A broadleaf tree for a height of 5 and a spread of 3 (the game stretches it): a bent trunk, three limbs, and its
    foliage in clumps, each of one of three colours the game names."""
    S = Soup(); r = random.Random(seed)
    bark = lambda i, k, p: tuple(0.75 + 0.25 * abs(math.sin(p[1] * 7 + k * 1.9)) for _ in range(3))
    tube(S, cr([(0.0, -0.15, 0.0), (0.06, 1.2, 0.02), (0.16, 2.3, 0.0), (0.26, 3.0, 0.05)], 3), [0.5, 0.4, 0.36, 0.33, 0.3, 0.28, 0.26, 0.24, 0.22, 0.2], segs=8, up=(0, 0, 1), col=bark, mat='flat@trunk')
    for pts in ([(0.2, 2.5, 0.0), (0.75, 3.4, 0.15), (1.3, 4.1, 0.3)], [(0.12, 2.6, 0.0), (-0.5, 3.5, -0.25), (-1.05, 4.2, -0.5)], [(0.2, 2.7, 0.05), (0.15, 3.6, -0.6), (0.0, 4.4, -1.1)], [(0.24, 2.9, 0.05), (0.3, 4.0, 0.5), (0.2, 4.9, 0.7)]):
        tube(S, cr(pts, 2), [0.19, 0.16, 0.13, 0.1, 0.07], segs=6, up=(0, 0, 1), col=bark, mat='flat@trunk', caps=(False, False))
    P0, F = ico(sub)
    for i in range(clumps):
        a = r.random() * TAU; rad = math.sqrt(r.random()) * 2.9; y = 3.7 + r.random() * 2.3; s = 0.62 + r.random() * 0.7
        c = Vector((math.cos(a) * rad, y, math.sin(a) * rad)); off = Vector((i * 3.1, seed, i * 1.7))
        V_, tint = [], {}
        for p in P0:
            k = 1 + 0.34 * noise.noise(p * 2.4 + off)
            q = tuple(c + Vector((p.x * s * k, p.y * s * 0.74 * k, p.z * s * k)))
            V_.append(q); t = 0.62 + 0.38 * max(0.0, p.y * 0.7 + 0.3) + 0.12 * noise.noise(p * 4 + off)
            tint[q] = (t, t, t)
        S.add(V_, F, tint=lambda p: tint[p], mat='flat@leaf%d' % (i % 3))
    return S


# ---- animals -----------------------------------------------------------------------------------------------------------
def legs(S, pairs, hoof, mat, dark=0.5, segs=8, hc=None):
    """Legs from lists of (x, y, z, radius or (across, fore-and-aft)), mirrored; each ends in a hoof."""
    for pts in pairs:
        for sx in (-1, 1):
            path = [(sx * p[0], p[1], p[2]) for p in pts]
            tube(S, path, [p[3] for p in pts], segs=segs, up=(0, 0, 1), mat=mat, col=lambda i, k, p: tuple(dark + (1 - dark) * min(1.0, max(0.0, (p[1] - 0.15) / 0.6)) for _ in range(3)), caps=(False, True))
            x, y, z = path[-1]
            tube(S, [(x, y + 0.01, z), (x, 0.0, z + hoof * 0.25)], [hoof * 0.82, hoof], segs=segs, up=(0, 0, 1), mat='flat', col=hc or lin(0x1a120c))


def horse():
    """A horse standing square, 1.7 m at the back: coat and mane are the game's colours."""
    S = Soup(); C, Mn = 'flat@coat', 'flat@mane'
    tube(S, [(0, 1.45, -0.84), (0, 1.43, -0.68), (0, 1.37, -0.36), (0, 1.32, 0.0), (0, 1.34, 0.32), (0, 1.4, 0.57), (0, 1.46, 0.76)],
         [(0.15, 0.19), (0.29, 0.31), (0.335, 0.36), (0.35, 0.385), (0.33, 0.375), (0.285, 0.355), (0.19, 0.27)], segs=14, mat=C, col=W1)
    for sx in (-1, 1):
        ball(S, (sx * 0.15, 1.3, -0.5), (0.19, 0.31, 0.27), W1, C, segs=9, rings=6)                     # the quarters, the shoulders
        ball(S, (sx * 0.14, 1.3, 0.52), (0.16, 0.28, 0.2), W1, C, segs=9, rings=6)
    neck = cr([(0, 1.48, 0.5), (0, 1.76, 0.77), (0, 2.02, 0.95), (0, 2.2, 1.07)], 3)
    tube(S, neck, [(0.2 - 0.095 * i / 9, 0.3 - 0.15 * i / 9) for i in range(10)], segs=10, up=(0, 0, -1), mat=C, col=W1)
    tube(S, [(0, 2.24, 1.02), (0, 2.14, 1.16), (0, 1.98, 1.32), (0, 1.82, 1.46), (0, 1.75, 1.52), (0, 1.72, 1.545)], [(0.105, 0.13), (0.118, 0.155), (0.088, 0.115), (0.072, 0.085), (0.066, 0.07), (0.04, 0.04)],
         segs=10, up=(0, 1, 1), mat=C, col=lambda i, k, p: (0.5, 0.5, 0.5) if i >= 4 else W1)
    for sx in (-1, 1):
        tube(S, [(sx * 0.07, 2.27, 1.02), (sx * 0.085, 2.36, 1.0), (sx * 0.09, 2.45, 0.99)], [(0.036, 0.02), (0.03, 0.016), (0.004, 0.004)], segs=6, up=(0, 0, 1), mat=C, col=W1)
        ball(S, (sx * 0.105, 2.12, 1.2), 0.024, lin(0x0a0808), 'flat', segs=6, rings=4)
        ball(S, (sx * 0.04, 1.77, 1.53), (0.014, 0.014, 0.02), lin(0x0a0808), 'flat', segs=6, rings=4)
    legs(S, [[(0.19, 1.2, 0.5, 0.125), (0.19, 0.95, 0.52, 0.092), (0.19, 0.62, 0.55, 0.062), (0.19, 0.27, 0.53, 0.044), (0.19, 0.12, 0.555, 0.053)],
             [(0.2, 1.3, -0.5, (0.12, 0.2)), (0.2, 1.0, -0.57, (0.095, 0.15)), (0.2, 0.68, -0.73, (0.058, 0.07)), (0.2, 0.28, -0.64, 0.044), (0.2, 0.12, -0.6, 0.053)]], 0.072, C, dark=0.42)
    tube(S, [(0, 1.6, 0.4), (0, 1.94, 0.66), (0, 2.18, 0.86), (0, 2.33, 1.01), (0, 2.34, 1.1), (0, 2.26, 1.18)], [(0.03, 0.06), (0.034, 0.075), (0.034, 0.075), (0.03, 0.06), (0.028, 0.04), (0.02, 0.03)], segs=6, up=(0, 0, -1), mat=Mn, col=W1)
    tube(S, cr([(0, 1.5, -0.8), (0, 1.47, -0.98), (0, 1.12, -1.09), (0, 0.7, -1.06), (0, 0.48, -1.0)], 2), [0.05, 0.062, 0.075, 0.085, 0.088, 0.085, 0.07, 0.045, 0.012], segs=7, up=(1, 0, 0), mat=Mn, col=W1)
    return S


def cattle(ox=False):
    """A cow of the Alps (coat and patches are the game's colours, a bell at her neck), or the ox of Kagemori."""
    S = Soup(); C = 'flat@coat'
    V0 = len(S.f)
    tube(S, [(0, 1.2, -0.88), (0, 1.2, -0.72), (0, 1.15, -0.36), (0, 1.1, 0.0), (0, 1.12, 0.35), (0, 1.18, 0.62), (0, 1.22, 0.82)],
         [(0.19, 0.23), (0.36, 0.36), (0.42, 0.43), (0.44, 0.46), (0.42, 0.44), (0.36, 0.4), (0.23, 0.3)], segs=14, mat=C, col=W1)
    if not ox:                                               # patches of the second colour over the back and the flanks
        names = []
        for i in range(6):
            for k in range(14):
                names.append('flat@patch' if math.sin(i * 1.9 + k * 0.85) + math.sin(i * 0.7 - k * 1.25 + 2.0) > 0.45 else C)
        base = V0
        for j, m in enumerate(names): S.mat[base + j] = m
    for sx in (-1, 1):
        ball(S, (sx * 0.2, 1.12, -0.56), (0.2, 0.32, 0.26), W1, C, segs=9, rings=6)
        ball(S, (sx * 0.19, 1.1, 0.56), (0.18, 0.3, 0.22), W1, C, segs=9, rings=6)
    tube(S, [(0, 1.24, 0.7), (0, 1.27, 0.88), (0, 1.3, 1.04)], [(0.25, 0.31), (0.2, 0.25), (0.16, 0.19)], segs=10, up=(0, 1, 0), mat=C, col=W1)
    nose = lin(0x4a3a34) if ox else lin(0xe8c8b8)
    tube(S, [(0, 1.32, 0.98), (0, 1.25, 1.16), (0, 1.1, 1.36), (0, 1.02, 1.45), (0, 0.99, 1.48)], [(0.155, 0.165), (0.15, 0.155), (0.11, 0.105), (0.1, 0.08), (0.06, 0.05)], segs=10, up=(0, 1, 1), mat=C, col=W1)
    ball(S, (0, 1.0, 1.455), (0.085, 0.06, 0.05), nose, 'flat', segs=8, rings=5)
    bone = lin(0xe8dcc0)
    for sx in (-1, 1):
        if ox: tube(S, cr([(sx * 0.12, 1.4, 1.0), (sx * 0.3, 1.44, 1.02), (sx * 0.42, 1.58, 1.08), (sx * 0.4, 1.74, 1.14)], 2), [0.045, 0.042, 0.038, 0.032, 0.024, 0.014, 0.004], segs=6, up=(0, 0, 1), mat='flat', col=bone)
        else: tube(S, cr([(sx * 0.12, 1.4, 1.0), (sx * 0.24, 1.44, 1.03), (sx * 0.29, 1.56, 1.08)], 2), [0.036, 0.032, 0.026, 0.016, 0.004], segs=6, up=(0, 0, 1), mat='flat', col=bone)
        tube(S, [(sx * 0.15, 1.3, 0.97), (sx * 0.24, 1.29, 0.95), (sx * 0.33, 1.26, 0.94)], [(0.02, 0.04), (0.02, 0.055), (0.004, 0.01)], segs=6, up=(0, 1, 0), mat=C, col=W1)       # ears
        ball(S, (sx * 0.135, 1.27, 1.18), 0.024, lin(0x0a0808), 'flat', segs=6, rings=4)
    legs(S, [[(0.24, 0.98, 0.58, 0.125), (0.24, 0.56, 0.6, 0.075), (0.24, 0.22, 0.59, 0.055), (0.24, 0.1, 0.6, 0.062)],
             [(0.25, 1.02, -0.58, (0.12, 0.19)), (0.25, 0.62, -0.69, (0.07, 0.085)), (0.25, 0.22, -0.63, 0.055), (0.25, 0.1, -0.61, 0.062)]], 0.078, C, dark=0.8, hc=lin(0x2a2018))
    tube(S, cr([(0, 1.3, -0.88), (0, 1.2, -0.98), (0, 0.8, -1.0), (0, 0.5, -0.98)], 2), [0.035, 0.03, 0.026, 0.024, 0.024, 0.03, 0.05], segs=6, up=(1, 0, 0), mat=C, col=W1)
    if not ox:
        ball(S, (0, 0.7, -0.4), (0.15, 0.13, 0.19), lin(0xf0b8b8), 'flat', segs=9, rings=6)                 # udder, collar, bell
        n = 12
        tube(S, [(math.cos(TAU * i / n) * 0.215, 1.265 + math.sin(TAU * i / n) * 0.265, 0.86) for i in range(n + 1)], (0.03, 0.012), segs=4, up=(0, 0, 1), mat='flat', col=lin(0x5a3a22), caps=(False, False))
        tube(S, [(0, 0.99, 0.87), (0, 0.9, 0.87), (0, 0.8, 0.87)], [(0.05, 0.035), (0.075, 0.05), (0.085, 0.06)], segs=8, up=(0, 0, 1), mat='flat', col=lin(0xd9b23a))
    return S


def goat():
    """A goat, all in the colour the game gives it."""
    S = Soup(); w = W1
    tube(S, [(0, 0.6, -0.34), (0, 0.6, -0.25), (0, 0.56, 0.0), (0, 0.57, 0.2), (0, 0.62, 0.32)], [(0.07, 0.09), (0.15, 0.16), (0.165, 0.18), (0.15, 0.17), (0.08, 0.11)], segs=10, col=w)
    tube(S, [(0, 0.62, 0.26), (0, 0.76, 0.4), (0, 0.87, 0.47)], [(0.075, 0.1), (0.06, 0.075), (0.055, 0.065)], segs=8, up=(0, 0, -1), col=w)
    tube(S, [(0, 0.92, 0.44), (0, 0.88, 0.54), (0, 0.82, 0.64), (0, 0.8, 0.67)], [(0.06, 0.07), (0.058, 0.066), (0.04, 0.04), (0.02, 0.02)], segs=8, up=(0, 1, 1), col=w)
    for sx in (-1, 1):
        tube(S, cr([(sx * 0.03, 0.97, 0.44), (sx * 0.05, 1.1, 0.4), (sx * 0.07, 1.16, 0.3), (sx * 0.08, 1.14, 0.2)], 2), [0.024, 0.022, 0.02, 0.016, 0.012, 0.007, 0.002], segs=5, up=(1, 0, 0), col=(0.55, 0.52, 0.47))
        tube(S, [(sx * 0.05, 0.93, 0.44), (sx * 0.12, 0.92, 0.42), (sx * 0.16, 0.89, 0.42)], [(0.012, 0.022), (0.012, 0.03), (0.003, 0.006)], segs=5, up=(0, 1, 0), col=w)
        ball(S, (sx * 0.052, 0.9, 0.55), 0.011, (0.03, 0.03, 0.03), segs=5, rings=4)
    tube(S, [(0, 0.8, 0.6), (0, 0.72, 0.6), (0, 0.66, 0.61)], [0.02, 0.016, 0.003], segs=5, up=(0, 0, 1), col=(0.85, 0.85, 0.85))          # the beard
    legs(S, [[(0.09, 0.5, 0.24, 0.05), (0.09, 0.28, 0.25, 0.028), (0.09, 0.06, 0.25, 0.026)], [(0.09, 0.52, -0.24, (0.05, 0.075)), (0.09, 0.3, -0.29, 0.03), (0.09, 0.06, -0.27, 0.026)]], 0.032, 'flat', dark=0.7, segs=6, hc=(0.2, 0.19, 0.18))
    tube(S, [(0, 0.66, -0.33), (0, 0.74, -0.4)], [0.03, 0.008], segs=5, up=(1, 0, 0), col=w)
    return S


def hen():
    """A hen, all in the colour the game gives her but for comb, beak and legs."""
    S = Soup(); w = W1; red, yel = lin(0xb01c1c), lin(0xd8a030)
    tube(S, [(0, 0.24, -0.2), (0, 0.21, -0.12), (0, 0.19, 0.0), (0, 0.22, 0.1), (0, 0.29, 0.155)], [(0.02, 0.04), (0.085, 0.095), (0.105, 0.115), (0.08, 0.09), (0.045, 0.05)], segs=10, col=w)
    ball(S, (0, 0.36, 0.165), (0.048, 0.055, 0.055), w, segs=8, rings=6)
    for sx in (-1, 1):
        ball(S, (sx * 0.09, 0.21, -0.02), (0.03, 0.07, 0.11), (0.86, 0.86, 0.86), segs=8, rings=5)                      # wings
        ball(S, (sx * 0.035, 0.375, 0.2), 0.008, (0.02, 0.02, 0.02), segs=5, rings=4)
        tube(S, [(sx * 0.04, 0.12, 0.0), (sx * 0.04, 0.012, 0.01)], 0.009, segs=5, up=(0, 0, 1), col=yel)
        for a in (-0.5, 0.0, 0.5): tube(S, [(sx * 0.04, 0.01, 0.01), (sx * 0.04 + math.sin(a) * 0.05, 0.004, 0.01 + math.cos(a) * 0.05)], [0.007, 0.003], segs=4, up=(0, 1, 0), col=yel)
    for i, (y, z, s) in enumerate(((0.44, -0.3, 1.0), (0.4, -0.33, 0.85), (0.34, -0.33, 0.7))):                       # tail feathers
        blade(S, [(-0.13, 0.22), (z, y), (z + 0.07 * s, y + 0.03), (-0.1, 0.3)], lambda a, b, x: (x + (i - 1) * 0.022, b, a), 0.018, 0.012, (0.9, 0.9, 0.9), (0.7, 0.7, 0.7), mat='flat')
    blade(S, [(0.13, 0.4), (0.14, 0.445), (0.17, 0.425), (0.19, 0.45), (0.21, 0.42), (0.215, 0.39)], lambda a, b, x: (x, b, a), 0.014, 0.008, red, red, mat='flat')      # comb
    ball(S, (0, 0.325, 0.215), (0.012, 0.022, 0.012), red, segs=5, rings=4)
    tube(S, [(0, 0.36, 0.205), (0, 0.352, 0.25)], [0.016, 0.002], segs=5, up=(0, 1, 0), col=yel)
    return S


def build():
    out = []
    org = dict(angle=80.0)
    for i in range(6): out.append(('rock%d' % i, fin('rock%d' % i, rock(i + 1), angle=24.0, ao=(0.9, 0.55))))
    for i in range(3): out.append(('pebble%d' % i, fin('pebble%d' % i, rock(i + 11, 2), angle=24.0, ao=(0.9, 0.5))))
    out.append(('sage', fin('sage', bush(3, 0.75), angle=30.0, ao=(0.7, 0.5))))
    out.append(('bush', fin('bush', bush(8, 0.35, 10, 5), angle=30.0, ao=(0.7, 0.5))))
    out.append(('cactus', fin('cactus', cactus(), angle=60.0, ao=(0.5, 0.6))))
    out.append(('pine', fin('pine', pine(), angle=20.0, ao=(1.6, 0.6))))
    out.append(('blob0', fin('blob0', blob(3), angle=70.0, ao=(1.6, 0.75))))
    out.append(('blob1', fin('blob1', blob(8), angle=70.0, ao=(1.6, 0.75))))
    out.append(('blob.far', fin('blob.far', blob(5, 2, 11), angle=70.0, ao=(1.6, 0.7))))
    for name, S in (('horse', horse()), ('cow', cattle()), ('ox', cattle(True)), ('goat', goat()), ('hen', hen())):
        out.append((name, fin(name, S, ao=(0.3 if name != 'hen' else 0.08, 0.6), **org)))
    import nature2
    return out + nature2.build()                 # chapters IV to IX
