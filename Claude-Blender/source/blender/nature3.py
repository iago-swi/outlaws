# The last plants the later chapters still drew as plain balls: the crowns of the hedgerows of Normandy, the vines of
# Ithaca, and the trees of the far shores of the lake of Mexico. Each takes the place of a ball of radius 1 about the
# origin (or, for the far tree, of the game's own little tree standing on the origin), is drawn many times over, and is
# left white where the game gives the colour.
import math, random
from mathutils import Vector, noise
from lib import Soup
from town import lin
from arms import tube, cr, fin
from nature import ico

TAU = math.tau


def lump(S, c, r, seed, sub=1, rough=0.28, lo=0.5, mat='flat', tint=(1.0, 1.0, 1.0)):
    """A ragged ball of leaves: an icosphere pushed in and out, darker underneath and in its hollows."""
    P0, F = ico(sub)
    V, col = [], {}
    for p in P0:
        k = 1 + rough * noise.noise(p * 2.3 + Vector((seed * 1.7, seed * 0.9, seed * 0.4)))
        q = (c[0] + p.x * r[0] * k, c[1] + p.y * r[1] * k, c[2] + p.z * r[2] * k); V.append(q)
        t = (lo + (1 - lo) * max(0.0, min(1.0, 0.5 + 0.5 * p.y + 0.6 * (k - 1)))) * (0.9 + 0.2 * noise.noise(p * 5 + Vector((seed, 0, 0))))
        col[q] = tuple(v * t for v in tint)
    S.add(V, F, tint=lambda p: col[p], mat=mat)


def hedge():
    """The crown of a hedgerow, about one metre in radius round the origin: hawthorn and hazel grown wild, lumps of leaf
    with long shoots standing out of them."""
    S = Soup(); r = random.Random(4)
    lump(S, (0, -0.05, 0), (1.0, 0.82, 1.0), 1, sub=1, rough=0.34, lo=0.42)
    lump(S, (0.42, 0.34, -0.2), (0.55, 0.5, 0.55), 5, sub=1, rough=0.3, lo=0.55)
    lump(S, (-0.4, 0.26, 0.34), (0.5, 0.46, 0.5), 9, sub=0, rough=0.3, lo=0.55)
    for i in range(7):                                                         # shoots: last year's growth above the mass
        a = TAU * i / 7 + r.random() * 0.5; d = 0.25 + 0.5 * r.random(); h = 0.75 + 0.5 * r.random()
        x, z = math.cos(a) * d, math.sin(a) * d
        tube(S, [(x, 0.45, z), (x * 1.15 + 0.04, 0.45 + h * 0.6, z * 1.15), (x * 1.3 + 0.1, 0.45 + h, z * 1.3 + 0.04)], [0.035, 0.022, 0.004], segs=3, up=(0, 0, 1), col=lambda i_, k, p: (0.5, 0.42, 0.3) if i_ == 0 else (0.95, 1.0, 0.8), caps=(False, False))
    return S


def vine():
    """A vine trained along a wire, in the space of the ball it replaces (the game squeezes that ball to 0.42 x 0.48 x 1,
    so here the leaves are wide and the stem thick): a twisted stem from the ground, an arm along the wire, bunches of leaf."""
    S = Soup(); r = random.Random(12)
    for i in range(6):
        z = -0.82 + 1.64 * i / 5 + (r.random() - 0.5) * 0.12
        lump(S, ((r.random() - 0.5) * 0.5, 0.05 + (r.random() - 0.5) * 0.5, z), (0.95, 0.62 + 0.25 * r.random(), 0.26), i * 3 + 1, sub=1 if i % 2 else 0, rough=0.42, lo=0.5)
    wood = lambda i_, k, p: (0.95, 0.62, 0.42)
    tube(S, cr([(0.0, -1.9, 0.0), (0.18, -1.5, 0.03), (-0.14, -1.1, -0.02), (0.1, -0.7, 0.02), (0.0, -0.42, 0.0)], 2), (0.17, 0.07), segs=5, up=(0, 0, 1), col=wood, caps=(False, False))
    tube(S, [(0.0, -0.42, -0.9), (0.06, -0.38, -0.3), (-0.05, -0.4, 0.3), (0.0, -0.42, 0.9)], (0.11, 0.045), segs=4, up=(0, 1, 0), col=wood, caps=(False, False))
    return S


def jungle_far():
    """A tree of the far shores, standing on the origin as the game's own does (8.7 m): a leaning trunk, a broad crown
    in four masses. It carries its own greens; the game only makes one lighter or darker."""
    S = Soup()
    bark = lin(0x5a4632)
    tube(S, [(0.0, 0.0, 0.0), (0.12, 2.2, 0.03), (0.3, 4.4, 0.1)], [0.36, 0.26, 0.2], segs=5, up=(0, 0, 1), col=lambda i, k, p: tuple(v * (0.7 + 0.1 * i) for v in bark), caps=(False, False))
    for (c, s, hexc, sub, seed) in (((0.0, 6.2, 0.0), 2.35, 0x42904a, 1, 2), ((1.6, 5.2, 0.6), 1.75, 0x56a652, 0, 5), ((-1.3, 5.4, -0.9), 1.85, 0x387c40, 0, 8), ((0.2, 7.4, 1.0), 1.55, 0x4c9a4e, 0, 11)):
        lump(S, c, (s, s * 0.76, s), seed, sub=sub, rough=0.3, lo=0.5, tint=lin(hexc))
    return S


def build():
    return [('hedge', fin('hedge', hedge(), angle=70.0, ao=(0.5, 0.55))),
            ('vine', fin('vine', vine(), angle=70.0, ao=(0.4, 0.55))),
            ('jungle.far', fin('jungle.far', jungle_far(), angle=70.0, ao=(1.4, 0.55)))]
