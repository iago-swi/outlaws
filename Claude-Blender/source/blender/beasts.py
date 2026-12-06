# The animals that fight: a horse, a cow, a yak, a goat or a pig that has turned on the player (src/fauna.js), the guard dog,
# and the horse of a horseman (src/actors.js: makeBeast, makeDog, makeRider). The game drives each as three pieces: the body,
# the pair of forelegs and the pair of hind legs, each pair swinging about the joint at its top. So every animal is given as
#   <kind>-body   in the animal's own space (it stands on the origin, facing +z),
#   <kind>-fore, <kind>-hind   with the joint of the pair at the origin (the game puts them back: PIVOTS in actors.js).
# The bodies are those of nature.py and nature2.py, built without their legs; the dog is new (the old dog of Ithaca lies down).
import math
import nature, nature2
from lib import Soup
from town import lin
from arms import tube, ball, cr, fin

TAU = math.tau
W1 = (1.0, 1.0, 1.0)


def leg_pair(pts, hoof, mat, dark, segs, hc, base=W1):
    """A pair of legs (mirrored) from points (x, y, z, radius) given in the animal's space; returned with the joint at the
    origin, and the joint itself (its height and its place along the body)."""
    y0, z0 = pts[0][1], pts[0][2]
    L = Soup()
    for sx in (-1, 1):
        path = [(sx * p[0], p[1] - y0, p[2] - z0) for p in pts]
        shade = lambda i, k, p: tuple(v * (dark + (1 - dark) * min(1.0, max(0.0, (p[1] + y0 - 0.15) / 0.6))) for v in base)
        tube(L, path, [p[3] for p in pts], segs=segs, up=(0, 0, 1), mat=mat, col=shade, caps=(True, True))
        r0 = pts[0][3]; r0 = max(r0) if isinstance(r0, (tuple, list)) else r0
        ball(L, path[0], (r0 * 1.02, r0 * 0.9, r0 * 1.15), base, mat, segs=max(6, segs), rings=5)          # a round joint: no gap shows when the leg swings
        x, y, z = path[-1]
        tube(L, [(x, y + 0.01, z), (x, -y0, z + hoof * 0.25)], [hoof * 0.82, hoof], segs=segs, up=(0, 0, 1), mat='flat', col=hc or lin(0x1a120c))
    return L, (y0, z0)


def split(make, mod):
    """An animal whose maker draws its legs with legs(): its body alone, and what legs() was asked for."""
    asked = []
    old = mod.legs
    mod.legs = lambda S, pairs, hoof, mat, dark=0.5, segs=8, hc=None: asked.append((pairs, hoof, mat, dark, segs, hc))
    try: body = make()
    finally: mod.legs = old
    pairs, hoof, mat, dark, segs, hc = asked[0]
    return body, [leg_pair(pts, hoof, mat, dark, segs, hc) for pts in pairs]


def dog():
    """A guard dog standing square, 0.62 m at the shoulder: black over the back, tan below, ears pricked."""
    S = Soup(); BK, TAN, DK = lin(0x241c14), lin(0xa87a48), lin(0x0a0808)
    coat = lambda i, k, p: BK if p[1] > 0.56 else tuple(b + (t - b) * min(1.0, (0.56 - p[1]) / 0.07) for b, t in zip(BK, TAN))
    tube(S, [(0, 0.56, -0.44), (0, 0.57, -0.32), (0, 0.545, -0.06), (0, 0.55, 0.18), (0, 0.585, 0.36)],
         [(0.06, 0.08), (0.125, 0.145), (0.13, 0.165), (0.145, 0.185), (0.095, 0.125)], segs=12, col=coat)
    ball(S, (0, 0.5, 0.3), (0.105, 0.125, 0.12), TAN, segs=9, rings=6)                                   # the chest
    for sx in (-1, 1):
        ball(S, (sx * 0.075, 0.55, -0.28), (0.075, 0.13, 0.12), BK, segs=8, rings=5)                     # the quarters, the shoulders
        ball(S, (sx * 0.08, 0.55, 0.27), (0.07, 0.13, 0.1), BK, segs=8, rings=5)
    tube(S, [(0, 0.6, 0.3), (0, 0.71, 0.44), (0, 0.8, 0.52)], [(0.095, 0.12), (0.078, 0.092), (0.07, 0.08)], segs=9, up=(0, 0, -1), col=coat)
    ball(S, (0, 0.845, 0.555), (0.082, 0.082, 0.105), BK, segs=10, rings=7)                              # the skull
    tube(S, [(0, 0.835, 0.6), (0, 0.805, 0.72), (0, 0.79, 0.8), (0, 0.785, 0.815)], [(0.06, 0.056), (0.046, 0.04), (0.032, 0.03), (0.02, 0.018)], segs=9, up=(0, 1, 0), col=lambda i, k, p: TAN if i else BK)
    ball(S, (0, 0.795, 0.82), (0.02, 0.016, 0.016), DK, segs=6, rings=4)
    tube(S, [(0, 0.775, 0.66), (0, 0.762, 0.74), (0, 0.765, 0.795)], [(0.04, 0.02), (0.034, 0.016), (0.022, 0.01)], segs=7, up=(0, 1, 0), col=TAN)      # the lower jaw
    for sx in (-1, 1):
        tube(S, [(sx * 0.05, 0.9, 0.53), (sx * 0.066, 0.985, 0.515), (sx * 0.07, 1.035, 0.505)], [(0.032, 0.016), (0.024, 0.011), (0.003, 0.003)], segs=6, up=(0, 0, 1), col=BK)
        ball(S, (sx * 0.045, 0.865, 0.635), 0.011, DK, segs=5, rings=4)
        ball(S, (sx * 0.047, 0.868, 0.632), (0.016, 0.01, 0.014), lin(0xc8a060), segs=5, rings=4)          # a tan mark over each eye
    tube(S, cr([(0, 0.585, -0.42), (0, 0.5, -0.58), (0, 0.37, -0.68), (0, 0.3, -0.7)], 2), [0.036, 0.034, 0.032, 0.028, 0.024, 0.018, 0.01], segs=6, up=(1, 0, 0), col=BK)
    legs = [leg_pair([(0.09, 0.5, 0.28, 0.05), (0.09, 0.3, 0.29, 0.03), (0.09, 0.07, 0.3, 0.026)], 0.036, 'flat', 0.8, 7, lin(0x6a4a2a), base=TAN),
            leg_pair([(0.095, 0.52, -0.3, (0.05, 0.085)), (0.095, 0.32, -0.38, 0.032), (0.095, 0.08, -0.33, 0.026)], 0.036, 'flat', 0.8, 7, lin(0x6a4a2a), base=TAN)]
    return S, legs


def pig():
    body = nature2.pig(False)
    pink, hoof = (0.9, 0.84, 0.82), lin(0x6a5048)
    return body, [leg_pair([(0.12, 0.26, z0, 0.06), (0.12, 0.12, z0, 0.042), (0.12, 0.05, z0 + 0.005, 0.04)], 0.045, 'flat', 1.0, 6, hoof, base=pink) for z0 in (0.25, -0.25)]


def tack(S):
    """What a war horse of 1520 carries: a cloth under a saddle with a high bow and cantle, a girth, a breast strap, a bridle
    and reins. The cloth is the colour the game gives it."""
    LE, IR = lin(0x2a1a10), lin(0x8a8478)
    V, F, tint = [], [], {}
    zs = [-0.5, -0.3, -0.08, 0.14, 0.36]; NA = 12
    for j, z in enumerate(zs):                                                 # the cloth: over the back and down the flanks, a band along its hem
        for i in range(NA + 1):
            a = -1.42 + 2.84 * i / NA
            p = (math.sin(a) * 0.385, 1.335 + math.cos(a) * 0.405 - 0.012 * abs(z), z); V.append(p)
            edge = i in (0, NA) or j in (0, len(zs) - 1)
            tint[p] = (0.62, 0.55, 0.3) if edge else (1.0, 1.0, 1.0)
    for j in range(len(zs) - 1):
        for i in range(NA):
            a = j * (NA + 1) + i
            F.append((a, a + 1, a + NA + 2, a + NA + 1))
    S.add(V, F, tint=lambda p: tint[p], mat='flat@cloth')
    ball(S, (0, 1.775, -0.06), (0.2, 0.06, 0.3), LE, segs=10, rings=6)                                   # the seat, the bow in front, the cantle behind
    ball(S, (0, 1.86, 0.2), (0.11, 0.14, 0.05), LE, segs=9, rings=6)
    ball(S, (0, 1.87, -0.33), (0.19, 0.15, 0.05), LE, segs=10, rings=6)
    n = 16
    tube(S, [(math.sin(TAU * i / n) * 0.39, 1.325 + math.cos(TAU * i / n) * 0.415, 0.12) for i in range(n + 1)], (0.012, 0.04), segs=4, up=(0, 0, 1), col=LE, caps=(False, False))      # the girth
    tube(S, cr([(-0.33, 1.5, 0.36), (-0.3, 1.42, 0.62), (0, 1.36, 0.8), (0.3, 1.42, 0.62), (0.33, 1.5, 0.36)], 3), (0.03, 0.012), segs=4, up=(0, 1, 0), col=LE)                          # the breast strap
    for sx in (-1, 1):
        tube(S, [(sx * 0.11, 2.2, 1.1), (sx * 0.105, 2.02, 1.27), (sx * 0.075, 1.88, 1.42)], (0.008, 0.02), segs=4, up=(1, 0, 0), col=LE)                                                # the cheek straps
        ball(S, (sx * 0.078, 1.87, 1.43), 0.02, IR, segs=6, rings=4)                                                                                                                      # the rings of the bit
        tube(S, cr([(sx * 0.08, 1.87, 1.43), (sx * 0.2, 1.84, 1.0), (sx * 0.16, 1.82, 0.5), (sx * 0.05, 1.9, 0.22)], 3), 0.008, segs=4, up=(0, 1, 0), col=LE)                             # the reins, to the bow
    tube(S, [(math.sin(TAU * i / 10) * 0.085, 1.905 + math.cos(TAU * i / 10) * 0.1, 1.39) for i in range(11)], (0.008, 0.02), segs=4, up=(0, 0, 1), col=LE, caps=(False, False))          # the noseband
    tube(S, [(-0.105, 2.215, 1.1), (0, 2.3, 1.06), (0.105, 2.215, 1.1)], (0.02, 0.008), segs=4, up=(0, 0, 1), col=LE)                                                                    # the browband
    return S


def build():
    out = []
    def give(kind, body, legs, ao):
        out.append((kind + '-body', fin(kind + '-body', body, angle=80.0, ao=ao)))
        for part, (L, piv) in zip(('fore', 'hind'), legs):
            out.append((kind + '-' + part, fin(kind + '-' + part, L, angle=80.0, ao=(0.12, 0.45))))
            print('PIVOT', kind, part, piv)
    b, l = split(nature.horse, nature); give('horse', b, l, (0.3, 0.6))
    b, l = split(nature.horse, nature); give('mount', tack(b), l, (0.3, 0.6))
    b, l = split(nature.cattle, nature); give('cow', b, l, (0.3, 0.6))
    b, l = split(nature2.yak, nature2); give('yak', b, l, (0.3, 0.6))
    b, l = split(nature.goat, nature); give('goat', b, l, (0.2, 0.6))
    b, l = pig(); give('pig', b, l, (0.2, 0.6))
    b, l = dog(); give('dog', b, l, (0.2, 0.6))
    return out
