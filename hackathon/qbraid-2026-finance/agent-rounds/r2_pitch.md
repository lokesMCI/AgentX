# R2: Submission and pitch strategy (Q-FLUX)

Rules for the whole deck:
- Cite every number in a footer. Never say "exponential"; say **"advantage hypothesis"**.
- Show the classical baseline in the same chart as the quantum result.
- [X] means the value comes from `results/`.

## 1. Deck (7 slides)

### S1. Rare, huge, and hidden in the shape (serves Impact)
**Hook:** "About 1 in 800 transfers is laundering, and over 90% of alerts are false."

**On-slide text:**
- BEC losses were $3.0B in 2025 (FBI IC3), the first year with an "AI-assisted BEC" category.
- FedNow/RTP limits are now **$10M**, so a high-value wire can't wait for a human.
- US+Canada spend **$61B a year** on financial-crime compliance, mostly labour.
- Laundering lives in **relationships** (cycles, fan-out, layering), not in rows, and most of it is never labelled.

**Visual:**
- Three stat tiles: $3.0B / $10M / >90% false alerts.
- Below them, a 10-node directed graph drawn grey (`spring_layout(seed=1)`).
- One 4-edge directed cycle in an accent colour, with arrowheads, captioned "invisible row by row".

**Notes:** "Northern Trust moves high-value wires for treasury and private clients. The brief names two threats: redirected wires (BEC or account takeover) and layering across banks. Both are rare, costly, graph-shaped, and poorly labelled. Faster instant payments shrink the review window. We optimise one thing: fewer false alerts at fixed recall, with reasons attached."

### S2. Classical does the heavy lifting; quantum gives the second opinion (serves Approach and Impact)
**Hook:** "Every payment is scored in milliseconds. Only the borderline ~2% get the quantum walk."

**On-slide text:**
1. **Sieve:** LightGBM with causal graph features scores 100% of payments at ≥95% recall, in under 100 ms.
2. **Second opinion:** on a borderline alert's directed ego-graph, run a chiral multi-walker quantum walk. Amount sets the coupling and direction sets the phase. The resulting kernel features are stacked with the sieve score.
3. **Flux evidence map:** per-account loop attribution, which feeds the SAR narrative.
4. **Drift lane (BEC/ATO):** the same walk compares an account to its own history. It needs no labels.

**Visual:**
- Block diagram: "Payments (ISO 20022 pacs.008)" → "GBDT sieve <100 ms" → diamond "borderline?" → "Q-FLUX walk (1 qubit/account)" → "Stacked score + flux map" → "Analyst queue".
- A second lane: "History ego-graph → fidelity drift → BEC flag".
- Only the quantum box is accent-coloured.

**Notes:** "Quantum never sits in the payment's critical path. The sieve keeps recall. The walk re-ranks only the alerts the sieve can't decide, which is where analyst hours go. ISO 20022 fields map onto the Hamiltonian: payment format is the on-site potential, amount is the coupling, net direction is the phase. One module covers both threats."

### S3. Money that comes back leaves a phase (serves Advantage and Impact; hero slide)
**Hook:** "Under gauge invariance, only closed directed loops carry flux. So does laundering."

**On-slide text:**
- Edge direction becomes a hopping phase θ. Phases on tree edges gauge away; only **loop flux** changes the dynamics.
- A directed cycle A→B→C→A has flux 3θ ≠ 0, so the walk feels it.
- A scatter-gather loop has flux θ+θ−θ−θ = 0, so the walk is blind to it. **We predicted this before looking at the data.**
- Δpᵢ = pᵢ(θ) − pᵢ(0) lights up exactly the accounts on round-trip loops, which an analyst can read as evidence.

**Visual:** two panels sharing one colorbar, "flux evidence Δp".
- Left: the ego-graph of a real cycle-typology alert. Nodes are coloured by Δpᵢ on a diverging colormap centred at 0, and the true laundering edges are outlined.
- Right: a scatter-gather toy graph with all nodes ≈ 0.

**Notes:** "Direction is encoded as a magnetic-style phase. Physics guarantees that only closed directed loops change the walk, which is the round-tripping signature of layering. That yields a testable prediction: the phase helps cycles and stacks, not scatter-gather. The same quantity becomes a per-account explanation that validators and SAR writers can use."

### S4. Why quantum, and how we'd prove ourselves wrong (serves Quantum advantage)
**Hook:** "We built the classical twin first. It is our strongest control, not our claim."

**Advantage ladder:**
1. **Classical twin:** the one-walker chiral walk *is* the magnetic-Laplacian kernel (MagNet 2021). It takes microseconds, and we say so.
2. **Typology prediction:** gauge invariance predicts a lift on cycles and stacks and none on scatter-gather. We test this per typology.
3. **Quantum object:** k interacting walkers, one qubit per account, built with `XXPlusYYGate(θ, β=phase)`.
   - This separates graphs that one walker and k-WL cannot (Gamble 2010; Kasture 2025).
   - It is BQP-complete in general (Childs, Gosset & Webb 2013).
4. **Simulability boundary:** at fixed k the walk is poly(nᵏ), so it is classically simulable. It becomes hard only when k ~ n/2 and n ≳ 50. Cross-bank mule and hub neighbourhoods have 50–200 nodes, which puts them in hardware territory.
5. **Falsifier:** H1 is false if, over 5 seeds, k=2 gives no per-typology PR-AUC lift over **both** the magnetic-Laplacian and WL kernels, or if the geometric difference g ≈ 1.

**Visual:**
- A vertical five-rung ladder.
- Beside rung 4, a log plot of Hilbert dimension C(n,k) against n = 10–200, with lines for k=1, k=2 and k=n/2.
- A dashed "laptop limit ~2³⁰" line, with the region above it shaded "QPU regime".

**Notes:** "We state the obvious objection first: one walker is classical. The quantum claim is narrower and falsifiable. Interacting walkers carry provably more graph information, and they become classically hard exactly at the size of cross-bank mule-hub neighbourhoods. If the per-typology lift over both classical kernels doesn't appear, the hypothesis is dead, and this slide says so."

### S5. Measured, not promised (serves Advantage and Impact)
**Hook:** "Phase on lifts cycle PR-AUC by [X] pts; scatter-gather is unchanged, as predicted." If the result is null, use instead: "We tested a physics prediction. Here's what survived."

**On-slide text:**
- IBM AML HI-Small, temporal split, 5 seeds. Metrics: PR-AUC and alerts per true positive at 95% recall.
- Models compared: LightGBM, magnetic Laplacian, WL, and Q-FLUX k=1/k=2 with phase on/off.
- BEC drift, on synthetic injections (labelled as such): AUROC [X] with zero labels.
- Hardware (via qBraid; job ID in the repo): the cycle fringe oscillates while scatter-gather stays flat.

**Visual:** three panels.
- **(a)** Grouped bars of ΔPR-AUC vs LightGBM, for 8 typologies × 4 models, with 95% CI whiskers.
- **(b)** QPU return probability vs θ∈[0,2π]. Ideal simulation is a line and the QPU is markers with shot error bars. The cycle oscillates; scatter-gather is flat.
- **(c)** A weekly fidelity line with a red drop at the injected redirect.

**Notes:** "Every quantum number sits next to its classical twin. Panel A is the falsification test. Panel B is real hardware feeling the laundering loop, with interference where gauge theory says it should be. Panel C is the label-free BEC signal. Nulls are shown. A refuted prediction beats 'comparable accuracy'."

### S6. Fewer false wires, reasons attached, governance-ready (serves Real-world impact)
**Hook:** "Same recall, fewer alerts, and every alert explains itself."

**On-slide text:**
- **Analyst hours** (illustrative): 10,000 wire alerts × 95% false × 30 min = **4,750 h a year**. Each 10% cut in alerts per TP frees **~475 h**.
- **Wires and treasury/cash management:** flag a redirected beneficiary *before* release. The drift lane covers RM and client impersonation.
- **FedNow/RTP:** the sieve and the classical twin run inline in under 100 ms. The quantum walk runs only in the hold-for-review band, batched in seconds.
- **SR 26-2 / OCC 2026-13:**
  - The physics theorem supplies conceptual soundness.
  - The pre-registered falsifier supplies outcomes analysis.
  - Drift fidelity supports ongoing monitoring.
  - The classical twin is the fallback.

**Visual:**
- Left: a waterfall from 4,750 h → −[X]% alerts/TP (measured) → remaining hours.
- Right: a 2×2 icon grid (Wires / Instant payments / MRM / Privacy), one line each.

**Notes:** "Impact is in Northern Trust's terms: hours saved come from alerts per true positive at fixed recall. Quantum never blocks a wire. Validators get conceptual soundness and outcomes analysis on day one, and ego-graphs are minimum-disclosure data. The volumes here are illustrative; the sandbox phase measures the real ones."

### S7. Develop → Validate → Scale, with kill switches (serves Realistic roadmap)
**Hook:** "Three phases, three go/no-go gates, one NQAC Grand Challenge."

**Phases:**
- **0–6 months, simulation:** full IBM AML (HI/LI, Small to Large) plus a Northern Trust sandbox with de-identified wires. Use GPU tensor networks for k ≤ 4 and n ≤ 30.
  - *Gate:* the per-typology lift over MagLap and WL holds on ≥2 datasets, p<0.05.
- **6–18 months, hardware:** IBM System Two (Nighthawk, Chicago), IQM, and a neutral-atom analog XY machine, at n = 50–100 and half-filling.
  - *Gate:* the hardware kernel beats the best classical simulation at equal wall-clock.
- **18–36 months, production shadow mode:** run on Northern Trust wire alerts with an SR 26-2 validation pack.
  - *Gate:* ≥10% fewer alerts per TP at fixed recall over 6 months.
- **Ask:** an NQAC Grand Challenge: our startup, a UChicago/UIUC PI, and Northern Trust as end user, with de-identified wire graphs and System Two time.

**Visual:**
- A Gantt chart (months 0–36) with three bars, each ending in a go/no-go diamond with its metric underneath.
- Partner text badges: qBraid · NQAC/IBM · IQM · neutral-atom · Northern Trust.
- Grey footnote: "FT era: Grover/walk cycle search; QUBO layering (Babbush 2021 caveats)."

**Notes:** "Each phase can kill the project cheaply. Phase one scales the simulation on real data and a Northern Trust sandbox. Phase two uses Chicago hardware and analog neutral-atom machines, where phased XY hopping is native. Phase three is shadow mode, never a replacement. Our ask is an NQAC Grand Challenge with Northern Trust as the end user."

## 2. Elevator pitch and name
**Pitch (76 words):** "Laundering hides in loops: money that leaves and comes back. Q-FLUX keeps Northern Trust's classical monitor in charge and adds a second opinion on borderline wires. It runs a chiral quantum walk on each alert's transaction graph, which by gauge invariance is sensitive only to closed directed loops. Analysts get a flux map showing *which* accounts round-trip. The same walk flags redirected wires without labels. We benchmark against its classical twin and publish the test that would prove us wrong."

**Name:** **keep Q-FLUX.** It is short and names the mechanism.
- Risk: "QFlux" is also an academic quantum-dynamics package, so title it "Q-FLUX AML".
- Tagline: *"Money that comes back leaves a phase."*
- Alternatives:
  - **LoopLens**: "See the loops your rules miss" (friendlier to industry).
  - **Chiral Sentinel**: "A quantum walk that only feels round-trips".

## 3. README structure
1. Title, tagline, 3-sentence pitch, and the architecture PNG.
2. **Results first** (rendered from `results/summary.csv`):

| Model | PR-AUC ±CI | Alerts/TP @95%R | ΔAP cycle / stack / scatter-gather | s/alert |
|---|---|---|---|---|
| LightGBM sieve | | | – | |
| + WL kernel | | | | |
| + MagLap (classical twin) | | | | |
| + Q-FLUX k=1 off/on | | | | |
| + Q-FLUX k=2 off/on | | | | |
| BEC drift (synthetic) | AUROC | | | |
| QPU fringe (device, job, shots) | visibility | | | |

   Below the table, one line: **H1 confirmed or refuted.**
3. **Demo:** `make demo`, which runs `python -m qflux.demo --quick`.
   - Takes under 5 minutes.
   - Uses `data/HI-Small_Trans.csv`, or falls back to the synthetic generator and prints a "SYNTHETIC" banner.
   - Also available: `make full` (all seeds) and `make qpu BACKEND=qbraid:<device>`.
4. **Data:** the Kaggle command, licence, temporal split and Patterns.txt tagging.
5. **Method:** H = Σ J_ij(e^{iβ_ij}σ⁺ᵢσ⁻ⱼ + h.c.) + Σ hᵢnᵢ, with the field mapping, the gauge note, k-sector simulation and stacking.
6. **Controls and the pre-registered falsifier**, verbatim from S4.
7. **Hardware:** the circuit, device, shots, cost, job IDs and raw counts.
8. **Resources:** `scripts/resources.py --n 50 100` prints qubits, 2Q depth, SWAPs and shots.
9. **Limitations:**
   - The data is synthetic and n is small.
   - The 1-walker model is classical.
   - The BEC data is synthetic.
   - No advantage is claimed.
10. **Roadmap**, plus `docs/QFLUX_deck.pdf`.
11. **Layout:** `tests/`, team and contact. Keys go only in `.env.example`.

## 4. Execution timeline (1 person + AI agent)
The **hard submit is 21:59 CT**, leaving a 2-hour buffer before 23:59. "By" is the latest finish time in CT.

| Block | Hours | By | Work → deliverable |
|---|---|---|---|
| A. Admin & data | 0.75 | 08:00 | <ul><li>Confirm eligibility with the organizers.</li><li>Opt in to qBraid credits.</li><li>**Download HI-Small on your laptop or qBraid Lab** and upload it.</li><li>Create the private repo.</li></ul> |
| B. Sieve | 3.0 | 11:00 | <ul><li>Loader, temporal split, graph features and LightGBM.</li><li>Threshold at ≥95% recall.</li><li>Typology-tagged borderline set.</li><li>Ego-graphs with n ≤ 14.</li></ul> |
| C. Walk kernels | 3.5 | 14:30 | <ul><li>Numpy chiral XY for k=1 and k=2, phase on/off.</li><li>MagLap and WL controls, SVC and stacking.</li><li>5 seeds, per-typology results, geometric difference g.</li></ul>**GO/NO-GO** |
| D. Hardware | 1.5 | 16:00 | <ul><li>**Submit the QPU job first** (`estimate_cost` <$30).</li><li>Run qir-sv and the IonQ noisy simulation while it queues.</li></ul>→ fringe PNG and job ID |
| E. Flux map + drift | 1.5 | 17:30 | <ul><li>Δp hero figure.</li><li>Synthetic redirect injections → drift curve.</li></ul> |
| F. Figures + README | 1.5 | 19:00 | <ul><li>Verify `make demo` from a clean clone.</li><li>Resource script and results table.</li></ul> |
| G. Deck | 1.5 | 20:30 | 7 slides → PDF in `docs/` |
| H. Freeze & submit | 1.5 | **21:59** | <ul><li>Invite the judges and check access from incognito.</li><li>Fill in the form.</li><li>Tag `v1.0-submission`.</li></ul> |

**Cut order if behind:**
1. Make the drift lane synthetic-only.
2. Drop WL.
3. Use 3 seeds.
4. Replace the QPU job with the IonQ noisy simulation.
5. Merge S5 and S6.

Never cut the MagLap control or the falsifier.

**Fallback track (decide at the 14:30 gate):**
- **If there is no typology lift:**
  - Change the headline to "a falsifiable prediction, tested".
  - Add a controlled check: inject pure cycles vs scatter-gather into the HI-Small background. The theorem must hold there, which demonstrates the mechanism.
  - Report the real-data null honestly: at n ≤ 14 the classical twin already captures the flux, which is consistent with the simulability boundary.
  - Keep the fringe and the flux map, and move the claim to Phase 1 scale.
- **If there is no data by 09:00:** use the synthetic generator and label it SYNTHETIC on every figure.

## 5. Risk register
| # | Risk | Likelihood | Mitigation |
|---|---|---|---|
| 1 | **Eligibility:** the lead must be a startup legal entity | Med | <ul><li>Confirm in Block A.</li><li>Submit under your entity, or partner with a startup as lead with yourself as academic partner.</li><li>Name the entity on S1.</li></ul> |
| 2 | **Data access:** the container can't reach Kaggle | High | <ul><li>Download on your laptop or qBraid Lab (HI-Small, ~0.5 GB).</li><li>Commit a sampling script, not the data.</li><li>Synthetic fallback with banners.</li></ul> |
| 3 | **QPU queue, credits or auth** | Med-High | <ul><li>Submit at the start of D: ≤4 qubits, 2k shots, a 10-point θ sweep.</li><li>Fall back to the IonQ noisy simulation and mark "QPU pending" with the job ID.</li></ul> |
| 4 | **Kernel concentration** | Med | <ul><li>Use projected occupation features rather than fidelity.</li><li>Tune t and bandwidth.</li><li>Report the spectrum, KTA and g.</li><li>Keep n ≤ 14 and k ≤ 2.</li></ul> |
| 5 | **Competitor overlap** (the Q-Sieve PQK+PU repo; Lloyds/IBM) | High | <ul><li>Don't pitch PQK or PU learning.</li><li>Differentiate on phase-as-direction, the typology prediction, the flux map and the BEC lane.</li><li>Cite Lloyds (optimisation) as complementary.</li></ul> |
| 6 | **"It's just MagNet"**, or a null result | High | <ul><li>Say it first (rung 1), and make k=2 vs MagLap the claim.</li><li>Pre-register the falsifier.</li><li>Use the fallback track.</li></ul> |
| 7 | **Scope creep or overrun** | High | <ul><li>Build one quantum module.</li><li>Fixed blocks and cut order.</li><li>The agent writes plots and the README in parallel.</li></ul> |
| 8 | **Submission failure** (repo not visible, leaked keys) | Low-Med | <ul><li>Check access from incognito.</li><li>No raw data and no keys in the repo.</li><li>Submit at 21:59 with a 2 h buffer.</li></ul> |
