"""Throwaway core for Q-FLUX feasibility probe: chiral k-excitation XY walks on small directed graphs."""
import numpy as np
from itertools import combinations
import networkx as nx

# ---------------- typology generators (node 0 = alert/center) ----------------
def cycle(L):
    return L, [(i, (i + 1) % L) for i in range(L)]

def fan_in(k):  # k sources -> 0
    return k + 1, [(i, 0) for i in range(1, k + 1)]

def fan_out(k):
    return k + 1, [(0, i) for i in range(1, k + 1)]

def scatter_gather(m):  # 0 -> m mids -> T
    T = m + 1
    return m + 2, [(0, i) for i in range(1, m + 1)] + [(i, T) for i in range(1, m + 1)]

def gather_scatter(a, b):  # a sources -> 0 -> b sinks
    n = 1 + a + b
    return n, [(i, 0) for i in range(1, a + 1)] + [(0, i) for i in range(a + 1, n)]

def bipartite(a, b):  # complete-ish a->b
    n = a + b
    return n, [(i, a + j) for i in range(a) for j in range(b)]

def stack(a, b, c):  # layered a->b->c complete between layers
    L1 = list(range(a)); L2 = list(range(a, a + b)); L3 = list(range(a + b, a + b + c))
    return a + b + c, [(i, j) for i in L1 for j in L2] + [(j, k) for j in L2 for k in L3]

def shortcut_triangle():
    return 3, [(0, 1), (1, 2), (0, 2)]

# ---------------- Hamiltonians ----------------
def H1(n, edges, theta, w=None):
    """single-particle chiral hopping: amplitude j->k carries e^{+i theta}. H[k,j]=w e^{i th}."""
    H = np.zeros((n, n), complex)
    for e, (j, k) in enumerate(edges):
        ww = 1.0 if w is None else w[e]
        H[k, j] += ww * np.exp(1j * theta)
        H[j, k] += ww * np.exp(-1j * theta)
    return H

_basis_cache = {}
def basis(n, k):
    key = (n, k)
    if key not in _basis_cache:
        B = list(combinations(range(n), k))
        _basis_cache[key] = (B, {s: i for i, s in enumerate(B)})
    return _basis_cache[key]

def Hk(n, edges, theta, k, V=0.0, w=None):
    """k hard-core bosons (XY model, k-excitation sector) + ZZ-type n_a n_b interaction V on edges."""
    B, idx = basis(n, k)
    h = H1(n, edges, theta, w)
    nz = [(a, b) for a in range(n) for b in range(n) if a != b and h[a, b] != 0]
    und = set(tuple(sorted(e)) for e in edges)
    D = len(B)
    M = np.zeros((D, D), complex)
    for i, S in enumerate(B):
        Ss = set(S)
        if V:
            M[i, i] += V * sum(1 for p in combinations(S, 2) if p in und)
        for (a, b) in nz:  # move particle b -> a, amplitude h[a,b]
            if b in Ss and a not in Ss:
                T = tuple(sorted((Ss - {b}) | {a}))
                M[idx[T], i] += h[a, b]
    return M, B

def evolve_probs(M, times):
    lam, U = np.linalg.eigh(M)
    out = []
    for t in times:
        Ut = (U * np.exp(-1j * lam * t)) @ U.conj().T
        out.append(np.abs(Ut) ** 2)
    return lam, out

# ---------------- features ----------------
TIMES = [0.5, 1.0, 2.0, 3.5]

def walk_feats(n, edges, thetas, k=1, V=0.0, w=None, times=TIMES):
    f = []
    for th in thetas:
        M, B = (H1(n, edges, th, w), None) if k == 1 else Hk(n, edges, th, k, V, w)
        D = M.shape[0]
        lam, Ps = evolve_probs(M, times)
        sc = np.max(np.abs(lam)) + 1e-9
        # spectral moments (real) of normalised H
        for m in range(2, 7):
            f.append(np.real(np.sum((lam / sc) ** m)) / D)
        cen = [i for i in range(D)] if k == 1 else [i for i, S in enumerate(B) if 0 in S]
        for P in Ps:
            d = np.diag(P)
            f += [d[0] if k == 1 else d[cen].mean(), d.mean(), d.std(),
                  np.abs(P - P.T).sum() / D,  # chirality / directional transport
                  -(P[:, 0] * np.log(P[:, 0] + 1e-12)).sum()]
    return np.array(f)

def maglap_feats(n, edges, q=0.25, pad=14):
    G = nx.DiGraph(); G.add_nodes_from(range(n)); G.add_edges_from(edges)
    L = None  # own impl (sym-normalised magnetic Laplacian, MagNet form)
    if L is None:
        A = H1(n, edges, 2 * np.pi * q); Dg = np.abs(A).sum(1); Dm = np.diag(1 / np.sqrt(Dg + 1e-12))
        L = np.eye(n) - Dm @ A @ Dm
    ev = np.sort(np.linalg.eigvalsh(L))
    ev = np.concatenate([ev, np.full(max(0, pad - n), 2.0)])[:pad]
    lam, U = np.linalg.eigh(L)
    heat = [np.real(np.sum(np.exp(-t * lam))) / n for t in (0.5, 1, 2, 4)]
    return np.concatenate([ev, heat])

def classical_feats(n, edges):
    G = nx.DiGraph(); G.add_nodes_from(range(n)); G.add_edges_from(edges)
    ind = np.array([G.in_degree(i) for i in range(n)]); outd = np.array([G.out_degree(i) for i in range(n)])
    U = G.to_undirected()
    f = [n, G.number_of_edges(), nx.density(G), ind.max(), outd.max(), ind.std(), outd.std(),
         (ind == 0).sum(), (outd == 0).sum(), ind[0], outd[0], nx.reciprocity(G) if G.number_of_edges() else 0,
         sum(nx.triangles(U).values()) / 3, nx.average_clustering(U),
         nx.number_weakly_connected_components(G), nx.number_strongly_connected_components(G),
         max(len(c) for c in nx.strongly_connected_components(G))]
    return np.array(f, float)

def cycle_count_feats(n, edges, Lmax=6):
    G = nx.DiGraph(); G.add_nodes_from(range(n)); G.add_edges_from(edges)
    cnt = np.zeros(Lmax - 1)
    for c in nx.simple_cycles(G, length_bound=Lmax):
        if len(c) >= 2: cnt[len(c) - 2] += 1
    return cnt

def wl_feats(n, edges, iters=3, dim=128):
    G = nx.DiGraph(); G.add_nodes_from(range(n)); G.add_edges_from(edges)
    lab = {v: f"{G.in_degree(v)}_{G.out_degree(v)}_{int(v==0)}" for v in G}
    vec = np.zeros(dim)
    for it in range(iters + 1):
        for v in G: vec[hash(lab[v]) % dim] += 1
        lab = {v: str(hash((lab[v], tuple(sorted(lab[u] for u in G.predecessors(v))),
                              tuple(sorted(lab[u] for u in G.successors(v)))))) for v in G}
    return vec
