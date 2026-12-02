import numpy as np, time, networkx as nx, scipy.sparse as sps
from scipy.sparse.linalg import expm_multiply
from math import comb
from itertools import combinations
from qcore import *
rng = np.random.default_rng(0)
def rand_ego(n):
    while True:
        G = nx.gnm_random_graph(n, int(1.5 * n), directed=True, seed=int(rng.integers(1e9)))
        if nx.is_weakly_connected(G): return list(G.edges())
print("| n | k | dim | build H (s) | eigh (s) | full feature vec, 2 thetas (s) | x5k alerts (min, 1 core) |")
for n in (8, 12, 16, 20):
    e = rand_ego(n)
    for k in (1, 2, 3):
        D = comb(n, k)
        if D > 1500: 
            print(f"| {n} | {k} | {D} | skip dense | | | |"); continue
        t0 = time.time(); M, B = Hk(n, e, 0.4, k, 1.0) if k > 1 else (H1(n, e, 0.4), None); tb = time.time() - t0
        t0 = time.time(); np.linalg.eigh(M); te = time.time() - t0
        t0 = time.time(); walk_feats(n, e, [0.4, 1.1], k, 1.0); tf = time.time() - t0
        print(f"| {n} | {k} | {D} | {tb:.4f} | {te:.4f} | {tf:.3f} | {tf*5000/60:.1f} |")
# sparse half-filling (bit-basis) Krylov: the 'hard' regime
def sparse_H_bits(n, edges, theta, k):
    states = [sum(1 << i for i in c) for c in combinations(range(n), k)]
    idx = {s: i for i, s in enumerate(states)}
    rows, cols, vals = [], [], []
    for i, s in enumerate(states):
        for (j, kk) in edges:
            for a, b, ph in ((j, kk, np.exp(1j*theta)), (kk, j, np.exp(-1j*theta))):  # move b->a? move j->kk with e^{i th}
                if (s >> a) & 1 and not (s >> b) & 1:
                    t = s ^ (1 << a) ^ (1 << b); rows.append(idx[t]); cols.append(i); vals.append(ph)
    D = len(states)
    return sps.csr_matrix((vals, (rows, cols)), shape=(D, D))
print("\n| n | k (half filling) | dim | build sparse (s) | expm_multiply 1 state t=2 (s) |")
for n in (12, 16, 18, 20):
    e = rand_ego(n); k = n // 2
    t0 = time.time(); S = sparse_H_bits(n, e, 0.4, k); tb = time.time() - t0
    v = np.zeros(S.shape[0], complex); v[0] = 1
    t0 = time.time(); expm_multiply(-1j * 2.0 * S, v); tx = time.time() - t0
    print(f"| {n} | {k} | {S.shape[0]} | {tb:.2f} | {tx:.2f} |")
