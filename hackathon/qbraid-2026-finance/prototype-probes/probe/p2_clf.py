import numpy as np, networkx as nx, time, sys, warnings
from qcore import *
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import average_precision_score
warnings.filterwarnings("ignore")
TYPS = ["CYCLE", "FAN-IN", "FAN-OUT", "SCATTER-GATHER", "GATHER-SCATTER", "BIPARTITE", "STACK"]

def benign(n, m, rng):
    kind = rng.choice(["er", "merchant", "payroll", "recip"], p=[.4, .2, .2, .2])
    E = set()
    if kind == "merchant":
        for i in rng.choice(np.arange(1, n), size=rng.integers(3, n), replace=False): E.add((int(i), 0))
    if kind == "payroll":
        for i in rng.choice(np.arange(1, n), size=rng.integers(3, n), replace=False): E.add((0, int(i)))
    # spanning-ish random tree to node 0 so ego graph is connected
    for v in range(1, n):
        u = int(rng.integers(0, v)); E.add((u, v) if rng.random() < .5 else (v, u))
    while len(E) < m:
        a, b = rng.choice(n, 2, replace=False); a, b = int(a), int(b)
        E.add((a, b))
        if kind == "recip" and rng.random() < .5: E.add((b, a))
    return E

def motif(t, rng):
    if t == "CYCLE": return cycle(int(rng.integers(3, 7)))
    if t == "FAN-IN": return fan_in(int(rng.integers(4, 8)))
    if t == "FAN-OUT": return fan_out(int(rng.integers(4, 8)))
    if t == "SCATTER-GATHER": return scatter_gather(int(rng.integers(3, 6)))
    if t == "GATHER-SCATTER": return gather_scatter(int(rng.integers(2, 4)), int(rng.integers(2, 4)))
    if t == "BIPARTITE": return bipartite(int(rng.integers(2, 4)), int(rng.integers(2, 4)))
    if t == "STACK": return stack(2, int(rng.integers(2, 4)), 2)

def make_dataset(N, prev, rng):
    data = []
    for i in range(N):
        n = int(rng.integers(8, 14)); m = int(round(n * rng.uniform(1.1, 1.8)))
        if rng.random() < prev:
            t = TYPS[i % 7] if False else TYPS[int(rng.integers(0, 7))]
            s, me = motif(t, rng)
            n = max(n, s + 2)
            perm = np.concatenate([[0], rng.permutation(np.arange(1, n))])  # motif node0 = alert (center)
            E = set((int(perm[a]), int(perm[b])) for a, b in me)
            bg = benign(n, max(n - 1, m - len(E)), rng)
            # drop a few background edges so total edge count matches benign distribution
            E |= bg
            for _ in range(int(rng.integers(1, 3))):  # noise edges
                a, b = rng.choice(n, 2, replace=False); E.add((int(a), int(b)))
            data.append((n, sorted(E), 1, t))
        else:
            data.append((n, sorted(benign(n, m, rng)), 0, "BENIGN"))
    return data

TH = [0.4, 1.1]
FEATS = {
    "A0 classical stats": lambda n, e: classical_feats(n, e),
    "A  classical+dir.cycle counts": lambda n, e: np.concatenate([classical_feats(n, e), cycle_count_feats(n, e)]),
    "B  WL-subtree(dir) hashed": lambda n, e: wl_feats(n, e),
    "C  magnetic Laplacian q=.25 (MagNet)": lambda n, e: maglap_feats(n, e, 0.25),
    "C' magnetic Laplacian q=.07": lambda n, e: maglap_feats(n, e, 0.07),
    "D  1-walker chiral": lambda n, e: walk_feats(n, e, TH, 1),
    "E  1-walker theta=0 (undirected)": lambda n, e: walk_feats(n, e, [0.0], 1),
    "F  2-walker chiral V=1": lambda n, e: walk_feats(n, e, TH, 2, 1.0),
    "F0 2-walker theta=0 V=1": lambda n, e: walk_feats(n, e, [0.0], 2, 1.0),
}
COMBOS = {"A+D": ["A  classical+dir.cycle counts", "D  1-walker chiral"],
          "A+F": ["A  classical+dir.cycle counts", "F  2-walker chiral V=1"],
          "A+D+F": ["A  classical+dir.cycle counts", "D  1-walker chiral", "F  2-walker chiral V=1"],
          "A0+D": ["A0 classical stats", "D  1-walker chiral"],
          "A0+E": ["A0 classical stats", "E  1-walker theta=0 (undirected)"],
          "A0+F": ["A0 classical stats", "F  2-walker chiral V=1"],
          "A0+B": ["A0 classical stats", "B  WL-subtree(dir) hashed"]}

def models():
    return {"LR": make_pipeline(StandardScaler(), LogisticRegression(C=0.3, class_weight="balanced", max_iter=3000)),
            "RF": RandomForestClassifier(200, min_samples_leaf=2, class_weight="balanced_subsample", n_jobs=4, random_state=0)}

res = {}; timing = {k: 0.0 for k in FEATS}
SEEDS = 5; N = 600; PREV = 0.10
for seed in range(SEEDS):
    rng = np.random.default_rng(100 + seed)
    D = make_dataset(N, PREV, rng)
    y = np.array([d[2] for d in D]); typ = np.array([d[3] for d in D])
    X = {}
    for k, fn in FEATS.items():
        t0 = time.time(); X[k] = np.nan_to_num(np.array([fn(n, e) for n, e, _, _ in D])); timing[k] += time.time() - t0
    for c, parts in COMBOS.items(): X[c] = np.hstack([X[p] for p in parts])
    skf = StratifiedKFold(5, shuffle=True, random_state=seed)
    for fk, Xf in X.items():
        for mk in ["LR", "RF"]:
            oof = np.zeros(N)
            for tr, te in skf.split(Xf, y):
                mdl = models()[mk]; mdl.fit(Xf[tr], y[tr]); oof[te] = mdl.predict_proba(Xf[te])[:, 1]
            r = res.setdefault((fk, mk), {"ALL": []})
            r["ALL"].append(average_precision_score(y, oof))
            for t in TYPS:
                msk = (typ == "BENIGN") | (typ == t)
                if (typ == t).sum() > 0:
                    r.setdefault(t, []).append(average_precision_score(y[msk], oof[msk]) / max(1e-9, 1))
    print("seed", seed, "done; positives", y.sum(), file=sys.stderr)

print("feature time per 600 graphs (s):", {k: round(v / SEEDS, 2) for k, v in timing.items()})
print(f"prevalence {PREV}; per-typology = PR-AUC on BENIGN + that typology (base rate ~{PREV/7:.3f})\n")
for mk in ["LR", "RF"]:
    print(f"### {mk}  (mean over {SEEDS} seeds; ALL shown as mean±sd)")
    print("| features | ALL | " + " | ".join(t[:8] for t in TYPS) + " |")
    print("|---" * (len(TYPS) + 2) + "|")
    for fk in list(FEATS) + list(COMBOS):
        r = res[(fk, mk)]
        print(f"| {fk} | {np.mean(r['ALL']):.3f}±{np.std(r['ALL']):.3f} | " + " | ".join(f"{np.mean(r[t]):.2f}" for t in TYPS) + " |")
    print()
