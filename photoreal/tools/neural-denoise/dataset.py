"""Clips for the denoiser's trainer: captured ones (data.mjs) and abstract layered scenes (abstract.py).

A clip is a dict of arrays in the trainer's layout; L depth layers, A materials that absorb, C = 3 bands:
  tau [T,H,W,L,A] column per layer and material   c [T,H,W,L,C] each layer's own light, as if mixed with its dust
  seen [T,H,W,L]   a [T,H,W,L,2] where the texel's content sat last frame   shear [T,H,W,L] texels its front and back slide apart
  k [C,A] opacity per unit column   at: target frames   halves [F,2,H,W,1+C] two independent exact averages of tau_V and light
Light is divided by the clip's median, so no clip carries an absolute brightness. Labels (galaxy, place, bands) are
kept apart in `label`, for splits and reports only: nothing the network reads names them.
"""
from __future__ import annotations
import json
import struct
import zlib
from pathlib import Path

import numpy as np

HOME = Path("$LAB/tmp/bakeoff/training-data")
UNSEEN = 0xFFFFFFFF


def unpack(path: Path) -> tuple[dict, dict]:
    """Header and arrays of a file written by pack.mjs."""
    b = Path(path).read_bytes()
    if b[:4] != b"RTD1":
        raise ValueError(f"not a clip file: {path}")
    n = struct.unpack("<I", b[4:8])[0]
    h, out = json.loads(b[8:8 + n]), {}
    for a in h["arrays"]:
        t = np.dtype("<" + a["type"])
        p = np.frombuffer(zlib.decompress(b[8 + n + a["at"]:8 + n + a["at"] + a["bytes"]]), np.uint8)
        out[a["name"]] = p.reshape(t.itemsize, -1).T.copy().view(t).reshape(a["shape"])
    return h, out


def phi(x):
    """(1 - e^-x) / x."""
    x = np.minimum(x, 60.0)
    return np.where(x < 1e-3, 1 - 0.5 * x, -np.expm1(-x) / np.maximum(x, 1e-4))


def compose(tau, c, k):
    """Light of layers front to back; tau [...,L,A], c [...,L,C], k [C,A] -> [...,C]."""
    x = np.einsum("...la,ca->...lc", tau, k)
    front = np.cumsum(x, -2) - x
    return (np.exp(-np.minimum(front, 700)) * phi(x) * c).sum(-2)


def _upsample(z, h, w):
    """The renderer's linear sampling of its 8 x 8 blocks."""
    def axis(n, m):
        p = np.clip((np.arange(n) + 0.5) / 8 - 0.5, 0, m - 1)
        i = np.minimum(np.floor(p).astype(int), max(m - 2, 0))
        return i, np.minimum(i + 1, m - 1), (p - i).astype(np.float32)
    y0, y1, fy = axis(h, z.shape[0])
    x0, x1, fx = axis(w, z.shape[1])
    fy, fx = fy[:, None, None], fx[None, :, None]
    return (z[y0][:, x0] * (1 - fx) + z[y0][:, x1] * fx) * (1 - fy) + (z[y1][:, x0] * (1 - fx) + z[y1][:, x1] * fx) * fy


def _camera(o):
    r = np.array([o[0:3], o[4:7], o[8:11]], np.float64)
    return dict(r=r, o=np.array([o[15], o[19], o[23]], np.float64), cx=o[3], cy=o[7], f=o[49], s=o[26])


def _before(z, now, past):
    """Previous texel position of content at axial depth z (measured from the shifted origin)."""
    sign = np.array([1.0, 1.0, -1.0])
    m = sign[:, None] * sign[None] * (past["r"] @ now["r"].T)
    d = sign * (past["r"] @ (now["o"] - past["o"]))
    h, w = z.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float64)
    q = z + now["s"]
    v = np.stack([((2 * x + 1 - now["cx"]) / now["f"])[..., None] * q, ((2 * y + 1 - now["cy"]) / now["f"])[..., None] * q, z.astype(np.float64)], -1)
    p = v @ m.T + d
    u = p[..., 2] + past["s"]
    ok = u > 0
    at = 0.5 * (np.array([past["cx"], past["cy"]]) + past["f"] * p[..., :2] / np.where(ok, u, 1)[..., None]) - 0.5
    return np.where(ok[..., None], at, -1e6).astype(np.float32)


def captured(set_dir: Path, cid: str) -> dict:
    recipe = json.loads((set_dir / "recipes" / f"{cid}.json").read_text())
    hi, x = unpack(set_dir / "inputs" / f"{cid}.td")
    ht, y = unpack(set_dir / "targets" / f"{cid}.td")
    if hi["recipe"] != ht["recipe"]:
        raise ValueError(f"{cid}: input and target come from different recipes")
    if not np.allclose(hi["k"], ht["k"], rtol=1e-5, atol=1e-7):
        raise ValueError(f"{cid}: input and target have different band opacities")
    w = x["light"]
    T, H, W, L = w.shape
    seen = w != UNSEEN
    ws = np.where(seen, w, 0)
    c = np.stack([ws & 511, (ws >> 9) & 511, (ws >> 18) & 511], -1).astype(np.float32) * np.exp2((ws >> 27).astype(np.float32) - 23)[..., None] / hi["scale"]
    cams = [_camera(o) for o in hi["cams"]]
    a, shear = np.full((T, H, W, L, 2), -1e6, np.float32), np.zeros((T, H, W, L), np.float32)
    for t in range(1, T):
        z, s = (_upsample(x["depth"][t, i].astype(np.float32), H, W) for i in (0, 1))
        a[t] = _before(z, cams[t], cams[t - 1])
        shear[t] = np.linalg.norm(_before(z + np.maximum(s, 1e-6), cams[t], cams[t - 1]) - a[t], axis=-1)
    halves = y["halves"].astype(np.float32)
    med = _level(halves)
    c /= med
    halves[..., 1:] /= med
    hand = x["hand"].copy()
    hand[..., 1:] /= med
    label = {n: recipe.get(n) for n in ("galaxy", "kind", "place", "side", "distance", "nebula", "motion", "range", "lines", "split", "crop", "speed")}
    return dict(id=cid, tau=x["tau"].astype(np.float32)[..., None], c=c, seen=seen, a=a, shear=shear, k=np.array(hi["k"], np.float32)[:, None],
                at=recipe["at"], halves=halves, hand=hand, label={**label, "source": "march", "own_k": recipe["k"] is not None}, exact=ht["exact"])


def _level(halves):
    v = halves[..., 1:].reshape(-1, halves.shape[-1] - 1)
    return np.maximum(np.median(v, 0), np.maximum(v.mean(0) * 1e-3, 1e-30)).astype(np.float32)


def ids(set_name: str) -> dict[str, dict]:
    """Clips with a whole, matched pair, by id, with their labels."""
    d, out = HOME / "sets" / set_name, {}
    for p in sorted((d / "targets").glob("*.td")):
        r = json.loads((d / "recipes" / f"{p.stem}.json").read_text())
        if any(len(q) != 7 or None in q for q in r["poses"]):
            print(f"left out: {p.stem}, its camera path is broken and waits to be made again")
        elif (d / "inputs" / p.name).exists():
            out[p.stem] = {n: r.get(n) for n in ("galaxy", "kind", "place", "side", "distance", "nebula", "motion", "range", "split")}
    of = {}
    for i, l in out.items():
        if of.setdefault(l["galaxy"], l["split"]) != l["split"]:
            raise ValueError(f"galaxy {l['galaxy']} is in two splits")
    return out


# Classes a network can be trained without and then tested on.
CLASSES = {
    "mergers": lambda l: l["kind"] in ("merger", "group"),
    "edge-on": lambda l: l["place"] == "edge-on",
    "nebulae": lambda l: bool(l["nebula"]),
    "inside": lambda l: l["side"] == "inside",
    **{f"band {b}": (lambda l, b=b: l["range"] == b) for b in ("uv", "optical", "line", "nir", "mir", "fir", "mixed")},
}


def split(labels: dict[str, dict], without: str | None = None) -> dict[str, list[str]]:
    """Clip ids for training, validation and test. `without` drops a class from the first two and tests on it alone."""
    out = {s: [i for i, l in labels.items() if l["split"] == s] for s in ("train", "val", "test")}
    if without:
        has = CLASSES[without]
        out = {s: [i for i in v if has(labels[i]) == (s == "test")] for s, v in out.items()}
    return out


# Errors are judged on a log scale, but a log of a noisy target is biased (it darkens by half the relative
# variance), and so is any root or absolute value of it. So: squared relative error, weighed by the prediction
# (which knows nothing of the target's noise), with the target's two halves on either side of the product. Its
# mean is exactly the squared error against the true answer, however few rays the halves hold.
def loss(p0, p1, h0, h1, border: int = 6, flicker: float = 1.35, colour: float = 0.25):
    """p0, p1 [H,W,C] predictions of two frames in a row; h0, h1 [2,H,W,C] their target halves (torch). In squared display levels."""
    import torch
    s = (slice(border, -border),) * 2
    def err(p, h):
        w = 60.0 / (p.detach() + 0.05)
        return [(w * (p - x))[s] for x in h]
    e0, e1 = err(p0, h0), err(p1, h1)
    cross = lambda u: (u[0] * u[1]).mean()
    d = [b - a for a, b in zip(e0, e1)]
    hue = [torch.stack([e[..., 0] - e[..., 1], e[..., 1] - e[..., 2]], -1) for e in e1]
    return cross(e0) + cross(e1) + flicker * cross(d) + colour * cross(hue)


def score(p, h, border: int = 6) -> dict:
    """Display-level errors of predictions [F,H,W,C] against halves [F,2,H,W,C], the target's own noise taken out."""
    s = (slice(None), slice(border, -border), slice(border, -border))
    lv = lambda x: 60 * np.log(np.maximum(x, 0) + 0.02)
    e = [lv(p)[s] - lv(h[:, i])[s] for i in (0, 1)]
    rms = lambda u: float(np.sqrt(max((u[0] * u[1]).mean(), 0)))
    out = dict(rms=rms(e), bias=float(0.5 * (e[0] + e[1]).mean()), target_noise=float(np.sqrt(((e[0] - e[1]) ** 2).mean() / 4)))
    out["flicker"] = rms([np.diff(x, axis=0) for x in e])
    out["colour"] = rms([x[..., :2] - x[..., 1:] for x in e])
    return out


def conditions(clip: dict) -> dict:
    """The transport conditions a clip holds, measured on its last frames. Shares are of texel-bands."""
    t = clip["at"][-1]
    late = slice(max(t - 7, 0), t + 1)
    seen = clip["seen"][late][..., None]
    n = np.maximum(seen.sum(0), 1)
    tau = (clip["tau"][late] * seen).sum(0) / n          # [H,W,L,A]
    c = (clip["c"][late] * seen).sum(0) / n               # [H,W,L,C]
    k = clip["k"]
    x = np.einsum("hwla,ca->hwlc", tau, k)
    front = np.cumsum(x, 2) - x
    lum = c * phi(x)                                      # each layer's light, before what lies in front
    share = lum / np.maximum(lum.sum(2, keepdims=True), 1e-30)
    total = x.sum(2)                                      # [H,W,C]
    place = (front + 0.5 * x) / np.maximum(total[:, :, None], 1e-9)       # share of the dust in front of each layer's light
    dusty = total > 0.7
    m = clip["halves"][-1].mean(0)[..., 0]
    grad = np.hypot(*np.gradient(np.log(m + 0.05 * m.mean() + 1e-6)))
    col = tau.sum(-1)                                     # over materials
    parts = np.sort(col / np.maximum(col.sum(-1, keepdims=True), 1e-9), -1)
    mats = tau.sum(2)
    f = lambda b: round(float(np.mean(b)), 3)
    a = clip["a"][t]
    gy, gx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    on = (col > 0.05 * col.sum(-1, keepdims=True)) & (a[..., 0] > -1e5)
    v = np.hypot(a[..., 0] - gx[..., None], a[..., 1] - gy[..., None])
    speeds = [float(np.median(v[..., l][on[..., l]])) for l in range(4) if on[..., l].mean() > 0.05]
    looks = clip["seen"].sum(0)                            # spread of one look at each layer, over all looks when the view is slow
    every = clip["tau"].sum(-1)
    mean = (every * clip["seen"]).sum(0) / np.maximum(looks, 1)
    var = (((every - mean) ** 2) * clip["seen"]).sum(0) / np.maximum(looks - 1, 1)
    one = np.sqrt(var.sum(-1)) / np.maximum(mean.sum(-1), 1e-6)
    hues = c / np.maximum(c.sum(-1, keepdims=True), 1e-30)
    apart = np.abs(hues[:, :, :3] - hues[:, :, 1:]).sum(-1) * np.minimum(share.mean(-1)[..., :3], share.mean(-1)[..., 1:])
    return dict(
        depth=float(np.median(col.sum(-1))), clear=f(total < 0.1), partly=f((total >= 0.1) & (total < 1)), thick=f((total >= 1) & (total < 4)), opaque=f(total >= 4),
        k=[round(float(v), 4) for v in k.max(-1)],
        light_in_front=f((share * (place < 0.2)).sum(2) * dusty), light_inside=f((share * ((place >= 0.2) & (place <= 0.8))).sum(2) * dusty), light_behind=f((share * (place > 0.8)).sum(2) * dusty),
        layers_overlap=f(1 - parts[..., -1] > 0.2), hot_and_cold=f(apart.max(-1) > 0.05), two_materials=f((np.sort(mats, -1)[..., -2] > 0.15 * mats.sum(-1)) if mats.shape[-1] > 1 else np.zeros(1)),
        filament=float(np.percentile(grad, 90)), smooth=f(grad < 0.03), sharp=f(grad > 0.2),
        speeds=[round(s, 3) for s in speeds], slide=float(max(speeds) - min(speeds)) if speeds else 0.0,
        noise=float(np.median(one)) if max(speeds, default=0) < 0.3 else None, held=bool(np.abs(clip["a"][t] - np.stack([gx, gy], -1)[:, :, None]).max() < 1e-3),
    )


# One bin list per condition: the coverage table counts clips whose measure falls in each.
def bins(cond: dict, label: dict) -> dict[str, list[str]]:
    some = lambda n: cond[n] > 0.1
    edge = lambda v, e, names: names[int(np.searchsorted(e, v, side="right"))]
    mix = [edge(v, [1e-9, 0.1, 0.7, 2, 5], ["none", "under 0.1", "0.1-0.7", "0.7-2", "2-5", "5-10"]) for v in cond["k"]]
    lit = {"uv": "scattered light", "optical": "scattered light", "nir": "starlight", "line": "line emission", "mir": "dust glow", "fir": "dust glow", "mixed": "mixed"}.get(label.get("range"), "abstract")
    return {
        "optical depth in band": [n for n in ("clear", "partly", "thick", "opaque") if some(n)],
        "band opacity": sorted(set(mix)),
        "opacity mix": ["even" if max(cond["k"]) < 3 * min(cond["k"]) + 1e-6 else "one band clear, one blocked" if min(cond["k"]) < 0.1 and max(cond["k"]) > 1 else "uneven"],
        "light and dust": [n.replace("_", " ") for n in ("light_in_front", "light_inside", "light_behind") if some(n)] or ["little dust"],
        "source of light": [lit],
        "layers": (["overlapping"] if some("layers_overlap") else ["one layer"]) + (["colours differ by layer"] if some("hot_and_cold") else []) + (["two materials"] if some("two_materials") else []),
        "dust structure": [n for n in ("smooth", "sharp") if some(n)] + ["medium"] * (not some("sharp") and not cond["smooth"] > 0.9),
        "fastest layer (texels a frame)": [edge(max(cond["speeds"], default=0), [0.001, 0.1, 0.7, 3], ["still", "under 0.1", "0.1-0.7", "0.7-3", "over 3"])],
        "slide between layers": [edge(cond["slide"], [0.01, 0.3, 2], ["none", "under 0.3", "0.3-2", "over 2"])],
        "one-frame noise in tau": ["moving, not measured" if cond["noise"] is None else edge(cond["noise"], [0.02, 0.1, 0.3], ["under 2%", "2-10%", "10-30%", "over 30%"])],
        "motion": [label.get("motion") or "steady"],
    }
