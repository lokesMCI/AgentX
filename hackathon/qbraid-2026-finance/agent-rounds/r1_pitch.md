# R1 — Submission & Pitch Strategy (Challenge 3, Northern Trust)

## 0. Win thesis (one line)
Judges reward **honesty plus specificity**: a hybrid pipeline where a strong classical monitor does the bulk of the work and a *narrowly scoped* quantum module goes after the hardest sub-problem, with a falsifiable advantage hypothesis, a resource estimate, and a roadmap tied to **Chicago hardware (IBM System Two at NQAC) and qBraid**. Report operational metrics (alerts per true positive), not accuracy.

## 1. Judges: what each one values, and what to say to them

| Judge org | What they care about (evidence) | Message that lands |
|---|---|---|
| **Northern Trust** (~$1.8T AUM, ~$15T AUC at YE2025; wealth mgmt, asset servicing, treasury/cash) | Ships AI in measurable, governed steps. Its Nov-2026 Microsoft onboarding agent was announced as "-83% data-prep time" with "client data stays within Northern Trust". Its client guidance on BEC is about wire-verification controls. No public quantum program found, though it sponsored GQF 2026 and its SVP of Digital Asset & AI Tech teaches intro-quantum talks. | "Fewer false alerts on high-value wires at the same recall, explainable to model validators, private data on-prem / in a VPC." Use **their** vocabulary: wires, treasury clients, RM/advisor impersonation, model risk, SAR quality. |
| **NQAC** (IBM anchor; IBM Quantum System Two with Nighthawk at UChicago Hyde Park; Grand Challenges = Illinois PI + IQMP quantum company + industry end user) | Algorithms with an industry end user, quantum-centric supercomputing workflows, benchmarking. | Present the roadmap **as a fundable Grand Challenge**: qBraid/startup + a UChicago/UIUC PI + Northern Trust as end user, running on IBM System Two. Use Qiskit-compatible circuits and utility-scale (100+ qubit) stretch targets. |
| **qBraid** (platform; own QRC research, e.g. Onion QRC arXiv:2505.22837; NQAC award for *benchmarking* quantum chemistry algorithms) | Cross-platform runs, reproducible benchmarks, reservoir computing, actual use of their devices and credits. | Run **through qBraid** (simulators plus one small QPU job), cite their QRC work if a reservoir/kernel is used, and provide a benchmark harness that switches backends with one flag. |
| **Polsky / UChicago (Duality)** | Commercial viability: buyer, wedge, cost of the pain, path to pilot. | One "who pays and why now" line: the cost of financial-crime compliance is labor-driven ($61B per year in US+Canada). Wedge = high-value wire / treasury payments. |

## 2. Real-world impact facts (put on slides, with citations)
- **Scale of laundering:** 2–5% of global GDP, about $0.8–2.0T per year (UNODC consensus range; old but standard). Less than 1% of illicit flows are seized or frozen (UNODC 2011).
- **BEC/wire fraud:** FBI IC3 2025 report (Apr 2026): about **$3.0B BEC losses** (2nd-largest category; $2.77B in 2024). Total cybercrime losses about $20.9B (+26%). First year with an "AI-assisted BEC" category (>$30M). The 2024 average BEC loss was >$75k per complaint, so high value per event.
- **Compliance cost:** $61B per year in US+Canada (LexisNexis 2024). Costs rose at 99% of institutions, alert volumes rose at 83%, and labor is the biggest driver.
- **False positives:** commonly cited at **>90–95%** of transaction-monitoring alerts (McKinsey/PwC, via secondary sources). Phrase it as "industry estimates >90%".
- **Payments are getting faster and larger:** FedNow and RTP limits went up to **$10M** (Nov 2025 / Feb 2025). High-value instant payments leave little time to review them, so scoring has to fit a latency budget (target <100 ms classical path, with quantum work batched or offline).
- **Richer data:** Fedwire finished its **ISO 20022** migration in 2025. Structured remittance and party fields give graph features (beneficiary changes, new-counterparty edges) that BEC detection needs.
- **Governance:** SR 11-7 was **superseded by SR 26-2 / OCC Bulletin 2026-13 (Apr 17, 2026)**, a principles-based MRM framework; the 2021 BSA/AML model-risk statement was rescinded. Mentioning this shows current domain knowledge. Say "validated under SR 26-2 MRM": conceptual soundness, outcomes analysis, ongoing monitoring.
- **Dataset realism:** IBM AML (Altman et al., NeurIPS'23) has laundering rates of **1/807 (HI) and 1/1,750 (LI)**, 8 typologies (fan-in/out, scatter-gather, gather-scatter, cycle, random, bipartite, stack), complete labels, multi-bank.

**What a bank needs (use as acceptance criteria):** (1) fewer alerts at fixed recall, (2) per-alert reasons such as "3-hop cycle closed in 36h" or "new beneficiary plus fan-out", (3) latency inside the payment window, (4) robustness to missing labels (PU-learning framing), (5) data privacy.

## 3. How to avoid the common reasons quantum pitches lose
Common criticisms: hype, **no classical baseline**, toy data, accuracy on imbalanced data, "exponential" claims with no resource count, ignoring data loading and dequantization.
- **Bowles, Ahmed, Schuld 2024** (arXiv:2403.07059): about 40% of QML papers claim to beat classical, but in a fair benchmark of 12 models and 6 tasks, classical baselines usually win and removing entanglement often doesn't hurt. Fix: say so before the judges do, and include an **unentangled / classical-surrogate ablation**.
- **Babbush et al. 2021** (PRX Quantum, arXiv:2011.04149): quadratic (Grover-type) speedups are erased by error-correction overhead for realistic sizes. Fix: if you claim a search speedup, show the crossover estimate or call it a long-term option.
- Industry QML-fraud papers (e.g. FD4QC 2025 on IBM AML; Kyriienko & Magnusson 2022) use LR/RF/XGBoost baselines and **average precision**. Match that and add a GNN or graph-feature baseline.

**Best-practice advantage framing:** state an *advantage hypothesis*, not a claim:
> "H1: In the rare-positive regime (≤0.1% prevalence, ≤100 labelled positives), a quantum feature map / reservoir over motif-level subgraph features adds lift in PR-AUC / precision@k over the best classical model with the same features and the same number of trainable parameters. **Falsifier:** no significant lift across 5 seeds and the dequantized surrogate matches it."
Pair it with: (a) a **resource table** (qubits, 2-qubit depth, shots, wall-clock per batch on simulator vs. IBM Heron/Nighthawk estimate), (b) where it sits in the pipeline (batch re-scoring of the top-k classical alerts, not every payment), (c) a **hardware path**: qBraid sim → small QPU (IBM/IonQ via qBraid) → NQAC System Two utility-scale → FT era (IBM's public roadmap targets ~200 logical qubits by 2029, "Starling"; cite as roadmap, not fact).

## 4. Proposed 7-slide deck (criterion mapping)

| # | Title / hook | Content | Visual | Criterion |
|---|---|---|---|---|
| 1 | **"1 in 1,000 wires is dirty — and 95% of alerts are wrong."** | Problem: BEC $3.0B per year (IC3 2025), laundering 2–5% of GDP, $61B compliance spend, $10M instant payments | 3 big stat tiles | Impact |
| 2 | **"Crime hides in the shape, not the row."** | Graph framing: fan-out/fan-in/cycle/scatter-gather; extreme imbalance; incomplete labels | Mini transaction graph with highlighted cycle and fan-out (from our data) | Impact / approach |
| 3 | **"Classical does the heavy lifting; quantum only gets the hardest 1%."** | Hybrid architecture: streaming rules + GBM/graph features → top-k alert queue → quantum module (kernel/QRC/QUBO motif search) → explainable alert with reasons | Pipeline block diagram with latency budget per stage | Approach + Advantage |
| 4 | **"Why quantum here — and how we'd prove ourselves wrong."** | Advantage hypothesis H1/H2, why the problem is hard classically (combinatorial motif search, few labels), falsifiers, dequantization risk | Hypothesis → test → falsifier table | Advantage |
| 5 | **"Measured, not promised."** | Benchmarks on IBM AML (HI-Small): PR-AUC, recall@fixed alert budget, alerts per TP. Classical baseline vs. hybrid vs. ablation. Simulator plus one QPU run via qBraid | Results table and PR curve; small bar of "alerts per TP" | Advantage + Impact |
| 6 | **"What it costs to run."** | Resource estimate: qubits, depth, shots, runtime now (sim/QPU) vs. at scale; data-loading caveat; where the crossover might be | Scaling plot (problem size vs. runtime/qubits) | Advantage + Roadmap |
| 7 | **"Develop → Validate → Scale, with gates."** | 0–3 mo: harden benchmark, more seeds, LI/Medium sets. 3–9 mo: Northern Trust sandbox shadow-mode on de-identified wires, SR 26-2 validation pack. 9–18 mo: NQAC Grand Challenge on IBM System Two, 100+ qubit runs. 18–36 mo: FT pilot if H1 holds. Go/no-go metrics at each gate; the ask | Gantt with go/no-go diamonds; team and partners logos | Roadmap |

(An optional 8th slide works as an appendix: limitations and risks, honest.)

**Deck rules:** one number per tile, every number cited in a footer, no "exponential". Use "potential advantage" and "hypothesis". Show the classical baseline in the same chart as the quantum result. Put the falsifier on the slide, which signals scientific maturity to the technical judges.

## 5. Repo / README checklist (aim for a 5-minute review)
1. **Top of README:** a one-paragraph pitch, an architecture figure, and a **results table** (model × PR-AUC × recall@k × alerts/TP × runtime) shown first.
2. **One-command reproduce:** `make demo` (or `python run_demo.py --quick`). Under 5 min on a laptop, fixed seeds, auto-downloads or ships a small sampled subset (note the Kaggle license; include the sampling script).
3. `requirements.txt` with pinned versions. Works on a qBraid Lab environment. Backend switch `--backend {sim,qbraid:<device>}`.
4. A `results/` folder with committed CSVs and PNGs plus a QPU job ID or log (proof of a real hardware run, if any).
5. A **Baselines** section: LR, XGBoost, graph-feature GBM, and the **ablation** (no entanglement / classical RFF surrogate).
6. **Resource estimate** notebook or script that prints qubits, depth, gate counts, and shots.
7. **Limitations** section: synthetic data, small-qubit regime, simulator noise, no claim of advantage yet, label incompleteness.
8. **Roadmap** mirrored from slide 7. A `docs/` folder with the slides PDF.
9. Clean structure (`src/`, `notebooks/`, `tests/` with 2–3 smoke tests), LICENSE, a data card, and a team/contact block.
10. Repo is private and the judges are invited. Check that it opens from a logged-out browser view of the invite. Do not commit secrets (qBraid API key in `.env.example` only).

## 6. Tactical priorities given hours left
1. Get the classical baseline and metric harness done first (it supports every slide).
2. Then a small quantum module plus the ablation. One real QPU job via qBraid if credits allow (judges value it, and qBraid is an organizer).
3. Resource estimate and roadmap slides are cheap to make and score on two criteria, so don't skip them.
4. Submit early (deadline 11:59 PM CT today) and leave 30 min for repo sharing and invite checks.

## Sources
- Brief: https://account.qbraid.com/hackathons/2026/quantum-applications
- NQAC: https://news.uchicago.edu/story/uchicago-collaborate-ibm-illinois-new-national-quantum-algorithm-center ; https://thequantuminsider.com/2024/12/12/illinois-and-ibm-launch-national-quantum-algorithm-center-to-drive-quantum-utility/ ; https://thequantuminsider.com/2026/04/24/national-quantum-algorithm-center-iqmp-grand-challenges-awards/ ; https://qbraid.com/press/qbraid-nqac-grand-challenges-quantum-chemistry-benchmarking
- qBraid QRC: https://arxiv.org/html/2505.22837 ; https://github.com/qBraid/Quantum-Reservoir-Computing ; https://qbraid.com/research
- Northern Trust: https://www.sec.gov/Archives/edgar/data/73124/000007312426000016/ntrs-20251231.htm ; https://news.microsoft.com/source/features/digital-transformation/northern-trust-finance-microsoft-partner-ai/ ; https://www.northerntrust.com/documents/articles/about-us/email-security-protect-your-business.pdf ; https://www.prnewswire.com/news-releases/global-leaders-fortune-500-ceos-and-tech-visionaries-convene-in-chicago-for-second-annual-global-quantum-forum-302829970.html ; https://www.luc.edu/quinlan/whyquinlan/centersandlabs/labforappliedartificialintelligence/upcomingevents/introductiontoquantumcomputing/
- Duality/Polsky: https://news.uchicago.edu/story/quantum-startup-accelerator-duality-polsky-center-chicago-quantum-exchange
- UNODC: https://www.unodc.org/unodc/en/money-laundering/overview.html ; https://www.unodc.org/unodc/en/press/releases/2011/October/unodc-estimates-that-criminals-may-have-laundered-usdollar-1.6-trillion-in-2009.html
- IC3: https://bankingjournal.aba.com/2026/04/fbi-cybercrime-losses-increased-26-in-2025/ ; https://www.mimecast.com/blog/the-fbis-20-billion-warning/ ; https://www.ic3.gov/AnnualReport/Reports/2024_IC3Report.pdf ; https://www.nacha.org/news/fbis-ic3-finds-almost-85-billion-lost-business-email-compromise-last-three-years
- Compliance cost: https://risk.lexisnexis.com/about-us/press-room/press-release/20240221-true-cost-of-compliance-us-ca
- False positives (secondary): https://namescan.io/insights/insights-cost-of-false-positives-aml/
- FedNow/RTP: https://www.alacriti.com/knowledge-hub/blog/fednow-to-increase-transaction-limit-to-10-million-in-november-2025/ ; https://stripe.com/resources/more/fednow-vs-rtp
- MRM: https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm ; https://occ.treas.gov/news-issuances/bulletins/2026/bulletin-2026-13.html ; https://kpmg.com/us/en/articles/2026/model-risk-management-revised-interagency-guidance-reg-alert.html
- IBM AML dataset: https://arxiv.org/abs/2306.16424
- QML benchmarking: https://arxiv.org/abs/2403.07059 ; https://arxiv.org/abs/2011.04149 (Babbush et al., quadratic speedups) ; https://arxiv.org/html/2507.19402v1 (FD4QC) ; https://arxiv.org/pdf/2208.01203 (Kyriienko & Magnusson)
- Quantum graph anomaly: https://arxiv.org/pdf/2311.09855 ; https://arxiv.org/html/2512.03696v1
- iQuHACK judging examples: https://www.github.com/iQuHACK/2024_IBM ; https://engineering.brown.edu/news/2026-02-19/2026-mit-iquhack
