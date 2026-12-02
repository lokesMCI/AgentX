# R3 Research (final): prior art, IBM data facts, exact wordings, roadmap "ask"

Legend: [V] = verified this round from the source. [M] = from memory or R2, not re-fetched. [E] = my computation or estimate.

## 1. Prior art and an honest novelty statement

**Both of the classical ingredients are already known. Do not claim either one.**

- **Loop flow and Hodge decomposition on payment networks [V].** Ikeda & Chakraborty (JPS Conf. Proc. 40, 2023) split the XRP remittance network into "potential flow" and "loop flow" using exactly the graph-Laplacian Hodge solve (Lφ = div F; F_loop = F − W∇φ). They treat loop flow as an anomaly that "might be related to money laundering". Loop flow reached about 40% of total flow at the 2018 price peak [7].
  - Earlier, Kichikawa, Iyetomi, Iino & Inoue (Appl. Netw. Sci. 2019) applied Helmholtz–Hodge decomposition to circular flow in a large interfirm transaction network [M][8].
  - HodgeRank is the origin of "gradient + curl + harmonic" on edge flows: Jiang, Lim, Yao & Ye, Math. Program. 2011 [M][9].
- **Hodge and persistent Laplacians on AMLworld itself [V].** An MSc thesis at FernUni Hagen (Blaschka) builds Hodge and persistent Laplacians on IBM AMLworld subgraphs. It reports descriptive group shifts only, with no classifier [10].
- **Flow conservation, i.e. net-flow imbalance, is a standard classical AML signal [V].** FlowScope (Li et al., AAAI 2020) scores dense multi-layer flows by how much "remaining money" (in − out) is left in middle accounts [11]. Practitioners routinely hand-code an "amount_conservation = out/in within Δt" ego feature [12].
- **Phases on directed edges are known [V].** MagNet (Zhang et al., NeurIPS 2021) uses the magnetic Laplacian: magnitude encodes the undirected structure, phase encodes direction, and a "charge" q "attunes spectral information to variation among directed cycles" [13].
  - The directed CTQW kernel is Minello, Rossi & Torsello 2019 [M].
  - IBM's Graph Feature Preprocessor already gives GBTs simple and temporal cycle counts [V][1].

**Honest novelty statement (for the slide).**
> "Loop flow (Hodge curl), net-flow imbalance (conservation) and magnetic phases are each established classical tools. Our contribution is to combine them into **one physical Hamiltonian per alert**: direction as flux, imbalance as an electric potential, amount as coupling. In that Hamiltonian, the potential *gates* the flux response, so interference is strong only on pass-through loops. We test it as a quantum-walk kernel on AML with a falsifiable typology prediction, and we extend it to interacting k-walkers.
>
> The 1-walker version is a magnetic Schrödinger operator, i.e. MagNet plus a diagonal, and it is classically trivial. We found no prior AML work that combines gauge flux with an imbalance potential, or that uses any quantum walk for AML."

This is first-in-domain, compositional novelty, not a new primitive.

## 2. IBM AMLworld: does ε carry signal?

**From the paper [V][1]:**
- Patterns are AMLSim's 8 types, as templates. "The laundering entity owns or controls all accounts (nodes) used."
- Laundering also happens "naturally", e.g. paying employees and buying supplies.
- The label is transitive through co-mingling.
- The paper gives **no amount or fee rule** for patterns.
- Its GBT baselines use the Graph Feature Preprocessor's cycle counts.
- Dataset spans: Small = Sep 1–10, Medium = Sep 1–16, Large = Aug 1–Nov 5 (2022) [14].

**Measured from real Patterns.txt rows [V rows from HF/Elastic mirrors, E arithmetic][15,16].**
- Within each transaction, Amount Paid = Amount Received and the currency is the same, so there is no FX inside a transaction.
- **Currency changes hop to hop along a cycle** (CNY→USD→EUR→CNY→…→JPY).
- I recovered the generator's fixed FX rates exactly from equal-value hops: EUR 0.8534, CNY 6.6976, JPY 105.40, INR 73.44 per USD.
- In USD terms:

| Cycle (source) | USD per hop | Per-hop ratio | End/start |
|---|---|---|---|
| 5-hop (Large) | 90.47M ×5 | 1.000 all hops (EUR hop matches exactly) | 1.00 |
| 10-hop (Small, Sep) | 8.8k→7.9k | 0.91–1.07, three exact 1.000 | 0.91 |
| 12-hop (Large) | 19.8k→13.1k | 0.91–1.05, two exact 1.000 | 0.66 (≈3–4 %/hop skim) |
| 8-hop (Large) | 13.5k→13.8k | 0.93–1.08 | 1.02 |

**Verdict: conservation is real but noisy.** Each hop passes on ≈ 91–108% of what came in (often exactly 100%). Amounts are not random, so **ε carries signal**, with three caveats:
- **(a) Convert to USD first.** Without FX normalisation, a cycle looks wildly imbalanced (1.38M JPY vs 18k USD).
- **(b) Time gaps are hours to weeks.** The HI-Small 10-hop cycle spans about 3.6 days, with gaps of 1.5–22 h. Large-set cycles span 24–29 days, with one gap of 17 days.
  - In HI-Small, 305 of 370 attempts span more than 1 day, up to 8 days [12].
  - The ε window must therefore be ≥ 7–10 days on Small, or cover the whole span.
- **(c) Some cycles are NOT time-respecting.** In the 8-hop example, the hop timestamps along the chain run 08/01, 08/30, 08/23, 08/04, … A strict time-respecting ego filter will drop real cycles. Use a symmetric window, not a causal path constraint, or report the loss.
- **Not verified:** how much legitimate traffic sits on launderer-controlled accounts and dilutes ε. IMPL should measure it.

**Known artifacts to disclose [V].**
1. **Payment Format leakage.** Almost all HI-Small pattern transactions are ACH; STACK has one Bitcoin transaction. Altman confirms this comes from the few criminals in Small datasets: "each criminal has specific tendencies like using ACH" [17]. One repository reports Payment Format at 28% of model importance [18].
2. **End-of-run tail.** In HI-Small, days 10–17 hold 1,108 rows with a 59% illicit rate. The generator flushes leftover patterns there. Truncate the data or disclose it [12,14].
3. **Coverage.** Patterns.txt holds 370 attempts and 3,209 rows, out of 5,177 illicit rows. About 38% of illicit rows are "lone" or "natural" laundering and are not in any pattern [12]. Egressy says such lone transactions cap recall [2].
4. 11.6% of rows are self-loops, and only 11 of those are illicit. Account IDs are not globally unique: key nodes on (bank, account) [12].

## 3. One-sentence wordings for the pitch

- **Kasture et al. 2025** (Pasqal, arXiv:2501.03683) [V][3]: "k-particle hard-core (XY) quantum walks distinguish k-CFI graphs that k-WL cannot, but the authors conclude k-QWs 'have similar distinguishing abilities and complexities as classical k-WL tests'. The possible advantage is memory: hardware runs dynamics on the O(N^k) occupation graph 'simply by creating k excitations in an N-atom system'."
- **Brod & Childs 2014** (QIC 14:901; arXiv:1308.1463) [M]: "The XY interaction is (encoded-)universal for quantum computation on any connected graph except a path or a cycle; on paths and cycles it reduces to matchgates (free fermions) and is classically simulable."
- **Childs, Gosset & Webb 2013** (Science 339:791) [M]: "Interacting multi-particle quantum walks (e.g. Bose–Hubbard) on suitably constructed polynomial-size graphs are universal for quantum computation, so simulating them is BQP-hard in general. This is a statement about the model class, not about AML ego-graphs."
- **Gamble et al. 2010** (PRA 81:052313) [M]: "Non-interacting two-particle walks fail to distinguish strongly regular graphs with equal parameters; interacting two-boson walks distinguished every SRG pair tested."
- **Smith 2010** (arXiv:1004.0206) [M]: "For every fixed k, there exist non-isomorphic graphs that k-boson quantum walks cannot distinguish."
- **Minello, Rossi & Torsello 2019** (Entropy 21:328) [M/R2-V]: "Continuous-time quantum-walk (QJSD) graph kernels extended to directed graphs; using edge direction improved classification accuracy."
- **Henry et al. 2021** (PRA 104:032416; arXiv:2107.03247) [M]: "The quantum evolution kernel builds a graph kernel from measurements of a parameterised evolution on a programmable neutral-atom register, and is competitive with classical graph kernels on standard benchmarks." Albrecht et al. 2023 ran it on hardware for up to 32 qubits.
- **Roushan et al. 2017** (Nat. Phys. 13:146) [M]: "Using modulated couplings on a three-qubit superconducting loop, they synthesised a magnetic flux and observed chiral ground-state currents of interacting photons."
- **Egressy et al. AAAI 2024** (arXiv:2306.11586) [V][2]: "Reverse message passing, port numbering and ego IDs make MPNNs provably able to detect any directed subgraph pattern. On IBM AML, Multi-PNA+EU reaches minority-class F1 of 68.16 (HI-Small) and 33.07 (LI-Small), against 62.86/20.83 for LightGBM+GFs and 63.23/27.30 for XGBoost+GFs."
- **Grossi et al. 2022** (IEEE TQE; arXiv:2208.07963; IBM with Intesa Sanpaolo) [M]: "A QSVM with quantum feature selection was used as a component in a classical fraud-detection workflow on real card-transaction data. It was comparable to classical models and did not show an advantage."
- **Lloyds–IBM (press release, 6 Apr 2026)** [V][4]: "Lloyds completed the 'first-known experiment' into quantum computing for money-mule detection. Over nine months it tested multiple quantum algorithms on anonymised transaction-graph data on an IBM 156-qubit processor, and recovered a real mule deliberately embedded to validate the approach." Press framing: long-term promise as a complement to classical ML.
- **FCA Quantum Experimentation Group (announced 5 Nov 2026)** [V][5]: "The world's first regulator-led quantum experimentation group will initially test quantum machine learning for money-laundering and fraud detection on an FCA synthetic dataset. It launches in Q1 2027, and firms, providers and labs can register interest by 31 Dec 2026."

## 4. Northern Trust, NQAC and the "ask"

- **Northern Trust:** I found no 2025–26 public announcement about quantum computing or quantum fraud detection.
  - The only relevant item is a Microsoft feature on Northern Trust's AI work. Its executive says: "We can be cutting edge if it's low risk… We are not going to have AI do $100-million payments on its own anytime soon" [19]; the item is undated.
  - **Pitch implication:** decision support plus human-in-the-loop, i.e. a flux map for the SAR analyst. Do not pitch autonomous blocking.
- **NQAC Grand Challenges** [V][6,20]:
  - Launched 30 Oct 2025 by P33 and NQAC, with postdoc awards of **$125k** each (two at launch).
  - Each proposal **requires a three-way team**: an Illinois academic institution, a quantum hardware or software company with an existing IQMP relationship, and a **non-quantum industry partner** (finance is named).
  - The 2025 call closed 10 Dec 2025; proposals went by email to NQAC@IQMP.org. Five awards were announced 24 Apr 2026, funded by P33, Northwestern and UIUC-DPI. None was in finance or AML. qBraid won one, with UIUC and BP.
  - No 2027 call has been announced yet.
- **Roadmap "ask" slide:**
  1. Northern Trust as the industry partner on a **2027 NQAC Grand Challenge** proposal: Illinois academic + qBraid as the quantum company + Northern Trust, for a $125k postdoc to run gates F1–F3. AML/finance would be a gap in the 2026 portfolio.
  2. Register interest in the **FCA QEG by 31 Dec 2026**, to benchmark on a regulator synthetic dataset as a second, independent test bed.
  3. Use the hackathon's NQAC 2027 showcase slot.

## Citations
1. Altman et al., Realistic Synthetic Financial Transactions for AML Models, NeurIPS D&B 2023 — https://arxiv.org/abs/2306.16424
2. Egressy et al., Provably Powerful GNNs for Directed Multigraphs, AAAI 2024 — https://arxiv.org/abs/2306.11586
3. Kasture, Acheche, Henriet, Henry, Multiparticle quantum walks for distinguishing hard graphs, 2025 — https://arxiv.org/abs/2501.03683
4. Lloyds Banking Group press release (FF News, 6 Apr 2026) — https://ffnews.com/newsarticle/lloyds-banking-group-leads-landmark-quantum-computing-experiment-exploring-economic-crime-prevention/
5. FCA, "FCA to explore quantum computing to tackle financial crime" (5 Nov 2026) — https://www.fca.org.uk/news/press-releases/fca-explore-quantum-computing-tackle-financial-crime
6. P33/NQAC Grand Challenges launch (30 Oct 2025) — https://thequantuminsider.com/2025/10/30/p33-and-the-national-quantum-algorithm-center-unveil-grand-challenges-program/
7. Ikeda & Chakraborty, Hodge Decomposition of the Remittance Network on the XRP Ledger, JPS Conf. Proc. 40 (2023) — https://doi.org/10.7566/jpscp.40.011004
8. Kichikawa et al., Community structure based on circular flow in a large-scale transaction network, Appl. Netw. Sci. 4 (2019) — https://doi.org/10.1007/s41109-019-0202-8 [M]
9. Jiang, Lim, Yao, Ye, Statistical ranking and combinatorial Hodge theory, Math. Program. 127 (2011) — https://arxiv.org/abs/0811.1067
10. Blaschka, Spectral Analysis of Financial Crime Patterns in Transaction Networks (MSc, FernUni Hagen) — https://www.fernuni-hagen.de/analysis/docs/masterarbeit_blaschka.pdf
11. Li et al., FlowScope: Spotting Money Laundering Based on Graphs, AAAI 2020 — http://www.shichuan.org/doc/78.pdf
12. HI-Small measured facts (design doc; tail, attempt spans, self-loops) — https://github.com/dhruvgupta-14/fraud-detection/blob/main/architecture.md
13. Zhang et al., MagNet, NeurIPS 2021 — https://proceedings.neurips.cc/paper_files/paper/2021/hash/e32084632d369461572832e6582aac36-Abstract.html
14. Dataset card table (Kaggle text mirrored) — https://blog.csdn.net/wjjc1017/article/details/135259742 ; Kaggle: https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml
15. Patterns.txt rows (HF mirror) — https://huggingface.co/datasets/LordNR/AMLGraphX-IBM-AML
16. Patterns.txt rows (HI-Small, Sep) — https://discuss.elastic.co/t/pattern-recognition-aml-ml-model/330371
17. E. Altman, Kaggle discussion replies (ACH; pattern semantics) — https://www.kaggle.com/ealtman2019/discussion
18. Payment Format 28% importance — https://github.com/alexapostol095/ibm_aml_project
19. Microsoft Source, Northern Trust AI feature — https://news.microsoft.com/source/features/digital-transformation/northern-trust-finance-microsoft-partner-ai/
20. NQAC 2026 Grand Challenges awards (24 Apr 2026) — https://thequantuminsider.com/2026/04/24/national-quantum-algorithm-center-iqmp-grand-challenges-awards/
21. Others [M]: Brod & Childs QIC 2014 https://arxiv.org/abs/1308.1463 ; Childs, Gosset, Webb Science 2013 https://arxiv.org/abs/1205.3782 ; Gamble et al. PRA 2010 https://arxiv.org/abs/0911.4729 ; Smith 2010 https://arxiv.org/abs/1004.0206 ; Henry et al. PRA 2021 https://arxiv.org/abs/2107.03247 ; Roushan et al. Nat. Phys. 2017 https://arxiv.org/abs/1606.00077 ; Grossi et al. IEEE TQE 2022 https://arxiv.org/abs/2208.07963 ; Minello, Rossi, Torsello Entropy 2019 https://www.mdpi.com/1099-4300/21/3/328
