"""Three narrowing analyses. Writes data/results.json.

    python analysis/narrowings.py SOURCES

SOURCES holds clones of mwenge/lineara.xyz, lexibank/northeuralex,
khipulab/open-khipu-repository and macleginn/mythology-queries.
Needs numpy and pandas. Fixed random seed, so reruns give the same numbers.
"""
import collections, csv, json, math, pathlib, re, sqlite3, subprocess, sys
import numpy as np, pandas as pd

SRC = pathlib.Path(sys.argv[1])
rng = np.random.default_rng(20261225)
commit = lambda r: subprocess.run(["git", "-C", SRC / r, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
out = {}

# ---------------- 1. Linear A: how many "translations" does chance give? ----------------
# Linear A sign groups, read with the conventional Linear B sound values, are reduced to their
# consonants. A word in another language "matches" if its consonants fall in the same classes, in order.
# Linear B spelling drops final consonants, so the loose rule also lets the other word have one extra
# consonant at the end. Words with signs of unknown value are left out.
txt = (SRC / "lineara.xyz/LinearAInscriptions.js").read_text()
words = set()
for m in re.finditer(r'"transliteratedWords": \[(.*?)\]', txt, re.S):
    for w in re.findall(r'"((?:[^"\\]|\\.)*)"', m[1]):
        if re.fullmatch(r"[A-Z]+[0-9]?(?:-[A-Z]+[0-9]?)+", w):
            words.add(w)
CLS = {"P": "P", "B": "P", "T": "T", "D": "T", "K": "K", "Q": "K", "G": "K", "R": "R", "L": "R", "S": "S", "Z": "S",
       "M": "M", "N": "N", "W": "W", "J": "J", "Y": "J"}
def la_skeleton(w):
    out = []
    for syl in w.split("-"):
        syl = syl.rstrip("0123456789")
        cons = re.match(r"[^AEIOU]*", syl)[0]
        for ch in cons:
            if ch not in CLS: return None
            out.append(CLS[ch])
    return "".join(out)
la = {w: la_skeleton(w) for w in sorted(words)}  # sorted, so the shuffles below do not depend on set order
la = {w: s for w, s in la.items() if s and len(s) >= 2}
IPA = [("P", "pbfɸβ"), ("T", "tdθðʈɖ"), ("K", "kgqɢxɣχʁcɟ"), ("R", "rlɾɹɫʎʀɽɭ"), ("S", "szʃʒɕʑʂʐ"),
       ("M", "mɱ"), ("N", "nɲŋɳ"), ("W", "wvʋ"), ("J", "j")]
IPAC = {c: k for k, cs in IPA for c in cs}
def ipa_skeleton(segs):
    out = []
    for seg in segs.split():
        base = seg[0]
        if seg.startswith(("ts", "dz", "tʃ", "dʒ", "tɕ", "dʑ")): out.append("S"); continue
        if base in IPAC: out.append(IPAC[base])
    return "".join(out)
langs = {r["ID"]: r for r in csv.DictReader(open(SRC / "northeuralex/cldf/languages.csv"))}
lex = collections.defaultdict(set)
for r in csv.DictReader(open(SRC / "northeuralex/cldf/forms.csv")):
    s = ipa_skeleton(r["Segments"])
    if len(s) >= 2: lex[r["Language_ID"]].add(s)
def rate(skels, vocab, loose):
    hit = 0
    for s in skels:
        if s in vocab or (loose and any(v[:-1] == s for v in vocab if len(v) == len(s) + 1)): hit += 1
    return hit / len(skels)
sk = list(la.values())
shuffled = []
for _ in range(20):  # fake Linear A: the same consonants, shuffled between words
    pool = list("".join(sk)); rng.shuffle(pool); i = 0; fake = []
    for s in sk: fake.append("".join(pool[i:i + len(s)])); i += len(s)
    shuffled.append(fake)
rows = []
for lid, vocab in lex.items():
    loose_vocab = {v[:-1] for v in vocab}
    strict = sum(s in vocab for s in sk) / len(sk)
    loose = sum(s in vocab or s in loose_vocab for s in sk) / len(sk)
    fake = np.mean([sum(s in vocab or s in loose_vocab for s in f) / len(f) for f in shuffled[:5]])
    long=[x for x in sk if len(x)>=3]
    loose3=sum(x in vocab or x in loose_vocab for x in long)/len(long)
    rows.append(dict(id=lid, loose3=round(loose3,3), name=langs[lid]["Name"], family=langs[lid]["Family"], words=len(vocab), strict=round(strict, 3), loose=round(loose, 3), fake=round(float(fake), 3)))
rows.sort(key=lambda r: -r["loose"])
# Positive control: Finnish words spelled the way Linear B would (final consonant dropped), matched by
# consonants alone against every language. If the method can detect relatedness, Finnish's relatives should top the list.
fin = sorted({s[:-1] if len(s) > 2 else s for s in lex["fin"]})
fin = [s for s in fin if len(s) >= 2][:len(sk)]
ctrl = []
for lid, vocab in lex.items():
    if lid == "fin": continue
    lv = vocab | {v[:-1] for v in vocab}
    ctrl.append((round(sum(s in lv for s in fin) / len(fin), 3), lid, langs[lid]["Name"], langs[lid]["Subfamily"]))
ctrl.sort(reverse=True)
finnic = [i + 1 for i, c in enumerate(ctrl) if c[3] == "Finnic"]
L = np.array([r["loose"] for r in rows])
out["linear-a"] = dict(la_words=len(la), languages=len(rows), median_loose=round(float(np.median(L)), 3), median_strict=round(float(np.median([r["strict"] for r in rows])), 3),
    la_words3=sum(len(x)>=3 for x in sk), median_loose3=round(float(np.median([r["loose3"] for r in rows])),3), lo=round(float(L.min()), 3), hi=round(float(L.max()), 3), semitic=[r for r in rows if r["id"] in ("arb", "heb")],
    rank={r["id"]: i + 1 for i, r in enumerate(rows) if r["id"] in ("arb", "heb", "ell", "jpn", "eus", "fin")},
    fake_vs_real=round(float(np.mean([r["fake"] for r in rows]) / np.mean(L)), 3), hist=np.histogram(L, bins=np.linspace(0, .6, 13))[0].tolist(),
    control=dict(words=len(fin), top=[dict(rate=c[0], name=c[2], sub=c[3]) for c in ctrl[:8]], finnic_ranks=finnic, median=round(float(np.median([c[0] for c in ctrl])), 3)), rows=rows, source=["mwenge/lineara.xyz", commit("lineara.xyz"), "lexibank/northeuralex", commit("northeuralex")])

# ---------------- 2. Khipu: who recorded the rule-breakers? ----------------
db = sqlite3.connect(f"file:{SRC / 'open-khipu-repository/data/khipu.db'}?mode=ro", uri=True)
kn = pd.read_sql("select CORD_ID c, CLUSTER_ID g, TYPE_CODE t from knot", db)
cl = pd.read_sql("select CORD_ID c, CLUSTER_ID g, START_POS p, ORDINAL o from knot_cluster", db)
kh = pd.read_sql("select CORD_ID c, KHIPU_ID k from cord", db).drop_duplicates("c").set_index("c").k
meta = pd.read_sql("select KHIPU_ID k, INVESTIGATOR_NUM inv, MUSEUM_NAME museum, PROVENANCE prov, REGION region from khipu_main", db).set_index("k")
g = kn.groupby(["c", "g"]).t.agg(lambda t: (t.iloc[0] if t.nunique() == 1 else "X", len(t))).reset_index().merge(cl, on=["c", "g"]).sort_values(["c", "p", "o"])
cords = {c: list(x) for c, x in g.groupby("c").t}
rule = lambda s: all(t == "S" and n <= 9 for t, n in s[:-1]) and s[-1][0] in "SLE" and (s[-1][0] != "S" or s[-1][1] <= 9)
per = collections.defaultdict(list)
for c, s in cords.items():
    if len(s) > 1 and any(t in ("L", "E") for t, _ in s) and c in kh.index: per[kh[c]].append(rule(s))
k = pd.DataFrame([(kid, np.mean(v), len(v)) for kid, v in per.items() if len(v) >= 10], columns=["k", "share", "n"]).set_index("k").join(meta)
k["recorder"] = k.inv.fillna("").str.extract(r"^([A-Za-z]+)")[0].str.upper().fillna("?")
for col in ("museum", "prov", "region"): k[col] = k[col].fillna("?").replace("", "?")
def eta2(col, d=k):
    grp = d.groupby(col).share; m = d.share.mean()
    return float((grp.count() * (grp.mean() - m) ** 2).sum() / ((d.share - m) ** 2).sum())
def perm_p(col, n=2000):
    obs = eta2(col); d = k.copy(); hits = 0; null = []
    for _ in range(n):
        d["share"] = rng.permutation(k.share.values); e = eta2(col, d); null.append(e); hits += e >= obs
    return (hits + 1) / (n + 1), float(np.mean(null))
groups = {}
for col in ("recorder", "museum", "prov", "region"):
    sizes = k[col].value_counts()
    p, null = perm_p(col)
    groups[col] = dict(eta2=round(eta2(col), 3), null=round(null, 3), p=round(p, 4), groups=int(len(sizes)))
low = k[k.share < .5]
by_rec = k.groupby("recorder").agg(khipus=("share", "size"), mean=("share", "mean"), low=("share", lambda s: int((s < .5).sum()))).sort_values("khipus", ascending=False)
out["khipu"] = dict(khipus=len(k), low=len(low), tests=groups, recorders=[dict(code=i, khipus=int(r.khipus), mean=round(float(r["mean"]), 3), low=int(r.low)) for i, r in by_rec.iterrows()],
    low_by_recorder=low.recorder.value_counts().to_dict(), source=["khipulab/open-khipu-repository", commit("open-khipu-repository")])

# ---------------- 3. Flood motifs: do they travel with language families or with neighbours? ----------------
B = list(csv.DictReader(open(SRC / "mythology-queries/data/berezkin_new.csv"), delimiter="\t"))
names = dict(json.load(open(SRC / "mythology-queries/data/new_motif_list.json")))
motifs = [m for m in names if m in B[0]]
lat = np.radians([float(r["latit"]) for r in B]); lon = np.radians([float(r["longit"]) for r in B])
fam = np.array([r["lang1"].strip() or "?" for r in B]); sub = np.array([(r["lang1"] + "/" + r["lang2"]).strip() for r in B])
X = np.array([[r[m] == "1" for m in motifs] for r in B], dtype=bool)
dist = 6371 * np.arccos(np.clip(np.sin(lat)[:, None] * np.sin(lat) + np.cos(lat)[:, None] * np.cos(lat) * np.cos(lon[:, None] - lon), -1, 1))
iu = np.triu_indices(len(B), 1); dd = dist[iu]
real = (fam[:, None] == fam)[iu] & (fam[iu[0]] != "isolate") & (fam[iu[0]] != "?")
near_other = (dd < 1000) & ~real
far_same = (dd > 3000) & real
def signal(j):
    x = X[:, j]; base = x.mean()
    both = (x[:, None] & x)[iu]; either = (x[:, None] | x)[iu]
    def share(mask):
        e = either[mask].sum(); return both[mask].sum() / e if e else np.nan
    return share(near_other), share(far_same), base
sig = {m: signal(j) for j, m in enumerate(motifs) if 15 <= X[:, j].sum()}
nb = np.array([v[0] for v in sig.values()]); fs = np.array([v[1] for v in sig.values()])
ratio = {m: (v[1] / v[0] if v[0] else np.nan) for m, v in sig.items()}
allr = np.array([r for r in ratio.values() if np.isfinite(r)])
flood = ["c2_3", "c4_3", "c5a_3", "c7_3", "c10_7"]
fl = []
for m in flood:
    a = sig[m]; pct = float((allr < ratio[m]).mean())
    areas = len({r["areas1"] for r, x in zip(B, X[:, motifs.index(m)]) if x})
    fl.append(dict(code=m, name=names[m], traditions=int(X[:, motifs.index(m)].sum()), near=round(float(a[0]), 3), far_family=round(float(a[1]), 3), ratio=round(float(ratio[m]), 3), percentile=round(pct, 3), areas=areas))
out["flood-myths"] = dict(traditions=len(B), motifs=len(sig), median_ratio=round(float(np.median(allr)), 3), q=[round(float(x), 3) for x in np.percentile(allr, [10, 25, 75, 90])],
    hist=np.histogram(np.log2(allr[allr > 0]), bins=np.arange(-5, 3.5, .5))[0].tolist(), flood=fl, source=["macleginn/mythology-queries", commit("mythology-queries")])

pathlib.Path("data/results.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
la_ = out["linear-a"]; print("LINEAR A", {k: v for k, v in la_.items() if k not in ("rows", "hist")})
print("top", la_["rows"][:6], "bottom", la_["rows"][-3:])
print("KHIPU", out["khipu"])
print("FLOOD", {k: v for k, v in out["flood-myths"].items() if k != "hist"})
