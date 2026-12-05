# The weapons of chapters IV to IX, in the spaces the game builds its own in (src/player.js for the hand, src/actors.js for
# what the figures carry): the Sten gun and the bolt-action rifle of 1944, the javelin, the sword and the shield of Ithaca,
# the axe and the round shield of the North, the dart-thrower, the obsidian club and the feather shield of Tenochtitlan,
# a knife. Same rules as arms.py.
import math
from lib import Soup
from town import lin, bar
from arms import tube, ball, blade, cr, put, fin, straight_blade

TAU = math.tau


def sten():
    """The Sten: a tube, a shroud round the barrel, the magazine out to the left, a skeleton stock."""
    S, T_ = Soup(), Soup(); D, Lc, K = lin(0x2e3136), lin(0x5a5f68), lin(0x08080a)
    tube(S, [(0, 0, 0.09), (0, 0, -0.33)], 0.0205, segs=12, col=D, mat='metal')
    tube(S, [(0, 0, -0.19), (0, 0, -0.35)], 0.0265, segs=12, col=Lc, mat='metal')
    for z in (-0.215, -0.25, -0.285, -0.32):
        for a in range(4): ball(S, (math.cos(a * TAU / 4 + 0.78) * 0.0262, math.sin(a * TAU / 4 + 0.78) * 0.0262, z), 0.0055, K, 'metal', segs=6, rings=4)
    tube(S, [(0, 0, -0.33), (0, 0, -0.518), (0, 0, -0.522)], [0.0122, 0.0122, 0.011], segs=10, col=D, mat='metal')
    tube(S, [(0, 0, -0.5223), (0, 0, -0.5232)], 0.0062, segs=8, col=K, mat='metal')
    bar(T_, 'metal', (-0.21, -0.017, -0.181), (-0.02, 0.017, -0.139), D)                          # the magazine and its housing
    bar(T_, 'metal', (-0.045, -0.022, -0.186), (-0.018, 0.022, -0.134), Lc)
    tube(S, [(0.02, 0.006, -0.06), (0.045, 0.01, -0.06)], 0.006, segs=6, col=Lc, mat='metal')      # the cocking handle
    ball(S, (0.05, 0.011, -0.06), 0.0095, Lc, 'metal', segs=6, rings=4)
    tube(S, [(0, -0.018, 0.04), (0, -0.06, 0.052), (0, -0.095, 0.06)], [(0.0105, 0.016), (0.011, 0.017), (0.0105, 0.015)], segs=8, n=2.6, up=(0, 0, -1), col=D, mat='metal')      # the grip
    tube(S, cr([(0, -0.02, -0.03), (0, -0.045, -0.02), (0, -0.05, 0.01), (0, -0.03, 0.035)], 3), (0.004, 0.002), segs=6, n=3.0, up=(1, 0, 0), col=Lc, mat='metal')
    tube(S, [(0, -0.008, 0.09), (0, -0.008, 0.39)], 0.0062, segs=6, col=Lc, mat='metal')          # the stock: a rod and a plate
    tube(S, [(0, -0.008, 0.39), (0, -0.075, 0.385)], 0.0055, segs=6, col=Lc, mat='metal')
    bar(T_, 'metal', (-0.011, -0.08, 0.386), (0.011, 0.018, 0.398), Lc)
    bar(T_, 'metal', (-0.002, 0.02, -0.508), (0.002, 0.042, -0.494), Lc)
    bar(T_, 'metal', (-0.011, 0.02, 0.052), (0.011, 0.04, 0.066), Lc)
    return S, T_


def rifle():
    """A bolt-action rifle: walnut from butt to fore-end, the barrel, the bolt with its knob."""
    S, T_ = Soup(), Soup(); D, Lc, W, K = lin(0x2e3136), lin(0x5a5f68), lin(0x6a4426), lin(0x08080a)
    wood = lambda i, k, p: tuple(v * (0.82 + 0.3 * abs(math.sin(p[2] * 37 + p[1] * 160))) for v in W)
    tube(S, [(0, 0.002, -0.76), (0, -0.006, -0.55), (0, -0.014, -0.2), (0, -0.02, 0.02), (0, -0.03, 0.1), (0, -0.05, 0.22), (0, -0.058, 0.368)],
         [(0.0155, 0.014), (0.0185, 0.018), (0.0215, 0.026), (0.021, 0.03), (0.017, 0.026), (0.02, 0.045), (0.021, 0.056)], segs=14, n=2.5, col=wood, mat='flat')
    tube(S, [(0, -0.058, 0.3685), (0, -0.058, 0.376)], [(0.0215, 0.0575), (0.0195, 0.055)], segs=14, n=2.5, col=D, mat='metal')
    tube(S, [(0, 0.022, -0.07), (0, 0.022, -0.93)], [0.0122, 0.0106], segs=10, col=D, mat='metal')
    tube(S, [(0, 0.022, -0.9303), (0, 0.022, -0.9312)], 0.0056, segs=8, col=K, mat='metal')
    tube(S, [(0, 0.022, -0.11), (0, 0.022, 0.1), (0, 0.022, 0.112)], [0.0165, 0.0165, 0.012], segs=10, col=D, mat='metal')      # the receiver; the bolt, turned down
    tube(S, [(0.012, 0.022, 0.045), (0.04, 0.016, 0.047), (0.058, 0.004, 0.05)], 0.0058, segs=6, col=Lc, mat='metal')
    ball(S, (0.064, -0.001, 0.051), 0.0125, Lc, 'metal', segs=8, rings=6)
    for z in (-0.6, -0.74): tube(S, [(0, 0.012, z - 0.009), (0, 0.012, z + 0.009)], (0.0205, 0.027), segs=12, n=2.3, col=Lc, mat='metal')
    tube(S, cr([(0, -0.045, -0.045), (0, -0.068, -0.035), (0, -0.075, 0.0), (0, -0.06, 0.035)], 3), (0.0045, 0.0022), segs=6, n=3.0, up=(1, 0, 0), col=Lc, mat='metal')
    bar(T_, 'metal', (-0.011, -0.05, -0.12), (0.011, -0.044, -0.03), Lc)
    bar(T_, 'metal', (-0.0016, 0.032, -0.918), (0.0016, 0.046, -0.902), Lc)
    return S, T_


def rifle_scope():
    S, T_ = Soup(), Soup(); D, Lc = lin(0x2e3136), lin(0x5a5f68)
    tube(S, [(0, 0.075, -0.21), (0, 0.075, -0.17), (0, 0.075, -0.15), (0, 0.075, 0.05), (0, 0.075, 0.07), (0, 0.075, 0.095)], [0.0245, 0.0245, 0.018, 0.018, 0.0215, 0.0215], segs=12, col=D, mat='metal')
    tube(S, [(0, 0.075, -0.2103), (0, 0.075, -0.2112)], 0.0205, segs=10, col=lin(0x1c2a3a), mat='metal')
    tube(S, [(0, 0.075, 0.0953), (0, 0.075, 0.0962)], 0.018, segs=10, col=lin(0x1c2a3a), mat='metal')
    for z in (-0.1, 0.02): bar(T_, 'metal', (-0.008, 0.036, z - 0.012), (0.008, 0.062, z + 0.012), Lc)
    ball(S, (0, 0.098, -0.04), (0.008, 0.01, 0.008), Lc, 'metal', segs=6, rings=4)
    return S, T_


def rifle_sight():
    S, T_ = Soup(), Soup()
    bar(T_, 'metal', (-0.009, 0.036, -0.03), (0.009, 0.05, -0.01), lin(0x5a5f68))
    return S, T_


def knife():
    """A fighting knife lying along z, its point at -z."""
    S, T_ = Soup(), Soup()
    tube(S, [(0, 0, 0.062), (0, 0, 0.03), (0, 0, -0.03), (0, 0, -0.058)], [(0.0125, 0.0165), (0.0135, 0.018), (0.013, 0.0175), (0.0125, 0.0165)], segs=10, n=2.4, up=(0, 1, 0),
         col=lambda i, k, p: tuple(v * (1.0 if int((p[2] + 1) * 190) % 2 else 1.35) for v in lin(0x2a1c12)), mat='flat')
    ball(S, (0, 0, 0.066), (0.0135, 0.018, 0.008), lin(0x4a4a4e), 'flat', segs=8, rings=5)
    bar(T_, 'flat', (-0.008, -0.034, -0.07), (0.008, 0.034, -0.06), lin(0x8a7a40))
    blade(S, [(-0.072, 0.017), (-0.2, 0.017), (-0.245, 0.006), (-0.278, -0.016), (-0.2, -0.017), (-0.072, -0.017)], lambda z, y, x: (x, y, z), 0.006, 0.012, lin(0xc2c8d0), lin(0xf2f5f8))
    return S, T_


# ---- Ithaca ------------------------------------------------------------------------------------------------------------
def javelin():
    """A javelin lying along z, its head at -z (as the hand holds it to throw): the shaft, the thong, a leaf of iron."""
    S, T_ = Soup(), Soup(); wd = lin(0x7a5430)
    tube(S, [(0, 0.012, 0.5), (0, 0.012, 0.0), (0, 0.012, -1.0)], [0.009, 0.0115, 0.0095], segs=6, up=(0, 1, 0), col=wd, mat='flat')
    tube(S, [(0, 0.012, 0.06), (0, 0.012, -0.06)], 0.0135, segs=8, up=(0, 1, 0), col=lambda i, k, p: tuple(v * (1.0 if k % 2 else 1.4) for v in lin(0x3a2414)), mat='flat')
    tube(S, [(0, 0.012, -0.985), (0, 0.012, -1.03)], [0.0125, 0.0085], segs=8, up=(0, 1, 0), col=lin(0xb0b4bc), mat='metal')
    blade(S, [(-1.02, 0.012 + 0.0), (-1.06, 0.012 + 0.024), (-1.13, 0.012 + 0.02), (-1.2, 0.012), (-1.13, 0.012 - 0.02), (-1.06, 0.012 - 0.024)], lambda z, y, x: (x, y, z), 0.007, 0.01, lin(0xc2c8d0), lin(0xf2f5f8))
    return S, T_


def leaf_blade(S, y0, y1, w, t, body, edge):
    """The leaf-shaped blade of a Greek sword, standing along y."""
    n = 18; out = []
    for i in range(n + 1):
        f = i / n
        out.append((y0 + (y1 - y0) * f, w * (0.72 + 0.42 * math.sin(math.pi * f ** 1.4)) * (1.0 if f < 0.86 else max(0.0, (1 - f) / 0.14))))
    outline = [(y, hw) for (y, hw) in out] + [(y, -hw) for (y, hw) in reversed(out[:-1])]
    blade(S, outline, lambda y, z, x: (x, y, z), t, 0.008, body, edge)


def xiphos():
    """The sword of Ithaca standing along y, the grip about the origin: a leaf of iron, a bronze guard and pommel."""
    S, T_ = Soup(), Soup(); bz = lin(0xc9a050)
    leaf_blade(S, 0.1, 0.63, 0.024, 0.008, lin(0xc2c8d0), lin(0xf2f5f8))
    tube(S, [(0, 0.09, -0.07), (0, 0.098, 0.0), (0, 0.09, 0.07)], [(0.007, 0.009), (0.01, 0.012), (0.007, 0.009)], segs=8, n=2.6, up=(0, 1, 0), col=bz, mat='metal')
    tube(S, [(0, -0.08 + 0.165 * i / 12, 0) for i in range(13)], [(0.012 + 0.0015 * math.sin(i / 12 * 3.14), 0.0135 + 0.002 * math.sin(i / 12 * 3.14)) for i in range(13)], segs=10, n=2.2, up=(0, 0, 1),
         col=lambda i, k, p: tuple(v * (1.5 if i % 3 == 0 else 1.0) for v in lin(0x3a2414)), mat='flat')
    ball(S, (0, -0.1, 0), (0.02, 0.026, 0.024), bz, 'metal', segs=10, rings=6)
    return S, T_


def dome(S, r, h, zone_col, segs=24, rings=5, mat='flat', z0=0.0, rim=None):
    """A round shield seen from behind its rim: a shallow dome about the z axis, bulging towards -z (away from the holder)."""
    V, tint, F = [], {}, []
    for j in range(rings + 1):
        f = j / rings; rr = r * f; z = z0 - h * (1 - f * f)
        for k in range(segs):
            a = TAU * k / segs
            p = (math.cos(a) * rr, math.sin(a) * rr, z); V.append(p); tint[p] = zone_col(f, a)
    for j in range(rings):
        for k in range(segs):
            a = j * segs + k; b = j * segs + (k + 1) % segs
            F.append((a, b, b + segs, a + segs))
    S.add(V, F, tint=lambda p: tint[p], mat=mat, auto=False)
    S.add(V, [tuple(reversed(f)) for f in F], tint=lambda p: tuple(c * 0.78 for c in tint[p]), mat=mat, auto=False)     # its inside, a little darker
    if rim: tube(S, [(math.cos(TAU * k / segs) * r, math.sin(TAU * k / segs) * r, z0) for k in range(segs + 1)], rim[0], segs=5, up=(0, 0, 1), col=rim[1], mat=mat, caps=(False, False))


def shield_greek():
    """The hoplite's shield as the game shows it at the left of the picture: bronze, a broad rim."""
    S = Soup(); bz = lin(0xb8893a)
    dome(S, 0.44, 0.07, lambda f, a: tuple(v * (0.8 + 0.25 * f) for v in (bz if f < 0.84 else lin(0x9a6f2a))), rim=(0.014, lin(0xc9a050)))
    return S, None


def shield_north():
    """The round shield of the North: boards painted in quarters, an iron boss, a rim of hide."""
    S = Soup(); red, pale = lin(0x8a1c1c), lin(0xe8e0d0)
    dome(S, 0.44, 0.025, lambda f, a: tuple(v * (0.85 + 0.2 * abs(math.sin(math.cos(a) * f * 9))) for v in (red if (math.cos(a) * math.sin(a) > 0) else pale)), rim=(0.014, lin(0x4a3a2a)))
    ball(S, (0, 0, -0.03), (0.09, 0.09, 0.05), lin(0x9a9fa6), 'flat', segs=10, rings=6)
    return S, None


def shield_mexica():
    """A feather shield of the Mexica: rings of colour the game names ('flat@a' the field, 'flat@b' the heart), gold between, feathers hanging."""
    S = Soup()
    dome(S, 0.44, 0.03, lambda f, a: (1, 1, 1), mat='flat@a', rim=(0.012, (1, 1, 1)))
    dome(S, 0.31, 0.022, lambda f, a: lin(0xd9a820), z0=-0.012)
    dome(S, 0.2, 0.016, lambda f, a: (1, 1, 1), mat='flat@b', z0=-0.022)
    for i in range(-2, 3):
        blade(S, [(i * 0.11 - 0.028, -0.4), (i * 0.11 + 0.028, -0.4), (i * 0.11 + 0.024 + i * 0.012, -0.66), (i * 0.11 + i * 0.012, -0.7), (i * 0.11 - 0.024 + i * 0.012, -0.66)], lambda x, y, t: (x, y, t), 0.008, 0.008,
              (1, 1, 1) if i % 2 else lin(0xd9a820), (0.8, 0.8, 0.8), mat='flat@b' if i % 2 else 'flat')
    return S, None


# ---- the North ---------------------------------------------------------------------------------------------------------
def axe(haft=0.5, head=1.0, y0=-0.13):
    """A throwing axe standing along y, its edge towards -z: a haft, a bearded head."""
    S, T_ = Soup(), Soup(); wd = lin(0x6a4a2a); y1 = y0 + haft
    tube(S, [(0, y0, 0), (0, y0 + haft * 0.5, 0.004), (0, y1, 0)], [(0.013, 0.016), (0.012, 0.015), (0.0125, 0.016)], segs=8, n=2.3, up=(0, 0, 1), col=wd, mat='flat')
    tube(S, [(0, y1 - 0.075 * head, 0), (0, y1 - 0.01, 0)], (0.017, 0.022), segs=8, n=2.6, up=(0, 0, 1), col=lin(0x6a6f76), mat='metal')
    hh = head
    blade(S, [(-0.015, y1 - 0.02), (-0.06 * hh, y1 + 0.005), (-0.16 * hh, y1 + 0.03 * hh), (-0.172 * hh, y1 - 0.06 * hh), (-0.15 * hh, y1 - 0.16 * hh), (-0.085 * hh, y1 - 0.085 * hh), (-0.015, y1 - 0.07 * hh)],
          lambda z, y, x: (x, y, z), 0.011, 0.02 * hh, lin(0xc2c8d0), lin(0xf2f5f8))
    return S, T_


# ---- Tenochtitlan ------------------------------------------------------------------------------------------------------
def atlatl():
    """The dart-thrower: a carved board with a hook of gold at its end and a loop of turquoise for the fingers."""
    S, T_ = Soup(), Soup()
    tube(S, [(0, -0.002, 0.38), (0, -0.002, 0.1), (0, -0.002, -0.18)], [(0.016, 0.009), (0.019, 0.011), (0.016, 0.009)], segs=10, n=2.8, up=(0, 1, 0),
         col=lambda i, k, p: tuple(v * (0.8 + 0.4 * abs(math.sin(p[2] * 60))) for v in lin(0x6a4a2a)), mat='flat')
    tube(S, [(0, 0.008, 0.36), (0, 0.03, 0.375), (0, 0.036, 0.35)], [0.008, 0.007, 0.003], segs=6, up=(1, 0, 0), col=lin(0xd9a820), mat='flat')
    for sx in (-1, 1):
        tube(S, [(sx * (0.018 + 0.018 * math.sin(TAU * k / 10)), -0.002, -0.12 + 0.022 * math.cos(TAU * k / 10)) for k in range(11)], 0.0045, segs=5, up=(0, 1, 0), col=lin(0x2ac8c0), mat='flat', caps=(False, False))
    return S, T_


def dart():
    """A dart for the thrower, lying along z, its point at -z: a cane, a point of obsidian with the poison on it, feathers."""
    S, T_ = Soup(), Soup()
    tube(S, [(0, 0.03, 0.35), (0, 0.03, -0.95)], [0.0065, 0.0085], segs=6, up=(0, 1, 0), col=lambda i, k, p: lin(0x8a6a3a), mat='flat')
    blade(S, [(-0.94, 0.03), (-0.97, 0.05), (-1.06, 0.03), (-0.97, 0.01)], lambda z, y, x: (x, y, z), 0.012, 0.012, lin(0x15161a), lin(0x4a4e58), mat='flat')
    ball(S, (0, 0.03, -0.945), 0.014, lin(0x4ad84a), 'flat', segs=6, rings=4)
    for k, c in enumerate((0x1f9a5a, 0x2ac8c0, 0x1f9a5a)):
        a = TAU * k / 3 + math.pi / 2; cs, sn = math.cos(a), math.sin(a)
        blade(S, [(0.34, 0.006), (0.32, 0.036), (0.22, 0.038), (0.2, 0.006)], lambda z, r, x: (cs * r - sn * x, 0.03 + sn * r + cs * x, z), 0.002, 0.004, lin(c), lin(c, 0.6), mat='flat')
    return S, T_


def macuahuitl():
    """The club of the Mexica standing along y, the grip about the origin: a paddle of oak set with obsidian along both edges."""
    S, T_ = Soup(), Soup(); wd = lin(0x6a4a2a)
    tube(S, [(0, -0.1, 0), (0, 0.0, 0), (0, 0.1, 0)], [(0.016, 0.018), (0.0155, 0.017), (0.018, 0.022)], segs=10, n=2.3, up=(0, 0, 1),
         col=lambda i, k, p: tuple(v * (1.0 if int((p[1] + 1) * 150) % 2 else 1.35) for v in lin(0x3a2414)), mat='flat')
    ball(S, (0, -0.106, 0), (0.02, 0.014, 0.024), lin(0x3a2414), 'flat', segs=8, rings=5)
    tube(S, [(0, 0.1, 0), (0, 0.2, 0), (0, 0.5, 0), (0, 0.8, 0), (0, 0.845, 0)], [(0.018, 0.022), (0.019, 0.04), (0.02, 0.046), (0.019, 0.044), (0.014, 0.03)], segs=10, n=3.2, up=(0, 0, 1),
         col=lambda i, k, p: tuple(v * (0.82 + 0.3 * abs(math.sin(p[1] * 33 + p[2] * 140))) for v in wd), mat='flat')
    ob, gl = lin(0x101014), lin(0x4a4e5c)
    for i in range(6):
        y = 0.16 + i * 0.118
        for e in (-1, 1):
            blade(S, [(y - 0.048, e * 0.04), (y + 0.048, e * 0.04), (y + 0.036, e * 0.072), (y - 0.036, e * 0.072)], lambda yy, z, x: (x, yy, z), 0.014, 0.012, ob, gl, mat='flat')
    return S, T_


def club():
    """A knotted club for a figure's hand, standing along y from the grip up."""
    S, T_ = Soup(), Soup(); wd = lin(0x5a3a20)
    tube(S, [(0, -0.1, 0), (0, 0.15, 0), (0, 0.5, 0.01), (0, 0.78, 0), (0, 0.86, 0)], [0.028, 0.034, 0.06, 0.086, 0.05], segs=8, up=(0, 0, 1),
         col=lambda i, k, p: tuple(v * (0.8 + 0.4 * abs(math.sin(p[1] * 21 + k * 2.1))) for v in wd), mat='flat')
    for (y, a) in ((0.55, 0.3), (0.66, 2.4), (0.74, 4.4), (0.6, 5.2)):
        ball(S, (math.cos(a) * 0.065, y, math.sin(a) * 0.065), 0.026, lin(0x4a2e18), 'flat', segs=6, rings=4)
    return S, T_


def spear():
    """The long spear of the hoplite for a figure's hand, standing along y: ash, a leaf of bronze, a spike at the butt."""
    S, T_ = Soup(), Soup(); bz = lin(0xc9a050)
    tube(S, [(0, -1.15, 0), (0, 0.0, 0), (0, 1.15, 0)], [0.0165, 0.0185, 0.016], segs=6, up=(0, 0, 1), col=lin(0x6b4526), mat='flat')
    tube(S, [(0, 1.13, 0), (0, 1.2, 0)], [0.021, 0.014], segs=8, up=(0, 0, 1), col=bz, mat='metal')
    blade(S, [(1.19, 0.0), (1.24, 0.032), (1.36, 0.028), (1.5, 0.0), (1.36, -0.028), (1.24, -0.032)], lambda y, z, x: (x, y, z), 0.01, 0.012, bz, lin(0xf0d890))
    tube(S, [(0, -1.14, 0), (0, -1.2, 0), (0, -1.34, 0)], [0.02, 0.016, 0.001], segs=6, up=(0, 0, 1), col=bz, mat='metal')
    return S, T_


# ---- as the figures carry them ---------------------------------------------------------------------------------------------
def carried():
    def both(S, T_, f):
        A, B = Soup(), Soup(); put(A, S, f)
        if T_ is not None: put(B, T_, f)
        return A, B
    out = []
    out.append(('tp:smg', both(*sten(), lambda p: (-p[0], p[2] - 0.65, p[1] + 0.02))))
    out.append(('tp:rifle:bolt', both(*rifle(), lambda p: (-p[0] * 0.9, p[2] * 0.86 - 0.686, p[1] * 0.9 - 0.004))))
    out.append(('tp:spear', both(*spear(), lambda p: (p[0], -p[2] - 0.6, p[1] + 0.45))))                   # along z, its point forward
    out.append(('tp:javelin', both(*javelin(), lambda p: (-p[0], p[1] - 0.612, p[2] + 0.05))))              # (already along z, point at -z, as the arm throws it)
    out.append(('tp:xiphos', both(*xiphos(), lambda p: (-p[0], p[2] - 0.6, p[1] + 0.02))))
    out.append(('tp:macuahuitl', both(*macuahuitl(), lambda p: (-p[0], p[2] - 0.6, p[1] - 0.05))))
    out.append(('tp:club', both(*club(), lambda p: (-p[0], p[2] - 0.6, p[1] - 0.02))))
    out.append(('tp:axe', both(*axe(0.75, 1.15, -0.1), lambda p: (-p[0], p[2] - 0.6, p[1]))))
    out.append(('tp:daneaxe', both(*axe(1.7, 1.9, -0.35), lambda p: (-p[0], p[2] - 0.6, p[1]))))
    return out


def build():
    out = []
    for name, fn in (('sten', sten), ('rifle', rifle), ('rifle.scope', rifle_scope), ('rifle.sight', rifle_sight), ('knife', knife), ('javelin', javelin), ('xiphos', xiphos),
                     ('shield.greek', shield_greek), ('shield.north', shield_north), ('shield.mexica', shield_mexica), ('axe', axe), ('atlatl', atlatl), ('dart', dart), ('macuahuitl', macuahuitl)):
        S, T_ = fn()
        out.append((name, fin(name, S, T_)))
    for name, (S, T_) in carried():
        out.append((name, fin(name, S, T_)))
    return out
