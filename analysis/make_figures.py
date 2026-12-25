"""Builds data/figures.json from researchers' open data.

    python analysis/make_figures.py SOURCES CURVE

SOURCES holds clones of dirkseidensticker/aDRAC, mikekestemont/forgotten-books,
khipulab/open-khipu-repository and mwenge/lineara.xyz. CURVE is intcal20.14c
(it ships inside the iosacal package on PyPI). Needs numpy, pandas and openpyxl.
Checks at the end stop the script if a result stops matching the published one.
"""
import collections, json, pathlib, re, sqlite3, subprocess, sys
import numpy as np, pandas as pd

SRC, CURVE = pathlib.Path(sys.argv[1]), sys.argv[2]
rng = np.random.default_rng(20261225)
commit = lambda r: subprocess.run(["git", "-C", SRC / r, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
out = {}

# 1. Congo rainforest: summed probability of radiocarbon dates, one vote per site and century.
d = pd.read_csv(SRC / "aDRAC/aDRAC.csv")
for c in ("C14AGE", "C14STD", "LAT", "LONG"):
    d[c] = pd.to_numeric(d[c], errors="coerce")
d = d[d.CLASS.astype(str).str.match(r"^I[a-z]?$") & (d.C14AGE > 0) & (d.C14STD > 0) & d.LAT.between(-5.5, 5.5) & d.LONG.between(8, 29)]
d = d[d.C14AGE.between(0, 4000)].copy()
curve = np.array([[float(x) for x in l.split(",")[:3]] for l in open(CURVE, encoding="latin-1") if l.strip() and l[0].isdigit()])
curve = curve[np.argsort(curve[:, 0])]
bp = np.arange(0, 5000, 5)
mu, sd = np.interp(bp, curve[:, 0], curve[:, 1]), np.interp(bp, curve[:, 0], curve[:, 2])
bins, votes = {}, []
for (site), g in d.sort_values("C14AGE").groupby("SITE"):
    last, k = None, 0
    for a, s in zip(g.C14AGE, g.C14STD):
        if last is not None and a - last > 100:
            k += 1
        last = a
        p = np.exp(-((a - mu) ** 2) / (2 * (s**2 + sd**2))) / np.sqrt(s**2 + sd**2)
        bins.setdefault((site, k), []).append(p / p.sum())
by_site = collections.defaultdict(lambda: np.zeros(len(bp)))
for (site, _), ps in bins.items():
    by_site[site] += np.mean(ps, axis=0)
M = np.array(list(by_site.values()))
smooth = lambda v: np.convolve(v, np.ones(11) / 11, mode="same")
spd = smooth(M.sum(0))
boot = np.array([smooth(M[rng.integers(0, len(M), len(M))].sum(0)) for _ in range(500)])
lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
year, keep = 1950 - bp, slice(10, 640, 4)
top = spd[(year > -1000) & (year < 1600)].max()
out["congo-collapse"] = dict(year=year[keep].tolist(), mid=(spd / top)[keep].round(3).tolist(), lo=(lo / top)[keep].round(3).tolist(),
    hi=(hi / top)[keep].round(3).tolist(), dates=len(d), sites=int(d.SITE.nunique()), source="dirkseidensticker/aDRAC", commit=commit("aDRAC"))

# 2. Lost books: Chao1 estimate of works, recomputed, next to the authors' published intervals.
pub = {}
for l in (SRC / "forgotten-books/outputs/results.txt").read_text().splitlines():
    c = [x.strip(" \\") for x in l.split("&")]
    if len(c) == 12 and c[0] in ("dutch", "english", "french", "german", "icelandic", "irish"):
        pub[c[0]] = [float(x) for x in c[1:5] + c[6:]]
rows = []
for lang, v in pub.items():
    f1, f2, S, n = v[:4]
    chao = S + (n - 1) / n * f1**2 / (2 * f2)
    rows.append(dict(lang=lang.title(), seen=int(S), estimate=round(chao), works=v[4:7], docs=v[7:10], again=round(S / chao, 3)))
out["lost-books"] = dict(rows=sorted(rows, key=lambda r: -r["docs"][0]), source="mikekestemont/forgotten-books", commit=commit("forgotten-books"))

# 3. Khipu: do knots obey the base-ten rule more often than the same knots in random order?
db = sqlite3.connect(f"file:{SRC / 'open-khipu-repository/data/khipu.db'}?mode=ro", uri=True)
kn = pd.read_sql("select CORD_ID c, CLUSTER_ID g, TYPE_CODE t from knot", db)
cl = pd.read_sql("select CORD_ID c, CLUSTER_ID g, START_POS p, ORDINAL o from knot_cluster", db)
kh = pd.read_sql("select CORD_ID c, KHIPU_ID k from cord", db).drop_duplicates("c").set_index("c").k
g = kn.groupby(["c", "g"]).t.agg(lambda t: (t.iloc[0] if t.nunique() == 1 else "X", len(t))).reset_index().merge(cl, on=["c", "g"]).sort_values(["c", "p", "o"])
cords = {c: list(x) for c, x in g.groupby("c").t}
rule = lambda s: all(t == "S" and n <= 9 for t, n in s[:-1]) and s[-1][0] in "SLE" and (s[-1][0] != "S" or s[-1][1] <= 9)
multi = {c: s for c, s in cords.items() if len(s) > 1}
units = {c: s for c, s in multi.items() if any(t in ("L", "E") for t, _ in s)}
real = np.mean([rule(s) for s in units.values()])
null = [np.mean([rule([s[i] for i in rng.permutation(len(s))]) for s in units.values()]) for _ in range(30)]
per = collections.defaultdict(list)
for c, s in units.items():
    if c in kh.index: per[kh[c]].append(rule(s))
share = [np.mean(v) for v in per.values() if len(v) >= 10]
hist = np.histogram(share, bins=np.linspace(0, 1, 11))[0].tolist()
out["khipu"] = dict(cords=len(units), khipus=len(share), rule=round(float(real), 3), shuffled=round(float(np.mean(null)), 3), hist=hist, all_khipus=int(kh.nunique()),
    source="khipulab/open-khipu-repository", commit=commit("open-khipu-repository"))

# 4. Linear A: how little text there is.
txt = (SRC / "lineara.xyz/LinearAInscriptions.js").read_text()
words, docs = collections.Counter(), []
for m in re.finditer(r'"transliteratedWords": \[(.*?)\]', txt, re.S):
    w = [x for x in re.findall(r'"((?:[^"\\]|\\.)*)"', m[1]) if re.fullmatch(r"\*?[A-Z0-9₂₃]+(?:-\*?[A-Z0-9₂₃]+)+", x)]
    words.update(w); docs.append(len(w))
h = collections.Counter(min(x, 10) for x in docs)
freq = collections.Counter(min(v, 6) for v in words.values())
out["linear-a"] = dict(inscriptions=len(docs), words=sum(words.values()), distinct=len(words), once=freq[1], per_doc=[h[i] for i in range(11)],
    repeats=[freq[i] for i in range(1, 7)], source="mwenge/lineara.xyz", commit=commit("lineara.xyz"))

# Checks against published results.
i = {y: v for y, v in zip(year.tolist(), (spd / top).tolist())}
assert i[800] < 0.5 * max(i[y] for y in range(0, 400, 5)), "Congo: no fall after 400 CE"
for r in rows:
    assert abs(r["again"] - r["works"][0]) < 0.01, ("Chao1 differs from the paper", r)
assert abs(int(kh.nunique()) - 619) < 30
pathlib.Path("data").mkdir(exist_ok=True)
pathlib.Path("data/figures.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
for k, v in out.items(): print(k, {a: b for a, b in v.items() if not isinstance(b, list) or len(b) < 13})
print("lowest", min((v, y) for y, v in i.items() if 400 < y < 1300), "peak", max((v, y) for y, v in i.items() if -500 < y < 500))
