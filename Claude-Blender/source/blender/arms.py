# The hands and the weapons, as the player sees them and as the figures carry them.
# Each is modelled in the very space the game builds its own in (src/player.js: the hand that grips a handle, the forearm,
# the revolver with its drum and hammer, ...), in game coordinates: x to the right, y up, -z away from the eye. The game
# swaps its shapes for these and moves them as before.
# Colours the game chooses (skin, sleeve, cuff) are left white here and named in the material: 'flat@sleeve'.
import bpy, math, random
from mathutils import Vector
from lib import Soup, make_mesh, paint, shade, ellipsoid
from town import lin, bar

TAU = math.tau
STEEL, BLUED, PALE, BRASS, WALNUT = 0xc9ced6, 0x34373e, 0x6c727c, 0xc9a050, 0x5a3418


def cr(pts, n=8):
    """Points along a smooth curve through pts, n to each span."""
    P = [Vector(p) for p in pts]; out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for s in range(n):
            t = s / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1])
    return out


def tube(S, path, rad, segs=10, n=2.0, up=(0, 1, 0), col=(1, 1, 1), mat='flat', caps=(True, True)):
    """A skin along a path. rad: one radius, a pair (across, towards `up`), or a list with one of either per point.
    col: a colour or a function (i, k, p) -> colour (i: the point of the path, k: the place round the section)."""
    P = [Vector(p) for p in path]; N = len(P)
    R = []
    for i in range(N):
        r = rad[i] if isinstance(rad, list) else rad
        R.append((r, r) if isinstance(r, (int, float)) else (r[0], r[1]))
    upv = Vector(up).normalized(); prev = None
    verts, tints = [], {}
    for i in range(N):
        t = (P[min(i + 1, N - 1)] - P[max(i - 1, 0)]).normalized()
        u = t.cross(upv)
        if u.length < 1e-4: u = prev.copy() if prev is not None else t.orthogonal()
        u.normalize(); v = u.cross(t).normalized(); prev = u
        for k in range(segs):
            a = TAU * k / segs; cs, sn = math.cos(a), math.sin(a)
            p = tuple(P[i] + u * (math.copysign(abs(cs) ** (2 / n), cs) * R[i][0]) + v * (math.copysign(abs(sn) ** (2 / n), sn) * R[i][1]))
            verts.append(p); tints[p] = col(i, k, p) if callable(col) else col
    faces = []
    for i in range(N - 1):
        for k in range(segs):
            a = i * segs + k; b = i * segs + (k + 1) % segs
            faces.append((a, b, b + segs, a + segs))
    if caps[0] and max(R[0]) > 1e-5: faces.append(tuple(k for k in reversed(range(segs))))
    if caps[1] and max(R[-1]) > 1e-5: faces.append(tuple((N - 1) * segs + k for k in range(segs)))
    S.add(verts, faces, tint=lambda p: tints[p], mat=mat)


def ball(S, c, r, col, mat='flat', rot=(0, 0, 0), segs=10, rings=7):
    v, f = ellipsoid(c, r if isinstance(r, (tuple, list)) else (r, r, r), rot, segs, rings)
    S.add(v, f, tint=col, mat=mat)


def blade(S, outline, to3, t, inset, col, edge, mat='metal'):
    """A flat piece of steel: its outline (in order), thick t in the middle and ground to an edge all round over `inset`."""
    n = len(outline); O = [Vector((a, b)) for a, b in outline]
    area = sum(O[i].x * O[(i + 1) % n].y - O[(i + 1) % n].x * O[i].y for i in range(n))
    sg = 1 if area > 0 else -1
    inner = []
    for i in range(n):
        e0 = (O[i] - O[i - 1]).normalized(); e1 = (O[(i + 1) % n] - O[i]).normalized()
        n0 = Vector((-e0.y, e0.x)) * sg; n1 = Vector((-e1.y, e1.x)) * sg
        m = n0 + n1
        m = (m.normalized() / max(0.4, m.normalized().dot(n0))) if m.length > 1e-6 else n0
        inner.append(O[i] + m * inset)
    verts = [tuple(to3(p.x, p.y, 0.0)) for p in O] + [tuple(to3(p.x, p.y, t / 2)) for p in inner] + [tuple(to3(p.x, p.y, -t / 2)) for p in inner]
    tints = {}
    for i, p in enumerate(verts): tints[p] = edge if i < n else col
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i)); faces.append((j, i, 2 * n + i, 2 * n + j))
    faces.append(tuple(n + i for i in range(n))); faces.append(tuple(2 * n + i for i in reversed(range(n))))
    S.add(verts, faces, tint=lambda p: tints[p], mat=mat)


def curved_blade(S, y0, y1, w0, w1, t, sori, tip, body, edge, spine, mat='metal', rings=24):
    """A single-edged blade standing along y, its edge towards -z, bending back (+z) by `sori` at the point."""
    verts, tints, faces = [], {}, []
    for i in range(rings + 1):
        f = i / rings; y = y0 + (y1 - y0) * f
        w = w0 + (w1 - w0) * f
        zc = sori * f * f
        k = max(0.0, (1 - f) / tip) if f > 1 - tip else 1.0          # towards the point the edge comes up to the back
        zb = zc + w / 2; ze = zb - w * (k ** 0.6)
        zs = zb - (zb - ze) * 0.36
        tt = t * (0.3 + 0.7 * k)
        sec = [(0.0, y, zb + 0.0012 * k), (tt / 2, y, zb - 0.0008), (tt / 2 * 1.06, y, zs), (0.0, y, ze), (-tt / 2 * 1.06, y, zs), (-tt / 2, y, zb - 0.0008)]
        for p, c in zip(sec, (spine, spine, body, edge, body, spine)):
            verts.append(p); tints[p] = c
    for i in range(rings):
        for k in range(6):
            a = i * 6 + k; b = i * 6 + (k + 1) % 6
            faces.append((a, b, b + 6, a + 6))
    faces.append(tuple(reversed(range(6)))); faces.append(tuple(rings * 6 + k for k in range(6)))
    S.add(verts, faces, tint=lambda p: tints[p], mat=mat)


def straight_blade(S, y0, y1, w0, w1, t, point, fuller, body, edge, groove, mat='metal', rings=20):
    """A two-edged blade standing along y, its edges towards -z and +z, with a fuller down the middle of each face."""
    verts, tints, faces = [], {}, []
    for i in range(rings + 1):
        f = i / rings; y = y0 + (y1 - y0) * f
        w = (w0 + (w1 - w0) * f / (1 - point)) if f < 1 - point else w1 * max(0.02, (1 - f) / point)
        tt = t if f < 1 - point else t * (0.35 + 0.65 * (1 - f) / point)
        fx = tt * 0.2 if f < fuller else tt / 2 * 1.08
        sec = [(0.0, y, -w), (tt / 2, y, -w * 0.42), (fx, y, 0.0), (tt / 2, y, w * 0.42), (0.0, y, w), (-tt / 2, y, w * 0.42), (-fx, y, 0.0), (-tt / 2, y, -w * 0.42)]
        for p, c in zip(sec, (edge, body, groove if f < fuller else body, body, edge, body, groove if f < fuller else body, body)):
            verts.append(p); tints[p] = c
    for i in range(rings):
        for k in range(8):
            a = i * 8 + k; b = i * 8 + (k + 1) % 8
            faces.append((a, b, b + 8, a + 8))
    faces.append(tuple(reversed(range(8)))); faces.append(tuple(rings * 8 + k for k in range(8)))
    S.add(verts, faces, tint=lambda p: tints[p], mat=mat)


def put(dst, src, f=lambda p: p):
    """The shapes of src, moved by f, added to dst."""
    base = len(dst.v)
    for i, p in enumerate(src.v):
        dst.v.append(tuple(f(p))); dst.zone.append(src.zone[i]); dst.tint.append(src.tint[i]); dst.w.append(src.w[i]); dst.grp.append(src.grp[i]); dst.part.append(0)
    for k, fc in enumerate(src.f):
        dst.f.append(tuple(base + i for i in fc)); dst.mat.append(src.mat[k]); dst.uv.append(src.uv[k])


def fin(name, S, T_=None, bevel=0.0012, angle=35.0, ao=(0.05, 0.6)):
    """One object from the smooth shapes S and the edged ones T_ (bevelled, their normals weighted), with baked shade."""
    a = None
    if S.f: a = make_mesh(name, S, smooth_angle=angle); paint(a, S)
    if T_ is not None and T_.f:
        b = make_mesh(name + 'Trim', T_, smooth_angle=30.0); paint(b, T_)
        bpy.context.view_layer.objects.active = b
        mod = b.modifiers.new('Bevel', 'BEVEL'); mod.width = bevel; mod.segments = 1; mod.limit_method = 'ANGLE'; mod.angle_limit = math.radians(40)
        bpy.ops.object.modifier_apply(modifier='Bevel')
        b.data.shade_smooth()
        mod = b.modifiers.new('Normals', 'WEIGHTED_NORMAL'); mod.keep_sharp = False; mod.weight = 60; mod.mode = 'FACE_AREA'
        bpy.ops.object.modifier_apply(modifier='Normals')
        if a is None: a = b
        else:
            bpy.ops.object.select_all(action='DESELECT')
            a.select_set(True); b.select_set(True); bpy.context.view_layer.objects.active = a
            bpy.ops.object.join()
    shade(a, dist=ao[0], strength=ao[1], samples=40, eps=min(0.012, ao[0] * 0.08))
    return a


# ---- the hand and the forearm ----------------------------------------------------------------------------------------
def hand():
    """A right hand closed round an upright handle through the origin (the left one is this one turned over): the heel of
    the hand towards the eye (+z), the fingers round the far side, the thumb along the left."""
    S = Soup(); M = 'flat@skin'
    sk, dk, nail = (0.94, 0.94, 0.94), (0.74, 0.72, 0.72), (1.0, 0.93, 0.9)
    R = 0.0295
    for y, r, a1 in zip((0.033, 0.011, -0.0105, -0.031), (0.0098, 0.0104, 0.0100, 0.0088), (198, 208, 203, 192)):
        n = 13; pts, rad = [], []
        for i in range(n + 1):
            a = math.radians(-14 + (a1 + 14) * i / n)
            k = 1.0 if i < n - 1 else 0.8 if i == n - 1 else 0.5
            if i in (5, 9): k *= 1.06                                       # the joints
            pts.append((math.cos(a) * R, y, -math.sin(a) * R)); rad.append((r * 0.93 * k, r * 1.04 * k))
        tube(S, pts, rad, segs=8, mat=M, col=lambda i, k, p: dk if i in (4, 8) else sk)
        ball(S, (0.0305, y, 0.0045), (0.0085, 0.0108, 0.0095), sk, M, segs=8, rings=6)      # the knuckle
    # the back of the hand, from the knuckles to the wrist; the heel of the hand behind the handle; the wrist
    tube(S, [(0.034, 0.001, -0.006), (0.031, 0.0, 0.02), (0.0245, -0.007, 0.043), (0.019, -0.02, 0.058), (0.016, -0.03, 0.066), (0.0145, -0.036, 0.07)],
         [(0.012, 0.044), (0.0125, 0.043), (0.0135, 0.037), (0.0135, 0.03), (0.011, 0.022), (0.006, 0.012)], segs=12, n=2.5, mat=M, col=sk)      # (its end turns down towards the forearm and is rounded off)
    ball(S, (0.003, -0.004, 0.035), (0.027, 0.04, 0.021), sk, M, segs=12, rings=8)
    ball(S, (0.013, 0.031, 0.03), (0.02, 0.013, 0.022), sk, M, segs=10, rings=6)            # the web between thumb and forefinger
    # the thumb, lying along the left of the handle, with its nail
    tube(S, cr([(0.002, 0.014, 0.052), (-0.016, 0.026, 0.034), (-0.0275, 0.032, 0.012), (-0.031, 0.035, -0.012), (-0.0305, 0.035, -0.031)], 4),
         [(0.0135, 0.014)] * 4 + [(0.012, 0.0125)] * 4 + [(0.011, 0.0115)] * 4 + [(0.0105, 0.011)] * 3 + [(0.0085, 0.009), (0.005, 0.0055)], segs=10, mat=M,
         col=lambda i, k, p: dk if i in (8, 9) else sk)
    ball(S, (-0.0385, 0.0355, -0.022), (0.0025, 0.0062, 0.0085), nail, M, segs=8, rings=5)
    return S


def arm(L=0.36):
    """The forearm for a length L between elbow and wrist: it stands along y about the origin, the hand's end up. A sleeve
    with its folds, running on past the elbow so that its end is never seen; a cuff; the wrist."""
    S = Soup(); r = random.Random(4)
    ys, rad, pts = [], [], []
    y = -L / 2 - 0.16
    while y < L / 2 - 0.028:
        f = (y + L / 2 + 0.16) / (L + 0.13)
        base = 0.054 - 0.016 * f
        fold = 0.0026 * math.sin(y * 105 + 1.3) * (0.4 + 0.6 * abs(math.sin(y * 9)))
        pts.append((0.0016 * math.sin(y * 60), y, 0.0016 * math.cos(y * 47))); rad.append((base + fold, base * 0.96 + fold))
        y += 0.011
    pts.append((0, L / 2 - 0.026, 0)); rad.append((0.0375, 0.036))
    tube(S, pts, rad, segs=14, up=(0, 0, 1), mat='flat@sleeve', col=lambda i, k, p: tuple(0.86 + 0.14 * math.sin(p[1] * 105 + 1.3) * 0.5 + 0.07 for _ in range(3)))
    tube(S, [(0, L / 2 - 0.046, 0), (0, L / 2 - 0.042, 0), (0, L / 2 + 0.008, 0), (0, L / 2 + 0.012, 0), (0, L / 2 + 0.008, 0)], [(0.039, 0.0375), (0.042, 0.0405), (0.041, 0.0395), (0.039, 0.0375), (0.03, 0.028)],
         segs=14, up=(0, 0, 1), mat='flat@cuff', col=lambda i, k, p: (0.45, 0.45, 0.45) if i == 4 else (0.84, 0.84, 0.84) if i == 1 else (1, 1, 1), caps=(False, True))
    ball(S, (0.0405, L / 2 - 0.018, 0.004), (0.003, 0.0055, 0.0055), (0.5, 0.5, 0.5), 'flat@cuff', segs=8, rings=5)       # a button
    tube(S, [(0, L / 2 - 0.02, 0), (0, L / 2 + 0.03, 0), (0, L / 2 + 0.055, 0), (0, L / 2 + 0.064, 0)], [(0.0285, 0.0235), (0.028, 0.0225), (0.026, 0.0215), (0.018, 0.015)],
         segs=12, up=(0, 0, 1), mat='flat@skin', col=(0.94, 0.94, 0.94))
    return S


# ---- firearms ----------------------------------------------------------------------------------------------------------
def revolver():
    """A single-action revolver. Its drum and its hammer are things of their own, which the game turns."""
    S, T_ = Soup(), Soup()
    D, Lc, W, K = lin(BLUED), lin(PALE), lin(WALNUT), lin(0x08080a)
    tube(S, [(0, 0.03, -0.1), (0, 0.03, -0.296), (0, 0.03, -0.3)], [0.0136, 0.0126, 0.0118], segs=14, col=D, mat='metal')
    tube(S, [(0, 0.03, -0.3003), (0, 0.03, -0.3012)], 0.0066, segs=10, col=K, mat='metal')                       # the bore
    tube(S, [(0.0, 0.0105, -0.1), (0.0, 0.0105, -0.232), (0.0, 0.0105, -0.238)], [0.0062, 0.0062, 0.004], segs=8, col=D, mat='metal')      # the ejector's housing
    ball(S, (0.0, 0.0105, -0.24), 0.0052, Lc, 'metal', segs=8, rings=5)
    bar(T_, 'metal', (-0.0018, 0.041, -0.297), (0.0018, 0.056, -0.283), Lc)                                     # the front sight
    bar(T_, 'metal', (-0.0115, -0.013, -0.119), (0.0115, 0.052, -0.1), D)                                       # the frame: front, top strap, under the drum, the shield behind it
    bar(T_, 'metal', (-0.0065, 0.049, -0.119), (0.0065, 0.058, -0.012), D)
    bar(T_, 'metal', (-0.0095, -0.015, -0.119), (0.0095, -0.005, -0.02), D)
    tube(S, [(0, 0.022, -0.041), (0, 0.022, -0.038), (0, 0.022, -0.03), (0, 0.022, -0.026)], [0.027, 0.029, 0.029, 0.026], segs=18, col=D, mat='metal')
    bar(T_, 'metal', (-0.0095, -0.014, -0.04), (0.0095, 0.046, -0.01), D)
    bar(T_, 'metal', (-0.002, 0.056, -0.03), (0.002, 0.061, -0.014), Lc)                                        # the notch of the rear sight
    tube(S, cr([(0, -0.014, -0.098), (0, -0.037, -0.088), (0, -0.047, -0.058), (0, -0.038, -0.027), (0, -0.015, -0.019)], 4), (0.0042, 0.0022), segs=6, n=3.0, up=(1, 0, 0), col=Lc, mat='metal')
    tube(S, [(0, -0.014, -0.048), (0, -0.03, -0.052), (0, -0.036, -0.056)], [(0.002, 0.0035), (0.002, 0.003), (0.0018, 0.002)], segs=6, up=(1, 0, 0), col=Lc, mat='metal')      # the trigger
    # the grip: walnut between straps of steel, widening towards the butt
    path = [(0, -0.004, 0.011), (0, -0.04, 0.025), (0, -0.08, 0.041), (0, -0.116, 0.059)]
    tube(S, path, [(0.0145, 0.02), (0.0152, 0.0215), (0.0165, 0.0245), (0.0175, 0.027)], segs=14, n=2.6, up=(0, 0, -1), col=lambda i, k, p: tuple(v * (0.8 + 0.4 * abs(math.sin(p[1] * 260 + p[2] * 90))) for v in W), mat='flat')
    tube(S, path, [(0.0062, 0.0214), (0.0062, 0.023), (0.0062, 0.026), (0.0062, 0.0285)], segs=10, n=3.0, up=(0, 0, -1), col=D, mat='metal')
    ball(S, (0.0, -0.118, 0.06), (0.0135, 0.0035, 0.0235), D, 'metal', rot=(-0.35, 0, 0), segs=10, rings=5)
    for sx in (-1, 1): ball(S, (sx * 0.0162, -0.05, 0.03), (0.0018, 0.0045, 0.0045), lin(BRASS), 'metal', segs=8, rings=5)      # the screw of the grip
    return S, T_


def revolver_drum():
    """The drum about the origin, its axis along z, the muzzle's end at -z: six flutes, six chambers, six cartridges."""
    S = Soup(); D, K, Br = lin(PALE, 0.75), lin(0x060608), lin(0xc9a050)
    R, n = 0.0275, 36
    zs = [(-0.028, 0.0015, 1), (-0.0262, 0.0, 1), (-0.006, 0.0, 1), (0.003, 0.0, 0), (0.0262, 0.0, 0), (0.028, 0.0015, 0)]
    verts, faces = [], []
    for (z, inset, fl) in zs:
        for k in range(n):
            a = TAU * k / n
            r = R - inset - fl * 0.0048 * max(0.0, math.cos(3 * a)) ** 4 * (1 if abs(math.cos(3 * a)) > 0 else 0) * (1 if math.cos(3 * a) > 0 else 0)
            verts.append((math.cos(a) * r, math.sin(a) * r, z))
    for i in range(len(zs) - 1):
        for k in range(n):
            a = i * n + k; b = i * n + (k + 1) % n
            faces.append((a, b, b + n, a + n))
    faces.append(tuple(reversed(range(n)))); faces.append(tuple((len(zs) - 1) * n + k for k in range(n)))
    S.add(verts, faces, tint=D, mat='metal')
    for k in range(6):
        a = TAU * (k + 0.5) / 6; c, s = math.cos(a) * 0.0165, math.sin(a) * 0.0165
        tube(S, [(c, s, -0.0283), (c, s, -0.0288)], 0.0058, segs=10, up=(0, 1, 0), col=K, mat='metal')
        tube(S, [(c, s, 0.0281), (c, s, 0.0296)], 0.0068, segs=10, up=(0, 1, 0), col=Br, mat='metal')
    tube(S, [(0, 0, -0.03), (0, 0, 0.031)], 0.0045, segs=8, up=(0, 1, 0), col=D, mat='metal')
    return S, None


def revolver_hammer():
    S, T_ = Soup(), Soup(); Lc = lin(PALE)
    bar(T_, 'metal', (-0.0034, -0.006, -0.0055), (0.0034, 0.026, 0.0035), Lc)
    bar(T_, 'metal', (-0.0034, 0.02, 0.0), (0.0034, 0.0275, 0.016), Lc)
    bar(T_, 'metal', (-0.0038, 0.0265, 0.008), (0.0038, 0.03, 0.0175), lin(PALE, 0.7))       # the spur, cut for the thumb
    return S, T_


def carbine():
    """A lever-action carbine: an eight-sided barrel over its magazine, a steel receiver, walnut fore and aft."""
    S, T_ = Soup(), Soup()
    D, Lc, W, K = lin(0x2e3136), lin(0x5a5f68), lin(0x6a4426), lin(0x08080a)
    wood = lambda i, k, p: tuple(v * (0.82 + 0.3 * abs(math.sin(p[2] * 37 + p[1] * 160))) for v in W)
    tube(S, [(0, 0.022, -0.07), (0, 0.022, -0.93)], [0.0118, 0.0108], segs=8, col=D, mat='metal')
    tube(S, [(0, 0.022, -0.9303), (0, 0.022, -0.9312)], 0.0058, segs=8, col=K, mat='metal')
    tube(S, [(0, 0.0005, -0.07), (0, 0.0005, -0.9), (0, 0.0005, -0.906)], [0.0086, 0.0086, 0.006], segs=10, col=D, mat='metal')          # the magazine
    for z in (-0.432, -0.86): tube(S, [(0, 0.0115, z - 0.007), (0, 0.0115, z + 0.007)], (0.0138, 0.0245), segs=14, n=2.3, col=Lc, mat='metal')
    tube(S, [(0, 0.0, -0.425), (0, -0.003, -0.4), (0, -0.005, -0.25), (0, -0.004, -0.08)], [(0.0165, 0.017), (0.019, 0.02), (0.02, 0.0215), (0.019, 0.021)], segs=12, n=2.4, col=wood, mat='flat')
    bar(T_, 'metal', (-0.0165, -0.036, -0.082), (0.0165, 0.037, 0.102), D)                                      # the receiver, its side plates, the cover on top
    for sx in (-1, 1): bar(T_, 'metal', (sx * 0.0165, -0.022, -0.06), (sx * 0.0185, 0.024, 0.07), Lc)
    bar(T_, 'metal', (-0.008, 0.037, -0.07), (0.008, 0.041, 0.06), Lc)
    bar(T_, 'metal', (-0.004, 0.037, 0.078), (0.004, 0.056, 0.092), Lc)                                         # the hammer
    bar(T_, 'metal', (-0.006, 0.034, -0.14), (0.006, 0.039, -0.125), D)                                         # rear sight, front sight
    for sx in (-1, 1): bar(T_, 'metal', (sx * 0.0045, 0.037, -0.137), (sx * 0.0065, 0.049, -0.128), D)
    bar(T_, 'metal', (-0.0015, 0.032, -0.918), (0.0015, 0.046, -0.9), Lc)
    tube(S, cr([(0, -0.036, -0.03), (0, -0.05, 0.0), (0, -0.064, 0.035), (0, -0.098, 0.05), (0, -0.112, 0.1), (0, -0.098, 0.158), (0, -0.06, 0.172), (0, -0.04, 0.15)], 4),
         (0.0048, 0.0028), segs=6, n=3.0, up=(1, 0, 0), col=Lc, mat='metal')                                     # the lever with its loop
    tube(S, [(0, -0.036, 0.012), (0, -0.05, 0.016), (0, -0.056, 0.02)], [(0.002, 0.0035), (0.002, 0.003), (0.0018, 0.002)], segs=6, up=(1, 0, 0), col=Lc, mat='metal')
    tube(S, [(0, -0.004, 0.098), (0, -0.012, 0.15), (0, -0.03, 0.23), (0, -0.045, 0.31), (0, -0.052, 0.372)],
         [(0.0165, 0.03), (0.0165, 0.027), (0.0185, 0.037), (0.02, 0.05), (0.0205, 0.057)], segs=14, n=2.5, col=wood, mat='flat')      # the stock
    tube(S, [(0, -0.052, 0.3725), (0, -0.052, 0.38)], [(0.021, 0.0585), (0.019, 0.056)], segs=14, n=2.5, col=D, mat='metal')              # the butt plate
    return S, T_


# ---- blades ------------------------------------------------------------------------------------------------------------
def katana():
    """A katana standing along y, the hilt about the origin, its edge towards -z."""
    S, T_ = Soup(), Soup()
    ito, same, iron, brass = lin(0x16161c, 1.4), lin(0xd8d0bc), lin(0x2a2418), lin(0xc9a45a)
    curved_blade(S, 0.156, 0.915, 0.031, 0.023, 0.0068, 0.02, 0.05, lin(0xb4bac2), lin(0xf2f5f8), lin(0x8a9098))
    tube(S, [(0, 0.141, 0.0), (0, 0.166, 0.0)], [(0.0052, 0.0175), (0.0046, 0.0165)], segs=10, n=3.0, up=(0, 0, 1), col=brass, mat='metal')       # the collar of the blade
    tube(S, [(0, 0.1365, 0), (0, 0.139, 0), (0, 0.1445, 0), (0, 0.147, 0)], [(0.034, 0.041), (0.037, 0.0445), (0.037, 0.0445), (0.034, 0.041)], segs=22, up=(0, 0, 1),
         col=lambda i, k, p: iron if i in (1, 2) else tuple(v * 1.7 for v in iron), mat='flat')                # the guard
    def wrap(i, k, p):
        if abs(p[0]) < 0.008: return ito
        u = ((p[1] + 0.135) / 0.03) % 1.0
        return same if abs(u - 0.5) * 2 + abs(p[2]) / 0.0185 * 0.9 < 0.66 else ito
    n = 61
    tube(S, [(0, -0.12 + 0.2385 * i / (n - 1), 0) for i in range(n)], (0.0138, 0.0188), segs=16, n=2.3, up=(0, 0, 1), col=wrap, mat='flat')
    tube(S, [(0, 0.117, 0), (0, 0.136, 0)], (0.0148, 0.0198), segs=16, n=2.3, up=(0, 0, 1), col=lin(0x3a2a20), mat='flat')                    # the two caps of the hilt
    tube(S, [(0, -0.139, 0), (0, -0.134, 0), (0, -0.119, 0)], [(0.0125, 0.017), (0.0148, 0.0198), (0.0148, 0.0198)], segs=16, n=2.3, up=(0, 0, 1), col=lin(0x3a2a20), mat='flat')
    return S, T_


def sabre():
    """A cavalry sabre standing along y, the grip about the origin, its edge towards -z, a brass guard over the knuckles."""
    S, T_ = Soup(), Soup(); brass, grip = lin(0xc9a050), lin(0x2a1c12)
    curved_blade(S, 0.092, 0.83, 0.03, 0.021, 0.0062, 0.075, 0.09, lin(0xbec4cc), lin(0xf2f5f8), lin(0x969ca4))
    tube(S, [(0, -0.075 + 0.16 * i / 24, 0.004 * math.sin(i / 24 * 3.1)) for i in range(25)], (0.0128, 0.0165), segs=12, n=2.3, up=(0, 0, 1),
         col=lambda i, k, p: tuple(v * (1.5 if i % 3 == 0 else 1.0) for v in grip), mat='flat')                # leather, bound with wire
    tube(S, [(0, 0.083, 0.03), (0, 0.086, 0.0), (0, 0.086, -0.03), (0, 0.08, -0.05)], [(0.007, 0.004), (0.0125, 0.005), (0.009, 0.0045), (0.006, 0.004)], segs=8, n=2.4, up=(0, 1, 0), col=brass, mat='metal')
    tube(S, cr([(0, 0.08, -0.05), (0, 0.04, -0.064), (0, -0.02, -0.062), (0, -0.07, -0.04), (0, -0.088, -0.006)], 5), (0.0055, 0.0028), segs=6, n=2.6, up=(1, 0, 0), col=brass, mat='metal')      # the knuckle bow
    ball(S, (0, -0.088, 0.003), (0.0145, 0.0125, 0.02), brass, 'metal', segs=10, rings=6)                                              # the pommel cap
    return S, T_


def sword():
    """An arming sword standing along y, the grip about the origin, its edges towards -z and +z."""
    S, T_ = Soup(), Soup(); brass, hide = lin(0xc9a050), lin(0x3a2414)
    straight_blade(S, 0.1, 0.7, 0.0265, 0.017, 0.0075, 0.13, 0.72, lin(0xc2c8d0), lin(0xf2f5f8), lin(0x8a9098))
    tube(S, cr([(0, 0.086, -0.092), (0, 0.094, -0.05), (0, 0.097, 0.0), (0, 0.094, 0.05), (0, 0.086, 0.092)], 4), [(0.0062, 0.0075)] * 4 + [(0.0085, 0.0095)] * 9 + [(0.0062, 0.0075)] * 4,
         segs=8, n=2.6, up=(0, 1, 0), col=brass, mat='metal')
    tube(S, [(0, -0.08 + 0.168 * i / 24, 0) for i in range(25)], [(0.0118 + 0.0016 * math.sin(i / 24 * 3.14), 0.0135 + 0.002 * math.sin(i / 24 * 3.14)) for i in range(25)], segs=12, n=2.2, up=(0, 0, 1),
         col=lambda i, k, p: tuple(v * (1.6 if i % 4 == 0 else 1.0) for v in hide), mat='flat')
    tube(S, [(-0.0095, -0.104, 0), (-0.0075, -0.104, 0), (0.0075, -0.104, 0), (0.0095, -0.104, 0)], [0.022, 0.0275, 0.0275, 0.022], segs=16, up=(0, 1, 0), col=brass, mat='metal')      # a wheel pommel
    return S, T_


def halberd():
    """A halberd lying along z, its head at -z: the axe blade below the shaft, a hook above, a long spike in front."""
    S, T_ = Soup(), Soup(); st, lt, wd = lin(0xb9bfc7), lin(0xeef1f4), lin(0x5a3a1e)
    tube(S, [(0, 0, 0.7 - 2.0 * i / 20) for i in range(21)], 0.0172, segs=8, up=(0, 1, 0), col=lambda i, k, p: tuple(v * (0.85 + 0.3 * abs(math.sin(p[2] * 9 + k))) for v in wd), mat='flat')
    tube(S, [(0, 0, 0.705), (0, 0, 0.66)], [0.015, 0.019], segs=8, up=(0, 1, 0), col=lin(0x8a8f96), mat='metal')
    tube(S, [(0, 0, -0.98), (0, 0, -1.0), (0, 0, -1.3), (0, 0, -1.32)], [0.0185, 0.0215, 0.02, 0.024], segs=10, up=(0, 1, 0), col=lin(0x8a8f96), mat='metal')        # the socket
    for sx in (-1, 1):
        bar(T_, 'metal', (sx * 0.0165, -0.006, -0.99), (sx * 0.0195, 0.006, -0.55), lin(0x8a8f96))                   # the langets and their rivets
        for z in (-0.62, -0.76, -0.9): ball(S, (sx * 0.0195, 0, z), 0.0042, lt, 'metal', segs=6, rings=4)
    to3 = lambda a, b, x: (x, b, a)
    blade(S, [(-1.035, -0.012), (-1.0, -0.1), (-0.955, -0.262), (-1.05, -0.292), (-1.15, -0.3), (-1.25, -0.29), (-1.325, -0.262), (-1.285, -0.12), (-1.262, -0.012)], to3, 0.0085, 0.02, st, lt)
    blade(S, [(-1.07, 0.012), (-1.075, 0.07), (-1.0, 0.17), (-1.1, 0.125), (-1.2, 0.075), (-1.235, 0.012)], to3, 0.008, 0.012, st, lt)
    tube(S, [(0, 0, -1.3), (0, 0, -1.33), (0, 0, -1.36), (0, 0, -1.74)], [0.02, 0.026, 0.017, 0.0008], segs=4, up=(1, 1, 0), col=lambda i, k, p: lt if k % 2 else st, mat='metal')
    return S, T_


# ---- bows --------------------------------------------------------------------------------------------------------------
BOW = [(0, -0.64, 0.13), (0, -0.38, -0.02), (0, 0, -0.055), (0, 0.5, -0.03), (0, 0.98, 0.17)]


def bow(string=False):
    """The long bow of Kagemori, gripped a third of the way up (the game's own curve): black lacquer bound with rattan."""
    S, T_ = Soup(), Soup()
    lac, rat, red = lin(0x241812, 1.5), lin(0xc9a45a), lin(0x5a1c1c)
    P = cr(BOW, 12); N = len(P)
    def colour(i, k, p):
        y = p[1]
        if abs(y) < 0.062: return tuple(v * (1.0 if int((y + 1) * 220) % 2 else 1.35) for v in red)
        for c in (-0.5, -0.25, 0.25, 0.6, 0.85):
            if abs(y - c) < 0.017: return rat
        if y > 0.955 or y < -0.615: return rat
        return lac
    rad = []
    for i, p in enumerate(P):
        f = abs(p.y) / 0.98 if p.y > 0 else abs(p.y) / 0.64
        g = 1.18 if abs(p.y) < 0.062 else 1.0
        rad.append(((0.0128 - 0.0058 * f) * g, (0.0112 - 0.005 * f) * g))
    tube(S, P, rad, segs=10, n=2.3, up=(0, 0, 1), col=colour, mat='flat')
    if string: tube(S, [BOW[0], BOW[-1]], 0.0016, segs=4, up=(0, 0, 1), col=lin(0xe8e0c8), mat='flat')
    return S, T_


def arrow():
    """An arrow from its nock at the origin to its head at -z: bamboo, three feathers, a leaf of steel."""
    S, T_ = Soup(), Soup(); bam, st = lin(0xb89a62), lin(0xb0b4bc)
    tube(S, [(0, 0, 0.004 - 0.928 * i / 16) for i in range(17)], 0.0046, segs=6, up=(0, 1, 0), col=lambda i, k, p: tuple(v * (0.6 if i % 4 == 2 else 1.0) for v in bam), mat='flat')
    tube(S, [(0, 0, 0.006), (0, 0, -0.006)], 0.0056, segs=6, up=(0, 1, 0), col=lin(0x2a1810), mat='flat')
    for z in (-0.018, -0.142): tube(S, [(0, 0, z + 0.006), (0, 0, z - 0.006)], 0.0054, segs=6, up=(0, 1, 0), col=lin(0x8a1c1c), mat='flat')
    for k in range(3):
        a = TAU * k / 3 + math.pi / 2; c, s = math.cos(a), math.sin(a)
        pts = [(-0.024, 0.0045), (-0.034, 0.02), (-0.1, 0.021), (-0.136, 0.0045)]
        blade(S, pts, lambda z, r, x: (c * r - s * x, s * r + c * x, z), 0.0016, 0.0025, lin(0xf0ece0), lin(0x5a4a3a), mat='flat')
    blade(S, [(-0.92, 0.0), (-0.935, 0.0105), (-0.965, 0.008), (-0.99, 0.0), (-0.965, -0.008), (-0.935, -0.0105)], lambda z, r, x: (r, x, z), 0.005, 0.005, st, lin(0xe8ecf0), mat='flat')
    return S, T_


PROD = [(-0.36, 0.012, -0.396), (-0.34, 0.012, -0.41), (-0.18, 0.012, -0.5), (0, 0.012, -0.535), (0.18, 0.012, -0.5), (0.34, 0.012, -0.41), (0.36, 0.012, -0.396)]


def crossbow(string=False):
    """A crossbow lying along z, its bow at -z: a tiller of walnut with a strip of bone on top, a steel bow lashed on with cord,
    a stirrup, the nut of horn, the long trigger under it."""
    S, T_ = Soup(), Soup()
    wd, bone, st, cord = lin(0x5a3a1e), lin(0xd8cfb8), lin(0x4a4e56), lin(0xb8a070)
    tube(S, [(0, 0.008, -0.53), (0, 0.007, -0.45), (0, 0.004, -0.3), (0, 0.0, -0.1), (0, -0.006, 0.05), (0, -0.014, 0.2), (0, -0.02, 0.34)],
         [(0.0175, 0.019), (0.019, 0.021), (0.0205, 0.0225), (0.0225, 0.027), (0.0225, 0.031), (0.02, 0.035), (0.0175, 0.036)], segs=14, n=3.0,
         col=lambda i, k, p: tuple(v * (0.82 + 0.3 * abs(math.sin(p[2] * 41 + p[1] * 170))) for v in wd), mat='flat')
    bar(T_, 'flat', (-0.0085, 0.0255, -0.5), (0.0085, 0.031, -0.14), bone)                                        # the strip the bolt lies on, and its groove
    bar(T_, 'flat', (-0.0022, 0.0308, -0.5), (0.0022, 0.0316, -0.15), lin(0x4a4036))
    tube(S, [(-0.0155, 0.029, -0.12), (0.0155, 0.029, -0.12)], 0.0125, segs=12, up=(0, 1, 0), col=bone, mat='flat')            # the nut
    for sx in (-1, 1): bar(T_, 'metal', (sx * 0.0222, 0.0, -0.165), (sx * 0.024, 0.03, -0.075), st)             # the lock plates
    tube(S, cr([(0, -0.024, -0.1), (0, -0.042, -0.03), (0, -0.05, 0.08), (0, -0.054, 0.2), (0, -0.05, 0.225)], 4), (0.0045, 0.003), segs=6, n=2.6, up=(1, 0, 0), col=st, mat='metal')
    P = cr(PROD, 6); N = len(P)
    tube(S, P, [(0.0042 + 0.0028 * math.sin(i / (N - 1) * math.pi), 0.008 + 0.0065 * math.sin(i / (N - 1) * math.pi)) for i in range(N)], segs=8, n=2.8, up=(0, 1, 0),
         col=lambda i, k, p: tuple(v * (1.3 if k in (2, 6) else 1.0) for v in st), mat='metal')
    for sx in (-1, 1): ball(S, (sx * 0.361, 0.012, -0.395), (0.006, 0.01, 0.006), st, 'metal', segs=6, rings=4)
    tube(S, [(0, 0.008, -0.522 + 0.004 * i) for i in range(13)], [(0.0215 + (0.0012 if i % 2 else 0), 0.0235 + (0.0012 if i % 2 else 0)) for i in range(13)], segs=14, n=3.0,
         col=lambda i, k, p: tuple(v * (1.0 if i % 2 else 0.7) for v in cord), mat='flat')                    # the lashing
    tube(S, cr([(-0.03, 0.0, -0.53), (-0.042, 0.0, -0.6), (0, 0.0, -0.635), (0.042, 0.0, -0.6), (0.03, 0.0, -0.53)], 5), 0.0052, segs=6, up=(0, 1, 0), col=st, mat='metal')       # the stirrup
    if string: tube(S, [PROD[1], (0, 0.03, -0.4), PROD[-2]], 0.0026, segs=4, up=(0, 1, 0), col=lin(0xe0d8c0), mat='flat')
    return S, T_


def bolt():
    """A crossbow bolt from its tail at the origin to its head at -z."""
    S, T_ = Soup(), Soup()
    tube(S, [(0, 0, 0.0), (0, 0, -0.1), (0, 0, -0.34)], [0.0052, 0.0062, 0.0056], segs=6, up=(0, 1, 0), col=lin(0x4a3018), mat='flat')
    for a in (0.6, -0.6):
        c, s = math.cos(a + math.pi / 2), math.sin(a + math.pi / 2)
        blade(S, [(-0.012, 0.005), (-0.02, 0.019), (-0.085, 0.019), (-0.1, 0.005)], lambda z, r, x: (c * r - s * x, s * r + c * x, z), 0.0018, 0.003, lin(0x8a1c1c), lin(0x5a1010), mat='flat')
    tube(S, [(0, 0, -0.335), (0, 0, -0.35), (0, 0, -0.395)], [0.0064, 0.0088, 0.0006], segs=4, up=(1, 1, 0), col=lin(0xb0b4bc), mat='flat')
    return S, T_


# ---- as the figures carry them: in the space of the right arm, the hand at y = -0.6 (src/actors.js, weaponParts) ---------
def carried():
    out = []
    def both(S, T_, f):
        A, B = Soup(), Soup(); put(A, S, f)
        if T_ is not None: put(B, T_, f)
        return A, B
    # revolver: the barrel hangs down from the hand
    S, T_ = revolver(); d, _ = revolver_drum(); h, ht = revolver_hammer()
    put(S, d, lambda p: (p[0], p[1] + 0.022, p[2] - 0.07)); put(T_, ht, lambda p: (p[0], p[1] + 0.04, p[2] - 0.004))
    out.append(('tp:revolver', both(S, T_, lambda p: (-p[0], p[2] - 0.635, p[1] - 0.01))))
    out.append(('tp:rifle', both(*carbine(), lambda p: (-p[0] * 0.9, p[2] * 0.86 - 0.686, p[1] * 0.9 - 0.004))))
    out.append(('tp:katana', both(*katana(), lambda p: (-p[0], p[2] - 0.6, p[1] + 0.04))))
    out.append(('tp:sword', both(*sword(), lambda p: (-p[0] * 1.3, p[2] * 1.3 - 0.6, p[1] * 1.3 + 0.02))))
    out.append(('tp:halberd', both(*halberd(), lambda p: (p[0], -p[1] - 0.6, -p[2] + 0.3))))
    out.append(('tp:crossbow', both(*crossbow(True), lambda p: (-p[0], p[2] - 0.67, p[1]))))
    out.append(('tp:bow', both(*bow(True), lambda p: (-p[0], p[2] - 0.545, p[1]))))
    return out


def build():
    out = []
    out.append(('hand', fin('hand', hand(), angle=80.0, ao=(0.03, 0.62))))
    out.append(('arm', fin('arm', arm(), angle=80.0, ao=(0.04, 0.5))))
    for name, fn in (('revolver', revolver), ('revolver.drum', revolver_drum), ('revolver.hammer', revolver_hammer), ('carbine', carbine), ('katana', katana), ('sabre', sabre),
                     ('sword', sword), ('halberd', halberd), ('bow', bow), ('bow.arrow', arrow), ('crossbow', crossbow), ('crossbow.bolt', bolt)):
        S, T_ = fn()
        out.append((name, fin(name, S, T_)))
    for name, (S, T_) in carried():
        out.append((name, fin(name, S, T_)))
    return out
