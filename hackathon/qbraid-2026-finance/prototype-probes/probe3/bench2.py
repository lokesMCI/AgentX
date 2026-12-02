# Does QW carry info beyond a TOPOLOGY-ONLY classical baseline (no amounts/times)? and C_topo+Q
import sys, numpy as np, warnings; sys.path.insert(0, sys.path[0]); warnings.filterwarnings("ignore")
from bench import *
def topo(n, E):
    return classical_feats(n, E)[:11]
def run2(seed):
    rng = np.random.default_rng(1000 + seed); y = []; G = []
    for i in range(NPOOL):
        lab = int(rng.integers(8)) if rng.random() < PPOS else -1
        G.append(gen(rng, lab)); y.append(lab)
    y = np.array(y); yb = (y >= 0).astype(int); tr = np.arange(NTR); te = np.arange(NTR, NPOOL)
    Ct = np.array([topo(*g) for g in G]); Q = np.nan_to_num(np.array([walk_feats(*g) for g in G]))
    out = {}
    for k, X in (("C_topo", Ct), ("C_topo+Q", np.hstack([Ct, Q]))):
        p = gbm(seed).fit(X[tr], yb[tr]).predict_proba(X[te])[:, 1]; yt = y[te]; r = {"ALL": ap(yb[te], p)}
        for ti, tn in enumerate(TYPES):
            msk = (yt == -1) | (yt == ti); r[tn] = ap((yt[msk] == ti).astype(int), p[msk])
        out[k] = r
    return out
if __name__ == "__main__":
    with Pool(5) as P: R = P.map(run2, range(5))
    cols = ["ALL"] + TYPES
    for k in R[0]:
        print(f"| {k} | " + " | ".join(f"{np.mean([r[k][c] for r in R]):.3f}±{np.std([r[k][c] for r in R]):.02f}" for c in cols) + " |")
