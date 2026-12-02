"""Critic R2 quick test: does amount-aware Hamiltonian (flow phase / divergence potential) detect
amount-CONSERVING directed cycles vs random-amount benign cycles (same topology)?"""
import sys, numpy as np, networkx as nx, warnings
sys.path.insert(0, sys.argv[1])
from qcore import H1, classical_feats
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import average_precision_score
warnings.filterwarnings("ignore")
T = [0.5, 1.0, 2.0, 3.5]

def gen(rng, pos, hard):
    n = int(rng.integers(8, 14)); m = int(round(n * rng.uniform(1.1, 1.6)))
    E = {}
    for v in range(1, n):
        u = int(rng.integers(0, v)); e = (u, v) if rng.random() < .5 else (v, u)
        E[e] = rng.lognormal(9, 1.3)
    while len(E) < m:
        a, b = map(int, rng.choice(n, 2, replace=False)); E[(a, b)] = rng.lognormal(9, 1.3)
    if pos or hard:  # inject a directed cycle through centre 0
        L = int(rng.integers(3, 7)); nodes = [0] + list(map(int, rng.choice(np.arange(1, n), L - 1, replace=False)))
        A = rng.lognormal(11, 1.0)  # big round-trip
        for i in range(L):
            e = (nodes[i], nodes[(i + 1) % L])
            if pos: A = A * (1 - rng.uniform(.01, .05)); E[e] = A            # conserving, fee-skimmed
            else: E[e] = rng.lognormal(11, 1.3)                           # same topology, random amounts
    return n, list(E.keys()), np.array(list(E.values()))

def div(n, ed, a):
    i_ = np.zeros(n); o_ = np.zeros(n)
    for (u, v), x in zip(ed, a): o_[u] += x; i_[v] += x
    return (o_ - i_) / (o_ + i_ + 1e-9)

def walk(n, ed, a, mode):
    s = a / np.median(a); w = np.ones(len(ed)) if mode == "topo" else np.log1p(s)
    eps = np.zeros(n) if mode in ("topo", "amt") else 2.0 * div(n, ed, a)
    f = []; ref = None
    for th in (0.0, 0.4, 1.1):
        if mode == "flowphase":   # theta_e = alpha * normalised flow -> holonomy = alpha * circulation
            H = np.zeros((n, n), complex)
            for (j, k), ww, x in zip(ed, w, s):
                ph = th * np.minimum(x, 20); H[k, j] += ww * np.exp(1j * ph); H[j, k] += ww * np.exp(-1j * ph)
        else:
            H = H1(n, ed, th, w)
        H = H + np.diag(eps)
        lam, U = np.linalg.eigh(H); Ps = [np.abs((U * np.exp(-1j * lam * t)) @ U.conj().T) ** 2 for t in T]
        P = np.array(Ps)
        if ref is None: ref = P
        d = P - ref
        for k in range(len(T)):
            f += [P[k, 0, 0], np.abs(P[k] - P[k].T).sum() / n, np.abs(d[k]).mean(), np.abs(d[k][:, 0]).sum(), d[k, 0, 0]]
    return np.array(f)

def classical(n, ed, a, conserve):
    la = np.log(a); dv = div(n, ed, a)
    f = list(classical_feats(n, ed)) + [la.mean(), la.std(), la.max(), dv[0], np.abs(dv).mean(), np.abs(dv).min()]
    if conserve:  # classical twin of conservation gating: balanced directed cycles through centre
        G = nx.DiGraph(); G.add_edges_from(ed); amt = dict(zip(ed, a)); best = 9.; cnt = 0; nb = 0
        for c in nx.simple_cycles(G, length_bound=6):
            if 0 not in c or len(c) < 3: continue
            x = np.log([amt[(c[i], c[(i + 1) % len(c)])] for i in range(len(c))]); dev = np.abs(np.diff(np.r_[x, x[0]])).max()
            best = min(best, dev); cnt += 1; nb += dev < 0.15
        f += [best, cnt, nb]
    return np.array(f)

FE = {"C0 classical+amount stats": lambda g: classical(*g, False),
      "C1 C0 + balanced-cycle search": lambda g: classical(*g, True),
      "Q0 topo phase only (R2 'D')": lambda g: walk(*g, "topo"),
      "Q1 + amount coupling": lambda g: walk(*g, "amt"),
      "Q2 + divergence potential": lambda g: walk(*g, "pot"),
      "Q3 flow-phase + potential": lambda g: walk(*g, "flowphase"),
      "C0 + Q2": lambda g: np.r_[classical(*g, False), walk(*g, "pot")]}
res = {k: [] for k in FE}
for seed in range(4):
    rng = np.random.default_rng(seed); G = []; y = []
    for i in range(700):
        pos = rng.random() < .1; hard = (not pos) and rng.random() < .4
        G.append(gen(rng, pos, hard)); y.append(int(pos))
    y = np.array(y)
    for k, fn in FE.items():
        X = np.nan_to_num(np.array([fn(g) for g in G])); oof = np.zeros(len(y))
        for tr, te in StratifiedKFold(5, shuffle=True, random_state=seed).split(X, y):
            m = make_pipeline(StandardScaler(), LogisticRegression(C=0.3, max_iter=3000)).fit(X[tr], y[tr]); oof[te] = m.predict_proba(X[te])[:, 1]
        res[k].append(average_precision_score(y, oof))
print("base rate ~0.10; 40% of benign have a SAME-TOPOLOGY random-amount cycle through centre")
for k, v in res.items(): print(f"{k:34s} PR-AUC {np.mean(v):.3f} ± {np.std(v):.3f}")
