"""Full tracing against the half-grid shortcut on Uranus at 384 rows: python3 tests/compare_bake.py"""
import os, sys, time, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import globe as GL, saturnmap as SM
k = sys.argv[1] if len(sys.argv) > 1 else 'saturn'; t = time.time(); a = GL.bake(k, 384, touch=getattr(SM, k), tag='-full', direct=True); t1 = time.time(); b = GL.bake(k, 384, touch=getattr(SM, k), tag='-half'); print(f'full {t1 - t:.0f} s, half {time.time() - t1:.0f} s'); print('spread', a.std((0, 1)), 'difference', (a - b).std((0, 1)))
