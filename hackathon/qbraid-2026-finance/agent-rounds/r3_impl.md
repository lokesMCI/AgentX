# R3 IMPL — final probe (synthetic 8-typology benchmark, figures, qBraid job spec, build plan)

All code is in `hack/probe3/`:
- `gen.py`: the generator and features.
- `bench.py` and `bench2.py` (results in `bench_out.txt`, `bench_out.json` and `bench2_out.txt`).
- `figs.py` (results in `figs_out.txt` and `figs_summary.json`).
- `figs/*.png` and `job/*.qasm`.

The venv is `scratchpad/venv`, with lightgbm and matplotlib added. Nothing was submitted to a QPU.

## 1. Richer synthetic benchmark (honest result: classical wins everywhere)

**Generator** (`gen.py`). Ego-graphs have n = 10–16 nodes, the alert node is 0, and edges carry (amount, day).

Benign graphs are built from these parts:
- A tree backbone plus extra edges, with lognormal amounts spread uniformly over 30 days.
- 25% contain a **payroll hub**: same day, amounts within ±3%, which is fast and near-conserving, so it is a hard negative for FAN-OUT.
- 25% contain a **merchant hub** (many small inflows).
- 30% contain a **benign random-amount cycle through the alert node**.
- 35% contain a **topology-matched decoy** of a random typology, with random amounts and slow timing.

Positives are 12% of graphs, spread evenly over the 8 IBM typologies. They are embedded at node 0, conserve 1–5% per hop, and take 0.02–0.6 days per hop.

**Hamiltonian ("electromagnetic money"):**
- Coupling: J = log1p(a/1e4) · exp(−max(0, |t − t₀| − 1)/3).
- Phase: θ ∈ {0, 0.4, 1.1}, used for direction.
- On-site potential: ε = 2 · (out − in)/(out + in), computed over the alert's busiest 3-day window. Nodes with no activity in that window get +1.5.
- Features: 93 symmetric features, made of spectral moments, P₀₀, mean return, chirality, |ΔP(θ) − P(0)| (global and centre column) and the maximum diagonal Δ, at t ∈ {0.5, 1, 2, 3.5}.
- Classical baseline C: 27 features covering degree, SCC, amount stats, centre in/out amounts and spread, and windowed activity and imbalance. It uses the same information as the walk.

**Protocol.**
- Per seed: 7,000 graphs, with 4,000 for training (≈512 positives) and 3,000 for testing (base rate 0.126).
- Model: LightGBM (300 trees, 15 leaves).
- Per-typology PR-AUC is computed on benign + that typology (base rate ≈ 0.018).
- 5 seeds. The whole run takes 67 s on 4 CPUs.

**Test PR-AUC (mean ± sd over 5 seeds):**

| features | ALL | FAN-OUT | FAN-IN | CYCLE | GA-SC | SC-GA | BIPART | STACK | RANDOM |
|---|---|---|---|---|---|---|---|---|---|
| **C classical** | **0.751±.01** | 0.344 | 0.478 | 0.542 | **0.547** | **0.662** | **0.085** | **0.617** | 0.452 |
| Q walk (θ + ε + J) | 0.564±.02 | 0.227 | 0.247 | 0.424 | 0.285 | 0.184 | 0.032 | 0.167 | 0.326 |
| Q, θ = 0 ablation | 0.480±.03 | 0.215 | 0.196 | **0.184** | 0.264 | 0.166 | 0.026 | 0.165 | **0.117** |
| Q, ε = 0 ablation | 0.499±.04 | 0.124 | 0.175 | 0.368 | 0.177 | 0.159 | 0.037 | 0.140 | 0.398 |
| C + Q stacked | 0.743±.00 | **0.355** | **0.488** | **0.558** | 0.543 | 0.631 | 0.069 | 0.583 | 0.455 |
| C_topo (degree only) | 0.304±.02 | 0.074 | 0.046 | 0.044 | 0.072 | 0.089 | 0.051 | 0.131 | 0.050 |
| C_topo + Q | 0.588±.02 | 0.228 | 0.254 | 0.405 | 0.322 | 0.211 | 0.040 | 0.200 | 0.327 |

**Findings.**
- **The physics works as designed, inside the walk.**
  - Phase on vs off (θ = 0) gives +0.24 PR-AUC on CYCLE and +0.21 on RANDOM, the two typologies with directed loops. It gives about 0 on the gauge-trivial ones (FAN, SC-GA, BIPARTITE, STACK), exactly as the flux theorem predicts.
  - The potential adds +0.10 on FAN-OUT and +0.11 on GA-SC, and +0.07 overall.
  - The potential hurts RANDOM (−0.07): random walks revisit nodes, so their imbalance is not clean.
- **The walk encodes amount and time signal.** Adding Q to a degree-only baseline nearly doubles PR-AUC (0.30 → 0.59).
- **The walk adds no lift over hand-made amount/degree statistics.** Stacked minus classical is −0.008 overall. Every per-typology difference is within ±0.03, about 1 sd, apart from STACK (−0.03) and SC-GA (−0.03).
- **The walk alone loses to classical** by 0.19 overall and by up to 0.48 (SC-GA, STACK).

**Low-label regime (the hoped-for advantage story): not supported.** Test PR-AUC is the mean over 5 seeds × 3 subsamples, with natural class ratio in training.

| positives in training | C (GBM) | Q (GBM) | C+Q (GBM) | C (LR) | Q (LR) | C+Q (LR) | Q θ=0 (GBM) |
|---|---|---|---|---|---|---|---|
| 30 | **0.596** | 0.429 | 0.578 | **0.646** | 0.395 | 0.556 | 0.365 |
| 100 | 0.683 | 0.500 | 0.676 | **0.695** | 0.477 | 0.660 | 0.415 |
| 300 | **0.731** | 0.541 | 0.728 | 0.712 | 0.520 | 0.708 | 0.462 |

- The QW features are *more* label-hungry, not less: 93 correlated dimensions against 27.
- Stacking hurts most at 30 positives (LR: −0.09).
- The only consistent low-label effect is phase on vs off: +0.06 to +0.08 at every label budget.

**Verdict.** Do not pitch a classification lift or a few-shot advantage. Pitch the walk as a **physics-constrained, explainable evidence channel**. Its selectivity per typology is predicted by theory and confirmed by the ablations. The fair comparison point is MagNet/classical, and classical matches or beats it today. These numbers are synthetic; HI-Small (F1) decides.

## 2. Figures (`probe3/figs/`, 150 dpi)

**(a) `fig_a_fringe.png`.** Shows P(0→0, t=2) against θ ∈ [0, π/2] for three circuits:

| circuit | exact | Trotter | noisy sim, post-selected |
|---|---|---|---|
| directed 4-cycle (C4) | contrast **0.90** | 0.95 at r=2 | 0.018 → **0.884**, keeps 77% |
| scatter-gather, same undirected square (SG4) | contrast **7e-16** | 2e-16 | **flat 0.086** |
| detuned C4, ε = (+2, 0, −2, 0) (source/sink hub) | contrast **0.08** | 0.24 at r=3 | 0.68 → 0.88 (**0.21**) |

- Noise model: 1% CZ depolarizing, 0.1% one-qubit error, 2–3% readout error.
- Caveat: at r=2 the Trotter error on the detuned circuit is 0.45, which is too coarse. Use r=3 for detuned circuits (error 0.17).

**(b) `fig_b_typology_delta.png`.** Four bars per typology:
- Phase on vs off
- Potential on vs off
- Q − C
- (C+Q) − C

**(c) `fig_c_fluxmap.png`.** Per-node flux response Σ|P_ii(θ) − P_ii(0)| with the potential on.
- Across 288 graphs, laundering-loop nodes average **0.69** against **0.30** for benign-loop nodes, and they out-respond the benign nodes in **74%** of graphs.
- Left panel: a typical case (seed 3, the first clean case).
- Right panel: a **failure mode** shown honestly (seed 0). The laundering loop runs through a payroll hub, which detunes it.

## 3. qBraid hardware job spec (NOT executed)

**Circuits.**
- 4 qubits. Initialise with X on q0. Run a 2nd-order Trotter evolution for t = 2.
- Each step is: RZ(−ε_q·dt/2), then the edges forward, then the edges in reverse, each as `XXPlusYYGate(dt, β=θ)`, then RZ(−ε_q·dt/2). Here dt = t/r.
- `XXPlusYYGate(2δ, θ)` on [j, k] equals exp(−iδ(e^{iθ}σ⁺_kσ⁻_j + h.c.)), verified to 1e-16 in R2.
- The RZ sign was verified against exact evolution to 3e-4 at r=64.
- QASM 2 for all 15 circuits is in `probe3/job/{C4,SG4,C4det}_th{0,pi8,pi4,3pi8,pi2}.qasm`.

| graph | edges | ε | r | CZ / depth (4-ring, opt 3) | ideal P₀₀ at θ = 0 / π/4 |
|---|---|---|---|---|---|
| C4 | 0→1→2→3→0 | – | 2 | 26 / 81 | 0.043 / 0.950 |
| SG4 | 0→1, 0→2, 1→3, 2→3 | – | 2 | 26 / 54 | 0.088 / 0.088 |
| C4det | C4 | (2, 0, −2, 0) | 3 | 38 / 117 | 0.733 / 0.977 |

- **θ grid:** {0, π/8, π/4, 3π/8, π/2}. The fringe has period π/2 because the loop flux is 4θ.
- **Shots:** 1000 per circuit.
- **Layout:** a 4-qubit **square plaquette**. Both Garnet and the Rigetti chips are square lattices. Pick it from `device.coupling_map` and the calibration. Note that the SDK's `device.best_qubits(4)` returns a *chain*, not a ring; on a chain C4 needs 42 CZ.

**Post-selection.** Keep only bitstrings with Hamming weight 1; excitation number is conserved. Report P₀₀ = n('0001')/n_kept, together with the keep fraction (77% in simulation) and Wilson CIs.

**Pass criteria:**
- C4 contrast ≥ 0.5.
- SG4 contrast ≤ 0.1.
- C4det contrast less than half of C4's.

**Cost** (R2 qBraid prices, $0.30 per task; re-check before submitting):

| plan | Rigetti ($0.000425/shot) | IQM Garnet ($0.00145/shot) |
|---|---|---|
| Core: 3 graphs × θ ∈ {0, π/4} = 6 circuits | **$4.35** | $10.50 |
| Full grid: 15 circuits | $10.88 | $26.25 |

The recommendation is the Rigetti full grid plus the IQM core set, about **$21.40 total**. If the budget is ≤$15, run the Rigetti full grid only.

**SDK.** These names were verified from the `qbraid==0.13.1` wheel source (`runtime/native/provider.py`, `device.py` and `result_data.py`):

```python
from qbraid import QbraidProvider            # QbraidProvider(api_key=None) reads saved creds
from qiskit import qasm2
provider = QbraidProvider()
print([d.id for d in provider.get_devices()])  # CONFIRM IDs: format "vendor:provider:qpu:name"
dev = provider.get_device("rigetti:rigetti:qpu:cepheus-1-36q")  # UNVERIFIED id; IQM e.g. "iqm:iqm:qpu:garnet"
assert dev.status().name == "ONLINE"
circs = [qasm2.load(f"job/{n}.qasm", custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS) for n in names]
jobs = dev.run(circs, shots=1000)            # QuantumDevice.run(run_input, *args, **kwargs) -> list[QbraidJob]
for j in jobs:
    j.wait_for_final_state(timeout=3600)     # QuantumJob.wait_for_final_state(timeout, poll_interval=5)
    counts = j.result().data.get_counts()    # Result.data -> GateModelResultData.get_counts()
    print(j.id, counts)                      # commit job IDs + raw counts to results/hw/
```

- The device IDs for Cepheus and Garnet are **not** present in the package source; only `qbraid:qbraid:sim:qir-sv` is. List them with `get_devices()`.
- QASM 2 serialises `XXPlusYYGate` as a custom gate definition. The safer route is to submit the Qiskit `QuantumCircuit` objects directly, or to transpile to `rx, rz, cz` first.

## 4. Final repo module list (≤ 9 h)

| module | source | hours |
|---|---|---|
| `qflux/hamiltonian.py`: H with J, θ and windowed ε; `window_stats` | `probe3/gen.py` (`hamiltonian`, `window_stats`) + `probe/qcore.py` `H1` | 0.5 |
| `qflux/features.py`: walk + classical features | `probe3/gen.py` (`walk_feats`, `classical_feats`) | 0.5 |
| `qflux/synth.py`: 8-typology generator | `probe3/gen.py` (`embed`, `gen`), ported directly | 0.25 |
| `data/hismall.py`: HI-Small loader, time-respecting ego-graphs (n ≤ 16), typology labels from Patterns.txt | new | 1.5 |
| `bench/run.py`: LightGBM, 5 seeds, per-typology PR-AUC, alerts/TP at 90% recall, ablations, learning curve → `results/summary.csv` | `probe3/bench.py` + `bench2.py` | 1.0 |
| `qflux/circuits.py`: symmetric Trotter, RZ potential, QASM export | `probe3/figs.py` `circ` + `probe/p3_circ.py` | 0.5 |
| `hw/submit_qbraid.py`, `hw/analyze.py`: submit, poll, post-select, Wilson CI, store job IDs | new, using §3 snippet + `p3b_noise.py` post-select | 1.0 |
| `explain/fluxmap.py`: per-node attribution + rendering | `probe3/figs.py` (`attribution`, panel c) | 0.5 |
| `viz/figs.py`: fringe (sim + hardware overlay), Δ bars | `probe3/figs.py` | 0.5 |
| `tests/`: SG4 gauge null < 1e-12, RZ-sign check, `XXPlusYYGate` mapping, Trotter convergence | `probe/p1_physics.py`, `p3_circ.py` | 0.75 |
| README with measured table, F1–F3 falsifiers and results | — | 0.75 |
| buffer for HI-Small surprises and QPU queue | — | 1.0 |
| **total** | | **8.75** |

Ported directly: `gen.py` (synth, Hamiltonian, features), `bench.py`, `figs.py` (`circ`, `attribution`, plots) and the `qcore.H1` / `XXPlusYYGate` mapping. Write fresh: the HI-Small loader and the qBraid submit/analyze code.
