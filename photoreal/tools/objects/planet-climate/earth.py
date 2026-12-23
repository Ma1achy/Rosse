"""Earth's own coarse heights as a crust file, and the measured maps used as a check. Reads the ITU-R digital maps (P.1511 height, P.1510 yearly
temperature, P.837-5 yearly rain, P.836-5 median water vapour) and the GLOBE land mask out of two PyPI wheels. Nothing in the wheels is run, and
none of the data is kept in the repository.   python3 -I earth.py WHEELS_DIR OUT_DIR [N]"""
import glob, io, sys, zipfile
import numpy as np
def chart(n):
    q = np.pi / 4; e = np.tan(((np.arange(n) + .5) / n * 2 - 1) * q); u, v = np.meshgrid(e, e); r = 1 / np.sqrt(u * u + v * v + 1); o = []
    for f in range(6):
        w = -np.ones_like(u) if f & 1 else np.ones_like(u); p = (w, u, v) if f < 2 else (v, w, u) if f < 4 else (u, v, w); o.append(np.stack([a * r for a in p], -1))
    return np.stack(o)
def main(src, out, n=128):
    w, g = (zipfile.ZipFile(glob.glob(f'{src}/{k}*.whl')[0]) for k in ('itur', 'global')); rd = lambda p: np.loadtxt(io.BytesIO(w.read('itur/data/' + p).replace(b',', b' '))); m = {}
    for k, (la, lo, v) in dict(topo=('1511/v1_Lat.TXT', '1511/v1_Lon.TXT', '1511/v1_TOPO_0DOT5.TXT'), temp=('1510/v0_Lat.TXT', '1510/v0_Lon.TXT', '1510/v0_Temp.txt'), rain=('837/ESARAIN_LAT_v5.TXT', '837/ESARAIN_LON_v5.TXT', '837/ESARAIN_MT_v5.TXT'), vap=('836/v5_Lat.TXT', '836/v5_Lon.TXT', '836/v5_V_50.txt')).items():
        a, o, x = rd(la)[:, 0], rd(lo)[0], np.nan_to_num(rd(v))
        if k == 'topo': x = x[1:-1, 1:-1]; a = 90 - .5 * np.arange(x.shape[0]); o = .5 * np.arange(x.shape[1])
        m[k] = (a, o % 360.001, x)
    z = np.load(io.BytesIO(g.read('global_land_mask/globe_combined_mask_compressed.npz')))['mask']; sea = z[:21600, :43200].reshape(1080, 20, 2160, 20).mean((1, 3))
    k = 4; d = chart(n * k); lat = np.degrees(np.arcsin(d[..., 2])); lon = np.degrees(np.arctan2(d[..., 1], d[..., 0])) % 360
    def at(a, o, x):
        y = np.clip((90 - lat) / 180 * (x.shape[0] - 1), 0, x.shape[0] - 1.001); s = lon / 360 * (x.shape[1] - 1); i, j = y.astype(int), s.astype(int); p, q = y - i, s - j; return (x[i, j] * (1 - p) + x[i + 1, j] * p) * (1 - q) + (x[i, j + 1] * (1 - p) + x[i + 1, j + 1] * p) * q
    mean = lambda x: x.reshape(6, n, k, n, k).mean((2, 4)); sh = mean(sea[np.clip(((90 - lat) * 6).astype(int), 0, 1079), np.clip((((lon + 180) % 360) * 6).astype(int), 0, 2159)])
    h = mean(at(*m['topo'])) * 1000
    # sea bed: no map of it here, so a shelf and a slope by the way to land
    import scipy.ndimage as nd
    land = sea < .5; w3 = np.concatenate([land, land, land], 1); dist = nd.distance_transform_edt(~w3)[:, 2160:4320] * 18.5; dep = mean(np.where(dist < 60, 120, np.minimum(4500, 120 + (dist - 60) * 18))[np.clip(((90 - lat) * 6).astype(int), 0, 1079), np.clip((((lon + 180) % 360) * 6).astype(int), 0, 2159)])
    np.concatenate([np.where(sh > .5, -dep, np.maximum(h, 1)).ravel(), sh.ravel()]).astype('<f4').tofile(f'{out}/crust.f32')
    np.savez(f'{out}/ref.npz', **{k: mean(at(*m[k])).ravel() for k in ('topo', 'temp', 'rain', 'vap')}, sea=sh.ravel())
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], *map(int, sys.argv[3:]))
