"""Try cameras in one scene without building it again. python scout.py make|look"""
import sys, pickle; from look import *; import scenes
P = os.environ.get('SCOUT', '/tmp/scout.pkl')
if sys.argv[1] == 'make':
    s = scenes.make('giants', shape=(400, 96, 480), octaves=4); p = s.planets[1]['pos']; r = math.hypot(*p[:2]); a = math.atan2(p[1], p[0]); s.zoom(.45 * r, 2.6 * r, a + .05, .62, lat=.36, shape=(300, 140, 420), octaves=5); s.many(EYE, 8e5); pickle.dump(s, open(P, 'wb'), 4)
else:
    s = pickle.load(open(P, 'rb')); p = s.planets[1]['pos']; r = math.hypot(*p[:2]); a = math.atan2(p[1], p[0]); g = lambda R, b, z: np.array([R * math.cos(b), R * math.sin(b), z]); ims = []
    for l in open(sys.argv[2]):
        v = [float(x) for x in l.split()]
        if v: c = Camera(g(r + v[0], a + v[1], v[2]), g(r + v[3], a + v[4], v[5]), fov=v[6], w=400, h=250); im = s.image(c, EYE, passes=1, q=1.2); ims.append(finish('x', im, s, c, pct=v[7], local=.7, save=False, text=l.strip()))
    tile(ims, 3).save('out/scout.png')
