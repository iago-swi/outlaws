# What stands far off, and what grows underfoot.
#   Far off: the mesas round Dry Gulch, the hills round Kagemori and the great mountain behind its shrine. Each is made for a
#   radius of 1 and a height of 1 (a mesa: 1.35 with its cap), standing on the origin; the game stretches it (src/levels).
#   Underfoot: a bamboo culm with its knots, a tuft of grass, a flower, reeds, a fern. The game draws them thousands of
#   times, so each is a few dozen triangles. Grass, reeds and ferns carry no colour, only how high up the blade a point is
#   (0 at the root, 1 at the tip): the game colours them from root to tip in the chapter's greens (src/props.js).
import math, random
from mathutils import Vector, noise
from lib import Soup
from town import lin
from arms import fin

TAU = math.tau


def shell(S, pt, col, rings, segs, mat='flat', top=None):
    """A skin over rings of points: pt(j, k) -> point, col(j, k, p) -> colour; open below, closed above by a fan to `top`."""
    V, tint, F = [], {}, []
    for j in range(rings):
        for k in range(segs):
            p = tuple(pt(j, k)); V.append(p); tint[p] = col(j, k, p)
    for j in range(rings - 1):
        for k in range(segs):
            a = j * segs + k; b = j * segs + (k + 1) % segs
            F.append((a, b, b + segs, a + segs))
    if top is not None:
        p = tuple(top); V.append(p); tint[p] = col(rings, 0, p)
        for k in range(segs): F.append(((rings - 1) * segs + k, (rings - 1) * segs + (k + 1) % segs, len(V) - 1))
    S.add(V, F, tint=lambda p: tint[p], mat=mat)


# ---- far off -----------------------------------------------------------------------------------------------------------
BANDS = [0x9a4a2e, 0xb8623a, 0xc98a5a, 0xa85436, 0xd09a6a]


def mesa(seed, slim=1.0):
    """A mesa: a skirt of fallen rock, then cliffs in five beds of sandstone, each set back a little on the one below, fluted
    by the rain; a harder cap. Its outline has bays and headlands."""
    S = Soup(); segs = 60
    off = Vector((seed * 5.3, seed * 1.9, 0.0))
    plan = lambda a: 0.98 + 0.3 * noise.noise(Vector((math.cos(a) * 1.25, math.sin(a) * 1.25, 0)) + off) + 0.16 * abs(noise.noise(Vector((math.cos(a) * 3.1, math.sin(a) * 3.1, 3)) + off)) + 0.05 * math.sin(a * 5 + seed)
    # buttresses between the gullies the rain has cut, a different set in each bed
    flute = lambda a, y: 0.07 * abs(math.sin(a * 9 + 2.5 * noise.noise(Vector((math.cos(a) * 4, math.sin(a) * 4, round(y * 5))) + off) + round(y * 5) * 1.3)) - 0.035
    k = [1.0, 0.9, 0.86, 0.75, 0.71]
    tops = [0.44, 0.65, 0.93, 1.105, 1.35]
    rows = [(0.0, 1.64, -1), (0.1, 1.42, -1), (0.22, 1.2, -1), (0.31, 1.06, -1)]            # (height, radius, bed or -1 for the skirt)
    y0 = 0.31
    for i in range(5):
        rows += [(y0, k[i] * slim + 0.0, i), ((y0 + tops[i]) / 2, k[i] * slim * 0.99, i), (tops[i], k[i] * slim * 0.975, i)]
        y0 = tops[i]
    rows.append((1.35, k[4] * slim * 0.9, 5))
    talus, cap = lin(0x9a5a3a), lin(0xc99866)

    def pt(j, kk):
        y, r, bed = rows[j]; a = TAU * kk / segs
        rr = r * plan(a) * (1 + (flute(a, y) if bed >= 0 else 0.13 * noise.noise(Vector((math.cos(a) * 4.5, math.sin(a) * 4.5, y * 4)) + off)))
        return (math.cos(a) * rr, y, math.sin(a) * rr)

    def col(j, kk, p):
        if j >= len(rows): return cap
        y, r, bed = rows[j]; a = TAU * kk / segs
        if bed < 0: c = talus; q = 0.85 + 0.3 * noise.noise(Vector(p) * 6 + off)
        elif bed > 4: c = cap; q = 1.0
        else:
            c = lin(BANDS[bed]); q = 0.88 + 0.2 * noise.noise(Vector((p[1] * 30, seed, 0))) - 0.16 * max(0.0, noise.noise(Vector((math.cos(a) * 6, math.sin(a) * 6, 7)) + off))
        return tuple(min(1.0, v * q) for v in c)
    shell(S, pt, col, len(rows), segs, top=(0.0, 1.36, 0.0))
    return S


# The railway of Dry Gulch runs west into one of the mesas (the train comes out of it): that one is made in its place, at its
# size, and a tunnel is cut through its skirt and into the rock where the track goes. Origin: the mesa's middle (the game's
# x = -170, z = -60) at its foot; the track is the line z = +10, climbing over the dunes as the game lays it.
TRACK = [(-140, 3.6), (-150, 4.9), (-160, 5.5), (-170, 5.2), (-180, 4.0), (-190, 4.1)]      # the ground under the track: (the game's x, height)
Y0 = -0.11                                                                                    # the height the game puts the mesa's foot on


def mesa_tunnel():
    import bpy
    from lib import make_mesh, paint, shade
    from town import bar
    S = mesa(3, 0.8)
    S.f.append(tuple(range(60))); S.mat.append('flat'); S.uv.append(None)                    # closed underneath: a solid, to cut into
    c, s = math.cos(0.6), math.sin(0.6)

    def place(p):
        x, y, z = p[0] * 22, p[1] * 38, p[2] * 18
        return (x * c + z * s, y, -x * s + z * c)
    S.v = [place(p) for p in S.v]
    ob = make_mesh('mesa.tunnel', S, smooth_angle=25.0); paint(ob, S)
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')

    def floor(X):                                              # the ground under the track at the model's x
        gx = X - 170
        for (xa, ha), (xb, hb) in zip(TRACK, TRACK[1:]):
            if xb <= gx <= xa: return ha + (hb - ha) * (xa - gx) / (xa - xb) - Y0
        return (TRACK[0][1] if gx > TRACK[0][0] else TRACK[-1][1]) - Y0
    LO, HI, ZT, HW, END = 3.1, 11.3, 10.0, 2.3, -20.0          # the bore: from under the track to above the engine's stack; it ends inside the rock
    mouth = None
    X = 60.0
    while X > END:                                             # where, coming from the east, the rock first stands higher than the bore
        ok, loc, nrm, idx = ob.ray_cast((X, -ZT, 200.0), (0, 0, -1))
        if ok and loc.z >= HI: mouth = X; break
        X -= 0.25
    me = bpy.data.meshes.new('bore')
    P = [(x, -z, y) for y in (LO, HI) for (x, z) in ((END, ZT - HW), (62.0, ZT - HW), (62.0, ZT + HW), (END, ZT + HW))]
    me.from_pydata(P, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); me.update()
    me.materials.append(bpy.data.materials.get('flat'))
    col = me.color_attributes.new(name='Col', type='FLOAT_COLOR', domain='POINT')
    for d in col.data: d.color = (0.035, 0.025, 0.02, 1.0)      # the dark of the tunnel
    cutter = bpy.data.objects.new('bore', me); bpy.context.scene.collection.objects.link(cutter)
    mod = ob.modifiers.new('cut', 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.object = cutter; mod.solver = 'EXACT'
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier='cut')
    bpy.data.objects.remove(cutter)
    m0 = mouth or 24.0                                          # inside, the rock goes dark: from the mouth inward, within a few metres
    cd = ob.data.color_attributes['Col'].data
    for v in ob.data.vertices:
        X, Zg, Y = v.co.x, -v.co.y, v.co.z
        if X < m0 + 1.0 and abs(Zg - ZT) <= HW + 0.02 and LO - 0.02 <= Y <= HI + 0.02:
            k = max(0.06, min(1.0, 1.0 - (m0 + 1.0 - X) / 5.0))
            q = cd[v.index].color; cd[v.index].color = (q[0] * k, q[1] * k, q[2] * k, 1.0)
    # timber sets at the mouth and in the cutting before it
    T_ = Soup(); wd = lin(0x5a4030)
    for i, X in enumerate([(mouth or 24.0) + 0.5 + k * 3.6 for k in range(3)]):
        f = floor(X) - 0.2
        for sz in (-1, 1): bar(T_, 'wood', (X - 0.2, f, ZT + sz * 2.02 - 0.2), (X + 0.2, f + 5.3, ZT + sz * 2.02 + 0.2), wd)
        bar(T_, 'wood', (X - 0.24, f + 5.3, ZT - 2.5), (X + 0.24, f + 5.72, ZT + 2.5), lin(0x4a3424))
        if i == 0: bar(T_, 'wood', (X - 0.06, f + 5.72, ZT - 2.3), (X + 0.06, f + 6.5, ZT + 2.3), lin(0x6a4a30))       # a board over the mouth
    fr = make_mesh('mesa.tunnelFrames', T_, smooth_angle=30.0); paint(fr, T_)
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); fr.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.join()
    shade(ob, dist=9.0, strength=0.55, samples=40, eps=0.03)
    print('TUNNEL mouth at', mouth, 'triangles', sum(len(p.vertices) - 2 for p in ob.data.polygons), flush=True)
    return ob


def hill(seed):
    """A wooded hill seen from afar: ridges run down from its top, hollows between them. White, the game gives the colour."""
    S = Soup(); segs, rings = 30, 11
    off = Vector((seed * 3.7, 0, seed * 1.3))

    def pt(j, k):
        rho = 1 - j / rings; a = TAU * k / segs
        d = Vector((math.cos(a), math.sin(a), 0))
        ridge = abs(noise.noise(d * 2.2 + off))
        rr = rho * (1 + 0.18 * noise.noise(d * 1.4 + off * 2))
        y = (1 - rho) ** 1.2 * (0.82 + 0.3 * ridge) + 0.1 * rho * (1 - rho) * 4 * (ridge - 0.3)
        return (math.cos(a) * rr, y, math.sin(a) * rr)

    def col(j, k, p):
        a = TAU * k / segs
        q = 0.78 + 0.5 * abs(noise.noise(Vector((math.cos(a), math.sin(a), 0)) * 2.2 + off)) + 0.12 * (j / rings)
        return (min(1.0, q), min(1.0, q), min(1.0, q))
    shell(S, pt, col, rings, segs, top=(0.0, 1.0, 0.0))
    return S


def volcano():
    """The great mountain: a long sweep up to a steep head with its crater, gullies down its flanks, and snow that reaches
    further down where the gullies hold it."""
    S = Soup(); segs, rings = 72, 26
    rock, scree, snow = lin(0x2e3a52), lin(0x4a5670), lin(0xf0e8ee)
    gully = lambda a: abs(noise.noise(Vector((math.cos(a) * 3.3, math.sin(a) * 3.3, 1.7))))

    def pt(j, k):
        rho = 1 - j / (rings - 1) * 0.955; a = TAU * k / segs
        g = gully(a)
        y = (1 - rho) ** 2.1 * 0.96 + 0.04 * (1 - rho) - 0.05 * rho * (1 - rho) * 4 * (0.5 - g)
        if j == rings - 1: y -= 0.012
        rr = rho * (1 + 0.05 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, 0))))
        return (math.cos(a) * rr, y, math.sin(a) * rr)

    def col(j, k, p):
        if j >= rings: return tuple(v * 0.55 for v in snow)
        a = TAU * k / segs; y = p[1]
        line = 0.6 - 0.16 * (0.5 - gully(a)) * 2 + 0.05 * noise.noise(Vector((math.cos(a) * 9, math.sin(a) * 9, 0)))
        t = min(1.0, max(0.0, (y - line) / 0.05))
        base = tuple(rock[i] + (scree[i] - rock[i]) * min(1.0, y * 1.6) for i in range(3))
        q = 0.9 + 0.25 * gully(a)
        return tuple(min(1.0, (base[i] * (1 - t) + snow[i] * t) * q) for i in range(3))
    shell(S, pt, col, rings, segs, top=(0.0, 0.93, 0.0))
    return S


# ---- underfoot ---------------------------------------------------------------------------------------------------------
def culm(H=13.0, segs=5, knots=4, V14=14.0):
    """A bamboo culm 13 m high like the game's (which paints it with the same picture of a knot, fourteen to its height): it
    tapers, bows a little, and its lower knots stand out."""
    S = Soup()
    step = H / V14
    ys = [0.0]
    for i in range(1, knots + 1):
        y = i * step + 0.03 * step
        ys += [y - 0.05, y, y + 0.05]
    for i in range(1, 6): ys.append(knots * step + (H - knots * step) * i / 5)
    V, F, UV = [], [], []
    for j, y in enumerate(ys):
        f = y / H
        r = 0.085 - 0.025 * f
        if j > 0 and j <= knots * 3 and (j - 1) % 3 == 1: r *= 1.16                    # the knot
        bow = 0.3 * f * f
        for k in range(segs + 1):
            a = TAU * k / segs
            V.append((math.cos(a) * r + bow, y, math.sin(a) * r))
    n = segs + 1
    for j in range(len(ys) - 1):
        for k in range(segs):
            a = j * n + k
            F.append((a, a + 1, a + n + 1, a + n))
            UV.append([(k / segs, ys[j] / H * V14), ((k + 1) / segs, ys[j] / H * V14), ((k + 1) / segs, ys[j + 1] / H * V14), (k / segs, ys[j + 1] / H * V14)])
    S.add(V, F, tint=(1, 1, 1), mat='flat', uv=UV)
    return S


def blades(S, n, h0, h1, lean, w, seed, segs=2, r0=0.05):
    """n blades of grass round the origin; a point's colour is how far up the blade it is."""
    r = random.Random(seed)
    for i in range(n):
        a = TAU * i / n + r.random() * 0.7
        h = h0 + (h1 - h0) * r.random(); ln = lean * (0.5 + r.random())
        dx, dz = math.cos(a), math.sin(a); px, pz = -dz * w, dx * w
        ox, oz = dx * r0, dz * r0
        V, tint = [], {}
        for s in range(segs + 1):
            t = s / segs
            cx, cz, y = ox + dx * ln * h * t * t, oz + dz * ln * h * t * t, h * t * (1 - 0.18 * ln * t)
            ww = (1 - t) * 0.85 + 0.15 if s < segs else 0.0
            pts = [(cx - px * ww, y, cz - pz * ww), (cx + px * ww, y, cz + pz * ww)] if s < segs else [(cx, y, cz)]
            for p in pts: V.append(p); tint[p] = (t, t, t)
        F = []
        for s in range(segs - 1): F.append((s * 2, s * 2 + 1, s * 2 + 3, s * 2 + 2))
        F.append(((segs - 1) * 2, (segs - 1) * 2 + 1, segs * 2))
        S.add(V, F, tint=lambda p: tint[p], mat='flat', auto=False)


def tuft():
    S = Soup(); blades(S, 9, 0.55, 1.0, 0.42, 0.05, 3); return S


def reed():
    """A clump of reeds a metre and a half high, two of them in seed."""
    S = Soup(); blades(S, 8, 1.0, 1.5, 0.2, 0.035, 5, segs=3, r0=0.09)
    for (x, z, h) in ((0.04, 0.02, 1.45), (-0.06, 0.05, 1.3)):
        V = [(x - 0.03, h - 0.24, z), (x + 0.03, h - 0.24, z), (x + 0.03, h, z), (x - 0.03, h, z), (x, h - 0.24, z - 0.03), (x, h - 0.24, z + 0.03), (x, h, z + 0.03), (x, h, z - 0.03)]
        S.add(V, [(0, 1, 2, 3), (4, 5, 6, 7)], tint=(0.0, 0.0, 0.0), mat='flat', auto=False)        # (0 = the root's colour: the game makes these brown)
    return S


def fern():
    """A fern: fronds that rise and arch over, their edges cut."""
    S = Soup(); r = random.Random(4)
    for i in range(7):
        a = TAU * i / 7 + r.random() * 0.5; L = 0.75 + r.random() * 0.35
        dx, dz = math.cos(a), math.sin(a); px, pz = -dz, dx
        V, tint = [], {}
        n = 5
        for s in range(n + 1):
            t = s / n
            d = L * t; y = 0.55 * math.sin(t * 2.2) * L
            w = 0.16 * math.sin(min(1.0, t * 1.15) * math.pi) * (1.0 if s % 2 else 0.72) + 0.012
            for sg in (-1, 1):
                p = (dx * d + px * w * sg, y - 0.05 * abs(sg) * (1 if s % 2 else 0), dz * d + pz * w * sg)
                V.append(p); tint[p] = (0.35 + 0.65 * t, 0.35 + 0.65 * t, 0.35 + 0.65 * t)
        F = [(s * 2, s * 2 + 1, s * 2 + 3, s * 2 + 2) for s in range(n)]
        S.add(V, F, tint=lambda p: tint[p], mat='flat', auto=False)
    return S


def flower():
    """A flower of the meadow 32 cm high: six petals round a yellow heart on its stalk. White: the game gives the colour."""
    S = Soup()
    st = lin(0x2a5a1c)
    S.add([(-0.008, 0, 0), (0.008, 0, 0), (0.008, 0.3, 0.012), (-0.008, 0.3, 0.012), (0, 0, -0.008), (0, 0, 0.008), (0, 0.3, 0.02), (0, 0.3, 0.004)], [(0, 1, 2, 3), (4, 5, 6, 7)], tint=st, mat='flat', auto=False)
    S.add([(0.0, 0.12, 0.0), (0.07, 0.17, 0.02), (0.02, 0.15, 0.05)], [(0, 1, 2)], tint=st, mat='flat', auto=False)
    c = (0.0, 0.31, 0.012)
    for i in range(6):
        a0, a1, am = TAU * (i - 0.32) / 6, TAU * (i + 0.32) / 6, TAU * i / 6
        S.add([c, (c[0] + math.cos(a0) * 0.05, c[1] + 0.012, c[2] + math.sin(a0) * 0.05), (c[0] + math.cos(am) * 0.075, c[1] + 0.004, c[2] + math.sin(am) * 0.075), (c[0] + math.cos(a1) * 0.05, c[1] + 0.012, c[2] + math.sin(a1) * 0.05)],
              [(0, 1, 2, 3)], tint=(1, 1, 1), mat='flat', auto=False)
    S.add([(c[0] + math.cos(TAU * k / 5) * 0.02, c[1] + 0.02, c[2] + math.sin(TAU * k / 5) * 0.02) for k in range(5)], [(0, 1, 2, 3, 4)], tint=lin(0xf0c020), mat='flat', auto=False)
    return S


def build():
    out = []
    for name, S in (('mesa0', mesa(1)), ('mesa1', mesa(2)), ('mesa2', mesa(3, 0.8))): out.append((name, fin(name, S, angle=25.0, ao=(0.4, 0.5))))
    out.append(('mesa.tunnel', mesa_tunnel()))
    for i in range(3): out.append(('hill%d' % i, fin('hill%d' % i, hill(i + 1), angle=40.0, ao=(0.5, 0.45))))
    out.append(('volcano', fin('volcano', volcano(), angle=40.0, ao=(0.25, 0.45))))
    out.append(('culm', fin('culm', culm(), angle=60.0, ao=(0.01, 0.0))))
    for name, S in (('tuft', tuft()), ('reed', reed()), ('fern', fern()), ('flower', flower())): out.append((name, fin(name, S, angle=60.0, ao=(0.01, 0.0))))
    return out
