import numpy as np
from qiskit import transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error, ReadoutError
from qcore import *
exec(open('p3_circ.py').read().split("def circ_probs_1ex")[0].split("# ---- 1.")[0])
from qiskit import QuantumCircuit
from qiskit.circuit.library import XXPlusYYGate
def walk_circ(n, edges, theta, t, r, init=(0,), measure=False, sym=True):
    qc = QuantumCircuit(n)
    for q in init: qc.x(q)
    for _ in range(r):
        seq = edges if not sym else edges + edges[::-1]
        dt = t / r / (2 if sym else 1)
        for (j, k) in seq: qc.append(XXPlusYYGate(2 * dt, theta), [j, k])
    if measure: qc.measure_all()
    return qc
nm = NoiseModel()
nm.add_all_qubit_quantum_error(depolarizing_error(0.01, 2), ['cz'])
nm.add_all_qubit_quantum_error(depolarizing_error(0.001, 1), ['rx', 'ry'])
nm.add_all_qubit_readout_error(ReadoutError([[0.98, 0.02], [0.03, 0.97]]))
sim = AerSimulator(noise_model=nm, seed_simulator=7)
print("| theta | C4 exact | C4 noisy raw | C4 noisy post-sel | SG4 exact | SG4 noisy post-sel | C4 keep frac |")
for th in np.linspace(0, np.pi / 2, 5):
    row = []
    for (n, e) in (cycle(4), scatter_gather(2)):
        _, P = evolve_probs(H1(n, e, th), [2.0])
        qc = transpile(walk_circ(n, e, th, 2.0, 2, (0,), measure=True), basis_gates=['rx', 'ry', 'cz'], optimization_level=3, seed_transpiler=1)
        c = sim.run(qc, shots=1000).result().get_counts()
        tot = sum(c.values()); one = {k: v for k, v in c.items() if k.count('1') == 1}; keep = sum(one.values())
        raw = c.get('0001', 0) / tot; ps = one.get('0001', 0) / max(1, keep)
        row.append((P[0][0, 0], raw, ps, keep / tot))
    a, b = row
    print(f"| {th:.3f} | {a[0]:.3f} | {a[1]:.3f} | {a[2]:.3f} | {b[0]:.3f} | {b[2]:.3f} | {a[3]:.2f} |")
qc = transpile(walk_circ(4, cycle(4)[1], 0.6, 2.0, 2, (0,), measure=True), basis_gates=['rx', 'ry', 'cz'], optimization_level=3)
print("sym-Trotter r=2 C4 cz count:", qc.count_ops().get('cz'), "depth", qc.depth())
