# R1 Research: Quantum and hybrid quantum-AI methods for AML and fraud on transaction graphs (state of the art, Dec 2026)

## 0. Headlines
- **No study shows a robust quantum advantage for fraud or AML.** Every careful comparison with matched features finds that tuned classical models match or beat quantum models: Bowles/Ahmed/Schuld 2024; FD4QC 2025 on the IBM AML data; Weinberg 2026 on Elliptic; Dinuț 2026 on ULB.
- **The positive evidence is narrow.** It comes from three places:
  1. Complementarity in an ensemble. In Grossi 2022 the QSVM and XGBoost disagree on about 5% of cases. A metaclassifier then gives a +1% accuracy gain (about 5% less error), and the gain is statistically significant.
  2. Unsupervised kernel scaling in simulation. Kyriienko 2022 reports +15% average precision (AP) over a classical one-class SVM at 20 qubits.
  3. Small-data regimes. Rigetti/HSBC (NQCC SparQ) saw their largest gains on the top 10% highest-value transactions, which is a small subset.
- **Industry has moved to graph and mule problems in 2026.**
  - Lloyds and IBM ran a 9-month experiment using 152 of the 156 qubits on IBM Heron. They used quantum *optimisation* to find an embedded mule in an anonymised real transaction graph. Their framing is "quantum generates graph features for classical ML" (Apr 2026).
  - The UK FCA launched a Quantum Experimentation Group on quantum ML for AML and fraud on synthetic data (Nov 2026, starts Q1 2027).
- **Competitor alert:** a public repo built for *this same challenge* (`arselvakumar03/qml-q-sieve-aml-detection`) already does: LightGBM sieve → OOD gate → 12-qubit projected quantum kernel (PQK) SVM → nnPU (positive-unlabelled) learning on IBM AML HI-Small. **Plain "PQK + PU learning + cascade" is no longer differentiating.**

## 1. Academic landscape (2020–2026)

**Quantum kernels and QSVM**
- **Grossi et al. 2022 (IBM, Safer Payments, IEEE TQE).** About 2.4M card transactions; balanced subsets of 1.5k for training and 1k for testing.
  - The QSVM used ZZ feature maps with 7 features chosen by quantum forward feature selection.
  - Accuracy was 78.8% for QSVM against 80.0% for optimised XGBoost; the QSVM+XGB metaclassifier reached 81.0%.
  - This is patented (US11983720B2).
- **Kyriienko & Magnusson 2022.** One-class SVM with IQP re-uploading quantum kernels on ULB credit-card data (500 samples, 25 frauds).
  - Unsupervised AP was about 0.70 against about 0.55 for RBF at 20 qubits, and the gap grows with qubit count.
  - Statevector simulation only.

**Quantum and quantum-inspired GNNs**
- **Innan et al. 2024 (QMI).** QGNN with AUC 0.85 on ULB (not a real graph).
- **QCTGNN (SMU, 2026).** Matches classical GNNs on PR-AUC.
- **QTGNN (2025).** Mostly theory.
- **Multiverse QI-GNN (tensor-network CP layer) plus QBoost on Elliptic.** F2 0.748. With Bundesdruckerei: same accuracy, fewer parameters.

**Quantum optimisation for suspicious subgraphs**
- Modularity-QUBO community detection on a coherent Ising machine (CIM): 308 accounts, and the high-risk community holds about 70% of frauds (Wang et al. 2024, Entropy).
- D-Wave community detection (Negre 2019).
- QUBO for maximum-weighted cycles ("debt cycles"; Künnemann & Phillipson 2023).
- *scission* 2026: a planted-ring modularity QUBO with QAOA on 14 qubits, F1 0.923, and an explicitly stated "no advantage".
- Lloyds/IBM 2026 runs on real hardware at 152-qubit scale.

**Gaussian boson sampling (GBS) and photonic graph methods**
- GBS samples subgraphs with probability proportional to hafnian², which equals the squared count of perfect matchings. That makes it a seed generator for dense subgraphs (Arrazola & Bromley 2018).
- GBS graph kernels beat classical kernels on 9 of 11 benchmark datasets (Schuld et al. 2020).
- **Critique:** a quantum-inspired classical sampler recovers much of this advantage (Oh et al. 2024, PRX Quantum).

**Generative augmentation**
- Q-SYNTH 2026 (QGAN): better marginal fidelity than a classical GAN, but **the classical GAN wins on downstream F1**.
- QC-AAN, a GAN with a quantum circuit Born machine (QCBM) prior, was benchmarked on imbalanced classification by Rigetti (Enos 2023).
- The NQCC compendium reports a quantum restricted Boltzmann machine (QRBM) anomaly detector on ULB.

**Quantum reservoir computing**
- QuEra Aquila reservoir for credit default (2025): the noiseless emulation is competitive with classical models; hardware noise degrades it. Nothing for AML graphs.

**QUBO feature selection**
- Samanta et al. (AAAI-SS 2025), using D-Wave hybrid solvers on ULB and IEEE-CIS: the MI-Pearson QUBO with 13 features beats using all 30.
- Sahoo & Griffin 2026 (photonic Dirac-3 against Gurobi): any benefit depends on the dataset.

**PU and incomplete labels**
- Quantum PU learning exists only for PV fault detection (ASU 2024), plus the competitor repo above. There is a quantum-*inspired* qPU (2023).

**Quantum walks for AML**
- Only reviews (Weinberg & Faccia 2026) and a patent claim mention quantum walks on transaction graphs. **No empirical paper was found.**

## 2. Industry and startups
| Org | What (public) |
|---|---|
| **Northern Trust** | Public quantum work is mainly PQC migration. Brian Bernsee (SVP, Emerging Technology: Quantum & AI) leads it. CIO Tom South (2026): NT "has started to lean in far more this year"; "Chicago as such hub". The 2025 10-K says AI is already used for "detecting anomalous, fraudulent transactions". The CFO cites "emerging opportunities with quantum" (Jun 2026). **No published quantum-AML results**, so a hackathon pitch should plug into the existing ML pipeline and Chicago ecosystem (qBraid, NQAC, CQE). |
| HSBC | Quantinuum QML for fraud (2023 onwards). Rigetti + U. Edinburgh + NQCC Innovate UK AML project (2023–25): tensor-network quantum-inspired QSVM and projected features benchmarked against **production champion fraud models**, plus QAOA "feature bundling" on Rigetti hardware. Oxford Ionics/IonQ + Haiqu on anomalies in cross-border flows. IBM bond-trading result: +34% (2025). Uses quantum as a "second opinion". |
| Lloyds + IBM | Graph-based mule detection on Heron (152 qubits). Finds an embedded mule. Quantum optimisation as a feature generator (Apr 2026). |
| JPMorgan | Team of 50+. Quantinuum Helios algorithm for streaming / large-data processing aimed at "anomaly detection, fraud monitoring, network analysis" (Nov 2025). |
| Intesa Sanpaolo + IBM | Grossi 2022; a quantum competence centre. |
| Deloitte | Italy: hybrid QNN on Braket (precision 0.92 against 0.86 classical, single run). US: "quantum-enhanced models" in its fraud-intelligence stack. |
| Others | Rigetti + Algorithmiq (ADOPT-TEM error mitigation for a fraud detector); Itaú ICTi (about 100 researchers, quantum neural-network layers for fraud); Ping An + Origin Quantum (AML QNN); Multiverse (QI-GNN + QBoost). |
| UK FCA | Quantum Experimentation Group: AML and fraud with quantum ML on an FCA synthetic dataset (Q1 2027). **This is a natural validation venue for the roadmap.** |

## 3. Classical baselines to beat (minority-class F1, %)
These are for the IBM AML data with a temporal 60/20/20 split. HI-Small has about 0.5M nodes, 5M edges and an illicit rate of 0.102%; LI-Small has an illicit rate of 0.051%.

| Model | HI-Small | LI-Small |
|---|---|---|
| LightGBM + graph features (Altman 2023) | 62.9 | 20.8 |
| XGBoost + graph features | 63.2 | 27.3 |
| Multi-GIN (Egressy 2024) | 57.2 | 22.1 |
| Multi-PNA+EU (Egressy, best) | 68.2 | 33.1 |
| FraudGT (Lin 2024) | 76.4 | 47.0 |
| ExStraQt (Tariq & Hassani 2026) | 80.9 | 45.1 |

Notes on these baselines:
- Egressy et al. report that **lone illicit transactions** (not part of a pattern) cap recall. Pattern transactions are mostly caught.
- Per-pattern F1 on HI-Small (Gao 2026): **scatter-gather is hardest (0.41–0.52), then cycles (0.54–0.66)**, against about 0.71 for fan-out.

So the honest opening for a quantum module is a narrow one:
- low-label and few-shot settings, especially LI;
- hard compound typologies (scatter-gather, cycles) on boundary cases;
- alert triage and precision at fixed recall.

It is **not** to replace GNNs.

## 4. Evidence and critiques
**For:**
- Kernel expressivity and stability at more than 10 qubits (Kyriienko).
- Complementary errors (Grossi).
- Provable separations exist for *specific* structured data, for example discrete log (Liu, Arunachalam & Temme 2021).
- The geometric-difference test (Huang 2021) gives a *diagnostic* for when a quantum kernel could help.
- Good generalisation from few training points (Caro 2022).
- Hardness of GBS and multi-particle interference (hafnian/permanent).

**Against:**
- **Exponential concentration** of fidelity kernels from expressivity, global measurement, entanglement and noise (Thanasilp 2024).
- Barren plateaus, and "provable absence of barren plateaus often implies classical simulability" (Cerezo 2023).
- Dequantisation via random Fourier features and tensor networks (Sweke 2023; Shin 2024; Tang 2019). HSBC's own tensor-network "quantum-inspired" QSVM shows how far classical surrogates go.
- Classical models win out of the box, and models with entanglement removed do as well (Bowles 2024).
- Projected-kernel gains disappear once bandwidth is tuned (Schnabel & Roth 2025).
- Quantum-inspired GBS samplers (Oh 2024).

**Required controls for any claim:**
- Use identical features for the quantum and classical models.
- Compare against a classical RBF kernel with tuned bandwidth.
- Include a separable (no-entanglement) ablation.
- Report geometric difference, shot noise and noise-model results.
- Use multiple seeds with confidence intervals.
- Use operational metrics: PR-AUC, and alert volume at 90% recall.

## 5. Gaps and novel angles
1. **Chiral (complex-phase) quantum walks on directed ego-graphs.**
   - Direction is encoded as an edge phase. On a tree, edge phases can be gauged away, so **only loop fluxes are physical**.
   - That makes the walk dynamics *intrinsically sensitive to directed cycles and closed layering loops*, which is exactly the laundering signature.
   - Physics basis: chiral quantum walks (Zimborás 2013; Lu, Biamonte 2016).
   - **No AML paper uses this.**
   - Honest caveat: a 1-walker CTQW is classically simulable (an n×n matrix exponential). The scalable-hardness route is multi-walker or bosonic interference, which links to GBS hafnians.
2. **Kernels on motif or subgraph signatures rather than tabular features.** This is the graph-native embedding that a hybrid needs. Nobody combines Multi-GNN-style ego-IDs or ports with quantum embeddings on the IBM AML data.
3. **QUBO for flow-conserving layering subgraphs.** Pass-through accounts with in ≈ out amounts within time windows, and maximum-weight time-respecting cycles, solved inside alert neighbourhoods. Lloyds-style feature generation. Unexplored on IBM AML.
4. **Fault-tolerant provable route.** Quantum-walk cycle detection and testing (Cade–Montanaro–Belovs 2016) and triangle/subgraph finding (Magniez–Santha–Szegedy) give polynomial query speedups. Amplitude estimation supports rare-event counting. No finance-AML framing exists.
5. **Typology-conditioned QCBM.** Generate rare *motif structures* (a cycle of length k with amount decay), not tabular rows. Unexplored.

## 6. Ranked candidate directions
| # | One-line idea | Evidence of plausibility | Novelty (1–5) | Build in 12h (1–5) |
|---|---|---|---|---|
| 1 | **Chiral quantum-walk ego-graph kernel as a "second opinion" on GBDT boundary alerts.** Directed k-hop ego-graph → Hamiltonian with amount weights and direction phases; kernel from evolved-state / readout overlaps; SVM plus Grossi-style metaclassifier. Target cycles and scatter-gather in a low-label regime. | Loop-flux sensitivity is a theorem; GBS and quantum graph kernels beat classical kernels on 9/11 benchmarks; Grossi complementarity; cycles and scatter-gather are the weakest classical typologies; small ego-graphs give 6–12 qubits (XY single-excitation, Trotterised) and can run on qBraid simulators and QPUs. | 5 | 4 |
| 2 | **Cascade plus a projected quantum kernel on engineered graph features (fan-in/out, cycle closure), with few-label curves (50–1000 labels) against an RBF-SVM and LightGBM.** | Kyriienko's +15% AP; Rigetti/HSBC small-data gains; Grossi. But the competitor repo already does this, so use it as the scoring head of #1, not as the pitch. | 2 | 5 |
| 3 | **QAOA/QUBO "layering-chain extractor".** Within the 2-hop neighbourhood of an alert, select the maximum-weight, time-respecting, flow-conserving subgraph or cycle. Output is evidence subgraphs and features for the classifier. | Lloyds/IBM 152-qubit mule experiment; CIM modularity (70% of frauds in one community); debt-cycle QUBO; *scission*. Directly answers the challenge's "quantum optimisation" entry point. | 3 | 4 |
| 4 | **Multi-walker / GBS motif sampler for ring discovery.** Sample dense or cyclic subgraphs (hafnian-weighted) as seeds for investigators. This is the step from #1 to classical hardness. | Arrazola & Bromley; Schuld GBS kernel; hardness of boson sampling. Critique: Oh 2024 classical sampler. Simulate only at ≤ 12 modes. | 4 | 3 |
| 5 | **Fault-tolerant roadmap module: quantum-walk / Grover cycle and subgraph detection plus amplitude estimation for rare-pattern counting**, with resource estimates. Use only as a toy circuit demo. | Provable polynomial query speedups (Cade–Montanaro–Belovs; MSS triangle finding). Strengthens the "realistic roadmap" judging criterion. | 4 | 2 |
| 6 | **Typology-conditioned QCBM/QGAN to synthesise rare laundering motifs for GNN augmentation.** | Q-SYNTH has better fidelity but a classical GAN wins downstream; Rigetti QC-AAN. Weak evidence. | 3 | 3 |

**Recommendation:** combine #1 (core quantum novelty) with #2 (its scoring head and benchmark protocol) and #3 (optimisation component and analyst evidence). Use #5 and #4 as the roadmap slides. Benchmark on IBM AML HI-Small and LI-Small boundary sets. Report PR-AUC and alert volume at fixed recall against LightGBM+GF, an RBF-SVM on identical inputs, a classical random walk / magnetic-Laplacian kernel (a critical control), and a no-phase ablation.

## Citations
1. Grossi, Ibrahim, Radescu et al., "Mixed Quantum–Classical Method for Fraud Detection with Quantum Feature Selection," IEEE TQE 2022. https://arxiv.org/abs/2208.07963
2. Kyriienko & Magnusson, "Unsupervised quantum machine learning for fraud detection," 2022. https://arxiv.org/abs/2208.01203
3. Altman et al., "Realistic Synthetic Financial Transactions for AML Models," NeurIPS D&B 2023. https://arxiv.org/abs/2306.16424
4. Egressy, von Niederhäusern, Blanuša, Altman, Wattenhofer, Atasu, "Provably Powerful GNNs for Directed Multigraphs," AAAI 2024. https://arxiv.org/abs/2306.11586
5. Lin et al., "FraudGT," ICAIF 2024. https://doi.org/10.1145/3677052.3698648
6. Tariq & Hassani, "ExStraQt," 2026. https://arxiv.org/abs/2604.02899
7. Gao, "Evaluating Temporal and Heterogeneous Graph Methods for AML," 2026. https://dl.acm.org/doi/10.1145/3844275.3844324
8. Cardaioli et al., "FD4QC," 2025. https://arxiv.org/abs/2507.19402
9. Weinberg, "A Graph-Based Feasibility Study of Quantum-Classical Hybrid… mule detection," SSRN 2026. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7121778
10. Weinberg & Faccia, "Quantum algorithms: a new frontier in financial crime prevention," QMI 2026. https://link.springer.com/article/10.1007/s42484-026-00418-0
11. Innan et al., "Financial Fraud Detection using Quantum Graph Neural Networks," QMI 2024. https://arxiv.org/abs/2309.01127
12. D'Amico et al. (Multiverse), "Blockchain Network Analysis using QI-GNN & Ensemble Models," 2025. https://arxiv.org/abs/2508.09237
13. Wang et al., "Quantum Computing in Community Detection for Anti-Fraud," Entropy 2024. https://www.mdpi.com/1099-4300/26/12/1026
14. Künnemann & Phillipson, "Finding Debt Cycles: QUBO… Maximum Weighted Cycle," Mathematics 2023. https://www.mdpi.com/2227-7390/11/12/2741
15. Ali, "scission: hybrid pipeline for fraud-ring detection," Zenodo 2026. https://doi.org/10.5281/zenodo.21869936
16. Arrazola & Bromley, "Using Gaussian Boson Sampling to Find Dense Subgraphs," PRL 2018. https://arxiv.org/abs/1803.10730
17. Schuld, Brádler, Israel, Su, Gupt, "A quantum hardware-induced graph kernel based on GBS," PRA 2020. https://arxiv.org/abs/1905.12646
18. Oh, Fefferman, Jiang, Quesada, "Quantum-Inspired Classical Algorithm for Graph Problems by GBS," PRX Quantum 2024. https://doi.org/10.1103/prxquantum.5.020341
19. Tayebi & El Kafhali, "Q-SYNTH," 2026. https://arxiv.org/html/2605.21164
20. Enos, Reagor, Hulburd, "Evaluating quantum generative models via imbalanced data classification benchmarks," 2023. https://arxiv.org/abs/2308.10847
21. Samanta et al., "Parametric Quantum Feature Selection Methods for Fraud and Default Detection," AAAI-SS 2025. https://doi.org/10.1609/aaaiss.v7i1.36910
22. Vitali et al., "Quantum Reservoir Computing for Credit Card Default Prediction on a Neutral Atom Platform," 2025. https://arxiv.org/abs/2510.04747
23. Thanasilp, Wang, Cerezo, Holmes, "Exponential concentration in quantum kernel methods," Nat Commun 2024. https://doi.org/10.1038/s41467-024-49287-w
24. Bowles, Ahmed, Schuld, "Better than classical? The subtle art of benchmarking QML models," 2024. https://arxiv.org/abs/2403.07059
25. Schnabel & Roth, "Quantum kernel methods under scrutiny," QMI 2025. https://link.springer.com/article/10.1007/s42484-025-00273-5
26. Huang et al., "Power of data in quantum machine learning," Nat Commun 2021. https://arxiv.org/abs/2011.01938
27. Caro et al., "Generalization in QML from few training data," Nat Commun 2022. https://arxiv.org/abs/2111.05292
28. Liu, Arunachalam, Temme, "A rigorous and robust quantum speed-up in supervised ML," Nat Phys 2021. https://arxiv.org/abs/2010.02174
29. Cerezo et al., "Does provable absence of barren plateaus imply classical simulability?" 2023. https://arxiv.org/abs/2312.09121
30. Sweke et al., "Potential and limitations of random Fourier features for dequantizing QML," 2023. https://arxiv.org/abs/2309.11647
31. Zimborás et al., "Quantum transport enhancement by time-reversal symmetry breaking," Sci Rep 2013. https://arxiv.org/abs/1208.4049
32. Cade, Montanaro, Belovs, "Time and space efficient quantum algorithms for detecting cycles and testing bipartiteness," 2016. https://arxiv.org/abs/1610.00581
33. Magniez, Santha, Szegedy, "Quantum algorithms for the triangle problem," SICOMP 2007. https://arxiv.org/abs/quant-ph/0310134
34. Herman et al., "Quantum computing for finance," Nat Rev Phys 2023. https://arxiv.org/abs/2201.02773
35. Lloyds Banking Group, "Exploring quantum computing at Lloyds" (Apr 2026). https://www.lloydsbankinggroup.com/insights/exploring-quantum-computing-at-lloyds-banking-group.html
36. Crowdfund Insider, "FCA launches Quantum Experimentation Group" (Nov 2026). https://www.crowdfundinsider.com/2026/11/322445-uks-financial-conduct-authority-fca-launches-quantum-experimentation-group-to-target-fraud-and-money-laundering/
37. NQCC Use Case Compendium (Rigetti/HSBC/QSL SparQ), 2025. https://www.nqcc.ac.uk/wp-content/uploads/2025/06/NQCC-Quantum-Computing-Use-Case-Compendium-web.pdf
38. Quantinuum, "HSBC and Quantinuum explore…" (2023). https://www.quantinuum.com/press-releases/hsbc-and-quantinuum-explore-real-world-use-cases-of-quantum-computing-in-financial-services
39. Bloomberg, "Goldman, JPMorgan Show Wall Street's Split in Quantum" (Apr 2026). https://www.bloomberg.com/news/features/2026-04-26/wall-street-s-quantum-computing-divide-goldman-retreats-jpmorgan-invests
40. AWS/Deloitte Italy, "Digital payments fraud detection using QML and Amazon Braket" (2024). https://aws.amazon.com/blogs/machine-learning/how-deloitte-italy-built-a-digital-payments-fraud-detection-solution-using-quantum-machine-learning-and-amazon-braket/
41. Northern Trust 2025 10-K (AI for anomalous and fraudulent transactions). https://www.northerntrust.com/content/dam/northerntrust/corporate/global/en/documents/about-us/investor-relations/2025/northern-trust-2025-10-k.pdf
42. Tom South (NT CIO) LinkedIn reshare via R. Wolcott (Aug 2026). https://www.linkedin.com/posts/robert-c-wolcott-4a624a_businesses-are-spending-big-on-quantum-activity-7495518865435660288-Zt3y
43. Competitor repo: Q-Sieve AML (same challenge). https://github.com/arselvakumar03/qml-q-sieve-aml-detection
