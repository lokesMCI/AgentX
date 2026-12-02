import numpy as np, time
from scipy.linalg import expm
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import XXPlusYYGate
from qiskit.quantum_info import Operator, Statevector
from qiskit.transpiler import CouplingMap
from qcore import *

# ---- 1. map XXPlusYYGate(beta) to hopping e^{i phi} sigma+_k sigma-_j + h.c. (edge j->k) ----
sp = np.array([[0, 0], [1, 0]])  # |1><0| ... qiskit: |0>=[1,0], sigma+ raises 0->1 excitation
def two(opq0, opq1):  # qiskit little endian: qubit0 is rightmost
    return np.kron(opq1, opq0)
dt = 0.37; phi = 0.9
for sgn in (+1, -1):
    # edge j->k with j=q0,k=q1: move excitation from q0 to q1 with amplitude e^{i phi}
    h = np.exp(1j * phi) * two(sp.conj().T, sp) ; h = h + h.conj().T
    U = expm(-1j * dt * h)
    G = Operator(XXPlusYYGate(2 * dt, sgn * phi)).data
    print("beta sign", sgn, "match:", np.allclose(U, G, atol=1e-9), np.abs(U - G).max())

def walk_circ(n, edges, theta, t, r, init=(0,), measure=False):
    qc = QuantumCircuit(n)
    for q in init: qc.x(q)
    for _ in range(r):
        for (j, k) in edges: qc.append(XXPlusYYGate(2 * t / r, theta), [j, k])
    if measure: qc.measure_all()
    return qc

def circ_probs_1ex(n, edges, theta, t, r, start=0):
    sv = Statevector(walk_circ(n, edges, theta, t, r, (start,)))
    p = sv.probabilities()
    return np.array([p[1 << i] for i in range(n)])

C4 = cycle(4); SG4 = scatter_gather(2)  # same undirected 4-cycle; S=0, mids 1,2, T=3
print("\n## phase sweep: return prob P(0->0, t=2) exact numpy vs Trotter circuit (r=4, r=8)")
print("| theta | C4 exact | C4 r=4 | C4 r=8 | SG4 exact | SG4 r=4 |")
ths = np.linspace(0, np.pi / 2, 7)
for th in ths:
    row = []
    for (n, e) in (C4,):
        _, P = evolve_probs(H1(n, e, th), [2.0]); row += [P[0][0, 0], circ_probs_1ex(n, e, th, 2.0, 4)[0], circ_probs_1ex(n, e, th, 2.0, 8)[0]]
    n, e = SG4; _, P = evolve_probs(H1(n, e, th), [2.0]); row += [P[0][0, 0], circ_probs_1ex(n, e, th, 2.0, 4)[0]]
    print(f"| {th:.3f} | " + " | ".join(f"{x:.3f}" for x in row) + " |")
# C3 chirality fringe: P(0->1)-P(0->2)
print("\nC3 chirality P(0->1)-P(0->2) at t=1.2, exact vs r=3:")
for th in np.linspace(0, np.pi, 7):
    _, P = evolve_probs(H1(3, cycle(3)[1], th), [1.2]); c = circ_probs_1ex(3, cycle(3)[1], th, 1.2, 3)
    print(f"  th={th:.2f}: exact {P[0][1,0]-P[0][2,0]:+.3f}  circuit {c[1]-c[2]:+.3f}")

# 2-excitation check vs numpy Hk
n, e = C4; th = 0.6; t = 2.0
M, B = Hk(n, e, th, 2, 0.0); _, P = evolve_probs(M, [t])
sv = Statevector(walk_circ(n, e, th, t, 16, (0, 1))).probabilities()
i0 = B.index((0, 1))
circ = np.array([sv[(1 << a) | (1 << b)] for (a, b) in B])
print("\n2-excitation C4 (V=0) exact vs circuit r=16 max|diff|:", np.abs(P[0][:, i0] - circ).max())

# ---- transpile costs ----
print("\n## transpile cost (opt level 3), Trotter steps r; 2q gate count / depth")
heavy = CouplingMap.from_heavy_hex(3); grid = CouplingMap.from_grid(4, 5)
rng = np.random.default_rng(3)
import networkx as nx
def rand_ego(n):
    while True:
        G = nx.gnm_random_graph(n, int(1.5 * n), directed=True, seed=int(rng.integers(1e9)))
        if nx.is_weakly_connected(G): return n, list(G.edges())
print("| graph | n | edges | r | all-to-all 2q (cz) | heavy-hex IBM basis 2q/depth | grid(IQM-like) rx,ry,cz 2q/depth |")
for n in (4, 6, 8):
    for name, (nn, e) in [("cycle", cycle(n)), ("scatter-gather", scatter_gather(n - 2)), ("random ego m=1.5n", rand_ego(n))]:
        for r in (2, 4):
            qc = walk_circ(nn, e, 0.6, 2.0, r, (0,))
            out = []
            a = transpile(qc, basis_gates=['rz', 'sx', 'x', 'cz'], optimization_level=3, seed_transpiler=1)
            out.append(f"{a.count_ops().get('cz',0)}")
            b = transpile(qc, basis_gates=['rz', 'sx', 'x', 'cz'], coupling_map=heavy, optimization_level=3, seed_transpiler=1)
            out.append(f"{b.count_ops().get('cz',0)}/{b.depth()}")
            c = transpile(qc, basis_gates=['rx', 'ry', 'cz'], coupling_map=grid, optimization_level=3, seed_transpiler=1)
            out.append(f"{c.count_ops().get('cz',0)}/{c.depth()}")
            print(f"| {name} | {nn} | {len(e)} | {r} | " + " | ".join(out) + " |")
