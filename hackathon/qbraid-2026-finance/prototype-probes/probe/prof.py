import time, numpy as np
exec(open('p2_clf.py').read().split("res = {}")[0])
rng = np.random.default_rng(5); D = make_dataset(60, 0.1, rng)
for k, fn in FEATS.items():
    t0 = time.time(); X = np.array([fn(n, e) for n, e, _, _ in D]); print(k, round((time.time()-t0)/60*1000, 2), "ms/graph", X.shape)
y = np.array([d[2] for d in D]); 
Xb = np.random.randn(600, 200); yb = (np.random.rand(600) < .1).astype(int)
for mk, m in models().items():
    t0 = time.time(); m.fit(Xb, yb); print(mk, time.time() - t0)
