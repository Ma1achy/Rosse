"""Make results/bubble_clock.json: the once-only remap of the bubble clock."""
import json
import pathlib
import numpy as np
import cosmology as co
import gas
import web

if __name__ == "__main__":
    out = pathlib.Path(__file__).with_name("results") / "bubble_clock.json"
    out.unlink(missing_ok=True)
    D = np.concatenate([gas.bubble_growth(web.linear([200 * s] * 3, [128] * 3, 8, s, False)[0], 2.0).ravel()
                        for s in (3, 4, 5)])
    q = np.concatenate([[1e-5, 1e-4, 1e-3], np.linspace(0.005, 0.995, 100)])
    raw = np.quantile(D, q)
    zs = np.linspace(4.6, 25, 4000)
    Q = gas.ionised_mean(zs)
    true = co.growth(np.interp(q, Q[::-1], zs[::-1]))
    raw = np.maximum.accumulate(raw + 1e-9 * np.arange(len(raw)))
    out.write_text(json.dumps(dict(raw=[round(float(v), 7) for v in raw], true=[round(float(v), 7) for v in true])))
    new = gas.remap_clock(D)
    for z in (5.6, 6, 7, 8, 10):
        print(z, float((new < co.growth(z)).mean()), float(gas.ionised_mean(z)))
