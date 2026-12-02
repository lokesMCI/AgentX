import sys, numpy as np; sys.argv=[sys.argv[0], sys.argv[1]]
exec(open("critic/holo.py").read().split("FE = {")[0])
# gating test: flux response |dP| summed over centre column, theta=1.1 vs 0, t=2 ; pos vs hard-neg vs plain-neg
rng = np.random.default_rng(7); out = {}
for lab, pos, hard in [("POS conserving cycle", 1, 0), ("HARD random-amt cycle", 0, 1), ("plain benign", 0, 0)]:
    for mode in ("amt", "pot"):
        v = [walk(*gen(rng, pos, hard), mode) for _ in range(300)]
        v = np.array(v); out[(lab, mode)] = v
        # index: theta block 2 (1.1), time idx 2 (t=2): feature 3 = |dP centre col|
        i = 2 * 20 + 2 * 5 + 3
        print(f"{lab:24s} {mode:4s} centre flux response mean {v[:, i].mean():.3f}  median {np.median(v[:, i]):.3f}")
# phase ablation for Q2: keep only theta=0 block
from sklearn.linear_model import LogisticRegression; from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline; from sklearn.model_selection import StratifiedKFold; from sklearn.metrics import average_precision_score
r0, r1 = [], []
for seed in range(4):
    rng = np.random.default_rng(seed); G=[]; y=[]
    for i in range(700):
        pos = rng.random() < .1; hard = (not pos) and rng.random() < .4; G.append(gen(rng,pos,hard)); y.append(int(pos))
    y=np.array(y); X=np.nan_to_num(np.array([walk(*g,"pot") for g in G]))
    for cols, r in ((slice(0,20), r0), (slice(0,60), r1)):
        oof=np.zeros(len(y))
        for tr,te in StratifiedKFold(5,shuffle=True,random_state=seed).split(X,y):
            m=make_pipeline(StandardScaler(),LogisticRegression(C=.3,max_iter=3000)).fit(X[tr][:,cols],y[tr]); oof[te]=m.predict_proba(X[te][:,cols])[:,1]
        r.append(average_precision_score(y,oof))
print(f"Q2 theta=0 only PR-AUC {np.mean(r0):.3f}±{np.std(r0):.3f} | Q2 with chiral phases {np.mean(r1):.3f}±{np.std(r1):.3f}")
