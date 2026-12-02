import numpy as np, networkx as nx, time
from qcore import *
rng = np.random.default_rng(1)
TH = [0.4, 1.1, 2.0]
def pot(n, e):
    G = nx.DiGraph(); G.add_nodes_from(range(n)); G.add_edges_from(e)
    return np.array([(G.out_degree(i) - G.in_degree(i)) / max(1, G.degree(i)) for i in range(n)])
def fp(n, e, k, V=0.0, eps=0.0):
    out = []
    for th in TH:
        M, B = (H1(n, e, th), [(i,) for i in range(n)]) if k == 1 else Hk(n, e, th, k, V)
        if eps:
            p = pot(n, e); M = M + np.diag([eps * sum(p[i] for i in S) for S in B])
        lam, P = evolve_probs(M, [0.7, 1.9])
        out += list(np.round(np.sort(lam), 6)) + list(np.round(np.sort(P[0].ravel()), 6)) + list(np.round(np.sort(P[1].ravel()), 6))
    return tuple(out)
def equiv(G, R):
    return nx.is_isomorphic(G, R) or nx.is_isomorphic(G.reverse(), R)
for n, m in [(5, 6), (6, 7), (6, 8), (7, 9)]:
    seen = {}
    for r in range(5000):
        G = nx.gnm_random_graph(n, m, directed=True, seed=int(rng.integers(1e9)))
        if not nx.is_weakly_connected(G): continue
        seen.setdefault(fp(n, list(G.edges()), 1), []).append(G)
    coll = sep2 = sep2V = 0; ex = None
    for h, L in seen.items():
        reps = []
        for G in L:
            if not any(equiv(G, R) for R in reps): reps.append(G)
        for i in range(len(reps)):
            for j in range(i + 1, len(reps)):
                coll += 1; a, b = list(reps[i].edges()), list(reps[j].edges())
                s = fp(n, a, 2) != fp(n, b, 2); sep2 += s
                sep2V += fp(n, a, 2, 1.0) != fp(n, b, 2, 1.0)
                if ex is None: ex = (a, b, s)
    print(f"n={n} m={m}: classes={len(seen)}; non-iso (mod reversal) pairs w/ identical 1-walker fp={coll}; separated by 2-walker V=0: {sep2}, V=1: {sep2V}; example {ex}")
# reversal check with on-site net-flow potential
n, e = fan_out(5); n2, e2 = fan_in(5)
print("fan-in vs fan-out, 1-walker fp equal (no potential):", fp(n, e, 1) == fp(n2, e2, 1), "| with net-flow potential eps=0.5:", fp(n, e, 1, eps=0.5) == fp(n2, e2, 1, eps=0.5))
n, e = scatter_gather(3); n2, e2 = gather_scatter(1, 3)
