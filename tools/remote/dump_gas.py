import sys, os; sys.path.insert(0, os.getcwd())
import scenes as S, numpy as np
o = sys.argv[1]; os.makedirs(o, exist_ok=True); z = float(sys.argv[2])
class Done(Exception): pass
_c = S.Camera
def cam(*a, **k): k['ss'] = 2; c = _c(*a, **k); return c
S.Camera = cam; S.split = lambda c, f, *a, **k: (f(c), None); S.half = lambda c, f, *a, **k: f(c); real = S.run; got = {}
def run(fn, st, c, n, tab=None): got['o'] = real(fn, st, c, n, tab); got['tab'] = np.ctypeslib.as_array((tab or S.TAB)[1], (256, 3)); raise Done
S.run = run
for name, v in dict(zip('o-star be-star wolf-rayet carbon-star brown-dwarf white-dwarf-rubble wolf-rayet-nebula'.split(), (S.v_ostar, S.v_be, S.v_wr, S.v_carbon, S.v_brown, S.v_whitedwarf, S.v_wrneb))).items():
    try: v(z)
    except Done: pass
    T = 500 * 2e7**(np.arange(2701) / 2700); x = np.clip((np.log(T) - np.log(500)) / np.log(400) * 255, 0, 254.999); i = x.astype(int); f = (x - i)[:, None]; row = got['tab'][i] * (1 - f) + got['tab'][i + 1] * f
    np.save(f'{o}/{name}.npy', got['o']); np.concatenate([row, 0 * f], 1).astype(np.float32).tofile(f'{o}/{name}.light'); print(name, got['o'].shape, got['o'].max((0, 1)), flush=True)
