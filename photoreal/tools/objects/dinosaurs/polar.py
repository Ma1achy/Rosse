"""polar.py PLACE DISTANCE,RIGHT ...: ground points by metres ahead of the place's eye and degrees to the right of the middle of its view."""
import math, sys
v = {l.split()[0]: [float(x) for x in l.split()[1:]] for l in open(f'out/place/{sys.argv[1]}.view') if l.strip()}
e, k = v['eye'], v['look']; a = math.atan2(k[1] - e[1], k[0] - e[0]); print('faces', round(math.degrees(a)))
for s in sys.argv[2:]: d, r = map(float, s.split(',')); b = a - math.radians(r); print(s, f'at={e[0]+d*math.cos(b):.1f},{e[1]+d*math.sin(b):.1f}')
