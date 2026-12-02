import numpy as np, networkx as nx, time
from qcore import *
rng = np.random.default_rng(1)
TH = [0.4, 1.1, 2.0]
def fp(n, e, k, V=0.0):
    out = []
    for th in TH:
        M, _ = (H1(n, e, th), 0) if k == 1 else Hk(n, e, th, k, V)
        lam, P = evolve_probs(M, [0.7, 1.9])
        out += list(np.round(np.sort(lam), 6)) + list(np.round(np.sort(P[0].ravel()), 6)) + list(np.round(np.sort(P[1].ravel()), 6))
    return tuple(out)
t0 = time.time()
for n, m in [(5, 6), (6, 7), (6, 8)]:
    seen = {}; graphs = []
    for r in range(6000):
        G = nx.gnm_random_graph(n, m, directed=True, seed=int(rng.integers(1e9)))
        if not nx.is_weakly_connected(G): continue
        if any(nx.is_isomorphic(G, H) for H in graphs[-0:0]): pass
        h = fp(n, list(G.edges()), 1)
        seen.setdefault(h, []).append(G)
    coll = 0; sep2 = 0; sep2V = 0; checked = 0
    for h, L in seen.items():
        # pick non-isomorphic representatives
        reps = []
        for G in L:
            if not any(nx.is_isomorphic(G, R) for R in reps): reps.append(G)
        for i in range(len(reps)):
            for j in range(i + 1, len(reps)):
                coll += 1
                a, b = list(reps[i].edges()), list(reps[j].edges())
                if fp(n, a, 2) != fp(n, b, 2): sep2 += 1
                if fp(n, a, 2, 1.0) != fp(n, b, 2, 1.0): sep2V += 1
    print(f"n={n} m={m}: distinct 1-walker fingerprints={len(seen)}, non-iso pairs w/ identical 1-walker fp={coll}, separated by 2-walker V=0: {sep2}, V=1: {sep2V}")
print("time", time.time() - t0)
