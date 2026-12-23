"""Quick look: python try.py <kind> <incl> [width px]"""
import sys; from look import *; import scenes
kind, w = sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 800; J = jet() if os.path.exists('cache/jet-1.npz') else None
s = scenes.make(kind, J, shape=(400, 96, 480), octaves=3)
for inc in sys.argv[2].split(','):
    c = Camera.orbit(20000, float(inc), 20, 420, w=w, h=w * 5 // 8); a = s.image(c, EYE, passes=1, packets=6e5, bg=sky(c, EYE)); finish(f'try-{kind}-{inc}', a, s, c, dist=20000, text=f'{kind} {inc}')
