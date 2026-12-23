"""Small, fast versions of the close-ups. usage: quick.py OUTDIR NAME..."""
import sys
import scenes as s

s.W, s.H, s.STEP, s.OUT = 720, 405, 0.45, sys.argv[1]
full = s._close
s._close = lambda *a, **k: full(*a, **{**k, "ss": 1, "steps_": 110})
for n in sys.argv[2:]:
    s.SCENES[n]()
