# R1 — Implementation Scout: what can be BUILT in ~12h (qBraid Challenge 3, AML)

## 0. Local container facts (measured 2026-12-02)
- Python 3.13, 4 CPU, 15 GB RAM, **no GPU**. PyPI reachable: qiskit 2.6.2, qiskit-machine-learning 0.9.1, qiskit-aer 0.18.4, qbraid 0.13.1, pennylane 0.45.1, torch 2.15, torch_geometric 2.8.1, sklearn 1.9.1, xgboost 3.4.1, networkx 3.7, cudaq 0.17.0 all resolvable. qiskit + qiskit-ml + sklearn installed in `scratchpad/hack/venv` in <1 min.
- **Blocked by egress proxy (403): kaggle.com, huggingface.co, zenodo.org, docs.qbraid.com, account.qbraid.com.** raw.githubusercontent.com works. => The real IBM AML CSV cannot be fetched *in this container*; the human must download it on their laptop / qBraid Lab, OR we ship a **synthetic AMLworld-style generator** (inject the 8 typologies into a random payment graph) so the pipeline runs end-to-end anywhere. Recommend both: `--data synthetic` default, `--data ibm --path HI-Small_Trans.csv`.
- **Measured kernel timings (CPU, this box):**
  - qiskit `FidelityStatevectorKernel`, ZZ map reps=2, N=500 train Gram: 8q **3.1 s**, 12q **11.5 s**, 16q **276 s** (20q timed out).
  - Batched `Statevector` then `|S S^H|^2`: 12q N=1000 **8.6 s**; 16q N=500 **84 s** (bottleneck is per-sample circuit sim, Gram is 0.3 s).
  - A hand-vectorized numpy IQP/ZZ(reps=1) state (H^n then diagonal phase — closed form) will be ~100x faster; worth 20 lines of code if we go >12q.
  - **Kernel concentration is real:** off-diagonal mean 0.008 (8q) -> 0.001 (12q) with angle scale 0.3π, reps=2. Must use bandwidth scaling (λ≈0.05–0.2) or projected kernels, else kernel ≈ identity.

## 1. qBraid platform (docs.qbraid.com/v2, fetched via Exa)
- SDK: `pip install -U qbraid qbraid-cli` (CLI ≥0.12 required). `from qbraid.runtime import QbraidProvider; p=QbraidProvider(api_key=...); dev=p.get_device("qbraid:qbraid:sim:qir-sv"); job=dev.run(qiskit_circuit, shots=1000); job.result().data.get_counts()`. Accepts qiskit / braket / cirq / OpenQASM3 — auto-transpiles. Batch: `GroupJobSession`. Cost: `p.client.estimate_cost(device_id, shots=…)`; balance: `p.client.get_credits_balance()`. CLI: `qbraid devices list -t QPU`, `qbraid configure`.
- Device IDs (QRN `vendor:provider:type:name`): `qbraid:qbraid:sim:qir-sv` (30q, free), `qbraid:qbraid:sim:gpu-sv` (35q) / `gpu-tn` (500q) — 25 free circuits/day on Free plan, then 5 credits/min; `ionq:ionq:sim:simulator` (29q, **with hardware noise models** — great for a "noisy-hardware" result), `ionq:ionq:qpu:forte-1` / `aws:ionq:qpu:forte-1` (36q), `aws:iqm:qpu:garnet` (20q) / `emerald` (54q), `rigetti:rigetti:qpu:cepheus-1-108q` / `aws:…`, `aws:aqt:qpu:ibex-q1`, `aws:quera:qpu:aquila` (analog, 256 atoms), `aws:aws:sim:sv1/dm1/tn1`, Quantinuum H1/H2 emulators, QPerfect MIMIQ (32q SV / MPS), Pasqal Fresnel, Quobly emulator. Free plan: 100 jobs/simulator/day.
- Credits: **100 credits = $1**. QPU prices (Braket list, Nov 2026): task fee $0.30 + per shot: Rigetti Cepheus $0.000425, IQM Garnet $0.00145, Emerald $0.0016, QuEra Aquila $0.01, AQT $0.0235, **IonQ Forte $0.08** (2,500-shot min with error mitigation => ≥$200/task). qBraid's own estimate example: IQM Garnet 100 shots = 44.5 credits.
- qBraid Lab: hosted JupyterLab with `qbraid-sdk` kernel; Quantum Jobs sidebar; on-demand GPU instances (L4/L40S/4090 … A100/H100/H200/B200, billed credits/min) usable for CUDA-Q / cuQuantum / lightning.gpu. Probably the easiest place for the human to also download Kaggle data (Kaggle API token).

## 2. Dataset
- Kaggle `ealtman2019/ibm-transactions-for-anti-money-laundering-aml` (CDLA-Sharing-1.0; full archive ~42 GB because of Large). Use **HI-Small** only: `kaggle datasets download ealtman2019/ibm-transactions-for-anti-money-laundering-aml -f HI-Small_Trans.csv` (+ `-f HI-Small_Patterns.txt`, `-f HI-Small_accounts.csv`) — a few hundred MB total.
- HI-Small: 5,078,345 txns, ~515–518K accounts, 5,177 laundering (1 in 981; ~0.1%), spans 18 days (paper says 10). LI-Small: 7M txns, 1 in 1,942. HI-Medium 32M (1/905). Large 180M.
- Schema: `Timestamp, From Bank, Account, To Bank, Account(.1), Amount Received, Receiving Currency, Amount Paid, Payment Currency, Payment Format, Is Laundering`.
- Patterns file: blocks `BEGIN LAUNDERING ATTEMPT - <TYPE>` … txn rows … `END LAUNDERING ATTEMPT`; types FAN-OUT, FAN-IN, CYCLE, GATHER-SCATTER, SCATTER-GATHER, BIPARTITE, STACK, RANDOM. HI-Small: ~370 attempts, ~3,209 txn lines => ~60% of positives are in typed patterns, rest are "integration" laundering. Pattern sizes 2–18 nodes => **ideal size for 8–20-qubit subgraph problems**.
- Known generator artifacts: no laundering txn is cross-currency; Payment Format (ACH) is a top feature. Mention in deck (honesty scores with technical judges).
- Baselines: IBM/Multi-GNN (GIN/PNA + edge updates, reverse MP, ports) — HI-Small minority-class F1 roughly 0.6–0.68 per Egressy et al. AAAI'24 (verify if quoted). A LightGBM/XGBoost on engineered graph features reported PR-AUC ~0.37 (account level, one public repo). Cheap to beat neither; the point is an honest hybrid comparison.
- Alternatives: Elliptic (203K BTC txns, 2% illicit, node features ready; PyG `EllipticBitcoinDataset` — also hosted on Kaggle, likely blocked here), PaySim (Kaggle), AMLSim (IBM, Java generator). Synthetic generator in-repo is the zero-dependency fallback.

## 3. Reusable code
- **qiskit-machine-learning 0.9.1**: `FidelityStatevectorKernel` (fast exact), `FidelityQuantumKernel` (sampler/shots), `TrainableFidelityQuantumKernel` + `QuantumKernelTrainer` (kernel-target alignment), `QSVC`, `PegasosQSVC`, `VQC`. One-class / precomputed: `sklearn.svm.OneClassSVM(kernel="precomputed")`, `SVC(kernel="precomputed", class_weight="balanced")`. Feature maps: `qiskit.circuit.library.zz_feature_map`, `z_feature_map`.
- **PennyLane 0.45**: `qml.kernels.square_kernel_matrix`, `kernel_matrix`, `target_alignment`; `qml.qnn.TorchLayer` for hybrid GNN head; `lightning.qubit` (fast CPU adjoint), `lightning.gpu` on qBraid GPU; QCBM / quantum GAN tutorials for generative augmentation.
- **qiskit-optimization**: `QuadraticProgram` -> `QuadraticProgramToQubo` -> `QAOA` (qiskit-algorithms) / `MinimumEigenOptimizer`; also brute-force via `NumPyMinimumEigensolver` for ground truth. Use for dense-subgraph / max-weight-cycle on candidate ego-nets.
- **CUDA-Q 0.17** (pip OK, CPU target works; GPU on qBraid Lab), TorchQuantum (optional).
- **IBM/Multi-GNN** (README readable via raw GitHub): `format_kaggle_files.py` + `main.py --data Small_HI --model gin --emlps --reverse_mp --ego --ports`. Heavy (conda env, GPU-ish); for 12h, reuse only its preprocessing idea and port-numbering features, not the training.
- Prior art to cite/differentiate: Grossi et al. 2022 (QSVM + quantum feature selection, IBM Safer Payments); RishabhWDB/Quantum-Kernels-for-Anomaly-Detection (shows QSVM ≈ RBF; bandwidth/concentration; PR-AUC collapses at 0.2% prevalence — **good negative-result reference**). **Competitor alert:** `arselvakumar03/qml-q-sieve-aml-detection` is a public submission for *this exact challenge* (LightGBM sieve -> OOD gate -> 12q projected quantum kernel, nnPU hidden labels). Our design must be visibly different (e.g., graph-structural quantum component / subgraph motif kernel / QAOA pattern search) or clearly better-evidenced.

## 4. Simulation limits & hardware budget
- Statevector memory: 2^n × 16 B (complex128) — 24q = 268 MB, 28q = 4.3 GB (laptop ceiling ~28–30q, one circuit). Kernel cost = N statevectors + N² inner products (or N_train×N_test). Practical on this CPU: **8–12 qubits, 1,000–2,000 points in < 1 min**; 16 qubits ~500 points in 1–5 min (vectorized closed form: seconds). 20q only with custom numpy / lightning / GPU.
- Imbalance means train on a **re-balanced subsample** (e.g., all ~300–500 positives + 1,500 negatives from a classical pre-filter candidate set), evaluate on a held-out temporal slice at realistic prevalence via Nyström/landmarks (kernel vs 500 landmarks: N_test×500 inner products — cheap).
- QAOA: 12–20-node candidate subgraphs, p=1–3, statevector with COBYLA: seconds–minutes each; 20q × p=3 a few min. Fine for ~20–50 candidate ego-nets.
- **Hardware run that fits a small credit budget:**
  - *Projected/“shadow” kernel* needs only N circuits (measure single-qubit Z (and X via basis rotation) expectations per sample), not N² pairs. 6–8 qubits × 40 samples × 1,000 shots on IQM Garnet ≈ 40×($0.30+$1.45) ≈ **$70 (7,000 credits)**; on Rigetti Cepheus ≈ **$29**. Then compare QPU vs statevector feature/kernel agreement (Spearman) and downstream PR-AUC on those 40.
  - Fidelity kernel (compute-uncompute, P(0…0)): 50 pairs × 500 shots on Garnet ≈ $51; on IonQ Forte ≈ $2,000 (+ EM minimum) — **avoid IonQ QPU; use `ionq:ionq:sim:simulator` with `noise_model="forte-1"`** for the trapped-ion noisy story.
  - Trick: pack 3–4 independent 4–5q circuits onto disjoint qubits of one 20q Garnet task to divide the $0.30 task fee (and count them as separate samples).
  - Always call `estimate_cost` first; QPU queues can be hours — submit by early evening, have simulator fallback results in the deck regardless.

## 5. Feasibility table
| Approach | Tools | Sim qubits | Wall-clock (build+run) | Risk |
|---|---|---|---|---|
| Classical baseline: graph features (in/out degree, fan-in/out bursts, 2–3-hop cycles, pass-through velocity, amount ratios) + XGBoost/LightGBM | pandas, networkx, xgboost | – | 2–3 h (HI-Small feature eng. ~10–20 min CPU) | Low |
| Quantum kernel SVM / One-Class on candidate set (re-ranker after classical sieve) | qiskit-ml FidelityStatevectorKernel or numpy IQP; sklearn precomputed | 6–12 (16 max) | 1.5–2 h; runs < 5 min | Low build; **high "no advantage" risk** (QSVM≈RBF known) |
| Projected quantum kernel + bandwidth tuning + geometric-difference diagnostic (Huang et al.) | qiskit / pennylane | 8–12 | +1 h | Medium; overlaps competitor |
| Subgraph-motif encoding: ego-net of a txn (≤8–12 accounts) -> graph-state / IQP circuit with edges as ZZ couplings, amounts as angles -> quantum graph kernel | qiskit / pennylane, networkx | 8–12 (one qubit per account) | 3–4 h | Medium; most "graph-native" & differentiated story |
| QAOA dense-subgraph / max-weight-cycle search on flagged ego-nets (pattern localization) | qiskit-optimization, qiskit-algorithms (or CUDA-Q) | 12–20 | 3 h; runs minutes | Medium; quality ≤ brute force at these sizes (fine as roadmap demo) |
| Quantum generative augmentation (QCBM over discretized pattern features -> synthetic positives) | PennyLane | 8–10 | 3 h | High (hard to show lift in time) |
| QPU validation run (kernel/feature agreement) | qbraid SDK -> IQM Garnet / Rigetti; IonQ noisy sim | 4–8 | 1 h + queue | Medium (queue, credits, auth) |
| Full Multi-GNN replication | IBM/Multi-GNN, PyG | – | 4–6 h, GPU preferred | High; skip |

## 6. Recommended repo skeleton & fastest path
```
qaml/
  README.md               # quickstart, results table, honest limitations
  pyproject.toml / requirements.txt   # qiskit, qiskit-machine-learning, qbraid, sklearn, xgboost, networkx, pandas, matplotlib
  configs/default.yaml
  qaml/data/ibm_loader.py         # read HI-Small CSV + Patterns.txt, temporal split
  qaml/data/synth.py              # AMLworld-like generator w/ 8 typologies (fallback, CI)
  qaml/features/graph_feats.py    # causal windowed degree/fan/cycle/velocity features
  qaml/features/egonet.py         # k-hop ego subgraph extraction per txn/account
  qaml/models/classical.py        # XGBoost sieve, RBF-SVM, IsolationForest
  qaml/quantum/feature_maps.py    # ZZ/IQP, graph-state encoders, fast numpy statevector
  qaml/quantum/kernels.py         # fidelity, projected, bandwidth, KTA, geometric difference
  qaml/quantum/qaoa_motif.py      # QUBO for dense subgraph / cycle; QAOA + brute force
  qaml/quantum/qbraid_runner.py   # device select, estimate_cost, submit, cache results JSON
  qaml/eval/metrics.py            # PR-AUC, recall@k, precision@recall, alerts per 1k, bootstrap CI
  scripts/01_prepare.py 02_baseline.py 03_quantum_kernel.py 04_qaoa.py 05_hardware.py 06_plots.py
  results/ (json + png)   tests/test_smoke.py   notebooks/demo.ipynb
```
Fastest end-to-end (time-boxed):
1. (0–1.5h) `synth.py` + `ibm_loader.py`; temporal split 60/20/20; stream HI-Small with pandas (fits in 15 GB RAM).
2. (1.5–3h) graph features + XGBoost sieve; report PR-AUC, recall@k (k = top 0.1%/0.5%), precision @ 80% recall. Pick sieve threshold keeping ≥95% recall -> candidate set of a few thousand.
3. (3–6h) Quantum re-ranker on candidates: PCA/feature-select to 8–12 dims (or ego-net encoding), bandwidth-scaled fidelity + projected kernel, `SVC(precomputed, class_weight='balanced')`; identical-input classical RBF/poly SVM controls; stacked score = sieve × kernel. Kernel diagnostics (KTA, eigen-spectrum, geometric difference g_CQ).
4. (6–8h) QAOA motif localization on top-20 flagged ego-nets (≤16 nodes) vs brute force; show recovered FAN-OUT/CYCLE patterns vs Patterns.txt.
5. (8–9.5h) qBraid: same kernel/features on `qir-sv` (free) and `ionq` noisy sim; one small IQM Garnet/Rigetti job if credits allow.
6. (9.5–12h) plots (PR curves, alert-volume vs recall, kernel heatmaps, noise/shots sensitivity), README, slides.
Metrics to always report at realistic prevalence (~0.1%), with bootstrap CIs; never accuracy/ROC-only.
