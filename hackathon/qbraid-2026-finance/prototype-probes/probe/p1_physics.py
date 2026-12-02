import numpy as np, networkx as nx, time
from qcore import *
rng = np.random.default_rng(0)
thetas = np.linspace(0, np.pi, 61); ts = np.linspace(0.1, 6, 40)

def sens(n, edges, k=1, V=0.0, w=None):
    """max over theta,t,(nodes) of |P(theta)-P(0)| (all entries) and max chirality sum|P-P^T|/D"""
    M0, _ = (H1(n, edges, 0, w), 0) if k == 1 else Hk(n, edges, 0, k, V, w)
    _, P0 = evolve_probs(M0, ts)
    dmax = 0; dret = 0; chi = 0
    for th in thetas:
        M, _ = (H1(n, edges, th, w), 0) if k == 1 else Hk(n, edges, th, k, V, w)
        _, P = evolve_probs(M, ts)
        for a, b in zip(P, P0):
            dmax = max(dmax, np.abs(a - b).max()); dret = max(dret, np.abs(np.diag(a) - np.diag(b)).max())
            chi = max(chi, np.abs(a - a.T).max())
    return dmax, dret, chi

cases = {"CYCLE-3": cycle(3), "CYCLE-4": cycle(4), "CYCLE-5": cycle(5), "CYCLE-6": cycle(6),
         "FAN-IN-5": fan_in(5), "FAN-OUT-5": fan_out(5), "SCATTER-GATHER-3": scatter_gather(3),
         "GATHER-SCATTER-3/3": gather_scatter(3, 3), "BIPARTITE-3x3": bipartite(3, 3), "STACK-2-3-2": stack(2, 3, 2),
         "SHORTCUT-TRIANGLE (A->B->C, A->C)": shortcut_triangle()}
print("## (a) gauge test, 1-walker: max |dP| over theta in [0,pi], t in [0.1,6]")
print("| graph | max|P(th)-P(0)| | max return-prob change | max chirality |P-P^T| | 1-walker k=2 V=1 max|dP| |")
for name, (n, e) in cases.items():
    w = rng.uniform(0.5, 2, len(e))  # random amount weights - gauge invariance must survive
    a = sens(n, e, w=w); b = sens(n, e, k=2, V=1.0, w=w) if n >= 3 else (0,)
    print(f"| {name} | {a[0]:.2e} | {a[1]:.2e} | {a[2]:.2e} | {b[0]:.2e} |")

# 4-cycle blind spot at theta=pi/2 (MagNet q=0.25)
n, e = cycle(4); M0 = H1(n, e, 0); M = H1(n, e, np.pi / 2)
_, P0 = evolve_probs(M0, ts); _, P = evolve_probs(M, ts)
print("4-cycle theta=pi/2 (flux 2pi, = MagNet q=0.25): max|dP| =", max(np.abs(a - b).max() for a, b in zip(P, P0)))
n, e = cycle(4); M = H1(n, e, np.pi / 4); _, P = evolve_probs(M, ts)
print("4-cycle theta=pi/4: max|dP| =", max(np.abs(a - b).max() for a, b in zip(P, P0)))
# return prob vs theta for cycles at t=1.5 (center)
print("\nreturn prob P00(t=2) vs theta (0, pi/6, pi/4, pi/3, pi/2):")
for L in (3, 4, 5, 6):
    n, e = cycle(L); row = []
    for th in (0, np.pi/6, np.pi/4, np.pi/3, np.pi/2):
        _, P = evolve_probs(H1(n, e, th), [2.0]); row.append(P[0][0, 0])
    print(f"C{L}:", " ".join(f"{x:.3f}" for x in row))
# chiral transfer on triangle theta=pi/2
_, P = evolve_probs(H1(3, cycle(3)[1], np.pi/2), [np.pi*2/(3*np.sqrt(3))*1.0])
print("C3 theta=pi/2 transfer 0->1, 1->0 at t*: ", P[0][1,0], P[0][0,1])

# fraction of random benign ego-graphs that are phase-sensitive (non-graded)
def rand_ego(n, m):
    G = nx.gnm_random_graph(n, m, directed=True, seed=int(rng.integers(1e9)))
    return n, list(G.edges())
frac = []
for n in (6, 8, 10, 12):
    s = []
    for r in range(40):
        nn, e = rand_ego(n, int(1.5 * n)); a = sens(nn, e)
        s.append(a[0] > 1e-8)
    frac.append((n, np.mean(s)))
print("fraction of random directed graphs (m=1.5n) that are phase-sensitive:", frac)

# ---------- (b) expressivity: SRG pair ----------
print("\n## (b) Shrikhande vs 4x4 rook (SRG(16,6,2,2))")
R = nx.cartesian_product(nx.complete_graph(4), nx.complete_graph(4)); R = nx.convert_node_labels_to_integers(R)
# Shrikhande: Cayley graph Z4xZ4, generators +-(1,0),(0,1),(1,1)
S = nx.Graph()
for x in range(4):
    for y in range(4):
        for dx, dy in [(1,0),(0,1),(1,1)]:
            S.add_edge(4*x+y, 4*((x+dx)%4)+(y+dy)%4)
print("isomorphic?", nx.is_isomorphic(R, S), "edges", R.number_of_edges(), S.number_of_edges())
def spec(n, edges, k, V):
    M, _ = (H1(n, edges, 0), 0) if k == 1 else Hk(n, edges, 0, k, V)
    return np.sort(np.linalg.eigvalsh(M))
for k, V in [(1, 0), (2, 0), (2, 1.0), (3, 0), (3, 1.0)]:
    t0 = time.time()
    a = spec(16, list(R.edges()), k, V); b = spec(16, list(S.edges()), k, V)
    print(f"k={k} V={V}: max |spec diff| = {np.abs(a-b).max():.2e}  ({time.time()-t0:.1f}s)")
# dynamics-based feature: sorted diag of P(t)
for k, V in [(1, 0), (2, 0), (2, 1.0)]:
    d = []
    for G in (R, S):
        M, _ = (H1(16, list(G.edges()), 0), 0) if k == 1 else Hk(16, list(G.edges()), 0, k, V)
        _, P = evolve_probs(M, [1.3]); d.append(np.sort(P[0].ravel()))
    print(f"k={k} V={V}: max |sorted P(t) diff| = {np.abs(d[0]-d[1]).max():.2e}")
