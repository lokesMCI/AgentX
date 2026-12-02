# CRITIQUE ROUND 1 (critic agent)

## 0. Verified facts from 5 web checks
- **The single-walker chiral quantum walk (CTQW) is the same mathematics as the magnetic Laplacian.**
  - The walk uses H = A_s ⊙ exp(iΘ), where each edge's phase encodes its direction. That is the Hermitian adjacency in MagNet (Zhang et al., NeurIPS 2021), and networkx 3.7 ships it as `magnetic_laplacian_matrix`.
  - MagNet's own description: the charge q "attunes spectral information to variation among directed cycles".
  - So **the 1-walker kernel is a published classical method computed as e^{-iHt}.** If a judge spots this before we say it, we lose.
- **No empirical paper applies quantum walks (chiral or otherwise) to AML or fraud.** Weinberg & Faccia 2026 only proposes it. The nearest neighbours are *scission* (a QAOA ring QUBO with "no advantage"), CIM modularity, and a quantum-inspired "sparse-ring" paper (2026). The novelty claim holds.
- **Interacting multi-particle walks are strictly stronger than single walks:**
  - Gamble 2010: 2 hard-core bosons distinguish strongly regular graphs that 1-particle walks and non-interacting walks cannot.
  - Kasture et al. (Pasqal) 2025: a k-particle walk distinguishes graphs that the k-WL test cannot.
  - Childs, Gosset & Webb 2013: interacting multi-particle walks are BQP-complete.
  - Smith 2010: no fixed k distinguishes all graphs. Cite this too, for honesty.

## 1. Scope check
**On target:**
- A hybrid where the classical monitor does most of the work.
- The quantum module targets graph motifs.
- Extreme imbalance and the IBM AML data.

**Drift and over-engineering.** r1_research recommends #1+#2+#3, with #4/#5 as roadmap. For one person in about 15 hours that is **3 quantum modules, which is two too many.** Specific problems:
- **QAOA layering extractor (#3):** the time-respecting, flow-conserving QUBO is fiddly to write. Brute force wins at 20 nodes or fewer, and *scission* already published the "no advantage" version. **Cut it from the build.** Mention it once on the roadmap slide.
- **QCBM/QGAN (#6):** the evidence for it is negative (in Q-SYNTH the classical GAN wins downstream). **Cut.**
- **PU learning and the PQK cascade (#2):** the competitor already does this. **Don't pitch it.** Keep only a cheap label-hiding curve (hide 50% and 80% of positives) to cover "incomplete labels".
- **GBS sampler (#4):** a separate photonic stack, and Oh 2024 dequantises it. **Fold its point into #1** by running the same chiral walk with k≥2 excitations: same code, a stronger argument.
- **Fault-tolerant Grover cycle detection (#5):** slide only. Babbush 2021 says quadratic speedups don't survive error-correction overhead, so present it as a long-term option.
- **Brief compliance:** the slides must explicitly cover (a) approach, (b) why quantum, (c) roadmap. **BEC / account takeover is half of the brief, and it is absent from every R1 doc.** Fix this (see variant B).

## 2. Scoring the 6 directions (each 1–5)
| # | Direction | Judge appeal | Honest advantage story | Differentiation | Buildable in time |
|---|---|---|---|---|---|
| 1 | Chiral QW ego-graph kernel, second opinion | 5 | 2 as 1-walker (= MagNet) → **4 if reframed as k-excitation interacting walk** | 5 | 4 |
| 2 | PQK cascade + few-label | 2 | 2 | 1 (competitor) | 5 |
| 3 | QAOA layering-chain extractor | 4 (matches brief entry point; Lloyds precedent) | 2 | 3 | 2–3 |
| 4 | Multi-walker / GBS sampler | 4 | 4 (hardness), minus Oh 2024 | 4 | 2 (GBS); **4 as k-excitation XY on qubits** |
| 5 | FT Grover / quantum-walk cycle detection | 3 | 3 (provable but polynomial) | 3 | 1–2 → slide |
| 6 | Typology QCBM generation | 2 | 1 | 3 | 2 → cut |

## 3. The hardest technical objection, and a reframing that survives it
**The objection.** "Your quantum walk is exp(−iHt) on a 12×12 Hermitian matrix: MagNet's magnetic Laplacian with a heat kernel. It is classical, published in 2021, and runs in microseconds. Even your 'quantum' simulations ran on a laptop. Where is the advantage?" The follow-ups would be: "AML ego-graphs are small, so you'll never need a QPU for 15 nodes", and "kernel concentration".

**A reframing that survives it, as an expressivity ladder with a falsifier:**
1. **Rung 0, the classical twin (we built it first):** the single-excitation chiral walk, identical to the magnetic-Laplacian kernel. Say this openly. It is our *strongest classical control*, not our quantum claim.
2. **Rung 1, the physics that fits AML.** By gauge invariance, phases on tree edges are unphysical. Only **loop flux** matters: the sum of oriented phases around a loop.
   - A directed laundering **cycle** A→B→C→A has flux kθ ≠ 0.
   - A **scatter-gather** loop (S→m₁→T←m₂←S) has flux θ+θ−θ−θ = **0**.
   - So the walk *predicts in advance* which typologies the phase helps (cycles, stacks) and which it doesn't (scatter-gather).
   - Egressy 2024 shows standard message-passing GNNs *cannot* detect directed cycles without ego-IDs and ports. The chiral walk detects them natively.
3. **Rung 2, the quantum object.** Encode one qubit per account. The phased XY hopping J(e^{iφ}σ⁺ᵢσ⁻ⱼ + h.c.) is qiskit's `XXPlusYYGate(θ, β)`, with β as the direction phase.
   - k excitations are **interacting hard-core bosons**. The gauge and flux argument still holds for any particle number.
   - These are strictly more expressive than any 1-walker or MagNet kernel (Gamble 2010; Kasture 2025: beyond k-WL), and BQP-complete in general (Childs, Gosset & Webb 2013).
4. **Honest scale statement.** At fixed small k the walk is classically simulable in poly(n^k). Classical intractability needs k to grow with n (near half-filling) and n ≳ 50.
   - Two-hop neighbourhoods of hub, mule and correspondent-bank accounts reach 50–200 nodes, especially in a cross-bank consortium graph, which is the "cross-bank" threat named in the brief.
   - That is the hardware regime, and it goes in the roadmap with a resource table.
5. **Falsifier (on the slide).** Call H1 false if, across 5 seeds, the k=2 kernel shows no significant per-typology PR-AUC lift over **both** the magnetic-Laplacian kernel and a WL kernel, *or* the geometric difference g(K_classical‖K_quantum) ≈ 1.

## 4. Sharper unique angles (each buildable)
**A. "Q-FLUX: the quantum walk that feels laundering loops" (core).**
- Chiral k-excitation walk on the directed, amount-weighted ego-graph of each borderline GBDT alert.
- Output 1: a kernel or feature second opinion.
- Output 2: a **flux evidence map** for the analyst. The per-node occupation difference Δpᵢ = pᵢ(θ) − pᵢ(0) lights up exactly the accounts that sit on directed loops. This gives explainability for SAR writing and SR 26-2, and it **replaces the QAOA extractor** for free.
- The signature result: "phase on vs off lifts CYCLE recall, while SCATTER-GATHER is unchanged, *as the theorem predicts*." It is a confirmed physics prediction on bank data, and it is memorable.

**B. "One Hamiltonian, two threats" (adds BEC / account takeover).**
- Use the same walk as a **label-free self-drift detector**: fidelity between an account's ego-graph walk state this week and its own history.
- Account takeover or BEC shows up as a sudden new beneficiary edge feeding a mule that fans out. That creates a new loop or path structure, and fidelity drops.
- No labels are needed, which answers "incomplete labels" honestly.
- Demo on synthetic BEC injections into the IBM graph (clearly labelled as synthetic).

**C. "ISO 20022-native Hamiltonian" (an impact hook; mostly slide content).**
- Map pacs.008 fields to Hamiltonian terms:
  - On-site potential = new-beneficiary flag or purpose-code mismatch.
  - Coupling = log amount.
  - Phase = net direction, (w_ab − w_ba)/(w_ab + w_ba), which handles reciprocal edges.
- Code it with the IBM AML columns: Payment Format → potential, Amount → coupling.
- This ties to Fedwire's 2025 ISO 20022 migration and $10M instant-payment limits.

**Recommendation:** A as the spine, B as one slide plus one plot, C as wording on the architecture slide.

## 5. Verdict
**Converge now on Q-FLUX:** GBDT sieve → borderline alerts → chiral k-excitation quantum-walk kernel plus flux evidence map → stacked score; a self-drift variant for BEC. One quantum module, two uses.

**Cut:** QAOA build, QCBM, GBS, PU-learning pitch, Multi-GNN replication, IonQ QPU. Make the Grover/FT and QUBO routes roadmap bullets only.

**Must-haves:**
- Real HI-Small data. The human downloads it now; synthetic data is the fallback only.
- Controls: LightGBM + graph features, **magnetic-Laplacian kernel**, WL kernel, phase-off ablation, k=1 vs k=2.
- Results per typology, from Patterns.txt.
- One tiny QPU job.

### Round 2 tasks
1. **Implementation (≤5h):** the HI-Small loader, a LightGBM sieve, and a borderline set (score band around the threshold, with positives tagged by typology).
   - Extract directed, amount-weighted ego-graphs with n ≤ 12–14.
   - Write a numpy evolution of the chiral XY model in the k=1 and k=2 excitation sectors (sparse expm). Features are occupation and return probabilities at 3 times × 2 θ values.
   - Build kernels and an SVC.
   - Report PR-AUC and alerts per true positive at 90% recall, *per typology*, for phase on/off and k=1/k=2, against the magnetic-Laplacian heat kernel, a WL kernel and LightGBM. Include 5-seed confidence intervals and the geometric difference.
2. **Implementation (≤1.5h):** a qiskit Trotterised `XXPlusYYGate` circuit on 3–4 qubits comparing a directed 3-cycle with a 4-node scatter-gather loop. Sweep θ to show the flux interference fringe (cycle oscillates, scatter-gather is flat).
   - Run it on qBraid `qir-sv`, then the IonQ noisy simulator, then **one** IQM Garnet or Rigetti job. Call `estimate_cost` first; target under $30.
   - The plot is "the QPU feels the laundering loop".
3. **Research:**
   - (a) The exact Egressy 2024 statement on why message-passing networks can't detect directed cycles.
   - (b) A resource estimate for a Trotterised phased-XY model at n=50/100 accounts, k≈n/2, on IBM Nighthawk (square lattice) or heavy-hex: qubits, SWAP overhead, 2-qubit depth, shots.
   - (c) Whether any directed or chiral *quantum-walk graph kernel* exists (Rossi/Torsello CTQW kernels are undirected), to bound the novelty claim.
4. **Pitch:** rebuild slide 4 as the expressivity ladder (classical twin → flux theorem → interacting walkers → intractable regime) with the falsifier on the slide. Make the flux evidence map the hero visual on slide 3 or 5. Add BEC self-drift as half a slide. Name the solution Q-FLUX, or pick a better name.
5. **Everyone, as a go/no-go at roughly 6 hours:** if phase-on shows no typology-selective effect on real data, pivot the headline to the falsification result plus the hardware fringe plus the roadmap. Don't hide it. Judges reward a confirmed or refuted prediction more than a vague "comparable performance".
