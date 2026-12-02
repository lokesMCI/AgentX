import sys, json, time, warnings, numpy as np
from multiprocessing import Pool
sys.path.insert(0, sys.path[0])
from gen import *
from sklearn.metrics import average_precision_score as ap
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
import lightgbm as lgb
warnings.filterwarnings("ignore")
NPOOL, NTR, PPOS = 7000, 4000, 0.12

def feats(seed):
    rng = np.random.default_rng(1000 + seed); y = []; G = []
    for i in range(NPOOL):
        lab = int(rng.integers(8)) if rng.random() < PPOS else -1
        G.append(gen(rng, lab)); y.append(lab)
    F = {"C": np.array([classical_feats(*g) for g in G]),
         "Q": np.array([walk_feats(*g) for g in G]),
         "Q_theta0": np.array([walk_feats(*g, thetas=(0.0,)) for g in G]),
         "Q_nopot": np.array([walk_feats(*g, pot=False) for g in G])}
    F["C+Q"] = np.hstack([F["C"], F["Q"]])
    return {k: np.nan_to_num(v) for k, v in F.items()}, np.array(y)

def gbm(seed): return lgb.LGBMClassifier(n_estimators=300, learning_rate=0.05, num_leaves=15, min_child_samples=10,
                                        subsample=0.8, subsample_freq=1, colsample_bytree=0.8, verbose=-1, n_jobs=1, random_state=seed)
def lr(seed): return make_pipeline(StandardScaler(), LogisticRegression(C=0.3, max_iter=3000))

def run(seed):
    t = time.time(); F, y = feats(seed); out = {"feat_s": time.time() - t, "per": {}, "lc": {}}
    yb = (y >= 0).astype(int); tr = np.arange(NTR); te = np.arange(NTR, NPOOL)
    for k, X in F.items():
        m = gbm(seed).fit(X[tr], yb[tr]); p = m.predict_proba(X[te])[:, 1]; yt = y[te]
        r = {"ALL": ap(yb[te], p)}
        for ti, tn in enumerate(TYPES):
            msk = (yt == -1) | (yt == ti); r[tn] = ap((yt[msk] == ti).astype(int), p[msk])
        out["per"][k] = r
    rng = np.random.default_rng(seed); pos = tr[yb[tr] == 1]; neg = tr[yb[tr] == 0]
    for npos in (30, 100, 300):
        for rep in range(3):
            sp = rng.choice(pos, min(npos, len(pos)), replace=False); sn = rng.choice(neg, int(npos * (1 - PPOS) / PPOS), replace=False)
            idx = np.r_[sp, sn]
            for k in ("C", "Q", "Q_theta0", "Q_nopot", "C+Q"):
                for mn, mk in (("gbm", gbm), ("lr", lr)):
                    m = mk(seed).fit(F[k][idx], yb[idx]); s = ap(yb[te], m.predict_proba(F[k][te])[:, 1])
                    out["lc"].setdefault(f"{mn}|{k}|{npos}", []).append(s)
    out["npos_train"] = int(len(pos)); out["base_rate_test"] = float(yb[te].mean())
    return out

if __name__ == "__main__":
    with Pool(5) as P: R = P.map(run, range(5))
    json.dump(R, open(sys.path[0] + "/bench_out.json", "w"))
    print("feat time per seed (s):", [round(r["feat_s"]) for r in R], "train pos", R[0]["npos_train"], "base", R[0]["base_rate_test"])
    keys = list(R[0]["per"].keys()); cols = ["ALL"] + TYPES
    print("| features | " + " | ".join(cols) + " |")
    for k in keys:
        print(f"| {k} | " + " | ".join(f"{np.mean([r['per'][k][c] for r in R]):.3f}±{np.std([r['per'][k][c] for r in R]):.02f}" for c in cols) + " |")
    print("\nlearning curve (test PR-AUC, mean over 5 seeds x 3 subsamples)")
    for mn in ("gbm", "lr"):
        for k in ("C", "Q", "Q_theta0", "Q_nopot", "C+Q"):
            print(mn, k, " ".join(f"{npos}:{np.mean(sum([r['lc'][f'{mn}|{k}|{npos}'] for r in R], [])):.3f}±{np.std([np.mean(r['lc'][f'{mn}|{k}|{npos}']) for r in R]):.03f}" for npos in (30, 100, 300)))
