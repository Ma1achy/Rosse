import sys, time, numpy as np, scene as S, ringmodel as RM, develop as DV, globe as GL, closeup as NR
from trial import M, TB
o = sys.argv[1]; sysm = RM.saturn(); R = 60268e3
for tag, km, alt, pitch in (('n1', 122900, 30., -14), ('n2', 122900, 2500., -25)):
    t = time.time(); L, cov, v = NR.shot(sysm, M, TB, km * 1e3, 40., alt, 150., pitch, S.sun_at(24, 75), w=1200, h=675, ss=2, fov=65); print(tag, time.time() - t, L.max(), flush=True); DV.save(f'{o}/{tag}.png', DV.picture(L, cov, v, 9.58, 1.6)[0])
