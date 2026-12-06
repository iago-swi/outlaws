# What grows and lives in chapters IV to IX besides what nature.py has: the sheep of Jarnvik, the yaks of Tibet, the pigs
# and the old dog of Ithaca; cypress, poplar, birch, palm, and the big-leaved undergrowth of the lake of Mexico.
# Same rules as nature.py: each stands on the origin as the game's own shape does, an animal faces +z; colours the game
# chooses are left white and named in the material.
import math, random
from mathutils import Vector, noise
from lib import Soup
from town import lin
from arms import tube, ball, cr, blade, fin
from nature import ico, legs

TAU = math.tau
W1 = (1.0, 1.0, 1.0)


def sheep():
    """A sheep: a fleece in lumps down to the knees, wool on the brow, a dark face and legs. All in the colour the game gives it."""
    S = Soup(); dk = (0.2, 0.18, 0.16)
    P0, F = ico(2)
    for c, r, off in (((0, 0.55, 0.0), (0.29, 0.25, 0.4), 0.0), ((0, 0.6, 0.27), (0.24, 0.23, 0.2), 3.0), ((0, 0.6, -0.26), (0.26, 0.24, 0.22), 7.0), ((0, 0.8, 0.5), (0.085, 0.06, 0.08), 11.0)):
        V, tint = [], {}
        for p in P0:
            k = 1 + 0.2 * noise.noise(p * 4.2 + Vector((off, off * 0.7, 0)))
            q = (c[0] + p.x * r[0] * k, c[1] + p.y * r[1] * k, c[2] + p.z * r[2] * k); V.append(q)
            t = 0.74 + 0.26 * max(0.0, p.y * 0.6 + 0.4) + 0.16 * noise.noise(p * 7 + Vector((off, 0, 0))); tint[q] = (t, t, t)
        S.add(V, F, tint=lambda p: tint[p], mat='flat')
    tube(S, [(0, 0.68, 0.38), (0, 0.74, 0.5), (0, 0.71, 0.6), (0, 0.66, 0.67), (0, 0.64, 0.69)], [(0.08, 0.09), (0.08, 0.095), (0.066, 0.075), (0.045, 0.045), (0.025, 0.025)], segs=8, up=(0, 1, 0), col=dk)
    for sx in (-1, 1):
        tube(S, [(sx * 0.065, 0.77, 0.47), (sx * 0.14, 0.76, 0.45), (sx * 0.19, 0.72, 0.45)], [(0.014, 0.026), (0.014, 0.036), (0.003, 0.008)], segs=5, up=(0, 1, 0), col=dk)
        ball(S, (sx * 0.062, 0.73, 0.6), 0.012, (0.02, 0.02, 0.02), 'flat', segs=5, rings=4)
        for z0 in (0.24, -0.25):
            tube(S, [(sx * 0.12, 0.42, z0), (sx * 0.12, 0.22, z0 + 0.01), (sx * 0.12, 0.04, z0), (sx * 0.12, 0.0, z0 + 0.012)], [0.055, 0.036, 0.03, 0.036], segs=6, up=(0, 0, 1), col=dk)
    tube(S, [(0, 0.62, -0.44), (0, 0.5, -0.5)], [0.05, 0.022], segs=5, up=(1, 0, 0), col=W1)
    return S


def yak():
    """A yak: a great body under long hair that hangs almost to the ground, a hump, a low head, wide horns."""
    S = Soup(); C = 'flat@coat'
    tube(S, [(0, 1.1, -0.9), (0, 1.12, -0.7), (0, 1.08, -0.3), (0, 1.1, 0.1), (0, 1.2, 0.5), (0, 1.18, 0.82), (0, 1.1, 0.98)],
         [(0.22, 0.26), (0.42, 0.42), (0.5, 0.48), (0.52, 0.52), (0.5, 0.56), (0.4, 0.46), (0.24, 0.3)], segs=14, mat=C, col=W1)
    ball(S, (0, 1.5, 0.45), (0.36, 0.34, 0.46), W1, C, segs=10, rings=7)                                # the hump
    n = 16                                                                                             # the skirt of hair: a curtain round the body, ragged at its hem
    V, tint, F = [], {}, []
    for j, (y, k) in enumerate(((1.0, 1.0), (0.6, 1.08), (0.28, 1.02))):
        for i in range(n):
            a = TAU * i / n; jag = 0.07 * (1 if i % 2 else -1) if j == 2 else 0.0
            p = (math.cos(a) * 0.5 * k, y + jag, math.sin(a) * 0.86 * k); V.append(p)
            t = (1.0, 0.86, 0.6)[j]; tint[p] = (t, t, t)
    for j in range(2):
        for i in range(n):
            a = j * n + i; b = j * n + (i + 1) % n
            F.append((a, b, b + n, a + n))
    S.add(V, F, tint=lambda p: tint[p], mat=C)
    tube(S, [(0, 1.16, 0.9), (0, 1.05, 1.12), (0, 0.9, 1.34), (0, 0.8, 1.46), (0, 0.76, 1.5)], [(0.22, 0.24), (0.2, 0.21), (0.15, 0.14), (0.12, 0.1), (0.07, 0.06)], segs=10, up=(0, 1, 1), mat=C, col=W1)
    ball(S, (0, 0.77, 1.49), (0.11, 0.075, 0.06), lin(0x4a3c30), 'flat', segs=8, rings=5)
    bone = lin(0xd8d0c0)
    for sx in (-1, 1):
        tube(S, cr([(sx * 0.16, 1.2, 1.08), (sx * 0.36, 1.22, 1.1), (sx * 0.52, 1.36, 1.14), (sx * 0.5, 1.56, 1.18)], 2), [0.05, 0.047, 0.042, 0.035, 0.026, 0.015, 0.004], segs=6, up=(0, 0, 1), mat='flat', col=bone)
        ball(S, (sx * 0.15, 1.02, 1.3), 0.024, lin(0x0a0808), 'flat', segs=6, rings=4)
        tube(S, [(sx * 0.2, 1.1, 1.02), (sx * 0.3, 1.08, 1.0), (sx * 0.38, 1.04, 0.99)], [(0.02, 0.045), (0.02, 0.06), (0.004, 0.01)], segs=6, up=(0, 1, 0), mat=C, col=W1)
    legs(S, [[(0.28, 0.6, 0.55, 0.11), (0.28, 0.3, 0.56, 0.09), (0.28, 0.1, 0.56, 0.085)], [(0.28, 0.6, -0.55, 0.11), (0.28, 0.3, -0.56, 0.09), (0.28, 0.1, -0.55, 0.085)]], 0.1, C, dark=0.75, hc=lin(0x1a1410))
    tube(S, cr([(0, 1.2, -0.9), (0, 1.0, -1.02), (0, 0.6, -1.04), (0, 0.42, -1.0)], 2), [0.06, 0.09, 0.11, 0.12, 0.11, 0.08, 0.03], segs=7, up=(1, 0, 0), mat=C, col=W1)
    return S


def pig(with_legs=True):
    """A pig, all in the colour the game gives it but for its snout."""
    S = Soup()
    tube(S, [(0, 0.42, -0.34), (0, 0.43, -0.24), (0, 0.42, 0.0), (0, 0.42, 0.26), (0, 0.42, 0.5), (0, 0.4, 0.64), (0, 0.38, 0.72)],
         [(0.1, 0.12), (0.22, 0.22), (0.25, 0.25), (0.24, 0.24), (0.18, 0.19), (0.13, 0.13), (0.085, 0.075)], segs=12, col=W1)
    tube(S, [(0, 0.38, 0.72), (0, 0.38, 0.79)], [(0.08, 0.07), (0.075, 0.065)], segs=10, col=(0.86, 0.72, 0.66))
    for sx in (-1, 1):
        tube(S, [(sx * 0.09, 0.56, 0.46), (sx * 0.13, 0.63, 0.5), (sx * 0.15, 0.6, 0.57)], [(0.02, 0.045), (0.016, 0.05), (0.003, 0.008)], segs=5, up=(0, 0, 1), col=(0.9, 0.82, 0.8))
        ball(S, (sx * 0.085, 0.5, 0.62), 0.014, (0.03, 0.03, 0.03), 'flat', segs=5, rings=4)
        for z0 in ((0.25, -0.25) if with_legs else ()):                # (blender/beasts.py makes the legs of the pig that fights apart from its body)
            tube(S, [(sx * 0.12, 0.26, z0), (sx * 0.12, 0.1, z0), (sx * 0.12, 0.0, z0 + 0.01)], [0.06, 0.042, 0.04], segs=6, up=(0, 0, 1), col=(0.9, 0.84, 0.82))
    tube(S, cr([(0, 0.5, -0.36), (0.02, 0.56, -0.4), (0, 0.6, -0.38), (-0.02, 0.56, -0.37)], 2), 0.012, segs=4, up=(1, 0, 0), col=W1)
    return S


def dog_lying():
    """The old dog of Ithaca, lying with its head on its paws; it looks along +z. Grey, as the game has it."""
    S = Soup(); G, L, D = lin(0x8a8780), lin(0xb4b0a8), lin(0x6a6862)
    tube(S, [(0, 0.15, -0.4), (0, 0.17, -0.25), (0, 0.17, 0.0), (0, 0.16, 0.22), (0.02, 0.14, 0.38)], [(0.12, 0.1), (0.19, 0.15), (0.2, 0.155), (0.18, 0.145), (0.11, 0.1)], segs=10, col=G)
    tube(S, [(0.03, 0.13, 0.38), (0.03, 0.125, 0.5), (0.03, 0.1, 0.62), (0.03, 0.085, 0.72)], [(0.1, 0.09), (0.115, 0.1), (0.07, 0.06), (0.04, 0.035)], segs=9, col=lambda i, k, p: L if i >= 2 else G)
    ball(S, (0.03, 0.09, 0.735), 0.02, lin(0x1a1a1a), 'flat', segs=6, rings=4)
    for sx in (-1, 1):
        tube(S, [(0.03 + sx * 0.09, 0.2, 0.44), (0.03 + sx * 0.13, 0.12, 0.46), (0.03 + sx * 0.14, 0.05, 0.48)], [(0.015, 0.035), (0.015, 0.045), (0.004, 0.012)], segs=5, up=(0, 0, 1), col=D)      # ears
        ball(S, (0.03 + sx * 0.05, 0.16, 0.58), 0.012, lin(0x0a0808), 'flat', segs=5, rings=4)
        tube(S, [(sx * 0.115 + 0.015, 0.05, 0.3), (sx * 0.115 + 0.015, 0.045, 0.6)], [0.045, 0.036], segs=6, col=L)                                   # forelegs, stretched out
        tube(S, [(sx * 0.19, 0.08, -0.34), (sx * 0.2, 0.07, -0.14)], [0.06, 0.05], segs=6, col=G)                                                     # hind legs, folded
    tube(S, cr([(0.02, 0.1, -0.42), (0.1, 0.05, -0.56), (0.22, 0.04, -0.62)], 3), [0.035, 0.032, 0.03, 0.027, 0.024, 0.02, 0.012], segs=5, up=(0, 1, 0), col=G)
    return S


# ---- trees -----------------------------------------------------------------------------------------------------------
def column(height, rmax, trunk, c1, c2, seed, fat=0.42):
    """A tall narrow tree (cypress, poplar): a short trunk and a flame of foliage, fluted, of two greens."""
    S = Soup(); r = random.Random(seed)
    tube(S, [(0, -0.2, 0), (0, trunk + 0.4, 0)], [rmax * 0.2, rmax * 0.14], segs=6, up=(0, 0, 1), col=lin(0x4a3a2c), caps=(False, False))
    n, rows = 9, 9
    V, tint, F = [], {}, []
    for j in range(rows + 1):
        f = j / rows; y = trunk + (height - trunk) * f
        rad = rmax * math.sin(math.pi * min(1.0, f / fat) / 2) if f < fat else rmax * (1 - ((f - fat) / (1 - fat)) ** 1.6)
        for i in range(n):
            a = TAU * (i + 0.5 * (j % 2)) / n
            rr = max(0.02, rad) * (1.0 if (i + j) % 2 else 0.8) * (0.9 + 0.2 * r.random())
            p = (math.cos(a) * rr, y + 0.25 * (r.random() - 0.5), math.sin(a) * rr); V.append(p)
            tint[p] = tuple(v * (1.15 if (i + j) % 2 else 0.7) for v in (c1 if j % 2 else c2))
    for j in range(rows):
        for i in range(n):
            a = j * n + i; b = j * n + (i + 1) % n
            F.append((a, b, b + n)); F.append((a, b + n, a + n))
    top = (0.0, height + 0.25, 0.0); V.append(top); tint[top] = c1
    for i in range(n): F.append((rows * n + i, rows * n + (i + 1) % n, len(V) - 1))
    S.add(V, F, tint=lambda p: tint[p], mat='flat')
    return S


def birch():
    """A birch in winter, 8.8 m: a white trunk with its dark scars, bare branches."""
    S = Soup(); r = random.Random(9); wh = lin(0xe6e4de)
    tube(S, [(0, -0.2, 0), (0, 2.5, 0.03), (0, 5.0, 0), (0, 7.5, 0.05), (0, 8.8, 0.08)], [0.14, 0.11, 0.075, 0.035, 0.008], segs=6, up=(0, 0, 1),
         col=lambda i, k, p: tuple(v * (0.25 if (int(p[1] * 3.1 + k * 1.7) % 5 == 0) else 1.0) for v in wh), caps=(False, False))
    for i in range(9):
        a = i * 2.2; y = 3.2 + i * 0.52; L = 2.3 - i * 0.14; cx, cz = math.cos(a), math.sin(a)
        tube(S, [(cx * 0.05, y, cz * 0.05), (cx * L * 0.5, y + L * 0.38, cz * L * 0.5), (cx * L * 0.8, y + L * 0.72, cz * L * 0.8)], [0.04, 0.022, 0.006], segs=4, up=(-cz, 0.2, cx), col=lin(0x3a3432), caps=(False, False))
        for k in (0.45, 0.7):
            b = a + 0.7
            tube(S, [(cx * L * k, y + L * k * 0.8, cz * L * k), (cx * L * k + math.cos(b) * 0.5, y + L * k * 0.8 + 0.5, cz * L * k + math.sin(b) * 0.5)], [0.012, 0.003], segs=3, up=(0, 0.3, 1), col=lin(0x3a3432), caps=(False, False))
    return S


def palm():
    """A palm of the lake shore, 6 m: a ringed trunk that leans, nine fronds that arch and hang."""
    S = Soup(); r = random.Random(2)
    tube(S, cr([(0, -0.2, 0), (0.1, 1.6, 0), (0.3, 3.4, 0), (0.6, 5.7, 0)], 2), [0.2 - 0.014 * i for i in range(7)], segs=5, up=(0, 0, 1),
         col=lambda i, k, p: tuple(v * (0.7 if i % 2 else 1.0) for v in lin(0x5a4a34)), caps=(False, False))
    g1, g2 = lin(0x4a9a4c), lin(0x3a8040)
    for i in range(9):
        a = TAU * i / 9 + 0.3; cx, cz = math.cos(a), math.sin(a); L = 2.6 + 0.5 * r.random(); up = 0.7 - (i % 3) * 0.25
        g = g1 if i % 2 else g2
        V, tint, F = [], {}, []
        for j, t in enumerate((0.0, 0.3, 0.65)):                    # a ridge and two edges that hang from it, to a point
            p = (0.6 + cx * L * t, 5.75 + up * L * t - 1.25 * L * t * t, cz * L * t)
            w = 0.46 * math.sin(math.pi * min(1.0, 0.15 + t * 0.85))
            for sg in (-1, 1):
                q = (p[0] - cz * w * sg, p[1] - 0.14 * (j > 0), p[2] + cx * w * sg); V.append(q); tint[q] = tuple(v * (0.75 + 0.2 * j) for v in g)
            V.append(p); tint[p] = tuple(v * 1.15 for v in g)
        tip = (0.6 + cx * L, 5.75 + up * L - 1.25 * L, cz * L); V.append(tip); tint[tip] = tuple(v * 1.2 for v in g)
        for j in range(2):
            a0, b0 = j * 3, (j + 1) * 3
            F += [(a0, a0 + 2, b0 + 2, b0), (a0 + 2, a0 + 1, b0 + 1, b0 + 2)]
        F += [(6, 8, 9), (8, 7, 9)]
        S.add(V, F, tint=lambda p: tint[p], mat='flat', auto=False)
        S.add(V, [tuple(reversed(f)) for f in F], tint=lambda p: tuple(c * 0.6 for c in tint[p]), mat='flat', auto=False)
    return S


def leafbush():
    """The undergrowth of the lake of Mexico: a clump of big leaves, each arching out."""
    S = Soup(); r = random.Random(6)
    greens = [lin(0x448e46), lin(0x56a650), lin(0x38783c)]
    for i in range(7):
        a = TAU * i / 7 + r.random() * 0.4; cx, cz = math.cos(a), math.sin(a); L = 1.1 + 0.5 * r.random()
        V, tint, F = [], {}, []
        for j, t in enumerate((0.0, 0.3, 0.65, 1.0)):
            d = L * t; y = 0.05 + 1.3 * t - 0.75 * t * t; w = 0.34 * math.sin(math.pi * min(1.0, 0.12 + t * 0.9))
            c = greens[i % 3]
            if j < 3:
                for sg in (-1, 1):
                    q = (cx * d - cz * w * sg, y * L * 0.8, cz * d + cx * w * sg); V.append(q); tint[q] = tuple(v * (0.6 + 0.4 * t) for v in c)
            else:
                q = (cx * d, y * L * 0.8, cz * d); V.append(q); tint[q] = tuple(v * 1.1 for v in c)
        F = [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 6)]
        S.add(V, F, tint=lambda p: tint[p], mat='flat', auto=False)
        S.add(V, [tuple(reversed(f)) for f in F], tint=lambda p: tuple(c * 0.6 for c in tint[p]), mat='flat', auto=False)
    return S


def build():
    out = []
    for name, S in (('sheep', sheep()), ('yak', yak()), ('pig', pig()), ('dog', dog_lying())):
        out.append((name, fin(name, S, angle=80.0, ao=(0.3, 0.6))))
    out.append(('cypress', fin('cypress', column(9.7, 0.95, 1.1, lin(0x2f4d30), lin(0x3a5a38), 3), angle=30.0, ao=(1.2, 0.55))))
    out.append(('poplar', fin('poplar', column(11.8, 1.1, 2.0, lin(0x35502e), lin(0x41603a), 7, fat=0.5), angle=30.0, ao=(1.2, 0.55))))
    out.append(('birch', fin('birch', birch(), angle=50.0, ao=(0.3, 0.3))))
    out.append(('palm', fin('palm', palm(), angle=40.0, ao=(0.8, 0.45))))
    out.append(('leafbush', fin('leafbush', leafbush(), angle=40.0, ao=(0.5, 0.45))))
    import nature3
    return out + nature3.build()                # hedgerow crowns, vines, the trees of the far shores
