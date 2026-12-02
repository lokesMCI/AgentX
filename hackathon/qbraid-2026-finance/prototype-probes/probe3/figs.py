import sys, os, json, numpy as np, networkx as nx
sys.path.insert(0, sys.path[0])
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from qiskit import QuantumCircuit, transpile, qasm2
from qiskit.circuit.library import XXPlusYYGate
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error, ReadoutError
from gen import *
D = sys.path[0]; FIG = D + "/figs"; JOB = D + "/job"; os.makedirs(FIG, exist_ok=True); os.makedirs(JOB, exist_ok=True)
BLUE, ORANGE, AQUA, YELLOW, GREY, INK, INK2 = "#257de0", "#f47230", "#00b894", "#f2a600", "#9c9c9c", "#191919", "#666666"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb",
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True, "grid.color": "#eeeeee",
                     "grid.linewidth": .8, "legend.frameon": False, "figure.facecolor": "white"})
C4 = [(0, 1), (1, 2), (2, 3), (3, 0)]; SG4 = [(0, 1), (0, 2), (1, 3), (2, 3)]   # same undirected square
DET = (2.0, 0.0, -2.0, 0.0)   # imbalanced hub: node0 net source, node2 net sink (eps = gamma*imb, gamma=2)
RG = {'C4': 2, 'SG4': 2, 'C4det': 3}
T, R = 2.0, 2

def H1(edges, th, eps=None, n=4):
    H = np.zeros((n, n), complex)
    for j, k in edges: H[k, j] += np.exp(1j * th); H[j, k] += np.exp(-1j * th)
    return H + (np.diag(eps) if eps is not None else 0)

def exact_P00(edges, th, eps=None):
    lam, U = np.linalg.eigh(H1(edges, th, eps)); u = (U * np.exp(-1j * lam * T)) @ U.conj().T; return abs(u[0, 0]) ** 2

def circ(edges, th, eps=None, r=R, t=T, measure=True):
    """2nd-order (symmetric) Trotter: [RZ half] [hops fwd, half dt] [hops rev, half dt] [RZ half] per step."""
    qc = QuantumCircuit(4); qc.x(0); dt = t / r
    for _ in range(r):
        if eps is not None:
            for q, e in enumerate(eps):
                if e: qc.rz(-e * dt / 2, q)       # exp(-i e n dt/2) == RZ(-e dt/2) up to global phase
        for (j, k) in edges + edges[::-1]: qc.append(XXPlusYYGate(2 * dt / 2, th), [j, k])
        if eps is not None:
            for q, e in enumerate(eps):
                if e: qc.rz(-e * dt / 2, q)
    if measure: qc.measure_all()
    return qc

def circ_P00(edges, th, eps=None, r=R):
    p = Statevector(circ(edges, th, eps, r, measure=False)).probabilities(); return p[1]

# --- check potential sign: Trotter r=64 vs exact
print("RZ-sign check |circuit(r=64)-exact|:", max(abs(circ_P00(C4, th, DET, 64) - exact_P00(C4, th, DET)) for th in (0, .4, .785)))

nm = NoiseModel(); nm.add_all_qubit_quantum_error(depolarizing_error(0.01, 2), ['cz'])
nm.add_all_qubit_quantum_error(depolarizing_error(0.001, 1), ['rx', 'ry', 'rz'])
nm.add_all_qubit_readout_error(ReadoutError([[0.98, 0.02], [0.03, 0.97]]))
sim = AerSimulator(noise_model=nm, seed_simulator=11)
def noisy(edges, th, eps=None, shots=1000, r=R):
    qc = transpile(circ(edges, th, eps, r), basis_gates=['rx', 'ry', 'rz', 'cz'], optimization_level=3, seed_transpiler=1)
    c = sim.run(qc, shots=shots).result().get_counts(); one = {k: v for k, v in c.items() if k.count('1') == 1}
    keep = sum(one.values()); return one.get('0001', 0) / max(1, keep), keep / shots, qc.count_ops().get('cz', 0), qc.depth()

th_f = np.linspace(0, np.pi / 2, 61); th_n = np.linspace(0, np.pi / 2, 9)
curves = {k: [exact_P00(e, t, eps) for t in th_f] for k, (e, eps) in {"C4": (C4, None), "SG4": (SG4, None), "C4det": (C4, DET)}.items()}
trot = {k: [circ_P00(e, t, eps, RG[k]) for t in th_f] for k, (e, eps) in {"C4": (C4, None), "SG4": (SG4, None), "C4det": (C4, DET)}.items()}
nz = {k: [noisy(e, t, eps, r=RG[k]) for t in th_n] for k, (e, eps) in {"C4": (C4, None), "SG4": (SG4, None), "C4det": (C4, DET)}.items()}
summ = {}
for k in curves:
    summ[k] = dict(exact_contrast=float(np.ptp(curves[k])), trotter_contrast=float(np.ptp(trot[k])),
                   noisy_ps=[round(x[0], 3) for x in nz[k]], keep=float(np.mean([x[1] for x in nz[k]])), cz=int(max(x[2] for x in nz[k])), depth=int(max(x[3] for x in nz[k])))
    print(k, {a: b for a, b in summ[k].items()})

fig, ax = plt.subplots(figsize=(7.6, 5.2))
col = {"C4": BLUE, "SG4": ORANGE, "C4det": AQUA}
lab = {"C4": "Directed 4-cycle (round-trip)", "SG4": "Scatter-gather (same undirected square)", "C4det": "4-cycle through imbalanced hub (detuned)"}
for k in ("C4", "C4det", "SG4"):
    ax.plot(th_f, curves[k], color=col[k], lw=2, label=lab[k] + " - ideal")
    ax.plot(th_f, trot[k], color=col[k], lw=1.2, ls="--", alpha=.8)
    ax.plot(th_n, [x[0] for x in nz[k]], "o", color=col[k], ms=7, mec="white", mew=1.5)
ax.plot([], [], "k--", lw=1.2, label="Trotter circuit, noiseless (r=2; detuned r=3)"); ax.plot([], [], "o", color=GREY, ms=7, mec="white", label="Noisy sim, post-selected (1 excitation)")
ax.set_xlabel("Flux per edge  θ  (rad);  loop flux = 4θ"); ax.set_ylabel("Return probability  P(0→0, t=2)")
ax.set_xticks([0, np.pi / 8, np.pi / 4, 3 * np.pi / 8, np.pi / 2]); ax.set_xticklabels(["0", "π/8", "π/4", "3π/8", "π/2"])
ax.set_ylim(0, 1); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2, fontsize=8)
ax.set_title("Money that comes back leaves a phase: only closed, balanced loops show a fringe", fontsize=10.5, loc="left", color=INK)
fig.tight_layout(); fig.savefig(FIG + "/fig_a_fringe.png", dpi=150); plt.close(fig)

# ---------------- (b) per-typology delta PR-AUC ----------------
B = json.load(open(D + "/bench_out.json")); cols = ["ALL"] + TYPES
def dlt(a, b): v = np.array([[r["per"][a][c] - r["per"][b][c] for c in cols] for r in B]); return v.mean(0), v.std(0)
comps = [("Q", "Q_theta0", "Phase on vs off  (Q − θ=0)", BLUE), ("Q", "Q_nopot", "Potential on vs off  (Q − ε=0)", AQUA),
         ("Q", "C", "Quantum walk vs classical  (Q − C)", ORANGE), ("C+Q", "C", "Stacked lift  (C+Q − C)", YELLOW)]
fig, ax = plt.subplots(figsize=(9, 4.2)); x = np.arange(len(cols)); w = 0.2
for i, (a, b, lb, c) in enumerate(comps):
    m, s = dlt(a, b); ax.bar(x + (i - 1.5) * w, m, w * 0.9, yerr=s, color=c, label=lb, error_kw=dict(ecolor="#888888", lw=1, capsize=2))
ax.axhline(0, color="#888888", lw=1); ax.set_xticks(x); ax.set_xticklabels([c.replace("-", "-\n") for c in cols], fontsize=8)
ax.set_ylabel("Δ PR-AUC (test, mean ± sd, 5 seeds)"); ax.grid(axis="x", visible=False)
ax.legend(fontsize=8, ncol=2, loc="lower left")
ax.set_title("The phase and potential carry signal inside the walk, but give no lift over classical amount/degree stats", fontsize=10, loc="left", color=INK)
fig.tight_layout(); fig.savefig(FIG + "/fig_b_typology_delta.png", dpi=150); plt.close(fig)

# ---------------- (c) flux evidence map ----------------
def attribution(n, E):
    """per-node flux response: sum_t sum_theta |P_ii(theta,t) - P_ii(0,t)| with potential ON (walker started at i)."""
    ref = None; A = np.zeros(n)
    for th in (0.0, 0.4, 1.1):
        lam, U = np.linalg.eigh(hamiltonian(n, E, th)); P = np.array([np.abs((U * np.exp(-1j * lam * t)) @ U.conj().T) ** 2 for t in T_W])
        if ref is None: ref = P
        else: A += np.abs(np.diagonal(P - ref, axis1=1, axis2=2)).sum(0)
    return A
def example(seed):
    rng = np.random.default_rng(seed); n = 12; E = []
    for v in range(1, n):
        u = int(rng.integers(0, v)); e = (u, v) if rng.random() < .5 else (v, u); E.append((*e, rng.lognormal(9, 1.3), rng.uniform(0, 30)))
    for d in range(4, 9): E.append((3, d, 6000 * rng.uniform(.97, 1.03), 12 + rng.uniform(0, .2)))   # payroll hub node 3
    Eb = embed(rng, n, "CYCLE", False); El = embed(rng, n, "CYCLE", True)
    return n, E + Eb + El, Eb, El
ratios = []
for s in range(300):
    n, E, Eb, El = example(s); A = attribution(n, E)
    Ln = {u for u, v, *_ in El} - {0}; Bn = {u for u, v, *_ in Eb} - {0} - Ln
    if Ln and Bn: ratios.append((A[list(Ln)].mean(), A[list(Bn)].mean()))
ratios = np.array(ratios); win = (ratios[:, 0] > ratios[:, 1]).mean()
print(f"flux map stat over {len(ratios)} graphs: mean attribution laundering-loop nodes {ratios[:,0].mean():.3f} vs benign-loop nodes {ratios[:,1].mean():.3f}; laundering > benign in {win:.0%}")
summ["fluxmap"] = dict(launder=float(ratios[:, 0].mean()), benign=float(ratios[:, 1].mean()), win=float(win), N=len(ratios))
def clean(s_):
    n, E, Eb, El = example(s_); Ln = {u for u, v, *_ in El} - {0}; Bn = {u for u, v, *_ in Eb} - {0}
    return 3 not in Ln and not (Ln & Bn)
A_all = {}
good = next(s_ for s_ in range(300) if clean(s_) and (lambda r: r[0] > r[1])(
    (lambda n, E, Eb, El: (attribution(n, E)[list({u for u, v, *_ in El} - {0})].mean(), attribution(n, E)[list({u for u, v, *_ in Eb} - {0})].mean()))(*example(s_))))
print("typical example seed", good)
cmap = LinearSegmentedColormap.from_list("seqblue", ["#eef5fe", "#9dc8f7", "#338ced", "#1757ac", "#0e3d7e"])
fig, axs = plt.subplots(1, 2, figsize=(12, 5.6))
for ax, sd, ttl in ((axs[0], good, f"Typical (seed {good}): laundering loop lights up, benign loop detuned"),
                    (axs[1], 0, "Failure mode (seed 0): loop routed via payroll hub is detuned")):
    ax.axis("off"); n, E, Eb, El = example(sd); A = attribution(n, E); A = A / A.max()
    G = nx.DiGraph(); G.add_nodes_from(range(n)); G.add_edges_from([(u, v) for u, v, *_ in E if u != v])
    pos = nx.kamada_kawai_layout(G.to_undirected())
    Le = [(u, v) for u, v, *_ in El]; Be = [(u, v) for u, v, *_ in Eb if (u, v) not in Le]
    other = [e for e in G.edges if e not in Le and e not in Be]
    nx.draw_networkx_edges(G, pos, edgelist=other, edge_color="#c8c8c8", width=1, arrowsize=8, ax=ax, node_size=520)
    nx.draw_networkx_edges(G, pos, edgelist=Be, edge_color=YELLOW, width=2, style="dashed", arrowsize=12, ax=ax, node_size=520)
    nx.draw_networkx_edges(G, pos, edgelist=Le, edge_color=ORANGE, width=3.2, arrowsize=14, ax=ax, node_size=520)
    nc = nx.draw_networkx_nodes(G, pos, node_color=A, cmap=cmap, vmin=0, vmax=1, node_size=520, edgecolors="#555555", linewidths=1, ax=ax)
    nx.draw_networkx_labels(G, pos, labels={i: ("alert" if i == 0 else ("payroll" if i == 3 else str(i))) for i in range(n)}, font_size=7, ax=ax, font_color=INK)
    ax.set_title(ttl, fontsize=9.5, loc="left", color=INK)
cb = fig.colorbar(nc, ax=axs, shrink=.6, pad=.01); cb.set_label("Relative per-node flux response  Σ|ΔP_ii(θ)| / max", color=INK)
axs[0].plot([], [], color=ORANGE, lw=3.2, label="Laundering loop (amounts conserved 1-5%/hop, <1 day/hop)")
axs[0].plot([], [], color=YELLOW, lw=2, ls="--", label="Benign loop (random amounts, spread over 30 days)")
axs[0].legend(loc="upper left", fontsize=8, bbox_to_anchor=(0, 0.02), ncol=2)
fig.suptitle(f"Flux evidence map. Across {len(ratios)} graphs, laundering-loop nodes out-respond benign-loop nodes in {win:.0%} of cases "
             f"(mean {ratios[:,0].mean():.2f} vs {ratios[:,1].mean():.2f})", x=0.01, ha="left", fontsize=10.5, color=INK)
fig.savefig(FIG + "/fig_c_fluxmap.png", dpi=150, bbox_inches="tight"); plt.close(fig)

# ---------------- hardware job circuits (exported, NOT submitted) ----------------
jobs = []
for g, (e, eps) in {"C4": (C4, None), "SG4": (SG4, None), "C4det": (C4, DET)}.items():
    for lbl, th in (("0", 0.0), ("pi8", np.pi / 8), ("pi4", np.pi / 4), ("3pi8", 3 * np.pi / 8), ("pi2", np.pi / 2)):
        qc = circ(e, th, eps, RG[g]); qc.name = f"{g}_th{lbl}"
        open(f"{JOB}/{qc.name}.qasm", "w").write(qasm2.dumps(qc))
        tq = transpile(qc, basis_gates=['rx', 'rz', 'cz'], coupling_map=[[0, 1], [1, 2], [2, 3], [3, 0], [1, 0], [2, 1], [3, 2], [0, 3]], optimization_level=3, seed_transpiler=1)
        jobs.append((qc.name, round(exact_P00(e, th, eps), 3), round(circ_P00(e, th, eps, RG[g]), 3), tq.count_ops().get('cz', 0), tq.depth()))
print("job circuits (name, exact P00, Trotter-r2 P00, CZ on 4-ring plaquette, depth):"); [print(" ", j) for j in jobs]
summ["jobs"] = jobs; json.dump(summ, open(D + "/figs_summary.json", "w"), indent=1)
