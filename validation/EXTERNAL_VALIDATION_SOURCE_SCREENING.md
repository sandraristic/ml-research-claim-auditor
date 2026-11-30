# ML Research Claim Auditor — External Evidence Screening

Date: 2026-11-24
Status: Source screening only; no new external experiments were downloaded or audited in this step.

## Selected first source: OpenML / AutoML Benchmark

- Benchmark and predefined tasks/splits: https://docs.openml.org/benchmark/
- AutoML Benchmark result schema and prediction files: https://openml.github.io/automlbenchmark/docs/using/result_analysis/
- OpenML evaluation API: https://openml.github.io/openml-python/latest/examples/Advanced/fetch_evaluations_tutorial/

**Reason for selection:** OpenML defines evaluation tasks/splits, and AutoML Benchmark describes per-fold prediction artifacts with `truth`, `predictions`, and class probabilities plus run metadata. This permits an external reference calculation of recall/FPR *when two compatible prediction artifacts for the same task and fold can actually be obtained*.

**Critical eligibility checks before accepting a pair**:
1. Same OpenML task ID and split/fold (and repeat, where relevant).
2. Same ordered sample identities or independently verifiable equivalent test membership; same `truth` array alone does not always prove the same sample order.
3. Same positive-class definition, test split, task version and metric conventions.
4. Distinct baseline/challenger methods; no contamination of training and evaluation.
5. Available raw predictions / probabilities from both methods, with threshold recorded if thresholds are changed.
6. Recall and FPR are derived from the same confusion-matrix convention; evidence of deployment or inferential superiority must not be inferred from fold-level descriptives.

**Exclude or mark unverifiable:** a paper reports only aggregate accuracy/AUC; source lacks paired prediction files; task/fold or positive label differs; samples cannot be aligned; preprocessing/test membership is unknown; repeated folds are incorrectly treated as independent.

## Reference calculation

For each paired task/fold and positive class, calculate TP, FN, FP, TN from `truth` and hard predictions. `recall = TP/(TP+FN)`, `fpr = FP/(FP+TN)`. Undefined denominators are invalid for the metric. Evaluate both methods under the predeclared FPR limit. Record independent expected decision *before* viewing the Auditor's decision.

**Suggested initial limit:** 0.01 only when justified and declared beforehand, especially for rare-attack settings. For general OpenML tasks consider a preregistered threshold appropriate to each selected task and report sensitivity across thresholds; do not retrospectively choose a threshold that favors a method.

## Baselines and comparisons

- B0 naive: compare mean recall alone (may erroneously claim advantage with incompatible splits or FPR violations).
- B1 constraint-only: pair by task/fold, require both FPR <= threshold and compare recall; no metadata verification.
- B2 evidence-aware checklist: independent human audit of recorded protocol and test evidence.
- Auditor: compare numerical status and scientific status separately; classify unjustified positive conclusions as especially serious errors.

Primary outcomes: false-support rate (unjustified positive scientific assertions), correct abstention/block rate, coverage (eligible pairs), disagreement rates by missingness/conflict category; include denominators and uncertainty intervals, avoid treating correlated folds as independent studies.

## Nearest prior art / novelty threat

- *mlscorecheck* (2024) checks numerical consistency of published performance metrics: https://www.sciencedirect.com/science/article/pii/S0925231224003278
- *Evaluation Cards* (2026) addresses reproducibility, completeness, provenance, and score comparability: https://arxiv.org/abs/2606.09809
- *Cross-Paper Result Comparability* (JCDL 2026) provides provenance-linked comparability data and protocol-partitioned leaderboards: https://github.com/harishsiravuri/ml-result-comparability

The present prototype has **no demonstrated methodological novelty yet**. A scientific contribution needs an explicit, defensible differentiation from the above prior art, and credible independent benefit. Building a UI that combines known checks is not by itself sufficient.

## Decision gate

**Proceed to full study only if** eligible independent evidence pairs are available; human reference adjudication is feasible and documented; the Auditor improves a relevant error/coverage tradeoff beyond a simple constraint-only baseline; and a literature review identifies an actual previously unaddressed capability. Otherwise present it as an engineering/reproducibility tool, not as a novel scientific method.

## Immediate next execution

Locate *two publicly downloadable, same-task/same-fold binary-classification prediction files from distinct methods*, record URLs and hashes; independently compute confusion matrices, recall, FPR, and metadata eligibility; only then import normalized rows and compare to Auditor output. No such file pair has yet been verified in this screening.
