# Explainable AI for Network Intrusion Detection

**ENS 491/492 Graduation Project — Sabancı University (FENS)**
Supervisor: Prof. Dr. Albert Levi · Project #457

Team: Mustafa Esad Hasözhan · Ahmet Çavuşoğlu · Selim Serhat Yılmaz

> **Status (22 December 2026):** ENS 491 implementation. A2–A5 are complete for all six datasets. A6 is complete for Groups A and B and pending for Group C. Next: A7 (Progress Report-I).
>
> **Start here:** [results summary](results/v3/README.md) (Turkish)

---

## 1. What this project is (and isn't)

This is a **research / evaluation project**, not a deployable IDS. We train multiple ML models on multiple network-intrusion datasets and use explainability (XAI) methods to answer one question:

**Does XAI do meaningful work in cybersecurity — i.e., can it tell us whether a model has learned genuine attack behaviour or dataset shortcuts?**

### Research questions
- **RQ1 — Shortcut learning:** Do NIDS models learn genuine attack signals, or do they exploit dataset artifacts (e.g., TTL, ports, timestamps, flow IDs, tool-specific fingerprints, label errors)?
- **RQ2 — XAI reliability:** Can XAI methods reliably detect this? Are their explanations faithful, stable, and consistent with each other?

---

## 2. Datasets

Six datasets, each evaluated **separately**. **No dataset fusion** (supervisor decision). Planned cross-dataset experiments are train-on-A / test-on-B transfer only.

| Group | Dataset | Features | Member |
|-------|---------|----------|--------|
| A | CICIDS2017 (original) | CICFlowMeter | Ahmet |
| A | CICIDS2017 (corrected) | Fixed CICFlowMeter | Ahmet |
| B | NF-UNSW-NB15-v3 | NetFlow v3 | Esad |
| B | NF-CSE-CIC-IDS2018-v3 | NetFlow v3 | Esad |
| C | 5G-NIDD | Argus | Selim |
| C | TII-SSRC-23 | CICFlowMeter | Selim |

Two pairs support controlled comparisons: original vs. corrected CICIDS2017 (same traffic, corrected extraction and labels), and the two NetFlow v3 sets (same feature format, different traffic).

---

## 3. Models

| Model | Type |
|-------|------|
| Logistic Regression | Linear, glass-box |
| Decision Tree | Glass-box |
| Random Forest | Ensemble, black-box |
| LightGBM | Gradient boosting, black-box |
| Explainable Boosting Machine (EBM) | Glass-box GBM |
| Neural network classifier (MLP) | Black-box |
| Isolation Forest | Unsupervised — control group for shortcut detection |

The first four models were trained in A4 for all groups. EBM, MLP and Isolation Forest were added in A6 (Groups A and B done, Group C pending).

Mixing glass-box and black-box models gives a built-in cross-check: if a glass-box model and a post-hoc explanation of a black-box model point to the same features, that's stronger evidence.

---

## 4. Explainability methods

The supervisor asked us **not to rely on SHAP alone**. Comparing explainers is part of the contribution (cf. the *disagreement problem*).

| Method | Scope | Applied to |
|--------|-------|------------|
| SHAP | Local + global | All models |
| Permutation importance | Global, performance-based | All models |
| Model's own importance | Intrinsic | All except MLP and Isolation Forest |
| LIME (discretised and continuous settings) | Local surrogate | Random Forest, LightGBM, EBM, MLP |

---

## 5. Evaluation

### Detection performance
Macro and per-class F1, MCC, balanced accuracy, precision, recall, false positive rate, ROC-AUC and PR-AUC.

### Explanation quality
| Metric | What it checks | How |
|--------|----------------|-----|
| Faithfulness | Do "important" features actually matter? | Perturb the top-k features and compare the effect with perturbing k random features |
| Stability | Is the explanation robust? | Rank correlation between two halves of the sample, and under small input noise |
| Agreement | Do explainers agree? | Top-10 overlap and Spearman rank correlation |
| Domain alignment | Does it make security sense? | Manual review of top features against attack semantics |

### Shortcut-detection protocol
1. **Screen** candidate artifact features on the training data (A3).
2. **Ablate**: retrain without fingerprint features (`no_fingerprint`) and without all shortcut candidates (`no_shortcut`).
3. **Inject** a synthetic cue that predicts the label in train and is random in test (`with_inj_spurious`). This gives a shortcut with a known answer for testing the explainers.
4. **Transfer**: train on one dataset, test on another (planned, ENS 492).

### Methodological safeguards
- **Episode-based split (eda-v3):** for attacks recorded in more than one session, the latest session is held out entirely. Single-session attacks can only be tested within their session. The earlier per-class time split put the same session in train and test and inflated the scores.
- **`heldout`** (unseen sessions) is the main result. **`within`** (same session) is optimistic and reported separately.
- Leakage diagnostics: label shuffling, single-feature trees and near-duplicate rates.
- Hyperparameters are selected on validation data; the test set is not subsampled.

---

## 6. Work packages

| WP | Content | Where | Status |
|----|---------|-------|--------|
| A1 | Literature review, research questions, setup | Section 11 | Done |
| A2 | Exploratory data analysis and splits | `eda_repo/` | Done |
| A3 | Shortcut candidate screening | `eda_repo/results/eda/a3_summary.md` | Done |
| A4 | Baseline models | `a4/`, `results/v3/group_*/baseline_summary.md` | Done |
| A5 | Explanations and explanation metrics | `a5/`, `results/v3/group_*/xai/` | Done |
| A6 | EBM, MLP, Isolation Forest; held-out explanations; CICIDS2017 comparison | `a6/`, `results/v3/group_*/xai_test_heldout/`, `results/v3/group_a/a6_compare/` | Groups A and B done, Group C pending |
| A7 | Progress Report-I | — | Next |

---

## 7. Team

Everyone works **end-to-end on their own datasets**, using the shared code.

| Member | Group | Datasets |
|--------|-------|----------|
| Ahmet Çavuşoğlu | A | CICIDS2017 original and corrected |
| Mustafa Esad Hasözhan | B | NF-UNSW-NB15-v3, NF-CSE-CIC-IDS2018-v3 |
| Selim Serhat Yılmaz | C | 5G-NIDD, TII-SSRC-23 |

---

## 8. Next steps

- **ENS 491:** Group C's A6 runs, then Progress Report-I (A7).
- **ENS 492:** repeated runs with multiple seeds (B1), cross-dataset tests (B2), per-class analysis (B3), final report and presentation.

---

## 9. Repository structure

```
.
├── eda_repo/          # A2–A3: EDA, splits, shortcut candidates (code and results)
├── a4/                # A4: training, evaluation, diagnostics
├── a5/                # A5: explanations and explanation metrics
├── a6/                # A6: checks and CICIDS2017 comparison
├── results/v3/        # CURRENT results, one folder per group
├── results/baseline/  # OLD split, kept only for the old vs. new comparison
├── README_A4.md       # A4 commands
└── V3_KILAVUZ.md, A5_KILAVUZ.md, A6_KILAVUZ.md   # step-by-step guides (Turkish)
```

---

## 10. Workflow

- Each group commits only its own `results/v3/group_x` folder; changes to shared code are agreed by the team.
- Datasets and trained models are **never** committed (`.gitignore`).
- Every experiment is driven by a config file and a fixed seed.

---

## 11. Key references

- Arp et al., *Dos and Don'ts of Machine Learning in Computer Security* (USENIX Security 2022) — pitfalls checklist
- Engelen et al., *Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study* (IEEE SPW 2021) — dataset artifacts
- Flood et al., *Bad Design Smells in Benchmark NIDS Datasets* (IEEE EuroS&P 2024)
- Jacobs et al., *AI/ML for Network Security: The Emperor has no Clothes* (ACM CCS 2022)
- Lundberg & Lee, *A Unified Approach to Interpreting Model Predictions* (NeurIPS 2017) — SHAP
- Ribeiro et al., *"Why Should I Trust You?"* (KDD 2016) — LIME
- Molnar, *Interpretable Machine Learning* (online book)

The full, verified reading list (venue, year, institution) is maintained separately.

---

## 12. Open decisions

- [ ] Cross-dataset pairs for ENS 492 (depends on shared features and attack types)
- [ ] Experiment depth per dataset comparison — with supervisor
