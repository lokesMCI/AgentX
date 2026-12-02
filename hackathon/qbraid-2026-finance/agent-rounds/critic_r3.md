# CRITIC R3 (FINAL) — Q-FLUX AML

## 1. Verdict: KEEP Q-FLUX. Do not pivot.

**Why not pivot.**
- With about 28 hours left, any pivot restarts at zero.
- The obvious pivot (GBDT → quantum kernel → PU) is the competitor's public repo.
- The judges ask for a *plausible approach to demonstrate* advantage, not advantage achieved.

**What we have that a classical-wins result cannot erase:**
- A theorem with a measured null: C4 contrast 0.90 vs SG4 7e-16.
- Ablations that land exactly where the theory predicts: phase adds +0.24 on CYCLE and +0.21 on RANDOM, and about 0 on gauge-trivial typologies.
- A conservation gate: the potential cuts the C4 contrast from 0.90 to 0.08.
- An explanation channel: the flux map scores 0.69 vs 0.30 and wins in 74% of graphs.
- A hardware-ready job.

**Winning framing (adopt it verbatim):** *physics-constrained, typology-selective, explainable evidence channel, hardware-demonstrated, with a falsifiable scale hypothesis.*

The walk's value today is **selectivity you can prove**, which is model-risk "conceptual soundness", and **evidence you can show an analyst**. It is not PR-AUC. Say this before a judge does.

**Weak spot:** "74% win" has no classical control yet. A technical judge will ask "vs what?" Two experiments are worth the time; nothing else is.

- **E1 — Evidence-localisation control (≈1.5 h, highest value).**
  - On the existing 288 synthetic graphs, and on HI-Small Patterns.txt cycle and stack ego-graphs if they load, rank nodes by:
    - (a) the Q-FLUX flux response;
    - (b) |ε| imbalance only;
    - (c) classical Hodge loop-flow (curl) per node;
    - (d) MagLap phase-eigenvector magnitude;
    - (e) TreeSHAP of C, mapped to nodes.
  - Metrics: hit@k (k = loop length) and AUROC of laundering-loop nodes vs benign-loop nodes. Pre-register both.
  - If (a) beats (b) and (c), the *gating composition* has measured value. That is a claim no PQK/PU entry can make.
  - If (c) ties (a), say so: "the classical twin explains equally well; the quantum object is H1."
- **E2 — Borderline-band routing (≈1 h).** This is the architecture's own setting, and right now it is untested.
  - Take the out-of-fold C score and define the band as the alerts between the 99%-recall and 80%-recall thresholds. Train C vs C+Q inside the band only.
  - Report alerts/TP at 90% band recall and recall@top-k (k = 10% of band), over 5 seeds.
  - Expect a null, and report it either way.

Drop everything else: low-label variants, k=2 classification, and drift.

## 2. Final claim set

**One sentence (title slide):**
> "Q-FLUX AML turns each borderline wire's payment neighbourhood into a gauge-field Hamiltonian (direction as magnetic flux, flow imbalance as electric potential), so its quantum interference responds selectively to closed, pass-through money loops. We prove that selectivity, show it on a QPU, benchmark openly against a classical twin that matches it today, and pre-register the interacting-walker scale at which quantum must win or be dropped."

If the QPU job has not returned, replace "show it on a QPU" with "show it in noisy simulation (QPU job ID in repo)".

**Claims now (all measured):**
1. **Typology-selectivity theorem.**
   - Gauge removes the gradient part of the edge field, so only directed loops carry flux.
   - Exact contrast is C4 0.90 vs SG4 7e-16. Post-selected noisy simulation gives 0.884 vs flat.
   - Ablation: phase adds +0.24 PR-AUC on CYCLE, +0.21 on RANDOM, and ≈0 on fan, scatter-gather and bipartite. The direction of every effect was predicted beforehand.
2. **Conservation gate and explainable evidence.**
   - The imbalance potential detunes source/sink loops: contrast drops from 0.90 to 0.08.
   - The flux map localises laundering-loop nodes at 0.69 vs 0.30, winning in 74% of graphs, vs [E1 controls]. The failure mode (a payroll-hub detune) is shown.
3. **No lift today.**
   - PR-AUC: classical 0.751 vs walk 0.564 vs stacked 0.743 (synthetic, 5 seeds).
   - No low-label advantage.
   - The 1-walker is MagNet plus a diagonal and is classically trivial. HI-Small result: [F1].

**H1 (advantage hypothesis).**
- Interacting k-walkers (k≥2, XY+ZZ) on the same Hamiltonian, over merged cross-bank ego-graphs at n=40–100, capture k-tuple flux/imbalance correlations. Their classical cost grows roughly as C(n,k) per alert.
- The advantage, if any, is cost per alert at equal accuracy (≈k-WL power; Kasture 2025). It is not expressivity.

**Falsifiers:**
- **F1:** on HI-Small, over 5 seeds, k=1 features add no PR-AUC or alerts/TP lift over LightGBM + graph features, **and** E1 shows no localisation gain over Hodge/ε controls. → Kill the encoding.
- **F2:** at n≤20, k=2/3 add nothing over k=1 plus 2-WL/3-WL features. → Buy no hardware time.
- **F3:** at n=30–50, the hardware kernel loses to the best Krylov/tensor-network simulation at equal wall-clock and accuracy. → Stop.

**Banned phrases:**
- "exponential"
- "quantum advantage demonstrated/achieved"
- "outperforms"
- "classical can't detect cycles"
- "beyond k-WL"
- "native on neutral atoms"
- "holonomy detects conservation"
- "few-shot/low-label advantage"
- "first quantum AML" (Lloyds/IBM came first)
- "reduces false positives by X%" (we have not measured this)
- "BQP-hard AML"
- "chiral multi-walker" to describe the prototype (it is k=1)
- "BEC drift detector"

## 3. Final scorecard

| Criterion | Score | Rationale | +1 point if… |
|---|---|---|---|
| Quantum-advantage plausibility | **3.0** | The mechanism has a theorem, a hardware path and a resource-scaling story, and it is falsifiable. There is no measured lift, and k≥2 evidence is only an SRG inset. | The QPU fringe passes its pre-registered criteria (C4 ≥0.5, SG4 ≤0.1, C4det < ½·C4) **and** one plot puts C(n,k) and the Trotter depth/shot count for n=50, k=3 next to the TN-simulation wall-clock, giving a named crossover estimate. |
| Real-world impact | **3.0** | Human-in-the-loop evidence fits Northern Trust's stated risk posture. The results are synthetic only, alerts/TP has not moved, and explainability is uncontrolled. | HI-Small numbers (with the FX-to-USD, tail-truncation and Payment-Format-exclusion disclosures), a flux map on a *real* Patterns.txt cycle, and E1 beating the Hodge/ε controls. |
| Realistic roadmap | **4.5** | Gates are tied to measured nulls, kill switches are cheap, and the asks are concrete: 2027 NQAC Grand Challenge (Illinois + qBraid + Northern Trust, $125k postdoc) and FCA QEG registration by 31 Dec. | A one-row resource and cost table per phase (qubits, 2Q depth, shots, $/alert, simulation-hours) plus named data milestones (HI→LI→Large→sandbox). |

## 4. Cut / keep

**Cut:**
- The BEC drift lane (keep one line: "new-beneficiary flag → ε; roadmap").
- S5 panel (c).
- k=2/WL classification from the main table; move them to the README.
- The low-label claim.
- The "measured" alerts/TP waterfall (keep it, labelled illustrative).
- Neutral-atom near-term hardware (footnote only).
- The Payment Format feature (it is leakage).
- QAOA, QCBM and GBS.
- The IQM full grid.

**Fix in r2_pitch:**
- **S2:** k=1 walk, not "multi-walker". ε is imbalance, not payment format.
- **S4 rung 3:** use the Kasture sentence verbatim.
- **S3:** state the novelty sentence: "loop flow, imbalance and magnetic phase are each classical; the gated composition and the quantum-walk test are ours".
- **Timeline:** rebase to tonight plus Wednesday, with a hard submit at 21:59 Wed.

**Keep (spine):**
- Hamiltonian slide with the ISO 20022 mapping (amount→J, direction→θ, imbalance/new-beneficiary→ε).
- Theorem table.
- Fringe with three curves (sim + QPU).
- Flux map with its failure panel.
- Honest benchmark table with ablations.
- E1 and E2 result lines.
- H1 and F1–F3.
- Roadmap with its asks.

**Schedule:**

| When | Work |
|---|---|
| Tonight (Tue) | Submit the Rigetti full grid (≈$11); port the modules and tests; run E1 and E2 on synthetic. |
| Wed 08:00–13:00 | HI-Small (laptop download) → F1, E1 on real cycles. |
| 13:00 | Gate. |
| 13:00–17:00 | Figures and README. |
| 17:00–20:00 | Deck. |
| 20:00–21:59 | Freeze and submit, then check repo access from incognito. |

## 5. Top 5 risks

| # | Risk | Mitigation |
|---|---|---|
| 1 | Judges read "classical wins" as "no quantum case" | Lead with the theorem, hardware and H1. Make S4's hook "what would make us right": a scale and a falsifier. Contrast with competitors' unfalsifiable "comparable accuracy". |
| 2 | QPU job fails or queues past the deadline | Submit tonight on a square-plaquette layout (not `best_qubits`), r=3 for C4det. Fallback: post-selected noisy simulation plus the committed job ID, labelled "pending". |
| 3 | HI-Small artifacts or no access | Normalise FX to USD; use a symmetric ε window of ≥7 days; truncate the tail after day 10; exclude Payment Format; disclose the 38% of illicit rows outside any pattern. Fallback: put a SYNTHETIC banner on every figure. |
| 4 | "It's just MagNet / FlowScope / Hodge" | Say it first, using the novelty statement and citations. The differentiators are the gating composition, the typology prediction, hardware and H1. |
| 5 | Overrun by 1 person, or a submission failure | Freeze the cut list; agent writes the figures and README in parallel; no keys or data in the repo; confirm the startup-entity eligibility tonight. |

## 6. Sign-off: **CONVERGED**

The concept, claims, falsifiers and cut list are stable across three rounds, and every number traces to `probe3/` or critic files. What remains open is execution (QPU, HI-Small, E1/E2), and each item has a pre-specified fallback and wording. No further critique rounds; build.
