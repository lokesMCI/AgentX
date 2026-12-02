# ORCHESTRATOR BRIEF — qBraid 2026 Quantum Applications Hackathon, Challenge 3 (Finance)

Source: https://account.qbraid.com/hackathons/2026/quantum-applications (fetched 2026-12-02)
Organizers: qBraid, NQAC (National Quantum Algorithm Center), Polsky Center (UChicago). Part of Quantum Developer Day (Dec 7, Microsoft Innovation Hub Chicago).
Format: online, for quantum startups (pre-seed..Series C, legal entity leads; academic/student partners ok).
DEADLINE: Dec 2, 11:59 PM CT (TODAY). Judging Dec 3. Winner notified Dec 4. Winner presents Dec 7. Prize $1,000 + NQAC 2027 showcase.
Resources: opt-in qBraid licenses + credits for QPUs, GPUs, CPUs; any tools allowed.

## Challenge 3 — partner: Northern Trust
"Detecting illicit money movement in high-value payments"
Develop an idea to demonstrate potential quantum advantage for detecting fraudulent or illicit money movement in high-value payment flows where such events are extremely rare. Hybrid approaches, in which a quantum component augments a classical transaction-monitoring pipeline, are welcome.
Context: private/business banking, treasury mgmt, cash mgmt. Threats:
- Payment fraud: account takeover + business email compromise (BEC); criminal impersonates client/advisor/counterparty to redirect a wire.
- Money laundering: chain of accounts to conceal origin, cross-bank / cross-border.
Both rare, high value per event. More visible in relationship patterns than single txns: fan-out, fan-in, cycles, rapid layering. => graph problem with extreme class imbalance. Incomplete labels (many illicit txns never detected).
Suggested quantum entry points: quantum classifiers for rare-event detection; quantum generative models to augment scarce positives; quantum optimization for locating suspicious subgraph patterns in large transaction networks.
References: Altman et al. 2023 (IBM AML synthetic dataset, NeurIPS D&B); Grossi et al. 2022 (mixed quantum-classical fraud detection w/ quantum feature selection, IEEE TQE); Herman et al. 2023 (Quantum computing for finance, Nat Rev Phys). Dataset: IBM Transactions for AML (Kaggle: ealtman2019/ibm-transactions-for-anti-money-laundering-aml).

## Deliverables
1. 5–8 slide deck: (a) application approach, (b) justification of why quantum / quantum-AI hybrid / sensing offers potential advantage over classical, (c) research roadmap (develop, validate, scale).
2. Application prototype in a PRIVATE GitHub repo shared with judges.
3. Benchmarks welcome, not required.

## Judging (3 questions, industry + technical judges)
1. Quantum advantage — plausible approach to demonstrate how quantum would have advantage over classical?
2. Real-world impact — meaningful impact on the real-world problem?
3. Realistic roadmap — realistic roadmap for assessing the approach?

## Team constraint
Very small team (likely 1 person + AI coding agent). Hours, not days, remain. Prototype must run on laptop/qBraid simulators; optional small QPU run via qBraid credits.
