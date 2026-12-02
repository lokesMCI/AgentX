# Q-FLUX AML: Feasibility Report and 24-Hour Plan
**qBraid × NQAC × Polsky Center, 2026 Quantum Applications Hackathon, Challenge 3 (Northern Trust): Detecting illicit money movement in high-value payments**

*Prepared Tue Dec 1, 2026, 7:47 PM CT. Submission deadline: **Wed Dec 2, 11:59 PM CT** (about 28 h away). Planned hard submit: **9:59 PM CT Wed**.*

> **Tagline:** *Money that comes back leaves a phase.*
>
> **One-sentence claim (title slide):** Q-FLUX AML turns each borderline wire's payment neighbourhood into a gauge-field Hamiltonian (direction as magnetic flux, flow imbalance as electric potential). Its quantum interference therefore responds selectively to closed, pass-through money loops. We prove that selectivity, show it on a QPU, benchmark openly against a classical twin that matches it today, and pre-register the interacting-walker scale at which quantum must win or be dropped.

---

## 0. TL;DR

| | |
|---|---|
| **Concept** | A classical LightGBM monitor scores every payment. Only *borderline* alerts get a quantum-walk "second opinion" on their directed transaction neighbourhood. That walk is wired so that physics (gauge invariance) makes it respond **only to closed directed loops**, which is the laundering round-trip signature. Loops through imbalanced hubs (payroll, merchants) are suppressed. It returns a **flux evidence map**: which accounts form the loop. |
| **Why it's different** | The visible competitor (public repo `qml-q-sieve-aml-detection`) does LightGBM → 12-qubit quantum kernel → PU learning. Ours is a *physics-derived, typology-selective, explainable* mechanism with a *pre-registered falsifier*. It is the first quantum-walk method applied to AML that we could find, and the first to compose flux with an imbalance gate. |
| **What's proven (in simulation)** | <ul><li>Selectivity: a directed 4-cycle gives fringe contrast **0.90**; scatter-gather on the same square gives **7×10⁻¹⁶**.</li><li>Noisy, post-selected circuit: 0.018 → 0.884.</li><li>Conservation gate cuts an imbalanced loop's contrast to 0.08.</li><li>The phase adds **+0.24 PR-AUC on CYCLE** and ≈0 on loop-free typologies, exactly as predicted.</li></ul> |
| **What's honest** | On synthetic data, **classical features still win**: PR-AUC 0.751 (classical) vs 0.564 (quantum walk) vs 0.743 (stacked). There is no low-label advantage either. The 1-walker version is classically simulable (= MagNet magnetic Laplacian + a diagonal). We say this first. |
| **Quantum-advantage story** | Hypothesis **H1**: *interacting* multi-walker dynamics on cross-bank neighbourhoods of 40–100 accounts, where classical simulation cost grows as C(n,k). Three falsifiers (F1–F3) say exactly when to kill it. |
| **Feasibility** | **GO.** About 8.75 h of build, much of it already prototyped (`prototype-probes/`). Real-hardware demo costs **≈$4–11 on Rigetti** or $10–26 on IQM via qBraid. |
| **Critic's projected scores** | Quantum advantage **3.0/5** · Real-world impact **3.0/5** · Roadmap **4.5/5**. §8 lists what raises each. |

---

## 1. The competition

| Item | Detail |
|---|---|
| Organisers | qBraid, NQAC (National Quantum Algorithm Center), Polsky Center (UChicago). Part of Quantum Developer Day (Dec 7, Microsoft Innovation Hub, Chicago). |
| Who can enter | **Quantum startups, pre-seed to Series C. The lead entrant must be a legal entity.** Students and academics may join only as partners. ⚠️ *Confirm your eligibility tonight.* |
| Deliverables | (1) **5–8 slide deck**: approach, why quantum may beat classical, research roadmap. (2) **Private GitHub repo** with a prototype, shared with the judges. Benchmarks are welcome but optional. Submission instructions are on the qBraid Discord (#hackathon-registration). |
| Judging (3 questions) | **Quantum advantage**: plausible approach to demonstrating it? **Real-world impact**: meaningful impact on the problem? **Realistic roadmap**: credible plan to assess it? |
| Prize | $1,000, a presentation at Quantum Developer Day (Dec 7), and a 2027 NQAC showcase. |
| Timeline | Due Dec 2, 11:59 PM CT → judging Dec 3 → winners notified Dec 4 → winner presents Dec 7. |
| Resources | Opt-in qBraid credits for QPUs/GPUs/CPUs. Any tools are allowed. |

### Challenge 3, as written (Northern Trust)
Detect fraud and laundering in **high-value payment flows** where events are **extremely rare**. The brief names two threats:
- **payment fraud**: account takeover and business email compromise (BEC) redirecting a wire;
- **money laundering**: layering through chains of accounts, across banks and borders.

Signals show up in **relationships** (fan-out, fan-in, cycles, rapid layering), so this is a **graph problem with extreme class imbalance and incomplete labels**. Suggested quantum entry points are rare-event quantum classifiers, quantum generative augmentation, and quantum optimisation for suspicious subgraphs.

The reference dataset is IBM Transactions for AML (Altman et al., NeurIPS 2023). HI-Small has 5.08M transactions, about 1 laundering in 981, and 8 typologies.

---

## 2. How this plan was produced (the agent loop)

```
            ┌──────────── Orchestrator (competition brief = ground truth) ────────────┐
            │                                                                          │
  Round 1:  Research agent ── Implementation scout ── Submission/pitch strategist      │
            └──────────────► Critic R1: "1-walker = classical MagNet. Reframe."       │
  Round 2:  Research verification ── Feasibility probe (code) ── Deck + timeline       │
            └──────────────► Critic R2: "Holonomy idea unsound; corrected to           │
                              'electromagnetic money'. Classical still wins."          │
  Round 3:  Prior-art + real-data check ── 8-typology benchmark + figures + QPU spec   │
            └──────────────► Critic R3: CONVERGED. Keep Q-FLUX; add E1/E2; build.      │
```

How the idea evolved, and why it is better for it:

| Round | Leading idea | What the critic or the data killed | What survived |
|---|---|---|---|
| 1 | Generic quantum kernel + incomplete-label learning | A competitor's public repo already does exactly this | Graph-structural quantum approach |
| 1→2 | Chiral (direction-phased) quantum walk on alert neighbourhoods | 1-walker = MagNet magnetic Laplacian (classical); "classical can't see cycles" is false (Multi-GNN F1 68%) | Flux selectivity theorem; quantum claim moves to *interacting* walkers |
| 2 | Q-FLUX v1 (constant phase) | Measured: 100% of benign graphs also contain loops, so no lift over classical stats (0.44 vs 0.52) | Physics confirmed (Δp 0.68–0.97 on cycles vs ≤1e-14 otherwise) |
| 2→3 | "Attribute holonomy" (put amounts into the phase) | Mathematically unsound: ratio and time-gap phases are pure gauge and cancel | **Corrected "electromagnetic money"**: direction → phase, log-amount → coupling, net-flow imbalance → potential. The phase × potential interaction adds +0.35 PR-AUC inside the walk |
| 3 | Q-FLUX AML (final) | No PR-AUC lift over strong classical; no low-label edge | Selectivity theorem, conservation gate, flux evidence map, hardware demo, falsifiable H1 |

All raw agent outputs are in `agent-rounds/`. Probe code and measured outputs are in `prototype-probes/`.

---

## 3. Research landscape

### 3.1 What exists (cite these; don't claim them)
- **No robust quantum advantage for fraud or AML has been shown.** Fair benchmarks favour classical: Bowles, Ahmed & Schuld 2024; FD4QC 2025 on IBM AML; Weinberg 2026 on Elliptic.
- **Narrow positive evidence:**
  - Grossi et al. 2022 (IBM / Intesa Sanpaolo): the quantum classifier disagrees with XGBoost on about 5% of cases, and combining them gives +1% accuracy.
  - Kyriienko & Magnusson 2022: unsupervised quantum kernel, +15% AP in 20-qubit simulation.
  - Rigetti / HSBC: gains on the high-value subset.
- **Industry:**
  - Lloyds + IBM (Apr 2026): 9-month experiment on a 156-qubit Heron; quantum optimisation recovered a planted mule account.
  - HSBC with Quantinuum, IonQ and IBM. JPMorgan streaming anomaly work on Quantinuum Helios.
  - **FCA Quantum Experimentation Group** (announced Nov 5 2026; registration closes Dec 31 2026; starts Q1 2027).
- **Classical baselines on IBM HI-Small / LI-Small (minority F1 %):**

  | Method | HI-Small | LI-Small |
  |---|---|---|
  | XGBoost + graph features | 63.2 | 27.3 |
  | Multi-GNN (Egressy 2024) | 68.2 | 33.1 |
  | FraudGT | 76.4 | 47.0 |

  Egressy shows reverse message passing + port numbering already recovers most of the cycle and scatter-gather gap. **Do not say "classical can't detect cycles."**
- **Classical ingredients of our method already published:**
  - MagNet (direction as phase, NeurIPS 2021);
  - FlowScope (flow conservation, AAAI 2020);
  - Hodge loop-flow decomposition of XRP flows (Ikeda & Chakraborty 2023);
  - HodgeRank (2011);
  - directed quantum-walk kernel (Minello, Rossi & Torsello 2019);
  - multi-walker / quantum evolution kernels (Pasqal: Henry 2021, Albrecht 2023, Kasture 2025).

### 3.2 Our honest novelty statement
> "Loop flow, flow imbalance and magnetic phase are each classical ideas. **Their gated composition in one Hamiltonian per alert, and its test as a quantum walk for AML, are ours.** We found no prior quantum-walk method for AML or fraud."

### 3.3 The theory behind it, in plain words
- **Gauge invariance:** if direction is encoded as a complex hopping phase, any phase along a *tree* can be removed by redefining node phases. Only the **total phase around a closed directed loop (flux)** changes the walk.
  - Directed cycle A→B→C→D→A: flux 4θ ≠ 0, so the walk feels it.
  - Scatter-gather on the same square: θ+θ−θ−θ = 0, so the walk is blind to it.
  - **This is a prediction about which typologies benefit, made before seeing the data.**
- **Conservation gate:** an on-site potential equal to each account's net-flow imbalance (out − in, FX-normalised, ≥7-day window) detunes loops that pass through sources or sinks (payroll, merchants). Pass-through mule loops (in ≈ out) stay resonant.
  - Real IBM data check: laundering hops pass on **91–108%** of what they receive in USD terms, once you normalise with the generator's fixed FX rates.
- **Where quantum could enter (H1):** one walker is an n×n matrix exponential, which is classically trivial. With k interacting walkers (XY + ZZ on n qubits), the state space is C(n,k).
  - Kasture 2025: k-walkers have "similar distinguishing abilities and complexities as classical k-WL", so the advantage argument is **cost per alert**, not expressivity.
  - Becomes classically hard only for n ≳ 40–60 with k growing, which matches **merged cross-bank neighbourhoods**.
  - The natural hardware is **gate-based superconducting** (IBM Nighthawk in Chicago, IQM, Rigetti): phases are free Rz gates and shots are fast. Neutral atoms do not natively support per-edge complex phases.

---

## 4. Feasibility: measured, not assumed

All numbers come from probe runs in this session (`prototype-probes/`).

### 4.1 Physics and circuits
| Test | Result |
|---|---|
| Phase sensitivity, directed cycles length 3–6 | Δp **0.68–0.97** |
| Phase sensitivity, fan-in/out, scatter-gather, gather-scatter, bipartite, stack | **≤1e-14** (theorem holds) |
| MagNet default q=0.25 on a 4-cycle | **Blind** (Δ 1e-15). Use incommensurate θ ∈ {0.4, 1.1} |
| 4-node circuit (XXPlusYYGate, 2nd-order Trotter r=2) | 26 CZ on a square plaquette |
| Noisy sim (1% 2Q error), keep only 1-excitation shots | Fringe **0.018 → 0.884**, 77% of shots kept |
| Detuned loop (imbalanced hub) | Contrast 0.90 → **0.08** (needs r=3, 38 CZ) |
| Simulation scale | 2-walker on 5k alerts: 0.4–2 min (n=12–20). 3-walker: 58 min at n=16. Exact simulation is comfortable to n≈24 |

### 4.2 Benchmark (synthetic, 8 typologies, benign hubs and decoys, 5 seeds, base rate 0.126)
| Features | PR-AUC |
|---|---|
| Classical degree + amount stats (LightGBM) | **0.751** |
| Quantum-walk features (Q-FLUX k=1) | 0.564 |
| Walk, phase off (θ=0) | 0.480 |
| Walk, potential off | 0.499 |
| Classical + walk (stacked) | 0.743 |

- **Per typology:** the phase adds **+0.24 on CYCLE** and **+0.21 on RANDOM**, and ≈0 on loop-free typologies, as predicted. The potential adds +0.10 on FAN-OUT and +0.11 on GATHER-SCATTER.
- **Flux evidence map:** laundering-loop nodes score **0.69 vs 0.30** for benign-loop nodes and win in **74%** of 288 graphs. This still needs classical controls (experiment E1).
- **Learning curve (30/100/300 positives):** classical 0.60/0.68/0.73 vs walk 0.43/0.50/0.54. **No low-label advantage; don't claim one.**

### 4.3 Compute, data and cost
| Resource | Status |
|---|---|
| Python stack | qiskit 2.6, qiskit-machine-learning, `qbraid` 0.13.1, pennylane, lightgbm, networkx: all pip-installable |
| qBraid SDK calls | `QbraidProvider().get_device(id).run(circ, shots=…)`, `job.wait_for_final_state()`, `job.result().data.get_counts()` are confirmed in the 0.13.1 source. Device IDs must be checked with `get_devices()` |
| QPU job (15 circuits × 1000 shots) | **Rigetti ≈ $10.88** (core 6 circuits: $4.35); IQM Garnet ≈ $26.25. **Avoid the IonQ QPU** (≥$200 per task); use the IonQ noisy simulator instead. 100 qBraid credits = $1 |
| Ready-made circuits | `prototype-probes/probe3/job/*.qasm` (C4, SG4, C4-detuned × 5 θ values) |
| IBM AML HI-Small data | **Must be downloaded on your laptop or in qBraid Lab** (Kaggle is blocked in this cloud container). ~0.5 GB |
| Data gotchas | <ul><li>Normalise FX to USD.</li><li>Use a symmetric ≥7-day window (some cycles aren't time-ordered).</li><li>Drop or disclose days 10–17 (59% illicit, a generator flush).</li><li>Exclude Payment Format (ACH leakage).</li><li>38% of illicit rows belong to no pattern.</li><li>11.6% of rows are self-loops.</li></ul> |

**Feasibility verdict: GO.** Every component has run here in prototype form. The two unknowns, the real-data result (F1) and the QPU queue, each have a pre-written fallback.

---

## 5. The solution to build: Q-FLUX AML

```
ISO 20022 wires (pacs.008) ─► LightGBM sieve + graph features (scores 100%, <100 ms, ≥95% recall)
                                     │
                          borderline band (classical uncertain)
                                     │
               directed ego-graph (≤12–16 accounts, ≥7-day window, USD-normalised)
                                     │
      H = Σ J_ij (e^{iθ} σ⁺_i σ⁻_j + h.c.) + Σ ε_i n_i
          J = log-amount coupling · θ = direction flux · ε = net-flow imbalance
                                     │
    walk features (sim today, k=1)  ──►  stacked score  ──►  analyst queue
    flux evidence map per account    ──►  SAR narrative / model-risk evidence
    QPU fringe demo (qBraid → Rigetti/IQM): physics validated on hardware
```

**ISO 20022 mapping (architecture slide):** amount → coupling J; debtor→creditor direction → phase θ; FX-normalised net flow and a new-beneficiary flag → potential ε. The new-beneficiary flag is how the BEC / account-takeover half of the brief enters, as a roadmap line.

**Experiments to add (critic R3, the only additions worth the time):**
- **E1, evidence-localisation control (~1.5 h, highest value).** Rank nodes by:
  - (a) Q-FLUX flux response;
  - (b) |imbalance| only;
  - (c) classical Hodge loop-flow;
  - (d) magnetic-Laplacian eigenvector;
  - (e) TreeSHAP.

  Score each with hit@k and AUROC for laundering-loop nodes. If (a) beats (b) and (c), the gated composition has measured value. That is something no kernel-classifier entry can show.
- **E2, borderline-band routing (~1 h).** Classical vs classical + walk only on alerts the classical model is unsure about. Report alerts per true positive at 90% recall and recall@top-k. Expect a null and report it either way.

**Claims now / hypothesis / falsifiers (slide 4):**
1. *Selectivity theorem*: measured (0.90 vs 7e-16; +0.24 on CYCLE, ≈0 on loop-free typologies, predicted beforehand).
2. *Conservation gate + explainable evidence*: 0.90 → 0.08 detune; flux map 0.69 vs 0.30 (E1 controls).
3. *No lift today*: 0.751 vs 0.564 vs 0.743; the 1-walker is classical.
- **H1:** interacting walkers (k ≥ 2) on cross-bank neighbourhoods (n = 40–100) reduce **cost per alert at equal accuracy** versus the best classical simulation.
- **F1:** no lift on HI-Small *and* no E1 localisation gain → kill the encoding.
- **F2:** at n ≤ 20, k=2/3 add nothing over k=1 + WL → buy no hardware time.
- **F3:** at n = 30–50, the QPU loses to tensor-network simulation at equal wall-clock and accuracy → stop.

**Banned phrases:**
- "exponential"
- "quantum advantage achieved"
- "outperforms"
- "classical can't detect cycles"
- "beyond k-WL"
- "first quantum AML"
- "reduces false positives by X%" (not measured)
- "multi-walker" for the prototype (it is k=1)

---

## 6. Pitch deck (7 slides)

| # | Title / hook | Content | Visual | Criterion |
|---|---|---|---|---|
| 1 | **"1 in ~1,000 wires is dirty, and >90% of alerts are wrong."** | <ul><li>BEC losses ~$3.0B (FBI IC3 2025).</li><li>FedNow/RTP limit $10M.</li><li>$61B/yr US + Canada compliance spend.</li><li>Laundering lives in relationships, mostly unlabelled.</li><li>Title-slide claim and your startup's name.</li></ul> | 3 stat tiles + a grey graph with one highlighted directed loop | Impact |
| 2 | **"Classical does the heavy lifting; quantum gives the second opinion."** | <ul><li>Sieve → borderline band → Q-FLUX walk → stacked score + flux map → analyst.</li><li>Quantum is never in the payment's critical path.</li><li>ISO 20022 → Hamiltonian mapping.</li></ul> | Block diagram, quantum box in accent colour | Approach / Impact |
| 3 | **"Money that comes back leaves a phase."** (hero slide) | <ul><li>Gauge invariance: only closed directed loops carry flux.</li><li>The imbalance potential gates out payroll/merchant hubs.</li><li>Novelty sentence (§3.2).</li></ul> | `figs/fig_a_fringe.png` (+ QPU points) and `figs/fig_c_fluxmap.png` | Advantage / Impact |
| 4 | **"Why quantum, and how we'd prove ourselves wrong."** | <ul><li>Ladder: classical twin (MagNet) → typology prediction → interacting walkers (Kasture wording) → simulability boundary → F1–F3.</li><li>Claims-now vs H1.</li></ul> | 5-rung ladder + C(n,k) vs n plot with a "laptop limit" line | **Quantum advantage** |
| 5 | **"Measured, not promised."** | <ul><li>Honest table: classical / walk / ablations / stacked.</li><li>E1 and E2 lines.</li><li>HI-Small F1 result.</li><li>QPU job ID.</li></ul> | `figs/fig_b_typology_delta.png` + results table | Advantage / Impact |
| 6 | **"Fewer false wires, reasons attached, governance-ready."** | <ul><li>Analyst hours (illustrative: 10k alerts × 95% false × 30 min = 4,750 h; each 10% cut ≈ 475 h).</li><li>Decision support, not autonomous blocking (Northern Trust's stated posture).</li><li>**SR 26-2 / OCC 2026-13** model risk: the theorem supports conceptual soundness, the falsifier supports outcomes analysis. *(SR 11-7 was superseded Apr 2026.)*</li></ul> | Hours waterfall (labelled illustrative) + 2×2 icon grid | **Real-world impact** |
| 7 | **"Develop → Validate → Scale, with kill switches."** | <ul><li>**0–6 mo:** full IBM AML (HI/LI, Small→Large) + Northern Trust sandbox; GPU tensor-network sim k ≤ 4, n ≤ 30. Gate: F1/F2.</li><li>**6–18 mo:** IBM System Two (Chicago) / IQM / Rigetti at n = 30–100. Gate: F3.</li><li>**18–36 mo:** shadow mode on Northern Trust wire alerts with an SR 26-2 validation pack. Gate: ≥10% fewer alerts per TP at fixed recall.</li><li>**Ask:** 2027 NQAC Grand Challenge ($125k postdoc; Illinois university + qBraid + Northern Trust as end user) + FCA QEG registration by Dec 31.</li><li>Per-phase resource row: qubits, 2Q depth, shots, $/alert.</li></ul> | Gantt chart with go/no-go diamonds + partner badges | **Roadmap** |

**Elevator pitch (≈70 words):** "Laundering hides in loops: money that leaves and comes back. Q-FLUX keeps the bank's classical monitor in charge and gives borderline wires a physics-based second opinion. Its quantum walk feels only closed, pass-through money loops, and shows analysts exactly which accounts form them. We prove the selectivity, run it on real quantum hardware, publish the classical twin that matches it today, and state the scale at which quantum must win or be dropped."

---

## 7. Execution plan (Tue 8 PM CT → Wed 9:59 PM CT)

You plus an AI coding agent. Per-module estimates come from the implementation agent (§9).

### Tonight (Tue)
| Time (CT) | Block | Deliverable |
|---|---|---|
| 20:00–20:45 | **A. Admin** | <ul><li>⚠️ **Confirm eligibility** (startup legal entity as lead).</li><li>Join the qBraid Discord, register the team, read the submission instructions.</li><li>Opt in to qBraid credits and get an API key.</li><li>Create the private GitHub repo.</li><li>**Start the HI-Small download on your laptop** (Kaggle `ealtman2019/ibm-transactions-for-anti-money-laundering-aml`).</li></ul> |
| 20:45–21:45 | **B. Hardware first** | <ul><li>Port `circuits.py` and the qBraid submit script.</li><li>`get_devices()` → pick Rigetti (cheapest) and lay the circuit out on a 4-qubit *square plaquette*, not `best_qubits()` (that gives a chain costing 42 CZ).</li><li>**Submit the 15-circuit job (~$11)** so it queues overnight.</li><li>Commit the job IDs.</li></ul> |
| 21:45–00:30 | **C. Core port** | <ul><li>`qflux/hamiltonian.py`, `features.py`, `synth.py`, `bench/run.py`.</li><li>`tests/` (gauge null < 1e-12, XXPlusYY mapping, Trotter convergence).</li><li>Reproduce the synthetic table.</li></ul> |
| 00:30–01:30 | **D. E1 + E2 on synthetic** | Localisation controls (Hodge / imbalance / MagLap / SHAP) and borderline-band routing → `results/` |

### Wednesday
| Time (CT) | Block | Deliverable |
|---|---|---|
| 08:00–11:00 | **E. Real data** | <ul><li>`data/hismall.py`: FX→USD, symmetric 7-day ε window, drop or disclose days 10–17, exclude Payment Format, Patterns.txt typology tags, ego-graphs n ≤ 14.</li><li>LightGBM sieve → borderline band.</li></ul> |
| 11:00–13:00 | **F. F1 + E1 on HI-Small** | Per-typology PR-AUC, alerts/TP, ablations, 5 seeds; flux map on a real Patterns.txt cycle |
| **13:00** | **GO/NO-GO gate** | <ul><li>If lift or E1 gain: headline "measured selectivity on real data".</li><li>If null: headline "a falsifiable prediction, tested", plus an injected-cycle check on real background traffic (the theorem must still hold).</li></ul> |
| 13:00–14:00 | **G. Hardware analysis** | Pull the QPU results, post-select, Wilson CIs, overlay on the fringe plot. Pre-registered pass: C4 contrast ≥ 0.5, SG4 ≤ 0.1, detuned < ½·C4. Fallback: noisy sim + "QPU pending, job ID". |
| 14:00–17:00 | **H. Figures + README** | <ul><li>Results table first; `make demo` (< 5 min, synthetic fallback with banner).</li><li>`scripts/resources.py` (qubits, 2Q depth, shots, $/alert for n = 50, 100).</li><li>C(n,k) crossover plot; limitations; roadmap.</li></ul> |
| 17:00–20:00 | **I. Deck** | 7 slides per §6, every number footnoted → `docs/QFLUX_deck.pdf` |
| 20:00–21:59 | **J. Freeze + submit** | <ul><li>Clean-clone test of `make demo`.</li><li>Invite the judges; **check repo access from an incognito / second account**.</li><li>No data or keys in the repo.</li><li>Tag `v1.0-submission`. Submit per the Discord instructions.</li></ul> |
| 21:59–23:59 | Buffer | — |

**Cut order if behind:**
1. E2
2. QPU (use the noisy-sim fallback)
3. 3 seeds instead of 5
4. Merge slides 5 and 6

**Never cut:** the classical control, the ablations, or the falsifier slide.

### Repo layout
```
qflux/        hamiltonian.py  features.py  synth.py  circuits.py
data/         hismall.py                       (no raw data committed)
bench/        run.py  → results/summary.csv
explain/      fluxmap.py
hw/           submit_qbraid.py  analyze.py  jobs.json
viz/          figs.py
scripts/      resources.py
tests/        test_gauge.py  test_circuits.py
docs/         QFLUX_deck.pdf
Makefile      demo | full | qpu BACKEND=qbraid:<device>
README.md     results table first · method · controls · falsifiers · hardware · limitations · roadmap
```

---

## 8. Scorecard and how to raise it

| Criterion | Score | +1 point if… |
|---|---|---|
| Quantum advantage | 3.0 | The QPU fringe passes its pre-registered criteria **and** there is a resource plot (n = 50, k = 3: C(n,k), Trotter depth, shots vs tensor-network sim wall-clock) with a named crossover estimate |
| Real-world impact | 3.0 | HI-Small numbers with the data disclosures, a flux map on a *real* laundering cycle, and E1 beating the Hodge / imbalance controls |
| Realistic roadmap | 4.5 | A per-phase resource and cost row plus named data milestones (HI → LI → Large → Northern Trust sandbox) |

---

## 9. Resources

**Tools:** Python 3.11+, numpy/scipy, networkx, lightgbm, scikit-learn, qiskit 2.x (`XXPlusYYGate`, transpiler), `qbraid` SDK 0.13.x, matplotlib. Optional: qBraid Lab GPU (cuQuantum) for larger simulation.

**qBraid devices:**
- Free: QIR state-vector simulator, IonQ noisy simulator (Forte noise model).
- Cheap QPUs: Rigetti Cepheus, IQM Garnet.

**Prototype code already written:** `prototype-probes/`
| File | Contents |
|---|---|
| `probe3/gen.py` | 8-typology generator, Hamiltonian, features |
| `probe3/bench.py`, `bench2.py` | Benchmarks and learning curves |
| `probe3/figs.py` | Circuits, attribution, plots |
| `probe3/job/*.qasm` | QPU circuits |
| `probe/qcore.py` | Walk core, XXPlusYY mapping |
| `probe/p3_circ.py`, `p3b_noise.py` | Transpile and noise tests |
| `critic/holo2.py` | Electromagnetic-money test |
| `fxcheck.py` | IBM AML FX/conservation check |

**Key references:** Altman 2023 (IBM AML, arXiv 2306.16424) · Egressy 2024 (Multi-GNN) · Grossi 2022 · Herman 2023 (Nat Rev Phys) · Zhang 2021 (MagNet) · FlowScope 2020 · Jiang 2011 (HodgeRank) · Minello 2019 · Henry 2021 / Kasture 2025 (Pasqal) · Childs-Gosset-Webb 2013 · Brod & Childs 2014 · Roushan 2017 · Bowles, Ahmed & Schuld 2024 · Babbush 2021 · Lloyds–IBM 2026 · FCA QEG 2026. Full URL lists are in `agent-rounds/r1_research.md`, `r2_research.md` and `r3_research.md`.

---

## 10. Risk register

| # | Risk | Likelihood | Mitigation |
|---|---|---|---|
| 1 | **Eligibility**: lead must be a startup legal entity | ? | Confirm tonight. If you're not a startup, partner with one as lead, with you as a partner |
| 2 | Judges read "classical wins" as "no quantum case" | High | Lead with the theorem, hardware and H1. Slide 4 hook is "what would make us right". A pre-registered falsifier beats rivals' unfalsifiable "comparable accuracy" |
| 3 | QPU job fails or queues past the deadline | Med | Submit **tonight**; plaquette layout; noisy-sim fallback + committed job ID |
| 4 | HI-Small access or artifacts | Med | Download on a laptop; FX normalisation; disclosures; synthetic fallback with SYNTHETIC banners |
| 5 | "It's just MagNet / FlowScope / Hodge" | High | Say it first (novelty sentence); differentiate on the gated composition, typology prediction, hardware and H1 |
| 6 | Competitor overlap (PQK + PU repo) | High | Never pitch quantum kernels or PU learning as ours |
| 7 | Solo overrun | High | Fixed blocks, cut order, AI agent writes figures and README in parallel |
| 8 | Submission failure (repo not visible, leaked keys) | Low–Med | Incognito access check, `.env.example` only, submit 2 h early |

---

## 11. Do these next, in order

1. Confirm eligibility and register on the qBraid Discord.
2. Start the HI-Small download on your laptop.
3. Get your qBraid API key.
4. Say "build it", and the AI agent ports `prototype-probes/` into the repo layout above, beginning with the QPU job so it queues overnight.
