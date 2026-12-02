# R2 Implementation Probe: Q-FLUX feasibility (measured)

Scripts and raw outputs are in `scratchpad/hack/probe/`: `qcore.py`, `p1_physics.py`, `p1c_pairs.py`, `p1d.py`, `p2_clf.py` (output in `p2_out.txt`), `p3_circ.py`, `p3b_noise.py` and `p4_scale.py`. The venv is `scratchpad/venv` (qiskit 2.6.2 + aer). Everything runs on 4 CPUs with no GPU.

## 1. Physics check (numpy)

**Model.** The edge j→k has H[k,j] = w·e^{iθ}. I verified numerically that the circuit equivalent is `XXPlusYYGate(2·dt, β=+θ)` on qargs [j,k], with an error of 1e-16. Edge weights are random amounts in [0.5, 2].

**(a) Gauge test.** The test sweeps θ ∈ [0, π] and t ∈ [0.1, 6].

| graph | max\|P(θ)−P(0)\| (1 walker) | max chirality \|P−Pᵀ\| | 2-walker (V=1) max\|ΔP\| |
|---|---|---|---|
| CYCLE-3 | 0.86 | 0.66 | 0.86 |
| CYCLE-4 | 0.97 | 3e-15 | 0.97 |
| CYCLE-5 | 0.68 | 0.51 | 0.63 |
| CYCLE-6 | 0.94 | 3e-15 | 0.80 |
| FAN-IN / FAN-OUT | 4e-15 / 7e-15 | ~0 | 1e-14 |
| SCATTER-GATHER / GATHER-SCATTER | 8e-15 / 3e-15 | ~0 | 1e-14 |
| BIPARTITE 3×3 / STACK 2-3-2 | 7e-15 / 1e-14 | ~0 | 1e-14 |
| shortcut triangle A→B→C, A→C | **0.86** | 0.72 | 0.86 |

What the table shows:
- **Confirmed.** The flux theorem holds to machine precision, including with amount weights and with 2 interacting walkers.
- **Even cycles are transport-symmetric.** On bipartite graphs, even directed cycles show no chirality (P = Pᵀ). Only their return probability changes.

Three caveats the pitch must absorb:
1. **The phase detects non-graded structure, not cycles.** Every graph that admits a "layer" potential is gauge-trivial: fan-in/out, scatter-gather, gather-scatter, bipartite and stack. Any layer-skipping shortcut is *not* gauge-trivial, so it lights up just like a cycle. **100% of random benign directed graphs (m = 1.5n, n = 6–12; 160 samples) are phase-sensitive.** The phase therefore flags "has a non-zero-flux loop", which is common in benign data too.
2. **The MagNet default q = 0.25 (θ = π/2) has a blind spot.** At that setting the directed 4-cycle has flux 2π, which is invisible: max\|ΔP\| = 1e-15. At θ = π/4 the change is 0.996. Use incommensurate θ, for example {0.4, 1.1} rad.
3. **Walk observables see only the undirected graph plus the loop fluxes.** On trees the direction is invisible, so FAN-IN ≡ FAN-OUT and G ≡ reverse(G).
   - In a random search, thousands of non-isomorphic directed pairs (n = 5–7) had identical 1-walker fingerprints. A 2-walker separated **0** of them, with V = 0 or V = 1.
   - Adding an on-site **net-flow potential** ε_i = 0.5·(out−in)/deg breaks the degeneracy. For example, it separates fan-in from fan-out. Collisions fall to 35 → 19 → 1 → 0 at n = 6, 6, 7, 8, and a 2-walker still separates none of the remaining ones.
   - **Put the potential term into the Hamiltonian.** This is the ISO 20022 "on-site potential" idea from the critique, and here it is required, not cosmetic.

**(b) Do 2 walkers beat 1 walker?** Test pair: Shrikhande vs the 4×4 rook graph, both SRG(16,6,2,2).

| invariant | max difference |
|---|---|
| 1-walker spectrum | 4e-15 (cannot separate) |
| 1-walker sorted P(t) | 3e-16 (cannot separate) |
| 2-walker, V = 0 (2-token graph) spectrum | 9e-15 (cannot separate, as Audenaert 2007 predicts) |
| 2-walker, V = 0 sorted P(t) | **0.098 (separates)** |
| 2-walker, V = 1 spectrum | **0.44 (separates)** |
| 3-walker, V = 0 spectrum | **0.59 (separates)** |

**Verdict on expressivity.** The gain from multiple walkers is real on dense, symmetric graphs. On sparse AML-like directed ego-graphs (n ≤ 8) I found no case where a 2-walker separates something the 1-walker plus potential cannot.

## 2. Classifier smoke test (synthetic data, honest)

**Setup:**
- Ego-graphs with n = 8–13 and m ≈ 1.1–1.8n.
- Benign graphs mix 4 families: ER, merchant fan-in hub, payroll fan-out hub, and reciprocal.
- 10% are positives: 7 typologies embedded at the centre node, plus background and noise edges.
- 600 graphs per seed, 5 seeds, out-of-fold predictions from 5-fold CV.
- Per-typology PR-AUC is computed on BENIGN plus that typology, so the base rate is about 0.014.

| features (LR) | ALL PR-AUC | CYCLE | FAN-IN | FAN-OUT | SC-GA | GA-SC | BIPART | STACK |
|---|---|---|---|---|---|---|---|---|
| A0 classical stats | **0.519±0.033** | 0.17 | 0.09 | 0.15 | 0.44 | 0.13 | 0.44 | 0.67 |
| A classical + directed-cycle counts | 0.499±0.038 | 0.16 | 0.14 | 0.14 | 0.41 | 0.14 | 0.42 | 0.60 |
| B WL-subtree (hashed) | 0.121 | 0.02 | 0.02 | 0.02 | 0.01 | 0.03 | 0.06 | 0.03 |
| C magnetic Laplacian, q = .25 | 0.170 | 0.03 | 0.03 | 0.04 | 0.04 | 0.03 | 0.05 | 0.11 |
| C′ magnetic Laplacian, q = .07 | 0.283 | 0.05 | 0.08 | 0.05 | 0.17 | 0.06 | 0.10 | 0.21 |
| D 1-walker chiral | 0.439±0.076 | 0.09 | 0.11 | 0.14 | 0.38 | 0.09 | 0.31 | 0.54 |
| E 1-walker, θ = 0 | 0.371±0.067 | 0.07 | 0.05 | 0.06 | 0.30 | 0.06 | 0.23 | 0.39 |
| F 2-walker chiral, V = 1 | 0.388±0.046 | 0.03 | 0.06 | 0.06 | 0.22 | 0.06 | 0.31 | 0.54 |
| F0 2-walker, θ = 0 | 0.386 | 0.06 | 0.05 | 0.07 | 0.33 | 0.06 | 0.20 | 0.49 |
| A0 + D | 0.484 | 0.12 | 0.12 | 0.16 | 0.43 | 0.11 | 0.34 | 0.62 |
| A + D + F | 0.452 | 0.04 | 0.11 | 0.10 | 0.46 | 0.10 | 0.30 | 0.57 |

A random forest gives the same ordering:

| features (RF) | ALL PR-AUC |
|---|---|
| A0 | 0.489 |
| A | 0.499 |
| A0 + B | 0.486 |
| D | 0.383 |
| E | 0.309 |
| F | 0.368 |
| A + D | 0.462 |

**Findings:**
- **The phase helps standalone.** Chiral (D) beats θ = 0 (E) by +0.07 PR-AUC with LR and with RF. The gain is consistent but only about 1 sd over 5 seeds.
- **No lift on top of classical degree statistics.** Every combination with A/A0 lands at or below A0 alone. Small-sample over-fitting dominates.
- **The 2-walker gives no lift** over the 1-walker, standalone (0.39 vs 0.44) or stacked.
- **CYCLE is the hardest typology for every method**, including explicit directed-cycle counts (0.16). The reason is that the benign ER backgrounds already contain directed cycles, which matches the 100% phase-sensitivity finding above.
- **The magnetic-Laplacian spectrum is weak** as a raw feature, and q = .25 is worse than q = .07, which matches the blind spot in §1.
- **This synthetic benchmark is crude.** It has no amounts, no timestamps and no currency. The only conclusion it supports is that **structure-only walk features are not a free win**. The real HI-Small run, with amount weights, a net-flow potential and time ordering, decides the outcome.

## 3. Circuit check (qiskit)

**Hero demo.** The directed C4 and the 4-node SCATTER-GATHER have the *same undirected graph*; only the edge orientation differs. The table shows return probability P(0→0, t = 2).

| θ | C4 exact | C4 Trotter r=4 | C4 r=8 | SG4 exact | SG4 r=4 |
|---|---|---|---|---|---|
| 0 | 0.030 | 0.083 | 0.040 | 0.030 | 0.030 |
| π/6 | 0.466 | 0.659 | 0.526 | 0.030 | 0.030 |
| π/4 | 0.905 | 0.830 | 0.886 | 0.030 | 0.030 |
| π/3 | 0.466 | 0.659 | 0.526 | 0.030 | 0.030 |
| π/2 | 0.030 | 0.083 | 0.040 | 0.030 | 0.030 |

- **The SG4 null is exact even after Trotterisation**, because every gate is gauge-covariant.
- **C3 chirality P(0→1) − P(0→2):** exact ±1.000, and the circuit with r = 3 gives −0.894 / +0.861.
- **First-order Trotter is a problem.** It creates a spurious −0.18 chirality at θ = 0, so **use symmetric (2nd-order) Trotter**.
- **The 2-excitation circuit matches the numpy Hk** to 0.05 at r = 16.

**Noisy Aer run.** Noise model: 1% CZ depolarizing, 0.1% 1-qubit error, 2–3% readout error. Circuit: symmetric Trotter, r = 2, 26 CZ, depth 106, 1000 shots.

| condition | C4 at θ = 0 | C4 at θ = π/4 | SG4 across θ |
|---|---|---|---|
| raw counts | 0.048 | 0.64 | — |
| **post-selected on excitation number = 1** | **0.066** | **0.887** | flat at 0.109 |

Post-selection keeps 73% of shots. The fringe survives easily, and excitation-number conservation acts as free error mitigation.

**Transpile cost** at optimization level 3 and t = 2. Each cell gives CZ count / depth. "All-to-all" is the CZ count without a coupling map.

| graph | n | r | all-to-all CZ | heavy-hex (rz, sx, x, cz) | 4×5 grid (rx, ry, cz) |
|---|---|---|---|---|---|
| cycle | 4 | 2 / 4 | 16 / 32 | 25/99, 53/203 | 16/65, 32/129 |
| scatter-gather | 4 | 2 / 4 | 16 / 32 | 22/69, 50/145 | 16/41, 32/73 |
| cycle | 6 | 2 / 4 | 24 / 48 | 48/167, 96/336 | 24/97, 48/193 |
| scatter-gather | 6 | 2 / 4 | 32 / 64 | 59/146, 124/273 | 44/114, 88/214 |
| random ego (m = 1.5n) | 6 | 2 / 4 | 36 / 72 | 55/148, 109/279 | 51/145, 88/260 |
| cycle | 8 | 2 / 4 | 32 / 64 | 44/185, 88/369 | 32/129, 64/257 |
| scatter-gather | 8 | 2 / 4 | 48 / 96 | 93/222, 188/407 | 60/154, 120/286 |
| random ego (m = 1.5n) | 8 | 2 / 4 | 48 / 96 | 94/207, 201/464 | 69/162, 146/352 |

Each edge per Trotter step costs 2 CZ. **Running hardware is credible only for n = 4 (16–32 CZ).** At n ≥ 6 the circuits exceed about 50 CZ, so present those as roadmap.

**Shot cost on qBraid** ($0.30 per task plus the per-shot price):

| demo | Rigetti ($0.000425/shot) | IQM Garnet ($0.00145/shot) |
|---|---|---|
| 8 circuits × 1000 shots | **$5.80** | **$14.00** |
| full fringe: 2 graphs × 9 θ (18 circuits × 1000 shots) | $13.05 | $31.50 |

## 4. Simulation scaling

Timings are on 1 core under load. "Features" means the full feature vector for 2 θ values and 4 times, using dense eigh.

| n | k | dim | features per graph (s) | 5k alerts (min) |
|---|---|---|---|---|
| 12 | 2 | 66 | 0.004 | 0.4 |
| 16 | 2 | 120 | 0.011 | 0.9 |
| 20 | 2 | 190 | 0.024 | 2.0 |
| 12 | 3 | 220 | 0.05 | 4.2 |
| 16 | 3 | 560 | 0.70 | 58 |
| 20 | 3 | 1140 | 4.4 | 365 |

Half filling uses a sparse matrix and Krylov evolution of one state:

| n, k | dim | time |
|---|---|---|
| n = 16, k = 8 | 12,870 | 0.24 s |
| n = 20, k = 10 | 184,756 | 5.2 s |

**Practical limits:**
- k = 2 is trivially cheap up to n = 20 or more.
- k = 3 is practical up to n ≈ 12–14 for 5k alerts. Above that, use Krylov on a few initial states instead of dense eigh.
- Exact classical simulation is comfortable to about n = 24 at half filling. The "classically hard" regime starts at n ≳ 40–50 with k ≈ n/2, which confirms the roadmap framing.

## 5. Go / no-go and module plan

**GO, with the headline reframed.**

The physics and hardware story is strong and measured:
- The flux selectivity theorem holds exactly.
- Trotter circuits reproduce it.
- The noisy-hardware fringe survives with post-selection.
- The demo costs $6–14.

The *classification-lift* story is **not** supported on synthetic data:
- There is no gain over classical degree statistics.
- The 2-walker adds nothing over the 1-walker.

So do not promise "quantum beats GBDT". Pitch these three things:
1. **A physics-guaranteed, typology-selective evidence channel.** It comes with the flux map, and its selectivity is the point.
2. **An honest falsifier result** on HI-Small.
3. **Multi-walker expressivity** as a roadmap claim, backed by the SRG demo, at n ≳ 40 in consortium graphs.

Required design changes:
- Add the on-site net-flow potential.
- Use incommensurate θ, not MagNet's q = .25.
- Use symmetric Trotter.
- Weight edges by amount.
- Use time-respecting edges. Without them, benign ER-like loops swamp the cycle signal.

| module | content | hours |
|---|---|---|
| `data/ibm_loader.py` | HI-Small + Patterns.txt parser, typology tags | 1.0 |
| `data/synthetic.py` | port of `p2_clf.make_dataset` (fallback) | 0.3 |
| `sieve/gbdt.py` | LightGBM on transaction and account features, borderline band | 1.5 |
| `graph/ego.py` | directed, amount-weighted, time-windowed ego-graphs (n ≤ 14) and the net-flow potential | 1.0 |
| `qflux/hamiltonian.py` | H1, Hk (k = 1, 2), potential, V (port of `qcore.py`) | 0.5 |
| `qflux/features.py` | walk features, flux map Δp_i = p_i(θ) − p_i(0), chirality | 0.7 |
| `baselines/` | classical stats, magnetic Laplacian, WL (`p2_clf` versions) | 0.5 |
| `eval/bench.py` | 5 seeds, per-typology PR-AUC, alerts/TP at 90% recall, stacking, θ-ablation | 1.5 |
| `qflux/circuits.py` | symmetric-Trotter XXPlusYY, post-selection, qBraid submit and cost estimate | 1.0 |
| `viz/` | fringe plot, flux evidence map | 1.0 |
| `drift/bec.py` (optional) | self-fidelity drift detector | 1.0 |
| **Total** | | **≈ 9–10 h** (8 h without BEC) |
