# Three things that needed a model of their own rather than the general rework:
#   the castle of Kagemori (src/levels/japan.js): its stone base, the low wall round the top, the keep of three storeys;
#   the upper part of the keep of Uri, still being built (src/levels/swiss.js): the shaft above the masons' store and its merlons;
#   the wheel of the windmill of Dry Gulch (src/levels/west.js).
# Each stands on the game's own plan, whose colliders stay in use. Origins: the castle's middle at height 0 (x along the
# keep's width, +z its front, the hill and the door at -z); the keep's middle at the level of its floor; the wheel's hub.
import math, random
from mathutils import Vector
from lib import Soup
from town import lin, face, bar, prism, finish
from village import quad
from arms import tube, ball, blade, cr, fin

TAU = math.tau
STONE, WHITE, BLACK, TILE, GOLD = 0x9a968a, 0xf2efe6, 0x2a2622, 0x48585e, 0xd9b23a


def block(S, mat, lo, hi, col, seg=None, tile=2.0):
    """A box from corner lo to corner hi with shared corners (Blender bevels it), its texture laid flat on each of its six
    faces (town.bar runs it along the box, which smears it over the ends of a box as wide as it is long)."""
    lo, hi = tuple(min(a, b) for a, b in zip(lo, hi)), tuple(max(a, b) for a, b in zip(lo, hi))
    if min(hi[k] - lo[k] for k in range(3)) < 1e-4: return
    if min(hi[k] - lo[k] for k in range(3)) < 0.06 and hasattr(S, 'plain'): S = S.plain
    V = [(x, y, z) for y in (lo[1], hi[1]) for (x, z) in ((lo[0], lo[2]), (hi[0], lo[2]), (hi[0], hi[2]), (lo[0], hi[2]))]
    F = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    UV = []
    for f in F:
        P = [V[i] for i in f]
        k = min(range(3), key=lambda a: max(p[a] for p in P) - min(p[a] for p in P))          # the axis the face is across
        UV.append([((p[2] if k == 0 else p[0]) / tile, (p[2] if k == 1 else p[1]) / tile) for p in P])
    S.add(V, F, tint=col, mat=mat, uv=UV)


def croof(S, T_, w, d, h, y, ridge, up, rc, tile=1.6, edge=0.13, top=True):
    """The game's curved roof (curvedRoofGeo: eaves w x d on height y, ridge along x) with what it lacks: an edge to the
    eaves and boards under them, the tails of the rafters, ridges of tile down the four hips and along the top."""
    ew, ed = w / 2, d / 2; rxr = ew * ridge
    sides = [((-rxr, 0), (rxr, 0), (-ew, ed), (ew, ed)), ((rxr, 0), (-rxr, 0), (ew, -ed), (-ew, -ed)), ((-rxr, 0), (-rxr, 0), (-ew, -ed), (-ew, ed)), ((rxr, 0), (rxr, 0), (ew, ed), (ew, -ed))]

    def pt(sd, s, tt, drop=0.0):
        tx, tz = sd[0][0] + (sd[1][0] - sd[0][0]) * s, sd[0][1] + (sd[1][1] - sd[0][1]) * s
        bx, bz = sd[2][0] + (sd[3][0] - sd[2][0]) * s, sd[2][1] + (sd[3][1] - sd[2][1]) * s
        return (tx + (bx - tx) * tt, y + h * (1 - tt) ** 1.9 + up * abs(2 * s - 1) ** 4 * tt ** 3 - drop, tz + (bz - tz) * tt)
    NS, NT = 10, 7
    dark, wood = lin(0x2a3034), lin(0x3a2a20)
    for si, sd in enumerate(sides):
        ln = math.hypot(sd[3][0] - sd[2][0], sd[3][1] - sd[2][1]) / tile
        sl = math.hypot(h, math.hypot(sd[2][0] - sd[0][0], sd[2][1] - sd[0][1])) / tile
        V = [pt(sd, i / NS, j / NT) for i in range(NS + 1) for j in range(NT + 1)]
        UV = [(i / NS * ln, j / NT * sl) for i in range(NS + 1) for j in range(NT + 1)]
        ix = lambda i, j: i * (NT + 1) + j
        a, b, c = V[ix(NS // 2, 1)], V[ix(NS // 2, 2)], V[ix(NS // 2 + 1, 2)]
        up_ok = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]) >= 0
        F, FU = [], []
        for i in range(NS):
            for j in range(NT):
                for tri in ((ix(i, j), ix(i, j + 1), ix(i + 1, j + 1)), (ix(i, j), ix(i + 1, j + 1), ix(i + 1, j))):
                    pa, pb, pc = V[tri[0]], V[tri[1]], V[tri[2]]
                    if (Vector(pb) - Vector(pa)).cross(Vector(pc) - Vector(pa)).length < 1e-9: continue
                    if not up_ok: tri = (tri[0], tri[2], tri[1])
                    F.append(tri); FU.append([UV[k] for k in tri])
        S.add(V, F, tint=rc, mat='kawara', uv=FU, auto=False)
        for i in range(NS):                                                    # the edge of the eaves, and the boards behind it
            s0, s1 = i / NS, (i + 1) / NS
            a, e = pt(sd, s0, 1.0), pt(sd, s1, 1.0)
            a2, e2 = pt(sd, s0, 1.0, edge), pt(sd, s1, 1.0, edge)
            b2, c2 = pt(sd, s0, 0.45, edge + 0.12), pt(sd, s1, 0.45, edge + 0.12)
            P4 = [a, e, e2, a2]
            nrm = (Vector(P4[1]) - Vector(P4[0])).cross(Vector(P4[3]) - Vector(P4[0]))
            if nrm.x * (a[0] + e[0]) + nrm.z * (a[2] + e[2]) < 0: P4 = [P4[1], P4[0], P4[3], P4[2]]
            quad(S, 'flat', P4[0], P4[1], P4[2], P4[3], lin(0x3a4448))
            under = [a2, b2, c2, e2]
            if (Vector(under[1]) - Vector(under[0])).cross(Vector(under[3]) - Vector(under[0])).y > 0: under = [under[3], under[2], under[1], under[0]]
            quad(S, 'woodH', under[0], under[1], under[2], under[3], lin(0xe6e0d0, 0.8), uv=((0, 0), (0.8, 0), (0.8, 0.5), (0, 0.5)))
        n = max(4, round(math.hypot(sd[3][0] - sd[2][0], sd[3][1] - sd[2][1]) / 0.6))       # the tails of the rafters
        for k in range(1, n):
            s = k / n
            p, q = pt(sd, s, 1.0, edge + 0.02), pt(sd, s, 0.62, edge + 0.1)
            if si < 2: bar(S, 'woodH', (p[0] - 0.045, min(p[1], q[1]) - 0.1, min(p[2], q[2])), (p[0] + 0.045, min(p[1], q[1]) - 0.005, max(p[2], q[2])), wood)
            else: bar(S, 'woodH', (min(p[0], q[0]), min(p[1], q[1]) - 0.1, p[2] - 0.045), (max(p[0], q[0]), min(p[1], q[1]) - 0.005, p[2] + 0.045), wood)
    for sd in sides[:2]:                                                       # the hips, each ending in a tile turned up
        for s in (0.0, 1.0):
            P = [Vector(pt(sd, s, j / NT)) for j in range(NT + 1)]
            for p0, p1 in zip(P, P[1:]):
                dx, dz = p1.x - p0.x, p1.z - p0.z
                l2 = math.hypot(dx, dz) or 1.0
                ex, ez = -dz / l2 * 0.11, dx / l2 * 0.11
                prism(T_, 'flat', [(p0.x - ex, p0.y - 0.03, p0.z - ez), (p0.x + ex, p0.y - 0.03, p0.z + ez), (p1.x + ex, p1.y - 0.03, p1.z + ez), (p1.x - ex, p1.y - 0.03, p1.z - ez),
                                   (p0.x - ex, p0.y + 0.18, p0.z - ez), (p0.x + ex, p0.y + 0.18, p0.z + ez), (p1.x + ex, p1.y + 0.18, p1.z + ez), (p1.x - ex, p1.y + 0.18, p1.z - ez)], dark)
            e = P[-1]
            bar(T_, 'flat', (e.x - 0.17, e.y + 0.05, e.z - 0.17), (e.x + 0.17, e.y + 0.42, e.z + 0.17), dark)
    if top and ridge > 0.1:
        bar(T_, 'flat', (-rxr - 0.1, y + h - 0.04, -0.2), (rxr + 0.1, y + h + 0.3, 0.2), dark)
        bar(T_, 'flat', (-rxr - 0.2, y + h + 0.3, -0.26), (rxr + 0.2, y + h + 0.4, 0.26), lin(0x343c40))
        for s in (-1, 1): bar(T_, 'flat', (s * (rxr + 0.12) - 0.14, y + h - 0.1, -0.3), (s * (rxr + 0.12) + 0.14, y + h + 0.62, 0.3), dark)


def fish(S, x, y, sx):
    """The gilded fish at one end of the ridge: its head on the ridge, its body rising, its tail spread at the top."""
    g = lin(GOLD)
    P = cr([(x, y + 0.05, 0), (x + sx * 0.12, y + 0.4, 0), (x + sx * 0.06, y + 0.8, 0), (x - sx * 0.12, y + 1.08, 0)], 4)
    rad = [(0.2, 0.26), (0.21, 0.27), (0.21, 0.26), (0.2, 0.25), (0.19, 0.23), (0.17, 0.2), (0.15, 0.17), (0.13, 0.15), (0.11, 0.12), (0.09, 0.1), (0.07, 0.08), (0.05, 0.06), (0.04, 0.04)]
    tube(S, P, rad, segs=8, up=(0, 0, 1), col=lambda i, k, p: tuple(v * (1.0 if i % 2 else 0.7) for v in g), mat='metal')
    e = P[-1]
    for a in (-0.5, 0.0, 0.5):
        blade(S, [(0.0, 0.0), (0.14, 0.34), (0.0, 0.42), (-0.14, 0.34)], lambda u, v, t: (e.x + t - sx * 0.05, e.y + v * math.cos(a) - 0.04, u + v * math.sin(a)), 0.06, 0.03, g, g, mat='metal')
    for sz in (-1, 1):
        ball(S, (x + sx * 0.02, y + 0.2, sz * 0.2), (0.07, 0.07, 0.05), lin(0x15120f), 'metal', segs=6, rings=4)
        blade(S, [(0.0, 0.0), (0.2, 0.1), (0.24, 0.24), (0.05, 0.2)], lambda u, v, t: (x + sx * (0.1 + v * 0.3), y + 0.42 + u * 0.2 + v * 0.5, sz * (0.2 + u * 0.7) + t), 0.04, 0.02, g, g, mat='metal')


def castle():
    S, T_ = Soup(), Soup(); T_.plain = S
    st, wh, bk, tl = lin(STONE), lin(WHITE), lin(BLACK), lin(TILE)
    Y0, TOP = 1.5, 13.0
    # ---- the base: walls of great stones that lean in, steeper towards the top; long stones laid crosswise up the corners
    half = lambda f: 6.5 + 1.9 * (1 - f) ** 1.35
    NV, NH = 9, 8
    for (ux, uz, nx, nz) in ((1, 0, 0, 1), (0, -1, 1, 0), (-1, 0, 0, -1), (0, 1, -1, 0)):
        V, F, FU = [], [], []
        for j in range(NV + 1):
            f = j / NV; hw = half(f)
            for i in range(NH + 1):
                s = -1 + 2 * i / NH
                V.append((ux * s * hw + nx * hw, Y0 + (TOP - Y0) * f, uz * s * hw + nz * hw))
        for j in range(NV):
            for i in range(NH):
                a = j * (NH + 1) + i
                F.append((a, a + 1, a + NH + 2, a + NH + 1)); FU.append([(i / NH * 2.25, j / NV * 3.5), ((i + 1) / NH * 2.25, j / NV * 3.5), ((i + 1) / NH * 2.25, (j + 1) / NV * 3.5), (i / NH * 2.25, (j + 1) / NV * 3.5)])
        S.add(V, F, tint=lambda p: tuple(v * (0.78 + 0.22 * min(1.0, (p[1] - Y0) / 3.0)) for v in st), mat='stone', uv=FU, auto=False)
    NC = 13
    for (cx, cz) in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        for k in range(NC):
            f0, f1 = k / NC, (k + 1) / NC
            h0, h1 = half(f0) + 0.07, half(f1) + 0.07
            y0, y1 = Y0 + (TOP - Y0) * f0 + 0.03, Y0 + (TOP - Y0) * f1 - 0.03
            lx, lz = (2.3, 1.0) if k % 2 else (1.0, 2.3)
            c = lin(STONE, 1.12 + 0.12 * ((k * 7) % 5) / 5)
            prism(T_, 'stone', [(cx * (h0 - lx), y0, cz * (h0 - lz)), (cx * h0, y0, cz * (h0 - lz)), (cx * h0, y0, cz * h0), (cx * (h0 - lx), y0, cz * h0),
                                (cx * (h1 - lx), y1, cz * (h1 - lz)), (cx * h1, y1, cz * (h1 - lz)), (cx * h1, y1, cz * h1), (cx * (h1 - lx), y1, cz * h1)], c)
    face(S, 'stone', (-6.5, TOP, 6.5), (13, 0, 0), (0, 0, -13), lin(STONE, 0.9), tile=3.0, step=2.2)                    # the platform
    # ---- the low wall round the top, open at the back: plaster on a dark board, a coping of tile
    for (lx, lz, w, d) in ((0, 6.1, 12.6, 0.4), (-6.1, 0, 0.4, 12.6), (6.1, 0, 0.4, 12.6), (-4.0, -6.1, 4.6, 0.4), (4.0, -6.1, 4.6, 0.4)):
        bar(T_, 'plaster', (lx - w / 2, TOP, lz - d / 2), (lx + w / 2, TOP + 1.15, lz + d / 2), wh)
        bar(T_, 'woodH', (lx - w / 2 - 0.02, TOP, lz - d / 2 - 0.02), (lx + w / 2 + 0.02, TOP + 0.3, lz + d / 2 + 0.02), bk)
        if w > d:
            for sz in (-1, 1): prism(T_, 'kawara', [(lx - w / 2 - 0.15, TOP + 1.13, lz), (lx + w / 2 + 0.15, TOP + 1.13, lz), (lx + w / 2 + 0.15, TOP + 1.13, lz + sz * 0.42), (lx - w / 2 - 0.15, TOP + 1.13, lz + sz * 0.42),
                                                    (lx - w / 2 - 0.15, TOP + 1.42, lz), (lx + w / 2 + 0.15, TOP + 1.42, lz), (lx + w / 2 + 0.15, TOP + 1.2, lz + sz * 0.42), (lx - w / 2 - 0.15, TOP + 1.2, lz + sz * 0.42)], tl)
            bar(T_, 'flat', (lx - w / 2 - 0.17, TOP + 1.38, lz - 0.07), (lx + w / 2 + 0.17, TOP + 1.5, lz + 0.07), lin(0x2a3034))
        else:
            for sx in (-1, 1): prism(T_, 'kawara', [(lx, TOP + 1.13, lz - d / 2 - 0.15), (lx + sx * 0.42, TOP + 1.13, lz - d / 2 - 0.15), (lx + sx * 0.42, TOP + 1.13, lz + d / 2 + 0.15), (lx, TOP + 1.13, lz + d / 2 + 0.15),
                                                    (lx, TOP + 1.42, lz - d / 2 - 0.15), (lx + sx * 0.42, TOP + 1.2, lz - d / 2 - 0.15), (lx + sx * 0.42, TOP + 1.2, lz + d / 2 + 0.15), (lx, TOP + 1.42, lz + d / 2 + 0.15)], tl)
            bar(T_, 'flat', (lx - 0.07, TOP + 1.38, lz - d / 2 - 0.17), (lx + 0.07, TOP + 1.5, lz + d / 2 + 0.17), lin(0x2a3034))
    for sx in (-1, 1):                                                         # the gate at the back: two posts and a beam
        bar(T_, 'wood', (sx * 1.7 - 0.16, TOP, -6.3), (sx * 1.7 + 0.16, TOP + 2.7, -5.9), bk)
    bar(T_, 'woodH', (-2.2, TOP + 2.35, -6.28), (2.2, TOP + 2.6, -5.92), bk)
    bar(T_, 'woodH', (-2.4, TOP + 2.7, -6.34), (2.4, TOP + 2.82, -5.86), lin(0x3a2a20))
    # ---- the keep: three storeys, each smaller than the one below, its roof round the foot of the next
    y, w, d = TOP, 9.4, 8.0
    storeys = [(3.6, 1.7), (3.1, 1.45), (2.8, 1.35)]
    for i, (h, rh) in enumerate(storeys):
        last = i == len(storeys) - 1
        hw, hd = w / 2, d / 2
        bh = h * 0.38                                                           # the height of the black boards
        for (og, right, out, width) in (((-hw, y, hd), (1, 0, 0), (0, 0, 1), w), ((hw, y, -hd), (-1, 0, 0), (0, 0, -1), w), ((hw, y, hd), (0, 0, -1), (1, 0, 0), d), ((-hw, y, -hd), (0, 0, 1), (-1, 0, 0), d)):
            og, right, out = Vector(og), Vector(right), Vector(out)
            face(S, 'plaster', og + Vector((0, bh, 0)), right * width, (0, h - bh, 0), wh, tile=3.0, step=1.3)
            face(S, 'woodH', og + out * 0.05, right * width, (0, bh, 0), bk, tile=2.0, step=1.3)
            P = lambda a, yy, o: tuple(og + right * a + out * o + Vector((0, yy, 0)))
            def beam(a0, a1, y0, y1, o0, o1, mat, col):
                p, q = P(a0, y0, o0), P(a1, y1, o1)
                bar(T_ if min(abs(p[k] - q[k]) for k in range(3)) >= 0.06 else S, mat, p, q, col)
            beam(-0.06, width + 0.06, bh - 0.06, bh + 0.08, 0.0, 0.1, 'woodH', bk)                # the rail over the boards, a beam under the eaves, a sill on the stone
            beam(-0.06, width + 0.06, h - 0.3, h, 0.0, 0.09, 'woodH', bk)
            beam(-0.1, width + 0.1, 0.0, 0.16, 0.0, 0.12, 'woodH', lin(0x1c1a18))
            nb = max(4, round(width / 0.5))
            for k in range(nb + 1):                                             # battens over the joints of the boards
                a = width * k / nb
                beam(a - 0.025, a + 0.025, 0.16, bh - 0.06, 0.05, 0.075, 'wood', lin(BLACK, 1.5))
            n = max(2, round(width / 2.2))
            for k in range(n):                                                  # windows: a dark opening behind upright bars, in a white frame
                a = (k + 0.5) * width / n
                if i == 0 and out.z < -0.5 and abs(a - width / 2) < 1.2: continue      # (the door is here)
                y0 = h * 0.5
                beam(a - 0.35, a + 0.35, y0, y0 + 0.8, 0.0, 0.012, 'flat', lin(0x100e0c))
                for b in (-0.21, -0.07, 0.07, 0.21): beam(a + b - 0.025, a + b + 0.025, y0, y0 + 0.8, 0.0, 0.05, 'wood', lin(0xd8d2c4))
                for (a0, a1, ya, yb) in ((a - 0.43, a - 0.35, y0 - 0.08, y0 + 0.88), (a + 0.35, a + 0.43, y0 - 0.08, y0 + 0.88), (a - 0.43, a + 0.43, y0 + 0.8, y0 + 0.9), (a - 0.47, a + 0.47, y0 - 0.1, y0)):
                    beam(a0, a1, ya, yb, 0.0, 0.07, 'wood', bk)
        for sx in (-1, 1):
            for sz in (-1, 1): bar(T_, 'wood', (sx * hw - 0.13, y, sz * hd - 0.13), (sx * hw + 0.13, y + h, sz * hd + 0.13), bk)       # corner posts
        if i == 0:                                                              # the door at the back: boards under iron, a small roof over it
            bar(T_, 'woodH', (-0.8, y, -hd - 0.14), (0.8, y + 2.2, -hd - 0.04), lin(0x3a2a1c))
            for yy in (0.4, 1.1, 1.8): bar(S, 'metal', (-0.82, y + yy, -hd - 0.165), (0.82, y + yy + 0.09, -hd - 0.14), lin(0x1c1c20))
            for sx in (-1, 1): bar(T_, 'wood', (sx * 0.95 - 0.1, y, -hd - 0.2), (sx * 0.95 + 0.1, y + 2.4, -hd), bk)
            bar(T_, 'woodH', (-1.2, y + 2.3, -hd - 0.22), (1.2, y + 2.5, -hd), bk)
            prism(T_, 'kawara', [(-1.5, y + 2.5, -hd - 0.9), (1.5, y + 2.5, -hd - 0.9), (1.5, y + 2.5, -hd), (-1.5, y + 2.5, -hd), (-1.5, y + 2.58, -hd - 0.9), (1.5, y + 2.58, -hd - 0.9), (1.5, y + 2.95, -hd), (-1.5, y + 2.95, -hd)], tl)
        rw, rd_ = w + 3.2, d + 3.2
        croof(S, T_, rw, rd_, rh, y + h, 0.4 if last else 0.02, 0.7, tl, top=last)
        if i == 0:                                                              # a gable on the roof, front and back: white under black barge boards, a gilt boss
            for s in (-1, 1):
                z0, z1, yb = s * (hd + 0.1), s * (hd + 2.1), y + h + 0.15
                for sx in (-1, 1):
                    A, Bp = (sx * 1.8, yb, 0), (0.0, yb + 1.5, 0)
                    P8 = [(sx * 1.8, yb, z0), (0.0, yb + 1.5, z0), (0.0, yb + 1.5, z1), (sx * 1.8, yb, z1), (sx * 1.8, yb + 0.16, z0), (0.0, yb + 1.66, z0), (0.0, yb + 1.66, z1), (sx * 1.8, yb + 0.16, z1)]
                    prism(T_, 'kawara', P8, tl)
                    zf = z1 + s * 0.02
                    prism(T_, 'wood', [(sx * 1.95, yb - 0.1, zf - 0.06), (0.0, yb + 1.52, zf - 0.06), (0.0, yb + 1.52, zf + 0.06), (sx * 1.95, yb - 0.1, zf + 0.06),
                                       (sx * 1.95, yb + 0.16, zf - 0.06), (0.0, yb + 1.78, zf - 0.06), (0.0, yb + 1.78, zf + 0.06), (sx * 1.95, yb + 0.16, zf + 0.06)], bk)
                S.add([(-1.6, yb + 0.1, z1 - s * 0.05), (1.6, yb + 0.1, z1 - s * 0.05), (0.0, yb + 1.45, z1 - s * 0.05)], [(0, 1, 2) if s > 0 else (1, 0, 2)], tint=wh, mat='plaster', uv=[[(0, 0), (1, 0), (0.5, 0.5)]], auto=False)
                ball(S, (0, yb + 1.25, z1 + s * 0.08), (0.2, 0.26, 0.05), lin(GOLD), 'metal', segs=8, rings=5)
                bar(T_, 'flat', (-0.12, yb + 1.6, min(z0, z1)), (0.12, yb + 1.82, max(z0, z1)), lin(0x2a3034))
        if last:
            for s in (-1, 1): fish(S, s * rw * 0.2, y + h + rh + 0.36, s)
        y += h + rh * 0.55; w *= 0.8; d *= 0.8
    return S, T_


def keep_top(H0=3.6, T=10.0):
    """The shaft of the keep above the masons' store, 7 m square: courses of ashlar, long and short stones up the corners,
    arrow loops, the holes the scaffold's beams sit in, and the merlons built so far."""
    S, T_ = Soup(), Soup(); T_.plain = S
    bar = block
    r = random.Random(11); C = 0xb5ad9c
    n = round((T - H0) / 0.4); ch = (T - H0) / n
    for k in range(n):
        j = 0.012 * (r.random() - 0.5)
        bar(T_, 'stone', (-3.5 - j, H0 + k * ch + 0.006, -3.5 - j), (3.5 + j, H0 + (k + 1) * ch - 0.006, 3.5 + j), lin(C, 0.9 + 0.2 * r.random()), seg=1.8, tile=2.0)
        for (cx, cz) in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
            lx, lz = (1.05, 0.5) if (k + (cx * cz > 0)) % 2 else (0.5, 1.05)
            bar(T_, 'stone', (cx * 3.55 - (lx if cx > 0 else 0), H0 + k * ch + 0.012, cz * 3.55 - (lz if cz > 0 else 0)), (cx * 3.55 + (0 if cx > 0 else lx), H0 + (k + 1) * ch - 0.012, cz * 3.55 + (0 if cz > 0 else lz)), lin(C, 1.12 + 0.1 * r.random()))
    bar(T_, 'stone', (-3.6, H0 - 0.02, -3.6), (3.6, H0 + 0.2, 3.6), lin(C, 1.1))                    # a course that stands out, below; another under the top
    bar(T_, 'stone', (-3.57, T - 0.26, -3.57), (3.57, T, 3.57), lin(C, 1.1))
    face(S, 'stone', (-3.5, T + 0.002, 3.5), (7, 0, 0), (0, 0, -7), lin(0xa8a294), tile=2.0, step=1.8)
    dk, fr = lin(0x0e0d0c), lin(C, 1.2)
    for (ux, uz, nx, nz) in ((1, 0, 0, 1), (0, -1, 1, 0), (-1, 0, 0, -1), (0, 1, -1, 0)):
        P = lambda a, yy, o: (ux * a + nx * (3.5 + o), yy, uz * a + nz * (3.5 + o))
        def blk(a0, a1, y0, y1, o0, o1, col, mat='stone'):
            p, q = P(a0, y0, o0), P(a1, y1, o1)
            bar(T_ if min(abs(p[k] - q[k]) for k in range(3)) >= 0.06 else S, mat, p, q, col)
        for (a, yy) in ((-1.2, 5.3), (1.3, 7.7)):                              # arrow loops, each with a foot widened for the crossbow
            blk(a - 0.07, a + 0.07, yy, yy + 1.2, 0.0, 0.02, dk, 'flat')
            blk(a - 0.2, a + 0.2, yy - 0.02, yy + 0.2, 0.0, 0.021, dk, 'flat')
            blk(a - 0.36, a - 0.2, yy - 0.1, yy + 1.3, 0.0, 0.07, fr); blk(a + 0.2, a + 0.36, yy - 0.1, yy + 1.3, 0.0, 0.07, fr)
            blk(a - 0.44, a + 0.44, yy + 1.3, yy + 1.52, 0.0, 0.08, fr); blk(a - 0.44, a + 0.44, yy - 0.3, yy - 0.1, 0.0, 0.09, fr)
        for yy in (4.5, 6.1, 7.7, 9.3):                                         # the holes of the scaffold
            for a in (-2.6, -0.9, 0.8, 2.5):
                if abs(yy - 7.7) < 0.1 and abs(a - 0.8) < 0.1: continue
                blk(a - 0.08, a + 0.08, yy, yy + 0.16, 0.0, 0.016, dk, 'flat')
    for i in range(1, 12):                                                      # the merlons, where the game has them: one is still missing
        a, s = i % 3, i // 3
        off = (a - 1) * 2.7
        cx, cz = (off, 3.2) if s == 0 else (off, -3.2) if s == 1 else (3.2, off) if s == 2 else (-3.2, off)
        w, d = (1.5, 0.6) if s < 2 else (0.6, 1.5)
        bar(T_, 'stone', (cx - w / 2, T, cz - d / 2), (cx + w / 2, T + 0.42, cz + d / 2), lin(C, 0.95 + 0.15 * r.random()))
        bar(T_, 'stone', (cx - w / 2 + 0.01, T + 0.42, cz - d / 2 + 0.01), (cx + w / 2 - 0.01, T + 0.84, cz + d / 2 - 0.01), lin(C, 0.95 + 0.15 * r.random()))
        bar(T_, 'stone', (cx - w / 2 - 0.04, T + 0.84, cz - d / 2 - 0.04), (cx + w / 2 + 0.04, T + 1.0, cz + d / 2 + 0.04), lin(C, 1.15))
    for (x, z, ry) in ((-2.3, 2.9, 0.2), (-2.0, 2.3, 1.1), (-2.9, 2.5, 0.6)):                         # stone waiting to be laid, where the last one will stand
        c, sn = math.cos(ry), math.sin(ry)
        pts = [(x + c * a - sn * b, T + yy, z + sn * a + c * b) for yy in (0.0, 0.28) for (a, b) in ((-0.35, -0.2), (0.35, -0.2), (0.35, 0.2), (-0.35, 0.2))]
        prism(T_, 'stone', pts, lin(0xc8c0ae, 0.9 + 0.2 * r.random()))
    return S, T_


def fan():
    """The wheel of the windmill about its hub, in the plane across z: eighteen sails of sheet iron between two rims, six spokes."""
    S, T_ = Soup(), Soup(); T_.plain = S
    sail, iron = lin(0xb8b0a0), lin(0x8a8478)
    N = 18
    for i in range(N):
        a = TAU * i / N; c, s = math.cos(a), math.sin(a)
        tw = 0.38                                                               # each sail is set at an angle to the wind
        def P(rad, t, z): return (c * rad - s * t, s * rad + c * t, z)
        pts = []
        for z0 in (0.0, 0.014):
            pts += [P(0.5, -0.07, z0 + 0.07 * tw), P(0.5, 0.07, z0 - 0.07 * tw), P(1.62, 0.2, z0 - 0.2 * tw), P(1.62, -0.2, z0 + 0.2 * tw)]
        prism(S, 'flat', pts, tuple(v * (0.85 + 0.3 * ((i * 7) % 5) / 5) for v in sail))
    for rad in (1.64, 0.5, 1.1):
        tube(S, [(math.cos(TAU * k / 28) * rad, math.sin(TAU * k / 28) * rad, 0.0) for k in range(29)], 0.028 if rad != 1.1 else 0.016, segs=5, up=(0, 0, 1), col=iron, caps=(False, False))
    for k in range(6):
        a = TAU * k / 6
        tube(S, [(0, 0, 0.05), (math.cos(a) * 1.64, math.sin(a) * 1.64, 0.0)], 0.018, segs=4, up=(0, 0, 1), col=iron)
    tube(S, [(0, 0, -0.12), (0, 0, 0.14)], [0.1, 0.07], segs=10, up=(0, 1, 0), col=lin(0x5a5248))
    return S, T_


def build_castle(): return [('castle', finish('castle', *castle(), ao=(1.4, 0.6)))]
def build_keep(): return [('keeptop', finish('keeptop', *keep_top(), ao=(1.0, 0.55)))]
def build_fan(): return [('fan', fin('fan', *fan(), bevel=0.011, ao=(0.3, 0.4)))]
