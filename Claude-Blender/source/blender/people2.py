# The parts the people of chapters IV to IX wear besides those of people.py: the helmets and caps of Greeks, Northmen,
# soldiers of 1944, Russians, Tibetans, Spaniards and Mexica; beards and faces; garments, shields, medals.
# Same rules as people.py: absolute heights (the head's middle at 1.68, its top at 1.785; a height of makeHumanoid's
# trunk + 0.92), x the figure's left, +z its front; a colour is a key of the look or a fixed '#rrggbb'.
import math
from lib import TAU
from people import hkeys, tkeys, wskirt, _at, clamp01, HIPS, FRONT, STEEL, DARKSTEEL, GOLD, BLACK, LEATHER

BONE = '#e8dcc0'


def more(m):
    under = lambda y0: (lambda p: 0.6 if p[1] < y0 else 1.0)
    skirt = lambda rows, n=2.3: [dict(y=y, rx=rx, rz=rz, zb=rz * 1.03, n=n) for (y, rx, rz) in rows]
    bowl = lambda r, h, drop=0.03: [(0.0, h), (r * 0.5, h * 0.93), (r * 0.82, h * 0.62), (r * 0.97, h * 0.2), (r, -drop), (r - 0.007, -drop - 0.003)]

    # ---- helmets and hats ------------------------------------------------------------------------------------------
    m.part('hat:morion')                                      # the Spanish helmet: a bowl with a comb, its brim a boat that curls up fore and aft
    m.T(bowl(0.146, 0.125), STEEL, c=(0, 1.75, 0), segs=20, sz=1.07)
    m.E((0, 1.862, 0), (0.011, 0.066, 0.165), STEEL, rings=6)

    def boat(x, y, z, r, th):
        return (x, y + 0.085 * (z / 0.27) ** 2 - 0.02 * (x / 0.17) ** 2, z)
    m.T([(0.13, 0.008), (0.2, 0.0), (0.212, 0.006), (0.2, 0.014), (0.13, 0.022)], STEEL, c=(0, 1.722, 0), segs=24, sx=0.84, sz=1.3, mod=boat, tint=0.9, both=True)
    m.part('morion:plume')
    m.E((0, 1.99, -0.1), (0.04, 0.17, 0.06), 'plume', rot=(-0.5, 0, 0), rings=6)

    m.part('hat:feather')                                     # a Mexica war headdress: a band of gold, a fan of long plumes
    m.L(hkeys([1.722, 1.75, 1.782], grow=0.008), '#d9a820', segs=18, sub=1, cap0=False, cap1=False)
    for i in range(-3, 4):
        m.E((i * 0.055, 1.985 - abs(i) * 0.02, -0.05), (0.024, 0.21 - abs(i) * 0.02, 0.008), 'hatC' if i % 2 else '#2ac8c0', rot=(-0.25, 0, -i * 0.2), rings=6)

    m.part('hat:diadem')                                      # the turquoise diadem of a Mexica lord, rising to a point over the brow
    m.L(hkeys([1.72, 1.75, 1.785], grow=0.008), '#2ac8c0', segs=18, sub=1, cap0=False, cap1=False)
    m.E((0, 1.84, 0.098), (0.062, 0.105, 0.012), '#2ac8c0', rot=(-0.22, 0, 0), rings=6)
    m.E((0, 1.762, 0.122), (0.016, 0.016, 0.01), '#d9a820')

    m.part('hat:corinthian')                                  # the bronze helmet of the hoplite: all of the head, a slit for the eyes and the mouth
    m.L(hkeys([1.545, 1.565, 1.60, 1.645, 1.69, 1.74, 1.79, 1.822, 1.848], grow=0.024), 'hatC', segs=18, sub=2, cap0=False)
    m.B((0, 1.708, 0.118), (0.17, 0.024, 0.04), BLACK)
    m.B((0, 1.625, 0.118), (0.03, 0.15, 0.04), BLACK)
    m.B((0, 1.70, 0.139), (0.02, 0.06, 0.012), 'hatC')
    m.part('corinthian:crest')                                # its crest of horsehair, fore and aft
    m.E((0, 1.955, -0.03), (0.024, 0.1, 0.21), 'crestC', rings=7, segs=10)
    m.E((0, 1.80, -0.225), (0.024, 0.14, 0.045), 'crestC', rot=(0.5, 0, 0), rings=6)
    m.B((0, 1.865, -0.02), (0.03, 0.03, 0.34), 'hatC')
    m.part('corinthian:crestSide')                            # or from ear to ear: an officer
    m.E((0, 1.955, 0), (0.26, 0.1, 0.024), 'crestC', rings=7, segs=10)
    m.B((0, 1.865, 0), (0.44, 0.03, 0.035), 'hatC')

    m.part('hat:pilos')                                       # the felt cap of sailors and travellers
    m.T([(0.118, 0.0), (0.123, 0.03), (0.1, 0.1), (0.052, 0.19), (0.0, 0.215)], 'hatC', c=(0, 1.722, -0.005), segs=18, sz=1.06)

    m.part('hat:lion')                                        # the Nemean lion's head worn as a hood: its upper jaw over the brow
    m.L(hkeys([1.50, 1.56, 1.60, 1.645, 1.69, 1.74, 1.79, 1.822, 1.85], grow=0.03, front=lambda y: 0.035 if y < 1.748 else 0.14), 'hatC', segs=18, sub=2, cap0=False)
    for s in (1, -1):
        m.E((s * 0.09, 1.89, 0.0), (0.036, 0.048, 0.02), 'hatC', rot=(0, 0, -s * 0.3))
        m.E((s * 0.045, 1.80, 0.128), (0.02, 0.012, 0.01), BLACK)
        m.E((s * 0.13, 1.62, -0.02), (0.05, 0.12, 0.09), 'hatC', rings=6)
    for k in range(-3, 4): m.E((k * 0.024, 1.752, 0.133), (0.008, 0.016, 0.006), '#f0e8d0', segs=6, rings=4)
    m.E((0, 1.775, 0.145), (0.04, 0.022, 0.02), '#3a2414')

    m.part('hat:nasal')                                       # a conical iron helmet with a guard for the nose
    m.T([(0.0, 0.21), (0.03, 0.19), (0.085, 0.11), (0.132, 0.03), (0.146, -0.03), (0.139, -0.033)], STEEL, c=(0, 1.75, 0), segs=20, sz=1.05)
    m.L(hkeys([1.715, 1.75], grow=0.047), DARKSTEEL, segs=18, sub=1, cap0=False, cap1=False)
    m.B((0, 1.675, 0.128), (0.03, 0.15, 0.014), STEEL)

    def horn(s, pts, zone=BONE):
        m.L([dict(c=(s * x, y, z), rx=r) for (x, y, z, r) in pts], zone, segs=8, u=(s * 0.7, -0.7, 0), v=(0, 0, 1))
    m.part('hat:horned')                                      # a chieftain's helmet: an iron bowl, a band, two ox horns
    m.T(bowl(0.148, 0.118), STEEL, c=(0, 1.75, 0), segs=20, sz=1.05)
    m.L(hkeys([1.715, 1.755], grow=0.05), 'hornBand', segs=18, sub=1, cap0=False, cap1=False)
    m.B((0, 1.675, 0.13), (0.03, 0.15, 0.014), STEEL)
    for s in (1, -1): horn(s, [(0.12, 1.79, 0, 0.05), (0.2, 1.805, 0, 0.045), (0.262, 1.865, 0, 0.034), (0.288, 1.95, 0, 0.02), (0.292, 2.03, 0, 0.004)])

    m.part('hat:ushanka')                                     # a fur hat, its flaps tied up over the crown
    m.L(hkeys([1.705, 1.74, 1.79, 1.822, 1.852], grow=0.032), 'hatC', segs=18, sub=2, cap0=False)
    for s in (1, -1): m.E((s * 0.14, 1.775, -0.01), (0.03, 0.062, 0.095), 'hatC', rings=6)
    m.E((0, 1.778, 0.132), (0.085, 0.046, 0.022), 'hatC', rings=6)
    m.part('ushanka:star')
    m.E((0, 1.782, 0.156), (0.016, 0.016, 0.006), 'hatStar', segs=5, rings=3)

    m.part('hat:mao')                                         # a soft field cap with a short visor and a star
    m.L(hkeys([1.735, 1.77, 1.815], grow=0.022) + [dict(y=1.845, rx=0.118, rz=0.118, zb=0.125, n=2.4), dict(y=1.856, rx=0.07, rz=0.07, zb=0.075, n=2.4)], 'hatC', segs=18, sub=2, cap0=False)
    m.E((0, 1.742, 0.145), (0.085, 0.009, 0.05), 'hatC', rot=(0.25, 0, 0), tint=0.8)
    m.E((0, 1.79, 0.137), (0.015, 0.015, 0.006), 'maoStar', segs=5, rings=3)

    m.part('hat:furhat')                                      # a Khampa hat of fox fur, a red crown in it
    m.T([(0.0, 0.07), (0.1, 0.066), (0.182, 0.032), (0.196, -0.008), (0.172, -0.04), (0.11, -0.042)], 'hatC', c=(0, 1.762, -0.01), segs=18)
    m.T([(0.1, 0.0), (0.062, 0.062), (0.0, 0.1)], 'furTop', c=(0, 1.825, -0.01), segs=12)

    m.part('hat:crown')                                       # the turban of a king of Tibet
    m.L(hkeys([1.728, 1.77, 1.812], grow=0.024), '#f0ece0', segs=18, sub=1, cap0=False)
    m.T([(0.135, 0.0), (0.126, 0.07), (0.096, 0.15), (0.0, 0.156)], 'hatC', c=(0, 1.80, 0), segs=14)
    m.L(hkeys([1.722, 1.745], grow=0.03), GOLD, segs=18, sub=1, cap0=False, cap1=False)
    m.E((0, 1.978, 0), (0.03, 0.03, 0.03), GOLD)

    m.part('hat:kamilavka')                                   # an Orthodox priest's tall black hat, wider at the top
    m.T([(0.118, 0.0), (0.126, 0.0), (0.15, 0.2), (0.153, 0.212), (0.0, 0.214)], 'hatC', c=(0, 1.742, 0), segs=18)

    m.part('hat:fez')
    m.T([(0.112, 0.0), (0.128, 0.0), (0.1, 0.15), (0.0, 0.153)], 'hatC', c=(0, 1.752, 0), segs=16)
    m.B((0.07, 1.855, 0.07), (0.012, 0.11, 0.012), GOLD)
    m.E((0, 1.906, 0), (0.02, 0.008, 0.02), GOLD, segs=6, rings=3)

    m.part('hat:stahl')                                       # a steel helmet with a flared rim over ears and neck
    m.T([(0.0, 0.105), (0.08, 0.097), (0.135, 0.055), (0.154, 0.0), (0.158, -0.04), (0.176, -0.075), (0.17, -0.08), (0.15, -0.045)], 'hatC', c=(0, 1.755, -0.008), segs=20, sz=1.1,
        mod=lambda x, y, z, r, th: (x, y + (0.04 if z > 0.06 and y < -0.02 else 0.0), z), tint=under(1.70))

    m.part('hat:m1')                                          # the round helmet of the American soldier, its strap hanging
    m.T([(0.0, 0.108), (0.09, 0.098), (0.146, 0.052), (0.165, 0.0), (0.172, -0.03), (0.166, -0.036), (0.156, -0.028)], 'hatC', c=(0, 1.752, -0.005), segs=20, sz=1.1, tint=under(1.715))
    for s in (1, -1): m.B((s * 0.15, 1.66, 0.02), (0.012, 0.12, 0.014), '#3a3020')

    m.part('hat:peaked')                                      # an officer's cap
    m.T([(0.128, 0.0), (0.14, 0.05), (0.168, 0.095), (0.16, 0.11), (0.0, 0.116)], 'hatC', c=(0, 1.755, 0), segs=18, rot=(0.12, 0, 0))
    m.L(hkeys([1.735, 1.768], grow=0.032), 'peakBand', segs=18, sub=1, cap0=False, cap1=False)
    m.E((0, 1.738, 0.15), (0.09, 0.008, 0.052), BLACK, rot=(0.3, 0, 0))

    m.part('hat:pilotka')                                     # a side cap with a red star
    m.E((0, 1.80, -0.01), (0.068, 0.04, 0.13), 'hatC', rot=(0, 0, 0.12), rings=6, segs=10)
    m.E((0, 1.80, 0.12), (0.012, 0.012, 0.006), '#c81c1c', segs=5, rings=3)

    m.part('hat:beret')
    m.E((0.015, 1.80, -0.01), (0.16, 0.046, 0.16), 'hatC', rot=(0, 0, 0.1), rings=6, segs=12)
    m.E((0.0, 1.842, -0.01), (0.012, 0.012, 0.012), 'hatC')

    m.part('hat:bull')                                        # the Minotaur's head
    m.E((0, 1.69, -0.01), (0.165, 0.175, 0.175), 'hatC', segs=12, rings=8)
    m.E((0, 1.62, 0.16), (0.09, 0.072, 0.115), 'hatC', segs=10, rings=7)
    m.E((0, 1.602, 0.262), (0.09, 0.034, 0.03), '#2a1810', rings=5)
    m.E((0, 1.585, -0.02), (0.15, 0.1, 0.125), 'hatC', rings=6)
    for s in (1, -1):
        m.E((s * 0.075, 1.725, 0.15), (0.02, 0.014, 0.012), '#d81c1c')
        m.E((s * 0.2, 1.73, -0.02), (0.05, 0.028, 0.018), 'hatC', rot=(0, 0, s * 0.3))
        horn(s, [(0.14, 1.81, 0, 0.05), (0.215, 1.82, 0, 0.044), (0.275, 1.875, 0, 0.034), (0.3, 1.96, 0, 0.02), (0.3, 2.05, 0, 0.004)])
    m.T([(0.028, -0.007), (0.04, -0.007), (0.04, 0.007), (0.028, 0.007)], GOLD, c=(0, 0, 0), segs=10, rot=(math.pi / 2, 0, 0), about=(0, 0, 0), move=(0, 1.565, 0.268))

    m.part('hat:tiara')                                       # the tall crown of the Great King
    m.T([(0.135, 0.0), (0.141, 0.0), (0.152, 0.2), (0.156, 0.21), (0.0, 0.212)], 'hatC', c=(0, 1.75, 0), segs=16)
    m.L(hkeys([1.745, 1.785], grow=0.036), '#5a2a7a', segs=18, sub=1, cap0=False, cap1=False)
    m.T([(0.154, 0.0), (0.16, 0.0), (0.16, 0.025), (0.154, 0.025)], '#b01c1c', c=(0, 1.93, 0), segs=16)

    m.part('hat:wataboshi')                                   # a hood of white silk, falling behind
    m.L(hkeys([1.56, 1.60, 1.645, 1.69, 1.74, 1.79, 1.822, 1.852], grow=0.036, front=lambda y: 0.03 if y < 1.762 else 0.13), 'hatC', segs=18, sub=2, cap0=False)
    m.L([dict(y=1.62, cz=-0.1, rx=0.15, rz=0.03, zb=0.06), dict(y=1.5, cz=-0.125, rx=0.16, rz=0.03, zb=0.05), dict(y=1.39, cz=-0.14, rx=0.15, rz=0.02, zb=0.04)], 'hatC', segs=12, cap0=False, cap1=False, both=True)

    # ---- faces -----------------------------------------------------------------------------------------------------
    m.part('f:baldtop')                                       # bald on top, hair round the sides
    m.E((0, 1.735, 0.0), (0.112, 0.118, 0.125), 'skin', segs=12, rings=8)
    m.part('f:brows')
    for s in (1, -1): m.E((s * 0.046, 1.742, 0.1), (0.04, 0.014, 0.01), '#14100c', rot=(0, 0, s * 0.08), rings=4)
    m.part('f:chinbeard')                                     # a beard without a moustache
    m.L([dict(y=1.535, cz=0.045, rx=0.040, rz=0.040, zb=0.02), dict(y=1.565, cz=0.030, rx=0.072, rz=0.072, zb=0.035), dict(y=1.60, cz=0.012, rx=0.09, rz=0.1, zb=0.045),
         dict(y=1.615, cz=0.008, rx=0.094, rz=0.06, zb=0.03)], 'hair', segs=16)
    for s in (1, -1): m.E((s * 0.107, 1.64, 0.03), (0.014, 0.06, 0.028), 'hair', rings=6)
    m.part('f:horns')
    for s in (1, -1): m.E((s * 0.085, 1.875, 0), (0.022, 0.065, 0.022), '#2a2018', rot=(0, 0, -s * 0.3), rings=6)
    m.part('f:jaw')                                           # a heavy jaw and a jutting chin
    m.E((0, 1.598, 0.028), (0.115, 0.075, 0.1), 'skin', segs=10, rings=7)
    m.E((0, 1.562, 0.088), (0.056, 0.034, 0.042), 'skin', rings=6)
    m.part('f:mole')
    m.E((0.018, 1.588, 0.104), (0.008, 0.008, 0.006), '#4a3020', segs=6, rings=4)
    m.part('f:mop')                                           # a mop of hair, a fringe over the brow
    m.E((0, 1.752, -0.04), (0.15, 0.1, 0.15), 'hair', segs=12, rings=7)
    m.E((0.01, 1.795, 0.085), (0.1, 0.022, 0.035), 'hair', rot=(0, 0, -0.1), rings=5)
    for s in (1, -1): m.E((s * 0.125, 1.68, -0.03), (0.03, 0.075, 0.075), 'hair', rings=6)
    m.part('f:oneeye')                                        # the Cyclops
    m.E((0, 1.708, 0.094), (0.1, 0.034, 0.022), 'skin', rings=6)
    m.E((0, 1.722, 0.104), (0.048, 0.048, 0.03), '#f4f0e0', rings=7, segs=10)
    m.E((0, 1.722, 0.133), (0.02, 0.02, 0.01), '#101010')
    m.E((0, 1.782, 0.108), (0.08, 0.012, 0.012), 'hair', rings=4)
    m.part('f:pipe')
    m.E((0.05, 1.60, 0.155), (0.007, 0.007, 0.05), '#3a2414', rot=(0.3, 0.3, 0), segs=6, rings=5)
    m.T([(0.0, 0.0), (0.017, 0.004), (0.02, 0.04), (0.014, 0.04), (0.012, 0.012), (0.0, 0.012)], '#3a2414', c=(0.068, 1.577, 0.2), segs=8)
    m.part('f:snakes')                                        # Medusa's hair
    for i in range(9):
        a = i * 0.7; cx, cz, y = math.cos(a), math.sin(a), 1.82 + (i % 3) * 0.02
        m.L([dict(c=(cx * 0.1, y - 0.03, cz * 0.1 - 0.02), rx=0.02), dict(c=(cx * 0.14, y + 0.03, cz * 0.14 - 0.02), rx=0.017), dict(c=(cx * 0.2, y + 0.06, cz * 0.2 - 0.02), rx=0.014),
             dict(c=(cx * 0.235, y + 0.035, cz * 0.235 - 0.02), rx=0.012)], '#3a7a3a', segs=6, u=(-cz, 0, cx), v=(-cx * 0.5, 0.86, -cz * 0.5))
        m.E((cx * 0.25, y + 0.03, cz * 0.25 - 0.02), (0.02, 0.016, 0.02), '#2a5a2a', segs=6, rings=4)
    m.part('f:tie')                                           # a white collar, a necktie
    m.B((0, 1.34, 0.136), (0.036, 0.27, 0.012), 'necktie')
    m.B((0, 1.485, 0.128), (0.05, 0.04, 0.016), 'necktie')
    for s in (1, -1): m.E((s * 0.038, 1.498, 0.108), (0.04, 0.026, 0.016), '#e8e4d8', rot=(0, 0, -s * 0.4), rings=5)
    m.part('f:toothbrush')                                    # a small moustache, a lock of hair across the brow
    m.E((0, 1.632, 0.108), (0.02, 0.014, 0.01), 'hair', rings=4)
    m.E((0.035, 1.778, 0.075), (0.07, 0.03, 0.052), 'hair', rot=(0, 0, -0.3), rings=5)

    # ---- garments --------------------------------------------------------------------------------------------------
    for name in ('x:braids', 'f:braids'):                     # two short plaits by the face (some looks list them with the face, some with the garments)
        m.part(name)
        for s in (1, -1):
            m.L([dict(c=(s * 0.07, 1.62, 0.085), rx=0.02), dict(c=(s * 0.072, 1.5, 0.1), rx=0.018), dict(c=(s * 0.072, 1.36, 0.118), rx=0.013)], 'hair', segs=6)
    m.part('x:belly')
    m.E((0, 1.09, 0.04), (0.207, 0.185, 0.128), 'bellyC', segs=12, rings=8)
    m.part('x:belted')                                        # a belt over the coat, its lapels turned back
    m.L([dict(y=0.965, rx=0.19, rz=0.136, zb=0.14, n=2.5), dict(y=1.015, rx=0.189, rz=0.134, zb=0.138, n=2.5)], 'belt2', segs=18, sub=1, cap0=False, cap1=False)
    m.B((0, 0.99, 0.142), (0.05, 0.05, 0.014), '#b8a050')
    for s in (1, -1): m.E((s * 0.066, 1.42, 0.136), (0.04, 0.075, 0.01), 'coat', rot=(0, 0, -s * 0.5), rings=5, tint=1.25)
    m.part('x:brooches')                                      # shoulder straps pinned by two brooches, a string of beads between them
    for s in (1, -1):
        m.E((s * 0.085, 1.32, 0.126), (0.018, 0.12, 0.008), 'strap', rot=(-0.25, 0, 0), rings=5)
        m.E((s * 0.085, 1.34, 0.14), (0.03, 0.038, 0.014), 'brooch')
    m.B((0, 1.315, 0.143), (0.15, 0.016, 0.012), 'beads')
    m.part('x:chuba')                                         # the long coat of Tibet, trimmed with fur, a sash round the waist
    m.L(skirt([(1.0, 0.182, 0.132), (0.8, 0.216, 0.162), (0.5, 0.262, 0.202), (0.28, 0.3, 0.236)], n=2.5), 'chuba', wskirt(0.97, 0.5, 0.7, 0.45), segs=22, sub=3, cap0=False, cap1=False, both=True)
    m.L(skirt([(0.35, 0.292, 0.228), (0.28, 0.306, 0.242)], n=2.5), 'chubaFur', wskirt(0.97, 0.5, 0.7, 0.45), segs=22, sub=1, cap0=False, cap1=False)
    m.L(tkeys([0.985, 1.08, 1.22, 1.34, 1.43, 1.485], 0.022), 'chuba', segs=18, sub=2, cap0=False)
    m.L([dict(y=1.488, rx=0.1, rz=0.086, zb=0.09), dict(y=1.538, rx=0.086, rz=0.076, zb=0.08)], 'chubaFur', segs=14, sub=1, cap0=False, cap1=False)
    m.L(tkeys([0.955, 0.975, 1.05, 1.07], 0.03), 'chubaSash', segs=18, sub=1)
    m.E((0.04, 1.25, 0.152), (0.03, 0.25, 0.008), 'chubaFur', rot=(0, 0, 0.3), rings=6)
    for s, side in ((1, 'L'), (-1, 'R')):
        Ks = [dict(y=1.494, rx=0.034, rz=0.036), dict(y=1.477, rx=0.068, rz=0.072), dict(y=1.42, rx=0.08, rz=0.084), dict(y=1.31, rx=0.07, rz=0.074),
              dict(y=1.17, rx=0.064, rz=0.068, cz=-0.006), dict(y=1.03, rx=0.062, rz=0.066, cz=0.004), dict(y=0.92, rx=0.062, rz=0.066, cz=0.012)]
        for k in Ks: k['cx'] = 0.275 * s
        m.L(Ks, 'chuba', {'arm' + side: 1.0}, segs=12, grp='arm' + side)
    m.part('x:collar')                                        # a blouse showing at the neck
    m.B((0, 1.39, 0.132), (0.11, 0.15, 0.012), 'collar')
    m.L([dict(y=1.49, rx=0.08, rz=0.07, zb=0.074), dict(y=1.535, rx=0.07, rz=0.062, zb=0.066)], 'collar', segs=12, sub=1, cap0=False, cap1=False)
    m.part('x:epaulettes')
    for s, side in ((1, 'L'), (-1, 'R')): m.B((s * 0.262, 1.49, 0), (0.15, 0.03, 0.13), GOLD, {'arm' + side: 0.5, 'hips': 0.5}, grp='arm' + side)
    m.part('x:kilt')                                          # a kilt to mid-thigh, a band at its hem
    m.L(skirt([(1.0, 0.168, 0.118), (0.85, 0.21, 0.155), (0.67, 0.25, 0.186)]), 'kilt', wskirt(1.0, 0.32, 0.6, 0.4), segs=20, sub=2, cap0=False, cap1=False, both=True)
    m.L(skirt([(0.715, 0.245, 0.182), (0.67, 0.256, 0.192)]), 'kilt2', wskirt(1.0, 0.32, 0.6, 0.4), segs=20, sub=1, cap0=False, cap1=False)

    def backpelt(zone, y1=0.88):
        m.L([dict(y=1.5, rx=0.2, rz=0.1, zb=0.13), dict(y=1.4, rx=0.262, rz=0.1, zb=0.188), dict(y=1.1, rx=0.27, rz=0.1, zb=0.204), dict(y=y1, rx=0.24, rz=0.1, zb=0.196)],
            zone, segs=12, sub=2, cap0=False, cap1=False, both=True, a0=math.pi - 0.1, a1=TAU + 0.1)
    m.part('x:lionskin')                                      # the lion's skin down the back, its forepaws knotted on the chest
    backpelt('hatC')
    for s in (1, -1): m.E((s * 0.1, 1.37, 0.135), (0.045, 0.16, 0.022), 'hatC', rot=(0, 0, -s * 0.6), rings=6)
    m.part('x:medals')
    for i in range(6): m.B((0.05 + (i % 3) * 0.04, 1.37 - (i // 3) * 0.04, 0.148), (0.034, 0.03, 0.01), ('#c81c1c', '#d9b23a', '#2a5ac8')[i % 3])
    m.E((-0.09, 1.36, 0.148), (0.022, 0.022, 0.006), GOLD, segs=5, rings=3)
    m.part('x:pectoral')                                      # a priest's silver cross on its chain
    m.B((0, 1.28, 0.166), (0.012, 0.13, 0.01), '#d8dce0'); m.B((0, 1.32, 0.166), (0.08, 0.012, 0.01), '#d8dce0'); m.B((0, 1.345, 0.166), (0.05, 0.01, 0.01), '#d8dce0')
    for s in (1, -1): m.E((s * 0.05, 1.42, 0.152), (0.004, 0.1, 0.004), '#b8bcc0', rot=(0, 0, -s * 0.45), segs=6, rings=4)
    m.part('x:pelt')                                          # dressed in skins: a ruff, tufts over the shoulders, paws down the chest, a pelt behind, a kilt of fur
    m.L([dict(y=1.45, rx=0.24, rz=0.15, zb=0.16), dict(y=1.5, rx=0.225, rz=0.142, zb=0.152), dict(y=1.555, rx=0.13, rz=0.1, zb=0.11)], 'fur2', segs=14, sub=2)
    for i in range(10):
        a = i / 10 * TAU; sx, sz = math.sin(a), math.cos(a)
        m.E((sx * 0.265, 1.385, sz * 0.165 - 0.01), (0.05, 0.13, 0.05), 'fur' if i % 2 else 'fur2', rot=(sz * 0.8, 0, -sx * 0.8), segs=6, rings=5)
    for s in (1, -1):
        m.E((s * 0.17, 1.22, 0.142), (0.05, 0.18, 0.022), 'fur', rot=(0, 0, -s * 0.12), rings=6)
        m.E((s * 0.195, 1.03, 0.147), (0.06, 0.038, 0.03), 'fur2')
    backpelt('fur', 0.76)
    m.E((0.15, 0.52, -0.215), (0.1, 0.22, 0.022), 'fur', {'hips': 0.5, 'legL': 0.5}, rot=(0.15, 0, -0.09), rings=6)
    m.E((-0.16, 0.57, -0.215), (0.095, 0.17, 0.022), 'fur', {'hips': 0.5, 'legR': 0.5}, rot=(0.15, 0, 0.1), rings=6)
    m.E((0.01, 0.26, -0.235), (0.02, 0.15, 0.02), 'fur2', {'hips': 0.5, 'legL': 0.5}, rot=(0.2, 0, 0), segs=6, rings=5)
    m.L(skirt([(1.0, 0.19, 0.136), (0.9, 0.222, 0.162), (0.74, 0.27, 0.194)]), 'fur', wskirt(1.0, 0.3, 0.6, 0.4), segs=18, sub=2, cap0=False, cap1=False, both=True)
    for i in range(10):
        a = (i + 0.5) / 10 * TAU
        m.E((math.sin(a) * 0.265, 0.68, math.cos(a) * 0.188), (0.06, 0.1, 0.02), 'fur2' if i % 2 else 'fur', wskirt(1.0, 0.3, 0.6, 0.4), rot=(0, -a, 0), segs=6, rings=4)
    m.L([dict(y=0.93, rx=0.196, rz=0.14, zb=0.144, n=2.5), dict(y=0.975, rx=0.194, rz=0.138, zb=0.142, n=2.5)], 'hide', segs=18, sub=1, cap0=False, cap1=False)
    m.B((0, 0.95, 0.146), (0.06, 0.07, 0.014), '#9a8a5a')
    m.part('pelt:head')                                       # the beast's head on the shoulder
    m.E((-0.3, 1.53, 0.0), (0.085, 0.065, 0.095), 'fur', rings=6)
    m.E((-0.3, 1.505, 0.15), (0.05, 0.038, 0.065), 'fur2')
    m.E((-0.3, 1.52, 0.215), (0.022, 0.015, 0.015), '#15120f')
    for s in (1, -1):
        m.E((-0.3 + s * 0.045, 1.555, 0.095), (0.011, 0.011, 0.01), '#15120f', segs=6, rings=4)
        m.E((-0.3 + s * 0.055, 1.615, -0.03), (0.03, 0.045, 0.02), 'fur')
    m.part('x:scarf')
    m.L([dict(y=1.485, rx=0.088, rz=0.08, zb=0.084), dict(y=1.555, rx=0.085, rz=0.078, zb=0.082)], 'scarf', segs=14, sub=1, cap0=False, cap1=False)
    m.E((0.06, 1.30, 0.144), (0.035, 0.21, 0.012), 'scarf', rings=6)
    m.part('x:sash')                                          # a band across the chest
    a = 0.85; ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
    m.L([dict(c=(nx * d, 1.24 + ny * d, 0.0), rx=r, rz=0.14 + (r - 0.3) * 0.5, n=2.6) for d, r in ((-0.036, 0.292), (-0.03, 0.301), (0.03, 0.301), (0.036, 0.292))], 'sashX', segs=18, sub=1, u=(ux, uy, 0), v=(0, 0, 1))
    m.part('x:tabs')
    for s in (1, -1): m.B((s * 0.06, 1.495, 0.106), (0.05, 0.03, 0.016), '#c81c1c')

    # ---- on the arms -----------------------------------------------------------------------------------------------
    m.part('aspis')                                           # the round shield of the hoplite on the left arm, its boss
    m.T([(0.0, 0.035), (0.2, 0.028), (0.345, 0.006), (0.37, -0.008), (0.37, -0.02), (0.0, -0.02)], 'aspis', c=(0, 0, 0), segs=22, rot=(math.pi / 2, 0, 0), about=(0, 0, 0), move=(0.305, 1.0, 0.132), w={'armL': 1.0})
    m.E((0.305, 1.0, 0.168), (0.07, 0.07, 0.03), 'aspisBoss', {'armL': 1.0})
    m.T([(0.352, 0.0), (0.372, -0.004), (0.372, -0.018), (0.352, -0.018)], 'aspisBoss', c=(0, 0, 0), segs=22, rot=(math.pi / 2, 0, 0), about=(0, 0, 0), move=(0.305, 1.0, 0.142), w={'armL': 1.0})
    m.part('aspis:lambda')                                    # the letter of Sparta
    for s in (1, -1): m.E((0.305 + s * 0.076, 0.98, 0.162), (0.022, 0.185, 0.006), 'lambda', {'armL': 1.0}, rot=(0, 0, s * 0.3), rings=5)
    m.part('aspis:cross')
    m.B((0.305, 1.0, 0.16), (0.68, 0.09, 0.012), 'aspis2', {'armL': 1.0}); m.B((0.305, 1.0, 0.16), (0.09, 0.68, 0.012), 'aspis2', {'armL': 1.0})
    m.part('armband')
    m.L([dict(y=1.30, cx=0.275, rx=0.064, rz=0.068), dict(y=1.22, cx=0.275, rx=0.06, rz=0.064)], 'armband', {'armL': 1.0}, segs=12, sub=1, cap0=False, cap1=False, grp='armL')
    m.part('handBoards')                                      # a pilgrim's boards: a slab of wood under each palm, on a strap
    for s, side in ((1, 'L'), (-1, 'R')):
        m.B((s * 0.275, 0.82, -0.06), (0.12, 0.25, 0.03), 'handBoards', {'arm' + side: 1.0}, grp='arm' + side)
        m.B((s * 0.275, 0.82, -0.018), (0.135, 0.045, 0.1), '#3a2616', {'arm' + side: 1.0}, grp='arm' + side)

    # ---- on an apron -----------------------------------------------------------------------------------------------
    DR = [(0.3, 0.3, 0.262), (0.62, 0.25, 0.21), (0.93, 0.19, 0.142), (1.03, 0.160, 0.112)]
    m.part('apron:bib')
    m.B((0, 1.12, 0.142), (0.22, 0.27, 0.012), 'apron')
    m.part('apron:stripes')                                   # woven bands across it, seven of them
    for i in range(7):
        ya, yb = 0.93 - i * 0.088, 0.93 - i * 0.088 - 0.06
        K = []
        for y in (ya, yb):
            rx, rz = _at(DR, y); K.append(dict(y=y, rx=rx + 0.011, rz=rz + 0.011, n=2.3, a0=FRONT - 0.76, a1=FRONT + 0.76))
        m.L(K, 'stripe%d' % i, wskirt(1.0, 0.55), segs=12, sub=1, cap0=False, cap1=False)
