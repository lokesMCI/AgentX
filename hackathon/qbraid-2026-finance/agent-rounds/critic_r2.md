# CRITIQUE ROUND 2 (critic agent)

The scripts for my own measured test are `hack/critic/holo.py` and `holo2.py` (4 seeds, 700 graphs each, base rate 10%, LR, out-of-fold PR-AUC).

## 1. The "attribute holonomy" hypothesis: as stated it is unsound; a corrected version partly works

### (a) The math
Under the gauge transform ψ_i→e^{iφ_i}ψ_i, the phases change as θ_e→θ_e+φ_head−φ_tail. The only gauge-invariant content is the loop holonomy Φ_C = Σ_{e∈C} σ_e θ_e, where σ=±1 according to traversal versus edge direction. In Hodge terms, **gauge removes the gradient (exact) part of any edge 1-form, and the walk sees only its curl and harmonic part, i.e. its circulation.** Three consequences:

- **Phase = α·log(amount_out/amount_in)**, taken between consecutive edges, is a difference of an edge-level potential. Around any cycle it telescopes to 0, so **it is pure gauge and the walk cannot see it.** The same is true of **β·Δt**: timestamps are a potential, so a time-gap phase has no effect.
- **Phase = α·log(amount_e)** gives holonomy α·Σσ log a_e. That is ≈ L·log A on a directed cycle, a function of absolute scale, **not of conservation**.
- **Phase = α·(normalised flow f_e)** gives holonomy α × circulation. That is the correct "money-circulation" phase, **but the information about non-conservation (the divergence, f's gradient part) is exactly what gauge discards.** A fee-skimmed round-trip and a random-amount loop with the same mean amount have the same flux.

**So conservation cannot live in the phase; it must live in the scalar channel.** The correct construction is "electromagnetic money":
- **Vector potential (phase):** direction. Use a constant incommensurate θ; the flow-phase variant was worse, see below.
- **Scalar potential:** ε_i = γ·(out_i−in_i)/(out_i+in_i), the flow imbalance, computed time-windowed.
- **Coupling:** log-amount.

Physically, a loop whose nodes all pass money through is *resonant* (ε≈0), so its Aharonov–Bohm-type flux response is strong. Loops through sources and sinks (payroll, merchant) are *detuned*, and their flux response is suppressed. **This "conservation-gated flux" directly addresses R2's worst finding, that 100% of benign graphs are phase-sensitive.** Time belongs in the edge filter or coupling decay, never in the phase.

### (b) Measured test
In this test, 40% of benign graphs contain a **same-topology** directed cycle through the centre with random amounts. Positives are cycles that conserve amount to within 1–5% per hop.

| features | PR-AUC |
|---|---|
| Q0 topology phase only (R2's "D") | 0.20±0.02 (≈ chance: topology is useless here) |
| Q1 + log-amount coupling | 0.41±0.08 |
| **Q2 + divergence potential** | **0.52±0.04** |
| Q2, θ=0 ablation | 0.17±0.01 → **the phase × potential synergy is worth +0.35** |
| Q3 flow-phase + potential ("attribute holonomy") | 0.43±0.08 (worse than a constant phase) |
| C0 classical degree + amount stats | **0.63±0.05** |
| C1 C0 + explicit balanced-cycle search | 0.96±0.02 (≈ generator oracle) |
| C0 + Q2 | 0.62 (no lift) |

What the gating test shows (centre flux response at t=2):
- Adding the potential raises the response on positives from 0.82 to 0.87.
- On plain benign graphs it lowers the response from 0.47 to 0.36.
- **The mechanism is real, but the margin over hard negatives (0.78) is small.**

**Verdict on attribute holonomy:**
- Keep the *corrected* physics: direction as flux, imbalance as potential, amount as coupling. It is a principled, explainable encoding, and it measurably makes the phase matter.
- Drop the claim that "holonomy detects conservation"; it is mathematically false.
- **(c) The classical twin is still easy.** One walker with complex weights and a diagonal is an n×n Hermitian matrix, solved in microseconds, and explicit classical cycle search beats it. The quantum element enters only through interacting k-walkers on merged multi-bank ego-graphs, n≳40–60 with k∝n, where the k-tuple loop and conservation correlations cost C(n,k), or exceed tensor-network reach at long times.
- **Even there, Kasture 2025 makes the claim a *resource* argument (k-QW ≈ k-WL power), not an expressivity separation.** "Phases are free Rz" is an engineering convenience, not an advantage.

## 2. Scores and final concept

Scores are out of 5.

| Criterion | R1 Q-FLUX | R2 as pitched | R3 recommended |
|---|---|---|---|
| Quantum-advantage plausibility | 3 | 2 (overclaims "beyond k-WL", "native neutral-atom flux", "detects cycles") | **3.5** (theorem + hardware fringe + resource hypothesis + falsifier) |
| Real-world impact | 3 | 3 | **3.5** (ISO 20022 potential, flux map for SAR, honest alerts/TP framing) |
| Realistic roadmap | 4 | 4 | **4.5** (gates now tied to measured nulls) |

**Name:** keep **Q-FLUX AML**, tagline *"Money that comes back leaves a phase."* It still holds: the flux carries the loop, and the potential gates it.

**The one-sentence claim** (it must survive both a technical judge and Northern Trust):
> "Q-FLUX turns each borderline wire's payment neighbourhood into a gauge-field Hamiltonian (direction as magnetic flux, flow imbalance as electric potential), so its quantum interference responds *only* to closed, pass-through money loops. We prove and measure that selectivity in simulation and on a real QPU, benchmark it openly against its classical twin, which today matches or beats it, and pre-register the scale and falsifier at which an interacting-walker hardware version must win or be dropped."

## 3. Framing "quantum advantage" on the slides

**What we claim now (all of it measured):**
1. An **exact typology selectivity theorem**: cycles Δp 0.68–0.97 versus ≤1e-14 for all gradable typologies. It holds under Trotterisation and survives noise via excitation-number post-selection.
2. **Conservation gating:** with the amount potential, the phase lifts PR-AUC 0.17→0.52 on same-topology hard negatives.
3. **No advantage today.** Classical amount and degree statistics (0.63) and explicit cycle search (0.96) win on synthetic data. The 1-walker *is* MagNet / Minello 2019.

**Hypothesis (roadmap), labelled "advantage hypothesis H1":**
- Interacting k-walkers (k≥2, with a ZZ interaction) on the same Hamiltonian, over consortium ego-graphs at n=40–100, capture k-tuple correlations of flux and imbalance. Their classical cost grows as C(n,k) per alert.
- Evidence so far: 2-walker > 1-walker only on hard symmetric pairs (Shrikhande vs rook); 0 gain on sparse n≤8.
- Say "≈k-WL power (Kasture 2025); the argument is cost per alert, not impossibility."

**Pre-registered falsifiers (on the slide):**
- **F1:** on HI-Small, the Q-FLUX k=1 features add no PR-AUC or alerts/TP lift over LightGBM + amount and graph features, across 5 seeds. **Kill the encoding.**
- **F2:** at n≤20 (still simulable), k=2/3 add nothing over k=1 plus a 2-WL/3-WL feature baseline. **Do not buy hardware time.**
- **F3:** at n=30–50, the hardware kernel loses to the best Krylov/tensor-network simulation at equal wall-clock and accuracy. **No advantage, stop.**

Never write "exponential", "classical can't detect cycles" (Multi-GNN reaches F1 68 on HI-Small), "beyond k-WL", or "native on neutral atoms".

## 4. Cut, de-emphasise, keep

**Cut from the build:**
- The BEC drift detector. Keep one honest line instead: "new-beneficiary edge = potential term; drift lane is roadmap; classical control GraphSIF".
- The 2-walker *classification* results as a headline. Keep them in the README table only.
- Flow-phase or holonomy-of-amount variants.
- QAOA, QCBM, GBS.
- Neutral-atom analog as a near-term platform. It moves to a "long-term, flux not native" footnote.
- BQP-completeness as anything more than a single cited clause.

**De-emphasise:** the S4 "ladder" rung 3 wording, which must be corrected per Kasture; the analyst-hours waterfall (illustrative only); and the 36-month gate claims that the hardware kernel beats classical.

**Keep (the spine):**
- The flux theorem table.
- The C4 vs SG4 hardware fringe, plus one *detuned* point showing the fringe suppressed by the potential (the conservation gate on hardware).
- The flux evidence map.
- The "electromagnetic money" Hamiltonian, including the ISO 20022 mapping. Imbalance and new-beneficiary flags go into ε; amount goes into J.
- The honest benchmark table with C0/C1 shown winning.
- The SRG inset as the only multi-walker evidence.
- The roadmap with F1–F3 gates.

## 5. Round 3 tasks (final)

1. **IMPL, real data (3h timebox):**
   - Port `critic/holo.py`'s Hamiltonian: log-amount J, time-windowed imbalance ε (γ=2), θ∈{0, 0.4, 1.1}, symmetric features.
   - Run it on HI-Small borderline ego-graphs (n≤14, time-respecting window).
   - Report per typology, against LightGBM + C0/C1, with the θ=0 and ε=0 ablations, over 5 seeds. Include alerts/TP at 90% recall.
   - If HI-Small doesn't load in 45 min, report the holo.py synthetic table (extend it to all 7 typologies with amounts) and say so.
   - Ship `results/summary.csv`, the flux-map PNG and the fringe PNG.
2. **IMPL, hardware (≤$15):**
   - One qBraid job (Rigetti, or IQM if available): C4 and SG4 at θ∈{0, π/4} plus C4 at θ=π/4 with ε=(+1,0,−1,0)-type detuning on one node.
   - Use symmetric Trotter r=2 and post-select excitation number = 1.
   - Plot it against ideal and noisy-Aer simulation. Commit the job IDs.
3. **RESEARCH (45 min):**
   - (i) Cite Hodge/HodgeRank (Jiang, Lim, Yao & Ye 2011) for "gauge = Hodge projection". Check for prior AML/finance use of Hodge decomposition or circulation, which would be classical prior art to cite.
   - (ii) Inspect IBM AML Patterns.txt and HI-Small cycle attempts: do the amounts along laundering cycles actually conserve? This decides whether ε carries signal on real data.
   - (iii) Give pitch the corrected Kasture/Brod–Childs sentences.
4. **PITCH:**
   - Rewrite S3 as "electromagnetic money" (flux = direction, potential = imbalance, gauge kills gradient), S4 as claim-now / H1 / F1–F3, and S5 with the measured table where classical wins, plus the gated hardware fringe.
   - Put the one-sentence claim on the title slide.
   - Apply the cut list. Every number must trace to `results/` or this file.
