"""Do expansion-rate measurements that avoid Cepheid stars side with the early or the late universe?

    python analysis/hubble.py      (writes data/hubble.json; no downloads)

Every value is quoted from the paper named beside it. Asymmetric errors are averaged, and separate
error terms are added in quadrature. This is arithmetic on published numbers, not a reanalysis.
"""
import json, math
M = [
    dict(name="Planck CMB, 2018", kind="early", cepheid=False, h0=67.4, err=0.5, src="https://arxiv.org/abs/1807.06209"),
    dict(name="SH0ES, Cepheids, 2022", kind="late", cepheid=True, h0=73.04, err=1.04, src="https://arxiv.org/abs/2112.04510"),
    dict(name="Distance Network, 2026", kind="late", cepheid=True, h0=73.50, err=0.81, src="https://arxiv.org/abs/2510.23823"),
    dict(name="CCHP, red giants, 2024", kind="late", cepheid=False, h0=70.39, err=math.sqrt(1.22**2 + 1.33**2 + 0.70**2), src="https://arxiv.org/abs/2408.06153"),
    dict(name="TDCOSMO, lensing, 2026", kind="late", cepheid=False, h0=71.1, err=(2.4 + 2.3) / 2, src="https://arxiv.org/abs/2610.19598"),
]
free = [m for m in M if m["kind"] == "late" and not m["cepheid"]]
w = [1 / m["err"] ** 2 for m in free]
mean = sum(m["h0"] * x for m, x in zip(free, w)) / sum(w); err = 1 / math.sqrt(sum(w))
gap = lambda a, ea, b, eb: abs(a - b) / math.hypot(ea, eb)
planck, shoes = M[0], M[1]
out = dict(measurements=[{**m, "err": round(m["err"], 2)} for m in M], free=dict(h0=round(mean, 2), err=round(err, 2)),
    vs_planck=round(gap(mean, err, planck["h0"], planck["err"]), 2), vs_shoes=round(gap(mean, err, shoes["h0"], shoes["err"]), 2),
    shoes_vs_planck=round(gap(shoes["h0"], shoes["err"], planck["h0"], planck["err"]), 2))
# How precise would the Cepheid-free average need to be to sit 3 sigma from one camp?
need = None
for e in [x / 100 for x in range(200, 10, -1)]:
    if max(gap(mean, e, planck["h0"], planck["err"]), gap(mean, e, shoes["h0"], shoes["err"])) >= 3: need = e; break
out["needed_err"] = need
json.dump(out, open("data/hubble.json", "w"), separators=(",", ":")); open("data/hubble.json", "a").write("\n")
print(out["free"], out["vs_planck"], out["vs_shoes"], out["shoes_vs_planck"], need)
