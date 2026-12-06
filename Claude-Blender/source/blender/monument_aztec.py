# The Great Temple of Tenochtitlan (src/levels/aztec.js), as the reconstructions show it: four stages of stuccoed masonry,
# each a sloping wall (talud) under an upright band painted red or blue by turns; the stair up the front between the ends of the stages,
# which stand beside it like the blocks of a balustrade, a feathered serpent's head at the foot of each; on the platform the
# two shrines side by side, the rain god's (Tlaloc: white and blue stripes, a crest of clouds) and the war god's
# (Huitzilopochtli: red with white skulls, a dark band set with stone nails, a stepped crest), each one room with a wide
# doorway under a high roof of masonry.
# It stands on the game's own plan, whose colliders stay in use: every tread, every terrace, the walls, floors and ceilings
# of the shrines are where the game has them. The walls of the stages lean: their top edge is the collider's, their foot
# stands 42 cm before it (no more, or a head would pass through the slope).
# Origin: the middle of the foot of the stair on the pavement of the precinct (world x 0, y PY, z 62). x as the world's,
# y up, +z into the pyramid: the front faces -z. Placed without a turn.
import math
from mathutils import Vector
from lib import Soup
from town import lin, face, bar, cut, finish
from arms import tube, ball, put
from landmark import block

TAU = math.tau
SX, NS, RUN, H = 6.5, 38, 0.48, 4.25                 # half the width of the stair, its steps, the depth of a tread, the height of a stage
RISE, SET = 17.0 / NS, NS * RUN / 4                    # the height of a step; how far each stage stands behind the one below, at the front
CORN, FIL, B1, B2, PR, PW, BAND = 0.85, 0.14, 0.42, 0.25, 0.05, 1.4, 0.8     # the band on top of a stage and its white edge; the lean of the wall before and behind the collider; how far the band stands out; the width of the block beside the stair; the height of the sloping band along it
STUC, STUC2, RED, BLUE, FLOOR, PAVE, SERP, BONE, WOOD = 0xe6e0d0, 0xdcd6c6, 0xa02c20, 0x2c76b0, 0xcfc8b8, 0xb4ae9e, 0x8a9484, 0xece6d4, 0x5a3a22


def frac(v): return v - math.floor(v)


def grime(p):
    a = math.sin(p[0] * 0.83 + 1.3 + math.sin(p[2] * 0.37) * 1.7) * math.sin(p[2] * 0.71 + 0.4 + math.sin(p[1] * 0.9))
    return 0.95 + 0.05 * a + 0.04 * (frac(math.sin(p[0] * 12.9898 + p[1] * 78.233 + p[2] * 37.719) * 43758.5453) - 0.5)


def stucco(c, y0=None, k=1.0):
    """Paint on plaster: never quite even, and darker near the ground it stands on (y0)."""
    def f(p):
        g = grime(p) * k
        if y0 is not None: g *= 0.8 + 0.2 * min(1.0, max(0.0, p[1] - y0) / 1.3)
        return tuple(min(1.0, v * g) for v in c)
    return f


def patch(S, mat, a, b, c, d, col, hint, step=1.25, tile=3.0, nu=None, nv=None):
    """A four-sided face a b c d (round), cut into a grid; it faces the way `hint` points."""
    a, b, c, d = Vector(a), Vector(b), Vector(c), Vector(d)
    if (b - a).cross(d - a).dot(Vector(hint)) < 0: a, b, c, d = b, a, d, c
    lu, lv = max((b - a).length, (c - d).length), max((d - a).length, (c - b).length)
    if lu < 1e-5 or lv < 1e-5: return
    nu = nu or max(1, math.ceil(lu / step)); nv = nv or max(1, math.ceil(lv / step))
    V, F, U = [], [], []
    for j in range(nv + 1):
        l, r = a.lerp(d, j / nv), b.lerp(c, j / nv)
        for i in range(nu + 1): V.append(tuple(l.lerp(r, i / nu)))
    uv = lambda i, j: (i / nu * lu / tile, j / nv * lv / tile)
    for j in range(nv):
        for i in range(nu):
            k = j * (nu + 1) + i
            F.append((k, k + 1, k + nu + 2, k + nu + 1)); U.append([uv(i, j), uv(i + 1, j), uv(i + 1, j + 1), uv(i, j + 1)])
    S.add(V, F, tint=col, mat=mat, uv=U, auto=False)


def poly(S, mat, pts, col, hint, tile=3.0):
    """A flat face with any number of corners (in order round it); it faces the way `hint` points."""
    P = [Vector(p) for p in pts]
    if len(P) < 3: return
    n = Vector((0, 0, 0))
    for i in range(1, len(P) - 1): n += (P[i] - P[0]).cross(P[i + 1] - P[0])
    if n.length < 1e-9: return
    if n.dot(Vector(hint)) < 0: P.reverse()
    ax = sorted(range(3), key=lambda k: abs(n[k]))[:2]
    S.add([tuple(p) for p in P], [tuple(range(len(P)))], tint=col, mat=mat, uv=[[(p[ax[0]] / tile, p[ax[1]] / tile) for p in P]], auto=False)


def clip(P, a, b, c):
    """The part of the flat shape P = [(u, v)] where a u + b v + c >= 0."""
    out = []
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]
        dp, dq = a * p[0] + b * p[1] + c, a * q[0] + b * q[1] + c
        if dp >= 0: out.append(p)
        if (dp > 0 and dq < 0) or (dp < 0 and dq > 0):
            t = dp / (dp - dq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out if len(out) >= 3 else []


def top(S, mat, x0, x1, z0, z1, y, col, step=1.3, tile=3.0):
    if x1 - x0 > 1e-4 and z1 - z0 > 1e-4: face(S, mat, (x0, y, z0), (0, 0, z1 - z0), (x1 - x0, 0, 0), col, step=step, tile=tile)


def mirror(dst, src):
    """The shapes of src turned over in x, added to dst."""
    base = len(dst.v)
    for i, p in enumerate(src.v):
        dst.v.append((-p[0], p[1], p[2])); dst.zone.append(src.zone[i]); dst.tint.append(src.tint[i]); dst.w.append(src.w[i]); dst.grp.append(src.grp[i]); dst.part.append(0)
    for k, fc in enumerate(src.f):
        dst.f.append(tuple(base + i for i in reversed(fc))); dst.mat.append(src.mat[k]); dst.uv.append(list(reversed(src.uv[k])) if src.uv[k] else None)


def disc(S, c, u, v, n, r, col, proud=0.05, segs=12, mat='flat', rim=True, a0=0.0):
    """A round plate lying on a face (c: its middle on the face; u, v: across and up the face; n: out of it)."""
    c, u, v, n = Vector(c), Vector(u), Vector(v), Vector(n)
    ring = [c + n * proud + (u * math.cos(a0 + TAU * i / segs) + v * math.sin(a0 + TAU * i / segs)) * r for i in range(segs)]
    poly(S, mat, ring, col, n)
    if rim:
        for i in range(segs):
            p, q = ring[i], ring[(i + 1) % segs]
            poly(S, mat, [p, q, q - n * proud, p - n * proud], tuple(x * 0.8 for x in col), (p + q) / 2 - c)


def cutout(S, outline, org, across, up, thick, t, col, mat='plaster'):
    """A slab cut to an outline [(a, h)] (the crest of a roof): org + across a + up h, t thick along `thick`."""
    org, across, up, thick = Vector(org), Vector(across), Vector(up), Vector(thick)
    n = len(outline)
    V = [tuple(org + across * a + up * h + thick * (t * (s - 0.5))) for s in (0, 1) for (a, h) in outline]
    F = [tuple(reversed(range(n))), tuple(n + i for i in range(n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    S.add(V, F, tint=col, mat=mat)


# ---- the pyramid ------------------------------------------------------------------------------------------------------
def stage(S, k):
    """One stage, its half on the +x side: sloping walls, the band on top, the block beside the stair, the terrace."""
    hw, zf, zb, yb, yt = 20 - 2.5 * k, SET * k, 40.0 - 2 * k, H * k, H * (k + 1)
    yc, x0 = yt - CORN, SX + PW
    wall = stucco(lin(STUC if k % 2 == 0 else STUC2), yb)
    red, white, sof = stucco(lin(BLUE if k % 2 else RED)), stucco(lin(0xf0eadc)), stucco(lin(STUC, 0.62))      # the bands are red and blue by turns, as the game has them
    patch(S, 'plaster', (hw + B1, yb, zf - B1), (x0, yb, zf - B1), (x0, yc, zf + B2), (hw - B2, yc, zf + B2), wall, (0, 0, -1))                # the sloping walls: front, side, back
    patch(S, 'plaster', (hw + B1, yb, zb + B1), (hw + B1, yb, zf - B1), (hw - B2, yc, zf + B2), (hw - B2, yc, zb - B2), wall, (1, 0, 0))
    patch(S, 'plaster', (0, yb, zb + B1), (hw + B1, yb, zb + B1), (hw - B2, yc, zb - B2), (0, yc, zb - B2), wall, (0, 0, 1))
    pc, pa, pb, py0, py1, pd = stucco(lin(0xeee8d8), yb), SX + 0.24, x0 - 0.24, yb + 0.34, yc - 0.26, 0.08                                      # the block beside the stair: upright, a sunk panel in its face
    for (xa, xb, ya, yb_) in cut(PW, yb, yc, [(pa - SX, pb - SX, py0, py1)]): patch(S, 'plaster', (SX + xb, ya, zf), (SX + xa, ya, zf), (SX + xa, yb_, zf), (SX + xb, yb_, zf), pc, (0, 0, -1), step=0.75)
    patch(S, 'plaster', (pb, py0, zf + pd), (pa, py0, zf + pd), (pa, py1, zf + pd), (pb, py1, zf + pd), stucco(lin(0xe0d9c8), yb), (0, 0, -1), step=0.75)
    for (p, q, hint) in (((pa, py0), (pa, py1), (1, 0, 0)), ((pb, py0), (pb, py1), (-1, 0, 0)), ((pa, py0), (pb, py0), (0, 1, 0)), ((pa, py1), (pb, py1), (0, -1, 0))):
        patch(S, 'plaster', (p[0], p[1], zf), (q[0], q[1], zf), (q[0], q[1], zf + pd), (p[0], p[1], zf + pd), stucco(lin(0xd8d2c0)), hint, nv=1, step=0.75)
    ys = yb + (yc - yb) * B1 / (B1 + B2)                                                                                                         # where the slope crosses the face of the block
    poly(S, 'plaster', [(x0, yb, zf - B1), (x0, yb, zf), (x0, ys, zf)], wall, (-1, 0, 0))
    poly(S, 'plaster', [(x0, ys, zf), (x0, yc, zf), (x0, yc, zf + B2)], wall, (1, 0, 0))
    for (y0, y1, c) in ((yc, yt - FIL, red), (yt - FIL, yt, white)):                                                                             # the band: red under a white edge
        patch(S, 'plaster', (hw + PR, y0, zf - PR), (SX - PR, y0, zf - PR), (SX - PR, y1, zf - PR), (hw + PR, y1, zf - PR), c, (0, 0, -1), nv=1)
        patch(S, 'plaster', (hw + PR, y0, zb + PR), (hw + PR, y0, zf - PR), (hw + PR, y1, zf - PR), (hw + PR, y1, zb + PR), c, (1, 0, 0), nv=1)
        patch(S, 'plaster', (0, y0, zb + PR), (hw + PR, y0, zb + PR), (hw + PR, y1, zb + PR), (0, y1, zb + PR), c, (0, 0, 1), nv=1)
        patch(S, 'plaster', (SX - PR, y0, zf - PR), (SX - PR, y0, zf), (SX - PR, y1, zf), (SX - PR, y1, zf - PR), c, (-1, 0, 0), nu=1, nv=1)      # (its end, towards the stair)
    patch(S, 'plaster', (x0, yc, zf - PR), (hw + PR, yc, zf - PR), (hw - B2, yc, zf + B2), (x0, yc, zf + B2), sof, (0, -1, 0), nv=1)              # what is seen of the band from below
    patch(S, 'plaster', (SX - PR, yc, zf - PR), (x0, yc, zf - PR), (x0, yc, zf), (SX - PR, yc, zf), sof, (0, -1, 0), nu=1, nv=1)
    patch(S, 'plaster', (hw + PR, yc, zf - PR), (hw + PR, yc, zb + PR), (hw - B2, yc, zb - B2), (hw - B2, yc, zf + B2), sof, (0, -1, 0), nv=1)
    patch(S, 'plaster', (hw + PR, yc, zb + PR), (0, yc, zb + PR), (0, yc, zb - B2), (hw - B2, yc, zb - B2), sof, (0, -1, 0), nv=1)
    zl = (yc / RISE - 1) * RUN                                                                                                                   # the band along the stair ends where the steps reach it
    patch(S, 'plaster', (SX - PR, yc, zf), (SX, yc, zf), (SX, yc, zl), (SX - PR, yc, zl), sof, (0, -1, 0), nu=1, nv=1)
    if k < 3:                                                                                                                                    # the terrace, as far as the foot of the next stage
        fl = stucco(lin(FLOOR))
        hw2, zf2, zb2 = hw - 2.5, zf + SET, zb - 2
        top(S, 'plaster', SX - PR, hw + PR, zf - PR, zf2 - B1, yt, fl)
        top(S, 'plaster', SX - PR, x0, zf2 - B1, zf2, yt, fl)
        top(S, 'plaster', hw2 + B1, hw + PR, zf2 - B1, zb2 + B1, yt, fl)
        top(S, 'plaster', 0, hw + PR, zb2 + B1, zb + PR, yt, fl)
    else:                                                                                                                                        # the platform of the shrines
        fl = stucco(lin(PAVE))
        top(S, 'stone', SX - PR, hw + PR, zf - PR, NS * RUN, yt, fl)
        top(S, 'stone', 0, hw + PR, NS * RUN, zb + PR, yt, fl)


def cheeks(S):
    """The ends of the stages along the stair (+x side): above every tread the wall of the stage it passes, with the red band
    on top and, a little proud of the wall, a band that rises with the steps."""
    red, white, sto = stucco(lin(RED)), stucco(lin(0xf0eadc)), stucco(lin(0xd2ccb8))
    slope = RISE / RUN
    for j in range(1, NS + 1):
        z0, z1, ys = (j - 1) * RUN, j * RUN, j * RISE
        for k in range(4):
            zf, yb, yt = SET * k, H * k, H * (k + 1); yc = yt - CORN
            za, zb = max(z0, zf), min(z1, zf + SET)
            if zb - za < 1e-6: continue
            if ys > yt + 1e-6:                                              # the end of a step that stands above the terrace beside it
                poly(S, 'stone', [(SX, yt, za), (SX, yt, zb), (SX, ys, zb), (SX, ys, za)], stucco(lin(0xb2ac9e)), (1, 0, 0)); continue
            if yt - ys < 1e-6: continue
            R = [(za, ys), (zb, ys), (zb, yt), (za, yt)]
            wall = stucco(lin(STUC if k % 2 == 0 else STUC2))
            up, low = clip(R, 0, 1, -yc), clip(R, 0, -1, yc)
            for (x, c, P) in ((SX - PR, white, clip(up, 0, 1, -(yt - FIL))), (SX - PR, stucco(lin(BLUE if k % 2 else RED)), clip(up, 0, -1, yt - FIL)),
                              (SX - 0.035, sto, clip(low, slope, -1, RISE + BAND)), (SX, wall, clip(clip(low, -slope, 1, -(RISE + BAND)), 0, -1, yb + 2.4)), (SX, wall, clip(clip(low, -slope, 1, -(RISE + BAND)), 0, 1, -(yb + 2.4)))):
                if P: poly(S, 'plaster', [(x, v, u) for (u, v) in P], c, (-1, 0, 0))
    for k in range(4):                                                      # the upper edge of the rising band, and its end
        zf, yb, yt = SET * k, H * k, H * (k + 1); yc = yt - CORN
        L2 = lambda z: RISE * (z / RUN + 1) + BAND
        ze = (yc - RISE - BAND) / slope
        n = 6
        for i in range(n):
            za, zb = zf + (ze - zf) * i / n, zf + (ze - zf) * (i + 1) / n
            poly(S, 'plaster', [(SX - 0.035, L2(za), za), (SX - 0.035, L2(zb), zb), (SX, L2(zb), zb), (SX, L2(za), za)], stucco(lin(0xdad4c2)), (0, 1, 0))
        poly(S, 'plaster', [(SX - 0.035, yb + RISE * 0.0, zf), (SX, yb, zf), (SX, L2(zf), zf), (SX - 0.035, L2(zf), zf)], sto, (0, 0, -1))


def stair(S):
    for j in range(1, NS + 1):
        c = lin(0xbcb6a8 if j % 2 else 0xb2ac9e)
        z0, y = (j - 1) * RUN, j * RISE
        face(S, 'stone', (-SX, y, z0), (0, 0, RUN), (2 * SX, 0, 0), stucco(c), step=1.3, tile=3.0)
        face(S, 'stone', (SX, y - RISE, z0), (-2 * SX, 0, 0), (0, RISE, 0), stucco(c, None, 0.86), step=1.3, tile=3.0)


def serpent(S, T_, cx=SX + 0.45):
    """The head of a feathered serpent at the foot of the stair, its neck coming out of the wall: within the game's block
    (1.3 wide, 1.1 high, 2 long), its brow where the game sets the two glowing eyes."""
    st, st2, dk = lin(SERP), lin(SERP, 1.18), lin(SERP, 0.6)
    B = lambda x0, y0, z0, x1, y1, z1, c, mat='plaster': block(T_, mat, (cx + x0, y0, z0), (cx + x1, y1, z1), c)
    B(-0.56, 0.0, -2.2, 0.56, 0.24, -1.3, st)                                # the lower jaw
    B(-0.17, 0.24, -2.3, 0.17, 0.3, -1.5, lin(0xb03a28), 'flat')              # the tongue
    for s in (-1, 1): B(s * 0.03, 0.235, -2.42, s * 0.15, 0.295, -2.28, lin(0xb03a28), 'flat')
    B(-0.5, 0.2, -1.8, 0.5, 0.6, -1.25, lin(0x5a1a14), 'flat')                # the throat
    for s in (-1, 1): B(s * 0.4, 0.2, -1.95, s * 0.62, 0.6, -1.25, st)        # the corners of the mouth
    B(-0.62, 0.55, -2.2, 0.62, 1.1, -1.25, st)                                # the skull
    B(-0.5, 0.48, -2.26, 0.5, 0.64, -2.02, st2)                               # the lip
    for s in (-1, 1):
        for (x, l, w) in ((0.4, 0.3, 0.07), (0.24, 0.16, 0.045), (0.1, 0.13, 0.04)):                                                           # fangs and teeth
            tube(S, [(cx + s * x, 0.5, -2.15), (cx + s * x, 0.5 - l, -2.17)], [w, 0.012], segs=5, col=lin(BONE), up=(0, 0, 1))
        for (x, l) in ((0.42, 0.17), (0.26, 0.11)):
            tube(S, [(cx + s * x, 0.23, -2.1), (cx + s * x, 0.23 + l, -2.11)], [0.045, 0.012], segs=5, col=lin(BONE), up=(0, 0, 1))
        B(s * 0.2, 1.0, -2.29, s * 0.64, 1.1, -1.9, lin(0x3f8f8c))            # the brows, painted blue-green
        B(s * 0.2, 0.74, -2.215, s * 0.5, 1.0, -2.19, dk, 'flat')            # the sockets the eyes sit in
        B(s * 0.5, 0.74, -2.26, s * 0.64, 1.0, -1.95, st2)
        for i in range(3): B(s * 0.46, 0.18 + i * 0.3, -1.42 + i * 0.03, s * 0.6, 0.44 + i * 0.3, -1.02, lin((0xb8862a, 0x3f8f8c, 0xa84030)[i]))                                                           # feathers at the side of the neck
    B(-0.13, 0.66, -2.3, 0.13, 1.1, -1.8, st2)                               # the nose
    B(-0.5, 0.0, -1.25, 0.5, 1.04, 0.0, st)                                  # the neck, and the feathers on it
    for i in range(4):
        z = -1.32 + i * 0.33
        for q in range(3): B(-0.57 + q * 0.39, 1.0 - 0.0, z, -0.21 + q * 0.39, 1.1, z + 0.36 if i < 3 else 0.0, lin((0xa84030, 0xb8862a, 0x3f8f8c)[(i + q) % 3], 0.85))


def almena(god):
    """The outline of one piece of the crest: a cloud for the rain god, steps for the war god."""
    if god == 'tlaloc':
        P = [(-0.26, 0.0), (0.26, 0.0), (0.26, 0.2)]
        for (cx, cy, r, a0, a1) in ((0.26, 0.42, 0.21, -70, 110), (0.0, 0.68, 0.25, 0, 180), (-0.26, 0.42, 0.21, 70, 250)):
            for i in range(6): a = math.radians(a0 + (a1 - a0) * i / 5); P.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return P + [(-0.26, 0.2)]
    return [(-0.44, 0.0), (0.44, 0.0), (0.44, 0.3), (0.3, 0.3), (0.3, 0.6), (0.15, 0.6), (0.15, 0.92), (-0.15, 0.92), (-0.15, 0.6), (-0.3, 0.6), (-0.3, 0.3), (-0.44, 0.3)]


def shrine(S, T_, cx, god):
    """One shrine on the platform: a room 8 x 7 m and 4.6 m high (walls 40 cm, the door 2.6 x 3.1 m in the front), outside and
    inside, under a high roof of masonry: sloping sides painted with the god's signs, a coping, a crest."""
    Y, Z, W, D, T, HH = 4 * H, 28.5, 4.0, 3.5, 0.4, 4.6
    P = lambda x, y, z: Vector((cx + x, Y + y, Z + z))
    tl = god == 'tlaloc'
    main, deep, wh = lin(BLUE if tl else RED), lin(BLUE if tl else RED, 0.6), lin(STUC)
    UP = Vector((0, 1, 0))

    def walls(org, right, width, bands, holes=(), step=1.1):
        org, right = Vector(org), Vector(right)
        for (y0, y1, c) in bands:
            for (xa, xb, ya, yb) in cut(width, y0, y1, holes):
                face(S, 'plaster', org + right * xa + UP * ya, right * (xb - xa), UP * (yb - ya), c, tile=3.0, step=step, uo=xa / 3.0, vo=ya / 3.0)
    out = ((0.0, 1.1, stucco(main, Y)), (1.1, 1.22, stucco(lin(0xf4eee0))), (1.22, 3.95, stucco(wh)), (3.95, 4.4, stucco(main)), (4.4, HH, stucco(wh)))
    door = [(W - 1.3, W + 1.3, -1, 3.1)]
    walls(P(W, 0, -D), (-1, 0, 0), 2 * W, out, door); walls(P(-W, 0, D), (1, 0, 0), 2 * W, out)                                       # outside: front, back, sides
    walls(P(W, 0, D), (0, 0, -1), 2 * D, out); walls(P(-W, 0, -D), (0, 0, 1), 2 * D, out)
    wi, di, y0 = W - T, D - T, 0.06
    ins = ((y0, 1.1, stucco(deep, Y)), (1.1, 1.2, stucco(lin(0xf4eee0))), (1.2, HH, stucco(lin(0xe2dccc))))                             # inside
    walls(P(wi, 0, di), (-1, 0, 0), 2 * wi, ins); walls(P(-wi, 0, -di), (1, 0, 0), 2 * wi, ins, [(wi - 1.3, wi + 1.3, -1, 3.1)])
    walls(P(wi, 0, -di), (0, 0, 1), 2 * di, ins); walls(P(-wi, 0, di), (0, 0, -1), 2 * di, ins)
    for s in (-1, 1): patch(S, 'plaster', P(s * 1.3, 0, -D), P(s * 1.3, 0, -di), P(s * 1.3, 3.1, -di), P(s * 1.3, 3.1, -D), stucco(wh, Y), (-s, 0, 0), step=0.8)      # the sides of the doorway, and its head
    patch(S, 'plaster', P(-1.3, 3.1, -D), P(1.3, 3.1, -D), P(1.3, 3.1, -di), P(-1.3, 3.1, -di), stucco(lin(STUC, 0.7)), (0, -1, 0), step=0.8)
    top(S, 'stone', cx - wi, cx + wi, Z - 3.3, Z + di, Y + y0, stucco(lin(0x9a9488)), step=1.1)                                         # the floor, a finger above the platform
    patch(S, 'stone', P(-1.3, 0, -3.3), P(1.3, 0, -3.3), P(1.3, y0, -3.3), P(-1.3, y0, -3.3), lin(0x8a8478), (0, 0, -1), nu=2, nv=1)
    patch(S, 'plaster', P(-wi, HH, -di), P(wi, HH, -di), P(wi, HH, di), P(-wi, HH, di), stucco(lin(0xd8d2c2)), (0, -1, 0), step=1.1)     # the ceiling and its beams
    for i in range(8):
        x = -3.15 + i * 0.9
        bar(T_, 'wood', tuple(P(x - 0.1, HH - 0.2, -di)), tuple(P(x + 0.1, HH + 0.02, di)), lin(WOOD, 0.9), seg=1.2)
    # ---- what stands out of the walls: a foot, the posts and the beam of the door, the eaves
    for (xa, xb, za, zb) in ((1.8, W + 0.07, -D - 0.07, -D + 0.1), (-W - 0.07, -1.8, -D - 0.07, -D + 0.1), (-W - 0.07, W + 0.07, D - 0.1, D + 0.07), (W - 0.1, W + 0.07, -D, D), (-W - 0.07, -W + 0.1, -D, D)):
        block(T_, 'stone', tuple(P(xa, 0, za)), tuple(P(xb, 0.26, zb)), lin(0xc4beae))
    for s in (-1, 1):
        block(T_, 'plaster', tuple(P(s * 1.3, 0, -D - 0.25)), tuple(P(s * 1.82, 3.1, -D + 0.05)), main)
        block(T_, 'stone', tuple(P(s * 1.26, 0, -D - 0.29)), tuple(P(s * 1.86, 0.3, -D + 0.05)), lin(0xc4beae))
    block(T_, 'woodH', tuple(P(-2.05, 3.1, -D - 0.3)), tuple(P(2.05, 3.5, -D + 0.05)), lin(WOOD))
    block(T_, 'plaster', tuple(P(-2.2, 3.5, -D - 0.36)), tuple(P(2.2, 3.62, -D + 0.05)), lin(0xf0eadc))
    block(T_, 'plaster', tuple(P(-W - 0.1, HH - 0.02, -D - 0.1)), tuple(P(W + 0.1, HH + 0.16, D + 0.1)), lin(0xf0eadc))
    block(T_, 'plaster', tuple(P(-W - 0.22, HH + 0.16, -D - 0.22)), tuple(P(W + 0.22, HH + 0.42, D + 0.22)), lin(0xf0eadc))
    # ---- the roof: four sloping sides
    yr, yt = HH + 0.42, 8.4
    xb, xt, f0, f1, b0, b1 = 3.95, 3.45, -3.3, -2.4, 3.45, 2.55
    sides = [(P(xb, yr, f0), P(-xb, yr, f0), P(-xt, yt, f1), P(xt, yt, f1), 5, 14), (P(-xb, yr, b0), P(xb, yr, b0), P(xt, yt, b1), P(-xt, yt, b1), 5, 14),
             (P(xb, yr, b0), P(xb, yr, f0), P(xt, yt, f1), P(xt, yt, b1), 4, 11), (P(-xb, yr, f0), P(-xb, yr, b0), P(-xt, yt, b1), P(-xt, yt, f1), 4, 11)]
    for (a, b, c, d, nd, nn) in sides:
        n = (b - a).cross(d - a).normalized(); u = (b - a).normalized(); v = n.cross(u).normalized()
        if v.y < 0: v = -v
        pt = lambda s, t, o=0.0: a.lerp(b, s).lerp(d.lerp(c, s), t) + n * o
        rect = lambda s0, s1, t0, t1, col, o=0.0, mat='plaster', nu=None, nv=None: patch(S, mat, pt(s0, t0, o), pt(s1, t0, o), pt(s1, t1, o), pt(s0, t1, o), col, n, step=1.0, nu=nu, nv=nv)
        if tl:
            rect(0, 1, 0, 1, stucco(lin(0xf0eadc)))                           # white, with upright blue stripes between two blue bands; in the upper one, rings of jade
            rect(0, 1, 0, 0.1, stucco(deep), 0.03, nv=1)
            ns = 2 * nd + 3
            for i in range(1, ns, 2): rect(i / ns, (i + 1) / ns, 0.1, 0.72, stucco(main), 0.02, nu=1, nv=3)
            rect(0, 1, 0.76, 0.97, stucco(main), 0.03, nv=1)
            for i in range(nd + 1):
                c0 = pt((i + 0.5) / (nd + 1), 0.865)
                disc(S, c0, u, v, n, 0.24, lin(0xf4f0e6), 0.07); disc(S, c0, u, v, n, 0.11, main, 0.085, rim=False)
        else:
            rect(0, 1, 0, 1, stucco(main))                                    # red, with two rows of skulls; above a white line a dark band set with stone nails
            rect(0, 1, 0, 0.1, stucco(deep), 0.03, nv=1)
            rect(0, 1, 0.705, 0.745, stucco(lin(0xf0eadc)), 0.03, nv=1)
            rect(0, 1, 0.76, 0.97, stucco(lin(0x2a2422)), 0.03, nv=1)
            for r, t in enumerate((0.27, 0.55)):
                for i in range(nd):
                    c0 = pt((i + 0.5) / nd, t); skull(S, c0, u, v, n)
            for r, t in enumerate((0.815, 0.915)):
                for i in range(nn - r):
                    c0 = pt((i + 0.5 + r * 0.5) / nn, t, 0.03)
                    tube(S, [c0, c0 + n * 0.1, c0 + n * 0.15], [0.1, 0.085, 0.045], segs=6, col=lin(BONE), up=tuple(v))
    block(T_, 'plaster', tuple(P(-xt - 0.15, yt, f1 - 0.15)), tuple(P(xt + 0.15, yt + 0.35, b1 + 0.15)), lin(0xf0eadc))                # the coping, and the crest on it
    yk, A, th = yt + 0.35, almena(god), 0.24
    col = stucco(lin(0xf4f0e6) if tl else lin(BONE))
    for i in range(5):
        for (z, sg) in ((f1 - 0.15 + th / 2, -1), (b1 + 0.15 - th / 2, 1)): cutout(S, A, P(-2.8 + i * 1.4, yk, z), (1, 0, 0), UP, (0, 0, 1), th, col)
    zm = (f1 + b1) / 2
    for i in range(3):
        for s in (-1, 1): cutout(S, A, P(s * (xt + 0.15 - th / 2), yk, zm - 1.45 + i * 1.45), (0, 0, 1), UP, (1, 0, 0), th, col)
    # ---- the god's sign on the back wall, above the altar
    zw = di
    P0 = P; P = lambda x, y, z: P0(x * 1.25, 3.0 + (y - 2.95) * 1.25, z)                                                  # (drawn at four fifths of its size)
    if tl:                                                                    # the rain god's face: rings round the eyes, the curled lip, fangs, a band of feathers
        jade, w2 = lin(0x3f9f9c), lin(0xf4f0e6)
        for s in (-1, 1):
            tube(S, [P(s * 0.4 + 0.3 * math.cos(TAU * i / 14), 2.9 + 0.3 * math.sin(TAU * i / 14), zw - 0.07) for i in range(15)], 0.07, segs=6, col=jade, up=(0, 0, 1), caps=(False, False))
            disc(S, P(s * 0.4, 2.9, zw), (1, 0, 0), UP, (0, 0, -1), 0.13, lin(0x15120f), 0.05, segs=10)
            tube(S, [P(s * 0.12, 2.42, zw - 0.07), P(s * 0.5, 2.44, zw - 0.07), P(s * 0.84, 2.36, zw - 0.07), P(s * 0.98, 2.16, zw - 0.07), P(s * 0.88, 2.0, zw - 0.07), P(s * 0.74, 2.06, zw - 0.07)], 0.075, segs=6, col=jade, up=(0, 0, 1))
            for x in (0.18, 0.5):
                tube(S, [P(s * x, 2.38, zw - 0.08), P(s * x, 1.98, zw - 0.08)], [0.07, 0.015], segs=5, col=w2, up=(0, 0, 1))
            block(T_, 'flat', tuple(P(s * 0.98, 2.5, zw - 0.09)), tuple(P(s * 1.24, 3.0, zw + 0.02)), main)                                # ear plugs
        tube(S, [P(0, 3.0, zw - 0.07), P(0.06, 2.75, zw - 0.09), P(-0.06, 2.6, zw - 0.09), P(0, 2.46, zw - 0.07)], 0.07, segs=6, col=jade, up=(0, 0, 1))                 # the nose, a twisted cord
        block(T_, 'flat', tuple(P(-1.15, 3.36, zw - 0.09)), tuple(P(1.15, 3.56, zw + 0.02)), w2)
        for i in range(9): block(T_, 'flat', tuple(P(-1.12 + i * 0.26, 3.56, zw - 0.07)), tuple(P(-0.96 + i * 0.26, 4.0 - abs(i - 4) * 0.035, zw + 0.02)), (main if i % 2 else w2))
    else:                                                                     # the war god's shield with its five tufts of down, darts behind it, a banner
        for (y, x0, x1) in ((2.42, -1.25, 1.2), (2.7, -1.3, 1.25), (2.98, -1.2, 1.3)):
            tube(S, [P(x0, y, zw - 0.045), P(x1, y, zw - 0.045)], 0.028, segs=5, col=lin(0x8a6a44), up=(0, 0, 1))
            tube(S, [P(x1, y, zw - 0.045), P(x1 + 0.22, y, zw - 0.045)], [(0.07, 0.02), (0.004, 0.004)], segs=4, col=lin(0x1c1c20), up=(0, 0, 1))
            for q in (0.0, 0.1): block(T_, 'flat', tuple(P(x0 + q - 0.02, y - 0.09, zw - 0.05)), tuple(P(x0 + q + 0.05, y + 0.09, zw - 0.035)), lin(0xb02a20))
        disc(S, P(0, 2.7, zw), (1, 0, 0), UP, (0, 0, -1), 0.62, lin(0xf0eadc), 0.09, segs=18)
        tube(S, [P(0.62 * math.cos(TAU * i / 18), 2.7 + 0.62 * math.sin(TAU * i / 18), zw - 0.09) for i in range(19)], 0.045, segs=5, col=lin(0x2aa8a0), up=(0, 0, 1), caps=(False, False))
        for (x, y) in ((0, 0), (0.3, 0.3), (-0.3, 0.3), (0.3, -0.3), (-0.3, -0.3)): ball(S, tuple(P(x, 2.7 + y, zw - 0.1)), (0.1, 0.1, 0.06), lin(0xfaf6ee), segs=8, rings=5)
        for i in range(5): block(T_, 'flat', tuple(P(-0.4 + i * 0.2 - 0.07, 1.86, zw - 0.06)), tuple(P(-0.4 + i * 0.2 + 0.07, 2.12, zw - 0.02)), lin((0x2aa8a0, 0xd9a820)[i % 2]))                 # the fringe of feathers under the shield
        block(T_, 'flat', tuple(P(-0.5, 3.5, zw - 0.07)), tuple(P(0.5, 3.95, zw + 0.02)), lin(0xb02a20))                                # the banner above it
        block(T_, 'flat', tuple(P(-0.56, 3.95, zw - 0.08)), tuple(P(0.56, 4.05, zw + 0.02)), lin(0xd9a820))


def skull(S, c, u, v, n, r=0.3):
    """A skull painted and modelled on a red wall: a white round, two sockets, the nose, a row of teeth."""
    bone, dk = lin(BONE), lin(0x1a1614)
    disc(S, c, u, v, n, r, bone, 0.06, segs=12)
    q = lambda x, y, w, h: poly(S, 'flat', [c + n * 0.068 + u * (x - w) + v * (y - h), c + n * 0.068 + u * (x + w) + v * (y - h), c + n * 0.068 + u * (x + w) + v * (y + h), c + n * 0.068 + u * (x - w) + v * (y + h)], dk, n)
    q(-0.115, 0.06, 0.06, 0.065); q(0.115, 0.06, 0.06, 0.065); q(0, -0.07, 0.028, 0.04)
    for i in range(4): q(-0.12 + i * 0.08, -0.19, 0.012, 0.045)
    poly(S, 'flat', [c + n * 0.066 + u * -0.17 + v * -0.145, c + n * 0.066 + u * 0.17 + v * -0.145, c + n * 0.066 + u * 0.17 + v * -0.155, c + n * 0.066 + u * -0.17 + v * -0.155], dk, n)


def temple():
    S, T_ = Soup(), Soup(); T_.plain = S
    HS, HT = Soup(), Soup(); HT.plain = HS                                    # the half on the +x side, and then its twin
    for k in range(4): stage(HS, k)
    cheeks(HS)
    serpent(HS, HT)
    put(S, HS); mirror(S, HS); put(T_, HT); mirror(T_, HT)
    stair(S)
    shrine(S, T_, -5.8, 'tlaloc'); shrine(S, T_, 5.8, 'huitzilopochtli')
    return S, T_


def build(): return [('temple', finish('temple', *temple(), ao=(1.6, 0.6)))]
