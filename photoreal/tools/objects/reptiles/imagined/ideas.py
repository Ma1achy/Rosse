"""Thirty imagined cold-blooded animals as plain records for the shared body builder. Each is a few tubes: a line with half width, height above and depth below at each point.
python3 ideas.py DIR writes DIR/im-NN.body. World, living and the one bold idea stand with each. Units: 100 is about the height of the animal."""
import math, sys
def lerp(a, b, t): return a + (b - a) * t
def spline(p, n):
    """Even points on a smooth line through p."""
    q = []; m = len(p)
    for i in range(m - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, m - 1)]
        for k in range(10):
            t = k / 10; q.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(3)))
    q.append(tuple(p[-1])); L = [0]
    for a, b in zip(q, q[1:]): L.append(L[-1] + math.dist(a, b))
    o = []; k = 0
    for i in range(n + 1):
        s = L[-1] * i / n
        while k < len(L) - 2 and L[k + 1] < s: k += 1
        t = (s - L[k]) / max(1e-9, L[k + 1] - L[k]); o.append(tuple(lerp(q[k][j], q[k + 1][j], t) for j in range(3)))
    return o
class Beast:
    def __init__(s, name, cell=.9): s.t = [f'body {name} cell={cell}', 'bone root - from=0,0,0 len=1 dir=0']; s.n = 0
    def tube(s, p, w, pair=False, k=3., kind='organ', n=None, sq=2):
        """p: points (x, y, z); w: list of (half width, up, down) or numbers, evenly spread along it."""
        n = n or min(17, max(3, 2 * (len(p) - 1))); q = spline([tuple(map(float, a)) for a in p], n); s.n += 1; nm = f'a{s.n}x'; m = '~' if pair else ''; w = [(a, a, a) if not isinstance(a, tuple) else a for a in w]; up = 'root'
        for i, (a, b) in enumerate(zip(q, q[1:])):
            d = [b[j] - a[j] for j in range(3)]; L = math.sqrt(sum(v * v for v in d)); sp = math.degrees(math.asin(max(-1, min(1, d[1] / L)))); di = math.degrees(math.atan2(d[2], d[0])); fr = f' from={a[0]:.3f},{a[2]:.3f},{a[1]:.3f}' if i == 0 else ''; steep = abs(d[2]) / L > .93; front = ' front=1,0,0' if steep and not pair else (' front=0,0,1' if pair and not steep else (' front=1,0,0' if pair else ''))
            s.t.append(f'bone {nm}{i}{m} {up}{m if i else ""} len={L:.3f} dir={di:.2f} splay={sp:.2f}{fr}{front}'); up = f'{nm}{i}'
        def at(u): x = u * (len(w) - 1); i = min(int(x), len(w) - 2); return [lerp(w[i][j], w[i + 1][j], x - i) for j in range(3)]
        s.t.append(f'loft l{s.n}{m} kind={kind} k={k}')
        for i in range(n + 1): a = at(i / n); s.t.append(f'  {nm}{min(i, n - 1)} {0 if i < n else 1} {a[1]:.3f} {a[2]:.3f} {a[0]:.3f} {sq} {sq}')
        return s
    def text(s, gap=.5): return '\n'.join(s.t + [f'skin * thick=.2 gap={gap} slide=.2 edge=2.2']) + '\n'
def legs(b, xs, z, h, r, y=9, out=10, knee=5, foot=7, pair=True):
    for i, x in enumerate(xs): b.tube([(x, y, z), (x + knee * (1 if i % 2 else -1), y + out, h * .55), (x - 1, y + out + 1, 4), (x + foot, y + out + 2, 2)], [r, r * .75, r * .5, r * .55], pair, 3)
    return b
B = {}; NOTE = {}
def kind(no, name, world, lives, bold):
    def f(g): b = Beast(f'im-{no:02d}'); g(b); B[no] = b; NOTE[no] = (name, world, lives, bold); return g
    return f
@kind(1, 'sunbook', 'SEL', 'grazer of glass turf that must take in a day of heat in an hour', 'its ribs fold open flat, a dark page to the sun')
def _(b): b.tube([(62, 0, 30), (40, 0, 26), (10, 0, 22), (-30, 0, 20), (-75, 0, 14), (-120, 0, 5)], [(5, 5, 5), (8, 7, 7), (14, 9, 9), (13, 8, 8), (5, 5, 5), 1]); b.tube([(62, 0, 30), (76, 0, 33), (92, 0, 28)], [6, (8, 7, 6), 2.5]); [b.tube([(28 - 13 * i, 6, 26), (28 - 14 * i, 22, 50 + 5 * math.sin(i)), (24 - 15 * i, 34, 78 + 10 * math.sin(i * .7 + .4))], [2.4, (1.5, 6.4, 6.4), (1, 5.4, 5.4)], True, 1.5) for i in range(5)]; legs(b, [34, -26], 20, 20, 5, 10, 14)
@kind(2, 'streamer', 'LYRE', 'holds a cliff with its tail and lets the wind lift it, straining spores', 'a snake that is its own kite')
def _(b): b.tube([(-70, 0, 0), (-62, 0, 16), (-40, 0, 40), (-10, 0, 52), (20, 0, 72), (50, 0, 78), (84, 0, 100)], [(6, 4, 4), (3, 3, 3), (4, 4, 4), (6, 9, 3), (6, 13, 3), (5, 9, 3), (3, 3, 3)], n=17); b.tube([(84, 0, 100), (92, 0, 103), (103, 0, 101)], [3.2, (4.6, 4, 3.6), 1.4]); b.tube([(-70, 0, 0), (-84, 0, 1), (-94, 0, -1)], [(6, 4, 4), 5, 2], k=2)
@kind(3, 'cistern', 'VESPER', 'walks between springs with water for its young on its back', 'carries its pond')
def _(b): b.tube([(46, 0, 40), (24, 0, 40), (-6, 0, 38), (-34, 0, 34), (-56, 0, 24)], [(11, 9, 11), (26, 15, 19), (34, 18, 21), (27, 15, 18), (7, 6, 8)], sq=2.4); [b.tube([(24 * math.cos(a) * 1.25 - 6, 25 * math.sin(a), 52), (28 * math.cos(a) * 1.3 - 6, 30 * math.sin(a), 64 + 3 * math.sin(3 * a))], [5, 3.2], k=5) for a in [i * math.tau / 12 for i in range(12)]]; b.tube([(46, 0, 40), (62, 0, 44), (78, 0, 38)], [10, (12, 9, 8), 5]); legs(b, [26, -30], 30, 34, 9, 20, 12, 4, 9)
@kind(4, 'sill', 'VESPER', 'waits for years along the edge of a shadow that never moves', 'its colour and its body are split by the light it lies in')
def _(b): b.tube([(70, 0, 14), (40, 0, 13), (0, 0, 13), (-40, 0, 12), (-90, 6, 7), (-130, 16, 3)], [(14, 5, 5), (21, 8, 6), (27, 9, 7), (20, 8, 6), (9, 6, 4), 2], sq=2.4); b.tube([(70, 0, 14), (92, 0, 14), (120, 0, 9)], [(15, 6, 6), (17, 6, 5), (8, 2, 2)]); [b.tube([(50 - 17 * i, 0, 20), (46 - 17 * i, 0, 30 + 9 * math.sin(i * .5 + .3))], [(1.5, 5, 5), .8], k=1.5) for i in range(8)]; legs(b, [36, -30], 10, 14, 5.5, 16, 18)
@kind(5, 'plumb', 'LYRE', 'hangs head down from an arch and combs the draught', 'a long neck used as a pendulum')
def _(b): b.tube([(0, 0, 104), (6, 0, 88), (4, 0, 70), (0, 0, 46), (6, 0, 24)], [(6, 6, 6), (13, 13, 11), (10, 9, 9), 3.5, 3]); b.tube([(6, 0, 24), (9, 0, 15), (18, 0, 10)], [3.5, 5.5, 2]); b.tube([(2, 6, 96), (4, 20, 106), (0, 30, 112)], [4, 3, 2], True); b.tube([(0, 0, 104), (-14, 0, 108), (-26, 0, 98)], [5, 3, 1])
@kind(6, 'tripod newt', 'SEL', 'stands in shallow cold pools on two arms and a tail', 'gills like a tree above a low body')
def _(b): b.tube([(30, 0, 40), (10, 0, 44), (-14, 0, 32), (-40, 0, 10), (-62, 0, 2)], [(8, 7, 7), (12, 10, 11), (9, 9, 9), (4, 8, 5), 1.5]); b.tube([(30, 0, 40), (44, 0, 40), (56, 0, 34)], [9, (12, 8, 6), 5]); legs(b, [16], 38, 40, 5, 8, 16); [b.tube([(26, 7, 46), (18 - 5 * i, 14 + 5 * i, 66 + 5 * i), (6 - 9 * i, 18 + 8 * i, 84 + 4 * i)], [2, 1.6, 2.6], True, 1.5) for i in range(3)]
@kind(7, 'hoop', 'LYRE', 'rolls down the gorge with the wind, climbs back by night', 'closes into a ring by holding its own tail')
def _(b): b.tube([(46 * math.cos(a), 0, 50 + 46 * math.sin(a)) for a in [-1.2 + i * .56 for i in range(11)]], [(5, 5, 5), (8, 8, 7), (9, 9, 8), (9, 9, 8), (6, 6, 6), 3], n=17); b.tube([(17, 0, 7), (28, 0, 11), (38, 0, 20)], [5, 7, 3])
@kind(8, 'lamp toad', 'VESPER', 'sits in the dark side, throat shining, and lets moths come', 'a throat as large as the rest of it')
def _(b): b.tube([(18, 0, 34), (0, 0, 38), (-24, 0, 24)], [(16, 11, 13), (20, 14, 18), (9, 8, 10)]); b.tube([(20, 0, 22), (26, 0, 16)], [(18, 17, 16), (17, 15, 14)], k=5); b.tube([(18, 0, 38), (32, 0, 42), (44, 0, 39)], [15, (17, 7, 7), 6]); legs(b, [8, -18], 24, 24, 6, 14, 16)
@kind(9, 'ladder', 'SEL', 'climbs glass stems with ten short feet, eats from the top down', 'many feet that differ: hooks before, props behind')
def _(b): b.tube([(-40, 0, 6), (-22, 0, 18), (0, 0, 40), (14, 0, 66), (34, 0, 88)], [2, (6, 6, 6), (9, 9, 9), (8, 8, 8), (6, 6, 6)]); b.tube([(34, 0, 88), (46, 0, 92), (58, 0, 86)], [6, 8, 3]); [b.tube([(x, 5, z), (x + 10, 11, z - 4), (x + 14, 9, z - 11 + i)], [2.8, 2, 1.3], True, 1.5) for i, (x, z) in enumerate([(-24, 17), (-10, 30), (2, 44), (10, 58), (20, 74)])]
@kind(10, 'wind vane', 'LYRE', 'stands on ridges and turns to face the wind', 'a sail on the tail keeps the head upwind')
def _(b): b.tube([(38, 0, 46), (10, 0, 44), (-14, 0, 44), (-40, 0, 52), (-78, 0, 66)], [(7, 7, 7), (12, 11, 11), (10, 9, 9), (4, 5, 5), 2]); b.tube([(-58, 0, 60), (-74, 0, 82), (-92, 0, 104)], [(1.6, 14, 10), (1.4, 24, 18), (1, 6, 6)], k=2); b.tube([(38, 0, 46), (54, 0, 56), (70, 0, 52)], [6, 8, 3]); legs(b, [20, -10], 40, 42, 5, 8, 7)
@kind(11, 'raft', 'VESPER', 'twenty young ride one flat old one down the river', 'the old one becomes ground')
def _(b): b.tube([(70, 0, 8), (30, 0, 9), (-20, 0, 9), (-70, 0, 6)], [(16, 3, 4), (34, 5, 5), (36, 5, 5), (10, 3, 3)], sq=2.6); b.tube([(70, 0, 8), (86, 0, 12), (100, 0, 9)], [10, (13, 6, 5), 4]); [b.tube([(40 - 22 * i, -8 + 9 * (i % 3), 15), (31 - 22 * i, -8 + 9 * (i % 3), 19), (20 - 22 * i, -6 + 9 * (i % 3), 14)], [2, 4, 1], k=.6) for i in range(5)]
@kind(12, 'needle', 'SEL', 'drills frost for salts', 'a snout longer than its body')
def _(b): b.tube([(10, 0, 38), (-10, 0, 40), (-34, 0, 26), (-56, 0, 8)], [(10, 9, 10), (14, 12, 12), (7, 7, 7), 2]); b.tube([(10, 0, 38), (26, 0, 42), (52, 0, 22), (74, 0, 2)], [8, 8, 2.2, .8]); legs(b, [4, -20], 32, 34, 5.5, 9, 11)
@kind(13, 'shingle', 'LYRE', 'lies on the lee of a slope and is taken for scree', 'plates that stand up in fear')
def _(b): b.tube([(56, 0, 14), (30, 0, 18), (0, 0, 20), (-36, 0, 14), (-70, 0, 4)], [(8, 6, 7), (17, 11, 9), (20, 13, 10), (13, 9, 8), 3]); [b.tube([(42 - 12 * i, 0, 24), (32 - 12 * i, 0, 40 + 10 * math.sin(i * .45))], [(3, 7, 5), (1, 2, 2)], k=1) for i in range(8)]; legs(b, [30, -20], 14, 16, 5, 13, 12)
@kind(14, 'two-way', 'VESPER', 'moves back and forth across the shadow line', 'a head at each end, one for light, one for dark')
def _(b): b.tube([(66, 0, 40), (34, 0, 26), (0, 0, 24), (-34, 0, 26), (-66, 0, 38)], [5, (9, 9, 9), (12, 11, 11), (9, 9, 9), 5]); b.tube([(66, 0, 40), (76, 0, 44), (88, 0, 40)], [5, 8, 3]); b.tube([(-66, 0, 38), (-78, 0, 38), (-90, 0, 32)], [5, 6, 2]); legs(b, [28, -28], 22, 22, 5, 9, 12)
@kind(15, 'chimney', 'SEL', 'keeps warm in its own breath under a cloak of skin', 'a cloak that reaches the ground')
def _(b): b.tube([(0, 0, 4), (0, 0, 40), (4, 0, 76), (10, 0, 92)], [(34, 34, 34), (24, 22, 24), (11, 10, 11), 6]); b.tube([(10, 0, 92), (20, 0, 98), (33, 0, 94)], [7, 9, 3])
@kind(16, 'bridge', 'LYRE', 'lies across a cleft as a way for its prey', 'prey walks on it')
def _(b): b.tube([(-96, 0, 34), (-60, 0, 44), (0, 0, 50), (60, 0, 44), (92, 0, 36)], [2, (7, 5, 6), (10, 6, 7), (9, 6, 7), (7, 6, 6)]); b.tube([(92, 0, 36), (104, 0, 32), (118, 0, 26)], [8, 10, 4]); legs(b, [70, 56], 40, 38, 4, 6, 6); legs(b, [-66], 40, 38, 4, 6, 6)
@kind(17, 'rain frog', 'VESPER', 'a ball until it rains', 'nearly a sphere, with hands')
def _(b): b.tube([(24, 0, 30), (0, 0, 32), (-24, 0, 26)], [(16, 16, 16), (30, 27, 27), (14, 14, 14)]); legs(b, [18, -14], 12, 12, 5, 18, 10); b.tube([(24, 0, 32), (32, 0, 32)], [15, 10])
@kind(18, 'antler salamander', 'SEL', 'feeds moss on its horns through the frost', 'a garden of branches on the skull')
def _(b): b.tube([(34, 0, 26), (8, 0, 24), (-24, 0, 22), (-56, 0, 10), (-84, 0, 3)], [(8, 7, 7), (13, 11, 11), (10, 9, 9), (4, 6, 5), 1]); b.tube([(34, 0, 26), (50, 0, 30), (64, 0, 24)], [8, 11, 5]); [b.tube([(46, 5, 36), (38 - 8 * i, 12 + 4 * i, 62 - 3 * i), (46 - 24 * i, 16 + 9 * i, 90 - 8 * i)], [3, 2.2, .8], True, 2) for i in range(3)]; legs(b, [22, -20], 20, 22, 5, 11, 13)
@kind(19, 'glass sail', 'SEL', 'warms its blood through one clear fin', 'the sun shines through it')
def _(b): b.tube([(48, 0, 28), (18, 0, 24), (-18, 0, 22), (-54, 0, 12), (-92, 0, 4)], [(7, 6, 6), (12, 10, 10), (11, 9, 9), (4, 4, 4), 1]); b.tube([(34, 0, 32), (22, 0, 60), (2, 0, 88)], [(1.6, 10, 12), (1.4, 22, 24), (1, 4, 10)], k=2); b.tube([(4, 0, 30), (-8, 0, 56), (-26, 0, 78)], [(1.6, 16, 14), (1.4, 20, 18), (1, 3, 6)], k=2); b.tube([(48, 0, 28), (62, 0, 33), (78, 0, 28)], [7, 9, 3]); legs(b, [28, -18], 20, 20, 5, 10, 13)
@kind(20, 'long wader', 'VESPER', 'walks the shallows on heron legs, tail as third', 'a lizard that forgot to be low')
def _(b): b.tube([(18, 0, 78), (0, 0, 74), (-22, 0, 66), (-46, 0, 34), (-58, 0, 4)], [(6, 6, 6), (11, 9, 10), (8, 8, 8), 3.4, 1.6]); b.tube([(18, 0, 78), (32, 0, 96), (46, 0, 104), (62, 0, 96)], [6, 4, (6, 5, 5), 1.6]); legs(b, [2], 70, 80, 4.4, 7, 3, 9, 13)
@kind(21, 'anchor', 'LYRE', 'grips rock with a sucker foot and grows upward', 'one foot')
def _(b): b.tube([(0, 0, 3), (0, 0, 14), (4, 0, 46), (0, 0, 74)], [(26, 26, 26), (9, 9, 9), (12, 11, 11), 8]); b.tube([(0, 0, 74), (8, 0, 90), (24, 0, 92)], [7, 9, 3]); b.tube([(4, 8, 62), (14, 26, 66), (30, 34, 58)], [3.5, 2.5, 1.5], True)
@kind(22, 'comb crocodile', 'VESPER', 'filters the red river with teeth of bristle', 'jaws as long as the body, thin as reeds')
def _(b): b.tube([(26, 0, 20), (-10, 0, 20), (-50, 0, 14), (-96, 0, 5)], [(10, 8, 8), (17, 12, 10), (9, 9, 7), (2, 4, 3)]); b.tube([(26, 0, 22), (44, 0, 24), (80, 0, 22), (112, 0, 26)], [9, (10, 6, 3), (4, 2, 1.6), 2]); b.tube([(34, 0, 17), (70, 0, 13), (108, 0, 13)], [7, (4, 1.6, 2), 1.4], k=1); legs(b, [18, -24], 16, 16, 5, 13, 13)
@kind(23, 'parasol', 'VESPER', 'shades its eggs from the sun that never sets', 'a frill wide as itself, held for months')
def _(b): b.tube([(20, 0, 40), (0, 0, 34), (-26, 0, 22), (-60, 0, 5)], [(8, 8, 8), (13, 12, 13), (9, 9, 9), 1.5]); b.tube([(22, 0, 48), (16, 0, 66), (8, 0, 74)], [(8, 6, 6), (40, 14, 12), (30, 3, 3)], k=3); b.tube([(20, 0, 42), (38, 0, 48), (54, 0, 42)], [8, 10, 3.5]); legs(b, [8, -18], 30, 30, 5.5, 10, 12)
@kind(24, 'thread', 'SEL', 'swims in sand of glass', 'nothing but a line, and a spade')
def _(b): b.tube([(-110, 0, 4), (-70, 20, 7), (-34, -20, 8), (4, 18, 9), (38, 0, 14)], [1, (4, 4, 4), (5, 5, 5), (6, 6, 6), (6, 6, 6)], n=17); b.tube([(38, 0, 14), (54, 0, 17), (72, 0, 10)], [6, (11, 5, 5), (6, 1.5, 1.5)])
@kind(25, 'sentinel', 'LYRE', 'stands upright to be cooled by the wind', 'a throat fan that rings in the wind')
def _(b): b.tube([(-36, 0, 3), (-16, 0, 20), (-4, 0, 50), (4, 0, 84)], [2, (9, 9, 9), (13, 12, 13), (7, 7, 7)]); b.tube([(4, 0, 84), (16, 0, 92), (32, 0, 88)], [7, 9, 3]); b.tube([(20, 0, 82), (26, 0, 62), (18, 0, 42)], [(1.6, 6, 12), (1.4, 16, 16), (1, 3, 8)], k=2); legs(b, [-6], 30, 30, 7, 9, 9, 10, 14); b.tube([(4, 10, 68), (16, 20, 54), (26, 17, 48)], [3.4, 2.4, 1.6], True)
@kind(26, 'mosaic back', 'SEL', 'a tortoise whose shell is a house of clear cells', 'windows over the gut, where plants live')
def _(b): b.tube([(36, 0, 24), (0, 0, 26), (-36, 0, 22)], [(12, 12, 9), (34, 44, 12), (12, 12, 9)], sq=2.2); b.tube([(36, 0, 24), (52, 0, 28), (66, 0, 24)], [7, 9, 4]); legs(b, [22, -22], 18, 18, 8, 22, 8)
@kind(27, 'ferryman', 'VESPER', 'rows the still lakes on four oars', 'legs that became long blades')
def _(b): b.tube([(48, 0, 24), (20, 0, 24), (-20, 0, 22), (-58, 0, 16)], [(8, 7, 7), (17, 11, 10), (14, 10, 9), 3]); b.tube([(48, 0, 24), (62, 0, 32), (78, 0, 29)], [7, 8, 3]); [b.tube([(x, 12, 22), (x + 12 * s, 38, 26), (x + 26 * s, 74, 12)], [5, (2, 5, 5), (1, 8, 8)], True, 3) for x, s in ((26, 1), (-20, -1))]
@kind(28, 'nodder', 'LYRE', 'browses hanging gardens from below', 'a head on a crane, body as the weight')
def _(b): b.tube([(-44, 0, 20), (-16, 0, 26), (10, 0, 32)], [5, (19, 16, 16), (12, 11, 11)]); b.tube([(10, 0, 32), (34, 0, 60), (42, 0, 96), (58, 0, 108), (76, 0, 98)], [10, 5.4, 3.8, (5, 5, 4), 2]); legs(b, [4, -28], 20, 20, 8, 14, 7)
@kind(29, 'mirror eel', 'SEL', 'throws sun into its own burrow to warm the eggs', 'a flat bright tail')
def _(b): b.tube([(30, 0, 4), (12, 0, 14), (-12, 0, 16), (-32, 0, 34), (-30, 0, 66)], [3, (7, 7, 7), (8, 8, 8), (5, 5, 5), 3]); b.tube([(-30, 0, 62), (-28, 0, 82), (-22, 0, 104)], [(14, 3, 3), (22, 3, 3), (9, 2, 2)], k=2)
@kind(30, 'cloak lizard', 'LYRE', 'throws itself from arches and comes down slowly', 'skin from chin to tail, spread by the ribs')
def _(b): b.tube([(52, 0, 60), (24, 0, 56), (-16, 0, 48), (-52, 0, 34), (-96, 0, 22)], [(6, 6, 6), (32, 5, 5), (38, 5, 5), (10, 4, 4), 1], sq=2.3); b.tube([(52, 0, 60), (66, 0, 66), (82, 0, 62)], [6, 8, 3]); b.tube([(28, 26, 56), (44, 40, 52), (56, 44, 50)], [4, 2.6, 1.6], True); b.tube([(-28, 24, 46), (-46, 36, 42), (-54, 38, 38)], [4, 2.6, 1.6], True)
if __name__ == '__main__':
    for n, b in B.items(): open(f'{sys.argv[1]}/im-{n:02d}.body', 'w').write(b.text())
