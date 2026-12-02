"""R3 synthetic AML ego-graph generator (8 IBM typologies) + 'electromagnetic money' walk features.
Edges carry (amount, time[days]). Centre/alert node = 0. Benign graphs include payroll/merchant hubs,
benign random-amount cycles and topology-matched DECOYS (same typology shape, random amounts, slow)."""
import numpy as np, networkx as nx
TYPES = ["FAN-OUT", "FAN-IN", "CYCLE", "GATHER-SCATTER", "SCATTER-GATHER", "BIPARTITE", "STACK", "RANDOM"]
T_W = [0.5, 1.0, 2.0, 3.5]
THETAS = (0.0, 0.4, 1.1)

def _hop(rng, A):  # conserving hop: lose 1-5%
    return A * (1 - rng.uniform(.01, .05))

def embed(rng, n, typ, launder):
    """Return list of (u,v,amount,time) for a typology through centre 0, using nodes 1..n-1."""
    others = list(map(int, rng.permutation(np.arange(1, n))))
    take = lambda k: [others.pop() for _ in range(k)]
    A = rng.lognormal(10.5, 1.0); t0 = rng.uniform(5, 25)
    if launder:
        amt = lambda a: _hop(rng, a); tm = lambda t: t + rng.uniform(0.02, 0.6)   # fast, conserving
    else:
        amt = lambda a: rng.lognormal(9.5, 1.3); tm = lambda t: rng.uniform(0, 30)  # random, slow
    E = []
    def chain(path, a, t):
        for u, v in zip(path[:-1], path[1:]):
            a = amt(a); t = tm(t); E.append((u, v, a, t))
        return a, t
    if typ == "CYCLE":
        L = int(rng.integers(3, 7)); chain([0] + take(L - 1) + [0], A, t0)
    elif typ in ("FAN-OUT", "FAN-IN"):
        k = int(rng.integers(3, 7)); src = take(1)[0]; leaves = take(k)
        if typ == "FAN-OUT":
            a, t = chain([src, 0], A, t0)
            for l in leaves: E.append((0, l, amt(a / k), tm(t)))
        else:
            ts = []
            for l in leaves: E.append((l, 0, amt(A / k), tm(t0))); ts.append(E[-1][3])
            E.append((0, src, amt(A), tm(max(ts))))
    elif typ in ("GATHER-SCATTER",):
        k1, k2 = int(rng.integers(2, 5)), int(rng.integers(2, 5)); S = take(k1); D = take(k2); ts = []
        for s in S: E.append((s, 0, amt(A / k1), tm(t0))); ts.append(E[-1][3])
        for d in D: E.append((0, d, amt(A / k2), tm(max(ts))))
    elif typ == "SCATTER-GATHER":
        k = int(rng.integers(2, 6)); M = take(k); T = take(1)[0]
        for m in M:
            a1 = amt(A / k); t1 = tm(t0); E.append((0, m, a1, t1)); E.append((m, T, amt(a1), tm(t1)))
    elif typ == "BIPARTITE":
        k1, k2 = int(rng.integers(1, 3)), int(rng.integers(2, 4)); S = [0] + take(k1); D = take(k2)
        for s in S:
            for d in D:
                if rng.random() < .8: E.append((s, d, amt(A / (len(S) * len(D))), tm(t0)))
        if not E: E.append((0, D[0], amt(A), tm(t0)))
    elif typ == "STACK":
        k1, k2 = int(rng.integers(2, 4)), int(rng.integers(2, 4)); L1 = take(k1); L2 = take(k2)
        for a_ in L1:
            a1 = amt(A / k1); t1 = tm(t0); E.append((0, a_, a1, t1))
            for b in L2: E.append((a_, b, amt(a1 / k2), tm(t1)))
    elif typ == "RANDOM":
        L = int(rng.integers(3, 7)); pool = [0] + take(3); path = [0]
        for _ in range(L):
            path.append(int(rng.choice([p for p in pool if p != path[-1]])))
        chain(path, A, t0)
    return E

def gen(rng, label):
    """label: -1 benign, else typology index."""
    n = int(rng.integers(10, 17)); E = []
    for v in range(1, n):  # random tree backbone
        u = int(rng.integers(0, v)); e = (u, v) if rng.random() < .5 else (v, u)
        E.append((*e, rng.lognormal(9, 1.3), rng.uniform(0, 30)))
    for _ in range(int(n * rng.uniform(0.1, 0.6))):
        a, b = map(int, rng.choice(n, 2, replace=False)); E.append((a, b, rng.lognormal(9, 1.3), rng.uniform(0, 30)))
    # benign hubs (fast, similar amounts -> hard negatives for fan typologies)
    r = rng.random()
    if r < .25:   # payroll: hub pays many on the same day, near-identical amounts
        hub = 0 if rng.random() < .5 else int(rng.integers(1, n)); k = int(rng.integers(4, 8)); day = rng.uniform(0, 30); sal = rng.lognormal(8.5, .5)
        for d in rng.choice([x for x in range(n) if x != hub], min(k, n - 1), replace=False):
            E.append((hub, int(d), sal * rng.uniform(.97, 1.03), day + rng.uniform(0, .2)))
    elif r < .5:  # merchant: many small payments in
        hub = 0 if rng.random() < .5 else int(rng.integers(1, n)); k = int(rng.integers(4, 8))
        for d in rng.choice([x for x in range(n) if x != hub], min(k, n - 1), replace=False):
            E.append((int(d), hub, rng.lognormal(5, 1), rng.uniform(0, 30)))
    if rng.random() < .3:  # benign random-amount cycle through centre
        E += embed(rng, n, "CYCLE", False)
    if rng.random() < .35:  # topology-matched decoy of any typology
        E += embed(rng, n, TYPES[int(rng.integers(8))], False)
    if label >= 0:
        E += embed(rng, n, TYPES[label], True)
    return n, E

# ---------------- features ----------------
def _agg(n, E):
    """collapse multi-edges; return edge list, amounts, times, centre alert time"""
    d = {}
    for u, v, a, t in E:
        if u == v: continue
        if (u, v) in d: d[(u, v)][0] += a; d[(u, v)][1] = min(d[(u, v)][1], t)
        else: d[(u, v)] = [a, t]
    ed = list(d.keys()); a = np.array([d[e][0] for e in ed]); t = np.array([d[e][1] for e in ed])
    return ed, a, t

def window_stats(n, E, w=3.0):
    """time-windowed imbalance around the centre's busiest 3-day window (alert time)."""
    ct = np.array([t for u, v, a, t in E if 0 in (u, v)]); best, t0 = -1, 0
    for s in ct:
        c = ((ct >= s) & (ct < s + w)).sum()
        if c > best: best, t0 = c, s
    i_ = np.zeros(n); o_ = np.zeros(n); inw = []
    for u, v, a, t in E:
        x = t0 - 0.5 <= t <= t0 + w; inw.append(x)
        if x: o_[u] += a; i_[v] += a
    imb = np.where(o_ + i_ > 0, (o_ - i_) / (o_ + i_ + 1e-9), 0.0)
    act = (o_ + i_) > 0
    return imb, act, t0, np.array(inw)

def hamiltonian(n, E, theta, pot=True, gamma=2.0, tau=3.0):
    imb, act, t0, inw = window_stats(n, E)
    H = np.zeros((n, n), complex)
    for (u, v, a, t) in E:
        if u == v: continue
        J = np.log1p(a / 1e4) * np.exp(-max(0.0, abs(t - t0) - 1.0) / tau)  # coupling: log amount, time decay
        H[v, u] += J * np.exp(1j * theta); H[u, v] += J * np.exp(-1j * theta)
    if pot:
        H += np.diag(gamma * imb + 1.5 * (~act))  # inactive-in-window nodes detuned too
    return H

def walk_feats(n, E, thetas=THETAS, pot=True):
    f = []; ref = None
    for th in thetas:
        H = hamiltonian(n, E, th, pot)
        lam, U = np.linalg.eigh(H)
        P = np.array([np.abs((U * np.exp(-1j * lam * t)) @ U.conj().T) ** 2 for t in T_W])
        if ref is None: ref = P
        d = P - ref
        sc = np.abs(lam).max() + 1e-9
        f += [np.sum((lam / sc) ** m) / n for m in (2, 3, 4)]
        for k in range(len(T_W)):
            f += [P[k, 0, 0], np.diag(P[k]).mean(), np.abs(P[k] - P[k].T).sum() / n,
                  np.abs(d[k]).mean(), np.abs(d[k][:, 0]).sum(), d[k, 0, 0], np.abs(np.diag(d[k])).max()]
    return np.array(f)

def classical_feats(n, E):
    ed, a, t = _agg(n, E)
    G = nx.DiGraph(); G.add_nodes_from(range(n)); G.add_edges_from(ed)
    ind = np.array([G.in_degree(i) for i in range(n)]); outd = np.array([G.out_degree(i) for i in range(n)])
    imb, act, t0, inw = window_stats(n, E)
    ra = np.array([e[2] for e in E]); rt = np.array([e[3] for e in E]); la = np.log(ra)
    c_in = [e[2] for e in E if e[1] == 0]; c_out = [e[2] for e in E if e[0] == 0]
    c_in_w = sum(e[2] for e, x in zip(E, inw) if x and e[1] == 0); c_out_w = sum(e[2] for e, x in zip(E, inw) if x and e[0] == 0)
    f = [n, len(ed), ind.max(), outd.max(), ind.std(), outd.std(), ind[0], outd[0], nx.reciprocity(G),
         nx.number_strongly_connected_components(G), max(len(c) for c in nx.strongly_connected_components(G)),
         la.mean(), la.std(), la.max(), np.log1p(sum(c_in)), np.log1p(sum(c_out)),
         np.std(np.log(c_out)) if len(c_out) > 1 else 0, np.std(np.log(c_in)) if len(c_in) > 1 else 0,
         inw.sum(), inw.mean(), ra[inw].sum() / ra.sum(), act.sum(),
         imb[0], np.abs(imb[act]).mean() if act.any() else 0, (np.abs(imb[act]) < .1).sum() if act.any() else 0,
         np.log1p(c_in_w) - np.log1p(c_out_w), np.std(rt)]
    return np.array(f, float)
